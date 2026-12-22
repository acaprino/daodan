// The graph of the code: its filters, the canvas with its groups opened in place, and the details of the one chosen in the inspector.
import { memo, useCallback, useEffect, useMemo, useRef } from 'react';
import type { ReactNode } from 'react';
import { useFocusKept } from '@acaprino/sigrid/shell';
import { Badge, Button, Cell, Cluster, Column, Count, DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger, Icon, Popover, PopoverContent, PopoverTrigger, Progress, ScrollArea, Section, Select, Separator, Switch, Text } from '@acaprino/sigrid/primitives';
import { Empty, FormField, ItemList, ItemRow, Note, SearchField } from '@acaprino/sigrid/components';
import { SplitPane } from '@acaprino/sigrid/layout';
import { useMedia } from '@acaprino/sigrid';
import { GraphCanvas, GraphLegend } from '@acaprino/sigrid/graph';
import type { GraphCanvasHandle } from '@acaprino/sigrid/graph';
import { flowEdgeIds, flowEnds } from '../src/flow-steps.ts';
import { FLOW_ICON } from '../src/icons.ts';
import { flowLine } from '../src/names.ts';
import { CompactToggle, NatureMenu, NatureModeToggle, ProfileSelect } from '../src/nature-controls.tsx';
import { absentLabel, toggleNature } from '../src/natures.ts';
import { tooLarge } from '../src/part.ts';
import { focusIdsFor } from '../src/projection.ts';
import type { FlowDetail, FlowSummary } from '../src/projection.ts';
import { inSight, onceDrawn } from '../src/sight.ts';
import { Loading, NotLaidOut } from '../src/states.tsx';
import { useLastFlow } from '../src/useLastFlow.ts';
import { useLayout } from '../src/useLayout.ts';
import { plural } from '../src/words.ts';
import { ExplorerLink } from './explorer-link.tsx';
import { ScreenPanel, useFrame } from './frame.tsx';
import type { Detail } from './frame.tsx';
import { aroundOf, endName, filtersOn, graphEdgeId, isOpenGroup, levelsName, thingById, toggledGroup, visibleGraph } from './graph.ts';
import type { Graph, Visible } from './graph.ts';
import { edgeDetail, edgeOf, flowDetail, flowOf, graphDetail, groupOf } from './group-details.tsx';
import { PROJECT_HISTORY, RECORDS } from './project-screen.tsx';
import { PROVENANCE } from './provenance.tsx';
import { RelationsTable } from './relations-table.tsx';
import { KEY } from '../src/lines.ts';
import { centralNode, graphOf, layoutKeyOf, sceneOf } from './scene.ts';
import { ctx } from './snapshot.ts';
import type { Snapshot } from './snapshot.ts';
import { GraphFailed, NoGroups } from './states.tsx';
import type { Kept } from './storage.ts';
import { model, useModelSlice } from './use-model.ts';
import { ListButton, useNarrow, useTight, WholeButton } from './work.tsx';

const CANVAS = 'Grafo interattivo';

// In the window's action bar of a phone alone: elsewhere the link is in the header, and the bar is the graph's room.
export const graphActions = (s: Snapshot, narrow: boolean): ReactNode => narrow && ctx(s) && <ExplorerLink />;

// The details of the group the graph is read from, when the person has chosen it: as soon as the graph has it, and nothing waits in their
// place for an answer. Who comes to the screen finds the graph alone.
function useWantedGroup() {
  const { show, asking } = useFrame();
  const graph = useModelSlice(s => s.graph), root = useModelSlice(s => s.kept.graphRoot), wanted = useModelSlice(s => s.groupWanted);
  useEffect(() => {
    const n = wanted && !asking ? graph?.nodes.find(item => item.id === root) : undefined;
    if (!n) return;
    show(graphDetail(n));
    model.groupShown();
  }, [graph, root, wanted, asking]);
}

// The details of the flow chosen on another screen, once the list has it.
function useWantedFlow() {
  const { show, asking } = useFrame();
  const flows = useModelSlice(s => s.flows), ref = useModelSlice(s => s.activeFlowRef), wanted = useModelSlice(s => s.flowWanted);
  useEffect(() => {
    const summary = wanted && !asking ? flows.find(item => item.ref === ref) : undefined;
    if (!summary) return;
    show(flowDetail(summary));
    model.flowShown();
  }, [flows, ref, wanted, asking]);
}

