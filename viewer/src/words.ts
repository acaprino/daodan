// Daodan's Italian words: Sigrid's components and Imago's shell speak Italian from `lang: 'it'`, so `WORDS` overrides
// only the terms Daodan says its own way (steps as «passo», the map's graph controls, and steering for the analysis);
// below are the model's closed lists, how things are counted, and what is said of what failed.
import type { WordsOverride } from '@acaprino/sigrid';
import type { FlowRelation, NodeSources, ViewGap } from './projection.ts';

const risks = new Map([['High', 'alto'], ['Medium', 'medio'], ['Low', 'basso'], ['Informational', 'informativo']]);

export function passiveSummary(report: NonNullable<NodeSources['passive']>): string {
  const counts = [...risks].filter(([key]) => report.counts[key]).map(([key, label]) => `${label} ${report.counts[key]}`);
  const complete = report.coverage === 'complete';
  return [complete ? 'Analisi passiva completa' : 'Analisi passiva incompleta',
    ...counts, !counts.length && complete && 'nessun avviso',
    report.alert_without_entry > 0 && `${report.alert_without_entry} senza ingresso univoco`].filter(Boolean).join(' · ');
}

export const passiveAlert = (alert: NonNullable<NodeSources['alerts']>[number]) =>
  `ZAP ${alert.rule} · ${alert.name} · rischio ${risks.get(alert.risk) ?? alert.risk} · ${alert.method} ${alert.url}`;

export const WORDS: WordsOverride = {
  steps: {
    done: 'completato', current: 'passo attuale', upcoming: 'da fare', error: 'non riuscito', running: 'in corso', skipped: 'non eseguito',
    summary: (position, total) => `Passo ${position} di ${total}`,
    retry: 'Riprova da qui',
  },
  graph: {
    view: 'Vista', zoomIn: 'Ingrandisci', zoomOut: 'Riduci', fit: 'Inquadra tutto', roleDescription: 'grafo', external: 'esterno',
    hides: (item, count) => `${item}, contiene ${count === 1 ? 'un elemento' : `${count} elementi`}`,
    chosenToo: item => `scelto con ${item}`,
    leadsTo: items => `porta a ${items.join(', ')}`, comesFrom: items => `arriva da ${items.join(', ')}`,
    open: item => `Apri ${item}`, close: item => `Chiudi ${item}`,
    holds: (item, count) => `${item}, aperto, contiene ${count === 1 ? 'un elemento' : `${count} elementi`}`, inGroup: group => `in ${group}`,
    resetLayout: 'Riordina', moveKeys: 'Alt e una freccia lo spostano', moved: (item, x, y) => `${item} spostato a ${x}, ${y}`,
    moreSteps: count => `+${count}`,
    onPath: (item, steps) => `${item}, ${steps.length === 1 ? `passo ${steps[0]}` : `passi ${steps.slice(0, -1).join(', ')} e ${steps[steps.length - 1]}`}`,
    line: (item, way, label) => `${label ? `${label}, ` : ''}${way === 'to' ? 'verso' : way === 'from' ? 'da' : 'con'} ${item}`,
    lineName: (from, to, both, label) => `${from} ${both ? 'e' : 'verso'} ${to}${label ? `, ${label}` : ''}`,
  },
  steering: {
    plan: 'Piano', queue: 'In attesa del prossimo passo', field: 'Guida l’analisi', placeholder: 'Indicazioni per il prossimo passo…',
    send: 'Accoda per il prossimo passo', now: 'Subito', nowOf: note => `Applica subito: ${note}`, remove: note => `Rimuovi: ${note}`,
    pause: 'Pausa', resume: 'Riprendi', ended: 'L’analisi è terminata', running: 'in corso', paused: 'in pausa', done: 'completata',
    hint: key => `Invio accoda per il prossimo passo, ${key} applica subito`, note: 'Nota',
    queued: 'Accodata per il prossimo passo', applied: 'Applicata al passo in corso', removed: 'Rimossa dalla coda',
    taken: step => `Una nota è stata presa dal passo ${step}`,
  },
};

