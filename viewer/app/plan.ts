// The plan of the run, in words: its steps for the path, the actions of each, the one under way, what is missing and the status row.
// All of it is read from the server's state (`run.plan`, the one `codebase_map_status` gives): the order and the presence of the
// steps are the plan's, their words are those of the page of the pipeline (`STEPS`, by `id`), and nothing is counted from the events.
import type { BadgeTone, IconName } from '@acaprino/sigrid/primitives';
import { STEPS } from '../pipeline/data.ts';
import { gapDescription, number, plural } from '../src/words.ts';
import { isPreparing, preparation } from './repository.ts';
import { MEMORY_REMEDY, memoryWords, modulePhase, passAlert, passWord, toolCount, withinWords } from './notices.ts';
import type { CommandKind, Plan, PlanAction, PlanStep, Policy } from './server.ts';
import { complete, ctx, isOpenedFile, pass, slug } from './snapshot.ts';
import type { Snapshot } from './snapshot.ts';

type Run = Pick<Snapshot, 'server'>;
const WORDS = new Map(STEPS.plan.flatMap(step => (step.id ? [[step.id, step] as const] : [])));

export const planOf = (s: Run): Plan | null => s.server?.run?.plan ?? null;
// What a step does for the person; the page of the pipeline, for who works on it, says how.
const WHAT: Record<string, string> = {
  list_files: 'Trova tutti i file del progetto e riconosce il linguaggio di ognuno.',
  read_code: 'Legge i file di codice e ne ricava funzioni, classi, import e chiamate.',
  recognize_stack: 'Riconosce framework, librerie, servizi e strumenti, e dove sono usati.',
  find_modules: 'Ricava i moduli e le loro dipendenze dagli strumenti di build, e i comandi per provare e avviare il progetto.',
  find_entry_points: 'Trova da dove parte il programma: rotte, comandi, attività pianificate.',
  link_calls: 'Collega ogni chiamata alla funzione o alla rotta che raggiunge.',
  run_and_observe: 'Esegue test e app nel container e registra le chiamate reali.',
  check_dependencies: 'Confronta le dipendenze raccolte con gli avvisi del catalogo locale.',
  assemble_graph: 'Unisce i risultati e segnala che cosa manca.',
};
// The title of a step and what it does; a step there are no words for is named by its id.
export const wordsOf = (id: string) => ({ title: WORDS.get(id)?.title ?? id, what: WHAT[id] ?? WORDS.get(id)?.what ?? '' });

// How `Steps` draws a step: it has no `pending` and no `failed`.
export type PathStatus = 'done' | 'running' | 'todo' | 'skipped' | 'error';
const STATUS: Record<PlanStep['state'], PathStatus> = { pending: 'todo', running: 'running', done: 'done', failed: 'error', skipped: 'skipped' };
export const UP_TO_DATE = 'Già aggiornata';
// A skipped step is up to date, unless it says why it ran nothing (`run_and_observe` with no command chosen): then it was left out.
export const LEFT_OUT = 'Saltata';
const NOT_RUN = 'Non eseguita';  // as well as what still waited when the analysis ended
const SAID: Record<PlanStep['state'], string> = { pending: 'In attesa', running: 'In corso', done: 'Completata', failed: 'Non riuscita', skipped: UP_TO_DATE };
const TONE: Record<PathStatus, BadgeTone | undefined> = { error: 'danger', running: 'info', done: 'success', skipped: 'success', todo: undefined };

// How long from one time of the plan to another, or to `now` where it has no end; empty where there is no start.
export function duration(from: string | undefined, to: string | undefined, now: number): string {
  const seconds = Math.round(((to ? Date.parse(to) : now) - (from ? Date.parse(from) : NaN)) / 1000);
  if (!(seconds >= 0)) return '';
  if (seconds < 60) return `${seconds} s`;
  if (seconds < 3600) return `${Math.floor(seconds / 60)} min ${seconds % 60} s`;
  const hours = Math.floor(seconds / 3600), minutes = Math.floor((seconds % 3600) / 60);
  return minutes ? `${hours} h ${minutes} min` : `${hours} h`;
}

