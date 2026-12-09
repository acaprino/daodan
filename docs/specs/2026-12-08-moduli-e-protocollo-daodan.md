# Moduli, non-moduli e protocollo `.daodan`: specifica normativa e linee guida

**Stato:** contratto normativo attivo (8 dicembre 2026).  
**Fonte unica nel codice:** [`daodan/core/module_taxonomy.py`](../../daodan/core/module_taxonomy.py) (importa `SURFACES` da `daodan/core/registry_build.py`).  
**Collegamenti:** [`docs/specs/architettura.md`](architettura.md) · [`docs/architecture/steps/04-find-modules.md`](../architecture/steps/04-find-modules.md) · [`tests/references/verify_corpus.py`](../../tests/references/verify_corpus.py).

Questa specifica definisce:
1. che cosa **è** e che cosa **non è** una build unit / un modulo in Daodan;
2. la tassonomia ortogonale dei tipi (`category`, `kind`, `surfaces`, `runnable`) e le regole di confine;
3. gli archi tra moduli, i nodi tecnologia e i nodi esterni;
4. il protocollo di generazione dei file `.daodan` e delle viste;
5. il protocollo di verifica a 4 livelli (L1–L4);
6. le linee guida operative per prompt, black box e agenti.

---

## 1. Che cosa È e NON È un modulo

### 1.1 Unità di build (requisito strutturale)

Un'unità entra in `modules` se e solo se soddisfa **entrambe** le condizioni:

1. **Ha un manifest di build reale** (un file blob tracciato nel repository, mai una directory né `null`), riconosciuto da un ecosistema di build/packaging (`package.json`, `Cargo.toml`, `pyproject.toml`, `go.mod`, `pom.xml`, `build.gradle*`, `*.csproj`, `*.vcxproj`, `*.xcodeproj/project.pbxproj`, `Package.swift`, `composer.json`, `Gemfile`, `pubspec.yaml`, `mix.exs`, `CMakeLists.txt`, `meson.build`, `build.sbt`, `Chart.yaml`, `buf.yaml`, `manifest.json` di estensione browser, `hugo.toml`, ecc.).
   - **Unica eccezione ammessa:** un `Dockerfile` autonomo che costruisce un servizio o un'immagine di prodotto in una cartella priva di altro manifest di build (es. `src/accounts/accounts-db/Dockerfile` in `bank-of-anthos`, `grafana/Dockerfile` in `teslamate`). Anche in questo caso `manifest` indica il `Dockerfile` esatto (mai `null`) e `tool` è `"docker"`.
2. **È posseduta dal progetto analizzato** (non vendored, non fixture/template di test, non file generato).

Un'unità di build si classifica poi in una di due categorie (`category`):
- **`module` (modulo del prodotto):** codice o artefatto che partecipa al prodotto software o ai suoi flussi (avviato a runtime o importato/caricato da codice di prodotto).
- **`support` (unità di supporto):** unità con manifest reale che resta **fuori** dai flussi del prodotto (workspace orchestratore, configurazione/deploy, tooling interno, test, benchmark, esempi, documentazione).

### 1.2 Identità, fusione nella stessa cartella e `unit_key`

Due manifest possono trovarsi nella stessa cartella (`root`):

| Caso | Regola | Esempio reale |
| --- | --- | --- |
| **Stessa cartella, stesso ecosistema, stesso bersaglio** (manifest secondario/overlay: `angular.json`, `pnpm-workspace.yaml`, `nx.json`, `lerna.json`, `tsconfig.json` accanto a `package.json`; oppure `requirements.txt` accanto a `pyproject.toml` per la stessa unità) | **Si fondono in una sola unità** (un solo record in `modules`, con il manifest primario) | `jhipster-sample` (`.`): `package.json` + `angular.json` → una sola unità `jhipster-sample-application` |
| **Stessa cartella, ecosistemi diversi** | **Restano unità distinte**, identificate da `(root, ecosystem)` | `bookstack` (`.`): `composer.json` + `package.json`; `yaak` (`crates/yaak-*`): `Cargo.toml` + `package.json` |
| **Stessa cartella, stesso ecosistema, bersagli nominati distinti** (manifest multi-target: Xcode `.xcodeproj`, `CMakeLists.txt`, `meson.build`, `.csproj`/`.vcxproj` distinti nella stessa cartella) | **Restano unità distinte**, ciascuna con il proprio `name` univoco | `icecubesapp` (`.`): `IceCubesApp`, `IceCubesNotifications`, ...; `files-winui`: `.vcxproj` + `.Win32.vcxproj` |

