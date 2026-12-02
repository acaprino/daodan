// Shared flow inspector body for both the map and the App: interactive step list (`ItemList`/`ItemRow`), openable proof
// (`file:riga`), closed-group entries/exits, unproved paths (`Note`), gaps and bidirectional step <-> edge selection.
import { useEffect, useMemo, useState } from 'react';
import { Button, Icon, Section, Text } from '@acaprino/sigrid/primitives';
import { DescriptionList, ItemList, ItemRow, Note } from '@acaprino/sigrid/components';
import type { ItemFact } from '@acaprino/sigrid/components';
import { groupCrossings, stepMetaText, stepRows, stepsForEdge, toProveLines } from './flow-steps.ts';
import type { StepRow } from './flow-steps.ts';
import { List, LongFold } from './listed.tsx';
import { entryName } from './names.ts';
import type { FlowDetail, FlowSummary } from './projection.ts';
import { Loading } from './states.tsx';
import { MORE } from './words.ts';

const FIRST_STEPS = 40;

type FlowDetailsContentProps = {
  summary: FlowSummary;
  detail: FlowDetail | null;
  nameOf: (id: string) => string;
  selectedEdge: string | null;
  onSelectEdge: (edgeId: string | null) => void;
  onFocusNode?: (id: string) => void;
};

function stepFacts(row: StepRow): ItemFact[] | undefined {
  const facts: ItemFact[] = [];
  if (row.condition) facts.push({ text: `se ${row.condition}`, tone: 'strong' });
  if (row.profile) facts.push({ text: `profilo ${row.profile}` });
  if (!row.edge && row.edgeReason) facts.push({ text: row.edgeReason });
  return facts.length > 0 ? facts : undefined;
}

export function FlowDetailsContent({ summary, detail, nameOf, selectedEdge, onSelectEdge, onFocusNode }: FlowDetailsContentProps) {
  const [pickedStep, setPickedStep] = useState<number | null>(null);
  const [openProof, setOpenProof] = useState<number | null>(null);

  useEffect(() => {
    setPickedStep(null);
    setOpenProof(null);
  }, [summary.ref]);

  useEffect(() => {
    if (selectedEdge !== null) setPickedStep(null);
  }, [selectedEdge]);

  const rows = useMemo(() => stepRows(detail), [detail]);
  const highlighted = useMemo(() => stepsForEdge(detail, selectedEdge), [detail, selectedEdge]);
  const crossings = useMemo(() => groupCrossings(detail), [detail]);
  const toProve = useMemo(() => toProveLines(detail, nameOf), [detail, nameOf]);

  // Canvas edge selection overrides a previously clicked step that pointed to another (or no) edge.
  const activeStep = selectedEdge && highlighted.size > 0 ? null : pickedStep;
  const proofRow = openProof !== null ? rows.find(row => row.n === openProof) ?? null : null;

  const complete = detail ? detail.complete : summary.complete;
  const stepCount = detail ? detail.steps.length : summary.steps;

  const chooseStep = (row: StepRow) => {
    setPickedStep(row.n);
    onSelectEdge(row.edge);
  };

  const renderRow = (row: StepRow) => {
    const meta = stepMetaText(row);
    const proofExpanded = openProof === row.n;
    const isCurrent = highlighted.has(row.n) || activeStep === row.n;
    return (
      <ItemRow
        key={row.n}
        title={`${row.n}. ${nameOf(row.source)} ${row.verb} ${nameOf(row.target)}${row.label ? ` · ${row.label}` : ''}`}
        wrapTitle
        description={meta ? <Text variant="note" pre data-selectable="">{meta}</Text> : undefined}
        facts={stepFacts(row)}
        current={isCurrent}
        onClick={() => chooseStep(row)}
        controlSide="end"
        control={row.proofs.length > 0 && (
          <Button variant={proofExpanded ? 'secondary' : 'ghost'} size="xs"
            aria-label={`Prova del passo ${row.n}`} aria-expanded={proofExpanded}
            onClick={() => setOpenProof(current => (current === row.n ? null : row.n))}>
            Prova
          </Button>
        )}
      />
    );
  };

  const headRows = rows.slice(0, FIRST_STEPS);
  const tailRows = rows.slice(FIRST_STEPS);

  return <>
    <DescriptionList items={[
      { name: 'Ingresso', value: entryName(summary.entry_kind) },
      summary.site ? { name: 'Sito', value: summary.site, code: true } : null,
      { name: 'Passi', value: stepCount },
      detail && detail.groups.length > 0 ? { name: 'Gruppi attraversati', value: detail.groups.length } : null,
      complete ? null : { name: 'Stato', value: 'incompleto' },
    ]} />
    {!detail ? <Loading label="Carico i passi…" /> : <>
      {rows.length > 0 && (
        <Section title="Passi" level={3} icon={<Icon name="listOrdered" />}>
          <ItemList aria-label="Passi del flusso">
            {headRows.map(renderRow)}
          </ItemList>
          {tailRows.length > 0 && (
            <LongFold label={MORE.steps(tailRows.length)}>
              <ItemList aria-label={MORE.steps(tailRows.length)}>
                {tailRows.map(renderRow)}
              </ItemList>
            </LongFold>
          )}
        </Section>
      )}
      {proofRow && (
        <Section title={`Prova del passo ${proofRow.n}`} level={3} icon={<Icon name="quote" />}>
          <DescriptionList items={[
            ...proofRow.proofs.map((site, index) => ({ name: index === 0 ? 'Sito' : 'Configurazione', value: site, code: true })),
            { name: 'Arco', value: `${proofRow.relationSource} → ${proofRow.relationTarget}`, code: true },
            proofRow.origin ? { name: 'Origine', value: proofRow.origin } : null,
            proofRow.route ? { name: 'Rotta', value: proofRow.route, code: true } : null,
            proofRow.proofNote ? { name: 'Stato', value: proofRow.proofNote } : null,
            proofRow.condition ? { name: 'Condizione', value: proofRow.condition } : null,
            proofRow.profile ? { name: 'Profilo', value: proofRow.profile } : null,
            proofRow.edgeReason ? { name: 'Freccia', value: proofRow.edgeReason } : null,
          ]} />
          {onFocusNode && (
            <Button variant="ghost" size="xs" onClick={() => onFocusNode(proofRow.source)}>
              Mostra nodo sorgente
            </Button>
          )}
        </Section>
      )}
      {crossings.length > 0 && (
        <Section title="Confini dei gruppi chiusi" level={3} icon={<Icon name="layers" />}>
          <List label="Confini dei gruppi chiusi" items={crossings.map(item => <Text pre>{item.text}</Text>)} />
        </Section>
      )}
      {toProve.length > 0 && (
        <Note tone="warning" announce={false} title="Percorsi da dimostrare" items={toProve} />
      )}
      {detail.gaps.length > 0 && (
        <Section title="Dove si ferma la prova" level={3} icon={<Icon name="alert" />}>
          <List label="Dove si ferma la prova" items={detail.gaps.map(gap => <>{gap.site && <Text variant="note" pre>{gap.site}</Text>}<Text pre>{gap.reason}</Text></>)} />
        </Section>
      )}
    </>}
  </>;
}
