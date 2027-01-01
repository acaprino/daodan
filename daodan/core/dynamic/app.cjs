'use strict';
// Starts the app the project declares, waits for its port, stops it (plan task 11.2). Runs INSIDE the container,
// under Daodan's Node, over the project's copy:
//   node app.cjs <out dir> <name> <cwd> <port|-> <limit seconds> <command>
// writes <out dir>/app-<name>.json and app-<name>.log; the command is the declared one, run by `sh -c`, never changed.
// With DAODAN_READY_WINDOW=1 the app is ready when it shows a window (`waitWindow`), not when a port answers; under a
// call recorder (`DYN_INTERVAL_DIR` in `DAODAN_APP_ENV`) it then writes the calls of the start in startup-<name>.json,
// and what the window shows in window-<name>.json (`readWindow`: a Tk application answers for itself, the
// accessibility bus for the others). With DAODAN_PRESS_WINDOW=1
// it presses the controls it read, each between two marks of the recorder, and writes explore-<name>.json
// (`pressWindow`), the file the browser's exploration writes for a page.
// `startApp`, `waitReady` and `stopApp` are the exploration's too (it opens the browser between the two).
const fs = require('node:fs');
const http = require('node:http');
const https = require('node:https');
const net = require('node:net');
const { signals } = require('node:os').constants;
const path = require('node:path');
const { execFile, spawn } = require('node:child_process');

const GRACE = 10000; // ms between SIGTERM and SIGKILL of the app's processes
const HTTP_CONFIRM_MS = 1000; // a dev server can answer once while its launcher is already shutting down
// What a dev server prints is a log line, which has no grammar: a regular expression reads the local address it says
// (the process may also publish a listener without printing its address).
const PRINTED = /https?:\/\/(?:localhost|127\.0\.0\.1|\[::1\]):\d+\/?/;
const COLOR = /\x1b\[[0-9;]*m/g; // the log line's colour codes, a log's too
const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));
const WINDOW_READ = 10; // seconds the window reader waits for a toolkit to put its tree on the accessibility bus
// The readers of a window, each run by the system interpreter in isolated mode as the probe is: the accessibility
// bus (Qt, GTK), and Tk's own `send` for the toolkit that puts nothing on the bus. `by` of a reading names its reader.
const WINDOW_READERS = { atspi: 'window_reader.py', tk: 'window_tk.py' };
// The roles whose press is the control's use, the ones `explore.cjs` presses on a page (`PRESS`), in the names
// libatspi gives them (`atspi_role_get_name`). A field that asks a value, a list's row and the window's frame are read
// and not pressed.
// libatspi reports the button role as 'button' or 'push button'. Preserve its spelling for the identity check.
const WINDOW_BUTTONS = Object.freeze(['button', 'push button']);
const WINDOW_ROLES = new Set([...WINDOW_BUTTONS, 'toggle button', 'check box', 'radio button', 'menu item', 'check menu item',
  'radio menu item', 'page tab', 'link']);
// `seconds` is within `app.WINDOW_PRESS`, the launcher's. `settle` is the pause after a press whose reader did not
// wait for the app itself (`ended` of its answer: `window_reader.py` waits, `window_tk.py` asks Tk's loop).
const WINDOW_LIMITS = { presses: 40, seconds: 240, settle: 400 };
// Whether a press reached the app, apart from what it did there: only `not_delivered` proves nothing was sent, so a
// reader that does not say is `uncertain`. The effect is what the reader's wait heard of the GUI, which the calls
// of the interval do not depend on (`docs/plans/esplorazione-ui-guidata-dall-ai/osserva-agisci-verifica.md`).
const DELIVERIES = new Set(['delivered', 'not_delivered', 'uncertain']);
const EFFECTS = { quiet: 'observed', silent: 'not_observed', limit: 'indeterminate' };

// The driver and the app share a fresh X server, so a mapped top-level window belongs to this run.
// The probe uses the system interpreter in isolated mode, independently of the project's venv.
function waitWindow(app, limit) {
  return new Promise(resolve => {
    const probe = execFile('/usr/bin/python3', ['-I', path.join(__dirname, 'window_probe.py'), String(limit)],
      { timeout: (limit + 2) * 1000 }, (error, stdout, stderr) => {
        clearInterval(watch);
        if (app.ended) return resolve({ state: 'exited' });
        if (error?.code === 2) return resolve({ state: 'not_launched', detail: `no visible window in ${limit} s` });
        if (error) return resolve({ state: 'display_failed', detail: failureDetail(stderr || error.message) });
        app.shown = true;
        try { resolve({ state: 'ready', window: JSON.parse(stdout) }); }
        catch (err) { resolve({ state: 'display_failed', detail: err.message }); }
      });
    const watch = setInterval(() => { if (app.ended) probe.kill(); }, 100);
  });
}

