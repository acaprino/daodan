// The details of a group of the graph, in words: what it is, its relations and what proves them, its files and its symbols.
import { FRESHNESS_LABEL, LINK_LABEL, number, plural, proofLabel, PROVENANCE_LABEL, SURFACE_LABEL, UI_KIND_LABEL } from '../src/words.ts';
import { endName, isOpenGroup, nodeState, relationWords } from './graph.ts';
import type { Evidence, Graph, GraphEdge, ScreenFlow, Thing } from './graph.ts';
import type { Symbols } from './snapshot.ts';

export type Row = { name: string; about: string };  // a line of a list, and the note under it

const KIND: Record<string, string> = {
  directory: 'Directory selezionata', file: 'File selezionato', symbol: 'Simbolo selezionato', more: 'Gruppo selezionato',
  applicazione: 'Applicazione selezionata', schermata: 'Schermata selezionata', dispositivo: 'Dispositivo selezionato',
};
export const whatIs = (thing: Thing) =>
  (!isOpenGroup(thing) && thing.kind === 'dispositivo' ? KIND.dispositivo
    : !isOpenGroup(thing) && thing.location === 'external' ? 'Nodo esterno selezionato'
    : KIND[thing.kind ?? ''] ?? 'Modulo selezionato');
export function stateOf(thing: Thing): string {
  if (isOpenGroup(thing)) return 'aperto sul posto';
  if (thing.kind === 'dispositivo') return 'Dispositivo utente';
  return thing.location === 'external' ? ['Dipendenza esterna', thing.node_type].filter(Boolean).join(' · ') : nodeState(thing);
}

export const relationsOf = (graph: Graph, id: string) => graph.edges.filter(edge => edge.source === id || edge.target === id);
export const isProven = (edge: Pick<GraphEdge, 'status' | 'conflict'>) =>
  Boolean(edge.conflict) || edge.status === 'observed';

const span = (lines?: readonly (number | null)[] | null) => (lines ?? []).filter(Boolean).join('–');
export const siteOf = (at: Evidence) => `${at.path}${at.line ? `:${at.line}` : ''}`;
export const shortPath = (path: string) => path.split('/').slice(-2).join('/');

const ORIGIN: Record<string, string> = {
  directory: 'Directory del checkout', file: 'File del checkout', symbol: 'Outline del file',
  applicazione: 'Rilevazione UI', schermata: 'Rilevazione UI', dispositivo: 'Rilevazione UI',
};
export function perimeter(graph: Graph, thing: Thing, analysisName?: string | null): { name: string; value: string }[] {
  const fact = (name: string, count: number) => ({ name, value: number(count) });
  const baseName = analysisName === undefined ? thing.analysis_name : analysisName;
  const original = baseName && baseName !== thing.name ? [{ name: 'Nome dell’analisi', value: baseName }] : [];
  const relations = fact('Relazioni nel grafo', relationsOf(graph, thing.id).length);
  const uiMeta = [
    ...(thing.surface ? [{ name: 'Superficie', value: SURFACE_LABEL[thing.surface] ?? thing.surface }] : []),
    ...(thing.ui_kind ? [{ name: 'Ruolo UI', value: UI_KIND_LABEL[thing.ui_kind] ?? thing.ui_kind }] : []),
    ...(thing.technology ? [{ name: 'Tecnologia UI', value: thing.technology }] : []),
    ...(thing.root ? [{ name: 'Cartella', value: thing.root }] : []),
  ];
  if (isOpenGroup(thing)) {
    const held = graph.nodes.filter(n => n.group === thing.id).length + graph.open.filter(group => group.parent === thing.id).length;
    return [...original, fact('Elementi dentro', held), ...uiMeta, relations];
  }
  if (thing.kind === 'applicazione') {
    return [
      ...original,
      fact('Schermate', thing.members?.length ?? 0),
      ...uiMeta,
      relations,
      { name: 'Provenienza', value: PROVENANCE_LABEL[thing.provenance ?? ''] || thing.provenance || ORIGIN.applicazione },
    ];
  }
  if (thing.kind === 'schermata') {
    return [
      ...original,
      fact('Flussi', thing.flows?.length ?? 0),
      ...uiMeta,
      relations,
      { name: 'Provenienza', value: PROVENANCE_LABEL[thing.provenance ?? ''] || thing.provenance || ORIGIN.schermata },
    ];
  }
  if (thing.kind === 'dispositivo') {
    return [...original, relations, { name: 'Provenienza', value: PROVENANCE_LABEL[thing.provenance ?? ''] || thing.provenance || ORIGIN.dispositivo }];
  }
  const size = thing.kind !== 'symbol' ? [fact('File assegnati', thing.files.length)]
    : [{ name: 'Righe', value: span(thing.lines) || '—' }, ...(thing.members ? [fact('Simboli dentro', thing.members.length)] : [])];
  return [...original, ...size, relations, { name: 'Provenienza', value: PROVENANCE_LABEL[thing.provenance ?? ''] || thing.provenance || ORIGIN[thing.kind] || 'Non registrata' }];
}

export const screenFlowRows = (flows: readonly ScreenFlow[] = []): Row[] => flows.map(flow => ({
  name: flow.name,
  about: [
    flow.event,
    flow.site,
    plural(flow.steps, 'passo', 'passi'),
    flow.complete ? '' : 'incompleto',
  ].filter(Boolean).join(' · '),
}));

// A relation, from where the group is.
export function relationRow(graph: Graph, id: string, edge: GraphEdge): Row {
  const name = edge.source === id ? `→ ${endName(graph, edge.target)}` : `← ${endName(graph, edge.source)}`;
  return { name, about: relationWords(edge) };
}
const ends = (graph: Graph, edge: GraphEdge) => `${endName(graph, edge.source)} → ${endName(graph, edge.target)}`;
export const proofRow = (graph: Graph, edge: GraphEdge): Row =>
  ({ name: [ends(graph, edge), proofLabel(edge.status, edge.conflict)].join(' · '), about: '' });

// The relations between groups whose evidence is in a file, or names it.
export function recordedIn(graph: Graph, path: string): Row[] {
  return graph.edges.flatMap(edge => edge.evidence.filter(at => at.path === path || at.target === path).map(at => ({
    name: ends(graph, edge),
    about: [at.kind && (LINK_LABEL[at.kind] ?? at.kind), at.key, proofLabel(edge.status, edge.conflict), at.line ? `riga ${at.line}` : '', at.path === path ? at.target : '']
      .filter(Boolean).join(' · '),
  })));
}

export const symbolRows = ({ symbols = [] }: Symbols): Row[] => symbols.map(symbol => ({
  name: symbol.name,
  about: [span(symbol.lines) && `righe ${span(symbol.lines)}`, symbol.freshness && (FRESHNESS_LABEL[symbol.freshness] ?? symbol.freshness)]
    .filter(Boolean).join(' · '),
}));
export function callRows({ symbols = [], calls = [] }: Symbols): Row[] {
  const name = (ref: string) => symbols.find(symbol => symbol.id === ref)?.name ?? ref.replace(/^file:/, '');
  const sites = (evidence: Evidence[]) => evidence.map(at => siteOf({ ...at, path: at.path.split('/').pop() ?? at.path })).join(', ');
  return calls.map(call => ({
    name: `${name(call.source)} → ${name(call.target)}`,
    about: [sites(call.evidence), proofLabel(call.status, call.conflict)].filter(Boolean).join(' · '),
  }));
}
