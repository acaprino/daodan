// What the run says beside its plan, in words: the pass that refines the graph of the calls, the map of the system, the links between
// the modules, the graph as it is built, the foot of the window, and the events of the journal, which are its chronicle.
import { engineLabel } from './engine.ts';
import { STEPS } from '../pipeline/data.ts';
import { EVENT_LABEL, number, plural } from '../src/words.ts';
import { complete, isOpenedFile, pass } from './snapshot.ts';
import type { Snapshot } from './snapshot.ts';
import type { Links, Mapped, Memory, ModulePhase, RunEvent, Within } from './server.ts';

export type Message = { tone: 'info' | 'warning' | 'error'; title: string; message: string };

const PASS: Record<string, string> = { fresh: 'completato', partial: 'completato in parte', unavailable: 'non disponibile', failed: 'non riuscito', off: 'spento', stopped: 'fermato' };
// The state of the pass that refines the graph of the calls; empty where the run says none.
export function passWord(s: Pick<Snapshot, 'server'>): string {
  const { state } = pass(s);
  return state ? PASS[state] ?? 'in corso' : '';
}

export const gigabytes = (bytes: number) => (bytes / 2 ** 30).toLocaleString('it-IT', { maximumFractionDigits: 1 });
export const memoryWords = ({ free, needed }: Memory) => `Memoria insufficiente: ${gigabytes(free)} GB liberi, ne servono ${gigabytes(needed)}.`;
export const MEMORY_REMEDY = 'chiudi dei programmi e premi «Rianalizza».';

// Why the pass that refines the graph of the calls did not.
export function passAlert(s: Pick<Snapshot, 'server'>): Message | null {
  const p = pass(s), failed = p.state === 'failed';
  if (!failed && p.state !== 'unavailable' && p.state !== 'off') return null;
  return {
    tone: failed ? 'error' : 'warning',
    message: p.memory ? `${memoryWords(p.memory)} Rimedio: ${MEMORY_REMEDY}` : p.reason || 'Nessuna causa registrata.',
    title: failed ? 'Il passaggio che rifinisce il grafo delle chiamate non è riuscito.'
      : 'Il passaggio che rifinisce il grafo delle chiamate non è disponibile.',
  };
}

// The words of an event, with the title of its step from the page of the pipeline (`STEPS`, by `id`).
// An event of no step is the pipeline's: the steps of the page without an id (what comes after, what all share) are none of them.
const titleOf = (id: string | undefined) => (id && STEPS.plan.find(step => step.id === id)?.title) || id || 'Pipeline';
const KIND: Record<string, string> = {
  'step.started': 'avviato', 'step.finished': 'completato', 'step.failed': 'non riuscito', 'step.skipped': 'saltato', 'analyzer.started': 'strumento avviato',
  'analyzer.unavailable': 'strumento non disponibile', 'analyzer.finished': 'strumento completato', gap: 'informazione mancante', 'graph.ready': 'grafo pronto', log: 'nota',
};
export type LogItem = { title: string; detail: string; type: 'error' | 'gap' | ''; at?: string };

// The phases of the modules' run in Kiri, in words: the core says each phase and its data, no sentence (`module_runtime.Progress`,
// `runner.run_and_observe`).
const PHASE: Record<string, string> = {
  planning: 'Preparazione del piano di avvio in Kiri',
  'node-restore': 'Installazione delle dipendenze Node in Kiri',
  'node-generate': 'Esecuzione degli script di installazione delle dipendenze',
  prepare: 'Preparazione di toolchain, dipendenze e prerequisiti in Kiri',
  execute: 'Inizio delle verifiche dell’ambiente Kiri',
  toolchains: 'Installazione delle toolchain in Kiri',
  dependencies: 'Installazione delle dipendenze in Kiri',
  jvm: 'Preparazione del JDK e delle dipendenze JVM in Kiri',
  environment_failed: 'Preparazione dell’ambiente fallita',
  build: 'Build del modulo in Kiri',
  start: 'Avvio del modulo e verifica della disponibilità',
};
// How a module's start ended, for the states of a start that worked (`module_runtime.STARTED`): any other one did not start.
const STARTED: Record<string, string> = {
  ready: 'Modulo disponibile', completed: 'Comando terminato senza errori', running: 'Avviato e ancora in corso alla fine della prova',
  not_verified: 'Avviato, ma i suoi test non lo confermano',
};
const TEST: Record<string, string> = { running: 'Test in corso', passed: 'Test riuscito', failed: 'Test fallito' };
// The step a process of which the kernel killed at the container's memory limit (the phase `memory`, `module_runtime.memory_kills`).
const DURING: Record<string, string> = { build: 'la build', test: 'il test', start: 'l’avvio' };
const listed = (label: string, items: readonly string[] | undefined) => items?.length ? `${label}: ${items.join(', ')}` : '';

