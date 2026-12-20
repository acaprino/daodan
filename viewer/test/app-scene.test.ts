import { test } from 'node:test';
import assert from 'node:assert/strict';
import { COLORS } from '@acaprino/sigrid';
import type { GraphEdge, GraphNode, OpenGroup } from '../app/graph.ts';
import { centralNode, graphOf, iconOf, legendFor, sceneOf as drawnOf } from '../app/scene.ts';
import type { Layout } from '../src/layoutClient.ts';
import type { FlowDetail } from '../src/projection.ts';

const sceneOf = (graph: Parameters<typeof drawnOf>[0]) => drawnOf(graph, mark => mark && `/mark/${mark}`);
const bare = { image: undefined, open: undefined, group: undefined };

test('the first view starts near the middle of the drawing, ignoring positions relative to a parent', () => {
  const boxes = [0, 800, 2000].map(x => ({ id: String(x), label: String(x), x, y: 40, width: 256, height: 64 }));
  assert.equal(centralNode([...boxes, { ...boxes[1], group: '800', id: 'child', x: 930 }]), '800');
  assert.equal(centralNode(boxes.map(b => ({ ...b, x: 0, y: b.x }))), '800');
  assert.equal(centralNode([{ id: 'unplaced', label: 'unplaced' }]), null);
});

const node = (id: string, more: Partial<GraphNode> = {}): GraphNode => ({ id, name: id, kind: 'directory', files: [`${id}/a.ts`], location: 'internal', status: 'confirmed', group: null, ...more });
const edge = (status: string, more: Partial<GraphEdge> = {}): GraphEdge => ({ source: 'a', target: 'b', counts: { calls: 1 }, status, evidence: [], ...more });

test('a thing has its name, its facts, its logo and the icon of its kind, and no place; the project comes before what is outside it', () => {
  const { nodes } = sceneOf({ nodes: [node('db', { location: 'external', node_type: 'database', mark: 'postgresql', files: [] }), node('.'), node('api', { location: 'external', files: [] })], edges: [] });
  assert.deepEqual(nodes, [
    { ...bare, id: '.', label: 'radice del repository', icon: 'folder', external: false, detail: '1 file · confermato', open: false },
    { ...bare, id: 'api', label: 'api', icon: 'globe', external: true, detail: undefined },
    { ...bare, id: 'db', label: 'db', icon: 'data', image: '/mark/postgresql', external: true, detail: 'database' },
  ]);
  assert.deepEqual(['file', 'symbol', 'component', 'altro'].map(kind => iconOf(node('x', { kind }))), ['file', 'code', 'structure', 'layers']);
  // Species drives the icon: an external module without catalog node_type uses its species, and funzionalità keeps the empty slot.
  assert.equal(iconOf(node('ext', { location: 'external', species: 'servizio o API', files: [] })), 'service');
  assert.equal(iconOf(node('tech', { kind: 'technology', species: 'tecnologia', files: [] })), 'package');
  assert.equal(iconOf(node('feat', { kind: 'feature', species: 'funzionalità', files: [] })), '');
  assert.equal(sceneOf({ nodes: [node('feat', { kind: 'feature', species: 'funzionalità', files: [] })], edges: [] }).nodes[0].icon, undefined);
});

test('a group open in place is a thing that holds what is in it, also an open group; what holds something opens', () => {
  const open: OpenGroup[] = [{ id: 'web', name: 'web', kind: 'directory', parent: null }, { id: 'web/ui', name: 'ui', kind: 'directory', parent: 'web' }];
  const { nodes, key } = sceneOf({
    nodes: [node('api'), node('web/ui/a.ts', { name: 'a.ts', kind: 'file', group: 'web/ui' }), node('web/main.ts', { name: 'main.ts', kind: 'file', group: 'web' }),
      node('s', { kind: 'symbol', files: [], lines: [1, 5] }), node('t', { kind: 'symbol', files: [], lines: [6, 9], members: ['u'] })],
    edges: [edge('confirmed', { source: 'api', target: 'web' })], open,
  });
  assert.deepEqual(nodes.map(thing => [thing.id, thing.open, thing.group]), [
    ['api', false, undefined], ['s', undefined, undefined], ['t', false, undefined],
    ['web', true, undefined], ['web/main.ts', false, 'web'], ['web/ui', true, 'web'], ['web/ui/a.ts', false, 'web/ui'],
  ]);
  assert.deepEqual(nodes.find(thing => thing.id === 'web/ui'), { id: 'web/ui', label: 'ui', icon: 'folder', image: undefined, open: true, group: 'web' });
  const moved = (group: string | null) => sceneOf({ open, nodes: [node('z', { group })], edges: [] }).key;
  assert.notEqual(moved('web/ui'), moved(null));
  assert.equal(JSON.parse(key).nodes.find((item: { id: string }) => item.id === 'web/ui').parent, 'web');
  // A group that is not open holds nothing: the thing is on the canvas as the others.
  assert.deepEqual(sceneOf({ nodes: [node('x', { group: 'gone' })], edges: [], open: [] }).nodes.map(thing => thing.id), ['x']);
});

