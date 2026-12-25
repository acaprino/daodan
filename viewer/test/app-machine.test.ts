import { test } from 'node:test';
import assert from 'node:assert/strict';
import { boxFacts, logWords, machineBoxes, machineFacts, machinePower, machineState } from '../app/machine.ts';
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

test('the lines of a container are shown, or why they are not', () => {
  assert.deepEqual(logWords({ state: 'shown', text: 'Resolved 12 packages\n' }), { why: '', text: 'Resolved 12 packages\n' });
  for (const state of ['private', 'withheld', 'gone', 'no_answer'] as const) assert.notEqual(logWords({ state }).why, '');
  assert.deepEqual(logWords({ state: 'shown', text: '\n' }), { why: 'Il container non ha ancora scritto nulla.', text: '' });
});
