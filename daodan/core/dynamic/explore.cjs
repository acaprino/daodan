'use strict';
// Explores the running app (`docs/architecture/steps/07-run-and-observe.md`, «Active surfaces»). Runs INSIDE the container, behind
// the run's proxy: `node explore.cjs <out dir> <name> <cwd> <port|-> <limit seconds> <command> [seeds json]` starts the app
// (`app.cjs`), opens headless Chromium on it, and for each page reads the controls from Playwright's own accessibility
// tree (`page.ariaSnapshotJSON({mode: 'ai'})`: role, name, ref), presses each once (`page.getByRef`) and records which
// functions of the project ran between the two takes of V8's precise coverage (the counters reset on each take),
// less what a still page runs by itself. The handler of a click is the first function of the project the event
// reaches: Chrome's own breakpoint on the `click` and `submit` events (`DOMDebugger.setEventListenerBreakpoint`), with the
// dependencies and the dev server's scripts blackboxed (`Debugger.setBlackboxPatterns`: the debugger leaves a
// blackboxed script by stepping in, so the pause lands in the project's own function), and the pause's top frame.
// A page that shows a login carries what was seen of it (`login`, from `login_wall.cjs`), and so does a press that sends
// the page to an identity provider; the gap `login_not_passed` counts them. A route that sends elsewhere (`redirected`,
// or `left_the_app`) is not pressed: the page it lands on is explored as itself, once, whatever the routes that lead to it.
// Writes <out dir>/explore-<name>.json.
// Each press starts from a first visit: a browser context of its own, with no storage or cookie of the others (an
// onboarding or a cookie notice that an app remembers would change what the next control meets).
// CPU and memory follow the container's cgroup (runner.shape). The browser needs no separate size flag here.
// The launcher reports a cgroup OOM kill as memory_limit_reached (module_runtime.memory_kills).
// With a pilot (`electron`) the app is not started and waited for: Playwright launches it (`_electron.launch`, the project's own
// binary on its folder), each visit an instance with a profile of its own, and its window's page is explored the same way. With
// `tauri` the app's development command runs for the whole exploration (its first window, its dev server), and each visit is the
// app's program again, in a window driven through WebKit's inspector (`webkit.cjs`).
const crypto = require('node:crypto');
const fs = require('node:fs');
const http = require('node:http');
const net = require('node:net');
const os = require('node:os');
const path = require('node:path');
const { spawn } = require('node:child_process');
const { fileURLToPath } = require('node:url');
const { SourceMap } = require('node:module');
const { chromium, _electron, request: apiRequest } = require(process.env.DAODAN_PLAYWRIGHT || 'playwright-core');
const app = require('./app.cjs');
const loginWall = require('./login_wall.cjs');

// ZAP's isolated path (`daodan/core/dynamic/zap.py`): the launcher gives the router as the only proxy and a file with the
// run's secret. Chromium (Playwright's own `proxy` option, loopback not bypassed) and the script reader (Node's
// `http.Agent` `proxyEnv`, which follows no redirect) then reach the app only through ZAP, and each exchange with the
// app leaves as an HMAC of `[method, url, status]` under the secret, as `zap_reader.digest` computes ZAP's: no URL.
// Without the variable nothing changes.
const ZAP = process.env.DAODAN_ZAP_PROXY ? { server: process.env.DAODAN_ZAP_PROXY, bypass: '<-loopback>',
  secret: fs.readFileSync(process.env.DAODAN_ZAP_SECRET_FILE, 'utf8').trim(), seen: [], reads: [] } : null;
const digest = row => crypto.createHmac('sha256', ZAP.secret).update(JSON.stringify(row)).digest('hex');
const zapAgent = ZAP && new http.Agent({ proxyEnv: { HTTP_PROXY: ZAP.server } });
// One script read through ZAP: its text, or a throw; the read counts among the exchanges ZAP must hold.
const zapGet = address => new Promise((resolve, reject) => {
  http.get(address, { agent: zapAgent, signal: AbortSignal.timeout(6000) }, response => {
    ZAP.reads.push(digest(['GET', new URL(address).href, response.statusCode]));
    const chunks = [];
    response.on('data', chunk => chunks.push(chunk));
    response.on('end', () => response.statusCode === 200 ? resolve(Buffer.concat(chunks).toString('utf8'))
      : reject(new Error('source unavailable')));
    response.on('error', reject);
  }).on('error', reject);
});

// The user and the password the person gave for the app's login (`start_dialogue.py`), taken out of the environment before the app
// starts. They are typed in the fields of a login and nowhere else; what the run brings back is masked by its launcher.
const LOGIN = process.env.DAODAN_LOGIN_PASSWORD ? { user: process.env.DAODAN_LOGIN_USER || '', password: process.env.DAODAN_LOGIN_PASSWORD } : null;
delete process.env.DAODAN_LOGIN_USER;
delete process.env.DAODAN_LOGIN_PASSWORD;

const LIMITS = { pages: 25, presses: 300, seconds: 900, settle: 400, click: 3000, render: 3000, depth: 3, workers: 4, revealed: 30, revealedPresses: 100 };
const PRESS = new Set(['button', 'link', 'tab', 'menuitem', 'menuitemcheckbox', 'menuitemradio', 'switch', 'checkbox', 'radio']);
const VALUE = new Set(['textbox', 'combobox', 'searchbox', 'spinbutton', 'slider']); // they ask for a value: not pressed
const LIBRARY = /\/node_modules\/|\/@vite\/|\/@react-refresh|\/@id\//; // a dependency's or the dev server's own script
const DECLARED = ['a control a press reveals is read after the press and pressed after the presses that show it, up to `depth` deep',
  'a password form submission leads to an in-place observation only. A missing login form does not prove access',
  'a field is filled only to submit the form of a button, with a value of its HTML type (a proposal, not a decision); a field alone is not',
  'the presses of a page run in tabs at once: the answer is the same for an app with no state on a server, and may not be for one that has it',
  'each control is pressed once, from a freshly loaded page',
  'a function that also runs by itself while the page is still is not attributed to a press',
  'a visit counts the responses its browser context reports from the app\'s origin, by network, cache and service worker, ' +
  'and its failed requests: Chromium can fetch without such an event (a worker updating its own script) and a cache hit ' +
  'inside a worker counts as network, so the counts never establish that every exchange was seen'];
const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));
// A text of the app or of Playwright is written whole: the host shortens it after its mask (`app._exploration`), and a value cut here
// would no longer be the one the mask looks for. `FAR` only bounds the file: it is above any message.
const FAR = 20000;

// Where an app's pages are: its HTTP origin; a window that shows a file, or a scheme of the app's own, has none (`null`): the scheme
// and the host.
const originOf = url => { const { origin, protocol, host } = new URL(url); return origin === 'null' ? `${protocol}//${host}` : origin; };
const where = (url, origin) => { // an app page's identity: origin, path and query, no hash
  try { const found = new URL(url, origin); return originOf(found.href) === origin ? origin + found.pathname + found.search : null; }
  catch (error) { return null; }
};

function controlsOf(tree) {
  const found = [], seen = new Map();
  (function walk(nodes) {
    for (const node of Array.isArray(nodes) ? nodes : []) {
      if (!node || typeof node !== 'object') continue;
      if (PRESS.has(node.role) || VALUE.has(node.role)) {
        const key = `${node.role}\0${node.name || ''}`, occurrence = seen.get(key) || 0;
        seen.set(key, occurrence + 1);
        found.push({ role: node.role, name: node.name || '', url: node.url || null, ref: node.ref, occurrence });
      }
      walk(node.children);
    }
  })(tree);
  return found;
}

// The controls once the app has drawn them: an app answers its auth state or its data a while after the load, so the tree
// is read again until `done(found)`, up to `render` ms, and what is there then is what is pressed.
// `done(found, before, calm)`: `before` the count of the read before, `calm` how many reads in a row left it as it was.
async function controlsAfter(page, done) {
  const until = Date.now() + LIMITS.render;
  let found = [], calm = 0;
  for (;;) {
    const before = found.length;
    found = controlsOf(await page.ariaSnapshotJSON({ mode: 'ai' }));
    calm = found.length === before ? calm + 1 : 0;
    if (done(found, before, calm) || Date.now() > until) return found;
    await sleep(250);
  }
}
// Still for a second (4 reads in a row): what a page draws in steps is drawn. The reading a press is compared with must be this one, or the
// controls drawn after it would look like the press revealed them.
const still = (found, before, calm) => found.length > 0 && calm >= 3;

