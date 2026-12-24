"""Tests for the standalone, zero-dependency `daodan.core.egress_proxy` module.

    modal run tests/modal_pytest.py --args "tests/test_egress_proxy.py -q"
"""
from __future__ import annotations

import ast
import base64
from concurrent.futures import ThreadPoolExecutor
import datetime
import http.server
import io
from pathlib import Path
import socket
import ssl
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


def test_container_exec_command_compresses_well_below_windows_argv_limit():
    cmd = egress_proxy.container_exec_command(3128, container.REGISTRIES)
    assert cmd[:2] == ("python", "-c")
    assert cmd[3] == "3128"
    assert sum(len(word) + 1 for word in cmd) < 32_767 // 2  # the characters Windows takes in a whole command line
    encoded = cmd[2].split("'")[1]
    decompressed = zlib.decompress(base64.b64decode(encoded)).decode("utf-8")
    assert decompressed == egress_proxy.script_source()


def test_default_whitelist_is_empty_across_policy_functions_and_server():
    policy = egress_proxy.EgressPolicy()
    assert policy.canonical == ()
    for host in ("registry.npmjs.org", "pypi.org", "http://deb.debian.org", "example.com"):
        assert egress_proxy.decide_host(host) == "ask"
        assert policy.decide(host) == "ask"
    assert egress_proxy.select_allowed_hosts(("registry.npmjs.org", "pypi.org")) == ()

    output = io.StringIO()
    with egress_proxy.EgressProxy(bind="127.0.0.1", out=output) as proxy:
        assert proxy.allowed == frozenset()
        assert proxy.archives == frozenset()
        with socket.create_connection(("127.0.0.1", proxy.port), timeout=5) as client:
            client.sendall(b"CONNECT registry.npmjs.org:443 HTTP/1.1\r\n\r\n")
            assert client.recv(1024).startswith(b"HTTP/1.1 403")
        with socket.create_connection(("127.0.0.1", proxy.port), timeout=5) as client:
            client.sendall(b"GET http://deb.debian.org/debian/dists/trixie/InRelease HTTP/1.1\r\n\r\n")
            assert client.recv(1024).startswith(b"HTTP/1.1 403")

    assert egress_proxy.parse_events(proxy.log_output()) == [
        {"host": "registry.npmjs.org", "port": "443"},
        {"host": "deb.debian.org", "port": "80"},
    ]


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


def test_end_to_end_connect_tunnel_and_relay_with_trailing_bytes(monkeypatch):
    def echo_server(server_sock: socket.socket) -> None:
        conn, _ = server_sock.accept()
        with conn:
            data = conn.recv(1024)
            conn.sendall(b"echo:" + data)

    with socket.create_server(("127.0.0.1", 0)) as upstream_listener:
        upstream_port = upstream_listener.getsockname()[1]
        worker = threading.Thread(target=echo_server, args=(upstream_listener,), daemon=True)
        worker.start()

        monkeypatch.setattr(
            egress_proxy,
            "connect_public",
            lambda host, port, timeout=30.0: socket.create_connection(("127.0.0.1", upstream_port), timeout=timeout),
        )
        with egress_proxy.EgressProxy(allowed=("ok.example",), bind="127.0.0.1") as proxy:
            with socket.create_connection(("127.0.0.1", proxy.port), timeout=5) as client:
                client.sendall(b"CONNECT ok.example:443 HTTP/1.1\r\n\r\nhello-tunnel")
                banner = b""
                while b"\r\n\r\n" not in banner:
                    banner += client.recv(1024)
                head, rest = banner.split(b"\r\n\r\n", 1)
                assert head.startswith(b"HTTP/1.1 200")
                payload = rest + client.recv(1024)
                assert payload == b"echo:hello-tunnel"
        worker.join(timeout=5)


