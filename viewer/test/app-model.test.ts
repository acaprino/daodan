import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import type { Notify } from '@acaprino/sigrid/shell';
import { commandList, NONE } from '../app/commands.ts';
import { groupKey } from '../app/egress.ts';
import { createModel } from '../app/model.ts';
import type { Command, Host } from '../app/server.ts';
import { ORPHAN_WRITES } from '../app/snapshot.ts';
import { DEFAULTS, readKept, STORAGE } from '../app/storage.ts';

// A stream as the browser gives it: the test sends its frames.
class FakeSource {
  address: string;
  listeners: Record<string, ((message: { data: string }) => void)[]> = {};
  onerror: (() => void) | null = null;
  closed = false;
  constructor(address: string) { this.address = address; }
  addEventListener(name: string, listener: (message: { data: string }) => void) { (this.listeners[name] ||= []).push(listener); }
  close() { this.closed = true; }
  send(name: string, frame: unknown) { for (const listener of this.listeners[name] ?? []) listener({ data: JSON.stringify(frame) }); }
  sendRaw(name: string, data: string) { for (const listener of this.listeners[name] ?? []) listener({ data }); }
}

type Call = { path: string; query: URLSearchParams; init?: RequestInit; body: any };
const fails = (status: number, error?: string) => ({ status, ok: false, json: async () => (error ? { error } : {}) });
const turn = () => new Promise(resolve => setImmediate(resolve));  // every promise already answered has gone on
const queryOf = (address: string) => Object.fromEntries(new URL(address, 'http://daodan.test').searchParams);

// The shell's stack of notices: one takes the place of the one with its id.
function stack() {
  const notices: { text: string; id?: string; kind?: 'error' }[] = [];
  const notify: Notify = (text, options) => {
    const at = notices.findIndex(({ id }) => id !== undefined && id === options?.id);
    if (at >= 0) notices.splice(at, 1);
    notices.push({ text, ...options });
  };
  return { notices, notify };
}

// A storage of the browser, over what it holds.
const shelf = (store: Record<string, string> = {}) => ({ getItem: (key: string) => store[key] ?? null, setItem: (key: string, value: string) => { store[key] = value; } });

// `browser`: what a test changes of where the page runs: a session it shares with another page, the token of another run of the server.
function setup(routes: Record<string, (call: Call) => unknown> = {}, kept?: unknown, browser: Partial<Host> = {}) {
  const store: Record<string, string> = kept === undefined ? {} : { [STORAGE]: JSON.stringify(kept) }, session = shelf();
  const calls: Call[] = [], sources: FakeSource[] = [];
  const { notices, notify } = stack();
  const made = createModel({
    token: 'segreto',
    fetch: async (address, init) => {
      const url = new URL(address, 'http://daodan.test');
      const call = { path: url.pathname, query: url.searchParams, init, body: init?.body instanceof Blob ? init.body : init?.body && JSON.parse(String(init.body)) };
      calls.push(call);
      const found = await (routes[url.pathname] ?? (() => fails(404)))(call) as any;
      return (typeof found?.json === 'function' ? found : { status: 200, ok: true, json: async () => found }) as Response;
    },
    stream: address => { const source = new FakeSource(address); sources.push(source); return source as never; },
    storage: () => shelf(store),
    session: () => session,
    ...browser,
  });
  const model = { ...made, start: () => made.start(notify) };
  return {
    model, notices, calls, sources, now: () => model.snapshot(), keptNow: () => JSON.parse(store[STORAGE]),
    asked: (path: string) => calls.filter(call => call.path === path), said: () => notices.map(notice => notice.text),
  };
}

const context = { repository: { owner: 'demo', name: 'shop' }, branch: 'main', commit: '1'.repeat(40), run_id: 'r1' };
// The plan of a run that is over, in the server's form: its steps are the path.
const PLAN = JSON.parse(readFileSync(new URL('./plan.json', import.meta.url), 'utf8'));
const DONE = { ...PLAN, steps: PLAN.steps.map((step: object) => ({ ...step, state: 'done' })) };
const ready = { context, job: { state: 'ready' }, run: { pass: { state: 'fresh' }, plan: DONE }, engine: { engine: 'claude_code', engines: ['claude_code'] }, links: { state: 'idle' } };
const none = { context: null, job: { state: 'idle' }, engine: { engine: null, engines: ['claude_code'] } };
const node = (id: string, more = {}) => ({ id, name: id, kind: 'directory', files: [`${id}/a.ts`], location: 'internal', group: null, ...more });
const graph = (more = {}) => ({
  grouping: 'directories', nodes: [node('a'), node('b')], open: [], edges: [], files: 2, levels: ['codice'], gaps: [], meta: {}, unassigned: { count: 0 }, ...more,
});
const premap = {
  files: [{ path: 'src/a.ts', language: 'TypeScript', lines: 3, status: 'parsed', symbols: 1, imports: 0 }], excluded: [], languages: [], technologies: [],
  units: [{ id: 'u', name: 'web', kind: 'npm', root: '.', status: 'confirmed', dependencies: [{ name: 'left-pad' }] }],
};
const events = (run_id: string, pipeline: unknown[], own: unknown[] = []) => ({
  run_events: { run_id, next_cursor: 3, events: own, pipeline: { next_cursor: 5, events: pipeline } }, pulse: { next_cursor: 7 },
});

test('the stream is asked with the token and the cursors, and a frame of the state is the state', () => {
  const { model, sources, now } = setup();
  model.start();
  assert.ok(sources[0].address.startsWith('/api/stream?'));
  assert.deepEqual(queryOf(sources[0].address), { token: 'segreto', max_seconds: '60', run: '', after: '0', pipeline_after: '0', pulse_after: '0' });
  const before = now();
  assert.equal(now(), before);  // one object, until something changes
  let told = 0;
  const leave = model.subscribe(() => { told += 1; });
  sources[0].send('app', none);
  assert.notEqual(now(), before);
  assert.deepEqual([now().server, now().engineDraft, told > 0], [none, { engine: null, engines: ['claude_code'], api_key: '' }, true]);
  leave();
  told = 0;
  sources[0].send('app', none);
  assert.equal(told, 0);
});

test('the events of a run are added as they come, those of another take their place, and the cursors follow', t => {
  t.mock.timers.enable({ apis: ['setTimeout'] });
  const { model, sources, now } = setup();
  model.start();
  sources[0].send('app', none);
  sources[0].send('snapshot', events('r1', [{ kind: 'step.started', step: 'recognize_stack' }], [{ event: 'run_created', message: 'nuovo' }]));
  sources[0].send('update', events('r1', [{ kind: 'log', message: 'letto' }]));
  assert.deepEqual(now().events.map(e => [e.run === true, e.event ?? e.kind]), [[true, 'run_created'], [false, 'step.started'], [false, 'log']]);
  sources[0].onerror!();
  t.mock.timers.tick(1);
  assert.deepEqual(queryOf(sources[1].address), { token: 'segreto', max_seconds: '60', run: 'r1', after: '3', pipeline_after: '5', pulse_after: '7' });
  sources[1].send('snapshot', events('r2', [{ kind: 'log', message: 'altro' }]));
  assert.deepEqual(now().events.map(e => e.message), ['altro']);
});

test('a stream that ended opens again at once; one that said nothing, or a failure, says it and waits', t => {
  t.mock.timers.enable({ apis: ['setTimeout'] });
  const { model, sources, now } = setup();
  model.start();
  sources[0].onerror!();  // it never answered
  assert.deepEqual([sources[0].closed, now().serverError], [true, 'lo stream del server non risponde']);
  t.mock.timers.tick(3999);
  assert.equal(sources.length, 1);
  t.mock.timers.tick(1);
  assert.equal(sources.length, 2);
  sources[1].send('app', none);  // it answers again
  assert.equal(now().serverError, '');
  sources[1].onerror!();
  t.mock.timers.tick(1);
  assert.deepEqual([sources.length, now().serverError], [3, '']);
  sources[2].send('app', none);
  sources[2].send('failure', { error: 'il run non si legge' });
  sources[2].onerror!();
  assert.equal(now().serverError, 'il run non si legge');
  t.mock.timers.tick(3999);
  assert.equal(sources.length, 3);
  t.mock.timers.tick(1);
  assert.equal(sources.length, 4);
});

test('what was kept is read in the shape it has, and what does not fit is the default', () => {
  const read = (value: string | null) => readKept(() => ({ getItem: () => value, setItem() {} }));
  assert.deepEqual(read(null), { kept: DEFAULTS, available: true });
  const kept = { screen: 'graph', analysisStage: 'find_modules', repositoryUrl: 'https://github.com/demo/shop', runId: 'r1',
    treeOpen: { 'unit:web': true }, chosen: { list_files: { query: 'a' } }, technologyLayout: 'list', graphOpen: ['a'], graphDepth: '2' };
  assert.deepEqual(read(JSON.stringify(kept)), { kept: { ...DEFAULTS, ...kept }, available: true });
  assert.deepEqual(read(JSON.stringify({ screen: 'altro', analysisStage: 7, graphOpen: [1], chosen: { list_files: { query: 1 } }, requestsClosed: [1] })), { kept: DEFAULTS, available: true });
  assert.deepEqual(read('{'), { kept: DEFAULTS, available: false });
  assert.deepEqual(readKept(() => { throw new Error('blocked'); }), { kept: DEFAULTS, available: false });
});

test('what the person looks at is kept, and a storage that refuses it is said once', () => {
  const { model, keptNow, said } = setup();
  model.start();
  assert.deepEqual([keptNow(), said()], [DEFAULTS, []]);
  model.navigate('engine');
  assert.equal(keptNow().screen, 'engine');
  const blocked = createModel({
    token: '', fetch: async () => fails(404) as never, stream: () => new FakeSource('') as never, storage: () => { throw new Error('blocked'); }, session: () => { throw new Error('blocked'); },
  });
  const { notices, notify } = stack();
  blocked.start(notify);
  blocked.navigate('graph');
  assert.deepEqual(notices.map(({ text }) => text), ['Archiviazione del browser non disponibile: le scelte durano questa apertura.']);
  assert.equal(blocked.snapshot().kept.screen, 'graph');
});

test('a result takes the place of the same one, and an error never does', async () => {
  let release = () => {};
  let pending = true;
  const { model, notices, now, asked } = setup({
    '/api/app/retry': () => (pending ? new Promise<unknown>(resolve => { release = () => resolve(fails(500, 'caduto')); }) : fails(500, 'caduto')),
  });
  model.start();
  model.clearGraphFilters();
  model.clearGraphFilters();
  const first = model.analyseAgain();
  void model.analyseAgain();  // a retry in flight is not sent twice
  assert.deepEqual([now().retrying, asked('/api/app/retry').length], [true, 1]);
  pending = false;
  release();
  await first;
  assert.equal(now().retrying, false);
  await model.analyseAgain();
  const cleared = 'Filtri azzerati: tutti i gruppi del grafo sono visibili.';
  assert.deepEqual(notices, [{ id: cleared, text: cleared }, { kind: 'error', text: 'caduto' }, { kind: 'error', text: 'caduto' }]);
});

const hostGroup = (tool: string, host: string) =>
  ({ tool, project: '/p', requests: [{ host, port: 443, address: '10.0.0.4', network: true, declared_in: ['build.gradle'] }] });

test('the answer to a group of hosts is sent for all its hosts, once, and the new state and a notice follow', async () => {
  const gradle = hostGroup('gradle', 'repo.example.com'), npm = hostGroup('npm', 'npm.example.com');
  let answer: (value: unknown) => void = () => undefined;
  const { model, sources, now, asked, said } = setup({ '/api/app/egress': () => new Promise(resolve => { answer = resolve; }) });
  model.start();
  sources[0].send('app', { ...ready, egress: [gradle, npm] });
  const sent = model.replyHosts(gradle, 'once');
  model.replyHosts(npm, 'block');  // one answer at a time
  assert.deepEqual([asked('/api/app/egress').map(call => call.body), now().hostsReplying],
    [[{ hosts: ['repo.example.com'], reply: 'once' }], { key: groupKey(gradle), reply: 'once' }]);
  assert.equal((asked('/api/app/egress')[0].init?.headers as Record<string, string>)['X-Daodan-Token'], 'segreto');  // the server's guard
  answer({ ...ready, egress: [npm] });
  await sent;
  assert.deepEqual([now().server?.egress, now().hostsReplying], [[npm], null]);
  assert.ok(said().includes('Host approvati per questa analisi: repo.example.com.'));
});

