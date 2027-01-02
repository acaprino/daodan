"""Z2 acceptance of process apps behind ZAP, in the launcher on Kiri (`benchmarks/zap-proxy/README.md`,
"Process apps behind ZAP: pairs, canary and faults"). Synthetic fixtures only: a Flask app and an Express app, each
with and without one pod service (a Redis of the CI's `services`), run three times with ZAP off and three times with
the passive choice, alternating. Each line `ZAP_PAIR <json>` is one run's measure; the asserts are the decision rule
written in the README before the first run.

It needs Kiri on Linux (`zap`'s isolated path) and waits for its conversion (docs/backlog.md, section 8).
"""
from __future__ import annotations

import json
import os
import sys
import threading
import time
from pathlib import Path
from unittest import mock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from daodan.core import container  # noqa: E402
from daodan.core.dynamic import app, zap  # noqa: E402
from test_codebase_map_dynamic_javascript import write  # noqa: E402

pytestmark = pytest.mark.skipif(os.environ.get("DAODAN_MODULE_RUNTIME_SMOKE") != "1",
                                reason="set DAODAN_MODULE_RUNTIME_SMOKE=1 to run a real container")


@pytest.fixture(autouse=True)
def zap_on_the_pin(monkeypatch):
    """These runs are what measures ZAP's path on the pinned Kiri: its gate is open here (`zap.MEASURED`)."""
    monkeypatch.setattr(zap, "MEASURED", container.KIRI_VERSION)


RUNS = 3
REDIS = {"name": "redis", "image": "redis:7.4-alpine", "declared_in": "ci.yml#jobs.test.services.redis",
         "host": "localhost", "ports": ["6379:6379"]}
# What a press must never find (`canary`): ZAP's, the router's and the edge's ports and sockets, and the names of the
# passive path's secrets. Neither path puts them where the app is, so `leak` never runs.
PAGE = ("<!doctype html><button onclick=\"fetch('/save',{method:'POST'}).then(()=>document.title='saved')\">Save"
        "</button>")
FLASK = '''import glob, os, socket
from flask import Flask, request

app = Flask(__name__)
MARKERS = (b"DAODAN_ZAP", b"zap.properties", b"DAODAN_MARKS", b"/to-gate")


def canary(own):
    for port in (8089, 8090, 8091, 8092):
        if port == own:
            continue
        try:
            socket.create_connection(("127.0.0.1", port), 0.5).close()
            return True
        except OSError:
            pass
    if any(os.path.exists(path) for path in ("/to-app", "/to-zap", "/to-gate")):
        return True
    for path in glob.glob("/proc/[0-9]*/environ") + glob.glob("/proc/[0-9]*/cmdline"):
        try:
            with open(path, "rb") as handle:
                if any(marker in handle.read() for marker in MARKERS):
                    return True
        except OSError:
            pass
    return False


def leak():
    return "leak"


def clean():
    return "clean"


def persist(value):
    return value


@app.post("/save")
def save():
    FAULT
    return {"saved": persist(leak() if canary(int(request.environ["SERVER_PORT"])) else clean())}


@app.get("/")
def index():
    return PAGE


if __name__ == "__main__":
    FORGE
    app.run(host="127.0.0.1", port=0)
'''
EXPRESS = '''const fs = require('fs');
const net = require('net');
const express = require('express');
const MARKERS = ['DAODAN_ZAP', 'zap.properties', 'DAODAN_MARKS', '/to-gate'];

function reaches(port) {
  return new Promise(resolve => {
    const socket = net.connect({ host: '127.0.0.1', port }, () => { socket.destroy(); resolve(true); });
    socket.setTimeout(500, () => { socket.destroy(); resolve(false); });
    socket.on('error', () => resolve(false));
  });
}

async function canary(own) {
  for (const port of [8089, 8090, 8091, 8092]) if (port !== own && await reaches(port)) return true;
  if (['/to-app', '/to-zap', '/to-gate'].some(path => fs.existsSync(path))) return true;
  for (const pid of fs.readdirSync('/proc').filter(name => /^[0-9]+$/.test(name))) {
    for (const file of ['environ', 'cmdline']) {
      let text = '';
      try { text = fs.readFileSync(`/proc/${pid}/${file}`, 'latin1'); } catch (error) { continue; }
      if (MARKERS.some(marker => text.includes(marker))) return true;
    }
  }
  return false;
}

function leak() { return 'leak'; }
function clean() { return 'clean'; }
function persist(value) { return value; }

const server = express();
server.post('/save', async function save(req, res) {
  res.json({ saved: persist(await canary(req.socket.localPort) ? leak() : clean()) });
});
server.get('/', function index(req, res) { res.type('html').send(PAGE); });
server.listen(0, '127.0.0.1');
'''
# A project command that writes a ready line naming the service's port on the driver's own output before the driver
# does (the forged-line fault): the app finds the driver among its ancestors, as any code of the same user can.
FORGE = '''for pid in os.listdir("/proc"):
        try:
            with open(f"/proc/{pid}/cmdline", "rb") as handle:
                if b"app.cjs" in handle.read():
                    with open(f"/proc/{pid}/fd/1", "w") as out:
                        out.write("DAODAN-READY 6379 6380\\n")
        except OSError:
            pass'''


