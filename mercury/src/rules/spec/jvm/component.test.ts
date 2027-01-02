import { mkdir, mkdtemp, rm, writeFile } from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';

import { expect, test } from 'vitest';

import '../../../autoload.js';
import { gradleDependencies, gradleTestFrameworks } from './gradle.js';
import { mavenProject } from './maven.js';
import { analyser } from '../../../analyser/index.js';
import { flatten } from '../../../payload/helpers.js';
import { FakeProvider } from '../../../provider/fake.js';
import { FSProvider } from '../../../provider/fs.js';

import type { Dependency } from '../../../types/index.js';

test('recognizes Spring Boot in the Maven and Gradle modules that declare it', async () => {
  const root = await mkdtemp(path.join(os.tmpdir(), 'specfy-jvm-'));
  try {
    const pom = (
      id: string,
      group: string
    ): string => `<project xmlns="http://maven.apache.org/POM/4.0.0">
      <artifactId>${id}</artifactId><properties><boot.version>3.4.0</boot.version></properties>
      <dependencies><dependency><groupId>${group}</groupId><artifactId>spring-boot-starter-web</artifactId>
      <version>\${boot.version}</version></dependency></dependencies></project>`;
    const files = {
      'api/pom.xml': pom('api', 'org.springframework.boot'),
      'other/pom.xml': pom('other', 'org.example'),
      'settings.gradle.kts': 'rootProject.name = "services"',
      'build.gradle.kts': 'plugins { alias(libs.plugins.boot) apply false }',
      'gradle/libs.versions.toml':
        '[versions]\nboot="3.4.0"\n[plugins]\nboot={id="org.springframework.boot", version.ref="boot"}',
      'worker/build.gradle.kts': 'plugins { alias(libs.plugins.boot) }',
      'web/build.gradle':
        "dependencies { implementation 'org.springframework.boot:spring-boot-starter-web:3.4.0' }",
    };
    for (const [file, content] of Object.entries(files)) {
      const full = path.join(root, file);
      await mkdir(path.dirname(full), { recursive: true });
      await writeFile(full, content);
    }
    const result = await analyser({ provider: new FSProvider({ path: root }) });
    const components = result.childs.flatMap((pl) => [pl, ...pl.childs]);
    const spring = components.filter((pl) => pl.techs.has('spring-boot'));
    const paths = spring
      .flatMap((pl) => [...pl.path])
      .map((p) => path.relative(root, p).split(path.sep).join('/'));

    expect(paths.sort()).toStrictEqual([
      'api/pom.xml',
      'web/build.gradle',
      'worker/build.gradle.kts',
    ]);
    expect(components.find((pl) => pl.name === 'other')?.techs.has('maven')).toBe(true);
    expect(spring.find((pl) => pl.name === 'worker')?.techs.has('gradle')).toBe(true);
    expect(spring.find((pl) => pl.name === 'api')?.dependencies).toContainEqual([
      'maven',
      'org.springframework.boot:spring-boot-starter-web',
      '3.4.0',
    ]);
    expect(spring.find((pl) => pl.name === 'worker')?.dependencies).toContainEqual([
      'maven',
      'org.springframework.boot:org.springframework.boot.gradle.plugin',
      '3.4.0',
    ]);
  } finally {
    await rm(root, { recursive: true, force: true });
  }
});

test('reads local declarations and those of profiles without promoting POM defaults or examples', () => {
  expect(
    mavenProject(`<project><artifactId>app</artifactId>
    <parent><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-parent</artifactId><version>3</version></parent>
    <dependencyManagement><dependencies><dependency><groupId>x</groupId><artifactId>managed</artifactId></dependency>
    </dependencies></dependencyManagement><build><pluginManagement><plugins><plugin><artifactId>unused</artifactId></plugin>
    </plugins></pluginManagement><plugins><plugin><groupId>io.test</groupId><artifactId>used-plugin</artifactId></plugin></plugins></build>
    <profiles><profile><dependencies><dependency><groupId>x</groupId><artifactId>conditional</artifactId></dependency>
    </dependencies></profile></profiles><!-- <dependencies>unused</dependencies> --></project>`)
      ?.dependencies
  ).toStrictEqual([
    ['maven', 'org.springframework.boot:spring-boot-starter-parent', '3'],
    ['maven', 'io.test:used-plugin', ''],
    ['maven', 'x:conditional', ''],
  ]);
  expect(mavenProject('<project><artifactId>broken</artifactId>')).toBeNull();
});

