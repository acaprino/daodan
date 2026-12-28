# Piano per l’IA in una sola corsa in avanti: grafo completo, contesto essenziale, risposta verificabile

[Specifica v0.6](../specs/proposed/ia-revisione-cumulativa.md) · [Decisione proposta](../adr/2026-12-27-call-models-on-complete-evidence-with-minimal-verifiable-context.md) · [Linea di zero senza IA](../../benchmarks/step4-baseline/README.md) · [Misura del riesame](../../benchmarks/run-review/README.md) · [Stato del filone](../roadmap.md#ia-nei-nove-passi)

**Stato al 27 dicembre 2026**, su `develop` a `f40e1e343`. Turno comune Mukade, contratto UI per omissione, esclusioni coerenti in `runnable.units`, chiavi di riuso per `ui.json` e `flow-rules.json` e linea di zero `fast` sui 254 casi sono in `develop`. La [misura delle quattro chiamate del passo 4](../../benchmarks/step4-value/README.md#result) è fatta. Il principio del proprietario, dello stesso giorno: le integrazioni IA restano, e si sperimenta e si misura che cosa dare al modello e come porre la richiesta. Nessun esito di una misura è togliere un’integrazione. Gli incrementi qui sotto seguono l’ordine delle cinque priorità fissate dal proprietario: **1. Completezza → 2. Correttezza → 3. Efficacia → 4. Efficienza → 5. Misurazione**.

**Esempio.** Cedar dichiara `apps/shop` e `apps/admin` e importa un pacchetto di traduzioni in un solo file. Con gli incrementi 1–3 i passi 1–5 costruiscono il grafo completo e incrociano l’import senza IA; a fine passo 6 `runnable` e `daodan.ui` girano una sola volta vedendo già `premap.starts` e le pagine del 6; al passo 8 `budgeted_maximum_coverage`, lo slicing a 1 hop attorno a `site` e l’ordine topologico di Tarjan sintetizzano flussi e schede senza tagli ciechi. Solo alla fine (incremento 4) si rimisura il guadagno netto contro la linea di zero.

**Metodo.** Ogni incremento è autonomo, parte da test positivi e negativi che falliscono sul comportamento attuale e applica la modifica minima. Ogni algoritmo su grafo ha una sola implementazione con nome in [`daodan/core/graph_algorithms.py`](../../daodan/core/graph_algorithms.py) e la propria riga in [`docs/architecture/algorithms.md`](../architecture/algorithms.md). La documentazione si aggiorna nella stessa pull request del codice.

## Vincoli

- **Passi meccanici senza IA:** nessuna chiamata al modello ai passi **1, 2, 3, 4, 5 e 9** (una volta attuato l’incremento 2, `FindModules` diventa puramente deterministico).
- **Grafo intatto su disco:** nessuna proiezione o riduzione per il prompt modifica o cancella fatti, `gaps` o `conflicts` registrati dagli strumenti.
- **Un solo proprietario per record:** le valutazioni statiche scritte a fine passo 6 non vengono riscritte dai passi 7–8; ciò che l’esecuzione chiude lo scrivono gli strumenti del passo 7; il passo 9 legge solo i fatti grezzi.
- **Isolamento a IA spenta:** senza profilo attivo nessuna risposta, regola chiesta dall’analisi o scheda di corse precedenti produce effetti.
- **Niente build o test sulla macchina di sviluppo:** tutto gira su GitHub Actions (`Verify` su ogni push/PR; prove vere in Kiri solo su richiesta esplicita del proprietario in quella richiesta).
- **Un «Esempio.» prima di ogni controllo o caso limite** nelle pagine toccate.

## Che cosa è già fatto in `develop`

- [x] Turno comune tramite Mukade (`delegated_tasks.turn`), con rifiuto delle risposte troncate prima del parsing JSON, annullamento e mascheramento per percorso intero nei tre adattatori (PR 270 e 271).
- [x] `daodan.ui` decide solo per le cartelle che nomina e scarta il solo comando invalido con `ui_command_rejected` (PR 269, [ADR](../adr/2026-12-27-let-a-ui-model-speak-only-for-the-interfaces-it-names.md)).
- [x] Esclusioni coerenti in `runnable.units`: un verdetto `runnable: false` che viola `module_taxonomy.validate_module_classification` o manca di classificazione lascia il modulo nel piano (`5eda76f28`, PR 274).
- [x] Chiavi di riuso per `ui.json` e `flow-rules.json` (PR 277, `f40e1e343`): `ui_context._inputs_digest` include il motore senza credenziali; `flow-rules.json` separa le regole fornite (incluse quelle richieste tramite `codebase_map_flows` o «Collega le chiamate») da quelle chieste dall’analisi (`_current_rules`), ricalcola le seconde quando cambiano input o motore e le disattiva, insieme alle forme classificate dal modello, a IA spenta.
- [x] Riesame IA dopo Kiri: misurato su 18 progetti e scartato ([§1.2 della specifica](../specs/proposed/ia-revisione-cumulativa.md#12-perché-non-riesaminare-dopo-lesecuzione)).
- [x] Linea di zero senza IA [`benchmarks/step4-baseline/`](../../benchmarks/step4-baseline/README.md): 252 dei 254 casi acquisiti in modalità `container` il 27 dicembre, gli altri due solo in `fast` perché Windows non può scaricarli.
- [x] Misura delle quattro chiamate del passo 4, senza container ([`benchmarks/step4-value/`](../../benchmarks/step4-value/README.md#result), PR 278). Dice dove la richiesta di oggi è difettosa. `daodan.ui` porta le interfacce giuste da 5 a 33 su 40. La selezione di `runnable` toglie dal piano da 28 a 30 dei 35 moduli che non si avviano. Il tipo dei moduli è giusto nel 75–79% delle risposte. Le domande di `stack_review` non contengono nessuna delle 638 tecnologie mancanti. La risposta di `hosts` non ha lettori nella mappa né nell’App.
- [x] Dal 27 dicembre l’analisi non chiama `hosts` e `stack_review` (PR 280): si chiedono con `daodan delegate`. Non è un’eliminazione. Rientrano nell’analisi con la richiesta scelta dagli [esperimenti](#4-esperimenti-sulla-richiesta-e-chiusura) 2 e 3, non prima (decisione del proprietario, 27 dicembre).

## Incrementi in ordine di priorità

| Incremento | Priorità coperta | Dipende da | Risultato consegnato |
| --- | --- | --- | --- |
| [1. Grafo completo e fatti dell’esecuzione](#1-grafo-completo-e-fatti-dellesecuzione) | 1 · Completezza, 2 · Correttezza | Nulla | Incrocio deterministico pacchetti × indice del passo 5; niente `applicazione` su pagine senza controlli; avvio `ready` visibile sul modulo |
| [2. Chiamate statiche al punto giusto (fine Passo 6)](#2-chiamate-statiche-al-punto-giusto-fine-passo-6) | 3 · Efficacia | 1 | Passo 4 senza IA; `runnable`, `compose_services`, `daodan.ui` (con `premap.json` e pagine del 6) e `classify_entry_shapes` chiamati **una sola volta** a fine passo 6; `stack_review` e indirizzi dei servizi con la richiesta scelta dagli esperimenti |
| [3. Contesto essenziale e algoritmi nei Passi 6–8](#3-contesto-essenziale-e-algoritmi-nei-passi-68) | 4 · Efficienza | 1 (e 2 per `ui_context`) | `budgeted_maximum_coverage` in `graph_algorithms.py`; slicing a 1 hop attorno a `site`; spina BFS/0-1 BFS fino a `effect`; batching dei `flow_paths` per risorse condivise; schede simboli in ordine Tarjan bottom-up; layout a U (*Lost in the Middle*); filtro ricette `ready` al passo 7 |
| [4. Esperimenti sulla richiesta e chiusura](#4-esperimenti-sulla-richiesta-e-chiusura) | 5 · Misurazione | Nulla per gli esperimenti. 1, 2, 3 per la misura finale | Per ogni integrazione il contesto e la domanda che danno il risultato migliore; confronto finale su `step4-baseline` (`container`); passaggio dell’ADR ad `Accepted` |

---

## 1. Grafo completo e fatti dell’esecuzione

Priorità **1 (Completezza)** e **2 (Correttezza)**. Nessuna nuova chiamata IA: arricchisce il grafo con i fatti già raccolti dagli strumenti dei passi 5 e 7.

### 1.1 Incrocio deterministico dichiarazioni × indice del passo 5

**Esempio.** `shop-api` dichiara un pacchetto di traduzioni in `pyproject.toml` senza voce nel registro dei servizi, e lo importa in `api/i18n.py`. L’indice del passo 5 conosce già quell’import: Daodan registra l’uso verificato nel modulo senza chiedere nulla al modello, lasciando intatto `technologies.json` per il passo 9.

- [ ] In `tests/test_technologies.py` aggiungere il caso positivo (pacchetto dichiarato in un solo manifesto e referenziato in `engine-edges.sqlite` da un file del modulo → evidenza d’uso indicizzata esposta in `technologies.runtime_stack`) e i casi negativi (indice assente; riferimento da un altro modulo; `technologies.json` su disco invariato).
- [ ] In [`daodan/core/technologies.py`](../../daodan/core/technologies.py) (`runtime_stack`), estendere la lettura già presente di `engine_pass.indexed_dependencies(manifest)` per collegare a ciascun modulo i file del modulo che referenziano i suoi pacchetti dichiarati.
- [ ] Misurare l’incrocio prima di dichiararlo provato. In [`benchmarks/step4-value/`](../../benchmarks/step4-value/README.md#result) corregge 6 errori su 18 di NormCap senza falsi sui controlli, ma l’indice di NormCap è parziale e gli altri cinque progetti non ne hanno uno: per la regola nessun progetto è misurabile. Servono indici completi, cioè una prova vera su GitHub Actions, solo su richiesta del proprietario.
- [ ] Portare il sito indicizzato nelle domande di `stack_review`: verificare che `stack_review._module_sites` lo veda (niente falsi `one_place` sui pacchetti usati). È la variante B dell’[esperimento sullo stack](#4-esperimenti-sulla-richiesta-e-chiusura).

### 1.2 Fatti chiusi dall’esecuzione (senza riesame IA)

- [ ] **Nessuna `applicazione` da pagine vuote:** in `tests/test_codebase_map_dynamic_app.py` provare una cartella osservata dal browser con una pagina e zero controlli (nessun nodo `applicazione`, lacuna esplicita), contro una pagina con almeno un controllo e una finestra desktop senza pagine (entrambi restano `applicazione`). Applicare il filtro in [`visual._ui_nodes`](../../daodan/core/visual.py), verificando prima con `benchmarks/run-review/measure.py` su `counts.json` che spariscano i tre servizi di Robot Shop senza perdere interfacce vere.
- [ ] **Avvio `ready` visibile sul modulo:** individuare il record canonico del passo 7 legato alla revisione corrente (`dynamic-runs/app/attempts.jsonl` tramite `recipe.read` o `dynamic.app.record`), provare in test un modulo con `runnable: false` e avvio `ready` sulla sua radice (mostra l’avvio osservato con provenienza `run` accanto alla risposta del modello) e i tre negativi (avvio fallito, sito `docs` in sottocartella, avvio di un’altra revisione). Esporre il campo in lettura in `technologies.reviewed_modules` senza riscrivere `runnable-box.json`.
- [ ] **Documentazione dell’incremento 1:** aggiornare [punti di contatto con l’IA](../architecture/services/ai-touchpoints.md#where-model-output-decides-an-edge), [busta visuale](../specs/visual-envelope.md), [moduli](../concepts/modules.md), [passo 7](../architecture/steps/07-run-and-observe.md) e [decisione UI](../adr/2026-12-27-let-a-ui-model-speak-only-for-the-interfaces-it-names.md), ciascuno con il proprio «**Esempio.**».

---

## 2. Chiamate statiche al punto giusto (fine Passo 6)

Priorità **3 (Efficacia)**. Sposta i classificatori statici da `FindModules.run` (passo 4) alla fine di `FindEntryPoints.run` (passo 6), quando `premap.json`, gli archi `imports`/`calls` del passo 5 (se eseguito) e gli ingressi/pagine del passo 6 sono tutti disponibili.

**Esempio.** In una corsa completa su Cedar i passi 4 e 5 estraggono avvii e chiamate senza alcuna chiamata a Mukade. Alla fine del passo 6 `runnable` e `daodan.ui` girano una volta sola sui dati completi, e all’inizio del passo 7 `module_commands.ensure` trova `runnable-box.json` già fresco e non richiama il modello.

- [ ] **Passo 4 puramente meccanico:** in [`daodan/core/pipeline/__init__.py`](../../daodan/core/pipeline/__init__.py), svuotare `FindModules.TASKS` e rimuovere da `FindModules.run` e `FindModules.fresh` le chiamate a `runnable` e `ui_context.ensure`. `hosts` e `stack_review`, che oggi l’analisi non chiama, rientrano a fine passo 6 con la richiesta scelta dagli esperimenti. Provare in `tests/test_codebase_map_pipeline.py` e `tests/test_analysis_contracts.py` che `pipeline.run(..., stop="find_modules")` e `stop="link_calls"` effettuino zero chiamate al motore anche con profilo attivo.
- [ ] **Unica esecuzione statica a fine `FindEntryPoints.run` (passo 6):**
  1. `classify_entry_shapes`: in `consolidate_links` al passo 8 saltare la chiamata ripetuta quando `flow-rules.json` copre già le forme del passo 6 a input invariati (test con motore contatore in `tests/test_ai_consolidation.py`: 1 chiamata totale tra passo 6 e passo 8, mai 2).
  2. `runnable.ensure`: alimentato da `modules.ensure_graph` (con archi `imports`/`calls` se il passo 5 ha girato, altrimenti struttura del 4) e dagli ingressi del passo 6, separando nella riga `starts`/`images` dalle pagine web così le pagine non espellono processi da `ENTRY_ITEMS`. Provare che `module_commands.ensure` all’inizio del passo 7 riusi il record con **zero nuove chiamate**. La selezione resta com’è.
  3. **Tipo dei moduli.** Portare nella riga la variante che l’[esperimento 1](#4-esperimenti-sulla-richiesta-e-chiusura) sceglie. Gli errori da cui partire: un `workspace` chiamato `app` (13 errori su 38) e tre programmi chiamati libreria o strumento (`glow`, `gum`, `typer`).
  4. `ui_context.ensure`: estendere `ui_context.build_packet` perché legga `premap.json` (`starts`, superfici `.desktop` e finestre, servizi Compose) e un riepilogo per cartella di rotte/pagine di `entry-points.json`, mantenendo `daodan.ui` indipendente da `daodan.core` (`test_ui_module.py`).
  5. `stack_review.ensure`: a fine passo 6, con le domande che l’esperimento 3 sceglie. Con zero domande verificabili il record si chiude con zero chiamate Mukade.
  6. `compose_services.ensure`: insieme a `runnable`. Legge solo i moduli e ciò che Compose ha risolto, quindi i passi 5 e 6 non
     cambiano la risposta.
  7. Indirizzi dei servizi: a fine passo 6, con il contesto che l’esperimento 2 sceglie (gli host letterali restano in `technologies.json` come `mentioned`; i siti dinamici con chiamata e costanti seguono I1–I2 di [`indirizzi-e-connessioni.md`](indirizzi-e-connessioni.md)). La risposta va mostrata nella mappa o nell’App: oggi la leggono solo lo strumento MCP e la riga di comando.
- [ ] **Compatibilità con `discovery_only=True` e `fast_scan=True`:** provare in test che `discovery_only=True` (passi 3, 4, 6, 9) esegua le classificazioni a fine passo 6 senza richiedere il passo 5, e che `fast_scan=True` continui a scrivere solo `stub` senza chiamare Mukade.
- [ ] **ADR e documentazione dell’incremento 2:** sostituire la collocazione al passo 4 nell’[ADR sui profili](../adr/2026-12-28-run-configured-ai-profiles-across-non-mechanical-pipeline-steps.md) secondo le regole di [`docs/adr/README.md`](../adr/README.md), aggiornare [`pipeline-contract.md`](../specs/pipeline-contract.md), [passo 4](../architecture/steps/04-find-modules.md), [passo 6](../architecture/steps/06-find-entry-points.md), [punti di contatto con l’IA](../architecture/services/ai-touchpoints.md) e rigenerare in CI se necessario l’albero `docs/pipeline/` verificando `Verify`.

---

## 3. Contesto essenziale e algoritmi nei Passi 6–8

Priorità **4 (Efficienza)**. Sostituisce ogni taglio posizionale arbitrario e ogni turno ridondante con i quattro meccanismi formali della [specifica §4.1](../specs/proposed/ia-revisione-cumulativa.md#41-i-quattro-algoritmi-di-selezione-e-organizzazione-del-contesto).

### 3.1 `budgeted_maximum_coverage` in `graph_algorithms.py`

**Esempio.** Un monorepo ha 40 moduli e 30 chiamate HTTP non collegate, di cui 22 usano lo stesso wrapper `apiClient.post`. Un taglio `[:25]` mostra 22 copie dello stesso wrapper e nasconde gli altri tre moduli; `budgeted_maximum_coverage` sceglie un rappresentante per classe di wrapper e copre tutti i moduli entro lo stesso budget di caratteri.

- [ ] In `tests/test_graph_algorithms.py` scrivere i test per `budgeted_maximum_coverage(items, universe_of, cost_of, budget)`: rispetto rigoroso del `budget`, tie-break deterministico indipendente dall’ordine di input, confronto tra la sequenza greedy per $\Delta\text{copertura}/\Delta\text{costo}$ e il miglior singolo elemento ammissibile (garanzia di Khuller, Moss & Naor 1999), esclusione di elementi con costo $> \text{budget}$ o guadagno marginale nullo.
- [ ] Implementare `budgeted_maximum_coverage` una sola volta in [`daodan/core/graph_algorithms.py`](../../daodan/core/graph_algorithms.py) e aggiungerlo alla tabella di [`docs/architecture/algorithms.md`](../architecture/algorithms.md).
- [ ] Usarlo per selezionare: (a) gli estratti dei soli moduli privi di avvio in `ui_context._select_paths_and_snippets`; (b) i moduli e le classi di gap per wrapper/prefisso in `graph_consolidation.consolidate_links` (eliminando `[:24]` e `[:25]`).

### 3.2 Program slicing a 1 hop e spina minima fino all’effetto

- [ ] **Slicing centrato sul sito (`consolidate_links`):** sostituire `_read_excerpts` (`1..MAX_READ_LINES=160` e `src[:6000]`) con l’estrazione dell’intero simbolo contenitore attorno alla riga del `site` richiesto più le definizioni/costanti del file o a 1 hop che quel simbolo legge (`languages/_treesitter.py`, `semantic_store._slice_names`). Test positivo: sito a riga 320 di un file → lo slice contiene il simbolo a riga 320 e la costante dell’URL definita a riga 18, senza le funzioni estranee alle righe 40–300.
- [ ] **Spina minima `entry → frontiera → effect` (`consolidate_cards` e `flow_paths`):** sostituire `flow["edges"][:16]` con la spina minima deterministica dall’ingresso alle scritture terminali (`scrive store:*`) e alle frontiere esterne tramite `breadth_first_search` / `least_cost` (tenendo gli archi incerti come barriera), aggiungendo i rami laterali solo nello spazio residuo con `budgeted_maximum_coverage`. Test positivo: flusso di 22 passi con scrittura nel database al passo 20 → il passo 20 è sempre presente e citabile da `flows.check_card`.

### 3.3 Batching dei flussi, ordine Tarjan bottom-up e layout *Lost in the Middle*

- [x] **Misura della sintesi prima delle modifiche** ([risultati](../../benchmarks/map-synthesis/README.md#result), [esito per funzione](../specs/proposed/ia-revisione-cumulativa.md#43-che-cosa-aggiunge-oggi-la-sintesi)). Ha corretto lo schema che ammetteva solo regole, nodi e flussi vuoti. Lo stesso strumento serve per il confronto dopo questo incremento.
- [ ] **Domande sui soli ingressi che arrivano a una scrittura:** in `consolidate_system_map` lasciare fuori dalle domande gli ingressi da cui nessuna scrittura è raggiungibile, e metterli tra le lacune. Test positivo: 20 ingressi, solo l’ultimo scrive in `store:orders` → la domanda è una e riguarda l’ultimo.
- [ ] **Mappa del sistema con schema chiuso:** dichiarare nello schema tutti i campi di nodi, flussi e frecce, e ripetere la descrizione del formato nella seconda domanda, che oggi non l’ha (4 mappe rifiutate su 4 per campi inventati). Chiedere per ogni freccia dichiarata la riga che la mostra: le 4 frecce false su Redis, su 6 false in tutto, citano la riga 1 di un file.
- [ ] **Batching di `flow_paths` per risorse condivise (`consolidate_system_map`):** raggruppare le domande aperte di `flow_paths` secondo i gruppi di risorse condivise (`system_brief._groups`) e impacchettarle entro il budget in chiamate batch invece di `MAX_FLOW_REVIEWS = 16` chiamate singole sequenziali; validare ogni elemento della risposta con `flow_paths.record`.
- [ ] **Ordine topologico Tarjan bottom-up per le Meta-Code cards (`consolidate_cards`):** condensare il sottografo di chiamata dei simboli candidati con `strongly_connected_components` e ordinarlo bottom-up con `lexicographical_topological_sort` (chiamati prima dei chiamanti, come in `semantic_store._component_order`); passare a ciascun simbolo l’intero corpo (entro budget) e la riga `purpose` già validata dei suoi chiamati diretti a 1 hop (*DocAgent*).
- [ ] **Prefisso cacheabile e layout posizionale a U (*Lost in the Middle*):** in `consolidate_links` rimuovere `flows.__doc__[:6000]` dal messaggio utente e definire uno JSON Schema chiuso (`oneOf` sulle forme di regola valide) con `LINKS_SYSTEM` fisso. Strutturare i prompt utente dei passi 6–8 in tre fasce fisse: **testa** (fatti certi degli strumenti e struttura del grafo), **mezzo** (slice di codice o tracce di supporto), **coda** (domande chiuse, ID citabili e vincoli `path:line`).

### 3.4 Gate sulle ricette `ready` e 0-1 BFS al Passo 7

- [ ] In [`module_commands.py`](../../daodan/core/delegated_tasks/module_commands.py) (`ensure`), saltare la chiamata iniziale per i moduli i cui obiettivi dichiarati nel piano di base hanno tutti ricetta `ready` verificata (`dynamic/recipe.py`), lasciando attivo `module_commands.revise` in caso di fallimento reale in Kiri.
- [ ] In [`module_graph.py`](../../daodan/core/delegated_tasks/module_graph.py) (`subgraph`, `text`), ordinare la chiusura operativa attorno agli obiettivi con `graph_algorithms.least_cost` (costo `0` per `needs` e `calls`, costo `1` per `mentions`).
- [ ] **Documentazione dell’incremento 3:** aggiornare [`algorithms.md`](../architecture/algorithms.md), [passo 7](../architecture/steps/07-run-and-observe.md), [passo 8](../architecture/steps/08-assemble-graph.md) e [punti di contatto con l’IA](../architecture/services/ai-touchpoints.md).

---

## 4. Esperimenti sulla richiesta e chiusura

Priorità **5 (Misurazione)**. Gli esperimenti partono subito, sull’architettura di oggi. La misura finale parte dopo che gli incrementi 1, 2 e 3 sono in `develop` con `Verify` verde.

**Esempio.** Per gli indirizzi dei servizi si confrontano tre richieste sugli stessi progetti: i sei campi di oggi, la chiamata con le righe che dichiarano i nomi usati, e la stessa con i valori letti dai file di configurazione. Se la terza trova l’host giusto più spesso senza inventarne, diventa la richiesta di Daodan. Se nessuna migliora, si prova un’altra variante: la chiamata non si toglie.

**Regola comune.** Per ogni esperimento la regola si scrive prima dei conteggi, nel README del benchmark. Le varianti girano sugli stessi progetti e revisioni, tre ripetizioni sul modello Janura, con la data della corsa. Vince la variante che recupera più fatti verificati senza aggiungerne di falsi. A parità vince quella che costa meno turni e token. Il riferimento è `examples/`, mai ciò che Daodan ha prodotto.

| Esperimento | Che cosa non va nella richiesta di oggi | Varianti a confronto | Misura | Dove |
| --- | --- | --- | --- | --- |
| 1. Tipo dei moduli (`runnable`), [misurato](../../benchmarks/step4-value/README.md#in-the-container) | Senza container giusto nel 75–79% delle risposte, con i dati del container nell’87–89%: sopra l’80% della regola, la richiesta resta com’è | A: righe di oggi, senza container. B: righe con i dati del container. C, i moduli figli elencati, non serve: solo 3 dei 25 moduli sbagliati almeno due volte ne hanno | Tipo giusto sui moduli appaiati | `benchmarks/step4-value/` |
| 2. Indirizzi dei servizi (`hosts`) | Sei campi senza codice. La risposta non si vede in mappa né in App | A: sei campi. B: la chiamata e le righe che dichiarano i nomi interpolati. C: come B, più i valori dei file di configurazione letti dai parser ufficiali | Host esatto e classe della destinazione | `benchmarks/service-hosts/` |
| 3. Tecnologie per modulo (`stack_review`) | Nessuna domanda nomina una delle 638 tecnologie mancanti | A: domande di oggi. B: domande costruite dalle tecnologie mancanti, con le prove dell’incrocio con l’indice | Tecnologie vere recuperate, false aggiunte | `benchmarks/step4-value/`, con indici completi dal container |
| 4. Interfacce (`daodan.ui`) | Già forte: da 5 a 33 su 40, con i dati del container da 8 a 33–35. In tre ripetizioni su sei 35 esempi di una libreria sono chiamati interfacce | A: richiesta di oggi. B: variante sul solo caso che sbaglia | Interfacce giuste, spurie | `benchmarks/step4-value/` |
| 6. Modulo avviato da ogni servizio di Compose (`compose_services`), [misurato](../../benchmarks/service-modules/README.md#result) | Domanda nuova: nessuno strumento lega un servizio al modulo che avvia | A: il primo modulo sopra il Dockerfile del servizio. B: come A, più il modulo o il progetto di cui l’immagine porta il nome. C: il modello, con i nomi del progetto, dei moduli e dei servizi. Vince C: 172, 171 e 168 servizi giusti su 183, contro 162 di B e 146 di A | Proprietario e modulo giusti | `benchmarks/service-modules/` |
| 5. Regole dei collegamenti, percorsi d’evento e mappa di sistema (passo 8) | Vedi [§4.3 della specifica](../specs/proposed/ia-revisione-cumulativa.md#43-che-cosa-aggiunge-oggi-la-sintesi) | Varianti di contesto e di formulazione | Collegamenti e parti verificati | `benchmarks/map-synthesis/` |

- [x] Esperimento 1: misurato il 27 dicembre 2026 su 40 progetti, con e senza container.
- [x] Esperimento 6: misurato il 28 dicembre 2026 su 40 progetti mai visti. La domanda è nel passo 4
  ([decisione](../adr/2026-12-28-ask-a-model-which-module-each-compose-service-starts.md)).
- [ ] Esperimento 2: il prossimo.
- [x] Esperimento 3, [prima misura delle domande](../../benchmarks/step4-value/resoconto-stack-2026-12-27.md).
  Due indici completi su sei. L’incrocio tra dichiarazione e uso rende raggiungibili
  24 omissioni etichettate. La variante con Janura introduce anche contestazioni errate.
- [ ] Esperimento 3, [specifica della richiesta](../specs/proposed/stack-review-indice.md).
  Tenere distinti il pacchetto usato, l’identità nel registro e il ruolo nel modulo.
  Verificare il contributo del percorso verso un ingresso e isolare l’effetto del testo
  a parità di prove. Le corse reali restano su richiesta del proprietario.
- [x] Esperimento 2, [prima misura sui file citati](../../benchmarks/service-hosts/README.md#what-does-the-configuration-value-add)
  (`533d6a4bc`). Nei 24 file `.properties` e `appsettings*.json` citati dai servizi con registro
  ci sono 12 host HTTP(S) distinti. Restano fuori gli altri file e gli host calcolati.
- [ ] Esperimento 2, [costruzione del contesto dal grafo](indirizzi-e-connessioni.md#i0--misurare-prima-di-implementare-la-scansione).
  Dopo il confronto B/C con le chiavi annotate, misurare il legame tra funzione e host
  separando la scelta delle prove dalla formulazione della richiesta.
- [ ] Portare nel codice la variante che vince, con il suo test e il suo «**Esempio.**» nella pagina del compito.

- [x] **Linea di zero `container`** (richiesta dal proprietario il 27 dicembre): i 32 shard sono stati eseguiti su `windows-containers.yml` e `summary.json` ne riporta il confronto ([risultato](../../benchmarks/step4-baseline/README.md#result)).
- [ ] **Misura dell’architettura v0.6 (`benchmarks/step4-value/`):** la prima misura, senza container, ha mostrato dove la richiesta di oggi è difettosa. Per l’architettura attuata fissare la regola prima della corsa, poi confrontare sulla stessa revisione linea di zero, singoli punti IA accesi uno alla volta e profilo completo (tre ripetizioni sul modello Janura con data della corsa), registrando da `model-calls.jsonl` guadagno netto, precisione, turni, token, cache hit, latenza e costo.
- [ ] **Decisioni finali del proprietario:** decidere sulla base dei numeri quale variante di ogni richiesta entra, se `App._follow` elimina ogni rilancio post-passata e portare [`2026-12-27-call-models-on-complete-evidence-with-minimal-verifiable-context.md`](../adr/2026-12-27-call-models-on-complete-evidence-with-minimal-verifiable-context.md) da `Proposed` ad `Accepted` allineando [`specs/README.md`](../specs/README.md), [`roadmap.md`](../roadmap.md) e `CHANGELOG.md` al rilascio successivo.

## Decisioni aperte del proprietario

- **Endpoint remoti senza revisione stabile:** il gateway Janura può cambiare il modello servito dietro lo stesso nome. Limitare il riuso dei record IA alla sola analisi corrente costerebbe nuove chiamate a ogni corsa e non si attua finché non è deciso.
- **Rilancio automatico in `App._follow`:** decidere con i numeri dell’incremento 4 se spegnere il fallback post-passata nell’App.

## Che cosa guardare in review

1. Nessun file su disco dei passi 1–5 viene mutato o potato dai selettori di contesto dei passi 6–8 (priorità 1).
2. Un modulo senza risposta del modello o con verdetto `runnable` incoerente resta sempre nel piano.
3. L’impronta del motore in `ui.json` non serializza mai chiavi API, password o parametri query.
4. Con IA disabilitata, vecchi `ui.json`, `runnable-box.json`, `compose-services-box.json`, `stack-review-box.json` e regole chieste dall’analisi in `flow-rules.json` non hanno alcun effetto su mappa, piano o collegamenti, mentre le regole fornite restano.
5. `budgeted_maximum_coverage` vive una sola volta in `daodan/core/graph_algorithms.py` e dà lo stesso risultato qualunque sia l’ordine della lista in ingresso.
6. Una Flow Card su un percorso > 16 passi conserva sempre l’effetto terminale (`scrive store:*`), e una pagina senza controlli né finestra non genera mai un nodo `applicazione`.
