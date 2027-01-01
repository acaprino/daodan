import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import {
  argvOf, commandFacts, commandList, confirmBody, confirmedWords, draftErrors, draftOf, ENV_NONE, ENV_USER, envNameError, foreseeBody,
  envOptionLabel, gradeOf, isReady, KINDS, lineOf, memoryField, NONE, offerNote, pickedCount, removeBody,
  removedWords, resolveSlotEnv, runAsk, runBody, runOff, runWords, setBody, setWords, sourceOf, titleOf, unsentOf, withMemory, workOf,
} from '../app/commands.ts';
import type { EnvDraft, Unsent } from '../app/commands.ts';
import { startsLine } from '../app/readiness.ts';
import type { Alternative, AppState, Command, Plan, ReadinessReason, SlotVariables } from '../app/server.ts';

// The plan as the server gives it, with the alternatives of its `observe` and `explore` actions (`plan._alternatives`).
const PLAN: Plan = JSON.parse(readFileSync(new URL('./plan.json', import.meta.url), 'utf8'));

// The commands as the state has them (`commands.listed`): the person's start, the assistant's tests, and a start it proposed and the
// person confirmed; each with its author and instant.
const AT = '2026-11-28T10:00:00+00:00';
const start: Command = { kind: 'starts', root: 'web', argv: ['npm', 'run', 'dev'], by: 'user', grade: 'confermato', author: 'ada', stated_at: AT, port: 5173 };
const tests: Command = { kind: 'tests', root: '.', argv: ['pytest', '-p', 'xdist', '-p', 'no:cacheprovider'], by: 'assistant', grade: 'proposto', author: 'ada', stated_at: AT, runner: 'pytest' };
const confirmed: Command = { kind: 'builds', root: 'web', argv: ['npm', 'run', 'build'], by: 'user', grade: 'confermato', author: 'ada', stated_at: AT, proposed_by: 'assistant', surface: 'webview' };

test('a command says what it does, where, its words and who stated it', () => {
  assert.deepEqual(KINDS.map(kind => kind.value), ['starts', 'tests', 'builds']);
  assert.deepEqual([titleOf(start), titleOf(tests), titleOf(confirmed)],
    ['Avvio dell’app in web', 'Esecuzione dei test nella radice del progetto', 'Build in web']);
  assert.equal(lineOf(tests), 'pytest -p xdist -p no:cacheprovider');
  assert.deepEqual([gradeOf(start), gradeOf(tests), gradeOf(confirmed)], [
    { badge: 'Confermato', tone: 'success', who: 'Impostato da te' },
    { badge: 'Proposto', tone: 'warning', who: 'Proposto dall’assistente: aspetta la tua conferma' },
    { badge: 'Confermato', tone: 'success', who: 'Proposto dall’assistente, confermato da te' },
  ]);
  assert.deepEqual(commandFacts(start).filter(Boolean).map(fact => fact!.name), ['Comando', 'Chi', 'Porta']);
  assert.deepEqual(commandFacts(tests).filter(Boolean).map(fact => [fact!.name, fact!.value]),
    [['Comando', 'pytest -p xdist -p no:cacheprovider'], ['Chi', 'Proposto dall’assistente: aspetta la tua conferma'], ['Runner', 'pytest']]);
  assert.deepEqual(commandFacts(confirmed).filter(Boolean).map(fact => fact!.name), ['Comando', 'Chi', 'Superficie']);
  // One of another author (a project file received from someone) is proposed, with its author, until the person confirms it.
  assert.deepEqual(gradeOf({ ...start, grade: 'proposto', author: 'bob' }),
    { badge: 'Proposto', tone: 'warning', who: 'Impostato da bob: aspetta la tua conferma' });
});

test('the form opens on the command kept for its kind and folder, one word a line, else empty', () => {
  const kept = [start, tests, confirmed];
  assert.deepEqual(draftOf('starts', 'web', kept), { kind: 'starts', root: 'web', words: 'npm\nrun\ndev', port: '5173' });
  assert.deepEqual(draftOf('tests', '.', kept), { kind: 'tests', root: '.', words: 'pytest\n-p\nxdist\n-p\nno:cacheprovider', port: '' });
  assert.deepEqual(draftOf('starts', 'api', kept), { kind: 'starts', root: 'api', words: '', port: '' });
  assert.deepEqual(draftOf('builds', '.'), { kind: 'builds', root: '.', words: '', port: '' });
});

test('the words are the lines as written: none is split, none dropped for being there twice', () => {
  assert.deepEqual(argvOf('npm\nrun\ndev'), ['npm', 'run', 'dev']);
  assert.deepEqual(argvOf('  go \r\n\ntest\n./...\n-run\nTest Login\n'), ['go', 'test', './...', '-run', 'Test Login']);
  assert.deepEqual(argvOf('-p\n-p\n-P'), ['-p', '-p', '-P']);
  assert.deepEqual(argvOf(' \n\n'), []);
});

