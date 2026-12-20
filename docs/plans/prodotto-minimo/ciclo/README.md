# Il ciclo di lavoro che esegue il piano

Un procedimento a più agenti che porta avanti le attività di [piano.md](../piano.md), wave per wave, attività per
attività, criterio per criterio. A ogni giro sceglie le attività pronte, le esegue in parallelo, le fa rivedere, le
integra, aggiorna registro e piano con ciò che ha trovato (rilievi, attività e verifiche nuove) e riallinea Ethel.
`AGENTS.md` prevale su tutto ciò che è scritto qui.

Per lanciarlo: [Come si lancia](#come-si-lancia). Chi dirige i giri legge [ruoli/direttore.md](ruoli/direttore.md).

## I pezzi

| File | Che cos'è |
| --- | --- |
| [registro.json](registro.json) | Lo stato del piano che le macchine leggono: wave, attività, criteri, decisioni, rilievi, giri |
| [registro.py](registro.py) | Legge il registro (`frontiera`, `attivita`), lo scrive (`applica`) e lo controlla (`controlla`, `autoprova`) |
| [giro.js](giro.js) | Lo script di un giro, per lo strumento Workflow di Claude Code: l'ordine dei passi e le regole di stato |
| [ruoli/](ruoli/) | Un contratto per ruolo, e [comuni.md](ruoli/comuni.md) con le regole di tutti |
| [prova.mjs](prova.mjs) | Prova lo script con agenti finti, in 24 casi: `node docs/plans/prodotto-minimo/ciclo/prova.mjs`. Si rilancia dopo ogni modifica a `giro.js` |

Il registro e `piano.md` dicono la stessa cosa: il registro per lo script, il piano per chi legge. Da quando il
ciclo gira, `piano.md` si aggiorna sul posto, una attività alla volta.

## Tre livelli

- **Wave**: un gruppo di attività con un criterio di uscita, il suo cancello (`piano.md`, 1.3).
- **Attività**: una scheda del piano, con codice (`D04.3`), funzione, dipendenze e prompt.
- **Criterio**: un punto del «Fatto quando» della scheda. È l'unità che si prova, ed è un passo della voce in Ethel.

## Un giro

```mermaid
flowchart TD
  D[Direttore: lancia un giro] --> A[Apertura: Verify sull'ultimo push, allinea a develop, frontiera]
  A -->|Verify in corso| W[Aspetta Verify]
  A -->|Verify rosso, commit da pubblicare| P
  A -->|Verify rosso| R[Solo la riparazione]
  A -->|Verify verde o assente| L[Lotto: le prime tre pronte, una per area]
  L --> E[Esecutore, uno per attività, nel suo worktree]
  R --> E
  E --> V[Revisore indipendente]
  V -->|correggi, una volta| E
  V -->|respingi| B[Bloccata]
  V -->|approva| I[Integratore: unisce i rami approvati]
  I --> S[Script: stato nuovo delle attività, classe dei rilievi]
  B --> S
  S --> G[Aggiornatore: registro, piano, attività nuove]
  G --> C[Controllore indipendente]
  C -->|difetti, una volta| G
  C -->|non passa| N[Aggiornatore: annulla ciò che ha scritto]
  N --> F[Fermo]
  C -->|in ordine| P[Integratore: push]
  P --> T[Ethel: riallinea le voci]
  T --> X{prossimo}
  X -->|apri-pr| Q[Direttore: apre la pull request]
  Q --> W
  X -->|attende-ci| W
  W --> D
  X -->|altro-giro| D
  X -->|attende-proprietario| O[Proprietario: decisione, risposta, corsa]
  O --> D
  X -->|cancello| K[Cancello della wave]
  K --> O
```

1. **Apri.** Il ruolo `apertura` legge lo stato di Verify sull'ultimo commit pubblicato del ramo, dalla corsa del
   workflow Verify per quel commit, e conta i commit locali non ancora pubblicati. Poi allinea il ramo a `develop`
   e chiede a `registro.py frontiera` le attività con le dipendenze chiuse. Un argomento scritto male, o un nome che
   il registro non conosce (in un filtro, una risposta, una corsa o un parcheggio), ferma il giro prima che parta un
   esecutore.
2. **Scegli.** Lo script decide per ogni voce: si esegue, si chiude perché l'attesa è finita, oppure aspetta. Il
   lotto sono le prime tre da eseguire nell'ordine del piano, una sola per area, così due agenti non toccano gli
   stessi file. Una wave parte quando il cancello della precedente è passato (`piano.md`, 1.3): W0 e W1 sono aperte
   da subito, le altre si aprono una dopo l'altra, oppure prima, se il proprietario lo chiede e il direttore le
   nomina in `wave`. Un'attività già cominciata va avanti comunque.
3. **Esegui e rivedi.** Un esecutore per attività, ognuno in un worktree suo e su un ramo locale `giro/<codice>`
   nato dal ramo della sessione: il worktree nasce dal ramo predefinito, e l'esecutore se ne sposta. Un revisore
   senza il contesto dell'esecutore giudica il metodo prima dei test e i criteri uno per uno, e vede ciò che
   l'esecutore ha avuto: risposte, corsa, Verify rosso. Una sola correzione, sullo stesso ramo e nella cartella del
   primo passaggio; i commit del primo passaggio restano anche se la correzione non ne aggiunge. Se la correzione
   non basta l'attività è `bloccata`; se il correttore non risponde, la revisione non è riuscita.
4. **Integra.** L'integratore unisce nel ramo della sessione i rami approvati, poi ne toglie worktree e rami. Un
   conflitto fra due attività non si risolve a mano: il ramo resta fuori e l'attività riparte da lì al giro dopo.
5. **Aggiorna e controlla.** Lo script calcola lo stato nuovo di ogni attività e la classe di ogni rilievo.
   L'aggiornatore li porta nel registro con `registro.py applica`, poi scrive piano, attività e decisioni nuove. Un
   controllore indipendente confronta ciò che è scritto con ciò che il giro ha prodotto. Se il controllo non passa
   dopo una correzione, nulla viene pubblicato: l'aggiornatore annulla ciò che ha scritto con un revert, e il giro
   si ferma.
6. **Pubblica.** L'integratore fa il push del ramo, anche quando il giro porta soltanto `develop` o commit rimasti
   da prima. Verify gira sulla pull request verso `develop`; se il ramo non ne ha una, il giro risponde `apri-pr` e
   il direttore la apre. Il ruolo `ethel` riallinea le voci toccate.
7. **Riferisci.** Lo script restituisce `prossimo`, e il direttore decide il passo dopo.

Un giro con tre attività usa di solito dodici agenti, al massimo ventuno. Verify rosso cambia il giro. Se sul ramo
ci sono commit non ancora pubblicati, o arrivati da `develop`, il giro li pubblica soltanto e Verify si rilegge al
giro dopo. Altrimenti si fa solo la riparazione, e dopo due giri di riparazione senza verde il ciclo si ferma.

## Stati

**Attività.** `da-fare`, `in-corso`, `attende` (con che cosa: `decisione`, `risposta`, `ci`, `corsa`), `fatta`,
`bloccata`, `parcheggiata`. Lo stato nuovo lo calcola lo script, mai un agente:

| Che cosa è successo nel giro | Stato |
| --- | --- |
| L'esecutore non ha risposto | resta com'era, e si ripete; `in-corso` se la sua attesa era finita con questo giro |
| L'esecutore non può proseguire; il revisore respinge, o chiede ancora correzioni dopo la prima | `bloccata`, con la causa |
| La revisione non è riuscita, anche perché il correttore non ha risposto; il ramo non è stato unito; resta un criterio `aperto`; manca un criterio del registro | `in-corso` |
| Serve una decisione o una risposta del proprietario | `attende` `decisione` o `risposta` |
| Criteri tutti chiusi, almeno uno `da-ci` | `attende` `ci` |
| Criteri tutti chiusi, nessuno `da-ci`, almeno uno `da-corsa` | `attende` `corsa`, con il comando |
| Criteri tutti `provato` | `fatta` |

Per lo stato e per il registro vale l'ultimo stato dato a ogni criterio, e un criterio `provato` senza prova conta
come `aperto`.

Un'attesa finisce all'apertura di un giro dopo:

- Verify verde sull'ultimo commit pubblicato, senza commit locali da pubblicare, prova i criteri `da-ci`.
- Una corsa verde che il direttore riferisce prova i `da-corsa`. Un'attività di funzione `misura` torna invece
  all'esecutore, che porta i risultati nel repository; anche una corsa rossa torna all'esecutore.
- Una risposta del proprietario fa ripartire l'attività che la aspettava.
- Se il giro non esegue un'attività che una risposta o una corsa ha sbloccato (lotto pieno, stessa area di
  un'altra), la risposta o la corsa resta scritta nella sua storia e l'attività torna `in-corso`.
- Un'attesa che nel registro non ha più criteri `da-ci` o `da-corsa` si chiude da sola.

Un'attività `bloccata`, o eseguita tre volte senza chiudersi, riparte solo se il direttore la nomina in `solo`.

**Criterio.** `aperto`, `provato`, `da-ci`, `da-corsa` (il significato è in [comuni.md](ruoli/comuni.md),
regola 5) e `prima-del-ciclo`, un criterio chiuso prima che il ciclo esistesse: è solo nel registro, nessun ruolo lo
usa e `applica` non lo cambia.

**Wave.** `aperto` oppure `passato`. Passa solo quando il ruolo `cancello` dice sì, ogni parte del criterio di
uscita è provata, nessuna attività della wave è aperta e nessun rilievo del cancello chiede altro lavoro nella
wave. Un giudizio vale finché nessuna attività della wave cambia: se cambia, la wave torna fra i cancelli da
giudicare.

**Decisione.** `aperta` oppure `decisa`, con la risposta del proprietario e la sua fonte. Diventa `decisa` solo con
una voce di `risposte` che il direttore passa al giro.

## Chi scrive che cosa

| Che cosa | Chi | Limite |
| --- | --- | --- |
| Codice, test e documentazione di un'attività | esecutore | solo sul ramo locale `giro/<codice>` |
| Unione dei rami e push | integratore | solo il ramo della sessione, mai un push forzato |
| `docs/plans/prodotto-minimo/` (dentro `ciclo/` solo `registro.json`), `docs/roadmap.md`, `docs/technology-support.md` | aggiornatore | un commit per giro e uno per la correzione; un revert se il controllo non passa |
| Ethel | ruolo `ethel` | non cancella nulla; più di dieci modifiche chiedono un sì, che vale solo per le voci nominate |
| Pull request, domande al proprietario, corse su Modal | direttore | la corsa parte solo quando il proprietario la chiede, in quel messaggio |

## Che cosa resta del proprietario

Nessun ruolo lo fa: unire la pull request, `develop` e `main`, tag e release, avviare un workflow di GitHub Actions
(anche `release.yml` su `develop`), una corsa a pagamento su Modal, un host negli elenchi preapprovati, una
cancellazione in Ethel, una decisione di contratto (le righe DR-D del piano). Vale anche quando il prompt di una
scheda dice di farlo. Il giro prepara la domanda o il comando e si ferma su quel punto; il resto del lotto va
avanti.

## Regola d'ingresso dei rilievi

Un rilievo è ciò che un ruolo scopre e non spetta all'attività che sta facendo. Entra sempre nel registro
(`rilievi`), e la sua classe viene da questa regola, applicata dallo script nell'ordine scritto:

1. È una domanda sul contratto o su una scelta del proprietario: classe `decisione`. Diventa una riga nuova nella
   tabella delle decisioni, aperta, e ferma solo le attività che nomina.
2. Impedisce il cancello della wave, oppure è stato visto in almeno due progetti diversi: classe `entra`. Diventa
   un'attività nuova nella wave dell'attività da cui viene.
3. È un controllo che manca: classe `verifica`. Diventa un criterio in più sull'attività aperta che copre quel
   punto, oppure un'attività di verifica nella stessa wave se nessuna lo copre.
4. Tutto il resto, cioè un caso visto in un solo progetto: classe `lacuna`. Resta nel registro con la causa e la
   destinazione `parcheggio`, senza codice né attività (`AGENTS.md`, «Niente overfitting»).

`casi` conta i progetti diversi, non gli avvistamenti: più avvistamenti nello stesso progetto contano uno. Prima di
classificare, l'aggiornatore cerca la stessa causa fra i rilievi già scritti: se c'è, non ne scrive uno nuovo ma
aggiunge l'origine alla prova di quello, e ne aumenta i `casi` solo per un progetto che la prova non nomina ancora.
Una lacuna che arriva a due progetti sale a `entra`.

Un'attività nuova con `mvp` vero allarga il prodotto minimo: nasce con la sua decisione «entra nel prodotto
minimo?» e resta ferma finché il proprietario non risponde. Con il no, il direttore la toglie dal perimetro con
`parcheggia`.

## Attività nuove

Le scrive solo l'aggiornatore, nel registro e nel piano, quando un rilievo `entra` o `verifica` lo chiede.

- `codice`: l'area dell'attività d'origine e il primo numero libero (`D04.9`).
- `n`: il numero dell'attività d'origine con la prima lettera libera (`21a`), così i numeri esistenti non si spostano.
- `wave`, `area`, `mvp` come l'attività d'origine; `funzione` fra quelle del piano; `stato: da-fare`; `dopo` e
  `decisioni` solo se servono davvero. Con `mvp` vero, fra le `decisioni` c'è la sua decisione «entra nel prodotto
  minimo?».
- Almeno un criterio che si possa provare, e in `nota` il rilievo da cui nasce (`R-0007`).
- Una scheda in `piano.md`, nella sezione della wave: titolo, obiettivo, viene dopo, sblocca, «Fatto quando»,
  origine. Una scheda nata da un rilievo non ha un prompt suo e non lo aspetta: si esegue dall'obiettivo e dal
  «Fatto quando», e il prompt comune è il contratto dell'esecutore. Aspetta solo una scheda che dice che il suo
  prompt non c'è ancora.

Una decisione nuova prende la sigla `DR-D` con il numero successivo, la domanda in una frase e le attività che blocca.

## Come si prova un criterio

Tre gradini, dal meno al più costoso. Nulla si compila né si prova su questa macchina (`AGENTS.md`).

1. **Lettura.** Il revisore apre la prova: file e riga, l'uscita di un comando di sola lettura, il link a una corsa.
2. **Verify.** Un test che sta nelle righe di `.github/verify.json` gira sulla pull request a ogni push: il suo
   criterio resta `da-ci` finché Verify è verde sul commit che lo contiene.
3. **Modal.** Ciò che chiede gli strumenti veri o Kiri resta `da-corsa`, con un solo comando per attività. La corsa
   parte solo quando il proprietario la chiede, e il suo esito torna al giro in `corse`, con la cartella dei
   risultati fuori dall'albero di lavoro.

## Il cancello di una wave

Quando tutte le attività di una wave sono chiuse, il giro la mette in `cancelli_pronti`. Il direttore lancia il
giro in modo `cancello`: il ruolo `cancello` giudica il criterio di uscita parte per parte, elenca ciò che manca,
rilegge i rilievi parcheggiati della wave e la documentazione delle aree toccate, e prepara un solo comando per la
corsa a pagamento del cancello. Il giudizio, con le domande per il proprietario, resta alla voce della wave nel
registro. Finché la corsa non c'è, o il proprietario non ha risposto, la wave resta fra le attese del proprietario.
Con l'esito della corsa in `corse` (codice `cancello:W2`) e le risposte in `risposte` (`per: "cancello:W2"`) un
secondo giro di cancello chiude la wave, e la successiva si apre. Con Verify rosso il cancello non si giudica: prima
un giro lo ripara.

## Come si lancia

Da una sessione di Claude Code nel repository, su un ramo breve nato da `develop`, con l'albero pulito. Verify gira
sulle pull request verso `develop`: se il ramo non ha ancora commit suoi, la pull request si apre quando il primo
giro risponde `apri-pr`.

```
Workflow({ scriptPath: "<repository>/docs/plans/prodotto-minimo/ciclo/giro.js", args: { modo: "prova" } })
```

| `args` | Che cosa fa |
| --- | --- |
| `{ modo: "prova" }` | Dice quale lotto partirebbe e che cosa aspetta. Non cambia nulla |
| `{}` | Un giro sulle attività del prodotto minimo, nelle wave aperte |
| `{ wave: "W2" }` | Un giro sulle sole attività di una wave, anche se il cancello della precedente non è passato: solo se il proprietario lo chiede |
| `{ solo: ["D04.3"] }` | Un giro su attività nominate, anche bloccate o già eseguite tre volte |
| `{ risposte: [{ per: "DR-D7", testo: "…", fonte: "…" }] }` | Porta nel giro una risposta del proprietario; `per` è una decisione, un'attività o `cancello:<wave>` |
| `{ corse: [{ codici: ["D07.3"], esito: "verde", comando: "…", riferimento: "…", risultati: "…" }] }` | Porta nel giro l'esito di una corsa; `risultati` è la cartella dei suoi file, fuori dall'albero di lavoro |
| `{ parcheggia: [{ codice: "D20.3", causa: "…" }] }` | Toglie un'attività dal perimetro, con la causa che il proprietario ha dato |
| `{ modo: "cancello", wave: "W2" }` | Giudica il cancello di una wave |
| `{ modo: "ethel" }` | Riallinea a Ethel tutto il registro, per esempio dopo giri fatti senza Ethel |
| `{ modo: "ethel", solo: ["D04.3"], confermato: true }` | Riallinea le voci nominate, a cui il proprietario ha detto sì |

`max` cambia quante attività vanno in parallelo (tre), `ethel: false` salta Ethel, `radice` dà il percorso del
repository se la sessione non parte da lì. Gli argomenti si controllano prima di ogni agente: un valore sbagliato
ferma il giro con il motivo. Un giro interrotto si riprende con `resumeFromRunId`: gli agenti già finiti non
ripartono.

Per affidare a una sessione tutto il ciclo, e non un giro solo, questo è il prompt da incollare. Il perimetro e il
passo si cambiano nella prima e nella penultima riga:

```
Dirigi il ciclo di lavoro di Daodan sulle attività del prodotto minimo.

Il tuo contratto è docs/plans/prodotto-minimo/ciclo/ruoli/direttore.md: leggilo per intero, con il README.md
della stessa cartella e ruoli/comuni.md. AGENTS.md prevale su tutti.

Risultato: ogni attività del perimetro è chiusa con le sue prove, oppure aspetta me con la domanda o il comando
già pronti, e registro, piano ed Ethel lo riportano.

Senza chiedermi puoi lanciare i giri con lo strumento Workflow, aprire la pull request del ramo verso develop e
leggere Verify. Chiedimi prima una corsa su Modal, l'avvio di un workflow di GitHub Actions, una decisione DR-D o
di contratto, più di dieci modifiche in Ethel e ogni cancellazione. Non unire la pull request e non toccare
develop, main, tag o versioni.

Comincia con un giro di prova e dimmi il lotto. Poi vai avanti fino al primo punto in cui servo io.
Dopo ogni giro dimmi le attività chiuse, quelle che aspettano e che cosa, i rilievi entrati nel piano e il passo
successivo. Quando ti fermi, dimmi perché.
```

`prossimo`, nel rapporto del giro, dice che cosa viene dopo:

| `prossimo` | Che cosa fa il direttore |
| --- | --- |
| `prova` | Riferisce il lotto e che cosa il giro farebbe (`farebbe`) |
| `attende-ci` | Aspetta Verify sul push, poi lancia un altro giro. `poi` dice che cosa resta |
| `apri-pr` | Il giro ha pubblicato e il ramo non ha una pull request verso `develop`: la apre, poi aspetta Verify |
| `altro-giro` | Lancia un altro giro |
| `attende-proprietario` | Porta al proprietario le voci di `attendono_proprietario` |
| `attende-dipendenze` | Il perimetro aspetta attività che stanno fuori (`ferme`): propone al proprietario il perimetro più largo |
| `cancello` | Una wave ha tutte le attività chiuse: giudica i cancelli di `cancelli_pronti` |
| `fine-cancello` | Riferisce il giudizio e le sue domande; una corsa che il giudizio chiede la porta al proprietario |
| `fine-ethel` | Riferisce il riallineamento di Ethel |
| `fine` | Nel perimetro ogni attività è chiusa e ogni cancello è passato |
| `fermo` | Qualcosa chiede una persona: legge `motivo`, e se dice di non rilanciare non rilancia |

`non_scritte` elenca le risposte, le corse e i parcheggi che il direttore ha passato e che il giro non ha portato
nel registro: il direttore li ripassa al giro che li può usare. Ciò che non è lì è scritto, e non si ripassa.

## Limiti

- Il ciclo non prova nulla da solo oltre la lettura: ciò che non passa da Verify resta in attesa di una corsa che
  decide il proprietario. Un'attività può quindi restare `attende` a lungo senza essere ferma per un difetto.
- Ethel è una copia: se il ruolo non la raggiunge, il giro va avanti e `modo: "ethel"` la riallinea dopo. Il carico
  iniziale di [ethel/LEGGIMI.md](../ethel/LEGGIMI.md) non lo fa il ciclo.
- Le schede delle wave dopo il prodotto minimo, e quattro sotto-attività di W2, dicono che il loro prompt non c'è
  ancora: l'esecutore lo chiede, o chiede il via a procedere da obiettivo e criteri.
- Lo script non avvia l'agente `reference-intake` né gli agenti dei cataloghi: l'esecutore li avvia se la sua
  sessione può, altrimenti ne segue il testo alla lettera.
- Due sessioni non dirigono lo stesso ramo insieme: il registro ha un solo scrittore per volta.
- Nessun giro vero ha ancora eseguito un'attività. Lo script è provato con agenti finti, e l'apertura con un giro a
  secco fatto prima delle correzioni della revisione.
