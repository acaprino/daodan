// The graph as it takes shape: its groups and relations on the canvas, which lays them out, and the details of the one chosen.
import { memo, useCallback, useMemo } from 'react';
import { Button, Cluster, Column, Icon, Text } from '@acaprino/sigrid/primitives';
import { useMedia } from '@acaprino/sigrid';
import { GraphCanvas, GraphLegend } from '@acaprino/sigrid/graph';
import { Loading } from '../src/states.tsx';
import { useFrame } from './frame.tsx';
import { buildCounts } from './graph.ts';
import type { Graph } from './graph.ts';
import { groupDetail, groupOf } from './group-details.tsx';
import { buildStatus } from './notices.ts';
import { KEY } from '../src/lines.ts';
import { sceneOf } from './scene.ts';
import { complete } from './snapshot.ts';
import { GraphFailed, NoGroups } from './states.tsx';
import { model, useModel } from './use-model.ts';
import { useNarrow } from './work.tsx';

// Drawn again when the graph or the choice is another: an event of the run, which draws the screen again, does not touch the canvas.
const Canvas = memo(function Canvas({ graph, selected, onSelect }: { graph: Graph; selected: string | null; onSelect: (id: string | null) => void }) {
  const direction = useMedia('(width < 850px)') ? 'down' : 'right';
  const scene = useMemo(() => sceneOf(graph, model.markUrl), [graph]), narrow = useNarrow();  // a phone has no foot for the key
  return <>
    <GraphCanvas aria-label="Costruzione del grafo" model="graph" fill colored animated nodes={scene.nodes} edges={scene.edges} direction={direction}
      layoutKey={`${direction}|${scene.key}`} selected={selected} onSelect={onSelect} />
    {narrow && <GraphLegend aria-label={KEY} entries={scene.legend} />}
  </>;
});

function Drawing({ graph }: { graph: Graph }) {
  const { detail, show, close, go } = useFrame();
  const selected = groupOf(detail);
  const choose = useCallback((id: string | null) => {
    const n = graph.nodes.find(item => item.id === id);
    if (n) show(groupDetail(n, <Button variant="outline" size="sm" onClick={() => go(() => model.showNode(n.id))}><Icon name="graph" />Apri nel grafo</Button>));
    else if (selected !== null) close();
  }, [graph, selected, show, close, go]);
  return <Canvas graph={graph} selected={selected} onSelect={choose} />;
}

export function Preview() {
  const s = useModel();
  const graph = s.graph;
  return <Column fill gap="xs">
    {s.graphError ? !complete(s) && <GraphFailed />
      : !graph ? <Loading label="Lettura del grafo…" />
      : graph.nodes.length ? <Drawing graph={graph} />
      : <NoGroups />}
    {!complete(s) && <Cluster pad="xs"><Text variant="note">{buildCounts(graph)} · {buildStatus(s)}</Text></Cluster>}
  </Column>;
}