// The person turned the Linux machine off (`STOPPED` of daodan/core/app.py): what was under way did not fail by itself.
export const turnedOff = ({ cause }: Pick<PlanStep, 'cause'>) => cause === 'the analysis was stopped: the person turned the Linux machine off';
export const STOPPED = 'Fermata';
const cause = (entry: Pick<PlanStep, 'cause' | 'remedy'> & Pick<PlanAction, 'memory'>) =>
  (turnedOff(entry) ? ['Hai spento la macchina Linux. Per rifare l’analisi premi «Rianalizza».']
    : entry.memory ? [memoryWords(entry.memory), `Rimedio: ${MEMORY_REMEDY}`] : [entry.cause, entry.remedy && `Rimedio: ${entry.remedy}`]).filter(Boolean).join(' · ');

// A step that ended says how its actions did: all of them, some, or none.
const PARTLY = 'Completata in parte';
const OUTCOME = { total: 'Esito totale', partial: 'Esito parziale', none: 'Esito nullo' };
function ended(step: PlanStep, actions: readonly PlanAction[]): { status: PathStatus; said: string; why: string; tone: BadgeTone | undefined } | null {
  if (turnedOff(step)) return { status: 'todo', said: STOPPED, why: cause(step), tone: 'warning' };
  if (step.requested === false && step.state === 'skipped') return { status: 'skipped', said: NOT_RUN, why: 'Analisi dinamica disattivata.', tone: undefined };
  if (step.state === 'done' && step.security) {
    const { state, findings, registry } = step.security;
    if (state === 'unavailable') return { status: 'done', said: 'Verifica non disponibile', why: '', tone: 'warning' };
    if (findings) return { status: 'done', said: plural(findings, 'segnalazione', 'segnalazioni'), why: '', tone: 'danger' };
    if (registry) return { status: 'done', said: 'Avvisi sui tag npm', why: '', tone: 'warning' };
    if (state === 'partial') return { status: 'done', said: 'Verifica parziale', why: '', tone: 'warning' };
  }
  if (step.state === 'done' && step.outcome) {
    if (step.outcome === 'none') return { status: 'error', said: OUTCOME.none, why: step.cause ?? '', tone: 'danger' };
    if (step.outcome === 'partial') return { status: 'done', said: PARTLY, why: '', tone: 'warning' };
    return { status: 'done', said: SAID.done, why: '', tone: 'success' };
  }
  const own = step.state === 'done' ? actions.filter(action => action.step === step.id) : [];
  if (!own.some(action => action.state === 'failed' || action.state === 'not_possible')) return null;
  return own.some(action => action.state === 'done' || action.state === 'skipped')
    ? { status: 'done', said: PARTLY, why: '', tone: 'warning' }
    : { status: 'error', said: SAID.failed, why: 'Nessuna azione del passo è riuscita.', tone: TONE.error };
}

export type StepRow = {
  id: string; label: string; what: string; status: PathStatus; note: string; time: string;
  count: string; progress: number | undefined;  // `done/total` and 0-100 progress while the step runs
  said: string; tone: BadgeTone | undefined;  // its state in a word, and the tone of its badge
  brief: string;  // its state in the list of the steps, with how far the one under way is; never why
  why: string;  // why it failed or was left out, and what to do: its cause and remedy
};
// The steps of the plan, in its order: the state for `Steps`, a note (why one failed or was left out, that one is up to date, how far the
// one under way is), its progress (0-100) and its time.
export function planSteps(s: Run, now = Date.now()): StepRow[] {
  const progress = s.server?.run?.progress;
  return (planOf(s)?.steps ?? []).map((step): StepRow => {
    const { title, what } = wordsOf(step.id);
    // Once its counted actions are over, what a step still does is not in the count: it is under way with no number.
    const hasProgress = step.state === 'running' && progress?.step === step.id && progress.done < progress.total;
    const count = hasProgress && progress ? `${progress.done}/${progress.total}` : '';
    const stepProgress = hasProgress && progress ? Math.max(0, Math.min(100, Math.round(100 * progress.done / progress.total))) : undefined;
    const far = count ? ` · ${count}` : '';
    const left = step.state === 'skipped' && Boolean(step.cause), plain = STATUS[step.state] ?? 'todo';
    const { status, said, why, tone } = ended(step, planOf(s)?.actions ?? []) ?? {
      status: plain, said: left ? LEFT_OUT : step.state === 'pending' && complete(s) ? NOT_RUN : SAID[step.state],
      why: step.state === 'failed' || left ? cause(step) : '', tone: left ? undefined : TONE[plain],
    };
    return { id: step.id, label: title, what, status, note: [said + far, why].filter(Boolean).join(' · '), brief: said + far, said, why, tone,
      count, progress: stepProgress, time: step.started_at && (step.ended_at || step.state === 'running') ? duration(step.started_at, step.ended_at, now) : '' };
  });
}