// One question to a window reader (`WINDOW_READERS`): its one JSON object, or `{failed}` with why there is none.
function askReader(args, limit, reader = WINDOW_READERS.atspi) {
  return new Promise(resolve => {
    execFile('/usr/bin/python3', ['-I', '-W', 'ignore', path.join(__dirname, reader), ...args],
      { timeout: (limit + 20) * 1000, maxBuffer: 4 * 1024 * 1024 }, (error, stdout, stderr) => {
        if (error) return resolve({ failed: failureDetail(stderr || error.message) });
        try { resolve(JSON.parse(stdout)); } catch (err) { resolve({ failed: err.message }); }
      });
  });
}

// What the app's windows show. Tk is asked first: it says at once whether a Tk application is on the display, while
// the bus is waited for (`limit`) before it is known to hold no tree. Tk's reading is the window's where it has
// controls; one with none (a Qt app that keeps a hidden Tk root) is kept only if the bus has none either. Why Tk's
// reader gave no reading goes with the bus's (`tk_failed`).
// shortcut: one reader per start, so a start with Tk controls and Qt or GTK ones gets Tk's alone; read both when a
// case has them.
async function readWindow(limit, ask = askReader) {
  const tk = await ask(['read'], WINDOW_READ, WINDOW_READERS.tk);
  const answered = tk.apps > 0 && Array.isArray(tk.controls);
  if (answered && tk.controls.length) return tk;
  const bus = await ask([String(limit)], limit, WINDOW_READERS.atspi);
  const has = Array.isArray(bus.controls);
  if (answered && !(has && bus.controls.length)) return tk;
  // The host shortens it after its mask: here it only stays under the half of what `WINDOW_READING` accepts.
  return tk.failed && has ? { ...bus, tk_failed: String(tk.failed).slice(0, 1024) } : bus;
}

// Keep the app's calls between two marks. Even an uncertain dispatch closes the interval.
// A missed/partial boundary cannot separate this gesture from the preceding activity.
// For a guided press (`gaps`) three outcomes stay apart: calls recorded (`server_sites`), a complete
// interval with no call (`server_sites: []`, the recorder answered and the app ran nothing of its own)
// and no complete interval (`call_tree_not_recorded`). A scripted press keeps its report as it was.
async function interval(recorder, dispatch, entry, gaps) {
  const opening = await recorder?.mark();
  let closing, hit;
  try { hit = await dispatch(); }
  finally { closing = await recorder?.mark(); }
  const complete = mark => mark?.ok === true && !mark.unanswered && Array.isArray(mark.sites);
  const recorded = complete(opening) && complete(closing);
  if (hit && recorded) {
    if (Array.isArray(closing.protocol_events) && closing.protocol_events.length) {
      entry.server_protocol = closing.protocol_events;
    }
    if (closing.sites.length) {
      entry.server_sites = closing.sites;
      if (closing.node) entry.server_node = closing.node;
      if (closing.python) entry.server_python = closing.python;
    } else if (gaps) {
      entry.server_sites = [];
    }
  } else if (hit && gaps) {
    gaps.push({ kind: 'call_tree_not_recorded',
      detail: 'No complete interval with recorded calls for the guided press of "' + entry.name + '".' });
  }
  return { hit, recorded };
}

