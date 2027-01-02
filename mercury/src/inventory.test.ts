import { expect, test } from 'vitest';

import { Inventory } from './inventory.js';
import { managerCatalogue, managersFor } from './managerFiles.js';
import { FakeProvider } from './provider/fake.js';
import { OlderFormat, readLock } from './rules/spec/nodejs/lockfiles.js';
import { nodeManifest } from './rules/spec/packageManifest.js';

import type { Lock } from './rules/spec/nodejs/lockfiles.js';

test('indexes every manager and leaves custom and opt-in managers inactive', () => {
  expect(managerCatalogue).toHaveLength(122);
  expect(managerCatalogue.filter((m) => m.automatic)).toHaveLength(109);
  expect(managerCatalogue.find((m) => m.id === 'custom.regex')?.files).toStrictEqual([]);
  expect(managersFor('app/.github/workflows/test.yml')).toContain('github-actions');
  expect(managersFor('app/.github/workflows/test.yml.old')).toStrictEqual([]);
  expect(managersFor('app/package.json')).toStrictEqual(['bun', 'npm']);
  expect(managersFor('app/gradle/wrapper/gradle-wrapper.properties')).toContain('gradle-wrapper');
  expect(managersFor('app/Containerfile.dev.dockerignore')).toStrictEqual([]);
});

test('reads toolchains once and keeps candidates separate from extracted facts', async () => {
  const files = {
    '/package.json':
      '{"packageManager":"pnpm@9.0.1+sha512.0a1b2c","engines":{"node":">=20"},"volta":{"node":"22.1.0"}}',
    '/pyproject.toml': '[project]\nrequires-python=">=3.10"',
    '/Chart.yaml': 'ignored',
    '/.nvmrc': '$(touch test)',
    '/bun.lockb': 'ignored',
    '/yarn.lock': 'invalid: [',
  };
  const provider = new FakeProvider({
    paths: { '/': Object.keys(files).map((file) => file.slice(1)) },
    files,
  });
  const inventory = new Inventory();
  const first = await nodeManifest(provider, '/package.json');
  for (const file of await provider.listDir('/')) await inventory.read(file, provider);
  await inventory.finish();

  expect(await nodeManifest(provider, '/package.json')).toBe(first);
  expect(inventory.managerFiles).toContainEqual({ path: 'Chart.yaml', managers: ['helmv3'] });
  expect(inventory.toolchains).toStrictEqual([
    { path: 'package.json', tool: 'node', version: '>=20' },
    { path: 'package.json', tool: 'node', version: '22.1.0' },
    { path: 'package.json', tool: 'pnpm', version: '9.0.1' },
    { path: 'pyproject.toml', tool: 'python', version: '>=3.10' },
  ]);
  expect(inventory.nodeLocks).toStrictEqual([]);
  expect(inventory.readerGaps).toStrictEqual([
    { path: 'bun.lockb', reason: 'binary-lock' },
    { path: 'yarn.lock', reason: 'invalid-or-unsupported' },
  ]);
});

test('keeps the long-term support line that an nvmrc names, never a path or an address', async () => {
  const files = {
    '/.node-version': 'lts/*\n',
    '/.nvmrc': 'lts/hydrogen # the line of Electron\n',
    '/.tool-versions': 'nodejs ../iron lts/a/b https://example.test/node\n',
  };
  const provider = new FakeProvider({
    paths: { '/': Object.keys(files).map((file) => file.slice(1)) },
    files,
  });
  const inventory = new Inventory();
  for (const file of await provider.listDir('/')) await inventory.read(file, provider);
  await inventory.finish();

  expect(inventory.toolchains).toStrictEqual([
    { path: '.node-version', tool: 'node', version: 'lts/*' },
    { path: '.nvmrc', tool: 'node', version: 'lts/hydrogen' },
  ]);
});