// What an action does, by its kind (the closed list `plan.ACTIONS`), with what it is on.
const languages = (action: PlanAction) => action.target.languages?.join(', ') || 'file senza linguaggio';
const KIND: Record<PlanAction['kind'], (action: PlanAction) => string> = {
  read: action => `Lettura del codice: ${languages(action)}`,
  recognize: () => 'Riconoscimento delle tecnologie',
  model: action => `Modello di build: ${action.target.source ?? ''}`,
  entries: action => `Punti di ingresso: ${action.target.source ?? ''}`,
  resolve: action => `Chiamate: ${languages(action)}`,
  observe: action => `Esecuzione dei test: ${languages(action)}`,
  explore: action => action.target.surface === null ? `Avvio del servizio in ${action.target.root}` : `Esplorazione dell’app in ${action.target.root ?? ''}`,
  assemble: () => 'Unione dei grafi',
  security: () => 'Controllo delle dipendenze',
};
const ACTION_STATE: Record<PlanAction['state'], [string, BadgeTone | undefined]> = {
  pending: ['In attesa', undefined], running: ['In corso', 'info'], done: ['Fatta', 'success'], failed: ['Non riuscita', 'danger'],
  skipped: [UP_TO_DATE, 'success'], not_possible: ['Non possibile', 'warning'], awaiting_approval: ['Attende la tua risposta', 'warning'],
};
// A revision has no live plan. Use only what the analysis recorded for it.
export function recordedStep(step: PlanStep) {
  const result = (item: Pick<PlanStep, 'outcome' | 'reused'>, fallback: string) =>
    [item.outcome ? OUTCOME[item.outcome] : fallback, item.reused && 'Risultato riutilizzato'].filter(Boolean).join(' · ');
  const off = step.requested === false && step.state === 'skipped';
  const status = off ? 'Non eseguita per scelta' : result(step, SAID[step.state]);
  const details = [
    !off && cause(step),
    ...step.actions?.map(action => [action.id.slice(step.id.length + 1), off ? 'Non eseguita' :
      result(action, ACTION_STATE[action.state]?.[0] ?? action.state), !off && cause(action)].filter(Boolean).join(' · ')) ?? [],
    ...step.work?.flatMap(run => [
      [run.root, run.runner ?? run.target ?? run.analyzer, run.declared_in, result(run, run.state),
        run.state === 'no_longer_offered' ? 'Comando non più disponibile' : run.state === 'not_planned' ? 'Non pianificato' :
          run.state === 'not_started' ? 'Avvio non riuscito' :
          run.outcome !== 'total' && run.state].filter(Boolean).join(' · '),
      ...run.tests?.map(check => [run.root, 'Test prima dell’avvio', check.path,
        { passed: 'Superato', failed: 'Fallito', not_run: 'Non eseguito' }[check.state],
        check.exit !== undefined && `Codice di uscita ${check.exit}`].filter(Boolean).join(' · ')) ?? [],
    ]) ?? [],
    ...step.problems?.map(problem => [problem.analyzer, problem.language, problem.kind, cause(problem)].filter(Boolean).join(' · ')) ?? [],
  ];
  return { name: [wordsOf(step.id).title, step.requested === true && 'Richiesta', status].filter(Boolean).join(' · '),
    about: [...new Set(details.filter(Boolean))].join('\n') };
}
// The command an app is explored with, where the person or the assistant stated it.
const STATED: Record<NonNullable<PlanAction['grade']>, string> = { confermato: 'Comando confermato da te', proposto: 'Comando proposto dall’assistente' };

