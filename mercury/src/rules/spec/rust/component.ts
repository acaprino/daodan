import path from 'node:path';

import { parse as parseToml } from 'smol-toml';

import { l } from '../../../common/log.js';
import { Payload } from '../../../payload/index.js';
import { detectLicense } from '../licenses/index.js';
import { sourceText } from '../manifestTokens.js';
import { insideProject, isRecord } from '../packageManifest.js';
import { tomlKeyLines } from '../tomlSites.js';

import type { BaseProvider } from '../../../provider/base.js';
import type { Analyser } from '../../../types/index.js';
import type { ComponentMatcher } from '../../../types/rule.js';

const FILES = new Set(['Cargo.toml']);

type Dependency =
  | {
      package?: string;
      git?: string;
      rev?: string;
      branch?: string;
      path?: string;
      version?: string;
      workspace?: boolean;
    }
  | string;

interface Dependencies {
  dependencies?: Record<string, Dependency>;
  'dev-dependencies'?: Record<string, Dependency>;
  'build-dependencies'?: Record<string, Dependency>;
}
interface RustCargo extends Dependencies {
  package?: {
    name: string;
    workspace?: string;
    license?: unknown;
  };
  target?: Record<string, Dependencies>;
  workspace?: Dependencies;
}

async function inheritedDependencies(
  member: RustCargo,
  { folder, provider }: { folder: string; provider: BaseProvider }
): Promise<Record<string, unknown>> {
  if (member.workspace) return member.workspace.dependencies ?? {};
  const root = path.resolve(provider.basePath);
  const explicit =
    typeof member.package?.workspace === 'string'
      ? path.join(folder, member.package.workspace)
      : undefined;
  // Cargo's `package.workspace` names the root directly, which need not be an ancestor of the member.
  if (explicit) {
    if (!insideProject(root, { from: explicit, target: '.' })) return {};
    const shared = await sharedTable(provider, explicit);
    return shared ?? {};
  }
  let dir = folder;
  while (path.resolve(dir) !== root && path.dirname(dir) !== dir) {
    dir = path.dirname(dir);
    if (!insideProject(root, { from: dir, target: '.' })) break;
    const shared = await sharedTable(provider, dir);
    if (shared) return shared;
  }
  return {};
}

/** The `[workspace.dependencies]` of the Cargo.toml in `dir`; undefined where it holds no `[workspace]`. */
async function sharedTable(
  provider: BaseProvider,
  dir: string
): Promise<Record<string, unknown> | undefined> {
  const items = await provider.listDir(dir);
  const manifest = items.find((item) => item.type === 'file' && item.name === 'Cargo.toml');
  if (!manifest) return undefined;
  const content = await provider.open(manifest.fp);
  if (!content) return undefined;
  try {
    const data = parseToml(content) as unknown as RustCargo;
    if (!isRecord(data.workspace)) return undefined;
    return isRecord(data.workspace.dependencies) ? data.workspace.dependencies : {};
  } catch {
    // A malformed parent does not identify an inherited package.
    return {};
  }
}

// Cargo records the canonical source even when the transport is sparse. A mirror, download
// URL or the mere presence of Cargo.toml does not establish a registry declaration.
function usesCratesIo(text: string): boolean {
  try {
    const lock = parseToml(text);
    return (
      Array.isArray(lock.package) &&
      lock.package.some(
        (pkg: unknown) =>
          isRecord(pkg) &&
          typeof pkg.name === 'string' &&
          typeof pkg.version === 'string' &&
          (pkg.source === 'registry+https://github.com/rust-lang/crates.io-index' ||
            pkg.source === 'sparse+https://index.crates.io/')
      )
    );
  } catch {
    return false;
  }
}

