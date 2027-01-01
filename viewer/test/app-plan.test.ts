import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { actionsOf, againOff, duration, finishedNotice, gapRows, permissions, planCount, planGaps, planPercent, planSteps, recordedStep, runningAnalysis, statusOf, underWay, wordsOf } from '../app/plan.ts';
import type { Plan } from '../app/server.ts';
import type { Snapshot } from '../app/snapshot.ts';

// The plan as the server gives it (`tests/test_codebase_map_plan.py` checks it against the server's closed lists).
const PLAN: Plan = JSON.parse(readFileSync(new URL('./plan.json', import.meta.url), 'utf8'));
const context = { repository: { owner: 'demo', name: 'shop' }, branch: 'main', commit: '1'.repeat(40), run_id: 'r1' };
const of = (plan: Plan | null, more: object = {}, server: object = {}) => ({
  server: { context, job: { state: 'ready' }, run: { pass: { state: 'running', reason: null }, progress: null, plan, ...more }, ...server },
  serverError: '', events: [], graph: null,
}) as unknown as Snapshot;

test('a skipped step has no outcome and a requested one shows every recorded run', () => {
  const step = PLAN.steps.find(one => one.id === 'run_and_observe')!;
  const off = { ...step, requested: false, state: 'skipped' as const };
  assert.equal(recordedStep(off).name, 'Esecuzione · Non eseguita per scelta');
  const on = { ...step, requested: true, state: 'done' as const, outcome: 'partial' as const };
  assert.equal(planSteps(of({ ...PLAN, steps: [on] }))[0].said, 'Completata in parte');
  const saved = recordedStep({ ...on, work: [
    { root: 'api', runner: 'pytest', analyzer: 'python', state: 'ran', outcome: 'total', reused: true },
    { root: 'web', analyzer: 'app', state: 'not_started', outcome: 'none',
      tests: [{ path: 'unit', state: 'passed', exit: 0 }, { path: 'check', state: 'failed', exit: 1 }, { path: 'end', state: 'not_run' }] },
    { root: 'api', runner: 'pytest', analyzer: 'commands', declared_in: 'old.yml', state: 'no_longer_offered', outcome: 'none' },
  ] });
  assert.equal(saved.name, 'Esecuzione · Richiesta · Esito parziale');
  assert.match(saved.about, /api · pytest · Esito totale · Risultato riutilizzato/);
  assert.match(saved.about, /web · app · Esito nullo/);
  assert.match(saved.about, /unit · Superato · Codice di uscita 0/);
  assert.match(saved.about, /check · Fallito · Codice di uscita 1/);
  assert.match(saved.about, /end · Non eseguito/);
  assert.match(saved.about, /old.yml · Esito nullo · Comando non più disponibile/);
});

test('the steps are those of the plan, in its order, with the words of the page of the pipeline', () => {
  const rows = planSteps(of(PLAN), Date.parse('2026-11-28T10:02:10Z'));
  assert.deepEqual(rows.map(row => row.id), PLAN.steps.map(step => step.id));
  assert.deepEqual(rows.map(row => row.label), ['Elenco dei file', 'Lettura del codice', 'Tecnologie', 'Moduli', 'Chiamate', 'Punti di ingresso',
    'Esecuzione', 'Grafo finale', 'Sicurezza dipendenze']);
  assert.deepEqual(rows.map(row => row.status), ['done', 'done', 'done', 'done', 'running', 'todo', 'todo', 'todo', 'todo']);
  assert.deepEqual(rows.map(row => row.time), ['', '', '4 s', '1 min 6 s', '1 min 0 s', '', '', '', '']);
  const reused = planSteps(of({ ...PLAN, steps: PLAN.steps.map(step => (step.id === 'recognize_stack' ? { ...step, state: 'skipped' as const } : step)) }))[2];
  assert.deepEqual([reused.note, reused.said, reused.tone, reused.why], ['Già aggiornata', 'Già aggiornata', 'success', '']);
  // A plan of eight has eight steps: the app keeps no list of its own.
  const eight = { ...PLAN, steps: PLAN.steps.filter(step => step.id !== 'run_and_observe') };
  assert.deepEqual(planSteps(of(eight)).map(row => row.id), eight.steps.map(step => step.id));
  assert.equal(planCount(of(eight)), '4 di 8 passi completati');
  // A step the page has no words for is named by its id; no plan, no steps.
  assert.deepEqual(wordsOf('publish'), { title: 'publish', what: '' });
  assert.deepEqual(planSteps(of(null)), []);
});

