import { expect, test } from 'vitest';

import './autoload.js';
import { readerInputs } from './readerInputs.js';
import { registeredRules } from './register.js';
import { selects } from './tests/openedFiles.js';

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
