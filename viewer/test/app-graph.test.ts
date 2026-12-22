import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  buildCounts, endName, filtersOn, aroundOf, graphKey, graphQuery, graphVerdict, isOpenGroup, isUncertain, proofName, levelsName, nodeById, nodeFacts, nodeName, opens, openWithout, relationWords, rootOf,
  shownNatures, shownOpen, thingById, toggledGroup, visibleGraph,
} from '../app/graph.ts';
import type { Graph, GraphNode } from '../app/graph.ts';
import type { Project } from '../app/project.ts';
import { DEFAULTS, readKept, STORAGE } from '../app/storage.ts';
import { proofLabel } from '../src/words.ts';

const node = (id: string, more: Partial<GraphNode> = {}): GraphNode => ({ id, name: id, kind: 'directory', files: [`${id}/a.ts`], location: 'internal', status: 'confirmed', group: null, ...more });
const edge = (source: string, target: string, counts: Record<string, number> = { calls: 1 }) => ({ source, target, counts, evidence: [] });
// a → b → c, and d alone; b also imports d.
const graph: Graph = {
  grouping: 'directories', nodes: [node('a'), node('b'), node('c'), node('d', { location: 'external', files: [] })], open: [],
  edges: [edge('a', 'b'), edge('b', 'c'), edge('b', 'd', { imports: 2 })], files: 1234, levels: ['codice', 'fisico'], unassigned: { count: 0 },
};
const seen = (filters: object) => { const g = visibleGraph(graph, { ...DEFAULTS, ...filters }); return [g.nodes.map(n => n.id).join(''), g.edges.length]; };

test('the graph in view follows the direction, the depth, the kind and the search', () => {
  assert.deepEqual(seen({}), ['abcd', 3]);
  assert.deepEqual(seen({ graphRoot: 'a', graphDepth: '1' }), ['ab', 1]);
  assert.deepEqual(seen({ graphRoot: 'a', graphDepth: '2' }), ['abcd', 3]);
  assert.deepEqual(seen({ graphRoot: 'b', graphDepth: '1', graphDirection: 'out' }), ['bcd', 2]);
  assert.deepEqual(seen({ graphRoot: 'b', graphDepth: '1', graphDirection: 'in' }), ['ab', 1]);
  assert.deepEqual(seen({ graphRoot: 'gone', graphDepth: '1' }), ['ab', 1]);  // the first node, when the one kept is gone
  assert.deepEqual(seen({ graphKind: 'imports' }), ['abcd', 1]);
  assert.deepEqual(seen({ graphKind: 'uses', graphRoot: 'a', graphDepth: '2' }), ['a', 0]);
  assert.deepEqual(seen({ graphSearch: ' B/A ' }), ['b', 0]);
});

test('a part of a graph too large to lay out is what is nearest to the group chosen, among what the filters leave', () => {
  const many = Array.from({ length: 400 }, (_, n) => `g${n}`);
  const large: Graph = { ...graph, nodes: many.map(id => node(id)), open: [{ id: 'closed', name: 'closed', parent: null }],
    edges: many.slice(1).map((id, n) => edge(many[n], id, n % 2 ? { calls: 1 } : { imports: 1 })) };
  const near = visibleGraph(large, { ...DEFAULTS, graphDepth: 'near', graphAround: ['g200'] });
  assert.deepEqual([near.nodes.length, near.edges.length, near.open, near.around], [150, 149, [], 'g200']);
  assert.ok(near.edges.every(line => large.edges.includes(line)));
  const following = visibleGraph(large, { ...DEFAULTS, graphDepth: 'near', graphAround: ['g200'] }, null, ['g399']);
  assert.ok(following.nodes.some(n => n.id === 'g399'));
  const found = visibleGraph(large, { ...DEFAULTS, graphDepth: 'near', graphAround: ['g200'], graphSearch: 'g39' });
  assert.deepEqual([found.nodes.length, found.around], [11, undefined]);  // the search leaves a graph that can be laid out
  const onward = visibleGraph(large, { ...DEFAULTS, graphDepth: 'near', graphAround: ['g200'], graphDirection: 'out' });
  assert.deepEqual([onward.nodes[0].id, onward.nodes.length], ['g200', 150]);
  assert.deepEqual([filtersOn({ ...DEFAULTS, graphDepth: 'near' }), visibleGraph(graph, { ...DEFAULTS, graphDepth: 'near' }).nodes.length], [true, 4]);
});

