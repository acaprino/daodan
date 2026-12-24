import { test } from 'node:test';
import assert from 'node:assert/strict';
import { manyLines } from '../app/hidden.ts';
import { LEAST_PASSWORD, passwordErrors } from '../app/password.ts';
import { asksFirst, isShut, VAULT, vaultNote } from '../app/vault.ts';
import type { Vault } from '../app/server.ts';

const vault = (state: Vault['state'], plain = false): Vault => ({ state, cause: null, path: '/home/ada/.cache/daodan/secrets.daodan-vault', plain });

test('a closed vault that holds something asks for its password; one nobody made waits until it is needed', () => {
  assert.deepEqual((['locked', 'unreadable', 'none', 'open'] as const).map(state => asksFirst(vault(state))), [true, true, false, false]);
  assert.deepEqual([asksFirst(vault('none', true)), asksFirst(vault('open', true))], [true, false]);  // values given before there was a vault
  assert.deepEqual((['locked', 'unreadable', 'none', 'open'] as const).map(state => isShut(vault(state))), [true, true, true, false]);
  assert.deepEqual([asksFirst(undefined), isShut(undefined)], [false, false]);
});

test('a new password has its least length and is written twice, one that opens is sent as it is', () => {
  assert.deepEqual(passwordErrors('new', '1234567', '1234567'), { password: `Servono almeno ${LEAST_PASSWORD} caratteri.` });
  assert.deepEqual(passwordErrors('new', '😀😀😀😀', '😀😀😀😀'), { password: `Servono almeno ${LEAST_PASSWORD} caratteri.` });  // four, as the server counts them
  assert.deepEqual(passwordErrors('new', '12345678', '1234567'), { again: 'Le due password non sono uguali.' });
  assert.deepEqual(passwordErrors('new', '12345678', '12345678'), {});
  assert.deepEqual([passwordErrors('current', '', ''), passwordErrors('current', 'breve', '')], [{ password: 'Scrivi la password.' }, {}]);
});

test('the list of the commands says when the vault keeps from the starts what the person gave', () => {
  assert.deepEqual([vaultNote(undefined), vaultNote(vault('open')), vaultNote(vault('none'))], [null, null, null]);
  assert.equal(vaultNote(vault('locked'))?.title, 'La cassaforte è chiusa.');
  assert.equal(vaultNote(vault('unreadable'))?.title, VAULT.unreadable.title + '.');
});

test('a pasted value that goes on after a line break is of several lines; a break at its end comes with a copied line', () => {
  assert.deepEqual(['a\nb', 'a\r\nb', '\na', 'a\n b', '-----BEGIN-----\nAAAA\n-----END-----\n'].map(manyLines), [true, true, true, true, true]);
  assert.deepEqual(['a', 'a\n', 'a\r\n', 'a\n\n', ' a b ', ''].map(manyLines), [false, false, false, false, false, false]);
});
