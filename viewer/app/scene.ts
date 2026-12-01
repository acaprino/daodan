// What the canvas draws of the graph of the run: its things, the groups open in place around what they hold, its lines and the key of
// the lines.
import type { GraphEdge as Line, GraphLegendEntry, GraphNode as Drawn } from '@acaprino/sigrid/graph';
import { iconFor, NO_ICON } from '../src/icons.ts';
import type { NodeIcon } from '../src/icons.ts';
import type { Layout, LayoutGraph } from '../src/layoutClient.ts';
import { legendOf, LINES } from '../src/lines.ts';
import type { LineKind } from '../src/lines.ts';
import { isViaEdge, litLabel } from '../src/natures.ts';
import { blockCount, isMoreBlock } from '../src/projection.ts';
import type { ImageOf } from '../src/scene.ts';
import { graphEdgeId, isOpenGroup, markOf, nodeFacts, nodeName, opens, outside, relationWords } from './graph.ts';
import type { Graph, GraphEdge, GraphNode, OpenGroup, Thing } from './graph.ts';

// `key` is the name of what is laid out: the canvas fits its view again when it changes.
export type Scene = { nodes: Drawn[]; edges: Line[]; legend: GraphLegendEntry[]; key: string };

// Same node size as the map's ELK layout, wide enough for a group name beside its count and controls.
const SIZE = { width: 256, height: 64 };

const kindOf = (edge: GraphEdge): LineKind => (edge.conflict || edge.status === 'uncertain' ? 'uncertain'
  : edge.status === 'observed' ? 'observed' : 'relation');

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

function drawn(thing: Thing, imageOf: ImageOf, layout?: Layout, natures?: readonly string[]): Drawn {
  const face = { id: thing.id, label: nodeName(thing), icon: iconOf(thing) || undefined, image: imageOf(markOf(thing)) };
  const place = layout ? { ...SIZE, ...layout.nodes[thing.id] } : {};
  if (isOpenGroup(thing)) return { ...place, ...face, open: true, group: thing.parent ?? undefined };
  const external = thing.location === 'external';
  const baseDetail = external ? thing.node_type || undefined : nodeFacts(thing);  // «esterno» is the canvas's own word
  const lit = litLabel(thing.lit, natures);
  const hiddenCount = isMoreBlock(thing) ? blockCount(thing) : undefined;
  return {
    ...place, ...face,
    external, detail: [lit, baseDetail].filter(Boolean).join(' · ') || undefined,
    open: opens(thing) ? false : undefined, group: thing.group ?? undefined,
    ...(hiddenCount !== undefined ? { hiddenCount } : {}),
    ...(thing.dim ? { dimmed: true } : {}),
  };
}

// Each relation is a line of its own, also between the same two things. Its words are drawn on a choice, or always on a contracted `… via` line.
function lineOf(edge: GraphEdge, index: number, layout?: Layout): Line {
  const { style, tone } = LINES[kindOf(edge)];
  const id = graphEdgeId(edge, index);
  return { id, from: edge.source, to: edge.target, points: layout ? layout.edges[id] : undefined, directed: true, style, tone, label: relationWords(edge), labelShown: isViaEdge(edge) ? 'always' : 'chosen' };
}

// The key of the lines in view.
export const legendFor = (edges: readonly GraphEdge[]) => legendOf(edges.map(kindOf));

type GraphSlice = Pick<Graph, 'nodes' | 'edges'> & Partial<Pick<Graph, 'open' | 'natures'>>;

export function layoutKeyOf({ nodes, edges, open = [] }: GraphSlice): string {
  const things = inOrder(nodes, open);
  return `${things.map(thing => (isOpenGroup(thing) ? `+${thing.id}` : thing.id)).join(',')}|${edges.map(edge => `${edge.source}→${edge.target}`).join(',')}`;
}

// What ELK is asked to lay out for the App's graph: nested open groups and every line by its id.
export function graphOf({ nodes, edges, open = [] }: GraphSlice): LayoutGraph {
  const things = inOrder(nodes, open);
  const groups = new Set(open.map(group => group.id));
  const parentOf = (thing: Thing) => {
    const holder = isOpenGroup(thing) ? thing.parent : thing.group;
    return holder !== null && groups.has(holder) ? holder : undefined;
  };
  return {
    nodes: things.map(thing => ({ id: thing.id, ...SIZE, parent: parentOf(thing) })),
    edges: edges.map((edge, index) => ({ id: graphEdgeId(edge, index), source: edge.source, target: edge.target })),
  };
}

export function sceneOf({ nodes, edges, open = [], natures }: GraphSlice, imageOf: ImageOf, layout?: Layout): Scene {
  const things = inOrder(nodes, open);
  return {
    nodes: things.map(thing => drawn(thing, imageOf, layout, natures)), edges: edges.map((edge, index) => lineOf(edge, index, layout)),
    legend: legendFor(edges),
    key: layoutKeyOf({ nodes, edges, open }),
  };
}
