import { describe, expect, it } from 'vitest';

import { analyser } from '../../../analyser/index.js';
import { rawList } from '../../../loader.js';
import { flatten } from '../../../payload/helpers.js';
import { FakeProvider } from '../../../provider/fake.js';
import '../../../autoload.js';

const dockerCompose: string[] = [
  `version: '3'
services:`,
];
for (const item of rawList) {
  if (item.type !== 'dependency' || item.ref.type !== 'docker') {
    continue;
  }

  const example = 'example' in item.ref ? item.ref.example : `${item.ref.name}:0.0.0`;
  const [name] = example.split(':');
  dockerCompose.push(`
  ${name}:
    image: ${example}
`);
}

describe('docker', () => {
  it('should recognize modern Compose build services and images inherited from extension anchors', async () => {
    const provider = new FakeProvider({
      paths: { '/': ['compose.yaml', 'docker-compose.override.yml'] },
      files: {
        '/compose.yaml':
          'x-cache: &cache\n  image: redis:7\nservices:\n  cache:\n    <<: *cache\n  api:\n    build: .\n',
        '/docker-compose.override.yml': 'services:\n  example:\n    address: postgres:15\n',
      },
    });
    const result = flatten(await analyser({ provider }), { merge: true });

    expect([...result.techs]).toStrictEqual(expect.arrayContaining(['docker', 'redis']));
    expect(result.techs.has('postgresql')).toBe(false);

    const unrelated = new FakeProvider({
      paths: { '/': ['docker-compose.yml'] },
      files: {
        '/docker-compose.yml': 'services:\n  example:\n    address: postgres:15\n',
      },
    });

    expect(
      flatten(await analyser({ provider: unrelated }), { merge: true }).techs.has('docker')
    ).toBe(false);

    const build = new FakeProvider({
      paths: { '/': ['compose.yml'] },
      files: {
        '/compose.yml': 'services:\n  api:\n    build: .\n',
      },
    });

    expect(flatten(await analyser({ provider: build }), { merge: true }).techs.has('docker')).toBe(
      true
    );
  });

  it('should match everything', async () => {
    const res = await analyser({
      provider: new FakeProvider({
        paths: {
          '/': ['docker-compose.yml'],
        },
        files: {
          '/docker-compose.yml': dockerCompose.join(''),
        },
      }),
    });

    const merged = flatten(res, { merge: true });

    expect([...merged.techs].sort()).toMatchSnapshot();
    expect([...merged.dependencies].sort()).toMatchSnapshot();
  });

  it.each(['docker-compose.dev.yml', 'docker-compose-prod.yml', 'docker-compose.yaml'])(
    'should match: %s',
    async (filename) => {
      const res = await analyser({
        provider: new FakeProvider({
          paths: {
            '/': [filename],
          },
          files: {
            [`/${filename}`]: dockerCompose.join(''),
          },
        }),
      });

      expect([...flatten(res, { merge: true }).techs].length).toBeGreaterThan(0);
    }
  );

  it('should ignore file', async () => {
    const res = await analyser({
      provider: new FakeProvider({
        paths: {
          '/': ['docker-compose.yml.example'],
        },
        files: {
          '/docker-compose.yml.example': dockerCompose.join(''),
        },
      }),
    });

    expect([...flatten(res, { merge: true }).techs].sort()).toStrictEqual([]);
  });

  it('should not extract variables', async () => {
    const res = await analyser({
      provider: new FakeProvider({
        paths: {
          '/': ['docker-compose.yml'],
        },
        files: {
          '/docker-compose.yml': `version: '3'
services:
  boots:
    image: $BOOTS_IMAGE`,
        },
      }),
    });

    expect([...flatten(res, { merge: true }).dependencies].sort()).toStrictEqual([]);
  });

  it('should not match component without image', async () => {
    const res = await analyser({
      provider: new FakeProvider({
        paths: {
          '/': ['docker-compose.yml'],
        },
        files: {
          '/docker-compose.yml': `version: '3'
services:
  boots:
    build: .`,
        },
      }),
    });

    expect([...flatten(res, { merge: true }).dependencies].sort()).toStrictEqual([]);
  });

  it('should take no image that an override file takes away, and the ones it puts in place', async () => {
    const provider = new FakeProvider({
      paths: { '/': ['docker-compose.override.yml'] },
      files: {
        '/docker-compose.override.yml': `services:
  api:
    image: !reset null
    build: .
  web: !reset
    image: node:22
  jobs: !reset { image: 'golang:1.27' }
  db:
    image: !override postgres:18
    ports: !override
      - '5432:5432'
  cache: !override
    <<: !reset { image: 'mysql:8' }
    image: redis:7
`,
      },
    });
    const result = flatten(await analyser({ provider }), { merge: true }).toJson('', true);

    expect(
      result.declarations?.map((item) => [item.type, item.name, item.version]).sort()
    ).toStrictEqual([
      ['docker', 'postgres', '18'],
      ['docker', 'redis', '7'],
    ]);
  });

  it('should take no image, and no password, from a registry that has its user in front', async () => {
    const provider = new FakeProvider({
      paths: { '/': ['compose.yaml'] },
      files: {
        '/compose.yaml':
          'services:\n  cache:\n    image: redis:weak-word@registry.example.test/shop/cache:7\n  db:\n    image: postgres:18\n',
      },
    });
    const result = flatten(await analyser({ provider }), { merge: true }).toJson('', true);

    expect(result.declarations?.map((item) => [item.name, item.version])).toStrictEqual([
      ['postgres', '18'],
    ]);
    expect(result.techs).not.toContain('redis');
    expect(JSON.stringify(result)).not.toContain('weak-word');
  });
});
