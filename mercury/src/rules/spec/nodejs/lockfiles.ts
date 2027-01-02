import { parse as dependencyPath, refToRelative, removeSuffix } from '@pnpm/dependency-path';
import { parseSyml } from '@yarnpkg/parsers';
import { parse as jsonc } from 'jsonc-parser';
import { resolve as resolveRequest } from 'npm-package-arg';
import { intersects, satisfies, validRange } from 'semver';
import { parseAllDocuments } from 'yaml';

import { checkVersion } from '../../../lockfileFormats.js';
import { isRecord } from '../packageManifest.js';
import { catalogued, ownRange, parsers, registryTarget, relate, unrelated } from './overrides.js';

import type { OverrideGap, Rule, Ruling, Rulings } from './overrides.js';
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

function pnpm(path: string, text: string): Reading {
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
  // pnpm locked itself alone: the project has no dependency.
  if (locks.length === 0) return { lock: result, rulings: () => ({ rules: [], gaps: [] }) };
  const [doc] = locks;
  checkVersion('pnpm-lock.yaml', doc.lockfileVersion);
  if (Number.parseInt(String(doc.lockfileVersion)) < 9) throw new OlderFormat('older lock');
  if (locks.length !== 1 || !isRecord(doc.importers)) throw new Error('unsupported lock');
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
    if (!inside(from)) {
      result.skipped++;
      continue;
    }
    connect(from, { item: table(importer), root: true });
  }
  for (const [key, vertex] of valid) connect(vertex, { item: table(snapshots[key]), root: false });
  return { lock: result, rulings: (files) => pnpmRulings(doc, { lock: result, files }) };
}

/** A workspace folder as a lockfile writes it, `.` for the project itself. */
const inside = (folder: string): boolean =>
  folder === '.' ||
  !(
    folder.includes(':') ||
    folder.includes('\\') ||
    folder.split('/').some((part) => !part || part === '..' || part === '.')
  );

function connectPackages(
  lock: Lock,
  {
    from,
    item,
    root,
    groups,
    resolve,
  }: {
    from: string;
    item: Fields;
    root: boolean;
    groups: string[];
    resolve: (name: string, request: string) => string | undefined;
  }
): void {
  if (root && !inside(from)) {
    lock.skipped++;
    return;
  }
  for (const group of groups) {
    for (const [name, request] of entries(item[group])) {
      const to =
        typeof request === 'string' && identifier(name) ? resolve(name, request) : undefined;
      if (to === '') continue; // a workspace supplies its own roots
      if (to) (root ? lock.roots : lock.edges).push({ from, group, name, to });
      else lock.skipped++;
    }
  }
}

const GROUPS = ['dependencies', 'devDependencies', 'optionalDependencies'];
const INSTALLED = ['dependencies', 'optionalDependencies'];
const LOCAL = /^(?:file|link|portal):/;

/** `name@reference`. A scope starts with the same sign. */
function split(text: string): [name: string, reference: string] {
  const at = text.indexOf('@', 1);
  return at === -1 ? [text, ''] : [text.slice(0, at), text.slice(at + 1)];
}

/** What npm would ask its registry for, without the text that only Yarn and Bun read. */
function target(name: string, spec: string): { name: string; version: string } | undefined {
  try {
    return registryTarget(name, ownRange(spec));
  } catch {
    return undefined;
  }
}

/** Whether a release is one that a request accepts. A tag accepts any release of its package. */
function answers(release: Selection | undefined, { name, spec }: Request): boolean {
  const asked = target(name, spec);
  if (!release || !asked || release.name !== asked.name) return false;
  return validRange(asked.version) === null || satisfies(release.version, asked.version);
}

interface Request {
  name: string;
  spec: string;
}

