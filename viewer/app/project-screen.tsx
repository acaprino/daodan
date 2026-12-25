// The project file in the App: a node's name and description changed by hand in its details, with its conflicts and its history;
// the project's history and its records (Meta-Code cards, flow cards, the system map, the decisions on entries), each field with who
// wrote it and who confirmed it, written by hand or confirmed, as details of their own; «Apri» and «Salva una copia» as commands of the palette.
import { useEffect, useRef, useState } from 'react';
import { Badge, Button, Cluster, Column, Icon, Input, Section, Select, Switch, Text, Textarea } from '@acaprino/sigrid/primitives';
import { ChipStrip, DescriptionList, Dialog, FileDrop, FormField, Note, SearchField, SettingRow } from '@acaprino/sigrid/components';
import type { FileDropReason } from '@acaprino/sigrid/components';
import { useCommand } from '@acaprino/sigrid/assemblies';
import { focusContent } from '@acaprino/sigrid/shell';
import { causeOf } from '../src/http.ts';
import { Fold, List, Listed } from '../src/listed.tsx';
import { plural } from '../src/words.ts';
import type { Detail } from './frame.tsx';
import {
  analysisNameOf, answerLogRow, canReleaseName, commandLogRow, confirmable, fieldKey, fieldRow, FIELDS, fieldLabel, historyOf, isListField, KEEPS, objectRow, openConflicts,
  provenanceText,
  RECORD_KINDS, recordDraft, recordedText, recordFacts, recordFields, recordMatches, recordName, recordPointer, referenceFacts, referenceSection, revisionRow, sentValue, valueText,
} from './project.ts';
import type { Conflict, Field, ProjectLogs, ProjectRecord, RecordKind } from './project.ts';
import { PasswordForm } from './password-form.tsx';
import { LEAST_PASSWORD } from './password.ts';
import { recordedStep } from './plan.ts';
import { RunName } from './provenance.tsx';
import { ctx, isOpenedFile, openedRevision } from './snapshot.ts';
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

export function FileAuthors() {
  const rev = useModelSlice(openedRevision);
  return rev === null ? null : <Note tone="warning" announce={false} title="File aperto · autori non verificati">
    La cronologia ricevuta arriva a R{rev}. Daodan non verifica le identità già presenti nel file all’apertura.
  </Note>;
}

function EditReason({ value, onChange }: { value: string; onChange: (value: string) => void }) {
  return <FormField label="Motivo della modifica (facoltativo)" help="Chi riceve il file potrà leggerlo nella cronologia.">
    <Input value={value} onChange={event => onChange(event.target.value)} />
  </FormField>;
}

// The window that changes a name or a description: what is written is kept in the file, by the person who wrote it.
function EditDialog({ id, field, now, onClose }: { id: string; field: Field; now: string; onClose: () => void }) {
  const [value, setValue] = useState(now);
  const [summary, setSummary] = useState('');
  const busy = useModelSlice(s => s.projectBusy) === 'edit';
  const save = async () => { if (await model.changeNode(id, field, value, summary)) onClose(); };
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
    <EditReason value={summary} onChange={setSummary} />
  </Dialog>;
}

