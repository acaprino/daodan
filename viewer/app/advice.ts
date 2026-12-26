// What came out of a step and what is to look at, in words: said beside its title and, whole, in its drawer, so that its page is all for
// the list or the graph. It draws nothing.
import { entriesVerdict, entryRows } from './entries.ts';
import { graphVerdict } from './graph.ts';
import { mapNotice, memoryKills } from './notices.ts';
import { actionsOf, gapRows, planSteps, STOPPED } from './plan.ts';
import { dependencyRows, fileRows, filesVerdict, modulesVerdict, OUT, readRows, readVerdict, technologiesVerdict, technologyRows } from './premap.ts';
import { complete } from './snapshot.ts';
import type { Snapshot } from './snapshot.ts';
import { plural } from '../src/words.ts';

export type Advice = {
  tone: 'info' | 'success' | 'warning' | 'error'; title: string; text: string; items?: string[];
  act?: { label: string; chosen: Record<string, string> };  // what its button chooses on the page of the step
};
export const isWarning = ({ tone }: Advice) => tone === 'warning' || tone === 'error';

type Found = Pick<Snapshot, 'premap' | 'entries'>;
// What the page of a step found: it changes with what is read of the run alone.
export function foundAdvice(stage: string, { premap, entries }: Found): Advice | null {
  if (!premap) return null;
  if (stage === 'list_files') {
    const { title, text, out } = filesVerdict(fileRows(premap));
    return { tone: 'info', title, text, ...(out > 0 && { act: { label: 'Mostra gli esclusi', chosen: { query: '', state: OUT, language: 'all' } } }) };
  }
  if (stage === 'read_code') {
    const { tone, title, text, look } = readVerdict(readRows(premap));
    return { tone, title, text, ...(look && { act: { label: 'Controllali', chosen: { query: '', state: look, module: 'all' } } }) };
  }
  if (stage === 'recognize_stack') {
    const rows = technologyRows(premap);
    return rows.length ? { tone: 'info', ...technologiesVerdict(rows) } : null;
  }
  if (stage === 'find_modules') return modulesVerdict(dependencyRows(premap.units), premap.units.length);
  if (stage === 'find_entry_points' && entries) return { tone: 'info', ...entriesVerdict(entryRows(entries, premap.units), premap.units) };
  return null;
}

// How the step went: why it failed, what ran out of memory in the container, what could not be done, and of the last one what its graph holds and how the map of the system is.
export function runAdvice(s: Snapshot, stage: string): Advice[] {
  const row = planSteps(s).find(step => step.id === stage), found: Advice[] = [];
  if (row?.status === 'error') found.push({ tone: 'error', title: 'Il passo non è riuscito.', text: row.note });
  if (row?.said === STOPPED) found.push({ tone: 'warning', title: 'Il passo è stato fermato.', text: row.why });
  if (stage === 'assemble_graph' && s.graph && complete(s)) {
    const { sure, title } = graphVerdict(s.graph, gapRows(s).length);
    found.push({ tone: sure ? 'success' : 'warning', title, text: sure ? '' : 'Una relazione incerta può essere sbagliata; ogni informazione mancante è un pezzo che il grafo non mostra.',
      ...(gapRows(s).length > 0 && { act: { label: 'Vedi che cosa manca', chosen: { tab: 'gaps' } } }) });
    const map = mapNotice(s);
    if (map) found.push({ tone: map.tone, title: map.title, text: map.message });
  }
  const killed = stage === 'run_and_observe' ? memoryKills(s) : [];
  if (killed.length) {
    found.push({ tone: 'warning', title: 'Memoria dei container esaurita.', items: killed,
      text: 'Rimedio: aumenta «Memoria dei container (GB)», o libera memoria su questo PC, ed esegui di nuovo i comandi.' });
  }
  const undone = actionsOf(s, stage).filter(action => action.note !== '' && !action.waiting && action.state !== STOPPED);
  if (undone.length) {
    found.push({ tone: 'warning', title: `${plural(undone.length, 'azione non conclusa', 'azioni non concluse')}: il risultato è parziale.`, text: '',
      items: undone.map(action => `${action.title}: ${action.note}`) });
  }
  return found;
}
