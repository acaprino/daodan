"""Tests for the standalone, zero-dependency `daodan.core.egress_proxy` module.

    modal run tests/modal_pytest.py --args "tests/test_egress_proxy.py -q"
"""
from __future__ import annotations

import ast
import base64
import datetime
import http.server
import io
from pathlib import Path
import socket
import ssl
import struct
import tarfile
import threading
import time
import zlib

import pytest

from daodan.core import container
from daodan.core import egress
from daodan.core import egress_proxy

MODULE_PATH = Path(egress_proxy.__file__).resolve()


def test_module_has_zero_daodan_imports_zero_regexes_and_prepend_safe_source():
    source = MODULE_PATH.read_text(encoding="utf-8")
    tree = ast.parse(source)
    imported_roots: set[str] = set()
    regex_calls = 0
    future_imports = 0
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imported_roots.add(alias.name.split(".", 1)[0])
        elif isinstance(node, ast.ImportFrom):
            if node.module == "__future__":
                future_imports += 1
            if node.level > 0 or (node.module and node.module.split(".", 1)[0] == "daodan"):
                imported_roots.add("daodan")
            elif node.module:
                imported_roots.add(node.module.split(".", 1)[0])
        elif (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and isinstance(node.func.value, ast.Name)
            and node.func.value.id == "re"
        ):
            regex_calls += 1

    assert "daodan" not in imported_roots
    assert "re" not in imported_roots and regex_calls == 0
    assert future_imports == 0
    # Prepending instrumentation (as in `test_codebase_map_container.py`) must remain valid syntax.
    ast.parse("import threading\n" + egress_proxy.script_source())


def greeting(name: str | None) -> bytes:
    """The first bytes a real TLS client sends for `name` (none: a client that names no server), from OpenSSL."""
    context = ssl.create_default_context()
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    outgoing = ssl.MemoryBIO()
    client = context.wrap_bio(ssl.MemoryBIO(), outgoing, server_hostname=name)
    with pytest.raises(ssl.SSLWantReadError):
        client.do_handshake()
    return outgoing.read()


def told(alert: bytes) -> str:
    """What a real TLS client says of `alert`, the bytes it got in answer to its greeting."""
    incoming = ssl.MemoryBIO()
    client = ssl.create_default_context().wrap_bio(incoming, ssl.MemoryBIO(), server_hostname="ok.example")
    with pytest.raises(ssl.SSLWantReadError):
        client.do_handshake()
    incoming.write(alert)
    with pytest.raises(ssl.SSLError) as refused:
        client.do_handshake()
    return str(refused.value)


def question(name: str, kind: int = 1, *, ident: int = 0x1234, flags: int = 0x0100, family: int = 1) -> bytes:
    """One DNS query for `name` (RFC 1035, 4.1): `kind` 1 is A, 28 AAAA."""
    labels = b"".join(bytes([len(label)]) + label.encode("ascii") for label in name.split(".") if label)
    return struct.pack("!6H", ident, flags, 1, 0, 0, 0) + labels + b"\0" + struct.pack("!2H", kind, family)


def answered(answer: bytes) -> tuple[int, list[str]]:
    """The code of a DNS answer and the IPv4 addresses it gives."""
    ident, flags, questions, records = struct.unpack("!4H", answer[:8])
    assert ident == 0x1234 and flags & 0x8000 and questions <= 1
    at = 12
    if questions:
        while answer[at]:
            at += 1 + answer[at]
        at += 5
    found = []
    for _ in range(records):
        pointer, kind, family, ttl, size = struct.unpack("!3HIH", answer[at:at + 12])
        assert (pointer, kind, family, ttl, size) == (0xC00C, 1, 1, egress_proxy.DNS_TTL, 4)
        found.append(socket.inet_ntoa(answer[at + 12:at + 16]))
        at += 16
    assert at == len(answer)
    return flags & 0xF, found


def said(output: io.StringIO, line: str) -> None:
    deadline = time.monotonic() + 5
    while line not in output.getvalue() and time.monotonic() < deadline:
        time.sleep(0.05)
    assert line in output.getvalue()


def ask(port: int, request: bytes) -> bytes:
    with socket.create_connection(("127.0.0.1", port), timeout=5) as client:
        client.sendall(request)
        answer = b""
        while chunk := client.recv(4096):
            answer += chunk
        return answer


class Reached(list):
    """The `(host, port)` the proxy opened a connection for, each led to `address`: no test connects outside."""

    def lead(self, monkeypatch, address) -> "Reached":
        def connect(host, port, timeout=30.0):
            self.append((host, port))
            return socket.create_connection(address, timeout=timeout)

        monkeypatch.setattr(egress_proxy, "connect_public", connect)
        return self


