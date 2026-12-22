'use strict';
// General same-origin page exploration in Kiri. No predetermined route or target control names.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const { createInterface } = require('node:readline');
const { randomUUID } = require('node:crypto');
const { DatabaseSync } = require('node:sqlite');
const app = require('./app.cjs');
const { browserPilot, controlsOf, explore, where } = require('./explore.cjs');
const loginWall = require('./login_wall.cjs');
const { drive } = require('./agent_driver.cjs');

const mode = process.argv[2];
const out = '/tmp/out';
const PRESS = new Set(['button', 'link', 'tab', 'menuitem', 'menuitemcheckbox', 'menuitemradio', 'switch', 'checkbox', 'radio']);
const send = data => process.stdout.write(JSON.stringify(data) + '\n');

async function guide(page, origin, measure, reader = mode) {
  const wall = loginWall.observe(page, origin);
  // `fallback` withholds every native control of the first view. `hybrid` withholds only the links
  // it offers as a crop: a reader that sees part of the page, as most real ones do.
  let current = null, visualPending = reader === 'fallback' || reader === 'hybrid';

  const active = async () => {
    const url = where(page.url(), origin);
    if (!url || page.frames().length !== 1 || page.context().pages().length !== 1) return null;
    if (await page.locator('dialog[open], [aria-modal=true]').count()) return null;
    return url;
  };

  async function readTargets() {
    const tree = await page.ariaSnapshotJSON({ mode: 'ai' });
    const raw = controlsOf(tree).filter(c => PRESS.has(c.role) && c.ref && c.name);
    const inspected = [];
    for (const item of raw) {
      const locator = page.getByRef(item.ref);
      if (!await locator.isVisible().catch(() => false) || !await locator.isEnabled().catch(() => false)) continue;
      const info = await locator.evaluate((el, { base, linksOnly }) => {
        const inNav = Boolean(el.closest('header, nav, [role="navigation"]'));
        if (linksOnly && (!(el instanceof HTMLAnchorElement) || el.closest('form') || !el.hasAttribute('href'))) return null;
        if (el instanceof HTMLAnchorElement) {
          if ((el.target && el.target !== '_self') || el.hasAttribute('download')) return null;
          let parsed;
          try { parsed = new URL(el.href, base); } catch { return null; }
          if (parsed.origin !== base || parsed.username || parsed.password || parsed.search || parsed.hash) return null;
          if (['logout', 'logoff', 'signout'].includes(parsed.pathname.split('/').filter(Boolean).at(-1))) return null;
          return { target: parsed.pathname, checked: null, inNav };
        }
        if (el instanceof HTMLInputElement && el.type === 'file') return null;
        const submit = Boolean(el.form) && (
          (el instanceof HTMLButtonElement && el.type === 'submit') ||
          (el instanceof HTMLInputElement && ['submit', 'image'].includes(el.type))
        );
        // Setup is the only form submission allowed by this exploration.
        if (submit) return null;
        const checked = el instanceof HTMLInputElement && ['checkbox', 'radio'].includes(el.type) ? el.checked
          : el.getAttribute('aria-checked') === 'true' ? true
          : el.getAttribute('aria-checked') === 'false' ? false : null;
        return { target: '', checked, inNav };
      }, { base: origin, linksOnly: reader === 'public-links' }).catch(() => null);
      if (!info) continue;
      const control = {
        role: item.role,
        name: item.name,
        ...(info.target ? { target: info.target } : {}),
        ...(info.checked !== null ? { checked: info.checked } : {}),
      };
      inspected.push({
        key: `${item.role}\0${item.name}\0${info.target}`,
        inNav: info.inNav,
        locator,
        control,
        entry: { role: item.role, name: item.name, occurrence: item.occurrence },
      });
    }
    const unique = inspected.filter(c => inspected.filter(o => o.key === c.key).length === 1).slice(0, 30);
    return { treeJson: JSON.stringify(tree), unique };
  }

  async function observe() {
    current = null;
    const url = await active();
    if (!url) return null;
    const location = new URL(url).pathname;
    const headings = page.getByRole('heading');
    const heading = await headings.count() ? (await headings.first().innerText({ timeout: 1000 })).trim() : '';
    const login = loginWall.judge({ ...await wall.read(), landed: url });
    const snapshot_id = randomUUID();
    // A public-links pilot can follow a visible, same-origin anchor outside the form.
    // It blocks all non-GET navigation and never receives fields or form controls.
    if (login && !(reader === 'public-links' && login.kind === 'form')) {
      current = { snapshot_id, url, treeJson: '', nativeTargets: [], visualTargets: [] };
      return { snapshot_id, location, heading, buttons: [], capture: false, point: false, message: 'Login required' };
    }
    const { treeJson, unique } = await readTargets();
    let visualTargets = [], nativeTargets = unique;
    if (visualPending) {
      const navCandidates = unique.filter(c => c.inNav && c.control.target && c.control.target !== location);
      visualTargets = navCandidates.length ? navCandidates
        : unique.filter(c => c.control.role === 'link' && c.control.target && c.control.target !== location);
      nativeTargets = !visualTargets.length ? unique
        : reader === 'hybrid' ? unique.filter(c => !visualTargets.includes(c)) : [];
    }
    const canCapture = visualTargets.length > 0;
    current = { snapshot_id, url, treeJson, nativeTargets, visualTargets };
    return {
      snapshot_id,
      location,
      heading: login ? '' : heading,
      buttons: nativeTargets.map(c => c.control),
      capture: canCapture,
      point: canCapture,
      message: login ? 'Login required. Only public navigation links are available.' : '',
    };
  }

  async function capture() {
    assert(current?.visualTargets?.length && await active() === current.url);
    const boxes = [];
    for (const item of current.visualTargets) {
      const box = await item.locator.evaluate(el => {
        if (scrollX || scrollY) return null;
        const rect = el.getBoundingClientRect();
        const left = Math.floor(rect.left), top = Math.floor(rect.top);
        const right = Math.ceil(rect.right), bottom = Math.ceil(rect.bottom);
        if (right <= left || bottom <= top) return null;
        const cx = Math.floor((left + right) / 2), cy = Math.floor((top + bottom) / 2);
        const hit = document.elementFromPoint(cx, cy);
        return hit && el.contains(hit) ? { left, top, right, bottom } : null;
      });
      assert(box);
      boxes.push(box);
    }
    const x = Math.max(0, Math.min(...boxes.map(b => b.left)));
    const y = Math.max(0, Math.min(...boxes.map(b => b.top)));
    const width = Math.max(...boxes.map(b => b.right)) - x;
    const height = Math.max(...boxes.map(b => b.bottom)) - y;
    assert(width >= 20 && height >= 8 && width <= 1280 && height <= 240);
    const clip = { x, y, width, height };
    const png = await page.screenshot({ clip, scale: 'css', timeout: 2000 });
    assert(png.length <= 65536 && png.readUInt32BE(16) === width && png.readUInt32BE(20) === height);
    return { ...clip, png };
  }

  const events = [];
  const observer = 'press_' + randomUUID().replaceAll('-', '');
  await page.exposeFunction(observer, hit => events.push(hit === true));

  async function resolvePoint(px, py) {
    for (const item of current.visualTargets) {
      const matched = await item.locator.evaluate((el, [x, y]) => {
        const hit = document.elementFromPoint(x, y);
        return Boolean(hit && el.contains(hit));
      }, [px, py]).catch(() => false);
      if (matched) return item;
    }
    return null;
  }

  async function press(command, frame) {
    const before = current;
    current = null;
    if (!before) return { status: 'stale' };
    const visual = Boolean(frame);
    if (visual && !before.visualTargets.length) return { status: 'denied' };
    let choice = null;
    const shown = async () => { // the pixels the command was given for are still the ones on the screen
      current = before;
      const now = await capture().catch(() => null);
      current = null;
      return Boolean(now) && frame.png.equals(now.png) && now.x === frame.x && now.y === frame.y;
    };
    if (visual) {
      if (!await shown()) return { status: 'stale' };
      current = before;
      choice = await resolvePoint(frame.x + command.x, frame.y + command.y);
      current = null;
      if (!choice) return { status: 'denied' };
    } else {
      choice = before.nativeTargets.find((_, i) => command.ref === 'r' + i) || null;
      if (!choice) return { status: 'denied' };
    }

    // Until the press is sent, whatever stops it stops before the app. From then on only a receipt says it arrived.
    let code, status = 'blocked';
    const changed = () => { status = 'stale'; return false; };
    const hit = await measure(choice.entry, async () => {
      if (await active() !== before.url) return changed();
      if (visual) {
        if (!await shown()) return changed();
      } else {
        await choice.locator.click({ trial: true, timeout: 1500 });
        if (JSON.stringify(await page.ariaSnapshotJSON({ mode: 'ai' })) !== before.treeJson) return changed();
      }
      events.length = 0;
      await choice.locator.evaluate((el, key) => document.addEventListener('click', event => {
        window[key](event.isTrusted && event.composedPath().includes(el));
      }, { capture: true, once: true }), observer);
      status = 'unknown';
      if (visual) await page.mouse.click(frame.x + command.x, frame.y + command.y);
      else await choice.locator.click({ timeout: 3000 });
      if (choice.control.target) await page.waitForLoadState('load', { timeout: 3000 }).catch(() => {});
      return events.length === 1 && events[0] && Boolean(await active());
    }, (calls, server) => { code = { recorded: true, calls, ...(server ? { server_sites: server } : {}) }; })
      .catch(() => false);
    if (!hit) return { status };
    if (visual) visualPending = false;
    return { status: 'executed', hit: choice.control.name, view: await observe().catch(() => null), code };
  }

  const input = createInterface({ input: process.stdin });
  try { await drive({ input, send }, { observe, capture, press, point: press }); }
  finally { input.close(); }
}

