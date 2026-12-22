// The explorer's state and backend data: fetches `/api/view` with open groups and nature filter, plus `/api/flow` (list + detail).
import { useCallback, useEffect, useMemo, useReducer, useRef, useState } from 'react';
import { flowEnds } from './flow-steps.ts';
import { causeOf } from './http.ts';
import { readMapKept, writeMapKept } from './kept.ts';
import { natureParams } from './natures.ts';
import type { Nature, NatureMode } from './natures.ts';
import { partAround } from './part.ts';
import { profileParam } from './profiles.ts';
import { filterView, parseFlowDetail, parseFlowList, parseView } from './projection.ts';
import type { FilteredView, FlowDetail, FlowSummary, View } from './projection.ts';
import { initialState, reduce } from './state.ts';
import { useLastFlow } from './useLastFlow.ts';

// What the page is doing: there is no run, the view cannot be read, it is being read, or it is shown.
export type Phase = 'none' | 'failed' | 'loading' | 'ready';
export type Model = ReturnType<typeof useExplorer>;
// What was last asked for outside the canvas, to bring into its view: a node/group id, or the nodes of a flow.
export type Shown = { id: string } | { flow: string };
export type Reader = <T>(url: string, wanted?: () => boolean) => Promise<T | undefined>;

export function viewUrl(
  run: string,
  open: readonly string[],
  natures: readonly Nature[] = [],
  mode: NatureMode = 'highlight',
  profile: string | null = null,
): string {
  const params = new URLSearchParams();
  if (run) params.set('run', run);
  if (open.length) params.set('open', JSON.stringify([...open].sort()));
  for (const [key, value] of Object.entries(natureParams(natures, mode))) params.set(key, value);
  for (const [key, value] of Object.entries(profileParam(profile))) params.set(key, value);
  const query = params.toString();
  return query ? `./api/view?${query}` : './api/view';
}

export function flowListUrl(run: string, profile: string | null = null): string {
  const params = new URLSearchParams();
  if (run) params.set('run', run);
  for (const [key, value] of Object.entries(profileParam(profile))) params.set(key, value);
  const query = params.toString();
  return query ? `./api/flow?${query}` : './api/flow';
}

export function flowDetailUrl(run: string, id: string, open: readonly string[], profile: string | null = null,
  natures: readonly Nature[] = [], mode: NatureMode = 'highlight'): string {
  const params = new URLSearchParams();
  if (run) params.set('run', run);
  params.set('id', id);
  for (const [key, value] of Object.entries(natureParams(natures, mode))) params.set(key, value);
  if (open.length) params.set('open', JSON.stringify([...open].sort()));
  for (const [key, value] of Object.entries(profileParam(profile))) params.set(key, value);
  return `./api/flow?${params.toString()}`;
}

