// The analysis: a path of steps, «Repository» and then the steps of the plan, the whole of it in sight, and one step on the screen at a
// time.
import { useEffect, useRef, useState } from 'react';
import { useFocusKept } from '@acaprino/sigrid/shell';
import { Cell, Column, ScrollArea } from '@acaprino/sigrid/primitives';
import { Steps } from '@acaprino/sigrid/components';
import { SplitPane } from '@acaprino/sigrid/layout';
import { Fold } from '../src/listed.tsx';
import { Loading } from '../src/states.tsx';
import { ScreenPanel } from './frame.tsx';
import { pathRows, REPOSITORY } from './path.ts';
import { PlanGraphScreen } from './plan-graph-screen.tsx';
import { PlanStepScreen } from './plan-step.tsx';
import { RepositoryScreen } from './repository-screen.tsx';
import type { Snapshot } from './snapshot.ts';
import { focusStep, StepFoot } from './step.tsx';
import { model, useModel } from './use-model.ts';
import { wholeGraph } from './whole.ts';

// In the window's action bar. The notices sit above the bar, never over the action.
export const analysisActions = (s: Snapshot) => s.planGraph ? null : <StepFoot />;

// The same reachable list beside the step or inside the compact disclosure.
function Path() {
  const s = useModel();
  const list = pathRows(s);
  return <Steps aria-label="Percorso di analisi" orientation="vertical"
    steps={list.map(({ label, detail, state, meta, progress }) => ({
      label, description: detail || undefined, status: state, meta: meta || undefined, progress,
    }))}
    current={s.planGraph ? -1 : list.findIndex(step => step.id === s.kept.analysisStage)}
    onStepSelect={index => model.selectStage(list[index].id)} />;
}

export function AnalysisScreen() {
  const s = useModel();
  const [panes, setPanes] = useState<1 | 2>(2);
  const stage = s.kept.analysisStage, view = `${stage}:${s.planGraph}`, last = useRef(view);
  useFocusKept(panes, s.planGraph);
  // Another step or the plan graph takes the focus, unless the person is in the bar or in a dialog. Never as the screen opens.
  useEffect(() => {
    if (last.current === view) return;
    last.current = view;
    if (!document.activeElement?.closest('header, [role="dialog"]')) focusStep();
  }, [view]);
  if (!s.server) {
    return <ScreenPanel title="Analisi">
      {!s.serverError && <Column pad="lg"><Loading label="Lettura dello stato del server…" /></Column>}
    </ScreenPanel>;
  }
  const rows = pathRows(s);
  if (rows.length === 1 && stage === REPOSITORY && !s.planGraph) return <RepositoryScreen path={null} />;
  const at = rows.findIndex(row => row.id === stage);
  const path = panes === 1 && rows.length > 1 && <Cell grow><Fold key={view} label="Percorso di analisi" summary={at > 0 ? `Passo ${at} di ${rows.length - 1}` : 'Scelta della repository'}>
    <ScrollArea bounded aria-label="Passi dell’analisi" pad="sm"><Path /></ScrollArea>
  </Fold></Cell>;
  if (!s.planGraph && wholeGraph(s)) return <PlanStepScreen path={false} />;
  return <SplitPane start={<Column pad="md" gap="md"><Path /></Column>}
      startLabel="Percorso" endLabel="Passo attivo" label="Ridimensiona: percorso"
      defaultSize={288} minStart={220} minEnd={494} show="end" storageKey="daodan.split.path" onPanesChange={setPanes}>
    {s.planGraph ? <PlanGraphScreen path={path} /> : stage === REPOSITORY ? <RepositoryScreen path={path} /> : <PlanStepScreen path={path} />}
  </SplitPane>;
}
