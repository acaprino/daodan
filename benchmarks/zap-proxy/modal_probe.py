"""Offline HAR import and the original proxy experiment (README.md).

The probe runs only inside a Modal VM with the network blocked: the local entrypoint builds the candidate's
image, starts this same file in it (`inside`) and writes the JSON it prints. Nothing of the probe runs on the machine
that launches it, and no code of an analysed project runs anywhere: the application is the three pages below.

    modal run benchmarks/zap-proxy/modal_probe.py --candidate crossplatform --har --out benchmarks/zap-proxy/results/z0-vm.json

Standard library, Playwright for Python (the browser's proxy behaviour is Chromium's, whichever language drives it)
and modal.
"""
from __future__ import annotations

import base64
import glob
import importlib.metadata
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
KIRI_CASES = ("routing", "redirects", "archive", "interrupt", "pending", "maps", "maps-node", "worker",
              "bun-dev", "vite-react", "vite-optimized", "vite-node", "script-cache", "vite-shared",
              "resilient-bun", "resilient-vite", "pressure-vite", "mixed", "mixed-root", "mixed-scope")
RELEASE = f"https://github.com/zaproxy/zaproxy/releases/download/v{ZAP_VERSION}"
# The candidates, smallest download first (README «Method»); the image digests are those of 12 December 2026.
PACKAGES = {"core": f"ZAP_{ZAP_VERSION}_Core.zip", "crossplatform": f"ZAP_{ZAP_VERSION}_Crossplatform.zip"}
# assets[].digest from GitHub's release v2.17.1
SHA256 = {"core": "2701b3e6b2df74d6c68af6aa3a1bbe0185eb3ba56c304fd48e921c4beefa5070",
          "crossplatform": "128968bed4afebc7bc4d6170d34d31927f69e2b52913b164450c8567eef7100e"}
IMAGES = {"bare": "sha256:e9421ba95e28b0a901738be36ef3bc5697844185b839e1ae12ff1089a85821bc",
          "stable": "sha256:d0fa70b1d435b883ed66ab97f8b50a5406dc75e9fbaeef80a8884293c8f9437c"}
CANDIDATES = (*PACKAGES, *IMAGES)
PROBE = "/probe/zap_probe.py"
REFERENCE = Path(__file__).with_name("results") / "har-crossplatform.json"
PLAYWRIGHT = "1.64.1"
CHROME = "156.0.8078.4"
MARKER = "DAODAN_ZAP_PROBE"  # set only by the entrypoint's exec in the sandbox
APP_PORT, ZAP_PORT, OTHER_PORT = 3000, 8090, 9999  # the application, ZAP, the listener that stands for the egress proxy
APP, ZAP = f"http://localhost:{APP_PORT}", f"http://127.0.0.1:{ZAP_PORT}"
KEY = "daodan-probe"  # `-config api.key`, as ZAP's Docker page gives it
READY, SCAN = 90, 60  # seconds ZAP has to answer, and to empty its passive queue
PAGE = b"<!doctype html><title>t</title><form><input name=q><button>go</button></form>"
SEED = {"/seed": ("10038", "10010")}  # no CSP, a session cookie without HttpOnly: the alerts a candidate must give
DECOY = "/decoy"
HAR_PATHS = ("/seed", DECOY, "/error")
HAR_URLS = tuple(APP + path for path in HAR_PATHS)
PAC = ("function FindProxyForURL(url, host) { return host == 'localhost' || host == '127.0.0.1' ? "
       f"'PROXY 127.0.0.1:{ZAP_PORT}' : 'PROXY 127.0.0.1:{OTHER_PORT}'; }}")


class Pages(BaseHTTPRequestHandler):
    """Three pages: `/seed` with the defects, `/decoy` with the same page done right, `/error` with a trace."""

    received: list[str] = []

    def do_GET(self):
        path = self.path.split("?")[0]
        self.received.append(path)
        if path == "/proxy.pac":
            body = PAC.encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/x-ns-proxy-autoconfig")
        elif path in ("/error", "/generic"):
            body = (b'Traceback (most recent call last):\n  File "/app/main.py", line 7, in view\nKeyError: \'id\'\n'
                    if path == "/error" else b"Internal Server Error\n")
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


