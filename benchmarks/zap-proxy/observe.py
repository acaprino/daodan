"""Fixed HTTP controls and private reader for the extended Kiri tests. No raw messages in output."""
from collections import Counter
import hashlib
import http.client
import http.server
import io
import json
import os
import sys
import threading
import time
import traceback
import urllib.request
from pathlib import Path
from urllib.parse import urljoin, urlsplit

import modal_probe as probe
from read_kiri import check, connected, har_entries, local_control, loopback_only

REDIRECTS = {"/start": "/final", "/alias": "http://127.0.0.1:3000/wrong",
             "/port": "http://localhost:3001/wrong", "/external": "http://other.test/x",
             "/secure": "https://other.test/x"}
EXPECTED = ([["GET", probe.APP + p, 302] for p in REDIRECTS] +
            [["GET", probe.APP + p, 200] for p in ("/final", "/cache", "/echo", "/echo", "/race", "/race")] +
            [["POST", probe.APP + "/echo", 200]])
DOCUMENTS = tuple("/document/" + str(i) for i in range(24))
WORKER = [["GET", probe.APP + p, 200] for p in ("/sw.html", "/worker.js", "/echo")]
# Fixed source-map v3 example. Node's SourceMap in the product driver reads the external file.
ASSETS = {
    "/worker.js": ("application/javascript", b"""
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', e => {
    const path = new URL(e.request.url).pathname;
    if (path === '/generated') e.respondWith(new Response('local result'));
    if (path === '/echo') e.respondWith(fetch(e.request));
});
"""),
    "/": ("text/html", b'<!doctype html><button id="a">One</button><button id="b">Two</button>'
                       b'<script src="/actions.js"></script>'),
    "/actions.js": ("application/javascript",
                    b'document.getElementById("a").onclick = function one() { document.title = "1"; };\n'
                    b'document.getElementById("b").onclick = function two() { document.title = "2"; };\n'
                    b'//# sourceMappingURL=actions.js.map\n'),
    "/actions.js.map": ("application/json", json.dumps({"version": 3, "sources": ["source.js"],
                                                      "names": [], "mappings": "AAAA;AACA"}).encode()),
}


class Fixture(probe.Pages):
    meeting = threading.Barrier(2, timeout=6)
    seen = []

    def do_GET(self):
        mime, body = ASSETS.get(self.path, ("text/html", b"<!doctype html><title>Fixture</title>"))
        if self.path in DOCUMENTS:
            body += b"<p>Sample paragraph for the local fixture.</p>" * 720
        code = 302 if self.path in REDIRECTS else 200
        if self.path == "/wrong":
            host = self.headers["Host"]
            if urlsplit("http://" + host).port != self.server.server_port:
                code = 409
            body = ("Fixture " + host).encode()
        if self.path == "/redirect-counts":
            body = json.dumps([self.seen, local_control((3000, 3001, 8090, 8091))]).encode()
        elif self.path == "/counts":
            body = json.dumps(self.seen).encode()
        else:
            if self.path == "/race":
                self.meeting.wait()
            self.seen.append([self.command, "http://" + self.headers["Host"] + self.path, code])
        self.send_response(code)
        if code == 302:
            self.send_header("Location", REDIRECTS[self.path])
        self.send_header("Cache-Control", "public, max-age=600" if self.path == "/cache" else "no-store")
        self.send_header("X-Test", "TOY-" + "PRIVATE-REPLY")
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        check(self.rfile.read(int(self.headers["Content-Length"])) == b"fixed", "post")
        self.do_GET()


def fingerprint(rows):
    strings = sorted(json.dumps(row, separators=(",", ":")) for row in rows)
    return hashlib.sha256(json.dumps(strings, separators=(",", ":")).encode()).hexdigest()


class Request(http.server.BaseHTTPRequestHandler):
    # Let the standard HTTP implementation parse ZAP's stored headers.
    def __init__(self, header):
        self.rfile = io.BytesIO(header.encode("latin-1"))
        self.raw_requestline = self.rfile.readline()
        check(self.parse_request(), "request")

    def send_error(self, code, *args):
        raise ValueError("request version" if code == 505 else "invalid request")


class Headers:
    def __init__(self, header):
        self.header = header

    def makefile(self, *args):
        return io.BytesIO(self.header.encode("latin-1"))


def exchange(row):
    request = Request(row["requestHeader"])
    check(request.headers["Host"] is not None, "missing host")
    url = urlsplit(urljoin("http://" + request.headers["Host"], request.path))
    check(url.scheme == "http" and url.netloc == "localhost:3000" and
          request.headers["Host"] == "localhost:3000", "origin")
    answer = http.client.HTTPResponse(Headers(row["responseHeader"]))
    answer.begin()
    return [request.command, url.geturl(), answer.status]


