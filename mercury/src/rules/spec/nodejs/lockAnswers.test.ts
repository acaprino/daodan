import { readFileSync } from 'node:fs';

import { parseSyml } from '@yarnpkg/parsers';
import { expect, test } from 'vitest';
import { parse } from 'yaml';

import { readLock } from './lockfiles.js';

import type { Lock } from './lockfiles.js';
import type { Rulings } from './overrides.js';

// Mercury's reading of the lockfiles that pnpm and Yarn wrote for invented projects, against the answers of the package
// managers (benchmarks/lock-answers.mjs). Mercury can leave a release out. It never puts one where they do not.

interface Project<T> {
  files: Record<string, string>;
  answer: T;
}

const data = JSON.parse(readFileSync('benchmarks/lock-answers.json', 'utf8')) as {
  pnpm: Record<string, Project<string[]>>;
  yarn: Record<string, Project<Record<string, string>>>;
  yarn1: Record<string, Project<string[]>>;
};

function read(name: string, files: Record<string, string>): { lock: Lock } & Rulings {
  const docs = new Map(
    Object.entries(files)
      .filter(([file]) => /package\.json$|^\.yarnrc\.yml$/.test(file))
      .map(([file, text]) => [file, file.endsWith('json') ? JSON.parse(text) : parseSyml(text)])
  );
  const { lock, rulings } = readLock(name, { text: files[name], files: docs });
  return { lock, ...rulings(docs) };
}

/** What only one side says, by project. */
function compare<T>(
  projects: Record<string, Project<T>>,
  sides: (project: Project<T>) => { mine: string[]; theirs: string[] }
): { wrong: Record<string, string[]>; left: Record<string, string[]> } {
  const wrong: Record<string, string[]> = {};
  const left: Record<string, string[]> = {};
  for (const [name, project] of Object.entries(projects)) {
    const { mine, theirs } = sides(project);
    const more = mine.filter((one) => !theirs.includes(one));
    const less = theirs.filter((one) => !mine.includes(one));
    if (more.length > 0) wrong[name] = more;
    if (less.length > 0) left[name] = less;
  }
  return { wrong, left };
}

test('ties the rules of a pnpm lockfile to releases that pnpm gives them', () => {
  const { wrong, left } = compare(data.pnpm, ({ files, answer }) => {
    const { rules } = read('pnpm-lock.yaml', files);
    const { overrides = {} } = parse(files['pnpm-lock.yaml']) as { overrides?: object };
    const keys = Object.keys(overrides);
    const mine = rules.flatMap(({ locations }, n) =>
      [...locations].map((at) => `${keys[n]} -> ${at.replace(/\(.*/, '')}`)
    );
    return { mine, theirs: answer };
  });

  expect(wrong).toStrictEqual({});
  // A folder, a file or an address is no release of a registry.
  expect(left).toMatchInlineSnapshot(`
    {
      "lock-direct-link": [
        "is-number -> is-number@link:vendor/is-number",
      ],
      "value-file": [
        "is-number -> is-number@file:vendor/is-number",
      ],
      "value-link": [
        "is-number -> is-number@link:vendor/is-number",
      ],
      "value-tarball": [
        "is-number -> is-number@7.0.0",
      ],
      "value-workspace": [
        "is-number -> is-number@link:packages/num",
      ],
    }
  `);
});

/** A locator without the copy for some peers, and the package under a patch. */
const plain = (locator: string): string =>
  decodeURIComponent(
    locator.replace(/virtual:[\da-f]+#/, '').replace(/^.+@patch:([^#]+)#.*/, '$1')
  );

test('gives each request of a Yarn lockfile the release that Yarn gives it', () => {
  const { wrong, left } = compare(data.yarn, ({ files, answer }) => {
    const { lock } = read('yarn.lock', files);
    const releases = new Map(
      lock.nodes.map(({ key, name, version }) => [key, `${name}@npm:${version}`])
    );
    const owner = (folder: string): string => {
      const { name } = JSON.parse(
        files[folder === '.' ? 'package.json' : `${folder}/package.json`]
      ) as { name: string };
      return `${name}@workspace:${folder}`;
    };
    return {
      mine: [
        ...lock.roots.map(({ from, name, to }) => `${owner(from)} ${name} -> ${releases.get(to)}`),
        ...lock.edges.map(
          ({ from, name, to }) => `${releases.get(from)} ${name} -> ${releases.get(to)}`
        ),
      ],
      theirs: Object.entries(answer)
        .filter(([, locator]) => !locator.includes('@workspace:'))
        .map(([request, locator]) => `${plain(request)} -> ${plain(locator)}`),
    };
  });

  expect(wrong).toStrictEqual({});
  expect(left).toMatchInlineSnapshot(`
    {
      "extension": [
        "c@npm:1.0.0 fork -> fork@npm:1.0.0",
      ],
      "extension_rule": [
        "c@npm:1.0.0 fork -> fork@npm:2.0.0",
      ],
      "git_http": [
        "a@npm:1.0.0 b -> b@http://localhost:48733/gitb.git#commit=535d89f5ec89444bfc066f0d73af082d2c2d6b74",
      ],
      "git_http_scoped": [
        "a@npm:1.0.0 b -> b@http://localhost:48733/gitb.git#commit=535d89f5ec89444bfc066f0d73af082d2c2d6b74",
      ],
      "value_file": [
        "a@npm:1.0.0 b -> b@file:./local#./local::hash=612a80&locator=root@workspace:.",
        "c@npm:1.0.0 b -> b@file:./local#./local::hash=612a80&locator=root@workspace:.",
      ],
      "value_link": [
        "a@npm:1.0.0 b -> b@link:./local::locator=root@workspace:.",
        "c@npm:1.0.0 b -> b@link:./local::locator=root@workspace:.",
      ],
      "value_portal": [
        "a@npm:1.0.0 b -> b@portal:./local::locator=root@workspace:.",
        "c@npm:1.0.0 b -> b@portal:./local::locator=root@workspace:.",
      ],
      "value_tarball": [
        "a@npm:1.0.0 b -> b@http://localhost:48731/b/-/b-3.0.0.tgz",
        "c@npm:1.0.0 b -> b@http://localhost:48731/b/-/b-3.0.0.tgz",
      ],
    }
  `);
});

test('lists the releases that Yarn 1 installs from its lockfile', () => {
  const { wrong, left } = compare(data.yarn1, ({ files, answer }) => ({
    mine: read('yarn.lock', files).lock.nodes.map(({ name, version }) => `${name}@${version}`),
    theirs: answer,
  }));

  expect(wrong).toStrictEqual({});
  expect(left).toMatchInlineSnapshot(`
    {
      "value_file": [
        "b@9.0.0",
      ],
    }
  `);
});
