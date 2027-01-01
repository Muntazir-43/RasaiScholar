"""One leased worker. Network operations run strictly between local transactions."""
import os
import random
import signal
import sys
from threading import Event

import psycopg
from psycopg.conninfo import conninfo_to_dict
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb
from langgraph.checkpoint.postgres import PostgresSaver

from . import jobs, store
from .contracts import Budget, TERMINAL
from .research import build_graph, initial, TOOLS


def connect(url):
    if conninfo_to_dict(url).get("user") != "rs_worker":
        raise ValueError("Worker requires its own role")
    return psycopg.connect(url, row_factory=dict_row, autocommit=True, connect_timeout=3,
                           options="-c search_path=rs_graph,pg_catalog -c statement_timeout=5000")


def claim(db):
    return db.execute("select * from rs_private.claim()").fetchone()


def locked(db, lease):
    key = lease["job_id"]
    db.execute("""select set_config('rs.owner_id',%s,true),set_config('rs.thread_id',%s,true),
                  set_config('rs.epoch',%s,true)""",
               (str(lease["subject"]),str(key),str(lease["epoch"])))
    return db.execute("""select * from rs_private.job where id=%s and owner_id=%s and generation=%s
        and state='running' and lease_until>clock_timestamp() for update""",
        (key,lease["subject"],lease["epoch"])).fetchone()


def commit_stage(db, job, stage, state, purpose, started, *, error=None, delay=0, tool=None):
    ended = state in TERMINAL
    if ended and job["kind"]=="outreach" and job["mode"]=="live":
        for item in job["items"]:
            if item["state"]=="writing":
                item.update(state="reconciliation_required",reason="CHECK_GMAIL")
            elif item["state"] in ("queued","coordinating"):
                from .outbox import release
                release(db,job,item)
                item.update(state="failed",reason=error)
    if ended and job["kind"]=="outreach" and job["mode"]=="fixture":
        job["items"] = [{**item,"state":"blocked" if error=="OAUTH_DISABLED" else "failed",
                         "reason":error} for item in job["items"]]
    result = db.execute("""update rs_private.job set stage=%s,state=%s,budget=%s,results=%s,
        items=%s,error_code=%s,finished_at=case when %s then clock_timestamp() end,
        next_attempt=clock_timestamp()+%s*interval '1 second',
        lease_until=case when %s='running' then clock_timestamp()+interval '60 seconds' end
        where id=%s and owner_id=%s and generation=%s and state='running'
        and lease_until>clock_timestamp() returning id""",
        (stage,state,Jsonb(job["budget"]),Jsonb(job["results"]),Jsonb(job["items"]),error,
         ended,delay,state,job["id"],job["owner_id"],job["generation"])).fetchone()
    if not result:
        raise RuntimeError("Lease expired")
    jobs.event(db,job,stage,purpose,"backoff" if delay else "ok" if state=="running" else state,
               started,tool=tool or ("fixture."+stage if stage in TOOLS and purpose!="no_pending_items" and job["mode"]=="fixture" else None),
               error=error)
    return state=="running"


def advance(db, lease, *, tools=None, planner=None):
    result = advance_local(db, lease, tools=tools, planner=planner)
    if isinstance(result,dict) and "box" in result:
        from .outbox import perform
        return perform(db,lease,result,locked,commit_stage)
    if not isinstance(result, tuple):
        return result
    query, request = result
    if request.tool == 'W03':
        from .verification import dispatch
    else:
        from .openalex import dispatch
    # Reservation committed and the connection is idle while Cloud is running.
    receipt = dispatch(query, request)
    with db.transaction():
        job = locked(db,lease)
        if not job:
            return False
        update = db.execute("""update rs_private.public_read set receipt=%s,finished_at=clock_timestamp()
            where job_id=%s and request_id=%s and receipt is null returning request_id""",
            (Jsonb(receipt),job["id"],request.request_id)).fetchone()
        if not update:
            raise RuntimeError("Receipt already consumed")
        db.execute("""update rs_private.job set lease_until=clock_timestamp()+interval '60 seconds'
            where id=%s""",(job["id"],))
    return True


def advance_local(db, lease, *, tools=None, planner=None):
    with db.transaction():
        job = locked(db,lease)
        if not job:
            return False
        now = jobs.clock(db)
        if (job["deadline"]-now).total_seconds() <= 15:
            return commit_stage(db,job,"deadline","failed","stop",now,error="TIME_LIMIT")
        if job["kind"]=="outreach":
            if job["mode"]=="live":
                from .outbox import local
                return local(db,job,now,commit_stage)
            # Fixture contracts never use production grants.
            return commit_stage(db,job,"authorization","failed","grant_required",now,error="OAUTH_DISABLED")
        if job["mode"]=="live":
            from .live import advance_local as public_node
            if os.environ.get("RS_LIVE_ENABLED")!="1":
                return commit_stage(db,job,"configuration","failed","stop",now,error="LIVE_DISABLED")
            return public_node(db,job,now,PostgresSaver(db),commit_stage)
        facts = store.revision(db,job["owner_id"],job["revision_id"])["facts"]
        graph = build_graph(facts, PostgresSaver(db), tools=tools, planner=planner)
        config = {"configurable":{"thread_id":str(job["id"])}, "recursion_limit":48}
        snapshot = graph.get_state(config)
        first = not snapshot.values
        stage = "plan" if first else snapshot.next[0]
        if not first and snapshot.values["budget"] != job["budget"]:
            raise RuntimeError("Checkpoint accounting mismatch")
        # The saver shares this connection. A crash rolls back the node, event and
        # checkpoint together. Never run remote I/O in this transaction.
        graph.invoke(initial(job) if first else None, config, interrupt_after="*", durability="sync")
        checkpoint = graph.get_state(config)
        state = checkpoint.values
        job["budget"] = Budget.model_validate(state["budget"]).model_dump()
        if jobs.clock(db) >= job["deadline"]:
            return commit_stage(db,job,stage,"failed","stop",now,error="TIME_LIMIT")
        if not checkpoint.next:
            job["results"] = state["results"]
            outcome = ("partial" if job["results"] else "failed") if state["gap"] else "completed"
            return commit_stage(db,job,stage,outcome,state["reason"],now,error=state["gap"])
        delay = 0
        if state["error"]=="TRANSIENT":
            delay = 2**(job["budget"]["retries"]-1)+random.random()/2
        return commit_stage(db,job,stage,"queued" if delay else "running",state["reason"],now,
                            error=state["error"],delay=delay)


def process(db, lease, *, stopping=None, **options):
    while not (stopping and stopping.is_set()):
        try:
            if not advance(db,lease,**options):
                return
        except psycopg.OperationalError:
            raise
        except Exception:
            # The failed transaction rolled back. Never print driver errors or inputs.
            with db.transaction():
                job = locked(db,lease)
                if job:
                    commit_stage(db,job,"worker","failed","stop",jobs.clock(db),error="WORKER_FAILED")
            return


def main():
    stop = Event()
    signal.signal(signal.SIGINT, lambda *_: stop.set())
    signal.signal(signal.SIGTERM, lambda *_: stop.set())
    url = os.environ["RS_WORKER_URL"]
    while not stop.is_set():
        try:
            with connect(url) as db:
                while not stop.is_set():
                    lease = claim(db)
                    if lease:
                        process(db,lease,stopping=stop)
                    else:
                        stop.wait(.35)
        except psycopg.Error:
            print("Research queue unavailable. Retrying.",file=sys.stderr)
            stop.wait(3)


if __name__ == "__main__":
    main()
