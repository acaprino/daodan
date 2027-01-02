import { parse as dependencyPath, refToRelative, removeSuffix } from '@pnpm/dependency-path';
import { parseSyml } from '@yarnpkg/parsers';
import { parse as jsonc } from 'jsonc-parser';
import { parseAllDocuments } from 'yaml';

import { isRecord } from '../packageManifest.js';
import { comparedRange } from './overrides.js';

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

/** A lockfile that its manager no longer writes. OSV-SCALIBR reads it (`../../../lockfiles.ts`). */
export class OlderFormat extends Error {}

// The formats of pnpm up to 8. OSV-SCALIBR reads any other as if it were 9.0, such as the 13.0 of pnpm 13.
const olderPnpm = new Set(['5', '5.0', '5.1', '5.2', '5.3', '5.4', '6', '6.0']);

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
  const result: Lock = { manager: 'pnpm', path, nodes: [], edges: [], roots: [], skipped: 0 };
  if (locks.length === 0) return result; // pnpm locked itself alone: the project has no dependency.
  const [doc] = locks;
  const format = String(doc.lockfileVersion);
  if (locks.length === 1 && olderPnpm.has(format)) throw new OlderFormat('unsupported lock');
  if (locks.length !== 1 || !['9', '9.0'].includes(format) || !isRecord(doc.importers))
    throw new Error('unsupported lock');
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

function connectPackages(
  lock: Lock,
  {
    from,
    item,
    root,
    resolve,
  }: {
    from: string;
    item: Fields;
    root: boolean;
    resolve: (name: string, request: string) => string | undefined;
  }
): void {
  if (
    root &&
    from !== '.' &&
    (from.includes(':') ||
      from.includes('\\') ||
      from.split('/').some((part) => !part || part === '..' || part === '.'))
  ) {
    lock.skipped++;
    return;
  }
  for (const group of root
    ? ['dependencies', 'devDependencies', 'optionalDependencies']
    : ['dependencies', 'optionalDependencies']) {
    for (const [name, request] of entries(item[group])) {
      const to =
        typeof request === 'string' && identifier(name) ? resolve(name, request) : undefined;
      if (to === '') continue; // a workspace supplies its own roots
      if (to) (root ? lock.roots : lock.edges).push({ from, group, name, to });
      else lock.skipped++;
    }
  }
}

interface YarnInput {
  text: string;
  manifests: Map<string, unknown>;
}

