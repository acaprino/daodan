#!/usr/bin/env python3
"""Standalone, zero-dependency transparent egress proxy: the gateway of a network that has no other way out.

No program on that network is told about it: no proxy variable, no setting. It answers every DNS question with its
own address (:53), then relays what arrives there by the name the client itself states: the server name of the TLS
greeting (:443). It never decrypts and never answers as the server. In the clear (:80) it passes one thing: a file of
an apt archive, a request a connection, which it fetches itself from the host the `Host` header names (`fetch`).
A client that has no network of its own and is told the gateway's address can still ask it for a tunnel (`CONNECT
<host>:443`, :3128): the same hosts, the same answers.

Autonomous and reusable outside Daodan:
- Standard library only; zero imports from `daodan` and zero regular expressions.
- Zero built-in whitelist: `allowed` and `canonical` default to `()` everywhere; callers supply
  their allowed host list at initialization or CLI startup.
- Self-contained script source (`script_source` / `PROXY_SCRIPT`): can run directly in-process,
  as `python egress_proxy.py [host ...]`, or injected via `python -c` into bare containers.

The TLS greeting and the HTTP head are read by the standard library's own parsers (`ssl`, `http.client`). The DNS
question is read here (`dns_answer`): the standard library has no DNS message parser. Evaluated ready-made tools:
CoreDNS 1.14 (its `template` plugin gives the same answers, but it is one more image and container in every run, its
binary carries a file capability that cannot start under `--cap-drop ALL`, and it must be told the gateway's address),
dnsmasq (`--address=/#/<ip>`: no pinned official image, and the gateway's image has none of it), dnspython (a
dependency the bare image of the gateway does not carry).

Evaluated ready-made proxies (`T3.A`): Smokescreen v1.0.1 and Squid (explicit proxies: a program must be told about
them, one by one; no connection hold for interactive approval), mitmproxy (unneeded TLS interception), OpenSnitch,
tun2proxy and sing-box (all need `CAP_NET_ADMIN`, the last two also `/dev/net/tun`, in every run).
"""

import argparse
import base64
from collections.abc import Iterable
import hashlib
import http.client
import io
import ipaddress
import json
import os
from pathlib import Path
import selectors
import socket
import ssl
import struct
import sys
import tarfile
import threading
import time
from typing import BinaryIO, NamedTuple, TextIO
import zlib

DNS_PORT, HTTP_PORT, TLS_PORT = 53, 80, 443  # where a program that was told nothing looks for a name and a server
TUNNEL_PORT = 3128  # where a client that is told so asks for a tunnel (`CONNECT`)
# Measured for parallel package restores (e.g. Gradle opens up to 82 concurrent connections; 256 active
# connections stay bounded in memory at ~28 MiB RSS).
MAX_CONNECTIONS = 256
HEAD_CAP = 64 * 1024  # what a TLS greeting or an HTTP request head may hold before it has named its host
HEAD_SECONDS = 30  # and the time it has for all of it: a client that sends a byte now and then keeps no connection
EVENTS = 4096  # the distinct events, and the closed connections, a gateway writes: its log is read whole, again and again
DNS_TTL = 60  # seconds: the answer is the same for the whole life of the gateway
ANSWER_DIR = "/tmp/daodan-answers"
ASK_ENV = "DAODAN_ASK"

MARK_REFUSED = "@@daodan-refused "
MARK_ALLOWED = "@@daodan-allowed "
MARK_CONTACT_LIMIT = "@@daodan-contact-limit"
MARK_UNREACHED = "@@daodan-unreached "
MARK_ASKED = "@@daodan-asked "
MARK_GONE = "@@daodan-gone "
MARK_FULL = "@@daodan-full"

NAT64_WELL_KNOWN = ipaddress.IPv6Network("64:ff9b::/96")
IPAddress = ipaddress.IPv4Address | ipaddress.IPv6Address

BODY_HEADERS = frozenset({b"content-length", b"transfer-encoding"})  # a request that has a body has one of them
HOP_BY_HOP_HEADERS = BODY_HEADERS | {
    b"connection",
    b"proxy-connection",
    b"keep-alive",
    b"proxy-authorization",
    b"te",
    b"upgrade",
}
HEADER_TOKEN_BYTES = frozenset(
    b"!#$%&'*+-.^_`|~0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
)
HOST_LETTERS = frozenset("abcdefghijklmnopqrstuvwxyz0123456789-._")


class Answers(NamedTuple):
    """What a client is told in its own protocol: that its host stays closed, that the host is not there and that the
    way is open (a tunnel's client waits for it)."""

    refused: bytes
    failed: bytes = b""
    opened: bytes = b""


HTTP = Answers(b"HTTP/1.1 403 Forbidden\r\n\r\n", b"HTTP/1.1 502 Bad Gateway\r\n\r\n")
TUNNEL = HTTP._replace(opened=b"HTTP/1.1 200 Connection established\r\n\r\n")
FULL = b"HTTP/1.1 503 Service Unavailable\r\nRetry-After: 1\r\n\r\n"
# A TLS record of one fatal alert, `internal_error` (RFC 8446, sections 5.1 and 6): what a TLS client is told where
# its host is open and the gateway did not reach it. OpenSSL writes an alert only for a greeting it refuses.
TLS_UNREACHED = bytes((21, 3, 3, 0, 2, 2, 80))


