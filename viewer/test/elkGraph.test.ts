import { test } from 'node:test';
import assert from 'node:assert/strict';
import Bundled from 'elkjs/lib/elk.bundled.js';
import { elkGraphOf, layoutOf } from '../src/elkGraph.ts';
import type { Layout, LayoutGraph, Point } from '../src/layoutClient.ts';

const ELK = (Bundled as unknown as { default?: typeof Bundled }).default ?? Bundled;
const TITLE = 44;  // the title of an open group, as the canvas draws it
const box = (id: string, parent?: string) => ({ id, width: 256, height: 64, parent });
// Two groups, one in the other, and what is around them; a line in a group, one out of it, one into the inner one, one to a group.
const NESTED: LayoutGraph = {
  nodes: [box('user'), box('web'), box('page', 'web'), box('api', 'web'), box('inner', 'web'), box('deep', 'inner'), box('store')],
  edges: [
    { id: 'in', source: 'page', target: 'api' }, { id: 'out', source: 'api', target: 'store' },
    { id: 'into', source: 'user', target: 'deep' }, { id: 'group', source: 'user', target: 'web' },
  ],
};
const PARENTS = new Map(NESTED.nodes.map(node => [node.id, node.parent]));
const FLAT: LayoutGraph = { nodes: ['a', 'b', 'c'].map(id => box(id)), edges: [{ id: 'ab', source: 'a', target: 'b' }] };
const laidOut = async (graph: LayoutGraph, direction: 'RIGHT' | 'DOWN', before?: Layout) =>
  layoutOf(await new ELK().layout(elkGraphOf(graph, direction, before)));

// The place of a node from the corner of the drawing: its groups' corners and its own.
function cornerOf(layout: Layout, id: string): Point {
  const own = layout.nodes[id], parent = PARENTS.get(id);
  if (parent === undefined) return { x: own.x, y: own.y };
  const base = cornerOf(layout, parent);
  return { x: base.x + own.x, y: base.y + own.y };
}
function onEdge(layout: Layout, id: string, at: Point): boolean {
  const { x, y } = cornerOf(layout, id), { width, height } = layout.nodes[id];
  const near = (a: number, b: number) => Math.abs(a - b) < 1.5;
  const within = (value: number, from: number, size: number) => value > from - 1.5 && value < from + size + 1.5;
  return ((near(at.x, x) || near(at.x, x + width)) && within(at.y, y, height)) || ((near(at.y, y) || near(at.y, y + height)) && within(at.x, x, width));
}

test('what an open group holds is asked for in it, with the options of the drawing and room for its title', () => {
  const asked = elkGraphOf(NESTED, 'DOWN');
  assert.deepEqual(asked.children!.map(node => node.id), ['user', 'web', 'store']);
  const web = asked.children![1], inner = web.children![2];
  assert.deepEqual([web.children!.map(node => node.id), inner.children!.map(node => node.id)], [['page', 'api', 'inner'], ['deep']]);
  for (const group of [web, inner]) {
    assert.deepEqual([group.width, group.height], [undefined, undefined]);  // as large as what it holds
    assert.equal(group.layoutOptions!['elk.direction'], 'DOWN');
    assert.ok(Number(/top=(\d+)/.exec(group.layoutOptions!['elk.padding'])![1]) >= TITLE);
  }
  assert.deepEqual(asked.edges!.map(edge => [edge.id, edge.sources, edge.targets]), NESTED.edges.map(edge => [edge.id, [edge.source], [edge.target]]));
  assert.equal(asked.layoutOptions!['elk.hierarchyHandling'], 'INCLUDE_CHILDREN');
  // With no open group nothing is nested, and the separate components are laid out by themselves.
  assert.equal(elkGraphOf(FLAT, 'RIGHT').layoutOptions!['elk.hierarchyHandling'], undefined);
});

for (const direction of ['RIGHT', 'DOWN'] as const) {
  test(`ELK puts each thing in its group, under the title and from its corner, and the routes from the corner of the drawing (${direction})`, async () => {
    const layout = await laidOut(NESTED, direction);
    assert.deepEqual(Object.keys(layout.nodes).sort(), NESTED.nodes.map(node => node.id).sort());
    for (const node of NESTED.nodes) {
      const { x, y, width, height } = layout.nodes[node.id];
      if (node.parent === undefined) continue;
      const group = layout.nodes[node.parent];
      assert.ok(x >= 0 && y >= TITLE && x + width <= group.width && y + height <= group.height, `${node.id} in ${node.parent}`);
    }
    for (const id of ['user', 'page', 'api', 'deep', 'store']) assert.deepEqual([layout.nodes[id].width, layout.nodes[id].height], [256, 64]);
    for (const edge of NESTED.edges) {
      const route = layout.edges[edge.id]!;
      assert.ok(route.length >= 2, edge.id);
      assert.ok(onEdge(layout, edge.source, route[0]), `${edge.id} leaves ${edge.source}`);
      assert.ok(onEdge(layout, edge.target, route[route.length - 1]), `${edge.id} reaches ${edge.target}`);
    }
    const along = direction === 'RIGHT' ? 'x' : 'y';
    assert.ok(cornerOf(layout, 'page')[along] < cornerOf(layout, 'api')[along]);
    assert.ok(cornerOf(layout, 'api')[along] < cornerOf(layout, 'store')[along]);
  });
}