// The function a pause is in, as `{name, url, source, line, start}`: the place it paused at (the handler's first statement) and
// `start`, where the function begins (`callFrame.functionLocation`), both through the script's source map where it has one.
async function handlerOf(read, frame, url) {
  const { map } = await read(url);
  const place = location => {
    const entry = map ? map.findEntry(location.lineNumber, location.columnNumber) : null;
    return entry && entry.originalLine !== undefined
      ? { source: new URL(entry.originalSource, url).pathname, line: entry.originalLine + 1, column: entry.originalColumn }
      : { source: null, line: location.lineNumber + 1, column: location.columnNumber };
  };
  const here = place(frame.location), start = frame.functionLocation ? place(frame.functionLocation) : null;
  return { name: frame.functionName || '(anonymous)', url: new URL(url).pathname, source: here.source, line: here.line,
    ...(start && start.source === here.source ? { start: { line: start.line, column: start.column } } : {}) };
}

// The positions `[i, j]` of a longest common subsequence of two lists, in order.
function align(a, b) {
  const table = Array.from({ length: a.length + 1 }, () => new Array(b.length + 1).fill(0));
  for (let i = a.length - 1; i >= 0; i--) {
    for (let j = b.length - 1; j >= 0; j--) {
      table[i][j] = a[i] === b[j] ? table[i + 1][j + 1] + 1 : Math.max(table[i + 1][j], table[i][j + 1]);
    }
  }
  const pairs = [];
  for (let i = 0, j = 0; i < a.length && j < b.length;) {
    if (a[i] === b[j]) { pairs.push([i, j]); i++; j++; }
    else if (table[i + 1][j] >= table[i][j + 1]) i++;
    else j++;
  }
  return pairs;
}

// The value a field takes so that its form can be submitted: one per HTML input type, none invented. A field the browser still
// refuses (`checkValidity()`: a `pattern`, a `max`) is said in `invalid`, and the form is not forced.
// shortcut: a table by the type the HTML standard names, not a value derived from `pattern` or `step`; when a form is refused for a
// constraint of its own, the entry says which and the form stays unsubmitted. Credentials are not guessed: the value is the same for
// every field of a type, and a login answers with its own refusal. Derive a value from the field's own constraint when `invalid`
// names the same constraint on forms of more than one project of the corpus; credentials stay unguessed until the person gives them.
const VALUES = { email: 'test@example.com', password: 'Test-password-1', url: 'https://example.com/', tel: '0123456789', search: 'test',
  date: '2000-01-01', time: '12:00', 'datetime-local': '2000-01-01T12:00', month: '2000-01', week: '2000-W01' };

// The person's values by the number of the field that takes each, for a form that asks for one password and sets none: the password,
// and the user in the field the page marks (`autocomplete`), else in the only one of text. A form with neither gets no user.
function credentials(fields) {
  const passwords = fields.filter(field => field.type === 'password');
  if (passwords.length !== 1 || passwords[0].tokens.includes('new-password')) return new Map();
  const texts = fields.filter(field => ['text', 'email', 'tel'].includes(field.type));
  const user = texts.find(field => field.tokens.includes('username')) || (texts.length === 1 ? texts[0] : null);
  return new Map([[passwords[0].i, LOGIN.password], ...(user ? [[user.i, LOGIN.user]] : [])]);
}

async function fillForm(page, locator) {
  const fields = await locator.evaluate(button => {
    if (!button.form) return [];
    const skipped = ['hidden', 'submit', 'button', 'reset', 'image', 'file', 'color'];
    const visible = f => (f.checkVisibility
      ? f.checkVisibility({ visibilityProperty: true, opacityProperty: true })
      : (f.offsetWidth > 0 || f.offsetHeight > 0));
    return [...button.form.elements].filter(f => ['INPUT', 'TEXTAREA', 'SELECT'].includes(f.tagName) && !f.disabled && f !== button && !skipped.includes(f.type) && visible(f))
      .map((f, i) => { f.setAttribute('data-daodan-field', String(i));
        const label = f.getAttribute('aria-label') || (f.labels && f.labels[0] && f.labels[0].textContent.trim()) || f.name || f.id || '';
        return { i, type: f.type, name: label, tokens: (f.getAttribute('autocomplete') || '').toLowerCase().split(/\s+/), min: f.min, options: f.tagName === 'SELECT' ? [...f.options].map(o => o.value) : [] }; });
  });
  const given = LOGIN ? credentials(fields) : new Map();
  const filled = [];
  for (const field of fields) {
    const target = page.locator(`[data-daodan-field="${field.i}"]`);
    try {
      if (field.type === 'checkbox' || field.type === 'radio') await target.check({ timeout: LIMITS.click });
      else if (field.type.startsWith('select')) await target.selectOption(field.options.find(value => value) || { index: 0 }, { timeout: LIMITS.click });
      else await target.fill(field.type === 'number' || field.type === 'range' ? (field.min || '1') : (given.get(field.i) ?? VALUES[field.type] ?? 'test'), { timeout: LIMITS.click });
      filled.push({ type: field.type, name: field.name });
    } catch (error) { filled.push({ type: field.type, name: field.name, error: hide(String(error.message).split('\n')[0]).slice(0, FAR) }); }
  }
  const { submit, invalid } = await locator.evaluate(button => ({
    submit: !!button.form && ['submit', 'image'].includes(button.type),
    invalid: button.form ? [...button.form.elements].filter(f => f.willValidate && !f.checkValidity())
      .map(f => ({ name: f.getAttribute('aria-label') || (f.labels && f.labels[0] && f.labels[0].textContent.trim()) || f.name || f.id || '', message: f.validationMessage })) : [],
  }));
  return { filled, invalid, signIn: given.size > 0, passwordSubmit: submit && !invalid.length && filled.some(f => f.type === 'password' && !f.error) };
}

// Reading the current tab retains even in-memory state. Reopening its URL can lose it or repeat a server action.
// Keep this view on the original press, separate from the worklist and the clean visits counted in pages.
async function observeArrival(tab, origin, landed) {
  const controls = await controlsAfter(tab.page, still);
  const evidence = await tab.wall.read();
  if (where(tab.page.url(), origin) !== landed || tab.wall.exit()?.protocol) return null;
  const shown = controls.slice(0, LIMITS.revealed).map(({ role, name, occurrence }) => ({
    role, name: name.replaceAll(VALUES.email, '[email]').replaceAll(VALUES.password, '[password]'), occurrence,
  }));
  return { url: reported(landed), login: !!loginWall.judge({ ...evidence, landed }), controls: shown,
    ...(controls.length > shown.length ? { omitted: controls.length - shown.length } : {}) };
}

const offsetToLine = (text, offset) => { // V8 gives an offset into the script; the source map wants line and column
  const before = text.slice(0, offset), line = before.split('\n').length - 1;
  return [line, offset - (before.lastIndexOf('\n') + 1)];
};

// A port prefix, inherited blob origin or embedded credentials grant no read.
function ownScript(address, origin) {
  try {
    const url = new URL(address);
    return !url.username && !url.password && url.protocol + '//' + url.host === origin;
  } catch { return false; }
}

