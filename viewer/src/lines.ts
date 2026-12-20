// The kinds of line of the two graphs, in the order of their key: a kind has one look, on the canvas and in the key.
import type { GraphEdge, GraphLegendEntry } from '@acaprino/sigrid/graph';
import { FAMILIES, FAMILY_COLOR, familyOf } from './kinds.ts';
import type { Family } from './kinds.ts';

type Look = Pick<GraphLegendEntry, 'label' | 'style' | 'tone' | 'flow'>;
export type LineKind = 'relation' | 'data' | 'flow' | 'observed' | 'uncertain';
export const LINES: Record<LineKind, Look> = {
  relation: { label: 'Relazioni', style: 'solid', tone: 'default' },
  data: { label: 'Collegamenti di dati', style: 'dashed', tone: 'default' },
  flow: { label: 'Flusso seguito', style: 'solid', tone: 'accent', flow: true },  // the followed flow runs along its lines
  observed: { label: 'Osservata in esecuzione', style: 'solid', tone: 'accent' },
  uncertain: { label: 'Prova insufficiente', style: 'dashed', tone: 'warning' },
};

// The name of the key under a graph, for screen readers: it names the kinds of thing and of line.
export const KEY = 'Tipi di nodo e di linea';

// A relation line of one family (`familyOf`) wears its colour and has its own entry in the key; any other line is its kind.
export type KeyLine = LineKind | Family;
export const keyLineOf = (kind: LineKind, edge: { families?: readonly string[] }): KeyLine =>
  (kind === 'relation' ? familyOf(edge) : undefined) ?? kind;
const isKind = (line: KeyLine): line is LineKind => line in LINES;

// The look of a line on the canvas: the dash and tone of its kind, and the colour of its family.
export function lookOf(line: KeyLine): Pick<GraphEdge, 'style' | 'tone' | 'color'> {
  const { style, tone } = LINES[isKind(line) ? line : 'relation'];
  return isKind(line) ? { style, tone } : { style, tone, color: FAMILY_COLOR[line] };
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
