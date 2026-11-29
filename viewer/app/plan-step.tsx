// A step of the plan on the screen: how it goes, and its page. Which page is of which step is a table by id; the order and the presence
// of the steps are the plan's. What was done in it is behind «Attività» (`step-tools.tsx`).
import type { ComponentType, ReactNode } from 'react';
import { Badge, Button, Column, Progress, Text } from '@acaprino/sigrid/primitives';
import { Note } from '@acaprino/sigrid/components';
import { plural } from '../src/words.ts';
import { CallsResult } from './calls-screen.tsx';
import { CommandsResult } from './command-list.tsx';
import { EntriesResult } from './entries-screen.tsx';
import { useFrame } from './frame.tsx';
import { actionsOf, currentAction, planSteps } from './plan.ts';
import type { StepRow } from './plan.ts';
import { FilesResult, ModulesResult, ReadingResult, TechnologiesResult } from './premap-screen.tsx';
import { Step } from './step.tsx';
import { StepActivity, useActivity } from './step-tools.tsx';
import { SynthesisResult } from './synthesis-screen.tsx';
import { useModel } from './use-model.ts';

// The page of a step, and whether it fills the room it has. A step with none shows what was done in it.
const PAGE: Record<string, { Page: ComponentType; fill: boolean } | undefined> = {
  list_files: { Page: FilesResult, fill: true }, read_code: { Page: ReadingResult, fill: true }, recognize_stack: { Page: TechnologiesResult, fill: true },
  find_modules: { Page: ModulesResult, fill: true }, find_entry_points: { Page: EntriesResult, fill: true }, link_calls: { Page: CallsResult, fill: false }, run_and_observe: { Page: CommandsResult, fill: false }, assemble_graph: { Page: SynthesisResult, fill: true },
};

// How the step goes: why it failed, the action under way, the answer it waits for, and what could not be done.
function Going({ row }: { row: StepRow }) {
  const s = useModel();
  const { ask } = useFrame();
  const { shown, toggle } = useActivity(row.id, row.label);
  const actions = actionsOf(s, row.id), now = currentAction(s);
  const waiting = actions.filter(action => action.waiting), undone = actions.filter(action => action.note !== '' && !action.waiting);
  return <>
    {row.status === 'error' && <Note tone="error" title="Il passo non è riuscito."><Text pre data-selectable="">{row.note}</Text></Note>}
    {now && now.action.step === row.id && <Column>
      <Text variant="strong">{now.action.title}</Text>
      <Progress aria-label="Azione in corso" value={now.total ? Math.round(100 * now.done / now.total) : null} showValue={now.total > 0} />
    </Column>}
    {waiting.length > 0 && <Note tone="warning" announce={false} title="Il passo aspetta la tua risposta."
      actions={<Button variant="outline" size="sm" onClick={ask}>Rispondi</Button>}>
      <Text data-selectable="">{waiting.flatMap(action => action.hosts).join(', ')}</Text></Note>}
    {undone.length > 0 && <Note tone="warning" announce={false} title={`${plural(undone.length, 'azione non conclusa', 'azioni non concluse')}: il risultato è parziale.`}
      items={undone.slice(0, 3).map(action => `${action.title}: ${action.note}`)}
      actions={!shown && undone.length > 3 && <Button variant="outline" size="sm" onClick={() => toggle()}>Vedi tutte</Button>} />}
  </>;
}

export function PlanStepScreen({ path }: { path: ReactNode }) {
  const s = useModel();
  const id = s.kept.analysisStage;
  const row = planSteps(s).find(step => step.id === id);
  if (!row) return null;
  const page = PAGE[id];
  // Keyed by the step: each one opens as it starts, not as the one seen before was left.
  return <Step key={id} stage={id} line={row.what} badge={<Badge variant="secondary" tone={row.tone}>{row.said}</Badge>} fill={page?.fill} path={path}>
    <Going row={row} />
    {page ? <page.Page /> : <StepActivity stage={id} />}
  </Step>;
}
