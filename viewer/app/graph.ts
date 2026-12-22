// The graph of the run: what is in view with the person's filters, its groups open in place, and its words.
import { frameworkMark } from '../src/marks.ts';
import { natureParams, normalizeNatures, viaLabel } from '../src/natures.ts';
import type { Nature } from '../src/natures.ts';
import { byDistance, partAround } from '../src/part.ts';
import { edgeProfileLabel, normalizeProfile, profileParam } from '../src/profiles.ts';
import { isMoreBlock } from '../src/projection.ts';
export { aroundOf, openWithout, rootOf, toggledGroup } from '../src/projection.ts';
import type { NodeSources, ScreenFlow, ViewGap } from '../src/projection.ts';
import { number, plural, proofLabel, relationCounts, relationKind, STATUS_LABEL, SURFACE_LABEL } from '../src/words.ts';
import { analysisNameOf } from './project.ts';
import type { Project } from './project.ts';
import type { Kept } from './storage.ts';

export type { ScreenFlow };
export type Evidence = { path: string; line?: number };
export type EdgeEvidence = Evidence & { target?: string; kind?: string; key?: string };
export type Technology = { mark: string; name: string; category: string; evidence: Evidence[] };
export type GraphNode = NodeSources & {
  id: string; name: string; kind: string; species?: string; files: string[]; location: string; status?: string; group: string | null; level?: string;
  node_type?: string | null; responsibility?: string; lines?: number[]; members?: string[]; mark?: string | null;
  evidence?: Evidence[]; projects?: Technology[]; other_dependencies?: number;
  surface?: string; ui_kind?: string; technology?: string; root?: string; flows?: ScreenFlow[];
  lit?: number; dim?: boolean; natures?: string[];
  manual?: boolean; conflict?: boolean; analysis_name?: string;  // manual edit, open conflict, and original analysis name when renamed
};
export type GraphEdge = {
  id?: string; source: string; target: string; counts: Record<string, number>; status?: string; conflict?: boolean; evidence: EdgeEvidence[];
  relations?: string[]; through?: string[]; steps?: GraphEdge[]; generators?: string[]; families?: string[];
  profile?: string; condition?: string;
};
// A group open in place: `parent` is the open group that holds it, which comes before it.
export type OpenGroup = NodeSources & {
  id: string; name: string; kind?: string; species?: string; parent: string | null; natures?: string[]; projects?: Technology[]; other_dependencies?: number;
  surface?: string; ui_kind?: string; technology?: string; root?: string; analysis_name?: string;
};
export type Graph = {
  grouping: string; nodes: GraphNode[]; open: OpenGroup[]; edges: GraphEdge[]; files: number; levels?: string[];
  natures?: string[]; mode?: string; absent?: string[];
  profile?: string; profiles?: string[];
  gaps?: ViewGap[]; meta?: { created_at?: string; snapshot_digest?: string }; unassigned: { count: number };
};

export const graphEdgeId = (edge: GraphEdge, index: number): string => edge.id ?? String(index);

// The graph opens its groups in place and applies the nature and profile filters on the graph screen alone; the preview and synthesis ask for the unfiltered first grouping.
export const shownOpen = (kept: Kept) => (kept.screen === 'graph' ? [...kept.graphOpen].sort() : []);
export const shownNatures = (kept: Kept): Nature[] => (kept.screen === 'graph' ? normalizeNatures(kept.natures) : []);
export const shownProfile = (kept: Kept): string | null => (kept.screen === 'graph' ? normalizeProfile(kept.graphProfile) : null);
export const graphQuery = (kept: Kept): URLSearchParams => {
  const params = new URLSearchParams();
  const open = shownOpen(kept);
  if (open.length) params.set('open', JSON.stringify(open));
  for (const [key, value] of Object.entries(natureParams(shownNatures(kept), kept.natureMode))) params.set(key, value);
  for (const [key, value] of Object.entries(profileParam(shownProfile(kept)))) params.set(key, value);
  return params;
};
export const graphKey = (runId: string | undefined, kept: Kept) =>
  `${runId ?? ''} ${JSON.stringify(shownOpen(kept))} ${JSON.stringify(natureParams(shownNatures(kept), kept.natureMode))} ${shownProfile(kept) ?? ''}`;

