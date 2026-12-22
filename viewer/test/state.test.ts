import { test } from 'node:test';
import assert from 'node:assert/strict';
import type { FlowSummary, View } from '../src/projection.ts';
import { initialState, reduce, shownDetails } from '../src/state.ts';
import type { Action } from '../src/state.ts';

const VIEW: View = {
  grouping: 'modules',
  files: 4,
  levels: ['codice', 'fisico'],
  unassigned: { count: 0 },
  meta: { project_root: 'shop', run_id: 'fixture' },
  open: [
    { id: 'component:web', name: 'web', kind: 'component', species: 'modulo', parent: null },
    { id: 'file:web/checkout.tsx', name: 'checkout.tsx', kind: 'file', species: 'file', parent: 'component:web' },
  ],
  nodes: [
    { id: 'symbol:web/checkout.tsx::pay', name: 'pay', kind: 'symbol', species: 'simbolo', files: ['web/checkout.tsx'], location: 'internal', group: 'file:web/checkout.tsx' },
    { id: 'file:web/api.ts', name: 'api.ts', kind: 'file', species: 'file', files: ['web/api.ts'], location: 'internal', group: 'component:web' },
    { id: 'component:server', name: 'server', kind: 'component', species: 'modulo', files: ['server/routes.ts'], location: 'internal', group: null },
  ],
  edges: [],
};

const FLOWS: FlowSummary[] = [
  { ref: 'flow:pay', name: 'pay', entry: 'symbol:web/checkout.tsx::pay', entry_kind: 'azione', complete: true, steps: 4 },
];

const after = (...actions: Action[]) => actions.reduce(reduce, initialState());

test('toggleGroup opens and closes in place, closing nested open groups and lifting selection to the closed group', () => {
  let state = after({ type: 'toggleGroup', id: 'component:web' }, { type: 'toggleGroup', id: 'file:web/checkout.tsx' });
  assert.deepEqual(state.open, ['component:web', 'file:web/checkout.tsx']);
  // Selecting a symbol inside an open file, then closing the file selects the file that now stands for it.
  state = reduce(state, { type: 'select', id: 'symbol:web/checkout.tsx::pay' });
  const fileClosed = reduce(state, { type: 'toggleGroup', id: 'file:web/checkout.tsx', view: VIEW });
  assert.deepEqual([fileClosed.open, fileClosed.selected], [['component:web'], 'file:web/checkout.tsx']);
  // Closing the outer module also removes its open child file and lifts selection to the outer module.
  const webClosed = reduce(state, { type: 'toggleGroup', id: 'component:web', view: VIEW });
  assert.deepEqual([webClosed.open, webClosed.selected], [[], 'component:web']);
  // Opening a more: block keeps it in open, and closing the parent group or dropOpen clears its blocks too.
  const withBlocks = after(
    { type: 'toggleGroup', id: 'component:web' },
    { type: 'toggleGroup', id: 'more:component:web#1' },
    { type: 'toggleGroup', id: 'file:web/checkout.tsx' },
    { type: 'toggleGroup', id: 'more:file:web/checkout.tsx#1' },
    { type: 'toggleGroup', id: 'component:server' },
  );
  assert.deepEqual(reduce(withBlocks, { type: 'toggleGroup', id: 'component:web', view: VIEW }).open, ['component:server']);
  assert.deepEqual(reduce(withBlocks, { type: 'dropOpen', id: 'component:web' }).open, ['file:web/checkout.tsx', 'more:file:web/checkout.tsx#1', 'component:server']);
  assert.deepEqual(reduce(state, { type: 'closeGroups' }).open, []);
});

test('filter, resetFilters, dropOpen and reset change only their own state', () => {
  let state = after({ type: 'filter', text: 'pay' }, { type: 'toggleGroup', id: 'component:web' }, { type: 'flow', ref: 'flow:pay' });
  assert.deepEqual([state.filter, state.open, state.flow], ['pay', ['component:web'], 'flow:pay']);
  state = reduce(state, { type: 'resetFilters' });
  assert.equal(state.filter, '');
  state = reduce(state, { type: 'dropOpen', id: 'component:web', reason: 'non apribile' });
  assert.deepEqual([state.open, state.warning], [[], 'non apribile']);
  assert.deepEqual(reduce(state, { type: 'reset' }), initialState());
});

