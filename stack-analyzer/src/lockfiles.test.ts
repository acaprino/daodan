import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';

import { expect, test, vi } from 'vitest';

import { analyser } from './analyser/index.js';
import { MAX_LOCKFILE_BYTES, lockfiles, readLockfiles } from './lockfiles.js';
import { FakeProvider } from './provider/fake.js';
import { FSProvider } from './provider/fs.js';

import type { BaseProvider } from './provider/base.js';
import type { Lockfile } from './types/index.js';

const commit = '0123456789abcdef0123456789abcdef01234567';
const repository = 'https://user:canary@example.org/forked.git';

// One lockfile of each kind, with what SCALIBR and `scalibr/main.go` give for it. Where the kind can hold one, an entry
// that is no release of a registry too: it is counted in `ignored`, and its address is never written.
const samples: ({ name: string; text: string } & Omit<Lockfile, 'path'>)[] = [
  {
    name: 'package-lock.json',
    text: JSON.stringify({
      lockfileVersion: 1,
      dependencies: {
        both: { version: '1.0.0', dev: true, optional: true },
        express: { version: '4.21.2' },
        forked: { version: `git+${repository}#${commit}`, from: `git+${repository}` },
        fsevents: { version: '2.3.3', optional: true },
        local: { version: 'file:../local' },
        // A copy that production uses too makes the release a production one.
        vitest: {
          version: '3.2.4',
          dev: true,
          dependencies: { express: { version: '4.21.2', dev: true } },
        },
      },
    }),
    type: 'npm',
    packages: [
      ['both', '1.0.0', 'dev', 'optional'],
      ['express', '4.21.2', 'prod'],
      ['fsevents', '2.3.3', 'optional'],
      ['vitest', '3.2.4', 'dev'],
    ],
    ignored: 2,
  },
  {
    name: 'npm-shrinkwrap.json',
    text: JSON.stringify({ lockfileVersion: 1, dependencies: { express: { version: '4.21.2' } } }),
    type: 'npm',
    packages: [['express', '4.21.2', 'prod']],
  },
  {
    name: 'pnpm-lock.yaml',
    text: `lockfileVersion: '9.0'
importers:
  .:
    dependencies:
      express: { specifier: ^4.0.0, version: 4.21.2 }
      shop: { specifier: '${repository}', version: 'git+${repository}#${commit}' }
    devDependencies:
      vitest: { specifier: ^3.0.0, version: 3.2.4 }
packages:
  express@4.21.2: { resolution: { integrity: sha512-A== } }
  ms@2.1.3: { resolution: { integrity: sha512-A== } }
  shop@git+${repository}#${commit}:
    resolution: { commit: ${commit}, repo: '${repository}', type: git }
    version: 1.0.0
  vite@7.0.0: { resolution: { integrity: sha512-A== } }
  vitest@3.2.4: { resolution: { integrity: sha512-A== } }
snapshots:
  express@4.21.2: { dependencies: { ms: 2.1.3 } }
  ms@2.1.3: {}
  shop@git+${repository}#${commit}: {}
  vite@7.0.0: { dependencies: { ms: 2.1.3 } }
  vitest@3.2.4: { dependencies: { vite: 7.0.0 } }
`,
    type: 'npm',
    packages: [
      ['express', '4.21.2', 'prod'],
      ['ms', '2.1.3', 'prod'],
      ['vite', '7.0.0', 'dev'],
      ['vitest', '3.2.4', 'dev'],
    ],
    ignored: 1,
  },
  {
    name: 'yarn.lock',
    text: `# yarn lockfile v1


"@babel/core@^7.0.0":
  version "7.28.0"
  resolved "https://registry.yarnpkg.com/@babel/core/-/core-7.28.0.tgz#0123"

"forked@git+${repository}":
  version "1.0.0"
  resolved "git+${repository}#${commit}"
`,
    type: 'npm',
    packages: [['@babel/core', '7.28.0']],
    ignored: 1,
  },
  {
    name: 'yarn.lock', // Yarn 2 and later. A package of the workspace has a version of its own.
    text: `__metadata:
  version: 8

"@acme/web@workspace:packages/web":
  version: 0.0.0-use.local
  resolution: "@acme/web@workspace:packages/web"
  languageName: unknown
  linkType: soft

"react@npm:^19.0.0":
  version: 19.3.1
  resolution: "react@npm:19.3.1"
  languageName: node
  linkType: hard
`,
    type: 'npm',
    packages: [['react', '19.3.1']],
    ignored: 1,
  },
  {
    name: 'bun.lock',
    text: `{
  "lockfileVersion": 1,
  "workspaces": { "": { "name": "app" }, "packages/web": { "name": "web" } },
  "packages": {
    "express": ["express@4.21.2", "", {}, "sha512-A=="],
    "forked": ["forked@git+${repository}#${commit}", {}, "${commit}"],
    "web": ["web@workspace:packages/web"],
  }
}`,
    type: 'npm',
    packages: [['express', '4.21.2']],
    ignored: 2,
  },
  {
    // The project itself is in it, as a package. SCALIBR takes the extras of the last package for its own: no group.
    name: 'uv.lock',
    text: `version = 1
[[package]]
name = "app"
version = "0.1.0"
source = { editable = "." }
[[package]]
name = "forked"
version = "1.0.0"
source = { git = "${repository}#${commit}" }
[[package]]
name = "requests"
version = "2.32.5"
source = { registry = "https://pypi.org/simple" }
[package.optional-dependencies]
socks = [{ name = "app" }]
`,
    type: 'pypi',
    packages: [
      ['app', '0.1.0'],
      ['requests', '2.32.5'],
    ],
    ignored: 1,
  },
  {
    name: 'poetry.lock',
    text: `[[package]]
name = "psycopg"
version = "3.2.9"
optional = true
groups = ["main"]
[[package]]
name = "pytest"
version = "8.4.2"
optional = false
groups = ["dev"]
[[package]]
name = "requests"
version = "2.32.5"
optional = false
groups = ["main", "dev"]
`,
    type: 'pypi',
    packages: [
      ['psycopg', '3.2.9', 'optional'],
      ['pytest', '8.4.2', 'dev'],
      ['requests', '2.32.5', 'prod'],
    ],
  },
  {
    name: 'pdm.lock',
    // `lint` can be an extra or a group for development: only pyproject.toml says which.
    text: `[[package]]
name = "local"
version = "1.0.0"
path = "./local"
groups = ["default"]
[[package]]
name = "pytest"
version = "8.4.2"
groups = ["dev"]
[[package]]
name = "requests"
version = "2.32.5"
groups = ["default", "dev"]
[[package]]
name = "ruff"
version = "0.14.0"
groups = ["lint"]
`,
    type: 'pypi',
    packages: [
      ['pytest', '8.4.2', 'dev'],
      ['requests', '2.32.5', 'dev', 'prod'],
      ['ruff', '0.14.0'],
    ],
    ignored: 1,
  },
  {
    name: 'Pipfile.lock',
    text: JSON.stringify({
      default: { requests: { version: '==2.32.5' } },
      develop: { pytest: { version: '==8.4.2' }, requests: { version: '==2.32.5' } },
    }),
    type: 'pypi',
    packages: [
      ['pytest', '8.4.2', 'dev'],
      ['requests', '2.32.5', 'prod'],
    ],
  },
  ...['pylock.toml', 'pylock.dev.toml'].map((name) => ({
    name,
    text: 'lock-version = "1.0"\n[[packages]]\nname = "requests"\nversion = "2.32.5"\n',
    type: 'pypi',
    packages: [['requests', '2.32.5']] as Lockfile['packages'],
  })),
  {
    name: 'Cargo.lock', // The packages of the workspace have no `source`, and SCALIBR leaves them out.
    text: `[[package]]
name = "app"
version = "0.1.0"
[[package]]
name = "forked"
version = "1.0.0"
source = "git+${repository}#${commit}"
[[package]]
name = "private"
version = "1.0.0"
source = "sparse+${repository}/index/"
[[package]]
name = "serde"
version = "1.0.228"
source = "registry+https://github.com/rust-lang/crates.io-index"
`,
    type: 'cargo',
    packages: [['serde', '1.0.228']],
    ignored: 2,
  },
  ...['Gemfile.lock', 'gems.locked'].map((name) => ({
    name,
    text: `GIT
  remote: ${repository}
  revision: ${commit}
  specs:
    forked (1.0.0)

GEM
  remote: https://rubygems.org/
  specs:
    rack (3.2.3)

PLATFORMS
  ruby
`,
    type: 'gem',
    packages: [['rack', '3.2.3']] as Lockfile['packages'],
    ignored: 1,
  })),
  {
    name: 'composer.lock',
    text: JSON.stringify({
      packages: [{ name: 'monolog/monolog', version: '3.9.0', dist: { reference: commit } }],
      'packages-dev': [{ name: 'phpunit/phpunit', version: '12.4.1', dist: { reference: commit } }],
    }),
    type: 'composer',
    packages: [
      ['monolog/monolog', '3.9.0', 'prod'],
      ['phpunit/phpunit', '12.4.1', 'dev'],
    ],
  },
  {
    name: 'pubspec.lock',
    text: `packages:
  http: { dependency: direct main, source: hosted, version: 1.5.0 }
  test: { dependency: direct dev, source: hosted, version: 1.26.3 }
`,
    type: 'pub',
    packages: [
      ['http', '1.5.0'],
      ['test', '1.26.3', 'dev'],
    ],
  },
  {
    name: 'mix.lock',
    text: `%{
  "forked": {:git, "${repository}", "${commit}", []},
  "phoenix": {:hex, :phoenix, "1.8.1", "0123456789abcdef", [:mix], [], "hexpm", "fedcba9876543210"},
}
`,
    type: 'hex',
    packages: [['phoenix', '1.8.1']],
    ignored: 1,
  },
  {
    name: 'rebar.lock',
    text: `{"1.2.0",
[{<<"cowboy">>,{pkg,<<"cowboy">>,<<"2.14.1">>},0},
 {<<"forked">>,{git,"${repository}",{ref,"${commit}"}},0}]}.
`,
    type: 'hex',
    packages: [['cowboy', '2.14.1']],
    ignored: 1,
  },
  {
    name: 'Package.resolved',
    text: JSON.stringify({
      version: 3,
      pins: [
        { location: 'https://github.com/acme/branch.git', state: { branch: 'main' } },
        { location: 'https://github.com/apple/swift-nio.git', state: { version: '2.86.0' } },
        { location: 'https://canary@example.org/token.git', state: { version: '1.0.0' } },
        { location: repository, state: { version: '1.0.0' } },
      ].map((pin) => ({ ...pin, state: { ...pin.state, revision: commit } })),
    }),
    type: 'swift',
    packages: [['github.com/apple/swift-nio', '2.86.0']],
    ignored: 3,
  },
  {
    name: 'Podfile.lock',
    text: `PODS:
  - Alamofire (5.10.2)
  - Moya/Core (15.0.0):
    - Alamofire (~> 5.0)
COCOAPODS: 1.16.2
`,
    type: 'cocoapods',
    packages: [
      ['Alamofire', '5.10.2'],
      ['Moya/Core', '15.0.0'],
    ],
  },
  {
    name: 'packages.config',
    text: '<packages><package id="Newtonsoft.Json" version="13.0.4" /></packages>',
    type: 'nuget',
    packages: [['Newtonsoft.Json', '13.0.4']],
  },
  {
    name: 'packages.lock.json',
    text: JSON.stringify({
      version: 1,
      dependencies: {
        'net9.0': {
          'Newtonsoft.Json': { type: 'Direct', resolved: '13.0.4' },
          shop: { type: 'Project' },
        },
      },
    }),
    type: 'nuget',
    packages: [['Newtonsoft.Json', '13.0.4']],
    ignored: 1,
  },
  {
    name: 'paket.lock',
    text: `NUGET
  remote: https://api.nuget.org/v3/index.json
    FSharp.Core (9.0.300)
GITHUB
  remote: acme/shop
    src/shop.fs (${commit})
`,
    type: 'nuget',
    packages: [['FSharp.Core', '9.0.300']],
    ignored: 1,
  },
  ...['gradle.lockfile', 'buildscript-gradle.lockfile'].map((name) => ({
    name,
    text: 'com.google.guava:guava:33.5.0-jre=runtimeClasspath\nempty=annotationProcessor\n',
    type: 'maven',
    packages: [['com.google.guava:guava', '33.5.0-jre']] as Lockfile['packages'],
  })),
  {
    name: 'cabal.project.freeze',
    text: 'constraints: any.aeson ==2.2.3.0,\n             any.text ==2.1.3,\n             text +simdutf\n',
    type: 'hackage',
    packages: [
      ['aeson', '2.2.3.0'],
      ['text', '2.1.3'],
    ],
  },
  {
    name: 'stack.yaml.lock',
    text: `packages:
- completed:
    hackage: aeson-2.2.3.0@sha256:${commit}${commit.slice(0, 24)},6000
  original:
    hackage: aeson-2.2.3.0
`,
    type: 'hackage',
    packages: [['aeson', '2.2.3.0']],
  },
  {
    name: 'renv.lock',
    text: JSON.stringify({
      Packages: {
        dplyr: { Package: 'dplyr', Version: '1.1.4', Source: 'Repository', Repository: 'CRAN' },
      },
    }),
    type: 'cran',
    packages: [['dplyr', '1.1.4']],
  },
  {
    name: 'Manifest.toml',
    text: `julia_version = "1.12.0"
manifest_format = "2.0"
[[deps.DataFrames]]
git-tree-sha1 = "${commit}"
uuid = "a93c6f00-e57d-5684-b7b6-d8193f3e46c0"
version = "1.8.0"
`,
    type: 'julia',
    packages: [['DataFrames', '1.8.0']],
  },
  {
    name: 'conan.lock',
    text: JSON.stringify({
      version: '0.5',
      requires: ['zlib/1.3.1#0123%1.0'],
      build_requires: ['cmake/4.1.2#0123%1.0'],
    }),
    type: 'conan',
    packages: [
      ['cmake', '4.1.2', 'build-requires'],
      ['zlib', '1.3.1', 'requires'],
    ],
  },
];