Ogni unità riceve una chiave globale deterministica da `module_taxonomy.unit_key(name, root, tool, all_units=...)`:
- `name` univoco nel progetto → `name`;
- `name` duplicato in cartelle diverse → `f"{name}@{root}"` (es. `codex-monitor@.`, `codex-monitor@src-tauri`);
- `(name, root)` duplicato su ecosistemi diversi → `f"{name}@{root}@{tool}"`;
- unità senza nome (`name: null`) sola nella propria cartella → `root` (es. `.`);
- unità senza nome in una cartella condivisa con altre unità → `f"{root}@{tool}"` (es. `.@npm`).

**Invariante:** nessuna coppia di unità in un progetto può condividere `(root, ecosystem_family(tool), name)` né lo stesso `unit_key`. I riferimenti tra moduli (`module_edges`, `externals.used_by`, `commands.json` `unit`) non possono mai usare un nome ambiguo.

### 1.3 Non-moduli (esclusi da `modules`)

Non sono moduli né unità di supporto (restano semplici cartelle/file del grafo, mai in `modules`):

1. **Cartelle sciolte senza manifest di build né `Dockerfile` eseguibile** (`scripts/`, `docs/` con solo Markdown, `infra/`, `assets/`, `migrations/`, cartelle sorgente senza manifest proprio).
2. **Cartelle intermedie vuote di build multi-progetto** (es. directory padre Gradle/Maven che solo raggruppano sottomoduli senza build né sorgenti propri).
3. **Codice vendored o di terze parti copiato nel repository** (`vendor/`, `third_party/`, `node_modules/`).
4. **Template, scaffolder e fixture di test** i cui manifest servono come dati di prova del prodotto (es. `test/fixtures/*/package.json`, scheletri di generatori).
5. **Sottocartelle CMake/Meson/Make prive di artefatto proprio** (contengono solo `add_subdirectory` o file inclusi nel target padre).

---

## 2. Tassonomia ortogonale (`category`, `kind`, `surfaces`, `runnable`)

Le quattro proprietà sono ortogonali e definite una sola volta in `daodan/core/module_taxonomy.py`:

| Campo | Dominio chiuso | Regola |
| --- | --- | --- |
| `category` | `"module"`, `"support"` | Distingue modulo del prodotto vs unità di supporto |
| `kind` (`module`) | `"app"`, `"service"`, `"worker"`, `"cli"`, `"library"`, `"plugin"` | Ruolo del modulo. **`engine` è rimosso** (confluisce in `service` o `worker`) |
| `kind` (`support`) | `"workspace"`, `"config"`, `"tooling"`, `"test"`, `"benchmark"`, `"example"`, `"docs"` | Ruolo dell'unità di supporto |
| `surfaces` | Lista senza duplicati di valori in `registry_build.SURFACES` (`web`, `webview`, `desktop`, `tui`, `android`, `ios`, `windows`) | **Obbligatoria (≥ 1 voce) se e solo se `category == "module"` e `kind == "app"`**. Vuota (`[]`) per ogni altro `kind` e per tutto `support` |
| `runnable` | `bool` | **`true` se e solo se `category == "module"` e `kind in {"app", "service", "worker", "cli"}`**. Sempre `false` per `library`, `plugin` e tutto `support` |

### 2.1 Semantica dei `kind`

