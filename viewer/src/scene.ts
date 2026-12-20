// What the canvas draws of the server view: nodes and open groups at ELK's places in the colour of their nature, relations in the colour
// of their family, flow steps and the key of the things and the lines.
import type { GraphEdge, GraphLegendEntry, GraphNode } from '@acaprino/sigrid/graph';
import { cycleStepsPrefix, flowPathProjection } from './flow-steps.ts';
import { colorOf, natureLegend } from './kinds.ts';
import type { Layout, LayoutGraph } from './layoutClient.ts';
import { keyLineOf, legendOf, lookOf } from './lines.ts';
import type { KeyLine, LineKind } from './lines.ts';
import { nodeMeta, nodeName, thingIcon } from './names.ts';
import { isViaEdge, litLabel, viaLabel } from './natures.ts';
import { divergingNodeIds, edgeProfileLabel } from './profiles.ts';
import { blockCount, isMoreBlock, isOpenGroup, markOf, opens, outside } from './projection.ts';
import type { FlowDetail, FlowEdge, OpenGroup, Thing, ViewEdge, ViewNode } from './projection.ts';
import { viewEdgeId } from './state.ts';
import { LINK_LABEL, proofLabel, relationCounts } from './words.ts';

export type Drawing = {
  nodes: ViewNode[];
  open: OpenGroup[];
  edges: ViewEdge[];
  direction: 'right' | 'down';
  flow?: FlowDetail | null;
  natures?: readonly string[];
  compact?: boolean;
};

export type Scene = {
  nodes: GraphNode[];
  edges: GraphEdge[];
  direction: Drawing['direction'];
  layoutKey: string;
  steps: ReadonlyMap<string, readonly number[]> | undefined;
  legend: GraphLegendEntry[];
  ids: ReadonlySet<string>;
};

export type ImageOf = (mark: string | undefined) => string | undefined;

// Wide enough for a group's name beside its count, its steps and its toggle arrow; compact matches Sigrid's `GraphCanvas compact` box.
const SIZE = { width: 256, height: 64 };
const COMPACT_SIZE = { width: 144, height: 32 };
const sizeOf = (compact?: boolean) => (compact ? COMPACT_SIZE : SIZE);

const viewEdgeKind = (edge: ViewEdge, onPath = false): LineKind =>
  (edge.conflict || edge.status === 'uncertain' ? 'uncertain' : onPath ? 'flow' : edge.status === 'observed' ? 'observed' : 'relation');
const flowEdgeKind = (edge: FlowEdge): LineKind => (edge.uncertain ? 'uncertain' : 'flow');

function viewEdgeIdSet(edges: readonly ViewEdge[]): Set<string> {
  return new Set(edges.map((edge, index) => viewEdgeId(edge, index)));
}

// Deterministic draw order: internal before external, Italian alphabetical, open groups before what they hold.
export function inOrder(nodes: readonly ViewNode[], open: readonly OpenGroup[]): Thing[] {
  const groups = new Set(open.map(group => group.id));
  const held = new Map<string | null, Thing[]>();
  for (const thing of [...nodes, ...open]) {
    const holder = isOpenGroup(thing) ? thing.parent : thing.group;
    const place = holder !== null && groups.has(holder) ? holder : null;
    const beside = held.get(place);
    if (beside) beside.push(thing);
    else held.set(place, [thing]);
  }
  const far = (thing: Thing) => (isOpenGroup(thing) ? 0 : outside(thing));
  const within = (place: string | null): Thing[] =>
    (held.get(place) ?? [])
      .sort((a, b) => far(a) - far(b) || nodeName(a).localeCompare(nodeName(b), 'it'))
      .flatMap(thing => (isOpenGroup(thing) ? [thing, ...within(thing.id)] : [thing]));
  return within(null);
}

function visibleIdSet(nodes: readonly ViewNode[], open: readonly OpenGroup[]): Set<string> {
  return new Set<string>([...nodes.map(n => n.id), ...open.map(g => g.id)]);
}

export function layoutKeyOf(drawing: Drawing): string {
  // Positions are relative to the parent. The exact graph includes parent changes
  // even when traversal order, labels and the set of visible IDs stay the same.
  return JSON.stringify([drawing.direction, graphOf(drawing)]);
}

export function graphOf({ nodes, open, edges, flow, compact }: Drawing): LayoutGraph {
  const things = inOrder(nodes, open);
  const groups = new Set(open.map(group => group.id));
  const ids = visibleIdSet(nodes, open);
  const projection = flowPathProjection(flow ?? null, ids, viewEdgeIdSet(edges));
  const size = sizeOf(compact);
  const parentOf = (thing: Thing) => {
    const holder = isOpenGroup(thing) ? thing.parent : thing.group;
    return holder !== null && groups.has(holder) ? holder : undefined;
  };
  return {
    nodes: things.map(thing => ({ id: thing.id, ...size, parent: parentOf(thing) })),
    edges: [
      ...projection.fallbackEdges.map(edge => ({ id: edge.id, source: edge.source, target: edge.target })),
      ...edges.map((edge, index) => ({ id: viewEdgeId(edge, index), source: edge.source, target: edge.target })),
    ],
  };
}

