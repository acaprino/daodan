import path from 'node:path';

import { findNodeAtLocation, parseTree } from 'jsonc-parser';

import { append } from '../../../common/helpers.js';
import { parseProjectXml, xmlChildren } from '../../../common/xml.js';
import { Payload } from '../../../payload/index.js';
import {
  insideProject,
  isRecord,
  oncePerRun,
  packageComponent,
  projectPath,
} from '../packageManifest.js';

import type { BaseProvider, ProviderFile } from '../../../provider/base.js';
import type { Declaration } from '../../../types/index.js';
import type { ComponentMatcher } from '../../../types/rule.js';
import type { AllowedKeys } from '../../../types/techs.js';
import type { ParseError } from 'jsonc-parser';

const msbuildNamespaces = ['http://schemas.microsoft.com/developer/msbuild/2003'];

function rows(parent: unknown, key: string): Record<string, unknown>[] {
  if (!isRecord(parent)) return [];
  const values = parent[key];
  return (Array.isArray(values) ? (values as unknown[]) : [values]).filter((value) =>
    isRecord(value)
  );
}

/** Whether an XML element carries no `Condition`, so that it applies whatever the build. */
function unguarded(node: Record<string, unknown>): boolean {
  const guard = node['@_Condition'];
  return guard === undefined || guard === '';
}

/** What a `Condition` says: false for never, '' for always, or the text that only MSBuild evaluates. */
function condition(node: Record<string, unknown>): false | string {
  const raw = node['@_Condition'];
  // An attribute is always text.
  const text = typeof raw === 'string' ? raw.trim() : '';
  const value = text.toLowerCase();
  if (value === 'false' || value === "'false'") return false;
  return value === 'true' || value === "'true'" ? '' : text;
}

// Daodan reads no version and no marker longer than this (`MAX_LENGTH` of its versions.py). The condition of a group
// goes with each package in it: without an end, the answer would grow with the square of the file.
const longestTarget = 512;

/** One condition for two, `''` where there is none, or null for one too long to be the `target` of a declaration. */
function both(outer: null | string, inner: string): null | string {
  if (outer === null) return null;
  const whole = outer && inner ? `(${outer}) and (${inner})` : outer || inner;
  return whole.length > longestTarget ? null : whole;
}

interface ItemGroup {
  node: Record<string, unknown>;
  /** The condition of the group and of the branches that hold it, as `both` gives it. */
  around: null | string;
}

function* itemGroups(
  container: Record<string, unknown>,
  outside: null | string = ''
): Generator<ItemGroup> {
  for (const [tag, node] of xmlChildren(container)) {
    if (!isRecord(node)) continue;
    if (tag === 'ItemGroup') {
      const own = condition(node);
      if (own !== false) yield { node, around: both(outside, own) };
    } else if (tag === 'Choose') {
      // MSBuild takes the first branch whose condition holds. Each has the condition that it writes here, and the last
      // one, which writes none, the negation of the others.
      const others: string[] = [];
      for (const [kind, branch] of xmlChildren(node)) {
        if (!isRecord(branch) || (kind !== 'When' && kind !== 'Otherwise')) continue;
        const own = kind === 'When' ? condition(branch) : '';
        if (own === false) continue;
        yield* itemGroups(branch, both(outside, own || others.join(' and ')));
        if (!own) break;
        others.push(`!(${own})`);
      }
    }
  }
}

// The documented opt-in property of each UI framework of the .NET SDK and the Windows App SDK.
const frameworkProperties: [property: string, tech: AllowedKeys][] = [
  ['UseWinUI', 'winui'],
  ['UseWPF', 'wpf'],
  ['UseWindowsForms', 'winforms'],
  ['UseUwp', 'uwp'],
];

// A project that is not SDK-style names the assemblies of its UI framework, by simple name or full display name.
const frameworkAssemblies = new Map<string, AllowedKeys>([
  ['presentationframework', 'wpf'],
  ['system.windows.forms', 'winforms'],
]);