- **Moduli avviabili (`category = "module"`, `runnable = true`):**
  - `app`: processo con almeno un'interfaccia utente (`surfaces` non vuoto). Include app web, webview (Electron/Tauri), desktop native, mobile (`android`, `ios`), Windows native e TUI a schermo intero (`surfaces = ["tui"]`). Un'app multipiattaforma elenca tutte le superfici che serve (es. `bsky.app`: `["android", "ios", "web"]`).
  - `service`: processo headless che espone API, RPC, IPC, protocolli di rete o database di prodotto (`surfaces = []`).
  - `worker`: processo in background (coda, scheduler, cron, helper daemon senza interfaccia) (`surfaces = []`).
  - `cli`: eseguibile a riga di comando orientato a comandi/batch (`surfaces = []`).
- **Moduli passivi (`category = "module"`, `runnable = false`):**
  - `library`: codice importato/linkato da altri moduli o pubblicato come pacchetto/SDK, privo di avvio di prodotto autonomo.
  - `plugin`: estensione caricata da un host (browser extension, IDE/editor plugin, Tauri plugin, QuickLook/Safari extension).
- **Unità di supporto (`category = "support"`, `surfaces = []`, `runnable = false`):**
  - `workspace`: radice o contenitore multi-modulo senza codice di prodotto né avvio proprio.
  - `config`: configurazione pura, deploy o packaging (chart Helm, template, infra dichiarativa).
  - `tooling`: strumenti, lint, generatori o script interni di sviluppo del repository.
  - `test`: suite di test con proprio manifest.
  - `benchmark`: suite di benchmark con proprio manifest.
  - `example`: demo, sample o tutorial con proprio manifest.
  - `docs`: documentazione o sito di documentazione con proprio manifest.

### 2.2 Regole di confine (10 casi verificati sul corpus)

| # | Caso di confine | Classificazione normativa | Motivazione |
| --- | --- | --- | --- |
| 1 | **Sito `docs` con `dev`/`start` proprio** (Docusaurus, VitePress, Hugo, Mintlify, Nextra) | `support` / `docs`, `surfaces=[]`, `runnable=false` | Il server locale serve solo l'anteprima della documentazione, non un flusso di prodotto. Eventuali comandi `starts` di anteprima docs non qualificano l'unità come `app`. |
| 2 | **Sito `docs` / showcase che espone API o flussi del prodotto** (es. portale integrato con backend prodotto) | `module` / `app`, `surfaces=["web"]`, `runnable=true` | Solo se partecipa ai flussi del prodotto (altrimenti vale la regola 1: es. `@chakra-ui/www` sito di documentazione del design system è `support`/`docs`). |
| 3 | **Radice `workspace` che orchestra sottomoduli** (`package.json` con `workspaces`, `Cargo.toml` virtuale, `pnpm-workspace.yaml`, `*.slnx`) | `support` / `workspace`, `surfaces=[]`, `runnable=false` | Gli script radice (`npm run dev` che delega a `apps/web` e `apps/api`) appartengono al sistema intero (`whole_system` / `targets` in `commands.json`), mai come avvio proprio del workspace. |
| 4 | **Radice con `workspaces` che contiene codice proprio o avvia un processo proprio** | Classificata per ciò che fa (`module` / `app`, `service`, `cli`, `library`, ...) | Il fatto di dichiarare anche membri di workspace non rende `workspace` una radice che possiede codice o un entrypoint proprio. |
| 5 | **Libreria con script `bin`/CLI accessorio** (es. `@blueprintjs/core`, `sqlmodel`, migrator/codegen ausiliario) | `module` / `library`, `surfaces=[]`, `runnable=false` | La natura primaria dell'unità è essere importata come libreria; uno script di supporto o build non la trasforma in `cli`. |
| 6 | **Pacchetto il cui scopo primario è il comando CLI** (anche se esporta funzioni JS/Python/Rust) | `module` / `cli`, `surfaces=[]`, `runnable=true` | L'utente finale installa e avvia il binario CLI come prodotto principale. |
| 7 | **Bundle frontend statico / asset pipeline senza server proprio** (es. `package.json` di compilazione CSS/JS servito da Laravel/Rails/Django alla stessa radice) | `support` / `tooling`, `surfaces=[]`, `runnable=false` (se compila soli asset del backend) oppure `module` / `library` (se esporta componenti condivisi); `module` / `app` con `surfaces=["web"]` solo se è una SPA/app frontend con proprio dev server e rotte | Distingue un bundler di asset (`bookstack` npm) da una SPA autonoma (`koel` / `jhipster` frontend). |
| 8 | **Plugin di prodotto vs plugin di lint/build interno** | Estensione di prodotto (browser, IDE, Tauri, host) → `module` / `plugin`; plugin ESLint/Babel/Vite usato solo per sviluppare il repo → `support` / `tooling` | I secondi non entrano mai nel prodotto distribuito. |
| 9 | **Repository che è esso stesso un'app dimostrativa** vs **cartella `examples/` dentro un prodotto/libreria** | Repo-esempio (`bank-of-anthos`, `quarkus-super-heroes`, `bakerydemo`, `sveltekit-realworld`): i suoi moduli sono `module` (`app`/`service`/`worker`/...); sottoprogetti in `examples/` di una libreria (`axum`, `ratatui-lib`, `sqlmodel`): `support` / `example` | Nel primo caso l'app è il soggetto dell'analisi; nel secondo sono dimostrazioni accessorie della libreria. |
| 10 | **App multipiattaforma** (`bsky.app`, Tauri con mobile, Flutter multi-target) e **ex `engine`** (`lapce-proxy`) | Multipiattaforma: `module` / `app` con **tutte** le superfici dichiarate in `surfaces` (es. `["android", "ios", "web"]`). Ex `engine`: `module` / `service` (se serve RPC/IPC/rete, es. `lapce-proxy`) o `worker` | Elimina il compromesso forzato di una sola superficie scalare e rimuove il tipo orfano `engine`. |

