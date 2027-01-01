// The calls, on the page of the step that links them: why the pass that refines their graph did not go, the map of the system, the calls
// between the modules, those joined to nothing with the reason, and the languages that are in the graph and those that are not.
import { Badge, Button, Cluster, Column, Grid, Icon, ScrollArea, Section, Text } from '@acaprino/sigrid/primitives';
import { DescriptionList, Empty, ItemList, ItemRow, Note } from '@acaprino/sigrid/components';
import { Failed, Loading } from '../src/states.tsx';
import { number, plural } from '../src/words.ts';
import { has } from './facet.ts';
import { useFrame } from './frame.tsx';
import { linksNote, passAlert } from './notices.ts';
import { actionsOf, planOf } from './plan.ts';
import { ctx, isOpenedFile } from './snapshot.ts';
import type { Unlinked } from './snapshot.ts';
import { MapNote } from './states.tsx';
import { actionDetail } from './step-tools.tsx';
import { model, useModel } from './use-model.ts';
import { Search, useChosen } from './work.tsx';

const STEP = 'link_calls';
// Why the calls cannot be joined now is in the note's text.
const WHY = 'links-why';
// The buttons are beside the note, not in it: a note whose tone changes is drawn anew, and would take the focus with it.
function Links() {
  const s = useModel();
  const { go } = useFrame();
  const { tone, title, message, running, reason } = linksNote(s);
  const done = s.server?.links?.state === 'done', open = done ? s.unlinked?.count ?? 0 : 0;
  const needsEngine = !s.server?.engine?.engine && !isOpenedFile(s);
  return <Column>
    <Note tone={open ? 'warning' : tone} announce={!open} title={open ? `${plural(open, 'chiamata non è collegata', 'chiamate non sono collegate')}.` : title}><Text pre id={WHY} data-selectable="">{message}</Text></Note>
    <Cluster><Button variant="outline" loading={running} disabled={!running && reason !== ''} aria-describedby={WHY} onClick={() => { model.findLinks(); }}>
      <Icon name={done ? 'refresh' : 'play'} />{done ? 'Riprova a collegarle' : 'Collega le chiamate'}</Button>
      {needsEngine && <Button variant="ghost" onClick={() => go(model.chooseEngine)}><Icon name="ai" />Scegli il motore</Button>}</Cluster>
  </Column>;
}

const FIRST = { query: '' };
function Open({ found }: { found: Unlinked }) {
  const { search, field, show, detail } = useFrame();
  const [{ query }, choose] = useChosen(STEP, FIRST);
  const rows = found.gaps.map((gap, index) => ({ ...gap, id: String(index) })).filter(row => has(`${row.site} ${row.symbol} ${row.reason}`, query));
  if (found.available === false) return <Empty title="Collegamenti da verificare" description="I dati sulle chiamate non sono disponibili." />;
  if (!found.gaps.length) return <Empty title="Nessuna chiamata irrisolta tra quelle analizzate"
    description={found.source_gap_count ? 'Alcune fonti sono incomplete. Consulta le lacune della mappa.' : undefined} />;
  return <>
    <Search field={search} label="Cerca una chiamata" value={query} onChange={text => choose({ query: text })} said={plural(rows.length, 'chiamata', 'chiamate')}
      on={query !== ''} onClear={() => { choose(FIRST); field?.focus(); }} />
    {found.count > found.gaps.length && <Text as="p" variant="note">Le prime {number(found.gaps.length)} di {number(found.count)}.</Text>}
    {rows.length ? <ScrollArea bounded aria-label="Elenco delle chiamate non collegate"><ItemList aria-label="Chiamate non collegate">{rows.map(row =>
      <ItemRow key={row.id} title={<Text mono>{row.site}</Text>} wrapTitle description={row.reason} end={<Icon name="chevron" />} current={detail?.id === CALL && detail.key === row.id}
        onClick={() => show({ id: CALL, key: row.id, title: 'Chiamata non collegata', icon: 'link', name: row.site, content: <DescriptionList items={[
          { name: 'Dove', value: row.site, code: true }, row.symbol ? { name: 'Funzione', value: row.symbol, code: true } : null, { name: 'Motivo', value: row.reason },
          row.candidates?.length ? { name: 'Destinazioni possibili', value: row.candidates.join(', '), code: true } : null,
          row.remedy ? { name: 'Come verificare', value: row.remedy } : null]} /> })} />)}
    </ItemList></ScrollArea> : <Empty title="Nessuna chiamata trovata" description="Cambia la ricerca." />}
  </>;
}
const CALL = 'calls.unlinked';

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
  return <Grid min="lg" gap="xl">
    <Section title="Linguaggi analizzati" level={3} icon={<Icon name="code" />}>
      {rows.length ? <ItemList flush aria-label="Linguaggi analizzati">{rows.map(row =>
        <ItemRow key={row.id} title={row.title.replace('Chiamate: ', '')} wrapTitle description={row.detail} end={<Badge variant="secondary" tone={row.tone}>{row.state}</Badge>}
          onClick={() => show(actionDetail(row))} />)}</ItemList>
        : <Text as="p" variant="muted">Nessun linguaggio da analizzare.</Text>}
    </Section>
    {without.length > 0 && <Section title="Fuori dal grafo" level={3} icon={<Icon name="alert" />}>
      <DescriptionList aria-label="Linguaggi non supportati" items={without.map(gap => ({ name: gap.language ?? gap.kind, value: plural(gap.files ?? 0, 'file', 'file') }))} />
    </Section>}
  </Grid>;
}

export function CallsResult() {
  const s = useModel();
  const alert = passAlert(s);
  return ctx(s) && <>
    {alert && <Note tone={alert.tone} title={alert.title}><Text pre data-selectable="">{alert.message}</Text></Note>}
    <MapNote />
    <Links />
    <Section title="Chiamate non collegate" level={3} icon={<Icon name="link" />} gap="md"><Unjoined /></Section>
    <Languages />
  </>;
}
