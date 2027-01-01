// The places of the App, in its sidebar: the project and its analysis, what is read of it, the two that work with the engine, and
// the Linux machine of this PC. The code screen is three of them, by what it lists.
import { Count, Icon, Text } from '@acaprino/sigrid/primitives';
import { NavItem, Sidebar, SidebarGroup } from '@acaprino/sigrid/layout';
import type { AppView, SidebarState } from '@acaprino/sigrid/shell';
import { plural } from '../src/words.ts';
import { useProblems } from './code-problems.tsx';
import type { CodeMode, Kept, Place } from './storage.ts';

export type ViewId = Exclude<Place, 'code'> | CodeMode;
type View = AppView<ViewId> & { group?: string };
const READ = 'Leggi il progetto', ENGINE = 'Con il motore', HERE = 'Su questo PC';
export const VIEWS: readonly View[] = [
  { id: 'overview', label: 'Panoramica', icon: 'home', command: 'Vai alla Panoramica' },
  { id: 'analysis', label: 'Analisi', icon: 'layers', command: 'Vai ad Analisi' },
  { id: 'graph', label: 'Grafo', icon: 'graph', command: 'Vai al Grafo', group: READ },
  { id: 'files', label: 'Codice', icon: 'code', command: 'Vai al Codice', group: READ },
  { id: 'changes', label: 'Modifiche', icon: 'history', command: 'Vai alle Modifiche', group: READ },
  { id: 'problems', label: 'Problemi', icon: 'alert', command: 'Vai ai Problemi', group: READ },
  { id: 'exploration', label: 'Esplorazione', icon: 'comment', command: 'Vai all’Esplorazione', group: ENGINE },
  { id: 'engine', label: 'Motore', icon: 'ai', command: 'Vai a Motore e domande', group: ENGINE },
  { id: 'machines', label: 'Macchine', icon: 'cpu', command: 'Vai alle Macchine Linux', group: HERE },
];
const GROUPS = [undefined, READ, ENGINE, HERE];

export const viewOf = (kept: Kept): ViewId => (kept.screen === 'code' ? kept.codeMode : kept.screen);

export function PlacesSidebar({ view, percent, onView, state }: { view: ViewId; percent: number | null; onView: (view: ViewId) => void; state: SidebarState }) {
  const problems = useProblems().length;
  const end: Partial<Record<ViewId, React.ReactNode>> = {
    analysis: percent !== null && <Text variant="note" numeric aria-hidden>{percent}%</Text>,  // heard from the bars of the analysis
    problems: problems > 0 && <Count value={problems} label={plural(problems, 'problema', 'problemi').replace(/^\S+ /, '')} />,
  };
  return <Sidebar aria-label="Viste" {...state} defaultWidth={216}>
    {GROUPS.map(group => <SidebarGroup key={group ?? ''} label={group}>
      {VIEWS.filter(item => item.group === group).map(item => <NavItem key={item.id} icon={<Icon name={item.icon} />} current={item.id === view} end={end[item.id] || undefined} railIndicator
        onClick={() => { state.onOpenChange(false); onView(item.id); }}>{item.label}</NavItem>)}
    </SidebarGroup>)}
  </Sidebar>;
}
