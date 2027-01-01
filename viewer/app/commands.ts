// The commands the person or the assistant stated for the folders of the project, as the state has them (`commands`): their words,
// the form that sets the person's own, and what each request to `/api/app/command` sends (`app.command`); and the list of the
// commands the analysis found (`run.plan`'s alternatives), grouped by the module that holds them, with what the person picks and what
// `/api/app/run` is sent (`app.run`). It draws nothing.
import type { BadgeTone } from '@acaprino/sigrid/primitives';
import { turnedOff } from './plan.ts';
import { portError, startPort, startState } from './readiness.ts';
import type { StartPort, StartState } from './readiness.ts';
import type {
  Alternative, AppState, CiStepOption, Command, CommandKind, CommandSource, EnvOption, EnvProfile, EnvVariable, Foreseen, Plan, Readiness, SlotVariables, StartFile,
} from './server.ts';
import { VAULTED } from './vault.ts';

// The three kinds (`commands.KINDS`), in the order the form offers them, with their words.
export const KINDS: readonly { value: CommandKind; label: string }[] = [
  { value: 'starts', label: 'Avvio dell’app' }, { value: 'tests', label: 'Esecuzione dei test' }, { value: 'builds', label: 'Build' },
];
const KIND = Object.fromEntries(KINDS.map(({ value, label }) => [value, label])) as Record<CommandKind, string>;

// What a command does, and where: its folder from the project's root, `.` the root.
export const titleOf = ({ kind, root }: Pick<Command, 'kind' | 'root'>) =>
  `${KIND[kind]} ${root === '.' ? 'nella radice del progetto' : `in ${root}`}`;

// The words of a command side by side, to be read: the form holds them one per line, as they are kept.
export const lineOf = (command: Pick<Command, 'argv'>) => command.argv.join(' ');

// Who stated it: the person's is confirmed; the assistant's, and one of another author (a project file received from someone), is
// proposed until the person confirms it.
export function gradeOf(command: Pick<Command, 'by' | 'grade' | 'author' | 'proposed_by'>): { badge: string; tone: BadgeTone; who: string } {
  if (command.by === 'assistant') return { badge: 'Proposto', tone: 'warning', who: 'Proposto dall’assistente: aspetta la tua conferma' };
  if (command.grade === 'proposto') return { badge: 'Proposto', tone: 'warning', who: `Impostato da ${command.author}: aspetta la tua conferma` };
  return { badge: 'Confermato', tone: 'success', who: command.proposed_by ? 'Proposto dall’assistente, confermato da te' : 'Impostato da te' };
}

// The facts of a kept command, in the window.
export const commandFacts = (command: Command, opened = false) => [
  { name: 'Comando', value: lineOf(command), code: true },
  { name: 'Chi', value: opened && command.grade === 'confermato' && !command.proposed_by ? 'Confermato da te' : gradeOf(command).who },
  opened && command.by === 'assistant' ? { name: 'Autore', value: command.author } : null,
  command.runner ? { name: 'Runner', value: command.runner, code: true } : null,
  command.port !== undefined ? { name: 'Porta', value: String(command.port) } : null,
  command.surface ? { name: 'Superficie', value: command.surface, code: true } : null,
];

// What the form holds: the kind, the folder, the words one per line and the port, as written.
export type CommandDraft = { kind: CommandKind; root: string; words: string; port: string };

// The form for a kind and a folder: the words and the port of the command kept for them, where there is one (of `tests`, which
// keeps one for each runner, the first), else empty.
export function draftOf(kind: CommandKind, root: string, commands: readonly Command[] = []): CommandDraft {
  const kept = commands.find(command => command.kind === kind && command.root === root);
  return { kind, root, words: kept ? kept.argv.join('\n') : '', port: kept?.port !== undefined ? String(kept.port) : '' };
}

