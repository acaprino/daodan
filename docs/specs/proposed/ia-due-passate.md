# Daodan · Analisi in due passate e revisione con IA

**Specifica architetturale proposta · v0.2 · 27 dicembre 2026**

> **Alternativa di confronto.** La [specifica v0.3 sulla revisione cumulativa in avanti](ia-revisione-cumulativa.md) è la proposta da provare per prima. Questa variante serve a misurare quanto si guadagna disponendo dei risultati di una corsa completa prima di scegliere gli avvii.

Codice di riferimento · [`develop` a c5e24aecf](https://github.com/acaprino/daodan/commit/c5e24aecfb7a042a6dd0016a549b394731cbfa2e)

**Obiettivo.** Daodan costruisce una prima rappresentazione del progetto con gli strumenti. Nella seconda passata può verificare, completare e correggere il risultato di ogni passo alla luce delle prove raccolte. La [variante cumulativa](#31-revisione-cumulativa-dal-primo-passo-a-quello-corrente) riapre anche le conclusioni dei passi precedenti. Una revisione ha valore anche quando migliora soltanto la comprensione di un passo. Il consolidamento finale ricostruisce le relazioni fra i risultati e distingue quanto osservato da quanto resta da verificare.

**Esempio.** Cedar dichiara due avvii, uno in `apps/shop` e uno in `apps/admin`. La prima passata registra una pagina ordini e i controlli raggiunti in `apps/admin`. Nella seconda il modello propone la prima classificazione del pannello come applicazione. La mappa finale distingue la richiesta inviata dal pannello dall’esecuzione, ancora da dimostrare, del gestore sul server.

**Indice**

1. [Perimetro e vincoli](#1-perimetro-e-vincoli)
2. [Esecuzione, isolamento e avanzamento](#2-esecuzione-isolamento-e-avanzamento)
3. [Revisione e consolidamento](#3-revisione-e-consolidamento) · [Revisione cumulativa](#31-revisione-cumulativa-dal-primo-passo-a-quello-corrente)
4. [Matrice dei nove passi](#4-matrice-dei-nove-passi)
5. [Responsabilità del codice](#5-responsabilità-del-codice)
6. [Dialogo tramite Mukade](#6-dialogo-tramite-mukade)
7. [Esempio completo con richieste e risposte JSON](#7-il-pannello-ordini-di-cedar)
8. [Validazione e riuso](#8-validazione-e-riuso)
9. [Verifiche e misure](#9-verifiche-e-misure)
10. [Ordine di adozione](#10-ordine-di-adozione)

## 1. Perimetro e vincoli

La proposta introduce una modalità esplicita per l’analisi completa. Il comportamento attuale a passata singola resta disponibile. Le esecuzioni parziali, `discovery_only`, `fast_scan` e i comandi manuali mantengono il proprio perimetro. La scelta di un profilo, da sola, non attiva due passate.

| Vincolo accettato | Conseguenza per il progetto |
| --- | --- |
| [Profili e passi deterministici](../../adr/2026-12-23-run-configured-ai-profiles-across-non-mechanical-pipeline-steps.md) | I passi 1, 2, 3, 5 e 9 fanno **zero chiamate al modello in entrambe le passate**. Solo 4, 6, 7 e 8 possono ospitare compiti IA nella seconda. |
| [Archi prodotti dal codice](../../adr/2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md) | Il modello propone regole o cita elementi esistenti. Soltanto Daodan costruisce archi, determina origine e generatori e limita la certezza a quella degli estremi. |
| [Scelta umana dei comandi](../../adr/2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md) | Un comando proposto rimane `proposto`. L’esecuzione richiede la selezione della persona e avviene soltanto in Kiri. |
| [Contratto della pipeline](../pipeline-contract.md) | Il registro conserva nove passi, produttori in ordine e riferimenti validi per una sola sessione. Il coordinatore delle due passate è esterno a `daodan/analysis/v1`. |

Le regole qui sotto sono requisiti per la nuova modalità. Il [protocollo attuale](../../architecture/services/ai-task-protocol.md) e la [proposta di condivisione di una chiamata](../../adr/2026-12-27-share-structured-model-calls-across-analysis-tasks.md) descrivono il punto di partenza.

## 2. Esecuzione, isolamento e avanzamento

```text
Analisi R · stessa revisione di sorgenti e perimetro
  Passata 1    1 → 2 → 3 → 4 → 5 → 6 → 7 → 8 → 9      IA disabilitata
               chiusura del riferimento B, in sola lettura
  Passata 2    1 → 2 → 3 → 4 → 5 → 6 → 7 → 8 → 9      IA selettiva
                           ↑       ↑   ↑   ↑
                         compiti con accesso alle prove valide di B
  Chiusura     proiezione deterministica e pubblicazione del confronto
```

### 2.1 Due sessioni, una revisione

Un coordinatore locale comune ad App, CLI e MCP crea due sessioni ordinate. Ogni sessione genera richieste proprie tramite `analysis.Session.request()` e accetta soltanto la richiesta corrente in `invoke()`. Il chiamante non introduce percorsi, profili, flag di passata o riferimenti di un’altra sessione nel messaggio v1. `Registry` continua a rifiutare produttori successivi al consumatore.

Il coordinatore associa a `Context`, ai contesti di acquisizione e ai lettori una politica locale immutabile. I nomi seguenti sono proposti.

| Campo locale | Regola |
| --- | --- |
| `analysis_id`, `revision` | Identificano l’analisi e la revisione comune di contenuto, perimetro e scelte di partenza. |
| `pass_no` | Vale 1 o 2. Nel journal si serializza come `pass`. |
| `ai` | `off` nella prima passata. `configured` nella seconda, limitato ai compiti abilitati. `off` prevale su ogni configurazione. |
| `baseline` | Assente nella prima. Nella seconda è un lettore locale in sola lettura, limitato alle prove autorizzate del riferimento B. |
| `view` | Risolve la destinazione delle scritture e i prodotti visibili alla passata corrente. |

Il lettore di B fornisce contesto ai compiti di revisione. Il passo 4 della seconda passata può citare un’osservazione del passo 7 della prima senza aggiungere `observed` ai propri `Step.INPUTS`. La citazione porta revisione, produttore, soggetto e impronta delle fonti. Daodan la ricontrolla prima dell’uso e alla pubblicazione.

**Esempio.** Un file di Cedar passa dal modulo A al modulo B dopo una rettifica dei confini. Il riferimento al simbolo può restare valido, mentre l’attribuzione precedente viene sospesa. Se invece cambiano i sorgenti tra le passate, il coordinatore interrompe il confronto e richiede una nuova base.

### 2.2 Passata 1 · strumenti completi e zero inferenze

`fast_scan=True` toglie anche il runner del container. `FindModules._fast_env` lascia disponibili configurazioni specifiche. La modalità proposta usa l’esecuzione completa, con `fast_scan=False`, e decide se usare l’IA **prima** di risolvere un motore, rileggere una proposta o avviare un processo.

| Punto di ingresso o lettura | Comportamento obbligatorio con `ai=off` |
| --- | --- |
| Motori e adattatori | Ignorare profili, `DAODAN_ENGINE`, `DAODAN_PROFILE`, `DAODAN_TASK`, `DAODAN_TASK_<NAME>`, `DAODAN_UI_ENGINE`, `DAODAN_UI_MODEL_URL`, `ui_runtime` e motori iniettati. Nessun avvio locale, sondaggio o invio a Mukade. L’esecutore blocca anche un’invocazione indiretta. |
| `FindModules` e `ui_context.ensure` | Costruire i prodotti degli strumenti. Dove il contratto richiede un record IA, produrre uno `stub` della passata con causa esplicita. Mai leggere un precedente `ran` come risposta. |
| `RunAndObserve.discover_commands`, `dynamic._app` | Conservare la scoperta nativa, il piano di base e le scelte umane valide. Saltare il pianificatore IA e `module_commands.revise`, anche dopo un errore in Kiri. |
| `script_discovery.proposed`, `dynamic.app.plan` | Escludere gli apporti di `commands-box.json`, `ui.json` e del filtro `runnable`. Nessun `no_ui` derivato dal modello. |
| `FindEntryPoints`, `AssembleGraph.routes`, `flows.cached_links` | Escludere classificazioni e regole IA, compreso `flow-rules.json` preesistente. Costruire `flow-links.json` con i soli fatti e le regole deterministiche del registro. |
| `technologies.runtime_stack`, `reviewed_modules`, `visual.build_envelope`, App, export e MCP | Leggere la stessa vista priva di sovrapposizioni IA, inclusi schede, revisioni e mappe precedenti. Conservare fatti e osservazioni attribuibili alla passata. |

Un risultato ottenuto con un comando di origine IA selezionato esplicitamente dalla persona conserva entrambe le provenienze. Il confronto con i soli strumenti lo separa dai comandi nativi. Un risultato storico privo di origine verificabile resta fuori dalla base.

### 2.3 Persistenza, riuso e pubblicazione

La prima passata scrive in uno spazio di lavoro proprio. Alla chiusura il coordinatore congela B con un indice dei prodotti, le loro impronte, le scelte, le lacune e lo stato di ciascun produttore. La seconda usa una vista separata con scritture proprie e riferimenti in sola lettura ai prodotti validi di B. Un record mutabile o un database SQLite condiviso in scrittura renderebbe il confronto invalido.

**Esempio.** `passes/1/flow-links.json` conserva i collegamenti degli strumenti. `passes/2/flow-links.json` include anche quelli prodotti dal codice con le regole validate di `passes/2/flow-rules.json`. La lettura di un file mancante nella prima vista non cerca un omonimo nella seconda o in una vecchia analisi.

I nomi indicano spazi logici proposti. Un risolutore per passata deve coprire anche i lettori che oggi cercano file accanto a `manifest.sqlite`. Ogni riuso attraversa il controllo di validità del prodotto. I prodotti derivati da input cambiati vengono ricalcolati. Se un’ipotesi cambia le condizioni della prova che la sosteneva, rimane pendente fino a una verifica indipendente.

Il coordinatore pubblica atomicamente il riferimento alla vista conclusa. Annullamento, arresto o errore non sovrascrivono B né l’ultima vista completa. Senza profilo utilizzabile si pubblica B con la causa della mancata revisione. Un’analisi incompleta espone le lacune e mantiene le regole di arresto e prosecuzione dei passi indipendenti.

### 2.4 Journal, piano e App

**Esempio.** Il passo 4 riparte nella seconda passata. L’App mostra «Passata 2 di 2 · Moduli» e permette di consultare gli esiti 5–9 della prima. Tornando alla stessa analisi non avvia una seconda generazione delle schede.

- `events.Bus.emit` riceve dal contesto `analysis_id`, `pass`, `attempt` e una sequenza ordinata. Il journal distingue apertura, chiusura e interruzione di ogni passata. I vecchi eventi senza `pass` appartengono alla modalità storica singola.
- `plan.current` espone la passata attiva, le due viste e lo stato complessivo. `plan._steps` applica il proprio `floor` all’interno di una sola passata e del tentativo pertinente. Un riavvio invalida solo i prodotti dipendenti della vista interessata.
- Il campo booleano `pass` del rapporto dell’indicizzatore mantiene il significato attuale. `pipeline.execute` conserva `pipeline_complete` nel rapporto privato di ciascuna passata secondo le condizioni di assemblaggio esistenti. Il coordinatore espone la conclusione globale solo dopo la pubblicazione terminale. `engine_pass.pass_state` e il servizio consultano prima il coordinatore per le analisi doppie. Una base conclusa con seconda passata attiva non è un’analisi `fresh`.
- `App._follow` segue lo stato complessivo. Nella nuova modalità registra una sola volta la vista pubblicata e non invoca automaticamente `link()`, `map()` o `consolidate_cards()`. I compiti previsti restano nella pipeline. Nessun rilancio alla fine della prima passata, alla riapertura o dopo un annullamento.
- Alla ripresa, il coordinatore verifica l’ultimo punto salvato e le impronte. Un’esecuzione dagli effetti incerti richiede riconciliazione prima di ogni tentativo. Una vista parziale resta identificabile come tale.

### 2.5 Passo 7 · eseguire solo le differenze autorizzate

**Esempio.** Un negozio è già stato esplorato. La revisione propone di cambiare gli argomenti del comando per il pannello. Daodan conserva il risultato del negozio e presenta solo il nuovo comando per la scelta. Senza selezione il pannello resta da verificare.

1. Confrontare piano, identità del comando, argomenti, directory, build, ambiente, obiettivo di osservazione e validità del risultato. Riutilizzare le osservazioni equivalenti. Una nuova descrizione non avvia Kiri.
2. Una nuova osservazione può usare un avvio dichiarato ammesso dalla politica originale oppure una selezione ancora valida per il comando esatto. Rispettare `run_commands=none`, rifiuti e limitazioni del perimetro. Una proposta nuova o modificata richiede selezione esplicita, anche dopo una correzione.
3. Le due passate condividono le decisioni ancora valide della stessa analisi. Applicare le regole di `egress.decide` per host e sessione. Un nuovo host richiede la decisione prevista. Un permesso «una volta» scade con l’analisi e non diventa permanente.
4. Riutilizzare un accesso soltanto se il meccanismo esistente conferma sessione, identità, destinazione e validità. Raggruppare in App le richieste identiche ancora pendenti. Se il login scade, chiedere un nuovo intervento. Credenziali e cookie restano fuori da prompt, chiavi di cache e journal.

## 3. Revisione e consolidamento

**Esempio.** Un modulo di Cedar usa una libreria soltanto nei test. La revisione del passo 4 può rettificarne il ruolo anche se il piano di avvio resta identico. Il consolidamento del passo 8 può poi spiegare quali parti del flusso di acquisto hanno una prova di esecuzione.

| Aspetto | Revisione intermedia | Consolidamento finale |
| --- | --- | --- |
| Domanda | Quale elemento è corretto, manca o va rettificato? | Quali responsabilità e percorsi si possono descrivere con le prove disponibili? |
| Input | Prodotto corrente, valore iniziale anche assente, prove pertinenti di B, vincoli del singolo proprietario | Vista stabilizzata dei passi 1–8, differenze da B, percorsi numerati, fonti, lacune e conflitti residui |
| Istruzioni | Controllare identità e completezza, cercare omissioni, indicare il fatto discriminante, astenersi quando manca | Correlare risultati già disponibili, citare percorsi esistenti, distinguere possibilità e osservazioni, segnalare verifiche aperte |
| Risultato | Conferma, integrazione, deduzione, correzione, contestazione o incertezza per soggetto | Sintesi, riferimenti a elementi già prodotti, divergenze e richieste di verifica |
| Controllo | Il proprietario verifica revisione, pertinenza e cambiamenti ammessi prima che il consumatore legga la vista | Daodan verifica appartenenza, direzione, continuità, attribuzione e grado di prova di ciascun tratto |
| Effetto | Migliora il risultato locale e, se serve, l’input dei passi successivi | Arricchisce mappa e schede. Una richiesta che cambierebbe la base rimane pendente |

La revisione può aggiungere un elemento mancante o proporre una diversa interpretazione. Una correzione deve indicare il valore precedente e la prova che distingue le alternative. Un accordo del modello da solo non alza la certezza. Una contestazione conserva il dato precedente e il dissenso. Il codice del dominio evita duplicati, applica soltanto le modifiche previste e conserva l’originale. Errori di lettura, versioni risolte, osservazioni e verdetti di sicurezza richiedono una verifica del produttore competente.

**Esempio.** La revisione del modulo A identifica un avvio già dichiarato. Il pianificatore B riceve il riferimento validato, applica le scelte della persona e può riusare un’osservazione. Se A migliora soltanto la descrizione del modulo, B conserva il piano corrente.

### 3.1 Revisione cumulativa dal primo passo a quello corrente

**Esempio.** Nella variante che usa solo i risultati disponibili fino al passo corrente, al 4 il negozio Arco sembra avere una sola interfaccia. Al 6 emerge una rotta amministrativa. Al 7 una nuova osservazione la attribuisce a un altro avvio. Il revisore può riaprire la classificazione del 4 e spiegare quale prova ha cambiato la conclusione.

La variante da provare consente di **riesaminare ogni conclusione dal passo 1 al passo Y**. Il passo corrente fornisce l’occasione della verifica. La sua responsabilità di scrittura rimane circoscritta. Il coordinatore affianca al compito una vista di sola lettura dei risultati correnti 1…Y, distinta dalle prove storiche di B. Nessuna modifica agli input v1 del passo.

| Quando | Perimetro riesaminabile | Domanda nuova |
| --- | --- | --- |
| Dopo i fatti del 4 | 1–4 | Inventario, sorgenti e stack giustificano moduli, ruoli e UI? |
| Dopo i fatti del 6 | 1–6 | Quali attribuzioni precedenti sono incompatibili con chiamate e ingressi? |
| Al 7, con esiti disponibili | 1–7 | Le osservazioni confermano il modulo, la superficie e l’avvio associati alle azioni? |
| All’8, prima della sintesi | 1–8 | Quali interpretazioni precedenti non reggono alla prova dei percorsi costruiti? |

Questi sono punti possibili, senza obbligo di quattro chiamate aggiuntive. Una verifica cumulativa può sostituire la verifica locale quando ne copre il contratto. Al 7 la pianificazione precede Kiri. La revisione delle nuove osservazioni non rilancia automaticamente la pianificazione. La sintesi finale resta una domanda distinta.

| Strategia | Input e istruzione per la revisione |
| --- | --- |
| Integrale, da zero | Ripartire dai fatti originali ammessi di 1…Y. Ricostruire ogni conclusione senza vedere i giudizi IA precedenti. Per ciascun soggetto citare prove favorevoli, contrarie o mancanti. |
| Incrementale | Partire dall’indice delle conclusioni, delle fonti e delle differenze. Recuperare gli originali pertinenti e riesaminare anche le conclusioni precedenti che condividono quelle prove. Se le dipendenze sono incerte, ampliare il perimetro fino al riesame integrale consentito dal budget. |

Nella prima strategia il coordinatore confronta il giudizio indipendente con la vista corrente **dopo** la risposta. In entrambe distingue i fatti originali dagli effetti di decisioni IA già applicate. Il pacchetto può essere suddiviso per soggetto. Ogni parte indica copertura, esclusioni e input indisponibili. Un campione o un taglio per limiti del modello non vale come verifica integrale.

### 3.2 Come torna una correzione a un passo precedente

**Esempio.** Un avvio di Cedar ha una nuova etichetta. La mappa può mostrarla subito dopo la validazione. Se cambia invece il modulo proprietario, la vecchia osservazione non basta a dimostrare la nuova attribuzione.

1. Il compito restituisce gli identificativi esaminati, i casi irrisolti e le conclusioni motivate secondo i contratti dei rispettivi domini. Daodan confronta il risultato con la vista corrente e produce un rilievo per ogni differenza con proprietario, soggetto, campo, revisione, valore iniziale, proposta, prove e motivo. Il coordinatore ricava dai prodotti letti i consumatori interessati. Il modello non decide quali passi eseguire.
2. Il proprietario convalida la proposta contro il proprio contratto. Una rettifica che riguarda un fatto degli strumenti richiede la prova dello strumento competente. Un rilievo senza prova sufficiente rimane pendente.
3. Per un’annotazione indipendente, pubblicare la rettifica nella vista della seconda passata. Se la rettifica cambierebbe un input già consumato, mantenere coerente la versione pubblicabile e segnalare insieme il rilievo e i derivati da riverificare. Riprendere dal produttore soltanto in una nuova sessione esplicita, con i controlli del §2. Nessun salto indietro nel registro.
4. Registrare quali conclusioni sono state davvero riesaminate. Il silenzio su un elemento non vale come conferma. Un giudizio precedente e un suo derivato non sono due prove indipendenti.

La base B contiene già tutti i passi. Se al 6 o al 7 si ritrovano gli stessi fatti di B, il semplice avanzamento del numero di passo non aggiunge informazioni. Per questo la prova distingue l’effetto di rivedere tutto da quello di ricevere prove nuove. Per misurare la variante strettamente progressiva, escludere anche i dati successivi di B e i loro derivati. Se questa variante offre gli stessi risultati, si può valutare di eliminare il primo giro completo.

## 4. Matrice dei nove passi

Per ogni riga la prima passata esegue il lavoro degli strumenti. Nella seconda Daodan riusa o ricalcola quel lavoro prima di valutare un intervento IA. Un compito richiede un profilo abilitato, una domanda aperta, prove utilizzabili, un esito verificabile e un budget. Le righe descrivono anche come i dati confluiscono nella vista finale.

| Passo | Revisione durante la seconda passata | Contributo al risultato finale |
| --- | --- | --- |
| 1 · Elenco file | Solo strumenti. Verificare perimetro, esistenza ed esclusioni. | Il codice collega esclusioni e riferimenti ai moduli identificabili. |
| 2 · Lettura codice | Solo strumenti. Conservare errori e copertura del parser. | Il codice associa mancate letture a file e simboli noti. |
| 3 · Stack | Solo strumenti. Conservare dichiarazioni e versioni in `stack.json`. | Il passo 4 può confrontare i ruoli con gli usi indicizzati in B. |
| 4 · Moduli e interfacce | Valutare separatamente `stack_review`, `runnable`, `hosts` e la rilevazione UI. Verificare ruolo, avviabilità, destinazioni e bersagli con dichiarazioni, indice e osservazioni. | Fornire al piano e alla mappa attribuzioni controllate. Una menzione di host non dimostra traffico né lo autorizza. |
| 5 · Collegamento chiamate | Solo strumenti. Risolvere le chiamate, conservare alternative e lacune. | Dare riferimenti statici ai passi 6 e 8. Le tracce si confrontano per identità verificata. |
| 6 · Punti di ingresso | Classificare forme ambigue e controllare regole sugli ingressi pertinenti. | Offrire al grafo ingressi e prove, con le ambiguità residue. |
| 7 · Avvio e osservazione | Proporre avvii o rettifiche sulla diagnostica ammessa. Applicare le regole del §2.5. | Solo le osservazioni attribuibili a un’esecuzione in Kiri documentano il comportamento a runtime. |
| 8 · Grafo | Proporre regole per i casi irrisolti. Daodan valida le regole e costruisce gli archi. | Sintetizzare flussi già verificabili, motivare divergenze e generare schede. |
| 9 · Dipendenze | Solo strumenti. Usare fatti grezzi dell’inventario, catalogo locale e motore delle versioni. Escludere le reinterpretazioni IA. | Collegare i verdetti tramite identità verificabili. Nessuna deduzione sull’esposizione basata sul solo nome. |

### 4.1 Collocazione dei quattro compiti del grafo

**Esempio.** Il passo 6 ha già classificato una forma d’ingresso del negozio. Il passo 8 usa la regola validata e si concentra sui collegamenti ancora ambigui. Il contatore mostra un solo tentativo di classificazione per quella domanda.

| Ordine nella passata 2 | Funzione di `graph_consolidation.py` | Responsabilità nella proposta |
| --- | --- | --- |
| 6 | `classify_entry_shapes` | Proporre regole `ingresso` per forme sconosciute. Registrare esito e impronta delle prove, anche per astensione o lacuna. |
| 8, prima di `AssembleGraph.routes` | `consolidate_links` | Consumare l’esito del 6. Eliminare in questa modalità la chiamata interna ripetuta a `classify_entry_shapes`. Validare le regole con `flows.validate_rules`, verificarne l’effetto sui fatti e ricostruire i collegamenti con il codice di `flows`. |
| 8, dopo la costruzione dei percorsi | `consolidate_system_map` | Verificare sequenze già numerate tramite `flow_paths.record`. Conservare revisioni e mappa in `entry-reviews.sqlite` e `system-map.json`. |
| 8, dopo la mappa | `consolidate_cards` | Validare le schede di flusso e di codice prima di aggiornare `flow-cards.json` e `cards.sqlite`. |

Gli ultimi due compiti leggono una revisione stabile del grafo. Un nuovo collegamento necessario è una lacuna assegnata al proprietario. Il modello non produce coppie di estremi, origine, generatori o grado di certezza. Il codice può costruire archi a partire da regole validate nella fase precedente.

### 4.2 Chiusura dopo il passo 9

**Esempio.** Una dipendenza vulnerabile appartiene a un modulo di Cedar. La vista identifica quel modulo e i percorsi a cui partecipa. Se manca la prova che il codice vulnerabile venga eseguito, la vista riporta il limite.

La sintesi IA termina **nel passo 8**. Alla chiusura il coordinatore proietta sulla vista i fatti disponibili, compresi gli esiti aggiornati del 9. Incrocia inventario, esclusioni, `modules.json`, `sem_coverage`, `flow-links.json` e `security.json` per identità di file, modulo, simbolo o componente con versione. Per ogni relazione conserva la fonte. Dove manca una chiave univoca lascia la lacuna. Anche B dispone di questa proiezione deterministica per il confronto.

Questa operazione di lettura e pubblicazione rimane esterna a `Registry`. Non aggiunge un passo, non chiama Mukade e non rimanda il verdetto di sicurezza al passo 8. Se un nuovo fatto rende obsoleta una sintesi, il coordinatore la indica come da riesaminare e conserva i dati attuali. Nessuna terza passata automatica.

## 5. Responsabilità del codice

| Sede | Responsabilità proposta |
| --- | --- |
| `daodan/core/pipeline/`, contesto e coordinatore | Ordinare le sessioni, risolvere la vista e le prove, verificare dipendenze, autorizzazioni e validità, pubblicare lo stato. |
| Compito nel dominio o in `delegated_tasks/` | Definire soggetti, condizioni di attivazione, dati ammessi, schemi, istruzioni, limiti, turni, controlli per elemento ed esito del silenzio. Riusare `given`, `asked`, `check` ed `ensure` dove presenti. |
| `delegated_tasks.run` e chiamata condivisa | Eseguire un turno, applicare le protezioni comuni, rendere disponibili causa e misure. |
| `engines.py` | Risolvere il profilo ammesso, dialogare con Mukade, gestire trasporto, annullamento e tentativi. |
| `ui_context._EngineUIModel` | Adattare le prove UI mantenendo il percorso locale per la mascheratura. Conservare il contratto autonomo di `daodan.ui`, indipendente da `daodan.core`. |
| `graph_consolidation.py` e consumatori | Controllare regole, percorsi e schede con i rispettivi validatori. Applicare solo modifiche ammesse nella vista della passata. |

Identificare il contratto per passo, funzione, modalità e versione. Tenere insieme schema locale, dati trasmessi, schema di risposta, istruzioni, esempi e test. Documentare per ciascuno il consumatore, le cause di arresto e la misura di efficacia. I nomi `ui.review/v1` e `ui.consolidation/v1` del §7 sono proposti. Il primo appartiene all’adattatore UI del 4, il secondo è una specializzazione della sintesi dei percorsi dell’8. Non occorre un secondo esecutore o una chiamata aggiuntiva per ogni interfaccia.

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

**Esempio.** Il modello chiede la prova `r7` offerta nella domanda. Daodan la trova nella base e la aggiunge al turno successivo. Una seconda richiesta identica senza nuove prove chiude il dialogo con la lacuna residua.

Il compito sceglie se ammettere una proposta, un’astensione o una richiesta di contesto. Daodan verifica che il riferimento sia offerto, valido e non già esaurito. Il modello non apre file, non seleziona versioni e non ottiene nuovi permessi. Il compito termina con risposta conclusiva, nessuna nuova prova, annullamento o esaurimento di un limite. Definire prima della chiamata turni, dimensioni, durata e costi consentiti. Se un limite obbligatorio non è applicabile, segnalare il blocco.

Un tentativo transitorio ripete la stessa richiesta entro il budget. Un nuovo turno contiene prove o un errore di validazione utile previsto dal compito. Nessuna ripetizione automatica per troncamento o per ottenere una decisione diversa.

| Dati locali | Regola proposta |
| --- | --- |
| Identità | Analisi, passata, compito, contratto, modalità, domanda, turno, tentativo e impronte delle prove. |
| Causa | Distinguere disabilitato, non disponibile, input trattenuto, annullato, scaduto, errore motore, troncato, invalido, astensione ed esito valido. |
| Misure | Propagare da `_ask_outcome` token di ingresso e uscita, importo, valuta o unità e durata del fornitore se presenti. Misurare separatamente il tempo trascorso con orologio monotono. Il timeout configurato è un limite. |
| Rendiconto | Contare tutti i tentativi anche falliti. Distinguere dati ignoti da zero e totali parziali da totali completi. Un riuso non addebita di nuovo l’inferenza originaria. |

## 7. Il pannello ordini di Cedar

**Esempio.** Cedar dichiara `s1` in `apps/shop` e `s2` in `apps/admin`. La persona ammette l’esplorazione di entrambi. La prima passata registra ingressi e controlli tramite gli strumenti, mentre `ui.json` e `runnable-box.json` restano `stub`. Al passo 4 della seconda passata si chiede la prima classificazione IA del pannello.

Gli esempi sono fittizi. I JSON mostrano i contratti applicativi proposti, prima della codifica di trasporto. Identificativi, passata e validità sono controllati localmente. La radice dell’app e la directory di lavoro del comando sono attributi distinti anche quando coincidono.

### 7.1 Revisione del passo 4

**Istruzione.** Verifica il tipo di interfaccia e il riferimento all’avvio. Distingui un’applicazione dalla documentazione e da un ambiente di prova. Cita le prove determinanti. Se manca un riscontro, chiedi una delle prove offerte oppure dichiara l’incertezza.

**Prima richiesta di Daodan**

```json
{
  "contract": "ui.review/v1",
  "question": "q4",
  "subject": {"id": "admin", "root": "apps/admin", "kind": null},
  "evidence": [
    {"id": "e1", "source": "B", "step": 4, "start": "s2", "cwd": "apps/admin"},
    {"id": "e2", "source": "B", "step": 6, "module": "admin", "page": "/orders"}
  ],
  "available": [{"ref": "r7", "kind": "observed_controls", "start": "s2"}]
}
```

**Richiesta di contesto del modello**

```json
{
  "question": "q4",
  "status": "need_context",
  "requests": [{"ref": "r7", "reason": "distinguish_app_from_docs"}]
}
```

Il contratto di esempio consente un solo approfondimento. Daodan verifica la validità di `r7` e ripete i dati necessari per un turno indipendente.

**Seconda richiesta di Daodan**

```json
{
  "contract": "ui.review/v1",
  "question": "q4",
  "subject": {"id": "admin", "root": "apps/admin", "kind": null},
  "evidence": [
    {"id": "e1", "source": "B", "step": 4, "start": "s2", "cwd": "apps/admin"},
    {"id": "e2", "source": "B", "step": 6, "module": "admin", "page": "/orders"},
    {"id": "e3", "source": "B", "step": 7, "start": "s2", "page": "/orders",
     "controls": ["Filtra ordini", "Apri ordine"], "event": "order_opened"}
  ],
  "available": []
}
```

**Risposta intermedia**

```json
{
  "question": "q4",
  "status": "proposal",
  "subject": "admin",
  "action": "classify",
  "field": "kind",
  "before": null,
  "after": "app",
  "start": "s2",
  "evidence": ["e1", "e2", "e3"]
}
```

Daodan controlla soggetto, valore iniziale, modulo e identità dell’avvio. Il tipo `app` rimane un’interpretazione del modello. Il gesto registrato resta un’osservazione. Per costruire un bersaglio UI servono anche tecnologia, superficie e comando verificati secondo il contratto nativo. Una proposta su `s2` lascia intatto `s1`.

**Esempio.** Se due avvii di Cedar competono per la stessa radice normalizzata `.`, l’App può selezionare un’alternativa. Non può certificare che entrambe siano state esplorate nella stessa selezione.

Oggi `dynamic.app.chosen` e `_picked` riducono la selezione degli avvii a una voce per radice. Il piano riflette questa scelta. Due nomi di app nel prompt non risolvono la collisione. Per distinguerle occorrerebbe prima propagare un’identità di avvio comune a piano, selettore, esecuzione, tracce e osservazioni. Fino ad allora l’attribuzione ambigua resta aperta.

### 7.2 Consolidamento del passo 8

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

L’adattatore separa i controlli pendenti dalla decisione per `flow_paths.record`. Daodan risolve i numeri nella scheda della stessa revisione, controlla continuità, dati per tratto ed effetto terminale. Ricostruisce gli archi dagli originali. Se manca l’effetto, la decisione resta irrisolta. Le prove `e4` ed `e5` non creano un arco verso il gestore. Scambiare le risposte fra `q4` e `q8`, citare un numero estraneo o inviare `links`, `from`, `to` o un grado di certezza fa fallire la validazione.

## 8. Validazione e riuso

### 8.1 Tenere distinta la proposta dall’effetto

**Esempio.** Il modello restituisce `kind: cli` e `runnable: false`. Oggi `runnable.check` può segnalare `box_module_inconsistent`, ma `runnable.units` esclude comunque il modulo se il valore è `false`. Anche un `false` privo di classificazione può escluderlo.

La variante da provare richiede una **modifica esplicita a `runnable.units`** e ai consumatori che pianificano o rivedono i comandi. Applicare l’esclusione solo se la classificazione è completa, coerente e ammessa dal contratto. Altrimenti conservare la risposta, segnalare il conflitto e tenere il modulo fra i candidati. La scelta dei test resta separata dall’avvio autonomo. La permanenza nel piano non autorizza l’esecuzione.

Per ogni elemento conservare domanda, modalità, revisione, soggetto, valore iniziale, proposta, fonti, esito e motivazione. Verificare che gli identificativi citati appartengano alla domanda e che gli originali siano ancora validi al momento della pubblicazione.

| Esito | Azione |
| --- | --- |
| Proposta valida | Pubblicare nella sola vista ammessa, con provenienza e dipendenze. |
| Astensione o omissione | Conservare il dato disponibile, registrare il motivo o il soggetto senza risposta. Un’omissione non produce `no_ui`. |
| Risposta parziale integra | Accettare elementi indipendenti solo se il contratto lo consente. Mostrare la copertura effettiva. |
| Duplicato, conflitto, prova estranea o obsoleta | Scartare l’effetto dell’elemento interessato e registrare il motivo. Una risposta recente da sola non risolve il conflitto. |
| Busta troncata o struttura principale invalida | Scartare l’intero turno. Solo esiti indipendenti di turni precedenti già convalidati possono restare. |
| Motore assente, errore, input trattenuto o limite raggiunto | Distinguere le cause. Mantenere i prodotti indipendenti disponibili. |
| Annullamento | Fermare i turni, le esecuzioni e la pubblicazione incompleta. Conservare B e l’ultima vista conclusa. |

### 8.2 Quando una risposta è ancora applicabile

**Esempio.** La persona cambia profilo conservando gli stessi file. Daodan non riapplica la classificazione UI ottenuta col profilo precedente. Una nuova regola che cambia le relazioni porta a ricalcolare collegamenti, percorsi e schede dipendenti nella seconda vista.

La chiave comune comprende contratto e modalità, perimetro di revisione, versioni di compito e validatore, schemi di richiesta e risposta, istruzioni effettive, prove e dipendenze, limiti, politica di mascheratura, profilo e identità stabile del servizio se disponibile. Escludere segreti e credenziali. Separare le viste anche a parità di contenuto. A ogni lettura ricontrollare autorizzazioni, completezza, validità dei riferimenti e compatibilità della provenienza. Un fallimento non soddisfa una nuova domanda.

| Punto critico attuale | Modifica richiesta |
| --- | --- |
| `ui_context._inputs_digest` tiene conto di inventario, versioni e prodotti ma non dell’intero contratto IA | Integrare l’impronta comune per `ui.json`. Uno stato `ran` da solo non basta. |
| `consolidate_links` può uscire con `project_rules` presente | Verificare origine e impronta delle regole rispetto a snapshot, profilo e contratto. Conservare separatamente regole umane valide. Ricalcolare le derivate superate prima di `routes`. |
| `delegated_tasks.digest` può conoscere soltanto il nome dell’endpoint | Se manca una revisione stabile e verificabile del servizio remoto, limitare il riuso alla stessa analisi e configurazione. Registrare data e profilo. L’alias da solo non autorizza il riuso tra analisi. |

## 9. Verifiche e misure

### 9.1 Casi di accettazione della proposta

Questi casi descrivono verifiche da implementare. Non sono risultati di una corsa delle due passate.

| Caso | Esito atteso |
| --- | --- |
| Profili per compito e UI, motore iniettato e vecchi prodotti IA già su disco | Nella prima passata zero chiamate e stessi fatti di una vista pulita. Kiri rimane disponibile per gli avvii ammessi. |
| Regole IA, aggiornamento di una scheda e riavvio del 4 nella seconda passata | B resta immutato, inclusi i collegamenti e lo stato dei passi 5–9. Nessuna chiusura prematura o doppia sintesi in App. |
| Avvio equivalente, nuovo comando proposto, nuovo host o login scaduto | Riuso solo nel primo caso. Negli altri si applicano le rispettive decisioni senza duplicare richieste valide. |
| Avvii distinti, radice condivisa, UI omessa o risposta vuota | Distinguere l’avvio osservato, conservare gli altri candidati e lasciare esplicita l’attribuzione ambigua. |
| Risposta UI, grafo o compito delegato con prefisso JSON valido e `truncated=true` | Nessun recupero del prefisso, scrittura o riuso. Causa distinta e misure disponibili conservate. |
| Segreto riconoscibile solo dal percorso o a cavallo del ritaglio | Controllo sul file completo prima del taglio e verifica finale. Nessun invio se un controllo fallisce. |
| Annullamento durante l’attesa o richiesta ripetuta di una prova | Nessun tentativo ulteriore. Stato annullato o lacuna motivata secondo la causa. |
| Stessi sorgenti e diverso profilo, prompt, schema o servizio remoto senza revisione stabile | Invalidare i riusi interessati secondo il §8.2, comprese regole e viste derivate. |
| Attribuzione del 4 contraddetta al 7, oppure semplice rettifica descrittiva | Nel primo caso esporre i dipendenti da riverificare. Nel secondo mantenere il piano valido. |
| Percorso discontinuo, numero assente, arco suggerito, richiesta osservata senza esecuzione server | Nessun arco o effetto inventato. Il gestore rimane da verificare. |
| `runnable: false` incoerente e comando di test valido | La variante conserva il candidato e il test. Confrontare con l’esclusione attuale. |
| Proiezione finale con CVE e identità di modulo incerta | Zero chiamate dopo l’8. Conservare il verdetto senza attribuire l’esposizione a un percorso incerto. |

### 9.2 Misurare il valore del riesame

**Esempio.** Due strategie trovano lo stesso errore al 7. Una lo poteva già correggere al 4 con i dati di B. L’altra ha avuto bisogno di una nuova osservazione. Il rapporto distingue il momento della scoperta dalla disponibilità della prova.

Confrontare sulle stesse revisioni, con strumenti e autorizzazioni uguali, etichette indipendenti e condizioni di arresto fissate prima della prova.

1. Misurare gli strumenti soli e poi il miglior incrocio deterministico degli stessi fatti. Attribuire al codice i miglioramenti ottenuti senza inferenza.
2. Confrontare revisione locale, riesame integrale 1…Y e riesame incrementale del §3.1. Tenere costante l’accesso a B e registrare ogni differenza di copertura. Ripetere senza i dati successivi di B per misurare se la prima passata completa serve davvero.
3. Misurare separatamente il contributo della sintesi finale e quello delle nuove osservazioni in Kiri. Non attribuire all’IA un vantaggio dovuto soltanto a un permesso o a un’esecuzione aggiuntiva.

Per ogni strategia riportare per progetto errori presenti, inviati e correggibili, recuperi confermati, errori introdotti, false aggiunte e contestazioni, risultati persi, flussi dimostrati e lacune. Evidenziare le correzioni di passi precedenti trovate solo dal riesame integrale e le conclusioni corrette che ogni variante ha peggiorato. Registrare turni, tentativi, riusi, durata, token e costo con copertura dei dati. Separare tempo e avvii di Kiri. Scegliere per compito usando il guadagno verificato a parità di budget, con soglie dichiarate prima della misura.

**Esempio.** Nel [campione storico di Stack Review](../../../benchmarks/stack-review/README.md#which-errors-reach-the-model), su 132 errori etichettati ne è arrivato uno al modello e nessuno era correggibile. I 18 errori di NormCap del campione non sono arrivati al modello. Questa prova misura la disponibilità degli input.

Per D21.2 eseguire prima `received.py` sui nuovi input. Servono almeno due progetti in `possible_wins` per procedere al confronto con inferenza. È un prerequisito del benchmark. Per usare nuove misure come soglie occorre prima conservare nel repository revisione, input, etichette, procedura rieseguibile e risultati.

## 10. Ordine di adozione

1. **Isolare la base.** Introdurre politica di esecuzione, viste, persistenza, journal e stato complessivo. Provare una prima passata completa anche in presenza di vecchi prodotti IA.
2. **Condividere il turno tramite Mukade.** Riprodurre risposte registrate nei tre adattatori e verificare protezioni, errori, troncamento e misure.
3. **Provare l’intero percorso su una UI.** Usare prima casi controllati come Cedar. Confrontare i tre metodi di revisione su progetti con zero, una e più interfacce. Separare il riconoscimento dalla possibilità di avvio e dalla sintesi finale.
4. **Decidere per compito.** Per `runnable` verificare separatamente ruolo e filtro. Per `stack_review` misurare prima le prove indicizzate. Per `hosts` distinguere il ruolo del file dalla destinazione e coordinarsi con I2.

Restano aperti budget, soglie di adozione, punti di revisione utili e attivazione predefinita. Il protocollo condiviso non abilita automaticamente alcun compito.

## Riferimenti

- [Roadmap · IA nei nove passi](../../roadmap.md#ia-nei-nove-passi) e [misure del passo 4](../../roadmap.md#come-misurare-il-passo-4)
- [Contratto dei nove passi](../pipeline-contract.md#the-nine-steps) e [registro della pipeline](../../../daodan/core/pipeline/__init__.py)
- [Proposta di isolamento delle due passate](../../adr/2026-12-27-isolate-the-tool-baseline-across-two-analysis-passes.md)
- [Protocollo IA](../../architecture/services/ai-task-protocol.md) e [inventario delle chiamate](../../architecture/services/ai-touchpoints.md#inventory)
- [Piano I2 · Indirizzi e connessioni](../../plans/indirizzi-e-connessioni.md)
- [Consolidamento del grafo](../../../daodan/core/graph_consolidation.py) e [verifica dei percorsi](../../../daodan/core/flow_paths.py)