test('reads the release that each version file states', async () => {
  const stated = [
    ['.bazelversion', 'bazel', '8.0.1'],
    ['.bun-version', 'bun', '1.3.2'],
    ['.node-version', 'node', '22.1.0'],
    ['.nvmrc', 'node', '24.2.0'],
    ['.prototools', 'moon', '1.41.0'],
    ['.python-version', 'python', '3.13.1'],
    ['.ruby-version', 'ruby', '3.4.1'],
    ['.terraform-version', 'terraform', '1.10.3'],
    ['.terragrunt-version', 'terragrunt', '0.72.5'],
    ['.tool-versions', 'go', '1.24.1'],
    ['mise.toml', 'deno', '2.1.4'],
    ['rust-toolchain', 'rust', '1.85.0'],
    ['rust-toolchain.toml', 'rust', '1.86.0'],
  ];
  const text: Record<string, string> = {
    '.prototools': 'moon = "1.41.0"',
    '.tool-versions': 'golang 1.24.1',
    'mise.toml': '[tools]\ndeno = "2.1.4"',
    'rust-toolchain.toml': '[toolchain]\nchannel = "1.86.0"',
  };
  const provider = new FakeProvider({
    paths: { '/': stated.map(([path]) => path) },
    files: Object.fromEntries(
      stated.map(([path, , version]) => [`/${path}`, text[path] ?? version])
    ),
  });
  const inventory = new Inventory();
  for (const file of await provider.listDir('/')) await inventory.read(file, provider);
  await inventory.finish();

  expect(inventory.toolchains).toStrictEqual(
    stated.map(([path, tool, version]) => ({ path, tool, version }))
  );
});

test('keeps npm and pnpm override selectors separate from dependency requests', async () => {
  const provider = new FakeProvider({
    paths: { '/': ['package.json', 'pnpm-workspace.yaml'] },
    files: {
      '/package.json': JSON.stringify({
        dependencies: { paint: '^3' },
        overrides: {
          'parent@2': { '.': '2.1.0', leaf: 'npm:@shop/fork@^1' },
          paint: '$paint',
          unsafe: 'https://user:secret@example.org/pkg.tgz',
        },
        pnpm: { overrides: { 'lib@<2': '2' } },
      }),
      '/pnpm-workspace.yaml': 'overrides:\n  "@shop/core@2>color": 3\n  "leaf@>=1 <3": "^3"\n',
    },
  });
  const inventory = new Inventory();
  for (const file of await provider.listDir('/')) await inventory.read(file, provider);
  await inventory.finish();

  const npm = { path: 'package.json', group: 'overrides' };
  const pnpm = { path: 'pnpm-workspace.yaml', group: 'pnpm.overrides' };
  const parent = { name: 'parent', range: '2' };

  expect(inventory.nodeOverrides).toStrictEqual([
    { ...npm, selector: [parent], name: 'parent', version: '2.1.0' },
    { ...npm, selector: [parent, { name: 'leaf' }], name: '@shop/fork', version: '^1' },
    { ...npm, selector: [{ name: 'paint' }], name: 'paint', version: '^3', reference: 'paint' },
    {
      ...pnpm,
      path: 'package.json',
      selector: [{ name: 'lib', range: '<2' }],
      name: 'lib',
      version: '2',
    },
    {
      ...pnpm,
      selector: [{ name: '@shop/core', range: '2' }, { name: 'color' }],
      name: 'color',
      version: '3',
    },
    { ...pnpm, selector: [{ name: 'leaf', range: '>=1 <3' }], name: 'leaf', version: '^3' },
  ]);
  expect(inventory.readerGaps).toStrictEqual([
    { path: 'package.json', reason: 'override-unresolved' },
    { path: 'package.json', reason: 'override-alone' },
    { path: 'pnpm-workspace.yaml', reason: 'override-alone' },
  ]);
  expect(JSON.stringify(inventory)).not.toContain('secret');
});

