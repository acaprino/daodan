"""Proof 0 of «ZAP as a passive proxy of the exploration» (`docs/specs/proposed/zap-passive-scan.md`): what ZAP's and
Playwright's documentation do not say, and which of four official ways brings ZAP into the container (`README.md`: the
question, the candidates, the proxy rules and the decision rule).

The probe runs only inside a Modal sandbox with the network blocked: the local entrypoint builds the candidate's
image, starts this same file in it (`inside`) and writes the JSON it prints. Nothing of the probe runs on the machine
that launches it, and no code of an analysed project runs anywhere: the application is the three pages below.

    modal run benchmarks/zap-proxy/modal_probe.py --candidate core --out benchmarks/zap-proxy/results/core.json

Standard library, Playwright for Python (the browser's proxy behaviour is Chromium's, whichever language drives it)
and modal.
"""
from __future__ import annotations

import base64
import glob
import json
import os
import socket
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

try:
    import modal
except ImportError:  # inside the sandbox, where only the probe runs
    modal = None

ZAP_VERSION = "2.17.1"
RELEASE = f"https://github.com/zaproxy/zaproxy/releases/download/v{ZAP_VERSION}"
# The candidates, smallest download first (README «Method»); the image digests are those of 12 December 2026.
PACKAGES = {"core": f"ZAP_{ZAP_VERSION}_Core.zip", "crossplatform": f"ZAP_{ZAP_VERSION}_Crossplatform.zip"}
IMAGES = {"bare": "sha256:e9421ba95e28b0a901738be36ef3bc5697844185b839e1ae12ff1089a85821bc",
          "stable": "sha256:d0fa70b1d435b883ed66ab97f8b50a5406dc75e9fbaeef80a8884293c8f9437c"}
CANDIDATES = (*PACKAGES, *IMAGES)
PROBE = "/probe/zap_probe.py"
MARKER = "DAODAN_ZAP_PROBE"  # set only by the entrypoint's exec in the sandbox
APP_PORT, ZAP_PORT, OTHER_PORT = 3000, 8090, 9999  # the application, ZAP, the listener that stands for the egress proxy
APP, ZAP = f"http://localhost:{APP_PORT}", f"http://127.0.0.1:{ZAP_PORT}"
KEY = "daodan-probe"  # `-config api.key`, as ZAP's Docker page gives it
READY, SCAN = 90, 60  # seconds ZAP has to answer, and to empty its passive queue
PAGE = b"<!doctype html><title>t</title><form><input name=q><button>go</button></form>"
SEED = {"/seed": ("10038", "10010")}  # no CSP, a session cookie without HttpOnly: the alerts a candidate must give
DECOY = "/decoy"


class Pages(BaseHTTPRequestHandler):
    """Three pages: `/seed` with the defects, `/decoy` with the same page done right, `/error` with a trace."""

    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/error":
            body = b'Traceback (most recent call last):\n  File "/app/main.py", line 7, in view\nKeyError: \'id\'\n'
            self.send_response(500); self.send_header("Content-Type", "text/plain")
        else:
            body = PAGE
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
            if path == DECOY:
                self.send_header("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'; form-action 'self'")
                self.send_header("X-Content-Type-Options", "nosniff")
                self.send_header("X-Frame-Options", "DENY")
                self.send_header("Set-Cookie", "session=abc123; Path=/; HttpOnly; SameSite=Strict")
            else:
                self.send_header("Set-Cookie", "session=abc123; Path=/")
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)

    def log_message(self, *args):
        pass


def other_proxy(seen: list[str]) -> None:
    """A listener in the egress proxy's place: it keeps the first line of what reaches it and answers 502."""
    server = socket.create_server(("127.0.0.1", OTHER_PORT))

    def serve():
        while True:
            conn, _ = server.accept()
            with conn:
                conn.settimeout(2)
                try:
                    seen.append(conn.recv(4096).split(b"\r\n")[0].decode("latin-1"))
                    conn.sendall(b"HTTP/1.1 502 Bad Gateway\r\nContent-Length: 0\r\nConnection: close\r\n\r\n")
                except OSError:
                    pass

    threading.Thread(target=serve, daemon=True).start()


