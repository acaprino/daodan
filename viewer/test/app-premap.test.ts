import { test } from 'node:test';
import assert from 'node:assert/strict';
import { counted, has } from '../app/facet.ts';
import {
  categoryFacet, dependenciesIn, dependencyFacts, dependencyRows, fileMapFiles, fileRows, filesIn, filesVerdict, keptBranches, languageFacet, moduleFacet, moduleOf,
  modulesVerdict, nameOf, openBranches, provenanceFacts, readFacet, readIn, readOrder, readRows, readVerdict, scopeFacet, stateFacet, stateName, technologiesIn,
  technologiesVerdict, technologyModules, technologyRows, technologyTreemap, unitFacts, unitOf, unitTree, usedIn,
} from '../app/premap.ts';

const context = { repository: { owner: 'demo', name: 'shop' }, branch: 'main', commit: 'a'.repeat(40), run_id: 'r1' };
const unit = (id: string, more = {}): any => ({ id, name: id, kind: 'npm', root: id, status: 'confirmed', dependencies: [], ...more });
const premap = (more = {}): any => ({ files: [], excluded: [], languages: [], technologies: [], units: [], dependencies: [], ...more });
// The tree as it is read: the name of each row, and of what it holds.
const names = (nodes: readonly any[]): unknown[] => nodes.map(node => (node.children ? [node.name, ...names(node.children)] : node.name));
const shown = (rows: readonly any[]) => rows.map(row => [row.label, row.count]);

test('a filter counts its values, the most first; a search takes no account of case and of the spaces at its ends', () => {
  assert.deepEqual(counted(['b', 'a', 'b', 'à'], value => ({ value, label: value.toUpperCase() })),
    [{ value: 'b', label: 'B', count: 2 }, { value: 'a', label: 'A', count: 1 }, { value: 'à', label: 'À', count: 1 }]);
  assert.deepEqual([has('src/Main.ts', ' main '), has('src', 'x'), has('src', '  ')], [true, false, true]);
});

test('a file is of the module whose folder is the nearest above it, and of none outside them all', () => {
  const of = moduleOf([unit('api', { root: 'server' }), unit('db', { root: 'server/db' })]);
  assert.deepEqual(['server/a.ts', 'server/db/x.sql', 'servers/a.ts', 'README.md'].map(path => of(path).name), ['api', 'db', 'Fuori dai moduli', 'Fuori dai moduli']);
  assert.equal(moduleOf([unit('web', { root: '.' }), unit('api', { root: 'server' })])('README.md').name, 'web');
});

const file = (path: string, more = {}) => ({ path, language: '', lines: 1, status: 'file-level', symbols: 0, imports: 0, ...more });
const code = (path: string, language: string, symbols: number, status = 'parsed', more = {}) => file(path, { language, symbols, status, lines: 9, ...more });