export const outside = (n: { location?: string }) => Number(n.location === 'external');  // a group of the project before an external node
export const opens = (n: GraphNode) => n.files.length > 0 || (n.members ?? []).length > 0;  // files, or the projects or symbols it holds
// What the graph shows: a node, or a group open in place.
export type Thing = GraphNode | OpenGroup;
export const isOpenGroup = (thing: Thing): thing is OpenGroup => 'parent' in thing;
export const thingById = (graph: Graph | null, id: string): Thing | undefined =>
  graph?.nodes.find(n => n.id === id) ?? graph?.open.find(group => group.id === id);
export const nodeById = (graph: Graph, id: string): GraphNode | undefined => graph.nodes.find(n => n.id === id) ?? graph.nodes[0];

type Filters = Pick<Kept, 'graphSearch' | 'graphRoot' | 'graphDirection' | 'graphDepth' | 'graphAround' | 'graphKind'>;
export const filtersOn = (kept: Filters & Partial<Pick<Kept, 'natures' | 'graphProfile'>>) =>
  kept.graphSearch !== '' || kept.graphDirection !== 'both' || kept.graphDepth !== 'all' || kept.graphKind !== 'all' || (kept.natures?.length ?? 0) > 0 || Boolean(kept.graphProfile);
// What is in view of the graph; `around`: the thing a part of it is drawn around (`near`).
export type Visible = Pick<Graph, 'nodes' | 'open' | 'edges'> & { around?: string };
// `followed`: the things of the flow on the canvas, which stay in that part.
export function visibleGraph(graph: Graph, kept: Filters, project: Project | null = null, followed: readonly string[] = []): Visible {
  let nodes = graph.nodes;
  const edges = graph.edges.filter(e => kept.graphKind === 'all' || Object.keys(e.counts).some(kind => relationKind(kind) === kept.graphKind && e.counts[kind] > 0));
  const start = nodeById(graph, kept.graphRoot);
  if ((kept.graphDepth === '1' || kept.graphDepth === '2') && start) {
    const found = new Set<string>();
    let left = Number(kept.graphDepth);
    const next = (level: readonly string[]) => {
      const at = new Set(level);
      return edges.flatMap(e => [...(kept.graphDirection !== 'in' && at.has(e.source) ? [e.target] : []), ...(kept.graphDirection !== 'out' && at.has(e.target) ? [e.source] : [])]);
    };
    for (const level of byDistance([start.id], next)) {
      level.forEach(id => found.add(id));
      if (left-- === 0) break;
    }
    nodes = nodes.filter(n => found.has(n.id));
  }
  const query = kept.graphSearch.trim().toLowerCase();
  if (query) {
    nodes = nodes.filter(n => {
      const original = analysisNameOf(project, n.id, n.name, n.analysis_name);
      return [n.name, original ?? '', n.id, n.responsibility, ...n.files].join(' ').toLowerCase().includes(query);
    });
  }
  const ids = new Set([...nodes.map(n => n.id), ...graph.open.map(group => group.id)]);  // an open group holds the arrows of its own
  const shown = { nodes, open: graph.open, edges: edges.filter(e => ids.has(e.source) && ids.has(e.target)) };
  return kept.graphDepth === 'near' ? partAround(shown, [...kept.graphAround, ...followed], kept.graphDirection) : shown;
}

