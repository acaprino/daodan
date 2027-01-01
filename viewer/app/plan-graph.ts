// The live preview and progress DAG of the pipeline plan (`plan.current`): steps, actions, what each one reads, upstream blocks
// and declared gaps, shaped as plain data for Sigrid's `GraphCanvas`, and laid out by ELK.
import type { IconName } from '@acaprino/sigrid/primitives';
import type { GraphEdge, GraphLegendEntry, GraphNode, GraphState } from '@acaprino/sigrid/graph';
import type { Layout, LayoutGraph } from '../src/layoutClient.ts';
import { plural } from '../src/words.ts';
import { toolCount } from './notices.ts';
import { actionRow, planOf, planSteps, turnedOff, wordsOf } from './plan.ts';
import type { ActionRow, StepRow } from './plan.ts';
import type { Plan, PlanAction, PlanGap, PlanStep, RunProgress } from './server.ts';
import type { Snapshot } from './snapshot.ts';

type Run = Pick<Snapshot, 'server'>;
type EdgeKind = 'direct' | 'order' | 'blocked' | 'gap';

export type PlanNodeMeta =
  | { kind: 'action'; stepId: string; action: PlanAction; row: ActionRow }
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
  hasOutgoing: Set<string>;
  counts: Record<EdgeKind, number>;
};

const KNOWN_STEPS = new Set([
  'list_files', 'read_code', 'recognize_stack', 'find_modules', 'find_entry_points', 'link_calls', 'run_and_observe', 'assemble_graph',
  'check_dependencies',
]);
/** The steps read as a whole, not one language at a time: with more than one action, the step is a frame around them and has their lines. */
const FRAMED = new Set(['find_modules', 'find_entry_points', 'run_and_observe']);
const ACTION_ICON: Record<PlanAction['kind'], IconName> = {
  read: 'code', recognize: 'package', model: 'structure', entries: 'gateway',
  resolve: 'link', observe: 'terminal', explore: 'globe', assemble: 'graph', security: 'security',
};
export const STEP_ICON: Record<string, IconName> = {
  list_files: 'folder', read_code: 'code', recognize_stack: 'package', find_modules: 'structure',
  find_entry_points: 'gateway', link_calls: 'link', run_and_observe: 'terminal', assemble_graph: 'graph', check_dependencies: 'security',
};
const NODE_WIDTH = 224, NODE_HEIGHT = 56;

const adapterOf = (action: PlanAction): string =>
  (action.id.startsWith(`${action.step}:`) ? action.id.slice(action.step.length + 1) : '');

