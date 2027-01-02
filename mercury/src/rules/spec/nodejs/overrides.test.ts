import { expect, test } from 'vitest';

import { Inventory } from '../../../inventory.js';
import { FakeProvider } from '../../../provider/fake.js';

import type { Selector } from './overrides.js';

type Files = Record<string, unknown>;

const written = ({ name, range }: Selector): string => (range ? `${name}@${range}` : name);

/** What is known of an invented shop: each rule with the releases its lockfile ties to it, and the gaps. */
async function shop(
  files: Files
): Promise<{ rules: Record<string, null | string[]>; gaps: string[]; inventory: Inventory }> {
  const text = Object.entries(files).map(([name, content]) => [
    '/' + name,
    typeof content === 'string' ? content : JSON.stringify(content),
  ]);
  const provider = new FakeProvider({
    paths: { '/': Object.keys(files) },
    files: Object.fromEntries(text) as Record<string, string>,
  });
  const inventory = new Inventory();
  for (const name of Object.keys(files))
    await inventory.read(
      { name: name.slice(name.lastIndexOf('/') + 1), type: 'file', fp: '/' + name },
      provider
    );
  await inventory.finish();
  const rules = inventory.nodeOverrides.map(({ selector, name, version, locations }) => [
    `${selector.map((step) => written(step)).join(' > ')} = ${name}@${version}`,
    locations ?? null,
  ]);
  return {
    rules: Object.fromEntries(rules) as Record<string, null | string[]>,
    gaps: inventory.readerGaps.map(({ path, reason }) => `${path} ${reason}`),
    inventory,
  };
}

/** A cart and a desk that both ask for paint ^1, and the two places where its releases can be. */
const pnpm = (overrides: Files, { cart = '2.0.0', desk = '2.0.0', own = '2.0.0' } = {}): string =>
  JSON.stringify({
    lockfileVersion: '9.0',
    overrides,
    importers: {
      '.': {
        dependencies: {
          cart: { specifier: '1.0.0', version: '1.0.0' },
          desk: { specifier: '1.0.0', version: '1.0.0' },
          ...(own && { paint: { specifier: own, version: own } }),
        },
      },
    },
    packages: {
      'cart@1.0.0': {},
      'desk@1.0.0': { peerDependencies: { oil: '*' } },
      'oil@1.0.0': {},
      'paint@1.0.0': {},
      'paint@2.0.0': {},
      'paint@3.0.0': {},
    },
    snapshots: {
      'cart@1.0.0': { dependencies: { paint: cart } },
      'desk@1.0.0': { dependencies: { paint: desk, oil: '1.0.0' } },
      'oil@1.0.0': {},
      'paint@1.0.0': {},
      'paint@2.0.0': {},
      'paint@3.0.0': {},
    },
  });
const asked = { dependencies: { cart: '1.0.0', desk: '1.0.0', paint: '^1' } };

test.each([
  ['a rule for every request', { paint: '2.0.0' }, {}, { 'paint = paint@2.0.0': ['paint@2.0.0'] }],
  [
    'a rule under one parent before the general one',
    { paint: '2.0.0', 'cart>paint': '3.0.0' },
    { cart: '3.0.0' },
    {
      'paint = paint@2.0.0': ['paint@2.0.0'],
      'cart > paint = paint@3.0.0': ['paint@3.0.0'],
    },
  ],
  [
    'another release of the parent',
    { 'cart@2>paint': '2.0.0' },
    { cart: '2.0.0', desk: '1.0.0', own: '' },
    { 'cart@2 > paint = paint@2.0.0': [] },
  ],
  [
    'a rule that meets no request',
    { wax: '1.0.0' },
    { cart: '1.0.0', desk: '1.0.0', own: '' },
    { 'wax = wax@1.0.0': [] },
  ],
  ['a peer request', { oil: '1.0.0' }, { own: '' }, { 'oil = oil@1.0.0': [] }],
  [
    'a release older than the rule',
    { paint: '2.0.0' },
    { cart: '1.0.0' },
    { 'paint = paint@2.0.0': ['paint@2.0.0'] },
  ],
  [
    'a request of the project that the rule did not move',
    { paint: '^2' },
    { cart: '1.0.0', desk: '1.0.0', own: '2.0.0' },
    { 'paint = paint@^2': [] },
  ],
] as [string, Files, Parameters<typeof pnpm>[1], Files][])('pnpm: %s', async (...row) => {
  const [, overrides, releases, rules] = row;
  const found = await shop({
    'package.json': { ...asked, pnpm: { overrides } },
    'pnpm-lock.yaml': pnpm(overrides, releases),
  });

  expect(found.rules).toStrictEqual(rules);
  expect(found.gaps).toStrictEqual([]);
});

