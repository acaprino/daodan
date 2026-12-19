// The code screen's own reading of the run: the files as a tree, a place in a file from the words that name it, what a file's
// symbols and calls point at, and the places a flow goes through, in order.
import type { TreeNode } from '@acaprino/sigrid/assemblies';
import { stepProofSites } from '../src/flow-steps.ts';
import { number, proofLabel } from '../src/words.ts';
import { stateName } from './premap.ts';
import type { FlowDetail } from '../src/projection.ts';
import type { Graph } from './graph.ts';
import type { Snapshot, Symbols } from './snapshot.ts';

export type Site = { file: string; line: number };  // line 0: the file, at no line
export type CodeFile = { path: string; lines?: number | null; mark?: string };

// A place as the run writes it, «path», «path:line» or «path:line:column» (the column is not read). A regular expression: the text
// is an identifier with no grammar of its own (a path may hold a colon only before a line number, as the run writes its sites).
export function siteOf(text: string | undefined | null): Site | null {
  const found = /^(.+?)(?::(\d+))?(?::\d+)?$/.exec((text ?? '').trim());
  return found && found[1] ? { file: found[1], line: found[2] ? Number(found[2]) : 0 } : null;
}

// The files to read: those the first steps listed, or, where the run has no such list (a project file opened by itself), those the
// graph's groups hold.
export function codeFiles(s: Pick<Snapshot, 'premap' | 'graph'>): CodeFile[] {
  if (s.premap) return s.premap.files.map(({ path, lines, mark }) => ({ path, lines, mark }));
  const paths = new Set<string>();
  for (const node of s.graph?.nodes ?? []) for (const path of node.files) paths.add(path);
  return [...paths].sort((a, b) => a.localeCompare(b, 'it')).map(path => ({ path }));
}

// What the run says of a file asked on the code screen: read, left out of the reading (and why), not among its files, or not known
// while the list of the files is not there (the server then answers for it).
export type FileState = { kind: 'read' } | { kind: 'excluded'; why: string } | { kind: 'absent' } | { kind: 'unknown' };
export function fileState(s: Pick<Snapshot, 'premap'>, path: string): FileState {
  if (!s.premap) return { kind: 'unknown' };
  if (s.premap.files.some(file => file.path === path)) return { kind: 'read' };
  const out = s.premap.excluded.find(file => file.path === path);
  return out ? { kind: 'excluded', why: stateName({ state: out.why, out: true }) } : { kind: 'absent' };
}
// A place the code screen can show: its file is read, or not known to be missing.
export const canRead = (s: Pick<Snapshot, 'premap'>, path: string) => { const { kind } = fileState(s, path); return kind === 'read' || kind === 'unknown'; };

export const FOLDER = '/';  // ends the id of a folder, which no path of a file does

// The files as a tree of folders, the folders first and each level by name; a file's id is its path.
export function fileTree(files: readonly CodeFile[], imageOf: (mark: string | undefined) => string | undefined = () => undefined): TreeNode[] {
  type Folder = { folders: Map<string, Folder>; files: CodeFile[] };
  const root: Folder = { folders: new Map(), files: [] };
  for (const file of files) {
    const parts = file.path.split('/');
    let at = root;
    for (const part of parts.slice(0, -1)) {
      let next = at.folders.get(part);
      if (!next) at.folders.set(part, next = { folders: new Map(), files: [] });
      at = next;
    }
    at.files.push(file);
  }
  const byName = (a: string, b: string) => a.localeCompare(b, 'it', { numeric: true });
  const build = (folder: Folder, prefix: string): { nodes: TreeNode[]; count: number } => {
    let total = folder.files.length;
    const folderNodes = [...folder.folders.entries()].sort(([a], [b]) => byName(a, b)).map(([name, inner]): TreeNode => {
      const built = build(inner, `${prefix}${name}/`);
      total += built.count;
      return { id: `${prefix}${name}${FOLDER}`, name, icon: 'folder', openIcon: 'folderOpen', count: built.count, children: built.nodes };
    });
    const fileNodes = folder.files.slice().sort((a, b) => byName(a.path, b.path)).map((file): TreeNode => ({
      id: file.path, name: file.path.split('/').pop() ?? file.path, icon: 'file', image: imageOf(file.mark),
      meta: file.lines ? `${number(file.lines)} r.` : undefined,  // lines, told from a folder's count of files
    }));
    return { nodes: [...folderNodes, ...fileNodes], count: total };
  };
  return build(root, '').nodes;
}

// The folders that hold a file, outermost first: what the tree opens to show it.
export function foldersOf(path: string): string[] {
  const parts = path.split('/').slice(0, -1);
  return parts.map((_, at) => `${parts.slice(0, at + 1).join('/')}${FOLDER}`);
}

// The group of the graph that holds a file, the innermost the graph has: the first that names it.
export const holderOf = (graph: Graph | null, path: string): string | null =>
  graph?.nodes.find(node => node.files.includes(path))?.id ?? null;

// A row of the outline: a symbol, or a call from or to one, and the line it is read at.
export type OutlineRow = { key: string; name: string; about: string; line: number };
const span = (lines?: number[]) => (lines?.filter(Boolean).length ? lines.filter(Boolean).join('–') : '');
export const symbolOutline = ({ symbols = [] }: Symbols): OutlineRow[] => symbols
  .map(symbol => ({ key: symbol.id, name: symbol.name, about: span(symbol.lines) ? `righe ${span(symbol.lines)}` : '', line: symbol.lines?.[0] ?? 0 }))
  .sort((a, b) => a.line - b.line);
// The calls with a place in this file: each where it is written.
export function callOutline({ symbols = [], calls = [] }: Symbols, path: string): OutlineRow[] {
  const names = new Map<string, string>();
  for (const symbol of symbols) if (!names.has(symbol.id)) names.set(symbol.id, symbol.name);
  const name = (ref: string) => names.get(ref) ?? ref.replace(/^file:/, '');
  return calls.flatMap((call, at) => call.evidence.filter(site => site.path === path).map((site, n) => ({
    key: `${at}.${n}`, name: `${name(call.source)} → ${name(call.target)}`,
    about: [site.line ? `riga ${site.line}` : '', proofLabel(call.status, call.conflict)].filter(Boolean).join(' · '), line: site.line ?? 0,
  }))).sort((a, b) => a.line - b.line);
}

// The steps of a flow that are written somewhere, in order: what the code screen walks.
export type FlowPlace = { n: number; site: Site; from: string; to: string; type: string };
export function flowPlaces(flow: FlowDetail | null): FlowPlace[] {
  return (flow?.steps ?? []).flatMap(step => {
    const site = siteOf(stepProofSites(step)[0]);  // the step's place as its details say it: its first proof, or its relation's site
    return site ? [{ n: step.n, site, from: step.source, to: step.target, type: step.relation.type }] : [];
  });
}
// Where the code screen is on the path: the step read now, the first one written at this place.
export const placeAt = (places: readonly FlowPlace[], file: string, line: number): number =>
  places.findIndex(place => place.site.file === file && place.site.line === line);