// Only a literal, unconditional project property turns something on or off. A target or a conditional
// branch can conflict with that declaration, but cannot establish it.
function sets(
  project: Record<string, unknown>,
  [property, setting]: [property: string, setting: 'false' | 'true']
): boolean {
  const wanted = property.toLowerCase();
  const pending = [project];
  let declared = false;
  for (let container = pending.pop(); container !== undefined; container = pending.pop()) {
    for (const group of rows(container, 'PropertyGroup')) {
      for (const [name, values] of Object.entries(group)) {
        if (name.toLowerCase() !== wanted) continue;
        for (const value of Array.isArray(values) ? (values as unknown[]) : [values]) {
          const literal = isRecord(value) ? value['#text'] : value;
          if (typeof literal !== 'string' || literal.toLowerCase() !== setting) return false;
          if (container === project && unguarded(group) && !(isRecord(value) && !unguarded(value)))
            declared = true;
        }
      }
    }
    append(pending, rows(container, 'Target'));
    for (const choice of rows(container, 'Choose')) {
      append(pending, rows(choice, 'When'));
      append(pending, rows(choice, 'Otherwise'));
    }
  }
  return declared;
}

/** The UI frameworks whose assemblies the project references, with the reference as written. */
function referencedFrameworks(groups: Iterable<ItemGroup>): Map<AllowedKeys, string> {
  const found = new Map<AllowedKeys, string>();
  for (const include of packageVersions(groups, 'Reference').keys()) {
    const tech = frameworkAssemblies.get(include.toLowerCase());
    if (tech && !found.has(tech)) found.set(tech, include);
  }
  return found;
}

function itemName(tag: string, part: string): string {
  return (tag === 'Reference' ? part.split(',')[0] : part).trim();
}

interface Stated {
  target: string;
  /** Undefined where the item asks for no version, '' where the version is left out with its condition. */
  version: string | undefined;
}

/**
 * The versions that an item states, each with its condition. MSBuild reads the attribute, then the child elements, and the
 * last one whose condition holds wins. NuGet takes a `VersionOverride` before a `Version`. Each package of the item repeats
 * the conditions, so together they are no longer than one can be. A version left without its condition would seem to hold
 * everywhere: the package has none.
 */
function itemVersions(item: Record<string, unknown>, around: null | string): Stated[] {
  // The package is there whatever the conditions of its versions.
  const found = new Map<string, string | undefined>([['', undefined]]);
  for (const field of ['Version', 'VersionOverride']) {
    for (const value of [item[`@_${field}`], item[field]].flat()) {
      const own = isRecord(value) ? condition(value) : '';
      const text = isRecord(value) ? value['#text'] : value;
      if (own === false || typeof text !== 'string' || !text.trim()) continue;
      if (!own) found.clear();
      found.set(own, text.trim());
    }
  }
  const stated: Stated[] = [];
  let length = 0;
  for (const [own, version] of found) {
    const target = both(around, own);
    length += target?.length ?? 0;
    // Daodan refuses a declaration with an address, which can hold a credential.
    if (target === null || length > longestTarget || `${target} ${version}`.includes('://'))
      return [{ target: '', version: '' }];
    stated.push({ target, version });
  }
  return stated;
}

type Item = { version: string } & Pick<Declaration, 'name' | 'target'>;

/** An item under one condition, with the place in the file of what gives it the version. */
type Row = { at: number } & Pick<Item, 'name' | 'version'>;

/**
 * The items of one kind: one for each name and condition, with the version as written. In the order of the file, as
 * MSBuild evaluates it, an `Update` changes the items before it and a `Remove` takes them away, unless a condition leaves
 * that to MSBuild. Of two items with one name NuGet keeps the first.
 */
