// The explorer's UI state over the backend view: open groups, selection, nature/text filters, active flow and inspector panel.
import type { MapKept } from './kept.ts';
import { normalizeNatureMode, normalizeNatures, toggleNature } from './natures.ts';
import type { Nature, NatureMode } from './natures.ts';
import { closedSet, insideClosed, openWithout, thingById } from './projection.ts';
import type { FlowSummary, View, ViewEdge } from './projection.ts';

// What the inspector shows when no node or edge is chosen: the flow or the project, the one asked for last.
export type Panel = 'flow' | 'project' | null;
export type ExplorerState = {
  open: string[];
  selected: string | null;
  selectedEdge: string | null;
  filter: string;
  natures: Nature[];
  natureMode: NatureMode;
  flow: string | null;
  panel: Panel;
  warning: string | null;
};

export type Action =
  | { type: 'reset' }
  | { type: 'select'; id: string | null }
  | { type: 'selectEdge'; id: string | null }
  | { type: 'toggleGroup'; id: string; view?: View | null }
  | { type: 'closeGroups' }
  | { type: 'filter'; text: string }
  | { type: 'toggleNature'; nature: Nature }
  | { type: 'natureMode'; mode: NatureMode }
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
    selected: null,
    selectedEdge: null,
    filter: '',
    natures: normalizeNatures(kept?.natures),
    natureMode: normalizeNatureMode(kept?.natureMode),
    flow: null,
    panel: null,
    warning: null,
  };
}

// What the inspector shows: the chosen element or relation first, then the flow or the project.
export function shownDetails(state: ExplorerState): 'node' | 'edge' | Panel {
  if (state.selected !== null) return 'node';
  if (state.selectedEdge !== null) return 'edge';
  return state.panel;
}

// Choosing an element takes the project's info away for good; a flow stays underneath and returns when the choice is cleared.
const underChoice = (panel: Panel): Panel => (panel === 'project' ? null : panel);

export function reduce(state: ExplorerState, action: Action): ExplorerState {
  switch (action.type) {
    case 'reset':
      return initialState({ natures: state.natures, natureMode: state.natureMode });
    case 'select':
      return {
        ...state,
        selected: action.id,
        selectedEdge: action.id === null ? state.selectedEdge : null,
        panel: action.id === null ? state.panel : underChoice(state.panel),
      };
    case 'selectEdge':
      return {
        ...state,
        selectedEdge: action.id,
        selected: action.id === null ? state.selected : null,
        panel: action.id === null ? state.panel : underChoice(state.panel),
      };
    case 'toggleGroup': {
      const closing = state.open.includes(action.id);
      if (!closing) return { ...state, open: [...state.open, action.id], warning: null };
      const view = action.view ?? null;
      const gone = closedSet(view, action.id);
      const selected = insideClosed(view, state.selected, gone) ? action.id : state.selected;
      return { ...state, open: openWithout(state.open, view, action.id), selected, selectedEdge: null, warning: null };
    }
    case 'closeGroups':
      return { ...state, open: [], selectedEdge: null, warning: null };
    case 'filter':
      return { ...state, filter: action.text };
    case 'toggleNature':
      return { ...state, natures: toggleNature(state.natures, action.nature) };
    case 'natureMode':
      return { ...state, natureMode: normalizeNatureMode(action.mode) };
    case 'resetFilters':
      return { ...state, filter: '', natures: [] };
    case 'flow':
      if (action.ref === null) return { ...state, flow: null, panel: state.panel === 'flow' ? null : state.panel };
      return { ...state, flow: action.ref, panel: 'flow' };
    case 'info':
      return { ...state, selected: null, selectedEdge: null, panel: 'project' };
    case 'close':  // the flow stays chosen: clicking its sidebar item shows its steps again
      return { ...state, selected: null, selectedEdge: null, panel: null };
    case 'dropOpen':
      return {
        ...state,
        open: state.open.filter(item => item !== action.id),
        warning: action.reason ?? null,
      };
    case 'syncView': {
      const { view, refresh } = action;
      const hasSelected = state.selected === null || thingById(view, state.selected) !== undefined;
      const hasEdge = state.selectedEdge === null || view.edges.some((edge, index) => viewEdgeId(edge, index) === state.selectedEdge);
      const selected = hasSelected ? state.selected : null;
      const selectedEdge = hasEdge ? state.selectedEdge : null;
      const warning = !hasSelected && refresh ? `Non più presente nella nuova vista: ${state.selected}` : state.warning;
      if (selected === state.selected && selectedEdge === state.selectedEdge && warning === state.warning) return state;
      return { ...state, selected, selectedEdge, warning };
    }
    case 'syncFlows': {
      if (state.flow === null || action.flows.some(item => item.ref === state.flow)) return state;
      return { ...state, flow: null, panel: state.panel === 'flow' ? null : state.panel };
    }
  }
}