export type ActionRow = {
  id: string; step: string; title: string; detail: string; state: string; tone?: BadgeTone; facts: string[]; note: string; hosts: string[];
  waiting: boolean;  // it waits for the person's answer on its hosts, in the drawer of the requests
  command: string;  // who stated the command it runs, or nothing
  // The kind and the folder the window of the commands opens on from it: an app's start in its folder, the tests from the root (an
  // observer's action is of every folder its language has). Null for an action that runs no command of the project.
  commandAt: { kind: CommandKind; root: string } | null;
};
// An action in words: what it does, the tool or the adapter, its state, the three facts of where it runs, and why it cannot.
export function actionRow(action: PlanAction): ActionRow {
  const adapter = action.id.startsWith(action.step + ':') ? action.id.slice(action.step.length + 1) : '';
  const tools = action.tools?.length ? action.tools.join(', ') : adapter;
  const [state, tone] = action.state === 'skipped' && action.cause ? [NOT_RUN, undefined] as const
    : turnedOff(action) ? [STOPPED, 'warning'] as const
    : action.state === 'done' && action.outcome === 'partial' ? [PARTLY, 'warning'] as const
    : action.state === 'done' && action.outcome === 'none' ? [OUTCOME.none, 'danger'] as const
    : ACTION_STATE[action.state] ?? [action.state, undefined];
  const files = action.target.files !== undefined ? plural(action.target.files, 'file', 'file')
    : action.target.technologies !== undefined ? plural(action.target.technologies, 'tecnologia', 'tecnologie') : '';
  const waiting = action.state === 'awaiting_approval';
  return {
    id: action.id, step: action.step, title: KIND[action.kind]?.(action) ?? action.id, detail: [tools, files].filter(Boolean).join(' · '),
    state, tone, waiting, hosts: action.hosts ?? [],
    command: action.grade ? STATED[action.grade] ?? '' : '',
    commandAt: action.kind === 'explore' ? { kind: 'starts', root: action.target.root ?? '.' } : action.kind === 'observe' ? { kind: 'tests', root: '.' } : null,
    facts: [
      action.project_code ? 'Esegue il codice del progetto' : 'Non esegue il codice del progetto',
      action.container ? 'Nel container' : 'Sull’host, senza eseguire nulla',
      action.container ? 'Rete dietro il firewall di Daodan' : 'Nessuna rete',  // every phase of a container run (T1.F.3)
    ],
    note: waiting ? `Host da approvare: ${(action.hosts ?? []).join(', ')}` : action.state === 'failed' || action.state === 'not_possible' ? cause(action) : '',
  };
}
export const actionsOf = (s: Run, step: string): ActionRow[] => (planOf(s)?.actions ?? []).filter(action => action.step === step).map(actionRow);

// What a step under way does now, and how far it is at the finest level there is: what its tool counts in the container (`said`), else no
// number. The step's own count is of its actions (`planSteps`), so it is none of theirs. Whether the container works or stands still is
// said beside it, whatever the level (`machineWork`). A phase of the modules' run is said in place of the action, of which there is one
// for each app.
export type UnderWay = { title: string; percent: number | null; said?: string; phase?: { title: string; since: string } };
export function underWay(s: Run & Pick<Snapshot, 'events'>, step: string): UnderWay | null {
  if (!planSteps(s).some(row => row.id === step && row.status === 'running')) return null;
  const last = s.server?.run?.progress, progress = last?.step === step ? last : null, within = progress?.within, actions = planOf(s)?.actions ?? [];
  // A tool that asked for a host keeps its container while the person has not answered: its action is the one the progress names.
  const action = actions.find(one => one.step === step && one.state === 'running')
    ?? actions.find(one => one.state === 'awaiting_approval' && one.id === `${step}:${progress?.analyzer}`);
  const started = step === 'run_and_observe' ? modulePhase(s, within?.root) : undefined;
  const title = started || (action && actionRow(action).title);
  if (!title) return null;
  return { title, ...((within && toolCount(within)) ?? { percent: null }), ...(within && !started && { phase: withinWords(within, step) }) };
}

