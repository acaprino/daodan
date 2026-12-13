// What the first steps found in the repository, as their pages list it: the files with the module that holds each, the technologies
// once each, and the modules with what they depend on. A module is a technical unit of the pre-map.
import type { TreeNode } from '@acaprino/sigrid/assemblies';
import type { FileMapFile, TreemapItem } from '@acaprino/sigrid/chart';
import { CATEGORY_LABEL, number, plural } from '../src/words.ts';
import { ALL, counted, everything, has } from './facet.ts';
import type { FacetRow } from './facet.ts';
import { short } from './repository.ts';
import type { Context } from './server.ts';
import { slug } from './snapshot.ts';
import type { Dependency, Premap, Unit } from './snapshot.ts';
import type { Kept } from './storage.ts';

export const nameOf = (path: string) => {
  const trimmed = path.endsWith('/') ? path.slice(0, -1) : path;
  return trimmed.slice(trimmed.lastIndexOf('/') + 1);
};

// -- the modules -------------------------------------------------------------------------------------------------------

const ROOT = '.';
export const OUTSIDE = { id: '', name: 'Fuori dai moduli' };
// The module that holds a path: the one whose folder is the nearest above it.
export function moduleOf(units: readonly Unit[]): (path: string) => { id: string; name: string } {
  const nearest = [...units].sort((a, b) => b.root.length - a.root.length);
  return path => nearest.find(unit => unit.root === ROOT || unit.root === '' || path.startsWith(`${unit.root}/`)) ?? OUTSIDE;
}

const unitRow = (unit: Unit) => `unit:${unit.id}`;
// The modules in the module that holds them, with how many dependencies each declares.
export function unitTree(units: readonly Unit[]): TreeNode[] {
  const ids = new Set(units.map(unit => unit.id));
  const rows = (holder: string | null): TreeNode[] => units.filter(unit => (unit.parent && ids.has(unit.parent) ? unit.parent : null) === holder).map(unit => {
    const children = rows(unit.id);
    return { id: unitRow(unit), name: unit.name, icon: 'package', meta: unit.dependencies.length ? number(unit.dependencies.length) : undefined,
      ...(children.length > 0 && { children }) };
  });
  return rows(null);
}

// The branches that are open: the ones of the first level, and what the person opened and closed.
export function openBranches(nodes: readonly TreeNode[], kept: Kept['treeOpen']): string[] {
  const open: string[] = [];
  const walk = (list: readonly TreeNode[], first: boolean) => {
    for (const node of list) {
      if (!node.children) continue;
      if (kept[node.id] ?? first) open.push(node.id);
      walk(node.children, false);
    }
  };
  walk(nodes, true);
  return open;
}
// What is kept once the person has opened or closed some: `open` is the whole list of the branches open now.
export function keptBranches(nodes: readonly TreeNode[], kept: Kept['treeOpen'], open: readonly string[]): Kept['treeOpen'] {
  const before = new Set(openBranches(nodes, kept)), now = new Set(open), next = { ...kept };
  for (const id of new Set([...before, ...now])) if (before.has(id) !== now.has(id)) next[id] = now.has(id);
  return next;
}

// The module a row stands for (`treeSelected`), or null: another run may not have it.
export const unitOf = (premap: Premap | null, chosen: string): Unit | null => premap?.units.find(unit => unitRow(unit) === chosen) ?? null;

export type Fact = { name: string; value: string; code?: boolean };
const UNIT_STATUS: Record<string, string> = { confirmed: 'Confermato', inferred: 'Dedotto', incomplete: 'Incompleto' };
export const unitFacts = (unit: Unit): Fact[] => [
  ...(unit.kind ? [{ name: 'Tipo', value: unit.kind }] : []),
  { name: 'Stato', value: UNIT_STATUS[unit.status] || unit.status || 'Dichiarato' },
  { name: 'Cartella', value: unit.root || ROOT, code: true },
  ...(unit.manifest ? [{ name: 'Definito in', value: unit.manifest, code: true }] : []),
  { name: 'Dipendenze', value: number(unit.dependencies.length) },
];

