"""Pure ranking plus isolated official evidence, never a claim about a real person."""

from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest
from psycopg.types.json import Jsonb

from rasaischolar import ranking as rank, worker
from rasaischolar.contracts import Paper, Match
from test_profile import live
from test_research import OBJECTIVE, account, revision, open_worker
from test_live_contract import reply, submit
from rasaischolar import openalex as oa, verification, official
from psycopg.pq import TransactionStatus


NOW = datetime.now(timezone.utc)


def sample(n=1):
    paper = Paper(
        work_id=f"W{n}", title="Language models for clinical notes", published=NOW.date(), doi=None
    )
    return Match(
        id=uuid4(),
        professor_id=f"A{n}",
        name=f"Synthetic {n}",
        institution="Example",
        institution_id="I74801974",
        source_work=paper.work_id,
        supporting_work=paper.work_id,
        topic="NLP",
        topic_grade=75,
        experience_grade=75,
        fit=75,
        reason="Synthetic evidence",
        **rank.signals(None, None, None),
        contact="verified",
        checked_at=NOW,
        source="Fixture",
        papers=[paper],
        block_reason=None,
        identity="professor",
        evidence=dict(
            publisher="Example",
            url="https://example.invalid/faculty",
            checked_at=NOW,
            snippet="Professor",
            role="Professor",
            basis="Fixture",
            email=f"test{n}@example.invalid",
        ),
    )


def test_scoring_must_have_evidence():
    paper = sample().papers[0]
    facts = {"interests": ["Clinical language models"], "projects": ["Language models for notes"]}
    best = rank.assess([paper], OBJECTIVE, facts)
    assert best[:3] == (75, 75, 75)
    assert rank.assess([paper] * 3, OBJECTIVE, facts) == best
    assert rank.assess([paper], OBJECTIVE, {"skills": ["Python"]})[:3] == (33, 50, 0)
    assert rank.assess([paper], {**OBJECTIVE, "topics": ["Security"]}, facts)[0] == 0
    assert rank.assess([], OBJECTIVE, facts)[0] == 0
    assert rank.assess([paper], OBJECTIVE, {"education": [{"field": "Language models"}]})[2] == 25


def test_notice_requires_exact_intake_source_and_date():
    ev = sample().evidence.model_dump()
    n = dict(
        url=ev["url"],
        degree="MS",
        year=2028,
        term="Autumn",
        quote="Synthetic grant. Not accepting.",
        award="grant",
        hiring="closed",
        eligibility=None,
        checked=NOW.date().isoformat(),
        expires=(NOW.date() + timedelta(days=20)).isoformat(),
    )
    assert rank.opportunity(ev.copy(), OBJECTIVE, NOW, [n]) == rank.signals("grant", "closed", None)
    assert rank.opportunity(ev.copy(), OBJECTIVE, NOW, [n, n]) == rank.signals(None, None, None)
    for invalid in [
        dict(year=2029),
        dict(url="https://example.invalid/other"),
        dict(quote=""),
        dict(expires=(NOW.date() - timedelta(days=1)).isoformat()),
    ]:
        assert rank.opportunity(ev.copy(), OBJECTIVE, NOW, [{**n, **invalid}]) == rank.signals(
            None, None, None
        )


def test_same_name_is_not_an_alias():
    row = sample()
    lead = dict(
        author="A1",
        name="Synthetic Person",
        institution=row.institution_id,
        topic="NLP",
        checked_at=NOW,
        paper=row.papers[0].model_dump(),
    )
    state = dict(leads=[lead, {**lead, "author": "A2"}], papers={})
    results = rank.project({"id": uuid4(), "objective": OBJECTIVE}, state, {}, NOW)
    assert len(results) == 2 and all(x["identity"] == "conflict" for x in results)
    assert rank.alias("Tae-Woo Lee") == rank.alias("Taewoo Lee")


def test_admission_and_freshness():
    row = sample()
    assert rank.review(row, NOW) is None
    assert rank.signals("grant", None, None) == dict(
        funding="active grant", recruitment="unknown", eligibility="unknown"
    )
    assert rank.signals("vacancy", "open", None)["funding"] == "funded opening"
    assert rank.signals(None, "open", None)["funding"] == "unknown"
    for key, value in [
        ("identity", "conflict"),
        ("contact", "unverified"),
        ("identity", "unavailable"),
        ("recruitment", "not accepting"),
        ("eligibility", "incompatible"),
        ("papers", []),
    ]:
        assert rank.review(row.model_copy(update={key: value}), NOW)
    row.evidence.checked_at = NOW - timedelta(days=31)
    assert rank.review(row, NOW) and row.identity == "stale" and not row.evidence.email


