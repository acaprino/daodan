"""The exploration of the running app: the controls of each page from Playwright's accessibility tree, each pressed
once, the functions of the project that ran between two takes of V8's precise coverage (plan task 11.3).

It starts code and a browser, so it runs only on Modal (`tests/modal_pytest.py`):

    python tests/modal_pytest.py tests/test_codebase_map_dynamic_explore.py -q
"""
from __future__ import annotations

import json
import os
import shutil
import socket
import subprocess
import sys
from pathlib import Path

import pytest
from urllib.parse import urlsplit

SCRIPTS = Path(__file__).resolve().parents[1] / "daodan/core"
sys.path.insert(0, str(Path(__file__).resolve().parent))

from daodan.core import container  # noqa: E402
from test_codebase_map_dynamic_app import closed, free_port  # noqa: E402
from test_codebase_map_dynamic_javascript import write  # noqa: E402

pytestmark = pytest.mark.skipif(not os.environ.get("MODAL_TASK_ID"), reason="a browser and code: Modal only")
PLAYWRIGHT = "1.64.1"
FIXTURE = Path(__file__).resolve().parents[1] / "tests/fixtures/benchmarks/project-model/explore-fixtures/vite-react"  # a Vite and React app

SERVER = """const http = require('http');
const fs = require('fs');
const pages = {
  '/': `<!doctype html><title>home</title><div id=value>$5.00</div>
<button>Save</button><button>Reset</button><a href="/details">Details</a><a href="https://example.com/x">Out</a>
<input aria-label="Name"><script src="/src/app.js"></script>`,
  '/details': `<!doctype html><title>details</title><button>Delete</button><a href="/">Home</a>
<script src="/src/details.js"></script>`,
};
http.createServer((req, res) => {
  if (req.url === '/api/save') { res.end('{}'); return; }
  if (req.url.startsWith('/src/')) { res.setHeader('content-type', 'text/javascript'); res.end(fs.readFileSync('.' + req.url)); return; }
  res.setHeader('content-type', 'text/html'); res.end(pages[req.url.split('?')[0]] || 'not found');
}).listen(PORT, '127.0.0.1');
"""
APP = """function validate() { return true; }
function save() { validate(); fetch('/api/save', { method: 'POST' }); }
function reset() { document.getElementById('value').textContent = '$0.00'; }
function tick() { document.title = 'home ' + Date.now(); }
for (const [label, handler] of [['Save', save], ['Reset', reset]])
  [...document.querySelectorAll('button')].find(b => b.textContent === label).addEventListener('click', handler);
setInterval(tick, 100);
"""
DETAILS = """function remove() { document.body.append('gone'); }
document.querySelector('button').addEventListener('click', remove);
"""


