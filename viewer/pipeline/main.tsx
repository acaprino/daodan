// The pipeline page: the steps of an analysis as a path and, for the step chosen, what it uses, when, with which tool and where, for
// the language, the build tool or the framework chosen; as the code runs today, or as the plan orders it. It reads no server: its data
// is written from the code's declarations (`daodan/core/pipeline_tree.py`), so nothing here can fail to answer.
import { useEffect, useMemo, useState } from 'react';
import { AppWindow, startApp, useFocusKept, useWindow } from '@acaprino/imago';
import type { AppView } from '@acaprino/imago';
import { useMedia } from '@acaprino/sigrid';
import { Badge, Button, Cell, Column, Heading, Icon, Select, Spacer, Split, Text } from '@acaprino/sigrid/primitives';
import { DescriptionList, Disclosure, Empty, FieldDefaults, ItemList, ItemRow, Steps } from '@acaprino/sigrid/components';
import { Inspector, Panel, SplitPane } from '@acaprino/sigrid/layout';
import '@acaprino/sigrid/styles.css';
import { Fold } from '../src/listed.tsx';
import { DAODAN } from '../src/page.ts';
import { DATA } from './data.ts';
import { ALL, countOf, detailOf, groupsOf, itemsOf, lineOf, pathOf, rowId, stepId } from './tree.ts';
import type { Mode, Row } from './tree.ts';

const VIEWS: AppView<Mode>[] = [
  { id: 'today', label: 'Oggi nel codice', icon: 'code', command: 'Vai a Oggi nel codice' },
  { id: 'plan', label: 'Piano', icon: 'structure', command: 'Vai al Piano' },
];
const EVERY = [{ value: ALL, label: 'Tutte le tecnologie' }], GROUPS = groupsOf(DATA);
const LINE: Record<Mode, string> = { today: 'Come gira oggi nel codice (8 step)', plan: 'Contratto di arrivo: che cosa cambia ancora nel piano' };

function Pipeline() {
  const window_ = useWindow();
  const narrow = useMedia('(width < 620px)');
  const [mode, setMode] = useState<Mode>('today');
  const [tech, setTech] = useState(ALL);
  const [kept, setAt] = useState(0);  // the step on the screen, by its place in the path
  const [chosen, choose] = useState<string | null>(null);
  const [panes, setPanes] = useState<1 | 2>(2);
  useFocusKept(panes, narrow);
  useEffect(() => { window_.setTitle(document.title); }, [window_]);
  const choice = DATA.choices.find(item => item.id === tech) ?? null;
  const path = useMemo(() => pathOf(DATA, mode, choice), [mode, choice]);
  const at = Math.min(kept, path.steps.length - 1), step = path.steps[at], next = path.steps[at + 1];
  const detail = chosen === null ? null : detailOf(DATA, mode, chosen);
  // The details are of a thing in the list on the screen: another list closes them.
  const change = (act: () => void) => {
    act();
    choose(null);
  };
  // In a column at every width: in a row too narrow for the names only the step on the screen keeps its name, which is its button.
  const steps = <Steps aria-label="Step della pipeline" steps={itemsOf(path)} current={at} onStepSelect={to => change(() => setAt(to))} />;
  const note = <Text variant="note">{next ? `Poi: ${next.title}` : 'Ultimo step'}</Text>;
  const backward = <Button variant="outline" disabled={at === 0} onClick={() => change(() => setAt(Math.max(0, at - 1)))}><Icon name="back" />Indietro</Button>;
  const forward = <Button disabled={!next} onClick={() => { if (next) change(() => setAt(at + 1)); }}>Continua</Button>;
  const actions = narrow ? <Cell grow><Column>{note}<Split>{backward}{forward}</Split></Column></Cell>
    : <>{backward}<Spacer />{note}{forward}</>;
  const list = (name: string, rows: Row[]) => <ItemList aria-label={name}>{rows.map(row => {
    const line = lineOf(row, mode);
    return <ItemRow key={row.name} title={line.title} wrapTitle description={line.tool} facts={line.facts}
      leading={<Icon name={line.contained ? 'package' : 'device'} />} current={chosen === rowId(row)} onClick={() => choose(rowId(row))} />;
  })}</ItemList>;
  return <AppWindow views={VIEWS} view={mode} onView={to => change(() => setMode(to))}
    status={<>
      <Badge variant="secondary">{choice?.name ?? 'Tutte le tecnologie'}</Badge>
      <Text variant="soft">{path.shown} voci in {path.steps.length} step, {path.boxed} solo nel container</Text>
    </>}
    actions={actions}
    footer={<Text>Scritta dalle dichiarazioni del codice: daodan/core/pipeline_tree.py</Text>}
    inspector={<Inspector title="Dettaglio" open={detail !== null} onOpenChange={open => { if (!open) choose(null); }}>
      {detail && <Column gap="lg" data-selectable="">
        <Heading size="small"><Text pre>{detail.name}</Text></Heading>
        <DescriptionList aria-label={detail.name} items={detail.facts} />
      </Column>}
    </Inspector>}>
    <SplitPane start={<Column pad="md">{steps}</Column>} startLabel="Step" endLabel="Dettaglio dello step" label="Ridimensiona: step della pipeline"
      defaultSize={320} minStart={220} minEnd={494} show="end" storageKey="daodan.split.pipeline" onPanesChange={setPanes}>
      <Panel title={`${at + 1}. ${step.title}`} subtitle={LINE[mode]}
        tools={panes === 1 && <Cell grow><Fold label="Step della pipeline" summary={`Step ${at + 1} di ${path.steps.length}`}>{steps}</Fold></Cell>}
        actions={<Select size="sm" aria-label="Tecnologia" value={tech} options={EVERY} groups={GROUPS} onValueChange={to => change(() => setTech(to))} />}>
        <Column pad="lg" gap="lg">
          <DescriptionList aria-label={step.title} items={detailOf(DATA, mode, stepId(step.key))!.facts} />
          {step.rows.length ? list(`Che cosa usa: ${step.title}`, step.rows)
            : <Empty title={`Niente di specifico per ${choice?.name ?? 'questa scelta'} in questo step`} description="Scegli un altro step, o un’altra tecnologia." />}
          {path.beside.filter(part => part.rows.length > 0).map(part =>
            <Disclosure key={part.key} label={part.title} summary={countOf(part.rows)}>
              <Column gap="md">
                <Text as="p" variant="soft">{part.what}</Text>
                {list(part.title, part.rows)}
              </Column>
            </Disclosure>)}
        </Column>
      </Panel>
    </SplitPane>
  </AppWindow>;
}

startApp(DAODAN, document.getElementById('app')!, <FieldDefaults variant="soft"><Pipeline /></FieldDefaults>);
