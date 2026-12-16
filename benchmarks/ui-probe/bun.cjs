'use strict';
// In Kiri, use Daodan's own loader and call hooks. This pilot measures call sites,
// not callees: no bun:test lifecycle, fake callee or symbol resolution.
const fs = require('node:fs');
const {watchProject, sharedRecorder} = require('./loader.cjs');
const shared = sharedRecorder();
const dir = process.env.PROBE_INTERVAL;
const sites = new Map(), missing = new Set();
shared.callHooks(id => {
  if (sites.has(id)) return;
  const [file, line, column, ...name] = id.split('|');
  sites.set(id, {file, line: Number(line), column: Number(column), name: name.join('|')});
}, () => {})(globalThis);
watchProject(process.env.DYN_ROOT, require(process.env.DYN_BABEL), shared, new Map(), file => missing.add(file));
process.on('SIGUSR2', () => {
  const seq = fs.readFileSync(dir + '/seq', 'utf8').trim();
  const file = dir + '/interval-' + seq + '-' + process.pid + '.json';
  fs.writeFileSync(file + '.tmp', JSON.stringify({sites: [...sites.values()], missing: [...missing]}));
  sites.clear();
  fs.renameSync(file + '.tmp', file);
});
fs.writeFileSync(dir + '/ready-' + process.pid, Bun.version);
