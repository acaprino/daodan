import { test } from 'node:test';
import assert from 'node:assert/strict';
import { COLORS } from '@acaprino/sigrid';
import type { Layout } from '../src/layoutClient.ts';
import { markAddress } from '../src/marks.ts';
import type { FlowDetail, OpenGroup, ViewEdge, ViewNode } from '../src/projection.ts';
import { graphOf, layoutKeyOf, sceneOf } from '../src/scene.ts';
import type { Drawing, Scene } from '../src/scene.ts';

const NODES: ViewNode[] = [
  {
    id: 'component:web', name: 'web', kind: 'component', species: 'modulo',
    files: ['web/checkout.tsx', 'web/api.ts', 'shared/money.ts'], location: 'internal', status: 'confirmed', group: null,
    projects: [{ mark: 'react', name: 'React', category: 'framework', evidence: [{ path: 'package.json', line: 4 }] }],
  },
  {
    id: 'component:server', name: 'server', kind: 'component', species: 'modulo',
    files: ['server/routes.ts', 'server/payments.ts'], location: 'internal', status: 'confirmed', group: null,
  },
  {
    id: 'store:db/orders', name: 'db/orders', kind: 'store', species: 'database', node_type: 'database',
    files: [], location: 'internal', status: 'confirmed', group: null,
  },
  {
    id: 'external:stripe', name: 'card payment provider', kind: 'external', species: 'servizio o API', node_type: 'servizio o API',
    files: [], location: 'external', status: 'confirmed', mark: 'stripe', group: null,
  },
  {
    id: 'external:gw', name: 'API gateway', kind: 'external', species: 'gateway', node_type: 'gateway',
    files: [], location: 'external', status: 'incomplete', group: null,
  },
];

const EDGES: ViewEdge[] = [
  { id: 'e:web->server', source: 'component:web', target: 'component:server', counts: { imports: 1 }, status: 'confirmed', evidence: [] },
  { id: 'e:server->stripe', source: 'component:server', target: 'external:stripe', counts: { uses: 1 }, status: 'observed', evidence: [] },
  { id: 'e:web->gw', source: 'component:web', target: 'external:gw', counts: { uses: 1 }, status: 'uncertain', conflict: true, evidence: [] },
];

const PAY: FlowDetail = {
  flow: 'flow:pay',
  entry: 'component:web',
  complete: true,
  groups: [],
  to_prove: [],
  gaps: [],
  steps: [
    { n: 1, parent: null, source: 'component:web', target: 'component:web', relation: { source: 'a', target: 'b', type: 'chiama' }, proof: [] },
    { n: 2, parent: 1, source: 'component:web', target: 'component:server', relation: { source: 'b', target: 'c', type: 'chiama', label: 'order payload' }, proof: [] },
    { n: 3, parent: 2, source: 'component:server', target: 'external:stripe', relation: { source: 'c', target: 'external:stripe', type: 'usa' }, proof: [] },
  ],
};

function drawing(opts: Partial<Drawing> = {}): Drawing {
  return {
    nodes: opts.nodes ?? NODES,
    open: opts.open ?? [],
    edges: opts.edges ?? EDGES,
    direction: opts.direction ?? 'right',
    flow: opts.flow ?? null,
    ...(opts.natures ? { natures: opts.natures } : {}),
    ...(opts.compact ? { compact: opts.compact } : {}),
  };
}

const layoutFor = (of: Drawing): Layout => {
  const g = graphOf(of);
  const openIds = new Set(of.open.map(item => item.id));
  return {
    nodes: Object.fromEntries(g.nodes.map((node, n) => [node.id, { x: 10 * n, y: 100 * n, width: openIds.has(node.id) ? 600 : 256, height: openIds.has(node.id) ? 300 : 64 }])),
    edges: Object.fromEntries(g.edges.map((edge, n) => [edge.id, [{ x: n, y: 1 }, { x: n, y: 2 }]])),
  };
};

const scene = (of: Drawing, token = '') => sceneOf(of, layoutFor(of), mark => markAddress('./api/mark', mark, token));
const node = (from: Scene, id: string) => from.nodes.find(item => item.id === id);
const line = (from: Scene, id: string) => from.edges.find(item => item.id === id);

