// The explorer's UI state over the backend view: open groups, selection, nature/text filters, active flow and inspector panel.
import type { MapKept } from './kept.ts';
import { normalizeNatureMode, normalizeNatures, toggleNature } from './natures.ts';
import type { Nature, NatureMode } from './natures.ts';
import { normalizeProfile, reconcileProfile } from './profiles.ts';
import { aroundOf, closedSet, insideClosed, openWithout, thingById } from './projection.ts';
import type { FlowSummary, View, ViewEdge } from './projection.ts';

// What the inspector shows when no node or edge is chosen: the flow or the project, the one asked for last.
export type Panel = 'flow' | 'project' | null;
export type ExplorerState = {
  open: string[];
  around: string[] | null;  // the things the graph is drawn around where it is too large to lay out whole (`part.ts`); empty: none chosen; null: the whole graph
  selected: string | null;
  selectedEdge: string | null;
  edgeInFlow: boolean;
  filter: string;
  natures: Nature[];
  natureMode: NatureMode;
  compact: boolean;
  profile: string | null;
  flow: string | null;
  panel: Panel;
  warning: string | null;
};

export type Action =
  | { type: 'reset' }
  | { type: 'select'; id: string | null }
  | { type: 'selectEdge'; id: string | null; keepFlow?: boolean }
  | { type: 'toggleGroup'; id: string; view?: View | null }
  | { type: 'closeGroups' }
  | { type: 'part'; view?: View | null }
  | { type: 'filter'; text: string }
  | { type: 'toggleNature'; nature: Nature }
  | { type: 'natureMode'; mode: NatureMode }
  | { type: 'compact'; compact: boolean }
  | { type: 'profile'; profile: string | null }
  | { type: 'resetFilters' }
  | { type: 'flow'; ref: string | null }
  | { type: 'info' }
  | { type: 'close' }
  | { type: 'syncView'; view: View; refresh?: boolean }
  | { type: 'syncFlows'; flows: readonly FlowSummary[] }
  | { type: 'dropOpen'; id: string; reason?: string };

export const viewEdgeId = (edge: ViewEdge, index: number): string => edge.id ?? `${edge.source}->${edge.target}#${index}`;

export function initialState(kept?: Partial<MapKept>): ExplorerState {
  return {
    open: [],
    around: null,
    selected: null,
    selectedEdge: null,
    edgeInFlow: false,
    filter: '',
    natures: normalizeNatures(kept?.natures),
    natureMode: normalizeNatureMode(kept?.natureMode),
    compact: Boolean(kept?.compact),
    profile: null,
    flow: null,
    panel: null,
    warning: null,
  };
}

// What the inspector shows: the chosen element first, then a non-flow relation, then the flow or the project.
export function shownDetails(state: ExplorerState): 'node' | 'edge' | Panel {
  if (state.selected !== null) return 'node';
  if (state.selectedEdge !== null && !state.edgeInFlow) return 'edge';
  return state.panel;
}

// Choosing an element takes the project's info away for good; a flow stays underneath and returns when the choice is cleared.
const underChoice = (panel: Panel): Panel => (panel === 'project' ? null : panel);

// Where a part of the graph is drawn, it follows what the person chooses, opens or closes.
const follow = (around: string[] | null, id: string | null): string[] | null => (around === null || id === null ? around : aroundOf(id));

