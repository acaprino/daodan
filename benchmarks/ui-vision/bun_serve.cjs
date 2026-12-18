'use strict';
// Experiment: the call sites a served Bun app runs between two marks of step 7's driver (`app.cjs`,
// `makeRecorder`). Loaded with `bun run --preload` on the app's command line (`CONVERTX_PRELOAD`,
// `convertx.cjs`; through `BUN_OPTIONS` Bun 1.4.4 exited), in Kiri, beside a staged copy of
// Daodan's own Bun recorder that exports its loader (`convertx_probe.py`, `--server`).
// It writes callers only: no callee, no symbol, no handler. A count of sites says the server ran
// project code for a press, never which function answered (`convertx.md`, «Server side»).
const fs = require('node:fs');
const { watchProject, sharedRecorder } = require('./loader.cjs');

const shared = sharedRecorder();
const dir = process.env.DYN_INTERVAL_DIR;
const sites = new Map(), missing = new Set();
shared.callHooks(id => {
  if (sites.has(id)) return;
  const [file, line, column, ...name] = id.split('|');
  sites.set(id, { file, line: Number(line), column: Number(column), name: name.join('|') });
}, () => {})(globalThis);
watchProject(process.env.DYN_ROOT, require(process.env.DYN_BABEL), shared, new Map(), file => missing.add(file));
process.on('SIGUSR2', () => {
  const seq = fs.readFileSync(dir + '/seq', 'utf8').trim();
  const file = dir + '/interval-' + seq + '-' + process.pid + '.json';
  fs.writeFileSync(file + '.tmp', JSON.stringify({ sites: [...sites.values()], missing: [...missing] }));
  sites.clear();
  fs.renameSync(file + '.tmp', file);
});
fs.mkdirSync(dir, { recursive: true });
fs.writeFileSync(dir + '/ready-' + process.pid, Bun.version);
