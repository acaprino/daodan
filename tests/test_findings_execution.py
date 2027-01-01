"""Step 7 in Kiri: when a start is ready, what its outcome says, which environment its tests and start run in, and
what an observer keeps of a red run.

The project's code runs only in Daodan's Kiri:

    gh workflow run windows-containers.yml --ref develop -f 'tests=tests/test_findings_execution.py'

Most tests read one shared run of step 7 (`app.plan` and `app.observe`, with `verify=True` as in the product: the
exploration turns it on when there are picks or choices) over a project with one folder per scenario."""
from __future__ import annotations

import json
import os
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import pytest

from daodan.core import dynamic, egress
from daodan.core.dynamic import app

NEEDS_KIRI = pytest.mark.skipif(os.environ.get("DAODAN_MODULE_RUNTIME_SMOKE") != "1",
                                reason="set DAODAN_MODULE_RUNTIME_SMOKE=1 to run a real container")
pytestmark = NEEDS_KIRI

PAGE = "<!doctype html><title>{title}</title><button onclick=\\\"document.title='pressed'\\\">{label}</button>"

FILES = {
    # 500 on `/`, a healthy page with a button on `/ok`
    "r500/package.json": '{"name":"r500","private":true,"scripts":{"start":"node s.js"}}',
    "r500/s.js": (
        "const http = require('http');\n"
        "http.createServer((req, res) => {\n"
        "  if (req.url === '/') { res.statusCode = 500; res.end('backend unavailable'); return; }\n"
        "  res.setHeader('content-type', 'text/html');\n"
        f"  res.end(\"{PAGE.format(title='ok', label='Press')}\");\n"
        "}).listen(3123, '127.0.0.1', () => console.log('listening on http://localhost:3123/'));\n"),
    # `api` (http.server on 8000) and `web`, whose server forwards `/api/x` to `api` (as Vite's `/api` proxy)
    "api/x": "api-ok\n",
    "web/package.json": '{"name":"web","private":true,"scripts":{"start":"node w.js"}}',
    "web/w.js": (
        "const http = require('http');\n"
        "http.createServer((req, res) => {\n"
        "  if (req.url === '/api/x') {\n"
        "    http.get('http://127.0.0.1:8000/x', up => { console.log('UPSTREAM', up.statusCode); up.resume();"
        " res.statusCode = up.statusCode; res.end('proxied'); })\n"
        "      .on('error', e => { console.log('UPSTREAM-ERROR', e.code); res.statusCode = 502; res.end('bad gateway'); });\n"
        "    return;\n"
        "  }\n"
        "  res.setHeader('content-type', 'text/html');\n"
        "  res.end(\"<!doctype html><title>web</title><button onclick=\\\"fetch('/api/x').then(r => "
        "document.title = 'status ' + r.status)\\\">Load data</button>\");\n"
        "}).listen(5173, '127.0.0.1', () => console.log('Local: http://localhost:5173/'));\n"),
    # pytest only in optional-dependencies.test, no lock, setuptools
    "py/pyproject.toml": (
        '[build-system]\nrequires = ["setuptools>=61"]\nbuild-backend = "setuptools.build_meta"\n\n'
        '[project]\nname = "toyweb"\nversion = "0.1.0"\ndependencies = []\n\n'
        '[project.optional-dependencies]\ntest = ["pytest"]\n\n'
        '[tool.setuptools]\npackages = ["toyweb"]\n'),
    "py/toyweb/__init__.py": "",
    "py/tests/test_ok.py": "def test_ok():\n    assert 1 + 1 == 2\n",
    # a listener only on ::1 that prints localhost; a CLI that exits 0; a worker with no port
    "v6/package.json": '{"name":"v6","private":true,"scripts":{"start":"node v.js"}}',
    "v6/v.js": (
        "require('http').createServer((req, res) => {\n"
        "  res.setHeader('content-type', 'text/html');\n"
        f"  res.end(\"{PAGE.format(title='v6', label='Six')}\");\n"
        "}).listen(4321, '::1', () => console.log('ready on http://localhost:4321/'));\n"),
    "cli/package.json": '{"name":"cli","private":true,"scripts":{"start":"node -e \\"console.log(\'done\')\\""}}',
    "worker/package.json": ('{"name":"worker","private":true,"scripts":{"start":"node -e \\"setInterval(() => '
                            'console.log(\'tick\'), 1000)\\""}}'),
    # tkinter that opens only an error message box
    "tk/main.py": ("import tkinter as tk\nfrom tkinter import messagebox\nroot = tk.Tk()\nroot.withdraw()\n"
                   "messagebox.showerror('Errore', 'configurazione mancante: impossibile avviare')\n"),
}