export type DependencyRow = { id: string; unitId: string; module: string; dependency: Dependency };
export const dependencyRows = (units: readonly Unit[]): DependencyRow[] =>
  units.flatMap(unit => unit.dependencies.map((dependency, index) => ({ id: `${unit.id}/${index}`, unitId: unit.id, module: unit.name, dependency })));
export const scopeFacet = (rows: readonly DependencyRow[]): FacetRow[] =>
  [everything(rows.length, 'Tutte'), ...counted(rows, ({ dependency: { scope } }) => ({ value: scope, label: scope }))];
export const dependenciesIn = (rows: readonly DependencyRow[], { query, scope }: { query: string; scope: string }, unit: Unit | null) => rows.filter(row =>
  (!unit || row.unitId === unit.id) && (scope === ALL || row.dependency.scope === scope) && has(row.dependency.name, query));
// The project request, the resolver, the restored files and the registry each answer a different question.
export function dependencyFacts({ module, dependency }: DependencyRow): Fact[] {
  const { state, source, version, resolved_version, resolution_source, direct, scope, installed_version, installation_source,
    package_name, tag, available_version, observed_at } = dependency;
  const declared = state !== 'resolved' && state !== 'installed';
  return [
    { name: 'Modulo', value: module },
    { name: 'Gestore', value: scope },
    ...(package_name ? [{ name: 'Pacchetto', value: package_name }] : []),
    { name: 'Versione richiesta', value: declared ? version || 'Non indicata' : '—' },
    ...(declared ? [{ name: 'Richiesta in', value: source, code: true }] : []),
    ...(resolved_version ? [{ name: 'Versione risolta', value: resolved_version },
      { name: 'Letta in', value: resolution_source || source, code: true }] : []),
    { name: 'Versione installata', value: installed_version || 'Non nota' },
    ...(installation_source ? [{ name: 'Rilevata in', value: installation_source, code: true }] : []),
    ...(tag ? [{ name: 'Tag npm ' + tag, value: available_version || 'Non verificato' }] : []),
    ...(observed_at ? [{ name: 'Verifica', value: new Date(observed_at * 1000).toLocaleString('it-IT') }] : []),
    ...(direct === undefined ? [] : [{ name: 'Relazione', value: direct ? 'Diretta' : 'Transitiva' }]),
  ];
}
// A resolution is enough for comparison. Only a restore identifies installed packages.
export function modulesVerdict(rows: readonly DependencyRow[], modules: number): { tone: 'success' | 'warning'; title: string; text: string } {
  const unknown = rows.filter(row => !row.dependency.resolved_version && !row.dependency.installed_version).length;
  const title = `${plural(modules, 'modulo', 'moduli')} e ${plural(rows.length, 'dipendenza', 'dipendenze')}`;
  if (!unknown) return { tone: 'success', title: `${title}.`, text: rows.length ? 'Per ciascuna si conosce la versione risolta o installata.' : '' };
  return { tone: 'warning', title: title + '. ' + (unknown === 1 ? 'Manca una versione precisa.' : 'Mancano ' + number(unknown) + ' versioni precise.'),
    text: 'Una versione richiesta da sola può lasciare dubbi sulle vulnerabilità. Esegui l’analisi completa per verificare le dipendenze in Kiri.' };
}

// -- the files ---------------------------------------------------------------------------------------------------------

