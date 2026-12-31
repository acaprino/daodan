import { patternOf } from './catalogue.js';
import { lockfiles } from './lockfiles.js';
import { managerInputs } from './managerFiles.js';
import { envTemplate } from './rules/spec/dotenv/index.js';
import { grammars } from './rules/spec/hosts/source.js';
import { pageFile } from './rules/spec/html/index.js';

import type { CataloguePattern } from './catalogue.js';
import type { FileSelector, Rule } from './types/rule.js';

export interface ReaderInput {
  /** The rule whose reader opens these files. Absent for a reader that serves every rule. */
  tech?: string;
  reads: (CataloguePattern | string)[];
}

/** The readers no single rule owns: environment templates, pages, lockfiles, and the configuration and source with their hosts. */
const shared: FileSelector[] = [
  ...managerInputs,
  envTemplate,
  pageFile,
  '.buildkite/',
  '*.json',
  '*.yaml',
  '*.yml',
  ...[...grammars.keys()].map((extension) => `*.${extension}`),
  ...lockfiles,
];

/** The dot folders in a rule's example. Its expression alone does not say which ones have to be entered. */
function dotFolders(rule: Rule): string[] {
  if (!('example' in rule)) return [];
  const folders = rule.example.split('/').slice(0, -1);
  return folders.filter((name) => name.startsWith('.')).map((name) => `${name}/`);
}

/** What the readers open, by rule. Only a reader can tell whether the contents identify a technology. */
export function readerInputs(rules: readonly Rule[]): ReaderInput[] {
  const written = (selectors: readonly FileSelector[]): ReaderInput['reads'] =>
    selectors.map((selector) => (typeof selector === 'string' ? selector : patternOf(selector)));
  const owned = rules
    .map((rule) => ({
      tech: rule.tech,
      reads: written([...(rule.reads ?? []), ...dotFolders(rule)]),
    }))
    .filter(({ reads }) => reads.length > 0)
    .sort((a, b) => (a.tech < b.tech ? -1 : 1));
  return [...owned, { reads: written(shared) }];
}
