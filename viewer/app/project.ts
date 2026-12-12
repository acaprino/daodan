// The repository's project file (`.daodan`) as the App reads it: its revisions, the choices made by hand and their conflicts,
// and the network answers someone else gave that wait for the person, in the words the screens show. It draws nothing and asks
// nothing: the model asks the server (`/api/app/project/*`).
import { REPLIES } from './egress.ts';
import { PROVENANCE_LABEL } from '../src/words.ts';

// A field's value as the file keeps it: absent is not the same as empty.
export type Value = { present: boolean; value?: unknown };
export type Edit = {
  object_id: string; key: string | null; field_path: string; action: 'set' | 'confirm' | 'release'; base_rev: number;
  base?: Value; value: Value;
};
export type Revision = {
  rev: number; kind: string; author: string; created_at: string; summary: string; opened: number; closed: number; edits: Edit[];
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

export const fieldLabel = (path: string) =>
  Object.values(FIELDS).find(field => field.path === path)?.label ?? CARD_FIELDS.find(field => cardPointer(field.name) === path)?.label ?? path;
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
  return {
    name: `R${revision.rev} · ${KIND[revision.kind] ?? revision.kind} · ${revision.author}`,
    about: [dateText(revision.created_at), revision.summary, ...changed].join(' · '),
  };
}

export const producerText = (producer: Producer) => producer.origin === 'manual' && producer.author ? producer.author
  : [PROVENANCE_LABEL[producer.origin] ?? producer.origin, producer.producer, producer.version, producer.model].filter(Boolean).join(' · ');
const ACTION: Record<Edit['action'], string> = { set: 'valore scritto a mano', confirm: 'valore confermato', release: 'torna all’analisi' };

// A step of a field's history as a row: the revision and who made it, then the value, who wrote it, who confirmed it and what happened.
export function fieldRow(entry: FieldEntry): { name: string; about: string } {
  return {
    name: `R${entry.rev} · ${KIND[entry.kind] ?? entry.kind} · ${entry.author}`,
    about: [dateText(entry.created_at), entry.active ? `valore: ${valueText(entry.value)}` : 'l’oggetto non c’è',
      entry.producer && `scritto da: ${producerText(entry.producer)}`, entry.confirmed_by && `confermato da: ${entry.confirmed_by}`,
      entry.action && ACTION[entry.action],
      ...entry.conflicts.map(conflict => conflict.state === 'opened'
        ? `conflitto aperto: in arrivo ${valueText(conflict.incoming)} (${provenanceText(conflict.provenance)})` : 'conflitto risolto'),
    ].filter(Boolean).join(' · '),
  };
}
// The key of a field's history among those read (`fieldHistories`): of the head it was read at, so a later revision asks again.
// `field`: `name` or `description` of a node, or the pointer of a card's field (`cardPointer`).
export const fieldKey = (head: number, ref: string, field: string) => `${head} ${field} ${ref}`;
export const fieldQuery = (ref: string, field: string) => `/api/app/project/field?${new URLSearchParams({ ref, field })}`;

// A Meta-Code card as the file keeps it (`/api/app/project/records`): its key (`card:<symbol id>`), what the assistant wrote,
// who wrote it (`sources.payload`), and who wrote and confirmed each field a choice holds on (`fields`, by pointer).
export type CardRecord = {
  id: string; key: string; payload: Record<string, unknown>; provenance: string;
  sources: Record<string, Producer>; fields: Record<string, Producer & { confirmed_by?: string }>;
};
export const CARDS_QUERY = '/api/app/project/records?kind=card';
// The fields of a card (`card_store.CARD_TEXT_KEYS`, `CARD_LIST_KEYS`), in the order they are read.
export const CARD_FIELDS: readonly { name: string; label: string }[] = [
  { name: 'purpose', label: 'Scopo' }, { name: 'preconditions', label: 'Precondizioni' }, { name: 'postconditions', label: 'Postcondizioni' },
  { name: 'invariants', label: 'Invarianti' }, { name: 'side_effects', label: 'Effetti' }, { name: 'failure_modes', label: 'Modi di fallire' },
  { name: 'notes', label: 'Note' }, { name: 'confidence', label: 'Affidabilità' },
];
export const cardPointer = (name: string) => `/payload/${name}`;
export const cardName = (card: CardRecord) => [card.payload.symbol, card.payload.file].filter(Boolean).join(' · ') || card.key;
const cardValue = (value: unknown) => (Array.isArray(value) ? value.join('; ') : typeof value === 'string' ? value : JSON.stringify(value));
// The fields the card has, in their order: a card holds only those the assistant wrote.
export const cardFields = (card: CardRecord) => CARD_FIELDS.filter(field => card.payload[field.name] !== undefined && card.payload[field.name] !== null);

// What a card says, then who wrote it and, for each field a person confirmed or wrote, who did: beside the assistant, never in its place.
export function cardFacts(card: CardRecord): { name: string; value: string }[] {
  const facts = cardFields(card).map(field => ({ name: field.label, value: cardValue(card.payload[field.name]) || '(vuoto)' }));
  facts.push({ name: 'Scritta da', value: producerText(card.sources.payload ?? { origin: card.provenance }) });
  for (const field of cardFields(card)) {
    const chosen = card.fields[cardPointer(field.name)];
    if (chosen?.origin === 'manual' && chosen.author) facts.push({ name: `${field.label}: scritto da`, value: chosen.author });
    if (chosen?.confirmed_by) facts.push({ name: `${field.label}: confermato da`, value: chosen.confirmed_by });
  }
  return facts;
}

// The revisions that changed a node or a flow of the graph (its id is the file's key), the newest first; all of them without one.
export const historyOf = (project: Project | null, key?: string): Revision[] =>
  [...(project?.revisions ?? [])].reverse().filter(revision => key === undefined || revision.edits.some(edit => edit.key === key));

export const openConflicts = (project: Project | null, key?: string): Conflict[] =>
  (project?.conflicts ?? []).filter(conflict => conflict.open && (key === undefined || conflict.key === key));

// What the person typed for a field, as the server takes it: the head it was made on, so that a change made meanwhile is refused.
export const editBody = (project: Project | null, ref: string, field: Field, value: string) =>
  ({ ref, field, value: value.trim(), ...(project && { base_rev: project.head }) });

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

// The network answers of a file received from someone, as the window lists them: the host, then the answer, who gave it and when.
export const answerRow = (item: NetworkAnswer) => ({
  name: item.host, about: [REPLIES.find(({ reply }) => reply === item.answer)!.label, item.author, dateText(item.answered_at)].join(' · '),
});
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
