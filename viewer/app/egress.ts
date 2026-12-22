// The hosts a tool of the project asked to reach outside the registries, a group for each tool, as the state has them: what the page
// sends with the person's answer and what it says of it. It draws nothing.
import type { HostGroup, HostRequest } from './server.ts';

export type Reply = 'always' | 'once' | 'no' | 'block';
export type ReplyScope = 'once' | 'always';

// The two durations shown by `PermissionRequest`, paired with Allow/Deny (kept short so each segment stays on one line).
export const REPLY_SCOPES: readonly { id: ReplyScope; label: string }[] = [
  { id: 'once', label: 'Solo ora' },
  { id: 'always', label: 'Sempre' },
];
export const replyFor = (allowed: boolean, scope: string | undefined): Reply =>
  (allowed ? (scope === 'always' ? 'always' : 'once') : (scope === 'always' ? 'block' : 'no'));
export const busyFor = (replying: { key: string; reply: Reply } | null, key: string): 'allow' | 'deny' | null =>
  (replying?.key !== key ? null : replying.reply === 'once' || replying.reply === 'always' ? 'allow' : 'deny');
export const LOCAL_NETWORK_CAUTION = { title: 'È nella tua rete locale.', text: 'Consentirlo apre al container la tua rete.' } as const;

// The four answers, in the order the drawer shows them, the word of their button and what is said once the server has them.
export const REPLIES: readonly { reply: Reply; label: string; said: string }[] = [
  { reply: 'once', label: 'Consenti per questa analisi', said: 'Host approvati per questa analisi' },
  { reply: 'always', label: 'Consenti sempre per il progetto', said: 'Host approvati per questo progetto' },
  { reply: 'no', label: 'Rifiuta', said: 'Host rifiutati per questa analisi' },
  { reply: 'block', label: 'Blocca sempre', said: 'Host bloccati per questo progetto' },
];

// Whether the group asks for something.
export const waits = (group: HostGroup) => group.requests.length > 0;

// Concurrent analyses of the same project can ask for the same host independently.
export const groupKey = (group: HostGroup) =>
  JSON.stringify([group.tool, group.project, group.analysis, group.requests.map(request => [request.host, request.port])]);

// The hosts that wait for an answer, each once.
export const waitingHosts = (groups: readonly HostGroup[] | undefined): string[] => [...new Set((groups ?? []).flatMap(group =>
  group.requests.map(request => `${request.host}:${request.port}`)))];

// The hosts an answer is for, each once: the server takes hosts, not ports.
export const hostsOf = (group: HostGroup) => [...new Set(group.requests.map(request => request.host))];

export const replyBody = (group: HostGroup, reply: Reply) =>
  ({ hosts: hostsOf(group), reply, ...(group.analysis ? { analysis: group.analysis } : {}) });

export const repliedWords = (reply: Reply, hosts: readonly string[]) =>
  `${REPLIES.find(item => item.reply === reply)!.said}: ${hosts.join(', ')}.`;

// The facts of one request, in words. The user's network is said beside the address (the drawer marks it).
export const requestFacts = (request: HostRequest) => ({
  port: String(request.port),
  address: request.address ?? 'non risolto',
  declared: request.declared_in.length ? request.declared_in.join(', ') : 'nessun file del progetto',
});

// Whether a host of the group resolves inside the user's own network (private, loopback, link-local).
export const reachesNetwork = (group: HostGroup) => group.requests.some(request => request.network);

// What the group asks, in a line, and what its answer is for.
export const askedTitle = (group: HostGroup) =>
  `${group.tool} vuole accedere a ${group.requests.length === 1 ? 'un host' : `${group.requests.length} host`}`;
export const ASKED_WORDS = 'La connessione resta in attesa della risposta, che vale per tutti gli host qui sopra.';
