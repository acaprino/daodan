import { execFile } from 'node:child_process';
import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { promisify } from 'node:util';

import { expect, test } from 'vitest';

import { tsxImport } from '../../../tests/tsx.js';

import type { AnalyserJson } from '../../../types/index.js';

test('reads literal FROM repositories through the CLI and skips stages, comments and heredoc bodies', async () => {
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
        'FROM registry.internal:5000/acme/mongo:2@sha256:abc AS private',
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
        ['docker', 'registry.internal:5000/acme/mongo', '2@sha256:abc'],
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
        ['docker', 'nginx', '${GO_VERSION:+stable}'],
      ])
    );
  } finally {
    await fs.rm(cwd, { recursive: true, force: true });
  }
}, 20_000);

test('takes a Dockerfile whose name goes on without an extension, never a file about one or a template', async () => {
  const cwd = await fs.mkdtemp(path.join(os.tmpdir(), 'specfy-dockerfile-'));
  try {
    await fs.writeFile(path.join(cwd, 'Dockerfile-prod'), 'FROM node:22\n');
    await fs.writeFile(path.join(cwd, 'dockerfile_agent'), 'FROM golang:1.27\n');
    await fs.writeFile(path.join(cwd, 'dockerfile-copy.test.js'), 'FROM mysql:8\n');
    await fs.writeFile(path.join(cwd, 'Dockerfile-notes.md'), 'FROM redis:7\n');
    await fs.writeFile(
      path.join(cwd, 'Dockerfile.j2'),
      'FROM {{ base }}\nFROM <image>\nFROM acme/web@{{ digest }} AS web\nFROM nginx:1\nCOPY --from=web / /\n'
    );
    const cli = path.join(import.meta.dirname, '../../../cli.ts');
    await promisify(execFile)(process.execPath, ['--import', tsxImport, cli, '.', '--flat'], {
      cwd,
    });
    const result = JSON.parse(
      await fs.readFile(path.join(cwd, 'output.json'), 'utf8')
    ) as AnalyserJson;

    // The stage `web` of the template is no image.
    expect(result.dependencies).toHaveLength(4);
    expect(result.dependencies).toStrictEqual(
      expect.arrayContaining([
        ['docker', 'node', '22'],
        ['docker', 'golang', '1.27'],
        ['docker', 'acme/web', expect.any(String)],
        ['docker', 'nginx', '1'],
      ])
    );
  } finally {
    await fs.rm(cwd, { recursive: true, force: true });
  }
}, 20_000);