// The search takes the focus: what was pressed is disabled or gone.
function useClear() {
  const { field } = useFrame();
  return () => {
    model.clearGraphFilters();
    field?.focus();
  };
}

const DIRECTIONS = [{ value: 'out', label: 'Dipendenze →' }, { value: 'in', label: '← Chiamanti' }, { value: 'both', label: 'Entrambe le direzioni' }];
const DEPTHS = [{ value: '1', label: '1 livello' }, { value: '2', label: '2 livelli' }, { value: 'near', label: 'Una parte del grafo' }, { value: 'all', label: 'Tutto il grafo' }];
const KINDS = [{ value: 'all', label: 'Tutte le relazioni' }, { value: 'calls', label: 'Chiamate' }, { value: 'imports', label: 'Import' }, { value: 'uses', label: 'Utilizzi' }];

const EMPTY_PROFILES: readonly string[] = [];

// They keep their place in every state: without a graph to filter they are disabled (R14).
function Filters({ ready, compactFlows, onPickFlow }: {
  ready: boolean; compactFlows: boolean; onPickFlow: (summary: FlowSummary | null) => void;
}) {
  const kept = useModelSlice(s => s.kept);
  const profiles = useModelSlice(s => s.graph?.profiles ?? EMPTY_PROFILES);
  const flows = useModelSlice(s => s.flows);
  const activeFlowRef = useModelSlice(s => s.activeFlowRef);
  const activeFlowName = activeFlowRef ? flows.find(item => item.ref === activeFlowRef)?.name ?? null : null;
  const { search } = useFrame();
  const clear = useClear();
  const narrow = useMedia('(width < 860px)');  // make room for the search beside the flow menu
  // Panel sizes its direct SearchField child and wraps it before other controls can cover it.
  const find = <SearchField ref={ready ? search : null} disabled={!ready} aria-label="Cerca un gruppo o un file" placeholder="Cerca gruppo o file…" value={kept.graphSearch}
    onValueChange={graphSearch => model.keep({ graphSearch })} />;
  const mode = <NatureModeToggle mode={kept.natureMode} disabled={!ready} onMode={natureMode => model.keep({ natureMode })} />;
  const scoped = Number(kept.graphDirection !== 'both') + Number(kept.graphDepth !== 'all') + Number(kept.graphKind !== 'all');  // how many of the perimeter's choices narrow the graph
  return <>
    {compactFlows && flows.length > 0 && (
      <DropdownMenu>
        <DropdownMenuTrigger asChild>
          <Button variant={activeFlowRef ? 'secondary' : 'ghost'} size="sm" disabled={!ready}>
            <Icon name={FLOW_ICON} />{activeFlowName ?? 'Flussi'}
          </Button>
        </DropdownMenuTrigger>
        <DropdownMenuContent align="start">
          <DropdownMenuItem onSelect={() => onPickFlow(null)}><Icon name="all" />Tutto il grafo</DropdownMenuItem>
          {flows.map(flow => (
            <DropdownMenuItem key={flow.ref} onSelect={() => onPickFlow(flow)}>
              <Icon name={FLOW_ICON} />{flow.name} ({flow.steps})
            </DropdownMenuItem>
          ))}
        </DropdownMenuContent>
      </DropdownMenu>
    )}
    {!narrow && find}
    <NatureMenu natures={kept.natures} disabled={!ready} onToggle={nature => model.keep({ natures: toggleNature(kept.natures, nature) })} />
    {!narrow && mode}
    <ProfileSelect profiles={profiles} profile={kept.graphProfile} disabled={!ready}
      onProfile={graphProfile => model.keep({ graphProfile })} />
    <Popover>
      <PopoverTrigger asChild>
        <Button variant="outline" size="sm" disabled={!ready}><Icon name="sliders" />{narrow ? 'Vista' : 'Perimetro e vista'}{scoped > 0 && <Badge variant="secondary">{scoped}</Badge>}</Button>
      </PopoverTrigger>
      <PopoverContent align="end">
        <Column gap="md">
          <FormField label="Direzione"><Select size="sm" value={kept.graphDirection} options={DIRECTIONS}
            onValueChange={value => model.keep({ graphDirection: value as Kept['graphDirection'] })} /></FormField>
          <FormField label="Profondità" help="Dal gruppo scelto nel grafo."><Select size="sm" value={kept.graphDepth} options={DEPTHS}
            onValueChange={value => model.keep({ graphDepth: value as Kept['graphDepth'] })} /></FormField>
          <FormField label="Relazioni"><Select size="sm" value={kept.graphKind} options={KINDS}
            onValueChange={value => model.keep({ graphKind: value as Kept['graphKind'] })} /></FormField>
          <Separator />
          {narrow && mode}
          <CompactToggle compact={kept.graphCompact} disabled={!ready || kept.graphList} onCompact={graphCompact => model.keep({ graphCompact })} />
          {!narrow && !kept.graphList && <Switch checked={kept.graphMinimap} onCheckedChange={graphMinimap => model.keep({ graphMinimap })}>Minimappa</Switch>}
        </Column>
      </PopoverContent>
    </Popover>
    {narrow  // on a phone the words would push the search off the screen: the icon, with its name for who does not see it
      ? <Button variant="ghost" size="icon-sm" aria-label="Azzera filtri" disabledReason="Nessun filtro attivo." disabled={!ready || !filtersOn(kept)} onClick={clear}><Icon name="clearFilter" /></Button>
      : <Button variant="ghost" size="sm" disabled={!ready || !filtersOn(kept)} onClick={clear}><Icon name="clearFilter" />Azzera filtri</Button>}
    {narrow && find}
  </>;
}