test('a group has the logo of the one framework its files declare, closed and open, and a thing its own first', () => {
  const projects = [{ mark: 'react', name: 'React', category: 'framework', evidence: [] }, { mark: 'zod', name: 'Zod', category: 'library', evidence: [] }];
  const several = [...projects, { mark: 'nextjs', name: 'Next.js', category: 'framework', evidence: [] }];
  const { nodes } = sceneOf({ nodes: [node('a', { projects, mark: null }), node('b', { projects: several }), node('c', { projects, mark: 'stripe' })], edges: [],
    open: [{ id: 'd', name: 'd', parent: null, projects }] });
  assert.deepEqual(nodes.map(thing => [thing.id, thing.image]), [['a', '/mark/react'], ['b', undefined], ['c', '/mark/stripe'], ['d', '/mark/react']]);
});

test('a line says its kind by its dash and its words, and each is a line of its own', () => {
  const { edges, legend } = sceneOf({ nodes: [node('a'), node('b')], edges: [
    edge('confirmed', { counts: { calls: 2, imports: 1 } }), edge('observed'), edge('uncertain'), edge('observed', { conflict: true }),
  ] });
  assert.deepEqual(edges.map(line => [line.id, line.style, line.tone, line.label]), [
    ['0', 'solid', 'default', '2 chiamate, 1 import'],
    ['1', 'solid', 'accent', '1 chiamata · osservata in esecuzione'],
    ['2', 'dashed', 'warning', '1 chiamata · incerta'],
    ['3', 'dashed', 'warning', '1 chiamata · osservata in esecuzione · destinazioni in conflitto'],
  ]);
  assert.ok(edges.every(line => line.from === 'a' && line.to === 'b' && line.directed && line.labelShown === 'chosen' && line.points === undefined));
  assert.deepEqual(legend.map(entry => [entry.label, entry.count]), [
    ['Relazioni', 1], ['Osservata in esecuzione', 1], ['Prova insufficiente', 2],
  ]);
  assert.deepEqual(sceneOf({ nodes: [], edges: [] }).legend, []);
});

test('the App colours a thing by its nature and a relation by its one family, and its key says each', () => {
  const nodes = [node('a', { natures: ['codice'] }), node('b', { location: 'external', species: 'servizio o API', files: [], natures: ['logico', 'fisico'] }),
    node('c', { group: 'g', natures: ['dati'] }), node('d', { group: 'g', natures: ['codice'] })];
  const open: OpenGroup[] = [{ id: 'g', name: 'g', kind: 'group', species: 'gruppo', parent: null, natures: ['dati', 'codice'] }];
  const edges = [edge('confirmed', { families: ['Flusso'] }), edge('confirmed', { counts: { calls: 1, imports: 1 }, families: ['Dipendenza', 'Flusso'] }),
    edge('uncertain', { families: ['Flusso'] })];
  const drawn = sceneOf({ nodes, edges, open });
  // a group of things of several natures stays plain
  assert.deepEqual(Object.fromEntries(drawn.nodes.map(thing => [thing.id, thing.color])), { a: COLORS[11], b: COLORS[13], c: COLORS[2], d: COLORS[11], g: undefined });
  assert.deepEqual(drawn.edges.map(line => [line.tone, line.color]), [['default', COLORS[17]], ['default', undefined], ['warning', undefined]]);
  const key = [['Persone', 0], ['Logico', 1], ['Dati', 1], ['Codice', 2], ['Flusso', 1], ['Altre relazioni', 1], ['Prova insufficiente', 1]].filter(([, count]) => count);
  assert.deepEqual(drawn.legend.map(entry => [entry.label, entry.count]), key);
  assert.deepEqual(legendFor([...nodes, ...open], edges).map(entry => [entry.label, entry.count]), key);
});

