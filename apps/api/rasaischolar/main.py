from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Literal

import httpx
import psycopg
from fastapi import FastAPI, Request, Response
from pydantic import BaseModel

from .config import Settings
from .routes import install
from .job_routes import router as job_router


class Health(BaseModel):
    status: Literal["ok"] = "ok"


class Readiness(BaseModel):
    status: Literal["ready", "unavailable"]
    code: Literal["DATABASE_UNCONFIGURED", "DATABASE_UNAVAILABLE", "SCHEMA_UNAVAILABLE"] | None = None


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    app.state.settings = Settings()
    with httpx.Client(timeout=5, trust_env=False) as client:
        app.state.auth = client
        try:
            yield
        finally:
            del app.state.settings
            del app.state.auth


app = FastAPI(title="RasaiScholar", version="0.1.0", lifespan=lifespan)
install(app)
app.include_router(job_router)


@app.get("/health", response_model=Health)
async def health(response: Response) -> Health:
    response.headers["Cache-Control"] = "no-store"
    return Health()


@app.get("/ready", response_model=Readiness, responses={503: {"model": Readiness}})
def ready(request: Request, response: Response) -> Readiness:
    settings: Settings = request.app.state.settings
    response.headers["Cache-Control"] = "no-store"

    if settings.database_url is None:
        response.status_code = 503
        return Readiness(status="unavailable", code="DATABASE_UNCONFIGURED")

    try:
        # FastAPI runs sync handlers in its thread pool. This keeps the probe
        # compatible with the default Windows event loop.
        with psycopg.connect(
            settings.database_url.get_secret_value(),
            connect_timeout=2,
            options=f"-c statement_timeout={settings.statement_timeout_ms}",
        ) as conn:
            # Validate schema and grants without reading a private row.
            conn.execute(
                """
                SELECT account.owner_id, account.deleting_at, profile_revision.request_key, job.state, job.mode, job.selection, mailbox.version, review.id, draft_guard.item_id
                FROM rs_private.account CROSS JOIN rs_private.profile_revision CROSS JOIN rs_private.job CROSS JOIN rs_private.mailbox CROSS JOIN rs_private.review CROSS JOIN rs_private.draft_guard
                LIMIT 0
                """
            )
    except (psycopg.errors.UndefinedTable, psycopg.errors.UndefinedColumn,
            psycopg.errors.InsufficientPrivilege):
        response.status_code = 503
        return Readiness(status="unavailable", code="SCHEMA_UNAVAILABLE")
    except psycopg.Error:
        response.status_code = 503
        return Readiness(status="unavailable", code="DATABASE_UNAVAILABLE")

    return Readiness(status="ready")
