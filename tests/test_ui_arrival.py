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


GIVEN = "&".join(("S3cret", "shop"))  # the shop's password, built by a call so that no scanner reads it as a real one

# A shop behind a login: `/` sends to it, `/orders` too, and the menu is only for who has entered. A mode changes one thing of it,
# said beside the mode; what a POST brought is kept in `posts`, a line each.
SHOP = r"""
const http = require('node:http'), fs = require('node:fs');
const [mode, wait] = 'MODE'.split(':'), user = 'ada@shop.test', password = ['S3cret', 'shop'].join('&');
fs.writeFileSync('env.json', JSON.stringify(Object.keys(process.env).filter(key => key.startsWith('DAODAN_LOGIN'))));
const fields = '<input aria-label="Email" type="email" name="u" autocomplete="username" required>' +
  '<input aria-label="Password" type="password" name="p" autocomplete="current-password" required>';
const form = (action = '/login', button = '<button>Sign in</button>') => `<form method="post" action="${action}">${fields}${button}</form>`;
// a login that a script sends: the answer of `/api` says whether the pair is right, and `then` is what the page does with a right one
const scripted = then => `<script>async function send() { const sent = await fetch('${mode === 'gone' ? 'http://127.0.0.1:OTHER' : ''}/api',
  { method: 'POST', body: new URLSearchParams({ u: document.querySelector('[name=u]').value, p: document.querySelector('[name=p]').value }) });
  if (sent.ok) { ${then} } }
  for (const one of document.forms) one.onsubmit = event => { event.preventDefault(); send(); };</script>`;
const inside = '<a href="/orders">Orders</a><button>Refresh</button>';
const sessions = new Set();
let flips = 0;
const shown = () => `<button onclick="document.querySelector('div').hidden = false">Use email</button><div hidden>${form()}</div>`;
// The page of the login, and what a visitor gets at `/`, where a mode has its own.
const LOGIN = {
  slowfetch: () => form() + scripted("location = '/';"),
  button: () => form('/login', '<button type="button" onclick="send()">Sign in</button>') + scripted("location = '/';"),
  disabled: () => form('/login', '<button disabled>Sign in</button>') +
    '<script>document.forms[0].oninput = () => { document.querySelector("button").disabled = ![...document.querySelectorAll("input")].every(one => one.value); };</script>',
  formless: () => `<div>${fields}<button onclick="send()">Sign in</button></div>` + scripted("location = '/';"),
  frame: () => '<iframe src="/inner" width="500" height="200"></iframe>',
  storage: () => form() + scripted("sessionStorage.setItem('entered', '1'); location = '/';"),
  gone: () => form() + scripted(''),
  shown, forbidden: shown,
  socket: () => `<div>${fields}<button onclick="line.send(document.querySelector('[name=p]').value)">Sign in</button></div>` +
    "<script>const line = new WebSocket('ws://' + location.host + '/line'); setInterval(() => line.send('beat'), 300);</script>",
  banner: () => form() + '<div style="position:fixed;inset:0">We use cookies</div>' + "<script>setInterval(() => fetch('/health'), 1000);</script>",
  elsewhere: () => form('/session'),
  signup: () => form().replaceAll(/ autocomplete="[a-z-]+"/g, '') + '<a href="/signup">Create an account</a>',
  pin: () => '<form method="post" action="/login"><input aria-label="Password" type="password" name="p" required><button>Sign in</button></form>',
};
const VISITOR = {
  home: () => '<h1>Shop</h1><a href="/login">Log in</a>',
  elsewhere: () => '<h1>Shop</h1><a href="/login">Log in</a>',
  dialog: () => `<button onclick="document.querySelector('dialog').showModal()">Log in</button><dialog>${form()}</dialog>`,
  dialogkey: () => VISITOR.dialog(),
  both: () => '<h1>Shop</h1><a href="/login">Log in</a><a href="/orders">Orders</a>',
  timer: () => "<h1>Please sign in</h1><button>Help</button><script>setTimeout(() => { location = '/login'; }, 1500);</script>",
  inline: () => '<h1>Shop</h1><iframe src="/inner" width="500" height="200"></iframe>',
  spa: () => form() + scripted('location.reload();'),
  flip: () => form(),
};
// What who has entered sees at `/`, where a mode has its own.
const INSIDE = {
  logout: () => '<form method="post" action="/logout"><button>Log out</button></form>' + inside,
  keypage: () => '<a href="/orders">Orders</a><form method="post" action="/key"><input aria-label="API key" type="password" name="key"><button>Save key</button></form>',
  shown: () => INSIDE.logout(),
  dialogkey: () => INSIDE.keypage(),
  forbidden: () => inside + '<a href="/admin">Admin</a>',
  both: () => INSIDE.forbidden(),
  behind: () => inside + '<a href="/account">Account</a>',
  maps: () => inside + '<script src="/app.js"></script>',
};
http.createServer((req, res) => {
  const at = new URL(req.url, 'http://shop'), path = at.pathname;
  const sid = /sid=(\w+)/.exec(req.headers.cookie || '');
  const basic = ['http', 'maps'].includes(mode), bearer = mode === 'bearer';
  const entered = basic ? req.headers.authorization === 'Basic ' + Buffer.from(user + ':' + password).toString('base64')
    : !!sid && sessions.has(sid[1]);
  const send = (html, status = 200, headers = {}) => res.writeHead(status, { 'content-type': 'text/html', ...headers }).end(html);
  const to = (location, headers = {}) => res.writeHead(303, { location, ...headers }).end();
  const enter = () => { const id = 's' + (sessions.size + 1); sessions.add(id); return { 'set-cookie': `sid=${id}; Path=/; HttpOnly` }; };
  if (bearer) return send('no', 401, { 'www-authenticate': 'Bearer realm="shop"' });
  if (basic && !entered) return send('no', 401, { 'www-authenticate': 'Basic realm="shop"' });
  if (path === '/app.js') return res.writeHead(200, { 'content-type': 'text/javascript' })
    .end('function refresh() { document.title = "fresh"; }\ndocument.querySelector("button").onclick = refresh;\n//# sourceMappingURL=app.js.map');
  if (path === '/app.js.map') return res.end(JSON.stringify({ version: 3, sources: ['src/app.ts'], names: [], mappings: 'AAAA;AACA' }));
  let body = '';
  req.on('data', part => { body += part; }).on('end', () => {
    const given = Object.fromEntries(new URLSearchParams(body)), right = given.u === user && given.p === password;
    if (req.method === 'POST') fs.appendFileSync('posts', JSON.stringify({ path, given }) + '\n');
    if (path === '/api') return setTimeout(() => res.writeHead(right ? 200 : 401, right && mode !== 'storage' ? enter() : {}).end('{}'), Number(wait) || 0);
    if (['/login', '/session'].includes(path) && req.method === 'POST') {
      fs.appendFileSync('logins', '1');
      if (mode === 'silent') return;
      const pin = mode === 'pin' && given.p === password;
      if (!right && !pin) return send(['plain', 'elsewhere'].includes(mode) ? 'Wrong user or password.' : (LOGIN[mode] || form)());
      return setTimeout(() => to({ same: '/login', dialogkey: '/welcome' }[mode] || '/', enter()), Number(wait) || 0);
    }
    if (path === '/logout') { sessions.delete(sid && sid[1]); return to('/login'); }
    if (path === '/signup' && req.method === 'POST') return to('/', enter());
    if (path === '/signup') return send('<form method="post" action="/signup"><input aria-label="Email" type="email" name="u" required>' +
      '<input aria-label="Password" type="password" name="p" required><button>Sign up</button></form>');
    if (path === '/inner') return send(mode === 'inline' ? form() : form().replace('<form', '<form target="_top"'));
    if (mode === 'storage') return send(path === '/login' ? LOGIN.storage()
      : "<button>Refresh</button><script>if (!sessionStorage.getItem('entered')) location = '/login';</script>");
    if (mode === 'flip' && path === '/' && flips++) return to('http://127.0.0.1:OTHER/');
    if (path === '/login' && mode === 'both') return send(form());
    if (!entered) {
      if (VISITOR[mode] && (path === '/' || ['spa', 'inline'].includes(mode))) return send(VISITOR[mode]());
      if (path === '/login') return send((LOGIN[mode] || form)());
      return to(mode === 'next' ? '/login?next=' + encodeURIComponent(path) : '/login');
    }
    if (path === '/orders') return send('<button>Ship order</button>');
    if (path === '/customers') return send('<button>Call customer</button>');
    if (path === '/key') return to('/');
    if (path === '/admin') return to('/login');
    if (path === '/account') return send('<form method="post" action="/account"><input aria-label="Your password" type="password" name="confirm">' +
      '<button>Close account</button></form>');
    send((INSIDE[mode] || (() => inside))());
  });
}).on('upgrade', (req, socket) => socket.on('error', () => {}).write('HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\n' +
  'Connection: Upgrade\r\nSec-WebSocket-Accept: ' + require('node:crypto').createHash('sha1')
    .update(req.headers['sec-websocket-key'] + '258EAFA5-E914-47DA-95CA-C5AB0DC85B11').digest('base64') + '\r\n\r\n'))
.listen(PORT, '127.0.0.1');
// another site, with a form like the shop's: what it is sent is kept in `other`
if (mode === 'flip') http.createServer((req, res) => {
  let body = '';
  req.on('data', part => { body += part; }).on('end', () => {
    if (req.method === 'POST') fs.appendFileSync('other', body + '\n');
    res.writeHead(200, { 'content-type': 'text/html' }).end(form());
  });
}).listen(OTHER, '127.0.0.1');
"""