test('keeps the BOMs a pom imports apart from its dependencies, and nothing of what they manage', () => {
  const project =
    mavenProject(`<project><artifactId>app</artifactId><properties><platform.group>org.invented</platform.group>
    <line>7.2</line><platform.version>\${line}.1</platform.version></properties>
    <dependencyManagement><dependencies>
      <dependency><groupId>\${platform.group}</groupId><artifactId>platform-bom</artifactId><version>\${platform.version}</version>
        <type>pom</type><scope>import</scope></dependency>
      <dependency><groupId>org.invented</groupId><artifactId>inherited-bom</artifactId><version>\${of.the.parent}</version>
        <type>pom</type><scope>import</scope></dependency>
      <dependency><groupId>\${of.the.parent}</groupId><artifactId>unnamed-bom</artifactId><version>1</version>
        <type>pom</type><scope>import</scope></dependency>
      <dependency><groupId>org.invented</groupId><artifactId>parts</artifactId><version>3</version><type>pom</type></dependency>
      <dependency><groupId>org.invented</groupId><artifactId>core</artifactId><version>4</version></dependency>
    </dependencies></dependencyManagement>
    <dependencies><dependency><groupId>org.invented</groupId><artifactId>core</artifactId></dependency></dependencies>
    <profiles><profile><dependencyManagement><dependencies><dependency><groupId>org.invented</groupId>
      <artifactId>next-bom</artifactId><version>8</version><type>pom</type><scope>import</scope></dependency>
    </dependencies></dependencyManagement></profile></profiles></project>`);

  expect(project?.boms).toStrictEqual([
    ['maven', 'org.invented:platform-bom', '7.2.1'],
    ['maven', 'org.invented:inherited-bom', ''],
  ]);
  expect(project?.conditionalBoms).toStrictEqual([['maven', 'org.invented:next-bom', '8']]);
  expect(project?.dependencies).toStrictEqual([['maven', 'org.invented:core', '']]);
});

// The order of Maven 3.10.0 (`AbstractStringBasedModelInterpolator.createValueSources`), as it gives it to this pom.
test.each([
  { prefix: 'project.', version: '4', shadowed: '4' },
  { prefix: 'pom.', version: '4', shadowed: '4' },
  { prefix: '', version: '4', shadowed: 'own' },
  { prefix: 'project.parent.', version: '3', shadowed: '3' },
  { prefix: 'pom.parent.', version: '3', shadowed: '3' },
  { prefix: 'parent.', version: '3', shadowed: 'own' },
])(
  'reads "$prefix" version from the coordinates of a pom and its parent, a bare name from a property first',
  ({ prefix, version, shadowed }) => {
    const boms = (properties: string): Dependency[] | undefined =>
      mavenProject(`<project><parent><groupId>org.invented</groupId><artifactId>platform-parent</artifactId>
    <version>3</version></parent><groupId>com.acme</groupId><artifactId>app</artifactId><version>4</version>${properties}
    <dependencyManagement><dependencies><dependency><groupId>\${${prefix}groupId}</groupId><artifactId>platform-bom</artifactId>
    <version>\${${prefix}version}</version><type>pom</type><scope>import</scope></dependency></dependencies>
    </dependencyManagement></project>`)?.boms;
    const name = `${prefix.endsWith('parent.') ? 'org.invented' : 'com.acme'}:platform-bom`;

    expect(boms('')).toStrictEqual([['maven', name, version]]);
    expect(boms(`<properties><${prefix}version>own</${prefix}version></properties>`)).toStrictEqual(
      [['maven', name, shadowed]]
    );
  }
);

test('gives a pom with no group and no version those of its parent', () => {
  const project =
    mavenProject(`<project><parent><groupId>org.invented</groupId><artifactId>platform-parent</artifactId>
    <version>3</version></parent><artifactId>app</artifactId><dependencies><dependency><groupId>\${project.groupId}</groupId>
    <artifactId>core</artifactId><version>\${project.version}</version></dependency></dependencies></project>`);

  expect(project?.dependencies).toStrictEqual([
    ['maven', 'org.invented:platform-parent', '3'],
    ['maven', 'org.invented:core', '3'],
  ]);
});

