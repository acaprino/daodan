// The last step: the graph, which has all the room of the page; beside it, by a switch of its header, the paths by entry and what is
// missing. What it holds, what in it is not sure and where to start are in the drawer of the step (`step-tools.tsx`).
import { Button, Cell, Column, Icon, Section, Text, ToggleGroup, ToggleGroupItem } from '@acaprino/sigrid/primitives';
import { Empty, ItemList, ItemRow } from '@acaprino/sigrid/components';
import { DataTable } from '@acaprino/sigrid/table';
import type { DataColumn } from '@acaprino/sigrid/table';
import { Mark } from '../src/mark.tsx';
import { MORE } from '../src/words.ts';
import { ExplorerLink } from './explorer-link.tsx';
import { useFrame } from './frame.tsx';
import { graphEdgeId, isUncertain, markOf, nodeFacts, nodeName, relationWords } from './graph.ts';
import type { Graph } from './graph.ts';
import { Paths } from './paths-section.tsx';
import { gapRows } from './plan.ts';
import type { GapRow } from './plan.ts';
import { Preview } from './preview.tsx';
import { PROVENANCE } from './provenance.tsx';
import { relationDetail, relationName, RelationsTable } from './relations-table.tsx';
import { complete, ctx } from './snapshot.ts';
import { iconOf } from './scene.ts';
import { GraphFailed } from './states.tsx';
import { model, useModel, useModelSlice } from './use-model.ts';
import { ListButton, Rest, useChosen, useTight, WholeButton } from './work.tsx';

const STEP = 'assemble_graph';
const TABS = { tab: 'graph' };

// The largest groups, to start from: the one pressed is shown on the graph.
function Starts({ graph }: { graph: Graph }) {
  const { go } = useFrame();
  const largest = [...graph.nodes].sort((a, b) => b.files.length - a.files.length).slice(0, 3);
  return <Section title="Da dove cominciare" level={3} icon={<Icon name="layers" />}>
    {!largest.length ? <Text as="p" variant="muted">Nessun gruppo nel grafo.</Text>
      : <ItemList flush aria-label="Da dove cominciare">{largest.map(n =>
        <ItemRow key={n.id} title={nodeName(n)} wrapTitle leading={<Mark image={model.markUrl(markOf(n))} icon={iconOf(n)} />} description={n.responsibility}
          facts={[{ text: nodeFacts(n) }]} onClick={() => go(() => model.showNode(n.id))} />)}</ItemList>}
  </Section>;
}

const FIRST = 12;
function Uncertain({ graph }: { graph: Graph }) {
  const { show } = useFrame();
  const edges = graph.edges
    .map((edge, index) => ({ edge, id: graphEdgeId(edge, index) }))
    .filter(({ edge }) => isUncertain(edge));
  const rest = edges.length - FIRST;
  if (!edges.length) return null;
  return <Section title="Collegamenti incerti" level={3} icon={<Icon name="alert" />}>
    <ItemList flush aria-label="Collegamenti incerti">{edges.slice(0, FIRST).map(({ edge, id }) =>
      <ItemRow key={id} title={relationName(graph, edge)} wrapTitle description={relationWords(edge)} onClick={() => show(relationDetail(graph, edge, id))} />)}</ItemList>
    {rest > 0 && <Text as="p" variant="note">{MORE.uncertain(rest)} sul grafo, tratteggiate.</Text>}
  </Section>;
}

// In the drawer of the step, after what came out of it.
export function GraphPicture() {
  const s = useModel();
  const { show } = useFrame();
  return s.graph && complete(s) && <>
    <Starts graph={s.graph} />
    <Uncertain graph={s.graph} />
    <Cell align="start"><Button variant="ghost" size="sm" onClick={() => show(PROVENANCE)}><Icon name="info" />Provenienza</Button></Cell>
  </>;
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

// In the header of the step: what the page shows, the map on its own page, and the graph alone in the window.
export function GraphTools() {
  const done = useModelSlice(complete), hasGraph = useModelSlice(s => Boolean(s.graph && !s.graphError));
  const whole = useModelSlice(s => s.kept.graphWhole);
  const [{ tab }, choose] = useChosen(STEP, TABS);
  const onGraph = !done || tab === 'graph';
  return <>
    <ToggleGroup aria-label="Che cosa mostra" value={done ? tab : 'graph'} onValueChange={next => choose({ tab: next })}>
      <ToggleGroupItem value="graph">Grafo</ToggleGroupItem>
      <ToggleGroupItem value="paths" disabled={!done}>Percorsi</ToggleGroupItem>
      <ToggleGroupItem value="gaps" disabled={!done}>Che cosa manca</ToggleGroupItem>
    </ToggleGroup>
    <ListButton disabled={!done || !onGraph || !hasGraph} />
    <ExplorerLink small disabled={!done} />
    <WholeButton disabled={!whole && (!onGraph || !hasGraph)} />
  </>;
}

export function SynthesisResult() {
  const s = useModel();
  const [{ tab }] = useChosen(STEP, TABS), tight = useTight();
  if (!ctx(s)) return null;
  if (complete(s) && tab === 'paths') return <Column fill={!tight} pad="lg"><Rest label="Area dei percorsi"><Paths /></Rest></Column>;
  if (complete(s) && tab === 'gaps') return <Column fill pad="lg"><Missing rows={gapRows(s)} /></Column>;
  if (s.graphError && complete(s)) return <Column pad="lg"><GraphFailed /></Column>;
  return s.graph && complete(s) && s.kept.graphList ? <RelationsTable graph={s.graph} edges={s.graph.edges} /> : <Preview />;
}
