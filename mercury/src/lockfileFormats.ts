// The versions of each lockfile's format. OSV-SCALIBR does not say when it meets another one: it reads the file as if it
// were of a version that it knows.
import { parse as toml } from 'smol-toml';

import { isRecord } from './rules/spec/packageManifest.js';

interface Format {
  /** What a file says of its version. None for pnpm and Bun, whose readers have parsed the file already. */
  version?: (text: string) => unknown;
  /** The versions that are read here. A number is that version alone, and `'2'` is each `2.x` too. */
  known: (number | string)[];
  /** The tool takes a file without a version for an older one. */
  unsaid?: true;
}

const table = (value: unknown): Record<string, unknown> => (isRecord(value) ? value : {});
const json = (text: string): Record<string, unknown> => table(JSON.parse(text));

const npm: Format = {
  // `maxLockfileVersion` of lib/shrinkwrap.js, @npmcli/arborist 10.0.5. 4 adds what npm patched, which is not said here.
  version: (text) => json(text).lockfileVersion,
  known: [1, 2, 3, 4],
  unsaid: true,
};

/**
 * By the name of the file, with the rule that its own tool follows. The tool of a file that is not here has no rule. Yarn
 * is one: it writes an older `yarn.lock` again and reads any later one (`setupResolutions` of Project.ts, @yarnpkg/core,
 * in Yarn 4.17.1).
 */
const formats: Record<string, Format | undefined> = {
  'Cargo.lock': {
    // `into_resolve` of src/resolver/encode.rs, Cargo 0.102.0. 1 and 2 are the files without a version.
    version: (text) => toml(text).version,
    known: [3, 4],
    unsaid: true,
  },
  'Manifest.toml': {
    // `parse_manifest` of src/manifest.jl, Julia's Pkg at ef0e2036e00f. It goes on with a warning. It reads 1 too, the
    // files without a version, where SCALIBR finds no package: each is at the top, and not under `deps`.
    version: (text) => {
      const doc = toml(text);
      if ('manifest_format' in doc) return doc.manifest_format;
      const packages = Object.values(doc).filter((value) => Array.isArray(value));
      return packages.flat().some((row) => isRecord(row) && 'uuid' in row) ? '1' : undefined;
    },
    known: ['2'],
    unsaid: true,
  },
  'Package.resolved': {
    // `load` of Sources/PackageGraph/ResolvedPackagesStore.swift, SwiftPM at 899df27cf122. It reads 1 too, where SCALIBR
    // finds no package: they are under `object`.
    version: (text) => json(text).version,
    known: [2, 3],
  },
  'bun.lock': {
    // `Version` of src/install/lockfile/bun.lock.rs, Bun 1.5.0. They differ in a workspace's requests written twice (0)
    // and the hashes that Bun accepts (2), which are not read here, and in the overrides of one package (3).
    known: [0, 1, 2, 3],
  },
  'conan.lock': {
    // `Lockfile.deserialize` of conan/internal/model/lockfile.py, Conan 2.36.0 (0.5), and `GraphLockFile._loads` of
    // conans/model/graph_lock.py, Conan 1.66 (0.4).
    version: (text) => json(text).version,
    known: ['0.4', '0.5'],
    unsaid: true,
  },
  'npm-shrinkwrap.json': npm,
  'package-lock.json': npm,
  'packages.lock.json': {
    // `ReadLockFile` of PackagesLockFileFormat.cs, NuGet.Client at c818110d3e29. It reads 3 too, where SCALIBR finds no
    // package: each framework is at the top, and not under `dependencies`.
    version: (text) => json(text).version,
    known: [1, 2],
  },
  'pdm.lock': {
    // `PDMLock.compatibility` of pdm/project/lockfile/pdmlock.py, PDM 2.30.1: the same major version, and no later minor.
    version: (text) => table(toml(text).metadata).lock_version,
    known: ['4.0', '4.1', '4.2', '4.3', '4.4', '4.5', '4.6'],
  },
  'pnpm-lock.yaml': {
    // `isCompatibleLockfileVersion` of lib/read.js, @pnpm/lockfile.fs 1100.2.20, compares the major version. pnpm up to 8
    // wrote 5 and 6.
    known: ['5', '6', '9'],
  },
  'poetry.lock': {
    // `_READ_VERSION_RANGE` of poetry/packages/locker.py, Poetry 2.5.4.
    version: (text) => table(toml(text).metadata)['lock-version'],
    known: ['1', '2'],
  },
  'pylock.toml': {
    // «If a tool doesn't support a major version, it MUST raise an error»: the pylock.toml specification of PyPA, and
    // `_from_dict` of packaging/pylock.py, packaging 26.4.
    version: (text) => toml(text)['lock-version'],
    known: ['1'],
  },
  'rebar.lock': {
    // `SUPPORTED_CONFIG_VERSIONS` of rebar.hrl, rebar3 at db3bb9f63e67. It goes on with a warning. No parser of Erlang's
    // terms is here, and SCALIBR reads the file with expressions too.
    version: (text) => /^\s*\{\s*"([^"]*)"/.exec(text)?.[1],
    known: ['1.1.0', '1.2.0'],
    unsaid: true,
  },
  'uv.lock': {
    // `VERSION` of crates/uv-lock/src/lock/mod.rs, uv 0.14.0. A later `revision` is compatible.
    version: (text) => toml(text).version,
    known: [1],
  },
};

const formatOf = (name: string): Format | undefined =>
  formats[name.startsWith('pylock.') ? 'pylock.toml' : name];

/** Whether a lockfile of this name is read at this version of its format. */
export function knowsVersion(name: string, version: unknown): boolean {
  const format = formatOf(name);
  if (!format) return true;
  if (typeof version !== 'string' && typeof version !== 'number')
    return version === undefined && format.unsaid === true;
  return format.known.some(
    (known) =>
      known === version || (typeof known === 'string' && `${version}.`.startsWith(`${known}.`))
  );
}

/** Throws for a version that is not read: a `RangeError` for one newer than all those that are. */
export function checkVersion(name: string, version: unknown): void {
  if (knowsVersion(name, version)) return;
  const newest = Math.max(...(formatOf(name)?.known ?? []).map(Number));
  throw Number(version) > newest ? new RangeError('newer lock') : new Error('unsupported lock');
}

/** `knowsVersion` of a whole text. One of pnpm or Bun passes: its reader has asked already. */
export function knowsFormat(name: string, text: string): boolean {
  const version = formatOf(name)?.version;
  if (!version) return true;
  try {
    return knowsVersion(name, version(text));
  } catch {
    return false; // Of a JSON file, SCALIBR can have read the first value alone.
  }
}
