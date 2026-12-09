# Daodan: filosofie, definizioni e logiche di moduli, ingressi e flussi

> **Ruolo del documento:** indice concettuale e glossario orientativo. Non duplica l'autorità normativa: ogni regola rimanda al proprio padrone unico nel codice e nelle specifiche sotto elencate.

## 1. Mappa delle specifiche (cosa è normato e cosa manca)

| Ambito | Fonte normativa / tecnica | Stato |
| --- | --- | --- |
| Moduli, non-moduli, tassonomia a 4 assi, archi, protocollo `.daodan` e verifica L1–L4 | [`04-find-modules.md`](architecture/steps/04-find-modules.md#canonical-module-taxonomy-module_taxonomypy) · [`08-assemble-graph.md`](architecture/steps/08-assemble-graph.md#reference-corpus-daodan-generation-and-l1l4-verification) · [`daodan/core/module_taxonomy.py`](../daodan/core/module_taxonomy.py) | Normativo attivo |
| Principi, pipeline a 8 step, nodi/specie/nature, flussi, schema SQLite `.daodan` | [`specs/architettura.md`](specs/architettura.md) · [`daodan/core/project_schema.sql`](../daodan/core/project_schema.sql) | Contratto di arrivo |
| Contratto black box AI (`runnable` v10, `commands` v5) | [`daodan/core/boxes/README.md`](../daodan/core/boxes/README.md) · [`benchmarks/box-context/README.md`](../benchmarks/box-context/README.md) | Operativo |
| Meccanica nel codice e scostamenti dal contratto | [`architecture/README.md`](architecture/README.md) · [`04-find-modules.md`](architecture/steps/04-find-modules.md) · [`05-find-entry-points.md`](architecture/steps/05-find-entry-points.md) · [`08-assemble-graph.md`](architecture/steps/08-assemble-graph.md) | Tecnico |
| Rassegna bibliografica sui flussi (non normativa) | [`research/2026-11-11-flow-reconstruction-detailed.md`](research/2026-11-11-flow-reconstruction-detailed.md) | Ricerca |

**Parti ancora prive di specifica dedicata:**
- **Modello piccolo locale / benchmark a 4 bracci per `commands`** (es. Gemma 3 / FunctionGemma): tracciato in [`backlog.md`](backlog.md) come Fase B «con una spec sua» ancora da redigere; oggi esistono solo le misure con Sonnet e Haiku in [`benchmarks/box-context/README.md`](../benchmarks/box-context/README.md).
- **Estensione del black box `commands` a `build`, `prep` e `debug`:** indicata come obiettivo in [`specs/architettura.md`](specs/architettura.md) e registrata tra gli scostamenti in [`architecture/services/ai-touchpoints.md`](architecture/services/ai-touchpoints.md), ma priva di schema e regole operative oltre a `starts` e `tests` (coperti da `commands` v5).

---

## 2. Filosofia e principi invarianti

Definiti in [`AGENTS.md`](../AGENTS.md) e [`specs/architettura.md`](specs/architettura.md):

1. **Strumento ufficiale prima di tutto (regola d'oro) e zero overfitting:** Daodan interroga parser, build tool, compilatori (SCIP) e introspettori ufficiali dei framework, e legge codice/markup tramite alberi sintattici (tree-sitter), mai con euristiche sui nomi di cartella o regole `if` cucite su un singolo progetto.
2. **Una competenza per step, un padrone per fatto:** la pipeline scorre sempre su 8 identificatori semantici (`list_files` → `read_code` → `recognize_stack` → `find_modules` → `find_entry_points` → `link_calls` → `run_and_observe` → `assemble_graph`). Nessuno step riscopre ciò che uno step a monte ha già stabilito.
3. **Isolamento assoluto (regola invalicabile):** build, macro, CLI di framework, test e app del progetto analizzato girano **solo** nel container Kiri di Daodan dietro [`egress_proxy.py`](../daodan/core/egress_proxy.py), mai sull'host. Senza container lo step produce una **lacuna** con la causa, mai un'esecuzione locale.
4. **Gradi di prova distinti e zero silenzi:** ciò che è `osservato` a runtime, `provato` dal compilatore, `dichiarato` dai manifest o `proposto`/`dedotto` da un modello conserva sempre provenienza e grado senza promozioni silenziose; tutto ciò che non si è potuto risolvere diventa una lacuna esplicita con causa e rimedio.

---

## 3. Modulo e logica di identificazione

Fonte unica del vocabolario nel codice: [`daodan/core/module_taxonomy.py`](../daodan/core/module_taxonomy.py) (documentata in [`04-find-modules.md`](architecture/steps/04-find-modules.md#canonical-module-taxonomy-module_taxonomypy)).

### 3.1 Che cosa è (e non è) una build unit

- **Requisito strutturale:** un'unità entra in `modules` se e solo se **(a)** possiede un **manifest di build reale** tracciato nel repository (`package.json`, `Cargo.toml`, `pyproject.toml`, `go.mod`, `pom.xml`, `build.gradle*`, `*.csproj`, `CMakeLists.txt`, `meson.build`, `pubspec.yaml`, ecc. — unica eccezione un `Dockerfile` autonomo in una cartella priva di altro manifest di build) e **(b)** appartiene al progetto analizzato.
- **Esclusioni (non-moduli):** non diventano mai build unit le cartelle sciolte prive di manifest (`scripts/`, `docs/` solo Markdown, `infra/`, `assets/`), le directory padre vuote, il codice vendored (`vendor/`, `third_party/`, `node_modules/`), i template/fixture di test e le sottocartelle CMake/Meson senza artefatto proprio. **Il codice non inventa mai un modulo dal nome di una cartella.**
- **Fusione nella stessa cartella e `unit_key`:**
  - *Stessa cartella, stesso ecosistema, stesso bersaglio* (es. `package.json` + `angular.json`, o `pyproject.toml` + `requirements.txt`): **si fondono** in una sola unità.
  - *Stessa cartella, ecosistemi diversi* (`composer.json` + `package.json`, `Cargo.toml` + `package.json`) o *bersagli nominati distinti* (multi-target Xcode, CMake, `.csproj`/`.vcxproj` separati): **restano unità distinte**, identificate senza ambiguità da `unit_key` (`name`, `name@root`, `name@root@tool`).

### 3.2 Tassonomia ortogonale a 4 assi

Il codice raccoglie i soli fatti statici certi; il black box `runnable` (v10, [`daodan/core/boxes/runnable.py`](../daodan/core/boxes/runnable.py)) classifica ogni unità sui 4 campi ortogonali:

| Campo | Dominio chiuso | Regola di coerenza |
| --- | --- | --- |
| `category` | `module`, `support` | `module` partecipa al prodotto o ai suoi flussi (runtime o link); `support` resta fuori dai flussi del prodotto |
| `kind` (`module`) | `app`, `service`, `worker`, `cli`, `library`, `plugin` | Ruolo del modulo di prodotto (`engine` è abolito e confluisce in `service` o `worker`) |
| `kind` (`support`) | `workspace`, `config`, `tooling`, `test`, `benchmark`, `example`, `docs` | Ruolo dell'unità di supporto (gli script di orchestrazione di un `workspace` vanno su `whole_system` / `targets`, mai come avvio proprio del workspace) |
| `surfaces` | `web`, `webview`, `desktop`, `tui`, `android`, `ios`, `windows` | Obbligatoria (≥ 1 voce) **se e solo se** `category == "module"` e `kind == "app"`; vuota (`[]`) ovunque altrove |
| `runnable` | `bool` | `true` **se e solo se** `category == "module"` e `kind in {"app", "service", "worker", "cli"}`; sempre `false` per `library`, `plugin` e tutto `support` |

### 3.3 Relazioni tra moduli, tecnologie, esterni e moduli logici

- **Archi tra moduli (`MODULE_EDGE_KINDS`, 18 valori chiusi):** struttura/build (`dependency`, `dev-dependency`, `build-dependency`, `workspace-member`, `project-reference`), comunicazione runtime (`http`, `rpc`, `ipc`, `message`), dati/asset (`database`, `shared-storage`, `assets`, `codegen`), ciclo di vita (`embeds`, `launches`, `tests`, `config`, `docs`).
- **Tecnologie vs servizi esterni:** framework e tool del catalogo diventano nodi `technology:<id>` sotto `group:technologies` (le librerie restano nello stack del modulo); in `externals` entrano **solo** servizi, API ospitate, database o daemon contattati a runtime, mai framework o tool locali di build/lint/test.
- **Moduli logici/astratti:** accanto alle build unit concrete (`provenance: build`), il grafo ammette raggruppamenti per responsabilità `declared` (`codebase-modules.json`), `proposed` (`proposals.json`, verificati membro per membro) e nodi astratti della mappa di sistema (es. «Gestione ordini»).

---

## 4. Punti di ingresso (`entry points`)

Un **punto di ingresso** è il sito in cui un utente, una richiesta di rete, un comando, un timer o un evento esterno entra nel codice del progetto, legato deterministicamente a una funzione precisa dello snapshot da [`daodan/core/binder.py`](../daodan/core/binder.py) (tramite export del modulo, span AST esatto o `handler` + `file:line`; ogni legame non univoco diventa una lacuna esplicita).

- **10 tipi chiusi (`entry_kinds` in [`daodan/data/entry-queries.json`](../daodan/data/entry-queries.json)):** `controllo dell'interfaccia`, `rotta`, `comando`, `messaggio`, `evento hardware`, `orario`, `cambio di un dato`, `avvio di un processo`, `evento del repository`, `evento del sistema operativo` (più `nessun ingresso` per escludere forme non pertinenti).
- **Tre livelli di scoperta in ordine di autorità** ([`05-find-entry-points.md`](architecture/steps/05-find-entry-points.md)):
  1. **Introspezione ufficiale del framework nel container** (primaria quando disponibile): `next typegen`, `react-router routes --json`, `nuxt prepare`, `svelte-kit sync`, compilatori di template Angular e Astro.
  2. **Scanner universale e manifest nel container:** OWASP Noir (`noir scan`, rotte backend/CLI/schemi mobile senza eseguire l'app, unito e deduplicato rispetto alle sorgenti dedicate) più gli ingressi estratti dai manifest della pre-mappa (binari Cargo, `project.*`, trigger CI, servizi Compose).
  3. **Query tree-sitter sull'host e osservazione dinamica:** [`daodan/core/entries.py`](../daodan/core/entries.py) legge dall'AST attributi UI (`onClick`, `@click`), decoratori (`#[tauri::command]`), argomenti e la rete `residuo` (simboli da cui partono chiamate ma che nessun simbolo interno chiama); lo step opzionale `run_and_observe` aggiunge la prova dinamica azionando i controlli reali nel container via Playwright/WebKitGTK.

---

## 5. Flussi, nodi e modello della mappa (`.daodan`)

Definiti in [`specs/architettura.md`](specs/architettura.md), [`daodan/core/node_model.py`](../daodan/core/node_model.py), [`daodan/core/flows.py`](../daodan/core/flows.py) e [`daodan/core/system_map.py`](../daodan/core/system_map.py):

- **Che cos'è un flusso:** un percorso ordinato di passi collegati che parte da uno o più **ingressi** (`entries`), attraversa nodi del sistema lungo archi con verso, condizioni, profilo e prove compatibili (chiamate risolte da SCIP in `link_calls`, raccordi HTTP/IPC/store in `assemble_graph` e `flows.py`, chiamate osservate in `run_and_observe`), e termina negli **esiti o effetti** (`effects`, come la lettura/scrittura di uno store o una risposta esterna).
- **Nessuna catena per prossimità:** chiudere due funzioni o microservizi nello stesso gruppo («Pagamenti») riassume le loro frecce verso l'esterno ma **non** inventa un flusso end-to-end se manca la prova del collegamento interno fra i due.
- **Varianti e profili di deploy:** due ingressi che portano allo stesso esito, oppure lo stesso processo sotto configurazioni diverse (es. profilo Kubernetes standard vs profilo monolitico in Bank of Anthos), sono **varianti** di un solo flusso, persistite in SQLite nel file `.daodan` (`flows` → `variants` → `variant_endpoints` → `steps` → `step_edges` e `step_transitions`, con supporto a diramazioni condizionate e cicli).
- **6 tipi di flusso nella mappa di sistema (`system_map.FLOW_TYPES`):** `funzionale`, `operativo`, `tecnico`, `dati`, `hardware`, `devops`.
- **Nodi, 24 specie e 5 nature (`node_model.py`):** ogni nodo della mappa appartiene a una delle 24 **specie** chiuse, da cui si ricavano automaticamente una o più delle **5 nature**:
  - `persone`: `attore`, `applicazione`, `schermata`;
  - `logico`: `funzionalità`, `servizio o API`, `gateway`, `autenticazione`, `lavoro a orario`, `altro`;
  - `dati`: `entità`, `store`;
  - `codice`: `modulo`, `cartella`, `file`, `simbolo`, `tecnologia`;
  - `fisico`: `database`, `coda`, `filesystem`, `dispositivo`, `container`, `servizio in esecuzione`, `rete` (un servizio esterno è insieme `logico` e `fisico`).
- **Lettura in due versi:** la mappa si esplora **in verticale per profondità** (aprendosi sul posto dal grafo radice fino a cartelle, file e simboli, senza ricalcolare l'intero layout) e **in orizzontale per natura** (evidenziando o isolando i soli nodi delle nature scelte).
