import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';

import { expect, test, vi } from 'vitest';

import { analyser } from './analyser/index.js';
import { Inventory } from './inventory.js';
import {
  MAX_LOCKFILE_BYTES,
  MAX_MEMORY_BYTES,
  MAX_PIPFILE_BYTES,
  lockfiles,
  readLockfiles,
} from './lockfiles.js';
import { FakeProvider } from './provider/fake.js';
import { FSProvider } from './provider/fs.js';
import { wovenCargo } from './tests/helpers.js';

import type { BaseProvider } from './provider/base.js';
import type { Lockfile } from './types/index.js';

// The typings of Node do not declare it.
declare const WebAssembly: {
  instantiate: (code: object, imports: Record<string, Record<string, () => void>>) => object;
};

const commit = '0123456789abcdef0123456789abcdef01234567';
const repository = 'https://user:canary@example.org/forked.git';

// One lockfile of each kind, with what it gives. Where the kind can hold one, a package of a repository too: it is listed
// with its origin, or counted in `ignored` where the kind does not give one. Its address is never written.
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
    name: 'pnpm-lock.yaml', // Since pnpm 11, the packages that pnpm itself needs come first, in a document of their own.
    text: `---
lockfileVersion: '9.0'

importers:

  .:
    configDependencies: {}
    packageManagerDependencies:
      pnpm:
        specifier: 11.0.0
        version: 11.0.0

packages:

  pnpm@11.0.0:
    resolution: {integrity: sha512-A==}

snapshots:

  pnpm@11.0.0: {}

---
lockfileVersion: '9.0'

importers:

  .:
    devDependencies:
      vitest:
        specifier: ^3.0.0
        version: 3.2.4

packages:

  vitest@3.2.4:
    resolution: {integrity: sha512-A==}

snapshots:

  vitest@3.2.4: {}
`,
    type: 'npm',
    packages: [['vitest', '3.2.4', 'dev']],
  },
  {
    name: 'pnpm-lock.yaml', // The address of a package can have a query.
    text: `lockfileVersion: '9.0'

importers:

  .:
    dependencies:
      ms:
        specifier: ^2.1.0
        version: 2.1.3

packages:

  ms@2.1.3:
    resolution: {integrity: sha512-A==, tarball: https://npm.example.org/ms/-/ms-2.1.3.tgz?id=1}

snapshots:

  ms@2.1.3: {}
`,
    type: 'npm',
    packages: [['ms', '2.1.3', 'prod']],
  },
  {
    name: 'pnpm-lock.yaml', // pnpm 8 writes after a package those it was resolved with. YAML breaks a long key off.
    text: `lockfileVersion: '6.0'

dependencies:
  '@tanstack/react-query-devtools':
    specifier: ^4.29.0
    version: 4.29.0(@tanstack/react-query@4.29.0)(react@18.2.0)
  next:
    specifier: ^13.4.1
    version: 13.4.1(@babel/core@7.21.8)(react@18.2.0)

packages:

  /@babel/core@7.21.8:
    resolution: {integrity: sha512-A==}
    dev: true

  /@tanstack/react-query-devtools@4.29.0(@tanstack/react-query@4.29.0)(react@18.2.0):
    resolution: {integrity: sha512-A==}
    dev: false

  /jest@29.7.0(@types/node@20.1.0)(ts-node@10.9.1(@types/node@20.1.0)):
    resolution: {integrity: sha512-A==}
    dev: true

  /next@13.4.1(@babel/core@7.21.8)(react@18.2.0):
    resolution: {integrity: sha512-A==}
    dev: false

  ? /ts-node@10.9.1(@types/node@20.1.0)(${Array.from({ length: 100 }, (_, index) => `@swc/core@1.3.${index}`).join(')(')})
  : resolution: {integrity: sha512-A==}
    dev: true
`,
    type: 'npm',
    packages: [
      ['@babel/core', '7.21.8', 'dev'],
      ['@tanstack/react-query-devtools', '4.29.0', 'prod'],
      ['jest', '29.7.0', 'dev'],
      ['next', '13.4.1', 'prod'],
      ['ts-node', '10.9.1', 'dev'],
    ],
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
    ignored: 1,
  },
  {
    // The project itself is in it, as a package. SCALIBR takes the extras of the last package for its own: no group.
    // Daodan reads where the packages of this one and of poetry.lock come from by itself.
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
    extraComplete: [true],
    packages: [
      ['forked', '1.0.0'],
      ['requests', '2.32.5'],
    ],
  },
  {
    name: 'poetry.lock',
    text: `[[package]]
name = "forked"
version = "1.0.0"
optional = false
groups = ["main"]
[package.source]
type = "git"
url = "${repository}"
reference = "main"
resolved_reference = "${commit}"
[[package]]
name = "local"
version = "1.2.0"
optional = false
groups = ["main"]
[package.source]
type = "directory"
url = "../local"
[[package]]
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
[metadata]
lock-version = "2.1"
`,
    type: 'pypi',
    packages: [
      ['forked', '1.0.0', 'prod'],
      ['psycopg', '3.2.9', 'optional'],
      ['pytest', '8.4.2', 'dev'],
      ['requests', '2.32.5', 'dev', 'prod'],
    ],
  },
  {
    name: 'poetry.lock', // A folder on one system and the release of a registry on the others.
    text: `[[package]]
name = "shared"
version = "1.2.0"
optional = false
groups = ["main"]
markers = "sys_platform == 'linux'"
[package.source]
type = "directory"
url = "../shared"
[[package]]
name = "shared"
version = "1.2.0"
optional = false
groups = ["main"]
markers = "sys_platform != 'linux'"
[metadata]
lock-version = "2.1"
`,
    type: 'pypi',
    packages: [['shared', '1.2.0', 'prod']],
  },
  {
    name: 'poetry.lock', // Before Poetry 1.5.
    text: `[[package]]
name = "pytest"
version = "7.4.0"
category = "dev"
optional = false
[[package]]
name = "requests"
version = "2.31.0"
category = "main"
optional = false
[[package]]
name = "rich"
version = "13.4.2"
category = "main"
optional = true
[metadata]
lock-version = "2.0"
`,
    type: 'pypi',
    packages: [
      ['pytest', '7.4.0', 'dev'],
      ['requests', '2.31.0', 'prod'],
      ['rich', '13.4.2', 'optional'],
    ],
  },
  {
    name: 'pdm.lock',
    // `lint` can be an extra or a group for development: only pyproject.toml says which.
    text: `[metadata]
lock_version = "4.5.0"
[[package]]
name = "forked"
version = "1.0.0"
git = "${repository}"
revision = "${commit}"
groups = ["default"]
[[package]]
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
      ['forked', '1.0.0', 'prod'],
      ['local', '1.0.0', 'prod'],
      ['pytest', '8.4.2', 'dev'],
      ['requests', '2.32.5', 'dev', 'prod'],
      ['ruff', '0.14.0'],
    ],
    origins: {
      '': ['pytest', 'requests', 'ruff'],
      'file:': ['local'],
      'https://example.org': ['forked'],
    },
  },
  {
    name: 'Pipfile.lock',
    // A package without an index comes from the first source. One of a repository has no version.
    text: JSON.stringify({
      _meta: {
        sources: [
          { name: 'pypi', url: 'https://pypi.org/simple' },
          { name: 'acme', url: 'https://user:canary@pypi.example.org/simple' },
        ],
      },
      default: {
        forked: { git: repository, ref: commit },
        private: { index: 'acme', version: '==1.0.0' },
        requests: { index: 'pypi', version: '==2.32.5' },
      },
      develop: { pytest: { version: '==8.4.2' }, requests: { version: '==2.32.5' } },
    }),
    type: 'pypi',
    packages: [
      ['private', '1.0.0', 'prod'],
      ['pytest', '8.4.2', 'dev'],
      ['requests', '2.32.5', 'dev', 'prod'],
    ],
    origins: {
      'https://example.org': ['forked'],
      'https://pypi.example.org': ['private'],
      'https://pypi.org': ['pytest', 'requests'],
    },
  },
  {
    name: 'Pipfile.lock', // Without a release, it still says where its packages come from.
    text: JSON.stringify({ default: { forked: { git: repository, ref: commit } }, develop: {} }),
    type: 'pypi',
    packages: [],
    origins: { 'https://example.org': ['forked'] },
  },
  {
    name: 'pylock.toml',
    text: `lock-version = "1.0"
[[packages]]
name = "forked"
vcs = { type = "git", url = "${repository}", commit-id = "${commit}" }
`,
    type: 'pypi',
    packages: [],
    origins: { 'https://example.org': ['forked'] },
    ignored: 1,
  },
  {
    name: 'Cargo.lock',
    text: '[[package]]\nname = "app"\nversion = "0.1.0"\n',
    type: 'cargo',
    packages: [],
    origins: { 'file:': ['app'] },
  },
  ...['pylock.toml', 'pylock.dev.toml'].map((name) => ({
    name,
    text: `lock-version = "1.0"
[[packages]]
name = "archived"
version = "1.0.0"
archive = { url = "https://canary@files.example.org/archived.zip" }
[[packages]]
name = "forked"
vcs = { type = "git", url = "${repository}", commit-id = "${commit}" }
[[packages]]
name = "local"
directory = { path = "../local" }
[[packages]]
name = "private"
version = "1.0.0"
index = "https://user:canary@pypi.example.org/simple"
[[packages]]
name = "requests"
version = "2.32.5"
wheels = [{ url = "https://files.pythonhosted.org/packages/requests-2.32.5-py3-none-any.whl" }]
`,
    type: 'pypi',
    packages: [
      ['archived', '1.0.0'],
      ['private', '1.0.0'],
      ['requests', '2.32.5'],
    ] as Lockfile['packages'],
    origins: {
      'file:': ['local'],
      'https://example.org': ['forked'],
      'https://files.example.org': ['archived'],
      'https://files.pythonhosted.org': ['requests'],
      'https://pypi.example.org': ['private'],
    },
    ignored: 1,
  })),
  {
    name: 'Cargo.lock', // The packages of the workspace, and those of a folder, have no `source`.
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
    packages: [
      ['forked', '1.0.0'],
      ['private', '1.0.0'],
      ['serde', '1.0.228'],
    ],
    origins: {
      'file:': ['app'],
      'https://example.org': ['forked', 'private'],
      'https://index.crates.io': ['serde'],
    },
  },
  {
    name: 'Cargo.lock', // `[replace]` leaves the row of the crate it takes out beside that of the one Cargo builds.
    text: `version = 4
[[package]]
name = "app"
version = "0.1.0"
dependencies = [
 "forked 1.0.0 (registry+https://github.com/rust-lang/crates.io-index)",
 "widget 1.5.0 (registry+https://github.com/rust-lang/crates.io-index)",
]
[[package]]
name = "forked"
version = "1.0.0"
source = "git+${repository}#${commit}"
[[package]]
name = "forked"
version = "1.0.0"
source = "registry+https://github.com/rust-lang/crates.io-index"
replace = "forked 1.0.0 (git+${repository})"
[[package]]
name = "serde"
version = "1.0.228"
source = "registry+https://github.com/rust-lang/crates.io-index"
[[package]]
name = "widget"
version = "1.5.0"
dependencies = ["serde"]
[[package]]
name = "widget"
version = "1.5.0"
source = "registry+https://github.com/rust-lang/crates.io-index"
replace = "widget 1.5.0"
`,
    type: 'cargo',
    packages: [
      ['forked', '1.0.0'],
      ['serde', '1.0.228'],
    ],
    roots: [
      [0, 'cargo:app'],
      [1, 'cargo:widget'],
    ],
    origins: {
      'file:': ['app', 'widget'],
      'https://example.org': ['forked'],
      'https://index.crates.io': ['serde'],
    },
  },
  {
    name: 'Cargo.lock', // Without `replace` both are built: another crate takes the published one.
    text: `[[package]]
name = "widget"
version = "1.5.0"
[[package]]
name = "widget"
version = "1.5.0"
source = "registry+https://github.com/rust-lang/crates.io-index"
`,
    type: 'cargo',
    partial: true,
    packages: [['widget', '1.5.0']],
    origins: { 'file:': ['widget'], 'https://index.crates.io': ['widget'] },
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
        { location: 'https://example.org/query.git?token=canary', state: { version: '1.0.0' } },
        { location: '/Users/canary/local', state: { version: '1.0.0' } },
        { location: repository, state: { version: '1.0.0' } },
      ].map((pin) => ({ ...pin, state: { ...pin.state, revision: commit } })),
    }),
    type: 'swift',
    packages: [['github.com/apple/swift-nio', '2.86.0']],
    ignored: 5,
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
  // Some editors put a byte order mark first.
  expect(await read(fixture({ [name]: `\uFEFF${text}` }))).toStrictEqual(found);
});

test('has a sample for each file it selects', () => {
  const unread = lockfiles.filter((selector) =>
    samples.every(({ name }) =>
      typeof selector === 'string' ? selector !== name : !selector.test(name)
    )
  );

  expect(unread).toStrictEqual([]);
});

test('leaves the lockfiles of npm 7 and later to Daodan, and the choice between two files of npm', async () => {
  const [{ text }] = samples;
  const later = '{"lockfileVersion":2,"packages":{},"dependencies":{"a":{"version":"1.0.0"}}}';

  expect(await read(fixture({ 'package-lock.json': later }))).toStrictEqual([]);
  expect(await read(fixture({ 'package-lock.json': '{' }))).toStrictEqual([]);

  const both = async (shrinkwrap: string): Promise<string[]> => {
    const found = await read(
      fixture({ 'package-lock.json': text, 'npm-shrinkwrap.json': shrinkwrap })
    );
    return found.map((lockfile) => lockfile.path).sort();
  };

  expect(await both(later)).toStrictEqual(['package-lock.json']);
  expect(await both(text)).toStrictEqual(['npm-shrinkwrap.json', 'package-lock.json']);
});

test("takes what Mercury's own readers refuse, and nothing that they read", async () => {
  const six = "lockfileVersion: '6.0'\npackages:\n  /ms@2.1.3: { resolution: {}, dev: false }\n";
  const nine = "lockfileVersion: '9.0'\nimporters: {}\n";
  const provider = fixture({
    'package-lock.json': samples[0].text,
    'pnpm-lock.yaml': six,
    'yarn.lock': '# yarn lockfile v1\n',
  });
  const inventory = new Inventory();
  const found: Lockfile[] = [];
  await analyser({ inventory, provider, onLockfile: (lockfile) => found.push(lockfile) });

  expect(found.map((lockfile) => lockfile.path)).toStrictEqual([
    'package-lock.json',
    'pnpm-lock.yaml',
  ]);
  expect(found[1].packages).toStrictEqual([['ms', '2.1.3', 'prod']]);
  expect(inventory.readerGaps).toStrictEqual([]);

  for (const [text, gaps] of [
    [nine, []],
    ['a: [', [{ path: 'pnpm-lock.yaml', reason: 'invalid-or-unsupported' }]],
  ] as const) {
    const other = new Inventory();
    const onLockfile = vi.fn();
    await analyser({ inventory: other, provider: fixture({ 'pnpm-lock.yaml': text }), onLockfile });

    expect(onLockfile).not.toHaveBeenCalled();
    expect(other.readerGaps).toStrictEqual(gaps);
  }
});

/** The inventory of an analysis, as the command line makes it. A name with a slash is a file of a folder. */
async function analyse(files: Record<string, string>): Promise<Inventory> {
  const folders = new Map<string, string[]>([['/', []]]);
  for (const file of Object.keys(files)) {
    const [folder, name] = file.includes('/') ? file.split('/') : ['', file];
    if (folder && !folders.has(`/${folder}`)) folders.get('/')?.push(`${folder}/`);
    folders.set(`/${folder}`, [...(folders.get(`/${folder}`) ?? []), name]);
  }
  const provider = new FakeProvider({
    paths: Object.fromEntries(folders),
    files: Object.fromEntries(Object.entries(files).map(([name, text]) => [`/${name}`, text])),
  });
  const inventory = new Inventory();
  await analyser({ inventory, provider, onLockfile: (lockfile) => inventory.add(lockfile) });
  return inventory;
}

/** What an analysis says of one lockfile: what OSV-SCALIBR gives, and the reasons of the gaps. */
async function analysed(name: string, text: string): Promise<[Omit<Lockfile, 'path'>[], string[]]> {
  const { lockfiles: found, readerGaps } = await analyse({ [name]: text });
  return [found.map(({ path: _, ...rest }) => rest), readerGaps.map((gap) => gap.reason)];
}

const npmSix = (dependencies?: object): string =>
  JSON.stringify({ name: 'shop', lockfileVersion: 1, dependencies });

test.each([
  {
    about: 'npm 6, with a package of a repository alone',
    name: 'package-lock.json',
    text: npmSix({
      forked: { version: `git+${repository}#${commit}`, from: `git+${repository}` },
    }),
    lockfile: { packages: [], ignored: 1 },
  },
  {
    about: 'npm 6, without dependencies',
    name: 'package-lock.json',
    text: npmSix(),
    lockfile: { packages: [] },
  },
  {
    about: 'pnpm 8, without dependencies',
    name: 'pnpm-lock.yaml',
    text: "lockfileVersion: '6.0'\n",
    lockfile: { packages: [] },
  },
  {
    about: 'npm 6, when it cannot be read',
    name: 'package-lock.json',
    text: npmSix(['forked']),
    lockfile: { packages: [], reason: 'invalid' },
  },
])('has no gap of Mercury for a lockfile of $about', async ({ name, text, lockfile }) => {
  expect(await analysed(name, text)).toStrictEqual([[lockfile], []]);
});

