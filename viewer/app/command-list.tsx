// One Yes or No for the whole dynamic step. The list configures how each command runs.
import { useEffect, useRef, useState } from 'react';
import {
  Badge, Button, Card, Cluster, Column, Grid, Icon, Input, RadioGroup, RadioGroupItem, Section, Select, Split, Switch, Text,
  TextList, ToggleGroup, ToggleGroupItem,
} from '@acaprino/sigrid/primitives';
import { Empty, FileDrop, FormField, Note, SettingRow } from '@acaprino/sigrid/components';
import type { FileDropReason } from '@acaprino/sigrid/components';
import {
  commandList, ENV_NONE, ENV_USER, envNameError, FEW_PICKS, fileWork, MAX_START_FILE, memoryField, NONE, offerNote, pickedCount, PROFILES, runAsk, runOff,
} from './commands.ts';
import type { EnvDraft, Slot } from './commands.ts';
import { planSteps } from './plan.ts';
import { startsLine } from './readiness.ts';
import type { EnvProfile, StartFile } from './server.ts';
import { model, useModel } from './use-model.ts';
import { VAULTED, vaultNote } from './vault.ts';

const STEP = 'run_and_observe';
// Why the buttons are off, in the note's text.
const WHY = 'commands-why';

// Environment variables and CI pre-steps of one active command slot (`T3.B.35`): profile switch (`PROFILES`),
// per-variable dropdown with every found source/value (tracked `.env` values stay hidden), custom value kept only in
// the vault (never in `.daodan`), and optional other-folder CI pre-steps (never preselected).
function SlotVariables({ slot, draft, adding, sending, onCloseAdd }: {
  slot: Slot; draft: EnvDraft | undefined; adding: boolean; sending: boolean; onCloseAdd: () => void;
}) {
  const [newName, setNewName] = useState('');
  const [newValue, setNewValue] = useState('');
  const [tried, setTried] = useState(false);
  const variables = slot.variables;
  const hasContent = Boolean(variables && (variables.items.length > 0 || variables.ciSteps.length > 0));
  if (!hasContent && !adding) return null;
  const nameErr = tried ? envNameError(newName) : '';
  const submitNew = () => {
    setTried(true);
    if (envNameError(newName)) return;
    model.addEnvVar(slot.key, newName, newValue);
    setNewName('');
    setNewValue('');
    setTried(false);
    onCloseAdd();
  };
  return <Column gap="sm">
    {variables && (variables.items.length > 0 || variables.ciSteps.length > 0) && <>
      <Split>
        <Text variant="strong">Variabili d’ambiente</Text>
        {variables.profiles.length > 1
          ? <ToggleGroup aria-label={`Profilo variabili: ${slot.title}`} value={variables.profile ?? ''}
            onValueChange={next => { if (next in PROFILES) model.pickEnvProfile(slot.key, next as EnvProfile); }}>
            {variables.profiles.map(profile => <ToggleGroupItem key={profile} value={profile} disabled={sending}>{PROFILES[profile]}</ToggleGroupItem>)}
          </ToggleGroup>
          : variables.profile && <Badge variant="secondary">{`Profilo ${PROFILES[variables.profile]}`}</Badge>}
      </Split>
      {variables.items.map(item => <Column key={item.name} gap="xs">
        <FormField label={<Text mono>{item.name}</Text>} help={slot.start?.fields[item.name] ?? (item.note || undefined)}>
          <Select aria-label={`Variabile ${item.name}: ${slot.title}`} disabled={sending}
            value={slot.start?.undecided.includes(item.name) && item.pick === ENV_NONE && !item.leftOut ? '' : item.pick} placeholder="Da scegliere"
            onValueChange={value => model.pickEnvVar(slot.key, item.name, value)} options={item.options} />
        </FormField>
        {item.pick === ENV_USER && <FormField label={`Valore per ${item.name}`} help={VAULTED}>
          <Input type="password" autoComplete="new-password" disabled={sending} aria-label={`Valore personalizzato per ${item.name}`}
            placeholder={item.hasValue ? 'Nella cassaforte (vuoto per tenerlo)' : 'Scrivi il valore'}
            value={draft?.customValues?.[item.name] ?? ''}
            onChange={event => model.editEnvValue(slot.key, item.name, event.target.value)} onBlur={() => model.leaveField(slot.key)} />
        </FormField>}
      </Column>)}
      {variables.ciSteps.length > 0 && <Column gap="xs">
        {variables.ciSteps.map(step => <SettingRow key={step.declared_in}
          label={step.name || step.declared_in}
          description={step.other_folder ? `Passo CI di ${step.folder} (non preselezionato)` : `Passo CI in ${step.cwd}`}
          control={<Switch disabled={sending} aria-label={`Passo CI ${step.name || step.declared_in}: ${slot.title}`}
            checked={step.active} onCheckedChange={on => model.toggleCiStep(slot.key, step.declared_in, on)} />} />)}
      </Column>}
    </>}
    {adding && <Column gap="sm">
      <FormField label="Nome variabile" error={nameErr || undefined}>
        <Input mono disabled={sending} aria-label={`Nome nuova variabile: ${slot.title}`} placeholder="ESEMPIO_URL"
          value={newName} onChange={event => setNewName(event.target.value)} />
      </FormField>
      <FormField label="Valore" help={VAULTED}>
        <Input type="password" autoComplete="new-password" disabled={sending} aria-label={`Valore nuova variabile: ${slot.title}`}
          value={newValue} onChange={event => setNewValue(event.target.value)} />
      </FormField>
      <Cluster>
        <Button variant="outline" size="sm" disabled={sending} onClick={submitNew}><Icon name="check" />Aggiungi</Button>
        <Button variant="ghost" size="sm" disabled={sending} onClick={() => { setTried(false); onCloseAdd(); }}>Annulla</Button>
      </Cluster>
    </Column>}
  </Column>;
}

