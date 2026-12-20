import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { planGraphOf } from '../app/plan-graph.ts';
import type { Plan } from '../app/server.ts';
import type { Snapshot } from '../app/snapshot.ts';

const PLAN: Plan = JSON.parse(readFileSync(new URL('./plan.json', import.meta.url), 'utf8'));
const context = { repository: { owner: 'demo', name: 'shop' }, branch: 'main', commit: '1'.repeat(40), run_id: 'r1' };
const of = (plan: Plan | null, more: object = {}) => ({
  server: { context, job: { state: 'ready' }, run: { pass: { state: 'running', reason: null }, progress: null, plan, ...more } },
  serverError: '', events: [], graph: null,
}) as unknown as Snapshot;

test('no plan gives no graph, and an initial preview plan builds two clean parallel tracks', () => {
  assert.equal(planGraphOf(of(null)), null);
  const preview: Plan = {
    steps: PLAN.steps.map(step => ({ id: step.id, state: 'pending', executes: step.executes, stops: step.stops })),
    policy: PLAN.policy,
    actions: [
      { id: 'recognize_stack', step: 'recognize_stack', kind: 'recognize', target: {}, project_code: false, container: false, state: 'pending' },
      { id: 'find_modules', step: 'find_modules', kind: 'model', target: {}, project_code: true, container: true, state: 'pending' },
      { id: 'find_entry_points', step: 'find_entry_points', kind: 'entries', target: {}, project_code: true, container: true, state: 'pending' },
      { id: 'assemble_graph', step: 'assemble_graph', kind: 'assemble', target: {}, project_code: false, container: false, state: 'pending' },
    ],
    gaps: [PLAN.gaps[1]],
  };
  const g = planGraphOf(of(preview))!;
  assert.deepEqual(g.nodes.map(n => n.id), [
    'step:list_files', 'step:read_code', 'recognize_stack', 'find_modules', 'step:link_calls',
    'find_entry_points', 'step:run_and_observe', 'assemble_graph', 'step:check_dependencies',
  ]);
  assert.ok(g.nodes.every(n => n.state === undefined));
  const edgeIds = new Set(g.edges.map(e => e.id));
  for (const expected of [
    'step:list_files->step:read_code', 'step:list_files->recognize_stack',
    'recognize_stack->find_modules', 'find_modules->find_entry_points',
    'step:read_code->step:link_calls', 'step:link_calls->step:run_and_observe',
    'find_entry_points->assemble_graph', 'step:run_and_observe->assemble_graph', 'assemble_graph->step:check_dependencies',
  ]) assert.ok(edgeIds.has(expected), `missing ${expected}`);
  assert.deepEqual(g.legend.map(entry => entry.label), ['Dipendenza diretta', 'Ordine della pipeline']);
});

test('a live plan maps states, controls, needs edges, upstream blocks, fan-out gates and declared gaps', () => {
  const g = planGraphOf(of(PLAN))!;
  const node = (id: string) => g.nodes.find(item => item.id === id);
  const edge = (id: string) => g.edges.find(item => item.id === id);

  assert.equal(node('step:list_files')?.state, 'done');
  assert.equal(node('read_code:go')?.state, 'done');
  assert.equal(node('link_calls:scip-go')?.state, 'running');
  assert.equal(node('link_calls:scip-python')?.state, 'failed');
  assert.equal(node('find_modules:gradle')?.state, 'waiting');
  assert.equal(node('run_and_observe:pytest')?.state, undefined);
  assert.equal(node('assemble_graph')?.state, undefined);

  assert.deepEqual([node('find_modules:gradle')?.actionLabel, node('find_modules:gradle')?.actionIcon], ['Approva host', 'check']);
  assert.deepEqual([node('run_and_observe:pytest')?.actionLabel, node('run_and_observe:pytest')?.actionIcon], ['Comando', 'terminal']);
  assert.deepEqual([node('run_and_observe:app:web')?.actionLabel, node('run_and_observe:app:web')?.actionIcon], ['Comando', 'terminal']);
  assert.equal(node('read_code:go')?.actionLabel, undefined);

  // Explicit `needs` edges: the work runs along the line into the running step (`flow`), failed upstream marks downstream edge blocked.
  assert.deepEqual([edge('read_code:go->link_calls:scip-go')?.style, edge('read_code:go->link_calls:scip-go')?.tone, edge('read_code:go->link_calls:scip-go')?.flow], ['solid', 'default', true]);
  assert.deepEqual([edge('read_code:python->link_calls:scip-python')?.style, edge('read_code:python->link_calls:scip-python')?.tone, edge('read_code:python->link_calls:scip-python')?.flow], ['solid', 'default', undefined]);
  const blocked = edge('link_calls:scip-python->run_and_observe:pytest');
  assert.deepEqual([blocked?.style, blocked?.tone, blocked?.label], ['dashed', 'destructive', 'bloccato']);
  const pytestMeta = g.meta.get('run_and_observe:pytest');
  assert.equal(pytestMeta?.kind, 'action');
  assert.deepEqual(pytestMeta?.kind === 'action' ? pytestMeta.blockedBy : [], ['link_calls:scip-python']);

  // Multi-to-multi stage handoff routes through a step gate instead of M*N crossing edges.
  assert.ok(node('step:find_entry_points'));
  assert.ok(edge('find_modules:gradle->step:find_entry_points'));
  assert.ok(edge('find_modules:go->step:find_entry_points'));
  assert.ok(edge('step:find_entry_points->find_entry_points:noir'));
  assert.ok(edge('step:find_entry_points->find_entry_points:next'));
  assert.equal(edge('find_modules:gradle->find_entry_points:noir'), undefined);

  // Declared `no-observer` gap hangs off `link_calls:scip-go` while `scip-go` still merges into `assemble_graph`.
  assert.equal(node('gap:no-observer:go')?.dimmed, true);
  assert.deepEqual([edge('link_calls:scip-go->gap:no-observer:go')?.style, edge('link_calls:scip-go->gap:no-observer:go')?.tone], ['dotted', 'warning']);
  assert.ok(edge('link_calls:scip-go->assemble_graph'));

  assert.deepEqual(g.legend.map(entry => entry.label), [
    'Dipendenza diretta', 'Ordine della pipeline', 'In esecuzione', 'Bloccato a monte', 'Lacuna dichiarata',
  ]);
  assert.equal(g.legend.find(entry => entry.flow)?.count, g.edges.filter(line => line.flow).length);
});