def npm(root: str) -> dict:
    return {"root": root, "mode": "start", "runner": "npm", "argv": ["npm", "run", "start"],
            "declared_in": f"{root}/package.json#scripts.start", "port": None, "needs_build": False}


def python_start(root: str, argv: list[str], declared_in: str, port=None, surface=None) -> dict:
    return {"root": root, "mode": "start", "runner": "python", "argv": argv, "declared_in": declared_in,
            "port": port, "needs_build": False, **({"surface": surface} if surface else {})}


def write(project: Path, contents: dict) -> Path:
    for rel, text in contents.items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8", newline="\n")
    return project


def tail(path: Path, size: int = 1500) -> str:
    return path.read_text(encoding="utf-8", errors="replace")[-size:] if path.is_file() else ""


@pytest.fixture(scope="module")
def run(tmp_path_factory):
    from daodan.core.premap import python_tests
    base = tmp_path_factory.mktemp("execution")
    project = write(base / "proj", FILES)
    # the pre-map's own reader on `py/`: the `tests` entry it writes, with its `deps`
    inventory = SimpleNamespace(files=[rel for rel in FILES if rel.startswith("py/")],
                                text=lambda rel: (project / rel).read_text(encoding="utf-8"))
    tests = python_tests.run(SimpleNamespace(inventory=inventory))["facts"]["tests"]
    record = {
        "units": [*({"root": root, "kind": "npm-package", "name": root} for root in ("r500", "web", "v6", "cli", "worker")),
                  {"root": "py", "kind": "python-project", "name": "toyweb"}],
        "starts": [
            npm("r500"), npm("web"), npm("v6"), npm("cli"), npm("worker"),
            python_start("api", ["python3", "-m", "http.server", "8000", "--bind", "127.0.0.1"], "api/x", port=8000),
            python_start("py", ["python", "-m", "http.server", "0", "--bind", "127.0.0.1"], "py/pyproject.toml"),
            python_start("tk", ["python3", "main.py"], "tk/main.py#L3", surface="desktop"),
        ],
        "tests": tests,
    }
    planned = app.plan(record, explore=True, verify=True, seeds=("/ok",), project=project)
    out = base / "runs"
    with egress.analysis(str(project), allow_all_hosts=True):
        seen = app.observe(project, planned, out)
    back = out / Path(app.OUT).name
    numbers = {one["root"]: index for index, one in enumerate(planned["apps"])}
    logs = {}
    for root, number in numbers.items():
        for name in (f"app-{number}.log", f"driver-{number}.log", f"verify-{number}-0.log"):
            if (back / name).is_file():
                logs[f"{root}:{name}"] = tail(back / name)
        if (back / f"explore-{number}.json").is_file():
            data = json.loads((back / f"explore-{number}.json").read_text(encoding="utf-8"))
            logs[f"{root}:explore"] = {"totals": data.get("totals"), "gaps": data.get("gaps")}
    return {"project": project, "record": record, "planned": planned, "seen": seen, "logs": logs, "numbers": numbers}


