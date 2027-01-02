/**
 * What npm itself says of the overrides of a project, for the check of Mercury's own reading (npmTree.ts). It asks npm's
 * published class to read each folder from the disk, as `npm ls --package-lock-only` does. Nothing is installed or run.
 *
 *   node benchmarks/npm-pairs.mjs FOLDER... | PROJECTS.json
 *
 * A JSON file holds projects by name, as `npm-overrides.json` does. They are written in a temporary folder.
 *
 * Prints, by project, `pairs`: a rule and a slot of the lock that answers a request the rule moved. `error` is npm's
 * refusal. A slot is `elsewhere` when the rule asks for a file, an address or a package of another name, and `kept` when
 * npm accepts its release for the request alone, because the rule came after the lock.
 */
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

import Arborist from '@npmcli/arborist';
import { parse } from 'ini';
import npa from 'npm-package-arg';

/** Everything that the root asks for, directly or not. */
function reachable(root) {
  const seen = new Set();
  const left = [root];
  while (left.length > 0) {
    const node = left.pop();
    if (seen.has(node)) continue;
    seen.add(node);
    if (node.isLink) left.push(node.target);
    for (const { to } of node.edgesOut.values()) if (to) left.push(to);
  }
  return seen;
}

async function pairs(folder) {
  const config = path.join(folder, '.npmrc');
  const settings = fs.existsSync(config) ? parse(fs.readFileSync(config, 'utf8')) : {};
  const legacyPeerDeps = [true, 'true', ''].includes(settings['legacy-peer-deps']);
  const tree = await new Arborist({ path: folder, offline: true, legacyPeerDeps }).loadVirtual();
  const rows = new Map();
  for (const from of reachable(tree)) {
    for (const edge of from.edgesOut.values()) {
      const rule = edge.overrides;
      if (!rule || rule.isRoot || rule.name !== edge.name || rule.value === '*') continue;
      // `edge.error` can be older than the rule that npm gave to the request last.
      if (!edge.to || edge.to.isLink || edge.to.inDepBundle || !edge.satisfiedBy(edge.to)) continue;
      const chain = [...rule.ancestry()].filter((one) => !one.isRoot).map((one) => one.key);
      const spec = npa.resolve(edge.name, edge.spec);
      const target = spec.subSpec ?? spec;
      const { location, packageName: name, version } = edge.to;
      const row = { rule: chain.reverse(), value: rule.value, location, name, version };
      if (!target.registry || target.name !== name) row.elsewhere = true;
      else if (!edge.to.satisfies(`${edge.name}@${edge.spec}`)) row.kept = true;
      rows.set(JSON.stringify([row.rule, location]), row);
    }
  }
  return [...rows.keys()].sort().map((key) => rows.get(key));
}

const [first, ...others] = process.argv.slice(2);
const root = fs.mkdtempSync(path.join(os.tmpdir(), 'npm-pairs-'));
const found = {};
try {
  const made = first.endsWith('.json') ? JSON.parse(fs.readFileSync(first, 'utf8')) : undefined;
  for (const [name, { files }] of Object.entries(made ?? {}))
    for (const [file, content] of Object.entries(files)) {
      fs.mkdirSync(path.dirname(path.join(root, name, file)), { recursive: true });
      const text = typeof content === 'string' ? content : JSON.stringify(content);
      fs.writeFileSync(path.join(root, name, file), text);
    }
  for (const name of made ? Object.keys(made) : [first, ...others]) {
    try {
      found[name] = { pairs: await pairs(path.resolve(made ? root : '.', name)) };
    } catch (error) {
      found[name] = { pairs: [], error: error.code ?? error.message };
    }
  }
} finally {
  fs.rmSync(root, { recursive: true });
}
process.stdout.write(JSON.stringify(found));
