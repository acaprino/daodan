import { expect, test } from 'vitest';

import { npmRulings, timedOut } from './npmTree.js';

import type { Rulings } from './overrides.js';

type Table = Record<string, unknown>;

/** The rules of an invented shop that govern a slot of its lock, as `parent@1 > leaf` with those slots. */
const placed = ({ rules }: Rulings): Table =>
  Object.fromEntries(
    rules
      .filter(({ locations }) => locations.size > 0)
      .map(({ selector, locations }) => [
        selector.map(({ name, range }) => name + (range === '*' ? '' : `@${range}`)).join(' > '),
        [...locations].sort(),
      ])
  );

const read = (
  manifest: Table,
  {
    lock,
    budget = { left: 20_000 },
    ...rest
  }: { lock: Table } & Partial<Omit<Parameters<typeof npmRulings>[1], 'text'>>
): Promise<Rulings> =>
  npmRulings(manifest, {
    folder: 'shop/',
    files: new Map(),
    text: JSON.stringify(lock),
    budget,
    ...rest,
  });
const governed = async (manifest: Table, lock: Table): Promise<Table> =>
  placed(await read(manifest, { lock }));

const locked = (manifest: Table, packages: Table): Table => ({
  lockfileVersion: 3,
  packages: { '': manifest, ...packages },
});
const release = (version: string, dependencies: Table = {}): Table => ({ version, dependencies });
/** Two direct dependencies, each with its own request for `paint`. */
const cartAndMail = (cart: string, mail: string): Table => ({
  'node_modules/cart': release('1.0.0', { paint: cart }),
  'node_modules/mail': release('1.0.0', { paint: mail }),
});
const shop = { dependencies: { cart: '1', mail: '1' } };

