// What the pages of the steps are made of: what came out of the step, in words; the filters, beside the list that takes the rest; and
// what is chosen of them, kept by step.
import { useState } from 'react';
import type { ReactNode, Ref } from 'react';
import { useFocusKept } from '@acaprino/sigrid/shell';
import { useMedia } from '@acaprino/sigrid';
import { Button, Cell, Cluster, Column, Grid, Icon, ScrollArea, Section, Text } from '@acaprino/sigrid/primitives';
import type { IconName } from '@acaprino/sigrid/primitives';
import { ItemList, ItemRow, SearchField } from '@acaprino/sigrid/components';
import { SplitPane } from '@acaprino/sigrid/layout';
import { Fold } from '../src/listed.tsx';
import { number } from '../src/words.ts';
import { ALL } from './facet.ts';
import type { FacetRow } from './facet.ts';
import { model, useModelSlice } from './use-model.ts';

// Where a list beside its filters has no room, across or down: the page is one column, and scrolls whole.
export const useTight = () => useMedia('(width < 1000px), (height < 640px)');
export const useNarrow = () => useMedia('(width < 620px)');
// On a phone a table keeps two or three columns; the others are in the details of a row.
export function useColumns<Column extends { id: string }>(columns: readonly Column[], narrow: readonly string[]): readonly Column[] {
  return useNarrow() ? columns.filter(column => narrow.includes(column.id)) : columns;
}

// The relations of the graph as a list, and back to the drawing.
export function ListButton({ disabled = false }: { disabled?: boolean } = {}) {
  const list = useModelSlice(s => s.kept.graphList);
  return <Button variant="ghost" size="icon-sm" disabled={disabled} aria-label="Elenco delle relazioni" aria-pressed={list} onClick={() => model.keep({ graphList: !list })}>
    <Icon name="bulletList" /></Button>;
}
// The graph alone in the window, and back.
export const toggleWhole = () => model.keep({ graphWhole: !model.snapshot().kept.graphWhole });
export function WholeButton({ disabled = false }: { disabled?: boolean } = {}) {
  const whole = useModelSlice(s => s.kept.graphWhole);
  return <Button variant="ghost" size="icon-sm" disabled={disabled} aria-label="Grafo a tutta finestra" aria-pressed={whole} onClick={toggleWhole}>
    <Icon name={whole ? 'windowRestore' : 'windowMaximize'} /></Button>;
}

// The filters at the start and the list that takes the rest. `first`: they come before it where the page is one column too.
export function Board({ name, start, startLabel, endLabel, size, first, children }: {
  name: string; start: ReactNode; startLabel: string; endLabel: string; size: number; first?: boolean; children: ReactNode;
}) {
  const tight = useTight();
  const [panes, setPanes] = useState<1 | 2>(2);
  useFocusKept(tight, panes);
  if (tight) {
    const filters = <Grid min="md" gap="xl">{start}</Grid>;
    return <Column gap="xl">
      {first && filters}
      <ScrollArea bounded aria-label={endLabel}><Column gap="md">{children}</Column></ScrollArea>
      {!first && filters}
    </Column>;
  }
  return <Cell grow>
    <SplitPane start={<Column gap="xl" pad="sm">{start}</Column>} startLabel={startLabel} endLabel={endLabel} label={`Ridimensiona: ${startLabel.toLowerCase()}`}
      defaultSize={size} minStart={220} minEnd={460} show="end" storageKey={`daodan.split.${name}`} onPanesChange={setPanes}>
      <Column fill gap="md" pad="sm">
        {panes === 1 && <Fold label={startLabel}><Grid min="sm" gap="md">{start}</Grid></Fold>}
        {children}
      </Column>
    </SplitPane>
  </Cell>;
}

// What takes the rest of a page and scrolls by itself, where the page does not scroll whole.
export function Rest({ label, children }: { label: string; children: ReactNode }) {
  return useTight() ? <>{children}</> : <Cell grow><ScrollArea aria-label={label}>{children}</ScrollArea></Cell>;
}

// A filter by one fact, with how many things each value has; the value pressed again is no filter.
export function Facet({ title, icon, value, rows, onChange }: {
  title: string; icon: IconName; value: string; rows: readonly FacetRow[]; onChange: (value: string) => void;
}) {
  return <Section title={title} level={3} icon={<Icon name={icon} />} gap="xs">
    <ItemList aria-label={title}>{rows.map(row => <ItemRow key={row.value} title={row.label} leading={row.inner && <Icon name="minus" />} meta={number(row.count)} current={row.value === value}
      onClick={() => onChange(row.value === value ? ALL : row.value)} />)}</ItemList>
  </Section>;
}

// The search of a list, what takes its filters away while there are some, how many it shows, and what else is of it.
export function Search({ field, label, value, onChange, on, onClear, said, children }: {
  field: Ref<HTMLInputElement>; label: string; value: string; onChange: (text: string) => void; on: boolean; onClear: () => void; said: string;
  children?: ReactNode;
}) {
  return <Column>
    <Cluster wrap={false}>
      <Cell grow><SearchField ref={field} aria-label={label} placeholder={`${label}…`} value={value} onValueChange={onChange} /></Cell>
      {on && <Button variant="ghost" size="sm" onClick={onClear}>Azzera filtri</Button>}
      <Text variant="note" aria-live="polite">{said}</Text>
    </Cluster>
    {children && <Cluster>{children}</Cluster>}
  </Column>;
}

// Something chosen on the page of a step from elsewhere.
export const choseOn = (step: string, part: Record<string, string>) => {
  const all = model.snapshot().kept.chosen;
  model.keep({ chosen: { ...all, [step]: { ...all[step], ...part } } });
};
// What is chosen on the page of a step, over what it starts from. It is of the run in view.
export function useChosen<Chosen extends Record<string, string>>(step: string, first: Chosen): [Chosen, (part: Partial<Chosen>) => void] {
  const kept = useModelSlice(s => s.kept.chosen[step]);
  return [{ ...first, ...kept } as Chosen, part => choseOn(step, part as Record<string, string>)];
}
