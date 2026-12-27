'use strict';
const assert = require('node:assert/strict');
const { test } = require('node:test');
const { windowAdapter, visualAdapter } = require('./generalize.cjs');
const { pressWindow } = require('../../daodan/core/dynamic/app.cjs');
const { drive } = require('./agent_driver.cjs');

const control = { name: 'Change', role: 'menu item', path: ['app', '.menu', 0], actions: ['invoke'] };
const before = { by: 'tk', apps: 1, nodes: 1, cut: false, controls: [control] };
const changed = { ...before, nodes: 2 };

test('only an explicitly guided empty reading can offer pixels', async () => {
  const first = { apps: 0, nodes: 0, controls: [], cut: false };
  const log = [];
  const guide = async () => log.push('native');
  guide.empty = async (id, invoke) => {
    log.push(id);
    await invoke(() => { log.push('dispatch'); return true; });
    await invoke(() => { log.push('dispatch'); return true; });
  };
  const recorder = { mark: async () => { log.push('mark'); return { ok: true, sites: [] }; } };
  for (const invalid of [{ cut: true }, { apps: 2 }, { failed: 'missing' }]) {
    await pressWindow({ ...first, ...invalid }, recorder, {}, '', null, guide, 'w');
  }
  await pressWindow(first, recorder, {}, '', null, guide);
  await pressWindow(first, recorder, {}, '', null, guide.bind(null), 'w');
  await pressWindow(before, recorder, {}, '', null, guide, 'w');
  assert.deepEqual(log, ['native']);
  const report = await pressWindow(first, recorder, {}, '', null, guide, 'w');
  assert.deepEqual(log, ['native', 'w', 'mark', 'dispatch', 'mark', 'mark', 'dispatch', 'mark']);
  assert.equal(report.totals.pressed, 2);
  assert.deepEqual(report.pages[0].controls.map(c => c.occurrence), [0, 1]);
  assert.deepEqual(report.pages[0].controls[0].server_sites, []);
});

test('mixed dispatch requires explicit opt-in and one complete healthy reading', async () => {
  const offers = [];
  const guide = async (_, read, invoke, visual) => offers.push(visual?.windowId);
  const visit = view => pressWindow(view, {}, {}, '', null, guide, 'w');
  await visit(before);
  guide.mixed = true;
  for (const invalid of [{ cut: true }, { apps: 2 }, { failed: true }, { tk_failed: true }]) {
    await visit({ ...before, ...invalid });
  }
  await visit(before);
  assert.deepEqual(offers, [undefined, undefined, undefined, undefined, undefined, 'w']);
});

test('a visual action refreshes native targets and discards both old identifiers', async () => {
  let reading = before;
  const events = [];
  const native = windowAdapter(before, () => reading, async (target, proof) => {
    assert.ok(await proof.current());
    events.push(target.name);
    reading = changed;
    return proof.delivered();
  }, async () => {});
  const adapter = visualAdapter(async send => await send() && { name: 'Point' }, async (request, consumed) => {
    if (!request) return consumed.size ? null : { slot: 0, stamp: 'local', region: [50, 20, 40, 20] };
    if (!('x' in request)) return { png: 'AA==', width: 40, height: 20, stamp: 'local' };
    events.push('Point');
    reading = { ...changed, controls: [{ ...control, name: 'Next' }] };
    return { status: 'executed' };
  }, native);
  const view = await adapter.observe();
  assert.equal(view.buttons[0].name, control.name);
  assert.equal(view.capture, true);
  assert.ok(!('region' in view) && !('stamp' in view));
  const frame = await adapter.capture();
  const point = await adapter.point({ x: 3, y: 6 }, frame);
  assert.equal(point.view.buttons[0].name, 'Next');
  assert.equal(point.view.capture, false);
  assert.equal((await adapter.point({ x: 3, y: 6 }, frame)).status, 'stale');
  assert.equal((await adapter.press({ snapshot_id: view.snapshot_id, ref: 'r0' })).status, 'stale');
  const next = await adapter.press({ snapshot_id: point.view.snapshot_id, ref: 'r0' });
  assert.equal(next.status, 'executed');
  assert.deepEqual(events, ['Point', 'Next']);
});

test('a native change during a scan invalidates the combined observation', async () => {
  for (const reading of [changed, { ...before, failed: true }, { ...before, cut: true }]) {
    const native = windowAdapter(before, () => reading, assert.fail);
    const adapter = visualAdapter(assert.fail, async () => ({ slot: 0, stamp: 'local' }), native);
    assert.equal(await adapter.observe(), null);
  }
});

