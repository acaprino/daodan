// The analysis: a path of steps, «Repository» and then the steps of the plan, the whole of it in sight, and one step on the screen at a
// time.
import { useEffect, useRef, useState } from 'react';
import { useFocusKept } from '@acaprino/imago';
import { Button, Cell, Cluster, Column, Count, Icon, ScrollArea, Sheet, SheetContent, SheetHeader, SheetTitle } from '@acaprino/sigrid/primitives';
import { Steps } from '@acaprino/sigrid/components';
import { SplitPane } from '@acaprino/sigrid/layout';
import { AgentSteering, useCommand } from '@acaprino/sigrid/assemblies';
import { Loading } from '../src/states.tsx';
import { ScreenPanel } from './frame.tsx';
import { pathRows, REPOSITORY } from './path.ts';
import { againOff, runningAnalysis, steeringElapsed, steeringSteps } from './plan.ts';
import { PlanStepScreen } from './plan-step.tsx';
import { RepositoryScreen } from './repository-screen.tsx';
import { ctx, slug } from './snapshot.ts';
import { focusStep, StepFoot } from './step.tsx';
import { again } from './step-tools.tsx';
import { model, useModel } from './use-model.ts';
import { wholeGraph } from './whole.ts';

// In the window's action bar. The notices sit above the bar, never over the action.
export const analysisActions = () => <StepFoot />;

// Beside the step (vertical), or as a single row above it where the two do not fit side by side (horizontal).
function Path({ orientation = 'vertical' }: { orientation?: 'vertical' | 'horizontal' }) {
  const s = useModel();
  const list = pathRows(s);
  const canRetry = againOff(s) === '';
  return <Steps aria-label="Percorso di analisi" orientation={orientation}
    steps={list.map(({ label, detail, state, meta, progress }) => ({
      label, description: detail || undefined, status: state, meta: meta || undefined, progress,
    }))}
    current={list.findIndex(step => step.id === s.kept.analysisStage)}
    onStepSelect={index => model.selectStage(list[index].id)}
    onStepRetry={canRetry ? () => again() : undefined} />;
}

// Opens in its own Sheet (`sheet-content` primary region) so PromptInput's solid send button does not compete with StepFoot (R3).
function SteeringSheet({ open, onOpenChange }: { open: boolean; onOpenChange: (open: boolean) => void }) {
  const s = useModel();
  const c = ctx(s);
  const steps = steeringSteps(s);
  const queue = s.server?.steering?.queue ?? [];
  const running = runningAnalysis(s);
  const canRetry = againOff(s) === '';
  return <Sheet open={open} onOpenChange={onOpenChange}>
    <SheetContent side="right" width="md" cover>
      <SheetHeader><SheetTitle>Guida analisi</SheetTitle></SheetHeader>
      <ScrollArea aria-label="Guida analisi">
        <Column pad="md">
          <AgentSteering
            title={c ? slug(c) : 'Analisi'}
            agent={s.server?.engine?.engine ?? undefined}
            elapsed={steeringElapsed(s) || undefined}
            steps={steps}
            queue={queue}
            status={running ? 'running' : 'done'}
            onQueue={text => { void model.queueSteering(text); }}
            onInterrupt={(text, id) => { void model.interruptSteering(text, id); }}
            onRemove={id => { void model.removeSteering(id); }}
            onRetry={canRetry ? () => again() : undefined}
            maxLength={2000}
          />
        </Column>
      </ScrollArea>
    </SheetContent>
  </Sheet>;
}

export function AnalysisScreen() {
  const s = useModel();
  const [panes, setPanes] = useState<1 | 2>(2);
  const [steeringOpen, setSteeringOpen] = useState(false);
  const stage = s.kept.analysisStage, last = useRef(stage);
  const hasPlan = (s.server?.run?.plan?.steps.length ?? 0) > 0;
  const queued = s.server?.steering?.queue.length ?? 0;
  useFocusKept(panes);
  useCommand({
    id: 'daodan.analysis.steering', label: 'Guida analisi', group: 'Analisi',
    icon: <Icon name="send" />, when: hasPlan, run: () => setSteeringOpen(open => !open),
  });
  // Another step takes the focus, unless the person is in the bar or in a dialog. Never as the screen opens.
  useEffect(() => {
    if (last.current === stage) return;
    last.current = stage;
    if (!document.activeElement?.closest('header, [role="dialog"]')) focusStep();
  }, [stage]);
  if (!s.server) {
    return <ScreenPanel title="Analisi">
      {!s.serverError && <Column pad="lg"><Loading label="Lettura dello stato del server…" /></Column>}
    </ScreenPanel>;
  }
  const steerButton = hasPlan && <Button variant="outline" size="sm" onClick={() => setSteeringOpen(true)}>
    <Icon name="send" />Guida analisi{queued > 0 && <Count value={queued} label={queued === 1 ? 'nota in coda' : 'note in coda'} />}
  </Button>;
  const path = panes === 1 && <Cell grow><Column gap="sm">
    <Path orientation="horizontal" />
    {steerButton && <Cluster>{steerButton}</Cluster>}
  </Column></Cell>;
  if (wholeGraph(s)) return <PlanStepScreen path={false} />;
  return <>
    <SplitPane start={<Column pad="md" gap="md"><Path />{steerButton && <Cluster>{steerButton}</Cluster>}</Column>}
      startLabel="Percorso" endLabel="Passo attivo" label="Ridimensiona: percorso"
      defaultSize={288} minStart={220} minEnd={494} show="end" storageKey="daodan.split.path" onPanesChange={setPanes}>
      {stage === REPOSITORY ? <RepositoryScreen path={path} /> : <PlanStepScreen path={path} />}
    </SplitPane>
    <SteeringSheet open={steeringOpen} onOpenChange={setSteeringOpen} />
  </>;
}