test('says that npm reads no lockfile of npm 6 beside the overrides of a project', async () => {
  const { lockfiles: found, readerGaps } = await analyse({
    'package.json': JSON.stringify({ dependencies: { ms: '^2' }, overrides: { ms: '2.1.3' } }),
    'package-lock.json': npmSix({ ms: { version: '2.1.3' } }),
  });

  // OSV-SCALIBR has read it before npm's own code is asked.
  expect(found.map(({ packages }) => packages)).toStrictEqual([[['ms', '2.1.3', 'prod']]]);
  expect(readerGaps).toStrictEqual([{ path: 'package-lock.json', reason: 'override-lock' }]);
});

const nine = `importers:
  .:
    dependencies:
      ms: { specifier: ^2.1.3, version: 2.1.3 }
packages:
  ms@2.1.3: { resolution: { integrity: sha512-AAAA } }
snapshots:
  ms@2.1.3: {}
`;

// OSV-SCALIBR reads a format after 9.0 as if it were that one, and would say `prod` of what pnpm 13 writes for development.
test.each([
  { about: 'pnpm 10.0', name: 'pnpm-lock.yaml', text: `lockfileVersion: '10.0'\n${nine}` },
  {
    about: 'pnpm 13.0',
    name: 'pnpm-lock.yaml',
    text: `{
\t"lockfileVersion": "13.0",
\t"projects": { ".": { "devDependencies": { "ms": "^2.1.3" } } },
\t"packages": { "ms@2.1.3": { "integrity": "sha512-AAAA" } },
}
`,
  },
  {
    about: 'bun.lock 4',
    name: 'bun.lock',
    text: '{"lockfileVersion":4,"packages":{"ms":["ms@2.1.3","",{},"sha512-AAAA"]}}',
  },
])('gives the releases of an unknown format ($about) beside its gap', async ({ name, text }) => {
  expect(await analysed(name, text)).toStrictEqual([
    [{ type: 'npm', packages: [['ms', '2.1.3']] }],
    ['newer-format'],
  ]);
});

