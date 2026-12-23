import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  cycleStepsPrefix, flowEdgeIds, flowPathProjection, groupCrossings, shortEnd, stepMetaText, stepRows, stepsForEdge, toProveLines,
} from '../src/flow-steps.ts';
import type { FlowDetail } from '../src/projection.ts';

const SAMPLE_FLOW: FlowDetail = {
  flow: 'flow:checkout',
  entry: 'group:web',
  complete: true,
  steps: [
    {
      n: 1, parent: null, source: 'group:web', target: 'group:pay',
      edge: 'e:web->pay',
      relation: { source: 'symbol:web/ui.ts::buy', target: 'symbol:pay/a.py::charge', type: 'chiama', origin: 'diretto', site: 'web/ui.ts:12' },
      proof: [{ path: 'web/ui.ts', line: 12 }],
    },
    {
      n: 2, parent: 1, source: 'group:web', target: 'group:pay',
      edge: 'e:web->pay observed',
      condition: 'CARD_ENABLED',
      profile: 'prod',
      relation: { source: 'symbol:web/ui.ts::buy', target: 'symbol:pay/a.py::charge', type: 'chiama', origin: 'osservato', site: 'web/ui.ts:19' },
      proof: [{ path: 'web/ui.ts', line: 19 }, { path: 'config/prod.env', line: 3 }],
    },
    {
      n: 3, parent: 2, source: 'group:web', target: 'group:pay',
      edge: 'e:web->pay',
      relation: { source: 'symbol:web/retry.ts::retry', target: 'symbol:pay/a.py::charge', type: 'chiama', origin: 'diretto', site: 'web/retry.ts:7' },
      proof: [{ path: 'web/retry.ts', line: 7 }],
    },
    {
      n: 4, parent: 3, source: 'group:pay', target: 'group:pay',
      edge: null,
      edge_reason: 'interno al gruppo chiuso',
      relation: { source: 'symbol:pay/a.py::charge', target: 'symbol:pay/b.py::record', type: 'chiama', origin: 'diretto', site: 'pay/a.py:21' },
      proof: [{ path: 'pay/a.py', line: 21 }],
    },
  ],
  groups: [
    {
      id: 'group:pay', name: 'Pagamenti',
      entries: [{ step: 1, end: 'symbol:pay/a.py::charge' }],
      exits: [{ step: 4, end: 'symbol:pay/b.py::record' }],
    },
  ],
  to_prove: [
    {
      group: 'group:pay', from: 'group:web', to: 'store:db',
      enters: ['symbol:pay/a.py::charge'], leaves: ['symbol:pay/b.py::record'],
      reason: 'nessun arco interno collega entrata e uscita',
    },
  ],
  gaps: [],
};

test('shortEnd formats symbol and file refs and leaves other ids unchanged', () => {
  assert.equal(shortEnd('symbol:pay/a.py::charge'), 'a.py · charge');
  assert.equal(shortEnd('file:pay/api.ts'), 'api.ts');
  assert.equal(shortEnd('group:pay'), 'group:pay');
});

test('stepRows preserves proofs, omits absent condition/profile, and exposes edgeReason only when edge is null', () => {
  const rows = stepRows(SAMPLE_FLOW);
  assert.equal(rows.length, 4);
  assert.deepEqual([rows[0].edge, rows[0].edgeReason, rows[0].condition, rows[0].profile], ['e:web->pay', null, null, null]);
  assert.equal(stepMetaText(rows[0]), 'web/ui.ts:12 · diretto');
  assert.deepEqual([rows[1].edge, rows[1].condition, rows[1].profile, rows[1].proofs], [
    'e:web->pay observed', 'CARD_ENABLED', 'prod', ['web/ui.ts:19', 'config/prod.env:3'],
  ]);
  assert.deepEqual([rows[3].edge, rows[3].edgeReason], [null, 'interno al gruppo chiuso']);
});

test('a captured request establishes sending even on a complete trace, with conflict taking priority', () => {
  const flow = structuredClone(SAMPLE_FLOW);
  const relation = flow.steps[0].relation;
  relation.grades = ['confirmed', 'observed'];
  relation.route = ['shop', 'POST', '/checkout'];
  assert.match(stepRows(flow)[0].proofNote ?? '', /richiesta inviata/);
  relation.conflict = true;
  assert.match(stepRows(flow)[0].proofNote ?? '', /conflitto/);
  assert.doesNotMatch(stepRows(flow)[0].proofNote ?? '', /richiesta inviata/);
});

test('bidirectional step <-> edge helpers keep parallel edges distinct and group cycle steps', () => {
  assert.deepEqual([...flowEdgeIds(SAMPLE_FLOW)], ['e:web->pay', 'e:web->pay observed']);
  assert.equal(cycleStepsPrefix([1, 3]), 'passi 1, 3');
  assert.equal(cycleStepsPrefix([2]), null);
  assert.deepEqual([...stepsForEdge(SAMPLE_FLOW, 'e:web->pay')], [1, 3]);
  assert.deepEqual([...stepsForEdge(SAMPLE_FLOW, 'e:web->pay observed')], [2]);
  assert.deepEqual([...stepsForEdge(SAMPLE_FLOW, null)], []);
});

