import path from 'node:path';

import { expect, test } from 'vitest';

import '../../autoload.js';

import { gradleDependencies } from './jvm/gradle.js';
import { mavenProject } from './jvm/maven.js';
import { analyser } from '../../analyser/index.js';
import { flatten } from '../../payload/helpers.js';
import { FakeProvider } from '../../provider/fake.js';

import type { Payload } from '../../payload/index.js';

async function scan(files: Record<string, string>, skipDirs?: string[]): Promise<Payload> {
  const dirs = new Map<string, Set<string>>();
  for (const file of Object.keys(files)) {
    let folder = '/';
    const parts = file.split('/');
    for (const [i, part] of parts.entries()) {
      const dir = dirs.get(folder) ?? new Set<string>();
      dir.add(i === parts.length - 1 ? part : `${part}/`);
      dirs.set(folder, dir);
      folder = path.posix.join(folder, part);
    }
  }
  const provider = new FakeProvider({
    skipDirs,
    paths: Object.fromEntries([...dirs].map(([dir, entries]) => [dir, [...entries]])),
    files: Object.fromEntries(Object.entries(files).map(([name, text]) => ['/' + name, text])),
  });
  const result = await analyser({ provider });
  return flatten(result, { merge: true });
}

test('matches the npm registry target of an alias, retaining local declarations without classifying their names', async () => {
  const result = await scan({
    'package.json': JSON.stringify({
      name: 'demo',
      dependencies: {
        react: 'npm:preact@10',
        'renamed-vite': 'npm:vite@^6',
        vue: 'file:../vue',
        angular: 'workspace:*',
        'test-alias': 'npm:@playwright/test@1',
        zod: 'link:./fake',
      },
    }),
  });

  expect([...result.techs]).toStrictEqual(
    expect.arrayContaining(['preactjs', 'vite', 'playwright'])
  );

  for (const id of ['react', 'vuejs', 'angular', 'zod'])
    expect([...result.techs]).not.toContain(id);

  expect(result.dependencies).toContainEqual(['npm', 'vue', 'file:../vue']);
  expect(result.toJson('', true).declarations).toStrictEqual(
    expect.arrayContaining([
      expect.objectContaining({ name: 'preact', alias: 'react', version: '10' }),
      expect.objectContaining({ name: 'vite', alias: 'renamed-vite', version: '^6' }),
      expect.objectContaining({ name: '@playwright/test', alias: 'test-alias', version: '1' }),
    ])
  );
});

test('preserves npm alias groups and drops invalid or private registry targets', async () => {
  const result = await scan({
    'package.json': JSON.stringify({
      dependencies: {
        short: 'npm:@scope/name@next',
        other: 'NPM:@scope/name@>=1 <3',
        invalid: 'npm:x@npm:y',
        private: 'npm:x@https://user:secret@example.invalid/x',
      },
      peerDependencies: { short: 'npm:@scope/name@^1' },
    }),
  });

  const requests = result.toJson('', true).declarations ?? [];

  expect(
    requests.map(({ alias, name, version, group }) => [alias, name, version, group])
  ).toStrictEqual([
    ['short', '@scope/name', '^1', 'peerDependencies'],
    ['short', '@scope/name', 'next', 'dependencies'],
    ['other', '@scope/name', '>=1 <3', 'dependencies'],
  ]);
});

test('reads dependencies from an unnamed private npm project and tolerates non-object manifests', async () => {
  const result = await scan({
    'package.json': 'null',
    'app/package.json': '{"private":true,"dependencies":{"react":"^19"}}',
  });

  expect([...result.techs]).toContain('react');
});

test('attributes uv to the lock beside the parsed project, including a nested project', async () => {
  const result = await scan({
    'api/pyproject.toml': '[project]\nname = "api"\n',
    'api/uv.lock': 'version = 1\n',
    'web/uv.lock': 'version = 1\n',
  });

  expect(result.toJson('').evidence.filter((e) => e.tech === 'uv')).toStrictEqual([
    {
      tech: 'uv',
      kind: 'file',
      value: 'uv.lock',
      path: '/api/uv.lock',
      source: 'stack-analyser',
    },
  ]);
});

test('rejects a generic lock, an orphan and a lock beside a broken project as uv signs', async () => {
  const result = await scan({
    'pyproject.toml': '[project]\nname = "demo"\n',
    'pylock.toml': 'lock-version = "1.0"\n',
    'nested/uv.lock': 'version = 1\n',
    'other/uv.lock': 'version = 1\n',
    'other/pyproject.toml': '[project',
  });

  expect(result.techs.has('uv')).toBe(false);
});

test.each([
  ['', false, false, false],
  ['zensical', true, false, false],
  ['mkdocs', false, true, false],
  ['mkdocs-material', false, true, true],
  ['zensical\nmkdocs', true, true, false],
] as const)('uses declared documentation packages with a shared config (%s)', async (...args) => {
  const [packages, zensical, mkdocs, material] = args;
  const result = await scan({
    'mkdocs.yml': 'site_name: Test\n',
    'requirements-docs.txt': packages,
  });

  expect(result.techs.has('zensical')).toBe(zensical);
  expect(result.techs.has('mkdocs')).toBe(mkdocs);
  expect(result.techs.has('mkdocs-material')).toBe(material);
});

test('reads Python dependency groups and Poetry tables, retaining extras and ignoring local Poetry projects', async () => {
  const result = await scan({
    'pyproject.toml': `[dependency-groups]\ntest = ["pytest>=7", {include-group="web"}]\nweb = ["fastapi[standard] (>=0.100)"]\n[tool.poetry.dependencies]\npython="^3.11"\nflask="^3"\ndjango={path="../django"}\n[tool.poetry.group.optional.dependencies]\npydantic={version="^2",optional=true}\n`,
  });

  expect([...result.techs]).toStrictEqual(
    expect.arrayContaining(['pytest', 'fastapi', 'flask', 'pydantic'])
  );
  expect([...result.techs]).not.toContain('django');
  expect(result.dependencies).toContainEqual(['python', 'fastapi', '0.100']);
});

test('leaves out the Python distributions that uv takes from the workspace or a local path', async () => {
  const result = await scan({
    'pyproject.toml': `[project]
name = "app"
dependencies = ["sentry-sdk>=2", "Django", "fastapi", "flask", "pydantic"]
[dependency-groups]
test = ["pytest"]
[tool.uv.sources]
sentry_sdk = { workspace = true }
django = { path = "../django", editable = true }
fastapi = { git = "https://github.com/fastapi/fastapi" }
flask = { index = "internal" }
pydantic = { url = "https://example.com/pydantic-2.0-py3-none-any.whl" }
pytest = [{ path = "../pytest", marker = "sys_platform == 'linux'" }, { index = "pypi", marker = "sys_platform != 'linux'" }]
`,
  });

  expect([...result.techs]).toStrictEqual(
    expect.arrayContaining(['fastapi', 'flask', 'pydantic', 'pytest'])
  );

  for (const id of ['sentry', 'django']) expect([...result.techs]).not.toContain(id);
});

test('leaves out a Python distribution referenced by a file URL, as PDM writes a path', async () => {
  const result = await scan({
    'pyproject.toml':
      '[project]\nname = "app"\ndependencies = ["requests @ file:///${PROJECT_ROOT}/../requests", "fastapi"]\n',
    'svc/requirements.txt': 'httpx @ file:///srv/httpx ; python_version >= "3.8"\ncelery==5\n',
  });

  expect([...result.techs]).toStrictEqual(expect.arrayContaining(['fastapi', 'celery']));

  for (const id of ['requests', 'httpx']) expect([...result.techs]).not.toContain(id);
});

test('invalid pyproject metadata cannot abort analysis of independent projects', async () => {
  const result = await scan({
    'pyproject.toml': 'project = "invalid"',
    'app/requirements.txt': 'pytest==8',
  });

  expect([...result.techs]).toContain('pytest');
});