@pytest.fixture
def https_site(tmp_path: Path, monkeypatch):
    """An HTTPS server with a certificate for `ok.example`, where every connection the proxy opens leads: the
    requests that reached it, the hosts the proxy connected for (`reached`) and the one authority a client of the
    test trusts (`trust`)."""
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec

    key, name = ec.generate_private_key(ec.SECP256R1()), x509.Name([])
    now, day = datetime.datetime.now(datetime.timezone.utc), datetime.timedelta(days=1)
    certificate = (
        x509.CertificateBuilder(name, name, key.public_key(), 1, now - day, now + day)
        .add_extension(x509.SubjectAlternativeName([x509.DNSName("ok.example")]), critical=True)
        .sign(key, hashes.SHA256())
    )
    pem, plain = serialization.Encoding.PEM, serialization.NoEncryption()
    (tmp_path / "site.pem").write_bytes(certificate.public_bytes(pem))
    (tmp_path / "site.key").write_bytes(key.private_bytes(pem, serialization.PrivateFormat.PKCS8, plain))
    asked: list[tuple[str, str]] = []

    class Site(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            asked.append((self.command, self.path))
            self.send_response(200)
            self.send_header("Content-Length", "5")
            self.end_headers()
            self.wfile.write(b"hello")

        def log_message(self, *_):
            pass

    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(tmp_path / "site.pem", tmp_path / "site.key")
    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), Site) as server:
        server.socket = context.wrap_socket(server.socket, server_side=True)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        asked_of = type("Site", (), {"asked": asked, "trust": str(tmp_path / "site.pem"),
                                     "reached": Reached().lead(monkeypatch, server.server_address)})
        yield asked_of
        server.shutdown()


def fetch_https(port: int, site, name: str = "ok.example") -> bytes:
    """`GET /x` of `name` by a real TLS client that was told nothing of a proxy: it connects where the name led it
    (`port`, the gateway's) and trusts the site's authority alone."""
    context = ssl.create_default_context(cafile=site.trust)
    with socket.create_connection(("127.0.0.1", port), timeout=5) as plain, \
            context.wrap_socket(plain, server_hostname=name) as client:
        client.sendall(b"GET /x HTTP/1.1\r\nHost: " + name.encode() + b"\r\nConnection: close\r\n\r\n")
        answer = b""
        while chunk := client.recv(4096):
            answer += chunk
        return answer


@pytest.fixture
def http_site(monkeypatch):
    """A plain HTTP server where every connection the proxy opens leads: the requests that reached it, each with its
    headers and body, and the hosts the proxy connected for (`reached`)."""
    asked: list[tuple[str, str, dict[str, str], bytes]] = []

    class Site(http.server.BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def do_GET(self):
            body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
            asked.append((self.command, self.path, dict(self.headers.items()), body))
            self.send_response(200)
            self.send_header("Content-Length", "0" if self.command == "HEAD" else "5")
            self.end_headers()
            self.wfile.write(b"" if self.command == "HEAD" else b"hello")

        do_HEAD = do_POST = do_PUT = do_GET

        def log_message(self, *_):
            pass

    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), Site) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        yield type("Site", (), {"asked": asked, "reached": Reached().lead(monkeypatch, server.server_address)})
        server.shutdown()


def test_container_exec_command_compresses_well_below_windows_argv_limit():
    cmd = egress_proxy.container_exec_command(container.REGISTRIES)
    assert cmd[:2] == ("python", "-c")
    assert cmd[3:] == tuple(container.REGISTRIES)  # no port: the gateway takes the ones programs look for
    # Windows takes 32,767 characters in a whole command line: a third of it stays to the engine's own words and to
    # the hosts a person opens.
    assert sum(len(word) + 1 for word in cmd) < 32_767 * 2 // 3
    encoded = cmd[2].split("'")[1]
    decompressed = zlib.decompress(base64.b64decode(encoded)).decode("utf-8")
    assert decompressed == egress_proxy.script_source()


def test_default_whitelist_is_empty_across_policy_functions_and_server(monkeypatch):
    policy = egress_proxy.EgressPolicy()
    assert policy.canonical == ()
    for host in ("registry.npmjs.org", "pypi.org", "http://deb.debian.org", "example.com"):
        assert egress_proxy.decide_host(host) == "ask"
        assert policy.decide(host) == "ask"
    assert egress_proxy.select_allowed_hosts(("registry.npmjs.org", "pypi.org")) == ()

    reached = Reached().lead(monkeypatch, ("127.0.0.1", 9))
    output = io.StringIO()
    with egress_proxy.EgressProxy(bind="127.0.0.1", out=output) as proxy:
        assert proxy.allowed == frozenset()
        assert proxy.archives == frozenset()
        assert "access denied" in told(ask(proxy.tls_port, greeting("registry.npmjs.org"))).lower()
        assert ask(proxy.http_port, b"GET /debian/dists/trixie/InRelease HTTP/1.1\r\nHost: deb.debian.org\r\n\r\n"
                   ).startswith(b"HTTP/1.1 403")
        assert ask(proxy.tunnel_port, b"CONNECT pypi.org:443 HTTP/1.1\r\n\r\n").startswith(b"HTTP/1.1 403")

    assert egress_proxy.parse_events(proxy.log_output()) == [
        {"host": "registry.npmjs.org", "port": "443"},
        {"host": "deb.debian.org", "port": "80"},
        {"host": "pypi.org", "port": "443"},
    ]
    assert reached == []  # a refused name is never looked up outside


