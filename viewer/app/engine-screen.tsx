// The engine and the questions: a question on the run in view as a conversation (the question, the tools the answer took, the
// answer), and beside it the engine and the MCP server.
import { useState } from 'react';
import { Button, Cell, Column, Icon, ScrollArea, Section, Text } from '@acaprino/sigrid/primitives';
import { DescriptionList, Empty, Message, ResponseStream, Suggestions, ToolCall } from '@acaprino/sigrid/components';
import type { Suggestion } from '@acaprino/sigrid/components';
import { SplitPane } from '@acaprino/sigrid/layout';
import { Conversation, PromptInput } from '@acaprino/sigrid/assemblies';
import { Loading } from '../src/states.tsx';
import { EngineForm } from './engine-form.tsx';
import { askedWord, askNote, askReason, engineDestination, engineDirty, isAsking, lastQuestion, mcpFacts, responseAgent, responseStreamStatus, toolUse } from './engine.ts';
import { ScreenPanel, useFrame } from './frame.tsx';
import type { Detail } from './frame.tsx';
import { ctx, isOpenedFile, slug } from './snapshot.ts';
import type { Asked, Snapshot } from './snapshot.ts';
import { model, useModel, useModelSlice } from './use-model.ts';
import { useNarrow } from './work.tsx';

function BackToStep() {
  const { go } = useFrame();
  return <Button variant="outline" onClick={() => go(() => model.navigate('analysis'))}><Icon name="back" />Torna al passo</Button>;
}
// In the window's action bar: the way back to the step that sent here. The question is sent from its own field.
export const engineActions = (s: Snapshot) => (s.engineFromStep ? <BackToStep /> : null);

// Questions any codebase answers: a press writes one in the field, and the person sends it.
const READY: readonly Suggestion[] = [
  { id: 'entry', label: 'Quali sono i punti d’ingresso del progetto?' },
  { id: 'shape', label: 'Come sono divisi i moduli, e chi dipende da chi?' },
  { id: 'outside', label: 'Quali servizi esterni vengono chiamati, e da dove?' },
];

// Why the question waits, said once, under its field.
const WHY = 'ask-why';
// One question and what answered it: the tools the engine took, then Sigrid's ResponseStream across streaming, stopped, failed and done states.
function Exchange({ asked, canAsk }: { asked: Asked; canAsk: boolean }) {
  const status = responseStreamStatus(asked.state);
  const error = status === 'failed' ? (asked.cause || `Domanda ${askedWord(asked.state)}.`) : undefined;
  const repeat = () => { void model.ask(asked.question); };
  return <>
    <Message from="user">{asked.question}</Message>
    {asked.tools.map((tool, index) => { const use = toolUse(tool); return <ToolCall key={index} name={use.name} summary={use.value || undefined} input={use.value || undefined} />; })}
    <ResponseStream
      text={asked.text}
      status={status}
      error={error}
      agent={asked.agent ?? responseAgent(null)}
      meta={asked.ms !== undefined ? { ms: asked.ms } : undefined}
      onStop={status === 'streaming' ? () => { void model.stopAsk(); } : undefined}
      onContinue={canAsk && status === 'stopped' ? repeat : undefined}
      onRetry={canAsk && status === 'failed' ? repeat : undefined}
      onRegenerate={canAsk && status === 'done' ? repeat : undefined}
    />
  </>;
}