test('the files say how each stands, and are filtered by that, by language and by their whole path', () => {
  const found = premap({ files: [file('README.md'), code('web/a.ts', 'TypeScript', 2, 'parsed', { mark: 'typescript' }), code('api/a.py', 'Python', 0, 'parsed', { mark: 'python' })], units: [unit('web'), unit('api')],
    excluded: [{ path: 'dist/', why: 'vendored' }, { path: '.env', why: 'forbidden' }, { path: 'x', why: 'nuovo', mark: 'docker' }] });
  const rows = fileRows(found);
  assert.deepEqual(rows.map(row => [row.path, row.module, stateName(row), row.mark]), [['README.md', 'Fuori dai moduli', 'Non letto', undefined], ['web/a.ts', 'web', 'Codice', 'typescript'],
    ['api/a.py', 'api', 'Codice', 'python'], ['dist/', 'Fuori dai moduli', 'Copie di librerie', undefined], ['.env', 'Fuori dai moduli', 'Contengono segreti', undefined], ['x', 'Fuori dai moduli', 'nuovo', 'docker']]);
  assert.deepEqual(['web/a.ts', 'dist/', 'vendor/dist/'].map(nameOf), ['a.ts', 'dist', 'dist']);
  assert.deepEqual(stateFacet(rows).map(row => [row.label, row.count, row.inner ?? false]), [['Tutti', 6, false], ['Codice', 2, false], ['Elencati, non letti', 1, false],
    ['Esclusi', 3, false], ['Contengono segreti', 1, true], ['Copie di librerie', 1, true], ['nuovo', 1, true]]);
  assert.deepEqual(shown(languageFacet(rows)), [['Tutti', 6], ['Python', 1], ['TypeScript', 1]]);
  const paths = (part: object) => filesIn(rows, { query: '', state: 'all', language: 'all', ...part }).map(row => row.path);
  assert.deepEqual([paths({ query: ' WEB/a ' }), paths({ state: 'out' }), paths({ state: 'why:forbidden' }), paths({ state: 'listed' }), paths({ language: 'in:Python' }), paths({ query: 'niente' })],
    [['web/a.ts'], ['dist/', '.env', 'x'], ['.env'], ['README.md'], ['api/a.py'], []]);
  assert.deepEqual(filesVerdict(rows), { title: 'Daodan vede 3 file; 3 restano fuori.', out: 3,
    text: '1 contiene segreti e non viene mai aperto. Controlla che fra gli esclusi non ci sia codice tuo.' });
  assert.deepEqual(filesVerdict(rows.slice(0, 1)), { title: 'Daodan vede 1 file.', out: 0, text: '' });
  assert.deepEqual(fileMapFiles(rows), [
    { path: 'README.md', size: 1 },
    { path: 'web/a.ts', size: 9, kind: 'TypeScript' },
    { path: 'api/a.py', size: 9, kind: 'Python' },
  ]);
});

test('the reading says the files it could not read and those it found nothing in, the blind spots first', () => {
  const rows = readRows(premap({ files: [file('README.md'), code('web/a.ts', 'TypeScript', 2, 'parsed', { mark: 'typescript' }), code('web/b.css', 'CSS', 0), code('web/c.css', 'CSS', 0), code('x.py', 'Python', 0, 'parse-skipped')],
    units: [unit('web')] }));
  assert.deepEqual(rows.map(row => [row.path, row.state, row.mark]), [['web/a.ts', 'read', 'typescript'], ['web/b.css', 'blind', undefined], ['web/c.css', 'blind', undefined], ['x.py', 'unread', undefined]]);
  assert.deepEqual(shown(readFacet(rows)), [['Tutti', 4], ['Non letto', 1], ['Nulla trovato', 2], ['Letto', 1]]);
  assert.deepEqual(shown(moduleFacet(rows)), [['Tutti', 4], ['web', 3], ['Fuori dai moduli', 1]]);
  assert.deepEqual(readIn(rows, { query: 'web', state: 'blind', module: 'unit:web' }).map(row => row.path), ['web/b.css', 'web/c.css']);
  assert.deepEqual(readVerdict(rows), { tone: 'warning', look: 'unread', title: '3 file di codice letti, 1 non letto.',
    text: 'In 2 non c’era nulla da ricavare (2 CSS). Se contengono codice che conta, il grafo non lo mostra.' });
  assert.deepEqual([readVerdict(rows.slice(0, 3)).tone, readVerdict(rows.slice(0, 1))], ['info', { tone: 'success', look: null, title: '1 file di codice letto.', text: '' }]);
  assert.ok(readOrder('unread') < readOrder('blind') && readOrder('blind') < readOrder('read'));
});

test('a module is in the one that holds it, with how many dependencies it declares', () => {
  const nodes = unitTree([unit('web', { root: '.', dependencies: [{}, {}] }), unit('api', { parent: 'web' }), unit('lost', { parent: 'gone' })]);
  assert.deepEqual(names(nodes), [['web', 'api'], 'lost']);
  assert.deepEqual([nodes[0].id, nodes[0].meta, nodes[1].meta], ['unit:web', '2', undefined]);
});