// The logo of a thing: its own, or that of the framework its files declare.
export const markOf = (thing: Thing): string | undefined => (isOpenGroup(thing) ? null : thing.mark) ?? frameworkMark(thing.projects ?? []);
export const nodeName = (n: { kind?: string; name: string }) => (n.kind === 'directory' && n.name === '.' ? 'radice del repository' : n.name);
export const nodeState = (n: GraphNode) => (n.location === 'external' ? 'esterno' : STATUS_LABEL[n.status ?? ''] || n.status || 'senza stato');
export function nodeFacts(n: GraphNode): string {
  if (n.location === 'external') return [n.node_type, 'esterno'].filter(Boolean).join(' · ');
  if (isMoreBlock(n) && n.files.length === 0 && (n.members?.length ?? 0) > 0) return `${n.members!.length} elementi · ${nodeState(n)}`;
  if (n.kind === 'applicazione') {
    return [
      n.surface ? (SURFACE_LABEL[n.surface] ?? n.surface) : '',
      n.members?.length ? plural(n.members.length, 'schermata', 'schermate') : '',
      nodeState(n),
    ].filter(Boolean).join(' · ');
  }
  if (n.kind === 'schermata') {
    return [
      n.flows ? plural(n.flows.length, 'flusso', 'flussi') : '',
      nodeState(n),
    ].filter(Boolean).join(' · ');
  }
  return n.kind === 'symbol' ? ['righe ' + (n.lines ?? []).join('–'), n.members ? `${n.members.length} simboli` : '', n.node_type].filter(Boolean).join(' · ')
    : `${n.files.length} file · ${nodeState(n)}`;
}
export const responsibilityOf = (n: GraphNode) => n.responsibility || 'Responsabilità non descritta nel grafo.';
// The name of a node or of an open group, for a line that ends on either.
export function endName(graph: Graph, id: string): string {
  const n = graph.nodes.find(item => item.id === id);
  return n ? nodeName(n) : graph.open.find(group => group.id === id)?.name || id;
}
export const levelLabel = (graph: Graph | null) => graph?.nodes.some(n => n.location === 'external') ? 'Nodi'
  : graph?.grouping === 'modules' ? 'Moduli' : 'Cartelle';
const nodeCount = (graph: Graph) => levelLabel(graph) === 'Nodi' ? plural(graph.nodes.length, 'nodo', 'nodi')
  : graph.grouping === 'modules' ? plural(graph.nodes.length, 'modulo', 'moduli') : plural(graph.nodes.length, 'cartella', 'cartelle');
// The levels of the system map the graph shows, by their own names.
export const levelsName = (graph: Graph | null) => (graph?.levels ?? []).map(level => level[0].toUpperCase() + level.slice(1)).join(' · ');

// What a relation counts, and what proves it: «attraverso 1 · profilo k8s · 2 chiamate, 1 import · osservata in esecuzione».
export const relationWords = (edge: Pick<GraphEdge, 'counts' | 'status' | 'conflict' | 'through' | 'profile' | 'condition' | 'generators'>) =>
  [viaLabel(edge.through), edgeProfileLabel(edge), relationCounts(edge.counts), proofLabel(edge.status, edge.conflict, edge.generators)].filter(Boolean).join(' · ');
export const isUncertain = (edge: Pick<GraphEdge, 'status' | 'conflict'>) => edge.status === 'uncertain' || Boolean(edge.conflict);
// What proves a relation, in words: the code, where nothing else does.
export const proofName = (edge: Pick<GraphEdge, 'status' | 'conflict' | 'generators'>) => proofLabel(edge.status, edge.conflict, edge.generators) || 'dal codice';
// What the graph holds, and what in it is not sure or is missing.
export function graphVerdict(graph: Graph, missing: number): { sure: boolean; title: string } {
  const uncertain = graph.edges.filter(isUncertain).length;
  const things = nodeCount(graph);
  const doubts = [uncertain > 0 && plural(uncertain, 'incerta', 'incerte'),
    missing > 0 && plural(missing, 'informazione mancante', 'informazioni mancanti')].filter(Boolean).join(', ');
  return { sure: doubts === '', title: `Il grafo ha ${things} e ${plural(graph.edges.length, 'relazione', 'relazioni')}${doubts && `: ${doubts}`}.` };
}
export const buildCounts = (graph: Graph | null) => (graph
  ? `${nodeCount(graph)} · ${graph.edges.length} relazioni · ${number(graph.files)} file` : '—');
