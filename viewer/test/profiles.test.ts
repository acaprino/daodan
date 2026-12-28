import { test } from 'node:test';
import assert from 'node:assert/strict';
import { filtersOn, graphKey, graphQuery, relationWords, shownProfile } from '../app/graph.ts';
import { layoutKeyOf as appLayoutKeyOf, sceneOf as appSceneOf } from '../app/scene.ts';
import { DEFAULTS, readKept, STORAGE } from '../app/storage.ts';
import { flowDetailUrl, flowListUrl, viewUrl } from '../src/model.ts';
import {
  ALL_PROFILES, divergenceRows, divergenceSummary, divergingNodeIds, edgeProfileLabel, normalizeProfile, profileOptions, profileParam, reconcileProfile,
} from '../src/profiles.ts';
import type { FlowDetail, View } from '../src/projection.ts';
import { layoutKeyOf as mapLayoutKeyOf, sceneOf as mapSceneOf } from '../src/scene.ts';
import { initialState, reduce } from '../src/state.ts';
import { proofLabel } from '../src/words.ts';

const BANK_FLOW: FlowDetail = {
  flow: 'flow:pay-contact',
  entry: 'component:frontend',
  complete: true,
  groups: [],
  to_prove: [],
  gaps: [],
  variants: [
    { name: 'kubernetes-manifests', profile: 'kubernetes-manifests' },
    { name: 'ledgermonolith', profile: 'ledgermonolith' },
  ],
  divergences: [{
    node: 'symbol:ledgerwriter/pay.java::send',
    shown_node: 'component:ledgerwriter',
    site: 'src/ledgerwriter/pay.java:42',
    branches: [
      {
        profile: 'kubernetes-manifests',
        target: 'component:balancereader',
        shown_target: 'component:balancereader',
        code_site: 'src/ledgerwriter/pay.java:42',
        config_site: 'kubernetes-manifests/config.yaml:28',
        condition: 'BALANCES_API_ADDR=balancereader:8080',
        grade: 'declared',
      },
      {
        profile: 'ledgermonolith',
        target: 'component:ledgermonolith',
        shown_target: 'component:ledgermonolith',
        code_site: 'src/ledgerwriter/pay.java:42',
        config_site: 'src/ledgermonolith/config.yaml:31',
        condition: 'BALANCES_API_ADDR=ledgermonolith:8080',
        grade: 'declared',
      },
    ],
  }],
  steps: [
    {
      n: 1, parent: null, source: 'component:ledgerwriter', target: 'component:balancereader',
      edge: 'component:ledgerwriter->component:balancereader declared @kubernetes-manifests',
      profile: 'kubernetes-manifests', condition: 'BALANCES_API_ADDR=balancereader:8080',
      relation: { source: 's1', target: 's2', type: 'chiama', origin: 'dichiarato', confidence: 'declared' },
      proof: [{ path: 'src/ledgerwriter/pay.java', line: 42 }, { path: 'kubernetes-manifests/config.yaml', line: 28 }],
    },
    {
      n: 2, parent: null, source: 'component:ledgerwriter', target: 'component:ledgermonolith',
      edge: 'component:ledgerwriter->component:ledgermonolith declared @ledgermonolith',
      profile: 'ledgermonolith', condition: 'BALANCES_API_ADDR=ledgermonolith:8080',
      relation: { source: 's1', target: 's3', type: 'chiama', origin: 'dichiarato', confidence: 'declared' },
      proof: [{ path: 'src/ledgerwriter/pay.java', line: 42 }, { path: 'src/ledgermonolith/config.yaml', line: 31 }],
    },
  ],
};