test('resolves Cargo workspace aliases and avoids reporting a same-name local workspace dependency', async () => {
  const result = await scan({
    'Cargo.toml':
      '[workspace]\nmembers=["app"]\n[workspace.dependencies]\ntokio={path="local/tokio"}\nx={package="serde",version="1"}\naxum="0.8"',
    'app/Cargo.toml':
      '[package]\nname="app"\nversion="1"\nlicense.workspace=true\n[dependencies]\ntokio.workspace=true\nx.workspace=true',
  });

  expect([...result.techs]).toContain('serde');
  expect([...result.techs]).not.toContain('tokio');
  expect([...result.techs]).not.toContain('axum');
});

test('keeps foreign XML out of a Maven POM and resolves nested local properties', () => {
  const pom =
    '<project xmlns="http://maven.apache.org/POM/4.0.0" xmlns:doc="urn:example"><artifactId>app</artifactId>' +
    '<properties><base>org.springframework</base><group>${base}.boot</group></properties><dependencies>' +
    '<dependency><groupId>${group}</groupId><artifactId>spring-boot-starter-web</artifactId></dependency>' +
    '<doc:dependency><doc:groupId>example</doc:groupId><doc:artifactId>documentation</doc:artifactId></doc:dependency>' +
    '</dependencies></project>';

  expect(mavenProject(pom)?.dependencies).toStrictEqual([
    ['maven', 'org.springframework.boot:spring-boot-starter-web', ''],
  ]);
  expect(
    mavenProject('<project xmlns="urn:example"><artifactId>app</artifactId></project>')
  ).toBeNull();
});

test('ignores statically inactive NuGet declarations and removed entries, retaining target-specific declarations', async () => {
  const result = await scan({
    'App.csproj':
      '<Project><ItemGroup Condition="false"><PackageReference Include="MudBlazor"/></ItemGroup>' +
      '<ItemGroup><PackageReference Include="Serilog"/><PackageReference Remove="serilog"/>' +
      '<PackageReference Condition="false" Include="MediatR"/></ItemGroup>' +
      '<Choose><When Condition="true"><ItemGroup><PackageReference Include="xunit"/></ItemGroup></When>' +
      '<Otherwise><ItemGroup><PackageReference Include="Npgsql"/></ItemGroup></Otherwise></Choose>' +
      '<ItemGroup Condition="\'$(TargetFramework)\' == \'net9.0\'"><PackageReference Include="OptionalTarget"/></ItemGroup></Project>',
  });

  expect(result.dependencies.map((d) => d[1]).sort()).toStrictEqual(['OptionalTarget', 'xunit']);
});

test('reads dependencies declared in a Kotlin source set and ignores conditional or sibling blocks', () => {
  const source = `kotlin { sourceSets {
    commonMain.dependencies { implementation("com.example:shared:1") }
    val jvmTest by getting { dependencies { implementation("com.example:tests:2") } }
    if (enabled) { dependencies { implementation("com.example:conditional:1") } }
    else { dependencies { implementation("com.example:alternative:1") } }
  } }
  subprojects { dependencies { implementation("com.example:sibling:1") } }
  apply(plugin = "org.springframework.boot" + suffix)`;

  expect(gradleDependencies(source, new Map())).toStrictEqual([
    ['maven', 'com.example:shared', '1'],
    ['maven', 'com.example:tests', '2'],
  ]);
});

test('records where each package, image, action and resource was declared', async () => {
  const result = await scan({
    'package.json': JSON.stringify({ name: 'api', dependencies: { react: '18', pg: '8' } }),
    'docker-compose.yml': 'services:\n  cache:\n    image: redis:7\n',
    '.github/workflows/ci.yml':
      'on: push\njobs:\n  build:\n    runs-on: ubuntu-latest\n    steps:\n      - uses: actions/setup-node@v4\n',
    'main.tf': 'resource "aws_s3_bucket" "b" {}\n',
  });
  const all = [result, ...result.childs].flatMap((c) => c.toJson('').evidence);

  expect(all).toStrictEqual(
    expect.arrayContaining([
      {
        tech: 'react',
        kind: 'package',
        value: 'react',
        path: '/package.json',
        source: 'stack-analyser',
      },
      {
        tech: 'postgresql',
        kind: 'package',
        value: 'pg',
        path: '/package.json',
        source: 'stack-analyser',
      },
      {
        tech: 'redis',
        kind: 'image',
        value: 'redis',
        path: '/docker-compose.yml',
        source: 'stack-analyser',
      },
      {
        tech: 'nodejs',
        kind: 'action',
        value: 'actions/setup-node',
        path: '/.github/workflows/ci.yml',
        source: 'stack-analyser',
      },
      {
        tech: 'aws.s3',
        kind: 'terraform',
        value: 'aws_s3_bucket',
        path: '/main.tf',
        source: 'stack-analyser',
      },
    ])
  );
});

test('records the manifest of every other ecosystem that declares packages or images', async () => {
  const result = await scan({
    'requirements.txt': 'pytest==8\n',
    'py/pyproject.toml': '[project]\nname = "svc"\ndependencies = ["fastapi>=0.100"]\n',
    'go.mod': 'module example.com/app\n\ngo 1.22\n\nrequire github.com/gin-gonic/gin v1.9.0\n',
    'rs/Cargo.toml': '[package]\nname = "app"\nversion = "1.0.0"\n[dependencies]\ntokio = "1"\n',
    Dockerfile: 'FROM node:20\n',
    'java/pom.xml':
      '<project xmlns="http://maven.apache.org/POM/4.0.0"><artifactId>app</artifactId><dependencies><dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-web</artifactId></dependency></dependencies></project>',
  });
  const all = result.toJson('').evidence;

  expect(all).toStrictEqual(
    expect.arrayContaining([
      {
        tech: 'pytest',
        kind: 'package',
        value: 'pytest',
        path: '/requirements.txt',
        source: 'stack-analyser',
      },
      {
        tech: 'fastapi',
        kind: 'package',
        value: 'fastapi',
        path: '/py/pyproject.toml',
        source: 'stack-analyser',
      },
      {
        tech: 'gin',
        kind: 'package',
        value: 'github.com/gin-gonic/gin',
        path: '/go.mod',
        source: 'stack-analyser',
      },
      {
        tech: 'tokio',
        kind: 'package',
        value: 'tokio',
        path: '/rs/Cargo.toml',
        source: 'stack-analyser',
      },
      {
        tech: 'nodejs',
        kind: 'image',
        value: 'node',
        path: '/Dockerfile',
        source: 'stack-analyser',
      },
      {
        tech: 'spring-boot',
        kind: 'package',
        value: 'org.springframework.boot:spring-boot-starter-web',
        path: '/java/pom.xml',
        source: 'stack-analyser',
      },
    ])
  );
});

test('records an image as the file writes it, and its dependency as the rules compare it', async () => {
  const result = await scan({
    Dockerfile: 'FROM docker.io/library/node:20\n',
    'docker-compose.yml':
      'services:\n  db:\n    image: registry-1.docker.io/bitnami/postgresql:16\n',
    '.github/workflows/ci.yml':
      'on: push\njobs:\n  build:\n    runs-on: ubuntu-latest\n    container: index.docker.io/library/redis:7\n',
  });
  const all = [result, ...result.childs].flatMap((c) => c.toJson('').evidence);

  expect(all).toStrictEqual(
    expect.arrayContaining([
      {
        tech: 'nodejs',
        kind: 'image',
        value: 'docker.io/library/node',
        path: '/Dockerfile',
        source: 'stack-analyser',
      },
      {
        tech: 'postgresql',
        kind: 'image',
        value: 'registry-1.docker.io/bitnami/postgresql',
        path: '/docker-compose.yml',
        source: 'stack-analyser',
      },
      {
        tech: 'redis',
        kind: 'image',
        value: 'index.docker.io/library/redis',
        path: '/.github/workflows/ci.yml',
        source: 'stack-analyser',
      },
    ])
  );
  expect(result.dependencies).toStrictEqual(
    expect.arrayContaining([
      ['docker', 'node', '20'],
      ['docker', 'bitnami/postgresql', '16'],
      ['docker', 'redis', '7'],
    ])
  );
});

