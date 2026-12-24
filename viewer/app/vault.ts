// The vault: the one encrypted file of the values and the files the person gives to the starts (`daodan/core/vault.py`). Here is when
// its window opens by itself, what it says in each state and what is wrong in its form. It draws nothing.
import type { Vault } from './server.ts';

export const LEAST_PASSWORD = 8;  // the server's (`vault.LEAST_PASSWORD`), which checks it again
// Where a value or a file the person gives goes.
export const VAULTED = 'Va nella cassaforte, cifrato su questo PC: non entra nel file .daodan.';

// Whether what the person gives has nowhere to go: the vault is still to be opened, or made.
export const isShut = (vault: Vault | undefined) => vault !== undefined && vault.state !== 'open';
// Whether the page asks about it as it opens: it holds what the person gave, or some of it is still in the clear.
export const asksFirst = (vault: Vault | undefined) =>
  vault !== undefined && (vault.state === 'locked' || vault.state === 'unreadable' || vault.state === 'none' && vault.plain);

// What the window shows: a state of the vault, or the question before it is set aside for an empty one.
export type VaultView = Vault['state'] | 'restart';
type Words = { title: string; description: string; action?: string };
export const VAULT: Readonly<Record<VaultView, Words>> = {
  locked: { title: 'Apri la cassaforte', action: 'Apri',
    description: 'Contiene i valori e i file che hai dato agli avvii. Daodan non conserva la password: la chiede a ogni apertura.' },
  none: { title: 'Scegli la password della cassaforte', action: 'Crea la cassaforte',
    description: 'I valori e i file che dai agli avvii stanno in un solo file, cifrato con questa password. Se la perdi nessuno può recuperarli: dovrai darli di nuovo.' },
  open: { title: 'La cassaforte è aperta',
    description: 'Contiene i valori e i file che hai dato agli avvii. Si richiude quando chiudi Daodan.' },
  unreadable: { title: 'La cassaforte non si legge',
    description: 'Daodan non riesce a leggere il suo file, che può essere rovinato o di una versione più recente. Rimetti al suo posto una copia buona, o ricomincia da una vuota.' },
  restart: { title: 'Ricominciare da una cassaforte vuota?', action: 'Ricomincia da vuota',
    description: 'Dovrai dare di nuovo i valori e i file. Quella di adesso non si cancella: resta nella stessa cartella, con il nome che finisce in .old. Se ritrovi la password, rimettila al suo posto e si apre ancora.' },
};
// How the same values reach another computer: the window there says where its own file goes.
export const ELSEWHERE: Partial<Record<VaultView, string>> = {
  open: 'Per avere gli stessi valori su un altro PC copia lì questo file, dove dice questa finestra su quel PC, e usa la stessa password.',
  none: 'Se hai già una cassaforte su un altro PC, copia il suo file in questa posizione: Daodan ti chiederà la sua password.',
};

export type VaultErrors = { password?: string; again?: string };
// What is wrong in the form when it is sent. A new password is written twice: a slip of the hand would lose what it protects.
export function vaultErrors(view: VaultView, password: string, again: string): VaultErrors {
  if (view === 'locked') return password ? {} : { password: 'Scrivi la password.' };
  if ([...password.normalize('NFC')].length < LEAST_PASSWORD) return { password: `Servono almeno ${LEAST_PASSWORD} caratteri.` };  // counted as the server does
  return password === again ? {} : { again: 'Le due password non sono uguali.' };
}

// What the list of the commands says while the vault is shut on what it holds.
export const vaultNote = (vault: Vault | undefined): { title: string; text: string; action: string } | null =>
  vault?.state === 'locked' ? { title: 'La cassaforte è chiusa.', text: 'Gli avvii non hanno i valori e i file che hai già dato finché non la apri.', action: 'Apri la cassaforte' }
  : vault?.state === 'unreadable' ? { title: 'La cassaforte non si legge.', text: 'Gli avvii non hanno i valori e i file che hai già dato.', action: 'Vedi che cosa fare' }
  : null;