// The words of the form: one a line, without the spaces at their ends. A line is never split into words here: that would be a
// reader of shell written by hand (AGENTS.md, «Regola d'oro»), and the server takes the words. Sigrid's `ChipsInput` was weighed
// and does not fit: it drops a word written again in any case (`-p`, `-p`) and splits at a comma.
export const argvOf = (words: string) => words.split('\n').map(word => word.trim()).filter(Boolean);

// Only a start has a port.
const portOf = (draft: CommandDraft) => (draft.kind === 'starts' ? draft.port.trim() : '');

export type DraftErrors = Partial<Record<'root' | 'words' | 'port', string>>;
// What is wrong in the form, by field; nothing when it can be sent. The server checks the rest: a folder outside the project.
export function draftErrors(draft: CommandDraft): DraftErrors {
  const errors: DraftErrors = {}, port = portError(portOf(draft));
  if (!draft.root.trim()) errors.root = 'Scrivi la cartella: «.» è la radice del progetto.';
  if (!argvOf(draft.words).length) errors.words = 'Scrivi almeno una parola del comando.';
  if (port) errors.port = port;
  return errors;
}
export const isReady = (draft: CommandDraft) => Object.keys(draftErrors(draft)).length === 0;

// The person's command takes the place of the one kept for its kind and folder (and, for the tests, its runner), with the
// surface of the start or build it replaces: the form does not show it.
export function setBody(draft: CommandDraft, commands: readonly Command[] = []) {
  const root = draft.root.trim(), port = portOf(draft);
  const surface = draft.kind === 'tests' ? undefined : commands.find(command => command.kind === draft.kind && command.root === root)?.surface;
  return {
    action: 'set' as const,
    command: { kind: draft.kind, root, argv: argvOf(draft.words), ...(port && { port: Number(port) }), ...(surface && { surface }) },
  };
}

// A kept command is found by its kind, its folder and, where it has one, its runner: the server matches the runner given.
const keyOf = ({ kind, root, runner }: Command) => ({ kind, root, ...(runner && { runner }) });
export const confirmBody = (command: Command, run_id?: string) => ({ action: 'confirm' as const, ...keyOf(command), ...(run_id && { run_id }) });
export const removeBody = (command: Command) => ({ action: 'remove' as const, ...keyOf(command) });
// What is being sent about a kept command, to mark its button.
export const workOf = (work: 'confirm' | 'remove', command: Command) => JSON.stringify([work, keyOf(command)]);

// What is said once the server has it.
export const setWords = (draft: CommandDraft) =>
  `Comando impostato: ${titleOf({ kind: draft.kind, root: draft.root.trim() })}. Entra nell’elenco dei comandi da eseguire: gira quando lo avvii, nel container.`;
export const confirmedWords = (command: Command) => `Comando confermato: ${titleOf(command)}.`;
export const removedWords = (command: Command) => `Comando tolto: ${titleOf(command)}.`;

// -- the list of the commands to run ---------------------------------------------------------------------------------

// Where a command comes from, in words.
const SOURCE: Record<CommandSource, string> = {
  user: 'Tuo', assistant: 'Proposto dall’assistente', ci: 'CI', project: 'File del progetto', convention: 'Convenzione dello strumento',
};
// A command of another author than the person, still to confirm, names its author.
export function sourceOf({ source, declared_in, grade, author }: Pick<Alternative, 'source' | 'declared_in' | 'grade' | 'author'>) {
  const who = source === 'user' && grade === 'proposto' && author ? `Di ${author}` : SOURCE[source];
  return declared_in ? `${who}: ${declared_in}` : who;
}

// A slot is filled by one command at most: the tests of a runner in a folder, or the start of a folder (`dynamic.preselected`).
const slotKey = (one: Pick<Alternative, 'kind' | 'root' | 'runner' | 'suite'>) =>
  JSON.stringify([one.kind, one.root, one.kind === 'tests' ? one.runner ?? null : null, ...(one.suite ? [one.suite] : [])]);
