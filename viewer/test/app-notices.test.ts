import { test } from 'node:test';
import assert from 'node:assert/strict';
import { accessFeedback, preferredBranch, preparation, repositoryContext, repositorySlug } from '../app/repository.ts';
import { askReason } from '../app/engine.ts';
import { buildStatus, linksNote, logItems, mapNotice, memoryKills, modulePhase, passAlert, passWord, phaseWords, serviceLine, toolCount, withinWords } from '../app/notices.ts';
import { statusOf } from '../app/plan.ts';
import type { RunEvent } from '../app/server.ts';
import type { Snapshot } from '../app/snapshot.ts';

const context = { repository: { owner: 'demo', name: 'shop' }, branch: 'main', commit: '1'.repeat(40), run_id: 'r1' };
// What these read of the snapshot: the server's state, the run's events, and what the page is doing.
const of = (server: object | null, more: object = {}) => ({
  server, serverError: '', events: [], premapError: '', checked: null, checking: false, graph: null, graphLoading: false, ...more,
}) as unknown as Snapshot;
const run = (state: string | undefined, events: Partial<RunEvent>[] = [], more: object = {}) => of({ context, job: { state: 'ready' }, run: { pass: { state, reason: null }, ...more } }, { events });

test('execution shows the current Kiri phase and leaves out events from an earlier attempt', () => {
  const started_at = '2026-12-10T09:00:00Z';
  const plan = { steps: [{ id: 'run_and_observe', started_at }] };
  const phase = { kind: 'log', step: 'run_and_observe', analyzer: 'app', data: { phase: 'prepare' } };
  const old = { ...phase, at: '2026-12-10T08:59:59Z', message: 'prepare' };
  const current = { ...phase, at: '2026-12-10T09:00:04Z', message: 'dependencies', data: { phase: 'dependencies' } };
  assert.equal(modulePhase(run('running', [old], { plan })), undefined);
  assert.equal(modulePhase(run('running', [old, current, { kind: 'progress' }], { plan })), 'Installazione delle dipendenze in Kiri');
});

test('the phase of an analyzer’s container is said in words, with when it began', () => {
  const at = '2026-12-25T14:17:00Z', since = `Fase iniziata alle ${new Date(at).toLocaleTimeString('it-IT', { hour: '2-digit', minute: '2-digit' })}`;
  assert.deepEqual(withinWords({ phase: 'prepare', at }, 'link_calls'), { title: 'Preparazione degli strumenti e delle dipendenze', since });
  assert.deepEqual(withinWords({ phase: 'execute' }, 'link_calls'), { title: 'Ricerca delle chiamate nel codice', since: '' });
  assert.equal(withinWords({ phase: 'node-restore', at: 'never' }, 'link_calls').title, 'Installazione delle dipendenze Node in Kiri');
  assert.deepEqual(withinWords({ phase: 'new', at: 'never' }, 'link_calls'), { title: 'Lavoro nel container', since: '' });
  // the recorder of a language runs its tests, in the folder of the suite once that is known
  assert.deepEqual([undefined, '.', 'api'].map(root => withinWords({ phase: 'execute', root }, 'run_and_observe').title), ['Test in corso', 'Test in corso', 'api · Test in corso']);
});

test('how far a tool is: how much of the whole and its percentage, or how much so far, or nothing', () => {
  const far = (unit?: string, done?: number, total?: number) => toolCount({ phase: 'execute', unit, done, total });
  assert.deepEqual(far('tests', 612, 1840), { percent: 33, said: '612 di 1840 test, 33%' });
  assert.deepEqual([far('tests', 1839, 1840)?.said, far('tests', 1840, 1840)], ['1839 di 1840 test, 99%', { percent: 100, said: '1840 di 1840 test, 100%' }]);
  assert.deepEqual(far('targets', 142), { percent: null, said: '142 target finora' });
  assert.deepEqual([far('steps', 0, 1)?.said, far('steps', 1)?.said, far('modules', 1, 12)?.said], ['0 di 1 passo di build, 0%', '1 passo di build finora', '1 di 12 moduli, 8%']);
  assert.deepEqual([far('percent', 45, 100), far('bytes', 120e6, 540.4e6)?.said], [{ percent: 45, said: '45%' }, '120 di 540 MB, 22%']);
  assert.deepEqual([far('bytes', 0, 0.45e6)?.said, far('bytes', 1.234e6)?.said], ['0 di 0,45 MB, 0%', '1,23 MB finora']);  // a small one is not «0 di 0»
  assert.deepEqual([far(), toolCount({ phase: 'prepare', root: 'api' })], [null, null]);
});

