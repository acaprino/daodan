import path from 'node:path';

import {
  gradleCatalog,
  gradleDependencies,
  gradlePluginVersions,
  gradleTestFrameworks,
} from './gradle.js';
import { mavenProject, versionSources } from './maven.js';
import { sbtDependencies } from './sbt.js';
import { Payload } from '../../../payload/index.js';
import { sourceText } from '../manifestTokens.js';
import { oncePerRun, projectPath } from '../packageManifest.js';

import type { TestFramework } from './gradle.js';
import type { BaseProvider, ProviderFile } from '../../../provider/base.js';
import type { Dependency } from '../../../types/index.js';
import type { ComponentMatcher } from '../../../types/rule.js';

const bootTestStarter = 'org.springframework.boot:spring-boot-starter-test';
// The test starters of the modules of Spring Boot, each on top of spring-boot-starter-test: 4.0 is the first to have them.
const bootModuleTestStarter =
  /^org\.springframework\.boot:spring-boot-starter-(?:[\w-]+-test|test-classic)$/;
// What gives spring-boot-starter-test its version: an entry for it, or the parent, the BOM or the Gradle plugin of Spring Boot.
const bootVersionSources = new Set([
  bootTestStarter,
  'org.springframework.boot:spring-boot-starter-parent',
  'org.springframework.boot:spring-boot-dependencies',
  'org.springframework.boot:org.springframework.boot.gradle.plugin',
]);

/**
 * The test starter of Spring Boot that brings JUnit Jupiter, when the build has one. spring-boot-starter-test held
 * JUnit 4 up to Spring Boot 2.1 and holds JUnit Jupiter from 2.2 (its pom at the tags v2.1.18.RELEASE and
 * v2.2.0.RELEASE), so it needs a known version: its own, or the one of the first source in `versions`, which are in the
 * order in which the build takes them.
 */
function bootJupiterStarter(deps: Dependency[], versions: Dependency[]): string | undefined {
  const given = versions.find(([, key]) => bootVersionSources.has(key))?.[2] ?? '';
  return deps.find(([, key, version]) => {
    if (key !== bootTestStarter) return bootModuleTestStarter.test(key);
    const release = /^(\d+)\.(\d+)(?:\D|$)/.exec(version || given);
    if (!release) return false;
    const [major, minor] = [Number(release[1]), Number(release[2])];
    return major > 2 || (major === 2 && minor >= 2);
  })?.[1];
}

function component(
  tool: 'gradle' | 'maven' | 'sbt',
  {
    name,
    file,
    deps,
    boms = [],
    conditionalBoms = [],
    parent,
    versions = [],
  }: {
    name: string;
    file: string;
    deps: Dependency[];
    boms?: Dependency[];
    conditionalBoms?: Dependency[];
    parent?: Dependency;
    /** What gives a version to the dependencies that state none, in the order in which the build takes it. */
    versions?: Dependency[];
  }
): Payload {
  const dependencies = [...new Map(deps.map((d) => [JSON.stringify(d), d])).values()];
  const pl = new Payload({ name, folderPath: file, dependencies });
  // `deps`, and not their distinct values: a pom can also depend on the artifact that is its parent.
  for (const dependency of deps) {
    const [, key, version] = dependency;
    const role = dependency === parent ? { role: 'parent' as const } : {};
    pl.declare({ type: 'maven', name: key, path: file, version, ...role });
  }
  for (const [, key, version] of [...boms, ...conditionalBoms])
    pl.declare({ type: 'maven', name: key, path: file, version, role: 'bom' });
  pl.addTech(tool, {
    reason: [`build manifest: ${path.basename(file)}`],
    evidence: [{ kind: 'file', value: path.basename(file), path: file }],
  });
  pl.addDependencyTechs(
    dependencies.map(([, key]) => key),
    { type: 'maven', file }
  );
  const starter = bootJupiterStarter(dependencies, versions);
  if (starter) {
    pl.addTech('junit-jupiter', {
      reason: [`${starter} brings JUnit Jupiter from Spring Boot 2.2`],
      evidence: [{ kind: 'package', value: starter, path: file }],
    });
  }
  return pl;
}

