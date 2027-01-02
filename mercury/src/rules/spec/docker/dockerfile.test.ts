import { execFile } from 'node:child_process';
import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { promisify } from 'node:util';

import { expect, test } from 'vitest';

import { analyser } from '../../../analyser/index.js';
import { Inventory } from '../../../inventory.js';
import { flatten } from '../../../payload/helpers.js';
import { FakeProvider } from '../../../provider/fake.js';
import { tsxImport } from '../../../tests/tsx.js';
import '../../../autoload.js';

import type { AnalyserJson } from '../../../types/index.js';

interface Said {
  /** Each with its version if it has one. */
  images: string[];
  techs: string[];
  gaps: { path: string; reason: string }[];
}

/** What an analysis says of a project with one file. */
async function read(name: string, text: string): Promise<Said> {
  const inventory = new Inventory();
  const provider = new FakeProvider({ paths: { '/': [name] }, files: { [`/${name}`]: text } });
  const result = flatten(await analyser({ provider, inventory }), { merge: true });
  const declared = (result.toJson('', true).declarations ?? [])
    .filter((item) => item.type === 'docker')
    .map((item) => (item.version === undefined ? item.name : `${item.name}:${item.version}`));
  return { images: declared.sort(), techs: [...result.techs].sort(), gaps: inventory.readerGaps };
}

/** The images that a Dockerfile declares. */
async function images(...lines: string[]): Promise<string[]> {
  const said = await read('Dockerfile', lines.join('\n'));
  return said.images;
}

test('reads literal FROM repositories through the CLI and skips stages, comments and heredoc bodies', async () => {
  const pinned = `2@sha256:${'a'.repeat(64)}`;
  const cwd = await fs.mkdtemp(path.join(os.tmpdir(), 'specfy-dockerfile-'));
  try {
    await fs.writeFile(
      path.join(cwd, 'Dockerfile'),
      [
        '# FROM rabbitmq:1',
        'ARG BASE',
        'FROM --platform=$BUILDPLATFORM docker.io/library/redis:7 AS cache',
        'FROM CACHE AS reuse',
        'FROM scratch AS empty',
        'FROM ${BASE} AS dynamic',
        `FROM registry.internal:5000/acme/mongo:${pinned} AS private`,
        'FROM mysql:weak-word@registry.internal/acme/mysql:8 AS refused',
        'RUN <<EOF',
        'FROM mysql:8',
        'EOF',
      ].join('\n')
    );
    await fs.writeFile(path.join(cwd, 'Dockerfile.web'), 'FROM nginx:${TAG}\n');
    await fs.writeFile(path.join(cwd, 'Dockerfile.web.dockerignore'), 'FROM traefik:1\n');
    const cli = path.join(import.meta.dirname, '../../../cli.ts');
    await promisify(execFile)(process.execPath, ['--import', tsxImport, cli, '.', '--flat'], {
      cwd,
    });
    const result = JSON.parse(
      await fs.readFile(path.join(cwd, 'output.json'), 'utf8')
    ) as AnalyserJson;

    expect(result.dependencies).toHaveLength(3);
    expect(result.dependencies).toStrictEqual(
      expect.arrayContaining([
        ['docker', 'redis', '7'],
        ['docker', 'registry.internal:5000/acme/mongo', pinned],
        ['docker', 'nginx', '${TAG}'],
      ])
    );
    expect(result.techs).toStrictEqual(expect.arrayContaining(['redis', 'nginx', 'docker']));

    for (const tech of ['mongodb', 'mysql', 'rabbitmq', 'traefik'])
      expect(result.techs).not.toContain(tech);
  } finally {
    await fs.rm(cwd, { recursive: true, force: true });
  }
}, 20_000);