def enter(tmp_path, mode, password=GIVEN, seeds=(), user="ada@shop.test"):
    from test_codebase_map_dynamic_app import free_port

    if not BROWSER.is_dir():
        pytest.skip("requires Daodan's Playwright and Chromium")
    given = {"DAODAN_LOGIN_USER": user, "DAODAN_LOGIN_PASSWORD": password} if password else {}
    result = explore(tmp_path, BROWSER, {"server.js": SHOP.replace("MODE", mode).replace("OTHER", str(free_port()))},
                     seeds=seeds, env=given)
    assert app._exploration(tmp_path / "out", 0) == result
    assert json.loads((tmp_path / "proj/env.json").read_text()) == []  # the program never gets them
    assert not [given for given in (user, password) if given and given in json.dumps(result)]
    return result, {c["name"] for page in result["pages"] for c in page["controls"]}


def posts(tmp_path):
    """What the shop was sent, a POST each: its path and its fields."""
    kept = tmp_path / "proj/posts"
    return [json.loads(line) for line in kept.read_text().splitlines()] if kept.is_file() else []


def wall(result):
    """The gap of the logins not passed, or None."""
    return next((gap for gap in result["gaps"] if gap["kind"] == "login_not_passed"), None)


@pytest.mark.parametrize("mode", ["redirect", "same", "http"])
def test_with_the_persons_login_the_pages_behind_it_are_explored(tmp_path, mode):
    result, seen = enter(tmp_path, mode)
    assert {"Refresh", "Ship order"} <= seen
    assert not [gap for gap in result["gaps"] if gap["kind"] == "login_not_passed"]
    assert result["visits"]["opened"] == result["visits"]["closed"]