// How a file stands: read as code, listed and not read, or left out with why.
const READ = 'parsed';
const WHY: Record<string, string> = {
  documentation: 'Documentazione', vendored: 'Copie di librerie', generated: 'Generati', binary: 'File binari', forbidden: 'Contengono segreti',
};
export type FileRow = { path: string; moduleId: string; module: string; language: string; lines: number | null; state: string; out: boolean; mark?: string };
export function fileRows({ files, excluded, units }: Premap): FileRow[] {
  const holder = moduleOf(units);
  const row = (path: string, language: string, lines: number | null, state: string, out: boolean, mark?: string): FileRow => {
    const { id, name } = holder(path);
    return { path, moduleId: id, module: name, language, lines, state, out, ...(mark ? { mark } : {}) };
  };
  return [...files.map(file => row(file.path, file.language, file.lines, file.status === READ ? 'code' : 'listed', false, file.mark)),
    ...excluded.map(({ path, why, mark }) => row(path, '', null, why, true, mark))];
}
export const stateName = ({ state, out }: Pick<FileRow, 'state' | 'out'>) => (out ? WHY[state] ?? state : state === 'code' ? 'Codice' : 'Non letto');
export function stateFacet(rows: readonly FileRow[]): FacetRow[] {
  const of = (label: string, value: string, test: (row: FileRow) => boolean): FacetRow => ({ value, label, count: rows.filter(test).length });
  const out = rows.filter(row => row.out);
  return [everything(rows.length), of('Codice', 'code', row => row.state === 'code' && !row.out), of('Elencati, non letti', 'listed', row => row.state === 'listed' && !row.out),
    ...(out.length ? [of('Esclusi', OUT, row => row.out), ...counted(out, row => ({ value: `why:${row.state}`, label: stateName(row) })).map(row => ({ ...row, inner: true }))] : [])];
}
export const OUT = 'out';
const inState = (row: FileRow, state: string) => state === ALL || (state === OUT ? row.out : state.startsWith('why:') ? row.out && `why:${row.state}` === state
  : !row.out && row.state === state);
export const languageFacet = (rows: readonly FileRow[]): FacetRow[] =>
  [everything(rows.length), ...counted(rows.filter(row => row.language), row => ({ value: `in:${row.language}`, label: row.language }))];
export const moduleFacet = (rows: readonly { moduleId: string; module: string }[]): FacetRow[] =>
  [everything(rows.length), ...counted(rows, row => ({ value: `unit:${row.moduleId}`, label: row.module }))];
export const filesIn = (rows: readonly FileRow[], { query, state, language }: { query: string; state: string; language: string }) =>
  rows.filter(row => inState(row, state) && (language === ALL || `in:${row.language}` === language) && has(row.path, query));
// Files with line counts, shaped for Sigrid's `FileMap` (grouped by folders, tinted by language).
export const fileMapFiles = (rows: readonly FileRow[]): FileMapFile[] =>
  rows.filter(row => (row.lines ?? 0) > 0).map(row => ({ path: row.path, size: row.lines!, ...(row.language ? { kind: row.language } : {}) }));
export function filesVerdict(rows: readonly FileRow[]): { title: string; text: string; out: number } {
  const out = rows.filter(row => row.out).length, secret = rows.filter(row => row.out && row.state === 'forbidden').length;
  const title = `Daodan vede ${plural(rows.length - out, 'file', 'file')}${out ? `; ${out === 1 ? '1 resta' : `${number(out)} restano`} fuori` : ''}.`;
  return { title, out, text: !out ? '' : [secret > 0 && `${secret === 1 ? '1 contiene segreti e non viene mai aperto.' : `${number(secret)} contengono segreti e non vengono mai aperti.`}`,
    'Controlla che fra gli esclusi non ci sia codice tuo.'].filter(Boolean).join(' ') };
}

// -- the reading -------------------------------------------------------------------------------------------------------

