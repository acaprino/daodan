// The kinds of line of the two graphs, in the order of their key: a kind has one look, on the canvas and in the key.
import type { GraphEdge, GraphLegendEntry } from '@acaprino/sigrid/graph';
import { FAMILIES, FAMILY_COLOR, familyOf } from './kinds.ts';
import type { Family } from './kinds.ts';
import type { FlowEdge, ViewEdge } from './projection.ts';

type Look = Pick<GraphLegendEntry, 'label' | 'style' | 'tone' | 'flow'>;
type LineKind = 'relation' | 'data' | 'flow' | 'uncertainFlow' | 'observed' | 'uncertain';
export const LINES: Record<LineKind, Look> = {
  relation: { label: 'Relazioni', style: 'solid', tone: 'default' },
  data: { label: 'Collegamenti di dati', style: 'dashed', tone: 'default' },
  flow: { label: 'Flusso seguito', style: 'solid', tone: 'accent', flow: true },  // the followed flow runs along its lines
  uncertainFlow: { label: 'Flusso con prova insufficiente', style: 'dashed', tone: 'warning', flow: true },
  observed: { label: 'Osservata in esecuzione', style: 'solid', tone: 'accent' },
  uncertain: { label: 'Prova insufficiente', style: 'dashed', tone: 'warning' },
};

// The name of the key under a graph, for screen readers: it names the kinds of thing and of line.
export const KEY = 'Tipi di nodo e di linea';

export type KeyLine = LineKind | Family;
export const flowKindOf = (edge: FlowEdge): LineKind => edge.uncertain ? 'uncertainFlow' : 'flow';

// A warning keeps its dash and tone even when the followed flow runs along it.
export function keyLineOf(edge: Pick<ViewEdge, 'status' | 'conflict' | 'families'>, onPath = false): KeyLine {
  if (edge.conflict || edge.status === 'uncertain') return onPath ? 'uncertainFlow' : 'uncertain';
  if (onPath) return 'flow';
  return edge.status === 'observed' ? 'observed' : familyOf(edge) ?? 'relation';
}

const isKind = (line: KeyLine): line is LineKind => line in LINES;

// The canvas and key share the same look, but the line carries its own words.
export function lookOf(line: KeyLine): Pick<GraphEdge, 'style' | 'tone' | 'color' | 'flow'> {
  const { label, ...look } = LINES[isKind(line) ? line : 'relation'];
  return isKind(line) ? look : { ...look, color: FAMILY_COLOR[line] };
}

// The families first, then the kinds; beside the families a plain relation is one of several families or of none.
export function legendOf(lines: readonly KeyLine[]): GraphLegendEntry[] {
  const count = (line: KeyLine) => lines.filter(item => item === line).length;
  const families = FAMILIES.filter(family => count(family) > 0)
    .map(family => ({ ...LINES.relation, label: family, color: FAMILY_COLOR[family], count: count(family) }));
  const kinds = (Object.keys(LINES) as LineKind[]).map(kind => ({
    ...LINES[kind], count: count(kind), ...(kind === 'relation' && families.length > 0 ? { label: 'Altre relazioni' } : {}),
  })).filter(entry => entry.count > 0);
  return [...families, ...kinds];
}
