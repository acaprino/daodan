// The details of a group of the graph, in the inspector: a few facts beside the preview, all that is known of it on the graph.
import type { ReactNode } from 'react';
import { Badge, Button, Cluster, Column, Icon, Section, Text } from '@acaprino/sigrid/primitives';
import { DescriptionList } from '@acaprino/sigrid/components';
import { EdgeDetailsContent } from '../src/edge-details.tsx';
import { FlowDetailsContent } from '../src/flow-details.tsx';
import { shortEnd } from '../src/flow-steps.ts';
import { FLOW_ICON } from '../src/icons.ts';
import { Fold, FoldedList, List, Listed } from '../src/listed.tsx';
import { Mark } from '../src/mark.tsx';
import { passiveAlert, passiveSummary } from '../src/words.ts';
import { isMoreBlock } from '../src/projection.ts';
import type { FlowSummary } from '../src/projection.ts';
import { Failed, Loading } from '../src/states.tsx';
import { CATEGORY_LABEL, MORE, number } from '../src/words.ts';
import { SiteText } from '../src/site.tsx';
import type { OpenSite } from '../src/site.tsx';
import { canRead, flowPlaces, siteOf as placeOf } from './code.ts';
import { useFrame } from './frame.tsx';
import type { Detail } from './frame.tsx';
import { endName, graphEdgeId, isOpenGroup, markOf, nodeFacts, nodeName, opens, responsibilityOf, thingById } from './graph.ts';
import type { Graph, GraphNode, ScreenFlow, Technology, Thing } from './graph.ts';
import {
  callRows, isProven, perimeter, proofRow, recordedIn, relationRow, relationsOf, screenFlowRows, shortPath, siteOf, stateOf, symbolRows, whatIs,
} from './group.ts';
import type { Row } from './group.ts';
import { short } from './repository.ts';
import { analysisNameOf } from './project.ts';
import { NodeProject, RelatedProject } from './project-screen.tsx';
import { iconOf } from './scene.ts';
import { ctx, isOpenedFile } from './snapshot.ts';
import { model, useModel, useModelSlice, useSymbols } from './use-model.ts';

// The way from a place the run names to its line on the code screen: only where the source can be read (a checkout, not a file opened alone).
export function useOpenSite(): OpenSite | undefined {
  const { go } = useFrame(), readable = useModelSlice(s => ctx(s) !== null && !isOpenedFile(s)), premap = useModelSlice(s => s.premap);
  return readable ? {
    open: text => { const site = placeOf(text); if (site) go(() => model.openCode(site.file, site.line)); },
    can: text => { const site = placeOf(text); return site !== null && canRead({ premap }, site.file); },
  } : undefined;
}

// A flow is followed through the code from its first step written somewhere.
function FlowToCode({ flow }: { flow: string }) {
  const detail = useModelSlice(s => (s.activeFlow && s.activeFlow.flow === flow ? s.activeFlow : null)), onOpenSite = useOpenSite();
  const loading = useModelSlice(s => s.flowLoading), { go } = useFrame();
  const premap = useModelSlice(s => s.premap);
  const first = flowPlaces(detail).find(place => canRead({ premap }, place.site.file));
  if (!onOpenSite) return null;
  return <Button variant="outline" size="sm" loading={loading && !detail} disabled={!first}
    disabledReason={detail ? 'Nessun passo di questo flusso è scritto in un file di questo run.' : 'Lettura del flusso…'}
    onClick={() => first && go(() => model.openCode(first.site.file, first.site.line))}><Icon name="code" />Segui nel codice</Button>;
}

const muted = (text: string): ReactNode => <Text as="p" variant="muted">{text}</Text>;
const GONE = 'Non è più nel grafo di questo run.';

