"""The active Playwright tab after form submission. Only synthetic pages on loopback."""
import json
import os
import shutil
import subprocess
from pathlib import Path
from urllib.parse import urlsplit

import pytest

from daodan.core.dynamic import app, start_dialogue
from test_codebase_map_dynamic_explore import explore

BROWSER = Path(os.environ.get("DAODAN_PLAYWRIGHT") or "/opt/playwright/node_modules/playwright-core")

SERVER = r"""
const http = require('node:http'), fs = require('node:fs');
const mode = 'MODE';
const counts = { submissions: 0, jobs: 0, users: 0, visits: 0, unexpected: 0 };
const save = () => fs.writeFileSync('counts.json', JSON.stringify(counts));
const form = '<form method="post" action="/register"><input aria-label="Email" type="email" required>' +
  (mode === 'ordinary' ? '' : '<input aria-label="Password" type="password" required>') +
  '<button>Create account</button></form>';
const home = mode === 'labels' ? '<button>test@example.com Test-password-1</button>'.repeat(31) :
  '<a href="/past?key=PRIVATE-LINK">History</a><a href="/account">Account</a>' +
  '<button onclick="fetch(\'/unexpected\')">Logout</button>';
const redirect = (res, location) => res.writeHead(303, {location}).end();
http.createServer((req, res) => {
  const path = req.url.split('?')[0];
  const session = req.headers.cookie === 'sid=fixture-only';
  res.setHeader('content-type', 'text/html');
  if (path === '/register' && req.method === 'POST') {
    counts.submissions++;
    save();
    if (mode === 'refused') return res.writeHead(401).end(form);
    if (mode === 'external') return redirect(res, 'http://127.0.0.1:OTHER/out');
    counts.users++;
    save();
    res.setHeader('set-cookie', 'sid=fixture-only; Path=/; HttpOnly');
    return redirect(res, mode === 'back' ? '/' : '/new?private=PRIVATE-REDIRECT');
  }
  if (path === '/unexpected' || path === '/past' || path === '/account') {
    counts.unexpected++;
    save();
    return res.end();
  }
  if (path === '/new' || (path === '/' && session)) {
    counts.visits++;
    if (session) counts.jobs++;
    save();
    return res.end(session ? home : '<button>Guest</button>');
  }
  if (path === '/' && mode === 'back') return redirect(res, '/setup');
  if (path === '/' && mode === 'same') {
    return res.end(form + '<script>document.querySelector("form").onsubmit = e => {' +
      'e.preventDefault(); fetch("/register",{method:"POST"}).then(r => r.text()).then(html => {' +
      'document.body.innerHTML=html; }); };</script>');
  }
  res.end(form);
}).listen(PORT, '127.0.0.1');
if (mode === 'external') http.createServer((req, res) => {
  res.setHeader('content-type', 'text/html');
  res.end('<button>PRIVATE-FOREIGN</button>');
}).listen(OTHER, '127.0.0.1');
"""


def run_case(tmp_path, mode):
    from test_codebase_map_dynamic_app import free_port

    if not BROWSER.is_dir():
        pytest.skip("requires Daodan's Playwright and Chromium")
    server = SERVER.replace("MODE", mode).replace("OTHER", str(free_port()))
    result = explore(tmp_path, BROWSER, {"server.js": server})
    assert app._exploration(tmp_path / "out", 0) == result
    counts = json.loads((tmp_path / "proj/counts.json").read_text())
    [pressed] = [c for page in result["pages"] for c in page["controls"] if c["name"] == "Create account"]
    assert pressed["state"] == "pressed"
    assert result["visits"]["opened"] == result["visits"]["closed"]
    assert "fixture-only" not in json.dumps(result) and "PRIVATE-" not in json.dumps(result)
    return pressed, counts, result


@pytest.mark.parametrize("mode,path", [("back", "/"), ("same", "/"), ("new", "/new")])
def test_read_arrival_in_the_submitting_tab(tmp_path, mode, path):
    pressed, counts, result = run_case(tmp_path, mode)
    assert counts == {"users": 1, "jobs": 1, "submissions": 1, "visits": 1, "unexpected": 0}
    assert "revealed" not in pressed
    arrival = pressed["arrival"]
    assert urlsplit(arrival["url"]).path == path and "?" not in arrival["url"]
    assert [(c["role"], c["name"]) for c in arrival["controls"]] == [
        ("link", "History"), ("link", "Account"), ("button", "Logout")]
    assert all(set(c) == {"role", "name", "occurrence"} for c in arrival["controls"])
    assert not arrival["login"]
    assert result["totals"]["pressed"] == 1
    assert "nothing beyond" not in json.dumps(result["gaps"])