// The history of one field, read when its row is opened: each revision with the value, who wrote it and who confirmed it.
// `field`: `name` or `description` of a node, or the pointer of any field (`project_file.fact`); `label`: its name.
function FieldHistory({ id, field, label, actions = false }: { id: string; field: string; label: string; actions?: boolean }) {
  const project = useModelSlice(s => s.project), busy = useModelSlice(s => s.projectBusy), head = project?.head;
  const entries = useModelSlice(s => (head === undefined ? undefined : s.fieldHistories[fieldKey(head, id, field)]));
  useEffect(() => { model.loadFieldHistory(id, field); }, [id, field, head]);
  if (!entries) return muted('Leggo la cronologia…');
  if (!entries.length) return muted('Il file non registra nulla su questo campo.');
  const latest = entries.at(-1), blocked = openConflicts(project, id).some(conflict => conflict.field_path === field);
  const ready = busy === '' && !blocked && latest?.active && latest.value.present && latest.value.value != null;
  return <>
    {actions && <Cluster>
      <Button size="sm" variant="ghost" loading={busy === `confirm ${id} ${field}`} disabled={!ready}
        onClick={() => { model.confirmFact(id, field); }}>Conferma il valore</Button>
      {latest?.confirmed_by && <Button size="sm" variant="ghost" loading={busy === 'release'} disabled={busy !== '' || blocked}
        onClick={() => { model.releaseNode(id, field); }}>Torna all’analisi</Button>}
    </Cluster>}
    <Listed label={`Cronologia: ${label.toLowerCase()}`} items={[...entries].reverse().map(entry => line(fieldRow(entry)))} more={MORE} />
  </>;
}

// The same details for a node, one individual relation, a flow or a step. Only ask for a field when it is opened.
function ObjectProject({ id, label, node = false }: { id: string; label: string; node?: boolean }) {
  const project = useModelSlice(s => s.project), head = project?.head;
  const info = useModelSlice(s => head === undefined ? undefined : s.objectHistories[fieldKey(head, id, '')]);
  const [selected, setSelected] = useState('');
  useEffect(() => { model.loadObjectHistory(id); }, [id, head]);
  if (!project) return null;
  if (!info) return muted('Leggo la cronologia…');
  const fields = info.fields, field = fields.includes(selected) ? selected : fields[0];
  return <Column gap="sm">
    <FileAuthors />
    {!node && openConflicts(project, id).map(conflict => <ConflictNote key={conflict.conflict_id} conflict={conflict} />)}
    <Listed label={label} items={[...info.history].reverse().map(entry => line(objectRow(entry)))} more={MORE} />
    {field && <Fold label="Chi ha scritto e confermato un campo">
      <FormField label="Campo">
        <Select size="sm" value={field} options={fields.map(value => ({ value, label: fieldLabel(value) }))} onValueChange={setSelected} />
      </FormField>
      <FieldHistory key={field} id={id} field={field} label={fieldLabel(field)}
        actions={!node || (field !== FIELDS.name.path && field !== FIELDS.description.path)} />
    </Fold>}
    {info.steps.length > 0 && <Fold label="Cronologia dei passi">
      <RelatedProject items={info.steps.map(step => ({ value: step.ref,
        label: [step.profile, `${step.order + 1}. ${step.label}`].filter(Boolean).join(' · ') }))} label="Passo" />
    </Fold>}
  </Column>;
}

// A displayed arrow can stand for several relations. Choose one before reading or confirming any field.
export function RelatedProject({ items, label }: { items: { value: string; label: string }[]; label: string }) {
  const [selected, setSelected] = useState('');
  const item = items.find(option => option.value === selected) ?? items[0];
  if (!item) return null;
  return <Column gap="sm">
    {items.length > 1 && <FormField label={label}>
      <Select size="sm" value={item.value} options={items} onValueChange={setSelected} />
    </FormField>}
    <ObjectProject id={item.value} label={`Cronologia · ${label}`} />
  </Column>;
}

// In a node's details: change its name or description, see its original analysis name and restore it, see conflicts and history.
export function NodeProject({ id, name, description, analysisName }: {
  id: string; name: string; description: string; analysisName?: string | null;
}) {
  const s = useModel();
  const [editing, setEditing] = useState<Field | null>(null);
  const project = s.project, conflicts = openConflicts(project, id);
  const originalName = analysisNameOf(project, id, name, analysisName);
  const releasable = canReleaseName(project, id, originalName);
  const ready = project !== null && s.projectBusy === '';
  return <Section title="Modifiche a mano" level={3} icon={<Icon name="rename" />}>
    {originalName && <DescriptionList aria-label="Nome originale" items={[{ name: 'Nome dell’analisi', value: originalName }]} />}
    <Cluster>
      <Button size="sm" variant="outline" disabled={project === null} onClick={() => setEditing('name')}><Icon name="rename" />Rinomina</Button>
      <Button size="sm" variant="ghost" disabled={project === null} onClick={() => setEditing('description')}>Modifica la descrizione</Button>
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
    {project && <ObjectProject id={id} label="Cronologia del nodo" node />}
    {editing && <EditDialog id={id} field={editing} now={editing === 'name' ? name : description} onClose={() => setEditing(null)} />}
  </Section>;
}