@pytest.mark.parametrize("country", ["CN", "JP", "KR"])
def test_routes(country):
    rows = rank.routes(country, NOW)
    assert len(rows) == 2 and all(r.url.startswith("https://") and r.letter for r in rows)
    assert all(r.status == "stale" for r in rank.routes(country, NOW + timedelta(days=60)))


def test_verification_receipt_recovery(live, monkeypatch):
    c, auth, db = live
    a, _, _ = account(c, auth)
    rev = revision(c, a)
    monkeypatch.setenv("RS_LIVE_ENABLED", "1")

    def discovery(query, request):
        data = reply(query, request)
        data["items"][0]["paper"]["title"] = "Clinical language models"
        return data

    monkeypatch.setattr(oa, "dispatch", discovery)
    monkeypatch.setattr(
        official,
        "REGISTRY",
        {
            "test": dict(
                author="A111", institution="I74801974", name="Synthetic Example", work="W11"
            )
        },
    )
    seen = []

    def verify(query, request):
        assert active.info.transaction_status == TransactionStatus.IDLE
        assert query.payload() == {"sources": ["test"]}
        seen.append(request.request_id)
        return {
            "outcome": "ok",
            "verdicts": {
                "A111": {
                    "identity": "professor",
                    "evidence": sample().evidence.model_dump(mode="json"),
                }
            },
        }

    monkeypatch.setattr(verification, "dispatch", verify)
    job = submit(c, a, rev).json()
    with open_worker() as active:
        lease = worker.claim(active)
        for _ in range(18):
            assert worker.advance(active, lease)
            if seen:
                break
    assert len(seen) == 1
    db.execute("update rs_private.job set lease_until=now() where id=%s", (job["run_id"],))
    with open_worker() as active:
        worker.process(active, worker.claim(active))
        url = job["status_url"]
        m = c.get(url + "/matches", headers=a).json()["items"][0]
        assert m["contact"] == "verified" and m["block_reason"] is None
        assert c.get(url, headers=a).json()["budget"]["verifications"] == 1
        again = submit(c, a, rev).json()["status_url"]
        worker.process(active, worker.claim(active))
        assert c.get(again, headers=a).json()["budget"]["cache_hits"] == 4
    assert len(seen) == 1


def test_live_selection_authority(live, monkeypatch):
    c, auth, db = live
    a, _, _ = account(c, auth)
    b, _, _ = account(c, auth)
    rev = revision(c, a)
    other = revision(c, b)
    monkeypatch.setenv("RS_LIVE_ENABLED", "1")
    monkeypatch.setattr(oa, "dispatch", reply)
    job = submit(c, a, rev).json()
    with open_worker() as active:
        worker.process(active, worker.claim(active))
    url = job["status_url"]

    def save(ids, h=a, r=rev):
        return c.put(url + "/selection", headers=h, json={"revision_id": r, "match_ids": ids})

    real = c.get(url + "/matches", headers=a).json()
    assert len(real["routes"]) == 2
    assert save([real["items"][0]["id"]]).status_code == 409
    rows = [sample(i) for i in range(1, 8)]
    rows[-1].recruitment = "not accepting"
    rows[-2].evidence.checked_at -= timedelta(days=31)
    db.execute(
        "update rs_private.job set results=%s where id=%s",
        (Jsonb([r.model_dump(mode="json") for r in rows]), job["run_id"]),
    )
    ids = [str(r.id) for r in rows]
    assert save(ids[:2], b, other).status_code == 404
    assert save(ids[:2], a, other).status_code == 409
    assert save([ids[0], ids[0]]).status_code == 422
    assert save(ids[:6]).status_code == 422
    assert save([str(uuid4())]).status_code == 409
    assert save([ids[-1]]).status_code == 409
    assert save([ids[-2]]).status_code == 409
    for _ in range(2):
        assert save(ids[:2]).status_code == 200
    saved = c.get(url + "/matches", headers=a).json()["items"]
    assert [r["id"] for r in saved if r["selected"]] == ids[:2]
    assert save([]).status_code == 200
