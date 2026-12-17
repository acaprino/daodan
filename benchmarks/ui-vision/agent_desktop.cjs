'use strict';
// Only a fixture on a dedicated display may offer pixels. ComputerDevice supplies the device
// primitives. It never plans an action or sends a model request.
const assert = require('node:assert/strict');
const { randomUUID } = require('node:crypto');
const { isDeepStrictEqual: same } = require('node:util');
const { WINDOW_BUTTONS } = require('../../daodan/core/dynamic/app.cjs');
const { drive } = require('./agent_driver.cjs');
const { withWindow, nativeReading, invoke } = require('./desktop.cjs');

const [, , mode, names, fault] = process.argv;
const allowed = new Set(JSON.parse(names));
const send = value => process.stdout.write(JSON.stringify(value) + '\n');
const visualOnly = mode === 'tk-visual';
// Reserve stdout for the channel, including during device startup.
console.log = console.info = console.warn = () => {};

async function desktop({ input, observe: inspect }) {
  let current, device, identity;
  const readers = [];

  async function read() {
    const reading = visualOnly ? null : await nativeReading();
    const state = await inspect();
    assert(state.focused && state.window && (!identity || identity === state.window));
    identity = state.window;
    return { reading, state };
  }

  function controls(reading) {
    return reading?.controls.filter(c => WINDOW_BUTTONS.includes(c.role) && allowed.has(c.name)) || [];
  }

  async function observe() {
    current = await read();
    const { reading, state } = current;
    const buttons = controls(reading).map(c => c.name);
    const capture = !!state.region && (visualOnly || reading.roles.Canvas === 1);
    return { snapshot_id: randomUUID(), heading: state.title || '', buttons, capture, point: capture,
      confirmed: state.confirmed, message: state.confirmed ? state.title : '' };
  }

  async function pixels() {
    if (!device) {
      const { ComputerDevice } = require('@midscene/computer');
      device = new ComputerDevice();
      await device.connect();
    }
    const [, left, top, width, height] = current.state.region;
    const image = await device.screenshotBase64();
    assert(image.startsWith('data:image/png;base64,'));
    // Re-encode the exact crop to discard timestamps and compare lossless pixels on a second read.
    const sharp = require('sharp');
    const png = await sharp(Buffer.from(image.split(',')[1], 'base64')).extract({ left, top, width, height })
      .png().toBuffer();
    return { png, width, height, left, top };
  }

  async function capture() {
    const frame = await pixels();
    assert(same(await read(), current));
    if (fault === 'repaint' || fault === 'focus') await inspect(fault);
    return frame;
  }

  async function dispatch(reader, act, at) {
    const { count, points } = current.state;
    readers.push(reader);
    try {
      await act();
      const view = await observe();
      const state = current.state;
      const hit = state.count === count + 1 && same(state.points, at ? [...points, at] : points) ? state.last : null;
      return { status: 'executed', hit, view };
    } catch { return { status: 'unknown' }; }
  }

  async function press({ ref }) {
    const { reading, state } = current;
    const buttons = controls(reading);
    const target = buttons.find((_, i) => ref === 'r' + i);
    if (!target || buttons.filter(c => c.name === target.name).length !== 1) return { status: 'denied' };
    if (fault === 'replace') await inspect('replace');
    if (!same(await read(), current)) return { status: 'stale' };
    return dispatch(reading.by || 'atspi', () => invoke(reading, target, inspect, state));
  }

  async function point({ x, y }, frame) {
    const at = [frame.left + x, frame.top + y];
    if (!same(await read(), current) || !(await pixels()).png.equals(frame.png)) return { status: 'stale' };
    if (await inspect(JSON.stringify(at)) !== true) return { status: 'denied' };
    return dispatch('visual', () => device.inputPrimitives.pointer.tap({ x: at[0], y: at[1] }), at);
  }

  try {
    await drive({ input, send }, { observe, press, capture, point });
    return { readers };
  } finally { await device?.destroy(); }
}

withWindow(mode, desktop).then(send).catch(error => { console.error(error); process.exitCode = 1; });
