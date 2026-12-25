// The UI exploration, on a screen of its own: the conversation with it (what it does as it goes, what it asks to go on, the field
// the person writes to it in) and, beside it, the screen it is looking at, large. Where the two do not fit, the screens are in the thread.
import { useEffect, useMemo, useRef, useState } from 'react';
import type { Ref } from 'react';
import { useFocusKept } from '@acaprino/sigrid/shell';
import { Button, Card, Cluster, Column, Icon, Picture, Split, Text } from '@acaprino/sigrid/primitives';
import { Empty, Lightbox } from '@acaprino/sigrid/components';
import { Chat } from '@acaprino/sigrid/assemblies';
import { SplitPane } from '@acaprino/sigrid/layout';
import { plural } from '../src/words.ts';
import type { DialogueMessage } from './server.ts';
import { chatOf, secretAsk, shotsOf, waitingAsks } from './dialogue.ts';
import type { Shot } from './dialogue.ts';
import { ScreenPanel } from './frame.tsx';
import { HiddenValue } from './hidden-value.tsx';
import { model, useModelSlice } from './use-model.ts';

// A secret is typed in a field that hides it, over the field of the chat: its value goes to the exploration and is never in the thread.
// `answer`: what the person gives, or null where they give nothing.
function SecretRequest({ ask, busy, field, answer }: { ask: DialogueMessage; busy: boolean; field: Ref<HTMLInputElement>; answer: (value: string | null) => void }) {
  const [value, setValue] = useState('');
  return <Card as="section" aria-label="Dato riservato chiesto dall’esplorazione">
    <form noValidate onSubmit={event => { event.preventDefault(); if (value) answer(value); }}>
      <Column gap="md">
        <HiddenValue ref={field} label={ask.ask!.question} help={ask.ask!.context ?? 'Usa un account di prova. Il valore va all’esplorazione e non resta nella conversazione.'}
          value={value} onValue={setValue} />
        <Cluster>
          <Button type="submit" loading={busy} disabled={!value}>Continua</Button>
          <Button type="button" variant="ghost" disabled={busy} onClick={() => answer(null)}>Non rispondere</Button>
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
  const secret = secretAsk(dialogue), waiting = waitingAsks(dialogue).length;
  // Secrets are given one after another by keyboard: the card that goes leaves the focus to the content, and the one that comes after an
  // answer takes it only from there. A question that finds the person on another control, or back from another screen, moves no focus.
  const field = useRef<HTMLInputElement>(null), answered = useRef(false);
  useFocusKept(panes, secret?.id);
  useEffect(() => {
    if (!secret || !answered.current) return;
    answered.current = false;
    if (field.current && document.activeElement?.contains(field.current)) field.current.focus();
  }, [secret?.id]);
  useEffect(() => () => { answered.current = false; }, []);
  const give = (ask: string, value: string | null) => {
    answered.current = true;
    void model.tellExplorer({ ask, value });
  };
  const shots = useMemo(() => shotsOf(dialogue), [dialogue]);
  const messages = useMemo(() => chatOf(dialogue, { pictures: panes === 1 }), [dialogue, panes]);
  const none = dialogue.messages.length === 0;
  const chat = <Column pad="lg" gap="md" fill data-selectable="">
    <Chat label="Conversazione con l’esplorazione" assistantName="Esplorazione" messages={messages}
      placeholder="Scrivi all’esplorazione: un’indicazione"
      onSend={text => { void model.tellExplorer({ say: text }); }}
      onAnswerInquiry={(_, inquiry, answer) => { void model.tellExplorer({ ask: inquiry.id, value: answer.kind === 'text' ? answer.text : answer.values[0] ?? null }); }}
      onSkipInquiry={(_, inquiry) => { void model.tellExplorer({ ask: inquiry.id, value: null }); }}
      empty={<Empty title="Nessuna esplorazione in corso" description="Quando l’esplorazione dell’interfaccia parte, qui compaiono i suoi passi e i dati che ti chiede per proseguire." />} />
    {secret && <SecretRequest key={secret.id} ask={secret} busy={dialogueBusy === secret.id} field={field} answer={value => give(secret.id!, value)} />}
  </Column>;
  return <ScreenPanel title="Esplorazione" subtitle={none ? 'Nessuna in corso' : waiting ? 'Aspetta una tua risposta' : plural(shots.length, 'schermata', 'schermate')}>
    <SplitPane start={chat} startLabel="Conversazione" endLabel="Schermata corrente" label="Ridimensiona: conversazione"
      defaultSize={640} minStart={440} minEnd={420} show="start" storageKey="daodan.split.exploration" onPanesChange={setPanes}>
      <Screens shots={shots} />
    </SplitPane>
  </ScreenPanel>;
}