test('nodes and lines are placed where ELK put them, including null route fallback', () => {
  const at = drawing(), layout = layoutFor(at);
  layout.edges['e:web->server'] = null;
  const drawn = sceneOf(at, layout);
  assert.equal(drawn.nodes.length, 5);
  for (const item of drawn.nodes) {
    assert.deepEqual({ x: item.x, y: item.y, width: item.width, height: item.height }, layout.nodes[item.id]);
  }
  assert.equal(line(drawn, 'e:web->server')?.points, null);
});

test('a node carries its species icon, face, hiddenCount and never an Entra openLabel', () => {
  const drawn = scene(drawing());
  const said = (id: string) => {
    const { label, detail, icon, external, open, openLabel, hiddenCount } = node(drawn, id)!;
    return [label, detail, icon, external, open, openLabel, hiddenCount];
  };
  assert.deepEqual(said('component:web'), ['web', 'componente', 'structure', false, false, undefined, 3]);
  assert.deepEqual(said('store:db/orders'), ['db/orders', 'database', 'data', false, undefined, undefined, undefined]);
  assert.deepEqual(said('external:stripe'), ['card payment provider', 'servizio o API', 'service', true, undefined, undefined, undefined]);
  assert.deepEqual(said('external:gw'), ['API gateway', 'gateway · incompleto', 'gateway', true, undefined, undefined, undefined]);
  assert.ok(drawn.nodes.every(item => item.openLabel === undefined));
});

test('open groups render as frames sized by ELK, enclosing their children, and closed files omit hiddenCount', () => {
  const open: OpenGroup[] = [
    { id: 'component:web', name: 'web', kind: 'component', species: 'modulo', parent: null },
  ];
  const children: ViewNode[] = [
    { id: 'file:web/checkout.tsx', name: 'checkout.tsx', kind: 'file', species: 'file', files: ['web/checkout.tsx'], location: 'internal', group: 'component:web' },
    ...NODES.filter(n => n.id !== 'component:web'),
  ];
  const drawn = scene(drawing({ nodes: children, open }));
  const frame = node(drawn, 'component:web')!;
  assert.deepEqual([frame.open, frame.group, frame.openLabel, frame.hiddenCount, frame.width, frame.height], [true, undefined, undefined, undefined, 600, 300]);
  const file = node(drawn, 'file:web/checkout.tsx')!;
  assert.deepEqual([file.open, file.group, file.hiddenCount], [false, 'component:web', undefined]);
});

test('logos use mark or single framework project with page token and keep species icon underneath', () => {
  const drawn = scene(drawing(), 'tok');
  assert.deepEqual([node(drawn, 'external:stripe')?.image, node(drawn, 'external:stripe')?.icon], ['./api/mark?id=stripe&token=tok', 'service']);
  assert.deepEqual([node(drawn, 'component:web')?.image, node(drawn, 'component:web')?.icon], ['./api/mark?id=react&token=tok', 'structure']);
  assert.equal(node(drawn, 'component:server')?.image, undefined);
});

test('funzionalità species keeps the empty icon slot', () => {
  const at = drawing({ nodes: [{ id: 'f:pay', name: 'pay', kind: 'feature', species: 'funzionalità', files: [], location: 'internal', group: null }], edges: [] });
  assert.equal(scene(at).nodes[0].icon, undefined);
});