// -- counting ----------------------------------------------------------------------------------------------------------

export const number = (n: number | null | undefined) => Number(n || 0).toLocaleString('it-IT');
// «1 passo», «8 passi».
export const plural = (n: number, one: string, many: string) => `${number(n)} ${Number(n) === 1 ? one : many}`;

// The row that opens the rest of a long list: «1 altro passo», «Altri 3 passi».
const rest = (n: number, one: string, many: string, other: 'altro' | 'altra' = 'altro') =>
  (n === 1 ? `1 ${other} ${one}` : `${other === 'altra' ? 'Altre' : 'Altri'} ${number(n)} ${many}`);
export const MORE = {
  steps: (n: number) => rest(n, 'passo', 'passi'),
  flows: (n: number) => rest(n, 'flusso', 'flussi'),
  links: (n: number) => rest(n, 'relazione', 'relazioni', 'altra'),
  evidence: (n: number) => rest(n, 'evidenza', 'evidenze', 'altra'),
  files: (n: number) => rest(n, 'file', 'file'),
  symbols: (n: number) => rest(n, 'simbolo', 'simboli'),
  calls: (n: number) => rest(n, 'chiamata', 'chiamate', 'altra'),
  relations: (n: number) => rest(n, 'relazione', 'relazioni', 'altra'),
  events: (n: number) => rest(n, 'evento', 'eventi'),
  hosts: (n: number) => rest(n, 'host', 'host'),
  uncertain: (n: number) => rest(n, 'relazione incerta', 'relazioni incerte', 'altra'),
};

// -- the model's closed lists ------------------------------------------------------------------------------------------
// A name that is not here is shown as the server wrote it.

export const TYPE_LABEL: Record<string, string> = {
  component: 'componente', feature: 'funzionalità', external: 'esterno', build: 'unità di build', directory: 'cartella',
  file: 'file', symbol: 'simbolo', store: 'dato', group: 'gruppo', more: 'gruppo', virtual: 'fuori dalle unità di build',
  dispositivo: 'dispositivo', applicazione: 'applicazione', schermata: 'schermata',
};
export const SURFACE_LABEL: Record<string, string> = {
  web: 'Web', webview: 'WebView', desktop: 'Desktop', tui: 'Terminale', android: 'Android', ios: 'iOS', windows: 'Windows',
};
export const UI_KIND_LABEL: Record<string, string> = {
  app: 'applicazione', docs: 'documentazione', workbench: 'workbench',
};
export const STATUS_LABEL: Record<string, string> = { confirmed: 'confermato', inferred: 'inferito', incomplete: 'incompleto', proposed: 'proposto' };
export const FRESHNESS_LABEL: Record<string, string> = {
  fresh: 'scheda aggiornata', stale_body: 'scheda da rileggere: corpo cambiato', stale_interface: 'scheda da rileggere: interfaccia cambiata',
  stale_callee: 'scheda da rileggere: chiamati cambiati', orphan: 'scheda orfana', uncovered: 'senza scheda',
};
export const PROVENANCE_LABEL: Record<string, string> = {
  build: 'strumento di build', declared: 'dichiarato dal progetto', proposed: 'proposto dal modello', virtual: 'nessuno strumento di build lo nomina',
  registry: 'registro delle tecnologie', ui: 'rilevazione UI', analysis: 'analisi', manual: 'modifica manuale',
  model: 'proposta dell’IA', run: 'esecuzione', reference: 'progetto di riferimento', resolution: 'risoluzione',
};
const MODULE_LABEL: Record<string, string> = {
  module: 'modulo', support: 'supporto', app: 'applicazione', service: 'servizio', worker: 'worker',
  cli: 'riga di comando', library: 'libreria', plugin: 'plugin', workspace: 'workspace', config: 'configurazione',
  tooling: 'strumenti', test: 'test', benchmark: 'benchmark', example: 'esempio', docs: 'documentazione',
};

