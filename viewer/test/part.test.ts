import { test } from 'node:test';
import assert from 'node:assert/strict';
import { byDistance, partAround, tooLarge } from '../src/part.ts';
import type { View, ViewEdge, ViewNode } from '../src/projection.ts';

const node = (id: string, group: string | null = null): ViewNode => ({ id, name: id, kind: 'component', files: [id], location: 'internal', group });
const edge = (source: string, target: string): ViewEdge => ({ id: `${source}->${target}`, source, target, counts: { calls: 1 }, evidence: [{ path: `${source}.ts`, line: 1, target: `${target}.ts` }] });
const names = (prefix: string, count: number) => Array.from({ length: count }, (_, n) => `${prefix}${n}`);
const graphOf = (nodes: ViewNode[], edges: ViewEdge[], open: View['open'] = []) => ({ nodes, open, edges });
const ids = (list: readonly { id: string }[]) => list.map(item => item.id);
// The size a layout is asked for never passes this one, whatever the graph.
const inTime = (part: { nodes: unknown[]; open: unknown[]; edges: unknown[] }) => part.nodes.length + part.open.length <= 150 && part.edges.length <= 350;

// 400 things in a row, each a line to the next.
const row = names('r', 400);
const ROW = graphOf(row.map(id => node(id)), row.slice(1).map((id, n) => edge(row[n], id)));

test('breadth-first search gives what is reached one distance at a time, each once', () => {
  const lines: Record<string, string[]> = { a: ['b', 'c'], b: ['d', 'a'], c: ['d'], d: ['a'] };
  assert.deepEqual([...byDistance(['a'], level => level.flatMap(id => lines[id]))], [['a'], ['b', 'c'], ['d']]);
  assert.deepEqual([...byDistance([], () => ['a'])], []);
});

test('a graph that can be laid out is given whole', () => {
  const small = graphOf(row.slice(0, 150).map(id => node(id)), ROW.edges.slice(0, 149));
  assert.equal(tooLarge(small), false);
  assert.equal(partAround(small, ['r7']), small);
});

test('the part of a graph too large is what is nearest to the thing chosen, and its lines are those of the graph', () => {
  assert.equal(tooLarge(ROW), true);
  const part = partAround(ROW, ['r200']);
  assert.ok(inTime(part));
  assert.equal(part.around, 'r200');
  assert.deepEqual([part.nodes.length, part.edges.length], [150, 149]);  // one run of the row, with every line inside it
  assert.deepEqual([ids(part.nodes).includes('r126'), ids(part.nodes).includes('r274'), ids(part.nodes).includes('r100')], [true, true, false]);
  for (const line of part.edges) assert.ok(ROW.edges.includes(line));  // the same object: id, counts and evidence
  // Choosing a thing at its edge goes on from there, and what both have stays.
  const further = partAround(ROW, ['r270']);
  assert.ok(ids(further.nodes).includes('r340') && ids(further.nodes).includes('r200'));
});

test('a thing with more lines than can be drawn is shown with as many as can', () => {
  const spokes = names('s', 600);
  const star = graphOf([node('hub'), ...spokes.map(id => node(id))], [...spokes.map(id => edge('hub', id)), edge('s590', 's591')]);
  const part = partAround(star, ['hub']);
  assert.ok(inTime(part));
  assert.equal(part.nodes.length, 150);
  assert.ok(['hub', 's590', 's591'].every(id => ids(part.nodes).includes(id)));  // of what is equally near, what has most lines first
  assert.equal(part.edges.length, 150);
  assert.equal(partAround(star, ['gone']).around, 'hub');  // without the thing asked for, the one with most lines
});

test('a dense graph is cut by its lines, and keeps every line between the things it shows', () => {
  const things = names('d', 300);
  const dense = graphOf(things.map(id => node(id)), things.flatMap((id, n) => names('', 12).map(step => edge(id, things[(n + 1 + Number(step) * 7) % 300]))));
  assert.equal(dense.edges.length, 3600);
  const part = partAround(dense, ['d5']);
  assert.ok(inTime(part));
  assert.ok(part.nodes.length > 20);
  const inPart = new Set(ids(part.nodes));
  assert.deepEqual(part.edges, dense.edges.filter(line => inPart.has(line.source) && inPart.has(line.target)));
});