test('a refused answer is said and the group waits', async () => {
  const gradle = hostGroup('gradle', 'repo.example.com');
  const { model, sources, now, notices } = setup({ '/api/app/egress': () => fails(400, 'risposta sconosciuta') });
  model.start();
  sources[0].send('app', { ...ready, egress: [gradle] });
  await model.replyHosts(gradle, 'always');
  assert.deepEqual([notices.at(-1), now().hostsReplying, now().server?.egress], [{ kind: 'error', text: 'risposta sconosciuta' }, null, [gradle]]);
});

test('the person\'s command is sent from the form, once, and the new state and a notice follow; a refusal keeps the window', async () => {
  const proposed: Command = { kind: 'starts', root: 'web', argv: ['pnpm', 'dev'], by: 'assistant', grade: 'proposto', author: 'ada', stated_at: '2026-11-28T10:00:00+00:00', surface: 'web' };
  let answer: (value: unknown) => void = () => undefined;
  const { model, sources, now, asked, said, notices } = setup({ '/api/app/command': call =>
    (call.body.action === 'remove' ? fails(400, 'no single starts command of web is kept') : new Promise(resolve => { answer = resolve; })) });
  model.start();
  sources[0].send('app', { ...ready, commands: [proposed] });
  model.showCommand('starts', 'web');
  assert.deepEqual(now().commandDraft, { kind: 'starts', root: 'web', words: 'pnpm\ndev', port: '' });
  model.editCommand({ words: 'pnpm\nrun\ndev', port: '5173' });
  const sent = model.setCommand();
  model.setCommand();  // one at a time
  model.hideCommand();  // nor does the window close while it is sent
  assert.deepEqual(asked('/api/app/command').map(call => call.body),
    [{ action: 'set', command: { kind: 'starts', root: 'web', argv: ['pnpm', 'run', 'dev'], port: 5173, surface: 'web' } }]);
  assert.equal(now().commandBusy, 'set');
  const mine: Command = { ...proposed, argv: ['pnpm', 'run', 'dev'], port: 5173, by: 'user', grade: 'confermato' };
  answer({ ...ready, commands: [mine] });
  await sent;
  assert.deepEqual([now().server?.commands, now().commandBusy, now().commandDraft], [[mine], '', null]);
  assert.ok(said().includes('Comando impostato: Avvio dell’app in web. Entra nell’elenco dei comandi da eseguire: gira quando lo avvii, nel container.'));
  model.showCommand('starts', 'web');
  assert.equal(await model.removeCommand(mine), false);
  assert.deepEqual(asked('/api/app/command').at(-1)?.body, { action: 'remove', kind: 'starts', root: 'web' });
  assert.deepEqual([notices.at(-1), now().commandDraft?.root], [{ kind: 'error', text: 'no single starts command of web is kept' }, 'web']);
  model.editCommand({ words: '' });
  await model.setCommand();  // a form that is not ready sends nothing
  assert.equal(asked('/api/app/command').length, 2);
  model.hideCommand();
  assert.equal(now().commandDraft, null);
});

test('a received command can be confirmed in this copy but never started from the document', async () => {
  const file = { ...ready, context: { ...context, opened_file: 'shop.daodan', run_id: 'file-1' }, run: null };
  const proposed: Command = { kind: 'tests', root: 'api', runner: 'pytest', argv: ['pytest', '-q'],
    by: 'user', grade: 'proposto', author: 'Ada', stated_at: '' };
  const mine = { ...proposed, author: 'me', grade: 'confermato' };
  const { model, sources, now, asked } = setup({ '/api/app/command': () => ({ ...file, commands: [mine] }) });
  model.start();
  sources[0].send('app', { ...file, commands: [proposed] });
  await model.confirmCommand(proposed);
  assert.deepEqual(asked('/api/app/command').map(call => call.body),
    [{ action: 'confirm', kind: 'tests', root: 'api', runner: 'pytest', run_id: 'file-1' }]);
  assert.deepEqual(now().server?.commands, [mine]);
  await model.runCommands(false);
  await model.runCommands(true);
  assert.equal(asked('/api/app/run').length, 0);
});

test('Yes starts all commands once with the token and No sends no commands', async () => {
  let answer: (value: unknown) => void = () => undefined;
  const { model, sources, now, asked, said, notices } = setup({ '/api/app/run': call =>
    (call.body.enabled === false ? fails(400, 'the analysis is running: run the commands when it ends') : new Promise(resolve => { answer = resolve; })) });
  model.start();
  sources[0].send('app', ready);
  const [api, root] = commandList(DONE);
  model.pickCommand(root.slots[0].key, NONE);
  model.pickCommand(api.slots[0].key, api.slots[0].choices[2].value);  // the convention, in place of the CI's
  assert.deepEqual(commandList(now().server?.run?.plan, now().commandPicks).map(group => group.slots[0].pick !== NONE), [true, true, true]);
  const sent = model.runCommands(true);
  model.runCommands(true);  // one at a time
  assert.equal(asked('/api/app/run').length, 1);
  assert.equal((asked('/api/app/run')[0].init?.headers as Record<string, string>)['X-Daodan-Token'], 'segreto');  // the server's guard
  assert.deepEqual(asked('/api/app/run')[0].body.choices.map((choice: { root: string; source: string | null }) => [choice.root, choice.source]),
    [['api', 'convention'], ['.', 'convention'], ['web', 'project']]);
  assert.equal(now().commandBusy, 'run');
  answer(ready);
  await sent;
  // The picks stay in view: the state marks a command chosen, not a slot chosen empty.
  assert.deepEqual([now().commandBusy, now().commandPicks[root.slots[0].key]], ['', NONE]);
  assert.ok(said().includes('Analisi dinamica avviata nel container, test inclusi.'));
  await model.runCommands(false);
  assert.deepEqual(asked('/api/app/run').at(-1)?.body, { enabled: false });
  assert.deepEqual([notices.at(-1), now().commandPicks[root.slots[0].key]],
    [{ kind: 'error', text: 'the analysis is running: run the commands when it ends' }, NONE]);
  // While the analysis runs nothing is sent.
  sources[0].send('app', { ...ready, run: { ...ready.run, plan: PLAN } });
  await model.runCommands(false);
  assert.equal(asked('/api/app/run').length, 2);
});

test('the port typed for a start goes with the button, stays in view, and a wrong one starts nothing', async () => {
  const { model, sources, now, asked } = setup({ '/api/app/run': () => ready });
  model.start();
  sources[0].send('app', ready);
  const key = commandList(DONE)[2].slots[0].key;
  const { pick } = commandList(DONE)[2].slots[0];
  model.editPort(key, pick, '70000');
  await model.runCommands(true);
  assert.equal(asked('/api/app/run').length, 0);
  model.editPort(key, pick, '4173');
  await model.runCommands(true);
  assert.deepEqual(asked('/api/app/run')[0].body.choices.map((choice: { root: string; port?: number }) => [choice.root, choice.port]),
    [['api', undefined], ['.', undefined], ['web', 4173]]);
  assert.deepEqual(now().envDrafts[key].port, { pick, value: '4173' });
  model.pickCommand(key, commandList(DONE)[2].slots[0].choices[1].value);  // it was of the other start
  await model.runCommands(true);
  assert.ok(!('port' in asked('/api/app/run')[1].body.choices[2]));
});

test('the server says the state of what is not sent, once a field is left; its silence shows none; the list left unrun forgets it', async t => {
  t.mock.timers.enable({ apis: ['setTimeout'] });
  const doubt = { root: 'web', state: 'to_verify', reasons: [{ kind: 'served_address', state: 'to_verify', about: null }] };
  let answer: () => unknown = () => ({ starts: [doubt] });
  const { model, sources, now, asked, notices } = setup({ '/api/app/foresee': () => answer(), '/api/app/run': () => ready });
  const pause = async () => { t.mock.timers.tick(300); await turn(); await turn(); };
  const web = () => commandList(now().server?.run?.plan, now().commandPicks, now().envDrafts, now().unsentStarts)[2].slots[0];
  const type = (value: string) => model.editPort(web().key, web().pick, value), leave = () => model.leaveField(web().key);
  model.start();
  sources[0].send('app', ready);
  assert.equal(web().start?.state, 'ready');
  model.addEnvVar(web().key, 'KEY', 'very-secret');
  await pause();
  type('80');
  type('8080');
  await pause();
  assert.equal(asked('/api/app/foresee').length, 1);  // nothing moves while the person types: it is asked once the field is left
  model.leaveField(web().key);
  model.leaveField(web().key);
  await pause();
  const names = [{ root: 'web', names: ['KEY'] }];
  assert.deepEqual(asked('/api/app/foresee').map(({ body }) => [body.choices[2].port, body.typed]), [[undefined, names], [8080, names]]);
  assert.ok(!JSON.stringify(asked('/api/app/foresee')).includes('very-secret'));
  assert.equal(web().start?.state, 'to_verify');
  answer = () => fails(400, 'no');
  type('8081');
  leave();
  await pause();
  assert.deepEqual([web().start, notices.length], [null, 0]);
  // While the analysis runs nothing is asked; when it ends the list is of another plan.
  sources[0].send('app', { ...ready, run: { ...ready.run, plan: { ...DONE, steps: DONE.steps.map((step: object) => ({ ...step, state: 'running' })) } } });
  type('8082');
  leave();
  await pause();
  assert.equal(asked('/api/app/foresee').length, 3);
  answer = () => ({ starts: [doubt] });
  sources[0].send('app', ready);
  await pause();
  assert.deepEqual([asked('/api/app/foresee').length, web().start?.state], [4, 'to_verify']);
  type('8083');
  leave();
  await model.runCommands(false);
  await pause();
  assert.deepEqual([asked('/api/app/foresee').length, now().unsentStarts, web().start?.state], [4, {}, 'ready']);
});

test('a file of a start is sent as it is, once, and the state of what is not sent is asked again', async t => {
  t.mock.timers.enable({ apis: ['setTimeout'] });
  let answer: () => unknown = () => ready;
  const { model, sources, asked, said, now } = setup({
    '/api/app/start-file': () => answer(), '/api/app/start-file/remove': () => ready,
    '/api/app/foresee': () => ({ starts: [{ root: 'web', state: 'ready', reasons: [] }] }),
  });
  const pause = async () => { t.mock.timers.tick(300); await turn(); await turn(); };
  model.start();
  sources[0].send('app', ready);
  const file = new File(['-----BEGIN PUBLIC KEY-----'], 'k.pem');
  const sent = model.setStartFile('web', '/keys/public.pem', file);
  assert.equal(await model.setStartFile('web', '/keys/public.pem', file), false);  // one at a time
  assert.equal(await sent, true);
  await pause();
  const [call, ...more] = asked('/api/app/start-file');
  assert.deepEqual([call.query.get('root'), call.query.get('path'), call.body, more.length], ['web', '/keys/public.pem', file, 0]);
  assert.equal(asked('/api/app/foresee').length, 0);  // nothing else is unsent: the plan that came back says its state
  const { key, pick } = commandList(DONE)[2].slots[0];
  model.editPort(key, pick, '8080');
  model.leaveField(key);
  await pause();
  assert.equal(await model.setStartFile('web', '/keys/public.pem', null), true);
  await pause();
  assert.deepEqual(asked('/api/app/start-file/remove')[0].body, { root: 'web', path: '/keys/public.pem' });
  assert.equal(asked('/api/app/foresee').length, 2);
  answer = () => fails(400, 'Il file supera il limite.');
  assert.equal(await model.setStartFile('web', '/keys/public.pem', file), false);
  assert.deepEqual([said().at(-1), now().commandBusy], ['Il file supera il limite.', '']);
});

const vaultIn = (state: string, more = {}) => ({ state, cause: null, path: '/home/ada/.cache/daodan/secrets.daodan-vault', plain: false, ...more });

