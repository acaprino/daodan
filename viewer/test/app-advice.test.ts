import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { foundAdvice, isWarning, runAdvice } from '../app/advice.ts';
import { DEFAULTS } from '../app/storage.ts';
import { graphShown, wholeGraph } from '../app/whole.ts';

const PLAN = JSON.parse(readFileSync(new URL('./plan.json', import.meta.url), 'utf8'));
const context = { repository: { owner: 'demo', name: 'shop' }, branch: 'main', commit: '1'.repeat(40), run_id: 'r1' };
const unit = { id: 'web', name: 'web', kind: 'npm', root: '.', status: 'confirmed', dependencies: [{ name: 'a', scope: 'npm', state: 'declared', source: 'package.json' }] };
const premap: any = { files: [{ path: 'a.css', language: 'CSS', lines: 1, status: 'parsed', symbols: 0, imports: 0 }], excluded: [{ path: 'dist/', why: 'vendored' }],
  languages: [], technologies: [{ name: 'React', category: 'framework', source: 'package.json', unit: '.' }], units: [unit], dependencies: [] };
const of = (stage: string, entries: any = null) => foundAdvice(stage, { premap, entries });

test('what the page of a step found is said in a line, with what its button chooses', () => {
  assert.deepEqual([of('list_files')?.title, of('list_files')?.act?.chosen], ['Daodan vede 1 file; 1 resta fuori.', { query: '', state: 'out', language: 'all' }]);
  assert.deepEqual([of('read_code')?.tone, of('read_code')?.act?.chosen.state], ['info', 'blind']);
  assert.equal(of('recognize_stack')?.title, '1 tecnologia riconosciuta; nessuna con la versione.');
  assert.ok(isWarning(of('find_modules')!));
  assert.deepEqual([of('find_entry_points'), of('find_entry_points', [])?.title, of('link_calls')], [null, 'Nessun punto di ingresso trovato.', null]);
  assert.equal(foundAdvice('list_files', { premap: null, entries: null }), null);
});

const s = (plan: object, more: object = {}): any => ({ server: { context, run: { pass: { state: 'fresh' }, plan }, ...more }, kept: DEFAULTS, events: [],
  graph: { grouping: 'directories', nodes: [{}], edges: [{ source: 'a', target: 'b', counts: {}, status: 'uncertain', evidence: [] }], unassigned: { count: 0 }, gaps: [] } });

test('how a step went is said with it: a failure, what could not be done, and what the graph holds', () => {
  const failed = { ...PLAN, steps: PLAN.steps.map((step: { id: string }) => (step.id === 'link_calls' ? { ...step, state: 'failed', cause: 'memoria' } : step)) };
  const calls = runAdvice(s(failed), 'link_calls');
  assert.deepEqual(calls.map(one => [one.tone, one.title]), [['error', 'Il passo non è riuscito.'], ['warning', '1 azione non conclusa: il risultato è parziale.']]);
  assert.equal(calls[1].items?.length, 1);
  // The person turned the machine off: said once, and not as a failure.
  const off = 'the analysis was stopped: the person turned the Linux machine off';
  const stopped = { ...failed, steps: failed.steps.map((step: { cause?: string }) => (step.cause === 'memoria' ? { ...step, cause: off } : step)),
    actions: PLAN.actions.map((action: { state: string }) => (action.state === 'running' ? { ...action, state: 'failed', cause: off } : action)) };
  assert.deepEqual(runAdvice(s(stopped), 'link_calls').map(one => [one.tone, one.title, one.text, one.items?.length]), [
    ['warning', 'Il passo è stato fermato.', 'Hai spento la macchina Linux. Per rifare l’analisi premi «Rianalizza».', undefined],
    ['warning', '1 azione non conclusa: il risultato è parziale.', '', 1]]);
  const graph = runAdvice(s(PLAN, { mapped: { state: 'done' } }), 'assemble_graph');
  assert.match(graph[0].title, /^Il grafo ha 1 cartella e 1 relazione: 1 incerta, \d+ informazioni mancanti\.$/);
  assert.deepEqual([graph[0].act?.chosen, graph[1].title], [{ tab: 'gaps' }, 'Mappa del sistema registrata']);
  assert.deepEqual(runAdvice(s(PLAN), 'list_files'), []);
});

test('the step of the commands says what ran out of the container’s memory, with what raises it', () => {
  const event = { kind: 'log', step: 'run_and_observe', analyzer: 'app', message: 'memory', data: { phase: 'memory', root: 'api', during: 'build' } };
  const said = runAdvice({ ...s(PLAN), events: [event] }, 'run_and_observe').find(one => one.title === 'Memoria dei container esaurita.');
  assert.deepEqual([said?.tone, said?.items, said?.text], ['warning',
    ['api · Memoria esaurita durante la build: il kernel ha chiuso un processo al limite del container'],
    'Rimedio: aumenta «Memoria dei container (GB)», o libera memoria su questo PC, ed esegui di nuovo i comandi.']);
  assert.ok(!runAdvice({ ...s(PLAN), events: [event] }, 'link_calls').some(one => one.title === said?.title));
  assert.ok(!runAdvice(s(PLAN), 'run_and_observe').some(one => one.title === said?.title));
});

test('the graph has the whole window only where it is shown', () => {
  const at = (kept: object, server: object = { context, run: { pass: { state: 'fresh' } } }): any => ({ kept: { ...DEFAULTS, graphWhole: true, ...kept }, server });
  assert.deepEqual([graphShown(at({ screen: 'graph' })), graphShown(at({ screen: 'graph' }, { context: null })), graphShown(at({ analysisStage: 'list_files' }))], [true, false, false]);
  assert.deepEqual([at({ analysisStage: 'assemble_graph' }), at({ analysisStage: 'assemble_graph', chosen: { assemble_graph: { tab: 'gaps' } } })].map(graphShown), [true, false]);
  assert.equal(wholeGraph({ ...at({ analysisStage: 'assemble_graph' }), planGraph: true }), false);
  assert.deepEqual([wholeGraph(at({ screen: 'graph' })), wholeGraph(at({ screen: 'graph', graphWhole: false })), wholeGraph(at({ screen: 'engine' }))], [true, false, false]);
});