// A CI matrix can offer several argument lists at one location in the same slot.
const choiceKey = (one: Alternative) =>
  JSON.stringify([one.kind, one.root, one.runner ?? null, one.source, one.declared_in ?? null, one.argv ?? null]);
export const NONE = 'none';  // no command in the slot; a command's value is a list, never this word

// A command in its slot: its words (the runner or the script where the project gives none); and where it comes from, with a start's port.
const labelOf = (one: Alternative) => one.argv?.join(' ') || one.runner || one.mode || 'comando dello strumento';
const aboutOf = (one: Alternative) => [sourceOf(one), one.port || one.deployed ? `porta ${one.port || one.deployed!.port}` : ''].filter(Boolean).join(' · ');

// Environment variable picks per command slot (`T3.B.35`): whole-source profiles (`PROFILES`), per-variable source
// selection, user-written custom values (sent separately and kept only in the vault, never in `.daodan`), and CI pre-steps.
export const PROFILES: Readonly<Record<EnvProfile, string>> = { ci: 'CI', example: 'Esempio', kubernetes: 'Kubernetes' };
export const ENV_NONE = '__none__';
export const ENV_USER = 'user';
export const ENV_NAME_RE = /^[A-Za-z_][A-Za-z0-9_.-]*$/;
export type EnvDraft = {
  profile?: EnvProfile | null;
  vars?: Readonly<Record<string, string | null>>;
  customValues?: Readonly<Record<string, string>>;
  added?: readonly string[];
  ciSteps?: Readonly<Record<string, boolean>>;
  port?: { pick: string; value: string };  // as typed, and the start it was typed for; empty takes away the one given before
};
export type EnvDrafts = Readonly<Record<string, EnvDraft>>;
export type ResolvedEnvItem = {
  name: string; pick: string; preselected: string | null;
  options: { value: string; label: string }[];
  hidden: boolean; hasValue: boolean; otherFolder: boolean; note: string;
  leftOut: boolean;  // «Non impostata» said by the person, now or before
};
export type ResolvedSlotEnv = {
  profiles: EnvProfile[]; profile: EnvProfile | null;
  profileAsked: boolean;  // the person chose the profile, now or before: the default one goes unsaid
  items: ResolvedEnvItem[];
  ciSteps: (CiStepOption & { active: boolean })[];
};

const clipValue = (value: string, max = 48) => (value.length > max ? `${value.slice(0, max - 1)}…` : value);

export function envOptionLabel(option: EnvOption): string {
  if (option.kind === 'ci-job') return `CI (${option.source}) · valore nascosto, solo su scelta esplicita`;
  if (option.kind === 'ci') {
    const scope = option.other_folder && option.folder ? `CI (${option.folder})` : 'CI';
    const where = option.step_name ? `${option.step_name} · ${option.source}` : option.source;
    return `${scope} (${where}): ${clipValue(option.value ?? '')}`;
  }
  if (option.kind === 'kubernetes') return `Kubernetes (${option.source}): ${clipValue(option.value ?? '')}`;
  if (option.kind === 'example') return `Esempio (${option.source}): ${clipValue(option.value ?? '')}`;
  if (option.kind === 'dotenv') {
    const scope = option.other_folder && option.folder ? ` (${option.folder})` : '';
    return `File ${option.source}${scope}: valore nascosto`;
  }
  return option.has_value ? 'Valore personalizzato (su questo PC)' : 'Valore personalizzato…';
}

function defaultForProfile(options: readonly EnvOption[], profile: EnvProfile | null): string | null {
  if (!profile) return null;
  const exact = options.filter(opt => opt.kind === profile && !opt.other_folder);
  if (!exact.length || exact.some(opt => opt.partial)) return null;
  if (profile === 'example') return exact.at(-1)!.id;
  const steps = exact.filter(opt => opt.source.includes('.steps.') || opt.source.includes('.script.') || opt.source.includes('.before_script.'));
  const pool = steps.length ? steps : exact;
  const values = new Set(pool.map(opt => opt.value));
  return values.size === 1 ? pool.at(-1)!.id : null;
}