function fixture(files: Record<string, string>): FakeProvider {
  return new FakeProvider({
    paths: { '/': Object.keys(files) },
    files: Object.fromEntries(Object.entries(files).map(([name, text]) => [`/${name}`, text])),
  });
}

async function read(provider: BaseProvider): Promise<Lockfile[]> {
  const found: Lockfile[] = [];
  await readLockfiles(await provider.listDir(provider.basePath), {
    provider,
    onLockfile: (lockfile) => found.push(lockfile),
  });
  return found;
}

test.each(samples)('reads $name as $type', async ({ name, text, ...lockfile }) => {
  const found = await read(fixture({ [name]: text }));

  expect(found).toStrictEqual([{ path: name, ...lockfile }]);
  expect(JSON.stringify(found)).not.toContain('canary');
});

test('has a sample for each file it selects', () => {
  const unread = lockfiles.filter((selector) =>
    samples.every(({ name }) =>
      typeof selector === 'string' ? selector !== name : !selector.test(name)
    )
  );

  expect(unread).toStrictEqual([]);
});

test('leaves the lockfiles of npm 7 and later to Daodan, and the one that npm ignores', async () => {
  const [{ text }] = samples;
  const later = '{"lockfileVersion":2,"packages":{},"dependencies":{"a":{"version":"1.0.0"}}}';

  expect(await read(fixture({ 'package-lock.json': later }))).toStrictEqual([]);
  expect(await read(fixture({ 'package-lock.json': '{' }))).toStrictEqual([]);
  expect(
    await read(fixture({ 'package-lock.json': text, 'npm-shrinkwrap.json': later }))
  ).toStrictEqual([]);
});

