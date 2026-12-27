# Daodan · IA in una sola corsa in avanti

**Specifica proposta · v0.5 · 27 dicembre 2026**

Il confronto parte da [`942ca1e1f`](https://github.com/acaprino/daodan/commit/942ca1e1f) ed è stato riesaminato su [`develop` a `7410bcae0`](https://github.com/acaprino/daodan/commit/7410bcae03d32f0938581ccc68a3857c87851194). Fino alla v0.4 la proposta si chiamava «revisione cumulativa in avanti» e aggiungeva un riesame dopo l’esecuzione. La [misura del 27 dicembre](../../../benchmarks/run-review/README.md) non gli ha trovato un caso, e il riesame è uscito dalla proposta (§1.2). Ciò che resta richiede modifiche al codice. La sua efficacia resta da misurare.

**Esempio.** Cedar dichiara due avvii. Al passo 4 il rilevatore nomina soltanto il negozio. Con la protezione del §3 l’avvio del pannello resta offerto. Al 7 la persona lo sceglie e il browser osserva i controlli degli ordini. Che il pannello abbia un’interfaccia web lo dice l’osservazione: è un fatto dello strumento. Nessuna domanda torna al modello.

La proposta preferisce una sola corsa in avanti. **Le quattro valutazioni del passo 4 si chiedono una volta e restano dove sono. Dopo il 4 nessuna di quelle domande torna al modello: ciò che l’esecuzione chiude lo scrive uno strumento.** Il modello torna all’8 per la sintesi della mappa. La [variante a due passate](ia-due-passate.md) rimane un termine di confronto.

1. [Dove interviene il modello](#1-dove-interviene-il-modello)
2. [Proprietà dei dati](#2-proprietà-dei-dati)
3. [Prima e dopo Kiri](#3-prima-e-dopo-kiri)
4. [Grafo, sintesi e sicurezza](#4-grafo-sintesi-e-sicurezza)
5. [Dialogo tramite Mukade](#5-dialogo-tramite-mukade)
6. [Il pannello ordini di Cedar](#6-il-pannello-ordini-di-cedar)
7. [Casi di accettazione e misure](#7-casi-di-accettazione-e-misure)

## 1. Dove interviene il modello

Ogni compito ha un contratto, un perimetro di prove e un criterio di utilità propri.

```text
1 → 2 → 3 → 4                   Strumenti e valutazioni di oggi su UI, avviabilità, stack e host
            ↓
            5 → 6               Strumenti. Al 6 resta la sola classificazione delle forme d’ingresso
                ↓
                7               Piano con le risposte del 4 → Kiri → fatti osservati, scritti dagli strumenti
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
| 7 · Avvio e osservazione | Piano, scelte, esiti, controlli raggiunti e tracce | Come oggi: compito `commands` prima di Kiri, `module_commands.revise` dopo. Nessuna nuova domanda sulle quattro valutazioni |
| 8 · Grafo | Collegamenti determinati dal codice e percorsi numerati | Regole candidate e sintesi dei flussi dimostrabili |
| 9 · Dipendenze | Inventario grezzo, catalogo locale, verdetti e copertura | Nessuno |

### 1.1 Perché non attendere il 6

**Esempio.** Un modulo di Cedar dichiara un pacchetto per le traduzioni e lo usa in un solo file. L’indice del 5 elenca quel file. È un fatto dello strumento. Una regola lo incrocia con la dichiarazione senza chiedere nulla al modello.

Nel [registro](../../../daodan/core/pipeline/__init__.py) i lettori dei passi 5 e 6 non richiedono `ui.json`, `runnable-box.json`, `stack-review-box.json` o `hosts-box.json`. Rimandare le quattro valutazioni al 6 non romperebbe nulla. Non darebbe però a nessuna delle quattro una prova che oggi le manca.

| Compito | Chi legge la risposta | Che cosa aggiungono i passi 5 e 6 |
| --- | --- | --- |
| `stack_review` | `technologies.reviewed_modules`, in lettura | L’indice del 5 elenca i file che usano un pacchetto installato (`engine_pass.indexed_dependencies`, già letto da `technologies.runtime_stack`). È un incrocio deterministico, da provare a parte come regola. Le rotte del 6 non riguardano la domanda. |
| `hosts` | `technologies.runtime_stack`, in lettura. La restituiscono solo lo strumento MCP dello stack e la riga di comando: la mappa e l’App non la mostrano | Nulla. La domanda invia sei campi per riga. L’espressione e il valore della variabile, che deciderebbero un indirizzo dinamico, non nascono al 5 né al 6. |
| `runnable` | `module_commands.ensure`, all’inizio del 7 | Gli ingressi del 6 entrano già nella riga del modulo (`commands.entries`, al più `ENTRY_ITEMS`). Se la cambiano, il record scade e il pianificatore richiede `runnable` prima del piano. |
| UI | `script_discovery.proposed` e `dynamic.app`, al 7 | Pagine e gestori potrebbero distinguere un’app web dalla documentazione. Non è misurato. Per una finestra desktop il 6 non porta nulla. |

Dopo il 4, quindi, l’unica fonte di prove che una domanda non aveva è l’esecuzione: l’esito di un avvio, i controlli raggiunti, le chiamate osservate. Il §1.2 dice perché nemmeno quelle giustificano una nuova domanda al modello.

La seconda richiesta di `runnable` esiste già e la proposta non la estende. Va contata sui progetti reali. Va anche verificato che le pagine del 6 non tolgano un processo d’avvio dai primi `ENTRY_ITEMS` ingressi della riga.

### 1.2 Perché non riesaminare dopo l’esecuzione

**Esempio.** Al 4 il pannello di Cedar era giudicato «non si avvia». Al 7 il suo avvio risponde sulla porta. L’avvio stesso chiude la domanda, senza modello. Una pagina che si apre non dice invece se è il prodotto o la sua documentazione: quella resta una domanda di giudizio.

La [prima fase della misura](../../../benchmarks/run-review/README.md#stage-1) ha contato, sugli avvii già registrati di 18 progetti, che cosa l’esecuzione lascia a un modello. Non ha chiamato modelli né eseguito progetti. La [regola di decisione](../../../benchmarks/run-review/README.md#decision-rule) era scritta prima dei conteggi.

| Domanda | Che cosa porta l’esecuzione | Esito |
| --- | --- | --- |
| `runnable` | Un avvio `ready` chiude la domanda da solo. Un avvio fallito non è una prova: 12 delle 15 cartelle con tutti gli avvii falliti appartengono a moduli che il riferimento dice avviabili. | Nessuna domanda per il modello |
| UI, presenza e superficie | Una finestra aperta o una pagina con controlli le chiudono da sole. | Nessuna domanda per il modello |
| UI, tipo (`app`, `docs`, `workbench`) | Contenuto in 13 progetti. Il contenuto non dice a che cosa serve l’interfaccia. | Unica domanda aperta |
| `stack_review` | Un solo progetto conserva le chiamate di un’esecuzione, e nessuna raggiunge un pacchetto dei suoi errori. | Nessuna prova |
| `hosts` | Un solo contatto registrato, senza il file da cui nasce. | Nessuna prova |

Sul tipo di interfaccia la [seconda fase](../../../benchmarks/run-review/README.md#stage-2) ha posto al modello Janura le 15 domande aperte, in 13 progetti, tre volte ciascuna, il 27 dicembre 2026. Le risposte del passo 4 sono giuste 42 volte su 45, sbagliate 1 e non leggibili 2. Per la sua regola la prova è sospesa: 37 chiamate leggibili su 39, ne servivano 38. Anche contando come sbagliate le due non leggibili, l’errore si ripete in un solo progetto, e un prototipo ne chiedeva due. Il riesame non si costruisce.

Dalla misura la proposta tiene tre cose.

- **I fatti osservati sono degli strumenti.** Ciò che l’esecuzione chiude lo scrive lo strumento che lo osserva. Ogni regola si pesa a parte, perché due fatti chiudono più del dovuto: una pagina senza controlli non è un’interfaccia, e anche un sito di documentazione si avvia.
- **Un errore sul tipo resta.** Se il passo 4 sbaglia il tipo di un’interfaccia, la corsa non lo corregge. La risposta cambia quando cambiano gli input del passo 4.
- **La domanda si riapre con prove nuove.** La misura è di un solo modello in un solo giorno, su un input costruito senza Kiri, con una sola domanda su un sito di documentazione e nessuna su un ambiente di prova. Servono esecuzioni che conservino le chiamate o i contatti con il loro file, oppure progetti con più interfacce.

Le due risposte non leggibili nascono da un [difetto di Daodan](../../../benchmarks/run-review/README.md#stage-2), non dal modello: una cartella assoluta nel comando faceva scartare l’intera interfaccia. Ora si perde [solo il comando](../../adr/2026-12-27-let-a-ui-model-speak-only-for-the-interfaces-it-names.md).

### 1.3 Analisi parziali e risultati già validi

**Esempio.** Una richiesta termina al 6. Daodan mostra le valutazioni del 4. Sono le stesse che mostrerebbe dopo una corsa completa.

| Situazione | Regola |
| --- | --- |
| La selezione termina prima del 7 | Valgono le risposte del 4. Mai una chiamata al 5. |
| Il 7 è selezionato con `run_commands=none` o senza attività scelte | Nessuna osservazione nuova. Il compito `commands` resta com’è. |
| Si riprende dal 7 o dall’8 | Leggere le risposte del 4 ancora valide entro il perimetro, altrimenti conservare i fatti disponibili e dichiarare la lacuna. Nessun recupero implicito di passi esclusi. |
| Il 5 o il 6 falliscono | Rispettare `AFTER_FAILURE` e la selezione. Se il 7 parte, il piano ha le risposte del 4. Nessun errore abilita un nuovo avvio. |
| Il 7 fallisce o la persona annulla | Restano le risposte del 4. Uno strumento scrive solo osservazioni complete e attribuibili. |
| IA disabilitata o nessun profilo applicabile | Nessuna inferenza e nessuna lettura di vecchie valutazioni come fatti. Gli strumenti conservano il proprio perimetro. |

Il passo 7 non riceve un punto nuovo. [`analysis.Session.invoke`](../../../daodan/core/analysis.py) passa a `pipeline.execute` un passo per volta, e l’esecuzione in blocco e quella passo per passo restano uguali. Distinguere nel journal ciò che ha prodotto lo strumento da ciò che ha risposto il modello. Restano un’unica sequenza di passi, un solo avanzamento del piano e le condizioni esistenti di `pipeline_complete`.

### 1.4 Contratti e decisioni

La direzione delle dipendenze è compatibile con [`Registry` e `daodan/analysis/v1`](../pipeline-contract.md). Non si aggiungono passaggi all’indietro, input futuri, comandi del chiamante o dati del progetto ai messaggi di controllo. La disponibilità delle prove è limitata a quanto il proprietario ha pubblicato per quell’analisi.

L’[ADR sui profili](../../adr/2026-12-23-run-configured-ai-profiles-across-non-mechanical-pipeline-steps.md) vieta chiamate ai passi 1, 2, 3, 5 e 9 e colloca i classificatori in `FindModules.run`. Il [contratto UI](../../adr/2026-12-27-let-a-ui-model-speak-only-for-the-interfaces-it-names.md) descrive un pacchetto 1–4. La proposta lascia intatte entrambe le decisioni. Non aggiunge chiamate al passo 7, che chiama già il modello per il compito `commands` e per `module_commands.revise`. La [nuova decisione](../../adr/2026-12-27-ask-the-step-4-questions-once-in-one-forward-analysis.md) è proposta. Gli ADR accettati restano in vigore.

## 2. Proprietà dei dati

**Esempio.** Al 4 Daodan classifica il negozio. Al 7 il browser osserva il pannello. La risposta sul negozio resta in `ui.json` com’era. L’osservazione del pannello sta nei record del passo 7. La schermata del piano eseguito continua a mostrare esattamente ciò che era stato scelto prima dell’avvio.

Le risposte del passo 4 restano nei record dei rispettivi compiti: `ui.json`, `runnable-box.json`, `stack-review-box.json` e `hosts-box.json`, scritti da `ensure` come oggi. Nessun passo successivo li riscrive e nessuna vista di riesame si aggiunge. Ogni risposta ha così una sola fonte. Ciò che l’esecuzione osserva resta nei record del passo 7, come `observed-controls.json`, sotto il loro proprietario.

I produttori deterministici possono completare i propri prodotti come previsto dal [contratto di proprietà](../../adr/2026-12-22-run-independent-checks-within-the-selected-analysis-steps.md). Per esempio, `modules.ensure_graph` può completare il grafo dei moduli con i collegamenti del 5 e del 7.

Con IA disabilitata il lettore ignora ogni risposta IA, incluse regole del modello, valutazioni e comandi di analisi precedenti. La sicurezza del 9 legge sempre i soli fatti grezzi.

### 2.1 Quando il riuso è valido

**Esempio.** Un profilo remoto rimane configurato con lo stesso nome. Se non è possibile verificare la revisione del servizio, Daodan non presume che una risposta prodotta in un’altra analisi sia ripetibile.

La chiave di riuso di una risposta comprende prove e copertura pertinenti, istruzione, contratto, schemi di richiesta e risposta, versione del validatore, politica di mascheratura, limiti e impronta non segreta del profilo. Un cambio di contratto o profilo invalida il riuso anche a prove uguali. Per un endpoint privo di revisione stabile limitare il riuso alla stessa analisi e configurazione. Una nuova esecuzione senza nuovi fatti resta fuori dalla chiave.

**In codice dal 27 dicembre 2026.**

- La chiave di `ui.json` comprende il motore, senza chiave né credenziali dell’indirizzo ([UI detection model](../../architecture/services/ai-touchpoints.md#ui-detection-model)).
- `flow-rules.json` separa le regole fornite da quelle chieste dall’analisi. Le seconde si ricalcolano quando cambiano file, tecnologie, rotte, domanda o motore, e con IA disabilitata non hanno effetto ([regole fornite e regole chieste](../../concepts/flows-and-links.md#supplied-rules-and-rules-the-analysis-asked-for)).

**Esempio.** Il negozio Cedar è stato analizzato con un modello locale. La persona ne sceglie un altro e rilancia senza toccare il codice. Daodan chiede di nuovo quali interfacce ci sono, invece di mostrare la risposta del primo. Con lo stesso modello non chiede nulla.

**Resta proposto.**

- `FindModules.fresh` controlla i record dei quattro compiti, come oggi.
- Il limite alla stessa analisi per un endpoint senza revisione stabile: aspetta la [decisione del proprietario](../../plans/ia-revisione-cumulativa.md#2-chiave-di-riuso).
- `ui_context._inputs_digest` e `delegated_tasks.digest` da soli non verificano l’intero contratto proposto. Uno stato `ran` non basta. Nessuna lettura implicita di vecchi file come ripiego.
- Invalidare, quando cambiano le regole, i soli collegamenti, percorsi e schede dipendenti.

### 2.2 Responsabilità del codice

| Responsabile | Contratto |
| --- | --- |
| Compito di dominio | Definire soggetti, dipendenze, condizioni di attivazione, dati ammessi, schema, istruzioni, turni, convalida ed effetto dell’astensione. Riusare `given`, `asked`, `check` ed `ensure` dove presenti. |
| Strumenti del passo 7 (`dynamic`) | Scrivere i fatti che l’esecuzione chiude, con la loro prova e la loro attribuzione. Nessun secondo giro di Kiri. |
| `delegated_tasks.run` e `engines.py` | Eseguire un turno comune tramite Mukade con controllo delle cause e delle misure. |
| `ui_context._EngineUIModel` | Adattare le prove al rilevatore. Tenere `daodan.ui` indipendente da `daodan.core`. |
| `graph_consolidation.py` e consumatori | Convalidare le regole e usare percorsi esistenti per la sintesi. La costruzione del grafo resta affidata al codice. |

## 3. Prima e dopo Kiri

**Esempio.** Il rilevatore del 4 non ha nominato il pannello. Il suo avvio dichiarato resta nel piano. Se la persona non lo sceglie, l’interfaccia attende verifica. Nessun avvio si presume eseguito.

| Momento | Input e responsabilità | Risultato |
| --- | --- | --- |
| All’inizio del 7, prima di Kiri | `RunAndObserve.discover_commands`, `script_discovery.assist` e `module_commands.ensure` usano le risposte del 4 e la base dei comandi dichiarati. `module_commands.ensure` richiede `runnable` solo se gli ingressi del 6 ne hanno cambiato la riga, come oggi. | Piano candidato. Nessuna domanda nuova prima di Kiri. |
| Selezione e avvio | `script_discovery.proposed`, `pipeline.plan` e `dynamic.app.plan` ricevono le stesse risposte. Congelare riferimenti e scelte del piano eseguito. | Kiri esegue soltanto le attività ammesse. Registrare esiti e osservazioni con la loro identità. |
| Dopo l’osservazione | Diagnostica mascherata, esiti attribuibili, tracce e `observed-controls.json`. `module_commands.revise` resta com’è. | Gli strumenti scrivono ciò che l’esecuzione chiude. Nessuna delle quattro valutazioni si richiede di nuovo. Un eventuale comando corretto resta `proposto`. |

Il passo 7 conserva la politica di esecuzione, `run_commands=none`, le scelte della persona, le regole su host e autenticazione. Ogni nuovo comando del modello o rettifica richiede [selezione umana](../../adr/2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md). Nessun esito provoca un secondo giro di Kiri. Non si può osservare durante la stessa corsa ciò che solo una nuova esecuzione renderebbe raggiungibile.

**Esempio.** Il modello dice che il modulo `tools` è `kind: cli` e `runnable: false`. Una riga di comando si avvia, quindi le due cose si contraddicono. `runnable.check` segnala `box_module_inconsistent` con il motivo e `runnable.units` tiene il modulo nel piano. I test per il modulo restano una decisione distinta.

Questa protezione è nel codice: per `runnable.units` un’esclusione richiede una classificazione coerente e completa. Anche un `false` senza classificazione lascia il modulo nel piano, con la stessa segnalazione. I consumatori in `module_commands` leggono solo quel risultato. Una risposta UI vuota o parziale non toglie un avvio omesso: [vale già](../../adr/2026-12-27-let-a-ui-model-speak-only-for-the-interfaces-it-names.md) per `dynamic.app.plan`. Una menzione di host non prova una connessione né autorizza il traffico. Nessuna risposta può cambiare una versione scelta dagli strumenti.

## 4. Grafo, sintesi e sicurezza

**Esempio.** Il browser invia una richiesta per un ordine e il codice registra una rotta compatibile. La mappa può citare entrambi i fatti. L’esecuzione di uno specifico gestore sul server richiede una prova ulteriore.

La **sintesi** descrive responsabilità e percorsi dimostrabili nella mappa che il codice ha costruito. Non verifica e non corregge le quattro valutazioni del passo 4: ha un contratto proprio. Oggi `flows.py`, `graph_consolidation.py` e `flow_paths.py` non leggono nessuna di quelle valutazioni.

| Ordine | Funzione di [`graph_consolidation.py`](../../../daodan/core/graph_consolidation.py) | Vincolo |
| --- | --- | --- |
| 6, con gli ingressi disponibili | `classify_entry_shapes` | Proporre regole per forme sconosciute. Registrare prove ed esito per evitare la ripetizione interna a `consolidate_links` a input invariati. |
| 8, prima di `AssembleGraph.routes` | `consolidate_links` | Proporre regole. `flows.validate_rules` e il codice dei collegamenti ne controllano l’effetto e costruiscono gli archi. |
| 8, dopo la costruzione del grafo | `consolidate_system_map` | Citare passi numerati di una scheda verificata da `flow_paths.record`. Convalidare mappa e verifiche pendenti. |
| 8, dopo la mappa | `consolidate_cards` | Verificare schede di flusso e di codice prima di pubblicarle. |

Un modello non scrive [archi, provenienza o grado di certezza](../../adr/2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md). La sintesi non riapre la costruzione del grafo. Una relazione necessaria ma assente rimane una lacuna. Nella modalità proposta `App._follow` registra ciò che è disponibile senza rilanciare automaticamente `link()`, `map()` o `consolidate_cards()`.

Il 9 determina le vulnerabilità dai fatti grezzi e dal catalogo locale. Alla presentazione Daodan associa deterministicamente inventario, esclusioni, `modules.json`, `sem_coverage`, `flow-links.json` e `security.json` usando identità verificabili. Un’associazione incerta resta aperta. Nessuna chiamata dopo l’8 e nessun decimo passo.

## 5. Dialogo tramite Mukade

**Esempio.** Un file di Cedar contiene un segreto riconoscibile dal percorso. Il compito vuole inviarne dieci righe. Daodan controlla il file con il percorso prima di estrarre le righe e blocca il turno se la protezione fallisce.

### 5.1 Un turno condiviso

Il turno condiviso è costruito: `delegated_tasks.turn` ([decisione](../../adr/2026-12-27-share-structured-model-calls-across-analysis-tasks.md)). `ask(system, schema, text)` resta per testo semplice. Chi legge un file per una domanda lo maschera intero con il suo percorso, prima di numerarlo, tagliarlo o citarlo. Il percorso assoluto rimane locale.

1. Il compito seleziona prove e identificativi, prepara istruzioni di sistema fidate e uno schema di risposta chiuso. I dati del progetto, compresi nomi, commenti e log, restano dati non fidati.
2. L’esecutore maschera ogni fonte con il relativo percorso, applica i ritagli e i limiti, assembla il messaggio e verifica di nuovo l’intero pacchetto. Ripete i controlli a ogni turno. Nella richiesta entrano solo dati pertinenti e consentiti.
3. Il motore invoca esclusivamente `mukade ask --json`, in isolamento, senza strumenti o accesso diretto al progetto. Passa lo schema una volta. Delega al trasporto la sola politica di ritentativo transitorio. Controlla l’annullamento prima, durante e dopo la chiamata e durante l’attesa fra tentativi.
4. `engines._ask_outcome` interpreta la busta `mukade.ask/1`. L’esecutore controlla errore e troncamento **prima** di estrarre o interpretare il JSON applicativo, incluso `answer_of`. Solo una risposta integra supera il controllo strutturale e passa al validatore del compito.
5. Il chiamante riceve un oggetto controllato o `None`. Un esito locale separato conserva causa, misure e riferimenti del turno. I messaggi di avanzamento non devono esporre contenuto, chiavi o risposte grezze.

**Esempio.** Mukade restituisce un testo che comincia con `{"ok":true}` e indica `truncated=true`. Daodan scarta l’intero turno anche se il primo oggetto è leggibile. Nessun elemento di quel turno diventa un risultato o alimenta la cache.

`delegated_tasks.run`, `graph_consolidation._ask_json` e `ui_context._EngineUIModel` usano lo stesso turno, con le stesse cause, lo stesso ritentativo transitorio e lo stesso annullamento. Una risposta integra arrivata prima dell’annullamento si conserva. `daodan ui detect` e le domande della mappa (`flow_questions`) rifiutano da sole una risposta troncata.

### 5.2 Domande successive e misure

**Esempio.** Il modello chiede la prova `r5` offerta nella domanda. Daodan la trova nell’indice e la aggiunge al turno successivo. Una seconda richiesta identica senza nuove prove chiude il dialogo con la lacuna residua.

Il [protocollo del compito](../../architecture/services/ai-task-protocol.md) e la [decisione sulla chiamata comune](../../adr/2026-12-27-share-structured-model-calls-across-analysis-tasks.md) distinguono trasporto e decisione. Il compito sceglie se ammettere una proposta, un’astensione o una richiesta di contesto. Daodan verifica che il riferimento sia offerto, valido e non già esaurito. Il modello non apre file, non seleziona versioni e non ottiene nuovi permessi. Il compito termina con risposta conclusiva, nessuna nuova prova, annullamento o esaurimento di un limite. Definire prima della chiamata turni, dimensioni, durata e costi consentiti. Se un limite obbligatorio non è applicabile, segnalare il blocco.

Un tentativo transitorio ripete la stessa richiesta entro il budget. Un nuovo turno contiene prove o un errore di validazione utile previsto dal compito. Nessuna ripetizione automatica per troncamento o per ottenere una decisione diversa.

| Dati locali | Regola proposta |
| --- | --- |
| Identità | Analisi, passo, compito, contratto, modalità, domanda, turno, tentativo e impronte delle prove. |
| Causa | Distinguere disabilitato, non disponibile, input trattenuto, annullato, scaduto, errore motore, troncato, invalido, astensione ed esito valido. |
| Misure | Già in `model-calls.jsonl`, una riga per processo: token, `cost_usd` se presenti e tempo trascorso con orologio monotono. La durata del fornitore non c’è. Il timeout configurato è un limite. |
| Rendiconto | Contare tutti i tentativi anche falliti. Distinguere dati ignoti da zero e totali parziali da totali completi. Un riuso non addebita di nuovo l’inferenza originaria. |

## 6. Il pannello ordini di Cedar

**Esempio.** Cedar dichiara `s1` in `apps/shop` e `s2` in `apps/admin`. Al 4 il rilevatore ha nominato soltanto il negozio. La persona sceglie anche `s2`. Il browser osserva due controlli nella pagina degli ordini. Lo strumento registra l’osservazione e nessuna domanda torna al modello.

I JSON sono esempi fittizi di contratti applicativi proposti. La radice dell’app e la directory di lavoro dell’avvio sono campi distinti. ID, fonti originali e revisione restano sotto il controllo di Daodan.

### 6.1 Risposta del passo 4

Al 4 il rilevatore riceve il pacchetto di oggi, costruito sui passi 1–4 (`ui_context.build_packet`). La sua risposta sta in `ui.json` e nomina `apps/shop` come app web. Il contratto non cambia. Con la protezione del §3 l’assenza di `apps/admin` nella risposta non toglie `s2` dal piano.

### 6.2 Dopo Kiri

**Esempio.** La persona seleziona il pannello. Il browser osserva «Apri ordine» e «Filtra ordini» nella pagina prevista. Sul negozio non è emerso alcun fatto nuovo.

L’osservazione resta nei record del passo 7, attribuita all’avvio `s2`. Che `apps/admin` esponga un’interfaccia web è un fatto osservato, non un giudizio: una pagina con controlli lo chiude da sola. Il tipo non si chiede di nuovo. Sul pannello `ui.json` non diceva nulla e continua a non dirlo. La classificazione del negozio resta quella del 4.

**Esempio.** Se due avvii di Cedar competono per la stessa radice normalizzata `.`, l’App può selezionare un’alternativa. Non può certificare che entrambe siano state esplorate nella stessa selezione.

Oggi `dynamic.app.chosen` e `_picked` riducono la selezione degli avvii a una voce per radice. Il piano riflette questa scelta. Due nomi di app nel prompt non risolvono la collisione. Per distinguerle occorrerebbe prima propagare un’identità di avvio comune a piano, selettore, esecuzione, tracce e osservazioni. Fino ad allora l’attribuzione ambigua resta aperta.

### 6.3 Consolidamento del passo 8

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

L’adattatore separa i controlli pendenti dalla decisione per `flow_paths.record`. Daodan risolve i numeri nella scheda della stessa revisione, controlla continuità, dati per tratto ed effetto terminale. Ricostruisce gli archi dagli originali. Se manca l’effetto, la decisione resta irrisolta. Le prove `e4` ed `e5` non creano un arco verso il gestore. Citare un numero estraneo o inviare `links`, `from`, `to` o un grado di certezza fa fallire la validazione.

## 7. Casi di accettazione e misure

Questi casi definiscono il lavoro di verifica per una futura implementazione.

| Caso | Esito atteso |
| --- | --- |
| Corsa completa in blocco e con `Session.invoke` | Al 4 le stesse chiamate di oggi. Dopo Kiri nessuna richiesta sulle quattro valutazioni. Nessun reset del piano o seconda chiusura. |
| Selezione che termina prima del 7, oppure `run_commands=none` | Valgono le risposte del 4. Mai una chiamata al 5. |
| Ingressi del 6 che cambiano la riga di `runnable` | Al più la richiesta già prevista da `module_commands.ensure`. Nessun processo d’avvio esce dalla riga per far posto alle pagine. Nessuna domanda nuova prima di Kiri. |
| Tutte le prove restano invariate | Zero nuove inferenze per le stesse domande. I compiti di sintesi si misurano separatamente. |
| L’esecuzione osserva un’interfaccia che il 4 non aveva nominato | Lo strumento registra presenza e superficie con la prova. Nessuna chiamata. Una pagina senza controlli non basta. |
| Tutti gli avvii di un modulo falliscono | Nessun cambio di giudizio sul modulo: un avvio fallito non è una prova. |
| Piano prima di Kiri, risposta UI che non nomina un avvio dichiarato | Usare i record del 4. Nessun avvio escluso per omissione. |
| Esito del 7 suggerisce un diverso comando | Zero rilanci automatici. Un’eventuale rettifica resta `proposto`. |
| Due applicazioni con radici diverse oppure stessa radice | Verificare singolarmente le prime. Dichiarare l’ambiguità della seconda configurazione. |
| Interruzione, risposta parziale o profilo cambiato | Nessuna pubblicazione incoerente. Nessun riuso senza convalida. |
| IA disabilitata con vecchi file IA presenti | Zero inferenze e nessun effetto di vecchie proposte, filtri, regole o schede. Kiri resta disponibile secondo le scelte. |
| Segreto riconoscibile dal percorso, risposta troncata con prefisso valido, annullamento durante l’attesa | Rispettivamente blocco dell’invio, scarto dell’intero turno, nessun nuovo tentativo. Stessa gestione in ogni adattatore. |
| Arco inventato, percorso discontinuo o identità di dipendenza incerta | Nessuna relazione promossa senza prova. Nessuna inferenza al 9 o dopo la chiusura. |

### 7.1 Come decidere

**Esempio.** Un avvio omesso dal primo piano si scopre soltanto con le prove del 7. Una sola corsa non può osservare nella stessa analisi l’app mancante. Il confronto con le due passate deve contare questa perdita.

Prima dell’inferenza fissare revisioni, etichette indipendenti, profili, budget, autorizzazioni e criteri di arresto. Usare gli stessi strumenti e una base che includa gli incroci deterministici realizzabili. Rieseguire prima le decisioni su prove registrate, poi misurare separatamente le osservazioni ottenute con Kiri.

| Confronto | Stato |
| --- | --- |
| Valutazioni al 4 contro le stesse più un riesame dopo l’osservazione | Misurato il 27 dicembre 2026 in [run-review](../../../benchmarks/run-review/README.md#result). Nessun compito giustifica il prototipo (§1.2). |
| Solo strumenti e incroci deterministici contro le valutazioni di oggi al 4 | Da misurare. Quali errori vengono davvero corretti e quali nuove conclusioni sono false? |
| Corsa in avanti contro due passate a parità di prove e poi di esecuzioni consentite | Da misurare. Quanto vale disporre delle osservazioni future prima di pianificare? Quanti avvii o controlli si perdono senza un secondo giro? |

Misurare per compito e progetto errori presenti, inviati e correggibili, recuperi confermati, nuove omissioni, false aggiunte, false contestazioni e risposte che mutano senza nuovi fatti. Separare classificazione, avviabilità, osservazioni e flussi verificati. Registrare chiamate, tentativi, riusi, token, costo e latenza con la copertura dei dati. Contare a parte esecuzioni Kiri, richieste alla persona e rilanci necessari. Nessun moltiplicatore di costo si assume già misurato.

Nel [campione storico di Stack Review](../../../benchmarks/stack-review/README.md#which-errors-reach-the-model) è arrivato al modello un errore su 132 e nessuno era correggibile. Per D21.2 verificare prima con `received.py` che almeno due progetti compaiano in `possible_wins`. Per altre soglie servono input, etichette, procedura e risultati rieseguibili nel repository.

### 7.2 Ordine di adozione

1. Turno Mukade comune: fatto, con gli stessi errori provati nei tre adattatori ([test](../../../tests/test_findings_model_tasks.py)).
2. Applicare le protezioni del §3 prima di Kiri. Verificare i percorsi a IA spenta, parziali e con risultati già validi.
3. Pesare a parte ogni regola che scrive un fatto chiuso dall’esecuzione, con i due casi del §1.2 come controlli.
4. Provare Cedar dal piano all’osservazione e alla scheda con risposte registrate. Misurare la sintesi dell’8 anche su progetti senza UI, con più UI e con attribuzioni ambigue.
5. Adottare ogni compito sulla base delle proprie prove. Conservare separati `runnable` e scelta dei test, `hosts` e permessi, `stack_review` e riconoscimento grezzo.

## Riferimenti

- [Piano di implementazione](../../plans/ia-revisione-cumulativa.md)
- [Roadmap · IA nei nove passi](../../roadmap.md#ia-nei-nove-passi) e [misure del passo 4](../../roadmap.md#come-misurare-il-passo-4)
- [Contratto dei nove passi](../pipeline-contract.md#the-nine-steps) e [inventario delle chiamate](../../architecture/services/ai-touchpoints.md#inventory)
- [Selezione dei comandi](../../../daodan/core/delegated_tasks/module_commands.py) e [piano delle interfacce](../../../daodan/core/dynamic/app.py)
- [Consolidamento del grafo](../../../daodan/core/graph_consolidation.py) e [verifica dei percorsi](../../../daodan/core/flow_paths.py)
