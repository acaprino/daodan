// The project file in the App: a node's name and description changed by hand in its details, with its conflicts and its history;
// the project's history and its Meta-Code cards, each field with who wrote it and who confirmed it, as details of their own; «Apri» and «Salva una copia» as commands of the palette.
import { useEffect, useRef, useState } from 'react';
import { Badge, Button, Cluster, Column, Icon, Input, Section, Text, Textarea } from '@acaprino/sigrid/primitives';
import { DescriptionList, Dialog, FileDrop, FormField, Note } from '@acaprino/sigrid/components';
import type { FileDropReason } from '@acaprino/sigrid/components';
import { useCommand } from '@acaprino/sigrid/assemblies';
import { causeOf } from '../src/http.ts';
import { Fold, Listed } from '../src/listed.tsx';
import type { Detail } from './frame.tsx';
import {
  analysisNameOf, canReleaseName, cardFacts, cardFields, cardName, cardPointer, fieldKey, fieldRow, FIELDS, fieldLabel, historyOf, KEEPS, openConflicts,
  provenanceText, recordedText, revisionRow, valueText,
} from './project.ts';
import type { CardRecord, Conflict, Field } from './project.ts';
import { RunName } from './provenance.tsx';
import { ctx } from './snapshot.ts';
import { model, useModel, useModelSlice } from './use-model.ts';

const muted = (text: string) => <Text as="p" variant="muted">{text}</Text>;
const MORE = (count: number) => `Altre ${count} revisioni`;
const line = ({ name, about }: { name: string; about: string }) => <><Text pre>{name}</Text><Text variant="note" pre>{about}</Text></>;

// A conflict: the choice made by hand and the value that came, each with where it comes from, and the three ways out.
export function ConflictNote({ conflict }: { conflict: Conflict }) {
  const busy = useModelSlice(s => s.projectBusy);
  return <Note tone="warning" announce={false} title={`${fieldLabel(conflict.field_path)}: l’analisi porta un altro valore`}
    actions={KEEPS.map(({ keep, label }) => <Button key={keep} size="sm" variant={keep === 'manual' ? 'outline' : 'ghost'}
      loading={busy === `resolve ${conflict.conflict_id}`} disabled={busy !== ''}
      onClick={() => { model.resolveConflict(conflict.conflict_id, keep); }}>{label}</Button>)}>
    <DescriptionList aria-label={`Conflitto ${conflict.conflict_id}`} items={[
      { name: 'Modifica a mano', value: valueText(conflict.value) },
      { name: 'In arrivo', value: valueText(conflict.incoming) },
      { name: 'Provenienza', value: provenanceText(conflict.provenance) },
      { name: 'Rilevato', value: `revisione ${conflict.detected_rev}` },
    ]} />
  </Note>;
}

// The window that changes a name or a description: what is written is kept in the file, by the person who wrote it.
function EditDialog({ id, field, now, onClose }: { id: string; field: Field; now: string; onClose: () => void }) {
  const [value, setValue] = useState(now);
  const busy = useModelSlice(s => s.projectBusy) === 'edit';
  const save = async () => { if (await model.changeNode(id, field, value)) onClose(); };
  return <Dialog drawer open onOpenChange={open => { if (!open) onClose(); }} title={`Modifica: ${FIELDS[field].label.toLowerCase()}`}
    description="La modifica si salva nel file di progetto, con il tuo nome e la revisione di partenza. L’analisi seguente la conserva."
    footer={<>
      <Button variant="ghost" onClick={onClose}>Annulla</Button>
      <Button loading={busy} disabled={busy || (field === 'name' && !value.trim())} onClick={() => { save(); }}>Salva la modifica</Button>
    </>}>
    <FormField label={FIELDS[field].label}>
      {field === 'description'
        ? <Textarea autoFocus maxRows={8} value={value} onChange={event => setValue(event.target.value)} />
        : <Input autoFocus value={value} onChange={event => setValue(event.target.value)} />}
    </FormField>
  </Dialog>;
}

