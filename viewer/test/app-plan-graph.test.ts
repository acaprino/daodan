import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import Bundled from 'elkjs/lib/elk.bundled.js';
import { layoutGraphOf, placedIn, planGraphOf, upstreamOf } from '../app/plan-graph.ts';
import type { PlanGraph } from '../app/plan-graph.ts';
import type { Plan, PlanAction } from '../app/server.ts';
import type { Snapshot } from '../app/snapshot.ts';
import { elkGraphOf, layoutOf } from '../src/elkGraph.ts';
import type { Point } from '../src/layoutClient.ts';

const ELK = (Bundled as unknown as { default?: typeof Bundled }).default ?? Bundled;
const PLAN: Plan = JSON.parse(readFileSync(new URL('./plan.json', import.meta.url), 'utf8'));
const context = { repository: { owner: 'demo', name: 'shop' }, branch: 'main', commit: '1'.repeat(40), run_id: 'r1' };
const of = (plan: Plan | null, more: object = {}) => ({
  server: { context, job: { state: 'ready' }, run: { pass: { state: 'running', reason: null }, progress: null, plan, ...more } },
  serverError: '', events: [], graph: null,
}) as unknown as Snapshot;
const lines = (g: PlanGraph, style = 'solid') => g.edges.filter(edge => edge.style === style).map(edge => edge.id).sort();
const more = (...actions: PlanAction[]): Plan => ({ ...PLAN, actions: [...PLAN.actions, ...actions] });
const reading = (id: string, languages: string[] = [id]): PlanAction =>
  ({ id: `read_code:${id}`, step: 'read_code', kind: 'read', target: { languages, files: 2 }, project_code: false, container: false, state: 'done' });

test('no plan gives no graph, and a first preview draws what every step reads', () => {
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
  assert.ok(g.nodes.every(n => n.state === undefined && !n.open));
  assert.deepEqual(lines(g), [
    'find_entry_points->assemble_graph', 'find_entry_points->step:run_and_observe',
    'find_modules->assemble_graph', 'find_modules->find_entry_points', 'find_modules->step:check_dependencies',
    'find_modules->step:link_calls', 'find_modules->step:run_and_observe',
    'recognize_stack->find_modules',
    'step:link_calls->assemble_graph', 'step:link_calls->step:run_and_observe',
    'step:list_files->recognize_stack', 'step:list_files->step:read_code',
    'step:read_code->step:link_calls',
    'step:run_and_observe->assemble_graph',
  ]);
  assert.deepEqual(g.legend, [{ style: 'solid', label: 'Dipendenza diretta', count: g.edges.length }]);
});

test('a live plan maps states, controls, frames, the lines of what each step reads, upstream blocks and declared gaps', () => {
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

  // A step whose actions are read as a whole is a frame around them, with its own state. The readings and the calls go one language at a time.
  assert.deepEqual(g.nodes.filter(n => n.open).map(n => [n.id, n.label, n.state]), [
    ['step:find_modules', 'Moduli', 'done'], ['step:find_entry_points', 'Punti di ingresso', undefined], ['step:run_and_observe', 'Esecuzione', undefined],
  ]);
  assert.deepEqual(g.nodes.filter(n => n.group).map(n => [n.group, n.label]), [
    ['step:find_modules', 'gradle'], ['step:find_modules', 'go'],
    ['step:find_entry_points', 'noir'], ['step:find_entry_points', 'next'],
    ['step:run_and_observe', 'Test: python'], ['step:run_and_observe', 'App: web'],
  ]);

  // Every solid line, and no other: a line that is missing or false is what the person cannot see.
  assert.deepEqual(lines(g), [
    'link_calls:scip-go->assemble_graph', 'link_calls:scip-python->assemble_graph',
    'read_code:go->link_calls:scip-go', 'read_code:python->link_calls:scip-python',
    'recognize_stack:stack-analyser->step:find_modules',
    'step:find_entry_points->assemble_graph', 'step:find_entry_points->run_and_observe:app:web',
    'step:find_modules->assemble_graph', 'step:find_modules->check_dependencies',
    'step:find_modules->link_calls:scip-go', 'step:find_modules->link_calls:scip-python',
    'step:find_modules->step:find_entry_points', 'step:find_modules->step:run_and_observe',
    'step:list_files->read_code:go', 'step:list_files->read_code:python', 'step:list_files->recognize_stack:stack-analyser',
    'step:run_and_observe->assemble_graph',
  ]);
  // The work runs along every line into the running step.
  assert.deepEqual(g.edges.filter(line => line.flow).map(line => line.id).sort(), ['read_code:go->link_calls:scip-go', 'step:find_modules->link_calls:scip-go']);
  // A test whose calls failed is blocked by them.
  const blocked = edge('link_calls:scip-python->run_and_observe:pytest');
  assert.deepEqual([blocked?.style, blocked?.tone, blocked?.label], ['dashed', 'destructive', 'bloccato']);
  assert.deepEqual(lines(g, 'dashed'), [blocked?.id]);

  // Declared `no-observer` gap hangs off `link_calls:scip-go` while `scip-go` still merges into `assemble_graph`.
  assert.equal(node('gap:no-observer:go')?.dimmed, true);
  assert.deepEqual([edge('link_calls:scip-go->gap:no-observer:go')?.style, edge('link_calls:scip-go->gap:no-observer:go')?.tone], ['dotted', 'warning']);

  assert.deepEqual(g.legend.map(entry => [entry.label, entry.count]), [
    ['Dipendenza diretta', 17], ['In esecuzione', 2], ['Bloccato a monte', 1], ['Lacuna dichiarata', 1],
  ]);
});