// The registry lists these file names and source constructs as signs; the analyzer reads them itself, from the file,
// without a rule that names them.
const compose = 'services:\n  cache:\n    image: redis:7\n';

test.each([
  ['Dockerfile', 'FROM node:20\n'],
  ['docker-compose.yml', compose],
  ['docker-compose.yaml', compose],
])('reads docker from the file %s', async (name, content) => {
  const result = await scan({ [name]: content });
  const all = [result, ...result.childs].flatMap((c) => c.toJson('').evidence);

  expect(result.techs.has('docker')).toBe(true);
  expect(result.techs.has('docker-compose')).toBe(name !== 'Dockerfile');
  expect(all).toContainEqual({
    tech: 'docker',
    kind: 'file',
    value: name,
    path: `/${name}`,
    source: 'stack-analyser',
  });
});

test('reads docker from a Compose file that only includes other Compose files', async () => {
  const result = await scan({
    'docker-compose.yml': 'include:\n  - db/compose.yaml\n  - path: web/compose.yaml\n',
  });
  const all = [result, ...result.childs].flatMap((c) => c.toJson('').evidence);

  expect(result.techs.has('docker')).toBe(true);
  expect(all).toContainEqual({
    tech: 'docker',
    kind: 'file',
    value: 'docker-compose.yml',
    path: '/docker-compose.yml',
    source: 'stack-analyser',
  });

  const included = await scan({ 'docker-compose.yml': 'include: []\n' });

  expect(included.techs.has('docker')).toBe(false);
  expect(included.techs.has('docker-compose')).toBe(false);
  expect(all).toContainEqual({
    tech: 'docker-compose',
    kind: 'file',
    value: 'docker-compose.yml',
    path: '/docker-compose.yml',
    source: 'stack-analyser',
  });
});

test('ignores a services address book without a Compose service', async () => {
  const result = await scan({ 'compose.yml': 'services: { db: { address: localhost } }' });

  expect(result.techs.has('docker-compose')).toBe(false);
});

test.each([
  ['exunit', 'ExUnit.start', 'test_helper.exs', 'ExUnit.start()\n'],
  ['exunit', 'ExUnit.configuration', 'test_helper.exs', 'ExUnit.configuration(trace: true)\n'],
  ['swiftui', 'SwiftUI', 'View.swift', 'import SwiftUI\n'],
  ['uikit', 'UIKit', 'View.swift', 'import UIKit\n'],
  ['mapkit', 'MapKit', 'View.swift', 'import MapKit\n'],
  ['flutter', 'Flutter', 'View.swift', 'import Flutter\n'],
  ['firebase', 'FirebaseCore', 'View.swift', 'import FirebaseCore\n'],
  ['firebase', 'FirebaseMessaging', 'View.swift', 'import FirebaseMessaging\n'],
] as const)('reads %s from %s in a source file', async (...[tech, value, name, content]) => {
  const result = await scan({ [name]: content });
  const all = [result, ...result.childs].flatMap((c) => c.toJson('').evidence);

  expect(result.techs.has(tech)).toBe(true);
  expect(all).toContainEqual({
    tech,
    kind: 'source',
    value,
    path: `/${name}`,
    line: 1,
    source: 'stack-analyser',
  });
});

test('attributes Python GUI imports to source files without a packaging manifest', async () => {
  const result = await scan({
    'main.py': 'import os, tkinter.ttk as ttk\nfrom PyQt6.QtWidgets import QApplication\n',
    'client/window.pyw': 'from gi.repository import (\n  GLib,\n  Gtk as gui,\n)\nimport wx.lib\n',
    'widgets.py': 'import dearpygui.dearpygui as dpg\nfrom qfluentwidgets import FluentWindow\n',
  });
  const evidence = result.toJson('').evidence.filter((e) => e.kind === 'source');

  expect(evidence.map(({ tech, path: file, line }) => [tech, file, line])).toStrictEqual([
    ['dearpygui', '/widgets.py', 1],
    ['gtk', '/client/window.pyw', 3],
    ['pyqt', '/main.py', 2],
    ['qfluentwidgets', '/widgets.py', 2],
    ['tkinter', '/main.py', 1],
    ['wxpython', '/client/window.pyw', 5],
  ]);
  expect(result.dependencies).toStrictEqual([]);
});

test('ignores import lookalikes, strings, aliases, local modules and non-Gtk introspection bindings', async () => {
  const result = await scan({
    'panel.py': '',
    'main.py': [
      '# import dearpygui',
      '"""\nimport wx\n"""',
      'from .tkinter import Button',
      'import panel',
      'import os as PyQt6',
      'from gi.repository import GLib as Gtk',
      'from tkintertools import widgets',
      'import pysimplegui',
      'x = "from PySide6 import QtGui"',
    ].join('\n'),
  });

  expect(result.toJson('').evidence.filter((e) => e.kind === 'source')).toStrictEqual([]);
});

test('declares each Cargo table on its own with its target, alias, inheritance and line', async () => {
  const result = await scan({
    'Cargo.toml': [
      '[workspace]',
      'members = ["app"]',
      '[workspace.dependencies]',
      'serde = "1"',
      'member = { path = "member" }',
    ].join('\n'),
    'app/Cargo.toml': [
      '[package]',
      'name = "app"',
      '[dependencies]',
      'serde.workspace = true',
      '[dev-dependencies]',
      'old = { package = "serde", version = "=1.0.200" }',
      "[target.'cfg(unix)'.build-dependencies]",
      'serde = { version = ">=1.0.210" }',
      '[dependencies.tokio]',
      'version = "1"',
    ].join('\n'),
  });
  const rust = (result.toJson('', true).declarations ?? []).filter((item) => item.type === 'rust');

  expect(rust).toStrictEqual(
    expect.arrayContaining([
      {
        type: 'rust',
        name: 'serde',
        path: 'Cargo.toml',
        source: 'stack-analyser',
        version: '1',
        group: 'workspace.dependencies',
        line: 4,
      },
      {
        type: 'rust',
        name: 'serde',
        path: 'app/Cargo.toml',
        crate: 'app',
        source: 'stack-analyser',
        group: 'dependencies',
        inherited: true,
        line: 4,
      },
      {
        type: 'rust',
        name: 'serde',
        path: 'app/Cargo.toml',
        crate: 'app',
        source: 'stack-analyser',
        version: '=1.0.200',
        group: 'dev-dependencies',
        alias: 'old',
        line: 6,
      },
      {
        type: 'rust',
        name: 'serde',
        path: 'app/Cargo.toml',
        crate: 'app',
        source: 'stack-analyser',
        version: '>=1.0.210',
        group: 'build-dependencies',
        target: 'cfg(unix)',
        line: 8,
      },
      {
        type: 'rust',
        name: 'tokio',
        path: 'app/Cargo.toml',
        crate: 'app',
        source: 'stack-analyser',
        version: '1',
        group: 'dependencies',
        line: 9,
      },
    ])
  );
  expect(rust).toHaveLength(5);
  expect(rust.some((item) => item.name === 'member')).toBe(false);
});

test('declares an inherited Cargo dependency whose shared table it cannot read, and reads a root named by the member', async () => {
  const result = await scan({
    'ws/Cargo.toml':
      '[workspace]\nmembers = ["../app"]\n[workspace.dependencies]\nx = { package = "serde", version = "1" }',
    'app/Cargo.toml':
      '[package]\nname = "app"\nworkspace = "../ws"\n[dependencies]\nx.workspace = true',
    'lone/Cargo.toml': '[package]\nname = "lone"\n[dependencies]\ntokio.workspace = true',
  });
  const rust = (result.toJson('', true).declarations ?? []).filter(
    (item) => item.type === 'rust' && item.group === 'dependencies'
  );

  expect(rust).toStrictEqual(
    expect.arrayContaining([
      {
        type: 'rust',
        name: 'serde',
        path: 'app/Cargo.toml',
        crate: 'app',
        source: 'stack-analyser',
        group: 'dependencies',
        alias: 'x',
        inherited: true,
        line: 5,
      },
      {
        type: 'rust',
        name: 'tokio',
        path: 'lone/Cargo.toml',
        source: 'stack-analyser',
        group: 'dependencies',
        inherited: true,
        line: 4,
      },
    ])
  );
});