// Opening the fold reads the logs again, even if the project's revision is the same.
function Logs() {
  const [logs, setLogs] = useState<ProjectLogs | null>(null);
  const [error, setError] = useState('');
  const [attempt, setAttempt] = useState(0);
  const busy = useModelSlice(s => Boolean(s.commandBusy || s.hostsReplying || s.projectBusy));
  useEffect(() => {
    if (busy) return;
    let active = true;
    model.loadProjectLogs().then(found => {
      if (active) { setLogs(found); setError(''); }
    }, reason => {
      if (active) { setLogs(null); setError(causeOf(reason)); }
    });
    return () => { active = false; };
  }, [busy, attempt]);
  if (error) return <Note tone="warning" title="Registri non disponibili" announce={false}
    actions={<Button variant="outline" size="sm" onClick={() => { setError(''); setAttempt(attempt + 1); }}>Rileggi</Button>}>{error}</Note>;
  if (!logs) return muted('Leggo i registri…');
  const more = (count: number) => `Altre ${count} voci`;
  return <Column gap="sm">
    <Text as="p" variant="muted">Questi registri sono separati dalle revisioni. Le approvazioni valgono solo sul computer che le ha date.</Text>
    <Text variant="strong">Comandi</Text>
    {logs.commands.length ? <Listed label="Registro dei comandi" items={[...logs.commands].reverse().map(item => line(commandLogRow(item)))} more={more} />
      : muted('Nessun comando registrato.')}
    <Text variant="strong">Risposte di rete</Text>
    {logs.answers.length ? <Listed label="Registro delle risposte di rete" items={[...logs.answers].reverse().map(item => line(answerLogRow(item)))} more={more} />
      : muted('Nessuna risposta registrata.')}
  </Column>;
}

function ProjectHistory() {
  const s = useModel();
  const project = s.project, conflicts = openConflicts(project);
  if (!project) return muted(s.projectError || recordedText(s.server?.project));
  return <>
    <FileAuthors />
    <Text as="p" variant="muted">{s.server?.project?.state === 'failed' ? recordedText(s.server.project) : `File di progetto alla revisione ${project.head}.`} Ogni revisione indica l’autore e la revisione di partenza.</Text>
    <Fold label="Registri dei comandi e delle risposte di rete"><Logs key={ctx(s)?.run_id} /></Fold>
    {conflicts.length > 0 && <Section title="Conflitti aperti" level={3} icon={<Icon name="alert" />}>
      {conflicts.map(conflict => <Column key={conflict.conflict_id}>
        <Text variant="strong" pre>{conflict.key ?? conflict.object_id}</Text>
        <ConflictNote conflict={conflict} />
      </Column>)}
    </Section>}
    <Section title="Revisioni" level={3} icon={<Icon name="history" />}>
      <Listed label="Revisioni del progetto" items={historyOf(project).map(revision => <>
        {line(revisionRow(revision))}
        {revision.pipeline && <Fold label={`Passaggi dell’analisi R${revision.rev}`}>
          <Listed ordered label="Esiti dei passaggi" items={revision.pipeline.steps.map(step => line(recordedStep(step)))}
            more={count => `Altri ${count} passaggi`} />
        </Fold>}
      </>)} more={MORE} />
    </Section>
  </>;
}

export const PROJECT_HISTORY: Detail = { id: 'project', title: 'Cronologia del file di progetto', icon: 'history', name: <RunName />, content: <ProjectHistory /> };