test('a visual point is bound to the latest reviewed capture and consumed even on a lost receipt', async () => {
  for (const fault of ['ok', 'expired', 'outside', 'lost', 'no effect']) {
    let attempts = 0;
    const adapter = visualAdapter(async dispatch => await dispatch() && { name: 'Point', server_sites: [] }, async request => {
      if (!request) return attempts ? null : { slot: 0, stamp: 'driver-only' };
      if (!('x' in request)) return { png: 'AA==', width: 50, height: 20, stamp: 'driver-only' };
      attempts++;
      assert.deepEqual(request, { x: 18, y: 7, stamp: 'driver-only', slot: 0 });
      if (fault === 'lost') throw Error('lost');
      return { status: fault === 'ok' ? 'executed' : 'unknown' };
    });
    const replies = [];
    async function* commands() {
      yield JSON.stringify({ snapshot_id: replies[0].snapshot_id, capture: true });
      const { view, image_id } = replies[1];
      const point = JSON.stringify({ snapshot_id: view.snapshot_id, image_id: fault === 'expired' ? 'old' : image_id,
        x: fault === 'outside' ? 50 : 18, y: 7 });
      yield point;
      yield point;
    }
    await drive({ input: commands(), send: reply => replies.push(reply) }, adapter);
    assert.equal(JSON.stringify(replies).includes('driver-only'), false);
    assert.equal(attempts, ['expired', 'outside'].includes(fault) ? 0 : 1);
    assert.equal(replies[2].status, ({ ok: 'executed', expired: 'stale', outside: 'denied' })[fault] || 'unknown');
    assert.equal(replies[3].status, 'stale');
    if (fault === 'ok') {
      assert.equal(replies[2].view.capture, false);
      assert.equal(replies[2].hit, 'Point');
      assert.deepEqual(replies[2].code, { recorded: true, calls: [], server_sites: [] });
    }
  }
});

test('only a fresh recognized region permits a second visual point in the same visit', async () => {
  for (const fault of ['ok', 'replay', 'lost', 'unknown', 'old image']) {
    const slots = [1, fault === 'replay' ? 1 : 0, 1];
    const seen = [], replies = [];
    const adapter = visualAdapter(async dispatch => await dispatch() && { name: 'Point' }, async request => {
      if (!request) {
        if (fault === 'lost' && seen.length) throw Error('unreadable next window');
        if (fault === 'unknown' && seen.length) return null;
        return { slot: slots.shift(), stamp: 'frame-' + seen.length };
      }
      if (!('x' in request)) return { ...request, width: 40, height: 30, png: 'AA==' };
      seen.push(request.slot);
      return { status: 'executed' };
    });
    async function* commands() {
      let view = replies[0];
      for (let i = 0; i < 2; i++) {
        if (!view?.capture) break;
        yield JSON.stringify({ snapshot_id: view.snapshot_id, capture: true });
        const fresh = replies.at(-1);
        assert.notEqual(fresh.view.snapshot_id, view.snapshot_id);
        yield JSON.stringify({ snapshot_id: fresh.view.snapshot_id, x: 5, y: 6,
          image_id: fault === 'old image' ? replies[1].image_id : fresh.image_id });
        view = replies.at(-1).view;
      }
    }
    await drive({ input: commands(), send: reply => replies.push(reply) }, adapter);
    assert.equal(replies[2].status, 'executed');
    assert.deepEqual(seen, fault === 'ok' ? [1, 0] : [1]);
    if (fault === 'old image') assert.equal(replies.at(-1).status, 'stale');
    if (fault === 'ok') assert.equal(replies.at(-1).view.capture, false);
  }
});

async function attempt(...readings) {
  let calls = 0;
  async function invoke(target, proof) {
    assert.equal(target, control);
    if (!await proof.current()) return false;
    calls++;
    return proof.delivered();
  }
  const adapter = windowAdapter(before, () => readings.shift(), invoke, async () => {});
  const view = adapter.observe();
  const reply = await adapter.press({ snapshot_id: view.snapshot_id, ref: 'r0' });
  assert.equal((await adapter.press({ snapshot_id: view.snapshot_id, ref: 'r0' })).status, 'denied');
  return { calls, reply };
}

test('recheck before dispatch and stop on unconfirmed delivery', async () => {
  assert.deepEqual(await attempt(changed), { calls: 0, reply: { status: 'stale' } });
  assert.deepEqual(await attempt(before, before), { calls: 1, reply: { status: 'unknown' } });
  const refused = windowAdapter(before, assert.fail, async () => false); // past the cap of presses
  assert.deepEqual(await refused.press({ snapshot_id: refused.observe().snapshot_id, ref: 'r0' }), { status: 'blocked' });
});

