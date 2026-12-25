'use strict';
// A deterministic client of the existing guided reader, entirely inside Kiri.
const fs = require('node:fs');
const { execFileSync } = require('node:child_process');
const app = require('./app.cjs');
const { attach } = require('./ui_window.cjs');
const [toolkit, mode] = process.argv.slice(2);
const out = '/tmp/' + mode;
const read = file => JSON.parse(fs.readFileSync(out + '/' + file));
const views = [], attempts = [];
let pid;

async function guide(first, refresh, invoke) {
  function inspect() {
    const state = read('state.json');
    const window = JSON.parse(execFileSync('/usr/bin/python3',
      ['-I', __dirname + '/window_probe.py', '2'], { timeout: 5000 }));
    pid ??= state.pid;
    if (state.pid !== pid || state.heading !== window.title) throw new Error('unconfirmed window');
    return { ...state, id: window.id };
  }
  const visit = attach(first, refresh, invoke, new Set(['Open', 'Save']), inspect);
  function witness(view) {
    const { heading, id } = inspect();
    views.push({ heading, id, buttons: view?.buttons });
  }
  const home = await visit.observe();
  witness(home);
  if (!home || home.buttons.indexOf('Open') < 0) return;
  const open = { snapshot_id: home.snapshot_id, ref: 'r' + home.buttons.indexOf('Open') };
  const result = await visit.press(open);
  attempts.push(result.status);
  if (result.status !== 'executed') return;
  witness(result.view);
  attempts.push((await visit.press(open)).status);
  const next = await visit.observe();
  if (!next || next.buttons.indexOf('Save') < 0) return;
  const saved = await visit.press({ snapshot_id: next.snapshot_id, ref: 'r' + next.buttons.indexOf('Save') });
  attempts.push(saved.status);
  witness(saved.view);
}

async function run() {
  fs.mkdirSync(out);
  fs.copyFileSync(__dirname + '/sequence.py', out + '/sequence.py');
  const site = out + '/site';
  execFileSync('/usr/bin/python3', ['-I', __dirname + '/python_record.py', 'site', site]);
  process.env.DAODAN_APP_ENV = JSON.stringify({ PYTHONPATH: site, DYN_ROOT: out, DYN_INTERVAL_DIR: out + '/intervals' });
  process.env.DAODAN_READY_WINDOW = process.env.DAODAN_PRESS_WINDOW = '1';
  await app.run([out, '0', out, '-', '20', 'exec /usr/bin/python3 -B sequence.py ' + toolkit + ' ' + mode],
    null, undefined, mode === 'guided' ? guide : undefined);
  fs.writeFileSync(out + '/views.json', JSON.stringify({ views, attempts }));
}

run().catch(error => { console.error(error.message); process.exitCode = 1; });
