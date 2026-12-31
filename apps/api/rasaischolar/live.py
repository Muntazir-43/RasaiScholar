"""Checkpointed public read graph. Nodes consume validated receipts, never do remote I/O."""

from datetime import datetime
from typing import TypedDict
from uuid import uuid4, uuid5
from random import random

from langchain_core.runnables import RunnableLambda
from langgraph.graph import END, START, StateGraph
from psycopg.types.json import Jsonb

from .contracts import Budget, Match, Paper
from .openalex import SEEDS, Query, envelope, Receipt
from .research import grade, RELATED


class State(TypedDict):
    action: str
    topic: str
    tried: list[str]
    leads: list[dict]
    papers: dict[str, list[dict]]
    offset: int
    gap: str | None
    reason: str
    attempt: int


def initial(job):
    return State(
        action="plan",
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


def project(job, s):
    country = job["objective"]["country"]
    rows = []
    for lead in s["leads"]:
        author = lead["author"]
        papers = [Paper(**p) for p in s["papers"].get(author, [])]
        direct = lead["topic"] in job["objective"]["topics"]
        # No official role, opportunity or documented experience is inferred from a works query.
        score = 75 if direct else 50
        rows.append(
            Match(
                id=uuid5(job["id"], author),
                professor_id=author,
                name=lead["name"],
                institution=SEEDS[country][lead["institution"]][0],
                institution_id=lead["institution"],
                source_work=lead["paper"]["work_id"],
                topic=lead["topic"],
                topic_grade=score,
                experience_grade=0,
                fit=grade(score, 0),
                reason=("Direct" if direct else "Related")
                + " topic search · affiliation on a published work",
                funding="unknown",
                recruitment="unknown",
                eligibility="unknown",
                contact="unverified",
                checked_at=datetime.fromisoformat(lead["checked_at"]),
                source="OpenAlex",
                papers=papers,
                block_reason="Role and contact unverified",
            )
        )
    rows.sort(key=lambda r: (not r.papers, -r.topic_grade, -len(r.papers), r.professor_id))
    return [r.model_dump(mode="json") for r in rows[:10]]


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
            for item in r["items"]:
                if item["author"] not in seen and len(leads) < 20:
                    seen.add(item["author"])
                    leads.append({**item, "topic": s["topic"], "checked_at": r["checked_at"]})
            budget["raw_hits"] += r["raw_hits"]
            budget["screened"] = max(budget["screened"], len(leads))
            return dict(
                base,
                action="assess",
                leads=leads,
                tried=s["tried"] + [s["topic"]],
                reason="affiliation_on_work",
            )
        papers = dict(s["papers"])
        for row in r["items"]:
            author = row["author"]
            lead = next(x for x in s["leads"] if x["author"] == author)
            if lead["name"].casefold() != row["name"].casefold():
                base["gap"] = "IDENTITY_CONFLICT"
                continue
            papers.setdefault(author, []).append(row["paper"])
        offset = s["offset"] + len(query_for(s, obj).pairs)
        return dict(
            base,
            papers=papers,
            offset=offset,
            action="papers" if offset < len(s["leads"]) else "rank",
            reason="author_and_institution_checked",
        )

    def rank(s):
        gap = s["gap"]
        if not gap and any(not s["papers"].get(x["author"]) for x in s["leads"]):
            gap = "EVIDENCE_GAP"
        return {"action": "end", "reason": "provisional_leads", "gap": gap}

    graph = StateGraph(State)
    graph.add_edge(START, "plan")
    for key, fn in (
        ("plan", plan),
        ("discover", read),
        ("assess", assess),
        ("papers", read),
        ("rank", rank),
    ):
        graph.add_node(key, RunnableLambda(fn))
        graph.add_conditional_edges(key, lambda s: END if s["action"] == "end" else s["action"])
    return graph.compile(checkpointer=saver)


def prepare(db, job, s, now):
    q = query_for(s, job["objective"])
    key = Jsonb({"registry": "oa-1", **q.payload()})
    op = uuid5(job["id"], q.tool + ":" + str(s["offset"]) + ":" + s["topic"])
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
        group, limit = ("searches", 3) if q.tool == "W01" else ("batches", 4)
        if b[group] >= limit:
            return {"error": "BUDGET_STOP"}, now
        b[group] += 1
    if cached:
        b["cache_hits"] += 1
        return {
            **Receipt.model_validate(cached["receipt"]).model_dump(mode="json"),
            "cached": True,
        }, now
    n = len(q.pairs or [1])
    if b["external_requests"] + n > 32 or b["dispatches"] >= 16:
        return {"error": "BUDGET_STOP"}, now
    b["external_requests"] += n
    b["dispatches"] += 1
    req = envelope(q, uuid5(job["id"], "public"), op, uuid4(), s["attempt"])
    db.execute(
        """insert into rs_private.public_read(owner_id,job_id,operation_id,attempt,
        request_id,tool,query_key) values (%s,%s,%s,%s,%s,%s,%s)""",
        (job["owner_id"], job["id"], op, s["attempt"], req.request_id, q.tool, key),
    )
    return (q, req), now


def advance_local(db, job, now, saver, commit):
    ctx = {}
    graph = graph_for(job, saver, ctx)
    config = {"configurable": {"thread_id": str(job["id"])}, "recursion_limit": 48}
    saved = graph.get_state(config)
    s = saved.values or initial(job)
    stage = s["action"]
    tool = None
    started = now
    if stage in ("discover", "papers"):
        tool = "W01" if stage == "discover" else "W02"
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
        job["results"] = project(job, state)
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
