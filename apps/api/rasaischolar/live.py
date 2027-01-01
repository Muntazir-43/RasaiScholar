"""Checkpointed public read graph. Nodes consume validated receipts, never do remote I/O."""

from typing import TypedDict
from uuid import uuid4, uuid5
from random import random

from langchain_core.runnables import RunnableLambda
from langgraph.graph import END, START, StateGraph
from psycopg.types.json import Jsonb

from .contracts import Budget
from .openalex import Query, envelope, Receipt
from .research import RELATED
from . import ranking, store, verification


class State(TypedDict):
    action: str
    topic: str
    tried: list[str]
    leads: list[dict]
    papers: dict[str, list[dict]]
    offset: int
    gap: str | None
    reason: str
    verdicts: dict[str, dict]
    verified_offset: int
    conflicts: list[str]
    attempt: int


def initial(job):
    return State(
        action="plan",
        conflicts=[],
        verdicts={},
        verified_offset=0,
        topic=job["objective"]["topics"][0],
        tried=[],
        leads=[],
        papers={},
        offset=0,
        gap=None,
        reason="start",
        attempt=1,
    )


def query_for(s, obj):
    params = dict(topic=s["topic"], country=obj["country"])
    if s["action"] == "verify":
        i = s["verified_offset"]
        return verification.Batch(sources=verification.sources(s)[i : i + 2])
    if s["action"] == "discover":
        return Query(**params, remaining=20 - len(s["leads"]))
    pending = s["leads"][s["offset"] :]
    topic = pending[0]["topic"]
    batch = []
    for x in pending[:5]:
        if x["topic"] != topic:
            break
        batch.append(dict(author=x["author"], institution=x["institution"]))
    return Query(country=obj["country"], topic=topic, pairs=batch)


def next_topic(obj, tried):
    topics = obj["topics"]
    choices = topics + [RELATED[t] for t in topics if t in RELATED]
    return next((t for t in choices if t not in tried), None)


def graph_for(job, saver, context):
    obj = job["objective"]
    budget = job["budget"]

    def plan(s):
        return {"action": "discover", "reason": "approved_institutions"}

    def assess(s):
        topic = next_topic(obj, s["tried"])
        if len(s["leads"]) < 5 and topic and budget["refinements"] < 2 and budget["searches"] < 3:
            budget["refinements"] += 1
            return {"action": "discover", "topic": topic, "reason": "weak_coverage"}
        return {"action": "papers" if s["leads"] else "rank", "reason": "coverage_reviewed"}

    def read(s):
        r = context["receipt"]
        error = r.get("error")
        if not error and r["errors"]:
            error = r["errors"][0]
        if error and not r.get("items"):
            if (
                error in {"TIMEOUT", "RATE_LIMIT"}
                and budget["retries"] < 2
                and s["attempt"] < 3
                and r.get("retry_after_s", 0) <= 20
            ):
                budget["retries"] += 1
                return {
                    "attempt": s["attempt"] + 1,
                    "action": s["action"],
                    "reason": "backoff",
                    "gap": s["gap"],
                }
            return {"action": "rank", "gap": error, "reason": "source_stopped"}
        base = {"gap": error or s["gap"], "attempt": 1}
        if s["action"] == "discover":
            leads = list(s["leads"])
            seen = {x["author"] for x in leads}
            conflicts = list(s.get("conflicts", []))
            for item in r["items"]:
                if any(
                    x["author"] == item["author"]
                    and (
                        x["institution"] != item["institution"]
                        or ranking.alias(x["name"]) != ranking.alias(item["name"])
                    )
                    for x in leads
                ):
                    conflicts.append(item["author"])
                if item["author"] not in seen and len(leads) < 20:
                    seen.add(item["author"])
                    leads.append({**item, "topic": s["topic"], "checked_at": r["checked_at"]})
            budget["raw_hits"] += r["raw_hits"]
            budget["screened"] = max(budget["screened"], len(leads))
            return dict(
                base,
                action="assess",
                leads=leads,
                conflicts=conflicts,
                tried=s["tried"] + [s["topic"]],
                reason="affiliation_on_work",
            )
        papers = dict(s["papers"])
        conflicts = list(s.get("conflicts", []))
        for row in r["items"]:
            author = row["author"]
            lead = next(x for x in s["leads"] if x["author"] == author)
            if not ranking.alias(lead["name"]) or ranking.alias(lead["name"]) != ranking.alias(
                row["name"]
            ):
                conflicts.append(author)
                base["gap"] = "IDENTITY_CONFLICT"
                continue
            papers.setdefault(author, []).append(row["paper"])
        offset = s["offset"] + len(query_for(s, obj).pairs)
        return dict(
            base,
            papers=papers,
            conflicts=conflicts,
            offset=offset,
            action=(
                "papers"
                if offset < len(s["leads"])
                else ("verify" if verification.sources({**s, "conflicts": conflicts}) else "rank")
            ),
            reason="author_and_institution_checked",
        )

    def verify(s):
        r = context["receipt"]
        error = r.get("error")
        if error == "TIMEOUT" and s["attempt"] < 3 and budget["retries"] < 2:
            budget["retries"] += 1
            return {"action": "verify", "attempt": s["attempt"] + 1, "reason": "backoff"}
        index = s["verified_offset"] + len(query_for(s, obj).sources)
        results = r.get("verdicts", {})
        gap = error or s["gap"]
        if any(v["identity"] != "professor" for v in results.values()):
            gap = gap or "EVIDENCE_GAP"
        return dict(
            action="verify" if not error and index < len(verification.sources(s)) else "rank",
            verdicts={**s["verdicts"], **results},
            verified_offset=index,
            attempt=1,
            reason="official_evidence_checked" if not error else "source_stopped",
            gap=gap,
        )

    def rank(s):
        gap = s["gap"]
        if any(ranking.disputed(x["author"], x["paper"]["work_id"]) for x in s["leads"]):
            gap = gap or "IDENTITY_CONFLICT"
        if not gap and any(not s["papers"].get(x["author"]) for x in s["leads"]):
            gap = "EVIDENCE_GAP"
        return {"action": "end", "reason": "evidence_weighted_fit", "gap": gap}

    graph = StateGraph(State)
    graph.add_edge(START, "plan")
    for key, fn in (
        ("plan", plan),
        ("discover", read),
        ("assess", assess),
        ("papers", read),
        ("verify", verify),
        ("rank", rank),
    ):
        graph.add_node(key, RunnableLambda(fn))
        graph.add_conditional_edges(key, lambda s: END if s["action"] == "end" else s["action"])
    return graph.compile(checkpointer=saver)


