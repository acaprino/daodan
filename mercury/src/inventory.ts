import { parse as toml } from 'smol-toml';
import { parse as yaml } from 'yaml';

import { append } from './common/helpers.js';
import { knowsVersion } from './lockfileFormats.js';
import { managersFor } from './managerFiles.js';
import { OlderFormat, nodeLocks, npmSelections, readLock } from './rules/spec/nodejs/lockfiles.js';
import { overrides } from './rules/spec/nodejs/overrides.js';
import { isRecord, nodeManifest, projectPath } from './rules/spec/packageManifest.js';

import type { BaseProvider, ProviderFile } from './provider/base.js';
import type { Lock } from './rules/spec/nodejs/lockfiles.js';
import type { Override } from './rules/spec/nodejs/overrides.js';
import type { Lockfile } from './types/index.js';

/**
 * What all the lockfiles of an answer and the rules that change them can take together: the elements of their lists, and
 * half of the bytes that Daodan accepts. It counts the rows again in the same way (`_check_size` of
 * `daodan/core/stack_analyser.py`), and refuses the whole answer over them.
 */
const LOCK_ROOM = { rows: 200_000, bytes: 8 * 1024 * 1024 };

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
  npmLocks: ReturnType<typeof npmSelections>[] = [];
  nodeOverrides: Override[] = [];
  toolchains: { path: string; tool: string; version: string }[] = [];
  readerGaps: { path: string; reason: string }[] = [];

  // A Yarn workspace can appear after its lock in the inventory, and a root manifest after the
  // settings of its pnpm workspace. No raw input is exported.
  #manifests = new Map<string, unknown>();
  #yarn = new Map<string, string>();
  #workspaces = new Map<string, unknown>();
  #room = { ...LOCK_ROOM };

  /** Add a lockfile that OSV-SCALIBR read. */
  add(lockfile: Lockfile): void {
    this.#keep(lockfile, this.lockfiles);
  }

  /** Whether one of Mercury's own readers has read this lockfile, whether or not it fit. */
  has(path: string): boolean {
    return [this.nodeLocks, this.lockfiles].some((list) => list.some((lock) => lock.path === path));
  }

  finish(): void {
    for (const [path, doc] of [...this.#manifests, ...this.#workspaces]) {
      const root = this.#manifests.get(path.replace(/pnpm-workspace\.yaml$/, 'package.json'));
      const { rules, partial } = overrides(path, { doc: table(doc), root: table(root) });
      if (rules.length > 0 && !this.#fits({ rules })) {
        this.readerGaps.push({ path, reason: 'too-large' });
        continue;
      }
      append(this.nodeOverrides, rules);
      if (partial) this.readerGaps.push({ path, reason: 'invalid-or-unsupported' });
    }
    this.#workspaces.clear();
    for (const [path, text] of this.#yarn) {
      try {
        this.#keepNode(readLock(path, { text, manifests: this.#manifests }));
      } catch {
        this.readerGaps.push({ path, reason: 'invalid-or-unsupported' });
      }
    }
    this.#yarn.clear();
    this.#manifests.clear();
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
          : await provider.open(file.fp);
      if (text === null) {
        this.readerGaps.push({ path, reason: 'unreadable' });
        return;
      }
      if (npm) {
        const doc = table(JSON.parse(text));
        if (
          this.#keep(npmSelections(path, doc), this.npmLocks) &&
          !knowsVersion(name, doc.lockfileVersion)
        )
          this.readerGaps.push({ path, reason: 'invalid-or-unsupported' });
        return;
      }
      if (workspace) {
        const options = { schema: 'failsafe', logLevel: 'error', maxAliasCount: 100 } as const;
        this.#workspaces.set(path, yaml(text, options));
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
      if (name === 'yarn.lock') {
        this.#yarn.set(path, text);
        return;
      }
      if (nodeLocks.includes(name)) {
        this.#keepNode(readLock(path, text));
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
          this.#manifests.set(path, doc);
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
            if (index > 0)
              tool(doc.packageManager.slice(0, index), doc.packageManager.slice(index + 1));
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

  #keepNode(lock: Lock): void {
    const { path, skipped, nonRegistry } = lock;
    if (!this.#keep(lock, this.nodeLocks)) return;
    if (skipped) this.readerGaps.push({ path, reason: 'partial-lock' });
    if (nonRegistry) this.readerGaps.push({ path, reason: 'git-source' });
  }
}