test('a drawing with no open group is laid out as ever, and a line with no route has none', async () => {
  const layout = await laidOut(FLAT, 'RIGHT');
  assert.ok(layout.nodes.a.x + 256 < layout.nodes.b.x);
  assert.equal(layout.edges.ab!.length >= 2, true);
  assert.deepEqual(layoutOf({ id: 'root', edges: [{ id: 'lost', sources: ['a'], targets: ['b'] }] }), { nodes: {}, edges: { lost: null } });
});

test('a line between an open group and what it holds does not stop the layout', async () => {
  const graph: LayoutGraph = { ...NESTED, edges: [...NESTED.edges, { id: 'down', source: 'web', target: 'page' }, { id: 'up', source: 'deep', target: 'web' }] };
  const layout = await laidOut(graph, 'RIGHT');
  assert.deepEqual(Object.keys(layout.nodes).sort(), graph.nodes.map(node => node.id).sort());
});

test('interactive ELK options pass surviving positions and keep newly opened children free', async () => {
  const closed: LayoutGraph = {
    nodes: ['keepA', 'keepB', 'lead', 'group'].map(id => box(id)),
    edges: [{ id: 'k', source: 'keepA', target: 'keepB' }, { id: 'l', source: 'lead', target: 'group' }],
  };
  const initial = await laidOut(closed, 'RIGHT');
  const openedGraph: LayoutGraph = {
    nodes: [...closed.nodes, box('c1', 'group'), box('c2', 'group')],
    edges: [{ id: 'k', source: 'keepA', target: 'keepB' }, { id: 'l', source: 'lead', target: 'c1' }, { id: 'in', source: 'c1', target: 'c2' }],
  };
  const asked = elkGraphOf(openedGraph, 'RIGHT', initial);
  assert.equal(asked.layoutOptions!['elk.layered.cycleBreaking.strategy'], 'INTERACTIVE');
  assert.equal(asked.layoutOptions!['elk.layered.layering.strategy'], 'INTERACTIVE');
  assert.equal(asked.layoutOptions!['elk.layered.crossingMinimization.semiInteractive'], 'true');
  assert.equal(asked.layoutOptions!['elk.separateConnectedComponents'], 'false');
  const groupNode = asked.children!.find(node => node.id === 'group')!;
  assert.equal(groupNode.x, initial.nodes.group.x);
  assert.equal(groupNode.y, initial.nodes.group.y);
  assert.equal(groupNode.layoutOptions!['elk.position'], `(${initial.nodes.group.x},${initial.nodes.group.y})`);
  assert.equal(groupNode.layoutOptions!['elk.layered.layering.strategy'], undefined);
  assert.equal(groupNode.children![0].layoutOptions, undefined);
});

test('with free space, opening and closing a group preserves order and positions of a disjoint branch', async () => {
  const closed: LayoutGraph = {
    nodes: ['keepA', 'keepB', 'keepC', 'lead', 'mid', 'target'].map(id => box(id)),
    edges: [
      { id: 'k1', source: 'keepA', target: 'keepB' }, { id: 'k2', source: 'keepB', target: 'keepC' },
      { id: 'b1', source: 'lead', target: 'mid' }, { id: 'b2', source: 'mid', target: 'target' },
    ],
  };
  const initial = await laidOut(closed, 'RIGHT');
  // Whichever 3-node branch ELK placed on top stays disjoint; open the tail of the lower branch (free space right & below).
  const keepOnTop = initial.nodes.keepA.y < initial.nodes.lead.y;
  const [topA, topB, topC, botA, botB, botTail] = keepOnTop
    ? ['keepA', 'keepB', 'keepC', 'lead', 'mid', 'target']
    : ['lead', 'mid', 'target', 'keepA', 'keepB', 'keepC'];
  assert.ok(initial.nodes[topA].x < initial.nodes[topB].x && initial.nodes[topB].x < initial.nodes[topC].x);
  assert.ok(initial.nodes[topA].y < initial.nodes[botA].y);

  // Case 1: opening the lower tail with a group-border edge keeps every node of the disjoint branch at its exact (x, y).
  const openedBorder: LayoutGraph = {
    nodes: [...closed.nodes, box('c1', botTail), box('c2', botTail)],
    edges: [...closed.edges, { id: 'in', source: 'c1', target: 'c2' }],
  };
  const atBorder = await laidOut(openedBorder, 'RIGHT', initial);
  const closedBorder = await laidOut(closed, 'RIGHT', atBorder);
  for (const state of [atBorder, closedBorder]) {
    for (const id of [topA, topB, topC]) {
      assert.deepEqual({ x: state.nodes[id].x, y: state.nodes[id].y }, { x: initial.nodes[id].x, y: initial.nodes[id].y }, id);
    }
    assert.ok(state.nodes[topA].y < state.nodes[botA].y && state.nodes[topC].y < state.nodes[botTail].y);
  }

  // Case 2: a cross-hierarchy edge (`botB -> c1`) into the opened tail keeps `topA` and `topB` exact and shifts `topC`
  // horizontally by at most the 6px hierarchical routing channel, with 0px vertical shift, returning to exact on close.
  const openedCross: LayoutGraph = {
    nodes: [...closed.nodes, box('c1', botTail), box('c2', botTail)],
    edges: [
      { id: 'k1', source: topA, target: topB }, { id: 'k2', source: topB, target: topC },
      { id: 'b1', source: botA, target: botB }, { id: 'b2', source: botB, target: 'c1' }, { id: 'in', source: 'c1', target: 'c2' },
    ],
  };
  const atCross = await laidOut(openedCross, 'RIGHT', initial);
  for (const id of [topA, topB]) {
    assert.deepEqual({ x: atCross.nodes[id].x, y: atCross.nodes[id].y }, { x: initial.nodes[id].x, y: initial.nodes[id].y }, id);
  }
  assert.equal(atCross.nodes[topC].y, initial.nodes[topC].y);
  assert.ok(Math.abs(atCross.nodes[topC].x - initial.nodes[topC].x) <= 6, `topC dx=${atCross.nodes[topC].x - initial.nodes[topC].x}`);
  const closedCross = await laidOut(closed, 'RIGHT', atCross);
  for (const id of [topA, topB, topC]) {
    assert.deepEqual({ x: closedCross.nodes[id].x, y: closedCross.nodes[id].y }, { x: initial.nodes[id].x, y: initial.nodes[id].y }, id);
  }
});