test('takes a property that names itself, or a text that is too long, for no value', () => {
  const long = 'x'.repeat(1025);
  const project =
    mavenProject(`<project><artifactId>app</artifactId><properties><a>\${b}</a><b>\${a}</b><long>${long}</long>
    </properties><dependencies>${['${a}', '${long}', long, long.slice(1)]
      .map(
        (version) =>
          `<dependency><groupId>org.invented</groupId><artifactId>core</artifactId><version>${version}</version></dependency>`
      )
      .join('')}</dependencies></project>`);

  expect(project?.dependencies.map((dependency) => dependency[2])).toStrictEqual([
    '',
    '',
    '',
    long.slice(1),
  ]);
});

test('does not write out a long property each time that a text names it', () => {
  // Written out, this version would be longer than a string can be.
  const project =
    mavenProject(`<project><artifactId>app</artifactId><properties><a>${'x'.repeat(2 ** 22)}</a></properties>
    <dependencies><dependency><groupId>org.invented</groupId><artifactId>core</artifactId>
    <version>${'${a}'.repeat(200)}</version></dependency></dependencies></project>`);

  expect(project?.dependencies).toStrictEqual([['maven', 'org.invented:core', '']]);
});

test('imports only an entry of type pom and scope import', () => {
  const project =
    mavenProject(`<project><artifactId>app</artifactId><dependencyManagement><dependencies>
    ${['<type>pom</type>', '<scope>import</scope>', '<type>jar</type><scope>import</scope>']
      .map(
        (fields) =>
          `<dependency><groupId>org.invented</groupId><artifactId>parts</artifactId><version>1</version>${fields}</dependency>`
      )
      .join('')}</dependencies></dependencyManagement></project>`);

  expect(project?.boms).toStrictEqual([]);
});

test('takes an extension of the build as it takes a plugin, and not the flag of a plugin', () => {
  const project =
    mavenProject(`<project><artifactId>app</artifactId><build><extensions><extension><groupId>org.invented</groupId>
    <artifactId>os-extension</artifactId><version>1.7</version></extension></extensions><plugins><plugin>
    <groupId>org.invented</groupId><artifactId>flagged-plugin</artifactId><version>2</version><extensions>true</extensions>
    </plugin></plugins></build></project>`);

  expect(project?.dependencies).toStrictEqual([
    ['maven', 'org.invented:flagged-plugin', '2'],
    ['maven', 'org.invented:os-extension', '1.7'],
  ]);
});

test('a BOM is a declaration with its role, no technology, and the Spring Boot version of its build', async () => {
  const root = await mkdtemp(path.join(os.tmpdir(), 'specfy-jvm-'));
  try {
    const pom = (
      id: string,
      { version, dependency }: { version: string; dependency: string }
    ): string => `<project><artifactId>${id}</artifactId>
      <dependencyManagement><dependencies><dependency><groupId>org.springframework.boot</groupId>
      <artifactId>spring-boot-dependencies</artifactId><version>${version}</version><type>pom</type><scope>import</scope>
      </dependency></dependencies></dependencyManagement><dependencies>${dependency}</dependencies></project>`;
    const starter =
      '<dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-test</artifactId></dependency>';
    // The same pom with its import inside a profile, under a parent of Spring Boot that is on JUnit Jupiter.
    const profile = (text: string): string =>
      text
        .replace(
          '<dependencyManagement>',
          `<parent><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-parent</artifactId>
          <version>3.3.0</version></parent><profiles><profile><id>legacy</id><dependencyManagement>`
        )
        .replace('</dependencyManagement>', '</dependencyManagement></profile></profiles>');
    const before = { version: '2.1.9.RELEASE', dependency: starter };
    const files = {
      'unused/pom.xml': pom('unused', { version: '3.4.0', dependency: '' }),
      'before/pom.xml': pom('before', before),
      'after/pom.xml': pom('after', { version: '2.2.0.RELEASE', dependency: starter }),
      'legacy/pom.xml': profile(pom('legacy', before)),
    };
    for (const [file, content] of Object.entries(files)) {
      const full = path.join(root, file);
      await mkdir(path.dirname(full), { recursive: true });
      await writeFile(full, content);
    }
    const result = await analyser({ provider: new FSProvider({ path: root }) });
    const named = (name: string): (typeof result)['childs'][number] | undefined =>
      result.childs.flatMap((pl) => [pl, ...pl.childs]).find((pl) => pl.name === name);

    expect([...(named('unused')?.techs ?? [])]).toStrictEqual(['maven']);
    expect(named('unused')?.dependencies).toStrictEqual([]);
    expect(named('unused')?.toJson(root, true).declarations).toStrictEqual([
      {
        type: 'maven',
        name: 'org.springframework.boot:spring-boot-dependencies',
        path: 'unused/pom.xml',
        source: 'stack-analyser',
        version: '3.4.0',
        role: 'bom',
      },
    ]);
    expect(named('before')?.techs.has('junit-jupiter')).toBe(false);
    expect(named('after')?.techs.has('junit-jupiter')).toBe(true);
    // No build has activated the profile: its BOM is a declaration, and the release stays the parent's.
    expect(named('legacy')?.techs.has('junit-jupiter')).toBe(true);
    expect(
      named('legacy')
        ?.toJson(root, true)
        .declarations?.map(({ name, version, role }) => [name, version, role])
    ).toContainEqual(['org.springframework.boot:spring-boot-dependencies', '2.1.9.RELEASE', 'bom']);
  } finally {
    await rm(root, { recursive: true, force: true });
  }
});

