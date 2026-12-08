import assert from 'node:assert/strict';
import test from 'node:test';
import { callOutline, canRead, codeFiles, fileState, fileTree, flowPlaces, foldersOf, holderOf, placeAt, siteOf, symbolOutline } from '../app/code.ts';
import type { FlowDetail } from '../src/projection.ts';

test('a place is a path, with the line when the run wrote one', () => {
  assert.deepEqual(siteOf('web/api.ts:4'), { file: 'web/api.ts', line: 4 });
  assert.deepEqual(siteOf('server/payments.ts'), { file: 'server/payments.ts', line: 0 });
  assert.deepEqual(siteOf('src/App.tsx:12:5'), { file: 'src/App.tsx', line: 12 });  // a column is not read
  assert.equal(siteOf(''), null);
  assert.equal(siteOf(undefined), null);
});

test('the files are a tree: folders first, by name, each with how many files it holds', () => {
  const tree = fileTree([{ path: 'web/b.ts', lines: 3 }, { path: 'README.md' }, { path: 'web/lib/a.ts', mark: 'ts' }, { path: 'web/a10.ts' }, { path: 'web/a2.ts' }],
    mark => mark && `/mark/${mark}`);
  assert.deepEqual(tree.map(row => [row.id, row.count]), [['web/', 4], ['README.md', undefined]]);
  const web = tree[0].children!;
  assert.deepEqual(web.map(row => row.id), ['web/lib/', 'web/a2.ts', 'web/a10.ts', 'web/b.ts']);
  assert.deepEqual([web[0].children![0].name, web[0].children![0].image, web[3].meta], ['a.ts', '/mark/ts', '3 r.']);
  assert.deepEqual(foldersOf('web/lib/a.ts'), ['web/', 'web/lib/']);
  assert.deepEqual(foldersOf('README.md'), []);
});

test('the files are those the first steps listed, or those the graph holds', () => {
  const graph = { grouping: 'modules', open: [], edges: [], files: 2, unassigned: { count: 0 },
    nodes: [{ id: 'b', name: 'b', kind: 'directory', files: ['b/z.ts', 'a.ts'], location: 'internal', group: null },
      { id: 'a', name: 'a', kind: 'directory', files: ['a.ts'], location: 'internal', group: null }] };
  assert.deepEqual(codeFiles({ premap: null, graph }).map(file => file.path), ['a.ts', 'b/z.ts']);
  assert.deepEqual(codeFiles({ premap: null, graph: null }), []);
  assert.equal(holderOf(graph, 'a.ts'), 'b');
  assert.equal(holderOf(graph, 'none'), null);
});

test('the outline reads a file from its top: symbols by line, and the calls written in it', () => {
  const found = { file: 'file:web/api.ts', symbols: [{ id: 's2', name: 'save', lines: [9, 14] }, { id: 's1', name: 'load', lines: [2, 5] }],
    calls: [{ source: 's2', target: 'file:server/routes.ts', status: 'observed', evidence: [{ path: 'web/api.ts', line: 11 }, { path: 'web/other.ts', line: 1 }] }] };
  assert.deepEqual(symbolOutline(found).map(row => [row.name, row.about, row.line]), [['load', 'righe 2–5', 2], ['save', 'righe 9–14', 9]]);
  assert.deepEqual(callOutline(found, 'web/api.ts').map(row => [row.name, row.about, row.line]),
    [['save → server/routes.ts', 'riga 11 · osservata in esecuzione', 11]]);
});

test('a flow is walked through the places its steps are written at', () => {
  const step = (n: number, site: string | undefined, proof: { path: string; line?: number }[] = []) =>
    ({ n, parent: null, source: `s${n}`, target: `t${n}`, relation: { source: `s${n}`, target: `t${n}`, type: 'chiama', site }, proof });
  const flow: FlowDetail = { flow: 'f', entry: 'e', complete: true, groups: [], to_prove: [], gaps: [],
    steps: [step(1, 'web/a.ts:3'), step(2, undefined), step(3, undefined, [{ path: 'server/b.ts', line: 7 }])] };
  const places = flowPlaces(flow);
  assert.deepEqual(places.map(place => [place.n, place.site.file, place.site.line]), [[1, 'web/a.ts', 3], [3, 'server/b.ts', 7]]);
  assert.equal(placeAt(places, 'server/b.ts', 7), 1);
  assert.equal(placeAt(places, 'server/b.ts', 8), -1);
  assert.deepEqual(flowPlaces(null), []);
});

test('a file asked on the code screen is read, left out with why, not in the run, or not known before the list', () => {
  const premap = { files: [{ path: 'src/a.ts' }], excluded: [{ path: 'package-lock.json', why: 'generated' }] } as never;
  assert.deepEqual(fileState({ premap }, 'src/a.ts'), { kind: 'read' });
  assert.deepEqual(fileState({ premap }, 'package-lock.json'), { kind: 'excluded', why: 'Generati' });
  assert.deepEqual(fileState({ premap }, 'altro.ts'), { kind: 'absent' });
  assert.deepEqual(fileState({ premap: null }, 'altro.ts'), { kind: 'unknown' });
  assert.deepEqual(['src/a.ts', 'package-lock.json', 'altro.ts'].map(path => canRead({ premap }, path)), [true, false, false]);
  assert.equal(canRead({ premap: null }, 'altro.ts'), true);  // the server answers for it
});