// A file of code as it was read: with something in it, with nothing, or not at all.
export type ReadState = 'read' | 'blind' | 'unread';
export type ReadRow = { path: string; moduleId: string; module: string; language: string; symbols: number; imports: number; state: ReadState; mark?: string };
export const READ_STATE: Record<ReadState, string> = { blind: 'Nulla trovato', unread: 'Non letto', read: 'Letto' };
const ORDER: readonly ReadState[] = ['unread', 'blind', 'read'];
export const readOrder = (state: ReadState) => ORDER.indexOf(state);
export function readRows({ files, units }: Premap): ReadRow[] {
  const holder = moduleOf(units);
  return files.filter(file => file.language).map(({ path, language, status, symbols, imports, mark }) => {
    const { id, name } = holder(path);
    return { path, moduleId: id, module: name, language, symbols, imports, state: status !== READ ? 'unread' : symbols + imports > 0 ? 'read' : 'blind', ...(mark ? { mark } : {}) };
  });
}
export const readFacet = (rows: readonly ReadRow[]): FacetRow[] => [everything(rows.length),
  ...ORDER.map(state => ({ value: state as string, label: READ_STATE[state], count: rows.filter(row => row.state === state).length })).filter(row => row.count > 0)];
export const readIn = (rows: readonly ReadRow[], { query, state, module }: { query: string; state: string; module: string }) => rows.filter(row =>
  (state === ALL || row.state === state) && (module === ALL || `unit:${row.moduleId}` === module) && has(row.path, query));
// What came out of the reading: the files it could not read, and those it found nothing in, which the graph does not show.
export function readVerdict(rows: readonly ReadRow[]): { tone: 'success' | 'info' | 'warning'; title: string; text: string; look: ReadState | null } {
  const of = (state: ReadState) => rows.filter(row => row.state === state);
  const unread = of('unread').length, blind = of('blind'), read = rows.length - unread;
  const title = `${plural(read, 'file di codice letto', 'file di codice letti')}${unread ? `, ${plural(unread, 'non letto', 'non letti')}` : ''}.`;
  const languages = counted(blind, row => ({ value: row.language, label: row.language })).map(row => `${number(row.count)} ${row.label}`).join(', ');
  return { tone: unread ? 'warning' : blind.length ? 'info' : 'success', title, look: unread ? 'unread' : blind.length ? 'blind' : null,
    text: blind.length ? `In ${number(blind.length)} non c’era nulla da ricavare (${languages}). Se contengono codice che conta, il grafo non lo mostra.` : '' };
}

// -- the technologies --------------------------------------------------------------------------------------------------

export type Place = { source: string; module: string };
export type TechnologyRow = { key: string; name: string; category: string; version: string; modules: string[]; places: Place[]; mark?: string };
// The category of the registry, or of what is configured: the services are one.
const categoryOf = (category: string) => (category === 'servizio configurato' ? 'service' : category);
// The categories in the order they are read; one that is not here comes after, by its own name.
const CATEGORIES: readonly (readonly [string, string])[] = [['framework', 'Framework'], ['service', 'Servizi'], ['library', 'Librerie'], ['tool', 'Strumenti'], ['toolchain', 'Toolchain']];
// Each technology once, whatever the modules it is in: the same name is the same thing, be it a tool or its toolchain.
export function technologyRows({ technologies, units }: Premap): TechnologyRow[] {
  const named = new Map(units.map(unit => [unit.root, unit.name]));
  const rows = new Map<string, TechnologyRow & { versions: Set<string>; roots: Set<string> }>();
  for (const one of technologies) {
    const key = one.name.toLowerCase(), category = categoryOf(one.category), root = one.unit ?? '';
    const row = rows.get(key) ?? { key, name: one.name, category, version: '', modules: [], places: [], versions: new Set<string>(), roots: new Set<string>() };
    if (row.category === 'toolchain' && category !== 'toolchain') Object.assign(row, { name: one.name, category });
    if (one.version) row.versions.add(one.version);
    if (root) row.roots.add(root);
    row.mark ??= one.mark;
    row.places.push({ source: one.source, module: named.get(root) ?? root });
    rows.set(key, row);
  }
  return [...rows.values()].map(({ versions, roots, ...row }) => ({ ...row, version: [...versions].join(', '), modules: [...roots].map(root => named.get(root) ?? root) }))
    .sort((a, b) => b.modules.length - a.modules.length || a.name.localeCompare(b.name, 'it'));
}
export function categoryFacet(rows: readonly TechnologyRow[]): FacetRow[] {
  const known = CATEGORIES.map(([value]) => value), of = counted(rows, row => ({ value: row.category, label: categoryTitle(row.category) }));
  const place = ({ value }: FacetRow) => (known.includes(value) ? known.indexOf(value) : known.length);
  return [everything(rows.length, 'Tutte'), ...of.sort((a, b) => place(a) - place(b))];
}
const categoryTitle = (category: string) => CATEGORIES.find(([value]) => value === category)?.[1] ?? category;
export const categoryName = (category: string) => CATEGORY_LABEL[category] ?? category;
export const technologyModules = (rows: readonly TechnologyRow[]): FacetRow[] =>
  [everything(rows.length), ...counted(rows.flatMap(row => row.modules), module => ({ value: `in:${module}`, label: module }))];