test('pnpm: a range in the key needs the original request, which only a manifest keeps', async () => {
  const overrides = { 'paint@^1': '2.0.0' };
  const found = await shop({
    'package.json': { ...asked, pnpm: { overrides } },
    'pnpm-lock.yaml': pnpm(overrides, { desk: '3.0.0' }),
  });

  // paint ^1 is asked here. What cart and desk asked for is not in the lockfile.
  expect(found.rules).toStrictEqual({ 'paint@^1 = paint@2.0.0': ['paint@2.0.0'] });
  expect(found.gaps).toStrictEqual(['pnpm-lock.yaml override-unproven']);
});

test('pnpm: of two ranges that meet one request nothing proves which one pnpm took', async () => {
  const overrides = { 'paint@^1': '2.0.0', 'paint@1.x': '>=2' };
  const found = await shop({
    'package.json': { ...asked, pnpm: { overrides } },
    'pnpm-lock.yaml': pnpm(overrides),
  });

  expect(Object.values(found.rules)).toStrictEqual([[], []]);
  expect(found.gaps).toStrictEqual(['pnpm-lock.yaml override-unproven']);
});

test('pnpm: an empty range asks for one release in the whole tree and takes no request from another rule', async () => {
  const overrides = { 'paint@': '2.0.0', paint: '2.0.0' };
  const found = await shop({
    'package.json': { ...asked, pnpm: { overrides } },
    'pnpm-lock.yaml': pnpm(overrides),
  });

  expect(found.rules).toStrictEqual({ 'paint = paint@2.0.0': ['paint@2.0.0'] });
  expect(found.gaps).toStrictEqual(['package.json override-unresolved']);
});

test('pnpm: the lockfile says which rules are in force, whatever file declares them', async () => {
  const found = await shop({
    'package.json': {
      ...asked,
      devDependencies: { wax: '^4' },
      pnpm: { overrides: { oil: '9.0.0' } },
      resolutions: { tar: '9.0.0' },
      overrides: { ink: '9.0.0' },
    },
    'pnpm-workspace.yaml': `
catalog: { paint: 2.0.0 }
overrides:
  rules: { paint: 'catalog:', wax: $wax }
  unused: warn
`,
    'pnpm-lock.yaml': pnpm({ paint: '2.0.0', wax: '^4', 'desk>paint': '2.0.0' }),
  });

  expect(found.rules).toStrictEqual({
    'paint = paint@2.0.0': ['paint@2.0.0'],
    'wax = wax@^4': [],
    'desk > paint = paint@2.0.0': ['paint@2.0.0'],
    'oil = oil@9.0.0': null,
    'tar = tar@9.0.0': null,
    'ink = ink@9.0.0': null,
  });
  expect(found.gaps).toStrictEqual([
    'package.json override-unlisted',
    'package.json override-unread',
  ]);
  expect(
    found.inventory.nodeOverrides.map(({ path, reference }) => [path, reference])
  ).toStrictEqual([
    ['pnpm-workspace.yaml', undefined],
    ['pnpm-workspace.yaml', 'wax'],
    ['pnpm-lock.yaml', undefined], // A pnpmfile can add a rule that no file declares.
    ['package.json', undefined],
    ['package.json', undefined],
    ['package.json', undefined],
  ]);
});

test('pnpm: a removed dependency and a folder are no release of a registry', async () => {
  const overrides = { paint: '-', oil: 'link:../oil' };
  const found = await shop({
    'package.json': { ...asked, pnpm: { overrides } },
    'pnpm-lock.yaml': pnpm(overrides, { own: '' }),
  });

  expect(found.rules).toStrictEqual({});
  expect(found.gaps).toStrictEqual(['package.json override-unresolved']);
});

