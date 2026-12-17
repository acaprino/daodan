'use strict';
// node --test tests/ui_gestures.test.cjs
const assert = require('node:assert/strict');
const test = require('node:test');
const { interval, pressWindow } = require('../daodan/core/dynamic/app.cjs');
const { attach } = require('../daodan/core/dynamic/ui_window.cjs');

const site = { file: 'app.py', line: 42 };
const ok = { ok: true, sites: [site], python: '3.13' };
const partial = { ...ok, unanswered: 1 };

for (const [cause, marks] of [
  ['missed opening', [{ ok: false }, ok]],
  ['partial opening', [partial, ok]],
  ['partial closing', [ok, partial]],
  ['missed closing', [ok, { ok: false, sites: [site] }]],
  ['empty interval', [ok, { ok: true, sites: [] }]],
]) {
  test(cause + ' keeps the event but assigns no calls', async () => {
    const entry = { name: 'Save' }, gaps = [];
    const result = await interval({ mark: async () => marks.shift() }, async () => true, entry, gaps);
    assert.equal(result.hit, true);
    assert.equal(marks.length, 0);
    assert.deepEqual(entry, { name: 'Save' });
    assert.equal(gaps[0].kind, 'call_tree_not_recorded');
  });
}

test('even a lost receipt closes the interval once', async () => {
  const log = [], entry = {};
  await assert.rejects(interval({ mark: async () => { log.push('mark'); return ok; } }, async () => {
    log.push('click');
    throw Error('lost');
  }, entry, []), /lost/);
  assert.deepEqual(log, ['mark', 'click', 'mark']);
  assert.deepEqual(entry, {});
});

const button = (name, path) => ({ name, role: 'push button', path: ['tk', path] });
const first = { apps: 1, by: 'tk', cut: false, controls: [button('Cancel', '.cancel'), button('Save', '.save')] };

async function windowRun(fault) {
  let reading = structuredClone(first), events = [], marks = 0, calls = 0;
  const recorder = { async mark() {
    marks++;
    if (marks === 1 && fault === 'replace') reading.controls[1].path = ['tk', '.other'];
    return marks === 1 && fault === 'unanswered' ? partial : ok;
  } };
  const ask = async ([op, arg], limit, reader) => {
    assert.equal(reader, 'window_tk.py');
    if (op === 'read') return reading;
    assert.equal(JSON.parse(arg).name, 'Save');
    calls++;
    events = fault === 'double' ? ['Save', 'Save'] : ['Save'];
    return fault === 'lost' ? { failed: 'no answer' } : { pressed: true, action: 'invoke' };
  };
  let reply;
  const guide = async (initial, read, press) => {
    const session = attach(initial, read, press, new Set(['Save']), async () => ({
      heading: events.length ? 'Saved' : 'Editor', confirmed: !!events.length, events,
    }));
    const view = await session.observe();
    assert.deepEqual(view.buttons, ['Save']);
    const command = { snapshot_id: view.snapshot_id, ref: 'r0' };
    reply = await session.press(command);
    assert.deepEqual(await session.press(command), { status: 'stale' });
  };
  const result = await pressWindow(first, recorder, {}, 'Editor', ask, guide);
  assert.equal(result.totals.controls, 1);
  assert.equal(marks, 2);
  assert.equal(calls, fault === 'replace' ? 0 : 1);
  return { reply, entry: result.pages[0].controls[0], gaps: result.gaps };
}

test('guide invokes just its selected control and uses only the closing interval', async () => {
  const { entry, reply, gaps } = await windowRun();
  assert.equal(reply.view.confirmed, true);
  assert.deepEqual(entry.server_sites, [site]);
  assert.equal(entry.name, 'Save');
  assert.equal(entry.server_python, '3.13');
  assert.deepEqual(gaps, []);
});

test('visible success and insufficient evidence remain separate', async () => {
  const { entry, reply, gaps } = await windowRun('unanswered');
  assert.equal(reply.view.confirmed, true);
  assert.equal(entry.state, 'pressed');
  assert.equal(entry.server_sites, undefined);
  assert.equal(gaps[0].kind, 'call_tree_not_recorded');
});

for (const fault of ['replace', 'lost', 'double']) {
  test(fault + ' cannot cause attribution or batch fallback', async () => {
    const { entry, reply } = await windowRun(fault);
    assert.equal(reply.status, fault === 'replace' ? 'stale' : 'unknown');
    assert.equal(entry.state, 'failed');
    assert.equal(entry.server_sites, undefined);
  });
}
