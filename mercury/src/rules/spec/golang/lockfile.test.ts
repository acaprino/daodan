import { describe, expect, it } from 'vitest';

import { analyser } from '../../../analyser/index.js';
import { Inventory } from '../../../inventory.js';
import { rawList } from '../../../loader.js';
import { flatten } from '../../../payload/helpers.js';
import { FakeProvider } from '../../../provider/fake.js';
import '../../../autoload.js';

describe('golang (lockfile)', () => {
  it('should report an invalid manifest without leaking its contents or losing a sibling', async () => {
    const inventory = new Inventory();
    const result = await analyser({
      inventory,
      provider: new FakeProvider({
        paths: { '/': ['a/', 'b/'], '/a': ['go.mod'], '/b': ['go.mod'] },
        files: {
          '/a/go.mod':
            'module example.org/a\nrequire (\n private.invalid/secret v1.0.0 // indirect\n',
          '/b/go.mod':
            'module example.org/b\nrequire example.org/pkg v1.0.0 // indirect\nreplace example.org/unused => example.org/other v1.2.3\n',
        },
      }),
    });

    expect(inventory.readerGaps).toStrictEqual([
      { path: 'a/go.mod', reason: 'invalid-or-unsupported' },
    ]);
    expect(flatten(result, { merge: true }).toJson('/', true).declarations).toStrictEqual([
      expect.objectContaining({ name: 'example.org/pkg', path: 'b/go.mod', group: 'indirect' }),
    ]);
  });

  it('should match everything', async () => {
    const deps = [];
    for (const item of rawList) {
      if (item.type !== 'dependency' || item.ref.type !== 'golang') {
        continue;
      }

      const example = 'example' in item.ref ? item.ref.example : item.ref.name;
      // Go checks that the major version matches the module path suffix in this generated fixture.
      const major = /\/v([2-9]|[1-9]\d+)$/.exec(example)?.[1] ?? '1';
      deps.push(`	${example} v${major}.0.0`);
    }
    const lockfile: string[] = [
      `module github.com/specfy/specfy

go 1.19
require (
${deps.join('\n')}
)`,
    ];

    const res = await analyser({
      provider: new FakeProvider({
        paths: {
          '/': ['go.mod'],
        },
        files: {
          '/go.mod': lockfile.join(''),
        },
      }),
    });

    const merged = flatten(res, { merge: true });

    expect([...merged.techs].sort()).toMatchSnapshot();
    expect([...merged.dependencies].sort()).toMatchSnapshot();
  });
});
