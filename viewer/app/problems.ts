// The problems the run knows, from who found them: the review's findings and the dependency check's advisories, as one list by
// severity. Pure: what the lists and the details say, in the words the page says them.
import type { BadgeTone } from '@acaprino/sigrid/primitives';
import { plural } from '../src/words.ts';
import { neededFor } from './security.ts';
import type { SecurityReport } from './security.ts';

export type Level = 'critical' | 'high' | 'medium' | 'low' | 'unknown';
// A finding as the review kept it (`ui_findings`): any field may be missing, and says so where it is shown.
export type ReviewFinding = {
  file?: string; line?: number; severity?: string; title?: string; premise?: string; trigger?: string; evidence?: string; example?: string;
  fix?: string; confidence?: string | number; request: number;
};
export type Findings = { findings: ReviewFinding[]; gaps: unknown[] };
export type Problem = {
  key: string; origin: 'review' | 'dependencies'; level: Level; title: string; file: string; line: number; about: string;
  texts: { title: string; text: string }[];
};

export const LEVELS: readonly { level: Level; one: string; many: string; group: string; tone?: BadgeTone }[] = [
  { level: 'critical', one: 'critico', many: 'critici', group: 'Critici', tone: 'danger' },
  { level: 'high', one: 'grave', many: 'gravi', group: 'Gravi', tone: 'danger' },
  { level: 'medium', one: 'medio', many: 'medi', group: 'Medi', tone: 'warning' },
  { level: 'low', one: 'lieve', many: 'lievi', group: 'Lievi' },
  { level: 'unknown', one: 'senza gravità', many: 'senza gravità', group: 'Gravità non indicata' },
];
export const ORIGIN: Record<Problem['origin'], string> = { review: 'Review', dependencies: 'Dipendenze' };

// The words of the review's roles and of the advisories (`MODERATE` is GitHub's); any other is a severity not said.
const LEVEL = new Map<string, Level>([['critical', 'critical'], ['high', 'high'], ['medium', 'medium'], ['moderate', 'medium'], ['low', 'low']]);
const levelOf = (word: unknown): Level => (typeof word === 'string' && LEVEL.get(word.toLowerCase())) || 'unknown';
const rank = (level: Level) => LEVELS.findIndex(item => item.level === level);
const worst = (levels: Level[]): Level => levels.reduce((a, b) => (rank(b) < rank(a) ? b : a), 'unknown');
const said = (value: unknown): string => (typeof value === 'string' ? value.trim() : value == null ? '' : JSON.stringify(value));

const ofReview = (item: ReviewFinding, at: number): Problem => {
  const file = said(item.file), line = Number.isInteger(item.line) && item.line! > 0 ? item.line! : 0;
  const title = said(item.title) || said(item.premise) || 'Problema senza titolo';
  return {
    key: `review:${item.request}:${at}`, origin: 'review', level: levelOf(item.severity), title, file, line,
    about: file ? `${file}${line ? `:${line}` : ''}` : 'File non indicato',
    texts: [
      { title: 'Che cosa succede', text: said(item.premise) === title ? '' : said(item.premise) },
      { title: 'Quando', text: said(item.trigger) }, { title: 'Prova', text: said(item.evidence) },
      { title: 'Esempio', text: said(item.example) }, { title: 'Rimedio', text: said(item.fix) },
      { title: 'Certezza', text: said(item.confidence) },
    ].filter(part => part.text),
  };
};

// The advisories of one version of a package are one problem: what the person does about them is one thing, change the version.
function ofDependencies(report: SecurityReport): Problem[] {
  const packages = new Map<string, SecurityReport['findings']>();
  for (const found of report.findings) {
    const key = `${found.ecosystem}:${found.name}@${found.version}`;
    packages.set(key, [...(packages.get(key) ?? []), found]);
  }
  return [...packages].map(([key, found]) => {
    const [first] = found, malware = found.some(item => item.malware);
    const fixed = [...new Set(found.flatMap(item => Object.values(item.sources).flatMap(source => source.fixed)))];
    const file = found.flatMap(item => item.evidence).map(site => site.path || site.file || site.declared_in).find(Boolean) ?? '';
    return {
      key: `dependency:${key}`, origin: 'dependencies', file, line: 0,
      level: malware ? 'critical' : worst(found.flatMap(item => Object.values(item.sources).map(source => levelOf(source.severity)))),
      title: `${first.name} ${first.version}${malware ? ': pacchetto malevolo' : ''}`,
      about: [first.ecosystem, plural(found.length, 'avviso', 'avvisi'), neededFor(first.scope)].filter(Boolean).join(' · '),
      texts: [
        { title: 'Avvisi', text: found.map(item => item.id).join('\n') },
        { title: 'Rimedio', text: malware ? 'Togli il pacchetto e verifica da dove arriva.' : fixed.length ? `Versioni corrette: ${fixed.join(', ')}` : '' },
        { title: 'Dove è indicato', text: file },
        { title: 'Fonti', text: [...new Set(found.flatMap(item => Object.values(item.sources).map(source => source.url)))].join('\n') },
      ].filter(part => part.text),
    } satisfies Problem;
  });
}

// The worst first; those of the same severity as they were found.
export const problemsOf = (findings: Findings | null, security: SecurityReport | null): Problem[] =>
  [...(findings?.findings ?? []).map(ofReview), ...(security ? ofDependencies(security) : [])].sort((a, b) => rank(a.level) - rank(b.level));

export const problemGroups = (problems: readonly Problem[]) =>
  LEVELS.flatMap(level => { const rows = problems.filter(item => item.level === level.level); return rows.length ? [{ ...level, rows }] : []; });
// «1 critico, 2 medi».
export const problemSummary = (problems: readonly Problem[]): string =>
  problemGroups(problems).map(group => plural(group.rows.length, group.one, group.many)).join(', ');
