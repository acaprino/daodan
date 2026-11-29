// Under the step that runs the project's code: every command the analysis found, a card for each module of the map that holds its
// folder, each slot with its commands and where each comes from, the one it arrives with already picked, «Nessuno», and the window that
// writes the person's own (`command-form.tsx`); the button that starts what is picked, and the one that starts the preselection as it
// is. Why the step ran nothing, while nothing was started, is said above them. The logic is `commands.ts`.
import { Button, Card, Cluster, Column, Grid, Icon, RadioGroup, RadioGroupItem, Section, Select, Split, Text } from '@acaprino/sigrid/primitives';
import { Empty, Note } from '@acaprino/sigrid/components';
import { commandList, FEW_PICKS, hasPreselection, offerNote, pickedCount, runOff } from './commands.ts';
import type { Slot } from './commands.ts';
import { planSteps } from './plan.ts';
import { model, useModel } from './use-model.ts';

const STEP = 'run_and_observe';
// Why the buttons are off, in the note's text.
const WHY = 'commands-why';

// One control for a slot: its commands and «Nessuno», as radios when they are few; and the way to write one's own for its folder.
function SlotPick({ slot }: { slot: Slot }) {
  const pick = (value: string) => model.pickCommand(slot.key, value);
  return <Column gap="sm">
    <Text variant="strong">{slot.title}</Text>
    {slot.choices.length <= FEW_PICKS
      ? <RadioGroup aria-label={slot.title} value={slot.pick} onValueChange={pick}>
        {slot.choices.map(({ value, label, about }) => <RadioGroupItem key={value} value={value}>
          {about ? <Column gap="xs"><Text mono>{label}</Text><Text variant="note">{about}</Text></Column> : label}</RadioGroupItem>)}
      </RadioGroup>
      : <Select aria-label={slot.title} value={slot.pick} onValueChange={pick}
        options={slot.choices.map(({ value, label, about }) => ({ value, label: [label, about].filter(Boolean).join(' · ') }))} />}
    <Cluster>
      <Button variant="ghost" size="sm" aria-label={`Comando personalizzato: ${slot.title}`} onClick={() => model.showCommand(slot.kind, slot.root)}>
        <Icon name="rename" />Comando personalizzato</Button>
    </Cluster>
  </Column>;
}

export function CommandsResult() {
  const s = useModel();
  const groups = commandList(s.server?.run?.plan, s.commandPicks), busy = s.commandBusy, off = runOff(s.server);
  const step = planSteps(s).find(row => row.id === STEP), offer = offerNote(s.server);
  const why = off ? WHY : undefined, picked = pickedCount(groups);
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
                onClick={() => { model.runCommands(false); }}><Icon name="play" />Esegui i selezionati ({picked})</Button>
            </Cluster>
          </Split>
          {off && <Text id={WHY} variant="note">{off}</Text>}
          <Grid min="md" gap="lg">{groups.map(group => <Card key={group.key} as="section" aria-label={group.title}>
            <Section title={group.title} level={4} icon={<Icon name="package" />} gap="lg">{group.slots.map(slot => <SlotPick key={slot.key} slot={slot} />)}</Section>
          </Card>)}</Grid>
        </>}
    </Section>
  </>;
}
