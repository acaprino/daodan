import nodePath from 'node:path';

import { parseSyml } from '@yarnpkg/parsers';
import { parse as toml } from 'smol-toml';
import { parse as yaml } from 'yaml';

import { append } from './common/helpers.js';
import { knowsFormat } from './lockfileFormats.js';
import { managersFor } from './managerFiles.js';
import { OlderFormat, nodeLocks, npmSelections, readLock } from './rules/spec/nodejs/lockfiles.js';
import { projectOverrides } from './rules/spec/nodejs/overrides.js';
import { isRecord, nodeManifest, projectPath, readText } from './rules/spec/packageManifest.js';

import type { BaseProvider, ProviderFile } from './provider/base.js';
import type { Lock, NpmLock, Reading } from './rules/spec/nodejs/lockfiles.js';
import type { Beside, Override, Rulings } from './rules/spec/nodejs/overrides.js';
import type { Lockfile } from './types/index.js';

/**
 * What all the lockfiles of an answer and the rules that change them can take together: the elements of their lists, and
 * 12 of the 16 MiB that Daodan accepts. It counts the rows again in the same way (`_check_size` of
 * `daodan/core/stack_analyser.py`), and refuses the whole answer over them.
 */
const LOCK_ROOM = { rows: 200_000, bytes: 12 * 1024 * 1024 };

const versions = new Map([
  ['.python-version', 'python'],
  ['.node-version', 'node'],
  ['.nvmrc', 'node'],
  ['.bun-version', 'bun'],
  ['.ruby-version', 'ruby'],
  ['.bazelversion', 'bazel'],
  ['.terraform-version', 'terraform'],
  ['.terragrunt-version', 'terragrunt'],
  ['rust-toolchain', 'rust'],
]);
const jsonFiles = new Set(['package.json', 'global.json', 'composer.json']);
const tomlFiles = new Set([
  'Cargo.toml',
  'pyproject.toml',
  'rust-toolchain.toml',
  'Pipfile',
  '.prototools',
]);
const table = (value: unknown): Record<string, unknown> => (isRecord(value) ? value : {});
/** The milliseconds that npm's code may take in one analysis. A lock of 20,000 packages needs half of them. */
const NPM_TIME = 60_000;
/** The text of all the overrides of an analysis. Each rule repeats the keys that contain it. */
const OVERRIDE_TEXT = 2 ** 20;
/** The lockfiles whose package manager has overrides. The graph of `bun.lockb` is not read. */
const managerOf = new Map<string, Beside['manager']>([
  ['package-lock.json', 'npm'],
  ['npm-shrinkwrap.json', 'npm'],
  ['pnpm-lock.yaml', 'pnpm'],
  ['yarn.lock', 'yarn'],
  ['bun.lock', 'bun'],
  ['bun.lockb', 'bun'],
]);
// Every value stays the text that the file holds, `1.10` too.
const settings = (text: string): unknown =>
  yaml(text, { schema: 'failsafe', logLevel: 'error', maxAliasCount: 100 });
const folderOf = (path: string): string => path.slice(0, path.lastIndexOf('/') + 1);
const aliases: Record<string, string> = {
  nodejs: 'node',
  golang: 'go',
  rustc: 'rust',
  cpython: 'python',
  jdk: 'java',
};

export class Inventory {
  managerFiles: { path: string; managers: string[] }[] = [];
  /** Those of OSV-SCALIBR, and the ones of any reader that did not fit. */
  lockfiles: Lockfile[] = [];
  nodeLocks: Lock[] = [];
  npmLocks: NpmLock[] = [];
  nodeOverrides: Override[] = [];
  toolchains: { path: string; tool: string; version: string }[] = [];
  readerGaps: { path: string; reason: string }[] = [];

  #room = { ...LOCK_ROOM };
  // A manifest can appear after the lock that needs it. No raw input is exported.
  #files = new Map<string, unknown>();
  #readings = new Map<string, Reading>();
  // The locks that are read at the end: Yarn's needs the manifests, and npm's only the ones with overrides.
  #later = new Map<string, (name: string) => Promise<null | string>>();

  /** Add a lockfile that OSV-SCALIBR read. */
  add(lockfile: Lockfile): void {
    this.#keep(lockfile, this.lockfiles);
  }

  /** Whether one of Mercury's own readers has read this lockfile, whether or not it fit. */
  has(path: string): boolean {
    return [this.nodeLocks, this.lockfiles].some((list) => list.some((lock) => lock.path === path));
  }

