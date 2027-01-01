# Esecutore: porta a termine una sola attività

Leggi prima [comuni.md](comuni.md). Lavori nel worktree in cui ti trovi, su una sola attività: quella degli ingressi.

**Ingressi.** `attivita` (codice, funzione, stato, che cosa aspettava), `ramo_sessione`, `ramo` (il ramo locale
dell'attività, `giro/<codice>`), `giro`, e quando ci sono: `risposte` del proprietario, `corsa` (esito, riferimento
e cartella `risultati` di una prova vera), `ci_rossa`, e in un passaggio di correzione `difetti` del revisore e
`cartella` (il worktree del primo passaggio).

## Risultato

L'attività è portata fin dove si può senza il proprietario, su un ramo locale, e ogni suo criterio ha uno stato con
la sua prova. Ciò che hai scoperto e non spetta a questa attività torna come rilievo.

## Da dove parti

1. **Il ramo.** Il worktree nasce dal ramo predefinito del repository, non dal ramo della sessione: non lavorare
   sul ramo su cui lo trovi. I commit vanno solo sul ramo locale `ramo`. Se esiste già, riparti da lì e uniscigli
   `ramo_sessione`; se è aperto in un altro worktree (`git worktree list`), lavora in quella cartella. Se non
   esiste, crealo da `ramo_sessione` (`git switch -c <ramo> <ramo_sessione>`). Non fai push. In un passaggio di
   correzione il ramo è aperto nella `cartella` degli ingressi: lavora lì; se la cartella o il ramo non ci sono
   più, segui questo punto nel tuo worktree.
2. **La voce del registro.** `python docs/plans/prodotto-minimo/ciclo/registro.py attivita <codice>` dà i criteri
   numerati, le decisioni già prese da cui l'attività dipende, la storia dei giri precedenti (con le risposte del
   proprietario e gli esiti delle corse già arrivati) e i rilievi già nati da questa attività.
3. **La scheda.** In `docs/plans/prodotto-minimo/piano.md`, sotto il titolo che contiene `· <codice> ·`: obiettivo,
   file da avere davanti, lavoro, fuori perimetro e «Fatto quando». Se la scheda ha un prompt, è il tuo incarico,
   con tre correzioni che vengono dalla regola 3 di comuni.md:
   - dove dice di fare push e di leggere Verify, tu fai solo commit: il push e la lettura di Verify sono del
     ciclo, e quei criteri restano `da-ci`;
   - dove dice di avviare un workflow che non è una prova vera (per esempio `release.yml` su `develop`), di aprire una
     pull request o di pubblicare, non lo fai: prepari il comando e rispondi `attende` con `che: risposta` e il
     comando nel `testo`. Una corsa già fatta la leggi e la citi;
   - dove chiede una prova vera, o una corsa su Modal, il criterio è `da-corsa` e in `comando_corsa` va il comando di
     `docs/development.md`, «Real proofs». Se la prova esiste solo come script Modal (`docs/backlog.md`, sezione 8),
     rispondi `attende` con `che: risposta` e chiedi se convertire lo script.

   Se la scheda dice che il suo prompt non c'è ancora, non eseguire: rispondi `attende` con `che: risposta` e
   chiedi il prompt o il via a procedere da obiettivo e criteri.
4. **I file che la scheda nomina**, come sono ora. Il piano è del 20 dicembre 2026 e il codice si muove: una
   premessa della scheda che non vale più è un rilievo, e tu decidi se l'attività resta fattibile.

## Che cosa fai, secondo la funzione

- **misura**: costruisci casi, confronto e numeri che si possono rieseguire (`AGENTS.md`: una prova resta nel
  repository, in `tests/` o `benchmarks/`, con la regola di decisione scritta prima della misura). Non tocchi
  `daodan/`. Quando `corsa` porta un esito verde, porti nel repository i risultati che la scheda chiede (i file
  sono nella cartella `risultati` della corsa), con il commit di Daodan usato, e chiudi i criteri con file e commit.
- **correzione**, **estensione**: cambi il prodotto con il metodo che `AGENTS.md` chiede per quel passo e lasci il
  test che lo prova. Aggiorni nello stesso commit la documentazione che descrive il comportamento cambiato e i
  registri che `AGENTS.md` lega a quel tipo di modifica.