test.each([
  { files: ['package.json', 'pnpm-workspace.yaml'] },
  { files: ['pnpm-workspace.yaml', 'package.json'] },
])(
  'a reference takes the version its manager finds in the root manifest, read as $files',
  async ({ files }) => {
    const shop = {
      dependencies: { paint: '^3' },
      devDependencies: { paint: '^4' },
      peerDependencies: { react: '^18' },
    };
    const inventory = new Inventory();
    const provider = new FakeProvider({
      paths: { '/': files },
      files: {
        '/package.json': JSON.stringify({ ...shop, overrides: { leaf: '$paint' } }),
        '/pnpm-workspace.yaml': 'overrides:\n  "leaf": "$paint"\n  "other": "$react"\n',
      },
    });
    for (const file of await provider.listDir('/')) await inventory.read(file, provider);
    await inventory.finish();

    const leaf = { selector: [{ name: 'leaf' }], name: 'leaf', reference: 'paint' };

    expect(inventory.nodeOverrides).toStrictEqual([
      { ...leaf, path: 'package.json', group: 'overrides', version: '^4' },
      { ...leaf, path: 'pnpm-workspace.yaml', group: 'pnpm.overrides', version: '^3' },
    ]);
    // pnpm refuses a name that only the peer dependencies hold.
    expect(inventory.readerGaps).toStrictEqual([
      { path: 'package.json', reason: 'override-alone' },
      { path: 'pnpm-workspace.yaml', reason: 'override-unresolved' },
      { path: 'pnpm-workspace.yaml', reason: 'override-alone' },
    ]);
  }
);

test('pnpm resolves aliases, peer variants and workspace roots without disclosing a source URL', () => {
  const { lock } = readLock('web/pnpm-lock.yaml', {
    text: `
lockfileVersion: '9.0'
importers:
  .:
    configDependencies: {}
---
lockfileVersion: '9.0'
importers:
  apps/site:
    dependencies:
      alias: { version: 'real@1.2.3(peer@4.0.0)' }
      local: { version: 'link:../shared' }
packages:
  real@1.2.3:
    resolution: {tarball: 'https://client:password@repo.example/pkg?secret=1'}
  peer@4.0.0: {}
snapshots:
  real@1.2.3(peer@4.0.0):
    optionalDependencies: { peer: '4.0.0' }
  peer@4.0.0: {}
`,
  });

  expect(lock.skipped).toBe(0);
  expect(lock.roots).toStrictEqual([
    { from: 'apps/site', group: 'dependencies', name: 'alias', to: 'real@1.2.3(peer@4.0.0)' },
  ]);
  expect(lock.edges).toStrictEqual([
    { from: lock.roots[0].to, group: 'optionalDependencies', name: 'peer', to: 'peer@4.0.0' },
  ]);
  expect(lock.nodes[0].origin).toBe('repo.example');
  expect(JSON.stringify(lock)).not.toMatch(/password|secret|client/);
  expect(() =>
    readLock('pnpm-lock.yaml', { text: "lockfileVersion: '6.0'\nimporters: {}" })
  ).toThrow('older lock');
  expect(() =>
    readLock('pnpm-lock.yaml', { text: "lockfileVersion: '9.0'\nimporters: {}\n---\nx: bad" })
  ).toThrow('unsupported lock');
});

const pnpmLock = (version: string): string => `lockfileVersion: ${version}
importers:
  .:
    dependencies:
      ms: { specifier: ^2.1.3, version: 2.1.3 }
packages:
  ms@2.1.3: { resolution: { integrity: sha512-AAAA } }
snapshots:
  ms@2.1.3: {}
`;

const readPnpm = (version: string): Lock =>
  readLock('pnpm-lock.yaml', { text: pnpmLock(version) }).lock;