---

## 3. Archi tra moduli, tecnologie e nodi esterni

### 3.1 Tipi di arco tra moduli (`MODULE_EDGE_KINDS`)

Ogni arco in `graph.json["module_edges"]` usa un `kind` dall'elenco chiuso di `module_taxonomy.MODULE_EDGE_KINDS` (18 valori, nessun testo libero):

| Gruppo | Valori ammessi | Significato |
| --- | --- | --- |
| Build & struttura | `dependency`, `dev-dependency`, `build-dependency`, `workspace-member`, `project-reference` | Dipendenza a runtime, sviluppo, build, appartenenza al workspace o riferimento progetto (.NET/TS) |
| Comunicazione runtime | `http`, `rpc`, `ipc`, `message` | Chiamate HTTP/REST, gRPC/tRPC/JSON-RPC, IPC/Tauri/Electron/FFI, code/eventi/pub-sub |
| Dati & asset | `database`, `shared-storage`, `assets`, `codegen` | Accesso a DB/schema condiviso, storage/file condivisi, bundle/asset statici, generazione codice |
| Composizione & ciclo di vita | `embeds`, `launches`, `tests`, `config`, `docs` | Inclusione/packaging di un modulo in un altro, avvio processo figlio, suite che testa il modulo, configurazione/deploy del modulo, documentazione del modulo |

### 3.2 Tecnologie vs Servizi esterni

- **Tecnologie (`group:technologies` → `technology:<id>`):** solo voci di `daodan/data/service-registry.json` con `category in {"framework", "tool"}`. Le librerie (`category == "library"`) non diventano nodi grafo: restano nello stack del modulo. Gli alias noti (`TECH_ALIASES`: `github-actions` → `github.actions`, `tailwindcss` → `tailwind`, `junit4`/`junit5` → `junit`) vengono sempre risolti al `catalog_id` canonico.
- **Servizi esterni (`external:<id>`):** solo sistemi, servizi SaaS/cloud, registri/API ospitati, infrastrutture o daemon/runtime esterni contattati o avviati a runtime dal progetto (`category == "service"` nel registro, daemon/runtime ospitati, oppure servizio/host esterno non presente nel registro). **Vietato** inserire in `externals` framework (`laravel`, `codemirror`, `lexicaleditor`, `customtkinter`, `sveltekit`), librerie o strumenti puramente locali di build/test/lint (`phpunit`, `phpstan`, `jest`, `eslint`, `esbuild`).
- **Coerenza specie (`species`):** ogni nodo esterno in `system.json` e `graph.json["externals"]` usa una specie esterna valida (`attore`, `dispositivo`, `filesystem`, `servizio o API`, `gateway`, `database`, `coda`, `autenticazione`, `applicazione`, `altro` — mai `schermata`, `funzionalità`, `entità`, `lavoro a orario` o valori fuori catalogo) e, per ogni `registry` condiviso tra `system.json` e `graph.json`, le due specie coincidono esattamente.

