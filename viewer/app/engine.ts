// The engine and the questions, in words: the engines to choose from, the key, how a question goes, the tools its answer took.
import type { AppState, Engine, EngineProfile, HarnessCatalog, ModelCatalog } from './server.ts';
import { ctx, isOpenedFile } from './snapshot.ts';
import type { EngineDraft, Snapshot } from './snapshot.ts';

export const NO_ENGINE = 'none';  // the choice of no engine: a select takes an empty value as no choice at all
export const DEFAULT_CHOICE = '__default__';  // explicit empty option for optional selects (model, effort, installation)
export const NEW_PROFILE = '__new__';  // explicit option in the profile selector to create a new saved profile
const ENGINE: Record<string, string> = {
  remote: 'Servizio API',
  claude_code: 'Claude Code',
  codex: 'Codex',
  opencode: 'OpenCode',
  pi: 'Pi',
  hermes: 'Hermes Agent',
  deepseek_harness: 'DeepSeek Harness',
  antigravity: 'Antigravity CLI',
};
const PROTOCOL: Record<string, string> = {
  'openai-chat': 'OpenAI Chat Completions',
  'openai-responses': 'OpenAI Responses',
  anthropic: 'Anthropic Messages',
};
export const engineLabel = (engine: string | null | undefined) => (engine && engine !== NO_ENGINE ? ENGINE[engine] ?? engine : 'Non scelto');
export const engineOptions = (engines: readonly string[] = [], selected?: string | null) => {
  const list = selected && selected !== NO_ENGINE && !engines.includes(selected) ? [...engines, selected] : engines;
  return [{ value: NO_ENGINE, label: 'Nessuno' }, ...list.map(value => ({ value, label: ENGINE[value] ?? value }))];
};
// `remote` takes an address, protocol, model and optional key (keyless for local Ollama/llama-server); harnesses take optional model, effort and Vago installation.
export const needsEndpoint = (engine: string | null | undefined) => engine === 'remote';
export const isLocalHarness = (engine: string | null | undefined) =>
  Boolean(engine && engine !== NO_ENGINE && engine !== 'remote');
export const protocolOptions = (protocols: readonly string[] = ['openai-chat', 'openai-responses', 'anthropic']) =>
  protocols.map(value => ({ value, label: PROTOCOL[value] ?? value }));