test.each([
  ['pnpm-lock.yaml', { lockfileVersion: '13.0', projects: {}, packages: {} }, 'newer-format'],
  ['pnpm-lock.yaml', { lockfileVersion: '6.0', packages: {} }, 'invalid-or-unsupported'],
  ['bun.lock', { lockfileVersion: 9, packages: {} }, 'newer-format'],
  ['bun.lockb', 'binary', 'binary-lock'],
])('%s: a format that is not read ties no rule and says so (%#)', async (...row) => {
  const [name, lock, reason] = row;
  const field = name === 'pnpm-lock.yaml' ? 'resolutions' : 'overrides';
  const found = await shop({ 'package.json': { [field]: { paint: '2' } }, [name]: lock });

  expect(found.rules).toStrictEqual({ 'paint = paint@2': null });
  expect(found.gaps).toStrictEqual([`${name} ${reason}`, `${name} override-unproven`]);
});

const berry = (paint: string, release = '2.0.0'): string => `__metadata:
  version: 8

"cart@npm:1.0.0":
  version: 1.0.0
  resolution: "cart@npm:1.0.0"
  dependencies:
    paint: "npm:^1"
  languageName: node
  linkType: hard

"${paint}":
  version: ${release}
  resolution: "paint@npm:${release}"
  languageName: node
  linkType: hard

"shop@workspace:.":
  version: 0.0.0-use.local
  resolution: "shop@workspace:."
  dependencies:
    cart: "npm:1.0.0"
  languageName: unknown
  linkType: soft
`;

test.each([
  ['the name', { paint: '2.0.0' }, 'paint@npm:2.0.0', ['paint@2.0.0']],
  ['the text of the request', { 'paint@^1': '2.0.0' }, 'paint@npm:2.0.0', ['paint@2.0.0']],
  ['the parent', { 'cart/paint': 'npm:2.0.0' }, 'paint@npm:2.0.0', ['paint@2.0.0']],
  ['another text that overlaps the request', { 'paint@1.x': '2.0.0' }, 'paint@npm:^1', []],
  ['another release of the parent', { 'cart@npm:2.0.0/paint': '2.0.0' }, 'paint@npm:^1', []],
  // Another request can bring the release of the rule.
  ['another parent', { 'desk/paint': '^1' }, 'paint@npm:^1, paint@npm:2.0.0', []],
] as [string, Files, string, string[]][])('yarn Berry matches %s', async (...row) => {
  const [, resolutions, paint, locations] = row;
  const manifest = { name: 'shop', dependencies: { cart: '1.0.0' }, resolutions };
  const found = await shop({
    'package.json': manifest,
    'yarn.lock': berry(paint, locations.length > 0 ? '2.0.0' : '1.4.0'),
  });

  expect(Object.values(found.rules)).toStrictEqual([locations]);
  expect(found.gaps).toStrictEqual([]);
  expect(found.inventory.nodeLocks[0].edges).toHaveLength(1);
});

test.each([
  [{ 'cart/paint': '2.0.0', paint: '2.0.0' }, [['paint@2.0.0'], []]],
  [{ paint: '2.0.0', 'cart/paint': '2.0.0' }, [['paint@2.0.0'], []]],
])('yarn Berry takes the first of two rules that match (%#)', async (resolutions, places) => {
  const found = await shop({
    'package.json': { name: 'shop', dependencies: { cart: '1.0.0' }, resolutions },
    'yarn.lock': berry('paint@npm:2.0.0'),
  });

  expect(Object.values(found.rules)).toStrictEqual(places);
});

test('yarn Berry: a lockfile older than the rule keeps its own release and says so', async () => {
  const found = await shop({
    'package.json': {
      name: 'shop',
      dependencies: { cart: '1.0.0' },
      resolutions: { paint: '2.0.0' },
    },
    'yarn.lock': berry('paint@npm:^1', '1.4.0'),
  });

  expect(found.rules).toStrictEqual({ 'paint = paint@2.0.0': [] });
  expect(found.gaps).toStrictEqual(['yarn.lock override-stale']);
  expect(found.inventory.nodeLocks[0].edges[0].to).toBe('paint@1.4.0');
});