test('a part drawn around a group just opened holds what is in it, more than what uses its busiest file', () => {
  const files = Array.from({ length: 40 }, (_, n) => `g/f${n}`), others = Array.from({ length: 160 }, (_, n) => `o${n}`);
  const opened: Graph = { ...graph, open: [{ id: 'g', name: 'g', parent: null }], nodes: [...others.map(id => node(id)), ...files.map(id => node(id, { group: 'g' }))],
    edges: [...others.map(id => edge(id, 'g/f0')), ...files.slice(1).map(id => edge(id, 'o0'))] };
  const held = (graphAround: string[]) => visibleGraph(opened, { ...DEFAULTS, graphDepth: 'near', graphAround }).nodes.filter(n => n.group === 'g').length;
  assert.deepEqual([held(['g']), held(['g', 'more:g#1'])], [40, 40]);  // the block just opened is gone
  assert.deepEqual([aroundOf('g'), aroundOf('more:g#1')], [['g'], ['g', 'more:g#1']]);
});

test('a line that ends on an open group is in view with it', () => {
  const opened: Graph = { ...graph, nodes: [node('b/x', { group: 'b' }), node('a')], open: [{ id: 'b', name: 'b', parent: null }], edges: [edge('a', 'b'), edge('a', 'b/x')] };
  assert.equal(visibleGraph(opened, DEFAULTS).edges.length, 2);
  assert.deepEqual([endName(opened, 'b'), endName(opened, 'b/x'), endName(opened, 'altro')], ['b', 'b/x', 'altro']);
});

test('a group that closes closes what is open inside it and its more: blocks, and the groups are asked on the graph screen alone', () => {
  const opened: Graph = { ...graph, open: [{ id: 'a', name: 'a', parent: null }, { id: 'a/x', name: 'x', parent: 'a' }, { id: 'a/x/y', name: 'y', parent: 'a/x' }, { id: 'b', name: 'b', parent: null }] };
  assert.deepEqual(openWithout(['a', 'more:a#1', 'more:a#2', 'a/x', 'more:a/x#1', 'a/x/y', 'b', 'more:b#1'], opened, 'a'), ['b', 'more:b#1']);
  assert.deepEqual(openWithout(['a', 'more:a#1', 'b'], null, 'a'), ['b']);
  const kept = { ...DEFAULTS, graphOpen: ['b', 'a'] };
  assert.deepEqual([shownOpen(kept), shownOpen({ ...kept, screen: 'graph' })], [[], ['a', 'b']]);
  assert.notEqual(graphKey('r1', kept), graphKey('r1', { ...kept, screen: 'graph' }));
  assert.notEqual(graphKey('r1', kept), graphKey('r2', kept));
});

test('a filter is on when it is not the one the graph opens with', () => {
  assert.equal(filtersOn(DEFAULTS), false);
  for (const patch of [{ graphSearch: ' ' }, { graphDirection: 'in' }, { graphDepth: '1' }, { graphKind: 'calls' }] as const) assert.equal(filtersOn({ ...DEFAULTS, ...patch }), true);
  const elsewhere = { ...DEFAULTS, graphRoot: 'a', graphOpen: ['a'] };
  assert.equal(filtersOn(elsewhere), false);
});

test('what the graph shows is a node or an open group, and the group opened or closed is told from one reading to the next', () => {
  const holding = (...ids: [string, string | null][]): Graph => ({ ...graph, open: ids.map(([id, parent]) => ({ id, name: id, parent })) });
  const web = holding(['web', null]), both = holding(['web', null], ['ui', 'web']);
  assert.deepEqual([thingById(web, 'a')!.name, isOpenGroup(thingById(web, 'a')!), isOpenGroup(thingById(web, 'web')!), thingById(web, 'altro'), thingById(null, 'a')],
    ['a', false, true, undefined, undefined]);
  assert.deepEqual([toggledGroup(graph, web), toggledGroup(web, both), toggledGroup(both, web), toggledGroup(web, graph)], ['web', 'ui', 'ui', 'web']);
  assert.equal(toggledGroup(both, graph), 'web');  // with what is open inside it
  assert.deepEqual([toggledGroup(web, { ...web }), toggledGroup(null, web), toggledGroup(web, null)], [null, null, null]);
});