test('the window of the vault opens with the page only where something waits for its password, and its password is sent once', async () => {
  for (const [vault, view] of [[vaultIn('locked'), 'locked'], [vaultIn('none', { plain: true }), 'none'], [vaultIn('unreadable'), 'unreadable'],
    [vaultIn('none'), null], [vaultIn('open'), null], [undefined, null]] as const) {
    const { model, sources, now } = setup();
    model.start();
    sources[0].send('app', { ...none, vault });
    assert.equal(now().vaultView, view);
  }
  let answer: (value: unknown) => void = () => undefined;
  const { model, sources, now, asked } = setup({ '/api/app/vault': call => (call.body.password === 'sbagliata'
    ? fails(400, 'La password non apre la cassaforte.') : new Promise(resolve => { answer = resolve; })) });
  model.start();
  sources[0].send('app', { ...none, vault: vaultIn('locked') });
  await model.openVault('sbagliata');
  assert.deepEqual([now().vaultView, now().vaultError, now().vaultBusy], ['locked', 'La password non apre la cassaforte.', false]);
  const sent = model.openVault('quella giusta');
  model.openVault('quella giusta');  // one at a time
  model.hideVault();
  sources[0].send('app', { ...none, vault: vaultIn('open') });  // the stream is faster than the answer: the window stays as it is
  assert.deepEqual([asked('/api/app/vault').length, now().vaultView, now().vaultError], [2, 'locked', '']);
  answer({ ...none, vault: vaultIn('open') });
  await sent;
  assert.deepEqual([now().vaultView, now().vaultBusy, now().server?.vault?.state], [null, false, 'open']);
  assert.ok(!JSON.stringify(now()).includes('quella giusta'));  // what is typed is in no state of the page
  sources[0].send('app', { ...none, vault: vaultIn('locked') });  // asked once: from here on it is what needs the vault that asks
  assert.equal(now().vaultView, null);
});

test('a lost password sets the vault aside only after the question, and asks the new one', async () => {
  const { model, sources, now, asked } = setup({ '/api/app/vault': () => ({ ...none, vault: vaultIn('none') }) });
  model.start();
  sources[0].send('app', { ...none, vault: vaultIn('locked') });
  model.showVault('restart');
  sources[0].send('app', { ...none, vault: vaultIn('locked') });  // a frame of the state does not take the question away
  assert.equal(now().vaultView, 'restart');
  model.showVault();  // «Annulla»
  assert.deepEqual([now().vaultView, asked('/api/app/vault').length], ['locked', 0]);
  model.showVault('restart');
  await model.restartVault();
  assert.deepEqual([asked('/api/app/vault').map(call => call.body), now().vaultView], [[{ restart: true }], 'none']);
});

test('a value or a file waits for the vault to be open, then goes on by itself; without it nothing is sent', async t => {
  t.mock.timers.enable({ apis: ['setTimeout'] });
  const shut = { ...ready, vault: vaultIn('none') }, open = { ...ready, vault: vaultIn('open') };
  const { model, sources, now, asked } = setup({ '/api/app/vault': () => open, '/api/app/run': () => open, '/api/app/start-file': () => open,
    '/api/app/foresee': () => ({ starts: [] }) });
  model.start();
  sources[0].send('app', shut);
  const key = commandList(DONE)[2].slots[0].key;
  model.addEnvVar(key, 'SHOP_TOKEN', 'abc');
  const refused = model.runCommands(true);
  assert.equal(now().vaultView, 'none');
  model.hideVault();  // «Più tardi»
  assert.equal(await refused, false);
  assert.equal(asked('/api/app/run').length, 0);
  const run = model.runCommands(true);
  await model.openVault('una password lunga');
  await run;
  assert.deepEqual(asked('/api/app/run')[0].body.env_values.map((one: { values: object }) => one.values), [{ SHOP_TOKEN: 'abc' }]);
  sources[0].send('app', shut);
  const file = new File(['x'], 'k.pem'), kept = model.setStartFile('web', '/keys/public.pem', file);
  model.hideVault();
  assert.equal(await kept, false);
  const again = model.setStartFile('web', '/keys/public.pem', file);
  await model.openVault('una password lunga');
  assert.equal(await again, true);
  assert.equal(asked('/api/app/start-file').length, 1);
  sources[0].send('app', shut);
  await model.runCommands(true);  // no value of the person in it: it needs no vault
  assert.deepEqual([asked('/api/app/run').length, now().vaultView], [2, null]);
});

test('the memory typed for the project\'s containers goes with the button, once, and a wrong one starts nothing', async () => {
  const { model, sources, now, asked } = setup({ '/api/app/run': () => ready });
  model.start();
  sources[0].send('app', ready);
  model.editMemory('molta');
  await model.runCommands(true);
  assert.deepEqual([asked('/api/app/run').length, now().memoryDraft], [0, 'molta']);  // the field says what is wrong
  model.editMemory('8');
  await model.runCommands(true);
  assert.deepEqual([asked('/api/app/run').at(-1)?.body.memory_gb, now().memoryDraft], [8, null]);
  await model.runCommands(true);  // nothing typed since: the server keeps what it has
  assert.equal(asked('/api/app/run').at(-1)?.body.memory_gb, undefined);
  assert.equal(asked('/api/app/run').at(-1)?.body.enabled, true);
  model.editMemory('');
  await model.runCommands(false);
  assert.equal(asked('/api/app/run').at(-1)?.body.memory_gb, null);  // emptied: the default again
});

test('a run in view again, after none or chosen anew, is read again', async () => {
  const { model, sources, now, asked } = setup({ '/api/app/premap': () => premap, '/api/app/graph': () => graph() },
    { ...DEFAULTS, analysisStage: 'find_modules', runId: 'r1' });
  const times = () => [asked('/api/app/premap').length, asked('/api/app/graph').length];
  model.start();
  sources[0].send('app', ready);
  await turn();
  assert.deepEqual([times(), now().premap !== null, now().graph !== null], [[1, 1], true, true]);
  sources[0].send('app', none);
  assert.deepEqual([now().premap, now().graph], [null, null]);  // the count of the groups goes with its repository
  sources[0].send('app', ready);
  model.selectStage('find_modules');
  await turn();
  assert.deepEqual([times(), now().premap !== null, now().graph !== null], [[2, 2], true, true]);
});

test('what a step wrote is read when its page is on screen, and again when a step ends; what is in sight stays meanwhile', async () => {
  const at = (done: string[]) => ({ ...PLAN, steps: PLAN.steps.map((step: { id: string }) => (done.includes(step.id) ? { ...step, state: 'done' } : step)) });
  const running = { ...ready, run: { pass: { state: 'running' }, plan: at(['link_calls', 'find_entry_points']) } }, unlinked = { gaps: [{ site: 'a.py:3', symbol: '', reason: 'nessuna rotta' }], count: 1 };
  const entry = { kind: 'rotta', name: '/pay', method: 'POST', site: 'a.py:3', handler: 'pay' };
  const { model, sources, now, asked } = setup({ '/api/app/premap': () => premap, '/api/app/graph': () => graph(), '/api/app/entries': () => ({ entries: [entry] }),
    '/api/app/unlinked': () => unlinked }, { ...DEFAULTS, analysisStage: 'find_entry_points', runId: 'r1' });
  const times = () => ['premap', 'entries', 'unlinked'].map(page => asked(`/api/app/${page}`).length);
  model.start();
  sources[0].send('app', running);
  await turn();
  assert.deepEqual([times(), now().entries], [[1, 1, 0], [entry]]);
  sources[0].send('app', { ...running, run: { ...running.run, plan: at(['link_calls', 'find_entry_points', 'run_and_observe']) } });
  assert.deepEqual([times(), now().entries, now().premap !== null], [[2, 2, 0], [entry], true]);
  await turn();
  model.selectStage('link_calls');  // its calls are there once they are joined
  await turn();
  assert.equal(now().unlinked, null);
  sources[0].send('app', { ...ready, links: { state: 'done' } });
  await turn();
  assert.deepEqual([times()[2], now().unlinked], [1, unlinked]);
  sources[0].send('app', none);
  assert.deepEqual([now().entries, now().unlinked], [null, null]);
});

test('the change set and the problems are asked when their list is in view, and another commit takes the place of the first', async () => {
  const held: Record<string, (value: unknown) => void> = {};
  const changes = (base: string) => ({ commit: 'c', base, bases: [], files: [], total: 0, cause: null });
  const { model, sources, now, asked } = setup({ '/api/app/changes': call => new Promise(answer => { held[call.query.get('base') ?? ''] = answer; }),
    '/api/findings': () => ({ findings: [], gaps: [] }) }, { ...DEFAULTS, screen: 'code', runId: 'r1' });
  model.start();
  sources[0].send('app', ready);
  await turn();
  assert.deepEqual([asked('/api/app/changes').length, asked('/api/findings').length], [0, 1]);  // no comparison until it is asked for
  model.showCode('changes');
  model.showCode('changes');
  await turn();
  assert.deepEqual([asked('/api/app/changes').length, now().changesLoading], [1, true]);
  model.showChange('a.ts');
  model.compareWith('b1');
  await turn();
  held['b1'](changes('b1'));
  held['']?.(changes('parent'));  // the first answer comes last, and is dropped
  await turn();
  assert.deepEqual([now().changes!.base, now().changesLoading, now().changeFile], ['b1', false, '']);
  model.showCode('problems');  // a review can have ended: read again
  await turn();
  assert.equal(asked('/api/findings').length, 2);
  model.openCode('a.ts', 3);  // a place in the code is read among the files
  assert.deepEqual([now().kept.codeMode, now().kept.codeFile, now().kept.codeLine], ['files', 'a.ts', 3]);
  sources[0].send('app', none);
  assert.deepEqual([now().changes, now().findings, now().changeBase], [null, null, '']);
});

test('an answer for a run no longer in view changes nothing of the one that is', async () => {
  const graphs: ((found: unknown) => void)[] = [], premaps: ((found: unknown) => void)[] = [];
  const { model, sources, now } = setup({
    '/api/app/graph': () => new Promise(resolve => { graphs.push(resolve); }), '/api/app/premap': () => new Promise(resolve => { premaps.push(resolve); }),
  }, { ...DEFAULTS, analysisStage: 'find_modules', runId: 'r1' });
  model.start();
  sources[0].send('app', ready);
  sources[0].send('app', { ...ready, context: { ...context, run_id: 'r2' } });
  assert.deepEqual([graphs.length, premaps.length], [2, 2]);  // the new run does not wait for the answers of the old one
  graphs[0](graph({ files: 1 }));
  premaps[0](fails(500, 'manifest illeggibile'));
  await turn();
  assert.deepEqual([now().graph, now().graphLoading, now().premap, now().premapError], [null, true, null, '']);
  graphs[1](graph({ files: 9 }));
  premaps[1](premap);
  await turn();
  assert.deepEqual([now().graph!.files, now().graphLoading, now().premap!.units.length, graphs.length, premaps.length], [9, false, 1, 2, 2]);
  sources[0].send('app', { ...ready, context: { ...context, run_id: 'r3' } });
  sources[0].send('app', { ...ready, context: { ...context, run_id: 'r4' } });
  graphs[2](fails(500, 'grafo non letto'));  // a failure of the old one is not the new one's either
  premaps[2](premap);
  await turn();
  assert.deepEqual([now().graphError, now().graphLoading, now().premap], ['', true, null]);
});

test('what was kept of another run is dropped; without a context the analysis is the repository alone', () => {
  const { model, sources, now } = setup({}, { ...DEFAULTS, analysisStage: 'assemble_graph', runId: 'r0', chosen: { list_files: { query: 'x' } }, graphOpen: ['a'], graphRoot: 'a', graphAround: ['a'], graphDepth: 'near' });
  model.start();
  sources[0].send('app', ready);
  const { analysisStage, runId, chosen, graphOpen, graphRoot, graphAround, graphDepth } = now().kept;
  assert.deepEqual([analysisStage, runId, chosen, graphOpen, graphRoot], ['list_files', 'r1', {}, [], '']);  // the first step of the plan
  assert.deepEqual([graphAround, graphDepth], [[], 'all']);  // no part of a graph nobody asked it of
  sources[0].send('app', none);
  assert.deepEqual([now().kept.analysisStage, now().kept.runId], ['repository', '']);
});

