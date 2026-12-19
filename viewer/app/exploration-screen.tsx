// The UI exploration, on a screen of its own: the conversation with it (what it does as it goes, what it asks to go on, the field
// the person writes to it in) and, beside it, the screen it is looking at, large. Where the two do not fit, the screens are in the thread.
import { useMemo, useState } from 'react';
import { useFocusKept } from '@acaprino/sigrid/shell';
import { Button, Card, Cluster, Column, Icon, Input, Picture, Split, Text } from '@acaprino/sigrid/primitives';
import { Empty, FormField, Lightbox } from '@acaprino/sigrid/components';
import { Chat } from '@acaprino/sigrid/assemblies';
import { SplitPane } from '@acaprino/sigrid/layout';
import { plural } from '../src/words.ts';
import type { DialogueMessage } from './server.ts';
import { chatOf, secretAsk, shotsOf, waitingAsks } from './dialogue.ts';
import type { Shot } from './dialogue.ts';
import { ScreenPanel } from './frame.tsx';
import { model, useModelSlice } from './use-model.ts';

export const explorationActions = () => null;

// A secret is typed in a field that hides it, over the field of the chat: its value goes to the exploration and is never in the thread.
function SecretRequest({ ask, busy }: { ask: DialogueMessage; busy: boolean }) {
  const [value, setValue] = useState('');
  const id = ask.id!;
  return <Card as="section" aria-label="Dato riservato chiesto dall’esplorazione">
    <form noValidate onSubmit={event => { event.preventDefault(); if (value) void model.tellExplorer({ ask: id, value }); }}>
      <Column gap="md">
        <FormField label={ask.ask!.question} help={ask.ask!.context ?? 'Usa un account di prova. Il valore va all’esplorazione e non resta nella conversazione.'}>
          <Input type="password" autoComplete="off" value={value} onChange={event => setValue(event.target.value)} />
        </FormField>
        <Cluster>
          <Button type="submit" loading={busy} disabled={!value}>Continua</Button>
          <Button type="button" variant="ghost" disabled={busy} onClick={() => { void model.tellExplorer({ ask: id, value: null }); }}>Non rispondere</Button>
        </Cluster>
      </Column>
    </form>
  </Card>;
}

// The screen the exploration looks at: the last one it showed, and the ones before it one press away.
function Screens({ shots }: { shots: readonly Shot[] }) {
  const [open, setOpen] = useState(false), [index, setIndex] = useState(0);
  const last = shots.at(-1);
  if (!last) return <Empty fill icon={<Icon name="image" />} title="Nessuna schermata" description="Le schermate che l’esplorazione guarda compaiono qui, in grande, man mano che avanza." />;
  return <Column pad="lg" gap="md" fill>
    <Split>
      <Text variant="strong">Schermata corrente</Text>
      <Button variant="outline" size="sm" onClick={() => { setIndex(shots.length - 1); setOpen(true); }}>
        <Icon name="windowMaximize" />{shots.length > 1 ? `Sfoglia ${plural(shots.length, 'schermata', 'schermate')}` : 'Ingrandisci'}</Button>
    </Split>
    <Picture src={last.src} alt={last.alt} ratio="wide" fit="contain" />
    <Text as="p" variant="soft">{[last.time, last.caption].filter(Boolean).join(' · ')}</Text>
    <Lightbox open={open} onOpenChange={setOpen} title="Schermate dell’esplorazione" images={shots} index={Math.min(index, shots.length - 1)} onIndexChange={setIndex} />
  </Column>;
}

export function ExplorationScreen() {
  const dialogue = useModelSlice(s => s.dialogue);
  const dialogueBusy = useModelSlice(s => s.dialogueBusy);
  const [panes, setPanes] = useState<1 | 2>(2);
  useFocusKept(panes);
  const secret = secretAsk(dialogue), waiting = waitingAsks(dialogue).length;
  const shots = useMemo(() => shotsOf(dialogue), [dialogue]);
  const messages = useMemo(() => chatOf(dialogue, { pictures: panes === 1 }), [dialogue, panes]);
  const none = dialogue.messages.length === 0;
  const chat = <Column pad="lg" gap="md" fill data-selectable="">
    <Chat label="Conversazione con l’esplorazione" assistantName="Esplorazione" messages={messages}
      placeholder="Scrivi all’esplorazione: un’indicazione, un dato che le serve"
      onSend={text => { void model.tellExplorer({ say: text }); }}
      onAnswerInquiry={(_, inquiry, answer) => { void model.tellExplorer({ ask: inquiry.id, value: answer.kind === 'text' ? answer.text : answer.values[0] ?? null }); }}
      onSkipInquiry={(_, inquiry) => { void model.tellExplorer({ ask: inquiry.id, value: null }); }}
      empty={<Empty title="Nessuna esplorazione in corso" description="Quando l’esplorazione dell’interfaccia parte, qui compaiono i suoi passi e i dati che ti chiede per proseguire." />} />
    {secret && <SecretRequest key={secret.id} ask={secret} busy={dialogueBusy === secret.id} />}
  </Column>;
  return <ScreenPanel title="Esplorazione" subtitle={none ? 'Nessuna in corso' : waiting ? 'Aspetta una tua risposta' : plural(shots.length, 'schermata', 'schermate')}>
    <SplitPane start={chat} startLabel="Conversazione" endLabel="Schermata corrente" label="Ridimensiona: conversazione"
      defaultSize={640} minStart={440} minEnd={420} show="start" storageKey="daodan.split.exploration" onPanesChange={setPanes}>
      <Screens shots={shots} />
    </SplitPane>
  </ScreenPanel>;
}