export function resolveSlotEnv(bundle: SlotVariables | undefined, draft: EnvDraft | undefined): ResolvedSlotEnv | null {
  const added = (draft?.added ?? []).filter(name => ENV_NAME_RE.test(name));
  if (!bundle && !added.length) return null;
  const profiles = bundle?.profiles ?? [];
  // The person may have picked the profile, or a source, on another start of the folder, which this one does not have.
  const drafted = Boolean(draft && 'profile' in draft && (!draft.profile || profiles.includes(draft.profile)));
  const profile = drafted ? (draft!.profile ?? null) : (bundle?.profile ?? null);
  const byName = new Map<string, Omit<EnvVariable, 'name'>>();
  for (const item of bundle?.items ?? []) byName.set(item.name, item);
  for (const name of added) {
    if (!byName.has(name)) byName.set(name, { preselected: null, chosen: ENV_USER, options: [] });
  }
  const items: ResolvedEnvItem[] = [...byName.entries()]
    .sort(([a], [b]) => a.localeCompare(b))
    .map(([name, item]) => {
      const userOpt = item.options.find(opt => opt.kind === 'user');
      const hasTyped = Boolean(draft?.customValues && name in draft.customValues && draft.customValues[name] !== '');
      const hasValue = Boolean(userOpt?.has_value || hasTyped);
      const own = draft?.vars?.[name], said = own === null || own === ENV_USER || item.options.some(opt => opt.id === own);
      const rawPick = said
        ? own!
        : drafted
          ? (defaultForProfile(item.options, profile) ?? (added.includes(name) ? ENV_USER : null))
          : item.chosen;
      const pick = rawPick ?? ENV_NONE;
      const found = item.options.filter(opt => opt.kind !== 'user');
      const options = [
        ...found.map(opt => ({ value: opt.id, label: envOptionLabel(opt) })),
        { value: ENV_USER, label: hasValue ? 'Valore personalizzato (su questo PC)' : 'Valore personalizzato…' },
        { value: ENV_NONE, label: 'Non impostata' },
      ];
      const chosenOpt = found.find(opt => opt.id === pick);
      let note = '';
      if (pick === ENV_USER) note = VAULTED;
      else if (chosenOpt?.kind === 'dotenv') note = `Valore letto nel container da ${chosenOpt.source}: mai mostrato né salvato.`;
      else if (chosenOpt?.other_folder && chosenOpt.folder) note = `Dalla CI di ${chosenOpt.folder} (non preselezionata).`;
      else if (found.some(opt => opt.other_folder)) note = 'Include anche valori dalla CI di un’altra cartella (mai preselezionati).';
      return {
        name, pick, preselected: item.preselected, options,
        hidden: pick === ENV_USER || Boolean(chosenOpt?.hidden),
        hasValue,
        otherFolder: Boolean(chosenOpt?.other_folder),
        leftOut: pick === ENV_NONE && (said || !drafted && Boolean(item.left_out)),
        note,
      };
    });
  const ciSteps = (bundle?.ci_steps ?? []).map(step => ({
    ...step,
    active: draft?.ciSteps && step.declared_in in draft.ciSteps ? draft.ciSteps[step.declared_in] : step.chosen,
  }));
  const profileAsked = drafted || Boolean(bundle?.profile_asked);
  return { profiles, profile, profileAsked, items, ciSteps };
}

export function envNameError(name: string): string {
  const clean = name.trim();
  if (!clean) return 'Scrivi il nome della variabile.';
  if (!ENV_NAME_RE.test(clean)) return 'Usa lettere, cifre e underscore, iniziando con una lettera o underscore.';
  return '';
}

