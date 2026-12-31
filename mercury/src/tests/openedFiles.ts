import { afterEach, expect, inject } from 'vitest';

import { FakeProvider } from '../provider/fake.js';

import type { ReaderInput } from '../readerInputs.js';

/** Whether `inputs` select the file at `target`, read as Daodan reads them (`daodan/formats/register.py`). */
export function selects(inputs: readonly ReaderInput[], target: string): boolean {
  const parts = target.split('/').filter(Boolean);
  const folder = `/${parts.slice(0, -1).join('/')}/`;
  const reads = inputs.flatMap((input) => input.reads);
  const entered = new Set(
    reads.flatMap((read) => (typeof read === 'string' ? read.split('/').slice(0, -1) : []))
  );
  if (parts.slice(0, -1).some((part) => part.startsWith('.') && !entered.has(part))) return false;

  return reads.some((read) => {
    if (typeof read !== 'string') {
      const expression = new RegExp(read.pattern, read.flags);
      return parts.some((_, at) => expression.test(parts.slice(at).join('/')));
    }
    if (read.endsWith('/')) return folder.endsWith(`/${read}`);
    const ending = read.startsWith('*') ? read.slice(1) : `/${read}`;
    return [target, target.toLowerCase()].some((name) => `/${name}`.endsWith(ending));
  });
}

const inputs = inject('readerInputs');
const undeclared: string[] = [];
FakeProvider.onOpen = (file) => {
  if (!selects(inputs, file)) undeclared.push(file);
};

// A reader that opens a file no rule lists would work here and find nothing in Daodan, which would not collect the file.
afterEach(() => {
  expect(undeclared.splice(0), 'opened, but in no `reads` of a rule').toStrictEqual([]);
});
