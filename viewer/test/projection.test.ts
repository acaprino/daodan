import { test } from 'node:test';
import assert from 'node:assert/strict';
import { flowDetailUrl, flowListUrl, viewUrl } from '../src/model.ts';
import {
  blockCount, blockGroupOf, collectTechnologies, filterView, findNodeForFile, flowOverlay, focusIdsFor, isMoreBlock, openWithout, parseFlowDetail, parseFlowList, parseView, toggledGroup,
} from '../src/projection.ts';
import type { FlowDetail, View } from '../src/projection.ts';

const SAMPLE_VIEW: View = {
  grouping: 'modules',
  levels: ['codice', 'fisico'],
  files: 6,
  unassigned: { count: 0 },
  meta: { project_root: 'shop', target: '.' },
  open: [
    { id: 'component:web', name: 'web', kind: 'component', species: 'modulo', parent: null },
  ],
  nodes: [
    { id: 'file:web/checkout.tsx', name: 'checkout.tsx', kind: 'file', species: 'file', files: ['web/checkout.tsx'], location: 'internal', group: 'component:web', responsibility: 'Schermata di pagamento' },
    { id: 'file:web/api.ts', name: 'api.ts', kind: 'file', species: 'file', files: ['web/api.ts'], location: 'internal', group: 'component:web' },
    { id: 'component:server', name: 'server', kind: 'component', species: 'modulo', files: ['server/routes.ts', 'server/payments.ts'], location: 'internal', group: null, responsibility: 'Servizio ordini' },
    { id: 'external:stripe', name: 'card payment provider', kind: 'external', species: 'servizio o API', node_type: 'servizio o API', files: [], location: 'external', group: null },
  ],
  edges: [
    { id: 'e1', source: 'file:web/checkout.tsx', target: 'file:web/api.ts', counts: { calls: 1 }, status: 'confirmed', evidence: [] },
    { id: 'e2', source: 'file:web/api.ts', target: 'component:server', counts: { calls: 1 }, status: 'confirmed', evidence: [] },
    { id: 'e3', source: 'component:server', target: 'external:stripe', counts: { uses: 1 }, status: 'confirmed', evidence: [] },
  ],
};

test('parseView, parseFlowList and parseFlowDetail validate boundary payloads in Italian', () => {
  assert.equal(parseView(SAMPLE_VIEW).nodes.length, 4);
  assert.throws(() => parseView([]), /la vista non è un oggetto JSON/);
  assert.throws(() => parseView({}), /«nodes» non è un elenco/);
  assert.throws(() => parseFlowList({}), /«flows» non è un elenco/);
  assert.throws(() => parseFlowDetail({ flow: 'f' }), /il flusso non ha i passi attesi/);
  assert.deepEqual(parseFlowList({ flows: [] }).flows, []);
  assert.deepEqual(parseFlowDetail({ flow: 'f', entry: 'a', complete: true, steps: [] }).groups, []);
});

test('filterView filters visible nodes by text, keeps open-group frames around matches, and never deletes the selection', () => {
  const all = filterView(SAMPLE_VIEW, '');
  assert.deepEqual([all.nodes.length, all.open.length, all.edges.length, all.filtered], [4, 1, 3, 0]);

  // Matching a child inside an open group keeps the open group frame and hides non-matching peers.
  const child = filterView(SAMPLE_VIEW, 'checkout');
  assert.deepEqual(child.nodes.map(n => n.id), ['file:web/checkout.tsx']);
  assert.deepEqual(child.open.map(g => g.id), ['component:web']);
  assert.equal(child.filtered, 3);
  assert.equal(child.edges.length, 0);

  // Matching an unrelated node drops the open group that holds no match.
  const ext = filterView(SAMPLE_VIEW, 'stripe');
  assert.deepEqual(ext.nodes.map(n => n.id), ['external:stripe']);
  assert.deepEqual(ext.open, []);
  assert.equal(ext.filtered, 3);

  // Selected node stays visible even when the search would hide it.
  const kept = filterView(SAMPLE_VIEW, 'stripe', 'component:server');
  assert.deepEqual(kept.nodes.map(n => n.id).sort(), ['component:server', 'external:stripe']);
  assert.equal(kept.edges.length, 1);

  // Empty result counts every hidden node.
  const none = filterView(SAMPLE_VIEW, 'zzzz');
  assert.deepEqual([none.nodes.length, none.open.length, none.filtered], [0, 0, 4]);

  // Renamed nodes and renamed open groups match by either their manual name or their analysis_name.
  const renamed: View = {
    ...SAMPLE_VIEW,
    open: [{ id: 'component:web', name: 'Negozio', analysis_name: 'StoreFront', kind: 'component', species: 'modulo', parent: null }],
    nodes: SAMPLE_VIEW.nodes.map(n => (n.id === 'component:server' ? { ...n, name: 'Pagamenti', analysis_name: 'MotoreOrdini', manual: true } : n)),
  };
  assert.deepEqual(filterView(renamed, 'Pagamenti').nodes.map(n => n.id), ['component:server']);
  assert.deepEqual(filterView(renamed, 'MotoreOrdini').nodes.map(n => n.id), ['component:server']);
  assert.deepEqual(filterView(renamed, 'StoreFront').open.map(g => g.id), ['component:web']);
});