// The details the whole graph has. Under 620 px the header has no room for them beside the title: they go in one menu (Sigrid's
// `mobile.md`, «More than that goes in one menu»), whose button takes the focus back when the details close.
const WHOLE: readonly { detail: Detail; icon: 'history' | 'file' | 'code'; label: string }[] = [
  { detail: PROJECT_HISTORY, icon: 'history', label: 'Cronologia' }, { detail: PROVENANCE, icon: 'file', label: 'Provenienza' },
  { detail: RECORDS, icon: 'code', label: 'Schede' },
];
function GraphActions({ ready }: { ready: boolean }) {
  const { detail: active, show, close, asking } = useFrame();
  const whole = useModelSlice(s => s.kept.graphWhole);
  const narrow = useMedia('(width < 620px)'), menu = useRef<HTMLButtonElement>(null);
  if (!narrow) return <>{WHOLE.map(({ detail, icon, label }) => {
    const shown = active?.id === detail.id && !asking;
    return <Button key={detail.id} variant="ghost" size="sm" disabled={!ready} aria-pressed={shown}
      onClick={() => (shown ? close() : show(detail))}><Icon name={icon} />{label}</Button>;
  })}
    <ListButton disabled={!ready} /><ExplorerLink small disabled={!ready} /><WholeButton disabled={!ready && !whole} /></>;
  return <DropdownMenu>
    <DropdownMenuTrigger asChild><Button ref={menu} variant="ghost" size="sm" disabled={!ready}><Icon name="more" />Altro</Button></DropdownMenuTrigger>
    <DropdownMenuContent align="end">
      {WHOLE.map(({ detail, icon, label }) =>
        <DropdownMenuItem key={detail.id} onSelect={() => show({ ...detail, opener: menu.current })}><Icon name={icon} />{label}</DropdownMenuItem>)}
    </DropdownMenuContent>
  </DropdownMenu>;
}

// What is in view, or that another graph is being read while this one stays.
function InView({ graph, visible }: { graph: Graph; visible: Visible }) {
  const loading = useModelSlice(s => s.graphLoading), levels = levelsName(graph);
  return <>{levels && `${levels} · `}{`${visible.nodes.length} / ${graph.nodes.length} nodi`} · <Text aria-live="polite">{loading ? 'Lettura del grafo…' : plural(visible.edges.length, 'relazione nel grafo', 'relazioni nel grafo')}</Text>{visible.around && ` · intorno a ${endName(graph, visible.around)}`}</>;
}