export const technologiesIn = (rows: readonly TechnologyRow[], { query, category, module }: { query: string; category: string; module: string }) => rows.filter(row =>
  (category === ALL || row.category === category) && (module === ALL || row.modules.some(name => `in:${name}` === module)) && has(row.name, query));
export const usedIn = ({ modules }: Pick<TechnologyRow, 'modules'>) => (modules.length ? `In ${plural(modules.length, 'modulo', 'moduli')}` : 'Nel progetto');
// Technologies shaped for Sigrid's `Treemap`: weighted by modules where known, else by evidence places, tinted by category.
export function technologyTreemap(rows: readonly TechnologyRow[]): { items: TreemapItem[]; unit: readonly [string, string] } {
  const byModules = rows.some(row => row.modules.length > 0);
  return {
    unit: byModules ? ['modulo', 'moduli'] : ['file', 'file'],
    items: rows.map(row => ({
      id: row.key, label: row.name, value: byModules ? (row.modules.length || row.places.length) : row.places.length,
      kind: categoryName(row.category),
    })),
  };
}
// What came out of the technologies: how many, and of how many the version is known.
export function technologiesVerdict(rows: readonly TechnologyRow[]): { title: string; text: string } {
  const known = rows.filter(row => row.version).length;
  const title = plural(rows.length, 'tecnologia riconosciuta', 'tecnologie riconosciute');
  return known === rows.length ? { title: `${title}.`, text: 'Premi un nome per vedere da quali file è stata riconosciuta.' }
    : { title: `${title}; ${known ? `solo ${number(known)} con la versione` : 'nessuna con la versione'}.`,
      text: 'Per le altre i file del progetto non la dichiarano dove Daodan la cerca. Premi un nome per vedere da quali file è stata riconosciuta.' };
}

// -- where it all comes from -------------------------------------------------------------------------------------------

const counts = (list?: readonly unknown[]) => (list ? number(list.length) : '—');
export const provenanceFacts = (c: Context, premap: Premap | null): Fact[] => [
  { name: 'Repository', value: slug(c), code: true },
  { name: 'Branch', value: c.branch, code: true },
  { name: 'Commit', value: short(c.commit), code: true },
  { name: 'Analisi', value: c.run_id, code: true },
  { name: 'File', value: counts(premap?.files) },
  { name: 'Moduli', value: counts(premap?.units) },
  { name: 'Dipendenze', value: counts(premap?.dependencies) },
];
export const PROVENANCE_NOTES = [
  'I moduli e le dipendenze vengono dai file del progetto e dagli strumenti di build.',
  'Il progetto indica la versione richiesta. Il gestore risolve le dipendenze e Kiri verifica quelle installate. I tag npm possono cambiare dopo la verifica.',
  'Uno strumento usato da Daodan per analizzare non prova che il progetto lo usi.',
];