export const harnessInstallOptions = (
  harnesses: HarnessCatalog | null | undefined,
  engine: string | null | undefined,
  selectedTarget?: string,
) => {
  const wanted = isLocalHarness(engine) ? engine : '';
  const matching = wanted
    ? (harnesses?.installations ?? []).filter(item => item.selectable && Boolean(item.target) && item.harness === wanted)
    : [];
  const options = [
    { value: DEFAULT_CHOICE, label: 'Predefinita di sistema' },
    ...matching.map(item => ({
      value: item.target,
      label: [item.name, item.version, item.kind === 'portable' ? 'portable' : null].filter(Boolean).join(' · '),
    })),
  ];
  const current = (selectedTarget ?? '').trim();
  if (current && !options.some(option => option.value === current)) {
    const missing = Boolean(harnesses?.available && !harnesses.error);
    options.push({ value: current, label: missing ? `${current} (non trovata)` : current });
  }
  return options;
};
export const modelChoiceOptions = (models: ModelCatalog | null | undefined, engine: string | null | undefined) => {
  const wanted = engine && engine !== NO_ENGINE ? engine : '';
  if (!models?.ok || !wanted || models.harness !== wanted) return [];
  const seen = new Set<string>();
  return models.models
    .filter(item => !item.hidden && Boolean(item.spec.trim()) && !seen.has(item.spec) && Boolean(seen.add(item.spec)))
    .map(item => ({
      value: item.spec,
      label: item.name && item.name !== item.spec ? `${item.name} (${item.spec})` : item.spec,
    }));
};
export const effortChoiceOptions = (
  models: ModelCatalog | null | undefined,
  engine: string | null | undefined,
  selectedModel: string | undefined,
  selectedEffort?: string,
) => {
  if (!engine || engine === NO_ENGINE) return [];
  let available: string[] = [];
  if (engine === 'remote') {
    available = ['low', 'medium', 'high', 'xhigh', 'max'];
  } else if (models?.ok && models.harness === engine) {
    const chosen = (selectedModel ?? '').trim();
    const match = (chosen ? models.models.find(item => item.spec === chosen) : undefined)
      ?? models.models.find(item => !item.hidden && item.efforts.length > 0);
    if (match) available = match.efforts;
  }
  const current = (selectedEffort ?? '').trim();
  const extra = current && current !== DEFAULT_CHOICE && !available.includes(current) ? [current] : [];
  return [{ value: DEFAULT_CHOICE, label: 'Predefinito' }, ...[...available, ...extra].map(value => ({ value, label: value }))];
};
const PROFILE_SOURCE: Record<EngineProfile['source'], string> = {
  saved: 'salvato',
  mukade: 'Mukade',
  vago: 'locale',
  env: 'ambiente',
};
export const profileOptionLabel = (profile: EngineProfile) => {
  const tag = PROFILE_SOURCE[profile.source];
  return tag && profile.source !== 'saved' ? `${profile.label} · ${tag}` : profile.label;
};
export const engineProfileOptions = (profiles: readonly EngineProfile[] | undefined, includeNew = true) => [
  ...(profiles ?? []).map(profile => ({ value: profile.id, label: profileOptionLabel(profile) })),
  ...(includeNew ? [{ value: NEW_PROFILE, label: '+ Nuovo profilo…' }] : []),
];
export const selectedAnalysisProfile = (
  s: Pick<Snapshot, 'server'> & Partial<Pick<Snapshot, 'analysisProfile'>>,
): string => {
  const profiles = s.server?.engine?.profiles;
  const picked = (s.analysisProfile ?? '').trim();
  if (picked && (!profiles || profiles.some(profile => profile.id === picked))) return picked;
  const active = s.server?.engine?.active_profile ?? s.server?.engine?.profile_id ?? '';
  if (active && (!profiles || profiles.some(profile => profile.id === active))) return active;
  if (profiles?.length === 1) return profiles[0].id;
  return '';
};
// When `server.engine.profiles` is present (every real server response), first-use setup or multi-profile choice is enforced before starting.
export const analysisProfileGate = (
  s: Pick<Snapshot, 'server'> & Partial<Pick<Snapshot, 'analysisProfile'>>,
): 'ready' | 'configure' | 'choose' => {
  const engine = s.server?.engine;
  if (!engine || !Array.isArray(engine.profiles)) return 'ready';
  if (selectedAnalysisProfile(s) || engine.engine) return 'ready';
  return engine.profiles.length === 0 ? 'configure' : 'choose';
};

export const hasKey = (engine: Pick<Engine, 'api_key'> | undefined) => engine?.api_key === 'set';
export const keyHelp = (engine: Pick<Engine, 'api_key'> | undefined) =>
  (hasKey(engine) ? 'Chiave impostata: lasciare vuoto per tenerla.' : 'Va nel deposito delle credenziali del sistema.');
// Whether the form holds an unsaved change compared to what the server keeps.
export function engineDirty(engine: Engine | undefined, draft: EngineDraft | null): boolean {
  if (!engine || !draft) return false;
  if (draft.profile_id === NEW_PROFILE) return Boolean(draft.engine && draft.engine !== NO_ENGINE);
  const chosen = draft.engine && draft.engine !== NO_ENGINE ? draft.engine : null;
  if (chosen !== (engine.engine ?? null)) return true;
  if (!chosen) return false;
  if (draft.profile_label !== undefined && draft.profile_label.trim() !== (engine.profile_label ?? '').trim()) {
    if (draft.profile_label.trim() !== '') return true;
  }
  if (needsEndpoint(chosen)) {
    return (draft.endpoint ?? '').trim() !== (engine.endpoint ?? '').trim()
      || (draft.base_url ?? '').trim() !== (engine.base_url ?? '').trim()
      || (draft.model ?? '').trim() !== (engine.model ?? '').trim()
      || (draft.protocol?.trim() || 'openai-chat') !== (engine.protocol?.trim() || 'openai-chat')
      || (draft.effort ?? '').trim() !== (engine.effort ?? '').trim()
      || draft.api_key.trim() !== '';
  }
  return (draft.model ?? '').trim() !== (engine.model ?? '').trim()
    || (draft.effort ?? '').trim() !== (engine.effort ?? '').trim()
    || (draft.harness_target ?? '').trim() !== (engine.harness_target ?? '').trim()
    || (draft.harness_exe ?? '').trim() !== (engine.harness_exe ?? '').trim()
    || (draft.harness_root ?? '').trim() !== (engine.harness_root ?? '').trim();
}