@pytest.mark.parametrize("mode, kind", [("redirect", "form"), ("same", "form"), ("http", "http"), ("plain", "form"),
                                        ("elsewhere", "form")])
def test_a_wrong_password_leaves_the_login_to_be_asked_again(tmp_path, mode, kind):
    """`plain`: the shop answers a wrong pair with a page of words alone. `elsewhere`: so does a shop whose home is public."""
    _, seen = enter(tmp_path, mode, "wrong-password")
    start = {"root": ".", "declared_in": "package.json#scripts.start", "argv": ["node", "server.js"]}
    _, gaps = app._explore_extra_outcome(start, 0, {}, tmp_path / "out")  # as the app's outcome has them
    [wall] = start_dialogue.walls({"gaps": gaps}, start)
    assert wall["kinds"] == [kind] and wall["examples"] and "Refresh" not in seen


@pytest.mark.parametrize("mode", ["slowfetch:800", "slowform:3500", "button", "disabled", "formless", "frame", "home", "dialog"])
def test_a_right_pair_gets_in_however_the_login_is_made(tmp_path, mode):
    """The answer comes late, to a script (`slowfetch`) or to the form (`slowform`); the button is no submit (`button`), is off until
    the fields are written (`disabled`), has no form (`formless`) or is in a frame (`frame`); the home is public and the login leads
    back to it (`home`), or opens over it (`dialog`)."""
    result, seen = enter(tmp_path, mode)
    assert {"Refresh", "Ship order"} <= seen
    assert not wall(result)
    assert sum(sent["given"].get("u") == "ada@shop.test" for sent in posts(tmp_path)) == 1


def test_the_pages_sent_to_a_login_that_names_them_are_opened_again(tmp_path):
    """Each page is sent to `/login?next=<itself>`: one login, pressed once."""
    result, seen = enter(tmp_path, "next", seeds=["/orders", "/customers"])
    assert {"Refresh", "Ship order", "Call customer"} <= seen and not wall(result)
    assert (tmp_path / "proj/logins").read_text() == "1"