test('declares no Composer platform package and keeps PHP recognised', async () => {
  const result = await scan({
    'composer.json': JSON.stringify({
      require: { php: '>=8.2', 'ext-json': '*', 'monolog/monolog': '^3' },
      'require-dev': { 'composer-runtime-api': '^2' },
    }),
  });
  const php = (result.toJson('', true).declarations ?? []).filter((item) => item.type === 'php');

  expect(php.map((item) => item.name)).toStrictEqual(['monolog/monolog']);
  expect([...result.techs]).toContain('php');
});

test('each analysis reads the current catalog and secondary reads respect skipped directories', async () => {
  const paths = { '/': ['build.gradle', 'gradle/'], '/gradle': ['libs.versions.toml'] };
  const files = {
    '/build.gradle': 'dependencies { implementation(libs.lib) }',
    '/gradle/libs.versions.toml': '[libraries]\nlib = "junit:junit:4.13.2"',
  };
  const provider = new FakeProvider({ paths, files });
  let version = '4.13.2';
  const baseOpen = provider.open.bind(provider);
  provider.open = async (file, max) => {
    const content = await baseOpen(file, max);
    return content?.replace('4.13.2', version) ?? null;
  };
  const read = async (source: FakeProvider): Promise<Payload['dependencies']> =>
    flatten(await analyser({ provider: source }), { merge: true }).dependencies;

  expect(await read(provider)).toContainEqual(['maven', 'junit:junit', version]);

  version = '4.13.1';

  expect(await read(provider)).toContainEqual(['maven', 'junit:junit', version]);
  expect(await read(new FakeProvider({ paths, files, skipDirs: ['gradle'] }))).toStrictEqual([]);
});

test('same-language executables retain their individual hosts', async () => {
  const result = await scan({
    'cmd/a/main.go': 'package main\nfunc main(){}',
    'cmd/a/vercel.json': '{}',
    'cmd/b/main.go': 'package main\nfunc main(){}',
    'cmd/b/netlify.toml': '',
  });
  const hosting = result.childs
    .filter((c) => c.tech === 'golang')
    .map((c) => [c.name, c.inComponent?.name]);

  expect(hosting.sort()).toStrictEqual([
    ['a', 'Vercel'],
    ['b', 'Netlify'],
  ]);
});

test('a project named virtual is real and an npm alias is no link to a namesake module', async () => {
  const result = await scan({
    'web/package.json': '{"name":"virtual","dependencies":{"local":"npm:react@18"}}',
    'web/components.json': '{"$schema":"https://ui.shadcn.com/schema.json"}',
    'local/package.json': '{"name":"local"}',
    'api/pyproject.toml': '[project]\nname="worker"\nversion="1.0"',
  });

  expect(result.childs.map((c) => c.name).sort()).toStrictEqual(['local', 'virtual', 'worker']);
  expect(result.childs.find((c) => c.name === 'virtual')?.edges).toStrictEqual([]);
  expect(result.techs).toContain('react');
});

test('merging unnamed manifests keeps their service edges', async () => {
  const result = await scan({ 'package.json': '{"private":true,"dependencies":{"pg":"8"}}' });

  expect(result.edges.map((e) => e.target.name)).toStrictEqual(['Postgres']);
  expect(result.edges[0].target).toBe(result.childs[0]);
});

test('retains peer and development constraints separately and respects an optional override', async () => {
  const result = await scan({
    'package.json': JSON.stringify({
      name: 'lib',
      peerDependencies: { react: '>=17' },
      devDependencies: { react: '18.2.0' },
      dependencies: { vue: '2' },
      optionalDependencies: { vue: '3' },
    }),
  });

  expect(
    result.toJson('/', true).declarations?.map((d) => [d.group, d.name, d.version])
  ).toStrictEqual([
    ['peerDependencies', 'react', '>=17'],
    ['devDependencies', 'react', '18.2.0'],
    ['optionalDependencies', 'vue', '3'],
  ]);
});

test('image digests and action refs containing a slash survive redaction', async () => {
  const digest = '22@sha256:' + '1'.repeat(64);
  const result = await scan({
    Dockerfile: 'FROM node:' + digest,
    '.github/workflows/test.yml':
      'on: push\njobs:\n  job:\n    runs-on: ubuntu-latest\n    steps:\n      - uses: actions/checkout@release/v4',
  });

  expect(
    result
      .toJson('/', true)
      .declarations?.map((d) => d.version)
      .sort()
  ).toStrictEqual([digest, 'release/v4']);
});

test('legacy .NET package declarations cite packages.config and removed assemblies do not count', async () => {
  const result = await scan({
    'old.csproj':
      '<Project><ItemGroup><Reference Include="System.Windows.Forms, Version=4.0.0.0"/>' +
      '<Reference Remove="System.Windows.Forms"/></ItemGroup></Project>',
    'packages.config': '<packages><package id="Newtonsoft.Json" version="13.0.3"/></packages>',
  });

  expect(result.techs).not.toContain('winforms');
  expect(
    result.toJson('/', true).declarations?.map((d) => [d.name, d.path, d.version])
  ).toStrictEqual([['Newtonsoft.Json', 'packages.config', '13.0.3']]);
});

test('built-in Gradle plugins and interpolated version variables do not invent package coordinates', async () => {
  const result = await scan({
    'build.gradle.kts':
      'plugins { id("java")\nid("org.gradle.application")\n' +
      'id("org.gradle.toolchains.foojay-resolver-convention") version "0.8.0" }\n' +
      'dependencies { implementation(group = "org.apache.commons", name = "commons-lang3", version = "$libVersion") }',
  });

  expect(result.toJson('/', true).declarations?.map((d) => [d.name, d.version])).toStrictEqual([
    [
      'org.gradle.toolchains.foojay-resolver-convention:org.gradle.toolchains.foojay-resolver-convention.gradle.plugin',
      '0.8.0',
    ],
    ['org.apache.commons:commons-lang3', undefined],
  ]);
});

test('recognizes Go replacements by a quoted directory, the current folder or a parent are local', async () => {
  for (const local of ['"./local gin"', '.', '..']) {
    const result = await scan({
      'cmd/go.mod':
        'module example.org/test\nrequire github.com/gin-gonic/gin v1.8.1\n' +
        'replace github.com/gin-gonic/gin => ' +
        local,
    });

    expect(result.toJson('/', true).declarations ?? []).toStrictEqual([]);
    expect(result.techs).not.toContain('gin');
  }
});

test('checks that Bundler scopes exclude path and git overrides without hiding the next public gem', async () => {
  const result = await scan({
    Gemfile:
      "path 'vendor/gems' do\n  gem 'rails'\nend\ngit 'https://example.org/repo' do\n  gem 'redis'\nend\ngem 'rake'",
  });

  expect(result.toJson('/', true).declarations?.map((d) => d.name)).toStrictEqual(['rake']);
});

test('setup.py reads literal keyword arguments of setup, including adjacent strings', async () => {
  const result = await scan({
    'setup.py':
      'from setuptools import setup\ninstall_requires = ["requests"]\n' +
      'other(install_requires=["flask"])\nsetup(install_requires=["fast" "api"], extras_require={"cli": ("click",)})',
  });

  expect(result.toJson('/', true).declarations?.map((d) => d.name)).toStrictEqual([
    'fastapi',
    'click',
  ]);
});

test('indented setup.cfg settings stop at their sibling and imports respect packages at the root', async () => {
  const result = await scan({
    'setup.cfg': '[options]\n    install_requires =\n        requests>=2\n    packages = find:\n',
    'tkinter/__init__.py': '',
    'app/main.py': 'import tkinter',
  });

  expect(result.toJson('/', true).declarations?.map((d) => d.name)).toStrictEqual(['requests']);
  expect(result.techs).not.toContain('tkinter');
});