test('a step under way says how far it is, and one that failed says why and what to do', () => {
  const failed = { ...PLAN, steps: PLAN.steps.map(step => (step.id === 'find_modules' ? { ...step, state: 'failed' as const, cause: 'disco pieno', remedy: 'libera spazio' } : step)) };
  const rows = planSteps(of(failed, { progress: { step: 'link_calls', done: 2, total: 4 } }));
  assert.equal(rows[3].note, 'Non riuscita · disco pieno · Rimedio: libera spazio');
  assert.deepEqual([rows[4].note, rows[4].said, rows[4].tone, rows[4].count, rows[4].progress], ['In corso · 2/4', 'In corso', 'info', '2/4', 50]);
  assert.deepEqual([rows[3].count, rows[3].progress], ['', undefined]);
  assert.equal(rows[3].why, 'disco pieno · Rimedio: libera spazio');
  // its counted actions are over and it goes on: no number is said, and the bar of the run keeps the last one, never the whole step
  const last = planSteps(of(PLAN, { progress: { step: 'link_calls', done: 4, total: 4 } }))[4];
  assert.deepEqual([last.note, last.count, last.progress], ['In corso', '', undefined]);
  const whole = (done: number) => planPercent(of(PLAN, { progress: { step: 'link_calls', done, total: 4 } }));
  assert.deepEqual([2, 3, 4].map(whole), [4.5, 4.75, 4.75].map(steps => Math.round(100 * steps / PLAN.steps.length)));
  assert.equal(duration('2026-11-28T10:00:00Z', undefined, Date.parse('2026-11-28T10:00:09Z')), '9 s');
  assert.equal(duration(undefined, undefined, 0), '');
});

test('an analysis stopped with the machine is over: nothing of it waits, and it can be made again', () => {
  const stop = { state: 'failed' as const, cause: 'the analysis was stopped: the person turned the Linux machine off', remedy: 'write the snapshot again to analyze again' };
  const at = <T extends object>(all: readonly T[], here: (one: T) => boolean) => all.map(one => (here(one) ? { ...one, ...stop } : one));
  const s = of({ ...PLAN, steps: at(PLAN.steps, step => step.id === 'link_calls'), actions: at(PLAN.actions, action => action.state === 'running') },
    { pass: { state: 'stopped', reason: 'stopped: the person turned the Linux machine off' } });
  assert.deepEqual(statusOf(s), { state: 'Analisi fermata', tone: 'warning', text: 'Per rifarla premi «Rianalizza»', percent: null });
  assert.deepEqual([runningAnalysis(s), againOff(s), finishedNotice(s)?.title], [false, '', 'Analisi fermata.']);
  const why = 'Hai spento la macchina Linux. Per rifare l’analisi premi «Rianalizza».';
  assert.deepEqual([planSteps(s)[4].note, planSteps(s)[4].status, planSteps(s)[4].tone], [`Fermata · ${why}`, 'todo', 'warning']);
  assert.deepEqual(planSteps(s).slice(5).map(row => row.said), Array(4).fill('Non eseguita'));
  assert.deepEqual(actionsOf(s, 'link_calls').filter(action => action.state === 'Fermata').map(action => action.note), [why]);
});