def test_caller_injected_whitelist_normalization_and_daodan_initialization(monkeypatch):
    policy = egress_proxy.EgressPolicy(canonical=(" Registry.NPMJS.org. ", "HTTP://deb.debian.org."))
    assert policy.canonical == ("registry.npmjs.org", "http://deb.debian.org")
    assert policy.decide("registry.npmjs.org") == "allow"
    assert policy.decide("registry.npmjs.org.") == "allow"
    assert policy.decide("http://deb.debian.org") == "allow"
    assert policy.decide("pypi.org") == "ask"

    # Blocking `http://<host>` alone or bare `<host>` blocks both archive and bare forms.
    assert policy.decide("http://deb.debian.org", block=("http://deb.debian.org",)) == "deny"
    assert policy.decide("deb.debian.org", block=("http://deb.debian.org",)) == "deny"
    assert policy.decide("http://deb.debian.org", block=("deb.debian.org",)) == "deny"
    assert policy.decide("deb.debian.org", deny=("deb.debian.org",)) == "deny"

    # `allow=("http://...",)` opens the archive; trailing dots and invalid `[domain]` brackets never bypass `block`.
    assert egress_proxy.decide_host("http://deb.example.com", allow=("http://deb.example.com",)) == "allow"
    assert egress_proxy.decide_host("evil.com.", allow=("evil.com.",), block=("evil.com",)) == "deny"
    assert egress_proxy.decide_host("[evil.com]", block=("evil.com",)) == "deny"
    assert egress_proxy.decide_host("[evil.com]", allow=("evil.com",)) == "ask"
    assert egress_proxy.decide_host("[::1]", block=("::1",)) == "deny"

    assert policy.select_allowed(
        ("registry.npmjs.org", "pypi.org", "http://deb.debian.org"),
        always=("git.example.com.",),
        block=("http://deb.debian.org",),
    ) == ("registry.npmjs.org", "git.example.com")

    # Daodan injects its own `package-managers.json` registries at initialization and honors runtime overrides.
    assert egress.POLICY.canonical == egress.REGISTRIES == container.REGISTRIES
    assert len(egress.REGISTRIES) > 0
    monkeypatch.setattr(egress, "REGISTRIES", ("custom.registry.example",))
    assert egress.decide("custom.registry.example", "/work/p", {"always": [], "block": []}) == "allow"
    assert egress.decide("pypi.org", "/work/p", {"always": [], "block": []}) == "ask"


@pytest.mark.parametrize(
    "address, expected",
    [
        ("93.184.216.34", True),
        ("[2606:2800:220:1::1]", True),
        ("::ffff:93.184.216.34", True),
        ("64:ff9b::5db8:d822", True),
        ("127.0.0.1", False),
        ("::1", False),
        ("10.0.0.1", False),
        ("172.16.0.1", False),
        ("192.168.1.1", False),
        ("169.254.169.254", False),
        ("100.64.0.1", False),
        ("fe80::1%eth0", False),
        ("::ffff:10.0.0.1", False),
        ("64:ff9b::a00:1", False),
        ("64:ff9b::7f00:1", False),
        ("64:ff9b::127.0.0.1", False),
        ("[93.184.216.34]", False),
        ("93.184.216.34%eth0", False),
        ("not-an-ip", False),
        ("", False),
    ],
)
def test_is_public_ip(address: str, expected: bool):
    assert egress_proxy.is_public_ip(address) is expected


@pytest.mark.parametrize(
    "path, expected",
    [
        ("/dists/stable/InRelease", True),
        ("/debian/dists/trixie/InRelease", True),
        ("/ubuntu/pool/main/h/hello/hello_2.10_amd64.deb", True),
        ("/dists/", True),
        ("/debian/evil", False),
        ("/debian/dists", False),
        ("//debian/dists/trixie/InRelease", False),
        ("/debian/dists/../../secret", False),
        ("/debian/dists/..", False),
        ("/debian/dists/./InRelease", False),
        ("/debian/dists/..;/..;/secret", False),
        ("/debian/dists/x;param=1", False),
        ("/debian/dists/x%3bparam=1", False),
        ("/secret\x00/dists/InRelease", False),
        ("/secret%00/dists/InRelease", False),
        ("/debian/dists/%2e%2e/secret", False),
        ("/debian/dists/a%2fb", False),
        ("/debian/dists/a%5cb", False),
        ("/debian/dists/InRelease?foo=1", False),
        ("/debian/dists/InRelease#frag", False),
        ("/debian/dists/InRelease\\x", False),
        ("/debian/dists/In Release", False),
        ("debian/dists/InRelease", False),
    ],
)
def test_is_apt_archive_path(path: str, expected: bool):
    assert egress_proxy.is_apt_archive_path(path) is expected


def test_connect_public_falls_back_from_unreachable_ipv6_and_blocks_private_and_invalid_hosts(monkeypatch):
    attempted: list[tuple[str, int]] = []

    class DummySocket:
        def __init__(self, target):
            self.target = target

    def fake_getaddrinfo(host, port, type=0):
        if host == "dual.example":
            return [
                (socket.AF_INET6, socket.SOCK_STREAM, 0, "", ("2606:2800:220:1::1", port, 0, 0)),
                (socket.AF_INET, socket.SOCK_STREAM, 0, "", ("93.184.216.34", port)),
            ]
        if host == "rebind.example":
            return [
                (socket.AF_INET, socket.SOCK_STREAM, 0, "", ("127.0.0.1", port)),
                (socket.AF_INET6, socket.SOCK_STREAM, 0, "", ("64:ff9b::a00:1", port, 0, 0)),
            ]
        raise UnicodeError("label empty or too long")

    def fake_create_connection(target, timeout=30.0):
        attempted.append(target)
        if target[0] == "2606:2800:220:1::1":
            raise OSError(101, "Network is unreachable")
        return DummySocket(target)  # type: ignore[return-value]

    monkeypatch.setattr(egress_proxy.socket, "getaddrinfo", fake_getaddrinfo)
    monkeypatch.setattr(egress_proxy.socket, "create_connection", fake_create_connection)

    connected = egress_proxy.connect_public("dual.example.", 443)
    assert connected is not None and connected.target == ("93.184.216.34", 443)
    assert attempted == [("2606:2800:220:1::1", 443), ("93.184.216.34", 443)]
    assert egress_proxy.connect_public("rebind.example", 443) is None
    assert egress_proxy.connect_public("a..b", 443) is None
    assert egress_proxy.connect_public("[evil.com]", 443) is None


