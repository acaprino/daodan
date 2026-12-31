import { parse as dependencyPath, refToRelative, removeSuffix } from '@pnpm/dependency-path';
import { parseSyml } from '@yarnpkg/parsers';
import { parse as jsonc } from 'jsonc-parser';
import { parseAllDocuments } from 'yaml';

import { isRecord } from '../packageManifest.js';

import type { ParseError } from 'jsonc-parser';

export const nodeLocks = ['pnpm-lock.yaml', 'yarn.lock', 'bun.lock'];
type Fields = Record<string, unknown>;
interface Selection {
  key: string;
  name: string;
  version: string;
  origin?: string;
}
interface Edge {
  from: string;
  group: string;
  name: string;
  to: string;
}
export interface Lock {
  manager: 'bun' | 'pnpm' | 'yarn';
  path: string;
  nodes: Selection[];
  edges: Edge[];
  roots: Edge[];
  /** Opaque vertices preserve reachability through Git dependencies without exporting URLs or npm identities. */
  nonRegistry?: string[];
  skipped: number;
}

const entries = (value: unknown): [string, unknown][] =>
  Object.entries(isRecord(value) ? value : {});
const table = (value: unknown): Fields => (isRecord(value) ? value : {});
// Only package identifiers and native version/peer keys may leave a file. No URLs, queries or credentials.
const identifier = (value: string): boolean => /^(?:@[\w.-]+\/)?[\w.-]+$/.test(value);
const safeKey = (value: string): boolean => value.length <= 2048 && /^[\w@./()=+-]+$/.test(value);

function source(url: unknown): string | undefined {
  if (url === undefined || url === '') return;
  if (typeof url !== 'string' || !URL.canParse(url)) return 'unknown';
  const parsed = new URL(url);
  return ['http:', 'https:'].includes(parsed.protocol) &&
    /^[a-z0-9.-]+(?::[0-9]{1,5})?$/.test(parsed.host)
    ? parsed.host
    : 'unknown';
}

function pnpm(path: string, text: string): Lock {
  const docs = parseAllDocuments(text, { logLevel: 'error' });
  if (docs.some((d) => d.errors.length)) throw new Error('invalid YAML');
  const locks = docs.map((doc) => table(doc.toJS({ maxAliasCount: 100 })));
  const first = table(locks[0]?.importers);
  const env = table(first['.']);
  if (
    Object.keys(first).length === 1 &&
    'configDependencies' in env &&
    Object.keys(env).every((key) =>
      ['configDependencies', 'packageManagerDependencies'].includes(key)
    )
  )
    locks.shift();
  const [doc] = locks;
  if (
    locks.length !== 1 ||
    !['9', '9.0'].includes(String(doc.lockfileVersion)) ||
    !isRecord(doc.importers)
  )
    throw new Error('unsupported lock');
  const result: Lock = { manager: 'pnpm', path, nodes: [], edges: [], roots: [], skipped: 0 };
  const packages = table(doc.packages);
  const snapshots = table(doc.snapshots);
  const choices = new Set(Object.keys(snapshots));
  const included = new Set([...choices].map((key) => removeSuffix(key)));
  for (const id of Object.keys(packages)) if (!included.has(id)) choices.add(id);
  const valid = new Map<string, string>();
  for (const key of choices) {
    const id = removeSuffix(key);
    const item = table(packages[id]);
    const { name, version, patchHash } = dependencyPath(key);
    const resolution = table(item.resolution);
    if (resolution.gitHosted === true && isRecord(snapshots[key])) {
      const vertices = (result.nonRegistry ??= []);
      const vertex = 'git-' + vertices.length;
      vertices.push(vertex);
      valid.set(key, vertex);
      continue;
    }
    if (
      !name ||
      !version ||
      !identifier(name) ||
      !safeKey(key) ||
      !Object.hasOwn(packages, id) ||
      'gitHosted' in resolution ||
      'repo' in resolution ||
      'directory' in resolution ||
      'type' in resolution ||
      'commit' in resolution ||
      ('name' in item && item.name !== name) ||
      ('version' in item && item.version !== version)
    ) {
      result.skipped++;
      continue;
    }
    const origin = patchHash ? 'patch' : source(resolution.tarball);
    result.nodes.push({ key, name, version, ...(origin && { origin }) });
    valid.set(key, key);
  }
  function connect(from: string, { item, root }: { item: Fields; root: boolean }): void {
    for (const group of root
      ? ['dependencies', 'optionalDependencies', 'devDependencies']
      : ['dependencies', 'optionalDependencies']) {
      for (const [name, raw] of entries(item[group])) {
        const value = isRecord(raw) ? raw.version : raw;
        if (typeof value !== 'string' || !identifier(name)) {
          result.skipped++;
          continue;
        }
        const ref = refToRelative(value, name);
        if (!ref) continue; // a workspace link is local
        const to = valid.get(ref);
        if (!to) {
          result.skipped++;
          continue;
        }
        (root ? result.roots : result.edges).push({ from, group, name, to });
      }
    }
  }
  for (const [from, importer] of entries(doc.importers)) {
    if (
      from !== '.' &&
      (from.includes(':') ||
        from.includes('\\') ||
        from.split('/').some((part) => !part || part === '..' || part === '.'))
    ) {
      result.skipped++;
      continue;
    }
    connect(from, { item: table(importer), root: true });
  }
  for (const [key, vertex] of valid) connect(vertex, { item: table(snapshots[key]), root: false });
  return result;
}

