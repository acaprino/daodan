// What changed between two commits, as the server compared them (`commit_changes.py`): the words of the lists. Pure.
import type { FileChange } from '@acaprino/sigrid/code';
import { short } from './repository.ts';

export type Base = { commit: string; kind: 'parent' | 'analysed'; committed_at: string | null };
export type ChangedFile = FileChange & { old_path?: string; omitted?: 'size' | 'secrets' };
export type Changes = { commit: string; base: string | null; bases: Base[]; files: ChangedFile[]; total: number; cause: string | null };

const STATUS: Record<NonNullable<FileChange['status']>, string> = { added: 'aggiunto', modified: 'modificato', deleted: 'eliminato', renamed: 'rinominato' };
export const statusWord = (file: ChangedFile): string => STATUS[file.status ?? 'modified'];
export const OMITTED: Record<NonNullable<ChangedFile['omitted']>, string> = {
  size: 'La modifica è troppo lunga per essere mostrata qui.',
  secrets: 'Il controllo dei segreti non è riuscito su questo file: la modifica non viene mostrata.',
};

const day = (iso: string | null) => (iso ? new Date(iso).toLocaleDateString('it-IT', { day: 'numeric', month: 'short', year: 'numeric' }) : '');
export const baseOptions = (bases: readonly Base[]) => bases.map(base => ({
  value: base.commit, label: base.kind === 'parent' ? `Commit precedente · ${short(base.commit)}` : `Analizzato · ${short(base.commit)} · ${day(base.committed_at)}` }));

// A row of the list: the file by its name, then where it is and what happened to it.
export function changeRow(file: ChangedFile): { name: string; about: string } {
  const at = file.path.lastIndexOf('/');
  return { name: file.path.slice(at + 1), about: [statusWord(file), file.path.slice(0, Math.max(at, 0)), file.old_path && `era ${file.old_path}`].filter(Boolean).join(' · ') };
}
// The file in view: the one chosen while the comparison has it, else the first.
export const changeShown = (changes: Changes | null, path: string): ChangedFile | null =>
  changes?.files.find(file => file.path === path) ?? changes?.files[0] ?? null;
