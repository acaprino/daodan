// Shared flow inspector body for both the map and the App: interactive step list (`ItemList`/`ItemRow`), openable proof
// (`file:riga`), profile divergences with code/config sites (`T2.F.5`), closed-group entries/exits, unproved paths (`Note`),
// gaps and bidirectional step <-> edge selection.
import { useEffect, useMemo, useState } from 'react';
import { Badge, Button, Cluster, Column, Icon, Section, Text } from '@acaprino/sigrid/primitives';
import { DescriptionList, ItemList, ItemRow, Note } from '@acaprino/sigrid/components';
import type { ItemFact } from '@acaprino/sigrid/components';
import { groupCrossings, stepMetaText, stepRows, stepsForEdge, toProveLines } from './flow-steps.ts';
import type { StepRow } from './flow-steps.ts';
import { List, LongFold } from './listed.tsx';
import { entryName } from './names.ts';
import { divergenceRows } from './profiles.ts';
import type { FlowDetail, FlowSummary } from './projection.ts';
import type { OpenSite } from './site.tsx';
import { Loading } from './states.tsx';
import { gapDescription, MORE } from './words.ts';

const FIRST_STEPS = 40;

type FlowDetailsContentProps = {
  summary: FlowSummary;
  detail: FlowDetail | null;
  nameOf: (id: string) => string;
  selectedEdge: string | null;
  onSelectEdge: (edgeId: string | null) => void;
  onFocusNode?: (id: string) => void;
  activeProfile?: string | null;
  onSelectProfile?: (profile: string | null) => void;
  onOpenSite?: OpenSite | undefined;  // where the source can be read: the way from a proof to its line
};

function stepFacts(row: StepRow): ItemFact[] | undefined {
  const facts: ItemFact[] = [];
  if (row.condition) facts.push({ text: `se ${row.condition}`, tone: 'strong' });
  if (row.profile) facts.push({ text: `profilo ${row.profile}` });
  if (row.path) facts.push({ text: row.path });
  if (!row.edge && row.edgeReason) facts.push({ text: row.edgeReason });
  return facts.length > 0 ? facts : undefined;
}