test('declares an image that a build only copies from or mounts, never a stage, a position or a variable', async () => {
  const cwd = await fs.mkdtemp(path.join(os.tmpdir(), 'specfy-dockerfile-'));
  try {
    await fs.writeFile(
      path.join(cwd, 'Dockerfile'),
      [
        'FROM node:22 AS build',
        'COPY --link --from=registry.internal:5000/acme/tool:1.4 /tool /usr/bin/tool',
        'RUN --mount=type=cache,target=/cache --mount=type=bind,from=golang:1.24,target=/go true',
        'COPY --from=Build /app /app',
        'COPY --from=0 /app /copy',
        'COPY --from=later /app /last',
        'COPY --from=mysql:${TAG} /app /variable',
        'COPY --from=scratch /app /empty',
        'RUN --mount=from=build,source=/app,target=/app true',
        'RUN <<EOF',
        'COPY --from=redis:7 /a /b',
        'EOF',
        '# COPY --from=nginx:1 /a /b',
        'FROM scratch AS later',
      ].join('\n')
    );
    const cli = path.join(import.meta.dirname, '../../../cli.ts');
    await promisify(execFile)(process.execPath, ['--import', tsxImport, cli, '.', '--flat'], {
      cwd,
    });
    const result = JSON.parse(
      await fs.readFile(path.join(cwd, 'output.json'), 'utf8')
    ) as AnalyserJson;

    expect(result.dependencies).toHaveLength(3);
    expect(result.dependencies).toStrictEqual(
      expect.arrayContaining([
        ['docker', 'node', '22'],
        ['docker', 'registry.internal:5000/acme/tool', '1.4'],
        ['docker', 'golang', '1.24'],
      ])
    );

    for (const tech of ['mysql', 'redis', 'nginx']) expect(result.techs).not.toContain(tech);
  } finally {
    await fs.rm(cwd, { recursive: true, force: true });
  }
}, 20_000);

test('resolves a base image with the default of its build argument, as a plain build does', async () => {
  const cwd = await fs.mkdtemp(path.join(os.tmpdir(), 'specfy-dockerfile-'));
  try {
    await fs.writeFile(
      path.join(cwd, 'Dockerfile'),
      [
        'ARG GO_VERSION="1.27"',
        'ARG RUNTIME=registry.internal:5000/acme/run:nonroot',
        'ARG TAG',
        'FROM golang:${GO_VERSION}-alpine AS build',
        'ARG LATE=9',
        'FROM mysql:${LATE} AS late',
        'FROM redis:${TAG} AS unset',
        'FROM nginx:${GO_VERSION:+stable} AS other',
        'FROM ${MISSING} AS missing',
        'FROM ${RUNTIME}',
      ].join('\n')
    );
    const cli = path.join(import.meta.dirname, '../../../cli.ts');
    await promisify(execFile)(process.execPath, ['--import', tsxImport, cli, '.', '--flat'], {
      cwd,
    });
    const result = JSON.parse(
      await fs.readFile(path.join(cwd, 'output.json'), 'utf8')
    ) as AnalyserJson;

    // An argument below the first FROM is not one of its bases' (docs.docker.com/reference/dockerfile, ARG and FROM).
    expect(result.dependencies).toHaveLength(5);
    expect(result.dependencies).toStrictEqual(
      expect.arrayContaining([
        ['docker', 'golang', '1.27-alpine'],
        ['docker', 'registry.internal:5000/acme/run', 'nonroot'],
        ['docker', 'mysql', '${LATE}'],
        ['docker', 'redis', '${TAG}'],
        ['docker', 'nginx', 'stable'],
      ])
    );
  } finally {
    await fs.rm(cwd, { recursive: true, force: true });
  }
}, 20_000);

// The names of Renovate's `dockerfile` manager. What a file holds decides, whatever its extension is.
test.each([
  'Dockerfile-prod',
  'dockerfile_agent',
  'Dockerfile-py3.12',
  'Dockerfile-dev.amd64',
  'dockerfile-node-18.x',
  'Containerfile-f41.1',
  'Dockerfile for web',
  'Dockerfile.go',
  'web.Containerfile',
])('takes the image of a Dockerfile named %s', async (name) => {
  await expect(read(name, 'FROM node:22.1.0\n')).resolves.toMatchObject({
    images: ['node:22.1.0'],
    gaps: [],
  });
});