test('wait for a stable view without dispatching a second time', async () => {
  const final = { ...changed, controls: [{ ...control, name: 'Next' }] };
  const { calls, reply } = await attempt(before, changed, final, final);
  assert.equal(calls, 1);
  assert.equal(reply.status, 'executed');
  assert.equal(reply.view.buttons[0].name, 'Next');
  assert.equal('path' in reply.view.buttons[0], false);
});

test('guided adapters: a lost desktop reading preserves the last delivery evidence', async () => {
  for (const [failAt, expected] of [[1, 'blocked'], [2, 'unknown'], [3, 'executed']]) {
    let reads = 0, sent = 0;
    const adapter = windowAdapter(before, async () => {
      if (++reads === failAt) throw Error('reader closed');
      return sent ? changed : before;
    }, async (_, proof) => {
      if (!await proof.current()) return false;
      sent++;
      return proof.delivered();
    }, async () => {});
    const command = { snapshot_id: adapter.observe().snapshot_id, ref: 'r0' };
    const reply = await adapter.press(command);
    assert.equal(reply.status, expected);
    if (expected === 'executed') assert.deepEqual(reply, { status: expected, hit: control.name, view: null });
    assert.equal((await adapter.press(command)).status, 'denied');
    assert.equal(sent, failAt === 1 ? 0 : 1);
  }
});

test('guided adapters: a failed recorder after a visual point cannot prove non-delivery', async () => {
  let events = 0;
  const adapter = visualAdapter(async send => {
    await send();
    throw Error('recorder closed');
  }, async request => {
    if (!request) return { slot: 0, stamp: 'local' };
    if (!('x' in request)) return { stamp: 'local', png: 'AA==', width: 10, height: 10 };
    events++;
    return { status: 'executed' };
  });
  await adapter.observe();
  const frame = await adapter.capture();
  assert.deepEqual(await adapter.point({ x: 1, y: 1 }, frame), { status: 'unknown' });
  assert.deepEqual(await adapter.point({ x: 1, y: 1 }, frame), { status: 'stale' });
  assert.equal(events, 1);
});

test('keep a confirmed action but refuse an ambiguous or unstable next target', async () => {
  const invalid = [{ apps: 2 }, { cut: true }, { complete: false }];
  for (const part of invalid) assert.equal(windowAdapter({ ...before, ...part }).observe(), null);
  for (const sequence of [...invalid.map(part => Array(5).fill({ ...changed, ...part })), [before, changed, before, changed]]) {
    const { calls, reply } = await attempt(before, changed, ...sequence);
    assert.equal(calls, 1);
    assert.equal(reply.status, 'executed');
    assert.equal(reply.view, null);
  }
});

test('a press the window reader refused was not sent, one it lost may have been', async () => {
  for (const [delivery, status] of [['not_delivered', 'blocked'], ['uncertain', 'unknown']]) {
    let reply;
    const ask = async ([command]) => command === 'press' ? { pressed: false, reason: 'refused', delivery } : before;
    const guide = async (first, read, invoke) => {
      const adapter = windowAdapter(first, read, invoke, async () => {});
      reply = await adapter.press({ snapshot_id: adapter.observe().snapshot_id, ref: 'r0' });
    };
    const recorder = { mark: async () => ({ ok: true, sites: [] }) };
    const report = await pressWindow(before, recorder, {}, '', ask, guide, 'w');
    assert.deepEqual([reply, report.pages[0].controls[0].delivery], [{ status }, delivery]);
  }
});

// The web driver on a page of its own, laid out as in the Kiri pilot, its private pipe intercepted at `drive`.
async function webDriver(t, body, drive) {
  const fs = require('node:fs'), path = require('node:path');
  const dir = fs.mkdtempSync(path.join(require('node:os').tmpdir(), 'web-driver-'));
  t.after(() => fs.rmSync(dir, { recursive: true, force: true }));
  for (const file of ['app.cjs', 'explore.cjs', 'login_wall.cjs']) {
    fs.copyFileSync(path.resolve(__dirname, '../../daodan/core/dynamic', file), path.join(dir, file));
  }
  for (const file of ['agent_driver.cjs', 'convertx.cjs']) {
    fs.copyFileSync(path.join(__dirname, file), path.join(dir, file));
  }
  const pilot = await require(path.join(dir, 'explore.cjs')).browserPilot();
  t.after(() => pilot.close());
  const origin = 'http://ui.invalid';
  const { page } = await pilot.visit();
  await page.route('**/*', route => route.fulfill({ contentType: 'text/html', body }));
  await page.goto(origin);
  t.mock.method(require(path.join(dir, 'agent_driver.cjs')), 'drive', drive);
  const { guide } = require(path.join(dir, 'convertx.cjs'));
  return { page, guide: (measure, reader) => guide(page, origin, measure, reader) };
}
const browser = { skip: !process.env.DAODAN_PLAYWRIGHT, timeout: 30000 };

