// The content: one panel, with its controls, filters, and the canvas as its body. Controls never move: disabled when inactive (R14).
import { useEffect, useMemo, useRef, useState } from 'react';
import type { ReactNode, RefObject } from 'react';
import { Badge, Button, Column, Icon, Popover, PopoverContent, PopoverTrigger, Progress, Switch, Text } from '@acaprino/sigrid/primitives';
import { Empty, Note, SearchField } from '@acaprino/sigrid/components';
import { Panel, useAppShell } from '@acaprino/sigrid/layout';
import { useMedia } from '@acaprino/sigrid';
import { GraphCanvas, GraphLegend } from '@acaprino/sigrid/graph';
import type { GraphCanvasHandle } from '@acaprino/sigrid/graph';
import { flowEdgeIds } from './flow-steps.ts';
import type { Model, Shown } from './model.ts';
import { levelsTitle, thingName } from './names.ts';
import { CompactToggle, NatureMenu, NatureModeToggle, ProfileSelect } from './nature-controls.tsx';
import { absentLabel } from './natures.ts';
import { tooLarge } from './part.ts';
import { focusIdsFor, toggledGroup } from './projection.ts';
import { KEY } from './lines.ts';
import { graphOf, layoutKeyOf, sceneOf } from './scene.ts';
import type { Drawing, Scene } from './scene.ts';
import { imageOf } from './server.ts';
import { inSight, onceDrawn } from './sight.ts';
import { shownDetails } from './state.ts';
import { NotLaidOut } from './states.tsx';
import { useLayout } from './useLayout.ts';
import { plural } from './words.ts';

const CANVAS = 'Naviga il grafo';

type ExplorerProps = {
  model: Model;
  title: string;
  search: RefObject<HTMLInputElement | null>;
  toShow: Shown | null;
  ready: boolean;
  runs: ReactNode;
  children: ReactNode;
};