test('remote Python files keep markers without exposing URLs, local files remain local', async () => {
  const result = await scan({
    Pipfile:
      '[packages]\nflask = {file = "https://example.org/flask.whl"}\nlocal = {file = "./local.whl"}',
    'requirements.txt': 'requests @ https://example.org/requests;v.whl ; python_version < "3.10"',
  });
  const items = result.toJson('/', true).declarations;

  expect(items?.map((d) => [d.name, d.marker])).toStrictEqual([
    ['flask', undefined],
    ['requests', 'python_version < "3.10"'],
  ]);
  expect(JSON.stringify(items)).not.toContain('example.org');
});

test('language counts use the same evidence as shared and compound extensions', async () => {
  const result = await scan({
    'a.m': '@implementation Test\n@end',
    'b.m': 'function y = test(x)\ny=x+1;\nend',
    'z.rs.in': 'fn main(){}',
    'go.mod': 'module example.org/test',
  });

  expect(result.languages).toStrictEqual({ 'Objective-C': 1, MATLAB: 1, Rust: 1 });
});

test('go indirect requirements have their own sites and do not identify technologies', async () => {
  const result = await scan({
    'a/go.mod': [
      'module example.org/a',
      'require github.com/gin-gonic/gin v1.9.0 // indirect',
      'require (',
      '  "example.org/tool" v1.0.0 // indirect; needed by the generator',
      '  example.org/app v1.2.0 // indirect usage is possible',
      ')',
      'exclude example.org/old v1.0.0',
    ].join('\n'),
    'b/go.mod': 'module example.org/b\nrequire github.com/gin-gonic/gin v1.8.1 // indirect\n',
    'b/go.sum': 'example.org/sum v1.0.0 h1:fake=\n',
  });
  const items = result.toJson('/', true).declarations ?? [];

  expect(result.techs).not.toContain('gin');
  expect(result.dependencies).toStrictEqual([['golang', 'example.org/app', 'v1.2.0']]);
  expect(items).toHaveLength(4);
  expect(items.filter((item) => item.group === 'indirect')).toStrictEqual(
    expect.arrayContaining([
      expect.objectContaining({
        name: 'github.com/gin-gonic/gin',
        version: 'v1.9.0',
        path: 'a/go.mod',
      }),
      expect.objectContaining({
        name: 'github.com/gin-gonic/gin',
        version: 'v1.8.1',
        path: 'b/go.mod',
      }),
      expect.objectContaining({ name: 'example.org/tool', path: 'a/go.mod' }),
    ])
  );
});

test('go uses a sibling module listed outside the workspace folder only for member requests', async () => {
  const result = await scan({
    'team/go.work': 'go 1.22\nuse (\n ./app\n ../lib\n)\n',
    'team/app/go.mod': 'module example.org/app\nrequire example.org/lib v1.2.0 // indirect\n',
    'lib/go.mod': 'module example.org/lib\n',
    'other/go.mod': 'module example.org/other\nrequire example.org/lib v1.1.0 // indirect\n',
  });

  expect(result.toJson('/', true).declarations).toStrictEqual([
    expect.objectContaining({ name: 'example.org/lib', path: 'other/go.mod', version: 'v1.1.0' }),
  ]);
});

test('go applies workspace rules only to members and never turns a local replacement into a release', async () => {
  const result = await scan({
    'go.work': 'go 1.22\nuse (\n ./a\n ./lib\n)\nreplace example.org/a1 => ./lib\n',
    'a/go.mod': [
      'module example.org/a',
      'require example.org/lib v1.0.0 // indirect',
      'require example.org/a1 v1.0.0 // indirect',
      'require example.org/a2 v1.0.0 // indirect',
      'require example.org/a3 v1.0.0 // indirect',
      'replace example.org/a1 => example.org/remote v1.0.0',
      'replace example.org/a2 => ../elsewhere',
      'replace example.org/a3 v1.0.0 => example.org/fork v1.1.0',
      'replace example.org/a3 => ../lib',
    ].join('\n'),
    'lib/go.mod': 'module example.org/lib\n',
    'other/go.mod': 'module example.org/b\nrequire example.org/lib v1.2.0 // indirect\n',
  });
  const items = result.toJson('/', true).declarations;

  expect(items).toHaveLength(2);
  expect(items).toStrictEqual(
    expect.arrayContaining([
      expect.objectContaining({
        path: 'a/go.mod',
        name: 'example.org/fork',
        alias: 'example.org/a3',
        version: 'v1.1.0',
        group: 'indirect',
      }),
      expect.objectContaining({
        path: 'other/go.mod',
        name: 'example.org/lib',
        version: 'v1.2.0',
        group: 'indirect',
      }),
    ])
  );
});

test('go shares the replacements of a member with its workspace and never replaces a member', async () => {
  const result = await scan({
    'go.work':
      'go 1.22\nuse (\n ./app\n ./gen\n ./lib\n)\nreplace example.org/lib v1.0.0 => ./old\n',
    'app/go.mod': [
      'module example.org/app',
      'require example.org/codec v1.0.0 // indirect',
      'require example.org/wire v1.1.0 // indirect',
      'require example.org/wire/v2 v2.0.0 // indirect',
      'require example.org/gen v1.0.0 // indirect',
      'require example.org/lib v1.0.0 // indirect',
      'replace example.org/gen => example.org/gen-fork v1.0.1',
    ].join('\n'),
    'gen/go.mod': [
      'module example.org/gen',
      'replace example.org/codec => ../codec',
      'replace example.org/wire v1.1.0 => example.org/wire-fork v1.1.1',
      'replace example.org/wire/v2 v2.1.0 => example.org/wire-fork/v2 v2.1.1',
    ].join('\n'),
    'lib/go.mod': 'module example.org/lib\n',
    'apart/go.mod': 'module example.org/apart\nrequire example.org/codec v1.0.0 // indirect\n',
  });
  const items = result.toJson('/', true).declarations;

  expect(items).toHaveLength(3);
  expect(items).toStrictEqual(
    expect.arrayContaining([
      expect.objectContaining({
        path: 'app/go.mod',
        name: 'example.org/wire-fork',
        alias: 'example.org/wire',
        version: 'v1.1.1',
      }),
      expect.objectContaining({
        path: 'app/go.mod',
        name: 'example.org/wire/v2',
        version: 'v2.0.0',
      }),
      expect.objectContaining({ path: 'apart/go.mod', name: 'example.org/codec' }),
    ])
  );
});

test('go resolves a direct requirement in its workspace before it is a release or a technology', async () => {
  const result = await scan({
    'go.work': 'go 1.22\nuse (\n ./app\n ./orm\n)\nreplace github.com/jmoiron/sqlx => ./store\n',
    'app/go.mod': [
      'module example.org/app',
      'require example.org/pkg v1.0.0',
      'require gorm.io/gorm v1.25.0 // a member',
      'require github.com/jmoiron/sqlx v1.4.0 // a folder of the go.work',
      'require github.com/qiniu/qmgo v1.1.8 // a fork',
      'replace github.com/qiniu/qmgo => example.org/qmgo v1.1.9',
    ].join('\n'),
    'orm/go.mod': 'module gorm.io/gorm\n',
    'apart/go.mod': 'module example.org/apart\nrequire gorm.io/gorm v1.25.0\n',
  });
  const items = result.toJson('/', true).declarations ?? [];

  expect(items.map((d) => [d.path, d.name, d.version, d.alias]).sort()).toStrictEqual([
    ['apart/go.mod', 'gorm.io/gorm', 'v1.25.0', undefined],
    ['app/go.mod', 'example.org/pkg', 'v1.0.0', undefined],
    ['app/go.mod', 'example.org/qmgo', 'v1.1.9', 'github.com/qiniu/qmgo'],
  ]);

  // The code imports a fork by the path that it replaces.
  const named = result.evidence.filter((e) => e.kind === 'package');

  expect(named.map((e) => [e.path, e.value]).sort()).toStrictEqual([
    ['/apart/go.mod', 'gorm.io/gorm'],
    ['/app/go.mod', 'github.com/qiniu/qmgo'],
  ]);
});