test('live progress updates node detail without changing layoutKey when topology is unchanged', () => {
  const base = planGraphOf(of(PLAN))!;
  const withProgress = planGraphOf(of(PLAN, { progress: { step: 'link_calls', analyzer: 'scip-go', done: 2, total: 5 } }))!;
  const donePlan: Plan = {
    ...PLAN,
    actions: PLAN.actions.map(action => (action.id === 'link_calls:scip-go' ? { ...action, state: 'done' as const } : action)),
  };
  const finished = planGraphOf(of(donePlan))!;

  assert.equal(withProgress.nodes.find(n => n.id === 'link_calls:scip-go')?.detail, 'In corso · 2/5 · scip-go · 3 file');
  assert.equal(withProgress.layoutKey, base.layoutKey);
  assert.equal(finished.layoutKey, base.layoutKey);
});

test('no-analyzer gaps, left-out steps and partial or custom plans stay well-formed', () => {
  const withRuby: Plan = {
    ...PLAN,
    steps: PLAN.steps.map(step => (step.id === 'run_and_observe' ? { ...step, state: 'skipped' as const, cause: 'no command chosen' } : step)),
    actions: [
      ...PLAN.actions,
      { id: 'read_code:ruby', step: 'read_code', kind: 'read', target: { languages: ['ruby'], files: 2 }, project_code: false, container: false, state: 'done' },
    ],
    gaps: [...PLAN.gaps, { kind: 'no-analyzer', language: 'ruby', files: 2, detail: '2 ruby files have no analyzer' }],
  };
  const g = planGraphOf(of(withRuby))!;
  assert.equal(g.nodes.find(n => n.id === 'gap:no-analyzer:ruby')?.dimmed, true);
  assert.ok(g.edges.find(e => e.id === 'read_code:ruby->gap:no-analyzer:ruby' && e.style === 'dotted'));
  assert.equal(g.nodes.find(n => n.id === 'run_and_observe:pytest')?.dimmed, true);
  assert.equal(g.nodes.find(n => n.id === 'run_and_observe:app:web')?.dimmed, true);

  // Eight-step plan without `run_and_observe` plus an unknown trailing step.
  const custom: Plan = {
    ...PLAN,
    steps: [
      ...PLAN.steps.filter(step => step.id !== 'run_and_observe'),
      { id: 'publish', state: 'pending', executes: 'no', stops: false },
    ],
  };
  const cg = planGraphOf(of(custom))!;
  assert.equal(cg.nodes.some(n => n.id.startsWith('run_and_observe')), false);
  assert.equal(cg.meta.get('gap:no-observer:go')?.stepId, 'link_calls');
  assert.ok(cg.edges.some(e => e.id === 'check_dependencies->step:publish'));
  assert.equal(cg.edges.some(e => e.id === 'step:publish->assemble_graph'), false);
});

test('needs-free resolvers wire from list_files rather than unrelated parsers, and BuildKit stages carry a stage label', () => {
  const extended: Plan = {
    ...PLAN,
    actions: [
      ...PLAN.actions,
      { id: 'link_calls:stylesheet', step: 'link_calls', kind: 'resolve', target: { languages: ['css'], files: 2, unit_kinds: ['stylesheet'] }, project_code: false, container: false, state: 'done' },
      { id: 'run_and_observe:stages', step: 'run_and_observe', kind: 'observe', target: { languages: ['Dockerfile'] }, project_code: true, container: true, tools: ['BuildKit'], state: 'pending' },
    ],
  };
  const g = planGraphOf(of(extended))!;
  assert.ok(g.edges.some(e => e.id === 'step:list_files->link_calls:stylesheet'));
  assert.equal(g.edges.some(e => e.id === 'read_code:go->link_calls:stylesheet'), false);
  assert.equal(g.edges.some(e => e.id === 'read_code:python->link_calls:stylesheet'), false);

  const stages = g.nodes.find(n => n.id === 'run_and_observe:stages');
  assert.deepEqual([stages?.label, stages?.detail], ['Stadi: Dockerfile', 'In attesa · BuildKit']);
  assert.ok(g.nodes.some(n => n.id === 'step:run_and_observe'));
  assert.ok(g.edges.some(e => e.id === 'step:run_and_observe->run_and_observe:stages'));
});