export const detectMaven: ComponentMatcher = async (files, provider) => {
  const pom = files.find((f) => f.type === 'file' && f.name === 'pom.xml');
  if (!pom) return false;
  const source = await provider.open(pom.fp);
  const project = source === null ? null : mavenProject(source);
  if (!project) return false;
  // The poms above are read only for the one dependency whose version decides a technology.
  const undecided = project.dependencies.some(
    ([, key, version]) => key === bootTestStarter && !version
  );
  return component('maven', {
    name: project.name,
    file: pom.fp,
    deps: project.dependencies,
    boms: project.boms,
    conditionalBoms: project.conditionalBoms,
    parent: project.parent,
    versions: undecided ? await versionSources(provider, pom.fp) : [],
  });
};

/** The version catalog of the Gradle build that `folder` belongs to, when `source`, a script of that build, names one. */
async function catalogOf(
  provider: BaseProvider,
  { source, folder, files }: { source: string; folder: string; files: ProviderFile[] }
): Promise<ReturnType<typeof gradleCatalog>> {
  const catalog = source.includes('libs.') ? await catalogFile(provider, { folder, files }) : null;
  return catalog ?? new Map<string, Dependency[]>();
}

/** The version catalog of the Gradle build that `folder` belongs to, or `null`. */
async function catalogFile(
  provider: BaseProvider,
  { folder, files }: { folder: string; files: ProviderFile[] }
): Promise<null | ReturnType<typeof gradleCatalog>> {
  const base = path.resolve(provider.basePath);
  let current = path.resolve(folder);
  let children = files;
  for (;;) {
    const relative = path.relative(base, current);
    if (relative === '..' || relative.startsWith(`..${path.sep}`) || path.isAbsolute(relative))
      return null;
    if (
      !relative ||
      children.some((f) => ['settings.gradle', 'settings.gradle.kts'].includes(f.name))
    ) {
      const gradleDir = children.find((f) => f.type === 'dir' && f.name === 'gradle');
      if (!gradleDir) return null;
      const gradleFiles = await provider.listDir(gradleDir.fp);
      const catalog = gradleFiles.find((f) => f.type === 'file' && f.name === 'libs.versions.toml');
      if (!catalog) return null;
      // Every module of the build asks for the same catalog.
      return oncePerRun(provider, {
        key: `gradle:${catalog.fp}`,
        read: async () => {
          const text = await provider.open(catalog.fp);
          return gradleCatalog(text ?? '');
        },
      });
    }
    const parent = path.dirname(current);
    if (parent === current) return null;
    current = parent;
    children = await provider.listDir(current);
  }
}

/**
 * What the root script of the Gradle build that `folder` belongs to says for the builds below it: the test framework
 * calls that it makes for them, and the versions of its plugins. Nothing when `folder` is the root itself or has no
 * root above it in the analysed copy.
 */
async function rootBuild(
  provider: BaseProvider,
  { folder, files }: { folder: string; files: ProviderFile[] }
): Promise<{
  file: ProviderFile;
  calls: Map<TestFramework, number>;
  plugins: Dependency[];
} | null> {
  const base = path.resolve(provider.basePath);
  const settings = (list: ProviderFile[]): boolean =>
    list.some((f) => ['settings.gradle', 'settings.gradle.kts'].includes(f.name));
  if (settings(files)) return null;
  let current = path.resolve(folder);
  for (;;) {
    const parent = path.dirname(current);
    const relative = path.relative(base, parent);
    if (parent === current || relative === '..' || relative.startsWith(`..${path.sep}`))
      return null;
    if (path.isAbsolute(relative)) return null;
    current = parent;
    const children = await provider.listDir(current);
    if (!settings(children)) continue;
    const build = children.find(
      (f) => f.type === 'file' && ['build.gradle', 'build.gradle.kts'].includes(f.name)
    );
    if (!build) return null;
    // Every module of the build asks for the same root script.
    const script = await oncePerRun(provider, {
      key: `gradle-root:${build.fp}`,
      read: async () => {
        const source = (await provider.open(build.fp)) ?? '';
        const catalog = await catalogOf(provider, {
          source,
          folder: path.dirname(build.fp),
          files: children,
        });
        return {
          calls: gradleTestFrameworks(source).shared,
          plugins: gradlePluginVersions(source, catalog),
        };
      },
    });
    return { file: build, ...script };
  }
}