function yarn(path: string, text: string): Lock {
  const result: Lock = { manager: 'yarn', path, nodes: [], edges: [], roots: [], skipped: 0 };
  const packages: unknown = parseSyml(text);
  if (!isRecord(packages)) throw new Error('invalid lock');
  for (const [descriptor, raw] of entries(packages)) {
    if (descriptor === '__metadata') continue;
    const { resolution, resolved, version, linkType } = table(raw);
    const spec = typeof resolution === 'string' ? resolution : descriptor;
    const separator = spec.indexOf('@', 1);
    const name = spec.slice(0, separator);
    const range = spec.slice(separator + 1);
    if (
      linkType === 'soft' ||
      range.startsWith('workspace:') ||
      range.startsWith('link:') ||
      range.startsWith('file:') ||
      range.startsWith('portal:')
    )
      continue;
    if (
      separator <= 0 ||
      !identifier(name) ||
      typeof version !== 'string' ||
      !safeKey(version) ||
      (resolution !== undefined && !range.startsWith('npm:')) ||
      (resolution === undefined &&
        (typeof resolved !== 'string' || !resolved || range.startsWith('npm:')))
    ) {
      result.skipped++;
      continue;
    }
    const url = new URLSearchParams(range.split('::')[1]).get('__archiveUrl') ?? resolved;
    const origin = source(url);
    if (typeof resolved === 'string' && !URL.canParse(resolved)) {
      result.skipped++;
      continue;
    }
    result.nodes.push({ key: name + '@' + version, name, version, ...(origin && { origin }) });
  }
  return result;
}

function bun(path: string, text: string): Lock {
  const errors: ParseError[] = [];
  const doc: unknown = jsonc(text, errors, { allowTrailingComma: true });
  if (
    errors.length > 0 ||
    !isRecord(doc) ||
    ![0, 1].includes(Number(doc.lockfileVersion)) ||
    !isRecord(doc.packages)
  )
    throw new Error('invalid lock');
  const result: Lock = { manager: 'bun', path, nodes: [], edges: [], roots: [], skipped: 0 };
  for (const [key, row] of entries(doc.packages)) {
    if (!Array.isArray(row) || typeof row[0] !== 'string') {
      result.skipped++;
      continue;
    }
    if (row[0].includes('@workspace:')) continue;
    const { name, version } = dependencyPath(row[0]);
    if (typeof row[1] !== 'string' || !name || !version || !identifier(name) || !safeKey(key)) {
      result.skipped++;
      continue;
    }
    const origin = source(row[1]);
    result.nodes.push({ key, name, version, ...(origin && { origin }) });
  }
  return result;
}

export function readLock(path: string, text: string): Lock {
  const file = path.split('/').at(-1);
  if (file === 'pnpm-lock.yaml') return pnpm(path, text);
  if (file === 'yarn.lock') return yarn(path, text);
  if (file === 'bun.lock') return bun(path, text);
  throw new Error('unsupported lockfile');
}

/** npm lockfile v2/v3 packages table. Keep physical slots for nested installations and aliases.
 * The caller chooses shrinkwrap over package-lock in the same folder, even when it cannot read it.
 * The independent preflight reads the actual restore bytes again before allowing installation. */
interface NpmLock {
  path: string;
  nodes: { name: string; version: string; location: string; workspace?: string }[];
  skipped: number;
}

export function npmSelections(path: string, text: string): NpmLock {
  const doc = table(JSON.parse(text));
  if (!isRecord(doc.packages)) throw new Error('npm packages table missing');
  const packages = doc.packages;
  const nodes: NpmLock['nodes'] = [];
  let skipped = 0;
  for (const [location, raw] of entries(packages)) {
    const entry = table(raw);
    const parts = location.split('/');
    const slot = parts.lastIndexOf('node_modules');
    if (slot === -1 || Boolean(entry.link)) continue;
    const local = parts.slice(slot + 1).join('/');
    const name = entry.name ?? local;
    const version = entry.version;
    if (
      typeof name !== 'string' ||
      !identifier(name) ||
      !identifier(local) ||
      typeof version !== 'string' ||
      !/^[\w.+-]{1,256}$/.test(version) ||
      !safeKey(location) ||
      parts.some((part) => !part || part === '.' || part === '..')
    ) {
      skipped++;
      continue;
    }
    const folder = parts.slice(0, slot).join('/');
    const owner = table(packages[folder]);
    const direct =
      folder !== '' &&
      parts.indexOf('node_modules') === slot &&
      ['dependencies', 'devDependencies', 'peerDependencies', 'optionalDependencies'].some((key) =>
        Object.hasOwn(table(owner[key]), local)
      );
    nodes.push({ name, version, location, ...(direct && { workspace: folder }) });
  }
  return { path, nodes, skipped };
}
