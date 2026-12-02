import { test } from 'node:test';
import assert from 'node:assert/strict';
import { MAP_DEFAULTS, MAP_STORAGE, readMapKept, writeMapKept } from '../src/kept.ts';
import type { StorageLike } from '../src/kept.ts';
import { viewUrl } from '../src/model.ts';
import {
  absentLabel, isViaEdge, litLabel, natureMenuLabel, natureParams, NATURES,
  normalizeNatureMode, normalizeNatures, toggleNature, viaLabel,
} from '../src/natures.ts';

function memoryStorage(initial: Record<string, string> = {}): StorageLike & { data: Record<string, string> } {
  const data = { ...initial };
  return {
    data,
    getItem: key => (key in data ? data[key] : null),
    setItem: (key, value) => { data[key] = value; },
  };
}

test('normalizeNatures keeps canonical order, drops duplicates and unknown values', () => {
  assert.deepEqual(NATURES, ['persone', 'logico', 'dati', 'codice', 'fisico']);
  assert.deepEqual(normalizeNatures(['fisico', 'dati', 'fisico', 'altro', 42]), ['dati', 'fisico']);
  assert.deepEqual(normalizeNatures('dati'), []);
  assert.equal(normalizeNatureMode('hide'), 'hide');
  assert.equal(normalizeNatureMode('highlight'), 'highlight');
  assert.equal(normalizeNatureMode('other'), 'highlight');
});

test('toggleNature adds and removes while preserving canonical order', () => {
  let active = toggleNature([], 'codice');
  assert.deepEqual(active, ['codice']);
  active = toggleNature(active, 'persone');
  assert.deepEqual(active, ['persone', 'codice']);
  active = toggleNature(active, 'codice');
  assert.deepEqual(active, ['persone']);
});

test('natureParams omits params when empty and encodes JSON list plus mode when active', () => {
  assert.deepEqual(natureParams([], 'highlight'), {});
  assert.deepEqual(natureParams([], 'hide'), {});
  assert.deepEqual(natureParams(['fisico', 'dati'], 'hide'), { natures: '["dati","fisico"]', mode: 'hide' });
  assert.equal(viewUrl('r1', [], [], 'hide'), './api/view?run=r1');
  assert.equal(
    viewUrl('r1', ['component:web'], ['dati'], 'hide'),
    './api/view?run=r1&open=%5B%22component%3Aweb%22%5D&natures=%5B%22dati%22%5D&mode=hide',
  );
});

test('labels format menu count, lit closed groups, absent natures and contracted via edges', () => {
  assert.equal(natureMenuLabel([]), 'Nature');
  assert.equal(natureMenuLabel(['dati', 'codice']), 'Nature (2)');
  assert.equal(litLabel(3, ['dati']), '3 di natura dati');
  assert.equal(litLabel(2, ['dati', 'codice']), '2 di natura dati, codice');
  assert.equal(litLabel(0, ['dati']), null);
  assert.equal(litLabel(3, []), null);
  assert.equal(absentLabel(['persone']), 'Nessun nodo di natura persone');
  assert.equal(absentLabel(['persone', 'dati']), 'Nessun nodo di natura persone, dati');
  assert.equal(absentLabel([]), null);
  assert.equal(viaLabel(['component:web']), 'attraverso 1');
  assert.equal(viaLabel(['component:web', 'component:server']), 'attraverso 2');
  assert.equal(viaLabel([]), null);
  assert.equal(isViaEdge({ through: ['a'] }), true);
  assert.equal(isViaEdge({ through: [] }), false);
  assert.equal(isViaEdge({}), false);
});

test('readMapKept and writeMapKept persist validated nature and compact choices and survive broken storage', () => {
  const store = memoryStorage();
  assert.deepEqual(readMapKept(() => store), MAP_DEFAULTS);
  writeMapKept({ natures: ['fisico', 'dati'], natureMode: 'hide', compact: true }, () => store);
  assert.deepEqual(JSON.parse(store.data[MAP_STORAGE]), { natures: ['dati', 'fisico'], natureMode: 'hide', compact: true });
  assert.deepEqual(readMapKept(() => store), { natures: ['dati', 'fisico'], natureMode: 'hide', compact: true });
  const badCompact = memoryStorage({ [MAP_STORAGE]: JSON.stringify({ natures: ['dati'], natureMode: 'highlight', compact: 'yes' }) });
  assert.equal(readMapKept(() => badCompact).compact, false);

  const corrupt = memoryStorage({ [MAP_STORAGE]: '{broken' });
  assert.deepEqual(readMapKept(() => corrupt), MAP_DEFAULTS);
  const throwing = (): StorageLike => { throw new Error('blocked'); };
  assert.deepEqual(readMapKept(throwing), MAP_DEFAULTS);
  assert.doesNotThrow(() => writeMapKept({ natures: ['dati'], natureMode: 'highlight', compact: false }, throwing));
});