test('the details name what a node depends on and what blocks it, through its frame too', () => {
  const g = planGraphOf(of(PLAN))!;
  assert.deepEqual(upstreamOf(g, 'run_and_observe:pytest'), { needs: ['link_calls:scip-python', 'step:find_modules'], blockedBy: ['link_calls:scip-python'] });
  assert.deepEqual(upstreamOf(g, 'run_and_observe:app:web'), { needs: ['step:find_modules', 'step:find_entry_points'], blockedBy: [] });
  assert.deepEqual(upstreamOf(g, 'step:find_modules'), { needs: ['recognize_stack:stack-analyser'], blockedBy: [] });
  assert.deepEqual(upstreamOf(g, 'step:list_files'), { needs: [], blockedBy: [] });
});

test('a step with one action is that action, with the lines of the step', () => {
  const alone: Plan = { ...PLAN, actions: PLAN.actions.filter(action => !['find_modules:gradle', 'find_entry_points:next', 'run_and_observe:app:web'].includes(action.id)) };
  const g = planGraphOf(of(alone))!;
  assert.equal(g.nodes.some(n => n.open || n.group), false);
  assert.equal(g.nodes.find(n => n.id === 'find_modules:go')?.label, 'Moduli: go');
  assert.deepEqual(lines(g).filter(id => id!.startsWith('find_modules')), [
    'find_modules:go->assemble_graph', 'find_modules:go->check_dependencies', 'find_modules:go->find_entry_points:noir',
    'find_modules:go->link_calls:scip-go', 'find_modules:go->link_calls:scip-python', 'find_modules:go->run_and_observe:pytest',
  ]);
});

test('a step that failed and stopped the run blocks what reads it, and one the run goes on without does not', () => {
  const failedAt = (id: string, states: Record<string, PlanAction['state']> = {}, actions = PLAN.actions): Plan => {
    const place = (step: string) => PLAN.steps.findIndex(item => item.id === step);
    const state = (step: string) => (place(step) < place(id) ? 'done' : step === id ? 'failed' : 'pending');
    return {
      ...PLAN,
      steps: PLAN.steps.map(step => ({ ...step, state: state(step.id) })),
      actions: actions.map(action => ({ ...action, state: states[action.id] ?? state(action.step) })),
    };
  };
  const blocked = (plan: Plan) => lines(planGraphOf(of(plan))!, 'dashed');
  const after = ['assemble_graph', 'check_dependencies', 'link_calls:scip-go', 'link_calls:scip-python', 'step:find_entry_points', 'step:run_and_observe']
    .map(id => `step:find_modules->${id}`);
  const g = planGraphOf(of(failedAt('find_modules')))!;
  assert.deepEqual(blocked(failedAt('find_modules')), after);
  assert.equal(g.legend.find(entry => entry.label === 'Bloccato a monte')?.count, after.length);
  assert.deepEqual(upstreamOf(g, 'run_and_observe:app:web'), { needs: ['step:find_modules', 'step:find_entry_points'], blockedBy: ['step:find_modules'] });
  // What an earlier run already did is not blocked. What could not run is.
  assert.deepEqual(blocked(failedAt('find_modules', { 'link_calls:scip-go': 'done' })), after.filter(id => !id.endsWith('scip-go')));
  assert.deepEqual(blocked(failedAt('find_modules', { 'link_calls:scip-go': 'not_possible' })), after);
  // Nothing is blocked by a source that ended, nor by a step the run goes on without.
  assert.deepEqual(blocked(failedAt('find_modules', { 'find_modules:go': 'done' }, PLAN.actions.filter(action => action.id !== 'find_modules:gradle'))), []);
  assert.deepEqual(blocked(failedAt('recognize_stack')), []);
});