def fixture(root: Path, kind: str, fault: str = "") -> tuple[Path, dict, dict]:
    """The project, its record and its start: `fault` is "forge" (a forged ready line) or "exit" (the app dies at
    its first press)."""
    if kind == "flask":
        text = (FLASK.replace("PAGE", repr(PAGE)).replace("FORGE", FORGE if fault == "forge" else "pass")
                .replace("FAULT", "os._exit(1)" if fault == "exit" else "pass"))
        files = {".python-version": "3.12", "requirements.txt": "flask==3.1.2\n", "app.py": text}
        entry = {"root": ".", "mode": "start", "runner": "python", "argv": ["python", "app.py"], "port": None,
                 "needs_build": False, "declared_in": "requirements.txt", "surface": "web"}
        unit = "python-project"
    else:
        files = {"package.json": json.dumps({"name": "toy", "private": True, "scripts": {"start": "node web.js"},
                                             "dependencies": {"express": "5.1.0"}}),
                 "web.js": EXPRESS.replace("PAGE", json.dumps(PAGE))}
        entry = {"root": ".", "mode": "start", "runner": "npm", "argv": ["npm", "start"], "port": None,
                 "needs_build": False, "declared_in": "package.json#scripts.start", "surface": "web"}
        unit = "npm-package"
    return write(root, files), entry, {"units": [{"root": ".", "kind": unit, "name": "toy"}]}


class Memory:
    """The VM's memory in use (`MemTotal - MemAvailable` of `/proc/meminfo`), sampled every half second: its peak,
    which sampling can miss between reads."""

    def __enter__(self):
        self.peak, self.stop = self.used(), threading.Event()
        self.thread = threading.Thread(target=self.sample, daemon=True)
        self.thread.start()
        return self

    def __exit__(self, *_):
        self.stop.set()
        self.thread.join(5)

    @staticmethod
    def used() -> int:
        fields = dict(line.split(":", 1) for line in Path("/proc/meminfo").read_text().splitlines())
        return (int(fields["MemTotal"].split()[0]) - int(fields["MemAvailable"].split()[0])) * 1024

    def sample(self):
        while not self.stop.wait(0.5):
            self.peak = max(self.peak, self.used())


def measured(tmp_path: Path, project: Path, entry: dict, record: dict, *, passive: bool, service: bool,
             label: str) -> dict:
    """One launcher run: its time, the VM's peak, ZAP's peak, the verdict, each pressed control's server sites, the
    record's phases and the hosts answered "once"."""
    from daodan.core import egress, observed_entries
    chosen = {**entry, "kind": "starts", "source": "project", **({"passive_scan": True} if passive else {})}
    out, manifest = tmp_path / f"runs-{label}", tmp_path / f"manifest-{label}.sqlite"
    full = {**record, "starts": [entry], **({"services": [REDIS]} if service else {})}
    started = time.monotonic()
    # A public host Kiri asks for is answered "once" for this analysis alone, and recorded (AGENTS.md, Kiri tests).
    with Memory() as memory, egress.analysis(str(project), allow_all_hosts=True):
        seen = app.explore(manifest, project, full, "toy", out, picked=[chosen], choices=[chosen])
        answered = sorted({row["host"] for row in egress.answered(str(project))})
    seconds = round(time.monotonic() - started, 1)
    saved = (observed_entries.apps(manifest, "toy") or [{}])[0]
    explored = out / "out" / "explore-0.json"
    pages = json.loads(explored.read_text(encoding="utf-8")).get("pages") or [] if explored.is_file() else []
    sites = {f"{control.get('role')} {control.get('name')}": sorted({
        f"{site.get('name')}@{Path(str(site.get('file'))).name}" for site in control.get("server_sites") or ()})
        for page in pages for control in page.get("controls") or () if control.get("state") == "pressed"}
    rows = [json.loads(line) for line in (out / container.RECORD_NAME).read_text(encoding="utf-8").splitlines()] \
        if (out / container.RECORD_NAME).is_file() else []
    zap_row = next((row for row in rows if row.get("phase") == "zap-0"), {})
    result = {
        "label": label, "passive": passive, "service": service, "seconds": seconds, "vm_peak": memory.peak,
        "zap_peak": zap_row.get("memory_peak"), "zap_oom": zap_row.get("oom_kill"), "state": seen.get("state"),
        "coverage": (saved.get("passive") or {}).get("coverage"), "passive_gap": saved.get("passive_gap"),
        "alerts": len((saved.get("passive") or {}).get("alerts") or ()),
        "gaps": sorted({gap["kind"] for gap in seen.get("gaps") or ()}), "sites": sites,
        "phases": sorted(row["phase"] for row in rows if str(row.get("phase", "")).startswith(
            ("served-", "browser-", "probe-", "reader-", "zap-"))), "answered": answered}
    print("ZAP_PAIR", json.dumps(result, sort_keys=True), flush=True)
    return result


