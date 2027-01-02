import { readFile } from 'node:fs/promises';
import path from 'node:path';
import { gunzipSync } from 'node:zlib';

import { portablePath } from './common/helpers.js';
import { knowsFormat } from './lockfileFormats.js';
import { gemGraph } from './rules/spec/ruby/lockfile.js';

import type { AnalyserOptions } from './analyser/index.js';
import type { ProviderFile } from './provider/base.js';
import type { Lockfile } from './types/index.js';
import type { FileSelector } from './types/rule.js';

const names = new Set([
  'Cargo.lock',
  'Gemfile.lock',
  'Manifest.toml',
  'Package.resolved',
  'Pipfile.lock',
  'Podfile.lock',
  'buildscript-gradle.lockfile',
  'bun.lock',
  'cabal.project.freeze',
  'composer.lock',
  'conan.lock',
  'gems.locked',
  'gradle.lockfile',
  'mix.lock',
  'npm-shrinkwrap.json',
  'package-lock.json',
  'packages.config',
  'packages.lock.json',
  'paket.lock',
  'pdm.lock',
  'pnpm-lock.yaml',
  'poetry.lock',
  'pubspec.lock',
  'pylock.toml',
  'rebar.lock',
  'renv.lock',
  'stack.yaml.lock',
  'uv.lock',
]);
const pylock = /^pylock\.[^.]+\.toml$/;

/** The lockfiles that OSV-SCALIBR (`scalibr/main.go`) reads. */
export const lockfiles: FileSelector[] = [...names, pylock];

/** Larger lockfiles are a gap. An ordinary one of this size takes from half a second to 45 seconds (`bun.lock`). */
export const MAX_LOCKFILE_BYTES = 4 * 1024 * 1024;

/** SCALIBR takes two minutes for 4 MiB of `Pipfile.lock`, and seven seconds for 1 MiB. */
export const MAX_PIPFILE_BYTES = 1024 * 1024;

/** What the WebAssembly module exports. */
interface Reader {
  memory: { buffer: ArrayBuffer };
  /** Where a question of this size goes: a file's name, then its text. */
  ask: (size: number) => number;
  /** Answer the question, given the size of the name in it. Returns the size of the answer. */
  read: (name: number) => number;
  answer: () => number;
}

type Found = Omit<Lockfile, 'path'>;

/** A package and the address or the folder that its lockfile takes it from. It can hold a credential. */
type Source = [name: string, address: string];

type Answer = { failed?: true; sources?: Source[] } & Omit<Found, 'origins' | 'reason'>;

type Call = (...given: unknown[]) => unknown;

// The typings of Node do not declare it.
declare const WebAssembly: {
  compile: (bytes: Uint8Array) => Promise<object>;
  instantiate: (code: object, imports: object) => Promise<{ exports: Reader }>;
};

let compiled: Promise<object> | undefined;
let running: Promise<Reader> | undefined;

/** An ordinary lockfile of 4 MiB takes less than half of it. One of 40 KB can be built to take all that a module can have. */
export const MAX_MEMORY_BYTES = 512 * 1024 * 1024;

/** Loaded on the first lockfile. The module gets no argument, variable, folder or connection. */
async function start(): Promise<Reader> {
  compiled ??= readFile(new URL('../scalibr/readers.wasm.gz', import.meta.url)).then((data) =>
    WebAssembly.compile(gunzipSync(data))
  );
  const { WASI } = await import('node:wasi');
  const wasi = new WASI({ version: 'preview1', args: [], env: {} });
  // Functions of ours, because Node 22 can crash in its own when a module calls them (benchmarks/node-wasi-crash.mjs).
  // And Go makes a call at each step of its garbage collection: the one place from which to stop a reader.
  const calls: Record<string, Call> = {};
  for (const [name, call] of Object.entries(wasi.wasiImport as Record<string, Call>)) {
    calls[name] = (...given) => {
      const { memory } = instance.exports;
      if (memory.buffer.byteLength > MAX_MEMORY_BYTES) throw new RangeError('Too much memory');
      return call(...given);
    };
  }
  const instance = await WebAssembly.instantiate(await compiled, { wasi_snapshot_preview1: calls });
  wasi.initialize(instance);
  return instance.exports;
}

/** The scheme and the host of an address, `file:` for a folder, and nothing where the lockfile says neither. */
function originOf(address: string): string {
  if (URL.canParse(address)) {
    const { protocol, host } = new URL(address);
    return host ? `${protocol.replace(/^git\+/, '')}//${host}` : 'file:';
  }
  // Git's `user@host:path`, also after `git+ssh://`.
  const git = /^(?:[^/@]+:\/\/)?[^/@]+@([^/:]+):/.exec(address);
  return git ? `ssh://${git[1]}` : address && 'file:';
}

/** The packages by origin. Only the origin of an address leaves this file. */
function byOrigin(sources: Source[]): Pick<Found, 'origins'> {
  const origins = new Map<string, Set<string>>();
  for (const [name, address] of sources) {
    const origin = originOf(address);
    origins.set(origin, (origins.get(origin) ?? new Set<string>()).add(name));
  }
  if ([...origins.keys()].every((origin) => origin === '')) return {};
  return {
    origins: Object.fromEntries([...origins].map(([origin, found]) => [origin, [...found]])),
  };
}