export function Explorer({ model, title, search, toShow, ready, runs, children }: ExplorerProps) {
  const { state, dispatch, view, visible, activeFlow, viewLoading } = model;
  const { open } = state;
  const tight = useMedia('(width < 1200px)');
  // Where the sidebar is not full the content is a column, and the ranks go down it.
  // The graph scales the touch controls along with their nodes.
  const touch = useMedia('(pointer: coarse)');
  const direction = useAppShell().sidebar === 'full' ? 'right' : 'down';
  const drawing = useMemo<Drawing>(
    () => ({ nodes: visible.nodes, open: visible.open, edges: visible.edges, direction, flow: activeFlow, natures: view?.natures ?? state.natures, compact: state.compact }),
    [visible, direction, activeFlow, view?.natures, state.natures, state.compact],
  );
  const hasItems = drawing.nodes.length > 0 || drawing.open.length > 0;
  const layoutKey = useMemo(() => layoutKeyOf(drawing), [drawing]);
  const graph = useLayout(drawing, layoutKey, direction === 'down' ? 'DOWN' : 'RIGHT', ready, hasItems, graphOf);
  const scene = useMemo(() => graph.layout && sceneOf(graph.drawing, graph.layout, imageOf), [graph.drawing, graph.layout]);
  const selected = state.selected && scene?.ids.has(state.selected) ? state.selected : null;
  const selectedEdge = state.selectedEdge && scene?.edges.some(edge => edge.id === state.selectedEdge) ? state.selectedEdge : null;
  const activeFlowEdges = useMemo(() => flowEdgeIds(activeFlow), [activeFlow]);

  const canvas = useRef<GraphCanvasHandle>(null);
  const before = useRef(view);
  const pendingToggle = useRef<string | null>(null);
  // A group just opened or closed in place is brought into view once its layout is drawn.
  useEffect(() => {
    const toggled = toggledGroup(before.current, view);
    before.current = view;
    if (toggled !== null) pendingToggle.current = toggled;
  }, [view]);
  // So is the thing a part of the graph is drawn around: another one is another layout.
  useEffect(() => { if (visible.around) pendingToggle.current = visible.around; }, [visible.around]);
  useEffect(() => {
    if (!pendingToggle.current || !graph.drawn || !scene) return;
    const id = pendingToggle.current;
    if (!scene.ids.has(id)) return;
    return onceDrawn(CANVAS, () => {
      pendingToggle.current = null;
      canvas.current?.focus(focusIdsFor(scene.nodes, id));
    });
  }, [graph.drawn, scene]);

  // What was asked for outside the canvas (a sidebar element, finding or flow) is brought into view when out of sight.
  const shown = useRef<Shown | null>(null);
  const drawnFor = (asked: Shown, current: Scene): readonly string[] => ('id' in asked
    ? (state.selected === asked.id ? [asked.id] : [])
    : (state.flow === asked.flow && current.steps ? [...current.steps.keys()] : []));
  useEffect(() => {
    if (!toShow || shown.current === toShow || !graph.drawn || !scene) return;
    if ('flow' in toShow && graph.drawing.flow?.flow !== toShow.flow) return;
    return onceDrawn(CANVAS, () => {
      shown.current = toShow;
      const ids = drawnFor(toShow, scene).filter(id => scene.ids.has(id));
      if (ids.length && !inSight(CANVAS, ids)) canvas.current?.focus(ids);
    });
  }, [toShow, graph.drawn, graph.drawing, scene]);

  const filtered = ready ? visible.filtered : 0;
  const profiles = view?.profiles ?? [];
  const filtersActive = filtered > 0 || state.natures.length > 0 || state.profile !== null;
  const absent = ready ? absentLabel(view?.absent) : null;
  const reset = () => dispatch({ type: 'resetFilters' });
  const info = ready && shownDetails(state) === 'project';
  // One row: the search takes the room left, then what filters, then how the graph is drawn in one popover. On a phone the mode of the
  // natures goes in the popover too, so the canvas starts under two rows and not five.
  const narrow = useMedia('(width < 860px)');
  const [minimap, setMinimap] = useState(true);
  const mode = <NatureModeToggle mode={state.natureMode} disabled={!ready} onMode={mode => dispatch({ type: 'natureMode', mode })} />;
  // Panel sizes its direct SearchField child and wraps it before other controls can cover it.
  const find = <SearchField ref={search} disabled={!ready} aria-label="Cerca per nome" placeholder="Cerca per nome" value={state.filter}
    onValueChange={text => dispatch({ type: 'filter', text })} />;
  const filters = <>
    {!narrow && find}
    <NatureMenu natures={state.natures} disabled={!ready} onToggle={nature => dispatch({ type: 'toggleNature', nature })} />
    {!narrow && mode}
    <ProfileSelect profiles={profiles} profile={state.profile} disabled={!ready}
      onProfile={profile => dispatch({ type: 'profile', profile })} />
    <Popover>
      <PopoverTrigger asChild>
        <Button variant="outline" size="sm" disabled={!ready}><Icon name="sliders" />Vista{state.compact && <Badge variant="secondary">1</Badge>}</Button>
      </PopoverTrigger>
      <PopoverContent align="end">
        <Column gap="md">
          {narrow && mode}
          <CompactToggle compact={state.compact} disabled={!ready} onCompact={compact => dispatch({ type: 'compact', compact })} />
          {!tight && <Switch checked={minimap} onCheckedChange={setMinimap}>Minimappa</Switch>}
        </Column>
      </PopoverContent>
    </Popover>
    <Button variant="ghost" size="sm" disabled={!filtersActive} onClick={reset}><Icon name="clearFilter" />Azzera filtri</Button>
    {tight && runs}
    {narrow && find}
  </>;

  const levels = levelsTitle(view);
  const busy = graph.waiting || viewLoading;
  const inView = busy ? 'Dispongo il grafo…'
    : [plural(visible.nodes.length, 'nodo', 'nodi'), plural(visible.edges.length, 'relazione visibile', 'relazioni visibili'), filtered > 0 && plural(filtered, 'nascosto', 'nascosti'), visible.around && `intorno a ${thingName(view, visible.around)}`].filter(Boolean).join(' · ');

  return <Panel title={title}
    subtitle={ready ? <>{levels && `${levels} · `}<Text role="status">{inView}</Text></> : undefined}
    actions={<>
      {!tight && runs}
      <Button variant={info ? 'secondary' : 'ghost'} size="sm" aria-label="Informazioni sul progetto" aria-pressed={info} disabled={!ready}
        onClick={() => dispatch({ type: info ? 'close' : 'info' })}>{tight ? 'Informazioni' : 'Informazioni sul progetto'}</Button>
    </>}
    tools={filters}>
    <Column fill>
      {children}
      {ready && <Column fill pad="lg" aria-busy={busy || undefined}>
        {state.warning && <Note tone="warning" title={<Text data-selectable="">{state.warning}</Text>} />}
        {absent && <Note tone="info" title={absent} />}
        {!hasItems
          ? <Empty fill title="Nessun elemento visibile." action={filtersActive && <Button variant="outline" size="sm" onClick={reset}>Azzera filtri</Button>} />
          : graph.failure !== null
          ? <NotLaidOut cause={graph.failure} retry={graph.retry} showPart={tooLarge(drawing) && (() => dispatch({ type: 'part', view }))}
              actions={open.length > 0 && <Button variant="ghost" onClick={() => dispatch({ type: 'closeGroups' })}>Chiudi i gruppi aperti</Button>} />
          : !scene
          ? <Progress aria-label="Dispongo il grafo…" valueText="Dispongo il grafo…" value={null} />
          : <>
              <GraphCanvas ref={canvas} aria-label={CANVAS} model="graph" fill colored nodes={scene.nodes} edges={scene.edges} direction={scene.direction}
                layoutKey={scene.layoutKey} selected={selected} selectedEdge={selectedEdge} steps={scene.steps} compact={Boolean(graph.drawing.compact)} minimap={minimap && !tight} minFitZoom={touch ? 0.92 : undefined} movable animated
                onSelect={id => dispatch({ type: 'select', id })}
                onSelectEdge={id => dispatch({ type: 'selectEdge', id, keepFlow: id !== null && state.flow !== null && activeFlowEdges.has(id) })}
                onToggle={id => dispatch({ type: 'toggleGroup', id, view })} />
              <GraphLegend aria-label={KEY} entries={scene.legend} />
            </>}
      </Column>}
    </Column>
  </Panel>;
}