test('go leaves a module that two members replace differently to the go.mod of each, and keeps the rest', async () => {
  const result = await scan({
    'go.work':
      'go 1.22\nuse (\n ./app\n ./tools/gen\n ./lib\n)\nreplace example.org/held => ./third\n',
    'app/go.mod': [
      'module example.org/app',
      'require example.org/codec v1.0.0 // indirect; one line, two targets',
      'require example.org/wire v1.1.0 // indirect; the line of a later member for this very release',
      'require example.org/core v1.0.0 // indirect; one folder, written from two places',
      'require example.org/held v1.0.0 // indirect; the go.work decides',
      'require example.org/lib v0.0.0 // indirect; a member',
      'replace example.org/codec => example.org/codec-a v1.0.1',
      'replace example.org/wire => example.org/wire-a v1.1.1',
      'replace example.org/core => ../core',
      'replace example.org/held => example.org/held-a v1.0.1',
    ].join('\n'),
    'tools/gen/go.mod': [
      'module example.org/gen',
      'require example.org/codec v1.0.0 // indirect',
      'replace example.org/codec => example.org/codec-b v1.0.2',
      'replace example.org/wire v1.1.0 => example.org/wire-b v1.1.2',
      'replace example.org/core => ../../core',
      'replace example.org/held => example.org/held-b v1.0.2',
    ].join('\n'),
    'lib/go.mod': 'module example.org/lib\nrequire example.org/core v1.0.0 // indirect\n',
  });
  const items = result.toJson('/', true).declarations ?? [];

  expect(items.map((d) => [d.path, d.name, d.version, d.alias]).sort()).toStrictEqual([
    ['app/go.mod', 'example.org/codec-a', 'v1.0.1', 'example.org/codec'],
    ['app/go.mod', 'example.org/wire-a', 'v1.1.1', 'example.org/wire'],
    ['tools/gen/go.mod', 'example.org/codec-b', 'v1.0.2', 'example.org/codec'],
  ]);
});

test('go takes the line of the last member, and in one go.mod the line for the release asked', async () => {
  const result = await scan({
    'go.work': 'go 1.22\nuse (\n ./app\n ./gen\n)\n',
    'app/go.mod': [
      'module example.org/app',
      'require example.org/wire v1.1.0 // indirect',
      'replace example.org/wire v1.1.0 => example.org/wire-a v1.1.1',
    ].join('\n'),
    'gen/go.mod': 'module example.org/gen\nreplace example.org/wire => example.org/wire-b v1.1.2\n',
    'apart/go.mod': [
      'module example.org/apart',
      'require example.org/wire v1.1.0 // indirect',
      'replace example.org/wire => example.org/wire-b v1.1.2',
      'replace example.org/wire v1.1.0 => example.org/wire-a v1.1.1',
    ].join('\n'),
  });
  const items = result.toJson('/', true).declarations ?? [];

  expect(items.map((d) => [d.path, d.name]).sort()).toStrictEqual([
    ['apart/go.mod', 'example.org/wire-a'],
    ['app/go.mod', 'example.org/wire-b'],
  ]);
});

test('config errors are reported without a URL, but lockfiles never supply endpoint evidence', async () => {
  const files = {
    '/packages.lock.json': '{"url":"https://api.openai.com"}',
    '/broken.json': '{"key":',
    '/source.js': String.raw`const url = "https:\/\/api.openai.com/v1";
const second = 'https:\/\/api.openai.com/v2';`,
  };
  const provider = new FakeProvider({
    files,
    paths: { '/': ['packages.lock.json', 'broken.json', 'source.js'] },
  });
  const gaps: string[] = [];
  const result = await analyser({ provider, onHostGap: (gap) => gaps.push(gap.path) });

  expect(gaps).toStrictEqual(['broken.json']);
  expect(result.mentions.map((m) => [m.path, m.line])).toStrictEqual([
    ['source.js', 1],
    ['source.js', 2],
  ]);
});

async function toolSites(tech: string, files: Record<string, string>): Promise<string[]> {
  // Daodan supplies the inventory explicitly, including files under vendor.
  const result = await scan(files, []);
  // scan flattens with merge, so each child's evidence is already at the root.
  return result
    .toJson('')
    .evidence.filter((entry) => entry.tech === tech)
    .map((entry) => entry.path + (entry.line === undefined ? '' : ':' + entry.line))
    .sort();
}

test('identifies Xcode by the project bundle, even under vendor', async () => {
  const files = {
    'vendor/App.xcodeproj/project.pbxproj': '{}',
    'other/project.pbxproj': '{}',
    'App.xcodeproj/copy/project.pbxproj': '{}',
    'View.swift': 'import SwiftUI',
  };

  expect(await toolSites('xcode', files)).toStrictEqual(['/vendor/App.xcodeproj/project.pbxproj']);
});

test('requires a Swift package directive and an actual PackageDescription import', async () => {
  const directive = '// swift-tools-version: 5.9\n';
  const files = {
    'lib/Package.swift':
      directive + '\nimport PackageDescription\nlet package = Package(name: "Store")',
    'copy/Package.swift': directive + 'let text = "import PackageDescription"',
    'Package.swift': 'import PackageDescription',
    'View.swift': 'import SwiftUI',
  };

  expect(await toolSites('swiftpm', files)).toStrictEqual(['/lib/Package.swift:3']);
});

test('distinguishes MSBuild project roots from sources and foreign XML', async () => {
  const files = {
    'lib/View.csproj': '<Project Sdk="Microsoft.NET.Sdk"/>',
    'native/App.vcxproj':
      '<?xml version="1.0"?>\n<Project xmlns="http://schemas.microsoft.com/developer/msbuild/2003"><Import Project="a.props"/></Project>',
    'wrong.csproj': '<Data><Project Sdk="Other"/></Data>',
    'foreign.vcxproj': '<Project xmlns="urn:other" Name="App"/>',
    'bad.csproj': '<Project>',
    'View.cs': 'class View {}',
  };

  expect(await toolSites('msbuild', files)).toStrictEqual([
    '/lib/View.csproj:1',
    '/native/App.vcxproj:2',
  ]);
  expect(await toolSites('nuget', files)).not.toContain('/native/App.vcxproj');
});

test('requires flake inputs and outputs on the outer Nix attribute set', async () => {
  const files = {
    'cli/flake.nix': '{ inputs.pkgs.url = "path:./pkgs";\n outputs = inputs: {}; }',
    'flake.nix': '{ inputs = {}; description = "outputs = inputs: {}"; }',
    'other/flake.nix': '{ nested = { inputs = {}; outputs = x: x; }; }',
    'broken/flake.nix': '{ inputs = {}; outputs = ; }',
    'package.nix': '{ inputs = {}; outputs = x: x; }',
  };

  expect(await toolSites('nix', files)).toStrictEqual(['/cli/flake.nix:2']);
});

test('records literal pip installs in Docker build commands without mistaking uv for pip', async () => {
  const files = {
    Dockerfile: [
      'FROM python',
      'RUN uv pip install -r requirements.txt',
      'RUN echo pip install -r requirements.txt',
      'RUN python -m pip install -r requirements.txt',
      'RUN pip install --no-cache-dir -r requirements.txt',
      'RUN pip install --upgrade pip',
      'RUN echo "pip install -r requirements.txt"',
    ].join('\n'),
    'requirements.txt': 'flask',
  };

  expect(await toolSites('pip', files)).toStrictEqual(['/Dockerfile:4', '/Dockerfile:5']);
});

test('locates pip in workflow run steps and ignores prose, uses and other shells', async () => {
  const ci = '.github/workflows/test.yml';
  const files = {
    [ci]: [
      'on: push',
      'jobs:',
      '  test:',
      '    steps:',
      '      - name: pip install -r requirements.txt',
      '        run: |',
      '          echo done',
      '          pip install -r requirements.txt',
      '      - run: python -m pip install --requirement deps.txt',
      '      - run: uv pip install -r requirements.txt',
      '      - run: pip install -r requirements.txt',
      '        shell: python',
      '      - uses: actions/setup-python@v5',
    ].join('\n'),
  };

  expect(await toolSites('pip', files)).toStrictEqual(['/' + ci + ':8', '/' + ci + ':9']);
});

