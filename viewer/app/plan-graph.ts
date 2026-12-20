// The live preview and progress DAG of the pipeline plan (`plan.current`): steps, actions, explicit `needs` dependencies,
// upstream blocks and declared gaps, shaped as plain data for Sigrid's `GraphCanvas`.
import type { IconName } from '@acaprino/sigrid/primitives';
import type { GraphEdge, GraphLegendEntry, GraphNode, GraphState } from '@acaprino/sigrid/graph';
import { plural } from '../src/words.ts';
import { actionRow, planOf, planSteps, wordsOf } from './plan.ts';
import type { ActionRow, StepRow } from './plan.ts';
import type { Plan, PlanAction, PlanGap, PlanStep, RunProgress } from './server.ts';
import type { Snapshot } from './snapshot.ts';

type Run = Pick<Snapshot, 'server'>;
type EdgeKind = 'direct' | 'order' | 'blocked' | 'gap';

export type PlanNodeMeta =
  | { kind: 'action'; stepId: string; action: PlanAction; row: ActionRow; needs: readonly string[]; blockedBy: readonly string[] }
  | { kind: 'step'; stepId: string; step: PlanStep; row: StepRow }
  | { kind: 'gap'; stepId: string; gap: PlanGap; title: string };

export type PlanGraph = {
  nodes: GraphNode[];
  edges: GraphEdge[];
  legend: GraphLegendEntry[];
  meta: ReadonlyMap<string, PlanNodeMeta>;
  layoutKey: string;
};

type Builder = {
  plan: Plan;
  rowByStep: Map<string, StepRow>;
  stepById: Map<string, PlanStep>;
  actionsByStep: Map<string, PlanAction[]>;
  nodes: GraphNode[];
  nodeById: Map<string, GraphNode>;
  meta: Map<string, PlanNodeMeta>;
  reps: Map<string, string[]>;
  edges: GraphEdge[];
  seenEdges: Set<string>;
  hasIncoming: Set<string>;
  hasOutgoing: Set<string>;
  counts: Record<EdgeKind, number>;
};

const KNOWN_STEPS = new Set([
  'list_files', 'read_code', 'recognize_stack', 'find_modules', 'find_entry_points', 'link_calls', 'run_and_observe', 'assemble_graph',
]);
const ACTION_ICON: Record<PlanAction['kind'], IconName> = {
  read: 'code', recognize: 'package', model: 'structure', entries: 'gateway',
  resolve: 'link', observe: 'terminal', explore: 'globe', assemble: 'graph', security: 'security',
};
const STEP_ICON: Record<string, IconName> = {
  list_files: 'folder', read_code: 'code', recognize_stack: 'package', find_modules: 'structure',
  find_entry_points: 'gateway', link_calls: 'link', run_and_observe: 'terminal', assemble_graph: 'graph', check_dependencies: 'security',
};
const NODE_WIDTH = 224;

const adapterOf = (action: PlanAction): string =>
  (action.id.startsWith(`${action.step}:`) ? action.id.slice(action.step.length + 1) : '');

function actionLabel(action: PlanAction): string {
  const langs = action.target.languages?.join(', ');
  switch (action.kind) {
    case 'read': return langs ? `Lettura: ${langs}` : 'Lettura: altri file';
    case 'recognize': return adapterOf(action) || wordsOf(action.step).title;
    case 'model': return action.target.source ? `Moduli: ${action.target.source}` : wordsOf(action.step).title;
    case 'entries': return action.target.source ? `Ingressi: ${action.target.source}` : wordsOf(action.step).title;
    case 'resolve': return langs ? `Chiamate: ${langs}` : adapterOf(action) || wordsOf(action.step).title;
    case 'observe':
      if (action.id === 'run_and_observe:stages' || action.tools?.includes('BuildKit')) {
        return langs ? `Stadi: ${langs}` : 'Stadi BuildKit';
      }
      return langs ? `Test: ${langs}` : adapterOf(action) || wordsOf(action.step).title;
    case 'explore': return action.target.root ? `App: ${action.target.root}` : 'Esplorazione app';
    case 'security':
    case 'assemble': return wordsOf(action.step).title;
  }
}

function actionState(state: PlanAction['state']): GraphState | undefined {
  switch (state) {
    case 'running': return 'running';
    case 'awaiting_approval': return 'waiting';
    case 'failed':
    case 'not_possible': return 'failed';
    case 'done':
    case 'skipped': return 'done';
    case 'pending': return undefined;
  }
}