def test_the_server_name_of_a_greeting_is_read_by_openssl_and_refused_in_tls():
    hello = greeting("Registry.Example")
    name, alert = egress_proxy.server_name(hello)
    assert name == "Registry.Example"  # as the client wrote it: the decision reads it in lower case
    assert "ACCESS_DENIED" in told(alert)  # the client reads a refusal of its own protocol, not a broken connection
    # Nothing is decided on a part of a greeting, wherever the network cuts it.
    assert {egress_proxy.server_name(hello[:cut]) for cut in range(len(hello))} == {None}
    assert egress_proxy.server_name(hello + b"more")[0] == "Registry.Example"
    assert egress_proxy.server_name(greeting(None))[0] == ""  # a client that names no server
    for other in (b"GET / HTTP/1.1\r\nHost: registry.example\r\n\r\n", b"SSH-2.0-OpenSSH_9.9\r\n", b"\x16\x03\x01\x00\x05hello"):
        assert egress_proxy.server_name(other)[0] == ""  # no greeting: no host


@pytest.mark.parametrize("head, expected", [
    (b"GET /a HTTP/1.1\r\nHost: Ok.Example\r\n\r\n", ([b"GET", b"/a", b"HTTP/1.1"], "Ok.Example", "")),
    (b"POST /a HTTP/1.1\r\nAccept: */*\r\nhost:  ok.example:8080 \r\n\r\n", ([b"POST", b"/a", b"HTTP/1.1"], "ok.example", "8080")),
    (b"GET / HTTP/1.1\r\nHost: [2606:2800:220:1::1]:80\r\n\r\n", ([b"GET", b"/", b"HTTP/1.1"], "[2606:2800:220:1::1]", "80")),
    (b"GET / HTTP/1.1\r\n\r\n", None),  # no host
    (b"GET / HTTP/1.1\r\nHost: a.example\r\nHost: b.example\r\n\r\n", None),  # two: which one would the server read?
    (b"GET /\r\nHost: a.example\r\n\r\n", None),
    (b"\x16\x03\x01 TLS on the wrong port\r\n\r\n", None),
])
def test_the_host_of_an_http_request_is_its_one_host_header(head: bytes, expected):
    found = egress_proxy.http_host(head)
    assert found == (expected if expected is None else (expected[0], expected[1], expected[2]))


def test_every_name_that_can_be_a_public_host_resolves_to_the_gateway_with_nothing_asked_outside():
    address = "10.99.0.1"
    for name in ("registry.npmjs.org", "A.B.Example.", "never-allowed.example"):
        assert answered(egress_proxy.dns_answer(question(name), address)) == (0, [address])
    for name in ("localhost", "app.localhost"):  # the asking container itself
        assert answered(egress_proxy.dns_answer(question(name), address)) == (0, ["127.0.0.1"])
    # A name of one label is a service of the run, which its hosts file names, or nothing: no such name.
    assert answered(egress_proxy.dns_answer(question("postgres"), address)) == (3, [])
    # The network has no IPv6 and the gateway no other record: an empty answer, so the client goes on to the address.
    for kind in (28, 15, 16, 33, 65, 255):
        assert answered(egress_proxy.dns_answer(question("registry.npmjs.org", kind), address)) == (0, [])
    assert answered(egress_proxy.dns_answer(question("registry.npmjs.org", family=3), address)) == (0, [])
    assert answered(egress_proxy.dns_answer(question("postgres", 28), address)) == (3, [])
    echoed = egress_proxy.dns_answer(question("a.example", ident=0x1234, flags=0x0100), address)
    assert echoed[12:len(question("a.example"))] == question("a.example")[12:]  # the question, as asked
    assert struct.unpack("!H", echoed[2:4])[0] & 0x0100  # recursion wanted, as asked


@pytest.mark.parametrize("query, code", [
    (question("a.example", flags=0x0800), 4),  # a status request: not implemented
    (question("a.example")[:-3], 1),  # cut before its type
    (struct.pack("!6H", 0x1234, 0x0100, 2, 0, 0, 0) + question("a.example")[12:] * 2, 1),  # two questions
    (struct.pack("!6H", 0x1234, 0x0100, 1, 0, 0, 0) + b"\xc0\x0c" + struct.pack("!2H", 1, 1), 1),  # a pointer to itself
    (struct.pack("!6H", 0x1234, 0x0100, 1, 0, 0, 0) + b"\x3fno end", 1),
    (struct.pack("!6H", 0x1234, 0x0100, 0, 0, 0, 0), 1),
])
def test_a_malformed_dns_query_gets_an_error_and_never_an_address(query: bytes, code: int):
    assert answered(egress_proxy.dns_answer(query, "10.99.0.1")) == (code, [])


def test_what_is_no_dns_query_gets_no_answer():
    assert egress_proxy.dns_answer(b"", "10.99.0.1") is None
    assert egress_proxy.dns_answer(b"\x12\x34\x01\x00", "10.99.0.1") is None
    assert egress_proxy.dns_answer(question("a.example", flags=0x8180), "10.99.0.1") is None  # an answer: no reply to it


