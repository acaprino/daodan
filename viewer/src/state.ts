// The explorer's UI state over the backend view: open groups, selection, text filter, active flow and inspector panel.
import { closedSet, insideClosed, openWithout, thingById } from './projection.ts';
import type { FlowSummary, View } from './projection.ts';

// What the inspector shows when no node is chosen: the flow or the project, the one asked for last.
export type Panel = 'flow' | 'project' | null;
export type ExplorerState = {
  open: string[];
  selected: string | null;
  filter: string;
  flow: string | null;
  panel: Panel;
  warning: string | null;
};

export type Action =
  | { type: 'reset' }
  | { type: 'select'; id: string | null }
  | { type: 'toggleGroup'; id: string; view?: View | null }
  | { type: 'closeGroups' }
  | { type: 'filter'; text: string }
  | { type: 'resetFilters' }
  | { type: 'flow'; ref: string | null }
  | { type: 'info' }
  | { type: 'close' }
  | { type: 'syncView'; view: View; refresh?: boolean }
  | { type: 'syncFlows'; flows: readonly FlowSummary[] }
  | { type: 'dropOpen'; id: string; reason?: string };

export function initialState(): ExplorerState {
  return { open: [], selected: null, filter: '', flow: null, panel: null, warning: null };
}

// What the inspector shows: the chosen element first, then the flow or the project.
export function shownDetails(state: ExplorerState): 'node' | Panel {
  return state.selected === null ? state.panel : 'node';
}

// Choosing an element takes the project's info away for good; a flow stays underneath and returns when the choice is cleared.
const underChoice = (panel: Panel): Panel => (panel === 'project' ? null : panel);

export function reduce(state: ExplorerState, action: Action): ExplorerState {
  switch (action.type) {
    case 'reset':
      return initialState();
    case 'select':
      return { ...state, selected: action.id, panel: action.id === null ? state.panel : underChoice(state.panel) };
    case 'toggleGroup': {
      const closing = state.open.includes(action.id);
      if (!closing) return { ...state, open: [...state.open, action.id], warning: null };
      const view = action.view ?? null;
      const gone = closedSet(view, action.id);
      const selected = insideClosed(view, state.selected, gone) ? action.id : state.selected;
      return { ...state, open: openWithout(state.open, view, action.id), selected, warning: null };
    }
    case 'closeGroups':
      return { ...state, open: [], warning: null };
    case 'filter':
      return { ...state, filter: action.text };
    case 'resetFilters':
      return { ...state, filter: '' };
    case 'flow':
      if (action.ref === null) return { ...state, flow: null, panel: state.panel === 'flow' ? null : state.panel };
      return { ...state, flow: action.ref, panel: 'flow' };
    case 'info':
      return { ...state, selected: null, panel: 'project' };
    case 'close':  // the flow stays chosen: clicking its sidebar item shows its steps again
      return { ...state, selected: null, panel: null };
    case 'dropOpen':
      return {
        ...state,
        open: state.open.filter(item => item !== action.id),
        warning: action.reason ?? null,
      };
    case 'syncView': {
      const { view, refresh } = action;
      const hasSelected = state.selected === null || thingById(view, state.selected) !== undefined;
      const selected = hasSelected ? state.selected : null;
      const warning = !hasSelected && refresh ? `Non più presente nella nuova vista: ${state.selected}` : state.warning;
      if (selected === state.selected && warning === state.warning) return state;
      return { ...state, selected, warning };
    }
    case 'syncFlows': {
      if (state.flow === null || action.flows.some(item => item.ref === state.flow)) return state;
      return { ...state, flow: null, panel: state.panel === 'flow' ? null : state.panel };
    }
  }
}