test('the node the graph is read from is the one kept, else the one with most relations of the project', () => {
  assert.equal(rootOf(graph, 'c'), 'c');
  assert.equal(rootOf(graph, 'gone'), 'b');
  assert.equal(rootOf({ ...graph, nodes: [node('b/x', { group: 'b' }), node('a')] }, 'b'), 'b/x');
  assert.equal(rootOf({ ...graph, nodes: [node('b/x', { group: 'b' }), node('a')] }, 'more:b#1'), 'b/x');  // the block opened in it
  assert.equal(rootOf({ ...graph, nodes: [] }, 'b'), '');
  assert.equal(nodeById(graph, 'gone')!.id, 'a');
});

test('nodes, lines and the whole graph are said in words', () => {
  assert.equal(nodeName({ kind: 'directory', name: '.' }), 'radice del repository');
  assert.deepEqual([nodeFacts(node('a')), nodeFacts(node('r', { location: 'external', node_type: 'database' })), nodeFacts(node('s', { kind: 'symbol', lines: [1, 5], members: ['x', 'y'] })), nodeFacts(node('more:t#1', { name: 'altri 4', kind: 'more', files: [], members: ['m1', 'm2', 'm3', 'm4'] }))],
    ['1 file · confermato', 'database · esterno', 'righe 1–5 · 2 simboli', '4 elementi · confermato']);
  assert.deepEqual([proofLabel('observed'), proofLabel('observed', true), proofLabel('confirmed')], ['osservata in esecuzione', 'osservata in esecuzione · destinazioni in conflitto', '']);
  assert.deepEqual([relationWords({ counts: { calls: 2, imports: 1 }, status: 'observed' }), relationWords({ counts: { uses: 1 } })],
    ['2 chiamate, 1 import · osservata in esecuzione', '1 utilizzo']);
  assert.deepEqual([{ status: 'observed' }, { status: 'confirmed' }, { status: 'uncertain' }, { status: 'observed', conflict: true }].map(isUncertain), [false, false, true, true]);
  assert.deepEqual([{ status: 'confirmed' }, { status: 'observed' }, { status: 'uncertain' }].map(proofName), ['dal codice', 'osservata in esecuzione', 'incerta']);
  assert.deepEqual(graphVerdict(graph, 0), { sure: true, title: 'Il grafo ha 4 nodi e 3 relazioni.' });
  assert.deepEqual(graphVerdict({ ...graph, grouping: 'modules', edges: [{ ...graph.edges[0], status: 'uncertain' }] }, 2),
    { sure: false, title: 'Il grafo ha 4 nodi e 1 relazione: 1 incerta, 2 informazioni mancanti.' });
  assert.deepEqual([buildCounts(null), levelsName(graph)], ['—', 'Codice · Fisico']);
  assert.match(buildCounts(graph), /^4 nodi · 3 relazioni · 1\.?234 file$/);
});

