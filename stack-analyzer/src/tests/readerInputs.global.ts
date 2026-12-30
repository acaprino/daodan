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

/** Load the rules once for the whole run. `openedFiles.ts` compares what each test opens with their `reads`. */
export default function setup(project: TestProject): void {
  project.provide('readerInputs', readerInputs(registeredRules));
}