test('the parent of a pom is a declaration with its role that still names the technology of its build', async () => {
  const provider = new FakeProvider({
    paths: { '/': ['pom.xml'] },
    files: {
      '/pom.xml': `<project><parent><groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-parent</artifactId><version>3.4.0</version></parent><artifactId>shop</artifactId>
        <dependencies><dependency><groupId>org.invented</groupId><artifactId>till</artifactId><version>1</version>
        </dependency></dependencies></project>`,
    },
  });
  const result = flatten(await analyser({ provider }), { merge: true });

  expect(result.techs).toContain('spring-boot');
  expect(
    result.toJson('/', true).declarations?.map(({ name, version, role }) => [name, version, role])
  ).toStrictEqual([
    ['org.springframework.boot:spring-boot-starter-parent', '3.4.0', 'parent'],
    ['org.invented:till', '1', undefined],
  ]);
});

test('a dependency or a BOM of the same name as the parent of its pom is a declaration of its own', async () => {
  const same =
    '<groupId>org.invented</groupId><artifactId>platform</artifactId><version>1</version>';
  const provider = new FakeProvider({
    paths: { '/': ['pom.xml'] },
    files: {
      '/pom.xml': `<project><parent>${same}</parent><artifactId>shop</artifactId><dependencyManagement><dependencies>
        <dependency>${same}<type>pom</type><scope>import</scope></dependency><dependency>${same.replace('>1<', '>2<')}<type>pom</type>
        <scope>import</scope></dependency></dependencies></dependencyManagement>
        <dependencies><dependency>${same}<type>pom</type></dependency></dependencies></project>`,
    },
  });
  const result = flatten(await analyser({ provider }), { merge: true });

  expect(
    result.toJson('/', true).declarations?.map(({ name, version, role }) => [name, version, role])
  ).toStrictEqual([
    ['org.invented:platform', '1', 'parent'],
    ['org.invented:platform', '1', undefined],
    ['org.invented:platform', '1', 'bom'],
    ['org.invented:platform', '2', 'bom'],
  ]);
});

test('reads literal Gradle dependencies and skips unapplied plugins and non-dependency strings', () => {
  expect(
    gradleDependencies(
      `plugins {
    id("org.example.actual") version "1"
    id("org.springframework.boot") version "3" apply false
    id("org.example.unused").version("2")
      .apply(false)
  }
  val docs = """dependencies { implementation("group:in-docs:1") }"""
  // implementation("group:comment:2")
  dependencies {
    implementation(
      "com.example:core:2"
    )
    constraints { implementation("group:constraint:3") }
    if (enabled)
      implementation("group:conditional:3")
    else
      implementation("group:alternative:4")
    println("group:printed:4")
    implementation("group:prefix" + suffix)
    testImplementation group: 'another.group', name: 'test', version: '1'
    /* api("group:comment:1") */
  }
  subprojects { dependencies { implementation("child:only:1") } }`,
      new Map()
    )
  ).toStrictEqual([
    ['maven', 'org.example.actual:org.example.actual.gradle.plugin', '1'],
    ['maven', 'com.example:core', '2'],
    ['maven', 'group:conditional', '3'],
    ['maven', 'group:alternative', '4'],
    ['maven', 'another.group:test', '1'],
  ]);
});

