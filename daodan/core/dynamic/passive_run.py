"""The passive visit behind ZAP, after the execution, for each app the plan marked `passive` (Z1 isolated path).

It runs as `container.run_once`'s `after_execute`, while the pod and its services still run. For each such app:
1. `passive_route.admitted` names the app's checked port and the private links from Kiri's rows alone;
2. a probe from the pod's network tells whether the port speaks TLS (`zap_reader.probe`), and HTTPS keeps the
   ordinary visit, as the spec says, with no certificate installed;
3. `zap.route` lays out ZAP beside the pod and checks the services again;
4. the browser runs in a phase of its own, from Playwright's pinned image with Daodan's pinned Chromium, driver and
   Playwright client copied in: no volume, no project file or environment, the router as its only network; the
   run's secret for the digests is a copied file, never a variable on a command line;
5. the reader (`zap_reader`) reads ZAP in ZAP's namespace, with ZAP's key in its copied configuration;
6. the visit is complete only when the reader drained the queue, no process was killed for memory and ZAP's
   multiset of exchanges equals the browser's (`passive_scan_not_finished` otherwise).
Any failure before the browser starts leaves a verified teardown and the same browser phase on the pod's network
behind the run's ordinary proxy, with `passive_scan_not_started`: one visit, never two.

Each app's verdict is `passive-<n>.json` in the driver's folder, which `app.record` reads through `passive.checked`.

CPU and memory: the browser phase gets the run's own limits (`container.shape` through `limits`), as the ordinary
visit had in the execution; ZAP and its relays get `zap.LIMITS` (owner's item O4: on top of the run, unmeasured on
products). A browser killed for memory leaves its driver's record without `ready`, the ordinary `app_not_started`.
"""
from __future__ import annotations

import io
import json
import posixpath
import secrets
import shutil
import subprocess
import tarfile
import tempfile
import zipfile
from pathlib import Path

from daodan.core import container, preparation
from daodan.core.dynamic import passive_route, zap, zap_reader
from daodan.core.preparation.base import OUT

# Playwright's own image for its version: Node and the system libraries Chromium needs (the benchmark's, `handoff.py`).
BROWSER_IMAGE = "mcr.microsoft.com/playwright@sha256:2f05f8a734509a7b3f26a912639488ee08f58a7b292d14d62271bcff9038768f"
CORE = ("https://registry.npmjs.org/playwright-core/-/playwright-core-1.64.1.tgz",
        "3af03703c967c95037454f2283f709d53ce804a4776d4219d319f5bbcc2a0185", "playwright-core-1.64.1.tgz")
ZAP_VERSION = "2.17.1"  # the version of `zap.SCANNER`'s image, which the reader checks
DRIVERS = [Path(__file__).with_name(name) for name in ("explore.cjs", "app.cjs", "login_wall.cjs")]
INSIDE = "/tmp/passive"  # the driver's folder in the browser phase, brought back whole
NOT_STARTED, NOT_FINISHED = zap.NOT_STARTED, zap.NOT_FINISHED
PULL = 600


def marked(log: str) -> set[int]:
    """The apps whose turn came in the execution (`DAODAN-PASSIVE <n>`, after their tests passed)."""
    return {int(parts[1]) for parts in (line.split() for line in log.splitlines())
            if len(parts) == 2 and parts[0] == "DAODAN-PASSIVE" and parts[1].isdigit()}


def _add(bundle: tarfile.TarFile, name: str, data: bytes, mode: int = 0o444) -> None:
    entry = tarfile.TarInfo(name)
    entry.size, entry.mode = len(data), mode
    bundle.addfile(entry, io.BytesIO(data))


def _folder(bundle: tarfile.TarFile, name: str) -> None:
    entry = tarfile.TarInfo(name)
    entry.type, entry.mode = tarfile.DIRTYPE, 0o555
    bundle.addfile(entry)


def browser_copy(target: Path, secret: str | None) -> Path:
    """The browser phase's copy: the drivers, Playwright's client and Daodan's pinned Chromium under `work/`, each
    readable (and Chromium's programs executable) by any user, and the run's `secret` when the visit is behind ZAP."""
    from daodan.core.dynamic import app
    with tarfile.open(target, "w") as bundle:
        _folder(bundle, "work")
        for driver in DRIVERS:
            _add(bundle, f"work/{driver.name}", driver.read_bytes())
        if secret is not None:
            _add(bundle, "work/secret", secret.encode())
        with tarfile.open(preparation.fetched(*CORE)) as core:  # npm's tarball: `package/...`
            for member in core.getmembers():
                if member.isdir() or member.isfile():
                    name = "work/playwright-core/" + member.name.partition("/")[2]
                    if member.isdir():
                        _folder(bundle, name)
                    else:
                        _add(bundle, name, core.extractfile(member).read())
        shell = "work/ms-playwright/" + posixpath.basename(app.SHELL)
        _folder(bundle, "work/ms-playwright")
        _folder(bundle, shell)
        _add(bundle, shell + "/INSTALLATION_COMPLETE", b"")
        with zipfile.ZipFile(preparation.fetched(*app.BROWSER)) as archive:
            for member in archive.infolist():
                name = f"{shell}/{member.filename.rstrip('/')}"
                if member.is_dir():
                    _folder(bundle, name)
                else:
                    executable = (member.external_attr >> 16) & 0o111
                    _add(bundle, name, archive.read(member), 0o555 if executable else 0o444)
    return target


