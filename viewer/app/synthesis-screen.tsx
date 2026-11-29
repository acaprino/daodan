// The last step: the graph as it takes shape, then what it holds and what in it is not sure or is missing, the paths by entry, and what
// is missing from the picture.
import type { ReactNode } from 'react';
import { Button, Cell, Cluster, Column, Icon, Section, Split, Text, ToggleGroup, ToggleGroupItem } from '@acaprino/sigrid/primitives';
import { DescriptionList, Empty, ItemList, ItemRow } from '@acaprino/sigrid/components';
import { DataTable } from '@acaprino/sigrid/table';
import type { DataColumn } from '@acaprino/sigrid/table';
import { Listed } from '../src/listed.tsx';
import { Mark } from '../src/mark.tsx';
import { Failed, Loading } from '../src/states.tsx';
import { MORE, plural } from '../src/words.ts';
import { ExplorerLink } from './explorer-link.tsx';
import { useFrame } from './frame.tsx';
import type { Detail } from './frame.tsx';
import { endName, graphVerdict, isUncertain, markOf, nodeFacts, nodeName, relationWords } from './graph.ts';
import type { Graph, GraphEdge } from './graph.ts';
import { Paths } from './paths-section.tsx';
import { gapRows } from './plan.ts';
import type { GapRow } from './plan.ts';
import { Preview } from './preview.tsx';
import { PROVENANCE } from './provenance.tsx';
import { complete, ctx } from './snapshot.ts';
import { iconOf } from './scene.ts';
import { GraphFailed, MapNote } from './states.tsx';
import { model, useModel } from './use-model.ts';
import { Board, Rest, useChosen, Verdict } from './work.tsx';

// The largest groups, to start from: the one pressed is shown on the graph.
function Starts({ graph }: { graph: Graph }) {
  const { go } = useFrame();
  const largest = [...graph.nodes].sort((a, b) => b.files.length - a.files.length).slice(0, 3);
  return <Section title="Da dove cominciare" level={3} icon={<Icon name="layers" />}>
    {!largest.length ? <Text as="p" variant="muted">Nessun gruppo nel grafo.</Text>
      : <ItemList aria-label="Da dove cominciare">{largest.map(n =>
        <ItemRow key={n.id} title={nodeName(n)} wrapTitle leading={<Mark image={model.markUrl(markOf(n))} icon={iconOf(n)} />} description={n.responsibility}
          facts={[{ text: nodeFacts(n) }]} onClick={() => go(() => model.showNode(n.id))} />)}</ItemList>}
  </Section>;
}

const FIRST = 3;  // beside a canvas that fills, the page is as tall as this pane
const relationName = (graph: Graph, edge: GraphEdge) => `${endName(graph, edge.source)} → ${endName(graph, edge.target)}`;
const relationDetail = (graph: Graph, edge: GraphEdge, key: string): Detail => ({ id: 'synthesis.relation', key, title: 'Collegamento incerto', icon: 'link', name: relationName(graph, edge),
  content: <Column gap="lg">
    <Text as="p">Il codice non basta a dire quale sia la destinazione: si vede quando il programma gira, nel passo Esecuzione.</Text>
    <DescriptionList items={[{ name: 'Che cosa', value: relationWords(edge) }]} />
    {edge.evidence.length > 0 && <Listed label="Dove" more={MORE.evidence} items={edge.evidence.map(at => <Text mono>{at.path}{at.line ? `:${at.line}` : ''}</Text>)} />}
  </Column> });

function Uncertain({ graph }: { graph: Graph }) {
  const { show } = useFrame();
  const edges = graph.edges.filter(isUncertain), rest = edges.length - FIRST;
  if (!edges.length) return null;
  return <Section title="Collegamenti incerti" level={3} icon={<Icon name="alert" />}>
    <ItemList aria-label="Collegamenti incerti">{edges.slice(0, FIRST).map((edge, index) =>
      <ItemRow key={index} title={relationName(graph, edge)} wrapTitle description={relationWords(edge)} onClick={() => show(relationDetail(graph, edge, String(index)))} />)}</ItemList>
    {rest > 0 && <Text as="p" variant="note">{MORE.uncertain(rest)} sul grafo, tratteggiati.</Text>}
  </Section>;
}

const GAP_COLUMNS: readonly DataColumn<GapRow>[] = [
  { id: 'what', header: 'Che cosa', sortValue: row => row.what, cell: row => <Text variant="strong">{row.what}</Text> },
  { id: 'detail', header: 'Dettaglio', grow: true, cell: row => <Text truncate>{row.detail}</Text> },
];
function Missing({ rows }: { rows: GapRow[] }) {
  const { show, detail } = useFrame();
  return <Cell grow><DataTable aria-label="Che cosa manca" columns={GAP_COLUMNS} rows={rows} rowId={row => row.line} fill
    current={detail?.id === 'synthesis.gap' ? detail.key : null} empty={<Empty title="Nessuna informazione mancante" />}
    onRowPress={row => show({ id: 'synthesis.gap', key: row.line, title: 'Informazione mancante', icon: 'alert', name: row.what, content: <Text as="p" pre>{row.detail}</Text> })} /></Cell>;
}

const TABS = { tab: 'graph' };
function Result() {
  const s = useModel();
  const { show } = useFrame();
  const [{ tab }, choose] = useChosen('assemble_graph', TABS);
  const { graph, graphError } = s;
  const gaps = gapRows(s), verdict = graph && graphVerdict(graph, gaps.length);
  const pages: Record<string, ReactNode> = {
    graph: <Board name="graph" startLabel="Quadro" endLabel="Grafo" size={280} start={graph && <><Starts graph={graph} /><Uncertain graph={graph} /></>}><Preview /></Board>,
    paths: <Rest label="Area dei percorsi"><Paths /></Rest>,
    gaps: <Missing rows={gaps} />,
  };
  return <>
    <MapNote />
    {graphError ? <GraphFailed /> : !verdict && <Loading label="Lettura del grafo…" />}
    {verdict && <Verdict tone={verdict.sure ? 'success' : 'warning'} title={verdict.title}
      action={gaps.length > 0 && tab !== 'gaps' && <Button variant="outline" size="sm" onClick={() => choose({ tab: 'gaps' })}>Vedi che cosa manca</Button>}>
      {!verdict.sure && 'Un collegamento incerto può essere sbagliato; ogni informazione mancante è un pezzo che il grafo non mostra.'}</Verdict>}
    <Split>
      <ToggleGroup aria-label="Che cosa mostra" value={tab} onValueChange={next => choose({ tab: next })}>
        <ToggleGroupItem value="graph">Grafo</ToggleGroupItem>
        <ToggleGroupItem value="paths">Percorsi</ToggleGroupItem>
        <ToggleGroupItem value="gaps">Che cosa manca</ToggleGroupItem>
      </ToggleGroup>
      <Cluster>
        <Button variant="ghost" size="sm" onClick={() => show(PROVENANCE)}><Icon name="info" />Provenienza</Button>
        <ExplorerLink />
      </Cluster>
    </Split>
    {pages[tab] ?? pages.graph}
  </>;
}

export function SynthesisResult() {
  const s = useModel();
  if (!ctx(s)) return null;
  if (complete(s)) return <Result />;
  return <>
    <Split>
      <Text variant="muted">Il grafo cresce mentre l’analisi va avanti: percorsi e informazioni mancanti si leggono quando è conclusa.</Text>
      <ExplorerLink />
    </Split>
    <Preview />
  </>;
}