def prepare(db, job, s, now):
    q = query_for(s, job["objective"])
    checking = q.tool == "W03"
    key = Jsonb({"registry": "faculty-2" if checking else "oa-terms-1", **q.payload()})
    op = uuid5(
        job["id"],
        q.tool + ":" + str(s["verified_offset"] if checking else s["offset"]) + ":" + s["topic"],
    )
    previous = db.execute(
        """select receipt,reserved_at from rs_private.public_read
        where job_id=%s and operation_id=%s and attempt=%s""",
        (job["id"], op, s["attempt"]),
    ).fetchone()
    if previous:
        # Ambiguous in-flight attempts are never silently re-dispatched.
        return previous["receipt"] or {"error": "INTERRUPTED"}, previous["reserved_at"]
    b = job["budget"]
    if b["tools"] >= 16 or (job["deadline"] - now).total_seconds() < 70:
        return {"error": "BUDGET_STOP"}, now
    cached = db.execute(
        """select receipt from rs_private.public_read where owner_id=%s
        and query_key=%s and tool=%s and receipt->>'outcome'='ok'
        and finished_at>clock_timestamp()-interval '12 hours'
        and (finished_at at time zone 'UTC')::date=(clock_timestamp() at time zone 'UTC')::date
        order by finished_at desc limit 1""",
        (job["owner_id"], key, q.tool),
    ).fetchone()
    b["tools"] += 1
    if s["attempt"] == 1:
        group, limit = (
            ("verifications", 6)
            if checking
            else (("searches", 3) if q.tool == "W01" else ("batches", 4))
        )
        if b[group] >= limit:
            return {"error": "BUDGET_STOP"}, now
        b[group] += 1
    if cached:
        b["cache_hits"] += 1
        if checking:
            return {**cached["receipt"], "cached": True}, now
        return {
            **Receipt.model_validate(cached["receipt"]).model_dump(mode="json"),
            "cached": True,
        }, now
    n = 2 * len(q.sources) if checking else len(q.pairs or [1])
    counter = "official_requests" if checking else "external_requests"
    if b[counter] + n > (28 if checking else 32) or b["dispatches"] >= 16:
        return {"error": "BUDGET_STOP"}, now
    b[counter] += n
    b["dispatches"] += 1
    ref = uuid5(job["id"], "public")
    req = (
        verification.envelope(ref, op, s["attempt"])
        if checking
        else envelope(q, ref, op, uuid4(), s["attempt"])
    )
    db.execute(
        """insert into rs_private.public_read(owner_id,job_id,operation_id,attempt,
        request_id,tool,query_key) values (%s,%s,%s,%s,%s,%s,%s)""",
        (job["owner_id"], job["id"], op, s["attempt"], req.request_id, q.tool, key),
    )
    return (q, req), now


def advance_local(db, job, now, saver, commit):
    job["budget"] = Budget.model_validate(job["budget"]).model_dump()
    ctx = {}
    graph = graph_for(job, saver, ctx)
    config = {"configurable": {"thread_id": str(job["id"])}, "recursion_limit": 48}
    saved = graph.get_state(config)
    s = saved.values or initial(job)
    stage = s["action"]
    tool = None
    started = now
    if stage in ("discover", "papers", "verify"):
        tool = {"discover": "W01", "papers": "W02", "verify": "W03"}[stage]
        result, started = prepare(db, job, s, now)
        if isinstance(result, tuple):
            commit(db, job, stage, "running", "request_reserved", now, tool=tool)
            return result
        if not result.get("cached"):
            job["budget"]["credits"] += result.get("credits", 0)
        ctx["receipt"] = result
    graph.invoke(None if saved.values else s, config, interrupt_after="*", durability="sync")
    state = graph.get_state(config).values
    job["budget"] = Budget.model_validate(job["budget"]).model_dump()
    if state["action"] == "end":
        facts = store.revision(db, job["owner_id"], job["revision_id"])["facts"]
        job["results"] = ranking.project(job, state, facts, now)
        outcome = ("partial" if job["results"] else "failed") if state["gap"] else "completed"
        return commit(db, job, stage, outcome, state["reason"], started, error=state["gap"])
    result = ctx.get("receipt", {})
    delay = 0
    if state["reason"] == "backoff":
        delay = max(result.get("retry_after_s", 0), 2 ** (state["attempt"] - 1) + random() / 2)
    reason = "public_cache" if result.get("cached") else state["reason"]
    error = result.get("error") or next(iter(result.get("errors", [])), None)
    return commit(
        db,
        job,
        stage,
        "queued" if delay else "running",
        reason,
        started,
        error=error,
        delay=delay,
        tool=tool,
    )
