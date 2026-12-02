import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { NODE_TYPES } from '../src/envelope.ts';
import { BY_SPECIES, FLOW_ICON, iconFor, NO_ICON } from '../src/icons.ts';
import { TYPE_LABEL } from '../src/words.ts';

const UNKNOWN = { type: 'nothing the model names' };

function pythonSpecies(): string[] {
  const text = readFileSync(new URL('../../daodan/core/node_model.py', import.meta.url), 'utf8');
  const match = text.match(/SPECIES\s*=\s*\(([\s\S]*?)\)/);
  assert.ok(match, 'SPECIES tuple found in daodan/core/node_model.py');
  return [...match[1].matchAll(/"([^"]+)"/g)].map(item => item[1]);
}

test('every species of node_model.SPECIES has an entry in BY_SPECIES', () => {
  const species = pythonSpecies();
  assert.equal(species.length, 24);
  assert.deepEqual(Object.keys(BY_SPECIES).sort(), [...species].sort());
});

test('what Sigrid has a name for has its icon, by species', () => {
  const byNodeType = Object.fromEntries(NODE_TYPES.map(nodeType => [nodeType, iconFor({ ...UNKNOWN, nodeType })]));
  assert.deepEqual(byNodeType, {
    attore: 'account', schermata: 'layout', 'funzionalità': NO_ICON, 'servizio o API': 'service', gateway: 'gateway', database: 'data',
    coda: 'listOrdered', autenticazione: 'key', dispositivo: 'device', altro: NO_ICON,
  });
  assert.deepEqual([
    iconFor({ species: 'modulo', type: 'component' }),
    iconFor({ species: 'cartella', type: 'directory' }),
    iconFor({ species: 'file', type: 'file' }),
    iconFor({ species: 'simbolo', type: 'symbol' }),
    iconFor({ species: 'tecnologia', type: 'technology' }),
    iconFor({ species: 'gruppo', type: 'more' }),
    iconFor({ species: 'servizio o API', type: 'external' }),
    iconFor({ species: 'funzionalità', type: 'component' }),
    iconFor({ type: 'build' }),
    FLOW_ICON,
  ], ['structure', 'folder', 'file', 'code', 'package', 'layers', 'service', NO_ICON, 'package', 'branch']);
});

test('no kind borrows the icon of another thing: without a name of its own it has the empty slot', () => {
  const borrowed = ['settings', 'profile', 'moveRight', 'tag', 'link', 'archive', 'importExport', 'now', 'more'];
  const icons = [
    ...pythonSpecies().map(species => iconFor({ ...UNKNOWN, species })),
    ...NODE_TYPES.map(nodeType => iconFor({ ...UNKNOWN, nodeType })),
    ...Object.keys(TYPE_LABEL).map(type => iconFor({ type })),
    FLOW_ICON,
  ];
  for (const icon of icons) assert.ok(!borrowed.includes(icon), icon);
  assert.equal(iconFor(UNKNOWN), NO_ICON);
});

test('species comes before node type and entity type; filesystem and altro keep the entity icon', () => {
  assert.equal(iconFor({ species: 'database', type: 'external' }), iconFor({ species: 'database', type: 'file' }));
  assert.equal(iconFor({ species: 'servizio o API', type: 'external' }), 'service');
  assert.equal(iconFor({ species: 'altro', type: 'file' }), iconFor({ type: 'file' }));
  assert.equal(iconFor({ species: 'filesystem', type: 'file' }), iconFor({ type: 'file' }));
  assert.equal(iconFor({ species: 'filesystem', type: 'filesystem' }), 'folder');
  assert.equal(iconFor({ nodeType: 'database', type: 'external' }), iconFor({ nodeType: 'database', type: 'file' }));
  assert.notEqual(iconFor({ nodeType: 'database', type: 'external' }), iconFor({ type: 'external' }));
  assert.equal(iconFor({ nodeType: 'altro', type: 'file' }), iconFor({ type: 'file' }));
  assert.equal(iconFor({ nodeType: 'not in the list', type: 'file' }), iconFor({ type: 'file' }));
});