// An action in a few words, for where there is little room: a node of the graph, a lane of the times.
export function actionLabel(action: PlanAction): string {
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

// How far the tool of an action under way says it is (`underWay`), as short as its line in the node: the percentage, or how much it has done
// where it does not know the whole. The modules of the apps run in one container, after the last count of the step, which names no
// analyzer. Each is an action of its own: the folder says whose the count is.
function progressTag(action: PlanAction, progress: RunProgress | null | undefined): string {
  if (action.state !== 'running' || progress?.step !== action.step || !progress.within) return '';
  const { analyzer, within } = progress, told = toolCount(within);
  if (!told || adapterOf(action) !== (action.kind === 'explore' ? `app:${within.root}` : analyzer)) return '';
  return told.percent === null ? told.said : `${told.percent}%`;
}

function actionDetail(action: PlanAction, row: ActionRow, progress: string): string {
  if (row.waiting) return `Attende risposta · ${plural(row.hosts.length, 'host', 'host')}`;
  const files = action.target.files !== undefined ? plural(action.target.files, 'file', 'file')
    : action.target.technologies !== undefined ? plural(action.target.technologies, 'tecnologia', 'tecnologie') : '';
  const tool = action.kind === 'resolve' || action.kind === 'observe' ? (action.tools?.[0] || adapterOf(action)) : '';
  return [progress, row.state, tool, files].filter(Boolean).join(' · ');  // the line is cut at its end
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
  const state = turnedOff(action) ? undefined : actionState(action.state);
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
  if (kind !== 'gap') b.hasOutgoing.add(from);
}

/** A node that did not run: one that waits, or that could not. */
const idle = (b: Builder, id: string) => [undefined, 'failed'].includes(b.nodeById.get(id)?.state);

/** The lines from what each source wrote to the nodes that read it: blocked where the source failed and its step stopped the run. */
function connect(b: Builder, sources: readonly string[], targets: readonly string[]) {
  for (const from of sources) {
    const step = b.stepById.get(b.meta.get(from)!.stepId)!;
    const stopped = step.stops && step.state === 'failed' && b.nodeById.get(from)?.state === 'failed';
    for (const to of targets) addEdge(b, from, to, stopped && idle(b, to) ? 'blocked' : 'direct');
  }
}

function pushStepNode(b: Builder, step: PlanStep, open = false): string {
  const row = b.rowByStep.get(step.id)!;
  const node = makeStepNode(step, row);
  pushNode(b, open ? { ...node, open } : node, { kind: 'step', stepId: step.id, step, row });
  return node.id;
}

function addPrimaryNodes(b: Builder, progress: RunProgress | null | undefined) {
  for (const step of b.plan.steps) {
    const acts = b.actionsByStep.get(step.id) ?? [];
    if (!acts.length) {
      b.reps.set(step.id, [pushStepNode(b, step)]);
      continue;
    }
    const holder = FRAMED.has(step.id) && acts.length > 1 ? pushStepNode(b, step, true) : undefined;
    const leftOut = step.state === 'skipped' && Boolean(step.cause);
    const ids: string[] = [];
    for (const action of acts) {
      const aRow = actionRow(action);
      const node = makeActionNode(action, aRow, leftOut, progressTag(action, progress));
      pushNode(b, holder ? { ...node, label: action.target.source ?? node.label, group: holder } : node,
        { kind: 'action', stepId: step.id, action, row: aRow });
      ids.push(node.id);
    }
    b.reps.set(step.id, holder ? [holder] : ids);
  }
}

function wireNeeds(b: Builder) {
  for (const action of b.plan.actions) for (const needId of action.needs ?? []) {
    addEdge(b, needId, action.id, b.nodeById.get(needId)?.state === 'failed' && idle(b, action.id) ? 'blocked' : 'direct');
  }
}

// A line goes from what wrote a record to what reads it (`INPUTS` in `daodan/core/pipeline/__init__.py`). Left out, to keep the graph
// readable: the file list and the readings after their first readers, the technologies for the entry points, and the calls for the entry
// points, the apps and the security check.
function wirePipelineTracks(b: Builder) {
  const reps = (...steps: string[]) => steps.flatMap(step => b.reps.get(step) ?? []);
  // Until the plan names what a step holds, the step stands for it.
  const whole = (step: string) => (b.actionsByStep.has(step) ? [] : reps(step));
  const apps = b.plan.actions.filter(action => action.kind === 'explore').map(action => action.id);
  connect(b, reps('list_files'), reps('read_code', 'recognize_stack'));
  connect(b, reps('recognize_stack'), reps('find_modules'));
  connect(b, whole('read_code'), whole('link_calls'));
  // The commands, the dependencies and the toolchains of the project: every step after the modules reads them there.
  connect(b, reps('find_modules'), reps('link_calls', 'find_entry_points', 'run_and_observe', 'assemble_graph', 'check_dependencies'));
  connect(b, whole('link_calls'), whole('run_and_observe'));
  // An app is explored from the pages of the entry points.
  connect(b, reps('find_entry_points'), [...whole('run_and_observe'), ...apps]);
  connect(b, reps('link_calls', 'find_entry_points', 'run_and_observe'), reps('assemble_graph'));
  // What no analyzer takes goes straight to the final graph: a language without one, and the other files, which an import can name.
  connect(b, reps('read_code').filter(id => !b.hasOutgoing.has(id)), reps('assemble_graph'));
  // A step this graph does not know follows the one before it by order alone.
  b.plan.steps.forEach((step, index) => {
    if (!index || KNOWN_STEPS.has(step.id)) return;
    for (const from of reps(b.plan.steps[index - 1].id)) for (const to of reps(step.id)) addEdge(b, from, to, 'order');
  });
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
    edges: [], seenEdges: new Set(), hasOutgoing: new Set(),
    counts: { direct: 0, order: 0, blocked: 0, gap: 0 },
  };
  addPrimaryNodes(b, s.server?.run?.progress);
  wireNeeds(b);
  wirePipelineTracks(b);
  attachGaps(b);
  const layoutKey = `${b.nodes.map(node => node.id).join(',')}|${b.edges.map(edge => edge.id ?? `${edge.from}->${edge.to}`).join(',')}`;
  return { nodes: b.nodes, edges: b.edges, legend: buildLegend(b.counts, b.edges.filter(edge => edge.flow).length), meta: b.meta, layoutKey };
}

/** What a node depends on and, of that, what blocks it: the lines into it and into its frame, so that the details say what is drawn. */
export function upstreamOf(graph: PlanGraph, id: string): { needs: string[]; blockedBy: string[] } {
  const frame = graph.nodes.find(node => node.id === id)?.group;
  const into = graph.edges.filter(edge => edge.to === id || edge.to === frame);
  const from = (edges: readonly GraphEdge[]) => edges.map(edge => edge.from);
  return {
    needs: from(into.filter(edge => edge.style === 'solid' || edge.tone === 'destructive')),
    blockedBy: from(into.filter(edge => edge.tone === 'destructive')),
  };
}

/** What ELK is asked for: every node in the step that holds it, and every line by its id. */
export const layoutGraphOf = (graph: PlanGraph): LayoutGraph => ({
  nodes: graph.nodes.map(node => ({ id: node.id, width: NODE_WIDTH, height: NODE_HEIGHT, parent: node.group })),
  edges: graph.edges.map(edge => ({ id: edge.id!, source: edge.from, target: edge.to })),
});

/** The graph where ELK put it: each line on its own way around the nodes. */
export const placedIn = (graph: PlanGraph, layout: Layout): PlanGraph => ({
  ...graph,
  nodes: graph.nodes.map(node => ({ ...node, ...layout.nodes[node.id] })),
  edges: graph.edges.map(edge => ({ ...edge, points: layout.edges[edge.id!] })),
});
