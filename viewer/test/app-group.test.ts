import { test } from 'node:test';
import assert from 'node:assert/strict';
import { passiveAlert, passiveSummary } from '../src/words.ts';

test('passive coverage is independent of the number of alerts', () => {
  const empty = { coverage: 'complete', counts: {}, alert_without_entry: 0 };
  assert.equal(passiveSummary(empty), 'Analisi passiva completa · nessun avviso');
  assert.equal(passiveSummary({ ...empty, coverage: 'passive_scan_not_finished' }), 'Analisi passiva incompleta');
  assert.equal(passiveSummary({ ...empty, counts: { Low: 2, High: 1 }, alert_without_entry: 1 }),
    'Analisi passiva completa · alto 1 · basso 2 · 1 senza ingresso univoco');
  assert.equal(passiveAlert({ rule: '10020', name: 'Test', risk: 'Medium', method: 'GET', url: '/' }),
    'ZAP 10020 · Test · rischio medio · GET /');
});
import type { Graph, GraphEdge, GraphNode, OpenGroup } from '../app/graph.ts';
import {
  callRows, isProven, perimeter, proofRow, recordedIn, relationRow, relationsOf, screenFlowRows, shortPath, siteOf, stateOf, symbolRows, whatIs,
} from '../app/group.ts';

const node = (id: string, more: Partial<GraphNode> = {}): GraphNode => ({ id, name: id, kind: 'directory', files: [`${id}/a.ts`], location: 'internal', status: 'confirmed', group: null, ...more });
const edge = (source: string, target: string, more: Partial<GraphEdge> = {}): GraphEdge => ({ source, target, counts: { calls: 1 }, status: 'confirmed', evidence: [], ...more });
const web: OpenGroup = { id: 'web', name: 'web', kind: 'directory', parent: null };
// web, open, holds ui, open, and main.ts; api calls web, and main.ts calls db.
const graph: Graph = {
  grouping: 'directories', files: 3, unassigned: { count: 0 }, open: [web, { id: 'ui', name: 'ui', parent: 'web' }],
  nodes: [node('api'), node('main.ts', { kind: 'file', group: 'web' }), node('db', { location: 'external', node_type: 'database', files: [] })],
  edges: [
    edge('api', 'web', { counts: { calls: 2, imports: 1 } }),
    edge('main.ts', 'db', { status: 'observed', evidence: [{ path: 'web/main.ts', line: 3, target: 'store.ts', kind: 'calls', key: 'save' }] }),
    edge('main.ts', 'db', { status: 'uncertain', evidence: [{ path: 'web/main.ts' }, { path: 'web/other.ts' }] }),
    edge('api', 'db', { conflict: true }),
  ],
};

test('a thing says what it is and how it is', () => {
  const [api, main, db] = graph.nodes, symbol = node('s', { kind: 'symbol', status: 'inferred' });
  assert.deepEqual([api, main, db, symbol, node('m', { kind: 'component' }), web].map(whatIs),
    ['Cartella selezionata', 'File selezionato', 'Nodo esterno selezionato', 'Simbolo selezionato', 'Modulo selezionato', 'Cartella selezionata']);
  assert.deepEqual([api, db, symbol, node('x', { location: 'external' }), web].map(stateOf),
    ['confermato', 'Dipendenza esterna · database', 'inferito', 'Dipendenza esterna', 'aperto sul posto']);
});

