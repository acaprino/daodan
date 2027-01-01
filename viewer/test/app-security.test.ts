import { test } from 'node:test';
import assert from 'node:assert/strict';
import { neededFor, receipt, securityRows } from '../app/security.ts';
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

test('the inventory stays searchable without a catalog and preserves a distributor revision', () => {
  const report: SecurityReport = { run_id: 'a', state: 'unavailable', findings: [], unresolved: [], releases: [], tags: [],
    coverage: { total: 1, checked: 0, uncertain: 0, unsupported: 1, incomplete: 0, affected: 0, malware: 0 },
    components: [{ ecosystem: 'apt', name: 'ffmpeg', category: 'system', state: 'unsupported_ecosystem',
      version: '7:6.1.1-3ubuntu5', evidence: [{ kind: 'installed', root: 'server' }] }] };
  const [component] = securityRows(report);
  assert.equal(receipt(report).coverage?.unsupported, 1);
  assert.equal(component.group, 'Inventario · apt');
  assert.match(component.label, /ffmpeg.*7:6.1.1-3ubuntu5.*Ecosistema non coperto/);
  assert.match(component.lines.join(' '), /Pacchetto di sistema.*Installata.*server/);
});

test('a package of another source says where it comes from, once, in the inventory', () => {
  const component = { ecosystem: 'npm', name: 'codec', category: 'package', state: 'unsupported_source', version: '1.0.0', evidence: [] };
  const gap = { kind: 'unsupported_source', ecosystem: 'npm', name: 'codec', version: '1.0.0', origin: 'https://npm.example' };
  const report: SecurityReport = { run_id: 'a', state: 'partial', findings: [], unresolved: [], releases: [], tags: [],
    coverage_gaps: [gap, { ...gap, origin: 'file:' }],
    components: [{ ...component, origin: 'https://npm.example' }, { ...component, origin: 'file:' }] };
  const rows = securityRows(report);
  assert.deepEqual(rows.map(row => row.label), Array(2).fill('codec · 1.0.0 · Fonte non pubblica o non provata'));
  assert.match(rows[0].lines[0], /Da https:\/\/npm\.example/);
  assert.match(rows[1].lines[0], /Da una cartella locale/);
});

test('what needs a package stands beside its version and its advisories, and is said only as far as it is known', () => {
  assert.deepEqual([['runtime'], ['runtime', 'dev'], ['dev', 'unknown'], ['dev', 'optional'], ['build'], [], undefined].map(neededFor), [
    'Per la produzione', 'Per la produzione e lo sviluppo', 'Per lo sviluppo, forse anche per altro',
    'Per lo sviluppo e una parte opzionale', 'Per la compilazione', '', '']);
  const demo = { ecosystem: 'npm', name: 'demo', version: '1.0.0', scope: ['runtime', 'dev'], evidence: [{ kind: 'locked', path: 'yarn.lock' }] };
  const report: SecurityReport = { run_id: 'a', state: 'ready', unresolved: [], releases: [], tags: [],
    components: [{ ...demo, category: 'package', state: 'checked' }, { ...demo, name: 'other', scope: undefined, category: 'package', state: 'checked' }],
    findings: [{ ...demo, id: 'GHSA-a', malware: false, sources: {}, kev: {}, epss: {} }] };
  assert.deepEqual(securityRows(report).map(row => row.label), ['npm · demo@1.0.0 · GHSA-a · Per la produzione e lo sviluppo',
    'demo · 1.0.0 · Verificato · Per la produzione e lo sviluppo', 'other · 1.0.0 · Verificato']);
});

test('one workspace lock keeps each member searchable in the inventory', () => {
  const report: SecurityReport = { run_id: 'a', state: 'partial', findings: [], unresolved: [], releases: [], tags: [],
    components: [{ ecosystem: 'crates', name: 'codec', category: 'package', state: 'checked', version: '1.0.0',
      evidence: ['client', 'server'].map(name => ({ kind: 'resolved', path: 'Cargo.lock', declared_in: name + '/Cargo.toml' })) }] };
  const [component] = securityRows(report);
  assert.match(component.lines.join(' '), /Cargo.lock.*client\/Cargo.toml.*Cargo.lock.*server\/Cargo.toml/);
});