def captures(folder, result):
    files = [folder / f"{n}.har" for n in range(1, 8)]
    check(sorted(folder.iterdir()) == files, "files")
    rows = []
    versions = Counter()
    no_transfer = 0
    for path in files:
        entries = har_entries(path)
        check(0 < len(entries) <= len(EXPECTED) + 1, "entries")
        for item in entries:
            row = [item["request"]["method"], item["request"]["url"], item["response"]["status"]]
            check(row in EXPECTED, "unexpected response")
            protocol = item["request"].get("httpVersion")
            versions[protocol if protocol in ("HTTP/1.0", "HTTP/1.1", "http/1.0", "http/1.1", "h2") else "other"] += 1
            no_transfer += item["response"].get("_transferSize") == 0
            rows.append(row)
    result.update(files=len(files), versions=dict(versions), zero_bytes=no_transfer,
                  recorded=len(rows), recorded_exact=fingerprint(rows) == fingerprint(EXPECTED),
                  recorded_cache=sum(r[1] == probe.APP + "/cache" for r in rows))
    return files


def drain(mode, result):
    # Retry only the scanner's read-only status call within the original time limit.
    # Two empty observations must be consecutive, including across transport loss.
    start = time.monotonic()
    until, empty, errors = start + probe.SCAN, 0, 0
    result.update(queue_left=None, queue_errors=0, queue_state="timeout")
    try:
        while (remaining := until - time.monotonic()) > 0:
            try:
                reply = probe.api("pscan/view/recordsToScan", http_timeout=min(5, remaining))
            except http.client.IncompleteRead:
                reply = {"status": None}
            if time.monotonic() > until:
                break
            if reply["status"] in (None, 502, 503, 504):
                empty = 0
                errors += 1
                result["queue_errors"] = errors
                if errors > 2:
                    result["queue_state"] = "unavailable"
                    raise ValueError("queue unavailable")
            else:
                body = reply.get("json")
                value = str(body.get("recordsToScan")) if isinstance(body, dict) else ""
                if reply["status"] != 200 or not (value.isascii() and value.isdecimal() and len(value) <= 10):
                    result["queue_state"] = "invalid"
                    raise ValueError("queue response")
                left = result["queue_left"] = int(value)
                if mode in ("drain", "pending"):
                    print(json.dumps({**result, "queue_state": "interrupted", "drain_wait": True,
                                      "left": left}), flush=True)
                    os._exit(91)
                empty = 0 if left else empty + 1
                if empty == 2:
                    result["queue_state"] = "drained"
                    return
            time.sleep(max(0, min(1, until - time.monotonic())))
        raise TimeoutError("queue")
    finally:
        result["queue_seconds"] = round(time.monotonic() - start, 3)


WORKER_TRIALS = ("mixed-root", "mixed-scope")


def fixture_alerts(alerts, rules, history, *, root=False):
    """Only paths known before the mixed trial and names from the installed rule catalogue.
    No header, query, parameter, evidence, description or other message content is safe here."""
    titles = {str(r["id"]): r["name"] for r in rules}
    fixed = {probe.APP + path: path for path in ("/", "/cache", "/actions.js", "/actions.js.map",
                                                 "/sw.html" if root else "/sw/index.html", "/worker.js", "/echo")}
    items = []
    for alert in alerts:
        url, rule = alert["url"], str(alert["pluginId"])
        check(url in fixed and alert["method"] == "GET" and ["GET", url, 200] in history, "unexpected alert")
        risk, confidence = alert["risk"], alert["confidence"]
        check(risk in ("Informational", "Low", "Medium", "High") and
              confidence in ("False Positive", "Low", "Medium", "High", "Confirmed"), "alert level")
        ref = alert["alertRef"]
        check(rule in titles and ref.split("-")[0] == rule and
              all(n.isascii() and n.isdecimal() for n in ref.split("-")), "rule")
        items.append({"rule": ref, "name": titles[rule], "risk": risk, "confidence": confidence,
                      "method": "GET", "url": fixed[url], "exact": True, "cwe": int(alert["cweid"])})
    return {"version": probe.ZAP_VERSION, "alerts": sorted(items, key=lambda a: (a["url"], a["rule"]))}


