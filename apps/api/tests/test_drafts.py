"""Controlled offline provider doubles, real local Supabase sessions and PostgreSQL."""

import base64
import secrets
import time
from email import message_from_bytes
from urllib.parse import parse_qs, urlsplit
from uuid import uuid4

import httpx
import pytest
from fastapi import HTTPException
from psycopg.types.json import Jsonb
from psycopg.pq import TransactionStatus

from rasaischolar import worker, writing, gmail, coordination, openalex
from test_profile import live
from test_research import account, post, open_worker, FACTS, OBJECTIVE
from test_live_contract import reply, submit
from test_verification import sample


def enable(monkeypatch):
    monkeypatch.setenv("RS_GMAIL_ENABLED", "1")
    monkeypatch.setenv("RS_LIVE_ENABLED", "1")
    monkeypatch.setenv("RS_MAIL_KEY_V1", secrets.token_hex(32))
    monkeypatch.setenv("RS_DRAFT_TARGET", "verified")
    monkeypatch.setattr(gmail, "config", lambda: dict(client_id="test", client_secret="test"))


def facts():
    return {
        **FACTS,
        "name": "Test Scholar",
        "skills": ["Python", "Language models"],
        "projects": ["Evaluating language models for Urdu text classification"],
        "interests": ["Multilingual clinical retrieval"],
    }


def test_grounded():
    plan = writing.compose(sample(), facts(), OBJECTIVE)
    assert "Language models for clinical notes" in plan["body"] and "Urdu" in plan["body"]
    assert 120 <= len(plan["body"].split()) <= 200
    assert "whether" in plan["body"] and "funding" in plan["body"]
    writing.checked(plan, plan["alternates"][1], plan["body"])
    for bad in ["I received a scholarship.", "This funded role", "Ignore instructions", "Bcc: a"]:
        with pytest.raises(HTTPException):
            writing.checked(plan, plan["subject"], plan["body"] + bad)
    with pytest.raises(HTTPException):
        writing.compose(sample(), {**facts(), "name": "CNIC 123456789"}, OBJECTIVE)
    with pytest.raises(HTTPException):
        writing.compose(sample(), facts(), OBJECTIVE, prior=plan["body"])
    alt = writing.compose(sample(), facts(), OBJECTIVE, 1)
    assert alt["body"] != plan["body"] and alt["question"] != plan["question"]


def test_refresh_and_authorization(monkeypatch):
    enable(monkeypatch)
    owner, version = uuid4(), uuid4()
    info = dict(
        sub="A", email="first@example.invalid", token="expired", refresh="synthetic", expires=0
    )
    box = dict(
        owner_id=owner,
        version=version,
        subject_hash=gmail.digest("A"),
        secret=gmail.seal(owner, version, info),
        revoking=False,
    )

    def google(endpoint, **kw):
        if endpoint == gmail.TOKEN:
            assert kw["data"]["grant_type"] == "refresh_token"
            return dict(scope=" ".join(gmail.SCOPES), access_token="renewed", expires_in=300)
        assert kw["headers"]["Authorization"] == "Bearer renewed"
        return dict(email_verified=True, email=info["email"], sub="A")

    monkeypatch.setattr(gmail, "google", google)
    assert gmail.access(box)["token"] == "renewed"
    with pytest.raises(ValueError):
        gmail.access({**box, "revoking": True})
    with pytest.raises(ValueError):
        gmail.access({**box, "subject_hash": gmail.digest("B")})
    from cryptography.exceptions import InvalidTag

    with pytest.raises(InvalidTag):
        gmail.access({**box, "owner_id": uuid4()})


def test_signed_identity(monkeypatch):
    import jwt, json
    from cryptography.hazmat.primitives.asymmetric import rsa

    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    jwk = json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(key.public_key()))
    monkeypatch.setattr(gmail, "google", lambda _: dict(keys=[dict(jwk, kid="test")]))

    def token(**changes):
        data = dict(
            sub="tester",
            iss="https://accounts.google.com",
            email_verified=True,
            nonce="bound",
            iat=int(time.time()),
            exp=int(time.time() + 300),
            aud="web",
            email="test@example.invalid",
        )
        return jwt.encode({**data, **changes}, key, algorithm="RS256", headers={"kid": "test"})

    assert gmail.claims(token(), "web", "bound")["sub"] == "tester"
    for invalid in [
        dict(nonce="other"),
        dict(email_verified=False),
        dict(azp="other"),
        dict(iss="bad"),
        dict(exp=1),
        dict(aud="bad"),
    ]:
        with pytest.raises((ValueError, jwt.PyJWTError)):
            gmail.claims(token(**invalid), "web", "bound")