function packageItems(groups: Iterable<ItemGroup>, tag: string): Item[] {
  const held = new Map<string, Map<string, Row>>();
  // The last `Update` of each name without a condition: it gives its version to every row before it.
  const updated = new Map<string, Pick<Row, 'at' | 'version'>>();
  let at = 0;
  for (const { node, around } of groups) {
    for (const item of rows(node, tag)) {
      const own = condition(item);
      if (own === false) continue;
      at += 1;
      const whole = both(around, own);
      const removed = item['@_Remove'];
      if (typeof removed === 'string' && whole === '') {
        for (const name of removed.split(';')) held.delete(itemName(tag, name).toLowerCase());
      }
      const update = item['@_Include'] === undefined;
      const names = item[update ? '@_Update' : '@_Include'];
      if (typeof names !== 'string') continue;
      const stated = itemVersions(item, whole);
      for (const part of names.split(';')) {
        const name = itemName(tag, part);
        if (!/^[\w.-]+$/.test(name)) continue;
        const key = name.toLowerCase();
        const found = held.get(key) ?? new Map<string, Row>();
        // An update of what another file includes declares nothing here, and a request without a version adds none.
        if (update && found.size === 0) continue;
        for (const { target, version } of stated) {
          if (version === undefined && (update || found.has(''))) continue;
          const said = { version: version ?? '', at };
          const same = found.get(target);
          if (update && !target) updated.set(key, said);
          else if (!same) held.set(key, found.set(target, { name, ...said }));
          else if (update) Object.assign(same, said);
        }
      }
    }
  }
  return [...held].flatMap(([key, found]) => {
    const last = updated.get(key);
    const all = [...found].map(([target, row]) => ({
      name: row.name,
      version: last && last.at > row.at ? last.version : row.version,
      ...(target && { target }),
    }));
    // A request without a version says no more than the conditions that give it one.
    const said = all.filter((one) => one.version || one.target);
    return said.length > 0 ? said : all;
  });
}

/** The names of the items of one kind, each with the last version that the file gives it. */
function packageVersions(groups: Iterable<ItemGroup>, tag: string): Map<string, string> {
  return new Map(packageItems(groups, tag).map(({ name, version }) => [name, version]));
}

// The section of global.json that gives project SDKs their versions. It is also the group of their declarations: NuGet
// downloads an SDK to build the project, whose code references none of it.
const sdkGroup = 'msbuild-sdks';

type Sdk = Pick<Declaration, 'line' | 'name' | 'target' | 'version'>;

/**
 * The SDKs a project names, in the three forms MSBuild reads: `<Project Sdk="Name/Version">` (several split by `;`),
 * `<Sdk>` and `<Import Sdk>`. A minimum version is none: NuGet's resolver ignores it. Of a `Condition` MSBuild
 * evaluates that of an import alone: those that `<Sdk>` stands for are always there.
 */
function projectSdks(project: Record<string, unknown>, lines: WeakMap<object, number>): Sdk[] {
  const found = new Map<string, Sdk>();
  const add = (
    node: Record<string, unknown>,
    { name, version, target }: { name: unknown; version: unknown; target?: string }
  ): void => {
    if (typeof name !== 'string' || !/^[\w.-]+$/.test(name)) return;
    const said = typeof version === 'string' ? version.trim() : '';
    const sdk = { ...(said && { version: said }), ...(target && { target }) };
    // An explicit SDK is imported twice, for its properties and for its targets.
    const key = JSON.stringify([name.toLowerCase(), sdk]);
    if (!found.has(key)) found.set(key, { name, ...sdk, line: lines.get(node) });
  };
  if (typeof project['@_Sdk'] === 'string') {
    for (const sdk of project['@_Sdk'].split(';')) {
      const [name, version = ''] = sdk.split('/').map((part) => part.trim());
      add(project, { name, version: /^min=/i.test(version) ? '' : version });
    }
  }
  for (const item of rows(project, 'Sdk'))
    add(item, { name: item['@_Name'], version: item['@_Version'] });
  for (const group of [project, ...rows(project, 'ImportGroup')]) {
    for (const item of rows(group, 'Import')) {
      const [outer, inner] = [condition(group), condition(item)];
      const target = outer !== false && inner !== false && both(outer, inner);
      if (typeof target === 'string')
        add(item, { name: item['@_Sdk'], version: item['@_Version'], target });
    }
  }
  return [...found.values()];
}

