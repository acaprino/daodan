// The commands the person or the assistant stated for the folders of the project, as the state has them (`commands`): their words,
// the form that sets the person's own, and what each request to `/api/app/command` sends (`app.command`); and the list of the
// commands the analysis found (`run.plan`'s alternatives), grouped by the module that holds them, with what the person picks and what
// `/api/app/run` is sent (`app.run`). It draws nothing.
import type { BadgeTone } from '@acaprino/sigrid/primitives';
import type { Alternative, AppState, Command, CommandKind, CommandSource, Plan } from './server.ts';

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
export const commandFacts = (command: Command) => [
  { name: 'Comando', value: lineOf(command), code: true },
  { name: 'Chi', value: gradeOf(command).who },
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

// A port is figures alone: text with no grammar, read with a pattern. Only a start has one.
const FIGURES = /^\d+$/;
const portOf = (draft: CommandDraft) => (draft.kind === 'starts' ? draft.port.trim() : '');

export type DraftErrors = Partial<Record<'root' | 'words' | 'port', string>>;
// What is wrong in the form, by field; nothing when it can be sent. The server checks the rest: a folder outside the project.
export function draftErrors(draft: CommandDraft): DraftErrors {
  const errors: DraftErrors = {}, port = portOf(draft);
  if (!draft.root.trim()) errors.root = 'Scrivi la cartella: «.» è la radice del progetto.';
  if (!argvOf(draft.words).length) errors.words = 'Scrivi almeno una parola del comando.';
  if (port && !(FIGURES.test(port) && Number(port) >= 1 && Number(port) <= 65535)) errors.port = 'La porta è un numero da 1 a 65535.';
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
export const confirmBody = (command: Command) => ({ action: 'confirm' as const, ...keyOf(command) });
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
const slotKey = (one: Pick<Alternative, 'kind' | 'root' | 'runner'>) =>
  JSON.stringify([one.kind, one.root, one.kind === 'tests' ? one.runner ?? null : null]);
// A command is chosen by its kind, folder, runner, source and file (`dynamic._same`): its words are not part of it.
const choiceKey = (one: Alternative) => JSON.stringify([one.kind, one.root, one.runner ?? null, one.source, one.declared_in ?? null]);
export const NONE = 'none';  // no command in the slot; a command's value is a list, never this word

// A command in its slot: its words (the runner or the script where the project gives none), where it comes from, and a start's port.
const labelOf = (one: Alternative) => [one.argv?.join(' ') || one.runner || one.mode || 'comando dello strumento', sourceOf(one),
  one.port ? `porta ${one.port}` : ''].filter(Boolean).join(' · ');

export type Choice = { value: string; label: string; alternative: Alternative | null };
export type Slot = { key: string; kind: 'tests' | 'starts'; root: string; runner: string | null; title: string; choices: Choice[]; pick: string };
export type Group = { key: string; title: string; summary: string; slots: Slot[] };
// What the person picked in the slots, by slot, before it is sent.
export type Picks = Readonly<Record<string, string>>;

// Every command of the plan's `observe` and `explore` actions, by the module of the map that holds its folder (one without a module
// stands alone, named by its folder): each slot with its commands and «Nessuno», and the one picked: the person's pick here, else
// the one they chose, or none where they chose none (`none_chosen`), else the one it arrives with, else none.
export function commandList(plan: Plan | null | undefined, picked: Picks = {}): Group[] {
  const slots = new Map<string, { one: Alternative; all: Map<string, Alternative> }>(), none = new Set<string>();
  for (const action of plan?.actions ?? []) {
    for (const slot of action.none_chosen ?? []) none.add(slotKey(slot));
    for (const one of action.alternatives ?? []) {
      const slot = slots.get(slotKey(one)) ?? { one, all: new Map() };
      if (!slot.all.has(choiceKey(one))) slot.all.set(choiceKey(one), one);
      slots.set(slotKey(one), slot);
    }
  }
  const groups = new Map<string, Group>();
  for (const [key, { one, all }] of slots) {
    const choices: Choice[] = [...[...all].map(([value, alternative]) => ({ value, label: labelOf(alternative), alternative })),
      { value: NONE, label: 'Nessuno', alternative: null }];
    const arrives = none.has(key) ? undefined
      : [...all].find(([, other]) => other.chosen) ?? [...all].find(([, other]) => other.preselected);
    const runner = one.kind === 'tests' ? one.runner ?? null : null;
    const slot: Slot = { key, kind: one.kind, root: one.root, runner, title: [titleOf(one), runner].filter(Boolean).join(': '), choices,
      pick: choices.some(choice => choice.value === picked[key]) ? picked[key] : arrives?.[0] ?? NONE };
    const group = one.unit ? `unit:${one.unit.id}` : `root:${one.root}`;
    const title = one.unit?.name ?? (one.root === '.' ? 'Radice del progetto' : one.root);
    groups.set(group, { key: group, title, summary: '', slots: [...groups.get(group)?.slots ?? [], slot] });
  }
  const byTitle = <T extends { title: string }>(a: T, b: T) => a.title.localeCompare(b.title, 'it');
  return [...groups.values()].sort(byTitle).map(group => ({ ...group, slots: group.slots.sort(byTitle),
    summary: `${group.slots.filter(slot => slot.pick !== NONE).length} di ${group.slots.length} da eseguire` }));
}

// A monorepo has many: the groups open at first only when they are few.
export const FEW_GROUPS = 3;
export const openAtFirst = (groups: readonly Group[]) => groups.length <= FEW_GROUPS;
// Up to five choices are radios, more a list that opens (Sigrid's `docs/design-laws.md`, «Recognition over recall»).
export const FEW_PICKS = 5;

// «Avvia i comandi scelti»: every slot with its pick, a slot with none with no source (`commands.choose`).
export function runBody(groups: readonly Group[]) {
  return { choices: groups.flatMap(group => group.slots.map(slot => {
    const one = slot.choices.find(choice => choice.value === slot.pick)?.alternative ?? null;
    return { kind: slot.kind, root: slot.root, runner: slot.runner, source: one?.source ?? null,
      declared_in: one?.declared_in ?? null, argv: one?.argv ?? null };
  })) };
}
// «Usa i preselezionati»: each slot with the command it arrives with, as the server knows it.
export const PRESELECTED = { preselected: true } as const;
export const hasPreselection = (groups: readonly Group[]) =>
  groups.some(group => group.slots.some(slot => slot.choices.some(choice => choice.alternative?.preselected)));

// Why the commands cannot be started now, or nothing: the server refuses while the analysis runs, and the list changes while a command
// just set is planned.
export function runOff(server: AppState | null | undefined): string {
  if ((server?.run?.plan?.steps ?? []).some(step => step.state === 'running') || server?.links?.state === 'running'
    || server?.mapped?.state === 'running') return 'L’analisi è in corso: i comandi si avviano quando finisce.';
  if (server?.offer?.state === 'running') return 'L’elenco si aggiorna con il comando impostato.';
  return '';
}
// What the re-planning after a command was set says, where it did not follow: why.
export function offerNote(server: AppState | null | undefined): { tone: 'info' | 'warning'; title: string; text: string } | null {
  const offer = server?.offer;
  if (offer?.state === 'failed') return { tone: 'warning', title: 'L’elenco non ha seguito il comando impostato.', text: offer.cause ?? '' };
  if (offer?.state === 'skipped') return { tone: 'info', title: 'L’elenco segue il comando alla prossima analisi.', text: offer.cause ?? '' };
  return null;
}

export const runWords = (preselected: boolean) =>
  `${preselected ? 'Comandi preselezionati avviati' : 'Comandi scelti avviati'}: l’analisi riparte sulla mappa ed esegue solo questi, nel container.`;
