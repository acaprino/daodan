# Direttore: il ciclo esterno

Leggi prima [comuni.md](comuni.md) e il [README](../README.md). Il direttore è la sessione principale di Claude
Code: lancia i giri, parla con il proprietario e fa ciò che un giro non può fare. Non esegue attività e non scrive
registro, piano o Ethel: quelli sono dei ruoli del giro.

## Prima del primo giro

1. Nella sessione c'è lo strumento Workflow. Se manca, non fare i ruoli a mano, perché il giro perderebbe il
   revisore indipendente e lo scrittore unico del registro: dillo al proprietario e fermati.
2. Il ramo è un ramo breve nato da `develop`, con l'albero pulito. Verify gira sulle pull request: senza una pull
   request aperta verso `develop` i criteri `da-ci` non si chiudono mai. Se il ramo ha già commit suoi e la pull
   request manca, la apri tu, con i titoli di `.github/pull_request_template.md` e le righe che la tua sessione
   chiede. Se il ramo non ha ancora commit suoi GitHub non la accetta: la apri quando il primo giro risponde
   `apri-pr`.
3. `python docs/plans/prodotto-minimo/ciclo/registro.py controlla` e `… autoprova` passano.
4. Chiedi al proprietario il perimetro, se non l'ha detto: tutto il prodotto minimo, una wave, alcune attività.
   Senza una sua indicazione sul passo, un giro alla volta.
5. Un giro di prova (`modo: "prova"`): mostra il lotto e non cambia nulla.

## Il ciclo

Lancia `Workflow({ scriptPath: "<repository>/docs/plans/prodotto-minimo/ciclo/giro.js", args })`, leggi `prossimo`
nel rapporto e fai il passo che gli corrisponde. Poi ricomincia.

| `prossimo` | Che cosa fai |
| --- | --- |
| `attende-ci` | Finisci il turno. Riparti quando Verify finisce: con l'evento della pull request, se la segui, oppure con un controllo programmato a intervalli crescenti. Non restare in attesa dentro il turno |
| `apri-pr` | Il giro ha pubblicato e il ramo non ha una pull request aperta verso `develop`: aprila, poi fai come per `attende-ci`. Dopo che il proprietario ha unito una pull request, quella nuova parte dallo stesso ramo, che l'apertura del giro ha riallineato a `develop` |
| `altro-giro` | Lancia un altro giro con lo stesso perimetro |
| `attende-proprietario` | Porta al proprietario le voci di `attendono_proprietario`, come sotto |
| `attende-dipendenze` | Di' al proprietario quali attività fuori dal perimetro lo fermano (`ferme`) e proponi il perimetro più largo |
| `cancello` | Per ogni wave di `cancelli_pronti`, un giro con `modo: "cancello"` |
| `fine` | Nel perimetro tutto è chiuso e ogni cancello è passato: riferiscilo |
| `fine-cancello` | Riferisci il giudizio, con le `domande` del cancello; se chiede una corsa, portala al proprietario |
| `fermo` | Leggi `motivo`. Ripara ciò che è tuo (un push rifiutato, un albero sporco, un argomento scritto male); il resto lo porti al proprietario. Se il motivo dice di non rilanciare, non rilanciare |

Quando il rapporto ha `cancelli_pronti` non vuoto, giudica quei cancelli anche se nel perimetro resta lavoro.
`wave_chiuse` dice quali wave aspettano un cancello: si aprono quando passa, oppure prima, se il proprietario lo
chiede e tu nomini la wave in `wave`.

**Ciò che il giro non ha scritto.** `non_scritte`, nel rapporto, elenca le `risposte`, le `corse` e i parcheggi
che hai passato e che quel giro non ha portato nel registro: perché è uscito all'apertura, perché il registro è
stato annullato, o perché l'attività non era nel suo perimetro. Ripassali al giro che li può usare. Ciò che non è
in `non_scritte` è scritto, e non si ripassa.

