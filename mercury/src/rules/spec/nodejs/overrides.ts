import { parsePkgAndParentSelector } from '@pnpm/parse-overrides';
import npa, { resolve } from 'npm-package-arg';

import { isRecord } from '../packageManifest.js';

interface Selector {
  name: string;
  range?: string;
}

/** A constraint on a dependency tree. An override by itself establishes no dependency. An npm key that gives no release
 * of the registry has only its selector: the requests that it covers still do not reach the keys outside it. */
export interface Override {
  path: string;
  group: 'overrides' | 'pnpm.overrides' | 'resolutions';
  selector: Selector[];
  name?: string;
  version?: string;
  reference?: string;
}

type Fields = Record<string, unknown>;

// Only identifiers and version expressions returned by the package parsers may cross the boundary.
function identifier(name: string): string {
  if (!/^(?:@[\w.-]+\/)?[\w.-]+$/.test(name)) throw new Error('invalid package name');
  return name;
}

function constraint(value: string): string {
  if (!/^[\w .+*|<>=^~,!()-]{1,256}$/.test(value)) throw new Error('invalid constraint');
  return value;
}

function select(name: string, range?: string): Selector {
  return { name: identifier(name), ...(range && range !== '*' && { range: constraint(range) }) };
}

function npmSelector(key: string): Selector {
  const part = npa(key);
  if (!part.registry || !part.name) throw new Error('invalid selector');
  return select(part.name, part.rawSpec);
}

/** What npm compares with the range of an override key, when it is not the request as it is written
 * (OverrideSet.getEdgeRule of Arborist). Every range takes a request without a version, such as a tag or a folder. A
 * repository has a version only in its `#semver:`: with no range here, only a key without a range applies. */
export function comparedRange(name: string, request: string): Pick<Selector, 'range'> | undefined {
  try {
    const parsed = npa(`${name}@${request}`) as ReturnType<typeof resolve>;
    const asked = parsed.type === 'alias' ? parsed.subSpec : parsed;
    const release = asked.type === 'range' || asked.type === 'version' ? asked.fetchSpec : '*';
    const range = asked.type === 'git' ? asked.gitRange : release;
    if (range === request) return undefined;
    return range ? { range: constraint(range) } : {};
  } catch {
    return {}; // npm stops at it. Its error can hold the credentials of the request.
  }
}

// Where each manager looks a $reference up, in order: Edge.spec of npm's Arborist and
// createVersionReferencesReplacer of pnpm, which also reads resolutions and leaves peer dependencies out.
const pnpmFields = ['optionalDependencies', 'dependencies', 'devDependencies'];
const referenceFields = {
  overrides: ['devDependencies', 'optionalDependencies', 'dependencies', 'peerDependencies'],
  'pnpm.overrides': pnpmFields,
  resolutions: pnpmFields,
};

/** `root` is the manifest that a `$name` refers to: pnpm-workspace.yaml has the one beside it. */
export function overrides(
  path: string,
  { doc, root }: { doc: Fields; root: Fields }
): { rules: Override[]; partial: boolean } {
  const rules: Override[] = [];
  const workspace = path === 'pnpm-workspace.yaml' || path.endsWith('/pnpm-workspace.yaml');
  let partial = false;

  function reference(key: string, group: Override['group']): string {
    for (const field of referenceFields[group]) {
      const table = root[field];
      if (isRecord(table) && Object.hasOwn(table, key) && typeof table[key] === 'string')
        return table[key];
    }
    throw new Error('unresolved reference');
  }

  function add({ group, selector }: Pick<Override, 'group' | 'selector'>, value: unknown): void {
    if (typeof value !== 'string') throw new Error('invalid override');
    const ref = value.startsWith('$') ? identifier(value.slice(1)) : undefined;
    const spec = ref ? reference(ref, group) : value;
    const leaf = selector.at(-1);
    if (!leaf) throw new Error('missing selector');
    const request = resolve(leaf.name, spec);
    const target = request.type === 'alias' ? request.subSpec : request;
    if (!target.registry || !target.name) throw new Error('non-registry target');
    rules.push({
      path,
      group,
      selector,
      name: identifier(target.name),
      version: constraint(target.fetchSpec || '*'),
      ...(ref && { reference: ref }),
    });
  }

  // Arborist's OverrideSet is part of npm's installer. Here we only need its JSON structure:
  // a string is shorthand for { ".": value }, and every other key scopes the next level.
  function visit(table: unknown, parents: Selector[]): void {
    if (table === undefined) return;
    if (!isRecord(table) || parents.length >= 32) {
      partial = true;
      return;
    }
    for (const [key, value] of Object.entries(table)) {
      const before = rules.length;
      let chain = parents;
      try {
        if (key === '.') {
          if (parents.length > 0) add({ group: 'overrides', selector: parents }, value);
          continue;
        }
        chain = [...parents, npmSelector(key)];
        if (isRecord(value)) visit(value, chain);
        else add({ group: 'overrides', selector: chain }, value);
      } catch {
        partial = true;
      }
      if (chain !== parents && rules.length === before) {
        partial = true;
        rules.push({ path, group: 'overrides', selector: chain });
      }
    }
  }

  if (!workspace) visit(doc.overrides, []);
  const pnpm = workspace ? doc : doc.pnpm;
  if (isRecord(pnpm) && isRecord(pnpm.overrides)) {
    for (const [key, value] of Object.entries(pnpm.overrides)) {
      try {
        // A removal has no destination. Catalog uses are resolved by the catalog reader.
        if (value === '-' || (typeof value === 'string' && value.startsWith('catalog:'))) continue;
        const { targetPkg, parentPkg } = parsePkgAndParentSelector(key);
        const chain = parentPkg ? [select(parentPkg.name, parentPkg.bareSpecifier)] : [];
        add(
          {
            group: 'pnpm.overrides',
            selector: [...chain, select(targetPkg.name, targetPkg.bareSpecifier)],
          },
          value
        );
      } catch {
        partial = true;
      }
    }
  }
  if (!workspace && isRecord(doc.resolutions)) {
    // Only simple package selectors. Yarn's glob paths are not npm selectors.
    for (const [key, value] of Object.entries(doc.resolutions)) {
      try {
        add({ group: 'resolutions', selector: [npmSelector(key)] }, value);
      } catch {
        partial = true;
      }
    }
  }
  return { rules, partial };
}