def test_fetch_archive_blocks_obs_fold_ctls_and_private_literal_ips():
    output = io.StringIO()
    with egress_proxy.EgressProxy(
        allowed=("http://127.0.0.1", "http://169.254.169.254", "http://10.0.0.1"),
        bind="127.0.0.1",
        out=output,
    ) as proxy:
        for bad_header in (
            b"GET HTTP://127.0.0.1:80/debian/dists/trixie/InRelease HTTP/1.1\r\n : .evil.example\r\n\r\n",
            b"GET http://127.0.0.1/debian/dists/trixie/InRelease HTTP/1.1\r\nHost : evil\r\n\r\n",
            b"GET http://127.0.0.1/debian/dists/trixie/InRelease HTTP/1.1\r\nX-Test: a\x00b\r\n\r\n",
        ):
            with socket.create_connection(("127.0.0.1", proxy.port), timeout=5) as client:
                client.sendall(bad_header)
                assert client.recv(1024).startswith(b"HTTP/1.1 400")

        for private_archive in (
            b"GET http://169.254.169.254/debian/dists/trixie/InRelease HTTP/1.1\r\n\r\n",
            b"GET http://10.0.0.1/debian/dists/trixie/InRelease HTTP/1.1\r\n\r\n",
        ):
            with socket.create_connection(("127.0.0.1", proxy.port), timeout=5) as client:
                client.sendall(private_archive)
                assert client.recv(1024).startswith(b"HTTP/1.1 403")

    assert egress_proxy.parse_events(proxy.log_output()) == [
        {"host": "169.254.169.254", "port": "80"},
        {"host": "10.0.0.1", "port": "80"},
    ]


@pytest.fixture
def https_site(tmp_path: Path, monkeypatch):
    """The requests that reached an HTTPS server with a certificate for `ok.example`. The proxy trusts its authority
    (OpenSSL's `SSL_CERT_FILE`), and every connection the proxy opens leads there."""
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
    monkeypatch.setenv("SSL_CERT_FILE", str(tmp_path / "site.pem"))
    asked: list[tuple[str, str, list[tuple[str, str]]]] = []

    class Site(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            asked.append((self.command, self.path, self.headers.items()))
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"hello" if self.command == "GET" else b"")

        do_HEAD = do_POST = do_GET

        def log_message(self, *_):
            pass

    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(tmp_path / "site.pem", tmp_path / "site.key")
    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), Site) as server:
        server.socket = context.wrap_socket(server.socket, server_side=True)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        monkeypatch.setattr(
            egress_proxy,
            "connect_public",
            lambda host, port, timeout=30.0: socket.create_connection(server.server_address, timeout=timeout),
        )
        yield asked
        server.shutdown()


def ask(proxy: egress_proxy.EgressProxy, request: bytes) -> bytes:
    with socket.create_connection(("127.0.0.1", proxy.port), timeout=5) as client:
        client.sendall(request)
        answer = b""
        while chunk := client.recv(4096):
            answer += chunk
        return answer


def test_an_https_address_asked_of_the_proxy_itself_is_fetched_over_verified_tls(https_site):
    """BusyBox's `wget` opens no tunnel: it writes `GET https://…` to its proxy."""
    with egress_proxy.EgressProxy(allowed=("ok.example",), bind="127.0.0.1") as proxy:
        answer = ask(
            proxy,
            b"GET https://ok.example/a/b?c=%20d HTTP/1.1\r\nHost: evil.example\r\nUser-Agent: Wget\r\n"
            b"Proxy-Authorization: Basic eA==\r\nConnection: keep-alive\r\n\r\n"
            b"GET https://ok.example/second HTTP/1.1\r\n\r\n",
        )
        assert answer.startswith(b"HTTP/1.0 200") and answer.endswith(b"\r\n\r\nhello")
        assert ask(proxy, b"HEAD HTTPS://OK.example:443 HTTP/1.1\r\n\r\n").startswith(b"HTTP/1.0 200")
    assert https_site == [
        ("GET", "/a/b?c=%20d", [("Host", "ok.example"), ("User-Agent", "Wget"), ("Connection", "close")]),
        ("HEAD", "/", [("Host", "ok.example"), ("Connection", "close")]),
    ]


