"""Owner-scoped reviews, atomic reservations and single-use Gmail write fence."""

from datetime import timedelta
from pathlib import Path
import os
from uuid import UUID, uuid4
from psycopg.types.json import Jsonb

from . import store, jobs, gmail, writing, ranking, coordination
from .contracts import Match, Review
from .security import fail


def target():
    mode = os.getenv("RS_DRAFT_TARGET", "off")
    return mode if os.getenv("RS_GMAIL_ENABLED") == "1" and mode in ("self", "verified") else "off"


def remaining(db, owner):
    n = db.execute(
        """select coalesce(sum(jsonb_array_length(items)),0) n from rs_private.job
       where owner_id=%s and kind='outreach' and (queued_at at time zone 'Asia/Karachi')::date =
       (clock_timestamp() at time zone 'Asia/Karachi')::date""",
        (owner,),
    ).fetchone()["n"]
    return max(0, 5 - n)


def selection(db, owner, run_id, revision, now, ids=None, lock=False):
    if store.account(db, owner)["current_revision_id"] != revision:
        fail(409, "CONFIRMED_PROFILE_REQUIRED")
    run = jobs.get(db, owner, "research", run_id, lock=lock)
    selected = set(run["selection"])
    if (
        run["mode"] != "live"
        or run["state"] not in ("completed", "partial")
        or run["revision_id"] != revision
        or not 1 <= len(selected) <= 5
        or ids is not None
        and set(ids) != selected
    ):
        fail(409, "INVALID_RUN")
    rows = [r for r in map(Match.model_validate, run["results"]) if r.id in selected]
    if (
        len(rows) != len(selected)
        or any(ranking.review(r, now) for r in rows)
        or len({r.evidence.email.casefold() for r in rows}) != len(rows)
        or len({r.professor_id for r in rows}) != len(rows)
    ):
        fail(409, "INELIGIBLE_MATCH")
    return run, rows, store.revision(db, owner, revision)["facts"]


def context(row):
    return [
        row.professor_id,
        row.name,
        row.institution,
        row.supporting_work,
        row.evidence.email,
        row.evidence.url,
        row.evidence.checked_at.isoformat(),
    ]


def prepare(db, owner, run_id, body):
    rev = store.require_current_profile(db, owner, body.revision_id)
    run, rows, facts = selection(db, owner, run_id, rev, jobs.clock(db), lock=True)
    if body.regenerate and body.regenerate not in run["selection"]:
        fail(409, "INVALID_RUN")
    output = []
    prior = ""
    for i, row in enumerate(rows):
        old = db.execute(
            """select * from rs_private.review where owner_id=%s and run_id=%s
                       and match_id=%s""",
            (owner, run_id, row.id),
        ).fetchone()
        regen = body.regenerate == row.id
        if regen and (not old or old["regenerated"]):
            fail(409, "REGENERATION_LIMIT")
        regenerated = regen or bool(old and old["regenerated"])
        if old and not regen and old["expires"] > jobs.clock(db):
            key = old["id"]
            draft = gmail.unseal(owner, key, old["content"])
            if draft["context"] != context(row):
                fail(409, "INELIGIBLE_MATCH")
            plan = draft["plan"]
        else:
            key = uuid4()
            plan = writing.compose(row, facts, run["objective"], int(regenerated), prior)
            encrypted = gmail.seal(owner, key, dict(plan=plan, context=context(row)))
            db.execute(
                """insert into rs_private.review(owner_id,run_id,revision_id,match_id,id,content,regenerated,expires)
             values (%s,%s,%s,%s,%s,%s,%s,clock_timestamp()+interval '30 minutes')
             on conflict(owner_id,run_id,match_id) do update set id=excluded.id,content=excluded.content,
             regenerated=excluded.regenerated,expires=excluded.expires""",
                (owner, run_id, rev, row.id, key, encrypted, regenerated),
            )
        if plan["question"] in prior or plan["paper"] in prior:
            fail(409, "SIMILAR_MESSAGE")
        prior += plan["body"]
        output.append(
            Review(
                id=key,
                match_id=row.id,
                professor=row.name,
                recipient="Connected mailbox only" if target() == "self" else row.evidence.email,
                regenerated=regenerated,
                **{
                    k: plan[k]
                    for k in (
                        "subject",
                        "body",
                        "source",
                        "paper",
                        "basis",
                        "alternates",
                        "signoffs",
                        "method",
                    )
                }
            )
        )
    return output