test('pnpm reads any minor version of its format, and leaves those of pnpm 8 to another reader', () => {
  const lock = readPnpm("'9.0'");

  expect(lock.roots).toStrictEqual([
    { from: '.', group: 'dependencies', name: 'ms', to: 'ms@2.1.3' },
  ]);

  for (const version of ['9', "'9.1'"]) {
    expect(readPnpm(version)).toStrictEqual(lock);
  }
  for (const version of ['5.4', "'6.0'", "'6.1'"]) {
    expect(() => readPnpm(version)).toThrow(OlderFormat);
  }
  for (const version of ["'10.0'", "'90.0'"]) {
    expect(() => readPnpm(version)).toThrow(RangeError);
  }
  for (const version of ["'4.0'", 'null', '']) {
    expect(() => readPnpm(version)).toThrow('unsupported lock');
  }
});

test('a pnpm lockfile that holds only what pnpm installs for itself is the one of no dependency', () => {
  const itself = `---
lockfileVersion: '9.0'
importers:
  .:
    configDependencies: {}
    packageManagerDependencies:
      pnpm: { specifier: 11.29.2, version: 11.29.2 }
packages:
  pnpm@11.29.2: { resolution: { integrity: sha512-AAAA } }
snapshots:
  pnpm@11.29.2: {}
`;
  const path = 'pnpm-lock.yaml';
  const none = { manager: 'pnpm', path, nodes: [], edges: [], roots: [], skipped: 0 };

  for (const text of [itself, '']) {
    const { lock, rulings } = readLock(path, { text });

    expect(lock).toStrictEqual(none);
    expect(rulings(new Map())).toStrictEqual({ rules: [], gaps: [] });
  }

  expect(() => readLock(path, { text: `${itself}---\nx: bad\n` })).toThrow('unsupported lock');
});

test('yarn Classic and Berry omit local sources and keep the registry identity', () => {
  const { lock: classic } = readLock('yarn.lock', {
    text: '# yarn lockfile v1\n\nms@^2:\n  version "2.1.3"\n  resolved "https://registry.yarnpkg.com/ms/-/ms-2.1.3.tgz"\n',
  });

  expect(classic.nodes).toStrictEqual([
    { name: 'ms', key: 'ms@2.1.3', version: '2.1.3', origin: 'registry.yarnpkg.com' },
  ]);

  const { lock: berry } = readLock('yarn.lock', {
    text: `__metadata:
  version: 8
"test@workspace:.":
  resolution: "test@workspace:."
  version: 0.0.0
  linkType: soft
"alias@npm:real@1":
  resolution: "real@npm:1.0.0"
  version: 1.0.0
`,
  });

  expect(berry.nodes).toStrictEqual([{ key: 'real@1.0.0', name: 'real', version: '1.0.0' }]);
});

test('a yarn.lock of a later version has its packages and no gap, as Yarn reads it', async () => {
  const provider = new FakeProvider({
    paths: { '/': ['yarn.lock'] },
    files: {
      '/yarn.lock': `__metadata:
  version: 99
"part@npm:1":
  resolution: "part@npm:1.0.0"
  version: 1.0.0
`,
    },
  });
  const inventory = new Inventory();
  for (const file of await provider.listDir('/')) await inventory.read(file, provider);
  await inventory.finish();

  expect(inventory.nodeLocks.flatMap(({ nodes }) => nodes)).toStrictEqual([
    { key: 'part@1.0.0', name: 'part', version: '1.0.0' },
  ]);
  expect(inventory.readerGaps).toStrictEqual([]);
});

test('bun reads JSONC, skips workspace entries and refuses malformed JSON', () => {
  const { lock: bun } = readLock('bun.lock', {
    text: '{"lockfileVersion":1,/* comment */"packages":{"foo":["foo@workspace:a"],"ms":["ms@2.1.3","",{}],},}',
  });

  expect(bun.nodes).toStrictEqual([{ key: 'ms', name: 'ms', version: '2.1.3' }]);
  expect(() => readLock('bun.lock', { text: '{"lockfileVersion":1, "packages": {' })).toThrow(
    'invalid lock'
  );
});

