// Whether a start has all it needs, said before the person approves it. The server says what is missing, of what is kept
// (`recipe.foreseen`) and of what the person picked and typed and did not send (`plan.foresee`): here each reason only gets its words, beside
// the field that settles it where there is one. It decides nothing: every start can be run as it is. It draws nothing.
import type { BadgeTone } from '@acaprino/sigrid/primitives';
import type { ResolvedSlotEnv } from './commands.ts';
import type { Alternative, Readiness, ReadinessReason, ReadinessState, StartFile } from './server.ts';

export type StartPort = { value: string; declared: string; error: string; help: string; send?: number };
// `line` names what is open; `others` are the reasons no field settles; `fields` the words beside each variable; `undecided` the variables
// with sources and none chosen.
export type StartState = {
  state: ReadinessState; badge: string; tone: BadgeTone; line: string; others: string[];
  fields: Readonly<Record<string, string>>; undecided: readonly string[];
};

// A port is figures alone: text with no grammar, read with a pattern.
const FIGURES = /^\d+$/;
export const portError = (port: string) =>
  port && !(FIGURES.test(port) && Number(port) >= 1 && Number(port) <= 65535) ? 'La porta è un numero da 1 a 65535.' : '';

// Of a doubt: what is uncertain, what clears it and what the person can do.
const PORTS: Record<string, string> = {
  image_port: 'L’immagine non la dichiara. Daodan la cerca nell’immagine costruita: se non c’è, l’avvio si ferma. Se la conosci, scrivila.',
  process_port: 'Il comando non la dichiara. Daodan la riconosce dopo l’avvio, se l’app ne apre una sola o ne scrive l’indirizzo. Se la conosci, scrivila.',
  served_address: 'Non è chiaro se l’app risponde a un indirizzo: si vede dopo l’avvio. Se ne ha uno, scrivi la porta.',
};
const VARIABLES: Record<string, string> = {
  variable_sources_disagree: 'Le fonti le danno valori diversi. L’avvio prova senza: scegli tu la fonte.',
  variable_not_selected: 'Nessuna fonte scelta. L’avvio prova senza: se l’app si ferma, scegline una o scrivi il valore.',
  chosen_source_gone: 'La fonte scelta non c’è più. L’avvio prova senza: scegline un’altra o scrivi il valore.',
  manual_secret: 'Nei manifesti Kubernetes è un segreto: Daodan non lo riporta. L’avvio prova senza: se serve, scrivi il valore.',
  manual_cluster: 'Nei manifesti Kubernetes il suo valore dipende dal cluster, oppure non è uno solo. L’avvio prova senza: se serve, scrivilo.',
  variable_not_delivered: 'Questo file non arriva all’immagine. L’avvio prova senza: per darla, scrivi il valore.',
  private_settings_unavailable: 'Il file scelto non arriva all’avvio: Git lo ignora, oppure non c’è più. Scrivi il valore.',
  value_missing: 'Manca il valore.',
};
const UNPICKED: readonly string[] = ['variable_not_selected', 'variable_sources_disagree'];

// What no field settles, in words, by the kind of the reason and, of what runs beside the start, by its gap.
function othersWords({ kind, gap, about, state }: ReadinessReason): string {
  if (kind.startsWith('ui_execution_deferred')) return 'Daodan non avvia ancora questo tipo di app.';
  switch (kind) {
    case 'variable_not_selected':
      if (gap === 'chosen_source_gone') return `La fonte scelta per ${about} non c’è più. L’avvio prova senza: se serve, scrivi il valore con «Aggiungi variabile».`;
      if (gap === 'manual_secret') return `Nei manifesti Kubernetes ${about} è un segreto: Daodan non lo riporta. L’avvio prova senza: se serve, scrivilo con «Aggiungi variabile».`;
      if (gap === 'manual_cluster') return `Nei manifesti Kubernetes il valore di ${about} dipende dal cluster, oppure non è uno solo. L’avvio prova senza: se serve, scrivilo con «Aggiungi variabile».`;
      return `La CI calcola ${about} e Daodan non ne conosce il valore. L’avvio prova senza: se serve, scrivilo con «Aggiungi variabile».`;
    case 'variable_sources_disagree': return `Le fonti danno a ${about} valori diversi. L’avvio prova senza: se serve, scrivila con «Aggiungi variabile».`;
    case 'deployment_file_missing': return about?.endsWith('/')
      ? `I manifesti Kubernetes mettono dei file in ${about} e non ne dicono il nome. L’avvio prova senza.`
      : `In Kubernetes l’app trova il file ${about}, che qui non c’è. L’avvio prova senza.`;
    case 'deployment_config_missing': return `I manifesti Kubernetes prendono variabili da ${about}, che nel progetto non c’è. L’avvio prova senza: se servono, scrivile con «Aggiungi variabile».`;
    case 'value_missing': return `Manca il valore di ${about}: scrivilo con «Aggiungi variabile».`;
    case 'companion_unresolved':
      if (gap === 'chosen_step_gone') return 'Un passo della CI scelto prima non c’è più: scegli di nuovo i passi.';
      if (gap === 'manifest_unreadable') return `Daodan non riesce a leggere ${about}: le sue variabili non arrivano.`;
      if (gap === 'service_incomplete') return `${about} parte, ma senza qualcosa di ciò che dichiara.`;
      return `${about ?? 'Qualcosa'}, dichiarato accanto all’app, non parte com’è scritto. L’avvio prova senza.`;
    case 'private_settings_unavailable':
      if (about) return `Il file ${about} non arriva all’avvio: Git lo ignora, non c’è più, oppure l’immagine non lo monta.`;
      return about === null ? 'Con un valore privato o un file scelto da te un’immagine non parte insieme ai passi della CI: spegni i passi, oppure togli il valore o il file.'
        : 'I test di questa cartella usano un valore privato, e la verifica prima dell’avvio non può isolarlo: toglilo dalle variabili dei test.';
    case 'image_outside_project': return 'L’immagine si costruisce con file fuori dal progetto.';
    case 'build_command_missing': return 'Manca il comando di build che questo avvio richiede. Scrivilo con «Comando personalizzato», scegliendo Build.';
    case 'start_runner_not_supported': return 'Daodan non può preparare nel container lo strumento di questo comando.';
    default: return state === 'incomplete' ? 'Daodan non riesce a preparare questo avvio.' : 'Qualcosa di questo avvio si vede solo dopo che è partito.';
  }
}

