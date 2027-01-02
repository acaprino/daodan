import { parsePkgAndParentSelector } from '@pnpm/parse-overrides';
import npa, { resolve } from 'npm-package-arg';

import { isRecord } from '../packageManifest.js';

interface Selector {
  name: string;
  range?: string;
}

/** A constraint on a dependency tree. An override by itself establishes no dependency. */
export interface Override {
  path: string;
  group: 'overrides' | 'pnpm.overrides' | 'resolutions';
  selector: Selector[];
  name: string;
  version: string;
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

// npm's Arborist Edge.spec looks up $references in the root in this order.
function reference(doc: Fields, key: string): string {
  for (const field of [
    'devDependencies',
    'optionalDependencies',
    'dependencies',
    'peerDependencies',
  ]) {
    const table = doc[field];
    if (isRecord(table) && Object.hasOwn(table, key) && typeof table[key] === 'string')
      return table[key];
  }
  throw new Error('unresolved reference');
}

export function overrides(path: string, doc: Fields): { rules: Override[]; partial: boolean } {
  const rules: Override[] = [];
  const workspace = path === 'pnpm-workspace.yaml' || path.endsWith('/pnpm-workspace.yaml');
  let partial = false;

  function add({ group, selector }: Pick<Override, 'group' | 'selector'>, value: unknown): void {
    if (typeof value !== 'string') throw new Error('invalid override');
    const ref = value.startsWith('$') ? identifier(value.slice(1)) : undefined;
    const spec = ref ? reference(doc, ref) : value;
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
      try {
        if (key === '.') {
          if (parents.length > 0) add({ group: 'overrides', selector: parents }, value);
          continue;
        }
        const chain = [...parents, npmSelector(key)];
        if (isRecord(value)) visit(value, chain);
        else add({ group: 'overrides', selector: chain }, value);
      } catch {
        partial = true;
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
