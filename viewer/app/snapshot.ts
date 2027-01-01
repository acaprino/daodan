// What the page draws from: one object, a new one at each change. `repository.ts`, `plan.ts`, `path.ts`, `notices.ts` and `graph.ts` read it.
import type { FlowDetail, FlowSummary, ViewGap } from '../src/projection.ts';
import type { Changes } from './changes.ts';
import type { CommandDraft, EnvDrafts, Picks, Unsent } from './commands.ts';
import type { Reply } from './egress.ts';
import type { Graph } from './graph.ts';
import type { Findings } from './problems.ts';
import type { FieldEntry, ObjectHistory, Project, RecordKind, Records } from './project.ts';
import type { SecurityReport } from './security.ts';
import type { AppState, Checked, Context, Engine, HarnessCatalog, Machine, MachineLog, ModelCatalog, Pass, RunEvent } from './server.ts';
import type { Kept } from './storage.ts';
import type { VaultView } from './vault.ts';

export type Dependency = {
  name: string; scope: string; state: string; source: string; version?: string; resolved_version?: string; resolution_source?: string; direct?: boolean;
  installed_version?: string; installation_source?: string; tag?: string; available_version?: string; observed_at?: number; package_name?: string;
};
export type Unit = {
  id: string; name: string; kind: string; root: string; manifest?: string; status: string; parent?: string; description?: string; dependencies: Dependency[];
};
// A file of the project and how it was read (`parsed`, or why it was only listed); and one left out, with why.
export type FileFound = { path: string; language: string; lines: number | null; status: string; symbols: number; imports: number; mark?: string };
export type Excluded = { path: string; why: string; mark?: string };
export type PremapFound = {
  files: FileFound[]; excluded: Excluded[]; languages: { name: string; files: number }[]; units: Unit[];
  technologies: { name: string; category: string; state?: string; version?: string; source: string; unit?: string; mark?: string }[];
};
export type Premap = PremapFound & { dependencies: (Dependency & { unit: string })[] };

// An entry point: what starts it, where, and the function that answers.
export type Entry = { kind: string; name: string; method: string; site: string; handler: string };
// The calls the link rules join to nothing, the first of them, and how many they are.
export type Unlinked = {
  gaps: (ViewGap & { site: string; symbol: string })[]; count: number; available?: boolean; source_gap_count?: number;
};

export const ORPHAN_WRITES = Symbol('orphan writes');  // a view of its own, never sent to the server as a card's id
export type PathCard = {
  card_id: string; handler: string; kind: string; site: string; event: string; label?: string; handler_source?: string; handler_confidence?: string;
};
export type PathStep = {
  n: number; parent?: number; type?: string; from: string; to?: string; site: string; end?: string; origin?: string; resolver?: string;
  confidence?: string; conflict?: boolean; reason?: string;
};
export type PathEffect = { n: number; writer: string; site: string; effect: string; reason: string; stopped_at?: string };
export type PathResult = {
  run_id?: string; reason?: string; offset: number; count: number; next_offset: number | null;
  card?: PathCard; cards?: PathCard[]; steps?: PathStep[]; effects?: PathEffect[]; writes?: number; reached?: number; without_entry?: number;
};
// A page of evidence: the entries (`id` null), the steps of one, or the writes without an entry. The pages before it are of the
// same run and rules.
export type PathPage = {
  run: string; id: string | typeof ORPHAN_WRITES | null; offset: number; previous: PathPage | null; result?: PathResult; error?: string;
};

export type Call = { source: string; target: string; status?: string; conflict?: boolean; evidence: { path: string; line?: number }[] };
// The symbols and the calls of the file in the details, asked when it is chosen.
export type Symbols = {
  file: string; loading?: boolean; error?: string; symbols?: { id: string; name: string; lines?: number[]; freshness?: string }[]; calls?: Call[];
};

// The text of the file on the code screen, asked when it is chosen.
export type Source = { file: string; loading?: boolean; error?: string; text?: string; lines?: number };

export type EngineDraft = Partial<Engine> & { api_key: string };
export type EngineWork = 'save' | 'probe' | 'forget' | 'harnesses' | 'models' | 'profile';
export type Asked = { run: string; agent?: { id: string; name: string }; question: string; state: string; text: string; tools: string[]; cause: string | null; ms?: number };

