"""Step 7 controls on isolated, disposable apps. Never start the fixtures on the host."""
import json
import os
from pathlib import Path
import shutil

import pytest

from daodan.core import egress
from daodan.core.dynamic import app
from test_codebase_map_dynamic_app import ELECTRON, TAURI, start
from test_codebase_map_dynamic_javascript import write

pytestmark = pytest.mark.skipif(os.environ.get("DAODAN_MODULE_RUNTIME_SMOKE") != "1", reason="set DAODAN_MODULE_RUNTIME_SMOKE=1 to run a real container")

PAGE = """<!doctype html><meta charset="utf-8"><title>Control fixture</title>
<button onclick="document.getElementById('result').hidden=false;
  if (location.protocol === 'http:') fetch('/receipt?ref=PRIVATE-QUERY')">Show receipt</button>
<button id="result" hidden>Receipt ready</button>
<button hidden>Hidden action</button>"""
SERVER = """const page = require('node:fs').readFileSync('ui/index.html');
require('node:http').createServer((req, res) => {
  if (req.url.startsWith('/receipt?')) return res.writeHead(409).end('PRIVATE-BODY');
  res.writeHead(200, {'Content-Type':'text/html'}); res.end(page);
}).listen(39170, '127.0.0.1');
"""


def desktop(project, pilot):
    if pilot == "electron":
        return write(project, {
            "desk/ui/index.html": PAGE,
            "desk/package.json": json.dumps({"name": "control-test", "main": "main.cjs",
                                             "devDependencies": {"electron": "45.8.2"}}),
            "desk/main.cjs": """const { app, BrowserWindow } = require('electron');
let window;
app.whenReady().then(() => {
  window = new BrowserWindow();
  window.loadFile('ui/index.html');
});
""",
        })

    # Reuse the repository's Tauri app. Only the frontend and dev server need a smaller fixture.
    root = Path(__file__).parent / "fixtures/benchmarks/project-model/fixtures/mix-poly-firebase/react-app/src-tauri"
    target = project / "desk/src-tauri"
    shutil.copytree(root, target)
    config = json.loads((root / "tauri.conf.json").read_bytes())
    config["build"] = {"beforeDevCommand": "node server.cjs", "devUrl": "http://127.0.0.1:39170",
                       "frontendDist": "../ui"}
    return write(project, {
        "desk/ui/index.html": PAGE, "desk/server.cjs": SERVER,
        "desk/package.json": json.dumps({"name": "control-test", "scripts": {"tauri": "tauri"},
                                        "devDependencies": {"@tauri-apps/cli": "2.13.1"}}),
        "desk/src-tauri/tauri.conf.json": json.dumps(config),
    })


@pytest.mark.parametrize("pilot", ["chromium", "electron", "tauri"])
def test_real_kiri_a_visible_control_reveals_its_result(tmp_path, pilot):
    project, out = tmp_path / "source", tmp_path / "runs"
    if pilot == "chromium":
        write(project, {"ui/index.html": PAGE, "server.cjs": SERVER,
                        "package.json": '{"name":"control-test","scripts":{"start":"node server.cjs"}}'})
        entry = {**start(".", "start", port=39170), "surface": "web"}
    else:
        desktop(project, pilot)
        entry = ELECTRON if pilot == "electron" else TAURI
    unit = {"root": entry["root"], "kind": "npm-package", "name": "control-test"}
    planned = app.plan({"starts": [entry], "units": [unit]}, project=project, explore=True, verify=True)
    assert planned["roots"] == ["" if entry["root"] == "." else entry["root"]]
    with egress.analysis(str(project), allow_all_hosts=True):
        result = app.observe(project, planned, out)
        print("DECISIONS", pilot, json.dumps(egress.answered(str(project))), flush=True)
    assert result["state"] == "ran", result
    [row] = result["apps"]
    if row["state"] != "ready":
        print("GAPS", pilot, json.dumps(result["gaps"]), flush=True)
    assert row["state"] == "ready", result
    [saved] = list(out.rglob("explore-0.json"))
    report = app._exploration(saved.parent, 0)
    controls = [c for page in report["pages"] for c in page.get("controls", ())]
    [show] = [c for c in controls if c["name"] == "Show receipt"]
    revealed = show.get("revealed", [])
    print("CONTROLS", pilot, [(c["name"], c["state"]) for c in controls + revealed], flush=True)
    assert show["state"] == "pressed", show
    assert {c["name"] for c in revealed} == {"Receipt ready"}, show
    assert all(c["name"] != "Hidden action" for c in controls + revealed)
    [receipt] = revealed
    assert receipt["state"] == "pressed" and show["run_id"] == receipt["run_id"]
    assert show["press_id"] != receipt["press_id"] and not receipt["requests"]
    assert "PRIVATE-" not in json.dumps(report)
    assert [(r["path"], r["status"]) for r in show["requests"]] == (
        [] if pilot == "electron" else [("/receipt", 409)])