function GroupFacts({ id }: { id: string }) {
  const s = useModel();
  const c = ctx(s), n = s.graph?.nodes.find(item => item.id === id);
  if (!c || !n) return muted(GONE);
  return <Column>
    {muted(`${s.graph?.grouping === 'modules' ? 'Modulo' : 'Cartella'} del grafo di questo run.`)}
    <Text as="p">{responsibilityOf(n)}</Text>
    <Text as="p" variant="note">{nodeFacts(n)}{c.commit ? ` · commit ${short(c.commit)}` : ''}</Text>
  </Column>;
}

const line = ({ name, about }: Row): ReactNode => <><Text pre>{name}</Text>{about && <Text variant="note" pre>{about}</Text>}</>;

// The frameworks and the libraries a group declares, and where.
function Stack({ projects, others = 0 }: { projects: Technology[]; others?: number }) {
  const onOpenSite = useOpenSite();
  return <Section title="Tecnologie" level={3} icon={<Icon name="labels" />}>
    {projects.length > 0 ? <List label="Tecnologie" items={projects.map(project => <>
      <Cluster>
        <Mark image={model.markUrl(project.mark)} icon="package" />
        <Text variant="strong">{project.name}</Text>
        <Badge variant="secondary">{CATEGORY_LABEL[project.category] ?? project.category}</Badge>
      </Cluster>
      {project.evidence.map((at, index) => <SiteText key={index} site={siteOf(at)} onOpen={onOpenSite} />)}
    </>)} /> : muted('Nessun framework o libreria riconosciuti dal registro.')}
    {others > 0 && <Text as="p" variant="note">Altre dipendenze dichiarate: {number(others)}</Text>}
  </Section>;
}

// What is pressed goes with the failure: the focus goes to the section, which stays.
const SYMBOLS = 'group-symbols';
// A file is the lowest node: its symbols and the calls among them are read when its details are.
function FileSymbols({ file }: { file: string }) {
  const found = useSymbols(file);
  const again = () => { model.retrySymbols(file); document.getElementById(SYMBOLS)?.focus({ preventScroll: true }); };
  const symbols = found ? symbolRows(found) : [], calls = found ? callRows(found) : [];
  return <Section id={SYMBOLS} tabIndex={-1} title="Simboli e chiamate" level={3} icon={<Icon name="code" />}>
    {found?.error !== undefined ? <Failed title="Simboli non disponibili." cause={found.error} retry={again} />
      : !found || found.loading ? <Loading label="Lettura dei simboli…" />
      : <>
          {symbols.length > 0 ? <Listed label="Simboli" items={symbols.map(line)} more={MORE.symbols} />
            : muted('Nessun simbolo nell’outline.')}
          {calls.length > 0 ? <Listed label="Chiamate" items={calls.map(line)} more={MORE.calls} />
            : muted('Nessuna chiamata risolta da o verso i suoi simboli.')}
        </>}
  </Section>;
}

// A file of the group, with the relations recorded in it.
function FileRow({ graph, path }: { graph: Graph; path: string }) {
  const rows = recordedIn(graph, path), onOpenSite = useOpenSite();
  return <Fold label={shortPath(path)}>
    <Column>
      <SiteText site={path} onOpen={onOpenSite} />
      <Text variant="strong">Relazioni registrate</Text>
      {rows.length > 0
        ? <Listed label={`Relazioni registrate di ${path}`} items={rows.map(line)} more={MORE.relations} />
        : muted('Nessuna relazione tra gruppi cita questo file.')}
    </Column>
  </Fold>;
}

const FILES = 4;  // how many files of a group are in sight at first
function Files({ graph, n }: { graph: Graph; n: GraphNode }) {
  const onOpenSite = useOpenSite();
  return <Section title="File del gruppo" level={3} icon={<Icon name="file" />}>
    {n.files.slice(0, FILES).map(path => <FileRow key={path} graph={graph} path={path} />)}
    {!n.files.length && muted(n.location === 'external' ? 'Gruppo esterno: nessun file locale.' : 'Nessun file assegnato.')}
    {n.files.length > FILES
      && <FoldedList label={`Tutti i ${number(n.files.length)} file`} items={n.files.map(path => <SiteText site={path} onOpen={onOpenSite} />)} />}
  </Section>;
}