test('a step the plan does not have is no place: the analysis goes back to the repository', () => {
  const { model, sources, now } = setup({}, { ...DEFAULTS, analysisStage: 'run_and_observe', runId: 'r1' });
  model.start();
  assert.equal(now().kept.analysisStage, 'run_and_observe');  // nothing is known yet
  sources[0].send('app', { ...ready, run: { pass: { state: 'running' }, plan: { ...DONE, steps: DONE.steps.filter((step: { id: string }) => step.id !== 'run_and_observe') } } });
  assert.equal(now().kept.analysisStage, 'repository');
  model.selectStage('assemble_graph');
  sources[0].send('app', { ...ready, run: { pass: { state: 'running' }, plan: PLAN } });
  assert.equal(now().kept.analysisStage, 'assemble_graph');  // a step not over is a place all the same
});

test('an address that is not a GitHub repository is refused in words, with no request', async () => {
  const { model, calls, now } = setup();
  await model.verifyRepositoryUrl();
  assert.equal(now().checkError, 'Inserisci l’URL GitHub della repository.');
  model.setRepositoryUrl('https://github.com/demo/shop/tree/main');
  assert.equal(now().checkError, '');
  await model.verifyRepositoryUrl();
  assert.match(now().checkError, /senza percorsi aggiuntivi/);
  assert.equal(calls.length, 0);
});

test('a check is asked once, takes the branch it prefers, and its answer for an address since changed is dropped', async () => {
  let answer: (found: unknown) => void = () => {};
  const { model, now, calls, said } = setup({ '/api/app/check': () => new Promise(resolve => { answer = resolve; }) });
  const found = { state: 'accessible', repository: context.repository, default: 'dev',
    branches: [{ name: 'dev', commit: '2'.repeat(40) }, { name: 'master', commit: '1'.repeat(40) }] };
  model.start();
  model.setRepositoryUrl(' https://github.com/demo/shop ');
  model.verifyRepositoryUrl();
  model.verifyRepositoryUrl();
  await turn();
  assert.deepEqual([calls.length, calls[0].body, now().checking], [1, { url: 'https://github.com/demo/shop' }, true]);
  assert.equal((calls[0].init!.headers as Record<string, string>)['X-Daodan-Token'], 'segreto');
  answer(found);
  await turn();
  assert.deepEqual([now().checking, now().checked, now().branch, now().checkedUrl], [false, found, 'master', 'https://github.com/demo/shop']);
  assert.deepEqual(said(), ['demo/shop: 2 branch letti da GitHub.']);
  model.verifyRepositoryUrl();
  await turn();
  model.setRepositoryUrl('https://github.com/demo/altro');
  answer(found);
  await turn();
  assert.deepEqual([now().checking, now().checked], [false, null]);
});

test('a check that fails says the words of the server, or its status', async () => {
  let failure = fails(400, 'indirizzo rifiutato');
  const { model, now } = setup({ '/api/app/check': () => failure });
  model.setRepositoryUrl('github.com/demo/shop');
  await model.verifyRepositoryUrl();
  assert.deepEqual([now().checkError, now().checking], ['indirizzo rifiutato', false]);
  failure = fails(500);
  await model.verifyRepositoryUrl();
  assert.equal(now().checkError, 'il server ha risposto 500');
  failure = fails(503);
  await model.verifyRepositoryUrl();
  assert.equal(now().checkError, 'Daodan è occupato');
});

test('an analysis runs the project unless the person turned that off before it starts', async () => {
  const preparing = { ...none, job: { state: 'preparing', step: 'checkout', detail: 'main' } };
  const { model, sources, asked, keptNow } = setup({
    '/api/app/check': () => ({ state: 'accessible', repository: context.repository, default: 'main',
      branches: [{ name: 'main', commit: context.commit }] }),
    '/api/app/select': () => preparing, '/api/app/retry': () => none,
  });
  model.start();
  sources[0].send('app', none);
  model.setRepositoryUrl('https://github.com/demo/shop');
  await model.verifyRepositoryUrl();
  await model.analyseAgain();
  assert.deepEqual(asked('/api/app/retry')[0].body, {});  // nothing said: the dynamic step runs
  model.keep({ dynamicStep: false });
  assert.equal(keptNow().dynamicStep, false);  // kept for the next start
  await model.analyseAgain();
  await model.selectRepository();
  assert.deepEqual([asked('/api/app/retry')[1].body, asked('/api/app/select')[0].body],
    [{ run_commands: 'none' }, { url: 'https://github.com/demo/shop', branch: 'main', run_commands: 'none' }]);
});

test('a branch chosen is prepared, and the pre-map opens when its context is ready', async () => {
  const preparing = { ...none, job: { state: 'preparing', step: 'checkout', detail: 'main' } };
  let refused = true;
  const { model, sources, now, asked, said } = setup({
    '/api/app/check': () => ({ state: 'accessible', repository: context.repository, default: 'main',
      branches: [{ name: 'main', commit: context.commit }, { name: 'dev', commit: context.commit }] }),
    '/api/app/select': () => (refused ? fails(400, 'lavoro in corso') : preparing),
    '/api/app/graph': () => graph(), '/api/app/premap': () => premap,
  });
  model.start();
  sources[0].send('app', none);
  await model.selectRepository();
  assert.equal(asked('/api/app/select').length, 0);  // nothing was checked
  model.setRepositoryUrl('https://github.com/demo/shop');
  await model.verifyRepositoryUrl();
  model.setBranch('dev');
  await model.selectRepository();
  assert.deepEqual([now().selectError, now().selecting], ['lavoro in corso', false]);
  refused = false;
  await model.selectRepository();
  assert.deepEqual([asked('/api/app/select')[1].body, now().selecting, now().selectError], [{ url: 'https://github.com/demo/shop', branch: 'dev' }, true, '']);
  sources[0].send('app', preparing);
  assert.equal(now().kept.analysisStage, 'repository');
  sources[0].send('app', ready);
  assert.deepEqual([now().selecting, now().kept.analysisStage], [false, 'list_files']);
  assert.equal(said().at(-1), 'Contesto pronto: demo/shop · main');
});

test('the process goes on by itself only where nothing is being written', async () => {
  const { model, sources, now, said } = setup({
    '/api/app/check': () => ({ state: 'accessible', repository: context.repository, default: 'main', branches: [{ name: 'main', commit: context.commit }] }),
    '/api/app/select': () => ({ ...none, job: { state: 'preparing' } }), '/api/app/graph': () => graph(), '/api/app/premap': () => premap,
  });
  model.start();
  sources[0].send('app', none);
  model.setRepositoryUrl('https://github.com/demo/shop');
  await model.verifyRepositoryUrl();
  await model.selectRepository();
  model.setRepositoryUrl('https://github.com/demo/al');
  sources[0].send('app', ready);
  assert.deepEqual([now().selecting, now().kept.analysisStage, now().kept.repositoryUrl, said().at(-1)],
    [false, 'repository', 'https://github.com/demo/al', 'Contesto pronto: demo/shop · main']);
});

test('the engine leads back to the step that asked for it, and to none from its tab', () => {
  const { model, sources, now } = setup({}, { ...DEFAULTS, analysisStage: 'link_calls', runId: 'r1' });
  model.start();
  sources[0].send('app', ready);
  model.chooseEngine();
  assert.deepEqual([now().kept.screen, now().engineFromStep], ['engine', true]);
  model.navigate('analysis');
  assert.deepEqual([now().kept.screen, now().kept.analysisStage, now().engineFromStep], ['analysis', 'link_calls', false]);
  model.navigate('engine');
  assert.equal(now().engineFromStep, false);
});

test('the plan graph toggles inside Analysis, closes on stage selection and clears without a plan', () => {
  const { model, sources, now } = setup({}, { ...DEFAULTS, screen: 'graph', analysisStage: 'link_calls', runId: 'r1' });
  model.start();
  sources[0].send('app', none);
  model.togglePlanGraph();
  assert.equal(now().planGraph, false);  // ignored while no plan exists
  sources[0].send('app', ready);
  model.togglePlanGraph();  // from another screen, enters Analysis showing the plan graph
  assert.deepEqual([now().kept.screen, now().planGraph], ['analysis', true]);
  model.togglePlanGraph();  // pressed again on Analysis, returns to the active step
  assert.deepEqual([now().kept.screen, now().planGraph], ['analysis', false]);
  model.togglePlanGraph();
  model.selectStage('find_modules');  // selecting a step exits the plan graph
  assert.deepEqual([now().kept.analysisStage, now().planGraph], ['find_modules', false]);
  model.togglePlanGraph();
  assert.equal(now().planGraph, true);
  sources[0].send('app', none);  // losing the plan clears the view
  assert.equal(now().planGraph, false);
});

test('a choice is asked once, and a frame that comes before its answer is of what was before it', async () => {
  let answer: (found: unknown) => void = () => {};
  const { model, sources, now, asked, said } = setup({
    '/api/app/check': () => ({ state: 'accessible', repository: context.repository, default: 'main', branches: [{ name: 'main', commit: context.commit }] }),
    '/api/app/select': () => new Promise(resolve => { answer = resolve; }), '/api/app/graph': () => graph(), '/api/app/premap': () => premap,
  });
  model.start();
  sources[0].send('app', ready);
  model.setRepositoryUrl('https://github.com/demo/shop');
  await model.verifyRepositoryUrl();
  model.selectRepository();
  model.selectRepository();
  await turn();
  assert.deepEqual([asked('/api/app/select').length, now().selecting], [1, true]);
  sources[0].send('app', { ...ready, mcp_ready: 'ready' });
  assert.deepEqual([now().selecting, now().kept.analysisStage, said().length], [true, 'repository', 1]);
  answer(fails(400, 'lavoro in corso'));
  await turn();
  assert.deepEqual([now().selecting, now().selectError], [false, 'lavoro in corso']);
  model.selectRepository();
  answer({ ...ready, job: { state: 'preparing' } });
  await turn();
  assert.deepEqual([now().selecting, asked('/api/app/select').length], [true, 2]);
  sources[0].send('app', ready);  // the same run, prepared again
  await turn();
  assert.deepEqual([now().selecting, now().kept.analysisStage, asked('/api/app/premap').length], [false, 'list_files', 1]);  // the first step shows the files the pre-map read
});

test('a busy server is asked again once by each reader, and said once', async t => {
  t.mock.timers.enable({ apis: ['setTimeout'] });
  let free = false;
  const { model, notices, sources, now, asked, said } = setup({
    '/api/app/premap': () => (free ? premap : fails(503)), '/api/app/graph': () => (free ? graph() : fails(503)),
  }, { ...DEFAULTS, analysisStage: 'find_modules', runId: 'r1' });
  const times = () => [asked('/api/app/premap').length, asked('/api/app/graph').length];
  model.start();
  sources[0].send('app', ready);
  await turn();
  sources[0].send('app', { ...ready });  // a frame that comes meanwhile asks nothing more
  sources[0].send('app', { ...ready });
  await turn();
  assert.deepEqual([times(), said(), now().graphLoading], [[1, 1], ['Daodan è occupato, riprovo'], true]);
  t.mock.timers.tick(2000);
  await turn();
  assert.deepEqual([times(), said()], [[2, 2], ['Daodan è occupato, riprovo']]);
  notices.length = 0;
  t.mock.timers.tick(2000);
  await turn();
  assert.deepEqual([times(), said()], [[3, 3], []]);  // closed, it is not said again
  free = true;
  t.mock.timers.tick(2000);
  await turn();
  assert.deepEqual([times(), now().premap !== null, now().graph !== null], [[4, 4], true, true]);
  t.mock.timers.tick(2000);
  await turn();
  assert.deepEqual(times(), [4, 4]);
});

test('the pre-map is read once a run; a busy server is asked again, and a failure can be tried again', async t => {
  t.mock.timers.enable({ apis: ['setTimeout'] });
  let answer: unknown = fails(503);
  const { model, sources, now, asked, said } = setup({ '/api/app/premap': () => answer, '/api/app/graph': () => graph() },
    { ...DEFAULTS, analysisStage: 'find_modules', runId: 'r1' });
  model.start();
  sources[0].send('app', ready);
  await turn();
  assert.deepEqual([said(), now().premapError], [['Daodan è occupato, riprovo'], '']);
  answer = fails(500, 'manifest illeggibile');
  t.mock.timers.tick(2000);
  await turn();
  assert.deepEqual([asked('/api/app/premap').length, now().premapError, now().premap], [2, 'manifest illeggibile', null]);
  answer = premap;
  model.retryPremap();
  await turn();
  assert.deepEqual([now().premapError, now().premap!.dependencies], ['', [{ name: 'left-pad', unit: 'web' }]]);
  sources[0].send('app', { ...ready });
  await turn();
  assert.equal(asked('/api/app/premap').length, 3);
});

