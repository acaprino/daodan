// The repository's project file (`.daodan`) as the App reads it: its revisions, the choices made by hand and their conflicts,
// and the network answers someone else gave that wait for the person, in the words the screens show. It draws nothing and asks
// nothing: the model asks the server (`/api/app/project/*`).
import { lineOf, titleOf } from './commands.ts';
import { REPLIES } from './egress.ts';
import { plural, PROVENANCE_LABEL } from '../src/words.ts';
import type { Command, PlanStep } from './server.ts';

// A field's value as the file keeps it: absent is not the same as empty.
export type Value = { present: boolean; value?: unknown };
export type Edit = {
  object_id: string; key: string | null; field_path: string; action: 'set' | 'confirm' | 'release'; base_rev: number;
  base?: Value; value: Value;
};
export type Revision = {
  rev: number; kind: string; author: string; created_at: string; summary: string; opened: number; closed: number; edits: Edit[];
  via?: 'app' | 'cli' | 'mcp'; initiated_by?: string;
  pipeline?: { steps: PlanStep[] };
};
// Where the value that disagrees with a choice comes from: the analysis that brought it, its producer, whether it is declared by the
// project (`origin`), or that the analysis took the object away.
export type Provenance = { analysis?: number; origin?: string; producer?: string | null; object?: string };
export type Conflict = {
  conflict_id: number; detected_rev: number; resolved_rev: number | null; open: boolean; incoming: Value; provenance: Provenance;
  edit_id: number; object_id: string; key: string | null; field_path: string; base: Value; value: Value;
};
// A network answer the file keeps for a host (`network_answers`) that someone else gave: it applies once the person confirms it.
export type NetworkAnswer = { host: string; answer: 'always' | 'block'; author: string; answered_at: string };
type LoggedCommand = Omit<Command, 'grade'> & { action: 'set' | 'confirm' | 'remove' };
type LoggedAnswer = Omit<NetworkAnswer, 'answer'> & { answer: NetworkAnswer['answer'] | 'forget' };
export type ProjectLogs = { commands: LoggedCommand[]; answers: LoggedAnswer[] };
export type Project = { head: number; revisions: Revision[]; conflicts: Conflict[]; answers: NetworkAnswer[] };
export type Field = 'name' | 'description';
// Who wrote a value: a person (`manual`, with the author) or the analysis's producer, with its version and model when it names them.
export type Producer = { origin: string; author?: string; producer?: string | null; version?: string; model?: string };
// One step of a field's history (`/api/app/project/field`): the revision, the field after it, who wrote the value and who confirmed
// it, the edit recorded in it and the conflicts it opened or settled.
export type FieldEntry = {
  rev: number; kind: string; author: string; created_at: string; summary: string; active: boolean; value: Value;
  producer?: Producer; confirmed_by?: string; action?: Edit['action'];
  conflicts: { conflict_id: number; incoming: Value; provenance: Provenance; state: 'opened' | 'settled' }[];
};
export type Keep = 'manual' | 'incoming' | 'analysis';

export const FIELDS: Record<Field, { path: string; label: string }> = {
  name: { path: '/name', label: 'Nome' }, description: { path: '/attributes/description', label: 'Descrizione' },
};
const KIND: Record<string, string> = { analysis: 'Analisi', manual: 'Modifica a mano', resolution: 'Risoluzione', import: 'Importazione' };
const ORIGIN: Record<string, string> = { ...PROVENANCE_LABEL, analysis: 'dall’analisi', resolution: 'da una conferma' };
// The three ways out of a conflict, in the order they are offered: the person's choice first.
export const KEEPS: readonly { keep: Keep; label: string }[] = [
  { keep: 'manual', label: 'Tieni la modifica' }, { keep: 'incoming', label: 'Usa il valore in arrivo' }, { keep: 'analysis', label: 'Segui l’analisi' },
];

const GRAPH_FIELDS: Record<string, string> = {
  status: 'Stato', species: 'Specie', position: 'Posizione', abstraction: 'Astrazione', catalog_id: 'Voce di catalogo',
  module_category: 'Categoria del modulo', module_kind: 'Tipo di modulo', surfaces: 'Superfici', runnable: 'Avviabile',
  entry_kind: 'Tipo di ingresso', complete: 'Completo', kind: 'Tipo di relazione', grade: 'Grado di certezza',
  profile: 'Profilo', label: 'Etichetta', display_order: 'Ordine', generators: 'Generatori', site: 'Punto nel codice',
  languages: 'Linguaggi', technologies: 'Tecnologie', libraries: 'Librerie', event: 'Evento', condition: 'Condizione',
};

