import path from 'node:path';

import { Payload } from '../../../payload/index.js';
import { sourceText } from '../manifestTokens.js';

import type { ComponentMatcher } from '../../../types/rule.js';
import type { AllowedKeys } from '../../../types/techs.js';

/**
 * `.m` is Objective-C or MATLAB and `.h` is C or Objective-C: the extension cannot say which, the content can.
 * Each language is named by a construct only it has, at the start of a line.
 */
const objectiveC =
  /^[ \t]*(#import\b|@(?:interface|implementation|protocol|import|class|property|end)\b)/m;
const matlab = /^[ \t]*(function\b|classdef\b|%)/m;

export const sharedExtensions = ['.m', '.h'];

// Only headers need a sample. Each .m file contributes its own language count.
const MAX_HEADERS_PER_FOLDER = 20;

/** The first construct of `pattern` in `content` and the line it is on. */
function firstMarker(content: string, pattern: RegExp): { value: string; line: number } | null {
  const match = pattern.exec(content);
  if (!match) return null;
  return { value: match[1], line: content.slice(0, match.index).split('\n').length };
}

export const detectSharedExtensions: ComponentMatcher = async (files, provider) => {
  const found = new Map<AllowedKeys, { value: string; line: number; file: string }>();
  let headers = 0;
  for (const file of files) {
    const extension = path.extname(file.name);
    if (file.type !== 'file' || !sharedExtensions.includes(extension)) continue;
    if (extension === '.h' && (found.has('objectivec') || headers++ >= MAX_HEADERS_PER_FOLDER))
      continue;
    const content = await sourceText(provider, file.fp);
    if (!content) continue;
    const objc = firstMarker(content, objectiveC);
    if (objc) {
      if (extension === '.m') file.language = 'Objective-C';
      if (!found.has('objectivec')) found.set('objectivec', { ...objc, file: file.fp });
    } else if (extension === '.m') {
      const marker = firstMarker(content, matlab);
      if (marker) {
        file.language = 'MATLAB';
        if (!found.has('matlab')) found.set('matlab', { ...marker, file: file.fp });
      }
    }
  }
  if (found.size === 0) return false;

  const pl = new Payload({ name: null, folderPath: path.dirname(files[0].fp) });
  for (const [tech, { value, line, file }] of found) {
    pl.addTech(tech, {
      reason: [`${value} in ${path.basename(file)}`],
      evidence: [{ kind: 'source', value, path: file, line }],
    });
  }
  return pl;
};
