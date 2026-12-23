// The Codebase Map. Reads only what is open from `/api/view` and `/api/flow`, following a live run's events when served by Daodan.
import { useCallback, useEffect, useRef, useState } from 'react';
import { AppWindow, startApp, useNotify, useWindow } from '@acaprino/sigrid/shell';
import type { AppView } from '@acaprino/sigrid/shell';
import { Badge, Button, Column, Icon, Select, Spacer, Text } from '@acaprino/sigrid/primitives';
import type { BadgeTone } from '@acaprino/sigrid/primitives';
import { Empty, FieldDefaults } from '@acaprino/sigrid/components';
import { ToolbarButton } from '@acaprino/sigrid/layout';
import { useCommand } from '@acaprino/sigrid/assemblies';
import '@acaprino/sigrid/styles.css';
import '@acaprino/sigrid/graph.css';
import { Details } from './details.tsx';
import { Explorer } from './explorer.tsx';
import { causeOf, whenFree } from './http.ts';
import { useExplorer } from './model.ts';
import type { Phase, Shown } from './model.ts';
import { projectName } from './names.ts';
import { Navigation } from './navigation.tsx';
import { DAODAN } from './page.ts';
import { findNodeForFile } from './projection.ts';
import { availableRuns, readEvents, runAddress } from './runs.ts';
import type { EventsPage, LiveEvent, Runs } from './runs.ts';
import { get } from './server.ts';
import { POLL_MS, Session, SessionDisclosure } from './session.tsx';
import { shownDetails } from './state.ts';
import { Failed, Loading } from './states.tsx';
import { TOKEN } from './token.ts';
import { EVENT_LABEL, FAILURE, plural } from './words.ts';

const VIEWS: AppView[] = [{ id: 'map', label: 'Mappa', icon: 'graph' }];

const STATUS: Record<Exclude<Phase, 'ready'>, { badge?: string; tone?: BadgeTone; text: string }> = {
  none: { text: 'Nessun run' },
  failed: { badge: 'Errore', tone: 'danger', text: 'Vista non leggibile' },
  loading: { badge: 'Lettura', tone: 'info', text: 'Carico la mappa…' },
};

const BUSY = 'server.busy';

// In a window of its own the map took the App's place, and this is the way back; in a browser the map is another tab.
function WayBack() {
  const label = "Torna all'analisi";
  const run = () => window.location.assign(`/app/?${new URLSearchParams({ token: TOKEN })}`);
  useCommand({ id: 'daodan.analysis', label, group: 'Viste', icon: <Icon name="back" />, run });
  return <ToolbarButton label={label} icon={<Icon name="back" />} onClick={run}>{label}</ToolbarButton>;
}

