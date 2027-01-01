// The live preview and progress graph of the analysis plan inside `Analisi`: every step, active adapter, what each one reads,
// upstream block and declared gap, laid out by ELK and drawn with Sigrid's `GraphCanvas`. Its other view, «Tempi», reads the same plan
// by its time with Sigrid's `RunTimeline`: where the analysis is, what is left and which steps and tools the time went to.
import { useCallback, useEffect, useMemo, useState } from 'react';
import type { ReactNode } from 'react';
import { useMedia } from '@acaprino/sigrid';
import { Button, Cluster, Column, Icon, Progress, Text, ToggleGroup, ToggleGroupItem } from '@acaprino/sigrid/primitives';
import { DescriptionList, Empty } from '@acaprino/sigrid/components';
import { RunTimeline } from '@acaprino/sigrid/assemblies';
import { GraphCanvas, GraphLegend } from '@acaprino/sigrid/graph';
import { useLayout } from '../src/useLayout.ts';
import { ScreenPanel, useFrame } from './frame.tsx';
import type { Detail } from './frame.tsx';
import { pathRows, REPOSITORY } from './path.ts';
import { planCount, planPhase } from './plan.ts';
import { layoutGraphOf, placedIn, planGraphOf, upstreamOf } from './plan-graph.ts';
import type { PlanGraph, PlanNodeMeta } from './plan-graph.ts';
import { planTimesOf } from './plan-times.ts';
import { StepTools, useAdvice } from './step-tools.tsx';
import { model, useModel, useModelSlice } from './use-model.ts';
import { useNarrow } from './work.tsx';

const DETAIL_ID = 'plan.graph.node';

function usePlanGraph(): PlanGraph | null {
  const plan = useModelSlice(s => s.server?.run?.plan ?? null);
  const progress = useModelSlice(s => s.server?.run?.progress ?? null);
  return useMemo(() => (plan ? planGraphOf({ server: { run: { plan, progress } } }) : null), [plan, progress]);
}

const namesOf = (graph: PlanGraph, ids: readonly string[]) =>
  ids.map(id => graph.nodes.find(node => node.id === id)?.label ?? id).join(' · ');

function NodeDetailBody({ id }: { id: string }) {
  const graph = usePlanGraph();
  const info = graph?.meta.get(id);
  if (!graph || !info) return <Text as="p" variant="muted">Nodo non più presente nel piano corrente.</Text>;
  if (info.kind === 'gap') {
    return <Column gap="md" data-selectable="">
      <DescriptionList aria-label="Dettagli della lacuna" items={[
        { name: 'Tipo', value: info.gap.kind, code: true },
        info.gap.language ? { name: 'Linguaggio', value: info.gap.language } : null,
      ]} />
      <Text as="p" pre>{info.gap.detail}</Text>
    </Column>;
  }
  const { needs, blockedBy } = upstreamOf(graph, id);
  const upstream = [
    needs.length ? { name: 'Dipende da', value: namesOf(graph, needs) } : null,
    blockedBy.length ? { name: 'Bloccato da', value: namesOf(graph, blockedBy) } : null,
  ];
  if (info.kind === 'step') {
    return <Column gap="md" data-selectable="">
      <DescriptionList aria-label="Fatti del passo" items={[
        { name: 'Stato', value: info.row.brief },
        info.row.time ? { name: 'Durata', value: info.row.time } : null,
        ...upstream,
        { name: 'Esecuzione', value: info.step.executes === 'container' ? 'Nel container' : 'Sull’host, senza eseguire codice' },
        { name: 'Passo', value: info.stepId, code: true },
      ]} />
      {info.row.what && <Text as="p" variant="soft">{info.row.what}</Text>}
      {info.row.why && <Text as="p" pre>{info.row.why}</Text>}
    </Column>;
  }
  const { row } = info;
  return <Column gap="md" data-selectable="">
    <DescriptionList aria-label="Fatti dell’azione" items={[
      { name: 'Stato', value: row.state },
      row.detail ? { name: 'Strumento', value: row.detail } : null,
      ...row.facts.map((fact, index) => ({ name: ['Codice del progetto', 'Dove', 'Rete'][index], value: fact })),
      ...upstream,
      row.command ? { name: 'Comando', value: row.command } : null,
      { name: 'Azione', value: row.id, code: true },
    ]} />
    {row.note && <Text as="p" pre>{row.note}</Text>}
  </Column>;
}

function NodeDetailFooter({ id }: { id: string }) {
  const graph = usePlanGraph();
  const { ask, close } = useFrame();
  const info = graph?.meta.get(id);
  if (!info) return null;
  const openStep = () => { close(); model.selectStage(info.stepId); };
  const extra = info.kind === 'action' && (info.row.waiting
    ? <Button variant="outline" size="sm" onClick={ask}>Rispondi</Button>
    : info.row.commandAt
      ? <Button variant="outline" size="sm" onClick={() => model.showCommand(info.row.commandAt!.kind, info.row.commandAt!.root)}>
          <Icon name="terminal" />Comando</Button>
      : null);
  return <Cluster>
    <Button variant="outline" size="sm" onClick={openStep}><Icon name="forward" />Apri passo</Button>
    {extra}
  </Cluster>;
}

function nodeDetail(id: string, info: PlanNodeMeta): Detail {
  if (info.kind === 'gap') {
    return {
      id: DETAIL_ID, key: id, title: 'Lacuna del piano', icon: 'alert', name: info.title,
      content: <NodeDetailBody id={id} />, footer: <NodeDetailFooter id={id} />,
    };
  }
  if (info.kind === 'step') {
    return {
      id: DETAIL_ID, key: id, title: 'Passo', icon: 'layers', name: info.row.label,
      content: <NodeDetailBody id={id} />, footer: <NodeDetailFooter id={id} />,
    };
  }
  return {
    id: DETAIL_ID, key: id, title: 'Azione', icon: 'info', name: info.row.title,
    content: <NodeDetailBody id={id} />, footer: <NodeDetailFooter id={id} />,
  };
}