/** What `bun.lock` says, in this version of its format. Version 3 came with the overrides of one package. */
function bunLock(lockfileVersion: unknown): string {
  return JSON.stringify({
    lockfileVersion,
    workspaces: {
      '': { name: 'shop', dependencies: { cart: '^1' }, devDependencies: { ms: '^2' } },
    },
    overrides: { cart: { paint: '^1' }, ms: '2.1.3' },
    packages: {
      cart: ['cart@1.0.0', '', { dependencies: { paint: '^1' } }, 'sha512-AAAA'],
      ms: ['ms@2.1.3', '', {}, 'sha512-BBBB'],
      paint: ['paint@1.2.0', '', {}, 'sha512-CCCC'],
    },
  });
}

const readBun = (version: unknown): Lock => readLock('bun.lock', { text: bunLock(version) }).lock;

test('bun reads each version that Bun writes, and refuses the others as Bun does', () => {
  const lock = readBun(1);

  expect(lock.nodes.map((node) => node.key)).toStrictEqual(['cart', 'ms', 'paint']);
  expect(lock.edges).toStrictEqual([
    { from: 'cart', group: 'dependencies', name: 'paint', to: 'paint' },
  ]);
  expect(lock.roots.map(({ group, to }) => [group, to])).toStrictEqual([
    ['dependencies', 'cart'],
    ['devDependencies', 'ms'],
  ]);

  for (const version of [0, 2, 3]) {
    expect(readBun(version)).toStrictEqual(lock);
  }
  for (const version of [1.5, '1', null, undefined]) {
    expect(() => readBun(version)).toThrow('unsupported lock');
  }

  expect(() => readBun(4)).toThrow(RangeError);
});

test('a Git dependency keeps its edges without claiming an npm release or exporting its URL', () => {
  const { lock } = readLock('pnpm-lock.yaml', {
    text: `
lockfileVersion: '9.0'
importers:
  .:
    dependencies:
      external: {version: 'external@https://private.example/secret'}
packages:
  external@https://private.example/secret:
    resolution: {gitHosted: true, tarball: 'https://private.example/secret'}
    version: 1.0.0
  ms@2.1.3: {}
snapshots:
  external@https://private.example/secret:
    dependencies: {ms: '2.1.3'}
  ms@2.1.3: {}
`,
  });

  expect(lock.skipped).toBe(0);
  expect(lock.nonRegistry).toStrictEqual(['git-0']);
  expect(lock.roots[0].to).toBe(lock.edges[0].from);
  expect(lock.edges[0].to).toBe('ms@2.1.3');
  expect(lock.nodes.map((node) => node.name)).toStrictEqual(['ms']);
  expect(JSON.stringify(lock)).not.toContain('secret');
});

test('npm keeps alias slots, links, literal tools and private URLs separate', async () => {
  const files = {
    '/.tool-versions': 'nodejs 22.1.0 # comment\npython 3.13 3.12\nbad path:../escape',
    '/package.json':
      '{"dependencies":{"typescript":"npm:other@1"},"devDependencies":{"typescript":"~5.7.0"}}',
    '/npm-shrinkwrap.json': JSON.stringify({
      lockfileVersion: 3,
      packages: {
        web: { dependencies: { alias: 'npm:actual@1' } },
        'node_modules/web': { link: true, resolved: 'web' },
        'web/node_modules/alias': {
          name: 'actual',
          version: '1.0.0',
          resolved: 'https://user:token@private.example/pkg.tgz',
        },
        'web/node_modules/alias/node_modules/sub': { version: '2.0.0' },
        '../node_modules/escape': { version: '3.0.0' },
      },
    }),
  };
  const provider = new FakeProvider({
    paths: { '/': Object.keys(files).map((file) => file.slice(1)) },
    files,
  });
  const inventory = new Inventory();
  for (const file of await provider.listDir('/')) await inventory.read(file, provider);
  await inventory.finish();

  expect(inventory.npmLocks).toStrictEqual([
    {
      path: 'npm-shrinkwrap.json',
      skipped: 1,
      nodes: [
        { name: 'actual', version: '1.0.0', location: 'web/node_modules/alias', workspace: 'web' },
        { name: 'sub', version: '2.0.0', location: 'web/node_modules/alias/node_modules/sub' },
      ],
    },
  ]);
  expect(inventory.toolchains.map(({ tool, version }) => [tool, version])).toStrictEqual([
    ['node', '22.1.0'],
    ['python', '3.13'],
    ['python', '3.12'],
    ['typescript', '~5.7.0'],
  ]);
  expect(JSON.stringify(inventory)).not.toContain('token');
});

