import os
from contextlib import contextmanager
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Header, Query, Request, Response
from psycopg.types.json import Jsonb

from . import jobs, store, ranking
from .contracts import Selection,ReviewRequest,Review
from . import gmail,outbox
from .contracts import (Accepted, AcceptedOutreach, Connection, ConsentStart, ConsentURL,
                        Contact, Eligibility, Event, Events, Funding, History, Job, Match, Matches,
                        Objective, Outreach, OutreachStatus, Recruitment, Research)
from .routes import Owner
from .security import fail

router = APIRouter()
Key = Annotated[UUID, Header(alias="Idempotency-Key")]
Action = Literal["cancel", "retry"]


@contextmanager
def session(request, user):
    with store.transaction(request.app.state.settings, user.id) as db:
        store.account(db,user.id)
        yield db


@router.get("/preferences")
def preferences(request: Request, user: Owner) -> Objective | None:
    with session(request,user) as db:
        row = db.execute("select objective from rs_private.preferences where owner_id=%s",
                         (user.id,)).fetchone()
        return Objective.model_validate(row["objective"]) if row else None


@router.put("/preferences")
def update(body: Objective, request: Request, user: Owner) -> Objective:
    with session(request,user) as db:
        db.execute("""insert into rs_private.preferences(owner_id,objective) values(%s,%s)
            on conflict(owner_id) do update set objective=excluded.objective,updated_at=now()""",
            (user.id,Jsonb(body.model_dump())))
        return body


def accepted(response, row):
    research = row["kind"]=="research"
    url = ("/runs/" if research else "/outreach/")+str(row["id"])
    response.headers["Location"] = url
    if research:
        return Accepted(mode=row["mode"],run_id=row["id"],state=row["state"],status_url=url)
    return AcceptedOutreach(job_id=row["id"],item_ids=[i["id"] for i in row["items"]],
                            state=row["state"],status_url=url)


@router.post("/runs", status_code=202)
def run(request: Request, response: Response, user: Owner, body: Research, key: Key) -> Accepted:
    with session(request,user) as db:
        return accepted(response,jobs.submit(db,user.id,body,key))


@router.post("/outreach", status_code=202)
def outreach(request: Request, response: Response, user: Owner, body: Outreach, key: Key) -> AcceptedOutreach:
    with session(request,user) as db:
        return accepted(response,jobs.submit(db,user.id,body,key))


def history(request,user,kind,cursor,limit):
    with session(request,user) as db:
        before = jobs.get(db,user.id,kind,cursor) if cursor else None
        rows = db.execute("""select j.*,exists(select 1 from rs_private.job c where c.retry_of=j.id) retried
            from rs_private.job j where owner_id=%s and kind=%s
            and (%s::uuid is null or (queued_at,id)<(%s::timestamptz,%s::uuid))
            order by queued_at desc,id desc limit %s""",
            (user.id,kind,cursor,before and before["queued_at"],cursor,limit+1)).fetchall()
        total = db.execute("select count(*) n from rs_private.job where owner_id=%s and kind=%s",
                           (user.id,kind)).fetchone()["n"]
        now = jobs.clock(db)
        return History(items=[jobs.project(row,now) for row in rows[:limit]],total=total,
                       next_cursor=rows[limit-1]["id"] if len(rows)>limit else None)


@router.get("/runs")
def runs(request: Request,user: Owner,cursor: UUID|None=None,limit: int=Query(20,ge=1,le=50)) -> History:
    return history(request,user,"research",cursor,limit)


@router.get("/outreach")
def draft_jobs(request: Request,user: Owner,cursor: UUID|None=None,limit: int=Query(20,ge=1,le=50)) -> History:
    return history(request,user,"outreach",cursor,limit)


@router.get("/runs/config")
def configuration(request: Request, user: Owner) -> dict[str,bool]:
    import os
    with session(request,user):
        return {"live": os.environ.get("RS_LIVE_ENABLED") == "1"}


@router.get("/runs/{identifier}")
def status(identifier: UUID, request: Request,user: Owner) -> Job:
    with session(request,user) as db:
        row = jobs.get(db,user.id,"research",identifier)
        row["retried"] = bool(db.execute("select 1 from rs_private.job where retry_of=%s",
                                         (identifier,)).fetchone())
        return jobs.project(row,jobs.clock(db))


@router.get("/outreach/{identifier}")
def outreach_status(identifier: UUID,request: Request,user: Owner) -> OutreachStatus:
    with session(request,user) as db:
        row = jobs.get(db,user.id,"outreach",identifier)
        return OutreachStatus(**jobs.project(row,jobs.clock(db)).model_dump(),
                              run_id=row["source_id"],items=row["items"])


@router.get("/runs/{identifier}/events")
def events(identifier: UUID,request: Request,user: Owner,after_seq: int=Query(0,ge=0),
           limit: int=Query(20,ge=1,le=50)) -> Events:
    with session(request,user) as db:
        jobs.get(db,user.id,"research",identifier)
        rows = db.execute("""select seq,stage,tool,purpose_code,outcome,counts,started_at,finished_at,
            elapsed_ms,error_code,attempts,budget from rs_private.step
            where owner_id=%s and job_id=%s and seq>%s order by seq limit %s""",
            (user.id,identifier,after_seq,limit)).fetchall()
        return Events(items=[Event(**r) for r in rows],next_seq=rows[-1]["seq"] if rows else after_seq)