def parse_ip(text: str) -> IPAddress | None:
    """Parse an IPv4 or IPv6 literal (allowing `[...]` brackets and `%zone` only on IPv6); None if not an IP."""
    if not isinstance(text, str):
        return None
    cleaned = text.strip()
    if cleaned.startswith("[") and cleaned.endswith("]"):
        if ":" not in cleaned[1:-1]:
            return None
        cleaned = cleaned[1:-1]
    if "%" in cleaned:
        if ":" not in cleaned:
            return None
        cleaned = cleaned.split("%", 1)[0]
    if not cleaned:
        return None
    try:
        return ipaddress.ip_address(cleaned)
    except ValueError:
        return None


def effective_ip(ip: IPAddress) -> IPAddress:
    """Unwrap embedded IPv4 inside IPv4-mapped IPv6 and NAT64 `64:ff9b::/96` (6to4 and Teredo stay unwrapped)."""
    if isinstance(ip, ipaddress.IPv6Address):
        if ip.ipv4_mapped is not None:
            return ip.ipv4_mapped
        if ip in NAT64_WELL_KNOWN:
            return ipaddress.IPv4Address(int(ip) & 0xFFFFFFFF)
    return ip


def is_public_ip(text: str) -> bool:
    """True iff `text` is a publicly routable global IP address (unwrapping IPv4-mapped IPv6 and NAT64)."""
    parsed = parse_ip(text)
    if parsed is None:
        return False
    target = effective_ip(parsed)
    return (
        target.is_global
        and not target.is_private
        and not target.is_loopback
        and not target.is_link_local
        and not target.is_multicast
        and not target.is_reserved
        and not target.is_unspecified
        and not getattr(target, "is_site_local", False)  # fec0::/10, which `is_global` still takes
    )


def is_non_public_ip(text: str) -> bool:
    """True iff `text` is a valid IP literal that is NOT publicly routable; invalid text returns False."""
    return parse_ip(text) is not None and not is_public_ip(text)


def is_loopback(host: str) -> bool:
    """Whether `host` is `localhost`, a name under it or a loopback address: the asking container itself."""
    parsed = parse_ip(host)
    return f".{host}".endswith(".localhost") if parsed is None else effective_ip(parsed).is_loopback


def _parse_host_entry(raw: str) -> tuple[bool, str, bool]:
    """Return `(is_http_archive, canonical_bare_host, is_valid_host)` for a host or `http://<host>` entry."""
    if not isinstance(raw, str):
        return False, "", False
    cleaned = raw.strip().lower()
    is_http = cleaned.startswith("http://")
    body = cleaned[7:].strip() if is_http else cleaned
    if not body or any(ord(ch) <= 0x20 or ord(ch) >= 0x7F or ch in "/?#\\" for ch in body):
        return is_http, body, False
    parsed = parse_ip(body)
    if parsed is not None:
        bare = f"[{parsed}]" if isinstance(parsed, ipaddress.IPv6Address) else str(parsed)
        return is_http, bare, True
    if body.startswith("[") and body.endswith("]"):
        inner = body[1:-1].rstrip(".")
        return is_http, inner, False
    bare = body.rstrip(".")
    # The letters a host name has (RFC 1123, and `_` for the names services take): what stands before an `@` can be a
    # credential, and any other sign is no host a person could be asked about.
    valid = bool(bare) and all(ch in HOST_LETTERS for ch in bare) and not any(
        label.startswith("-") for label in bare.split("."))
    return is_http, bare, valid


def _normalize_entry(raw: str) -> str:
    is_http, bare, valid = _parse_host_entry(raw)
    if not valid:
        return ""
    return f"http://{bare}" if is_http else bare


def connect_public(host: str, port: int, timeout: float = 30.0) -> socket.socket | None:
    """Resolve `host` and connect to the first reachable publicly routable IP address; None if none is public."""
    _, bare, valid = _parse_host_entry(host)
    if not valid:
        return None
    lookup_host = bare[1:-1] if bare.startswith("[") and bare.endswith("]") else bare
    try:
        infos = socket.getaddrinfo(lookup_host, port, type=socket.SOCK_STREAM)
    except (UnicodeError, ValueError):
        return None
    candidates: list[tuple[str, int]] = []
    for found in infos:
        ip_text = found[4][0]
        if is_public_ip(ip_text):
            target = (ip_text, found[4][1])
            if target not in candidates:
                candidates.append(target)
    if not candidates:
        return None
    last_error: OSError | None = None
    for target in candidates:
        try:
            return socket.create_connection(target, timeout=timeout)
        except OSError as error:
            last_error = error
    if last_error is not None:
        raise last_error
    return None


def is_apt_archive_path(path: str) -> bool:
    """True iff `path` is a safe apt archive request path under `/.../dists/...` or `/.../pool/...`."""
    if not isinstance(path, str) or not path.startswith("/"):
        return False
    if any(ord(ch) <= 0x20 or ord(ch) >= 0x7F or ch in "?#\\;" for ch in path):
        return False
    lower_path = path.lower()
    if any(token in lower_path for token in ("%2e", "%2f", "%5c", "%00", "%3b")):
        return False
    segments = path[1:].split("/")
    if any(segment in (".", "..") or ".." in segment for segment in segments):
        return False
    return any(
        segment in ("dists", "pool") and all(segments[:idx])
        for idx, segment in enumerate(segments[:-1])
    )


