import path from 'node:path';

import type { BaseProvider, ProviderFile } from './base.js';

function fixturePath(value: string): string {
  return value.replaceAll('\\', '/');
}

export class FakeProvider implements BaseProvider {
  /** Told each file a reader opens. The test setup checks that a rule lists it. */
  static onOpen?: (file: string) => void;
  basePath: string;
  readonly skipDirs?: readonly string[];
  private paths;
  private files;

  constructor(opts: {
    paths: Record<string, string[]>;
    files: Record<string, string>;
    skipDirs?: string[];
  }) {
    this.paths = Object.fromEntries(
      Object.entries(opts.paths).map(([key, value]) => [fixturePath(key), value])
    );
    this.files = Object.fromEntries(
      Object.entries(opts.files).map(([key, value]) => [fixturePath(key), value])
    );
    this.basePath = '/';
    this.skipDirs = opts.skipDirs && [...opts.skipDirs];
  }

  listDir(pathRelative: string): Promise<ProviderFile[]> {
    pathRelative = fixturePath(pathRelative);
    if (!(pathRelative in this.paths)) {
      return Promise.resolve([]);
    }

    const files = this.paths[pathRelative].sort();
    return Promise.resolve(
      files.map((file) => {
        const isDir = file.endsWith('/');
        return {
          name: isDir ? file.slice(0, Math.max(0, file.length - 1)) : file,
          type: isDir ? 'dir' : 'file',
          fp: path.posix.join(pathRelative, isDir ? file.slice(0, -1) : file),
        };
      })
    );
  }

  stat(pathRelative: string): Promise<{ size: number } | null> {
    return Promise.resolve(fixturePath(pathRelative) in this.files ? { size: 1000 } : null);
  }

  open(pathRelative: string, maxBytes = Infinity): Promise<null | string> {
    pathRelative = fixturePath(pathRelative);
    if (!(pathRelative in this.files)) {
      throw new Error(`not found "${pathRelative}"`);
    }

    FakeProvider.onOpen?.(pathRelative);
    const text = this.files[pathRelative];
    return Promise.resolve(text.length > maxBytes ? null : text);
  }
}
