"""No real network transport is used here. The opt-in browser test exercises Cloud."""

import json
import sqlite3
from email.utils import format_datetime

import httpx
from datetime import datetime, timezone, timedelta
from uuid import uuid4

import pytest
from psycopg.pq import TransactionStatus
from rasaischolar import openalex as oa, worker
from rasaischolar.live import graph_for, initial
from rasaischolar.contracts import Budget
from test_profile import live
from test_research import account, revision, post, open_worker, OBJECTIVE

NOW = datetime(2026, 12, 31, 10, tzinfo=timezone.utc)
PAIR = dict(author="A111", institution="I74801974")
QUERY = oa.Query(country="JP", topic="ML", pairs=[PAIR])


def reply(q, req):
    now = datetime.fromtimestamp(req.issued_at / 1000, timezone.utc)
    item = dict(
        **PAIR,
        name="Synthetic Example",
        paper=dict(
            work_id="W11",
            published=(now.date() - timedelta(days=1)).isoformat(),
            title="Sample publication",
            doi=None,
            access="metadata only",
        )
    )
    return dict(
        **req.model_dump(mode="json"),
        items=[item],
        errors=[],
        requests=1,
        raw_hits=1,
        credits=10,
        remaining=900,
        elapsed_ms=250,
        outcome="ok",
        checked_at=now.isoformat(),
        retry_after_s=0
    )


@pytest.mark.parametrize(
    "case",
    [
        "unexpected",
        "foreign",
        "expired",
        "wrong_author",
        "wrong_institution",
        "duplicate",
        "stale",
        "title",
        "attempt",
        "wrong_batch",
        "oversized",
    ],
)
def test_response_rejected(case):
    req = oa.envelope(QUERY, uuid4(), uuid4(), uuid4(), 1)
    r = reply(QUERY, req)
    item = r["items"][0]
    now = datetime.now(timezone.utc)
    if case == "unexpected":
        r["extra"] = True
    if case == "foreign":
        r["operation_id"] = str(uuid4())
    if case == "expired":
        now += timedelta(minutes=2)
    if case == "wrong_author":
        item["author"] = "A222"
    if case == "wrong_institution":
        item["institution"] = "I98285908"
    if case == "duplicate":
        r["items"].append(item)
    if case == "stale":
        item["paper"]["published"] = "2010-01-01"
    if case == "title":
        item["paper"]["title"] = " "
    if case == "attempt":
        r["attempt"] = 2
    if case == "wrong_batch":
        r["requests"] = 2
    raw = json.dumps(r).encode()
    if case == "oversized":
        raw += b" " * oa.MAX_BYTES
    with pytest.raises(ValueError):
        oa.parse(raw, req, QUERY, now)


def test_limits_and_strict_queries(tmp_path):
    path = tmp_path / "test.db"
    assert not oa.reserve(path, 1, oa.STOP)
    assert not oa.reserve(path, 6, NOW)
    for _ in range(160):
        assert oa.reserve(path, 0, NOW)
    assert not oa.reserve(path, 0, NOW)
    for changes in [dict(pairs=[PAIR] * 2), dict(country="CN"), dict(remaining=1)]:
        with pytest.raises(ValueError):
            oa.Query(**{**QUERY.model_dump(), **changes}).payload()


def test_observed_free_balance_and_price_cap(tmp_path):
    path = tmp_path / "test.db"
    first = oa.reserve(path, 1, NOW)
    assert first
    with sqlite3.connect(path) as db:
        db.execute("update usage set used=10,balance=9 where rowid=?", (first,))
        db.commit()
        assert not oa.reserve(path, 1, NOW)
        db.execute("update usage set used=11,balance=9000 where rowid=?", (first,))
        db.commit()
        assert not oa.reserve(path, 1, NOW)
        db.execute("update usage set used=10,balance=null where rowid=?", (first,))
        db.commit()
        assert not oa.reserve(path, 1, NOW)


@pytest.mark.parametrize("status", [200, 403, 429, 503])
def test_isolated_https_boundary(status, tmp_path, monkeypatch):
    monkeypatch.setattr(oa, "ROOT", tmp_path)
    monkeypatch.setattr(oa, "STOP", datetime.now(timezone.utc) + timedelta(days=1))
    (tmp_path / "private").mkdir()
    monkeypatch.setattr(
        oa,
        "local_config",
        lambda: ({"origin": "https://example.invalid", "W02": "fixture"}, {"W02": "test"}),
    )
    client = httpx.Client
    methods = []

    def respond(request):
        methods.append(request.method)
        assert request.url.host == "example.invalid"
        if request.method == "HEAD":
            assert "X-Rasai-Key" not in request.headers
            return httpx.Response(
                200, headers={"Date": format_datetime(datetime.now(timezone.utc))}
            )
        assert request.headers["X-Rasai-Key"] == "test"
        data = json.loads(request.content)
        assert data.pop("payload") == QUERY.payload()
        req = oa.Request.model_validate(data)
        return httpx.Response(status, headers={"Retry-After": "17"}, json=reply(QUERY, req))

    monkeypatch.setattr(
        oa.httpx,
        "Client",
        lambda **kwargs: client(transport=httpx.MockTransport(respond), **kwargs),
    )
    result = oa.dispatch(QUERY, oa.envelope(QUERY, uuid4(), uuid4(), uuid4(), 1))
    assert methods == ["HEAD", "POST"]
    if status == 200:
        assert result["outcome"] == "ok"
        with sqlite3.connect(tmp_path / "private/phase4.sqlite") as db:
            assert db.execute("select calls,used,balance from usage").fetchall() == [(1, 10, 900)]
    else:
        assert result["error"] == {403: "UNAUTHORIZED", 429: "RATE_LIMIT", 503: "TIMEOUT"}[status]
        if status == 429:
            assert result["retry_after_s"] == 17