test('the name of a layout changes with its things and its lines alone', () => {
  const key = (nodes: GraphNode[], edges: GraphEdge[]) => sceneOf({ nodes, edges }).key;
  const two = [node('a'), node('b')];
  assert.equal(key(two, [edge('confirmed')]), key([node('a', { files: [] }), node('b')], [edge('observed')]));
  assert.notEqual(key(two, []), key(two, [edge('confirmed')]));
  assert.notEqual(key(two, []), key([...two, node('c')], []));
});

test('graphOf builds the ELK graph with nested open groups and sceneOf applies ELK positions and routes', () => {
  const open: OpenGroup[] = [{ id: 'web', name: 'web', kind: 'directory', parent: null }];
  const slice = {
    nodes: [node('api'), node('web/main.ts', { name: 'main.ts', kind: 'file', group: 'web' })],
    edges: [edge('confirmed', { id: 'api->web/main.ts', source: 'api', target: 'web/main.ts' })],
    open,
  };
  const asked = graphOf(slice);
  assert.deepEqual(asked.nodes.map(n => [n.id, n.parent, n.width, n.height]), [
    ['api', undefined, 256, 64], ['web', undefined, 256, 64], ['web/main.ts', 'web', 256, 64],
  ]);
  assert.deepEqual(asked.edges, [{ id: 'api->web/main.ts', source: 'api', target: 'web/main.ts' }]);
  const layout: Layout = {
    nodes: {
      api: { x: 28, y: 28, width: 256, height: 64 },
      web: { x: 364, y: 28, width: 288, height: 140 },
      'web/main.ts': { x: 16, y: 60, width: 256, height: 64 },
    },
    edges: { 'api->web/main.ts': [{ x: 284, y: 60 }, { x: 380, y: 120 }] },
  };
  const drawn = drawnOf(slice, () => undefined, layout);
  assert.deepEqual(drawn.nodes.find(n => n.id === 'web'), {
    id: 'web', label: 'web', icon: 'folder', image: undefined, open: true, group: undefined, x: 364, y: 28, width: 288, height: 140,
  });
  assert.deepEqual(drawn.edges[0].points, [{ x: 284, y: 60 }, { x: 380, y: 120 }]);
});

test('nature filter dims non-matching nodes, labels lit closed groups and keeps via-edge labels visible', () => {
  const drawn = sceneOf({
    nodes: [node('a', { lit: 3 }), node('b', { dim: true })],
    edges: [edge('confirmed', { id: 'a->b via', through: ['mid'] })],
    natures: ['dati'],
  });
  assert.equal(drawn.nodes.find(n => n.id === 'a')?.detail, '3 di natura dati · 1 file · confermato');
  assert.equal(drawn.nodes.find(n => n.id === 'a')?.dimmed, undefined);
  assert.equal(drawn.nodes.find(n => n.id === 'b')?.dimmed, true);
  assert.equal(drawn.edges[0].label, 'attraverso 1 · 1 chiamata');
  assert.equal(drawn.edges[0].labelShown, 'always');
});

test('a more: block renders as a closed group with its «altri N» name and hiddenCount N inside its parent frame', () => {
  const open: OpenGroup[] = [{ id: 'Server', name: 'Server', kind: 'directory', parent: null }];
  const block = node('more:Server#1', {
    name: 'altri 132', kind: 'more', species: 'gruppo', group: 'Server',
    files: Array.from({ length: 132 }, (_, n) => `Server/f${n}.ts`),
  });
  const drawn = sceneOf({ nodes: [node('Client'), block], open, edges: [] });
  const item = drawn.nodes.find(n => n.id === 'more:Server#1')!;
  assert.deepEqual([item.label, item.open, item.group, item.hiddenCount, item.icon, item.detail], ['altri 132', false, 'Server', 132, 'layers', '132 file · confermato']);
  assert.equal(drawn.nodes.find(n => n.id === 'Client')?.hiddenCount, undefined);
});

