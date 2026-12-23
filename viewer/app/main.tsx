// The App page: a repository, its analysis, its graph and the questions to the engine, over the local server. The window is
// Imago's, with the screens as its views; the app has one context at a time, so there is no sidebar.
import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react';
import type { ComponentType, ReactNode } from 'react';
import { FieldDefaults } from '@acaprino/sigrid/components';
import { AppWindow, focusContent, ScreenBoundary, startApp, useFocusKept, useNotices, useNotify, useWindow } from '@acaprino/sigrid/shell';
import type { AppView } from '@acaprino/sigrid/shell';
import { useMedia } from '@acaprino/sigrid';
import { Badge, Cluster, Column, Heading, Icon, Progress, Spacer, Text } from '@acaprino/sigrid/primitives';
import { Inspector, Places, ToolbarButton } from '@acaprino/sigrid/layout';
import { useCommand } from '@acaprino/sigrid/assemblies';
import { GraphLegend } from '@acaprino/sigrid/graph';
import '@acaprino/sigrid/styles.css';
import '@acaprino/sigrid/graph.css';
import { Mark } from '../src/mark.tsx';
import { DAODAN } from '../src/page.ts';
import { plural } from '../src/words.ts';
import { analysisActions, AnalysisScreen } from './analysis.tsx';
import { codeActions, CodeScreen } from './code-screen.tsx';
import { CommandDialog } from './command-form.tsx';
import { engineActions, EngineScreen } from './engine-screen.tsx';
import { FrameContext } from './frame.tsx';
import type { Detail, Frame } from './frame.tsx';
import { graphActions, GraphScreen, useVisible } from './graph-screen.tsx';
import { ProjectFileCommands } from './project-screen.tsx';
import { short } from './repository.ts';
import { asksNow, requestKeys, requestsOf } from './requests.ts';
import { RequestsDrawer, WAITING } from './requests-drawer.tsx';
import { askKeys } from './dialogue.ts';
import { explorationActions, ExplorationScreen } from './exploration-screen.tsx';
import { serviceLine } from './notices.ts';
import { finishedNotice, runningAnalysis, statusOf } from './plan.ts';
import { overviewActions, OverviewScreen } from './overview-screen.tsx';
import { KEY } from '../src/lines.ts';
import { legendFor } from './scene.ts';
import { ctx, slug } from './snapshot.ts';
import { AgainCommand } from './step-tools.tsx';
import type { Snapshot } from './snapshot.ts';
import type { Place } from './storage.ts';
import { model, useModel } from './use-model.ts';
import { graphShown, wholeGraph } from './whole.ts';
import { toggleWhole } from './work.tsx';

// The screens: their word in the bar, their command, what they draw, and what is in the window's action bar once the server is read
// (null where there is nothing: an element that draws nothing would leave an empty bar).
// `brief`: the word at the foot of a phone, where six places share the width and the whole one would be cut.
type Screen = AppView<Place> & { brief?: string; Screen: ComponentType; actions: (s: Snapshot, narrow: boolean) => ReactNode };
const PLACES: Screen[] = [
  { id: 'overview', label: 'Panoramica', brief: 'Riepilogo', icon: 'home', command: 'Vai alla Panoramica', Screen: OverviewScreen, actions: overviewActions },
  { id: 'analysis', label: 'Analisi', icon: 'layers', command: 'Vai ad Analisi', Screen: AnalysisScreen, actions: analysisActions },
  { id: 'graph', label: 'Grafo', icon: 'graph', command: 'Vai al Grafo', Screen: GraphScreen, actions: graphActions },
  { id: 'code', label: 'Codice', icon: 'code', command: 'Vai al Codice', Screen: CodeScreen, actions: codeActions },
  { id: 'exploration', label: 'Esplorazione', brief: 'Esplora', icon: 'comment', command: 'Vai all’Esplorazione', Screen: ExplorationScreen, actions: explorationActions },
  { id: 'engine', label: 'Motore', icon: 'ai', command: 'Vai a Motore e domande', Screen: EngineScreen, actions: engineActions },
];
const BRIEF = PLACES.map(place => ({ ...place, label: place.brief ?? place.label }));
// Each screen once: the ones already seen stay as they were left.
const SCREENS = Object.fromEntries(PLACES.map(({ id, Screen }) => [id, <Screen />])) as Record<Place, ReactNode>;

// Whether the focus is in the details, beside the content or over it, or in the palette that closes them.
const inDetails = () => document.activeElement?.closest('aside, [role="dialog"]') != null;

