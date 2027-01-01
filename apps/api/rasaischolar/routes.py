from typing import Annotated
from uuid import UUID

import psycopg
from fastapi import APIRouter, Depends, FastAPI, Header, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from starlette.concurrency import run_in_threadpool
from starlette.datastructures import UploadFile
from starlette.formparsers import MultiPartException, MultiPartParser

from . import store
from .extraction import extract
from .models import Account, Confirmation, Consent, Erasure, Proposal, Revision, Summary
from .security import Limits, Principal, auth_call, fail, principal, problem

Owner = Annotated[Principal, Depends(principal)]
router = APIRouter()
MAX_FILE = 5_000_000
MAX_UPLOAD = MAX_FILE + 8192


def install(app: FastAPI):
    app.include_router(router)
    app.state.limits = Limits()

    @app.middleware("http")
    async def protect(request: Request, call_next):
        if request.method in ("POST", "PUT", "PATCH", "DELETE"):
            upload = request.url.path == "/profile/extract"
            limit = MAX_UPLOAD if upload else 65536
            try:
                if int(request.headers.get("content-length", "0")) > limit:
                    return problem(413, "TOO_LARGE")
            except ValueError:
                return problem(400, "BAD_REQUEST")
            if not upload and request.headers.get("content-type", "").split(";")[0] != "application/json":
                return problem(415, "JSON_REQUIRED")
            # Buffer within the cap even for chunked input. Replay for FastAPI validators.
            content = bytearray()
            async for chunk in request.stream():
                if len(content) + len(chunk) > limit:
                    return problem(413, "TOO_LARGE")
                content.extend(chunk)
            request._body = bytes(content)
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.exception_handler(HTTPException)
    async def handled(request, exc):
        return problem(exc.status_code, exc.detail)

    @app.exception_handler(RequestValidationError)
    async def invalid(request, exc):
        return problem(422, "INVALID_INPUT")

    @app.exception_handler(psycopg.Error)
    async def database(request, exc):
        return problem(503, "DATABASE_UNAVAILABLE")


@router.get("/account")
def read_account(request: Request, user: Owner) -> Account:
    with store.transaction(request.app.state.settings, user.id) as db:
        row = store.account(db, user.id, require=False)
        return Account(**row) if row else Account(consent_version=None, consented_at=None,
                                                  current_revision_id=None)


@router.post("/account/consent")
def consent(body: Consent, request: Request, response: Response, user: Owner) -> Account:
    with store.transaction(request.app.state.settings, user.id) as db:
        inserted = db.execute("""INSERT INTO rs_private.account (owner_id, consent_version)
                                  VALUES (%s,%s) ON CONFLICT (owner_id) DO NOTHING""",
                              (user.id, body.version))
        if inserted.rowcount:
            response.status_code = 201
        else:
            db.execute("""UPDATE rs_private.account SET consent_version=%s, consented_at=now(),
                          adult_attested_at=now() WHERE owner_id=%s AND consent_version<>%s""",
                       (body.version, user.id, body.version))
        return Account(**store.account(db, user.id))


@router.delete("/account", status_code=202)
def erase(body: Erasure, request: Request, user: Owner) -> dict[str, str]:
    state = request.app.state
    settings = state.settings
    if not settings.admin_token:
        fail(503, "ERASURE_UNAVAILABLE")
    state.limits.check(("erase", user.id), 4)
    fresh = auth_call(request, "POST", "/token?grant_type=password",
                      payload={"email": user.email, "password": body.password.get_secret_value()})
    if not fresh.is_success or fresh.json()["user"]["id"] != str(user.id):
        fail(403, "REAUTH_REQUIRED")
    from .gmail import disconnect
    disconnect(settings,user.id)
    with store.transaction(settings, user.id) as db:
        if db.execute("select 1 from rs_private.mailbox where owner_id=%s",(user.id,)).fetchone():
            fail(409,"DISCONNECT_FIRST")
        store.fence_deletion(db, user.id)
    # A failed upstream deletion can be retried after a fresh login. The fence remains.
    logout = auth_call(request, "POST", "/logout?scope=global", fresh.json()["access_token"])
    if not logout.is_success:
        fail(503, "DELETION_PENDING")
    deleted = auth_call(request, "DELETE", f"/admin/users/{user.id}",
                        settings.admin_token.get_secret_value(), {"should_soft_delete": False})
    if not deleted.is_success:
        fail(503, "DELETION_PENDING")
    return {"status": "deleted"}


@router.get("/profile")
def profile(request: Request, user: Owner) -> Revision | None:
    with store.transaction(request.app.state.settings, user.id) as db:
        current = store.account(db, user.id)["current_revision_id"]
        return Revision(**store.revision(db, user.id, current)) if current else None


@router.get("/profile/revisions")
def history(request: Request, user: Owner, before: int = 2147483647) -> list[Summary]:
    with store.transaction(request.app.state.settings, user.id) as db:
        store.account(db, user.id)
        rows = db.execute("""SELECT id, revision_number, confirmed_at FROM rs_private.profile_revision
                             WHERE owner_id=%s AND revision_number < %s
                             ORDER BY revision_number DESC LIMIT 20""", (user.id, before))
        return [Summary(**r) for r in rows]


@router.get("/profile/revisions/{identifier}")
def get_revision(identifier: UUID, request: Request, user: Owner) -> Revision:
    with store.transaction(request.app.state.settings, user.id) as db:
        store.account(db, user.id)
        return Revision(**store.revision(db, user.id, identifier))


@router.post("/profile/confirm", status_code=201)
def save(body: Confirmation, request: Request, user: Owner,
         idempotency_key: Annotated[UUID, Header()]) -> Revision:
    request.app.state.limits.check(("confirm", user.id), 15)
    with store.transaction(request.app.state.settings, user.id) as db:
        return Revision(**store.confirm(db, user.id, body, idempotency_key))


def authorize_upload(request, user):
    request.app.state.limits.check(("upload", user.id), 3)
    with store.transaction(request.app.state.settings, user.id) as db:
        store.account(db, user.id)


@router.post("/profile/extract", openapi_extra={"requestBody": {"required": True, "content": {
    "multipart/form-data": {"schema": {"type": "object", "required": ["file"],
        "properties": {"file": {"type": "string", "format": "binary"}}}}}}})
async def propose(request: Request, user: Owner) -> Proposal:
    await run_in_threadpool(authorize_upload, request, user)
    if request.headers.get("content-type", "").split(";")[0] != "multipart/form-data":
        fail(415, "PDF_REQUIRED")
    parser = MultiPartParser(request.headers, request.stream(), max_files=1, max_fields=0)
    parser.spool_max_size = MAX_UPLOAD + 1
    try:
        form = await parser.parse()
    except (MultiPartException, ValueError, KeyError):
        fail(400, "BAD_UPLOAD")
    try:
        file = form.get("file")
        if (not isinstance(file, UploadFile) or not (file.filename or "").lower().endswith(".pdf")
                or file.content_type != "application/pdf"):
            fail(415, "PDF_REQUIRED")
        raw = await file.read(MAX_FILE + 1)
        if len(raw) > MAX_FILE:
            fail(413, "TOO_LARGE")
    finally:
        await form.close()
    return await run_in_threadpool(extract, raw)