export type Choice = { value: string; label: string; about: string; alternative: Alternative | null };
export type Slot = {
  key: string; kind: 'tests' | 'starts'; root: string; runner: string | null; title: string;
  choices: Choice[]; pick: string; variables: ResolvedSlotEnv | null;
  port: StartPort | null; start: StartState | null;  // of the start picked (`readiness.ts`)
  files: readonly StartFile[];  // of the start picked, those the person can supply
};
export type Group = { key: string; title: string; slots: Slot[] };
// What the person picked in the slots, by slot, before it is sent.
export type Picks = Readonly<Record<string, string>>;
// What the server said of the starts with what the person picked and typed and did not send, by slot: of the command `pick`, null where
// it could not say. Without one, the state is the plan's, of what is kept.
export type Unsent = Readonly<Record<string, { pick: string; readiness: Readiness | null }>>;

// Each eligible slot has one command. A proposal alone needs explicit approval.
export function commandList(plan: Plan | null | undefined, picked: Picks = {}, envDrafts: EnvDrafts = {}, unsent: Unsent = {}): Group[] {
  const slots = new Map<string, { one: Alternative; all: Map<string, Alternative> }>();
  const varsBySlot = new Map<string, SlotVariables>();
  for (const action of plan?.actions ?? []) {
    for (const bundle of action.variables ?? []) varsBySlot.set(slotKey(bundle), bundle);
    for (const one of action.alternatives ?? []) {
      const key = slotKey(one);
      const slot = slots.get(key) ?? { one, all: new Map() };
      if (!slot.all.has(choiceKey(one))) slot.all.set(choiceKey(one), one);
      slots.set(key, slot);
    }
  }
  const groups = new Map<string, Group>();
  for (const [key, { one, all }] of slots) {
    const choices: Choice[] = [...all].map(([value, alternative]) => ({ value, label: labelOf(alternative), about: aboutOf(alternative), alternative }));
    const eligible = [...all].find(([, other]) => other.preselected);
    const arrives = [...all].find(([, other]) => other.chosen) ?? eligible;
    if (!eligible) choices.push({ value: NONE, label: 'Non approvare la proposta', about: '', alternative: null });
    const runner = one.kind === 'tests' ? one.runner ?? null : null;
    const pick = choices.some(choice => choice.value === picked[key]) ? picked[key] : arrives?.[0] ?? NONE;
    const ofPick = all.get(pick)?.variables;
    const variables = resolveSlotEnv(ofPick === undefined ? varsBySlot.get(key) : ofPick ?? undefined, envDrafts[key]);
    const start = one.kind === 'starts' ? all.get(pick) ?? null : null, typed = envDrafts[key]?.port;
    const readiness = unsent[key]?.pick === pick ? unsent[key].readiness : start?.readiness ?? null;
    const slot: Slot = {
      key, kind: one.kind, root: one.root, runner, title: [titleOf(one), runner].filter(Boolean).join(': '), choices,
      pick, variables, port: start && startPort(start, typed?.pick === pick ? typed.value : undefined, readiness ?? start.readiness ?? null), start: startState(readiness, variables, start?.files),
      files: start?.files ?? [],
    };
    const group = one.unit ? `unit:${one.unit.id}` : `root:${one.root}`;
    const title = one.unit?.name ?? (one.root === '.' ? 'Radice del progetto' : one.root);
    groups.set(group, { key: group, title, slots: [...groups.get(group)?.slots ?? [], slot] });
  }
  const byTitle = <T extends { title: string }>(a: T, b: T) => a.title.localeCompare(b.title, 'it');
  return [...groups.values()].sort(byTitle).map(group => ({ ...group, slots: group.slots.sort(byTitle) }));
}
export const pickedCount = (groups: readonly Group[]) => groups.flatMap(group => group.slots).filter(slot => slot.pick !== NONE).length;

// Up to five choices are radios, more a list that opens (Sigrid's `docs/design-laws.md`, «Recognition over recall»).
export const FEW_PICKS = 5;

