// What the header of every step has: what was done in the step, in the details, and the whole analysis again.
import { useEffect, useMemo, useRef } from 'react';
import type { ComponentType } from 'react';
import { useFocusKept } from '@acaprino/sigrid/shell';
import { Badge, Button, Cluster, Column, DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger, Icon, Progress, Section, Text } from '@acaprino/sigrid/primitives';
import { DescriptionList, ItemList, ItemRow, Note } from '@acaprino/sigrid/components';
import { useCommand } from '@acaprino/sigrid/assemblies';
import { plural } from '../src/words.ts';
import { Activity } from './activity.tsx';
import { foundAdvice, isWarning, runAdvice } from './advice.ts';
import type { Advice } from './advice.ts';
import { useFrame } from './frame.tsx';
import type { Detail } from './frame.tsx';
import { machineWork } from './machine.ts';
import { REPOSITORY } from './path.ts';
import { actionsOf, againOff, planOf, planSteps, underWay } from './plan.ts';
import type { ActionRow } from './plan.ts';
import { ModulesSource } from './premap-screen.tsx';
import { ctx } from './snapshot.ts';
import type { Stage } from './storage.ts';
import { GraphPicture } from './synthesis-screen.tsx';
import { model, useModel, useModelSlice } from './use-model.ts';
import { choseOn, useNarrow } from './work.tsx';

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

// What the step does now, and one bar that says how far it is as finely as is known (`underWay`), the same in the page and in its drawer.
// `announce`: the page says aloud the action and its phase as they change. The count is never announced: it changes every few seconds.
export function NowDoing({ stage, announce = false }: { stage: Stage; announce?: boolean }) {
  const doing = underWay(useModel(), stage), role = announce ? 'status' : undefined;
  if (!doing) return null;
  const { title, percent, said, phase } = doing;
  return <Column>
    <Text variant="strong" role={role}>{title}</Text>
    <Progress aria-label="Azione in corso" value={percent} valueText={said} showValue={percent !== null} />
    {phase && <Column gap="xs">
      <Text role={role}>{phase.title}</Text>
      {phase.since && <Text variant="note">{phase.since}</Text>}
    </Column>}
  </Column>;
}

// Whether the containers of the step under way work or stand still, what each uses, and how much it has downloaded and written.
// The machine is read only while that step runs on the screen; a reading that is not of now is not shown.
export function ContainerWork({ stage }: { stage: Stage }) {
  const running = useModelSlice(s => s.kept.screen === 'analysis' && planSteps(s).some(row => row.id === stage && row.status === 'running'));
  const machine = useModelSlice(s => (s.machineFresh ? s.machine : null));
  const progress = useModelSlice(s => s.server?.run?.progress);
  useEffect(() => (running ? model.watchMachine() : undefined), [running]);
  const work = running ? machineWork(machine, progress?.step === stage ? progress.within?.moved : undefined) : null;
  if (!work) return null;
  return <Column gap="xs">
    {work.said && <Cluster><Badge variant="secondary" tone={work.still ? 'warning' : 'success'}>{work.said}</Badge>
      {work.still && <Text variant="soft">CPU, rete e disco sono fermi.</Text>}</Cluster>}
    <ItemList flush aria-label="Container al lavoro">{work.rows.map(row =>
      <ItemRow key={row.name} title={row.title} facts={row.facts.map(text => ({ text, numeric: true }))} />)}</ItemList>
  </Column>;
}

// What came out of the step, each thing with the one thing to do about it.
function Outcome({ stage }: { stage: Stage }) {
  const advice = useAdvice(stage);
  return advice.length > 0 && <Column>{advice.map(({ tone, title, text, items, act }) => <Note key={title} tone={tone} announce={false} title={title} items={items}
    actions={act && <Button variant="outline" size="sm" onClick={() => choseOn(stage, act.chosen)}>{act.label}</Button>}>{text && <Text pre data-selectable="">{text}</Text>}</Note>)}</Column>;
}
// What the drawer of a step has of its own.
const OWN: Record<string, ComponentType | undefined> = { find_modules: ModulesSource, assemble_graph: GraphPicture };

// What came out of a step, what was done in it and what was noted of it; of the repository, the events of the run.
export function StepActivity({ stage }: { stage: Stage }) {
  const s = useModel();
  const Own = OWN[stage];
  const { show } = useFrame();
  const rows = actionsOf(s, stage);
  const stageEvents = useMemo(
    () => s.events.filter(event => (stage === REPOSITORY ? event.run : !event.run && event.step === stage)),
    [s.events, stage],
  );
  return <Column gap="xl">
    <Outcome stage={stage} />
    <NowDoing stage={stage} />
    <ContainerWork stage={stage} />
    {Own && <Own />}
    {rows.length > 0 && <Section title="Azioni" level={3} icon={<Icon name="tasks" />}>
      <ItemList flush aria-label="Azioni del passo">{rows.map(row =>
        <ItemRow key={row.id} title={row.title} wrapTitle description={row.note ? <Text pre>{row.note}</Text> : row.detail}
          facts={[...row.facts, row.command].filter(Boolean).map(text => ({ text }))} end={<Badge variant="secondary" tone={row.tone}>{row.state}</Badge>}
          onClick={() => show(actionDetail(row))}
          control={row.waiting || row.commandAt ? <ActionControl row={row} /> : undefined} controlSide="end" />)}
      </ItemList>
    </Section>}
    <Section title="Eventi" level={3} icon={<Icon name="history" />} gap="md">
      <Activity events={stageEvents} />
    </Section>
  </Column>;
}

