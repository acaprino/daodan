import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createModel } from '../app/model.ts';
import {
  analysisNameOf, answerLogRow, answerRow, commandLogRow, answersKey, canReleaseName, confirmAnswersBody, confirmedAnswersWords, editBody, fieldKey, fieldQuery, fieldRow, historyOf, KEEPS, objectQuery, objectRow, openConflicts, pathError,
  confirmable, fieldLabel, provenanceText, recordDraft, recordedText, recordEditBody, recordFacts, recordFields, recordMatches, recordName, recordsQuery,
  recordValue, referenceFacts, referenceSection, releaseBody, revisionRow, sentValue, valueText,
} from '../app/project.ts';
import type { Conflict, ProjectRecord, FieldEntry, NetworkAnswer, ObjectEntry, Project, Revision } from '../app/project.ts';
import { openedRevision } from '../app/snapshot.ts';
import { STORAGE } from '../app/storage.ts';

const revision = (rev: number, more: Partial<Revision> = {}): Revision => ({
  rev, kind: 'analysis', author: 'daodan', created_at: '2026-11-28T09:00:00+00:00', summary: 'analisi', opened: 0, closed: 0, edits: [], ...more,
});
const renamed = revision(2, { kind: 'manual', author: 'ada', summary: 'modifica di /name',
  edits: [{ object_id: 'o1', key: 'component:server', field_path: '/name', action: 'set', base_rev: 1, base: { present: true, value: 'server' }, value: { present: true, value: 'Il server' } }] });
const conflict = (more: Partial<Conflict> = {}): Conflict => ({
  conflict_id: 1, detected_rev: 3, resolved_rev: null, open: true, incoming: { present: true, value: 'kernel' },
  provenance: { analysis: 3, origin: 'declared', producer: 'daodan/visual@1' }, edit_id: 1, object_id: 'o1', key: 'component:server',
  field_path: '/name', base: { present: true, value: 'server' }, value: { present: true, value: 'Il server' }, ...more,
});
const received: NetworkAnswer[] = [{ host: 'git.example.com', answer: 'always', author: 'bob', answered_at: '2026-11-28T09:00:00+00:00' },
  { host: 'bad.example.com', answer: 'block', author: 'bob', answered_at: '2026-11-27T18:30:00+00:00' }];
const project: Project = { head: 3, revisions: [revision(1), renamed, revision(3)], conflicts: [conflict(), conflict({ conflict_id: 2, open: false })],
  answers: received };

test('a revision says who made it, when, and which fields it changed from which revision', () => {
  assert.deepEqual(revisionRow(renamed), {
    name: 'R2 · Modifica a mano · ada', about: '2026-11-28 09:00:00 UTC · modifica di /name · Nome → Il server (da R1)',
  });
  assert.equal(revisionRow(revision(4, { kind: 'resolution', author: 'bob', edits: [{ ...renamed.edits[0], action: 'release' }] })).about,
    '2026-11-28 09:00:00 UTC · analisi · Nome torna all’analisi (da R1)');
  assert.equal(revisionRow(revision(5, { via: 'mcp', initiated_by: 'ada#local' })).about,
    '2026-11-28 09:00:00 UTC · analisi · MCP · Avvio attribuito a ada#local');
  assert.equal(revisionRow(revision(6, { via: 'cli' })).about, '2026-11-28 09:00:00 UTC · analisi · Riga di comando');
});

// R1 the model proposes, R2 Alfio confirms, R3 Mario changes, R4 Alfio confirms: who wrote the value is never replaced.
const step = (rev: number, more: Partial<FieldEntry>): FieldEntry => ({
  rev, kind: 'manual', author: 'alfio', created_at: '2026-12-12T09:00:00+00:00', summary: '', active: true,
  value: { present: true, value: 'Libreria' }, conflicts: [], ...more,
});
const steps: FieldEntry[] = [
  step(1, { kind: 'analysis', author: 'daodan', producer: { origin: 'model', producer: 'runnable', version: '3', model: 'janura' } }),
  step(2, { producer: { origin: 'model', producer: 'runnable', version: '3', model: 'janura' }, confirmed_by: 'alfio', action: 'confirm' }),
  step(3, { author: 'mario', value: { present: true, value: 'Servizio' }, producer: { origin: 'manual', author: 'mario' }, action: 'set' }),
  step(4, { value: { present: true, value: 'Servizio' }, producer: { origin: 'manual', author: 'mario' }, confirmed_by: 'alfio', action: 'confirm' }),
];

