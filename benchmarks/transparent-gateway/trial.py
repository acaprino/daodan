"""Real client programs, told of no proxy, behind Daodan's gateway (`daodan/core/egress_proxy.py`).

    sudo python benchmarks/transparent-gateway/trial.py [--out results.json]

Linux, as root: it makes a network namespace whose only link leads to one address, where the gateway listens at its
standard ports (53, 80, 443, 3128) and is the namespace's only resolver, as in a run. Every host the gateway opens
leads to a stand-in site on this machine, so nothing leaves it; the stand-in's certificate comes from an authority made
for the trial, which each client is given as it would be given a private one. Each case says what the client must
get and whether its request must reach the site. The namespace is removed at the end.
"""
from __future__ import annotations

import argparse
import datetime
import http.server
import io
import json
import os
import re
import shutil
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from daodan.core import egress_proxy  # noqa: E402

GATE, CLIENT = "10.99.0.1", "10.99.0.2"
ALLOWED = ("ok.example.org", "keys.example.org", "x.private.example.org", "http://repo.example.org")
reached: list[str] = []  # "<tls|http> <method> <host><path> <bytes of body>", as each request reaches the stand-in


class Site(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_GET(self):
        sent = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        reached.append(f"{self.server.kind} {self.command} {self.headers.get('Host')}{self.path} {len(sent)}")
        body = f"{self.command} {self.headers.get('Host')}{self.path} body={len(sent)}\n".encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    do_POST = do_HEAD = do_PUT = do_GET

    def log_message(self, *_):
        pass


def authority(folder: Path) -> None:
    """A certificate for the stand-in's names, its own authority: `ca.pem` and `site.key` in `folder`."""
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.x509.oid import NameOID

    key = ec.generate_private_key(ec.SECP256R1())
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "trial authority")])
    now, day = datetime.datetime.now(datetime.timezone.utc), datetime.timedelta(days=1)
    names = [x509.DNSName(host) for host in ("ok.example.org", "keys.example.org", "asked.example.org")]
    certificate = (x509.CertificateBuilder(name, name, key.public_key(), 1, now - day, now + day)
                   .add_extension(x509.SubjectAlternativeName(names), critical=False)
                   .add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
                   .sign(key, hashes.SHA256()))
    pem = serialization.Encoding.PEM
    (folder / "ca.pem").write_bytes(certificate.public_bytes(pem))
    (folder / "site.key").write_bytes(key.private_bytes(pem, serialization.PrivateFormat.PKCS8,
                                                        serialization.NoEncryption()))


def site(folder: Path, kind: str) -> tuple[str, int]:
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Site)
    server.kind = kind
    if kind == "tls":
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(folder / "ca.pem", folder / "site.key")
        server.socket = context.wrap_socket(server.socket, server_side=True)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server.server_address