test('the first level is open, and what the person opens and closes is kept', () => {
  const nodes = unitTree([unit('a'), unit('b', { parent: 'a' }), unit('c', { parent: 'b' }), unit('d'), unit('e', { parent: 'd' })]);
  assert.deepEqual(openBranches(nodes, {}), ['unit:a', 'unit:d']);
  const kept = keptBranches(nodes, { 'unit:z': false }, ['unit:a', 'unit:b']);
  assert.deepEqual(kept, { 'unit:z': false, 'unit:b': true, 'unit:d': false });
  assert.deepEqual(openBranches(nodes, kept), ['unit:a', 'unit:b']);
});

test('what is kept as chosen is a module of this pre-map, and its details say its boundary', () => {
  const web = unit('web', { root: '', status: 'incomplete', manifest: 'package.json', dependencies: [{}, {}] });
  assert.deepEqual([unitOf(premap({ units: [web] }), 'unit:web'), unitOf(premap({ units: [web] }), 'unit:gone'), unitOf(null, 'unit:web')], [web, null, null]);
  assert.deepEqual(unitFacts(web).map(fact => fact.value), ['npm', 'Incompleto', '.', 'package.json', '2']);
  assert.deepEqual(unitFacts(unit('x', { kind: null, status: null, manifest: null })).map(fact => fact.value), ['Dichiarato', 'x', '0']);
});

const declared = { name: 'Alfa', scope: 'npm', state: 'declared', source: 'package.json:3', version: '^1' };
const both = { ...declared, name: 'beta', state: 'declared_resolved', resolved_version: '1.2', resolution_source: 'package-lock.json', direct: true };
const resolved = { name: 'gamma', scope: 'pypi', state: 'resolved', source: 'uv.lock', resolved_version: '2.0', direct: false };

test('the dependencies are those of every module, filtered by the module, the manager and the name', () => {
  const web = unit('web', { dependencies: [declared, both] }), api = unit('api', { dependencies: [resolved] }), rows = dependencyRows([web, api]);
  assert.deepEqual(rows.map(row => [row.id, row.module]), [['web/0', 'web'], ['web/1', 'web'], ['api/0', 'api']]);
  assert.deepEqual(shown(scopeFacet(rows)), [['Tutte', 3], ['npm', 2], ['pypi', 1]]);
  const found = (query: string, scope: string, of: any) => dependenciesIn(rows, { query, scope }, of).map(row => row.dependency.name);
  assert.deepEqual([found('', 'all', null), found(' ALFA', 'all', null), found('', 'pypi', null), found('', 'all', web), found('', 'pypi', web)],
    [['Alfa', 'beta', 'gamma'], ['Alfa'], ['gamma'], ['Alfa', 'beta'], []]);
});

test('a dependency says the version wanted, the one installed and the relation, each with where it is read', () => {
  const said = (dependency: any) => dependencyFacts({ id: 'x', unitId: 'web', module: 'web', dependency }).map(fact => fact.value);
  assert.deepEqual(said(declared), ['web', 'npm', '^1', 'package.json:3', 'Non nota']);
  assert.deepEqual(said({ ...declared, version: undefined }), ['web', 'npm', 'Non indicata', 'package.json:3', 'Non nota']);
  assert.deepEqual(said(both), ['web', 'npm', '^1', 'package.json:3', '1.2', 'package-lock.json', 'Non nota', 'Diretta']);
  assert.deepEqual(said(resolved), ['web', 'pypi', '—', '2.0', 'uv.lock', 'Non nota', 'Transitiva']);
  assert.deepEqual(said({ ...declared, version: 'latest', installed_version: '20.1.7', installation_source: 'node_modules/Alfa',
    tag: 'latest', available_version: '20.1.8' }), ['web', 'npm', 'latest', 'package.json:3', '20.1.7', 'node_modules/Alfa', '20.1.8']);
});