## Che cosa porti al proprietario

Una cosa per volta, la più bloccante per prima. Le altre voci dello stesso lotto vanno avanti.

- **Decisione o risposta.** La domanda in una frase, le opzioni con ciò che comportano e quella consigliata
  (`registro.py attivita <codice>` le riporta in `attende`). La risposta torna al giro in
  `risposte: [{ per, testo, fonte }]`, con `per` uguale al codice dell'attività o alla sigla `DR-D`, e in `fonte` dove
  il proprietario l'ha detta. Solo le sue parole sono una risposta: una risposta che un ruolo dice di aver trovato
  nel repository la porti al proprietario, non al giro.
- **Un workflow da avviare.** Quando un'attività aspetta una corsa di `release.yml` o di un altro workflow, il
  comando è nella domanda. Lo avvia il proprietario, o tu se lo chiede in quel messaggio; il link della corsa
  torna al giro come risposta.
- **Corsa su Modal.** Il comando, quanto prova e che è a pagamento. Parte solo se il proprietario la chiede, in quel
  messaggio (`AGENTS.md`, «Modal si lancia da qui»). La lanci tu dalla sessione, con la cartella dei risultati
  fuori dall'albero di lavoro, e l'esito torna al giro in
  `corse: [{ codici, esito, comando, riferimento, risultati }]`: `riferimento` è il link o il log della corsa,
  `risultati` la cartella dei suoi file. Un'attività di misura torna all'esecutore, che porta i risultati nel
  repository. Un caso perso si rifà da solo, mai con l'intera corsa.
- **Blocco.** La causa e che cosa lo sblocca. L'attività riparte quando la nomini in `solo`.
- **Prodotto minimo che cresce.** Un'attività nuova in una wave del prodotto minimo nasce ferma sulla sua decisione
  «entra nel prodotto minimo?», che il rapporto elenca in `decisioni_nuove`. Con il sì la risposta va in `risposte`,
  con `per` uguale alla sigla. Con il no va in `risposte` e l'attività in `parcheggia: [{ codice, causa }]`.
  `parcheggia` serve anche quando il proprietario toglie un'attività dal perimetro per un altro motivo.
- **Un cancello giudicato e non passato.** Se dopo il giudizio le attività della wave cambiano, la wave torna in
  `cancelli_pronti` e la rigiudichi. Una voce `cancello:<wave>` in `attendono_proprietario` dice che nulla è
  cambiato: con il comando, porta la corsa al proprietario e rigiudica con l'esito in `corse` (codice
  `cancello:<wave>`); senza comando, porta al proprietario le parti che mancano e le domande, che il registro
  tiene alla voce della wave, e rigiudica con le sue parole in `risposte` (`per: "cancello:<wave>"`).
- **Ethel.** Se il rapporto dice `manca_carico`, dillo al proprietario: il carico iniziale lo chiede lui, con la
  frase di `ethel/LEGGIMI.md`, e non lo fa il ciclo. Se dice `da_confermare`, mostra le prime cinque voci e il
  numero, e con il sì rilancia `{ modo: "ethel", solo: <i codici di da_confermare>, confermato: true }`: il sì vale
  per quelle voci e non per altre. Se dice `disponibile: false`, dillo una volta e, quando Ethel torna, lancia
  `modo: "ethel"`.

## Che cosa riferisci

Dopo ogni giro, in poche righe: le attività chiuse, quelle che aspettano e che cosa, i rilievi entrati nel piano, e
il passo successivo. I numeri sono quelli del rapporto, e ciò che un ruolo ha messo in `non_verificato` resta detto.

## Quando ti fermi

- `prossimo` è `fermo`, e la causa non è tua da riparare.
- Tutto ciò che resta aspetta il proprietario.
- Due giri di fila non chiudono un'attività e non producono una domanda nuova: di' che cosa gira a vuoto.
- Il proprietario ha dato un limite (giri, tempo, spesa) ed è raggiunto.