/** The rules pnpm wrote in its lockfile, each with the releases that it alone explains. */
function pnpmRulings(doc: Fields, { lock, files }: { lock: Lock; files: Files }): Rulings {
  const rules = parsers.pnpm(table(doc.overrides)).map((rule) => unrelated(rule));
  const gaps = new Set<OverrideGap>();
  const releases = new Map(lock.nodes.map((node) => [node.key, node]));

  /** `overrideDepsOfPkg` of pnpm: the rules under a parent come first, and a range has to overlap the request. */
  function winner(
    parent: Fields,
    { name, request }: { name: string; request?: string }
  ): Ruling | undefined {
    const named = rules.filter(
      // `pkg@` asks for one release in the whole tree, and says nothing about a single request.
      ({ selector }) => selector.at(-1)?.name === name && selector.at(-1)?.range !== ''
    );
    const scoped = named.filter(
      ({ selector: [owner], selector }) =>
        selector.length === 2 &&
        owner.name === parent.name &&
        (!owner.range || satisfies(String(parent.version), owner.range))
    );
    for (const group of [scoped, named.filter(({ selector }) => selector.length === 1)]) {
      if (request === undefined && group.some(({ selector }) => selector.at(-1)?.range)) {
        gaps.add('override-unproven'); // The lock keeps no original request of an installed package.
        return undefined;
      }
      const met = group.filter(({ selector }) => meets(selector.at(-1)?.range, request));
      // Among several, the one that wins depends on the release of pnpm.
      if (met.length > 0) return met.length === 1 ? met[0] : undefined;
    }
    return undefined;
  }
  function place(rule: Ruling | undefined, { name, to, folder }: { folder?: string } & Edge): void {
    if (rule && rule.value !== '-' && answers(releases.get(to), { name, spec: rule.value }))
      relate(rule, { to, folder });
  }

  const folder = lock.path.slice(0, -'pnpm-lock.yaml'.length);
  for (const edge of lock.roots) {
    const { from, group, name } = edge;
    const manifest = table(files.get(folder + (from === '.' ? '' : from + '/') + 'package.json'));
    const request = table(manifest[group])[name];
    if (typeof request !== 'string') continue;
    const rule = winner(manifest, { name, request });
    const { specifier } = table(table(table(table(doc.importers)[from])[group])[name]);
    if (rule?.value === specifier) place(rule, { ...edge, folder: from });
  }
  for (const edge of lock.edges) {
    const parent = releases.get(edge.from);
    const peers = table(table(table(doc.packages)[removeSuffix(edge.from)]).peerDependencies);
    if (parent && !Object.hasOwn(peers, edge.name))
      place(winner({ ...parent }, { name: edge.name }), edge);
  }
  return { rules, gaps: [...gaps] };
}

/** Whether the range of a key covers a request, as pnpm and Bun compare them. */
function meets(range: string | undefined, request = ''): boolean {
  if (!range || range === request) return true;
  const [a, b] = [ownRange(range), ownRange(request)];
  return validRange(a) !== null && validRange(b) !== null && intersects(a, b);
}

/** Yarn binds a descriptor to one entry. Two entries for the same one prove neither. */
class Descriptors {
  readonly #keys = new Map<string, string | undefined>();
  readonly #lock: Lock;

  constructor(lock: Lock) {
    this.#lock = lock;
  }

  add(descriptor: string, key: string): void {
    const conflict = this.#keys.has(descriptor) && this.#keys.get(descriptor) !== key;
    if (conflict) this.#lock.skipped++;
    this.#keys.set(descriptor, conflict ? undefined : key);
  }

  get(descriptor: string): string | undefined {
    return this.#keys.get(descriptor);
  }
}

/** A descriptor with Yarn's default protocol. npm-package-arg tells a range or a tag from any other source. */
function described(name: string, range: string): string {
  try {
    const { type } = resolveRequest(name, range);
    if (['range', 'tag', 'version'].includes(type)) return `${name}@npm:${range}`;
  } catch {
    // A protocol of Yarn's own.
  }
  return `${name}@${range}`;
}

/** Two entries can hold the same release, from two places. */
function free(items: ReadonlyMap<string, unknown>, id: string): string {
  return items.has(id) ? id + '@' + items.size : id;
}

