// Under the step that runs the project's code: every command the analysis found, a card for each module of the map that holds its
// folder, each slot with its commands and where each comes from, the one it arrives with already picked, «Nessuno», its environment
// variables with all found values/sources, whole-source profiles («CI», «Esempio»), per-variable choice and custom values (`T3.B.35`),
// and the window that writes the person's own command (`command-form.tsx`); the button that starts what is picked, and the one that
// starts the preselection as it is, with the memory each container of the project may take (kept on this PC, sent with the button).
// Why the step ran nothing, while nothing was started, is said above them. The logic is `commands.ts`.
import { useState } from 'react';
import {
  Badge, Button, Card, Cluster, Column, Grid, Icon, Input, RadioGroup, RadioGroupItem, Section, Select, Split, Switch, Text,
  ToggleGroup, ToggleGroupItem,
} from '@acaprino/sigrid/primitives';
import { Empty, FormField, Note, SettingRow } from '@acaprino/sigrid/components';
import {
  commandList, ENV_USER, envNameError, FEW_PICKS, hasPreselection, memoryField, NONE, offerNote, pickedCount, runOff,
} from './commands.ts';
import type { EnvDraft, Slot } from './commands.ts';
import { planSteps } from './plan.ts';
import type { EnvProfile } from './server.ts';
import { model, useModel } from './use-model.ts';

const STEP = 'run_and_observe';
// Why the buttons are off, in the note's text.
const WHY = 'commands-why';