function stepState(step: PlanStep, row: StepRow): { state: GraphState | undefined; dimmed: boolean } {
  if (step.state === 'skipped' && Boolean(step.cause)) return { state: undefined, dimmed: true };
  if (row.status === 'running') return { state: 'running', dimmed: false };
  if (row.status === 'error') return { state: 'failed', dimmed: false };
  if (row.status === 'done' || row.status === 'skipped') return { state: 'done', dimmed: false };
  return { state: undefined, dimmed: false };
}

function progressTag(action: PlanAction, progress: RunProgress | null | undefined, runningInStep: number): string {
  if (action.state !== 'running' || !progress || progress.step !== action.step || !progress.total) return '';
  if (progress.analyzer && adapterOf(action) !== progress.analyzer) return '';
  if (!progress.analyzer && runningInStep > 1) return '';
  return `${progress.done}/${progress.total}`;
}

function actionDetail(action: PlanAction, row: ActionRow, progress: string): string {
  if (row.waiting) return `Attende risposta · ${plural(row.hosts.length, 'host', 'host')}`;
  const files = action.target.files !== undefined ? plural(action.target.files, 'file', 'file')
    : action.target.technologies !== undefined ? plural(action.target.technologies, 'tecnologia', 'tecnologie') : '';
  const head = progress ? `${row.state} · ${progress}` : row.state;
  const tool = action.kind === 'resolve' || action.kind === 'observe' ? (action.tools?.[0] || adapterOf(action)) : '';
  return [head, tool, files].filter(Boolean).join(' · ');
}

function makeStepNode(step: PlanStep, row: StepRow): GraphNode {
  const { state, dimmed } = stepState(step, row);
  const detail = [row.brief, row.time].filter(Boolean).join(' · ');
  return {
    id: `step:${step.id}`, label: row.label, detail: detail || undefined,
    icon: STEP_ICON[step.id] ?? 'layers', state, ...(dimmed && { dimmed: true }),
    openLabel: 'Apri passo', width: NODE_WIDTH,
  };
}

function makeActionNode(action: PlanAction, row: ActionRow, leftOutStep: boolean, progress: string): GraphNode {
  const state = actionState(action.state);
  const dimmed = leftOutStep && action.state === 'pending';
  const control: Pick<GraphNode, 'actionLabel' | 'actionIcon'> = row.waiting
    ? { actionLabel: 'Approva host', actionIcon: 'check' }
    : row.commandAt
      ? { actionLabel: 'Comando', actionIcon: 'terminal' }
      : {};
  return {
    id: action.id, label: actionLabel(action), detail: actionDetail(action, row, progress),
    icon: ACTION_ICON[action.kind], state, ...(dimmed && { dimmed: true }),
    openLabel: 'Apri passo', ...control, width: NODE_WIDTH,
  };
}

function edgeProps(from: string, to: string, kind: EdgeKind, runningTarget: boolean): GraphEdge {
  const id = `${from}->${to}`;
  if (kind === 'blocked') return { id, from, to, style: 'dashed', tone: 'destructive', label: 'bloccato', labelShown: 'chosen', directed: true };
  if (kind === 'gap') return { id, from, to, style: 'dotted', tone: 'warning', label: 'lacuna', labelShown: 'chosen', directed: true };
  // Into a step that runs, the work runs along the line now: Sigrid's running line (`flow`), its dot and, with motion, its beads.
  const running = runningTarget ? { flow: true } : {};
  if (kind === 'order') return { id, from, to, style: 'dashed', tone: 'default', directed: true, ...running };
  return { id, from, to, style: 'solid', tone: 'default', directed: true, ...running };
}

function pushNode(b: Builder, node: GraphNode, info: PlanNodeMeta) {
  if (b.nodeById.has(node.id)) return;
  b.nodes.push(node);
  b.nodeById.set(node.id, node);
  b.meta.set(node.id, info);
}

function addEdge(b: Builder, from: string, to: string, kind: EdgeKind) {
  if (from === to || !b.nodeById.has(from) || !b.nodeById.has(to)) return;
  const key = `${from}->${to}`;
  if (b.seenEdges.has(key)) return;
  b.seenEdges.add(key);
  b.edges.push(edgeProps(from, to, kind, b.nodeById.get(to)?.state === 'running'));
  b.counts[kind] += 1;
  b.hasIncoming.add(to);
  if (kind !== 'gap') b.hasOutgoing.add(from);
}

