import { test } from 'node:test';
import assert from 'node:assert/strict';
import { entryName, flowLine, headOf, levelsTitle, nodeMeta, projectName, stepMeta, thingName } from '../src/names.ts';
import type { FlowStep, FlowSummary, View, ViewNode } from '../src/projection.ts';
import { MORE, plural, relationCounts } from '../src/words.ts';

const WEB: ViewNode = {
  id: 'component:web', name: 'web', kind: 'component', species: 'modulo',
  files: ['web/checkout.tsx'], location: 'internal', status: 'confirmed', group: null,
};
const VIEW: View = {
  grouping: 'modules', levels: ['codice', 'fisico'], files: 1, unassigned: { count: 0 },
  meta: { project_root: 'shop' }, open: [], nodes: [WEB], edges: [],
};
const FLOW: FlowSummary = {
  ref: 'flow:pay', name: 'pay', entry: 'symbol:web/checkout.tsx::pay', entry_kind: 'azione', complete: true, steps: 2,
};

test('one thing is counted in the singular, none and many in the plural', () => {
  assert.deepEqual([0, 1, 8].map(count => plural(count, 'passo', 'passi')), ['0 passi', '1 passo', '8 passi']);
});

test('the row that opens the rest of a list says how many, in the gender and number of what it holds', () => {
  assert.deepEqual([MORE.steps(1), MORE.steps(3)], ['1 altro passo', 'Altri 3 passi']);
  assert.deepEqual([MORE.links(1), MORE.links(2)], ['1 altra relazione', 'Altre 2 relazioni']);
  assert.deepEqual([MORE.evidence(1), MORE.evidence(2)], ['1 altra evidenza', 'Altre 2 evidenze']);
  assert.deepEqual([MORE.files(1), MORE.files(2)], ['1 altro file', 'Altri 2 file']);
});

test('a relation says how many of each kind it counts, and a kind with no word keeps its own', () => {
  assert.equal(relationCounts({ calls: 2, imports: 1, reads: 1, uses: 3 }), '2 chiamate, 1 import, 1 lettura, 3 utilizzi');
  assert.equal(relationCounts({ writes: 1, route: 2 }), '1 scrittura, 2 rotte');
  assert.equal(relationCounts({ altro: 2 }), 'altro: 2');
});

test('the inspector is named by the element, else by the flow, else by the project', () => {
  assert.deepEqual(headOf(VIEW, WEB, FLOW), { title: 'Dettaglio', name: 'web', icon: 'structure' });
  assert.deepEqual(headOf(VIEW, undefined, FLOW), { title: 'Flusso', name: 'pay', icon: 'branch' });
  assert.deepEqual(headOf(VIEW), { title: 'Informazioni sul progetto', name: 'shop', icon: 'info' });
  assert.equal(projectName({ project_name: 'Example Voting App' }), 'Example Voting App');
  assert.equal(headOf({ ...VIEW, meta: {} }).name, 'Progetto');
  assert.equal(levelsTitle(VIEW), 'Codice · Fisico');
  assert.equal(thingName(VIEW, 'component:web'), 'web');
  assert.equal(thingName(VIEW, 'symbol:web/checkout.tsx::pay'), 'pay');
  assert.equal(nodeMeta({ kind: 'external', species: 'gateway', node_type: 'gateway', location: 'external', status: 'incomplete' }), 'gateway · esterno · incompleto');
});

test('a step says its route, its site, where its proof comes from and what weakens it', () => {
  const step: FlowStep = {
    n: 1, parent: null, source: 'a', target: 'b', proof: [],
    relation: { source: 'a', target: 'b', type: 'chiama', origin: 'dedotto', site: 'web/api.ts:4' },
  };
  assert.equal(stepMeta(step), 'web/api.ts:4 · dedotto');
  assert.equal(
    stepMeta({ ...step, relation: { ...step.relation, route: ['http', 'POST', '/payments'], confidence: 'observed', conflict: true } }),
    'POST /payments · web/api.ts:4 · dedotto · osservata in esecuzione · destinazioni in conflitto',
  );
});

test('an entry the interface has no word for keeps its own', () => {
  assert.equal(entryName('azione'), "azione dell'utente");
  assert.equal(entryName('altro ingresso'), 'altro ingresso');
});

test('persone UI nodes use their Italian labels, icons, and flow list pluralization', () => {
  const appNode: ViewNode = {
    id: 'applicazione:shop-web', name: 'Shop Web', kind: 'applicazione', species: 'applicazione',
    files: [], location: 'internal', status: 'inferred', group: null, surface: 'web',
  };
  const screenNode: ViewNode = {
    id: 'schermata:shop-web/checkout', name: 'checkout', kind: 'schermata', species: 'schermata',
    files: [], location: 'internal', status: 'confirmed', group: 'applicazione:shop-web',
  };
  const deviceNode: ViewNode = {
    id: 'dispositivo:browser', name: 'Browser', kind: 'dispositivo', species: 'dispositivo',
    files: [], location: 'external', status: 'inferred', group: null,
  };
  assert.deepEqual(headOf(VIEW, appNode), { title: 'Dettaglio', name: 'Shop Web', icon: 'structure' });
  assert.deepEqual(headOf(VIEW, screenNode), { title: 'Dettaglio', name: 'checkout', icon: 'layout' });
  assert.deepEqual(headOf(VIEW, deviceNode), { title: 'Dettaglio', name: 'Browser', icon: 'device' });
  assert.deepEqual([MORE.flows(1), MORE.flows(3)], ['1 altro flusso', 'Altri 3 flussi']);
  assert.equal(relationCounts({ on: 1, triggers: 2 }), '1 esecuzione su, 2 attivazioni');
});

test('a flow\'s line says where it starts, then what it lacks and where its profiles differ', () => {
  assert.equal(flowLine({ entry_kind: 'user_action', complete: true }), entryName('user_action'));
  assert.equal(flowLine({ entry_kind: 'user_action', complete: false, divergences: 2 }), `${entryName('user_action')} · incompleto · 2 divergenze`);
});
