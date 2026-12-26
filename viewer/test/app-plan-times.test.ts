import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { planTimesOf } from '../app/plan-times.ts';
import type { Plan, PlanAction, PlanStep } from '../app/server.ts';
import type { Snapshot } from '../app/snapshot.ts';

const PLAN: Plan = JSON.parse(readFileSync(new URL('./plan.json', import.meta.url), 'utf8'));
const of = (plan: Plan | null) => ({ server: { run: { pass: { state: 'running', reason: null }, progress: null, plan } } }) as unknown as Snapshot;
const ZERO = Date.parse('2026-11-28T10:00:00Z');
const clock = (seconds: number) => new Date(ZERO + seconds * 1000).toISOString();
const step = (id: string, more: Partial<PlanStep>): PlanStep => ({ ...PLAN.steps.find(one => one.id === id)!, ...more });
const withSteps = (changed: Record<string, Partial<PlanStep>>, actions: PlanAction[] = PLAN.actions): Plan =>
  ({ ...PLAN, steps: PLAN.steps.map(one => (changed[one.id] ? step(one.id, changed[one.id]) : one)), actions });

test('no plan gives no times, and a plan nothing ran in has every timed step waiting', () => {
  assert.equal(planTimesOf(of(null)), null);
  const idle = planTimesOf(of({ ...PLAN, steps: PLAN.steps.map(one => ({ id: one.id, state: 'pending', executes: one.executes, stops: one.stops })), actions: [] }))!;
  assert.equal(idle.startedAt, undefined);
  assert.ok(idle.steps.every(one => one.status === 'pending' && one.start === undefined && one.end === undefined && !one.children));
});

test('the steps the journal times stand in the plan’s order from the start of the analysis, and the two it does not are named', () => {
  const times = planTimesOf(of(PLAN))!;
  assert.equal(times.startedAt, ZERO);
  assert.deepEqual(times.untimed.length, 2);
  assert.deepEqual(times.steps.map(one => one.id), PLAN.steps.map(one => one.id).filter(id => id !== 'list_files' && id !== 'read_code'));
  const by = new Map(times.steps.map(one => [one.id, one]));
  assert.deepEqual([by.get('recognize_stack')!.status, by.get('recognize_stack')!.start, by.get('recognize_stack')!.end], ['done', 0, 4000]);
  assert.deepEqual([by.get('find_modules')!.start, by.get('find_modules')!.end], [4000, 70_000]);
  const running = by.get('link_calls')!;
  assert.deepEqual([running.status, running.start, running.end], ['running', 70_000, undefined]);
  assert.deepEqual([by.get('assemble_graph')!.status, by.get('assemble_graph')!.start], ['pending', undefined]);
  assert.ok(times.steps.every(one => one.icon && one.name && one.statusLabel));
});

test('a step opens into its actions only where one of them has times, and an action without them is not on the scale', () => {
  const by = new Map(planTimesOf(of(PLAN))!.steps.map(one => [one.id, one]));
  // The sources of the build model have no events of their own: the step stands alone.
  assert.equal(by.get('find_modules')!.children, undefined);
  const parts = by.get('link_calls')!.children!;
  assert.deepEqual(parts.map(part => [part.id, part.status, part.start, part.end]), [
    ['link_calls:scip-go', 'running', 72_000, undefined],
    ['link_calls:scip-python', 'skipped', undefined, undefined],  // not possible: it never started
  ]);
  assert.deepEqual(parts.map(part => part.name), ['Chiamate: go', 'Chiamate: python']);
  assert.equal(parts[1].statusLabel, 'Non possibile');
  assert.ok(parts[1].facts?.some(fact => fact.name === 'Motivo'));
  assert.equal(parts[1].error, undefined);
});

test('an action that ended keeps both times, one that waits for an answer is at work since its start, a fresh one is not run', () => {
  const resolver = (id: string, more: Partial<PlanAction>): PlanAction =>
    ({ id: `link_calls:${id}`, step: 'link_calls', kind: 'resolve', target: { languages: [id] }, project_code: true, container: true, state: 'done', ...more });
  const plan = withSteps({ link_calls: { state: 'running', started_at: clock(70) } }, [
    resolver('a', { started_at: clock(71), ended_at: clock(101) }),
    resolver('b', { state: 'failed', cause: 'out of memory', remedy: 'give it more', started_at: clock(101), ended_at: clock(111) }),
    resolver('c', { state: 'awaiting_approval', hosts: ['proxy.golang.org'], started_at: clock(111) }),
    resolver('d', { state: 'awaiting_approval', hosts: ['proxy.golang.org'] }),
    resolver('e', { state: 'skipped' }),
    resolver('f', { state: 'failed', cause: 'no plan', remedy: 'none' }),
    resolver('g', { state: 'pending' }),
  ]);
  const parts = planTimesOf(of(plan))!.steps.find(one => one.id === 'link_calls')!.children!;
  assert.deepEqual(parts.map(part => [part.status, part.start, part.end]), [
    ['done', 71_000, 101_000], ['failed', 101_000, 111_000], ['running', 111_000, undefined], ['pending', undefined, undefined],
    ['skipped', undefined, undefined], ['skipped', undefined, undefined], ['pending', undefined, undefined],
  ]);
  assert.match(parts[1].error ?? '', /out of memory/);
  assert.equal(parts[5].statusLabel, 'Non riuscita');  // it failed before its tool started: no time, its own word
});

test('a step that failed is failed with its cause, one the person stopped keeps its time without failing, a skipped one stands where it was left', () => {
  const failed = planTimesOf(of(withSteps({ link_calls: { state: 'failed', started_at: clock(70), ended_at: clock(80), cause: 'no engine', remedy: 'start it' } }, [])))!;
  const broken = failed.steps.find(one => one.id === 'link_calls')!;
  assert.deepEqual([broken.status, broken.start, broken.end], ['failed', 70_000, 80_000]);
  assert.match(broken.error ?? '', /no engine/);

  const off = 'the analysis was stopped: the person turned the Linux machine off';
  const stopped = planTimesOf(of(withSteps({ link_calls: { state: 'failed', started_at: clock(70), ended_at: clock(80), cause: off } }, [])))!
    .steps.find(one => one.id === 'link_calls')!;
  assert.deepEqual([stopped.status, stopped.end, stopped.statusLabel, stopped.error], ['done', 80_000, 'Fermata', undefined]);

  const skipped = planTimesOf(of(withSteps({ link_calls: { state: 'skipped', started_at: clock(70), ended_at: clock(70) } }, [])))!
    .steps.find(one => one.id === 'link_calls')!;
  assert.deepEqual([skipped.status, skipped.start, skipped.end], ['skipped', 70_000, undefined]);
});
