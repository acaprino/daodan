import { describe, expect, it } from 'vitest';

import { analyser } from '../analyser/index.js';
import { rawList } from '../loader.js';
import { FakeProvider } from '../provider/fake.js';
import { listIndexed } from '../register.js';

import type { AllowedKeys } from '../index.js';
import '../autoload.js';

const workflow = 'on: push\njobs:\n  build:\n    runs-on: ubuntu-latest\n    steps: []\n';

describe('ci', () => {
  it('should match everything', async () => {
    const paths: string[] = [];
    for (const item of rawList) {
      if (item.type !== 'file' || listIndexed[item.ref.tech].type !== 'ci' || !item.ref.files) {
        continue;
      }

      paths.push('example' in item.ref ? item.ref.example : item.ref.files[0]);
    }
    // The Actions services are read from the workflow itself: they register no file example.
    const workflows = ['.forgejo', '.gitea', '.github'].map((dir) => `${dir}/workflows/ci.yml`);
    paths.push(...workflows);

    const res = await analyser({
      provider: new FakeProvider({
        paths: {
          '/': paths,
        },
        files: Object.fromEntries(workflows.map((path) => ['/' + path, workflow])), // we open these
      }),
    });

    expect(res.toJson('').techs).toMatchSnapshot();
  });

  it('should enforce that we match .github', async () => {
    const res = await analyser({
      provider: new FakeProvider({
        paths: {
          '/': ['.github/'],
          '/.github': ['workflows/'],
          '/.github/workflows': ['main.yml'],
        },
        files: {
          '/.github/workflows/main.yml': workflow,
        },
      }),
    });
    const match: AllowedKeys[] = ['github', 'github.actions'];

    expect(res.toJson('').techs).toStrictEqual(match);
  });
});