export function fieldLabel(path: string): string {
  const known = [...Object.values(FIELDS), ...NODE_FACTS].find(field => field.path === path);
  if (known) return known.label;
  if (path.startsWith('/payload/')) return fieldName(path.slice('/payload/'.length));
  const name = path.startsWith('/attributes/') ? path.slice('/attributes/'.length) : path.slice(1);
  return Object.hasOwn(GRAPH_FIELDS, name) ? GRAPH_FIELDS[name] : path;
}
const dateText = (instant: string) => instant.replace('T', ' ').replace('+00:00', ' UTC');
export const valueText = (value: Value) =>
  !value.present ? '(assente)' : typeof value.value === 'string' ? value.value || '(vuoto)' : JSON.stringify(value.value);

export function provenanceText(provenance: Provenance): string {
  if (provenance.object === 'removed') return 'l’analisi non trova più l’oggetto';
  return [provenance.analysis !== undefined && `analisi ${provenance.analysis}`, ORIGIN[provenance.origin ?? 'analysis'] ?? provenance.origin,
    provenance.producer].filter(Boolean).join(' · ');
}

// A revision as a row of the history: what it is, who made it, when, and the fields it changed from which revision.
export function revisionRow(revision: Revision): { name: string; about: string } {
  const changed = revision.edits.map(edit => `${fieldLabel(edit.field_path)}${edit.action === 'release' ? ' torna all’analisi' : edit.action === 'confirm' ? ` confermato: ${valueText(edit.value)}` : ` → ${valueText(edit.value)}`}`
    + ` (da R${edit.base_rev})`);
  const channel = revision.via && { app: 'App', cli: 'Riga di comando', mcp: 'MCP' }[revision.via];
  return {
    name: `R${revision.rev} · ${KIND[revision.kind] ?? revision.kind} · ${revision.author}`,
    about: [dateText(revision.created_at), revision.summary, channel,
      revision.initiated_by && `Avvio attribuito a ${revision.initiated_by}`, ...changed].filter(Boolean).join(' · '),
  };
}

const producerText = (producer: Producer) => producer.origin === 'manual' && producer.author ? producer.author
  : [PROVENANCE_LABEL[producer.origin] ?? producer.origin, producer.producer, producer.version, producer.model].filter(Boolean).join(' · ');
const ACTION: Record<Edit['action'], string> = { set: 'valore scritto a mano', confirm: 'valore confermato', release: 'torna all’analisi' };

