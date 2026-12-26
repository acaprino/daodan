// The plan read by its time, as plain data for Sigrid's `RunTimeline`: the steps the journal gives times to, in the plan's order, each
// from the start of the analysis, and under a step the actions whose analyzers have times of their own (`plan._events`: the resolvers,
// the observers and the apps). `list_files` and `read_code` have no events, so they are not on the scale (`untimed`).
import type { IconName } from '@acaprino/sigrid/primitives';
import type { RunTimelineStatus, RunTimelineStep } from '@acaprino/sigrid/assemblies';
import { actionRow, planOf, planSteps, turnedOff } from './plan.ts';
import { actionLabel, STEP_ICON } from './plan-graph.ts';
import type { StepRow } from './plan.ts';
import type { PlanAction, PlanStep } from './server.ts';
import type { Snapshot } from './snapshot.ts';

type Run = Pick<Snapshot, 'server'>;
export type TimedSpan = Omit<RunTimelineStep, 'icon' | 'children'> & { children?: TimedSpan[] };
export type TimedStep = TimedSpan & { icon: IconName };
// `startedAt`: when the first timed step began, in epoch ms, the zero of every `start` and `end`. `untimed`: the titles of the steps
// that are not on the scale.
export type PlanTimes = { steps: TimedStep[]; startedAt: number | undefined; untimed: string[] };

/** The steps the journal has no events for (`plan._steps`): read from the store, never timed. */
const UNTIMED = new Set(['list_files', 'read_code']);

const at = (time: string | undefined): number | undefined => {
  const ms = time ? Date.parse(time) : NaN;
  return Number.isFinite(ms) ? ms : undefined;
};

// A span is on the scale only with a start. One that has none though it ended (it ended before its tool started) stands as not run, under
// its own word. `why`: the cause of one that failed is its error; of any other, a fact.
function spanOf(id: string, name: string, state: PlanStep['state'] | PlanAction['state'], said: string, why: string, zero: number,
  times: { started_at?: string; ended_at?: string }): TimedSpan {
  const began = at(times.started_at), ended = at(times.ended_at);
  const start = began === undefined ? undefined : Math.max(0, began - zero);
  const waits = state === 'awaiting_approval';
  const status: RunTimelineStatus =
    state === 'pending' || (waits && start === undefined) ? 'pending'
      : state === 'skipped' || state === 'not_possible' || start === undefined ? 'skipped'
        : state === 'running' || waits ? 'running'
          : state === 'failed' ? 'failed' : 'done';
  const over = status === 'done' || status === 'failed';
  return {
    id, name, status, statusLabel: said,
    ...(status !== 'pending' && start !== undefined ? { start } : {}),
    ...(over && start !== undefined ? { end: Math.max(start, (ended ?? began!) - zero) } : {}),
    ...(why && status === 'failed' ? { error: why } : {}),
    ...(why && status !== 'failed' ? { facts: [{ name: 'Motivo', value: why }] } : {}),
  };
}

function stepSpan(step: PlanStep, row: StepRow, zero: number): TimedSpan {
  // A step the person stopped did not fail: it keeps its time, under its own word. One that ended with nothing to show failed.
  const state = turnedOff(step) && step.state === 'failed' ? 'done' : row.status === 'error' ? 'failed' : step.state;
  return { ...spanOf(step.id, row.label, state, row.brief, row.why, zero, step), ...(row.what ? { detail: row.what } : {}) };
}

function actionSpan(action: PlanAction, zero: number): TimedSpan {
  const row = actionRow(action), state = turnedOff(action) && action.state === 'failed' ? 'done' : action.state;
  return { ...spanOf(action.id, actionLabel(action), state, row.state, row.note, zero, action), ...(row.detail ? { detail: row.detail } : {}) };
}

export function planTimesOf(s: Run, now = Date.now()): PlanTimes | null {
  const plan = planOf(s);
  if (!plan) return null;
  const rows = new Map(planSteps(s, now).map(row => [row.id, row]));
  const starts = plan.steps.flatMap(step => at(step.started_at) ?? []);
  const startedAt = starts.length ? Math.min(...starts) : undefined, zero = startedAt ?? 0;
  const steps = plan.steps.filter(step => !UNTIMED.has(step.id)).map((step): TimedStep => {
    const own = plan.actions.filter(action => action.step === step.id);
    const parts = own.some(action => at(action.started_at) !== undefined) ? own.map(action => actionSpan(action, zero)) : [];
    return {
      ...stepSpan(step, rows.get(step.id)!, zero), icon: STEP_ICON[step.id] ?? 'layers',
      ...(parts.length ? { children: parts } : {}),
    };
  });
  return { steps, startedAt, untimed: plan.steps.filter(step => UNTIMED.has(step.id)).map(step => rows.get(step.id)!.label) };
}
