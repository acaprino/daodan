// What the canvas draws of the graph of the run: its things, the groups open in place around what they hold, its lines and the key of
// the lines.
import type { GraphEdge as Line, GraphLegendEntry, GraphNode as Drawn } from '@acaprino/sigrid/graph';
import { cycleStepsPrefix, flowPathProjection } from '../src/flow-steps.ts';
import { iconFor, NO_ICON } from '../src/icons.ts';
import type { NodeIcon } from '../src/icons.ts';
import type { Layout, LayoutGraph } from '../src/layoutClient.ts';
import { legendOf, LINES } from '../src/lines.ts';
import type { LineKind } from '../src/lines.ts';
import { isViaEdge, litLabel } from '../src/natures.ts';
import { divergingNodeIds } from '../src/profiles.ts';
import { blockCount, isMoreBlock } from '../src/projection.ts';
import type { FlowDetail, FlowEdge } from '../src/projection.ts';
import type { ImageOf } from '../src/scene.ts';
import { LINK_LABEL } from '../src/words.ts';
import { graphEdgeId, isOpenGroup, markOf, nodeFacts, nodeName, opens, outside, relationWords } from './graph.ts';
import type { Graph, GraphEdge, GraphNode, OpenGroup, Thing } from './graph.ts';

// `key` is the name of what is laid out: the canvas fits its view again when it changes.
export type Scene = { nodes: Drawn[]; edges: Line[]; legend: GraphLegendEntry[]; key: string; steps?: ReadonlyMap<string, readonly number[]> };

// At a readable scale only part of a large drawing fits. Start on the node nearest the centroid of the top-level
// boxes so zooming out reveals the rest on every side. A nested box has coordinates relative to its parent.
export function centralNode(nodes: readonly Drawn[]): string | null {
  const boxes = nodes.flatMap(n => n.group || n.x == null || n.y == null ? [] : [
    { id: n.id, x: n.x + (n.width ?? 0) / 2, y: n.y + (n.height ?? 0) / 2 },
  ]);
  if (!boxes.length) return null;
  const x = boxes.reduce((sum, b) => sum + b.x, 0) / boxes.length;
  const y = boxes.reduce((sum, b) => sum + b.y, 0) / boxes.length;
  const distance = (b: typeof boxes[number]) => Math.hypot(b.x - x, b.y - y);
  return boxes.reduce((best, b) => distance(b) < distance(best) ? b : best).id;
}

// Same node sizes as the map's ELK layout: full for group name + facts, compact matching Sigrid's `GraphCanvas compact`.
const SIZE = { width: 256, height: 64 };
const COMPACT_SIZE = { width: 144, height: 32 };
const sizeOf = (compact?: boolean) => (compact ? COMPACT_SIZE : SIZE);

const kindOf = (edge: GraphEdge, onPath = false): LineKind => (edge.conflict || edge.status === 'uncertain' ? 'uncertain'
  : onPath ? 'flow'
  : edge.status === 'observed' ? 'observed' : 'relation');
const flowKindOf = (edge: FlowEdge): LineKind => (edge.uncertain ? 'uncertain' : 'flow');

// What a thing is, by its species (else its kind); a group of any other kind is layers, `funzionalità` keeps the empty slot.
export const iconOf = (thing: Pick<OpenGroup, 'kind' | 'species'> & Partial<Pick<GraphNode, 'location' | 'node_type'>>): NodeIcon => {
  const found = iconFor({ species: thing.species ?? undefined, nodeType: thing.node_type ?? undefined,
    type: thing.location === 'external' ? 'external' : thing.kind ?? '' });
  return found || (thing.species === 'funzionalità' ? NO_ICON : 'layers');
};

// The order the arrows go through: the project before what is outside it, by name, and an open group before what it holds.
function inOrder(nodes: readonly GraphNode[], open: readonly OpenGroup[]): Thing[] {
  const groups = new Set(open.map(group => group.id)), held = new Map<string | null, Thing[]>();
  for (const thing of [...nodes, ...open]) {
    const holder = isOpenGroup(thing) ? thing.parent : thing.group;
    const place = holder !== null && groups.has(holder) ? holder : null, beside = held.get(place);
    if (beside) beside.push(thing);
    else held.set(place, [thing]);
  }
  const far = (thing: Thing) => (isOpenGroup(thing) ? 0 : outside(thing));
  const within = (place: string | null): Thing[] => (held.get(place) ?? []).sort((a, b) => far(a) - far(b) || a.name.localeCompare(b.name, 'it'))
    .flatMap(thing => (isOpenGroup(thing) ? [thing, ...within(thing.id)] : [thing]));
  return within(null);
}

function drawn(
  thing: Thing,
  imageOf: ImageOf,
  layout?: Layout,
  natures?: readonly string[],
  compact = false,
  diverging?: ReadonlySet<string>,
): Drawn {
  const face = { id: thing.id, label: nodeName(thing), icon: iconOf(thing) || undefined, image: imageOf(markOf(thing)) };
  const place = layout ? { ...sizeOf(compact), ...layout.nodes[thing.id] } : compact && !isOpenGroup(thing) ? sizeOf(true) : {};
  if (isOpenGroup(thing)) return { ...place, ...face, open: true, group: thing.parent ?? undefined };
  const external = thing.location === 'external';
  const baseDetail = external ? thing.node_type || undefined : nodeFacts(thing);  // «esterno» is the canvas's own word
  const lit = litLabel(thing.lit, natures);
  const diverges = diverging?.has(thing.id) ? 'divergenza tra profili' : '';
  const hiddenCount = isMoreBlock(thing) ? blockCount(thing) : undefined;
  return {
    ...place, ...face,
    external, detail: compact ? undefined : [lit, diverges, baseDetail].filter(Boolean).join(' · ') || undefined,
    open: opens(thing) ? false : undefined, group: thing.group ?? undefined,
    ...(hiddenCount !== undefined ? { hiddenCount } : {}),
    ...(thing.dim ? { dimmed: true } : {}),
  };
}