test('the history of a field says, revision by revision, the value, who wrote it and who confirmed it', () => {
  assert.deepEqual(steps.map(entry => fieldRow(entry).about.replace('2026-12-12 09:00:00 UTC · ', '')), [
    'valore: Libreria · scritto da: proposta dell’IA · runnable · 3 · janura',
    'valore: Libreria · scritto da: proposta dell’IA · runnable · 3 · janura · confermato da: alfio · valore confermato',
    'valore: Servizio · scritto da: mario · valore scritto a mano',
    'valore: Servizio · scritto da: mario · confermato da: alfio · valore confermato',
  ]);
  assert.equal(fieldRow(steps[2]).name, 'R3 · Modifica a mano · mario');
  assert.equal(fieldRow(step(5, { kind: 'analysis', author: 'daodan', active: false, value: { present: false }, producer: { origin: 'analysis' },
    conflicts: [{ conflict_id: 1, incoming: { present: false }, provenance: { analysis: 5, object: 'removed' }, state: 'opened' }] })).about,
    '2026-12-12 09:00:00 UTC · l’oggetto non c’è · scritto da: analisi · conflitto aperto: in arrivo (assente) (l’analisi non trova più l’oggetto)');
  assert.notEqual(fieldKey(3, 'component:server', 'name'), fieldKey(4, 'component:server', 'name'));
  assert.equal(fieldQuery('component:server', 'name'), '/api/app/project/field?ref=component%3Aserver&field=name');
});

// A card the assistant wrote, whose purpose Alfio confirmed and whose notes Mario wrote by hand.
const card: ProjectRecord = {
  id: 'o9', kind: 'card', key: 'card:s1', provenance: 'model', sources: { payload: { origin: 'model', producer: 'meta_code' } },
  payload: { symbol_id: 's1', symbol: 'run', file: 'src/a.py', notes: 'Nightly', side_effects: ['writes the ledger', 'sends a mail'], purpose: 'Runs the job',
    digests: { body_hash: 'b' } },
  fields: { '/payload/purpose': { origin: 'model', producer: 'meta_code', confirmed_by: 'alfio' }, '/payload/notes': { origin: 'manual', author: 'mario' } },
};
const review: ProjectRecord = {
  id: 'o10', kind: 'entry_review', key: 'entry_review:v2-abc', provenance: 'model', sources: { payload: { origin: 'model', producer: 'trace_decision' } },
  payload: { entry: 'v2-abc', disposition: 'excluded', reason: 'a test helper' }, fields: {},
};
const node: ProjectRecord = {
  id: 'o11', kind: 'map_node', key: 'map_node:n1', provenance: 'model', sources: {}, fields: {},
  payload: { id: 'n1', name: 'Pagamenti', type: 'funzionalità', members: [], present: true, arrows: [{ from: 'a' }] },
};

test('the example registers keep each command, nested source and entry point searchable without a command choice', () => {
  const record = { ...card, kind: 'reference', key: 'reference:commands', payload: { section: 'commands', items: [
    { kind: 'deploys', grade: 'dichiarato', argv: ['npm', 'publish'] }, { kind: 'debug', launcher: { tool: 'IDE' } },
  ] } };
  assert.equal(recordsQuery('reference'), '/api/app/project/records?kind=reference');
  assert.equal(referenceSection(record, 'Comandi').rows.length, 2);
  assert.equal(referenceSection(record, 'ide').rows.length, 1);
  const found = referenceSection(record, 'PUBLISH');
  assert.equal(found.total, 2);
  assert.equal(found.rows.length, 1);
  assert.deepEqual(referenceFacts(found.rows[0]!).at(-1), { name: 'Argomenti', value: 'npm publish' });
  assert.deepEqual(referenceSection({ ...record, payload: { section: 'entry_points', items: { route: [{ at: 'app.py:3' }] } } },
    'app.py').rows, [{ group: 'route', at: 'app.py:3' }]);
  assert.equal(referenceSection({ ...record, payload: { section: 'gaps', items: [] } }, '').total, 0);
});