export function useExplorer(run: string, enabled: boolean, version: number, read: Reader) {
  const [state, dispatch] = useReducer(reduce, undefined, () => initialState(readMapKept()));
  const [settledRun, setSettledRun] = useState(run);
  const [viewState, setViewState] = useState<{ view: View; openKey: string } | null>(null);
  const [flows, setFlows] = useState<FlowSummary[]>([]);
  // null while waiting, empty string on success, the server's reason on failure.
  const [flowListFailure, setFlowListFailure] = useState<string | null>(null);
  const [flowDetails, setFlowDetails] = useState<{ scope: string; byOpen: Record<string, FlowDetail | string> }>({ scope: '', byOpen: {} });
  const [viewLoading, setViewLoading] = useState(false);
  const [failure, setFailure] = useState('');
  const [reload, setReload] = useState(0);
  const readRef = useRef(read);
  readRef.current = read;
  const view = viewState?.view ?? null;
  const viewOpenKey = viewState?.openKey ?? '[]';

  // Persist nature filter selection, mode and compact face preference across page openings.
  useEffect(() => {
    writeMapKept({ natures: state.natures, natureMode: state.natureMode, compact: state.compact });
  }, [state.natures, state.natureMode, state.compact]);

  // Switching run resets open groups and selection before fetching, so old open ids are never sent to another run.
  useEffect(() => {
    if (settledRun === run) return;
    dispatch({ type: 'reset' });
    setViewState(null);
    setFlows([]);
    setFlowListFailure(null);
    setFlowDetails({ scope: '', byOpen: {} });
    setFailure('');
    setSettledRun(run);
  }, [run, settledRun]);

  const openKey = useMemo(() => JSON.stringify([...state.open].sort()), [state.open]);
  const natureQuery = useMemo(() => JSON.stringify(natureParams(state.natures, state.natureMode)), [state.natures, state.natureMode]);
  const flowScope = JSON.stringify([run, state.flow, state.profile, natureQuery, version, reload]);
  const lastVersion = useRef(version);
  const viewAsk = useRef(0);

  // Fetch `/api/view` for the current run, open groups and nature filter.
  useEffect(() => {
    if (!enabled || settledRun !== run) return;
    const mine = (viewAsk.current += 1);
    const wanted = () => mine === viewAsk.current;
    const isRefresh = version !== lastVersion.current;
    lastVersion.current = version;
    const openIds: string[] = JSON.parse(openKey);
    const parsedNatures = JSON.parse(natureQuery) as Record<string, string>;
    const natures: Nature[] = parsedNatures.natures ? JSON.parse(parsedNatures.natures) : [];
    const mode: NatureMode = parsedNatures.mode === 'hide' ? 'hide' : 'highlight';
    setViewLoading(true);
    readRef.current<unknown>(viewUrl(run, openIds, natures, mode, state.profile), wanted)
      .then(json => {
        if (!wanted() || json === undefined) return;
        const parsed = parseView(json);
        setViewState({ view: parsed, openKey });
        setFailure('');
        setViewLoading(false);
        dispatch({ type: 'syncView', view: parsed, refresh: isRefresh });
      })
      .catch(reason => {
        if (!wanted()) return;
        const cause = causeOf(reason);
        // Server refusal for an open id (`app_view._open`): drop that id and keep the rest of the map open.
        const refused = openIds.length > 0 ? /to open: ("(?:\\.|[^"\\])*")$/.exec(cause) : null;
        if (refused) {
          let dropped: unknown;
          try { dropped = JSON.parse(refused[1]); } catch { dropped = null; }
          if (typeof dropped === 'string') {
            setViewLoading(false);
            dispatch({ type: 'dropOpen', id: dropped, reason: cause });
            return;
          }
        }
        setViewLoading(false);
        setFailure(cause);
      });
    return () => { viewAsk.current += 1; };
  }, [enabled, run, settledRun, openKey, natureQuery, state.profile, version, reload]);

  // Fetch `/api/flow` list for the current run and active profile.
  const flowsAsk = useRef(0);
  useEffect(() => {
    if (!enabled || settledRun !== run) return;
    const mine = (flowsAsk.current += 1);
    const wanted = () => mine === flowsAsk.current;
    setFlowListFailure(null);
    readRef.current<unknown>(flowListUrl(run, state.profile), wanted)
      .then(json => {
        if (!wanted() || json === undefined) return;
        const list = parseFlowList(json).flows;
        setFlows(list);
        setFlowListFailure('');
        dispatch({ type: 'syncFlows', flows: list });
      })
      .catch(reason => {
        if (wanted()) setFlowListFailure(causeOf(reason));
      });
    return () => { flowsAsk.current += 1; };
  }, [enabled, run, settledRun, state.profile, version, reload]);

  // Fetch `/api/flow?id=...&open=...&profile=...` when a flow is active, keyed by openKey so it stays aligned with the drawn view.
  const detailAsk = useRef(0);
  useEffect(() => {
    if (!enabled || settledRun !== run || state.flow === null) {
      setFlowDetails({ scope: flowScope, byOpen: {} });
      return;
    }
    const mine = (detailAsk.current += 1);
    const wanted = () => mine === detailAsk.current;
    const openIds: string[] = JSON.parse(openKey);
    const settle = (result: FlowDetail | string) => {
      if (!wanted()) return;
      setFlowDetails(prev => ({
        scope: flowScope,
        byOpen: { ...(prev.scope === flowScope ? prev.byOpen : {}), [openKey]: result },
      }));
    };
    const url = flowDetailUrl(run, state.flow, openIds, state.profile, state.natures, state.natureMode);
    readRef.current<unknown>(url, wanted)
      .then(json => {
        if (!wanted() || json === undefined) return;
        const parsed = parseFlowDetail(json);
        if (parsed.flow !== state.flow) throw new Error('Il server ha restituito un altro flusso.');
        settle(parsed);
      })
      .catch(reason => settle(causeOf(reason)));
    return () => { detailAsk.current += 1; };
  }, [enabled, run, settledRun, state.flow, openKey, state.profile, version, reload, flowScope]);

  const retry = useCallback(() => {
    setFailure('');
    setReload(n => n + 1);
  }, []);

  const scopedFlow = flowDetails.scope === flowScope ? flowDetails.byOpen[viewOpenKey] ?? null : null;
  const flowFailure = typeof scopedFlow === 'string' ? scopedFlow : '';
  const activeFlow = typeof scopedFlow === 'string' ? null : scopedFlow;
  const lastFlow = useLastFlow(activeFlow, state.flow);
  const followed = state.around === null ? null : lastFlow;
  const visible = useMemo<FilteredView>(() => {
    if (!view) return { nodes: [], open: [], edges: [], filtered: 0 };
    const found = filterView(view, state.filter, state.selected);
    if (state.around === null) return found;
    const part = partAround(found, [...state.around, ...flowEnds(followed)]);
    return { ...part, filtered: view.nodes.length - part.nodes.length };
  }, [view, state.filter, state.selected, state.around, followed]);
  const ready = view !== null && failure === '';

  return { state, dispatch, view, visible, flows, activeFlow, flowListFailure, flowFailure, viewLoading, failure, retry, ready };
}
