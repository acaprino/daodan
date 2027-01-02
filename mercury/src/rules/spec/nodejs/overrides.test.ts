import { expect, test } from 'vitest';

import { Inventory } from '../../../inventory.js';
import { FakeProvider } from '../../../provider/fake.js';

async function read(files: Record<string, unknown>): Promise<Inventory> {
  const provider = new FakeProvider({
    paths: { '/': Object.keys(files) },
    files: Object.fromEntries(
      Object.entries(files).map(([path, doc]) => [`/${path}`, JSON.stringify(doc)])
    ),
  });
  const inventory = new Inventory();
  for (const file of await provider.listDir('/')) await inventory.read(file, provider);
  inventory.finish();
  return inventory;
}

test('an npm lock holds the range of every request that npm does not compare as it is written', async () => {
  const inventory = await read({
    'package-lock.json': {
      lockfileVersion: 3,
      packages: {
        '': {
          dependencies: { plain: '^1', long: '1.0.0 || '.repeat(40) + '2', any: '' },
          devDependencies: { paint: 'npm:@shop/paint@^1' },
        },
        web: { dependencies: { tools: 'file:../tools', late: 'latest' } },
        'node_modules/web': { resolved: 'web', link: true },
        'node_modules/kit': {
          version: '1.0.0',
          dependencies: {
            gum: 'git+https://user:token@example.org/gum.git#semver:^2',
            leaf: 'github:shop/leaf',
            // npm reads this one as a repository, and as a folder when the name is not in front of it.
            oil: 'git@example.org:shop/oil.git#semver:^3',
          },
          peerDependencies: { ink: 'https://user:token@example.org/ink.tgz' },
          optionalDependencies: { clay: 'workspace:*', odd: 'npm:wax@npm:token@1' },
        },
        '../outside': { dependencies: { late: 'latest' } },
      },
    },
  });

  expect(inventory.npmLocks).toHaveLength(1);
  expect(inventory.npmLocks[0].requests).toStrictEqual([
    { location: '', group: 'dependencies', name: 'any', range: '*' },
    { location: '', group: 'devDependencies', name: 'paint', range: '^1' },
    { location: 'web', group: 'dependencies', name: 'tools', range: '*' },
    { location: 'web', group: 'dependencies', name: 'late', range: '*' },
    { location: 'node_modules/kit', group: 'dependencies', name: 'gum', range: '^2' },
    { location: 'node_modules/kit', group: 'dependencies', name: 'leaf' },
    { location: 'node_modules/kit', group: 'dependencies', name: 'oil', range: '^3' },
    { location: 'node_modules/kit', group: 'peerDependencies', name: 'ink', range: '*' },
    { location: 'node_modules/kit', group: 'optionalDependencies', name: 'clay' },
    { location: 'node_modules/kit', group: 'optionalDependencies', name: 'odd' },
  ]);
  expect(JSON.stringify(inventory)).not.toMatch(/token|example\.org/);
});
