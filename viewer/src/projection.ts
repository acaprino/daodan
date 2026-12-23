// What the page computes over the server's view (`/api/view`) and flow (`/api/flow`): never grouping or re-projecting the
// envelope, only client-side text filtering, open-group helpers, finding-to-node lookup and flow overlays on visible nodes.
import { frameworkMark } from './marks.ts';

export type Evidence = { path: string; line?: number };
export type EdgeEvidence = Evidence & { target?: string; kind?: string; key?: string };
export type Technology = { id?: string; mark: string; name: string; category: string; evidence: Evidence[] };
export type ScreenFlow = {
  ref: string; name: string; entry?: string; entry_kind: string; complete: boolean; steps: number;
  event?: string; site?: string;
};
export type NodeSources = {
  passive?: { coverage: string; counts: Record<string, number>; alert_without_entry: number };
  alerts?: { rule: string; risk: string; name: string; method: string; url: string }[];
  provenance?: string; generators?: string[];
  field_provenance?: Record<string, { origin: string; author?: string; producer?: string; confirmed_by?: string }>;
  module_category?: string; module_kind?: string; surfaces?: string[]; runnable?: boolean;
};
export type ViewNode = NodeSources & {
  id: string; name: string; kind: string; species?: string; files: string[]; location: string; status?: string;
  group: string | null; level?: string; node_type?: string | null; responsibility?: string;
  lines?: number[]; members?: string[]; mark?: string | null; freshness?: string;
  evidence?: Evidence[]; projects?: Technology[]; other_dependencies?: number;
  surface?: string; ui_kind?: string; technology?: string; root?: string; flows?: ScreenFlow[];
  lit?: number; dim?: boolean; natures?: string[];
  manual?: boolean; conflict?: boolean; analysis_name?: string;
};
export type ViewEdge = {
  id?: string; source: string; target: string; counts: Record<string, number>; status?: string; conflict?: boolean;
  evidence: EdgeEvidence[]; relations?: string[]; generators?: string[]; families?: string[];
  through?: string[]; steps?: ViewEdge[];
  profile?: string; condition?: string;
};
export type OpenGroup = NodeSources & {
  id: string; name: string; kind?: string; species?: string; parent: string | null; natures?: string[];
  projects?: Technology[]; other_dependencies?: number;
  surface?: string; ui_kind?: string; technology?: string; root?: string; analysis_name?: string;
};
export type ViewGap = {
  refs?: string[]; reason: string; cause?: string; remedy?: string; site?: string; source?: string;
  scope?: string; kind?: string; candidates?: string[]; offered?: string[];
};
export type View = {
  grouping: string; nodes: ViewNode[]; open: OpenGroup[]; edges: ViewEdge[]; files: number;
  levels?: string[]; natures?: string[]; mode?: string; absent?: string[];
  profile?: string; profiles?: string[];
  gaps?: ViewGap[]; meta?: Record<string, unknown>; unassigned: { count: number };
};
export type Thing = ViewNode | OpenGroup;

// A technology is listed once for the project, with every module's declaration sites.
export function collectTechnologies(view: Pick<View, 'nodes' | 'open'>): Technology[] {
  const found = new Map<string, Technology>();
  const sites = new Set<string>();
  for (const thing of [...view.nodes, ...view.open]) {
    for (const item of thing.projects ?? []) {
      const key = item.id || item.mark || item.name;
      const combined: Technology = found.get(key) ?? { ...item, evidence: [] };
      for (const site of item.evidence) {
        const at = JSON.stringify([key, site.path, site.line]);
        if (!sites.has(at)) combined.evidence.push(site);
        sites.add(at);
      }
      found.set(key, combined);
    }
  }
  return [...found.values()];
}

export type FlowSummary = {
  ref: string; name: string; entry: string; entry_kind: string; complete: boolean; steps: number;
  site?: string;
  variants?: { name: string; profile?: string; condition?: string }[];
  divergences?: number;
};
export type FlowList = { flows: FlowSummary[]; profile?: string; profiles?: string[] };