test('openWithout removes nested open groups, their more: blocks, and toggledGroup reports the outermost change', () => {
  const nested: View = {
    ...SAMPLE_VIEW,
    open: [
      { id: 'component:web', name: 'web', parent: null },
      { id: 'file:web/checkout.tsx', name: 'checkout.tsx', parent: 'component:web' },
    ],
  };
  assert.deepEqual(
    openWithout(
      ['component:web', 'more:component:web#1', 'file:web/checkout.tsx', 'more:file:web/checkout.tsx#1', 'component:server', 'more:component:server#1'],
      nested,
      'component:web',
    ),
    ['component:server', 'more:component:server#1'],
  );
  assert.deepEqual(openWithout(['component:web', 'more:component:web#1', 'component:server'], null, 'component:web'), ['component:server']);
  assert.equal(toggledGroup({ ...SAMPLE_VIEW, open: [] }, SAMPLE_VIEW), 'component:web');
  assert.equal(toggledGroup(SAMPLE_VIEW, { ...SAMPLE_VIEW, open: [] }), 'component:web');
  assert.equal(toggledGroup(SAMPLE_VIEW, SAMPLE_VIEW), null);
});

test('more: block helpers identify blocks, extract their owner group and read hidden counts', () => {
  assert.equal(isMoreBlock({ id: 'more:component:big#1', kind: 'more' }), true);
  assert.equal(isMoreBlock({ id: 'more:component:big#1' }), true);
  assert.equal(isMoreBlock({ id: 'component:big', kind: 'component' }), false);
  assert.equal(blockGroupOf('more:component:big#1'), 'component:big');
  assert.equal(blockGroupOf('more:directory:src/a#b#2'), 'directory:src/a#b');
  assert.equal(blockGroupOf('more:component:big'), null);
  assert.equal(blockGroupOf('more:#1'), null);
  assert.equal(blockGroupOf('more:component:big#x'), null);
  assert.equal(blockGroupOf('component:big'), null);
  // N comes from «altri N» even when directories inside hold more files than N; otherwise falls back to files/members.
  assert.equal(blockCount({ id: 'more:g#1', kind: 'more', name: 'altri 132', files: Array(250).fill('a.ts') }), 132);
  assert.equal(blockCount({ id: 'more:g#1', kind: 'more', name: 'blocco', files: [], members: ['s1', 's2'] }), 2);
  assert.equal(blockCount({ id: 'component:big', kind: 'component', name: 'big', files: ['a.ts'] }), undefined);
  // Expanding a more: block reports its parent group for focus, and focusIdsFor leads with the more: block or topmost child.
  const withMore: View = {
    ...SAMPLE_VIEW,
    nodes: [...SAMPLE_VIEW.nodes, { id: 'more:component:web#1', name: 'altri 132', kind: 'more', files: ['web/x.ts'], location: 'internal', group: 'component:web' }],
  };
  assert.equal(toggledGroup(withMore, SAMPLE_VIEW), 'component:web');
  assert.deepEqual(focusIdsFor([{ id: 'component:web', y: 0 }, { id: 'file:a', group: 'component:web', y: 60 }, { id: 'more:component:web#1', group: 'component:web', y: 900 }], 'component:web'), ['more:component:web#1', 'component:web']);
  assert.deepEqual(focusIdsFor([{ id: 'component:web', y: 0 }, { id: 'file:b', group: 'component:web', y: 200 }, { id: 'file:a', group: 'component:web', y: 60 }], 'component:web'), ['file:a', 'component:web']);
  assert.deepEqual(focusIdsFor([{ id: 'component:web', y: 0 }], 'component:web'), ['component:web']);
});