def test_the_gateway_answers_dns_with_the_address_the_asker_reaches_it_at():
    with egress_proxy.EgressProxy(bind="127.0.0.1") as proxy, \
            socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
        client.settimeout(5)
        client.sendto(question("registry.npmjs.org"), ("127.0.0.1", proxy.dns_port))
        assert answered(client.recvfrom(4096)[0]) == (0, ["127.0.0.1"])
        client.sendto(b"not a query", ("127.0.0.1", proxy.dns_port))  # it goes on answering after one it cannot read
        client.sendto(question("postgres"), ("127.0.0.1", proxy.dns_port))
        assert answered(client.recvfrom(4096)[0]) == (3, [])


def test_a_tls_client_told_nothing_reaches_an_allowed_host_and_checks_the_servers_own_certificate(https_site):
    """The gateway relays the greeting it read and every byte after it: the client's handshake is with the server."""
    output = io.StringIO()
    with egress_proxy.EgressProxy(allowed=("ok.example",), bind="127.0.0.1", out=output) as proxy:
        answer = fetch_https(proxy.tls_port, https_site)
        assert answer.startswith(b"HTTP/1.0 200") and answer.endswith(b"hello")
        with pytest.raises(ssl.SSLError, match="ACCESS_DENIED"):
            fetch_https(proxy.tls_port, https_site, "no.example")
        with pytest.raises(ssl.SSLError, match="ACCESS_DENIED"):  # an address is no name: nobody approved it
            fetch_https(proxy.tls_port, https_site, "ok.example.evil.example")
        assert "access denied" in told(ask(proxy.tls_port, greeting(None))).lower()
        assert ask(proxy.tls_port, b"GET / HTTP/1.1\r\nHost: ok.example\r\n\r\n")[:1] in (b"", b"\x15")  # no HTTP here
    assert https_site.asked == [("GET", "/x")]
    assert https_site.reached == [("ok.example", 443)]
    assert egress_proxy.parse_events(output.getvalue()) == [
        {"host": "no.example", "port": "443"}, {"host": "ok.example.evil.example", "port": "443"}]


def test_an_allowed_name_that_leads_to_no_public_address_is_refused(monkeypatch):
    monkeypatch.setattr(egress_proxy, "connect_public", lambda host, port, timeout=30.0: None)
    output = io.StringIO()
    with egress_proxy.EgressProxy(allowed=("ok.example",), bind="127.0.0.1", out=output) as proxy:
        assert "access denied" in told(ask(proxy.tls_port, greeting("ok.example"))).lower()
        assert ask(proxy.http_port, b"GET / HTTP/1.1\r\nHost: ok.example\r\n\r\n").startswith(b"HTTP/1.1 403")
    assert egress_proxy.parse_events(output.getvalue()) == [
        {"host": "ok.example", "port": "443"}, {"host": "ok.example", "port": "80"}]


def test_an_http_client_told_nothing_reaches_an_allowed_host_with_any_method_on_one_connection(http_site):
    output = io.StringIO()
    with egress_proxy.EgressProxy(allowed=("ok.example",), bind="127.0.0.1", out=output) as proxy:
        with socket.create_connection(("127.0.0.1", proxy.http_port), timeout=5) as client:
            for request in (b"POST /upload HTTP/1.1\r\nHost: OK.example\r\nContent-Length: 4\r\n\r\nbody",
                            b"GET /next HTTP/1.1\r\nHost: ok.example\r\n\r\n"):  # the same connection, kept alive
                client.sendall(request)
                answer = b""
                while not answer.endswith(b"hello"):
                    answer += client.recv(4096)
                assert answer.startswith(b"HTTP/1.1 200")
        for refused, port in ((b"GET / HTTP/1.1\r\nHost: no.example\r\n\r\n", "80"),
                              (b"GET / HTTP/1.1\r\nHost: ok.example:8080\r\n\r\n", "8080"),  # not the port it reached
                              (b"GET / HTTP/1.1\r\nHost: word@ok.example\r\n\r\n", "80"),
                              (b"GET / HTTP/1.1\r\nHost: user:word@ok.example\r\n\r\n", "80")):
            assert ask(proxy.http_port, refused).startswith(b"HTTP/1.1 403"), refused
        for malformed in (b"GET / HTTP/1.1\r\n\r\n", b"GET / HTTP/1.1\r\nHost: ok.example\r\nHost: no.example\r\n\r\n",
                          b"\x16\x03\x01 a greeting on the wrong port\r\n\r\n"):
            assert ask(proxy.http_port, malformed).startswith(b"HTTP/1.1 400"), malformed
        assert ask(proxy.http_port, b"GET / HTTP/1.1\r\nX: " + b"x" * egress_proxy.HEAD_CAP + b"\r\n").startswith(
            b"HTTP/1.1 431")
    assert [(method, path, body) for method, path, _, body in http_site.asked] == [
        ("POST", "/upload", b"body"), ("GET", "/next", b"")]
    assert http_site.asked[0][2]["Host"] == "OK.example"  # relayed as sent
    assert http_site.reached == [("ok.example", 80)]
    assert egress_proxy.parse_events(output.getvalue()) == [
        {"host": "no.example", "port": "80"}, {"host": "ok.example", "port": "8080"}]
    assert "word" not in output.getvalue()  # what stands before an `@` can be a credential: the log never holds it