// What the run says it does not know: the plan's gaps, why a step or an action failed or cannot be done, the pass of the graph of the
// calls, and the graph's own. None comes from the events.
export type GapRow = { what: string; detail: string; line: string };
const GAP: Record<string, string> = { 'no-analyzer': 'Linguaggio non supportato', 'no-observer': 'Esecuzione non osservabile', download_size_unknown: 'Dimensione dei download' };
export function gapRows(s: Run & Pick<Snapshot, 'graph'>): GapRow[] {
  const plan = planOf(s), rows: GapRow[] = [];
  const alone = (what: string, detail: string) => rows.push({ what, detail, line: detail });
  const named = (what: string, detail: string) => rows.push({ what, detail, line: `${what}: ${detail}` });
  const security = plan?.steps.find(step => step.state === 'done' && step.security)?.security;
  if (security && security.state !== 'ready') named('Sicurezza dipendenze',
    security.state === 'partial' ? 'Copertura parziale' : 'Verifica non disponibile');
  for (const gap of plan?.gaps ?? []) alone(GAP[gap.kind] ?? 'Analisi', gapDescription({ reason: gap.detail || gap.kind, remedy: gap.remedy }));
  for (const step of plan?.steps ?? []) if (step.state === 'failed') named(wordsOf(step.id).title, cause(step) || 'non riuscita');
  for (const action of plan?.actions ?? []) {
    if (action.state === 'failed' || action.state === 'not_possible') named(actionRow(action).title, cause(action) || actionRow(action).state);
  }
  const { memory, reason } = pass(s);
  if (passAlert(s)) named('Grafo delle chiamate non rifinito', memory ? memoryWords(memory) : reason || passWord(s));
  if (s.graph?.unassigned.count) alone('File senza modulo', `${number(s.graph.unassigned.count)} file non assegnati a un modulo.`);
  for (const gap of s.graph?.gaps ?? []) alone('Grafo', gapDescription(gap));
  return [...new Map(rows.map(row => [row.line, row])).values()];
}
export const planGaps = (s: Run & Pick<Snapshot, 'graph'>): string[] => gapRows(s).map(row => row.line);

const finished = (rows: readonly StepRow[]) => rows.filter(row => row.status === 'done' || row.status === 'skipped').length;
// How many of its steps are done, beside the title.
export function planCount(s: Run): string {
  const rows = planSteps(s);
  return `${finished(rows)} di ${rows.length} passi completati`;
}
// How far the plan is: its steps done, and the part of the one under way the progress says, which is never the whole of it.
export function planPercent(s: Run): number {
  const rows = planSteps(s), progress = s.server?.run?.progress;
  if (!ctx(s) || !rows.length) return 0;
  const running = rows.find(row => row.status === 'running');
  const part = running && progress?.step === running.id && progress.total ? Math.min(progress.done, progress.total - 1) / progress.total : 0;
  return Math.round(100 * (finished(rows) + part) / rows.length);
}

const PHASE: Record<string, string> = {
  fresh: 'Analisi completata', partial: 'Analisi completata in parte', unavailable: 'Analisi completata in parte',
  failed: 'Grafo delle chiamate non rifinito', off: 'Passaggio del grafo spento', stopped: 'Analisi fermata',
};
// The step under way by its title, else how the run ended.
export function planPhase(s: Run): string {
  const { state, memory } = pass(s), running = planSteps(s).find(row => row.status === 'running');
  return running?.label ?? (memory && complete(s) ? memoryWords(memory) : PHASE[state ?? ''] ?? 'In attesa del passaggio del grafo');
}

