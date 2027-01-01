// Daodan's Linux machine in words: how it is, what the person can do with it now, and its containers with what each uses.
import type { BadgeTone } from '@acaprino/sigrid/primitives';
import { gigabytes } from './notices.ts';
import type { Machine, MachineBox, MachineLog } from './server.ts';

const STATE: Record<Machine['state'], { said: string; tone: BadgeTone | undefined }> = {
  on: { said: 'Accesa', tone: 'success' }, off: { said: 'Spenta', tone: undefined }, starting: { said: 'In accensione', tone: 'info' },
  stopping: { said: 'In spegnimento', tone: 'info' }, no_answer: { said: 'Non risponde', tone: 'warning' }, unavailable: { said: 'Non disponibile', tone: 'warning' },
};
// Its state in a word, and in a line who uses it. What the person has just asked of it (`turning`) is said before the machine is read again.
export function machineState(machine: Machine, turning: '' | 'start' | 'stop' = ''): { said: string; tone: BadgeTone | undefined; line: string } {
  const { busy, analysis } = machine, state = turning === 'start' ? 'starting' : turning === 'stop' ? 'stopping' : machine.state;
  return { ...STATE[state], line: state === 'on' || state === 'no_answer'
    ? analysis ? 'Se la spegni si ferma anche l’analisi in corso' : busy ? 'La usa un’altra operazione di Daodan: se la spegni si interrompe' : 'Nessuna analisi la usa'
    : state === 'off' ? 'Si accende da sola quando un’analisi ne ha bisogno' : '' };
}

// The one thing to do with it now, and why it cannot be done (`off`). Turning it off is never held back: what works in it ends with it.
export function machinePower(machine: Machine | null): { on: boolean; off: string } {
  const state = machine?.state, on = state === undefined || state === 'off' || state === 'starting' || state === 'unavailable';
  return { on, off: !machine ? 'Lettura dello stato della macchina…'
    : state === 'unavailable' ? 'Su questo sistema la macchina non si accende a mano.'
    : state === 'starting' || state === 'stopping' ? 'Aspetta che finisca.'
    : machine.busy && on ? 'Un’analisi la sta accendendo.' : '' };
}

export function machineFacts({ memory, disk }: Machine): { name: string; value: string }[] {
  return [
    ...(memory ? [{ name: 'Memoria', value: `${gigabytes(memory.used)} di ${gigabytes(memory.total)} GB` }] : []),
    ...(disk ? [{ name: `Disco ${disk.drive}`, value: `${gigabytes(disk.used)} GB occupati dalla macchina, ${gigabytes(disk.free)} GB liberi` }] : []),
  ];
}

// What a container is for: its phase, for one that runs a step (`role` «phase»), else its part in the run (`container.RUN_NAME`).
const PHASE: Record<string, string> = {
  prepare: 'Preparazione di strumenti e dipendenze', execute: 'Esecuzione dell’analisi', 'node-restore': 'Installazione delle dipendenze Node',
  'node-generate': 'Script di installazione delle dipendenze', steps: 'Passi della CI', generate: 'Generazione del codice',
};
const ROLE: Record<string, string> = {
  phase: 'Passo dell’analisi', proxy: 'Filtro della rete', pod: 'Rete dei servizi', dotenv: 'Lettura dei file .env', bkd: 'Costruzione delle immagini',
  bctl: 'Costruzione delle immagini', svc: 'Servizio del progetto',
};
const RUNS: Record<string, string> = { running: 'In corso', exited: 'Terminato', created: 'In avvio', dead: 'Terminato' };
export type BoxRow = MachineBox & { title: string; said: string; running: boolean; uses: string[] };
const percent = (value: number) => `${value.toLocaleString('it-IT', { maximumFractionDigits: 1 })}%`;
const pair = (value: string | null | undefined, first: string, second: string) => {
  const [one, two] = (value ?? '').split(' / ');
  return one && two ? `${one} ${first}, ${two} ${second}` : '';
};
// The containers, those that run first.
export function machineBoxes(machine: Machine): BoxRow[] {
  return (machine.containers ?? []).map((box): BoxRow => ({
    ...box, title: (box.phase && PHASE[box.phase]) || ROLE[box.role] || 'Container', said: RUNS[box.state] ?? box.state, running: box.state === 'running',
    uses: [typeof box.cpu === 'number' && `CPU ${percent(box.cpu)}`, box.memory_used && `Memoria ${box.memory_used.replace(' / ', ' di ')}`]
      .filter(text => typeof text === 'string' && text !== '') as string[],
  })).sort((one, other) => Number(other.running) - Number(one.running));
}
// All that is known of one, for its details. The CPU is counted as the engine does: 100% is a whole core.
export const boxFacts = (box: BoxRow): { name: string; value: string; code?: boolean }[] => [
  { name: 'Stato', value: box.said },
  { name: 'CPU', value: typeof box.cpu === 'number' ? `${percent(box.cpu)} (100% è un core intero)` : '' },
  { name: 'Memoria', value: box.memory_used?.replace(' / ', ' di ') ?? '' },
  { name: 'Rete', value: pair(box.network, 'ricevuti', 'inviati') },
  { name: 'Disco', value: pair(box.disk, 'letti', 'scritti') },
  { name: 'Creato', value: box.since ? new Date(box.since).toLocaleString('it-IT') : '' },
  { name: 'Immagine', value: box.image, code: true },
  { name: 'Container', value: box.name, code: true },
].filter(fact => fact.value !== '');