// Each format that says its version, in a file with one release. `none` is a file without a version. The tool of the format
// refuses the unknown ones, or warns that it does not know them.
const formats: {
  name: string;
  release?: string;
  groups?: string[];
  line: (version: string) => string;
  text: (line: string) => string;
  known: string[];
  unknown: string[];
}[] = [
  {
    name: 'Cargo.lock',
    line: (version) => `version = ${version}\n`,
    text: (line) => `${line}[[package]]
name = "part"
version = "1.0.0"
source = "registry+https://github.com/rust-lang/crates.io-index"
`,
    known: ['none', '3', '4'],
    unknown: ['1', '5', '99'],
  },
  {
    name: 'Manifest.toml',
    line: (version) => `manifest_format = "${version}"\n`,
    text: (line) => `${line}[[deps.part]]
uuid = "add582a8-e3ab-11e8-2d5e-e98b27df1bc7"
version = "1.0.0"
`,
    known: ['2.0', '2.1'],
    unknown: ['1.0', '3.0'],
  },
  {
    name: 'Package.resolved',
    release: 'github.com/shop/part',
    line: (version) => `"version": ${version}, `,
    text: (line) => `{${line}"pins": [{"identity": "part",
"location": "https://github.com/shop/part.git", "state": {"version": "1.0.0"}}]}`,
    known: ['2', '3'],
    unknown: ['none', '4'],
  },
  {
    name: 'conan.lock',
    groups: ['requires'],
    line: (version) => `"version": "${version}", `,
    text: (line) => `{${line}"requires": ["part/1.0.0#aa%1"]}`,
    known: ['none', '0.4', '0.5'],
    unknown: ['0.3', '0.6'],
  },
  {
    name: 'packages.lock.json',
    line: (version) => `"version": ${version}, `,
    text: (line) =>
      `{${line}"dependencies": {"net8.0": {"part": {"type": "Direct", "resolved": "1.0.0"}}}}`,
    known: ['1', '2'],
    unknown: ['none', '99'],
  },
  {
    name: 'pdm.lock',
    groups: ['prod'],
    line: (version) => `lock_version = "${version}"\n`,
    text: (line) => `[metadata]
${line}[[package]]
name = "part"
version = "1.0.0"
groups = ["default"]
`,
    known: ['4.0', '4.4.2', '4.6.1'],
    unknown: ['none', '3.1', '4.7.0', '40.0'],
  },
  {
    name: 'poetry.lock',
    groups: ['prod'],
    line: (version) => `lock-version = "${version}"\n`,
    text: (line) => `[[package]]
name = "part"
version = "1.0.0"
groups = ["main"]

[metadata]
${line}`,
    known: ['1.1', '2.1', '2.9'],
    unknown: ['none', '3.0', '10.0'],
  },
  ...['pylock.toml', 'pylock.dev.toml'].map((name) => ({
    name,
    line: (version: string) => `lock-version = "${version}"\n`,
    text: (line: string) => `${line}[[packages]]
name = "part"
version = "1.0.0"
`,
    known: ['1.0', '1.1'],
    unknown: ['none', '2.0'],
  })),
  {
    name: 'rebar.lock',
    line: (version) => `{"${version}",\n`,
    text: (line) => `${line}[{<<"part">>,{pkg,<<"part">>,<<"1.0.0">>},0}]${line && '}'}.\n`,
    known: ['none', '1.1.0', '1.2.0'],
    unknown: ['1.3.0'],
  },
  {
    name: 'uv.lock',
    line: (version) => `version = ${version}\n`,
    text: (line) => `${line}revision = 9

[[package]]
name = "part"
version = "1.0.0"
source = { registry = "https://pypi.org/simple" }
`,
    known: ['1'],
    unknown: ['none', '2'],
  },
];

