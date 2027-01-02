import path from 'node:path';
import { runInNewContext } from 'node:vm';

import virtualLoader from '@npmcli/arborist/lib/arborist/load-virtual.js';
import calcDepFlags from '@npmcli/arborist/lib/calc-dep-flags.js';
import depValid from '@npmcli/arborist/lib/dep-valid.js';
import Link from '@npmcli/arborist/lib/link.js';
import Node from '@npmcli/arborist/lib/node.js';
import Shrinkwrap from '@npmcli/arborist/lib/shrinkwrap.js';
import mapWorkspaces from '@npmcli/map-workspaces';
import { resolve as request } from 'npm-package-arg';

import { isRecord } from '../packageManifest.js';
import { npmRule, npmRules, relate, unrelated } from './overrides.js';

import type { OverrideGap, Ruling, Rulings } from './overrides.js';
import type OverrideSet from '@npmcli/arborist/lib/override-set.js';

interface LockFile {
  folder: string;
  text: string;
  /** The manifests of the project by path. */
  files: ReadonlyMap<string, unknown>;
  /** The milliseconds left for the locks of this analysis. */
  budget: { left: number };
}

/** Node refuses every path with a null character, so nothing that npm looks for under this folder can be opened. */
const NOWHERE = path.resolve('/', '\0npm');

/** A lockfile from the text the provider read, in place of npm's own reading of the folder. */
class Lock extends Shrinkwrap {
  readonly #text: string;

  constructor(base: string, text: string) {
    super({ path: base });
    this.#text = text;
  }