// A phase in words, its folder first; undefined for a phase with no words here, which keeps the event's own line.
export function phaseWords(d: ModulePhase): string | undefined {
  const parts: (string | undefined)[] =
    d.phase === 'version' ? [`${d.tool} ${d.version}`]
      : d.phase === 'test' ? [TEST[d.outcome ?? ''], d.path]
        : d.phase === 'memory' ? [`Memoria esaurita durante ${DURING[d.during ?? ''] ?? 'un comando'}: il kernel ha chiuso un processo al limite del container`, d.path]
        : d.phase === 'plan' ? [
          listed('Tecnologie', d.technologies),
          listed('Toolchain', d.toolchains?.map(one => `${one.tool} ${one.version ?? '?'} (${one.declared_in})`)),
          d.dependency_manager ? `Dipendenze tramite ${d.dependency_manager}` : '',
          listed('Servizi', d.services)]
          : d.phase === 'result' ? [
            STARTED[d.state ?? ''] ?? 'Avvio non riuscito',
            Object.entries(d.versions ?? {}).map(([name, version]) => `${name} ${version}`).join(', ')]
            : [PHASE[d.phase ?? '']];
  return parts[0] ? [d.root, ...parts].filter(Boolean).join(' · ') : undefined;
}

// The phases of the container of an analyzer, or of the tests that a recorder observes (`Bus.within`), in words, the folder first.
const ANALYZER: Record<string, string> = { prepare: 'Preparazione degli strumenti e delle dipendenze', execute: 'Ricerca delle chiamate nel codice' };
export function withinWords({ phase, at, root }: Within, step: string): { title: string; since: string } {
  const from = at ? new Date(at) : null;
  const words = step === 'run_and_observe' && phase === 'execute' ? TEST.running : ANALYZER[phase] ?? PHASE[phase] ?? 'Lavoro nel container';
  return {
    title: root && root !== '.' ? `${root} · ${words}` : words,
    since: from && !Number.isNaN(from.getTime()) ? `Fase iniziata alle ${from.toLocaleTimeString('it-IT', { hour: '2-digit', minute: '2-digit' })}` : '',
  };
}

// How far the tool of a phase says it is: how much of the whole, with its percentage, or how much so far where it does not know the
// whole. Null where it says nothing. 100% is all of it: 1839 tests of 1840 are 99%.
const UNIT: Record<string, readonly [one: string, many: string]> = {
  tests: ['test', 'test'], files: ['file', 'file'], tasks: ['task', 'task'], steps: ['passo di build', 'passi di build'], modules: ['modulo', 'moduli'],
  targets: ['target', 'target'], packages: ['pacchetto', 'pacchetti'], bytes: ['MB', 'MB'],
};
export function toolCount({ unit = '', done, total }: Within): { percent: number | null; said: string } | null {
  if (done === undefined) return null;
  const percent = total ? Math.floor(100 * done / total) : null;
  if (unit === 'percent') return { percent, said: `${percent}%` };
  const [one, many] = UNIT[unit] ?? ['', ''], size = (n: number) => (unit === 'bytes' ? Number((n / 1e6).toPrecision(3)) : n);
  return { percent, said: total ? `${number(size(done))} di ${plural(size(total), one, many)}, ${percent}%` : `${plural(size(done), one, many)} finora` };
}

const isModulePhase = (e: RunEvent) => e.step === 'run_and_observe' && e.analyzer === 'app' && !!e.data?.phase;
const said = (e: RunEvent) => (isModulePhase(e) && phaseWords(e.data!)) || e.message;

// The phases of the modules' run the journal holds since the step last began, the oldest first.
function phasesOfRun(s: Pick<Snapshot, 'events' | 'server'>): RunEvent[] {
  const started = s.server?.run?.plan?.steps.find(step => step.id === 'run_and_observe')?.started_at;
  return s.events.filter(event => isModulePhase(event) && event.kind === 'log'
    && (!started || (event.at && Date.parse(event.at) >= Date.parse(started))));
}
// The phase under way, in words. `root`: the folder of what its tool counts, for a phase of every module, which names none.
export function modulePhase(s: Pick<Snapshot, 'events' | 'server'>, root?: string): string | undefined {
  const last = phasesOfRun(s).at(-1);
  return last && said(root && root !== '.' ? { ...last, data: { root, ...last.data } } : last);
}
// The steps of that run that ended with a process killed at the container's memory limit, each once, in words.
export const memoryKills = (s: Pick<Snapshot, 'events' | 'server'>): string[] =>
  [...new Set(phasesOfRun(s).filter(event => event.data?.phase === 'memory').map(said))];

