'use strict';
// A synthetic application only, launched by the step 7 driver. The adapter holds neither
// the recorder nor the model. The real session receives no files, code, pixels or raw calls.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const { execFileSync } = require('node:child_process');
const { createInterface } = require('node:readline');
const path = require('node:path');
const app = require('../../daodan/core/dynamic/app.cjs');
const { drive } = require('./agent_driver.cjs');

const [, , mode, names] = process.argv;
const allowed = names && new Set(JSON.parse(names));
const dynamic = path.resolve(__dirname, '../../daodan/core/dynamic');
const out = path.join(process.env.HOME, 'out');
const read = file => JSON.parse(fs.readFileSync(path.join(out, file), 'utf8'));
const send = data => process.stdout.write(JSON.stringify(data) + '\n');
const input = createInterface({ input: process.stdin });
const done = 'Weekly Reports saved';

async function guide({ observe, press }) {
  const view = data => data?.confirmed ? { ...data, message: data.heading } : data;
  await drive({ input, send }, {
    observe: async () => view(await observe()),
    async press(command) {
      const result = await press(command);
      if (result.view) result.view = view(result.view);
      return result;
    },
  });
}

async function browser(ready, folder, name, running) {
  const { browserPilot, explore } = require('../../daodan/core/dynamic/explore.cjs');
  const { attach } = require('../../daodan/core/dynamic/ui_buttons.cjs');
  if (!allowed) return explore(ready, folder, name, [], null, running);
  const pilot = await browserPilot();
  pilot.onArrival = async (page, origin, measure) => {
    const confirmed = async () => (await page.getByRole('heading').innerText({ timeout: 1000 })) === done;
    const session = attach(page, origin, allowed, confirmed, measure);
    try { await guide({ observe: session.observe, press: session.act }); }
    finally { session.close(); }
  };
  await explore(ready, folder, name, [], pilot, running);
}

async function windowGuide(first, refresh, invoke) {
  const { attach } = require('../../daodan/core/dynamic/ui_window.cjs');
  let id;
  function inspect() {
    const { events, title } = read('state.json');
    const window = JSON.parse(execFileSync('/usr/bin/python3', ['-I', path.join(dynamic, 'window_probe.py'), '1'],
      { timeout: 3000 }));
    id ||= window.id;
    assert(window.id === id && title === window.title);
    return { events, heading: title, confirmed: title === done };
  }
  await guide(attach(first, refresh, invoke, allowed, inspect));
}

async function run() {
  assert(['web', 'tk'].includes(mode));
  fs.mkdirSync(out, { mode: 0o700 });
  if (mode === 'tk') {
    assert(process.env.XAUTHORITY?.startsWith(path.join(process.env.HOME, 'xvfb-run.')));
    process.env.DAODAN_READY_WINDOW = process.env.DAODAN_PRESS_WINDOW = '1';
  }
  fs.copyFileSync(path.join(__dirname, 'step7_fixture.py'), path.join(out, 'fixture.py'));
  const site = path.join(out, 'site');
  execFileSync('/usr/bin/python3', ['-I', path.join(dynamic, 'python_record.py'), 'site', site]);
  process.env.DAODAN_APP_ENV = JSON.stringify({ PYTHONPATH: site, DYN_ROOT: out, DYN_INTERVAL_DIR: path.join(out, 'intervals') });
  await app.run([out, '0', out, '-', '15', 'exec /usr/bin/python3 -B fixture.py ' + mode],
    mode === 'web' ? browser : null, undefined, allowed && windowGuide);
  const started = read('app-0.json');
  assert(started.state === 'ready' && !started.between_error && !started.left.length);
  // The host collects driver evidence through the normal named outputs, outside the agent channel.
  if (allowed) send({ closed: true });
}

run().catch(error => { console.error('Step 7 fixture failed', error.name); process.exitCode = 1; })
  .finally(() => input.close());