// Send one alternative for every eligible slot. When the person
// changed a slot's variable profile, individual variable source or CI pre-steps, only source ids go into `choices` (`.daodan`),
// while typed custom values go into `env_values` (kept only in the vault). A start's port goes with its choice.
export function runBody(groups: readonly Group[], envDrafts: EnvDrafts = {}) {
  const envValues: { kind: 'tests' | 'starts'; root: string; runner: string | null; suite?: string; values: Record<string, string> }[] = [];
  const choices = groups.flatMap(group => group.slots.filter(slot => slot.pick !== NONE).map(slot => {
    const one = slot.choices.find(choice => choice.value === slot.pick)?.alternative ?? null;
    const draft = envDrafts[slot.key];
    const hasEnvEdit = Boolean(draft && (
      'profile' in draft || Object.keys(draft.vars ?? {}).length > 0 || (draft.added?.length ?? 0) > 0
      || Object.keys(draft.ciSteps ?? {}).length > 0
    ));
    const hasNonDefault = Boolean(slot.variables && (
      slot.variables.items.some(item => item.leftOut || (item.pick === ENV_NONE ? null : item.pick) !== item.preselected)
      || slot.variables.ciSteps.some(step => step.active !== step.preselected)
    ));
    const base: Record<string, unknown> = {
      kind: slot.kind, root: slot.root, runner: slot.runner, source: one?.source ?? null,
      declared_in: one?.declared_in ?? null, argv: one?.argv ?? null, ...(slot.port?.send && { port: slot.port.send }),
    };
    if (one && slot.variables && (hasEnvEdit || hasNonDefault)) {
      if (slot.kind === 'tests' || slot.variables.profileAsked) base.env_profile = slot.variables.profile;
      const env: Record<string, string | null> = {};
      const custom: Record<string, string> = {};
      for (const item of slot.variables.items) {
        // Of a start, null says that the person wants none: a variable nobody chose goes unsaid, and stays a doubt.
        if (slot.kind === 'starts' && item.pick === ENV_NONE && !item.leftOut) continue;
        env[item.name] = item.pick === ENV_NONE ? null : item.pick;
        if (item.pick === ENV_USER && draft?.customValues && item.name in draft.customValues && draft.customValues[item.name] !== '') {
          custom[item.name] = draft.customValues[item.name];
        }
      }
      if (Object.keys(env).length) base.env = env;
      if ((draft?.ciSteps && Object.keys(draft.ciSteps).length) || slot.variables.ciSteps.some(step => step.active !== step.preselected)) {
        base.ci_steps = slot.variables.ciSteps.filter(step => step.active).map(step => step.declared_in);
      }
      if (Object.keys(custom).length) {
        envValues.push({ kind: slot.kind, root: slot.root, runner: slot.runner, ...(one.suite ? { suite: one.suite } : {}), values: custom });
      }
    }
    return base;
  }));
  return { enabled: true, choices, ...(envValues.length ? { env_values: envValues } : {}) };
}
// What `/api/app/foresee` is asked: the choices as the button would send them and, of the values typed, the names alone.
export function foreseeBody(groups: readonly Group[], envDrafts: EnvDrafts = {}) {
  const { choices, env_values = [] } = runBody(groups, envDrafts);
  return { choices, typed: env_values.filter(({ kind }) => kind === 'starts').map(({ root, values }) => ({ root, names: Object.keys(values) })) };
}
// Its answer, by slot, for every start picked: what is chosen for the tests of a folder counts for its start too.
export const unsentOf = (groups: readonly Group[], answer: Foreseen | null): Unsent =>
  Object.fromEntries(groups.flatMap(({ slots }) => slots).filter(({ kind, pick }) => kind === 'starts' && pick !== NONE)
    .map(({ key, root, pick }) => [key, { pick, readiness: answer?.starts.find(one => one.root === root) ?? null }]));