test('view edges and flow overlay edges keep distinct tones, styles, labels and ordering', () => {
  const atRest = scene(drawing());
  assert.deepEqual([line(atRest, 'e:web->server')?.style, line(atRest, 'e:web->server')?.tone, line(atRest, 'e:web->server')?.label], ['solid', 'default', '1 import']);
  assert.deepEqual([line(atRest, 'e:server->stripe')?.style, line(atRest, 'e:server->stripe')?.tone], ['solid', 'accent']);
  assert.deepEqual([line(atRest, 'e:web->gw')?.style, line(atRest, 'e:web->gw')?.tone], ['dashed', 'warning']);

  const withFlow = scene(drawing({ flow: PAY }));
  // Flow lines come first, carry path=true and always show their label.
  assert.deepEqual(withFlow.edges.slice(0, 2).map(e => [e.path, e.flow]), [[true, true], [true, true]]);
  assert.deepEqual([withFlow.edges[2].path, withFlow.edges[2].flow], [false, undefined]);
  assert.ok(atRest.edges.every(e => e.flow === undefined));
  const flowLine = line(withFlow, 'flow:component:web->component:server')!;
  assert.deepEqual([flowLine.tone, flowLine.style, flowLine.label, flowLine.labelShown], ['accent', 'solid', 'chiama · order payload', 'always']);
  assert.deepEqual(Object.fromEntries(withFlow.steps!), {
    'component:web': [1, 2],
    'component:server': [2, 3],
    'external:stripe': [3],
  });
  assert.deepEqual(withFlow.legend.map(entry => [entry.label, entry.count]), [
    ['Relazioni', 1], ['Flusso seguito', 2], ['Osservata in esecuzione', 1], ['Prova insufficiente', 1],
  ]);
  // the key repeats the running mark of the followed flow's lines
  assert.deepEqual(withFlow.legend.filter(entry => entry.flow).map(entry => entry.label), ['Flusso seguito']);
});

test('an uncertain flow overlay keeps the warning and the flow mark in the map key', () => {
  const step = PAY.steps[1];
  const flow = { ...PAY, steps: [{ ...step, n: 1, parent: null, relation: { ...step.relation, conflict: true } }] };
  const drawn = scene(drawing({ flow, edges: [] }));
  assert.deepEqual(drawn.edges.map(edge => [edge.style, edge.tone, edge.flow]), [['dashed', 'warning', true]]);
  assert.deepEqual(drawn.legend, [
    { label: 'Flusso con prova insufficiente', style: 'dashed', tone: 'warning', flow: true, count: 1 },
  ]);
});

test('layoutKeyOf tracks direction, open groups and flow, and graphOf passes nested parents and edges to ELK', () => {
  const base = drawing();
  assert.notEqual(layoutKeyOf(base), layoutKeyOf(drawing({ direction: 'down' })));
  assert.notEqual(layoutKeyOf(base), layoutKeyOf(drawing({ flow: PAY })));
  const open: OpenGroup[] = [{ id: 'component:web', name: 'web', kind: 'component', species: 'modulo', parent: null }];
  const withOpen = drawing({
    open,
    nodes: [{ id: 'file:web/checkout.tsx', name: 'checkout.tsx', kind: 'file', species: 'file', files: ['web/checkout.tsx'], location: 'internal', group: 'component:web' }],
    edges: [],
  });
  const elk = graphOf(withOpen);
  assert.deepEqual(elk.nodes.map(n => [n.id, n.parent, n.width, n.height]), [
    ['component:web', undefined, 256, 64],
    ['file:web/checkout.tsx', 'component:web', 256, 64],
  ]);
});

test('nature filter sets dimmed on non-matching nodes, lit count on closed groups and always-visible via edge label', () => {
  const nodes: ViewNode[] = [
    { ...NODES[0], lit: 3 },
    { ...NODES[4], dim: true },
  ];
  const edges: ViewEdge[] = [
    { id: 'component:web->external:gw via', source: 'component:web', target: 'external:gw', counts: { uses: 1 }, status: 'confirmed', evidence: [], through: ['component:server'] },
  ];
  const drawn = scene(drawing({ nodes, edges, natures: ['codice'] }));
  assert.equal(node(drawn, 'component:web')?.detail, '3 di natura codice · componente');
  assert.equal(node(drawn, 'component:web')?.dimmed, undefined);
  assert.equal(node(drawn, 'external:gw')?.dimmed, true);
  const via = line(drawn, 'component:web->external:gw via')!;
  assert.equal(via.label, 'attraverso 1 · 1 utilizzo');
  assert.equal(via.labelShown, 'always');
});

test('a more: block draws as a closed group with its «altri N» name, hiddenCount N and gruppo label', () => {
  const open: OpenGroup[] = [{ id: 'component:web', name: 'web', kind: 'component', species: 'modulo', parent: null }];
  const block: ViewNode = {
    id: 'more:component:web#1', name: 'altri 132', kind: 'more', species: 'gruppo',
    files: Array.from({ length: 200 }, (_, n) => `web/f${n}.ts`), location: 'internal', status: 'confirmed', group: 'component:web',
  };
  const drawn = scene(drawing({ nodes: [block], open, edges: [] }));
  const item = node(drawn, 'more:component:web#1')!;
  assert.deepEqual([item.label, item.open, item.group, item.hiddenCount, item.icon, item.detail], ['altri 132', false, 'component:web', 132, 'layers', 'gruppo']);
});