test('yarn Berry: a patch and a catalog lead to the release they stand for', async () => {
  const text = berry('paint@npm:^1', '1.4.0').replace(
    '"shop@workspace:."',
    `"paint@patch:paint@npm%3A^1#./paint.patch::locator=shop%40workspace%3A.":
  version: 1.4.0
  resolution: "paint@patch:paint@npm%3A1.4.0#./paint.patch::version=1.4.0&hash=1&locator=shop%40workspace%3A."
  linkType: hard

"shop@workspace:."`
  );
  const found = await shop({
    'package.json': {
      name: 'shop',
      dependencies: { cart: 'catalog:' },
      resolutions: { paint: 'patch:paint@npm%3A^1#./paint.patch' },
    },
    '.yarnrc.yml': 'npmAuthToken: secret\ncatalog:\n  cart: 1.0.0\n',
    'yarn.lock': text,
  });
  const [lock] = found.inventory.nodeLocks;

  expect(lock.skipped).toBe(0);
  expect([...lock.roots, ...lock.edges].map(({ name, to }) => [name, to])).toStrictEqual([
    ['cart', 'cart@1.0.0'],
    ['paint', 'paint@1.4.0'],
  ]);
  expect(found.gaps).toStrictEqual(['package.json override-unresolved']);
  expect(JSON.stringify(found.inventory)).not.toContain('secret');
});

test('yarn Berry: a repeated setting is read as Yarn does, and an unreadable file costs no release', async () => {
  const files = {
    'package.json': { name: 'shop', dependencies: { cart: 'catalog:' } },
    'yarn.lock': berry('paint@npm:^1', '1.4.0'),
  };
  const twice = await shop({ ...files, '.yarnrc.yml': 'catalog: {}\ncatalog:\n  cart: 1.0.0\n' });
  const broken = await shop({ ...files, '.yarnrc.yml': 'catalog: {' });

  expect(twice.gaps).toStrictEqual([]);
  expect(twice.inventory.nodeLocks[0].roots).toHaveLength(1);
  expect(broken.gaps).toStrictEqual([
    '.yarnrc.yml invalid-or-unsupported',
    'yarn.lock partial-lock',
  ]);
  expect(broken.inventory.nodeLocks[0].nodes).toHaveLength(2);
});

test('yarn Berry: requests that packageExtensions adds are not in the lockfile', async () => {
  const found = await shop({
    'package.json': { name: 'shop', dependencies: { cart: '1.0.0' } },
    '.yarnrc.yml': 'packageExtensions:\n  cart@*:\n    dependencies:\n      oil: 1.0.0\n',
    'yarn.lock': berry('paint@npm:^1', '1.4.0'),
  });

  expect(found.gaps).toStrictEqual(['yarn.lock partial-lock']);
});

const entry = (keys: string, [version, rest = '']: [string, string?]): string =>
  `${keys}:\n  version "${version}"\n  resolved "https://registry.yarnpkg.com/x/-/x-${version}.tgz"\n${rest}\n`;
const needs = (...names: string[]): string =>
  '  dependencies:\n' + names.map((name) => `    ${name}\n`).join('');

