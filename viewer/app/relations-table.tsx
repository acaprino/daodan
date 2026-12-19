// The relations of a graph as a list, in the place of its drawing, for who reads it better or cannot see it; and one of them in the
// details, with what proves it.
import { useEffect, useMemo } from 'react';
import { Button, Cell, Cluster, Column, Icon, Text } from '@acaprino/sigrid/primitives';
import { DescriptionList, Empty } from '@acaprino/sigrid/components';
import { DataTable } from '@acaprino/sigrid/table';
import type { DataColumn } from '@acaprino/sigrid/table';
import { Listed } from '../src/listed.tsx';
import { MORE, relationCounts } from '../src/words.ts';
import { useFrame } from './frame.tsx';
import type { Detail } from './frame.tsx';
import { endName, graphEdgeId, isUncertain, nodeName, proofName } from './graph.ts';
import type { Graph, GraphEdge } from './graph.ts';
import { siteOf } from './group.ts';
import { SiteText } from '../src/site.tsx';
import { edgeDetail, edgeOf, useOpenSite } from './group-details.tsx';
import { model } from './use-model.ts';
import { useColumns, useTight } from './work.tsx';

const RELATION = 'relation';
// The first place a relation is written, and how many more: «web/api.ts:4 +2».
const whereOf = (edge: GraphEdge) => (edge.evidence.length ? `${siteOf(edge.evidence[0])}${edge.evidence.length > 1 ? ` +${edge.evidence.length - 1}` : ''}` : '');
export const relationName = (graph: Graph, edge: GraphEdge) => `${endName(graph, edge.source)} → ${endName(graph, edge.target)}`;

function RelationDetails({ edge, id }: { edge: GraphEdge; id: string }) {
  const { go, show } = useFrame(), onOpenSite = useOpenSite();
  const draw = () => {
    const { graph, kept } = model.snapshot();
    const next = graph && edgeDetail(graph, id);
    if (!next) return;
    go(() => {
      model.selectFlow(null);
      if (kept.screen === 'graph') model.keep({ graphList: false });
      else {
        model.keep({ graphOpen: [], natures: [], graphProfile: null, graphKind: 'all', graphSearch: '' });
        model.showFullGraph();
      }
      show(next);
    });
  };
  return <Column gap="lg">
    {isUncertain(edge) && <Text as="p">Il codice non basta a dire quale sia la destinazione: si vede quando il programma gira, nel passo Esecuzione.</Text>}
    <DescriptionList items={[{ name: 'Che cosa', value: relationCounts(edge.counts) }, { name: 'Prova', value: proofName(edge) }]} />
    {edge.evidence.length > 0 && <Listed label="Dove" more={MORE.evidence} items={edge.evidence.map(at => <SiteText site={siteOf(at)} onOpen={onOpenSite} />)} />}
    <Cluster><Button variant="outline" size="sm" onClick={draw}><Icon name="graph" />Mostra nel grafo</Button></Cluster>
  </Column>;
}
export const relationDetail = (graph: Graph, edge: GraphEdge, key: string): Detail => ({ id: RELATION, key, title: isUncertain(edge) ? 'Relazione incerta' : 'Relazione',
  icon: 'link', name: relationName(graph, edge), content: <RelationDetails edge={edge} id={key} /> });

type Row = { id: string; from: string; to: string; what: string; where: string; proof: string; edge: GraphEdge };
const COLUMNS: readonly DataColumn<Row>[] = [
  { id: 'from', header: 'Da', sortValue: row => row.from.toLowerCase(), cell: row => <Text variant="strong">{row.from}</Text> },
  { id: 'to', header: 'A', sortValue: row => row.to.toLowerCase(), cell: row => row.to },
  { id: 'what', header: 'Che cosa', sortValue: row => row.what, cell: row => <Text variant="soft">{row.what}</Text> },
  // Where it is written: what tells apart two relations between the same groups.
  { id: 'where', header: 'Dove', sortValue: row => row.where, cell: row => <Text variant="soft" pre>{row.where}</Text> },
  { id: 'proof', header: 'Prova', sortValue: row => row.proof, cell: row => <Text tone={isUncertain(row.edge) ? 'warning' : undefined}>{row.proof}</Text> },
];

export function RelationsTable({ graph, edges }: { graph: Graph; edges: readonly GraphEdge[] }) {
  const { show, detail, close } = useFrame();
  const current = detail?.id === RELATION ? detail.key : edgeOf(detail);
  useEffect(() => {
    if (current != null && !edges.some((edge, index) => graphEdgeId(edge, index) === current)) close();
  }, [current, edges, close]);
  const tight = useTight(), columns = useColumns(COLUMNS, ['from', 'to']);
  const rows = useMemo(() => {
    const names = new Map<string, string>();
    for (const node of graph.nodes) if (!names.has(node.id)) names.set(node.id, nodeName(node));
    for (const group of graph.open) if (group.name && !names.has(group.id)) names.set(group.id, group.name);
    const nameOf = (id: string) => names.get(id) ?? id;
    return edges.map((edge, index): Row => ({
      id: graphEdgeId(edge, index), from: nameOf(edge.source), to: nameOf(edge.target),
      what: relationCounts(edge.counts), where: whereOf(edge), proof: proofName(edge), edge,
    }));
  }, [graph, edges]);
  return <Column fill={!tight} pad="lg">
    <Cell grow><DataTable aria-label="Relazioni" columns={columns} rows={rows} rowId={row => row.id} fill virtual={!tight}
      current={current ?? null} empty={<Empty title="Nessuna relazione" />} onRowPress={row => show(relationDetail(graph, row.edge, row.id))} /></Cell>
  </Column>;
}