// A step of a field's history as a row: the revision and who made it, then the value, who wrote it, who confirmed it and what happened.
export function fieldRow(entry: FieldEntry): { name: string; about: string } {
  return {
    name: `R${entry.rev} · ${KIND[entry.kind] ?? entry.kind} · ${entry.author}`,
    about: [dateText(entry.created_at), entry.active ? `valore: ${valueText(entry.value)}` : 'l’oggetto non c’è',
      entry.producer && `scritto da: ${producerText(entry.producer)}`, entry.confirmed_by && `confermato da: ${entry.confirmed_by}`,
      entry.action && ACTION[entry.action], entry.action === 'set' && entry.summary,
      ...entry.conflicts.map(conflict => conflict.state === 'opened'
        ? `conflitto aperto: in arrivo ${valueText(conflict.incoming)} (${provenanceText(conflict.provenance)})` : 'conflitto risolto'),
    ].filter(Boolean).join(' · '),
  };
}
// One revision that changed an object (`/api/app/project/object`), an analysis's as well as a person's: what happened to it, the
// fields whose value changed, those whose producer alone changed, whether its origin or its evidence changed, and the edits on it.
export type ObjectEntry = {
  rev: number; kind: string; author: string; created_at: string; summary: string;
  change: 'added' | 'changed' | 'removed' | 'returned' | null; fields: string[]; producers: string[]; origin: boolean; evidence: boolean;
  edits: { field_path: string; action: Edit['action'] }[];
};
export type ObjectHistory = {
  head: number; history: ObjectEntry[]; fields: string[];
  steps: { ref: string; profile: string | null; order: number; label: string }[];
};
export const objectQuery = (ref: string) => `/api/app/project/object?${new URLSearchParams({ ref })}`;
const CHANGE: Record<NonNullable<ObjectEntry['change']>, string> = {
  added: 'compare', changed: 'cambia', removed: 'esce dalla mappa', returned: 'torna nella mappa',
};
// A revision of an object's history as a row: the revision and who made it, then what changed in it.
export function objectRow(entry: ObjectEntry): { name: string; about: string } {
  const label = (name: string) => [`/attributes/${name}`, `/${name}`].map(fieldLabel).find(found => !found.startsWith('/')) ?? fieldName(name);
  const names = (fields: string[]) => fields.map(label).join(', ');
  return {
    name: `R${entry.rev} · ${KIND[entry.kind] ?? entry.kind} · ${entry.author}`,
    about: [dateText(entry.created_at), entry.change && CHANGE[entry.change],
      entry.fields.length > 0 && `valori: ${names(entry.fields)}`, entry.producers.length > 0 && `chi li dà: ${names(entry.producers)}`,
      entry.origin && 'cambia l’origine', entry.evidence && 'cambiano le prove',
      ...entry.edits.map(edit => `${fieldLabel(edit.field_path)}: ${ACTION[edit.action]}`),
      entry.edits.some(edit => edit.action === 'set') && entry.summary,
    ].filter(Boolean).join(' · '),
  };
}
// The fields of a node that are followed and confirmed besides its name and description (`project_file.fact`), as pointers.
const NODE_FACTS: readonly { path: string; label: string }[] = [
  { path: '/status', label: 'Stato' }, { path: '/attributes/module_kind', label: 'Tipo di modulo' },
  { path: '/attributes/module_category', label: 'Categoria del modulo' }, { path: '/attributes/surfaces', label: 'Superfici' },
  { path: '/attributes/runnable', label: 'Si avvia' },
];

// The key of a field's history among those read (`fieldHistories`): of the head it was read at, so a later revision asks again.
// `field`: `name` or `description` of a node, or the pointer of a record's field (`recordPointer`).
export const fieldKey = (head: number, ref: string, field: string) => `${head} ${field} ${ref}`;
export const fieldQuery = (ref: string, field: string) => `/api/app/project/field?${new URLSearchParams({ ref, field })}`;

// A record of the file (`/api/app/project/records`): a Meta-Code card, a flow card, a node, flow or area of the system map, or a
// decision on an entry. Its key (`card:<symbol id>`…), what the assistant wrote, who wrote it (`sources.payload`), and who wrote and
// confirmed each field a choice holds on (`fields`, by pointer).
export type ProjectRecord = {
  id: string; kind: string; key: string; payload: Record<string, unknown>; provenance: string;
  updated_at?: string;
  sources: Record<string, Producer>; fields: Record<string, Producer & { confirmed_by?: string }>;
};
// The records of one kind at a head, with the fields of the kind a person writes by hand (`project_records.EDITABLE`).
export type Records = {
  head: number; kind: RecordKind; editable: readonly string[]; records: readonly ProjectRecord[];
  choices: Readonly<Record<string, readonly string[]>>;  // the closed lists a field is chosen from (`project_records.choices`)
};
export type RecordKind = 'card' | 'flow_card' | 'map_node' | 'map_flow' | 'map_area' | 'entry_review' | 'reference';
// The kinds (`project_records.KINDS`) in the order they are offered, the symbols' cards first.
export const RECORD_KINDS: readonly { value: RecordKind; label: string }[] = [
  { value: 'card', label: 'Schede dei simboli' }, { value: 'flow_card', label: 'Schede dei flussi' },
  { value: 'map_node', label: 'Mappa di sistema: nodi' }, { value: 'map_flow', label: 'Mappa di sistema: flussi' },
  { value: 'map_area', label: 'Mappa di sistema: aree' }, { value: 'entry_review', label: 'Decisioni sugli ingressi' },
  { value: 'reference', label: 'Registri degli esempi' },
];
export const recordsQuery = (kind: RecordKind) => `/api/app/project/records?${new URLSearchParams({ kind })}`;
export const recordPointer = (name: string) => `/payload/${name}`;