function hiddenCountOf(node: ViewNode): number | undefined {
  if (isMoreBlock(node)) return blockCount(node);
  if (!opens(node) || node.kind === 'file') return undefined;
  const count = node.files.length || (node.members?.length ?? 0);
  return count > 0 ? count : undefined;
}

function nodeOf(
  thing: Thing,
  layout: Layout,
  imageOf: ImageOf,
  natures?: readonly string[],
  compact = false,
  diverging?: ReadonlySet<string>,
): GraphNode {
  const base = { ...sizeOf(compact), ...layout.nodes[thing.id], id: thing.id, label: nodeName(thing), icon: thingIcon(thing) || undefined, image: imageOf(markOf(thing)), ...colorOf(thing) };
  if (isOpenGroup(thing)) return { ...base, open: true, group: thing.parent ?? undefined };
  const canOpen = opens(thing);
  const lit = litLabel(thing.lit, natures);
  const meta = nodeMeta({ ...thing, location: undefined });  // «esterno» is the canvas's own word
  const diverges = diverging?.has(thing.id) ? 'divergenza tra profili' : '';
  return {
    ...base,
    detail: compact ? undefined : [lit, diverges, meta].filter(Boolean).join(' · ') || undefined,
    external: thing.location === 'external',
    open: canOpen ? false : undefined,
    group: thing.group ?? undefined,
    hiddenCount: hiddenCountOf(thing),
    ...(thing.dim ? { dimmed: true } : {}),
  };
}

// A line of the followed flow runs (`flow`): a still dot and, with continuous motion, beads.
function viewLineOf(edge: ViewEdge, index: number, layout: Layout, onPath: boolean, stepNumbers?: readonly number[]): GraphEdge {
  const id = viewEdgeId(edge, index);
  const look = lookOf(keyLineOf(viewEdgeKind(edge, onPath), edge));
  const via = viaLabel(edge.through);
  const cycle = cycleStepsPrefix(stepNumbers);
  const profile = edgeProfileLabel(edge);
  const label = [cycle, via, profile, relationCounts(edge.counts), proofLabel(edge.status, edge.conflict, edge.generators)].filter(Boolean).join(' · ');
  return {
    id, from: edge.source, to: edge.target, points: layout.edges[id], directed: true, ...look,
    path: onPath, ...(onPath ? { flow: true } : {}), label, labelShown: onPath || isViaEdge(edge) || Boolean(edge.profile) ? 'always' : 'chosen',
  };
}

function flowLineOf(edge: FlowEdge, layout: Layout): GraphEdge {
  const { style, tone } = lookOf(flowEdgeKind(edge));
  const kinds = edge.kinds.map(kind => LINK_LABEL[kind] ?? kind).join(', ');
  const data = edge.labels?.length ? edge.labels.join(', ') : null;
  const label = [kinds, data, edge.uncertain ? 'prova insufficiente' : null].filter(Boolean).join(' · ');
  return { id: edge.id, from: edge.source, to: edge.target, points: layout.edges[edge.id], directed: true, style, tone, path: true, flow: true, label, labelShown: 'always' };
}

export function sceneOf(drawing: Drawing, layout: Layout, imageOf: ImageOf = () => undefined): Scene {
  const { nodes, open, edges, direction, flow, natures, compact = false } = drawing;
  const things = inOrder(nodes, open);
  const ids = visibleIdSet(nodes, open);
  const projection = flowPathProjection(flow ?? null, ids, viewEdgeIdSet(edges));
  const diverging = divergingNodeIds(flow ?? null);
  const lines: KeyLine[] = [
    ...projection.fallbackEdges.map(flowEdgeKind),
    ...edges.map((edge, index) => keyLineOf(viewEdgeKind(edge, projection.pathEdgeIds.has(viewEdgeId(edge, index))), edge)),
  ];
  return {
    nodes: things.map(thing => nodeOf(thing, layout, imageOf, natures, compact, diverging)),
    edges: [
      ...projection.fallbackEdges.map(edge => flowLineOf(edge, layout)),
      ...edges.map((edge, index) => {
        const id = viewEdgeId(edge, index);
        return viewLineOf(edge, index, layout, projection.pathEdgeIds.has(id), projection.stepNumbersByEdge.get(id));
      }),
    ],
    direction,
    layoutKey: layoutKeyOf(drawing),
    steps: flow ? projection.steps : undefined,
    legend: [...natureLegend(things), ...legendOf(lines)],
    ids,
  };
}
