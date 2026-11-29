// The entry points, on the page of the step that finds them: filtered by what they are and by module, each with the function that answers
// and, once the analysis is over, the way to its path.
import { useMemo } from 'react';
import { Badge, Button, Cell, Cluster, Column, Icon, Text } from '@acaprino/sigrid/primitives';
import { DescriptionList, Empty } from '@acaprino/sigrid/components';
import { DataTable } from '@acaprino/sigrid/table';
import type { DataColumn } from '@acaprino/sigrid/table';
import { Failed, Loading } from '../src/states.tsx';
import { plural } from '../src/words.ts';
import { entriesIn, entriesVerdict, entryModules, entryRows, whatFacet } from './entries.ts';
import type { EntryRow } from './entries.ts';
import { ALL } from './facet.ts';
import { useFrame } from './frame.tsx';
import { complete } from './snapshot.ts';
import type { Entry } from './snapshot.ts';
import { model, useModel } from './use-model.ts';
import { Board, choseOn, Facet, Search, useChosen, useColumns, useTight, Verdict } from './work.tsx';

const STEP = 'find_entry_points';
const COLUMNS: readonly DataColumn<EntryRow>[] = [
  { id: 'what', header: 'Tipo', sortValue: row => row.what, cell: row => <Badge variant="secondary">{row.what}</Badge> },
  { id: 'name', header: 'Ingresso', grow: true, sortValue: row => row.name, cell: row => <Text mono truncate>{row.name}</Text> },
  { id: 'handler', header: 'Funzione', sortValue: row => row.handler, cell: row => <Text variant="soft">{row.handler || '—'}</Text> },
  { id: 'module', header: 'Modulo', sortValue: row => row.module, cell: row => <Text variant="soft">{row.module}</Text> },
];
const FIRST = { query: '', what: ALL, module: ALL };
const ENTRY = 'entries.entry';

function EntryDetails({ row }: { row: EntryRow }) {
  const s = useModel();
  const { go } = useFrame();
  const follow = () => go(() => {
    choseOn('assemble_graph', { tab: 'paths' });
    model.selectStage('assemble_graph');
  });
  return <Column gap="lg">
    <DescriptionList items={[
      { name: 'Tipo', value: [row.kind, row.method].filter(Boolean).join(' · ') || '—' }, row.handler ? { name: 'Funzione', value: row.handler, code: true } : null,
      { name: 'File', value: row.site, code: true }, { name: 'Modulo', value: row.module },
    ]} />
    {complete(s) && <Cluster><Button variant="outline" size="sm" onClick={follow}><Icon name="branch" />Vai ai percorsi</Button></Cluster>}
  </Column>;
}

function Entries({ entries }: { entries: readonly Entry[] }) {
  const { premap } = useModel();
  const { search, field, show, detail } = useFrame();
  const tight = useTight();
  const [chosen, choose] = useChosen(STEP, FIRST);
  const units = premap?.units;
  const all = useMemo(() => entryRows(entries, units ?? []), [entries, units]);
  const kinds = useMemo(() => whatFacet(all), [all]), modules = useMemo(() => entryModules(all), [all]);
  const rows = entriesIn(all, chosen), { title, text } = entriesVerdict(all, units ?? []);
  return <>
    <Verdict tone="info" title={title}>{units && text}</Verdict>
    <Board name="entries" startLabel="Filtri" endLabel="Punti di ingresso" size={240} start={<>
      <Facet title="Tipo" icon="gateway" value={chosen.what} rows={kinds} onChange={what => choose({ what })} />
      <Facet title="Modulo" icon="package" value={chosen.module} rows={modules} onChange={module => choose({ module })} />
    </>}>
      <Search field={search} label="Cerca un ingresso" value={chosen.query} onChange={query => choose({ query })}
        said={plural(rows.length, 'ingresso', 'ingressi')} on={chosen.query !== '' || chosen.what !== ALL || chosen.module !== ALL}
        onClear={() => { choose(FIRST); field?.focus(); }} />
      <Cell grow><DataTable aria-label="Punti di ingresso" columns={useColumns(COLUMNS, ['what', 'name'])} rows={rows} rowId={row => row.id} fill virtual={!tight}
        current={detail?.id === ENTRY ? detail.key : null} empty={<Empty title="Nessun ingresso trovato" description={all.length ? 'Cambia la ricerca o i filtri.' : undefined} />}
        onRowPress={row => show({ id: ENTRY, key: row.id, title: 'Punto di ingresso', icon: 'gateway', name: row.name, content: <EntryDetails row={row} /> })} /></Cell>
    </Board>
  </>;
}

export function EntriesResult() {
  const s = useModel();
  const step = s.server?.run?.plan?.steps.find(one => one.id === STEP);
  if (step?.state === 'failed') return <Empty title="Nessun punto di ingresso" description="Il passo non è riuscito: premi «Rianalizza» per rifarlo." />;
  if (step?.state !== 'done' && step?.state !== 'skipped') return <Empty title="Il passo non è ancora concluso" description="I punti di ingresso compaiono qui appena sono trovati." />;
  return s.entriesError ? <Failed title="I punti di ingresso non si leggono." cause={s.entriesError} retry={model.retryEntries} />
    : s.entries ? <Entries entries={s.entries} />
    : <Loading label="Lettura dei punti di ingresso…" />;
}