def _decide_compiled(
    host: str,
    *,
    canonical_entries: frozenset[str],
    approved_entries: frozenset[str],
    approved_bares: frozenset[str],
    blocked_bares: frozenset[str],
) -> str:
    is_http, bare, valid = _parse_host_entry(host)
    if bare and bare in blocked_bares:
        return "deny"
    if not valid:
        return "ask"
    entry = f"http://{bare}" if is_http else bare
    if entry in canonical_entries or entry in approved_entries or bare in approved_bares:
        return "allow"
    return "ask"


def _compile_lists(
    always: Iterable[str],
    block: Iterable[str],
    allow: Iterable[str],
    deny: Iterable[str],
) -> tuple[frozenset[str], frozenset[str], frozenset[str]]:
    blocked_bares = frozenset(
        bare for item in (*block, *deny) for _, bare, _ in (_parse_host_entry(item),) if bare
    )
    approved_entries: set[str] = set()
    approved_bares: set[str] = set()
    for item in (*always, *allow):
        is_http, bare, valid = _parse_host_entry(item)
        if not valid:
            continue
        approved_entries.add(f"http://{bare}" if is_http else bare)
        if not is_http:
            approved_bares.add(bare)
    return frozenset(approved_entries), frozenset(approved_bares), blocked_bares


def decide_host(
    host: str,
    *,
    canonical: Iterable[str] = (),
    always: Iterable[str] = (),
    block: Iterable[str] = (),
    allow: Iterable[str] = (),
    deny: Iterable[str] = (),
) -> str:
    """Pure host decision (`'allow'`, `'deny'`, or `'ask'`) with no built-in whitelist (`canonical` defaults to `()`)."""
    return EgressPolicy(canonical).decide(host, always=always, block=block, allow=allow, deny=deny)


def select_allowed_hosts(
    candidates: Iterable[str] = (),
    *,
    canonical: Iterable[str] = (),
    always: Iterable[str] = (),
    block: Iterable[str] = (),
    allow: Iterable[str] = (),
    deny: Iterable[str] = (),
) -> tuple[str, ...]:
    """Deduplicated tuple of normalized hosts permitted to open on startup under `decide_host`."""
    return EgressPolicy(canonical).select_allowed(candidates, always=always, block=block, allow=allow, deny=deny)


class EgressPolicy:
    """Reusable host-decision policy configured with an explicit canonical whitelist (empty by default)."""

    def __init__(self, canonical: Iterable[str] = ()) -> None:
        normalized = [entry for host in canonical if (entry := _normalize_entry(host))]
        self.canonical: tuple[str, ...] = tuple(dict.fromkeys(normalized))
        self._canonical_set: frozenset[str] = frozenset(self.canonical)

    def decide(
        self,
        host: str,
        *,
        always: Iterable[str] = (),
        block: Iterable[str] = (),
        allow: Iterable[str] = (),
        deny: Iterable[str] = (),
    ) -> str:
        approved_entries, approved_bares, blocked_bares = _compile_lists(always, block, allow, deny)
        return _decide_compiled(
            host,
            canonical_entries=self._canonical_set,
            approved_entries=approved_entries,
            approved_bares=approved_bares,
            blocked_bares=blocked_bares,
        )

    def select_allowed(
        self,
        candidates: Iterable[str] = (),
        *,
        always: Iterable[str] = (),
        block: Iterable[str] = (),
        allow: Iterable[str] = (),
        deny: Iterable[str] = (),
    ) -> tuple[str, ...]:
        always_list = list(always)
        allow_list = list(allow)
        approved_entries, approved_bares, blocked_bares = _compile_lists(always_list, block, allow_list, deny)
        ordered = dict.fromkeys(
            entry
            for raw in (*candidates, *always_list, *allow_list)
            if (entry := _normalize_entry(raw))
        )
        return tuple(
            entry
            for entry in ordered
            if _decide_compiled(
                entry,
                canonical_entries=self._canonical_set,
                approved_entries=approved_entries,
                approved_bares=approved_bares,
                blocked_bares=blocked_bares,
            )
            == "allow"
        )


def answer_filename(host: str) -> str:
    """Deterministic file name inside `ANSWER_DIR` carrying the `'allow'`/`'deny'` decision for `host`."""
    _, bare, _ = _parse_host_entry(host)
    key = bare or host.strip().lower()
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