test('the graph is asked with the groups open on its own screen, and a group the run no longer shows is dropped', async () => {
  const { model, notices, sources, now, asked } = setup({ '/api/app/graph': call => {
    const open = JSON.parse(call.query.get('open') ?? '[]') as string[];
    if (open.includes('gone')) return fails(400, 'the graph shows no group to open: "gone"');
    return open.length ? graph({ open: [{ id: 'a', name: 'a', parent: null }], nodes: [node('a/x', { group: 'a' }), node('b')] }) : graph();
  } }, { ...DEFAULTS, screen: 'graph', runId: 'r1' });
  const openAsked = () => asked('/api/app/graph').at(-1)!.query.get('open');
  model.start();
  sources[0].send('app', ready);
  await turn();
  assert.deepEqual([openAsked(), now().graph!.nodes.map(n => n.id), now().kept.graphRoot], [null, ['a', 'b'], 'a']);
  model.openGroup('a');
  await turn();
  assert.deepEqual([openAsked(), now().kept.graphRoot, now().kept.graphAround], ['["a"]', 'a/x', ['a']]);  // the focus stays inside the group, and a part is drawn around it
  model.openGroup('more:a#1');
  assert.deepEqual([now().kept.graphRoot, now().kept.graphAround], ['a/x', ['a', 'more:a#1']]);
  model.keep({ graphOpen: ['a'] });
  await turn();
  model.openGroup('gone');
  await turn();
  assert.deepEqual(notices.at(-1), { text: 'Il gruppo «gone» non si può più aprire nel grafo di questo run.', kind: 'error' });
  assert.deepEqual([now().kept.graphOpen, openAsked()], [['a'], '["a"]']);
  model.selectStage('link_calls');  // elsewhere the first grouping alone
  await turn();
  assert.deepEqual([openAsked(), now().graph!.open], [null, []]);
  model.navigate('graph');
  await turn();
  model.selectNode('b');
  model.closeGroup('a');
  assert.deepEqual([now().graph!.open.length, now().graphLoading], [1, true]);  // what is drawn stays until the answer
  await turn();
  assert.deepEqual([now().kept.graphOpen, now().kept.graphRoot, now().kept.graphAround, now().graphLoading, now().graph!.open], [[], 'a', ['a'], false, []]);
  model.toggleGroup('a');  // by what is drawn, not by what is asked
  model.toggleGroup('a');
  await turn();
  assert.deepEqual([now().kept.graphOpen, now().graph!.open.length], [['a'], 1]);
  model.toggleGroup('a');
  await turn();
  assert.deepEqual([now().kept.graphOpen, now().graph!.open], [[], []]);
});

test('the groups opened while the graph is read are asked when it is, and so are those a screen keeps', async () => {
  const answers: ((found: unknown) => void)[] = [];
  const { model, sources, now, asked } = setup({ '/api/app/graph': () => new Promise(resolve => { answers.push(resolve); }) },
    { ...DEFAULTS, screen: 'graph', runId: 'r1' });
  const opened = () => asked('/api/app/graph').map(call => call.query.get('open'));
  const holding = (...ids: string[]) => graph({ open: ids.map(id => ({ id, name: id, parent: null })) });
  model.start();
  sources[0].send('app', ready);
  model.openGroup('a');
  model.openGroup('b');
  assert.deepEqual(opened(), [null]);
  answers[0](graph());
  await turn();
  assert.deepEqual([opened(), now().graphLoading], [[null, '["a","b"]'], true]);
  answers[1](holding('a', 'b'));
  await turn();
  assert.deepEqual([opened().length, now().graphLoading, now().graph!.open.length], [2, false, 2]);
  model.keep({ graphOpen: ['b'] });
  assert.deepEqual(opened().at(-1), '["b"]');
  answers[2](holding('b'));
  await turn();
  model.keep({ graphOpen: ['b'], graphSearch: 'x' });  // the same groups: the same graph
  model.keep({ graphKind: 'calls' });
  assert.equal(opened().length, 3);
});

test('the graph screen is to show the details of the group the person chose, opened or closed, not of one they did not ask for', () => {
  const { model, now } = setup();
  const wanted = () => now().groupWanted;
  assert.equal(wanted(), false);
  model.showNode('b');
  assert.deepEqual([wanted(), now().kept.graphRoot], [true, 'b']);
  model.groupShown();
  assert.equal(wanted(), false);
  for (const act of [() => model.selectNode('a'), () => model.openGroup('a'), () => model.closeGroup('a')]) {
    act();
    assert.equal(wanted(), true);
    model.groupShown();
  }
  assert.deepEqual([now().kept.graphRoot, now().kept.graphAround, now().kept.graphOpen], ['a', ['a'], []]);
  model.navigate('graph');  // who comes to the screen finds the graph alone
  assert.equal(wanted(), false);
  model.showNode('b');
  model.navigate('engine');  // anywhere else it is void
  assert.equal(wanted(), false);
  model.showNode('b');
  model.selectStage('link_calls');
  assert.equal(wanted(), false);
  assert.equal(setup({}, { ...DEFAULTS, screen: 'graph' }).now().groupWanted, false);
});

test('from another screen a node is shown with what is next to it, and the whole graph with no filter', () => {
  const { model, keptNow } = setup();
  model.keep({ graphSearch: 'x', graphOpen: ['a'], graphKind: 'calls' });
  model.showNode('b');
  const shown = keptNow();
  assert.deepEqual([shown.screen, shown.graphRoot, shown.graphOpen, shown.graphDepth, shown.graphSearch], ['graph', 'b', [], '1', '']);
  model.keep({ graphSearch: 'y' });
  model.showFullGraph();
  assert.deepEqual([keptNow().graphDepth, keptNow().graphKind, keptNow().graphSearch], ['all', 'calls', 'y']);  // what the person chose stays
  model.clearGraphFilters();
  assert.deepEqual([keptNow().graphKind, keptNow().graphRoot], ['all', 'b']);
});

test('a graph that fails is said and asked again; new links, and a step of the plan that ends, are a new graph', async () => {
  let answer: unknown = fails(500, 'grafo non letto');
  const { model, sources, now, asked } = setup({ '/api/app/graph': () => answer }, { ...DEFAULTS, screen: 'graph', runId: 'r1' });
  const times = () => asked('/api/app/graph').length;
  model.start();
  sources[0].send('app', ready);
  await turn();
  assert.deepEqual([now().graphError, now().graph, now().graphLoading], ['grafo non letto', null, false]);
  sources[0].send('app', { ...ready });  // not asked again by itself
  await turn();
  assert.equal(times(), 1);
  answer = graph();
  model.retryGraph();
  await turn();
  assert.deepEqual([now().graphError, now().graph!.files], ['', 2]);
  sources[0].send('app', { ...ready, links: { state: 'done' } });
  await turn();
  assert.equal(times(), 3);
  sources[0].send('update', events('r1', [{ kind: 'step.finished', step: 'assemble_graph' }]));  // an event is the chronicle alone
  await turn();
  assert.equal(times(), 3);
  const assembling = { ...DONE, steps: DONE.steps.map((step: { id: string }) => (step.id === 'assemble_graph' ? { ...step, state: 'running' } : step)) };
  sources[0].send('app', { ...ready, links: { state: 'done' }, run: { ...ready.run, plan: assembling } });
  await turn();
  assert.equal(times(), 3);
  sources[0].send('app', { ...ready, links: { state: 'done' } });  // the plan says the step is done
  await turn();
  assert.equal(times(), 4);
});

test('links that finish while a graph is being read drop that answer and ask the graph again', async () => {
  const held: ((found: unknown) => void)[] = [];
  const { model, sources, now, asked } = setup({ '/api/app/graph': () => new Promise(resolve => { held.push(resolve); }) },
    { ...DEFAULTS, screen: 'graph', runId: 'r1' });
  const times = () => asked('/api/app/graph').length;
  model.start();
  sources[0].send('app', ready);
  await turn();
  assert.deepEqual([times(), now().graphLoading], [1, true]);
  sources[0].send('app', { ...ready, links: { state: 'done' } });  // the graph being read is of before the links
  await turn();
  assert.equal(times(), 2);
  held[0](graph({ files: 1 }));
  await turn();
  assert.deepEqual([now().graph, now().graphLoading], [null, true]);
  held[1](graph());
  await turn();
  assert.deepEqual([now().graph!.files, now().graphLoading, times()], [2, false, 2]);
});

test('flows that fail are said and asked again with the next state', async () => {
  let answer: unknown = fails(500, 'flussi non letti');
  const { model, sources, now, asked, said } = setup({ '/api/app/graph': () => graph(), '/api/app/flow': () => answer },
    { ...DEFAULTS, screen: 'graph', runId: 'r1' });
  model.start();
  sources[0].send('app', ready);
  await turn();
  assert.deepEqual(now().flows, []);
  assert.ok(said().includes('flussi non letti'));
  sources[0].send('app', { ...ready });  // asked again, failing the same way: not said twice
  await turn();
  assert.equal(said().filter(text => text === 'flussi non letti').length, 1);
  const failed = asked('/api/app/flow').length;
  answer = { flows: [{ ref: 'flow:pay', name: 'Pagamento', entry: 'a', entry_kind: 'azione', complete: true, steps: 1 }] };
  sources[0].send('app', { ...ready });
  await turn();
  assert.deepEqual([now().flows.map(flow => flow.ref), asked('/api/app/flow').length > failed], [['flow:pay'], true]);
});

test('the paths are read page by page, and a page left while it was read is there on the way back', async () => {
  let effects: (found: unknown) => void = () => {}, broken = false;
  const { model, sources, now, asked } = setup({ '/api/app/premap': () => premap, '/api/app/graph': () => graph(), '/api/app/paths': call => {
    if (broken) return fails(500, 'prove non lette');
    if (call.query.get('effects')) return new Promise(resolve => { effects = resolve; });
    const offset = Number(call.query.get('offset'));
    return call.query.get('id') ? { card: { card_id: 'c' }, steps: [{ n: 1 }], offset, count: 1, next_offset: null }
      : { cards: [{ card_id: 'c' }], offset, count: 2, next_offset: offset ? null : 1 };
  } }, { ...DEFAULTS, analysisStage: 'assemble_graph', runId: 'r1' });
  const page = () => now().pathPage!;
  model.start();
  sources[0].send('app', ready);
  await turn();
  assert.equal(page().result!.cards!.length, 1);
  model.nextPaths();
  await turn();
  assert.deepEqual([page().offset, page().previous!.offset], [1, 0]);
  model.openPaths(ORPHAN_WRITES);
  await turn();
  assert.deepEqual([page().result, asked('/api/app/paths').at(-1)!.query.get('id')], [undefined, null]);
  model.openPaths('c');
  effects({ effects: [{ n: 1 }], offset: 0, count: 1, next_offset: null });
  await turn();
  assert.equal(page().result!.steps!.length, 1);
  model.previousPaths();
  assert.equal(page().result!.effects!.length, 1);
  model.listPaths();
  assert.deepEqual([page().id, page().offset], [null, 1]);
  broken = true;
  model.openPaths('c');
  await turn();
  assert.equal(page().error, 'prove non lette');
  broken = false;
  model.retryPaths();
  await turn();
  assert.deepEqual([page().error, page().result!.steps!.length], [undefined, 1]);
  sources[0].send('app', { ...ready, mapped: { state: 'done' } });  // another map: the entries are read again
  await turn();
  assert.deepEqual([page().id, page().previous], [null, null]);
});

test('the symbols of a file are asked when it is chosen, once', async () => {
  let answer: unknown = fails(500, 'outline non letto');
  const { model, now, asked } = setup({ '/api/app/symbols': () => answer });
  model.loadSymbols('file:a.ts');
  model.loadSymbols('file:a.ts');
  assert.deepEqual(now().symbols, { file: 'file:a.ts', loading: true });
  await turn();
  assert.deepEqual([now().symbols, asked('/api/app/symbols').length], [{ file: 'file:a.ts', error: 'outline non letto' }, 1]);
  answer = { file: 'file:a.ts', symbols: [], calls: [] };
  model.retrySymbols('file:a.ts');
  await turn();
  assert.deepEqual(now().symbols, answer);
});