test('the form is sent once it has a folder, a word, and a port from 1 to 65535 where it is given', () => {
  const draft = { kind: 'starts' as const, root: 'web', words: 'npm\nrun\ndev', port: '' };
  assert.deepEqual([draftErrors(draft), isReady(draft)], [{}, true]);
  assert.deepEqual(draftErrors({ ...draft, root: ' ', words: '\n', port: '0' }), {
    root: 'Scrivi la cartella: «.» è la radice del progetto.', words: 'Scrivi almeno una parola del comando.', port: 'La porta è un numero da 1 a 65535.' });
  for (const port of ['65536', '80.5', '1e3', '0x50', '-1', 'ottanta']) assert.equal(draftErrors({ ...draft, port }).port, 'La porta è un numero da 1 a 65535.', port);
  for (const port of ['1', ' 8080 ', '65535']) assert.equal(isReady({ ...draft, port }), true, port);
  assert.equal(isReady({ ...draft, kind: 'tests', port: '0' }), true);  // a port is a start's: the form shows it there alone
});

test('the person\'s command is sent as its words, its port as a number, with the surface of the one it replaces', () => {
  const draft = { kind: 'starts' as const, root: ' web ', words: 'npm\nrun\ndev', port: ' 3000 ' };
  assert.deepEqual(setBody(draft), { action: 'set', command: { kind: 'starts', root: 'web', argv: ['npm', 'run', 'dev'], port: 3000 } });
  assert.deepEqual(setBody({ ...draft, port: '' }).command, { kind: 'starts', root: 'web', argv: ['npm', 'run', 'dev'] });
  const build = { kind: 'builds' as const, root: 'web', words: 'pnpm\nbuild', port: '3000' };
  assert.deepEqual(setBody(build, [start, confirmed]).command, { kind: 'builds', root: 'web', argv: ['pnpm', 'build'], surface: 'webview' });
  const testing = { kind: 'tests' as const, root: '.', words: 'pytest', port: '' };
  assert.deepEqual(setBody(testing, [{ ...tests, surface: 'web' }]).command, { kind: 'tests', root: '.', argv: ['pytest'] });
  assert.equal(setWords(draft), 'Comando impostato: Avvio dell’app in web. Entra nell’elenco dei comandi da eseguire: gira quando lo avvii, nel container.');
});

test('a kept command is confirmed or removed by its kind, its folder and its runner where it has one', () => {
  assert.deepEqual(confirmBody(tests), { action: 'confirm', kind: 'tests', root: '.', runner: 'pytest' });
  assert.deepEqual(removeBody(start), { action: 'remove', kind: 'starts', root: 'web' });
  assert.notEqual(workOf('confirm', tests), workOf('remove', tests));
  assert.notEqual(workOf('remove', tests), workOf('remove', { ...tests, runner: 'jest' }));
  assert.equal(confirmedWords(tests), 'Comando confermato: Esecuzione dei test nella radice del progetto.');
  assert.equal(removedWords(start), 'Comando tolto: Avvio dell’app in web.');
});

test('one CI step offers both variants and submits only the selected arguments', () => {
  const action = PLAN.actions.find(one => one.kind === 'observe')!;
  const variants = [['cargo', 'test', '--all-features'], ['cargo', 'test', '--no-default-features']];
  const alternatives = variants.map((argv, i) => ({
    kind: 'tests' as const, root: 'cart', runner: 'cargo test', source: 'ci' as const,
    declared_in: 'ci.yml#jobs.test.steps.2', argv, unit: null, preselected: i === 0, chosen: false,
  }));
  const plan = { ...PLAN, actions: [{ ...action, alternatives }] };
  const [slot] = commandList(plan)[0].slots;
  assert.equal(slot.choices.length, 2);
  const picked = commandList(plan, { [slot.key]: slot.choices[1].value });
  assert.deepEqual(runBody(picked).choices.map(one => one.argv), [variants[1]]);
});

test('independent declarations in the same folder and runner are both visible and approved', () => {
  const action = PLAN.actions.find(one => one.kind === 'observe')!;
  const paths = ['package.json#scripts.test', 'package.json#scripts.frontend:test'];
  const alternatives = paths.map((declared_in, i) => ({
    kind: 'tests' as const, root: '.', runner: 'jest', source: 'project' as const, declared_in,
    argv: null, unit: null, preselected: true, chosen: false, ...(i ? { suite: declared_in } : {}),
  }));
  const groups = commandList({ ...PLAN, actions: [{ ...action, alternatives }] });
  assert.equal(pickedCount(groups), 2);
  assert.deepEqual(runBody(groups).choices.map(one => one.declared_in), paths);
});