// Environment variables and CI pre-steps of one active command slot (`T3.B.35`): profile switch («CI», «Esempio»),
// per-variable dropdown with every found source/value (tracked `.env` values stay hidden), custom value kept only on
// this PC (never in `.daodan`), and optional other-folder CI pre-steps (never preselected).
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
            onValueChange={next => { if (next === 'ci' || next === 'example') model.pickEnvProfile(slot.key, next as EnvProfile); }}>
            <ToggleGroupItem value="ci" disabled={sending}>CI</ToggleGroupItem>
            <ToggleGroupItem value="example" disabled={sending}>Esempio</ToggleGroupItem>
          </ToggleGroup>
          : variables.profile && <Badge variant="secondary">{variables.profile === 'ci' ? 'Profilo CI' : 'Profilo Esempio'}</Badge>}
      </Split>
      {variables.items.map(item => <Column key={item.name} gap="xs">
        <FormField label={<Text mono>{item.name}</Text>} help={item.note || undefined}>
          <Select aria-label={`Variabile ${item.name}: ${slot.title}`} disabled={sending} value={item.pick}
            onValueChange={value => model.pickEnvVar(slot.key, item.name, value)} options={item.options} />
        </FormField>
        {item.pick === ENV_USER && <FormField label={`Valore per ${item.name}`} help="Resta su questo PC: non entra nel file .daodan.">
          <Input type="password" autoComplete="off" disabled={sending} aria-label={`Valore personalizzato per ${item.name}`}
            placeholder={item.hasValue ? 'Salvato su questo PC (vuoto per tenerlo)' : 'Scrivi il valore'}
            value={draft?.customValues?.[item.name] ?? ''}
            onChange={event => model.editEnvValue(slot.key, item.name, event.target.value)} />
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
      <FormField label="Valore" help="Resta su questo PC: non entra nel file .daodan.">
        <Input type="password" autoComplete="off" disabled={sending} aria-label={`Valore nuova variabile: ${slot.title}`}
          value={newValue} onChange={event => setNewValue(event.target.value)} />
      </FormField>
      <Cluster>
        <Button variant="outline" size="sm" disabled={sending} onClick={submitNew}><Icon name="check" />Aggiungi</Button>
        <Button variant="ghost" size="sm" disabled={sending} onClick={() => { setTried(false); onCloseAdd(); }}>Annulla</Button>
      </Cluster>
    </Column>}
  </Column>;
}

// One control for a slot: its commands and «Nessuno», as radios when they are few; its variables; and the way to write one's own for its folder.
function SlotPick({ slot, draft, sending }: { slot: Slot; draft: EnvDraft | undefined; sending: boolean }) {
  const [adding, setAdding] = useState(false);
  const pick = (value: string) => model.pickCommand(slot.key, value);
  return <Column gap="sm">
    <Text variant="strong">{slot.title}</Text>
    {slot.choices.length <= FEW_PICKS
      ? <RadioGroup aria-label={slot.title} disabled={sending} value={slot.pick} onValueChange={pick}>
        {slot.choices.map(({ value, label, about }) => <RadioGroupItem key={value} value={value} disabled={sending}>
          {about ? <Column gap="xs"><Text mono>{label}</Text><Text variant="note">{about}</Text></Column> : label}</RadioGroupItem>)}
      </RadioGroup>
      : <Select aria-label={slot.title} disabled={sending} value={slot.pick} onValueChange={pick}
        options={slot.choices.map(({ value, label, about }) => ({ value, label: [label, about].filter(Boolean).join(' · ') }))} />}
    {slot.pick !== NONE && <SlotVariables slot={slot} draft={draft} adding={adding} sending={sending} onCloseAdd={() => setAdding(false)} />}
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
  const groups = commandList(s.server?.run?.plan, s.commandPicks, s.envDrafts), busy = s.commandBusy, off = runOff(s.server);
  const step = planSteps(s).find(row => row.id === STEP), offer = offerNote(s.server);
  const why = off ? WHY : undefined, picked = pickedCount(groups);
  const memory = memoryField(s.server?.run?.plan, s.memoryDraft), sending = busy === 'run' || busy === 'preselected';
  return <>
    {step?.why && step.status === 'skipped' && <Note tone="info" announce={false} title="Nessun comando è stato eseguito.">
      <Text pre data-selectable="">{step.why}</Text></Note>}
    {offer && <Note tone={offer.tone} announce={false} title={offer.title}><Text pre data-selectable="">{offer.text}</Text></Note>}
    <Section title="Comandi da eseguire" level={3} icon={<Icon name="terminal" />} gap="lg">
      {groups.length === 0
        ? <Empty title="Nessun comando trovato" description="L’analisi non ha trovato test né avvii. Puoi scrivere un comando tuo."
          action={<Button variant="outline" size="sm" onClick={() => model.showCommand('tests', '.')}><Icon name="rename" />Comando personalizzato</Button>} />
        : <>
          <Split>
            <Text variant="soft">Daodan esegue solo i comandi che scegli, dentro il container. Quello consigliato è già selezionato; quello proposto dall’assistente non lo è mai.</Text>
            <Cluster>
              <Button variant="ghost" loading={busy === 'preselected'} disabled={busy !== '' || off !== '' || !hasPreselection(groups)} aria-describedby={why}
                onClick={() => { model.runCommands(true); }}>Usa i consigliati</Button>
              <Button variant="outline" loading={busy === 'run'} disabled={busy !== '' || off !== ''} aria-describedby={why}
                onClick={() => { model.runCommands(false); }}>
                <Icon name={picked > 0 ? 'play' : 'check'} />{picked > 0 ? `Esegui i selezionati (${picked})` : 'Conferma nessun comando'}</Button>
            </Cluster>
          </Split>
          {off && <Text id={WHY} variant="note">{off}</Text>}
          <FormField label="Memoria dei container (GB)" error={memory.error || undefined}
            help={`Per ogni container che costruisce, prova e avvia il progetto. Vuoto: Daodan usa la memoria libera di questo PC, fino a quella di una CI (ora ${memory.fallback.toLocaleString('it-IT')} GB). Resta su questo PC e vale dal prossimo avvio.`}>
            <Input short="xs" inputMode="numeric" autoComplete="off" disabled={sending} placeholder={memory.fallback.toLocaleString('it-IT')}
              value={memory.value} onChange={event => model.editMemory(event.target.value)} />
          </FormField>
          <Grid min="md" gap="lg">{groups.map(group => <Card key={group.key}>
            <Section title={group.title} level={4} icon={<Icon name="package" />} gap="lg">
              {group.slots.map(slot => <SlotPick key={slot.key} slot={slot} draft={s.envDrafts[slot.key]}
                sending={sending} />)}
            </Section>
          </Card>)}</Grid>
        </>}
    </Section>
  </>;
}