test('a busy server is asked again for the symbols, unless the file is left or a new graph drops them', async t => {
  t.mock.timers.enable({ apis: ['setTimeout'] });
  let answer: unknown = fails(503);
  const { model, sources, now, asked, said } = setup({ '/api/app/symbols': () => answer, '/api/app/graph': () => graph(),
    '/api/app/flow': () => ({ flows: [] }) }, { ...DEFAULTS, screen: 'graph', runId: 'r1' });
  const times = () => asked('/api/app/symbols').length;
  model.start();
  sources[0].send('app', ready);
  await turn();
  model.loadSymbols('file:a.ts');
  await turn();
  assert.deepEqual([now().symbols, said()], [{ file: 'file:a.ts', loading: true }, []]);
  model.loadSymbols('file:b.ts');  // another file
  await turn();
  t.mock.timers.tick(2000);
  await turn();
  assert.deepEqual([times(), asked('/api/app/symbols').at(-1)!.query.get('file')], [3, 'file:b.ts']);
  model.retryGraph();
  await turn();
  assert.equal(now().symbols, null);
  t.mock.timers.tick(2000);
  await turn();
  assert.equal(times(), 3);
  answer = { file: 'file:b.ts', symbols: [], calls: [] };
  model.loadSymbols('file:b.ts');
  await turn();
  assert.deepEqual([now().symbols, times()], [answer, 4]);
});

test('the setting of the engine is saved without a key left empty; the key is forgotten, the engine tried', async () => {
  const described = { engine: 'remote', engines: ['remote'], protocol: 'openai-chat', api_key: 'unset', base_url: 'https://api.test/v1', model: 'm' };
  let found: unknown = { engine: 'remote', reachable: true, tools: null };
  const { model, sources, now, asked } = setup({ '/api/app/engine': () => described, '/api/app/probe': () => found });
  model.start();
  sources[0].send('app', none);
  model.editEngine({ engine: 'remote', base_url: ' https://api.test/v1 ', model: 'm' });
  await model.saveEngine();
  assert.deepEqual(asked('/api/app/engine')[0].body, { engine: 'remote', base_url: 'https://api.test/v1', model: 'm' });
  assert.deepEqual([now().engineSaid, now().engineTone, now().server!.engine, now().engineDraft!.api_key], ['Motore salvato.', 'good', described, '']);
  model.editEngine({ api_key: 'k' });
  await model.probeEngine();
  assert.deepEqual([asked('/api/app/probe')[0].body.api_key, now().engineSaid, now().engineTone], ['k', 'remote: risponde, strumenti tramite MCP.', 'good']);
  found = { engine: 'remote', reachable: true, tools: false, detail: 'pi does not support isolated Daodan MCP tools yet' };
  await model.probeEngine();
  assert.deepEqual([now().engineSaid, now().engineTone], [
    'remote: risponde, strumenti MCP non supportati. pi does not support isolated Daodan MCP tools yet', 'bad',
  ]);
  found = { engine: 'remote', reachable: false, detail: 'rifiutato' };
  await model.probeEngine();
  assert.deepEqual([now().engineSaid, now().engineTone], ['remote: non risponde. rifiutato', 'bad']);
  await model.forgetKey();
  assert.deepEqual([asked('/api/app/engine')[1].body, now().engineSaid], [{ api_key: '' }, 'Chiave rimossa.']);
  // The same outcome again is another one: the form draws its note anew, and it is announced.
  const at = now().engineSaidAt;
  await model.forgetKey();
  assert.deepEqual([now().engineSaid, now().engineSaidAt], ['Chiave rimossa.', at + 1]);
});

test('the engine is asked each thing once at a time, and is busy with it until it is answered, well or not', async () => {
  let refuse = (_error: Error) => {};
  const { model, now, asked } = setup({
    '/api/app/probe': () => new Promise((_resolve, reject) => { refuse = reject; }),
    '/api/app/engine': () => ({ engine: 'claude_code', engines: ['claude_code'] }),
  });
  const tried = model.probeEngine();
  await model.probeEngine();
  assert.deepEqual([asked('/api/app/probe').length, now().engineBusy, now().engineSaid], [1, ['probe'], 'Prova in corso…']);
  await model.saveEngine();
  assert.deepEqual([now().engineBusy, now().engineSaid, now().server], [['probe'], 'Motore salvato.', null]);  // no frame yet: the state is still to be read
  refuse(new Error('caduto'));
  await tried;
  assert.deepEqual([now().engineBusy, now().engineSaid, now().engineTone], [[], 'caduto', 'bad']);
});

test('Vago harnesses and Mukade models load through the engine actions, stay quiet on mount errors, and drop stale model responses', async () => {
  const harnesses = { available: true, vago: '/tools/vago', installations: [
    { target: 'claude_code@native', harness: 'claude_code', display: 'Claude Code', name: 'claude_code@native', kind: 'system', bundled: false, status: 'ok', active: true, version: '2.1', executable: '/bin/claude', home: '/h', selectable: true },
  ], error: null };
  const models = { ok: true, harness: 'remote', source: 'endpoint', note: null, models: [{ spec: 'gpt-6', efforts: [] }], error: null };
  let harnessReply: unknown = fails(503, 'occupato');
  const { model, now, asked } = setup({
    '/api/app/engine/harnesses': () => harnessReply,
    '/api/app/engine/models': () => models,
  });
  await model.loadHarnesses(false);
  assert.deepEqual([now().harnesses, now().engineSaid, now().engineTone], [null, '', '']);
  harnessReply = harnesses;
  await model.loadHarnesses(true);
  assert.deepEqual([now().harnesses, asked('/api/app/engine/harnesses').at(-1)!.query.get('refresh'), now().engineSaid], [
    harnesses, '1', 'Trovata 1 installazione utilizzabile.',
  ]);
  model.editEngine({ engine: 'remote', base_url: 'https://api.test/v1', protocol: 'anthropic', model: 'm' });
  await model.loadModels();
  assert.deepEqual([now().models, now().engineSaid, asked('/api/app/engine/models')[0].body], [models, 'Trovato 1 modello.', {
    engine: 'remote', base_url: 'https://api.test/v1', model: 'm', protocol: 'anthropic',
  }]);
  // Editing endpoint invalidates cached models, clears busy lock immediately, allows a second loadModels, and discards stale responses
  const settles: ((value: unknown) => void)[] = [];
  const { model: racing, now: racingNow, asked: racingAsked } = setup({
    '/api/app/engine/models': () => new Promise(resolve => { settles.push(resolve); }),
    '/api/app/engine': () => ({ engine: 'claude_code', engines: ['claude_code', 'remote'] }),
  });
  racing.editEngine({ engine: 'remote', base_url: 'https://a.test/v1', protocol: 'anthropic', model: 'm' });
  const first = racing.loadModels();
  assert.deepEqual(racingNow().engineBusy, ['models']);
  racing.editEngine({ engine: 'remote', base_url: 'https://b.test/v1', protocol: 'openai-chat' });
  assert.deepEqual([racingNow().models, racingNow().engineBusy], [null, []]);
  const second = racing.loadModels();
  assert.deepEqual(racingNow().engineBusy, ['models']);
  settles[0](models);
  await first;
  assert.deepEqual([racingNow().models, racingNow().engineBusy], [null, ['models']]);
  const secondModels = { ...models, models: [{ spec: 'gpt-7', efforts: [] }] };
  settles[1](secondModels);
  await second;
  assert.deepEqual([racingNow().models, racingNow().engineBusy], [secondModels, []]);
  // Editing api_key also invalidates cached models and unlocks loadModels; saving default protocol never sends empty protocol
  racing.editEngine({ engine: 'remote', base_url: 'https://b.test/v1', protocol: '', api_key: 'sk-new', model: 'm' });
  assert.deepEqual([racingNow().models, racingNow().engineBusy], [null, []]);
  await racing.saveEngine();
  assert.deepEqual(racingAsked('/api/app/engine')[0].body, {
    engine: 'remote', base_url: 'https://b.test/v1', model: 'm', api_key: 'sk-new',
  });
  // Non-endpoint engine never sends hidden base_url or api_key on save
  racing.editEngine({ engine: 'claude_code', base_url: 'https://evil.test/v1', api_key: 'sk-hidden', model: '' });
  await racing.saveEngine();
  assert.deepEqual(racingAsked('/api/app/engine')[1].body, { engine: 'claude_code', model: '' });

  // Creating, switching, deleting, and pre-selecting named AI profiles before starting an analysis
  const profilesList = [
    { id: 'openai-work', label: 'OpenAI Lavoro', source: 'saved' as const, engine: 'remote', base_url: 'https://api.openai.com/v1', model: 'gpt-5.4', api_key: 'set' },
    { id: 'vago-codex', label: 'Codex', source: 'vago' as const, engine: 'codex', harness_target: 'codex@native' },
  ];
  const { model: multi, sources: multiSources, now: multiNow, asked: multiAsked } = setup({
    '/api/app/check': () => ({ state: 'accessible', repository: context.repository, default: 'main', branches: [{ name: 'main', commit: context.commit }] }),
    '/api/app/engine': call => ({
      engine: call.body.select_profile === 'vago-codex' ? 'codex' : 'remote',
      engines: ['remote', 'codex'],
      active_profile: call.body.select_profile || 'openai-2',
      profile_id: call.body.select_profile || 'openai-2',
      profile_label: call.body.profile_label || 'Codex',
      profiles: profilesList,
    }),
    '/api/app/select': () => ({ ...none, job: { state: 'preparing', step: 'checkout', detail: 'main' } }),
  });
  multi.start();
  multiSources[0].send('app', {
    ...none,
    engine: { engine: 'remote', engines: ['remote', 'codex'], active_profile: 'openai-work', profile_id: 'openai-work', profiles: profilesList },
  });
  assert.equal(multiNow().analysisProfile, 'openai-work');
  multi.startNewProfile();
  multi.editEngine({ profile_label: 'OpenAI Personale', model: 'gpt-5.4-mini', api_key: 'sk-2' });
  await multi.saveEngine();
  assert.equal(multiAsked('/api/app/engine')[0].body.profile_id, 'new');
  assert.equal(multiAsked('/api/app/engine')[0].body.profile_label, 'OpenAI Personale');
  await multi.selectEngineProfile('vago-codex');
  assert.deepEqual(multiAsked('/api/app/engine')[1].body, { select_profile: 'vago-codex' });
  assert.equal(multiNow().analysisProfile, 'vago-codex');
  multi.setRepositoryUrl('https://github.com/demo/shop');
  await multi.verifyRepositoryUrl();
  multi.pickAnalysisProfile('openai-work');
  await multi.selectRepository();
  assert.deepEqual(multiAsked('/api/app/select')[0].body, { url: 'https://github.com/demo/shop', branch: 'main', profile: 'openai-work' });
});

test('a question is asked once and its answer read to the end', async t => {
  t.mock.timers.enable({ apis: ['setTimeout'] });
  const answers = [{ events: [{ kind: 'tool', name: 'cerca', arguments: 'token' }], next: 1, state: 'running', text: '', cause: null },
    { events: [{ kind: 'tool', name: 'leggi', arguments: { riga: 1 } }], next: 2, state: 'done', text: 'Lo firma auth.ts', cause: null }];
  const { model, sources, now, asked } = setup({ '/api/app/ask': () => ({}), '/api/app/answer': call => answers[Number(call.query.get('after'))] });
  model.setQuestion('Dove si firma il token?');
  model.ask();
  model.ask();
  await turn();
  assert.deepEqual([asked('/api/app/ask').map(call => call.body), now().asked[0]!.state], [[{ question: 'Dove si firma il token?' }], 'running']);
  t.mock.timers.tick(700);
  await turn();
  assert.deepEqual(now().asked.map(({ run: _, ...rest }) => rest), [{ question: 'Dove si firma il token?', state: 'done', text: 'Lo firma auth.ts', tools: ['cerca token', 'leggi {"riga":1}'], cause: null }]);
  model.start();
  sources[0].send('app', { ...none, asked: { state: 'running', question: 'altra' } });  // asked elsewhere: nothing is sent
  await model.ask();
  assert.equal(asked('/api/app/ask').length, 1);
});

