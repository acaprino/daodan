"""The active Playwright tab after form submission. Only synthetic pages on loopback."""
import json
import os
from pathlib import Path
from urllib.parse import urlsplit

import pytest

from daodan.core.dynamic import app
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