test('a part of a graph too large to lay out is drawn around what the person chooses, opens or closes, until the filters are cleared', () => {
  const around = (...actions: Action[]) => after(...actions).around;
  assert.equal(around({ type: 'select', id: 'a' }, { type: 'toggleGroup', id: 'b' }), null);  // the whole graph, until a part is asked for
  assert.deepEqual(around({ type: 'part' }), []);
  assert.deepEqual(around({ type: 'toggleGroup', id: 'b' }, { type: 'part' }), ['b']);
  assert.deepEqual(around({ type: 'toggleGroup', id: 'b' }, { type: 'toggleGroup', id: 'more:b#1' }, { type: 'part' }), ['b', 'more:b#1']);
  assert.deepEqual(around({ type: 'toggleGroup', id: 'b' }, { type: 'select', id: 'a' }, { type: 'part' }), ['a']);
  assert.deepEqual(around({ type: 'part' }, { type: 'select', id: 'a' }, { type: 'select', id: null }), ['a']);  // letting go of a thing moves nothing
  assert.deepEqual(around({ type: 'part' }, { type: 'toggleGroup', id: 'b' }), ['b']);
  assert.deepEqual(around({ type: 'part' }, { type: 'toggleGroup', id: 'b' }, { type: 'select', id: 'a' }, { type: 'toggleGroup', id: 'b', view: VIEW }), ['b']);
  assert.deepEqual(around({ type: 'select', id: 'a' }, { type: 'part' }, { type: 'closeGroups' }), ['a']);
  for (const last of ['resetFilters', 'reset'] as const) assert.equal(around({ type: 'select', id: 'a' }, { type: 'part' }, { type: last }), null);
  const chosen = after({ type: 'toggleGroup', id: 'b' }, { type: 'select', id: 'a' });
  assert.deepEqual(reduce(chosen, { type: 'part' }), { ...chosen, around: ['a'] });  // the choice and the groups stay
});

test('the part keeps the relation chosen: it starts from its ends, then from the group opened last', () => {
  const view: View = { ...VIEW, edges: [{ id: 'x', source: 'c', target: 'd', counts: {}, evidence: [] }, { source: 'a', target: 'b', counts: {}, evidence: [] }] };
  const part = (...actions: Action[]) => after(...actions, { type: 'part', view }).around;
  assert.deepEqual(part({ type: 'selectEdge', id: 'x' }), ['c', 'd']);
  assert.deepEqual(part({ type: 'selectEdge', id: 'a->b#1' }, { type: 'toggleGroup', id: 'g' }), ['a', 'b', 'g']);  // an arrow without an id has its place's
  assert.deepEqual(part({ type: 'selectEdge', id: 'x' }, { type: 'select', id: 'g' }), ['g']);
  assert.deepEqual(part({ type: 'selectEdge', id: 'gone' }), []);
});

test('the inspector shows the chosen element first, then the flow or the project, whichever was asked last', () => {
  assert.equal(shownDetails(initialState()), null);
  assert.equal(shownDetails(after({ type: 'flow', ref: 'flow:pay' })), 'flow');
  assert.equal(shownDetails(after({ type: 'flow', ref: 'flow:pay' }, { type: 'select', id: 'component:server' })), 'node');
  assert.equal(shownDetails(after({ type: 'flow', ref: 'flow:pay' }, { type: 'info' })), 'project');
  assert.equal(shownDetails(after({ type: 'info' }, { type: 'flow', ref: 'flow:pay' })), 'flow');
  assert.equal(shownDetails(after({ type: 'select', id: 'component:server' }, { type: 'info' })), 'project');
});

test('closing the inspector leaves the flow chosen; clearing the flow closes only its panel', () => {
  const closed = after({ type: 'flow', ref: 'flow:pay' }, { type: 'select', id: 'component:server' }, { type: 'close' });
  assert.deepEqual([shownDetails(closed), closed.flow, closed.selected], [null, 'flow:pay', null]);
  assert.equal(shownDetails(reduce(closed, { type: 'flow', ref: 'flow:pay' })), 'flow');
  const whole = after({ type: 'flow', ref: 'flow:pay' }, { type: 'flow', ref: null });
  assert.deepEqual([shownDetails(whole), whole.flow], [null, null]);
  assert.equal(shownDetails(after({ type: 'flow', ref: 'flow:pay' }, { type: 'info' }, { type: 'flow', ref: null })), 'project');
});

test('the project does not come back when a chosen element is deselected, while a flow does', () => {
  assert.equal(shownDetails(after({ type: 'info' }, { type: 'select', id: 'component:server' }, { type: 'select', id: null })), null);
  assert.equal(shownDetails(after({ type: 'flow', ref: 'flow:pay' }, { type: 'select', id: 'component:server' }, { type: 'select', id: null })), 'flow');
});

