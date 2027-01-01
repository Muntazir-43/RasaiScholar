"""Opaque, one-minute W04 return contract. Only the worker can consume a decision."""

import json
import re
import sqlite3
import time
from email.utils import parsedate_to_datetime
from uuid import uuid4

import httpx
from dotenv import dotenv_values

from .config import ROOT
from .openalex import STOP, local_config


def reserve(path):
    with sqlite3.connect(path) as db:
        db.execute("begin immediate")
        db.execute("create table if not exists phase6(at real not null)")
        # 110 inclusive of three pinned tests. Leave seven more for manual intervention.
        if (
            time.time() >= STOP.timestamp()
            or db.execute("select count(*) from phase6").fetchone()[0] >= 100
        ):
            raise ValueError("Budget exhausted")
        db.execute("insert into phase6 values(?)", (time.time(),))


def config():
    cfg, keys = local_config()
    path = json.loads((ROOT / "private/rs-w04.json").read_text())["W04"]
    v = dotenv_values(ROOT / ".env", encoding="utf-8-sig", interpolate=False)
    key = v.get("RS_W04_KEY", "")
    third = json.loads((ROOT / "private/rs-w03.json").read_text())["W03"]
    if (
        not re.fullmatch("[a-f0-9]{32}", path)
        or path in (*cfg.values(), third)
        or not re.fullmatch("[A-Fa-f0-9]{64}", key)
        or key in (*keys.values(), v.get("RS_W03_KEY"))
    ):
        raise ValueError("Binding unavailable")
    return cfg["origin"], path, key


def payload(item, challenge, approval, attempt=1):
    return dict(
        version=1,
        tool="W04",
        action="create_draft",
        scope="gmail.compose",
        eligible=True,
        approved=True,
        grounded=True,
        attempt=attempt,
        operation_id=str(uuid4()),
        request_id=str(uuid4()),
        challenge=str(challenge),
        approval=str(approval),
        item=str(item),
    )


def valid(sent, received, now):
    keys = {"request_id", "operation_id", "challenge", "item", "approval", "attempt"}
    return (
        type(received) is dict
        and received.keys() == keys | {"decision", "at"}
        and all(type(received[k]) is type(sent[k]) and received[k] == sent[k] for k in keys)
        and received["decision"] == "allow"
        and type(received["at"]) is int
        and sent["issued_at"] <= received["at"] <= now + 4000
        and sent["issued_at"] <= now < sent["expires_at"]
    )


def exchange(body, *, probe=None):
    origin, path, key = config()
    with httpx.Client(timeout=7, trust_env=False, follow_redirects=False) as client:
        begin = time.monotonic()
        head = client.head(origin + "/healthz", headers={"Cache-Control": "no-cache"})
        ref = parsedate_to_datetime(head.headers["date"]).timestamp()
        if (
            head.status_code != 200
            or abs(time.time() - ref) > 180
            or time.monotonic() - begin > 5
            or head.headers.get("age", "0") != "0"
        ):
            raise ValueError("Clock unavailable")
        issued = int(ref * 1000) - (120000 if probe == "expired" else 0)
        sent = {**body, "issued_at": issued, "expires_at": issued + 60000}
        reserve(ROOT / "private/phase4.sqlite")
        with client.stream(
            "POST",
            origin + "/webhook/" + path,
            json=sent,
            headers={"X-Rasai-Key": "invalid" if probe == "bad_key" else key},
        ) as response:
            if response.status_code != 200:
                return response.status_code, False
            if response.headers.get("content-type", "").split(";")[0] != "application/json":
                raise ValueError("Invalid media type")
            raw = bytearray()
            for chunk in response.iter_bytes(2048):
                raw.extend(chunk)
                if len(raw) > 4096 or time.monotonic() - begin > 15:
                    raise ValueError("Response limit")
        return 200, valid(sent, json.loads(raw), int((ref + time.monotonic() - begin) * 1000))
