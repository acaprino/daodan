import '../autoload.js';
import { readerInputs } from '../readerInputs.js';
import { registeredRules } from '../register.js';

import type { ReaderInput } from '../readerInputs.js';
import type { TestProject } from 'vitest/node';

declare module 'vitest' {
  export interface ProvidedContext {
    readerInputs: ReaderInput[];
  }
}

/**
 * Load the rules once for the whole run. `openedFiles.ts` compares what each test opens with their `reads`. A folder a
 * rule matches by its name is collected as well, with the files in it.
 */
export default function setup(project: TestProject): void {
  const files = registeredRules.flatMap(({ files: given }) => (Array.isArray(given) ? given : []));
  const folders = files.filter((name) => name.endsWith('/'));
  project.provide('readerInputs', [...readerInputs(registeredRules), { reads: folders }]);
}
