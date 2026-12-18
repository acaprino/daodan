// The conversation with the UI exploration, in the drawer of the requests: what it does and sees as it goes, what it asks to go on,
// and the field the person writes to it in. A secret it asks for is typed in a field that hides it, over the thread.
import { useState } from 'react';
import { Button, Card, Cluster, Column, Input } from '@acaprino/sigrid/primitives';
import { Empty, FormField } from '@acaprino/sigrid/components';
import { Chat } from '@acaprino/sigrid/assemblies';
import type { DialogueMessage } from './server.ts';
import { chatOf, secretAsk } from './dialogue.ts';
import { model, useModel } from './use-model.ts';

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
          <Button type="submit" variant="outline" loading={busy} disabled={!value}>Continua</Button>
          <Button type="button" variant="ghost" disabled={busy} onClick={() => { void model.tellExplorer({ ask: id, value: null }); }}>Non rispondere</Button>
        </Cluster>
      </Column>
    </form>
  </Card>;
}

export function DialogueDrawer() {
  const s = useModel(), secret = secretAsk(s.dialogue);
  return <Column gap="lg" fill data-selectable="">
    {secret && <SecretRequest key={secret.id} ask={secret} busy={s.dialogueBusy === secret.id} />}
    <Chat label="Conversazione con l’esplorazione" assistantName="Esplorazione" messages={chatOf(s.dialogue)}
      placeholder="Scrivi all’esplorazione: un’indicazione, un dato che le serve"
      onSend={text => { void model.tellExplorer({ say: text }); }}
      onAnswerInquiry={(_, inquiry, answer) => { void model.tellExplorer({ ask: inquiry.id, value: answer.kind === 'text' ? answer.text : answer.values[0] ?? null }); }}
      onSkipInquiry={(_, inquiry) => { void model.tellExplorer({ ask: inquiry.id, value: null }); }}
      empty={<Empty title="Nessuna esplorazione in corso" description="Quando l’esplorazione dell’interfaccia parte, qui compaiono i suoi passi, le schermate che vede e i dati che ti chiede per proseguire." />} />
  </Column>;
}
