// The relations of a graph as a list, in the place of its drawing, for who reads it better or cannot see it; and one of them in the
// details, with what proves it.
import { Button, Cell, Cluster, Column, Icon, Text } from '@acaprino/sigrid/primitives';
import { DescriptionList, Empty } from '@acaprino/sigrid/components';
import { DataTable } from '@acaprino/sigrid/table';
import type { DataColumn } from '@acaprino/sigrid/table';
import { Listed } from '../src/listed.tsx';
import { MORE, plural, relationCounts } from '../src/words.ts';
import { useFrame } from './frame.tsx';
import type { Detail } from './frame.tsx';
import { endName, isUncertain, proofName } from './graph.ts';
import type { Graph, GraphEdge } from './graph.ts';
import { siteOf } from './group.ts';
import { model } from './use-model.ts';
import { useColumns, useTight } from './work.tsx';

const RELATION = 'relation';
export const relationName = (graph: Graph, edge: GraphEdge) => `${endName(graph, edge.source)} → ${endName(graph, edge.target)}`;

function RelationDetails({ edge }: { edge: GraphEdge }) {
  const { go } = useFrame();
  return <Column gap="lg">
    {isUncertain(edge) && <Text as="p">Il codice non basta a dire quale sia la destinazione: si vede quando il programma gira, nel passo Esecuzione.</Text>}
    <DescriptionList items={[{ name: 'Che cosa', value: relationCounts(edge.counts) }, { name: 'Prova', value: proofName(edge) }]} />
    {edge.evidence.length > 0 && <Listed label="Dove" more={MORE.evidence} items={edge.evidence.map(at => <Text mono>{siteOf(at)}</Text>)} />}
    <Cluster><Button variant="outline" size="sm" onClick={() => go(() => model.showNode(edge.source))}><Icon name="graph" />Mostra nel grafo</Button></Cluster>
  </Column>;
}
export const relationDetail = (graph: Graph, edge: GraphEdge, key: string): Detail => ({ id: RELATION, key, title: isUncertain(edge) ? 'Collegamento incerto' : 'Collegamento',
  icon: 'link', name: relationName(graph, edge), content: <RelationDetails edge={edge} /> });

type Row = { id: string; from: string; to: string; what: string; proof: string; edge: GraphEdge };
const COLUMNS: readonly DataColumn<Row>[] = [
  { id: 'from', header: 'Da', grow: true, sortValue: row => row.from.toLowerCase(), cell: row => <Text variant="strong" truncate>{row.from}</Text> },
  { id: 'to', header: 'A', sortValue: row => row.to.toLowerCase(), cell: row => row.to },
  { id: 'what', header: 'Che cosa', sortValue: row => row.what, cell: row => <Text variant="soft">{row.what}</Text> },
  { id: 'proof', header: 'Prova', sortValue: row => row.proof, cell: row => <Text tone={isUncertain(row.edge) ? 'warning' : undefined}>{row.proof}</Text> },
];

export function RelationsTable({ graph, edges }: { graph: Graph; edges: readonly GraphEdge[] }) {
  const { show, detail } = useFrame();
  const tight = useTight(), columns = useColumns(COLUMNS, ['from', 'to']);
  const rows = edges.map((edge, index): Row => ({ id: String(index), from: endName(graph, edge.source), to: endName(graph, edge.target),
    what: relationCounts(edge.counts), proof: proofName(edge), edge }));
  return <Column fill={!tight} pad="lg">
    <Text variant="note" aria-live="polite">{plural(rows.length, 'collegamento', 'collegamenti')}</Text>
    <Cell grow><DataTable aria-label="Collegamenti" columns={columns} rows={rows} rowId={row => row.id} fill virtual={!tight}
      current={detail?.id === RELATION ? detail.key : null} empty={<Empty title="Nessun collegamento" />} onRowPress={row => show(relationDetail(graph, row.edge, row.id))} /></Cell>
  </Column>;
}
