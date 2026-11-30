// The filters of a list: the values of one fact with how many things each has, and the search. It draws nothing.
export const ALL = 'all';  // a filter that leaves nothing out
// `inner`: a value of the one before it.
export type FacetRow = { value: string; label: string; count: number; inner?: boolean };

export const everything = (count: number, label = 'Tutti'): FacetRow => ({ value: ALL, label, count });
// How many things each value has, the most first.
export function counted<T>(list: readonly T[], of: (item: T) => { value: string; label: string }): FacetRow[] {
  const rows = new Map<string, FacetRow>();
  for (const item of list) {
    const { value, label } = of(item);
    rows.set(value, { value, label, count: (rows.get(value)?.count ?? 0) + 1 });
  }
  return [...rows.values()].sort((a, b) => b.count - a.count || a.label.localeCompare(b.label, 'it'));
}
export const has = (text: string, query: string) => text.toLowerCase().includes(query.trim().toLowerCase());
