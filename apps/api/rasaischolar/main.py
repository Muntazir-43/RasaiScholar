from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Literal

import psycopg
from fastapi import FastAPI, Request, Response
from pydantic import BaseModel

from .config import Settings


class Health(BaseModel):
    status: Literal["ok"] = "ok"


class Readiness(BaseModel):
    status: Literal["ready", "unavailable"]
    code: Literal["DATABASE_UNCONFIGURED", "DATABASE_UNAVAILABLE", "SCHEMA_UNAVAILABLE"] | None = None


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    app.state.settings = Settings()
    try:
        yield
    finally:
        del app.state.settings


app = FastAPI(title="RasaiScholar", version="0.1.0", lifespan=lifespan)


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
                SELECT account.owner_id, profile_revision.id
                FROM rs_private.account CROSS JOIN rs_private.profile_revision
                LIMIT 0
                """
            )
    except (psycopg.errors.UndefinedTable, psycopg.errors.InsufficientPrivilege):
        response.status_code = 503
        return Readiness(status="unavailable", code="SCHEMA_UNAVAILABLE")
    except psycopg.Error:
        response.status_code = 503
        return Readiness(status="unavailable", code="DATABASE_UNAVAILABLE")

    return Readiness(status="ready")