def test_an_https_fetch_waits_for_the_same_answer_as_a_tunnel(https_site, tmp_path: Path):
    """BusyBox's `wget` closes its side of the connection once it has asked, and still waits for the answer."""
    (tmp_path / egress_proxy.answer_filename("no.example")).write_text("deny", encoding="ascii")
    output = io.StringIO()

    def said(line: str) -> None:
        deadline = time.monotonic() + 5
        while line not in output.getvalue() and time.monotonic() < deadline:
            time.sleep(0.05)
        assert line in output.getvalue()

    with egress_proxy.EgressProxy(ask_dir=str(tmp_path), bind="127.0.0.1", out=output) as proxy:
        assert ask(proxy, b"GET https://no.example/x HTTP/1.1\r\n\r\n").startswith(b"HTTP/1.1 403")
        with socket.create_connection(("127.0.0.1", proxy.port), timeout=5) as client:
            client.sendall(b"GET https://ok.example/x HTTP/1.1\r\n\r\n")
            client.shutdown(socket.SHUT_WR)
            said(egress_proxy.MARK_ASKED + '{"host": "ok.example"')
            time.sleep(1)
            assert https_site == []
            (tmp_path / egress_proxy.answer_filename("ok.example")).write_text("allow", encoding="ascii")
            answer = b""
            while chunk := client.recv(4096):
                answer += chunk
            waited, _, final = answer.partition(b"HTTP/1.0 200")
            assert final.endswith(b"\r\n\r\nhello")
            assert waited.replace(b"HTTP/1.1 100 Continue\r\n\r\n", b"") == b""
        with socket.create_connection(("127.0.0.1", proxy.port), timeout=5) as client:
            client.sendall(b"GET https://gone.example/x HTTP/1.1\r\n\r\n")
        said(egress_proxy.MARK_GONE + '{"host": "gone.example"')
        with socket.create_connection(("127.0.0.1", proxy.port), timeout=5) as client:  # a tunnel's client has left
            client.sendall(b"CONNECT closed.example:443 HTTP/1.1\r\n\r\n")
            client.shutdown(socket.SHUT_WR)
            assert client.recv(1) == b""
        said(egress_proxy.MARK_GONE + '{"host": "closed.example"')
    assert egress_proxy.parse_events(output.getvalue(), egress_proxy.MARK_GONE) == [
        {"host": "gone.example", "port": "443"}, {"host": "closed.example", "port": "443"}
    ]
    assert egress_proxy.parse_events(output.getvalue()) == [{"host": "no.example", "port": "443"}]


@pytest.mark.parametrize("request_line", [
    b"GET https://localhost/health", b"GET https://app.localhost/health", b"HEAD https://127.0.0.1/health",
    b"GET https://[::1]/health", b"CONNECT localhost:443",
])
def test_the_containers_own_address_is_refused_without_waiting_for_an_answer(tmp_path: Path, request_line: bytes):
    """No answer opens it, and BusyBox's `wget` reads no `NO_PROXY`: a check of the container's own server would wait."""
    output = io.StringIO()
    with egress_proxy.EgressProxy(ask_dir=str(tmp_path), bind="127.0.0.1", out=output) as proxy:
        assert ask(proxy, request_line + b" HTTP/1.1\r\n\r\n").startswith(b"HTTP/1.1 403")
    assert egress_proxy.parse_events(output.getvalue(), egress_proxy.MARK_ASKED) == []
    assert len(egress_proxy.parse_events(output.getvalue())) == 1


@pytest.mark.skipif(not hasattr(socket, "TCP_USER_TIMEOUT"), reason="Linux, where the proxy's container runs")
def test_a_waiting_fetch_notices_a_container_that_ended_and_a_download_keeps_its_own_pace(tmp_path: Path):
    """Nothing resets the connection of a container that ended: only the interim answers left unread can tell. Once the
    download runs, a client that reads slowly is no client that left."""
    def limit() -> int:
        return waiting.getsockopt(socket.IPPROTO_TCP, socket.TCP_USER_TIMEOUT)

    with socket.create_server(("127.0.0.1", 0)) as server, socket.create_connection(server.getsockname()) as client:
        waiting, _ = server.accept()
        said: list[bool | None] = []
        proxy = egress_proxy.EgressProxy(ask_dir=str(tmp_path), out=io.StringIO())
        thread = threading.Thread(target=lambda: said.append(proxy.hold(waiting, "ok.example", fetch=True)))
        thread.start()
        client.shutdown(socket.SHUT_WR)
        assert client.recv(4096).startswith(b"HTTP/1.1 100 Continue") and limit() == 5000
        (tmp_path / egress_proxy.answer_filename("ok.example")).write_text("allow", encoding="ascii")
        thread.join(timeout=5)
        assert said == [True] and limit() == 0
        waiting.close()