def api(path: str, key: bool = True, *, http_timeout=20, **params) -> dict:
    """ZAP's JSON API: `{status, json}` or `{status, text}` where the answer is no JSON."""
    query = urllib.parse.urlencode({**params, **({"apikey": KEY} if key else {})})
    try:
        with urllib.request.urlopen(f"{ZAP}/JSON/{path}/?{query}", timeout=http_timeout) as answer:
            status, text = answer.status, answer.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as error:
        status, text = error.code, error.read().decode("utf-8", "replace")
    except InterruptedError:
        raise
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


def rules(controls: bool = False) -> dict[str, dict]:
    """The proxy rules tried, as Playwright launch options (README «Method»)."""
    data = "data:application/x-ns-proxy-autoconfig;base64," + base64.b64encode(PAC.encode()).decode()
    options = {
        "env": {"env": {"http_proxy": f"http://127.0.0.1:{OTHER_PORT}", "https_proxy": f"http://127.0.0.1:{OTHER_PORT}"}},
        "plain": {"proxy": {"server": ZAP}},
        "loopback": {"proxy": {"server": ZAP, "bypass": "<-loopback>"}},
        "pac": {"args": [f"--proxy-pac-url={data}"]},
        "pac-loopback": {"args": [f"--proxy-pac-url={data}", "--proxy-bypass-list=<-loopback>"]},
    }
    if controls:
        for name in ("pac", "pac-loopback"):
            options[name + "-http"] = {"args": [f"--proxy-pac-url={APP}/proxy.pac", *options[name]["args"][1:]]}
    return options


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


def reports(alerts: list[dict]) -> dict:
    """Run only the official report jobs. ZAP accepts JSON as a YAML plan. Keep no report bodies."""
    templates = ("traditional-json", "sarif-json")
    plan = {"env": {"contexts": [{"name": "fixture", "urls": [APP]}]},
            "jobs": [{"type": "report", "parameters": {"template": name, "reportDir": "/tmp",
                                                        "reportFile": name + ".json", "sites": [APP]}}
                     for name in templates]}
    path = Path("/tmp/reports.yaml")
    path.write_text(json.dumps(plan))
    start = api("automation/action/runPlan", filePath=str(path))
    plan_id = start.get("json", {}).get("planId")
    if plan_id is None:
        return {"unavailable": start}
    until = time.monotonic() + 30
    while time.monotonic() < until:
        progress = api("automation/view/planProgress", planId=plan_id).get("json", {})
        if progress.get("finished"):
            break
        time.sleep(0.5)
    expected = {(str(row["pluginId"]), row["url"]) for row in alerts}
    result = {"api_pairs": len(expected), "errors": progress.get("error"), "warnings": progress.get("warn")}
    for name in templates:
        report = Path("/tmp", name + ".json")
        if not report.is_file():
            result[name] = "missing"
            continue
        data = json.loads(report.read_text())
        if name == "traditional-json":
            rows = [row for site in data["site"] for row in site["alerts"]]
            pairs = {(str(row["pluginid"]), place["uri"]) for row in rows for place in row["instances"]}
        else:
            rows = [row for run in data["runs"] for row in run.get("results", [])]
            pairs = {(str(row["ruleId"]), place["physicalLocation"]["artifactLocation"]["uri"])
                     for row in rows for place in row.get("locations", [])}
        result[name] = {"keys": sorted(rows[0]) if rows else [], "pairs": len(pairs),
                        "missing": sorted(expected - pairs), "extra": sorted(pairs - expected)}
    return result