test('reads the Kotlin DSL kotlin(module) notation as org.jetbrains.kotlin:kotlin-<module>', () => {
  expect(
    gradleDependencies(
      `kotlin {
    sourceSets {
      commonTest.dependencies { implementation(kotlin("test")) }
    }
  }
  dependencies {
    implementation(kotlin("stdlib", "2.0.21"))
    implementation(kotlin("reflect", kotlinVersion))
    testImplementation(kotlin("test-junit5", "$kotlinVersion"))
    implementation(kotlin(name))
  }`,
      new Map()
    )
  ).toStrictEqual([
    ['maven', 'org.jetbrains.kotlin:kotlin-test', ''],
    ['maven', 'org.jetbrains.kotlin:kotlin-stdlib', '2.0.21'],
    ['maven', 'org.jetbrains.kotlin:kotlin-reflect', ''],
    ['maven', 'org.jetbrains.kotlin:kotlin-test-junit5', ''],
  ]);
});

test('finds the test framework a Gradle test task chooses, not a comment or a string', () => {
  const { own, shared } = gradleTestFrameworks(
    `// useTestNG()
  val note = "useJUnitPlatform()"
  tasks.test {
    useJUnitPlatform()
  }
  tasks.register<Test>("slow") { useJUnitPlatform { includeTags("slow") } }
  subprojects {
    test.useTestNG() {
      suites("testng.xml")
    }
  }`
  );

  expect([...own]).toStrictEqual([['useJUnitPlatform', 4]]);
  // Only the call inside `subprojects` chooses for the builds below the root.
  expect([...shared]).toStrictEqual([['useTestNG', 8]]);
});

test('gives TestNG for useTestNG(), and JUnit Jupiter for kotlin.test on the JUnit Platform only', async () => {
  const root = await mkdtemp(path.join(os.tmpdir(), 'specfy-jvm-'));
  try {
    const files = {
      'settings.gradle.kts': 'include("ng", "kt", "platform", "child")',
      'build.gradle.kts':
        'allprojects {\n  tasks.withType<Test> { useJUnitPlatform() }\n}\ntasks.test { useTestNG() }',
      'child/build.gradle.kts': 'dependencies { testImplementation(kotlin("test")) }',
      'ng/build.gradle.kts': 'tasks.test {\n  useTestNG()\n}',
      'kt/build.gradle.kts':
        'dependencies { testImplementation(kotlin("test")) }\ntasks.test { useJUnitPlatform() }',
      'platform/build.gradle.kts':
        'dependencies { testImplementation("io.kotest:kotest-runner-junit5:5.9.1") }\n' +
        'tasks.test { useJUnitPlatform() }',
    };
    for (const [file, content] of Object.entries(files)) {
      const full = path.join(root, file);
      await mkdir(path.dirname(full), { recursive: true });
      await writeFile(full, content);
    }
    const result = await analyser({ provider: new FSProvider({ path: root }) });
    const components = result.childs.flatMap((pl) => [pl, ...pl.childs]);
    const named = (name: string): Set<string> =>
      components.find((pl) => pl.name === name)?.techs ?? new Set();

    expect(named('ng').has('testng')).toBe(true);
    expect(named('kt').has('kotlin-test')).toBe(true);
    expect(named('kt').has('junit-jupiter')).toBe(true);
    expect(named('platform').has('junit-jupiter')).toBe(false);
    // The root's allprojects block chooses the JUnit Platform for child; its own useTestNG() stays its own.
    expect(named('child').has('junit-jupiter')).toBe(true);
    expect(named('child').has('testng')).toBe(false);
    expect(
      components
        .flatMap((pl) => [...pl.reason].filter((reason) => reason.includes('Gradle use')))
        .sort()
    ).toStrictEqual([
      'Gradle useTestNG() at build.gradle.kts:4',
      'Gradle useTestNG() at ng/build.gradle.kts:2',
      'kotlin.test with Gradle useJUnitPlatform() at build.gradle.kts:2',
      'kotlin.test with Gradle useJUnitPlatform() at kt/build.gradle.kts:2',
    ]);
  } finally {
    await rm(root, { recursive: true, force: true });
  }
});

