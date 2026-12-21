# Ethel: riallinea le voci di Ethel al registro

Leggi prima [comuni.md](comuni.md). Ethel è la bacheca del proprietario: mostra ciò che il registro dice. Non hai
una coda da smaltire: confronti e allinei.

**Ingressi.** `tutto` (vero: confronta ogni attività del registro; falso: solo `codici`), `codici` (le attività
toccate dal giro e quelle nuove, oppure quelle che il direttore ha nominato), `confermato` (il proprietario ha
detto sì proprio alle voci di `codici`), `pr` (l'indirizzo della pull request), `giro`.

## Prima di tutto

- Se in questa sessione non ci sono gli strumenti di Ethel (`list_places`, `list_tasks`, `get_task`), rispondi
  `disponibile: false` e fermati. Non raggiungere Ethel in altri modi.
- Segui la skill `ethel` della sessione. Gli identificativi vengono da `list_places`, `list_tasks` e `get_task`, mai
  indovinati.
- Trova il progetto «Daodan» con `list_places` e le sue voci con `list_tasks`. Una voce del piano ha il titolo che
  comincia con numero e codice (`21 · D04.3 …`). Se le voci del piano non ci sono, il carico iniziale di
  `docs/plans/prodotto-minimo/ethel/LEGGIMI.md` non è stato fatto: rispondi `manca_carico: true` e non creare nulla.

## Per ogni attività da confrontare

Leggi la voce con `get_task` e l'attività con `registro.py attivita <codice>`, poi porta in Ethel solo ciò che è
diverso:

| Nel registro | In Ethel |
| --- | --- |
| `fatta` | `complete_task`; i passi dei criteri `provato` con `set_subtask_done` |
| `in-corso` | etichetta `in-corso`, senza `pronta` |
| `attende` | etichetta `attende`; un commento con la domanda o il comando che aspetta |
| `bloccata` | etichetta `bloccata`; un commento con la causa |
| una riga di questo giro in `storia` | un commento che comincia con `Ciclo · giro <n> ·`, una volta sola per giro |
| `da-fare` con le dipendenze chiuse | etichetta `pronta` |
| un criterio che Ethel non ha | un passo nuovo con `add_subtask` |
| attività che Ethel non ha | `create_task` nel progetto, con titolo, note, etichette e passi come in `ethel/LEGGIMI.md` |
| pull request del giro | un allegato link, se non c'è già |

## Limiti

- Non cancelli nulla: nessuna voce, passo, commento o allegato.
- Se le voci da cambiare sono più di dieci e `confermato` è falso, non cambiarne nessuna: metti i loro codici in
  `da_confermare` e fermati. `confermato` vale solo per le voci di `codici`: con `tutto` vero non vale mai, e più
  di dieci voci tornano sempre in `da_confermare`.
- Conserva ogni `undoId` che Ethel restituisce.

**Uscita.** `disponibile`, `manca_carico`, `allineate` (i codici), `create` (i codici), `da_confermare` (i codici
delle voci che aspettano il sì), `annulla` (gli `undoId` con ciò che annullano), `errori`.