test('a record says what the assistant wrote, who wrote it and who confirmed or wrote each field, beside it', () => {
  assert.deepEqual([recordName(card), recordName(review), recordName(node)], ['run · src/a.py', 'v2-abc', 'Pagamenti']);
  // the identity, the files and the digests are no fields to read; the labelled fields come in their order
  assert.deepEqual(recordFields(card).map(field => field.name), ['purpose', 'side_effects', 'notes']);
  // a field the kind lets a person write is offered before the record has it, and confirmed only once it has words
  assert.deepEqual(recordFields(card, ['purpose', 'invariants']).map(field => field.name), ['purpose', 'invariants', 'side_effects', 'notes']);
  assert.deepEqual([confirmable(card, 'purpose'), confirmable(card, 'invariants'), confirmable(node, 'arrows'), confirmable(node, 'present')],
    ['', 'Il campo non ha ancora un valore.', 'Si confermano un testo o un elenco di testi.', '']);
  assert.deepEqual(recordFacts(card), [
    { name: 'Scopo', value: 'Runs the job' }, { name: 'Effetti collaterali', value: 'writes the ledger; sends a mail' }, { name: 'Note', value: 'Nightly' },
    { name: 'Scritto da', value: 'proposta dell’IA · meta_code' },
    { name: 'Scopo: confermato da', value: 'alfio' }, { name: 'Note: scritto da', value: 'mario' },
  ]);
  assert.deepEqual(recordFacts({ ...card, updated_at: '2026-12-01T10:00:00Z' })[4],
    { name: 'Scheda aggiornata il', value: '2026-12-01 10:00:00Z' });
  assert.deepEqual(recordFacts(node).slice(0, 5).map(fact => fact.value), ['Pagamenti', 'funzionalità', '(nessuno)', '1 elemento', 'sì']);
  assert.deepEqual([recordValue({ a: 1, b: 2 }), recordValue(false), recordValue('')], ['2 voci', 'no', '(vuoto)']);
  assert.deepEqual(recordFacts(node).at(-1), { name: 'Scritto da', value: 'proposta dell’IA' });
  assert.equal(fieldLabel('/payload/side_effects'), 'Effetti collaterali');
  assert.equal(fieldLabel('/name'), 'Nome');
  assert.equal(recordsQuery('map_flow'), '/api/app/project/records?kind=map_flow');
});

test('a record is found by its key or any of its texts, case aside, and a list is written one item per line', () => {
  assert.deepEqual([card, review, node].filter(record => recordMatches(record, 'LEDGER')).map(record => record.key), ['card:s1']);
  assert.deepEqual([card, review, node].filter(record => recordMatches(record, 'v2-')).map(record => record.key), ['entry_review:v2-abc']);
  assert.equal([card, review, node].filter(record => recordMatches(record, '  ')).length, 3);
  assert.equal(recordDraft(card, 'side_effects'), 'writes the ledger\nsends a mail');
  assert.deepEqual(sentValue(card, 'side_effects', ' writes the ledger \n\n sends a mail\n'), ['writes the ledger', 'sends a mail']);
  assert.deepEqual(sentValue(card, 'invariants', 'one'), ['one']);  // a card's list, also before the card has it
  assert.equal(sentValue(review, 'reason', '  a helper  '), 'a helper');
  assert.deepEqual(recordEditBody(null, 'card:s1', '/payload/notes', 'x'), { ref: 'card:s1', field: '/payload/notes', value: 'x' });
});

test('the history of a node is the revisions that changed it, the newest first; the project has them all', () => {
  assert.deepEqual(historyOf(project, 'component:server').map(item => item.rev), [2]);
  assert.deepEqual(historyOf(project).map(item => item.rev), [3, 2, 1]);
  assert.deepEqual(historyOf(null, 'component:server'), []);
});

test('a conflict shows the two values with where the incoming one comes from, and three ways out', () => {
  assert.deepEqual(openConflicts(project, 'component:server').map(item => item.conflict_id), [1]);
  assert.deepEqual(openConflicts(project, 'component:web'), []);
  assert.deepEqual([valueText(conflict().value), valueText(conflict().incoming), valueText({ present: false }), valueText({ present: true, value: '' })],
    ['Il server', 'kernel', '(assente)', '(vuoto)']);
  assert.equal(provenanceText(conflict().provenance), 'analisi 3 · dichiarato dal progetto · daodan/visual@1');
  assert.equal(provenanceText({ analysis: 4, origin: 'analysis', producer: null, object: 'removed' }), 'l’analisi non trova più l’oggetto');
  assert.deepEqual(KEEPS.map(item => item.keep), ['manual', 'incoming', 'analysis']);
});

