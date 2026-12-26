import { test } from 'node:test';
import assert from 'node:assert/strict';
import { boxFacts, logWords, machineBoxes, machineFacts, machinePower, machineState, machineWork } from '../app/machine.ts';
import type { Machine, MachineBox } from '../app/server.ts';

const GB = 2 ** 30;
const box = (more: Partial<MachineBox> = {}): MachineBox => ({
  name: 'daodan-0123456789ab', role: 'phase', phase: 'prepare', state: 'running', image: 'python:3.13', since: '2026-12-25T14:29:08+00:00', readable: true,
  cpu: 99.99, memory: 0.2, memory_used: '504KiB / 256MiB', network: '1.2GB / 3MB', disk: '2.5MB / 0B', ...more,
});

test('the machine says how it is and who uses it, and one button does what it is not', () => {
  const power = (machine: Machine) => { const { on, off } = machinePower(machine); return [on, off !== '']; };
  assert.deepEqual([machineState({ state: 'off' }).said, power({ state: 'off', busy: false })], ['Spenta', [true, false]]);
  assert.deepEqual([machineState({ state: 'on' }).line, power({ state: 'on', busy: false })], ['Nessuna analisi la usa', [false, false]]);
  // turned off, it takes with it the analysis in view or any other operation: said, and never held back
  assert.deepEqual([machineState({ state: 'on', busy: true, analysis: true }).line, power({ state: 'on', busy: true, analysis: true })], ['Se la spegni si ferma anche l’analisi in corso', [false, false]]);
  assert.deepEqual(power({ state: 'on', busy: true, analysis: false }), [false, false]);
  assert.deepEqual(power({ state: 'off', busy: true, analysis: true }), [true, true]);
  assert.deepEqual([power({ state: 'starting' }), power({ state: 'unavailable' }), machinePower(null).off !== ''], [[true, true], [true, true], true]);
  assert.deepEqual([machineState({ state: 'off' }, 'start').said, machineState({ state: 'on', busy: true }, 'stop')], ['In accensione', { said: 'In spegnimento', tone: 'info', line: '' }]);
  assert.deepEqual(power({ state: 'no_answer', busy: false }), [false, false]);  // one that does not answer can be turned off
});

test('what the machine uses is said in GB, and only what was read', () => {
  assert.deepEqual(machineFacts({ state: 'on', memory: { total: 2 * GB, used: GB / 2 }, disk: { used: 10 * GB, free: 7 * GB, drive: 'D:' } }), [
    { name: 'Memoria', value: '0,5 di 2 GB' }, { name: 'Disco D:', value: '10 GB occupati dalla macchina, 7 GB liberi' }]);
  assert.deepEqual(machineFacts({ state: 'no_answer', disk: null }), []);
});

test('the containers that run come first, each with what it is for and what it uses', () => {
  const rows = machineBoxes({ state: 'on', containers: [
    box({ name: 'daodan-proxy-0123456789ab', role: 'proxy', phase: null, state: 'exited', readable: false, cpu: undefined, memory_used: undefined }),
    box(), box({ name: 'other', role: 'other', phase: null, state: 'paused' }), box({ phase: 'served-web' })] });
  assert.deepEqual(rows.map(row => [row.title, row.said]), [['Preparazione di strumenti e dipendenze', 'In corso'], ['Passo dell’analisi', 'In corso'],
    ['Filtro della rete', 'Terminato'], ['Container', 'paused']]);
  assert.deepEqual([rows[0].uses, rows[2].uses], [['CPU 100%', 'Memoria 504KiB di 256MiB'], []]);
  assert.deepEqual(boxFacts(rows[0]).map(fact => fact.name), ['Stato', 'CPU', 'Memoria', 'Rete', 'Disco', 'Creato', 'Immagine', 'Container']);
  assert.equal(boxFacts(rows[0])[3].value, '1.2GB ricevuti, 3MB inviati');
});

test('the step under way says what its containers do, whatever tool works in them, and when nothing moves any more', () => {
  const proxy = box({ name: 'daodan-proxy-0123456789ab', role: 'proxy', phase: null, network: '1.2GB / 1.2GB' });
  const built = box({ name: 'daodan-bkd-0123456789ab', role: 'bkd', phase: null, cpu: 3, memory_used: undefined, network: undefined, disk: '0B / 40MB' });
  assert.deepEqual(machineWork({ state: 'on', busy: true, quiet: 59, containers: [proxy, box(), built, box({ name: 'ended', state: 'exited' })] }), { still: false, said: 'Sta lavorando', rows: [
    { name: 'daodan-0123456789ab', title: 'Preparazione di strumenti e dipendenze', facts: ['CPU 100%', 'Memoria 504KiB di 256MiB', 'Scaricati 1.2GB', 'Scritti su disco 0B'] },
    { name: 'daodan-bkd-0123456789ab', title: 'Costruzione delle immagini', facts: ['CPU 3%', 'Scritti su disco 40MB'] }] });
  const how = (quiet: number) => { const work = machineWork({ state: 'on', busy: true, quiet, containers: [box()] }); return [work?.still, work?.said]; };
  assert.deepEqual([0, 60, 200, 3725].map(how), [[false, 'Sta lavorando'], [true, 'Fermo da 1 min'], [true, 'Fermo da 3 min'], [true, 'Fermo da 1 h 2 min']]);
  // no reading says it moved, or stands still, yet: nothing is said, and what each container uses stays
  const first = machineWork({ state: 'on', busy: true, quiet: null, containers: [box()] });
  assert.deepEqual([first?.still, first?.said, first?.rows.length], [false, '', 1]);
  // a count that goes on is a movement the figures do not see, and one that stopped counts from when it did
  const now = Date.parse('2026-12-25T14:40:00Z'), moved = (seconds: number, quiet: number | null = 200) => {
    const work = machineWork({ state: 'on', busy: true, quiet, containers: [box()] }, new Date(now - 1000 * seconds).toISOString(), now);
    return [work?.still, work?.said];
  };
  assert.deepEqual([moved(5), moved(5, null), moved(90), moved(300)], [[false, 'Sta lavorando'], [false, 'Sta lavorando'], [true, 'Fermo da 1 min'], [true, 'Fermo da 3 min']]);
  assert.deepEqual(moved(300, null), [false, '']);
  // nothing to say: no machine here, none read yet, only what passes on the others' traffic, or what an interrupted analysis left
  assert.deepEqual([machineWork(null), machineWork({ state: 'unavailable' }), machineWork({ state: 'on', busy: true, containers: [proxy] }),
    machineWork({ state: 'on', busy: false, quiet: 200, containers: [box()] })], [null, null, null, null]);
});

test('the lines of a container are shown, or why they are not', () => {
  assert.deepEqual(logWords({ state: 'shown', text: 'Resolved 12 packages\n' }), { why: '', text: 'Resolved 12 packages\n' });
  for (const state of ['private', 'withheld', 'gone', 'no_answer'] as const) assert.notEqual(logWords({ state }).why, '');
  assert.deepEqual(logWords({ state: 'shown', text: '\n' }), { why: 'Il container non ha ancora scritto nulla.', text: '' });
});