def results(request,user,identifier):
    with session(request,user) as db:
        job = jobs.get(db,user.id,"research",identifier)
        now = jobs.clock(db)
        values = [Match.model_validate(x) for x in job["results"]]
        current = store.account(db,user.id)["current_revision_id"]
        for m in values:
            if job["mode"]=="live":
                m.block_reason = ranking.review(m,now)
                if current != job["revision_id"]:
                    m.block_reason = "Profile changed. Run a new search."
                m.selected = not m.block_reason and m.id in job["selection"]
            else:
                m.block_reason = jobs.eligible(m,now)
        return values, job["mode"], ranking.routes(job["objective"]["country"],now) if job["mode"]=="live" else []


@router.put("/runs/{identifier}/selection")
def select_matches(identifier: UUID, body: Selection, request: Request, user: Owner) -> Selection:
    # Replacing the set is idempotent. It does not create an outreach job.
    with session(request,user) as db:
        store.require_current_profile(db,user.id,body.revision_id)
        job=jobs.get(db,user.id,"research",identifier,lock=True)
        if (job["mode"]!="live" or job["revision_id"]!=body.revision_id
                or job["state"] not in ("completed","partial")):
            fail(409,"INVALID_RUN")
        now=jobs.clock(db)
        matches={m.id:m for m in map(Match.model_validate,job["results"])}
        if any(mid not in matches or ranking.review(matches[mid],now) for mid in body.match_ids):
            fail(409,"INELIGIBLE_MATCH")
        if len({matches[mid].evidence.email.casefold() for mid in body.match_ids})!=len(body.match_ids):
            fail(409,"INELIGIBLE_MATCH")
        db.execute("update rs_private.job set selection=%s where id=%s and owner_id=%s",
                   (body.match_ids,identifier,user.id))
        return body


@router.get("/runs/{identifier}/matches")
def matches(identifier: UUID,request: Request,user: Owner,
            funding: Funding|None=None,recruitment: Recruitment|None=None,
            contact: Contact|None=None,eligibility: Eligibility|None=None,
            order: Literal["desc","asc"]="desc") -> Matches:
    rows,mode,routes = results(request,user,identifier)
    selected = [m for m in rows if all(f is None or f==v for f,v in (
        (funding,m.funding),(contact,m.contact),(eligibility,m.eligibility),(recruitment,m.recruitment)))]
    return Matches(mode=mode,routes=routes,items=selected if order=="desc" else selected[::-1], total=len(rows),filtered=len(selected))


@router.get("/runs/{identifier}/matches/{match_id}")
def detail(identifier: UUID,match_id: UUID,request: Request,user: Owner) -> Match:
    for match in results(request,user,identifier)[0]:
        if match.id == match_id:
            return match
    fail(404,"MATCH_NOT_FOUND")


@router.post("/runs/{identifier}/{action}",status_code=202)
def change(identifier: UUID,action: Action,request: Request,response: Response,user: Owner,key: Key) -> Accepted:
    with session(request,user) as db:
        return accepted(response,jobs.command(db,user.id,"research",identifier,action,key))


@router.post("/outreach/{identifier}/{action}",status_code=202)
def change_outreach(identifier: UUID,action: Action,request: Request,response: Response,
                    user: Owner,key: Key) -> AcceptedOutreach:
    with session(request,user) as db:
        return accepted(response,jobs.command(db,user.id,"outreach",identifier,action,key))


@router.post("/reviews/{identifier}")
def reviews(identifier:UUID,request:Request,user:Owner,body:ReviewRequest)->list[Review]:
    if not os.getenv("RS_MAIL_KEY_V1"):fail(503,"OAUTH_DISABLED")
    request.app.state.limits.check(("reviews",user.id),30)
    with session(request,user) as db:
        return outbox.prepare(db,user.id,identifier,body)


@router.get("/oauth/gmail")
def connection(request: Request,user: Owner) -> Connection:
    with session(request,user) as db:
        if os.getenv("RS_GMAIL_ENABLED")!="1":return Connection()
        box=gmail.binding(db,user.id)
        return Connection(available=True,connected=bool(box and not box["revoking"]),
          reason="REVOCATION_PENDING" if box and box["revoking"] else None,
          label=box and box["label"],version=box and box["version"],target=outbox.target(),
          remaining=outbox.remaining(db,user.id))


@router.post("/oauth/gmail/open")
def open_mail(request:Request,user:Owner,body:dict[str,UUID])->ConsentURL:
    from urllib.parse import urlencode
    with session(request,user) as db:
        box=gmail.binding(db,user.id)
        if not box or box["revoking"] or body!={"version":box["version"]}:
            fail(409,"RECONNECT_REQUIRED")
        email=gmail.unseal(user.id,box["version"],box["secret"])["email"]
    return ConsentURL(url="https://mail.google.com/mail/?"+urlencode({"authuser":email})+"#drafts")


@router.delete("/oauth/gmail")
def disconnect(request:Request,user:Owner)->Connection:
    gmail.disconnect(request.app.state.settings,user.id)
    return connection(request,user)


@router.post("/oauth/gmail/start")
def consent(body: ConsentStart,request: Request,user: Owner) -> ConsentURL:
    request.app.state.limits.check(("gmail",user.id),8)
    return ConsentURL(url=gmail.begin(request.app.state.settings,user,body.return_to))


@router.get("/oauth/gmail/callback",status_code=303,response_class=Response)
def callback(request: Request,user: Owner,state: str=Query(min_length=32,max_length=256),
             code: str|None=Query(None,max_length=2048)) -> Response:
    to,ok=gmail.complete(request.app.state.settings,user,state,code)
    return Response(status_code=303,headers={"Location":"/"+to+"?gmail="+("connected" if ok else "failed")})