// Presses the controls of a reading, in the tree's order, each between two marks of the recorder: the calls of the
// interval are what the press ran (`server_sites`, as a page's press has them). The result is one page of an
// exploration (`app.EXPLORATION`), `window:/`, so the host places it as it places a page's.
// The batch has one reading. Stop using it as soon as the original window is no longer the sole visible target.
const LOST_WINDOW = {
  multiple_windows: 'more than one window is visible',
  window_unavailable: 'the current window could not be verified',
  window_changed: 'a different window is visible',
};
async function pressWindow(reading, recorder, app, title, ask = askReader, guide, windowId) {
  const controls = [], seen = new Map(), hit = new Set(), gaps = [], started = Date.now();
  let presses = 0, closedBy = null, silent = 0, lost = null;
  async function press(control, proof, dispatch) {
    if (!dispatch && !WINDOW_ROLES.has(control.role)) return false;
    const key = `${control.role}\0${control.name}`, occurrence = guide && !dispatch ? 0 : seen.get(key) || 0;
    seen.set(key, occurrence + 1);
    const entry = { role: control.role, name: control.name, occurrence, state: 'failed' };
    controls.push(entry);
    if (!dispatch && control.states && (control.states.enabled === 'no' || control.states.showing === 'no')) {
      Object.assign(entry, { state: 'skipped', reason: 'not_operable', delivery: 'not_delivered' });
      return false;
    }
    if (app.ended) { Object.assign(entry, { state: 'skipped', reason: 'app_closed' }); return false; }
    const spent = presses >= WINDOW_LIMITS.presses;
    if (spent || (Date.now() - started) / 1000 > WINDOW_LIMITS.seconds) {
      hit.add(spent ? 'presses' : 'seconds'); Object.assign(entry, { state: 'skipped', reason: 'cap' }); return false;
    }
    if (!guide && presses && !lost) {
      const current = windowId && await ask(['--current'], 1, 'window_probe.py');
      if (current?.multiple) lost = 'multiple_windows';
      else if (!current?.id) lost = 'window_unavailable';
      else if (current.id !== windowId) lost = 'window_changed';
    }
    if (lost) {
      Object.assign(entry, { state: 'skipped', reason: lost, delivery: 'not_delivered' });
      return false;
    }
    presses += 1;
    const reader = WINDOW_READERS[reading.by] || WINDOW_READERS.atspi;
    const { hit: pressed, recorded } = await interval(recorder, async () => {
      if (dispatch) {
        if (await dispatch() !== true) { entry.reason = 'unverified'; return false; }
        entry.state = 'pressed';
        return true;
      }
      if (guide && !await proof.current()) { Object.assign(entry, { reason: 'stale', delivery: 'not_delivered' }); return false; }
      const said = await ask(['press', JSON.stringify({ path: control.path, role: control.role, name: control.name })], 10, reader);
      entry.delivery = DELIVERIES.has(said.delivery) ? said.delivery : said.pressed === true ? 'delivered' : 'uncertain';
      if (said.pressed !== true) {
        if (guide && entry.delivery === 'not_delivered') proof.refused?.();
        // whole: the host shortens it after its mask (`app._exploration`); the bound is above any message
        Object.assign(entry, { state: 'failed', reason: String(said.reason || said.failed || 'no answer').slice(0, 20000) });
        return false;
      }
      if (EFFECTS[said.ended]) entry.effect = EFFECTS[said.ended];
      else await sleep(WINDOW_LIMITS.settle);
      if (guide && !await proof.delivered()) { Object.assign(entry, { reason: 'unverified', delivery: 'uncertain' }); return false; }
      Object.assign(entry, { state: 'pressed', action: said.action });
      return true;
    }, entry, guide && gaps);
    if (!pressed) return false;
    if (app.ended) { entry.closed_the_app = true; closedBy = entry; }
    else if (!guide && !recorded) silent += 1;
    return dispatch ? entry : true;
  }
  if (guide) {
    // The guide gets the preserved first reading and this window's reader. No batch after a stop or a lost reply.
    // A Tk screen without buttons can be the confirmation. Do not start a search on a different bus.
    const refresh = reading.by === 'tk' ? () => ask(['read'], WINDOW_READ, WINDOW_READERS.tk)
      : () => ask([String(WINDOW_READ)], WINDOW_READ, WINDOW_READERS.atspi);
    try {
      const point = dispatch => press({ role: 'point', name: 'Visual action' }, null, dispatch);
      const safe = windowId && reading.cut === false && !reading.failed && !reading.tk_failed;
      if (reading.controls.length) {
        // Only a pilot opting into mixed views receives a second dispatch method.
        const visual = safe && reading.apps === 1 && guide.mixed === true ? { windowId, point } : undefined;
        await guide(reading, refresh, (control, proof) => press(control, proof), visual);
      } else if (safe && [0, 1].includes(reading.apps) && typeof guide.empty === 'function') {
        await guide.empty(windowId, point);
      }
    } catch { gaps.push({ kind: 'window_not_explored', detail: 'The guided window visit stopped.' }); }
  } else {
    for (const control of reading.controls) await press(control);
  }
  const count = state => controls.filter(c => c.state === state).length;
  if (lost) {
    const skipped = controls.filter(c => c.state === 'skipped' && c.reason === lost).length;
    gaps.push({ kind: 'window_not_explored', controls: skipped,
      detail: `Pressed ${count('pressed')} of ${controls.length} eligible controls. Skipped ${skipped} because ${LOST_WINDOW[lost]}.` });
  }
  const unpressed = controls.filter(c => c.reason === 'app_closed').length;
  if (closedBy && unpressed) gaps.push({ kind: 'window_not_explored', controls: unpressed,
    detail: `the press of "${closedBy.name}" (${closedBy.role}) ended the app: the ${unpressed} controls after it were not pressed` });
  if (hit.size) gaps.push({ kind: 'explore_cap', caps: [...hit], detail: `the presses stopped at their cap (${[...hit].join(', ')}): ` +
    `${WINDOW_LIMITS.presses} presses, ${WINDOW_LIMITS.seconds} s` });
  if (silent) gaps.push({ kind: 'call_tree_not_recorded', missed: silent,
    detail: `the app recorder did not answer after ${silent} of the ${count('pressed')} presses: their calls were not recorded` });
  return { pages: [{ url: 'window:/', ...(title ? { title } : {}), controls }],
    totals: { pages: 1, controls: controls.length, pressed: count('pressed'), skipped: count('skipped'), failed: count('failed'),
      recorded: controls.filter(c => c.server_sites).length },
    limits: WINDOW_LIMITS, gaps };
}

function appEnv() {
  try {
    const parsed = JSON.parse(process.env.DAODAN_APP_ENV || '{}');
    return parsed && typeof parsed === 'object' && !Array.isArray(parsed) ? parsed : {};
  } catch (error) { return {}; }
}