test('profile helpers normalize, reconcile, format options, params, edge labels and declared grade', () => {
  assert.deepEqual([normalizeProfile(''), normalizeProfile('  '), normalizeProfile(null), normalizeProfile(' k8s ')], [null, null, null, 'k8s']);
  assert.equal(reconcileProfile('k8s', ['k8s', 'mono']), 'k8s');
  assert.equal(reconcileProfile('gone', ['k8s', 'mono']), null);
  assert.equal(reconcileProfile('k8s', []), null);
  assert.equal(reconcileProfile(null, ['k8s']), null);
  assert.deepEqual(profileOptions(['k8s', 'mono']), [
    { value: ALL_PROFILES, label: 'Tutti i profili' },
    { value: 'k8s', label: 'k8s' },
    { value: 'mono', label: 'mono' },
  ]);
  assert.deepEqual([profileParam(null), profileParam('k8s')], [{}, { profile: 'k8s' }]);
  assert.equal(edgeProfileLabel({ profile: 'k8s', condition: 'ADDR=balancereader' }), 'profilo k8s · se ADDR=balancereader');
  assert.equal(edgeProfileLabel({}), '');
  assert.equal(proofLabel('declared'), 'dichiarata');
  assert.match(proofLabel('confirmed', false, ['analysis', 'run']), /osservazioni in esecuzione/);
  assert.match(proofLabel('confirmed', false, ['model']), /regola proposta da IA/);
  assert.equal(proofLabel('inferred', false, ['model']), 'proposta dell’IA');
  assert.equal(proofLabel('confirmed', false, ['analysis']), '');
  assert.deepEqual([divergenceSummary(undefined), divergenceSummary(0), divergenceSummary(1), divergenceSummary(2)], [null, null, '1 divergenza', '2 divergenze']);
});

test('divergenceRows extracts Bank of Anthos profile branches with config sites, code sites and declared grade', () => {
  const names: Record<string, string> = {
    'component:ledgerwriter': 'Ledgerwriter',
    'component:balancereader': 'Balancereader',
    'component:ledgermonolith': 'Ledgermonolith',
  };
  const rows = divergenceRows(BANK_FLOW, id => names[id] ?? id);
  assert.equal(rows.length, 1);
  assert.equal(rows[0].nodeLabel, 'Ledgerwriter');
  assert.equal(rows[0].codeSite, 'src/ledgerwriter/pay.java:42');
  assert.deepEqual(rows[0].branches.map(b => [b.profile, b.targetLabel, b.configSite, b.gradeLabel]), [
    ['kubernetes-manifests', 'Balancereader', 'kubernetes-manifests/config.yaml:28', 'dichiarata'],
    ['ledgermonolith', 'Ledgermonolith', 'src/ledgermonolith/config.yaml:31', 'dichiarata'],
  ]);
  assert.deepEqual([...divergingNodeIds(BANK_FLOW)], ['component:ledgerwriter']);
  assert.deepEqual(divergenceRows(null, id => id), []);
});

test('map URLs, state reducer and view reconciliation handle profile selection cleanly', () => {
  assert.equal(viewUrl('r1', [], [], 'highlight', 'k8s'), './api/view?run=r1&profile=k8s');
  assert.equal(flowListUrl('r1', 'k8s'), './api/flow?run=r1&profile=k8s');
  assert.equal(flowDetailUrl('r1', 'flow:pay', ['a'], 'k8s'), './api/flow?run=r1&id=flow%3Apay&open=%5B%22a%22%5D&profile=k8s');

  let state = initialState();
  assert.equal(state.profile, null);
  state = reduce(state, { type: 'profile', profile: 'k8s' });
  assert.equal(state.profile, 'k8s');
  const viewWithProfiles: View = { grouping: 'modules', nodes: [], open: [], edges: [], files: 0, profiles: ['k8s', 'mono'], unassigned: { count: 0 } };
  assert.equal(reduce(state, { type: 'syncView', view: viewWithProfiles }).profile, 'k8s');
  assert.equal(reduce(state, { type: 'syncView', view: { ...viewWithProfiles, profiles: ['mono'] } }).profile, null);
  assert.equal(reduce(state, { type: 'resetFilters' }).profile, null);
  assert.equal(reduce(state, { type: 'reset' }).profile, null);
});