def api(path: str, key: bool = True, **params) -> dict:
    """ZAP's JSON API: `{status, json}` or `{status, text}` where the answer is no JSON."""
    query = urllib.parse.urlencode({**params, **({"apikey": KEY} if key else {})})
    try:
        with urllib.request.urlopen(f"{ZAP}/JSON/{path}/?{query}", timeout=20) as answer:
            status, text = answer.status, answer.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as error:
        status, text = error.code, error.read().decode("utf-8", "replace")
    except OSError as error:
        return {"status": None, "text": str(error)}
    try:
        return {"status": status, "json": json.loads(text)}
    except ValueError:
        return {"status": status, "text": text[:400]}


def messages() -> int:
    """How many of the application's messages ZAP holds."""
    found = api("core/view/numberOfMessages", baseurl=APP)
    return int((found.get("json") or {}).get("numberOfMessages", -1))


def peak_kb(pid: int) -> int | None:
    """The peak resident memory of ZAP's Java process, a child of `zap.sh` (`VmHWM` of `/proc/<pid>/status`)."""
    pids = subprocess.run(["pgrep", "-P", str(pid)], capture_output=True, text=True).stdout.split() or [str(pid)]
    peaks = []
    for one in pids:
        try:
            status = Path(f"/proc/{one}/status").read_text()
        except OSError:
            continue
        peaks += [int(line.split()[1]) for line in status.splitlines() if line.startswith("VmHWM")]
    return max(peaks) if peaks else None


def rules() -> dict[str, dict]:
    """The proxy rules tried, as Playwright launch options (README «Method»)."""
    pac = ("function FindProxyForURL(url, host) { return host == 'localhost' || host == '127.0.0.1' ? "
           f"'PROXY 127.0.0.1:{ZAP_PORT}' : 'PROXY 127.0.0.1:{OTHER_PORT}'; }}")
    data = "data:application/x-ns-proxy-autoconfig;base64," + base64.b64encode(pac.encode()).decode()
    return {
        "env": {"env": {"http_proxy": f"http://127.0.0.1:{OTHER_PORT}", "https_proxy": f"http://127.0.0.1:{OTHER_PORT}"}},
        "plain": {"proxy": {"server": ZAP}},
        "loopback": {"proxy": {"server": ZAP, "bypass": "<-loopback>"}},
        "pac": {"args": [f"--proxy-pac-url={data}"]},
        "pac-loopback": {"args": [f"--proxy-pac-url={data}", "--proxy-bypass-list=<-loopback>"]},
    }


def visit(options: dict, paths: tuple[str, ...], other: bool) -> list[str]:
    """Open `paths` of the application, and one page of another host, in a browser launched with `options`."""
    from playwright.sync_api import sync_playwright
    errors = []
    with sync_playwright() as playwright:
        launch = {key: value for key, value in options.items() if key != "env"}
        launch["args"] = ["--no-sandbox", "--disable-dev-shm-usage", *launch.get("args", [])]
        browser = playwright.chromium.launch(headless=True, env={**os.environ, **options.get("env", {})}, **launch)
        page = browser.new_page()
        for url in (*(APP + path for path in paths), *(("http://other.test/x",) if other else ())):
            try:
                page.goto(url, timeout=15000)
            except Exception as error:  # a refused page is an answer of the measure
                errors.append(f"{url}: {str(error).splitlines()[0][:160]}")
        browser.close()
    return errors