function App() {
  const [runs, setRuns] = useState<string[] | null>(null);
  const [standalone, setStandalone] = useState(false);
  const [runFailure, setRunFailure] = useState('');
  const [sessionTarget, setSessionTarget] = useState<string | null>(null);
  const [run, setRun] = useState(() => new URLSearchParams(window.location.search).get('run') ?? '');
  const [events, setEvents] = useState<LiveEvent[]>([]);
  const [version, setVersion] = useState(0);
  const [toShow, setToShow] = useState<Shown | null>(null);
  const search = useRef<HTMLInputElement>(null);
  const notify = useNotify();
  const window_ = useWindow();

  const sayBusy = useCallback(() => notify(FAILURE.retried, { id: BUSY }), [notify]);
  const read = useCallback(<T,>(url: string, wanted?: () => boolean) => whenFree(() => get<T>(url), sayBusy, wanted), [sayBusy]);
  const readRef = useRef(read);
  readRef.current = read;

  const enabled = standalone || (runs !== null && run !== '');
  const model = useExplorer(standalone ? '' : run, enabled, version, read);
  const { state, dispatch, view } = model;
  const phase: Phase = runFailure || model.failure ? 'failed' : runs !== null && !runs.length ? 'none' : model.ready ? 'ready' : 'loading';
  const ready = phase === 'ready';
  const detailsOpen = ready && shownDetails(state) !== null;
  const close = () => dispatch({ type: 'close' });
  const show = (asked: Shown) => setToShow(asked);

  useCommand({ id: 'daodan.project.info', label: 'Informazioni sul progetto', group: 'Viste', icon: <Icon name="info" />, when: ready, run: () => dispatch({ type: 'info' }) });
  useCommand({ id: 'daodan.details.close', label: 'Chiudi dettaglio', group: 'Viste', keys: 'Escape', icon: <Icon name="close" />, when: detailsOpen, run: close });
  useEffect(() => window_.setTitle(document.title), [window_]);

  const discovery = useRef(0);
  const listRuns = useCallback(async (wanted?: string) => {
    const mine = ++discovery.current;
    const current = () => mine === discovery.current;
    setRunFailure('');
    try {
      const json = await readRef.current<Runs>('./api/runs', current);
      if (!current() || !json) return;
      const { ids, unreadable } = availableRuns(json);
      setStandalone(false);
      setSessionTarget(json.session === false ? null : json.target ?? '.');
      setRuns(ids);
      setRun(previous => [wanted, previous].find(id => id && ids.includes(id)) ?? ids.at(-1) ?? '');
      if (!ids.length && unreadable) setRunFailure(unreadable);
    } catch (reason) {
      if (!current()) return;
      // Static exports have no runs endpoint. Other errors need a retry of discovery.
      if ((reason as { status?: number })?.status === 404) setStandalone(true);
      else setRunFailure(causeOf(reason));
    }
  }, []);

  useEffect(() => {
    void listRuns();
    return () => { discovery.current += 1; };
  }, [listRuns]);

  useEffect(() => {
    if (!runs || !run || !runs.includes(run)) return;
    const url = runAddress(window.location.href, run);
    if (url !== window.location.href) window.history.replaceState(window.history.state, '', url);
  }, [runs, run]);

  const liveRun = runs?.includes(run) && sessionTarget !== null ? run : '';
  useEffect(() => {
    setEvents([]);
    if (!liveRun) return;
    let cursor = 0, stopped = false, busy = false;
    const poll = async () => {
      if (busy) return;
      busy = true;
      try {
        const batch = await readEvents(cursor, after => stopped ? Promise.resolve(undefined)
          : readRef.current<EventsPage>(`./api/events?run=${encodeURIComponent(liveRun)}&after=${after}`, () => !stopped));
        if (stopped || !batch) return;
        cursor = batch.cursor;
        if (batch.events.length) setEvents(current => [...current, ...batch.events].slice(-20));
        if (batch.refresh) setVersion(v => v + 1);
      } catch { /* the next poll retries the full batch */ } finally { busy = false; }
    };
    void poll();
    const timer = window.setInterval(poll, POLL_MS);
    return () => { stopped = true; window.clearInterval(timer); };
  }, [liveRun]);

  const last = events[events.length - 1];
  const meta = view?.meta ?? {};
  // A finding's file: selects and focuses the visible node that holds it now.
  const pick = (file: string) => {
    if (!view) return;
    const id = findNodeForFile(view, file);
    if (id) { dispatch({ type: 'select', id }); show({ id }); }
  };
  const session = sessionTarget === null ? null : { target: sessionTarget, onPick: pick, onRun: (id: string) => { void listRuns(id); }, onBusy: sayBusy };

  const status = <>
    {phase === 'ready'
      ? <Text variant="soft" data-selectable="">{projectName(meta)}{meta.target && meta.target !== '.' ? ` / ${String(meta.target)}` : ''}{meta.run_id ? ` · run ${String(meta.run_id)}` : meta.head_rev ? ` · rev ${String(meta.head_rev)}` : ''}</Text>
      : <>{STATUS[phase].badge && <Badge tone={STATUS[phase].tone}>{STATUS[phase].badge}</Badge>}<Text variant="soft">{STATUS[phase].text}</Text></>}
    {/* the last event of a run at work; a run at rest says nothing there */}
    {(ready || !!runs?.length) && last && <><Spacer />
      <Text data-selectable="">{`${last.timestamp} · ${EVENT_LABEL[last.event] ?? last.event}${last.phase == null ? '' : ` · fase ${last.phase}`}${last.message ? ` · ${last.message}` : ''}`}</Text></>}
  </>;

  const runPicker = !!runs?.length && <Select size="sm" aria-label="Run" value={run}
    onValueChange={setRun} options={runs.map(id => ({ value: id, label: `Run ${id}` }))} />;

  return <AppWindow views={VIEWS} view="map" onView={() => {}} placesIn="sidebar" contentLabel="Mappa"
    search={ready ? () => search.current?.focus() : null} status={status}
    tools={window_.own && <WayBack />}
    footer={<Text>{ready && view ? `${plural(view.nodes.length, 'nodo', 'nodi')} · ${plural(view.files, 'file', 'file')}` : 'Nessuna mappa'}</Text>}
    sidebar={sidebar => <Navigation model={model} phase={phase} show={show} sidebar={sidebar} />}
    inspector={<Details model={model} open={detailsOpen} close={close} />}>
    <Explorer model={model} title="Mappa" search={search} toShow={toShow} ready={ready} runs={runPicker}>
      {session && !!runs?.length && <Column pad="lg"><SessionDisclosure {...session} /></Column>}
      {phase === 'none' && <Column pad="lg" gap="xl">
        <Empty title="Nessun run" description="Creane uno qui sotto, o avvia una mappa nella sessione." />
        <Button variant="ghost" onClick={() => { void listRuns(); }}>Aggiorna elenco run</Button>
        {session && <Session {...session} />}
      </Column>}
      {runFailure && <Column pad="lg" gap="xl">
        <Failed title="Run non leggibili" cause={runFailure} retry={() => { void listRuns(); }} />
        {session && !runs?.length && <Session {...session} />}
      </Column>}
      {phase === 'failed' && !runFailure && <Column pad="lg"><Failed title="Vista non leggibile" cause={model.failure} retry={model.retry}
        actions={state.open.length > 0 && <Button variant="ghost" onClick={() => { dispatch({ type: 'closeGroups' }); model.retry(); }}>Chiudi i gruppi aperti</Button>} /></Column>}
      {phase === 'loading' && <Column pad="lg"><Loading label="Carico la mappa…" /></Column>}
    </Explorer>
  </AppWindow>;
}

startApp(DAODAN, document.getElementById('app')!, <FieldDefaults variant="soft"><App /></FieldDefaults>);