test('a step stopped with the machine did not fail: nothing of it is marked, and it blocks nothing', () => {
  const stop = <T extends { id: string }>(one: T): T => (one.id === 'find_modules' || one.id === 'find_modules:gradle'
    ? { ...one, state: 'failed', cause: 'the analysis was stopped: the person turned the Linux machine off' } : one);
  const g = planGraphOf(of({ ...PLAN, steps: PLAN.steps.map(stop), actions: PLAN.actions.map(stop) }))!;
  const node = (id: string) => g.nodes.find(item => item.id === id);
  assert.deepEqual([node('step:find_modules')?.state, node('find_modules:gradle')?.state], [undefined, undefined]);
  assert.match(node('find_modules:gradle')?.detail ?? '', /^Fermata/);
  assert.deepEqual(lines(g, 'dashed'), ['link_calls:scip-python->run_and_observe:pytest']);  // what the calls that failed by themselves block
});

test('live progress updates node detail without changing layoutKey when topology is unchanged', () => {
  const base = planGraphOf(of(PLAN))!;
  const at = (within?: object) => planGraphOf(of(PLAN, { progress: { step: 'link_calls', analyzer: 'scip-go', done: 2, total: 5, within: { phase: 'execute', ...within } } }))!;
  const withProgress = at({ unit: 'files', done: 1, total: 3 });
  const donePlan: Plan = {
    ...PLAN,
    actions: PLAN.actions.map(action => (action.id === 'link_calls:scip-go' ? { ...action, state: 'done' as const } : action)),
  };
  const finished = planGraphOf(of(donePlan))!;

  // the tool's own count, as finely as it gives it; the step's (2 of its 5 actions) is not the action's
  assert.deepEqual([withProgress, at({ unit: 'files', done: 1 }), at()].map(g => g.nodes.find(n => n.id === 'link_calls:scip-go')?.detail),
    ['33% · In corso · scip-go · 3 file', '1 file finora · In corso · scip-go · 3 file', 'In corso · scip-go · 3 file']);
  // the modules run in one container: the count is of the one its folder names
  const apps = { ...PLAN, actions: [...PLAN.actions, { ...PLAN.actions.find(action => action.id === 'run_and_observe:app:web')!, id: 'run_and_observe:app:api', target: { root: 'api' } }]
    .map(action => (action.kind === 'explore' ? { ...action, state: 'running' as const } : action)) };
  const tested = planGraphOf(of(apps, { progress: { step: 'run_and_observe', analyzer: null, done: 1, total: 1, within: { phase: 'test', root: 'api', unit: 'tests', done: 612, total: 1840 } } }))!;
  assert.deepEqual(['web', 'api'].map(root => tested.nodes.find(n => n.id === `run_and_observe:app:${root}`)?.detail), ['In corso', '33% · In corso']);
  assert.equal(withProgress.layoutKey, base.layoutKey);
  assert.equal(finished.layoutKey, base.layoutKey);
});