test('a step that is done says so only when its actions are', () => {
  const link = (...states: Plan['actions'][number]['state'][]) => planSteps(of({ ...PLAN,
    steps: PLAN.steps.map(step => (step.id === 'link_calls' ? { ...step, state: 'done' as const } : step)),
    actions: states.map((state, at) => ({ ...PLAN.actions.find(action => action.step === 'link_calls')!, id: `link_calls:${at}`, state })),
  })).find(step => step.id === 'link_calls')!;
  const said = (...states: Plan['actions'][number]['state'][]) => { const row = link(...states); return [row.status, row.said, row.tone]; };
  assert.deepEqual(said('done', 'skipped'), ['done', 'Completata', 'success']);
  assert.deepEqual(said(), ['done', 'Completata', 'success']);
  assert.deepEqual(said('done', 'failed'), ['done', 'Completata in parte', 'warning']);
  assert.deepEqual(said('failed', 'not_possible'), ['error', 'Non riuscita', 'danger']);
  assert.equal(link('failed').why, 'Nessuna azione del passo è riuscita.');
});

test('memory that lacks is said in words, with what to do', () => {
  const memory = { free: 1.1 * 2 ** 30, needed: 3 * 2 ** 30 };
  const lacked = { ...PLAN, actions: PLAN.actions.map(action => (action.id === 'link_calls:scip-go'
    ? { ...action, state: 'failed' as const, cause: 'not enough memory: …', remedy: 'close programs', memory } : action)) };
  assert.equal(actionsOf(of(lacked), 'link_calls')[0].note,
    'Memoria insufficiente: 1,1 GB liberi, ne servono 3. · Rimedio: chiudi dei programmi e premi «Rianalizza».');
});

test('a step that ran nothing says why and what to do, not that it is up to date', () => {
  const cause = 'the dynamic step was turned off for this analysis (run_commands=none): no command of the project runs, the graph stays static';
  const remedy = 'start the analysis again with the dynamic step on: in the App, or without run_commands=none';
  const left = { ...PLAN, steps: PLAN.steps.map(step => (step.id === 'run_and_observe' ? { ...step, state: 'skipped' as const, cause, remedy } : step)) };
  const row = planSteps(of(left)).find(step => step.id === 'run_and_observe')!;
  assert.deepEqual([row.status, row.said, row.tone, row.why], ['skipped', 'Saltata', undefined, `${cause} · Rimedio: ${remedy}`]);
  assert.equal(row.note, `Saltata · ${cause} · Rimedio: ${remedy}`);
  assert.equal(planCount(of(left)), '5 di 9 passi completati');
});

test('an action says what it does, where it runs, and an action waiting names its hosts', () => {
  const modelling = actionsOf(of(PLAN), 'find_modules');
  assert.deepEqual(modelling.map(row => row.id), ['find_modules:gradle', 'find_modules:go']);
  const [waiting] = modelling;
  assert.deepEqual([waiting.title, waiting.state, waiting.tone, waiting.waiting, waiting.hosts, waiting.note],
    ['Modello di build: gradle', 'Attende la tua risposta', 'warning', true, ['repo.example.com'], 'Host da approvare: repo.example.com']);
  assert.deepEqual(waiting.facts, ['Esegue il codice del progetto', 'Nel container', 'Rete dietro il firewall di Daodan']);
  const [go, python] = actionsOf(of(PLAN), 'link_calls');
  assert.deepEqual([go.title, go.detail, go.state], ['Chiamate: go', 'scip-go · 3 file', 'In corso']);
  assert.deepEqual([python.state, python.note], ['Non possibile', 'no container engine answers · Rimedio: run the analysis on Windows with WSL 2']);
  const [read] = actionsOf(of(PLAN), 'read_code');
  assert.deepEqual(read.facts, ['Non esegue il codice del progetto', 'Sull’host, senza eseguire nulla', 'Nessuna rete']);
  assert.deepEqual(actionsOf(of(PLAN), 'recognize_stack').map(row => row.detail), ['stack-analyser · 4 tecnologie']);
});

// The plan with one step under way, and how far that step says it is.
const doing = (step: string, actions: Plan['actions'], progress: object = {}) => underWay(of({ ...PLAN, actions,
  steps: PLAN.steps.map(one => ({ ...one, state: one.id === step ? 'running' as const : 'done' as const })) }, { progress: { step, done: 1, total: 4, ...progress } }), step);