function ScreenFlows({ flows }: { flows: readonly ScreenFlow[] }) {
  const rows = screenFlowRows(flows);
  return <Section title="Flussi della schermata" level={3} icon={<Icon name={FLOW_ICON} />}>
    {rows.length > 0
      ? <Listed label="Flussi della schermata" items={rows.map(line)} more={MORE.flows} />
      : muted('Nessun flusso collegato a questa schermata.')}
  </Section>;
}

const UI_KINDS = new Set(['applicazione', 'schermata', 'dispositivo']);

function GroupDetails({ id }: { id: string }) {
  const graph = useModelSlice(s => s.graph), project = useModelSlice(s => s.project), thing = thingById(graph, id);
  if (!graph || !thing) return muted(GONE);
  const n = isOpenGroup(thing) ? null : thing, evidence = n?.evidence ?? [];
  const originalName = analysisNameOf(project, id, thing.name, thing.analysis_name);
  const related = relationsOf(graph, id), proven = related.filter(isProven);
  const onOpenSite = useOpenSite();
  return <>
    <Column>
      <Cluster>
        <Text variant="muted">{whatIs(thing)}</Text><Badge variant="secondary">{stateOf(thing)}</Badge>
        {n?.manual && <Badge variant="secondary">Modificato a mano</Badge>}
        {n?.conflict && <Badge variant="secondary" tone="warning">In conflitto</Badge>}
      </Cluster>
      {n && <Text as="p">{responsibilityOf(n)}</Text>}
    </Column>
    <Section title="Perimetro" level={3} icon={<Icon name="graph" />}>
      <DescriptionList aria-label="Perimetro" items={perimeter(graph, thing, originalName)} />
      {related.length > 0
        && <FoldedList label={`Relazioni del gruppo (${number(related.length)})`} items={related.map(edge => line(relationRow(graph, id, edge)))} />}
      {proven.length > 0
        && <FoldedList label={`Prove delle chiamate (${number(proven.length)})`} items={proven.map(edge => line(proofRow(graph, edge)))} />}
    </Section>
    {n && !isMoreBlock(n) && <NodeProject id={n.id} name={n.name} description={n.responsibility ?? ''} analysisName={originalName} />}
    {n && n.kind === 'schermata' && <ScreenFlows flows={n.flows ?? []} />}
    {thing.projects && <Stack projects={thing.projects} others={thing.other_dependencies} />}
    {thing.kind === 'file' && <FileSymbols file={id} />}
    {n && <Section title="Evidenze" level={3} icon={<Icon name="quote" />}>
      {n.passive && <Text>ZAP · {passiveSummary(n.passive)}</Text>}
      {evidence.length > 0 || !!n.alerts?.length
        ? <Listed label="Evidenze" items={[
          ...(n.alerts ?? []).map(item => <Text variant="note" pre>{passiveAlert(item)}</Text>),
          ...evidence.map(at => <SiteText site={siteOf(at)} onOpen={onOpenSite} />),
        ]} more={MORE.evidence} />
        : !n.passive && muted('Nessuna evidenza dichiarata.')}
    </Section>}
    {n && n.kind !== 'symbol' && !UI_KINDS.has(n.kind) && <Files graph={graph} n={n} />}
  </>;
}

// Opens the group in place, or closes it: one button, which keeps the focus.
function GroupToggle({ id }: { id: string }) {
  const graph = useModelSlice(s => s.graph), loading = useModelSlice(s => s.graphLoading), thing = thingById(graph, id);
  const open = thing !== undefined && isOpenGroup(thing);
  return <Button size="sm" variant={open ? 'outline' : 'default'} loading={loading} disabled={!thing} onClick={() => model.toggleGroup(id)}>
    <Icon name="layers" />{open ? 'Chiudi il gruppo' : 'Apri sul posto'}
  </Button>;
}

