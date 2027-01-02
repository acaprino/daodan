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

// Keep declarations for possible build targets. Only a literal guard can exclude an entire branch.
function condition(item: Record<string, unknown>): boolean | undefined {
  const raw = item['@_Condition'];
  if (raw === undefined || raw === '') return true;
  // An attribute is always text; anything else is not a literal guard.
  if (typeof raw !== 'string') return undefined;
  const value = raw.trim().toLowerCase();
  if (value === 'false' || value === "'false'") return false;
  if (value === 'true' || value === "'true'") return true;
  return undefined;
}

interface ItemGroup {
  node: Record<string, unknown>;
  unconditional: boolean;
}

function* itemGroups(project: Record<string, unknown>, certain = true): Generator<ItemGroup> {
  for (const [tag, node] of xmlChildren(project)) {
    if (!isRecord(node)) continue;
    if (tag === 'ItemGroup') {
      const guard = condition(node);
      if (guard !== false) yield { node, unconditional: certain && guard === true };
    } else if (tag === 'Choose') {
      let certainBranch = certain;
      for (const [kind, branch] of xmlChildren(node)) {
        if (!isRecord(branch) || (kind !== 'When' && kind !== 'Otherwise')) continue;
        const guard = kind === 'Otherwise' ? true : condition(branch);
        if (guard === false) continue;
        yield* itemGroups(branch, certainBranch && guard === true);
        if (guard === true) break;
        certainBranch = false;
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

// Only a literal, unconditional project property opts in. A target or a conditional
// branch can conflict with that declaration, but cannot establish it.
function enables(project: Record<string, unknown>, property: string): boolean {
  const wanted = property.toLowerCase();
  const pending = [project];
  let declared = false;
  for (let container = pending.pop(); container !== undefined; container = pending.pop()) {
    for (const group of rows(container, 'PropertyGroup')) {
      for (const [name, values] of Object.entries(group)) {
        if (name.toLowerCase() !== wanted) continue;
        for (const value of Array.isArray(values) ? (values as unknown[]) : [values]) {
          const literal = isRecord(value) ? value['#text'] : value;
          if (typeof literal !== 'string' || literal.toLowerCase() !== 'true') return false;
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

function packageVersions(groups: Iterable<ItemGroup>, tag: string): Map<string, string> {
  const result = new Map<string, [string, string]>();
  for (const group of groups) {
    for (const item of rows(group.node, tag)) {
      const guard = condition(item);
      if (guard === false) continue;
      const removed = item['@_Remove'];
      if (typeof removed === 'string' && group.unconditional && guard === true) {
        for (const name of removed.split(';')) result.delete(itemName(tag, name).toLowerCase());
      }
      const include = item['@_Include'];
      if (typeof include !== 'string') continue;
      const version =
        item['@_VersionOverride'] ?? item.VersionOverride ?? item['@_Version'] ?? item.Version;
      for (const part of include.split(';')) {
        const id = itemName(tag, part);
        if (/^[\w.-]+$/.test(id))
          result.set(id.toLowerCase(), [id, typeof version === 'string' ? version : '']);
      }
    }
  }
  return new Map(result.values());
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
    const sdk = {
      ...(typeof version === 'string' && version && { version }),
      ...(target && { target }),
    };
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
      const nodes = [group, item].filter((node) => condition(node) !== true);
      if (nodes.some((node) => condition(node) === false)) continue;
      const guards = nodes.map((node) => String(node['@_Condition']));
      const target = guards.length > 1 ? `(${guards.join(') and (')})` : guards[0];
      add(item, { name: item['@_Sdk'], version: item['@_Version'], target });
    }
  }
  return [...found.values()];
}

/** The versions global.json gives the SDKs, by name without case. NuGet reads it with comments and trailing commas. */
function sdkVersions(file: ProviderFile, provider: BaseProvider): Promise<Map<string, Sdk>> {
  return oncePerRun(provider, {
    key: `nuget:${file.fp}`,
    read: async () => {
      const text = (await provider.open(file.fp)) || '';
      const root = parseTree(text, undefined, { allowTrailingComma: true });
      const section = root && findNodeAtLocation(root, [sdkGroup]);
      const found = new Map<string, Sdk>();
      for (const entry of (section?.type === 'object' && section.children) || []) {
        const [name, version] = (entry.children ?? []).map((node) => node.value as unknown);
        if (typeof name === 'string' && typeof version === 'string' && version) {
          const line = text.slice(0, entry.offset).split('\n').length;
          found.set(name.toLowerCase(), { name, version, line });
        }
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

/** The packages one kind of item of Directory.Packages.props names. */
async function centralPackages(
  props: ProviderFile,
  { tag, provider }: { tag: 'GlobalPackageReference' | 'PackageVersion'; provider: BaseProvider }
): Promise<Map<string, string>> {
  const root = parseProjectXml((await provider.open(props.fp)) || '', {
    namespaces: msbuildNamespaces,
    preserveOrder: true,
  })?.Project;
  return isRecord(root) ? packageVersions(itemGroups(root), tag) : new Map<string, string>();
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
      return new Map([...versions].map(([name, version]) => [name.toLowerCase(), version]));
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
    const requirements = packageVersions(groups, 'PackageReference');
    const declared = new Map(requirements);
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
      declared,
      file: file.fp,
    });
    payload.addTech('nuget', {
      reason: [`MSBuild project: ${projectPath(provider.basePath, file.fp)}`],
      evidence: [{ kind: 'file', value: file.name, path: file.fp }],
    });
    const where = projectPath(provider.basePath, file.fp);
    for (const [property, tech] of frameworkProperties) {
      if (!enables(project, property)) continue;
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
    const requirements = await centralPackages(central, {
      tag: 'GlobalPackageReference',
      provider,
    });
    if (requirements.size > 0)
      payloads.push(
        packageComponent(null, {
          folderPath: central.fp,
          ecosystem: 'nuget',
          requirements,
          file: central.fp,
        })
      );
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