test('the step under way says how far it is at the finest level known: its tool’s count, else no number', () => {
  const far = (within?: object) => {
    const { title, percent, said, phase } = doing('link_calls', PLAN.actions, within && { within: { phase: 'execute', ...within } })!;
    return [title, percent, said, phase?.title];
  };
  const title = 'Chiamate: go', phase = 'Ricerca delle chiamate nel codice';
  assert.deepEqual(far({ unit: 'tasks', done: 9, total: 12 }), [title, 75, '9 di 12 task, 75%', phase]);
  assert.deepEqual(far({ unit: 'targets', done: 142 }), [title, null, '142 target finora', phase]);
  assert.deepEqual([far({}), far()], [[title, null, undefined, phase], [title, null, undefined, undefined]]);  // 1 of 4 is of the step’s actions
  assert.equal(underWay(of(PLAN), 'find_modules'), null);  // of the step under way alone
});

test('an action whose tool waits for a host goes on being the one under way, with its count', () => {
  const [gradle, go] = PLAN.actions.filter(action => action.step === 'find_modules');
  assert.deepEqual([gradle.state, go.state], ['awaiting_approval', 'done']);
  const within = { phase: 'prepare', unit: 'tasks', done: 9, total: 12 };
  const now = doing('find_modules', PLAN.actions, { analyzer: 'gradle', within });
  assert.deepEqual([now?.title, now?.said, now?.phase?.title], ['Modello di build: gradle', '9 di 12 task, 75%', 'Preparazione degli strumenti e delle dipendenze']);
  // one that works comes first, and one the progress does not name is not under way
  assert.equal(doing('find_modules', [gradle, { ...go, state: 'running' }], { analyzer: 'go' })?.title, 'Modello di build: go');
  assert.equal(doing('find_modules', PLAN.actions, { analyzer: 'go' }), null);
});

test('a phase of the modules’ run is said in place of the action, with the count of its tool and never the step’s', () => {
  const plan = { ...PLAN, steps: PLAN.steps.map(step => (step.id === 'run_and_observe' ? { ...step, state: 'running' as const } : step)),
    actions: PLAN.actions.map(action => ({ ...action, state: action.kind === 'explore' ? 'running' as const : 'done' as const })) };
  const events = [{ kind: 'log', step: 'run_and_observe', analyzer: 'app', data: { phase: 'test', root: 'web', path: 'web/package.json#scripts.test', outcome: 'running' } }];
  const far = (within?: object, happened: object[] = events) =>
    underWay({ ...of(plan, { progress: { step: 'run_and_observe', done: 0, total: 0, within } }), events: happened } as unknown as Snapshot, 'run_and_observe');
  const title = 'web · Test in corso · web/package.json#scripts.test';
  assert.deepEqual(far({ phase: 'test', root: 'web', unit: 'tests', done: 612, total: 1840 }), { title, percent: 33, said: '612 di 1840 test, 33%' });
  assert.deepEqual(far(), { title, percent: null });
  assert.equal(far(undefined, [])?.title, 'Esplorazione dell’app in web');
  // a phase of every module names no folder: whose the count is, it says
  const every = [{ kind: 'log', step: 'run_and_observe', analyzer: 'app', data: { phase: 'prepare' } }], words = 'Preparazione di toolchain, dipendenze e prerequisiti in Kiri';
  assert.deepEqual(far({ phase: 'prepare', root: 'billing', unit: 'tasks', done: 9, total: 12 }, every), { title: `billing · ${words}`, percent: 75, said: '9 di 12 task, 75%' });
  assert.deepEqual([far({ phase: 'prepare' }, every)?.title, far({ phase: 'prepare', root: '.', unit: 'tasks', done: 9 }, every)?.title], [words, words]);
});

test('an app\'s exploration and the tests open the window of their command; a stated one says who stated it', () => {
  const [tests, app] = actionsOf(of(PLAN), 'run_and_observe');
  assert.deepEqual([tests.commandAt, tests.command], [{ kind: 'tests', root: '.' }, '']);
  assert.deepEqual([app.title, app.commandAt, app.command], ['Esplorazione dell’app in web', { kind: 'starts', root: 'web' }, '']);
  assert.deepEqual(actionsOf(of(PLAN), 'link_calls').map(row => row.commandAt), [null, null]);
  const stated = (grade: 'confermato' | 'proposto') => ({ ...PLAN, actions: PLAN.actions.map(action =>
    (action.kind === 'explore' ? { ...action, by: grade === 'confermato' ? 'user' as const : 'assistant' as const, grade } : action)) });
  assert.equal(actionsOf(of(stated('proposto')), 'run_and_observe')[1].command, 'Comando proposto dall’assistente');
  assert.equal(actionsOf(of(stated('confermato')), 'run_and_observe')[1].command, 'Comando confermato da te');
});

