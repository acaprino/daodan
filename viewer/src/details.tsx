// The details in the inspector: the chosen node or open group, else the active flow, else the project's summary.
import { ScreenBoundary } from '@acaprino/sigrid/shell';
import { Button, Cluster, Column, Heading, Icon, Section, Text } from '@acaprino/sigrid/primitives';
import { DescriptionList, Note } from '@acaprino/sigrid/components';
import { Inspector } from '@acaprino/sigrid/layout';
import { EdgeDetailsContent } from './edge-details.tsx';
import { FlowDetailsContent } from './flow-details.tsx';
import { FLOW_ICON } from './icons.ts';
import { Listed } from './listed.tsx';
import { Mark } from './mark.tsx';
import type { Model } from './model.ts';
import { headOf, kindOf, nodeName, thingName } from './names.ts';
import { collectTechnologies, isOpenGroup, markOf, opens, thingById } from './projection.ts';
import type { Evidence, FlowSummary, ScreenFlow, Technology, Thing } from './projection.ts';
import { imageOf } from './server.ts';
import { Failed } from './states.tsx';
import { shownDetails, viewEdgeId } from './state.ts';
import { gapDescription, passiveAlert, passiveSummary } from './words.ts';
import { CATEGORY_LABEL, FRESHNESS_LABEL, MORE, number, plural, proofLabel, relationCounts, sourceFacts, STATUS_LABEL, SURFACE_LABEL, UI_KIND_LABEL } from './words.ts';

const LINKS = 20;

const siteOf = (at: Evidence): string => `${at.path}${at.line ? `:${at.line}` : ''}`;

// Drawn only when there is something to list: the callers check `items` and `others` (sigrid-check R15).
function Technologies({ items, others = 0 }: { items: Technology[]; others?: number }) {
  return <Section title="Tecnologie" level={3} icon={<Icon name="labels" />}>
    {items.length > 0 && <DescriptionList items={items.map(item => ({
      name: <Cluster wrap={false}><Mark image={imageOf(item.mark)} icon="labels" />{item.name}</Cluster>,
      value: <Column gap="xs">
        <Text>{CATEGORY_LABEL[item.category] ?? item.category}</Text>
        {item.evidence.length > 0 && <Listed label={`File di ${item.name}`} more={MORE.files}
          items={item.evidence.map(site => <Text variant="note" pre>{siteOf(site)}</Text>)} />}
      </Column>,
    }))} />}
    {others > 0 && <Text as="p" variant="note">Altre dipendenze dichiarate: {number(others)}</Text>}
  </Section>;
}

function ProjectDetails({ model }: { model: Model }) {
  const { view, visible, flows } = model;
  if (!view) return null;
  const technologies = collectTechnologies(view);
  const sources = (view.gaps ?? []).filter(gap => gap.scope === 'entry_source');
  return <>
    <Text as="p" variant="soft">Scegli un elemento per vederne il ruolo e le relazioni. «Apri» e «Chiudi», o un doppio clic su un gruppo, aprono e chiudono il gruppo sul posto. Un elemento si sposta trascinandolo o con Alt e una freccia, e «Riordina» rimette tutto a posto. Nei flussi leggi il sito e la provenienza della prova di ogni passaggio.</Text>
    <DescriptionList items={[
      { name: 'File analizzati', value: number(view.files) },
      { name: 'Gruppi aperti', value: number(view.open.length) },
      { name: "Flussi dai punti d'ingresso", value: model.flowListFailure === '' ? number(flows.length) : '—' },
      (view.profiles?.length ?? 0) > 0 ? { name: 'Profili', value: view.profiles!.join(', ') } : null,
      { name: 'Lacune dichiarate', value: number((view.gaps ?? []).length) },
    ]} />
    {sources.length > 0 && <Note tone="warning" announce={false} title="Fonti incomplete" items={sources.map(gapDescription)} />}
    <Section title="In questa vista" level={3} icon={<Icon name="graph" />}>
      <DescriptionList items={[
        { name: 'Nodi', value: number(visible.nodes.length) },
        { name: 'Relazioni visibili', value: number(visible.edges.length) },
        { name: 'File fuori dai gruppi', value: number(view.unassigned.count) },
      ]} />
    </Section>
    {technologies.length > 0 && <Technologies items={technologies} />}
  </>;
}