test('an edit carries the head it was made on; a path must be written; the state says the file', () => {
  assert.deepEqual(editBody(project, 'component:server', 'name', ' Il server '), { ref: 'component:server', field: 'name', value: 'Il server', base_rev: 3 });
  assert.deepEqual(editBody(null, 'x', 'description', 'd'), { ref: 'x', field: 'description', value: 'd' });
  assert.deepEqual([pathError(' '), pathError('/tmp/a.daodan')], ['Scrivi il percorso del file .daodan.', '']);
  assert.equal(recordedText({ state: 'done', rev: 3 }), 'File di progetto alla revisione 3.');
  assert.equal(recordedText({ state: 'failed', cause: 'disco pieno' }), 'File di progetto non scritto: disco pieno');
  assert.equal(recordedText(undefined), 'Il file di progetto si scrive alla fine dell’analisi.');
});

test('a renamed node derives its original analysis name from base_json across renames and clears it on release', () => {
  assert.equal(analysisNameOf(project, 'component:server', 'Il server'), 'server');
  assert.equal(canReleaseName(project, 'component:server'), true);
  assert.equal(analysisNameOf(project, 'component:web', 'web'), null);
  assert.equal(canReleaseName(project, 'component:web'), false);
  // Chained rename keeps the original analysis name; release clears it.
  const chained: Project = {
    ...project,
    head: 4,
    revisions: [
      ...project.revisions,
      revision(4, { kind: 'manual', author: 'ada', edits: [{ ...renamed.edits[0], base_rev: 3, value: { present: true, value: 'Il backend' } }] }),
    ],
  };
  assert.equal(analysisNameOf(chained, 'component:server', 'Il backend'), 'server');
  const released: Project = {
    ...chained,
    head: 5,
    revisions: [
      ...chained.revisions,
      revision(5, { kind: 'manual', author: 'ada', edits: [{ ...renamed.edits[0], action: 'release', base_rev: 4, value: { present: false } }] }),
    ],
  };
  assert.equal(analysisNameOf(released, 'component:server', 'server', 'server'), null);
  assert.equal(canReleaseName(released, 'component:server', 'server'), false);
  // Falls back to node.analysis_name when history is absent or omits base, unless identical to current name.
  assert.equal(analysisNameOf(null, 'component:server', 'Il backend', 'server'), 'server');
  assert.equal(analysisNameOf(null, 'component:server', 'server', 'server'), null);
  assert.equal(canReleaseName(null, 'component:server', 'server'), false);
  assert.deepEqual(releaseBody(project, 'component:server', 'name'), { ref: 'component:server', field: 'name', base_rev: 3 });
  assert.deepEqual(releaseBody(null, 'component:server', 'name'), { ref: 'component:server', field: 'name' });
});

test('edit reasons are optional for a node and a card, and appear in the field and the object history', () => {
  const summary = 'Nome usato nel manuale';
  assert.deepEqual(editBody(null, 'm', 'name', ' Uno ', '  '), { ref: 'm', field: 'name', value: 'Uno' });
  assert.equal(recordEditBody(null, 'card:s1', '/payload/notes', 'x', '  spiegazione ').summary, 'spiegazione');
  assert.ok(fieldRow({ ...steps[2], summary }).about.includes(summary));
  assert.ok(objectRow({ ...changes[2], summary, edits: [{ field_path: '/name', action: 'set' }] }).about.includes(summary));
  assert.ok(revisionRow({ ...renamed, summary }).about.includes(summary));
});

test('the logs keep removed answers and commands readable apart from pending approvals', () => {
  assert.deepEqual(answerLogRow({ ...received[0], answer: 'forget' }), {
    name: 'git.example.com', about: 'Risposta rimossa · bob · 2026-11-28 09:00:00 UTC',
  });
  assert.deepEqual(answerLogRow({ ...received[0], answer: 'other' as never }), {
    name: 'git.example.com', about: 'other · bob · 2026-11-28 09:00:00 UTC',
  });
  const command = { kind: 'tests' as const, root: 'api', runner: 'pytest', argv: ['pytest', '-q'], by: 'user' as const,
    author: 'ada', stated_at: '2026-12-01T10:00:00+00:00' };
  assert.deepEqual(commandLogRow({ ...command, action: 'remove' }), {
    name: 'Esecuzione dei test in api · pytest', about: '2026-12-01 10:00:00 UTC · Comando rimosso · ada · pytest -q',
  });
  assert.ok(commandLogRow({ ...command, action: 'confirm', proposed_by: 'assistant' }).about.includes('proposto dall’assistente'));
});