// Each line goes its own way around the nodes, where ELK puts it. Where ELK fails, the canvas lays the graph out by itself.
function PlanCanvas({ graph, selected, onSelect, onOpen, onAction }: {
  graph: PlanGraph; selected: string | null; onSelect: (id: string | null) => void; onOpen: (id: string) => void; onAction: (id: string) => void;
}) {
  const touch = useMedia('(pointer: coarse)');
  const direction = useMedia('(width < 850px)') ? 'down' : 'right';
  const laid = useLayout(graph, `${direction}|${graph.layoutKey}`, direction === 'down' ? 'DOWN' : 'RIGHT', true, true, layoutGraphOf, false);
  const drawn = useMemo(() => (laid.failure !== null ? graph : laid.layout && placedIn(laid.drawing, laid.layout)),
    [graph, laid.failure, laid.drawing, laid.layout]);
  if (!drawn) {
    return <Column fill pad="lg" aria-busy="true"><Progress aria-label="Dispongo il grafo…" valueText="Dispongo il grafo…" value={null} /></Column>;
  }
  return <GraphCanvas aria-label="Grafo del piano di analisi" model="graph" fill search animated minFitZoom={touch ? 0.92 : undefined}
    nodes={drawn.nodes} edges={drawn.edges} direction={direction} layoutKey={`${direction}|${drawn.layoutKey}`}
    selected={selected} onSelect={onSelect} onOpen={onOpen} onAction={onAction} />;
}

// The plan on a time scale. The steps the journal gives no time to are named under it, so their absence is not read as a step left out.
function PlanTimes() {
  const plan = useModelSlice(s => s.server?.run?.plan ?? null);
  const times = useMemo(() => (plan ? planTimesOf({ server: { run: { plan, progress: null } } }) : null), [plan]);
  const steps = useMemo(() => (times?.steps ?? []).map(({ icon, ...step }) => ({ ...step, icon: <Icon name={icon} /> })), [times]);
  if (!times) return null;
  return <Column pad="lg" gap="md">
    <RunTimeline title="Analisi" steps={steps} startedAt={times.startedAt} />
    {times.untimed.length > 0 && <Text as="p" variant="muted">
      {times.untimed.join(' e ')}: il registro dell’analisi non ne ha gli orari, quindi non sono su questa scala.
    </Text>}
  </Column>;
}

type View = 'graph' | 'times';

export function PlanGraphScreen({ path }: { path?: ReactNode }) {
  const s = useModel();
  const graph = usePlanGraph();
  const { detail, show, close, ask } = useFrame();
  const narrow = useNarrow();
  const stage = s.kept.analysisStage;
  const stageName = pathRows(s).find(row => row.id === stage)?.label ?? stage;
  const advice = useAdvice(stage);
  const [view, setView] = useState<View>('graph');
  useEffect(() => close, [view]);  // details belong to the plan graph view

  const selected = detail?.id === DETAIL_ID ? detail.key ?? null : null;
  const choose = useCallback((id: string | null) => {
    const info = id === null ? undefined : graph?.meta.get(id);
    if (info && id !== null) show(nodeDetail(id, info));
    else if (selected !== null) close();
  }, [graph, selected, show, close]);

  const openStep = useCallback((id: string) => {
    const info = graph?.meta.get(id);
    if (!info) return;
    close();
    model.selectStage(info.stepId);
  }, [graph, close]);

  const triggerAction = useCallback((id: string) => {
    const info = graph?.meta.get(id);
    if (info?.kind !== 'action') return;
    if (info.row.waiting) ask();
    else if (info.row.commandAt) model.showCommand(info.row.commandAt.kind, info.row.commandAt.root);
  }, [graph, ask]);

  const summary = graph ? `${planCount(s)} · ${planPhase(s)}` : '';
  const views = graph && graph.nodes.length > 0 && <ToggleGroup aria-label="Che cosa mostra" value={view} onValueChange={setView}>
    <ToggleGroupItem value="graph">Grafo</ToggleGroupItem>
    <ToggleGroupItem value="times">Tempi</ToggleGroupItem>
  </ToggleGroup>;
  const title = view === 'times' ? 'Tempi del piano' : 'Grafo del piano';
  return <ScreenPanel title={title} subtitle={!narrow && summary} tools={path}
    actions={<>{!narrow && views}<StepTools stage={stage} name={stageName} advice={advice} /></>}>
    <Column id="step" role="group" aria-label={title} tabIndex={-1} fill={view === 'graph'}>
      {!graph || !graph.nodes.length ? <Empty fill title="Nessun piano disponibile" description="Seleziona una repository per vedere il grafo del piano e il suo avanzamento."
        action={<Button variant="outline" size="sm" onClick={() => model.selectStage(REPOSITORY)}>Vai al repository</Button>} />
        : <>
          {narrow && <Cluster pad="xs">{views}{summary && <Text variant="soft">{summary}</Text>}</Cluster>}
          {view === 'times' ? <PlanTimes /> : <>
            <PlanCanvas graph={graph} selected={selected} onSelect={choose} onOpen={openStep} onAction={triggerAction} />
            {graph.legend.length > 0 && <Cluster pad="xs"><GraphLegend aria-label="Tipi di collegamento" entries={graph.legend} /></Cluster>}
          </>}
        </>}
    </Column>
  </ScreenPanel>;
}