test('a step that ran out of the container’s memory is said as it ends and stays said for that run, each once', () => {
  const plan = { steps: [{ id: 'run_and_observe', started_at: '2026-12-10T09:00:00Z' }] };
  const phase = { kind: 'log', step: 'run_and_observe', analyzer: 'app', message: 'memory', at: '2026-12-10T09:00:04Z' };
  const test_ = { ...phase, data: { phase: 'memory', root: 'web', during: 'test', path: 'web/package.json#scripts.test' } };
  const build = { ...phase, data: { phase: 'memory', root: 'api', during: 'build' } };
  const s = run('running', [{ ...build, at: '2026-12-10T08:00:00Z' }, test_, test_, { ...phase, data: { phase: 'memory', root: '.', during: 'start' } },
    { ...phase, data: { phase: 'build', root: 'api' } }], { plan });
  assert.deepEqual(memoryKills(s), [
    'web · Memoria esaurita durante il test: il kernel ha chiuso un processo al limite del container · web/package.json#scripts.test',
    '. · Memoria esaurita durante l’avvio: il kernel ha chiuso un processo al limite del container']);
  assert.equal(phaseWords(build.data), 'api · Memoria esaurita durante la build: il kernel ha chiuso un processo al limite del container');
  assert.equal(modulePhase(s), 'api · Build del modulo in Kiri');
  assert.deepEqual(memoryKills(run('running', [{ ...phase, data: { phase: 'build', root: 'api' } }], { plan })), []);
});

test('a phase of the modules’ run is said in the App’s words from the data the core gives, and an unknown one keeps its line', () => {
  const words = (data: object) => phaseWords(data as never);
  assert.equal(words({ phase: 'prepare' }), 'Preparazione di toolchain, dipendenze e prerequisiti in Kiri');
  assert.equal(words({ phase: 'build', root: 'api' }), 'api · Build del modulo in Kiri');
  assert.equal(words({ phase: 'environment_failed', root: 'api' }), 'api · Preparazione dell’ambiente fallita');
  assert.equal(words({ phase: 'version', root: 'api', tool: 'python', version: '3.11.9' }), 'api · python 3.11.9');
  assert.deepEqual(['running', 'passed', 'failed'].map(outcome => words({ phase: 'test', root: 'web', path: 'web/package.json#scripts.test', outcome })), [
    'web · Test in corso · web/package.json#scripts.test', 'web · Test riuscito · web/package.json#scripts.test',
    'web · Test fallito · web/package.json#scripts.test']);
  assert.equal(words({ phase: 'plan', root: '.', technologies: ['React', 'Vite'], services: ['db'], dependency_manager: 'pnpm',
    toolchains: [{ tool: 'node', version: '22', declared_in: '.nvmrc' }, { tool: 'pnpm', declared_in: 'package.json' }] }),
  '. · Tecnologie: React, Vite · Toolchain: node 22 (.nvmrc), pnpm ? (package.json) · Dipendenze tramite pnpm · Servizi: db');
  assert.equal(words({ phase: 'plan', root: 'api', technologies: ['python'], toolchains: [], services: [], dependency_manager: null }), 'api · Tecnologie: python');
  assert.equal(words({ phase: 'result', root: 'api', state: 'ready', versions: { node: '22.1.0', npm: '10.9.0' } }), 'api · Modulo disponibile · node 22.1.0, npm 10.9.0');
  assert.equal(words({ phase: 'result', root: 'api', state: 'not_ready', versions: {} }), 'api · Avvio non riuscito');
  // Every state of `module_runtime.STARTED` is a start that worked: a module whose tests failed is not a failed start.
  assert.deepEqual(['not_verified', 'completed', 'running', 'not_started', undefined].map(state => words({ phase: 'result', root: 'ui', state })), [
    'ui · Avviato, ma i suoi test non lo confermano', 'ui · Comando terminato senza errori', 'ui · Avviato e ancora in corso alla fine della prova',
    'ui · Avvio non riuscito', 'ui · Avvio non riuscito']);
  assert.equal(words({ phase: 'altro', root: 'api' }), undefined);
  const event = { kind: 'log', step: 'run_and_observe', analyzer: 'app', at: '2026-12-10T09:00:04Z' };
  const details = logItems({ events: [
    { ...event, kind: 'analyzer.started', message: 'app: the plan of the starts in Kiri', data: { phase: 'planning' } },
    { ...event, message: 'start api', data: { phase: 'start', root: 'api' } },
    { ...event, message: 'altro api', data: { phase: 'altro', root: 'api' } },
    { ...event, analyzer: 'coverage.py', message: 'plan', data: { phase: 'plan' } }] }).map(item => item.detail);
  assert.deepEqual(details, ['Preparazione del piano di avvio in Kiri', 'api · Avvio del modulo e verifica della disponibilità', 'altro api', 'plan']);
});

