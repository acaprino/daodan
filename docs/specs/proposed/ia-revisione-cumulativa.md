# Daodan · IA in una sola corsa in avanti: grafo completo, contesto essenziale, risposta verificabile

**Specifica proposta · v0.6 · 27 dicembre 2026**

**Priorità del 28 dicembre.** Il [piano attivo](../../plans/ia-revisione-cumulativa.md) riguarda le quattro richieste del passo 4.
La collocazione a fine passo 6 resta una proposta. Le nuove prove di sintesi del passo 8 e i moduli
semantici si riprenderanno insieme dopo il consolidamento dei passi 1–8.

Il confronto parte da [`develop` a `f40e1e343`](https://github.com/acaprino/daodan/commit/f40e1e343). Fino alla v0.4 la proposta prevedeva un riesame IA dopo l’esecuzione; la [misura del 27 dicembre](../../../benchmarks/run-review/README.md) lo ha escluso (§1.2). La v0.5 lasciava al passo 4 le quattro valutazioni statiche e rimandava ogni modifica a dopo le misure. L’ispezione dei pacchetti inviati al modello nei passi 4, 6, 7 e 8 ha mostrato che il passo 4 interroga il modello prima che gli indici del passo 5 e gli ingressi del passo 6 completino il grafo statico, causando chiamate cieche, ripetute o tronche. La v0.6 fissa cinque priorità ordinate e sposta la misurazione a valle dell’architettura corretta.

**Principio del proprietario, 27 dicembre 2026.** Le integrazioni IA restano: il «sì» al modello non è in discussione. Ciò che si sperimenta e si misura è **che cosa dare al modello e come porre la richiesta** per avere il risultato migliore. Una misura non decide se tenere o togliere una chiamata: confronta varianti di contesto e di domanda e sceglie la migliore. La [misura delle quattro chiamate del passo 4](../../../benchmarks/step4-value/README.md#result) si legge così: dice dove la richiesta di oggi è difettosa. In `develop` l’analisi oggi non chiama `hosts` e `stack_review`, che si chiedono con `daodan delegate`: rientrano nell’analisi con la richiesta nuova, non prima (decisione del proprietario dello stesso giorno): quella che gli esperimenti del [§7.1](#71-come-decidere-nelle-misurazioni-successive) scelgono.

**Esempio.** `shop-api` usa una libreria di traduzioni che gli strumenti non assegnano al modulo. La domanda di oggi sullo stack non la nomina, quindi nessuna risposta può aggiungerla: il difetto è nella domanda. Con l’incrocio fra la dichiarazione e il file che la importa, la domanda porta due prove e il modello può giudicare. Si misurano le due domande sugli stessi progetti e resta quella che recupera più tecnologie vere.

**Principio guida: grafo completo, contesto essenziale, risposta verificabile.**

1. **Completezza** — conservare nei record su disco tutte le prove raccolte dagli strumenti, comprese lacune (`gaps`) e contraddizioni (`conflicts`). Nessuna selezione per il prompt altera o cancella un fatto registrato.
2. **Correttezza** — ogni arco e grado di certezza è costruito da codice deterministico con la propria provenienza. Ogni risposta del modello è validata contro uno schema chiuso, citazioni `path:line` o l’esito reale di Kiri.
3. **Efficacia** — chiamare il modello nel primo passo che possiede tutte le prove per decidere: passi **1–5 solo strumenti e compilatori**, classificazioni statiche unificate a **fine passo 6**, pianificazione operativa sui soli buchi al **passo 7**, regole di frontiera e sintesi dal basso in alto al **passo 8**, sicurezza deterministica al **passo 9**.
4. **Efficienza** — proiettare per ogni chiamata il minimo contesto sufficiente tramite quattro meccanismi con nome: condensazione dei cicli e cammini minimi (**Tarjan + BFS / 0-1 BFS**), **program slicing** a 1 hop attorno al sito (*DraCo*, *GraphCoder*), **Budgeted Maximum Coverage** per massimizzare i fatti coperti per token e disposizione posizionale a U (**Lost in the Middle**) con prefisso invariante per la cache dei prompt.
5. **Misurazione** — valutare guadagno netto, precisione, token, turni e latenza contro la [linea di zero senza IA](../../../benchmarks/step4-baseline/README.md) dopo aver portato nel codice il posizionamento e i pacchetti corretti.

**Esempio.** Cedar dichiara due avvii (`apps/shop` e `apps/admin`) e usa un pacchetto di traduzioni in un solo file. Ai passi 4 e 5 gli strumenti registrano i due avvii e l’indice risolve l’import delle traduzioni senza chiamare il modello. A fine passo 6 il modello riceve i moduli già collegati, gli avvii estratti e le pagine trovate: classifica le interfacce una sola volta senza poter escludere `apps/admin`. Al 7 il browser osserva i controlli degli ordini e lo strumento chiude il fatto da solo.

La [variante a due passate](ia-due-passate.md) rimane un termine di confronto sperimentale.

1. [Dove interviene il modello](#1-dove-interviene-il-modello)
2. [Proprietà dei dati](#2-proprietà-dei-dati)
3. [Prima e dopo Kiri](#3-prima-e-dopo-kiri)
4. [Grafo, contesto essenziale e sintesi](#4-grafo-contesto-essenziale-e-sintesi)
5. [Dialogo tramite Mukade](#5-dialogo-tramite-mukade)
6. [Il pannello ordini di Cedar](#6-il-pannello-ordini-di-cedar)
7. [Casi di accettazione e misure](#7-casi-di-accettazione-e-misure)

## 1. Dove interviene il modello

Ogni compito interviene una sola volta, quando il grafo delle prove che gli servono è completo, con un contratto e un verificatore propri.

```text
1 → 2 → 3 → 4 → 5               Solo strumenti e compilatori: inventario, AST, stack, pre-map, indici SCIP e incrocio pacchetti
                ↓
                6               Strumenti rotte/pagine/siti AST → Punto IA ①: forme ignote, runnable, servizi di Compose, UI, indirizzi dinamici, conflitti stack
                ↓
                7               Punto IA ②: piano solo sui moduli senza ricetta ready → Kiri → fatti osservati + revise su errore reale
                ↓
                8               Punto IA ③: regole su frontiere raggruppate → unione grafo → flussi in batch e schede in ordine Tarjan bottom-up
                ↓
                9               Controllo deterministico delle dipendenze sui soli fatti grezzi
```

| Passo | Cosa produce il codice deterministico | Intervento IA proposto |
| --- | --- | --- |
| 1 · Elenco file | Inventario, lingue ed esclusioni | Nessuno |
| 2 · Lettura codice | Simboli, import, riferimenti e lacune di lettura | Nessuno |
| 3 · Stack | Segni tecnologici e host letterali dallo Stack Analyzer | Nessuno |
| 4 · Moduli | `premap.json`, `modules.json` (struttura) e `technologies.json` | **Nessuno** (oggi esegue qui `runnable`, `compose_services` e `daodan.ui` su grafo incompleto; fino al 27 dicembre anche `hosts` e `stack_review`) |
| 5 · Collegamento chiamate | `engine-edges.sqlite`, archi `imports`/`calls` tra moduli e `indexed_dependencies` (pacchetti dichiarati × file che li importano) | Nessuno |
| 6 · Punti di ingresso | Rotte, pagine, template, callback desktop e siti AST `://` con le righe delle costanti | **Punto IA ① (fine passo 6):** `classify_entry_shapes` (una volta), `runnable` (una volta, su grafo e ingressi completi), `compose_services`, `daodan.ui` (con `premap.starts` e pagine del 6), `stack_review` e il giudizio sugli indirizzi dei servizi, ciascuno con il contesto e la domanda che gli esperimenti del §7.1 scelgono |
| 7 · Avvio e osservazione | Ricette d’avvio, esecuzione in Kiri, `observed-controls.json` e tracce | **Punto IA ②:** `module_commands` in ingresso solo sui moduli con obiettivi privi di ricetta `ready`; `module_commands.revise` solo dopo un fallimento reale in Kiri. Nessun riesame delle classificazioni del 6 |
| 8 · Grafo e sintesi | Unione deterministica dei collegamenti, percorsi numerati e copertura | **Punto IA ③:** `consolidate_links` su gap raggruppati e slice a 1 hop; `consolidate_system_map` in batch per gruppi di risorse; `consolidate_cards` su spina fino all’effetto e simboli in ordine topologico Tarjan bottom-up |
| 9 · Dipendenze | Confronto tra versioni registrate e catalogo locale degli avvisi | Nessuno |

### 1.1 Perché spostare le classificazioni statiche dal 4 alla fine del 6

**Esempio.** Al passo 4 `ui_context.build_packet` non legge `premap.json` né le pagine del passo 6: invia 20 KB di manifest grezzi chiedendo al modello di indovinare comandi che il build tool ha già estratto. Nello stesso giro `runnable` classifica i moduli senza gli ingressi del 6, e all’inizio del 7 `module_commands.ensure` ricalcola la riga con quegli ingressi, invalida la cache e paga una seconda chiamata.

Chiamare il modello al passo 4 viola la priorità 3 (efficacia) e la priorità 4 (efficienza) per tutte e quattro le analisi:

| Analisi | Difetto attuale al passo 4 | Cosa cambia spostandola a fine passo 6 |
| --- | --- | --- |
| `runnable` | Vede `modules.json` senza archi `imports`/`calls` del 5 e senza ingressi del 6; quando il 6 trova ingressi, la riga cambia e il passo 7 richiama il modello una seconda volta. Inoltre le pagine possono saturare `ENTRY_ITEMS` espellendo i processi. | Viene chiamato **una sola volta** sul grafo completo dei moduli e sugli ingressi del 6, tenendo `starts` e `images` in un campo distinto dalle pagine web. Nella misura la selezione toglie dal piano da 28 a 30 dei 35 moduli che non si avviano. Il tipo del modulo (`kind`) è giusto nel 75–79% delle risposte e un terzo degli errori è un `workspace` chiamato `app`: si confrontano le righe di oggi, le righe con i dati del container e le righe con i moduli figli elencati per i contenitori. |
| `daodan.ui` | `ui_context.build_packet` legge `stack.json`, `modules.json` e `technologies.json`, ma **ignora `premap.json`** (`starts`, `.desktop`, finestre riconosciute, servizi Compose) e non vede pagine o rotte del 6. | Riceve come fatti strutturati gli avvii di `premap.json`, le superfici e il conteggio di pagine/rotte del 6 per cartella; legge estratti di file (scelti con Budgeted Maximum Coverage) **solo** per i moduli candidati privi di avvio. |
| `stack_review` | Su 132 errori storici 88 fallivano perché una dichiarazione senza ID di registro appariva in un solo file (`one_place`), mentre l’import stava nel codice. Gira fino a 64 chiamate per progetto a vuoto. | Al passo 5 `engine_pass.indexed_dependencies` incrocia deterministicamente i pacchetti dichiarati con i file del modulo che li importano. Su 254 progetti le domande di oggi non contengono nessuna delle 638 tecnologie mancanti: il difetto è in ciò che si chiede. A fine passo 6 `stack_review` riceve domande costruite dalle tecnologie mancanti, con le prove dell’incrocio. Si confronta con le domande di oggi. L’incrocio corregge 6 errori su 18 in un progetto e non è ancora misurabile negli altri cinque: servono indici completi. |
| `hosts` | `delegated_tasks/hosts.py` invia 6 campi (`site`, `basis`, `tech`, `host`, `path`, `line`) senza espressione né costanti; né mappa né App mostrano `host_review`, e in 170 progetti su 254 non esiste alcun sito. | La richiesta a 6 campi non basta e la risposta non ha lettori nella mappa né nell’App. Si confrontano tre richieste: i 6 campi di oggi, la chiamata con le righe che dichiarano i nomi interpolati, e la stessa con i valori dei file di configurazione letti dai parser ufficiali. La risposta scelta va mostrata a chi usa Daodan. Gli host letterali restano segni deterministici (`mentioned`); il modello interviene al passo 6 solo sui siti dinamici estratti dall’AST (`://`) accompagnati dallo slice a 1 hop delle costanti interpolate ([piano I1–I2](../../plans/indirizzi-e-connessioni.md)). |

Con `discovery_only=True` il runner seleziona già i passi **3, 4, 6 e 9** ([`pipeline-contract.md`](../pipeline-contract.md#order-and-dependencies)): spostare i classificatori statici a fine passo 6 li mantiene disponibili anche nelle corse di sola scoperta. Quando il passo 5 non è selezionato o fallisce, il passo 6 usa il grafo strutturale del 4 e dichiara l’assenza dell’indice senza bloccare la classificazione.

### 1.2 Perché non riesaminare dopo l’esecuzione

**Esempio.** A fine passo 6 un servizio di Cedar era giudicato «non si avvia». Al 7 il suo avvio risponde sulla porta. L’avvio stesso chiude la domanda, senza modello. Una pagina che si apre non dice invece se è il prodotto o la sua documentazione: quella resta una domanda di giudizio già risolta al 6 sulle pagine e sui manifesti.

La [prima fase della misura](../../../benchmarks/run-review/README.md#stage-1) ha contato, sugli avvii già registrati di 18 progetti, che cosa l’esecuzione lascia a un modello. La [regola di decisione](../../../benchmarks/run-review/README.md#decision-rule) era scritta prima dei conteggi.

| Domanda | Che cosa porta l’esecuzione | Esito |
| --- | --- | --- |
| `runnable` | Un avvio `ready` chiude la domanda da solo. Un avvio fallito non è una prova: 12 delle 15 cartelle con tutti gli avvii falliti appartengono a moduli che il riferimento dice avviabili. | Nessuna domanda per il modello |
| UI, presenza e superficie | Una finestra aperta o una pagina con controlli le chiudono da sole. | Nessuna domanda per il modello |
| UI, tipo (`app`, `docs`, `workbench`) | Contenuto in 13 progetti. Al passo 4 il modello Janura ha risposto giusto 42 volte su 45 (1 errata, 2 scartate per un difetto di validazione del comando poi corretto in `f8ebd8a09`). | Nessun prototipo di riesame |
| `stack_review` e `hosts` | I record attuali dell’esecuzione non conservano chiamate ai pacchetti contestati né contatti di rete attribuiti al file chiamante. | Nessuna prova nuova per un riesame |

Dalla misura restano due regole permanenti:

- **I fatti osservati appartengono agli strumenti.** Ciò che l’esecuzione chiude lo scrive lo strumento del passo 7, pesando a parte i due casi limite: una pagina senza controlli e senza finestra non è un’interfaccia (tre servizi di Robot Shop servivano una pagina vuota), e un sito di documentazione che risponde `ready` in una sottocartella non trasforma il modulo padre in applicazione.
- **La domanda si riapre solo con nuovi fatti registrati** (tracce runtime verso pacchetti esterni o connessioni del proxy attribuite al sito chiamante in I5–I6).

### 1.3 Analisi parziali e risultati già validi

**Esempio.** Una richiesta termina al passo 4 (`stop="find_modules"`). Daodan consegna la struttura deterministica dei moduli e lo stack, con i record IA in stato `stub` o assenti. Se la corsa arriva al 6 (`discovery_only=True` o corsa completa), le classificazioni statiche vengono prodotte una volta sola a fine passo 6.

| Situazione | Regola |
| --- | --- |
| `fast_scan=True` | Nessun container e nessuna chiamata IA sotto impostazioni condivise; i lettori statici aprono subito la mappa con lacune `deferred`. |
| La selezione termina prima del 6 (`stop="find_modules"` o `"link_calls"`) | Nessuna chiamata IA: i passi 1–5 restano puramente meccanici. |
| `discovery_only=True` (passi 3, 4, 6, 9) o selezione che termina al 6 | Il passo 6 esegue le classificazioni statiche sui fatti 1–4 + 6 (e sull’indice del 5 se già presente e valido). |
| Il 5 fallisce | Rispettare `AFTER_FAILURE`: il 6 gira comunque senza gli archi del 5, registra il perimetro ridotto nella chiave delle fonti e produce le classificazioni statiche. |
| Il 7 è selezionato con `run_commands=none` o fallisce/viene annullato | Valgono le classificazioni del 6. Uno strumento del 7 scrive solo osservazioni complete e attribuibili. |
| IA disabilitata o nessun profilo applicabile | Zero inferenze e nessuna lettura di vecchie valutazioni, regole chieste dall’analisi o schede IA come fatti. |

[`analysis.Session.invoke`](../../../daodan/core/analysis.py) continua a eseguire un passo per volta nella direzione `1 → 9`, senza dipendenze all’indietro.

### 1.4 Contratti e decisioni

La proposta aggiorna l’[ADR sui profili](../../adr/2026-12-28-run-configured-ai-profiles-across-non-mechanical-pipeline-steps.md) su un punto preciso: **anche il passo 4 (`find_modules`) diventa puramente meccanico** accanto ai passi 1, 2, 3, 5 e 9, mentre i compiti di classificazione statica si spostano in `FindEntryPoints.run` (passo 6). Restano invariati l’isolamento dei segreti, l’unico trasporto tramite `delegated_tasks.turn` e Mukade ([ADR](../../adr/2026-12-27-share-structured-model-calls-across-analysis-tasks.md)), il divieto per il modello di scrivere archi ([ADR](../../adr/2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md)), l’obbligo di conferma umana per i comandi `proposto` ([ADR](../../adr/2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md)) e la regola che `daodan.ui` parli solo per le interfacce che nomina ([ADR](../../adr/2026-12-27-let-a-ui-model-speak-only-for-the-interfaces-it-names.md)). La nuova decisione è raccolta in [`2026-12-27-call-models-on-complete-evidence-with-minimal-verifiable-context.md`](../../adr/2026-12-27-call-models-on-complete-evidence-with-minimal-verifiable-context.md).

## 2. Proprietà dei dati

**Esempio.** Al passo 4 Daodan registra `technologies.json` con i pacchetti dichiarati. Al passo 5 l’indicizzatore osserva che `shop-api` importa `babel` in `api/i18n.py`. L’uso indicizzato resta un fatto dello strumento letto da `technologies.runtime_stack`, mentre `technologies.json` conserva intatte le dichiarazioni grezze per il controllo di sicurezza del passo 9.

Ogni fatto ha un solo proprietario su disco (priorità 1 e 2):

- **Fatti degli strumenti:** `stack.json` (passo 3), `premap.json`, `modules.json` e `technologies.json` (passo 4), `engine-edges.sqlite` (passo 5), `entry-points.json` ed `entry-candidates.json` (passo 6), osservazioni dinamiche e `observed-controls.json` (passo 7), `flow-links.json` (passo 8), `security.json` (passo 9). Conservano sempre lacune e conflitti tra fonti.
- **Valutazioni IA statiche (scritte a fine passo 6, mai riscritte dopo):** `ui.json`, `runnable-box.json`, `compose-services-box.json`, `stack-review-box.json` e il record degli indirizzi dei servizi (`hosts-box.json` oggi, i siti dinamici in I2).
- **Regole e sintesi IA (passi 6 e 8):** `flow-rules.json`, `entry-reviews.sqlite`, `system-map.json`, `flow-cards.json` e `cards.sqlite`.

Con IA disabilitata ogni vista in lettura (`technologies.runtime_stack`, `reviewed_modules`, `visual.build_envelope`, `flows.load_rules`, App ed export) ignora qualsiasi record o regola chiesta dall’analisi in corse precedenti, conservando le sole regole fornite. Il passo 9 legge sempre e solo i fatti grezzi degli strumenti.

### 2.1 Quando il riuso è valido

**Esempio.** Il negozio Cedar è stato analizzato con un modello locale. La persona ne sceglie un altro e rilancia senza toccare il codice. Daodan chiede di nuovo quali interfacce ci sono, invece di mostrare la risposta del primo. Con lo stesso modello non chiede nulla.

La chiave di riuso di ogni record IA comprende: versione del compito e dello schema, impronta delle prove effettivamente lette (inclusa la presenza o assenza dell’indice del passo 5), versione delle istruzioni e impronta **non segreta** del motore/profilo selezionato.

**In codice dal 27 dicembre 2026 (`f40e1e343`).**

- La chiave di `ui.json` comprende il motore, senza chiave né credenziali dell’indirizzo ([UI detection model](../../architecture/services/ai-touchpoints.md#ui-detection-model)).
- `flow-rules.json` separa le regole fornite da quelle chieste dall’analisi (`_current_rules`). Le seconde si ricalcolano quando cambiano file, tecnologie, rotte, domanda o motore, e con IA disabilitata non hanno effetto ([regole fornite e regole chieste](../../concepts/flows-and-links.md#supplied-rules-and-rules-the-analysis-asked-for)).

**Resta proposto.**

- Spostare il controllo di freschezza dei classificatori statici da `FindModules.fresh` a `FindEntryPoints.fresh` ed evitare la seconda chiamata a `classify_entry_shapes` dentro `consolidate_links` quando il passo 6 ha già risposto per le stesse forme.
- Il limite alla stessa analisi per un endpoint senza revisione stabile (come il gateway Janura): aspetta la [decisione del proprietario](../../plans/ia-revisione-cumulativa.md#decisioni-aperte-del-proprietario).
- Invalidare, quando cambiano le regole, i soli collegamenti, percorsi e schede dipendenti.

### 2.2 Responsabilità del codice

| Componente | Contratto |
| --- | --- |
| `daodan/core/graph_algorithms.py` | Unica sede degli algoritmi su grafo con nome ([`algorithms.md`](../../architecture/algorithms.md)): `strongly_connected_components` (Tarjan), `lexicographical_topological_sort` (Kahn), `closure` e `reach_counts` (Purdom), `breadth_first_search` (Moore), `least_cost` (Dijkstra / 0-1 BFS), `pagerank` e il nuovo selettore `budgeted_maximum_coverage` (Khuller, Moss & Naor 1999). |
| `daodan/core/technologies.py` | Incrociare deterministicamente in `runtime_stack` i pacchetti dichiarati del passo 4 con i riferimenti esterni dell’indice del passo 5 (`engine_pass.indexed_dependencies`), ed esporre in lettura un avvio `ready` della revisione corrente accanto al verdetto di `runnable`. |
| Compiti del passo 6 (`ui_context`, `runnable`, `compose_services`, `stack_review`, indirizzi dei servizi, `classify_entry_shapes`) | Costruire pacchetti essenziali sui fatti completi 1–6 senza mutare i record dei passi 1–5; astenersi a costo zero quando non esistono domande aperte verificabili. |
| Strumenti del passo 7 (`dynamic`, `module_commands`) | Saltare la pianificazione IA iniziale sui moduli i cui obiettivi hanno già tutti ricetta `ready` verificata; eseguire in Kiri solo scelte ammesse; registrare osservazioni complete e attribuibili. |
| `daodan/core/graph_consolidation.py` | Applicare slicing a 1 hop, Budgeted Maximum Coverage, batching per gruppi di risorse, spina minima fino all’effetto, ordine topologico Tarjan bottom-up e layout posizionale a U (*Lost in the Middle*), lasciando la costruzione degli archi al codice deterministico. |

## 3. Prima e dopo Kiri

**Esempio.** A fine passo 6 il modello non nomina `apps/admin` in `ui.json`, oppure restituisce per `tools` la coppia incoerente `kind: "cli"` e `runnable: false`. L’avvio dichiarato di `apps/admin` e il modulo `tools` restano entrambi nel piano con la rispettiva motivazione; nessuna omissione o classificazione incoerente esclude un candidato.

| Momento | Input e responsabilità | Risultato |
| --- | --- | --- |
| All’inizio del 7, prima di Kiri | `RunAndObserve.discover_commands` legge `runnable-box.json` e `ui.json` già prodotti a fine passo 6 (nessuna seconda chiamata a `runnable`). Per i moduli i cui obiettivi dichiarati hanno già tutti ricetta `ready`, `module_commands` non invia chiamate iniziali; per gli altri costruisce il sottografo operativo ordinato con `least_cost` (0 su `needs`/`calls`, 1 su `mentions`). | Piano candidato senza chiamate duplicate né inferenze su ciò che i build tool hanno già risolto. |
| Selezione e avvio | `script_discovery.proposed`, `pipeline.plan` e `dynamic.app.plan` congelano il piano scelto. Un comando `proposto` parte solo su selezione umana ([ADR](../../adr/2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md)). | Kiri esegue le sole attività ammesse e registra esiti, tracce e `observed-controls.json`. |
| Dopo l’osservazione | `module_commands.revise` interviene solo sui moduli con una voce fallita in Kiri (fuori attesa di permessi host), usando il log mascherato come oracolo esterno (*Huang et al.*). | Gli strumenti scrivono ciò che l’esecuzione chiude (§1.2). Nessuna classificazione del passo 6 viene richiesta di nuovo e nessun secondo giro di Kiri parte in automatico. |

Le due protezioni sulle esclusioni sono già attive nel codice:
- **Omissione UI ([ADR accettato](../../adr/2026-12-27-let-a-ui-model-speak-only-for-the-interfaces-it-names.md)):** un bersaglio in `ui.json` parla solo per la propria `root`; le altre cartelle mantengono gli avvii dichiarati; un comando invalido annulla solo `command` (`ui_command_rejected`) conservando il bersaglio.
- **Coerenza `runnable` (`5eda76f28`):** `runnable.units` esclude un modulo con `runnable: false` solo se la sua classificazione è completa e supera `module_taxonomy.validate_module_classification`; in presenza di `box_module_inconsistent` il modulo resta nel piano.

## 4. Grafo, contesto essenziale e sintesi

**Esempio.** Un flusso d’ordine di Cedar attraversa 21 chiamate interne prima di scrivere in `store:orders` alla riga `orders/repo.py:88`, mentre il client HTTP usa il wrapper `apiPost('/orders')` alla riga `web/client.ts:240`. Se Daodan leggesse solo le righe `1..160` di `web/client.ts` e tagliasse il flusso ai primi 16 archi, il modello non vedrebbe né il wrapper né la scrittura nel database. Con lo slicing sul sito e la spina minima fino all’effetto, riceve entrambi in meno token.

Il grafo completo su disco alimenta al passo 8 (e nei pacchetti dei passi 6–7) quattro meccanismi formali di riduzione e ordinamento del contesto, così che ogni token inviato porti informazione verificabile e non ridondante.

### 4.1 I quattro algoritmi di selezione e organizzazione del contesto

| Algoritmo o principio | Riferimento scientifico | Implementazione unica in Daodan | Dove sostituisce euristiche o tagli ciechi |
| --- | --- | --- | --- |
| **Tarjan SCC + ordinamento topologico + BFS / 0-1 BFS** | Tarjan (1972); Purdom (1970); Moore (1959); Dijkstra (1959); *DocAgent* ([ACL 2025, W15](../../research/context-graph-literature.md)); *LIDL* ([W7](../../research/context-graph-literature.md)); *RepoScope* ([ICSE 2026, W12](../../research/context-graph-literature.md)) | `strongly_connected_components`, `lexicographical_topological_sort`, `closure` / `reach_counts`, `breadth_first_search`, `least_cost` in [`graph_algorithms.py`](../../../daodan/core/graph_algorithms.py) | 1) Condensa i cicli tra moduli e tra simboli; 2) estrae per ogni flusso la **spina minima** `entry → frontiera → effect` (`scrive store:*`) tenendo gli archi incerti come barriera, al posto di `flow["edges"][:16]`; 3) genera le schede Meta-Code **bottom-up** (chiamati prima dei chiamanti), passando ai chiamanti il `purpose` già verificato dei chiamati a 1 hop. |
| **Program slicing a 1 hop** | Weiser (1981); Horwitz, Reps & Sagiv (1990); *DraCo* ([ACL 2024, W10](../../research/context-graph-literature.md)); *GraphCoder* ([ASE 2024, W9](../../research/context-graph-literature.md)); *Hierarchical Context Pruning* ([AAAI 2025, W11](../../research/context-graph-literature.md)) | `descendants` e `nodes_of_types` in [`languages/_treesitter.py`](../../../daodan/core/languages/_treesitter.py), `semantic_store._slice_names` e `reachable` su definizioni/costanti | Attorno a un sito non collegato (`gap["site"]`) o a un indirizzo dinamico estrae l’**intero simbolo contenitore** più le definizioni/costanti del file o a 1 hop che quel simbolo legge davvero, eliminando la lettura cieca delle righe `1..160` (`_read_excerpts`) e l’espansione lungo catene profonde di import. |
| **Budgeted Maximum Coverage** | Khuller, Moss & Naor (1999), *The budgeted maximum coverage problem*, IPL 70(1) | `budgeted_maximum_coverage(items, universe_of, cost_of, budget)` in [`graph_algorithms.py`](../../../daodan/core/graph_algorithms.py) (registrato in [`algorithms.md`](../../architecture/algorithms.md)) | Seleziona sotto budget di caratteri gli elementi che massimizzano $\Delta\text{elementi non ancora coperti} / \Delta\text{costo}$ (con confronto della migliore unità singola per la garanzia $1 - 1/e$): sostituisce `tech_units[:24]`, `gaps[:25]` (coprendo classi distinte di wrapper/prefissi invece di 25 occorrenze dello stesso wrapper), `pending_flows[:12]` e la scelta degli snippet in `ui_context`. |
| **Layout a U (*Lost in the Middle*) e stabilità del prefisso** | Liu et al. ([TACL 2024](../../research/prompt-design-literature.md)); *ManyIFEval* ([EMNLP 2025](../../research/prompt-design-literature.md)); *TurnCost* ([E1](../../research/context-cost-literature.md)); *Don't Break the Cache* ([E4](../../research/context-cost-literature.md)); *ALCE* ([EMNLP 2023](../../research/prompt-design-literature.md)) | Costruttore comune dei pacchetti nei compiti dei passi 6–8 + `--schema` chiuso in `delegated_tasks.turn` | 1) `SYSTEM` corto, privo di dati del progetto e identico tra chiamate dello stesso compito + JSON Schema chiuso per la sintassi (eliminando i 6.000 caratteri di `flows.__doc__` dal prompt utente); 2) nel prompt utente: **in testa** fatti certi degli strumenti e struttura condensata del grafo, **nel mezzo** gli slice di codice/tracce scelti dal budget, **in coda** le domande numerate con gli ID citabili e i vincoli di verifica `path:line`. |

### 4.2 Ordine e batching al passo 8

| Ordine | Funzione di [`graph_consolidation.py`](../../../daodan/core/graph_consolidation.py) | Contratto proposto |
| --- | --- | --- |
| 1 · Prima di `AssembleGraph.routes` | `consolidate_links` | Nessuna nuova chiamata a `classify_entry_shapes` quando il passo 6 ha già risposto per le stesse forme. Seleziona moduli e classi di gap `routes-not-joined` con `budgeted_maximum_coverage`; al secondo turno legge gli slice centrati sui siti richiesti (mai `1..160`); valida ogni regola con `flows.validate_rules` e `flows.cached_links`. |
| 2 · Costruzione archi | `AssembleGraph.routes` e `flows.link_facts` | Solo codice deterministico: applica i fatti degli strumenti e le regole validate marcando `origin: "dedotto"`, `rule: true` e `generators: ["model"]`. |
| 3 · Dopo il grafo | `consolidate_system_map` | Raggruppa i percorsi candidati di `flow_paths` per componenti di risorse condivise (`system_brief._groups`), impacchettandoli entro il budget in **chiamate batch** (invece di 16 chiamate sequenziali da un flusso ciascuna, riducendo l’84% della varianza di costo legata ai turni). Ogni decisione passa da `flow_paths.record`, poi `system_map.record` convalida l’intera mappa. |
| 4 · Dopo la mappa | `consolidate_cards` | Per le **Flow Cards**, costruisce per ogni flusso verificato la spina minima fino all’effetto terminale e verifica ogni riga con `flows.check_card` (`path:line` esatto). Per le **Meta-Code Cards**, ordina i simboli prioritari per SCC di Tarjan bottom-up (`strongly_connected_components` + `lexicographical_topological_sort`), allega a ogni simbolo le righe `purpose` già validate dei suoi chiamati diretti a 1 hop e verifica ogni scheda con `card_store.validate_card`. |

### 4.3 Che cosa aggiunge oggi la sintesi

La [misura del 27 dicembre](../../../benchmarks/map-synthesis/README.md#result) ha chiamato il modello su Bank of Anthos e
Linkding, tre ripetizioni per progetto, prima delle modifiche del §4.2.

| Funzione | Esito | Che cosa chiede al §4.2 |
| --- | --- | --- |
| Schede | Vale le sue chiamate: 160 affermazioni controllate sul sorgente, nessuna falsa | Resta. L’utilità è da misurare: le schede dei flussi per lo più ripetono le chiamate |
| Percorsi d’evento | Giusti quando la domanda riguarda un ingresso che arriva a una scrittura. Oggi in Bank of Anthos quei due sono 46° e 53° e Daodan si ferma a 16 | Chiedere solo degli ingressi che arrivano a una scrittura |
| Regole dei collegamenti | Nessun arco proprio in 12 ripetizioni. Gli archi in più, tutti giusti, vengono dalle forme d’ingresso del passo 6 | Senza un guadagno dopo le modifiche, la chiamata non serve |
| Mappa del sistema | Non supera la regola: 3 mappe in 12 ripetizioni con lo schema corretto, 6 frecce false su 41 dichiarate | Schema chiuso con tutti i campi, una domanda più piccola e una freccia sostenuta da una riga che la mostra |

**Esempio.** Cedar dichiara nel `pom.xml` un client Redis che nessun file usa. Il modello disegna «gli ordini si leggono da
Redis» e cita la riga 1 del `pom.xml`. La riga esiste, quindi oggi Daodan accetta la freccia. Con la regola proposta la
citazione deve essere il punto del codice che legge, e la freccia cade.

La misura ha trovato un errore in Daodan: lo schema della risposta ammetteva soltanto oggetti vuoti per regole, nodi e
flussi. È corretto in `graph_consolidation.py`.

Nella corsa completa `App._follow` riusa i record freschi del passo 8 senza rilanciare `link()`, `map()` o `consolidate_cards()`. Il passo 9 calcola le vulnerabilità esclusivamente sui fatti grezzi dei passi 3–5 e sul catalogo locale, senza inferenze e senza un decimo passo.

## 5. Dialogo tramite Mukade

**Esempio.** Mukade restituisce un testo che inizia con un oggetto JSON valido ma segnala `truncated=true`, oppure un file `compose.yaml` contiene una password riconoscibile solo dal nome del file. `delegated_tasks.turn` maschera ogni file intero sotto il proprio percorso prima di estrarne lo slice e scarta l’intero turno troncato prima di leggere il JSON.

Il trasporto unificato [`delegated_tasks.turn`](../../../daodan/core/delegated_tasks/__init__.py) ([ADR accettato](../../adr/2026-12-27-share-structured-model-calls-across-analysis-tasks.md)) è già attivo nei tre adattatori (`delegated_tasks.run`, `graph_consolidation._ask_json`, `ui_context._EngineUIModel`):

1. **Separazione privilegiata istruzioni/dati (*Instruction Hierarchy*):** istruzioni fidate in `system`, schema chiuso passato a `mukade ask --json --schema`, dati del progetto sempre trattati come non fidati e mascherati per percorso intero prima di ogni slicing o taglio (`commands._safe`, `source_reader.read_packet(mask_named=True)`).
2. **Nessuna auto-correzione non ancorata (*Huang et al.*):** un secondo turno è ammesso solo quando aggiunge prove richieste da un indice chiuso (`read`) oppure riporta un errore deterministico del validatore (`flows.validate_rules`, `flow_paths.record`, `system_map.record`, `Kiri REPORT`). Mai ripetere una chiamata per troncamento o per «far ricontrollare» la risposta al modello da solo.
3. **Rendiconto in `model-calls.jsonl`:** ogni processo Mukade registra compito, tentativo, esito (`done`, `withheld`, `cancelled`, `timeout`, `unreachable`, `failed`, `truncated`, `malformed`), `ms` monotoni, token e `cost_usd` quando forniti dal provider (assenti se ignoti, mai zero).

## 6. Il pannello ordini di Cedar

**Esempio.** Cedar dichiara `s1` in `apps/shop`, `s2` in `apps/admin` e il servizio `services/orders`. Ai passi 4–5 gli strumenti estraggono `s1`, `s2`, i legami SCIP e gli import reali. A fine passo 6 il modello riceve già `s1`, `s2` e le pagine di entrambe le cartelle: classifica `apps/shop` (`app`) e `apps/admin` (`app`, area amministrazione) in un’unica chiamata. Al 7 il browser esplora `s2` e osserva i controlli degli ordini; all’8 la spina fino a `store:selected_order` viene sintetizzata con la verifica pendente verso `services/orders`.

### 6.1 Fatti completi prima della chiamata (passi 4–6)

Al passo 4 `premap.json` registra `s1` e `s2`; al passo 5 l’indice risolve le chiamate interne di ciascun modulo e i pacchetti effettivamente importati; al passo 6 `entry-points.json` elenca le pagine di `apps/shop`, le pagine di `apps/admin` e la rotta `GET /orders/{id}` di `services/orders`. Nessuna chiamata IA è ancora partita.

A fine passo 6:
- `runnable` vede tutti e tre i moduli con i rispettivi `starts` e `routes`, classificandoli in una sola chiamata senza invalidazioni successive al passo 7.
- `daodan.ui` vede `s1` e `s2` già estratti da `premap.json` insieme al conteggio delle pagine del passo 6: non consuma budget per indovinare i comandi d’avvio di `shop` o `admin`, e se anche omettesse `apps/admin`, `s2` resterebbe comunque nel piano del passo 7 (§3).

### 6.2 Dopo Kiri

Al passo 7 la persona avvia `s2`. Il browser osserva «Apri ordine» e «Filtra ordini» e invia `GET /orders/42`. Lo strumento scrive i controlli osservati nei record del passo 7, attribuiti a `s2`. Se `services/orders` avesse servito una pagina di stato priva di controlli e di finestra, `visual._ui_nodes` non creerebbe alcun nodo `applicazione` spurio. Nessuna domanda torna ai classificatori del passo 6.

Oggi `dynamic.app.chosen` e `_picked` selezionano al più un avvio per radice normalizzata: se due avvii competono per la stessa radice `.`, l’ambiguità resta dichiarata finché un’identità di avvio non attraverserà piano, selettore e tracce.

### 6.3 Sintesi del passo 8 con spina ed effetto verificati

In `consolidate_system_map` i percorsi che toccano le stesse risorse di `admin` vengono valutati nello stesso batch, con i fatti strutturali in testa, la spina minima fino a `store:selected_order` nel mezzo e i vincoli di citazione in coda:

```json
{
  "question": "q8",
  "card_id": "c1",
  "disposition": "proved",
  "name": "Selezione di un ordine nel pannello",
  "area": "amministrazione",
  "types": ["ui_ux"],
  "steps": [1, 2],
  "data": ["Identificativo ordine", "Ordine selezionato"]
}
```

`flow_paths.record` verifica continuità, numerazione ed effetto terminale nella stessa revisione; `flows.check_card` accetta la scheda testuale solo se ogni riga cita un `path:line` esatto dei passi `1` e `2`. La richiesta osservata `GET /orders/42` e la rotta dichiarata `GET /orders/{id}` non generano un arco confermato sul gestore finché manca la prova d’esecuzione lato server.

## 7. Casi di accettazione e misure

| Caso | Esito atteso |
| --- | --- |
| Passi 1–5 (o `stop="find_modules"` / `"link_calls"`) | Zero chiamate a Mukade; `premap.json`, `modules.json`, `technologies.json` ed `engine-edges.sqlite` completi con tutte le lacune e i conflitti conservati. |
| Corsa completa e `discovery_only=True` | Classificazioni statiche eseguite **una sola volta** a fine passo 6; nessuna seconda chiamata a `runnable` all’inizio del 7 e nessuna seconda chiamata a `classify_entry_shapes` all’8. |
| Pacchetto dichiarato in un solo file e importato nel codice del modulo | L’incrocio deterministico con `engine_pass.indexed_dependencies` registra l’evidenza d’uso senza chiamare il modello; la domanda di `stack_review` su quel pacchetto porta le due prove. |
| Progetto senza siti d’indirizzo dinamici | Zero chiamate per gli host; i siti letterali restano `mentioned` dai soli strumenti. |
| `ui_context.build_packet` a fine passo 6 | Contiene `premap.starts`, superfici e conteggi pagine/rotte del 6; seleziona eventuali estratti con `budgeted_maximum_coverage`; cambiare motore invalida `ui.json` senza salvare segreti. |
| Modulo al passo 7 con tutti gli obiettivi già `ready` | Zero chiamate iniziali di `module_commands`; `revise` parte solo su fallimento reale in Kiri. |
| `consolidate_links` su sito non collegato a riga > 160 | Lo slice estrae il simbolo contenitore attorno a `site` e le definizioni a 1 hop; nessun `flows.__doc__` nel prompt utente. |
| Flusso > 16 archi e Meta-Code cards con chiamate tra simboli | La Flow Card conserva la spina fino all’`effect` terminale; le Meta-Code cards seguono l’ordine topologico Tarjan bottom-up passando ai chiamanti il `purpose` verificato dei chiamati a 1 hop. |
| Pagina esplorata senza controlli né finestra; avvio `ready` su modulo con `runnable: false` | Nessun nodo `applicazione` spurio sulla mappa; il modulo mostra l’avvio osservato nella revisione corrente accanto al verdetto del modello. |
| IA disabilitata con vecchi file IA presenti | Zero inferenze e zero effetto di vecchie valutazioni, regole chieste dall’analisi o schede; Step 9 legge solo i fatti grezzi. |

### 7.1 Come decidere nelle misurazioni successive

Una volta completata e verificata l’implementazione (priorità 1–4), la priorità 5 misura l’architettura contro la linea di zero [`benchmarks/step4-baseline/`](../../../benchmarks/step4-baseline/README.md) (record `container` in Kiri su GitHub Actions) e i riferimenti indipendenti di `examples/`. Le misure non decidono se un’integrazione resta: scelgono il contesto e la domanda. Una prima misura senza container, la [misura delle quattro chiamate del passo 4](../../../benchmarks/step4-value/README.md#result), ha mostrato dove la richiesta di oggi è difettosa. Sull’architettura attuata si misura:

1. **Confronto per punto IA contro soli strumenti:** su stessi progetti e commit, attivare un compito alla volta e poi il profilo completo; riportare guadagni verificati, regressioni, precisione, numero di turni, token di input/output, cache hit, latenza e costo da `model-calls.jsonl` (tre ripetizioni).
2. **Scelta della variante:** per ogni integrazione si confrontano, sugli stessi progetti e con la regola scritta prima dei conteggi, la richiesta di oggi e una o più varianti di contesto e di formulazione. Entra in `develop` la variante che recupera più fatti verificati senza aggiungerne di falsi. A parità vince quella che costa meno turni e token. Se nessuna variante batte la linea di zero, si cerca un’altra variante: l’esito non è mai togliere l’integrazione. L’[elenco degli esperimenti](../../plans/ia-revisione-cumulativa.md#4-esperimenti-sulla-richiesta-e-chiusura) è nel piano.
3. **Confronto con le [due passate](ia-due-passate.md):** misurare a parità di esecuzioni consentite quanti avvii o flussi verificati in più recupera una seconda passata rispetto al costo di coordinamento e ripetizione.

## Riferimenti

- [Piano di implementazione](../../plans/ia-revisione-cumulativa.md) e [Decisione architetturale proposta](../../adr/2026-12-27-call-models-on-complete-evidence-with-minimal-verifiable-context.md)
- [Algoritmi su grafo e visite AST](../../architecture/algorithms.md) · [`daodan/core/graph_algorithms.py`](../../../daodan/core/graph_algorithms.py)
- [Note di ricerca](../../research/README.md): [grafi per il contesto](../../research/context-graph-literature.md), [costo del contesto](../../research/context-cost-literature.md), [progettazione dei prompt](../../research/prompt-design-literature.md), [ricostruzione dei flussi](../../research/flow-reconstruction-literature.md)
- [Linea di zero senza IA](../../../benchmarks/step4-baseline/README.md) · [Misura del riesame post-Kiri](../../../benchmarks/run-review/README.md)
- [Contratto dei nove passi](../pipeline-contract.md) · [Inventario delle chiamate IA](../../architecture/services/ai-touchpoints.md)
