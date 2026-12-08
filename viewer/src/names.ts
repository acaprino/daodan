// Pure naming helpers for the map: nodes, open groups, flows and inspector headings.
import { FLOW_ICON, iconFor } from './icons.ts';
import type { NodeIcon } from './icons.ts';
import { isOpenGroup, thingById } from './projection.ts';
import type { FlowStep, FlowSummary, Thing, View, ViewNode } from './projection.ts';
import { divergenceSummary } from './profiles.ts';
import { ENTRY_LABEL, proofLabel, STATUS_LABEL, TYPE_LABEL } from './words.ts';

export const nodeName = (thing: { kind?: string; name: string }): string =>
  (thing.kind === 'directory' && thing.name === '.' ? 'radice del repository' : thing.name);

export function nodeMeta(node: Pick<ViewNode, 'kind' | 'species' | 'node_type' | 'status' | 'freshness'> & { location?: string }): string {
  return [
    node.node_type ?? (node.location === 'external' ? node.species : undefined) ?? TYPE_LABEL[node.kind] ?? node.kind,
    node.location === 'external' ? 'esterno' : null,
    node.status && node.status !== 'confirmed' ? STATUS_LABEL[node.status] ?? node.status : null,
    node.freshness && !['fresh', 'uncovered'].includes(node.freshness) ? 'scheda da rileggere' : null,
  ].filter(Boolean).join(' · ');
}

export function thingIcon(thing: Thing): NodeIcon {
  return iconFor({
    species: thing.species ?? undefined,
    nodeType: isOpenGroup(thing) ? undefined : thing.node_type ?? undefined,
    type: !isOpenGroup(thing) && thing.location === 'external' ? 'external' : thing.kind ?? '',
  });
}

export function thingName(view: View | null, id: string): string {
  const found = thingById(view, id);
  if (found) return nodeName(found);
  if (id.startsWith('symbol:')) return id.split('::').at(-1) ?? id;
  if (id.startsWith('file:')) return id.slice('file:'.length).split('/').at(-1) ?? id;
  return id;
}

export const entryName = (entryKind: string): string => ENTRY_LABEL[entryKind] ?? entryKind;
// The line under a flow's name in a list: where it starts, then what it lacks or where its profiles differ. In the line, not in badges,
// so the name keeps the row's width.
export const flowLine = (flow: Pick<FlowSummary, 'entry_kind' | 'complete' | 'divergences'>): string =>
  [entryName(flow.entry_kind), !flow.complete && 'incompleto', divergenceSummary(flow.divergences)].filter(Boolean).join(' · ');

export const kindOf = (thing: Thing): string =>
  (!isOpenGroup(thing) && thing.node_type) || TYPE_LABEL[thing.kind ?? ''] || thing.kind || 'gruppo';

export function stepMeta(step: FlowStep): string {
  const { relation } = step;
  return [
    relation.route?.slice(1).join(' '),
    relation.site,
    relation.origin,
    proofLabel(relation.confidence, relation.conflict),
  ].filter(Boolean).join(' · ');
}

export function levelsTitle(view: View | null): string {
  return (view?.levels ?? []).map(level => level[0].toUpperCase() + level.slice(1)).join(' · ');
}

export function projectName(meta?: Record<string, unknown>): string {
  return String(meta?.project_name ?? meta?.project_root ?? '').split(/[\\/]/).filter(Boolean).pop() ?? '';
}

export function headOf(view: View | null, thing?: Thing, flow?: FlowSummary): { title: string; name: string; icon: NodeIcon } {
  if (thing) return { title: 'Dettaglio', name: nodeName(thing), icon: thingIcon(thing) };
  if (flow) return { title: 'Flusso', name: flow.name, icon: FLOW_ICON };
  return { title: 'Informazioni sul progetto', name: projectName(view?.meta) || 'Progetto', icon: 'info' };
}