test.each(formats)(
  'reads the versions of $name that its tool reads, and names any other',
  async ({ name, release = 'part', groups = [], line, text, known, unknown }) => {
    const { lockfiles: found, readerGaps } = await analyse(
      Object.fromEntries(
        [...known, ...unknown].map((version) => [
          `${version}/${name}`,
          text(version === 'none' ? '' : line(version)),
        ])
      )
    );

    expect(Object.fromEntries(readerGaps.map((gap) => [gap.path, gap.reason]))).toStrictEqual(
      Object.fromEntries(unknown.map((version) => [`${version}/${name}`, 'invalid-or-unsupported']))
    );
    // The groups are those of a format that is known.
    expect(Object.fromEntries(found.map((lock) => [lock.path, lock.packages]))).toStrictEqual(
      Object.fromEntries([
        ...known.map((version) => [`${version}/${name}`, [[release, '1.0.0', ...groups]]]),
        ...unknown.map((version) => [`${version}/${name}`, [[release, '1.0.0']]]),
      ])
    );
  }
);

test('reads the versions of npm 7 and later that npm accepts, and names any other', async () => {
  const packages = { 'node_modules/ms': { version: '2.1.3' } };
  const { npmLocks, readerGaps } = await analyse({
    'a/package-lock.json': JSON.stringify({ packages }),
    'b/package-lock.json': JSON.stringify({ lockfileVersion: 2, packages }),
    'c/npm-shrinkwrap.json': JSON.stringify({ lockfileVersion: 4, packages }),
    'd/npm-shrinkwrap.json': JSON.stringify({ lockfileVersion: 5, packages }),
    'e/package-lock.json': JSON.stringify({ lockfileVersion: 30, packages }),
  });

  expect(npmLocks.map(({ nodes }) => nodes)).toStrictEqual(
    Array.from({ length: 5 }, () => [{ name: 'ms', version: '2.1.3', location: 'node_modules/ms' }])
  );
  expect(readerGaps).toStrictEqual([
    { path: 'd/npm-shrinkwrap.json', reason: 'invalid-or-unsupported' },
    { path: 'e/package-lock.json', reason: 'invalid-or-unsupported' },
  ]);
});