// The window that writes a field of a record by hand: a text, a list one item per line, one value of a closed list, or one or more of
// them; kept as the record's store would take it.
function RecordEditDialog({ record, name, label, choices, onClose }: {
  record: ProjectRecord; name: string; label: string; choices?: readonly string[]; onClose: () => void;
}) {
  const [draft, setDraft] = useState(() => recordDraft(record, name));
  const [summary, setSummary] = useState('');
  const [picked, setPicked] = useState<readonly string[]>(() => {
    const value = record.payload[name];
    return Array.isArray(value) ? value.filter((item): item is string => typeof item === 'string') : typeof value === 'string' ? [value] : [];
  });
  const busy = useModelSlice(s => s.projectBusy) === 'edit', list = isListField(record, name);
  const value = choices ? (list ? [...picked] : picked[0] ?? '') : sentValue(record, name, draft);
  const empty = choices ? picked.length === 0 : !list && !draft.trim();
  const save = async () => { if (await model.editRecord(record.key, recordPointer(name), value, summary)) onClose(); };
  const toggle = (item: string) => setPicked(picked.includes(item) ? picked.filter(other => other !== item) : [...picked, item]);
  return <Dialog drawer open onOpenChange={open => { if (!open) onClose(); }} title={`Modifica: ${label.toLowerCase()}`}
    description="Si salva nel file di progetto con il tuo nome. Se l’assistente scrive poi un altro valore, il file lo mostra come conflitto."
    footer={<>
      <Button variant="ghost" onClick={onClose}>Annulla</Button>
      <Button loading={busy} disabled={busy || empty} onClick={() => { save(); }}>Salva la modifica</Button>
    </>}>
    {!choices ? <FormField label={label} help={list ? 'Una voce per riga.' : record.kind === 'flow_card' && name === 'text'
      ? 'Ogni riga cita un passo del flusso (file:riga): si controlla sull’analisi aperta.' : undefined}>
      <Textarea autoFocus maxRows={10} value={draft} onChange={event => setDraft(event.target.value)} />
    </FormField>
      : list ? <Column gap="sm">
        <Text as="p" variant="muted">Scegline uno o più.</Text>
        <ChipStrip aria-label={label} surface="sheet" wrap items={choices.map(item => ({ value: item, label: item, pressed: picked.includes(item) }))} onToggle={toggle} />
      </Column>
      : <FormField label={label}>
        <Select value={picked[0] ?? ''} options={choices.map(item => ({ value: item, label: item }))} onValueChange={item => setPicked([item])} />
      </FormField>}
    <EditReason value={summary} onChange={setSummary} />
  </Dialog>;
}

// One field of an opened record: write it by hand where its kind allows, confirm the value it has, let it follow the assistant again,
// and its history. The three buttons stay where they are, and say why when they cannot be used (R14).
// «Modifica» stays usable while a save runs, so the dialog can give the focus back to it when it closes.
function RecordField({ record, name, label, editable, choices, blocked }: {
  record: ProjectRecord; name: string; label: string; editable: boolean; choices?: readonly string[]; blocked: boolean;
}) {
  const [editing, setEditing] = useState(false);
  const project = useModelSlice(s => s.project), busy = useModelSlice(s => s.projectBusy), opened = useModelSlice(isOpenedFile);
  const pointer = recordPointer(name), off = project === null || busy !== '', why = confirmable(record, name);
  // a flow card's text is checked on the flow's steps, which only the analysis has
  const unwritable = opened && record.kind === 'flow_card' && name === 'text';
  const manual = record.fields[pointer]?.origin === 'manual';
  return <Column gap="sm">
    <Cluster>
      {editable && <Button size="sm" variant="outline" disabled={project === null || unwritable}
        disabledReason={unwritable ? 'Il testo si controlla sui passi del flusso: serve l’analisi del progetto, non un file aperto.' : undefined}
        onClick={() => setEditing(true)}><Icon name="rename" />Modifica</Button>}
      <Button size="sm" variant="ghost" loading={busy === `confirm ${record.key} ${pointer}`} disabled={off || blocked || why !== ''}
        disabledReason={blocked ? 'Il campo ha un conflitto aperto: risolvilo prima.' : why || undefined}
        onClick={() => { model.confirmRecord(record.key, pointer); }}>Conferma</Button>
      {editable && <Button size="sm" variant="ghost" loading={busy === `release ${record.key} ${pointer}`} disabled={off || !manual}
        disabledReason={manual ? undefined : 'Il campo ha già il valore dell’assistente.'}
        onClick={() => { model.releaseRecord(record.key, pointer); }}>Torna al valore dell’assistente</Button>}
    </Cluster>
    <FieldHistory id={record.key} field={pointer} label={label} />
    {editing && <RecordEditDialog record={record} name={name} label={label} choices={choices} onClose={() => setEditing(false)} />}
  </Column>;
}