test('where something is left out nothing farther is drawn', () => {
  const near = ['crowd', 'quiet'], far = names('far', 200);
  const graph = graphOf(['at', ...near, ...far].map(id => node(id)),
    [...names('', 360).map(n => ({ ...edge('at', 'crowd'), id: `at->crowd#${n}` })), edge('at', 'quiet'), ...far.map(id => edge('quiet', id))]);
  assert.deepEqual(ids(partAround(graph, ['at']).nodes), ['at', 'quiet']);  // 360 lines to `crowd` are too many
});

test('an open group is drawn around what it holds, and what it holds is near to it', () => {
  const inside = names('file', 200);
  const opened = graphOf([node('web/deep', 'web'), ...inside.map(id => node(id, 'web/inner')), ...ROW.nodes], [edge('r0', 'file3'), edge('file3', 'file4'), ...ROW.edges],
    [{ id: 'web', name: 'web', parent: null }, { id: 'web/inner', name: 'inner', parent: 'web' }]);
  const fromGroup = partAround(opened, ['web/inner']);
  assert.ok(inTime(fromGroup));
  assert.deepEqual(ids(fromGroup.open), ['web', 'web/inner']);
  assert.equal(fromGroup.nodes.filter(item => item.group === 'web/inner').length, 148);
  assert.ok(ids(fromGroup.nodes).includes('file3'));
  assert.ok(fromGroup.edges.length > 0);
  const same = (part: typeof opened) => [part.nodes.every(item => opened.nodes.includes(item)), part.open.every(item => opened.open.includes(item)), part.edges.every(item => opened.edges.includes(item))];
  assert.deepEqual(same(fromGroup), [true, true, true]);  // the same objects: ids, files and evidence
  const fromRow = partAround(opened, ['r0']);  // the file a line ends on comes with both its groups
  assert.ok(ids(fromRow.nodes).includes('file3'));
  assert.deepEqual(ids(fromRow.open), ['web', 'web/inner']);
  assert.deepEqual(same(fromRow), [true, true, true]);
  assert.deepEqual(ids(partAround(opened, ['r390']).open), []);
});

test('with a direction the part follows the lines that way, and draws nothing they do not lead to', () => {
  const uses = names('use', 200), callers = names('call', 200);
  const hub = graphOf([node('hub'), ...callers.map(id => node(id)), ...uses.map(id => node(id))],
    [...callers.map(id => edge(id, 'hub')), ...callers.slice(1).map((id, n) => edge(callers[n], id)), ...uses.map(id => edge('hub', id))]);
  const shown = (direction: 'out' | 'in' | 'both', graph = hub) => {
    const part = partAround(graph, ['hub'], direction);
    assert.ok(inTime(part));
    return ['use', 'call'].map(kind => part.nodes.filter(item => item.id.startsWith(kind)).length);
  };
  assert.deepEqual([shown('out'), shown('in')], [[149, 0], [0, 149]]);
  assert.equal(shown('both')[1], 149);  // of what is equally near, what has most lines first
  const small = graphOf([node('hub'), node('call0'), node('use0'), node('use1')], [edge('call0', 'hub'), edge('hub', 'use0'), edge('use0', 'use1')]);
  assert.deepEqual([shown('out', small), shown('in', small), shown('both', small)], [[2, 0], [0, 1], [2, 1]]);  // one that can be laid out too
  const web = graphOf([node('web/a', 'web'), node('web/b', 'web'), node('lib'), node('app')], [edge('web/a', 'lib'), edge('app', 'web/b')], [{ id: 'web', name: 'web', parent: null }]);
  assert.deepEqual(ids(partAround(web, ['web'], 'out').nodes), ['web/a', 'web/b', 'lib']);  // from a group, what it holds goes on
});

test('a thing nothing leads to is shown with the others, and the things of a flow stay together', () => {
  const alone = graphOf([node('alone'), ...ROW.nodes], ROW.edges);
  const part = partAround(alone, ['alone']);
  assert.deepEqual([part.nodes[0].id, part.around, part.nodes.length], ['alone', 'alone', 150]);
  const flow = partAround(ROW, ['', 'r10', 'r300', 'r10']);
  assert.equal(flow.around, 'r10');
  assert.ok(['r10', 'r11', 'r299', 'r300'].every(id => ids(flow.nodes).includes(id)));
});
