'use strict';
// Offline adapter checks with the published action schema and no browser or model.
const { test } = require('node:test');
const assert = require('node:assert/strict');
const { readers } = require('./readers.cjs');

const point = { locate: { center: [25, 50] } };
function setup() {
  const events = [];
  const native = { reader: 'tk', buttons: ['One', 'Two'], press: async i => events.push(i) };
  const canvas = {
    reader: 'midscene', buttons: [], image: 'screen',
    canTap: async ([x, y]) => x === 25 && y === 50,
    tap: async tap => tap(),
  };
  let view;
  const adapter = readers(async () => view);
  const actions = adapter.actions([{ name: 'Tap', call: () => events.push('tap') }], () => { throw Error('abort'); });
  const call = (name, value) => actions.find(a => a.name === name).call(value);
  async function capture(next, turn) {
    view = next;
    return adapter.capture([{ role: 'system', content: 'planner' }], turn);
  }
  return { events, native, canvas, capture, authorize: adapter.authorize, call };
}

test('the same actions can switch to vision and back without reusing a native ref', async () => {
  const { events, native, canvas, capture, authorize, call } = setup();
  const first = await capture(native, 1);
  assert.equal(first.image, null);
  assert.equal(first.messages[0].content, 'planner');
  const stale = JSON.parse(first.messages.at(-1).content).controls[1];
  assert(await authorize('PressRef', { ref: stale.ref }));
  await call('PressRef', { ref: stale.ref });
  assert.equal((await capture(canvas, 2)).image, 'screen');
  assert(await authorize('Tap', point));
  await call('Tap', point);
  await capture(native, 3);
  assert.equal(await authorize('PressRef', { ref: stale.ref }), false);
  assert.equal(await authorize('PressRef', { ref: 's3r1' }), false);
  assert.deepEqual(events, [1, 'tap']);
});

test('coordinates cannot bypass a native refusal or change after approval', async () => {
  const { events, native, canvas, capture, authorize, call } = setup();
  await capture(native, 1);
  assert.equal(await authorize('Tap', point), false);
  await capture(canvas, 2);
  assert.equal(await authorize('PressRef', { ref: 's1r1' }), false);
  await capture(canvas, 3);
  assert.equal(await authorize('Tap', { locate: { center: [0, 0] } }), false);
  await capture(canvas, 4);
  assert(await authorize('Tap', point));
  await assert.rejects(call('Tap', { locate: { center: [3, 5] } }), /abort/);
  await assert.rejects(call('Tap', point), /abort/);
  assert.deepEqual(events, []);
});

test('a lost acknowledgement consumes the press and aborts without another click', async () => {
  const { events, native, capture, authorize, call } = setup();
  await capture({ ...native, press: async i => { events.push(i); throw Error('unknown'); } }, 1);
  const action = { ref: 's1r0' };
  assert(await authorize('PressRef', action));
  await assert.rejects(call('PressRef', action), /abort/);
  await assert.rejects(call('PressRef', action), /abort/);
  assert.equal(await authorize('Tap', point), false);
  assert.deepEqual(events, [0]);
});