test('the analysis is made again when there is one and it is over, and why not otherwise', () => {
  const over = { ...PLAN, steps: PLAN.steps.map(step => ({ ...step, state: 'done' as const })) };
  for (const state of ['fresh', 'partial', 'failed', 'unavailable', 'off']) assert.equal(againOff(of(over, { pass: { state } })), '', state);
  assert.equal(againOff(of(PLAN)), 'L’analisi è in corso.');
  assert.equal(againOff(of(over, { pass: { state: 'fresh' } }, { mapped: { state: 'running' } })), 'L’analisi è in corso.');
  assert.equal(againOff(of(over, { pass: { state: 'fresh' } }, { links: { state: 'running' } })), 'L’analisi è in corso.');
  assert.equal(againOff(of(null, {}, { context: null })), 'Scegli prima una repository.');
  const opened = of(null, {}, { context: { ...context, branch: '', run_id: 'file-1', opened_file: 'shop.daodan' }, run: null });
  assert.equal(againOff(opened), 'File .daodan aperto senza analisi attiva.');
  assert.equal(runningAnalysis(opened), false);
  assert.deepEqual(statusOf(opened), { state: 'File aperto', tone: 'success', text: 'shop.daodan', percent: null });
});

test('the gaps are the plan\'s and the graph\'s, never the events\'', () => {
  const s = { ...of(PLAN), events: [{ kind: 'gap', message: 'dagli eventi', data: { gap: { detail: 'dagli eventi' } } }],
    graph: { unassigned: { count: 2 }, gaps: [{ reason: 'del grafo' }] } } as unknown as Snapshot;
  assert.deepEqual(planGaps(s), [
    'go: no observer runs its tests, so its graph holds no observed edge',
    'how much a run downloads is not known before it runs: no source gives its size',
    'Chiamate: python: no container engine answers · Rimedio: run the analysis on Windows with WSL 2',
    '2 file non assegnati a un modulo.', 'del grafo']);
  assert.deepEqual(gapRows(s).map(row => row.what), ['Esecuzione non osservabile', 'Dimensione dei download', 'Chiamate: python', 'File senza modulo', 'Grafo']);
  assert.equal(gapRows(s)[2].detail, 'no container engine answers · Rimedio: run the analysis on Windows with WSL 2');
});

test('the gap list keeps different scopes and recovery advice, even for equal reasons', () => {
  const s = { ...of({ ...PLAN, gaps: [], actions: [] }),
    graph: { unassigned: { count: 0 }, gaps: ['a.ts:1', 'b.ts:2'].map(site => ({
      site, reason: 'destinazione incerta', candidates: ['handler'], remedy: 'controlla il profilo',
    })) } } as unknown as Snapshot;
  const graph = gapRows(s).filter(row => row.what === 'Grafo');
  assert.equal(graph.length, 2);
  assert.match(graph[0].detail, /a.ts:1.*handler.*controlla il profilo/);
});