test('a GitHub address is read with or without its scheme, and nothing else is one', () => {
  for (const url of ['https://github.com/demo/shop', ' github.com/demo/shop/ ', 'https://github.com/demo/shop.git']) assert.equal(repositorySlug(url), 'demo/shop');
  for (const url of ['', 'demo/shop', 'https://gitlab.com/demo/shop', 'https://github.com/demo', 'https://github.com/demo/shop/tree/main', 'https://github.com/demo/..']) {
    assert.equal(repositorySlug(url), null, url);
  }
  assert.deepEqual([['dev', 'main'], ['dev', 'master'], ['dev']].map(names => preferredBranch(names.map(name => ({ name })), 'dev')), ['main', 'master', 'dev']);
});

test('the repository says what the check found and how the preparation goes', () => {
  const found = { state: 'accessible' };
  assert.equal(accessFeedback(null), null);
  assert.equal(accessFeedback(found as never), null);
  assert.deepEqual(accessFeedback({ state: 'network', detail: 'timeout' } as never),
    { tone: 'error', title: 'Errore di rete.', message: 'Riprova la verifica. Il login non risolve un errore di connessione. (timeout)' });
  assert.equal(accessFeedback({ state: 'empty' } as never)!.tone, 'warning');
  assert.equal(preparation(undefined), null);
  assert.equal(preparation({ state: 'ready', step: null }), null);
  assert.deepEqual(preparation({ state: 'preparing', step: 'checkout', detail: 'main' }), { state: 'preparing', step: 'Checkout del branch', detail: 'main' });
  assert.deepEqual(preparation({ state: 'failed', step: 'altro', detail: 'disco pieno' }), { state: 'failed', step: 'altro', detail: 'disco pieno' });
  assert.deepEqual(repositoryContext(run('fresh')).map(fact => fact.value), ['demo/shop', 'main', '1'.repeat(12), 'r1']);
  assert.deepEqual(repositoryContext(of(null)), []);
});

test('how the graph is built is said by the run\'s state, and by the event that it is written', () => {
  assert.equal(buildStatus(run('running')), 'Costruzione in corso');
  assert.equal(buildStatus(run('fresh')), 'Costruzione conclusa');
  assert.equal(buildStatus(run('running', [{ kind: 'graph.ready' }])), 'Grafo del codice scritto');
  assert.equal(buildStatus(of(null, { graphLoading: true })), 'Lettura del grafo…');
});

test('the status row and the foot say the server that is read, lost, idle or at work', () => {
  assert.deepEqual(statusOf(of(null)), { state: 'Lettura', tone: 'info', text: 'Lettura dello stato del server…', percent: null });
  assert.deepEqual(statusOf(of({ job: { state: 'idle' } }, { serverError: 'caduto' })), { state: 'Errore', tone: 'danger', text: 'Server non raggiungibile', percent: null });
  assert.deepEqual(statusOf(of({ job: { state: 'idle' } })), { state: 'Nessuna repository', text: '', percent: null });
  assert.deepEqual(statusOf(of({ job: { state: 'preparing', step: 'snapshot' } })), { state: 'Preparazione in corso', tone: 'info', text: 'Snapshot del codice e modello di build', percent: null });
  assert.equal(statusOf(of({ job: { state: 'failed', step: 'checkout' } })).text, 'Preparazione non riuscita (Checkout del branch)');
  assert.deepEqual(statusOf(run('fresh')), { state: 'Contesto pronto', tone: 'success', text: 'Analisi completata', percent: null });
  // A graph an engine left partial is over: the window does not wait for more.
  assert.deepEqual(statusOf(run('partial')), { state: 'Contesto pronto', tone: 'warning', text: 'Analisi completata con lacune', percent: null });
  // A step under way is the plan's, not an event's: the events alone say none.
  assert.equal(statusOf(run('running', [{ kind: 'step.started', step: 'link_calls' }])).text, 'In attesa del passaggio del grafo');
  assert.equal(serviceLine(of({ engine: { engine: 'claude_code' } })), 'App locale · Motore: Claude Code');
  assert.equal(serviceLine(of({}, { serverError: 'caduto' })), 'Server non raggiungibile · Motore non scelto');
});

