// The change set: the files that differ between the commit analysed and another one, and the change of the one chosen, line by line.
import { Badge, Button, Cell, Cluster, Column, Icon, ScrollArea, Select, Text } from '@acaprino/sigrid/primitives';
import { Empty, FormField, ItemList, ItemRow, Note } from '@acaprino/sigrid/components';
import { FileChangesReview } from '@acaprino/sigrid/code';
import { Failed, Loading } from '../src/states.tsx';
import { number, plural } from '../src/words.ts';
import { baseOptions, changeRow, changeShown, OMITTED } from './changes.ts';
import { canRead } from './code.ts';
import { short } from './repository.ts';
import { model, useModelSlice } from './use-model.ts';

const muted = (text: string) => <Text as="p" variant="muted">{text}</Text>;

// The two commits, beside the title.
export function useComparison(): string | undefined {
  const changes = useModelSlice(s => s.changes);
  return changes?.base ? `${short(changes.base)} → ${short(changes.commit)}` : undefined;
}

export function ChangesList() {
  const changes = useModelSlice(s => s.changes), loading = useModelSlice(s => s.changesLoading), reviewed = useModelSlice(s => s.changeReviewed);
  const chosen = useModelSlice(s => s.changeFile), base = useModelSlice(s => s.changeBase);
  const shown = changeShown(changes, chosen);
  if (!changes) return <Column pad="sm">{loading ? <Loading label="Confronto dei commit…" /> : muted('Il confronto non è disponibile.')}</Column>;
  return <Column pad="sm" gap="md">
    {changes.bases.length > 0 && <FormField label="Confronta con">
      <Select size="sm" value={base || changes.base || ''} options={baseOptions(changes.bases)} onValueChange={model.compareWith} />
    </FormField>}
    {loading ? <Loading label="Confronto dei commit…" /> : <>
      {changes.files.length > 0 && <Text variant="note" role="status">{plural(changes.total, 'file modificato', 'file modificati')} · {number(reviewed.length)} letti</Text>}
      <ItemList aria-label="File modificati">{changes.files.map(file => {
        const row = changeRow(file);
        return <ItemRow key={file.path} leading={<Icon name={reviewed.includes(file.path) ? 'check' : 'file'} />} title={<Text pre>{row.name}</Text>} description={row.about}
          current={file.path === shown?.path} onClick={() => model.showChange(file.path)} />;
      })}</ItemList>
      {changes.total > changes.files.length && <Note tone="warning" announce={false} title={`Sono elencati i primi ${number(changes.files.length)} file su ${number(changes.total)}.`} />}
    </>}
  </Column>;
}

export function ChangeView() {
  const changes = useModelSlice(s => s.changes), loading = useModelSlice(s => s.changesLoading), error = useModelSlice(s => s.changesError);
  const chosen = useModelSlice(s => s.changeFile), reviewed = useModelSlice(s => s.changeReviewed), premap = useModelSlice(s => s.premap);
  const file = changeShown(changes, chosen), cause = error || changes?.cause;
  if (loading) return <Column pad="lg"><Loading label="Confronto dei commit…" /></Column>;
  if (cause) return <Column pad="lg"><Failed title="Confronto non riuscito." cause={cause} retry={model.retryChanges} /></Column>;
  if (!changes) return null;
  if (!changes.base) return <Empty fill title="Nessun commit con cui confrontare" description="Questo è il primo commit della repository e nessun altro è stato analizzato su questo computer." />;
  if (!file) return <Empty fill title="Nessuna modifica" description="I due commit hanno gli stessi file." />;
  const mark = (paths: readonly string[]) => model.setReviewed([...reviewed.filter(path => path !== file.path), ...paths]);
  return <Cell grow><ScrollArea aria-label={`Modifica di ${file.path}`} pad="md">
    <Column gap="md">
      <Cluster>
        <Badge variant="secondary">{changeRow(file).about.split(' · ')[0]}</Badge>
        <Button variant="outline" size="sm" disabled={file.status === 'deleted' || !canRead({ premap }, file.path)} disabledReason="Il file non è tra i sorgenti letti da Daodan."
          onClick={() => model.openCode(file.path)}><Icon name="code" />Leggi il file intero</Button>
      </Cluster>
      {file.omitted && <Note tone="warning" announce={false} title={OMITTED[file.omitted]} />}
      <FileChangesReview key={file.path} files={[file]} revision={`${changes.base} ${changes.commit}`} reviewed={reviewed} onReviewedChange={mark} />
    </Column>
  </ScrollArea></Cell>;
}
