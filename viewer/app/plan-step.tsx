// A step of the plan on the screen: how it goes, and its page. Which page is of which step is a table by id; the order and the presence
// of the steps are the plan's. What was done in it is behind «Attività» (`step-tools.tsx`).
import type { ComponentType, ReactNode } from 'react';
import { Badge, Button, Cluster, Column, Icon, Progress, Text } from '@acaprino/sigrid/primitives';
import { Note } from '@acaprino/sigrid/components';
import { plural } from '../src/words.ts';
import { CommandsResult } from './command-list.tsx';
import { useFrame } from './frame.tsx';
import { linksNote, passAlert } from './notices.ts';
import { actionsOf, currentAction, planSteps } from './plan.ts';
import type { StepRow } from './plan.ts';
import { FilesResult, ModulesResult, TechnologiesResult } from './premap-screen.tsx';
import { ctx } from './snapshot.ts';
import { MapNote } from './states.tsx';
import { Step } from './step.tsx';
import { StepActivity, useActivity } from './step-tools.tsx';
import { SynthesisResult } from './synthesis-screen.tsx';
import { model, useModel } from './use-model.ts';

// Why the calls cannot be joined now is in the note's text.
const WHY = 'links-why';
// The buttons are beside the note, not in it: a note whose tone changes is drawn anew, and would take the focus with it.
function Links() {
  const s = useModel();
  const { go } = useFrame();
  const { tone, title, message, running, reason } = linksNote(s);
  return <Column>
    <Note tone={tone} title={title}><Text pre id={WHY} data-selectable="">{message}</Text></Note>
    <Cluster>
      <Button variant="outline" loading={running} disabled={!running && reason !== ''} aria-describedby={WHY} onClick={() => { model.findLinks(); }}>
        <Icon name="play" />Collega le chiamate</Button>
      {reason && <Button variant="ghost" onClick={() => go(model.chooseEngine)}><Icon name="ai" />Scegli il motore</Button>}
    </Cluster>
  </Column>;
}

// The calls: why the pass that refines their graph did not go, the map of the system and the calls between the modules.
function CallsResult() {
  const s = useModel();
  const alert = passAlert(s);
  return ctx(s) && <>
    {alert && <Note tone={alert.tone} title={alert.title}><Text pre data-selectable="">{alert.message}</Text></Note>}
    <MapNote />
    <Links />
  </>;
}

// The page of a step, and whether it fills the room it has. A step with none shows what was done in it.
const PAGE: Record<string, { Page: ComponentType; fill: boolean } | undefined> = {
  list_files: { Page: FilesResult, fill: true }, recognize_stack: { Page: TechnologiesResult, fill: true }, find_modules: { Page: ModulesResult, fill: true },
  link_calls: { Page: CallsResult, fill: false }, run_and_observe: { Page: CommandsResult, fill: false }, assemble_graph: { Page: SynthesisResult, fill: true },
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
