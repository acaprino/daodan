#!/usr/bin/env python3
"""Standalone, zero-dependency egress proxy: HTTP CONNECT and `https://` fetches (:443), apt archives (:80).

Autonomous and reusable outside Daodan:
- Standard library only; zero imports from `daodan` and zero regular expressions.
- Zero built-in whitelist: `allowed` and `canonical` default to `()` everywhere; callers supply
  their allowed host list at initialization or CLI startup.
- Self-contained script source (`script_source` / `PROXY_SCRIPT`): can run directly in-process,
  as `python egress_proxy.py [port] [host ...]`, or injected via `python -c` into bare containers.

Evaluated ready-made tools (`T3.A`): Smokescreen v1.0.1 (opens non-443 ports on allowed hosts and
forwards plain HTTP at any path; no connection hold for interactive approval), Squid (no path-scoped
apt exception without custom helpers), mitmproxy (unneeded TLS interception), OpenSnitch (requires
`CAP_NET_ADMIN`/NFQUEUE/eBPF and filters post-DNS IPs).
"""

import argparse
import base64
from collections.abc import Iterable
import errno
import hashlib
import io
import ipaddress
import json
import os
from pathlib import Path
import selectors
import socket
import ssl
import sys
import tarfile
import threading
import time
from typing import BinaryIO, TextIO
from urllib.parse import urlsplit
import zlib

DEFAULT_PORT = 3128
# Measured for parallel package restores (e.g. Gradle opens up to 82 concurrent tunnels; 256 active
# connections stay bounded in memory at ~28 MiB RSS, and 250 fetches at ~32 MiB).
MAX_CONNECTIONS = 256
# Ends a connection whose client acknowledges nothing for so long. Linux's own, as the proxy's container is.
USER_TIMEOUT = getattr(socket, "TCP_USER_TIMEOUT", None)
ANSWER_DIR = "/tmp/daodan-answers"
ASK_ENV = "DAODAN_ASK"

PROXY_VARIABLES = (
    "HTTP_PROXY",
    "HTTPS_PROXY",
    "NO_PROXY",
    "FTP_PROXY",
    "ALL_PROXY",
    "http_proxy",
    "https_proxy",
    "no_proxy",
    "ftp_proxy",
    "all_proxy",
)

MARK_REFUSED = "@@daodan-refused "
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
TRANSIENT_ACCEPT_ERRNOS = frozenset(
    code
    for code in (
        getattr(errno, "EMFILE", None),
        getattr(errno, "ENFILE", None),
        getattr(errno, "ECONNABORTED", None),
        getattr(errno, "EINTR", None),
    )
    if code is not None
)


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
    )


def is_non_public_ip(text: str) -> bool:
    """True iff `text` is a valid IP literal that is NOT publicly routable; invalid text returns False."""
    return parse_ip(text) is not None and not is_public_ip(text)


def is_loopback(host: str) -> bool:
    """True iff `host` is the asking container itself: `localhost`, a name under it or a loopback address."""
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
    valid = bool(bare) and not any(ch in "[]:@" for ch in bare)  # what stands before an `@` can be a credential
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


def proxy_environment(address: str, local: tuple[str, ...] = ()) -> dict[str, str]:
    """Build explicit `HTTP_PROXY`/`HTTPS_PROXY`/`NO_PROXY` environment dict (all empty when `address` is empty)."""
    no_proxy = ",".join(local)
    return {
        name: ("" if not address else no_proxy if name.lower() == "no_proxy" else address)
        for name in PROXY_VARIABLES
    }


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


def parse_events(log: str, mark: str = MARK_REFUSED) -> list[dict[str, str]]:
    """Extract deduplicated `{host, port}` events prefixed by `mark` (`MARK_REFUSED`, `MARK_ASKED`, `MARK_GONE`)."""
    found: list[dict[str, str]] = []
    for line in log.splitlines():
        if not line.startswith(mark):
            continue
        try:
            row = json.loads(line[len(mark):])
            host, port = row["host"], row["port"]
        except (ValueError, KeyError, TypeError):
            continue
        if isinstance(host, str) and isinstance(port, str) and host:
            entry = {"host": host.lower(), "port": port}
            if entry not in found:
                found.append(entry)
    return found


def count_full(log: str) -> int:
    """Count connections dropped because the proxy reached its connection/thread ceiling (`MARK_FULL`)."""
    return sum(line == MARK_FULL for line in log.splitlines())


def _parse_connect_authority(target: str) -> tuple[str, str]:
    """Parse `CONNECT` request-target (`host:port` or `[ipv6]:port`) without misparsing bare IPv6 or portless hosts."""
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


