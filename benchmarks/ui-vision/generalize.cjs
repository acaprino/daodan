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
    if (!view || view.failed || view.tk_failed || view.by !== first.by || !Array.isArray(view.controls)) gap('reader_unavailable');
    else if (view.apps !== 1) gap(view.apps > 1 ? 'multiple_apps' : 'missing_app');
    else if (view.cut !== false || view.complete === false) gap('incomplete_tree');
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
    let after, status = 'blocked'; // as in convertx.cjs: only from the check that lets the press go can it have arrived
    const confirmed = { status: 'executed', hit: target.name, view: null };
    try {
      const pressed = await invoke(target, {
        async current() {
          status = same(before.view, await read()) ? 'unknown' : 'stale';
          return status === 'unknown';
        },
        refused() { status = 'blocked'; }, // the reader's proof that the app was asked nothing, or said no
        async delivered() {
          const next = await read();
          if (!usable(next) || same(before.view, next)) return false;
          after = next;
          return true;
        },
      });
      if (!pressed || !after) return { status };
      // Wait outside the recorded interval. Losing the next view cannot undo a confirmed press.
      for (let attempt = 0; attempt < 4; attempt++) {
        await pause(500);
        const next = await read();
        if (!usable(next)) return confirmed;
        if (same(after, next)) return { ...confirmed, view: observe(next) };
        after = next;
      }
      gap('unstable_tree');
      return confirmed;
    } catch { return after ? confirmed : { status }; }
  }
  return {
    observe: () => observe(first), press,
    refresh: async () => observe(await read()),
    unchanged: async () => !!current && same(current.view, await read()),
  };
}

function visualAdapter(invoke, pixels, native) {
  let current, base, published;
  const consumed = new Set();
  async function observe(next) {
    // Keep the native references and pixels bound to one reading. Only an opaque
    // slot is public. Re-evaluate the window after either kind of gesture.
    published = undefined;
    if (next === null) return null;
    if (current === undefined) {
      base = next ?? (native ? native.observe() : { context: 'window', heading: '', buttons: [] });
      if (!base) return null;
      current = await pixels(null, consumed);
    }
    if (native && !await native.unchanged()) return null;
    const capture = !!current && !consumed.has(current.slot);
    published = randomUUID();
    return { ...base, snapshot_id: published, capture, point: capture,
      structure: current ? 'region-' + current.slot : (native ? '' : 'closed') };
  }
  return {
    observe,
    async press(command) {
      if (!native || !base) return { status: 'denied' };
      if (!published || command.snapshot_id !== published) return { status: 'stale' };
      published = undefined;
      const reply = await native.press({ ...command, snapshot_id: base.snapshot_id });
      current = undefined;
      if (reply.view) reply.view = await observe(reply.view).catch(() => null);
      return reply;
    },
    async capture() {
      const { png, width, height, stamp } = await pixels(current, consumed);
      if (stamp !== current.stamp) throw Error('stale capture');
      return { png: Buffer.from(png, 'base64'), width, height, stamp };
    },
    async point({ x, y }, { stamp }) {
      if (!published || !current || consumed.has(current.slot) || current.stamp !== stamp
          || (native && !await native.unchanged())) return { status: 'stale' };
      published = undefined;
      consumed.add(current.slot);
      let status = 'blocked';
      const hit = await invoke(async () => {
        status = 'unknown'; // A lost response after dispatch never authorizes a retry.
        try { ({ status } = await pixels({ ...current, x, y })); } catch { return false; }
        return status === 'executed';
      }).catch(() => false);
      if (!hit) return { status: ['blocked', 'stale', 'denied'].includes(status) ? status : 'unknown' };
      const { name, server_sites } = hit;
      const code = Array.isArray(server_sites) && Buffer.byteLength(JSON.stringify(server_sites)) <= 32768
        ? { recorded: true, calls: [], server_sites } : undefined;
      current = undefined;
      const view = await (native ? native.refresh().then(observe) : observe()).catch(() => null);
      return { status: 'executed', hit: name, view, code };
    },
  };
}

async function desktop(adapter) {
  const input = createInterface({ input: process.stdin });
  try { await drive({ input, send }, adapter); }
  finally { input.close(); }
}

function windowGuide(first, read, invoke, visual) {
  const gap = code => fs.writeFileSync(`${process.argv[2]}/reader-gap.json`, JSON.stringify(code));
  const native = windowAdapter(first, read, invoke, sleep, gap);
  return visual ? windowGuide.empty(visual.windowId, visual.point, native) : desktop(native);
}

if (require.main === module && ['--vision', '--automatic'].includes(process.argv[8])) {
  const run = require('node:util').promisify(require('node:child_process').execFile);
  const policies = JSON.parse(process.argv[9]);
  const automatic = process.argv[8] === '--automatic';
  windowGuide.mixed = automatic;
  const scans = [];
  let effect;
  windowGuide.empty = (id, invoke, native) => desktop(visualAdapter(invoke, async (request, consumed) => {
    const active = policies.map((policy, i) => consumed?.has(i) ? null : policy);
    if (automatic && !request && consumed.size && !active.some(Boolean)) return null;
    const query = !request && effect ? { effect } : request;
    effect = undefined;
    const args = ['-I', __dirname + '/window_pixels.py', id, JSON.stringify(active), JSON.stringify(query)];
    if (automatic) args.push('--automatic');
    let stdout;
    try {
      ({ stdout } = await run('/usr/bin/python3', args, { timeout: automatic && !request ? 22000 : 8000, maxBuffer: 65536 }));
    } catch (error) {
      // If the display is unsuitable the native view still has its own freshness check.
      if (!automatic || request || !native) throw error;
      scans.push(null);
      fs.writeFileSync(`${process.argv[2]}/visual-scans.json`, JSON.stringify(scans));
      return null;
    }
    const answer = JSON.parse(stdout);
    if (automatic && request && 'x' in request) effect = answer.effect;
    if (!automatic || request) return answer;
    scans.push(answer.candidates);
    fs.writeFileSync(`${process.argv[2]}/visual-scans.json`, JSON.stringify(scans));
    return answer.selected;
  }, native));
}

if (require.main === module) require('./app.cjs').run(
  process.argv.slice(2), process.env.DAODAN_READY_WINDOW ? null : browser, undefined, windowGuide)
  .then(() => { send({ closed: true }); process.exit(0); }, () => process.exit(1));
module.exports = { windowAdapter, visualAdapter };
