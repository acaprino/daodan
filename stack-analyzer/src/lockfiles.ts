import { readFile } from 'node:fs/promises';
import path from 'node:path';
import { gunzipSync } from 'node:zlib';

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

/** The lockfiles that OSV-SCALIBR reads (`scalibr/main.go`). */
export const lockfiles: FileSelector[] = [...names, pylock];

/** Larger lockfiles are a gap. SCALIBR takes about a minute for 4 MiB of `bun.lock`, and seconds for the others. */
export const MAX_LOCKFILE_BYTES = 4 * 1024 * 1024;

/** What the WebAssembly module exports. */
interface Reader {
  memory: { buffer: ArrayBuffer };
  /** Where a question of this size goes: a file's name, then its text. */
  ask: (size: number) => number;
  /** Answer the question, given the size of the name in it. Returns the size of the answer. */
  read: (name: number) => number;
  answer: () => number;
}

type Answer = Omit<Lockfile, 'path' | 'reason'> & { failed?: true };

// The typings of Node do not declare it.
declare const WebAssembly: {
  compile: (bytes: Uint8Array) => Promise<object>;
  instantiate: (module: object, imports: object) => Promise<{ exports: Reader }>;
};

let compiled: Promise<object> | undefined;
let running: Promise<Reader> | undefined;

/** Loaded on the first lockfile. The module gets no argument, variable, folder or connection. */
async function start(): Promise<Reader> {
  compiled ??= readFile(new URL('../scalibr/readers.wasm.gz', import.meta.url)).then((data) =>
    WebAssembly.compile(gunzipSync(data))
  );
  const { WASI } = await import('node:wasi');
  const wasi = new WASI({ version: 'preview1', args: [], env: {} });
  const instance = await WebAssembly.instantiate(await compiled, wasi.getImportObject());
  wasi.initialize(instance);
  return instance.exports;
}

async function extract(file: string, text: string): Promise<Omit<Lockfile, 'path'>> {
  try {
    running ??= start();
    const { memory, ask, read, answer } = await running;
    const name = Buffer.from(file);
    const question = Buffer.concat([name, Buffer.from(text)]);
    const at = ask(question.length); // It can grow the memory, which replaces the buffer.
    new Uint8Array(memory.buffer, at, question.length).set(question);
    const size = read(name.length);
    const json = Buffer.from(memory.buffer, answer(), size).toString();
    const { failed, ...lockfile } = JSON.parse(json) as Answer;
    return failed ? { ...lockfile, reason: 'invalid' } : lockfile;
  } catch {
    // A file nested deep enough ends the module. The next lockfile gets a new one.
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
    const text = await provider.open(fp, MAX_LOCKFILE_BYTES);
    if (text === null) {
      const stat = await provider.stat(fp);
      const large = stat !== null && stat.size > MAX_LOCKFILE_BYTES;
      onLockfile({ path: file, packages: [], reason: large ? 'too-large' : 'unreadable' });
      continue;
    }
    if (['npm-shrinkwrap.json', 'package-lock.json'].includes(name) && hasPlaces(text)) continue;
    onLockfile({ path: file, ...(await extract(name, text)) });
  }
}