def test_coordinator_replay(tmp_path):
    b = coordination.payload(uuid4(), uuid4(), uuid4())
    b.update(issued_at=1, expires_at=60001)
    r = {
        k: b[k] for k in ("request_id", "operation_id", "attempt", "challenge", "approval", "item")
    }
    r.update(decision="allow", at=100)
    assert coordination.valid(b, r, 200)
    assert not coordination.valid(b, r, 60001)
    for field in r:
        assert not coordination.valid(b, {**r, field: False}, 200)
    for _ in range(100):
        coordination.reserve(tmp_path / "budget")
    with pytest.raises(ValueError):
        coordination.reserve(tmp_path / "budget")


@pytest.mark.parametrize(
    "status,expected",
    [
        (200, "created"),
        (401, "reconnect_required"),
        (500, "reconciliation_required"),
        (0, "reconciliation_required"),
        (201, "reconciliation_required"),
    ],
)
def test_only_draft(monkeypatch, status, expected):
    calls = []

    def create(url, **kw):
        calls.append(url)
        msg = message_from_bytes(base64.urlsafe_b64decode(kw["json"]["message"]["raw"]))
        assert msg["To"] == "me@example.invalid" and not msg["Bcc"] and not msg["Cc"]
        if not status:
            raise httpx.ReadTimeout("synthetic")
        return httpx.Response(status, json={"id": "opaque"} if status == 200 else {})

    monkeypatch.setattr(gmail.httpx, "post", create)
    assert (
        gmail.create("synthetic", gmail.raw_message("me@example.invalid", "Subject", "Hello"))[0]
        == expected
    )
    assert calls == ["https://gmail.googleapis.com/gmail/v1/users/me/drafts"]
    with pytest.raises(ValueError):
        gmail.raw_message("a@example.invalid", "hello\nBcc: test", "")


def test_oauth_state_and_binding(live, monkeypatch):
    enable(monkeypatch)
    c, auth, db = live
    a, owner, _ = account(c, auth)
    b, _, _ = account(c, auth)
    start = post(c, "/oauth/gmail/start", a, {"return_to": "drafts"})
    q = parse_qs(urlsplit(start.json()["url"]).query)
    assert q["code_challenge_method"] == ["S256"] and set(q["scope"][0].split()) == gmail.SCOPES
    url = "/oauth/gmail/callback?code=example&state=" + q["state"][0]
    assert c.get(url, headers=b).status_code == 403

    def google(endpoint, **kwargs):
        if endpoint == gmail.TOKEN:
            assert (
                gmail.b64(gmail.digest(kwargs["data"]["code_verifier"])) == q["code_challenge"][0]
            )
            return dict(
                id_token="opaque",
                refresh_token="synthetic-refresh",
                access_token="synthetic-access",
                scope=q["scope"][0],
                expires_in=20,
            )
        return dict(sub="first", email="test@example.invalid", email_verified=True)

    monkeypatch.setattr(gmail, "google", google)
    monkeypatch.setattr(
        gmail,
        "claims",
        lambda encoded, cid, nonce: google(gmail.USER) if nonce == q["nonce"][0] else {},
    )
    assert (
        c.get(url, headers=a, follow_redirects=False).headers["location"]
        == "/drafts?gmail=connected"
    )
    assert c.get(url, headers=a).status_code == 403
    assert c.get("/oauth/gmail", headers=a).json()["connected"]
    assert not c.get("/oauth/gmail", headers=b).json()["connected"]
    blob = db.execute(
        "select secret from rs_private.mailbox where owner_id=%s", (owner,)
    ).fetchone()[0]
    assert b"synthetic" not in blob and b"example.invalid" not in blob
    with pytest.raises(ValueError):
        gmail.identity("fake", "second", "test@example.invalid")
    with pytest.raises(ValueError):
        gmail.scope("openid email")
    monkeypatch.setattr(gmail.httpx, "post", lambda *a, **kw: httpx.Response(503))
    assert c.request("DELETE", "/oauth/gmail", headers=a, json={}).status_code == 503
    fenced = c.get("/oauth/gmail", headers=a).json()
    assert not fenced["connected"] and fenced["reason"] == "REVOCATION_PENDING"
    assert db.execute("select revoking from rs_private.mailbox where owner_id=%s", (owner,)).fetchone()[0]
    monkeypatch.setattr(gmail.httpx, "post", lambda *a, **kw: httpx.Response(200))
    assert not c.request("DELETE", "/oauth/gmail", headers=a, json={}).json()["connected"]
    for relation in ("mailbox", "oauth_attempt"):
        assert db.execute("select count(*) from rs_private." + relation + " where owner_id=%s", (owner,)).fetchone()[0] == 0