test('no-analyzer gaps, left-out steps and partial or custom plans stay well-formed', () => {
  const withRuby: Plan = {
    ...more(reading('ruby'), reading('file-level', [])),
    steps: PLAN.steps.map(step => (step.id === 'run_and_observe' ? { ...step, state: 'skipped' as const, cause: 'no command chosen' } : step)),
    gaps: [...PLAN.gaps, { kind: 'no-analyzer', language: 'ruby', files: 2, detail: '2 ruby files have no analyzer' }],
  };
  const g = planGraphOf(of(withRuby))!;
  assert.equal(g.nodes.find(n => n.id === 'gap:no-analyzer:ruby')?.dimmed, true);
  assert.ok(g.edges.find(e => e.id === 'read_code:ruby->gap:no-analyzer:ruby' && e.style === 'dotted'));
  // What no analyzer takes goes straight to the final graph.
  assert.deepEqual(lines(g).filter(id => /^read_code:(ruby|file-level)/.test(id!)), ['read_code:file-level->assemble_graph', 'read_code:ruby->assemble_graph']);
  for (const id of ['step:run_and_observe', 'run_and_observe:pytest', 'run_and_observe:app:web']) assert.equal(g.nodes.find(n => n.id === id)?.dimmed, true);

  // Eight-step plan without `run_and_observe` plus an unknown trailing step, which follows by order alone.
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
  assert.deepEqual(lines(cg, 'dashed'), ['check_dependencies->step:publish']);
  assert.deepEqual(upstreamOf(cg, 'step:publish'), { needs: [], blockedBy: [] });
  assert.ok(cg.legend.some(entry => entry.label === 'Ordine della pipeline'));
  assert.equal(cg.edges.some(e => e.from === 'step:publish'), false);
});

const STYLES: PlanAction = { id: 'link_calls:stylesheet', step: 'link_calls', kind: 'resolve', target: { languages: ['css'], files: 2, unit_kinds: ['stylesheet'] }, project_code: false, container: false, state: 'done' };
const STAGES: PlanAction = { id: 'run_and_observe:stages', step: 'run_and_observe', kind: 'observe', target: { languages: ['Dockerfile'] }, project_code: true, container: true, tools: ['BuildKit'], state: 'pending' };

test('a resolver with no needs reads the modules alone, and BuildKit stages carry a stage label', () => {
  const g = planGraphOf(of(more(STYLES, STAGES)))!;
  assert.deepEqual(upstreamOf(g, 'link_calls:stylesheet').needs, ['step:find_modules']);
  const stages = g.nodes.find(n => n.id === 'run_and_observe:stages');
  assert.deepEqual([stages?.label, stages?.detail, stages?.group], ['Stadi: Dockerfile', 'In attesa · BuildKit', 'step:run_and_observe']);
});

for (const direction of ['RIGHT', 'DOWN'] as const) {
  test(`ELK takes every line of the plan around the nodes it does not join (${direction})`, async () => {
    const g = planGraphOf(of(more(reading('ruby'), reading('file-level', []), STYLES, STAGES)))!;
    const placed = placedIn(g, layoutOf(await new ELK().layout(elkGraphOf(layoutGraphOf(g), direction))));
    const nodes = new Map(placed.nodes.map(node => [node.id, node]));
    const corner = (id: string): Point => {
      const { x, y, group } = nodes.get(id)!, from = group ? corner(group) : { x: 0, y: 0 };
      return { x: from.x + x!, y: from.y + y! };
    };
    const hidden: string[] = [];
    for (const { id, from, to, points } of placed.edges) {
      assert.ok(points && points.length > 1, id);
      const ends = [from, to, nodes.get(from)!.group, nodes.get(to)!.group];
      for (const node of placed.nodes) {
        if (ends.includes(node.id) || ends.slice(0, 2).includes(node.group)) continue;
        const { x, y } = corner(node.id);
        // Every piece of a route is level or upright, so its box is itself.
        const behind = points.slice(1).some((b, index) => {
          const a = points[index];
          return Math.max(a.x, b.x) > x + 1 && Math.min(a.x, b.x) < x + node.width! - 1 && Math.max(a.y, b.y) > y + 1 && Math.min(a.y, b.y) < y + node.height! - 1;
        });
        if (behind) hidden.push(`${id} behind ${node.id}`);
      }
    }
    assert.deepEqual(hidden, []);
  });
}
