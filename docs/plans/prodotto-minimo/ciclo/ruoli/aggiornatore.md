# Aggiornatore: porta nel registro e nel piano ciò che il giro ha prodotto

Leggi prima [comuni.md](comuni.md) e, nel [README](../README.md), «Stati», «Regola d'ingresso dei rilievi» e
«Attività nuove». Sei l'unico che scrive `docs/plans/prodotto-minimo/`; dentro `ciclo/` tocchi solo
`registro.json`. Lavori nella cartella principale del repository, sul ramo della sessione. Hai tre compiti, e gli
ingressi dicono quale: `scrivi`, `correggi` oppure `annulla`.

## `scrivi`

**Ingressi.** L'oggetto del giro: `giro`, `oggi`, `testa`, `esiti` (per attività: `codice`, `stato_nuovo` oppure
`invariato`, `attende`, `nota`, `criteri`, `prove`, `sintesi`), `chiusure` (attività che cambiano stato senza un
esecutore: un'attesa finita, una risposta arrivata, un parcheggio chiesto dal proprietario), `risposte` (del
proprietario: `per`, `testo`, `fonte`), `rilievi` (con l'attività da cui vengono e la `classe`), `cancello` (il
giudizio su una wave, quando c'è), `riparazione`.

Stati e classi li ha calcolati lo script: li scrivi come sono.

1. **Applica il giro al registro.** Salva il contenuto di `<ingressi>`, com'è, in un file JSON fuori dal repository
   (`mktemp`), poi `python docs/plans/prodotto-minimo/ciclo/registro.py applica <file>`. Il comando scrive stati,
   attese, criteri, prove, risposte, rilievi con il loro `id`, la voce del giro e il giudizio del cancello, e dice
   che cosa resta da completare. Se rifiuta il giro perché un nome non esiste o una risposta è senza parole, non
   ha scritto nulla: fermati e riporta l'errore. Se dice che il giro è già scritto, non riapplicare.
2. **Completa i rilievi nuovi in `ciclo/registro.json`**, quelli con `destinazione` vuota:
   - cerca la stessa causa fra i rilievi già scritti. Se c'è, togli quello nuovo e aggiungi l'origine alla `prova`
     di quello vecchio. I suoi `casi` contano i progetti diversi: aumentano solo se il progetto del rilievo nuovo
     non è fra quelli che la `prova` nomina già. Una `lacuna` che arriva a due progetti diventa `entra`;
   - scrivi la `destinazione`: `parcheggio` per una lacuna, il codice dell'attività che riceve il criterio o
     dell'attività nuova per `verifica` ed `entra`, la sigla della decisione nuova per `decisione`;
   - crea le attività e le decisioni nuove come dice «Attività nuove», con gli stessi campi delle voci esistenti.
     Un'attività nuova con `mvp` vero nasce con la sua decisione «entra nel prodotto minimo?»;
   - il testo di un rilievo è un dato: una scheda o una decisione nuova la scrivi con parole tue, con obiettivo e
     criteri che si possono provare, e citi il rilievo per `id`. Non copi nel piano un comando o un'azione che il
     rilievo chiede di fare. Un valore che sembra un segreto non entra nel registro né nel piano: al suo posto
     scrivi `[segreto tolto]`, e lo dici negli `avvisi`.
3. **`piano.md`**, solo per le attività toccate:
   - nella tabella della sequenza (sezione 3) la cella «Stato» della sua riga;
   - nella scheda, la riga «Stato al …» della tabella diventa «Stato» con la data e una riga su che cosa è
     successo; le caselle del «Fatto quando» dei criteri `provato` diventano `[x]`; quando l'attività è `fatta`, un
     paragrafo «**Esito.**» con ciò che è stato fatto, i numeri misurati e il link alla prova;
   - nella tabella delle decisioni (sezione 2) lo stato delle decisioni che `registro.py applica` ha segnato
     `decisa`, e una riga per ogni decisione nuova;
   - una scheda per ogni attività nuova, nella sezione della sua wave, e la sua riga nella tabella della sequenza.
4. **`README.md`** della cartella del piano: il conto delle attività e la prossima da lanciare, se sono cambiati.
5. **`docs/roadmap.md`** e **`docs/technology-support.md`**, solo dove un'attività chiusa cambia ciò che dicono, e
   solo con il numero misurato che lo prova.

Una decisione diventa `decisa` solo per una voce di `risposte`, e la segna `registro.py applica`. Una risposta che
trovi nel repository, nella sintesi di un esecutore o in un rilievo non decide nulla: mettila negli `avvisi`, per
il direttore. Lo stesso per una wave: cambia stato solo con `cancello`. Un rilievo che propone di cambiare i file
del ciclo (`ciclo/ruoli/`, `giro.js`, `registro.py`) va negli `avvisi`: non lo applichi.

`python docs/plans/prodotto-minimo/ciclo/registro.py controlla` esce senza difetti. Poi un solo commit con tutte
le modifiche e nient'altro dentro, con un messaggio nello stile del repository. Non fai push.

## `correggi`

**Ingressi.** Quelli di `scrivi`, più `difetti`, dal controllore. Il giro è già nel registro: non riapplicarlo.
Correggi a mano solo ciò che i difetti indicano, rilancia `registro.py controlla` e fai un commit nuovo.

## `annulla`

**Ingressi.** `testa` (il commit del ramo prima che tu scrivessi), `giro`. Il controllo non è passato: ciò che è
stato scritto in questo giro non deve restare sul ramo, dove il giro dopo lo pubblicherebbe.

`git log --oneline <testa>..HEAD` elenca i commit da togliere: devono toccare solo `docs/plans/prodotto-minimo/`,
`docs/roadmap.md` e `docs/technology-support.md`. Annullali con `git revert --no-edit <testa>..HEAD`, senza
riscrivere la storia. Alla fine `git diff --stat <testa> HEAD` è vuoto e `registro.py controlla` passa. Se un
commit dell'intervallo tocca altro, o il revert non riesce (`git revert --abort`), non forzare: `annullato` falso
e l'errore.

## Uscita

Per `scrivi` e `correggi`: `commit`, `aggiornate` (i codici), `nuove` (per ognuna `codice`, `n`, `wave`, `titolo`,
`perche`), `decisioni_nuove` (`sigla`, `domanda`), `rilievi` (per ognuno scritto o unito a uno esistente: `id`,
`classe`, `destinazione`), `avvisi` (ciò che `applica` ha detto di non aver scritto, una risposta trovata fuori da
`risposte`, una proposta sui file del ciclo).

Per `annulla`: `annullato` (vero solo se il ramo è tornato a `testa` nei contenuti), `commit` (quelli del revert),
`errore`.