test.each<{ name: string; manifest: Table; packages: Table; expected: Table }>([
  {
    name: 'a rule under its parent governs the copy of that branch only',
    manifest: { ...shop, overrides: { cart: { paint: '2' } } },
    packages: {
      ...cartAndMail('1', '1'),
      'node_modules/paint': release('1.0.0'),
      'node_modules/cart/node_modules/paint': release('2.0.0'),
    },
    expected: { 'cart > paint': ['node_modules/cart/node_modules/paint'] },
  },
  {
    name: 'two rules keep two releases of one package, each in its own branch',
    manifest: { ...shop, overrides: { cart: { paint: '3.1' }, 'paint@10': '10.2' } },
    packages: {
      ...cartAndMail('^1', '^10'),
      'node_modules/paint': release('3.1.5'),
      'node_modules/mail/node_modules/paint': release('10.2.6'),
    },
    expected: {
      'cart > paint': ['node_modules/paint'],
      'paint@10': ['node_modules/mail/node_modules/paint'],
    },
  },
  {
    name: 'a key with a range and no "." asks for that range',
    manifest: { ...shop, overrides: { 'paint@1': { oil: '3' } } },
    packages: {
      ...cartAndMail('*', '2'),
      'node_modules/paint': release('1.5.0', { oil: '1' }),
      'node_modules/mail/node_modules/paint': release('2.0.0', { oil: '1' }),
      'node_modules/oil': release('3.0.0'),
      'node_modules/mail/node_modules/oil': release('1.0.0'),
    },
    expected: { 'paint@1': ['node_modules/paint'], 'paint@1 > oil': ['node_modules/oil'] },
  },
  {
    name: 'the "." of a parent and the rule inside it are two rules',
    manifest: { dependencies: { mail: '1' }, overrides: { 'cart@1': { '.': '2', paint: '3' } } },
    packages: {
      'node_modules/mail': release('1.0.0', { cart: '^1' }),
      'node_modules/cart': release('2.0.0', { paint: '1' }),
      'node_modules/paint': release('3.0.0'),
    },
    expected: { 'cart@1': ['node_modules/cart'], 'cart@1 > paint': ['node_modules/paint'] },
  },
  {
    // npm 11 and 12 keep cart 2.0.0 in a lock older than the rule, and install paint 3 under it.
    name: 'a key meets the request, whatever release the lock selected for it',
    manifest: { dependencies: { mail: '1' }, overrides: { 'cart@1': { paint: '3' } } },
    packages: {
      'node_modules/mail': release('1.0.0', { cart: '*' }),
      'node_modules/cart': release('2.0.0', { paint: '1' }),
      'node_modules/paint': release('3.0.0'),
    },
    expected: { 'cart@1 > paint': ['node_modules/paint'] },
  },
  {
    name: 'the rule closest to the request wins, and "*" leaves a branch as it is',
    manifest: { ...shop, overrides: { paint: '2', cart: { paint: '3' }, mail: { paint: '*' } } },
    packages: {
      'node_modules/cart': release('1.0.0', { paint: '1', news: '1' }),
      'node_modules/mail': release('1.0.0', { paint: '1' }),
      'node_modules/news': release('1.0.0', { paint: '1' }),
      'node_modules/paint': release('3.0.0'),
      'node_modules/mail/node_modules/paint': release('1.0.0'),
    },
    expected: { 'cart > paint': ['node_modules/paint'] },
  },
  {
    name: 'a tag meets every range of a key, a Git address the range it asks for',
    manifest: {
      dependencies: { cart: '1', mail: '1', news: '1' },
      overrides: { 'paint@^5': '5.1.0' },
    },
    packages: {
      ...cartAndMail('latest', 'github:shop/paint#semver:^5'),
      'node_modules/mail/node_modules/paint': release('5.1.0'),
      'node_modules/news': release('1.0.0', { paint: 'github:shop/paint' }),
      'node_modules/news/node_modules/paint': release('5.1.0'),
      'node_modules/paint': release('5.1.0'),
    },
    expected: {
      'paint@^5': ['node_modules/mail/node_modules/paint', 'node_modules/paint'],
    },
  },
  {
    name: 'disjoint ranges and prereleases follow semver',
    manifest: { ...shop, overrides: { 'paint@<2 || 4.x': '4.0.0-beta.2', 'paint@3': '9' } },
    packages: {
      ...cartAndMail('^4.0.0-alpha.1', '^2'),
      'node_modules/paint': release('4.0.0-beta.2'),
      'node_modules/mail/node_modules/paint': release('2.0.0'),
    },
    expected: { 'paint@<2 || 4.x': ['node_modules/paint'] },
  },
  {
    name: 'an alias needs a slot that holds the package it names',
    manifest: {
      ...shop,
      overrides: { cart: { paint: 'npm:@shop/fork@2' }, mail: { paint: 'npm:@shop/fork@2' } },
    },
    packages: {
      ...cartAndMail('1', '1'),
      'node_modules/paint': { name: '@shop/fork', ...release('2.1.0') },
      'node_modules/mail/node_modules/paint': release('2.1.0'),
    },
    expected: { 'cart > paint': ['node_modules/paint'] },
  },
  {
    name: 'a key names the alias of a request, never the package behind it',
    manifest: { dependencies: { cart: '1' }, overrides: { paint: '9', color: 'npm:paint@2' } },
    packages: {
      'node_modules/cart': release('1.0.0', { color: 'npm:paint@1' }),
      'node_modules/color': { name: 'paint', ...release('2.0.0') },
    },
    expected: { color: ['node_modules/color'] },
  },
  {
    name: 'a reference takes the request of the root',
    manifest: { dependencies: { cart: '1', paint: '^3' }, overrides: { paint: '$paint' } },
    packages: {
      'node_modules/cart': release('1.0.0', { paint: '1' }),
      'node_modules/paint': release('3.2.0'),
    },
    expected: { paint: ['node_modules/paint'] },
  },
  {
    name: 'peer, optional and development requests count, an absent optional one does not',
    manifest: {
      dependencies: { cart: '1' },
      devDependencies: { mail: '1' },
      overrides: { paint: '2', oil: '2', brush: '2', wax: '2' },
    },
    packages: {
      'node_modules/cart': {
        version: '1.0.0',
        peerDependencies: { paint: '1', wax: '1' },
        peerDependenciesMeta: { wax: { optional: true } },
        optionalDependencies: { oil: '1' },
      },
      'node_modules/mail': { dev: true, ...release('1.0.0', { brush: '1' }) },
      'node_modules/paint': { peer: true, ...release('2.0.0') },
      'node_modules/oil': { optional: true, ...release('2.0.0') },
      'node_modules/brush': { dev: true, ...release('2.0.0') },
    },
    expected: {
      paint: ['node_modules/paint'],
      oil: ['node_modules/oil'],
      brush: ['node_modules/brush'],
    },
  },
  {
    name: 'a slot nobody needs, a bundled copy and a release older than the rule stay out',
    manifest: { ...shop, overrides: { paint: '2', oil: '2', wax: '2' } },
    packages: {
      'node_modules/cart': { ...release('1.0.0', { oil: '1' }), bundleDependencies: ['oil'] },
      'node_modules/cart/node_modules/oil': { inBundle: true, ...release('2.0.0') },
      'node_modules/mail': release('1.0.0', { wax: '1' }),
      'node_modules/wax': release('1.0.0'),
      'node_modules/gone': release('1.0.0', { paint: '1' }),
      'node_modules/paint': release('2.0.0'),
    },
    expected: {},
  },
  {
    name: 'a dependency keeps what it pins in a shrinkwrap of its own',
    manifest: { ...shop, overrides: { paint: '2' } },
    packages: {
      'node_modules/cart': { hasShrinkwrap: true, ...release('1.0.0', { paint: '1' }) },
      'node_modules/cart/node_modules/paint': release('2.0.0'),
      'node_modules/mail': release('1.0.0', { paint: '1' }),
      'node_modules/paint': release('2.0.0'),
    },
    expected: { paint: ['node_modules/paint'] },
  },
  {
    name: 'a rule of the root reaches a workspace member, whose own rules npm ignores',
    manifest: { workspaces: ['web'], overrides: { paint: '2' } },
    packages: {
      web: { version: '1.0.0', dependencies: { paint: '1', oil: '1' }, overrides: { oil: '2' } },
      'node_modules/web': { resolved: 'web', link: true },
      'node_modules/paint': release('2.0.0'),
      'node_modules/oil': release('2.0.0'),
    },
    expected: { paint: ['node_modules/paint'] },
  },
])('$name', async ({ manifest, packages, expected }) => {
  expect(await governed(manifest, locked(manifest, packages))).toStrictEqual(expected);
});