test('the commands found are grouped by the module that holds their folder, one slot per runner and folder, a folder with none alone', () => {
  const groups = commandList(PLAN);
  assert.deepEqual(groups.map(group => [group.key, group.title]), [['unit:pip:api', 'api'], ['root:.', 'Radice del progetto'], ['unit:npm:web', 'web']]);
  assert.equal(pickedCount(groups), 3);
  const [api, root, web] = groups.map(group => group.slots);
  assert.deepEqual([api, root, web].map(slots => slots.map(slot => [slot.title, slot.kind, slot.root, slot.runner])), [
    [['Esecuzione dei test in api: pytest', 'tests', 'api', 'pytest']],
    [['Esecuzione dei test nella radice del progetto: pytest', 'tests', '.', 'pytest']],
    [['Avvio dell’app in web', 'starts', 'web', null]]]);
  // Each command with its words and where it comes from,; the one it arrives with is picked, never the proposal.
  assert.deepEqual(api[0].choices.map(choice => [choice.label, choice.about]), [['pytest -q', 'CI: .github/workflows/ci.yml'],
    ['pytest -x', 'Proposto dall’assistente'], ['pytest', 'Convenzione dello strumento']]);
  assert.equal(api[0].choices.find(choice => choice.value === api[0].pick)?.alternative?.source, 'ci');
  // A start the project declares without words is said by its script and its file.
  assert.deepEqual(web[0].choices.map(choice => [choice.label, choice.about]), [['start', 'File del progetto: web/package.json#scripts.start · porta 3000'],
    ['dev', 'File del progetto: web/package.json#scripts.dev']]);
  assert.equal(web[0].choices.find(choice => choice.value === web[0].pick)?.alternative?.mode, 'start');
  assert.deepEqual([sourceOf({ source: 'user', declared_in: null }), commandList(null), commandList(undefined)], ['Tuo', [], []]);
  // One of another author, from a project file received from someone, names its author until the person confirms it.
  assert.equal(sourceOf({ source: 'user', declared_in: 'project.daodan', grade: 'proposto', author: 'bob' }), 'Di bob: project.daodan');
  assert.equal(sourceOf({ source: 'user', declared_in: 'project.daodan', grade: 'confermato', author: 'ada' }), 'Tuo: project.daodan');
});

test('a slot shows the person\'s pick, else the command they chose, else the one it arrives with, else none', () => {
  const chose = (source: string) => ({ ...PLAN, actions: PLAN.actions.map(action => ({ ...action, alternatives: action.alternatives?.map(one =>
    ({ ...one, chosen: one.root === 'api' && one.source === source })) })) });
  const pickOf = (groups: ReturnType<typeof commandList>, at: number) => {
    const slot = groups[at].slots[0];
    return slot.choices.find(choice => choice.value === slot.pick)?.alternative?.source ?? slot.pick;
  };
  assert.equal(pickOf(commandList(chose('convention')), 0), 'convention');
  const [api] = commandList(PLAN);
  const assistant = api.slots[0].choices[1].value;
  assert.equal(pickOf(commandList(chose('convention'), { [api.slots[0].key]: assistant }), 0), 'assistant');
  const none = commandList(PLAN, { [api.slots[0].key]: NONE });
  assert.deepEqual([pickOf(none, 0), pickedCount(none)], ['ci', 3]);
  assert.equal(pickOf(commandList(PLAN, { [api.slots[0].key]: 'a command no longer offered' }), 0), 'ci');
  // A slot with no command preselected, as one only the assistant proposes, arrives with none.
  const proposed = { ...PLAN, actions: PLAN.actions.map(action => ({ ...action, alternatives: action.alternatives?.filter(one => one.root === 'api')
    .map(one => ({ ...one, preselected: false })) })) };
  assert.equal(commandList(proposed)[0].slots[0].pick, NONE);
  assert.deepEqual(runBody(commandList(proposed)), { enabled: true, choices: [] });
});

test('a fresh Yes includes slots previously left empty', () => {
  const stored = { ...PLAN, actions: PLAN.actions.map(action => action.kind === 'observe'
    ? { ...action, none_chosen: [{ kind: 'tests' as const, root: 'api', runner: 'pytest' }] } : action) };
  const [api, root] = commandList(stored);
  assert.deepEqual([api.slots[0].pick, pickedCount([api])], [api.slots[0].choices[0].value, 1]);
  assert.equal(root.slots[0].choices.find(choice => choice.value === root.slots[0].pick)?.alternative?.source, 'convention');
  const ci = api.slots[0].choices[0].value;
  assert.equal(commandList(stored, { [api.slots[0].key]: ci })[0].slots[0].pick, ci);
});

test('Yes requests all eligible commands and keeps the selected alternative', () => {
  const groups = commandList(PLAN);
  const picked = commandList(PLAN, { [groups[1].slots[0].key]: NONE, [groups[2].slots[0].key]: groups[2].slots[0].choices[1].value });
  assert.deepEqual(runBody(picked), { enabled: true, choices: [
    { kind: 'tests', root: 'api', runner: 'pytest', source: 'ci', declared_in: '.github/workflows/ci.yml', argv: ['pytest', '-q'] },
    { kind: 'tests', root: '.', runner: 'pytest', source: 'convention', declared_in: null, argv: ['pytest'] },
    { kind: 'starts', root: 'web', runner: null, source: 'project', declared_in: 'web/package.json#scripts.dev', argv: null },
  ] });
  assert.deepEqual([runWords(false), runWords(true)], [
    'Analisi avviata senza esecuzione dinamica.', 'Analisi dinamica avviata nel container, test inclusi.']);
});