@pytest.fixture(scope="module")
def browser() -> Path:
    """Playwright's own client and its headless shell, from npm and its CDN: what the preparation installs. Once per
    machine, whatever the workers (`-n`): they share apt, and two installs at once lock each other out."""
    baked = Path("/opt/playwright/node_modules/playwright-core")  # the Modal test image carries it (`modal_pytest.py`)
    if baked.is_dir():
        return baked
    import fcntl
    import tempfile
    tools = Path(tempfile.gettempdir()) / "daodan-playwright-tools"
    tools.mkdir(exist_ok=True)
    with open(tools / ".lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if not (tools / ".done").exists():
            subprocess.run([shutil.which("npm"), "install", "--prefix", str(tools), "--ignore-scripts", "--no-audit",
                            "--no-fund", f"playwright-core@{PLAYWRIGHT}"], check=True, capture_output=True, timeout=600)
            done = subprocess.run(["node", str(tools / "node_modules/playwright-core/cli.js"), "install", "--with-deps",
                                   "--only-shell", "chromium"], capture_output=True, text=True, timeout=900)
            assert done.returncode == 0, (done.stdout + done.stderr)[-2500:]  # the install says why it failed
            (tools / ".done").write_text("ok", encoding="utf-8")
    return tools / "node_modules/playwright-core"


def beside(driver: str) -> str:
    """The driver's text for a copy kept elsewhere: what it requires beside itself, by its full path."""
    for name in ("app.cjs", "login_wall.cjs"):
        driver = driver.replace(f"require('./{name}')", f"require({json.dumps(str(SCRIPTS / 'dynamic' / name))})")
    return driver


def _keys(item) -> set:
    """Every key of a record, at any depth."""
    parts = item.values() if isinstance(item, dict) else item if isinstance(item, list) else ()
    return set(item if isinstance(item, dict) else ()).union(*map(_keys, parts))


def explore(tmp_path, browser: Path, files: dict, seeds=(), port: int | None = None, spoil: dict | None = None,
            env: dict | None = None) -> dict:
    """The driver on `files`; `spoil` replaces text of the driver (a limit) in a copy of it, for a test of that limit."""
    port = port or free_port()
    project = write(tmp_path / "proj", {**files, "server.js": files.get("server.js", SERVER).replace("PORT", str(port))})
    out = tmp_path / "out"
    out.mkdir()
    driver = SCRIPTS / "dynamic/explore.cjs"
    if spoil:
        text = driver.read_text(encoding="utf-8")
        for old, new in spoil.items():
            assert old in text, old
            text = text.replace(old, new)
        driver = tmp_path / "explore-spoiled.cjs"
        driver.write_text(beside(text), encoding="utf-8")
    done = subprocess.run(["node", str(driver), str(out), "0", str(project), str(port), "30",
                           "node server.js", json.dumps(list(seeds))], capture_output=True, text=True, timeout=300,
                          env={**os.environ, "DAODAN_PLAYWRIGHT": str(browser), **(env or {})})
    assert done.returncode == 0, done.stderr[-1500:]
    assert closed(port)
    found = json.loads((out / "explore-0.json").read_text(encoding="utf-8"))
    # the host's mask keeps whole only the keys it knows as the driver's: a short private value ruins any other
    # (a failed request is counted under Chromium's name of its error)
    unknown = {key for key in _keys(found) - container._driver_names("explore-0.json") if not key.startswith("net::")}
    assert not unknown
    return found


def controls(found: dict, url_path: str) -> dict:
    [page] = [item for item in found["pages"] if item["url"].endswith(url_path)]
    return {(c["role"], c["name"]): c for c in page["controls"]}


def names(control: dict) -> set[str]:
    return {call["name"] for call in control.get("calls", [])}


APP_FILES = {"src/app.js": APP, "src/details.js": DETAILS}


@pytest.mark.parametrize("case", ["external", "redirect", "local", "file"])
def test_auxiliary_reads_stay_on_the_app_origin(tmp_path, browser, case):
    """Two private listeners. A script's source map cannot grant the second one a visit."""
    program = r"""
    const http = require('node:http'), fs = require('node:fs'), { pathToFileURL } = require('node:url');
    const { request } = require(process.env.DAODAN_PLAYWRIGHT);
    const { scriptReader } = require(process.argv[1]);
    const mode = process.argv[2], file = process.argv[3];
    const serve = handler => new Promise(ok => {
      const server = http.createServer(handler).listen(0, '127.0.0.1', () => ok(server));
    });
    const origin = server => 'http://127.0.0.1:' + server.address().port;
    (async () => {
      const hits = [], side = [];
      const other = await serve((req, res) => { side.push(req.url); res.end(fs.readFileSync(file)); });
      const target = origin(other) + '/other.map';
      const source = await serve((req, res) => {
        hits.push(req.url);
        const refs = { external: target, redirect: '/jump', local: '/index.map', file: pathToFileURL(file).href };
        if (req.url === '/app.js') return res.end('function f() {}\n//# sourceMappingURL=' + refs[mode]);
        if (req.url === '/jump') return res.writeHead(302, { Location: target }).end();
        res.end(fs.readFileSync(file));
      });
      const api = await request.newContext();
      try {
        const read = scriptReader(api, origin(source));
        const url = origin(source) + '/app.js';
        const [a, b] = await Promise.all([read(url), read(url)]);
        console.log(JSON.stringify({ hits, side, same: a === b, source: !!a.text, mapped: !!a.map }));
      } finally { await api.dispose(); source.close(); other.close(); }
    })().catch(error => { console.error(error); process.exit(1); });
    """
    file = tmp_path / "toy.map"
    file.write_text(json.dumps({"version": 3, "sources": ["a.js"], "names": [], "mappings": "AAAA"}))
    result = subprocess.run(["node", "-e", program, str(SCRIPTS / "dynamic/explore.cjs"), case, str(file)],
                            env={**os.environ, "DAODAN_PLAYWRIGHT": str(browser)}, check=True,
                            capture_output=True, text=True, timeout=30)
    expected = {"local": ["/index.map"], "redirect": ["/jump"]}.get(case, [])
    assert json.loads(result.stdout) == {"hits": ["/app.js", *expected], "side": [], "same": True,
                                         "source": True, "mapped": case == "local"}


def test_script_origin_includes_the_whole_host_and_effective_port(browser):
    program = """
    const assert = require('node:assert/strict');
    const { scriptReader } = require(process.argv[1]);
    const calls = [];
    const api = { get: async (url, opts) => {
      calls.push([url, opts]);
      return { ok: () => true, text: async () => 'ok' };
    }};
    (async () => {
      const read = scriptReader(api, 'http://localhost:300');
      for (const address of ['http://localhost:3000/app.js', 'http://localhost:300@other.test/',
        'http://user:pass@localhost:300/', 'http://127.0.0.1:300/', 'https://localhost:300/',
        'blob:http://localhost:300/id', 'not an address']) assert.equal((await read(address)).text, '');
      const own = 'http://localhost:300/ok.js';
      assert.equal((await read(own)).text, 'ok');
      const standard = scriptReader(api, 'http://localhost');
      const explicit = 'http://localhost:80/file.js';
      assert.equal((await standard(explicit)).text, 'ok');
      assert.deepEqual(calls, [[own, {maxRedirects: 0}], [explicit, {maxRedirects: 0}]]);
    })().catch(e => { console.error(e); process.exit(1); });
    """
    subprocess.run(["node", "-e", program, str(SCRIPTS / "dynamic/explore.cjs")],
                   env={**os.environ, "DAODAN_PLAYWRIGHT": str(browser)}, check=True, timeout=30)


def test_pilot_closes_on_context_setup_output_and_disposal_errors(tmp_path, browser):
    program = """
    const assert = require('node:assert/strict');
    const pw = require(process.env.DAODAN_PLAYWRIGHT);
    const { explore } = require(process.argv[1]);
    (async () => {
      for (const stage of ['setup', 'output', 'dispose']) {
        const events = [];
        pw.request.newContext = async () => {
          if (stage === 'setup') throw new Error('setup');
          return { dispose: async () => {
            events.push('dispose');
            if (stage === 'dispose') throw new Error('dispose');
          } };
        };
        const pilot = { visit: async () => { throw new Error('interrupted'); }, left: () => [],
          close: async () => events.push('close') };
        const out = process.argv[2] + (stage === 'output' ? '/absent' : '');
        await assert.rejects(explore({address:'http://localhost:3000/'}, out, 'test', [], pilot, null),
          stage === 'output' ? /ENOENT/ : new RegExp(stage));
        assert.deepEqual(events, stage === 'setup' ? ['close'] : ['dispose', 'close']);
      }
    })();
    """
    subprocess.run(["node", "-e", program, str(SCRIPTS / "dynamic/explore.cjs"), str(tmp_path)],
                   env={**os.environ, "DAODAN_PLAYWRIGHT": str(browser)}, check=True, timeout=30)


def test_the_handler_of_a_page_already_loaded_when_it_is_visited_is_found_too(tmp_path, browser):
    """A pilot's window (Electron's) has loaded its page before the debugger is enabled: the scripts it already parsed are
    said once, as the debugger is enabled."""
    port = free_port()
    project = write(tmp_path / "proj", {**APP_FILES, "server.js": SERVER.replace("PORT", str(port))})
    out = tmp_path / "out"
    out.mkdir()
    harness = tmp_path / "harness.cjs"
    harness.write_text("""
const { chromium } = require(process.env.DAODAN_PLAYWRIGHT);
const [driver, app, project, out, port] = process.argv.slice(2);
const { explore } = require(driver), { startApp, waitReady, stopApp } = require(app);
(async () => {
  const served = startApp(project, 'node server.js'), ready = await waitReady(served, Number(port), 30);
  const browser = await chromium.launch({ headless: true, args: ['--no-sandbox', '--disable-dev-shm-usage'] });
  await explore(ready, out, '0', [], { first: ready.address, left: () => [], close: () => browser.close(),
    visit: async () => {
      const context = await browser.newContext(), page = await context.newPage();
      await page.goto(ready.address, { waitUntil: 'load' });
      return { context, page, close: () => context.close() };
    } });
  await stopApp(served, Number(port));
})().then(() => process.exit(0), error => { console.error(error); process.exit(1); });
""", encoding="utf-8")
    done = subprocess.run(["node", str(harness), str(SCRIPTS / "dynamic/explore.cjs"), str(SCRIPTS / "dynamic/app.cjs"),
                           str(project), str(out), str(port)], capture_output=True, text=True, timeout=300,
                          env={**os.environ, "DAODAN_PLAYWRIGHT": str(browser)})
    assert done.returncode == 0, done.stderr[-1500:]
    found = controls(json.loads((out / "explore-0.json").read_text(encoding="utf-8")), "/")
    assert found["button", "Save"]["handler"]["name"] == "save"
    assert found["button", "Reset"]["handler"]["name"] == "reset"


def test_a_page_of_a_file_is_its_own_origin_and_its_script_is_the_project_s_own_file(tmp_path, browser):
    """An Electron window shows a file (`file://`), which is no HTTP origin: its pages are told apart by their path, and a
    script with no source map is read where it lies, since it is the project's file."""
    probe = tmp_path / "probe.cjs"
    (tmp_path / "a.js").write_text("const one = 1;\nfunction greet() {}\n", encoding="utf-8")
    probe.write_text("const e = require(%s);\n"
                     "const o = e.originOf('file:///work/index.html');\n"
                     "console.log(JSON.stringify([o, e.where('file:///work/index.html?a=1#x', o), e.where('https://example.com/', o),"
                     " e.originOf('http://localhost:3000/a'), e.where('/b?c=1', 'http://localhost:3000'),"
                     " e.originOf('app://bundle/index.html')]));\n"
                     "e.scriptReader(null, o)(%s).then(r => console.log(r.text.split('\\n').length, r.file));\n"
                     % (json.dumps(str(SCRIPTS / "dynamic/explore.cjs")), json.dumps((tmp_path / "a.js").as_uri())),
                     encoding="utf-8")
    done = subprocess.run(["node", str(probe)], capture_output=True, text=True, timeout=60,
                          env={**os.environ, "DAODAN_PLAYWRIGHT": str(browser)})
    first, second = done.stdout.splitlines() or ["", ""]
    assert json.loads(first) == ["file://", "file:///work/index.html?a=1", None, "http://localhost:3000",
                                 "http://localhost:3000/b?c=1", "app://bundle"], done.stderr[-800:]
    assert second == "3 true"


def digest(found: dict) -> dict:
    """What each press found, whatever order the presses ran in: its state, handler, functions and requests."""
    return {(urlsplit(page["url"]).path, c["role"], c["name"]): (c["state"], (c.get("handler") or {}).get("name"), sorted(names(c)),
                                                   [request["url"].rpartition("/")[2] for request in c.get("requests", [])])
            for page in found["pages"] for c in page["controls"]}


def test_the_presses_of_a_page_run_in_several_tabs_and_find_what_one_tab_finds(tmp_path, browser):
    """Each press is from a first visit, in a context of its own, so they are independent: the tabs change the time, not the answer."""
    (tmp_path / "one").mkdir()
    (tmp_path / "several").mkdir()
    one = explore(tmp_path / "one", browser, APP_FILES, spoil={"workers: 4,": "workers: 1,"})
    several = explore(tmp_path / "several", browser, APP_FILES)
    assert (one["limits"]["workers"], several["limits"]["workers"]) == (1, 4)
    assert len(digest(one)) >= 6 and digest(several) == digest(one)
    assert [c["name"] for c in several["pages"][0]["controls"]] == [c["name"] for c in one["pages"][0]["controls"]]  # the worklist's order


def test_each_control_is_pressed_once_and_the_functions_that_ran_are_its_own(tmp_path, browser):
    found = explore(tmp_path, browser, APP_FILES)
    here = controls(found, f"{found['origin'].rpartition(':')[2]}/")
    save, reset = here[("button", "Save")], here[("button", "Reset")]
    assert save["state"] == reset["state"] == "pressed"
    assert {"save", "validate"} <= names(save) and "reset" not in names(save)
    assert "reset" in names(reset) and not {"save", "validate"} & names(reset)
    assert [(r["method"], r["url"].rpartition("/")[2]) for r in save["requests"]] == [("POST", "save")]
    assert "tick" not in {name for control in here.values() for name in names(control)}


def test_a_link_leads_to_a_page_that_is_explored_too_and_others_are_declared_not_pressed(tmp_path, browser):
    found = explore(tmp_path, browser, APP_FILES)
    here = controls(found, f"{found['origin'].rpartition(':')[2]}/")
    assert here[("link", "Details")]["state"] == "pressed" and here[("link", "Details")]["navigated"].endswith("/details")
    assert (here[("link", "Out")]["state"], here[("link", "Out")]["reason"]) == ("skipped", "leaves_the_app")
    assert (here[("textbox", "Name")]["state"], here[("textbox", "Name")]["reason"]) == ("skipped", "needs_value")
    assert found["totals"]["pages"] == 2
    assert "remove" in names(controls(found, "/details")[("button", "Delete")])
    assert any("login" in item for item in found["limits"]["declared"])


def test_a_seed_is_opened_even_where_no_link_leads(tmp_path, browser):
    pages = {**APP_FILES, "server.js": SERVER.replace("'/details':", "'/hidden': `<button>Hidden</button>`,\n  '/details':")}
    found = explore(tmp_path, browser, pages, seeds=["/hidden"])
    assert any(item["url"].endswith("/hidden") for item in found["pages"])


def test_scripts_with_no_source_map_are_a_gap_not_a_silence(tmp_path, browser):
    found = explore(tmp_path, browser, APP_FILES)
    assert "calls_unmapped" in {gap["kind"] for gap in found["gaps"]}


def test_the_caps_are_declared_when_they_stop_the_exploration(tmp_path, browser):
    many = "".join(f"<button>B{n}</button>" for n in range(4))
    pages = {**APP_FILES, "server.js": SERVER.replace("<button>Save</button>", many + "<button>Save</button>")}
    spoiled = Path(SCRIPTS / "dynamic/explore.cjs").read_text(encoding="utf-8").replace("presses: 300", "presses: 2")
    probe = tmp_path / "explore-capped.cjs"
    probe.write_text(beside(spoiled),
                     encoding="utf-8")
    port = free_port()
    project = write(tmp_path / "proj", {**pages, "server.js": pages["server.js"].replace("PORT", str(port))})
    out = tmp_path / "out"
    out.mkdir()
    done = subprocess.run(["node", str(probe), str(out), "0", str(project), str(port), "30", "node server.js"],
                          capture_output=True, text=True, timeout=300, env={**os.environ, "DAODAN_PLAYWRIGHT": str(browser)})
    assert done.returncode == 0, done.stderr[-1500:]
    found = json.loads((out / "explore-0.json").read_text(encoding="utf-8"))
    assert found["totals"]["pressed"] == 2 and any(
        gap["kind"] == "explore_cap" and "presses" in gap["caps"] for gap in found["gaps"])
    assert any(c.get("reason") == "cap" for item in found["pages"] for c in item["controls"])


VITE = {str(p.relative_to(FIXTURE)).replace("\\", "/"): p.read_text(encoding="utf-8") for p in sorted(FIXTURE.rglob("*")) if p.is_file()}


def test_a_vite_apps_functions_are_named_by_the_file_and_line_its_source_map_says(tmp_path, browser):
    """The calls come back as the project's own TypeScript, through the source map Vite serves inline."""
    project = write(tmp_path / "proj", VITE)
    subprocess.run([shutil.which("npm"), "install", "--ignore-scripts", "--no-audit", "--no-fund"], cwd=project,
                   check=True, capture_output=True, timeout=600)
    out = tmp_path / "out"
    out.mkdir()
    done = subprocess.run(["node", str(SCRIPTS / "dynamic/explore.cjs"), str(out), "0", str(project), "-", "60",
                           "npm run dev"], capture_output=True, text=True, timeout=400,
                          env={**os.environ, "DAODAN_PLAYWRIGHT": str(browser)})
    assert done.returncode == 0, done.stderr[-1500:]
    found = json.loads((out / "explore-0.json").read_text(encoding="utf-8"))
    [page] = found["pages"]
    save = next(c for c in page["controls"] if c["name"] == "Save")
    reset = next(c for c in page["controls"] if c["name"] == "Reset")
    assert all(call["source"].endswith("src/lib/actions.ts") for call in save["calls"] if call["name"] in ("save", "validate"))
    where = {(call["name"], call["source"].rpartition("/")[2], call["line"]) for call in save["calls"]}
    assert {("save", "actions.ts", 5), ("validate", "actions.ts", 1)} <= where
    assert ("reset", "actions.ts", 9) in {(c["name"], c["source"].rpartition("/")[2], c["line"]) for c in reset["calls"]}
    assert "save" not in {call["name"] for call in reset["calls"]}
    assert "calls_unmapped" not in {gap["kind"] for gap in found["gaps"]}


def test_navigation_keeps_the_response_status_on_the_page_that_failed(tmp_path, browser):
    broken = SERVER.replace("if (req.url === '/api/save')",
                            "if (req.url === '/details') res.statusCode = 500; if (req.url === '/api/save')")
    found = explore(tmp_path, browser, {**APP_FILES, "server.js": broken}, seeds=["/details"])
    statuses = {p["url"].rsplit("/", 1)[-1]: p.get("status") for p in found["pages"]}
    assert statuses[""] == 200 and statuses["details"] == 500
    assert any(g["kind"] == "explore_page_failed" and "HTTP 500" in g["detail"] for g in found["gaps"])


def test_a_page_with_no_control_is_a_gap_with_its_error_and_what_it_shows(tmp_path, browser):
    """A page that renders nothing to press says why: its first error and the start of its accessibility tree."""
    broken = SERVER.replace("'/details':", "'/broken': `<!doctype html><title>blank</title><p>loading</p>"
                                           "<script>throw new Error('boom: missing configuration')</script>`,\n  '/details':")
    found = explore(tmp_path, browser, {**APP_FILES, "server.js": broken}, seeds=["/broken"])
    [gap] = [gap for gap in found["gaps"] if gap["kind"] == "page_without_controls"]
    assert gap["path"].endswith("/broken") and "boom: missing configuration" in gap["detail"] and "loading" in gap["detail"]


def test_a_control_something_covers_fails_with_what_covers_it(tmp_path, browser):
    """A cookie banner or a modal over the page: the failure names the element that takes the click."""
    covered = SERVER.replace("'/details':", "'/covered': `<!doctype html><button>Under</button>"
                             "<div id=banner style=\"position:fixed;inset:0;background:#fff\">cookies</div>`,\n  '/details':")
    found = explore(tmp_path, browser, {**APP_FILES, "server.js": covered}, seeds=["/covered"])
    under = controls(found, "/covered")[("button", "Under")]
    assert under["state"] == "failed" and "intercepts pointer events" in under["reason"] and "banner" in under["reason"]


def test_a_control_a_page_shows_late_is_waited_for_and_found_again_after_each_reload(tmp_path, browser):
    """A login screen drawn once the auth state answers: the controls are read when they are there, not at the load."""
    late = SERVER.replace("'/details':", "'/late': `<!doctype html><title>late</title><script>setTimeout(() => {"
                          "const a = document.createElement('button'); a.textContent = 'First'; document.body.append(a);"
                          "const b = document.createElement('button'); b.textContent = 'Second'; document.body.append(b);"
                          "a.addEventListener('click', () => fetch('/api/save')); }, 1100)</script>`,\n  '/details':")
    found = explore(tmp_path, browser, {**APP_FILES, "server.js": late}, seeds=["/late"])
    shown = controls(found, "/late")
    assert [shown[("button", name)]["state"] for name in ("First", "Second")] == ["pressed", "pressed"]
    assert shown[("button", "First")]["requests"]


def test_each_press_starts_from_a_first_visit_so_what_the_app_remembers_does_not_change_the_next_control(tmp_path, browser):
    """A page that draws its intro only until it has been seen (an onboarding, a cookie notice kept in storage)."""
    once = SERVER.replace("'/details':", "'/once': `<!doctype html><title>once</title><body><script>"
                          "if (!localStorage.getItem('seen')) { localStorage.setItem('seen', '1');"
                          "const b = document.createElement('button'); b.textContent = 'Intro'; document.body.append(b);"
                          "b.addEventListener('click', () => fetch('/api/save')); } else { document.body.append('welcome back'); }"
                          "</script>`,\n  '/details':")
    found = explore(tmp_path, browser, {**APP_FILES, "server.js": once}, seeds=["/once"])
    shown = controls(found, "/once")
    assert ("button", "Intro") in shown, (shown, found["gaps"])
    assert shown[("button", "Intro")]["state"] == "pressed" and shown[("button", "Intro")]["requests"]


# --- the handler a click called: the first function of the project the event reaches (CDP's own breakpoint) --------

def test_the_handler_of_a_click_is_the_first_project_function_the_event_reaches(tmp_path, browser):
    """`DOMDebugger.setEventListenerBreakpoint("click")` with the dependencies in `Debugger.setBlackboxPatterns`: the
    pause is in the handler, not in what it calls, nor in what ran because the state changed."""
    found = explore(tmp_path, browser, APP_FILES)
    here = controls(found, f"{found['origin'].rpartition(':')[2]}/")
    save, reset = here[("button", "Save")], here[("button", "Reset")]
    assert "handler" in save, json.dumps({k: v for k, v in save.items() if k != "calls"})
    assert (save["handler"]["name"], save["handler"]["url"]) == ("save", "/src/app.js")
    assert save["handler"]["start"] == {"line": 2, "column": 13}  # `function save() {`: the line of the function and the column of its parameters, where V8 says it begins
    assert reset["handler"]["name"] == "reset"
    assert "handler" not in here[("link", "Out")]  # not pressed: no handler


def test_the_start_of_the_handler_is_where_the_function_begins_not_where_the_pause_is(tmp_path, browser):
    """The pause is at the handler's first statement, a line below its start: the start tells the handler from a callback
    that statement holds."""
    nest = SERVER.replace("'/details':", "'/nest': `<!doctype html><title>nest</title><button id=t>Toggle</button>"
                          "<script src=/src/nest.js></script>`,\n  '/details':")
    files = {**APP_FILES, "server.js": nest, "src/nest.js": "document.getElementById('t').addEventListener('click', () => {\n  [1].map(o => o);\n});\n"}
    handler = controls(explore(tmp_path, browser, files, seeds=["/nest"]), "/nest")[("button", "Toggle")]["handler"]
    assert (handler["line"], handler["start"]) == (2, {"line": 1, "column": 55}), handler


def test_a_react_handler_is_the_function_written_in_the_component_not_reacts_own_dispatch(tmp_path, browser):
    project = write(tmp_path / "proj", VITE)
    subprocess.run([shutil.which("npm"), "install", "--ignore-scripts", "--no-audit", "--no-fund"], cwd=project,
                   check=True, capture_output=True, timeout=600)
    out = tmp_path / "out"
    out.mkdir()
    done = subprocess.run(["node", str(SCRIPTS / "dynamic/explore.cjs"), str(out), "0", str(project), "-", "60",
                           "npm run dev"], capture_output=True, text=True, timeout=400,
                          env={**os.environ, "DAODAN_PLAYWRIGHT": str(browser)})
    assert done.returncode == 0, done.stderr[-1500:]
    [page] = json.loads((out / "explore-0.json").read_text(encoding="utf-8"))["pages"]
    lines = VITE["src/App.tsx"].split("\n")
    wanted = {name: next(i + 1 for i, text in enumerate(lines) if call in text)
              for name, call in (("Save", "setTotal(save(total))"), ("Reset", "setTotal(reset())"))}
    for name, line in wanted.items():
        handler = next(c for c in page["controls"] if c["name"] == name)["handler"]
        assert handler["source"].endswith("src/App.tsx") and handler["line"] == line, (name, handler)
        assert handler["start"] == {"line": line, "column": lines[line - 1].index("() =>")}, (name, handler)


# --- a button in a form: its fields are filled with what their type accepts, and the submit is the event pressed ----

LOGIN = ("function login() { fetch('/api/login', { method: 'POST' }); }\n"
         "document.querySelector('form').addEventListener('submit', event => { event.preventDefault(); login(); });\n")


def form_page(fields: str) -> str:
    return SERVER.replace("'/details':", "'/form': `<!doctype html><title>form</title><form>" + fields +
                          "<button type=submit>Log in</button></form><script src=/src/form.js></script>`,\n  '/details':")


def test_a_button_in_a_form_fills_the_fields_with_what_their_type_accepts_and_reaches_the_submit_handler(tmp_path, browser):
    """No click listener: the pause is the `submit` event's. The fields are filled by the types of HTML; nothing is invented."""
    page = form_page("<input type=email aria-label=Email required><input type=password aria-label=Password required minlength=6>"
                     "<select aria-label=Plan><option value=''>-</option><option value=pro>Pro</option></select>")
    found = explore(tmp_path, browser, {**APP_FILES, "server.js": page, "src/form.js": LOGIN}, seeds=["/form"])
    button = controls(found, "/form")[("button", "Log in")]
    assert button["state"] == "pressed" and [field["type"] for field in button["filled"]] == ["email", "password", "select-one"]
    assert button["invalid"] == [] and [request["url"].rpartition("/")[2] for request in button["requests"]] == ["login"]
    assert button["handler"]["url"] == "/src/form.js" and "login" in names(button)


def test_a_field_whose_constraint_the_value_of_its_type_cannot_meet_is_said_and_nothing_is_submitted(tmp_path, browser):
    page = form_page("<input type=text aria-label=Code required pattern='[0-9]{4}'>")
    found = explore(tmp_path, browser, {**APP_FILES, "server.js": page, "src/form.js": LOGIN}, seeds=["/form"])
    button = controls(found, "/form")[("button", "Log in")]
    assert button["state"] == "pressed" and [field["name"] for field in button["invalid"]] == ["Code"]
    assert button["invalid"][0]["message"] and button["requests"] == [] and "handler" not in button  # the browser refused


def test_a_control_a_submit_reveals_is_found_again_because_the_replay_fills_the_form_too(tmp_path, browser):
    """The press that showed it was of a filled form (the browser refuses an empty one), so the replay fills it as well."""
    page = form_page("<input type=email aria-label=Email required>").replace(
        "<script src=/src/form.js></script>", "<script src=/src/banner.js></script>")
    banner = ("document.querySelector('form').addEventListener('submit', event => { event.preventDefault();"
              " const b = document.createElement('button'); b.textContent = 'Dismiss'; document.body.append(b); });" + chr(10))
    found = explore(tmp_path, browser, {**APP_FILES, "server.js": page, "src/banner.js": banner}, seeds=["/form"])
    [dismiss] = controls(found, "/form")[("button", "Log in")]["revealed"]
    assert (dismiss["name"], dismiss["state"]) == ("Dismiss", "pressed"), dismiss


def test_the_checkbox_that_is_pressed_is_not_ticked_first_so_the_press_ticks_it(tmp_path, browser):
    """The fields are filled, never the control about to be pressed: a box ticked by the fill would be unticked by the click."""
    page = form_page("<input type=checkbox aria-label=Agree><input type=text aria-label=Name>")
    script = ("document.querySelector('input[type=checkbox]').addEventListener('change', event =>"
              " fetch('/api/agree/' + event.target.checked));" + chr(10))
    found = explore(tmp_path, browser, {**APP_FILES, "server.js": page, "src/form.js": script}, seeds=["/form"])
    agree = controls(found, "/form")[("checkbox", "Agree")]
    assert agree["state"] == "pressed" and [request["path"] for request in agree["requests"]] == ["/api/agree/true"]
    assert [field["type"] for field in agree["filled"]] == ["text"]  # the box is not one of the fields it filled


def test_a_button_outside_a_form_fills_nothing(tmp_path, browser):
    found = explore(tmp_path, browser, APP_FILES)
    here = controls(found, f"{found['origin'].rpartition(':')[2]}/")
    assert "filled" not in here[("button", "Save")] and "invalid" not in here[("button", "Save")]


# --- the controls a press reveals --------------------------------------------------------------------------------

def test_controls_a_press_reveals_are_read_and_pressed_from_the_state_that_shows_them(tmp_path, browser):
    """A menu that draws its items once opened: read again after the press, each item pressed after the press that
    opens it (a page loaded again would not show them)."""
    menu = SERVER.replace("'/details':", "'/menu': `<!doctype html><title>menu</title><body><button id=m>Menu</button><script>"
                          "document.getElementById('m').addEventListener('click', () => {"
                          "const box = document.createElement('div'); box.setAttribute('role', 'menu');"
                          "for (const name of ['Settings', 'Logout']) { const b = document.createElement('button');"
                          " b.textContent = name; box.append(b);"
                          " if (name === 'Settings') b.addEventListener('click', function settings() { fetch('/api/save'); }); }"
                          "document.body.append(box); }, { once: true });</script>`,\n  '/details':")
    found = explore(tmp_path, browser, {**APP_FILES, "server.js": menu}, seeds=["/menu"])
    shown = controls(found, "/menu")
    opener = shown[("button", "Menu")]
    assert [(c["name"], c["state"]) for c in opener["revealed"]] == [("Settings", "pressed"), ("Logout", "pressed")]
    settings = opener["revealed"][0]
    assert settings["opened_by"] == ["Menu"] and settings["handler"]["name"] == "settings" and settings["requests"]
    assert ("button", "Settings") not in shown  # not in the first state of the page: only under the control that opens it
    assert "revealed" not in opener["revealed"][1]


def test_a_page_that_draws_itself_in_steps_does_not_make_its_own_controls_revealed(tmp_path, browser):
    """Controls drawn 600 ms and 1200 ms after the load belong to the page's state, not to the press that came after."""
    slow = SERVER.replace("'/details':", "'/slow': `<!doctype html><title>slow</title><body><button>First</button><script>"
                          "for (const [name, ms] of [['Second', 600], ['Third', 1200]]) setTimeout(() => {"
                          "const b = document.createElement('button'); b.textContent = name; document.body.append(b); }, ms);"
                          "document.querySelector('button').addEventListener('click', () => fetch('/api/save'));</script>`,\n  '/details':")
    found = explore(tmp_path, browser, {**APP_FILES, "server.js": slow}, seeds=["/slow"])
    shown = controls(found, "/slow")
    assert sorted(name for _, name in shown) == ["First", "Second", "Third"]
    assert not any(c.get("revealed") for c in shown.values())


def test_a_link_does_not_open_anything_it_navigates_or_scrolls(tmp_path, browser):
    """What a link's press adds to a page (a section drawn as it scrolls into view) is the page's, not a menu's."""
    link = SERVER.replace("'/details':", "'/link': `<!doctype html><title>link</title><body><a href=\"#x\">Go</a><script>"
                          "document.querySelector('a').addEventListener('click', () => {"
                          "const b = document.createElement('button'); b.textContent = 'Added'; document.body.append(b); });"
                          "</script>`,\n  '/details':")
    found = explore(tmp_path, browser, {**APP_FILES, "server.js": link}, seeds=["/link"])
    assert not controls(found, "/link")[("link", "Go")].get("revealed")


def test_the_controls_a_press_reveals_have_a_budget_of_their_own(tmp_path, browser):
    """Past it they are skipped with their cause, and the page's own controls are not starved for it."""
    many = SERVER.replace("'/details':", "'/many': `<!doctype html><title>many</title><body><button id=m>Open</button><script>"
                          "document.getElementById('m').addEventListener('click', () => {"
                          "for (const name of ['One', 'Two', 'Three']) { const b = document.createElement('button');"
                          " b.textContent = name; document.body.append(b); } }, { once: true });</script>`,\n  '/details':")
    spoiled = Path(SCRIPTS / "dynamic/explore.cjs").read_text(encoding="utf-8").replace("revealedPresses: 100", "revealedPresses: 1")
    probe = tmp_path / "explore-budget.cjs"
    probe.write_text(beside(spoiled),
                     encoding="utf-8")
    port = free_port()
    project = write(tmp_path / "proj", {**APP_FILES, "server.js": many.replace("PORT", str(port))})
    out = tmp_path / "out"
    out.mkdir()
    done = subprocess.run(["node", str(probe), str(out), "0", str(project), str(port), "30", "node server.js", '["/many"]'],
                          capture_output=True, text=True, timeout=300, env={**os.environ, "DAODAN_PLAYWRIGHT": str(browser)})
    assert done.returncode == 0, done.stderr[-1500:]
    found = json.loads((out / "explore-0.json").read_text(encoding="utf-8"))
    revealed = controls(found, "/many")[("button", "Open")]["revealed"]
    assert [c["state"] for c in revealed] == ["pressed", "skipped", "skipped"] and revealed[1]["reason"] == "cap"
    assert any(gap["kind"] == "explore_cap" and "revealed" in gap["caps"] for gap in found["gaps"])


def test_a_press_that_reveals_more_than_the_cap_per_press_says_so_in_a_gap(tmp_path, browser):
    """The controls past the cap are not looked at: they are a gap that names the cap, never a silent cut."""
    many = SERVER.replace("'/details':", "'/many': `<!doctype html><title>many</title><body><button id=m>Open</button><script>"
                          "document.getElementById('m').addEventListener('click', () => {"
                          "for (const name of ['One', 'Two', 'Three']) { const b = document.createElement('button');"
                          " b.textContent = name; document.body.append(b); } }, { once: true });</script>`,\n  '/details':")
    spoiled = Path(SCRIPTS / "dynamic/explore.cjs").read_text(encoding="utf-8").replace("revealed: 30,", "revealed: 2,")
    probe = tmp_path / "explore-per-press.cjs"
    probe.write_text(beside(spoiled),
                     encoding="utf-8")
    port = free_port()
    project = write(tmp_path / "proj", {**APP_FILES, "server.js": many.replace("PORT", str(port))})
    out = tmp_path / "out"
    out.mkdir()
    done = subprocess.run(["node", str(probe), str(out), "0", str(project), str(port), "30", "node server.js", '["/many"]'],
                          capture_output=True, text=True, timeout=300, env={**os.environ, "DAODAN_PLAYWRIGHT": str(browser)})
    assert done.returncode == 0, done.stderr[-1500:]
    found = json.loads((out / "explore-0.json").read_text(encoding="utf-8"))
    assert [c["name"] for c in controls(found, "/many")[("button", "Open")]["revealed"]] == ["One", "Two"]
    [gap] = [gap for gap in found["gaps"] if gap["kind"] == "explore_cap"]
    assert gap["caps"] == ["revealed_per_press"] and "1 more" in gap["detail"] and "Open" in gap["detail"]


def test_a_press_that_renames_the_page_reveals_nothing(tmp_path, browser):
    """A language or theme toggle gives every control another name: that is the page drawn again, not new controls."""
    swap = SERVER.replace("'/details':", "'/swap': `<!doctype html><title>swap</title><body><button id=l>English</button>"
                          "<button class=n>Save</button><button class=n>Reset</button><button class=n>Share</button><script>"
                          "document.getElementById('l').addEventListener('click', () => {"
                          "document.getElementById('l').textContent = 'Italiano';"
                          "const names = ['Salva', 'Azzera', 'Condividi'];"
                          "document.querySelectorAll('.n').forEach((b, i) => { b.textContent = names[i]; }); });"
                          "</script>`,\n  '/details':")
    found = explore(tmp_path, browser, {**APP_FILES, "server.js": swap}, seeds=["/swap"])
    assert not controls(found, "/swap")[("button", "English")].get("revealed")


def test_a_press_that_renames_every_control_and_adds_one_reveals_nothing(tmp_path, browser):
    """The page in another language has a skip link the first did not, and a third of its names are the same in both."""
    swap = SERVER.replace("'/details':", "'/skip': `<!doctype html><title>skip</title><body><button id=l>English</button>"
                          + "".join(f"<button class=n>Name {i}</button>" for i in range(12)) + "<script>"
                          "document.getElementById('l').addEventListener('click', () => {"
                          "document.getElementById('l').textContent = 'Italiano';"
                          "document.querySelectorAll('.n').forEach((b, i) => { if (i < 4) b.textContent = 'Nome ' + i; });"
                          "const skip = document.createElement('a'); skip.href = '#main'; skip.textContent = 'Vai al contenuto';"
                          "document.body.prepend(skip); });"
                          "</script>`,\n  '/details':")
    found = explore(tmp_path, browser, {**APP_FILES, "server.js": swap}, seeds=["/skip"])
    assert not controls(found, "/skip")[("button", "English")].get("revealed")


def test_a_dialog_that_takes_the_page_over_still_reveals_its_controls(tmp_path, browser):
    """A modal dialog leaves almost nothing of the page in the accessibility tree: what it shows is still revealed."""
    modal = SERVER.replace("'/details':", "'/modal': `<!doctype html><title>modal</title><body><button id=o>Open</button><script>"
                           "document.getElementById('o').addEventListener('click', () => {"
                           "document.body.innerHTML = '<div role=dialog aria-modal=true><button>Confirm</button><button>Cancel</button></div>'; });"
                           "</script>`,\n  '/details':")
    found = explore(tmp_path, browser, {**APP_FILES, "server.js": modal}, seeds=["/modal"])
    opener = controls(found, "/modal")[("button", "Open")]
    assert [c["name"] for c in opener.get("revealed", [])] == ["Confirm", "Cancel"]
PROVIDER = "https://id.invalid/authorize?response_type=code&client_id=app&state=s3cret"
LOGIN_SERVER = """const http = require('http');
const form = '<form><input aria-label="User" autocomplete="username"><input aria-label="Password" type="password"><button>Sign in</button></form>';
const pages = {
  '/': `<!doctype html><title>home</title><a href="/orders">Orders</a><a href="PROVIDER">Single sign-on</a>
<button onclick="location.href='PROVIDER'">Continue with a provider</button><input aria-label="Newsletter" type="email" autocomplete="email">`,
  '/login': `<!doctype html><title>login</title>${form}`,
  '/inplace': `<!doctype html><title>app</title><div id=root>loading</div>
<script>fetch('/api/me').then(answer => { document.getElementById('root').innerHTML = answer.ok ? '<button>Open</button>' : '${form}'; });</script>`,
  '/framed': `<!doctype html><title>framed</title><button>Help</button><iframe src="/login"></iframe>`,
  '/offline': `<!doctype html><title>offline</title>${form}<script>fetch('http://127.0.0.1:1/api/session').catch(() => {});</script>`,
  '/password': `<!doctype html><title>change</title><input aria-label="Current" type="password" autocomplete="current-password">
<input aria-label="New" type="password" autocomplete="new-password"><input aria-label="Again" type="password" autocomplete="new-password"><button>Change</button>`,
  '/signup': `<!doctype html><title>signup</title><input aria-label="Email" autocomplete="email"><input aria-label="Choose" type="password"><input aria-label="Repeat" type="password"><button>Create</button>`,
  '/hidden': `<!doctype html><title>hidden</title><button>Open</button><input type="password" style="display:none">`,
  '/renew': `<!doctype html><title>renew</title><button>Open</button><iframe src="/login" style="visibility:hidden"></iframe>
<iframe src="/login" width="0" height="0" style="border:0"></iframe>`,
  '/settings': `<!doctype html><title>settings</title><form><input aria-label="Host"><input aria-label="Key" type="password"><button>Save</button></form>`,
  '/first': `<!doctype html><title>first</title><form><input aria-label="User" autocomplete="username"><button>Next</button></form>`,
  '/both': `<!doctype html><title>both</title>${form}<form><input aria-label="Email" autocomplete="email">
<input aria-label="Choose" type="password" autocomplete="new-password"><input aria-label="Repeat" type="password" autocomplete="new-password"><button>Create</button></form>`,
};
http.createServer((req, res) => {
  const path = req.url.split('?')[0];
  if (path === '/api/me') { res.statusCode = 401; res.end('{}'); return; }
  if (path === '/orders') { res.statusCode = 302; res.setHeader('location', '/login?next=%2Forders&token=s3cret'); res.end(); return; }
  if (path === '/admin') { res.statusCode = 401; res.setHeader('www-authenticate', 'Basic realm="admin"'); res.end('<!doctype html><p>sign in</p>'); return; }
  res.setHeader('content-type', 'text/html'); res.end(pages[path] || 'not found');
}).listen(PORT, '127.0.0.1');
""".replace("PROVIDER", PROVIDER)
LOGIN_SEEDS = ["/inplace", "/framed", "/offline", "/password", "/signup", "/hidden", "/renew", "/settings", "/first", "/both", "/admin"]


@pytest.fixture(scope="module")
def logins(tmp_path_factory, browser) -> dict:
    """One exploration of an app whose pages show a login in each way the reader knows, and pages that show none."""
    return explore(tmp_path_factory.mktemp("logins"), browser, {"server.js": LOGIN_SERVER}, seeds=LOGIN_SEEDS)


def login(found: dict, url_path: str) -> dict | None:
    [page] = [item for item in found["pages"] if item["url"].split("?")[0].endswith(url_path)]
    return page.get("login")


@pytest.mark.skipif(not shutil.which("node"), reason="the judgement's unit tests use Node's built-in test runner")
def test_the_judgement_of_a_login_from_its_evidence():
    subprocess.run(["node", "--test", Path(__file__).with_name("login_wall.test.cjs")], check=True, timeout=30)


MARKED = {"kind": "form", "asks": ["password"], "marked": True}


def test_a_route_sent_to_the_login_is_not_pressed_and_says_where_it_landed_without_the_query(logins):
    [orders] = [page for page in logins["pages"] if page["url"].endswith("/orders")]
    assert (orders["redirected"], orders["controls"], "login" in orders) == (f"{logins['origin']}/login", [], False)
    landed = [page for page in logins["pages"] if page["url"].split("?")[0].endswith("/login")]
    assert landed and all(page["login"] == MARKED and page["controls"] for page in landed)  # explored as itself


def test_login_query_is_private_in_the_whole_exploration(logins):
    assert "s3cret" not in json.dumps(logins)


def test_private_addresses_still_drive_distinct_visits_and_requests(tmp_path, browser):
    server = """const http = require('http');
    http.createServer((req, res) => {
      res.setHeader('content-type', 'text/html');
      if (req.url === '/') return res.end(`<!doctype html>
        <a href="/detail?token=PRIVATE-A#PRIVATE-HASH">First</a>
        <a href="/detail?token=PRIVATE-B">Second</a>
        <a href="https://PRIVATE-USER:PRIVATE-PASSWORD@id.invalid/start?state=PRIVATE-C">Outside</a>`);
      if (req.url.startsWith('/detail?')) {
        const label = req.url.endsWith('PRIVATE-A') ? 'One' : req.url.endsWith('PRIVATE-B') ? 'Two' : 'Lost';
        return res.end(`<!doctype html><button onclick="fetch('/saved?value=PRIVATE-X',{method:'POST'})">${label}</button>`);
      }
      res.end('done');
    }).listen(PORT, '127.0.0.1');"""
    result = explore(tmp_path, browser, {"server.js": server})
    details = [p for p in result["pages"] if urlsplit(p["url"]).path == "/detail"]
    assert sorted(c["name"] for p in details for c in p["controls"]) == ["One", "Two"]
    requests = [r for p in details for c in p["controls"] for r in c["requests"]]
    assert [(r["method"], urlsplit(r["url"]).path) for r in requests] == [("POST", "/saved")] * 2
    assert "PRIVATE-" not in json.dumps(result)
    assert all(r["path"] == "/saved" for r in requests)


def test_each_press_limits_requests_and_counts_what_was_omitted(tmp_path, browser):
    server = """const http = require('http');
    http.createServer((req, res) => {
      if (req.url !== '/') return res.writeHead(204).end();
      res.setHeader('content-type', 'text/html');
      res.end(`<!doctype html><button onclick="for(let i=0;i<13;i++)fetch('/item/'+i)">Burst</button>`);
    }).listen(PORT, '127.0.0.1');"""
    result = explore(tmp_path, browser, {"server.js": server})
    press = controls(result, "/")[("button", "Burst")]
    assert len(press["requests"]) == 10 and press["requests_omitted"] == 3
    assert [r["path"] for r in press["requests"]] == [f"/item/{i}" for i in range(10)]


def test_a_form_navigation_keeps_the_response_without_the_form_data(tmp_path, browser):
    server = """const http = require('http');
    http.createServer((req, res) => {
      res.setHeader('content-type', 'text/html');
      if (req.method === 'POST') return res.writeHead(422).end('<p>Rejected</p>');
      res.end(`<!doctype html><form action="/save?token=PRIVATE-A" method="POST">
        <input type="hidden" name="nonce" value="PRIVATE-B"><button>Submit</button></form>`);
    }).listen(PORT, '127.0.0.1');"""
    result = explore(tmp_path, browser, {"server.js": server})
    press = controls(result, "/")[("button", "Submit")]
    [sent] = press["requests"]
    assert (sent["method"], sent["path"], sent["status"]) == ("POST", "/save", 422)
    assert press["effect"] == "navigated" and "PRIVATE-" not in json.dumps(result)


def test_response_order_does_not_change_which_request_was_answered(tmp_path, browser):
    server = """const http = require('http');
    http.createServer((req, res) => {
      if (req.url === '/') {
        res.setHeader('content-type', 'text/html');
        return res.end(`<!doctype html><button onclick="fetch('/reply?PRIVATE-A');fetch('/reply?PRIVATE-B');
          fetch('/closed').catch(() => {})">Send</button>`);
      }
      if (req.url === '/closed') return req.socket.destroy();
      if (req.url.endsWith('PRIVATE-A')) return setTimeout(() => res.writeHead(409).end(), 120);
      res.writeHead(201).end('PRIVATE-C');
    }).listen(PORT, '127.0.0.1');"""
    result = explore(tmp_path, browser, {"server.js": server})
    press = controls(result, "/")[("button", "Send")]
    assert press["effect"] == "same_page" and press["run_id"] and press["press_id"] > 0
    assert [(r["path"], r["status"]) for r in press["requests"]] == [
        ("/reply", 409), ("/reply", 201), ("/closed", "unanswered")]
    assert press["requests"][-1]["failed"] and "PRIVATE-" not in json.dumps(result)


def test_query_values_stay_out_of_errors_and_the_app_log(tmp_path, browser):
    """A failed navigation, a page error and the app's request log all print the address with its query."""
    server = """const http = require('http');
    let served = 0;
    http.createServer((req, res) => {
      console.log(req.method, req.url);
      res.setHeader('content-type', 'text/html');
      if (!req.url.startsWith('/detail?')) return res.end('<!doctype html><title>home</title>');
      if (served++) return req.socket.destroy();  // the press reloads the page: its navigation fails
      res.end(`<!doctype html><title>detail</title><button>Press</button>
        <script>addEventListener('load', () => { throw new Error('failed at ' + location.href); });</script>`);
    }).listen(PORT, '127.0.0.1');"""
    result = explore(tmp_path, browser, {"server.js": server}, seeds=["/detail?token=PRIVATE-Q"])
    [page] = [p for p in result["pages"] if urlsplit(p["url"]).path == "/detail"]
    [press] = page["controls"]
    assert press["state"] == "failed" and "net::ERR_" in press["reason"] and "?[query]" in press["reason"], press
    assert any("?[query]" in error for error in page["errors"]), page
    log = (tmp_path / "out/app-0.log").read_text(encoding="utf-8")
    assert "GET /detail?[query]" in log
    for text in (json.dumps(result), log, (tmp_path / "out/app-0.json").read_text(encoding="utf-8")):
        assert "PRIVATE-" not in text


def test_bracketed_long_and_popup_queries_stay_out_of_errors_and_the_app_log(tmp_path, browser):
    """A query with brackets, one longer than the text the driver keeps, and one only a popup sends."""
    server = """const http = require('http');
    let served = 0;
    http.createServer((req, res) => {
      console.log(req.method, req.url);
      res.setHeader('content-type', 'text/html');
      if (req.url.startsWith('/list?')) return res.end(`<!doctype html><title>list</title>
        <button onclick="window.open('/share?filter[owner]=PRIVATE-P')">Share</button>`);
      if (!req.url.startsWith('/detail?')) return res.end('<!doctype html><title>other</title>');
      if (served++) return req.socket.destroy();  // the press reloads the page: its navigation fails
      res.end(`<!doctype html><title>detail</title><button>Press</button>
        <script>addEventListener('load', () => { throw new Error('failed at ' + location.href); });</script>`);
    }).listen(PORT, '127.0.0.1');"""
    seeds = ["/detail?token=PRIVATE-Q&pad=" + "x" * 400, "/list?ids[]=PRIVATE-B"]
    result = explore(tmp_path, browser, {"server.js": server}, seeds=seeds)
    [detail] = [p for p in result["pages"] if urlsplit(p["url"]).path == "/detail"]
    [press] = detail["controls"]
    assert press["state"] == "failed" and "?[query]" in press["reason"] and detail["errors"], press
    log = (tmp_path / "out/app-0.log").read_text(encoding="utf-8")
    assert "GET /list?[query]" in log and "GET /share?[query]" in log, log
    for text in (json.dumps(result), log, (tmp_path / "out/app-0.json").read_text(encoding="utf-8")):
        assert "PRIVATE-" not in text


def test_each_visit_counts_its_exchanges_by_source_without_adding_requests(tmp_path, browser):
    """Network, cache, service worker, a cut body and another origin, in the press's own visit."""
    server = """const http = require('http'), fs = require('fs');
    const seen = {};
    const page = `<!doctype html><title>sw</title><button id=go>Load</button><script>
      navigator.serviceWorker.register('/sw/worker.js', { scope: '/sw/' });
      document.getElementById('go').addEventListener('click', async () => {
        for (let i = 0; i < 2; i++) await (await fetch('/cache')).text();
        await fetch('/cut').then(r => r.text()).catch(() => {});
        const other = location.hostname === 'localhost' ? '127.0.0.1' : 'localhost';
        new Image().src = 'http://' + other + ':' + location.port + '/pixel';
        if (!navigator.serviceWorker.controller) await new Promise(done => {
          navigator.serviceWorker.addEventListener('controllerchange', done, { once: true }); setTimeout(done, 1000); });
        await (await fetch('/sw/generated')).text();
        await (await fetch('/sw/echo')).text();
        document.title = 'done';
      });
    </script>`;
    const worker = `self.addEventListener('install', () => self.skipWaiting());
      self.addEventListener('activate', event => event.waitUntil(self.clients.claim()));
      self.addEventListener('fetch', event => {
        const { pathname } = new URL(event.request.url);
        if (pathname === '/sw/generated') event.respondWith(new Response('local'));
        else if (pathname === '/sw/echo') event.respondWith(fetch(event.request));
      });`;
    http.createServer((req, res) => {
      const path = req.url.split('?')[0];
      seen[path] = (seen[path] || 0) + 1;
      fs.writeFileSync('seen.json', JSON.stringify(seen));
      if (path === '/sw/worker.js') { res.setHeader('content-type', 'text/javascript'); return res.end(worker); }
      if (path === '/cache') { res.setHeader('cache-control', 'max-age=600'); return res.end('cached'); }
      if (path === '/cut') { res.setHeader('content-length', '10'); res.write('abc'); return setTimeout(() => res.socket.destroy(), 50); }
      if (path === '/sw/echo') return res.end('echo');
      res.setHeader('content-type', 'text/html'); res.end(path === '/sw/page' ? page : 'other');
    }).listen(PORT, '127.0.0.1');"""
    result = explore(tmp_path, browser, {"server.js": server}, seeds=["/sw/page"])
    [page] = [p for p in result["pages"] if urlsplit(p["url"]).path == "/sw/page"]
    [press] = page["controls"]
    counts = press["exchanges"]
    assert press["state"] == "pressed" and (counts["cache"], counts["worker"]) == (1, 2), press
    assert counts["network"] >= 3 and counts["other_origin"] >= 1, counts
    assert [why for why in counts["failed"] if why.startswith("net::ERR_")] and sum(counts["failed"].values()) == 1, counts
    assert page["exchanges"]["network"] >= 1 and result["visits"] == {"opened": 3, "closed": 3}
    seen = json.loads((tmp_path / "proj/seen.json").read_text(encoding="utf-8"))
    assert (seen.get("/cache"), seen.get("/sw/generated")) == (1, None)  # the counts asked for nothing
    assert "passive" not in result and "digest" not in counts  # no ZAP path, nothing of it


def test_behind_zap_the_exchanges_that_crossed_leave_as_hmacs_equal_to_the_proxy_s(tmp_path, browser):
    """The browser and the script reader reach the app only through the proxy ZAP would be, and their multiset of
    `[method, url, status]` (cache hits left out) equals the proxy's, as HMACs under the run's secret: no URL."""
    from daodan.core.dynamic import zap_reader
    proxy = free_port()
    relay = """
    const crossed = [];
    http.createServer((req, res) => {  // a recording forward proxy, where ZAP stands on the isolated path
      const target = new URL(req.url);
      const upstream = http.request({ host: '127.0.0.1', port: target.port, path: target.pathname + target.search,
        method: req.method, headers: req.headers }, answer => {
        crossed.push([req.method, req.url, answer.statusCode]);
        fs.writeFileSync('crossed.json', JSON.stringify(crossed));
        res.writeHead(answer.statusCode, answer.headers);
        answer.pipe(res);
      });
      req.pipe(upstream);
    }).listen(PROXY, '127.0.0.1');"""
    pages = {"/cached.js": "document.title = 'cached';"}
    server = SERVER.replace("res.setHeader('content-type', 'text/html'); res.end(pages",
                            "if (req.url === '/cached.js') { res.setHeader('cache-control', 'max-age=600'); "
                            f"return res.end({json.dumps(pages['/cached.js'])}); }}\n  "
                            "res.setHeader('content-type', 'text/html'); res.end(pages")
    server = server.replace("<script src=\"/src/app.js\"></script>", "<script src=\"/src/app.js\"></script>"
                            "<script src=\"/cached.js\"></script>")
    secret = tmp_path / "secret"
    secret.write_text("s" * 64, encoding="utf-8")
    result = explore(tmp_path, browser, {**APP_FILES, "server.js": server + relay.replace("PROXY", str(proxy))},
                     env={"DAODAN_ZAP_PROXY": f"http://127.0.0.1:{proxy}", "DAODAN_ZAP_SECRET_FILE": str(secret)})
    crossed = json.loads((tmp_path / "proj/crossed.json").read_text(encoding="utf-8"))
    assert crossed and all(urlsplit(url).hostname in ("localhost", "127.0.0.1") for _, url, _ in crossed)
    passive = result["passive"]
    assert passive["digest"] == zap_reader.digest(crossed, "s" * 64) and passive["reads"] >= 1
    assert all(len(item) == 64 and set(item) <= set("0123456789abcdef") for item in passive["digest"])
    assert zap_reader.digest(crossed, "t" * 64) != passive["digest"]


def test_a_proxy_lost_during_the_exploration_keeps_what_was_seen_and_says_why(tmp_path, browser):
    proxy = free_port()
    server = """const http = require('http');
    http.createServer((req, res) => {
      res.setHeader('content-type', 'text/html');
      if (req.url === '/api/save') return res.end('{}');
      res.end(`<!doctype html><button onclick="fetch('/api/save', { method: 'POST' })">Save</button>
        <button onclick="document.title = 'reset'">Reset</button>`);
    }).listen(PORT, '127.0.0.1');
    const sockets = new Set();
    const relay = http.createServer((req, res) => {  // the run's proxy, which goes away after the first save
      const target = new URL(req.url);
      const upstream = http.request({ host: target.hostname === 'localhost' ? '127.0.0.1' : target.hostname, port: target.port,
        path: target.pathname + target.search, method: req.method, headers: req.headers }, answer => {
        res.writeHead(answer.statusCode, answer.headers);
        answer.pipe(res);
        if (target.pathname === '/api/save') res.on('finish', () => { relay.close(); for (const s of sockets) s.destroy(); });
      });
      req.pipe(upstream);
    }).listen(PROXY, '127.0.0.1');
    relay.on('connection', socket => { sockets.add(socket); socket.on('close', () => sockets.delete(socket)); });"""
    secret = tmp_path / "secret"
    secret.write_text("s" * 64, encoding="utf-8")
    result = explore(tmp_path, browser, {"server.js": server.replace("PROXY", str(proxy))}, spoil={"workers: 4": "workers: 1"},
                     env={"DAODAN_ZAP_PROXY": f"http://127.0.0.1:{proxy}", "DAODAN_ZAP_SECRET_FILE": str(secret)})
    found = controls(result, "/")
    save, reset = found[("button", "Save")], found[("button", "Reset")]
    assert save["state"] == "pressed" and [(r["method"], r["path"]) for r in save["requests"]] == [("POST", "/api/save")]
    assert reset["state"] == "failed" and "ERR_PROXY_CONNECTION_FAILED" in reset["reason"], reset
    assert any("ERR_PROXY_CONNECTION_FAILED" in why for why in reset["exchanges"]["failed"]), reset
    assert result["visits"] == {"opened": 3, "closed": 3}


def test_a_login_drawn_on_the_same_route_is_seen_with_what_was_refused(logins):
    assert login(logins, "/inplace") == {**MARKED, "refused": 1}


def test_a_login_in_a_frame_and_one_whose_backend_does_not_answer_are_seen(logins):
    assert login(logins, "/framed") == MARKED
    assert login(logins, "/offline") == {**MARKED, "unanswered": 1}


def test_a_document_answered_401_is_an_http_login_with_its_challenge(logins):
    assert login(logins, "/admin") == {"kind": "http", "challenge": 'Basic realm="admin"'}


def test_pages_that_set_a_password_or_hide_the_field_or_its_frame_show_no_login(logins):
    assert [login(logins, path) for path in ("/password", "/signup", "/hidden", "/renew")] == [None] * 4
    home = f"{logins['origin'].rpartition(':')[2]}/"
    assert login(logins, home) is None


def test_the_forms_are_judged_one_by_one_and_a_lone_password_is_not_vouched_for(logins):
    assert login(logins, "/both") == MARKED  # a sign-up beside the sign-in does not hide it
    assert login(logins, "/settings") == {"kind": "form", "asks": ["password"], "marked": False}  # it may be a key
    assert login(logins, "/first") == {"kind": "form", "asks": ["username"], "marked": False}  # a first step, or a recovery


def test_a_link_and_a_press_that_lead_to_an_identity_provider_say_so(logins):
    here = controls(logins, f"{logins['origin'].rpartition(':')[2]}/")
    provider = {"kind": "external", "origin": "https://id.invalid", "protocol": "oauth"}
    link, button = here[("link", "Single sign-on")], here[("button", "Continue with a provider")]
    assert (link["state"], link["reason"], link["login"]) == ("skipped", "leaves_the_app", provider)
    assert (button["state"], button["login"]) == ("pressed", provider)
    assert "login" not in here[("link", "Orders")]


def test_the_logins_not_passed_are_one_gap_with_their_count(logins):
    [gap] = [gap for gap in logins["gaps"] if gap["kind"] == "login_not_passed"]
    shown = [page for page in logins["pages"] if page.get("login")]
    assert (gap["pages"], gap["of"], gap["controls"]) == (len(shown), len(logins["pages"]), 2)
    assert (gap["unmarked"], gap["redirected"]) == (2, 1)  # /settings and /first; /orders
    assert gap["kinds"] == ["external", "form", "http"] and "what only a signed-in user sees is not explored" in gap["detail"]
    assert "s3cret" not in json.dumps(gap)  # the address a redirect gave is kept without its query


def test_an_app_wholly_behind_its_login_says_nothing_beyond_it_is_explored(tmp_path, browser):
    wall = LOGIN_SERVER.replace("const path = req.url.split('?')[0];",
                                "let path = req.url.split('?')[0];\n  if (!['/login', '/orders'].includes(path)) path = '/orders';")
    found = explore(tmp_path, browser, {"server.js": wall}, seeds=["/a", "/b"])
    [gap] = [gap for gap in found["gaps"] if gap["kind"] == "login_not_passed"]
    assert "nothing beyond the login is explored" in gap["detail"] and gap["redirected"] >= 3
    pressed = [page for page in found["pages"] if page["controls"]]
    assert len({page["url"].split("?")[0] for page in pressed}) == 1  # only the login page is pressed, never under a route that leads to it


def test_an_app_with_no_login_has_no_such_gap(tmp_path, browser):
    found = explore(tmp_path, browser, APP_FILES)
    assert "login_not_passed" not in {gap["kind"] for gap in found["gaps"]}
    assert not any("login" in page for page in found["pages"])


def test_the_functions_that_ran_between_two_readings_of_webkit_s_blocks(tmp_path):
    """`T3.B.16.4`: WebKit's list holds blocks and functions together (measured on a real window, `https://github.com/acaprino/daodan/tree/3e5513e9/benchmarks/webview`): the
    program, the `DOMContentLoaded` listener and the `submit` one, whose press alone changes its counts."""
    block = lambda start, end, count=1: {"startOffset": start, "endOffset": end, "hasExecuted": count > 0, "executionCount": count}  # noqa: E731
    before = [block(0, 86), block(384, 386), block(87, 269), block(380, 383), block(0, 386), block(87, 383), block(270, 379, 0)]
    after = [block(276, 282), block(380, 379), block(283, 379), *before[:6], block(270, 379), block(283, 379)]
    again = [block(276, 282, 2), block(380, 379), block(283, 379, 2), *before[:6], block(270, 379), block(283, 379)]
    script = tmp_path / "ran.cjs"
    script.write_text("const { functionsRan } = require(process.argv[2]);\n"
                      "const lists = JSON.parse(process.argv[3]);\n"
                      "console.log(JSON.stringify(lists.map(([now, was]) => functionsRan(now, was).map(f => [f.startOffset, f.endOffset]).sort())));", encoding="utf-8")
    done = subprocess.run(["node", str(script), str(SCRIPTS / "dynamic/webkit.cjs"),
                           json.dumps([[before, []], [after, before], [again, after], [again, again]])], capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr[-800:]
    load, press, second, still = json.loads(done.stdout)
    assert load == [[0, 386], [87, 383]] and press == [[270, 379], [283, 379]]
    assert [270, 379] in second or [283, 379] in second and not any(one in second for one in load)
    assert still == []


# --- `T3.B.17`: signal-driven interval recording of server call trees (JavaScript and Python) --------------------

NODE_CALL_SERVER = """const http = require('http');
const { handleSave, handlePing } = require('./service');
const page = `<!doctype html><title>calls</title>
<button onclick="fetch('/api/save', { method: 'POST' })">Save</button>
<button onclick="fetch('/api/ping')">Ping</button>`;
http.createServer((req, res) => {
  if (req.url === '/api/save') { res.end(JSON.stringify({ saved: handleSave('a') })); return; }
  if (req.url === '/api/ping') { res.end(JSON.stringify({ pong: handlePing() })); return; }
  res.setHeader('content-type', 'text/html'); res.end(page);
}).listen(PORT, '127.0.0.1');
"""
NODE_CALL_SERVICE = """function persist(value) { return value.toUpperCase(); }
function handleSave(value) { return persist(value); }
function handlePing() { return 'pong'; }
module.exports = { persist, handleSave, handlePing };
"""

PY_CALL_SERVER = """import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from service import handle_save, handle_ping

PAGE = b'''<!doctype html><title>pycalls</title>
<button onclick="fetch('/api/save', { method: 'POST' })">Save</button>
<button onclick="fetch('/api/ping')">Ping</button>'''

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass
    def do_GET(self):
        if self.path == '/api/ping':
            self.send_response(200); self.end_headers(); self.wfile.write(json.dumps({'pong': handle_ping()}).encode()); return
        self.send_response(200); self.send_header('content-type', 'text/html'); self.end_headers(); self.wfile.write(PAGE)
    def do_POST(self):
        if self.path == '/api/save':
            self.send_response(200); self.end_headers(); self.wfile.write(json.dumps({'saved': handle_save('a')}).encode()); return
        self.send_response(404); self.end_headers()

HTTPServer(('127.0.0.1', PORT), Handler).serve_forever()
"""
PY_CALL_SERVICE = """def persist(value):
    return value.upper()

def handle_save(value):
    return persist(value)

def handle_ping():
    return 'pong'
"""


def test_server_interval_call_tree_is_recorded_for_a_node_app_and_joined_to_snapshot(tmp_path, browser):
    """`T3.B.17` (JavaScript): `explore.cjs` signals the Node server before and after each press, keeps each press's
    requests (method and path) and server sites, joins them onto snapshot references, and builds `calls`."""
    from daodan.core import observed_entries, snapshot
    from daodan.core.dynamic import app as dyn_app
    babel = os.environ.get("DAODAN_TEST_BABEL", "/opt/babel/node_modules/@babel/core")
    if not Path(babel).exists():
        pytest.skip("DAODAN_TEST_BABEL not available")
    port = free_port()
    project = write(tmp_path / "proj", {"server.js": NODE_CALL_SERVER.replace("PORT", str(port)),
                                        "service.js": NODE_CALL_SERVICE})
    out = tmp_path / "out"
    out.mkdir()
    app_env = {"NODE_OPTIONS": f"--require {SCRIPTS / 'dynamic/javascript_record.js'}", "DYN_ROOT": str(project),
               "DYN_BABEL": babel, "DYN_OUT": str(out / "server-0-%p.json"), "DYN_INTERVAL_DIR": str(out / "intervals-0")}
    done = subprocess.run(["node", str(SCRIPTS / "dynamic/explore.cjs"), str(out), "0", str(project), str(port), "30",
                           "node server.js"], capture_output=True, text=True, timeout=180,
                          env={**os.environ, "DAODAN_PLAYWRIGHT": str(browser), "DAODAN_APP_ENV": json.dumps(app_env)})
    assert done.returncode == 0, done.stderr[-1500:]
    found = json.loads((out / "explore-0.json").read_text(encoding="utf-8"))
    assert "call_tree_not_recorded" not in {gap["kind"] for gap in found["gaps"]}
    shown = controls(found, "/")
    save, ping = shown[("button", "Save")], shown[("button", "Ping")]
    assert [(r["method"], r["path"]) for r in save["requests"]] == [("POST", "/api/save")]
    assert any(site["file"] == "service.js" and site["name"] == "persist" for site in save.get("server_sites", ()))
    assert not any(site["name"] == "persist" for site in ping.get("server_sites", ()))
    manifest = tmp_path / "run" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    joined_pages = dyn_app._join_control_calls(manifest, found["pages"], "package.json#scripts.start", "node")
    rows = observed_entries.candidates([{"declared_in": "package.json#scripts.start", "pages": joined_pages}],
                                       [], {"server.js", "service.js"})
    save_row = next(row for row in rows if row["label"] == "Save")
    assert save_row.get("calls"), save_row
    edges = []
    def flatten(nodes):
        for n in nodes:
            edges.append((n.get("caller_name") or n["caller"], n.get("callee_name") or n["callee"], n["reference_id"]))
            flatten(n.get("calls") or ())
    flatten(save_row["calls"])
    assert any("handleSave" in caller and "persist" in callee and ref for caller, callee, ref in edges), edges


def test_server_interval_call_tree_is_recorded_for_a_python_app_and_joined_to_snapshot(tmp_path, browser):
    """`T3.B.17` (Python): `python_record.py` answers SIGUSR2 per interval and `dynamic.join` places every site on its
    Python snapshot reference."""
    from daodan.core import observed_entries, snapshot
    from daodan.core.dynamic import app as dyn_app
    port = free_port()
    project = write(tmp_path / "proj", {"server.py": PY_CALL_SERVER.replace("PORT", str(port)),
                                        "service.py": PY_CALL_SERVICE})
    out, site_dir = tmp_path / "out", tmp_path / "py-site"
    out.mkdir()
    subprocess.run([sys.executable, str(SCRIPTS / "dynamic/python_record.py"), "site", str(site_dir)], check=True)
    app_env = {"PYTHONPATH": str(site_dir), "DYN_ROOT": str(project),
               "DYN_OUT": str(out / "server-0-%p.json"), "DYN_INTERVAL_DIR": str(out / "intervals-0")}
    done = subprocess.run(["node", str(SCRIPTS / "dynamic/explore.cjs"), str(out), "0", str(project), str(port), "30",
                           f"{sys.executable} server.py"], capture_output=True, text=True, timeout=180,
                          env={**os.environ, "DAODAN_PLAYWRIGHT": str(browser), "DAODAN_APP_ENV": json.dumps(app_env)})
    assert done.returncode == 0, done.stderr[-1500:]
    found = json.loads((out / "explore-0.json").read_text(encoding="utf-8"))
    assert "call_tree_not_recorded" not in {gap["kind"] for gap in found["gaps"]}
    shown = controls(found, "/")
    save, ping = shown[("button", "Save")], shown[("button", "Ping")]
    assert [(r["method"], r["path"]) for r in save["requests"]] == [("POST", "/api/save")]
    assert any(site["file"] == "service.py" and site["name"] == "persist" for site in save.get("server_sites", ()))
    assert not any(site["name"] == "persist" for site in ping.get("server_sites", ()))
    manifest = tmp_path / "run" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    joined_pages = dyn_app._join_control_calls(manifest, found["pages"], "pyproject.toml#project.scripts.app", "python")
    rows = observed_entries.candidates([{"declared_in": "pyproject.toml#project.scripts.app", "pages": joined_pages}],
                                       [], {"server.py", "service.py"})
    save_row = next(row for row in rows if row["label"] == "Save")
    assert save_row.get("calls"), save_row
    edges = []
    def flatten(nodes):
        for n in nodes:
            edges.append((n.get("caller_name") or n["caller"], n.get("callee_name") or n["callee"], n["reference_id"]))
            flatten(n.get("calls") or ())
    flatten(save_row["calls"])
    assert any("handle_save" in caller and "persist" in callee and ref for caller, callee, ref in edges), edges


@pytest.mark.parametrize("recorded", [True, False])
def test_a_served_app_answers_each_press_over_daodan_s_mark_channel_as_its_local_recorder_does(tmp_path, browser,
                                                                                               recorded):
    """A passive process app (`passive_run.Visits.served`): `app.cjs` serve mode starts it and prints its port and a
    mark port; the browser, in another process with no handle on the app, gets each press's server sites over that
    channel (`remoteRecorder`) as the local recorder gives them, and its STOP ends the app. A stranger's line gets no
    sites. An app whose family has no recorder (`DAODAN_RECORDER=0`) is asked for no mark and still ended."""
    port = free_port()
    project = write(tmp_path / "proj", {"server.py": PY_CALL_SERVER.replace("PORT", str(port)),
                                        "service.py": PY_CALL_SERVICE})
    out, seen, site_dir = tmp_path / "out", tmp_path / "seen", tmp_path / "py-site"
    out.mkdir()
    subprocess.run([sys.executable, str(SCRIPTS / "dynamic/python_record.py"), "site", str(site_dir)], check=True)
    app_env = {"PYTHONPATH": str(site_dir), "DYN_ROOT": str(project),
               "DYN_OUT": str(out / "server-0-%p.json"), "DYN_INTERVAL_DIR": str(out / "intervals-0")}
    served = subprocess.Popen(["node", str(SCRIPTS / "dynamic/app.cjs"), str(out), "0", str(project), str(port), "30",
                               f"{sys.executable} server.py"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                              env={**os.environ, "DAODAN_SERVE": "0", "DAODAN_SERVE_SECONDS": "120",
                                   "DAODAN_VERIFY_HTTP": "1", **({"DAODAN_APP_ENV": json.dumps(app_env)} if recorded else {})})
    try:
        said = served.stdout.readline().split()
        assert said[:2] == ["DAODAN-READY", str(port)], (said, served.stderr.read() if served.poll() is not None else "")
        marks = int(said[2])
        with socket.create_connection(("127.0.0.1", marks), timeout=5) as stranger:
            stranger.sendall(b"not-an-id\n")
            try:
                answer = stranger.recv(100)
            except ConnectionResetError:
                answer = b""
            assert answer == b""  # refused: no sites, no answer
        with socket.create_connection(("127.0.0.1", marks), timeout=5) as daodan:  # Daodan's check of the line
            daodan.sendall(b"PORT\n")
            assert json.loads(daodan.makefile().readline()) == {"port": port}
        done = subprocess.run(["node", str(SCRIPTS / "dynamic/explore.cjs"), str(seen), "0", str(project), str(port),
                               "30", "--pod", "[]"], capture_output=True, text=True, timeout=180,
                              env={**os.environ, "DAODAN_PLAYWRIGHT": str(browser), "DAODAN_MARKS": f"127.0.0.1:{marks}",
                                   "DAODAN_RECORDER": "1" if recorded else "0",
                                   "DAODAN_READY_ADDRESS": f"http://localhost:{port}/"})
        assert done.returncode == 0, done.stderr[-1500:]
        assert served.wait(timeout=60) == 0  # the browser's STOP ended the served app
    finally:
        if served.poll() is None:
            served.kill()
    assert closed(port)
    record = json.loads((out / "app-0.json").read_text(encoding="utf-8"))
    assert record["state"] == "ready" and record["stopped"] != "external", record
    found = json.loads((seen / "explore-0.json").read_text(encoding="utf-8"))
    assert "call_tree_not_recorded" not in {gap["kind"] for gap in found["gaps"]}
    shown = controls(found, "/")
    save, ping = shown[("button", "Save")], shown[("button", "Ping")]
    if not recorded:
        assert not save.get("server_sites") and not ping.get("server_sites")
        return
    assert any(site["file"] == "service.py" and site["name"] == "persist" for site in save.get("server_sites", ()))
    assert not any(site["name"] == "persist" for site in ping.get("server_sites", ()))


def test_an_unresponsive_recorder_leaves_the_call_tree_not_recorded_gap(tmp_path, browser):
    """`T3.B.17`: if `DYN_INTERVAL_DIR` is active but no recorder answers SIGUSR2, the app stays up and the gap says so."""
    port = free_port()
    project = write(tmp_path / "proj", {"server.js": NODE_CALL_SERVER.replace("PORT", str(port)),
                                        "service.js": NODE_CALL_SERVICE})
    out = tmp_path / "out"
    out.mkdir()
    app_env = {"DYN_INTERVAL_DIR": str(out / "intervals-0")}  # no recorder preloaded
    done = subprocess.run(["node", str(SCRIPTS / "dynamic/explore.cjs"), str(out), "0", str(project), str(port), "30",
                           "node server.js"], capture_output=True, text=True, timeout=180,
                          env={**os.environ, "DAODAN_PLAYWRIGHT": str(browser), "DAODAN_APP_ENV": json.dumps(app_env)})
    assert done.returncode == 0, done.stderr[-1500:]
    found = json.loads((out / "explore-0.json").read_text(encoding="utf-8"))
    [gap] = [item for item in found["gaps"] if item["kind"] == "call_tree_not_recorded"]
    assert gap["missed"] > 0 and gap["answered"] == 0


def test_late_answer_to_the_same_path_stays_out_of_the_next_press(browser):
    """The first dispatch closes before its answer. The next one must not borrow it."""
    script = """
    const { EventEmitter } = require('node:events');
    const { pressJournal } = require('./explore.cjs');
    const page = new EventEmitter();
    const press = pressJournal('http://localhost')(page);
    const request = () => ({ resourceType: () => 'xhr', url: () => 'http://localhost/add', method: () => 'GET' });
    const first = request(), second = request();
    (async () => {
      const a = {}, b = {};
      await press(null, a, () => page.emit('request', first));
      await press(null, b, () => {
        page.emit('request', second);
        page.emit('response', { request: () => second, status: () => 201, url: () => 'http://localhost/add' });
        page.emit('response', { request: () => first, status: () => 409, url: () => 'http://localhost/add' });
        return true;
      });
      console.log(JSON.stringify([a, b]));
    })();
    """
    result = subprocess.check_output(["node", "-e", script], cwd=SCRIPTS / "dynamic", timeout=15,
                                     env={**os.environ, "DAODAN_PLAYWRIGHT": str(browser)})
    a, b = json.loads(result)
    assert a["run_id"] == b["run_id"] and [a["press_id"], b["press_id"]] == [1, 2]
    assert [[r["status"] for r in p["requests"]] for p in (a, b)] == [["unanswered"], [201]]