// Their tools read these. OSV-SCALIBR looks for the packages where another version writes them, and finds none.
test.each([
  {
    name: 'Manifest.toml',
    text: '[[part]]\nuuid = "add582a8-e3ab-11e8-2d5e-e98b27df1bc7"\nversion = "1.0.0"\n',
  },
  {
    name: 'Package.resolved',
    text: '{"object": {"pins": [{"package": "part", "state": {"version": "1.0.0"}}]}, "version": 1}',
  },
  {
    name: 'packages.lock.json',
    text: '{"version": 3, "net8.0": {"dependencies": {"part": {"resolved": "1.0.0"}}}}',
  },
])('names the version of a $name whose packages it does not find', async ({ name, text }) => {
  expect(await analysed(name, text)).toStrictEqual([
    [{ packages: [] }],
    ['invalid-or-unsupported'],
  ]);
});

test("asks no version of a Manifest.toml that is not one of Julia's", async () => {
  const text = '[package]\nname = "shop"\n\n[[bin]]\nname = "till"\n';

  expect(await analysed('Manifest.toml', text)).toStrictEqual([[{ packages: [] }], []]);
});

test('keeps of an unknown format where its packages come from, and no link between them', async () => {
  const text = `
[[package]]
name = "shop"
version = "0.1.0"
dependencies = ["part"]

[[package]]
name = "part"
version = "1.0.0"
source = "registry+https://user:canary@crates.example.org/index"
dependencies = ["leaf"]

[[package]]
name = "leaf"
version = "1.0.0"
source = "registry+https://github.com/rust-lang/crates.io-index"
`;
  const releases = {
    type: 'cargo',
    packages: [
      ['leaf', '1.0.0'],
      ['part', '1.0.0'],
    ],
    origins: {
      'https://crates.example.org': ['part'],
      'https://index.crates.io': ['leaf'],
      'file:': ['shop'],
    },
  };

  expect(await analysed('Cargo.lock', `version = 4\n${text}`)).toStrictEqual([
    [{ ...releases, edges: [[1, 0]], roots: [[1, 'cargo:shop']] }],
    [],
  ]);
  expect(await analysed('Cargo.lock', `version = 5\n${text}`)).toStrictEqual([
    [releases],
    ['invalid-or-unsupported'],
  ]);

  const branch = '{"version": 4, "pins": [{"identity": "part", "state": {"branch": "main"}}]}';

  expect(await analysed('Package.resolved', branch)).toStrictEqual([
    [{ packages: [], ignored: 1 }],
    ['invalid-or-unsupported'],
  ]);
});