export type FlowRelation = {
  source: string; target: string; type: string; origin?: string; site?: string;
  route?: string[]; confidence?: string; handler_confidence?: string; conflict?: boolean; label?: string;
  grades?: string[]; generators?: string[];
  profile?: string; condition?: string; profile_site?: string;
};
// What follows a step, where the source was read: always, `when` a condition holds (null: not known, see `gap`) or `else`.
export type FlowFollower = { to: number; when?: string | null; else?: true; gap?: string; site: string };
export type FlowStep = {
  n: number; parent: number | null; source: string; target: string;
  relation: FlowRelation; proof: Evidence[];
  edge?: string | null;
  edge_reason?: string;
  profile?: string; condition?: string;
  next?: FlowFollower[];  // empty: the flow ends here; absent: nobody verified what follows
};
export type FlowGroup = {
  id: string; name: string;
  entries: { step: number; end: string }[];
  exits: { step: number; end: string }[];
};
export type FlowToProve = {
  group: string; from: string; to: string; enters: string[]; leaves: string[]; reason: string;
};
export type FlowGap = ViewGap;
export type FlowDivergenceBranch = {
  profile: string;
  target: string;
  shown_target: string;
  code_site?: string;
  config_site?: string;
  condition?: string;
  grade?: string;
};
export type FlowDivergence = {
  node: string;
  shown_node: string;
  site?: string;
  branches: FlowDivergenceBranch[];
};
export type FlowDetail = {
  flow: string; entry: string; complete: boolean; steps: FlowStep[];
  evidence_summary?: { steps: number; observed_steps: number; observed_requests: number; uncertain_steps: number; gap_count: number };
  profile?: string;
  variants?: { name: string; profile?: string; condition?: string }[];
  divergences?: FlowDivergence[];
  groups: FlowGroup[]; to_prove: FlowToProve[]; gaps: FlowGap[];
};

// `around`: the thing the part in view is drawn around, where the graph is too large to lay out whole (`part.ts`).
export type FilteredView = { nodes: ViewNode[]; open: OpenGroup[]; edges: ViewEdge[]; filtered: number; around?: string };
export type FlowEdge = { id: string; source: string; target: string; kinds: string[]; labels?: string[]; uncertain?: boolean };

const isObject = (value: unknown): value is Record<string, unknown> => typeof value === 'object' && value !== null && !Array.isArray(value);

// Boundary validation of `/api/view` payloads.
export function parseView(json: unknown): View {
  if (!isObject(json)) throw new Error('la vista non è un oggetto JSON');
  for (const field of ['nodes', 'edges', 'open'] as const) {
    if (!Array.isArray(json[field])) throw new Error(`«${field}» non è un elenco`);
  }
  const unassigned = isObject(json.unassigned) && typeof json.unassigned.count === 'number'
    ? { count: json.unassigned.count } : { count: 0 };
  return {
    ...(json as View),
    grouping: typeof json.grouping === 'string' ? json.grouping : 'modules',
    files: typeof json.files === 'number' ? json.files : 0,
    meta: isObject(json.meta) ? json.meta : {},
    gaps: Array.isArray(json.gaps) ? (json.gaps as ViewGap[]) : [],
    unassigned,
  };
}

export function parseFlowList(json: unknown): FlowList {
  if (!isObject(json) || !Array.isArray(json.flows)) throw new Error('«flows» non è un elenco');
  return json as FlowList;
}

export function parseFlowDetail(json: unknown): FlowDetail {
  if (!isObject(json) || typeof json.flow !== 'string' || !Array.isArray(json.steps)) {
    throw new Error('il flusso non ha i passi attesi');
  }
  return {
    ...(json as FlowDetail),
    groups: Array.isArray(json.groups) ? (json.groups as FlowGroup[]) : [],
    to_prove: Array.isArray(json.to_prove) ? (json.to_prove as FlowToProve[]) : [],
    gaps: Array.isArray(json.gaps) ? (json.gaps as FlowGap[]) : [],
  };
}

export const isOpenGroup = (thing: Thing): thing is OpenGroup => 'parent' in thing;
export const outside = (n: { location?: string }): number => Number(n.location === 'external');
export const opens = (n: ViewNode): boolean => n.files.length > 0 || (n.members ?? []).length > 0;
export const isMoreBlock = (node: { id: string; kind?: string }): boolean => node.kind === 'more' || node.id.startsWith('more:');

