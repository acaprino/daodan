// The icon of each species of the closed model (`node_model.SPECIES`), by Sigrid's names.
import type { IconName } from '@acaprino/sigrid/primitives';

// The empty slot (R6): a species Sigrid has no name for takes no other thing's icon.
export const NO_ICON = '';
export type NodeIcon = IconName | typeof NO_ICON;

export const FLOW_ICON: IconName = 'branch';

// Every species of `node_model.SPECIES`: `funzionalità` has no icon, `filesystem` and `altro` keep the entity's
// (`null` falls through to `BY_TYPE`).
export const BY_SPECIES: Record<string, NodeIcon | null> = {
  attore: 'account', applicazione: 'structure', schermata: 'layout', 'funzionalità': NO_ICON,
  'servizio o API': 'service', gateway: 'gateway', autenticazione: 'key', 'lavoro a orario': 'clock', altro: null,
  'entità': 'data', store: 'data',
  modulo: 'structure', cartella: 'folder', file: 'file', simbolo: 'code',
  database: 'data', coda: 'listOrdered', filesystem: null, dispositivo: 'device', container: 'package',
  'servizio in esecuzione': 'service', rete: 'globe',
  tecnologia: 'package', gruppo: 'layers',
};
const BY_TYPE: Record<string, NodeIcon> = {
  component: 'structure', feature: NO_ICON, external: 'globe', build: 'package', directory: 'folder', file: 'file',
  symbol: 'code', store: 'data', group: 'layers', more: 'layers', technology: 'package', applicazione: 'structure',
  'entità': 'data', 'lavoro a orario': 'clock', filesystem: 'folder', container: 'package',
  'servizio in esecuzione': 'service', rete: 'globe',
};

export function iconFor(node: { species?: string; nodeType?: string; type: string }): NodeIcon {
  const fromSpecies = node.species !== undefined ? BY_SPECIES[node.species] : undefined;
  if (fromSpecies !== undefined) return fromSpecies ?? BY_TYPE[node.type] ?? NO_ICON;
  const fromNodeType = node.nodeType !== undefined ? BY_SPECIES[node.nodeType] : undefined;
  if (fromNodeType !== undefined) return fromNodeType ?? BY_TYPE[node.type] ?? NO_ICON;
  return BY_TYPE[node.type] ?? NO_ICON;
}
