import { Payload } from '../../../payload/index.js';
import { bundledParser } from '../hosts/source.js';
import { closing, sourceText, tokens } from '../manifestTokens.js';
import { isRecord, packageComponent, projectPath } from '../packageManifest.js';

import type { ComponentMatcher } from '../../../types/rule.js';
import type { AllowedKeys } from '../../../types/techs.js';
import type { Token } from '../manifestTokens.js';

const SDK_MODULES = new Map<string, AllowedKeys>([
  ['SwiftUI', 'swiftui'],
  ['UIKit', 'uikit'],
  ['MapKit', 'mapkit'],
  ['Flutter', 'flutter'],
  ['FirebaseCore', 'firebase'],
  ['FirebaseMessaging', 'firebase'],
]);
const IMPORT_KINDS = new Set([
  'typealias',
  'struct',
  'class',
  'enum',
  'protocol',
  'let',
  'var',
  'func',
  'operator',
]);

function repository(location: string): string | undefined {
  try {
    const url = new URL(location.replace(/^git@([^:]+):/, 'ssh://$1/'));
    if (!['https:', 'http:', 'git:', 'ssh:'].includes(url.protocol)) return undefined;
    // No real repository path is this long, and the pattern below is not meant for one.
    if (url.pathname.length > 4096) return undefined;
    const repo = url.pathname.replace(/\/+$/, '').replace(/\.git$/i, '');
    return repo.length > 1 ? url.host.toLowerCase() + repo : undefined;
  } catch {
    return undefined;
  }
}

function literalArguments(
  items: Token[],
  { start, end }: { start: number; end: number }
): Map<string, string> {
  const args = new Map<string, string>();
  for (let i = start; i + 2 < end; i++) {
    if (items[i].kind === 'symbol' && ['(', '[', '{'].includes(items[i].value)) {
      const stop = closing(items, i);
      if (stop < 0) break;
      i = stop;
      continue;
    }
    if (items[i].kind !== 'word' || items[i + 1].value !== ':' || items[i + 2].kind !== 'string')
      continue;
    if (i + 3 !== end && items[i + 3].value !== ',') continue; // computed argument
    args.set(items[i].value, items[i + 2].value);
  }
  return args;
}

function requirements(
  items: Token[],
  remotes: Map<string, string>
): { name: null | string; packages: Map<string, string>; declared: Map<string, string> } {
  const packages = new Map<string, string>();
  // SwiftPM's requirement is a kind and a version: `from` also takes a later minor, `exact` nothing else. A branch or
  // a commit is a place of the repository, and no version.
  const declared = new Map<string, string>();
  let name: null | string = null;
  for (let i = 0; i + 2 < items.length; i++) {
    if (items[i].kind !== 'word' || items[i + 1].value !== '(') continue;
    if (
      items[i].value === 'Package' &&
      items[i + 2]?.value === 'name' &&
      items[i + 3]?.value === ':' &&
      items[i + 4]?.kind === 'string'
    ) {
      name = items[i + 4].value;
    } else if (
      items[i].value === 'package' &&
      items[i - 1]?.value === '.' &&
      (items[i - 2]?.kind !== 'word' || items[i - 2]?.value === 'Dependency')
    ) {
      const end = closing(items, i + 1);
      if (end < 0) continue;
      const args = literalArguments(items, { start: i + 2, end });
      const repo = repository(args.get('url') || '');
      const identity = args.get('id')?.toLowerCase() || repo?.split('/').at(-1)?.toLowerCase();
      if (identity) {
        if (repo) remotes.set(identity, repo);
        const version =
          args.get('from') || args.get('exact') || args.get('branch') || args.get('revision') || '';
        packages.set(identity, version);
        const kind = ['from', 'exact'].find((label) => args.get(label));
        declared.set(identity, kind ? `${kind} ${version}` : '');
      }
      i = end;
    }
  }
  return { name, packages, declared };
}

function pins(content: string): Map<string, { version: string; repo?: string }> {
  const packages = new Map<string, { version: string; repo?: string }>();
  let document: unknown;
  try {
    document = JSON.parse(content);
  } catch {
    return packages;
  }
  if (!isRecord(document)) return packages;
  // SwiftPM 1 nests pins under object, SwiftPM 2/3 stores them at the root.
  const list = isRecord(document.object) ? document.object.pins : document.pins;
  if (!Array.isArray(list)) return packages;
  for (const pin of list) {
    if (!isRecord(pin) || !isRecord(pin.state)) continue;
    if (pin.kind !== undefined && pin.kind !== 'remoteSourceControl' && pin.kind !== 'registry')
      continue;
    const location =
      typeof pin.location === 'string' && pin.location !== '' ? pin.location : pin.repositoryURL;
    const repo = typeof location === 'string' ? repository(location) : undefined;
    const id =
      typeof pin.identity === 'string'
        ? pin.identity.toLowerCase()
        : repo?.split('/').at(-1)?.toLowerCase();
    // The first of the three that is set, as `||` would pick it.
    const version = [pin.state.version, pin.state.branch, pin.state.revision].find(Boolean);
    if (id && typeof version === 'string') packages.set(id, { version, repo });
  }
  return packages;
}