// What the containers that run do now, for the step under way: the figures of the container itself, the same whatever tool works in it.
// `said`: that they work, or for how long they are `still`, once nothing has moved for a minute: the least that is known of a step whose
// tool counts nothing. A count that `moved` is a movement too: tests that only wait use nothing and go on. Empty where neither is known,
// as in the first minute of a container that was not seen to move. The filter of the network and the services' network only pass on what
// the others do, and the containers that run while no operation holds the machine (`busy`) were left by one that was interrupted: no step
// works in them.
const PASSES_ON: readonly string[] = ['proxy', 'pod'];
const STILL = 60;
const lasted = (seconds: number) => (seconds < 3600 ? `${Math.floor(seconds / 60)} min` : `${Math.floor(seconds / 3600)} h ${Math.floor(seconds % 3600 / 60)} min`);
export type Work = { rows: { name: string; title: string; facts: string[] }[]; still: boolean; said: string };
export function machineWork(machine: Machine | null, moved?: string, now = Date.now()): Work | null {
  if (machine?.state !== 'on' || !machine.busy) return null;
  const rows = machineBoxes(machine).filter(box => box.running && !PASSES_ON.includes(box.role)).map(box => {
    const [received] = (box.network ?? '').split(' / '), written = (box.disk ?? '').split(' / ')[1];
    return { name: box.name, title: box.title, facts: [...box.uses, received && `Scaricati ${received}`, written && `Scritti su disco ${written}`].filter(Boolean) as string[] };
  });
  const quiet = machine.quiet ?? null, last = Math.min(quiet ?? Infinity, moved ? (now - Date.parse(moved)) / 1000 : Infinity);
  const still = quiet !== null && last >= STILL;
  return rows.length ? { rows, still, said: still ? `Fermo da ${lasted(last)}` : last < STILL ? 'Sta lavorando' : '' } : null;
}

// Why a container's lines are not shown; empty when they are.
const HIDDEN: Record<Exclude<MachineLog['state'], 'shown'>, string> = {
  private: 'Queste righe possono contenere valori privati: Daodan non le mostra mentre il container lavora.',
  withheld: 'Il controllo dei segreti non è riuscito su queste righe: Daodan non le mostra.',
  gone: 'Il container non c’è più, o l’analisi che l’ha creato è finita.',
  no_answer: 'La macchina non ha risposto. Daodan ci riprova da solo.',
};
export function logWords(log: MachineLog): { why: string; text: string } {
  if (log.state !== 'shown') return { why: HIDDEN[log.state], text: '' };
  return log.text?.trim() ? { why: '', text: log.text } : { why: 'Il container non ha ancora scritto nulla.', text: '' };
}
