import { execFile } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { promisify } from 'node:util';

import { afterAll, expect, test } from 'vitest';

import { Inventory } from '../../../inventory.js';
import { FakeProvider } from '../../../provider/fake.js';

// Mercury's reading against npm's own class, which reads the same files from the disk (benchmarks/npm-pairs.mjs). Both use
// the installed Arborist, so the snapshot holds what npm answered: a release that changes an answer fails the first test.

type Files = Record<string, unknown>;
interface Npm {
  error?: string;
  pairs: { rule: string[]; value: string; location: string; elsewhere?: true; kept?: true }[];
}

const root = mkdtempSync(path.join(tmpdir(), 'npm-pairs-'));

afterAll(() => {
  rmSync(root, { recursive: true });
});

async function npm(projects: Record<string, Files>): Promise<Record<string, Npm>> {
  const file = path.join(root, 'projects.json');
  const rows = Object.entries(projects).map(([name, files]) => [name, { files }]);
  writeFileSync(file, JSON.stringify(Object.fromEntries(rows)));
  const { stdout } = await promisify(execFile)(
    process.execPath,
    ['benchmarks/npm-pairs.mjs', file],
    { maxBuffer: 2 ** 26 }
  );
  return JSON.parse(stdout) as Record<string, Npm>;
}

async function mercury(files: Files): Promise<{ pairs: string[]; gaps: string[] }> {
  const provider = new FakeProvider({
    paths: {},
    files: Object.fromEntries(
      Object.entries(files).map(([file, content]) => [`/${file}`, JSON.stringify(content)])
    ),
  });
  const inventory = new Inventory();
  for (const file of Object.keys(files))
    await inventory.read({ name: path.basename(file), type: 'file', fp: `/${file}` }, provider);
  await inventory.finish();
  const pairs = inventory.nodeOverrides
    .filter(({ lock }) => lock === 'package-lock.json')
    .flatMap(({ selector, locations = [] }) => {
      const rule = selector.map(({ name, range }) =>
        range === undefined ? name : `${name}@${range}`
      );
      return locations.map((at) => `${rule.join(' > ')}: ${at}`);
    });
  const gaps = inventory.readerGaps.map(({ reason }) => reason);
  return { pairs: pairs.sort(), gaps: gaps.filter((one) => one.startsWith('override-')) };
}

/**
 * npm's pairs in Mercury's words, without the slots that hold something else than the rule asks for. When nobody in the
 * project declares a `$name`, npm asks for what the package asked: the rule moves nothing, and Mercury leaves a gap.
 */
const placed = ({ pairs }: Npm, manifest: unknown): string[] => {
  const { overrides, ...tables } = manifest as Record<string, Record<string, string>>;
  const declared = new Set(
    Object.values(tables).flatMap((table) => Object.keys(table).filter((name) => table[name]))
  );
  return pairs
    .filter(({ elsewhere, kept }) => !elsewhere && !kept)
    .filter(({ value }) => !value.startsWith('$') || declared.has(value.slice(1)))
    .map(({ rule, location }) => `${rule.join(' > ')}: ${location}`)
    .sort();
};

const written = JSON.parse(readFileSync('benchmarks/npm-overrides.json', 'utf8')) as Record<
  string,
  { files: Files }
>;
const made = Object.fromEntries(Object.entries(written).map(([name, { files }]) => [name, files]));

test('ties a rule to the same slots as npm in the locks that npm wrote', async () => {
  const theirs = await npm(made);

  expect(theirs).toMatchSnapshot();

  for (const [name, files] of Object.entries(made)) {
    const { pairs, gaps } = await mercury(files);
    const slots = 'packages' in ((files['package-lock.json'] ?? {}) as Files);

    // A lock of npm 6 holds no slots: Mercury says so.
    expect({ name, pairs }).toStrictEqual({
      name,
      pairs: slots ? placed(theirs[name], files['package.json']) : [],
    });
    expect({ name, refused: gaps.includes('override-refused') }).toStrictEqual({
      name,
      refused: Boolean(theirs[name].error) && 'package-lock.json' in files,
    });
  }
}, 30_000);

const NAMES = ['paint', 'cart', 'mail', 'oil', '@shop/ui', 'glue'] as const;
const RELEASES = ['1.0.0', '1.4.0', '2.0.0', '2.1.0', '3.0.0-rc.1', '3.0.0'] as const;
const RANGES = [
  '1',
  '^1.2',
  '2',
  '~2.0.0',
  '>=1 <3',
  '^3.0.0-0',
  '1 || 3',
  '*',
  '',
  'latest',
] as const;