export const detectGradle: ComponentMatcher = async (files, provider) => {
  const build = files.find(
    (f) => f.type === 'file' && ['build.gradle', 'build.gradle.kts'].includes(f.name)
  );
  if (!build) return false;
  const source = await provider.open(build.fp);
  if (source === null) return false;
  const folder = path.dirname(build.fp);
  const catalog = await catalogOf(provider, { source, folder, files });
  const deps = gradleDependencies(source, catalog);
  const root = await rootBuild(provider, { folder, files });
  const pl = component('gradle', {
    name: path.basename(folder) || 'Gradle project',
    file: build.fp,
    deps,
    versions: [...gradlePluginVersions(source, catalog), ...(root?.plugins ?? [])],
  });
  // The test task's framework, chosen in this script or, for its subprojects, in the root script of the build.
  const { own } = gradleTestFrameworks(source);
  const chosen = (method: TestFramework): { file: ProviderFile; line: number } | undefined => {
    const line = own.get(method);
    if (line !== undefined) return { file: build, line };
    const inherited = root?.calls.get(method);
    return root && inherited !== undefined ? { file: root.file, line: inherited } : undefined;
  };
  const testNG = chosen('useTestNG');
  if (testNG) {
    pl.addTech('testng', {
      reason: [
        `Gradle useTestNG() at ${projectPath(provider.basePath, testNG.file.fp)}:${testNG.line}`,
      ],
      evidence: [
        { kind: 'file', value: testNG.file.name, path: testNG.file.fp, line: testNG.line },
      ],
    });
  }
  // kotlin("test") resolves to the variant of the framework the test task uses: kotlin-test-junit5 for the
  // JUnit Platform, which brings JUnit Jupiter.
  const platform = chosen('useJUnitPlatform');
  if (platform && deps.some(([, name]) => name === 'org.jetbrains.kotlin:kotlin-test')) {
    pl.addTech('junit-jupiter', {
      reason: [
        `kotlin.test with Gradle useJUnitPlatform() at ${projectPath(provider.basePath, platform.file.fp)}:${platform.line}`,
      ],
      evidence: [
        { kind: 'file', value: platform.file.name, path: platform.file.fp, line: platform.line },
      ],
    });
  }
  return pl;
};

const sbtFile = /\.sbt$/;

// `build.sbt` is the project; the other `.sbt` files of its folder and of `project/` (plugins) add their module IDs.
export const detectSbt: ComponentMatcher = async (files, provider) => {
  const builds = files.filter((f) => f.type === 'file' && sbtFile.test(f.name));
  if (builds.length === 0) return false;
  const payloads: Payload[] = [];
  for (const file of builds) {
    const source = await sourceText(provider, file.fp);
    if (source === null) continue;
    const deps = sbtDependencies(source);
    if (file.name === 'build.sbt') {
      payloads.push(
        component('sbt', {
          name: path.basename(path.dirname(file.fp)) || 'sbt project',
          file: file.fp,
          deps,
        })
      );
    } else if (deps.length > 0) {
      const pl = new Payload({ name: null, folderPath: file.fp, dependencies: deps });
      for (const [, key, version] of deps)
        pl.declare({ type: 'maven', name: key, path: file.fp, version });
      pl.addDependencyTechs(
        deps.map(([, key]) => key),
        { type: 'maven', file: file.fp }
      );
      payloads.push(pl);
    }
  }
  return payloads.length > 0 ? payloads : false;
};
