// What the header of every step has: what was done in the step, in the details, and the whole analysis again.
import { useRef } from 'react';
import { useFocusKept } from '@acaprino/imago';
import { Badge, Button, Column, DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger, Icon, Section, Text } from '@acaprino/sigrid/primitives';
import { DescriptionList, ItemList, ItemRow } from '@acaprino/sigrid/components';
import { useCommand } from '@acaprino/sigrid/assemblies';
import { Activity } from './activity.tsx';
import { useFrame } from './frame.tsx';
import type { Detail } from './frame.tsx';
import { REPOSITORY } from './path.ts';
import { actionsOf, againOff } from './plan.ts';
import type { ActionRow } from './plan.ts';
import { ctx } from './snapshot.ts';
import type { Stage } from './storage.ts';
import { model, useModel, useModelSlice } from './use-model.ts';
import { useNarrow } from './work.tsx';

// The facts of an action, in the details.
function ActionFacts({ row }: { row: ActionRow }) {
  return <Column gap="md" data-selectable="">
    <DescriptionList aria-label="Fatti dell’azione" items={[
      { name: 'Stato', value: row.state },
      row.detail ? { name: 'Strumento', value: row.detail } : null,
      ...row.facts.map((fact, index) => ({ name: ['Codice del progetto', 'Dove', 'Rete'][index], value: fact })),
      row.command ? { name: 'Comando', value: row.command } : null,
      { name: 'Azione', value: row.id, code: true },
    ]} />
    {row.note && <Text as="p" pre>{row.note}</Text>}
  </Column>;
}

export const actionDetail = (row: ActionRow): Detail => ({ id: 'plan.action', key: row.id, title: 'Azione', icon: 'info', name: row.title, content: <ActionFacts row={row} /> });

// The one control of an action: the answer it waits for on its hosts, else the window of the command it runs (`command-form.tsx`).
function ActionControl({ row }: { row: ActionRow }) {
  const { ask } = useFrame();
  if (row.waiting) return <Button variant="outline" size="sm" onClick={ask}>Rispondi</Button>;
  const at = row.commandAt;
  return at && <Button variant="outline" size="sm" aria-label={`Comando: ${row.title}`} onClick={() => model.showCommand(at.kind, at.root)}>
    <Icon name="terminal" />Comando</Button>;
}

// What was done in a step, and what was noted of it; of the repository, the events of the run.
export function StepActivity({ stage }: { stage: Stage }) {
  const s = useModel();
  const { show } = useFrame();
  const rows = actionsOf(s, stage);
  return <Column gap="xl">
    {rows.length > 0 && <Section title="Azioni" level={3} icon={<Icon name="tasks" />}>
      <ItemList aria-label="Azioni del passo">{rows.map(row =>
        <ItemRow key={row.id} title={row.title} wrapTitle description={row.note ? <Text pre>{row.note}</Text> : row.detail}
          facts={[...row.facts, row.command].filter(Boolean).map(text => ({ text }))} end={<Badge variant="secondary" tone={row.tone}>{row.state}</Badge>}
          onClick={() => show(actionDetail(row))}
          control={row.waiting || row.commandAt ? <ActionControl row={row} /> : undefined} controlSide="end" />)}
      </ItemList>
    </Section>}
    <Section title="Eventi" level={3} icon={<Icon name="history" />} gap="md">
      <Activity events={s.events.filter(event => (stage === REPOSITORY ? event.run : !event.run && event.step === stage))} />
    </Section>
  </Column>;
}

const ACTIVITY = 'step.activity';
// `opener`: what takes the focus back, where the control that was pressed goes.
export function useActivity(stage: Stage, name: string) {
  const { detail, show, close, asking } = useFrame();
  const shown = detail?.id === ACTIVITY && !asking;
  const toggle = (opener?: HTMLElement | null) => (shown ? close()
    : show({ id: ACTIVITY, key: stage, title: 'Attività', icon: 'tasks', name, content: <StepActivity stage={stage} />, ...(opener && { opener }) }));
  return { shown, toggle };
}

// The whole analysis again, from any step: what did not change is reused. Always at its place, and off while it runs.
const AGAIN = 'Rianalizza';
const again = () => { model.analyseAgain(); };
// The same from every screen.
export function AgainCommand() {
  const off = useModelSlice(againOff);
  useCommand({ id: 'daodan.analysis.again', label: AGAIN, group: 'Analisi', icon: <Icon name="refresh" />, when: off === '', run: again });
  return null;
}

export function StepTools({ stage, name }: { stage: Stage; name: string }) {
  const { shown, toggle } = useActivity(stage, name);
  const off = useModelSlice(againOff) !== '', none = useModelSlice(s => ctx(s) === null);
  const narrow = useNarrow(), menu = useRef<HTMLButtonElement>(null);
  useFocusKept(off);  // a button that goes off loses the focus
  if (narrow) {
    return <DropdownMenu>
      <DropdownMenuTrigger asChild><Button ref={menu} variant="ghost" size="sm" aria-label="Altre azioni"><Icon name="more" /></Button></DropdownMenuTrigger>
      <DropdownMenuContent align="end">
        <DropdownMenuItem disabled={none} onSelect={() => toggle(menu.current)}><Icon name="tasks" />Attività</DropdownMenuItem>
        <DropdownMenuItem disabled={off} onSelect={again}><Icon name="refresh" />{AGAIN}</DropdownMenuItem>
      </DropdownMenuContent>
    </DropdownMenu>;
  }
  return <>
    <Button variant="ghost" size="sm" disabled={none} aria-pressed={shown} onClick={() => toggle()}><Icon name="tasks" />Attività</Button>
    <Button variant="ghost" size="sm" disabled={off} onClick={again}><Icon name="refresh" />{AGAIN}</Button>
  </>;
}
