import OverrideSet from '@npmcli/arborist/lib/override-set.js';
import { parsePkgAndParentSelector } from '@pnpm/parse-overrides';
import { parseResolution } from '@yarnpkg/parsers';
import { resolve } from 'npm-package-arg';

import { isRecord } from '../packageManifest.js';

export interface Selector {
  name: string;
  range?: string;
}

/** A rule as its package manager reads it: the requests it changes, and what it asks for in their place. */
export interface Rule {
  selector: Selector[];
  value: string;
}

/** A rule that a package manager read, and the releases in its lockfile that answer the requests it changed. */
export interface Ruling extends Rule {
  locations: Set<string>;
  /** Of those requests, the ones in a manifest of the project: its folder, and the release that answers. */
  requests: Map<string, string>;
}

export const unrelated = (rule: Rule): Ruling => ({
  ...rule,
  locations: new Set(),
  requests: new Map(),
});

/** One more request that a rule changed. `folder` is where the project itself makes it. */
export function relate(rule: Ruling, { to, folder }: { to: string; folder?: string }): void {
  rule.locations.add(to);
  if (folder !== undefined) rule.requests.set(folder, to);
}

type Group = 'overrides' | 'pnpm.overrides' | 'resolutions';

/** A constraint on a dependency tree. An override by itself establishes no dependency. */
export interface Override {
  path: string;
  group: Group;
  selector: Selector[];
  name: string;
  version: string;
  reference?: string;
  /** The lockfile whose package manager read the rule, and the places in it of the releases the rule asked for. */
  lock?: string;
  locations?: string[];
  /** The manifests of the project whose own request the rule changed, and the place that answers each one. */
  requests?: { from: string; to: string }[];
}

/**
 * `refused`: the package manager stops at the field. `unresolved`: the rule asks for no release of a registry.
 * `stale`: the package manager would change the lockfile. `unproven`: the lockfile does not keep what relates a rule to
 * a release, or was not read. `lock`, `too-large`: the reader could not relate them. `unlisted`: the lockfile lists the
 * rules in force, without this one. `unread`: no package manager with a lockfile here reads the field. `alone`: the
 * package manager of the project has no lockfile here.
 */
export type OverrideGap = `override-${
  | 'alone'
  | 'lock'
  | 'refused'
  | 'stale'
  | 'too-large'
  | 'unlisted'
  | 'unproven'
  | 'unread'
  | 'unresolved'}`;

/** What a package manager did with the overrides of a project in its lockfile. */
export interface Rulings {
  rules: Ruling[];
  gaps: OverrideGap[];
}

type Fields = Record<string, unknown>;
type Parser = (rules: Fields) => Rule[];

/** A table of rules in a file. */
interface Source {
  path: string;
  group: Group;
  rules: unknown;
}

const table = (value: unknown): Fields => (isRecord(value) ? value : {});

// Only identifiers and version expressions returned by the package parsers may cross the boundary.
function identifier(name: string): string {
  if (!/^(?:@[\w.-]+\/)?[\w.-]{1,214}$/.test(name)) throw new Error('invalid package name');
  return name;
}

function constraint(value: string): string {
  if (!/^[\w .+*|<>=^~,!()-]{1,256}$/.test(value)) throw new Error('invalid constraint');
  return value;
}

/** In Yarn and Bun `npm:^1` is a range of the same package. Only `npm:name@^1` names another one. */
export function ownRange(spec: string): string {
  return spec.startsWith('npm:') && !spec.includes('@', 5) ? spec.slice(4) : spec;
}

/** The package and the range that a request asks a registry for. Throws for any other source. */
export function registryTarget(name: string, spec: string): { name: string; version: string } {
  const request = resolve(name, spec);
  const target = request.type === 'alias' ? request.subSpec : request;
  if (!target.registry || !target.name) throw new Error('non-registry target');
  return { name: identifier(target.name), version: constraint(target.fetchSpec || '*') };
}

/** What a `catalog:` request stands for, in the file that holds the catalogs. */
export function catalogued(file: unknown, { name, spec }: { name: string; spec: string }): string {
  if (!spec.startsWith('catalog:')) return spec;
  const { catalog, catalogs } = table(file);
  const key = spec.slice('catalog:'.length);
  const named = table(catalogs)[key || 'default'];
  const found = table(key === '' || key === 'default' ? (catalog ?? named) : named)[name];
  return typeof found === 'string' ? found : spec;
}

/** npm's rules in the order it tries them. `*` leaves the request as it is, and only scopes the rules inside it. */
export function* npmRules(set: OverrideSet): Generator<OverrideSet> {
  const tried = new Set<string>();
  for (const rule of set.children.values()) {
    const key = rule.name + '@' + rule.keySpec;
    if (tried.has(key)) continue; // `foo` and `foo@*`: npm never reaches the second.
    tried.add(key);
    if (rule.value !== '*') yield rule;
    yield* npmRules(rule);
  }
}