def write_answer_tar(
    fileobj: BinaryIO,
    host: str,
    decision: str,
    answer_dir: str = ANSWER_DIR,
) -> None:
    """Write a single-file tar stream placing `decision` (`'allow'` or `'deny'`) for `host` under `answer_dir`."""
    if decision not in ("allow", "deny"):
        raise ValueError(f"decision must be 'allow' or 'deny', got {decision!r}")
    _, bare, valid = _parse_host_entry(host)
    if not valid or not bare:
        raise ValueError(f"invalid host for answer tar: {host!r}")
    if not isinstance(answer_dir, str) or "\x00" in answer_dir:
        raise ValueError(f"invalid answer_dir: {answer_dir!r}")
    raw_parts = [part for part in answer_dir.replace("\\", "/").split("/") if part and part != "."]
    if not raw_parts or any(part == ".." for part in raw_parts):
        raise ValueError(f"unsafe answer_dir: {answer_dir!r}")
    folder_name = "/".join(raw_parts)
    with tarfile.open(fileobj=fileobj, mode="w") as bundle:
        folder = tarfile.TarInfo(folder_name)
        folder.type, folder.mode = tarfile.DIRTYPE, 0o755
        bundle.addfile(folder)
        data = decision.encode("ascii")
        entry = tarfile.TarInfo(f"{folder_name}/{answer_filename(bare)}")
        entry.size, entry.mode = len(data), 0o644
        bundle.addfile(entry, io.BytesIO(data))


def parse_events(log: str, mark: str = MARK_REFUSED, *, timed: bool = False) -> list[dict]:
    """Keep every established contact. Policy decisions remain deduplicated."""
    found: list[dict] = []
    seen: set[tuple[str, str]] = set()
    for line in log.splitlines():
        if not line.startswith(mark):
            continue
        try:
            row = json.loads(line[len(mark):])
            host, port = row["host"], row["port"]
        except (ValueError, KeyError, TypeError):
            continue
        if isinstance(host, str) and isinstance(port, str) and host:
            if mark == MARK_ALLOWED or (host.lower(), port) not in seen:
                seen.add((host.lower(), port))
                event = {"host": host.lower(), "port": port}
                if timed and mark == MARK_ALLOWED and type(row.get("ms")) is int:
                    event["ms"] = row["ms"]
                found.append(event)
    return found


def count_full(log: str) -> int:
    """Count connections dropped because the proxy reached its connection/thread ceiling (`MARK_FULL`)."""
    return sum(line == MARK_FULL for line in log.splitlines())


def _parse_authority(target: str) -> tuple[str, str]:
    """Parse an authority (`host`, `host:port` or `[ipv6]:port`) without misparsing bare IPv6 or portless hosts."""
    if target.startswith("["):
        end = target.find("]")
        if end == -1 or ":" not in target[1:end]:
            return target, ""
        rest = target[end + 1:]
        if rest.startswith(":") and rest[1:].isdigit():
            return target[: end + 1], rest[1:]
        return target[: end + 1], ""
    if target.count(":") == 1:
        host, _, port = target.partition(":")
        return host, port
    return target, ""


def server_name(greeting: bytes) -> tuple[str, bytes] | None:
    """The host a TLS client names in the first bytes it sends (`''` where they name none or are no TLS greeting), and
    the alert that refuses it in its own protocol; None while the greeting is incomplete. OpenSSL reads it (`ssl`): it
    is stopped at the name, so nothing is negotiated and the client never takes the gateway for its server."""
    named: list[str] = []

    def stop_at_the_name(_reader: ssl.SSLObject, name: str | None, _context: ssl.SSLContext) -> int:
        named.append(name or "")
        return ssl.ALERT_DESCRIPTION_ACCESS_DENIED

    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.sni_callback = stop_at_the_name
    incoming, outgoing = ssl.MemoryBIO(), ssl.MemoryBIO()
    reader = context.wrap_bio(incoming, outgoing, server_side=True)
    incoming.write(greeting)
    try:
        reader.do_handshake()
    except ssl.SSLWantReadError:
        return None
    except ssl.SSLError:  # stopped at the name, or no greeting: what OpenSSL wrote back is the refusal
        pass
    return (named[0] if named else ""), outgoing.read()


def http_host(head: bytes) -> tuple[list[bytes], str, str] | None:
    """The words of an HTTP request line and the host and port its one `Host` header names, read by
    `http.client.parse_headers`; None where `head` is no request with exactly one."""
    line, _, rest = head.partition(b"\r\n")
    words = line.split()
    if len(words) != 3 or not words[2].startswith(b"HTTP/"):
        return None
    try:
        named = http.client.parse_headers(io.BytesIO(rest)).get_all("Host") or []
    except (http.client.HTTPException, ValueError):
        return None
    if len(named) != 1:
        return None
    return words, *_parse_authority(str(named[0]).strip())