test('when space is needed, external nodes shift without overlap, keep relative order, and displacement is bounded', async () => {
  const closed: LayoutGraph = {
    nodes: ['topA', 'topB', 'botA', 'botB'].map(id => box(id)),
    edges: [{ id: 't', source: 'topA', target: 'topB' }, { id: 'b', source: 'botA', target: 'botB' }],
  };
  const initial = await laidOut(closed, 'RIGHT');
  const firstOnTop = initial.nodes.topA.y < initial.nodes.botA.y;
  const [groupId, rightId, otherA, otherB] = firstOnTop ? ['topA', 'topB', 'botA', 'botB'] : ['botA', 'botB', 'topA', 'topB'];

  const expandedGraph: LayoutGraph = {
    nodes: [...closed.nodes, box('g1', groupId), box('g2', groupId)],
    edges: [
      { id: 'in', source: 'g1', target: 'g2' },
      { id: 'out', source: 'g2', target: rightId },
      { id: 'other', source: otherA, target: otherB },
    ],
  };
  const expanded = await laidOut(expandedGraph, 'RIGHT', initial);
  const groupBox = expanded.nodes[groupId];
  const extraWidth = groupBox.width - initial.nodes[groupId].width;
  const extraHeight = groupBox.height - initial.nodes[groupId].height;
  assert.ok(extraWidth > 0 && extraHeight > 0);

  // Relative order and non-overlap of the external branch are preserved.
  assert.ok(expanded.nodes[groupId].x < expanded.nodes[rightId].x);
  assert.ok(expanded.nodes[otherA].x < expanded.nodes[otherB].x);
  assert.equal(expanded.nodes[otherA].y, expanded.nodes[otherB].y);
  assert.ok(groupBox.y + groupBox.height < expanded.nodes[otherA].y);

  // Measured displacement of external nodes: ELK shifts `otherA -> otherB` as a rigid pair within the extra room
  // needed by the opened group (+6px routing channel for the cross-hierarchy edge out of the group).
  const otherADx = expanded.nodes[otherA].x - initial.nodes[otherA].x;
  const otherADy = expanded.nodes[otherA].y - initial.nodes[otherA].y;
  const rightDx = expanded.nodes[rightId].x - initial.nodes[rightId].x;
  assert.ok(otherADx >= 0 && otherADx <= extraWidth + 6, `otherA dx=${otherADx}, extraWidth=${extraWidth}`);
  assert.ok(otherADy > 0 && otherADy <= extraHeight, `otherA dy=${otherADy}, extraHeight=${extraHeight}`);
  assert.ok(rightDx > 0 && rightDx <= extraWidth + 6, `right dx=${rightDx}, extraWidth=${extraWidth}`);

  // Closing the group back preserves relative order of every node.
  const reclosed = await laidOut(closed, 'RIGHT', expanded);
  assert.ok(reclosed.nodes[groupId].x < reclosed.nodes[rightId].x);
  assert.ok(reclosed.nodes[otherA].x < reclosed.nodes[otherB].x);
  assert.ok(reclosed.nodes[groupId].y < reclosed.nodes[otherA].y);
});
