import { parseProjectXml } from '../../../common/xml.js';
import { isRecord } from '../packageManifest.js';

import type { Dependency } from '../../../types/index.js';

type XmlElement = Record<string, unknown>;

function element(value: unknown): undefined | XmlElement {
  return isRecord(value) ? value : undefined;
}

function children(parent: undefined | XmlElement, key: string): XmlElement[] {
  const value = parent?.[key];
  return (Array.isArray(value) ? value : [value])
    .map((item) => element(item))
    .filter((item): item is XmlElement => !!item);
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
  const root = element(
    parseProjectXml(content, {
      namespaces: ['http://maven.apache.org/POM/4.0.0', 'http://maven.apache.org/POM/4.1.0'],
    })?.project
  );
  if (!root || typeof root.artifactId !== 'string') return null;
  const parent = element(root.parent);
  const model: XmlElement = {
    groupId: root.groupId ?? parent?.groupId,
    artifactId: root.artifactId,
    version: root.version ?? parent?.version,
    'parent.groupId': parent?.groupId,
    'parent.artifactId': parent?.artifactId,
    'parent.version': parent?.version,
  };
  // Where Maven looks first wins (`AbstractStringBasedModelInterpolator.createValueSources`): the model under its two
  // prefixes, the properties, the model with no prefix.
  const properties: XmlElement = {
    ...model,
    ...element(root.properties),
    ...Object.fromEntries(
      Object.entries(model).flatMap(([name, value]) => [
        [`project.${name}`, value],
        [`pom.${name}`, value],
      ])
    ),
  };
  function resolve(value: unknown): string {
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
  }

  function stated(entry: XmlElement, defaultGroup?: string): Dependency[] {
    const group = resolve(entry.groupId ?? defaultGroup);
    const artifact = resolve(entry.artifactId);
    return group && artifact ? [['maven', `${group}:${artifact}`, resolve(entry.version)]] : [];
  }

  const dependencies: Dependency[] = [];
  const boms: Dependency[] = [];
  const conditionalBoms: Dependency[] = [];
  function add(entry: XmlElement, defaultGroup?: string): void {
    dependencies.push(...stated(entry, defaultGroup));
  }
  // Maven imports the entries of type pom and scope import (`DefaultModelBuilder.importDependencyManagement`).
  function addImports(holder: XmlElement, into: Dependency[]): void {
    const managed = element(element(holder.dependencyManagement)?.dependencies);
    for (const entry of children(managed, 'dependency')) {
      if (entry.type === 'pom' && entry.scope === 'import') into.push(...stated(entry));
    }
  }
  const inherited = parent ? stated(parent) : [];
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