// What the screens share. It changes with the details alone, so an event of the run draws again only what reads it.
// `leave`: the details of a screen go with it, and the focus stays where the person is.
// Details are of the screen they were opened on: a screen changed by the model (a notice of the window, a file opened alone) does not
// keep another's in the inspector.
function useShared(screen: string): { frame: Frame; leave: () => void } {
  const [opened, setDetail] = useState<{ detail: Detail; screen: string } | null>(null);
  const detail = opened && opened.screen === screen ? opened.detail : null;
  const [asking, setAsking] = useState(false);
  const [field, search] = useState<HTMLInputElement | null>(null);
  const opener = useRef<HTMLElement | null>(null), back = useRef<HTMLElement | null>(null);
  const show = useCallback((next: Detail) => {
    const at = document.activeElement;
    if (next.opener !== undefined) opener.current = next.opener;
    else if (!inDetails()) opener.current = at instanceof HTMLElement && at !== document.body ? at : null;
    setDetail({ detail: next, screen: model.snapshot().kept.screen });
    setAsking(false);
  }, []);
  const ask = useCallback(() => setAsking(true), []);
  const hush = useCallback(() => setAsking(false), []);
  const close = useCallback(() => {
    back.current = inDetails() ? opener.current : null;
    setDetail(null);
  }, []);
  const leave = useCallback(() => setDetail(null), []);
  const go = useCallback((act: () => void) => {
    leave();
    act();
    focusContent();
  }, []);
  // The inspector gives the focus back to the last place outside it, or to the content; what opened the details comes first.
  useLayoutEffect(() => {
    if (detail === null) back.current?.focus({ preventScroll: true });
    back.current = null;
  }, [detail]);
  return { frame: useMemo(() => ({ search, field, detail, show, close, asking, ask, hush, go }), [field, detail, asking]), leave };
}

// The key of the graph in view, in the foot: the graph has the room it took.
function Key() {
  const s = useModel();
  const shown = useVisible(s.graph), edges = s.kept.screen === 'graph' ? shown?.edges : s.graph?.edges;
  const flow = s.kept.screen === 'graph' && s.activeFlow?.flow === s.activeFlowRef ? s.activeFlow : null;
  const things = useMemo(() => {
    const nodes = s.kept.screen === 'graph' ? shown?.nodes : s.graph?.nodes;
    const open = s.kept.screen === 'graph' ? shown?.open : [];
    return [...(nodes ?? []), ...(open ?? [])];
  }, [s.kept.screen, shown?.nodes, shown?.open, s.graph?.nodes]);
  const entries = useMemo(() => legendFor(things, edges ?? [], flow), [things, edges, flow]);
  return entries.length > 0 && <GraphLegend aria-label={KEY} entries={entries} />;
}