test('resolved flow step.edge lights only the matching parallel view edge without duplicate lines and labels cycles', () => {
  const parallel: ViewEdge[] = [
    { id: 'e:web->server', source: 'component:web', target: 'component:server', counts: { calls: 1 }, status: 'confirmed', evidence: [] },
    { id: 'e:web->server observed', source: 'component:web', target: 'component:server', counts: { calls: 1 }, status: 'observed', evidence: [] },
  ];
  const cyclic: FlowDetail = {
    flow: 'flow:parallel',
    entry: 'component:web',
    complete: true,
    groups: [],
    to_prove: [],
    gaps: [],
    steps: [
      { n: 1, parent: null, source: 'component:web', target: 'component:server', edge: 'e:web->server observed', relation: { source: 'a', target: 'b', type: 'chiama' }, proof: [] },
      { n: 2, parent: 1, source: 'component:server', target: 'component:server', edge: null, edge_reason: 'interno al gruppo chiuso', relation: { source: 'b', target: 'c', type: 'chiama' }, proof: [] },
      { n: 3, parent: 2, source: 'component:web', target: 'component:server', edge: 'e:web->server observed', relation: { source: 'a', target: 'b', type: 'chiama' }, proof: [] },
    ],
  };
  const base = drawing({ edges: parallel });
  const drawn = scene(drawing({ edges: parallel, flow: cyclic }));
  // No synthetic flow edge was added, so ELK layoutKey stays stable and edge count stays 2.
  assert.equal(drawn.edges.length, 2);
  assert.equal(layoutKeyOf(base), drawn.layoutKey);
  assert.deepEqual([line(drawn, 'e:web->server')?.path, line(drawn, 'e:web->server observed')?.path], [false, true]);
  assert.equal(line(drawn, 'e:web->server observed')?.labelShown, 'always');
  assert.match(line(drawn, 'e:web->server observed')?.label ?? '', /^passi 1, 3 · 1 chiamata · osservata in esecuzione$/);
  assert.deepEqual(drawn.legend.map(entry => [entry.label, entry.count]), [['Relazioni', 1], ['Flusso seguito', 1]]);
});

test('a flow with resolved step.edge highlights only that parallel view edge and prefixes repeated cycle steps', () => {
  const parallelEdges: ViewEdge[] = [
    { id: 'e:web->server#static', source: 'component:web', target: 'component:server', counts: { calls: 1 }, status: 'confirmed', evidence: [] },
    { id: 'e:web->server#obs', source: 'component:web', target: 'component:server', counts: { calls: 1 }, status: 'observed', evidence: [] },
  ];
  const cycleFlow: FlowDetail = {
    flow: 'flow:cycle',
    entry: 'component:web',
    complete: true,
    groups: [],
    to_prove: [],
    gaps: [],
    steps: [
      { n: 1, parent: null, source: 'component:web', target: 'component:server', edge: 'e:web->server#obs', relation: { source: 'a', target: 'b', type: 'chiama' }, proof: [] },
      { n: 2, parent: 1, source: 'component:server', target: 'component:server', edge: null, edge_reason: 'interno al gruppo chiuso', relation: { source: 'b', target: 'c', type: 'chiama' }, proof: [] },
      { n: 3, parent: 2, source: 'component:web', target: 'component:server', edge: 'e:web->server#obs', relation: { source: 'a', target: 'b', type: 'chiama' }, proof: [] },
    ],
  };
  const drawn = scene(drawing({ edges: parallelEdges, flow: cycleFlow }));
  assert.equal(drawn.edges.length, 2);  // no synthetic duplicate line
  const staticEdge = line(drawn, 'e:web->server#static')!;
  const obsEdge = line(drawn, 'e:web->server#obs')!;
  assert.deepEqual([staticEdge.path, staticEdge.labelShown], [false, 'chosen']);
  assert.deepEqual([obsEdge.path, obsEdge.labelShown, obsEdge.label], [true, 'always', 'passi 1, 3 · 1 chiamata · osservata in esecuzione']);
  assert.deepEqual(drawn.legend.map(entry => [entry.label, entry.count]), [['Relazioni', 1], ['Flusso seguito', 1]]);
});

