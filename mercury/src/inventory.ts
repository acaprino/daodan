import { parse as toml } from 'smol-toml';
import { parse as yaml } from 'yaml';

import { managersFor } from './managerFiles.js';
import { nodeLocks, readLock } from './rules/spec/nodejs/lockfiles.js';
import { isRecord, nodeManifest, projectPath } from './rules/spec/packageManifest.js';

import type { BaseProvider, ProviderFile } from './provider/base.js';
import type { Lock } from './rules/spec/nodejs/lockfiles.js';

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
  nodeLocks: Lock[] = [];
  toolchains: { path: string; tool: string; version: string }[] = [];
  readerGaps: { path: string; reason: string }[] = [];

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
    if (
      !runtime &&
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
        !/^[\w .+*|<>=^~,!()-]+$/.test(value)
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
      if (nodeLocks.includes(name)) {
        const lock = readLock(path, text);
        this.nodeLocks.push(lock);
        if (lock.skipped) this.readerGaps.push({ path, reason: 'partial-lock' });
        if (lock.nonRegistry) this.readerGaps.push({ path, reason: 'git-source' });
        return;
      }
      if (runtime && !text.trimStart().startsWith('[')) {
        tool(runtime, text.trim());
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
          for (const section of ['engines', 'volta']) {
            for (const [id, value] of Object.entries(table(doc[section]))) tool(id, value);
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
                    tool(id, table(value).version ?? value);
                  }
                }
              }
            }
        }
      }
    } catch {
      this.readerGaps.push({ path, reason: 'invalid-or-unsupported' });
    }
  }
}
