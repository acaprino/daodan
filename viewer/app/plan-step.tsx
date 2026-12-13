// A step of the plan on the screen: how it goes, and its page. Which page is of which step is a table by id; the order and the presence
// of the steps are the plan's. What was done in it is behind «Attività» (`step-tools.tsx`).
import type { ComponentType, ReactNode } from 'react';
import { Badge, Column, Progress, Text } from '@acaprino/sigrid/primitives';
import { DescriptionList, Note } from '@acaprino/sigrid/components';
import type { Advice } from './advice.ts';
import { CallsResult } from './calls-screen.tsx';
import { CommandsResult } from './command-list.tsx';
import { EntriesResult } from './entries-screen.tsx';
import { modulePhase } from './notices.ts';
import { currentAction, planOf, planSteps } from './plan.ts';
import type { StepRow } from './plan.ts';
import { FilesResult, ModulesResult, ReadingResult, TechnologiesResult } from './premap-screen.tsx';
import { Step } from './step.tsx';
import { StepActivity, useAdvice } from './step-tools.tsx';
import { GraphTools, SynthesisResult } from './synthesis-screen.tsx';
import { useModel } from './use-model.ts';

// The page of a step: whether it fills the room it has, to its edges, and what its header has of its own.
type StepPage = { Page: ComponentType; fill: boolean; bare?: boolean; Tools?: ComponentType };
const PAGE: Record<string, StepPage | undefined> = {
  list_files: { Page: FilesResult, fill: true }, read_code: { Page: ReadingResult, fill: true }, recognize_stack: { Page: TechnologiesResult, fill: true },
  find_modules: { Page: ModulesResult, fill: true }, find_entry_points: { Page: EntriesResult, fill: true }, link_calls: { Page: CallsResult, fill: false },
  check_dependencies: { Page: DependencySecurity, fill: false },
  run_and_observe: { Page: CommandsResult, fill: false }, assemble_graph: { Page: SynthesisResult, fill: true, bare: true, Tools: GraphTools },
};

// Show the receipt of this run, including for a saved revision. Reading the screen never refreshes the catalog.
function DependencySecurity() {
  const security = planOf(useModel())?.steps.find(step => step.id === 'check_dependencies')?.security;
  if (!security) return <Text>Il rapporto sarà disponibile al termine del controllo.</Text>;
  if (security.state === 'unavailable') return <Note tone="warning" title="Dipendenze non verificate">
    <Text pre data-selectable="">{security.reason === 'run daodan security update or sync first'
      ? 'Catalogo locale assente. Esegui daodan security update oppure sincronizza il catalogo e ripeti il controllo.'
      : security.reason}</Text>
  </Note>;
  return <Column>
    {security.state === 'partial' && <Note tone="warning" title="Copertura parziale">Alcune versioni o fonti non sono state verificate.</Note>}
    <DescriptionList aria-label="Esito del controllo" items={[
      { name: 'Versioni verificate', value: String(security.checked) },
      { name: 'Segnalazioni', value: String(security.findings) },
      { name: 'Richieste con possibili corrispondenze', value: String(security.possible) },
      { name: 'Avvisi sui rilasci', value: String(security.releases) },
    ]} />
    {security.alerts.map(item => <Note key={JSON.stringify(item)} tone={item.malware ? 'error' : 'warning'}
      title={item.malware ? 'Pacchetto segnalato come malevolo' : 'Versione interessata da un avviso'}>
      <Text data-selectable="">{item.ecosystem} · {item.name}@{item.version} · {item.id}</Text>
    </Note>)}
    <Text variant="note">{security.findings > security.alerts.length ? 'Sono visibili le prime cinque segnalazioni. ' : ''}
      Il rapporto completo è in security.json accanto allo snapshot.</Text>
  </Column>;
}

// How the step goes, on a page that has room for it: the action under way, and why it failed or could not do something. A page that
// fills has them in its drawer alone, but for a failure.
function Going({ row, advice, fill }: { row: StepRow; advice: readonly Advice[]; fill: boolean }) {
  const s = useModel();
  const now = currentAction(s);
  const phase = row.id === 'run_and_observe' && row.status === 'running' ? modulePhase(s) : undefined;
  const action = now?.action.step === row.id ? now : null;
  return <>
    {advice.filter(one => one.tone === 'error').map(({ title, text }) => <Note key={title} tone="error" title={title}><Text pre data-selectable="">{text}</Text></Note>)}
    {!fill && (phase || action) && <Column>
      <Text variant="strong" role={phase ? 'status' : undefined}>{phase || action?.action.title}</Text>
      <Progress aria-label="Azione in corso" value={!phase && action?.total ? Math.round(100 * action.done / action.total) : null}
        showValue={!phase && Boolean(action?.total)} />
    </Column>}
    {!fill && advice.filter(one => one.tone === 'warning').map(({ title, text, items }) => <Note key={title} tone="warning" announce={false} title={title} items={items}>{text}</Note>)}
  </>;
}

export function PlanStepScreen({ path }: { path: ReactNode }) {
  const s = useModel();
  const id = s.kept.analysisStage;
  const row = planSteps(s).find(step => step.id === id), advice = useAdvice(id);
  if (!row) return null;
  const page = PAGE[id], bare = page?.bare ?? false;
  // Keyed by the step: each one opens as it starts, not as the one seen before was left.
  return <Step key={id} stage={id} line={row.what} badge={<Badge variant="secondary" tone={row.tone}>{row.said}</Badge>} advice={advice} fill={page?.fill} bare={bare}
    Tools={page?.Tools} path={path}>
    {!bare && <Going row={row} advice={advice} fill={page?.fill ?? false} />}
    {page ? <page.Page /> : <StepActivity stage={id} />}
  </Step>;
}
