// The brands of Rune Icons that the analyzer misses, ranked by use (benchmarks/README.md, "Rune coverage").
//
// node benchmarks/rune-coverage.mjs candidates LISTS.json BRANDS.json PACKAGE_DIR
//   Every brand with a package of the lists that the built package at PACKAGE_DIR does not recognise, best share first.
//   LISTS.json is the output of `ecosystem-coverage.mjs fetch`; BRANDS.json the records of runeicons-brands 0.1.0 as
//   Daodan reads them from the syntax tree of the package's data module (`registry_build.read_brands`), never run.
// node benchmarks/rune-coverage.mjs check LISTS.json BRANDS.json DECISIONS.json PACKAGE_DIR
//   For every kept brand of DECISIONS.json, that each of its packages is in the lists, is the brand's by point 2 of the
//   rule, and is recognised by the built package at PACKAGE_DIR as the brand's technology.
import { readFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const [command, ...args] = process.argv.slice(2);

// A name cut to lower-case letters and digits; the rule's own comparison, on identifiers without grammar.
const norm = (text) => text.toLowerCase().replace(/[^a-z0-9]/g, '');
const host = (url) => {
  try {
    return new URL(url).hostname.replace(/^www\./, '');
  } catch {
    return '';
  }
};

async function brandsOf(file) {
  return JSON.parse(await readFile(file, 'utf8'));
}

// The names a package answers to under point 2: its name, its npm scope, the last segment of its name.
function namesOf(name) {
  const names = new Set([norm(name)]);
  const scope = /^@([^/]+)\//.exec(name);
  if (scope) names.add(norm(scope[1]));
  names.add(norm(name.split(/[/:]/).at(-1)));
  names.delete('');
  return names;
}

function joiner(brands, lists) {
  const byName = new Map();
  for (const brand of brands) {
    for (const key of [norm(brand.slug), norm(brand.name)]) if (key && !byName.has(key)) byName.set(key, brand);
  }
  const codeHosts = new Set();
  for (const { packages } of Object.values(lists.ecosystems))
    for (const row of packages) if (row.repositoryUrl) codeHosts.add(host(row.repositoryUrl));
  const byHost = new Map();
  for (const brand of brands) {
    const site = host(brand.site ?? '');
    if (site && !codeHosts.has(site)) (byHost.get(site) ?? byHost.set(site, []).get(site)).push(brand);
  }
  return (row) => {
    const found = new Map();
    for (const key of namesOf(row.name)) if (byName.has(key)) found.set(byName.get(key).slug, 'name');
    const home = host(row.homepage ?? '');
    for (const brand of byHost.get(home) ?? []) if (!found.has(brand.slug)) found.set(brand.slug, 'site');
    return found;
  };
}

async function matcher(root) {
  const url = (file) => pathToFileURL(resolve(root, 'dist', file));
  await import(url('autoload.js'));
  const { dependencies } = await import(url('index.js'));
  return (name, type) => [...dependencies.detect([name], type).keys()].sort();
}

async function candidates(lists, brands, root) {
  const join = joiner(brands, lists);
  const detect = await matcher(root);
  const out = new Map();
  for (const [type, { packages }] of Object.entries(lists.ecosystems)) {
    const top = packages[0]?.dependentRepos ?? 1;
    for (const row of packages) {
      const joined = join(row);
      if (joined.size === 0 || detect(row.name, type).length > 0) continue;
      for (const [slug, by] of joined) {
        const entry = out.get(slug) ?? { slug, share: 0, packages: [] };
        const share = row.dependentRepos / top;
        entry.share = Math.max(entry.share, share);
        entry.packages.push({ type, name: row.name, by, share: Number(share.toFixed(6)), description: row.description.slice(0, 100) });
        out.set(slug, entry);
      }
    }
  }
  const names = new Map(brands.map((brand) => [brand.slug, brand]));
  return [...out.values()]
    .sort((a, b) => b.share - a.share)
    .map((entry, index) => ({ rank: index + 1, ...entry, name: names.get(entry.slug).name, group: names.get(entry.slug).group,
                              site: names.get(entry.slug).site, share: Number(entry.share.toFixed(6)) }));
}

async function check(lists, brands, decisions, root) {
  const join = joiner(brands, lists);
  const detect = await matcher(root);
  const problems = [];
  for (const [slug, decision] of Object.entries(decisions.brands)) {
    if (decision.keep !== true) continue;
    for (const { type, name, tech = decision.tech } of decision.packages) {
      const row = lists.ecosystems[type]?.packages.find((item) => item.name === name);
      if (!row) problems.push(`${slug}: ${type} ${name} is not in the list`);
      else if (!join(row).has(slug)) problems.push(`${slug}: ${type} ${name} is not the brand's by the rule`);
      else if (!detect(name, type).includes(tech)) problems.push(`${slug}: ${type} ${name} does not give ${tech}`);
    }
  }
  return problems;
}

if (command === 'candidates') {
  const lists = JSON.parse(await readFile(args[0], 'utf8'));
  console.log(JSON.stringify(await candidates(lists, await brandsOf(args[1]), args[2]), null, 1));
} else if (command === 'check') {
  const lists = JSON.parse(await readFile(args[0], 'utf8'));
  const decisions = JSON.parse(await readFile(args[2], 'utf8'));
  const problems = await check(lists, await brandsOf(args[1]), decisions, args[3]);
  console.log(problems.join('\n') || 'ok');
  process.exitCode = problems.length > 0 ? 1 : 0;
} else {
  throw new Error('Expected candidates LISTS.json BRANDS.json PACKAGE_DIR or check LISTS.json BRANDS.json DECISIONS.json PACKAGE_DIR');
}