def row(run, root: str) -> dict:
    if run["seen"]["state"] != "ran":
        pytest.fail(f"setup: the run did not run: {run['seen']}")
    [one] = [one for one in run["seen"]["apps"] if one["root"] == root]
    return one


def gaps(run, root: str) -> list[dict]:
    path = next(one["declared_in"] for one in run["planned"]["apps"] if one["root"] == root)
    return [gap for gap in run["seen"]["gaps"] if gap.get("path") == path]


def test_real_kiri_a_server_that_answers_500_on_the_root_is_ready_and_its_healthy_page_is_explored(run):
    """`npm start` serves 500 on `/` (a backend or an external API out of reach) and a healthy page with a button on
    `/ok`, the seed. Correct: the process answers HTTP on the checked listener, so it is `ready`, and `/ok` is explored
    and its button pressed."""
    r500 = row(run, "r500")
    assert r500["state"] == "ready", (r500, gaps(run, "r500"))
    assert r500["probe"] == {"status": 500, "path": "/"}
    assert (r500.get("explored") or {}).get("pressed", 0) >= 1, (r500, gaps(run, "r500"))


def test_real_kiri_the_backend_picked_beside_a_frontend_answers_while_the_frontend_is_explored(run):
    """Two starts, `api/` (http.server on 8000) and `web/` (a Node server that forwards `/api/x` to 127.0.0.1:8000);
    the button of `web` calls `/api/x`. Correct: while `web` is explored the backend answers (`UPSTREAM 200` in the log
    of `web`), or a gap says the services do not run together."""
    web = row(run, "web")
    if web["state"] != "ready":
        pytest.fail(f"setup: web is not ready: {web}")
    log = run["logs"].get(f"web:app-{run['numbers']['web']}.log", "")
    told = [gap for gap in run["seen"]["gaps"] if "together" in json.dumps(gap) or "not running" in json.dumps(gap)]
    assert "UPSTREAM 200" in log or told, (log, run["seen"]["gaps"])


def test_real_kiri_a_test_dependency_declared_as_an_extra_is_installed_and_the_start_runs(run):
    """`py/pyproject.toml`, setuptools with no lock, pytest only in `optional-dependencies.test` (the pre-map's reader
    writes `deps.extras: ["test"]`), one passing test, the start `python -m http.server`. Correct: the test passes and
    the app is `ready`."""
    py = row(run, "py")
    verify_log = run["logs"].get(f"py:verify-{run['numbers']['py']}-0.log")
    assert [test["state"] for test in py.get("tests", ())] == ["passed"], (py, gaps(run, "py"), verify_log)
    assert py["state"] == "ready", py


def test_real_kiri_a_server_listening_on_ipv6_loopback_that_prints_localhost_is_explored(run):
    """A server that listens only on `::1:4321` and prints `http://localhost:4321/` is `ready` and explored (its button
    pressed): the browser reaches `localhost` on the address that answered the readiness check."""
    v6 = row(run, "v6")
    assert v6["state"] == "ready", (v6, gaps(run, "v6"))
    assert v6["probe"] == {"status": 200, "path": "/"}
    assert (v6.get("explored") or {}).get("pressed", 0) >= 1, (v6, gaps(run, "v6"), run["logs"].get("v6:explore"))


def test_real_kiri_a_cli_that_ends_with_code_0_is_a_completed_run_not_a_failed_start(run):
    """The command completes without a listener and keeps its exit code."""
    cli = row(run, "cli")
    kinds = [gap["kind"] for gap in gaps(run, "cli")]
    assert cli["state"] == "completed" and cli["exit"] == 0 and "app_not_started" not in kinds, (cli, gaps(run, "cli"))


def test_real_kiri_a_worker_alive_without_a_port_is_running_not_a_missing_address(run):
    """The worker is alive at the end of the wait and has no declared listener."""
    worker = row(run, "worker")
    kinds = [gap["kind"] for gap in gaps(run, "worker")]
    assert worker["state"] == "running" and "port_not_declared" not in kinds, (worker, gaps(run, "worker"))


