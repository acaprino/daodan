'use strict';
// One guided visit on the real start. Keep native controls within the pilot's scope.
// No client-side coverage or visual target withholding in this Python server comparison.
const fs = require('node:fs');
const { randomUUID } = require('node:crypto');
const { createInterface } = require('node:readline');
const { isDeepStrictEqual: same } = require('node:util');
const { setTimeout: sleep } = require('node:timers/promises');
const { drive } = require('./agent_driver.cjs');
const send = data => process.stdout.write(JSON.stringify(data) + '\n');

async function browser(ready, out, name, running) {
  const app = require('./app.cjs');
  const { browserPilot, originOf } = require('./explore.cjs');
  const { guide } = require('./convertx.cjs');
  const origin = originOf(ready.address);
  const recorder = app.makeRecorder(running, app.appEnv().DYN_INTERVAL_DIR);
  const pilot = await browserPilot();
  const controls = [], gaps = [];
  try {
    const visit = await pilot.visit();
    const page = visit.page;
    await visit.context.route('**/*', route => {
      const request = route.request();
      return originOf(request.url()) === origin && ['GET', 'HEAD'].includes(request.method())
        ? route.continue() : route.abort();
    });
    await page.goto(origin + '/', { timeout: 15000 });
    await guide(page, origin, async (choice, dispatch, observed) => {
      const entry = { ...choice, state: 'failed' };
      controls.push(entry);
      const { hit, recorded } = await app.interval(recorder, async () => {
        const pressed = await dispatch();
        await page.waitForLoadState('networkidle', { timeout: 2000 }).catch(() => {});
        return pressed;
      }, entry, gaps);
      if (hit) {
        entry.state = 'pressed';
        // The driver pipe ends at the indexer. Keep columns and callees for the host's Python join.
        // Never truncate an interval to fit a 64 KiB channel frame. Oversized evidence
        // stays in the ordinary report for the final host join.
        if (recorded && Buffer.byteLength(JSON.stringify(entry.server_sites)) <= 32768) {
          observed([], entry.server_sites);
        }
      }
      return hit;
    }, 'public-links');
    await visit.close();
  } finally { await pilot.close(); }
  const pressed = controls.filter(c => c.state === 'pressed').length;
  fs.writeFileSync(`${out}/explore-${name}.json`, JSON.stringify({
    pages: [{ url: origin + '/', controls }], gaps,
    totals: { pages: 1, controls: controls.length, pressed, failed: controls.length - pressed },
  }));
}

function windowAdapter(first, read, invoke, pause = sleep, gap = () => {}) {
  // Unlike the synthetic ui_window fixture a third-party app has no event log.
  // Require a changed native reading after a successful, revalidated invocation.
  let current;
  function usable(view) {
    if (!view || view.by !== first.by || !Array.isArray(view.controls)) gap('reader_unavailable');
    else if (view.apps !== 1) gap(view.apps > 1 ? 'multiple_apps' : 'missing_app');
    else if (view.cut !== false) gap('incomplete_tree');
    else return true;
    return false;
  }
  function observe(view) {
    current = null;
    if (!usable(view)) return null;
    const items = view.controls.filter(c => c.name && c.actions?.length);
    const targets = items.filter(c => items.filter(o => c.role === o.role && c.name === o.name).length === 1).slice(0, 30);
    const snapshot_id = randomUUID();
    current = { view, targets, snapshot_id };
    return { snapshot_id, context: 'window', heading: '', buttons: targets.map(({ name, role }) => ({ name, role })) };
  }
  async function press(command) {
    const before = current;
    current = null;
    const target = before?.targets.find((_, i) => command.ref === 'r' + i);
    if (!target || command.snapshot_id !== before.snapshot_id) return { status: 'denied' };
    let after, stale = false;
    const pressed = await invoke(target, {
      async current() {
        stale = !same(before.view, await read());
        return !stale;
      },
      async delivered() {
        after = await read();
        return usable(after) && !same(before.view, after);
      },
    });
    if (stale) return { status: 'stale' };
    if (!pressed || !after) return { status: 'unknown' };
    // The effect can still be populating the window. Wait outside the recorded interval,
    // without replaying the action, and re-check the entire reading again before dispatch.
    for (let attempt = 0; attempt < 4; attempt++) {
      await pause(500);
      const next = await read();
      if (!usable(next)) return { status: 'executed', hit: target.name, view: null };
      if (same(after, next)) return { status: 'executed', hit: target.name, view: observe(next) };
      after = next;
    }
    gap('unstable_tree');
    return { status: 'executed', hit: target.name, view: null };
  }
  return { observe: () => observe(first), press };
}

