# Integratore: unisce i rami approvati e pubblica il ramo della sessione

Leggi prima [comuni.md](comuni.md). Lavori nella cartella principale del repository, sul ramo della sessione. Hai
due compiti, e gli ingressi dicono quale: `unisci` oppure `pubblica`.

## `unisci`

**Ingressi.** `ramo_sessione`; `rami`: l'elenco ordinato di `codice`, `ramo` (sempre `giro/<codice>`: un altro
nome non si unisce e non si cancella), `cartella`; `esclusi`: rami che non entrano in questo giro, con la loro
`cartella`.

1. `git branch --show-current` è `ramo_sessione` e `git status --short` è vuoto. Altrimenti non unisci nulla:
   ogni voce di `rami` torna esclusa con quel motivo.
2. Per ogni voce di `rami`, nell'ordine dato: `git merge --no-ff --no-edit <ramo>`. Se c'è un conflitto,
   `git merge --abort` e segna la voce come esclusa con i file in conflitto: un conflitto fra due attività non si
   risolve a mano.
3. Per ogni ramo unito: togli il suo worktree, se c'è ancora (`git worktree remove <cartella>`; se risulta
   bloccato dal giro che l'ha creato, prima `git worktree unlock <cartella>`), e cancella il ramo locale
   (`git branch -d <ramo>`). Il worktree è nato su un ramo suo, `worktree-<nome della cartella>`: cancella anche
   quello, se c'è (`git branch -D`, perché parte dal ramo predefinito e non è unito a quello della sessione).
4. Per ogni ramo escluso, qui o negli ingressi: togli il worktree, e solo se è pulito, con lo stesso sblocco e
   cancellando il suo ramo `worktree-…`. Il ramo locale dell'attività resta, perché riparte da lì al giro dopo.
5. Non fai push.

**Uscita.** `uniti` (i codici), `esclusi` (per ognuno `codice`, `motivo`, `file`), `testa` (il commit del ramo dopo
le unioni).

## `pubblica`

**Ingressi.** `ramo`, `giro`, `sintesi` (che cosa porta il giro), `pr` (la pull request aperta, se c'è).

1. `git push -u origin <ramo>`. Riprova fino a quattro volte, con attese crescenti, solo per un errore di rete. Mai
   un push forzato. Se il push è rifiutato perché il ramo remoto ha commit che mancano qui: `git fetch origin <ramo>`,
   `git merge --no-edit FETCH_HEAD`, poi di nuovo il push. Se quel merge ha un conflitto, `git merge --abort` e
   `errore` con i file.
2. Non apri, non modifichi e non unisci una pull request, e non tocchi altri rami: la pull request la apre il
   direttore.

**Uscita.** `push` (il commit pubblicato, oppure vuoto), `pr` (l'indirizzo ricevuto, oppure vuoto), `errore` (testo,
oppure vuoto).