test('only the read-only pilot exposes public links beside a credential form', browser, async t => {
  const views = [];
  const { guide } = await webDriver(t, `
    <form><input type=password><button>Start</button><a href="/inside">Inside</a></form>
    <a href="https://outside.invalid">External</a><a href="/bye" download>Download</a>
    <a href="/logout/">Sign out</a><a href="/query?id=1">Query</a>
    <a href="/docs/">Help</a><button type="button">Action</button>`,
  async (_, adapter) => { views.push(await adapter.observe()); });
  await guide(null, 'native');
  await guide(null, 'public-links');
  assert.deepEqual(views[0].buttons, []);
  assert.deepEqual(views[1].buttons, [{ role: 'link', name: 'Help', target: '/docs/' }]);
  assert.equal(views[1].capture, false);
});

test('a web press says it was not sent only when nothing was sent', browser, async t => {
  const sent = (_, dispatch) => dispatch();
  const cases = {
    pressed: ['executed', 1, sent],
    'another screen': ['stale', 0, sent, () => { document.querySelector('p button').textContent = 'Later'; }],
    covered: ['blocked', 0, sent, () => { document.body.append(Object.assign(document.createElement('div'), { style: 'position:fixed;inset:0' })); }],
    'over its cap': ['blocked', 0, async () => false],
    'receipt lost': ['unknown', 1, async (_, dispatch) => { await dispatch(); throw Error('the page is gone'); }],
    'next view lost': ['executed', 1, async (_, dispatch) => {
      const hit = await dispatch();
      t.mock.method(page, 'ariaSnapshotJSON', async () => { throw Error('the page is gone'); }, { times: 1 });
      return hit;
    }],
  };
  let change, replies;
  const { page, guide } = await webDriver(t, `<script>window.clicks = 0;</script>
    <button type="button" onclick="clicks += 1">Save</button><p><button type="button">Next</button></p>`,
  async (_, adapter) => {
    async function* commands() {
      if (change) await page.evaluate(change);
      yield JSON.stringify({ snapshot_id: replies[0].snapshot_id, ref: 'r0' });
    }
    await drive({ input: commands(), send: reply => replies.push(reply) }, adapter);
  });
  for (const [name, [status, clicks, measure, during]] of Object.entries(cases)) {
    await page.reload();
    replies = []; change = during;
    await guide(measure, 'native');
    assert.deepEqual([name, replies[1].status, await page.evaluate(() => window.clicks)], [name, status, clicks]);
  }
});

test('a web point is sent only on the pixels it was chosen on', browser, async t => {
  const cover = () => document.body.append(Object.assign(document.createElement('button'),
    { textContent: 'Delete all', style: 'position:fixed;inset:0', onclick: () => { window.clicks += 1; } }));
  let page;
  const cases = {
    pressed: ['executed', 1, (_, dispatch) => dispatch()],
    'another screen before the point': ['stale', 0, (_, dispatch) => dispatch(), cover],
    'another screen while the recorder opens': ['stale', 0, async (_, dispatch) => { await page.evaluate(cover); return dispatch(); }],
  };
  let change, replies;
  const web = await webDriver(t, `<script>window.clicks = 0;</script>
    <nav><a href="/next" onclick="clicks += 1; return false">Next</a></nav>`,
  async (_, adapter) => {
    async function* commands() {
      yield JSON.stringify({ snapshot_id: replies[0].snapshot_id, capture: true });
      if (change) await page.evaluate(change);
      const { view, image_id } = replies[1];
      yield JSON.stringify({ snapshot_id: view.snapshot_id, image_id, x: 10, y: 8 });
    }
    await drive({ input: commands(), send: reply => replies.push(reply) }, adapter);
  });
  page = web.page;
  for (const [name, [status, clicks, measure, during]] of Object.entries(cases)) {
    await page.reload();
    replies = []; change = during;
    await web.guide(measure, 'hybrid');
    assert.deepEqual([name, replies[2].status, await page.evaluate(() => window.clicks)], [name, status, clicks]);
  }
});
