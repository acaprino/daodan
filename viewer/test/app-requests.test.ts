import { test } from 'node:test';
import assert from 'node:assert/strict';
import { asksNow, requestKeys, requestsOf } from '../app/requests.ts';

const host = (name: string) => ({ host: name, port: 443, address: null, network: false, declared_in: [] });
const gradle = { tool: 'gradle', project: '/p', requests: [host('repo.example.com')] }, empty = { tool: 'npm', project: '/p', requests: [] };
const command = (grade: string) => ({ kind: 'tests', root: '.', argv: ['pytest'], by: 'assistant', grade, author: 'ada', stated_at: '' });
const conflict = (conflict_id: number, open: boolean) => ({ conflict_id, open });
const answer = { host: 'git.example.com', answer: 'always', author: 'bob', answered_at: '' };
const of = (server: object | null, project: object | null = null) => ({ server, project }) as any;

test('what waits for an answer is the hosts, the commands proposed, the open conflicts and the answers of a file received', () => {
  const all = requestsOf(of({ egress: [gradle, empty], commands: [command('proposto'), command('confermato')] },
    { conflicts: [conflict(1, true), conflict(2, false)], answers: [answer] }));
  assert.deepEqual([all.groups, all.commands.length, all.conflicts.length, all.answers], [[gradle], 1, 1, [answer]]);
  assert.equal(requestKeys(all).length, 4);
  assert.deepEqual(requestKeys(requestsOf(of(null))), []);
});

test('something asks again only when it is something else: a group that grows is', () => {
  const keys = requestKeys(requestsOf(of({ egress: [gradle] })));
  const grown = requestKeys(requestsOf(of({ egress: [{ ...gradle, requests: [...gradle.requests, host('other.example.com')] }] })));
  assert.deepEqual([asksNow(keys, []), asksNow(keys, keys), asksNow(grown, keys), asksNow([], [])], [true, false, true, false]);
});