  protected override get loadFiles(): Promise<[string, string]> {
    return Promise.resolve([this.#text, '']);
  }
}

const Loader = virtualLoader(
  class {
    readonly options = {};
    readonly installLinks = false;
    readonly path: string;
    readonly legacyPeerDeps: boolean;

    constructor(base: string, legacyPeerDeps: boolean) {
      this.path = base;
      this.legacyPeerDeps = legacyPeerDeps;
    }
  }
);

/**
 * Calls npm's code, which has no limit of its own, and stops it when the time of the analysis is over. Some small files
 * take it hours: two long ranges, or many patterns of workspaces. What it returns may still wait for a promise.
 */
function timed<T>(budget: LockFile['budget'], run: () => T): T {
  const start = performance.now();
  try {
    return runInNewContext('run()', { run }, { timeout: Math.max(1, Math.ceil(budget.left)) }) as T;
  } finally {
    budget.left -= performance.now() - start;
  }
}

/** npm had no time left to read a lock. */
export const timedOut = (err: unknown): boolean =>
  isRecord(err) && err.code === 'ERR_SCRIPT_EXECUTION_TIMEOUT';

/** The lock of a project, without the links to its folders. */
interface Locked {
  base: string;
  lock: Lock;
  links: { at: string; realpath: string; manifest: unknown }[];
}

async function locked({ folder, text, files }: LockFile): Promise<Locked> {
  const base = path.resolve(NOWHERE, folder);
  const lock = await new Lock(base, text).load();
  if (lock.loadingError) throw lock.loadingError;
  const links: Locked['links'] = [];
  const packages = Object.entries(lock.data.packages).filter(([location, { link, resolved }]) => {
    if (!link) return true;
    const realpath = path.resolve(base, String(resolved));
    if (!realpath.startsWith(NOWHERE + path.sep)) throw new Error('link outside the project');
    const manifest = files.get(path.posix.join(folder, String(resolved), 'package.json'));
    links.push({ at: path.resolve(base, location), realpath, manifest });
    return false;
  });
  lock.data.packages = Object.fromEntries(packages);
  return { base, lock, links };
}

/** npm's tree of a lock, where `extraneous` marks what the project does not need. */
async function load(
  { base, lock, links }: Locked,
  {
    pkg,
    budget,
    legacyPeerDeps = false,
  }: { pkg: unknown; legacyPeerDeps?: boolean } & Pick<LockFile, 'budget'>
): Promise<Node> {
  const root = await timed(budget, () => {
    const node = new Node({ path: base, pkg, loadOverrides: true, legacyPeerDeps });
    node.meta = lock;
    node.workspaces = mapWorkspaces.virtual({ cwd: base, lockfile: lock.data });
    return new Loader(base, legacyPeerDeps).loadVirtual({ root: node });
  });
  timed(budget, () => {
    // npm's loader makes the links after the packages. After each one it reads the manifest of the folder from the disk:
    // the requests in the lock can be older. Two rules can reach one package, and then the order of the requests counts.
    for (const { at, realpath, manifest } of links) {
      const target = root.inventory.get(path.relative(base, realpath).split(path.sep).join('/'));
      if (!target) throw new Error('missing link target');
      const link = new Link({ path: at, realpath, target, pkg: target.package, legacyPeerDeps });
      if (!isRecord(manifest)) continue;
      // A node of its own normalizes the manifest as npm does. npm skips a folder inside `node_modules`, never read here.
      const own = new Node({ path: realpath, pkg: structuredClone(manifest), legacyPeerDeps });
      link.target.package = own.package;
    }
    for (const node of root.inventory.values()) node.resetDepFlags();
    calcDepFlags(root);
  });
  return root;
}

/** Whether a package that the project needs asks for a peer that is not there. */
const unmetPeer = (root: Node): boolean =>
  [...root.inventory.values()].some(
    (node) =>
      !node.extraneous &&
      [...node.edgesOut.values()].some(({ type, to }) => type === 'peer' && !to) &&
      // Last: for each package npm walks through everything that needs it.
      !node.inDepBundle
  );

/**
 * What npm did with the overrides of a manifest in its lockfile, from npm's own tree: the rule npm gives to a request,
 * and the slot that answers it with a release the rule asks for. Arborist's public class does the same from the disk
 * and brings npm's installer with it. Its loader alone needs neither.
 */
export async function npmRulings(
  manifest: Record<string, unknown>,
  file: LockFile
): Promise<Rulings> {
  const { budget } = file;
  const bare = async (): Promise<Node> =>
    load(await locked(file), { pkg: { ...structuredClone(manifest), overrides: {} }, budget });
  const lock = await locked(file);
  // `--legacy-peer-deps` builds no peer request. Without it npm installs every required peer, and marks what only a peer
  // request needs. The lock is the only witness: the flag can come from a command, and `.npmrc`, made to hold
  // credentials, never gets here.
  const marked = Object.values(lock.lock.data.packages).some(({ peer }) => peer);
  const plain = marked ? undefined : await bare();
  const legacyPeerDeps = plain !== undefined && timed(budget, () => unmetPeer(plain));
  try {
    const root = await load(lock, { pkg: structuredClone(manifest), budget, legacyPeerDeps });
    return timed(budget, () => governed(root));
  } catch (err) {
    if (timedOut(err)) throw err;
    if (marked) await bare(); // Without the rules, whatever stops npm is in the lock.
    throw Object.assign(new Error('refused overrides', { cause: err }), { code: 'EOVERRIDE' });
  }
}

/** Each rule of a loaded tree with the slots that hold what it asks for. */
function governed(root: Node): Rulings {
  const rules = new Map<OverrideSet, Ruling>();
  for (const rule of root.overrides ? npmRules(root.overrides) : [])
    rules.set(rule, unrelated(npmRule(rule)));
  root.assertRootOverrides();

  // The packages that a dependency pins in its own npm-shrinkwrap.json. npm 12 reads none, and writes no such mark.
  const shipped = Object.entries(root.meta.data.packages)
    .filter(([, { hasShrinkwrap }]) => hasShrinkwrap)
    .map(([location]) => location + '/');
  const gaps = new Set<OverrideGap>();
  for (const from of root.inventory.values()) {
    if (from.extraneous) continue;
    for (const edge of from.edgesOut.values()) {
      const { name, to, overrides } = edge;
      // npm gives back the set it looked in when no rule matches, and `*` only scopes the rules inside it.
      const rule = overrides?.name === name ? rules.get(overrides) : undefined;
      if (!rule || !to || to.extraneous || to.isLink || to.inDepBundle) continue;
      if (shipped.some((at) => to.location.startsWith(at))) continue;
      const { spec } = edge;
      // A lock without peer requests can look like any other, so one of them proves nothing here.
      if (!edge.peer && !edge.satisfiedBy(to)) gaps.add('override-stale');
      const asked = request(name, spec);
      const target = asked.type === 'alias' ? asked.subSpec : asked;
      if (!target.registry) continue;
      // The lock can be older than the rule, and npm accepts a slot by its release whatever package it holds.
      if (target.name !== to.packageName) gaps.add('override-stale');
      else if (depValid(to, spec, undefined, from))
        relate(rule, {
          to: to.location,
          ...(!from.parent && { folder: from.location || '.' }),
        });
    }
  }
  return { rules: [...rules.values()], gaps: [...gaps] };
}