test.each([
  [
    'a rule for every path, which the entry of its requests names',
    { paint: '2.0.0' },
    entry('paint@2.0.0, paint@^1', ['2.0.0']),
    { 'paint = paint@2.0.0': ['paint@2.0.0'] },
    [],
  ],
  [
    'a glob for every path',
    { '**/paint': '2.0.0' },
    entry('paint@2.0.0, paint@^1', ['2.0.0']),
    { 'paint = paint@2.0.0': ['paint@2.0.0'] },
    [],
  ],
  [
    'two rules that explain one entry',
    { 'cart/paint': '2.0.0', 'desk/paint': '2.0.0' },
    entry('paint@2.0.0, paint@^1', ['2.0.0']),
    { 'cart > paint = paint@2.0.0': [], 'desk > paint = paint@2.0.0': [] },
    ['yarn.lock override-unproven'],
  ],
  [
    'a fork under the name of the original',
    { paint: 'npm:@shop/paint@2.0.0' },
    entry('paint@^1, "paint@npm:@shop/paint@2.0.0"', ['2.0.0']),
    { 'paint = @shop/paint@2.0.0': ['@shop/paint@2.0.0'] },
    [],
  ],
  [
    'a rule that no request meets, whose entry is never installed',
    { wax: '1.0.0' },
    entry('paint@^1', ['1.4.0']) +
      entry('wax@1.0.0', ['1.0.0', needs('resin "1"')]) +
      entry('resin@1', ['1.0.0']),
    { 'wax = wax@1.0.0': [] },
    [],
  ],
  [
    'a release that the request accepts as well',
    { 'desk/paint': '1.4.0' },
    entry('paint@1.4.0, paint@^1', ['1.4.0']),
    { 'desk > paint = paint@1.4.0': [] },
    ['yarn.lock override-unproven'],
  ],
  [
    'a lockfile without the release of the rule',
    { paint: '2.0.0' },
    entry('paint@^1', ['1.4.0']),
    { 'paint = paint@2.0.0': [] },
    ['yarn.lock override-stale'],
  ],
] as [string, Files, string, Files, string[]][])('yarn Classic: %s', async (...row) => {
  const [, resolutions, entries, rules, gaps] = row;
  const found = await shop({
    'package.json': { dependencies: { cart: '1.0.0' }, resolutions },
    'yarn.lock': `# yarn lockfile v1\n\n${entry('cart@1.0.0', ['1.0.0', needs('paint "^1"')])}${entries}`,
  });
  const [lock] = found.inventory.nodeLocks;

  expect(found.rules).toStrictEqual(rules);
  expect(found.gaps).toStrictEqual(gaps);
  expect(lock.nodes).toHaveLength(2); // the cart and its paint
  expect(lock.edges.map(({ to }) => to)).toStrictEqual([lock.nodes[1].key]);
});

test('yarn Classic reads a rule for the requests of the project only in a workspace', async () => {
  const manifest = { dependencies: { paint: '>=1' }, resolutions: { paint: '2.0.0' } };
  const lock = `# yarn lockfile v1\n\n${entry('paint@2.0.0, paint@>=1', ['2.0.0'])}`;
  const alone = await shop({ 'package.json': manifest, 'yarn.lock': lock });
  const members = await shop({
    'package.json': { ...manifest, private: true, workspaces: ['ui'] },
    'yarn.lock': lock,
  });

  expect(alone.rules).toStrictEqual({ 'paint = paint@2.0.0': [] });
  expect(alone.gaps).toStrictEqual(['yarn.lock override-unproven']);
  expect(members.rules).toStrictEqual({ 'paint = paint@2.0.0': ['paint@2.0.0'] });
});

const bun = (overrides: Files, slots: Record<string, string>): Files => ({
  lockfileVersion: 1,
  workspaces: { '': { name: 'shop', dependencies: { cart: '1.0.0', desk: '1.0.0' } } },
  overrides,
  catalog: { paint: '2.0.0' },
  packages: {
    cart: ['cart@1.0.0', '', { dependencies: { paint: '^1' } }, ''],
    desk: ['desk@1.0.0', '', { peerDependencies: { paint: '>=1' } }, ''],
    ...Object.fromEntries(Object.entries(slots).map(([slot, id]) => [slot, [id, '', {}, '']])),
  },
});