// Each auxiliary read is a new request. Playwright follows redirects by
// default, without an origin check between hops. Leave such scripts unmapped.
function scriptReader(api, origin) {
  const cache = new Map();
  const get = async from => {
    if (!ownScript(from, origin)) throw new Error('outside the application');
    if (origin === 'file://') return fs.readFileSync(fileURLToPath(from), 'utf8');
    if (ZAP) return zapGet(from);
    const response = await api.get(from, { maxRedirects: 0 });
    if (!response.ok()) throw new Error('source unavailable');
    return response.text();
  };
  return url => {
    // Own the pending read before another tab can request the script or its map.
    // Keep the original result (including an unmapped script) only for this reader.
    if (!cache.has(url)) cache.set(url, (async () => {
      let text = '', map = null;
      const file = origin === 'file://' && ownScript(url, origin);
      try {
        text = await get(url);
        // Source Map v3: when multiple comments exist in a bundle, the last directive governs the file.
        const comments = [...text.matchAll(/\/\/# sourceMappingURL=(\S+)\s*$/gm)];
        const comment = comments.length ? comments[comments.length - 1] : null;
        if (comment) {
          const inline = /^data:application\/json[^,]*;base64,(.+)$/.exec(comment[1]);
          const payload = inline ? Buffer.from(inline[1], 'base64').toString('utf8')
            : await get(new URL(comment[1], url).href);
          map = new SourceMap(JSON.parse(payload));
        }
      } catch (error) { /* a script without its text or map is unmapped */ }
      return { text, map, file };
    })());
    return cache.get(url);
  };
}

// The functions with a count in one take of precise coverage, as `{url, source, line, name, count}`; `source` null
// where no map says the file.
async function ran(cdp, read, origin, unmapped) {
  const { result } = await cdp.send('Profiler.takePreciseCoverage');
  const found = new Map();
  for (const script of result) {
    if (!script.url || !ownScript(script.url, origin) || LIBRARY.test(script.url)) continue;
    const { text, map, file } = await read(script.url);
    for (const fn of script.functions) {
      const range = fn.ranges[0];
      if (!range || range.count === 0) continue;
      let source = null, line = null;
      if (map) {
        const [row, column] = offsetToLine(text, range.startOffset);
        let entry = {};
        for (let c = column; c < column + 60 && entry.originalLine === undefined; c++) entry = map.findEntry(row, c) || {};
        // a map names its sources relative to the script (`useTheme.ts`, `/work/app/src/a.ts`): the path the page served
        if (entry.originalLine !== undefined) { source = new URL(entry.originalSource, script.url).pathname; line = entry.originalLine + 1; }
      }
      if (file && !map) { source = new URL(script.url).pathname; line = offsetToLine(text, range.startOffset)[0] + 1; }
      if (source && LIBRARY.test(`/${source}`)) continue;
      if (!source) unmapped.add(script.url);
      found.set(`${script.url}@${range.startOffset}`, { url: new URL(script.url).pathname, source, line,
        name: fn.functionName || '(anonymous)', count: range.count });
    }
  }
  return found;
}

// A pilot opens the app's page for one visit, with nothing of the visits before: `visit()` gives `{page, context, close}`; `first` is
// the page a visit meets by itself (None for a browser, which is sent to a URL). The browser's is a context of its own, which starts
// from `session`, the cookies and the local storage left by the person's login, once there is one, and answers an HTTP login of the
// app's origin. `keeps`: the pilot takes a session. A token kept only in `sessionStorage`, in IndexedDB or in memory is lost with its page.
async function browserPilot() {
  const browser = await chromium.launch({ headless: true, args: ['--no-sandbox', '--disable-dev-shm-usage'],
    ...(ZAP ? { proxy: { server: ZAP.server, bypass: ZAP.bypass } } : {}) });
  return { first: null, close: () => browser.close(), left: () => [],
    keeps: true,
    visit: async (origin, session) => {
      const context = await browser.newContext({ ...(session ? { storageState: session } : {}),
        ...(LOGIN && web(origin) ? { httpCredentials: { username: LOGIN.user, password: LOGIN.password, origin } } : {}) });
      return { context, page: await context.newPage(), close: () => context.close(), counted: true };
    } };
}

// Electron's: the project's own binary (its `electron` package's path) on the app's folder, with a profile of its own, so that an app
// that allows one instance is not refused the next. A window that does not close in 5 s (a native dialog holds it) is killed.
async function electronPilot(dir, seconds) {
  const executablePath = require(require.resolve('electron', { paths: [dir] })), launched = [], activeVisits = new Set();
  // A new profile fetches the spelling dictionary of its language (with the spell checker off too) from a Google CDN, at a host of
  // another name each time, which nobody could answer for once. Electron's own switches keep it off the run's proxy, the only way out:
  // it goes nowhere, and asks nothing. Everything else goes through the proxy, as the environment says.
  const proxied = process.env.HTTPS_PROXY ? [`--proxy-server=${process.env.HTTPS_PROXY}`, '--proxy-bypass-list=*.gvt1.com'] : [];
  const visit = async () => {
    const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'daodan-electron-'));
    const electron = await _electron.launch({ executablePath, cwd: dir, timeout: seconds * 1000,
      args: ['--no-sandbox', '--disable-dev-shm-usage', `--user-data-dir=${profile}`, ...proxied, dir] });
    const child = electron.process();
    let said = '';
    for (const stream of [child.stdout, child.stderr]) if (stream) stream.on('data', chunk => { said = (said + chunk).slice(-4000); });
    launched.push(child);
    let closed = false;
    const close = async () => {
      if (closed) return;
      closed = true;
      activeVisits.delete(close);
      await Promise.race([electron.close().catch(() => {}), sleep(5000)]);
      if (child.exitCode === null && child.signalCode === null) {
        try { process.kill(-child.pid, 'SIGKILL'); } catch (error) {
          try { child.kill('SIGKILL'); } catch (inner) { /* it is gone */ }
        }
        await Promise.race([new Promise(resolve => child.once('exit', resolve)), sleep(1000)]);
      }
      fs.rmSync(profile, { recursive: true, force: true, maxRetries: 3 });
    };
    activeVisits.add(close);
    try {
      const page = await electron.firstWindow({ timeout: seconds * 1000 });
      await page.waitForLoadState('load', { timeout: 15000 });
      return { page, context: page.context(), close, counted: true };
    } catch (error) { await close(); throw new Error(`${String(error.message).split('\n')[0]} ${app.tail(said)}`); }
  };
  const one = await visit(); // what it opens by itself, and whether it opens at all
  const first = one.page.url();
  await one.close();
  return { first, visit,
    close: async () => { await Promise.all([...activeVisits].map(fn => fn().catch(() => {}))); },
    left: () => launched.filter(child => child.exitCode === null && child.signalCode === null).map(child => `electron ${child.pid}`) };
}

