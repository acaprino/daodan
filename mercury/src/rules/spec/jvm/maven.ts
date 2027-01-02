import path from 'node:path';

import { parseProjectXml } from '../../../common/xml.js';
import { insideProject, isRecord, oncePerRun } from '../packageManifest.js';

import type { BaseProvider } from '../../../provider/base.js';
import type { Dependency } from '../../../types/index.js';

type XmlElement = Record<string, unknown>;
type Pom = { artifactId: string } & XmlElement;
type Resolve = (value: unknown) => string;

function element(value: unknown): undefined | XmlElement {
  return isRecord(value) ? value : undefined;
}

function children(parent: undefined | XmlElement, key: string): XmlElement[] {
  const value = parent?.[key];
  return (Array.isArray(value) ? value : [value])
    .map((item) => element(item))
    .filter((item): item is XmlElement => !!item);
}

/** The entries of the `dependencyManagement` of a pom or of a profile. */
function managedEntries(holder: XmlElement): XmlElement[] {
  return children(element(element(holder.dependencyManagement)?.dependencies), 'dependency');
}

/** Maven imports the entries of type pom and scope import (`DefaultModelBuilder.importDependencyManagement`). */
function isImport(entry: XmlElement): boolean {
  return entry.type === 'pom' && entry.scope === 'import';
}

function stated(
  entry: XmlElement,
  { resolve, defaultGroup }: { resolve: Resolve; defaultGroup?: string }
): Dependency[] {
  const group = resolve(entry.groupId ?? defaultGroup);
  const artifact = resolve(entry.artifactId);
  return group && artifact ? [['maven', `${group}:${artifact}`, resolve(entry.version)]] : [];
}

function parsePom(content: string): null | Pom {
  const root = element(
    parseProjectXml(content, {
      namespaces: ['http://maven.apache.org/POM/4.0.0', 'http://maven.apache.org/POM/4.1.0'],
    })?.project
  );
  return typeof root?.artifactId === 'string' ? (root as Pom) : null;
}

/** How the values of `pom` read: `parents` are the poms it inherits from, nearest first. */
function resolver(pom: Pom, parents: Pom[] = []): Resolve {
  const parent = element(pom.parent);
  const model: [string, unknown][] = Object.entries({
    groupId: pom.groupId ?? parent?.groupId,
    artifactId: pom.artifactId,
    version: pom.version ?? parent?.version,
    'parent.groupId': parent?.groupId,
    'parent.artifactId': parent?.artifactId,
    'parent.version': parent?.version,
  });
  // Of two values with one name the last wins: here that is where Maven looks first
  // (`AbstractStringBasedModelInterpolator.createValueSources`), the model under its two prefixes, then the properties,
  // a pom's before its parent's, then the model with no prefix.
  const values = [
    ...model,
    ...[...parents.toReversed(), pom].flatMap(({ properties }) =>
      Object.entries(element(properties) ?? {})
    ),
    ...['project.', 'pom.'].flatMap((prefix) =>
      model.map(([name, value]): [string, unknown] => [prefix + name, value])
    ),
  ];
  const properties = Object.fromEntries(values);
  return (value) => {
    if (typeof value !== 'string') return '';
    let result = value;
    for (let depth = 0; result.includes('${') && depth < 16; depth++) {
      if (result.length > 1024) return '';
      // Set inside the callback, which TypeScript does not follow: typed wide on purpose.
      let unresolved = false as boolean;
      result = result.replaceAll(/\$\{([^}]+)\}/g, (_, key: string) => {
        const property = Object.hasOwn(properties, key) ? properties[key] : undefined;
        if (typeof property === 'string' && property.length <= 1024) return property;
        unresolved = true;
        return '';
      });
      if (unresolved) return '';
    }
    return result.length <= 1024 && !result.includes('$') ? result : '';
  };
}

/** What a pom declares, each list as it writes it. */
interface MavenProject {
  name: string;
  /** Its dependencies, plugins and extensions, and its parent, which is also `parent`. */
  dependencies: Dependency[];
  /** The BOMs it imports: each says the version of libraries that the project uses only where another element declares
   * them. */
  boms: Dependency[];
  /** Those a profile imports: they say it only for the builds that activate the profile. */
  conditionalBoms: Dependency[];
  parent?: Dependency;
}