def dns_answer(query: bytes, address: str) -> bytes | None:
    """The answer to one DNS query, with nothing asked of anyone: `address` (the gateway's own) for the IPv4 address of
    a name that can be a public host, the loopback address for `localhost`, no record for any other type, and no such
    name for a name of one label, which is a service of the run or nothing. None for what is no query.

    Read by hand (RFC 1035, section 4): the standard library parses no DNS message (see the module's first lines)."""
    if len(query) < 12:
        return None
    ident, flags, questions = struct.unpack("!3H", query[:6])
    if flags & 0x8000:  # an answer, not a question
        return None
    said = 0x8000 | (flags & 0x7900) | 0x0080  # an answer to this operation; recursion wanted as asked, and available

    def reply(code: int, question: bytes = b"", records: bytes = b"") -> bytes:
        return struct.pack("!6H", ident, said | code, 1 if question else 0, 1 if records else 0, 0, 0) + question + records

    if flags & 0x7800:  # another operation than a query
        return reply(4)
    labels, at = [], 12
    while True:
        if questions != 1 or at >= len(query) or query[at] & 0xC0:  # a question never compresses its own name
            return reply(1)
        size = query[at]
        at += 1
        if not size:
            break
        labels.append(query[at:at + size])
        at += size
    if at + 4 > len(query) or at > 12 + 255:
        return reply(1)
    kind, family = struct.unpack("!2H", query[at:at + 4])
    question = query[12:at + 4]
    name = b".".join(labels).decode("latin-1").lower()
    local = is_loopback(name)
    if len(labels) < 2 and not local:
        return reply(3, question)
    if (kind, family) != (1, 1):  # only `A IN`: the network has no IPv6, and no other record is the gateway's to give
        return reply(0, question)
    record = struct.pack("!3HIH", 0xC00C, 1, 1, DNS_TTL, 4) + socket.inet_aton("127.0.0.1" if local else address)
    return reply(0, question, record)


def relay(client: socket.socket, upstream: socket.socket, initial: bytes = b"") -> None:
    """Relay bytes both ways (`selectors.DefaultSelector`) until the upstream ends or a side fails. A client that only
    ends its sending (a TCP half-close) still gets the rest of the answer."""
    try:
        client.settimeout(300)
        upstream.settimeout(300)
        if initial:
            upstream.sendall(initial)
        with selectors.DefaultSelector() as selector:
            selector.register(client, selectors.EVENT_READ, upstream)
            selector.register(upstream, selectors.EVENT_READ, client)
            while True:
                events = selector.select(timeout=300)
                if not events:
                    return
                for key, _ in events:
                    sock: socket.socket = key.fileobj  # type: ignore[assignment]
                    data = sock.recv(65536)
                    if data:
                        key.data.sendall(data)
                    elif sock is upstream:
                        return
                    else:
                        selector.unregister(client)
                        upstream.shutdown(socket.SHUT_WR)
    except (OSError, ValueError):
        pass
    finally:
        client.close()
        upstream.close()


