"""Bounded public metadata contract and isolated n8n client. Never accepts a URL from an applicant."""

from email.utils import parsedate_to_datetime
import json
import re
import sqlite3
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Literal
from uuid import UUID

import httpx
from dotenv import dotenv_values
from pydantic import Field, ValidationError

from .config import ROOT
from .contracts import Country, Topic, PublicationContext
from .models import Contract
from .research import recent

SEEDS = json.loads(Path(__file__).with_name("institutions.json").read_text(encoding="utf-8-sig"))
STOP = datetime(2027, 1, 9, 11, tzinfo=timezone.utc)
MAX_BYTES = 256 * 1024


class Pair(Contract):
    author: str = Field(pattern=r"^A[0-9]{1,15}$")
    institution: str = Field(pattern=r"^I[0-9]{1,15}$")


class Query(Contract):
    country: Country
    topic: Topic
    remaining: int | None = Field(None, ge=1, le=20, strict=True)
    pairs: list[Pair] | None = Field(None, min_length=1, max_length=5)

    @property
    def tool(self):
        return "W01" if self.remaining else "W02"

    def payload(self):
        rows = self.pairs or []
        if bool(rows) == bool(self.remaining) or len({x.author for x in rows}) != len(rows):
            raise ValueError("Invalid query")
        if any(x.institution not in SEEDS[self.country] for x in rows):
            raise ValueError("Unknown institution")
        return self.model_dump(exclude_none=True)


class Work(PublicationContext):
    work_id: str = Field(pattern=r"^W[0-9]{1,15}$")
    title: str = Field(min_length=1, max_length=600, pattern=r"^[^\p{Cc}]+$")
    published: date
    doi: str | None = Field(max_length=300, pattern=r'^https://doi\.org/10\.\d{4,9}/[^\s<>"\\]+$')
    access: Literal["metadata only", "abstract only"]


class Evidence(Pair):
    name: str = Field(min_length=1, max_length=160, pattern=r"^[^\p{Cc}]+$")
    paper: Work


class Request(Contract):
    v: Literal[1] = 1
    registry_version: Literal["oa-1"] = "oa-1"
    request_id: UUID
    operation_id: UUID
    run_ref: UUID
    issued_at: int
    expires_at: int
    tool: Literal["W01", "W02"]
    attempt: int = Field(ge=1, le=3, strict=True)


class Receipt(Request):
    items: list[Evidence] = Field(max_length=20)
    errors: list[Literal["TIMEOUT", "RATE_LIMIT", "SCHEMA_INVALID", "SOURCE_BLOCKED"]] = Field(
        max_length=5
    )
    outcome: Literal["ok", "partial", "error"]
    checked_at: datetime
    elapsed_ms: int = Field(ge=0, le=90000)
    requests: int = Field(ge=1, le=5)
    credits: int = Field(ge=0, le=10000)
    remaining: int | None = Field(ge=0)
    retry_after_s: int = Field(ge=0, le=86400)
    raw_hits: int = Field(ge=0, le=5000)


def envelope(query, ref, operation, request_id, attempt):
    now = int(time.time() * 1000)
    return Request(
        tool=query.tool,
        run_ref=ref,
        operation_id=operation,
        request_id=request_id,
        attempt=attempt,
        issued_at=now,
        expires_at=now + 60000,
    )


def parse(raw, req, query, now):
    if len(raw) > MAX_BYTES:
        raise ValueError("Response limit")
    r = Receipt.model_validate_json(raw, strict=True)
    if not {"v", "registry_version"}.issubset(r.model_fields_set) or any(
        getattr(req, k) != getattr(r, k) for k in Request.model_fields
    ):
        raise ValueError("Wrong operation")
    checked = r.checked_at
    if (
        not checked.tzinfo
        or not req.issued_at - 5000 <= checked.timestamp() * 1000 <= now.timestamp() * 1000 + 5000
        or not req.issued_at <= now.timestamp() * 1000 < req.expires_at
    ):
        raise ValueError("Expired")
    pairs = {(x.author, x.institution) for x in query.pairs or []}
    if (
        r.requests != max(1, len(pairs))
        or len(r.errors) > r.requests
        or r.outcome != (("partial" if r.items else "error") if r.errors else "ok")
        or len(r.items) > (query.remaining or len(pairs) * 3)
    ):
        raise ValueError("Invalid batch")
    seen, counts = set(), {}
    for x in r.items:
        w = x.paper
        key = (x.author, w.doi or w.work_id) if pairs else x.author
        counts[x.author] = counts.get(x.author, 0) + 1
        if (
            x.institution not in SEEDS[query.country]
            or not recent(w.published, now.date())
            or pairs
            and (x.author, x.institution) not in pairs
            or key in seen
            or counts[x.author] > 3
            or not x.name.strip()
            or not w.title.strip()
        ):
            raise ValueError("Invalid evidence")
        seen.add(key)
    return r


def local_config():
    values = dotenv_values(ROOT / ".env", interpolate=False, encoding="utf-8-sig")
    cfg = json.loads((ROOT / "private/rs-cloud.json").read_text(encoding="utf-8-sig"))
    origin = (values.get("RS_N8N_ORIGIN") or "").rstrip("/")
    keys = {k: values.get("RS_" + k + "_KEY") or "" for k in ("W01", "W02")}
    if (
        origin != cfg["origin"]
        or not re.fullmatch(r"https://[a-z0-9-]+\.app\.n8n\.cloud", origin)
        or len(set(keys.values())) != 2
        or any(not re.fullmatch("[a-fA-F0-9]{64}", v) for v in keys.values())
        or any(not re.fullmatch("[a-f0-9]{32}", cfg[k]) for k in keys)
    ):
        raise ValueError("Integration disabled")
    return cfg, keys


