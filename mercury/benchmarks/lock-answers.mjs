/**
 * What pnpm and Yarn say of the releases in their own lockfiles, for the check of Mercury's readers (lockfiles.ts). Asks
 * a published release again about every project of `lock-answers.json` and writes its answers there. Yarn reads the
 * lockfile for `yarn info`, and pnpm's overrider reads the requests. Nothing is installed or run.
 *
 *   node benchmarks/lock-answers.mjs yarn PATH_OF_YARN_JS
 *   node benchmarks/lock-answers.mjs pnpm FOLDER
 *
 * FOLDER holds `@pnpm/config.parse-overrides` and `@pnpm/hooks.read-package-hook`, installed with `--ignore-scripts`.
 */
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

import { parse } from 'yaml';

const DATA = path.join(import.meta.dirname, 'lock-answers.json');
const [manager, tool] = process.argv.slice(2);
const json = (text) => JSON.parse(text);

/** The locator that answers each request: `cart@npm:1.0.0 paint` is `paint@npm:2.0.0`. */
function yarn(folder) {
  const arguments_ = [path.resolve(tool), 'info', '--all', '--recursive', '--json'];
  const environment = {
    PATH: path.dirname(process.execPath),
    HOME: folder,
    YARN_ENABLE_TELEMETRY: '0',
  };
  const text = execFileSync(process.execPath, arguments_, {
    cwd: folder,
    encoding: 'utf8',
    env: environment,
  });
  const found = {};
  for (const line of text.split('\n').filter((one) => one.startsWith('{'))) {
    const { value, children } = json(line);
    for (const { descriptor, locator } of children.Dependencies ?? [])
      found[`${value} ${descriptor.slice(0, descriptor.indexOf('@', 1))}`] = locator;
  }
  return found;
}

/**
 * The rules that pnpm applies, each with a release that answers a request it moved. A marker in place of the value tells
 * which rule pnpm took. A request of a manifest counts when pnpm wrote the same text in the lockfile. The lockfile keeps
 * no request of a package: pnpm is asked with `*`, which every range meets, and a key with a range proves nothing there.
 */
async function pnpm(folder) {
  const load = async (name) => {
    const at = path.join(path.resolve(tool), 'node_modules', name);
    const { exports: main } = json(fs.readFileSync(path.join(at, 'package.json'), 'utf8'));
    return import(pathToFileURL(path.join(at, main['.'].default ?? main['.'])));
  };
  const { parseOverrides } = await load('@pnpm/config.parse-overrides');
  const { createReadPackageHook } = await load('@pnpm/hooks.read-package-hook');
  const lock = parse(fs.readFileSync(path.join(folder, 'pnpm-lock.yaml'), 'utf8'));
  const rules = parseOverrides(lock.overrides ?? {}, {});
  if (rules.length === 0) return [];
  const hook = (overrides) =>
    createReadPackageHook({ ignoreCompatibilityDb: true, lockfileDir: folder, overrides });
  const real = hook(rules);
  const marked = hook(
    rules.map((rule, n) =>
      rule.converge ? rule : { ...rule, newBareSpecifier: `0.0.0-rule.${n}` }
    )
  );
  const which = (text) => rules[/^0\.0\.0-rule\.(\d+)$/.exec(text)?.[1]];
  const found = new Set();
  const add = ({ selector }, name, version) => {
    const release = version.replace(/\(.*/, '');
    found.add(`${selector} -> ${release.includes('@', 1) ? release : `${name}@${release}`}`);
  };
  const groups = ['dependencies', 'devDependencies', 'optionalDependencies'];
  for (const [id, importer] of Object.entries(lock.importers)) {
    const at = path.join(folder, id);
    const manifest = json(fs.readFileSync(path.join(at, 'package.json'), 'utf8'));
    const applied = await real(structuredClone(manifest), at);
    const marks = await marked(structuredClone(manifest), at);
    for (const group of groups)
      for (const [name, { specifier, version }] of Object.entries(importer[group] ?? {})) {
        const rule = which(marks[group]?.[name]);
        if (rule && applied[group][name] === specifier) add(rule, name, version);
      }
  }
  for (const [id, snapshot] of Object.entries(lock.snapshots ?? {})) {
    const key = id.replace(/\(.*/, '');
    const split = key.indexOf('@', 1);
    const parent = { name: key.slice(0, split), version: key.slice(split + 1) };
    for (const group of groups)
      for (const [name, version] of Object.entries(snapshot[group] ?? {})) {
        if (lock.packages[key]?.peerDependencies?.[name]) continue;
        const marks = await marked({ ...parent, [group]: { [name]: '*' } });
        const rule = which(marks[group]?.[name]);
        if (rule && !rule.targetPkg.bareSpecifier) add(rule, name, version);
      }
  }
  return [...found].sort();
}

const data = json(fs.readFileSync(DATA, 'utf8'));
const ask = { yarn, pnpm }[manager];
for (const project of Object.values(data[manager])) {
  const folder = fs.mkdtempSync(path.join(os.tmpdir(), 'lock-answers-'));
  try {
    for (const [file, text] of Object.entries(project.files)) {
      fs.mkdirSync(path.dirname(path.join(folder, file)), { recursive: true });
      fs.writeFileSync(path.join(folder, file), text);
    }
    project.answer = await ask(folder);
  } finally {
    fs.rmSync(folder, { recursive: true });
  }
}
fs.writeFileSync(DATA, `${JSON.stringify(data, null, 1)}\n`);