def record_fixture(path: Path) -> dict:
    """A fixed, synthetic HAR in the disposable sandbox. Chromium exits before ZAP starts."""
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True, args=["--no-sandbox", "--disable-dev-shm-usage"])
        chrome = browser.version
        context = browser.new_context(record_har_path=path, record_har_url_filter=APP + "/**",
                                      record_har_mode="full", record_har_content="embed")
        page = context.new_page()
        for url in (*HAR_URLS, f"http://127.0.0.1:{APP_PORT}/other"):
            page.goto(url, timeout=15000)
        context.close()
        browser.close()
    entries = json.loads(path.read_text())["log"]["entries"]
    return {"chrome": chrome, "recorded": [entry["request"]["url"] for entry in entries],
            "received": Pages.received.copy()}


def import_fixture(path: Path, capture: dict) -> dict:
    """Only import recorded responses. The server counts any unexpected replay."""
    try:
        reply = api("exim/action/importHar", filePath=str(path), sendRequests="false")
    finally:
        path.unlink(missing_ok=True)
    empty = 0
    started = time.monotonic()
    while time.monotonic() - started < SCAN and empty < 2:
        time.sleep(1)
        left = int(api("pscan/view/recordsToScan")["json"]["recordsToScan"])
        empty = 0 if left else empty + 1
    scan_seconds = time.monotonic() - started
    urls = api("core/view/urls")["json"]["urls"]
    alerts = api("alert/view/alerts")["json"]["alerts"]
    pairs = sorted({(row["url"], str(row["pluginId"])) for row in alerts})
    # ZAP SiteMap creates TYPE_TEMPORARY (0) parents. HarImporter stores TYPE_ZAP_USER (15).
    def types(base):
        return sorted(int(row["type"]) for row in api("core/view/messages", baseurl=base)["json"]["messages"])

    history = {url: types(url) for url in HAR_URLS}
    all_types = types("")
    replay = Pages.received[len(capture["received"]):]
    return {**capture, "import": reply, "har_removed": not path.exists(), "replay": replay,
            "site_tree": urls, "history_types": history,
            "all_types": all_types, "history_total": len(all_types), "pairs": pairs, "queue_left": left,
            "empty_readings": empty, "scan_seconds": round(scan_seconds, 3), "state": "ran"}


def har_verdict(row: dict) -> dict:
    """Compare the synthetic run with the original Cross Platform reference inside the guest."""
    reference = json.loads(REFERENCE.read_text(encoding="utf-8"))
    expected = {tuple(pair) for pair in reference["pairs"]}
    if (len(expected) != 10 or reference["version"]["json"]["version"] != ZAP_VERSION
            or reference["digest"] != "sha256:" + SHA256["crossplatform"]):
        raise ValueError("Invalid HAR reference for this ZAP release")
    actual = {tuple(pair) for pair in row["pairs"]}
    checks = {
        "version": (row["digest"] == "sha256:" + SHA256[row["candidate"]]
                    and row["version"].get("json", {}).get("version") == ZAP_VERSION
                    and row["playwright"] == PLAYWRIGHT and row["chrome"] == CHROME),
        "startup": row["start_seconds"] <= READY,
        "capture": row["received"] == [*HAR_PATHS, "/other"] and sorted(row["recorded"]) == sorted(HAR_URLS),
        "import": row["import"]["status"] == 200 and row["import"].get("json", {}).get("Result") == "OK",
        "history": (set(row["site_tree"]) - {APP} == set(HAR_URLS)
                    and row["history_types"] == {url: [15] for url in HAR_URLS}
                    and [t for t in row["all_types"] if t] == [15] * len(HAR_URLS)),
        "queue": row["empty_readings"] == 2 and row["queue_left"] == 0 and row["scan_seconds"] <= SCAN,
        "pairs": actual == expected,
        "no_replay": row["replay"] == [],
        "har_removed": row["har_removed"] is True,
    }
    failed = [name for name, ok in checks.items() if not ok]
    return {"passed": not failed, "failed_checks": failed,
            "missing_pairs": sorted(expected - actual), "extra_pairs": sorted(actual - expected)}