def admit(db, owner, body, now):
    if body.destination != target() or target() == "off":
        fail(409, "GMAIL_DISABLED")
    box = gmail.binding(db, owner)
    if not box or box["revoking"] or box["version"] != body.connection_version:
        fail(409, "RECONNECT_REQUIRED")
    run, rows, _ = selection(db, owner, body.run_id, body.revision_id, now, body.match_ids, True)
    if len(rows) > remaining(db, owner):
        fail(429, "DAILY_LIMIT")
    if target() == "self" and (len(rows) != 1 or Path(os.environ["RS_TEST_SLOT"]).exists()):
        fail(409, "TEST_LIMIT")
    approvals = {a.review_id: a for a in body.approvals}
    if len(rows) != len(approvals) or len(body.approvals) != len(rows):
        fail(409, "REVIEW_REQUIRED")
    items = []
    guards = []
    seen = set()
    for row in rows:
        review = db.execute(
            """select * from rs_private.review where owner_id=%s and run_id=%s and
          revision_id=%s and match_id=%s and expires>clock_timestamp()""",
            (owner, run["id"], body.revision_id, row.id),
        ).fetchone()
        if not review or review["id"] not in approvals:
            fail(409, "REVIEW_REQUIRED")
        a = approvals[review["id"]]
        data = gmail.unseal(owner, review["id"], review["content"])
        if data["context"] != context(row) or data["plan"]["question"] in seen:
            fail(409, "INELIGIBLE_MATCH")
        seen.add(data["plan"]["question"])
        checked = writing.checked(data["plan"], a.subject, a.body)
        if db.execute(
            """select 1 from rs_private.draft_guard where owner_id=%s and revision_id=%s
          and professor=%s and not released""",
            (owner, body.revision_id, row.professor_id),
        ).fetchone():
            fail(409, "ALREADY_RESERVED")
        item = uuid4()
        items.append(
            dict(
                id=str(item),
                match_id=str(row.id),
                state="queued",
                reason=None,
                professor=row.name,
                mailbox=box["label"],
                version=str(box["version"]),
            )
        )
        guards.append(
            (
                item,
                row.professor_id,
                uuid4(),
                gmail.seal(
                    owner, item, dict(**checked, context=context(row), destination=target())
                ),
            )
        )
    return items, run["objective"], guards


def reserve(db, job, guards, version):
    for item, professor, approval, blob in guards:
        db.execute(
            """insert into rs_private.draft_guard
            (owner_id,job_id,item_id,professor,revision_id,mailbox,approval,approved_content)
            values (%s,%s,%s,%s,%s,%s,%s,%s)""",
            (
                job["owner_id"],
                job["id"],
                item,
                professor,
                job["revision_id"],
                version,
                approval,
                blob,
            ),
        )


def cancel(db, job):
    if any(i["state"] in ("writing", "reconciliation_required") for i in job["items"]):
        fail(409, "WRITE_IN_PROGRESS")
    db.execute(
        """update rs_private.draft_guard set released=true where job_id=%s and consumed_at is null""",
        (job["id"],),
    )


def authorize(db, job, item):
    owner = job["owner_id"]
    now = jobs.clock(db)
    if (job["deadline"] - now).total_seconds() < 15 or (
        job["queued_at"] + timedelta(hours=5)
    ).date() != (now + timedelta(hours=5)).date():
        fail(409, "TIME_LIMIT")
    guard = db.execute(
        """select * from rs_private.draft_guard where job_id=%s and item_id=%s
                         and not released and consumed_at is null for update""",
        (job["id"], item["id"]),
    ).fetchone()
    box = gmail.binding(db, owner)
    if not guard or not box or guard["mailbox"] != box["version"] or box["revoking"]:
        fail(409, "RECONNECT_REQUIRED")
    data = gmail.unseal(owner, item["id"], guard["approved_content"])
    _, rows, _ = selection(
        db,
        owner,
        job["source_id"],
        job["revision_id"],
        now,
        [UUID(i["match_id"]) for i in job["items"]],
    )
    row = next(r for r in rows if str(r.id) == item["match_id"])
    if data["context"] != context(row) or data["destination"] != target() or target() == "off":
        fail(409, "INELIGIBLE_MATCH")
    return guard, box, data


