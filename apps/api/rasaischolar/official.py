"""No user URL. Pin the verified public peer, use TLS SNI and read bounded HTML only."""

import http.client
import ipaddress
import json
import queue
import socket
import ssl
import threading
import time
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser
from datetime import date

REGISTRY = json.loads(Path(__file__).with_name("official.json").read_text(encoding="utf8"))
LIMIT = 1024 * 1024
AGENT = "RasaiScholarResearch"


def addresses(host):
    result = queue.Queue(maxsize=1)

    def resolve():
        try:
            result.put(socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM))
        except OSError:
            result.put([])

    threading.Thread(target=resolve, daemon=True).start()
    try:
        entries = result.get(timeout=3)
    except queue.Empty:
        raise TimeoutError("DNS timeout") from None
    if not entries:
        raise OSError("No address")
    for family, _, _, _, destination in entries:
        ip = ipaddress.ip_address(destination[0])
        if (
            family not in (socket.AF_INET, socket.AF_INET6)
            or not ip.is_global
            or ip.is_multicast
            or ip.is_reserved
            or ip.is_loopback
            or ip.is_link_local
            or getattr(ip, "ipv4_mapped", None)
            or getattr(ip, "sixtofour", None)
            or getattr(ip, "teredo", None)
            or destination[1] != 443
        ):
            raise ValueError("Blocked destination")
    return sorted(entries, key=lambda x: x[0] != socket.AF_INET)


class Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.skip = 0
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "template", "noscript", "svg", "iframe"):
            self.skip += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style", "template", "noscript", "svg", "iframe"):
            self.skip = max(0, self.skip - 1)

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)

    def visible(self):
        return " ".join(" ".join(self.parts).split())


def read_body(response, policy, end):
    if policy and response.status == 404:
        return ""
    if (
        response.status != 200
        or response.getheader("Content-Encoding", "identity").lower() != "identity"
    ):
        raise ValueError("Unavailable source")
    media = response.headers.get_content_type()
    if media not in (("text/plain",) if policy else ("text/html", "application/xhtml+xml")):
        raise ValueError("Unsupported media")
    cap = 65536 if policy else LIMIT
    if int(response.getheader("Content-Length", "0")) > cap:
        raise ValueError("Oversize")
    body = bytearray()
    while time.monotonic() < end:
        chunk = response.read1(min(16384, cap + 1 - len(body)))
        if not chunk:
            if response.length:
                raise ValueError("Incomplete")
            return body.decode("utf-8-sig", errors="strict")
        body.extend(chunk)
        if len(body) > cap:
            raise ValueError("Oversize")
    raise TimeoutError("Deadline")


def read(source, *, policy=False):
    row = REGISTRY[source]
    parts = urlsplit(row["url"])
    host = parts.hostname
    if (
        not host
        or parts.netloc != host
        or not host.endswith("." + row["domain"])
        or parts.scheme != "https"
        or parts.query
        or parts.fragment
        or not re.fullmatch(r"/[a-zA-Z0-9_./-]+", parts.path)
        or ".." in parts.path
    ):
        raise ValueError("Refused source")
    path = "/robots.txt" if policy else parts.path
    end = time.monotonic() + 8
    family, kind, proto, _, peer = addresses(host)[0]
    context = ssl.create_default_context()
    with socket.socket(family, kind, proto) as sock:
        sock.settimeout(3)
        sock.connect(peer)
        if sock.getpeername()[:2] != peer[:2]:
            raise ValueError("Peer mismatch")
        with context.wrap_socket(sock, server_hostname=host) as tls:
            if tls.getpeername()[:2] != peer[:2]:
                raise ValueError("Peer mismatch")
            tls.settimeout(max(0.1, min(4, end - time.monotonic())))

            def cutoff():
                try:
                    tls.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass

            timer = threading.Timer(max(0, end - time.monotonic()), cutoff)
            timer.start()
            try:
                tls.sendall(
                    (
                        f"GET {path} HTTP/1.1\r\nHost: {host}\r\nUser-Agent: {AGENT}\r\n"
                        "Accept-Encoding: identity\r\nConnection: close\r\n\r\n"
                    ).encode("ascii")
                )
                with http.client.HTTPResponse(tls) as response:
                    response.begin()
                    body = read_body(response, policy, end)
                    if time.monotonic() >= end:
                        raise TimeoutError("Deadline")
            finally:
                timer.cancel()
    if policy:
        return body
    parser = Text()
    parser.feed(body)
    parser.close()
    return parser.visible()


def fragment(source):
    """Return only the reviewed identity line, title and a literal adjacent work address."""
    r = REGISTRY[source]
    empty = dict(identity="", position="", contact="")
    try:
        age = (date.today() - date.fromisoformat(r["reviewed"])).days
        if not 0 <= age <= 7:
            return empty
        p = RobotFileParser()
        p.parse(read(source, policy=True).splitlines())
        if not p.can_fetch(AGENT, r["url"]) or p.crawl_delay(AGENT) or p.request_rate(AGENT):
            return empty
        time.sleep(1.15)
        text = read(source)
        start = text.find(r["identity"])
        if start < 0 or text.count(r["identity"]) != 1:
            return empty
        # Individual faculty pages only. Never send a biography, phone or unrelated field.
        excerpt = text[start : start + 270]
        if r["position"] not in r["identity"] and r["position"] not in excerpt[:100]:
            return empty
        emails = re.findall(
            r"(?<![\w.+-])[\w.+-]+@" + re.escape(r["domain"]) + r"(?![\w.-])", excerpt, re.I
        )
        return dict(
            identity=r["identity"],
            position=r["position"],
            contact=emails[0] if r["contact"] and len(emails) == 1 and len(emails[0]) < 160 else "",
        )
    except (OSError, ValueError, http.client.HTTPException, AssertionError):
        return empty
