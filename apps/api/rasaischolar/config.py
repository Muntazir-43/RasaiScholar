from pathlib import Path
from typing import Annotated

from psycopg import ProgrammingError
from psycopg.conninfo import conninfo_to_dict
from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="RASAISCHOLAR_",
        env_file=ROOT / ".env",
        extra="ignore",
        hide_input_in_errors=True,
    )

    auth_url: str | None = None
    jwt_secret: SecretStr | None = Field(default=None, min_length=32)
    admin_token: SecretStr | None = None
    publishable_key: SecretStr | None = None

    @field_validator("auth_url")
    @classmethod
    def validate_auth_url(cls, value):
        from urllib.parse import urlsplit
        if not value:
            return None
        url = urlsplit(value)
        if (url.scheme != "http" or url.hostname != "127.0.0.1" or not url.port
                or url.username or url.password or url.path or url.query or url.fragment):
            raise ValueError("Expected local Supabase Auth origin")
        return value

    database_url: SecretStr | None = None
    statement_timeout_ms: Annotated[int, Field(ge=250, le=3000)] = 1500

    @field_validator("database_url")
    @classmethod
    def validate_database_url(cls, value: SecretStr | None) -> SecretStr | None:
        if value is None or not value.get_secret_value().strip():
            return None
        raw = value.get_secret_value()
        if not raw.startswith(("postgresql://", "postgres://")):
            raise ValueError("Use a PostgreSQL connection URL")
        try:
            options = conninfo_to_dict(raw)
        except ProgrammingError:
            raise ValueError("Invalid PostgreSQL connection URL") from None
        if not options.get("host") or options.get("user") != "rs_api":
            raise ValueError("Configure a host and the rs_api runtime role")
        return value