const yarnClassic = (names: string[]): string => {
  const registry = 'https://registry.yarnpkg.com';
  const entries = names.map(
    (name) => `${name}@^1.0.0:\n  version "1.0.0"\n  resolved "${registry}/${name}.tgz"\n`
  );
  return ['# yarn lockfile v1\n', ...entries].join('\n');
};

const tooLarge = (file: string): Lockfile => ({ path: file, packages: [], reason: 'too-large' });

test('counts the links of a lockfile as its packages, and a smaller one still fits', async () => {
  // Each has 300 packages and 89,700 links. Two take 180,000 of the 200,000 rows.
  const { lockfiles: found } = await analyse({
    'one/Cargo.lock': wovenCargo(300),
    'three/Cargo.lock': wovenCargo(300),
    'two/Cargo.lock': wovenCargo(300),
    'web/Gemfile.lock': 'GEM\n  remote: https://rubygems.org/\n  specs:\n    rake (13.3.0)\n',
  });

  expect(found.map(({ packages, edges }) => [packages.length, edges?.length])).toStrictEqual([
    [300, 89_700],
    [300, 89_700],
    [0, undefined],
    [1, undefined],
  ]);
  expect(found[2]).toStrictEqual(tooLarge('two/Cargo.lock'));
}, 60_000);

test('gives one room to what every reader says, and reads once what has no place in it', async () => {
  // 3.3 MB each in the answer: the fourth is over 12 MiB.
  const names = Array.from({ length: 1600 }, (_, i) => String(i).padStart(1000, 'n'));
  const listed = (entry: (name: string) => string): string =>
    names.map((name) => entry(name)).join('');
  const npm = JSON.stringify({
    lockfileVersion: 3,
    packages: Object.fromEntries(
      names.map((name) => [`node_modules/${name}`, { version: '1.0.0' }])
    ),
  });
  const inventory = await analyse({
    'a/package-lock.json': npm,
    'aa/package-lock.json': npm,
    'b/pnpm-lock.yaml': `lockfileVersion: '9.0'
importers: {}
packages:
${listed((name) => `  ${name}@1.0.0: { resolution: { integrity: sha512-AAAA } }\n`)}
snapshots:
${listed((name) => `  ${name}@1.0.0: {}\n`)}`,
    'c/bun.lock': JSON.stringify({
      lockfileVersion: 1,
      workspaces: {},
      packages: Object.fromEntries(
        names.map((name) => [name, [`${name}@1.0.0`, '', {}, 'sha512-AAAA']])
      ),
    }),
    // npm has no name of more than 214 characters, and Yarn's reader asks it.
    'd/yarn.lock': yarnClassic(
      Array.from({ length: 8000 }, (_, i) => String(i).padStart(200, 'n'))
    ),
    'e/cabal.project.freeze': 'constraints: any.aeson ==2.2.3.0\n',
    'f/yarn.lock': yarnClassic(['ms']),
  });

  expect(inventory.npmLocks.map((lock) => [lock.path, lock.nodes.length])).toStrictEqual([
    ['a/package-lock.json', 1600],
    ['aa/package-lock.json', 1600],
  ]);
  expect(inventory.nodeLocks.map((lock) => [lock.path, lock.nodes.length])).toStrictEqual([
    ['b/pnpm-lock.yaml', 1600],
    ['f/yarn.lock', 1],
  ]);
  expect(inventory.lockfiles).toStrictEqual([
    tooLarge('c/bun.lock'),
    { path: 'e/cabal.project.freeze', type: 'hackage', packages: [['aeson', '2.2.3.0']] },
    tooLarge('d/yarn.lock'),
  ]);
  expect(inventory.readerGaps).toStrictEqual([]);
}, 60_000);

