"""Short, owner-scoped transactions shared by admission and the worker."""
import os
from datetime import timedelta
from uuid import uuid4

from psycopg.types.json import Jsonb

from . import store
from .contracts import Budget, Job, Match, Outreach, TERMINAL
from .security import fail


def clock(db):
    return db.execute("select clock_timestamp() as t").fetchone()["t"]


def get(db, owner, kind, identifier, lock=False):
    row = db.execute("""select * from rs_private.job where owner_id=%s and kind=%s and id=%s"""
                     + (" for update" if lock else ""), (owner, kind, identifier)).fetchone()
    if not row:
        fail(404, "JOB_NOT_FOUND")
    return row


def retryable(job, now):
    return (job["kind"] == "research" and job["state"] in ("failed", "partial")
            and job["error_code"] in {"WORKER_FAILED", "TRANSIENT", "EVIDENCE_GAP"}
            and job["budget"]["retries"] < 2 and job["budget"]["searches"] < 3
            and job["budget"]["tools"] < 16 and job["deadline"] > now + timedelta(seconds=15))


def project(row, now):
    data = {k: row[k] for k in Job.model_fields if k in row}
    return Job(**data, count=len(row["results"] if row["kind"]=="research" else row["items"]),
               can_retry=retryable(row, now) and not row.get("retried", False))


def event(db, job, stage, purpose, outcome, start=None, *, tool=None, error=None, budget=None):
    # Writers hold the job row lock through the stage commit.
    now = clock(db)
    start = start or now
    usage = budget or job["budget"]
    db.execute("""insert into rs_private.step(owner_id,job_id,seq,stage,tool,purpose_code,outcome,
                counts,started_at,finished_at,elapsed_ms,error_code,attempts,budget)
                select %s,%s,coalesce(max(seq),0)+1,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s
                from rs_private.step where job_id=%s""",
               (job["owner_id"], job["id"], stage, tool, purpose, outcome,
                Jsonb({"screened":usage["screened"], "matches":len(job["results"]),"dispatches":usage.get("dispatches",0)}), start, now,
                max(0,int((now-start).total_seconds()*1000)), error, 1+usage["retries"],
                Jsonb(usage), job["id"]))


def eligible(match, now):
    if match.checked_at < now - timedelta(days=30):
        return "Stale evidence"
    return match.block_reason


def selected_items(db, owner, body, now):
    run = get(db, owner, "research", body.run_id)
    if run["mode"] != "fixture":
        fail(409,"INELIGIBLE_MATCH")
    if run["revision_id"] != body.revision_id or run["state"] not in ("completed", "partial"):
        fail(409, "INVALID_RUN")
    matches = {m.id: m for m in map(Match.model_validate, run["results"])}
    if any(key not in matches or eligible(matches[key], now) for key in body.match_ids):
        fail(409, "INELIGIBLE_MATCH")
    # The account row lock serializes daily reservations even across simultaneous tabs.
    reserved = db.execute("""select coalesce(sum(jsonb_array_length(items)),0) as n
        from rs_private.job where owner_id=%s and kind='outreach'
        and (queued_at at time zone 'Asia/Karachi')::date =
            (clock_timestamp() at time zone 'Asia/Karachi')::date""", (owner,)).fetchone()["n"]
    if reserved + len(body.match_ids) > 5:
        fail(429, "DAILY_LIMIT")
    return [dict(id=str(uuid4()), match_id=str(key), state="queued", reason=None)
            for key in body.match_ids], run["objective"]


