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

  it('should name a URL by its egg fragment as pip does, and never take its ref for a version', async () => {
    const text = [
      'git+https://token@git.example.com/shop/widget.git@main#egg=widget',
      '-e git+ssh://git@git.example.com/shop/gizmo.git@v2#egg=Gizmo[all]&subdirectory=py',
      '--editable=hg+https://hg.example.com/gear@tip#subdirectory=src&egg=gear ; python_version < "3.13"',
      'https://files.example.com/bolt-1.2.tar.gz#egg=bolt; sys_platform == "linux"',
      // The form PEP 508 gives the same request.
      'nut @ git+https://git.example.com/shop/nut.git@main',
    ];

    expect(await declared({ 'requirements.txt': text.join('\n') })).toStrictEqual([
      'widget requirements.txt:1',
      'Gizmo requirements.txt:2',
      'gear python_version < "3.13" requirements.txt:3',
      'bolt sys_platform == "linux" requirements.txt:4',
      'nut requirements.txt:5',
    ]);
  });

  it('should name no distribution from a line that pip refuses', async () => {
    const refused = [
      // What a file of the same name holds for Apple's codesign, and the settings of another tool.
      'designated => anchor apple generic',
      'password = Summer2026',
      'API_KEY=Summer2026',
      ...['=<', '~', '!', '<<', '<>', '==>'].map((sign) => `widget ${sign} 2`),
      // More text after the versions, which can be a secret too.
      'widget==1.0 gadget==2.0',
      'widget==1.0#Summer2026',
      'widget==1.0 password=Summer2026',
      'widget>=1 <2',
      'widget==',
      'widget (>=1',
    ];
    const text = [
      ...refused,
      'one==1',
      'two === 1',
      'three!=1',
      'four ~=1.0',
      'five >=1,<2',
      'six<=1',
      'seven < 1',
      'eight>1',
      'nine==${NINE_VERSION}',
      'ten (>=1.0, <2)',
      'eleven>=1.1,!=1.5+cu118 , <1!3 ; python_version < "3.13"',
      'twelve[extra] ==1.0',
      'thirteen',
      'fourteen>=1,',
    ];

    const found = await declared({ 'requirements.txt': text.join('\n') });

    expect(found.map((item) => item.split(' ')[0])).toStrictEqual(
      text.slice(refused.length).map((line) => line.split(/[^a-z]/)[0])
    );
  });

  it('should end a requirement where pip reads the options of its line', async () => {
    const text = [
      'one==1.0 --config-settings editable_mode=compat',
      'two>=2,<3 --global-option="--with-key=Summer2026" --hash=sha256:0f0f',
      'three-four==3.0 ; python_version < "3.13" --hash=sha256:0f0f',
      '  -e git+https://git.example.test/five.git@main#egg=five --config-settings editable_mode=compat',
    ];

    expect(await declared({ 'requirements.txt': text.join('\n') })).toStrictEqual([
      'one ==1.0 requirements.txt:1',
      'two >=2,<3 requirements.txt:2',
      'three-four ==3.0 python_version < "3.13" requirements.txt:3',
      'five requirements.txt:4',
    ]);
  });

  it('should name no distribution from a path, or from a URL that does not say one', async () => {
    const text = [
      './libs/local#egg=local',
      '-e ../shared#egg=shared',
      'file:///srv/wheels/disk#egg=disk',
      'git+file:///srv/git/repo#egg=repo',
      // The host a `file:` URL can name is this machine, and only the URL of a repository keeps it.
      'git+file://localhost/srv/git/repo#egg=repo',
      String.raw`C:\libs\drive#egg=drive`,
      'git+https://git.example.com/shop/unnamed.git@main',
      'https://files.example.com/page#eggs=none',
      'https://files.example.com/page#egg=',
      '# git+https://git.example.com/shop/comment.git#egg=comment',
    ];

    expect(await declared({ 'requirements.txt': text.join('\n') })).toStrictEqual([]);
  });
});