const ASKED: Record<string, string> = {
  running: 'in corso', done: 'conclusa', failed: 'non riuscita', cancelled: 'interrotta', no_engine: 'senza motore',
};
export const askedWord = (state: string) => ASKED[state] ?? state;
export const responseStreamStatus = (state: string): 'streaming' | 'stopped' | 'failed' | 'done' =>
  (state === 'running' ? 'streaming' : state === 'cancelled' ? 'stopped' : state === 'done' ? 'done' : 'failed');
export const responseAgent = (engine: string | null | undefined) => {
  const id = engine && engine !== NO_ENGINE ? engine : 'motore';
  const label = engineLabel(engine);
  return { id, name: label === 'Non scelto' ? 'Motore' : label };
};

// The saved destination of a question. Never expose a credential, query or path from a custom endpoint.
export function engineDestination(engine: Engine) {
  let host = '';
  if (needsEndpoint(engine.engine) && engine.base_url) {
    try { host = new URL(engine.base_url).host; } catch { host = 'indirizzo non valido'; }
  }
  return [engineLabel(engine.engine), engine.model, host].filter(Boolean).join(' · ');
}

// Why a question cannot be asked now; empty when it can.
export const askReason = (s: Pick<Snapshot, 'server'> & Partial<Pick<Snapshot, 'question'>>) =>
  (!ctx(s) ? 'Seleziona prima una repository.'
    : isOpenedFile(s) ? 'Seleziona prima una repository: con un solo file .daodan il motore non legge i sorgenti.'
    : !s.server?.engine?.engine ? 'Scegli e salva prima un motore.'
    : s.question !== undefined && !s.question.trim() ? 'Scrivi una domanda.' : '');
export const isAsking = (s: Pick<Snapshot, 'server' | 'asked'>) => s.asked.some(item => item.state === 'running') || s.server?.asked?.state === 'running';

// What is said beside the button: that the engine is at work, or why it cannot be asked.
export const askNote = (s: Pick<Snapshot, 'server' | 'asked'> & Partial<Pick<Snapshot, 'question'>>) =>
  (isAsking(s) ? 'Il motore sta rispondendo.' : askReason(s));

// The question the server has, where this page asked none; empty without one.
export const lastQuestion = (asked: AppState['asked']) =>
  (asked?.question ? [`Ultima domanda: ${asked.question}`, askedWord(asked.state), asked.cause].filter(Boolean).join(' · ') : '');

// A tool of an answer: its name, and what it was given.
export function toolUse(tool: string) {
  const at = tool.indexOf(' ');
  return { name: at < 0 ? tool : tool.slice(0, at), value: at < 0 ? '' : tool.slice(at + 1), code: true };
}

const NOT_READY = 'not ready: ';  // and the cause
const readiness = (ready = '') => (ready === 'ready' ? 'pronti' : ready === 'not prepared' ? 'non preparati'
  : ready.startsWith(NOT_READY) ? `non pronti: ${ready.slice(NOT_READY.length)}` : ready);
// The server of the operations, for a session of the person's own.
export const mcpFacts = (server: Pick<AppState, 'mcp' | 'mcp_ready'>) => (server.mcp ? [
  { name: 'Comando', value: [server.mcp.command, ...server.mcp.args].join(' '), code: true },
  { name: 'Pacchetti del server', value: readiness(server.mcp_ready) },
] : null);
