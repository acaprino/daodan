// The hosts a tool of the project asked to reach outside the registries, a group for each tool, and the downloads a run waits to start
// for, as the state has them: what the page sends with the person's answer and what it says of it. It draws nothing.
import type { Download, HostGroup, HostRequest } from './server.ts';

export type Reply = 'always' | 'once' | 'no' | 'block';

// The four answers, in the order the drawer shows them, the word of their button and what is said once the server has them, of hosts and
// of downloads.
export const REPLIES: readonly { reply: Reply; label: string; said: string; downloads: string }[] = [
  { reply: 'once', label: 'Consenti per questa analisi', said: 'Host approvati per questa analisi', downloads: 'Download approvati per questa analisi' },
  { reply: 'always', label: 'Consenti sempre per il progetto', said: 'Host approvati per questo progetto', downloads: 'Download approvati per questo progetto' },
  { reply: 'no', label: 'Rifiuta', said: 'Host rifiutati per questa analisi', downloads: 'Download rifiutati per questa analisi' },
  { reply: 'block', label: 'Blocca sempre', said: 'Host bloccati per questo progetto', downloads: 'Download bloccati per questo progetto' },
];

// How the project file names a lasting answer about a download, which no host is named.
const DOWNLOAD = 'download:';
// What a lasting answer of the project file is about, in words: the host, or the download.
export const answeredName = (host: string) => (host.startsWith(DOWNLOAD) ? `Download: ${host.slice(DOWNLOAD.length)}` : host);

// Whether the group asks for something.
export const waits = (group: HostGroup) => group.requests.length > 0 || weighs(group);
// Whether the group asks for the consent to downloads, not for hosts.
export const weighs = (group: HostGroup) => (group.downloads ?? []).length > 0;

// A group is the same while its tool, its project, its hosts and its downloads are: one that grows is asked about again.
export const groupKey = (group: HostGroup) =>
  JSON.stringify([group.tool, group.project, group.requests.map(request => [request.host, request.port]), downloadsOf(group)]);

// The hosts and the downloads that wait for an answer, each once.
export const waitingHosts = (groups: readonly HostGroup[] | undefined): string[] => [...new Set((groups ?? []).flatMap(group =>
  [...group.requests.map(request => `${request.host}:${request.port}`), ...downloadsOf(group).map(name => answeredName(DOWNLOAD + name))]))];

// The hosts an answer is for, each once: the server takes hosts, not ports.
export const hostsOf = (group: HostGroup) => [...new Set(group.requests.map(request => request.host))];

export const downloadsOf = (group: HostGroup) => (group.downloads ?? []).map(item => item.download);

export const replyBody = (group: HostGroup, reply: Reply) => (weighs(group) ? { downloads: downloadsOf(group), reply } : { hosts: hostsOf(group), reply });

export const repliedWords = (reply: Reply, group: HostGroup) => {
  const words = REPLIES.find(item => item.reply === reply)!;
  return weighs(group) ? `${words.downloads}: ${downloadsOf(group).join(', ')}.` : `${words.said}: ${hostsOf(group).join(', ')}.`;
};

// The facts of one request, in words. The user's network is said beside the address (the drawer marks it).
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

// What the group asks, in a line, and what its answer is for.
export function askedTitle(group: HostGroup): string {
  const many = weighs(group) ? downloadsOf(group).length : group.requests.length;
  return weighs(group) ? `${group.tool} vuole scaricare ${many === 1 ? 'un pacchetto pesante' : `${many} pacchetti pesanti`}`
    : `${group.tool} vuole accedere a ${many === 1 ? 'un host' : `${many} host`}`;
}
export const askedWords = (group: HostGroup) => (weighs(group)
  ? 'Lo scarica prima di partire, da archivi già aperti. La risposta vale per tutti i download qui sopra.'
  : 'La connessione resta in attesa della risposta, che vale per tutti gli host qui sopra.');
