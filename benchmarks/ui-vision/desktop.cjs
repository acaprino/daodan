'use strict';
// The private fixture owns its window and reports visible text and callbacks. The real step 7
// readers own widget identity and invocation. Neither a returned invocation nor a tap proves a hit.
const { createInterface } = require('node:readline');
const { spawn } = require('node:child_process');
const { once } = require('node:events');
const path = require('node:path');
const assert = require('node:assert/strict');
const { readWindow, pressWindow } = require('../../daodan/core/dynamic/app.cjs');

async function withWindow(mode, run) {
  assert(process.env.XAUTHORITY?.startsWith(path.join(process.env.HOME, 'xvfb-run.')));
  const child = spawn('/usr/bin/python3', ['-I', '-B', path.join(__dirname, 'desktop_fixture.py'), '--' + mode],
    { stdio: ['pipe', 'pipe', 'inherit'] });
  const closed = once(child, 'close');
  const lines = createInterface({ input: child.stdout })[Symbol.asyncIterator]();
  const read = async () => JSON.parse((await lines.next()).value);
  const input = createInterface({ input: process.stdin });
  async function observe(request = 'observe') {
    child.stdin.write(request + '\n');
    return read();
  }
  try {
    const rects = await read();
    const result = await run({ input, observe, rects });
    child.stdin.end('read\n');
    const evidence = await read();
    assert.equal((await closed)[0], 0);
    return { ...result, ...evidence, closed: true };
  } finally { input.close(); child.kill(); }
}

async function nativeReading() {
  const reading = await readWindow(1);
  assert(reading.apps === 1 && reading.cut === false && Array.isArray(reading.controls));
  return reading;
}

async function invoke(reading, control, observe, { title, count }) {
  // A synthetic callback counter stands in for the project recorder only in these two probes.
  const marks = [];
  const recorder = { async mark() { marks.push((await observe()).count); return { ok: true, sites: [] }; } };
  const report = await pressWindow({ ...reading, controls: [control] }, recorder, {}, title);
  assert(report.totals.pressed === 1);
  assert.deepEqual(marks, [count, count + 1]);
}

module.exports = { withWindow, nativeReading, invoke };
