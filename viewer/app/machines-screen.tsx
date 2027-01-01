// The Linux machine of Daodan on this PC: on or off, what it uses, its containers with what they print, and the button that turns it on
// and off. It is read again and again only while this page is in view.
import { useEffect, useId, useLayoutEffect, useRef } from 'react';
import { Badge, Button, Column, Icon, Progress, ScrollArea, Section, Text } from '@acaprino/sigrid/primitives';
import { DescriptionList, Empty, ItemList, ItemRow, Note } from '@acaprino/sigrid/components';
import { Failed, Loading } from '../src/states.tsx';
import { plural } from '../src/words.ts';
import { ScreenPanel, useFrame } from './frame.tsx';
import { boxFacts, logWords, machineBoxes, machineFacts, machinePower, machineState } from './machine.ts';
import type { Machine } from './server.ts';
import { model, useModelSlice } from './use-model.ts';

const BOX = 'machine.box';

// One button in one place: what it does is what the machine is not. The line under the title says what ends with it.
function Power() {
  const machine = useModelSlice(s => s.machine), turning = useModelSlice(s => s.machineTurning);
  const power = machinePower(machine), on = turning ? turning === 'start' : power.on;
  return <Button variant={on ? 'default' : 'outline'} loading={turning !== ''} disabled={!turning && power.off !== ''} disabledReason={power.off || undefined}
    onClick={() => { void model.turnMachine(power.on); }}><Icon name={on ? 'play' : 'stop'} />{on ? 'Avvia' : 'Spegni'}</Button>;
}

// The last lines, the newest in view: it follows them until the person scrolls up to read.
function Lines({ text }: { text: string }) {
  const id = useId(), follows = useRef(true);  // by its id: Sigrid's ScrollArea takes no ref
  useLayoutEffect(() => {
    const area = document.getElementById(id);
    if (area && follows.current) area.scrollTop = area.scrollHeight;
  }, [id, text]);
  return <ScrollArea id={id} bounded aria-label="Ultime righe del container"
    onScroll={({ currentTarget: at }) => { follows.current = at.scrollHeight - at.clientHeight - at.scrollTop < 16; }}><Text as="p" variant="note" pre mono selectable>{text}</Text></ScrollArea>;
}

// What a container prints: read with the machine while the details are open.
function Log({ name }: { name: string }) {
  const log = useModelSlice(s => s.machineLog);
  useEffect(() => model.showMachineLog(name), [name]);
  if (log?.name !== name || (!log.found && !log.error)) return <Loading label="Lettura delle righe del container…" />;
  if (!log.found) return <Failed title="Le righe del container non si leggono." cause={log.error} />;
  const { why, text } = logWords(log.found);
  return why ? <Text as="p" variant="muted">{why}</Text> : <Lines text={text} />;
}

// The details follow the machine: they read it by themselves.
function Box({ name }: { name: string }) {
  const machine = useModelSlice(s => s.machine);
  const box = machine && machineBoxes(machine).find(one => one.name === name);
  return <>
    {box ? <DescriptionList items={boxFacts(box)} /> : <Text as="p" variant="muted">Il container non c’è più.</Text>}
    <Section title="Ultime righe" level={3} icon={<Icon name="terminal" />}><Log name={name} /></Section>
  </>;
}

function Boxes({ machine }: { machine: Machine }) {
  const { show, detail } = useFrame();
  const rows = machineBoxes(machine), left = rows.length > 0 && !machine.busy;
  if (!rows.length) return <Empty title="Nessun container" description={machine.busy ? 'L’analisi non ne ha ancora creati.' : 'Compaiono qui mentre un’analisi lavora.'} />;
  return <>
    {left && <Text as="p" variant="note">Nessuna analisi li usa: li ha lasciati una interrotta, e la prossima li toglie.</Text>}
    <ItemList flush aria-label="Container della macchina">{rows.map(box =>
      <ItemRow key={box.name} title={box.title} description={box.image} facts={box.uses.map(text => ({ text, numeric: true }))}
        end={<Badge variant="secondary" tone={box.running ? 'info' : undefined}>{box.said}</Badge>} current={detail?.id === BOX && detail.key === box.name}
        onClick={() => show({ id: BOX, key: box.name, title: 'Container', icon: 'package', name: box.title, content: <Box name={box.name} /> })} />)}
    </ItemList>
  </>;
}

function Found({ machine }: { machine: Machine }) {
  const facts = machineFacts(machine), { memory } = machine, live = machine.state === 'on';
  return <>
    {machine.state === 'unavailable' && <Note tone="warning" title="La macchina Linux non è disponibile."><Text pre data-selectable="">{[machine.cause, machine.remedy].filter(Boolean).join('\n')}</Text></Note>}
    {machine.state === 'no_answer' && <Note tone="warning" announce={false} title="La macchina non risponde.">Daodan ci riprova da solo. Se continua così, premi «Spegni» e avviala di nuovo.</Note>}
    {facts.length > 0 && <Section title="Consumi" level={3} icon={<Icon name="cpu" />}>
      {live && memory && <Progress aria-label="Memoria della macchina" size="sm" value={memory.used} max={memory.total} valueText={facts[0].value} />}
      <DescriptionList aria-label="Consumi della macchina" items={facts} />
    </Section>}
    {live && <Section title="Container" level={3} icon={<Icon name="package" />}><Boxes machine={machine} /></Section>}
    {machine.state === 'off' && <Text as="p" variant="muted">Se la avvii da qui resta accesa finché la spegni, chiudi Daodan o parte un’analisi, che la usa e alla fine la spegne.</Text>}
  </>;
}

export function MachinesScreen() {
  const machine = useModelSlice(s => s.machine), error = useModelSlice(s => s.machineError), seen = useModelSlice(s => s.kept.screen === 'machines');
  useEffect(() => (seen ? model.watchMachine() : undefined), [seen]);
  const turning = useModelSlice(s => s.machineTurning);
  const state = machine && machineState(machine, turning), running = machine ? machineBoxes(machine).filter(box => box.running).length : 0;
  return <ScreenPanel title="Macchine Linux" subtitle={state ? [state.line, running > 0 && plural(running, 'container in corso', 'container in corso')].filter(Boolean).join(' · ') : undefined}
    actions={<>{state && <Badge variant="secondary" tone={state.tone} role="status">{state.said}</Badge>}<Power /></>}>
    <Column pad="lg" gap="xl">
      {error && <Failed title="Lo stato della macchina non si legge." cause={error} />}
      {machine ? <Found machine={machine} /> : !error && <Loading label="Lettura dello stato della macchina…" />}
    </Column>
  </ScreenPanel>;
}