// The history of one field, read when its row is opened: each revision with the value, who wrote it and who confirmed it.
// `field`: `name` or `description` of a node, or the pointer of a card's field; `label`: its name.
function FieldHistory({ id, field, label }: { id: string; field: string; label: string }) {
  const head = useModelSlice(s => s.project?.head);
  const entries = useModelSlice(s => (head === undefined ? undefined : s.fieldHistories[fieldKey(head, id, field)]));
  useEffect(() => { model.loadFieldHistory(id, field); }, [id, field, head]);
  if (!entries) return muted('Leggo la cronologia…');
  if (!entries.length) return muted('Il file non registra nulla su questo campo.');
  return <Listed label={`Cronologia: ${label.toLowerCase()}`} items={[...entries].reverse().map(entry => line(fieldRow(entry)))} more={MORE} />;
}

// In a node's details: change its name or description, see its original analysis name and restore it, see conflicts and history.
export function NodeProject({ id, name, description, analysisName }: {
  id: string; name: string; description: string; analysisName?: string | null;
}) {
  const s = useModel();
  const [editing, setEditing] = useState<Field | null>(null);
  const project = s.project, conflicts = openConflicts(project, id), history = historyOf(project, id);
  const originalName = analysisNameOf(project, id, name, analysisName);
  const releasable = canReleaseName(project, id, originalName);
  const ready = project !== null && s.projectBusy === '';
  return <Section title="Modifiche a mano" level={3} icon={<Icon name="rename" />}>
    {originalName && <DescriptionList aria-label="Nome originale" items={[{ name: 'Nome dell’analisi', value: originalName }]} />}
    <Cluster>
      <Button size="sm" variant="outline" disabled={!ready} onClick={() => setEditing('name')}><Icon name="rename" />Rinomina</Button>
      <Button size="sm" variant="ghost" disabled={!ready} onClick={() => setEditing('description')}>Modifica la descrizione</Button>
      {releasable && <Button size="sm" variant="ghost" loading={s.projectBusy === 'release'} disabled={!ready}
        onClick={() => { model.releaseNode(id, 'name'); }}>Torna al nome dell’analisi</Button>}
      <Button size="sm" variant="ghost" loading={s.projectBusy === 'confirm name'} disabled={!ready || conflicts.some(conflict => conflict.field_path === FIELDS.name.path)}
        onClick={() => { model.confirmNode(id, 'name'); }}>Conferma il nome</Button>
      {description && <Button size="sm" variant="ghost" loading={s.projectBusy === 'confirm description'}
        disabled={!ready || conflicts.some(conflict => conflict.field_path === FIELDS.description.path)}
        onClick={() => { model.confirmNode(id, 'description'); }}>Conferma la descrizione</Button>}
      {conflicts.length > 0 && <Badge variant="secondary" tone="warning">{conflicts.length === 1 ? 'Un conflitto' : `${conflicts.length} conflitti`}</Badge>}
    </Cluster>
    {!project && muted(s.projectError || recordedText(s.server?.project))}
    {conflicts.map(conflict => <ConflictNote key={conflict.conflict_id} conflict={conflict} />)}
    {project && (history.length > 0
      ? <Listed label="Cronologia del nodo" items={history.map(revision => line(revisionRow(revision)))} more={MORE} />
      : muted('Nessuna modifica a mano su questo nodo.'))}
    {project && (Object.keys(FIELDS) as Field[]).map(field =>
      <Fold key={field} label={`Chi ha scritto e confermato: ${FIELDS[field].label.toLowerCase()}`}><FieldHistory id={id} field={field} label={FIELDS[field].label} /></Fold>)}
    {editing && <EditDialog id={id} field={editing} now={editing === 'name' ? name : description} onClose={() => setEditing(null)} />}
  </Section>;
}

function ProjectHistory() {
  const s = useModel();
  const project = s.project, conflicts = openConflicts(project);
  if (!project) return muted(s.projectError || recordedText(s.server?.project));
  return <>
    <Text as="p" variant="muted">{recordedText(s.server?.project)} Ogni revisione dice chi l’ha fatta e da quale revisione è partita.</Text>
    {conflicts.length > 0 && <Section title="Conflitti aperti" level={3} icon={<Icon name="alert" />}>
      {conflicts.map(conflict => <Column key={conflict.conflict_id}>
        <Text variant="strong" pre>{conflict.key ?? conflict.object_id}</Text>
        <ConflictNote conflict={conflict} />
      </Column>)}
    </Section>}
    <Section title="Revisioni" level={3} icon={<Icon name="history" />}>
      <Listed label="Revisioni del progetto" items={historyOf(project).map(revision => line(revisionRow(revision)))} more={MORE} />
    </Section>
  </>;
}