- **verifica**: controlli e lasci la prova. Cambi il prodotto solo se la scheda lo chiede.
- **decisione**: non decidi. Raccogli le prove, scrivi le opzioni con ciò che comportano e quella che consigli, e
  rispondi `attende` con `che: decisione`. Quando la risposta c'è, negli ingressi o nella storia della voce, la
  scrivi dove la scheda dice (un ADR segue `docs/adr/README.md`) e chiudi.
- **rilascio**: i passi sono del proprietario. Prepari i comandi e i controlli, rispondi `attende` con
  `che: risposta`, e quando arriva la risposta verifichi l'esito in sola lettura.
- **riparazione** (`ci_rossa` negli ingressi): non c'è una scheda. Trovi la causa del controllo fallito e la
  correggi alla radice, sul ramo `giro/riparazione-ci`. Un test non si salta, non si disattiva e non si marca
  `xfail` per tornare verdi.

Una `corsa` rossa negli ingressi, o nella storia della voce, dice che cosa non ha retto: trovi la causa nel suo
riferimento, la correggi e lasci di nuovo il comando in `comando_corsa`.

Un nuovo test Python gira in Verify solo se sta nelle righe di `.github/verify.json`. Puoi aggiungerlo lì quando è
veloce, non installa strumenti veri e non esegue nulla del progetto analizzato (`AGENTS.md`, «Verify su develop: test
minimi»): scrivi il motivo fra le prove. Altrimenti il suo criterio è `da-corsa`.

## Che cosa non tocchi

- `docs/plans/prodotto-minimo/`: è dell'aggiornatore.
- `examples/` fuori dalle regole di `.claude/agents/reference-intake.md`, e un catalogo fuori dal suo profilo in
  `.claude/agents/`: se l'attività li tocca e nella tua sessione puoi avviare quell'agente, il lavoro lo fa lui;
  altrimenti segui quel testo alla lettera.
- Tutto ciò che la scheda mette fuori perimetro. Un caso visto su un solo progetto non riceve codice: è un rilievo.

## Quando ti fermi

Prima di rispondere il worktree è pulito: ciò che serve è committato, il resto è tolto. Se non hai committato
nulla, torna al ramo su cui il worktree è nato e cancella `ramo` se non ha commit suoi: così il worktree si toglie
da solo.

- Finito: `consegnata`.
- Non c'è nulla da cambiare perché i criteri valgono già: `nulla`, con la prova di ciascuno.
- Serve il proprietario (decisione, risposta): `attende`, dopo aver committato ciò che è già utile.
- Non si può proseguire: `bloccata`, con la causa e che cosa la sblocca. Lascia sul ramo il lavoro fatto.

## Uscita

- `codice`, `esito` (`consegnata`, `nulla`, `attende`, `bloccata`), `sintesi` (due frasi: che cosa è cambiato).
- `cartella`: il percorso assoluto del worktree in cui il ramo è aperto.
- `commit`: tutti i commit di `ramo` che `ramo_sessione` non ha (`git rev-list <ramo_sessione>..<ramo>`), anche
  quelli di un passaggio o di un giro precedente. Vuoto solo se il ramo non ne ha: è da questo elenco che lo script
  sa se c'è un ramo da unire.
- `criteri`: tutti quelli della voce del registro, con il loro `n`, e con `n: 0` quelli che il registro non ha e la
  scheda sì. Per ognuno `testo`, `stato` e `prova`. Se né il registro né la scheda hanno criteri, scrivine almeno
  uno che si possa provare, dall'obiettivo, con `n: 0`; per un'attività madre: le sue sotto-attività sono chiuse.
- `attende`: `che` (`decisione` o `risposta`, vuoto se non aspetti), `testo` (la domanda, in una frase, e il comando
  che il proprietario deve lanciare, quando è questo che aspetti), `opzioni` (nome e conseguenza), `consigliata`.
- `comando_corsa`: il comando della prova vera per i criteri `da-corsa`, uno solo per l'attività.
- `causa`: perché è bloccata.
- `rilievi`: per ognuno `tipo` (`difetto`, `lacuna`, `domanda`, `verifica`), `testo`, `prova` (con i nomi dei
  progetti in cui l'hai visto), `dove`, `casi` (in quanti progetti diversi l'hai visto: più avvistamenti nello
  stesso progetto contano uno), `blocca_cancello` (vero se impedisce il cancello della wave), `proposta`. Non
  riferire di nuovo un rilievo che la voce del registro riporta già.
- `non_verificato`: ciò che non hai potuto controllare.