---

## 4. Protocollo di generazione (JSON → `.daodan` → viste)

1. **Sorgenti di un caso di riferimento:** `examples/<case>/{source,system,graph,commands,expected}.json`.
2. **Mappa di sistema (`system.json`):**
   - Ha **una sola radice interna** (nodo interno con `inside: null`), il cui `name` definisce `project.name` nel `.daodan` (oppure `title` esplicito se documentato).
   - Ogni `member` `store:<id>` corrisponde a uno store dichiarato in `graph.json["stores"]`.
   - Ogni nodo esterno con `registry` in `system.json` (esclusi `attore`/`dispositivo`/`filesystem`) compare anche in `graph.json["externals"]` con la stessa `type` (`species` esterna valida); `graph.json` può elencare singoli provider concreti raggruppati da un nodo concettuale di `system.json`.
   - Ogni riferimento `inside`, `on`, `entries`, `effects`, `arrows` risolve tramite `system_map.key()`.
   - Nessuna citazione punta a una riga vuota o fuori file né a file `.env` con segreti (in `graph.json`/`commands.json` sono ammessi solo file `.env*` effettivamente committati nel repository).
3. **Generazione `.daodan` (`tests/references/project_files.py`, modalità `--strict`):**
   - **Zero drop silenziosi:** ogni modulo, arco tra moduli, rotta (incluse `static` senza `handler` e ingressi senza `caller`), store, esterno, chiamata esterna, citazione con spazi (`parse_place`) e membro di sistema deve produrre le righe SQLite attese; un riferimento non risolto o ambiguo solleva `ValueError`.
   - **Chiavi univoche:** ogni modulo usa `ref = f"module:{unit_key}"` e scrive in `attributes_json` `category`, `kind`, `surfaces`, `runnable` (propagati da `visual.py` e `project_rows.py` come `module_category`, `module_kind`, `surfaces`, `runnable` in `daodan/visual@1` e `app_view.view()`).
   - **Proprietà dei file alla radice `.`:** i file sotto `.` che non ricadono nella `root` di nessun sottomodulo ricevono l'arco `member` verso il modulo `root == "."` competente, garantendo `unassigned.count == 0` in `app_view.view()`.
   - **Navigabilità dei flussi in `app_view.flow()`:** ogni passo di flusso di sistema nel `.daodan` è proiettato sui nodi visibili in `app_view.view()` tramite i suoi archi `member` / `step_edges`, così da evidenziare l'arco corrispondente senza cadere in `estremo fuori dalla vista`.
   - **Rigenerazione senza checkout locale (`write_from_tree`):** l'elenco file/cartelle e `git_committed_at` vengono letti dall'albero Git immutabile (cache GitHub o checkout read-only), senza mai eseguire codice del progetto analizzato.
4. **Pagine e registro:** dopo la rigenerazione dei `.daodan`, `case_pages.py` rigenera `docs/real-cases/*.md` e `docs/real-cases/README.md`, e `real_references.py registry` rigenera `docs/real-cases/COMMANDS.md`.

---

## 5. Protocollo di verifica a 4 livelli (L1–L4)

Ogni modifica ai casi in `examples/` o al generatore passa dal verificatore read-only `tests/references/verify_corpus.py`:

