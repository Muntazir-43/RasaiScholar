"""Closed vocabularies keep private text out of research tools and receipts."""
from datetime import datetime, date
from typing import Literal, Annotated
from uuid import UUID

from pydantic import Field, field_validator, model_validator

from .models import Contract

Topic = Literal["NLP", "ML", "AI", "Computer vision", "Software engineering", "Systems", "Security", "Databases"]
Country = Literal["CN", "KR", "JP"]
Status = Literal["queued", "running", "completed", "partial", "failed", "cancelled"]
Funding = Literal["unknown", "active grant", "funded opening"]
Recruitment = Literal["unknown", "recruiting", "not accepting"]
Contact = Literal["unverified", "fixture verified", "verified"]
Eligibility = Literal["unknown", "incompatible"]
TERMINAL = {"completed", "partial", "failed", "cancelled"}


class Objective(Contract):
    country: Country
    degree: Literal["MS", "PhD"]
    topics: list[Topic] = Field(min_length=1, max_length=8)
    year: int = Field(strict=True, ge=2026, le=2040)
    term: Literal["Spring", "Autumn"]
    funding: Literal["required", "preferred", "open"]

    @field_validator("topics")
    @classmethod
    def distinct(cls, topics):
        if len(topics) != len(set(topics)):
            raise ValueError("Repeated topic")
        return topics


Mode = Literal["fixture", "live"]


class Research(Contract):
    mode: Mode = "fixture"
    revision_id: UUID
    objective: Objective


class Approval(Contract):
    review_id: UUID
    subject: str = Field(min_length=1,max_length=240)
    body: str = Field(min_length=1,max_length=2500)


class ReviewRequest(Contract):
    revision_id: UUID
    regenerate: UUID | None = None


class Review(Contract):
    id: UUID
    match_id: UUID
    professor: str
    recipient: str
    subject: str
    body: str
    source: str
    paper: str
    basis: str
    alternates: list[str]
    signoffs: list[str]
    regenerated: bool
    method: str


class Outreach(Contract):
    run_id: UUID
    revision_id: UUID
    match_ids: list[UUID] = Field(min_length=1, max_length=5)
    approved: Literal[True]
    connection_version: Literal["fixture-only"] | UUID
    approvals:list[Approval]=Field(default_factory=list,max_length=5)
    destination:Literal["self","verified","off"]="off"

    @field_validator("approved", mode="before")
    @classmethod
    def explicit(cls, value):
        if value is not True:
            raise ValueError("Approval required")
        return value

    @field_validator("match_ids")
    @classmethod
    def unique(cls, values):
        if len(values) != len(set(values)):
            raise ValueError("Duplicate match")
        return sorted(values)


class Budget(Contract):
    tools: int = Field(default=0, ge=0, le=16)
    searches: int = Field(default=0, ge=0, le=3)
    refinements: int = Field(default=0, ge=0, le=2)
    retries: int = Field(default=0, ge=0, le=2)
    screened: int = Field(default=0, ge=0, le=20)
    raw_hits: int = Field(default=0, ge=0)
    model_calls: int = Field(default=0, ge=0, le=8)
    input_tokens: int = Field(default=0, ge=0, le=32000)
    output_tokens: int = Field(default=0, ge=0, le=6000)
    external_requests: int = Field(default=0, ge=0, le=32)
    provider: Mode = "fixture"
    dispatches: int = Field(default=0, ge=0, le=16)
    batches: int = Field(default=0, ge=0, le=4)
    verifications: int = Field(default=0, ge=0, le=6)
    official_requests: int = Field(default=0, ge=0, le=28)
    credits: int = Field(default=0, ge=0)
    cache_hits: int = Field(default=0, ge=0)

    @model_validator(mode="after")
    def local_only(self):
        if self.provider == "fixture" and (self.external_requests or self.dispatches):
            raise ValueError("External calls disabled")
        return self


ResearchTerm = Literal["antibody", "biosignal", "cancer", "chemistry", "classification", "clinical", "concrete", "detection", "diagnosis", "diagnostic", "electronic", "energy", "evaluation", "finance", "financial", "forecasting", "groundwater", "health", "hospital", "imaging", "language", "materials", "medical", "molecular", "multilingual", "optimization", "patient", "polymer", "prediction", "retrieval", "risk", "segmentation", "sensor", "software", "speech", "testing", "text", "translation", "turbulence", "vision", "wearable"]


class PublicationContext(Contract):
    access: Literal["metadata only", "abstract only"] = "metadata only"
    context: list[ResearchTerm] = Field(default_factory=list, max_length=8)

    @model_validator(mode="after")
    def bounded_terms(self):
        if len(set(self.context)) != len(self.context) or self.context and self.access != "abstract only":
            raise ValueError("Invalid research terms")
        return self


class Paper(PublicationContext):
    work_id: str
    title: str
    published: date
    doi: str | None = None


class Evidence(Contract):
    publisher: str
    url: str
    checked_at: datetime
    snippet: str
    basis: str
    role: str
    email: str | None
    expires: date | None = None


