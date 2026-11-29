// The hosts a tool of the project asked to reach outside the registries, a group for each tool, and the downloads a run waits to start
// for, as the state has them: which group the page asks about, what it sends with the person's answer and what it says of it. It draws
// nothing.
import type { Download, HostGroup, HostRequest } from './server.ts';

export type Reply = 'always' | 'once' | 'no' | 'block';

// The four answers, in the order the window shows them, the word of their button and what is said once the server has them, of hosts and
// of downloads.
export const REPLIES: readonly { reply: Reply; label: string; said: string; downloads: string }[] = [
  { reply: 'no', label: 'No', said: 'Host rifiutati per questa analisi', downloads: 'Download rifiutati per questa analisi' },
  { reply: 'block', label: 'Blocca sempre', said: 'Host bloccati per questo progetto', downloads: 'Download bloccati per questo progetto' },
  { reply: 'always', label: 'Sempre per questo progetto', said: 'Host approvati per questo progetto', downloads: 'Download approvati per questo progetto' },
  { reply: 'once', label: 'Solo per questa analisi', said: 'Host approvati per questa analisi', downloads: 'Download approvati per questa analisi' },
];

// How the project file names a lasting answer about a download, which no host is named.
const DOWNLOAD = 'download:';
// What a lasting answer of the project file is about, in words: the host, or the download.
export const answeredName = (host: string) => (host.startsWith(DOWNLOAD) ? `Download: ${host.slice(DOWNLOAD.length)}` : host);

const waits = (group: HostGroup) => group.requests.length > 0 || weighs(group);
// Whether the group asks for the consent to downloads, not for hosts.
export const weighs = (group: HostGroup) => (group.downloads ?? []).length > 0;

// A group is the same while its tool, its project, its hosts and its downloads are: one that grows is asked about again.
export const groupKey = (group: HostGroup) =>
  JSON.stringify([group.tool, group.project, group.requests.map(request => [request.host, request.port]), downloadsOf(group)]);

// The group the window asks about: the first one the person did not put aside (`hidden`, by `groupKey`), or none.
export const pendingGroup = (groups: readonly HostGroup[] | undefined, hidden: readonly string[]): HostGroup | null =>
  (groups ?? []).find(group => waits(group) && !hidden.includes(groupKey(group))) ?? null;

// Whether a group waits that the person put aside: the palette offers to answer it.
export const putAside = (groups: readonly HostGroup[] | undefined, hidden: readonly string[]) =>
  (groups ?? []).some(group => waits(group) && hidden.includes(groupKey(group)));

// The hosts an answer is for, each once: the server takes hosts, not ports.
export const hostsOf = (group: HostGroup) => [...new Set(group.requests.map(request => request.host))];

export const downloadsOf = (group: HostGroup) => (group.downloads ?? []).map(item => item.download);

export const replyBody = (group: HostGroup, reply: Reply) => (weighs(group) ? { downloads: downloadsOf(group), reply } : { hosts: hostsOf(group), reply });

export const repliedWords = (reply: Reply, group: HostGroup) => {
  const words = REPLIES.find(item => item.reply === reply)!;
  return weighs(group) ? `${words.downloads}: ${downloadsOf(group).join(', ')}.` : `${words.said}: ${hostsOf(group).join(', ')}.`;
};

// The facts of one request, in words. The user's network is said beside the address (the window marks it).
export const requestFacts = (request: HostRequest) => ({
  port: String(request.port),
  address: request.address ?? 'non risolto',
  declared: request.declared_in.length ? request.declared_in.join(', ') : 'nessun file del progetto',
});

// The facts of one download, in words.
export const downloadFacts = (item: Download) => ({
  weight: `circa ${item.megabytes} MB`, items: item.items.join(', '),
  declared: item.declared_in.length ? item.declared_in.join(', ') : 'nessun file del progetto',
});

// Whether a host of the group resolves inside the user's own network (private, loopback, link-local).
export const reachesNetwork = (group: HostGroup) => group.requests.some(request => request.network);

export const titleOf = (group: HostGroup) => `${weighs(group) ? 'Download' : 'Rete'} per ${group.tool}`;
export const askedWords = (group: HostGroup) => (weighs(group)
  ? 'Lo strumento scarica questi pacchetti prima di partire, da archivi già aperti. La risposta vale per tutti i download del gruppo.'
  : 'Lo strumento chiede di raggiungere questi host, fuori dai registri. La risposta vale per tutti gli host del gruppo.');