def relay(a: socket.socket, b: socket.socket, initial: bytes = b"") -> None:
    """Bidirectional byte relay between client `a` and upstream `b` using `selectors.DefaultSelector`."""
    try:
        a.settimeout(300)
        b.settimeout(300)
        if initial:
            b.sendall(initial)
        with selectors.DefaultSelector() as selector:
            selector.register(a, selectors.EVENT_READ, b)
            selector.register(b, selectors.EVENT_READ, a)
            while True:
                events = selector.select(timeout=300)
                if not events:
                    return
                for key, _ in events:
                    sock: socket.socket = key.fileobj  # type: ignore[assignment]
                    peer: socket.socket = key.data
                    data = sock.recv(65536)
                    if not data:
                        return
                    peer.sendall(data)
    except (OSError, ValueError):
        pass
    finally:
        a.close()
        b.close()


class EgressProxy:
    """Forward proxy to allowed hosts (:443) and apt archives (:80), with zero default whitelist."""

    def __init__(
        self,
        allowed: Iterable[str] = (),
        *,
        port: int = 0,
        ask_dir: str = "",
        bind: str = "0.0.0.0",
        out: TextIO | None = None,
        max_connections: int = MAX_CONNECTIONS,
        allow_loopback_archives: bool = True,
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
        self.port = int(port)
        self.ask_dir = ask_dir
        self.bind = bind
        self.max_connections = max(1, int(max_connections))
        self.allow_loopback_archives = allow_loopback_archives
        self._out = out
        self._emit_lock = threading.Lock()
        self._state_lock = threading.Lock()
        self._slots = threading.BoundedSemaphore(self.max_connections)
        self._server: socket.socket | None = None
        self._stopping = threading.Event()
        self._thread: threading.Thread | None = None
        self._tls: ssl.SSLContext | None = None

    def _emit(self, line: str) -> None:
        with self._emit_lock:
            stream = self._out or sys.stdout
            stream.write(line + "\n")
            stream.flush()

    def _emit_event(self, mark: str, host: str, port: str) -> None:
        self._emit(mark + json.dumps({"host": host[:255], "port": port[:5]}))

    def log_output(self) -> str:
        """Thread-safe snapshot when `out` is an `io.StringIO` buffer."""
        with self._emit_lock:
            return self._out.getvalue() if isinstance(self._out, io.StringIO) else ""

    def start(self) -> int:
        """Bind and serve in a background daemon thread; returns the listening TCP port."""
        with self._state_lock:
            self._stopping.clear()
            if self._server is None:
                self._server = socket.create_server((self.bind, self.port))
                self.port = self._server.getsockname()[1]
            port = self.port
            self._thread = threading.Thread(target=self.serve_forever, kwargs={"announce": False}, daemon=True)
            self._thread.start()
            return port

    def stop(self) -> None:
        """Stop a running proxy and close its listening socket without race-leaking a new socket."""
        self._stopping.set()
        with self._state_lock:
            server = self._server
            self._server = None
            port = self.port
            thread = self._thread
            self._thread = None
        if server is not None:
            connect_host = "127.0.0.1" if self.bind in ("0.0.0.0", "") else "::1" if self.bind == "::" else self.bind
            try:
                with socket.create_connection((connect_host, port), timeout=0.2):
                    pass
            except OSError:
                pass
            try:
                server.close()
            except OSError:
                pass
        if thread is not None:
            thread.join(timeout=2.0)

    def __enter__(self) -> "EgressProxy":
        self.start()
        return self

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

    def hold(self, client: socket.socket, host: str, fetch: bool = False) -> bool | None:
        """Hold a request to an unapproved host until answered (`True` allow, `False` deny, `None` client left)."""
        said = self.answer_for(host)
        if said not in ("allow", "deny"):
            self._emit_event(MARK_ASKED, host, "443")
        if fetch and USER_TIMEOUT:
            client.setsockopt(socket.IPPROTO_TCP, USER_TIMEOUT, 5000)
        with selectors.DefaultSelector() as selector:
            selector.register(client, selectors.EVENT_READ)
            while said not in ("allow", "deny") and not self._stopping.is_set():
                if selector.select(timeout=0.25):
                    try:
                        left = not client.recv(1, socket.MSG_PEEK)
                        if left and fetch:
                            # BusyBox's `wget` closes its side once it has asked, and skips interim answers: a client
                            # that left resets the connection at the first one, or never acknowledges it where its
                            # container ended, and a later `sendall` fails.
                            client.sendall(b"HTTP/1.1 100 Continue\r\n\r\n")
                            left = False
                    except OSError:
                        left = True
                    if left:
                        self._emit_event(MARK_GONE, host, "443")
                        client.close()
                        return None
                    time.sleep(0.25)
                said = self.answer_for(host)
        if self._stopping.is_set() and said not in ("allow", "deny"):
            client.close()
            return None
        if fetch and USER_TIMEOUT:  # a client can take its time to read the download
            client.setsockopt(socket.IPPROTO_TCP, USER_TIMEOUT, 0)
        return said == "allow"

    def refuse(self, client: socket.socket, words: list[bytes]) -> None:
        """Log a refused request without resolving its hostname, send `403 Forbidden`, and close `client`."""
        target = words[1].decode("latin-1") if len(words) > 1 else ""
        if words[:1] == [b"CONNECT"]:
            host, port = _parse_connect_authority(target.rpartition("@")[2])
        else:
            try:
                parts = urlsplit(target)
                raw_host = parts.hostname or ""
                host = f"[{raw_host}]" if ":" in raw_host else raw_host
                default_port = 443 if parts.scheme.lower() == "https" else 80
                port = str(parts.port or default_port)
            except ValueError:  # it names no host, and the rest of the address can hold a secret
                host, port = "", ""
        self._emit_event(MARK_REFUSED, host, port)
        try:
            client.sendall(b"HTTP/1.1 403 Forbidden\r\n\r\n")
        except OSError:
            pass
        client.close()

    def _connect_archive_upstream(self, host: str) -> socket.socket | None:
        """Open port 80 to an allowed apt archive host, blocking private/link-local literal IPs."""
        parsed = parse_ip(host)
        if parsed is not None:
            unwrapped = effective_ip(parsed)
            if not is_public_ip(host) and not (self.allow_loopback_archives and unwrapped.is_loopback):
                return None
            return socket.create_connection((str(parsed), 80), timeout=30)
        return connect_public(host, 80)

    def fetch(
        self,
        client: socket.socket,
        words: list[bytes],
        host: str,
        path: str,
        head: bytes,
        tls: bool = False,
    ) -> None:
        """Forward a single `GET`/`HEAD` request to an allowed apt archive on port 80 and close; with `tls`, to an
        allowed host on port 443, once its certificate is verified."""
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
            words[0] + b" " + path.encode("latin-1") + b" HTTP/1.1",
            b"Host: " + host.encode("latin-1"),
            *lines,
            b"Connection: close",
            b"",
            b"",
        ])
        try:
            upstream = connect_public(host, 443) if tls else self._connect_archive_upstream(host)
            if upstream is None:
                self.refuse(client, words)
                return
            if tls:
                with self._state_lock:  # the system's authorities, read once: each reading keeps about 0.7 MB
                    self._tls = self._tls or ssl.create_default_context()
                upstream = self._tls.wrap_socket(upstream, server_hostname=host.strip("[]"))
        except OSError as error:  # only this line can tell the client that a certificate was the cause
            reason = " ".join(str(error).split()).encode("ascii", "replace")
            client.sendall(b"HTTP/1.1 502 " + reason + b"\r\n\r\n")
            client.close()
            return
        try:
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

    def _run_client_slot(self, client: socket.socket) -> None:
        try:
            self.serve_client(client)
        finally:
            self._slots.release()

    def serve_client(self, client: socket.socket) -> None:
        try:
            self._serve_client(client)
        except (OSError, ValueError):
            pass
        finally:
            client.close()

    def _serve_client(self, client: socket.socket) -> None:
        head = b""
        client.settimeout(30)
        while b"\r\n\r\n" not in head and len(head) < 8192:
            chunk = client.recv(4096)
            if not chunk:
                return
            head += chunk
        if b"\r\n\r\n" not in head:
            client.sendall(b"HTTP/1.1 431 Request Header Fields Too Large\r\n\r\n")
            return
        client.settimeout(None)
        head_part, trailing = head.split(b"\r\n\r\n", 1)
        words = head_part.split(b"\r\n", 1)[0].split()
        if len(words) == 3 and words[0] in (b"GET", b"HEAD") and words[1][:7].lower() == b"http://":
            place, _, tail = words[1][7:].decode("latin-1").partition("/")
            if place.endswith(":80") and (place.startswith("[") or ":" not in place[:-3]):
                place = place[:-3]
            _, archive_host, valid_archive = _parse_host_entry(place)
            path = "/" + tail
            if valid_archive and archive_host in self.archives and is_apt_archive_path(path):
                self.fetch(client, words, archive_host, path, head)
                return
        raw_host, port, path = "", "", ""
        if len(words) == 3 and words[0] == b"CONNECT":
            raw_host, port = _parse_connect_authority(words[1].decode("latin-1"))
        elif len(words) == 3 and words[0] in (b"GET", b"HEAD") and words[1][:8].lower() == b"https://" and not (
                {line.partition(b":")[0].lower() for line in head_part.split(b"\r\n")} & BODY_HEADERS):
            # BusyBox's `wget` opens no tunnel: it asks its proxy for the https address itself, a post with `GET` too.
            place, _, tail = words[1][8:].decode("latin-1").partition("/")
            raw_host, port = _parse_connect_authority(place)
            port, path = port or "443", "/" + tail
        if len(raw_host) > 255:
            self.refuse(client, words)
            return
        _, canonical_host, valid_host = _parse_host_entry(raw_host) if raw_host else (False, "", False)
        if not valid_host or port != "443":
            self.refuse(client, words)
            return
        if canonical_host not in self.allowed:
            if not self.ask_dir or is_loopback(canonical_host):  # no answer could open the container's own address
                self.refuse(client, words)
                return
            opened = self.hold(client, canonical_host, fetch=bool(path))
            if opened is None:
                return
            if not opened:
                self.refuse(client, words)
                return
        if path:
            self.fetch(client, words, canonical_host, path, head, tls=True)
            return
        try:
            upstream = connect_public(canonical_host, 443)
            if upstream is None:
                self.refuse(client, words)
                return
        except OSError:
            client.sendall(b"HTTP/1.1 502 Bad Gateway\r\n\r\n")
            return
        try:
            upstream.settimeout(None)
            client.sendall(b"HTTP/1.1 200 Connection established\r\n\r\n")
        except BaseException:
            upstream.close()
            raise
        relay(client, upstream, trailing)

    def serve_forever(self, *, announce: bool = True) -> None:
        """Accept client connections until stopped."""
        if self._stopping.is_set():
            return
        with self._state_lock:
            if self._stopping.is_set():
                return
            if self._server is None:
                self._server = socket.create_server((self.bind, self.port))
                self.port = self._server.getsockname()[1]
            server = self._server
            port = self.port
        if server is None:
            return
        if announce:
            self._emit(f"ready {port}")
        while not self._stopping.is_set():
            try:
                connection, _ = server.accept()
            except OSError as error:
                if self._stopping.is_set() or self._server is None:
                    return
                if error.errno in TRANSIENT_ACCEPT_ERRNOS:
                    time.sleep(0.05)
                    continue
                raise
            if self._stopping.is_set():
                connection.close()
                return
            if not self._slots.acquire(blocking=False):
                self._emit(MARK_FULL)
                connection.close()
                continue
            try:
                threading.Thread(target=self._run_client_slot, args=(connection,), daemon=True).start()
            except RuntimeError:
                self._slots.release()
                self._emit(MARK_FULL)
                connection.close()