// Drawn again when the graph, what is in view of it, the active flow, compact face or the choice is another: an event of the run does not touch the canvas.
const Canvas = memo(function Canvas({ graph, visible, flow, compact, minimap, selected, selectedEdge, onSelect, onSelectEdge }: {
  graph: Graph; visible: Visible; flow: FlowDetail | null; compact: boolean; minimap: boolean; selected: string | null; selectedEdge: string | null;
  onSelect: (id: string | null) => void; onSelectEdge: (id: string | null) => void;
}) {
  const narrow = useNarrow();  // a phone has no foot for the key
  // The graph scales the touch controls along with their nodes.
  const touch = useMedia('(pointer: coarse)');
  const direction = useMedia('(width < 850px)') ? 'down' : 'right';
  const drawing = useMemo(() => ({ ...visible, natures: graph.natures, flow, compact }), [visible, graph.natures, flow, compact]);
  const key = useMemo(() => `${direction}|${layoutKeyOf(drawing)}`, [direction, drawing]);
  const laid = useLayout(drawing, key, direction === 'down' ? 'DOWN' : 'RIGHT', true, drawing.nodes.length > 0 || drawing.open.length > 0, graphOf);
  const scene = useMemo(() => laid.layout && sceneOf(laid.drawing, model.markUrl, laid.layout), [laid.drawing, laid.layout]);
  const canvas = useRef<GraphCanvasHandle>(null), before = useRef(graph), pending = useRef<string | null>(null);
  // Keep the requested relation or group in sight. For an overview that does not fit, start in the middle.
  const from = useModelSlice(s => s.kept.graphDepth === 'all' ? null : s.kept.graphRoot), root = visible.around ?? from;
  const started = useRef(false);
  useEffect(() => {
    if (!laid.drawn || !scene || started.current) return;
    return onceDrawn(CANVAS, () => {
      started.current = true;
      const edge = selectedEdge && scene.edges.find(item => item.id === selectedEdge);
      if (edge) canvas.current?.focus([edge.from, edge.to]);
      else if (!flow && !inSight(CANVAS, scene.nodes.map(n => n.id))) {
        const anchor = selected ?? (root && visible.nodes.some(n => n.id === root) ? root : centralNode(scene.nodes));
        if (anchor) canvas.current?.focus([anchor]);
      } else if (!flow) canvas.current?.fit();
    });
  }, [laid.drawn, scene, root, flow, visible, selected, selectedEdge]);
  // A group just opened or closed is brought into the view once ELK finishes its layout.
  useEffect(() => {
    const toggled = toggledGroup(before.current, graph);
    before.current = graph;
    if (toggled !== null) pending.current = toggled;
  }, [graph]);
  // So is the thing a part of the graph is drawn around: another one is another layout. The first view has its own place.
  useEffect(() => { if (visible.around && started.current) pending.current = visible.around; }, [visible.around]);
  useEffect(() => {
    if (!pending.current || !laid.drawn || !scene) return;
    const id = pending.current;
    return onceDrawn(CANVAS, () => {
      pending.current = null;
      canvas.current?.focus(focusIdsFor(scene.nodes, id));
    });
  }, [laid.drawn, scene]);
  if (laid.failure !== null) {
    const edge = visible.edges.find((item, index) => graphEdgeId(item, index) === selectedEdge);  // the relation in the details stays in the part
    return <Column pad="lg"><NotLaidOut cause={laid.failure} retry={laid.retry}
      showPart={tooLarge(visible) && (() => model.keep({ graphDepth: 'near', ...(edge && { graphAround: [edge.source, edge.target] }) }))} /></Column>;
  }
  if (!scene) {
    return <Column fill pad="lg" aria-busy="true"><Progress aria-label="Dispongo il grafo…" valueText="Dispongo il grafo…" value={null} /></Column>;
  }
  const activeEdge = selectedEdge && scene.edges.some(edge => edge.id === selectedEdge) ? selectedEdge : null;
  return <Column fill aria-busy={laid.waiting || undefined}>
    <GraphCanvas ref={canvas} aria-label={CANVAS} model="graph" fill colored movable animated nodes={scene.nodes} edges={scene.edges} direction={direction}
      layoutKey={`${direction}|${scene.key}`} selected={selected} selectedEdge={activeEdge} steps={scene.steps} compact={Boolean(laid.drawing.compact)} minimap={minimap && !narrow} minFitZoom={touch ? 0.92 : undefined}
      onSelect={onSelect} onSelectEdge={onSelectEdge} onToggle={model.toggleGroup} />
    {narrow && <GraphLegend aria-label={KEY} entries={scene.legend} />}
  </Column>;
});