test('says which files it could not read, without their text, and reads the others', async () => {
  const depth = 100_000;
  const provider = fixture({
    'Cargo.lock': `[[package]\nname = "${repository}"`,
    'Pipfile.lock': '{}',
    'mix.lock': samples.find(({ name }) => name === 'mix.lock')!.text,
    'poetry.lock': '',
    'uv.lock': `a = ${'['.repeat(depth)}${']'.repeat(depth)}`, // It ends the WebAssembly module.
  });
  const open = provider.open.bind(provider);
  vi.spyOn(provider, 'open').mockImplementation((file, maxBytes) =>
    file === '/poetry.lock' ? Promise.resolve(null) : open(file, maxBytes)
  );
  const found = await read(provider);

  expect(found).toStrictEqual([
    { path: 'Cargo.lock', packages: [], reason: 'invalid' },
    { path: 'Pipfile.lock', packages: [] },
    { path: 'mix.lock', type: 'hex', packages: [['phoenix', '1.8.1']], ignored: 1 },
    { path: 'poetry.lock', packages: [], reason: 'unreadable' },
    { path: 'uv.lock', packages: [], reason: 'parser' },
  ]);
});

test('stops a reader that takes too much memory, and reads the next lockfile', async () => {
  const instantiate = vi.spyOn(WebAssembly, 'instantiate');
  try {
    const found = await read(
      fixture({
        'pdm.lock': `${'a.'.repeat(20_000)}a = 1`, // Without a limit, 4 GiB and most of a minute.
        'renv.lock': samples.find(({ name }) => name === 'renv.lock')!.text,
      })
    );

    expect(found).toStrictEqual([
      { path: 'pdm.lock', packages: [], reason: 'parser' },
      { path: 'renv.lock', type: 'cran', packages: [['dplyr', '1.1.4']] },
    ]);

    // How far the reader went, which its module keeps. The time would be the machine's: a busy one takes twice as long.
    const stopped = (await instantiate.mock.results[0].value) as {
      exports: { memory: { buffer: ArrayBuffer } };
    };
    const taken = stopped.exports.memory.buffer.byteLength;

    expect(taken).toBeGreaterThan(MAX_MEMORY_BYTES);
    expect(taken).toBeLessThan(2 * MAX_MEMORY_BYTES);
  } finally {
    instantiate.mockRestore();
  }
}, 60_000);

test('gives each module functions of ours, and a large lockfile a module of its own', async () => {
  const large = fixture({ 'pdm.lock': `${'a.'.repeat(3000)}a = 1` }); // About 200 MiB.
  const small = fixture({ 'renv.lock': samples.find(({ name }) => name === 'renv.lock')!.text });
  await read(large);
  const instantiate = vi.spyOn(WebAssembly, 'instantiate');
  try {
    await read(small);
    await read(large);
    await read(small);
    await read(small);

    // One for the first two, and one for the last two.
    expect(instantiate).toHaveBeenCalledTimes(2);

    // Node 22 can crash when a module calls one of Node's own: benchmarks/node-wasi-crash.mjs.
    for (const [, imports] of instantiate.mock.calls) {
      const calls = Object.values(imports.wasi_snapshot_preview1);

      expect(calls).not.toHaveLength(0);
      expect(calls.filter((call) => call.toString().includes('[native code]'))).toStrictEqual([]);
    }
  } finally {
    instantiate.mockRestore();
  }
}, 60_000);

test('does not read a lockfile whose merge is not finished', async () => {
  // SCALIBR's reader of this format would list both sides.
  const merge = `GEM
  remote: https://rubygems.org/
  specs:
<<<<<<< HEAD
    rack (3.2.3)
=======
    rack (3.2.4)
>>>>>>> feature
`;

  expect(await read(fixture({ 'Gemfile.lock': merge }))).toStrictEqual([
    { path: 'Gemfile.lock', packages: [], reason: 'invalid' },
  ]);
});

test('does not read a lockfile larger than its limit', async () => {
  const root = await fs.mkdtemp(path.join(os.tmpdir(), 'stack-analyser-lockfiles-'));
  const lockfile = path.join(root, 'package-lock.json');
  const padding = '\n'.repeat(MAX_LOCKFILE_BYTES);
  try {
    await fs.writeFile(lockfile, `{"lockfileVersion":1}${padding}`);

    expect(await read(new FSProvider({ path: root }))).toStrictEqual([
      { path: 'package-lock.json', packages: [], reason: 'too-large' },
    ]);

    // Daodan reads this one by itself, with a limit of its own.
    await fs.writeFile(lockfile, `{"lockfileVersion":3,"packages":{}}${padding}`);

    expect(await read(new FSProvider({ path: root }))).toStrictEqual([]);

    await fs.rename(lockfile, path.join(root, 'uv.lock'));

    expect(await read(new FSProvider({ path: root }))).toStrictEqual([
      { path: 'uv.lock', packages: [], reason: 'too-large' },
    ]);

    // The reader of this one is the slowest, so its limit is lower.
    await fs.rm(path.join(root, 'uv.lock'));
    await fs.writeFile(path.join(root, 'Pipfile.lock'), `{}${'\n'.repeat(MAX_PIPFILE_BYTES)}`);

    expect(await read(new FSProvider({ path: root }))).toStrictEqual([
      { path: 'Pipfile.lock', packages: [], reason: 'too-large' },
    ]);
  } finally {
    await fs.rm(root, { recursive: true, force: true });
  }
});