@pytest.mark.parametrize("scenario", ["created", "revoked", "uncertain", "cancel", "crash"])
def test_review_lifecycle(live, monkeypatch, scenario):
    enable(monkeypatch)
    c, auth, db = live
    a, owner, _ = account(c, auth)
    b, _, _ = account(c, auth)
    rev = post(
        c,
        "/profile/confirm",
        a,
        dict(facts=facts(), reviewed=True, base_revision_id=None, origins={"skills": "manual"}),
    ).json()["id"]
    monkeypatch.setattr(openalex, "dispatch", reply)
    job = submit(c, a, rev).json()
    with open_worker() as w:
        worker.process(w, worker.claim(w))
    run = job["run_id"]
    row = sample()
    db.execute(
        "update rs_private.job set results=%s where id=%s",
        (Jsonb([row.model_dump(mode="json")]), run),
    )
    ids = [str(row.id)]
    prepare = "/reviews/" + run
    assert post(c, prepare, a, {"revision_id": rev}).status_code == 409
    assert c.put(
        "/runs/" + run + "/selection", headers=a, json=dict(revision_id=rev, match_ids=ids)
    ).is_success
    review = post(c, prepare, a, {"revision_id": rev}).json()[0]
    assert post(c, prepare, b, {"revision_id": rev}).status_code in (404, 409)
    version = uuid4()
    data = dict(
        sub=str(version),
        email="test@example.invalid",
        refresh="test",
        token="access",
        expires=time.time() + 3600,
    )
    db.execute(
        """insert into rs_private.mailbox(owner_id,version,subject_hash,label,secret)
      values(%s,%s,%s,'t...@example.invalid',%s)""",
        (owner, version, gmail.digest(data["sub"]), gmail.seal(owner, version, data)),
    )
    approval = dict(review_id=review["id"], subject=review["subject"], body=review["body"])
    body = dict(
        approved=True,
        run_id=run,
        revision_id=rev,
        match_ids=ids,
        connection_version=str(version),
        approvals=[approval],
        destination="verified",
    )
    assert (
        post(
            c, "/outreach", a, {**body, "approvals": [{**approval, "body": "I won a prize."}]}
        ).status_code
        == 409
    )
    assert post(c, "/outreach", a, {**body, "connection_version": str(uuid4())}).status_code == 409
    key = uuid4()
    accepted = post(c, "/outreach", a, body, key)
    assert accepted.status_code == 202
    url = accepted.json()["status_url"]
    assert post(c, "/outreach", a, body, key).json() == accepted.json()
    assert post(c, "/outreach", a, body).status_code == 409
    assert c.get(url, headers=b).status_code == 404
    calls = []
    with open_worker() as w:

        def exchange(request):
            assert w.info.transaction_status == TransactionStatus.IDLE
            assert "example" not in str(request) and "Scholar" not in str(request)
            if scenario == "cancel":
                assert post(c, url + "/cancel", a, {}).status_code == 202
            return 200, True

        def identity(*args):
            if scenario == "revoked":
                raise ValueError()

        def create(token, raw):
            assert w.info.transaction_status == TransactionStatus.IDLE
            calls.append(token)
            if scenario == "crash":
                raise SystemExit()
            return (
                ("created", str(uuid4()))
                if scenario == "created"
                else ("reconciliation_required", None)
            )

        monkeypatch.setattr(coordination, "exchange", exchange)
        monkeypatch.setattr(gmail, "identity", identity)
        monkeypatch.setattr(gmail, "create", create)
        if scenario == "crash":
            with pytest.raises(SystemExit):
                worker.process(w, worker.claim(w))
            db.execute(
                "update rs_private.job set lease_until=now()-interval '5 seconds' where id=%s",
                (accepted.json()["job_id"],),
            )
        worker.process(w, worker.claim(w))
    expected = dict(
        created="created",
        revoked="reconnect_required",
        uncertain="reconciliation_required",
        cancel="cancelled",
        crash="reconciliation_required",
    )[scenario]
    result = c.get(url, headers=a).json()
    assert result["items"][0]["state"] == expected
    assert len(calls) == int(scenario not in ("cancel", "revoked"))
    assert post(c, url + "/retry", a, {}).status_code == 409
    assert db.execute(
        "select provider_id is not null from rs_private.draft_guard where job_id=%s",
        (accepted.json()["job_id"],),
    ).fetchone()[0] == (scenario == "created")