function App() {
  const s = useModel();
  const { frame, leave } = useShared(s.kept.screen);
  const { field, detail, close, asking, ask, hush } = frame;
  const notify = useNotify(), { unread } = useNotices(), window_ = useWindow();
  const narrow = useMedia('(width < 620px)'), tight = useMedia('(width < 1000px)');  // the status row is one line
  const place = PLACES.find(item => item.id === s.kept.screen)!;
  useFocusKept(s.kept.analysisStage);
  useEffect(() => window_.setTitle(document.title), [window_]);  // the window's title is the page's
  useEffect(() => model.start(notify), [notify]);  // once: the handle of the window is another at each notice kept

  // Ctrl+F: the search of the screen in view.
  const find = (at: HTMLInputElement) => { at.focus(); };
  // The drawer of the requests opens by itself when something new asks, and moves no focus; closed by the person, it waits for something
  // else. Where it is not beside the page but over it, what asks is said, and the button opens it. With Daodan not in front Windows says it.
  const requests = requestKeys(requestsOf(s)), waiting = WAITING(requests.length), asks = askKeys(s.server?.dialogue);
  useEffect(() => {
    if (!asksNow(requests, s.kept.requestsClosed)) return;
    // What the exploration asks is answered in its conversation: on its screen the request is already in sight, and no drawer covers it.
    if (s.kept.screen === 'exploration' && !asksNow(requests.filter(key => !asks.includes(key)), s.kept.requestsClosed)) return;
    if (tight) notify(waiting, { id: 'daodan.requests', actions: [{ label: 'Richieste', items: [{ id: 'open', label: 'Apri', onClick: ask }] }] });
    else ask();
    if (s.kept.desktopNotices) void window_.tell(waiting, 'Apri Daodan per rispondere.', ask);
  }, [requests.join('\n')]);
  // When an analysis ends while Daodan is not in front, Windows says so too (never on the first load of one already done).
  const busy = runningAnalysis(s), wasBusy = useRef(false);
  useEffect(() => {
    const ended = wasBusy.current && !busy;
    wasBusy.current = busy;
    if (!ended || !s.kept.desktopNotices) return;
    const done = finishedNotice(s);
    if (done) void window_.tell(done.title, done.text, () => { hush(); model.selectStage('assemble_graph'); });
  }, [busy]);
  const closeRequests = () => {
    hush();
    model.keep({ requestsClosed: requests });
  };
  const toggleRequests = () => (asking ? closeRequests() : ask());
  useCommand({ id: 'daodan.requests', label: 'Richieste', group: 'Viste', icon: <Icon name="notifications" />, run: toggleRequests });
  useCommand({ id: 'daodan.details.close', label: 'Chiudi dettaglio', group: 'Viste', keys: 'Escape', icon: <Icon name="close" />, when: detail !== null || asking,
    run: () => (asking ? closeRequests() : close()) });

  // The graph alone in the window: Escape gives the rest back, once nothing else is open.
  const whole = wholeGraph(s);
  useFocusKept(whole);
  useCommand({ id: 'daodan.graph.whole', label: 'Grafo a tutta finestra', group: 'Viste', icon: <Icon name="windowMaximize" />, when: graphShown(s), run: toggleWhole });
  useCommand({ id: 'daodan.graph.back', label: 'Esci dal grafo a tutta finestra', group: 'Viste', keys: 'Escape', icon: <Icon name="windowRestore" />,
    when: whole && detail === null && !asking, run: toggleWhole });

  const groups = s.graph?.nodes.length ?? 0;  // at the foot, and not on the tab: a number that changes would move the tab beside it (R14)
  const state = statusOf(s), c = ctx(s);
  // The row is announced when it changes: the percent, which changes all the time, is not heard from it but from the bars.
  const status = <>
    <Badge variant="secondary" tone={state.tone}>{narrow && state.state === 'Contesto pronto' && state.tone === 'warning' ? 'Con lacune' : state.state}</Badge>
    {state.text && !(narrow && c) && <Text variant="soft">{state.text}</Text>}
    {state.percent !== null && <>
      {!narrow && <Progress aria-label="Passi completati della pipeline" value={state.percent} size="sm" inline />}
      <Text variant="strong" aria-hidden>{state.percent}%</Text>
    </>}
    {requests.length > 0 && <Text srOnly>{waiting}</Text>}
    {c && <><Spacer /><Text data-selectable="">{tight ? slug(c)
      : c.opened_file ? [slug(c), c.commit && short(c.commit), c.opened_file].filter(Boolean).join(' · ')
      : `${slug(c)} · ${c.branch} · ${short(c.commit)} · run ${c.run_id}`}</Text></>}
  </>;
  return <FrameContext value={frame}>
    <AppWindow views={narrow ? BRIEF : PLACES} contentLabel={place.label} view={place.id} onView={screen => { leave(); model.navigate(screen); }} search={field && (() => find(field))}
      tools={<ToolbarButton label={['Richieste', requests.length > 0 && waiting.slice(0, -1), unread > 0 && `${plural(unread, 'notifica', 'notifiche')} da leggere`].filter(Boolean).join('. ')} variant="quiet" keepWord={requests.length > 0} pressed={asking} onClick={toggleRequests}
        icon={<Icon name={requests.length ? 'alert' : 'notifications'} />}>{requests.length ? plural(requests.length, 'richiesta', 'richieste') : unread ? plural(unread, 'notifica', 'notifiche') : 'Richieste'}</ToolbarButton>}
      status={whole ? undefined : status} actions={!whole && s.server && place.actions(s, narrow)}
      footer={graphShown(s) && groups > 0 ? <Key /> : <Text>{[serviceLine(s), groups > 0 && `${plural(groups, 'gruppo', 'gruppi')} nel grafo`].filter(Boolean).join(' · ')}</Text>}
      inspector={<Inspector title={asking ? 'Richieste' : detail?.title ?? 'Dettaglio'} open={asking || detail !== null}
        onOpenChange={open => { if (!open) { if (asking) closeRequests(); else close(); } }} footer={asking ? undefined : detail?.footer}>
        {asking ? <ScreenBoundary key="requests"><RequestsDrawer /></ScreenBoundary> : <Column gap="lg" data-selectable="">
          {/* The one live region: it stays while what the details are of changes, and reads the name alone. */}
          <Cluster wrap={false} align="start" aria-live="polite" aria-atomic="true">
            {detail && <><Mark image={detail.image} icon={detail.icon} /><Column><Heading size="small"><Text pre>{detail.name}</Text></Heading></Column></>}
          </Cluster>
          {detail && <ScreenBoundary key={`${detail.id} ${detail.key ?? ''}`}>{detail.content}</ScreenBoundary>}
        </Column>}
      </Inspector>}>
      <Places current={place.id} screens={SCREENS} prepare={false} />
      <AgainCommand />
      <CommandDialog />
      <ProjectFileCommands />
    </AppWindow>
  </FrameContext>;
}

// The drawer of the requests draws what is said: the other pages have no place for it, and there it floats.
// The fields are Sigrid's soft ones, a light fill with no border: calmer than an outline on every screen (the owner, 2026-12-07).
startApp({ ...DAODAN, keepNotices: true }, document.getElementById('app')!, <FieldDefaults variant="soft"><App /></FieldDefaults>);