// Tauri's: the app's development command, run as declared, compiles the app and opens its first window; a visit is that program
// again, as `/proc` says it runs (its file, its folder, its environment), with a profile of its own. WebKitGTK gives each an
// inspector on a port of its own. A development window loads the project's dev server, so its scripts carry their source maps; the
// debug information of the Rust code, which nothing here reads, is left out of the compile, and its progress out of the log (Cargo's
// own variables).
async function tauriPilot(dir, seconds, command) {
  const { windowOf, listed } = require('./webkit.cjs');
  const launched = [], activeVisits = new Set(), reserved = new Set(), until = Date.now() + seconds * 1000;
  let portLock = Promise.resolve();
  const free = () => {
    const task = portLock.then(async () => {
      for (let attempt = 0; attempt < 32; attempt += 1) {
        const chosen = await new Promise(resolve => {
          const server = net.createServer();
          server.listen(0, '127.0.0.1', () => { const { port } = server.address(); server.close(() => resolve(port)); });
        });
        if (!reserved.has(chosen)) { reserved.add(chosen); return chosen; }
      }
      throw new Error('could not reserve an unused WebKit inspector port');
    });
    portLock = task.catch(() => {});
    return task;
  };
  const inspector = port => ({ WEBKIT_INSPECTOR_HTTP_SERVER: `127.0.0.1:${port}` });
  const port = await free(), served = app.startApp(dir, command, { ...inspector(port), CARGO_PROFILE_DEV_DEBUG: '0', CARGO_INCREMENTAL: '0',
    CARGO_TERM_PROGRESS_WHEN: 'never' });
  const stop = async () => {
    await Promise.all([...activeVisits].map(fn => fn().catch(() => {})));
    if (!served.stopped) served.stopped = await app.stopApp(served, null);
  };
  try {
    while (!await listed(port)) {
      if (served.ended) throw new Error('it ended before a window opened');
      if (Date.now() > until) throw new Error(`no window in ${seconds} s`);
      await sleep(200);
    }
    const opened = await windowOf(port, 60), first = opened.page.url();
    opened.close();
    // the app is the parent of WebKit's own process for its page
    const [parent] = app.members(served.child.pid, (entry, stat) => (stat.includes('(WebKitWebProces') ? stat.slice(stat.lastIndexOf(')') + 2).split(' ')[1] : null)).filter(Boolean);
    if (!parent) throw new Error('no process of the app shows the window');
    const at = name => fs.readlinkSync(`/proc/${parent}/${name}`), binary = at('exe'), cwd = at('cwd');
    const given = Object.fromEntries(fs.readFileSync(`/proc/${parent}/environ`, 'utf8').split('\0').filter(Boolean).map(line => [line.slice(0, line.indexOf('=')), line.slice(line.indexOf('=') + 1)]));
    const visit = async () => {
      const own = await free(), profile = fs.mkdtempSync(path.join(os.tmpdir(), 'daodan-tauri-'));
      const child = spawn(binary, [], { cwd, detached: true, stdio: ['ignore', 'pipe', 'pipe'],
        env: { ...given, ...inspector(own), XDG_DATA_HOME: `${profile}/data`, XDG_CONFIG_HOME: `${profile}/config`, XDG_CACHE_HOME: `${profile}/cache` } });
      let said = '';
      for (const stream of [child.stdout, child.stderr]) stream.on('data', chunk => { said = (said + chunk).slice(-4000); });
      child.on('error', error => { said += error.message; });
      launched.push(child);
      let ended = false;
      const end = async () => {
        if (ended) return;
        ended = true;
        activeVisits.delete(end);
        if (child.exitCode === null && child.signalCode === null) {
          try { process.kill(-child.pid, 'SIGKILL'); } catch (error) { /* it is gone */ }
          await Promise.race([new Promise(resolve => child.once('exit', resolve)), sleep(1000)]);
        }
        reserved.delete(own);
        fs.rmSync(profile, { recursive: true, force: true, maxRetries: 3 });
      };
      activeVisits.add(end);
      try {
        const { page, context, close } = await windowOf(own, 30);
        return { page, context, close: async () => { close(); await end(); } };
      } catch (error) { await end(); throw new Error(`${error.message} ${app.tail(said)}`); }
    };
    return { first, visit, close: stop,
      left: () => [...launched.filter(child => child.exitCode === null && child.signalCode === null).map(child => `${path.basename(binary)} ${child.pid}`),
        ...(served.stopped ? served.stopped.left : [])] };
  } catch (error) { await stop(); throw new Error(`${app.tail(served.text)}
${error.message}`); }
}

// Keep the full URL for Chromium, deduplication and login detection only. The
// WHATWG parser separates credentials, query and fragment even on relative links.
const reported = (address, base) => {
  if (!address) return null;
  try {
    const parsed = new URL(address, base);
    if (!parsed.host && parsed.protocol !== 'file:') return parsed.protocol;
    parsed.username = parsed.password = parsed.search = parsed.hash = '';
    return parsed.href;
  } catch { return null; }
};

const web = address => { try { return ['http:', 'https:'].includes(new URL(address).protocol); } catch { return false; } };

// What one visit's browser context exchanged with the app's origin, from the context's own events (its pages, popups
// and the service workers Playwright reports) and Chromium's cache events for its page (`Network.requestServedFromCache`,
// `fromDiskCache`): responses by source, failed requests by Chromium's error, requests to another origin. It adds no
// request. The extra `Network` domain keeps no bodies (buffers of 0 bytes), and the context closes with the visit.
// A pilot whose context has no events (Tauri's WebKit window) says `counted: false` by leaving it out: no counts.
async function exchangesOf(context, cdp, origin) {
  const counts = { network: 0, worker: 0, failed: {}, other_origin: 0 }, own = new Map(), cached = new Set(), rows = [];
  context.on('request', request => { if (web(request.url()) && !ownScript(request.url(), origin)) counts.other_origin += 1; });
  context.on('response', response => {
    if (!ownScript(response.url(), origin)) return;
    counts[response.fromServiceWorker() ? 'worker' : 'network'] += 1;
    if (ZAP && !response.fromServiceWorker()) rows.push([response.request().method(), response.url(), response.status()]);
  });
  context.on('requestfailed', request => {
    if (!ownScript(request.url(), origin)) return;
    const why = (request.failure() || {}).errorText || 'failed'; // Chromium's error name, never the address
    counts.failed[why] = (counts.failed[why] || 0) + 1;
  });
  cdp.on('Network.requestWillBeSent', ({ requestId, request }) => {
    if (ownScript(request.url, origin)) own.set(requestId, [request.method, request.url, null]);
  });
  cdp.on('Network.requestServedFromCache', ({ requestId }) => { if (own.has(requestId)) cached.add(requestId); });
  cdp.on('Network.responseReceived', ({ requestId, response }) => {
    if (own.has(requestId)) own.get(requestId)[2] = response.status;
    if (own.has(requestId) && !response.fromServiceWorker && (response.fromDiskCache || response.fromPrefetchCache)) cached.add(requestId);
  });
  await cdp.send('Network.enable', { maxTotalBufferSize: 0, maxResourceBufferSize: 0, maxPostDataSize: 0 });
  // Playwright reports a cache hit as a response too: it is taken out of the network's count.
  // With ZAP, the responses that crossed the network: Playwright's, less one of each the cache served (a multiset difference).
  const crossed = () => {
    const left = rows.map(row => JSON.stringify(row));
    for (const id of cached) { const at = left.indexOf(JSON.stringify(own.get(id))); if (at >= 0) left.splice(at, 1); }
    return left.map(row => digest(JSON.parse(row))).sort();
  };
  return () => ({ ...counts, network: counts.network - cached.size, cache: cached.size, failed: { ...counts.failed },
    ...(ZAP ? { digest: crossed() } : {}) });
}

// Every query this run's browser asked for. Text written out of the VM shows it as `?[query]`: Playwright's errors
// carry the address they failed on, an app logs or throws the URL it was sent. `container.masker` cannot: it runs on
// the host after the copy and knows the values of `.env` files only. Error text and logs have no grammar to parse.
// Each query is replaced as written, longest first so a shorter one never cuts a longer one, and before any text is
// shortened: a cut query no longer equals the one sent.
// shortcut: the query as the browser sent it; one the app prints decoded, without its `?` or cut stays as written. When a report
// is found carrying a sent query in one of those forms, add that form of each query to `QUERIES`, with a test that fails today.
const QUERIES = new Set();
const sent = address => { try { const { search } = new URL(address); if (search.length > 1) QUERIES.add(search); } catch { /* not a URL */ } };
const hide = text => [...QUERIES].sort((a, b) => b.length - a.length).reduce((said, query) => said.split(query).join('?[query]'), String(text));

// The served app's recorder (`app.cjs` serve mode) asked over Daodan's own mark channel, never through ZAP: one TCP
// connection a mark, the request's id echoed back in one JSON line of at most MARK_CAP bytes, within MARK_SECONDS of
// silence, else a missed mark. The first mark only clears the startup sites, which the app does not send back.
const MARK_CAP = 64 * 2 ** 20, MARK_SECONDS = 30;
function remoteRecorder(address) {
  const at = address.lastIndexOf(':'), host = address.slice(0, at), port = Number(address.slice(at + 1));
  let seq = 0, missed = 0, answered = 0;
  const ask = line => new Promise(resolve => {
    const socket = net.connect({ host, port });
    let text = '', settled = false;
    const done = value => { if (!settled) { settled = true; socket.destroy(); resolve(value); } };
    socket.setEncoding('utf8'); // a character split between two reads stays whole
    socket.setTimeout(MARK_SECONDS * 1000, () => done(null));
    socket.on('error', () => done(null));
    socket.on('end', () => done(null));
    socket.on('connect', () => socket.write(`${line}\n`));
    socket.on('data', chunk => {
      text += chunk;
      const end = text.indexOf('\n');
      if (end < 0) return text.length > MARK_CAP ? done(null) : undefined;
      try { done(JSON.parse(text.slice(0, end))); } catch (error) { done(null); }
    });
  });
  return {
    stats: () => ({ missed, answered }),
    async mark() {
      const id = String(seq++), got = await ask(id === '0' ? `${id} clear` : id);
      if (!got || typeof got !== 'object' || got.id !== id || got.ok !== true || !Array.isArray(got.sites)) {
        missed += 1;
        return { ok: false, sites: [] };
      }
      answered += 1;
      const { id: _id, ...said } = got;
      return said;
    },
    stop: () => ask('STOP'),
  };
}