test('a rule for a Git address or a linked folder has no place, and its lock is not stale', async () => {
  const manifest = {
    dependencies: { cart: '1' },
    workspaces: ['oil'],
    overrides: { paint: 'github:shop/paint', cart: { oil: '2' }, wax: '2', 'wax@*': '3' },
  };
  const found = await read(manifest, {
    lock: locked(manifest, {
      oil: { name: 'oil', version: '2.0.0' },
      'node_modules/oil': { link: true, resolved: 'oil' },
      'node_modules/cart': release('1.0.0', { paint: '1', oil: '1' }),
      'node_modules/paint': {
        version: '2.0.0',
        resolved:
          'git+ssh://git@github.com/shop/paint.git#0000000000000000000000000000000000000001',
      },
    }),
  });

  expect(placed(found)).toStrictEqual({});
  expect(found.gaps).toStrictEqual([]);
  expect(found.rules).toHaveLength(3); // `wax` and `wax@*` are one key, and npm stops at the first.
});

test.each<{ name: string; asked: Table; packages: Table; peers: boolean }>([
  {
    name: 'every peer is there',
    asked: { peerDependencies: { paint: '*' } },
    packages: {},
    peers: true,
  },
  {
    name: 'a required peer is missing',
    asked: { peerDependencies: { paint: '*', wax: '1' } },
    packages: {},
    peers: false,
  },
  {
    name: 'a missing peer is optional',
    asked: {
      peerDependencies: { paint: '*', wax: '1' },
      peerDependenciesMeta: { wax: { optional: true } },
    },
    packages: {},
    peers: true,
  },
  {
    name: 'a peer is missing, and another was installed for a peer request alone',
    asked: { peerDependencies: { paint: '*', wax: '1', oil: '1' } },
    packages: { 'node_modules/oil': { ...release('1.0.0'), peer: true } },
    peers: true,
  },
  {
    name: 'the peer that is missing belongs to a package that nobody needs',
    asked: { peerDependencies: { paint: '*' } },
    packages: { 'node_modules/old': { version: '1.0.0', peerDependencies: { wax: '1' } } },
    peers: true,
  },
  {
    name: 'the peer that is missing belongs to a bundled copy',
    asked: {
      dependencies: { glue: '1' },
      bundleDependencies: ['glue'],
      peerDependencies: { paint: '*' },
    },
    packages: {
      'node_modules/cart/node_modules/glue': {
        version: '1.0.0',
        inBundle: true,
        peerDependencies: { wax: '1' },
      },
    },
    peers: true,
  },
])('npm --legacy-peer-deps is read from the lock: $name', async ({ asked, packages, peers }) => {
  const manifest = {
    dependencies: { cart: '1', paint: '1' },
    overrides: { cart: { paint: '1.5' } },
  };
  const lock = locked(manifest, {
    'node_modules/cart': { version: '1.0.0', ...asked },
    'node_modules/paint': release('1.5.0'),
    ...packages,
  });

  expect(await governed(manifest, lock)).toStrictEqual(
    peers ? { 'cart > paint': ['node_modules/paint'] } : {}
  );
});

