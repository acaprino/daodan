import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';

import { expect, test, vi } from 'vitest';

import { FSProvider } from './fs.js';
import { analyser } from '../analyser/index.js';
import { cleanPath } from '../common/helpers.js';
import { writeAtomically } from '../common/write.js';
import { flatten } from '../payload/helpers.js';
import '../autoload.js';

test('keeps filesystem reads inside the selected root and respects ignored relative paths', async () => {
  const temp = await fs.mkdtemp(path.join(os.tmpdir(), 'specfy-provider-'));
  try {
    const project = path.join(temp, 'app');
    const sibling = path.join(temp, 'app-old');
    await fs.mkdir(project);
    await fs.mkdir(sibling);
    await fs.mkdir(path.join(project, 'generated'));
    await fs.writeFile(path.join(sibling, 'sample.json'), '{}');
    await fs.writeFile(path.join(project, 'visible.json'), '{}');
    await fs.writeFile(path.join(project, 'generated/data.json'), '{}');
    const provider = new FSProvider({ path: project, ignorePaths: ['generated'] });

    expect(await provider.open(path.join(project, 'visible.json'))).toBe('{}');

    const listed = await provider.listDir(project);

    expect(listed.map((file) => file.name)).toStrictEqual(['visible.json']);
    expect(await provider.open(path.join(sibling, 'sample.json'))).toBeNull();
    expect(await provider.open(path.join(project, 'generated/data.json'))).toBeNull();
    expect(await provider.stat(path.join(sibling, 'sample.json'))).toBeNull();

    const realpath = fs.realpath.bind(fs);
    const link = path.join(project, 'alias.json');
    const file = path.join(sibling, 'sample.json');
    try {
      await fs.symlink(file, link, 'file');
    } catch (err) {
      if ((err as NodeJS.ErrnoException).code !== 'EPERM') throw err;
      // Hosts without symlink privileges can still exercise the same realpath decision.
      vi.spyOn(fs, 'realpath').mockImplementation((target) =>
        target === link ? Promise.resolve(file) : realpath(target)
      );
    }

    expect(await provider.open(link)).toBeNull();
    expect(await provider.stat(link)).toBeNull();
    expect(
      await new FSProvider({ path: project, maxFileBytes: 1 }).open(
        path.join(project, 'visible.json')
      )
    ).toBeNull();
    expect(
      await new FSProvider({ path: project, maxFileBytes: 2 }).open(
        path.join(project, 'visible.json')
      )
    ).toBe('{}');
  } finally {
    vi.restoreAllMocks();
    await fs.rm(temp, { recursive: true, force: true });
  }
});

test.each(['generated', '/generated', './generated', 'generated/', '/generated/'])(
  'ignores a folder written as %s',
  async (rule) => {
    const temp = await fs.mkdtemp(path.join(os.tmpdir(), 'specfy-provider-'));
    try {
      await fs.mkdir(path.join(temp, 'generated'));
      await fs.mkdir(path.join(temp, 'generated-docs'));
      await fs.writeFile(path.join(temp, 'generated/data.json'), '{}');
      const provider = new FSProvider({ path: temp, ignorePaths: [rule] });

      // Only that folder: a folder whose name merely starts the same way is still read.
      const listed = await provider.listDir(temp);

      expect(listed.map((file) => file.name)).toStrictEqual(['generated-docs']);
      expect(await provider.open(path.join(temp, 'generated/data.json'))).toBeNull();
    } finally {
      await fs.rm(temp, { recursive: true, force: true });
    }
  }
);