function FlowsPane({ flows, activeRef, onPick }: {
  flows: readonly FlowSummary[]; activeRef: string | null; onPick: (summary: FlowSummary | null) => void;
}) {
  return <ScrollArea aria-label="Flussi">
    <Column gap="sm" pad="sm">
      <Section title="Flussi" level={3} icon={<Icon name={FLOW_ICON} />} gap="xs">
        <ItemList aria-label="Flussi">
          <ItemRow title="Tutto il grafo" leading={<Icon name="all" />} current={activeRef === null} onClick={() => onPick(null)} />
          {flows.map(flow => {
              return <ItemRow key={flow.ref} title={flow.name} description={flowLine(flow)}
              leading={<Icon name={FLOW_ICON} />}
              end={<Count value={flow.steps} label={flow.steps === 1 ? 'passo' : 'passi'} reserve />}
              current={flow.ref === activeRef}
              onClick={() => onPick(flow)} />;
          })}
        </ItemList>
      </Section>
    </Column>
  </ScrollArea>;
}

function Drawing({ graph, visible }: { graph: Graph; visible: Visible }) {
  const { detail, show, close, hush } = useFrame();
  const flows = useModelSlice(s => s.flows);
  const activeFlowRef = useModelSlice(s => s.activeFlowRef);
  const activeFlow = useModelSlice(s => s.activeFlow);
  const flowEdge = useModelSlice(s => s.flowEdge);
  const compact = useModelSlice(s => s.kept.graphCompact), minimap = useModelSlice(s => s.kept.graphMinimap);
  const flow = activeFlow && activeFlow.flow === activeFlowRef ? activeFlow : null;
  const flowEdges = useMemo(() => flowEdgeIds(flow), [flow]);
  const shown = groupOf(detail);
  const chosenEdge = edgeOf(detail);
  const activeEdge = flow && flowEdge ? flowEdge
    : chosenEdge && visible.edges.some((edge, index) => graphEdgeId(edge, index) === chosenEdge) ? chosenEdge : null;
  const choose = useCallback((id: string | null) => {
    const thing = id === null ? undefined : thingById(graph, id);
    if (!thing) { if (shown !== null) close(); return; }
    hush();
    model.selectFlowEdge(null);
    if (isOpenGroup(thing)) { model.keep({ graphAround: aroundOf(thing.id) }); show(graphDetail(thing)); }  // the graph is read from a node, never from an open group
    else model.selectNode(thing.id);
  }, [graph, shown, show, close, hush]);
  const chooseEdge = useCallback((id: string | null) => {
    if (id === null) {
      if (flowEdge !== null) model.selectFlowEdge(null);
      if (chosenEdge !== null) close();
      return;
    }
    if (flow && flowEdges.has(id)) {
      const summary = flows.find(item => item.ref === flow.flow);
      hush();
      model.selectFlowEdge(id);
      if (summary) show(flowDetail(summary));
      return;
    }
    const next = edgeDetail(graph, id);
    if (!next) { if (chosenEdge !== null) close(); return; }
    hush();
    model.selectFlowEdge(null);
    show(next);
  }, [graph, flow, flowEdges, flows, flowEdge, chosenEdge, show, close, hush]);
  return <Canvas graph={graph} visible={visible} flow={flow} compact={compact} minimap={minimap} selected={shown} selectedEdge={activeEdge} onSelect={choose} onSelectEdge={chooseEdge} />;
}