test.each([
  [
    'a rule for the whole tree, peers included',
    { paint: 'npm:2.0.0' },
    { paint: 'npm:2.0.0' },
    { paint: 'paint@2.0.0' },
    { 'paint = paint@2.0.0': ['paint'] },
  ],
  [
    'the rule of a parent before the general one',
    { paint: '2.0.0', cart: { paint: '3.0.0' } },
    { paint: '2.0.0', cart: { paint: '3.0.0' } },
    { paint: 'paint@2.0.0', 'cart/paint': 'paint@3.0.0' },
    { 'paint = paint@2.0.0': ['paint'], 'cart > paint = paint@3.0.0': ['cart/paint'] },
  ],
  [
    'a catalog and a fork',
    { paint: 'catalog:', 'desk>paint': 'npm:@shop/paint@^2' },
    { paint: 'catalog:', desk: { paint: 'npm:@shop/paint@^2' } },
    { paint: 'paint@2.0.0', 'desk/paint': '@shop/paint@2.1.0' },
    { 'paint = paint@2.0.0': ['paint'], 'desk > paint = @shop/paint@^2': ['desk/paint'] },
  ],
  [
    'the package itself among the rules of its key',
    { paint: { '.': '2.0.0' } },
    { paint: { '.': '2.0.0' } },
    { paint: 'paint@2.0.0' },
    { 'paint = paint@2.0.0': ['paint'] },
  ],
  [
    'another release of the parent',
    { 'cart@2': { paint: '2.0.0' } },
    { 'cart@2': { paint: '2.0.0' } },
    { paint: 'paint@2.0.0' },
    { 'cart@2 > paint = paint@2.0.0': [] },
  ],
  [
    'a range that no request meets',
    { desk: { 'paint@^0.3': '2.0.0' }, cart: { 'paint@^3': '2.0.0' } },
    { desk: { 'paint@^0.3': '2.0.0' }, cart: { 'paint@^3': '2.0.0' } },
    { paint: 'paint@2.0.0' },
    { 'desk > paint@^0.3 = paint@2.0.0': [], 'cart > paint@^3 = paint@2.0.0': [] },
  ],
  [
    'a release older than the rule',
    { paint: '2.0.0' },
    { paint: '2.0.0' },
    { paint: 'paint@1.4.0' },
    { 'paint = paint@2.0.0': [] },
  ],
] as [string, Files, Files, Record<string, string>, Files][])('bun: %s', async (...row) => {
  const [, overrides, listed, slots, rules] = row;
  for (const lockfileVersion of [0, 3]) {
    const lock = { ...bun(listed, slots), lockfileVersion };
    const found = await shop({ 'package.json': { overrides }, 'bun.lock': lock });

    expect(found.rules).toStrictEqual(rules);
    expect(found.gaps).toStrictEqual([]);
  }
});

test('bun: a rule leaves an alias as it is, and an optional peer can be absent', async () => {
  const lock = bun({ paint: '2.0.0' }, { paint: 'paint@2.0.0' });
  lock.packages = {
    ...(lock.packages as Files),
    cart: ['cart@1.0.0', '', { dependencies: { paint: 'npm:paint@>=1' } }, ''],
    desk: ['desk@1.0.0', '', { peerDependencies: { wax: '1' }, optionalPeers: ['wax'] }, ''],
  };
  const found = await shop({
    'package.json': { overrides: { paint: '2.0.0' } },
    'bun.lock': lock,
  });

  expect(found.rules).toStrictEqual({ 'paint = paint@2.0.0': [] });
  expect(found.gaps).toStrictEqual([]);
});

test('bun up to 1.3 lists a range in a key and applies nothing', async () => {
  const found = await shop({
    'package.json': { resolutions: { 'paint@^1': '2.0.0' }, overrides: undefined },
    'bun.lock': bun({ 'paint@^1': '2.0.0' }, { paint: 'paint@1.4.0' }),
  });

  expect(found.rules).toStrictEqual({ 'paint@^1 = paint@2.0.0': null });
  expect(found.gaps).toStrictEqual(['package.json override-unlisted']);
});

const npm = (version: string): Files => ({
  lockfileVersion: 3,
  packages: {
    '': { dependencies: { cart: '1.0.0' } },
    'node_modules/cart': { version: '1.0.0', dependencies: { paint: '^1' } },
    'node_modules/paint': { version },
  },
});

test('npm: rules that the lockfile cannot be related to stay declarations', async () => {
  const manifest = { dependencies: { cart: '1.0.0' }, overrides: { paint: '2.0.0' } };
  const good = await shop({ 'package.json': manifest, 'package-lock.json': npm('2.0.0') });
  const old = await shop({
    'package.json': manifest,
    'package-lock.json': { lockfileVersion: 1, dependencies: {} },
  });
  const refused = await shop({
    'package.json': { ...manifest, overrides: { paint: '2.0.0', '': '1' } },
    'package-lock.json': npm('2.0.0'),
  });

  expect(good.rules).toStrictEqual({ 'paint = paint@2.0.0': ['node_modules/paint'] });
  expect(good.gaps).toStrictEqual([]);
  expect(old.rules).toStrictEqual({ 'paint = paint@2.0.0': null });
  expect(old.gaps).toStrictEqual([
    'package-lock.json invalid-or-unsupported',
    'package-lock.json override-lock',
  ]);
  expect(refused.rules).toStrictEqual({});
  expect(refused.gaps).toStrictEqual(['package.json override-refused']);
});