function connectGroup(b: Builder, sources: readonly string[], targetStepId: string, targets: readonly string[], kind: EdgeKind) {
  const fromIds = sources.filter(id => b.nodeById.has(id));
  const toIds = targets.filter(id => b.nodeById.has(id));
  if (!fromIds.length || !toIds.length) return;
  if (fromIds.length > 1 && toIds.length > 1 && b.stepById.has(targetStepId)) {
    const gateId = `step:${targetStepId}`;
    if (!b.nodeById.has(gateId)) {
      const step = b.stepById.get(targetStepId)!;
      const row = b.rowByStep.get(targetStepId)!;
      pushNode(b, makeStepNode(step, row), { kind: 'step', stepId: targetStepId, step, row });
    }
    for (const src of fromIds) addEdge(b, src, gateId, kind);
    for (const tgt of toIds) addEdge(b, gateId, tgt, kind);
    return;
  }
  for (const src of fromIds) for (const tgt of toIds) addEdge(b, src, tgt, kind);
}

function addPrimaryNodes(b: Builder, progress: RunProgress | null | undefined) {
  for (const step of b.plan.steps) {
    const row = b.rowByStep.get(step.id)!;
    const acts = b.actionsByStep.get(step.id) ?? [];
    if (!acts.length) {
      const node = makeStepNode(step, row);
      pushNode(b, node, { kind: 'step', stepId: step.id, step, row });
      b.reps.set(step.id, [node.id]);
      continue;
    }
    const leftOut = step.state === 'skipped' && Boolean(step.cause);
    const runningInStep = acts.filter(action => action.state === 'running').length;
    const ids: string[] = [];
    for (const action of acts) {
      const aRow = actionRow(action);
      const node = makeActionNode(action, aRow, leftOut, progressTag(action, progress, runningInStep));
      pushNode(b, node, { kind: 'action', stepId: step.id, action, row: aRow, needs: action.needs ?? [], blockedBy: [] });
      ids.push(node.id);
    }
    b.reps.set(step.id, ids);
  }
}

function wireNeeds(b: Builder) {
  for (const action of b.plan.actions) {
    if (!action.needs?.length || !b.nodeById.has(action.id)) continue;
    const blockedBy: string[] = [];
    for (const needId of action.needs) {
      if (!b.nodeById.has(needId)) continue;
      const upstreamFailed = b.nodeById.get(needId)?.state === 'failed';
      const blocked = upstreamFailed && (action.state === 'not_possible' || action.state === 'failed' || action.state === 'pending');
      if (blocked) blockedBy.push(needId);
      addEdge(b, needId, action.id, blocked ? 'blocked' : 'direct');
    }
    if (blockedBy.length) {
      const info = b.meta.get(action.id);
      if (info?.kind === 'action') b.meta.set(action.id, { ...info, blockedBy });
    }
  }
}

function wirePipelineTracks(b: Builder) {
  const listIds = b.reps.get('list_files') ?? [];
  const readIds = b.reps.get('read_code') ?? [];
  const stackIds = b.reps.get('recognize_stack') ?? [];
  const moduleIds = b.reps.get('find_modules') ?? [];
  const entryIds = b.reps.get('find_entry_points') ?? [];
  const linkIds = b.reps.get('link_calls') ?? [];
  const obsIds = b.reps.get('run_and_observe') ?? [];

  connectGroup(b, listIds, 'read_code', readIds, 'direct');
  connectGroup(b, listIds, 'recognize_stack', stackIds, 'order');
  connectGroup(b, stackIds.length ? stackIds : listIds, 'find_modules', moduleIds, 'order');
  connectGroup(b, moduleIds.length ? moduleIds : (stackIds.length ? stackIds : listIds), 'find_entry_points', entryIds, 'order');

  const unlinkedResolvers = linkIds.filter(id => !b.hasIncoming.has(id));
  if (unlinkedResolvers.length) {
    const placeholder = unlinkedResolvers.length === 1 && unlinkedResolvers[0] === 'step:link_calls';
    connectGroup(b, placeholder ? (readIds.length ? readIds : listIds) : listIds, 'link_calls', unlinkedResolvers, 'order');
  }

  const unlinkedDynamic = obsIds.filter(id => !b.hasIncoming.has(id));
  if (unlinkedDynamic.length) {
    const placeholder = unlinkedDynamic.length === 1 && unlinkedDynamic[0] === 'step:run_and_observe';
    const upstream = placeholder
      ? (linkIds.length ? linkIds : readIds)
      : (moduleIds.length ? moduleIds : (linkIds.length ? linkIds : listIds));
    connectGroup(b, upstream, 'run_and_observe', unlinkedDynamic, 'order');
  }

  // The final security check follows assembly by order alone. It never needs a graph or an observation.
  for (let i = 0; i < b.plan.steps.length; i += 1) {
    const step = b.plan.steps[i];
    if (KNOWN_STEPS.has(step.id)) continue;
    const prev = i > 0 ? (b.reps.get(b.plan.steps[i - 1].id) ?? []) : [];
    connectGroup(b, prev, step.id, b.reps.get(step.id) ?? [], 'order');
  }

  const assembleAt = b.plan.steps.findIndex(step => step.id === 'assemble_graph');
  const assembleIds = new Set(b.reps.get('assemble_graph') ?? []);
  if (assembleIds.size) {
    const stepIndex = new Map(b.plan.steps.map((step, index) => [step.id, index] as const));
    const leaves = b.nodes
      .filter(node => {
        const info = b.meta.get(node.id);
        if (!info || info.kind === 'gap' || assembleIds.has(node.id) || b.hasOutgoing.has(node.id)) return false;
        return (stepIndex.get(info.stepId) ?? -1) < assembleAt;
      })
      .map(node => node.id);
    for (const leaf of leaves) for (const target of assembleIds) addEdge(b, leaf, target, 'order');
  }
}