// Synthetic block identifier `more:<group>#<k>` (`app_view._block`); regex matches only the numeric block suffix (no grammar).
const BLOCK_SUFFIX = /^\d+$/;
export function blockGroupOf(id: string): string | null {
  if (!id.startsWith('more:')) return null;
  const hash = id.lastIndexOf('#');
  if (hash <= 5 || !BLOCK_SUFFIX.test(id.slice(hash + 1))) return null;
  return id.slice(5, hash);
}

// What a part of the graph is drawn around once `id` is chosen, opened or closed (`part.ts`): a block with its group, which stays when the block opens.
export function aroundOf(id: string): string[] {
  const group = blockGroupOf(id);
  return group === null ? [id] : [group, id];
}

// Hidden item count on a `more:` block («altri N»): reads N from the server's label, falling back to held files or members.
export function blockCount(node: { id: string; kind?: string; name: string; files: readonly string[]; members?: readonly string[] }): number | undefined {
  if (!isMoreBlock(node)) return undefined;
  if (node.name.startsWith('altri ')) {
    const parsed = Number(node.name.slice('altri '.length).trim());
    if (Number.isInteger(parsed) && parsed > 0) return parsed;
  }
  const count = node.files.length || (node.members?.length ?? 0);
  return count > 0 ? count : undefined;
}

export const thingById = (view: View | null, id: string | null): Thing | undefined =>
  (id === null ? undefined : view?.nodes.find(n => n.id === id) ?? view?.open.find(g => g.id === id));
export const markOf = (thing: Thing): string | undefined =>
  (isOpenGroup(thing) ? null : thing.mark) ?? frameworkMark(thing.projects ?? []);

// The node a graph is read from when the one kept is not in it: the one with most relations, inside the group or the block just opened first.
export function rootOf(graph: { nodes: readonly Pick<ViewNode, 'id' | 'group' | 'files' | 'location'>[]; edges: readonly Pick<ViewEdge, 'source' | 'target'>[] }, kept: string): string {
  if (graph.nodes.some(n => n.id === kept)) return kept;
  const degree = new Map<string, number>();
  for (const e of graph.edges) {
    degree.set(e.source, (degree.get(e.source) ?? 0) + 1);
    if (e.target !== e.source) degree.set(e.target, (degree.get(e.target) ?? 0) + 1);
  }
  const related = (id: string) => degree.get(id) ?? 0;
  const group = blockGroupOf(kept) ?? kept;
  const inside = graph.nodes.filter(n => n.group === group);
  return [...(inside.length ? inside : graph.nodes)].sort((a, b) =>
    outside(a) - outside(b) || related(b.id) - related(a.id) || b.files.length - a.files.length)[0]?.id ?? '';
}

type OpenHierarchy = { open: readonly { id: string; parent: string | null }[] };

// The groups left open when `id` closes: nested open groups and any `more:<group>#<k>` blocks belonging to them close too.
export function openWithout(open: readonly string[], view: OpenHierarchy | null, id: string): string[] {
  const gone = closedSet(view, id);
  return open.filter(item => {
    if (gone.has(item)) return false;
    const owner = blockGroupOf(item);
    return owner === null || !gone.has(owner);
  });
}

export function closedSet(view: OpenHierarchy | null, id: string): Set<string> {
  const gone = new Set([id]);
  const groups = view?.open ?? [];
  for (let grew = true; grew;) {
    grew = false;
    for (const group of groups) {
      if (group.parent !== null && gone.has(group.parent) && !gone.has(group.id)) {
        gone.add(group.id);
        grew = true;
      }
    }
  }
  return gone;
}

// Whether `thingId` sits inside any group in `closed` (the closed group will stand for it once collapsed).
export function insideClosed(view: View | null, thingId: string | null, closed: ReadonlySet<string>): boolean {
  if (!view || thingId === null) return false;
  const thing = thingById(view, thingId);
  if (!thing) return false;
  const parent = isOpenGroup(thing) ? thing.parent : thing.group;
  return parent !== null && closed.has(parent);
}