class EgressProxy:
    """Transparent proxy to allowed hosts: DNS (:53), TLS by server name (:443), an apt archive's files by `Host`
    (:80), and a tunnel for the client that asks for one (`CONNECT`, :3128). No default whitelist. With port 0 (the default) a listener
    takes a free port, for a test; `main` takes the standard ones."""

    def __init__(
        self,
        allowed: Iterable[str] = (),
        *,
        dns_port: int = 0,
        http_port: int = 0,
        tls_port: int = 0,
        tunnel_port: int = 0,
        ask_dir: str = "",
        bind: str = "0.0.0.0",
        out: TextIO | None = None,
        max_connections: int = MAX_CONNECTIONS,
    ) -> None:
        https_hosts: set[str] = set()
        http_archives: set[str] = set()
        for raw in allowed:
            is_http, bare, valid = _parse_host_entry(raw)
            if not valid:
                continue
            if is_http:
                http_archives.add(bare)
            else:
                https_hosts.add(bare)
        self.allowed: frozenset[str] = frozenset(https_hosts)
        self.archives: frozenset[str] = frozenset(http_archives)
        self.dns_port, self.http_port, self.tls_port = int(dns_port), int(http_port), int(tls_port)
        self.tunnel_port = int(tunnel_port)
        self.ask_dir = ask_dir
        self.bind = bind
        self.max_connections = max(1, int(max_connections))
        self._out = out
        self._emit_lock = threading.Lock()
        self._state_lock = threading.Lock()
        self._slots = threading.BoundedSemaphore(self.max_connections)
        self._held = 0  # the connections that wait for a person's answer
        self._said: set[tuple[str, str, str]] = set()  # the events written, each once
        self._closed = 0  # the connections closed for want of room, as written
        self._contacts = 0
        self._listeners: tuple[socket.socket, ...] | None = None
        self._stopping = threading.Event()
        self._thread: threading.Thread | None = None

    def _emit(self, line: str) -> None:
        with self._emit_lock:
            stream = self._out or sys.stdout
            stream.write(line + "\n")
            stream.flush()

    def _emit_event(self, mark: str, host: str, port: str) -> None:
        """One line of the log for an event, once: whoever reads the log reads each event once (`parse_events`), and
        a client that repeats itself, or names one host after another, does not fill it (`EVENTS`)."""
        event = (mark, host[:255], port[:5])
        with self._state_lock:
            if event in self._said or len(self._said) >= EVENTS:
                return
            self._said.add(event)
        self._emit(mark + json.dumps({"host": event[1], "port": event[2]}))

    def _connected(self, host: str, port: int) -> None:
        # Same Linux clock as the run's drivers. The reader discards it after assigning the phase.
        ms = time.time_ns() // 1_000_000
        # A separate budget means even a busy service cannot suppress an approval request.
        with self._state_lock:
            self._contacts += 1
            number = self._contacts
        if number <= EVENTS:
            self._emit(MARK_ALLOWED + json.dumps({"host": host, "port": str(port), "ms": ms}))
        elif number == EVENTS + 1:
            self._emit(MARK_CONTACT_LIMIT)

    def _emit_full(self) -> None:
        with self._state_lock:
            self._closed += 1
            if self._closed > EVENTS:
                return
        self._emit(MARK_FULL)

    def log_output(self) -> str:
        """Thread-safe snapshot when `out` is an `io.StringIO` buffer."""
        with self._emit_lock:
            return self._out.getvalue() if isinstance(self._out, io.StringIO) else ""

    def _listen(self) -> tuple[socket.socket, ...]:
        """The four listeners (DNS, HTTP, TLS, tunnel), bound once; their ports are then the ones they took."""
        with self._state_lock:
            if self._listeners is None:
                opened: list[socket.socket] = []
                try:
                    dns = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                    opened.append(dns)
                    dns.bind((self.bind, self.dns_port))
                    opened.append(socket.create_server((self.bind, self.http_port)))
                    opened.append(socket.create_server((self.bind, self.tls_port)))
                    opened.append(socket.create_server((self.bind, self.tunnel_port)))
                except BaseException:
                    for one in opened:
                        one.close()
                    raise
                for one in opened:
                    one.setblocking(False)
                self.dns_port, self.http_port, self.tls_port, self.tunnel_port = (
                    one.getsockname()[1] for one in opened)
                self._listeners = tuple(opened)
            return self._listeners

    def start(self) -> "EgressProxy":
        """Bind and serve in a background daemon thread."""
        self._stopping.clear()
        self._listen()
        self._thread = threading.Thread(target=self.serve_forever, kwargs={"announce": False}, daemon=True)
        self._thread.start()
        return self

    def stop(self) -> None:
        """Stop a running proxy and close its listeners."""
        self._stopping.set()
        thread, self._thread = self._thread, None
        if thread is not None:
            thread.join(timeout=2.0)
        with self._state_lock:
            listeners, self._listeners = self._listeners, None
        for one in listeners or ():
            one.close()

    def __enter__(self) -> "EgressProxy":
        return self.start()

    def __exit__(self, exc_type, exc, tb) -> None:
        self.stop()

    def answer_for(self, host: str) -> str:
        """Read `'allow'` or `'deny'` from `ask_dir` for `host`; empty string while unanswered."""
        if not self.ask_dir:
            return ""
        try:
            answer_path = os.path.join(self.ask_dir, answer_filename(host))
            with open(answer_path, encoding="ascii") as handle:
                return handle.read().strip()
        except (OSError, ValueError):
            return ""

    def hold(self, client: socket.socket, host: str, port: str, refused: bytes = b"") -> bool | None:
        """Hold a connection to an unapproved host until answered (`True` allow, `False` deny, `None` client left or
        shed when half the gateway already waits). Nothing has been sent on for it: its client waits for the first
        answer of its own protocol."""
        said = self.answer_for(host)
        if said not in ("allow", "deny"):
            self._emit_event(MARK_ASKED, host, port)
        with self._state_lock:
            room = self._held < max(1, self.max_connections // 2)
            self._held += room
        if not room:  # half the gateway waits already: the rest stays for the hosts that are open. Asked, not waited for
            if said not in ("allow", "deny"):
                self._emit_event(MARK_GONE, host, port)
                try:
                    client.sendall(refused)
                except OSError:
                    pass
                client.close()
                return None
            return said == "allow"
        try:
            return self._wait(client, host, port, said)
        finally:
            with self._state_lock:
                self._held -= 1

    def _wait(self, client: socket.socket, host: str, port: str, said: str) -> bool | None:
        with selectors.DefaultSelector() as selector:
            selector.register(client, selectors.EVENT_READ)
            while said not in ("allow", "deny") and not self._stopping.is_set():
                if selector.select(timeout=0.25):
                    try:
                        left = not client.recv(1, socket.MSG_PEEK)
                    except OSError:
                        left = True
                    if left:
                        self._emit_event(MARK_GONE, host, port)
                        client.close()
                        return None
                    time.sleep(0.25)
                said = self.answer_for(host)
        if self._stopping.is_set() and said not in ("allow", "deny"):
            client.close()
            return None
        return said == "allow"

    def admit(self, client: socket.socket, host: str, port: str, refused: bytes = b"") -> bool | None:
        """Whether `host` is open to `client` (`None`: the client left while a person decided). A host nobody allowed
        waits for the answer where one can come (`ask_dir`); the asking container's own name never does, since no
        answer could open it."""
        if host in self.allowed:
            return True
        if not self.ask_dir or is_loopback(host):
            return False
        return self.hold(client, host, port, refused)

    def refuse(self, client: socket.socket, host: str, port: str, answer: bytes = HTTP.refused,
               *, mark: str = MARK_REFUSED) -> None:
        """Log a refused (or unreachable) connection without resolving its host name, tell the client in its protocol,
        and close. The log names a host and a port number or nothing: what a client wrote in their place can be a
        credential."""
        _, canonical, valid = _parse_host_entry(host) if len(host) <= 255 else (False, "", False)
        named = valid and (not port or (port.isascii() and port.isdecimal() and len(port) <= 5))
        self._emit_event(mark, canonical if named else "", port if named else "")
        try:
            client.sendall(answer)
        except OSError:
            pass
        client.close()

    def fetch(self, client: socket.socket, words: list[bytes], host: str, head: bytes) -> None:
        """Forward a single `GET`/`HEAD` request to an allowed apt archive on port 80 and close."""
        raw_headers = head.split(b"\r\n\r\n", 1)[0].split(b"\r\n")[1:]
        lines: list[bytes] = []
        for line in raw_headers:
            if not line:
                continue
            name, sep, value = line.partition(b":")
            if (
                not sep
                or not name
                or not all(byte in HEADER_TOKEN_BYTES for byte in name)
                or any((byte < 0x20 and byte != 0x09) or byte == 0x7F for byte in value)
            ):
                client.sendall(b"HTTP/1.1 400 Bad Request\r\n\r\n")
                client.close()
                return
            if name.lower() not in HOP_BY_HOP_HEADERS | {b"host"}:
                lines.append(name + b": " + value.strip(b" \t"))
        request = b"\r\n".join([
            words[0] + b" " + words[1] + b" HTTP/1.1",
            b"Host: " + host.encode("latin-1"),
            *lines,
            b"Connection: close",
            b"",
            b"",
        ])
        try:
            upstream = connect_public(host, HTTP_PORT)
        except OSError:
            self.refuse(client, host, str(HTTP_PORT), HTTP.failed, mark=MARK_UNREACHED)
            return
        if upstream is None:
            self.refuse(client, host, str(HTTP_PORT))
            return
        try:
            self._connected(host, HTTP_PORT)
            upstream.settimeout(300)
            upstream.sendall(request)
            while True:
                data = upstream.recv(65536)
                if not data:
                    break
                client.sendall(data)
        except OSError:
            pass
        finally:
            upstream.close()
            client.close()

    def _serve(self, client: socket.socket, serve) -> None:
        try:
            client.settimeout(30)
            serve(client)
        except (OSError, ValueError):
            pass
        finally:
            client.close()
            self._slots.release()

    def _open(self, client: socket.socket, host: str, port: int, sent: bytes, answers: Answers) -> None:
        """Relay `client` to `host`, with what it has `sent`, once the host is open to it (`admit`), and tell it the
        rest in its own protocol (`answers`)."""
        _, canonical, valid = _parse_host_entry(host) if len(host) <= 255 else (False, "", False)
        opened = self.admit(client, canonical, str(port), answers.refused) if valid else False
        if opened is None:
            return
        try:
            upstream = connect_public(canonical, port) if opened else None
        except OSError:  # open, and not reached: said to the client and in the log, distinct from a policy refusal
            self.refuse(client, host, str(port), answers.failed, mark=MARK_UNREACHED)
            return
        if upstream is None:  # closed, or a name that leads to no public address
            self.refuse(client, host, str(port), answers.refused)
            return
        try:
            self._connected(canonical, port)
            client.settimeout(None)
            if answers.opened:
                client.sendall(answers.opened)
        except BaseException:
            upstream.close()
            raise
        relay(client, upstream, sent)

    @staticmethod
    def _more(client: socket.socket, deadline: float) -> bytes:
        """The next bytes of a head, within what is left of its time (`HEAD_SECONDS`)."""
        left = deadline - time.monotonic()
        if left <= 0:
            raise TimeoutError("the head took too long")
        client.settimeout(left)
        return client.recv(16384)

    def _serve_tls(self, client: socket.socket) -> None:
        greeting, named, deadline = b"", None, time.monotonic() + HEAD_SECONDS
        while named is None and len(greeting) <= HEAD_CAP:
            chunk = self._more(client, deadline)
            if not chunk:
                return
            greeting += chunk
            named = server_name(greeting)
        host, refusal = named or ("", b"")
        self._open(client, host, TLS_PORT, greeting, Answers(refusal, TLS_UNREACHED))

    def _read_head(self, client: socket.socket) -> bytes:
        """What `client` sent up to the end of its HTTP request head and beyond; empty where it left before that or
        sent more than a head holds, which it is told."""
        head, deadline = b"", time.monotonic() + HEAD_SECONDS
        while b"\r\n\r\n" not in head and len(head) <= HEAD_CAP:
            chunk = self._more(client, deadline)
            if not chunk:
                return b""
            head += chunk
        if b"\r\n\r\n" not in head:
            client.sendall(b"HTTP/1.1 431 Request Header Fields Too Large\r\n\r\n")
            return b""
        return head

    def _serve_tunnel(self, client: socket.socket) -> None:
        head = self._read_head(client)
        if not head:
            return
        words = head.split(b"\r\n", 1)[0].split()
        asked = words[1].decode("latin-1") if len(words) == 3 else ""
        tunnel = bool(asked) and words[0] == b"CONNECT"
        if tunnel:
            host, port = _parse_authority(asked)
        elif asked.startswith("http://"):  # a plain request, which no tunnel carries: said with the host it names
            host, port = _parse_authority(asked[7:].partition("/")[0])
            port = port or str(HTTP_PORT)
        else:
            host, port = "", ""
        if not tunnel or port != str(TLS_PORT):  # no tunnel asked, or one to a port the gateway opens to nobody
            self.refuse(client, host, port)
            return
        self._open(client, host, TLS_PORT, head.split(b"\r\n\r\n", 1)[1], TUNNEL)

    def _serve_http(self, client: socket.socket) -> None:
        head = self._read_head(client)
        if not head:
            return
        asked = http_host(head.split(b"\r\n\r\n", 1)[0] + b"\r\n\r\n")
        if asked is None:
            client.sendall(b"HTTP/1.1 400 Bad Request\r\n\r\n")
            return
        words, host, port = asked
        _, archive, valid = _parse_host_entry(host)
        if (valid and port in ("", str(HTTP_PORT)) and archive in self.archives and words[0] in (b"GET", b"HEAD")
                and is_apt_archive_path(words[1].decode("latin-1"))):
            self.fetch(client, words, archive, head)
            return
        # Nothing else passes in the clear, and nobody is asked: to hold a plain connection to its host the gateway
        # would have to read every request on it (the next one, or an `Upgrade`, names any other), and what it carried
        # would cross the network unencrypted.
        self.refuse(client, host, port or str(HTTP_PORT))

    def _answer_dns(self, dns: socket.socket) -> None:
        try:
            query, asker = dns.recvfrom(4096)
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as route:  # no packet: only the route to the asker
                route.connect(asker)
                answer = dns_answer(query, route.getsockname()[0])
            if answer:
                dns.sendto(answer, asker)
        except OSError:
            pass

    def _accept(self, server: socket.socket, serve, full: bytes = b"") -> None:
        """One connection to `serve` in a thread of its own; where the gateway has no room for it, it is told so in
        its protocol (`full`) where that has words for it, and closed."""
        try:
            connection, _ = server.accept()
        except (BlockingIOError, InterruptedError):
            return
        except OSError:  # one connection that could not be taken: the gateway goes on, for DNS and for the others
            time.sleep(0.05)
            return
        connection.setblocking(True)
        started = self._slots.acquire(blocking=False)
        if started:
            try:
                threading.Thread(target=self._serve, args=(connection, serve), daemon=True).start()
            except RuntimeError:
                self._slots.release()
                started = False
        if not started:
            self._emit_full()
            try:
                connection.settimeout(1)
                connection.sendall(full)
            except OSError:
                pass
            connection.close()

    def serve_forever(self, *, announce: bool = True) -> None:
        """Answer DNS queries and accept connections until stopped."""
        if self._stopping.is_set():
            return
        dns, http, tls, tunnel = self._listen()
        if announce:
            self._emit(f"ready {self.dns_port} {self.http_port} {self.tls_port} {self.tunnel_port}")
        with selectors.DefaultSelector() as selector:
            selector.register(dns, selectors.EVENT_READ)
            selector.register(http, selectors.EVENT_READ, (self._serve_http, FULL))
            selector.register(tls, selectors.EVENT_READ, (self._serve_tls, b""))
            selector.register(tunnel, selectors.EVENT_READ, (self._serve_tunnel, FULL))
            while not self._stopping.is_set():
                for key, _ in selector.select(timeout=0.2):
                    if key.fileobj is dns:
                        self._answer_dns(dns)
                    else:
                        self._accept(key.fileobj, *key.data)  # type: ignore[arg-type]


PROXY_SCRIPT: str = Path(__file__).read_text(encoding="utf-8") if "__file__" in globals() else ""


def script_source() -> str:
    """Return the self-contained Python source of this module for injection into bare containers."""
    if PROXY_SCRIPT:
        return PROXY_SCRIPT
    if "__file__" in globals():
        return Path(__file__).read_text(encoding="utf-8")
    raise RuntimeError("script_source() is unavailable when executed from an in-memory string")


def container_exec_command(allowed: Iterable[str] = ()) -> tuple[str, ...]:
    """Build the zlib-compressed `('python', '-c', ..., *allowed)` command line for a container image, where the
    gateway takes the standard ports."""
    compressed = zlib.compress(script_source().encode("utf-8"), level=9)
    encoded = base64.b64encode(compressed).decode("ascii")
    runner = f"import base64,zlib;exec(zlib.decompress(base64.b64decode('{encoded}')))"
    return ("python", "-c", runner, *allowed)


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint: `egress_proxy.py [--ports DNS,HTTP,TLS,TUNNEL] [allowed_host ...]`, with zero default
    whitelist. Its first line of output is `ready` and the four ports it took."""
    parser = argparse.ArgumentParser(
        description="Unprivileged transparent egress proxy: DNS (:53), TLS (:443), apt archives (:80), CONNECT tunnels (:3128).")
    parser.add_argument("allowed", nargs="*", help="Allowed hosts (bare host for :443, http://<host> for an apt archive at :80)")
    parser.add_argument("--ports", default=f"{DNS_PORT},{HTTP_PORT},{TLS_PORT},{TUNNEL_PORT}",
                        help="DNS, HTTP, TLS and tunnel ports, the standard ones by default; 0 takes a free one")
    args = parser.parse_args(argv)
    try:
        dns_port, http_port, tls_port, tunnel_port = (int(port) for port in args.ports.split(","))
    except ValueError:
        parser.error("--ports takes four numbers: DNS,HTTP,TLS,TUNNEL")
    proxy = EgressProxy(allowed=args.allowed, dns_port=dns_port, http_port=http_port, tls_port=tls_port,
                        tunnel_port=tunnel_port, ask_dir=os.environ.get(ASK_ENV, ""))
    proxy.serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