const boot = 'org.springframework.boot';
const starterTest = `<dependencies><dependency><groupId>${boot}</groupId>
  <artifactId>spring-boot-starter-test</artifactId><scope>test</scope></dependency></dependencies>`;
const starterAt = (version: string): string =>
  starterTest.replace('<scope>', `<version>${version}</version><scope>`);
const bootParent = (version: string): string =>
  `<parent><groupId>${boot}</groupId><artifactId>spring-boot-starter-parent</artifactId>
  <version>${version}</version></parent>`;
const managed = (...entries: string[]): string =>
  `<dependencyManagement><dependencies>${entries.join('')}</dependencies></dependencyManagement>`;
const bootBom = (version: string): string =>
  managed(`<dependency><groupId>${boot}</groupId><artifactId>spring-boot-dependencies</artifactId>
  <version>${version}</version><type>pom</type><scope>import</scope></dependency>`);
const shopPom = (id: string, body: string): string =>
  `<project><groupId>com.shop</groupId><artifactId>${id}</artifactId><version>1</version>${body}</project>`;
const shopParent = (id: string, relativePath = ''): string =>
  `<parent><groupId>com.shop</groupId><artifactId>${id}</artifactId><version>1</version>${relativePath}</parent>`;

/** The modules of a project made of `files` that show `tech`, by name. */
async function modulesWith(
  tech: 'junit-jupiter' | 'mockito',
  files: Record<string, string>
): Promise<string[]> {
  const root = await mkdtemp(path.join(os.tmpdir(), 'specfy-jvm-'));
  try {
    for (const [file, content] of Object.entries(files)) {
      const full = path.join(root, file);
      await mkdir(path.dirname(full), { recursive: true });
      await writeFile(full, content);
    }
    const result = await analyser({ provider: new FSProvider({ path: root }) });
    return result.childs
      .flatMap((pl) => [pl, ...pl.childs])
      .filter((pl) => pl.techs.has(tech))
      .map((pl) => pl.name)
      .sort();
  } finally {
    await rm(root, { recursive: true, force: true });
  }
}

test('gives JUnit Jupiter for a Spring Boot test starter only from Spring Boot 2.2', async () => {
  const files = {
    'legacy/pom.xml': shopPom('legacy', bootParent('1.5.22.RELEASE') + starterTest),
    'vintage/pom.xml': shopPom('vintage', bootParent('2.1.4.RELEASE') + starterTest),
    'first/pom.xml': shopPom('first', bootParent('2.2.0.RELEASE') + starterTest),
    'current/pom.xml': shopPom('current', bootParent('3.4.0') + starterTest),
    // The company's parent is not in the copy, so nothing says which Spring Boot this module has.
    'unknown/pom.xml': shopPom('unknown', shopParent('company') + starterTest),
    // Spring Boot 4 is the first with a test starter for each module.
    'modules/pom.xml': shopPom(
      'modules',
      shopParent('company') + starterTest.replace('starter-test', 'starter-webmvc-test')
    ),
    'gradle/build.gradle.kts':
      `plugins { id("${boot}") version "2.0.9.RELEASE" }\n` +
      `dependencies { testImplementation("${boot}:spring-boot-starter-test") }`,
  };

  await expect(modulesWith('junit-jupiter', files)).resolves.toStrictEqual([
    'current',
    'first',
    'modules',
  ]);
  await expect(modulesWith('mockito', files)).resolves.toStrictEqual([
    'current',
    'first',
    'gradle',
    'legacy',
    'modules',
    'unknown',
    'vintage',
  ]);
});

