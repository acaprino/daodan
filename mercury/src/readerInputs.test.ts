import { expect, test } from 'vitest';

import './autoload.js';
import { patternOf } from './catalogue.js';
import { lockfiles } from './lockfiles.js';
import { managerCatalogue } from './managerFiles.js';
import { readerInputs } from './readerInputs.js';
import { registeredRules } from './register.js';
import { selects } from './tests/openedFiles.js';

import type { FileSelector } from './types/rule.js';

test('exports what every reader opens, whether or not a file rule names it too', () => {
  const inputs = readerInputs(registeredRules);
  for (const name of [
    'Gemfile.lock',
    'gems.locked',
    'mix.lock',
    'pubspec.lock',
    'Package.resolved',
    'Dockerfile.dev',
    'api.Containerfile',
    'requirements-test.pip',
    'requirements/.txt',
    'plugins.sbt',
    'app.m',
    'page.gohtml',
    'page.TMPL',
    'page.jinja2',
    'orders.gemspec',
    'Orders.swift',
    'tool.pyw',
    'test.exs',
    'main.tf',
    'Shop.VCXPROJ',
    'compose.yaml',
    'client.MTS',
    '.env.local.example',
    'flake.nix',
    'pom.xml',
    'build.xml',
    'build.gradle',
    'settings.gradle',
    'gradle/libs.versions.toml',
    'libs.versions.toml', // Gradle manager candidate even outside the default catalog directory
    'pyproject.toml',
    'setup.cfg',
    'packages.config',
    'Directory.Packages.props',
    '.mvn/wrapper/maven-wrapper.properties',
    'uv.lock',
    'Cargo.lock',
    'Podfile',
    'Podfile.lock',
    '.github/workflows/ci.yml',
    '.buildkite/pipeline.yml',
    'api/.maestro/login.yaml',
  ]) {
    expect(selects(inputs, name), name).toBe(true);
  }
  for (const name of [
    'Gemfile.lock.old',
    'Containerfile.dev.dockerignore',
    'other.pip',
    'plugins.sbt.bak',
    'page.tmplx',
    'libs.versions.toml.bak',
    '.idea/workspace.json', // the expression holds, but no reader says that the folder has to be entered
  ]) {
    expect(selects(inputs, name), name).toBe(false);
  }
});

test('gives each reader to its rule, and the dot folder of an expression with it', () => {
  const inputs = readerInputs(registeredRules);
  const reads = (tech?: string): unknown => inputs.find((input) => input.tech === tech)?.reads;

  expect(reads('rust')).toStrictEqual(['Cargo.toml', 'Cargo.lock']);
  expect(reads('codesandboxci')).toStrictEqual(['.codesandbox/']);
  expect(reads()).toContain('*.json');
});

/** Names for the expressions of the dictionary that a reader has to open as well. */
const read = [
  '.github/workflows/ci.yml',
  'Dockerfile.dev',
  'Dockerfile_arm',
  'Shop.csproj',
  'api.Containerfile',
  'build.gradle',
  'composer.json',
  'docker-compose.prod.yml',
  'gradle/libs.versions.toml',
  'main.tf',
  'plugins.sbt',
  'requirements-test.pip',
  'requirements.txt',
  'requirements_dev.txt',
  'shop.gemspec',
];

/** The names that stay candidates although a reader opens others of their manager, by the reason. */
const unread = {
  'Daodan reads it in step 4': [
    '.github/actions/setup/action.yml',
    '.yarnrc.yml',
    'Directory.Build.props',
    'action.yaml',
    'action.yml',
    'conanfile.txt',
    'deno.json',
    'deno.jsonc',
    'dotnet-tools.json',
    'pnpm-workspace.yaml',
    'project/build.properties',
    'test.versions.toml',
    'tools-composer.json',
  ],
  'the inventory reads it': ['global.json', 'yarn.lock'],
  'it is part of a build, and what each project takes from it is asked of the build tool': [
    '.mvn/extensions.xml',
    'Directory.Build.targets',
    'buildSrc/src/main/kotlin/Deps.kt',
    'deps.gradle.kts',
    'gradle/deps.toml',
    'project/Dependencies.scala',
    'versions.lock',
    'versions.props',
  ],
  'it names no package': ['gradle.properties', 'mvnw', 'mvnw.cmd', 'repositories'],
  'the tool looks for another name': ['lib.pom.xml', 'pom.template.xml', 'pubspec.yml'],
  'it only begins like the name of the format': ['composer.yml', 'dockerfile-sync.instructions.md'],
  'GitHub offers it to other repositories and does not run it here': ['workflow-templates/ci.yml'],
  'the inventory reports it as a gap, a binary lockfile': ['bun.lockb'],
  'no reader yet': ['Shop.sqlproj', 'main.tofu', 'pixi.toml'],
};

test('opens every name a manager accepts, or has the reason it does not', () => {
  const opened = [...registeredRules.flatMap((rule) => rule.reads ?? []), ...lockfiles];
  const readers = [
    { reads: opened.map((name) => (typeof name === 'string' ? name : patternOf(name))) },
  ];
  const candidates = Object.values(unread).flat();
  const accepted = (file: FileSelector): string[] =>
    typeof file === 'string' ? [file] : [...read, ...candidates].filter((name) => file.test(name));

  // A manager none of whose files is read is a candidate as a whole.
  const managers = managerCatalogue.filter(({ files }) =>
    files.some((file) => accepted(file).some((name) => selects(readers, name)))
  );
  const names = new Set<string>();
  for (const { id, files } of managers) {
    for (const file of files) {
      expect(accepted(file), `${id}: a name for ${String(file)}`).not.toStrictEqual([]);

      for (const name of accepted(file)) {
        names.add(name);

        expect(selects(readers, name), `${id}: ${name}`).toBe(!candidates.includes(name));
      }
    }
  }

  expect(candidates.filter((name) => !names.has(name))).toStrictEqual([]);
  expect(read.filter((name) => !names.has(name))).toStrictEqual([]);
});