test('the network answers of a received file say host, answer, author and date, and are confirmed all or none', () => {
  assert.deepEqual(received.map(answerRow), [
    { name: 'git.example.com', about: 'Consenti sempre per il progetto · bob · 2026-11-28 09:00:00 UTC · autore non verificato' },  // the words of the answer
    { name: 'bad.example.com', about: 'Blocca sempre · bob · 2026-11-27 18:30:00 UTC · autore non verificato' },
  ]);
  assert.deepEqual(confirmAnswersBody(received, true), { hosts: ['git.example.com', 'bad.example.com'] });
  assert.deepEqual(confirmAnswersBody(received, false), { hosts: [] });
  assert.notEqual(confirmedAnswersWords(true), confirmedAnswersWords(false));
  assert.equal(answersKey(received), answersKey([...received]));
  assert.notEqual(answersKey(received), answersKey([{ ...received[0], author: 'carol' }, received[1]]));
});

// The model: the project is read with the graph, an edit is sent with its head and the two are read again.
class Source {
  listeners: Record<string, ((message: { data: string }) => void)[]> = {};
  onerror: (() => void) | null = null;
  addEventListener(name: string, listener: (message: { data: string }) => void) { (this.listeners[name] ||= []).push(listener); }
  close() {}
  send(name: string, frame: unknown) { for (const listener of this.listeners[name] ?? []) listener({ data: JSON.stringify(frame) }); }
}
const turn = () => new Promise(resolve => setImmediate(resolve));

// An object's history: the analysis that brought it, one that changed who gives a field, and a person's confirmation.
const changes: ObjectEntry[] = [
  { rev: 1, kind: 'analysis', author: 'daodan', created_at: '2026-12-01T10:00:00+00:00', summary: 'analisi di r1', change: 'added',
    fields: [], producers: [], origin: false, evidence: false, edits: [] },
  { rev: 2, kind: 'analysis', author: 'daodan', created_at: '2026-12-02T10:00:00+00:00', summary: 'analisi di r2', change: 'changed',
    fields: ['name'], producers: ['module_kind'], origin: false, evidence: true, edits: [] },
  { rev: 3, kind: 'manual', author: 'alfio', created_at: '2026-12-03T10:00:00+00:00', summary: 'conferma', change: null,
    fields: [], producers: [], origin: false, evidence: false, edits: [{ field_path: '/attributes/module_kind', action: 'confirm' }] },
];

test('a revision of an object says what changed in it, by the names the screens use', () => {
  assert.deepEqual(changes.map(objectRow).map(row => row.about), [
    '2026-12-01 10:00:00 UTC · compare',
    '2026-12-02 10:00:00 UTC · cambia · valori: Nome · chi li dà: Tipo di modulo · cambiano le prove',
    '2026-12-03 10:00:00 UTC · Tipo di modulo: valore confermato',
  ]);
  assert.equal(objectRow(changes[2]).name, 'R3 · Modifica a mano · alfio');
  assert.equal(objectQuery('component:server'), '/api/app/project/object?ref=component%3Aserver');
  assert.equal(fieldLabel('/attributes/entry_kind'), 'Tipo di ingresso');
  assert.equal(fieldLabel('/grade'), 'Grado di certezza');
});