// swift package dump-package evaluates project code. Only inspect the directive
// and the top-level import with the Swift grammar already shipped for source sites.
async function manifestLine(text: string): Promise<number | undefined> {
  const parser = await bundledParser('swift');
  const tree = parser.parse(text);
  if (!tree) return;
  try {
    const first = tree.rootNode.firstNamedChild;
    if (first?.type !== 'comment' || !first.text.startsWith('//')) return;
    const directive = first.text.slice(2).trim();
    const prefix = 'swift-tools-version:';
    if (!directive.startsWith(prefix) || directive.length === prefix.length) return;
    const declaration = tree.rootNode.namedChildren.find(
      (node) =>
        node.type === 'import_declaration' &&
        !node.hasError &&
        node.lastNamedChild?.text === 'PackageDescription'
    );
    if (declaration) return declaration.startPosition.row + 1;
  } finally {
    tree.delete();
  }
}

const swiftLock = 'Package.resolved';
const swiftFile = /\.swift$/;

export const detectSwiftComponent: ComponentMatcher = async (files, provider) => {
  const manifest = files.find((file) => file.type === 'file' && file.name === 'Package.swift');
  const resolved = files.find((file) => file.type === 'file' && file.name === swiftLock);
  const payloads: Payload[] = [];
  if (manifest || resolved) {
    const remotes = new Map<string, string>();
    const text = manifest ? (await provider.open(manifest.fp)) || '' : '';
    const { name, packages, declared } = requirements(tokens(text, 'swift'), remotes);
    if (resolved) {
      for (const [id, pin] of pins((await provider.open(resolved.fp)) || '')) {
        if (manifest && !packages.has(id)) continue;
        if (pin.repo && remotes.has(id) && remotes.get(id) !== pin.repo) continue;
        packages.set(id, pin.version);
        if (pin.repo) remotes.set(id, pin.repo);
      }
    }
    const file = manifest ?? resolved;
    if (file !== undefined && (manifest !== undefined || packages.size > 0)) {
      const pl = packageComponent(name, {
        folderPath: file.fp,
        ecosystem: 'swiftpm',
        requirements: packages,
        declared,
        file: file.fp,
      });
      pl.addDependencyTechs([...remotes.values()], { type: 'swiftpm', file: file.fp });
      const line = text ? await manifestLine(text) : undefined;
      if (line !== undefined) {
        pl.addTech('swiftpm', {
          reason: ['Swift tools directive and PackageDescription import'],
          evidence: [{ kind: 'source', value: 'PackageDescription', path: file.fp, line }],
        });
      }
      pl.addTech('swift', {
        reason: ['Swift package: ' + projectPath(provider.basePath, file.fp)],
        evidence: [{ kind: 'file', value: file.name, path: file.fp }],
      });
      payloads.push(pl);
    }
  }
  for (const file of files) {
    if (file.type !== 'file' || !swiftFile.test(file.name) || file === manifest) continue;
    const content = await sourceText(provider, file.fp);
    if (!content?.includes('import')) continue;
    const items = tokens(content, 'swift');
    const pl = payloads.at(0) ?? new Payload({ name: null, folderPath: file.fp });
    for (let i = 0; i + 1 < items.length; i++) {
      if (items[i].kind !== 'word' || items[i].value !== 'import') continue;
      // `import struct` names the module one token later, which may be past the end.
      const module = items.at(i + (IMPORT_KINDS.has(items[i + 1].value) ? 2 : 1));
      if (module?.kind !== 'word') continue;
      const id = SDK_MODULES.get(module.value);
      if (id) {
        pl.path.add(file.fp);
        pl.addTech(id, {
          reason: [
            'Swift import ' +
              module.value +
              ' at ' +
              projectPath(provider.basePath, file.fp) +
              ':' +
              module.line,
          ],
          evidence: [{ kind: 'source', value: module.value, path: file.fp, line: module.line }],
        });
      }
    }
    if (pl.techs.size > 0 && payloads.length === 0) payloads.push(pl);
  }
  return payloads.length > 0 ? payloads : false;
};