test('npm: a shrinkwrap answers alone, and a Git address is no release of a registry', async () => {
  const manifest = { dependencies: { cart: '1.0.0' }, overrides: { paint: '2.0.0' } };
  const shrinkwrap = await shop({ 'package.json': manifest, 'npm-shrinkwrap.json': npm('2.0.0') });
  const git = await shop({
    'package.json': { ...manifest, overrides: { paint: 'github:shop/paint' } },
    'package-lock.json': npm('2.0.0'),
  });

  expect(shrinkwrap.rules).toStrictEqual({ 'paint = paint@2.0.0': ['node_modules/paint'] });
  expect(shrinkwrap.gaps).toStrictEqual([]);
  expect(git.rules).toStrictEqual({});
  expect(git.gaps).toContain('package.json override-unresolved');
});

test('npm looks for a reference in devDependencies first', async () => {
  const found = await shop({
    'package.json': {
      dependencies: { cart: '1.0.0' },
      optionalDependencies: { wax: '^3' },
      devDependencies: { wax: '^2' },
      overrides: { paint: '$wax' },
    },
    'package-lock.json': npm('2.0.0'),
  });

  expect(found.rules).toStrictEqual({ 'paint = paint@^2': ['node_modules/paint'] });
});

test('npm: a slot that cannot leave the file is no place of a rule', async () => {
  const lock = npm('=2.0.0'); // npm reads it as 2.0.0
  lock.packages = {
    ...(lock.packages as Files),
    'C:\\ui/node_modules/paint': { version: '2.0.0' },
  };
  const found = await shop({
    'package.json': { dependencies: { cart: '1.0.0' }, overrides: { paint: '2.0.0' } },
    'package-lock.json': lock,
  });

  expect(found.rules).toStrictEqual({ 'paint = paint@2.0.0': [] });
  expect(found.inventory.npmLocks[0]).toMatchObject({ nodes: [{ name: 'cart' }], skipped: 2 });
});

test.each([
  ['npm', 'npm@11.6.0', { overrides: { paint: '2.0.0' } }, { 'package-lock.json': npm('2.0.0') }],
  [
    'pnpm',
    'pnpm@9.0.0',
    { resolutions: { paint: '2.0.0' } },
    { 'pnpm-lock.yaml': pnpm({ paint: '2.0.0' }) },
  ],
  [
    'yarn',
    'yarn@4.5.0',
    { resolutions: { paint: '2.0.0' } },
    { 'yarn.lock': berry('paint@npm:2.0.0') },
  ],
])('%s: a lockfile of another manager does not say that a field is unread', async (...row) => {
  const [, packageManager, field, lock] = row;
  const other =
    row[0] === 'npm' ? { 'pnpm-lock.yaml': pnpm({}) } : { 'package-lock.json': npm('2.0.0') };
  const manifest = { name: 'shop', packageManager, dependencies: { cart: '1.0.0' }, ...field };
  const lost = await shop({ 'package.json': manifest, ...other });
  const held = await shop({
    'package.json': { ...manifest, overrides: { paint: '2.0.0' }, resolutions: { paint: '2.0.0' } },
    ...lock,
  });

  expect(lost.rules).toStrictEqual({ 'paint = paint@2.0.0': null });
  expect(lost.gaps).toStrictEqual(['package.json override-alone']);
  expect(held.gaps).toStrictEqual(['package.json override-unread']);
});

const rule = async (files: Files): Promise<unknown> => {
  const { inventory } = await shop(files);
  return inventory.nodeOverrides.map(({ locations, requests }) => ({ locations, requests }));
};
const moved = (to: string, from = '.'): unknown => [{ locations: [to], requests: [{ from, to }] }];

