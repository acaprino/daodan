import { test } from 'node:test';
import assert from 'node:assert/strict';
import { baseOptions, changeRow, changeShown } from '../app/changes.ts';
import type { Changes } from '../app/changes.ts';
import { problemGroups, problemsOf, problemSummary } from '../app/problems.ts';
import type { SecurityReport } from '../app/security.ts';

const advisory = (id: string, extra: object = {}) => ({ ecosystem: 'npm', name: 'zod', version: '1.0.0', id, malware: false,
  sources: { ghsa: { severity: 'MODERATE', fixed: ['1.0.1'], url: 'https://example.test/' + id } }, kev: {}, epss: {}, evidence: [{ kind: 'locked', path: 'package-lock.json' }], ...extra });
const report = (findings: unknown[]) => ({ run_id: 'r', state: 'ready', findings, unresolved: [], tags: [], releases: [] }) as unknown as SecurityReport;

test('the problems of the review and of the dependencies are one list, the worst first', () => {
  const problems = problemsOf({ gaps: [], findings: [{ severity: 'Low', title: 'b', file: 'a.ts', line: 4, request: 1 }, { severity: 'Critical', premise: 'a', request: 1 }] },
    report([advisory('A'), advisory('B', { sources: { ghsa: { severity: 'HIGH', fixed: ['1.0.2'], url: 'https://example.test/B' } } })]));
  assert.deepEqual(problems.map(item => [item.level, item.title, item.about]), [
    ['critical', 'a', 'File non indicato'], ['high', 'zod 1.0.0', 'npm · 2 avvisi'], ['low', 'b', 'a.ts:4']]);
  assert.equal(problems[1].texts.find(part => part.title === 'Rimedio')?.text, 'Versioni corrette: 1.0.1, 1.0.2');
  assert.equal(problemSummary(problems), '1 critico, 1 grave, 1 lieve');
  assert.deepEqual(problemGroups(problems).map(group => group.group), ['Critici', 'Gravi', 'Lievi']);
  assert.equal(new Set(problems.map(item => item.key)).size, 3);
});

test('a problem of a package says what needs it', () => {
  assert.deepEqual(problemsOf(null, report([advisory('A', { scope: ['dev'] })])).map(item => item.about), ['npm · 1 avviso · Per lo sviluppo']);
});

test('a malicious package is critical, and what a finding does not say is said to be missing', () => {
  assert.deepEqual(problemsOf(null, report([advisory('M', { malware: true, sources: {} })])).map(item => [item.level, item.title]), [['critical', 'zod 1.0.0: pacchetto malevolo']]);
  const [bare] = problemsOf({ gaps: [], findings: [{ severity: 'constructor', line: -1, request: 2 }] }, null);
  assert.deepEqual([bare.level, bare.title, bare.line, bare.texts], ['unknown', 'Problema senza titolo', 0, []]);
  assert.deepEqual(problemsOf(null, null), []);
});

test('a changed file is named with its folder and what happened to it, and the first is in view until one is chosen', () => {
  const files: Changes['files'] = [{ path: 'src/a.ts', patch: '' }, { path: 'b.ts', old_path: 'c.ts', status: 'renamed', patch: '' }];
  const changes: Changes = { commit: 'c', base: 'p', bases: [], files, total: 2, cause: null };
  assert.deepEqual(files.map(changeRow), [{ name: 'a.ts', about: 'modificato · src' }, { name: 'b.ts', about: 'rinominato · era c.ts' }]);
  assert.deepEqual([changeShown(changes, '')?.path, changeShown(changes, 'b.ts')?.path, changeShown(changes, 'none')?.path, changeShown(null, 'b.ts')], ['src/a.ts', 'b.ts', 'src/a.ts', null]);
  assert.deepEqual(baseOptions([{ commit: 'a'.repeat(40), kind: 'parent', committed_at: null }]).map(item => item.label), ['Commit precedente · aaaaaaaaaaaa']);
});