def test_the_first_fetches_that_arrive_together_read_the_authorities_once(https_site, monkeypatch):
    read, create = [], ssl.create_default_context

    def slow() -> ssl.SSLContext:
        read.append(threading.get_ident())
        time.sleep(0.2)
        return create()

    monkeypatch.setattr(egress_proxy.ssl, "create_default_context", slow)
    with egress_proxy.EgressProxy(allowed=("ok.example",), bind="127.0.0.1") as proxy, ThreadPoolExecutor(8) as pool:
        answers = list(pool.map(lambda _: ask(proxy, b"GET https://ok.example/x HTTP/1.1\r\n\r\n"), range(8)))
    assert all(answer.endswith(b"\r\n\r\nhello") for answer in answers) and len(read) == 1


def test_an_https_fetch_opens_nothing_more_than_a_tunnel(https_site, monkeypatch):
    output = io.StringIO()
    with egress_proxy.EgressProxy(allowed=("ok.example", "other.example"), bind="127.0.0.1", out=output) as proxy:
        for refused in (
            b"GET https://no.example/x",
            b"GET https://ok.example:8443/x",
            b"GET https://user:word@ok.example/x",
            b"GET https:///x",
            b"POST https://ok.example/x",
            b"GET http://ok.example/x",
            b"GET https://ok.example:99999/x?token=word",
        ):
            assert ask(proxy, refused + b" HTTP/1.1\r\n\r\n").startswith(b"HTTP/1.1 403"), refused
        for body in (b"content-length: 0", b"Transfer-Encoding: chunked"):  # BusyBox's `wget` posts with a `GET` too
            answer = ask(proxy, b"GET https://ok.example/x HTTP/1.1\r\nAccept: */*\r\n" + body + b"\r\n\r\n")
            assert answer.startswith(b"HTTP/1.1 403"), body
        assert ask(proxy, b"GET https://ok.example/x HTTP/1.1\r\nA b: c\r\n\r\n").startswith(b"HTTP/1.1 400")
        # The certificate names another host: the server gets no request, and the line `wget` prints says why.
        answer = ask(proxy, b"GET https://other.example/x HTTP/1.1\r\n\r\n")
        assert answer.startswith(b"HTTP/1.1 502 ") and b"certificate verify failed" in answer, answer
        assert answer.endswith(b"\r\n\r\n") and answer.count(b"\n") == 2
    assert "word" not in proxy.log_output()
    assert egress_proxy.parse_events(proxy.log_output()) == [
        {"host": "no.example", "port": "443"},
        {"host": "ok.example", "port": "8443"},
        {"host": "ok.example", "port": "443"},
        {"host": "ok.example", "port": "80"},
    ]

    monkeypatch.delenv("SSL_CERT_FILE")  # an authority the proxy does not know
    with egress_proxy.EgressProxy(allowed=("ok.example",), bind="127.0.0.1", out=(output := io.StringIO())) as proxy:
        assert ask(proxy, b"GET https://ok.example/x HTTP/1.1\r\n\r\n").startswith(b"HTTP/1.1 502")
        monkeypatch.setattr(egress_proxy, "connect_public", lambda host, port: None)  # no public address
        assert ask(proxy, b"GET https://ok.example/x HTTP/1.1\r\n\r\n").startswith(b"HTTP/1.1 403")
    assert egress_proxy.parse_events(output.getvalue()) == [{"host": "ok.example", "port": "443"}]
    assert https_site == []