// Each relation is a line of its own, also between the same two things. Its words are drawn on a choice, or always on a path, profile-scoped or contracted `… via` line.
function lineOf(edge: GraphEdge, index: number, layout?: Layout, onPath = false, stepNumbers?: readonly number[]): Line {
  const { style, tone } = LINES[kindOf(edge, onPath)];
  const id = graphEdgeId(edge, index);
  const cycle = cycleStepsPrefix(stepNumbers);
  const label = [cycle, relationWords(edge)].filter(Boolean).join(' · ');
  return {
    id, from: edge.source, to: edge.target, points: layout ? layout.edges[id] : undefined, directed: true,
    style, tone, ...(onPath ? { path: true } : {}), label, labelShown: onPath || isViaEdge(edge) || Boolean(edge.profile) ? 'always' : 'chosen',
  };
}

function flowLineOf(edge: FlowEdge, layout?: Layout): Line {
  const { style, tone } = LINES[flowKindOf(edge)];
  const kinds = edge.kinds.map(kind => LINK_LABEL[kind] ?? kind).join(', ');
  const data = edge.labels?.length ? edge.labels.join(', ') : null;
  const label = [kinds, data, edge.uncertain ? 'prova insufficiente' : null].filter(Boolean).join(' · ');
  return {
    id: edge.id, from: edge.source, to: edge.target, points: layout ? layout.edges[edge.id] : undefined, directed: true,
    style, tone, path: true, label, labelShown: 'always',
  };
}

// The key of the lines in view.
export function legendFor(edges: readonly GraphEdge[], flow?: FlowDetail | null, ids?: ReadonlySet<string>): GraphLegendEntry[] {
  if (!flow) return legendOf(edges.map(edge => kindOf(edge)));
  const edgeIds = new Set(edges.map((edge, index) => graphEdgeId(edge, index)));
  const visibleIds = ids ?? new Set(edges.flatMap(edge => [edge.source, edge.target]));
  const projection = flowPathProjection(flow, visibleIds, edgeIds);
  return legendOf([
    ...projection.fallbackEdges.map(flowKindOf),
    ...edges.map((edge, index) => kindOf(edge, projection.pathEdgeIds.has(graphEdgeId(edge, index)))),
  ]);
}

type GraphSlice = Pick<Graph, 'nodes' | 'edges'> & Partial<Pick<Graph, 'open' | 'natures'>> & { flow?: FlowDetail | null; compact?: boolean };

function projectionOf({ nodes, edges, open = [], flow }: GraphSlice) {
  const ids = new Set<string>([...nodes.map(n => n.id), ...open.map(g => g.id)]);
  const edgeIds = new Set<string>(edges.map((edge, index) => graphEdgeId(edge, index)));
  return flowPathProjection(flow ?? null, ids, edgeIds);
}

export function layoutKeyOf(slice: GraphSlice): string {
  const { nodes, edges, open = [], compact } = slice;
  const things = inOrder(nodes, open);
  const projection = projectionOf(slice);
  const edgePart = [
    ...projection.fallbackEdges.map(edge => edge.id),
    ...edges.map(edge => `${edge.source}→${edge.target}${edge.profile ? `@${edge.profile}` : ''}`),
  ].join(',');
  return `${compact ? 'compact|' : ''}${things.map(thing => (isOpenGroup(thing) ? `+${thing.id}` : thing.id)).join(',')}|${edgePart}`;
}

// What ELK is asked to lay out for the App's graph: nested open groups and every line by its id.
export function graphOf(slice: GraphSlice): LayoutGraph {
  const { nodes, edges, open = [], compact } = slice;
  const things = inOrder(nodes, open);
  const groups = new Set(open.map(group => group.id));
  const projection = projectionOf(slice);
  const size = sizeOf(compact);
  const parentOf = (thing: Thing) => {
    const holder = isOpenGroup(thing) ? thing.parent : thing.group;
    return holder !== null && groups.has(holder) ? holder : undefined;
  };
  return {
    nodes: things.map(thing => ({ id: thing.id, ...size, parent: parentOf(thing) })),
    edges: [
      ...projection.fallbackEdges.map(edge => ({ id: edge.id, source: edge.source, target: edge.target })),
      ...edges.map((edge, index) => ({ id: graphEdgeId(edge, index), source: edge.source, target: edge.target })),
    ],
  };
}

export function sceneOf(slice: GraphSlice, imageOf: ImageOf, layout?: Layout): Scene {
  const { nodes, edges, open = [], natures, flow, compact = false } = slice;
  const things = inOrder(nodes, open);
  const projection = projectionOf(slice);
  const diverging = divergingNodeIds(flow ?? null);
  const kinds: LineKind[] = [
    ...projection.fallbackEdges.map(flowKindOf),
    ...edges.map((edge, index) => kindOf(edge, projection.pathEdgeIds.has(graphEdgeId(edge, index)))),
  ];
  return {
    nodes: things.map(thing => drawn(thing, imageOf, layout, natures, compact, diverging)),
    edges: [
      ...projection.fallbackEdges.map(edge => flowLineOf(edge, layout)),
      ...edges.map((edge, index) => {
        const id = graphEdgeId(edge, index);
        return lineOf(edge, index, layout, projection.pathEdgeIds.has(id), projection.stepNumbersByEdge.get(id));
      }),
    ],
    legend: legendOf(kinds),
    key: layoutKeyOf(slice),
    ...(flow ? { steps: projection.steps } : {}),
  };
}
