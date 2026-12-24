import { test } from 'node:test';
import assert from 'node:assert/strict';
import { askKeys, behind, chatOf, joined, NO_DIALOGUE, secretAsk, shotsOf, waitingAsks } from '../app/dialogue.ts';
import type { DialogueMessage } from '../app/server.ts';

const at = '2026-12-18T07:30:00+00:00';
const update = (n: number, text: string): DialogueMessage => ({ n, at, from: 'explorer', kind: 'update', text });
const ask = (n: number, kind: 'input' | 'choice' | 'secret', state: 'waiting' | 'answered' = 'waiting'): DialogueMessage =>
  ({ n, at, from: 'explorer', kind: 'ask', text: 'Quale?', id: `t-${n}`, state, ask: { kind, question: 'Quale?', ...(kind === 'choice' && { options: ['A', 'B'] }) } });

test('a page read after the last message is joined to it, and a request takes the state it has now', () => {
  const first = joined(NO_DIALOGUE, { token: 't', next: 3, messages: [update(1, 'Apro'), ask(2, 'input')], asks: [{ id: 't-2', state: 'waiting' }] });
  assert.deepEqual([first.messages.length, waitingAsks(first).length], [2, 1]);
  const later = joined(first, { token: 't', next: 4, messages: [update(3, 'Proseguo')], asks: [{ id: 't-2', state: 'answered', answer: 'ada' }] });
  assert.deepEqual(later.messages.map(m => [m.n, m.state, m.answer]), [[1, undefined, undefined], [2, 'answered', 'ada'], [3, undefined, undefined]]);
  assert.equal(waitingAsks(later).length, 0);
});

test('another exploration starts the conversation anew', () => {
  const old = joined(NO_DIALOGUE, { token: 't', next: 2, messages: [update(1, 'Apro')], asks: [] });
  const fresh = joined(old, { token: 'u', next: 2, messages: [update(1, 'Riparto')], asks: [] });
  assert.deepEqual(fresh.messages.map(m => m.text), ['Riparto']);
});

test('the page reads again when the server has more, another conversation, or a request that changed', () => {
  const kept = joined(NO_DIALOGUE, { token: 't', next: 3, messages: [update(1, 'Apro'), ask(2, 'input')], asks: [] });
  assert.equal(behind(kept, null), null);
  assert.equal(behind(kept, { token: 't', next: 3, waiting: ['t-2'] }), null);
  assert.deepEqual(behind(kept, { token: 't', next: 4, waiting: ['t-2'] }), { after: 2 });
  assert.deepEqual(behind(kept, { token: 't', next: 3, waiting: [] }), { after: 2 });
  assert.deepEqual(behind(kept, { token: 'u', next: 1, waiting: [] }), { after: 0 });
  assert.deepEqual(askKeys({ token: 't', next: 3, waiting: ['t-2'] }), ['explore t-2']);
});

test('what the exploration did between two requests is one turn of steps, a request an inquiry, and what the person wrote theirs', () => {
  const shot: DialogueMessage = { n: 2, at, from: 'explorer', kind: 'screenshot', text: 'Pagina [login]', image: 'AAAA' };
  const said: DialogueMessage = { n: 5, at, from: 'person', kind: 'said', text: 'Prova Report' };
  const dialogue = { token: 't', next: 7, messages: [update(1, 'Apro'), shot, ask(3, 'choice'), ask(4, 'input', 'answered'), said, update(6, 'Proseguo')] };
  const chat = chatOf(dialogue);
  assert.deepEqual(chat.map(turn => turn.id), ['run 1', '3', '4', '5', 'run 6']);
  assert.deepEqual(chat[0].trail?.map(step => step.title), ['Apro', 'Schermata: Pagina [login]']);
  assert.equal(chat[0].text, '![Pagina  login ](data:image/png;base64,AAAA)');
  assert.equal(chatOf(dialogue, { pictures: false })[0].text, '');
  assert.deepEqual(shotsOf(dialogue).map(shot => [shot.id, shot.src, shot.caption]), [['2', 'data:image/png;base64,AAAA', 'Pagina [login]']]);
  assert.deepEqual(chat[1].inquiries?.[0].options, [{ value: 'A', label: 'A' }, { value: 'B', label: 'B' }]);
  assert.equal(chat[1].inquiries?.[0].decision, undefined);
  assert.equal(chat[2].inquiries?.[0].decision?.answered, true);
  assert.deepEqual([chat[3].from, chat[3].text], ['user', 'Prova Report']);
});

test('a secret waits in a field of its own, never in the thread; answered, the thread says so without its value', () => {
  const dialogue = { token: 't', next: 2, messages: [ask(1, 'secret')] };
  assert.equal(secretAsk(dialogue)?.id, 't-1');
  assert.deepEqual(chatOf(dialogue), []);
  const done = chatOf({ token: 't', next: 2, messages: [{ ...ask(1, 'secret', 'answered'), answer: '••••' }] });
  assert.equal(done[0].inquiries?.[0].decision?.text, '••••');
});

test('what the exploration says on several lines is a turn of its own, with its lines as they are', () => {
  const printed = 'Il programma ha scritto:\nError: SHOP_JWT_SECRET is not set\n    at boot (server.js:4)';
  const chat = chatOf({ token: 't', next: 4, messages: [update(1, 'Avvio api'), update(2, printed), update(3, 'Proseguo')] });
  assert.deepEqual(chat.map(turn => [turn.id, turn.trail?.map(step => step.title), turn.text]),
    [['run 1', ['Avvio api'], ''], ['2', undefined, `\`\`\`\n${printed}\n\`\`\``], ['run 3', ['Proseguo'], '']]);
  const marks = 'prima\n```\ndentro\n```';  // no line of the text closes the block it is in
  assert.equal(chatOf({ token: 't', next: 2, messages: [update(1, marks)] })[0].text, `\`\`\`\`\n${marks}\n\`\`\`\``);
});
