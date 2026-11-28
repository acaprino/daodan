// Under the step that runs the project's code: every command the analysis found, by the module of the map that holds its folder, each
// slot with its commands and where each comes from, the one it arrives with already picked, «Nessuno», and the window that writes the
// person's own (`command-form.tsx`); the button that starts what is picked, and the one that starts the preselection as it is. Why the
// step ran nothing, while nothing was started, is said above them. The logic is `commands.ts`.
import { Button, Cluster, Column, Icon, RadioGroup, RadioGroupItem, Section, Select, Text } from '@acaprino/sigrid/primitives';
import { Disclosure, Note } from '@acaprino/sigrid/components';
import { commandList, FEW_PICKS, hasPreselection, offerNote, openAtFirst, runOff } from './commands.ts';
import type { Slot } from './commands.ts';
import { planSteps } from './plan.ts';
import { model, useModel } from './use-model.ts';

const STEP = 'run_and_observe';
// Why the buttons are off, in the note's text.
const WHY = 'commands-why';

// One control for a slot: its commands and «Nessuno», as radios when they are few; and the way to write one's own for its folder.
function SlotPick({ slot }: { slot: Slot }) {
  const pick = (value: string) => model.pickCommand(slot.key, value);
  return <Column gap="xs">
    <Text variant="strong">{slot.title}</Text>
    {slot.choices.length <= FEW_PICKS
      ? <RadioGroup aria-label={slot.title} value={slot.pick} onValueChange={pick}>
        {slot.choices.map(choice => <RadioGroupItem key={choice.value} value={choice.value}>{choice.label}</RadioGroupItem>)}
      </RadioGroup>
      : <Select aria-label={slot.title} value={slot.pick} options={slot.choices.map(({ value, label }) => ({ value, label }))} onValueChange={pick} />}
    <Cluster>
      <Button variant="ghost" size="sm" aria-label={`Scrivi il tuo comando: ${slot.title}`} onClick={() => model.showCommand(slot.kind, slot.root)}>
        <Icon name="rename" />Scrivi il tuo comando</Button>
    </Cluster>
  </Column>;
}

export function CommandsResult() {
  const s = useModel();
  const groups = commandList(s.server?.run?.plan, s.commandPicks), busy = s.commandBusy, off = runOff(s.server);
  const step = planSteps(s).find(row => row.id === STEP), offer = offerNote(s.server);
  const open = openAtFirst(groups);
  return <Column gap="lg">
    {step?.why && step.status === 'skipped' && <Note tone="info" announce={false} title="Nessun comando è stato eseguito.">
      <Text pre data-selectable="">{step.why}</Text></Note>}
    {offer && <Note tone={offer.tone} announce={false} title={offer.title}><Text pre data-selectable="">{offer.text}</Text></Note>}
    <Section title="Comandi da eseguire" level={3} icon={<Icon name="terminal" />}>
      {groups.length === 0
        ? <Text as="p" variant="muted">L’analisi non ha trovato comandi di test o di avvio. Puoi scriverne uno tuo dalla palette: «Comandi del progetto…».</Text>
        : <Column gap="md">
          <Text as="p" variant="soft">Gira solo ciò che scegli, nel container. Ogni posto arriva con il comando migliore già scelto; quello proposto dall’assistente non lo è mai.</Text>
          <Column gap="xs">{groups.map(group => <Disclosure key={group.key} label={group.title} summary={group.summary} defaultOpen={open}>
            <Column gap="lg">{group.slots.map(slot => <SlotPick key={slot.key} slot={slot} />)}</Column>
          </Disclosure>)}</Column>
          <Cluster>
            <Button variant="outline" loading={busy === 'run'} disabled={busy !== '' || off !== ''} aria-describedby={off ? WHY : undefined}
              onClick={() => { model.runCommands(false); }}><Icon name="play" />Avvia i comandi scelti</Button>
            <Button variant="ghost" loading={busy === 'preselected'} disabled={busy !== '' || off !== '' || !hasPreselection(groups)}
              aria-describedby={off ? WHY : undefined} onClick={() => { model.runCommands(true); }}>Usa i preselezionati</Button>
          </Cluster>
          {off && <Text id={WHY} variant="note">{off}</Text>}
        </Column>}
    </Section>
  </Column>;
}