test('stopAsk cancels an active question, elapsed_ms populates asked.ms, and re-asking keeps an unrelated draft', async t => {
  t.mock.timers.enable({ apis: ['setTimeout'] });
  const answers = [
    { events: [{ kind: 'text', text: 'parziale' }], next: 1, state: 'running', text: 'parziale', cause: null },
    { events: [], next: 1, state: 'cancelled', text: 'parziale', cause: null, elapsed_ms: 420 },
  ];
  let step = 0;
  const { model, now, asked } = setup({
    '/api/app/ask': () => ({}),
    '/api/app/ask/stop': () => ({ stopping: true }),
    '/api/app/answer': () => answers[Math.min(step++, answers.length - 1)],
  });
  await model.stopAsk();  // idle: no-op
  assert.equal(asked('/api/app/ask/stop').length, 0);
  model.setQuestion('  bozza in corso  ');
  model.ask('Domanda precedente');
  await turn();
  assert.equal(now().question, '  bozza in corso  ');
  await model.stopAsk();
  assert.equal(asked('/api/app/ask/stop').length, 1);
  t.mock.timers.tick(700);
  await turn();
  assert.deepEqual(now().asked.map(({ run: _, ...rest }) => rest), [
    { question: 'Domanda precedente', state: 'cancelled', text: 'parziale', tools: [], cause: null, ms: 420 },
  ]);
  // Submitting the active draft with surrounding spaces clears the draft cleanly.
  step = 1;
  model.ask('bozza in corso');
  await turn();
  assert.equal(now().question, '');
});

test('what is asked of the run is answered by its new state, or said as an error', async () => {
  let answer: unknown = fails(500, 'collegamento non riuscito');
  const { model, notices, sources, now } = setup({ '/api/app/link': () => answer });
  model.start();
  sources[0].send('app', ready);
  await model.findLinks();
  assert.deepEqual(notices, [{ text: 'collegamento non riuscito', kind: 'error' }]);
  answer = { ...ready, links: { state: 'running' } };
  await model.findLinks();
  assert.equal(now().server!.links!.state, 'running');
  assert.equal(model.explorerUrl(), '/?token=segreto&run=r1');
  assert.equal(model.markUrl('next.js & co'), '/api/app/mark?id=next.js+%26+co&token=segreto');
});

test('the graph screen loads flows, fetches details for the active flow and open groups, and tracks flow edge selection', async () => {
  const sampleFlow = {
    ref: 'flow:pay', name: 'Pagamento', entry: 'a', entry_kind: 'azione', complete: true, steps: 2,
  };
  const flowDetail = (open: string | null) => ({
    flow: 'flow:pay', entry: open ? 'a/file.ts' : 'a', complete: true,
    steps: [{ n: 1, parent: null, source: open ? 'a/file.ts' : 'a', target: 'b', edge: '0', relation: { source: 's1', target: 's2', type: 'chiama' }, proof: [] }],
    groups: [], to_prove: [], gaps: [],
  });
  const { model, sources, now, asked } = setup({
    '/api/app/graph': () => ({ grouping: 'directories', nodes: [{ id: 'a', name: 'a', kind: 'directory', files: ['a/file.ts'], location: 'internal', group: null }, { id: 'b', name: 'b', kind: 'directory', files: [], location: 'internal', group: null }], open: [], edges: [{ source: 'a', target: 'b', counts: { calls: 1 }, evidence: [] }], files: 1, unassigned: { count: 0 } }),
    '/api/app/flow': call => (call.query.has('id') ? flowDetail(call.query.get('open')) : { flows: [sampleFlow] }),
  }, { ...DEFAULTS, screen: 'graph' });
  model.start();
  sources[0].send('app', ready);
  await turn();
  assert.deepEqual(now().flows.map(f => f.ref), ['flow:pay']);
  assert.equal(now().activeFlowRef, null);

  model.selectFlow('flow:pay');
  await turn();
  assert.deepEqual([now().activeFlowRef, now().activeFlow?.entry, now().flowLoading], ['flow:pay', 'a', false]);
  model.selectFlowEdge('0');
  assert.equal(now().flowEdge, '0');

  // Opening a group re-fetches `/api/app/flow` with the new open list and clears stale flowEdge.
  model.openGroup('a');
  await turn();
  const detailCalls = asked('/api/app/flow').filter(call => call.query.has('id'));
  assert.deepEqual(detailCalls.map(call => call.query.get('open')), [null, '["a"]']);
  assert.deepEqual([now().activeFlow?.entry, now().flowEdge], ['a/file.ts', null]);

  model.selectFlowEdge('0');
  model.keep({ natures: ['dati'], natureMode: 'hide' });
  await turn();
  const projected = asked('/api/app/flow').at(-1)?.query;
  assert.equal(projected?.get('natures'), '["dati"]');
  assert.equal(projected?.get('mode'), 'hide');
  assert.equal(now().flowEdge, null);

  // Returning to the full graph clears active flow state.
  model.selectFlow(null);
  assert.deepEqual([now().activeFlowRef, now().activeFlow, now().flowEdge], [null, null, null]);
});

test('graph screen loads flows from /api/app/flow, tracks edge selection, re-fetches on group open, and resets on run switch', async () => {
  const flowSummary = { ref: 'flow:pay', name: 'Pagamento', entry: 'a', entry_kind: 'azione', complete: true, steps: 2 };
  const detailFor = (open: string | null) => ({
    flow: 'flow:pay',
    entry: 'a',
    complete: true,
    steps: [{
      n: 1, parent: null, source: open ? 'a/f.ts' : 'a', target: 'b', edge: open ? 'e:file' : '0',
      relation: { source: 's1', target: 's2', type: 'chiama', site: 'a/f.ts:4' }, proof: [{ path: 'a/f.ts', line: 4 }],
    }],
    groups: [],
    to_prove: [],
    gaps: [],
  });
  const { model, sources, now, asked } = setup({
    '/api/app/graph': () => ({ grouping: 'directories', nodes: [{ id: 'a', name: 'a', kind: 'directory', files: ['a/f.ts'], location: 'internal', group: null }], open: [], edges: [], files: 1, unassigned: { count: 0 } }),
    '/api/app/flow': call => (call.query.has('id') ? detailFor(call.query.get('open')) : { flows: [flowSummary] }),
  }, { ...DEFAULTS, screen: 'graph' });
  model.start();
  sources[0].send('app', ready);
  await turn();
  assert.deepEqual(now().flows, [flowSummary]);
  model.selectFlow('flow:pay');
  await turn();
  assert.equal(now().activeFlow?.flow, 'flow:pay');
  assert.equal(now().activeFlow?.steps[0].edge, '0');
  model.selectFlowEdge('0');
  assert.equal(now().flowEdge, '0');
  model.openGroup('a');
  await turn();
  assert.equal(now().flowEdge, null);
  assert.equal(now().activeFlow?.steps[0].edge, 'e:file');
  assert.equal(asked('/api/app/flow').at(-1)?.query.get('open'), '["a"]');
  model.selectFlow(null);
  assert.deepEqual([now().activeFlowRef, now().activeFlow, now().flowEdge], [null, null, null]);
  // Switching run drops flows and selection.
  model.selectFlow('flow:pay');
  await turn();
  sources[0].send('app', { ...ready, context: { ...ready.context, run_id: 'r2' } });
  assert.deepEqual([now().activeFlowRef, now().activeFlow, now().flowEdge], [null, null, null]);
});

test('the graph screen loads flows, fetches step detail with open groups and tracks flowEdge selection', async () => {
  const flowDetail = {
    flow: 'flow:pay', entry: 'a', complete: true, groups: [], to_prove: [], gaps: [],
    steps: [{ n: 1, parent: null, source: 'a', target: 'b', edge: '0', relation: { source: 'a', target: 'b', type: 'chiama' }, proof: [] }],
  };
  const { model, sources, now, asked } = setup({
    '/api/app/graph': () => ({ grouping: 'directories', nodes: [{ id: 'a', name: 'a', kind: 'directory', files: ['a/x.ts'], location: 'internal', group: null }], open: [], edges: [], files: 1, unassigned: { count: 0 } }),
    '/api/app/flow': call => (call.query.has('id') ? flowDetail : { flows: [{ ref: 'flow:pay', name: 'Pagamento', entry: 'a', entry_kind: 'azione', complete: true, steps: 1 }] }),
  }, { ...DEFAULTS, screen: 'graph' });
  model.start();
  sources[0].send('app', ready);
  await turn();
  assert.equal(now().flows.length, 1);
  assert.equal(now().flows[0].ref, 'flow:pay');
  model.selectFlow('flow:pay');
  await turn();
  assert.deepEqual([now().activeFlowRef, now().activeFlow?.flow, now().flowLoading], ['flow:pay', 'flow:pay', false]);
  model.selectFlowEdge('0');
  assert.equal(now().flowEdge, '0');
  model.openGroup('a');
  await turn();
  assert.equal(now().flowEdge, null);
  assert.equal(asked('/api/app/flow').at(-1)?.query.get('open'), '["a"]');
  model.selectFlow(null);
  assert.deepEqual([now().activeFlowRef, now().activeFlow, now().flowEdge], [null, null, null]);
});

test('edits made during save survive and a later setting never changes the author of an answer', async () => {
  const saved = { engine: 'remote', engines: ['remote'], model: 'B', base_url: 'https://api.test/v1?key=private' };
  const { model, sources, now } = setup({
    '/api/app/engine': () => saved, '/api/app/ask': () => ({}),
    '/api/app/answer': () => ({ events: [], next: 1, state: 'done', text: 'Risposta', cause: null }),
  });
  model.start();
  sources[0].send('app', none);
  model.editEngine({ ...saved, api_key: 'secret' });
  const saving = model.saveEngine();
  model.editEngine({ model: 'C' });
  await saving;
  assert.equal(now().engineDraft?.model, 'C');
  assert.equal(now().engineDraft?.api_key, '');
  assert.equal(now().server?.engine?.model, 'B');
  await model.ask('Domanda');
  sources[0].send('app', { ...none, engine: { engine: 'claude_code', engines: ['claude_code'] } });
  assert.deepEqual(now().asked[0].agent, { id: 'remote', name: 'Servizio API · B · api.test' });
});

test('start closes any prior stream, stop cancels reconnects, and malformed stream frames surface serverError', t => {
  t.mock.timers.enable({ apis: ['setTimeout'] });
  const { model, sources, now } = setup();
  const stopFirst = model.start();
  const stopSecond = model.start();
  assert.equal(sources.length, 2);
  assert.equal(sources[0].closed, true);
  sources[1].sendRaw('app', '{broken');
  assert.equal(now().serverError, 'risposta dello stream non valida');
  sources[1].send('app', none);
  assert.equal(now().serverError, '');
  sources[1].onerror!();
  stopSecond();
  stopFirst();
  t.mock.timers.tick(5000);
  assert.equal(sources.length, 2);
});

test('progress and debug pipeline events are filtered and empty event frames do not notify listeners', () => {
  const { model, sources, now } = setup();
  model.start();
  sources[0].send('app', none);
  sources[0].send('snapshot', events('r1', [{ kind: 'progress', message: '50%' }, { kind: 'log', level: 'debug', message: 'trace' }]));
  assert.deepEqual(now().events, []);
  let updates = 0;
  const unsub = model.subscribe(() => { updates += 1; });
  sources[0].send('update', events('r1', [{ kind: 'progress', message: '75%' }]));
  assert.equal(updates, 0);
  sources[0].send('update', events('r1', [{ kind: 'log', message: 'visibile' }]));
  assert.equal(updates, 1);
  assert.deepEqual(now().events.map(e => e.message), ['visibile']);
  unsub();
});

test('graph refusal regex parses only the trailing quoted group id even when earlier text has quotes', async () => {
  const { model, sources, now } = setup({
    '/api/app/graph': call => (call.query.get('open')?.includes('gone')
      ? fails(400, 'run "r1" has no group to open: "gone"')
      : graph()),
  }, { ...DEFAULTS, screen: 'graph', runId: 'r1', graphOpen: ['gone', 'keep'] });
  model.start();
  sources[0].send('app', ready);
  await turn();
  assert.deepEqual(now().kept.graphOpen, ['keep']);
  assert.equal(now().graphError, '');
});