def test_real_kiri_a_window_that_is_only_an_error_dialog_is_not_a_total_observation(run, tmp_path):
    """`python3 main.py` (tkinter) opens only `messagebox.showerror`. The real outcome of Kiri goes to `dynamic._app`
    (which writes the `work` receipt), with `app.explore` replaced by it. Correct: the receipt is not `total`: the
    window was not read, and it is an error dialog."""
    tk = row(run, "tk")
    if tk["state"] != "ready":
        pytest.fail(f"setup: the window did not open: {tk} {gaps(run, 'tk')}")
    picks = [{"kind": "starts", "root": one["root"], "runner": one["runner"], "declared_in": one["declared_in"]}
             for one in run["planned"]["apps"]]
    work: list[dict] = []
    snapshot = SimpleNamespace(store={"root": str(run["project"])}, root=run["project"])
    bus = SimpleNamespace(emit=lambda *args, **kwargs: None)
    with mock.patch.object(app, "explore", return_value={**run["seen"], "kept": 0}), \
            mock.patch("daodan.core.snapshot_store.logical_digest", return_value="digest"), \
            mock.patch("daodan.core.entry_points.read_record", return_value={}):
        dynamic._app(tmp_path / "manifest.sqlite", snapshot, bus, lambda *args: None, run["record"], picks, work=work)
    [receipt] = [one for one in work if one["root"] == "tk"]
    assert receipt["outcome"] == "partial", json.dumps([receipt, tk, gaps(run, "tk")])
    assert next(one for one in work if one["root"] == "r500")["outcome"] == "partial"


def test_a_dialog_and_a_regular_window_are_distinguished_by_the_window_manager(tmp_path):
    header = "import tkinter as tk\nfrom tkinter import messagebox\nroot = tk.Tk()\n"
    files = {"prompt/main.py": header + "root.withdraw()\nmessagebox.showinfo('Notice', 'Continue')\n",
             "ordinary/main.py": header + "root.title('Notice')\ntk.Label(root, text='Continue').pack()\nroot.mainloop()\n"}
    project = write(tmp_path / "proj", files)
    record = {"starts": [python_start(root, ["python3", "main.py"], f"{root}/main.py#L3", surface="desktop")
                         for root in ("ordinary", "prompt")]}
    plan = app.plan(record, verify=True, project=project)
    with egress.analysis(str(project), allow_all_hosts=True):
        result = app.observe(project, plan, tmp_path / "runs")
    assert len(result["apps"]) == 2 and all(row["state"] == "ready" for row in result["apps"]), result
    windows = {row["root"]: row["window"] for row in result["apps"]}
    assert windows["prompt"].get("dialog") and not windows["ordinary"].get("dialog"), windows


PY_FILES = {  # `make test` runs pytest over one green test and one red one
    "requirements.txt": "pytest\n",
    "Makefile": "test:\n\tpython -m pytest -q\n",
    "calc.py": "def add(a, b):\n    return a + b\n",
    "test_calc.py": ("from calc import add\n\n\ndef test_green():\n    assert add(1, 2) == 3\n\n\n"
                     "def test_red():\n    assert add(1, 1) == 3\n"),
}