def inside(candidate: str, controls: bool = False, har: bool = False) -> dict:
    out: dict = {"candidate": candidate, "digest": IMAGES.get(candidate) or "sha256:" + SHA256[candidate],
                 "playwright": importlib.metadata.version("playwright")}
    threading.Thread(target=ThreadingHTTPServer(("127.0.0.1", APP_PORT), Pages).serve_forever, daemon=True).start()
    path = Path("/tmp/fixture.har")
    if har:
        java = subprocess.check_output(["java", "-version"], stderr=subprocess.STDOUT, text=True)
        out["java"] = java.splitlines()[0]
        capture = record_fixture(path)
    seen: list[str] = []
    if not har:
        other_proxy(seen)
    # Playwright's Linux binaries need glibc. Keep the Alpine image intact inside this disposable Modal VM.
    prefix = []
    if candidate == "bare":
        for folder in ("proc", "dev", "tmp"):
            subprocess.run(["mount", "--bind", "/" + folder, "/bare/" + folder], check=True)
        prefix = ["chroot", "/bare", "env", "JAVA_HOME=/opt/java/openjdk", "IS_CONTAINERIZED=true",
                  "HOME=/home/zap", "PATH=/opt/java/openjdk/bin:/usr/bin:/bin:/zap"]
    script = "/zap/zap.sh" if prefix else next(iter(glob.glob("/zap/zap.sh") + glob.glob("/zap/*/zap.sh")), None)
    out["script"] = script
    if not script:
        return {**out, "state": "zap_not_found"}
    def stop_zap(proc: subprocess.Popen) -> None:
        if proc.poll() is not None:
            return
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()

    began = time.monotonic()
    with open("/tmp/zap.log", "w") as log:
        zap = subprocess.Popen([*prefix, script, "-daemon", "-silent", "-host", "127.0.0.1", "-port", str(ZAP_PORT),
                                "-config", f"api.key={KEY}"], stdout=log, stderr=subprocess.STDOUT)
        try:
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
                zap.wait()
                return {**out, "state": "not_started", "log": Path("/tmp/zap.log").read_text()[-3000:]}
            if har:
                row = {**out, **import_fixture(path, capture)}
                return {**row, **har_verdict(row)}
            out["api_without_key"] = {view: api(view, key=False) for view in
                                      ("core/view/version", "pscan/view/recordsToScan", "alert/view/alerts")}

            out["rules"] = {}
            variants = rules(controls)
            for name, options in variants.items():
                before, hits, received = messages(), len(seen), len(Pages.received)
                errors = visit(options, ("/seed",), other=True)
                after = messages()
                if min(before, after) < 0:
                    raise RuntimeError("ZAP message counter unavailable")
                out["rules"][name] = {"through_zap": after - before, "to_other_proxy": seen[hits:],
                                      "received": Pages.received[received:], "errors": errors}
            passing = [name for name, row in out["rules"].items()
                       if row["through_zap"] > 0 and any("other.test" in line for line in row["to_other_proxy"])]
            crossing = passing or [name for name, row in out["rules"].items() if row["through_zap"] > 0]
            out["rules_passing"] = passing
            if crossing:
                received = len(Pages.received)
                paths = ("/seed", DECOY, "/error") + (("/generic",) if controls else ())
                out["visit_errors"] = visit(variants[crossing[0]], paths, other=False)
                out["received"] = Pages.received[received:]
            waited = time.monotonic()
            left = None
            while time.monotonic() - waited < SCAN:
                left = (api("pscan/view/recordsToScan").get("json") or {}).get("recordsToScan")
                if str(left) == "0":
                    break
                time.sleep(1)
            out["queue_left"], out["scan_seconds"] = left, round(time.monotonic() - waited, 1)
            alerts = api("alert/view/alerts", baseurl=APP)["json"]["alerts"]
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
            out["reports"] = reports(alerts)
            out["log_mentions"] = [line[:200] for line in Path("/tmp/zap.log").read_text().splitlines()
                                   if any(word in line.lower() for word in ("update", "unknownhost", "connect"))][:20]
            out["state"] = "ran"
            return out
        finally:
            stop_zap(zap)