def network(name: str, *, up: bool) -> None:
    link, quiet = f"{name}h"[:15], {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    subprocess.run(["ip", "netns", "del", name], **quiet)
    subprocess.run(["ip", "link", "del", link], **quiet)
    shutil.rmtree(f"/etc/netns/{name}", ignore_errors=True)
    if not up:
        return
    for words in (["netns", "add", name], ["link", "add", link, "type", "veth", "peer", "name", "gwc"],
                  ["link", "set", "gwc", "netns", name], ["addr", "add", f"{GATE}/24", "dev", link],
                  ["link", "set", link, "up"], ["-n", name, "addr", "add", f"{CLIENT}/24", "dev", "gwc"],
                  ["-n", name, "link", "set", "gwc", "up"], ["-n", name, "link", "set", "lo", "up"]):
        subprocess.run(["ip", *words], check=True)
    os.makedirs(f"/etc/netns/{name}")  # `ip netns exec` mounts it over /etc/resolv.conf: the namespace's only resolver
    Path(f"/etc/netns/{name}/resolv.conf").write_text(f"nameserver {GATE}\n", encoding="ascii")


def cases(folder: Path) -> list[tuple[str, list[str], dict, str, str | None]]:
    """`(name, command, variables, what its output must match, the request that must reach the site or None)`; a
    request after `not ` must not reach it."""
    ca = str(folder / "ca.pem")
    py, node = ["python3", "-c"], ["node", "-e"]
    fetch = "fetch(process.argv[1]).then(r=>r.text()).then(t=>console.log(t),e=>console.log('ERR',e.cause||e))"
    status = "fetch(process.argv[1]).then(r=>console.log(r.status),e=>console.log('ERR',e.cause||e))"
    code = ["curl", "-sS", "-m", "8", "-o", "/dev/null", "-w", "%{http_code}"]
    second = ("import socket\ns=socket.create_connection(('repo.example.org',80),5)\n"
              "s.sendall(b'GET /ubuntu/dists/noble/Release HTTP/1.1\\r\\nHost: repo.example.org\\r\\n\\r\\n'\n"
              "          b'POST /second HTTP/1.1\\r\\nHost: ok.example.org\\r\\nContent-Length: 6\\r\\n\\r\\nsecret')\nd=b''\n"
              "while (c:=s.recv(4096)): d+=c\nprint('answers', d.count(b'HTTP/1.'), d.split(b'\\r\\n',1)[0].decode())")
    own = ("python3 -m http.server 8099 --bind 127.0.0.1 >/dev/null 2>&1 & sleep 1; "
           "curl -sS -o /dev/null -w '%{http_code}' http://localhost:8099/; kill $!")
    sources = folder / "sources.list"
    sources.write_text("deb http://repo.example.org/ubuntu noble main\n", encoding="ascii")
    (folder / "lists" / "partial").mkdir(parents=True)
    apt = ["apt-get", "-o", f"Dir::Etc::sourcelist={sources}", "-o", "Dir::Etc::sourceparts=-",
           "-o", f"Dir::State::Lists={folder}/lists", "-o", "APT::Sandbox::User=root", "-o", "Debug::NoLocking=1",
           "update"]
    return [
        ("a name of two labels resolves to the gateway", ["getent", "hosts", "ok.example.org"], {}, rf"^{GATE}\s", None),
        ("a name of one label is no name", ["sh", "-c", "getent hosts db; echo code=$?"], {}, r"^code=2", None),
        ("a name under localhost stays the client's own", ["getent", "ahostsv4", "app.localhost"], {}, r"^127\.0\.0\.1\s", None),
        ("curl https", ["curl", "-sS", "--cacert", ca, "https://ok.example.org/curl"], {}, r"^GET ", "tls GET ok.example.org/curl 0"),
        ("curl https POST", ["curl", "-sS", "--cacert", ca, "-d", "12345", "https://ok.example.org/post"], {}, r"body=5", "tls POST ok.example.org/post 5"),
        ("curl http to an allowed host is refused", [*code, "http://ok.example.org/plain"], {}, r"^403$", "not http GET ok.example.org/plain 0"),
        ("curl http POST is refused, its body goes nowhere", [*code, "-d", "1234567", "http://ok.example.org/ocsp"], {}, r"^403$", "not http POST ok.example.org/ocsp 7"),
        ("wget https", ["wget", "-q", "-O", "-", f"--ca-certificate={ca}", "https://ok.example.org/wget"], {}, r"^GET ", "tls GET ok.example.org/wget 0"),
        ("wget http is refused", ["wget", "-O", "-", "http://ok.example.org/wget"], {}, r"403", "not http GET ok.example.org/wget 0"),
        ("python urllib https", [*py, "import urllib.request as u;print(u.urlopen('https://ok.example.org/py').read().decode())"], {"SSL_CERT_FILE": ca}, r"^GET ", "tls GET ok.example.org/py 0"),
        ("node fetch https", [*node, fetch, "https://ok.example.org/node"], {"NODE_EXTRA_CA_CERTS": ca}, r"^GET ", "tls GET ok.example.org/node 0"),
        ("node fetch http is refused", [*node, status, "http://ok.example.org/node"], {}, r"^403$", "not http GET ok.example.org/node 0"),
        ("ruby net/http https", ["ruby", "-rnet/http", "-e", "puts Net::HTTP.get(URI('https://ok.example.org/ruby'))"], {"SSL_CERT_FILE": ca}, r"^GET ", "tls GET ok.example.org/ruby 0"),
        ("php https", ["php", "-d", f"openssl.cafile={ca}", "-r", "echo file_get_contents('https://ok.example.org/php');"], {}, r"^GET ", "tls GET ok.example.org/php 0"),
        ("git over https", ["git", "ls-remote", "https://ok.example.org/repo.git"], {"GIT_SSL_CAINFO": ca, "GIT_TERMINAL_PROMPT": "0"}, r"", "tls GET ok.example.org/repo.git/info/refs?service=git-upload-pack 0"),
        ("gpg asks a key server over plain http and is refused", ["gpg", "--batch", "--keyserver", "hkp://keys.example.org:80", "--recv-keys", "0123456789ABCDEF0123456789ABCDEF01234567"], {"GNUPGHOME": str(folder / "gnupg")}, r"failed", "not http GET keys.example.org/pks/lookup?op=get&options=mr&search=0x0123456789ABCDEF0123456789ABCDEF01234567 0"),
        ("apt-get update from an archive over plain http", apt, {}, r"", "http GET repo.example.org/ubuntu/dists/noble/InRelease 0"),
        ("another path of an archive is refused at once", [*code, "http://repo.example.org/other"], {}, r"^403$", "not http GET repo.example.org/other 0"),
        ("a second request on an archive's connection, for another host, goes nowhere", [*py, second], {}, r"^answers 1 HTTP/1\.[01] 200", "not http POST ok.example.org/second 6"),
        ("a host nobody decided waits, then opens at the answer", ["curl", "-sS", "--cacert", ca, "-w", "%{time_total}", "https://asked.example.org/held"], {}, r"body=0\n[2-9]\.", "tls GET asked.example.org/held 0"),
        ("a denied host over https is refused in TLS", ["curl", "-sS", "--cacert", ca, "-m", "8", "https://denied.example.org/"], {}, r"access denied", None),
        ("a denied host over http is refused", [*code, "http://denied.example.org/"], {}, r"^403$", None),
        ("an allowed name with no public address is refused", ["curl", "-sS", "--cacert", ca, "-m", "8", "https://x.private.example.org/"], {}, r"access denied", None),
        ("TLS by address names no server", ["curl", "-sS", "-k", "-m", "8", f"https://{GATE}/"], {}, r"access denied", None),
        ("another port has no door", [*py, "import socket\ntry:\n socket.create_connection(('ok.example.org',22),5); print('open')\nexcept OSError as e: print('closed', e)"], {}, r"^closed", None),
        ("an address outside has no route", ["curl", "-sS", "-m", "4", "-o", "/dev/null", "-w", "%{http_code}", "http://192.168.1.10/"], {}, r"000", None),
        ("the client's own loopback is untouched", ["sh", "-c", own], {}, r"200$", None),
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", help="where the results go as JSON")
    args = parser.parse_args()
    if sys.platform != "linux" or os.geteuid() != 0:
        raise SystemExit("the trial makes a network namespace: Linux, as root")
    name, folder = f"dgw{os.getpid()}"[:12], Path(tempfile.mkdtemp(prefix="daodan-gateway-trial-"))
    answers, log = folder / "answers", io.StringIO()
    answers.mkdir()
    (folder / "gnupg").mkdir(mode=0o700)
    authority(folder)
    sites = {443: site(folder, "tls"), 80: site(folder, "http")}

    def upstream(host: str, port: int, timeout: float = 30.0):
        if host.endswith(".private.example.org"):
            return None  # a name that leads to no public address
        return socket.create_connection(sites[port], timeout=timeout)

    egress_proxy.connect_public = upstream  # every other line of the gateway is the product's
    (answers / egress_proxy.answer_filename("denied.example.org")).write_text("deny", encoding="ascii")
    rows = []
    try:
        network(name, up=True)
        proxy = egress_proxy.EgressProxy(ALLOWED, dns_port=53, http_port=80, tls_port=443, tunnel_port=3128,
                                         ask_dir=str(answers), bind=GATE, out=log)
        threading.Thread(target=proxy.serve_forever, daemon=True).start()
        time.sleep(0.5)
        for title, command, variables, expected, request in cases(folder):
            if not shutil.which(command[0]):
                rows.append({"case": title, "verdict": "not tried", "why": f"no {command[0]} on this machine"})
                continue
            if "asked.example.org" in " ".join(command):  # the person answers two seconds after the question
                allow = answers / egress_proxy.answer_filename("asked.example.org")
                threading.Timer(2.0, allow.write_text, ("allow",), {"encoding": "ascii"}).start()
            clean = {"PATH": os.environ["PATH"], "HOME": str(folder), **variables}  # no proxy variable, nothing else
            try:
                done = subprocess.run(["ip", "netns", "exec", name, *command], env=clean, cwd=folder,
                                      capture_output=True, text=True, timeout=60)
                said = (done.stdout + done.stderr).strip()
            except subprocess.TimeoutExpired:
                said = "no end in 60 s"
            fits = bool(re.search(expected, said, re.MULTILINE))
            arrived = request is None or (request[4:] not in reached if request.startswith("not ") else request in reached)
            rows.append({"case": title, "verdict": "pass" if fits and arrived else "fail", "said": said[-300:],
                         **({} if request is None else {"kept out" if request.startswith("not ") else "reached": arrived})})
        proxy.stop()
    finally:
        network(name, up=False)
        shutil.rmtree(folder, ignore_errors=True)
    events = {mark: egress_proxy.parse_events(log.getvalue(), mark)
              for mark in (egress_proxy.MARK_REFUSED, egress_proxy.MARK_ASKED, egress_proxy.MARK_GONE)}
    for row in rows:
        print(f"{row['verdict']:9} {row['case']}" + ("" if row["verdict"] == "pass" else f"\n          {row.get('said') or row.get('why')}"))
    counts = {verdict: sum(row["verdict"] == verdict for row in rows) for verdict in ("pass", "fail", "not tried")}
    print(json.dumps(counts), json.dumps(events))
    if args.out:
        Path(args.out).write_text(json.dumps({"cases": rows, "events": events, "reached": reached}, indent=1) + "\n",
                                  encoding="utf-8")
    return 1 if counts["fail"] else 0


if __name__ == "__main__":
    sys.exit(main())
