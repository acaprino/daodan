"""A single synthetic response left in flight while Modal takes a disk snapshot."""
import json
import os
from pathlib import Path
import sys
import tempfile

from daodan.core import container, egress
from daodan.core.dynamic import app
from handoff import HERE, IMAGE, chrome_archive, require

STATE = HERE / "visit-state.json"
SERVER = """
import http.server, time
class Page(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-Type', 'text/html')
        self.send_header('Content-Length', '1024')
        self.end_headers()
        self.wfile.write(b'<!doctype html><title>Pending</title>')
        self.wfile.flush()
        time.sleep(300)
    def log_message(self, *args): pass
http.server.ThreadingHTTPServer(('127.0.0.1', 3000), Page).serve_forever()
"""
CLIENT = """
const { chromium } = require('./package');
(async () => {
  const browser = await chromium.launch({ args: ['--no-sandbox', '--disable-dev-shm-usage'] });
  if (browser.version() !== process.env.CHROME_VERSION) throw new Error('version');
  const page = await browser.newPage();
  page.once('response', r => {
    if (r.url() === 'http://127.0.0.1:3000/' && r.status() === 200) console.log('VISIT_PENDING');
  });
  await page.goto('http://127.0.0.1:3000/', {timeout: 240000});
})().then(() => process.exit(1), () => process.exit(2));
"""


def resources(records):
    return [(kind, name) for record in records.values()
            for kind, field in (("volume", "volumes"), ("network", "networks"), ("container", "containers"))
            for name in record.get(field, ())]


def present(engine, kind, name):
    return container.cli(engine, kind, "inspect", name, timeout=10).returncode == 0


def before(engine, boot, create):
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        project = work / "toy"
        project.mkdir()
        chrome_archive(work)
        create(engine, os.getpid())
        root = str(project)
        service = {"name": "pages", "host": "localhost", "image": container.PROXY_IMAGE,
                   "command": ["python3", "-c", SERVER]}
        with egress.analysis(root), egress.asking("visit"), container.beside([service], {}):
            decision = {}
            for host in ("mcr.microsoft.com", "docker.io"):
                asked, _ = egress.preflight(root, (host,))
                if asked:
                    egress.reply(root, [host], "once")
                require(egress.decide(host, root, egress.load(root), egress.session(root)) == "allow", "registry")
                decision[host + "_once"] = bool(asked)

            def progress(phase, chunk):
                if phase != "execute" or not chunk or b"VISIT_PENDING" not in chunk:
                    return
                receipts = {p.name: json.loads(p.read_text()) for p in container.volume_registry().glob("*.json")}
                held = resources(receipts)
                ready = (len(receipts) == 2 and {k for k, _ in held} == {"container", "network", "volume"}
                         and all(present(engine, *item) for item in held))
                STATE.write_text(json.dumps([boot, receipts]))
                print(json.dumps({"pending": True, "registered": ready, **decision}), file=sys.__stdout__, flush=True)

            with container.phase_reporting(progress):
                container.run_in_container(
                    project, ["sh", "-ec", 'tar xf chrome.tar && tar xzf core.tgz && exec node -e "$1"', "toy", CLIENT],
                    inputs={"/work/core.tgz": Path("/opt/core.tgz"), "/work/chrome.tar": work / "chrome.tar"},
                    engine=engine, keep_engine=True, image=IMAGE, out_dir=work / "out", timeout=280,
                    env={"PLAYWRIGHT_BROWSERS_PATH": "/work", "CHROME_VERSION": app.CHROME},
                    cpus=2, memory=1536 * 2**20, memory_exact=True)
    raise RuntimeError("visit ended before interruption")


def after(engine, boot, create, result):
    previous, records = json.loads(STATE.read_text())
    paths = [container.volume_registry() / name for name in records]
    held = resources(records)
    result["new_boot"] = bool(previous and boot and previous != boot)
    result["receipts"] = all(p.is_file() and json.loads(p.read_text()) == records[p.name] for p in paths)
    for kind in ("container", "network", "volume"):
        result[kind] = all(present(engine, *r) for r in held if r[0] == kind)
    peer = create(engine, os.getpid())
    receipt, live = container.running(engine, peer)
    live["names"] = ["daodan-state-" + peer]
    try:
        for key in ("recovered", "idempotent"):
            container.sweep(engine)
            result[key] = (not any(p.exists() for p in paths) and not any(present(engine, *r) for r in held)
                           and receipt.is_file() and present(engine, "volume", live["names"][0]))
    finally:
        container.clean_run(engine, (receipt, live))
    result["clean"] = not receipt.exists() and not present(engine, "volume", live["names"][0])
