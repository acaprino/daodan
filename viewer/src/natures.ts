// Pure nature filter helpers shared by the map and the App: canonical order, query params, counts and labels.

export const NATURES = ['persone', 'logico', 'dati', 'codice', 'fisico'] as const;
export type Nature = (typeof NATURES)[number];
export type NatureMode = 'highlight' | 'hide';

export const NATURE_LABEL: Readonly<Record<Nature, string>> = {
  persone: 'Persone',
  logico: 'Logico',
  dati: 'Dati',
  codice: 'Codice',
  fisico: 'Fisico',
};

export const NATURE_MODE_LABEL: Readonly<Record<NatureMode, string>> = {
  highlight: 'Evidenzia',
  hide: 'Nascondi',
};

export function normalizeNatures(value: unknown): Nature[] {
  if (!Array.isArray(value)) return [];
  const chosen = new Set(value.filter((item): item is Nature => typeof item === 'string' && (NATURES as readonly string[]).includes(item)));
  return NATURES.filter(nature => chosen.has(nature));
}

export function normalizeNatureMode(value: unknown): NatureMode {
  return value === 'hide' ? 'hide' : 'highlight';
}

export function toggleNature(current: readonly Nature[], nature: Nature): Nature[] {
  const next = new Set(current);
  if (next.has(nature)) next.delete(nature);
  else next.add(nature);
  return NATURES.filter(item => next.has(item));
}

// Query parameters for `/api/view` and `/api/app/graph`: omitted when no nature is chosen.
export function natureParams(natures: readonly Nature[], mode: NatureMode): Record<string, string> {
  const clean = normalizeNatures(natures);
  if (!clean.length) return {};
  return { natures: JSON.stringify(clean), mode: normalizeNatureMode(mode) };
}

export function natureMenuLabel(natures: readonly Nature[]): string {
  return natures.length > 0 ? `Nature (${natures.length})` : 'Nature';
}

// Second-line summary on a closed group that holds nodes of the active natures («3 di natura dati»).
export function litLabel(lit: number | undefined, natures: readonly string[] | undefined): string | null {
  if (!lit || lit <= 0 || !natures || natures.length === 0) return null;
  return `${lit} di natura ${natures.join(', ')}`;
}

// Banner text when one or more requested natures have no nodes in the view («Nessun nodo di natura persone»).
export function absentLabel(absent: readonly string[] | undefined): string | null {
  if (!absent || absent.length === 0) return null;
  return `Nessun nodo di natura ${absent.join(', ')}`;
}

// Edge label prefix for an arrow contracted across hidden nodes in `hide` mode («attraverso N»).
export function viaLabel(through: readonly string[] | undefined): string | null {
  if (!through || through.length === 0) return null;
  return `attraverso ${through.length}`;
}

export function isViaEdge(edge: { through?: readonly string[] } | null | undefined): boolean {
  return Boolean(edge?.through && edge.through.length > 0);
}