// A file its manifests put in the container of a start: the person chooses it, or takes away the one chosen. The control that takes
// the place of the one just used gets its focus.
const REFUSED: Record<FileDropReason, string> = {
  type: 'Serve un file.', size: 'Il file supera il limite di 1 MB.', count: 'Scegli un solo file.',
};
function StartFileField({ slot, file: { path, saved }, busy, off }: { slot: Slot; file: StartFile; busy: string; off: boolean }) {
  const [error, setError] = useState('');
  const control = useRef<HTMLButtonElement>(null), used = useRef(false);
  useEffect(() => {
    if (used.current) control.current?.focus();
    used.current = false;
  }, [saved]);
  const working = busy === fileWork(slot.root, path), disabled = off || busy !== '' && !working;
  const keep = async (file: File | null) => {
    used.current = true;
    setError(file?.size === 0 ? 'Il file è vuoto.' : '');
    const kept = file?.size !== 0 && await model.setStartFile(slot.root, path, file);
    if (!kept) used.current = false;
    return kept;
  };
  return saved
    ? <SettingRow label={<Text mono>{path}</Text>} description="Nella cassaforte, cifrato su questo PC. Daodan lo mette nel container quando avvii."
      control={<Button ref={control} variant="ghost" size="sm" disabled={disabled} loading={working} aria-label={`Togli il file ${path}: ${slot.title}`}
        onAction={() => keep(null)}>Togli</Button>} />
    : <FileDrop ref={control} label={`Scegli il file ${path}: ${slot.title}`} dropLabel="Lascialo qui"
      hint={`Fino a 1 MB. ${VAULTED} Daodan lo mette nel container quando avvii.`}
      maxFileBytes={MAX_START_FILE} disabled={disabled} busy={working ? `Salvo ${path}…` : null} error={error}
      onFiles={([file]) => { keep(file); }} onRefuse={([refused]) => setError(REFUSED[refused.reason])} />;
}

// One control for a slot: of a start, whether it has all it needs and what it lacks, above the fields and said again only once a field is left, so
// that none moves while the person types in it; its alternative commands, as radios when they are few; a start's port; its variables, each with what is open about it; its files; and
// the way to write one's own for its folder.
function SlotPick({ slot, draft, sending, busy, off }: { slot: Slot; draft: EnvDraft | undefined; sending: boolean; busy: string; off: boolean }) {
  const [adding, setAdding] = useState(false);
  const pick = (value: string) => model.pickCommand(slot.key, value);
  return <Column gap="sm">
    <Column gap="xs">
      <Text variant="strong">{slot.title}</Text>
      {slot.start && <Cluster><Badge tone={slot.start.tone}>{slot.start.badge}</Badge></Cluster>}
      {slot.start && <Text variant="soft">{slot.start.line}</Text>}
      {slot.start && slot.start.others.length > 0 && <Text as="div" variant="soft"><TextList items={slot.start.others} /></Text>}
    </Column>
    {slot.choices.length <= FEW_PICKS
      ? <RadioGroup aria-label={slot.title} disabled={sending} value={slot.pick} onValueChange={pick}>
        {slot.choices.map(({ value, label, about }) => <RadioGroupItem key={value} value={value} disabled={sending}>
          {about ? <Column gap="xs"><Text mono>{label}</Text><Text variant="note">{about}</Text></Column> : label}</RadioGroupItem>)}
      </RadioGroup>
      : <Select aria-label={slot.title} disabled={sending} value={slot.pick} onValueChange={pick}
        options={slot.choices.map(({ value, label, about }) => ({ value, label: [label, about].filter(Boolean).join(' · ') }))} />}
    {slot.port && <FormField label="Porta" error={slot.port.error || undefined} help={slot.port.help}>
      <Input short="xs" inputMode="numeric" autoComplete="off" disabled={sending} aria-label={`Porta: ${slot.title}`} placeholder={slot.port.declared}
        value={slot.port.value} onChange={event => model.editPort(slot.key, slot.pick, event.target.value)}
        onBlur={() => model.leaveField(slot.key)} />
    </FormField>}
    {slot.pick !== NONE && <SlotVariables slot={slot} draft={draft} adding={adding} sending={sending} onCloseAdd={() => setAdding(false)} />}
    {slot.files.length > 0 && <Column gap="sm">
      <Text variant="strong">File che l’app cerca</Text>
      {slot.files.map(file => <StartFileField key={file.path} slot={slot} file={file} busy={busy} off={off} />)}
    </Column>}
    <Cluster>
      <Button variant="ghost" size="sm" disabled={sending} aria-label={`Comando personalizzato: ${slot.title}`} onClick={() => model.showCommand(slot.kind, slot.root)}>
        <Icon name="rename" />Comando personalizzato</Button>
      {slot.pick !== NONE && !adding && <Button variant="ghost" size="sm" disabled={sending} aria-label={`Aggiungi variabile: ${slot.title}`} onClick={() => setAdding(true)}>
        <Icon name="key" />Aggiungi variabile</Button>}
    </Cluster>
  </Column>;
}