function startApp(cwd, command, more = {}) {
  const extra = { ...appEnv(), ...more };
  const env = { ...process.env, FORCE_COLOR: '0', NO_COLOR: '1', CI: '1', BROWSER: 'none', ...extra };
  for (const key of ['DAODAN_CONTACT_TAG', 'DAODAN_SERVE', 'DAODAN_SERVE_SECONDS', 'DAODAN_LOGIN_USER', 'DAODAN_LOGIN_PASSWORD']) delete env[key]; // the driver's
  for (const [key, sep] of [['NODE_OPTIONS', ' '], ['PYTHONPATH', path.delimiter]]) {
    if (extra[key] && process.env[key]) env[key] = `${extra[key]}${sep}${process.env[key]}`;
  }
  if (env.DYN_INTERVAL_DIR) fs.mkdirSync(env.DYN_INTERVAL_DIR, { recursive: true });
  // Ignore SIGUSR2 in the wrapper shell and non-recorded helpers; the recorders install their own handler.
  const line = env.DYN_INTERVAL_DIR ? `trap '' USR2\n${command}` : command;
  const child = spawn('sh', ['-c', line], { cwd, env, detached: true, stdio: ['ignore', 'pipe', 'pipe'] });
  const app = { child, text: '', ended: null };
  const LOG_CAP = 512 * 1024;
  for (const stream of [child.stdout, child.stderr]) stream.on('data', chunk => {
    app.text += chunk;
    if (app.text.length > LOG_CAP) app.text = `${app.text.slice(0, 65536)}\n...\n${app.text.slice(-262144)}`;
  });
  child.on('exit', async (code, signal) => {
    // A program can hand its window to a process of its own and end well at once, to give the terminal back (Lapce starts
    // itself again): one that ends well before its window ends with the last of its processes (`members`, which does not
    // find one with a session of its own, as `setsid` gives). After its window, what it leaves is a helper.
    if (code === 0 && !app.shown && process.env.DAODAN_READY_WINDOW === '1') while (members(child.pid).length) await sleep(100);
    app.ended = { code, signal };
  });
  child.on('error', error => { app.text += `${error.message}\n`; app.ended = { code: null, signal: null }; });
  return app;
}

function canConnect(port) { // `localhost` may be IPv4 or IPv6: either answers
  const one = host => new Promise(resolve => {
    const socket = net.connect({ host, port, timeout: 500 });
    socket.on('connect', () => { socket.destroy(); resolve(true); });
    socket.on('error', () => resolve(false));
    socket.on('timeout', () => { socket.destroy(); resolve(false); });
  });
  return Promise.all([one('127.0.0.1'), one('::1')]).then(found => found.some(Boolean));
}

// RFC 9110 15.6.3–5: a gateway may answer while its backend is still starting.
function serving(probe) {
  return probe && ![502, 503, 504].includes(probe.status);
}

function httpProbe(address) {
  const parsed = new URL(address);
  const client = parsed.protocol === 'https:' ? https : http;
  const hosts = parsed.hostname === 'localhost' ? ['127.0.0.1', '::1'] : [parsed.hostname.replace(/^\[|\]$/g, '')];
  return Promise.all(hosts.map(hostname => new Promise(resolve => {
    const request = client.get({ hostname, port: parsed.port, path: parsed.pathname, timeout: 500 }, response => {
      response.destroy();
      resolve({ status: response.statusCode, path: parsed.pathname });
    });
    request.on('timeout', () => request.destroy());
    request.on('error', () => resolve(false));
  }))).then(results => results.find(serving) || results.find(Boolean));
}

function printedAddresses(text) {
  const clean = text.replace(COLOR, '');
  const found = [];
  for (const match of clean.matchAll(new RegExp(PRINTED.source, 'gi'))) {
    try { found.push({ url: new URL(match[0]), text: match[0] }); } catch (error) { /* ignore malformed */ }
  }
  return found;
}

function printedAddress(text) {
  return printedAddresses(text)[0] || null;
}

// procfs identifies LISTEN sockets by inode. A port in a log or a declaration
// selects among the group's listeners. It never grants access to a neighbour.
function listenerPorts(pid, selected = null) {
  if (!pid) return [];
  const owned = new Set();
  for (const member of members(pid, entry => entry)) {
    const dir = `/proc/${member}/fd`;
    let fds;
    try { fds = fs.readdirSync(dir); } catch { continue; }
    for (const fd of fds) {
      try { owned.add(fs.readlinkSync(`${dir}/${fd}`)); } catch { /* descriptor closed */ }
    }
  }
  const ports = new Set(), other = new Set();
  for (const table of ['tcp', 'tcp6']) {
    let rows;
    try { rows = fs.readFileSync(`/proc/net/${table}`, 'utf8'); } catch { continue; }
    for (const row of rows.trim().split('\n').slice(1)) {
      const fields = row.trim().split(/\s+/);
      if (fields[3] !== '0A') continue;
      const [address, port] = fields[1].split(':');
      if (!['00000000', '0100007F', '00000000000000000000000000000000',
            '00000000000000000000000001000000', '0000000000000000FFFF00000100007F',
            '0000000000000000FFFF000000000000'].includes(address.toUpperCase())) continue;
      const number = parseInt(port, 16);
      if (selected && number !== selected) continue;
      (owned.has(`socket:[${fields[9]}]`) ? ports : other).add(number);
    }
  }
  return [...ports].filter(port => !other.has(port)).sort((a, b) => a - b);
}