test('a thing and an open area wear the colour of their nature, a relation that of its family, and the key says each', () => {
  const natures: Record<string, string[]> = { modulo: ['codice'], database: ['fisico'], 'servizio o API': ['logico', 'fisico'], gateway: ['logico', 'fisico'] };
  const at = drawing({
    nodes: [...NODES.map(item => ({ ...item, natures: natures[item.species ?? ''] })),
      { id: 'technology:react', name: 'react', kind: 'technology', species: 'tecnologia', files: [], location: 'external', group: 'group:technologies', natures: ['codice'] }],
    open: [{ id: 'group:technologies', name: 'Tecnologie', kind: 'group', species: 'gruppo', parent: null, natures: ['codice'] }],
    edges: EDGES.map(item => ({ ...item, families: item.counts.imports ? ['Dipendenza'] : ['Comunicazione'] })),
  });
  const drawn = scene(at);
  assert.deepEqual(Object.fromEntries(drawn.nodes.map(item => [item.id, item.color])), {
    'component:web': COLORS[11], 'component:server': COLORS[11], 'store:db/orders': COLORS[7], 'external:stripe': COLORS[13],
    'external:gw': COLORS[13], 'group:technologies': COLORS[11], 'technology:react': COLORS[11],
  });
  assert.equal(node(drawn, 'group:technologies')?.open, true);
  // only the plain relation wears its family: the line seen at run time and the doubtful one keep their tone
  assert.deepEqual(drawn.edges.map(item => [item.id, item.tone, item.color]), [
    ['e:web->server', 'default', COLORS[3]], ['e:server->stripe', 'accent', undefined], ['e:web->gw', 'warning', undefined],
  ]);
  assert.deepEqual(drawn.legend.map(entry => [entry.label, entry.count]), [
    ['Logico', 2], ['Codice', 4], ['Fisico', 1], ['Dipendenza', 1], ['Osservata in esecuzione', 1], ['Prova insufficiente', 1],
  ]);
  assert.ok(drawn.legend.slice(0, 3).every(entry => entry.thing && entry.icon));
});

test('compact view omits node detail, shrinks ELK node boxes, keeps logo and species icon, and changes layoutKey', () => {
  const full = drawing();
  const compact = drawing({ compact: true });
  assert.notEqual(layoutKeyOf(full), layoutKeyOf(compact));
  const elk = graphOf(compact);
  assert.ok(elk.nodes.every(item => item.width === 144 && item.height === 32));
  const drawn = sceneOf(compact, {
    nodes: Object.fromEntries(elk.nodes.map((item, n) => [item.id, { x: 10 * n, y: 50 * n, width: item.width, height: item.height }])),
    edges: Object.fromEntries(elk.edges.map(edge => [edge.id, [{ x: 0, y: 0 }, { x: 10, y: 10 }]])),
  }, mark => markAddress('./api/mark', mark, 'tok'));
  assert.ok(drawn.nodes.every(item => item.detail === undefined && item.width === 144 && item.height === 32));
  assert.deepEqual([node(drawn, 'component:web')?.image, node(drawn, 'component:web')?.icon], ['./api/mark?id=react&token=tok', 'structure']);
  assert.deepEqual([node(drawn, 'external:stripe')?.image, node(drawn, 'external:stripe')?.icon], ['./api/mark?id=stripe&token=tok', 'service']);
  assert.deepEqual([node(drawn, 'store:db/orders')?.image, node(drawn, 'store:db/orders')?.icon], [undefined, 'data']);
});

test('a change of parent invalidates a layout even when nodes stay in the same order', () => {
  const parent = { id: 'a', name: 'A', kind: 'component', parent: null };
  const at = (group: string | null) => drawing({ nodes: [{ ...NODES[0], group }], open: [parent], edges: [] });
  assert.deepEqual(graphOf(at(null)).nodes.map(n => n.id), graphOf(at('a')).nodes.map(n => n.id));
  assert.notEqual(layoutKeyOf(at(null)), layoutKeyOf(at('a')));
});