test('reads a perimeter of five thousand paths', async () => {
  const temp = await fs.mkdtemp(path.join(os.tmpdir(), 'specfy-provider-'));
  try {
    // 20 packages of 10 files each, 200 files in all.
    for (let pkg = 0; pkg < 20; pkg++) {
      await fs.mkdir(path.join(temp, `pkg-${pkg}`, 'src'), { recursive: true });
      for (let file = 0; file < 10; file++)
        await fs.writeFile(path.join(temp, `pkg-${pkg}`, 'src', `file-${file}.json`), '{}');
    }
    // Five thousand paths, the five of the first packages among them. Written in the ways the caller may write one.
    const ignorePaths = [
      ...Array.from({ length: 4995 }, (_, i) => `generated/area-${i}/code`),
      'pkg-0/src',
      '/pkg-1/src',
      './pkg-2/src',
      'pkg-3/src/',
      'pkg-4',
    ];

    expect(ignorePaths).toHaveLength(5000);

    const provider = new FSProvider({ path: temp, ignorePaths });

    const found: string[] = [];
    const started = performance.now();
    const walk = async (directory: string): Promise<void> => {
      for (const entry of await provider.listDir(directory)) {
        if (entry.type === 'dir') await walk(entry.fp);
        else if ((await provider.open(entry.fp)) === '{}')
          found.push(path.relative(temp, entry.fp));
      }
    };
    await walk(temp);
    const elapsed = performance.now() - started;

    // The five ignored packages are not read, the other fifteen are, whole.
    expect(found).toHaveLength(150);
    expect(found.some((file) => /^pkg-[0-4][\\/]/.test(file))).toBe(false);
    expect(found).toContain(path.join('pkg-5', 'src', 'file-0.json'));
    // The bound is far above what a lookup in a set takes: it only has to tell a lookup that grows with the list from one that does not.
    expect(elapsed).toBeLessThan(2000);
  } finally {
    await fs.rm(temp, { recursive: true, force: true });
  }
}, 60_000);

test('applies a regular expression beside string paths, whatever its flags', async () => {
  const temp = await fs.mkdtemp(path.join(os.tmpdir(), 'specfy-provider-'));
  try {
    for (const folder of ['docs', 'generated', 'generated-docs', 'src']) {
      await fs.mkdir(path.join(temp, folder));
      await fs.writeFile(path.join(temp, folder, 'data.json'), '{}');
    }
    // The `g` flag keeps `lastIndex` between tests, which the provider has to reset for every path.
    const provider = new FSProvider({
      path: temp,
      ignorePaths: ['docs', /^generated/g, /^src\/other$/],
    });

    const listed = await provider.listDir(temp);

    expect(listed.map((file) => file.name)).toStrictEqual(['src']);
    expect(await provider.open(path.join(temp, 'generated-docs', 'data.json'))).toBeNull();
    expect(await provider.open(path.join(temp, 'generated', 'data.json'))).toBeNull();
    expect(await provider.open(path.join(temp, 'src', 'data.json'))).toBe('{}');
  } finally {
    await fs.rm(temp, { recursive: true, force: true });
  }
});

test('lets the caller replace the list of skipped folders, and keeps the default list without it', async () => {
  const temp = await fs.mkdtemp(path.join(os.tmpdir(), 'specfy-provider-'));
  try {
    await fs.mkdir(path.join(temp, 'tests'));
    await fs.writeFile(
      path.join(temp, 'tests/package.json'),
      JSON.stringify({ name: 't', dependencies: { vitest: '1' } })
    );
    const found = async (skipDirs?: string[]): Promise<boolean> => {
      const result = await analyser({ provider: new FSProvider({ path: temp, skipDirs }) });
      return flatten(result, { merge: true }).techs.has('vitest');
    };

    expect(new FSProvider({ path: temp }).skipDirs).toBeUndefined();
    expect(new FSProvider({ path: temp, skipDirs: [] }).skipDirs).toStrictEqual([]);
    expect(await found()).toBe(false);
    expect(await found([])).toBe(true);
    expect(await found(['tests'])).toBe(false);

    // `ignorePaths` still applies to a folder that `skipDirs` lets through.
    const ignored = new FSProvider({ path: temp, skipDirs: [], ignorePaths: ['tests'] });

    expect(
      flatten(await analyser({ provider: ignored }), { merge: true }).techs.has('vitest')
    ).toBe(false);
  } finally {
    await fs.rm(temp, { recursive: true, force: true });
  }
});