def test_real_kiri_make_test_with_a_red_test_keeps_its_observed_sites(tmp_path):
    """The test command `make test` (an arbitrary command, a `script`); the recipe runs pytest with a green test and a
    red one, pytest exits 1, make exits 2. Correct: the run is `ran` (the tests started and recorded calls) with a
    `tests_failed` gap, so `dynamic.run` joins its sites (`state in TESTS[:3]`)."""
    from daodan.core.dynamic import python
    project = write(tmp_path / "proj", PY_FILES)
    record = {"units": [{"kind": "python-project", "root": ".", "name": "calc"}],
              "tests": [{"root": ".", "runner": "make", "argv": ["make", "test"], "declared_in": "Makefile"}]}
    plan = python.plan(record, sorted(PY_FILES), lambda rel: PY_FILES.get(rel, ""))
    with egress.analysis(str(project), allow_all_hosts=True):
        try:
            result = python.observe(project, plan, tmp_path / "observer")
        finally:
            print("network_decisions", egress.answered(str(project)), flush=True)
    seen = {"state": result["state"], "runs": result["runs"], "gaps": result["gaps"],
            "sites": len(result.get("sites") or ()),
            "log": tail(tmp_path / "observer" / Path(python.OUT).name / "tests-0.log")}
    if result["state"] != "ran" or not result.get("sites"):
        pytest.fail(f"setup: the observer recorded no call: {seen}")
    [one] = result["runs"]
    assert one["state"] in dynamic.TESTS[:3], seen
    assert one["exit_code"] == 2 and any(g["kind"] == "tests_failed" for g in result["gaps"])


UV_FILES = {  # a uv project (virtual, no dependencies) with uv.lock; its start prints the environment it runs in
    "uvapp/pyproject.toml": '[project]\nname = "uvapp"\nversion = "0.1.0"\nrequires-python = ">=3.12"\ndependencies = []\n',
    "uvapp/uv.lock": ('version = 1\nrevision = 3\nrequires-python = ">=3.12"\n\n[[package]]\nname = "uvapp"\n'
                      'version = "0.1.0"\nsource = { virtual = "." }\n'),
    "uvapp/serve.py": ("import os, sys, http.server\nassert os.environ.get('UV_FROZEN') == '1'\n"
                       "print('PREFIX', sys.prefix, flush=True)\n"
                       "v = '/daodan/state/venvs'\nprint('VENVS', sorted(os.listdir(v)) if os.path.isdir(v) else None, flush=True)\n"
                       "http.server.ThreadingHTTPServer(('127.0.0.1', 8010), http.server.SimpleHTTPRequestHandler)"
                       ".serve_forever()\n"),
}


@pytest.mark.parametrize("inherited_frozen", [False, True])
def test_real_kiri_a_uv_run_start_uses_the_prepared_environment(tmp_path, inherited_frozen):
    """`uvapp` with pyproject and uv.lock (restored by `uv sync --locked` under `/daodan/state/venvs`), the start
    `uv run python serve.py`, which prints `sys.prefix`. Correct: the start runs in the prepared environment (its
    prefix under `preparation.python.VENVS`) with a frozen lock even if the setting was already present."""
    from daodan.core.preparation import python as prepared
    project = write(tmp_path / "proj", UV_FILES)
    record = {"units": [{"kind": "python-project", "root": "uvapp", "name": "uvapp", "manifest": "uvapp/pyproject.toml"}],
              "starts": [{"root": "uvapp", "mode": "start", "runner": "uv", "argv": ["uv", "run", "python", "serve.py"],
                          "declared_in": "uvapp/pyproject.toml", "port": 8010, "needs_build": False}]}
    planned = app.plan(record, verify=True, project=project)
    if inherited_frozen:
        planned["beside"]["env"]["UV_FROZEN"] = "1"
    if not planned["apps"]:
        pytest.fail(f"setup: nothing planned: {planned['gaps']}")
    out = tmp_path / "runs"
    with egress.analysis(str(project), allow_all_hosts=True):
        try:
            seen = app.observe(project, planned, out)
        finally:
            print("network_decisions", egress.answered(str(project)), flush=True)
    text = tail(out / Path(app.OUT).name / "app-0.log", 100_000)
    prefixes = [line.split(" ", 1)[1].strip() for line in text.splitlines() if line.startswith("PREFIX ")]
    if not prefixes:
        pytest.fail(f"setup: the start printed no prefix: {seen.get('state')} {seen.get('cause')} {text[-800:]}")
    assert set(prefixes) == {prepared.venv("uvapp")}, {"prefixes": prefixes, "log": text[-800:]}