// A record opened: what it says and who wrote it, its conflicts, and one field at a time, chosen, with its buttons and history. A field
// the kind lets a person write is offered also before the record has it.
function RecordDetails({ record, editable, choices }: {
  record: ProjectRecord; editable: readonly string[]; choices: Readonly<Record<string, readonly string[]>>;
}) {
  const project = useModelSlice(s => s.project);
  const conflicts = openConflicts(project, record.key), fields = recordFields(record, editable);
  const [name, setName] = useState(() => fields[0]?.name ?? '');
  const field = fields.find(item => item.name === name) ?? fields[0];
  return <Column gap="md">
    <FileAuthors />
    <DescriptionList aria-label={recordName(record)} items={recordFacts(record)} />
    {conflicts.map(conflict => <ConflictNote key={conflict.conflict_id} conflict={conflict} />)}
    {field && <>
      <FormField label="Campo">
        <Select size="sm" value={field.name} options={fields.map(item => ({ value: item.name, label: item.label }))} onValueChange={setName} />
      </FormField>
      <RecordField key={field.name} record={record} name={field.name} label={field.label} editable={editable.includes(field.name)} choices={choices[field.name]}
        blocked={conflicts.some(conflict => conflict.field_path === recordPointer(field.name))} />
    </>}
  </Column>;
}

const PAGE = 20;

// The button under a list drawn a page at a time. With everything in sight it stays, off, and says why: the focus stays on it.
function ShowMore({ shown, total, onMore }: { shown: number; total: number; onMore: (shown: number) => void }) {
  const rest = total - shown;
  return total > PAGE && <Cluster>
    <Button size="sm" variant="ghost" disabled={rest <= 0} disabledReason="Le voci sono già tutte in vista."
      onClick={() => onMore(shown + PAGE)}>{rest > 0 ? `Mostra altre ${Math.min(PAGE, rest)}` : 'Mostra altre'}</Button>
  </Cluster>;
}

// A register can contain thousands of source locations. Only draw the requested rows of an open section.
function ReferenceRows({ section }: { section: ReturnType<typeof referenceSection> }) {
  const [shown, setShown] = useState(PAGE);
  const { label, rows } = section;
  return rows.length ? <Column gap="md">
    <List ordered label={label} items={rows.slice(0, shown).map((row, i) =>
      <DescriptionList key={i} aria-label={`${label} ${i + 1}`} items={referenceFacts(row)} />)} />
    <ShowMore shown={shown} total={rows.length} onMore={setShown} />
  </Column> : muted('Nessuna voce registrata per questo progetto.');
}

