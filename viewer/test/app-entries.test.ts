import { test } from 'node:test';
import assert from 'node:assert/strict';
import { entriesIn, entriesVerdict, entryModules, entryRows, whatFacet } from '../app/entries.ts';

const unit = (id: string): any => ({ id, name: id, kind: 'npm', root: id, status: 'confirmed', dependencies: [] });
const units = [unit('api'), unit('web'), unit('db'), unit('jobs'), unit('lib')];
const entries = [
  { kind: 'rotta', name: '/pay', method: 'POST', site: 'api/pay.py:53', handler: 'pay' }, { kind: 'rotta', name: '/ok', method: 'GET', site: 'api/ok.py:3', handler: 'ok' },
  { kind: 'comando', name: 'build', method: '', site: 'Makefile', handler: '' }, { kind: '', name: 'x', method: '', site: 'web/x.ts:1', handler: '' },
];

test('an entry is of the module that holds its file, and is filtered by what it is, by module and by its words', () => {
  const rows = entryRows(entries, units);
  assert.deepEqual(rows.map(row => [row.what, row.module]), [['POST', 'api'], ['GET', 'api'], ['comando', 'Fuori dai moduli'], ['altro', 'web']]);
  assert.deepEqual(whatFacet(rows).map(row => [row.label, row.count]), [['Tutti', 4], ['altro', 1], ['comando', 1], ['GET', 1], ['POST', 1]]);
  assert.deepEqual(entryModules(rows).map(row => [row.label, row.count]), [['Tutti', 4], ['api', 2], ['Fuori dai moduli', 1], ['web', 1]]);
  const found = (part: object) => entriesIn(rows, { query: '', what: 'all', module: 'all', ...part }).map(row => row.name);
  assert.deepEqual([found({ what: 'is:GET' }), found({ module: 'unit:api' }), found({ query: ' PAY' }), found({ query: 'web' })], [['/ok'], ['/pay', '/ok'], ['/pay'], ['x']]);
});

test('the modules with no entry are named: those the analysis does not see look the same', () => {
  assert.deepEqual(entriesVerdict(entryRows(entries, units), units), { title: '4 punti di ingresso in 2 moduli.',
    text: 'Nessuno in db, jobs, lib: se dovrebbero averne, l’analisi non li vede.' });
  assert.deepEqual(entriesVerdict([], units), { title: 'Nessun punto di ingresso trovato.', text: 'Nessuno in api, web, db e altri 2: se dovrebbero averne, l’analisi non li vede.' });
  assert.equal(entriesVerdict(entryRows(entries, units.slice(0, 2)), units.slice(0, 2)).text, 'Premi una riga per vedere quale funzione risponde.');
});