function listenerPort(pid, selected = null) {
  const ports = listenerPorts(pid, selected);
  return ports.length === 1 ? ports[0] : null;
}

// Keep the address of the last probe so an unhealthy service remains distinguishable from an unknown port.
async function waitReady(app, declared, limit, requireHttp = false) {
  const deadline = Date.now() + limit * 1000;
  let lastProbe = null;
  let answered = null;
  while (Date.now() < deadline) {
    if (app.ended) return { state: 'exited', ...lastProbe };
    // Image starts (--pod) have no process here. Kiri owns their lifecycle.
    const verifyOwner = app.child !== null;
    const allOwned = verifyOwner ? listenerPorts(app.child?.pid, declared) : [];
    const candidates = (!declared || requireHttp) ? printedAddresses(app.text) : [];
    const portOf = item => Number(item.url.port || (item.url.protocol === 'https:' ? 443 : 80));
    const matchedPrinted = verifyOwner ? candidates.find(item => allOwned.includes(portOf(item))) : null;
    let owned = null;
    if (verifyOwner) {
      if (declared) owned = allOwned.includes(declared) ? declared : null;
      else if (matchedPrinted) owned = portOf(matchedPrinted);
      else if (allOwned.length === 1) owned = allOwned[0];
    }
    // Never let an unowned outbound URL logged by the app (e.g. Eureka or an upstream service) mask the port the
    // process actually owns; keep unowned printed URLs only when the start owns no listener yet.
    const fallbackPrinted = (!verifyOwner || (declared ? !owned : !allOwned.length))
      ? candidates[candidates.length - 1] || null : null;
    const printed = matchedPrinted || fallbackPrinted;
    const reportedPort = printed && portOf(printed);
    const selected = declared || (matchedPrinted || !allOwned.length ? reportedPort : null);
    const port = selected || owned;
    if (port) {
      const address = reportedPort === port ? printed.text : `http://localhost:${port}/`;
      lastProbe = { address, port, ...(!selected ? { port_source: 'process' } : {}) };
      if (verifyOwner && owned !== port) lastProbe.unverified_listener = true;
      else {
        const probe = requireHttp && await httpProbe(address);
        if (probe) lastProbe.probe = probe;
        if (requireHttp ? serving(probe) : await canConnect(port)) {
          if (app.ended) return { state: 'exited', ...lastProbe };
          if (verifyOwner && !listenerPorts(app.child.pid, port).includes(port)) lastProbe.unverified_listener = true;
          else {
            if (!requireHttp || answered === address) return { state: 'ready', ...lastProbe };
            answered = address;
            await sleep(HTTP_CONFIRM_MS);
            continue;
          }
        }
      }
    }
    answered = null;
    await sleep(200);
  }
  if (app.ended) return { state: 'exited', ...lastProbe };
  return lastProbe ? { state: 'not_ready', ...lastProbe } : { state: 'no_address' };
}

// The live members of the app's start, from /proc (Linux, the container's; no `ps` to depend on): a zombie is gone,
// not alive. The start is `detached`, so its shell leads a session of its own (setsid). A process may leave the
// shell's group (pnpm 12 gives a script one when it has no terminal: `process_group(0)` in process_tracker.rs) or start
// a session of its own (`setsid` / Node `detached: true`): taking the closure over both `session` and `ppid` keeps
// every live descendant and session member inside the start without ever reaching an unrelated neighbour.
// `pid (name) state ppid pgrp session ...`: the name may hold spaces and parentheses, so read after its last `)`.
function members(pid, about = entry => `${entry} ${fs.readFileSync(`/proc/${entry}/cmdline`, 'utf8').split('\0').join(' ').trim()}`) {
  const root = String(pid);
  const procs = [];
  for (const entry of fs.readdirSync('/proc')) {
    if (!/^\d+$/.test(entry)) continue; // a process folder's name: not a source text
    try {
      const stat = fs.readFileSync(`/proc/${entry}/stat`, 'utf8');
      const [state, ppid, , session] = stat.slice(stat.lastIndexOf(')') + 2).split(' ');
      if (state === 'Z') continue;
      procs.push({ entry, stat, ppid, session });
    } catch (error) { /* it ended while we looked */ }
  }
  const owned = new Set([root]);
  for (let grew = true; grew;) {
    grew = false;
    for (const proc of procs) {
      if (owned.has(proc.entry)) continue;
      if (owned.has(proc.session) || owned.has(proc.ppid)) { owned.add(proc.entry); grew = true; }
    }
  }
  const found = [];
  for (const proc of procs) {
    if (!owned.has(proc.entry)) continue;
    try { found.push(about(proc.entry, proc.stat)); } catch (error) { /* it ended while we looked */ }
  }
  return found;
}

