import { describe, expect, it } from 'vitest';

import { analyser } from '../../../analyser/index.js';
import { rawList } from '../../../loader.js';
import { managersFor } from '../../../managerFiles.js';
import { flatten } from '../../../payload/helpers.js';
import { FakeProvider } from '../../../provider/fake.js';

import '../../../autoload.js';

/** What the files of one folder declare: `name version marker path:line`, without what a declaration leaves out. */
async function declared(files: Record<string, string>): Promise<string[]> {
  const provider = new FakeProvider({
    paths: { '/': Object.keys(files) },
    files: Object.fromEntries(Object.entries(files).map(([name, text]) => ['/' + name, text])),
  });
  const { declarations = [] } = flatten(await analyser({ provider }), { merge: true }).toJson(
    '/',
    true
  );
  return declarations.map((item) =>
    [item.name, item.version, item.marker, `${item.path}:${item.line}`].filter(Boolean).join(' ')
  );
}

describe('python lockfile: requirements.txt', () => {
  it('should match everything', async () => {
    const deps = [];
    for (const item of rawList) {
      if (item.type !== 'dependency' || item.ref.type !== 'python') {
        continue;
      }

      const example = 'example' in item.ref ? item.ref.example : item.ref.name;
      deps.push(`${example}==1.0.0`);
    }

    const lockfile: string = deps.join('\n');

    const res = await analyser({
      provider: new FakeProvider({
        paths: {
          '/': ['requirements.txt'],
        },
        files: {
          '/requirements.txt': lockfile,
        },
      }),
    });

    const merged = flatten(res, { merge: true });

    expect([...merged.techs].sort()).toMatchSnapshot();
    expect([...merged.dependencies].sort()).toMatchSnapshot();
  });

  it('should match weird syntax', async () => {
    const res = await analyser({
      provider: new FakeProvider({
        paths: {
          '/': ['requirements.txt'],
        },
        files: {
          '/requirements.txt': [
            // No version
            'tensorflow',
            // gte
            'algoliasearch>=1.9.1',
            // gte-lt
            'datadog>=1.4.3,<7.0.0',
          ].join('\n'),
        },
      }),
    });

    const merged = flatten(res, { merge: true });

    expect([...merged.techs].sort()).toMatchSnapshot();
    expect([...merged.dependencies].sort()).toMatchSnapshot();
  });
});

describe('python lockfile: pyproject.toml', () => {
  it('should match everything', async () => {
    const deps = [];
    for (const item of rawList) {
      if (item.type !== 'dependency' || item.ref.type !== 'python') {
        continue;
      }

      const example = 'example' in item.ref ? item.ref.example : item.ref.name;
      deps.push(`"${example}==1.0.0"`);
    }

    const lockfile = `[project]
name = "test"
description = "This is a test"

dependencies = [
${deps.join(',\r\n')}
]

[project.optional-dependencies]
memory = [
    "sentence-transformers>=4.0.2",
]

[tool.ruff]
line-length = 130
`;

    const res = await analyser({
      provider: new FakeProvider({
        paths: {
          '/': ['pyproject.toml'],
        },
        files: {
          '/pyproject.toml': lockfile,
        },
      }),
    });

    const merged = flatten(res, { merge: true });

    expect([...merged.techs].sort()).toMatchSnapshot();
    expect([...merged.dependencies].sort()).toMatchSnapshot();
  });

  it('should match license', async () => {
    const lockfile = `[project]
name = "test"
license = "ISC"
`;

    const res = await analyser({
      provider: new FakeProvider({
        paths: {
          '/': ['pyproject.toml'],
        },
        files: {
          '/pyproject.toml': lockfile,
        },
      }),
    });

    const merged = flatten(res, { merge: true });

    expect([...merged.licenses.values()]).toStrictEqual(['ISC']);
  });
});

describe('python lockfile: requirements files', () => {
  it('should read each name that its own file dictionary gives a requirements file', async () => {
    const names = [
      'dev_requirements.txt',
      'requirements-dev.txt',
      'requirements.docs.txt',
      'requirements_testing.txt',
      'requirements_all.pip',
    ];
    const other = ['requirements_testing.md', 'requirementstesting.txt', 'testing.txt'];
    const files = Object.fromEntries([...names, ...other].map((name) => [name, 'pytest==8.0']));

    const found = await declared(files);

    expect(names.every((name) => managersFor(name).includes('pip_requirements'))).toBe(true);
    expect(found.sort()).toStrictEqual(names.map((name) => `pytest ==8.0 ${name}:1`).sort());
  });
});