test('the project is read with the graph, and a change made by hand is sent with its head and read again', async () => {
  const calls: { path: string; body: unknown }[] = [], sources: Source[] = [], notices: string[] = [];
  const answers: Record<string, unknown> = {
    '/api/app/graph': { grouping: 'modules', nodes: [], open: [], edges: [], files: 0, unassigned: { count: 0 } },
    '/api/app/project/history': { head: 3, revisions: project.revisions },
    '/api/app/project/logs': { commands: [], answers: received },
    '/api/app/project/conflicts': { head: 3, conflicts: project.conflicts },
    '/api/app/project/network': { answers: project.answers },
    '/api/app/project/edit': { rev: 4 },
    '/api/app/project/release': { rev: 5 },
    '/api/app/project/confirm': { rev: 6 },
    '/api/app/project/field': { head: 3, history: steps },
    '/api/app/project/object': { head: 3, history: changes, fields: ['/name', '/status'], steps: [] },
    '/api/app/project/records': { head: 3, editable: ['purpose', 'notes'], records: [card] },
  };
  const model = createModel({
    token: 't',
    fetch: async (address, init) => {
      const path = new URL(address, 'http://daodan.test').pathname;
      calls.push({ path, body: init?.body && JSON.parse(String(init.body)) });
      return { status: 200, ok: true, json: async () => answers[path] ?? {} } as Response;
    },
    stream: () => { const source = new Source(); sources.push(source); return source as never; },
    storage: () => ({ getItem: key => (key === STORAGE ? JSON.stringify({ screen: 'graph' }) : null), setItem() {} }),
    session: () => ({ getItem: () => null, setItem() {} }),
  });
  model.start(text => { notices.push(text); });
  const context = { repository: { owner: 'demo', name: 'shop' }, branch: 'main', commit: '1'.repeat(40), run_id: 'r1' };
  sources[0].send('app', { context, job: { state: 'ready' }, run: { pass: { state: 'fresh' } }, engine: { engine: null, engines: [] },
    project: { state: 'done', rev: 3 } });
  for (let i = 0; i < 5; i++) await turn();
  assert.deepEqual(model.snapshot().project, project);
  const asked = (path: string) => calls.filter(call => call.path === path).length;
  assert.equal(openedRevision(model.snapshot()), null);
  assert.equal(asked('/api/app/project/logs'), 0);
  assert.deepEqual(await model.loadProjectLogs(), { commands: [], answers: received });
  assert.equal(asked('/api/app/project/logs'), 1);
  const before = [asked('/api/app/graph'), asked('/api/app/project/history')];
  assert.equal(await model.changeNode('component:server', 'name', 'Il backend', '  Come nel manuale  '), true);
  for (let i = 0; i < 5; i++) await turn();
  assert.deepEqual(calls.find(call => call.path === '/api/app/project/edit')?.body,
    { ref: 'component:server', field: 'name', value: 'Il backend', base_rev: 3, summary: 'Come nel manuale' });
  assert.deepEqual([asked('/api/app/graph'), asked('/api/app/project/history')], [before[0] + 1, before[1] + 1]);
  assert.ok(notices.includes('Modifica salvata nel file di progetto.'));
  assert.equal(model.snapshot().projectBusy, '');
  // Releasing a renamed node sends its head to /api/app/project/release and reloads graph and history.
  const beforeRelease = [asked('/api/app/graph'), asked('/api/app/project/history')];
  assert.equal(await model.releaseNode('component:server', 'name'), true);
  for (let i = 0; i < 5; i++) await turn();
  assert.deepEqual(calls.find(call => call.path === '/api/app/project/release')?.body,
    { ref: 'component:server', field: 'name', base_rev: 3 });
  assert.deepEqual([asked('/api/app/graph'), asked('/api/app/project/history')], [beforeRelease[0] + 1, beforeRelease[1] + 1]);
  assert.ok(notices.includes('Nome ripristinato a quello dell’analisi.'));
  assert.equal(model.snapshot().projectBusy, '');
  // Confirming the value a field has sends the head it was read on; its history is read once for a head.
  assert.equal(await model.confirmNode('component:server', 'name'), true);
  for (let i = 0; i < 5; i++) await turn();
  assert.deepEqual(calls.find(call => call.path === '/api/app/project/confirm')?.body, { ref: 'component:server', field: 'name', base_rev: 3 });
  assert.ok(notices.includes('Nome confermato: chi l’ha scritto resta.'));
  await model.loadFieldHistory('component:server', 'name');
  await model.loadFieldHistory('component:server', 'name');
  assert.equal(asked('/api/app/project/field'), 1);
  assert.deepEqual(model.snapshot().fieldHistories[fieldKey(3, 'component:server', 'name')], steps);
  // The node's own history, the analyses' revisions too, is read once for a head; any other field is confirmed by its pointer.
  await model.loadObjectHistory('component:server');
  await model.loadObjectHistory('component:server');
  assert.equal(asked('/api/app/project/object'), 1);
  assert.deepEqual(model.snapshot().objectHistories[fieldKey(3, 'component:server', '')], answers['/api/app/project/object']);
  assert.equal(await model.confirmFact('component:server', '/attributes/module_kind'), true);
  assert.deepEqual(calls.filter(call => call.path === '/api/app/project/confirm').at(-1)?.body,
    { ref: 'component:server', field: '/attributes/module_kind', base_rev: 3 });
  // The records of the kind chosen are read once for a head; another kind is read when it is chosen. A field of a record is written,
  // let go and confirmed by its key and pointer, with the head.
  await model.loadRecords();
  await model.loadRecords();
  assert.equal(asked('/api/app/project/records'), 1);
  assert.deepEqual(model.snapshot().records, { head: 3, kind: 'card', editable: ['purpose', 'notes'], records: [card] });
  model.pickRecordKind('entry_review');
  assert.equal(model.snapshot().records, null);
  await model.loadRecords();
  assert.equal(asked('/api/app/project/records'), 2);
  assert.equal(model.snapshot().records?.kind, 'entry_review');
  // the same records asked again while they are on their way are not asked twice
  model.pickRecordKind('card');
  await Promise.all([model.loadRecords(), model.loadRecords()]);
  assert.equal(asked('/api/app/project/records'), 3);
  assert.equal(await model.editRecord('card:s1', '/payload/side_effects', ['writes the ledger'], 'Registro contabile'), true);
  for (let i = 0; i < 5; i++) await turn();
  assert.deepEqual(calls.filter(call => call.path === '/api/app/project/edit').at(-1)?.body,
    { ref: 'card:s1', field: '/payload/side_effects', value: ['writes the ledger'], base_rev: 3, summary: 'Registro contabile' });
  assert.ok(notices.includes('Campo salvato nel file di progetto.'));
  assert.equal(await model.releaseRecord('card:s1', '/payload/side_effects'), true);
  for (let i = 0; i < 5; i++) await turn();
  assert.deepEqual(calls.filter(call => call.path === '/api/app/project/release').at(-1)?.body, { ref: 'card:s1', field: '/payload/side_effects', base_rev: 3 });
  assert.equal(await model.confirmRecord('card:s1', '/payload/purpose'), true);
  for (let i = 0; i < 5; i++) await turn();
  assert.deepEqual(calls.filter(call => call.path === '/api/app/project/confirm').at(-1)?.body, { ref: 'card:s1', field: '/payload/purpose', base_rev: 3 });
  assert.ok(notices.includes('Campo confermato: chi l’ha scritto resta.'));
  // the answers of someone else, confirmed all: the server is told their hosts, and the file's answers are read again
  const network = asked('/api/app/project/network');
  answers['/api/app/project/network'] = { answers: [] };
  await model.confirmAnswers(true);
  for (let i = 0; i < 5; i++) await turn();
  assert.deepEqual(calls.filter(call => call.path === '/api/app/project/network').at(-2)?.body, { hosts: ['git.example.com', 'bad.example.com'] });
  assert.equal(asked('/api/app/project/network'), network + 2);
  assert.deepEqual(model.snapshot().project?.answers, []);
  assert.ok(notices.includes(confirmedAnswersWords(true)));
});