test.each(
  Object.entries({
    'a guide': [
      'Dockerfile.md',
      '# The image\n\nFrom the shop, run this.\n\n    FROM node:22.1.0\n',
    ],
    'a guide that opens with the line of one': [
      'Dockerfile.md',
      '# The image\n\nFROM node:22.1.0\n\nThe shop runs on it.\n',
    ],
    'the instructions of an assistant': [
      'dockerfile-sync.instructions.md',
      '---\napplyTo: "**/Dockerfile*"\n---\n\n```dockerfile\nFROM node:22.1.0\n```\n',
    ],
    'a module': [
      'dockerfile.py',
      'from fastapi import APIRouter\nfrom shop.orders import models\n',
    ],
    'a test': [
      'dockerfile-copy.test.js',
      "import { test } from 'vitest';\n\ntest('copies', () => build('FROM mysql:8'));\n",
    ],
    'the ignore file of one': ['Dockerfile-py3.12.dockerignore', 'FROM node:22.1.0\n'],
  })
)('has nothing to say of %s whose name starts as a Dockerfile', async (_, [name, text]) => {
  await expect(read(name, text)).resolves.toMatchObject({ images: [], gaps: [] });
});

test('keeps an image whose tag has a variable with no value, also where the form of the variable holds a slash', async () => {
  // BuildKit fills TARGETPLATFORM at build time and replaces its slash. Only the version of the image is unknown here.
  await expect(
    images(
      'ARG GO=1.27',
      'ARG DASHES=${TARGETPLATFORM/\\//-}',
      'FROM golang:${GO}-${DASHES} AS build',
      'FROM rust:${TARGETPLATFORM/\\//-} AS direct',
      'FROM alpine:3.20'
    )
  ).resolves.toStrictEqual(['alpine:3.20', 'golang', 'rust']);

  // A port or a folder that nobody gives hides the name of the image.
  await expect(
    images('ARG PORT', 'FROM localhost:${PORT}/acme/node:22', 'FROM acme/${FOLDER}/node:22')
  ).resolves.toStrictEqual([]);

  // A default that is a whole value still gives the repository.
  await expect(
    images('ARG HUB=registry.internal:5000', 'ARG TAG', 'FROM ${HUB}/acme/web:${TAG}')
  ).resolves.toStrictEqual(['registry.internal:5000/acme/web']);
});

// BuildKit v0.35.1 answers «FROM requires either one or three arguments», or that no FROM comes first.
test.each(
  Object.entries({
    'another first line': ['Dockerfile', 'RUN npm ci\nFROM node:22.1.0\n'],
    'a stage without AS': ['Dockerfile-py3.12', 'FROM node:22.1.0 build\nRUN npm ci\n'],
    'another word for AS': ['web.dockerfile', 'FROM node:22.1.0 IS build\n'],
    'a comment after the image': ['Dockerfile', 'FROM node:22.1.0 # the base\n'],
    'a FROM without an image': ['Dockerfile', 'FROM node:22.1.0\nFROM\n'],
    'a template': ['Dockerfile.j2', 'FROM node:{{ version }} AS web\nFROM nginx:1\nRUN npm ci\n'],
  })
)('takes nothing from a file that BuildKit refuses, and says so: %s', async (_, [name, text]) => {
  const said = await read(name, text);

  expect(said.images).toStrictEqual([]);
  expect(said.techs.filter((tech) => tech !== 'python')).toStrictEqual([]);
  expect(said.gaps).toStrictEqual([{ path: name, reason: 'invalid-or-unsupported' }]);
});

test.each(
  Object.entries({
    'lower case': ['Dockerfile', 'from node:22.1.0 as web\n'],
    'an argument first': ['Dockerfile.web', 'ARG NODE=22.1.0\nFROM node:${NODE}\n'],
    'a platform': ['web.Dockerfile', 'FROM --platform=$BUILDPLATFORM node:22.1.0 AS web\n'],
    'a directive and a comment first': [
      'Dockerfile',
      '# syntax=docker/dockerfile:1\n\n# FROM the hub\nFROM node:22.1.0\n',
    ],
    'an image on another line': [
      'Dockerfile',
      'FROM \\\n  # the base\n  node:22.1.0 \\\n  AS web\n',
    ],
  })
)('takes the image of a Dockerfile with %s', async (_, [name, text]) => {
  const said = await read(name, text);

  expect(said).toMatchObject({ images: ['node:22.1.0'], gaps: [] });
});

test('has nothing to say of a Dockerfile with only comments', async () => {
  const said = await read('Dockerfile', '# FROM node:22.1.0\n');

  expect(said).toStrictEqual({ images: [], techs: [], gaps: [] });
});