test('the status row follows the plan, and the policy is said before anything runs', () => {
  assert.deepEqual(statusOf(of(PLAN)), { state: 'Analisi in corso', tone: 'info', text: 'Chiamate', percent: Math.round(100 * 4 / PLAN.steps.length) });
  const over = of({ ...PLAN, steps: PLAN.steps.map(step => ({ ...step, state: 'done' as const })) }, { pass: { state: 'fresh' } });
  assert.deepEqual(statusOf(over), { state: 'Analisi incompleta', tone: 'warning', text: 'Un passo non è riuscito', percent: null });
  const ended = (pass: object) => statusOf(of({ ...PLAN, steps: PLAN.steps.map(step => ({ ...step, state: 'done' as const })) }, { pass }));
  assert.deepEqual(ended({ state: 'failed', reason: 'caduto' }),
    { state: 'Analisi incompleta', tone: 'warning', text: 'Grafo delle chiamate non rifinito', percent: null });
  assert.equal(ended({ state: 'failed', reason: 'x', memory: { free: 2 ** 30, needed: 2 ** 31 } }).text, 'Memoria insufficiente: 1 GB liberi, ne servono 2.');
  assert.deepEqual(ended({ state: 'unavailable' }), { state: 'Analisi incompleta', tone: 'warning', text: 'Analisi completata in parte', percent: null });
  const boxes = permissions(PLAN.policy);
  assert.deepEqual(boxes.map(box => box.title), ['Registri di pacchetti consentiti', 'Host approvati', 'Host bloccati', 'Container']);
  assert.deepEqual([boxes[1].hosts, boxes[1].text], [['git.example.com'], '']);
  assert.equal(boxes[3].text, 'Il motore di Daodan. Il codice del progetto viene eseguito solo qui.');
  assert.equal(permissions({ ...PLAN.policy, network: { ...PLAN.policy.network, blocked: [] } })[2].text, 'Nessuno');
  const off = permissions({ ...PLAN.policy, container: { engine: 'off', cause: 'DAODAN_CONTAINER=off', remedy: 'unset it' } });
  assert.equal(off[3].text, 'Nessun motore · DAODAN_CONTAINER=off · Rimedio: unset it');
});

test('the end of an analysis says its outcome for Windows notices, and nothing while it runs or without a context', () => {
  const donePlan = { ...PLAN, steps: PLAN.steps.map(step => ({ ...step, state: 'done' as const })),
    actions: PLAN.actions.map(action => ({ ...action, state: 'done' as const })) };
  assert.deepEqual([runningAnalysis(of(PLAN)), finishedNotice(of(PLAN))], [true, null]);
  const preparing = of(null, {}, { context: null, job: { state: 'preparing', step: 'checkout' } });
  assert.deepEqual([runningAnalysis(preparing), finishedNotice(preparing)], [true, null]);
  const idle = of(null, {}, { context: null, job: { state: 'idle' } });
  assert.deepEqual([runningAnalysis(idle), finishedNotice(idle)], [false, null]);
  const ok = of({ ...donePlan, gaps: [] }, { pass: { state: 'fresh' } });
  assert.equal(finishedNotice(of(donePlan, { pass: { state: 'fresh' } }))?.title, 'Analisi completata con lacune.');
  assert.deepEqual([runningAnalysis(ok), finishedNotice(ok)], [false, { title: 'Analisi completata.', text: 'demo/shop · main — Apri Daodan per vedere i risultati.' }]);
  const failedPass = of(donePlan, { pass: { state: 'failed', reason: 'memoria' } });
  assert.equal(finishedNotice(failedPass)?.title, 'Analisi incompleta.');
  const failedStep = of({ ...donePlan, steps: donePlan.steps.map((step, i) => (i === 0 ? { ...step, state: 'failed' as const } : step)) }, { pass: { state: 'fresh' } });
  assert.equal(finishedNotice(failedStep)?.title, 'Analisi incompleta.');
});

test('the final receipt distinguishes missing coverage from warnings on a registry tag', () => {
  const security = { state: 'partial' as const, checked: 1, alerts: [], findings: 0, possible: 0, releases: 0 };
  const result = (registry: number) => of({ ...PLAN, gaps: [], actions: [], steps: [
    { ...PLAN.steps.at(-1)!, state: 'done' as const, security: { ...security, registry } },
  ] }, { pass: { state: 'fresh' } });
  assert.equal(finishedNotice(result(0))?.title, 'Analisi completata con lacune.');
  assert.equal(finishedNotice(result(1))?.title, 'Analisi completata con avvisi sulle dipendenze.');
  assert.equal(planSteps(result(1))[0].tone, 'warning');
  assert.equal(gapRows(result(1))[0].detail, 'Copertura parziale');
});
