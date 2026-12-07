// The overview's own reading of the run: how many things there are, how sure the relations are, what kinds they are of, and the
// groups the most relations go through. Pure counts over the graph the server gives.
import { LINK_LABEL } from '../src/words.ts';
import { isUncertain, nodeName } from './graph.ts';
import type { PieSlice } from '@acaprino/sigrid/chart';
import { LINES } from '../src/lines.ts';
import type { Graph } from './graph.ts';
import type { Premap } from './snapshot.ts';

export type Share = { name: string; value: number; hue?: PieSlice['hue'] };

// The relations by what proves them: the code alone, an execution that saw them, or not enough. Each in the colour its line has in
// the graph's key (`LINES`): the muted ink, the accent's blue, the warning's amber; so one kind keeps one colour across the views.
export function proofShares(graph: Graph): Share[] {
  const uncertain = graph.edges.filter(isUncertain).length;
  const observed = graph.edges.filter(edge => !isUncertain(edge) && edge.status === 'observed').length;
  const shares: Share[] = [
    { name: 'Dal codice', value: graph.edges.length - uncertain - observed, hue: 'slate' },
    { name: LINES.observed.label, value: observed, hue: 'blue' },
    { name: LINES.uncertain.label, value: uncertain, hue: 'amber' },
  ];
  return shares.filter(share => share.value > 0);
}

// What the relations do, by how many times each kind is counted, the most first.
export function kindShares(graph: Graph): Share[] {
  const counts = new Map<string, number>();
  for (const edge of graph.edges) for (const [kind, count] of Object.entries(edge.counts)) counts.set(kind, (counts.get(kind) ?? 0) + count);
  return [...counts].map(([kind, value]) => ({ name: LINK_LABEL[kind] ?? kind, value })).sort((a, b) => b.value - a.value || a.name.localeCompare(b.name, 'it'));
}

// The groups the most relations enter or leave: where a reading of the system starts. The degree is counted in relations (lines of
// the graph), not in the calls each one sums.
export type Hub = { id: string; name: string; incoming: number; outgoing: number; files: number; external: boolean; mark?: string | null };
export function hubs(graph: Graph, first = 6): Hub[] {
  const degree = new Map<string, { incoming: number; outgoing: number }>();
  const of = (id: string) => { let found = degree.get(id); if (!found) degree.set(id, found = { incoming: 0, outgoing: 0 }); return found; };
  for (const edge of graph.edges) { of(edge.source).outgoing += 1; of(edge.target).incoming += 1; }
  return graph.nodes.filter(node => degree.has(node.id))
    .map(node => ({ id: node.id, name: nodeName(node), ...degree.get(node.id)!, files: node.files.length, external: node.location === 'external', mark: node.mark }))
    .sort((a, b) => (b.incoming + b.outgoing) - (a.incoming + a.outgoing) || a.name.localeCompare(b.name, 'it'))
    .slice(0, first);
}

// The lines of code by language, the most first: the bars of the overview.
export function languageLines(premap: Premap | null, first = 8): { language: string; righe: number }[] {
  const lines = new Map<string, number>();
  for (const file of premap?.files ?? []) if (file.language && file.lines) lines.set(file.language, (lines.get(file.language) ?? 0) + file.lines);
  return [...lines].map(([language, righe]) => ({ language, righe })).sort((a, b) => b.righe - a.righe || a.language.localeCompare(b.language, 'it')).slice(0, first);
}