function FlowDetails({ model, summary }: { model: Model; summary: FlowSummary }) {
  const { state, dispatch, view, activeFlow } = model;
  if (model.flowFailure) return <Failed title="Passi non letti" cause={model.flowFailure} retry={model.retry} />;
  return <FlowDetailsContent
    summary={summary}
    detail={activeFlow}
    nameOf={id => thingName(view, id)}
    selectedEdge={state.selectedEdge}
    onSelectEdge={id => dispatch({ type: 'selectEdge', id, keepFlow: true })}
    onFocusNode={id => dispatch({ type: 'select', id })}
    activeProfile={state.profile}
    onSelectProfile={profile => dispatch({ type: 'profile', profile })}
  />;
}

function ScreenFlows({ model, flows }: { model: Model; flows: readonly ScreenFlow[] }) {
  const known = new Set(model.flows.map(item => item.ref));
  const openFlow = (ref: string) => {
    model.dispatch({ type: 'select', id: null });
    model.dispatch({ type: 'flow', ref });
  };
  return <Section title="Flussi della schermata" level={3} icon={<Icon name={FLOW_ICON} />}>
    {flows.length > 0 ? <Listed label="Flussi della schermata" more={MORE.flows} items={flows.map(flow => {
      const meta = [flow.event, flow.site, plural(flow.steps, 'passo', 'passi'), flow.complete ? '' : 'incompleto'].filter(Boolean).join(' · ');
      return <Column gap="xs">
        <Cluster>
          <Text pre>{flow.name}</Text>
          {known.has(flow.ref) && <Button size="sm" variant="ghost" onClick={() => openFlow(flow.ref)}>Apri flusso</Button>}
        </Cluster>
        {meta && <Text variant="note" pre>{meta}</Text>}
      </Column>;
    })} /> : <Text as="p" variant="muted">Nessun flusso collegato a questa schermata.</Text>}
  </Section>;
}

function NodeDetails({ model, thing }: { model: Model; thing: Thing }) {
  const { view, visible } = model;
  if (!view) return null;
  const open = isOpenGroup(thing);
  const node = open ? null : thing;
  const originalName = thing.analysis_name && thing.analysis_name !== thing.name ? thing.analysis_name : null;
  const lines = node?.lines?.filter(Boolean).join('–');
  const related = visible.edges.filter(edge => edge.source === thing.id || edge.target === thing.id);
  const gaps = (view.gaps ?? []).filter(gap => gap.refs?.includes(thing.id));
  const heldCount = open
    ? view.nodes.filter(item => item.group === thing.id).length + view.open.filter(group => group.parent === thing.id).length
    : 0;
  return <>
    {node?.responsibility && <Text as="p" variant="soft">{node.responsibility}</Text>}
    <DescriptionList items={[
      { name: 'Tipo', value: kindOf(thing) },
      node ? { name: 'Posizione', value: node.location === 'external' ? 'esterno' : 'interno' } : null,
      originalName ? { name: 'Nome dell’analisi', value: originalName } : null,
      thing.surface ? { name: 'Superficie', value: SURFACE_LABEL[thing.surface] ?? thing.surface } : null,
      thing.ui_kind ? { name: 'Ruolo UI', value: UI_KIND_LABEL[thing.ui_kind] ?? thing.ui_kind } : null,
      thing.technology ? { name: 'Tecnologia UI', value: thing.technology } : null,
      thing.root ? { name: 'Cartella', value: thing.root, code: true } : null,
      open ? { name: 'Elementi dentro', value: number(heldCount) } : null,
      node && node.kind === 'applicazione' && node.members ? { name: 'Schermate', value: number(node.members.length) } : null,
      node?.passive ? { name: 'ZAP', value: passiveSummary(node.passive) } : null,
      node && node.kind === 'schermata' && node.flows ? { name: 'Flussi', value: number(node.flows.length) } : null,
      lines ? { name: 'Righe', value: lines, code: true } : null,
      node && node.kind === 'file' && node.files[0] ? { name: 'Percorso', value: node.files[0], code: true } : null,
      node && node.kind !== 'file' && node.kind !== 'symbol' && node.files.length > 0 ? { name: 'File assegnati', value: number(node.files.length) } : null,
      node?.status ? { name: 'Stato', value: STATUS_LABEL[node.status] ?? node.status } : null,
      ...sourceFacts(thing),
      node?.freshness ? { name: 'Scheda', value: FRESHNESS_LABEL[node.freshness] ?? node.freshness } : null,
    ]} />
    {node && node.kind === 'schermata' && <ScreenFlows model={model} flows={node.flows ?? []} />}
    {thing.projects && (thing.projects.length > 0 || (thing.other_dependencies ?? 0) > 0) && <Technologies items={thing.projects} others={thing.other_dependencies} />}
    {related.length > 0 && <Section title="Relazioni visibili" level={3} icon={<Icon name="link" />}>
      <Listed label="Relazioni visibili" first={LINKS} more={MORE.links} items={related.map(edge => {
        const outgoing = edge.source === thing.id;
        const summary = [relationCounts(edge.counts), proofLabel(edge.status, edge.conflict, edge.generators)].filter(Boolean).join(' · ');
        return <Text pre>{outgoing ? '→' : '←'} {thingName(view, outgoing ? edge.target : edge.source)} <Text variant="muted">{summary}</Text></Text>;
      })} />
    </Section>}
    {node && ((node.evidence?.length ?? 0) > 0 || !!node.alerts?.length) && <Section title="Evidenze" level={3} icon={<Icon name="quote" />}>
      <Listed label="Evidenze" more={MORE.evidence} items={[
        ...(node.alerts ?? []).map(item => <Text variant="note" pre>{passiveAlert(item)}</Text>),
        ...(node.evidence ?? []).map(item => <Text variant="note" pre>{siteOf(item)}</Text>),
      ]} />
    </Section>}
    {node && node.kind !== 'file' && node.kind !== 'symbol' && node.files.length > 0 && <Section title="File del gruppo" level={3} icon={<Icon name="file" />}>
      <Listed label="File del gruppo" more={MORE.files} items={node.files.map(path => <Text variant="note" pre>{path}</Text>)} />
    </Section>}
    {gaps.length > 0 && <Note tone="warning" announce={false} title="Lacune" items={gaps.map(gapDescription)} />}
  </>;
}

