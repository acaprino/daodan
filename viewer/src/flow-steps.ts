// Pure flow step projection and bidirectional step <-> edge selection shared by the map and the App.
import type { Evidence, FlowDetail, FlowEdge, FlowFollower, FlowStep } from './projection.ts';
import { LINK_LABEL, stepProofLabel } from './words.ts';

export type StepRow = {
  n: number;
  parent: number | null;
  source: string;
  target: string;
  edge: string | null;
  edgeReason: string | null;
  verb: string;
  label: string | null;
  proofs: string[];
  origin: string | null;
  route: string | null;
  proofNote: string | null;
  condition: string | null;
  profile: string | null;
  relationSource: string;
  relationTarget: string;
  declared: boolean;  // the flow says what follows its steps
  followers: { to: number; text: string; proof: string }[];
  path: string | null;  // where the step stands in a flow whose succession was read: a start, an end or still to verify
};

export type CrossingLine = {
  groupId: string;
  groupName: string;
  direction: 'entry' | 'exit';
  step: number;
  end: string;
  text: string;
};

export type FlowPathProjection = {
  pathEdgeIds: Set<string>;
  stepNumbersByEdge: Map<string, number[]>;
  fallbackEdges: FlowEdge[];
  steps: Map<string, number[]>;
};

const formatSite = (at: Evidence): string => `${at.path}${at.line ? `:${at.line}` : ''}`;

// Readable short name for an internal flow end (`symbol:pay/a.py::charge` -> `a.py · charge`, `file:pay/api.ts` -> `api.ts`).
export function shortEnd(ref: string): string {
  if (ref.startsWith('symbol:')) {
    const rest = ref.slice('symbol:'.length);
    const [path, symbol] = rest.split('::');
    const file = path.split('/').at(-1) ?? path;
    return symbol ? `${file} · ${symbol}` : file;
  }
  if (ref.startsWith('file:')) return ref.slice('file:'.length).split('/').at(-1) ?? ref;
  return ref;
}

export function stepProofSites(step: FlowStep): string[] {
  const sites = (step.proof ?? []).map(formatSite).filter(Boolean);
  if (sites.length > 0) return sites;
  return step.relation.site ? [step.relation.site] : [];
}

function followerText(item: FlowFollower): string {
  const way = item.else ? 'altrimenti' : item.when ? `se ${item.when}` : item.when === null ? 'condizione da verificare' : 'poi';
  return `${way} → passo ${item.to}`;
}

export function stepRowOf(step: FlowStep, declared = false, started = false): StepRow {
  const { relation } = step;
  const condition = step.condition ?? relation.condition ?? null;
  const profile = step.profile ?? relation.profile ?? null;
  return {
    n: step.n,
    parent: step.parent,
    source: step.source,
    target: step.target,
    edge: step.edge ?? null,
    edgeReason: step.edge ? null : (step.edge_reason ?? null),
    verb: LINK_LABEL[relation.type] ?? relation.type,
    label: relation.label ?? null,
    proofs: stepProofSites(step),
    origin: relation.origin ?? null,
    route: relation.route?.length ? relation.route.slice(1).join(' ') || relation.route.join(' ') : null,
    proofNote: stepProofLabel(relation) || null,
    condition: condition || null,
    profile: profile || null,
    relationSource: relation.source,
    relationTarget: relation.target,
    declared,
    followers: (step.next ?? []).map(item => ({
      to: item.to, text: followerText(item), proof: [item.site, item.gap].filter(Boolean).join(' · '),
    })),
    path: !declared ? null : [
      started && step.parent === null && 'inizio',
      !step.next ? 'successione da verificare' : step.next.length === 0 && 'fine del percorso',
    ].filter(Boolean).join(' · ') || null,
  };
}

export function stepRows(flow: FlowDetail | null): StepRow[] {
  if (!flow) return [];
  const declared = flow.steps.some(step => step.next);
  // A step nothing leads to is a start only when what follows every other step is known.
  const started = flow.steps.every(step => step.next);
  return flow.steps.map(step => stepRowOf(step, declared, started));
}

export function stepMetaText(row: StepRow): string {
  return [row.route, row.proofs[0], row.origin, row.proofNote].filter(Boolean).join(' · ');
}

// Closed-group boundary lines: «entra in Pagamenti da a.py · charge (passo 1)» / «esce da Pagamenti da b.py · record (passo 3)».
export function groupCrossings(flow: FlowDetail | null): CrossingLine[] {
  if (!flow) return [];
  const lines: CrossingLine[] = [];
  for (const group of flow.groups) {
    for (const entry of group.entries) {
      lines.push({
        groupId: group.id,
        groupName: group.name,
        direction: 'entry',
        step: entry.step,
        end: entry.end,
        text: `entra in ${group.name} da ${shortEnd(entry.end)} (passo ${entry.step})`,
      });
    }
    for (const exit of group.exits) {
      lines.push({
        groupId: group.id,
        groupName: group.name,
        direction: 'exit',
        step: exit.step,
        end: exit.end,
        text: `esce da ${group.name} da ${shortEnd(exit.end)} (passo ${exit.step})`,
      });
    }
  }
  return lines;
}