// The records of the file at the head, of the kind chosen, read when they are shown: a search over their texts, one row per record,
// opened in place, the first ones and then more on request. The choice of the kind and the search stay in place while they are read.
function Records() {
  const s = useModel();
  const [search, setSearch] = useState('');
  const [shown, setShown] = useState(PAGE);
  const project = s.project, records = s.records;
  useEffect(() => { model.loadRecords(); }, [project?.head, s.recordKind]);
  useEffect(() => { setShown(PAGE); }, [search, s.recordKind]);
  if (!project) return muted(s.projectError || recordedText(s.server?.project));
  const kind = RECORD_KINDS.find(item => item.value === s.recordKind) ?? RECORD_KINDS[0];
  const reference = kind.value === 'reference';
  const sections = reference && records ? records.records.map(record => referenceSection(record, search))
    .filter(section => !search.trim() || section.rows.length) : [];
  const found = records && !reference ? records.records.filter(record => recordMatches(record, search)) : [];
  return <Column gap="md">
    {muted(reference ? 'Registri in sola lettura. I comandi dichiarati e le proposte non autorizzano alcuna esecuzione.'
      : 'Ogni voce dice chi l’ha scritta. Confermare un campo tiene il suo valore e chi l’ha scritto. Modificarlo lo scrive a tuo nome.')}
    <FormField label="Che cosa">
      <Select size="sm" value={kind.value} options={[...RECORD_KINDS]} onValueChange={value => model.pickRecordKind(value as RecordKind)} />
    </FormField>
    <SearchField aria-label={`Cerca in ${kind.label.toLowerCase()}`} placeholder="Cerca per nome, file o testo…" value={search} onValueChange={setSearch} />
    {s.recordsError && <Note tone="warning" announce={false} title="Il file non si rilegge"
      actions={<Button size="sm" variant="outline" onClick={() => { model.loadRecords(); }}>Rileggi</Button>}>{s.recordsError}</Note>}
    {!records ? (!s.recordsError && muted('Leggo il file…'))
      : reference && !records.records.length ? muted('Questo file non contiene i registri degli esempi.')
      : reference && sections.length ? <List label={kind.label} items={sections.map(section =>
        <Fold key={section.key} label={section.label} summary={section.rows.length === section.total
          ? plural(section.total, 'voce', 'voci') : `${section.rows.length} di ${section.total}`}>
          <ReferenceRows key={search} section={section} />
        </Fold>)} />
      : !records.records.length ? muted(`Il file non ha ${kind.label.toLowerCase()}. Le scrive un assistente con gli strumenti di Daodan. Entrano nel file alla prossima analisi dall’App o alla pubblicazione da MCP o da riga di comando.`)
      : !found.length ? muted(`Nessuna voce contiene «${search.trim()}».`)
      : <>
        <Text as="p" variant="note">{found.length === records.records.length ? plural(found.length, 'voce', 'voci') : `${found.length} di ${records.records.length}`}</Text>
        <List label={kind.label} items={found.slice(0, shown).map(record =>
          <Fold key={record.key} label={recordName(record)}><RecordDetails record={record} editable={records.editable} choices={records.choices} /></Fold>)} />
        <ShowMore shown={shown} total={found.length} onMore={setShown} />
      </>}
  </Column>;
}

export const RECORDS: Detail = { id: 'records', title: 'Schede del file di progetto', icon: 'code', name: <RunName />, content: <Records /> };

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

const COPY = 'daodan-copy-form', UNLOCK = 'daodan-unlock-form';
const PROTECT = 'Proteggi con una password';

// Where the copy goes, and whether only a password opens it. The copy of a protected file is protected, as that one is.
function CopyForm({ path, onPath, onDone }: { path: string; onPath: (path: string) => void; onDone: () => void }) {
  const kept = useModelSlice(s => ctx(s)?.protected === true);
  const [protect, setProtect] = useState(kept);
  const save = async (password: string) => { if (await model.saveProject(path, protect, password)) onDone(); };
  return <PasswordForm id={COPY} ask={protect ? 'new' : null} keeps={kept} onSend={password => { save(password); }}
    help={`${kept ? 'Lasciala vuota per tenere quella di adesso. ' : ''}Almeno ${LEAST_PASSWORD} caratteri, diversa da quella della cassaforte. Se la perdi, la copia non si apre più.`}>
    <FormField label="Percorso del file" help="Sul computer dove gira Daodan, per esempio /home/ada/progetti/shop.daodan.">
      <Input mono autoFocus value={path} onChange={event => onPath(event.target.value)} />
    </FormField>
    <SettingRow label={PROTECT} description="Chi riceve la copia la apre solo con la password. Non protegge il progetto su questo PC."
      control={<Switch aria-label={PROTECT} checked={protect} onCheckedChange={setProtect} />} />
  </PasswordForm>;
}