// What BuildKit v0.35.1 gives for these files with no build argument.
test.each([
  ['node:22.1.0-alpine', 'ARG NODE=22.1.0', 'ARG BASE=node:${NODE}-alpine', 'FROM ${BASE}'],
  ['node:22.1.0', 'ARG REGISTRY=""', 'FROM ${REGISTRY}node:22.1.0'],
  ['node:22.1.0', 'ARG NODE=', 'FROM node:${NODE}22.1.0'],
  ['localhost:5000/acme/node:22.1.0', 'ARG REG=localhost:5000', 'FROM ${REG}/acme/node:22.1.0'],
  ['node:22', 'ARG NODE=20', 'ARG NODE=22', 'FROM node:${NODE}'],
  ['python:3.12', 'ARG NODE=22 PY=3.12', 'FROM python:${PY}'],
  ['node:22.1.0', 'FROM "node:22.1.0"'],
  ['node:22.1.0', 'FROM node:${NODE:-22.1.0}'],
  ['node:22.1.0', 'ARG ALT', 'FROM node:22.1.0${ALT:+-$ALT}'],
  ['node:22.1.0-alpine', 'ARG ALT=alpine', 'FROM node:22.1.0${ALT:+-$ALT}'],
  // One variable inside the word of another, as in BuildKit's own cases (shell/envVarTest).
  ['python:3.13', 'ARG B=python:3.13', 'FROM ${A:-${B}}'],
  ['python:3.13', 'ARG B=python:3.13', 'ARG IMAGE=${A:-${B}}', 'FROM ${IMAGE}'],
  ['acme/node:22.1.0', 'FROM ${HUB:-${ORG:-acme}}/node:${A:-${B:-${C:-22.1.0}}}'],
  ['node:22.1.0-alpine', 'ARG A=22.1.0', 'FROM node:${A:-${B}}-alpine'],
  ['node:22.1.0-alpine', 'ARG A=22.1.0', 'FROM node:${A:+${A}-}alpine'],
  ['node:22.1.0', 'ARG B=alpine', 'ARG A=', 'FROM node:22.1.0${A:+-${B}}'],
])('reads %s, as BuildKit does, from its arguments: %s', async (image, ...lines) => {
  await expect(images(...lines)).resolves.toStrictEqual([image]);
});

test('gives an argument the values of the ones above it, without its quotes', async () => {
  const bases = [
    'ARG PYTHON=3.13',
    'ARG DEBIAN=bookworm',
    'ARG IMAGE="python:${PYTHON}-slim-$DEBIAN"',
  ];

  await expect(images(...bases, 'FROM ${IMAGE} AS builder')).resolves.toStrictEqual([
    'python:3.13-slim-bookworm',
  ]);

  // An argument without a default keeps the value it had. One below the line that names it is not known there.
  await expect(
    images(
      ...bases,
      'ARG IMAGE',
      'ARG WEB=node:${NODE:-22}',
      'ARG NODE=18',
      'FROM ${IMAGE}',
      'FROM $WEB'
    )
  ).resolves.toStrictEqual(['node:22', 'python:3.13-slim-bookworm']);

  // Single quotes keep the name of a variable as text, which is no version.
  await expect(
    images('ARG NODE=22', "ARG IMAGE='node:${NODE}'", 'FROM ${IMAGE}')
  ).resolves.toStrictEqual(['node']);
});

test('keeps the image without a version where only a shell, or the build, gives its tag', async () => {
  await expect(
    images(
      'ARG GO=go1.27.3',
      'ARG PY=3_12',
      'ARG ARCH_PY=3.12',
      'FROM golang:${GO#go} AS head',
      'FROM rust:${GO%.*} AS tail',
      'FROM python:${PY/_/.} AS replaced',
      'FROM node:${NODE:-${ARCH}_PY} AS nested',
      'FROM ${PHP:-php:${TARGETARCH}} AS whole',
      'FROM ruby:3.4-${TARGETARCH}'
    )
  ).resolves.toStrictEqual(['golang', 'node', 'php', 'python', 'ruby', 'rust']);

  // What a quote or a backslash keeps as text is no image.
  await expect(
    images('ARG B=python:3.13', "FROM ${A:-'${B}'}", 'FROM ${A:-\\${B}}')
  ).resolves.toStrictEqual([]);
});