/**
 * The versions global.json gives the SDKs, by name without case. NuGet reads it with comments and trailing commas, and
 * takes none when it meets a syntax error. It stops after the section: here an error below it counts too.
 */
function sdkVersions(file: ProviderFile, provider: BaseProvider): Promise<Map<string, Sdk>> {
  return oncePerRun(provider, {
    key: `nuget:${file.fp}`,
    read: async () => {
      // Visual Studio can start the file with a byte order mark, an error for this parser and none for NuGet.
      const text = ((await provider.open(file.fp)) || '').replace(/^\uFEFF/, '');
      const errors: ParseError[] = [];
      const root = parseTree(text, errors, { allowTrailingComma: true });
      const section =
        root && errors.length === 0 ? findNodeAtLocation(root, [sdkGroup]) : undefined;
      const found = new Map<string, Sdk>();
      let [line, counted] = [1, 0];
      for (const entry of (section?.type === 'object' && section.children) || []) {
        const [name, version] = (entry.children ?? []).map((node) => node.value as unknown);
        const said = typeof version === 'string' ? version.trim() : '';
        // The entries come in the order of the text.
        line += text.slice(counted, entry.offset).split('\n').length - 1;
        counted = entry.offset;
        if (typeof name === 'string' && said)
          found.set(name.toLowerCase(), { name, version: said, line });
      }
      return found;
    },
  });
}

/** The versions NuGet takes for the SDKs that a project names without one: the nearest global.json's alone. */
async function pinnedSdks(file: ProviderFile, provider: BaseProvider): Promise<Map<string, Sdk>> {
  const pins = await nearestFile('global.json', { dir: path.dirname(file.fp), provider });
  return pins ? sdkVersions(pins, provider) : new Map<string, Sdk>();
}

function lockedPackages(content: string): Map<string, string> {
  const pinned = new Map<string, string>();
  let data: unknown;
  try {
    data = JSON.parse(content);
  } catch {
    return pinned;
  }
  if (!isRecord(data) || !isRecord(data.dependencies)) return pinned;
  for (const framework of Object.values(data.dependencies)) {
    if (!isRecord(framework)) continue;
    for (const [id, packageInfo] of Object.entries(framework)) {
      if (
        isRecord(packageInfo) &&
        packageInfo.type === 'Direct' &&
        typeof packageInfo.resolved === 'string'
      ) {
        pinned.set(id, packageInfo.resolved);
      }
    }
  }
  return pinned;
}

const centralFile = 'Directory.Packages.props';

// How MSBuild finds Directory.Packages.props and NuGet finds global.json: the first one in the folder or in one above it.
function nearestFile(
  name: string,
  { dir, provider }: { dir: string; provider: BaseProvider }
): Promise<ProviderFile | undefined> {
  return oncePerRun(provider, {
    key: `nearest:${name}:${dir}`,
    read: async () => {
      const files = await provider.listDir(dir);
      const found = files.find((file) => file.type === 'file' && file.name === name);
      const parent = path.dirname(dir);
      if (
        found ||
        parent === dir ||
        !insideProject(provider.basePath, { from: parent, target: '.' })
      )
        return found;
      return nearestFile(name, { dir: parent, provider });
    },
  });
}

/**
 * The packages one kind of item of Directory.Packages.props names. NuGet takes a `GlobalPackageReference` only with
 * central package management.
 */
async function centralPackages(
  props: ProviderFile,
  { tag, provider }: { tag: 'GlobalPackageReference' | 'PackageVersion'; provider: BaseProvider }
): Promise<Item[]> {
  const root = parseProjectXml((await provider.open(props.fp)) || '', {
    namespaces: msbuildNamespaces,
    preserveOrder: true,
  })?.Project;
  if (!isRecord(root)) return [];
  if (tag === 'GlobalPackageReference' && sets(root, ['ManagePackageVersionsCentrally', 'false']))
    return [];
  return packageItems(itemGroups(root), tag);
}