async function explore(ready, out, name, seeds, pilot, running) {
  const started = Date.now(), origin = originOf(ready.address);
  // A served app's channel ends it with STOP whatever happens; it answers marks only where its family has a recorder.
  const remote = process.env.DAODAN_MARKS ? remoteRecorder(process.env.DAODAN_MARKS) : null;
  const recorder = remote ? (process.env.DAODAN_RECORDER === '0' ? null : remote)
    : app.makeRecorder(running, app.appEnv().DYN_INTERVAL_DIR || process.env.DYN_INTERVAL_DIR || null);
  let api;
  try {
    if (recorder) await recorder.mark(); // clear startup sites and verify the recorder responds
    pilot = pilot || await browserPilot();
    api = await apiRequest.newContext();
    await explorePages({ out, name, seeds, pilot, recorder, api, origin, started });
  } finally {
    try { await api?.dispose(); } finally {
      try { await pilot?.close(); } finally { if (remote) await remote.stop(); } // the visit is over: the app may end
    }
  }
}

function cookieNameOf(rawHeader) {
  const first = String(rawHeader || '').split(';', 1)[0];
  const eq = first.indexOf('=');
  if (eq <= 0) return '';
  const name = first.slice(0, eq).trim();
  return name.length > 0 && name.length <= 128
    && /^[\x21\x23-\x27\x2a\x2b\x2d\x2e\x30-\x39\x41-\x5a\x5e-\x7a\x7c\x7e]+$/.test(name)
    ? name : '';
}

function installStorageProbe() {
  const sym = Symbol.for('daodan.store_keys');
  if (window[sym]) return;
  const seen = new Set(), items = [];
  const push = (store, link, rawKey) => {
    if (items.length >= 64 || typeof rawKey !== 'string') return;
    const key = rawKey.trim();
    if (!key || key.length > 128) return;
    const tag = `${store}\0${link}\0${key}`;
    if (seen.has(tag)) return;
    seen.add(tag);
    items.push({ store, link, key });
  };
  const storeOf = target => {
    try {
      if (target === window.localStorage) return 'localStorage';
      if (target === window.sessionStorage) return 'sessionStorage';
    } catch {}
    return null;
  };
  if (typeof Storage === 'function' && Storage.prototype) {
    const origGet = Storage.prototype.getItem;
    const origSet = Storage.prototype.setItem;
    const origRemove = Storage.prototype.removeItem;
    if (typeof origGet === 'function') {
      Storage.prototype.getItem = function (key) {
        const st = storeOf(this);
        if (st && arguments.length > 0) push(st, 'legge', String(key));
        return origGet.apply(this, arguments);
      };
    }
    if (typeof origSet === 'function') {
      Storage.prototype.setItem = function (key) {
        const st = storeOf(this);
        if (st && arguments.length > 0) push(st, 'scrive', String(key));
        return origSet.apply(this, arguments);
      };
    }
    if (typeof origRemove === 'function') {
      Storage.prototype.removeItem = function (key) {
        const st = storeOf(this);
        if (st && arguments.length > 0) push(st, 'scrive', String(key));
        return origRemove.apply(this, arguments);
      };
    }
  }
  if (typeof Document === 'function' && Document.prototype) {
    const desc = Object.getOwnPropertyDescriptor(Document.prototype, 'cookie');
    if (desc && typeof desc.set === 'function') {
      Object.defineProperty(Document.prototype, 'cookie', {
        ...desc,
        set(val) {
          const head = String(val ?? '').split(';', 1)[0];
          const eq = head.indexOf('=');
          if (eq > 0) push('cookies', 'scrive', head.slice(0, eq));
          return desc.set.call(this, val);
        },
      });
    }
  }
  if (typeof CookieStore === 'function' && CookieStore.prototype) {
    const keyFromArg = arg => (typeof arg === 'string' ? arg : arg && typeof arg.name === 'string' ? arg.name : '');
    for (const [method, link] of [['get', 'legge'], ['set', 'scrive'], ['delete', 'scrive']]) {
      const orig = CookieStore.prototype[method];
      if (typeof orig === 'function') {
        CookieStore.prototype[method] = function (first) {
          const name = keyFromArg(first);
          if (name) push('cookies', link, name);
          return orig.apply(this, arguments);
        };
      }
    }
  }
  Object.defineProperty(window, sym, {
    value: () => { seen.clear(); return items.splice(0); },
    configurable: false,
    enumerable: false,
  });
}

const VALID_CLIENT_STORES = new Set(['localStorage', 'sessionStorage', 'cookies']);
const VALID_STORE_LINKS = new Set(['scrive', 'legge']);
async function drainStorageKeys(page, origin) {
  if (!page || typeof page.evaluate !== 'function' || !ownScript(page.url(), origin)) return [];
  const raw = await page.evaluate(() => window[Symbol.for('daodan.store_keys')]?.() || []).catch(() => []);
  if (!Array.isArray(raw)) return [];
  const clean = [], seen = new Set();
  for (const item of raw) {
    if (!item || typeof item !== 'object') continue;
    const { store, link, key } = item;
    if (!VALID_CLIENT_STORES.has(store) || !VALID_STORE_LINKS.has(link) || typeof key !== 'string') continue;
    const trimmed = key.trim();
    if (!trimmed || trimmed.length > 128) continue;
    const tag = `${store}\0${link}\0${trimmed}`;
    if (seen.has(tag)) continue;
    seen.add(tag);
    clean.push({ store, link, key: trimmed });
  }
  return clean;
}

// One sequence per exploration. A new page owns its listeners, so a late event from a closed
// page cannot enter another visit. Only one press runs at a time in each page.
function pressJournal(origin) {
  const run = crypto.randomUUID();
  let pressNumber = 0;
  return (page, wall) => {
    let requests = null, omitted = 0, pendingHeaders = [];
    // Browser request identity survives concurrent requests to the same URL. Only the active press owns a map.
    page.on('request', request => {
      if (!requests) return;
      // Native form submissions are document navigations. Follow only the app's main document.
      if (!['fetch', 'xhr', 'ping'].includes(request.resourceType())
          && !(wall.mainDocument(request) && web(request.url()) && ownScript(request.url(), origin))) return;
      const url = reported(request.url());
      if (!url) return;
      if (requests.size >= 10) { omitted += 1; return; }
      const parsed = new URL(url);
      requests.set(request, { method: request.method(), url, status: 'unanswered',
        path: ['http:', 'https:'].includes(parsed.protocol) ? parsed.pathname : url });
    });
    page.on('response', response => {
      const row = requests?.get(response.request());
      if (!row) return;
      row.status = response.status();
      if (ownScript(response.url(), origin)) {
        const collectCookies = values => {
          const names = [...new Set(values.flatMap(v => String(v).split('\n')).map(cookieNameOf).filter(Boolean))];
          if (names.length) row.cookies_set = names;
        };
        if (typeof response.headerValues === 'function') {
          pendingHeaders.push(
            response.headerValues('set-cookie').then(collectCookies, () => {
              const rawSetCookie = (typeof response.headers === 'function' ? response.headers() : {})['set-cookie'];
              if (rawSetCookie) collectCookies([rawSetCookie]);
            }),
          );
        } else {
          const rawSetCookie = (typeof response.headers === 'function' ? response.headers() : {})['set-cookie'];
          if (rawSetCookie) collectCookies([rawSetCookie]);
        }
      }
    });
    page.on('requestfailed', request => {
      const row = requests?.get(request);
      if (row) row.failed = true;
    });

    return async (recorder, entry, dispatch, gaps) => {
      try {
        const result = await app.interval(recorder, () => {
          requests = new Map();
          omitted = 0;
          pendingHeaders = [];
          entry.run_id = run;
          entry.press_id = ++pressNumber;
          return dispatch();
        }, entry, gaps);
        if (pendingHeaders.length) await Promise.allSettled(pendingHeaders);
        if (result.hit) {
          entry.requests = [...requests.values()];
          if (omitted) entry.requests_omitted = omitted;
        }
        return result;
      } finally { requests = null; pendingHeaders = []; }
    };
  };
}