export function mavenProject(content: string): MavenProject | null {
  const root = parsePom(content);
  if (!root) return null;
  const resolve = resolver(root);
  const dependencies: Dependency[] = [];
  const boms: Dependency[] = [];
  const conditionalBoms: Dependency[] = [];
  function add(entry: XmlElement, defaultGroup?: string): void {
    dependencies.push(...stated(entry, { resolve, defaultGroup }));
  }
  function addImports(holder: XmlElement, into: Dependency[]): void {
    for (const entry of managedEntries(holder).filter((item) => isImport(item)))
      into.push(...stated(entry, { resolve }));
  }
  const parent = element(root.parent);
  const inherited = parent ? stated(parent, { resolve }) : [];
  dependencies.push(...inherited);
  addImports(root, boms);
  for (const dependency of children(element(root.dependencies), 'dependency')) add(dependency);
  const build = element(root.build);
  for (const plugin of children(element(build?.plugins), 'plugin')) {
    add(plugin, 'org.apache.maven.plugins');
  }
  // Artifacts that Maven loads in the build, as its plugins (`Build.getExtensions`). A profile's `build` has none.
  for (const extension of children(element(build?.extensions), 'extension')) add(extension);
  // A profile's dependencies, imports and plugins are the project's when the profile is active (`-P`, a property, the JDK):
  // possible build targets, as the conditional item groups of MSBuild.
  for (const profile of children(element(root.profiles), 'profile')) {
    addImports(profile, conditionalBoms);
    for (const dependency of children(element(profile.dependencies), 'dependency')) add(dependency);
    for (const plugin of children(element(element(profile.build)?.plugins), 'plugin')) {
      add(plugin, 'org.apache.maven.plugins');
    }
  }
  return { name: root.artifactId, dependencies, boms, conditionalBoms, parent: inherited.at(0) };
}

/** The pom of a folder, parsed once for all the modules that inherit from it. */
async function pomIn(provider: BaseProvider, folder: string): Promise<null | Pom> {
  const files = await provider.listDir(folder);
  const file = files.find((f) => f.type === 'file' && f.name === 'pom.xml');
  if (!file) return null;
  return oncePerRun(provider, {
    key: `maven:${file.fp}`,
    read: async () => parsePom((await provider.open(file.fp)) ?? ''),
  });
}

/**
 * The parent of the pom in `folder`, with its folder, when the analysed copy holds it where Maven looks before any
 * repository (`DefaultModelBuilder.readParentLocally`): at `relativePath`, `../pom.xml` unless stated, a folder meaning
 * its pom.xml, and only under the coordinates that the pom states for it.
 */
async function localParent(
  provider: BaseProvider,
  { folder, pom }: { folder: string; pom: Pom }
): Promise<{ folder: string; pom: Pom } | null> {
  const parent = element(pom.parent);
  const relative = parent?.relativePath ?? '../pom.xml';
  if (!parent || typeof relative !== 'string' || !relative) return null;
  const target = path.resolve(folder, relative.replaceAll('\\', '/'));
  const above = path.basename(target) === 'pom.xml' ? path.dirname(target) : target;
  if (!insideProject(provider.basePath, { from: folder, target: above })) return null;
  const found = await pomIn(provider, above);
  if (!found) return null;
  const inherited = element(found.parent);
  const group = found.groupId ?? inherited?.groupId;
  const version = found.version ?? inherited?.version;
  const stands =
    group === parent.groupId &&
    found.artifactId === parent.artifactId &&
    (version === undefined || parent.version === undefined || version === parent.version);
  return stands ? { folder: above, pom: found } : null;
}

/**
 * What gives their version to the dependencies of the pom at `file`, in the order in which Maven takes it: the version
 * that the pom states, the entries that it and its parents manage, nearest first, the first parent that is not in the
 * analysed copy, the BOMs that they import. A version that these poms do not say is empty.
 */
export async function versionSources(provider: BaseProvider, file: string): Promise<Dependency[]> {
  const lineage = new Map<string, Pom>();
  let folder = path.resolve(path.dirname(file));
  let pom = await pomIn(provider, folder);
  while (pom && !lineage.has(folder)) {
    lineage.set(folder, pom);
    const parent = await localParent(provider, { folder, pom });
    pom = parent?.pom ?? null;
    folder = parent?.folder ?? folder;
  }
  const poms = [...lineage.values()];
  if (poms.length === 0) return [];
  const resolve = resolver(poms[0], poms.slice(1));
  const entries = poms.flatMap((each) => managedEntries(each));
  return [
    ...children(element(poms[0].dependencies), 'dependency').filter((entry) => 'version' in entry),
    ...entries.filter((entry) => !isImport(entry)),
    ...children(poms.at(-1), 'parent'),
    ...entries.filter((entry) => isImport(entry)),
  ].flatMap((entry) => stated(entry, { resolve }));
}