test('a rule names the requests of the project that it changed, and no other', async () => {
  const project = { name: 'shop', dependencies: { cart: '1.0.0', paint: '^3' } };
  const scoped = { overrides: { cart: { paint: '2.0.0' } } };
  const lock = npm('2.0.0');

  // The project asks for a release that the lock has not. The rule of `cart` does not answer it.
  await expect(
    rule({ 'package.json': { ...project, ...scoped }, 'package-lock.json': lock })
  ).resolves.toStrictEqual([{ locations: ['node_modules/paint'], requests: undefined }]);
  await expect(
    rule({
      'package.json': { ...project, pnpm: { overrides: { 'cart>paint': '2.0.0' } } },
      'pnpm-lock.yaml': pnpm({ 'cart>paint': '2.0.0' }, { desk: '1.0.0', own: '2.0.0' }),
    })
  ).resolves.toStrictEqual([{ locations: ['paint@2.0.0'], requests: undefined }]);

  const asks = { ...project, dependencies: { cart: '1.0.0', paint: '^1' } };
  const general = { paint: '2.0.0' };

  await expect(
    rule({
      'package.json': { ...project, workspaces: ['ui'], overrides: general, dependencies: {} },
      'ui/package.json': { name: 'ui', dependencies: { paint: '^1' } },
      'package-lock.json': {
        lockfileVersion: 3,
        packages: {
          '': { workspaces: ['ui'] },
          ui: { dependencies: { paint: '^1' } },
          'node_modules/ui': { resolved: 'ui', link: true },
          'node_modules/paint': { version: '2.0.0' },
        },
      },
    })
  ).resolves.toStrictEqual(moved('node_modules/paint', 'ui'));
  await expect(
    rule({
      'package.json': { ...asks, pnpm: { overrides: general } },
      'pnpm-lock.yaml': pnpm(general),
    })
  ).resolves.toStrictEqual(moved('paint@2.0.0'));
  await expect(
    rule({
      'package.json': { ...asks, resolutions: general },
      'yarn.lock': berry('paint@npm:2.0.0'),
    })
  ).resolves.toStrictEqual(moved('paint@2.0.0'));
  await expect(
    rule({
      'package.json': { ...asks, workspaces: ['ui'], resolutions: general },
      'yarn.lock': `# yarn lockfile v1\n\n${entry('paint@2.0.0, paint@^1', ['2.0.0'])}`,
    })
  ).resolves.toStrictEqual(moved('paint@2.0.0'));

  const slots = bun(general, { paint: 'paint@2.0.0' });
  slots.workspaces = { '': { name: 'shop', dependencies: { paint: '^1' } } };

  await expect(
    rule({ 'package.json': { ...asks, overrides: general }, 'bun.lock': slots })
  ).resolves.toStrictEqual(moved('paint'));
});

test('two managers with a lockfile in one folder answer for their own fields', async () => {
  const { inventory, gaps } = await shop({
    'package.json': {
      name: 'shop',
      dependencies: { cart: '1.0.0' },
      overrides: { paint: '2.0.0' },
      resolutions: { paint: '1.4.0' },
    },
    'package-lock.json': npm('2.0.0'),
    'yarn.lock': berry('paint@npm:1.4.0', '1.4.0'),
  });

  expect(
    inventory.nodeOverrides.map(({ group, lock, locations }) => [group, lock, locations])
  ).toStrictEqual([
    ['overrides', 'package-lock.json', ['node_modules/paint']],
    ['resolutions', 'yarn.lock', ['paint@1.4.0']],
  ]);
  expect(gaps).toStrictEqual([]);
});

test('a byte order mark changes nothing', async () => {
  const found = await shop({
    'package.json': '\uFEFF{"dependencies":{"cart":"1.0.0"},"overrides":{"paint":"2.0.0"}}',
    'package-lock.json': '\uFEFF' + JSON.stringify(npm('2.0.0')),
  });

  expect(found.rules).toStrictEqual({ 'paint = paint@2.0.0': ['node_modules/paint'] });
  expect(found.gaps).toStrictEqual([]);
});

test('too many rules are not exported, and cost the other projects nothing', async () => {
  const overrides = Object.fromEntries(
    Array.from({ length: 9000 }, (_, index) => [`paint-${index}>${'x'.repeat(60)}`, '1.0.0'])
  );
  const found = await shop({
    'big/package.json': { pnpm: { overrides } },
    'bad/package.json': { overrides: { '': '1' } },
    'small/package.json': { dependencies: { cart: '1.0.0' }, overrides: { paint: '2.0.0' } },
    'small/package-lock.json': npm('2.0.0'),
  });

  expect(found.rules).toStrictEqual({ 'paint = paint@2.0.0': ['node_modules/paint'] });
  expect(found.gaps).toStrictEqual([
    'big/package.json override-too-large',
    'bad/package.json override-refused',
    'bad/package.json override-alone',
  ]);
});