async function explorePages({ out, name, seeds, pilot, recorder, api, origin, started }) {
  const watch = pressJournal(origin);
  const hit = new Set(), cut = [], visits = { opened: 0, closed: 0 };
  const read = scriptReader(api, origin), unmapped = new Set();
  // A tab is one browser context of its own with its CDP session and what the page did: a press runs in one, from a first visit. The
  // presses of a page are independent, so `LIMITS.workers` tabs take them from the worklist at once.
  const makeTab = () => {
    const tab = { state: { dialogs: [], popups: [], errors: [], frame: null }, session: null, page: null, cdp: null, wall: null,
      exchanges: null };
    // what this visit exchanged so far (`exchangesOf`), on the record or the control it is the visit of
    tab.count = into => { if (tab.exchanges) into.exchanges = tab.exchanges(); };
    const { state } = tab;
    tab.open = async () => { // a clean context: what a first visit meets
      await tab.close();
      Object.assign(tab, { page: null, cdp: null, wall: null, exchanges: null }); // a visit that does not open leaves nothing to read
      const { context, page, counted } = tab.session = await pilot.visit(origin, session);
      visits.opened += 1;
      tab.page = page;
      if (typeof page.addInitScript === 'function') await page.addInitScript(installStorageProbe).catch(() => {});
      tab.wall = loginWall.observe(page, origin);
      const cdp = tab.cdp = await context.newCDPSession(page);
      const scripts = new Map(); // a call frame's `url` is empty in recent Chromium: its script's url comes from `scriptParsed`
      cdp.on('Debugger.scriptParsed', event => scripts.set(event.scriptId, event.url)); // before `enable`, which says those already there
      cdp.on('Debugger.paused', event => { // the first pause of a press names the handler; every pause resumes at once
        const top = event.callFrames[0], url = top && scripts.get(top.location.scriptId);
        if (!state.frame && url && ownScript(url, origin)) state.frame = { frame: top, url };
        cdp.send('Debugger.resume').catch(() => {});
      });
      if (counted) tab.exchanges = await exchangesOf(context, cdp, origin);
      await cdp.send('Profiler.enable');
      await cdp.send('Debugger.enable');
      await cdp.send('Debugger.setBlackboxPatterns', { patterns: [LIBRARY.source] });
      // a context sees its popups' requests too; Tauri's window has no context events, and no popup
      (counted ? context : page).on('request', request => sent(request.url()));
      tab.press = watch(page, tab.wall);
      page.on('dialog', dialog => { state.dialogs.push(dialog.type()); dialog.dismiss().catch(() => {}); });
      page.on('pageerror', error => state.errors.push(hide(error.message).slice(0, FAR)));
      context.on('page', popup => { if (popup !== page) { state.popups.push(reported(popup.url())); popup.close().catch(() => {}); } });
    };
    tab.load = async url => {
      sent(url);
      await tab.open();
      const response = where(tab.page.url(), origin) === url ? null
        : await tab.page.goto(url, { waitUntil: 'load', timeout: 15000 });
      await tab.page.waitForLoadState('networkidle', { timeout: 3000 }).catch(() => {});
      await tab.cdp.send('Profiler.startPreciseCoverage', { callCount: true, detailed: true });
      return typeof response?.status === 'function' ? response.status() : null;
    };
    tab.close = async () => {
      if (ZAP && tab.session && tab.exchanges) ZAP.seen.push(...tab.exchanges().digest);
      if (tab.session) await tab.session.close().then(() => { visits.closed += 1; }, () => {});
      tab.session = null;
    };
    // what the tab's page shows of a login; null where it shows none, or cannot be read any more
    tab.login = async () => {
      try { return loginWall.judge({ ...await tab.wall.read(), landed: where(tab.page.url(), origin) }); }
      catch (error) { return null; }
    };
    return tab;
  };
  const queue = [where(pilot.first || '/', origin), ...seeds.map(seed => where(seed, origin))].filter(Boolean);
  const visited = new Set(), pages = [], gaps = [];
  let session = null, arrived = null; // the person's login, once a press has got past it
  let presses = 0, revealedUsed = 0, handedOff = false;
  // After the person's login: the addresses that had sent to the page of the login are opened again, and that page too where the app
  // shows what follows at the same address. `passed` holds the records of the logins got past.
  const passed = new Set(), sentTo = new Map(), reopened = new Map();
  const enter = (url, record, landed) => {
    const again = [...(sentTo.get(url) || [])];
    for (const one of again) { pages.splice(pages.indexOf(one.record), 1); visited.delete(one.url); }
    if (landed === url) { visited.delete(url); reopened.set(url, record); delete record.login; } else passed.add(record);
    queue.unshift(...again.map(one => one.url), landed);
  };
  while (queue.length) {
    const url = queue.shift();
    if (visited.has(url)) continue;
    if (visited.size >= LIMITS.pages) { hit.add('pages'); break; }
    if ((Date.now() - started) / 1000 > LIMITS.seconds) { hit.add('seconds'); break; }
    visited.add(url);
    const record = reopened.get(url) || { url: reported(url), controls: [], errors: [] };
    if (!reopened.delete(url)) pages.push(record);
    const main = makeTab();
    try {
      const status = await main.load(url);
      if (Number.isInteger(status)) record.status = status;
      if (status >= 400) gaps.push({ kind: 'explore_page_failed', path: record.url,
        detail: `${record.url} returned HTTP ${status}` });
      await main.cdp.send('Profiler.takePreciseCoverage'); await sleep(LIMITS.settle); // a still page's own runs
      const idle = await ran(main.cdp, read, origin, unmapped);
      const controls = await controlsAfter(main.page, still);
      const login = await main.login(), landed = where(main.page.url(), origin);
      if (landed !== url) { // sent elsewhere: an address without its query, which may carry a token
        Object.assign(record, landed ? { redirected: reported(landed) } : { left_the_app: true, ...(login ? { login } : {}) });
        if (landed) {
          queue.push(landed);
          sentTo.set(landed, [...(sentTo.get(landed) || []), { url, record }]);
        }
        main.count(record);
        await main.close();
        continue;
      }
      if (login) record.login = login;
      record.errors = main.state.errors.slice(0, 5);
      if (!controls.length) { // nothing to press: say why (its error, what it shows), not a silence
        // `shows` and the first error are parts of the detail: the host shortens them there too
        const shown = (await main.page.ariaSnapshot().catch(() => '')).replace(/\s+/g, ' ').trim().slice(0, FAR);
        gaps.push({ kind: 'page_without_controls', path: record.url, errors: record.errors, shows: shown, detail: `${record.url} shows no control to press ` +
          `(title "${await main.page.title().catch(() => '')}"): ${record.errors.length ? `its first error: ${record.errors[0]}` : 'no page error'}; ` +
          `it shows: ${shown || 'nothing'}` });
      }
      main.count(record);
      await main.close();
      // A worklist: the page's own controls, then the ones a press reveals (a menu, a dialog), each pressed after the
      // presses that show it, from a page loaded again.
      const sameAs = wanted => c => c.role === wanted.role && c.name === wanted.name && c.occurrence === wanted.occurrence;
      const keyOf = c => `${c.role}\0${c.name}\0${c.occurrence}`;
      const work = controls.map(control => ({ control, path: [], owner: record.controls }));
      const press = async (tab, { control, path, owner }) => {
        const entry = { role: control.role, name: control.name, url: reported(control.url, url), occurrence: control.occurrence,
          ...(path.length ? { opened_by: path.map(step => step.name) } : {}) };
        owner.push(entry);
        if (VALUE.has(control.role)) { Object.assign(entry, { state: 'skipped', reason: 'needs_value' }); return; }
        const target = control.url && where(control.url, origin);
        if (control.url && !target && !control.url.startsWith('#') && !control.url.startsWith('javascript:')) {
          const there = loginWall.provider(control.url, origin); // a link to a provider says so in its address
          Object.assign(entry, { state: 'skipped', reason: 'leaves_the_app', ...(there && there.protocol ? { login: { kind: 'external', ...there } } : {}) }); return;
        }
        const spent = path.length ? revealedUsed >= LIMITS.revealedPresses : presses >= LIMITS.presses; // a budget of its own for the revealed
        if (spent || (Date.now() - started) / 1000 > LIMITS.seconds) {
          hit.add(spent ? (path.length ? 'revealed' : 'presses') : 'seconds'); Object.assign(entry, { state: 'skipped', reason: 'cap' }); return;
        }
        if (path.length) revealedUsed += 1; else presses += 1;
        let loaded = false;
        try {
          loaded = true;
          await tab.load(url);
          const { page, cdp, state } = tab;
          for (const step of path) { // the presses that show this control
            const shown = (await controlsAfter(page, found => found.some(sameAs(step)))).find(sameAs(step));
            if (!shown) throw new Error('not_found_again');
            await fillForm(page, page.getByRef(shown.ref)); // the press that showed it was of a filled form
            await page.getByRef(shown.ref).click({ timeout: LIMITS.click });
            await page.waitForLoadState('networkidle', { timeout: 1500 }).catch(() => {});
            await sleep(LIMITS.settle);
          }
          const before = await controlsAfter(page, (found, prev, calm) => found.some(sameAs(control)) && still(found, prev, calm));
          const now = before.find(sameAs(control));
          if (!now) { Object.assign(entry, { state: 'failed', reason: 'not_found_again' }); return; }
          const locator = page.getByRef(now.ref);
          if (!await locator.isVisible() || !await locator.isEnabled()) { Object.assign(entry, { state: 'skipped', reason: 'not_operable' }); return; }
          const formAction = await locator.evaluate(el => (
            el.form && ['submit', 'image'].includes(el.type)
              ? (el.getAttribute('formaction') || el.form.getAttribute('action') || '')
              : ''
          )).catch(() => '');
          if (formAction && !where(formAction, origin) && !formAction.startsWith('#') && !formAction.startsWith('javascript:')) {
            const there = loginWall.provider(formAction, origin);
            Object.assign(entry, { state: 'skipped', reason: 'leaves_the_app', ...(there && there.protocol ? { login: { kind: 'external', ...there } } : {}) });
            return;
          }
          const form = await fillForm(page, locator); // before the state is reset: what filling runs is not the press's
          if (form.filled.length) Object.assign(entry, { filled: form.filled, invalid: form.invalid });
          // One tab and one observer for both the scripted press and each native gesture that follows.
          const measure = async (entry, from, dispatch, guided = false, pageIdle = idle) => {
            Object.assign(state, { dialogs: [], popups: [], frame: null });
            tab.wall.forget();
            await drainStorageKeys(page, origin);
            for (const eventName of ['click', 'submit']) await cdp.send('DOMDebugger.setEventListenerBreakpoint', { eventName });
            await cdp.send('Profiler.takePreciseCoverage');
            const { hit } = await tab.press(recorder, entry, async () => {
              let delivered;
              try { delivered = await dispatch(); }
              finally {
                for (const eventName of ['click', 'submit']) await cdp.send('DOMDebugger.removeEventListenerBreakpoint', { eventName }).catch(() => {});
              }
              await page.waitForLoadState('networkidle', { timeout: 1500 }).catch(() => {});
              await sleep(LIMITS.settle);
              return delivered;
            }, guided && gaps);
            if (!hit) return null;
            const clientStores = await drainStorageKeys(page, origin);
            const after = await ran(cdp, read, origin, unmapped);
            const calls = [...after].filter(([key]) => !pageIdle.has(key)).map(([, fn]) => fn);
            const landed = where(page.url(), origin), there = tab.wall.exit(); // a provider asked, even one that has not answered yet
            Object.assign(entry, { state: 'pressed', ...(state.frame ? { handler: await handlerOf(read, state.frame.frame, state.frame.url) } : {}), calls,
              ...(clientStores.length ? { client_stores: clientStores } : {}),
              effect: !landed ? 'left_app' : landed !== from ? 'navigated' : 'same_page',
              ...(landed && landed !== from ? { navigated: reported(landed) } : {}),
              ...(!landed ? { left_the_app: reported(page.url()) || true } : {}),
              ...(there && there.protocol ? { login: { kind: 'external', ...there } } : {}),
              ...(state.dialogs.length ? { dialogs: state.dialogs } : {}), ...(state.popups.length ? { popups: state.popups } : {}) });
            return { landed, there };
          };
          const { landed, there } = await measure(entry, url, async () => {
            await locator.click({ timeout: LIMITS.click });
            return true;
          });
          if (form.passwordSubmit) {
            // Neither a fresh GET nor replaying the form for each new control is a safe observation.
            if (landed && !there?.protocol) {
              const arrival = await observeArrival(tab, origin, landed).catch(() => null);
              if (arrival) {
                entry.arrival = arrival;
                if (form.signIn && !arrival.login && pilot.keeps && !session && !arrived) {
                  arrived = { landed, state: await tab.session.context.storageState() };
                }
                // Library pilots can resume this tab after the scripted measurement closes. The CLI has no pilot
                // with this callback. Keep later events out of the form's exchanges and its successful press.
                if (!arrival.login && pilot.onArrival && !handedOff) {
                  handedOff = true;
                  tab.count(entry);
                  loaded = false;
                  // Never enqueue a guided press: the worklist replays the path, including the form.
                  const opened = [...path.map(step => step.name), entry.name];
                  const idleByPage = new Map([[url, new Map(idle)]]);
                  const guidedPress = async ({ role, name, occurrence }, dispatch, onBrowserCalls) => {
                    if (revealedUsed >= LIMITS.revealedPresses || (Date.now() - started) / 1000 > LIMITS.seconds) {
                      hit.add(revealedUsed >= LIMITS.revealedPresses ? 'revealed' : 'seconds');
                      return false;
                    }
                    revealedUsed += 1;
                    const child = { role, name, occurrence, opened_by: [...opened], state: 'failed', reason: 'unverified' };
                    (entry.revealed ||= []).push(child);
                    // A previous guided press may already have left the form's arrival page.
                    const from = where(page.url(), origin);
                    if (!from) return false;
                    // Isolate idle baseline per visited page so timers on a navigated page never pollute the caller's map.
                    let activeIdle = idleByPage.get(from);
                    if (!activeIdle) {
                      await cdp.send('Profiler.takePreciseCoverage'); await sleep(LIMITS.settle);
                      activeIdle = new Map(await ran(cdp, read, origin, unmapped));
                      idleByPage.set(from, activeIdle);
                    }
                    if (!await measure(child, from, dispatch, true, activeIdle)) return false;
                    delete child.reason;
                    opened.push(name);
                    // Send the pilot only a copy of the idle-filtered browser locations and, when the app's recorder
                    // answered both marks, the file and line of each server site (null: no server interval).
                    // The full measurement stays in the normal exploration report.
                    onBrowserCalls?.(child.calls.map(({ source, line, count }) => ({ source, line, count })),
                      Array.isArray(child.server_sites) ? child.server_sites.map(({ file, line }) => ({ file, line })) : null);
                    return true;
                  };
                  try { await pilot.onArrival(page, origin, guidedPress); }
                  catch { gaps.push({ kind: 'explore_page_failed', path: arrival.url,
                    detail: 'The guided visit stopped after the form press.' }); }
                }
              } else gaps.push({ kind: 'explore_page_failed', path: entry.navigated || record.url,
                detail: 'The page changed or could not be read after the password form press. The press was not repeated.' });
            }
            return;
          }
          if (landed && landed !== url) queue.push(landed);
          if (target && target !== url) queue.push(target);
          // what the press drew that the page did not show before; a link navigates or scrolls, it opens nothing
          if (landed === url && control.role !== 'link' && path.length + 1 < LIMITS.depth) {
            const known = new Set(before.map(keyOf));
            const now = await controlsAfter(page, still);
            // A press that leaves the page's structure as it was has drawn it again: a language or theme toggle renames the
            // controls, and may add one (a skip link), and reveals none. A menu keeps the names the page had; a dialog changes the
            // structure, even a modal one that takes the page's controls out of the accessibility tree.
            // shortcut: structure is the role sequence; "as it was" is 90 % of it in common with a quarter of the common controls
            // renamed. A page redrawn into another structure, or with fewer names changed, reads as controls revealed; so does one
            // that is renamed and also shows new controls (a language toggle that draws a section): its renamed controls read as
            // new too, are pressed twice and take places of the per-press cap, which `explore_cap` says when it cuts. Retune the
            // two thresholds from `entry.structure` when toggles or dialogs of more than one project read on the wrong side.
            const roles = list => list.map(c => c.role);
            const pairs = align(roles(before), roles(now));
            const renamed = pairs.filter(([i, j]) => before[i].name !== now[j].name).length;
            const redrawn = roles(before).join() === roles(now).join() ||
              (pairs.length >= 0.9 * Math.max(before.length, now.length) && renamed >= pairs.length / 4);
            entry.structure = { before: before.length, after: now.length, common: pairs.length, renamed, redrawn }; // the numbers of the rule
            const shown = redrawn ? [] : now.filter(c => !known.has(keyOf(c))), fresh = shown.slice(0, LIMITS.revealed);
            if (shown.length > fresh.length) { hit.add('revealed_per_press'); cut.push(`${shown.length - fresh.length} more after "${control.name}"`); }
            if (fresh.length) {
              entry.revealed = [];
              for (const c of fresh) work.push({ control: c, path: [...path, control], owner: entry.revealed });
            }
          }
        } catch (error) {
          // Playwright's call log says why a click waited (`<div id=banner> intercepts pointer events`): keep that line too
          const lines = String(error.message).split('\n').map(line => line.trim()).filter(Boolean);
          const why = lines.find(line => /intercepts pointer events|is not visible|outside of the viewport|is not stable|not enabled/.test(line));
          Object.assign(entry, { state: 'failed', reason: hide(lines[0] + (why ? ` — ${why}` : '')).slice(0, FAR) });
        } finally { if (loaded) tab.count(entry); }
      };
      let active = 0;
      const worker = async () => {
        const tab = makeTab();
        try {
          for (;;) {
            const item = work.shift(); // the entry is made at once, before the press's first wait: the order is the worklist's
            if (item) { active += 1; try { await press(tab, item); } finally { active -= 1; } }
            else if (active === 0) return; // nothing left, and nobody who could add what a press reveals
            else await sleep(50);
          }
        } finally { await tab.close(); }
      };
      await Promise.all(Array.from({ length: recorder ? 1 : LIMITS.workers }, worker));
      if (arrived && !session) { // the page of the login is seen as a first visit sees it: only now does the session begin
        session = arrived.state;
        enter(url, record, arrived.landed);
      }
    } catch (error) {
      const login = main.page ? await main.login() : null; // a page sent to a provider the run cannot reach does not load
      if (login) record.login = login;
      main.count(record);
      await main.close();
      // Playwright's message can include a redirected URL with a token.
      gaps.push({ kind: 'explore_page_failed', path: record.url, detail: `${record.url} did not load: ${error.name}` });
    }
  }
  if (queue.some(item => !visited.has(item))) hit.add('pages');
  if (unmapped.size) gaps.push({ kind: 'calls_unmapped', files: unmapped.size, examples: [...unmapped].slice(0, 5).map(url => reported(url)),
    detail: `${unmapped.size} scripts of the app ran with no source map: their functions are named by script, not by file` });
  if (hit.size) gaps.push({ kind: 'explore_cap', caps: [...hit], detail: `the exploration stopped at its cap (${[...hit].join(', ')}): ` +
    `${LIMITS.pages} pages, ${LIMITS.presses} presses, ${LIMITS.seconds} s, ${LIMITS.revealed} controls revealed by one press` +
    (cut.length ? `; not looked at: ${cut.slice(0, 5).join(', ')}` : '') });
  const flat = list => list.flatMap(c => [c, ...flat(c.revealed || [])]);
  const all = flat(pages.flatMap(item => item.controls));
  const logins = pages.filter(item => item.login && !passed.has(item)), providers = all.filter(c => c.login);
  if (logins.length || providers.length) {
    const kinds = [...new Set([...logins.map(item => item.login.kind), ...providers.map(() => 'external')])].sort();
    const shown = new Set(logins.map(item => item.url));
    const sent = pages.filter(item => shown.has(item.redirected)).length;
    const unmarked = logins.filter(item => item.login.marked === false).length;
    const arrivals = all.filter(c => c.arrival && !c.arrival.login).length;
    gaps.push({ kind: 'login_not_passed', pages: logins.length, of: pages.length, unmarked, redirected: sent, controls: providers.length,
      kinds, examples: [...shown].slice(0, 5), ...(session ? { signed_in: true } : {}),
      detail: `${logins.length} of the ${pages.length} pages reached show a login (${unmarked} by one password field that no token ` +
        `marks as a sign-in: it may be another secret's), ${sent} routes are sent to one and ${providers.length} controls lead to an ` +
        `identity provider (${kinds.join(', ')}): ` +
        (arrivals ? `no login was visible after ${arrivals} password form presses in the same tab. Access was not verified` :
          logins.length + sent === pages.length ? 'nothing beyond the login is explored' : 'what only a signed-in user sees is not explored') });
  }
  if (recorder) {
    const { missed, answered } = recorder.stats();
    if (missed > 0 || answered === 0) {
      gaps.push({ kind: 'call_tree_not_recorded', missed, answered,
        detail: `the app recorder did not answer ${missed} interval signal(s) (${answered} answered): the server call tree was not recorded` });
    }
  }
  const totals = { pages: pages.length, controls: all.length, pressed: all.filter(c => c.state === 'pressed').length,
    skipped: all.filter(c => c.state === 'skipped').length, failed: all.filter(c => c.state === 'failed').length };
  // the multiset ZAP's history must equal: every visit's crossed exchanges and the script reads, as HMACs only
  const passive = ZAP ? { passive: { digest: [...ZAP.seen, ...ZAP.reads].sort(), reads: ZAP.reads.length } } : {};
  fs.writeFileSync(`${out}/explore-${name}.json`, JSON.stringify({ origin, pages, totals, visits, limits: { ...LIMITS, declared: DECLARED }, gaps,
    ...passive },
    (key, value) => typeof value === 'string' ? hide(value) : value));
}

