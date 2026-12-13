import { test } from 'node:test';
import assert from 'node:assert/strict';
import { receipt, securityRows } from '../app/security.ts';
import type { SecurityReport } from '../app/security.ts';

test('tag targets, declarations and end of support are separate from selected package warnings', () => {
  const alert = { id: 'MAL-test', name: 'lib-ciao', ecosystem: 'npm', version: '20.1.7', malware: true,
    evidence: [{ kind: 'registry' }], sources: { 'MAL-test': { url: 'https://osv.dev/vulnerability/MAL-test', fixed: ['20.1.8'] } },
    kev: {}, epss: {} };
  const report: SecurityReport = { run_id: 'a', state: 'partial', checked: 1, findings: [],
    unresolved: [{ name: 'lib-ciao', ecosystem: 'npm', requirement: '^20', reason: 'possible_match', candidates: [alert],
      evidence: { kind: 'declared', path: 'b/package.json', line: 8 } }],
    tags: [{ name: 'lib-ciao', tag: 'latest', version: '20.1.7', installed_version: '20.1.6', root: 'a', findings: [alert] }],
    releases: [{ purl: 'pkg:generic/node', version: '18.0.0', eol: true, url: 'https://endoflife.date/nodejs', evidence: [] }],
    feeds: { npm: { state: 'ready', checked: 14 }, pypi: { state: 'stale', checked: 10 } } };
  const { findings, registry, possible, releases, oldest_check } = receipt(report);
  assert.deepEqual([findings, registry, possible, releases, oldest_check], [0, 1, 1, 1, 10]);
  const [tag, candidate, release] = securityRows(report);
  assert.match(tag.lines.join(' '), /Installata · 20.1.6.*MAL-test.*20.1.8/);
  assert.match(candidate.lines.join(' '), /b\/package.json · riga 8.*MAL-test/);
  assert.match(release.label, /Supporto terminato/);
});