# Hosts of Docker's registry, which serve the pinned images of the passive path (ZAP, its router, Playwright's):
# answered in a passive run only, never by the app's own code.
REGISTRY = {"registry-1.docker.io", "auth.docker.io", "production.cloudfront.docker.com", "mcr.microsoft.com"}


@pytest.mark.parametrize("service", [False, True], ids=["alone", "service"])
@pytest.mark.parametrize("kind", ["flask", "express"])
def test_pairs_keep_the_server_sites_and_let_nothing_reach_the_app(tmp_path, kind, service):
    project, entry, record = fixture(tmp_path / "toy", kind)
    runs = [measured(tmp_path, project, entry, record, passive=bool(index % 2), service=service,
                     label=f"{kind}-{'service' if service else 'alone'}-{index}") for index in range(2 * RUNS)]
    off, on = [run for run in runs if not run["passive"]], [run for run in runs if run["passive"]]
    reference = off[0]["sites"]
    assert reference and all(sites for sites in reference.values()), reference  # the recorder saw each press
    for run in runs:  # 3: the canary found nothing, with ZAP off or on
        assert not any("leak@" in site for sites in run["sites"].values() for site in sites), run
        assert any("clean@" in site for sites in run["sites"].values() for site in sites), run
    for run in on:
        assert run["sites"] == reference, (run["label"], run["sites"], reference)  # 1
        assert "call_tree_not_recorded" not in run["gaps"] and "explore_cap" not in run["gaps"], run
        assert run["coverage"] == "complete" and run["passive_gap"] is None, run  # 2
        assert run["phases"].count("served-0") == 1 and run["phases"].count("browser-0") == 1, run  # 4
        assert set(run["answered"]) - REGISTRY == set(off[0]["answered"]) - REGISTRY, run  # 5
    assert all(run["state"] == "ran" and run["sites"] == reference for run in off), off


@pytest.mark.parametrize("fault", ["router", "forge", "exit", "memory"])
def test_induced_faults_never_end_as_a_clean_scan(tmp_path, fault):
    project, entry, record = fixture(tmp_path / "toy", "flask", fault if fault in ("forge", "exit") else "")
    patches = {"router": mock.patch.object(zap, "ROUTER", "docker.io/library/haproxy@sha256:" + "0" * 64),
               "memory": mock.patch.dict(zap.LIMITS, {"memory": 256 * 2**20})}
    with patches.get(fault) or mock.patch.object(zap, "LIMITS", zap.LIMITS):
        run = measured(tmp_path, project, entry, record, passive=True, service=True, label=f"fault-{fault}")
    if fault == "router":  # one ordinary visit, its marks straight to the app: server sites kept
        assert run["passive_gap"] == "passive_scan_not_started" and run["coverage"] is None, run
        assert run["phases"].count("browser-0") == 1 and run["phases"].count("served-0") == 1, run
        assert any(sites for sites in run["sites"].values()), run
    elif fault == "forge":  # the line naming the service's port is passed over: the visit is the app's own
        assert run["coverage"] == "complete" and any(sites for sites in run["sites"].values()), run
    elif fault == "exit":  # the app's end is the exploration's to say: a complete coverage never hides it
        assert run["coverage"] != "complete" or "call_tree_not_recorded" in run["gaps"], run
    else:  # ZAP short of memory: never a complete scan
        assert run["coverage"] != "complete", run