// The whole run of an app a pilot launches: the same record `app.run` writes, `not_launched` where no window opened.
const PILOTS = { electron: electronPilot, tauri: tauriPilot };
async function launched([out, name, cwd, , limit, command], seeds, kind) {
  fs.mkdirSync(out, { recursive: true });
  const started = Date.now(), record = { state: 'not_launched', address: null, port: null };
  let pilot = null, text = '';
  const onSignal = sig => {
    Promise.resolve(pilot ? pilot.close().catch(() => {}) : null).finally(() => process.exit(sig === 'SIGINT' ? 130 : 143));
  };
  process.once('SIGTERM', onSignal);
  process.once('SIGINT', onSignal);
  try {
    try {
      pilot = await PILOTS[kind](cwd, Number(limit), command);
      Object.assign(record, { state: 'ready', address: pilot.first });
      try { await explore({ address: pilot.first }, out, name, seeds, pilot); }
      catch (error) { record.between_error = hide(String(error && error.stack || error)).slice(0, FAR); }
    } catch (error) { text = hide(String(error && error.message || error)); }
    if (pilot) await pilot.close().catch(() => {}); // an exploration that threw did not
    Object.assign(record, { seconds: Math.round((Date.now() - started) / 1000), stopped: 'exited', left: pilot ? pilot.left() : [],
      tail: app.tail(text) });
    fs.writeFileSync(`${out}/app-${name}.log`, text);
    fs.writeFileSync(`${out}/app-${name}.json`, JSON.stringify(record));
  } finally {
    process.removeListener('SIGTERM', onSignal);
    process.removeListener('SIGINT', onSignal);
  }
}

if (require.main === module) {
  const argv = process.argv.slice(2), seeds = JSON.parse(argv[6] || '[]');
  (argv[7] ? launched(argv.slice(0, 6), seeds, argv[7])
    : app.run(argv.slice(0, 6), (ready, out, name, running) => explore(ready, out, name, seeds, null, running), hide))
    .then(() => process.exit(0), error => { console.error('DRIVER FAILED', hide(error && error.stack || error)); process.exit(1); });
}
module.exports = { explore, pressJournal, browserPilot, controlsOf, where, originOf, scriptReader, cookieNameOf, installStorageProbe };