def test_hold_gone_max_connections_and_malformed_connect_targets(tmp_path: Path):
    ask_root = tmp_path / "container_fs"
    ask_dir = ask_root / egress_proxy.ANSWER_DIR.lstrip("/")
    ask_dir.mkdir(parents=True)
    output = io.StringIO()

    with pytest.raises(ValueError, match="decision"):
        egress_proxy.write_answer_tar(io.BytesIO(), "example.com", "once")
    with pytest.raises(ValueError, match="answer_dir"):
        egress_proxy.write_answer_tar(io.BytesIO(), "example.com", "allow", "../escape")

    # Malformed unbracketed IPv6 and portless CONNECT must be refused immediately without holding, and so must an address
    # with a credential before its host: the question a person reads names the host alone.
    with egress_proxy.EgressProxy(ask_dir=str(ask_dir), bind="127.0.0.1", out=output) as proxy:
        for malformed in (b"CONNECT 2001:db8::443", b"CONNECT pypi.org", b"CONNECT word@ok.example:443",
                          b"GET https://word@ok.example/x"):
            assert ask(proxy, malformed + b" HTTP/1.1\r\n\r\n").startswith(b"HTTP/1.1 403"), malformed
    assert "word" not in output.getvalue()

    with egress_proxy.EgressProxy(
        allowed=(),
        ask_dir=str(ask_dir),
        bind="127.0.0.1",
        out=output,
        max_connections=1,
    ) as proxy:
        # Hold one slot, verify a second concurrent connection hits `max_connections=1` (`MARK_FULL`),
        # then close the held client early to verify `MARK_GONE` and slot release.
        held = socket.create_connection(("127.0.0.1", proxy.port), timeout=5)
        try:
            held.sendall(b"CONNECT held-slot.example:443 HTTP/1.1\r\n\r\n")
            deadline = time.monotonic() + 5
            while "held-slot.example" not in proxy.log_output() and time.monotonic() < deadline:
                time.sleep(0.05)

            with socket.create_connection(("127.0.0.1", proxy.port), timeout=5) as overflow:
                assert overflow.recv(1) == b""
        finally:
            held.close()

        deadline = time.monotonic() + 5
        while egress_proxy.MARK_GONE not in proxy.log_output() and time.monotonic() < deadline:
            time.sleep(0.05)

        assert proxy._slots.acquire(timeout=5)  # the held client's slot is free, just after its event
        proxy._slots.release()

        # Slot is released: now test `write_answer_tar` deny round-trip.
        with socket.create_connection(("127.0.0.1", proxy.port), timeout=5) as client:
            client.sendall(b"CONNECT private.example:443 HTTP/1.1\r\n\r\n")
            deadline = time.monotonic() + 5
            while "private.example" not in proxy.log_output() and time.monotonic() < deadline:
                time.sleep(0.05)

            buf = io.BytesIO()
            egress_proxy.write_answer_tar(buf, "Private.Example.", "deny", egress_proxy.ANSWER_DIR)
            buf.seek(0)
            with tarfile.open(fileobj=buf, mode="r") as archive:
                archive.extractall(ask_root, filter="data")
            assert client.recv(1024).startswith(b"HTTP/1.1 403")

    log = proxy.log_output()
    assert egress_proxy.count_full(log) == 1
    assert egress_proxy.parse_events(log, egress_proxy.MARK_GONE) == [{"host": "held-slot.example", "port": "443"}]
    assert {"host": "private.example", "port": "443"} in egress_proxy.parse_events(log, egress_proxy.MARK_REFUSED)


def test_proxy_environment_and_cli_help():
    closed_env = egress_proxy.proxy_environment("")
    assert set(closed_env) == set(egress_proxy.PROXY_VARIABLES)
    assert all(value == "" for value in closed_env.values())

    active_env = egress_proxy.proxy_environment("http://proxy:3128", ("localhost", "db"))
    assert active_env["HTTPS_PROXY"] == "http://proxy:3128"
    assert active_env["NO_PROXY"] == "localhost,db"
    assert active_env["no_proxy"] == "localhost,db"

    with pytest.raises(SystemExit) as exc_info:
        egress_proxy.main(["--help"])
    assert exc_info.value.code == 0
