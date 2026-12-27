'use strict';
// A single private display and the same reader throughout. The host sees only synthetic
// refs. The pilot has to verify an actual event and the visible effect independently.
const { randomBytes } = require('node:crypto');
const { isDeepStrictEqual: same } = require('node:util');
const { WINDOW_BUTTONS } = require('./app.cjs');

function attach(first, read, invoke, allowed, inspect) {
  let current, initial = first;
  const by = first.by;
  async function observe() {
    current = null;
    const reading = initial || await read();
    initial = null;
    if (reading.by !== by || reading.apps !== 1 || reading.cut !== false || !Array.isArray(reading.controls)) return null;
    const candidates = reading.controls.filter(c => WINDOW_BUTTONS.includes(c.role) && allowed.has(c.name));
    const targets = candidates.filter(c => candidates.filter(o => o.name === c.name).length === 1).slice(0, 30);
    const state = await inspect();
    const snapshot_id = randomBytes(6).toString('hex');
    current = { reading, targets, state, snapshot_id };
    return { snapshot_id, heading: state.heading, buttons: targets.map(c => c.name), confirmed: state.confirmed };
  }

  async function press(command) {
    const before = current;
    current = null;
    if (!before || command?.snapshot_id !== before.snapshot_id) return { status: 'stale' };
    const target = before.targets.find((_, i) => command.ref === 'r' + i);
    if (!target || Object.keys(command).length !== 2) return { status: 'denied' };
    let status = 'blocked', delivered = false;
    try {
      const pressed = await invoke(target, {
        async current() {
          status = same(await read(), before.reading) && same(await inspect(), before.state) ? 'unknown' : 'stale';
          return status === 'unknown';
        },
        refused() { status = 'blocked'; }, // The reader explicitly reported not_delivered.
        async delivered() {
          delivered = same((await inspect()).events, [...before.state.events, target.name]);
          return delivered;
        },
      });
      if (!pressed || !delivered) return { status };
      return { status: 'executed', hit: target.name, view: await observe().catch(() => null) };
    } catch { return { status }; }
  }
  return { observe, press };
}

module.exports = { attach };