// What came out of a step and how it went: what the page found changes with what is read, the rest with the state of the run.
export function useAdvice(stage: Stage): Advice[] {
  const s = useModel();
  const { premap, entries } = s;
  const found = useMemo(() => foundAdvice(stage, { premap, entries }), [stage, premap, entries]);
  return [...(found ? [found] : []), ...runAdvice(s, stage)].sort((a, b) => Number(b.tone === 'error') - Number(a.tone === 'error'));
}

const ACTIVITY = 'step.activity';
// `opener`: what takes the focus back, where the control that was pressed goes.
function useActivity(stage: Stage, name: string) {
  const { detail, show, close, asking } = useFrame();
  const shown = detail?.id === ACTIVITY && !asking;
  const toggle = (opener?: HTMLElement | null) => (shown ? close()
    : show({ id: ACTIVITY, key: stage, title: 'Attività', icon: 'tasks', name, content: <StepActivity stage={stage} />, ...(opener && { opener }) }));
  return { shown, toggle };
}

// The whole analysis again, from any step: what did not change is reused. Always at its place, and off while it runs.
const AGAIN = 'Rianalizza';
export const again = () => { model.analyseAgain(); };
// The same from every screen.
export function AgainCommand() {
  const off = useModelSlice(againOff);
  const hasPlan = useModelSlice(s => planOf(s) !== null);
  useCommand({ id: 'daodan.analysis.again', label: AGAIN, group: 'Analisi', icon: <Icon name="refresh" />, when: off === '', run: again });
  useCommand({ id: 'daodan.analysis.planGraph', label: 'Grafo del piano', group: 'Analisi', icon: <Icon name="graph" />, when: hasPlan, run: model.togglePlanGraph });
  return null;
}

export function StepTools({ stage, name, advice = [] }: { stage: Stage; name: string; advice?: readonly Advice[] }) {
  const warnings = advice.filter(isWarning).length;
  const { shown, toggle } = useActivity(stage, name);
  const whyOff = useModelSlice(againOff), off = whyOff !== '', retrying = useModelSlice(s => s.retrying);
  const none = useModelSlice(s => ctx(s) === null);
  const hasPlan = useModelSlice(s => planOf(s) !== null), planGraph = useModelSlice(s => s.planGraph);
  const narrow = useNarrow(), menu = useRef<HTMLButtonElement>(null);
  useFocusKept(off, !hasPlan);  // a button that goes off loses the focus
  if (none) return null;
  if (narrow) {
    return <DropdownMenu>
      <DropdownMenuTrigger asChild><Button ref={menu} variant="ghost" size="sm" aria-label={warnings ? `Altre azioni, ${plural(warnings, 'avviso', 'avvisi')}` : 'Altre azioni'}>{warnings > 0 && <Icon name="alert" />}<Icon name="more" /></Button></DropdownMenuTrigger>
      <DropdownMenuContent align="end">
        <DropdownMenuItem disabled={!hasPlan} onSelect={model.togglePlanGraph}><Icon name="graph" />{planGraph ? 'Torna al passo' : 'Grafo del piano'}</DropdownMenuItem>
        <DropdownMenuItem disabled={none} onSelect={() => toggle(menu.current)}><Icon name={warnings ? 'alert' : 'tasks'} />Attività{warnings > 0 && ` (${warnings})`}</DropdownMenuItem>
        <DropdownMenuItem disabled={off || retrying} onSelect={again}><Icon name="refresh" />{AGAIN}</DropdownMenuItem>
      </DropdownMenuContent>
    </DropdownMenu>;
  }
  return <>
    <Button variant="ghost" size="sm" disabled={!hasPlan} onClick={model.togglePlanGraph}>
      <Icon name={planGraph ? 'back' : 'graph'} />{planGraph ? 'Torna al passo' : 'Grafo del piano'}</Button>
    <Button variant="ghost" size="sm" disabled={none} aria-pressed={shown} onClick={() => toggle()}>
      <Icon name={warnings ? 'alert' : 'tasks'} />Attività{warnings > 0 && <Text tone="warning">{plural(warnings, 'avviso', 'avvisi')}</Text>}</Button>
    <Button variant="ghost" size="sm" loading={retrying} disabled={off} title={whyOff || "Riusa i risultati validi e ripete i comandi scelti per l’analisi."} onClick={again}><Icon name="refresh" />{AGAIN}</Button>
  </>;
}
