// Profile selector helpers, edge profile labels and flow divergence rows shared by the map and the App (`T2.F.5`).
import type { FlowDetail, FlowDivergence } from './projection.ts';
import { plural, proofLabel } from './words.ts';

export const ALL_PROFILES = '';

export type DivergenceBranchRow = {
  profile: string;
  target: string;
  shownTarget: string;
  targetLabel: string;
  codeSite: string;
  configSite: string;
  condition: string;
  grade: string;
  gradeLabel: string;
  meta: string;
};

export type DivergenceRow = {
  key: string;
  node: string;
  shownNode: string;
  nodeLabel: string;
  codeSite: string;
  branches: DivergenceBranchRow[];
};

export function normalizeProfile(value: unknown): string | null {
  if (typeof value !== 'string') return null;
  const trimmed = value.trim();
  return trimmed ? trimmed : null;
}

export function reconcileProfile(selected: string | null, available?: readonly string[]): string | null {
  if (selected === null) return null;
  if (!available || available.length === 0) return null;
  return available.includes(selected) ? selected : null;
}

export function profileOptions(profiles: readonly string[]): { value: string; label: string }[] {
  return [
    { value: ALL_PROFILES, label: 'Tutti i profili' },
    ...profiles.map(profile => ({ value: profile, label: profile })),
  ];
}

export function profileParam(profile: string | null | undefined): Record<string, string> {
  const clean = normalizeProfile(profile);
  return clean ? { profile: clean } : {};
}

export function edgeProfileLabel(edge: { profile?: string; condition?: string }): string {
  return [
    edge.profile ? `profilo ${edge.profile}` : '',
    edge.condition ? `se ${edge.condition}` : '',
  ].filter(Boolean).join(' · ');
}

export function divergenceSummary(count: number | undefined): string | null {
  if (!count || count <= 0) return null;
  return plural(count, 'divergenza', 'divergenze');
}

export function divergingNodeIds(flow: FlowDetail | null): Set<string> {
  const ids = new Set<string>();
  for (const item of flow?.divergences ?? []) {
    if (item.shown_node) ids.add(item.shown_node);
  }
  return ids;
}

function gradeWords(grade: string | undefined): string {
  if (!grade) return '';
  const shown = proofLabel(grade);
  if (shown) return shown;
  return grade === 'confirmed' ? 'confermata' : grade;
}

function rowOfDivergence(div: FlowDivergence, nameOf: (id: string) => string): DivergenceRow {
  const codeSite = div.site ?? '';
  const branches: DivergenceBranchRow[] = div.branches.map(branch => {
    const targetLabel = nameOf(branch.shown_target || branch.target);
    const branchCode = branch.code_site ?? codeSite;
    const configSite = branch.config_site ?? '';
    const condition = branch.condition ?? '';
    const grade = branch.grade ?? '';
    const gradeLabel = gradeWords(grade);
    const meta = [
      condition ? `se ${condition}` : '',
      configSite,
      branchCode,
      gradeLabel,
    ].filter(Boolean).join(' · ');
    return {
      profile: branch.profile,
      target: branch.target,
      shownTarget: branch.shown_target || branch.target,
      targetLabel,
      codeSite: branchCode,
      configSite,
      condition,
      grade,
      gradeLabel,
      meta,
    };
  });
  return {
    key: `${div.node}@${codeSite}`,
    node: div.node,
    shownNode: div.shown_node,
    nodeLabel: nameOf(div.shown_node),
    codeSite,
    branches,
  };
}

export function divergenceRows(flow: FlowDetail | null, nameOf: (id: string) => string): DivergenceRow[] {
  if (!flow?.divergences?.length) return [];
  return flow.divergences.map(div => rowOfDivergence(div, nameOf));
}