test('once the commands ran, the list offers to run them again, with nothing left to skip', () => {
  const after = (state: string, more: object = {}): Plan => ({ ...PLAN,
    steps: PLAN.steps.map(step => (step.id === 'run_and_observe' ? { ...step, state, ...more } as typeof step : step)) });
  for (const plan of [after('done'), after('failed', { cause: 'memoria' }), after('skipped')]) {
    const ask = runAsk(plan, 3);
    assert.deepEqual([ask.run, ask.skip], ['Esegui di nuovo (3)', false]);
    assert.match(ask.text, /già eseguito/);
  }
  // Nothing ran to its end: before the step, with it turned off, where it says why no command started, and stopped with the machine.
  for (const plan of [PLAN, null, after('skipped', { requested: false }), after('skipped', { cause: 'nessun comando scelto' }),
    after('failed', { cause: 'the analysis was stopped: the person turned the Linux machine off' })])
    assert.deepEqual([runAsk(plan, 3).run, runAsk(plan, 3).skip], ['Sì, esegui tutto (3)', true]);
});

test('the buttons wait for the analysis and for a list that follows a command', () => {
  const state = (more: object) => ({ run: { plan: { ...PLAN, steps: PLAN.steps.map(step => ({ ...step, state: 'done' as const })) } }, ...more }) as AppState;
  assert.equal(runOff(state({})), '');
  assert.equal(runOff({ run: { plan: PLAN } }), 'L’analisi è in corso: i comandi si avviano quando finisce.');
  assert.equal(runOff(state({ mapped: { state: 'running' } })), 'L’analisi è in corso: i comandi si avviano quando finisce.');
  assert.equal(runOff(state({ offer: { state: 'running', cause: null } })), 'L’elenco si aggiorna con il comando impostato.');
  assert.deepEqual([offerNote(state({ offer: { state: 'done', cause: null } })), offerNote(null)], [null, null]);
  assert.deepEqual(offerNote(state({ offer: { state: 'failed', cause: 'disco pieno' } })),
    { tone: 'warning', title: 'L’elenco non ha seguito il comando impostato.', text: 'disco pieno' });
  assert.equal(offerNote(state({ offer: { state: 'skipped', cause: 'a JSON snapshot plans none' } }))?.tone, 'info');
});