def reserve(db_path, count, now):
    """Persistent local quota fence across disposable stack resets. No private inputs."""
    if now >= STOP or not 0 <= count <= 5:
        return False
    day = (now - timedelta(hours=7, minutes=36)).date().isoformat()
    db = sqlite3.connect(db_path)
    try:
        with db:
            db.execute("begin immediate")
            db.execute(
                """create table if not exists usage
                (day text, at real, calls integer, used integer, balance integer, wait_until real)"""
            )
            total, n, after, previous = db.execute(
                """select count(*),
                coalesce(sum(case when day=? then calls else 0 end),0),
                coalesce(max(wait_until),0),coalesce(max(at),0) from usage""",
                (day,),
            ).fetchone()
            # Respect the latest observed free balance even if another client used the account.
            # Unknown spend after that observation counts at the full reserved request cost.
            last = db.execute(
                """select rowid,balance,used,calls from usage
                where day=? and used is not null order by rowid desc limit 1""",
                (day,),
            ).fetchone()
            if last:
                pending = db.execute(
                    "select coalesce(sum(calls),0) from usage where day=? and rowid>?",
                    (day, last[0]),
                ).fetchone()[0]
                if last[1] is None or last[1] < (pending + count) * 10 or last[2] > last[3] * 10:
                    return False
            # Preserve the shared provider ledger. Hold 80/240 outside the worker for QA and the demo.
            db.execute("create table if not exists phase7 (reservation integer primary key)")
            attempted=db.execute("select count(*) from phase7").fetchone()[0]
            if attempted >= 160 or n + count > 900 or now.timestamp() < after:
                return False
            if count and previous > now.timestamp() + 1:
                return False
            if count and now.timestamp() - previous < 1.1:
                time.sleep(1.1 - (now.timestamp() - previous))
            entry = db.execute(
                "insert into usage values(?,?,?,null,null,0)", (day, time.time(), count)
            )
            db.execute('insert into phase7 values(?)',(entry.lastrowid,))
        return entry.lastrowid
    finally:
        db.close()


def dispatch(query, req):
    """Called only after the Postgres reservation commits. Errors never contain a remote body."""
    path = ROOT / "private/phase4.sqlite"
    payload = {**req.model_dump(mode="json"), "payload": query.payload()}
    count = len(query.pairs or [1])
    try:
        cfg, keys = local_config()
        reservation = reserve(path, count, datetime.now(timezone.utc))
        if not reservation:
            return {"error": "BUDGET_STOP"}
        url = cfg["origin"] + "/webhook/" + cfg[req.tool]
        key = keys[req.tool]
        with httpx.Client(timeout=46, trust_env=False, follow_redirects=False) as client:
            # Calibrate against this exact TLS origin without modifying the system clock
            # or widening the remote validity window. Never forward the key on this HEAD.
            tick = time.monotonic()
            sync = client.head(
                cfg["origin"] + "/healthz", timeout=5, headers={"Cache-Control": "no-cache"}
            )
            ref = parsedate_to_datetime(sync.headers["date"]).timestamp()
            if (
                sync.status_code != 200
                or sync.headers.get("age", "0") != "0"
                or abs(time.time() - ref) > 180
                or time.monotonic() - tick > 5
            ):
                return {"error": "CLOCK_ERROR"}
            req = req.model_copy(
                update={"issued_at": int(ref * 1000), "expires_at": int(ref * 1000) + 60000}
            )
            payload.update(req.model_dump(mode="json"))
            with client.stream("POST", url, headers={"X-Rasai-Key": key}, json=payload) as resp:
                status = resp.status_code
                if status != 200:
                    if status == 429:
                        delay = resp.headers.get("retry-after", "")
                        return {
                            "error": "RATE_LIMIT",
                            "status": status,
                            "retry_after_s": (
                                int(delay) if delay.isdigit() and len(delay) <= 5 else 60
                            ),
                        }
                    return {
                        "error": (
                            "UNAUTHORIZED"
                            if status in (401, 403)
                            else "TIMEOUT" if status >= 500 else "BAD_INPUT"
                        ),
                        "status": status,
                    }
                if resp.headers.get("content-type", "").split(";")[0] != "application/json":
                    return {"error": "SCHEMA_INVALID", "status": status}
                raw = bytearray()
                for chunk in resp.iter_bytes(chunk_size=16384):
                    raw.extend(chunk)
                    if len(raw) > MAX_BYTES:
                        return {"error": "SCHEMA_INVALID"}
        receipt = parse(
            bytes(raw),
            req,
            query,
            datetime.fromtimestamp(ref + time.monotonic() - tick, timezone.utc),
        )
        db = sqlite3.connect(path)
        try:
            with db:
                db.execute(
                    """update usage set used=?,balance=?,wait_until=?
                    where rowid=?""",
                    (
                        receipt.credits,
                        receipt.remaining,
                        time.time() + receipt.retry_after_s,
                        reservation,
                    ),
                )
        finally:
            db.close()
        return receipt.model_dump(mode="json")
    except httpx.HTTPError:
        return {"error": "TIMEOUT"}
    except (ValidationError, ValueError, TypeError, KeyError):
        return {"error": "SCHEMA_INVALID"}
    except (OSError, sqlite3.Error):
        return {"error": "CONFIGURATION"}