// Signals every process group of the app's session (`members`): the shell's and those its processes made. The number
// of groups reached.
function signal(pid, name) {
  const groups = new Set([String(pid), ...members(pid, (entry, stat) => stat.slice(stat.lastIndexOf(')') + 2).split(' ')[2])]);
  let sent = 0;
  for (const group of groups) {
    try { process.kill(-Number(group), name); sent += 1; } catch (error) { /* the group is gone */ }
  }
  return sent;
}

// `{stopped, left}`: stopped 'exited' (it ended on its own), 'term' (SIGTERM was enough), 'kill' (SIGKILL after GRACE);
// left the processes of its session and the port still answering.
async function stopApp(app, port) {
  const pid = app.child.pid;
  let stopped = 'exited';
  if (members(pid).length) {
    stopped = 'term';
    signal(pid, 'SIGTERM');
    const until = Date.now() + GRACE;
    while (members(pid).length && Date.now() < until) await sleep(100);
    if (members(pid).length) {
      stopped = 'kill';
      signal(pid, 'SIGKILL');
      const killUntil = Date.now() + 1000;
      while (members(pid).length && Date.now() < killUntil) await sleep(50);
    }
  }
  const left = members(pid);
  // the kernel (or the sandbox) closes a dead process's listener a moment later: wait for it before saying it is left
  let open = port && await canConnect(port);
  for (let waited = 0; open && waited < 3000; waited += 200) { await sleep(200); open = await canConnect(port); }
  if (open) left.push(`port ${port} still accepts connections`);
  return { stopped, left };
}

// Keep complete lines for Kiri's output check. The reader shortens the checked diagnostic.
const tail = text => text.replace(COLOR, '').trim().split('\n').slice(-8).map(line => line.trim()).join(' | ');

function failureDetail(text) {
  const end = tail(text);
  // Stack frames at the end of a tool log can push its actual error out of the excerpt.
  const error = text.replace(COLOR, '').split('\n').find(line => /\b(?:\w*Error\b|ERR_[A-Z_]+|fatal:)/i.test(line));
  return error && !end.includes(error.trim()) ? `${error.trim()} | ${end}` : end;
}

// An exec can keep a PID and its ready file while dropping the handler. On Linux, SigCgt
// reports caught signals, with signal 1 in the lowest bit. Never signal on missing evidence.
function catchesMark(pid) {
  const status = fs.readFileSync(`/proc/${pid}/status`, 'utf8');
  const field = status.split('\n').find(line => line.startsWith('SigCgt:'));
  if (!field) return false;
  const caught = BigInt('0x' + field.slice('SigCgt:'.length).trim());
  return (caught & (1n << BigInt(signals.SIGUSR2 - 1))) !== 0n;
}

// Signals the app's registered recorders (SIGUSR2) before and after each press so its recorder writes that interval's sites
// to a numbered file (`interval-<seq>-<pid>*.json`). A recorder that fails to answer leaves `call_tree_not_recorded`;
// a recorded process that does not answer while another does is counted (`unanswered`).
function makeRecorder(running, dir) {
  if (!dir || !running || !running.child || !running.child.pid) return null;
  const pid = running.child.pid;
  let seq = 0, missed = 0, answered = 0;
  const liveReady = () => {
    const group = new Set(members(pid, entry => entry));
    try {
      return fs.readdirSync(dir)
        .filter(file => file.startsWith('ready-'))
        .map(file => file.slice('ready-'.length).split('-')[0])
        .filter(one => group.has(one));
    } catch (error) { return []; }
  };
  const readInterval = id => {
    const prefix = `interval-${id}-`, files = [];
    try {
      for (const name of fs.readdirSync(dir)) {
        if (name.startsWith(prefix) && name.endsWith('.json')) files.push(name);
      }
    } catch (error) { /* dir gone */ }
    return files.sort();
  };
  const mergeSites = files => {
    const merged = new Map(), protocol = new Map();
    let nodeVersion = null, pythonVersion = null;
    for (const file of files) {
      let data;
      try { data = JSON.parse(fs.readFileSync(path.join(dir, file), 'utf8')); } catch (error) { continue; }
      if (data.node) nodeVersion = data.node;
      if (data.python) pythonVersion = data.python;
      for (const site of data.sites || []) {
        const role = site.role || 'call';
        const key = `${site.file}|${site.line}|${site.column}|${site.name}|${role}`;
        let entry = merged.get(key);
        if (!entry) { entry = { ...site, role, callees: new Map() }; merged.set(key, entry); }
        for (const callee of site.callees || []) entry.callees.set(JSON.stringify(callee), callee);
      }
      for (const ev of data.protocol_events || []) {
        if (ev && typeof ev === 'object') protocol.set(JSON.stringify(ev), ev);
      }
    }
    return {
      sites: [...merged.values()].map(entry => ({ ...entry, callees: [...entry.callees.values()] })),
      ...(protocol.size ? { protocol_events: [...protocol.values()] } : {}),
      ...(nodeVersion ? { node: nodeVersion } : {}),
      ...(pythonVersion ? { python: pythonVersion } : {}),
    };
  };
  return {
    stats: () => ({ missed, answered }),
    async mark(wait) {  // `wait`: how long to wait for the intervals, in ms (a press's 2 s by default)
      const id = String(seq++);
      try {
        fs.mkdirSync(dir, { recursive: true });
        fs.writeFileSync(path.join(dir, 'seq.tmp'), id);
        fs.renameSync(path.join(dir, 'seq.tmp'), path.join(dir, 'seq'));
      } catch (error) { missed += 1; return { ok: false, sites: [] }; }
      const expected = [...new Set(liveReady())];
      // SIGUSR2 terminates an uninstrumented server. Never broadcast to the process group.
      let sent = 0;
      for (const target of expected) {
        try {
          if (!catchesMark(target)) continue;
          process.kill(Number(target), 'SIGUSR2');
          sent += 1;
        } catch (error) { /* gone or unverifiable */ }
      }
      if (!sent) { missed += 1; return { ok: false, sites: [] }; }
      const until = Date.now() + (wait || 2000);
      let files = [], got = new Set();
      for (;;) {
        files = readInterval(id);
        got = new Set(files.map(name => name.slice(`interval-${id}-`.length).split(/[-.]/)[0]));
        if (expected.every(one => got.has(one))) break;
        if (Date.now() >= until || running.ended) break;
        const group = new Set(members(pid, entry => entry));
        if (!expected.some(one => group.has(one) && !got.has(one))) break;
        await sleep(25);
      }
      if (!files.length) { missed += 1; return { ok: false, sites: [] }; }
      answered += 1;
      const unanswered = expected.filter(one => !got.has(one)).length;
      return { ok: true, interval: id, ...(unanswered ? { unanswered } : {}), ...mergeSites(files) };
    },
  };
}