test('an accented folder name and a byte order mark lose no slot of a workspace', async () => {
  const lock = {
    lockfileVersion: 3,
    packages: {
      'app/il conto è qui': { dependencies: { paint: '1' } },
      'app/il conto è qui/node_modules/paint': { version: '1.5.0' },
    },
  };
  const provider = new FakeProvider({
    paths: { '/': ['package-lock.json'] },
    files: { '/package-lock.json': '\uFEFF' + JSON.stringify(lock) },
  });
  const inventory = new Inventory();
  for (const file of await provider.listDir('/')) await inventory.read(file, provider);

  expect(inventory.readerGaps).toStrictEqual([]);
  expect(inventory.npmLocks[0]).toMatchObject({
    nodes: [{ name: 'paint', version: '1.5.0', workspace: 'app/il conto è qui' }],
    skipped: 0,
  });
});

test('yarn connects a workspace and two ranges of the same package by descriptor', () => {
  const { lock } = readLock('web/yarn.lock', {
    text: `__metadata:
  version: 8
"shop@workspace:app":
  resolution: "shop@workspace:app"
  linkType: soft
"runner@npm:^2":
  resolution: "runner@npm:2.1.0"
  version: 2.1.0
  dependencies:
    paint: "npm:^1"
"paint@npm:^1, paint@npm:1":
  resolution: "paint@npm:1.0.0"
  version: 1.0.0
"paint@npm:2":
  resolution: "paint@npm:2.0.0"
  version: 2.0.0
`,
    files: new Map([['web/app/package.json', { devDependencies: { runner: '^2' } }]]),
  });

  expect(lock.roots).toStrictEqual([
    { from: 'app', group: 'devDependencies', name: 'runner', to: 'runner@2.1.0' },
  ]);
  expect(lock.edges).toStrictEqual([
    { from: 'runner@2.1.0', group: 'dependencies', name: 'paint', to: 'paint@1.0.0' },
  ]);
});

test('bun selects the nearest slot including scoped packages', () => {
  const { lock } = readLock('bun.lock', {
    text: JSON.stringify({
      lockfileVersion: 1,
      workspaces: { '': { dependencies: { '@shop/ui': '1' } } },
      packages: {
        '@shop/ui': ['@shop/ui@1.0.0', '', { dependencies: { paint: '1' } }],
        '@shop/ui/paint': ['paint@1.2.3', '', {}],
        paint: ['paint@2.0.0', '', {}],
      },
    }),
  });

  expect(lock.roots[0].to).toBe('@shop/ui');
  expect(lock.edges[0].to).toBe('@shop/ui/paint');
});

test('a conflicting Yarn descriptor cannot establish which release production needs', () => {
  const { lock } = readLock('yarn.lock', {
    text: `__metadata:
  version: 8
"paint@npm:^1, paint@npm:1":
  resolution: "paint@npm:1.0.0"
  version: 1.0.0
"paint@npm:^1":
  resolution: "paint@npm:1.2.0"
  version: 1.2.0
`,
    files: new Map([['package.json', { dependencies: { paint: '^1' } }]]),
  });

  expect(lock.nodes).toHaveLength(2);
  expect(lock.roots).toHaveLength(0);
  expect(lock.skipped).toBeGreaterThan(0);
});