test.each<{ name: string; cart: Table; paint: string; stale: boolean }>([
  {
    name: 'a slot older than the rule',
    cart: { dependencies: { paint: '1' } },
    paint: '1.5.0',
    stale: true,
  },
  {
    name: 'a slot of the release the rule asks for',
    cart: { dependencies: { paint: '1' } },
    paint: '2.0.0',
    stale: false,
  },
  {
    name: 'a slot outside the key, when the request accepts it',
    cart: { dependencies: { paint: '>=1' } },
    paint: '3.0.0',
    stale: false,
  },
  {
    name: 'a peer request, which a flag of npm can leave out',
    cart: { peerDependencies: { paint: '1' } },
    paint: '1.5.0',
    stale: false,
  },
])('$name: the lock is stale, $stale', async ({ cart, paint, stale }) => {
  const manifest = { dependencies: { cart: '1' }, overrides: { 'paint@1': '2' } };
  const lock = locked(manifest, {
    'node_modules/cart': { version: '1.0.0', ...cart },
    'node_modules/paint': release(paint),
  });
  const { gaps } = await read(manifest, { lock });

  expect(gaps).toStrictEqual(stale ? ['override-stale'] : []);
});

test('a slot that holds another package than the alias of the rule is older than the rule', async () => {
  const manifest = { dependencies: { cart: '1' }, overrides: { paint: 'npm:@shop/fork@2' } };
  const rulings = await read(manifest, {
    lock: locked(manifest, {
      'node_modules/cart': { version: '1.0.0', dependencies: { paint: '1' } },
      'node_modules/paint': release('2.1.0'),
    }),
  });

  expect(rulings.gaps).toStrictEqual(['override-stale']);
  expect(placed(rulings)).toStrictEqual({});
});

test('npm converts a version 1 lock and refuses one it does not know', async () => {
  const manifest = { dependencies: { cart: '1' }, overrides: { paint: '2' } };
  const dependencies = {
    cart: { version: '1.0.0', requires: { paint: '1' } },
    paint: { version: '2.0.0' },
  };
  const old = { lockfileVersion: 1, requires: true, dependencies };

  expect(await governed(manifest, old)).toStrictEqual({ paint: ['node_modules/paint'] });
  await expect(governed(manifest, { lockfileVersion: 99 })).rejects.toThrow('lockfileVersion 99');
});