| Livello | Oggetto | Controlli bloccanti |
| --- | --- | --- |
| **L1 — Integrità SQLite & Sync** | `<case>.daodan` | Apertura `project_file.open_project`, `project_file.check` = 0 errori, `user_version = 1`, `application_id = 0x44414F44`, `project_rows.to_envelope()` valido, sincronizzazione esatta rispetto a `project_files.rows_of(..., strict=True)` |
| **L2 — Coerenza & Viste** | `source` + `system` + `graph` + `commands` + `expected` + `.daodan` | Validazione `module_taxonomy.validate_module_classification` e `duplicate_unit_identities` su ogni modulo; `module_edges.kind in MODULE_EDGE_KINDS` e zero self-loop (`from != to`); zero `unit` ambigui in `commands.json`; nessun `workspace` con `starts` proprio non-`whole_system` (le altre unità `support` non richiedono comandi, e mantengono eventuali comandi dichiarati); zero framework/librerie in `externals`; parità `store:*`, `sys_ext_regs <= graph_ext_regs` e specie esterna valida/concorde tra `system.json` e `graph.json`; singola radice interna / `project.name`; `app_view.view()` con `unassigned.count == 0`; `app_view.flow()` navigabile; zero passi isolati spuri |
| **L3 — Completezza & Manifest** | `graph.json` + `expected.json` vs albero Git reale | Ogni `manifest` è un blob reale (mai `tree`); copertura manifest reali (inclusi `Cargo.toml` workspace root) o gap dichiarato; tutti gli alias `TECH_ALIASES` risolti; `expected.json` con campo `units` allineato a `graph.json` |
| **L4 — Veridicità sui sorgenti** | Citazioni di `system`, `graph`, `commands`, `.daodan` vs commit su GitHub | Verifica read-only (GraphQL con fallback raw automatico quando `len(text.encode()) < byteSize` per blob > 512 KB): ogni file/cartella esiste al commit esatto; ogni riga citata è dentro il file e **non vuota**; ogni testo `has` compare entro ±3 righe; ogni simbolo e ogni letterale di rotta esiste davvero nel blob. Zero esecuzione di codice analizzato |

**Gate di accettazione:** 0 errori su L1, L2, L3, L4 su tutti i 238 casi; suite `Verify` su GitHub Actions (`tests/test_module_taxonomy.py` + `tests/references/test_*.py` + `viewer/`) verde; suite core su Modal verde.

---

## 6. Linee guida per prompt, black box e agenti

1. **Un solo padrone del vocabolario:** nessun prompt, schema JSON, ruolo plugin o test definisce elenchi propri di tipi di modulo, superfici o tipi di arco. Tutti importano da `daodan/core/module_taxonomy.py` (che a sua volta importa `SURFACES` da `registry_build.py`).
2. **Il codice non decide al posto del modello (black box `runnable` v9):**
   - `runnable.py` invia solo fatti certi e chiede al modello `{unit, category, kind, surfaces, runnable, description}`.
   - `runnable.check()` conserva il verdetto del modello ma, tramite `validate_module_classification()`, segnala il gap `box_module_inconsistent` se il modello produce una combinazione incoerente (es. `support` con `runnable=true`, `app` con `surfaces=[]`), senza sovrascrivere né indovinare.
   - Le 10 regole di confine della §2.2 guidano sinteticamente il prompt `SYSTEM` di `runnable.py` e i documenti in `plugins/codebase-map/`.
3. **Comandi di orchestrazione (`commands.py`):**
   - I comandi che avviano più moduli da una radice `workspace` si registrano come `whole_system` (o con `targets` verso i moduli avviati), mai come `starts` propri del `workspace`.
   - I riferimenti ai moduli nei prompt e nei JSON usano sempre `unit_key` quando un nome non è univoco nel progetto.
4. **Mappa di sistema (`system-mapper.md`):**
   - Sempre una sola radice interna di sistema; mai nomi di esempi/tutorial come radice principale.
   - Gli esterni citano solo servizi/infrastrutture esterne con `registry` e `type` allineati a `service-registry.json`.
5. **Isolamento assoluto:** nessun prompt, script di verifica o rigenerazione esegue codice del progetto analizzato sull'host.
