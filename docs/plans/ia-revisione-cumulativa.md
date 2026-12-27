# Piano per l’IA in una sola corsa in avanti

[Specifica](../specs/proposed/ia-revisione-cumulativa.md) · [Decisione](../adr/2026-12-27-ask-the-step-4-questions-once-in-one-forward-analysis.md) · [Misura del riesame](../../benchmarks/run-review/README.md) · [Stato del filone](../roadmap.md#ia-nei-nove-passi)

**Stato al 27 dicembre 2026**, su `develop` a `715a1836`. Gli incrementi 1 e 2 sono fatti. L’incremento 0 è avviato dal 27 dicembre. Gli altri non sono iniziati. Il piano elenca ciò che resta da costruire.

**Esempio.** Al passo 4 il modello dice che il modulo `tools` di Cedar è una riga di comando e che non si avvia. Le due cose non stanno insieme, e Daodan lo segnala. Prima toglieva lo stesso il modulo dal piano. Con l’incremento 1 il modulo resta, con il motivo del conflitto accanto.

**Obiettivo.** Portare nel codice le parti della specifica che ancora non ci sono, una per volta, ciascuna con il suo test e senza nuove chiamate al modello.

**Metodo.** Ogni incremento è indipendente e lascia software provato. Dove serve un numero, la regola di decisione si scrive e si committa prima dei conteggi, come in `benchmarks/run-review`. Un’attività parte da un test che fallisce per il difetto, poi viene la modifica minima.

## Vincoli

- Nessuna chiamata al modello ai passi 1, 2, 3, 5 e 9, e nessuna nuova al passo 7 ([ADR sui profili](../adr/2026-12-23-run-configured-ai-profiles-across-non-mechanical-pipeline-steps.md)).
- Le risposte del passo 4 restano nei loro record. Nessun passo successivo li riscrive.
- Un fatto che l’esecuzione chiude lo scrive lo strumento che lo osserva, mai una regola sul nome o sulla forma di un progetto.
- Con IA disabilitata nessuna risposta IA, vecchia o nuova, ha effetto.
- Niente build né test in locale: li esegue GitHub Actions. Verify esegue `tests/test_box_runnable.py` e `tests/test_findings_model_tasks.py`. Per gli altri file di test chi attua dice dove sono girati.
- Ogni controllo nuovo ha il suo «**Esempio.**» nella pagina che lo descrive.
- La documentazione si aggiorna nella stessa modifica del codice, mai dopo. Ogni incremento chiude con la sua attività «Documentazione», che nomina le pagine. La chiusura comune è nel [§6](#6-documentazione-e-chiusura).

## Che cosa è già fatto

- [x] Turno comune tramite Mukade, con troncamento, annullamento e segreti per percorso provati nei tre adattatori (PR 270 e 271, `delegated_tasks.turn`).
- [x] Una risposta UI decide solo per le cartelle che nomina, e un comando rifiutato toglie solo sé stesso (PR 269, [decisione](../adr/2026-12-27-let-a-ui-model-speak-only-for-the-interfaces-it-names.md)).
- [x] Riesame dopo l’esecuzione: misurato e non costruito ([§1.2](../specs/proposed/ia-revisione-cumulativa.md#12-perché-non-riesaminare-dopo-lesecuzione)).

## Incrementi

| Incremento | Dipende da | Risultato da consegnare |
| --- | --- | --- |
| 0. Efficacia delle quattro integrazioni | La base senza IA, in corso | Per ciascuna integrazione del passo 4: mantenere, riprogettare o eliminare |
| 1. Esclusioni coerenti (fatto) | Nulla | Un verdetto incoerente di `runnable` non toglie il modulo dal piano |
| 2. Chiave di riuso (fatto) | Nulla | Cambiare motore invalida la risposta UI. Regole dei collegamenti non riusate a input cambiati |
| 3. Fatti dell’esecuzione | Regola scritta prima | Una pagina senza controlli non diventa un’applicazione. Un avvio riuscito si vede sul modulo |
| 4. Passo 8 | Esito della [misura in corso](#4-passo-8) | Nessuna domanda ripetuta fra i passi 6 e 8. Nessun rilancio automatico |
| 5. Prove per stack e host | Nulla per l’incrocio. 3 per il formato dei record | L’incrocio con l’indice provato senza inferenza. Poi esecuzioni che conservano chiamate e contatti |
| 6. Documentazione e chiusura | Ogni incremento | Pagine allineate al codice, stato della decisione e della specifica |

Gli incrementi 1 e 2 sono fatti. L’incremento 0 è in corso. Il 3 e il 5 chiedono una regola o una misura prima del codice. Il 4 aspetta un esito.

L’incremento 0 può togliere un’integrazione. In quel caso cade anche la parte degli altri incrementi che la riguarda: l’1 per `runnable`, la risposta UI del 2, lo stack e gli host del 5. È lavoro a rischio accettato: l’1 e il 2 sono piccoli e correggono difetti che esistono finché l’integrazione resta.

## 0. Efficacia delle quattro integrazioni

**Esempio.** Su Cedar spegniamo solo la valutazione degli host. Se la mappa mostra gli stessi servizi di prima, con le stesse prove, quella chiamata non dà nulla a chi usa Daodan. Se invece sparisce il magazzino esterno, sappiamo che cosa perderemmo.

La domanda è una sola, per ciascuna delle quattro integrazioni del passo 4 (interfacce, `runnable`, `stack_review`, `hosts`): se la spegniamo, quali risultati concreti si perdono. Viene prima di ogni lavoro che le migliora.

| Integrazione | Che cosa sappiamo oggi | Lettura |
| --- | --- | --- |
| Interfacce | Nessun conteggio per piattaforma di interfacce corrette, mancate e spurie | Non misurata |
| `runnable` | Su [13 progetti](../../benchmarks/box-context/runnable-taxonomy.md#result) ha tenuto 68 unità pertinenti su 72 e lasciato passare 5 delle 98 non pertinenti | Utile su quella prova, da ripetere su progetti indipendenti |
| `stack_review` | Al modello è arrivato [1 errore su 132](../../benchmarks/stack-review/README.md#which-errors-reach-the-model). `possible_wins` è vuoto | Con i pacchetti di oggi nemmeno risposte perfette battono la base senza IA |
| `hosts` | La [prova](../../benchmarks/service-hosts/README.md#dynamic-candidates) si è fermata prima dei giudizi. L’esito (`host_review`) esce solo dallo strumento MCP dello stack e dalla riga di comando: la mappa e l’App non lo mostrano | Accuratezza ignota, e pochi lettori |

- [ ] Scrivere la regola prima dei conteggi, una per integrazione. **Mantenere**: batte la base senza IA in almeno due progetti e non scende sotto in nessuno. **Riprogettare**: le prove che servirebbero non arrivano al modello, come oggi per lo stack. **Eliminare**: le prove arrivano e il risultato non batte la base.
- [ ] Usare come zero la base senza IA del passo 4 (`benchmarks/step4-baseline/`, in misura sui casi di `examples/`). Stessi progetti e stesse revisioni per ogni braccio.
- [ ] Accendere un’integrazione alla volta, poi il profilo completo, come chiede il [confronto in roadmap](../roadmap.md#come-misurare-il-passo-4). Riportare per integrazione guadagni, perdite, risposte mancanti, tempo, token e costo, con la data della corsa.
- [ ] Per `stack_review` provare prima, senza inferenza, l’incrocio del [§5.1](#51-incrocio-con-lindice-senza-inferenza). Se dà da solo le prove mancanti, la chiamata è superflua. Se le porta solo fino alla domanda, va riprogettata.
- [ ] Portare l’esito al proprietario. Togliere un’integrazione cambia ciò che il prodotto fa: la decisione è sua, con il suo ADR.
- [ ] **Documentazione.** Scrivere metodo e risultati nel README di `benchmarks/step4-value/`, che ospita la misura, con la sua riga nell’indice dei benchmark. Aggiornare la tabella in [roadmap](../roadmap.md#come-misurare-il-passo-4) e questa. Se un’integrazione cade: ADR, [inventario delle chiamate](../architecture/services/ai-touchpoints.md#inventory), [passo 4](../architecture/steps/04-find-modules.md) e gli incrementi di questo piano che la toccano.

## 1. Esclusioni coerenti

Specifica: [§3](../specs/proposed/ia-revisione-cumulativa.md#3-prima-e-dopo-kiri). Fatto il 27 dicembre 2026. Prima [`runnable.check`](../../daodan/core/delegated_tasks/runnable.py) registrava `box_module_inconsistent` e conservava le parole del modello. [`runnable.units`](../../daodan/core/delegated_tasks/runnable.py) escludeva comunque ogni modulo con `runnable: false`.

- [x] In `tests/test_box_runnable.py` aggiungere il caso: un record `ran` con `kind: "cli"` e `runnable: false` per un modulo. Atteso: `runnable.units(given, record)` contiene quel modulo.
- [x] Aggiungere il caso negativo: `runnable: false` con classificazione coerente. Atteso: il modulo resta escluso, come oggi.
- [x] In `runnable.units` tenere il modulo quando `module_taxonomy.validate_module_classification(verdetto)` restituisce problemi. Nessun campo nuovo nel record: il controllo è lo stesso che `check` già applica. Vale anche per un `false` senza classificazione, che la specifica non considera completo: `check` ora lo segnala, così ogni modulo tenuto ha il suo motivo.
- [x] Verificare i tre punti che chiamano `runnable.units` in [`module_commands.py`](../../daodan/core/delegated_tasks/module_commands.py) (`ensure`, `revise` e la selezione prima di `prepared`): nessuno deve rileggere `runnable` per conto proprio.
- [x] **Documentazione.** Aggiornare l’esempio di [`delegated_tasks/README.md`](../../daodan/core/delegated_tasks/README.md) e il §3 della specifica. Rileggere le pagine che nominano `runnable-box.json` e correggere solo quelle che dicono come un verdetto toglie un modulo dal piano: [passo 4](../architecture/steps/04-find-modules.md), [passo 7](../architecture/steps/07-run-and-observe.md), [moduli](../concepts/modules.md), [punti di contatto con l’IA](../architecture/services/ai-touchpoints.md#module-planner-variant).

## 2. Chiave di riuso

Specifica: [§2.1](../specs/proposed/ia-revisione-cumulativa.md#21-quando-il-riuso-è-valido). Fatto il 27 dicembre 2026.

**Che cosa c’era già.** `delegated_tasks.digest` comprende versione del compito, impronta delle fonti e testo dell’impostazione (`raw_setting`). Cambiare profilo o endpoint per nome invalida quindi i tre compiti delegati.

**Che cosa è stato fatto.** Le attività descrivono il codice di prima.

- [x] **Risposta UI.** `ui_context._inputs_digest` non comprende il motore. In `tests/test_ui_pipeline_and_runner.py` aggiungere il caso: stesso inventario, `ui.json` in stato `ran`, motore cambiato. Atteso: `ui_context.ensure` chiede di nuovo. Oggi restituisce il record in cache.
- [x] Aggiungere a `_inputs_digest` l’impronta non segreta del motore scelto da `ui_context._runtime_engine`, nello stesso ordine di precedenza. Caso negativo: stesso motore, nessuna nuova chiamata.
- [x] Test sul segreto: un motore il cui URL porta credenziali. Atteso: né `ui.json` né l’impronta le contengono.
- [x] **Regole dei collegamenti.** `graph_consolidation.consolidate_links` restituisce `fresh` quando `flow-rules.json` ha `project_rules: true`, senza guardare gli input. In `tests/test_ai_consolidation.py` aggiungere il caso: regole convergenti salvate, poi un ingresso nuovo. Atteso: le regole si ricalcolano. Le regole scritte dalla persona restano.
- [x] Salvare accanto a `project_rules` l’impronta degli input che le regole hanno visto e confrontarla in `_read_flow_rules`. Separare nel file le regole della persona da quelle del modello.
- [x] Test a IA disabilitata: regole del modello già salvate. Atteso: i collegamenti usano solo le regole della persona. Se oggi è già così, il test resta come guardia.
- [x] **Documentazione.** In [punti di contatto con l’IA](../architecture/services/ai-touchpoints.md) aggiornare «UI detection model» (che cosa invalida `ui.json`) e «Link rules, system map and documentation cards» (quando le regole si ricalcolano). Per il campo nuovo di `flow-rules.json` e per la separazione fra regole della persona e del modello: [flussi e collegamenti](../concepts/flows-and-links.md) e la riga del file in [modello dei dati](../concepts/data-model.md). Dire lì se lo schema `daodan/flow-rules/v1` cambia versione. Aggiornare il §2.1 della specifica, con un «Esempio.» per il motore cambiato.

**Scelte fatte nel codice.**

- Le regole scritte da un assistente tramite lo strumento `codebase_map_flows`, compreso «Collega le chiamate» nell’App, contano come fornite: qualcuno le ha chieste. Non scadono e restano con IA disabilitata.
- Un file di prima del cambio non dice chi ha scritto le regole. Se sono concluse contano come fornite, così non si perde una regola della persona. Per farle richiedere si cancella il file.
- La classificazione di una forma d’ingresso resta quando cambiano progetto o motore, perché risponde a quella forma. Con IA disabilitata cade.
- Il confronto dell’impronta sta in `_current_rules`, accanto a `_read_flow_rules`.

**Decisione aperta, del proprietario.** La specifica chiede di limitare il riuso alla stessa analisi quando un endpoint non ha una revisione stabile. Il gateway Janura è così: stesso nome, modello che può cambiare. Attuarla vuol dire richiedere le quattro valutazioni a ogni analisi con quel profilo. Costa chiamate e non è misurato. Finché non è deciso, questo punto non si attua.

## 3. Fatti dell’esecuzione

Specifica: [§1.2](../specs/proposed/ia-revisione-cumulativa.md#12-perché-non-riesaminare-dopo-lesecuzione) e [§2.2](../specs/proposed/ia-revisione-cumulativa.md#22-responsabilità-del-codice). Sono due regole distinte e ciascuna si pesa da sola.

### 3.1 Una pagina senza controlli non è un’applicazione

Oggi [`visual._ui_nodes`](../../daodan/core/visual.py) fa un’applicazione di ogni cartella che il browser ha esplorato e che nessun bersaglio nomina (`observed_entries.apps`). `dynamic.app.record` conserva ogni app che ha pagine. Nella misura tre servizi di un progetto hanno dato una pagina senza controlli.

- [ ] Scrivere la regola in `benchmarks/run-review/README.md` prima dei conteggi: la cartella diventa un’applicazione solo con una finestra o con almeno un controllo osservato. La regola entra se, sui record già contati (`with_controls` in `counts.json`), toglie le applicazioni false e non toglie nessuna interfaccia che il riferimento conosce.
- [ ] Contare con `measure.py`. Se la regola toglie un’interfaccia vera, fermarsi e riportare il caso.
- [ ] In `tests/test_codebase_map_dynamic_app.py`: una cartella osservata con una pagina e nessun controllo. Atteso: nessun nodo `applicazione`, e una lacuna che lo dice. Casi negativi: una pagina con un controllo resta un’applicazione, e così una finestra desktop senza pagine.
- [ ] Applicare la regola in `visual._ui_nodes`, dove oggi si aggiungono le cartelle osservate. I record del passo 7 non cambiano.
- [ ] **Documentazione.** Aggiornare la [decisione sulla rilevazione UI](../adr/2026-12-27-let-a-ui-model-speak-only-for-the-interfaces-it-names.md), che oggi accetta l’applicazione in più come conseguenza, e «Where model output decides an edge» in [punti di contatto con l’IA](../architecture/services/ai-touchpoints.md#where-model-output-decides-an-edge). Nella [busta visuale](../specs/visual-envelope.md), dove si descrive il nodo applicazione, scrivere la regola con il suo «Esempio.»: che cosa c’è nel progetto, che cosa fa Daodan, che cosa vede la persona. Riportare il conteggio in `benchmarks/run-review/README.md`.

### 3.2 Un avvio riuscito si vede sul modulo

Oggi [`technologies.reviewed_modules`](../../daodan/core/technologies.py) scrive sul modulo `runnable` come l’ha detto il modello. Se un avvio della stessa cartella è arrivato a `ready`, la persona continua a leggere «non si avvia».

- [ ] Prima domanda da chiudere leggendo il codice: quale record del passo 7 dà, per cartella e per questa revisione, lo stato finale di un avvio. I candidati sono `dynamic-runs/app/attempts.jsonl` (`recipe.read`) e i record di `dynamic.app.record`. Scrivere qui la scelta e il motivo.
- [ ] Scrivere la regola prima del codice: solo `ready` chiude la domanda. Un avvio fallito non cambia nulla (12 cartelle su 15 nella misura). Un sito di documentazione che si avvia non rende avviabile il modulo: la regola vale solo dove la cartella dell’avvio è la radice di un modulo.
- [ ] Test: modulo con `runnable: false` dal modello e avvio `ready` nella sua radice. Atteso: il modulo mostra l’avvio osservato con la sua origine, e la risposta del modello resta leggibile accanto. Casi negativi: avvio fallito, avvio in una sottocartella di documentazione, avvio `ready` registrato su un’altra revisione.
- [ ] Applicare in `reviewed_modules`, in lettura. `runnable-box.json` non si riscrive.
- [ ] **Documentazione.** In [moduli](../concepts/modules.md) e nel [passo 7](../architecture/steps/07-run-and-observe.md) scrivere la regola con il suo «Esempio.»: il modello dice «non si avvia», l’avvio arriva a `ready`, la persona legge l’avvio osservato e accanto la risposta del modello. Se il modulo riceve un campo nuovo nella mappa, aggiungerlo alla [busta visuale](../specs/visual-envelope.md) e al [file di progetto](../specs/project-file.md). Aggiornare il §2.2 della specifica.

## 4. Passo 8

Specifica: [§4](../specs/proposed/ia-revisione-cumulativa.md#4-grafo-sintesi-e-sicurezza). Aspetta l’esito della misura della sintesi, in corso in un altro filone. Se la sintesi non supera la sua regola, le attività qui sotto si riducono alla prima.

- [ ] **Nessuna domanda ripetuta.** `consolidate_links` chiama di nuovo `classify_entry_shapes`, già chiamata al passo 6 da `FindEntryPoints`. In `tests/test_ai_consolidation.py`: stesse forme, due chiamate di seguito, un motore che conta le richieste. Atteso: la seconda non chiede nulla.
- [ ] Registrare in `flow-rules.json` l’impronta delle forme già classificate e il loro esito, e saltare la domanda a input invariati.
- [ ] **Nessun rilancio automatico.** [`App._follow`](../../daodan/core/app.py) lancia `link()`, `map()` e la consolidazione dopo ogni passata. Decidere, con l’esito della misura, se resta com’è. È una scelta che cambia ciò che la persona vede nell’App: va al proprietario prima del codice.
- [ ] Test in `tests/test_codebase_map_pipeline.py` per il comportamento scelto.
- [ ] **Documentazione.** Aggiornare l’[inventario delle chiamate](../architecture/services/ai-touchpoints.md#inventory) e «Link rules, system map and documentation cards» con le chiamate che restano. Se cambia il rilancio automatico, aggiornare nel [contratto dei nove passi](../specs/pipeline-contract.md) come l’App segue il piano. Scrivere l’esito della misura nel §4 della specifica.

## 5. Prove per stack e host

La misura si è fermata su `stack_review` e `hosts` per mancanza di prove, non perché un riesame sia stato provato.

### 5.1 Incrocio con l’indice, senza inferenza

**Esempio.** Un modulo di Cedar dichiara un pacchetto per le traduzioni in un solo file. Per il controllo dello stack un posto solo non basta ad assegnare la tecnologia. L’indice del passo 5 nomina il file che usa quel pacchetto: è il secondo posto, e lo dà uno strumento.

Questo esperimento non aspetta `possible_wins`. Quel conteggio dice quanto può correggere il modello con i pacchetti di oggi, e oggi è vuoto. L’incrocio serve proprio a cambiare le prove: metterlo dopo quel cancello lo avrebbe reso irraggiungibile. Il cancello [D21.2](../../benchmarks/stack-review/README.md#d212--before-spending-on-another-comparison) resta dov’è nato, prima di spendere in inferenza.

- [ ] Scrivere la regola prima dei conteggi in `benchmarks/step4-value/`, che ospita l’esperimento e il suo esito e riusa etichette e `score.py` di `benchmarks/stack-review`. Braccio nuovo: la base A più l’incrocio. Per ogni pacchetto dichiarato nel modulo, i riferimenti esterni dell’indice (`engine_pass.indexed_dependencies`) dicono quali file del modulo lo usano. Il braccio avanza con la regola che il benchmark ha già: corregge più errori di A in almeno due progetti, non scende sotto A in nessuno, nessuna aggiunta falsa su un controllo.
- [ ] Trovare l’indice. Gli input congelati sono record del passo 4 e non lo contengono. Cercare prima un indice già registrato per le stesse revisioni. Se manca, gli indicizzatori girano nel container: è una prova vera, su GitHub Actions, solo su richiesta del proprietario.
- [ ] Contare con `score.py` sui 132 errori etichettati. Dove l’indice di un linguaggio è parziale o assente, il caso è «non misurabile», mai zero.
- [ ] Riportare a parte le due popolazioni di `received.json`: 88 errori sono omissioni di una tecnologia che il record ha in un posto solo, e l’incrocio può dare il secondo. 42 non sono nel record: l’incrocio li raggiunge solo se l’indice nomina un pacchetto che nessuna dichiarazione porta.
- [ ] Se il braccio avanza: la regola entra dove il fatto nasce, nella lettura dell’indice che `technologies.runtime_stack` già fa, con il suo test. Poi rilanciare `received.py` sui record con l’incrocio: `possible_wins` dice se al modello resta qualcosa da aggiungere.
- [ ] Se non avanza: `stack_review` non ha né la via statica né quella del modello. L’esito va all’incremento 0.

### 5.2 Prove dall’esecuzione

- [ ] **Stack.** I controlli osservati tengono già i simboli chiamati (`joined` in `observed-controls.json`, scritto da `dynamic.app._join_control_calls`). Nella misura solo un progetto li aveva. Rifare le esecuzioni dei progetti con errori etichettati in `benchmarks/stack-review` conservando `presses[].joined`, poi rilanciare `measure.py`. Sono prove vere: partono su GitHub Actions, solo su richiesta del proprietario.
- [ ] **Host.** Attribuire un contatto di rete al punto del codice che lo fa è il lavoro del [piano su indirizzi e connessioni](indirizzi-e-connessioni.md). Qui non si duplica: quando quel piano registra le connessioni con il sito, si rilancia `measure.py`.
- [ ] Se dopo le nuove prove una domanda supera la prima fase della regola, riaprire la decisione sul riesame con la sua seconda fase.
- [ ] **Documentazione.** Scrivere i nuovi conteggi, con la data della corsa, in `benchmarks/run-review/README.md` e in `benchmarks/stack-review`, e aggiornare il §1.2 della specifica. Un problema che è costato una corsa va nel [playbook degli strumenti](../reference/tool-playbook.md), nella stessa modifica.

## 6. Documentazione e chiusura

**Esempio.** L’incremento 3.1 toglie dalla mappa le pagine senza controlli. Se la decisione sulla rilevazione UI continua a dire che quelle pagine diventano applicazioni, chi la legge trova il contrario di ciò che l’App mostra. La pagina si corregge nella stessa pull request del codice.

A ogni incremento consegnato:

- [ ] Spuntare qui le attività fatte e aggiornare la riga «Stato» in testa al piano, con la revisione di `develop`.
- [ ] Rileggere le pagine toccate dall’inizio alla fine. Nessun controllo automatico sul Markdown: si verifica leggendo.
- [ ] Controllare «[Where the code departs from the contract](../architecture/README.md#where-the-code-departs-from-the-contract)»: togliere la voce che l’incremento chiude, aggiungere quella che apre.
- [ ] Aggiornare la riga del filone in [roadmap](../roadmap.md#ia-nei-nove-passi) con ciò che è in codice e ciò che resta proposto.

Quando gli incrementi 1, 2 e 3 sono in `develop`:

- [ ] Proporre al proprietario di portare la [decisione](../adr/2026-12-27-ask-the-step-4-questions-once-in-one-forward-analysis.md) da «Proposed» ad «Accepted», con la sua riga nell’[indice](../adr/README.md). Finché resta «Proposed», la decisione dice quale parte il codice attua.
- [ ] Portare nelle pagine normative ciò che il codice ora fa: [contratto dei nove passi](../specs/pipeline-contract.md) e [punti di contatto con l’IA](../architecture/services/ai-touchpoints.md). Aggiornare la riga della specifica in [`specs/README.md`](../specs/README.md). La specifica resta in `proposed/` finché il passo 8 non è deciso.

Al rilascio successivo:

- [ ] Scrivere in `CHANGELOG.md`, nella sezione della versione, ciò che cambia per chi usa Daodan: le applicazioni in meno sulla mappa (3.1) e l’avvio osservato sul modulo (3.2).

Nessun incremento cambia il supporto di uno strumento, quindi il [registro delle versioni](../upstream-gaps.md#version-support) non si tocca. Se un incremento lo cambia, la sua riga entra nella stessa modifica.

## Fuori dal piano

- **Due avvii nella stessa radice** ([§6.2](../specs/proposed/ia-revisione-cumulativa.md#62-dopo-kiri)). `dynamic.app.chosen` e `_picked` tengono un avvio per cartella. Serve un’identità di avvio da piano a osservazione. Nessun progetto misurato lo chiede: resta una lacuna dichiarata.
- **Confronto con le due passate**: è una misura, da fare nel suo filone ([§7.1](../specs/proposed/ia-revisione-cumulativa.md#71-come-decidere)).
- **Prova con un modello reale** del turno comune: resta da fare, nel filone che l’ha costruito.

## Che cosa guardare in review

Sono i casi che la specifica non nomina e che più facilmente si rompono. Ognuno ha il suo test nell’incremento indicato.

1. Un modulo senza risposta del modello resta nel piano anche dopo l’incremento 1 (già provato in `test_box_runnable.py`, non deve cambiare).
2. Un’impronta del motore che contiene un segreto. L’incremento 2 la prova con un URL che porta credenziali.
3. Una cartella osservata con una finestra desktop e nessuna pagina resta un’applicazione (incremento 3.1).
4. Un avvio `ready` di una revisione precedente non vale per quella corrente (incremento 3.2).
5. Con IA disabilitata, regole del modello già salvate non producono collegamenti (incremento 2).
