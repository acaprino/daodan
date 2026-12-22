import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  askedTitle, busyFor, groupKey, hostsOf, reachesNetwork, REPLIES, repliedWords, REPLY_SCOPES, replyBody, replyFor, requestFacts, waitingHosts, waits,
} from '../app/egress.ts';
import type { HostGroup, HostRequest } from '../app/server.ts';

const request = (host: string, more: Partial<HostRequest> = {}): HostRequest =>
  ({ host, port: 443, address: '93.184.216.34', network: false, declared_in: [], ...more });
const gradle: HostGroup = { tool: 'gradle', project: '/p', requests: [request('repo.example.com', { declared_in: ['build.gradle'] }), request('repo.example.com', { port: 8443 })] };
const npm: HostGroup = { tool: 'npm', project: '/p', requests: [request('npm.local', { address: '10.0.0.4', network: true })] };

test('an answer is for every host of the group, each once, and says what was answered', () => {
  assert.deepEqual(hostsOf(gradle), ['repo.example.com']);
  assert.deepEqual(replyBody(npm, 'block'), { hosts: ['npm.local'], reply: 'block' });
  const first = { ...npm, analysis: 'a'.repeat(32) };
  assert.notEqual(groupKey(first), groupKey({ ...npm, analysis: 'b'.repeat(32) }));
  assert.deepEqual(replyBody(first, 'once'), { hosts: ['npm.local'], reply: 'once', analysis: first.analysis });
  assert.deepEqual(REPLIES.map(item => item.reply).sort(), ['always', 'block', 'no', 'once']);
  assert.equal(repliedWords('always', ['a.example', 'b.example']), 'Host approvati per questo progetto: a.example, b.example.');
  assert.equal(repliedWords('once', ['a.example']), 'Host approvati per questa analisi: a.example.');
  assert.deepEqual(REPLY_SCOPES.map(s => s.id), ['once', 'always']);
  assert.deepEqual([replyFor(true, 'once'), replyFor(true, 'always'), replyFor(false, 'once'), replyFor(false, 'always')], ['once', 'always', 'no', 'block']);
  assert.deepEqual([busyFor(null, 'k'), busyFor({ key: 'other', reply: 'once' }, 'k'), busyFor({ key: 'k', reply: 'always' }, 'k'), busyFor({ key: 'k', reply: 'block' }, 'k')],
    [null, null, 'allow', 'deny']);
});

test('a request says its port, its address and the files that declare it; the user network is marked', () => {
  assert.deepEqual(requestFacts(gradle.requests[0]), { port: '443', address: '93.184.216.34', declared: 'build.gradle' });
  assert.deepEqual(requestFacts(request('x.example', { address: null, port: 80 })), { port: '80', address: 'non risolto', declared: 'nessun file del progetto' });
  assert.deepEqual([reachesNetwork(gradle), reachesNetwork(npm)], [false, true]);
  assert.deepEqual([waits(npm), waits({ ...npm, requests: [] }), groupKey(npm) !== groupKey(gradle)], [true, false, true]);
  assert.deepEqual([askedTitle(npm), askedTitle(gradle)], ['npm vuole accedere a un host', 'gradle vuole accedere a 2 host']);
  assert.deepEqual([waitingHosts([gradle, npm, npm]), waitingHosts(undefined)], [['repo.example.com:443', 'repo.example.com:8443', 'npm.local:443'], []]);
});
