// The colour of each nature a thing has and of each family a relation has, from the design system's palette, and the things in the key.
import { COLORS } from '@acaprino/sigrid';
import type { GraphLegendEntry, GraphNode } from '@acaprino/sigrid/graph';
import type { IconName } from '@acaprino/sigrid/primitives';
import { NATURE_LABEL, NATURES } from './natures.ts';
import type { Nature } from './natures.ts';

// `node_model.EDGE_FAMILIES`: the view gives each edge those of the kinds it counts, in this order.
export const FAMILIES = ['Struttura', 'Dipendenza', 'Comunicazione', 'Flusso'] as const;
export type Family = (typeof FAMILIES)[number];

// One table to retune. Code, most of a map, is the quiet slate; the lines keep apart from the things and from the accent and the
// warning, which mark the followed flow, a line seen at run time and a doubtful one. The icon names a nature in the key.
const NATURE_LOOK: Readonly<Record<Nature, { color: string; icon: IconName }>> = {
  persone: { color: COLORS[15], icon: 'account' },  // magenta
  logico: { color: COLORS[13], icon: 'service' },  // violet
  dati: { color: COLORS[2], icon: 'data' },  // orange
  codice: { color: COLORS[11], icon: 'code' },  // slate
  fisico: { color: COLORS[7], icon: 'device' },  // emerald
};
export const FAMILY_COLOR: Readonly<Record<Family, string>> = {
  Struttura: COLORS[8],  // teal
  Dipendenza: COLORS[3],  // brown
  Comunicazione: COLORS[5],  // lime
  Flusso: COLORS[17],  // burgundy
};

type Natured = { species?: string; natures?: readonly string[] };
const isNature = (value: string): value is Nature => (NATURES as readonly string[]).includes(value);
const isFamily = (value: string): value is Family => (FAMILIES as readonly string[]).includes(value);

// The nature a thing wears: its first; a group of things of several natures (`gruppo`) wears none.
export function natureOf(thing: Natured): Nature | undefined {
  const natures = (thing.natures ?? []).filter(isNature);
  return thing.species === 'gruppo' && natures.length > 1 ? undefined : natures[0];
}

// The colour a thing or the area of an open group wears on a `colored` canvas, none when it wears no nature.
export function colorOf(thing: Natured): Pick<GraphNode, 'color'> {
  const nature = natureOf(thing);
  return nature ? { color: NATURE_LOOK[nature].color } : {};
}

// The family a relation line wears: the one of every kind it counts, none when they are of several or of none.
export function familyOf(edge: { families?: readonly string[] }): Family | undefined {
  const [family, ...others] = edge.families ?? [];
  return family !== undefined && others.length === 0 && isFamily(family) ? family : undefined;
}

// The things of the key: each nature the things in view wear, in the order of NATURES, with how many wear it.
export function natureLegend(things: readonly Natured[]): GraphLegendEntry[] {
  const worn = things.map(natureOf);
  return NATURES.map(nature => ({ label: NATURE_LABEL[nature], thing: true, ...NATURE_LOOK[nature], count: worn.filter(item => item === nature).length }))
    .filter(entry => entry.count > 0);
}