// The events of the run, in words, without the progress and the debug: the journal is a chronicle, the plan says how the steps are.
export function logItems(s: Pick<Snapshot, 'events'>): LogItem[] {
  return s.events.filter(e => e.run || (e.kind !== 'progress' && e.level !== 'debug')).map((e): LogItem => {
    if (e.run) {
      const event = e.event ?? '';
      return { title: EVENT_LABEL[event] || event, detail: e.message, type: /failed/.test(event) ? 'error' : /unavailable/.test(event) ? 'gap' : '', at: e.timestamp };
    }
    const kind = e.kind ?? '', gap = e.data?.gap;
    return {
      title: `${titleOf(e.step)} · ${KIND[kind] || kind}${e.analyzer && kind !== 'gap' ? ' · ' + e.analyzer : ''}`,
      detail: kind === 'gap' ? (gap?.detail || e.message) + (gap?.remedy ? ' Rimedio: ' + gap.remedy : '')
        : kind === 'analyzer.unavailable' ? e.data?.cause || e.message
          : kind === 'step.finished' && e.data?.outputs ? 'Scritti: ' + e.data.outputs.join(', ')
            : kind === 'step.started' && e.data?.inputs ? 'Legge: ' + e.data.inputs.join(', ') : said(e),
      type: e.level === 'error' ? 'error' : kind === 'gap' || e.level === 'warning' ? 'gap' : '', at: e.at,
    };
  });
}

const MAPPED: Record<string, string> = {
  running: 'Mappatura del sistema in corso', failed: 'Mappatura del sistema interrotta',
  no_engine: 'Mappatura in attesa di un motore', done: 'Mappa del sistema registrata',
};
// The map of the system: what is said of it is the server's state, from the stream.
export function mapNotice(s: Pick<Snapshot, 'server'>): Message | null {
  const map = s.server?.mapped;
  if (!map) return null;
  const review: NonNullable<Mapped['needs_review']> = map.needs_review ?? {};
  const counts = [
    review.nodes?.count && plural(review.nodes.count, 'nodo', 'nodi'),
    review.flows?.count && plural(review.flows.count, 'flusso', 'flussi'),
    review.refused_proposals?.count && plural(review.refused_proposals.count, 'proposta rifiutata', 'proposte rifiutate'),
  ].filter(Boolean);
  const partial = counts.length > 0 || map.state === 'incomplete';
  const title = partial ? 'Mappa del sistema parziale' : MAPPED[map.state];
  if (!title) return null;
  const cause = map.cause === 'the recorded map still has stale or incomplete records'
    ? 'Alcune prove sono incomplete o si riferiscono a una revisione precedente.' : map.cause;
  return { tone: partial || map.state === 'no_engine' ? 'warning' : map.state === 'failed' ? 'error' : 'info', title,
    message: [counts.length > 0 && `Da verificare: ${counts.join(', ')}.`, cause].filter(Boolean).join(' ') };
}

const LINKS: Record<string, string> = {
  idle: 'Non ancora collegate: il motore scrive le regole del progetto, Daodan le applica e decide ogni collegamento.',
  running: 'In corso: il motore scrive le regole, Daodan le applica e gli rimanda quello che resta scollegato.',
  done: 'Collegate da Daodan con le regole del progetto.', failed: 'Non collegate.', no_engine: 'Nessun motore scelto.',
};
// The links between modules: the engine writes the project's link rules, the machine applies them and decides every link.
// `reason` is why they cannot be looked for now, and it is in the message too.
export function linksNote(s: Pick<Snapshot, 'server'>): Message & { running: boolean; reason: string } {
  const l: Links = s.server?.links ?? { state: 'idle' };
  const busy = (s.server?.run?.plan?.steps ?? []).some(step => step.state === 'running') || s.server?.mapped?.state === 'running';
  const reason = isOpenedFile(s) ? 'File .daodan aperto senza analisi attiva.'
    : !s.server?.engine?.engine ? 'Scegli e salva prima un motore.'
    : busy ? 'L’analisi è in corso: puoi collegare le chiamate quando finisce.' : '';
  const counts = l.state === 'done' && l.routes
    ? [plural(l.routes.called, 'chiamata', 'chiamate'), plural(l.routes.offered, 'rotta', 'rotte'), plural(l.routes.linked, 'collegata', 'collegate'),
      plural(l.gaps ?? 0, 'informazione mancante', 'informazioni mancanti'), ...(l.stores ? [plural(l.stores, 'archivio', 'archivi')] : [])].join(', ') + '.'
    : '';
  return { tone: l.state === 'failed' ? 'error' : 'info', title: 'Chiamate fra i moduli', running: l.state === 'running', reason,
    message: [LINKS[l.state] ?? l.state, counts, l.state === 'failed' && l.cause, reason].filter(Boolean).join(' ') };
}

// How the graph is being built: read, written by the pipeline, or not yet.
export function buildStatus(s: Pick<Snapshot, 'server' | 'events' | 'graphLoading'>): string {
  if (s.graphLoading) return 'Lettura del grafo…';
  if (s.events.some(e => !e.run && e.kind === 'graph.ready')) return 'Grafo del codice scritto';
  return complete(s) ? 'Costruzione conclusa' : 'Costruzione in corso';
}

// The foot: where the service is, and the engine.
export function serviceLine(s: Pick<Snapshot, 'server' | 'serverError'>): string {
  const engine = s.server?.engine?.engine;
  return [s.serverError ? 'Server non raggiungibile' : s.server ? 'App locale' : 'Lettura dello stato del server…',
    engine ? `Motore: ${engineLabel(engine)}` : 'Motore non scelto'].join(' · ');
}