test('uploading a .daodan file activates its context, switches to the graph and loads its content', async () => {
  const calls: { path: string; search: string; contentType: string | null }[] = [], sources: Source[] = [], notices: string[] = [];
  const openedState = {
    context: { repository: { owner: 'demo', name: 'shop' }, branch: '', commit: '1'.repeat(40), run_id: 'file-abc', opened_file: 'shop.daodan', name: 'Shop' },
    job: { state: 'ready' }, run: null, engine: { engine: null, engines: [] }, project: { state: 'done', rev: 1 },
  };
  const answers: Record<string, unknown> = {
    '/api/app/project/upload': { project: '/work/project.daodan', repository: { owner: 'demo', name: 'shop' }, state: openedState },
    '/api/app/graph': { grouping: 'modules', nodes: [], open: [], edges: [], files: 1, unassigned: { count: 0 } },
    '/api/app/project/history': { head: 1, revisions: [revision(1)] },
    '/api/app/project/conflicts': { head: 1, conflicts: [] },
    '/api/app/project/network': { answers: [] },
  };
  const model = createModel({
    token: 't',
    fetch: async (address, init) => {
      const url = new URL(address, 'http://daodan.test');
      const headers = (init?.headers ?? {}) as Record<string, string>;
      calls.push({ path: url.pathname, search: url.search, contentType: headers['Content-Type'] ?? null });
      return { status: 200, ok: true, json: async () => answers[url.pathname] ?? {} } as Response;
    },
    stream: () => { const source = new Source(); sources.push(source); return source as never; },
    storage: () => ({ getItem: () => null, setItem() {} }),
    session: () => ({ getItem: () => null, setItem() {} }),
  });
  model.start(text => { notices.push(text); });
  sources[0].send('app', { context: null, job: { state: 'idle' }, run: null, engine: { engine: null, engines: [] } });
  await turn();
  const file = new File([new Uint8Array([1, 2, 3])], 'shop.daodan');
  assert.equal(await model.uploadProject(file), true);
  for (let i = 0; i < 5; i++) await turn();
  const uploaded = calls.find(call => call.path === '/api/app/project/upload');
  assert.deepEqual(uploaded, { path: '/api/app/project/upload', search: '?name=shop.daodan', contentType: 'application/octet-stream' });
  assert.equal(model.snapshot().kept.screen, 'overview');
  assert.equal(model.snapshot().server?.context?.opened_file, 'shop.daodan');
  assert.equal(openedRevision(model.snapshot()), 1);
  const edited = { ...model.snapshot(), project: { ...project, head: 4 } };
  assert.equal(openedRevision(edited), 1);
  const graphsBefore = calls.filter(call => call.path === '/api/app/graph').length;
  const historiesBefore = calls.filter(call => call.path === '/api/app/project/history').length;
  assert.equal(graphsBefore, 1);
  assert.equal(model.snapshot().project?.head, 1);
  assert.ok(notices.includes('File di progetto aperto: shop.daodan.'));
  // Re-uploading another copy with the same run_id and revision still reloads graph and history once.
  assert.equal(await model.uploadProject(file), true);
  for (let i = 0; i < 5; i++) await turn();
  assert.equal(calls.filter(call => call.path === '/api/app/graph').length, graphsBefore + 1);
  assert.equal(calls.filter(call => call.path === '/api/app/project/history').length, historiesBefore + 1);
});