def read(kind, mode, result):
    if kind in ("routing", "redirects", "archive", "interrupt", "pending", "maps", "worker", "mixed", *WORKER_TRIALS) and mode != "archive":
        path = "/redirect-counts" if kind in ("redirects", *WORKER_TRIALS) else "/counts"
        with urllib.request.urlopen(probe.APP + path, timeout=5) as response:
            rows = json.load(response)
        if path == "/redirect-counts":
            rows, control = rows
            if kind == "redirects":
                expected = [["GET", REDIRECTS[p], 200] for p in ("/alias", "/port")]
                result["destinations"] = fingerprint(rows) == fingerprint(EXPECTED + expected)
            if mode != "direct":
                result.update(app_control=control, namespace=os.readlink("/proc/self/ns/net"))
        own = [r for r in rows if urlsplit(r[1]).netloc == "localhost:3000"]
        if kind == "worker":
            result.update(server=fingerprint(rows), served=len(rows))
        elif kind in ("maps", "mixed", *WORKER_TRIALS):
            result.update(server=fingerprint(rows), served=len(rows), maps=sum(
                row[1] == probe.APP + "/actions.js.map" for row in rows))
        else:
            result.update(served=len(own), exact=fingerprint(own) == fingerprint(EXPECTED),
                          others=len(rows) - len(own), cache=sum(r[1] == probe.APP + "/cache" for r in rows))
        if mode == "pending":
            expected = [["GET", probe.APP + "/start", 302]]
            expected.extend(["GET", probe.APP + path, 200] for path in ("/final", *DOCUMENTS))
            result["exact"] = fingerprint(rows) == fingerprint(expected)
        if mode == "visit":
            result["before_cut"] = own == [["GET", probe.APP + "/start", 302], ["GET", probe.APP + "/final", 200]]
            return
    if mode == "direct":
        return
    probe.KEY = os.environ["FIXTURE_KEY"]
    check(probe.api("core/view/version")["json"]["version"] == probe.ZAP_VERSION, "version")
    if kind in ("redirects", *WORKER_TRIALS):
        loopback_only()
        result.update(loopback_only=True, key_required=probe.api("core/view/version", key=False)["status"] != 200,
                      open=[port for port in (3000, 3001, 8090, 8091) if connected(port)])
    rules = probe.api("pscan/view/scanners")["json"]["scanners"]
    result["enabled"] = sum(str(rule["enabled"]).lower() == "true" for rule in rules)
    check(result["enabled"] > 0, "passive rules")
    if mode == "archive":
        loopback_only()
        folder = Path("/recordings")
        check(bool(os.statvfs(folder).f_flag & os.ST_RDONLY), "mount")
        result.update(loopback_only=True, read_only=True)
        for path in captures(folder, result):
            reply = probe.api("exim/action/importHar", filePath=str(path), sendRequests="false")
            check(reply.get("json", {}).get("Result") == "OK", "import")
            result["imported"] = result.get("imported", 0) + 1
    drain(mode, result)
    rows = probe.api("core/view/messages", start="0", count="501")["json"]["messages"]
    check(len(rows) < 501, "history cap")
    messages = [row for row in rows if int(row["type"])]
    result.update(messages=len(messages), empty=True)
    history = []
    rejected = Counter()
    for row in messages:
        try:
            history.append(exchange(row))
        except (ValueError, http.client.HTTPException) as error:
            causes = ("origin", "request", "missing host", "request version", "invalid request")
            category = str(error) if str(error) in causes else type(error).__name__
            rejected[category] += 1
    if rejected:
        result.update(rejected=dict(rejected), parsed=len(history))
        raise ValueError("history")
    result["history"] = fingerprint(history)
    if kind in ("routing", "redirects", "archive"):
        result["matching"] = result["history"] == fingerprint(EXPECTED)
        result["history_cache"] = sum(r[1] == probe.APP + "/cache" for r in history)
    alerts = probe.api("alert/view/alerts", start="0", count="501")["json"]["alerts"]
    check(len(alerts) < 501, "alert cap")
    if kind in ("mixed", *WORKER_TRIALS):
        result["report"] = fixture_alerts(alerts, rules, history, root=kind == "mixed-root")
    result["by_rule"] = dict(Counter(str(a["pluginId"]) for a in alerts))


class Redirect(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/alias" or self.headers.get("Host") != f"localhost:{self.server.server_port}":
            self.send_error(404)
            return
        self.send_response(302)
        self.send_header("Location", "http://127.0.0.1:3000/")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", "0")
        self.end_headers()


if __name__ == "__main__":
    if sys.argv[1:2] == ["redirect"]:
        http.server.ThreadingHTTPServer(("127.0.0.1", int(sys.argv[2])), Redirect).serve_forever()
    elif sys.argv[1:] == ["serve"]:
        second = http.server.ThreadingHTTPServer(("127.0.0.1", 3001), Fixture)
        threading.Thread(target=second.serve_forever, daemon=True).start()
        http.server.ThreadingHTTPServer(("127.0.0.1", 3000), Fixture).serve_forever()
    else:
        data = {}
        try:
            read(*sys.argv[1:], data)
            data["passed"] = True
        except Exception as error:
            frames = traceback.extract_tb(error.__traceback__)
            data.update(failure=type(error).__name__, at=frames[-1].lineno if frames else 0)
        print(json.dumps(data))