def test_an_apt_archive_gives_only_its_files_over_plain_http(http_site):
    """A base image's apt sources name their archive over plain HTTP, and apt checks the signed Release files and
    each package's hash: a host given as `http://<host>` serves a GET or HEAD of a `dists/` or `pool/` path, one
    request a connection, and nothing else."""
    output = io.StringIO()
    with egress_proxy.EgressProxy(allowed=("http://deb.example",), bind="127.0.0.1", out=output) as proxy:
        index = ask(proxy.http_port, b"GET /debian/dists/trixie/InRelease HTTP/1.1\r\nHost: deb.example\r\n"
                                     b"Connection: keep-alive\r\nProxy-Authorization: Basic eA==\r\nUser-Agent: apt\r\n\r\n"
                                     b"GET /debian/evil HTTP/1.1\r\nHost: deb.example\r\n\r\n")
        assert index.startswith(b"HTTP/1.1 200") and index.endswith(b"hello")
        assert ask(proxy.http_port, b"HEAD /debian/pool/main/c/cmake/cmake_3.31.deb HTTP/1.1\r\nHost: deb.example:80\r\n\r\n"
                   ).startswith(b"HTTP/1.1 200")
        for refused in (b"GET /debian/evil", b"POST /debian/dists/x", b"GET /debian/dists/../../secret",
                        b"GET /debian/dists/x?y=1"):
            assert ask(proxy.http_port, refused + b" HTTP/1.1\r\nHost: deb.example\r\n\r\n").startswith(b"HTTP/1.1 403"), refused
        assert "access denied" in told(ask(proxy.tls_port, greeting("deb.example"))).lower()  # an archive, not a host
        for bad in (b"GET /debian/dists/x HTTP/1.1\r\nHost: deb.example\r\nA b: c\r\n\r\n",
                    b"GET /debian/dists/x HTTP/1.1\r\nHost: deb.example\r\nX-Test: a\x00b\r\n\r\n"):
            assert ask(proxy.http_port, bad).startswith(b"HTTP/1.1 400"), bad
    assert [(method, path) for method, path, _, _ in http_site.asked] == [
        ("GET", "/debian/dists/trixie/InRelease"),  # the request after it on the connection goes nowhere
        ("HEAD", "/debian/pool/main/c/cmake/cmake_3.31.deb")]
    sent = http_site.asked[0][2]
    assert (sent["Host"], sent["Connection"], sent["User-Agent"]) == ("deb.example", "close", "apt")
    assert "Proxy-Authorization" not in sent
    assert http_site.reached == [("deb.example", 80)] * 2
    assert egress_proxy.parse_events(output.getvalue()) == [
        {"host": "deb.example", "port": "80"}, {"host": "deb.example", "port": "443"}]


def test_an_archive_at_a_private_address_is_refused(monkeypatch):
    output = io.StringIO()
    with egress_proxy.EgressProxy(allowed=("http://169.254.169.254", "http://10.0.0.1"), bind="127.0.0.1",
                                  out=output) as proxy:
        for host in (b"169.254.169.254", b"10.0.0.1"):
            assert ask(proxy.http_port, b"GET /debian/dists/trixie/InRelease HTTP/1.1\r\nHost: " + host + b"\r\n\r\n"
                       ).startswith(b"HTTP/1.1 403")
    assert egress_proxy.parse_events(output.getvalue()) == [
        {"host": "169.254.169.254", "port": "80"}, {"host": "10.0.0.1", "port": "80"}]


def test_a_client_that_ends_its_sending_still_gets_the_whole_answer(monkeypatch):
    """A client may end its sending once it has asked (a TCP half-close) and read the answer after."""
    def late_answer(listener: socket.socket) -> None:
        connection, _ = listener.accept()
        with connection:
            request = b""
            while chunk := connection.recv(4096):  # to the end of what the client sends
                request += chunk
            connection.sendall(b"HTTP/1.1 200 OK\r\nContent-Length: 5\r\n\r\nhello")

    with socket.create_server(("127.0.0.1", 0)) as listener:
        worker = threading.Thread(target=late_answer, args=(listener,), daemon=True)
        worker.start()
        Reached().lead(monkeypatch, listener.getsockname())
        with egress_proxy.EgressProxy(allowed=("ok.example",), bind="127.0.0.1") as proxy, \
                socket.create_connection(("127.0.0.1", proxy.http_port), timeout=5) as client:
            client.sendall(b"GET / HTTP/1.1\r\nHost: ok.example\r\n\r\n")
            client.shutdown(socket.SHUT_WR)
            answer = b""
            while chunk := client.recv(4096):
                answer += chunk
        assert answer.endswith(b"hello")
        worker.join(timeout=5)


