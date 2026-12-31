import { describe, expect, it } from 'vitest';

import { matchAllFiles, matchAllFilesWithEvidence } from './matchAllFiles.js';
import { registeredRules } from './register.js';
import './autoload.js';

import type { ProviderFile } from './index.js';

const entry = (value: string): ProviderFile => {
  const name = value.replace('/', '');

  return { fp: '/app/' + name, name, type: value.endsWith('/') ? 'dir' : 'file' };
};

describe('matchAllFiles', () => {
  it('should find nothing', () => {
    const res = matchAllFiles([], '/');

    expect(res).toStrictEqual(new Map());
  });

  it('should find extension based matching: typescript', () => {
    const res = matchAllFiles([{ fp: '/index.tsx', name: 'index.tsx', type: 'file' }], '/');

    const exp = new Map();
    exp.set('typescript', ['matched extension: .tsx']);
    exp.set('jsx', ['matched extension: .tsx']);

    expect(res).toStrictEqual(exp);
  });

  it('should find file based matching: nodejs', () => {
    const res = matchAllFiles([{ fp: '/package.json', name: 'package.json', type: 'file' }], '/');

    const exp = new Map();
    exp.set('nodejs', ['matched file: package.json']);

    expect(res).toStrictEqual(exp);
  });

  it('should find file based matching: reflex', () => {
    const res = matchAllFiles([{ fp: '/rxconfig.py', name: 'rxconfig.py', type: 'file' }], '/');

    const exp = new Map();
    exp.set('python', ['matched extension: .py']);
    exp.set('reflex', ['matched file: rxconfig.py']);

    expect(res).toStrictEqual(exp);
  });

  it('should keep the reasons of matchAllFiles when it adds the evidence', () => {
    const files = [
      { fp: '/app/package.json', name: 'package.json', type: 'file' as const },
      { fp: '/app/index.tsx', name: 'index.tsx', type: 'file' as const },
    ];
    const withEvidence = matchAllFilesWithEvidence(files, { basePath: '/', folder: '/app' });

    expect([...withEvidence].map(([tech, match]) => [tech, match.reason])).toStrictEqual([
      ...matchAllFiles(files, '/'),
    ]);
  });

  it('should give the file found as evidence of a file rule', () => {
    const res = matchAllFilesWithEvidence(
      [{ fp: '/app/package.json', name: 'package.json', type: 'file' }],
      { basePath: '/', folder: '/app' }
    );

    expect(res.get('nodejs')).toStrictEqual({
      reason: ['matched file: package.json'],
      evidence: [{ kind: 'file', value: 'package.json', path: '/app/package.json' }],
    });
  });

  it('should give the analysed folder as evidence of an extension rule', () => {
    const res = matchAllFilesWithEvidence(
      [{ fp: '/app/index.tsx', name: 'index.tsx', type: 'file' }],
      { basePath: '/', folder: '/app' }
    );

    expect(res.get('typescript')).toStrictEqual({
      reason: ['matched extension: .tsx'],
      evidence: [{ kind: 'extension', value: '.tsx', path: '/app' }],
    });
  });

  describe('a folder beside a file of the same rule', () => {
    const rules = registeredRules.flatMap((rule) => {
      const names = Array.isArray(rule.files) ? rule.files : [];
      const folder = names.find((name) => name.endsWith('/'));
      const file = names.find((name) => !name.endsWith('/') && name + '/' !== folder);

      return folder ? [{ tech: rule.tech, folder, file }] : [];
    });
    const at = { basePath: '/app', folder: '/app' };

    it('should give the file as evidence, in any order of the listing', () => {
      const both = rules.filter(({ file }) => file !== undefined);

      expect(both.map(({ tech }) => tech)).toContain('terraform');

      for (const { tech, folder, file } of both) {
        const listing = [entry(folder), entry(file!)];
        for (const files of [listing, [...listing].reverse()]) {
          const found = matchAllFilesWithEvidence(files, at).get(tech);

          expect(found?.evidence, tech).toMatchObject([{ kind: 'file', path: '/app/' + file }]);
        }
      }
    });

    it('should give the extension as evidence when the rule names no file beside it', () => {
      const res = matchAllFilesWithEvidence([entry('.terraform/'), entry('network.tf')], at);

      expect(res.get('terraform')).toStrictEqual({
        reason: ['matched extension: .tf'],
        evidence: [{ kind: 'extension', value: '.tf', path: '/app' }],
      });
    });

    it('should still give a folder that is alone', () => {
      for (const { tech, folder } of rules) {
        const found = matchAllFilesWithEvidence([entry('notes'), entry(folder)], at).get(tech);

        expect(found?.evidence, tech).toMatchObject([{ kind: 'file', path: entry(folder).fp }]);
      }
    });
  });
});