/** Yarn 2 and later. An entry keeps the requests of its package as they were before the rules. */
function berry(packages: Fields, { lock, files }: { lock: Lock; files: Files }): Rulings {
  const folder = lock.path.slice(0, -'yarn.lock'.length);
  const settings = files.get(folder + '.yarnrc.yml');
  const { resolutions } = table(files.get(folder + 'package.json'));
  const rules = parsers.berry(table(resolutions)).map((rule) => unrelated(rule));
  const gaps = new Set<OverrideGap>();
  const choices = new Descriptors(lock);
  const items = new Map<string, { item: Fields; resolution: string }>();
  const folders = new Set<string>();
  const places = new Map<string, string>();
  const patches: [descriptor: string, reference: string][] = [];
  const written = new Set<string>();
  // Yarn's `generateLockfile` joins with ", " the descriptors that one package answers.
  const register = (descriptor: string, key: string): void => {
    for (const one of descriptor.split(', ')) choices.add(one.split('::locator=')[0], key);
  };
  for (const [descriptor, raw] of entries(packages)) {
    if (descriptor === '__metadata') continue;
    const item = table(raw);
    const resolution = typeof item.resolution === 'string' ? item.resolution : descriptor;
    const [name, reference] = split(resolution);
    const { version, linkType } = item;
    for (const one of descriptor.split(', ')) written.add(one.split('::locator=')[0]);
    if (reference.startsWith('workspace:')) {
      folders.add(reference.slice('workspace:'.length));
      register(descriptor, '');
    } else if (reference.startsWith('patch:')) patches.push([descriptor, reference]);
    else if (linkType !== 'soft' && !LOCAL.test(reference)) {
      if (
        !reference.startsWith('npm:') ||
        !identifier(name) ||
        typeof version !== 'string' ||
        !safeKey(version)
      ) {
        lock.skipped++;
        continue;
      }
      const url = new URLSearchParams(reference.split('::')[1]).get('__archiveUrl') ?? undefined;
      const origin = source(url);
      const key = free(items, name + '@' + version);
      lock.nodes.push({ key, name, version, ...(origin && { origin }) });
      items.set(key, { item, resolution });
      places.set(resolution, key);
      register(descriptor, key);
    }
  }
  for (const [descriptor, reference] of patches) {
    // The release under a patch has an entry of its own. @yarnpkg/core reads this text, and loads all of Yarn with it.
    const key = places.get(decodeURIComponent(/^patch:([^#]+)/.exec(reference)?.[1] ?? ''));
    if (key) register(descriptor, key);
    else lock.skipped++;
  }

  /** `reduceDependency` of Yarn: the first rule that matches, then the catalogs. */
  function ask(from: string, { name, spec }: Request): string | undefined {
    const [owner, reference] = split(from);
    const asked = described(name, spec);
    const rule = rules.find(({ selector }) => {
      const [parent, child] = selector.length === 2 ? selector : [undefined, selector.at(0)];
      return (
        child?.name === name &&
        (child.range === undefined || described(name, child.range) === asked) &&
        (!parent ||
          (parent.name === owner &&
            (parent.range === undefined ||
              described(owner, parent.range) === `${owner}@${reference}`)))
      );
    });
    if (!rule) return choices.get(described(name, catalogued(settings, { name, spec })));
    const wanted = described(name, rule.value);
    const to = choices.get(wanted);
    if (to) {
      const own = reference.startsWith('workspace:');
      relate(rule, { to, ...(own && { folder: reference.slice('workspace:'.length) }) });
    }
    if (written.has(wanted) || !written.has(asked)) return to;
    gaps.add('override-stale');
    return choices.get(asked);
  }

  // It adds requests that the lock does not show, so nothing proves that a package has no other use.
  if (table(settings).packageExtensions !== undefined) lock.skipped++;
  for (const [from, { item, resolution }] of items) {
    connectPackages(lock, {
      from,
      item,
      root: false,
      groups: INSTALLED,
      resolve: (name, spec) => ask(resolution, { name, spec }),
    });
  }
  for (const from of folders.size > 0 ? folders : ['.']) {
    const item = files.get(folder + (from === '.' ? '' : from + '/') + 'package.json');
    if (isRecord(item)) {
      const resolve = (name: string, spec: string): string | undefined =>
        ask(`${String(item.name)}@workspace:${from}`, { name, spec });
      connectPackages(lock, { from, item, root: true, groups: GROUPS, resolve });
    } else if (files.size > 0) lock.skipped++;
  }
  return { rules, gaps: [...gaps] };
}

/** The key that a rule of Yarn 1 adds to the entry of the requests it meets. */
const own = ({ selector, value }: Rule): string => `${selector.at(-1)?.name ?? ''}@${value}`;

/** Yarn 1. An entry has one answer for all the requests written on its key, with that of the rule they met. */
function classic(packages: Fields, { lock, files }: { lock: Lock; files: Files }): Rulings {
  const folder = lock.path.slice(0, -'yarn.lock'.length);
  const manifest = files.get(folder + 'package.json');
  const rules = parsers.classic(table(table(manifest).resolutions)).map((rule) => unrelated(rule));
  const gaps = new Set<OverrideGap>();
  const workspaces = table(manifest).workspaces !== undefined;
  // The parser gives the same object to all the requests of an entry.
  const requests = new Map<unknown, string[]>();
  for (const [key, entry] of entries(packages))
    requests.set(entry, [...(requests.get(entry) ?? []), key]);

  // A rule leaves its entry in the lock even when it meets no request. Yarn installs neither it nor what it asks for.
  const asked = new Map<unknown, number>();
  const count = (item: unknown, { groups = INSTALLED, by = 1 } = {}): unknown[] => {
    const found = groups.flatMap((group) =>
      entries(table(item)[group]).map(([name, spec]) => packages[`${name}@${String(spec)}`])
    );
    for (const entry of found) asked.set(entry, (asked.get(entry) ?? 0) + by);
    return found;
  };
  for (const entry of requests.keys()) count(entry);
  for (const [path, item] of files) if (path.startsWith(folder)) count(item, { groups: GROUPS });
  const unused = new Set<unknown>();
  const left = isRecord(manifest) ? rules.map((rule) => packages[own(rule)]) : [];
  for (const entry of left) {
    if (!isRecord(entry) || unused.has(entry) || (asked.get(entry) ?? 0) > 0) continue;
    unused.add(entry);
    left.push(...count(entry, { by: -1 }));
  }

  const choices = new Map<string, string>();
  const items = new Map<string, Fields>();
  for (const [raw, keys] of requests) {
    if (unused.has(raw)) continue;
    const item = table(raw);
    const { resolved, version } = item;
    const specs = keys.map((key) => split(key));
    if (specs.every(([, spec]) => LOCAL.test(spec))) continue;
    // `npm:` is the only request that names the package of an alias.
    const alias = specs.find(([, spec]) => spec.startsWith('npm:')) ?? [specs[0][0], '*'];
    const name = target(...alias)?.name ?? '';
    if (
      !identifier(name) ||
      typeof version !== 'string' ||
      !safeKey(version) ||
      typeof resolved !== 'string' ||
      !URL.canParse(resolved)
    ) {
      lock.skipped++;
      continue;
    }
    const origin = source(resolved);
    const key = free(items, name + '@' + version);
    lock.nodes.push({ key, name, version, ...(origin && { origin }) });
    items.set(key, item);
    for (const request of keys) choices.set(request, key);
  }
  const releases = new Map(lock.nodes.map((node) => [node.key, node]));

  /** Yarn matches a rule with the path of each package, which the lock does not keep. Two signs prove it. */
  function ask(from: string | undefined, { name, spec }: Request): string | undefined {
    const request = `${name}@${spec}`;
    const to = choices.get(request);
    if (!to) return to;
    const met = rules.filter((rule) => own(rule) !== request && choices.get(own(rule)) === to);
    const first = rules.find(({ selector }) => selector.at(-1)?.name === name);
    if (met.length === 0 || !first) return to;
    if (first.selector.length === 1 && met.includes(first)) relate(first, { to, folder: from });
    else if (met.length === 1 && !answers(releases.get(to), { name, spec }))
      relate(met[0], { to, folder: from });
    return to;
  }

  for (const [from, item] of items)
    connectPackages(lock, {
      from,
      item,
      root: false,
      groups: INSTALLED,
      resolve: (name, spec) => ask(undefined, { name, spec }),
    });
  // Classic omits workspace members, so root development use cannot prove exclusive use.
  if (workspaces) lock.skipped++;
  if (isRecord(manifest)) {
    // Without workspaces Yarn reads no rule for the requests of the project itself.
    const resolve = (name: string, spec: string): string | undefined =>
      workspaces ? ask('.', { name, spec }) : choices.get(`${name}@${spec}`);
    connectPackages(lock, { from: '.', item: manifest, root: true, groups: GROUPS, resolve });
  } else if (files.size > 0) lock.skipped++;
  for (const rule of rules) {
    const key = own(rule);
    if (rule.locations.size > 0 || !target(...split(key))) continue;
    if (!Object.hasOwn(packages, key) && validRange(rule.value) !== null)
      gaps.add('override-stale');
    else if (choices.has(key)) gaps.add('override-unproven');
  }
  return { rules, gaps: [...gaps] };
}

/** Bun writes in its lockfile the rules it read and the requests as they were before them. */
function bun(path: string, text: string): Reading {
  const errors: ParseError[] = [];
  const doc: unknown = jsonc(text, errors, { allowTrailingComma: true });
  if (errors.length > 0 || !isRecord(doc) || !isRecord(doc.packages))
    throw new Error('invalid lock');
  checkVersion('bun.lock', doc.lockfileVersion);
  const lock: Lock = { manager: 'bun', path, nodes: [], edges: [], roots: [], skipped: 0 };
  const items = new Map<string, Fields>();
  const local = new Set<string>();
  for (const [key, row] of entries(doc.packages)) {
    if (!Array.isArray(row) || typeof row[0] !== 'string') {
      lock.skipped++;
      continue;
    }
    if (row[0].includes('@workspace:')) {
      local.add(key);
      continue;
    }
    const { name, version } = dependencyPath(row[0]);
    if (typeof row[1] !== 'string' || !name || !version || !identifier(name) || !safeKey(key)) {
      lock.skipped++;
      continue;
    }
    const origin = source(row[1]);
    lock.nodes.push({ key, name, version, ...(origin && { origin }) });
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

  // Up to 1.3 a range in a key without a table is written here and changes nothing.
  const rules = parsers
    .bun(table(doc.overrides))
    .filter(
      ({ selector: [only], selector }) =>
        selector.length > 1 ||
        (selector.length === 1 &&
          (!only.range || isRecord(table(doc.overrides)[`${only.name}@${only.range}`])))
    )
    .map(({ selector, value }) =>
      unrelated({
        selector,
        value: catalogued(doc, { name: selector.at(-1)?.name ?? '', spec: value }),
      })
    );
  const releases = new Map(lock.nodes.map((node) => [node.key, node]));
  /** `OverrideMap` of Bun: the most precise rule, in the order of the lock among equals. */
  function winner(owner: Fields, { name, spec }: Request): Ruling | undefined {
    if (ownRange(spec).startsWith('npm:')) return undefined; // Rules leave an alias as it is.
    const weight = ({ selector }: Rule): number => {
      const [parent, child] = selector.length === 2 ? selector : [undefined, selector[0]];
      const fits =
        child.name === name &&
        meets(child.range, spec) &&
        (!parent ||
          (parent.name === owner.name &&
            (!parent.range || satisfies(String(owner.version), ownRange(parent.range)))));
      return fits ? (parent ? (parent.range ? 4 : 2) : 0) + (child.range ? 1 : 0) : -1;
    };
    const best = Math.max(-1, ...rules.map((rule) => weight(rule)));
    return best < 0 ? undefined : rules.find((rule) => weight(rule) === best);
  }

  function connect(
    from: string,
    { item, slot, owner }: { item: Fields; slot?: string; owner: Fields }
  ): void {
    const absent = Array.isArray(item.optionalPeers) ? item.optionalPeers : [];
    connectPackages(lock, {
      from,
      item,
      root: slot !== undefined,
      groups: [...(slot === undefined ? INSTALLED : GROUPS), 'peerDependencies'],
      resolve: (name, spec) => {
        const to = lookup(slot ?? from, name);
        // An optional peer that nothing else brought is not installed.
        if (to === undefined) return absent.includes(name) ? '' : undefined;
        const rule = to ? winner(owner, { name, spec }) : undefined;
        if (rule && answers(releases.get(to), { name, spec: rule.value }))
          relate(rule, { to, ...(slot !== undefined && { folder: from }) });
        return to;
      },
    });
  }
  for (const [from, item] of items) connect(from, { item, owner: { ...releases.get(from) } });
  for (const [folder, raw] of entries(doc.workspaces)) {
    const item = table(raw);
    connect(folder || '.', {
      item,
      slot: folder && typeof item.name === 'string' ? item.name : '',
      owner: item,
    });
  }
  return { lock, rulings: () => ({ rules, gaps: [] }) };
}

/** A lockfile, and what its package manager did in it with the overrides of the project. */
export interface Reading {
  lock: Lock;
  rulings: (files: Files) => Rulings;
}

/** The manifests and the settings of the project by path. Yarn's lockfile cannot be read without them. */
export type Files = ReadonlyMap<string, unknown>;

/** Throws a `RangeError` for a format newer than the ones it knows. */
export function readLock(
  path: string,
  { text, files = new Map() }: { text: string; files?: Files }
): Reading {
  const file = path.split('/').at(-1);
  if (file === 'pnpm-lock.yaml') return pnpm(path, text);
  if (file === 'bun.lock') return bun(path, text);
  if (file !== 'yarn.lock') throw new Error('unsupported lockfile');
  const packages: unknown = parseSyml(text);
  if (!isRecord(packages)) throw new Error('invalid lock');
  const lock: Lock = { manager: 'yarn', path, nodes: [], edges: [], roots: [], skipped: 0 };
  const read = Object.hasOwn(packages, '__metadata') ? berry : classic;
  const rulings = read(packages, { lock, files });
  return { lock, rulings: () => rulings };
}

/** npm lockfile v2/v3 packages table. Keep physical slots for nested installations and aliases.
 * The caller chooses between shrinkwrap and package-lock in the same folder, even when it cannot read them.
 * The independent preflight reads the actual restore bytes again before allowing installation. */
export interface NpmLock {
  path: string;
  nodes: { name: string; version: string; location: string; workspace?: string }[];
  skipped: number;
}

export function npmSelections(path: string, text: string): NpmLock {
  const doc = table(JSON.parse(text));
  if (!('packages' in doc)) throw new OlderFormat('npm packages table missing');
  if (!isRecord(doc.packages)) throw new Error('npm packages table invalid');
  const packages = doc.packages;
  const nodes: NpmLock['nodes'] = [];
  let skipped = 0;
  for (const [location, raw] of entries(packages)) {
    const entry = table(raw);
    const parts = location.split('/');
    const slot = parts.lastIndexOf('node_modules');
    if (slot === -1 || Boolean(entry.link)) continue;
    const first = parts.indexOf('node_modules');
    const local = parts.slice(slot + 1).join('/');
    const name = entry.name ?? local;
    const version = entry.version;
    if (
      typeof name !== 'string' ||
      !identifier(name) ||
      !identifier(local) ||
      typeof version !== 'string' ||
      !/^[\w.+-]{1,256}$/.test(version) ||
      // A workspace folder can have any name. What npm puts in it cannot.
      !inside(parts.slice(0, first).join('/') || '.') ||
      !safeKey(parts.slice(first).join('/')) ||
      parts.some((part) => !part || part === '.' || part === '..')
    ) {
      skipped++;
      continue;
    }
    const folder = parts.slice(0, slot).join('/');
    const owner = table(packages[folder]);
    const direct =
      folder !== '' &&
      first === slot &&
      ['dependencies', 'devDependencies', 'peerDependencies', 'optionalDependencies'].some((key) =>
        Object.hasOwn(table(owner[key]), local)
      );
    nodes.push({ name, version, location, ...(direct && { workspace: folder }) });
  }
  return { path, nodes, skipped };
}