def submit(db, owner, body, key, parent=None):
    store.require_current_profile(db, owner, body.revision_id)
    kind = "outreach" if isinstance(body, Outreach) else "research"
    payload = body.model_dump(mode="json")
    live_outreach=kind=="outreach" and body.connection_version!="fixture-only"
    if kind=="outreach":
        import json, hashlib
        edits=payload.pop("approvals")
        if not live_outreach and edits:fail(409,"INVALID_RUN")
        payload["review_digest"]=hashlib.sha256(json.dumps(edits,sort_keys=True).encode()).hexdigest()
    prior = db.execute("""select * from rs_private.job
        where owner_id=%s and kind=%s and request_key=%s""", (owner, kind, key)).fetchone()
    if prior:
        if prior["payload"] != payload or prior["retry_of"] != (parent and parent["id"]):
            fail(409, "KEY_REUSED")
        return prior
    revision = store.revision(db, owner, body.revision_id)
    now = clock(db)
    mode = "live" if live_outreach else getattr(body, "mode", "fixture")
    if mode == "live" and os.environ.get("RS_LIVE_ENABLED") != "1":
        fail(503, "LIVE_DISABLED")
    budget = Budget(provider=mode).model_dump()
    if kind == "outreach":
        if not (revision["facts"]["skills"] or revision["facts"]["projects"]):
            fail(409, "GROUNDING_REQUIRED")
        if live_outreach:
            from . import outbox
            items,objective,guards=outbox.admit(db,owner,body,now)
        else:
            items, objective = selected_items(db, owner, body, now)
    else:
        if not parent and db.execute("""select count(*) as n from rs_private.job where owner_id=%s
                and kind='research' and retry_of is null and queued_at>now()-interval '1 hour'""",
                                     (owner,)).fetchone()["n"] >= 3:
            fail(429, "RATE_LIMIT")
        items, objective = [], payload["objective"]
    if parent:
        budget = {**parent["budget"], "retries":parent["budget"]["retries"]+1}
    deadline = parent["deadline"] if parent else now+timedelta(seconds=900 if kind=="research" else 300)
    job = db.execute("""insert into rs_private.job
        (owner_id,kind,revision_id,revision_number,objective,request_key,payload,deadline,
         budget,source_id,items,retry_of,mode)
        values (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) returning *""",
        (owner,kind,body.revision_id,revision["revision_number"],Jsonb(objective),key,Jsonb(payload),
         deadline,Jsonb(budget),getattr(body,"run_id",None),Jsonb(items),parent and parent["id"],mode)).fetchone()
    if live_outreach:
        outbox.reserve(db,job,guards,body.connection_version)
    event(db, job, "queued", "retry_requested" if parent else "request_accepted", "queued")
    return job


def command(db, owner, kind, identifier, action, key):
    from .contracts import Research
    store.account(db, owner, lock=True)
    job = get(db, owner, kind, identifier, lock=True)
    prior = db.execute("""select * from rs_private.command where owner_id=%s and request_key=%s""",
                       (owner,key)).fetchone()
    if prior:
        if prior["action"] != action or prior["job_id"] != identifier:
            fail(409, "KEY_REUSED")
        return get(db, owner, kind, prior["result_id"])
    if action == "retry":
        if not retryable(job, clock(db)) or db.execute(
                "select 1 from rs_private.job where retry_of=%s",(identifier,)).fetchone():
            fail(409,"RETRY_BLOCKED")
        result = submit(db,owner,Research.model_validate(job["payload"]),key,parent=job)
    else:
        if job["state"] in TERMINAL:
            fail(409,"TERMINAL_JOB")
        if job["kind"]=="outreach" and job["mode"]=="live":
            from . import outbox
            outbox.cancel(db,job)
        items = [{**i,"state":"cancelled"} if i["state"] in ("queued","coordinating") else i for i in job["items"]]
        result = db.execute("""update rs_private.job set state='cancelled',stage='cancelled',
            finished_at=clock_timestamp(),lease_until=null,items=%s
            where id=%s and owner_id=%s returning *""",(Jsonb(items),identifier,owner)).fetchone()
        event(db, result, "cancelled","owner_cancelled","cancelled")
    db.execute("""insert into rs_private.command(owner_id,request_key,job_id,action,result_id)
               values(%s,%s,%s,%s,%s)""",(owner,key,identifier,action,result["id"]))
    return result