test('a protected file waits for its password without touching what is shown, and a copy is protected only when asked', async () => {
  const calls: { path: string; body: unknown }[] = [], sources: Source[] = [], notices: string[] = [];
  const before = { context: null, job: { state: 'idle' }, run: null, engine: { engine: null, engines: [] }, locked_file: null };
  const waiting = { ...before, locked_file: 'shop.daodan' };
  const shown = { ...before, job: { state: 'ready' }, project: { state: 'done', rev: 1 },
    context: { repository: { owner: 'demo', name: 'shop' }, branch: '', commit: '1'.repeat(40), run_id: 'file-abc', opened_file: 'shop.daodan', protected: true } };
  const model = createModel({
    token: 't',
    fetch: async (address, init) => {
      const { pathname: path } = new URL(address, 'http://daodan.test'), body = typeof init?.body === 'string' ? JSON.parse(init.body) : null;
      calls.push({ path, body });
      const wrong = path === '/api/app/project/unlock' && body.password === 'sbagliata';
      const answer = wrong ? { error: 'La password non apre questo file.' } : path === '/api/app/project/upload' ? { state: waiting }
        : path === '/api/app/project/unlock' ? (body.forget ? before : shown) : {};
      return { status: wrong ? 400 : 200, ok: !wrong, json: async () => answer } as Response;
    },
    stream: () => { const source = new Source(); sources.push(source); return source as never; },
    storage: () => ({ getItem: () => null, setItem() {} }),
    session: () => ({ getItem: () => null, setItem() {} }),
  });
  model.start(text => { notices.push(text); });
  sources[0].send('app', before);
  await turn();
  const screen = model.snapshot().kept.screen, sent = (path: string) => calls.filter(call => call.path === path).map(call => call.body);
  const upload = () => model.uploadProject(new File([new Uint8Array([1])], 'shop.daodan'));
  assert.equal(await upload(), true);
  assert.deepEqual([model.snapshot().server?.locked_file, model.snapshot().kept.screen, model.snapshot().projectBusy, notices], ['shop.daodan', screen, '', []]);
  await model.leaveFile();
  assert.equal(model.snapshot().server?.locked_file, null);
  assert.equal(await model.unlockFile('una password'), '');  // no file waits: nothing is sent
  await upload();
  assert.equal(await model.unlockFile('sbagliata'), 'La password non apre questo file.');
  assert.deepEqual([model.snapshot().server?.locked_file, model.snapshot().projectBusy, notices], ['shop.daodan', '', []]);
  assert.equal(await model.unlockFile('quella giusta'), '');
  assert.deepEqual([model.snapshot().server?.context?.protected, model.snapshot().kept.screen, notices], [true, 'overview', ['File di progetto aperto: shop.daodan.']]);
  assert.deepEqual(sent('/api/app/project/unlock'), [{ forget: true }, { password: 'sbagliata' }, { password: 'quella giusta' }]);
  await model.saveProject('/tmp/a.daodan', false, 'dimenticata nel campo');
  await model.saveProject('/tmp/b.daodan', true, '');
  await model.saveProject('/tmp/c.daodan', true, 'un’altra password');
  assert.deepEqual(sent('/api/app/project/save'), [{ path: '/tmp/a.daodan', protect: false }, { path: '/tmp/b.daodan', protect: true },
    { path: '/tmp/c.daodan', protect: true, password: 'un’altra password' }]);
  assert.deepEqual(notices.filter(text => text.startsWith('Copia')), ['Copia del file di progetto salvata in /tmp/a.daodan.', 'Copia protetta da password salvata in /tmp/b.daodan.', 'Copia protetta da password salvata in /tmp/c.daodan.']);
});