// The fields of the records, in the order they are read: a card's (`card_store`), then a flow card's, the system map's, an entry's.
const FIELD_LABEL: Record<string, string> = {
  purpose: 'Scopo', preconditions: 'Precondizioni', postconditions: 'Postcondizioni', invariants: 'Invarianti',
  side_effects: 'Effetti collaterali', failure_modes: 'Modi di fallire', notes: 'Note', confidence: 'Affidabilità',
  name: 'Nome', type: 'Tipo', text: 'Testo', intent: 'Intento', outcome: 'Esito', area: 'Area', types: 'Tipi', position: 'Posizione',
  members: 'Membri', evidence: 'Prove', on: 'Su', inside: 'Dentro', where: 'Dove', registry: 'Registro', family: 'Famiglia',
  role: 'Ruolo', mode: 'Modo', nodes: 'Nodi', entries: 'Ingressi', effects: 'Effetti', arrows: 'Frecce', paths: 'Percorsi',
  present: 'Presente', disposition: 'Decisione', reason: 'Motivo',
};
// What names a record and is no field to read: its identity, the files and digests it was written against.
const IDENTITY = new Set(['symbol_id', 'symbol', 'file', 'start', 'entry', 'id', 'digests', 'files', 'updated_at']);
// A card's lists (`card_store.CARD_LIST_KEYS`): written by hand one per line, also when the card does not have them yet.
const LISTS = new Set(['preconditions', 'postconditions', 'invariants', 'side_effects', 'failure_modes']);
const fieldName = (name: string) => FIELD_LABEL[name] ?? name;

// Each example keeps one read-only record per section. The entry points are grouped by their kind.
const REGISTERS = new Map(Object.entries({
  commands: 'Comandi', technologies: 'Tecnologie e librerie', externals: 'Servizi esterni', entry_points: 'Punti di ingresso',
  environment: 'Variabili d’ambiente', config: 'Configurazione', logins: 'Accessi', areas: 'Aree', packages: 'Pacchetti', gaps: 'Lacune',
}));
const REFERENCE_FIELDS = new Map(Object.entries({
  ...FIELD_LABEL, unit: 'Modulo', root: 'Cartella', argv: 'Argomenti', kind: 'Tipo', source: 'Fonte', grade: 'Stato',
  declared_in: 'Dichiarato in', at: 'Posizione', used_by: 'Usato da', what: 'Descrizione', why: 'Motivo',
  languages: 'Linguaggi', tool: 'Strumento', technologies: 'Tecnologie', libraries: 'Librerie', port: 'Porta',
  env: 'Variabili', launcher: 'Profilo', manifest: 'Manifesto', needs: 'Requisiti', group: 'Gruppo',
}));

export function referenceSection(record: ProjectRecord, search: string) {
  const { section, items } = record.payload;
  const label = REGISTERS.get(String(section)) ?? record.key;
  const wanted = search.trim().toLocaleLowerCase('it');
  const whole = !wanted || [label, record.key].some(text => text.toLocaleLowerCase('it').includes(wanted));
  const groups = Array.isArray(items) ? [['', items] as const] : Object.entries(items ?? {});
  const rows = groups.flatMap(([group, entries]) => (Array.isArray(entries) ? entries : [entries]).map((entry: unknown) => ({
    ...(group && { group }), ...(entry && typeof entry === 'object' ? entry : { value: entry }),
  })));
  return { label, key: record.key, total: rows.length, rows: whole ? rows : rows.filter(row =>
    JSON.stringify(row).toLocaleLowerCase('it').includes(wanted)) };
}

export const referenceFacts = (row: Record<string, unknown>) => Object.entries(row).map(([field, value]) => ({
  name: REFERENCE_FIELDS.get(field) ?? field,
  value: Array.isArray(value) && value.every(item => typeof item === 'string') ? value.join(field === 'argv' ? ' ' : ' · ') || '(nessuno)'
    : value && typeof value === 'object' ? JSON.stringify(value) : recordValue(value),
}));

export const recordName = (record: ProjectRecord) => {
  const { name, symbol, file, start, entry } = record.payload;
  return [name ?? symbol, file ?? start ?? entry].filter(item => typeof item === 'string' && item).join(' · ') || record.key;
};
export const recordValue = (value: unknown): string =>
  typeof value === 'string' ? value || '(vuoto)' : typeof value === 'boolean' ? (value ? 'sì' : 'no')
  : Array.isArray(value) ? (value.every(item => typeof item === 'string') ? value.join('; ') || '(nessuno)' : plural(value.length, 'elemento', 'elementi'))
  : value === null || value === undefined ? '(assente)' : typeof value === 'object' ? plural(Object.keys(value).length, 'voce', 'voci') : String(value);
