"""Offline hostile-input tests for the local public source boundary."""

import json
import socket
import time
from datetime import datetime, timezone
from email.message import Message
from uuid import uuid4

import pytest
from rasaischolar import official as source, verification as v


@pytest.mark.parametrize(
    "address",
    [
        "127.0.0.1",
        "10.1.1.1",
        "169.254.169.254",
        "::1",
        "fd00::1",
        "224.0.0.1",
        "::ffff:127.0.0.1",
        "192.0.2.3",
    ],
)
def test_all_answers_must_be_safe(address, monkeypatch):
    monkeypatch.setattr(
        socket,
        "getaddrinfo",
        lambda *a, **k: [(socket.AF_INET, 1, 6, "", (ip, 443)) for ip in ("8.8.8.8", address)],
    )
    with pytest.raises(ValueError):
        source.addresses("example.invalid")


@pytest.mark.parametrize("case", ["redirect", "json", "gzip", "declared", "stream", "timeout"])
def test_bounded_body(case):
    class Response:
        headers = Message()
        status = 302 if case == "redirect" else 200
        length = None

        def getheader(self, k, d):
            return self.headers.get(k, d)

        def read1(self, n):
            return b"x" * n

    r = Response()
    r.headers["Content-Type"] = "application/json" if case == "json" else "text/html"
    if case == "gzip":
        r.headers["Content-Encoding"] = "gzip"
    if case == "declared":
        r.headers["Content-Length"] = str(source.LIMIT + 1)
    with pytest.raises((ValueError, TimeoutError)):
        source.read_body(r, False, time.monotonic() + (-1 if case == "timeout" else 2))


def test_page_denied_or_missing_no_contact(monkeypatch):
    ref = "mse-snu"
    row = source.REGISTRY[ref]
    monkeypatch.setitem(row, "reviewed", source.date.today().isoformat())
    monkeypatch.setattr(source.time, "sleep", lambda n: None)

    def forbidden(_, policy):
        assert policy
        return "User-agent: *\nDisallow: /"

    monkeypatch.setattr(source, "read", forbidden)
    assert not source.fragment(ref)["identity"]
    text = row["identity"] + " example@example.invalid"
    monkeypatch.setattr(source, "read", lambda _, policy=False: "" if policy else text)
    f = source.fragment(ref)
    assert f["identity"] and not f["contact"]
    text += " " + row["identity"]
    assert not source.fragment(ref)["identity"]
    with pytest.raises(KeyError):
        source.fragment("https://example.invalid")


def test_reject_invented_email_and_replays():
    now = time.time()
    req = v.envelope(uuid4(), uuid4(), 1).model_copy(
        update={"issued_at": int(now * 1000) - 1000, "expires_at": int(now * 1000) + 59000}
    )
    src = "ee-thu"
    entry = source.REGISTRY[src]
    p = v.pack(src, dict(identity=entry["identity"], position=entry["position"], contact=""))
    response = {
        **req.model_dump(mode="json"),
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "items": [
            dict(source=src, author=p["author"], role="Professor", status="professor", email=None)
        ],
    }

    def parse():
        return v.parse(json.dumps(response).encode(), req, [p], now)

    assert parse()["verdicts"][p["author"]]["identity"] == "professor"
    response["items"][0]["email"] = "fake@example.invalid"
    with pytest.raises(ValueError):
        parse()
    response["items"][0]["email"] = None
    response["request_id"] = str(uuid4())
    with pytest.raises(ValueError):
        parse()
    with pytest.raises(ValueError):
        v.Batch(sources=[src, src]).payload()
    with pytest.raises(ValueError):
        v.Batch(sources=["unknown"]).payload()