test('command variables show every found source, hide tracked .env values, switch whole profiles and keep custom values out of choices', () => {
  const bundle: SlotVariables = {
    kind: 'starts', root: '.', runner: null, profiles: ['ci', 'example'], default_profile: 'ci', profile: 'ci',
    items: [
      {
        name: 'DATABASE_URL', preselected: 'ci:ci.yml#jobs.test', chosen: 'ci:ci.yml#jobs.test',
        options: [
          { id: 'ci:ci.yml#jobs.test', kind: 'ci', source: 'ci.yml#jobs.test', value: 'postgres://localhost:5432/app', hidden: false, other_folder: false },
          { id: 'example:.env.example', kind: 'example', source: '.env.example', value: 'postgres://placeholder/db', hidden: false, other_folder: false },
          { id: 'ci:ci.yml#jobs.backend.steps.3', kind: 'ci', source: 'ci.yml#jobs.backend.steps.3', value: 'postgres://localhost:5432/be', hidden: false, other_folder: true, folder: 'backend', step_name: 'Backend tests' },
        ],
      },
      {
        name: 'API_SECRET', preselected: null, chosen: null,
        options: [
          { id: 'dotenv:.env', kind: 'dotenv', source: '.env', value: null, hidden: true, other_folder: false },
        ],
      },
    ],
    ci_steps: [
      { declared_in: 'ci.yml#jobs.backend.steps.2', name: 'Seed backend', cwd: 'backend', folder: 'backend', other_folder: true, preselected: false, chosen: false },
    ],
  };
  assert.match(envOptionLabel(bundle.items[0].options[0]), /^CI \(ci\.yml#jobs\.test\): postgres:\/\/localhost:5432\/app$/);
  assert.match(envOptionLabel(bundle.items[0].options[2]), /^CI \(backend\) \(Backend tests · ci\.yml#jobs\.backend\.steps\.3\):/);
  assert.equal(envOptionLabel(bundle.items[1].options[0]), 'File .env: valore nascosto');
  const optional = { ...bundle.items[0].options[0], id: 'ci-job:ci.yml#jobs.extra', source: 'ci.yml#jobs.extra',
    kind: 'ci-job' as const, value: null, hidden: true };
  const unbound = { ...bundle, items: [{ name: 'PROFILE', preselected: null, chosen: null, options: [optional] }] };
  assert.match(envOptionLabel(optional), /ci\.yml#jobs\.extra.*valore nascosto/);
  assert.equal(resolveSlotEnv(unbound, { profile: 'ci', vars: {} })!.items[0].pick, ENV_NONE);
  assert.equal(resolveSlotEnv(unbound, { profile: 'ci', vars: { PROFILE: optional.id } })!.items[0].pick, optional.id);

  // Default arrives on CI; switching profile to `example` moves DATABASE_URL to `.env.example` at once.
  const onCi = resolveSlotEnv(bundle, undefined)!;
  assert.equal(onCi.items.find(i => i.name === 'DATABASE_URL')?.pick, 'ci:ci.yml#jobs.test');
  assert.equal(onCi.items.find(i => i.name === 'API_SECRET')?.pick, ENV_NONE);
  assert.equal(onCi.ciSteps[0].active, false);

  const onExample = resolveSlotEnv(bundle, { profile: 'example', vars: {} })!;
  assert.equal(onExample.profile, 'example');
  assert.equal(onExample.items.find(i => i.name === 'DATABASE_URL')?.pick, 'example:.env.example');

  // Per-variable override, user custom secret and toggling an other-folder CI pre-step.
  const groups = commandList(PLAN, {}, {
    [commandList(PLAN)[2].slots[0].key]: {
      profile: 'example',
      vars: { DATABASE_URL: ENV_USER },
      customValues: { DATABASE_URL: 'super-secret-dsn' },
      added: ['EXTRA_TOKEN'],
      ciSteps: {},
    },
  });
  const webSlot = groups[2].slots[0];
  assert.equal(webSlot.variables?.items.find(i => i.name === 'DATABASE_URL')?.pick, ENV_USER);
  assert.equal(webSlot.variables?.items.find(i => i.name === 'EXTRA_TOKEN')?.pick, ENV_USER);
  const body = runBody(groups, {
    [webSlot.key]: {
      profile: 'example',
      vars: { DATABASE_URL: ENV_USER, EXTRA_TOKEN: ENV_USER },
      customValues: { DATABASE_URL: 'super-secret-dsn', EXTRA_TOKEN: 'tok-999' },
      added: ['EXTRA_TOKEN'],
    },
  });
  const webChoice = body.choices.find(c => c.root === 'web') as Record<string, unknown>;
  // Choices (stored in .daodan) carry ONLY source ids (`user`), NEVER secret strings.
  assert.deepEqual(webChoice.env, { DATABASE_URL: ENV_USER, EXTRA_TOKEN: ENV_USER });
  assert.equal(webChoice.env_profile, 'example');
  assert.ok(!JSON.stringify(body.choices).includes('super-secret-dsn'));
  assert.ok(!JSON.stringify(body.choices).includes('tok-999'));
  assert.deepEqual(body.env_values, [
    { kind: 'starts', root: 'web', runner: null, values: { DATABASE_URL: 'super-secret-dsn', EXTRA_TOKEN: 'tok-999' } },
  ]);
  assert.equal(envNameError(''), 'Scrivi il nome della variabile.');
  assert.equal(envNameError('1BAD'), 'Usa lettere, cifre e underscore, iniziando con una lettera o underscore.');
  assert.equal(envNameError('MY_VAR_1'), '');
});

test('the memory of the project\'s containers: the field shows what is kept, and the button sends only what the person typed', () => {
  const plan = (kept: number | null): Plan => ({ ...PLAN, policy: { ...PLAN.policy, memory_gb: { kept, default: 4 } } });
  // Nothing typed: the kept value in view, nothing sent, so the server keeps what it has.
  assert.deepEqual(memoryField(plan(null), null), { value: '', fallback: 4, error: '' });
  assert.deepEqual(memoryField(plan(8), null), { value: '8', fallback: 4, error: '' });
  assert.deepEqual(withMemory({ enabled: true }, memoryField(plan(8), null)), { enabled: true });
  // A whole number of GB from 1 is sent as it is, with either button; an emptied field asks for the default again.
  assert.deepEqual(withMemory({ enabled: true }, memoryField(plan(null), ' 16 ')), { enabled: true, memory_gb: 16 });
  assert.deepEqual(withMemory({ choices: [] }, memoryField(plan(8), '')), { choices: [], memory_gb: null });
  // Anything else is said in the field, and has nothing to send.
  for (const wrong of ['0', '-2', '1.5', '8 GB', 'otto']) {
    const field = memoryField(plan(8), wrong);
    assert.deepEqual([field.value, field.error, 'send' in field], [wrong, 'Scrivi un numero intero di GB, da 1 in su.', false]);
  }
  // A server that says no memory (an older one): the runner's 4 GB as the default in view.
  assert.equal(memoryField(PLAN, null).fallback, 4);
  assert.equal(memoryField(null, null).value, '');
});

// One start in its folder, with what the server says it lacks and the variables of the folder.
const lacking = (reasons: ReadinessReason[], more: Partial<Alternative> = {}, items: SlotVariables['items'] = []): Plan => ({
  ...PLAN,
  actions: [{ ...PLAN.actions.find(action => action.kind === 'explore')!, variables: [
    { kind: 'starts', root: 'web', runner: null, profiles: ['ci', 'example', 'kubernetes'], default_profile: null, profile: null, items, ci_steps: [] },
  ], alternatives: [{
    kind: 'starts', root: 'web', source: 'project', declared_in: 'web/Dockerfile', argv: null, mode: 'image', surface: 'web', port: null,
    unit: null, preselected: true, chosen: false,
    readiness: { state: reasons.some(one => one.state === 'incomplete') ? 'incomplete' : reasons.length ? 'to_verify' : 'ready', reasons }, ...more,
  }] }],
});
const doubt = (kind: string, about: string): ReadinessReason => ({ kind, state: 'to_verify', about });
const WEB = commandList(lacking([]))[0].slots[0].key;
const slotOf = (plan: Plan, draft?: EnvDraft, unsent?: Unsent) => commandList(plan, {}, draft ? { [WEB]: draft } : {}, unsent)[0].slots[0];
const typed = (value: string) => ({ pick: slotOf(lacking([])).pick, value });
const sentOf = (plan: Plan, draft?: EnvDraft) => runBody(commandList(plan, {}, draft ? { [WEB]: draft } : {}), draft ? { [WEB]: draft } : {}).choices[0];

test('a start says whether it has all it needs before it is approved, and the starts are counted beside the button', () => {
  const [, , web] = commandList(PLAN);
  assert.deepEqual([web.slots[0].start?.badge, web.slots[0].start?.line, web.slots[0].start?.others], ['Pronto', 'Non risulta che manchi qualcosa.', []]);
  const dev = commandList(PLAN, { [web.slots[0].key]: web.slots[0].choices[1].value })[2].slots[0];  // the state is the picked start's
  assert.deepEqual([dev.start?.badge, dev.start?.line, dev.start?.others], ['Da verificare', 'Può partire. Da chiarire: porta.', []]);
  assert.match(dev.port!.help, /^Il comando non la dichiara\./);
  assert.equal(commandList(PLAN)[0].slots[0].start, null);  // tests have none
  // What a field settles is said beside it, the rest in the list, what stops the start first; the line names only what stops it.
  const stop: ReadinessReason = { kind: 'image_outside_project', state: 'incomplete' };
  const items = [{ name: 'A', preselected: null, chosen: null, options: [] }];
  const all = slotOf(lacking([doubt('variable_not_selected', 'A'), doubt('variable_not_selected', 'GONE'), stop], {}, items));
  assert.deepEqual([all.start?.badge, all.start?.tone, all.start?.line], ['Incompleto', 'danger', 'Così non parte. Da sistemare: ciò che segue.']);
  assert.match(all.start!.others[0], /fuori dal progetto/);
  assert.match(all.start!.others[1], /GONE.*«Aggiungi variabile»/);  // no field has its name
  assert.match(all.start!.fields.A, /^Nessuna fonte scelta\./);
  // One reason has the words of its cause.
  const words = (reason: Partial<ReadinessReason>) => slotOf(lacking([{ kind: 'companion_unresolved', state: 'to_verify', ...reason }])).start!.others[0];
  assert.match(words({ about: 'ci.yml#jobs.a.steps.1', gap: 'ci_step_not_run' }), /L’avvio prova senza/);
  assert.match(words({ about: 'compose.yml#services.db', gap: 'service_incomplete' }), /parte, ma senza qualcosa/);
  assert.match(words({ about: 'LABEL', kind: 'variable_not_selected', gap: 'chosen_source_gone' }), /La fonte scelta per LABEL non c’è più/);
  assert.match(words({ kind: 'private_settings_unavailable', state: 'incomplete' }), /I test di questa cartella/);
  assert.match(words({ kind: 'private_settings_unavailable', state: 'incomplete', about: null }), /un file scelto da te.*spegni i passi/);
  // A reason the App does not know yet still says something; an opened file, with none, no state.
  assert.deepEqual(slotOf(lacking([doubt('new_kind', 'x')])).start?.others, ['Qualcosa di questo avvio si vede solo dopo che è partito.']);
  assert.equal(slotOf(lacking([], { readiness: undefined })).start, null);
  assert.equal(startsLine([web.slots[0].start, dev.start, dev.start, all.start, null]), 'Avvii: 1 pronto, 2 da verificare, 1 incompleto.');
  assert.equal(startsLine([null]), '');
});

test('the state of what is not sent is the server\'s, of the command in view, and its silence shows none', () => {
  const plan = lacking([doubt('image_port', 'port')]), pick = slotOf(plan).pick;
  const ready = { state: 'ready' as const, reasons: [] };
  assert.equal(slotOf(plan, { port: typed('8080') }).start?.state, 'to_verify');  // not asked yet: nothing is worked out here
  assert.equal(slotOf(plan, { port: typed('8080') }, { [WEB]: { pick, readiness: ready } }).start?.state, 'ready');
  assert.equal(slotOf(plan, { port: typed('8080') }, { [WEB]: { pick, readiness: null } }).start, null);
  assert.equal(slotOf(plan, {}, { [WEB]: { pick: 'another command', readiness: ready } }).start?.state, 'to_verify');
  // What the server is asked: the choices, and the names alone of the values typed.
  const draft: EnvDraft = { added: ['KEY'], customValues: { KEY: 'very-secret' }, vars: { KEY: ENV_USER } };
  const groups = commandList(plan, {}, { [WEB]: draft }), asked = foreseeBody(groups, { [WEB]: draft });
  assert.deepEqual([asked.typed, asked.choices[0].env], [[{ root: 'web', names: ['KEY'] }], { KEY: ENV_USER }]);
  assert.ok(!JSON.stringify(asked).includes('very-secret'));
  // Every start takes the answer, changed or not: the tests of its folder count for it. Its silence is said of each.
  const starts = [{ root: 'web', ...ready }];
  assert.deepEqual(unsentOf(groups, { starts }), { [WEB]: { pick, readiness: starts[0] } });
  assert.deepEqual(unsentOf(commandList(PLAN), null), { [commandList(PLAN)[2].slots[0].key]: { pick: commandList(PLAN)[2].slots[0].pick, readiness: null } });
});

test('the port typed for an image goes with its choice, and the field stays while it is typed', () => {
  const plan = lacking([doubt('image_port', 'port')]);
  assert.match(slotOf(plan).port!.help, /^L’immagine non la dichiara\./);
  assert.ok(!('port' in sentOf(plan)));
  assert.equal(sentOf(plan, { port: typed(' 8080 ') }).port, 8080);
  const wrong = { port: typed('80.5') };
  assert.deepEqual([slotOf(plan, wrong).port?.error, 'port' in sentOf(plan, wrong)], ['La porta è un numero da 1 a 65535.', false]);
  // The one given before stays in the field and is sent again; emptied, it is taken away.
  const given = lacking([], { given_port: 8080 });
  assert.deepEqual([slotOf(given).port?.value, sentOf(given).port, 'port' in sentOf(given, { port: typed('') })], ['8080', 8080, false]);
  // The declared one is shown, not sent; a desktop window needs none.
  assert.deepEqual([slotOf(lacking([], { port: 3000 })).port?.declared, 'port' in sentOf(lacking([], { port: 3000 }))], ['3000', false]);
  const window = lacking([], { surface: 'desktop' });
  assert.deepEqual([slotOf(window).port, slotOf(window, {}, { [WEB]: { pick: slotOf(window).pick, readiness: null } }).port], [null, null]);
  // One typed for another start of the folder is not this one's, however the pick changed.
  const other = { port: { pick: 'another start', value: '4173' } };
  assert.deepEqual([slotOf(plan, other).port?.value, 'port' in sentOf(plan, other)], ['', false]);
});

test('what the Kubernetes manifests give a start is shown with its place, and what they keep is asked of the person', () => {
  const deployed = { port: 8080, declared_in: 'k8s/web.yaml' };
  const start = slotOf(lacking([], { deployed }));
  assert.deepEqual([start.port?.declared, start.port?.help], ['8080', 'Dove risponde l’app nel container. Vuoto: quella di Kubernetes (k8s/web.yaml).']);
  assert.match(start.choices[0].about, /porta 8080/);
  assert.ok(!('port' in sentOf(lacking([], { deployed }))) && !('deployed' in sentOf(lacking([], { deployed }))));
  const option = (value: string) => ({ id: `kubernetes:${value}`, kind: 'kubernetes' as const, source: 'skaffold.yaml (dev)', value, hidden: false, other_folder: false });
  const items = [
    { name: 'LOG', preselected: null, chosen: null, options: [option('info'), option('debug')] },
    { name: 'MODE', preselected: null, chosen: null, options: [option('web')] },
    { name: 'DB_PASSWORD', preselected: null, chosen: null, options: [], manual: 'secret' as const },
  ];
  const plan = lacking([{ ...doubt('variable_not_selected', 'DB_PASSWORD'), gap: 'manual_secret' }, doubt('deployment_file_missing', '/keys/')], { port: 80 }, items);
  const env = slotOf(plan, { profile: 'kubernetes', vars: {} }).variables!;
  assert.deepEqual(env.items.map(({ name, pick }) => [name, pick]), [['DB_PASSWORD', ENV_NONE], ['LOG', ENV_NONE], ['MODE', 'kubernetes:web']]);
  assert.equal(env.items[1].options[0].label, 'Kubernetes (skaffold.yaml (dev)): info');
  const { fields, others, undecided } = slotOf(plan).start!;
  assert.match(fields.DB_PASSWORD, /è un segreto/);
  assert.match(others[0], /dei file in \/keys\/ e non ne dicono il nome/);
  assert.deepEqual(undecided, ['DB_PASSWORD']);
  // One that not every container gets is offered, and no profile picks it.
  const some = lacking([], { port: 80 }, [{ ...items[1], options: [{ ...option('web'), partial: true }] }]);
  assert.equal(slotOf(some, { profile: 'kubernetes', vars: {} }).variables!.items[0].pick, ENV_NONE);
});

test('a file the manifests name has its own field, where the person supplies it, and no words of its own', () => {
  const missing = doubt('deployment_file_missing', '/keys/public.pem');
  const asked = slotOf(lacking([missing], { port: 80, files: [{ path: '/keys/public.pem', saved: false }] }));
  assert.deepEqual([asked.files, asked.start?.others, asked.start?.line],
    [[{ path: '/keys/public.pem', saved: false }], [], 'Può partire. Da chiarire: /keys/public.pem.']);
  // An analysis made before the files had a field still says it.
  const old = slotOf(lacking([missing], { port: 80 }));
  assert.deepEqual([old.files, old.start?.others], [[], ['In Kubernetes l’app trova il file /keys/public.pem, che qui non c’è. L’avvio prova senza.']]);
});

test('the variables shown are those of the start picked, and what was chosen for another one is not sent', () => {
  const option = { id: 'kubernetes:k8s/web.yaml (k8s) web/main', kind: 'kubernetes' as const, source: 'k8s/web.yaml (k8s)', value: 'web', hidden: false, other_folder: false };
  const mode = { name: 'MODE', preselected: option.id, chosen: option.id, options: [option] };
  const secret = { name: 'DB_PASSWORD', preselected: null, chosen: null, options: [], manual: 'secret' as const };
  const plan = lacking([], { port: 80 }), [image] = plan.actions[0].alternatives!;
  const own = { kind: 'starts' as const, root: 'web', runner: null, profiles: ['kubernetes' as const], default_profile: 'kubernetes' as const,
    profile: 'kubernetes' as const, items: [mode, secret], ci_steps: [] };
  const other: Alternative = { ...image, declared_in: 'web/Dockerfile.prod', preselected: false, variables: own,
    readiness: { state: 'to_verify', reasons: [{ ...doubt('variable_not_selected', 'DB_PASSWORD'), gap: 'manual_secret' }] } };
  const both = { ...plan, actions: [{ ...plan.actions[0], alternatives: [image, other] }] };
  const second = commandList(both)[0].slots[0].choices[1].value;
  const at = (pick: string, draft: EnvDraft = {}) => commandList(both, { [WEB]: pick }, { [WEB]: draft })[0].slots[0];
  assert.deepEqual(at(second).variables!.items.map(({ name, pick }) => [name, pick]), [['DB_PASSWORD', ENV_NONE], ['MODE', option.id]]);
  assert.match(at(second).start!.fields.DB_PASSWORD, /è un segreto/);
  const first = commandList(both)[0].slots[0].pick, draft: EnvDraft = { profile: 'kubernetes', vars: { MODE: option.id } };
  assert.deepEqual(at(first, draft).variables!.items, []);
  const taken = { ...both, actions: [{ ...both.actions[0], variables: [{ ...own, profiles: ['ci' as const], profile: 'ci' as const, default_profile: 'ci' as const,
    items: [{ ...mode, preselected: null, chosen: null, options: [] }] }] }] };
  const back = commandList(taken, {}, { [WEB]: draft });
  assert.deepEqual([back[0].slots[0].variables!.profile, back[0].slots[0].variables!.items[0].pick], ['ci', ENV_NONE]);
  assert.ok(!('env' in runBody(back, { [WEB]: draft }).choices[0]));
  // A start its manifests give nothing has no list, and a name without a field still has its words.
  const none = { ...both, actions: [{ ...both.actions[0], alternatives: [image, { ...other, variables: null }] }] };
  const shown = commandList(none, { [WEB]: second })[0].slots[0];
  assert.equal(shown.variables, null);
  assert.match(shown.start!.others[0], /DB_PASSWORD è un segreto/);
});

test('a variable of a start nobody chose is not sent as left out, and «Non impostata» is, also after a reload', () => {
  const file = { id: 'dotenv:.env', kind: 'dotenv' as const, source: '.env', value: null, hidden: true, other_folder: false };
  const items = ['A', 'B'].map(name => ({ name, preselected: null, chosen: null, options: [file] }));
  const plan = lacking([doubt('variable_not_selected', 'A'), doubt('variable_not_selected', 'B')], { port: 80 }, items);
  assert.deepEqual([slotOf(plan).start?.undecided, 'env' in sentOf(plan)], [['A', 'B'], false]);
  assert.deepEqual(sentOf(plan, { vars: { A: file.id } }).env, { A: file.id });
  assert.deepEqual(sentOf(plan, { vars: { A: null, B: ENV_USER }, customValues: { B: 'x' } }).env, { A: null, B: ENV_USER });
  assert.deepEqual(sentOf(lacking([], { port: 80 }, [{ ...items[0], left_out: true }])).env, { A: null });
  // Another profile leaves its names open: the person chose the profile, not to leave them out.
  const switched = sentOf(plan, { profile: 'example', vars: {} });
  assert.deepEqual([switched.env_profile, 'env' in switched], ['example', false]);
  assert.ok(!('env_profile' in sentOf(plan, { vars: { A: file.id } })));  // the default one goes unsaid, unless the person said it
  const said = lacking([], { port: 80 }, [{ ...items[0], preselected: file.id }]);
  Object.assign(said.actions[0].variables![0], { profile: 'ci', default_profile: 'ci', profile_asked: true });
  assert.deepEqual([sentOf(said).env_profile, 'env' in sentOf(said)], ['ci', false]);
});