export function CommandsResult() {
  const s = useModel();
  const groups = commandList(s.server?.run?.plan, s.commandPicks, s.envDrafts, s.unsentStarts), busy = s.commandBusy, off = runOff(s.server);
  const step = planSteps(s).find(row => row.id === STEP), offer = offerNote(s.server);
  const why = off ? WHY : undefined, ask = runAsk(s.server?.run?.plan, pickedCount(groups));
  const starts = startsLine(groups.flatMap(group => group.slots).map(slot => slot.start));
  const memory = memoryField(s.server?.run?.plan, s.memoryDraft), sending = busy === 'run' || busy === 'skip';
  const shut = vaultNote(s.server?.vault);
  return <>
    {step?.why && step.status === 'skipped' && <Note tone="info" announce={false} title="Nessun comando è stato eseguito.">
      <Text pre data-selectable="">{step.why}</Text></Note>}
    {offer && <Note tone={offer.tone} announce={false} title={offer.title}><Text pre data-selectable="">{offer.text}</Text></Note>}
    {shut && <Note tone="warning" announce={false} title={shut.title}
      actions={<Button variant="outline" size="sm" onClick={() => model.showVault()}><Icon name="lock" />{shut.action}</Button>}>
      <Text>{shut.text}</Text></Note>}
    <Section title="Comandi da eseguire" level={3} icon={<Icon name="terminal" />} gap="lg">
      <Split>
        <Column gap="xs">
          <Text variant="soft">{ask.text}</Text>
          {starts && <Text variant="strong">{starts}</Text>}
        </Column>
        <Cluster>
          {ask.skip && <Button variant="ghost" loading={busy === 'skip'} disabled={busy !== '' || off !== ''} aria-describedby={why}
            onAction={() => model.runCommands(false)}>No, salta</Button>}
          <Button variant="outline" loading={busy === 'run'} disabled={busy !== '' || off !== ''} aria-describedby={why}
            onAction={() => model.runCommands(true)}><Icon name="play" />{ask.run}</Button>
        </Cluster>
      </Split>
      {off && <Text id={WHY} variant="note">{off}</Text>}
      {groups.length === 0
        ? <Empty title="Nessun comando trovato" description="L’analisi non ha trovato test né avvii. Puoi scrivere un comando tuo."
          action={<Button variant="outline" size="sm" onClick={() => model.showCommand('tests', '.')}><Icon name="rename" />Comando personalizzato</Button>} />
        : <>
          <FormField label="Memoria dei container (GB)" error={memory.error || undefined}
            help={`Per ogni container che costruisce, prova e avvia il progetto. Vuoto: Daodan usa la memoria libera di questo PC, fino a quella di una CI (ora ${memory.fallback.toLocaleString('it-IT')} GB). Resta su questo PC e vale dal prossimo avvio.`}>
            <Input short="xs" inputMode="numeric" autoComplete="off" disabled={sending} placeholder={memory.fallback.toLocaleString('it-IT')}
              value={memory.value} onChange={event => model.editMemory(event.target.value)} />
          </FormField>
          <Grid min="md" gap="lg">{groups.map(group => <Card key={group.key}>
            <Section title={group.title} level={4} icon={<Icon name="package" />} gap="lg">
              {group.slots.map(slot => <SlotPick key={slot.key} slot={slot} draft={s.envDrafts[slot.key]}
                sending={sending} busy={busy} off={off !== ''} />)}
            </Section>
          </Card>)}</Grid>
        </>}
    </Section>
  </>;
}