PROXY_SCRIPT: str = Path(__file__).read_text(encoding="utf-8") if "__file__" in globals() else ""


def script_source() -> str:
    """Return the self-contained Python source of this module for injection into bare containers."""
    if PROXY_SCRIPT:
        return PROXY_SCRIPT
    if "__file__" in globals():
        return Path(__file__).read_text(encoding="utf-8")
    raise RuntimeError("script_source() is unavailable when executed from an in-memory string")


def container_exec_command(port: int = DEFAULT_PORT, allowed: Iterable[str] = ()) -> tuple[str, ...]:
    """Build the zlib-compressed `('python', '-c', ..., str(port), *allowed)` command line for a container image."""
    compressed = zlib.compress(script_source().encode("utf-8"), level=9)
    encoded = base64.b64encode(compressed).decode("ascii")
    runner = f"import base64,zlib;exec(zlib.decompress(base64.b64decode('{encoded}')))"
    return ("python", "-c", runner, str(port), *allowed)


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint: `egress_proxy.py [port] [allowed_host ...]`, with zero default whitelist."""
    parser = argparse.ArgumentParser(description="Unprivileged HTTPS (:443) and apt (:80) egress proxy.")
    parser.add_argument("port", nargs="?", type=int, default=DEFAULT_PORT, help="TCP port to listen on (0 for ephemeral)")
    parser.add_argument("allowed", nargs="*", help="Allowed hosts (bare host for :443, http://<host> for apt :80)")
    args = parser.parse_args(argv)
    proxy = EgressProxy(allowed=args.allowed, port=args.port, ask_dir=os.environ.get(ASK_ENV, ""))
    proxy.serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