def inside(candidate: str) -> dict:
    out: dict = {"candidate": candidate, "zap_version": ZAP_VERSION}
    threading.Thread(target=ThreadingHTTPServer(("127.0.0.1", APP_PORT), Pages).serve_forever, daemon=True).start()
    seen: list[str] = []
    other_proxy(seen)
    script = next(iter(glob.glob("/zap/zap.sh") + glob.glob("/zap/*/zap.sh")), None)
    out["script"] = script
    if not script:
        return {**out, "state": "zap_not_found"}
    log = open("/tmp/zap.log", "w")
    began = time.monotonic()
    zap = subprocess.Popen([script, "-daemon", "-silent", "-host", "127.0.0.1", "-port", str(ZAP_PORT),
                            "-config", f"api.key={KEY}"], stdout=log, stderr=subprocess.STDOUT)
    version = {}
    while time.monotonic() - began < READY and zap.poll() is None:
        version = api("core/view/version")
        if version.get("status") == 200:
            break
        time.sleep(1)
    out["start_seconds"] = round(time.monotonic() - began, 1)
    out["version"] = version
    if version.get("status") != 200:
        zap.kill()
        return {**out, "state": "not_started", "log": Path("/tmp/zap.log").read_text()[-3000:]}
    out["api_without_key"] = api("core/view/version", key=False)

    out["rules"] = {}
    for name, options in rules().items():
        before, hits = messages(), len(seen)
        errors = visit(options, ("/seed",), other=True)
        out["rules"][name] = {"through_zap": messages() - before, "to_other_proxy": seen[hits:], "errors": errors}
    passing = [name for name, row in out["rules"].items()
               if row["through_zap"] > 0 and any("other.test" in line for line in row["to_other_proxy"])]
    crossing = passing or [name for name, row in out["rules"].items() if row["through_zap"] > 0]
    out["rules_passing"] = passing
    if crossing:
        visit(rules()[crossing[0]], ("/seed", DECOY, "/error"), other=False)
    waited = time.monotonic()
    left = None
    while time.monotonic() - waited < SCAN:
        left = (api("pscan/view/recordsToScan").get("json") or {}).get("recordsToScan")
        if str(left) == "0":
            break
        time.sleep(1)
    out["queue_left"], out["scan_seconds"] = left, round(time.monotonic() - waited, 1)
    alerts = (api("alert/view/alerts", baseurl=APP).get("json") or {}).get("alerts") or []
    out["alert_keys"] = sorted(alerts[0]) if alerts else []
    by_path: dict[str, list] = {}
    for alert in alerts:
        path = urllib.parse.urlsplit(alert.get("url", "")).path
        row = {key: alert.get(key) for key in ("alertRef", "pluginId", "alert", "name", "risk", "confidence", "param",
                                               "evidence", "cweid")}
        if row not in by_path.setdefault(path, []):
            by_path[path].append(row)
    out["alerts"] = by_path
    plugins = {path: {str(row.get("pluginId")) for row in rows} for path, rows in by_path.items()}
    out["seeds_found"] = {path: sorted(set(wanted) & plugins.get(path, set())) for path, wanted in SEED.items()}
    out["decoy_alerts_of_seeds"] = sorted({rule for wanted in SEED.values() for rule in wanted} & plugins.get(DECOY, set()))
    out["peak_kb"] = peak_kb(zap.pid)
    out["log_mentions"] = [line[:200] for line in Path("/tmp/zap.log").read_text().splitlines()
                           if any(word in line.lower() for word in ("update", "unknownhost", "connect"))][:20]
    zap.terminate()
    out["state"] = "ran"
    return out


def image(candidate: str):
    """The candidate's image with Python, Playwright's Chromium and this file. The packages run on Debian's OpenJDK 17
    (README «Limits»: Daodan's is Temurin 17)."""
    browser = "python -m pip install playwright && python -m playwright install --with-deps chromium"
    if candidate in PACKAGES:
        base = (modal.Image.debian_slim(python_version="3.12")
                .apt_install("openjdk-17-jre-headless", "unzip", "curl", "procps")
                .run_commands(f"curl -fsSL -o /tmp/zap.zip {RELEASE}/{PACKAGES[candidate]}",
                              "mkdir /zap && unzip -q /tmp/zap.zip -d /zap && rm /tmp/zap.zip"))
    else:
        base = (modal.Image.from_registry(f"ghcr.io/zaproxy/zaproxy@{IMAGES[candidate]}", add_python="3.12")
                .dockerfile_commands(["USER root"]).apt_install("procps"))
    return base.run_commands(browser).add_local_file(__file__, PROBE)


if modal is not None:
    app = modal.App("daodan-zap-proxy")

    @app.local_entrypoint()
    def main(candidate: str = "core", out: str = ""):
        if candidate not in CANDIDATES:
            raise SystemExit(f"candidate must be one of {', '.join(CANDIDATES)}")
        sandbox = modal.Sandbox.create(app=app, image=image(candidate), timeout=1200, block_network=True)
        try:
            run = sandbox.exec("python", PROBE, candidate, env={MARKER: "1"})
            text, errors = run.stdout.read(), run.stderr.read()
            run.wait()
        finally:
            sandbox.terminate()
        try:
            result = json.loads(text.strip().splitlines()[-1])
        except (ValueError, IndexError):
            result = {"candidate": candidate, "state": "probe_failed", "stdout": text[-3000:], "stderr": errors[-3000:]}
        rendered = json.dumps(result, indent=1, sort_keys=True)
        if out:
            Path(out).write_text(rendered + "\n", encoding="utf-8")
        print(rendered)


if __name__ == "__main__" and os.environ.get(MARKER):
    print(json.dumps(inside(sys.argv[1])))