async function browser(ready, folder, name, running) {
  if (mode === 'script') return explore(ready, folder, name, [], null, running);
  const pilot = await browserPilot();
  pilot.onArrival = guide;
  await explore(ready, folder, name, [], pilot, running);
}

async function run() {
  assert(['script', 'frontier', 'native', 'fallback', 'hybrid'].includes(mode));
  fs.mkdirSync(out, { mode: 0o700 });
  // `--server`: the served process under `bun_serve.cjs`, named on the command line (`BUN_OPTIONS` made Bun 1.4.4
  // print its script list and exit). The path is the probe's own staged file, never a project value.
  const preload = process.env.CONVERTX_PRELOAD;
  assert(!preload || /^[\w./-]+$/.test(preload));
  const command = preload ? `exec bun run --preload ${preload} src/index.tsx` : 'exec bun run src/index.tsx';
  await app.run([out, '0', '/work', '3000', '45', command], browser);
  const started = JSON.parse(fs.readFileSync(out + '/app-0.json', 'utf8'));
  assert(started.state === 'ready' && !started.between_error && !started.left.length);
  const proof = {};
  const db = new DatabaseSync('/work/data/mydb.sqlite', { readOnly: true });
  for (const table of ['users', 'jobs', 'file_names']) {
    proof[table] = db.prepare('SELECT COUNT(*) AS n FROM ' + table).get().n;
  }
  db.close();
  fs.writeFileSync(out + '/proof.json', JSON.stringify(proof));
  if (mode !== 'script') send({ closed: true });
}

if (require.main === module) run().catch(error => { console.error('ConvertX probe failed', error.name); process.exitCode = 1; });
module.exports = { guide };