def reader_copy(target: Path, config: dict) -> Path:
    with tarfile.open(target, "w") as bundle:
        _folder(bundle, "work")
        _add(bundle, "work/zap_reader.py", Path(zap_reader.__file__).read_bytes())
        _add(bundle, "work/reader.json", json.dumps(config).encode())
    return target


def noted(run: dict, row: dict) -> dict:
    """`row` of a passive phase on the run's record, as an execution's is: what ran, where and how it ended; never
    its environment or its log, which the reader's phase removes."""
    container.append_record(Path(run["out_dir"]) / container.RECORD_NAME, {key: row[key] for key in (
        "phase", "image", "network", "limits", "outcome", "exit_code", "cause", "duration_seconds") if key in row})
    return row


def _line(row: dict) -> dict:
    """The one JSON line a reader phase printed, or {}."""
    try:
        text = Path(row["log"]).read_text(encoding="utf-8").strip().splitlines()
        Path(row["log"]).unlink(missing_ok=True)  # read once: nothing of ZAP stays beside the run
        found = json.loads(text[-1]) if text else {}
        return found if isinstance(found, dict) else {}
    except (KeyError, OSError, ValueError):
        return {}


class Visits:
    """`after_execute` for the plan's passive apps: `apps` maps each app's number to its `{port, seeds, paths}`."""

    def __init__(self, apps: dict[int, dict], seconds: int):
        self.apps, self.seconds = apps, seconds

    def __call__(self, run: dict) -> dict:
        back = Path(run["out_dir"]) / Path(OUT).name
        log = (Path(run["out_dir"]) / "execute.log").read_text(encoding="utf-8", errors="replace") \
            if (Path(run["out_dir"]) / "execute.log").is_file() else ""
        turns = marked(log)
        with tempfile.TemporaryDirectory() as work:
            for number, app in sorted(self.apps.items()):
                if number in turns:
                    try:
                        verdict = self.visit(run, number, app, Path(work))
                    except (OSError, RuntimeError, ValueError, KeyError, subprocess.SubprocessError) as error:
                        # no verdict of ZAP: the scan is not started, never clean (`app._passive_verdict`)
                        verdict = {"gap": NOT_STARTED, "detail": type(error).__name__}
                    back.mkdir(parents=True, exist_ok=True)
                    (back / f"passive-{number}.json").write_text(json.dumps(verdict), encoding="utf-8")
        return {}

    def browser(self, run: dict, number: int, app: dict, work: Path, network: str, env: dict,
                secret: str | None) -> dict:
        copy = browser_copy(work / f"browser-{number}.tar", secret)
        try:
            row = noted(run, container.phase(
                run["engine"], f"browser-{number}", image=BROWSER_IMAGE,
                command=["node", "/work/explore.cjs", INSIDE, str(number), "/work", str(app["port"]),
                         str(self.seconds), "--pod", json.dumps(app.get("seeds") or [])],
                network=network, limits=run["limits"], timeout=self.seconds + 960, copy=copy, out_dir=run["out_dir"],
                outputs=[INSIDE], flags=container.RESTORE,
                env={"HOME": "/tmp", "PLAYWRIGHT_BROWSERS_PATH": "/work/ms-playwright",
                     "DAODAN_PLAYWRIGHT": "/work/playwright-core", **env}))
        finally:
            copy.unlink(missing_ok=True)
        folder = Path(run["out_dir"]) / posixpath.basename(INSIDE)
        back = Path(run["out_dir"]) / Path(OUT).name
        back.mkdir(parents=True, exist_ok=True)
        for name in (f"explore-{number}.json", f"app-{number}.json", f"app-{number}.log"):
            if (folder / name).is_file():
                shutil.move(str(folder / name), str(back / name))
        shutil.rmtree(folder, ignore_errors=True)
        return row

    def ordinary(self, run: dict, number: int, app: dict, work: Path, cause: str) -> dict:
        """The one visit on the pod's network behind the run's own proxy, and the gap with its cause."""
        hosts = sorted({name for service in run["services"] for name in (service.get("host"),
                        *(service.get("aliases") or ())) if name})
        env = container.proxy_environment(run["egress"], ("localhost", "127.0.0.1", *hosts))
        self.browser(run, number, app, work, run["network"], env, None)
        return {"gap": NOT_STARTED, "detail": cause[:300]}

    def visit(self, run: dict, number: int, app: dict, work: Path) -> dict:
        engine, cli = run["engine"], (lambda *a, **kw: container.cli(run["engine"], *a, **kw))
        if not zap.supported(engine):
            return self.ordinary(run, number, app, work, "ZAP's isolated path needs Daodan's Kiri on Linux")
        found = passive_route.admitted(f"daodan-app-{number}", run["services"], run["rows"])
        if found["port"] is None or found["port"] != app["port"]:
            return self.ordinary(run, number, app, work, "; ".join(found["limits"]) or "the app has no checked port")
        probe = noted(run, container.phase(engine, f"probe-{number}", image=container.PROXY_IMAGE,
                                command=["python3", "-I", "/work/zap_reader.py"], network=run["network"], env={},
                                limits={"memory": 64 * 2**20, "pids": 16, "cpus": 1}, timeout=30, out_dir=run["out_dir"],
                                copy=reader_copy(work / f"probe-{number}.tar", {"mode": "probe", "port": app["port"]}),
                                outputs=[], flags=container.RESTORE))
        origin = _line(probe).get("origin")
        if origin != "http":
            return self.ordinary(run, number, app, work, "the app's origin is HTTPS: no certificate is installed"
                                 if origin == "https" else "the app's port did not answer the probe")
        try:
            for image in (zap.SCANNER, zap.ROUTER, BROWSER_IMAGE):
                container.pin(cli, image, PULL)
        except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
            return self.ordinary(run, number, app, work, f"an image of the passive path: {error}")
        secret = secrets.token_hex(32)
        with zap.route(engine, network=run["network"], boxes=run["boxes"], port=found["port"],
                       origin=found["authorities"], links=found["links"], egress=run["egress"],
                       out_dir=run["out_dir"]) as route:
            if "cause" in route:
                return self.ordinary(run, number, app, work, route["cause"])
            env = {"DAODAN_ZAP_PROXY": f"http://127.0.0.1:{zap.ROUTER_PORT}", "DAODAN_ZAP_SECRET_FILE": "/work/secret",
                   "DAODAN_READY_ADDRESS": f"http://localhost:{found['port']}/"}
            row = self.browser(run, number, app, work, route["router"], env, secret)
            if row.get("exit_code") != 0:
                return {"gap": NOT_FINISHED, "detail": "the browser behind ZAP did not finish"}
            killed = zap.killed(engine, route["scanner"])  # before the reader, whose last call stops ZAP
            config = {"zap_port": zap.zap_port(found["port"]), "key": route["key"], "secret": secret,
                      "origin": found["authorities"], "version": ZAP_VERSION, "paths": self.paths(run, number)}
            reader = noted(run, container.phase(engine, f"reader-{number}", image=container.PROXY_IMAGE,
                                     command=["python3", "-I", "/work/zap_reader.py"],
                                     network="container:" + route["scanner"], env={}, limits=zap.LIMITS, timeout=180,
                                     copy=reader_copy(work / f"reader-{number}.tar", config), out_dir=run["out_dir"],
                                     outputs=[], flags=container.RESTORE))
            (work / f"reader-{number}.tar").unlink(missing_ok=True)
            read = _line(reader)
        return self.verdict(run, number, read, killed)

    def paths(self, run: dict, number: int) -> list[str]:
        """The paths the ordinary output of this visit already holds: an alert keeps no other."""
        explored = Path(run["out_dir"]) / Path(OUT).name / f"explore-{number}.json"
        try:
            pages = json.loads(explored.read_text(encoding="utf-8")).get("pages") or []
        except (OSError, ValueError):
            return []
        urls = [page.get("url") for page in pages if isinstance(page, dict)]
        urls += [request.get("url") for page in pages if isinstance(page, dict)
                 for control in page.get("controls") or () if isinstance(control, dict)
                 for request in control.get("requests") or () if isinstance(request, dict)]
        return sorted({parts.path for parts in map(_split, urls) if parts and parts.path})

    def verdict(self, run: dict, number: int, read: dict, killed: int | None) -> dict:
        report = read.get("report")
        explored = Path(run["out_dir"]) / Path(OUT).name / f"explore-{number}.json"
        try:
            seen = (json.loads(explored.read_text(encoding="utf-8")).get("passive") or {}).get("digest")
        except (OSError, ValueError, AttributeError):
            seen = None
        if not read.get("passed") or not isinstance(report, dict):
            said = [f"{key} {read[key]}" for key in ("key_status", "queue_state", "enabled")
                    if type(read.get(key)) is int or read.get(key) in ("timeout", "unavailable", "invalid", "drained")]
            return {"gap": NOT_FINISHED, "detail": "; ".join([f"ZAP's reading: {read.get('failure') or 'no answer'}",
                                                              *said])}
        complete = (report.get("coverage") == "complete" and not killed and isinstance(seen, list)
                    and read.get("digest") == sorted(seen))
        report = {**report, "coverage": "complete" if complete else NOT_FINISHED}
        if killed:
            report["detail"] = "ZAP was killed at its memory limit"
        elif report["coverage"] != "complete":
            report["detail"] = "ZAP's history and the browser's exchanges differ, or its queue did not drain"
        return {"passive": report}


def _split(url):
    from urllib.parse import urlsplit
    try:
        return urlsplit(url) if isinstance(url, str) else None
    except ValueError:
        return None
