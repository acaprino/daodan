// The part of a graph drawn in place of one too large to lay out: what is nearest to the thing the person looks at. Its things and its
// lines are those of the whole graph, with their ids and their evidence.
import { rootOf } from './projection.ts';
import type { ViewNode } from './projection.ts';

type Node = Pick<ViewNode, 'id' | 'group' | 'files' | 'location'>;
type Group = { id: string; parent: string | null };
type Line = { source: string; target: string };
export type Direction = 'out' | 'in' | 'both';
type Slice<N extends Node, G extends Group, E extends Line> = { nodes: N[]; open: G[]; edges: E[] };

// About the size of `polar`, a real graph ELK places in a sixth of its time: benchmarks/codebase-explorer, «Real graphs on the page».
const MOST = { things: 150, lines: 350 };

export const tooLarge = ({ nodes, open, edges }: Slice<Node, Group, Line>): boolean =>
  nodes.length + open.length > MOST.things || edges.length > MOST.lines;

// Breadth-first search: what is reached from `start`, one distance at a time, `start` itself first.
export function* byDistance(start: readonly string[], next: (level: readonly string[]) => readonly string[]): Generator<string[]> {
  const found = new Set(start);
  for (let level = [...found]; level.length > 0;) {
    yield level;
    level = [...new Set(next(level))].filter(id => !found.has(id));
    level.forEach(id => found.add(id));
  }
}

// It starts from the things `wanted` or, where the graph has none of them, from its node with most relations. Of what is equally near, what
// has most lines comes first, and where something is left out nothing farther is drawn. With a `direction` it follows the lines that way
// alone, and draws nothing they do not lead to. `around` is the first of the start: absent where the graph is whole.
export function partAround<N extends Node, G extends Group, E extends Line>(graph: Slice<N, G, E>, wanted: readonly string[], direction: Direction = 'both'): Slice<N, G, E> & { around?: string } {
  if (direction === 'both' && !tooLarge(graph)) return graph;
  const holderOf = new Map([...graph.nodes.map(node => [node.id, node.group] as const), ...graph.open.map(group => [group.id, group.parent] as const)]);
  const ids = [...holderOf.keys()];
  const lines = new Map<string, E[]>(ids.map(id => [id, []]));
  for (const edge of graph.edges) for (const end of new Set([edge.source, edge.target])) lines.get(end)?.push(edge);
  const linesOf = (id: string) => lines.get(id) ?? [];
  const held = new Map<string, string[]>(graph.open.map(group => [group.id, []]));
  for (const [id, holder] of holderOf) if (holder !== null) held.get(holder)?.push(id);
  const framesOf = (id: string): string[] => {  // the open groups it is in: they are drawn with it
    const holder = holderOf.get(id) ?? null;
    return holder !== null && held.has(holder) ? [holder, ...framesOf(holder)] : [];
  };
  const ledTo = (id: string) => linesOf(id).flatMap(edge => [...(direction === 'in' ? [] : [edge.target]), ...(direction === 'out' ? [] : [edge.source])]);
  const beside = (id: string) => [...ledTo(id), ...(held.get(id) ?? []), ...framesOf(id)];
  const start = wanted.filter(id => holderOf.has(id));
  if (!start.length) start.push(rootOf(graph, wanted[0] ?? ''));

  const shown = new Set<string>();
  let drawn = 0;
  for (const level of [...byDistance(start, near => near.flatMap(beside)), ...(direction === 'both' ? [ids] : [])]) {  // last, what nothing leads to
    let all = true;
    if (shown.size) level.sort((a, b) => linesOf(b).length - linesOf(a).length);
    for (const id of level) {
      if (shown.has(id)) continue;
      const added = new Set([id, ...framesOf(id)].filter(one => !shown.has(one)));
      const more = new Set([...added].flatMap(linesOf).filter(edge => [edge.source, edge.target].every(end => shown.has(end) || added.has(end))));
      if (shown.size + added.size > MOST.things || drawn + more.size > MOST.lines) { all = false; continue; }
      added.forEach(one => shown.add(one));
      drawn += more.size;
    }
    if (!all) break;
  }
  return {
    nodes: graph.nodes.filter(node => shown.has(node.id)), open: graph.open.filter(group => shown.has(group.id)),
    edges: graph.edges.filter(edge => shown.has(edge.source) && shown.has(edge.target)), around: start[0],
  };
}