// The fields the record has, labelled ones in their order and then the others: a record holds only those its store wrote. With the
// fields a person may write (`editable`), those too, also before the record has them.
export function recordFields(record: ProjectRecord, editable: readonly string[] = []): { name: string; label: string }[] {
  const held = Object.keys(record.payload).filter(name => !IDENTITY.has(name) && record.payload[name] !== undefined && record.payload[name] !== null);
  const order = Object.keys(FIELD_LABEL), rank = (name: string) => order.indexOf(name) + 1 || order.length + 1;
  return [...new Set([...held, ...editable])].sort((a, b) => rank(a) - rank(b) || a.localeCompare(b)).map(name => ({ name, label: fieldName(name) }));
}
// Why the value of a field is not confirmed, or '' when it is: there is a value, and it is words (a text, a list of texts, yes or no).
export function confirmable(record: ProjectRecord, name: string): string {
  const value = record.payload[name];
  if (value === undefined || value === null) return 'Il campo non ha ancora un valore.';
  const words = typeof value === 'string' || typeof value === 'boolean' || (Array.isArray(value) && value.every(item => typeof item === 'string'));
  return words ? '' : 'Si confermano un testo o un elenco di testi.';
}
// Whether the field is written one item per line: a list it has, or one of a card's lists.
export const isListField = (record: ProjectRecord, name: string) => Array.isArray(record.payload[name]) || (record.kind === 'card' && LISTS.has(name));
// What the window shows to change a field, and what it sends: a list one item per line, the empty lines left out.
export const recordDraft = (record: ProjectRecord, name: string) => {
  const value = record.payload[name];
  return Array.isArray(value) ? value.join('\n') : typeof value === 'string' ? value : '';
};
export const sentValue = (record: ProjectRecord, name: string, draft: string): string | string[] =>
  isListField(record, name) ? draft.split('\n').map(line => line.trim()).filter(Boolean) : draft.trim();
export const recordEditBody = (project: Project | null, ref: string, field: string, value: string | string[], summary = '') =>
  ({ ref, field, value, ...(project && { base_rev: project.head }), ...(summary.trim() && { summary: summary.trim() }) });

// What a record says, then who wrote it and, for each field a person wrote or confirmed, who did: beside the assistant, never in its place.
export function recordFacts(record: ProjectRecord): { name: string; value: string }[] {
  const facts = recordFields(record).map(({ name, label }) => ({ name: label, value: recordValue(record.payload[name]) }));
  facts.push({ name: 'Scritto da', value: producerText(record.sources.payload ?? { origin: record.provenance }) });
  if (record.updated_at) facts.push({ name: 'Scheda aggiornata il', value: dateText(record.updated_at) });
  for (const { name, label } of recordFields(record)) {
    const chosen = record.fields[recordPointer(name)];
    if (chosen?.origin === 'manual' && chosen.author) facts.push({ name: `${label}: scritto da`, value: chosen.author });
    if (chosen?.confirmed_by) facts.push({ name: `${label}: confermato da`, value: chosen.confirmed_by });
  }
  return facts;
}
// Whether the record holds what is searched, in its key or in any text it has, case aside: a search of nothing holds them all.
export function recordMatches(record: ProjectRecord, search: string): boolean {
  const wanted = search.trim().toLocaleLowerCase('it');
  if (!wanted) return true;
  const texts = [record.key, ...Object.values(record.payload).flatMap(value => (Array.isArray(value) ? value : [value]))];
  return texts.some(text => typeof text === 'string' && text.toLocaleLowerCase('it').includes(wanted));
}

// The revisions that changed a node or a flow of the graph (its id is the file's key), the newest first; all of them without one.
export const historyOf = (project: Project | null, key?: string): Revision[] =>
  [...(project?.revisions ?? [])].reverse().filter(revision => key === undefined || revision.edits.some(edit => edit.key === key));

export const openConflicts = (project: Project | null, key?: string): Conflict[] =>
  (project?.conflicts ?? []).filter(conflict => conflict.open && (key === undefined || conflict.key === key));

// What the person typed for a field, as the server takes it: the head it was made on, so that a change made meanwhile is refused.
export const editBody = (project: Project | null, ref: string, field: Field, value: string, summary = '') =>
  recordEditBody(project, ref, field, value.trim(), summary);