test('distinguishes Sass and PostCSS packages from styles, plugin names and local projects', async () => {
  const files = {
    'web/package.json': JSON.stringify({
      devDependencies: { compiler: 'npm:sass@1', postcss: '^8' },
    }),
    'package.json': JSON.stringify({
      dependencies: {
        sass: 'workspace:*',
        postcss: 'file:..',
        'sass-parser': '1',
        '@tailwindcss/postcss': '4',
      },
    }),
    'web/main.scss': 'a { color: red }',
    'web/main.css': 'a { color: red }',
  };

  expect(await toolSites('sass', files)).toStrictEqual(['/web/package.json']);
  expect(await toolSites('postcss', files)).toStrictEqual(['/web/package.json']);
});

test('keeps individual Radix primitives next to a known package and excludes icons', async () => {
  const files = {
    'package.json': JSON.stringify({
      dependencies: {
        '@radix-ui/react-tooltip': '1',
        '@radix-ui/react-label': '2',
        '@radix-ui/react-dropdown-menu': '2',
        '@radix-ui/react-icons': '1',
        '@radix-ui/react-unknown': '1',
      },
    }),
    'dialog/package.json': JSON.stringify({ dependencies: { '@radix-ui/react-dialog': '1' } }),
  };
  const result = await scan(files);
  const evidence = result.toJson('').evidence;

  expect(
    evidence
      .filter((item) => item.tech === 'radixui')
      .map((item) => item.value)
      .sort()
  ).toStrictEqual([
    '@radix-ui/react-dialog',
    '@radix-ui/react-dropdown-menu',
    '@radix-ui/react-label',
    '@radix-ui/react-tooltip',
  ]);
  expect(await toolSites('radixicons', files)).toStrictEqual(['/package.json']);
});

function uvIndex(url: string): string {
  return `version = 1\n[[package]]\nname = "demo"\nversion = "1"\nsource = { registry = "${url}" }`;
}

test('requires a locked PyPI registry and keeps credentials and private indexes out', async () => {
  const project = '[project]\nname = "web"\nversion = "1"';
  const files = {
    'web/pyproject.toml': project,
    'web/uv.lock': uvIndex('https://pypi.org/simple/'),
    'mirror/pyproject.toml': project,
    'mirror/uv.lock': uvIndex('https://pypi.org.example.org/simple'),
    'local/pyproject.toml': project,
    'local/uv.lock': uvIndex('https://pypi.org/simple').replace('registry =', 'url ='),
    'unpaired/uv.lock': uvIndex('https://pypi.org/simple'),
    'broken/pyproject.toml': project,
    'broken/uv.lock': 'version = 1\n[[package',
    'private/pyproject.toml': project,
    'private/uv.lock': uvIndex('https://pypi.org@mirror.invalid/simple'),
  };
  const result = await scan(files);

  expect(await toolSites('pypi', files)).toStrictEqual(['/web/uv.lock']);
  expect(result.toJson('').evidence).toContainEqual(
    expect.objectContaining({ tech: 'pypi', value: 'pypi.org' })
  );
});

test('locates FFmpeg package operands in build instructions, including continued lines', async () => {
  const files = {
    Dockerfile: [
      'FROM debian',
      'RUN apt-get update && apt-get install -y \\',
      '    ffmpeg --no-install-recommends',
      'RUN echo apt-get install ffmpeg',
      'RUN apt-get remove ffmpeg',
      'RUN apt-get install -o ffmpeg',
      'FROM alpine',
      'RUN apk add --no-cache ffmpeg ffmpeg-libs',
      'RUN apk add --virtual ffmpeg curl',
      'RUN apk add ffprobe ffmpeg-libs',
      'RUN pip install ffmpeg',
    ].join('\n'),
    'win/Dockerfile': 'FROM debian\r\nRUN apt-get install -y \\\r\n  curl \\\r\n  ffmpeg\r\n',
    '.github/workflows/build.yml':
      'on: push\njobs:\n  build:\n    steps:\n      - run: apk add --no-cache ffmpeg',
  };

  expect(await toolSites('ffmpeg', files)).toStrictEqual([
    '/.github/workflows/build.yml:5',
    '/Dockerfile:3',
    '/Dockerfile:8',
    '/win/Dockerfile:4',
  ]);
});

test('finds a jsdom dependency independently of its Jest environment', async () => {
  const files = {
    'web/package.json': JSON.stringify({ devDependencies: { dom: 'npm:jsdom@27' } }),
    'demo/package.json': JSON.stringify({
      devDependencies: { '@types/jsdom': '1', 'jest-environment-jsdom': '1' },
      jest: { testEnvironment: 'jsdom' },
    }),
  };

  expect(await toolSites('jsdom', files)).toStrictEqual(['/web/package.json']);
});

test('finds Uvicorn in Python requirements and optional groups', async () => {
  const files = {
    'cli/requirements.txt': 'uvicorn[standard]==0.38.0',
    'api/pyproject.toml': '[project]\nname="app"\n[project.optional-dependencies]\nweb=["uvicorn"]',
    'other/requirements.txt': 'fastapi\nuvicorn-worker',
  };

  expect(await toolSites('uvicorn', files)).toStrictEqual([
    '/api/pyproject.toml',
    '/cli/requirements.txt',
  ]);
});

test('finds reqwest on a Cargo member and a renamed crate, excluding local paths', async () => {
  const files = {
    'Cargo.toml': '[workspace]\nmembers=["api"]\n[workspace.dependencies.reqwest]\nversion="0.11"',
    'api/Cargo.toml': '[package]\nname="api"\n[dependencies.reqwest]\nworkspace=true',
    'app/Cargo.toml':
      '[package]\nname="app"\n[dependencies]\nweb={package="reqwest",version="0.12"}',
    'local/Cargo.toml': '[package]\nname="demo"\n[dependencies]\nreqwest={path="../lib"}',
  };

  expect(await toolSites('reqwest', files)).toStrictEqual(['/api/Cargo.toml', '/app/Cargo.toml']);
});

test('reads the CocoaPods version in a paired lock without evaluating Ruby', async () => {
  const lock = 'PODS:\n  - Lib (1.0.0)\nCOCOAPODS: 1.16.2\n';
  const files = {
    'ios/Podfile': 'raise "do not run"',
    'ios/Podfile.lock': lock,
    'vendor/app/Podfile': 'target "Demo" do\nend',
    'vendor/app/Podfile.lock': lock,
    'alone/Podfile.lock': lock,
    'nested/Podfile': 'target "Demo" do\nend',
    'nested/Podfile.lock': 'other:\n  COCOAPODS: 1.16.2',
    'invalid/Podfile': 'target "Demo" do\nend',
    'invalid/Podfile.lock': 'COCOAPODS: [',
    'fake/Podfile': 'target "Demo" do\nend',
    'fake/Podfile.lock': 'COCOAPODS: unknown',
  };

  expect(await toolSites('cocoapods', files)).toStrictEqual([
    '/ios/Podfile.lock',
    '/vendor/app/Podfile.lock',
  ]);
});

test('attributes Google Fonts to CSS API stylesheets and redacts their queries', async () => {
  const files = {
    'app/index.html': [
      '<link rel="preconnect" href="https://fonts.googleapis.com">',
      '<link rel="stylesheet"',
      ' href="https://fonts.googleapis.com/css2?family=Inter&display=swap">',
      '<link rel="stylesheet" href="//fonts.googleapis.com/css?family=Open+Sans">',
      '<link rel="stylesheet" href="https://fonts.googleapis.com.invalid/css2?family=Other">',
      '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?display=swap">',
      '<link rel="stylesheet" href="https://fonts.googleapis.com/other?family=Other">',
      '<link rel="stylesheet" href="https://user@fonts.googleapis.com/css?family=Other">',
      '<link rel="preload" href="https://fonts.googleapis.com/css?family=Other">',
      '<script src="https://fonts.googleapis.com/css?family=Other"></script>',
    ].join('\n'),
    'local/index.html': '<link rel="stylesheet" href="static/fonts.css">',
    'vendor/lib/index.html':
      '<link rel="stylesheet" href="//fonts.googleapis.com/css?family=Nunito">',
  };

  expect(await toolSites('googlefonts', files)).toStrictEqual([
    '/app/index.html:3',
    '/app/index.html:4',
    '/vendor/lib/index.html:1',
  ]);

  const result = await scan(files, []);
  const sites = result.toJson('').evidence.filter((entry) => entry.tech === 'googlefonts');

  expect(new Set(sites.map((site) => site.value))).toStrictEqual(new Set(['fonts.googleapis.com']));
});