/** One of npm's rules under the keys that contain it. */
export function npmRule(rule: OverrideSet): Rule {
  const steps = [...rule.ancestry()].filter(({ isRoot }) => !isRoot).reverse();
  return {
    selector: steps.map(({ name, keySpec: range }) => ({ name, range })),
    value: rule.value,
  };
}

// An unreadable key leaves an empty selector, which nothing matches and nothing exports.
const keyed =
  (read: (key: string) => Selector[]): Parser =>
  (rules) =>
    Object.entries(rules).map(([key, value]) => {
      try {
        if (typeof value !== 'string') throw new TypeError('invalid override');
        return { selector: read(key), value };
      } catch {
        return { selector: [], value: '' };
      }
    });

function pnpmSelector(key: string): Selector[] {
  const { parentPkg, targetPkg } = parsePkgAndParentSelector(key);
  return [parentPkg, targetPkg]
    .filter((step) => step !== undefined)
    .map(({ name, bareSpecifier: range }) => ({ name, range }));
}

function yarnSelector(key: string): Selector[] {
  const { from, descriptor } = parseResolution(key);
  return [from, descriptor]
    .filter((step) => step !== undefined)
    .map(({ fullName: name, description: range }) => ({ name, range }));
}

/** Yarn Classic matches a glob on the names from the project down to the package. */
export const classicSelector = (key: string): Selector[] =>
  (key.match(/(?:@[^/]+\/)?[^/]+/g) ?? [])
    .filter((name) => name !== '**')
    .map((name) => ({ name }));

/** Bun's `parse_selector` takes pnpm's `parent>child`, and Yarn's `parent/child` without its `**`. */
const bunSelector = (key: string): Selector[] =>
  /[^ |@:]>/.test(key) ? pnpmSelector(key) : yarnSelector(key.replaceAll('**/', ''));

/** How each package manager reads a table of rules. npm refuses it whole for one key that names no package. */
export const parsers = {
  npm: (rules: Fields): Rule[] =>
    [...npmRules(new OverrideSet({ overrides: structuredClone(rules) }))].map((rule) =>
      npmRule(rule)
    ),
  pnpm: keyed(pnpmSelector),
  berry: keyed(yarnSelector),
  classic: keyed(classicSelector),
  bun: (rules: Fields): Rule[] =>
    Object.entries(rules)
      .flatMap(([key, value]) => {
        if (!isRecord(value)) return keyed(bunSelector)({ [key]: value });
        const [parent] = keyed(bunSelector)({ [key]: '' });
        return keyed((inner) => {
          if (parent.selector.length === 0) throw new Error('invalid selector');
          return inner === '.' ? parent.selector : [...parent.selector, ...bunSelector(inner)];
        })(value);
      })
      .map(({ selector, value }) => ({ selector, value: ownRange(value) })),
} satisfies Record<string, Parser>;

/** Where `$name` is looked up. npm: `Edge.spec` of Arborist. pnpm: `getOptionsFromRootManifest` of @pnpm/config. */
const referenced = {
  overrides: ['devDependencies', 'optionalDependencies', 'dependencies', 'peerDependencies'],
  'pnpm.overrides': ['optionalDependencies', 'dependencies', 'devDependencies'],
  resolutions: ['optionalDependencies', 'dependencies', 'devDependencies'],
};

const exported = ({ name, range }: Selector): Selector => ({
  name: identifier(name),
  ...(range !== undefined && range !== '*' && { range: constraint(ownRange(range)) }),
});

/** The same key, however it writes a range. */
const chain = (selector: Selector[]): string =>
  JSON.stringify(selector.map(({ name, range = '*' }) => [name, ownRange(range)]));

/** A lockfile beside a manifest. One that could not be read has no rulings, and a gap of its own. */
export interface Beside {
  path: string;
  manager: 'bun' | 'npm' | 'pnpm' | 'yarn';
  rulings?: Rulings;
}

/**
 * The overrides of a project folder. Each lockfile answers for the fields that its package manager reads. The rules
 * that no lockfile answers for only say what a file asks for.
 */