def test_a_host_nobody_decided_is_held_in_its_own_protocol_until_the_answer(https_site, tmp_path: Path):
    """As a PC's firewall: the connection waits, nothing is sent on, and the answer opens or closes it."""
    (tmp_path / egress_proxy.answer_filename("no.example")).write_text("deny", encoding="ascii")
    output = io.StringIO()
    with egress_proxy.EgressProxy(ask_dir=str(tmp_path), bind="127.0.0.1", out=output) as proxy:
        with pytest.raises(ssl.SSLError, match="ACCESS_DENIED"):  # answered before: no question, no wait
            fetch_https(proxy.tls_port, https_site, "no.example")
        answers: list[bytes] = []
        waiting = threading.Thread(target=lambda: answers.append(fetch_https(proxy.tls_port, https_site)))
        waiting.start()
        said(output, egress_proxy.MARK_ASKED + '{"host": "ok.example", "port": "443"}')
        time.sleep(1)
        assert https_site.reached == [] and answers == []  # held: nothing looked up, nothing sent on
        (tmp_path / egress_proxy.answer_filename("ok.example")).write_text("allow", encoding="ascii")
        waiting.join(timeout=10)
        assert answers and answers[0].endswith(b"hello")
        with socket.create_connection(("127.0.0.1", proxy.tls_port), timeout=5) as client:  # a client that gives up
            client.sendall(greeting("gone.example"))
            said(output, egress_proxy.MARK_ASKED + '{"host": "gone.example", "port": "443"}')
        said(output, egress_proxy.MARK_GONE + '{"host": "gone.example", "port": "443"}')
    assert https_site.reached == [("ok.example", 443)]
    assert egress_proxy.parse_events(output.getvalue()) == [{"host": "no.example", "port": "443"}]
    assert egress_proxy.parse_events(output.getvalue(), egress_proxy.MARK_ASKED) == [
        {"host": "ok.example", "port": "443"}, {"host": "gone.example", "port": "443"}]


def test_a_held_http_client_that_ended_its_sending_is_still_waiting(http_site, tmp_path: Path):
    """BusyBox's `wget` closes its side of the connection once it has asked, and still waits for the answer."""
    output = io.StringIO()
    with egress_proxy.EgressProxy(ask_dir=str(tmp_path), bind="127.0.0.1", out=output) as proxy:
        with socket.create_connection(("127.0.0.1", proxy.http_port), timeout=5) as client:
            client.sendall(b"GET /x HTTP/1.1\r\nHost: ok.example\r\nConnection: close\r\n\r\n")
            client.shutdown(socket.SHUT_WR)
            said(output, egress_proxy.MARK_ASKED + '{"host": "ok.example", "port": "80"}')
            time.sleep(1)
            assert http_site.asked == [] and egress_proxy.MARK_GONE not in output.getvalue()
            (tmp_path / egress_proxy.answer_filename("ok.example")).write_text("allow", encoding="ascii")
            answer = b""
            while chunk := client.recv(4096):
                answer += chunk
            waited, _, final = answer.partition(b"HTTP/1.1 200")
            assert final.endswith(b"hello")
            assert waited.replace(b"HTTP/1.1 100 Continue\r\n\r\n", b"") == b""
        with socket.create_connection(("127.0.0.1", proxy.http_port), timeout=5) as client:  # this one has left
            client.sendall(b"GET /x HTTP/1.1\r\nHost: gone.example\r\n\r\n")
        said(output, egress_proxy.MARK_GONE + '{"host": "gone.example", "port": "80"}')
    assert [(method, path) for method, path, _, _ in http_site.asked] == [("GET", "/x")]


@pytest.mark.skipif(not hasattr(socket, "TCP_USER_TIMEOUT"), reason="Linux, where the proxy's container runs")
def test_a_waiting_http_client_whose_container_ended_is_noticed_and_an_answer_keeps_its_own_pace(tmp_path: Path):
    """Nothing resets the connection of a container that ended: only the interim answers left unread can tell. Once the
    answer flows, a client that reads slowly is no client that left."""
    def limit() -> int:
        return waiting.getsockopt(socket.IPPROTO_TCP, socket.TCP_USER_TIMEOUT)

    with socket.create_server(("127.0.0.1", 0)) as server, socket.create_connection(server.getsockname()) as client:
        waiting, _ = server.accept()
        opened: list[bool | None] = []
        proxy = egress_proxy.EgressProxy(ask_dir=str(tmp_path), out=io.StringIO())
        thread = threading.Thread(
            target=lambda: opened.append(proxy.hold(waiting, "ok.example", "80", egress_proxy.HTTP.waiting)))
        thread.start()
        client.shutdown(socket.SHUT_WR)
        assert client.recv(4096).startswith(b"HTTP/1.1 100 Continue") and limit() == 5000
        (tmp_path / egress_proxy.answer_filename("ok.example")).write_text("allow", encoding="ascii")
        thread.join(timeout=5)
        assert opened == [True] and limit() == 0
        waiting.close()


@pytest.mark.parametrize("name", ["localhost", "app.localhost", "127.0.0.1", "[::1]"])
def test_the_containers_own_address_is_refused_without_waiting_for_an_answer(tmp_path: Path, name: str):
    """No answer opens it: a check of the container's own server that reached the gateway would wait for nothing."""
    output = io.StringIO()
    with egress_proxy.EgressProxy(ask_dir=str(tmp_path), bind="127.0.0.1", out=output) as proxy:
        assert ask(proxy.http_port, b"GET /health HTTP/1.1\r\nHost: " + name.encode() + b"\r\n\r\n").startswith(b"HTTP/1.1 403")
        assert ask(proxy.tunnel_port, b"CONNECT " + name.encode() + b":443 HTTP/1.1\r\n\r\n").startswith(b"HTTP/1.1 403")
        if "." in name and ":" not in name and not name[0].isdigit():
            assert "access denied" in told(ask(proxy.tls_port, greeting(name))).lower()
    assert egress_proxy.parse_events(output.getvalue(), egress_proxy.MARK_ASKED) == []
    assert len(egress_proxy.parse_events(output.getvalue())) == 2  # one at each port, once each