def test_refused_password_submission_still_has_a_login(tmp_path):
    pressed, counts, result = run_case(tmp_path, "refused")
    assert counts["submissions"] == 1 and counts["users"] == counts["jobs"] == 0
    assert pressed["arrival"]["login"]
    assert any(gap["kind"] == "login_not_passed" for gap in result["gaps"])


def test_foreign_page_is_not_read_as_an_arrival(tmp_path):
    pressed, counts, _ = run_case(tmp_path, "external")
    assert counts["submissions"] == 1 and "left_the_app" in pressed and "arrival" not in pressed


def test_ordinary_form_keeps_the_clean_visit(tmp_path):
    pressed, _, result = run_case(tmp_path, "ordinary")
    assert "arrival" not in pressed
    assert any(c["name"] == "Guest" for page in result["pages"] for c in page["controls"])


def test_arrival_limits_labels_and_hides_filled_values(tmp_path):
    pressed, _, result = run_case(tmp_path, "labels")
    arrival = pressed["arrival"]
    assert len(arrival["controls"]) == result["limits"]["revealed"]
    assert arrival["omitted"] == 1
    assert arrival["controls"][0]["name"] == "[email] [password]"
    assert "test@example.com" not in json.dumps(result) and "Test-password-1" not in json.dumps(result)


@pytest.mark.parametrize("field", ["handler_id", "ref", "state", "joined"])
def test_arrival_cannot_supply_a_handler_an_action_or_a_live_reference(tmp_path, field):
    control = {"role": "button", "name": "Save", "occurrence": 0, field: "foreign"}
    press = {"role": "button", "name": "Submit", "arrival": {"url": "/", "login": False, "controls": [control]}}
    data = {"pages": [{"url": "/setup", "controls": [press]}]}
    (tmp_path / "explore-0.json").write_text(json.dumps(data))
    assert app._exploration(tmp_path, 0) is None


# A shop behind a login: `/` sends to it, `/orders` too, and the menu is only for who has entered. `same`: the page of the login shows
# the shop at its own address. `http`: the browser's own login.
SHOP = r"""
const http = require('node:http'), fs = require('node:fs');
const mode = 'MODE', user = 'ada@shop.test', password = 'S3cret&shop';
fs.writeFileSync('env.json', JSON.stringify(Object.keys(process.env).filter(key => key.startsWith('DAODAN_LOGIN'))));
const form = '<form method="post" action="/login"><input aria-label="Email" type="email" autocomplete="username" required>' +
  '<input aria-label="Password" type="password" autocomplete="current-password" required><button>Sign in</button></form>';
const inside = '<a href="/orders">Orders</a><button>Refresh</button>';
http.createServer((req, res) => {
  const path = req.url.split('?')[0];
  const entered = mode === 'http' ? req.headers.authorization === 'Basic ' + Buffer.from(user + ':' + password).toString('base64')
    : req.headers.cookie === 'sid=shop';
  res.setHeader('content-type', 'text/html');
  if (mode === 'http' && !entered) return res.writeHead(401, { 'www-authenticate': 'Basic realm="shop"' }).end('no');
  if (path === '/login' && req.method === 'POST') {
    let body = '';
    req.on('data', part => { body += part; }).on('end', () => {
      const given = Object.values(Object.fromEntries(new URLSearchParams(body)));
      fs.appendFileSync('logins', '1');
      if (given[0] !== user || given[1] !== password) return res.end(form);
      res.writeHead(303, { location: mode === 'same' ? '/login' : '/', 'set-cookie': 'sid=shop; Path=/; HttpOnly' }).end();
    });
    return;
  }
  if (!entered) return path === '/login' ? res.end(form) : res.writeHead(303, { location: '/login' }).end();
  res.end(path === '/orders' ? '<button>Ship order</button>' : inside);
}).listen(PORT, '127.0.0.1');
""".replace('type="email" ', 'type="email" name="u" ').replace('type="password" ', 'type="password" name="p" ')


def enter(tmp_path, mode, password="S3cret&shop"):
    if not BROWSER.is_dir():
        pytest.skip("requires Daodan's Playwright and Chromium")
    result = explore(tmp_path, BROWSER, {"server.js": SHOP.replace("MODE", mode)}, env={
        "DAODAN_LOGIN_USER": "ada@shop.test", "DAODAN_LOGIN_PASSWORD": password})
    assert app._exploration(tmp_path / "out", 0) == result
    assert json.loads((tmp_path / "proj/env.json").read_text()) == []  # the program never gets them
    assert password not in json.dumps(result) and "ada@shop.test" not in json.dumps(result)
    return result, {c["name"] for page in result["pages"] for c in page["controls"]}