test('says which files it could not read, without their text, and reads the others', async () => {
  const depth = 100_000;
  const provider = fixture({
    'Cargo.lock': `[[package]\nname = "${repository}"`,
    'mix.lock': samples.find(({ name }) => name === 'mix.lock')!.text,
    'poetry.lock': '',
    'uv.lock': `a = ${'['.repeat(depth)}${']'.repeat(depth)}`, // It ends the WebAssembly module.
    'yarn.lock': '# yarn lockfile v1\n',
  });
  const open = provider.open.bind(provider);
  vi.spyOn(provider, 'open').mockImplementation((file, maxBytes) =>
    file === '/poetry.lock' ? Promise.resolve(null) : open(file, maxBytes)
  );
  const found = await read(provider);

  expect(found).toStrictEqual([
    { path: 'Cargo.lock', packages: [], reason: 'invalid' },
    { path: 'mix.lock', type: 'hex', packages: [['phoenix', '1.8.1']], ignored: 1 },
    { path: 'poetry.lock', packages: [], reason: 'unreadable' },
    { path: 'uv.lock', packages: [], reason: 'parser' },
    { path: 'yarn.lock', packages: [] },
  ]);
});

test('does not read a lockfile larger than its limit', async () => {
  const root = await fs.mkdtemp(path.join(os.tmpdir(), 'stack-analyser-lockfiles-'));
  try {
    await fs.writeFile(path.join(root, 'yarn.lock'), Buffer.alloc(MAX_LOCKFILE_BYTES + 1, '\n'));

    expect(await read(new FSProvider({ path: root }))).toStrictEqual([
      { path: 'yarn.lock', packages: [], reason: 'too-large' },
    ]);
  } finally {
    await fs.rm(root, { recursive: true, force: true });
  }
});

test('is part of an analysis that asks for it, and of no other', async () => {
  const provider = fixture({ 'yarn.lock': samples.find(({ name }) => name === 'yarn.lock')!.text });
  const open = vi.spyOn(provider, 'open');
  const found: Lockfile[] = [];

  await analyser({ provider });

  expect(open).not.toHaveBeenCalled();

  await analyser({ provider, onLockfile: (lockfile) => found.push(lockfile) });

  expect(found.map((lockfile) => lockfile.path)).toStrictEqual(['yarn.lock']);
});