export const PROJECT_HISTORY: Detail = { id: 'project', title: 'Cronologia del file di progetto', icon: 'history', name: <RunName />, content: <ProjectHistory /> };

// A card opened: what it says and who wrote it, its conflicts, and each field with its history and the confirmation of the value it has.
function CardDetails({ card }: { card: CardRecord }) {
  const project = useModelSlice(s => s.project), busy = useModelSlice(s => s.projectBusy);
  const conflicts = openConflicts(project, card.key);
  return <Column gap="md">
    <DescriptionList aria-label={`Scheda ${cardName(card)}`} items={cardFacts(card)} />
    {conflicts.map(conflict => <ConflictNote key={conflict.conflict_id} conflict={conflict} />)}
    {cardFields(card).map(({ name, label }) => {
      const pointer = cardPointer(name);
      return <Fold key={name} label={`Chi ha scritto e confermato: ${label.toLowerCase()}`}>
        <Column gap="sm">
          <Cluster>
            <Button size="sm" variant="outline" loading={busy === `confirm ${card.key} ${pointer}`}
              disabled={project === null || busy !== '' || conflicts.some(conflict => conflict.field_path === pointer)}
              onClick={() => { model.confirmCard(card.key, pointer); }}>Conferma: {label.toLowerCase()}</Button>
          </Cluster>
          <FieldHistory id={card.key} field={pointer} label={label} />
        </Column>
      </Fold>;
    })}
  </Column>;
}

// The Meta-Code cards of the file at the head, read when they are shown: one row per symbol, opened in place.
function Cards() {
  const s = useModel();
  const project = s.project, cards = s.cards;
  useEffect(() => { model.loadCards(); }, [project?.head]);
  if (!project) return muted(s.projectError || recordedText(s.server?.project));
  if (!cards) return muted(s.cardsError || 'Leggo le schede…');
  if (!cards.records.length) {
    return muted('Il file non ha schede Meta-Code. Le scrive un assistente con lo strumento meta_code: entrano nel file quando l’App registra l’analisi seguente.');
  }
  return <>
    <Text as="p" variant="muted">Ogni scheda dice chi l’ha scritta. Confermare un campo tiene il suo valore: chi l’ha scritto resta.</Text>
    {s.cardsError && <Note tone="warning" announce={false} title="Le schede non si rileggono">{s.cardsError}</Note>}
    <Listed label="Schede Meta-Code" more={count => `Altre ${count} schede`} items={cards.records.map(card =>
      <Fold key={card.key} label={cardName(card)} summary={typeof card.payload.purpose === 'string' ? card.payload.purpose : undefined}>
        <CardDetails card={card} />
      </Fold>)} />
  </>;
}

export const CARDS: Detail = { id: 'cards', title: 'Schede Meta-Code', icon: 'code', name: <RunName />, content: <Cards /> };

const REFUSED: Record<FileDropReason, string> = {
  type: 'Serve un file .daodan.', size: 'Il file supera il limite di 64 MB.', count: 'Scegli un solo file.',
};
// Sigrid's Dialog focuses the first input it holds, whatever its tabindex; focus the FileDrop button instead.
const takeFocus = (button: HTMLButtonElement | null) => button?.focus();