function attachGaps(b: Builder) {
  for (const gap of b.plan.gaps) {
    if (!gap.language) continue;
    if (gap.kind === 'no-analyzer') {
      const source = `read_code:${gap.language}`;
      if (!b.nodeById.has(source)) continue;
      const id = `gap:no-analyzer:${gap.language}`;
      const detail = [gap.language, gap.files !== undefined ? plural(gap.files, 'file', 'file') : ''].filter(Boolean).join(' · ');
      pushNode(b, { id, label: 'Nessun analizzatore', detail, icon: 'alert', dimmed: true, openLabel: 'Apri passo', width: NODE_WIDTH },
        { kind: 'gap', stepId: 'read_code', gap, title: `Nessun analizzatore per ${gap.language}` });
      addEdge(b, source, id, 'gap');
    } else if (gap.kind === 'no-observer') {
      const resolver = (b.actionsByStep.get('link_calls') ?? []).find(action => action.target.languages?.includes(gap.language!));
      if (!resolver || !b.nodeById.has(resolver.id)) continue;
      const id = `gap:no-observer:${gap.language}`;
      pushNode(b, { id, label: 'Nessun osservatore', detail: `${gap.language} · solo statico`, icon: 'alert', dimmed: true, openLabel: 'Apri passo', width: NODE_WIDTH },
        { kind: 'gap', stepId: b.stepById.has('run_and_observe') ? 'run_and_observe' : 'link_calls', gap, title: `Nessun osservatore per ${gap.language}` });
      addEdge(b, resolver.id, id, 'gap');
    }
  }
}

function buildLegend(counts: Record<EdgeKind, number>, running: number): GraphLegendEntry[] {
  const entries: GraphLegendEntry[] = [
    { style: 'solid', label: 'Dipendenza diretta', count: counts.direct },
    { style: 'dashed', label: 'Ordine della pipeline', count: counts.order },
    { style: 'solid', flow: true, label: 'In esecuzione', count: running },
    { style: 'dashed', tone: 'destructive', label: 'Bloccato a monte', count: counts.blocked },
    { style: 'dotted', tone: 'warning', label: 'Lacuna dichiarata', count: counts.gap },
  ];
  return entries.filter(entry => (entry.count ?? 0) > 0);
}

export function planGraphOf(s: Run, now = Date.now()): PlanGraph | null {
  const plan = planOf(s);
  if (!plan) return null;
  const rows = planSteps(s, now);
  const stepById = new Map(plan.steps.map(step => [step.id, step] as const));
  const actionsByStep = new Map<string, PlanAction[]>();
  for (const action of plan.actions) {
    if (!stepById.has(action.step)) continue;
    const list = actionsByStep.get(action.step) ?? [];
    list.push(action);
    actionsByStep.set(action.step, list);
  }
  const b: Builder = {
    plan, rowByStep: new Map(rows.map(row => [row.id, row] as const)), stepById, actionsByStep,
    nodes: [], nodeById: new Map(), meta: new Map(), reps: new Map(),
    edges: [], seenEdges: new Set(), hasIncoming: new Set(), hasOutgoing: new Set(),
    counts: { direct: 0, order: 0, blocked: 0, gap: 0 },
  };
  addPrimaryNodes(b, s.server?.run?.progress);
  wireNeeds(b);
  wirePipelineTracks(b);
  attachGaps(b);
  const layoutKey = `${b.nodes.map(node => node.id).join(',')}|${b.edges.map(edge => edge.id ?? `${edge.from}->${edge.to}`).join(',')}`;
  return { nodes: b.nodes, edges: b.edges, legend: buildLegend(b.counts, b.edges.filter(edge => edge.flow).length), meta: b.meta, layoutKey };
}
