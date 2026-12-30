from datetime import datetime
import re
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, SecretStr, StringConstraints, field_validator

POLICY = "privacy-v1"
Short = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=180,
                                         pattern=r"^[^\p{Cc}]+$")]
Entry = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000,
                                         pattern=r"^[^\p{Cc}]+$")]
Items = Annotated[list[Entry], Field(max_length=30)]


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)


class Consent(Contract):
    adult: Literal[True]
    consent: Literal[True]
    version: Literal["privacy-v1"]

    @field_validator("adult", "consent", mode="before")
    @classmethod
    def explicit_consent(cls, value):
        if value is not True:
            raise ValueError("Explicit attestation required")
        return value


class Erasure(Contract):
    confirmation: Literal["DELETE"]
    password: SecretStr = Field(min_length=1, max_length=128)


class Education(Contract):
    degree: Short | None
    field: Short | None
    institution: Short | None
    graduation: Short | None
    grade: Short | None
    scale: Short | None


class Facts(Contract):
    name: Short | None
    email: Short | None
    country: Short | None
    education: list[Education] = Field(max_length=10)
    skills: Items
    experience: Items
    projects: Items
    interests: Items
    thesis: Items
    publications: Items
    awards: Items
    certifications: Items
    competitions: Items
    links: Items

    @field_validator("email")
    @classmethod
    def valid_email(cls, value):
        if value and not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", value):
            raise ValueError("email")
        return value

    @field_validator("links")
    @classmethod
    def professional_urls(cls, values):
        from urllib.parse import urlsplit
        for value in values:
            url = urlsplit(value)
            if url.scheme != "https" or not url.hostname or url.username or url.query or url.fragment:
                raise ValueError("Use HTTPS links without credentials or parameters")
        return values


class Proposal(Contract):
    facts: Facts
    uncertain: list[str]
    missing: list[str]
    warnings: list[str]


class Confirmation(Contract):
    facts: Facts
    reviewed: Literal[True]
    base_revision_id: UUID | None
    origins: dict[Short, Literal["local", "corrected", "manual"]] = Field(max_length=400)

    @field_validator("reviewed", mode="before")
    @classmethod
    def explicit_review(cls, value):
        if value is not True:
            raise ValueError("Explicit review required")
        return value

    @field_validator("origins")
    @classmethod
    def field_names(cls, origins):
        for key in origins:
            if key in Facts.model_fields and key != "education":
                continue
            if not (re.fullmatch(r"education\.[0-9]\.[a-z]+", key)
                    and key.split(".")[-1] in Education.model_fields):
                raise ValueError("Unknown origin field")
        return origins

    @field_validator("facts")
    @classmethod
    def meaningful(cls, facts):
        if not any(row.degree for row in facts.education):
            raise ValueError("Add a degree")
        return facts


class Summary(Contract):
    id: UUID
    revision_number: int
    confirmed_at: datetime


class Revision(Summary):
    facts: Facts
    provenance: dict[str, str]


class Account(Contract):
    consent_version: str | None
    consented_at: datetime | None
    current_revision_id: UUID | None
    deleting: bool = False