test('never lists a symbolic link, to a file, to a folder or back to its own parent', async () => {
  const temp = await fs.mkdtemp(path.join(os.tmpdir(), 'stack-analyser-links-'));
  try {
    const root = path.join(temp, 'root');
    await fs.mkdir(path.join(root, 'a'), { recursive: true });
    await fs.mkdir(path.join(temp, 'sibling'));
    await fs.writeFile(path.join(root, 'visible.json'), '{}');
    try {
      await fs.symlink(path.join(root, 'visible.json'), path.join(root, 'alias.json'), 'file');
      await fs.symlink(path.join(temp, 'sibling'), path.join(root, 'out'), 'junction');
      await fs.symlink(root, path.join(root, 'a', 'loop'), 'junction');
    } catch (err) {
      // A host without the privilege to make links cannot show the case.
      if ((err as NodeJS.ErrnoException).code === 'EPERM') return;
      throw err;
    }
    const provider = new FSProvider({ path: root });
    const top = await provider.listDir(root);
    const inner = await provider.listDir(path.join(root, 'a'));

    expect(top.map((file) => file.name).sort()).toStrictEqual(['a', 'visible.json']);
    expect(inner).toStrictEqual([]);
  } finally {
    await fs.rm(temp, { recursive: true, force: true });
  }
});

test('a provider retries a missing root and excludes secondary reads inside skipped folders', async () => {
  const temp = await fs.mkdtemp(path.join(os.tmpdir(), 'specfy-provider-'));
  try {
    const root = path.join(temp, 'project');
    const dir = path.join(root, 'a', 'generated');
    const data = path.join(dir, 'data.json');
    const provider = new FSProvider({ path: root, skipDirs: ['generated'] });

    expect(await provider.open(data)).toBeNull();

    const visible = path.join(root, 'file.json');

    expect(await provider.open(visible)).toBeNull();

    await fs.mkdir(dir, { recursive: true });
    await fs.writeFile(visible, '{}');
    await fs.writeFile(data, '{}');

    expect(await provider.open(visible)).toBe('{}');
    expect(await provider.listDir(dir)).toStrictEqual([]);
    expect(await provider.open(data)).toBeNull();
    expect(await provider.stat(data)).toBeNull();
    expect(await new FSProvider({ path: root, skipDirs: [] }).open(data)).toBe('{}');
  } finally {
    await fs.rm(temp, { recursive: true, force: true });
  }
});

test('normalizes redundant separators in ignorePaths and keeps cleanPath on segment boundaries', async () => {
  expect(cleanPath(['/app-2/a.ts', '/app/a.ts', '/app'], '/app/')).toStrictEqual([
    '/app-2/a.ts',
    '/a.ts',
    '',
  ]);
  expect(cleanPath(['/index.html', '/'], '/')).toStrictEqual(['index.html', '']);

  const temp = await fs.mkdtemp(path.join(os.tmpdir(), 'specfy-provider-'));
  try {
    await fs.mkdir(path.join(temp, 'a', 'generated'), { recursive: true });
    await fs.writeFile(path.join(temp, 'a', 'generated', 'data.json'), '{}');
    await fs.writeFile(path.join(temp, 'a', 'keep.json'), '{}');

    for (const rule of ['a//generated', 'a/./generated', String.raw`a\generated`]) {
      const provider = new FSProvider({ path: temp, skipDirs: [], ignorePaths: [rule] });

      expect(await provider.open(path.join(temp, 'a', 'generated', 'data.json'))).toBeNull();
      expect(await provider.open(path.join(temp, 'a', 'keep.json'))).toBe('{}');
    }

    const rootIgnored = new FSProvider({ path: temp, skipDirs: [], ignorePaths: ['.'] });

    expect(await rootIgnored.listDir(temp)).toStrictEqual([]);
  } finally {
    await fs.rm(temp, { recursive: true, force: true });
  }
});

test.skipIf(process.platform === 'win32')(
  'replaces a symlink pointing to a device instead of writing through it',
  async () => {
    const temp = await fs.mkdtemp(path.join(os.tmpdir(), 'specfy-write-'));
    try {
      const out = path.join(temp, 'out.json');
      await fs.symlink('/dev/null', out);
      await writeAtomically(out, '{"ok":true}');
      const stat = await fs.lstat(out);

      expect(stat.isSymbolicLink()).toBe(false);
      expect(stat.isFile()).toBe(true);
      expect(await fs.readFile(out, 'utf8')).toBe('{"ok":true}');
    } finally {
      await fs.rm(temp, { recursive: true, force: true });
    }
  }
);