// Serve mode (`DAODAN_SERVE`, a passive process app's second start after the execution, `passive_run`): the app
// starts as in `run`, and once it is ready the driver prints `DAODAN-READY <port> <marks>` on its own output and
// answers its mark channel on `127.0.0.1:<marks>` (a port the kernel gives before the app starts): a line `<id>` gets
// `{id, ...recorder.mark()}` in one line, `STOP` ends the visit, as `DAODAN_SERVE_SECONDS` does. One mark at a time.
function listening(server) {
  return new Promise((resolve, reject) => {
    server.once('error', reject);
    server.listen({ host: '127.0.0.1', port: 0 }, () => resolve(server.address().port));
  });
}

async function serve(argv) {
  const seconds = Number(process.env.DAODAN_SERVE_SECONDS) || 600;
  const marks = net.createServer();
  const port = await listening(marks);
  let stop;
  const stopped = new Promise(resolve => { stop = resolve; });
  let turn = Promise.resolve();
  await run(argv, async (ready, out, name, running) => {
    const recorder = makeRecorder(running, appEnv().DYN_INTERVAL_DIR || process.env.DYN_INTERVAL_DIR || null);
    marks.on('connection', socket => {
      let text = '', heard = false;
      socket.setTimeout(10000, () => socket.destroy());
      socket.on('error', () => socket.destroy());
      socket.on('data', chunk => {
        if (heard) return;
        text += chunk;
        const end = text.indexOf('\n');
        if (end < 0) { if (text.length > 64) socket.destroy(); return; }
        heard = true;
        const line = text.slice(0, end).trim();
        if (line === 'STOP') { socket.end(); stop(); return; }
        if (line === 'PORT') { socket.end(`${JSON.stringify({ port: ready.port })}\n`); return; } // Daodan's check
        // an id is a decimal, ` clear` on the mark that only clears the startup sites: a line without grammar
        const asked = /^(\d{1,9})( clear)?$/.exec(line);
        if (!asked) { socket.destroy(); return; }
        turn = turn.then(async () => {
          const said = recorder ? await recorder.mark() : { ok: false, sites: [] };
          socket.end(`${JSON.stringify({ id: asked[1], ...said, ...(asked[2] && said.ok ? { sites: [], protocol_events: [] } : {}) })}\n`);
        }).catch(() => socket.destroy());
      });
    });
    process.stdout.write(`DAODAN-READY ${ready.port} ${port}\n`);
    let timer;
    await Promise.race([stopped, new Promise(resolve => { timer = setTimeout(resolve, seconds * 1000); })]);
    clearTimeout(timer);
  });
  marks.close();
}

