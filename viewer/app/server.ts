// What the local server answers, and how the page asks it: as the map's page does, and by a stream, which takes no headers, so the
// token is in its address.
import { createHttp } from '../src/http.ts';
import type { Fetch } from '../src/http.ts';

export type Context = {
  repository: { owner: string; name: string; url?: string };
  branch: string; commit: string; run_id: string;
  opened_file?: string; name?: string;
  protected?: boolean;  // a password protects the opened file
};
export type Job = { state: string; step?: string | null; detail?: string };
// The bytes free and needed of an analyzer that did not start for want of memory.
export type Memory = { free: number; needed: number };
export type Pass = { state?: string | null; reason?: string | null; memory?: Memory | null };
// `within`: the phase the action under way has opened since that count, its folder, and how far the tool of that phase says it is
// (`tool_progress.mark`): `done` of `total`, or `done` alone where the tool does not know the whole, and when it last `moved`.
export type Within = { at?: string; phase: string; root?: string; unit?: string; done?: number; total?: number; moved?: string };
export type RunProgress = { step?: string; analyzer?: string | null; message?: string; done: number; total: number; within?: Within };
// Daodan's Linux machine (`daodan/core/machine.py`), read while its page is in view, and a container in it with what it uses now.
export type MachineBox = {
  name: string; role: string; phase: string | null; state: string; image: string; since: string | null; readable: boolean;
  cpu?: number | null; memory?: number | null; memory_used?: string | null; network?: string | null; disk?: string | null;
};
export type Machine = {
  state: 'on' | 'off' | 'starting' | 'stopping' | 'no_answer' | 'unavailable'; cause?: string; remedy?: string;
  busy?: boolean; analysis?: boolean;  // an operation holds it; the analysis in view runs
  memory?: { total: number; used: number }; disk?: { used: number; free: number; drive: string } | null; containers?: MachineBox[];
  quiet?: number | null;  // the seconds in which no container that runs used the CPU, the network or the disk; null: not known yet
};
export type MachineLog = { state: 'shown' | 'private' | 'withheld' | 'gone' | 'no_answer'; text?: string };
export type EngineProfile = {
  id: string; label: string; source: 'saved' | 'mukade' | 'vago' | 'env';
  engine: string; endpoint?: string; base_url?: string; model?: string; protocol?: string; effort?: string;
  harness_exe?: string; harness_root?: string; harness_target?: string; api_key?: string;
};
export type Engine = {
  engine: string | null; engines: string[]; endpoint?: string; base_url?: string; model?: string; api_key?: string; unkept?: string | null;
  protocol?: string; protocols?: string[]; effort?: string;
  harness_exe?: string; harness_root?: string; harness_target?: string;
  profile_id?: string | null; profile_label?: string; active_profile?: string | null; profiles?: EngineProfile[];
  vago?: boolean; mukade?: boolean;
};
type HarnessInstallation = {
  target: string; harness: string; display: string; name: string; kind: string; bundled: boolean;
  status: string; active: boolean; version: string | null; executable: string | null; home: string | null; selectable: boolean;
};
export type HarnessCatalog = { available: boolean; vago: string | null; installations: HarnessInstallation[]; error: string | null };
type ModelOption = {
  spec: string; id?: string | null; provider?: string | null; name?: string | null;
  efforts: string[]; default_effort?: string | null; hidden?: boolean;
};
export type ModelCatalog = { ok: boolean; harness: string; source: string | null; note: string | null; models: ModelOption[]; error: string | null };
export type Links = {
  state: string; cause?: string | null; routes?: { called: number; offered: number; linked: number }; gaps?: number; stores?: number;
};
type Review = { count?: number; ids?: string[] };
export type Mapped = {
  state: string; cause?: string | null; needs_review?: { nodes?: Review; flows?: Review; refused_proposals?: Review };
  discovery?: { count?: number; effect_coverage?: { without_entry?: number } };
};
// A host a tool of the project asked to reach outside the registries: its port, the address it resolves to (null where it does
// not), whether that address is in the user's own network, and the files of the project that declare it.
export type HostRequest = { host: string; port: number; address: string | null; network: boolean; declared_in: string[] };
// The requests of one tool, answered together.
export type HostGroup = { tool: string; project: string; analysis?: string; requests: HostRequest[] };
// A command the person or the assistant stated for a folder of the project (`commands.py`): what runs its tests, starts or builds
// it, as its words, with its `author` and the instant it was stated, kept in the project file. `by` `user` is `confermato`,
// `assistant` `proposto`, and so is one of another author than the person until the person confirms it; one the person confirmed
// keeps `proposed_by`. A `tests` one has the `runner` it starts.
export type CommandKind = 'tests' | 'starts' | 'builds';
export type Command = {
  kind: CommandKind; root: string; argv: string[]; by: 'user' | 'assistant'; grade: 'confermato' | 'proposto';
  author: string; stated_at: string; port?: number; surface?: string; runner?: string; proposed_by?: 'assistant';
};
// The encrypted file of the values and the files the person gives (`daodan/core/vault.py`): `none` until they choose its password,
// `locked` until they type it, at each opening of Daodan. `plain`: some, given before there was a vault, are still in the clear.
export type Vault = { state: 'none' | 'locked' | 'open' | 'unreadable'; cause: string | null; path: string; plain: boolean };
// The one plan of the run (`codebase_map_status.plan`, `daodan snapshot plan`): the nine steps in order with their state, what a run
// may reach, the actions with theirs, and the gaps. The states and kinds are the server's closed lists (`plan.STATES`,
// `plan.ACTION_STATES`, `plan.ACTIONS`); `viewer/test/plan.json` is checked against them.
type StepState = 'pending' | 'running' | 'done' | 'failed' | 'skipped';
type Result = { outcome?: 'total' | 'partial' | 'none'; reused?: boolean };
export type PlanStep = Result & {
  id: string; state: StepState; executes: 'no' | 'container'; stops: boolean; cause?: string | null; remedy?: string | null;
  started_at?: string; ended_at?: string;
  security?: import('./security.ts').Receipt;
  requested?: boolean;
  work?: (Result & { analyzer: string; root: string; runner?: string | null; target?: string; state: string;
    declared_in?: string | null; tests?: { path: string; state: 'passed' | 'failed' | 'not_run'; exit?: number }[] })[];
  actions?: Pick<PlanAction, 'id' | 'kind' | 'state' | 'outcome' | 'reused' | 'cause' | 'remedy'>[];
  problems?: { kind?: string; cause?: string; remedy?: string; analyzer?: string; language?: string }[];
};
type ActionKind = 'read' | 'recognize' | 'model' | 'entries' | 'resolve' | 'observe' | 'explore' | 'assemble' | 'security';
export type PlanAction = Result & {
  id: string; step: string; kind: ActionKind; project_code: boolean; container: boolean;
  target: { languages?: string[]; files?: number; unit_kinds?: string[]; source?: string; technologies?: number; root?: string; surface?: string | null };
  state: StepState | 'not_possible' | 'awaiting_approval';
  needs?: string[];  // upstream node ids this action waits on (`plan.plan`)
  started_at?: string; ended_at?: string;  // of the analyzer of a `resolve`, `observe` or `explore` action that started (`plan._events`)
  tools?: string[]; phases?: string[]; hosts?: string[]; gap?: string; cause?: string | null; remedy?: string | null; memory?: Memory;
  by?: Command['by']; grade?: Command['grade'];  // an app explored with a command the person or the assistant stated
  alternatives?: Alternative[];  // of an `observe` or `explore` action: every command that could fill its slots
  none_chosen?: { kind: Alternative['kind']; root: string; runner: string | null }[];  // its slots the person chose none for
  variables?: SlotVariables[];  // of an `observe` or `explore` action: per-slot environment variables and CI pre-steps (`T3.B.35`)
};
// Where a command comes from (`dynamic.SOURCES`): the person, the assistant's proposal, the CI, a file of the project, the tool's
// convention.
export type CommandSource = 'user' | 'assistant' | 'ci' | 'project' | 'convention';
export type EnvProfile = 'ci' | 'example' | 'kubernetes';
type EnvOptionKind = 'ci' | 'ci-job' | 'example' | 'dotenv' | 'kubernetes' | 'user';
export type EnvOption = {
  id: string; kind: EnvOptionKind; source: string; value: string | null; hidden: boolean; other_folder: boolean;
  folder?: string; step_name?: string; has_value?: boolean;
  partial?: boolean;  // of the Kubernetes manifests: not every container that runs the command gets it, so no profile picks it
};
export type EnvVariable = {
  name: string; preselected: string | null; chosen: string | null; options: EnvOption[];
  left_out?: boolean;  // the person chose to give none, which differs from no choice made yet
  manual?: 'secret' | 'cluster';  // the Kubernetes manifests give it and Daodan leaves its value to the person
};
export type CiStepOption = {
  declared_in: string; name?: string; cwd: string; folder: string; other_folder: boolean; preselected: boolean; chosen: boolean;
};
export type SlotVariables = {
  kind: 'tests' | 'starts'; root: string; runner: string | null; suite?: string;
  profiles: EnvProfile[]; default_profile: EnvProfile | null; profile_asked?: boolean; profile: EnvProfile | null;
  items: EnvVariable[]; ci_steps: CiStepOption[];
};
// One command that could run in a slot (`plan._alternatives`): the tests of a runner in a folder, or the start of a folder. `argv` is null
// where the project declares it without words (a script of `package.json`); `unit` is the module of the map that holds its folder, null
// where none does; `preselected` is the one it arrives with (never the assistant's proposal), `chosen` the one the person chose.
export type Alternative = {
  kind: 'tests' | 'starts'; root: string; runner?: string | null; suite?: string; source: CommandSource; declared_in: string | null;
  argv: string[] | null; unit: { id: string; name: string } | null; preselected: boolean; chosen: boolean;
  by?: Command['by']; grade?: Command['grade']; proposed_by?: 'assistant'; author?: string; surface?: string; port?: number | null;
  mode?: string | null;
  deployed?: { port: number; declared_in: string };  // of a start that declares no port: the one its Kubernetes manifests give
  variables?: SlotVariables | null;  // of a start whose manifests give it others than its folder's list says: null where it has none
  files?: StartFile[];  // of a start: the files its Kubernetes manifests mount and the person can supply
  given_port?: number;  // of a start: the port the person gave it; `port` is the one it declares
  readiness?: Readiness;  // of a start: what the server foresees; none in a file opened to read
};
// A file a start finds at `path` in its container; `saved` where the person supplied one, kept in the vault alone.
export type StartFile = { path: string; saved: boolean };
// What a start has and lacks before it is approved (`recipe.foreseen`). `kind` is a reason of the start recipe, `about` the variable, the
// service or the file it concerns, `settled_by` the observation that ends a doubt.
export type ReadinessState = 'ready' | 'to_verify' | 'incomplete';
export type ReadinessReason = { kind: string; state: ReadinessState; about?: string | null; settled_by?: string; gap?: string };
export type Readiness = { state: ReadinessState; reasons: ReadinessReason[] };
export type Foreseen = { starts: (Readiness & { root: string })[] };  // the answer of `/api/app/foresee`
export type Policy = {
  network: { canonical: string[]; approved: string[]; blocked: string[]; other: string; answered_in: string };
  container: { engine: string; cause?: string; remedy?: string };
  // The memory, in GB, of each container that builds, tests and starts the project: `kept` what the person set on this PC, `default` without it.
  memory_gb?: { kept: number | null; default: number };
};
export type PlanGap = { kind: string; detail: string; remedy?: string; language?: string; files?: number };
export type Plan = { steps: PlanStep[]; policy: Policy; actions: PlanAction[]; gaps: PlanGap[] };
export type AppState = {
  context?: Context | null;
  job?: Job;
  run?: { pass?: Pass; progress?: RunProgress | null; plan?: Plan | null } | null;
  engine?: Engine;
  mcp?: { command: string; args: string[] } | null;
  mcp_ready?: string;
  asked?: { state: string; question?: string; cause?: string | null };
  links?: Links;
  mapped?: Mapped;
  egress?: HostGroup[];
  dialogue?: DialogueSummary | null;  // the conversation of the selected checkout's UI exploration, null without a checkout
  vault?: Vault;
  locked_file?: string | null;  // the name of an opened file that waits for its password
  locked_file_edited?: boolean;  // that file was open when Daodan started again: the copy that waits holds the changes made since
  commands?: Command[];  // the selected checkout's or the opened document's
  offer?: { state: 'idle' | 'running' | 'done' | 'skipped' | 'failed'; cause: string | null };  // the commands planned again after one is set
  project?: { state: string; rev?: number | null; cause?: string | null };  // the repository's project file, written at each analysis
};

