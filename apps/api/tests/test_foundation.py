import psycopg
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from rasaischolar.config import Settings
from rasaischolar.main import app


@pytest.mark.parametrize("url", ["", " "])
def test_blank_database_is_not_configured(url):
    assert Settings(database_url=url).database_url is None


@pytest.mark.parametrize("url", ["https://canary.invalid", "postgresql://postgres:canary@localhost/db"])
def test_invalid_settings_hide_input(url):
    with pytest.raises(ValidationError) as err:
        Settings(database_url=url)
    assert "canary" not in str(err.value)


@pytest.mark.parametrize("timeout", [100, 3001])
def test_statement_timeout_bounds(timeout):
    with pytest.raises(ValidationError):
        Settings(statement_timeout_ms=timeout)


def test_health_and_readiness_use_lifespan(monkeypatch):
    monkeypatch.setenv("RASAISCHOLAR_DATABASE_URL", "")
    with TestClient(app) as client:
        assert app.state.settings.database_url is None
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}
        assert response.headers["cache-control"] == "no-store"
        response = client.get("/ready")
        assert response.status_code == 503
        assert response.json() == {"status": "unavailable", "code": "DATABASE_UNCONFIGURED"}
    assert not hasattr(app.state, "settings")


@pytest.mark.parametrize(
    ("exception", "code"),
    [
        (psycopg.OperationalError, "DATABASE_UNAVAILABLE"),
        (psycopg.errors.UndefinedTable, "SCHEMA_UNAVAILABLE"),
        (psycopg.errors.UndefinedColumn, "SCHEMA_UNAVAILABLE"),
        (psycopg.errors.InsufficientPrivilege, "SCHEMA_UNAVAILABLE"),
    ],
)
def test_readiness_redacts_database_errors(monkeypatch, exception, code):
    monkeypatch.setenv("RASAISCHOLAR_DATABASE_URL", "postgresql://rs_api:canary@localhost/test")

    def unavailable(*args, **kwargs):
        raise exception("canary")

    monkeypatch.setattr(psycopg, "connect", unavailable)
    with TestClient(app) as client:
        response = client.get("/ready")
    assert response.status_code == 503
    assert response.json() == {"status": "unavailable", "code": code}
    assert "canary" not in response.text