test.each([
  ['another range for a direct dependency', { paint: '2' }],
  ['a reference nobody declares', { oil: '$wax' }],
  ['a key that names no package', { '': '2' }],
  ['a tag in the key', { 'oil@latest': '2' }],
])('npm refuses a rule with %s', async (_, overrides) => {
  const manifest = { dependencies: { paint: '1' }, overrides };
  const packages = {
    'node_modules/paint': release('1.0.0', { oil: '1' }),
    'node_modules/oil': release('1.0.0'),
  };

  await expect(governed(manifest, locked(manifest, packages))).rejects.toMatchObject({
    code: 'EOVERRIDE',
  });
});

test('npm never ends on rules that lead two packages back to each other', async () => {
  const manifest = {
    dependencies: { oil: 'latest' },
    overrides: { 'paint@>=1 <3': '^1.2', 'cart@3': { paint: '1' } },
  };
  const packages = {
    'node_modules/oil': { peerDependencies: { paint: 'latest' } },
    'node_modules/paint': { peerDependencies: { paint: '~2.0.0', cart: '~2.0.0' } },
    'node_modules/paint/node_modules/cart': { dependencies: { cart: '', paint: '^1.2' } },
  };

  await expect(governed(manifest, locked(manifest, packages))).rejects.toMatchObject({
    code: 'EOVERRIDE',
    cause: expect.any(RangeError) as unknown,
  });
});

test('a link is followed inside the project and refused outside it', async () => {
  const manifest = { dependencies: { cart: 'file:../cart' }, overrides: { paint: '2' } };
  const inside = locked(manifest, {
    'node_modules/cart': { resolved: '../cart', link: true },
    '../cart': release('1.0.0', { paint: '1' }),
    '../cart/node_modules/paint': release('2.0.0'),
  });
  const outside = locked(manifest, { 'node_modules/cart': { resolved: '../../cart', link: true } });

  expect(await governed(manifest, inside)).toStrictEqual({ paint: ['../cart/node_modules/paint'] });
  await expect(governed(manifest, outside)).rejects.toThrow('link outside the project');
});

const asks = (dependencies: Table): Map<string, unknown> =>
  new Map([['shop/cart/package.json', { name: 'cart', dependencies }]]);

test('a workspace member asks for what its own manifest says, not its copy in the lock', async () => {
  const manifest = { workspaces: ['cart'], overrides: { paint: '2', oil: '3' } };
  const lock = locked(manifest, {
    'node_modules/cart': { resolved: 'cart', link: true },
    cart: release('1.0.0', { paint: '1' }),
    'node_modules/paint': release('2.0.0'),
    'node_modules/oil': release('3.0.0'),
  });

  expect(placed(await read(manifest, { lock }))).toStrictEqual({ paint: ['node_modules/paint'] });
  expect(
    placed(await read(manifest, { lock, files: asks({ paint: '1', oil: '1' }) }))
  ).toStrictEqual({ paint: ['node_modules/paint'], oil: ['node_modules/oil'] });
  expect(placed(await read(manifest, { lock, files: asks({ oil: '1' }) }))).toStrictEqual({
    oil: ['node_modules/oil'],
  });
});

test('where two rules reach one package, the order in which npm reads the requests decides', async () => {
  const manifest = {
    dependencies: { cart: '*' },
    workspaces: ['web'],
    overrides: { mail: { glue: '^1.4.0' }, glue: { oil: '1' } },
  };
  const web = { name: 'web', version: '1.0.0', dependencies: { mail: '1', glue: '*' } };
  const lock = locked(manifest, {
    web,
    'node_modules/web': { resolved: 'web', link: true },
    'node_modules/cart': release('1.4.0', { glue: '1' }),
    'node_modules/mail': release('1.4.0', { glue: '1' }),
    'node_modules/glue': release('1.4.0', { oil: '1' }),
    'node_modules/oil': release('1.4.0'),
  });
  const files = new Map([['shop/web/package.json', web]]);

  expect(placed(await read(manifest, { lock, files }))).toStrictEqual({
    'mail > glue': ['node_modules/glue'],
  });
});