function yarn(path: string, { text, manifests }: YarnInput): Lock {
  const result: Lock = { manager: 'yarn', path, nodes: [], edges: [], roots: [], skipped: 0 };
  const packages: unknown = parseSyml(text);
  if (!isRecord(packages)) throw new Error('invalid lock');
  // Yarn Project.generateLockfile coalesces descriptors with ", ". Resolve exactly, never by name.
  const choices = new Map<string, string | undefined>();
  function register(descriptor: string, key: string): void {
    for (const selector of descriptor.split(', ')) {
      if (choices.has(selector)) {
        choices.set(selector, undefined);
        result.skipped++;
      } else choices.set(selector, key);
    }
  }
  const items = new Map<string, Fields>();
  const folders = new Set<string>();
  const directory = path.slice(0, -'yarn.lock'.length);
  for (const [descriptor, raw] of entries(packages)) {
    if (descriptor === '__metadata') continue;
    const { resolution, resolved, version, linkType } = table(raw);
    const spec = typeof resolution === 'string' ? resolution : descriptor;
    const separator = spec.indexOf('@', 1);
    const name = spec.slice(0, separator);
    const range = spec.slice(separator + 1);
    if (range.startsWith('workspace:')) {
      folders.add(range.slice('workspace:'.length));
      register(descriptor, '');
      continue;
    }
    if (
      linkType === 'soft' ||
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
    const id = name + '@' + version;
    const key = items.has(id) ? id + '@' + items.size : id;
    result.nodes.push({ key, name, version, ...(origin && { origin }) });
    items.set(key, table(raw));
    register(descriptor, key);
  }
  function resolve(name: string, request: string): string | undefined {
    const descriptor = name + '@' + request;
    return choices.get(choices.has(descriptor) ? descriptor : name + '@npm:' + request);
  }
  for (const [from, item] of items) {
    connectPackages(result, { from, item, root: false, resolve });
  }
  if (folders.size === 0) {
    folders.add('.');
    // Classic omits workspace members, so root development use cannot prove exclusive use.
    if (table(manifests.get(directory + 'package.json')).workspaces !== undefined) result.skipped++;
  }
  for (const from of folders) {
    const file = directory + (from === '.' ? '' : from + '/') + 'package.json';
    const item = manifests.get(file);
    if (isRecord(item)) connectPackages(result, { from, item, root: true, resolve });
    else if (manifests.size > 0) result.skipped++;
  }
  return result;
}

// `Version` in src/install/lockfile/bun.lock.rs of Bun 1.5.0, which refuses any other. They differ in what is not read
// here: a workspace's requests written twice (0), the hashes that Bun accepts (2), the overrides of one package (3).
const bunVersions = new Set<unknown>([0, 1, 2, 3]);

function bun(path: string, text: string): Lock {
  const errors: ParseError[] = [];
  const doc: unknown = jsonc(text, errors, { allowTrailingComma: true });
  if (
    errors.length > 0 ||
    !isRecord(doc) ||
    !bunVersions.has(doc.lockfileVersion) ||
    !isRecord(doc.packages)
  )
    throw new Error('invalid lock');
  const result: Lock = { manager: 'bun', path, nodes: [], edges: [], roots: [], skipped: 0 };
  const items = new Map<string, Fields>();
  const local = new Set<string>();
  for (const [key, row] of entries(doc.packages)) {
    if (!Array.isArray(row) || typeof row[0] !== 'string') {
      result.skipped++;
      continue;
    }
    if (row[0].includes('@workspace:')) {
      local.add(key);
      continue;
    }
    const { name, version } = dependencyPath(row[0]);
    if (typeof row[1] !== 'string' || !name || !version || !identifier(name) || !safeKey(key)) {
      result.skipped++;
      continue;
    }
    const origin = source(row[1]);
    result.nodes.push({ key, name, version, ...(origin && { origin }) });
    items.set(key, table(row[2]));
  }
  // Bun's text lock uses slash-separated slots. A scoped identifier occupies a single slot.
  function lookup(parent: string, name: string): string | undefined {
    for (let at = parent; at; ) {
      const key = at + '/' + name;
      if (items.has(key)) return key;
      if (local.has(key)) return '';
      const cut = at.lastIndexOf('/');
      if (cut === -1) break;
      const prefix = at.slice(0, cut);
      at = prefix.slice(prefix.lastIndexOf('/') + 1).startsWith('@')
        ? prefix.slice(0, Math.max(0, prefix.lastIndexOf('/')))
        : prefix;
    }
    return local.has(name) ? '' : items.has(name) ? name : undefined;
  }
  for (const [from, item] of items) {
    connectPackages(result, { from, item, root: false, resolve: (name) => lookup(from, name) });
  }
  for (const [folder, raw] of entries(doc.workspaces)) {
    const item = table(raw);
    const parent = folder && typeof item.name === 'string' ? item.name : '';
    connectPackages(result, {
      from: folder || '.',
      item,
      root: true,
      resolve: (name) => lookup(parent, name),
    });
  }
  return result;
}

export function readLock(path: string, input: string | YarnInput): Lock {
  if (typeof input !== 'string') return yarn(path, input);
  const text = input;
  const file = path.split('/').at(-1);
  if (file === 'pnpm-lock.yaml') return pnpm(path, text);
  if (file === 'yarn.lock') return yarn(path, { text, manifests: new Map() });
  if (file === 'bun.lock') return bun(path, text);
  throw new Error('unsupported lockfile');
}

const npmGroups = ['dependencies', 'devDependencies', 'peerDependencies', 'optionalDependencies'];

/** npm lockfile v2/v3 packages table. Keep physical slots for nested installations and aliases.
 * The caller chooses shrinkwrap over package-lock in the same folder, even when it cannot read it.
 * The independent preflight reads the actual restore bytes again before allowing installation. */
interface NpmLock {
  path: string;
  nodes: { name: string; version: string; location: string; workspace?: string }[];
  /** Those whose text is not what npm compares with the range of an override key, with what it compares instead. */
  requests?: { location: string; group: string; name: string; range?: string }[];
  skipped: number;
}

function npmRequests(location: string, entry: Fields): NonNullable<NpmLock['requests']> {
  return npmGroups.flatMap((group) =>
    entries(entry[group]).flatMap(([name, request]) => {
      if (typeof request !== 'string' || !identifier(name)) return [];
      const compared = comparedRange(name, request);
      return compared ? [{ location, group, name, ...compared }] : [];
    })
  );
}

export function npmSelections(path: string, text: string): NpmLock {
  const doc = table(JSON.parse(text));
  if (!('packages' in doc)) throw new OlderFormat('npm packages table missing');
  if (!isRecord(doc.packages)) throw new Error('npm packages table invalid');
  const packages = doc.packages;
  const nodes: NpmLock['nodes'] = [];
  const requests: NonNullable<NpmLock['requests']> = [];
  let skipped = 0;
  for (const [location, raw] of entries(packages)) {
    const entry = table(raw);
    const parts = location.split('/');
    const slot = parts.lastIndexOf('node_modules');
    const inside =
      safeKey(location) && !parts.some((part) => !part || part === '.' || part === '..');
    if (inside || !location) requests.push(...npmRequests(location, entry));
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
      !inside
    ) {
      skipped++;
      continue;
    }
    const folder = parts.slice(0, slot).join('/');
    const owner = table(packages[folder]);
    const direct =
      folder !== '' &&
      parts.indexOf('node_modules') === slot &&
      npmGroups.some((key) => Object.hasOwn(table(owner[key]), local));
    nodes.push({ name, version, location, ...(direct && { workspace: folder }) });
  }
  return { path, nodes, ...(requests.length > 0 && { requests }), skipped };
}