export type Snapshot = Readonly<{
  kept: Kept;
  server: AppState | null; serverError: string;
  checked: Checked | null; checkedUrl: string; branch: string; checking: boolean; checkError: string;
  selecting: boolean; selectError: string; retrying: boolean;
  premap: Premap | null; premapError: string;
  entries: readonly Entry[] | null; entriesError: string;
  unlinked: Unlinked | null; unlinkedError: string;
  graph: Graph | null; graphError: string; graphLoading: boolean;
  flows: readonly FlowSummary[]; flowsLoading: boolean; flowsError: string; activeFlowRef: string | null; activeFlow: FlowDetail | null; flowLoading: boolean; flowEdge: string | null;
  groupWanted: boolean;
  flowWanted: boolean;  // the graph screen is to show the details of the flow chosen elsewhere (the overview)  // the graph screen is to show the details of the group it is read from: the person chose it
  engineFromStep: boolean;  // a step of the analysis led to the engine, which leads back to it
  planGraph: boolean;  // the live preview & progress DAG of the plan, inside the Analysis screen
  pathPage: PathPage | null;
  symbols: Symbols | null;
  source: Source | null;
  findings: Findings | null; findingsError: string;  // what the reviews of this run kept
  security: SecurityReport | null; securityError: string;  // the dependency check on the local catalog, asked by the list of the problems
  problem: string;  // the problem chosen in that list, by its key
  changes: Changes | null; changesError: string; changesLoading: boolean;
  changeBase: string;  // the commit the person compares with; empty, the one before
  changeFile: string; changeReviewed: readonly string[];  // the changed file in view, and those ticked as read
  codeAsked: number;  // counts the times a place in the code was asked: the same line asked again is brought back in sight
  events: readonly RunEvent[];
  engineDraft: EngineDraft | null; engineSaid: string; engineSaidAt: number; engineTone: '' | 'good' | 'bad'; engineBusy: readonly EngineWork[];
  analysisProfile: string;
  harnesses: HarnessCatalog | null; models: ModelCatalog | null;
  question: string; asked: readonly Asked[];  // the questions on the run in view, oldest first
  dialogue: import('./dialogue.ts').Dialogue;  // the conversation of the UI exploration, as read so far
  dialogueBusy: string;  // the request being answered (its id), or `say` while the person's words are sent
  hostsReplying: { key: string; reply: Reply } | null;  // the answer being sent, and the group it is for (`groupKey`)
  project: Project | null; projectError: string;  // the project file's history and conflicts, read with the graph
  fieldHistories: Readonly<Record<string, readonly FieldEntry[]>>;  // the field histories read, by `fieldKey`
  objectHistories: Readonly<Record<string, ObjectHistory>>;  // the object histories read, by `fieldKey` with no field
  records: Readonly<Records> | null; recordsError: string;  // the records of the file of the kind chosen, read at their `head`
  recordKind: RecordKind;  // the kind of records chosen in «Schede»: the symbols' cards until another is chosen
  projectBusy: string;  // what is being sent to the project file: an edit, a resolution, a copy
  projectDialog: 'open' | 'save' | null;  // the open/save project file dialog, null while closed
  commandDraft: CommandDraft | null;  // the form of the window of the commands, null while it is closed
  commandBusy: string;  // what is being sent about a command: `set`, the `workOf` a kept one, or the start of the list (`run`, `skip`)
  commandPicks: Picks;  // what the person picked in the list of the commands to run, by slot, until it is started
  envDrafts: EnvDrafts;  // variable profile, per-variable source, CI steps and unsent custom values by slot (`T3.B.35`)
  unsentStarts: Unsent;  // what the server said of the starts with those two, not sent yet
  memoryDraft: string | null;  // what the person typed as the memory of the project's containers, null while nothing (`memoryField`)
  machine: Machine | null; machineError: string; machineTurning: '' | 'start' | 'stop';  // the Linux machine, as last read; what the person asked of it
  machineFresh: boolean;  // `machine` is the last answer to who watches it now: not one left there from before, nor one that a failed reading followed
  machineLog: { name: string; found: MachineLog | null; error: string } | null;  // what the container in the details prints, null with none there
  vaultView: VaultView | null;  // what the window of the vault shows, null while it is closed
  vaultBusy: boolean; vaultError: string;  // whether the server is being asked from it, and why it refused
}>;

type Run = Pick<Snapshot, 'server'>;
const FINAL: readonly unknown[] = ['fresh', 'partial', 'unavailable', 'failed', 'off', 'stopped'];  // the same as `FINAL` of daodan/core/app.py
export const ctx = (s: Run): Context | null => s.server?.context ?? null;
export const isOpenedFile = (s: Run) => Boolean(ctx(s)?.opened_file);
// The server remembers the head at opening. The working copy's project.head advances with local edits.
export const openedRevision = (s: Run) => isOpenedFile(s) ? s.server?.project?.rev ?? null : null;
export const slug = (c: Context | null) =>
  (!c ? '' : c.repository.owner ? `${c.repository.owner}/${c.repository.name}` : c.name || c.repository.name);
export const pass = (s: Run): Pass => s.server?.run?.pass ?? {};
export const complete = (s: Run) => ctx(s) !== null && FINAL.includes(pass(s).state);  // the pipeline is over, well or not
export const viewingPaths = (s: Pick<Snapshot, 'kept' | 'server'>) =>
  s.kept.screen === 'analysis' && s.kept.analysisStage === 'assemble_graph' && complete(s);
