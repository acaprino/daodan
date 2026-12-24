// The conversation of a UI exploration with the person (`ui_dialogue.py`), as the page keeps it and as the chat draws it: what the
// exploration says and shows, what it asks, and what the person answered. It draws nothing.
import type { ChatInquiry, ChatMessage } from '@acaprino/sigrid/assemblies';
import type { DialogueMessage, DialoguePage, DialogueSummary } from './server.ts';

export type Dialogue = { token: string; next: number; messages: DialogueMessage[] };
export const NO_DIALOGUE: Dialogue = { token: '', next: 1, messages: [] };

// What is read after the last message kept, joined to it: another exploration starts anew, and a request takes the state it has now.
export function joined(kept: Dialogue, page: DialoguePage): Dialogue {
  const states = new Map(page.asks.map(ask => [ask.id, ask]));
  const before = page.token === kept.token ? kept.messages.filter(message => message.n < (page.messages[0]?.n ?? page.next)) : [];
  return {
    token: page.token, next: page.next,
    messages: [...before, ...page.messages].map(message => {
      const now = message.id === undefined ? undefined : states.get(message.id);
      return now ? { ...message, state: now.state, answer: now.answer } : message;
    }),
  };
}

// Whether the page has all the server says there is, and the requests as they are now: otherwise it reads again, from `after`.
export const behind = (kept: Dialogue, summary: DialogueSummary | null | undefined): { after: number } | null => {
  if (!summary) return null;
  if (summary.token !== kept.token) return { after: 0 };
  const waiting = waitingAsks(kept).map(message => message.id).join(' ');
  return summary.next !== kept.next || summary.waiting.join(' ') !== waiting ? { after: kept.next - 1 } : null;
};

export const waitingAsks = (dialogue: Dialogue) => dialogue.messages.filter(message => message.kind === 'ask' && message.state === 'waiting');
// A secret is typed in a field that hides it, which an inquiry of the chat has not: it waits in a card of its own.
export const secretAsk = (dialogue: Dialogue) => waitingAsks(dialogue).find(message => message.ask?.kind === 'secret');
export const askKeys = (summary: DialogueSummary | null | undefined) => (summary?.waiting ?? []).map(id => `explore ${id}`);

const SETTLED: Record<string, string> = { declined: 'Non hai risposto: l’esplorazione prosegue senza.', expired: 'Richiesta scaduta senza risposta.' };
const clock = new Intl.DateTimeFormat('it-IT', { hour: '2-digit', minute: '2-digit' });
const time = (at: string) => { const when = new Date(at); return Number.isNaN(when.getTime()) ? undefined : clock.format(when); };

function inquiry(message: DialogueMessage): ChatInquiry {
  const ask = message.ask!, secret = ask.kind === 'secret';
  const decision = message.state === 'waiting' ? undefined
    : message.state === 'answered' ? { answered: true, text: message.answer ?? '' }
    : { answered: false, text: SETTLED[message.state ?? ''] ?? SETTLED.expired };
  return {
    id: message.id ?? String(message.n), question: ask.question, context: ask.context, icon: secret ? 'key' : 'help', skippable: true,
    skipLabel: 'Non rispondere', submitLabel: 'Continua',
    ...(ask.options && { options: ask.options.map(option => ({ value: option, label: option })) }),
    ...(decision && { decision }),
  };
}

// The pictures the exploration showed, oldest first: the screen beside the thread shows the last one.
export type Shot = { id: string; src: string; alt: string; caption: string; time?: string };
export const shotsOf = (dialogue: Dialogue): Shot[] => dialogue.messages.filter(message => message.kind === 'screenshot' && message.image)
  .map(message => ({ id: String(message.n), src: `data:image/png;base64,${message.image}`, alt: message.text, caption: message.text, time: time(message.at) }));

const inline = (message: DialogueMessage) => `![${message.text.replace(/[\[\]\n]/g, ' ')}](data:image/png;base64,${message.image})`;  // text with no grammar: a caption on one line

// What the exploration says on several lines (what a program printed), as a block of code: the chat's Markdown would join the lines and
// read marks in them. The fence is longer than any run of its mark in the text, so that no line of the text closes it.
function written(text: string): string {
  let fence = '```';
  while (text.includes(fence)) fence += '`';
  return `${fence}\n${text}\n${fence}`;
}

// The turns of the chat, oldest first. What the exploration did between two requests is one turn, a step for each thing: a step is one
// line, so what it says on several is a turn of its own. A request is a turn of its own; a secret that waits is typed in its field, not here.
// `pictures`: the screens are in the thread, where there is no room for them beside it.
export function chatOf(dialogue: Dialogue, { pictures = true }: { pictures?: boolean } = {}): ChatMessage[] {
  const turns: ChatMessage[] = [];
  let run: DialogueMessage[] = [];
  const close = () => {
    if (run.length === 0) return;
    const shown = pictures ? run.filter(message => message.kind === 'screenshot' && message.image) : [];
    turns.push({
      id: `run ${run[0].n}`, from: 'assistant', time: time(run.at(-1)!.at), text: shown.map(inline).join('\n\n'),
      trail: run.map(message => ({
        id: String(message.n), title: message.kind === 'screenshot' ? `Schermata: ${message.text}` : message.text,
        state: 'done' as const,
      })),
    });
    run = [];
  };
  for (const message of dialogue.messages) {
    const lines = message.from === 'explorer' && message.kind === 'update' && message.text.includes('\n');
    if (message.from === 'explorer' && message.kind !== 'ask' && !lines) { run.push(message); continue; }
    close();
    if (lines) { turns.push({ id: String(message.n), from: 'assistant', time: time(message.at), text: written(message.text) }); continue; }
    if (message.from === 'person') turns.push({ id: String(message.n), from: 'user', time: time(message.at), text: message.text });
    else if (message.ask && !(message.ask.kind === 'secret' && message.state === 'waiting')) {
      turns.push({ id: String(message.n), from: 'assistant', time: time(message.at), text: '', inquiries: [inquiry(message)] });
    }
  }
  close();
  return turns;
}
