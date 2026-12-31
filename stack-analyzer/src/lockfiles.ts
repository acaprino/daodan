import { readFile } from 'node:fs/promises';
import path from 'node:path';
import { gunzipSync } from 'node:zlib';

import { parseSyml } from '@yarnpkg/parsers';

import { portablePath } from './common/helpers.js';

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
  'yarn.lock',
]);
const pylock = /^pylock\.[^.]+\.toml$/;

/** The lockfiles that OSV-SCALIBR (`scalibr/main.go`) and, for yarn.lock, Yarn's own parser read. */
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
const MAX_MEMORY_BYTES = 512 * 1024 * 1024;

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

interface YarnEntry {
  version?: string;
  /** The address of the package, in Yarn 1. */
  resolved?: string;
  /** What Yarn 2 and later writes for it: `name@npm:1.0.0`, or an address after the name. */
  resolution?: string;
  linkType?: string;
}

/** The entries by what asks for them: `name@range`. */
type YarnLock = Record<string, undefined | YarnEntry>;

/** `name@what follows`. The name of a package can start with `@`. */
function split(text: string): [name: string, rest: string] {
  const at = text.indexOf('@', 1);
  return at === -1 ? [text, ''] : [text.slice(0, at), text.slice(at + 1)];
}

function berrySource(resolution: string): Source {
  const [name, reference] = split(resolution);
  if (!reference.startsWith('npm:')) return [name, reference];
  // Yarn writes the address of a release only where its registry does not use the common one.
  return [name, new URLSearchParams(reference.split('::')[1]).get('__archiveUrl') ?? ''];
}

function classicSource(request: string, resolved = ''): Source {
  let [name, range] = split(request);
  if (range.startsWith('npm:')) [name, range] = split(range.slice(4)); // The first name is the project's own.
  // An offline mirror writes the name of a file, which does not say where the package comes from.
  if (resolved.includes('://')) return [name, resolved];
  return [name, /[/:]/.test(range) ? range : ''];
}

/** yarn.lock through Yarn's own parser: SCALIBR's reader drops where each package comes from. */
function readYarn(text: string): Found {
  const { __metadata: berry, ...entries } = parseSyml(text) as YarnLock;
  const packages = new Map<string, [name: string, version: string]>();
  const sources: Source[] = [];
  const others = new Set<YarnEntry>(); // In Yarn 1, an entry comes once for each of its ranges.
  for (const [request, entry] of Object.entries(entries)) {
    // Yarn 1 without its first comment, from which the parser knows its form. Each entry is then a text.
    if (typeof entry === 'string') throw new TypeError('Not an entry');
    // A soft link is a package of the project. A patched package has an entry without its patch too.
    if (!entry || entry.linkType === 'soft' || entry.resolution?.includes('@patch:')) continue;
    const { version = '' } = entry;
    const source = berry
      ? berrySource(entry.resolution ?? '')
      : classicSource(request, entry.resolved);
    const [name] = source;
    const named = /^(?:@[^/:]+\/)?[^/:]+$/.test(name); // Yarn 1 can write an address in the place of a name.
    if (named) sources.push(source);
    if (!berry && source[1].startsWith('link:')) continue; // Yarn 1's form of a soft link.
    if (named && /^[^/:@]+$/.test(version)) {
      packages.set(`${name}@${version}`, [name, version]);
    } else {
      others.add(entry);
    }
  }
  return {
    ...(sources.length > 0 && { type: 'npm' }),
    packages: [...packages.values()],
    ...(others.size > 0 && { ignored: others.size }),
    ...byOrigin(sources),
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

async function extract(file: string, text: string): Promise<Found> {
  // A merge left halfway. The formats without a grammar of their own would list both sides, and the marks as packages.
  if (/^<{7} /m.test(text)) return { packages: [], reason: 'invalid' };
  if (file === 'yarn.lock') {
    try {
      return readYarn(text);
    } catch {
      return { packages: [], reason: 'invalid' };
    }
  }
  try {
    running ??= start();
    const { memory, ask, read, answer } = await running;
    const name = Buffer.from(file);
    const lock = file === 'pnpm-lock.yaml' ? projectDocument(text) : text;
    const question = Buffer.concat([name, Buffer.from(lock)]);
    const at = ask(question.length); // It can grow the memory, which replaces the buffer.
    new Uint8Array(memory.buffer, at, question.length).set(question);
    const size = read(name.length);
    const json = Buffer.from(memory.buffer, answer(), size).toString();
    const { failed, sources = [], ...rest } = JSON.parse(json) as Answer;
    // The memory of a module never shrinks. What a large lockfile took must not count for the next one.
    if (memory.buffer.byteLength > MAX_MEMORY_BYTES / 8) running = undefined;
    const found = { ...rest, ...byOrigin(sources) };
    return failed ? { ...found, reason: 'invalid' } : found;
  } catch {
    // A file nested deep enough, or that takes too much memory, ends the module. The next lockfile gets a new one.
    running = undefined;
    return { packages: [], reason: 'parser' };
  }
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

/** The exact releases that the lockfiles of a folder record, with the groups that need them. */
export async function readLockfiles(
  files: ProviderFile[],
  { provider, onLockfile }: AnalyserOptions
): Promise<void> {
  if (!onLockfile) return;
  const shrinkwrap = files.some(({ name }) => name === 'npm-shrinkwrap.json');
  for (const { type, name, fp } of files) {
    if (type !== 'file' || !(names.has(name) || pylock.test(name))) continue;
    if (shrinkwrap && name === 'package-lock.json') continue; // npm ignores it.
    const file = portablePath(path.relative(provider.basePath, fp));
    const stat = await provider.stat(fp);
    const limit = name === 'Pipfile.lock' ? MAX_PIPFILE_BYTES : MAX_LOCKFILE_BYTES;
    const large = (stat?.size ?? 0) > limit;
    const npm = name === 'npm-shrinkwrap.json' || name === 'package-lock.json';
    // npm's is opened whatever its size, to tell who reads it. Some editors put a byte order mark first.
    const raw = large && !npm ? null : await provider.open(fp);
    const text = raw?.replace(/^\uFEFF/, '');
    if (npm && text !== undefined && hasPlaces(text)) continue;
    if (large || text === undefined) {
      onLockfile({ path: file, packages: [], reason: large ? 'too-large' : 'unreadable' });
      continue;
    }
    onLockfile({ path: file, ...(await extract(name, text)) });
  }
}