test('is part of an analysis that asks for it, and of no other', async () => {
  const provider = fixture({ 'renv.lock': samples.find(({ name }) => name === 'renv.lock')!.text });
  const open = vi.spyOn(provider, 'open');
  const found: Lockfile[] = [];

  await analyser({ provider });

  expect(open).not.toHaveBeenCalled();

  await analyser({ provider, onLockfile: (lockfile) => found.push(lockfile) });

  expect(found.map((lockfile) => lockfile.path)).toStrictEqual(['renv.lock']);
});

test('links uv and Cargo entries by index after sorting releases and excluding local packages', async () => {
  const cargo = `version = 4
[[package]]
name = "shop"
version = "1.0.0"
dependencies = ["web 1.0.0"]
[[package]]
name = "web"
version = "1.0.0"
source = "registry+https://github.com/rust-lang/crates.io-index"
dependencies = ["leaf"]
[[package]]
name = "leaf"
version = "1.0.0"
source = "registry+https://github.com/rust-lang/crates.io-index"
`;
  const uv = `version = 1
[[package]]
name = "shop"
version = "1"
source = { virtual = "." }
dependencies = [{ name = "web" }]
[package.dev-dependencies]
test = [{ name = "leaf" }]
[[package]]
name = "web"
version = "1"
source = { registry = "https://pypi.org/simple" }
dependencies = [{ name = "leaf" }]
[[package]]
name = "leaf"
version = "1"
source = { registry = "https://pypi.org/simple" }
`;

  expect(await read(fixture({ 'Cargo.lock': cargo }))).toMatchObject([
    { edges: [[1, 0]], roots: [[1, 'cargo:shop']] },
  ]);
  expect(await read(fixture({ 'uv.lock': uv }))).toMatchObject([
    {
      edges: [[1, 0]],
      roots: [
        [0, 'dev'],
        [1, 'prod'],
      ],
    },
  ]);
});

test('uv extras have separate targets, even when only development requests the extra', async () => {
  const uv = `version = 1
[[package]]
name = "shop"
version = "1"
source = { virtual = "." }
dependencies = [{ name = "api" }, { name = "win", marker = "sys_platform == 'win32'" }]
[package.dev-dependencies]
test = [{ name = "api", extra = ["trace"] }]
[[package]]
name = "api"
version = "1"
source = { registry = "https://pypi.org/simple" }
[package.optional-dependencies]
trace = [{ name = "log" }, { name = "win", marker = "sys_platform == 'win32'" }]
unused = [{ name = "missing" }]
[[package]]
name = "log"
version = "1"
source = { registry = "https://pypi.org/simple" }
[[package]]
name = "win"
version = "1"
source = { registry = "https://pypi.org/simple" }
`;
  const [lock] = await read(fixture({ 'uv.lock': uv }));

  expect(lock.packages).toHaveLength(3);
  expect(lock.roots).toStrictEqual([
    [0, 'dev'],
    [0, 'prod'],
    [3, 'dev'],
  ]);
  expect(lock.extraComplete).toStrictEqual([true, false]);
  expect(lock.edges).toStrictEqual([[3, 1]]);
  expect(lock.markers).toStrictEqual(["sys_platform == 'win32'"]);
  expect(lock.conditional).toStrictEqual([
    ['prod', 2, 0],
    [3, 2, 0],
  ]);
  expect(lock.partial).toBeUndefined();
});

test('uv keeps distinct conditions on a group and its extra without exposing addresses', async () => {
  const uv = `version = 1
[[package]]
name = "shop"
source = { virtual = "." }
[package.dev-dependencies]
test = [{ name = "api", extra = ["trace"], marker = "python_full_version >= '3.12'" }]
[[package]]
name = "api"
version = "1"
source = { registry = "https://pypi.org/simple" }
[package.optional-dependencies]
trace = [{ name = "log", marker = "sys_platform == 'https://reader:canary@example.org'" }]
[[package]]
name = "log"
version = "1"
source = { registry = "https://pypi.org/simple" }
`;
  const [lock] = await read(fixture({ 'uv.lock': uv }));

  expect(lock.markers).toStrictEqual(["python_full_version >= '3.12'", '']);
  expect(lock.conditional).toStrictEqual([
    ['dev', 0, 0],
    ['dev', 2, 0],
    [2, 1, 1],
  ]);
  expect(JSON.stringify(lock)).not.toContain('canary');
});

test('a dependency between local members leaves the external graph complete', async () => {
  const cargo = `version = 4
[[package]]
name = "shop"
version = "1.0.0"
dependencies = ["local"]
[[package]]
name = "local"
version = "1.0.0"
dependencies = ["runner"]
[[package]]
name = "runner"
version = "1.0.0"
source = "registry+https://github.com/rust-lang/crates.io-index"
`;
  const uv = `version = 1
[manifest]
members = ["shop", "local"]
[[package]]
name = "shop"
version = "1"
source = { virtual = "." }
dependencies = [{ name = "local" }]
[[package]]
name = "local"
version = "1"
source = { editable = "local" }
[package.dev-dependencies]
test = [{ name = "runner" }]
[[package]]
name = "runner"
version = "1"
source = { registry = "https://pypi.org/simple" }
`;

  const [crates] = await read(fixture({ 'Cargo.lock': cargo }));
  const [python] = await read(fixture({ 'uv.lock': uv }));

  expect(crates.roots).toStrictEqual([[0, 'cargo:local']]);
  expect(python.roots).toStrictEqual([[0, 'dev']]);
  expect(crates.partial).toBeUndefined();
  expect(python.partial).toBeUndefined();
});
