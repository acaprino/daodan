// Saved receipts belong to the plan. A recheck reads the current catalog and never changes that receipt.
type Alert = { ecosystem: string; name: string; version: string; id: string; malware: boolean; scope?: string[] };
type Coverage = {
  total: number; checked: number; uncertain: number; unsupported: number; incomplete: number; affected: number; malware: number;
};
type State = { coverage?: Coverage; state: 'ready' | 'partial' | 'unavailable'; reason?: string; checked?: number; gaps?: Record<string, number> };
type Counts = {
  findings: number; possible: number; releases: number; registry?: number; oldest_check?: number | null; alerts: Alert[];
};
export type Receipt = State & (Counts | ({ state: 'unavailable' } & Partial<Counts>));
type Site = {
  kind: string; path?: string; file?: string; root?: string; module?: string; marker?: string; line?: number;
  declared_in?: string; location?: string; alias?: string; source?: string; sources?: string[]; name?: string; ecosystem?: string;
  group?: string; target?: string; observed_at?: number; direct?: boolean; context?: string; manager?: string;
  version?: string; requirement?: string; reference?: string; version_from?: string; origin?: string;
};
type Finding = Alert & {
  sources: Record<string, { severity?: string; fixed: string[]; url: string }>;
  kev: Record<string, string>; epss: Record<string, number>; evidence: Site[];
};
type Candidate = { id: string; malware: boolean; version?: string; introduced?: string; before?: string; last_affected?: string };
export type SecurityReport = State & {
  components?: {
    ecosystem: string; name: string; category: string; state: string; version?: string; requirement?: string; origin?: string;
    affected?: boolean; malware?: boolean; scope?: string[]; evidence: Site[];
  }[];
  run_id: string; findings: Finding[]; coverage_gaps?: Site[];
  feeds?: Record<string, { state: string; checked?: number }>;
  unresolved: { name: string; ecosystem: string; requirement?: string; reason: string; evidence: Site; candidates: Candidate[] }[];
  tags: { name: string; tag: string; observed_at?: number; installed_version: string; version?: string; root: string; findings: Finding[] }[];
  releases: { purl: string; version: string; eol?: boolean; end?: string; latest?: string; url: string; evidence: Site[] }[];
};

const labels: Record<string, string> = {
  checked: 'Verificato', stale_feed: 'Fonte non aggiornata', package: 'Pacchetto', system: 'Pacchetto di sistema',
  image: 'Immagine', native: 'Libreria nativa', external: 'Componente esterno', tool: 'Strumento',
  declared: 'Dichiarata', resolved: 'Risolta', installed: 'Installata', locked: 'Lockfile', referenced: 'Riferimento indicizzato',
  registry: 'Registro', toolchain: 'Ambiente', ready: 'Aggiornata', stale: 'Scaduta', missing: 'Assente', error: 'Aggiornamento fallito',
  unsupported_ecosystem: 'Ecosistema non coperto', unsupported_source: 'Fonte non pubblica o non provata', missing_version: 'Versione assente', unsupported_version: 'Versione non interpretabile',
  possible_match: 'Possibile corrispondenza', not_resolved: 'Versione da risolvere', unresolved_version: 'Versione incerta',
  missing_feed: 'Fonte assente', declarations_without_resolution: 'Dichiarazioni senza risoluzione', unresolved_tag: 'Tag non risolto',
  ignored_lock_entries: 'Voci escluse dal lockfile', incomplete_node_installation: 'Installazione Node incompleta',
  no_resolved_packages: 'Nessuna versione risolta', node_installation_unavailable: 'Installazione Node non disponibile',
  installed_evidence_unavailable: 'Indice incompleto o non aggiornato', uncomparable_advisories: 'Avvisi non confrontabili',
  compose_not_read: 'Configurazione Compose illeggibile',
  dependency_unresolved: 'Dipendenza non risolta', manifest_unreadable: 'Manifesto illeggibile', lockfile_unreadable: 'Lockfile illeggibile', restore_failed: 'Ripristino fallito', model_failed: 'Lettura del modello fallita',
  malicious_dependency_refused: 'Ripristino bloccato per pacchetto malevolo', dependency_check_unavailable: 'Controllo preliminare non disponibile',
  model_partial: 'Modello incompleto', model_not_run: 'Modello non eseguito', source_failed: 'Lettura fallita',
  source_unavailable: 'Lettore non disponibile', toolchain_unavailable: 'Ambiente non disponibile', host_denied: 'Host negato',
  approval_required: 'Approvazione necessaria', model_unit_missing: 'Modulo assente', local_dependency_refused: 'Dipendenza locale esclusa',
};
export const words = (value: string) => labels[value] ?? value;
export const date = (seconds?: number | null) => seconds ? new Date(seconds * 1000).toLocaleString('it-IT') : 'Data non disponibile';
const join = (...parts: unknown[]) => parts.filter(Boolean).join(' · ');
const NEEDS: Record<string, string> = { runtime: 'la produzione', dev: 'lo sviluppo', build: 'la compilazione', optional: 'una parte opzionale' };
const every = new Intl.ListFormat('it');
// What the project needs a package for, as its evidence proves: more than one when it is shared. `unknown`: its lockfile marks nothing.
export const neededFor = (scope: string[] = []) => {
  const known = every.format(scope.flatMap(need => NEEDS[need] ?? []));
  return known && `Per ${known}${scope.includes('unknown') ? ', forse anche per altro' : ''}`;
};
export const coordinate = (item: Alert) => join(item.ecosystem, `${item.name}@${item.version}`, item.id, neededFor(item.scope));
const site = (s: Site) => join(words(s.kind), s.ecosystem, s.name, s.module, s.path || s.file || s.declared_in || s.root,
  s.line && `riga ${s.line}`, s.path && s.declared_in !== s.path && s.declared_in,
  s.marker, s.group, s.target, s.alias, s.location,
  s.direct === true ? 'Diretta' : s.direct === false ? 'Transitiva' : '', s.context, s.manager, s.reference, s.version_from,
  s.version, s.requirement, s.source, s.sources?.join(', '), s.observed_at && date(s.observed_at));
