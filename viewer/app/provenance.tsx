// Where the graph of the run comes from and what it does not know, in the inspector.
import { Column, Icon, Section, Text } from '@acaprino/sigrid/primitives';
import { DescriptionList, Note } from '@acaprino/sigrid/components';
import { number, plural } from '../src/words.ts';
import type { Detail } from './frame.tsx';
import { levelLabel } from './graph.ts';
import { short } from './repository.ts';
import { planGaps } from './plan.ts';
import { passWord } from './notices.ts';
import { ctx, slug } from './snapshot.ts';
import { useModel } from './use-model.ts';

// What the run says it does not know: facts of the run, so they are not announced.
export function Gaps() {
  const gaps = planGaps(useModel());
  if (!gaps.length) return <Text as="p" variant="muted">Nessuna informazione mancante.</Text>;
  return <Column data-selectable=""><Note tone="warning" announce={false} title={plural(gaps.length, 'informazione mancante', 'informazioni mancanti')} items={gaps} /></Column>;
}

function Provenance() {
  const s = useModel();
  const c = ctx(s), graph = s.graph, meta = graph?.meta, opened = Boolean(c?.opened_file);
  return <>
    <Text as="p" variant="muted">{opened ? 'Dati letti dal file di progetto aperto.' : 'Dati registrati nel run selezionato.'}</Text>
    <DescriptionList aria-label="Dati del run" items={[
      { name: 'Repository', value: slug(c) || '—', code: true },
      ...(opened ? [
        { name: 'File di progetto', value: c!.opened_file!, code: true },
        ...(c?.commit ? [{ name: 'Commit', value: short(c.commit), code: true }] : []),
      ] : [
        { name: 'Branch e commit', value: c ? `${c.branch} · ${short(c.commit)}` : '—', code: true },
        { name: 'Run', value: c?.run_id ?? '—', code: true },
      ]),
      { name: 'Grafo costruito', value: meta?.created_at || '—' },
      { name: 'File', value: number(graph?.files) },
      { name: `${levelLabel(graph)} / relazioni`, value: `${graph?.nodes.length ?? '—'} / ${graph?.edges.length ?? '—'}` },
      ...(!opened ? [{ name: 'Passaggio del grafo', value: passWord(s) || '—' }] : []),
      { name: 'Digest dello snapshot', value: meta?.snapshot_digest || '—', code: true },
    ]} />
    <Section title="Limiti dichiarati" level={3} icon={<Icon name="info" />} gap="md">
      <Text as="p" variant="soft">Le relazioni osservate provengono da chiamate registrate durante l’esecuzione. Possono esserci altre chiamate.</Text>
      <Gaps />
    </Section>
  </>;
}

// The name of the run in view, as the heading of the details that are of the whole run.
export function RunName() {
  return slug(ctx(useModel())) || '—';
}

export const PROVENANCE: Detail = { id: 'provenance', title: 'Provenienza del grafo', icon: 'info', name: <RunName />, content: <Provenance /> };