def test_a_client_that_is_told_the_gateway_opens_a_tunnel_to_the_same_hosts(monkeypatch):
    """Daodan's own route of the passive scan has no network: it asks the gateway for a tunnel (`CONNECT`)."""
    def echo_server(server_sock: socket.socket) -> None:
        conn, _ = server_sock.accept()
        with conn:
            data = conn.recv(1024)
            conn.sendall(b"echo:" + data)

    output = io.StringIO()
    with socket.create_server(("127.0.0.1", 0)) as upstream_listener:
        worker = threading.Thread(target=echo_server, args=(upstream_listener,), daemon=True)
        worker.start()
        reached = Reached().lead(monkeypatch, upstream_listener.getsockname())
        with egress_proxy.EgressProxy(allowed=("ok.example",), bind="127.0.0.1", out=output) as proxy:
            with socket.create_connection(("127.0.0.1", proxy.tunnel_port), timeout=5) as client:
                client.sendall(b"CONNECT ok.example:443 HTTP/1.1\r\n\r\nhello-tunnel")
                banner = b""
                while b"\r\n\r\n" not in banner:
                    banner += client.recv(1024)
                head, rest = banner.split(b"\r\n\r\n", 1)
                assert head.startswith(b"HTTP/1.1 200")
                payload = rest + client.recv(1024)
                assert payload == b"echo:hello-tunnel"
            # Nothing but a tunnel to 443, and never an address with a credential: the question a person reads names
            # the host alone.
            for refused in (b"CONNECT ok.example:80", b"CONNECT ok.example:8443", b"CONNECT no.example:443",
                            b"CONNECT 2001:db8::443", b"CONNECT ok.example", b"CONNECT word@ok.example:443",
                            b"GET http://ok.example/x", b"GET http://ok.example:443/x", b"GET http://word@no.example/x",
                            b"GET http://no.example:8080/x", b"GET https://ok.example/x", b"BREW"):
                assert ask(proxy.tunnel_port, refused + b" HTTP/1.1\r\n\r\n").startswith(b"HTTP/1.1 403"), refused
        worker.join(timeout=5)
    assert reached == [("ok.example", 443)]
    assert "word" not in output.getvalue()
    assert egress_proxy.parse_events(output.getvalue()) == [
        {"host": "ok.example", "port": "80"}, {"host": "ok.example", "port": "8443"},
        {"host": "no.example", "port": "443"}, {"host": "[2001:db8::443]", "port": ""}, {"host": "ok.example", "port": ""},
        {"host": "ok.example", "port": "443"},  # a plain request for that port: no tunnel, so nothing opens
        {"host": "no.example", "port": "8080"}]


def test_hold_gone_max_connections_and_the_answer_file(tmp_path: Path):
    ask_root = tmp_path / "container_fs"
    ask_dir = ask_root / egress_proxy.ANSWER_DIR.lstrip("/")
    ask_dir.mkdir(parents=True)
    output = io.StringIO()

    with pytest.raises(ValueError, match="decision"):
        egress_proxy.write_answer_tar(io.BytesIO(), "example.com", "once")
    with pytest.raises(ValueError, match="answer_dir"):
        egress_proxy.write_answer_tar(io.BytesIO(), "example.com", "allow", "../escape")

    with egress_proxy.EgressProxy(
        allowed=(),
        ask_dir=str(ask_dir),
        bind="127.0.0.1",
        out=output,
        max_connections=1,
    ) as proxy:
        # Hold one slot, verify a second concurrent connection hits `max_connections=1` (`MARK_FULL`), at another
        # port too, then close the held client early to verify `MARK_GONE` and slot release.
        held = socket.create_connection(("127.0.0.1", proxy.tls_port), timeout=5)
        try:
            held.sendall(greeting("held-slot.example"))
            said(output, "held-slot.example")
            with socket.create_connection(("127.0.0.1", proxy.http_port), timeout=5) as overflow:
                assert overflow.recv(1) == b""
        finally:
            held.close()
        said(output, egress_proxy.MARK_GONE)

        assert proxy._slots.acquire(timeout=5)  # the held client's slot is free, just after its event
        proxy._slots.release()

        # Slot is released: now test `write_answer_tar` deny round-trip.
        with socket.create_connection(("127.0.0.1", proxy.tls_port), timeout=5) as client:
            client.sendall(greeting("private.example"))
            said(output, "private.example")
            buf = io.BytesIO()
            egress_proxy.write_answer_tar(buf, "Private.Example.", "deny", egress_proxy.ANSWER_DIR)
            buf.seek(0)
            with tarfile.open(fileobj=buf, mode="r") as archive:
                archive.extractall(ask_root, filter="data")
            assert "access denied" in told(client.recv(1024)).lower()

    log = proxy.log_output()
    assert egress_proxy.count_full(log) == 1
    assert egress_proxy.parse_events(log, egress_proxy.MARK_GONE) == [{"host": "held-slot.example", "port": "443"}]
    assert {"host": "private.example", "port": "443"} in egress_proxy.parse_events(log, egress_proxy.MARK_REFUSED)


def test_the_command_line_takes_hosts_and_ports_and_knows_no_proxy_variable(capsys):
    assert not hasattr(egress_proxy, "proxy_environment") and not hasattr(egress_proxy, "PROXY_VARIABLES")
    with pytest.raises(SystemExit) as exc_info:
        egress_proxy.main(["--help"])
    assert exc_info.value.code == 0
    with pytest.raises(SystemExit) as exc_info:
        egress_proxy.main(["--ports", "53,80", "ok.example"])
    assert exc_info.value.code == 2