export function reduce(state: ExplorerState, action: Action): ExplorerState {
  switch (action.type) {
    case 'reset':
      return initialState({ natures: state.natures, natureMode: state.natureMode, compact: state.compact });
    case 'select':
      return {
        ...state,
        around: follow(state.around, action.id),
        selected: action.id,
        selectedEdge: action.id === null ? state.selectedEdge : null,
        edgeInFlow: action.id === null ? state.edgeInFlow : false,
        panel: action.id === null ? state.panel : underChoice(state.panel),
      };
    case 'selectEdge': {
      const keepFlow = Boolean(action.keepFlow) && state.flow !== null;
      if (action.id === null) {
        return {
          ...state,
          selectedEdge: null,
          edgeInFlow: false,
          panel: keepFlow ? 'flow' : state.panel,
        };
      }
      return {
        ...state,
        selectedEdge: action.id,
        edgeInFlow: keepFlow,
        selected: null,
        panel: keepFlow ? 'flow' : underChoice(state.panel),
      };
    }
    case 'toggleGroup': {
      const closing = state.open.includes(action.id);
      const around = follow(state.around, action.id);
      if (!closing) return { ...state, around, open: [...state.open, action.id], warning: null };
      const view = action.view ?? null;
      const gone = closedSet(view, action.id);
      const selected = insideClosed(view, state.selected, gone) ? action.id : state.selected;
      return { ...state, around, open: openWithout(state.open, view, action.id), selected, selectedEdge: null, edgeInFlow: false, warning: null };
    }
    case 'closeGroups':
      return { ...state, open: [], selectedEdge: null, edgeInFlow: false, warning: null };
    case 'part': {  // around what the person looks at: the thing chosen, else the ends of the relation chosen and the group opened last
      const edge = action.view?.edges.find((item, index) => viewEdgeId(item, index) === state.selectedEdge);
      const opened = state.open.at(-1);
      return { ...state, around: state.selected !== null ? aroundOf(state.selected) : [...(edge ? [edge.source, edge.target] : []), ...(opened === undefined ? [] : aroundOf(opened))] };
    }
    case 'filter':
      return { ...state, filter: action.text };
    case 'toggleNature':
      return { ...state, natures: toggleNature(state.natures, action.nature) };
    case 'natureMode':
      return { ...state, natureMode: normalizeNatureMode(action.mode) };
    case 'compact':
      return { ...state, compact: action.compact };
    case 'profile':
      return { ...state, profile: normalizeProfile(action.profile), selectedEdge: null, edgeInFlow: false };
    case 'resetFilters':
      return { ...state, around: null, filter: '', natures: [], profile: null };
    case 'flow':
      if (action.ref === null) {
        return {
          ...state,
          flow: null,
          selectedEdge: state.edgeInFlow ? null : state.selectedEdge,
          edgeInFlow: false,
          panel: state.panel === 'flow' ? null : state.panel,
        };
      }
      return {
        ...state,
        flow: action.ref,
        selectedEdge: state.flow === action.ref && state.edgeInFlow ? state.selectedEdge : null,
        edgeInFlow: state.flow === action.ref ? state.edgeInFlow : false,
        panel: 'flow',
      };
    case 'info':
      return { ...state, selected: null, selectedEdge: null, edgeInFlow: false, panel: 'project' };
    case 'close':  // the flow stays chosen: clicking its sidebar item shows its steps again
      return { ...state, selected: null, selectedEdge: null, edgeInFlow: false, panel: null };
    case 'dropOpen':
      return {
        ...state,
        open: openWithout(state.open, null, action.id),
        warning: action.reason ?? null,
      };
    case 'syncView': {
      const { view, refresh } = action;
      const profile = reconcileProfile(state.profile, view.profiles);
      const hasSelected = state.selected === null || thingById(view, state.selected) !== undefined;
      const hasEdge = state.selectedEdge === null || view.edges.some((edge, index) => viewEdgeId(edge, index) === state.selectedEdge);
      const selected = hasSelected ? state.selected : null;
      const selectedEdge = hasEdge ? state.selectedEdge : null;
      const edgeInFlow = hasEdge ? state.edgeInFlow : false;
      const warning = !hasSelected && refresh ? `Non più presente nella nuova vista: ${state.selected}` : state.warning;
      if (profile === state.profile && selected === state.selected && selectedEdge === state.selectedEdge && edgeInFlow === state.edgeInFlow && warning === state.warning) return state;
      return { ...state, profile, selected, selectedEdge, edgeInFlow, warning };
    }
    case 'syncFlows': {
      if (state.flow === null || action.flows.some(item => item.ref === state.flow)) return state;
      return {
        ...state,
        flow: null,
        selectedEdge: state.edgeInFlow ? null : state.selectedEdge,
        edgeInFlow: false,
        panel: state.panel === 'flow' ? null : state.panel,
      };
    }
  }
}