test('App query, cache key, filtersOn, relationWords and storage support graphProfile', () => {
  const onGraph = { ...DEFAULTS, screen: 'graph' as const, graphProfile: 'ledgermonolith' };
  assert.equal(shownProfile(onGraph), 'ledgermonolith');
  assert.equal(shownProfile({ ...onGraph, screen: 'analysis' }), null);
  assert.equal(graphQuery(onGraph).get('profile'), 'ledgermonolith');
  assert.notEqual(graphKey('r1', onGraph), graphKey('r1', { ...onGraph, graphProfile: null }));
  assert.equal(filtersOn(onGraph), true);
  assert.equal(relationWords({ counts: { calls: 1 }, status: 'declared', profile: 'ledgermonolith' }), 'profilo ledgermonolith · 1 chiamata · dichiarata');
  const loaded = readKept(() => ({ getItem: (k: string) => (k === STORAGE ? JSON.stringify({ graphProfile: ' k8s ' }) : null), setItem: () => {} }) as unknown as Storage);
  assert.equal(loaded.kept.graphProfile, 'k8s');
});

test('Map and App scenes mark diverging nodes, always label profile edges, and distinguish profile layout keys', () => {
  const nodes = [
    { id: 'component:ledgerwriter', name: 'Ledgerwriter', kind: 'component', species: 'modulo', files: ['a.java'], location: 'internal', status: 'confirmed', group: null },
    { id: 'component:balancereader', name: 'Balancereader', kind: 'component', species: 'modulo', files: ['b.java'], location: 'internal', status: 'confirmed', group: null },
    { id: 'component:ledgermonolith', name: 'Ledgermonolith', kind: 'component', species: 'modulo', files: ['c.java'], location: 'internal', status: 'confirmed', group: null },
  ];
  const edges = [
    { id: 'component:ledgerwriter->component:balancereader declared @kubernetes-manifests', source: 'component:ledgerwriter', target: 'component:balancereader', counts: { calls: 1 }, status: 'declared', profile: 'kubernetes-manifests', evidence: [] },
    { id: 'component:ledgerwriter->component:ledgermonolith declared @ledgermonolith', source: 'component:ledgerwriter', target: 'component:ledgermonolith', counts: { calls: 1 }, status: 'declared', profile: 'ledgermonolith', evidence: [] },
  ];
  const layout = {
    nodes: Object.fromEntries(nodes.map((n, i) => [n.id, { x: i * 300, y: 0, width: 256, height: 64 }])),
    edges: Object.fromEntries(edges.map(e => [e.id, [{ x: 0, y: 0 }, { x: 300, y: 0 }]])),
  };

  const mapScene = mapSceneOf({ nodes, open: [], edges, direction: 'right', flow: BANK_FLOW }, layout);
  const writerMap = mapScene.nodes.find(n => n.id === 'component:ledgerwriter')!;
  assert.match(writerMap.detail ?? '', /divergenza tra profili/);
  assert.equal(mapScene.edges[0].labelShown, 'always');
  assert.match(mapScene.edges[0].label ?? '', /profilo kubernetes-manifests[\s\S]*dichiarata/);
  const mapCompact = mapSceneOf({ nodes, open: [], edges, direction: 'right', flow: BANK_FLOW, compact: true }, layout);
  assert.equal(mapCompact.nodes.find(n => n.id === 'component:ledgerwriter')?.detail, undefined);
  assert.notEqual(
    mapLayoutKeyOf({ nodes, open: [], edges: [edges[0]], direction: 'right' }),
    mapLayoutKeyOf({ nodes, open: [], edges: [edges[1]], direction: 'right' }),
  );

  const appScene = appSceneOf({ nodes, open: [], edges, flow: BANK_FLOW }, () => undefined, layout);
  assert.match(appScene.nodes.find(n => n.id === 'component:ledgerwriter')?.detail ?? '', /divergenza tra profili/);
  assert.equal(appScene.edges[0].labelShown, 'always');
  assert.match(appScene.edges[0].label ?? '', /profilo kubernetes-manifests[\s\S]*dichiarata/);
  assert.notEqual(
    appLayoutKeyOf({ nodes, open: [], edges: [{ ...edges[0], target: 'component:balancereader' }] }),
    appLayoutKeyOf({ nodes, open: [], edges: [{ ...edges[1], target: 'component:balancereader' }] }),
  );
});