test('the modules count missing versions across both sources', () => {
  const of = (...list: any[]) => { const rows = dependencyRows([unit('web', { dependencies: list })]); return modulesVerdict(rows, 1); };
  assert.deepEqual([of(both).tone, of(both).title], ['success', '1 modulo e 1 dipendenza.']);
  assert.deepEqual([of(declared).tone, of(declared).title], ['warning', '1 modulo e 1 dipendenza. Manca una versione precisa.']);
  assert.equal(of(declared, both, both).title, '1 modulo e 3 dipendenze. Manca una versione precisa.');
  assert.equal(of({ ...declared, installed_version: '1.2.3' }).tone, 'success');
  assert.deepEqual([of().tone, of().text], ['success', '']);
});

test('a technology is there once, with the modules and the files it was found in', () => {
  const units = [unit('web', { root: '.' }), unit('api', { root: 'server' })];
  const technologies = [
    { name: 'maven', category: 'toolchain', version: '3.9', source: 'pom.xml', unit: '.' },
    { name: 'Maven', category: 'tool', source: 'server/pom.xml', unit: 'server', mark: 'maven' },
    { name: 'React', category: 'framework', source: 'package.json:3', unit: '.', mark: 'react' },
    { name: 'postgres', category: 'servizio configurato', source: 'compose.yml', unit: '' },
    { name: 'Boh', category: 'tecnologia', source: '', unit: 'gone' },
  ];
  const rows = technologyRows(premap({ technologies, units }));
  assert.deepEqual(rows.map(row => [row.name, row.category, row.version, row.modules, row.mark]), [
    ['Maven', 'tool', '3.9', ['web', 'api'], 'maven'], ['Boh', 'tecnologia', '', ['gone'], undefined], ['React', 'framework', '', ['web'], 'react'],
    ['postgres', 'service', '', [], undefined]]);
  assert.deepEqual(rows[0].places, [{ source: 'pom.xml', module: 'web' }, { source: 'server/pom.xml', module: 'api' }]);
  assert.deepEqual(shown(categoryFacet(rows)), [['Tutte', 4], ['Framework', 1], ['Servizi', 1], ['Strumenti', 1], ['tecnologia', 1]]);
  assert.deepEqual(shown(technologyModules(rows)), [['Tutti', 4], ['web', 2], ['api', 1], ['gone', 1]]);
  const found = (part: object) => technologiesIn(rows, { query: '', category: 'all', module: 'all', ...part }).map(row => row.name);
  assert.deepEqual([found({ category: 'service' }), found({ module: 'in:api' }), found({ query: ' rea' })], [['postgres'], ['Maven'], ['React']]);
  assert.deepEqual([usedIn(rows[0]), usedIn(rows[3])], ['In 2 moduli', 'Nel progetto']);
  assert.equal(technologiesVerdict(rows).title, '4 tecnologie riconosciute; solo 1 con la versione.');
  assert.equal(technologiesVerdict(rows.slice(0, 1)).title, '1 tecnologia riconosciuta.');
  assert.equal(technologiesVerdict(rows.slice(1)).title, '3 tecnologie riconosciute; nessuna con la versione.');
  const map = technologyTreemap(rows);
  assert.deepEqual(map.unit, ['modulo', 'moduli']);
  assert.deepEqual(map.items, [
    { id: 'maven', label: 'Maven', value: 2, kind: 'strumento' },
    { id: 'boh', label: 'Boh', value: 1, kind: 'tecnologia' },
    { id: 'react', label: 'React', value: 1, kind: 'framework' },
    { id: 'postgres', label: 'postgres', value: 1, kind: 'servizio' },
  ]);
  assert.deepEqual(technologyTreemap(rows.slice(3)).unit, ['file', 'file']);
});

test('where the modules come from', () => {
  const found = premap({ files: ['a', 'b'], units: [unit('web')], dependencies: [{}, {}, {}] });
  assert.deepEqual(provenanceFacts(context, found).map(fact => fact.value), ['demo/shop', 'main', 'a'.repeat(12), 'r1', '2', '1', '3']);
  assert.deepEqual(provenanceFacts(context, null).map(fact => fact.value).slice(4), ['—', '—', '—']);
});