// Drop zone or file picker for opening any `.daodan` project file directly, without starting a new analysis.
export function OpenProjectDrop({ onDone, focusRef }: { onDone?: () => void; focusRef?: (button: HTMLButtonElement | null) => void }) {
  const [reading, setReading] = useState('');
  const [error, setError] = useState('');
  const busy = useModelSlice(s => s.projectBusy);
  const open = async (file: File) => {
    setReading(file.name);
    setError('');
    try {
      if (await model.uploadProject(file)) onDone?.();
    } catch (reason) {
      setError(`${file.name} non è un file .daodan leggibile: ${causeOf(reason)}`);
    } finally {
      setReading('');
    }
  };
  return <FileDrop ref={focusRef} label="Trascina qui un file .daodan, o scegli il file" hint="File di progetto Daodan (.daodan)" dropLabel="Lascialo qui"
    accept={{ 'application/x-daodan-project': ['.daodan'] }} maxFileBytes={64 * 1024 * 1024}
    disabled={busy !== '' && !reading} busy={reading ? `Apro ${reading}…` : null} error={error}
    onFiles={([file]) => { open(file); }} onRefuse={([refused]) => setError(REFUSED[refused.reason])} />;
}

// «Apri» and «Salva una copia»: open a `.daodan` file from disk or path, or save a copy of the active project file.
type FileWork = 'open' | 'save';
const FILE_WORK: Record<FileWork, { title: string; description: string; action: string }> = {
  open: { title: 'Apri un file .daodan', action: 'Apri dal percorso',
    description: 'Scegli un file .daodan dal disco per vederne subito il grafo e la cronologia, senza avviare una nuova analisi.' },
  save: { title: 'Salva una copia del file di progetto', action: 'Salva la copia',
    description: 'Una copia completa, con la cronologia, da passare ad altri. Il file di destinazione si sostituisce.' },
};

export function ProjectFileCommands() {
  const [path, setPath] = useState('');
  const work = useModelSlice(s => s.projectDialog);
  const selected = useModelSlice(s => ctx(s) !== null), busy = useModelSlice(s => s.projectBusy);
  const opener = useRef<HTMLElement | null>(null), prev = useRef<FileWork | null>(null), fromCommand = useRef(false);
  if (work !== null && prev.current === null && !fromCommand.current && typeof document !== 'undefined') {
    opener.current = document.activeElement instanceof HTMLElement ? document.activeElement : null;
  }
  if (work !== null) fromCommand.current = false;
  prev.current = work;
  const start = (next: FileWork) => { fromCommand.current = true; opener.current = document.activeElement instanceof HTMLElement ? document.activeElement : null; setPath(''); model.openProjectDialog(next); };
  const close = () => { setPath(''); model.closeProjectDialog(); };
  useCommand({ id: 'daodan.project.open', label: 'Apri un file .daodan…', group: 'File', icon: <Icon name="upload" />, run: () => start('open') });
  useCommand({ id: 'daodan.project.save', label: 'Salva una copia del file di progetto…', group: 'File', icon: <Icon name="download" />, when: selected,
    run: () => start('save') });
  const done = async () => {
    if (work && await (work === 'open' ? model.openProject(path) : model.saveProject(path))) close();
  };
  const shown = work && FILE_WORK[work];
  return <Dialog drawer open={shown !== null} onOpenChange={open => { if (!open) close(); }} restoreFocusTo={opener}
    title={shown?.title ?? ''} description={shown?.description}
    footer={work === 'save' ? <>
      <Button variant="ghost" onClick={close}>Annulla</Button>
      <Button loading={busy === work} disabled={busy !== '' || !path.trim()} onClick={() => { done(); }}>{shown?.action}</Button>
    </> : <Button variant="ghost" onClick={close}>Chiudi</Button>}>
    {work === 'open' ? <Column gap="lg">
      <OpenProjectDrop focusRef={takeFocus} onDone={close} />
      <Fold label="Oppure apri da percorso sul disco">
        <Column gap="md">
          <FormField label="Percorso del file" help="Sul computer dove gira Daodan, per esempio /home/ada/progetti/shop.daodan.">
            <Input mono value={path} onChange={event => setPath(event.target.value)} />
          </FormField>
          <Cluster>
            <Button variant="outline" size="sm" loading={busy === 'open'} disabled={busy !== '' || !path.trim()} onClick={() => { done(); }}>{shown?.action}</Button>
          </Cluster>
        </Column>
      </Fold>
    </Column> : <FormField label="Percorso del file" help="Sul computer dove gira Daodan, per esempio /home/ada/progetti/shop.daodan.">
      <Input mono autoFocus value={path} onChange={event => setPath(event.target.value)} />
    </FormField>}
  </Dialog>;
}