/** The key of a package in pnpm-lock.yaml 6 that says the packages it was resolved with: `/next@13.4.1(react@18.2.0)`. */
const peersKey = /^ {2}(?:\? )?\/[^(\n]*\(.*$/gm;

/** SCALIBR cuts the key at a `/` or a `@` among them, as in `(@babel/core@7.21.8)`, and drops the package. */
function withPlainPeers(key: string): string {
  const peers = key.indexOf('(');
  return key.slice(0, peers) + key.slice(peers).replaceAll(/[/@]/g, '+');
}

/** Where a package of pnpm-lock.yaml comes from. The YAML parser of SCALIBR refuses a file with a `?` in the address. */
const queriedSource = /^ {4}resolution: \{.*\?.*$/gm;

/**
 * The document of pnpm-lock.yaml that is about the project. pnpm 11 puts itself and the packages of its configuration in
 * one before it. The rules are pnpm's: `extractMainDocument` and `envOnlyDocument` of `@pnpm/lockfile.fs`.
 */
function projectDocument(text: string): string {
  const lock = text
    .replaceAll('\r\n', '\n')
    .replaceAll(peersKey, withPlainPeers)
    .replaceAll(queriedSource, (line) => line.replaceAll('?', '+'));
  if (!lock.startsWith('---\n')) return lock;
  const end = lock.indexOf('\n---\n', 4);
  if (end > 0) return lock.slice(end + 5);
  return lock.includes('\n  .:\n    configDependencies:') ? '' : lock;
}

/** One sandbox for the official Go manifest parser and the lockfile readers. */
export async function readWasm(file: string, text: string): Promise<unknown> {
  try {
    running ??= start();
    const { memory, ask, read, answer } = await running;
    const name = Buffer.from(file);
    const question = Buffer.concat([name, Buffer.from(text)]);
    const at = ask(question.length); // It can grow the memory, which replaces the buffer.
    new Uint8Array(memory.buffer, at, question.length).set(question);
    const size = read(name.length);
    const json = Buffer.from(memory.buffer, answer(), size).toString();
    // The memory of a module never shrinks. What a large lockfile took must not count for the next one.
    if (memory.buffer.byteLength > MAX_MEMORY_BYTES / 8) running = undefined;
    return JSON.parse(json) as unknown;
  } catch (err) {
    // A file that exhausted the module's memory must not prevent the next one from being read.
    running = undefined;
    throw err;
  }
}

async function extract(file: string, text: string): Promise<Found> {
  // A merge left halfway. The formats without a grammar of their own would list both sides, and the marks as packages.
  if (/^<{7} /m.test(text)) return { packages: [], reason: 'invalid' };
  try {
    const lock = file === 'pnpm-lock.yaml' ? projectDocument(text) : text;
    const { failed, sources = [], ...rest } = (await readWasm(file, lock)) as Answer;
    const found = { ...rest, ...byOrigin(sources) };
    if (!failed && (file === 'Gemfile.lock' || file === 'gems.locked')) gemGraph(text, found);
    return failed ? { ...found, reason: 'invalid' } : found;
  } catch {
    return { packages: [], reason: 'parser' };
  }
}

/**
 * What is sure of a file whose format no reader knows. SCALIBR says `prod` of whatever it finds no mark on, and the links
 * can be written in another way.
 */
function releasesOf({ type, packages, origins, ignored }: Found): Found {
  return {
    ...(type && { type }),
    packages: packages.map(([name, version]) => [name, version]),
    ...(origins && { origins }),
    ...(ignored !== undefined && { ignored }),
  };
}

/** npm 7 and later also write where each package is installed. Daodan reads those lockfiles by themselves. */
function hasPlaces(text: string): boolean {
  try {
    const lock: unknown = JSON.parse(text);
    return typeof lock === 'object' && lock !== null && 'packages' in lock;
  } catch {
    return true; // The same reader reports a lockfile that is not JSON.
  }
}

/**
 * The exact releases that the lockfiles of a folder record, with the groups that need them. Mercury's own readers
 * (`inventory.ts`) come first: these take what they do not know, such as pnpm 8 and npm 6.
 */
export async function readLockfiles(
  files: ProviderFile[],
  { inventory, provider, onLockfile }: AnalyserOptions
): Promise<void> {
  if (!onLockfile) return;
  const shrinkwrap = files.some(({ name }) => name === 'npm-shrinkwrap.json');
  for (const { type, name, fp } of files) {
    if (type !== 'file' || !(names.has(name) || pylock.test(name))) continue;
    if (shrinkwrap && name === 'package-lock.json') continue; // npm ignores it.
    const file = portablePath(path.relative(provider.basePath, fp));
    if (inventory?.has(file)) continue;
    const stat = await provider.stat(fp);
    const limit = name === 'Pipfile.lock' ? MAX_PIPFILE_BYTES : MAX_LOCKFILE_BYTES;
    const large = (stat?.size ?? 0) > limit;
    const npm = name === 'npm-shrinkwrap.json' || name === 'package-lock.json';
    // npm's is opened whatever its size, to tell who reads it. Some editors put a byte order mark first.
    const raw = large && !npm ? null : await provider.open(fp);
    const text = raw?.replace(/^\uFEFF/, '');
    if (npm && text !== undefined && hasPlaces(text)) continue;
    const found: Found =
      large || text === undefined
        ? { packages: [], reason: large ? 'too-large' : 'unreadable' }
        : await extract(name, text);
    // A file that Mercury refused has its gap already, and keeps it: no reader knows its format.
    const refused = inventory?.readerGaps.some((gap) => gap.path === file);
    if (refused && found.reason) continue;
    const unknown = !found.reason && text !== undefined && !knowsFormat(name, text);
    if (unknown) inventory?.readerGaps.push({ path: file, reason: 'invalid-or-unsupported' });
    onLockfile({ path: file, ...(refused || unknown ? releasesOf(found) : found) });
  }
}
