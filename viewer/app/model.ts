// The App's model: its state, what it asks the server and what it keeps in the browser. It draws nothing: the page reads
// `snapshot()`, which is one object until something changes, and calls the functions below.
import type { Notify } from '@acaprino/sigrid/shell';
import { causeOf, whenFree } from '../src/http.ts';
import { markAddress } from '../src/marks.ts';
import { reconcileProfile } from '../src/profiles.ts';
import { blockGroupOf, parseFlowDetail, parseFlowList } from '../src/projection.ts';
import { FAILURE } from '../src/words.ts';
import {
  commandList, confirmBody, confirmedWords, draftOf, ENV_NAME_RE, ENV_NONE, ENV_USER, fileWords, fileWork, foreseeBody, isReady, memoryField, removeBody, removedWords, runBody,
  runOff, runWords, setBody, setWords, unsentOf, withMemory, workOf,
} from './commands.ts';
import type { Changes } from './changes.ts';
import type { CommandDraft, EnvDraft } from './commands.ts';
import { behind, joined, NO_DIALOGUE, secretAsk } from './dialogue.ts';
import { groupKey, repliedWords, replyBody } from './egress.ts';
import type { Reply } from './egress.ts';
import { engineDestination, isAsking, isLocalHarness, needsEndpoint, NEW_PROFILE, NO_ENGINE, selectedAnalysisProfile } from './engine.ts';
import { aroundOf, endName, graphKey, graphQuery, openWithout, rootOf, shownOpen, shownProfile } from './graph.ts';
import type { Graph } from './graph.ts';
import { firstStep, onPath, REPOSITORY, SHOWS_PREMAP } from './path.ts';
import { accessible, preferredBranch, repositorySlug, urlError } from './repository.ts';
import { confirmAnswersBody, confirmedAnswersWords, editBody, fieldKey, fieldQuery, objectQuery, pathError, recordEditBody, recordsQuery, releaseBody } from './project.ts';
import type { Conflict, Field, FieldEntry, Keep, ObjectHistory, NetworkAnswer, Project, ProjectLogs, RecordKind, Records, Revision } from './project.ts';
import type { Findings } from './problems.ts';
import type { SecurityReport } from './security.ts';
import { createServer } from './server.ts';
import type { AppState, Checked, Command, CommandKind, Cursors, DialoguePage, Engine, EnvProfile, EventsFrame, Foreseen, HarnessCatalog, Host, HostGroup, Machine, MachineLog, ModelCatalog, RunEvent } from './server.ts';
import { ctx, isOpenedFile, ORPHAN_WRITES, slug, viewingPaths } from './snapshot.ts';
import type { Asked, EngineDraft, EngineWork, Entry, PathPage, PathResult, PremapFound, Snapshot, Source, Symbols, Unlinked } from './snapshot.ts';
import { OF_THE_RUN, readKept, STORAGE, VAULT_LATER } from './storage.ts';
import type { CodeMode, Kept, Place, Stage } from './storage.ts';
import { asksFirst, isShut } from './vault.ts';
import type { VaultView } from './vault.ts';

const RECONNECT_MS = 4000;  // a stream that said nothing is opened again after this
const ANSWER_MS = 700;
const MACHINE_MS = 4000;  // from an answer of the Linux machine to the next question, while its page is in view
const FORESEE_MS = 300;  // after the last change of a command's choices, its starts are asked about
const MAX_EVENTS = 1000;

function parseJson<T>(raw: unknown): T | undefined {
  if (typeof raw !== 'string') return undefined;
  try { return JSON.parse(raw) as T; } catch { return undefined; }
}
function refusedGroupId(cause: string): string | null {
  const match = /to open: ("(?:\\.|[^"\\])*")$/.exec(cause);
  if (!match) return null;
  const parsed = parseJson<unknown>(match[1]);
  return typeof parsed === 'string' ? parsed : null;
}

type Answer = { events: { kind: string; name?: string; arguments?: unknown }[]; next: number; state: string; text: string; cause: string | null; elapsed_ms?: number };
export type Model = ReturnType<typeof createModel>;