// Letting a field follow the analysis again (`project_file.release`), or confirming the value it has (`project_file.confirm_field`):
// checked against the head the person saw.
export const releaseBody = (project: Project | null, ref: string, field: string) =>
  ({ ref, field, ...(project && { base_rev: project.head }) });

// The latest `/name` edit recorded for `key` across revisions in chronological order, or null when never edited.
function lastNameEdit(project: Project | null, key: string): Edit | null {
  let latest: Edit | null = null;
  for (const revision of project?.revisions ?? []) {
    for (const edit of revision.edits) {
      if (edit.key === key && edit.field_path === FIELDS.name.path) latest = edit;
    }
  }
  return latest;
}

// The analysis name of a node currently renamed by hand (from the `/name` edit's `base_json`, falling back to the node's own
// `analysis_name` when history has not recorded it yet); null when not renamed or identical to the current name.
export function analysisNameOf(
  project: Project | null,
  key: string,
  currentName?: string,
  nodeAnalysisName?: string | null,
): string | null {
  const latest = lastNameEdit(project, key);
  let candidate: string | null;
  if (latest !== null) {
    if (latest.action === 'release') return null;
    candidate = latest.base?.present && typeof latest.base.value === 'string' && latest.base.value
      ? latest.base.value
      : (nodeAnalysisName ?? null);
  } else {
    candidate = nodeAnalysisName ?? null;
  }
  if (!candidate || (currentName !== undefined && candidate === currentName)) return null;
  return candidate;
}

// Whether `/name` currently holds a choice (a value set or confirmed by hand) that can be released back to the analysis.
export function canReleaseName(project: Project | null, key: string, nodeAnalysisName?: string | null): boolean {
  if (project === null) return false;
  const latest = lastNameEdit(project, key);
  if (latest !== null) return latest.action !== 'release';
  return Boolean(nodeAnalysisName);
}

// A path typed for «Apri» or «Salva una copia»: the file is on this computer, where the local server runs.
export const pathError = (path: string) => (path.trim() ? '' : 'Scrivi il percorso del file .daodan.');

// The file's logs, separate from revisions and local approvals. Removed entries stay readable.
const COMMAND_ACTION = { set: 'Comando inserito', remove: 'Comando rimosso', confirm: 'Comando confermato' };
export const commandLogRow = (item: LoggedCommand) => ({
  name: [titleOf(item), item.runner].filter(Boolean).join(' · '),
  about: [dateText(item.stated_at), COMMAND_ACTION[item.action], item.author,
    (item.by === 'assistant' || item.proposed_by) && 'proposto dall’assistente', lineOf(item)].filter(Boolean).join(' · '),
});
export const answerLogRow = (item: LoggedAnswer) => ({
  name: item.host, about: [item.answer === 'forget' ? 'Risposta rimossa' : REPLIES.find(({ reply }) => reply === item.answer)!.label,
    item.author, dateText(item.answered_at)].join(' · '),
});

// The local decision dialog only concerns received answers that have yet to be approved.
export const answerRow = (item: NetworkAnswer) => {
  const row = answerLogRow(item);
  return { ...row, about: row.about + ' · autore non verificato' };
};
// Confirmed all, or none: the server keeps the hosts it is given and drops the others, which ask again.
export const confirmAnswersBody = (answers: readonly NetworkAnswer[], all: boolean) => ({ hosts: all ? answers.map(item => item.host) : [] });
export const confirmedAnswersWords = (all: boolean) =>
  all ? 'Risposte di rete confermate: valgono come tue.' : 'Risposte di rete non confermate: quegli host chiederanno di nuovo.';
// The answers waiting, the same while their hosts and authors are: a window closed without a choice does not open again for them.
export const answersKey = (answers: readonly NetworkAnswer[]) => JSON.stringify(answers.map(item => [item.host, item.answer, item.author]));

// What the file says of itself in the state: written, or why not.
export function recordedText(state: { state: string; rev?: number | null; cause?: string | null } | undefined): string {
  if (!state || state.state === 'idle') return 'Il file di progetto si scrive alla fine dell’analisi.';
  return state.state === 'done' ? `File di progetto alla revisione ${state.rev}.` : `File di progetto non scritto: ${state.cause}`;
}
