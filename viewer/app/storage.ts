// Where the person was looking: all the browser keeps. The server's state is the truth.
import { normalizeNatureMode, normalizeNatures } from '../src/natures.ts';
import type { Nature, NatureMode } from '../src/natures.ts';
import { normalizeProfile } from '../src/profiles.ts';
import type { Host } from './server.ts';

export const STORAGE = 'daodan-app-v3';  // v3: the step of the analysis is an id of the plan, which the stages of v2 are not
export const VAULT_LATER = 'daodan-vault-later';  // in the session: the token of the server whose vault the person put off opening
export type Place = 'overview' | 'analysis' | 'graph' | 'code' | 'exploration' | 'engine' | 'machines';
// The step of the analysis in view: «repository», or the id of a step of the plan (`pipeline.IDS`).
export type Stage = string;
export type CodeMode = 'files' | 'changes' | 'problems';
export type Kept = {
  screen: Place; analysisStage: Stage; repositoryUrl: string; runId: string;
  treeSelected: string; treeOpen: Record<string, boolean>;
  chosen: Record<string, Record<string, string>>;  // what is chosen on the page of each step: its filters
  technologyLayout: 'grid' | 'list';
  graphList: boolean;  // the relations of the graph as a list, in place of the drawing
  graphWhole: boolean;  // the graph has the whole window: no path, no status, no foot
  graphCompact: boolean;  // compact node face: logo/icon and name alone, smaller boxes
  requestsClosed: string[];  // what asked as the person closed the drawer of the requests (`requestKeys`)
  desktopNotices: boolean;  // what asks or an analysis that ends is said by Windows too, with Daodan not in front
  dynamicStep: boolean;  // an analysis runs the project's tests and starts its apps in the container; off, it starts with `run_commands: none`
  graphSearch: string; graphRoot: string; graphOpen: string[];
  natures: Nature[]; natureMode: NatureMode;
  graphProfile: string | null;
  graphDepth: '1' | '2' | 'near' | 'all';  // `near`: as much around `graphAround` as can be laid out
  graphAround: string[];  // what the person chose, opened or closed last: an open group too, which `graphRoot` never is
  graphDirection: 'out' | 'in' | 'both'; graphKind: 'all' | 'calls' | 'imports' | 'uses';
  graphMinimap: boolean;  // the small map of the whole graph, in a corner of the canvas
  codeMode: CodeMode;  // what the code screen lists: the files, what changed in them, the problems found
  codeFile: string; codeLine: number;  // the file read on the code screen, and the line it is read at (0: none)
};

const PLACES: readonly string[] = ['overview', 'analysis', 'graph', 'code', 'exploration', 'engine', 'machines'];
export const DEFAULTS: Kept = {
  screen: 'analysis', analysisStage: 'repository', repositoryUrl: '', runId: '',
  treeSelected: '', treeOpen: {}, chosen: {}, technologyLayout: 'grid', graphList: false, graphWhole: false, graphCompact: false, requestsClosed: [], desktopNotices: true, dynamicStep: true,
  graphSearch: '', graphRoot: '', graphOpen: [], natures: [], natureMode: 'highlight', graphProfile: null, graphDirection: 'both', graphDepth: 'all', graphAround: [], graphKind: 'all',
  graphMinimap: true, codeMode: 'files', codeFile: '', codeLine: 0,
};

// What names things of the run in view, empty: what is kept when another run takes its place, and of a file that a password protects.
export const OF_THE_RUN = {
  treeSelected: '', treeOpen: {}, chosen: {}, graphSearch: '', graphRoot: '', graphOpen: [], graphAround: [], graphProfile: null, codeFile: '', codeLine: 0,
} satisfies Partial<Kept>;

const isRecord = (value: unknown): value is Record<string, unknown> => typeof value === 'object' && value !== null && !Array.isArray(value);
const isChosen = (value: unknown) => isRecord(value)
  && Object.values(value).every(step => isRecord(step) && Object.values(step).every(text => typeof text === 'string'));

// What was kept, and whether the storage could be read.
export function readKept(storage: Host['storage']): { kept: Kept; available: boolean } {
  let kept = { ...DEFAULTS }, available = true;
  try {
    const stored = JSON.parse(storage().getItem(STORAGE) || 'null');
    if (stored && typeof stored === 'object') kept = { ...DEFAULTS, ...stored };
  } catch { available = false; }
  if (!PLACES.includes(kept.screen)) kept.screen = 'analysis';
  if (typeof kept.analysisStage !== 'string' || !kept.analysisStage) kept.analysisStage = 'repository';
  if (!Array.isArray(kept.graphOpen) || kept.graphOpen.some(id => typeof id !== 'string')) kept.graphOpen = [];
  if (!Array.isArray(kept.graphAround) || kept.graphAround.some(id => typeof id !== 'string')) kept.graphAround = [];
  kept.natures = normalizeNatures(kept.natures);
  kept.natureMode = normalizeNatureMode(kept.natureMode);
  kept.graphProfile = normalizeProfile(kept.graphProfile);
  if (!isChosen(kept.chosen)) kept.chosen = {};
  if (!Array.isArray(kept.requestsClosed) || kept.requestsClosed.some(key => typeof key !== 'string')) kept.requestsClosed = [];
  if (typeof kept.graphCompact !== 'boolean') kept.graphCompact = false;
  if (typeof kept.desktopNotices !== 'boolean') kept.desktopNotices = true;
  if (typeof kept.dynamicStep !== 'boolean') kept.dynamicStep = true;
  if (typeof kept.graphMinimap !== 'boolean') kept.graphMinimap = true;
  if (!['files', 'changes', 'problems'].includes(kept.codeMode)) kept.codeMode = 'files';
  if (typeof kept.codeFile !== 'string') kept.codeFile = '';
  if (!Number.isInteger(kept.codeLine) || kept.codeLine < 0) kept.codeLine = 0;
  return { kept, available };
}
