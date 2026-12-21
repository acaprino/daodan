// What ELK is asked for a drawing and what its answer means: pure, so its test asks the real ELK.
import type { ElkNode, LayoutOptions } from 'elkjs/lib/elk.bundled.js';
import type { Layout, LayoutGraph } from './layoutClient.ts';

// The room inside an open group, the title the canvas draws in its first 44px included.
const GROUP_PADDING = '[top=60,left=16,bottom=16,right=16]';

export function elkGraphOf(graph: LayoutGraph, direction: 'RIGHT' | 'DOWN', before?: Layout): ElkNode {
  // The same in an open group as around it: a group does not take the options of what holds it.
  const baseOptions: LayoutOptions = {
    'elk.direction': direction, 'elk.edgeRouting': 'ORTHOGONAL',
    'elk.spacing.nodeNode': '30', 'elk.spacing.edgeEdge': '12', 'elk.spacing.edgeNode': '18',
    'elk.layered.spacing.nodeNodeBetweenLayers': '80', 'elk.layered.nodePlacement.strategy': 'BRANDES_KOEPF',
  };
  // Official ELK Layered interactive options keep surviving nodes in their layers and order while laying out newly opened children freely.
  const interactiveOptions: LayoutOptions = {
    'elk.layered.cycleBreaking.strategy': 'INTERACTIVE',
    'elk.layered.layering.strategy': 'INTERACTIVE',
    'elk.layered.crossingMinimization.semiInteractive': 'true',
  };
  const held = new Map<string | undefined, LayoutGraph['nodes']>();
  for (const node of graph.nodes) {
    let bucket = held.get(node.parent);
    if (!bucket) held.set(node.parent, bucket = []);
    bucket.push(node);
  }
  const hasPrior = (nodes: LayoutGraph['nodes']) => before !== undefined && nodes.some(node => node.id in before.nodes);
  const rootNodes = held.get(undefined) ?? [];
  const rootInteractive = hasPrior(rootNodes);
  const boxOf = ({ id, width, height }: LayoutGraph['nodes'][number]): ElkNode => {
    const inside = held.get(id);
    const prev = before?.nodes[id];
    const prior = prev ? { x: prev.x, y: prev.y } : {};
    if (inside) {
      const layoutOptions: LayoutOptions = { ...baseOptions, 'elk.padding': GROUP_PADDING };
      if (hasPrior(inside)) Object.assign(layoutOptions, interactiveOptions);
      if (prev) layoutOptions['elk.position'] = `(${prev.x},${prev.y})`;
      return { id, ...prior, layoutOptions, children: inside.map(boxOf) };
    }
    return prev
      ? { id, width, height, ...prior, layoutOptions: { 'elk.position': `(${prev.x},${prev.y})` } }
      : { id, width, height };
  };
  const rootOptions: LayoutOptions = {
    ...baseOptions,
    'elk.algorithm': 'layered',
    // Disable component repacking during interactive updates so disjoint branches do not swap around an expanded group.
    'elk.separateConnectedComponents': rootInteractive ? 'false' : 'true',
    'elk.spacing.componentComponent': '48',
    'elk.aspectRatio': direction === 'DOWN' ? '0.6' : '1.8',
    'elk.padding': '[top=28,left=28,bottom=28,right=28]',
    // Every point of a line is from the corner of the drawing, whatever groups it goes through.
    'elk.json.edgeCoords': 'ROOT',
  };
  if (rootInteractive) Object.assign(rootOptions, interactiveOptions);
  // The groups are laid out with what is around them, so a line crosses their edge. Only where there is one: it costs the
  // separate components and the ratio.
  if (graph.nodes.some(node => node.parent !== undefined)) rootOptions['elk.hierarchyHandling'] = 'INCLUDE_CHILDREN';
  return {
    id: 'root',
    layoutOptions: rootOptions,
    children: rootNodes.map(boxOf),
    edges: graph.edges.map(edge => ({ id: edge.id, sources: [edge.source], targets: [edge.target] })),
  };
}

export function layoutOf(answer: ElkNode): Layout {
  const layout: Layout = { nodes: {}, edges: {} };
  const place = (holder: ElkNode) => {
    for (const node of holder.children ?? []) {
      layout.nodes[node.id] = { x: node.x ?? 0, y: node.y ?? 0, width: node.width ?? 0, height: node.height ?? 0 };
      place(node);
    }
  };
  place(answer);
  for (const edge of answer.edges ?? []) {
    const section = edge.sections?.[0];
    layout.edges[edge.id] = section ? [section.startPoint, ...(section.bendPoints ?? []), section.endPoint] : null;
  }
  return layout;
}