// The conversation of a UI exploration with the person (`ui_dialogue.py`). The state says how far it is and which requests wait; the
// messages are read from `/api/app/dialogue`. A screenshot has its PNG in base64; a request its id, what it asks and its state, and
// of a secret answer only that it was given.
export type DialogueSummary = { token: string; next: number; waiting: string[] };
type DialogueAsk = { kind: 'input' | 'choice' | 'secret'; question: string; context?: string; options?: string[] };
type AskState = 'waiting' | 'answered' | 'declined' | 'expired';
export type DialogueMessage = {
  n: number; at: string; from: 'explorer' | 'person'; kind: 'update' | 'screenshot' | 'ask' | 'said'; text: string;
  image?: string; id?: string; ask?: DialogueAsk; state?: AskState; answer?: string;
};
export type DialoguePage = { token: string; next: number; messages: DialogueMessage[]; asks: { id: string; state: AskState; answer?: string }[] };

// A phase of the modules' run in Kiri (`run_and_observe`, the analyzer `app`) with what the core says of it: the data alone,
// the words are `phaseWords`' (`notices.ts`).
export type ModulePhase = {
  phase?: string; root?: string; tool?: string; version?: string; path?: string; outcome?: string; state?: string;
  during?: string;  // of the phase `memory`: the step (`build`, `test`, `start`) a process of which the kernel killed at the memory limit
  technologies?: string[]; toolchains?: { tool: string; version?: string; declared_in: string }[]; services?: string[];
  dependency_manager?: string | null; versions?: Record<string, string>;
};
// An event of the run's own journal (`run`), or of its pipeline.
export type RunEvent = {
  run?: boolean; event?: string; timestamp?: string; message: string;
  kind?: string; step?: string; analyzer?: string; level?: string; at?: string;
  data?: { cause?: string; gap?: { detail?: string; remedy?: string }; outputs?: string[]; inputs?: string[] } & ModulePhase;
};
export type Cursors = { after: number; pipeline_after: number; pulse_after: number };
export type EventsFrame = {
  run_events: { run_id: string; next_cursor: number; events: RunEvent[]; pipeline: { next_cursor: number; events: RunEvent[] } };
  pulse: { next_cursor: number };
};

export type Checked = {
  state: 'accessible' | 'not_accessible' | 'network' | 'empty'; detail?: string;
  repository: Context['repository']; default: string; branches: { name: string; commit: string }[];
};

// What the page takes from where it runs: the browser, or a test.
export type Host = {
  token: string;
  fetch: Fetch;
  stream: (address: string) => EventSource;
  storage: () => Pick<Storage, 'getItem' | 'setItem'>;  // called inside a try: a browser may refuse it
  session: () => Pick<Storage, 'getItem' | 'setItem'>;  // the same, kept as long as the window: what lasts one run of the server
};

export const createServer = ({ token, fetch, stream }: Host) => ({
  ...createHttp(fetch, token),
  stream: (run: string, cursors: Cursors) => stream(`/api/stream?${new URLSearchParams({
    token, max_seconds: '60', run, after: String(cursors.after), pipeline_after: String(cursors.pipeline_after), pulse_after: String(cursors.pulse_after),
  })}`),
});