test('keeps package identities distinct from features, siblings and local paths', async () => {
  const files = {
    'client/package.json': JSON.stringify({
      dependencies: { cache: 'npm:@tanstack/react-query@5', i18next: '25', zustand: '5' },
      devDependencies: { husky: '9', 'lint-staged': '16', handlebars: '4' },
    }),
    'other/package.json': JSON.stringify({
      dependencies: { '@tanstack/react-router': '1', 'react-i18next': '1', mustache: '1' },
    }),
    'server/Cargo.toml':
      '[dependencies]\ncrossterm="0.29"\ntls={package="rustls",version="0.23"}\ntracing="0.1"',
    'other/Cargo.toml':
      '[dependencies]\nreqwest={version="0.12",features=["rustls-tls"]}\ntracing={path="../lib"}',
    'cli/requirements.txt': 'pytest-cov==7',
    'other/requirements.txt': 'coverage',
  };
  const result = await scan(files, []);
  const evidence = result.toJson('').evidence;
  for (const [file, ids] of Object.entries({
    '/client/package.json': [
      'tanstackquery',
      'i18next',
      'zustand',
      'husky',
      'lint-staged',
      'handlebars',
    ],
    '/server/Cargo.toml': ['crossterm', 'rustls', 'tracing'],
    '/cli/requirements.txt': ['pytest-cov'],
  })) {
    for (const tech of ids) {
      expect(
        evidence.filter((e) => e.tech === tech).map((e) => e.path),
        tech
      ).toStrictEqual([file]);
    }
  }
});

test('accepts a paired Cargo source and a Maven wrapper URL, excluding other registries', async () => {
  const lock = '[[package]]\nname="a"\nversion="1.0.0"\nsource="';
  const central = 'distributionUrl=https://repo.maven.apache.org/maven2/example.zip';
  const files = {
    'a/Cargo.toml': '[workspace]',
    'a/Cargo.lock': lock + 'registry+https://github.com/rust-lang/crates.io-index"',
    'b/Cargo.toml': '[workspace]',
    'b/Cargo.lock': lock + 'sparse+https://index.crates.io/"',
    'other/Cargo.toml': '[workspace]',
    'other/Cargo.lock': lock + 'sparse+https://index.crates.io.invalid/"',
    'alone/Cargo.lock': lock + 'sparse+https://index.crates.io/"',
    '.mvn/wrapper/maven-wrapper.properties': central,
    'lib/.mvn/wrapper/maven-wrapper.properties': central.replace('.org', '.org.invalid'),
    'other/maven-wrapper.properties': central,
  };

  expect(await toolSites('crates-io', files)).toStrictEqual(['/a/Cargo.lock', '/b/Cargo.lock']);
  expect(await toolSites('maven-central', files)).toStrictEqual([
    '/.mvn/wrapper/maven-wrapper.properties',
  ]);
});

const xcodeProject = (settings: string): string =>
  '// !$*UTF8*$!\n{ objects = { A = { isa = XCBuildConfiguration; buildSettings = { ' +
  settings +
  ' }; }; }; }';

test('uses only iOS settings from the same Xcode configuration', async () => {
  const ios = xcodeProject('SDKROOT = iphoneos; IPHONEOS_DEPLOYMENT_TARGET = 18.5;');
  const files = {
    'App.xcodeproj/project.pbxproj': ios,
    'Shell.xcodeproj/project.pbxproj': ios
      .replace('18.5', '14.0')
      .replace(
        'objects = {',
        'objects = { B = { isa = PBXShellScriptBuildPhase; shellPath = /bin/sh; };'
      ),
    'Mac.xcodeproj/project.pbxproj': ios.replace('iphoneos', 'macosx'),
    'Sample.xcodeproj/project.pbxproj': xcodeProject('SDKROOT = iphoneos;'),
    'Bad.xcodeproj/project.pbxproj': '{',
    'other/project.pbxproj': ios,
  };

  expect(await toolSites('ios', files)).toStrictEqual([
    '/App.xcodeproj/project.pbxproj',
    '/Shell.xcodeproj/project.pbxproj',
  ]);
});

test('separates Node test imports from ordinary string values', async () => {
  const files = {
    'test/a.js': "import { test } from 'node:test';",
    'test/b.cjs': "const { it } = require('node:test')",
    'c.js': "const message = 'node:test'; log('node:test'); require('node:assert')",
    'd.py': 'message = "node:test"',
  };

  expect(await toolSites('node-test', files)).toStrictEqual(['/test/a.js:1', '/test/b.cjs:1']);
});

test('preserves the CDN without inferring the package technology or leaking its URL', async () => {
  const files = {
    'index.html': [
      '<script src="//cdn.jsdelivr.net/npm/unknown-site-package?mode=test"></script>',
      '<script src="//unpkg.com/react"></script>',
      '<script src="//cdn.jsdelivr.net/gh/other"></script>',
      '<link rel="preload" href="//cdn.jsdelivr.net/npm/vue">',
    ].join('\n'),
  };

  expect(await toolSites('jsdelivr', files)).toStrictEqual(['/index.html:1']);
});

test('uses structured configuration fields for CI and Istio, including later documents', async () => {
  const gateway = 'apiVersion: networking.istio.io/v1\nkind: Gateway';
  const files = {
    '.buildkite/pipeline.yml': 'steps:\n  - command: echo ready',
    'other/pipeline.yml': 'steps:\n  - command: echo no',
    '.github/mergify.yml': 'queue_rules:\n  - name: active',
    '.mergify.yml': 'pull_request_rules: []',
    'gateway.yaml': 'kind: Service\n---\n' + gateway,
    'other.yaml': gateway.replace('networking.istio.io', 'gateway.networking.k8s.io'),
    'service.yaml': gateway.replace('Gateway', 'VirtualService'),
  };

  expect(await toolSites('buildkite', files)).toStrictEqual(['/.buildkite/pipeline.yml:2']);
  expect(await toolSites('mergify', files)).toStrictEqual(['/.github/mergify.yml:2']);
  expect(await toolSites('istio', files)).toStrictEqual(['/gateway.yaml:3']);
});

test('recognizes the publisher and the image only on the correct coordinates', async () => {
  const plugin =
    '<groupId>org.sonatype.central</groupId><artifactId>central-publishing-maven-plugin</artifactId>';
  const files = {
    'lib/pom.xml':
      '<project><artifactId>app</artifactId><build><plugins><plugin>' +
      plugin +
      '</plugin></plugins></build></project>',
    'other/pom.xml':
      '<project><artifactId>app</artifactId><parent><groupId>org.sonatype.oss</groupId></parent></project>',
    'auth/compose.yml': 'services:\n  oidc:\n    image: docker.io/authelia/authelia:latest',
    'other/compose.yml': 'services:\n  oidc:\n    image: private.invalid/authelia/authelia:1',
  };

  expect(await toolSites('sonatype', files)).toStrictEqual(['/lib/pom.xml']);
  expect(await toolSites('authelia', files)).toStrictEqual(['/auth/compose.yml']);
});

test('keeps Jina Reader URL references as mentions', async () => {
  const result = await scan({
    'app.js': 'const base = "https://r.jina.ai/";',
    'other.js': 'const home = "https://jina.ai/";',
  });

  expect(result.mentions.filter((m) => m.tech === 'jina-reader').map((m) => m.path)).toStrictEqual([
    'app.js',
  ]);
  expect(result.techs).not.toContain('jina-reader');
});