test('its perimeter is its files, or its lines, or what it holds open', () => {
  const values = (thing: GraphNode | OpenGroup) => perimeter(graph, thing).map(fact => [fact.name, fact.value].join(': '));
  assert.deepEqual(values(graph.nodes[0]), ['File assegnati: 1', 'Relazioni nel grafo: 2', 'Provenienza: Cartella del checkout']);
  assert.deepEqual(values(node('s', { kind: 'symbol', lines: [1, 5], members: ['t'] })),
    ['Righe: 1–5', 'Simboli dentro: 1', 'Relazioni nel grafo: 0', 'Provenienza: Outline del file']);
  assert.deepEqual(values(node('s', { kind: 'symbol', files: [], provenance: 'scip' })), ['Righe: —', 'Relazioni nel grafo: 0', 'Provenienza: scip']);
  assert.equal(values(node('m', { kind: 'build', provenance: 'build' })).at(-1), 'Provenienza: strumento di build');
  assert.deepEqual(values(node('m', { kind: 'component' })).at(-1), 'Provenienza: Non registrata');
  assert.deepEqual(values(web), ['Elementi dentro: 2', 'Relazioni nel grafo: 1']);
  assert.equal(perimeter(graph, node('api', { name: 'Pagamenti', analysis_name: 'MotoreOrdini' }))[0].value, 'MotoreOrdini');
  assert.equal(perimeter(graph, node('api', { name: 'Pagamenti' }), 'MotoreOrdini')[0].name, 'Nome dell’analisi');
  assert.equal(perimeter(graph, { ...web, name: 'Interfaccia', analysis_name: 'web' })[0].value, 'web');
  assert.equal(perimeter(graph, node('api', { name: 'api', analysis_name: 'api' })).some(f => f.name === 'Nome dell’analisi'), false);
});

test('the node, its edited name and the model classification have distinct sources even while open', () => {
  const model = { origin: 'model', producer: 'runnable' };
  const item = node('lib', { kind: 'component', provenance: 'declared', module_kind: 'library', surfaces: [], runnable: false,
    field_provenance: { name: { origin: 'manual', author: 'Ada', confirmed_by: 'Bea' }, module_kind: model, surfaces: model, runnable: model } });
  for (const shown of [item, { ...item, parent: null }]) {
    assert.deepEqual(perimeter(graph, shown).slice(-6), [
      { name: 'Provenienza', value: 'dichiarato dal progetto' },
      { name: 'Nome scelto da', value: 'Ada' },
      { name: 'Nome confermato da', value: 'Bea' },  // beside who wrote it, never in their place
      { name: 'Tipo di modulo', value: 'libreria · proposta dell’IA' },
      { name: 'Superfici', value: 'nessuna · proposta dell’IA' },
      { name: 'Avviabile', value: 'no · proposta dell’IA' },
    ]);
  }
  assert.equal(perimeter(graph, node('old', { runnable: false })).some(row => row.value.includes('IA')), false);
});

test('its relations are read from where it is, and those proven at run time are apart', () => {
  assert.deepEqual(relationsOf(graph, 'web').map(item => relationRow(graph, 'web', item)), [{ name: '← api', about: '2 chiamate, 1 import' }]);
  assert.deepEqual(relationsOf(graph, 'api').map(item => relationRow(graph, 'api', item)),
    [{ name: '→ web', about: '2 chiamate, 1 import' }, { name: '→ db', about: '1 chiamata · destinazioni in conflitto' }]);
  assert.deepEqual(graph.edges.map(isProven), [false, true, false, true]);
  assert.deepEqual(graph.edges.filter(isProven).map(item => proofRow(graph, item).name),
    ['main.ts → db · osservata in esecuzione', 'api → db · destinazioni in conflitto']);
});

test('a file says the relations recorded in it, or that name it', () => {
  assert.deepEqual(recordedIn(graph, 'web/main.ts'), [
    { name: 'main.ts → db', about: 'chiama · save · osservata in esecuzione · riga 3 · store.ts' },
    { name: 'main.ts → db', about: 'incerta' },
  ]);
  assert.deepEqual(recordedIn(graph, 'store.ts'), [{ name: 'main.ts → db', about: 'chiama · save · osservata in esecuzione · riga 3' }]);
  assert.deepEqual(recordedIn(graph, 'README.md'), []);
  assert.deepEqual([siteOf({ path: 'a.ts', line: 4 }), siteOf({ path: 'a.ts' }), shortPath('src/lib/util.ts'), shortPath('a.ts')], ['a.ts:4', 'a.ts', 'lib/util.ts', 'a.ts']);
});