  async finish(): Promise<void> {
    const budget = { left: NPM_TIME };
    const locks = new Map<string, Beside[]>();
    for (const { path } of this.managerFiles) {
      const folder = folderOf(path);
      const manager = managerOf.get(path.slice(folder.length));
      if (!manager) continue;
      const open = this.#later.get(path);
      if (manager === 'yarn' && open) await this.#yarn(path, open);
      const rulings =
        manager === 'npm' && open
          ? await this.#npm(path, { open, budget })
          : this.#readings.get(path)?.rulings(this.#files);
      locks.set(folder, [...(locks.get(folder) ?? []), { path, manager, rulings }]);
    }
    let text = 0;
    for (const folder of new Set(
      [...this.#files.keys(), ...locks.keys()].map((path) => folderOf(path))
    )) {
      const found = projectOverrides(folder, {
        files: this.#files,
        locks: locks.get(folder) ?? [],
      });
      const size = found.rows.length > 0 ? JSON.stringify(found.rows).length : 0;
      if (text + size > OVERRIDE_TEXT || (size > 0 && !this.#fits({ rows: found.rows }))) {
        this.readerGaps.push({ path: found.rows[0].path, reason: 'override-too-large' });
        continue;
      }
      text += size;
      append(this.nodeOverrides, found.rows);
      append(this.readerGaps, found.gaps);
    }
    for (const cache of [this.#files, this.#readings, this.#later]) cache.clear();
  }

  async read(file: ProviderFile, provider: BaseProvider): Promise<void> {
    const path = projectPath(provider.basePath, file.fp);
    const managers = managersFor(path);
    if (managers.length === 0) return;
    this.managerFiles.push({ path, managers });
    const name = file.name;
    if (name === 'bun.lockb') {
      this.readerGaps.push({ path, reason: 'binary-lock' });
      return;
    }
    const runtime = versions.get(name);
    const npm = name === 'package-lock.json' || name === 'npm-shrinkwrap.json';
    const workspace = name === 'pnpm-workspace.yaml';
    if (
      !runtime &&
      !npm &&
      !workspace &&
      name !== '.tool-versions' &&
      !nodeLocks.includes(name) &&
      !jsonFiles.has(name) &&
      !tomlFiles.has(name) &&
      !managers.includes('mise') &&
      !managers.includes('pub')
    )
      return;
    if (name === 'pubspec.lock') return;

    const tool = (id: string, value: unknown): void => {
      if (
        typeof value !== 'string' ||
        value.length > 256 ||
        !value.trim() ||
        !/^[\w.-]+$/.test(id) ||
        // nvm names a long-term support line with a slash (`lts/*`, `lts/hydrogen`). No other version has one.
        !/^(?:lts\/)?[\w .+*|<>=^~,!()-]+$/.test(value)
      )
        return;
      this.toolchains.push({
        path,
        tool: Object.hasOwn(aliases, id) ? aliases[id] : id,
        version: value.trim(),
      });
    };
    try {
      const manifest = name === 'package.json' ? await nodeManifest(provider, file.fp) : undefined;
      const text =
        name === 'package.json'
          ? manifest === undefined
            ? null
            : ''
          : await readText(provider, file.fp);
      if (text === null) {
        this.readerGaps.push({ path, reason: 'unreadable' });
        return;
      }
      if (npm || name === 'yarn.lock') {
        this.#later.set(path, async (one) => {
          const fp = nodePath.join(nodePath.dirname(file.fp), one);
          return (await provider.stat(fp)) ? readText(provider, fp) : null;
        });
        if (npm && this.#keep(npmSelections(path, text), this.npmLocks) && !knowsFormat(name, text))
          this.readerGaps.push({ path, reason: 'invalid-or-unsupported' });
        return;
      }
      if (workspace) {
        this.#files.set(path, settings(text));
        return;
      }
      if (name === '.tool-versions') {
        // asdf reads whitespace-separated fields, in fallback order. Ignore comments and path: plugins.
        for (const line of text.split('\n')) {
          const [id, ...values] = line.split('#')[0].trim().split(/\s+/);
          for (const value of values) tool(id, value);
        }
        return;
      }
      if (nodeLocks.includes(name)) {
        this.#add(readLock(path, { text }));
        return;
      }
      if (runtime && !text.trimStart().startsWith('[')) {
        for (const line of text.split('\n')) tool(runtime, line.split('#')[0].trim());
        return;
      }
      const doc = table(
        name === 'package.json'
          ? manifest
          : jsonFiles.has(name)
            ? JSON.parse(text)
            : managers.includes('pub')
              ? yaml(text, { logLevel: 'error' })
              : toml(text)
      );
      switch (name) {
        case 'package.json': {
          this.#files.set(path, doc);
          for (const section of ['engines', 'volta']) {
            for (const [id, value] of Object.entries(table(doc[section]))) tool(id, value);
          }
          const optional = table(doc.optionalDependencies);
          for (const section of [
            'dependencies',
            'optionalDependencies',
            'devDependencies',
            'peerDependencies',
          ]) {
            if (section === 'dependencies' && Object.hasOwn(optional, 'typescript')) continue;
            tool('typescript', table(doc[section]).typescript);
          }
          if (typeof doc.packageManager === 'string') {
            const index = doc.packageManager.lastIndexOf('@');
            // Corepack adds the digest of the program, which is no part of the version.
            const version = doc.packageManager.slice(index + 1).split('+sha')[0];
            if (index > 0) tool(doc.packageManager.slice(0, index), version);
          }

          break;
        }
        case 'pyproject.toml': {
          tool('python', table(doc.project)['requires-python']);
          const python = table(table(table(doc.tool).poetry).dependencies).python;
          tool('python', table(python).version ?? python);

          break;
        }
        case 'Cargo.toml': {
          tool('rust', table(doc.package)['rust-version']);
          tool('rust', table(table(doc.workspace).package)['rust-version']);

          break;
        }
        default: {
          if (name.startsWith('rust-toolchain')) tool('rust', table(doc.toolchain).channel);
          else
            switch (name) {
              case 'global.json': {
                tool('dotnet', table(doc.sdk).version);
                break;
              }
              case 'composer.json': {
                tool('php', table(doc.require).php);
                tool('php', table(table(doc.config).platform).php);

                break;
              }
              case 'Pipfile': {
                tool('python', table(doc.requires).python_version);
                tool('python', table(doc.requires).python_full_version);

                break;
              }
              default: {
                if (managers.includes('pub')) {
                  tool('dart', table(doc.environment).sdk);
                  tool('flutter', table(doc.environment).flutter);
                } else {
                  for (const [id, value] of Object.entries(
                    name === '.prototools' ? doc : table(doc.tools)
                  )) {
                    for (const item of Array.isArray(value) ? value : [value]) {
                      tool(id, table(item).version ?? item);
                    }
                  }
                }
              }
            }
        }
      }
    } catch (err) {
      if (err instanceof OlderFormat) return;
      const reason = err instanceof RangeError ? 'newer-format' : 'invalid-or-unsupported';
      this.readerGaps.push({ path, reason });
    }
  }

  #add(reading: Reading): void {
    const { path, skipped, nonRegistry } = reading.lock;
    if (!this.#keep(reading.lock, this.nodeLocks)) return;
    this.#readings.set(path, reading);
    if (skipped) this.readerGaps.push({ path, reason: 'partial-lock' });
    if (nonRegistry) this.readerGaps.push({ path, reason: 'git-source' });
  }

  /** Yarn resolves the rules and the catalogs of the project again each time it reads its lock. */
  async #yarn(path: string, open: (name: string) => Promise<null | string>): Promise<void> {
    try {
      const text = await open('yarn.lock');
      if (text === null) throw new Error('unreadable lock');
      const config = folderOf(path) + '.yarnrc.yml';
      let unread = false;
      try {
        // This file can hold a token. Only its catalogs are looked up.
        const own = await open('.yarnrc.yml');
        if (own !== null) this.#files.set(config, parseSyml(own));
      } catch {
        unread = true;
        this.readerGaps.push({ path: config, reason: 'invalid-or-unsupported' });
      }
      const reading = readLock(path, { text, files: this.#files });
      if (unread) reading.lock.skipped++; // The file can give a package more requests than its entry shows.
      this.#add(reading);
    } catch {
      this.readerGaps.push({ path, reason: 'invalid-or-unsupported' });
    }
  }

  /** Whether the lists of a file fit with those before it. If they do, they take their room. */
  #fits<T extends object>(facts: T): boolean {
    const lists = Object.values(facts).filter((value) => Array.isArray(value));
    const rows = lists.reduce((sum, { length }) => sum + length, 0);
    const bytes = Buffer.byteLength(JSON.stringify(facts));
    const fits = rows <= this.#room.rows && bytes <= this.#room.bytes;
    if (fits) {
      this.#room.rows -= rows;
      this.#room.bytes -= bytes;
    }
    return fits;
  }

  /** Keep a lockfile in its list. One that does not fit is a gap, and a smaller one after it still can. */
  #keep<T extends { path: string }>(lock: T, list: T[]): boolean {
    const fits = this.#fits(lock);
    if (fits) list.push(lock);
    else this.lockfiles.push({ path: lock.path, packages: [], reason: 'too-large' });
    return fits;
  }

  async #npm(
    path: string,
    { open, budget }: { open: (name: string) => Promise<null | string>; budget: { left: number } }
  ): Promise<Rulings | undefined> {
    const folder = folderOf(path);
    const manifest = table(this.#files.get(folder + 'package.json'));
    if (!isRecord(manifest.overrides)) return { rules: [], gaps: [] };
    const { npmRulings, timedOut } = await import('./rules/spec/nodejs/npmTree.js');
    try {
      const lock = this.npmLocks.find((row) => row.path === path);
      const text = await open(path.slice(folder.length));
      if (!lock || text === null) throw new Error('unreadable lock');
      const files = this.#files;
      const found = await npmRulings(manifest, { folder, text, files, budget });
      // A slot that was skipped has no identity that can leave the file.
      const slots = new Set(lock.nodes.map(({ location }) => location));
      for (const { locations, requests } of found.rules) {
        for (const location of locations) if (!slots.has(location)) locations.delete(location);
        for (const [from, to] of requests) if (!slots.has(to)) requests.delete(from);
      }
      return found;
    } catch (err) {
      if (isRecord(err) && err.code === 'EOVERRIDE')
        return { rules: [], gaps: ['override-refused'] };
      // A lockfile that did not fit is no more in the answer than its places.
      const large = this.lockfiles.some(
        (lock) => lock.path === path && lock.reason === 'too-large'
      );
      const reason = timedOut(err) || large ? 'override-too-large' : 'override-lock';
      this.readerGaps.push({ path, reason });
      return undefined;
    }
  }
}
