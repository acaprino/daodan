// How long ELK takes for the part of a graph the page draws in place of one it cannot lay out (`viewer/src/part.ts`), without the page.
// Usage: node part.mjs < view.json   (`page_real.py --part` builds the views). It needs the packages of `viewer` (`npm ci --prefix viewer`).
// The parts are read from the node with most relations, then as a person goes on: from a thing of the part before, whose layout ELK gets.
import { createRequire } from 'node:module';
import { text } from 'node:stream/consumers';
import { elkGraphOf, layoutOf } from '../../viewer/src/elkGraph.ts';
import { partAround } from '../../viewer/src/part.ts';
import { graphOf } from '../../viewer/src/scene.ts';

const PARTS = 40;
const ELK = createRequire(new URL('../../viewer/package.json', import.meta.url))('elkjs/lib/elk.bundled.js');
const elk = new ELK();
await elk.layout({ id: 'root', children: [{ id: 'warm', width: 1, height: 1 }] });

const view = JSON.parse(await text(process.stdin));
const seen = new Set();
const parts = [];
let around = '', before;
for (let n = 0; n < PARTS; n += 1) {
  const cut = performance.now();
  const part = partAround(view, [around]);
  const asked = performance.now();
  before = layoutOf(await elk.layout(elkGraphOf(graphOf({ ...part, direction: 'right' }), 'RIGHT', before)));
  parts.push({ nodes: part.nodes.length, open: part.open.length, edges: part.edges.length, cut_ms: asked - cut, layout_ms: performance.now() - asked });
  part.nodes.forEach(node => seen.add(node.id));
  around = part.nodes[(n * 7 + 3) % part.nodes.length].id;
}
const of = (key, at) => { const all = parts.map(part => part[key]).sort((a, b) => a - b); return Math.round(all[Math.floor(at * (all.length - 1))]); };
process.stdout.write(JSON.stringify({
  nodes: view.nodes.length, open: view.open.length, edges: view.edges.length, parts: PARTS, nodes_reached: seen.size,
  part_nodes: [of('nodes', 0), of('nodes', 1)], part_edges: [of('edges', 0), of('edges', 1)],
  cut_ms_max: of('cut_ms', 1), layout_ms_median: of('layout_ms', 0.5), layout_ms_max: of('layout_ms', 1),
}));
