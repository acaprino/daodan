import { test } from 'node:test';
import assert from 'node:assert/strict';
import { COLORS } from '@acaprino/sigrid';
import { colorOf, familyOf, natureLegend, natureOf } from '../src/kinds.ts';
import { keyLineOf, legendOf, lookOf } from '../src/lines.ts';

test('a thing wears its first nature, and a group of things of several natures wears none', () => {
  assert.equal(natureOf({ species: 'servizio o API', natures: ['logico', 'fisico'] }), 'logico');
  assert.equal(natureOf({ species: 'gruppo', natures: ['codice'] }), 'codice');
  assert.equal(natureOf({ species: 'gruppo', natures: ['dati', 'codice'] }), undefined);
  assert.equal(natureOf({ species: 'modulo' }), undefined);  // a view without natures colours nothing
  assert.equal(natureOf({ natures: ['altro', 'dati'] }), 'dati');  // a nature the page does not know is skipped
  assert.deepEqual(colorOf({ natures: ['codice'] }), { color: COLORS[11] });
  assert.deepEqual(colorOf({ species: 'gruppo', natures: ['persone', 'fisico'] }), {});
});

test('a relation line wears its family only when every kind it counts is of that family', () => {
  assert.equal(familyOf({ families: ['Flusso'] }), 'Flusso');
  assert.equal(familyOf({ families: ['Comunicazione', 'Flusso'] }), undefined);
  assert.equal(familyOf({ families: [] }), undefined);
  assert.equal(familyOf({}), undefined);
  assert.equal(familyOf({ families: ['Altro'] }), undefined);
  const relation = { families: ['Dipendenza'] };
  assert.equal(keyLineOf(relation), 'Dipendenza');
  // a line that warns, one seen at run time and one of the followed flow keep the look of their kind
  assert.equal(keyLineOf({ ...relation, status: 'uncertain' }), 'uncertain');
  assert.equal(keyLineOf({ ...relation, status: 'observed' }), 'observed');
  assert.equal(keyLineOf(relation, true), 'flow');
  assert.equal(keyLineOf({ ...relation, conflict: true }, true), 'uncertainFlow');
  assert.deepEqual(lookOf('Dipendenza'), { style: 'solid', tone: 'default', color: COLORS[3] });
  assert.deepEqual(lookOf('uncertain'), { style: 'dashed', tone: 'warning' });
});

test('the key names each nature in view with its icon and colour, then each family before the other lines', () => {
  const things = [{ natures: ['codice'] }, { natures: ['logico', 'fisico'] }, { species: 'gruppo', natures: ['dati', 'codice'] }, { natures: ['codice'] }];
  assert.deepEqual(natureLegend(things), [
    { label: 'Logico', thing: true, color: COLORS[13], icon: 'service', count: 1 },
    { label: 'Codice', thing: true, color: COLORS[11], icon: 'code', count: 2 },
  ]);
  assert.deepEqual(legendOf(['relation', 'Flusso', 'uncertain', 'Dipendenza', 'Flusso']).map(entry => [entry.label, entry.count, entry.color]), [
    ['Dipendenza', 1, COLORS[3]], ['Flusso', 2, COLORS[17]], ['Altre relazioni', 1, undefined], ['Prova insufficiente', 1, undefined],
  ]);
  assert.deepEqual(legendOf(['relation', 'flow']).map(entry => entry.label), ['Relazioni', 'Flusso seguito']);
});