test('stops at the length of a reference in a chain of arguments that doubles at every line', async () => {
  const chain = Array.from({ length: 60 }, (_, at) => `ARG A${at + 1}=$A${at}$A${at}`);
  const started = performance.now();

  await expect(
    images('ARG A0=22', ...chain, 'FROM node:${A60}', `FROM redis:${'$A1'.repeat(200_000)}`)
  ).resolves.toStrictEqual(['node', 'redis']);

  // A variable inside another, as deep as a reference can hold, and a value that names itself.
  const deep = `${'${A:-'.repeat(169)}x${'}'.repeat(169)}`;

  await expect(
    images("ARG B='${B}'", `FROM node:${deep}`, 'FROM redis:${A:-${B}}')
  ).resolves.toStrictEqual(['node:x', 'redis']);

  expect(performance.now() - started).toBeLessThan(5000);
});

// BuildKit v0.35.1's extractBuilderFlags (parser/split_command.go).
test.each([
  ['COPY --from="caddy:2.8" /a /b'],
  ["COPY --chown='1000:1000' --from='caddy:2.8' /a /b"],
  ['COPY --"from"=caddy:2.8 ["a b", "/c"]'],
  ['RUN --mount=type=bind,"from=caddy:2.8",target=/a true'],
  ['RUN --mount=type=bind,from="caddy:2.8",target=/a true'],
  ['RUN --mount="type=bind,from=caddy:2.8,target=/a" true'],
  ['RUN --mount=type=bind,target="/my dir",from=caddy:2.8 true'],
  [
    'RUN --mount=type=cache,target=/c \\\n  # the program\n  --mount=type=bind,"from=caddy:2.8" \\\n  true',
  ],
])('reads an image through the quotes of a flag, as BuildKit does: %s', async (line) => {
  await expect(images('FROM alpine:3.20', line)).resolves.toStrictEqual([
    'alpine:3.20',
    'caddy:2.8',
  ]);
});

test.each([
  ['RUN "--mount=from=mysql:8" true'],
  ['RUN build--all --mount=from=mysql:8 true'],
  ['RUN echo "--mount=from=mysql:8"'],
  ['COPY --from="build" /a /b'],
  ['COPY --from="0" /a /b'],
])('takes no image from what is no flag, or names a stage: %s', async (line) => {
  await expect(images('FROM alpine:3.20 AS build', line)).resolves.toStrictEqual(['alpine:3.20']);
});

test('takes a tool, never a service, from an image that a build only copies from or mounts', async () => {
  const said = await read(
    'Dockerfile',
    [
      'FROM alpine:3.20',
      'COPY --from=redis:7 /usr/local/bin/redis-cli /usr/local/bin/',
      'RUN --mount=type=bind,from=postgres:16,target=/pg /pg/usr/local/bin/pg_dump --version',
      'COPY --from=golang:1.27 /usr/local/go /usr/local/go',
    ].join('\n')
  );

  expect(said.images).toStrictEqual(['alpine:3.20', 'golang:1.27', 'postgres:16', 'redis:7']);
  expect(said.techs).toStrictEqual(['docker', 'golang']);

  // What a stage runs on is a service of the project, also where another stage copies from it.
  await expect(
    read('Dockerfile', 'FROM redis:7\nCOPY --from=redis:7 /a /b\nCOPY --from=nginx:1.27 /c /d\n')
  ).resolves.toMatchObject({ images: ['nginx:1.27', 'redis:7'], techs: ['docker', 'redis'] });
});

test('says which instruction names an image that no FROM does', async () => {
  const provider = new FakeProvider({
    paths: { '/': ['Dockerfile'] },
    files: {
      '/Dockerfile': [
        'FROM node:22.1.0',
        'COPY --from=node:16 /usr/local/bin/node /opt/node16',
        'RUN --mount=from=golang:1.27,target=/go true',
        'COPY --from=docker.io/library/node:22.1.0 /a /b',
      ].join('\n'),
    },
  });
  const result = flatten(await analyser({ provider, inventory: new Inventory() }), { merge: true });
  const declared = result.toJson('', true).declarations ?? [];

  expect(declared.map(({ name, version, group }) => [name, version, group])).toStrictEqual([
    ['node', '22.1.0', undefined],
    ['node', '16', 'COPY'],
    ['golang', '1.27', 'RUN'],
  ]);
});