def image(candidate: str, *, har: bool = False):
    """The candidate's image with Python, Playwright's Chromium and this file. The packages run on Debian's OpenJDK 17
    (README «Limits»: Daodan's is Temurin 17)."""
    browser = (f"python -m pip install playwright=={PLAYWRIGHT} && "
               "python -m playwright install --with-deps --only-shell chromium")
    if candidate == "bare":
        base = (modal.Image.debian_slim(python_version="3.12").apt_install("procps", "util-linux")
                .run_commands(browser)
                .dockerfile_commands(f"COPY --from=ghcr.io/zaproxy/zaproxy@{IMAGES[candidate]} / /bare/"))
    elif candidate in PACKAGES:
        base = (modal.Image.debian_slim(python_version="3.12")
                .apt_install("openjdk-17-jre-headless", "unzip", "curl", "procps")
                .run_commands(browser)
                .run_commands(f"curl -fsSL --retry 3 -o /tmp/zap.zip {RELEASE}/{PACKAGES[candidate]}",
                              f"echo '{SHA256[candidate]}  /tmp/zap.zip' | sha256sum -c -",
                              "mkdir /zap && unzip -q /tmp/zap.zip -d /zap && rm /tmp/zap.zip"))
    else:
        base = (modal.Image.from_registry(f"ghcr.io/zaproxy/zaproxy@{IMAGES[candidate]}", add_python="3.12")
                .dockerfile_commands(["USER root"]).apt_install("procps").run_commands(browser))
    if har:
        base = base.add_local_file(REFERENCE, "/probe/results/" + REFERENCE.name, copy=True)
    return base.add_local_file(__file__, PROBE, copy=True)


def finish(result: dict, out: str, *, har: bool, exit_code: int) -> None:
    """Keep the measurements even when the process or a required HAR check failed."""
    rendered = json.dumps(result, indent=1, sort_keys=True)
    if out:
        destination = Path(out)
        if destination.exists() and destination.samefile(REFERENCE):
            raise SystemExit("choose a different --out to preserve the HAR reference")
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    if exit_code or result.get("state") != "ran" or (har and result.get("passed") is not True):
        raise SystemExit(1)


if modal is not None:
    app = modal.App("daodan-zap-proxy")

    @app.local_entrypoint()
    def main(candidate: str = "core", out: str = "", controls: bool = False, har: bool = False):
        if controls and har:
            raise SystemExit("use --controls or --har separately")
        if candidate not in CANDIDATES:
            raise SystemExit(f"candidate must be one of {', '.join(CANDIDATES)}")
        if har and candidate not in PACKAGES:
            raise SystemExit("HAR import runs a ZIP distribution directly in the VM")
        isolation = {"runtime": "vm", "block_network": True}
        sandbox = modal.Sandbox.create(app=app, image=image(candidate, har=har), timeout=1200, cpu=2, memory=4096, **isolation)
        try:
            mode = "har" if har else "controls" if controls else "proxy"
            run = sandbox.exec("python", PROBE, candidate, mode, env={MARKER: "1"})
            text, errors = run.stdout.read(), run.stderr.read()
            exit_code = run.wait()
        finally:
            sandbox.terminate()
        try:
            result = json.loads(text.strip().splitlines()[-1])
        except (ValueError, IndexError):
            result = {"candidate": candidate, "state": "probe_failed", "stdout": text[-3000:], "stderr": errors[-3000:]}
        finish({**result, **isolation}, out, har=har, exit_code=exit_code)


if __name__ == "__main__" and os.environ.get(MARKER):
    print(json.dumps(inside(sys.argv[1], controls="controls" in sys.argv[2:], har="har" in sys.argv[2:])))