def test_conditional_search():
    job = dict(id=uuid4(), budget=Budget(provider="live").model_dump(), objective=OBJECTIVE)
    graph = graph_for(job, None, {"receipt": dict(items=[], errors=[], raw_hits=0)})
    result = graph.invoke(initial(job))
    assert result["tried"] == ["NLP", "ML"]
    assert result["action"] == "end"


def submit(c, h, rev, key=None):
    return post(c, "/runs", h, dict(mode="live", revision_id=rev, objective=OBJECTIVE), key)


def test_public_roundtrip_cache_ownership_and_checkpoint(live, monkeypatch):
    c, auth, db = live
    a, _, credentials = account(c, auth)
    b, _, _ = account(c, auth)
    rev = revision(c, a)
    assert submit(c, a, rev).status_code == 503
    monkeypatch.setenv("RS_LIVE_ENABLED", "1")
    key = uuid4()
    first = submit(c, a, rev, key).json()
    url = first["status_url"]
    assert first == submit(c, a, rev, key).json()
    assert c.get(url + "/matches", headers=b).status_code == 404
    assert post(c, url + "/cancel", b, {}).status_code == 404
    sent = []

    def respond(query, req):
        assert active.info.transaction_status == TransactionStatus.IDLE
        assert not set(query.payload()).intersection({"owner_id", "facts", "revision_id"})
        sent.append(query.tool)
        return reply(query, req)

    monkeypatch.setattr(oa, "dispatch", respond)
    with open_worker() as active:
        lease = worker.claim(active)
        assert worker.advance(active, lease)
        assert worker.advance(active, lease)
        assert sent == ["W01"]
    db.execute("update rs_private.job set lease_until=now() where id=%s", (first["run_id"],))
    with open_worker() as active:
        worker.process(active, worker.claim(active))
        result = c.get(url, headers=a).json()
        assert result["state"] == "completed" and result["mode"] == "live"
        assert sent == ["W01", "W01", "W02"]
        rows = c.get(url + "/matches", headers=a).json()
        assert rows["mode"] == "live" and rows["items"][0]["professor_id"] == "A111"
        again = submit(c, a, rev).json()["status_url"]
        worker.process(active, worker.claim(active))
        assert c.get(again, headers=a).json()["budget"]["cache_hits"] == 3
        assert len(sent) == 3
        other = submit(c, b, revision(c, b)).json()["status_url"]
        worker.process(active, worker.claim(active))
        assert len(sent) == 6
        assert c.get(other, headers=a).status_code == 404
        assert (
            c.request(
                "DELETE",
                "/account",
                headers=a,
                json={"password": credentials["password"], "confirmation": "DELETE"},
            ).status_code
            == 202
        )
        assert not db.execute(
            "select 1 from rs_private.public_read where job_id=%s", (first["run_id"],)
        ).fetchone()


def test_timeout_partial_and_cancel_during_io(live, monkeypatch):
    c, auth, db = live
    monkeypatch.setenv("RS_LIVE_ENABLED", "1")
    a, _, _ = account(c, auth)
    rev = revision(c, a)
    with open_worker() as w:
        first = submit(c, a, rev).json()

        def timeout(q, req):
            return reply(q, req) if q.tool == "W01" else {"error": "TIMEOUT"}

        monkeypatch.setattr(oa, "dispatch", timeout)
        for _ in range(3):
            worker.process(w, worker.claim(w))
            db.execute(
                "update rs_private.job set next_attempt=now() where id=%s", (first["run_id"],)
            )
        status = c.get(first["status_url"], headers=a).json()
        assert status["state"] == "partial" and status["count"] == 1
        assert status["budget"]["retries"] == 2 and status["budget"]["dispatches"] == 5
        second = submit(c, a, rev).json()["status_url"]

        def cancel(q, req):
            assert post(c, second + "/cancel", a, {}).status_code == 202
            return reply(q, req)

        monkeypatch.setattr(oa, "dispatch", cancel)
        worker.process(w, worker.claim(w))
        assert c.get(second, headers=a).json()["state"] == "cancelled"