test('syncView drops vanished selection with warning on refresh, and syncFlows drops vanished flows', () => {
  const smaller: View = { ...VIEW, nodes: VIEW.nodes.filter(n => n.id !== 'component:server') };
  const refreshed = reduce(after({ type: 'select', id: 'component:server' }), { type: 'syncView', view: smaller, refresh: true });
  assert.equal(refreshed.selected, null);
  assert.match(refreshed.warning ?? '', /component:server/);
  const noFlows = reduce(after({ type: 'flow', ref: 'flow:pay' }), { type: 'syncFlows', flows: [] });
  assert.deepEqual([noFlows.flow, shownDetails(noFlows)], [null, null]);
  const keptFlow = reduce(after({ type: 'flow', ref: 'flow:pay' }), { type: 'syncFlows', flows: FLOWS });
  assert.equal(keptFlow.flow, 'flow:pay');
});

test('nature filter and edge selection keep mutual exclusion and survive run reset', () => {
  let state = after({ type: 'toggleNature', nature: 'fisico' }, { type: 'toggleNature', nature: 'dati' }, { type: 'natureMode', mode: 'hide' });
  assert.deepEqual([state.natures, state.natureMode], [['dati', 'fisico'], 'hide']);
  // Switching run keeps saved nature preferences while clearing open groups and selection.
  state = reduce(reduce(state, { type: 'compact', compact: true }), { type: 'toggleGroup', id: 'component:web' });
  state = reduce(state, { type: 'reset' });
  assert.deepEqual([state.open, state.natures, state.natureMode, state.compact], [[], ['dati', 'fisico'], 'hide', true]);
  // Edge selection opens edge details and clears node selection (and vice versa).
  state = reduce(state, { type: 'select', id: 'component:server' });
  state = reduce(state, { type: 'selectEdge', id: 'e:via' });
  assert.deepEqual([state.selected, state.selectedEdge, shownDetails(state)], [null, 'e:via', 'edge']);
  state = reduce(state, { type: 'select', id: 'component:server' });
  assert.deepEqual([state.selected, state.selectedEdge, shownDetails(state)], ['component:server', null, 'node']);
  // Resetting filters clears both search text and active natures.
  state = reduce(reduce(state, { type: 'filter', text: 'db' }), { type: 'resetFilters' });
  assert.deepEqual([state.filter, state.natures], ['', []]);
});

test('selectEdge with keepFlow keeps the flow inspector open while highlighting the edge', () => {
  let state = after({ type: 'flow', ref: 'flow:pay' }, { type: 'selectEdge', id: 'e:web->server', keepFlow: true });
  assert.deepEqual([state.selectedEdge, state.edgeInFlow, shownDetails(state)], ['e:web->server', true, 'flow']);
  // Selecting a non-flow edge opens edge details instead.
  state = reduce(state, { type: 'selectEdge', id: 'e:web->gw' });
  assert.deepEqual([state.selectedEdge, state.edgeInFlow, shownDetails(state)], ['e:web->gw', false, 'edge']);
  // Switching to another flow clears the edge; returning to the whole map clears flow edge selection.
  state = reduce(reduce(state, { type: 'selectEdge', id: 'e:web->server', keepFlow: true }), { type: 'flow', ref: 'flow:other' });
  assert.deepEqual([state.flow, state.selectedEdge, state.edgeInFlow], ['flow:other', null, false]);
  state = reduce(reduce(state, { type: 'selectEdge', id: 'e:other', keepFlow: true }), { type: 'flow', ref: null });
  assert.deepEqual([state.flow, state.selectedEdge, state.edgeInFlow, shownDetails(state)], [null, null, false, null]);
});

test('selecting a flow edge keeps the flow inspector open while a non-flow edge opens Relazione', () => {
  let state = after({ type: 'flow', ref: 'flow:pay' }, { type: 'selectEdge', id: 'e:web->server', keepFlow: true });
  assert.deepEqual([state.selectedEdge, state.edgeInFlow, shownDetails(state)], ['e:web->server', true, 'flow']);
  // Selecting an edge outside the flow opens Relazione instead.
  state = reduce(state, { type: 'selectEdge', id: 'e:other' });
  assert.deepEqual([state.selectedEdge, state.edgeInFlow, shownDetails(state)], ['e:other', false, 'edge']);
  // Selecting a flow edge again re-opens the flow inspector; clearing the flow drops the flow-scoped edge selection.
  state = reduce(state, { type: 'selectEdge', id: 'e:web->server', keepFlow: true });
  assert.equal(shownDetails(state), 'flow');
  state = reduce(state, { type: 'flow', ref: null });
  assert.deepEqual([state.flow, state.selectedEdge, state.edgeInFlow, shownDetails(state)], [null, null, false, null]);
});

test('returning to the same flow releases an unrelated edge selection', () => {
  const flow = { type: 'flow', ref: 'flow:pay' } as const;
  const state = after(flow, { type: 'selectEdge', id: 'x' }, flow);
  assert.equal(state.selectedEdge, null);
  assert.equal(shownDetails(state), 'flow');
  assert.equal(after(flow, { type: 'selectEdge', id: 'x', keepFlow: true }, flow).selectedEdge, 'x');
});