// The answer is drawn through Sigrid's ResponseStream: fenced code blocks render as code, prose streams word by word.
function Thread() {
  const s = useModel(), { go } = useFrame();
  const { asked } = s, c = ctx(s), opened = isOpenedFile(s);
  const last = lastQuestion(s.server?.asked);
  const asking = isAsking(s), blocked = askReason({ server: s.server }), note = askNote({ server: s.server, asked: s.asked });
  const saving = s.engineBusy.includes('save'), canAsk = !saving && !asking && blocked === '';
  const engine = s.server?.engine, dirty = engineDirty(engine, s.engineDraft);
  return <Column fill gap="xs">
    <Conversation label="Domande al motore" busy={asking}
      empty={<Empty title="Chiedi al codice" description="Il motore legge la mappa solo con le operazioni di Daodan: cerca, poi legge quello che serve."
        action={!c && <Button variant="outline" size="sm" onClick={() => go(() => model.selectStage('repository'))}>Vai al repository</Button>} />}>
      {asked.length > 0 ? asked.map((item, at) => <Exchange key={at} asked={item} canAsk={canAsk} />) : last ? <Text as="p" variant="muted" pre>{last}</Text> : null}
    </Conversation>
    <Column pad="md" gap="xs">
      {!asked.length && blocked === '' && <Suggestions label="Domande pronte" items={READY} disabled={asking} onSelect={item => model.setQuestion(item.label)} />}
      {engine?.engine && !blocked && <Text variant="strong">Motore attivo · {engineDestination(engine)}</Text>}
      {dirty && !blocked && <Text tone="warning">La prova usa le modifiche. Le domande usano il motore salvato.</Text>}
      <PromptInput label="Domanda" placeholder="Dove viene firmato un token, e chi lo verifica?" describedBy={WHY} value={s.question} onValueChange={model.setQuestion}
        onSubmit={text => { model.ask(text); }} onStop={() => { void model.stopAsk(); }} busy={asking} disabled={blocked !== '' || saving} sendLabel="Chiedi" />
      <Text id={WHY} variant="note">{note || (c && !opened ? `Il motore usa il run ${c.run_id} di ${slug(c)}.` : '')}</Text>
    </Column>
  </Column>;
}

function McpServer() {
  const { server } = useModel();
  const facts = server && mcpFacts(server);
  return <Section title="Server MCP" level={3} icon={<Icon name="code" />}>
    {facts ? <Column data-selectable="">
      <Text as="p" variant="soft">Per una sessione tua: avvia Daodan sul checkout con questo comando.</Text>
      <DescriptionList aria-label="Server MCP" items={facts} />
    </Column> : <Text as="p" variant="muted">{ctx({ server }) ? 'Il server non ha dato il comando del server MCP.' : 'Disponibile dopo la selezione di una repository.'}</Text>}
  </Section>;
}

// The engine and the server of the operations: beside the conversation where there is room, in the details where there is not.
const Setup = () => <Column gap="xl"><EngineForm /><McpServer /></Column>;
const SETUP: Detail = { id: 'engine.setup', title: 'Impostazioni del motore', icon: 'ai', name: 'Motore e server MCP', content: <Setup /> };

export function EngineScreen() {
  const read = useModelSlice(s => s.server !== null), serverError = useModelSlice(s => s.serverError);
  const context = useModelSlice(ctx);
  const { detail, show, close, asking } = useFrame();
  const [panes, setPanes] = useState<1 | 2>(2), narrow = useNarrow();
  if (!read) {
    return <ScreenPanel title="Motore e domande">
      {!serverError && <Column pad="lg"><Loading label="Lettura dello stato del server…" /></Column>}
    </ScreenPanel>;
  }
  const shown = detail?.id === SETUP.id && !asking;
  return <ScreenPanel title="Motore e domande" subtitle={!(narrow && context) && (slug(context) || 'Nessuna repository')}
    actions={panes === 1 && <Button variant="ghost" size="sm" aria-pressed={shown} onClick={() => (shown ? close() : show(SETUP))}><Icon name="sliders" />Impostazioni</Button>}>
    <Cell grow>
      <SplitPane start={<ScrollArea aria-label="Motore e server MCP" pad="lg"><Setup /></ScrollArea>} startLabel="Motore e server MCP" endLabel="Domande al motore"
        label="Ridimensiona: motore" defaultSize={400} minStart={320} minEnd={420} show="end" storageKey="daodan.split.engine" onPanesChange={setPanes}>
        <Thread />
      </SplitPane>
    </Cell>
  </ScreenPanel>;
}