const NOWHERE: string[] = [];
// What is in view of the graph with the filters. Where the whole graph is, a choice alone does not lay it out again: only the depth is
// counted from the group chosen.
export function useVisible(graph: Graph | null): Visible | null {
  const { graphSearch, graphRoot, graphDirection, graphDepth, graphAround, graphKind } = useModelSlice(s => s.kept);
  const project = useModelSlice(s => s.project);
  const root = graphDepth === '1' || graphDepth === '2' ? graphRoot : '', around = graphDepth === 'near' ? graphAround : NOWHERE;
  const searchProject = graphSearch.trim() ? project : null;
  const flow = useLastFlow(useModelSlice(s => s.activeFlow?.flow === s.activeFlowRef ? s.activeFlow : null), useModelSlice(s => s.activeFlowRef));
  const followed = graphDepth === 'near' ? flow : null;
  return useMemo(() => graph && visibleGraph(graph, { graphSearch, graphRoot: root, graphDirection, graphDepth, graphAround: around, graphKind }, searchProject, flowEnds(followed)),
    [graph, graphSearch, root, graphDirection, graphDepth, around, graphKind, searchProject, followed]);
}

export function GraphScreen() {
  const { detail, show, close, hush, go } = useFrame();
  const clear = useClear();
  const tight = useTight();
  const graph = useModelSlice(s => s.graph), error = useModelSlice(s => s.graphError), loading = useModelSlice(s => s.graphLoading);
  const flows = useModelSlice(s => s.flows), activeFlowRef = useModelSlice(s => s.activeFlowRef);
  const read = useModelSlice(s => s.server !== null), context = useModelSlice(ctx), serverError = useModelSlice(s => s.serverError);
  const kept = useModelSlice(s => s.kept);
  const visible = useVisible(graph), list = kept.graphList;
  useWantedGroup();
  useWantedFlow();
  useFocusKept(list);
  useFocusKept(error, graph === null, visible?.nodes.length === 0);  // the canvas goes, with the focus that was in it
  const ready = graph !== null && visible !== null && error === '';
  const absent = ready ? absentLabel(graph.absent) : null;
  const hasVisible = Boolean(visible && (visible.nodes.length > 0 || (graph && graph.open.length > 0)));
  const showFlowsPane = ready && !list && flows.length > 0 && !tight && !kept.graphWhole;
  const pickFlow = useCallback((summary: FlowSummary | null) => {
    if (summary === null) {
      model.selectFlow(null);
      if (flowOf(detail) !== null) close();
      return;
    }
    hush();
    model.selectFlow(summary.ref);
    show(flowDetail(summary));
  }, [detail, show, close, hush]);
  const graphContent = hasVisible
    ? <Drawing graph={graph!} visible={visible!} />
    : <Empty fill title="Nessun gruppo trovato" description="Cambia ricerca o amplia il perimetro del grafo."
        action={<Button variant="outline" size="sm" onClick={clear}>Azzera filtri</Button>} />;
  return <ScreenPanel title="Grafo del codice" tools={<Filters ready={ready} compactFlows={!showFlowsPane} onPickFlow={pickFlow} />}
    subtitle={ready && <InView graph={graph} visible={visible} />}
    actions={<GraphActions ready={graph !== null} />}>
    {!read ? !serverError && <Column pad="lg"><Loading label="Lettura dello stato del server…" /></Column>
      : !context ? <Empty fill title="Nessun grafo" description="Seleziona una repository oppure apri un file .daodan."
          action={<Cluster>
            <Button variant="outline" size="sm" onClick={() => model.openProjectDialog('open')}>Apri un file .daodan</Button>
            <Button variant="ghost" size="sm" onClick={() => go(() => model.selectStage('repository'))}>Vai al repository</Button>
          </Cluster>} />
      : <Column fill gap="xs" aria-busy={loading || undefined}>
          {absent && <Column pad="lg"><Note tone="info" title={absent} /></Column>}
          {error ? <Column pad="lg"><GraphFailed /></Column>
            : !graph || !visible ? <Column pad="lg"><Loading label="Lettura del grafo…" /></Column>
            : !graph.nodes.length && !filtersOn(kept) ? <NoGroups fill />
            : list ? <RelationsTable graph={graph} edges={visible.edges} />
            : showFlowsPane ? (
                <Cell grow>
                  <SplitPane start={<FlowsPane flows={flows} activeRef={activeFlowRef} onPick={pickFlow} />}
                    startLabel="Flussi" endLabel="Grafo" label="Ridimensiona: flussi"
                    defaultSize={280} minStart={180} minEnd={280} show="end" storageKey="daodan.split.graph.flows">
                    <Column fill>{graphContent}</Column>
                  </SplitPane>
                </Cell>
              )
            : graphContent}
        </Column>}
  </ScreenPanel>;
}