export function FlowDetailsContent({
  summary, detail, nameOf, selectedEdge, onSelectEdge, onFocusNode, activeProfile = null, onSelectProfile, onOpenSite,
}: FlowDetailsContentProps) {
  const [pickedStep, setPickedStep] = useState<number | null>(null);
  const [openProof, setOpenProof] = useState<number | null>(null);
  const [openDivergence, setOpenDivergence] = useState<string | null>(null);

  useEffect(() => {
    setPickedStep(null);
    setOpenProof(null);
    setOpenDivergence(null);
  }, [summary.ref]);

  useEffect(() => {
    if (selectedEdge !== null) setPickedStep(null);
  }, [selectedEdge]);

  const rows = useMemo(() => stepRows(detail), [detail]);
  const highlighted = useMemo(() => stepsForEdge(detail, selectedEdge), [detail, selectedEdge]);
  const crossings = useMemo(() => groupCrossings(detail), [detail]);
  const toProve = useMemo(() => toProveLines(detail, nameOf), [detail, nameOf]);
  const divergences = useMemo(() => divergenceRows(detail, nameOf), [detail, nameOf]);

  // Canvas edge selection overrides a previously clicked step that pointed to another (or no) edge.
  const activeStep = selectedEdge && highlighted.size > 0 ? null : pickedStep;
  const proofRow = openProof !== null ? rows.find(row => row.n === openProof) ?? null : null;
  const selectedDiv = openDivergence !== null ? divergences.find(item => item.key === openDivergence) ?? null : null;

  const complete = detail ? detail.complete : summary.complete;
  const evidence = detail?.evidence_summary;
  const stepCount = detail ? detail.steps.length : summary.steps;
  const hasProfiles = Boolean(activeProfile || (detail?.variants?.length ?? 0) > 0 || divergences.length > 0);

  const chooseStep = (row: StepRow) => {
    setPickedStep(row.n);
    onSelectEdge(row.edge);
  };

  const renderRow = (row: StepRow) => {
    const meta = stepMetaText(row);
    const proofExpanded = openProof === row.n;
    const isCurrent = highlighted.has(row.n) || activeStep === row.n;
    // In a flow whose succession was read, what a step does and where it leads are sentences, never cut.
    const told = row.declared && (row.label || row.followers.length > 0);
    return (
      <ItemRow
        key={row.n}
        title={`${row.n}. ${nameOf(row.source)} ${row.verb} ${nameOf(row.target)}${row.label && !told ? ` · ${row.label}` : ''}`}
        wrapTitle
        description={meta ? <Text variant="note" pre data-selectable="">{meta}</Text> : undefined}
        facts={stepFacts(row)}
        below={told && (
          <Column gap="xs">
            {row.label && <Text as="p">{row.label}</Text>}
            {row.followers.map(follower => <Text key={`${follower.to}:${follower.text}`} as="p" variant="note">{follower.text}</Text>)}
          </Column>
        )}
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
      hasProfiles ? { name: 'Profilo', value: activeProfile ?? 'Tutti i profili' } : null,
      { name: 'Passi', value: stepCount },
      divergences.length > 0 ? { name: 'Divergenze', value: divergences.length } : null,
      detail && detail.groups.length > 0 ? { name: 'Gruppi attraversati', value: detail.groups.length } : null,
      { name: 'Ricerca nei collegamenti', value: complete ? 'conclusa' : 'incompleta' },
      evidence ? { name: 'Passi osservati', value: `${evidence.observed_steps} su ${evidence.steps}` } : null,
      evidence?.uncertain_steps ? { name: 'Passi incerti', value: evidence.uncertain_steps } : null,
      evidence?.observed_requests ? { name: 'Passi con richiesta osservata', value: evidence.observed_requests } : null,
    ]} />
    {evidence && <Text as="p" variant="note">{evidence.observed_steps
      ? 'Le osservazioni possono provenire da esecuzioni diverse. Verifica gli effetti nella stessa esecuzione.'
      : 'Nessun passo osservato in esecuzione per questo percorso.'}</Text>}
    {!detail ? <Loading label="Carico i passi…" /> : <>
      {divergences.length > 0 && (
        <Section title="Divergenze tra profili" level={3} icon={<Icon name="branch" />}>
          <ItemList aria-label="Divergenze tra profili">
            {divergences.map(div => (
              <ItemRow
                key={div.key}
                title={`${div.nodeLabel} · ${div.branches.length} rami`}
                description={div.codeSite ? <Text variant="note" pre data-selectable="">{div.codeSite}</Text> : undefined}
                facts={div.branches.map(branch => ({ text: `${branch.profile} → ${branch.targetLabel}` }))}
                current={openDivergence === div.key}
                onClick={() => setOpenDivergence(current => (current === div.key ? null : div.key))}
              />
            ))}
          </ItemList>
        </Section>
      )}
      {selectedDiv && (
        <Section title={`Divergenza: ${selectedDiv.nodeLabel}`} level={3} icon={<Icon name="code" />}>
          <DescriptionList aria-label="Punto di divergenza" items={[
            { name: 'Nodo', value: selectedDiv.nodeLabel },
            selectedDiv.codeSite ? { name: 'Codice', value: selectedDiv.codeSite, code: true } : null,
          ]} />
          <Column gap="sm">
            {selectedDiv.branches.map(branch => (
              <Column key={`${branch.profile}:${branch.target}`} gap="xs">
                <Cluster>
                  <Text variant="strong">{branch.profile}</Text>
                  {branch.gradeLabel && <Badge variant="secondary">{branch.gradeLabel}</Badge>}
                  {onSelectProfile && (
                    <Button size="xs" variant={activeProfile === branch.profile ? 'secondary' : 'ghost'}
                      aria-label={`Mostra profilo ${branch.profile}`}
                      onClick={() => onSelectProfile(branch.profile)}>
                      Mostra profilo
                    </Button>
                  )}
                </Cluster>
                <DescriptionList aria-label={`Ramo ${branch.profile}`} items={[
                  { name: 'Destinazione', value: branch.targetLabel },
                  branch.configSite ? { name: 'Configurazione', value: branch.configSite, code: true } : null,
                  branch.codeSite ? { name: 'Codice', value: branch.codeSite, code: true } : null,
                  branch.condition ? { name: 'Condizione', value: branch.condition } : null,
                  branch.gradeLabel ? { name: 'Grado', value: branch.gradeLabel } : null,
                ]} />
              </Column>
            ))}
            <Cluster>
              {onSelectProfile && activeProfile !== null && (
                <Button size="xs" variant="ghost" onClick={() => onSelectProfile(null)}>Tutti i profili</Button>
              )}
              {onFocusNode && (
                <Button size="xs" variant="ghost" onClick={() => onFocusNode(selectedDiv.shownNode)}>Mostra nodo</Button>
              )}
            </Cluster>
          </Column>
        </Section>
      )}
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
            ...proofRow.followers.map(follower => ({ name: `Verso il passo ${follower.to}`, value: follower.proof, code: true })),
            proofRow.edgeReason ? { name: 'Freccia', value: proofRow.edgeReason } : null,
          ]} />
          <Cluster>
            {onOpenSite && proofRow.proofs[0] && onOpenSite.can(proofRow.proofs[0]) && (
              <Button variant="outline" size="xs" onClick={() => onOpenSite.open(proofRow.proofs[0])}><Icon name="code" />Leggi nel codice</Button>
            )}
            {onFocusNode && (
              <Button variant="ghost" size="xs" onClick={() => onFocusNode(proofRow.source)}>
                Mostra nodo sorgente
              </Button>
            )}
          </Cluster>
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
          <List label="Dove si ferma la prova" items={detail.gaps.map(gap => <Text pre>{gapDescription(gap)}</Text>)} />
        </Section>
      )}
    </>}
  </>;
}