// Keep the source of a node distinct from the people and tools responsible for individual fields.
export function sourceFacts(thing: NodeSources, fallback?: string) {
  const facts: { name: string; value: string }[] = [];
  const origin = thing.provenance ? PROVENANCE_LABEL[thing.provenance] ?? thing.provenance : fallback;
  if (origin) facts.push({ name: 'Provenienza', value: origin });
  if (thing.generators?.length) facts.push({ name: 'Rilevata da', value: thing.generators.map(
    generator => generator === 'model' ? 'IA' : PROVENANCE_LABEL[generator] ?? generator).join(', ') });
  const fields = thing.field_provenance;
  if (!fields) return facts;
  for (const [key, name] of [['name', 'Nome scelto da'], ['description', 'Descrizione di']]) {
    const author = fields[key]?.author;
    if (author) facts.push({ name, value: author });
  }
  // A confirmation stands beside who wrote the value, by hand or the analysis: it never takes their place.
  for (const [key, name] of [['name', 'Nome confermato da'], ['description', 'Descrizione confermata da']]) {
    const confirmed = fields[key]?.confirmed_by;
    if (confirmed) facts.push({ name, value: confirmed });
  }
  const add = (key: string, name: string, value?: string) => {
    const source = fields[key];
    if (!source || !value) return;
    const who = source.author || PROVENANCE_LABEL[source.origin] || source.origin;
    facts.push({ name, value: [value, who].filter(Boolean).join(' · ') });
  };
  if (thing.module_category) add('module_category', 'Categoria', MODULE_LABEL[thing.module_category] ?? thing.module_category);
  if (thing.module_kind) add('module_kind', 'Tipo di modulo', MODULE_LABEL[thing.module_kind] ?? thing.module_kind);
  if (thing.surfaces) add('surfaces', 'Superfici', thing.surfaces.map(s => SURFACE_LABEL[s] ?? s).join(', ') || 'nessuna');
  if (typeof thing.runnable === 'boolean') add('runnable', 'Avviabile', thing.runnable ? 'sì' : 'no');
  return facts;
}
export const ENTRY_LABEL: Record<string, string> = { azione: 'azione dell\'utente', rotta: 'rotta', 'lavoro pianificato': 'lavoro pianificato' };
// The categories of the technology registry.
export const CATEGORY_LABEL: Record<string, string> = { framework: 'framework', library: 'libreria', service: 'servizio', tool: 'strumento' };

// What a line does, from where it starts.
export const LINK_LABEL: Record<string, string> = {
  chiama: 'chiama', scrive: 'scrive', legge: 'legge', attiva: 'attiva', usa: 'usa', trasferisce: 'trasferisce',
  'stessa informazione': 'stessa informazione', on: 'gira su', triggers: 'attiva',
  imports: 'importa', calls: 'chiama', uses: 'usa', declares: 'dichiara', reads: 'legge', writes: 'scrive', route: 'rotta',
};
// Imported maps use Italian verbs alongside the analyser's keys. Count each occurrence once, under a single kind.
const KIND: Record<string, string> = { chiama: 'calls', usa: 'uses', legge: 'reads', scrive: 'writes', attiva: 'triggers' };
export const relationKind = (kind: string) => KIND[kind] ?? kind;
export function byKind(counts: Record<string, number>) {
  const sums = new Map<string, number>();
  for (const [kind, count] of Object.entries(counts)) {
    const key = relationKind(kind);
    sums.set(key, (sums.get(key) ?? 0) + count);
  }
  return sums;
}
// How many of each kind a relation counts: «2 chiamate, 1 import».
const RELATIONS: Record<string, [string, string]> = {
  calls: ['chiamata', 'chiamate'], imports: ['import', 'import'], uses: ['utilizzo', 'utilizzi'], reads: ['lettura', 'letture'], writes: ['scrittura', 'scritture'],
  route: ['rotta', 'rotte'],
  declares: ['dichiarazione', 'dichiarazioni'], on: ['esecuzione su', 'esecuzioni su'], triggers: ['attivazione', 'attivazioni'],
};
export const relationCounts = (counts: Record<string, number>) => [...byKind(counts)].map(([kind, count]) =>
  (RELATIONS[kind] ? plural(count, ...RELATIONS[kind]) : `${kind}: ${number(count)}`)).join(', ');