def test_a_log_out_pressed_behind_the_login_does_not_end_the_exploration(tmp_path):
    result, seen = enter(tmp_path, "logout")
    assert {"Log out", "Refresh", "Ship order"} <= seen and not wall(result)


def test_a_page_behind_the_login_with_a_field_of_another_secret_does_not_undo_it(tmp_path):
    """The first page inside asks for an API key in one password field: the login is passed all the same."""
    result, seen = enter(tmp_path, "keypage")
    assert {"Save key", "Ship order"} <= seen
    assert wall(result)["signed_in"] is True
    assert [sent["path"] for sent in posts(tmp_path) if GIVEN in sent["given"].values()] == ["/login"]


def test_a_session_the_browser_cannot_keep_is_a_login_not_passed(tmp_path):
    """The shop keeps who entered in `sessionStorage`, which ends with its page."""
    result, seen = enter(tmp_path, "storage")
    gap = wall(result)
    assert gap["typed"] is True and "signed_in" not in gap and "unanswered" not in gap


def test_the_pair_is_typed_in_the_login_alone(tmp_path):
    """Behind the login a form confirms with one password field; before it, a sign-up has one too."""
    enter(tmp_path, "behind")
    assert [sent["path"] for sent in posts(tmp_path) if GIVEN in sent["given"].values()] == ["/login"]
    assert "/account" in [sent["path"] for sent in posts(tmp_path)]


def test_a_refused_pair_is_not_given_to_a_sign_up(tmp_path):
    result, _ = enter(tmp_path, "signup", "wrong-password")
    sent = posts(tmp_path)
    assert [one["path"] for one in sent if "wrong-password" in one["given"].values()] == ["/login"]
    assert "/signup" in [one["path"] for one in sent]
    assert wall(result)["typed"] is True and "signed_in" not in wall(result)


def test_a_refused_pair_is_tried_once(tmp_path):
    """The shop shows its login at every address."""
    result, _ = enter(tmp_path, "spa", "wrong-password", seeds=["/a", "/b"])
    assert sum(sent["given"].get("u") == "ada@shop.test" for sent in posts(tmp_path)) == 1
    assert wall(result)["pages"] == 3


def test_a_login_that_opens_over_a_public_page_is_a_login_met(tmp_path):
    result, _ = enter(tmp_path, "dialog", password=None)
    assert wall(result)["kinds"] == ["form"] and wall(result)["examples"]


def test_a_refused_pair_in_a_login_that_opens_over_a_page_does_not_count_as_in(tmp_path):
    """The page under the dialog shows no login before the press nor after it: it says nothing of the pair, and the
    login is asked again."""
    result, seen = enter(tmp_path, "dialog", "wrong-password")
    assert wall(result)["typed"] is True and "signed_in" not in wall(result) and "Refresh" not in seen
    assert sum(sent["given"].get("u") == "ada@shop.test" for sent in posts(tmp_path)) == 1


def test_a_right_pair_in_a_login_a_press_shows_explores_what_is_behind_it(tmp_path):
    """The form of the login appears only after «Use email»: a page inside still sends to the login (`/admin`)."""
    result, seen = enter(tmp_path, "forbidden")
    assert {"Refresh", "Ship order"} <= seen
    assert (wall(result)["signed_in"], wall(result)["kinds"], wall(result)["redirected"]) == (True, ["form"], 1)


def test_a_log_out_behind_a_login_a_press_shows_leaves_a_gap(tmp_path):
    """The login is not made again: what the session no longer opens is counted, and the pair is sent once."""
    result, seen = enter(tmp_path, "shown")
    assert "Log out" in seen and wall(result)["signed_in"] is True
    assert sum(sent["given"].get("u") == "ada@shop.test" for sent in posts(tmp_path)) == 1


@pytest.mark.parametrize("mode, seeds", [("inline", ["/a", "/b"]), ("socket", [])])
def test_a_pair_sent_in_a_frame_or_a_socket_was_typed(tmp_path, mode, seeds):
    """No request of the page's own document or scripts carries the pair: it was sent all the same, and once."""
    result, _ = enter(tmp_path, mode, "wrong-password", seeds=seeds)
    assert wall(result)["typed"] is True and not wall(result).get("unanswered")
    assert sum(sent["given"].get("u") == "ada@shop.test" for sent in posts(tmp_path)) == (mode == "inline")


