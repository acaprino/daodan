# Daodan · Revisione cumulativa in avanti

**Specifica proposta · v0.4 · 27 dicembre 2026**

Il confronto parte da [`942ca1e1f`](https://github.com/acaprino/daodan/commit/942ca1e1f) ed è stato riesaminato su [`develop` a `4dd0959af`](https://github.com/acaprino/daodan/commit/4dd0959af05c47421a7dbe8d197822c3932f311f). La proposta richiede modifiche al codice. La sua efficacia resta da misurare.

**Esempio.** Cedar dichiara due avvii. Al passo 4 il rilevatore nomina soltanto il negozio. Con la protezione del §4 l’avvio del pannello resta offerto. Al 7 la persona lo sceglie e il browser osserva i controlli degli ordini. Daodan riapre la sola domanda sul pannello e conserva la classificazione del negozio, le cui prove sono invariate.

La proposta preferisce una sola corsa in avanti. **Le quattro valutazioni del passo 4 restano dove sono. Dopo il 4 soltanto l’esecuzione del passo 7 porta prove che una domanda non aveva. Si riesaminano da zero le sole domande toccate da quelle prove.** Il consolidamento della mappa avviene all’8. La [variante a due passate](ia-due-passate.md) rimane un termine di confronto.

1. [Quando si chiede una revisione](#1-quando-si-chiede-una-revisione)
2. [Quali domande si riaprono](#2-quali-domande-si-riaprono)
3. [Proprietà dei dati e viste](#3-proprietà-dei-dati-e-viste)
4. [Prima e dopo Kiri](#4-prima-e-dopo-kiri)
5. [Grafo, sintesi e sicurezza](#5-grafo-sintesi-e-sicurezza)
6. [Dialogo tramite Mukade](#6-dialogo-tramite-mukade)
7. [Il pannello ordini di Cedar](#7-il-pannello-ordini-di-cedar)
8. [Casi di accettazione e misure](#8-casi-di-accettazione-e-misure)

## 1. Quando si chiede una revisione

Un checkpoint è un controllo all’interno di un passo già selezionato. Può chiudersi senza chiamare il modello. Ogni compito ha un contratto, un perimetro di prove e un criterio di utilità propri.

```text
1 → 2 → 3 → 4                   Strumenti e valutazioni di oggi su UI, avviabilità, stack e host
            ↓
            5 → 6               Strumenti. Al 6 resta la sola classificazione delle forme d’ingresso
                ↓
                7               Piano con le risposte del 4 → Kiri → riesame delle domande toccate
                ↓
                8               Regole e grafo → sintesi e schede
                ↓
                9               Controllo deterministico delle dipendenze
```

| Passo | Cosa produce o usa nella corsa completa | Intervento IA proposto |
| --- | --- | --- |
| 1 · Elenco file | Inventario ed esclusioni | Nessuno |
| 2 · Lettura codice | File leggibili, simboli, copertura e lacune | Nessuno |
| 3 · Stack | Dichiarazioni, strumenti, versioni e tecnologie | Nessuno |
| 4 · Moduli e interfacce | Struttura dei moduli, piano preliminare e tecnologie per modulo | Le quattro valutazioni di oggi su UI, avviabilità, stack e host. Nessun cambiamento |
| 5 · Collegamento chiamate | Indici disponibili, riferimenti e chiamate risolte | Nessuno |
| 6 · Punti di ingresso | Pagine, rotte, gestori e indice del 5 se disponibile | Solo la classificazione, già esistente, delle forme d’ingresso sconosciute |
| 7 · Avvio e osservazione | Piano, scelte, esiti, controlli raggiunti e tracce | Prima di Kiri, compito `commands` se utile. Dopo Kiri, sole domande toccate dai nuovi riscontri |
| 8 · Grafo | Collegamenti determinati dal codice e percorsi numerati | Regole candidate e sintesi dei flussi dimostrabili |
| 9 · Dipendenze | Inventario grezzo, catalogo locale, verdetti e copertura | Nessuno |

### 1.1 Perché non attendere il 6

**Esempio.** Un modulo di Cedar dichiara un pacchetto per le traduzioni e lo usa in un solo file. L’indice del 5 elenca quel file. È un fatto dello strumento. Una regola lo incrocia con la dichiarazione senza chiedere nulla al modello.

Nel [registro](../../../daodan/core/pipeline/__init__.py) i lettori dei passi 5 e 6 non richiedono `ui.json`, `runnable-box.json`, `stack-review-box.json` o `hosts-box.json`. Rimandare le quattro valutazioni al 6 non romperebbe nulla. Non darebbe però a nessuna delle quattro una prova che oggi le manca.

| Compito | Chi legge la risposta | Che cosa aggiungono i passi 5 e 6 |
| --- | --- | --- |
| `stack_review` | `technologies.reviewed_modules`, in lettura | L’indice del 5 elenca i file che usano un pacchetto installato (`engine_pass.indexed_dependencies`, già letto da `technologies.runtime_stack`). È un incrocio deterministico, da provare a parte come regola. Le rotte del 6 non riguardano la domanda. |
| `hosts` | `technologies.runtime_stack`, in lettura | Nulla. La domanda invia sei campi per riga. L’espressione e il valore della variabile, che deciderebbero un indirizzo dinamico, non nascono al 5 né al 6. |
| `runnable` | `module_commands.ensure`, all’inizio del 7 | Gli ingressi del 6 entrano già nella riga del modulo (`commands.entries`, al più `ENTRY_ITEMS`). Se la cambiano, il record scade e il pianificatore richiede `runnable` prima del piano. |
| UI | `script_discovery.proposed` e `dynamic.app`, al 7 | Pagine e gestori potrebbero distinguere un’app web dalla documentazione. Non è misurato. Per una finestra desktop il 6 non porta nulla. |

Dopo il 4, quindi, l’unica fonte di prove che una domanda non aveva è l’esecuzione: l’esito di un avvio, i controlli raggiunti, le chiamate osservate. Il riesame parte da lì.

La seconda richiesta di `runnable` esiste già e la proposta non la estende. Va contata sui progetti reali. Va anche verificato che le pagine del 6 non tolgano un processo d’avvio dai primi `ENTRY_ITEMS` ingressi della riga.

### 1.2 Analisi parziali e risultati già validi

**Esempio.** Una richiesta termina al 6. Daodan mostra le valutazioni del 4. Nessuna domanda si riapre, perché nessun progetto è stato eseguito.

| Situazione | Regola |
| --- | --- |
| La selezione termina prima del 7 | Nessun riesame. Valgono le risposte del 4. Mai una chiamata al 5. |
| Il 7 è selezionato con `run_commands=none` o senza attività scelte | Nessuna osservazione nuova, quindi nessun riesame. Il compito `commands` resta com’è. |
| Si riprende dal 7 o dall’8 | Leggere le risposte del 4 e la vista del 7 ancora valide entro il perimetro, altrimenti conservare i fatti disponibili e dichiarare la lacuna. Nessun recupero implicito di passi esclusi. |
| Il 5 o il 6 falliscono | Rispettare `AFTER_FAILURE` e la selezione. Se il 7 parte, il piano ha le risposte del 4. Nessun errore abilita un nuovo avvio. |
| Il 7 fallisce o la persona annulla | Riesaminare solo con osservazioni complete e attribuibili. Altrimenti restano le risposte del 4. |
| IA disabilitata o nessun profilo applicabile | Nessuna inferenza e nessuna lettura di vecchie valutazioni come fatti. Gli strumenti conservano il proprio perimetro. |

Il riesame vive dentro il passo 7, dopo l’osservazione. [`analysis.Session.invoke`](../../../daodan/core/analysis.py) passa a `pipeline.execute` un passo per volta. Il punto di riesame non dipende dalla selezione degli altri passi, quindi la stessa regola vale per l’esecuzione in blocco e passo per passo. Nessun flag deciso dal modello.

Distinguere nel journal ciò che ha prodotto lo strumento da ciò che ha risposto il modello. Restano un’unica sequenza di passi, un solo avanzamento del piano e le condizioni esistenti di `pipeline_complete`. Nessun reset del piano, nessuna seconda sessione.

### 1.3 Contratti e decisioni da aggiornare

La direzione delle dipendenze è compatibile con [`Registry` e `daodan/analysis/v1`](../pipeline-contract.md). Non si aggiungono passaggi all’indietro, input futuri, comandi del chiamante o dati del progetto ai messaggi di controllo. La disponibilità delle prove è limitata a quanto il proprietario ha pubblicato per quell’analisi.

L’[ADR sui profili](../../adr/2026-12-23-run-configured-ai-profiles-across-non-mechanical-pipeline-steps.md) vieta chiamate ai passi 1, 2, 3, 5 e 9 e colloca i classificatori in `FindModules.run`. Il [contratto UI](../../adr/2026-12-27-let-a-ui-model-speak-only-for-the-interfaces-it-names.md) descrive un pacchetto 1–4. La proposta lascia intatte entrambe le decisioni. Il passo 7 chiama già il modello per il compito `commands` e per `module_commands.revise`. Il riesame dopo l’osservazione si aggiunge lì. La [nuova decisione](../../adr/2026-12-27-review-new-evidence-in-one-forward-analysis.md) è proposta. Gli ADR accettati restano in vigore.

## 2. Quali domande si riaprono

**Esempio.** Un’esecuzione osserva per la prima volta il controllo «Apri ordine» nel pannello di Cedar. Può cambiare la classificazione dell’interfaccia. A parità di prove su stack e destinazioni, le altre domande sullo stesso modulo restano chiuse.

L’unità di riuso è la coppia **soggetto e domanda**. Per esempio, «quale interfaccia espone il modulo?» e «il modulo è avviabile autonomamente?» hanno fonti e risposte distinte. Ogni compito esplicita quali cambiamenti possono incidere sul giudizio.

1. **Individuare i soggetti.** Dopo l’osservazione incrociare deterministicamente fonti, appartenenze e riferimenti. Includere anche i soggetti appena emersi e le domande rimaste senza dati sufficienti. Non limitarsi agli identificativi già presenti nelle risposte IA.
2. **Confrontare le prove.** Calcolare per ogni domanda l’impronta delle prove pertinenti ordinate e della loro copertura. Riaprire in caso di prima ammissibilità, aggiunta, rettifica, rimozione, cambio di attribuzione o perdita di validità di una fonte. Includere i soggetti collegati se la prova è condivisa.
3. **Risolvere prima con gli strumenti.** Se una relazione è determinabile con gli identificativi disponibili, registrarla direttamente. Un fatto osservato che chiude la domanda si registra senza chiedere: un avvio riuscito, un controllo raggiunto. Con prove insufficienti conservare la lacuna. Le sole variazioni di orario, numero di esecuzioni o ordine di serializzazione non giustificano inferenza.
4. **Rivalutare da zero.** Per ogni domanda selezionata fornire tutte le prove pertinenti ancora valide dal passo 1 al 7, comprese quelle statiche dei passi 5 e 6 e quelle contrarie. Tenere fuori il verdetto precedente, la sua motivazione e la cronologia della conversazione. Segnalare le osservazioni ottenute a seguito di una proposta IA. Il modello non vede il giudizio da confermare.
5. **Confrontare dopo la risposta.** Daodan verifica citazioni e identità, confronta il giudizio con il precedente, applica il contratto del proprietario e registra il motivo della differenza. Una risposta recente da sola non prevale. Nessuna domanda si riapre a causa del proprio testo generato.

**Esempio.** Un riferimento condiviso passa dal modulo A al modulo B. Daodan riesamina l’attribuzione per entrambi, anche se il file referenziato è identico. Se la nuova prova smentisce il solo supporto della risposta precedente, quel giudizio cessa subito di essere applicabile, anche quando il modello non risponde.

Ogni compito mantiene il legame fra domanda e fonti usate, comprese le assenze rilevanti. Se i confini sono incerti, estendere il confronto dei fatti ai soggetti candidati. Una prova ritirata invalida il giudizio sostenuto solo da quella prova. Una nuova inferenza richiede comunque una domanda aperta e una base verificabile.

Il riesame indipendente riduce l’influenza dei giudizi precedenti. Non garantisce una risposta esatta o stabile. Il §8 misura anche i casi persi dalla selezione delle domande.

## 3. Proprietà dei dati e viste

**Esempio.** Al 4 Daodan classifica il negozio. Dopo Kiri si aggiunge la risposta sul pannello. Al passo 8 la vista comprende entrambe le interfacce. La schermata del piano eseguito continua a mostrare esattamente ciò che era stato scelto prima dell’avvio.

Le risposte del passo 4 restano nei record dei rispettivi compiti: `ui.json`, `runnable-box.json`, `stack-review-box.json` e `hosts-box.json`, scritti da `ensure` come oggi. Il riesame non li riscrive e non riscrive le dichiarazioni native di un passo precedente. Ogni risposta ha così una sola fonte: il record del compito per la valutazione del 4, la vista del 7 per ciò che il riesame aggiunge o corregge.

I produttori deterministici possono completare i propri prodotti come previsto dal [contratto di proprietà](../../adr/2026-12-22-run-independent-checks-within-the-selected-analysis-steps.md). Per esempio, `modules.ensure_graph` può completare il grafo dei moduli con i collegamenti del 5 e del 7.

### 3.1 Come si pubblica una vista

Il nome `review-7.json` indica un possibile registro locale versionato. Rappresenta la **vista cumulativa** al momento della pubblicazione. Contiene le sole voci riesaminate e rimanda alle risposte invariate del 4 tramite identificativi immutabili, senza duplicare i dati.

| Elemento | Contenuto minimo |
| --- | --- |
| Identità della vista | Versione del formato, analisi, revisione, passo, perimetro, predecessore valido e copertura effettiva |
| Identità della domanda | Soggetto stabile, compito, domanda, versione, fonti e impronta delle prove pertinenti |
| Giudizio | Proposta controllata, stato, riferimenti, limiti, origine, causa di ricalcolo o di riuso |
| Applicazione | Effetto ammesso dal dominio, eventuale conflitto, esito precedente per il confronto locale, consumatori interessati |
| Stato del turno | Esito dell’invocazione e misure del §6, senza segreti |

Il lettore sceglie l’ultima risposta **valida, già pubblicata e autorizzata** fino al punto di consumo. Per pianificare gli avvii del 7 il limite sono i record del 4, anche se sul disco esiste una vecchia vista del 7. Il riesame riceve le nuove osservazioni e scrive per l’8. La sicurezza del 9 legge sempre i soli fatti grezzi. Con IA disabilitata il lettore ignora ogni risposta IA, incluse regole del modello, valutazioni e comandi di analisi precedenti.

Pubblicare atomicamente dopo la convalida. Conservare i giudizi indipendenti ancora validi. Una ritrattazione o una prova scaduta deve oscurare la vecchia voce, senza recuperarla da una vista anteriore. Un errore non riabilita una risposta invalidata. Durante un’interruzione resta leggibile l’ultima vista coerente con le fonti attuali.

### 3.2 Quando il riuso è valido

**Esempio.** Un profilo remoto rimane configurato con lo stesso nome. Se non è possibile verificare la revisione del servizio, Daodan non presume che una risposta prodotta in un’altra analisi sia ripetibile.

Tenere separata l’identità della vista dalla chiave di riuso della singola risposta. Quest’ultima comprende prove e copertura pertinenti, istruzione, contratto, schemi di richiesta e risposta, versione del validatore, politica di mascheratura, limiti e impronta non segreta del profilo. Un cambio di contratto o profilo invalida il riuso anche a prove uguali. Per un endpoint privo di revisione stabile limitare il riuso alla stessa analisi e configurazione. Una nuova esecuzione senza nuovi fatti resta fuori dalla chiave.

- `FindModules.fresh` resta com’è e controlla i record dei quattro compiti. La vista del 7 non entra nella validità del passo 4.
- `ui_context._inputs_digest` e `delegated_tasks.digest` da soli non verificano l’intero contratto proposto. Uno stato `ran` non basta. Nessuna lettura implicita di vecchi file come ripiego.
- La presenza di `project_rules` in `consolidate_links` non prova che le regole del modello siano ancora applicabili. Separare le regole della persona, verificare gli input e invalidare i soli collegamenti, percorsi e schede dipendenti.
- Una variazione di una descrizione può migliorare la vista senza invalidare il piano. Se cambia l’attribuzione di un risultato già consumato, mantenere la storia, segnare la verifica pendente e applicare la rettifica soltanto alle interpretazioni successive compatibili.

### 3.3 Responsabilità del codice

| Responsabile | Contratto |
| --- | --- |
| `RunAndObserve` e `dynamic` | Offrire il punto di riesame dopo l’osservazione, con la stessa regola in blocco e passo per passo. Nessun secondo giro di Kiri. |
| Compito di dominio | Definire soggetti, dipendenze, condizioni di attivazione, dati ammessi, schema, istruzioni, turni, convalida ed effetto dell’astensione. Riusare `given`, `asked`, `check` ed `ensure` dove presenti. |
| Lettore delle viste | Risolvere l’ultima valutazione ammessa, mantenere la provenienza e fornire la stessa proiezione a piano, App, CLI, export e MCP. Oggi più moduli leggono i record direttamente (`module_commands`, `dynamic.app`, `pipeline.plan`, `script_discovery`, `visual`) e `technologies.reviewed_modules` li sovrappone già in lettura. |
| `delegated_tasks.run` e `engines.py` | Eseguire un turno comune tramite Mukade con controllo delle cause e delle misure. |
| `ui_context._EngineUIModel` | Adattare le prove al rilevatore. Tenere `daodan.ui` indipendente da `daodan.core`. |
| `graph_consolidation.py` e consumatori | Convalidare le regole e usare percorsi esistenti per la sintesi. La costruzione del grafo resta affidata al codice. |

## 4. Prima e dopo Kiri

**Esempio.** Il rilevatore del 4 non ha nominato il pannello. Il suo avvio dichiarato resta nel piano. Se la persona non lo sceglie, al 7 nessuna prova nuova lo riguarda. La domanda resta chiusa e l’interfaccia attende verifica. Nessun avvio si presume eseguito.

| Momento | Input e responsabilità | Risultato |
| --- | --- | --- |
| All’inizio del 7, prima di Kiri | `RunAndObserve.discover_commands`, `script_discovery.assist` e `module_commands.ensure` usano le risposte del 4 e la base dei comandi dichiarati. `module_commands.ensure` richiede `runnable` solo se gli ingressi del 6 ne hanno cambiato la riga, come oggi. | Piano candidato. Nessuna domanda nuova prima di Kiri. |
| Selezione e avvio | `script_discovery.proposed`, `pipeline.plan` e `dynamic.app.plan` ricevono le stesse risposte. Congelare riferimenti e scelte del piano eseguito. | Kiri esegue soltanto le attività ammesse. Registrare esiti e osservazioni con la loro identità. |
| Dopo l’osservazione | Usare diagnostica mascherata, esiti attribuibili, tracce e `observed-controls.json`. Coordinare `module_commands.revise` con le richieste già fatte. | Aggiornare le sole valutazioni interessate nella vista del 7, destinata all’8. Un eventuale comando corretto resta `proposto`. |

Il passo 7 conserva la politica di esecuzione, `run_commands=none`, le scelte della persona, le regole su host e autenticazione. Ogni nuovo comando del modello o rettifica richiede [selezione umana](../../adr/2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md). Una revisione non provoca un secondo giro di Kiri. Non si può osservare durante la stessa corsa ciò che solo una nuova esecuzione renderebbe raggiungibile.

**Esempio.** Un verdetto `kind: cli` e `runnable: false` può oggi produrre `box_module_inconsistent` in `runnable.check`, mentre `runnable.units` esclude il modulo comunque. La proposta conserva il candidato e il motivo del conflitto. I test per il modulo restano una decisione distinta.

Questa protezione richiede una modifica a `runnable.units` e ai suoi consumatori. Un’esclusione richiede una classificazione coerente e completa. Una risposta UI vuota o parziale non toglie un avvio omesso ([già così](../../adr/2026-12-27-let-a-ui-model-speak-only-for-the-interfaces-it-names.md)). Una menzione di host non prova una connessione né autorizza il traffico. Nessuna risposta può cambiare una versione scelta dagli strumenti.

## 5. Grafo, sintesi e sicurezza

**Esempio.** Il browser invia una richiesta per un ordine e il codice registra una rotta compatibile. La mappa può citare entrambi i fatti. L’esecuzione di uno specifico gestore sul server richiede una prova ulteriore.

La **revisione** verifica, amplia o corregge una conclusione su un soggetto. La **sintesi** descrive responsabilità e percorsi dimostrabili nella vista stabilizzata. Hanno contratti diversi. Anche se nessuna classificazione cambia, può esserci un nuovo percorso da sintetizzare.

Oggi `flows.py`, `graph_consolidation.py` e `flow_paths.py` non leggono nessuna delle quattro valutazioni. La vista del 7 cambia quindi ciò che Daodan mostra sui moduli, non gli archi. Il §8 conta quante correzioni cambiano qualcosa che la persona vede.

| Ordine | Funzione di [`graph_consolidation.py`](../../../daodan/core/graph_consolidation.py) | Vincolo |
| --- | --- | --- |
| 6, con gli ingressi disponibili | `classify_entry_shapes` | Proporre regole per forme sconosciute. Registrare prove ed esito per evitare la ripetizione interna a `consolidate_links` a input invariati. |
| 8, prima di `AssembleGraph.routes` | `consolidate_links` | Proporre regole. `flows.validate_rules` e il codice dei collegamenti ne controllano l’effetto e costruiscono gli archi. |
| 8, dopo la costruzione del grafo | `consolidate_system_map` | Citare passi numerati di una scheda verificata da `flow_paths.record`. Convalidare mappa e verifiche pendenti. |
| 8, dopo la mappa | `consolidate_cards` | Verificare schede di flusso e di codice prima di pubblicarle. |

Un modello non scrive [archi, provenienza o grado di certezza](../../adr/2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md). La sintesi non riapre la costruzione del grafo. Una relazione necessaria ma assente rimane una lacuna. Nella modalità proposta `App._follow` registra la vista disponibile senza rilanciare automaticamente `link()`, `map()` o `consolidate_cards()`.

Il 9 determina le vulnerabilità dai fatti grezzi e dal catalogo locale. Alla presentazione Daodan associa deterministicamente inventario, esclusioni, `modules.json`, `sem_coverage`, `flow-links.json` e `security.json` usando identità verificabili. Un’associazione incerta resta aperta. Nessuna chiamata dopo l’8 e nessun decimo passo.

## 6. Dialogo tramite Mukade

**Esempio.** Un file di Cedar contiene un segreto riconoscibile dal percorso. Il compito vuole inviarne dieci righe. Daodan controlla il file con il percorso prima di estrarre le righe e blocca il turno se la protezione fallisce.

### 6.1 Un turno condiviso

La proposta mantiene `ask(system, schema, text)` per testo semplice. Quando il contenuto dipende dal percorso, il chiamante fornisce all’esecutore segmenti ordinati con percorso locale, contenuto completo e intervallo richiesto, prima di concatenare o tagliare. Un percorso necessario mancante blocca l’invio. Il percorso assoluto rimane locale.

1. Il compito seleziona prove e identificativi, prepara istruzioni di sistema fidate e uno schema di risposta chiuso. I dati del progetto, compresi nomi, commenti e log, restano dati non fidati.
2. L’esecutore maschera ogni fonte con il relativo percorso, applica i ritagli e i limiti, assembla il messaggio e verifica di nuovo l’intero pacchetto. Ripete i controlli a ogni turno. Nella richiesta entrano solo dati pertinenti e consentiti.
3. Il motore invoca esclusivamente `mukade ask --json`, in isolamento, senza strumenti o accesso diretto al progetto. Passa lo schema una volta. Delega al trasporto la sola politica di ritentativo transitorio. Controlla l’annullamento prima, durante e dopo la chiamata e durante l’attesa fra tentativi.
4. `engines._ask_outcome` interpreta la busta `mukade.ask/1`. L’esecutore controlla errore e troncamento **prima** di estrarre o interpretare il JSON applicativo, incluso `answer_of`. Solo una risposta integra supera il controllo strutturale e passa al validatore del compito.
5. Il chiamante riceve un oggetto controllato o `None`. Un esito locale separato conserva causa, misure e riferimenti del turno. I messaggi di avanzamento non devono esporre contenuto, chiavi o risposte grezze.

**Esempio.** Mukade restituisce un testo che comincia con `{"ok":true}` e indica `truncated=true`. Daodan scarta l’intero turno anche se il primo oggetto è leggibile. Nessun elemento di quel turno diventa un risultato o alimenta la cache.

Oggi `_ask_outcome` può già segnalare `truncated`. La proposta rende il blocco obbligatorio per `delegated_tasks.run` e la sua `invoke`, `graph_consolidation._ask_json` e `ui_context._EngineUIModel`. Conserva le segnalazioni specifiche già emesse e uniforma la causa del turno. Anche l’adattatore UI riceve `cancelled` e `retry_on_transient`.

### 6.2 Domande successive e misure

**Esempio.** Il modello chiede la prova `r5` offerta nella domanda. Daodan la trova nell’indice e la aggiunge al turno successivo. Una seconda richiesta identica senza nuove prove chiude il dialogo con la lacuna residua.

Il [protocollo del compito](../../architecture/services/ai-task-protocol.md) e la [proposta di chiamata comune](../../adr/2026-12-27-share-structured-model-calls-across-analysis-tasks.md) distinguono trasporto e decisione. Il compito sceglie se ammettere una proposta, un’astensione o una richiesta di contesto. Daodan verifica che il riferimento sia offerto, valido e non già esaurito. Il modello non apre file, non seleziona versioni e non ottiene nuovi permessi. Il compito termina con risposta conclusiva, nessuna nuova prova, annullamento o esaurimento di un limite. Definire prima della chiamata turni, dimensioni, durata e costi consentiti. Se un limite obbligatorio non è applicabile, segnalare il blocco.

Un tentativo transitorio ripete la stessa richiesta entro il budget. Un nuovo turno contiene prove o un errore di validazione utile previsto dal compito. Nessuna ripetizione automatica per troncamento o per ottenere una decisione diversa.

| Dati locali | Regola proposta |
| --- | --- |
| Identità | Analisi, checkpoint, compito, contratto, modalità, domanda, turno, tentativo e impronte delle prove. |
| Causa | Distinguere disabilitato, non disponibile, input trattenuto, annullato, scaduto, errore motore, troncato, invalido, astensione ed esito valido. |
| Misure | Propagare da `_ask_outcome` token di ingresso e uscita, importo, valuta o unità e durata del fornitore se presenti. Misurare separatamente il tempo trascorso con orologio monotono. Il timeout configurato è un limite. |
| Rendiconto | Contare tutti i tentativi anche falliti. Distinguere dati ignoti da zero e totali parziali da totali completi. Un riuso non addebita di nuovo l’inferenza originaria. |

## 7. Il pannello ordini di Cedar

**Esempio.** Cedar dichiara `s1` in `apps/shop` e `s2` in `apps/admin`. Al 4 il rilevatore ha nominato soltanto il negozio. La persona sceglie anche `s2`. Il browser osserva due controlli nella pagina degli ordini. Quella osservazione riapre la domanda sul tipo di interfaccia del pannello.

I JSON sono esempi fittizi di contratti applicativi proposti. La radice dell’app e la directory di lavoro dell’avvio sono campi distinti. ID, fonti originali e revisione restano sotto il controllo di Daodan.

### 7.1 Risposta del passo 4

Al 4 il rilevatore riceve il pacchetto di oggi, costruito sui passi 1–4 (`ui_context.build_packet`). La sua risposta sta in `ui.json` e nomina `apps/shop` come app web. Il contratto non cambia. Con la protezione del §4 l’assenza di `apps/admin` nella risposta non toglie `s2` dal piano.

### 7.2 Riesame mirato dopo Kiri

**Esempio.** La persona seleziona il pannello. Il browser osserva «Apri ordine» e «Filtra ordini» nella pagina prevista. Sul negozio non è emerso alcun fatto nuovo.

**Istruzione.** Verifica il tipo di interfaccia e il riferimento all’avvio. Distingui un’applicazione dalla documentazione e da un ambiente di prova. Cita le prove determinanti. Se manca un riscontro, chiedi una delle prove offerte oppure dichiara l’incertezza.

**Prima richiesta di Daodan**

```json
{
  "contract": "ui.review/v1",
  "question": "q7",
  "subject": {"id": "admin", "root": "apps/admin"},
  "evidence": [
    {"id": "e1", "step": 4, "start": "s2", "cwd": "apps/admin", "surface": "web"},
    {"id": "e2", "step": 6, "module": "admin", "page": "/orders", "handler": "OrderPanel"},
    {"id": "e7", "step": 7, "start": "s2", "page": "/orders", "controls": ["Apri ordine", "Filtra ordini"]}
  ],
  "available": [{"ref": "r5", "kind": "indexed_reference", "symbol": "OrderPanel"}]
}
```

A riaprire la domanda è la sola osservazione `e7`. Le prove statiche dei passi 4 e 6 entrano come contesto.

**Richiesta di contesto del modello**

```json
{
  "question": "q7",
  "status": "need_context",
  "requests": [{"ref": "r5", "reason": "distinguish_app_from_docs"}]
}
```

Daodan verifica che il riferimento sia offerto e appartenga al modulo. Il secondo turno ripete i fatti necessari e aggiunge il riferimento del 5.

**Seconda richiesta di Daodan**

```json
{
  "contract": "ui.review/v1",
  "question": "q7",
  "subject": {"id": "admin", "root": "apps/admin"},
  "evidence": [
    {"id": "e1", "step": 4, "start": "s2", "cwd": "apps/admin", "surface": "web"},
    {"id": "e2", "step": 6, "module": "admin", "page": "/orders", "handler": "OrderPanel"},
    {"id": "e3", "step": 5, "symbol": "OrderPanel", "references": ["orders.open", "orders.filter"]},
    {"id": "e7", "step": 7, "start": "s2", "page": "/orders", "controls": ["Apri ordine", "Filtra ordini"]}
  ],
  "available": []
}
```

**Risposta del modello**

```json
{
  "question": "q7",
  "status": "proposal",
  "subject": "admin",
  "field": "kind",
  "value": "app",
  "start": "s2",
  "evidence": ["e1", "e3", "e7"]
}
```

Il validatore risolve radice, pagina, simbolo e avvio. Solo adesso Daodan confronta il giudizio con il record del 4, che sul pannello non diceva nulla. La vista del 7 aggiunge la classificazione del pannello e rimanda alla valutazione invariata del negozio, senza averla richiesta di nuovo.

Il tipo rimane un’interpretazione. Per costruire un bersaglio UI servono anche tecnologia, superficie e comando verificati secondo il contratto nativo. Se il 4 avesse proposto un altro tipo, il validatore registrerebbe correzione o conflitto e preserverebbe il piano realmente eseguito. Un accordo non aumenta da solo la certezza.

**Esempio.** Se due avvii di Cedar competono per la stessa radice normalizzata `.`, l’App può selezionare un’alternativa. Non può certificare che entrambe siano state esplorate nella stessa selezione.

Oggi `dynamic.app.chosen` e `_picked` riducono la selezione degli avvii a una voce per radice. Il piano riflette questa scelta. Due nomi di app nel prompt non risolvono la collisione. Per distinguerle occorrerebbe prima propagare un’identità di avvio comune a piano, selettore, esecuzione, tracce e osservazioni. Fino ad allora l’attribuzione ambigua resta aperta.

### 7.3 Consolidamento del passo 8

**Esempio.** Il grafo del pannello dimostra che l’azione memorizza l’ordine selezionato. Il browser ha anche inviato una richiesta al servizio ordini. La sola registrazione della rotta sul server non prova quale gestore abbia risposto.

**Istruzione.** Descrivi il percorso dimostrabile della scheda usando soltanto i numeri forniti e i dati scambiati. Distingui l’effetto locale, la richiesta osservata e la dichiarazione della rotta. Indica quale verifica resta aperta. Se il percorso è discontinuo o manca l’effetto, dichiaralo irrisolto.

**Richiesta di Daodan**

```json
{
  "contract": "ui.consolidation/v1",
  "question": "q8",
  "card_id": "c1",
  "subject": "admin",
  "steps": [
    {"n": 1, "parent": null, "type": "chiama", "label": "Seleziona ordine"},
    {"n": 2, "parent": 1, "type": "scrive", "target": "store:selected_order", "end": "effetto"}
  ],
  "evidence": [
    {"id": "e4", "kind": "observed_request", "start": "s2", "request": "GET /orders/42"},
    {"id": "e5", "kind": "declared_route", "route": "GET /orders/{id}", "handler": "orders.read"}
  ]
}
```

**Risposta finale**

```json
{
  "question": "q8",
  "status": "proposal",
  "card_id": "c1",
  "name": "Selezione di un ordine",
  "area": "amministrazione",
  "types": ["ui_ux"],
  "steps": [1, 2],
  "data": ["Identificativo ordine", "Ordine selezionato"],
  "open_checks": [{"evidence": ["e4", "e5"], "missing": "server_execution"}]
}
```

L’adattatore separa i controlli pendenti dalla decisione per `flow_paths.record`. Daodan risolve i numeri nella scheda della stessa revisione, controlla continuità, dati per tratto ed effetto terminale. Ricostruisce gli archi dagli originali. Se manca l’effetto, la decisione resta irrisolta. Le prove `e4` ed `e5` non creano un arco verso il gestore. Scambiare le risposte fra `q7` e `q8`, citare un numero estraneo o inviare `links`, `from`, `to` o un grado di certezza fa fallire la validazione.

## 8. Casi di accettazione e misure

Questi casi definiscono il lavoro di verifica per una futura implementazione.

| Caso | Esito atteso |
| --- | --- |
| Corsa completa in blocco e con `Session.invoke` | Al 4 le stesse chiamate di oggi. Un solo punto di riesame, dopo l’osservazione. Nessun reset del piano o seconda chiusura. |
| Selezione che termina prima del 7, oppure `run_commands=none` | Nessun riesame. Mai una chiamata al 5. |
| Ingressi del 6 che cambiano la riga di `runnable` | Al più la richiesta già prevista da `module_commands.ensure`. Nessun processo d’avvio esce dalla riga per far posto alle pagine. Nessuna domanda nuova prima di Kiri. |
| Tutte le prove restano invariate | Zero nuove inferenze per le stesse domande. I nuovi compiti di sintesi si misurano separatamente. |
| Prova cambiata, rimossa o trasferita | Riaprire le sole domande interessate, inclusi i soggetti collegati. Nessun vecchio giudizio nel messaggio. |
| Piano prima di Kiri, vecchia vista del 7 presente sul disco | Usare i record del 4. Nessun avvio escluso per omissione. |
| Esito del 7 suggerisce un diverso comando | Aggiornare la vista per l’8. Zero rilanci automatici. Un’eventuale rettifica resta `proposto`. |
| Due applicazioni con radici diverse oppure stessa radice | Verificare singolarmente le prime. Dichiarare l’ambiguità della seconda configurazione. |
| Interruzione, risposta parziale o profilo cambiato | Nessuna pubblicazione incoerente. Conservare solo i giudizi indipendenti ancora validi. |
| IA disabilitata con vecchi file IA presenti | Zero inferenze e nessun effetto di vecchie proposte, filtri, regole o schede. Kiri resta disponibile secondo le scelte. |
| Segreto riconoscibile dal percorso, risposta troncata con prefisso valido, annullamento durante l’attesa | Rispettivamente blocco dell’invio, scarto dell’intero turno, nessun nuovo tentativo. Stessa gestione in ogni adattatore. |
| Arco inventato, percorso discontinuo o identità di dipendenza incerta | Nessuna relazione promossa senza prova. Nessuna inferenza al 9 o dopo la chiusura. |

### 8.1 Come decidere

**Esempio.** Un avvio omesso dal primo piano viene scoperto soltanto grazie alle prove del 7. La revisione può migliorare la mappa, ma non può fornire nella stessa corsa l’osservazione dell’app mancante. Il confronto deve contare anche questa perdita.

Prima dell’inferenza fissare revisioni, etichette indipendenti, profili, budget, autorizzazioni e criteri di arresto. Usare gli stessi strumenti e una base che includa gli incroci deterministici realizzabili. Rieseguire prima le decisioni su prove registrate, poi misurare separatamente le osservazioni ottenute con Kiri.

| Confronto | Domanda |
| --- | --- |
| Solo strumenti e incroci deterministici contro le valutazioni di oggi al 4 | Quali errori vengono davvero corretti e quali nuove conclusioni sono false? |
| Valutazioni al 4 contro le stesse più il riesame dopo l’osservazione | Quante risposte cambiano grazie alle prove dell’esecuzione? Quante di queste cambiano qualcosa che la persona vede? |
| Tutte le domande dopo l’osservazione contro sole domande con prove cambiate | Quante correzioni verificate sfuggono alla selezione e quante oscillazioni a prove invariate si evitano? |
| Corsa in avanti contro due passate a parità di prove e poi di esecuzioni consentite | Quanto vale disporre delle osservazioni future prima di pianificare? Quanti avvii o controlli si perdono senza un secondo giro? |

Misurare per compito e progetto errori presenti, inviati e correggibili, recuperi confermati, nuove omissioni, false aggiunte, false contestazioni e risposte che mutano senza nuovi fatti. Separare classificazione, avviabilità, osservazioni e flussi verificati. Registrare chiamate, tentativi, riusi, token, costo e latenza con la copertura dei dati. Contare a parte esecuzioni Kiri, richieste alla persona e rilanci necessari. Nessun moltiplicatore di costo si assume già misurato.

Nel [campione storico di Stack Review](../../../benchmarks/stack-review/README.md#which-errors-reach-the-model) è arrivato al modello un errore su 132 e nessuno era correggibile. Per D21.2 verificare prima con `received.py` che almeno due progetti compaiano in `possible_wins`. Per altre soglie servono input, etichette, procedura e risultati rieseguibili nel repository.

Per il secondo confronto regola e soglie sono scritte in [run-review](../../../benchmarks/run-review/README.md#decision-rule), prima dei conteggi. La [prima fase](../../../benchmarks/run-review/README.md#result), senza modello, è del 27 dicembre su 18 progetti già eseguiti. Avviabilità e presenza di un’interfaccia le chiude l’esecuzione da sola. Su `stack_review` e `hosts` le esecuzioni registrate non portano prove. Resta una sola domanda per il modello: il tipo di interfaccia. La [seconda fase](../../../benchmarks/run-review/README.md#stage-2), dello stesso giorno su 13 progetti e 39 chiamate al modello Janura, dà 42 risposte giuste, 1 sbagliata e 2 non leggibili. È sospesa per la sua regola (94,9% di risposte leggibili, ne serve il 95%). Anche contando come sbagliate le due non leggibili, l’errore ripetuto resta in un solo progetto, e ne servono due. Con queste prove nessun compito del passo 4 giustifica il prototipo del riesame.

### 8.2 Ordine di adozione

1. Separare la lettura dei record del 4 da quella della vista del 7. Verificare prima i percorsi a IA spenta, parziali e con risultati già validi.
2. Rendere comune il turno Mukade. Provare gli stessi errori nei tre adattatori.
3. Provare Cedar dal piano all’osservazione e alla scheda con risposte registrate. Misurare i confronti del §8.1 anche su progetti senza UI, con più UI e con attribuzioni ambigue.
4. Adottare ogni compito sulla base delle proprie prove. Conservare separati `runnable` e scelta dei test, `hosts` e permessi, `stack_review` e riconoscimento grezzo.

## Riferimenti

- [Roadmap · IA nei nove passi](../../roadmap.md#ia-nei-nove-passi) e [misure del passo 4](../../roadmap.md#come-misurare-il-passo-4)
- [Contratto dei nove passi](../pipeline-contract.md#the-nine-steps) e [inventario delle chiamate](../../architecture/services/ai-touchpoints.md#inventory)
- [Selezione dei comandi](../../../daodan/core/delegated_tasks/module_commands.py) e [piano delle interfacce](../../../daodan/core/dynamic/app.py)
- [Consolidamento del grafo](../../../daodan/core/graph_consolidation.py) e [verifica dei percorsi](../../../daodan/core/flow_paths.py)