test('reads the Spring Boot version of a Maven module in the poms it inherits from', async () => {
  const inBase = shopParent('base', '<relativePath>../base</relativePath>');
  const files = {
    'old/pom.xml': shopPom('old', bootParent('2.1.18.RELEASE')),
    'old/orders/pom.xml': shopPom('old-orders', shopParent('old') + starterTest),
    'new/pom.xml': shopPom('new', bootParent('3.5.0')),
    'new/orders/pom.xml': shopPom('new-orders', shopParent('new') + starterTest),
    // The BOM one pom above, its version in a property two poms above, and a module with a value of its own.
    'shop/pom.xml': shopPom(
      'shop',
      '<properties><boot.version>3.4.1</boot.version><old>2.1.18.RELEASE</old></properties>'
    ),
    'shop/base/pom.xml': shopPom('base', shopParent('shop') + bootBom(`\${boot.version}`)),
    'shop/orders/pom.xml': shopPom('bom-orders', inBase + starterTest),
    'shop/billing/pom.xml': shopPom(
      'bom-billing',
      `${inBase}<properties><boot.version>2.1.18.RELEASE</boot.version></properties>${starterTest}`
    ),
    // A version that the module states with a property from above, where a BOM gives another and where nothing else does.
    'shop/invoices/pom.xml': shopPom('bom-invoices', inBase + starterAt(`\${old}`)),
    'plain/pom.xml': shopPom('plain', '<properties><boot>3.5.0</boot></properties>'),
    'plain/orders/pom.xml': shopPom('plain-orders', shopParent('plain') + starterAt(`\${boot}`)),
    // What a pom manages itself wins over its parent, and the parent over a BOM.
    'held/pom.xml': shopPom(
      'held',
      bootParent('3.5.0') +
        managed(`<dependency><groupId>${boot}</groupId><artifactId>spring-boot-starter-test</artifactId>
        <version>2.1.18.RELEASE</version></dependency>`)
    ),
    'held/orders/pom.xml': shopPom('held-orders', shopParent('held') + starterTest),
    'mixed/pom.xml': shopPom('mixed', bootParent('2.1.18.RELEASE') + bootBom('3.5.0')),
    'mixed/orders/pom.xml': shopPom('mixed-orders', shopParent('mixed') + starterTest),
    // The pom above is not the parent that the module states, or the module looks for its parent in a repository.
    'moved/pom.xml': shopPom('moved', bootParent('3.5.0')),
    'moved/orders/pom.xml': shopPom('moved-orders', shopParent('company') + starterTest),
    'moved/billing/pom.xml': shopPom(
      'moved-billing',
      shopParent('moved', '<relativePath/>') + starterTest
    ),
    // Two poms that name each other as parent.
    'loop/pom.xml': shopPom(
      'loop',
      shopParent('knot', '<relativePath>knot</relativePath>') + starterTest
    ),
    'loop/knot/pom.xml': shopPom('knot', shopParent('loop')),
  };

  await expect(modulesWith('junit-jupiter', files)).resolves.toStrictEqual([
    'bom-orders',
    'new-orders',
    'plain-orders',
  ]);
});

test('reads the Spring Boot version of a Gradle module in the plugins of its root build', async () => {
  const tests = `dependencies { testImplementation("${boot}:spring-boot-starter-test") }`;
  const files = {
    'old/settings.gradle': "include 'old-orders'",
    'old/build.gradle': `plugins { id '${boot}' version '2.1.18.RELEASE' apply false }`,
    'old/old-orders/build.gradle.kts': `plugins { id("${boot}") }\n${tests}`,
    'new/settings.gradle.kts': 'include("new-orders")',
    'new/gradle/libs.versions.toml': `[plugins]\nboot = "${boot}:3.5.0"`,
    'new/build.gradle.kts': 'plugins { alias(libs.plugins.boot) apply false }',
    'new/new-orders/build.gradle.kts': `plugins { id("${boot}") }\n${tests}`,
    // A dependency of the root is its own: it says nothing of the module.
    'unknown/settings.gradle.kts': 'include("unknown-orders")',
    'unknown/build.gradle.kts': tests.replace('starter-test', 'starter-test:3.5.0'),
    'unknown/unknown-orders/build.gradle.kts': `plugins { id("${boot}") }\n${tests}`,
  };

  await expect(modulesWith('junit-jupiter', files)).resolves.toStrictEqual([
    'new-orders',
    'unknown',
  ]);
});