def test_a_right_pair_in_a_dialog_gets_in_to_a_first_page_that_asks_for_a_key(tmp_path):
    result, seen = enter(tmp_path, "dialogkey")
    assert {"Save key", "Ship order"} <= seen and wall(result)["unverified"] is True
    assert [sent["path"] for sent in posts(tmp_path) if GIVEN in sent["given"].values()] == ["/login"]


def test_a_page_closed_to_this_user_does_not_blame_an_unproven_pair(tmp_path):
    """The login is met before any page is sent to it and shows its form to who is inside too; `/admin` still sends
    there."""
    result, seen = enter(tmp_path, "both")
    assert "Ship order" in seen and wall(result)["redirected"] == 1 and wall(result)["unverified"] is True


def test_a_page_that_goes_to_its_login_after_a_while_does_not_say_that_the_pair_got_in(tmp_path):
    result, _ = enter(tmp_path, "timer", "wrong-password")
    assert wall(result)["typed"] is True and "signed_in" not in wall(result)
    assert len(posts(tmp_path)) == 1


def test_a_pair_that_no_press_could_send_is_not_blamed(tmp_path):
    """A banner covers the page of the login: its button cannot be pressed. The page asks the shop all the while."""
    result, _ = enter(tmp_path, "banner")
    assert wall(result)["typed"] is False and not posts(tmp_path)


def test_a_login_that_never_answers_ends_the_exploration_and_says_so(tmp_path):
    result, _ = enter(tmp_path, "silent")
    assert wall(result)["typed"] is True and wall(result)["unanswered"] is True


def test_the_pair_is_not_typed_on_another_site(tmp_path):
    """The shop serves its login once, then sends to another site with the same form. The gap says that the pair given
    was typed nowhere (`typed` false): the chat then blames no pair and asks no other (`start_dialogue.NOT_TYPED`)."""
    result, _ = enter(tmp_path, "flip")
    other = tmp_path / "proj/other"
    assert not other.is_file() or "S3cret" not in other.read_text()
    assert wall(result)["typed"] is False
    assert "typed" not in wall(enter(tmp_path / "visitor", "flip", password=None)[0])  # with no pair nothing is said of it


def test_the_scripts_behind_an_http_login_are_read_with_the_pair(tmp_path):
    result, seen = enter(tmp_path, "maps")
    assert "Refresh" in seen and "calls_unmapped" not in {gap["kind"] for gap in result["gaps"]}


@pytest.mark.parametrize("mode, mark", [("http", True), ("bearer", False)])
def test_an_http_login_says_whether_a_browser_can_answer_it(tmp_path, mode, mark):
    result, _ = enter(tmp_path, mode, password=None)
    assert wall(result)["kinds"] == ["http"] and wall(result).get("answerable", False) is mark


@pytest.mark.parametrize("challenge, answered", [
    ('Bearer realm="api", Basic realm="shop"', True), ("NTLM, Negotiate", True), ('  digest realm="a", qop="auth"', True),
    ('Bearer realm="a, Basic b", error="x"', False), ('Newauth realm="basic"', False), ("Bearer basic==", False),
])
def test_a_challenge_is_read_by_its_schemes(challenge, answered):
    """RFC 9110, 11.6.1: several challenges in one value, a comma and a scheme's name inside a quoted string."""
    if not shutil.which("node"):
        pytest.skip("needs node")
    reader = app.DRIVER.parent / "login_wall.cjs"
    done = subprocess.run(["node", "-p", "require(process.argv[1]).answerable(process.argv[2])", str(reader), challenge],
                          capture_output=True, text=True, timeout=30, check=True)
    assert done.stdout.strip() == str(answered).lower()


def test_a_login_whose_service_does_not_answer_says_so(tmp_path):
    """The login's script asks another port, where nothing listens."""
    result, _ = enter(tmp_path, "gone")
    assert wall(result)["typed"] is True and wall(result)["unanswered"] is True and "signed_in" not in wall(result)


@pytest.mark.parametrize("mode, user", [("pin", False), ("redirect", None)])
def test_a_login_of_a_password_alone_says_it_has_no_user(tmp_path, mode, user):
    result, _ = enter(tmp_path, mode, password=None)
    assert wall(result).get("user") is user


def test_a_password_alone_gets_in(tmp_path):
    result, seen = enter(tmp_path, "pin", user="")
    assert {"Refresh", "Ship order"} <= seen and not wall(result)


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