// The conversation of an exploration, as the server gives it: where it arrived, and a page of it.
const talk = (next: number, waiting: string[] = []) => ({ token: 't', next, waiting });
const secret = { n: 1, at: '', from: 'explorer', kind: 'ask', text: 'Valore?', id: 't-1', state: 'waiting', ask: { kind: 'secret', question: 'Valore?' } };

test('the conversation goes with the run it is of: a file opened after it shows none, even with a reading still to come', async () => {
  const said = (n: number) => ({ n, at: '', from: 'explorer', kind: 'update', text: `Passo ${n}` });
  const file = { ...ready, context: { ...context, opened_file: 'sent.daodan', run_id: 'file-1' }, run: null, dialogue: null };
  let late: (page: unknown) => void = () => undefined;
  const { model, sources, now } = setup({ '/api/app/dialogue': call => (call.query.get('after') === '0'
    ? { token: 't', next: 2, messages: [said(1)], asks: [] } : new Promise(resolve => { late = resolve; })) });
  const texts = () => now().dialogue.messages.map(message => message.text);
  model.start();
  sources[0].send('app', { ...ready, dialogue: talk(2) });
  await turn();
  assert.deepEqual(texts(), ['Passo 1']);
  sources[0].send('app', file);
  assert.deepEqual(texts(), []);
  sources[0].send('app', { ...ready, dialogue: talk(2) });  // back on the project: read again, from the start
  await turn();
  assert.deepEqual(texts(), ['Passo 1']);
  sources[0].send('app', { ...ready, dialogue: talk(3) });  // more of it is being read as the file opens
  await turn();
  sources[0].send('app', file);
  late({ token: 't', next: 3, messages: [said(2)], asks: [] });
  await turn();
  assert.deepEqual(texts(), []);
});

test('a page of the conversation that arrives late is not taken for the one of the project that took its place', async () => {
  const said = (text: string) => ({ n: 1, at: '', from: 'explorer', kind: 'update', text });
  const pages: ((page: unknown) => void)[] = [];
  const { model, sources, now } = setup({ '/api/app/dialogue': () => new Promise(resolve => { pages.push(resolve); }) });
  const texts = () => now().dialogue.messages.map(message => message.text);
  model.start();
  sources[0].send('app', { ...ready, dialogue: talk(2) });  // the reading of this conversation starts from 0 and is still to come
  await turn();
  sources[0].send('app', { ...ready, context: { ...context, run_id: 'r2' }, dialogue: { token: 'u', next: 2, waiting: [] } });  // another project, read from 0 too
  pages[0]({ token: 't', next: 2, messages: [said('Password per entrare in shop')], asks: [] });
  await turn();
  assert.deepEqual(texts(), []);
  pages[1]({ token: 'u', next: 2, messages: [said('Passo di altro')], asks: [] });
  await turn();
  assert.deepEqual(texts(), ['Passo di altro']);
});

test('of a file that a password protects, nothing that names its things is written in the storage of the browser', () => {
  const looked = { graphRoot: 'module:billing', graphSearch: 'billing', graphOpen: ['module:billing'], graphAround: ['module:billing'], graphProfile: 'prod-eu',
    treeSelected: 'billing', treeOpen: { billing: true }, chosen: { find_entry_points: { path: 'billing' } }, codeFile: 'billing/pay.ts', codeLine: 7,
    requestsClosed: ['answers [["billing.example","always","ada@pc-of-ada"]]'] };
  for (const locked of [true, false]) {
    const { model, sources, now, keptNow } = setup();
    model.start();
    sources[0].send('app', { ...none, context: { ...context, opened_file: 'sent.daodan', run_id: 'file-1', protected: locked } });
    model.keep(looked);
    model.navigate('graph');  // what says nothing of the file is kept as before
    assert.deepEqual([now().kept.graphRoot, now().kept.codeLine, keptNow().screen, keptNow().runId], ['module:billing', 7, 'graph', 'file-1']);
    // A search on the stored text, which has no grammar to read here: every name above holds one of these words.
    assert.equal(/billing|prod-eu|ada|"codeLine":7/.test(JSON.stringify(keptNow())), !locked);
    // Once another project, or none, is in view the storage is written as of any project: nothing of the protected file is
    // left to write. What asked in a file without a password is kept, as it is for any project.
    for (const next of [{ ...context, run_id: 'own-1' }, null]) {
      model.keep(looked);
      sources[0].send('app', { ...none, context: { ...context, opened_file: 'sent.daodan', run_id: 'file-1', protected: locked } });
      sources[0].send('app', { ...none, context: next });
      assert.equal(/billing|prod-eu|ada|"codeLine":7/.test(JSON.stringify(keptNow())), !locked, String(next?.run_id));
      assert.equal(/prod-eu|"codeLine":7/.test(JSON.stringify(keptNow())), false);
    }
  }
});

test('a second Enter on a secret sends nothing until the conversation has been read again', async () => {
  const state = (waiting: string[]) => ({ ...ready, dialogue: talk(2, waiting) });
  let read: (page: unknown) => void = () => undefined;
  const { model, sources, now, asked } = setup({ '/api/app/dialogue': call => (call.init?.method === 'POST' ? state([])
    : call.query.get('after') === '0' ? { token: 't', next: 2, messages: [secret], asks: [{ id: 't-1', state: 'waiting' }] } : new Promise(resolve => { read = resolve; })) });
  const sent = () => asked('/api/app/dialogue').filter(call => call.init?.method === 'POST').length;
  model.start();
  sources[0].send('app', state(['t-1']));
  await turn();
  const first = model.tellExplorer({ ask: 't-1', value: 'v' });
  await turn();  // the server has answered, and the conversation is being read
  assert.deepEqual([await Promise.race([model.tellExplorer({ ask: 't-1', value: 'v' }), turn()]), sent(), now().dialogueBusy], [false, 1, 't-1']);
  read({ token: 't', next: 2, messages: [], asks: [{ id: 't-1', state: 'answered', answer: '••••' }] });
  assert.equal(await first, true);
  assert.deepEqual([now().dialogueBusy, now().dialogue.messages.map(message => message.state)], ['', ['answered']]);
});

test('while a secret is asked, what is written in the field of the chat is not sent: it would stay readable', async () => {
  let waits = true;
  const state = () => ({ ...ready, dialogue: talk(2, waits ? ['t-1'] : []) });
  const { model, sources, asked, said } = setup({ '/api/app/dialogue': call => (call.init?.method === 'POST' ? state()
    : { token: 't', next: 2, messages: [secret], asks: [{ id: 't-1', state: waits ? 'waiting' : 'answered' }] }) });
  const sent = () => asked('/api/app/dialogue').filter(call => call.init?.method === 'POST').map(call => call.body);
  model.start();
  sources[0].send('app', state());
  await turn();
  assert.equal(await model.tellExplorer({ say: 'scritto nel campo sbagliato' }), false);
  assert.deepEqual([sent(), said().at(-1)], [[], 'Scrivi il valore nel campo che lo nasconde: qui resterebbe leggibile.']);
  waits = false;
  sources[0].send('app', state());
  await turn();
  assert.equal(await model.tellExplorer({ say: 'Prova Report' }), true);  // an indication, once nothing hidden is asked
  assert.deepEqual(sent(), [{ say: 'Prova Report' }]);
});

test('«Più tardi» lasts for this run of the server: the page loaded again does not ask by itself, and what needs the vault still asks', async () => {
  const locked = { ...none, vault: vaultIn('locked') }, session = shelf(), sameWindow = { session: () => session };
  const first = setup({}, undefined, sameWindow);
  first.model.start();
  first.sources[0].send('app', locked);
  assert.equal(first.now().vaultView, 'locked');
  first.model.hideVault();
  const again = setup({}, undefined, sameWindow);  // back from the map, or the page read again
  again.model.start();
  again.sources[0].send('app', locked);
  assert.equal(again.now().vaultView, null);
  again.model.showVault();  // the palette
  assert.equal(again.now().vaultView, 'locked');
  const kept = again.model.setStartFile('web', '/keys/public.pem', new File(['x'], 'k.pem'));  // what needs the vault
  assert.equal(again.now().vaultView, 'locked');
  again.model.hideVault();
  assert.equal(await kept, false);
  const restarted = setup({}, undefined, { ...sameWindow, token: 'segreto'.toUpperCase() });  // another run of the server
  restarted.model.start();
  restarted.sources[0].send('app', locked);
  assert.equal(restarted.now().vaultView, 'locked');
  // A window that closes because the vault opened puts nothing off.
  const other = shelf(), otherWindow = { session: () => other };
  const opened = setup({ '/api/app/vault': () => ({ ...none, vault: vaultIn('open') }) }, undefined, otherWindow);
  opened.model.start();
  opened.sources[0].send('app', locked);
  await opened.model.openVault('una password lunga');
  assert.deepEqual([opened.now().vaultView, opened.now().server?.vault?.state], [null, 'open']);
  const shutAgain = setup({}, undefined, otherWindow);
  shutAgain.model.start();
  shutAgain.sources[0].send('app', locked);
  assert.equal(shutAgain.now().vaultView, 'locked');
});

test('the Linux machine is read while its page is in view, its container’s lines with it, and an old answer changes nothing', async () => {
  let state = 'off', answer: ((found: object) => void) | null = null, held = false, stuck = true;
  const { model, now, asked, said } = setup({
    '/api/app/machine': () => (held ? new Promise(resolve => { answer = resolve; }) : { state, analysis: false }),
    '/api/app/machine/log': ({ query }) => ({ state: 'shown', text: query.get('name') }),
    '/api/app/machine/start': () => { state = 'on'; return { state, analysis: false }; },
    '/api/app/machine/stop': () => (stuck ? fails(400, 'could not stop pid 7') : { state: 'off', analysis: false }),
  });
  model.start();
  const leave = model.watchMachine();
  await turn();
  assert.equal(now().machine?.state, 'off');
  leave();  // the page is no longer in view: no question goes on by itself
  held = true;
  const again = model.watchMachine();
  await turn();
  await model.turnMachine(true);
  assert.deepEqual([now().machine?.state, now().machineTurning], ['on', '']);
  answer!({ state: 'off', analysis: false });  // asked before it was turned on
  await turn();
  assert.equal(now().machine?.state, 'on');
  again();
  const shut = model.showMachineLog('daodan-0123456789ab');
  await turn();
  assert.deepEqual(now().machineLog, { name: 'daodan-0123456789ab', found: { state: 'shown', text: 'daodan-0123456789ab' }, error: '' });
  shut();
  assert.equal(now().machineLog, null);
  await model.turnMachine(false);  // refused: said, and the machine stays as it was
  assert.deepEqual([now().machine?.state, now().machineTurning, said()], ['on', '', ['could not stop pid 7']]);
  stuck = false;
  await model.turnMachine(false);
  assert.deepEqual([now().machine?.state, asked('/api/app/machine').length], ['off', 2]);
});

test('the page of the machine and a step that runs follow it with one loop of questions, until the last one leaves', async () => {
  let stuck = false;
  const { model, now, asked } = setup({ '/api/app/machine': () => (stuck ? fails(400, 'down') : { state: 'on', quiet: 0, analysis: true }) });
  model.start();
  const reads = () => asked('/api/app/machine').length;
  const page = model.watchMachine(), step = model.watchMachine();
  await turn();
  assert.deepEqual([reads(), now().machineFresh], [1, true]);  // two watch it, one asks
  page();
  page();  // left twice: counted once
  assert.equal(now().machineFresh, true);
  step();
  assert.deepEqual([now().machine?.state, now().machineFresh], ['on', false]);  // what is left there is not of now
  const before = reads();
  await turn();
  assert.equal(reads(), before);  // nobody watches: no question goes on by itself
  const again = model.watchMachine();
  await turn();
  assert.deepEqual([reads(), now().machineFresh], [before + 1, true]);
  again();
  stuck = true;
  const last = model.watchMachine();
  await turn();
  assert.deepEqual([now().machine?.state, now().machineError, now().machineFresh], ['on', 'down', false]);  // it does not answer: the last figures are not of now
  last();
});