const PROOF: Record<string, string> = { observed: 'osservata in esecuzione', uncertain: 'incerta', declared: 'dichiarata' };
// What proves a relation or a step, where it is not the code alone.
export function proofLabel(status: string | undefined, conflict = false, generators?: string[]): string {
  const sources = status === 'confirmed' && generators?.includes('run')
    ? 'dal codice, con osservazioni in esecuzione' : '';
  return [PROOF[status ?? ''] ?? '', conflict && 'destinazioni in conflitto', sources,
    // A rule applied to the code gives a confirmed link, a model's own answer an inferred relation.
    generators?.includes('model') && (status === 'inferred' ? PROVENANCE_LABEL.model : 'regola proposta da IA')].filter(Boolean).join(' · ');
}

export function stepProofLabel(relation: FlowRelation): string {
  const uncertain = relation.handler_confidence === 'uncertain' || relation.confidence === 'uncertain';
  const observed = relation.grades?.includes('observed') || relation.origin === 'osservato'
    || relation.handler_confidence === 'observed' || relation.confidence === 'observed';
  if (!uncertain && !relation.conflict && observed && relation.route?.length) {
    return 'richiesta inviata, esito sul server da verificare';
  }
  const proof = uncertain ? 'uncertain' : observed ? 'observed' : relation.confidence;
  return proofLabel(proof, relation.conflict, relation.generators);
}

export function gapDescription(gap: ViewGap): string {
  return [gap.source, gap.site && !gap.reason.includes(gap.site) && gap.site, gap.reason,
    gap.cause && !gap.reason.includes(gap.cause) && gap.cause,
    gap.candidates?.length && `Possibili destinazioni · ${gap.candidates.join(', ')}`,
    gap.remedy && `Rimedio · ${gap.remedy}`].filter(Boolean).join(' · ');
}

// The events of a run's own journal.
export const EVENT_LABEL: Record<string, string> = {
  run_created: 'Run creato', run_resumed: 'Run ripreso', run_stopped: 'Run fermato', run_published: 'Run pubblicato',
  phase_started: 'Fase avviata', phase_completed: 'Fase completata', blocked: 'Run bloccato',
  engine_started: 'Passaggio del grafo avviato', engine_unavailable: 'Passaggio del grafo non disponibile',
  engine_failed: 'Passaggio del grafo interrotto', engine_stopped: 'Passaggio del grafo fermato',
  index_failed: 'Indice lessicale non costruito', index_refreshed: 'Indice lessicale aggiornato',
  modules_failed: 'Grafo dei moduli non costruito', modules_proposed: 'Moduli proposti', modules_refreshed: 'Grafo dei moduli aggiornato',
};

// -- what failed -------------------------------------------------------------------------------------------------------

export const FAILURE = {
  busy: 'Daodan è occupato', retried: 'Daodan è occupato, riprovo', unanswered: 'il server non risponde',
  refused: 'il server rifiuta la richiesta: riapri la pagina dall\'indirizzo che Daodan ti ha dato',
  status: (status: number) => `il server ha risposto ${status}`,
  layoutEmpty: 'la disposizione è vuota', layoutSlow: (ms: number) => `la disposizione ha richiesto più di ${ms} ms`,
};
// Why a file or an answer holds no export.
export const NO_EXPORT = {
  json: 'non è JSON', object: 'non è un oggetto JSON', entity: 'un\'entità non ha ref o type', membership: 'un\'appartenenza',
  schema: (schema: unknown) => (schema === undefined ? 'non dice il suo schema' : `schema sconosciuto: ${String(schema)}`),
  list: (field: string) => `«${field}» non è un elenco`,
  unknown: (owner: string, ref: unknown) => `${owner} nomina un'entità sconosciuta: ${String(ref)}`,
  view: (view: unknown) => `vista sconosciuta: ${String(view)}`,
};
