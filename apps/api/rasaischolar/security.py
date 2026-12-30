import time
from collections import OrderedDict, deque
from dataclasses import dataclass
from threading import Lock
from uuid import UUID, uuid4

import httpx
import jwt
from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse


def fail(status: int, code: str):
    raise HTTPException(status, detail=code)


def problem(status: int, code: str):
    return JSONResponse({"error": {"code": code, "message": "Request could not be completed.",
                                    "field_errors": {}, "retryable": status in (429, 503),
                                    "request_id": str(uuid4()),
                                    "retry_after_s": 60 if status == 429 else None}},
                        status_code=status, headers={"Cache-Control": "no-store",
                                                     **({"Retry-After": "60"} if status == 429 else {})})


@dataclass(frozen=True, repr=False)
class Principal:
    id: UUID
    email: str
    session: UUID


class Limits:
    def __init__(self):
        self.windows = OrderedDict()
        self.lock = Lock()

    def check(self, key, maximum):
        with self.lock:
            now = time.monotonic()
            hits = self.windows.setdefault(key, deque())
            self.windows.move_to_end(key)
            if len(self.windows) > 4096:
                self.windows.popitem(last=False)
            while hits and hits[0] <= now - 60:
                hits.popleft()
            if len(hits) >= maximum:
                fail(429, "RATE_LIMIT")
            hits.append(now)


def auth_call(request: Request, method, path, token=None, payload=None):
    settings = request.app.state.settings
    headers = {"Authorization": "Bearer " + token} if token else {}
    if settings.publishable_key:
        headers["apikey"] = settings.publishable_key.get_secret_value()
    try:
        result = request.app.state.auth.request(method, settings.auth_url + path,
                                                headers=headers, json=payload)
    except httpx.HTTPError:
        fail(503, "AUTH_UNAVAILABLE")
    if result.status_code == 429:
        fail(429, "RATE_LIMIT")
    if result.status_code >= 500:
        fail(503, "AUTH_UNAVAILABLE")
    return result


def principal(request: Request) -> Principal:
    settings = request.app.state.settings
    header = request.headers.get("authorization", "")
    if not header.startswith("Bearer ") or len(header) > 8192:
        fail(401, "INVALID_SESSION")
    if not settings.auth_url or not settings.jwt_secret or not settings.database_url:
        fail(503, "AUTH_UNAVAILABLE")
    token = header[7:]
    try:
        claims = jwt.decode(token, settings.jwt_secret.get_secret_value(), algorithms=["HS256"],
                            issuer=settings.auth_url, audience="authenticated",
                            options={"require": ["exp", "iat", "sub", "session_id", "role"]})
        owner = UUID(claims["sub"])
        session = UUID(claims["session_id"])
        if claims["role"] != "authenticated" or claims.get("is_anonymous") or not session.int:
            fail(401, "INVALID_SESSION")
    except (jwt.InvalidTokenError, ValueError, TypeError, AttributeError):
        fail(401, "INVALID_SESSION")
    # GoTrue also verifies session existence, so revoked access tokens fail immediately.
    user = auth_call(request, "GET", "/user", token)
    if not user.is_success or user.json().get("id") != str(owner) or not user.json().get("email"):
        fail(401, "INVALID_SESSION")
    return Principal(owner, user.json()["email"], session)