// The memory of the project's containers (`policy.memory_gb`), as its field shows it and as the button sends it. `draft` is what the
// person typed, null while they typed nothing: then the field shows what is kept and nothing is sent. An empty field asks for the
// default again (`send` null); a whole number of GB from 1 is sent as it is; anything else is an error and nothing starts.
export type MemoryField = { value: string; fallback: number; error: string; send?: number | null };
export function memoryField(plan: Plan | null | undefined, draft: string | null): MemoryField {
  const kept = plan?.policy?.memory_gb?.kept ?? null, fallback = plan?.policy?.memory_gb?.default ?? 4;
  if (draft === null) return { value: kept === null ? '' : String(kept), fallback, error: '' };
  const typed = draft.trim();
  if (typed === '') return { value: draft, fallback, error: '', send: null };
  const digits = [...typed].every(char => char >= '0' && char <= '9');
  if (!digits || Number(typed) < 1) return { value: draft, fallback, error: 'Scrivi un numero intero di GB, da 1 in su.' };
  return { value: draft, fallback, error: '', send: Number(typed) };
}
// The body of the run with the memory the person typed, when they typed one.
export const withMemory = <Body extends object>(body: Body, field: MemoryField): Body | (Body & { memory_gb: number | null }) =>
  field.send === undefined ? body : { ...body, memory_gb: field.send };

// Why the commands cannot be started now, or nothing: the server refuses while the analysis runs, and the list changes while a command
// just set is planned.
export function runOff(server: AppState | null | undefined): string {
  if (server?.context?.opened_file) return 'Per eseguire i comandi servono i sorgenti del progetto.';
  if ((server?.run?.plan?.steps ?? []).some(step => step.state === 'running') || server?.links?.state === 'running'
    || server?.mapped?.state === 'running') return 'L’analisi è in corso: i comandi si avviano quando finisce.';
  if (server?.offer?.state === 'running') return 'L’elenco si aggiorna con il comando impostato.';
  return '';
}
// What the list asks: whether to run its commands, or, once this analysis ran them, whether to run them again: then there is nothing
// left to skip. A step skipped with no cause is up to date, so its commands ran too; one stopped with the machine did not run them all.
export function runAsk(plan: Plan | null | undefined, picked: number): { text: string; run: string; skip: boolean } {
  const step = plan?.steps.find(one => one.id === 'run_and_observe');
  const ran = step?.state === 'done' || (step?.state === 'failed' && !turnedOff(step))
    || (step?.state === 'skipped' && step.requested !== false && !step.cause);
  return ran
    ? { text: 'Daodan ha già eseguito i comandi di questa analisi. Puoi cambiarli qui sotto ed eseguirli di nuovo, sempre nel container.',
      run: `Esegui di nuovo (${picked})`, skip: false }
    : { text: 'Eseguire l’analisi dinamica? Daodan esegue nel container tutti i test e gli avvii disponibili. Le proposte richiedono la tua approvazione.',
      run: `Sì, esegui tutto (${picked})`, skip: true };
}
// What the re-planning after a command was set says, where it did not follow: why.
export function offerNote(server: AppState | null | undefined): { tone: 'info' | 'warning'; title: string; text: string } | null {
  const offer = server?.offer;
  if (offer?.state === 'failed') return { tone: 'warning', title: 'L’elenco non ha seguito il comando impostato.', text: offer.cause ?? '' };
  if (offer?.state === 'skipped') return { tone: 'info', title: 'L’elenco segue il comando alla prossima analisi.', text: offer.cause ?? '' };
  return null;
}

// A file the person supplies to a start: at most what Kubernetes puts in a Secret (`commands.MAX_START_FILE`).
export const MAX_START_FILE = 1024 * 1024;
export const fileWork = (root: string, path: string) => JSON.stringify(['file', root, path]);
export const fileWords = (path: string, saved: boolean) => saved
  ? `File ${path} salvato nella cassaforte. Entra nel container al prossimo avvio.` : `File ${path} tolto dalla cassaforte.`;

export const runWords = (enabled: boolean) => enabled
  ? 'Analisi dinamica avviata nel container, test inclusi.'
  : 'Analisi avviata senza esecuzione dinamica.';
