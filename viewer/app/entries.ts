// The entry points of the run as their page lists them, with the module that holds each. It draws nothing.
import { number, plural } from '../src/words.ts';
import { ALL, counted, everything, has } from './facet.ts';
import type { FacetRow } from './facet.ts';
import { moduleOf, OUTSIDE } from './premap.ts';
import type { Entry, Unit } from './snapshot.ts';

export type EntryRow = Entry & { id: string; what: string; moduleId: string; module: string };
// A site is «file:line»: text with no grammar.
const pathOf = (site: string) => site.replace(/:\d+$/, '');
// What it is, in a word: the method of a route, else its kind.
export function entryRows(entries: readonly Entry[], units: readonly Unit[]): EntryRow[] {
  const holder = moduleOf(units);
  return entries.map((entry, index) => {
    const { id, name } = holder(pathOf(entry.site));
    return { ...entry, id: String(index), what: entry.method || entry.kind || 'altro', moduleId: id, module: name };
  });
}

export const whatFacet = (rows: readonly EntryRow[]): FacetRow[] => [everything(rows.length), ...counted(rows, row => ({ value: `is:${row.what}`, label: row.what }))];
export const entryModules = (rows: readonly EntryRow[]): FacetRow[] =>
  [everything(rows.length), ...counted(rows, row => ({ value: `unit:${row.moduleId}`, label: row.module }))];
export const entriesIn = (rows: readonly EntryRow[], { query, what, module }: { query: string; what: string; module: string }) => rows.filter(row =>
  (what === ALL || `is:${row.what}` === what) && (module === ALL || `unit:${row.moduleId}` === module) && has([row.name, row.handler, row.module].join(' '), query));

const NAMED = 3;
// What came out: how many, and the modules with none. A module whose entries the analysis does not see looks like one that has none.
export function entriesVerdict(rows: readonly EntryRow[], units: readonly Unit[]): { title: string; text: string } {
  const held = new Set(rows.map(row => row.moduleId).filter(id => id !== OUTSIDE.id)), without = units.filter(unit => !held.has(unit.id));
  const title = rows.length ? `${plural(rows.length, 'punto di ingresso', 'punti di ingresso')}${held.size ? ` in ${plural(held.size, 'modulo', 'moduli')}` : ''}.`
    : 'Nessun punto di ingresso trovato.';
  const names = without.slice(0, NAMED).map(unit => unit.name).join(', '), rest = without.length - NAMED;
  return { title, text: without.length ? `Nessuno in ${names}${rest > 0 ? ` e altri ${number(rest)}` : ''}: se dovrebbero averne, l’analisi non li vede.`
    : 'Premi una riga per vedere quale funzione risponde.' };
}
