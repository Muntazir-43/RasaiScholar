"""Server-only Google identity and a single draft-create operation. No mailbox reads."""

import base64
import hashlib
import json
import os
import re
import secrets
import time
from email.message import EmailMessage
from email.policy import SMTP
from urllib.parse import urlencode
from uuid import uuid4

import httpx
import jwt
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from dotenv import dotenv_values
from psycopg.errors import UniqueViolation

from . import store
from .config import ROOT
from .security import fail

CALLBACK = "http://127.0.0.1:3000/api/oauth/gmail/callback"
COMPOSE = "https://www.googleapis.com/auth/gmail.compose"
SCOPES = {"openid", "email", COMPOSE}
TOKEN = "https://oauth2.googleapis.com/token"
USER = "https://openidconnect.googleapis.com/v1/userinfo"
CERTS = "https://www.googleapis.com/oauth2/v3/certs"
DRAFTS = "https://gmail.googleapis.com/gmail/v1/users/me/drafts"


def config():
    v = dotenv_values(ROOT / ".env", encoding="utf-8-sig", interpolate=False)
    cid, secret, redirect = [
        v.get("RASAISCHOLAR_GOOGLE_" + k) for k in ("CLIENT_ID", "CLIENT_SECRET", "REDIRECT_URI")
    ]
    if not (os.getenv("RS_GMAIL_ENABLED") == "1" and secret and cid and redirect == CALLBACK):
        fail(503, "OAUTH_DISABLED")
    return dict(client_id=cid, client_secret=secret)


def digest(s):
    return hashlib.sha256(s.encode()).digest()


def b64(b):
    return base64.urlsafe_b64encode(b).decode().rstrip("=")


def cipher():
    # This key belongs to this disposable database lifetime and never reaches Next.
    return AESGCM(bytes.fromhex(os.environ["RS_MAIL_KEY_V1"]))


def seal(owner, context, obj):
    nonce = secrets.token_bytes(12)
    return (
        b"\x01"
        + nonce
        + cipher().encrypt(nonce, json.dumps(obj).encode(), f"{owner}/{context}/1".encode())
    )


def unseal(owner, context, blob):
    if blob[:1] != b"\x01":
        raise ValueError("Unknown key version")
    return json.loads(cipher().decrypt(blob[1:13], blob[13:], f"{owner}/{context}/1".encode()))


def google(url, **kw):
    if url not in (TOKEN, CERTS, USER):
        raise ValueError("Unsupported endpoint")
    with httpx.Client(trust_env=False, timeout=6, follow_redirects=False) as client:
        r = client.request("POST" if url == TOKEN else "GET", url, **kw)
        if r.status_code != 200 or len(r.content) > 65536:
            raise ValueError("Provider rejected request")
        return r.json()


def scope(value):
    if (
        set(value.replace("https://www.googleapis.com/auth/userinfo.email", "email").split())
        != SCOPES
    ):
        raise ValueError("Scope mismatch")


def claims(encoded, cid, nonce):
    header = jwt.get_unverified_header(encoded)
    jwk = next(j for j in google(CERTS)["keys"] if j["kid"] == header["kid"] and j["kty"] == "RSA")
    data = jwt.decode(
        encoded,
        jwt.PyJWK.from_dict(jwk).key,
        algorithms=["RS256"],
        audience=cid,
        issuer=["https://accounts.google.com", "accounts.google.com"],
        options={"require": ["iat", "sub", "exp", "email", "nonce"], "strict_aud": True},
    )
    if (
        not secrets.compare_digest(data["nonce"], nonce)
        or data.get("email_verified") is not True
        or data.get("azp", cid) != cid
    ):
        raise ValueError("Wrong identity")
    return data


def identity(token, subject, email):
    data = google(USER, headers={"Authorization": "Bearer " + token})
    if data["sub"] != subject or data.get("email_verified") is not True or data["email"] != email:
        raise ValueError("Mailbox mismatch")


def binding(db, owner):
    return db.execute("select * from rs_private.mailbox where owner_id=%s", (owner,)).fetchone()


def begin(settings, user, destination):
    cfg = config()
    state, nonce, verifier = (secrets.token_urlsafe(48) for _ in range(3))
    with store.transaction(settings, user.id) as db:
        store.account(db, user.id, lock=True)
        if binding(db, user.id):
            fail(409, "DISCONNECT_FIRST")
        data = seal(user.id, user.session, dict(nonce=nonce, verifier=verifier, to=destination))
        db.execute("delete from rs_private.oauth_attempt where owner_id=%s", (user.id,))
        db.execute(
            """insert into rs_private.oauth_attempt values
            (%s,%s,%s,%s,clock_timestamp()+interval '10 minutes')""",
            (user.id, user.session, digest(state), data),
        )
    return "https://accounts.google.com/o/oauth2/v2/auth?" + urlencode(
        dict(
            client_id=cfg["client_id"],
            redirect_uri=CALLBACK,
            response_type="code",
            state=state,
            nonce=nonce,
            scope=" ".join(sorted(SCOPES)),
            access_type="offline",
            prompt="select_account consent",
            code_challenge_method="S256",
            code_challenge=b64(digest(verifier)),
        )
    )