export const detectRustComponent: ComponentMatcher = async (files, provider) => {
  for (const file of files) {
    if (!FILES.has(file.name)) {
      continue;
    }

    const content = await provider.open(file.fp);
    if (!content) {
      continue;
    }

    let json: RustCargo;
    try {
      json = parseToml(content) as unknown as RustCargo;
    } catch {
      l.warn('Failed to parse Cargo.toml', file.fp);
      continue;
    }

    let pl: Payload;

    if (typeof json.package?.name === 'string') {
      pl = new Payload({
        name: json.package.name,
        folderPath: file.fp,
      });
    } else {
      pl = new Payload({ name: null, folderPath: file.fp });
    }

    const dependencies: Analyser['dependencies'] = [];
    const external = new Set<string>();
    // The deepest path read is four parts: `target`, its condition, the table and the key.
    const lines = await tomlKeyLines(content, 4);
    let inherited: Record<string, unknown> | undefined;
    // Each table is its own declaration: the package's, a target's (`[target.'cfg(unix)'.dependencies]`) and the
    // workspace's shared one. The shared table lists versions members may take: only what members use is a technology.
    const tables: [string[], unknown][] = [
      [[], json],
      ...Object.entries(json.target ?? {}).map(([target, table]): [string[], unknown] => [
        ['target', target],
        table,
      ]),
      [['workspace'], json.workspace],
    ];
    for (const [prefix, table] of tables) {
      if (!isRecord(table)) continue;
      const shared = prefix[0] === 'workspace';
      const groups = shared
        ? ['dependencies']
        : ['dependencies', 'dev-dependencies', 'build-dependencies'];
      for (const key of groups) {
        const group = table[key];
        if (!isRecord(group)) continue;
        for (const [alias, initial] of Object.entries(group)) {
          let value = initial;
          const fromWorkspace = isRecord(value) && value.workspace === true;
          if (fromWorkspace) {
            inherited ??= await inheritedDependencies(json, {
              folder: path.dirname(file.fp),
              provider,
            });
            value = Object.hasOwn(inherited, alias) ? inherited[alias] : undefined;
            if (value === undefined) {
              // The shared table is out of reach (outside the analysed root, malformed): the member still declares it.
              const line = lines.get([...prefix, key, alias].join('\0'));
              pl.declare({
                type: 'rust',
                name: alias,
                path: file.fp,
                group: key,
                ...(prefix[0] === 'target' && { target: prefix[1] }),
                inherited: true,
                ...(line !== undefined && { line }),
              });
              dependencies.push(['rust', alias, 'workspace']);
              continue;
            }
          }
          if (typeof value !== 'string' && !isRecord(value)) continue;
          const spec = typeof value === 'string' ? { version: value } : value;
          const name = typeof spec.package === 'string' ? spec.package : alias;
          const pinned = typeof spec.version === 'string' ? spec.version : '';
          let version = typeof spec.version === 'string' ? spec.version : 'latest';
          if (typeof spec.path === 'string') {
            version = `path:${spec.path}${pinned === '' ? '' : `:${pinned}`}`;
          } else {
            if (!shared) external.add(name);
            const line = lines.get([...prefix, key, alias].join('\0'));
            pl.declare({
              type: 'rust',
              name,
              path: file.fp,
              version: fromWorkspace ? undefined : pinned,
              ...(!shared &&
                typeof json.package?.name === 'string' && { crate: json.package.name }),
              group: shared ? 'workspace.dependencies' : key,
              ...(prefix[0] === 'target' && { target: prefix[1] }),
              ...(alias !== name && { alias }),
              ...(fromWorkspace && { inherited: true }),
              ...(line !== undefined && { line }),
            });
            // Cargo writes git, branch and rev as strings; the first non-empty reference wins.
            const git = typeof spec.git === 'string' ? spec.git : '';
            const reference = [spec.branch, spec.rev].find(
              (ref) => typeof ref === 'string' && ref !== ''
            );
            if (git !== '')
              version = `git:${git}#${typeof reference === 'string' ? reference : 'latest'}`;
          }
          if (!shared) dependencies.push(['rust', name, version]);
        }
      }
    }
    pl.addDependencyTechs([...external], { type: 'rust', file: file.fp });
    pl.addTech('cargo', {
      reason: ['matched file: Cargo.toml'],
      evidence: [{ kind: 'file', value: file.name, path: file.fp }],
    });
    const lock = files.find((item) => item.type === 'file' && item.name === 'Cargo.lock');
    if (lock) {
      const text = await sourceText(provider, lock.fp);
      if (text && usesCratesIo(text)) {
        pl.addTech('crates-io', {
          reason: ['crates.io source in Cargo.lock'],
          evidence: [{ kind: 'file', value: 'crates.io', path: lock.fp }],
        });
      }
    }
    pl.dependencies = dependencies;

    if (typeof json.package?.license === 'string') {
      const lic = detectLicense(json.package.license);
      if (lic !== false) {
        pl.addLicenses(lic);
      }
    }

    return pl;
  }

  return false;
};