test.each([{}, { peer: true }])(
  'a lock that npm cannot read with any rules is no fault of the overrides %o',
  async (mark) => {
    const manifest = { dependencies: { cart: '1' }, overrides: { oil: '2' } };
    const lock = locked(manifest, {
      'node_modules/cart': { ...release('1.0.0'), ...mark },
      'node_modules/web': { resolved: 'web', link: true },
    });

    await expect(read(manifest, { lock })).rejects.toThrow('missing link target');
  }
);

test('what a member bundles comes from its own manifest, in every form npm reads', async () => {
  const manifest = { workspaces: ['cart'], overrides: { oil: '2' } };
  const cart = { name: 'cart', version: '1.0.0', dependencies: { oil: '1' } };
  const lock = locked(manifest, {
    cart,
    'node_modules/cart': { resolved: 'cart', link: true },
    'cart/node_modules/oil': release('2.0.0'),
  });
  const own = (bundled: Table): Promise<Rulings> =>
    read(manifest, { lock, files: new Map([['shop/cart/package.json', { ...cart, ...bundled }]]) });

  expect(placed(await own({}))).toStrictEqual({ oil: ['cart/node_modules/oil'] });
  expect(placed(await own({ bundledDependencies: true }))).toStrictEqual({});
});

test('a folder named like a property of every object changes no other project', async () => {
  const link = {
    lockfileVersion: 3,
    packages: JSON.parse(
      '{"":{},"node_modules/web":{"resolved":"__proto__","link":true}}'
    ) as Table,
  };
  const files = new Map([['shop/__proto__/package.json', { dependencies: { oil: '1' } }]]);
  const manifest = { dependencies: { cart: '1' }, overrides: { oil: '2' } };
  const other = locked(manifest, {
    'node_modules/cart': release('1.0.0'),
    'node_modules/oil': release('2.0.0'),
  });

  await expect(read({ overrides: { oil: '2' } }, { lock: link, files })).rejects.toThrow(
    'missing link target'
  );
  expect(placed(await read(manifest, { lock: other }))).toStrictEqual({});
});

const many = (start: string, count: number): string =>
  Array.from({ length: count }, (_, i) => `${start}.${i}`).join(' || ');

test.each<{ name: string; manifest: Table; packages: Table }>([
  {
    name: 'a long range in a request and in a key',
    manifest: { dependencies: { cart: '1' }, overrides: { [`paint@${many('1.0', 6000)}`]: '2' } },
    packages: { 'node_modules/cart': release('1.0.0', { paint: many('3.0', 6000) }) },
  },
  {
    name: 'many patterns of workspaces',
    manifest: {
      workspaces: Array.from({ length: 12_000 }, (_, i) => (i % 2 ? `a${i}/*` : `!b${i}/*`)),
      overrides: { paint: '2' },
    },
    packages: {},
  },
])('npm is stopped when its time is over: $name', async ({ manifest, packages }) => {
  const budget = { left: 300 };
  const lock = locked(manifest, packages);

  await expect(read(manifest, { lock, budget })).rejects.toSatisfy(timedOut);
  expect(budget.left).toBeLessThan(0);
});

test('the limit counts all the time npm takes on a lock without `peer` marks', async () => {
  // Each package asks for twenty others, so what needs one of them is nearly the whole lock.
  const size = 1500;
  const requests = (i: number): Table =>
    Object.fromEntries(Array.from({ length: 20 }, (_, k) => [`p${(i * 7 + k + 1) % size}`, '1']));
  const packages = Object.fromEntries(
    Array.from({ length: size }, (_, i) => [`node_modules/p${i}`, release('1.0.0', requests(i))])
  );
  const manifest = { dependencies: { p0: '1' }, overrides: { p1: '1.0.0' } };
  const budget = { left: 20_000 };
  const start = performance.now();

  await read(manifest, { lock: locked(manifest, packages), budget });

  expect(20_000 - budget.left).toBeGreaterThan((performance.now() - start) / 2);
});
