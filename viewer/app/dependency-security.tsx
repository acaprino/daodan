import { useMemo, useState } from 'react';
import { Button, Cluster, Column, Select, Text } from '@acaprino/sigrid/primitives';
import { DescriptionList, FormField, Note, SearchField } from '@acaprino/sigrid/components';
import { causeOf } from '../src/http.ts';
import { Fold, List } from '../src/listed.tsx';
import { againOff, planOf } from './plan.ts';
import { coordinate, date, receipt, securityRows, words } from './security.ts';
import type { Receipt, SecurityReport } from './security.ts';
import { ctx } from './snapshot.ts';
import { model, useModel } from './use-model.ts';

const PAGE = 15;

function Details({ report }: { report: SecurityReport }) {
  const [query, search] = useState(''), [group, filter] = useState(''), [shown, show] = useState(PAGE);
  const rows = useMemo(() => securityRows(report), [report]);
  const categories = [...new Set(rows.map(row => row.group))];
  const text = query.trim().toLowerCase();
  const found = rows.filter(row => (!group || row.group === group) &&
    (!text || [row.label, ...row.lines].some(line => line.toLowerCase().includes(text))));
  return <Column>
    <FormField label="Tipo di risultato">
      <Select size="sm" value={group || 'all'} options={[{ value: 'all', label: 'Tutti i risultati' },
        ...categories.map(value => ({ value, label: value }))]} onValueChange={value => { filter(value === 'all' ? '' : value); show(PAGE); }} />
    </FormField>
    <SearchField aria-label="Cerca nel rapporto" placeholder="Pacchetto, versione, avviso o file…" value={query}
      onValueChange={value => { search(value); show(PAGE); }} />
    <Text variant="note" role="status">{found.length ? `${Math.min(shown, found.length)} di ${found.length} risultati` : 'Nessun risultato per questi filtri.'}</Text>
    <List label="Dettagli della verifica" items={found.slice(0, shown).map(row =>
      <Fold key={row.id} label={row.label} summary={row.group}>
        <List label="Evidenze" items={row.lines.map((line, at) => <Text key={at} pre data-selectable="">{line}</Text>)} />
      </Fold>)} />
    {/* With everything in sight the button stays, off, and says why: the focus stays on it. */}
    {found.length > PAGE && <Button variant="outline" disabled={found.length <= shown} disabledReason="I risultati sono già tutti in vista."
      onClick={() => show(shown + PAGE)}>Mostra altri risultati</Button>}
  </Column>;
}

function Summary({ data }: { data: Receipt }) {
  const c = data.coverage;
  const coverage = c && <DescriptionList aria-label="Copertura dell’inventario" items={[
    { name: 'Componenti identificati', value: String(c.total) },
    { name: 'Verificati con fonti aggiornate', value: String(c.checked) },
    { name: 'Versione da determinare', value: String(c.uncertain) },
    { name: 'Ecosistema non coperto', value: String(c.unsupported) },
    { name: 'Verifica incompleta', value: String(c.incomplete) },
    { name: 'Componenti con avvisi', value: String(c.affected) },
    { name: 'Di cui segnalati come malevoli', value: String(c.malware) },
  ]} />;
  if (data.state === 'unavailable') return <Column><Note tone="warning" title="Dipendenze non verificate">
    <Text pre data-selectable="">{data.reason === 'run daodan security update or sync first'
      ? 'Catalogo locale assente. Esegui daodan security update oppure sincronizza il catalogo e ripeti il controllo.'
      : data.reason === 'stale dependency evidence, refresh the snapshot first'
        ? 'I dati delle dipendenze sono cambiati. Ripeti l’analisi per aggiornarli.' : data.reason}</Text>
  </Note>{coverage}</Column>;
  const reasons = Object.entries(data.gaps ?? {}).map(([kind, count]) => `${words(kind)} (${count})`);
  return <Column>
    {data.state === 'partial' && <Note tone="warning" title="Copertura parziale">
      {reasons.join(' · ') || 'Alcune versioni o fonti non sono state verificate.'}
    </Note>}
    {!!data.registry && <Note tone="warning" title="Avvisi sulle versioni indicate dai tag npm">
      Il registro indica una versione diversa da quella installata. Gli avvisi sul tag sono conteggiati a parte.
    </Note>}
    {coverage}
    <DescriptionList aria-label="Esito del controllo" items={[
      ...(!c ? [{ name: 'Versioni verificate', value: String(data.checked) }] : []),
      { name: 'Segnalazioni', value: String(data.findings) },
      { name: 'Richieste con possibili corrispondenze', value: String(data.possible) },
      { name: 'Avvisi sui rilasci', value: String(data.releases) },
      ...(data.registry !== undefined ? [{ name: 'Avvisi sui tag npm', value: String(data.registry) }] : []),
      ...(data.oldest_check ? [{ name: 'Controllo più vecchio delle fonti disponibili', value: date(data.oldest_check) }] : []),
    ]} />
    {data.alerts.map(item => <Note key={coordinate(item)} tone={item.malware ? 'error' : 'warning'}
      title={item.malware ? 'Pacchetto segnalato come malevolo' : 'Versione interessata da un avviso'}>
      <Text data-selectable="">{coordinate(item)}</Text>
    </Note>)}
  </Column>;
}

function Check({ saved, run, blocked }: { saved: Receipt; run: string; blocked: boolean }) {
  const [report, setReport] = useState<SecurityReport>(), [busy, setBusy] = useState(false), [error, failed] = useState('');
  async function check() {
    setBusy(true);
    failed('');
    try {
      const current = await model.recheckSecurity();
      if (current.run_id !== run) throw new Error('Il run attivo è cambiato.');
      setReport(current);
    } catch (reason) {
      failed(causeOf(reason) || 'Verifica l’analisi attiva e riprova.');
    } finally {
      setBusy(false);
    }
  }
  return <Column>
    <Text variant="strong">{report ? 'Ricontrollo sul catalogo locale' : 'Risultato salvato con l’analisi'}</Text>
    {report?.findings.some(f => f.malware) && <Note tone="error" title="Pacchetti segnalati come malevoli">
      Verifica le versioni e i percorsi nelle evidenze prima di ripetere l’installazione.
    </Note>}
    <Summary data={report ? receipt(report) : saved} />
    <Text variant="note">{!report && saved.state !== 'unavailable' && saved.findings > saved.alerts.length && 'Sono visibili le prime cinque segnalazioni. '}
      Il ricontrollo mostra i dettagli usando il catalogo locale. Il rapporto salvato in security.json resta invariato.</Text>
    {!blocked && <Cluster>
      <Button variant="outline" loading={busy} disabled={busy} onClick={check}>Ricontrolla dipendenze</Button>
      {report && <Button variant="ghost" disabled={busy} onClick={() => { setReport(undefined); failed(''); }}>Torna al risultato salvato</Button>}
    </Cluster>}
    {error && <Note tone="warning" title="Ricontrollo non riuscito">Il risultato visualizzato è quello precedente. {error}</Note>}
    {report && (report.state !== 'unavailable' || !!report.components?.length) && !busy && <Details report={report} />}
  </Column>;
}

export function DependencySecurity() {
  const s = useModel(), run = ctx(s)?.run_id ?? '';
  const step = planOf(s)?.steps.find(row => row.id === 'check_dependencies');
  if (!step?.security) return <Text>Il rapporto sarà disponibile al termine del controllo.</Text>;
  return <Check key={JSON.stringify([run, step.ended_at, step.security])} saved={step.security} run={run} blocked={!run || !!againOff(s)} />;
}