function visualAdapter(invoke, pixels) {
  let current;
  const consumed = new Set();
  async function observe() {
    // Reread after a verified gesture, before offering another crop. No application data
    // or window stamp crosses the pipe. A repeated region retains its identity but has no action.
    if (current === undefined) current = await pixels(null, consumed);
    const capture = !!current && !consumed.has(current.slot);
    return { snapshot_id: randomUUID(), context: 'window', heading: '', buttons: [],
      capture, point: capture, structure: current ? 'region-' + current.slot : 'closed' };
  }
  return {
    observe,
    press: () => ({ status: 'denied' }),
    async capture() {
      const { png, width, height, stamp } = await pixels(current, consumed);
      if (stamp !== current.stamp) throw Error('stale capture');
      return { png: Buffer.from(png, 'base64'), width, height, stamp };
    },
    async point({ x, y }, { stamp }) {
      if (!current || consumed.has(current.slot) || current.stamp !== stamp) return { status: 'stale' };
      consumed.add(current.slot);
      let status = 'blocked';
      const hit = await invoke(async () => {
        status = 'unknown'; // A lost response after dispatch never authorizes a retry.
        try { ({ status } = await pixels({ ...current, x, y })); } catch { return false; }
        return status === 'executed';
      });
      if (!hit) return { status: ['blocked', 'stale', 'denied'].includes(status) ? status : 'unknown' };
      const { name, server_sites } = hit;
      const code = Array.isArray(server_sites) && Buffer.byteLength(JSON.stringify(server_sites)) <= 32768
        ? { recorded: true, calls: [], server_sites } : undefined;
      current = undefined;
      const view = await observe().catch(() => null);
      return { status: 'executed', hit: name, view, code };
    },
  };
}

async function desktop(adapter) {
  const input = createInterface({ input: process.stdin });
  try { await drive({ input, send }, adapter); }
  finally { input.close(); }
}

function windowGuide(first, read, invoke) {
  const gap = code => fs.writeFileSync(`${process.argv[2]}/reader-gap.json`, JSON.stringify(code));
  return desktop(windowAdapter(first, read, invoke, sleep, gap));
}

if (require.main === module && process.argv[8] === '--vision') {
  const run = require('node:util').promisify(require('node:child_process').execFile);
  const policies = JSON.parse(process.argv[9]);
  windowGuide.empty = (id, invoke) => desktop(visualAdapter(invoke, async (request, consumed) => {
    const active = policies.map((policy, i) => consumed?.has(i) ? null : policy);
    const args = ['-I', __dirname + '/window_pixels.py', id, JSON.stringify(active), JSON.stringify(request)];
    const { stdout } = await run('/usr/bin/python3', args, { timeout: 8000, maxBuffer: 65536 });
    return JSON.parse(stdout);
  }));
}

if (require.main === module) require('./app.cjs').run(
  process.argv.slice(2), process.env.DAODAN_READY_WINDOW ? null : browser, undefined, windowGuide)
  .then(() => { send({ closed: true }); process.exit(0); }, () => process.exit(1));
module.exports = { windowAdapter, visualAdapter };
