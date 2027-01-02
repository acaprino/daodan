import { expect, test } from 'vitest';

import { npmSelections } from './lockfiles.js';
import { Inventory } from '../../../inventory.js';
import { FakeProvider } from '../../../provider/fake.js';

async function read(files: Record<string, unknown>): Promise<Inventory> {
  const provider = new FakeProvider({
    paths: { '/': Object.keys(files) },
    files: Object.fromEntries(
      Object.entries(files).map(([path, doc]) => [`/${path}`, JSON.stringify(doc)])
    ),
  });
  const inventory = new Inventory();
  for (const file of await provider.listDir('/')) await inventory.read(file, provider);
  inventory.finish();
  return inventory;
}

test('an npm lock holds the range of every request that npm does not compare as it is written', async () => {
  const inventory = await read({
    'package-lock.json': {
      lockfileVersion: 3,
      packages: {
        '': {
          dependencies: { plain: '^1', long: '1.0.0 || '.repeat(40) + '2', any: '' },
          devDependencies: { paint: 'npm:@shop/paint@^1' },
        },
        web: { dependencies: { tools: 'file:../tools', late: 'latest' } },
        'node_modules/web': { resolved: 'web', link: true },
        'node_modules/kit': {
          version: '1.0.0',
          dependencies: {
            gum: 'git+https://user:token@example.org/gum.git#semver:^2',
            leaf: 'github:shop/leaf',
            // npm reads this one as a repository, and as a folder when the name is not in front of it.
            oil: 'git@example.org:shop/oil.git#semver:^3',
          },
          peerDependencies: { ink: 'https://user:token@example.org/ink.tgz' },
          optionalDependencies: { clay: 'workspace:*', odd: 'npm:wax@npm:token@1' },
        },
        '../outside': { dependencies: { late: 'latest' } },
      },
    },
  });

  expect(inventory.npmLocks).toHaveLength(1);
  expect(inventory.npmLocks[0].requests).toStrictEqual([
    { location: '', group: 'dependencies', name: 'any', range: '*' },
    { location: '', group: 'devDependencies', name: 'paint', range: '^1' },
    { location: 'web', group: 'dependencies', name: 'tools', range: '*' },
    { location: 'web', group: 'dependencies', name: 'late', range: '*' },
    { location: 'node_modules/kit', group: 'dependencies', name: 'gum', range: '^2' },
    { location: 'node_modules/kit', group: 'dependencies', name: 'leaf' },
    { location: 'node_modules/kit', group: 'dependencies', name: 'oil', range: '^3' },
    { location: 'node_modules/kit', group: 'peerDependencies', name: 'ink', range: '*' },
    { location: 'node_modules/kit', group: 'optionalDependencies', name: 'clay' },
    { location: 'node_modules/kit', group: 'optionalDependencies', name: 'odd' },
  ]);
  expect(JSON.stringify(inventory)).not.toMatch(/token|example\.org/);
});

test('an npm lock gives the requests of a package that has more than one call can take', () => {
  const names = Array.from({ length: 130_000 }, (_, i) => `part-${i}`);
  const packages = {
    '': { dependencies: Object.fromEntries(names.map((name) => [name, 'latest'])) },
  };
  const lock = npmSelections('package-lock.json', JSON.stringify({ lockfileVersion: 3, packages }));

  expect(lock.requests).toHaveLength(names.length);
}, 60_000);

test('an npm key that gives no release of the registry keeps its place, and its file has a gap', async () => {
  const inventory = await read({
    'package.json': {
      overrides: {
        kit: {
          paint: 'git+https://user:token@example.org/paint.git',
          leaf: '$leaf',
          gum: {},
          'ink@1': { 'https://user:token@example.org/ink.tgz': '1' },
          oil: 5,
          wax: { '.': 'file:../wax' },
          tar: { '.': 'file:../tar', pitch: '1' },
        },
        paint: '1.0.0',
      },
    },
  });

  const rule = { path: 'package.json', group: 'overrides' };

  expect(inventory.nodeOverrides).toStrictEqual([
    { ...rule, selector: [{ name: 'kit' }, { name: 'paint' }] },
    { ...rule, selector: [{ name: 'kit' }, { name: 'leaf' }] },
    { ...rule, selector: [{ name: 'kit' }, { name: 'gum' }] },
    { ...rule, selector: [{ name: 'kit' }, { name: 'ink', range: '1' }] },
    { ...rule, selector: [{ name: 'kit' }, { name: 'oil' }] },
    { ...rule, selector: [{ name: 'kit' }, { name: 'wax' }] },
    {
      ...rule,
      selector: [{ name: 'kit' }, { name: 'tar' }, { name: 'pitch' }],
      name: 'pitch',
      version: '1',
    },
    { ...rule, selector: [{ name: 'paint' }], name: 'paint', version: '1.0.0' },
  ]);
  expect(inventory.readerGaps).toStrictEqual([
    { path: 'package.json', reason: 'invalid-or-unsupported' },
  ]);
  expect(JSON.stringify(inventory)).not.toMatch(/token|example\.org/);
});

test('an empty npm object is a gap by itself', async () => {
  const inventory = await read({ 'package.json': { overrides: { paint: {} } } });

  expect(inventory.nodeOverrides).toStrictEqual([
    { path: 'package.json', group: 'overrides', selector: [{ name: 'paint' }] },
  ]);
  expect(inventory.readerGaps).toStrictEqual([
    { path: 'package.json', reason: 'invalid-or-unsupported' },
  ]);
});

test('a $name takes the first section that its manager reads', async () => {
  // Every name is in two sections, and its version says which one was read.
  const manifest = {
    devDependencies: { 'dev-optional': 'dev', 'dev-prod': 'dev', 'dev-peer': 'dev' },
    optionalDependencies: {
      'dev-optional': 'optional',
      'optional-prod': 'optional',
      'optional-peer': 'optional',
    },
    dependencies: { 'dev-prod': 'prod', 'optional-prod': 'prod', 'prod-peer': 'prod' },
    peerDependencies: {
      'dev-peer': 'peer',
      'optional-peer': 'peer',
      'prod-peer': 'peer',
      'only-peer': 'peer',
    },
  };
  const names = new Set(Object.values(manifest).flatMap((section) => Object.keys(section)));
  const rules = Object.fromEntries([...names].map((name) => [name, `$${name}`]));
  const inventory = await read({
    'package.json': {
      ...manifest,
      overrides: rules,
      pnpm: { overrides: rules },
      resolutions: rules,
    },
  });
  const sections = (group: string): string =>
    inventory.nodeOverrides
      .filter((rule) => rule.group === group)
      .map((rule) => rule.version)
      .join(' ');

  expect(sections('overrides')).toBe('dev dev dev optional optional prod peer');
  // pnpm never looks among the peers, and only pnpm gives `resolutions` a $name.
  expect(sections('pnpm.overrides')).toBe('optional prod dev optional optional prod');
  expect(sections('resolutions')).toBe('optional prod dev optional optional prod');
});