type ToggleSnapshot = {
  open: readonly { id: string }[];
  nodes?: readonly { id: string; kind?: string; group: string | null }[];
};

// The outermost group opened or closed, or whose `more:` block just expanded, so the canvas brings it into view.
export function toggledGroup(before: ToggleSnapshot | null, after: ToggleSnapshot | null): string | null {
  if (!before || !after) return null;
  const was = new Set(before.open.map(group => group.id));
  const is = new Set(after.open.map(group => group.id));
  const changed = [...before.open, ...after.open].find(group => was.has(group.id) !== is.has(group.id))?.id ?? null;
  if (changed !== null) return changed;
  const afterIds = new Set((after.nodes ?? []).map(node => node.id));
  const expanded = (before.nodes ?? []).find(node => isMoreBlock(node) && !afterIds.has(node.id) && node.group !== null && is.has(node.group));
  return expanded?.group ?? null;
}

// Target ids for `GraphCanvas.focus` on a toggled group: small groups still fit whole, while huge open frames lead with
// their `more:` block (if any) or their topmost child so the block button and frame header stay in sight.
export function focusIdsFor(nodes: readonly { id: string; group?: string; y?: number }[], id: string): string[] {
  const inside = nodes.filter(node => node.group === id);
  if (inside.length === 0) return [id];
  const block = inside.find(node => isMoreBlock(node));
  if (block) return [block.id, id];
  let top = inside[0];
  for (const node of inside) if ((node.y ?? Infinity) < (top.y ?? Infinity)) top = node;
  return [top.id, id];
}

// Resolves a finding's project-relative file path to the visible node or open group that stands for it now.
export function findNodeForFile(view: View, file: string): string | null {
  const target = String(view.meta?.target ?? '.').replace(/\/+$/, '');
  const relative = target === '.' || target === '' ? file : file.startsWith(`${target}/`) ? file.slice(target.length + 1) : null;
  if (relative === null) return null;
  const ref = `file:${relative}`;
  const exact = view.nodes.find(n => n.id === ref) ?? view.open.find(g => g.id === ref);
  if (exact) return exact.id;
  const holder = view.nodes.find(n => n.files.includes(relative));
  return holder?.id ?? null;
}

const matchesNode = (node: ViewNode, query: string): boolean =>
  [node.name, node.analysis_name ?? '', node.id, node.responsibility ?? '', ...node.files].join(' ').toLocaleLowerCase().includes(query);

const matchesOpen = (group: OpenGroup, query: string): boolean =>
  [group.name, group.analysis_name ?? '', group.id].join(' ').toLocaleLowerCase().includes(query);

// Client-side text search on the current server view: keeps the selected node and keeps open-group frames that enclose matches.
export function filterView(view: View, text: string, selected: string | null = null): FilteredView {
  const query = text.trim().toLocaleLowerCase();
  if (!query) return { nodes: view.nodes, open: view.open, edges: view.edges, filtered: 0 };
  const keptNodes = view.nodes.filter(node => node.id === selected || matchesNode(node, query));
  const openById = new Map(view.open.map(group => [group.id, group]));
  const keptOpenIds = new Set<string>();
  const keepAncestors = (groupId: string | null) => {
    let cursor = groupId;
    while (cursor !== null && !keptOpenIds.has(cursor)) {
      keptOpenIds.add(cursor);
      cursor = openById.get(cursor)?.parent ?? null;
    }
  };
  for (const node of keptNodes) keepAncestors(node.group);
  for (const group of view.open) {
    if (group.id === selected || matchesOpen(group, query)) keepAncestors(group.id);
  }
  const keptOpen = view.open.filter(group => keptOpenIds.has(group.id));
  const ids = new Set<string>([...keptNodes.map(n => n.id), ...keptOpen.map(g => g.id)]);
  const edges = view.edges.filter(edge => ids.has(edge.source) && ids.has(edge.target));
  return { nodes: keptNodes, open: keptOpen, edges, filtered: view.nodes.length - keptNodes.length };
}