export function createModel(host: Host) {
  const { get, post, upload, stream } = createServer(host);
  const stored = readKept(host.storage);
  let storageAvailable = stored.available;
  let now: Snapshot = {
    kept: stored.kept, server: null, serverError: '',
    checked: null, checkedUrl: '', branch: '', checking: false, checkError: '', selecting: false, selectError: '', retrying: false,
    premap: null, premapError: '', entries: null, entriesError: '', unlinked: null, unlinkedError: '',
    graph: null, graphError: '', graphLoading: false,
    flows: [], flowsLoading: false, flowsError: '', activeFlowRef: null, activeFlow: null, flowLoading: false, flowEdge: null, flowWanted: false, codeAsked: 0,
    groupWanted: false,
    engineFromStep: false, planGraph: false, pathPage: null, symbols: null, source: null, findings: null, findingsError: '', security: null, securityError: '', problem: '',
    changes: null, changesError: '', changesLoading: false, changeBase: '', changeFile: '', changeReviewed: [], events: [],
    engineDraft: null, engineSaid: '', engineSaidAt: 0, engineTone: '', engineBusy: [], analysisProfile: '', harnesses: null, models: null, question: '', asked: [],
    hostsReplying: null, dialogue: NO_DIALOGUE, dialogueBusy: '', project: null, projectError: '', fieldHistories: {}, objectHistories: {}, records: null, recordsError: '', recordKind: 'card', projectBusy: '', projectDialog: null, commandDraft: null, commandBusy: '',
    commandPicks: {}, envDrafts: {}, unsentStarts: {}, memoryDraft: null, machine: null, machineError: '', machineFresh: false, machineTurning: '', machineLog: null, vaultView: null, vaultBusy: false, vaultError: '',
  };
  const listeners = new Set<() => void>();
  // What no screen draws: which run and groups the last answers are of, the question whose answer is awaited, the check and the
  // choice in course, and where the stream arrived.
  let graphRun = '', graphAsked = 0, changesRun = '', changesAsked = 0;
  // The records asked and not answered yet: their run, head and kind; an answer for other ones is dropped (`loadRecords`).
  let recordsAsked = '';
  let dialogueRead: Promise<void> | undefined;  // the conversation is being read: one reading at a time, which who asks meanwhile waits for
  let flowsRun = '', flowsAsked = 0, flowsFailed = '', flowDetailKey = '', flowDetailAsked = 0;
  let generation = 0, choosing = false, modelsAsked = 0;
  let eventsRun = '', cursors: Cursors = { after: 0, pipeline_after: 0, pulse_after: 0 };
  let activeSource: EventSource | null = null;
  let reconnectTimer: ReturnType<typeof setTimeout> | null = null;
  let observing = false;
  let foreseeTimer: ReturnType<typeof setTimeout> | undefined, foreseeAsked = 0;
  let vaultWaited: ((open: boolean) => void) | undefined;  // what needs the vault goes on once its window closes

  // Nothing of a protected file is written in the clear: where the person was in it, and what asked in it, stay in the page's memory.
  function save() {
    const kept = ctx(now)?.protected ? { ...now.kept, ...OF_THE_RUN, requestsClosed: [] } : now.kept;
    try { host.storage().setItem(STORAGE, JSON.stringify(kept)); } catch { storageAvailable = false; }
  }
  function set(patch: Partial<Snapshot>) {
    // The same words said twice are two outcomes of the engine's form: the count tells them apart.
    now = { ...now, ...patch, ...(patch.engineSaid && { engineSaidAt: now.engineSaidAt + 1 }) };
    if (patch.kept) save();
    for (const listener of [...listeners]) listener();
  }
  const keep = (patch: Partial<Kept>) => set({ kept: { ...now.kept, ...patch } });

  let notify: Notify = () => undefined;  // the shell's, from `start` on
  // A result takes the place of the same one still there; an error stays until it is closed.
  const say = (text: string, kind?: 'error') => notify(text, kind ? { kind } : { id: text });
  const sayBusy = () => say(FAILURE.retried);

  // -- the server --------------------------------------------------------------------------------------------------

  function stopObserving() {
    observing = false;
    if (reconnectTimer !== null) {
      clearTimeout(reconnectTimer);
      reconnectTimer = null;
    }
    if (activeSource) {
      activeSource.onerror = null;
      activeSource.close();
      activeSource = null;
    }
  }

  // The page observes `/api/stream`: the app's state (`app`) first and whenever it changes, the run's events (`snapshot`,
  // `update`) as they are written. A stream lasts a minute and opens again from the cursors; nothing asks on a timer.
  function observe() {
    if (!observing) return;
    const source = stream(eventsRun, cursors);
    activeSource = source;
    let heard = false;
    source.addEventListener('app', message => {
      if (activeSource !== source) return;
      const found = parseJson<AppState>(message.data);
      if (!found || typeof found !== 'object' || Array.isArray(found)) { heard = false; set({ serverError: 'risposta dello stream non valida' }); return; }
      heard = true;
      applyState(found);
    });
    for (const name of ['snapshot', 'update']) {
      source.addEventListener(name, message => {
        if (activeSource !== source) return;
        const found = parseJson<EventsFrame>(message.data);
        if (!found || typeof found !== 'object' || !found.run_events?.pipeline || !found.pulse) { heard = false; set({ serverError: 'risposta dello stream non valida' }); return; }
        heard = true;
        applyEvents(found);
      });
    }
    source.addEventListener('failure', message => {
      if (activeSource !== source) return;
      heard = false;
      const parsed = parseJson<{ error?: string }>(message.data);
      set({ serverError: parsed?.error || 'errore nello stream del server' });
    });
    source.onerror = () => {  // the stream ended, or the server did not answer it: after a frame again at once
      if (activeSource !== source) return;
      activeSource = null;
      source.close();
      if (!heard) set({ serverError: now.serverError || 'lo stream del server non risponde' });
      if (observing) reconnectTimer = setTimeout(() => { reconnectTimer = null; observe(); }, heard ? 0 : RECONNECT_MS);
    };
  }

  function applyState(found: AppState) {
    const before = now.server, c = ctx({ server: found });
    const linked = before !== null && before.links?.state !== 'done' && found.links?.state === 'done';  // new links: a new graph
    const mappingChanged = before !== null && found.mapped?.state !== 'running' && JSON.stringify(before.mapped) !== JSON.stringify(found.mapped);
    // A step of the plan of the same run is done, or up to date, now: what it wrote is read again.
    const was = new Map((before?.run?.plan?.steps ?? []).map(step => [step.id, step.state] as const));
    const grown = before !== null && c !== null && ctx({ server: before })?.run_id === c.run_id && (found.run?.plan?.steps ?? []).some(step =>
      (step.state === 'done' || step.state === 'skipped') && was.get(step.id) !== step.state);
    const patch: { -readonly [K in keyof Snapshot]?: Snapshot[K] } = { server: found, serverError: '' };
    // The window of the vault opens with the page, unless the person put it off, and follows a vault opened elsewhere: in the conversation, or with a copied file.
    if (found.vault && (before === null ? asksFirst(found.vault) && !vaultPutOff() : now.vaultView !== null && now.vaultView !== 'restart' && !now.vaultBusy)) patch.vaultView = found.vault.state;
    let kept = now.kept, ready = false;
    if (now.engineDraft === null) patch.engineDraft = { ...found.engine, api_key: '' };
    if (Array.isArray(found.engine?.profiles)) {
      const nextProfile = selectedAnalysisProfile({ server: found, analysisProfile: now.analysisProfile });
      if (nextProfile !== now.analysisProfile) patch.analysisProfile = nextProfile;
    }
    if (kept.runId !== (c?.run_id ?? '')) Object.assign(patch, dropRun());
    const first = firstStep({ server: found });  // the first step of the plan, once the state has one
    if (c && kept.runId !== c.run_id) {  // what the browser kept belongs to another run
      kept = { ...kept, analysisStage: kept.runId && kept.analysisStage !== REPOSITORY ? first ?? REPOSITORY : kept.analysisStage,
        runId: c.run_id, ...OF_THE_RUN, graphDepth: kept.graphDepth === 'near' ? 'all' : kept.graphDepth };  // no part of a graph nobody asked it of
    }
    if (!c && kept.runId) kept = { ...kept, runId: '', ...OF_THE_RUN };
    // What asked in a protected file names its hosts and its commands: once the file is no longer in view `save` writes what is kept.
    if (before && ctx({ server: before })?.protected && ctx({ server: before })?.run_id !== c?.run_id) kept = { ...kept, requestsClosed: [] };
    if (now.selecting && !choosing && found.job?.state !== 'preparing') {  // until the choice is answered, a frame is of what was before it
      patch.selecting = false;
      if (c && found.job?.state === 'ready') {
        ready = true;
        if (now.checked && first) kept = { ...kept, analysisStage: first };  // not while another address is being written
      }
    }
    if (linked || grown || mappingChanged || now.pathPage?.run !== c?.run_id) patch.pathPage = null;
    const recorded = before !== null && found.project?.state === 'done' && found.project.rev !== before.project?.rev;  // a new analysis
    if (kept !== now.kept) patch.kept = kept;
    set(patch);
    if ((runOff(before) && !runOff(found) || isShut(before?.vault) && !isShut(found.vault))
      && Object.keys({ ...now.commandPicks, ...now.envDrafts }).length) foreseeSoon();  // the list is of another plan, or has the values of the vault
    void loadDialogue();
    if (ready && c) say(`Contesto pronto: ${slug(c)} · ${c.branch}`);
    if (grown) {
      for (const page of [premapPage, entriesPage, unlinkedPage, securityPage]) page.stale();
      flowsRun = '';
      flowDetailKey = '';
    }
    if (linked) {
      unlinkedPage.stale();
      flowsRun = '';
      flowDetailKey = '';
    }
    if (recorded && c) reread();
    else if (c && (linked || (grown && drawsGraph()))) {
      graphRun = '';  // a graph still to come is of before the links or the step: dropped and asked again, as `reread` does
      graphAsked += 1;
      set({ graphLoading: false });
      loadGraph();
    }
    loadViews();
    settle();
  }

  function applyEvents(found: EventsFrame) {
    const run = found.run_events;
    const sameRun = eventsRun === run.run_id;
    const past: readonly RunEvent[] = sameRun ? now.events : [];
    eventsRun = run.run_id;
    cursors = { after: run.next_cursor, pipeline_after: run.pipeline.next_cursor, pulse_after: found.pulse.next_cursor };
    const kept = run.pipeline.events.filter(e => e.kind !== 'progress' && e.level !== 'debug');
    const added: RunEvent[] = [...run.events.map(e => ({ ...e, run: true })), ...kept];
    if (sameRun && !added.length) return;
    if (!sameRun && !now.events.length && !added.length) return;
    // The events are the run's chronicle: the views are read again when the plan says a step is done, not on an event.
    const merged = [...past, ...added];
    set({ events: merged.length > MAX_EVENTS ? merged.slice(-MAX_EVENTS) : merged });
    settle();
  }

  // The screens that read the whole run: its graph, its flows and its files.
  const readsRun = () => now.kept.screen === 'graph' || now.kept.screen === 'overview' || now.kept.screen === 'code';
  const drawsGraph = () => now.kept.analysisStage !== REPOSITORY || readsRun();

  // Whether a step of the plan is over: what it writes is there.
  const over = (id: string) => (now.server?.run?.plan?.steps ?? []).some(step => step.id === id && (step.state === 'done' || step.state === 'skipped'));

  function loadViews() {  // what the stage on screen draws, read once a run
    const c = ctx(now);
    if (c && graphRun !== graphKey(c.run_id, now.kept) && drawsGraph()) loadGraph();
    if (c && readsRun()) {
      const profileKey = shownProfile(now.kept) ?? '';
      if (flowsRun !== `${c.run_id} ${profileKey}`) loadFlows();
      if (now.activeFlowRef !== null) {
        const wantKey = JSON.stringify([graphKey(c.run_id, now.kept), now.activeFlowRef]);
        if (flowDetailKey !== wantKey) loadFlowDetail(now.activeFlowRef);
      }
    }
    if (viewingPaths(now) && !now.pathPage) loadPathPage();
    const stage = now.kept.analysisStage;
    if (SHOWS_PREMAP.includes(stage) || (c && !isOpenedFile(now) && ['overview', 'code', 'graph'].includes(now.kept.screen))) premapPage.load();  // the graph's ways into the code ask which files are read
    if (c && !isOpenedFile(now)) {  // the sidebar counts the problems on every screen
      findingsPage.load();
      if (over('check_dependencies')) securityPage.load();
      if (now.kept.screen === 'code' && now.kept.codeMode === 'changes') loadChanges();
    }
    if (stage === 'find_entry_points' && over(stage)) entriesPage.load();
    if (stage === 'link_calls' && now.server?.links?.state === 'done') unlinkedPage.load();
  }

  // What the analysis can show: without a context the repository alone, and a step only while the plan has it.
  function settle() {
    if (!now.server || now.kept.screen !== 'analysis') return;
    const stage = now.kept.analysisStage;
    const shown: Stage = !ctx(now) || !onPath(now, stage) ? REPOSITORY : stage;
    if (shown !== stage) keep({ analysisStage: shown });
    if (now.planGraph && !now.server.run?.plan) set({ planGraph: false });
  }

  // Another run is in view, or the same one chosen again: what was read of it goes, and an answer still to come changes nothing.
  function dropRun(): Partial<Snapshot> {
    graphRun = '';
    flowsRun = '';
    flowDetailKey = '';
    for (const page of [premapPage, entriesPage, unlinkedPage, findingsPage, securityPage]) page.drop();
    changesRun = '';
    changesAsked += 1;
    graphAsked += 1;
    flowsAsked += 1;
    flowDetailAsked += 1;
    recordsAsked = '';
    foreseeAsked += 1;
    return { premap: null, premapError: '', entries: null, entriesError: '', unlinked: null, unlinkedError: '', graph: null, graphError: '',
      graphLoading: false, flows: [], flowsLoading: false, flowsError: '', activeFlowRef: null, activeFlow: null, flowLoading: false, flowEdge: null,
      flowWanted: false, planGraph: false, symbols: null, source: null, findings: null, findingsError: '', security: null, securityError: '', problem: '',
      changes: null, changesError: '', changesLoading: false, changeBase: '', changeFile: '', changeReviewed: [], asked: [], project: null, projectError: '', fieldHistories: {}, objectHistories: {}, records: null, recordsError: '', commandPicks: {}, envDrafts: {}, unsentStarts: {}, memoryDraft: null,
      dialogue: NO_DIALOGUE };
  }

  // What the page of a step reads of the run, once; read again when a step of it ends, and what is in sight stays meanwhile.
  function reader<Found>(path: string, take: (found: Found) => Partial<Snapshot>, said: (error: string) => Partial<Snapshot>) {
    let run = '', asked = 0;
    return {
      async load(): Promise<void> {
        const id = ctx(now)?.run_id;
        if (!id || run === id) return;
        const mine = ++asked, wanted = () => mine === asked;
        run = id;
        set(said(''));
        try {
          const found = await whenFree(() => get<Found>(path), sayBusy, wanted);
          if (found && wanted()) set(take(found));
        } catch (error) {
          if (!wanted()) return;
          run = '';
          set(said(causeOf(error)));
        }
      },
      stale() { run = ''; },
      drop() { run = ''; asked += 1; },
    };
  }
  const premapPage = reader<PremapFound>('/api/app/premap',
    found => ({ premap: { ...found, dependencies: found.units.flatMap(u => u.dependencies.map(d => ({ ...d, unit: u.name }))) } }), premapError => ({ premapError }));
  const entriesPage = reader<{ entries: Entry[] }>('/api/app/entries', ({ entries }) => ({ entries }), entriesError => ({ entriesError }));
  const unlinkedPage = reader<Unlinked>('/api/app/unlinked', unlinked => ({ unlinked }), unlinkedError => ({ unlinkedError }));
  const findingsPage = reader<Findings>('/api/findings', findings => ({ findings }), findingsError => ({ findingsError }));
  const securityPage = reader<SecurityReport>('/api/app/security', security => ({ security }), securityError => ({ securityError }));

  // The comparison with the commit chosen, once for each: another one asked meanwhile takes its place.
  async function loadChanges(): Promise<void> {
    const run = ctx(now)?.run_id, key = `${run} ${now.changeBase}`;
    if (!run || changesRun === key) return;
    changesRun = key;
    const mine = ++changesAsked, wanted = () => mine === changesAsked;
    set({ changesLoading: true, changesError: '' });
    const query = now.changeBase ? `?${new URLSearchParams({ base: now.changeBase })}` : '';
    try {
      const changes = await whenFree(() => get<Changes>(`/api/app/changes${query}`), sayBusy, wanted);
      if (changes && wanted()) set({ changes, changesLoading: false });
    } catch (error) {
      if (wanted()) set({ changesLoading: false, changesError: causeOf(error) });
    }
  }
  function compareWith(changeBase: string) {
    set({ changeBase, changeFile: '', changeReviewed: [] });
    loadChanges();
  }
  // What the code screen lists. The problems are read again each time they are opened: a review can have ended meanwhile.
  function showCode(codeMode: CodeMode) {
    if (codeMode === 'problems') findingsPage.stale();
    keep({ codeMode });
    if (now.kept.screen !== 'code') navigate('code');
    else loadViews();
  }

  async function loadGraph(): Promise<void> {
    const run = ctx(now)?.run_id;
    if (!run || now.graphLoading) return;
    const mine = ++graphAsked, wanted = () => mine === graphAsked;
    let open = shownOpen(now.kept), key = graphKey(run, now.kept);
    const ask = () => {  // a busy server is asked again for the groups and natures active by then
      open = shownOpen(now.kept);
      key = graphKey(run, now.kept);
      const query = graphQuery(now.kept).toString();
      return get<Graph>('/api/app/graph' + (query ? `?${query}` : ''));
    };
    // The first grouping is never drawn from an opened graph; on the graph screen the last group to close stays drawn until the answer.
    const left = now.kept.screen !== 'graph' && !open.length && now.graph !== null && now.graph.open.length > 0;
    set({ graphLoading: true, ...(left && { graph: null }) });
    try {
      const found = await whenFree(ask, sayBusy, wanted);
      if (!found || !wanted()) return;
      // A legacy edge without an id gets its original row number before any view filters the list.
      found.edges.forEach((edge, index) => { if (edge.id == null) edge.id = String(index); });
      graphRun = key;
      const graphRoot = rootOf(found, now.kept.graphRoot);  // a group just opened keeps the focus inside it
      const graphProfile = reconcileProfile(now.kept.graphProfile, found.profiles);
      const keptChanged = graphRoot !== now.kept.graphRoot || graphProfile !== now.kept.graphProfile;
      set({ graph: found, graphError: '', symbols: null, ...(keptChanged && { kept: { ...now.kept, graphRoot, graphProfile } }) });
      loadProject();
    } catch (error) {
      if (!wanted()) return;
      const cause = causeOf(error);
      const refusedId = open.length > 0 ? refusedGroupId(cause) : null;  // a group the run no longer shows: dropped, the others stay
      if (refusedId !== null) {
        graphRun = '';
        keep({ graphOpen: openWithout(now.kept.graphOpen, now.graph, refusedId) });
        say(`Il gruppo «${now.graph ? endName(now.graph, refusedId) : refusedId}» non si può più aprire nel grafo di questo run.`, 'error');
      } else { graphRun = key; set({ graphError: cause }); }
    } finally {
      if (wanted()) set({ graphLoading: false });
    }
    if (wanted() && graphRun !== graphKey(run, now.kept)) return loadGraph();  // the groups wanted changed meanwhile
  }

  // Flows of the active run, read from `/api/app/flow` once on the graph screen, and re-projected when open groups or profile change.
  async function loadFlows(): Promise<void> {
    const run = ctx(now)?.run_id;
    const profile = shownProfile(now.kept);
    const key = `${run ?? ''} ${profile ?? ''}`;
    if (!run || flowsRun === key) return;
    const mine = ++flowsAsked, wanted = () => mine === flowsAsked && ctx(now)?.run_id === run;
    flowsRun = key;
    set({ flowsLoading: true, flowsError: '' });
    const params = new URLSearchParams();
    if (profile) params.set('profile', profile);
    const query = params.toString();
    try {
      const json = await whenFree(() => get<unknown>('/api/app/flow' + (query ? `?${query}` : '')), () => undefined, wanted);
      if (json === undefined || !wanted()) return;
      const list = parseFlowList(json).flows;
      flowsFailed = '';
      const still = now.activeFlowRef !== null && list.some(item => item.ref === now.activeFlowRef);
      set({
        flows: list, flowsLoading: false,
        ...(now.activeFlowRef !== null && !still ? { activeFlowRef: null, activeFlow: null, flowLoading: false, flowEdge: null } : {}),
      });
    } catch (error) {
      if (!wanted()) return;
      flowsRun = '';  // not read: asked again with the next state, and the same cause is said once
      const cause = causeOf(error);
      set({ flows: [], flowsLoading: false, flowsError: cause, activeFlowRef: null, activeFlow: null, flowLoading: false, flowEdge: null });
      if (cause !== flowsFailed) say(cause, 'error');
      flowsFailed = cause;
    }
  }

  async function loadFlowDetail(ref: string): Promise<void> {
    const run = ctx(now)?.run_id;
    if (!run) return;
    const key = JSON.stringify([graphKey(run, now.kept), ref]);
    const mine = ++flowDetailAsked, wanted = () => mine === flowDetailAsked && now.activeFlowRef === ref && ctx(now)?.run_id === run;
    flowDetailKey = key;
    set({ flowLoading: true, activeFlow: null });
    const params = new URLSearchParams({ id: ref });
    graphQuery(now.kept).forEach((value, name) => params.set(name, value));
    try {
      const json = await whenFree(() => get<unknown>(`/api/app/flow?${params}`), sayBusy, wanted);
      if (json === undefined || !wanted()) return;
      set({ activeFlow: parseFlowDetail(json), flowLoading: false });
    } catch (error) {
      if (!wanted()) return;
      flowDetailKey = '';
      set({ activeFlow: null, flowLoading: false });
      say(causeOf(error), 'error');
    }
  }

  function selectFlow(ref: string | null) {
    if (ref === null) {
      flowDetailAsked += 1;
      flowDetailKey = '';
      set({ activeFlowRef: null, activeFlow: null, flowLoading: false, flowEdge: null });
      return;
    }
    const same = now.activeFlowRef === ref;
    set({ activeFlowRef: ref, ...(same ? {} : { activeFlow: null, flowEdge: null }) });
    if (!same || now.activeFlow === null) loadFlowDetail(ref);
  }
  const selectFlowEdge = (flowEdge: string | null) => set({ flowEdge });

  // -- the project file: its history and conflicts, and what the person changes by hand ---------------------------------

  // Logs can change without a new revision. Ask for them only when their panel is opened.
  const loadProjectLogs = () => get<ProjectLogs>('/api/app/project/logs');

  async function loadProject(): Promise<void> {
    const run = ctx(now)?.run_id, wanted = () => ctx(now)?.run_id === run;
    if (!run) return;
    try {
      const [history, found, network] = await Promise.all([
        whenFree(() => get<{ head: number; revisions: Revision[] }>('/api/app/project/history'), () => undefined, wanted),
        whenFree(() => get<{ conflicts: Conflict[] }>('/api/app/project/conflicts'), () => undefined, wanted),
        whenFree(() => get<{ answers: NetworkAnswer[] }>('/api/app/project/network'), () => undefined, wanted),
      ]);
      if (history && found && network && wanted()) {
        set({ project: { ...history, conflicts: found.conflicts, answers: network.answers } satisfies Project, projectError: '' });
      }
    } catch (error) {
      if (wanted()) set({ project: null, projectError: causeOf(error) });
    }
  }
  // The graph and the file read again: a choice made, a conflict settled, a file received or a new analysis. The file is read with
  // the graph (`loadGraph`), once; a graph still to come is of the file before, so it is dropped and asked again.
  function reread() {
    graphRun = '';
    flowsRun = '';
    flowDetailKey = '';
    graphAsked += 1;
    set({ graphLoading: false });
    loadGraph();
    if (now.kept.screen === 'graph') {
      loadFlows();
      if (now.activeFlowRef !== null) loadFlowDetail(now.activeFlowRef);
    }
  }
  // One at a time; what came of it is said, a refusal stays until it is closed. True when the server took it.
  async function projectWork(work: string, path: string, body: unknown, done: string): Promise<boolean> {
    if (now.projectBusy) return false;
    set({ projectBusy: work });
    try {
      await post(path, body);
      say(done);
      return true;
    } catch (error) {
      say(causeOf(error), 'error');
      return false;
    } finally {
      set({ projectBusy: '' });
    }
  }
  async function changeNode(ref: string, field: Field, value: string, summary = ''): Promise<boolean> {
    const ok = await projectWork('edit', '/api/app/project/edit', editBody(now.project, ref, field, value, summary), 'Modifica salvata nel file di progetto.');
    if (ok) reread();
    return ok;
  }
  async function releaseNode(ref: string, field: string): Promise<boolean> {
    const done = field === 'name'
      ? 'Nome ripristinato a quello dell’analisi.'
      : field === 'description' ? 'Descrizione ripristinata a quella dell’analisi.' : 'Il campo torna a seguire l’analisi.';
    const ok = await projectWork('release', '/api/app/project/release', releaseBody(now.project, ref, field), done);
    if (ok) reread();
    return ok;
  }
  // The value a field has, confirmed by the person: who wrote it stays (`project_file.confirm_field`).
  async function confirmNode(ref: string, field: Field): Promise<boolean> {
    const done = field === 'name' ? 'Nome confermato: chi l’ha scritto resta.' : 'Descrizione confermata: chi l’ha scritta resta.';
    const ok = await projectWork(`confirm ${field}`, '/api/app/project/confirm', releaseBody(now.project, ref, field), done);
    if (ok) reread();
    return ok;
  }
  // A field of a record written by the person, as its store would take it: who wrote it is the person, until it follows the
  // assistant again (`releaseRecord`).
  async function editRecord(ref: string, pointer: string, value: string | string[], summary = ''): Promise<boolean> {
    const ok = await projectWork('edit', '/api/app/project/edit', recordEditBody(now.project, ref, pointer, value, summary), 'Campo salvato nel file di progetto.');
    if (ok) reread();
    return ok;
  }
  async function releaseRecord(ref: string, pointer: string): Promise<boolean> {
    const ok = await projectWork(`release ${ref} ${pointer}`, '/api/app/project/release', releaseBody(now.project, ref, pointer),
      'Il campo torna al valore dell’assistente.');
    if (ok) reread();
    return ok;
  }
  // A field of a record confirmed by the person, by the record's key and the field's pointer: who wrote it stays.
  async function confirmRecord(ref: string, pointer: string): Promise<boolean> {
    const ok = await projectWork(`confirm ${ref} ${pointer}`, '/api/app/project/confirm', releaseBody(now.project, ref, pointer),
      'Campo confermato: chi l’ha scritto resta.');
    if (ok) reread();
    return ok;
  }
  // The records of the kind chosen at the head in view, read once for a run, a head and a kind: an answer that comes after another
  // run, head or kind was asked is dropped, and a refusal is said in their place, to be asked again.
  async function loadRecords(): Promise<void> {
    const head = now.project?.head, kind = now.recordKind, asked = `${ctx(now)?.run_id} ${head} ${kind}`;
    if (head === undefined || recordsAsked === asked || (now.records?.head === head && now.records.kind === kind)) return;
    recordsAsked = asked;
    try {
      const found = await get<Omit<Records, 'kind'>>(recordsQuery(kind));
      if (recordsAsked === asked) set({ records: { ...found, kind }, recordsError: '' });
    } catch (error) {
      if (recordsAsked === asked) set({ records: null, recordsError: causeOf(error) });
    } finally {
      if (recordsAsked === asked) recordsAsked = '';
    }
  }
  // Another kind chosen: its records are read by the screen that shows them.
  function pickRecordKind(kind: RecordKind): void {
    if (kind !== now.recordKind) set({ recordKind: kind, records: null, recordsError: '' });
  }
  // The history of one field at the head in view, read once: a refusal is said and can be asked again.
  async function loadFieldHistory(ref: string, field: string): Promise<void> {
    const head = now.project?.head, run = ctx(now)?.run_id;
    if (head === undefined || fieldKey(head, ref, field) in now.fieldHistories) return;
    try {
      const found = await get<{ head: number; history: FieldEntry[] }>(fieldQuery(ref, field));
      if (run === ctx(now)?.run_id && now.project?.head === head && found.head === head) {
        set({ fieldHistories: { ...now.fieldHistories, [fieldKey(head, ref, field)]: found.history } });
      }
    } catch (error) {
      say(causeOf(error), 'error');
    }
  }
  // The history of a node, a flow or an edge at the head in view, the analyses' revisions too, read once like a field's.
  async function loadObjectHistory(ref: string): Promise<void> {
    const head = now.project?.head, run = ctx(now)?.run_id;
    if (head === undefined || fieldKey(head, ref, '') in now.objectHistories) return;
    try {
      const found = await get<ObjectHistory>(objectQuery(ref));
      if (run === ctx(now)?.run_id && now.project?.head === head && found.head === head) {
        set({ objectHistories: { ...now.objectHistories, [fieldKey(head, ref, '')]: found } });
      }
    } catch (error) {
      say(causeOf(error), 'error');
    }
  }
  // A field of a node other than its name and description, confirmed by the person by its pointer: who wrote it stays.
  async function confirmFact(ref: string, pointer: string): Promise<boolean> {
    const ok = await projectWork(`confirm ${ref} ${pointer}`, '/api/app/project/confirm', releaseBody(now.project, ref, pointer),
      'Campo confermato: chi l’ha scritto resta.');
    if (ok) reread();
    return ok;
  }
  async function resolveConflict(conflict: number, keep: Keep): Promise<void> {
    if (await projectWork(`resolve ${conflict}`, '/api/app/project/resolve', { conflict_id: conflict, keep }, 'Conflitto risolto.')) reread();
  }
  // The network answers of a file received from someone: all confirmed, which become the person's, or none, which ask again.
  async function confirmAnswers(all: boolean): Promise<void> {
    const body = confirmAnswersBody(now.project?.answers ?? [], all);
    if (await projectWork(all ? 'answers' : 'no answers', '/api/app/project/network', body, confirmedAnswersWords(all))) loadProject();
  }
  const openProjectDialog = (which: 'open' | 'save' = 'open') => set({ projectDialog: which });
  const closeProjectDialog = () => set({ projectDialog: null });
  // What an opening answers: the file, shown, or one that waits for its password, which its window asks for (`LockedFile`).
  function applyOpened(answer: { state?: AppState } | undefined, done: string) {
    if (answer?.state?.locked_file) {
      set({ projectBusy: '', projectDialog: null });  // one window at a time
      applyState(answer.state);
      return;
    }
    graphRun = '';
    graphAsked += 1;
    set({ projectBusy: '', graphLoading: false });
    if (answer?.state) applyState(answer.state);
    if (isOpenedFile(now)) navigate('overview');
    if (graphRun === '' && !now.graphLoading) loadGraph();
    say(done);
  }
  // A project file opened by path or chosen from the disk: always reload graph/history, and show the overview when opened directly.
  async function openProject(path: string): Promise<boolean> {
    if (pathError(path)) { say(pathError(path), 'error'); return false; }
    if (now.projectBusy) return false;
    set({ projectBusy: 'open' });
    try {
      const answer = await post<{ state?: AppState }>('/api/app/project/open', { path: path.trim() });
      applyOpened(answer, 'File di progetto aperto: le sue modifiche sono nella cronologia.');
      return true;
    } catch (error) {
      set({ projectBusy: '' });
      say(causeOf(error), 'error');
      return false;
    }
  }
  async function uploadProject(file: File): Promise<boolean> {
    if (now.projectBusy) return false;
    set({ projectBusy: 'open' });
    try {
      const query = new URLSearchParams({ name: file.name });
      const answer = await upload<{ state?: AppState }>(`/api/app/project/upload?${query}`, file);
      applyOpened(answer, `File di progetto aperto: ${file.name}.`);
      return true;
    } catch (error) {
      set({ projectBusy: '' });
      throw error;
    }
  }
  // The password of the file that waits for it: answers why it does not open, or nothing. `leaveFile`: the file stays closed.
  async function unlockFile(password: string): Promise<string> {
    const file = now.server?.locked_file;
    if (!file || now.projectBusy) return '';
    set({ projectBusy: 'unlock' });
    try {
      applyOpened({ state: await post<AppState>('/api/app/project/unlock', { password }) }, `File di progetto aperto: ${file}.`);
      return '';
    } catch (error) {
      set({ projectBusy: '' });
      return causeOf(error);
    }
  }
  const leaveFile = () => act('/api/app/project/unlock', { forget: true });
  // A protected copy without a password of its own has the one of the file shown.
  async function saveProject(path: string, protect: boolean, password: string): Promise<boolean> {
    if (pathError(path)) { say(pathError(path), 'error'); return false; }
    return projectWork('save', '/api/app/project/save', { path: path.trim(), protect, ...(protect && password && { password }) },
      protect ? `Copia protetta da password salvata in ${path.trim()}.` : `Copia del file di progetto salvata in ${path.trim()}.`);
  }

  // -- the repository ----------------------------------------------------------------------------------------------

  function setRepositoryUrl(repositoryUrl: string) {
    generation += 1;  // the answer of a check in course is of another address
    set({ kept: { ...now.kept, repositoryUrl }, checked: null, checking: false, checkError: '', selectError: '' });
  }

  async function verifyRepositoryUrl(): Promise<void> {
    if (now.checking) return;
    const url = now.kept.repositoryUrl.trim();
    if (!repositorySlug(url)) { set({ checkError: urlError(url) }); return; }
    const mine = ++generation;
    set({ checking: true, checkError: '', checked: null, selectError: '' });
    try {
      const found = await post<Checked>('/api/app/check', { url });
      if (mine !== generation) return;
      set({ checking: false, checked: found, checkedUrl: url, ...(found.state === 'accessible' && { branch: preferredBranch(found.branches, found.default) }) });
      if (found.state === 'accessible') say(`${found.repository.owner}/${found.repository.name}: ${found.branches.length} branch letti da GitHub.`);
    } catch (error) {
      if (mine === generation) set({ checking: false, checkError: causeOf(error) });
    }
  }

  // What an analysis that starts is told of its dynamic step and chosen AI profile.
  const dynamicOff = () => (now.kept.dynamicStep ? {} : { run_commands: 'none' });
  const profileChoice = () => {
    if (!Array.isArray(now.server?.engine?.profiles)) return {};
    const profile = selectedAnalysisProfile(now);
    return profile ? { profile } : {};
  };
  const pickAnalysisProfile = (analysisProfile: string) => set({ analysisProfile, selectError: '' });
  async function selectRepository(): Promise<void> {
    if (!accessible(now) || now.selecting) return;
    choosing = true;
    set({ selecting: true, selectError: '' });  // before the request: a second press asks nothing
    try {
      const server = await post<AppState>('/api/app/select', { url: now.checkedUrl, branch: now.branch, ...profileChoice(), ...dynamicOff() });
      set({ server, ...dropRun() });
      void loadDialogue();
    } catch (error) {
      set({ selecting: false, selectError: causeOf(error) });
    }
    choosing = false;
    settle();
  }

  // -- the synthesis: the paths, page by page ------------------------------------------------------------------------

  async function loadPathPage(id: PathPage['id'] = null, offset = 0, previous: PathPage | null = null): Promise<void> {
    const run = ctx(now)?.run_id;
    if (!run) return;
    const page: PathPage = { run, id, offset, previous };
    set({ pathPage: page });
    const query = new URLSearchParams({ offset: String(offset) });
    if (id === ORPHAN_WRITES) query.set('effects', '1');
    else if (typeof id === 'string') query.set('id', id);
    const pathWanted = () => {
      if (ctx(now)?.run_id !== run) return false;
      for (let cur = now.pathPage; cur; cur = cur.previous) if (cur === page) return true;
      return false;
    };
    try {
      const result = await whenFree(() => get<PathResult>(`/api/app/paths?${query}`), sayBusy, pathWanted);
      if (!result) return;
      if (result.run_id && result.run_id !== page.run) throw new Error('Il run attivo è cambiato.');
      const rows = id === ORPHAN_WRITES ? result.effects : id ? result.steps : result.cards;
      if (!Array.isArray(rows)) throw new Error(result.reason || 'La pagina dei percorsi non è disponibile.');
      page.result = result;
    } catch (error) { page.error = causeOf(error); }
    // A page left while it was read keeps what came: the pages after it go back to it.
    if (now.pathPage === page) set({ pathPage: { ...page } });
  }
  const openPaths = (id: PathPage['id']) => loadPathPage(id, 0, now.pathPage);
  function nextPaths() {
    const page = now.pathPage, next = page?.result?.next_offset;
    if (page && typeof next === 'number') loadPathPage(page.id, next, page);
  }
  const previousPaths = () => set({ pathPage: now.pathPage?.previous ?? null });
  const retryPaths = () => { const page = now.pathPage; if (page) loadPathPage(page.id, page.offset, page.previous); };
  function listPaths() {  // back to the entries, read again when the page left had failed
    const failed = Boolean(now.pathPage?.error);
    let page = now.pathPage;
    while (page?.id) page = page.previous;
    if (!page || failed) loadPathPage();
    else set({ pathPage: page });
  }

  // -- where the person looks, and the graph ---------------------------------------------------------------------------

  // What the person chose on a screen: other groups open, another nature filter or another profile are another server view.
  function choose(patch: Partial<Kept>) {
    keep(patch);
    if (patch.graphOpen || patch.natures || patch.natureMode || 'graphProfile' in patch) {
      set({ flowEdge: null });
      loadViews();
    }
  }
  function navigate(screen: Place) {
    if (screen === 'overview') findingsPage.stale();
    set({ kept: { ...now.kept, screen }, groupWanted: false, engineFromStep: false });
    loadViews();  // the graph screen draws its level, the analysis the first one
    settle();
  }
  function chooseEngine() {  // from a step that needs it
    navigate('engine');
    set({ engineFromStep: true });
  }
  function selectStage(analysisStage: Stage) {
    set({ kept: { ...now.kept, screen: 'analysis', analysisStage }, groupWanted: false, engineFromStep: false, planGraph: false });
    loadViews();
    settle();
  }
  function setPlanGraph(planGraph: boolean) {
    if (planGraph && !now.server?.run?.plan) return;
    set({ kept: { ...now.kept, screen: 'analysis' }, planGraph, groupWanted: false, engineFromStep: false });
    loadViews();
    settle();
  }
  const togglePlanGraph = () => setPlanGraph(now.kept.screen !== 'analysis' ? true : !now.planGraph);
  // A group chosen on the graph screen, which shows its details.
  const chosen = (graphRoot: string, graphOpen = now.kept.graphOpen) => set({ kept: { ...now.kept, graphRoot, graphAround: aroundOf(graphRoot), graphOpen }, groupWanted: true });
  function openGroup(id: string) {
    const nextOpen = [...new Set([...now.kept.graphOpen, id])];
    // Expanding a `more:` block adds children inside the already-open parent group without changing root or opening an inspector.
    if (blockGroupOf(id) !== null) set({ kept: { ...now.kept, graphAround: aroundOf(id), graphOpen: nextOpen }, flowEdge: null });
    else set({ kept: { ...now.kept, graphRoot: id, graphAround: aroundOf(id), graphOpen: nextOpen }, groupWanted: true, flowEdge: null });
    loadGraph();
    if (now.activeFlowRef !== null) loadFlowDetail(now.activeFlowRef);
  }
  function closeGroup(id: string) {  // the group closed is chosen again
    set({ kept: { ...now.kept, graphRoot: id, graphAround: aroundOf(id), graphOpen: openWithout(now.kept.graphOpen, now.graph, id) }, groupWanted: true, flowEdge: null });
    loadGraph();
    if (now.activeFlowRef !== null) loadFlowDetail(now.activeFlowRef);
  }
  const toggleGroup = (id: string) => (now.graph?.open.some(group => group.id === id) ? closeGroup : openGroup)(id);  // by what is drawn
  function showNode(graphRoot: string) {  // from another screen: the node and what is next to it, and the narrowing said
    keep({ graphList: false, graphRoot, graphAround: aroundOf(graphRoot), graphOpen: [], graphDepth: '1', graphSearch: '' });
    navigate('graph');
    set({ groupWanted: true });
    const name = now.graph?.nodes.find(node => node.id === graphRoot)?.name;
    if (name) say(`Grafo intorno a ${name}, a un livello: «Azzera filtri» lo mostra tutto.`);
  }
  // The whole graph: the one level a node shown from another screen set goes; what the person searched or opened stays.
  function showFullGraph() {
    keep({ graphList: false, graphDepth: 'all' });
    navigate('graph');
  }
  // From another screen: the flow on the graph, with its details.
  function showFlow(ref: string) {
    keep({ graphList: false });
    navigate('graph');
    selectFlow(ref);
    set({ flowWanted: true });
  }
  function clearGraphFilters() {
    choose({ graphSearch: '', graphDepth: 'all', graphDirection: 'both', graphKind: 'all', natures: [], graphProfile: null });
    say('Filtri azzerati: tutti i gruppi del grafo sono visibili.');
  }

  async function askSymbols(file: string): Promise<void> {
    const asked: Symbols = { file, loading: true };
    const mine = () => now.symbols === asked;  // not asked again, nor dropped with the graph it was asked on
    set({ symbols: asked });
    try {
      const found = await whenFree(() => get<Symbols>(`/api/app/symbols?${new URLSearchParams({ file })}`), () => undefined, mine);
      if (found && mine()) set({ symbols: found });
    } catch (error) {
      if (mine()) set({ symbols: { file, error: causeOf(error) } });
    }
  }
  // The symbols of a file, once for each time it is chosen; a new graph drops them, and the details ask again (`useSymbols`).
  const loadSymbols = (file: string) => { if (now.symbols?.file !== file) askSymbols(file); };

  // -- the engine and the questions ----------------------------------------------------------------------------------

  // The setting in the form: empty optional fields are left out unless clearing a saved value, and a key left empty keeps the stored one.
  function engineBody() {
    const draft: EngineDraft = now.engineDraft ?? { api_key: '' };
    const saved = now.server?.engine;
    const engine = draft.engine && draft.engine !== NO_ENGINE ? draft.engine : null;
    const endpoint = needsEndpoint(engine);
    const local = isLocalHarness(engine);
    const key = endpoint ? draft.api_key.trim() : '';
    const protocol = endpoint ? ((draft.protocol ?? '').trim() || 'openai-chat') : '';
    const savedProtocol = (saved?.protocol ?? '').trim() || 'openai-chat';
    const effort = (endpoint || local) ? (draft.effort ?? '').trim() : '';
    const harnessExe = local ? (draft.harness_exe ?? '').trim() : '';
    const harnessRoot = local ? (draft.harness_root ?? '').trim() : '';
    const harnessTarget = local ? (draft.harness_target ?? '').trim() : '';
    const endpointProfile = endpoint ? (draft.endpoint ?? '').trim() : '';
    const profileId = draft.profile_id === NEW_PROFILE ? 'new' : (draft.profile_id ?? '').trim();
    const profileLabel = (draft.profile_label ?? '').trim();
    return {
      engine,
      ...(profileId ? { profile_id: profileId } : {}),
      ...(profileLabel || (saved?.profile_label && draft.profile_label !== undefined) ? { profile_label: profileLabel } : {}),
      ...(endpoint ? (endpointProfile ? { endpoint: endpointProfile } : { base_url: (draft.base_url ?? '').trim() }) : {}),
      model: (draft.model ?? '').trim(),
      ...(endpoint && !endpointProfile && protocol !== savedProtocol ? { protocol } : {}),
      ...(effort || saved?.effort ? { effort } : {}),
      ...(harnessExe || saved?.harness_exe ? { harness_exe: harnessExe } : {}),
      ...(harnessRoot || saved?.harness_root ? { harness_root: harnessRoot } : {}),
      ...(harnessTarget || saved?.harness_target ? { harness_target: harnessTarget } : {}),
      ...(key && !endpointProfile ? { api_key: key } : {}),
    };
  }
  const MODEL_KEYS: readonly (keyof EngineDraft)[] = ['engine', 'endpoint', 'base_url', 'protocol', 'api_key', 'harness_target', 'harness_exe', 'harness_root'];
  const editEngine = (patch: Partial<EngineDraft>) => {
    const resetsModels = MODEL_KEYS.some(field => field in patch);
    if (resetsModels) modelsAsked += 1;
    set({
      engineDraft: { ...(now.engineDraft ?? { api_key: '' }), ...patch }, engineSaid: '', engineTone: '',
      ...(resetsModels ? { models: null, engineBusy: now.engineBusy.filter(work => work !== 'models') } : {}),
    });
  };
  // Before the first frame there is no state to put it in: the engine comes with the frame.
  const withEngine = (engine: Engine): Partial<Snapshot> => ({
    ...(now.server ? { server: { ...now.server, engine } } : {}),
    ...(engine.active_profile ? { analysisProfile: engine.active_profile } : Array.isArray(engine.profiles) && !engine.engine ? { analysisProfile: '' } : {}),
  });

  // What the form asks, one of each at a time: a busy button's press, from the keyboard, does nothing. What came of it is said.
  async function engineWork(work: EngineWork, run: () => Promise<Partial<Snapshot>>): Promise<void> {
    if (now.engineBusy.includes(work)) return;
    set({ engineBusy: [...now.engineBusy, work] });
    let came: Partial<Snapshot>;
    try { came = await run(); } catch (error) { came = { engineSaid: causeOf(error), engineTone: 'bad' }; }
    set({ ...came, engineBusy: now.engineBusy.filter(other => other !== work) });
  }
  const saveEngine = () => engineWork('save', async () => {
    const sent = now.engineDraft;
    const described = await post<Engine>('/api/app/engine', engineBody());
    const draft = now.engineDraft;
    if (draft && draft !== sent) {
      return { ...withEngine(described), engineDraft: { ...draft, api_key: draft.api_key === sent?.api_key ? '' : draft.api_key },
        engineSaid: 'Motore salvato. Le modifiche successive sono ancora da salvare.', engineTone: '' };
    }
    return { ...withEngine(described), engineDraft: { ...described, api_key: '' }, engineSaid: 'Motore salvato.', engineTone: 'good' };
  });
  const startNewProfile = () => {
    modelsAsked += 1;
    set({
      engineDraft: {
        ...(now.server?.engine ?? {}),
        profile_id: NEW_PROFILE,
        profile_label: '',
        engine: 'remote',
        endpoint: '',
        base_url: 'https://api.openai.com/v1',
        protocol: 'openai-chat',
        model: '',
        effort: '',
        harness_target: '',
        harness_exe: '',
        harness_root: '',
        api_key: '',
      },
      models: null,
      engineSaid: 'Nuovo profilo: scegli il motore, assegna un nome e premi Salva.',
      engineTone: '',
    });
  };
  const selectEngineProfile = (profileId: string) => {
    if (profileId === NEW_PROFILE) {
      startNewProfile();
      return Promise.resolve();
    }
    return engineWork('profile', async () => {
      modelsAsked += 1;
      const described = await post<Engine>('/api/app/engine', { select_profile: profileId });
      return {
        ...withEngine(described),
        models: null,
        engineDraft: { ...described, api_key: '' },
        engineSaid: `Profilo attivo: ${described.profile_label || profileId}.`,
        engineTone: 'good',
      };
    });
  };
  const deleteEngineProfile = (profileId?: string) => engineWork('profile', async () => {
    const target = profileId ?? now.engineDraft?.profile_id ?? now.server?.engine?.active_profile ?? '';
    if (!target || target === NEW_PROFILE) return {};
    modelsAsked += 1;
    const described = await post<Engine>('/api/app/engine', { delete_profile: target });
    return {
      ...withEngine(described),
      models: null,
      engineDraft: { ...described, api_key: '' },
      engineSaid: 'Profilo eliminato.',
      engineTone: 'good',
    };
  });
  const forgetKey = () => engineWork('forget', async () => {
    const described = await post<Engine>('/api/app/engine', { api_key: '' });
    return { ...withEngine(described), engineTone: 'good',
      engineSaid: described.api_key === 'set' ? 'Chiave rimossa: resta quella dell’ambiente.' : 'Chiave rimossa.' };
  });
  const probeEngine = () => engineWork('probe', async () => {
    const sent = now.engineDraft;
    set({ engineSaid: 'Prova in corso…', engineTone: '' });
    const found = await post<{ engine: string; reachable: boolean; tools: boolean | null; detail?: string }>('/api/app/probe', engineBody());
    if (sent !== now.engineDraft) return {};
    const tools = found.tools === null ? 'strumenti tramite MCP' : found.tools ? 'chiama gli strumenti' : 'strumenti MCP non supportati';
    const extra = found.tools === false && found.detail ? ` ${found.detail}` : '';
    return { engineSaid: found.reachable ? `${found.engine}: risponde, ${tools}.${extra}` : `${found.engine}: non risponde. ${found.detail || ''}`,
      engineTone: found.reachable && found.tools !== false ? 'good' : 'bad' };
  });
  const loadHarnesses = (refresh = false) => engineWork('harnesses', async () => {
    const query = refresh ? '?refresh=1' : '';
    let harnesses: HarnessCatalog;
    try {
      harnesses = await get<HarnessCatalog>(`/api/app/engine/harnesses${query}`);
    } catch (error) {
      if (!refresh) return {};
      throw error;
    }
    if (!refresh) return { harnesses };
    if (harnesses.error) return { harnesses, engineSaid: harnesses.error, engineTone: 'bad' };
    const found = harnesses.installations.filter(item => item.selectable).length;
    return {
      harnesses,
      engineSaid: found === 1 ? 'Trovata 1 installazione utilizzabile.'
        : found ? `Trovate ${found} installazioni utilizzabili.` : 'Nessuna harness locale trovata.',
      engineTone: found ? 'good' : '',
    };
  });
  async function loadModels(): Promise<void> {
    if (now.engineBusy.includes('models')) return;
    const mine = ++modelsAsked;
    set({ engineBusy: [...now.engineBusy, 'models'] });
    let models: ModelCatalog;
    try {
      models = await post<ModelCatalog>('/api/app/engine/models', engineBody());
    } catch (error) {
      if (mine !== modelsAsked) return;
      set({ models: null, engineSaid: causeOf(error), engineTone: 'bad', engineBusy: now.engineBusy.filter(work => work !== 'models') });
      return;
    }
    if (mine !== modelsAsked) return;
    const doneBusy = now.engineBusy.filter(work => work !== 'models');
    if (!models.ok) {
      set({ models, engineSaid: models.error || 'Impossibile caricare i modelli.', engineTone: 'bad', engineBusy: doneBusy });
      return;
    }
    const visible = models.models.filter(item => !item.hidden).length;
    set({
      models,
      engineSaid: visible === 1 ? 'Trovato 1 modello.'
        : visible ? `Trovati ${visible} modelli.` : 'Nessun modello restituito.',
      engineTone: visible ? 'good' : '',
      engineBusy: doneBusy,
    });
  }

  // A question joins the conversation of the run in view; an answer that comes after the run changed is not written in another's.
  async function ask(question = now.question): Promise<void> {
    if (isAsking(now) || now.engineBusy.includes('save')) return;  // a busy button's submit, from the keyboard, does nothing
    const run = ctx(now)?.run_id ?? '', at = now.asked.length;
    const engine = now.server?.engine;
    const agent = engine?.engine ? { id: engine.engine, name: engineDestination(engine) } : undefined;
    let asked: Asked = { run, ...(agent && { agent }), question: question.trim(), state: 'running', text: '', tools: [], cause: null };
    const show = (patch: Partial<Asked>) => {
      asked = { ...asked, ...patch };
      if ((ctx(now)?.run_id ?? '') === run) set({ asked: now.asked.map((item, index) => (index === at ? asked : item)) });
    };
    set({ asked: [...now.asked, asked], ...(question.trim() === now.question.trim() ? { question: '' } : {}) });
    const sameRun = () => (ctx(now)?.run_id ?? '') === run;
    try {
      await post('/api/app/ask', { question });
      for (let after = 0; ;) {
        const found = await whenFree(() => get<Answer>(`/api/app/answer?after=${after}`), sayBusy, sameRun);
        if (!found) break;
        after = found.next;
        const tools = found.events.filter(e => e.kind === 'tool').map(e => `${e.name} ${typeof e.arguments === 'string' ? e.arguments : JSON.stringify(e.arguments ?? '')}`);
        show({
          state: found.state, text: found.text, cause: found.cause, tools: [...asked.tools, ...tools],
          ...(found.elapsed_ms !== undefined ? { ms: found.elapsed_ms } : {}),
        });
        if (found.state !== 'running' || !sameRun()) break;
        await new Promise(resolve => setTimeout(resolve, ANSWER_MS));
      }
    } catch (error) { show({ state: 'failed', cause: causeOf(error) }); }
  }
  async function stopAsk(): Promise<void> {
    if (!isAsking(now)) return;
    try { await post('/api/app/ask/stop', {}); } catch (error) { say(causeOf(error), 'error'); }
  }

  // -- the Linux machine ---------------------------------------------------------------------------------------------------

  // An answer from before the person turned it on or off is dropped. One loop of questions, for as long as somebody watches.
  let machineAsked = 0, machineWatchers = 0, machineLoop = 0, machineTimer: ReturnType<typeof setTimeout> | undefined;
  async function loadMachine(): Promise<void> {
    const mine = ++machineAsked;
    try {
      const machine = await get<Machine>('/api/app/machine');
      if (mine === machineAsked) set({ machine, machineError: '', machineFresh: machineWatchers > 0 });
    } catch (error) { if (mine === machineAsked) set({ machineError: causeOf(error), machineFresh: false }); }
  }
  async function loadMachineLog(): Promise<void> {
    const name = now.machineLog?.name;
    if (name === undefined) return;
    const said = (patch: { found?: MachineLog; error: string }) => {
      if (now.machineLog?.name === name) set({ machineLog: { ...now.machineLog, ...patch } });
    };
    try { said({ found: await get<MachineLog>(`/api/app/machine/log?${new URLSearchParams({ name })}`), error: '' }); }
    catch (error) { said({ error: causeOf(error) }); }
  }
  // Read again and again until the answer is called, one question at a time: while its page is in view, or a step that runs is.
  function watchMachine(): () => void {
    let left = false;
    if (++machineWatchers === 1) {
      const mine = ++machineLoop;
      const turn = async () => {
        await loadMachine();
        if (mine === machineLoop) await loadMachineLog();
        if (mine === machineLoop) machineTimer = setTimeout(turn, MACHINE_MS);
      };
      void turn();
    }
    return () => {
      if (left) return;
      left = true;
      if (--machineWatchers) return;
      machineLoop += 1;
      clearTimeout(machineTimer);
      set({ machineFresh: false });
    };
  }
  // Off, it takes with it the analysis that works in it.
  async function turnMachine(on: boolean): Promise<void> {
    if (now.machineTurning) return;
    set({ machineTurning: on ? 'start' : 'stop' });
    try {
      const machine = await post<Machine>(`/api/app/machine/${on ? 'start' : 'stop'}`, {});
      machineAsked += 1;
      set({ machine, machineError: '' });
    } catch (error) { say(causeOf(error), 'error'); } finally { set({ machineTurning: '' }); }
  }
  function showMachineLog(name: string): () => void {
    set({ machineLog: { name, found: null, error: '' } });
    void loadMachineLog();
    return () => { if (now.machineLog?.name === name) set({ machineLog: null }); };
  }

  // -- the conversation of the UI exploration ----------------------------------------------------------------------------

  // What the exploration said since the last reading, read when the state says there is more or a request changed; one reading at a
  // time, which goes on while the state moves meanwhile. A refusal is said once and asked again with the next state.
  const unread = () => behind(now.dialogue, now.server?.dialogue);
  function loadDialogue(): Promise<void> {
    if (!dialogueRead && unread()) dialogueRead = readDialogue();
    return dialogueRead ?? Promise.resolve();
  }
  async function readDialogue(): Promise<void> {
    try {
      for (let wanted = unread(); wanted; wanted = unread()) {
        const run = ctx(now)?.run_id;
        const page = await get<DialoguePage>(`/api/app/dialogue?after=${wanted.after}`);
        // Asked for a conversation no longer in view, or no longer from there: dropped, as the answers for another run are.
        // The run too: the conversation of the project that took its place is read from the same place, its start.
        if (unread()?.after === wanted.after && ctx(now)?.run_id === run) set({ dialogue: joined(now.dialogue, page) });
      }
    } catch (error) {
      say(causeOf(error), 'error');
    }
    dialogueRead = undefined;
  }
  // The person's answer to a request of the exploration (`value` null: no answer), or what they write to it; one at a time.
  // What they write is kept as written: while a secret is asked it is not sent, since the value belongs in the field that hides it.
  async function tellExplorer(body: { ask: string; value: string | null } | { say: string }): Promise<boolean> {
    if (now.dialogueBusy) return false;
    if ('say' in body && secretAsk(now.dialogue)) {
      say('Scrivi il valore nel campo che lo nasconde: qui resterebbe leggibile.', 'error');
      return false;
    }
    set({ dialogueBusy: 'ask' in body ? body.ask : 'say' });
    try {
      applyState(await post<AppState>('/api/app/dialogue', body));
      await loadDialogue();  // until the conversation says the request is settled, its card is still there: busy, it sends nothing twice
      return true;
    } catch (error) {
      say(causeOf(error), 'error');
      return false;
    } finally {
      set({ dialogueBusy: '' });
    }
  }

  // -- the hosts the project's tools asked to reach -------------------------------------------------------------------

  // The person's answer to a group, for all its hosts; one at a time. The server's answer is its new state, without the group; a refusal
  // is said and the group waits.
  async function replyHosts(group: HostGroup, reply: Reply): Promise<void> {
    if (now.hostsReplying) return;
    const body = replyBody(group, reply);
    set({ hostsReplying: { key: groupKey(group), reply } });
    try {
      const found = await post<AppState>('/api/app/egress', body);
      set({ hostsReplying: null });
      applyState(found);
      say(repliedWords(reply, body.hosts));
    } catch (error) {
      set({ hostsReplying: null });
      say(causeOf(error), 'error');
    }
  }

  // -- the commands the person states for a folder of the project -----------------------------------------------------

  // The window of the commands, its form on a kind and a folder; it does not close while something is being sent.
  const showCommand = (kind: CommandKind, root: string) => set({ commandDraft: draftOf(kind, root, now.server?.commands) });
  function hideCommand() { if (!now.commandBusy) set({ commandDraft: null }); }
  function editCommand(patch: Partial<CommandDraft>) { if (now.commandDraft) set({ commandDraft: { ...now.commandDraft, ...patch } }); }
  // One at a time. The server's answer is its new state; a refusal is said and the window stays. True when the server took it.
  async function commandWork(work: string, body: unknown, done: string, path = '/api/app/command'): Promise<boolean> {
    if (now.commandBusy) return false;
    set({ commandBusy: work });
    try {
      const found = await (body instanceof Blob ? upload<AppState>(path, body) : post<AppState>(path, body));
      set({ commandBusy: '' });
      applyState(found);
      say(done);
      return true;
    } catch (error) {
      set({ commandBusy: '' });
      say(causeOf(error), 'error');
      return false;
    }
  }
  // The person's command, from the form: the window closes once the server has it.
  async function setCommand(): Promise<void> {
    const draft = now.commandDraft;
    if (!draft || !isReady(draft)) return;
    if (await commandWork('set', setBody(draft, now.server?.commands), setWords(draft))) set({ commandDraft: null });
  }
  const confirmCommand = (command: Command) => commandWork(workOf('confirm', command), confirmBody(command, ctx(now)?.run_id), confirmedWords(command));
  const removeCommand = (command: Command) => commandWork(workOf('remove', command), removeBody(command), removedWords(command));
  // A file of a start: kept in the vault as soon as it is chosen, or forgotten. What is picked and not sent is asked about again.
  async function setStartFile(root: string, path: string, file: File | null): Promise<boolean> {
    if (!await vaultOpened()) return false;
    const kept = await (file
      ? commandWork(fileWork(root, path), file, fileWords(path, true), `/api/app/start-file?${new URLSearchParams({ root, path })}`)
      : commandWork(fileWork(root, path), { root, path }, fileWords(path, false), '/api/app/start-file/remove'));
    if (kept && Object.keys(now.unsentStarts).length) foreseeSoon();
    return kept;
  }
  // The list of the commands to run: «Avvia» keeps the picks on the server and starts the analysis again (`app.run`); they stay in
  // view, since the state marks the command chosen in a slot but not a slot chosen empty. The preselection is sent as the server knows
  // it, and the picks go. Nothing is sent while the analysis runs.
  const pickCommand = (slot: string, value: string) => {
    set({ commandPicks: { ...now.commandPicks, [slot]: value } });
    foreseeSoon();
  };
  const typeEnvDraft = (slot: string, update: (current: EnvDraft) => EnvDraft) =>
    set({ envDrafts: { ...now.envDrafts, [slot]: update(now.envDrafts[slot] ?? {}) } });
  const editEnvDraft = (slot: string, update: (current: EnvDraft) => EnvDraft) => {
    typeEnvDraft(slot, update);
    foreseeSoon();
  };
  // What is typed is asked about once its field is left: the words above it would move it under the person's hands.
  const leaveField = (slot: string) => { if (slot in now.envDrafts) foreseeSoon(); };
  // Whether the starts have all they need with what the person picked and typed and did not send: the server says it, and only the names of
  // the values leave the page. Where it cannot answer, the starts show no state.
  function foreseeSoon() {
    clearTimeout(foreseeTimer);
    const mine = ++foreseeAsked;
    foreseeTimer = setTimeout(async () => {
      if (mine !== foreseeAsked) return;
      const groups = listed();
      const answer = runOff(now.server) ? null : await post<Foreseen>('/api/app/foresee', foreseeBody(groups, now.envDrafts)).catch(() => null);
      if (mine === foreseeAsked) set({ unsentStarts: unsentOf(groups, answer) });
    }, FORESEE_MS);
  }
  const listed = () => commandList(now.server?.run?.plan, now.commandPicks, now.envDrafts);
  const pickEnvProfile = (slot: string, profile: EnvProfile) =>
    editEnvDraft(slot, current => ({ ...current, profile, vars: {} }));
  const pickEnvVar = (slot: string, name: string, value: string) =>
    editEnvDraft(slot, current => ({ ...current, vars: { ...current.vars, [name]: value === ENV_NONE ? null : value } }));
  const editEnvValue = (slot: string, name: string, value: string) =>
    typeEnvDraft(slot, current => ({
      ...current,
      vars: { ...current.vars, [name]: ENV_USER },
      customValues: { ...current.customValues, [name]: value },
    }));
  const addEnvVar = (slot: string, rawName: string, value: string) => {
    const name = rawName.trim();
    if (!ENV_NAME_RE.test(name)) return;
    editEnvDraft(slot, current => ({
      ...current,
      added: current.added?.includes(name) ? current.added : [...(current.added ?? []), name],
      vars: { ...current.vars, [name]: ENV_USER },
      customValues: { ...current.customValues, [name]: value },
    }));
  };
  const editPort = (slot: string, pick: string, value: string) => typeEnvDraft(slot, current => ({ ...current, port: { pick, value } }));
  const toggleCiStep = (slot: string, declaredIn: string, active: boolean) =>
    editEnvDraft(slot, current => ({ ...current, ciSteps: { ...current.ciSteps, [declaredIn]: active } }));
  const editMemory = (text: string) => set({ memoryDraft: text });
  async function runCommands(enabled: boolean): Promise<void | false> {
    if (runOff(now.server)) return;
    const memory = memoryField(now.server?.run?.plan, now.memoryDraft);
    if (memory.error) return;  // the field says what is wrong: nothing starts
    if (enabled && listed().some(group => group.slots.some(slot => slot.port?.error))) return;  // the same
    if (enabled && runBody(listed(), now.envDrafts).env_values && !await vaultOpened()) return false;
    const body = enabled ? runBody(listed(), now.envDrafts) : { enabled: false };  // the list as the open vault makes it
    const done = await commandWork(enabled ? 'run' : 'skip', withMemory(body, memory), runWords(enabled), '/api/app/run');
    if (done) set({ memoryDraft: null });
    if (done && !enabled) {
      foreseeAsked += 1;
      set({ commandPicks: {}, envDrafts: {}, unsentStarts: {} });
    }
    else if (done) {
      // Clear typed custom values from memory once accepted by the server; keep source selections visible.
      const kept = Object.fromEntries(Object.entries(now.envDrafts).map(([key, draft]) => {
        const { customValues: _drop, ...rest } = draft;
        return [key, rest];
      }));
      set({ envDrafts: kept });
    }
  }

  // -- the vault of what the person gives --------------------------------------------------------------------------------

  const showVault = (view: VaultView | null = now.server?.vault?.state ?? null) => set({ vaultView: view, vaultError: '' });
  // «Più tardi» lasts as long as this run of the server: the page is loaded again at each return from the map, and does not ask by itself twice.
  function vaultPutOff() { try { return host.session().getItem(VAULT_LATER) === host.token; } catch { return false; } }
  function hideVault() {
    if (now.vaultBusy) return;
    if (isShut(now.server?.vault)) { try { host.session().setItem(VAULT_LATER, host.token); } catch { /* refused: the window opens with the page again */ } }
    showVault(null);
    vaultWaited?.(!isShut(now.server?.vault));
    vaultWaited = undefined;
  }
  // Whether what the person gives can be kept: at once where the vault is open, else when they close its window.
  function vaultOpened(): Promise<boolean> {
    if (!isShut(now.server?.vault)) return Promise.resolve(true);
    showVault();
    vaultWaited?.(false);
    return new Promise(resolve => { vaultWaited = resolve; });
  }
  // The window goes as it is, or shows what comes next, before the state the server answers with.
  async function vaultWork(body: { password: string } | { restart: true }, next: VaultView | null): Promise<void> {
    if (now.vaultBusy) return;
    set({ vaultBusy: true, vaultError: '' });
    try {
      const found = await post<AppState>('/api/app/vault', body);
      set({ vaultBusy: false, vaultView: next });
      applyState(found);
      if (next === null) hideVault();
    } catch (error) {
      set({ vaultBusy: false, vaultError: causeOf(error) });
    }
  }
  // Its password opens the vault, or makes it; where it is lost, the vault is set aside for an empty one, whose password is asked next.
  const openVault = (password: string) => vaultWork({ password }, null);
  const restartVault = () => vaultWork({ restart: true }, 'none');

  // The server's answer to these is its new state.
  const act = (path: string, body: unknown = {}) => post<AppState>(path, body).then(applyState).catch(error => say(causeOf(error), 'error'));
  async function analyseAgain(): Promise<void> {
    if (now.retrying) return;
    set({ retrying: true });
    try { await act('/api/app/retry', { ...profileChoice(), ...dynamicOff() }); } finally { set({ retrying: false }); }
  }
  async function askSource(file: string): Promise<void> {
    const asked: Source = { file, loading: true };
    const mine = () => now.source === asked;  // not asked again, nor dropped with the run it was asked on
    set({ source: asked });
    try {
      const found = await whenFree(() => get<Source>(`/api/app/source?${new URLSearchParams({ file })}`), sayBusy, mine);  // a busy server is said
      if (found && mine()) set({ source: found });
    } catch (error) {
      if (mine()) set({ source: { file, error: causeOf(error) } });
    }
  }
  // The text of a file, once for each time it is chosen (`useSource`).
  const loadSource = (file: string) => { if (now.source?.file !== file) askSource(file); };
  // A file read on the code screen, at a line: from an evidence, a symbol, a step of a flow.
  function readAt(codeFile: string, codeLine = 0) {
    keep({ codeFile, codeLine });
    set({ codeAsked: now.codeAsked + 1 });
  }
  function openCode(codeFile: string, codeLine = 0) {
    keep({ codeMode: 'files' });
    readAt(codeFile, codeLine);
    navigate('code');
  }


  return {
    subscribe(listener: () => void) { listeners.add(listener); return () => { listeners.delete(listener); }; },
    snapshot: () => now,
    // Once, when the page opens: what is kept is written (a storage that refuses it is said), and the server is observed. `shell`
    // says the notices.
    start(shell: Notify) {
      stopObserving();
      notify = shell;
      save();
      if (!storageAvailable) say('Archiviazione del browser non disponibile: le scelte durano questa apertura.');
      observing = true;
      observe();
      return stopObserving;
    },
    keep: choose, navigate, chooseEngine, selectStage, setPlanGraph, togglePlanGraph,
    explorerUrl: () => `/?${new URLSearchParams({ token: host.token, run: ctx(now)?.run_id ?? '' })}`,
    markUrl: (mark: string | null | undefined) => markAddress('/api/app/mark', mark, host.token),
    setRepositoryUrl, verifyRepositoryUrl, selectRepository, pickAnalysisProfile, setBranch: (branch: string) => set({ branch }),
    recheckSecurity: () => get<SecurityReport>('/api/app/security'),
    showCode, compareWith, retryChanges() { changesRun = ''; loadChanges(); },
    refreshProblems() { findingsPage.stale(); securityPage.stale(); loadViews(); },
    showChange: (changeFile: string) => set({ changeFile }), setReviewed: (changeReviewed: readonly string[]) => set({ changeReviewed }),
    // A problem chosen: its file is read at its line, or none is where it names none.
    showProblem(problem: string, file: string, line: number) { set({ problem }); readAt(file, line); },
    retryPremap() { premapPage.load(); }, retryEntries() { entriesPage.load(); }, retryUnlinked() { unlinkedPage.load(); },
    retryGraph() { graphRun = ''; set({ graphError: '' }); loadGraph(); },
    selectNode: (id: string) => chosen(id), groupShown: () => set({ groupWanted: false }), flowShown: () => set({ flowWanted: false }), openGroup, closeGroup, toggleGroup,
    selectFlow, selectFlowEdge,
    showNode, showFullGraph, showFlow, clearGraphFilters, retryFlows() { flowsRun = ''; loadFlows(); },
    loadSymbols, retrySymbols: askSymbols, loadSource, retrySource: askSource, readAt, openCode,
    openPaths, nextPaths, previousPaths, listPaths, retryPaths,
    analyseAgain, findLinks: () => act('/api/app/link'),
    editEngine, saveEngine, startNewProfile, selectEngineProfile, deleteEngineProfile, probeEngine, forgetKey, loadHarnesses, loadModels, setQuestion: (question: string) => set({ question }), ask, stopAsk,
    replyHosts, tellExplorer, watchMachine, turnMachine, showMachineLog,
    showCommand, hideCommand, editCommand, setCommand, confirmCommand, removeCommand, pickCommand,
    pickEnvProfile, pickEnvVar, editEnvValue, addEnvVar, editPort, setStartFile, leaveField, toggleCiStep, editMemory, runCommands,
    showVault, hideVault, openVault, restartVault,
    changeNode, releaseNode, confirmNode, editRecord, releaseRecord, confirmRecord, confirmFact, loadRecords, pickRecordKind, loadProjectLogs, loadFieldHistory, loadObjectHistory, resolveConflict, openProject, uploadProject, unlockFile, leaveFile, saveProject, confirmAnswers, openProjectDialog, closeProjectDialog,
  };
}