function UnlockForm() {
  const [refused, setRefused] = useState('');
  const open = async (password: string) => { setRefused(''); setRefused(await model.unlockFile(password)); };
  return <PasswordForm id={UNLOCK} ask="current" foreign refused={refused} onSend={password => { open(password); }} />;
}

// A file received that a password protects: it stays closed until the password arrives, and what is on the screen stays as it is.
// One window at a time, since one opened over another closes with it: after the vault's, where both ask as the page opens, and after the one
// the file was chosen in, which the App's stream can outrun.
// `edited`: Daodan started again with the file open, and the copy that waits is the only one with the changes made since: leaving it
// deletes them, so only the button that says so does, never Escape or a click outside.
export function LockedFile() {
  const file = useModelSlice(s => s.server?.locked_file ?? null), first = useModelSlice(s => s.vaultView !== null || s.projectDialog !== null);
  const edited = useModelSlice(s => s.server?.locked_file_edited === true);
  const busy = useModelSlice(s => s.projectBusy) === 'unlock';
  return <Dialog open={file !== null && !first} onOpenChange={open => { if (!open && !busy && !edited) model.leaveFile(); }} title="Il file è protetto da una password"
    onCloseAutoFocus={event => { if (!first) { event.preventDefault(); focusContent(); } }}
    description={edited
      ? `Daodan è ripartito. ${file} contiene le modifiche fatte da quando l’hai aperto: per ritrovarle serve la password scelta da chi l’ha salvato, che Daodan non conserva.`
      : `Per aprire ${file} serve la password scelta da chi l’ha salvato. Daodan non la conserva.`}
    footer={<>
      <Button variant={edited ? 'destructive' : 'ghost'} disabled={busy} onClick={() => { model.leaveFile(); }}>{edited ? 'Abbandona le modifiche' : 'Annulla'}</Button>
      <Button type="submit" form={UNLOCK} loading={busy}>Apri</Button>
    </>}>
    <UnlockForm key={file} />
  </Dialog>;
}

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
  const openPath = async () => { if (await model.openProject(path)) close(); };
  const shown = work && FILE_WORK[work];
  return <Dialog drawer open={shown !== null} onOpenChange={open => { if (!open) close(); }} restoreFocusTo={opener}
    title={shown?.title ?? ''} description={shown?.description}
    footer={work === 'save' ? <>
      <Button variant="ghost" onClick={close}>Annulla</Button>
      <Button type="submit" form={COPY} loading={busy === work} disabled={busy !== '' || !path.trim()}>{shown?.action}</Button>
    </> : <Button variant="ghost" onClick={close}>Chiudi</Button>}>
    {work === 'open' ? <Column gap="lg">
      <OpenProjectDrop focusRef={takeFocus} onDone={close} />
      <Fold label="Oppure apri da percorso sul disco">
        <Column gap="md">
          <FormField label="Percorso del file" help="Sul computer dove gira Daodan, per esempio /home/ada/progetti/shop.daodan.">
            <Input mono value={path} onChange={event => setPath(event.target.value)} />
          </FormField>
          <Cluster>
            <Button variant="outline" size="sm" loading={busy === 'open'} disabled={busy !== '' || !path.trim()} onClick={() => { openPath(); }}>{shown?.action}</Button>
          </Cluster>
        </Column>
      </Fold>
    </Column> : <CopyForm path={path} onPath={setPath} onDone={close} />}
  </Dialog>;
}