const sources = (f: Finding) => [
  ...Object.entries(f.sources).flatMap(([id, s]) => [join(id, s.severity, s.fixed.length && 'Correzioni pubblicate ' + s.fixed.join(', ')), s.url]),
  ...Object.entries(f.kev).map(([id, day]) => `CISA KEV · ${id} · ${day}`),
  ...Object.entries(f.epss).map(([id, n]) => `EPSS · ${id} · ${n.toLocaleString('it-IT', { style: 'percent', maximumFractionDigits: 3 })}`),
];

export function receipt(report: SecurityReport): Receipt {
  const times = Object.values(report.feeds ?? {}).flatMap(f => f.checked ? [f.checked] : []);
  return { ...report, oldest_check: times.length ? Math.min(...times) : null, alerts: [], findings: report.findings.length,
    possible: report.unresolved.filter(r => r.candidates.length).length, releases: report.releases.length,
    registry: report.tags.reduce((sum, tag) => sum + tag.findings.length, 0) };
}

export function securityRows(report: SecurityReport) {
  return [
    ...report.findings.map(f => ({ group: f.malware ? 'Pacchetti malevoli' : 'Altri avvisi', label: coordinate(f),
      lines: [...f.evidence.map(site), ...sources(f)] })),
    ...report.tags.map(t => ({ group: 'Tag npm', label: join(t.name, t.tag, t.version ?? 'Non risolto', t.findings.length && 'Con avvisi'),
      lines: [join('Installata', t.installed_version, t.root, t.observed_at && date(t.observed_at)), ...t.findings.flatMap(f => [coordinate(f), ...sources(f)])] })),
    ...report.unresolved.map(u => ({ group: u.candidates.length ? 'Corrispondenze possibili' : 'Versioni incerte',
      label: join(u.ecosystem, u.name, u.requirement, words(u.reason)), lines: [site(u.evidence), ...u.candidates.map(c =>
        join(c.id, c.malware && 'Pacchetto malevolo', c.version, c.introduced && 'Da ' + c.introduced, c.before && 'Prima di ' + c.before,
          c.last_affected && 'Fino a ' + c.last_affected))] })),
    ...report.releases.map(r => ({ group: 'Rilasci', label: join(r.purl, r.version, r.eol && 'Supporto terminato', r.latest),
      lines: [...r.evidence.map(site), join(r.end && 'Fine supporto ' + r.end, r.url)] })),
    ...(report.components ?? []).map(c => ({ group: 'Inventario · ' + c.ecosystem,
      label: join(c.name, c.version ?? c.requirement, words(c.state), neededFor(c.scope)),
      lines: [join(c.ecosystem, words(c.category), c.origin && 'Da ' + (c.origin === 'file:' ? 'una cartella locale' : c.origin), c.malware ? 'Segnalato come malevolo' : c.affected && 'Con avvisi'), ...c.evidence.map(site)] })),
    ...(report.coverage_gaps ?? []).filter(g => !report.components || !['unsupported_ecosystem', 'unsupported_source', 'missing_feed'].includes(g.kind)).map(g => ({ group: 'Lacune', label: join(words(g.kind), g.name || g.path || g.source), lines: [site(g)] })),
    ...Object.entries(report.feeds ?? {}).map(([name, f]) => ({ group: 'Fonti', label: join(name, words(f.state)), lines: [date(f.checked)] })),
  ].map((row, id) => ({ ...row, id }));
}