/**
 * An invented project with random requests, copies and rules, the same for the same seed. npm would not write each of
 * these locks: it reads them all.
 */
function project(seed: number): Files {
  let state = seed;
  const dice = (sides: number): number => (state = (state * 48_271) % 2_147_483_647) % sides;
  const pick = <T>(values: readonly T[]): T => values[dice(values.length)];
  const request = (): string =>
    pick([...RANGES, ...RANGES, 'npm:oil@2', 'npm:@shop/ui@*', 'file:../oil']);
  const many = <T>(most: number, make: () => T): T[] =>
    Array.from({ length: dice(most + 1) }, make);
  const requests = (most: number): Files =>
    Object.fromEntries(many(most, () => [pick(NAMES), request()]));

  // A rule for a direct dependency stops npm, unless it repeats the request. Most rules are for the others.
  const direct = NAMES.slice(0, 2);
  const others = dice(6) ? NAMES.slice(2) : NAMES;
  const packages: Files = {};
  for (const name of NAMES) {
    if (!dice(9)) continue;
    const field = pick([
      'dependencies',
      'dependencies',
      'optionalDependencies',
      'peerDependencies',
    ]);
    packages[`node_modules/${name}`] = { version: pick(RELEASES), [field]: requests(6) };
    // npm never puts the answer to a peer request below the package that makes it.
    for (const inner of field === 'peerDependencies' ? [] : NAMES)
      if (!dice(3))
        packages[`node_modules/${name}/node_modules/${inner}`] = {
          version: pick(RELEASES),
          dependencies: requests(3),
        };
  }
  const rules = (depth: number): Files =>
    Object.fromEntries(
      many(4, (): [string, unknown] => {
        const key = pick(depth ? NAMES : others) + pick(['', '', '', '@1', '@^2', '@>=1 <3', '@3']);
        if (depth < 2 && !dice(2)) return [key, rules(depth + 1)];
        return [depth && !dice(4) ? '.' : key, pick([...RANGES, 'npm:oil@2', '$paint'])];
      })
    );
  // The requests of a member can be newer than their copy in the lock.
  const members = many(3, () => requests(4)).map((dependencies, i) => {
    const bundled = pick([{}, {}, { bundleDependencies: ['oil'] }, { bundledDependencies: true }]);
    const member = { name: `member-${i}`, version: '1.0.0', dependencies, ...bundled };
    packages[member.name] = dice(4) ? member : { ...member, dependencies: requests(4) };
    for (const name of NAMES)
      if (!dice(4))
        packages[`${member.name}/node_modules/${name}`] = {
          version: pick(RELEASES),
          dependencies: requests(3),
        };
    packages[`node_modules/${member.name}`] = { resolved: member.name, link: true };
    return member;
  });
  const manifest = {
    name: 'shop',
    version: '1.0.0',
    ...(members.length > 0 && { workspaces: members.map(({ name }) => name) }),
    dependencies: Object.fromEntries(direct.map((name) => [name, request()])),
  };
  // npm marks what only a peer request needs. Without peer requests it marks nothing, and leaves one of them unmet.
  const peers = dice(3) > 0;
  manifest.dependencies.desk = '1';
  packages['node_modules/desk'] = { version: '1.0.0', peerDependencies: { wax: '1' } };
  if (peers) packages['node_modules/wax'] = { version: '1.0.0', peer: true };
  return {
    'package.json': { ...manifest, overrides: rules(0) },
    'package-lock.json': { lockfileVersion: 3, packages: { '': manifest, ...packages } },
    '.npmrc': `legacy-peer-deps=${String(!peers)}\n`,
    ...Object.fromEntries(members.map((member) => [`${member.name}/package.json`, member])),
  };
}

test('ties a rule to the same slots as npm in random projects', async () => {
  const projects = Object.fromEntries(
    Array.from({ length: 300 }, (_, index) => [`random-${index + 1}`, project(index + 1)])
  );
  const theirs = await npm(projects);
  const different: unknown[] = [];
  let pairs = 0;
  let refused = 0;
  for (const [name, files] of Object.entries(projects)) {
    const mine = await mercury(files);
    const expected = placed(theirs[name], files['package.json']);
    pairs += expected.length;
    refused += theirs[name].error ? 1 : 0;
    if (
      JSON.stringify(mine.pairs) !== JSON.stringify(expected) ||
      mine.gaps.includes('override-refused') !== Boolean(theirs[name].error)
    )
      different.push({ name, mine, expected, error: theirs[name].error, files });
  }

  expect(different).toStrictEqual([]);
  // The projects exercise both answers.
  expect(pairs).toBeGreaterThan(100);
  expect(refused).toBeGreaterThan(10);
}, 30_000);