class Scholarship(Contract):
    country: Country
    name: str
    publisher: str
    url: str
    funding: str
    eligibility: str
    method: str
    letter: str
    intake: str
    deadline: str | None
    closes: date | None
    institution_id: str | None
    degrees: list[str]
    checked: date
    status: Literal["review cycle","expired","stale"] = "review cycle"


class Selection(Contract):
    revision_id: UUID
    match_ids: list[UUID] = Field(max_length=5)

    @field_validator("match_ids")
    @classmethod
    def distinct(cls, values):
        if len(set(values)) != len(values):
            raise ValueError("Duplicate match")
        return values


class Match(Contract):
    identity: Literal["author","professor","conflict","stale","unavailable"] = "author"
    evidence: Evidence | None = None
    supporting_work: str | None = None
    selected: bool = False
    institution_id: str | None = None
    source_work: str | None = None
    id: UUID
    professor_id: str
    name: str
    institution: str
    topic: Topic
    topic_grade: int = Field(ge=0, le=100)
    experience_grade: int = Field(ge=0, le=100)
    fit: int = Field(ge=0, le=100)
    reason: str
    funding: Funding
    recruitment: Recruitment
    eligibility: Eligibility
    contact: Contact
    checked_at: datetime
    source: str
    papers: list[Paper] = Field(max_length=3)
    block_reason: str | None


class Matches(Contract):
    routes: list[Scholarship] = Field(default_factory=list)
    mode: Mode = "fixture"
    total: int
    filtered: int
    items: list[Match] = Field(max_length=10)


class Job(Contract):
    id: UUID
    kind: Literal["research", "outreach"]
    revision_id: UUID
    revision_number: int
    objective: Objective
    state: Status
    stage: str
    queued_at: datetime
    started_at: datetime | None
    finished_at: datetime | None
    deadline: datetime
    budget: Budget
    count: int
    error_code: str | None
    retry_of: UUID | None
    can_retry: bool
    mode: Mode = "fixture"


class History(Contract):
    items: list[Job]
    total: int
    next_cursor: UUID | None


class Item(Contract):
    id: UUID
    match_id: UUID
    state: Literal["queued", "blocked", "cancelled", "failed","coordinating","writing","created","reconciliation_required","reconnect_required"]
    professor: str | None = None
    created_at: datetime | None = None
    mailbox: str | None = None
    version: UUID | None = None
    reason: str | None


class OutreachStatus(Job):
    items: list[Item]
    run_id: UUID


class Accepted(Contract):
    run_id: UUID
    state: Status
    status_url: str
    mode: Mode = "fixture"


class AcceptedOutreach(Contract):
    job_id: UUID
    item_ids: list[UUID]
    state: Status
    status_url: str
    mode: Literal["fixture"] = "fixture"


class Event(Contract):
    seq: int
    stage: str
    tool: str | None
    purpose_code: str
    outcome: str
    counts: dict[str, int]
    started_at: datetime
    finished_at: datetime
    elapsed_ms: int
    error_code: str | None
    attempts: int
    budget: Budget


class Events(Contract):
    items: list[Event]
    next_seq: int


class Connection(Contract):
    connected: bool = False
    available: bool = False
    reason: str | None = "OAUTH_DISABLED"
    label: str | None = None
    version: UUID | None = None
    target: Literal["off","self","verified"]="off"
    remaining: int=0


class ConsentStart(Contract):
    return_to: Literal["settings", "drafts"]


class ConsentURL(Contract):
    url: str


class SearchInput(Contract):
    country: Country
    topics: list[Topic] = Field(min_length=1, max_length=8)
    strategy: Literal["direct", "related"]
    remaining: int = Field(ge=1, le=20)


class Plan(Contract):
    action: Literal["discover", "target", "refine", "rank"]


class Batch(Contract):
    ids: list[Annotated[str, Field(pattern=r"^F[0-9]{2}$")]] = Field(min_length=1, max_length=20)


class Envelope(Contract):
    """Future tool correlation only. This module cannot dispatch a webhook."""
    version: Literal[1]
    operation_id: UUID
    request_id: UUID
    attempt: int = Field(strict=True, ge=1, le=3)
    issued_at: datetime
    expires_at: datetime
    tool: Literal["W01", "W02", "W03", "W04"]

    @model_validator(mode="after")
    def lifetime(self):
        if not self.issued_at.tzinfo or not self.expires_at.tzinfo or not (
                0 < (self.expires_at-self.issued_at).total_seconds() <= 90):
            raise ValueError("Invalid validity window")
        return self


class Coordination(Envelope):
    tool: Literal["W04"]
    item: UUID
    challenge: UUID
    action: Literal["create_draft"]


class Receipt(Contract):
    request_id: UUID
    operation_id: UUID
    attempt: int
    item: UUID
    challenge: UUID
    decision: Literal["allow", "deny"]

    def corresponds(self, request: Coordination, now: datetime) -> bool:
        # Correlation alone never authorizes a mailbox action.
        return (request.issued_at <= now < request.expires_at and self.decision == "allow"
                and all(getattr(self, key) == getattr(request, key)
                        for key in ("request_id", "operation_id", "attempt", "item", "challenge")))