test('the symbols of a file and the calls among them are said with their lines', () => {
  const symbols = { file: 'file:a.ts', symbols: [{ id: 'a.ts::save', name: 'save', lines: [1, 5], freshness: 'fresh' }, { id: 'a.ts::x', name: 'x' }],
    calls: [{ source: 'a.ts::save', target: 'file:src/b.ts', status: 'observed', evidence: [{ path: 'src/a.ts', line: 2 }, { path: 'src/a.ts', line: 4 }] }] };
  assert.deepEqual(symbolRows(symbols), [{ name: 'save', about: 'righe 1–5 · scheda aggiornata' }, { name: 'x', about: '' }]);
  assert.deepEqual(callRows(symbols), [{ name: 'save → src/b.ts', about: 'a.ts:2, a.ts:4 · osservata in esecuzione' }]);
  assert.deepEqual([symbolRows({ file: 'f', loading: true }), callRows({ file: 'f', error: 'x' })], [[], []]);
});

test('persone UI nodes (applicazione, schermata, dispositivo) report their kind, perimeter, and screen flows', () => {
  const appNode = node('applicazione:shop-web', {
    name: 'Shop Web', kind: 'applicazione', species: 'applicazione', files: [], status: 'inferred',
    provenance: 'ui', surface: 'web', ui_kind: 'app', technology: 'react', root: 'web',
    members: ['schermata:shop-web/checkout'],
  });
  const screenNode = node('schermata:shop-web/checkout', {
    name: 'checkout', kind: 'schermata', species: 'schermata', files: [], status: 'confirmed',
    provenance: 'ui', root: 'web', group: 'applicazione:shop-web',
    flows: [
      { ref: 'flow:submit', name: 'Conferma ordine', entry_kind: 'azione', complete: true, steps: 2, event: 'click', site: 'web/checkout.tsx:1' },
      { ref: 'flow:cancel', name: 'Annulla', entry_kind: 'azione', complete: false, steps: 1 },
    ],
  });
  const deviceNode = node('dispositivo:browser', {
    name: 'Browser', kind: 'dispositivo', species: 'dispositivo', files: [], location: 'external',
    status: 'inferred', provenance: 'ui',
  });
  const openApp: OpenGroup = {
    id: 'applicazione:shop-web', name: 'Shop Web', kind: 'applicazione', species: 'applicazione',
    parent: null, surface: 'web', ui_kind: 'app', technology: 'react', root: 'web',
  };
  const uiGraph: Graph = {
    ...graph,
    open: [openApp],
    nodes: [screenNode, deviceNode],
    edges: [edge('applicazione:shop-web', 'dispositivo:browser', { counts: { on: 1 } })],
  };

  assert.deepEqual([appNode, screenNode, deviceNode, openApp].map(whatIs), [
    'Applicazione selezionata', 'Schermata selezionata', 'Dispositivo selezionato', 'Applicazione selezionata',
  ]);
  assert.deepEqual([appNode, screenNode, deviceNode, openApp].map(stateOf), [
    'inferito', 'confermato', 'Dispositivo utente', 'aperto sul posto',
  ]);

  const values = (thing: GraphNode | OpenGroup) => perimeter(uiGraph, thing).map(fact => `${fact.name}: ${fact.value}`);
  assert.deepEqual(values(appNode), [
    'Schermate: 1', 'Superficie: Web', 'Ruolo UI: applicazione', 'Tecnologia UI: react', 'Cartella: web',
    'Relazioni nel grafo: 1', 'Provenienza: rilevazione UI',
  ]);
  assert.deepEqual(values(screenNode), [
    'Flussi: 2', 'Cartella: web', 'Relazioni nel grafo: 0', 'Provenienza: rilevazione UI',
  ]);
  assert.deepEqual(values(deviceNode), ['Relazioni nel grafo: 1', 'Provenienza: rilevazione UI']);
  assert.deepEqual(values(openApp), [
    'Elementi dentro: 1', 'Superficie: Web', 'Ruolo UI: applicazione', 'Tecnologia UI: react', 'Cartella: web',
    'Relazioni nel grafo: 1',
  ]);

  assert.deepEqual(screenFlowRows(screenNode.flows), [
    { name: 'Conferma ordine', about: 'click · web/checkout.tsx:1 · 2 passi' },
    { name: 'Annulla', about: '1 passo · incompleto' },
  ]);
  assert.deepEqual(screenFlowRows([]), []);
});