const STATES: Record<ReadinessState, Pick<StartState, 'badge' | 'tone'> & { said: string }> = {
  ready: { badge: 'Pronto', tone: 'success', said: 'Non risulta che manchi qualcosa.' },
  to_verify: { badge: 'Da verificare', tone: 'warning', said: 'Può partire. Da chiarire' },
  incomplete: { badge: 'Incompleto', tone: 'danger', said: 'Così non parte. Da sistemare' },
};

// The port of a start: what the person typed, else what they gave before; empty, the one it declares or the one Daodan finds. None for
// a start that needs none, as a desktop window.
export function startPort(one: Alternative, draft: string | undefined, readiness: Readiness | null): StartPort | null {
  const doubt = readiness?.reasons.find(({ kind }) => kind in PORTS);
  const known = one.port || one.deployed?.port;
  if (readiness && !doubt && !known && !one.given_port && draft === undefined) return null;
  const value = draft ?? (one.given_port ? String(one.given_port) : ''), typed = value.trim(), error = portError(typed);
  const help = doubt ? PORTS[doubt.kind] : `Dove risponde l’app nel container.${one.port ? ' Vuoto: quella dichiarata.' : one.deployed ? ` Vuoto: quella di Kubernetes (${one.deployed.declared_in}).` : ''}`;
  return { value, declared: known ? String(known) : '', error, help, ...(typed && !error && { send: Number(typed) }) };
}

// The state of the start in view; none where the server says none (an opened file, an answer that did not come).
export function startState(readiness: Readiness | null, env: ResolvedSlotEnv | null, files: readonly StartFile[] = []): StartState | null {
  if (!readiness) return null;
  const { state, reasons } = readiness, { badge, tone, said } = STATES[state];
  const rows = new Set(env?.items.map(({ name }) => name)), fields: Record<string, string> = {}, others = new Set<string>(), open = new Set<string>();
  let listed = false;
  for (const reason of [...reasons].sort((a, b) => Number(a.state !== 'incomplete') - Number(b.state !== 'incomplete'))) {
    const { kind, about, gap } = reason, named = Boolean(about && rows.has(about) && kind in VARIABLES);
    const chosen = kind === 'deployment_file_missing' && files.some(({ path }) => path === about);  // its field says the rest
    if (named) fields[about!] ??= VARIABLES[gap ?? kind] ?? VARIABLES[kind];
    else if (!(kind in PORTS) && !chosen) others.add(othersWords(reason));
    if (reason.state !== state) continue;  // of an incomplete start, the line names what stops it
    if (kind in PORTS) open.add('porta');
    else if (named || chosen) open.add(about!);
    else listed = true;
  }
  const names = [...open, ...(listed ? ['ciò che segue'] : [])].join(', ');
  const undecided = reasons.flatMap(({ kind, about }) => (UNPICKED.includes(kind) && about ? [about] : []));
  return { state, badge, tone, line: names ? `${said}: ${names}.` : said, others: [...others], fields, undecided };
}

const COUNTS: Record<ReadinessState, [one: string, many: string]> = {
  ready: ['pronto', 'pronti'], to_verify: ['da verificare', 'da verificare'], incomplete: ['incompleto', 'incompleti'],
};
// The starts about to run, by state, for the line beside the button; nothing where none has one.
export function startsLine(starts: readonly (StartState | null)[]): string {
  const counts = (Object.keys(COUNTS) as ReadinessState[]).flatMap(state => {
    const count = starts.filter(start => start?.state === state).length;
    return count ? `${count} ${COUNTS[state][count === 1 ? 0 : 1]}` : [];
  });
  return counts.length ? `Avvii: ${counts.join(', ')}.` : '';
}