export function projectOverrides(
  folder: string,
  { files, locks }: { files: ReadonlyMap<string, unknown>; locks: Beside[] }
): { rows: Override[]; gaps: { path: string; reason: OverrideGap }[] } {
  const file = folder + 'package.json';
  const settings = folder + 'pnpm-workspace.yaml';
  const manifest = table(files.get(file));
  const workspace = table(files.get(settings));
  // pnpm 12.24 groups the rules of this file under `rules`, beside a setting.
  const grouped = table(workspace.overrides).rules;
  const sources: Source[] = [
    { path: file, group: 'overrides' as const, rules: manifest.overrides },
    { path: file, group: 'pnpm.overrides' as const, rules: table(manifest.pnpm).overrides },
    { path: file, group: 'resolutions' as const, rules: manifest.resolutions },
    {
      path: settings,
      group: 'pnpm.overrides' as const,
      rules: isRecord(grouped) ? grouped : workspace.overrides,
    },
  ].filter(({ rules }) => Object.keys(table(rules)).length > 0);

  const rows: Override[] = [];
  const gaps = new Map<string, { path: string; reason: OverrideGap }>();
  const gap = (path: string, reason: OverrideGap): void => {
    gaps.set(path + '\n' + reason, { path, reason });
  };

  function add(
    { selector, value }: Rule,
    { path, group, ...found }: Omit<Override, 'name' | 'selector' | 'version'>
  ): void {
    if (value === '-') return; // pnpm removes the dependency. Nothing is asked for.
    try {
      const steps = selector.map((step) => exported(step));
      const name = steps.at(-1)?.name;
      if (!name || steps.length > 32) throw new Error('invalid selector');
      const reference = value.startsWith('$') ? identifier(value.slice(1)) : undefined;
      const spec = reference
        ? referenced[group].map((field) => table(manifest[field])[reference]).find(Boolean)
        : value;
      if (typeof spec !== 'string') throw new Error('unresolved reference');
      const target = catalogued(workspace, { name, spec });
      rows.push({
        path,
        group,
        selector: steps,
        ...registryTarget(name, group === 'resolutions' ? ownRange(target) : target),
        ...(reference && { reference }),
        ...found,
      });
    } catch {
      gap(path, 'override-unresolved');
    }
  }

  /** The rules of a table that no lockfile lists, as the package manager that gave it its name reads them. */
  function declare({ path, group, rules }: Source): void {
    const parse = {
      overrides: parsers.npm,
      'pnpm.overrides': parsers.pnpm,
      resolutions: parsers.bun,
    };
    try {
      for (const rule of parse[group](table(rules))) add(rule, { path, group });
    } catch {
      gap(path, 'override-refused');
    }
  }

  const answered = new Set<Source>();
  for (const { path: lock, manager, rulings } of locks) {
    const groups: Group[] = {
      npm: ['overrides' as const],
      pnpm: ['pnpm.overrides' as const, 'resolutions' as const],
      yarn: ['resolutions' as const],
      bun: [manifest.overrides === undefined ? ('resolutions' as const) : ('overrides' as const)],
    }[manager];
    const read = sources.filter(({ group }) => groups.includes(group));
    for (const source of read) answered.add(source);
    if (!rulings) {
      for (const source of read) declare(source);
      // npm's reader says why it stopped. What is missing of the others can be a format that SCALIBR reads.
      if (read.length > 0 && manager !== 'npm') gap(lock, 'override-unproven');
      continue;
    }
    for (const reason of rulings.gaps) gap(reason === 'override-refused' ? file : lock, reason);
    // pnpm and Bun write the rules in force in the lockfile, with each reference resolved.
    const lists = manager === 'pnpm' || manager === 'bun';
    const written = lists
      ? read.flatMap(({ path, group, rules }) =>
          parsers[manager](table(rules)).map((rule) => ({ rule, path, group }))
        )
      : [];
    const byKey = new Map<string, typeof written>();
    for (const one of written) {
      const key = chain(one.rule.selector);
      byKey.set(key, [...(byKey.get(key) ?? []), one]);
    }
    const listed = new Set<unknown>();
    for (const { selector, value, locations, requests } of rulings.rules) {
      const origin = byKey
        .get(chain(selector))
        ?.find(({ rule }) => rule.value === value || /^(?:\$|catalog:)/.test(rule.value));
      listed.add(origin);
      const { path = lock, group = 'pnpm.overrides' } = origin ?? (lists ? {} : read[0]);
      const reference = /^\$(.+)/.exec(origin?.rule.value ?? '')?.[1];
      add(
        { selector, value },
        {
          path,
          group,
          ...(reference && { reference }),
          lock,
          locations: [...locations].sort(),
          ...(requests.size > 0 && { requests: [...requests].map(([from, to]) => ({ from, to })) }),
        }
      );
    }
    for (const { rule, path, group } of written.filter((one) => !listed.has(one))) {
      add(rule, { path, group });
      gap(path, 'override-unlisted');
    }
  }
  const own = /^(?:bun|npm|pnpm|yarn)(?=@)/.exec(String(manifest.packageManager))?.[0];
  const held = own ? locks.some(({ manager }) => manager === own) : locks.length > 0;
  for (const source of sources.filter((one) => !answered.has(one))) {
    declare(source);
    gap(source.path, held ? 'override-unread' : 'override-alone');
  }
  return { rows, gaps: [...gaps.values()] };
}