const working = (s: Run) => !isOpenedFile(s) && (!complete(s) || planSteps(s).some(row => row.status === 'running'));
// Whether an analysis is under way (preparing the repository or running its plan).
export const runningAnalysis = (s: Run) => isPreparing(s) || (ctx(s) !== null && working(s));
// Coverage is shared by the status row and the desktop notice. A finished plan can still have gaps.
function outcome(s: Run & Partial<Pick<Snapshot, 'graph'>>) {
  if (pass(s).state === 'stopped') return 'Analisi fermata';
  if ((passAlert(s) !== null && pass(s).state !== 'off') || planSteps(s).some(row => row.status === 'error')) return 'Analisi incompleta';
  if (planOf(s)?.steps.some(step => step.state === 'done' && (step.security?.findings || step.security?.registry)))
    return 'Analisi completata con avvisi sulle dipendenze';
  return pass(s).state === 'partial' || gapRows({ server: s.server, graph: s.graph ?? null }).length ? 'Analisi completata con lacune' : 'Analisi completata';
}

// Windows announces the result only once the work has ended.
export function finishedNotice(s: Run & Partial<Pick<Snapshot, 'graph'>>): { title: string; text: string } | null {
  const c = ctx(s);
  if (!c || runningAnalysis(s)) return null;
  return { title: outcome(s) + '.', text: `${slug(c)} · ${c.branch} — Apri Daodan per vedere i risultati.` };
}
// Why the analysis cannot be made again now, or nothing: the server refuses while it, or the engine's work on it, runs.
export function againOff(s: Run): string {
  if (!ctx(s)) return 'Scegli prima una repository.';
  if (isOpenedFile(s)) return 'File .daodan aperto senza analisi attiva.';
  return working(s) || s.server?.links?.state === 'running' || s.server?.mapped?.state === 'running' ? 'L’analisi è in corso.' : '';
}

// The status row: the state, what is under way, and how far it is where that is known. A step under way is said by its title: the
// row stays one line at 620 px.
export function statusOf(s: Run & Pick<Snapshot, 'serverError' | 'graph'>): { state: string; tone?: BadgeTone; text: string; percent: number | null } {
  if (s.serverError) return { state: 'Errore', tone: 'danger', text: 'Server non raggiungibile', percent: null };
  if (!s.server) return { state: 'Lettura', tone: 'info', text: 'Lettura dello stato del server…', percent: null };
  const work = preparation(s.server.job);
  if (isPreparing(s)) return { state: 'Preparazione in corso', tone: 'info', text: work?.step ?? '', percent: null };
  if (!ctx(s)) return { state: 'Nessuna repository', text: work ? `Preparazione non riuscita (${work.step})` : '', percent: null };
  if (isOpenedFile(s)) return { state: 'File aperto', tone: 'success', text: ctx(s)!.opened_file ?? '', percent: null };
  if (working(s)) return { state: 'Analisi in corso', tone: 'info', text: planPhase(s), percent: planPercent(s) };
  const end = outcome(s);
  if (end === 'Analisi fermata') return { state: end, tone: 'warning', text: 'Per rifarla premi «Rianalizza»', percent: null };
  if (end === 'Analisi incompleta') return { state: end, tone: 'warning', text: passAlert(s) ? planPhase(s) : 'Un passo non è riuscito', percent: null };
  return { state: 'Contesto pronto', tone: end === 'Analisi completata' ? 'success' : 'warning', text: end, percent: null };
}

export type Permission = { title: string; icon: IconName; hosts: string[]; text: string };
// What a run may reach and where it runs, before anything of the project is run: the registries, the hosts approved and blocked, and
// the container engine, or why there is none.
export function permissions({ network, container }: Policy): Permission[] {
  const hosts = (title: string, icon: IconName, list: string[], text = 'Nessuno') => ({ title, icon, hosts: list, text: list.length ? '' : text });
  return [
    hosts('Registri di pacchetti consentiti', 'package', network.canonical),
    hosts('Host approvati', 'check', network.approved),
    hosts('Host bloccati', 'alert', network.blocked),
    { title: 'Container', icon: 'device', hosts: [], text: container.engine === 'off'
      ? ['Nessun motore', container.cause, container.remedy && `Rimedio: ${container.remedy}`].filter(Boolean).join(' · ')
      : 'Il motore di Daodan. Il codice del progetto viene eseguito solo qui.' },
  ];
}
