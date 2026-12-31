import path from 'node:path';

export function portablePath(value: string): string {
  return value.split(path.sep).join('/');
}

export function cleanPath(paths: string[], root: string): string[] {
  if (root === '') {
    return paths.map((value) => portablePath(value));
  }
  const base = portablePath(root).replace(/\/+$/, '');
  return paths.map((value) => {
    const normalized = portablePath(value);
    if (base === '') {
      return normalized.startsWith('/') ? normalized.slice(1) : normalized;
    }
    if (normalized === base) {
      return '';
    }
    return normalized.startsWith(`${base}/`) ? normalized.slice(base.length) : normalized;
  });
}
