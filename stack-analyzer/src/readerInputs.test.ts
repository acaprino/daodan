import { extname } from 'node:path';

import { expect, test } from 'vitest';

import { readerInputs } from './readerInputs.js';

test('exports the selectors of readers that open files without a file rule', () => {
  const { files, extensions, patterns } = readerInputs();
  const accepts = (name: string): boolean =>
    files.includes(name) ||
    extensions.includes(extname(name)) ||
    patterns.some((pattern) => pattern.test(name));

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
    '.sbt',
    '.gemspec',
    '.swift',
    '.pyw',
    '.exs',
    '.tf',
    '.VCXPROJ',
    '.yaml',
    'client.MTS',
    '.env.local.example',
  ]) {
    expect(accepts(name), name).toBe(true);
  }
  for (const name of [
    'Gemfile.lock.old',
    'Containerfile.dev.dockerignore',
    'other.pip',
    'plugins.sbt.bak',
    '.m',
    'page.tmplx',
  ]) {
    expect(accepts(name), name).toBe(false);
  }
});
