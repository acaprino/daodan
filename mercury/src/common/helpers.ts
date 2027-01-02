import path from 'node:path';

/**
 * Adds a list as long as a file of the project makes it. About 120,000 items overflow the stack as the arguments of one
 * `push`, and the whole analysis ends there.
 */
export function append<T>(list: T[], items: Iterable<T>): void {
  for (const item of items) list.push(item);
}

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
