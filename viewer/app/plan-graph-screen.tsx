// The live preview and progress graph of the analysis plan inside `Analisi`: every step, active adapter, `needs` dependency,
// upstream block and declared gap, drawn with Sigrid's `GraphCanvas`.
import { useCallback, useEffect, useMemo } from 'react';
import type { ReactNode } from 'react';
import { useMedia } from '@acaprino/sigrid';
import { Button, Cluster, Column, Icon, Text } from '@acaprino/sigrid/primitives';
import { DescriptionList, Empty } from '@acaprino/sigrid/components';
import { GraphCanvas, GraphLegend } from '@acaprino/sigrid/graph';
import { ScreenPanel, useFrame } from './frame.tsx';
import type { Detail } from './frame.tsx';
import { pathRows, REPOSITORY } from './path.ts';
import { planCount, planPhase } from './plan.ts';
import { planGraphOf } from './plan-graph.ts';
import type { PlanGraph, PlanNodeMeta } from './plan-graph.ts';
import { StepTools, useAdvice } from './step-tools.tsx';
import { model, useModel, useModelSlice } from './use-model.ts';
import { useNarrow } from './work.tsx';

const DETAIL_ID = 'plan.graph.node';

function usePlanGraph(): PlanGraph | null {
  const plan = useModelSlice(s => s.server?.run?.plan ?? null);
  const progress = useModelSlice(s => s.server?.run?.progress ?? null);
  return useMemo(() => (plan ? planGraphOf({ server: { run: { plan, progress } } }) : null), [plan, progress]);
}

function labelOf(graph: PlanGraph, id: string): string {
  return graph.nodes.find(node => node.id === id)?.label ?? id;
}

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
  if (info.kind === 'step') {
    return <Column gap="md" data-selectable="">
      <DescriptionList aria-label="Fatti del passo" items={[
        { name: 'Stato', value: info.row.brief },
        info.row.time ? { name: 'Durata', value: info.row.time } : null,
        { name: 'Esecuzione', value: info.step.executes === 'container' ? 'Nel container' : 'Sull’host, senza eseguire codice' },
        { name: 'Passo', value: info.stepId, code: true },
      ]} />
      {info.row.what && <Text as="p" variant="soft">{info.row.what}</Text>}
      {info.row.why && <Text as="p" pre>{info.row.why}</Text>}
    </Column>;
  }
  const { row, needs, blockedBy } = info;
  return <Column gap="md" data-selectable="">
    <DescriptionList aria-label="Fatti dell’azione" items={[
      { name: 'Stato', value: row.state },
      row.detail ? { name: 'Strumento', value: row.detail } : null,
      ...row.facts.map((fact, index) => ({ name: ['Codice del progetto', 'Dove', 'Rete'][index], value: fact })),
      needs.length ? { name: 'Dipende da', value: needs.map(needId => labelOf(graph, needId)).join(', ') } : null,
      blockedBy.length ? { name: 'Bloccato da', value: blockedBy.map(needId => labelOf(graph, needId)).join(', ') } : null,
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

export function PlanGraphScreen({ path }: { path?: ReactNode }) {
  const s = useModel();
  const graph = usePlanGraph();
  const { detail, show, close, ask } = useFrame();
  const narrow = useNarrow();
  const touch = useMedia('(pointer: coarse)');
  const direction = useMedia('(width < 850px)') ? 'down' : 'right';
  const stage = s.kept.analysisStage;
  const stageName = pathRows(s).find(row => row.id === stage)?.label ?? stage;
  const advice = useAdvice(stage);
  useEffect(() => close, []);  // details belong to the plan graph view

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
  return <ScreenPanel title="Grafo del piano" subtitle={!narrow && summary} tools={path}
    actions={<StepTools stage={stage} name={stageName} advice={advice} />}>
    <Column id="step" role="group" aria-label="Grafo del piano" tabIndex={-1} fill>
      {!graph || !graph.nodes.length ? <Empty fill title="Nessun piano disponibile" description="Seleziona una repository per vedere il grafo del piano e il suo avanzamento."
        action={<Button variant="outline" size="sm" onClick={() => model.selectStage(REPOSITORY)}>Vai al repository</Button>} />
        : <>
          {narrow && summary && <Cluster pad="xs"><Text variant="soft">{summary}</Text></Cluster>}
          <GraphCanvas aria-label="Grafo del piano di analisi" model="graph" fill search animated minFitZoom={touch ? 0.92 : undefined}
            nodes={graph.nodes} edges={graph.edges} direction={direction} layoutKey={`${direction}|${graph.layoutKey}`}
            selected={selected} onSelect={choose} onOpen={openStep} onAction={triggerAction} />
          {graph.legend.length > 0 && <Cluster pad="xs"><GraphLegend aria-label="Tipi di collegamento" entries={graph.legend} /></Cluster>}
        </>}
    </Column>
  </ScreenPanel>;
}