def release(db, job, item):
    db.execute(
        """update rs_private.draft_guard set released=true
       where job_id=%s and item_id=%s and consumed_at is null""",
        (job["id"], item["id"]),
    )


def local(db, job, now, commit):
    for item in job["items"]:
        if item["state"] == "writing":
            item.update(state="reconciliation_required", reason="CHECK_GMAIL")
        if item["state"] not in ("queued", "coordinating"):
            continue
        if item["state"] == "coordinating" or (job["deadline"] - now).total_seconds() < 45:
            item.update(state="blocked", reason="INTERRUPTED")
            release(db, job, item)
            continue
        try:
            guard, box, _ = authorize(db, job, item)
        except Exception:
            item.update(state="blocked", reason="EVIDENCE_OR_GRANT_CHANGED")
            release(db, job, item)
            continue
        challenge = uuid4()
        db.execute(
            "update rs_private.draft_guard set challenge=%s where item_id=%s",
            (challenge, item["id"]),
        )
        item["state"] = "coordinating"
        job["budget"]["tools"] += 1
        job["budget"]["dispatches"] += 1
        commit(db, job, "coordinating", "running", "approval_checked", now, tool="W04")
        return dict(box=box, body=coordination.payload(item["id"], challenge, guard["approval"]))
    done = sum(i["state"] == "created" for i in job["items"])
    state = "completed" if done == len(job["items"]) else "partial" if done else "failed"
    return commit(
        db,
        job,
        "finalize",
        state,
        "draft_outcomes",
        now,
        error=None if state == "completed" else "REVIEW_STATUS",
    )


def perform(db, lease, task, lock, commit):
    body, box = task["body"], task["box"]
    owner = box["owner_id"]
    error = "COORDINATION_DENIED"
    try:
        if coordination.exchange(body) == (200, True):
            error = "RECONNECT_REQUIRED"
            info = gmail.access(box)
            error = None
    except Exception:
        pass
    with db.transaction():
        job = lock(db, lease)
        if not job:
            return False
        item = next(i for i in job["items"] if i["id"] == body["item"])
        try:
            guard, current, data = authorize(db, job, item)
            if (
                str(guard["challenge"]) != body["challenge"]
                or str(guard["approval"]) != body["approval"]
                or current["version"] != box["version"]
                or item["state"] != "coordinating"
            ):
                error = "AUTHORIZATION_CHANGED"
        except Exception:
            error = "AUTHORIZATION_CHANGED"
        if error:
            if error == "RECONNECT_REQUIRED":
                db.execute(
                    "update rs_private.mailbox set revoking=true where version=%s",
                    (box["version"],),
                )
            item.update(
                state="reconnect_required" if error == "RECONNECT_REQUIRED" else "blocked",
                reason=error,
            )
            release(db, job, item)
            return commit(
                db,
                job,
                "denied",
                "running",
                "write_blocked",
                jobs.clock(db),
                error=error,
                tool="W04",
            )
        dest = info["email"] if target() == "self" else data["context"][4]
        raw = gmail.raw_message(dest, data["subject"], data["body"])
        if target() == "self":
            with Path(os.environ["RS_TEST_SLOT"]).open("x") as f:
                f.write("reserved\n")
        db.execute(
            "update rs_private.mailbox set secret=%s where version=%s",
            (gmail.seal(owner, box["version"], info), box["version"]),
        )
        db.execute(
            "update rs_private.draft_guard set consumed_at=clock_timestamp() where item_id=%s",
            (item["id"],),
        )
        item["state"] = "writing"
        commit(db, job, "writing", "running", "receipt_consumed", jobs.clock(db), tool="W04")
    outcome, provider_id = gmail.create(info["token"], raw)
    with db.transaction():
        job = lock(db, lease)
        if not job:
            return False
        item = next(i for i in job["items"] if i["id"] == body["item"])
        item.update(state=outcome, reason=None if provider_id else outcome.upper())
        if provider_id:
            created = jobs.clock(db)
            db.execute(
                "update rs_private.draft_guard set provider_id=%s,created_at=%s where item_id=%s",
                (provider_id, created, item["id"]),
            )
            item["created_at"] = created.isoformat()
        if outcome == "reconnect_required":
            db.execute(
                "update rs_private.mailbox set revoking=true where version=%s", (box["version"],)
            )
        return commit(
            db,
            job,
            outcome,
            "running",
            "provider_result",
            jobs.clock(db),
            tool="gmail.drafts.create",
        )