test('an active flow on the App graph highlights only its exact parallel edge, prefixes cycles and updates steps and legend', () => {
  const edges = [edge('confirmed'), edge('observed')];
  const flow: FlowDetail = {
    flow: 'flow:pay',
    entry: 'a',
    complete: true,
    groups: [],
    to_prove: [],
    gaps: [],
    steps: [
      { n: 1, parent: null, source: 'a', target: 'b', edge: '1', relation: { source: 's1', target: 's2', type: 'chiama' }, proof: [] },
      { n: 2, parent: 1, source: 'b', target: 'b', edge: null, edge_reason: 'interno al gruppo chiuso', relation: { source: 's2', target: 's3', type: 'chiama' }, proof: [] },
      { n: 3, parent: 2, source: 'a', target: 'b', edge: '1', relation: { source: 's1', target: 's2', type: 'chiama' }, proof: [] },
    ],
  };
  const drawn = sceneOf({ nodes: [node('a'), node('b')], edges, flow });
  assert.equal(drawn.edges.length, 2);
  assert.deepEqual([drawn.edges[0].path, drawn.edges[0].flow, drawn.edges[0].labelShown], [undefined, undefined, 'chosen']);
  assert.deepEqual([drawn.edges[1].path, drawn.edges[1].flow, drawn.edges[1].labelShown, drawn.edges[1].label], [true, true, 'always', 'passi 1, 3 · 1 chiamata · osservata in esecuzione']);
  assert.deepEqual(Object.fromEntries(drawn.steps!), { a: [1, 3], b: [1, 2, 3] });
  assert.deepEqual(drawn.legend.map(entry => [entry.label, entry.count]), [['Relazioni', 1], ['Flusso seguito', 1]]);
  assert.deepEqual(legendFor([node('a'), node('b')], edges, flow).map(entry => [entry.label, entry.count]), [['Relazioni', 1], ['Flusso seguito', 1]]);
});

test('only the uncertain line followed by the flow has its mark in the App and both keys', () => {
  const nodes = [node('a'), node('b')];
  const edges = [edge('uncertain', { id: 'followed' }), edge('observed', { id: 'other', conflict: true })];
  const flow: FlowDetail = {
    flow: 'pay', entry: 'a', complete: false, groups: [], to_prove: [], gaps: [],
    steps: [{ n: 1, parent: null, source: 'a', target: 'b', edge: 'followed',
      relation: { source: 'a', target: 'b', type: 'chiama', confidence: 'uncertain' }, proof: [] }],
  };
  const drawn = sceneOf({ nodes, edges, flow });
  assert.deepEqual(drawn.edges.map(line => [line.style, line.tone, line.flow]), [
    ['dashed', 'warning', true], ['dashed', 'warning', undefined],
  ]);
  assert.deepEqual(drawn.legend, [
    { label: 'Flusso con prova insufficiente', style: 'dashed', tone: 'warning', flow: true, count: 1 },
    { label: 'Prova insufficiente', style: 'dashed', tone: 'warning', count: 1 },
  ]);
  assert.deepEqual(legendFor(nodes, edges, flow), drawn.legend);
  assert.deepEqual(legendFor(nodes, edges), [{ label: 'Prova insufficiente', style: 'dashed', tone: 'warning', count: 2 }]);
});

test('compact view on the App graph omits detail, uses narrower 144x32 boxes, keeps logos/icons and changes layout key', () => {
  const nodes = [
    node('web', { projects: [{ mark: 'react', name: 'React', category: 'framework', evidence: [] }] }),
    node('db', { location: 'external', node_type: 'database', mark: 'postgresql', files: [] }),
    node('srv', { kind: 'component' }),
  ];
  const edges = [edge('confirmed', { source: 'web', target: 'srv' })];
  const full = sceneOf({ nodes, edges });
  const compact = sceneOf({ nodes, edges, compact: true });
  assert.notEqual(full.key, compact.key);
  assert.ok(graphOf({ nodes, edges, compact: true }).nodes.every(item => item.width === 144 && item.height === 32));
  assert.ok(compact.nodes.every(item => item.detail === undefined && item.width === 144 && item.height === 32));
  assert.deepEqual(compact.nodes.map(item => [item.id, item.image, item.icon]), [
    ['srv', undefined, 'structure'],
    ['web', '/mark/react', 'folder'],
    ['db', '/mark/postgresql', 'data'],
  ]);
});
