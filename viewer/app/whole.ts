// Whether the graph has the whole window: on its screen, or on the page of the last step while that shows it. It draws nothing.
import { complete, ctx } from './snapshot.ts';
import type { Snapshot } from './snapshot.ts';

const STEP = 'assemble_graph';
export function graphShown(s: Pick<Snapshot, 'kept' | 'server'> & { planGraph?: boolean }): boolean {
  if (!ctx(s)) return false;
  if (s.kept.screen === 'graph') return true;
  if (s.planGraph) return false;
  return s.kept.screen === 'analysis' && s.kept.analysisStage === STEP && (!complete(s) || (s.kept.chosen[STEP]?.tab ?? 'graph') === 'graph');
}
export const wholeGraph = (s: Pick<Snapshot, 'kept' | 'server'> & { planGraph?: boolean }): boolean => s.kept.graphWhole && graphShown(s);