test('groupCrossings and toProveLines format closed-group boundaries and unproved paths', () => {
  const crossings = groupCrossings(SAMPLE_FLOW);
  assert.deepEqual(crossings.map(item => item.text), [
    'entra in Pagamenti da a.py · charge (passo 1)',
    'esce da Pagamenti da b.py · record (passo 4)',
  ]);
  const names: Record<string, string> = { 'group:web': 'Web', 'store:db': 'DB Ordini' };
  assert.deepEqual(toProveLines(SAMPLE_FLOW, id => names[id] ?? id), [
    'da dimostrare: nessun arco dentro Pagamenti lega a.py · charge a b.py · record (Web → DB Ordini)',
  ]);
});

test('flowPathProjection marks resolved view edges directly, skips explicit unmatched edges, and keeps legacy fallback', () => {
  const visible = new Set(['group:web', 'group:pay']);
  const viewEdges = new Set(['e:web->pay', 'e:web->pay observed']);
  const resolved = flowPathProjection(SAMPLE_FLOW, visible, viewEdges);
  assert.deepEqual([...resolved.pathEdgeIds], ['e:web->pay', 'e:web->pay observed']);
  assert.deepEqual(resolved.stepNumbersByEdge.get('e:web->pay'), [1, 3]);
  assert.equal(resolved.fallbackEdges.length, 0);
  assert.deepEqual(Object.fromEntries(resolved.steps), {
    'group:web': [1, 2, 3],
    'group:pay': [1, 2, 3, 4],
  });

  // Explicit `edge: null` with `edge_reason` across distinct nodes creates no synthetic fallback arrow.
  const unmatched: FlowDetail = {
    ...SAMPLE_FLOW,
    steps: [{
      n: 1, parent: null, source: 'group:web', target: 'group:pay',
      edge: null, edge_reason: 'nessuna freccia nella vista tra questi estremi',
      relation: { source: 'a', target: 'b', type: 'chiama' }, proof: [],
    }],
  };
  const noFallback = flowPathProjection(unmatched, visible, new Set());
  assert.equal(noFallback.fallbackEdges.length, 0);
  assert.deepEqual(Object.fromEntries(noFallback.steps), { 'group:web': [1], 'group:pay': [1] });

  // Legacy payload without `edge` property synthesizes an overlay arrow.
  const legacy: FlowDetail = {
    ...SAMPLE_FLOW,
    steps: [{
      n: 1, parent: null, source: 'group:web', target: 'group:pay',
      relation: { source: 'a', target: 'b', type: 'chiama', label: 'ordine' }, proof: [],
    }],
  };
  const fallback = flowPathProjection(legacy, visible, new Set());
  assert.equal(fallback.fallbackEdges.length, 1);
  assert.equal(fallback.fallbackEdges[0].id, 'flow:group:web->group:pay');
});

test('a step says what follows it only where the source was read', () => {
  const flow = structuredClone(SAMPLE_FLOW);
  flow.steps[0].next = [
    { to: 2, when: 'the card is accepted', site: 'pay/a.py:30' }, { to: 3, else: true, site: 'pay/a.py:30' },
    { to: 4, when: null, gap: 'who decides', site: 'pay/a.py:32' }, { to: 4, site: 'pay/a.py:40' },
  ];
  flow.steps[1].next = [];
  flow.steps[1].parent = 1;
  const rows = stepRows(flow);
  assert.deepEqual(rows[0].followers.map(item => item.text), [
    'se the card is accepted → passo 2', 'altrimenti → passo 3', 'condizione da verificare → passo 4', 'poi → passo 4',
  ]);
  assert.deepEqual(rows[0].followers.map(item => item.proof), [
    'pay/a.py:30', 'pay/a.py:30', 'pay/a.py:32 · who decides', 'pay/a.py:40',
  ]);
  assert.deepEqual(rows.map(row => row.path), [null, 'fine del percorso', 'successione da verificare', 'successione da verificare']);
});

test('the starts are named once every step says what follows it', () => {
  const flow = structuredClone(SAMPLE_FLOW);
  flow.steps.forEach((step, index) => { step.next = []; step.parent = index === 1 ? 1 : null; });
  flow.steps[0].next = [{ to: 2, site: 'web/ui.ts:12' }];
  assert.deepEqual(stepRows(flow).map(row => row.path), [
    'inizio', 'fine del percorso', 'inizio · fine del percorso', 'inizio · fine del percorso',
  ]);
});

test('a flow with no declared succession says nothing about it', () => {
  assert.ok(stepRows(SAMPLE_FLOW).every(row => !row.declared && row.path === null && row.followers.length === 0));
});