test('the pass, the map and the links say what is missing and why', () => {
  assert.equal(passAlert(run('fresh')), null);
  assert.deepEqual(['fresh', 'partial', 'unavailable', 'failed', 'off', 'running', undefined].map(state => passWord(run(state))),
    ['completato', 'completato in parte', 'non disponibile', 'non riuscito', 'spento', 'in corso', '']);
  assert.deepEqual(['failed', 'unavailable', 'off'].map(state => passAlert(run(state))!.tone), ['error', 'warning', 'warning']);
  assert.equal(passAlert(run('failed'))!.message, 'Nessuna causa registrata.');
  const mapped = (map: object | undefined) => mapNotice(of({ mapped: map }));
  assert.deepEqual([mapped(undefined), mapped({ state: 'idle' })], [null, null]);
  assert.deepEqual(mapped({ state: 'incomplete', cause: 'the recorded map still has stale or incomplete records',
    needs_review: { nodes: { count: 2 }, flows: { count: 1 }, refused_proposals: { count: 1 } } }), {
    tone: 'warning', title: 'Mappa del sistema parziale',
    message: 'Da verificare: 2 nodi, 1 flusso, 1 proposta rifiutata. Alcune prove sono incomplete o si riferiscono a una revisione precedente.',
  });
  assert.deepEqual([mapped({ state: 'done' }), mapped({ state: 'failed', cause: 'interrotto' })!.tone],
    [{ tone: 'info', title: 'Mappa del sistema registrata', message: '' }, 'error']);
  const links = (state: object | undefined, engine: string | null = 'claude_code') => linksNote(of({ links: state, engine: { engine } }));
  assert.match(links(undefined).message, /^Non ancora collegate/);
  assert.deepEqual([links({ state: 'idle' }, null).reason, links({ state: 'running' }).running], ['Scegli e salva prima un motore.', true]);
  assert.match(links({ state: 'done', routes: { called: 1, offered: 2, linked: 1 }, gaps: 0, stores: 1 }).message, /1 chiamata, 2 rotte, 1 collegata, 0 informazioni mancanti, 1 archivio\.$/);
  assert.deepEqual([links({ state: 'failed', cause: 'nessuna regola' }).tone, links({ state: 'failed', cause: 'nessuna regola' }).message], ['error', 'Non collegate. nessuna regola']);
  assert.equal(linksNote(of({ context: { ...context, opened_file: 'shop.daodan' }, engine: { engine: 'claude_code' } })).reason, 'File .daodan aperto senza analisi attiva.');
  assert.equal(linksNote(of({ engine: { engine: 'claude_code' }, run: { plan: { steps: [{ id: 'link_calls', state: 'running' }], actions: [], gaps: [] } } })).reason,
    'L’analisi è in corso: puoi collegare le chiamate quando finisce.');
  assert.deepEqual([askReason(of({})), askReason(of({ context })), askReason(of({ context, engine: { engine: 'claude_code' } })), askReason(of({ context, engine: { engine: 'claude_code' } }, { question: '' }))],
    ['Seleziona prima una repository.', 'Scegli e salva prima un motore.', '', 'Scrivi una domanda.']);
});

test('the log says each event in words, with the titles of the steps, and leaves out progress and debug', () => {
  const items = logItems(of(null, { events: [
    { run: true, event: 'engine_failed', message: 'caduto', timestamp: '10:00' }, { run: true, event: 'phase_completed', message: 'm' }, { run: true, event: 'altro', message: 'm' },
    { kind: 'progress', step: 'find_modules', message: '1/2' }, { kind: 'log', level: 'debug', message: 'interno' },
    { kind: 'step.finished', step: 'find_modules', message: '', data: { outputs: ['modules.json'] } }, { kind: 'step.started', step: 'assemble_graph', message: '', data: { inputs: ['a', 'b'] } },
    { kind: 'gap', step: 'find_entry_points', message: 'x', data: { gap: { detail: 'manifest assente', remedy: 'aggiungilo' } } },
    { kind: 'analyzer.unavailable', step: 'link_calls', analyzer: 'pyright', message: 'm', data: { cause: 'manca' } },
    { kind: 'log', level: 'error', message: 'rotto' },
  ] }));
  assert.deepEqual(items.map(item => [item.title, item.detail, item.type]), [
    ['Passaggio del grafo interrotto', 'caduto', 'error'], ['Fase completata', 'm', ''], ['altro', 'm', ''], ['Moduli · completato', 'Scritti: modules.json', ''],
    ['Grafo finale · avviato', 'Legge: a, b', ''], ['Punti di ingresso · informazione mancante', 'manifest assente Rimedio: aggiungilo', 'gap'],
    ['Chiamate · strumento non disponibile · pyright', 'manca', ''], ['Pipeline · nota', 'rotto', 'error'],
  ]);
});