const GROUP = 'graph.group';
function ThingName({ id, fallback }: { id: string; fallback: string }) {
  const thing = useModelSlice(s => thingById(s.graph, id));
  return <>{thing ? nodeName(thing) : fallback}</>;
}
const face = (thing: Thing) => ({
  id: GROUP, key: thing.id, title: 'Dettaglio del gruppo', icon: iconOf(thing), name: <ThingName id={thing.id} fallback={nodeName(thing)} />,
  image: model.markUrl(markOf(thing)),
});
// Beside the preview.
export const groupDetail = (n: GraphNode, footer?: ReactNode): Detail => ({ ...face(n), content: <GroupFacts id={n.id} />, footer });
// On the graph.
export const graphDetail = (thing: Thing): Detail =>
  ({ ...face(thing), content: <GroupDetails id={thing.id} />, footer: (isOpenGroup(thing) || opens(thing)) && <GroupToggle id={thing.id} /> });
// The group the details are of.
export const groupOf = (detail: Detail | null): string | null => (detail?.id === GROUP ? detail.key ?? null : null);

function EdgeDetails({ id }: { id: string }) {
  const graph = useModelSlice(s => s.graph), onOpenSite = useOpenSite();
  const edge = graph?.edges.find((item, index) => graphEdgeId(item, index) === id);
  if (!graph || !edge) return muted(GONE);
  return <>
    <EdgeDetailsContent edge={edge} nameOf={ref => endName(graph, ref)} onOpenSite={onOpenSite} />
    {!!edge.relations?.length && <Fold label="Cronologia della relazione">
      <RelatedProject label="Relazione" items={edge.relations.map(value => ({ value, label: value }))} />
    </Fold>}
  </>;
}

const EDGE = 'graph.edge';
export const edgeDetail = (graph: Graph, id: string): Detail | null => {
  const edge = graph.edges.find((item, index) => graphEdgeId(item, index) === id);
  if (!edge) return null;
  return {
    id: EDGE, key: id, title: 'Relazione', icon: 'link',
    name: `${endName(graph, edge.source)} → ${endName(graph, edge.target)}`,
    content: <EdgeDetails id={id} />,
  };
};
export const edgeOf = (detail: Detail | null): string | null => (detail?.id === EDGE ? detail.key ?? null : null);

function AppFlowDetails({ summary }: { summary: FlowSummary }) {
  const graph = useModelSlice(s => s.graph);
  const activeFlow = useModelSlice(s => s.activeFlow);
  const flowEdge = useModelSlice(s => s.flowEdge);
  const graphProfile = useModelSlice(s => s.kept.graphProfile), onOpenSite = useOpenSite();
  const detail = activeFlow && activeFlow.flow === summary.ref ? activeFlow : null;
  const nameOf = (id: string) => {
    const thing = thingById(graph, id);
    return thing ? nodeName(thing) : shortEnd(id);
  };
  return <><FlowDetailsContent
    summary={summary}
    detail={detail}
    nameOf={nameOf}
    selectedEdge={flowEdge}
    onSelectEdge={model.selectFlowEdge}
    onFocusNode={id => {
      model.selectFlowEdge(null);
      model.selectNode(id);
    }}
    activeProfile={graphProfile}
    onSelectProfile={profile => model.keep({ graphProfile: profile })}
    onOpenSite={onOpenSite}
  />
    <Fold label="Cronologia del flusso">
      <RelatedProject label="Flusso" items={[{ value: summary.ref, label: summary.ref }]} />
    </Fold>
  </>;
}

const FLOW = 'graph.flow';
export const flowDetail = (summary: FlowSummary): Detail => ({
  id: FLOW, key: summary.ref, title: 'Flusso', icon: FLOW_ICON, name: summary.name,
  content: <AppFlowDetails summary={summary} />, footer: <FlowToCode flow={summary.ref} />,
});
export const flowOf = (detail: Detail | null): string | null => (detail?.id === FLOW ? detail.key ?? null : null);
