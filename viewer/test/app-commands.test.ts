import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import {
  argvOf, commandFacts, commandList, confirmBody, confirmedWords, draftErrors, draftOf, ENV_NONE, ENV_USER, envNameError,
  envOptionLabel, gradeOf, isReady, KINDS, lineOf, memoryField, NONE, offerNote, pickedCount, removeBody,
  removedWords, resolveSlotEnv, runAsk, runBody, runOff, runWords, setBody, setWords, sourceOf, titleOf, withMemory, workOf,
} from '../app/commands.ts';
import type { AppState, Command, Plan, SlotVariables } from '../app/server.ts';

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
  // Nothing ran: before the step, with it turned off, and where it says why no command started.
  for (const plan of [PLAN, null, after('skipped', { requested: false }), after('skipped', { cause: 'nessun comando scelto' })])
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