def complete(settings, user, state, code):
    with store.transaction(settings, user.id) as db:
        store.account(db, user.id, lock=True)
        row = db.execute(
            """delete from rs_private.oauth_attempt where owner_id=%s and
            session_id=%s and state_hash=%s and expires>clock_timestamp() returning verifier""",
            (user.id, user.session, digest(state)),
        ).fetchone()
    if not row:
        fail(403, "INVALID_OAUTH_STATE")
    data = unseal(user.id, user.session, row["verifier"])
    if not code:
        return data["to"], False
    cfg = config()
    try:
        t = google(
            TOKEN,
            data=dict(
                **cfg,
                code=code,
                code_verifier=data["verifier"],
                grant_type="authorization_code",
                redirect_uri=CALLBACK,
            ),
        )
        scope(t["scope"])
        info = claims(t["id_token"], cfg["client_id"], data["nonce"])
        sub, email = info["sub"], info["email"]
        if not t["refresh_token"] or not re.fullmatch(r"[\w.+-]+@[\w.-]+\.\w+", email):
            raise ValueError()
        identity(t["access_token"], sub, email)
        version = uuid4()
        encrypted = seal(
            user.id,
            version,
            dict(
                sub=sub,
                email=email,
                refresh=t["refresh_token"],
                token=t["access_token"],
                expires=time.time() + int(t["expires_in"]),
            ),
        )
        with store.transaction(settings, user.id) as db:
            store.account(db, user.id, lock=True)
            db.execute(
                """insert into rs_private.mailbox(owner_id,version,subject_hash,label,secret)
                          values (%s,%s,%s,%s,%s)""",
                (
                    user.id,
                    version,
                    digest(sub),
                    email[:1] + "•••@" + email.split("@")[1],
                    encrypted,
                ),
            )
    except (
        UniqueViolation,
        ValueError,
        KeyError,
        TypeError,
        StopIteration,
        jwt.PyJWTError,
        httpx.HTTPError,
    ):
        return data["to"], False
    return data["to"], True


def access(box):
    cfg = config()
    info = unseal(box["owner_id"], box["version"], box["secret"])
    if digest(info["sub"]) != box["subject_hash"] or box["revoking"]:
        raise ValueError("Stale grant")
    if info["expires"] < time.time() + 90:
        t = google(
            TOKEN, data=dict(**cfg, refresh_token=info["refresh"], grant_type="refresh_token")
        )
        scope(t["scope"])
        info.update(
            token=t["access_token"],
            expires=time.time() + int(t["expires_in"]),
            refresh=t.get("refresh_token", info["refresh"]),
        )
    identity(info["token"], info["sub"], info["email"])
    return info


def disconnect(settings, owner):
    with store.transaction(settings, owner) as db:
        store.account(db, owner, lock=True, require=False)
        db.execute("delete from rs_private.oauth_attempt where owner_id=%s", (owner,))
        box = db.execute(
            "update rs_private.mailbox set revoking=true where owner_id=%s returning *", (owner,)
        ).fetchone()
    if not box:
        return
    try:
        info = unseal(owner, box["version"], box["secret"])
        r = httpx.post(
            "https://oauth2.googleapis.com/revoke",
            data={"token": info["refresh"]},
            timeout=6,
            trust_env=False,
            follow_redirects=False,
        )
        if r.status_code != 200 and not (
            r.status_code == 400 and r.json().get("error") == "invalid_token"
        ):
            fail(503, "REVOCATION_PENDING")
    except (httpx.HTTPError, ValueError):
        fail(503, "REVOCATION_PENDING")
    with store.transaction(settings, owner) as db:
        db.execute(
            "delete from rs_private.mailbox where owner_id=%s and version=%s",
            (owner, box["version"]),
        )


def raw_message(recipient, subject, body):
    if not re.fullmatch(r"[A-Za-z0-9._+-]+@[A-Za-z0-9.-]+\.[a-zA-Z]+", recipient) or re.search(
        r"[\r\n]", subject
    ):
        raise ValueError("Unsafe message")
    msg = EmailMessage(policy=SMTP)
    msg["To"] = recipient
    msg["Subject"] = subject
    msg.set_content(body)
    return base64.urlsafe_b64encode(msg.as_bytes()).decode("ascii")


def create(token, raw):
    # Never retry a provider POST. Even an unparsable success can mean a saved draft.
    try:
        r = httpx.post(
            DRAFTS,
            headers={"Authorization": "Bearer " + token},
            json={"message": {"raw": raw}},
            follow_redirects=False,
            trust_env=False,
            timeout=10,
        )
        if r.status_code in (401, 403):
            return "reconnect_required", None
        if r.status_code in (200, 201):
            key = r.json()["id"]
            if isinstance(key, str) and re.fullmatch(r"[a-zA-Z0-9_-]{1,256}", key):
                return "created", key
    except (httpx.HTTPError, KeyError, ValueError, TypeError):
        pass
    return "reconciliation_required", None