test('findNodeForFile resolves visible files directly, closed groups by member files, and respects meta.target', () => {
  assert.equal(findNodeForFile(SAMPLE_VIEW, 'web/checkout.tsx'), 'file:web/checkout.tsx');
  assert.equal(findNodeForFile(SAMPLE_VIEW, 'server/payments.ts'), 'component:server');
  assert.equal(findNodeForFile(SAMPLE_VIEW, 'unknown/file.ts'), null);
  const sub: View = { ...SAMPLE_VIEW, meta: { target: 'packages/shop' } };
  assert.equal(findNodeForFile(sub, 'packages/shop/server/routes.ts'), 'component:server');
  assert.equal(findNodeForFile(sub, 'other/server/routes.ts'), null);
});

test('flowOverlay builds distinct proved and uncertain flow lines and numbers every visible node', () => {
  const flow: FlowDetail = {
    flow: 'flow:pay',
    entry: 'file:web/checkout.tsx',
    complete: true,
    groups: [],
    to_prove: [],
    gaps: [],
    steps: [
      { n: 1, parent: null, source: 'file:web/checkout.tsx', target: 'file:web/api.ts', relation: { source: 's1', target: 's2', type: 'chiama', label: 'order' }, proof: [] },
      { n: 2, parent: 1, source: 'file:web/api.ts', target: 'component:server', relation: { source: 's2', target: 's3', type: 'chiama' }, proof: [] },
      { n: 3, parent: 2, source: 'component:server', target: 'component:server', relation: { source: 's3', target: 's4', type: 'chiama' }, proof: [] },
      { n: 4, parent: 3, source: 'component:server', target: 'external:stripe', relation: { source: 's4', target: 'external:stripe', type: 'usa', conflict: true }, proof: [] },
    ],
  };
  const ids = new Set(SAMPLE_VIEW.nodes.map(n => n.id));
  const overlay = flowOverlay(flow, ids);
  assert.equal(overlay.edges.length, 3);  // self-loop skipped
  assert.deepEqual(overlay.edges[0].labels, ['order']);
  assert.equal(overlay.edges[2].uncertain, true);
  assert.deepEqual(Object.fromEntries(overlay.steps), {
    'file:web/checkout.tsx': [1],
    'file:web/api.ts': [1, 2],
    'component:server': [2, 3, 4],
    'external:stripe': [4],
  });
  // Empty steps still numbers the entry node as 1.
  const empty = flowOverlay({ ...flow, steps: [] }, ids);
  assert.deepEqual(Object.fromEntries(empty.steps), { 'file:web/checkout.tsx': [1] });
});

test('view and flow URL builders target /api/view and /api/flow with sorted open ids and never /data/visual.json', () => {
  assert.equal(viewUrl('', []), './api/view');
  assert.equal(viewUrl('demo', ['b', 'a']), './api/view?run=demo&open=%5B%22a%22%2C%22b%22%5D');
  assert.equal(flowListUrl('demo'), './api/flow?run=demo');
  assert.equal(flowListUrl(''), './api/flow');
  assert.equal(flowDetailUrl('demo', 'flow:pay', ['b', 'a']), './api/flow?run=demo&id=flow%3Apay&open=%5B%22a%22%2C%22b%22%5D');
});

test('flow steps and their visible graph have identical projection parameters', () => {
  const graph = viewUrl('run', ['b', 'a'], ['dati'], 'hide', 'admin');
  const flow = flowDetailUrl('run', 'f', ['a', 'b'], 'admin', ['dati'], 'hide');
  const query = (url: string) => Object.fromEntries(new URLSearchParams(url.split('?')[1]));
  assert.deepEqual(query(flow), { ...query(graph), id: 'f' });
});

test('project technologies combine declaration sites from nodes and open groups once', () => {
  const item = { mark: 'react', name: 'React', category: 'framework', evidence: [{ path: 'package.json', line: 2 }] };
  const more = { ...item, evidence: [...item.evidence, { path: 'web/package.json', line: 4 }] };
  assert.deepEqual(collectTechnologies({
    nodes: [{ ...SAMPLE_VIEW.nodes[0], projects: [item] }],
    open: [{ ...SAMPLE_VIEW.open[0], projects: [more] }],
  }), [more]);
  assert.equal(item.evidence.length, 1);
});
