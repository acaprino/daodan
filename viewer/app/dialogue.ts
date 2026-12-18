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
  const decision = message.state === 'waiting' ? (secret ? { answered: false, text: 'Rispondi nel riquadro sopra il messaggio.' } : undefined)
    : message.state === 'answered' ? { answered: true, text: message.answer ?? '' }
    : { answered: false, text: SETTLED[message.state ?? ''] ?? SETTLED.expired };
  return {
    id: message.id ?? String(message.n), question: ask.question, context: ask.context, icon: secret ? 'key' : 'help', skippable: true,
    skipLabel: 'Non rispondere', submitLabel: 'Continua',
    ...(ask.options && { options: ask.options.map(option => ({ value: option, label: option })) }),
    ...(decision && { decision }),
  };
}

// The turns of the chat, oldest first. A picture is in the text of its turn, over its caption.
export const chatOf = (dialogue: Dialogue): ChatMessage[] => dialogue.messages.map(message => ({
  id: String(message.n), from: message.from === 'person' ? 'user' as const : 'assistant' as const, time: time(message.at),
  text: message.kind === 'ask' ? ''
    : message.kind === 'screenshot' && message.image ? `![${message.text.replace(/[\[\]\n]/g, ' ')}](data:image/png;base64,${message.image})\n\n${message.text}`
    : message.text,
  ...(message.kind === 'ask' && message.ask && { inquiries: [inquiry(message)] }),
}));