// A version in the nearest Directory.Packages.props is only evidence for an actual PackageReference in the
// consuming project.
async function centralVersions(
  file: ProviderFile,
  provider: BaseProvider
): Promise<Map<string, string>> {
  const props = await nearestFile(centralFile, {
    dir: path.dirname(file.fp),
    provider,
  });
  if (!props) return new Map();
  // Every project below its folder asks for the same file.
  return oncePerRun(provider, {
    key: `nuget:${props.fp}`,
    read: async () => {
      const versions = await centralPackages(props, { tag: 'PackageVersion', provider });
      return new Map(versions.map(({ name, version }) => [name.toLowerCase(), version]));
    },
  });
}

const projectFile = /\.(cs|fs|vb|vcx)proj$/i;

export const detectNugetComponent: ComponentMatcher = async (files, provider) => {
  const projects = files.filter((file) => file.type === 'file' && projectFile.test(file.name));
  const managed = new Set(projects.filter((file) => !file.name.toLowerCase().endsWith('.vcxproj')));
  const namedFile = (name: string): ProviderFile | undefined =>
    files.find((file) => file.type === 'file' && file.name.toLowerCase() === name);
  const legacy = namedFile('packages.config');
  const lock = namedFile('packages.lock.json');
  const central = files.find((file) => file.type === 'file' && file.name === centralFile);
  const pins = files.find((file) => file.type === 'file' && file.name === 'global.json');
  if (projects.length === 0 && !legacy && !lock && !central && !pins) return false;

  const pinned = lock
    ? lockedPackages((await provider.open(lock.fp)) || '')
    : new Map<string, string>();
  const installed = new Map<string, string>();
  if (legacy) {
    const xml = parseProjectXml((await provider.open(legacy.fp)) || '');
    for (const item of rows(xml?.packages, 'package')) {
      if (typeof item['@_id'] === 'string' && typeof item['@_version'] === 'string') {
        installed.set(item['@_id'], item['@_version']);
      }
    }
  }
  const payloads = [];
  const builders = new Payload({ name: null, folderPath: new Set<string>() });
  for (const file of projects) {
    let line: number | undefined;
    const lines = new WeakMap<object, number>();
    const project = parseProjectXml((await provider.open(file.fp)) || '', {
      namespaces: msbuildNamespaces,
      preserveOrder: true,
      onRoot: (at) => {
        line = at;
      },
      lines,
    })?.Project;
    if (project === undefined) continue;
    builders.path.add(file.fp);
    builders.addTech('msbuild', {
      reason: [`MSBuild project: ${projectPath(provider.basePath, file.fp)}`],
      evidence: [{ kind: 'file', value: file.name, path: file.fp, line }],
    });
    if (!isRecord(project) || !managed.has(file)) continue;
    const groups = [...itemGroups(project)];
    const references = packageItems(groups, 'PackageReference');
    const requirements = new Map(references.map(({ name, version }) => [name, version]));
    if (managed.size === 1) {
      const byId = new Map([...pinned].map(([id, version]) => [id.toLowerCase(), version]));
      for (const [id, version] of requirements) {
        const resolved = byId.get(id.toLowerCase());
        if (!version && resolved) requirements.set(id, resolved);
      }
    }
    if ([...requirements.values()].includes('')) {
      const versions = await centralVersions(file, provider);
      for (const [id, version] of requirements) {
        const supplied = versions.get(id.toLowerCase());
        if (!version && supplied) requirements.set(id, supplied);
      }
    }
    const payload = packageComponent(path.parse(file.name).name, {
      folderPath: file.fp,
      ecosystem: 'nuget',
      requirements,
      declared: new Map(),
      file: file.fp,
    });
    for (const reference of references)
      payload.declare({ type: 'nuget', path: file.fp, ...reference });
    payload.addTech('nuget', {
      reason: [`MSBuild project: ${projectPath(provider.basePath, file.fp)}`],
      evidence: [{ kind: 'file', value: file.name, path: file.fp }],
    });
    const where = projectPath(provider.basePath, file.fp);
    for (const [property, tech] of frameworkProperties) {
      if (!sets(project, [property, 'true'])) continue;
      payload.addTech(tech, {
        reason: [`MSBuild ${property}=true in ${where}`],
        evidence: [{ kind: 'file', value: file.name, path: file.fp }],
      });
    }
    for (const [tech, assembly] of referencedFrameworks(groups)) {
      payload.addTech(tech, {
        reason: [`MSBuild reference to ${assembly} in ${where}`],
        evidence: [{ kind: 'file', value: file.name, path: file.fp }],
      });
    }
    const sdks = projectSdks(project, lines);
    const versions = await pinnedSdks(file, provider);
    for (const sdk of sdks) {
      // NuGet resolves only a version. Without one the SDK is among those that the .NET SDK carries.
      const inherited = !sdk.version && versions.has(sdk.name.toLowerCase());
      if (sdk.version || inherited)
        payload.declare({
          type: 'nuget',
          path: file.fp,
          group: sdkGroup,
          ...sdk,
          ...(inherited && { inherited }),
        });
    }
    const frameworks = packageVersions(groups, 'FrameworkReference');
    if (
      typeof project['@_Sdk'] === 'string' &&
      project['@_Sdk']
        .split(';')
        .some((sdk) => sdk.split('/')[0].trim() === 'Microsoft.NET.Sdk.Web')
    ) {
      frameworks.set('Microsoft.AspNetCore.App', '');
    }
    payload.addDependencyTechs([...frameworks.keys(), ...sdks.map((sdk) => sdk.name)], {
      type: 'nuget',
      file: file.fp,
    });
    payloads.push(payload);
  }
  // packages.config is a manifest in its own right. Only an unambiguous
  // neighboring project owns its requirements. A lock alone contributes no declarations.
  if (legacy && installed.size > 0) {
    const owner = managed.size === 1 ? payloads[0] : undefined;
    if (owner) {
      owner.path.add(legacy.fp);
      for (const [name, version] of installed) {
        owner.declare({ type: 'nuget', name, version, path: legacy.fp });
        owner.dependencies.push(['nuget', name, version]);
      }
      owner.addDependencyTechs([...installed.keys()], { type: 'nuget', file: legacy.fp });
    } else {
      payloads.push(
        packageComponent(null, {
          folderPath: legacy.fp,
          ecosystem: 'nuget',
          requirements: installed,
          file: legacy.fp,
        })
      );
    }
  }
  if (payloads.length === 0 && lock && pinned.size > 0) {
    payloads.push(
      packageComponent(null, {
        folderPath: lock.fp,
        ecosystem: 'nuget',
        requirements: pinned,
        declared: new Map(),
        file: lock.fp,
      })
    );
  }
  if (central) {
    // Central package management gives each of them to every project below.
    const references = await centralPackages(central, { tag: 'GlobalPackageReference', provider });
    if (references.length > 0) {
      const everywhere = packageComponent(null, {
        folderPath: central.fp,
        ecosystem: 'nuget',
        requirements: new Map(references.map(({ name, version }) => [name, version])),
        declared: new Map(),
        file: central.fp,
      });
      for (const reference of references)
        everywhere.declare({ type: 'nuget', path: central.fp, ...reference });
      payloads.push(everywhere);
    }
  }
  const versions = pins ? await sdkVersions(pins, provider) : new Map<string, Sdk>();
  if (pins && versions.size > 0) {
    const table = new Payload({ name: null, folderPath: pins.fp });
    for (const pin of versions.values())
      table.declare({ type: 'nuget', path: pins.fp, group: sdkGroup, ...pin });
    payloads.push(table);
  }
  if (builders.path.size > 0) payloads.push(builders);
  return payloads.length > 0 ? payloads : false;
};
