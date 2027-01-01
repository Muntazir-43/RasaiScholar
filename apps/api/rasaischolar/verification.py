"""The W03 boundary sees curated public facts only. No arbitrary destinations or free-form input."""

import json
import re
import sqlite3
import time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from typing import Literal
from uuid import UUID, uuid4

import httpx
from dotenv import dotenv_values
from pydantic import Field

from . import official, openalex
from .config import ROOT
from .models import Contract
from .ranking import alias, disputed


class Batch(Contract):
    tool: Literal["W03"] = "W03"
    sources: list[str] = Field(min_length=1, max_length=2)

    def payload(self):
        if len(set(self.sources)) != len(self.sources) or any(
            s not in official.REGISTRY for s in self.sources
        ):
            raise ValueError("Invalid registry source")
        return {"sources": self.sources}


class Envelope(Contract):
    v: Literal[1]
    tool: Literal["W03"]
    registry_version: Literal["faculty-1"]
    operation_id: UUID
    request_id: UUID
    run_ref: UUID
    attempt: int = Field(ge=1, le=3)
    issued_at: int
    expires_at: int


class Finding(Contract):
    source: str
    author: str
    status: Literal["professor", "conflict", "unavailable"]
    role: Literal["Professor"] | None
    email: str | None


class Result(Envelope):
    checked_at: datetime
    items: list[Finding] = Field(min_length=1, max_length=2)


def envelope(ref, op, attempt):
    return Envelope(
        v=1,
        tool="W03",
        registry_version="faculty-1",
        operation_id=op,
        request_id=uuid4(),
        run_ref=ref,
        attempt=attempt,
        issued_at=0,
        expires_at=0,
    )


def sources(state):
    found = []
    for src, r in official.REGISTRY.items():
        for lead in state["leads"]:
            if (
                r["author"] == lead["author"]
                and r["institution"] == lead["institution"]
                and r["work"] == lead["paper"]["work_id"]
                and alias(r["name"]) == alias(lead["name"])
                and r["author"] not in state.get("conflicts", [])
                and not disputed(r["author"], r["work"])
            ):
                found.append(src)
    return found


def configuration():
    cfg, other = openalex.local_config()
    key = (
        dotenv_values(ROOT / ".env", interpolate=False, encoding="utf-8-sig").get("RS_W03_KEY")
        or ""
    )
    path = json.loads((ROOT / "private/rs-w03.json").read_text(encoding="utf8"))["W03"]
    if (
        not re.fullmatch(r"[a-f0-9]{32}", path)
        or not re.fullmatch(r"[A-Fa-f0-9]{64}", key)
        or key in other.values()
        or path in cfg.values()
    ):
        raise ValueError("Configuration")
    return cfg["origin"], path, key


def pack(source, fragment):
    row = official.REGISTRY[source]
    return {"source": source, **{k: row[k] for k in ("author", "institution", "work")}, **fragment}


def parse(raw, request, payload, now):
    response = Result.model_validate_json(raw, strict=True)
    at = response.checked_at
    if (
        not at.tzinfo
        or any(getattr(request, k) != getattr(response, k) for k in Envelope.model_fields)
        or not request.issued_at <= now * 1000 < request.expires_at
        or not request.issued_at - 5000 <= at.timestamp() * 1000 <= (now + 5) * 1000
        or len(response.items) != len(payload)
    ):
        raise ValueError("Correlation failed")
    verdicts = {}
    for sent, item in zip(payload, response.items, strict=True):
        if item.source != sent["source"] or item.author != sent["author"]:
            raise ValueError("Wrong pair")
        record = official.REGISTRY[item.source]
        verdict = {"identity": item.status}
        if item.status == "professor":
            if (
                sent["identity"] != record["identity"]
                or sent["position"] != record["position"]
                or any(sent[k] != record[k] for k in ("author", "work", "institution"))
                or item.role != "Professor"
                or item.email
                and (
                    not record["contact"]
                    or item.email != sent["contact"]
                    or not re.fullmatch(
                        r"[a-zA-Z0-9._+-]+@" + re.escape(record["domain"]), item.email, re.I
                    )
                )
            ):
                raise ValueError("Unsupported official claim")
            publisher = next(
                s[record["institution"]][0]
                for s in openalex.SEEDS.values()
                if record["institution"] in s
            )
            verdict["evidence"] = dict(
                publisher=publisher,
                url=record["url"],
                checked_at=at.isoformat(),
                snippet=record["identity"]
                + (
                    " · " + record["position"]
                    if record["position"] not in record["identity"]
                    else ""
                ),
                basis="Reviewed name, institution and work "
                + record["work"]
                + " · "
                + record["field"],
                role="Associate professor" if record["position"] in ("\u526f\u6559\u6388", "Associate Professor") else item.role,
                email=item.email,
            )
        elif item.email or item.role:
            raise ValueError("Unverified claim")
        verdicts[item.author] = verdict
    return {"outcome": "ok", "verdicts": verdicts}


def exchange(req, payload, config):
    origin, path, key = config
    with httpx.Client(trust_env=False, follow_redirects=False, timeout=9) as client:
        start = time.monotonic()
        sync = client.head(origin + "/healthz", timeout=5, headers={"Cache-Control": "no-cache"})
        ref = parsedate_to_datetime(sync.headers["date"]).timestamp()
        if (
            sync.status_code != 200
            or sync.headers.get("age", "0") != "0"
            or abs(time.time() - ref) > 180
            or time.monotonic() - start > 5
        ):
            return {"error": "CLOCK_ERROR"}
        signed = req.model_copy(
            update={"issued_at": int(ref * 1000), "expires_at": int(ref * 1000) + 60000}
        )
        body = {**signed.model_dump(mode="json"), "payload": payload}
        with client.stream(
            "POST", origin + "/webhook/" + path, json=body, headers={"X-Rasai-Key": key}
        ) as r:
            if r.status_code != 200:
                return {
                    "error": {401: "UNAUTHORIZED", 403: "UNAUTHORIZED", 429: "RATE_LIMIT"}.get(
                        r.status_code, "TIMEOUT" if r.status_code >= 500 else "BAD_INPUT"
                    ),
                    "status": r.status_code,
                }
            if r.headers.get("content-type", "").split(";")[0] != "application/json":
                raise ValueError("Invalid media")
            raw = bytearray()
            for chunk in r.iter_bytes(chunk_size=4096):
                raw.extend(chunk)
                if len(raw) > 16384 or time.monotonic() - start > 15:
                    raise ValueError("Response limit")
        return parse(bytes(raw), signed, payload, ref + time.monotonic() - start)


def dispatch(batch, req):
    try:
        cfg = configuration()
        batch.payload()
        if not openalex.reserve(ROOT / "private/phase4.sqlite", 0, datetime.now(timezone.utc)):
            return {"error": "BUDGET_STOP"}
        payload = [pack(s, official.fragment(s)) for s in batch.sources]
        return exchange(req, payload, cfg)
    except httpx.HTTPError:
        return {"error": "TIMEOUT"}
    except (OSError, sqlite3.Error):
        return {"error": "CONFIGURATION"}
    except (ValueError, KeyError, TypeError, OverflowError):
        return {"error": "SCHEMA_INVALID"}
