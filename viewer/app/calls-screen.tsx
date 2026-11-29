// The calls, on the page of the step that links them: why the pass that refines their graph did not go, the map of the system, the calls
// between the modules, those joined to nothing with the reason, and the languages that are in the graph and those that are not.
import { Badge, Button, Cell, Cluster, Column, Icon, Section, Text } from '@acaprino/sigrid/primitives';
import { DescriptionList, Empty, ItemList, ItemRow, Note } from '@acaprino/sigrid/components';
import { DataTable } from '@acaprino/sigrid/table';
import type { DataColumn } from '@acaprino/sigrid/table';
import { Failed, Loading } from '../src/states.tsx';
import { number, plural } from '../src/words.ts';
import { has } from './facet.ts';
import { useFrame } from './frame.tsx';
import { linksNote, passAlert } from './notices.ts';
import { actionsOf, planOf } from './plan.ts';
import { ctx } from './snapshot.ts';
import type { Unlinked } from './snapshot.ts';
import { MapNote } from './states.tsx';
import { actionDetail } from './step-tools.tsx';
import { model, useModel } from './use-model.ts';
import { Board, Search, useChosen, useTight, Verdict } from './work.tsx';

const STEP = 'link_calls';
// Why the calls cannot be joined now is in the note's text.
const WHY = 'links-why';
// The buttons are beside the note, not in it: a note whose tone changes is drawn anew, and would take the focus with it.
function Links() {
  const s = useModel();
  const { go } = useFrame();
  const { tone, title, message, running, reason } = linksNote(s);
  const done = s.server?.links?.state === 'done';
  return <Column>
    <Note tone={tone} title={title}><Text pre id={WHY} data-selectable="">{message}</Text></Note>
    <Cluster><Button variant="outline" loading={running} disabled={!running && reason !== ''} aria-describedby={WHY} onClick={() => { model.findLinks(); }}>
      <Icon name={done ? 'refresh' : 'play'} />{done ? 'Riprova a collegarle' : 'Collega le chiamate'}</Button>
      {reason && <Button variant="ghost" onClick={() => go(model.chooseEngine)}><Icon name="ai" />Scegli il motore</Button>}</Cluster>
  </Column>;
}

type Row = Unlinked['gaps'][number] & { id: string };
const COLUMNS: readonly DataColumn<Row>[] = [
  { id: 'site', header: 'Dove', grow: true, sortValue: row => row.site, cell: row => <Text mono truncate>{row.site}</Text> },
  { id: 'reason', header: 'Motivo', sortValue: row => row.reason, cell: row => <Text variant="soft">{row.reason}</Text> },
];
const FIRST = { query: '' };
const CALL = 'calls.unlinked';

function Open({ found }: { found: Unlinked }) {
  const { search, field, show, detail } = useFrame();
  const tight = useTight();
  const [{ query }, choose] = useChosen(STEP, FIRST);
  const all: Row[] = found.gaps.map((gap, index) => ({ ...gap, id: String(index) })), rows = all.filter(row => has(`${row.site} ${row.symbol} ${row.reason}`, query));
  return <>
    <Search field={search} label="Cerca una chiamata" value={query} onChange={text => choose({ query: text })} said={plural(rows.length, 'chiamata', 'chiamate')}
      on={query !== ''} onClear={() => { choose(FIRST); field?.focus(); }} />
    {found.count > found.gaps.length && <Text as="p" variant="note">Le prime {number(found.gaps.length)} di {number(found.count)}.</Text>}
    <Cell grow><DataTable aria-label="Chiamate non collegate" columns={COLUMNS} rows={rows} rowId={row => row.id} fill virtual={!tight}
      current={detail?.id === CALL ? detail.key : null} empty={<Empty title={all.length ? 'Nessuna chiamata trovata' : 'Tutte le chiamate sono collegate'} />}
      onRowPress={row => show({ id: CALL, key: row.id, title: 'Chiamata non collegata', icon: 'link', name: row.site, content: <DescriptionList items={[
        { name: 'Dove', value: row.site, code: true }, row.symbol ? { name: 'Funzione', value: row.symbol, code: true } : null, { name: 'Motivo', value: row.reason }]} /> })} /></Cell>
  </>;
}

function Unjoined() {
  const s = useModel();
  if (s.server?.links?.state !== 'done') return <Empty title="Le chiamate fra i moduli non sono ancora collegate" description="Quelle che restano scollegate compaiono qui, con il motivo." />;
  return s.unlinkedError ? <Failed title="Le chiamate non collegate non si leggono." cause={s.unlinkedError} retry={model.retryUnlinked} />
    : s.unlinked ? <Open found={s.unlinked} />
    : <Loading label="Lettura delle chiamate non collegate…" />;
}

// The languages that an analyzer resolves, each with how its action went; and those no analyzer does, which are out of the graph.
function Languages() {
  const s = useModel();
  const { show } = useFrame();
  const rows = actionsOf(s, STEP), without = (planOf(s)?.gaps ?? []).filter(gap => gap.kind === 'no-analyzer');
  return <>
    <Section title="Linguaggi analizzati" level={3} icon={<Icon name="code" />}>
      {rows.length ? <ItemList aria-label="Linguaggi analizzati">{rows.map(row =>
        <ItemRow key={row.id} title={row.title.replace('Chiamate: ', '')} wrapTitle description={row.detail} end={<Badge variant="secondary" tone={row.tone}>{row.state}</Badge>}
          onClick={() => show(actionDetail(row))} />)}</ItemList>
        : <Text as="p" variant="muted">Nessun linguaggio da analizzare.</Text>}
    </Section>
    {without.length > 0 && <Section title="Fuori dal grafo" level={3} icon={<Icon name="alert" />}>
      <DescriptionList aria-label="Linguaggi non supportati" items={without.map(gap => ({ name: gap.language ?? gap.kind, value: plural(gap.files ?? 0, 'file', 'file') }))} />
    </Section>}
  </>;
}

export function CallsResult() {
  const s = useModel();
  const alert = passAlert(s), open = s.server?.links?.state === 'done' ? s.unlinked?.count ?? 0 : 0;
  return ctx(s) && <>
    {alert && <Note tone={alert.tone} title={alert.title}><Text pre data-selectable="">{alert.message}</Text></Note>}
    <MapNote />
    {open > 0 && <Verdict tone="warning" title={`${plural(open, 'chiamata non è collegata', 'chiamate non sono collegate')}.`}>Finché restano aperte, nel grafo mancano quelle frecce.</Verdict>}
    <Links />
    <Board name="calls" startLabel="Linguaggi" endLabel="Chiamate non collegate" size={280} start={<Languages />}><Unjoined /></Board>
  </>;
}
