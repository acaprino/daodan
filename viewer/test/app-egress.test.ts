import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  answeredName, askedWords, downloadFacts, groupKey, hostsOf, pendingGroup, putAside, reachesNetwork, REPLIES, repliedWords, replyBody, requestFacts, titleOf,
} from '../app/egress.ts';
import type { HostGroup, HostRequest } from '../app/server.ts';

const request = (host: string, more: Partial<HostRequest> = {}): HostRequest =>
  ({ host, port: 443, address: '93.184.216.34', network: false, declared_in: [], ...more });
const gradle: HostGroup = { tool: 'gradle', project: '/p', requests: [request('repo.example.com', { declared_in: ['build.gradle'] }), request('repo.example.com', { port: 8443 })] };
const npm: HostGroup = { tool: 'npm', project: '/p', requests: [request('npm.local', { address: '10.0.0.4', network: true })] };

test('the window asks about the first group not put aside; a group that changes is asked about again', () => {
  assert.equal(pendingGroup(undefined, []), null);
  assert.equal(pendingGroup([{ ...gradle, requests: [] }], []), null);
  assert.equal(pendingGroup([gradle, npm], []), gradle);
  assert.equal(pendingGroup([gradle, npm], [groupKey(gradle)]), npm);
  assert.equal(pendingGroup([gradle, npm], [groupKey(gradle), groupKey(npm)]), null);
  assert.deepEqual([putAside([gradle, npm], []), putAside([gradle, npm], [groupKey(npm)]), putAside(undefined, [groupKey(npm)])], [false, true, false]);
  const grown = { ...npm, requests: [...npm.requests, request('other.example.com')] };
  assert.equal(pendingGroup([grown], [groupKey(npm)]), grown);
});

test('an answer is for every host of the group, each once, and says what was answered', () => {
  assert.deepEqual(hostsOf(gradle), ['repo.example.com']);
  assert.deepEqual(replyBody(npm, 'block'), { hosts: ['npm.local'], reply: 'block' });
  assert.deepEqual(REPLIES.map(item => item.reply).sort(), ['always', 'block', 'no', 'once']);
  const two = { ...gradle, requests: [request('a.example'), request('b.example')] };
  assert.equal(repliedWords('always', two), 'Host approvati per questo progetto: a.example, b.example.');
  assert.equal(repliedWords('once', npm), 'Host approvati per questa analisi: npm.local.');
});

test('a request says its port, its address and the files that declare it; the user network is marked', () => {
  assert.deepEqual(requestFacts(gradle.requests[0]), { port: '443', address: '93.184.216.34', declared: 'build.gradle' });
  assert.deepEqual(requestFacts(request('x.example', { address: null, port: 80 })), { port: '80', address: 'non risolto', declared: 'nessun file del progetto' });
  assert.deepEqual([reachesNetwork(gradle), reachesNetwork(npm)], [false, true]);
  assert.equal(titleOf(npm), 'Rete per npm');
});

test('a consent to a download is a group of its own, with its weight, answered by its name and never as a host', () => {
  const heavy: HostGroup = { tool: 'app', project: '/p', requests: [],
    downloads: [{ download: 'electron', items: ['Xvfb', 'GTK 3', 'Electron'], megabytes: 140, declared_in: ['package.json#main'] }] };
  assert.equal(pendingGroup([heavy, npm], []), heavy);
  assert.deepEqual([pendingGroup([heavy], [groupKey(heavy)]), putAside([heavy], [groupKey(heavy)])], [null, true]);
  assert.notEqual(groupKey(heavy), groupKey({ ...heavy, downloads: [] }));
  assert.deepEqual(replyBody(heavy, 'always'), { downloads: ['electron'], reply: 'always' });
  assert.deepEqual([repliedWords('once', heavy), repliedWords('no', heavy)],
    ['Download approvati per questa analisi: electron.', 'Download rifiutati per questa analisi: electron.']);
  assert.deepEqual(downloadFacts(heavy.downloads![0]), { weight: 'circa 140 MB', items: 'Xvfb, GTK 3, Electron', declared: 'package.json#main' });
  assert.deepEqual([titleOf(heavy), reachesNetwork(heavy)], ['Download per app', false]);
  assert.notEqual(askedWords(heavy), askedWords(npm));
  assert.deepEqual([answeredName('download:electron'), answeredName('npm.local')], ['Download: electron', 'npm.local']);
});