test('nature filter shapes query params, cache key, filter state, via words and storage persistence', () => {
  const onGraph = { ...DEFAULTS, screen: 'graph' as const, natures: ['fisico', 'dati'] as const, natureMode: 'hide' as const };
  const kept = { ...onGraph, natures: [...onGraph.natures] };
  assert.deepEqual(shownNatures(kept), ['dati', 'fisico']);
  assert.deepEqual(shownNatures({ ...kept, screen: 'analysis' }), []);
  assert.equal(graphQuery(kept).get('natures'), '["dati","fisico"]');
  assert.equal(graphQuery(kept).get('mode'), 'hide');
  assert.equal(graphQuery(DEFAULTS).toString(), '');
  assert.notEqual(graphKey('r1', kept), graphKey('r1', { ...kept, natureMode: 'highlight' }));
  assert.equal(filtersOn({ ...DEFAULTS, natures: ['dati'] }), true);
  assert.equal(relationWords({ counts: { calls: 1 }, through: ['component:web', 'component:server'] }), 'attraverso 2 · 1 chiamata');

  const stored = JSON.stringify({ natures: ['fisico', 'bogus', 'dati'], natureMode: 'hide', graphCompact: true });
  const loaded = readKept(() => ({ getItem: (k: string) => (k === STORAGE ? stored : null), setItem: () => {} }) as unknown as Storage);
  assert.deepEqual([loaded.kept.natures, loaded.kept.natureMode, loaded.kept.graphCompact], [['dati', 'fisico'], 'hide', true]);
  const compactKept = { ...DEFAULTS, graphCompact: true };
  assert.equal(filtersOn(compactKept), false);
  const bad = readKept(() => ({ getItem: () => JSON.stringify({ graphCompact: 'yes' }), setItem: () => {} }) as unknown as Storage);
  assert.equal(bad.kept.graphCompact, false);
});

test('persone UI nodes expose expandable applications, screen flow counts, levels, and UI relations', () => {
  const appNode = node('applicazione:shop-web', {
    name: 'Shop Web', kind: 'applicazione', species: 'applicazione', files: [], status: 'inferred',
    surface: 'web', members: ['schermata:shop-web/checkout', 'schermata:shop-web/cart'],
  });
  const screenNode = node('schermata:shop-web/checkout', {
    name: 'checkout', kind: 'schermata', species: 'schermata', files: [], status: 'confirmed',
    flows: [{ ref: 'flow:pay', name: 'Paga', entry_kind: 'azione', complete: true, steps: 2 }],
  });
  assert.equal(opens(appNode), true);
  assert.equal(opens(screenNode), false);
  assert.equal(nodeFacts(appNode), 'Web · 2 schermate · inferito');
  assert.equal(nodeFacts(screenNode), '1 flusso · confermato');
  assert.equal(levelsName({ ...graph, levels: ['persone', 'codice', 'fisico'] }), 'Persone · Codice · Fisico');
  assert.equal(relationWords({ counts: { on: 1, triggers: 2 } }), '1 esecuzione su, 2 attivazioni');
});

test('search finds a renamed node by either its manual name or its original analysis name', () => {
  const renamed: Graph = {
    ...graph,
    nodes: [node('a'), node('b', { name: 'Pagamenti', analysis_name: 'MotoreOrdini', manual: true })],
  };
  assert.deepEqual(visibleGraph(renamed, { ...DEFAULTS, graphSearch: 'pagamenti' }).nodes.map(n => n.id), ['b']);
  assert.deepEqual(visibleGraph(renamed, { ...DEFAULTS, graphSearch: 'motoreordini' }).nodes.map(n => n.id), ['b']);
  // Also resolves original name from project history base_json even if node.analysis_name is omitted.
  const withoutField: Graph = { ...graph, nodes: [node('a'), node('b', { name: 'Pagamenti', manual: true })] };
  const project: Project = {
    head: 2,
    conflicts: [],
    answers: [],
    revisions: [{
      rev: 2, kind: 'manual', author: 'ada', created_at: '2026-12-02T09:00:00+00:00', summary: 'modifica di /name', opened: 1, closed: 1,
      edits: [{ object_id: 'o1', key: 'b', field_path: '/name', action: 'set', base_rev: 1, base: { present: true, value: 'MotoreOrdini' }, value: { present: true, value: 'Pagamenti' } }],
    }],
  };
  assert.deepEqual(visibleGraph(withoutField, { ...DEFAULTS, graphSearch: 'MotoreOrdini' }, project).nodes.map(n => n.id), ['b']);
});

test('the calls filter includes imported verbs and counts an edge only once', () => {
  const edges = [edge('a', 'b', { chiama: 1 }), edge('a', 'c', { calls: 2, chiama: 1 }), edge('b', 'd', { usa: 2 })];
  const visible = visibleGraph({ ...graph, edges }, { ...DEFAULTS, graphKind: 'calls' });
  assert.deepEqual(visible.edges, edges.slice(0, 2));
  assert.equal(relationWords(visible.edges[1]), '3 chiamate');
});