@pytest.mark.parametrize("mode", ["redirect", "same", "http"])
def test_with_the_persons_login_the_pages_behind_it_are_explored(tmp_path, mode):
    result, seen = enter(tmp_path, mode)
    assert {"Refresh", "Ship order"} <= seen
    assert not [gap for gap in result["gaps"] if gap["kind"] == "login_not_passed"]
    assert result["visits"]["opened"] == result["visits"]["closed"]


@pytest.mark.parametrize("mode, kind", [("redirect", "form"), ("same", "form"), ("http", "http")])
def test_a_wrong_password_leaves_the_login_to_be_asked_again(tmp_path, mode, kind):
    _, seen = enter(tmp_path, mode, "wrong-password")
    start = {"root": ".", "declared_in": "package.json#scripts.start", "argv": ["node", "server.js"]}
    _, gaps = app._explore_extra_outcome(start, 0, {}, tmp_path / "out")  # as the app's outcome has them
    [wall] = start_dialogue.walls({"gaps": gaps}, start)
    assert wall["kinds"] == [kind] and wall["examples"] and "Refresh" not in seen


def test_a_text_is_shortened_after_the_host_has_masked_it(tmp_path):
    """A page's error holds a private value across the length the record keeps of it."""
    from daodan.core import container

    if not BROWSER.is_dir():
        pytest.skip("requires Daodan's Playwright and Chromium")
    value = "-".join(("zq7", "value", "0123456789", "abcdef"))
    page = ("const http = require('node:http');\nhttp.createServer((req, res) => res.writeHead(200, {'content-type': 'text/html'})"
            ".end('<button>Go</button><script>throw new Error(\"" + "x" * 180 + " " + value + "\")</script>')).listen(PORT, '127.0.0.1');")
    explore(tmp_path, BROWSER, {"server.js": page})
    kept = tmp_path / "out/explore-0.json"
    kept.write_text(container.masker({".env": {"SHOP_VALUE": value}})(kept.read_text()))  # as a run's copy is masked
    result = app._exploration(tmp_path / "out", 0)
    [error] = result["pages"][0]["errors"]
    assert len(error) <= 200 and error.endswith("SHOP_VALUE]")
    assert not [size for size in range(4, len(value) + 1) if value[:size] in kept.read_text() + json.dumps(result)]


WINDOW = """const { pressWindow, readWindow } = require(process.argv.at(-2)), said = process.argv.at(-1);
const save = { role: 'push button', name: 'Save', actions: ['click'], path: [0, 0] };
const recorder = { mark: async () => ({ ok: true, sites: [] }) };
const ask = async (_args, _limit, reader) => reader === 'window_probe.py' ? { id: '0x1' } : { pressed: false, failed: said };
const read = async (_args, _limit, reader) => reader === 'window_tk.py' ? { failed: said } : { apps: 1, nodes: 1, controls: [] };
(async () => console.log(JSON.stringify({ reading: await readWindow(7, read),
  ...await pressWindow({ controls: [save] }, recorder, { ended: null }, 'Shop', ask, undefined, '0x1') })))();
"""


def test_what_a_window_says_of_a_failure_is_shortened_after_the_host_has_masked_it(tmp_path):
    """The driver of a window writes a reader's failure and a press's with a private value across the lengths kept."""
    from daodan.core import container
    from daodan.core.dynamic import runner

    if not shutil.which("node"):
        pytest.skip("needs node")
    value = "-".join(("zq7", "value", "0123456789", "abcdef"))
    said = "x" * 305 + " " + value + " " + "y" * 55 + " " + value  # the value across 320 and across 400
    done = subprocess.run(["node", "-e", WINDOW, "--", str(app.DRIVER), said], capture_output=True, text=True, timeout=30,
                          check=True)
    mask, found = container.masker({".env": {"SHOP_VALUE": value}}), json.loads(done.stdout.strip().splitlines()[-1])
    (tmp_path / "window-0.json").write_text(mask(json.dumps(found.pop("reading"))))
    (tmp_path / "explore-0.json").write_text(mask(json.dumps(found)))
    reason = app._exploration(tmp_path, 0)["pages"][0]["controls"][0]["reason"]
    failed = runner.checked_json(tmp_path / "window-0.json", app.WINDOW_READING)["tk_failed"]
    assert len(reason) == 320 and "[.env:" in reason and failed.count("SHOP_VALUE") == 2
    kept = "".join(one.read_text() for one in tmp_path.iterdir()) + reason
    assert not [size for size in range(4, len(value) + 1) if value[:size] in kept]
