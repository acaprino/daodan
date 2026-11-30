// The icon of each kind of node, by Sigrid's names.
import type { IconName } from '@acaprino/sigrid/primitives';

// The empty slot (R6): a kind Sigrid has no name for takes no other thing's icon.
export const NO_ICON = '';
export type NodeIcon = IconName | typeof NO_ICON;

export const FLOW_ICON: IconName = 'branch';

// The icon of a generic node type (the closed list of the flow model; `filesystem` and `altro` keep the entity's,
// `funzionalità` has none), else of the entity type.
const BY_NODE_TYPE: Record<string, NodeIcon> = {
  attore: 'account', applicazione: 'structure', schermata: 'layout', 'funzionalità': NO_ICON, 'servizio o API': 'service',
  gateway: 'gateway', autenticazione: 'key', 'lavoro a orario': 'clock', 'entità': 'data', database: 'data',
  coda: 'listOrdered', dispositivo: 'device', container: 'package', 'servizio in esecuzione': 'service', rete: 'globe',
};
const BY_TYPE: Record<string, NodeIcon> = {
  component: 'structure', feature: NO_ICON, external: 'globe', build: 'package', directory: 'folder', file: 'file',
  symbol: 'code', store: 'data', group: 'folder', applicazione: 'structure', 'entità': 'data', 'lavoro a orario': 'clock',
  filesystem: 'folder', container: 'package', 'servizio in esecuzione': 'service', rete: 'globe',
};

export function iconFor(node: { nodeType?: string; type: string }): NodeIcon {
  return BY_NODE_TYPE[node.nodeType ?? ''] ?? BY_TYPE[node.type] ?? NO_ICON;
}