export function Details({ model, open, close }: { model: Model; open: boolean; close: () => void }) {
  const { state, dispatch, view, visible, flows } = model;
  const shown = open ? shownDetails(state) : null;
  const thing = shown === 'node' ? thingById(view, state.selected) : undefined;
  const edge = shown === 'edge' ? visible.edges.find((item, index) => viewEdgeId(item, index) === state.selectedEdge) : undefined;
  const flow = shown === 'flow' ? flows.find(item => item.ref === state.flow) : undefined;
  const head = edge
    ? { title: 'Relazione', name: `${thingName(view, edge.source)} → ${thingName(view, edge.target)}`, icon: 'link' as const }
    : headOf(view, thing, flow);
  const canToggle = thing !== undefined && (isOpenGroup(thing) || opens(thing));
  const toggleAction = canToggle ? (
    <Button size="sm" variant={isOpenGroup(thing) ? 'outline' : 'default'}
      aria-label={`${isOpenGroup(thing) ? 'Chiudi' : 'Apri'} ${nodeName(thing)}`}
      onClick={() => dispatch({ type: 'toggleGroup', id: thing.id, view })}>
      <Icon name="layers" />{isOpenGroup(thing) ? 'Chiudi il gruppo' : 'Apri sul posto'}
    </Button>
  ) : undefined;

  return <Inspector title={head.title} open={open} onOpenChange={next => { if (!next) close(); }} footer={toggleAction}>
    {open && <Column gap="lg" data-selectable="">
      {/* One live region, reading the chosen name alone as selection changes. */}
      <Cluster wrap={false} align="start" aria-live="polite" aria-atomic="true">
        <Mark image={imageOf(thing ? markOf(thing) : undefined)} icon={head.icon} />
        <Column><Heading size="small"><Text pre>{head.name}</Text></Heading></Column>
      </Cluster>
      <ScreenBoundary key={thing?.id ?? (edge ? state.selectedEdge : null) ?? flow?.ref ?? 'project'}>
        {thing ? <NodeDetails model={model} thing={thing} />
          : edge ? <EdgeDetailsContent edge={edge} nameOf={id => thingName(view, id)} />
          : flow ? <FlowDetails model={model} summary={flow} />
          : <ProjectDetails model={model} />}
      </ScreenBoundary>
    </Column>}
  </Inspector>;
}