// The whole run: start, wait, `between(ready, out, name)` (the exploration, which writes its own files) while the app
// is up, stop; writes app-<name>.json and app-<name>.log. A throw of `between` is the record's `between_error`: the
// app is stopped all the same. `hide` masks what the exploration saw in text that leaves the VM. The app's own output
// stays out of the record once it is ready: nothing reads it there, and it can print what its visitors sent.
async function run([out, name, cwd, port, limit, command], between, hide = text => text, onWindow) {
  fs.mkdirSync(out, { recursive: true });
  const started = Date.now();
  const external = command === '--pod';
  // Only the driver has this descriptor. The app's output cannot write phase boundaries.
  function contact(phase, from, until) {
    // Date.now() starts no workers and sizes no heap. The driver shares the module's cgroup grant.
    // The launcher reads its memory.events and reports a kill through memory_gap.
    const tag = process.env.DAODAN_CONTACT_TAG;
    if (!tag) return;
    try { fs.writeSync(3, `DAODAN-CONTACT-${tag} ${phase} ${from} ${until}\n`); } catch { /* leave phase unknown */ }
  }
  const requireHttp = process.env.DAODAN_VERIFY_HTTP === '1';
  if (requireHttp && !external && port !== '-' && await canConnect(Number(port))) {
    fs.writeFileSync(`${out}/app-${name}.json`, JSON.stringify({ state: 'port_in_use', port: Number(port) }));
    return;
  }
  const app = external ? { child: null, text: '', ended: null } : startApp(cwd, command);
  const onSignal = sig => {
    if (app.child && app.child.pid && !app.ended) signal(app.child.pid, 'SIGKILL');
    process.exit(sig === 'SIGINT' ? 130 : 143);
  };
  process.once('SIGTERM', onSignal);
  process.once('SIGINT', onSignal);
  try {
    // Behind ZAP's router the app's port is not on this loopback: the launcher checked it through Kiri and gives its address.
    const given = external && port !== '-' && process.env.DAODAN_READY_ADDRESS;
    const ready = given ? { state: 'ready', address: given, port: Number(port) }
      : process.env.DAODAN_READY_WINDOW === '1' ? await waitWindow(app, Number(limit))
      : await waitReady(app, port === '-' ? null : Number(port), Number(limit), requireHttp);
    const checkedAt = Date.now();
    if (!external) contact('start', started, checkedAt);
    const record = { ...ready, address: ready.address || null, port: ready.port || null };
    if (ready.state === 'exited') Object.assign(record, { exit: app.ended.code, signal: app.ended.signal });
    if (ready.state === 'ready' && between) {
      try { await between(ready, out, name, external ? null : app); } catch (error) { record.between_error = hide(String(error && error.stack || error)); }
    } else if (ready.state === 'ready' && process.env.DAODAN_READY_WINDOW === '1') {
      // A window that runs under a recorder: the calls of its start, until it showed (`app._window_recorded`). The
      // recorder writes them all at once, which takes long for a large start: it has the time the window had.
      const recorder = makeRecorder(app, appEnv().DYN_INTERVAL_DIR || null);
      if (recorder) {
        const asked = Date.now();
        const marked = await recorder.mark(Number(limit) * 1000);
        fs.writeFileSync(`${out}/startup-${name}.json`, JSON.stringify(
          { sites: marked.ok ? marked.sites : [], answered: marked.ok, waited: Math.round((Date.now() - asked) / 1000),
            unanswered: marked.unanswered || 0 }));
      }
      // After the start's calls, so that the reader's questions are none of them: the controls the window shows.
      const reading = await readWindow(WINDOW_READ);
      fs.writeFileSync(`${out}/window-${name}.json`, JSON.stringify(reading));
      if (recorder && process.env.DAODAN_PRESS_WINDOW === '1' && Array.isArray(reading.controls)
          && (reading.controls.length || onWindow?.empty)) {
        fs.writeFileSync(`${out}/explore-${name}.json`, JSON.stringify(
          await pressWindow(reading, recorder, app, ready.window?.title, askReader, onWindow, ready.window?.id),
          (key, value) => typeof value === 'string' ? hide(value) : value));
      }
    }
    if (ready.state === 'ready' && (between || process.env.DAODAN_READY_WINDOW === '1')) {
      contact('explore', checkedAt, Date.now());
    }
    record.seconds = Math.round((Date.now() - started) / 1000);
    Object.assign(record, external ? { stopped: 'external', left: [] } : await stopApp(app, ready.unverified_listener ? null : record.port),
      ready.state === 'ready' ? {} : { tail: failureDetail(app.text) });
    fs.writeFileSync(`${out}/app-${name}.log`, hide(app.text));
    fs.writeFileSync(`${out}/app-${name}.json`, JSON.stringify(record));
  } finally {
    process.removeListener('SIGTERM', onSignal);
    process.removeListener('SIGINT', onSignal);
  }
}

// The app's pipes may outlive its group: the driver ends by itself once it has written its record.
if (require.main === module) (process.env.DAODAN_SERVE ? serve : run)(process.argv.slice(2)).then(() => process.exit(0), error => { console.error('DRIVER FAILED', error); process.exit(1); });
module.exports = { startApp, waitReady, stopApp, canConnect, members, tail, run, appEnv, PRINTED, makeRecorder, interval, serve, pressWindow, readWindow, WINDOW_BUTTONS };
