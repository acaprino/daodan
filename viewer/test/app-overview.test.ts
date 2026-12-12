import assert from 'node:assert/strict';
import test from 'node:test';
import { hubs, kindShares, languageLines, proofShares } from '../app/overview.ts';
import type { Graph } from '../app/graph.ts';

const node = (id: string, files: string[] = [], location = 'internal') => ({ id, name: id, kind: 'directory', files, location, group: null });
const graph: Graph = {
  grouping: 'modules', open: [], files: 3, unassigned: { count: 0 },
  nodes: [node('web', ['web/a.ts']), node('server', ['server/a.ts', 'server/b.ts']), node('stripe', [], 'external'), node('alone')],
  edges: [
    { source: 'web', target: 'server', counts: { calls: 2, imports: 1 }, evidence: [] },
    { source: 'web', target: 'server', counts: { calls: 1 }, status: 'observed', evidence: [] },
    { source: 'server', target: 'stripe', counts: { uses: 1 }, status: 'uncertain', evidence: [] },
    { source: 'server', target: 'stripe', counts: { calls: 1 }, status: 'observed', conflict: true, evidence: [] },
  ],
};

test('the relations are shared by what proves them, and a conflict is never sure', () => {
  assert.deepEqual(proofShares(graph), [{ name: 'Dal codice', value: 1, hue: 'slate' }, { name: 'Osservata in esecuzione', value: 1, hue: 'blue' }, { name: 'Prova insufficiente', value: 2, hue: 'amber' }]);
  assert.deepEqual(proofShares({ ...graph, edges: [] }), []);
});

test('the kinds are counted by what each relation sums, the most first', () => {
  assert.deepEqual(kindShares(graph), [{ name: 'chiama', value: 4 }, { name: 'importa', value: 1 }, { name: 'usa', value: 1 }]);
});

test('the hubs are the groups the most relations go through; one joined to nothing is not one', () => {
  assert.deepEqual(hubs(graph).map(hub => [hub.name, hub.incoming, hub.outgoing, hub.files, hub.external]),
    [['server', 2, 2, 2, false], ['stripe', 2, 0, 0, true], ['web', 0, 2, 1, false]]);
  assert.deepEqual(hubs(graph, 1).map(hub => hub.id), ['server']);
});

test('the lines of code are summed by language, and a file with no language or no lines is not counted', () => {
  const file = (path: string, language: string, lines: number | null) => ({ path, language, lines, status: 'parsed', symbols: 0, imports: 0 });
  const premap = { files: [file('a.ts', 'TypeScript', 10), file('b.ts', 'TypeScript', 5), file('c.py', 'Python', 40), file('d', '', 9), file('e.py', 'Python', null)],
    excluded: [], languages: [], units: [], technologies: [], dependencies: [] };
  assert.deepEqual(languageLines(premap), [{ language: 'Python', righe: 40 }, { language: 'TypeScript', righe: 15 }]);
  assert.deepEqual(languageLines(null), []);
});

test('declared relations have their own proof and aliases share an occurrence count', () => {
  const edges: Graph['edges'] = [
    { ...graph.edges[0], status: 'declared', counts: { chiama: 2, calls: 1 } },
    { ...graph.edges[1], status: 'declared', conflict: true, counts: { calls: 3 } },
  ];
  assert.deepEqual(proofShares({ ...graph, edges }).map(({ name, value }) => [name, value]), [['Dichiarata', 1], ['Prova insufficiente', 1]]);
  assert.deepEqual(kindShares({ ...graph, edges }), [{ name: 'chiama', value: 6 }]);
});