// Unproved paths through closed groups: «da dimostrare: nessun arco dentro Pagamenti lega …».
export function toProveLines(flow: FlowDetail | null, nameOf: (id: string) => string): string[] {
  if (!flow) return [];
  const groupNames = new Map(flow.groups.map(group => [group.id, group.name]));
  return flow.to_prove.map(item => {
    const groupName = groupNames.get(item.group) ?? nameOf(item.group);
    const enters = item.enters.map(shortEnd).join(', ');
    const leaves = item.leaves.map(shortEnd).join(', ');
    const span = `${nameOf(item.from)} → ${nameOf(item.to)}`;
    return enters && leaves
      ? `da dimostrare: nessun arco dentro ${groupName} lega ${enters} a ${leaves} (${span})`
      : `da dimostrare: ${item.reason} (${span})`;
  });
}

// The things the steps of `flow` go through.
export const flowEnds = (flow: FlowDetail | null): string[] => (flow?.steps ?? []).flatMap(step => [step.source, step.target]);

// Exact view edge ids referenced by the steps of `flow` (set by `app_view.flow`).
export function flowEdgeIds(flow: FlowDetail | null): Set<string> {
  const ids = new Set<string>();
  for (const step of flow?.steps ?? []) {
    if (step.edge) ids.add(step.edge);
  }
  return ids;
}

// Edge selected on canvas -> step numbers highlighted in the flow's step list.
export function stepsForEdge(flow: FlowDetail | null, edgeId: string | null): Set<number> {
  if (!flow || !edgeId) return new Set();
  const matched = new Set<number>();
  for (const step of flow.steps) {
    if (step.edge === edgeId) matched.add(step.n);
  }
  return matched;
}

export function cycleStepsPrefix(numbers: readonly number[] | undefined): string | null {
  if (!numbers || numbers.length < 2) return null;
  return `passi ${numbers.join(', ')}`;
}

// Projects an active flow onto visible nodes and view edges: view edges named by `step.edge` become path edges directly
// (keeping parallel edges distinct by id); cross-node steps without a resolved view edge fall back to synthetic overlay edges.
export function flowPathProjection(
  flow: FlowDetail | null,
  visibleIds: ReadonlySet<string>,
  viewEdgeIds: ReadonlySet<string>,
): FlowPathProjection {
  const pathEdgeIds = new Set<string>();
  const stepNumbersByEdge = new Map<string, number[]>();
  const steps = new Map<string, number[]>();
  const fallbackByPair = new Map<string, FlowEdge>();
  if (!flow) return { pathEdgeIds, stepNumbersByEdge, fallbackEdges: [], steps };

  const markNode = (id: string, n: number) => {
    if (!visibleIds.has(id)) return;
    const list = steps.get(id);
    if (list) {
      if (!list.includes(n)) list.push(n);
    } else {
      steps.set(id, [n]);
    }
  };
  const markEdge = (edgeId: string, n: number) => {
    pathEdgeIds.add(edgeId);
    const list = stepNumbersByEdge.get(edgeId);
    if (list) {
      if (!list.includes(n)) list.push(n);
    } else {
      stepNumbersByEdge.set(edgeId, [n]);
    }
  };

  if (flow.steps.length === 0 && visibleIds.has(flow.entry)) markNode(flow.entry, 1);
  for (const step of flow.steps) {
    markNode(step.source, step.n);
    markNode(step.target, step.n);
    if (step.edge && viewEdgeIds.has(step.edge)) {
      markEdge(step.edge, step.n);
      continue;
    }
    if (step.source === step.target || !visibleIds.has(step.source) || !visibleIds.has(step.target)) continue;
    // Steps with an explicit `edge: null` and `edge_reason` have no view arrow; only legacy steps with `edge === undefined`
    // synthesize an overlay arrow so existing fixtures without backend edge resolution stay intact.
    if (step.edge === null && step.edge_reason) continue;
    const pairKey = `${step.source}->${step.target}`;
    const existing = fallbackByPair.get(pairKey);
    const uncertain = Boolean(step.relation.conflict) || step.relation.confidence === 'uncertain'
      || step.relation.handler_confidence === 'uncertain';
    if (existing) {
      if (!existing.kinds.includes(step.relation.type)) existing.kinds.push(step.relation.type);
      if (step.relation.label && !existing.labels?.includes(step.relation.label)) {
        existing.labels = [...(existing.labels ?? []), step.relation.label];
      }
      if (uncertain) existing.uncertain = true;
    } else {
      fallbackByPair.set(pairKey, {
        id: `flow:${pairKey}`,
        source: step.source,
        target: step.target,
        kinds: [step.relation.type],
        ...(step.relation.label ? { labels: [step.relation.label] } : {}),
        ...(uncertain ? { uncertain: true } : {}),
      });
    }
  }
  return { pathEdgeIds, stepNumbersByEdge, fallbackEdges: [...fallbackByPair.values()], steps };
}
