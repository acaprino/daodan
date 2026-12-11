# Guida di riferimento: moduli, proprietà, criteri di classificazione, ingressi e flussi

> **Scopo del documento:** manuale di riferimento completo — sia per le **persone** che vogliono censire, classificare e descrivere manualmente un repository (ad esempio per redigere riferimenti `graph.json` / `commands.json` / `system.json`, dichiarare `codebase-modules.json` o verificare l'output dell'analisi), sia per allineare prompt, black box e verificatori.  
> **Corpus:** i 238 casi di riferimento scritti a mano in `examples/<caso>/` (`source.json` con repository e commit, poi `system.json`, `graph.json`, `commands.json` ed `expected.json`); gli esempi con un nome di progetto vengono da lì.  
> **Fonti nel codice:** [`daodan/core/module_taxonomy.py`](../daodan/core/module_taxonomy.py) · [`daodan/core/modules.py`](../daodan/core/modules.py) · [`daodan/core/module_derive.py`](../daodan/core/module_derive.py) · [`daodan/core/module_records.py`](../daodan/core/module_records.py) · [`daodan/core/delegated_tasks/runnable.py`](../daodan/core/delegated_tasks/runnable.py) · [`daodan/core/delegated_tasks/commands.py`](../daodan/core/delegated_tasks/commands.py) · [`tests/references/real_references.py`](../tests/references/real_references.py) · [`tests/references/verify_corpus.py`](../tests/references/verify_corpus.py).\
> **Contratti collegati:** [`specs/architettura.md`](specs/architettura.md) · [`architecture/steps/04-find-modules.md`](architecture/steps/04-find-modules.md) · [`architecture/steps/05-find-entry-points.md`](architecture/steps/05-find-entry-points.md) · [`architecture/steps/08-assemble-graph.md`](architecture/steps/08-assemble-graph.md).

---

## 1. Principi fondamentali

Ogni scelta di modellazione in Daodan discende da sei regole invarianti:

1. **Un modulo fisico nasce solo da un manifest di build, mai dal nome di una cartella.** Se un progetto ha `src/auth/`, `src/billing/` e `src/orders/` sotto un unico `pyproject.toml` o `package.json`, l'unità di build è **una sola** (la radice). I tagli per dominio o responsabilità non si inventano come finte unità di build: vivono su un livello separato (moduli logici in `codebase-modules.json` o nodi funzionali nella mappa di sistema `system.json`).
2. **Strumento ufficiale prima di tutto (regola d'oro) e zero overfitting.** Confini, workspace, target e dipendenze seguono la semantica dello strumento di build ufficiale dell'ecosistema (`cargo metadata`, `npm query`, Gradle, Maven, MSBuild, CMake, `go list`, `uv`), mai regole ad hoc scritte per far tornare un singolo repository.
3. **Separazione tra fatti strutturali e giudizio funzionale.** Il codice (o chi ispeziona l'albero dei file) raccoglie prima i **fatti certi** (quali manifest esistono, in quali cartelle, con quali linguaggi, dipendenze, script ed entrypoint). Poi il giudizio semantico — umano in una curatela manuale, del modello nel black box `runnable` (v10: il passo in cui un modello classifica le unità sui fatti raccolti) — assegna il ruolo funzionale (`category`, `kind`, `surfaces`, `runnable`, `description`) rispettando vincoli ortogonali verificati meccanicamente.
4. **Identità globale deterministica e non ambigua (`unit_key`).** In un monorepo più unità possono condividere lo stesso `name` in cartelle diverse o la stessa cartella `root` su ecosistemi diversi: ogni riferimento (`module_edges`, comandi, variabili d'ambiente, ingressi) deve usare una chiave univoca.
5. **Zero perdite silenziose (lacune esplicite).** Ogni file inventariato appartiene al modulo più specifico che lo contiene (inclusa la radice `.`, lasciando zero file orfani dove esiste un modulo radice). Se un modulo non si può avviare, non ha test o usa una superficie non ancora eseguita da Daodan, il modulo **si classifica comunque per ciò che è davvero** e l'impossibilità operativa si dichiara come `gap` con la sua causa.
6. **Isolamento assoluto (regola invalicabile).** Né Daodan sull'host né chi redige o verifica manualmente una scheda di riferimento esegue codice, build script, macro o binari del progetto analizzato fuori dal container di Daodan (Kiri, il suo motore di container): l'analisi manuale è sempre lettura statica dei file tracciati al commit fissato.

---

## 2. Cosa È un modulo e cosa NON lo è

### 2.1 I due livelli di modulo in Daodan (da non confondere)

| Livello | Da dove nasce | Concretezza | Dove vive | Quando si usa |
| --- | --- | --- | --- | --- |
| **Unità di build (provenienza `build`)** | Manifest di un build tool o `Dockerfile` autonomo | `nature: "concrete"`; `"virtual"` se l'unità è fatta solo di manifest di workspace (`pnpm-workspace.yaml` senza `package.json` accanto, `.sln`, `go.work`) | `modules.json`, `graph.json["modules"]`, `runnable-box.json`, `.daodan` | **Sempre**: è la spina dorsale fisica e di esecuzione del progetto |
| **Modulo logico / di responsabilità (`declared` / `proposed`)** | Dichiarato a mano in `codebase-modules.json` o proposto in `proposals.json` (più i nodi astratti di `system.json`) | Astratto (`nature: "logical"` → `concrete: false`) | `modules.json` (layer separato), `.daodan`, `system.json` | Quando un monolite o un repo senza build tool ha sottosistemi funzionali privi di manifest propri |

> **Regola chiave:** gli archi strutturali (`declares`, `contains`, `imports`, `calls`) non mescolano mai i due livelli; in `modules.json` il `read_scope` di un modulo logico elenca, con la relazione `owned_by`, le unità di build che possiedono i suoi file: lo calcola Daodan, non si scrive a mano. Dove nessun manifest copre del codice, la pipeline aggiunge in `modules.json` un'unità di provenienza `virtual` (`kind: "source-tree"`, senza manifest); in un riferimento manuale non si scrive.

### 2.2 Condizioni necessarie e sufficienti per un'unità di build

Una cartella/bersaglio entra nell'elenco dei moduli di build (`graph.json["modules"]`) **se e solo se** rispetta **entrambe** le condizioni:

1. **Possiede un manifest di build reale tracciato nel repository** (sempre un file blob esistente, mai `null` e mai il percorso di una directory). Occorre distinguere ciò che la pipeline legge oggi automaticamente da ciò che compare anche nei riferimenti manuali:
   - *Letti oggi da `daodan/core` ([`build_units.py`](../daodan/core/build_units.py) + [`premap/`](../daodan/core/premap/)):*
     - *JS / TS:* `package.json`, `deno.json`, `deno.jsonc`, `project.json` (Nx), `angular.json`, `pnpm-workspace.yaml`, `lerna.json`.
     - *Python:* `pyproject.toml`, `setup.cfg`, `setup.py` (e `requirements*.txt` nella pre-mappa dove nessun manifest primario Python presidia già l'unità).
     - *Rust / Go / Zig:* `Cargo.toml`, `go.mod`, `go.work`, `build.zig.zon` / `build.zig`.
     - *JVM:* `pom.xml`, `build.gradle`, `build.gradle.kts`, `settings.gradle`, `settings.gradle.kts`, `build.sbt`, `build.xml` (Ant), `deps.edn` (Clojure CLI; `project.clj` di Leiningen non ha un lettore).
     - *.NET / C / C++ / Swift:* `*.sln`, `*.slnx`, `*.csproj`, `*.fsproj`, `*.vbproj`, `*.vcxproj`, `*.vcproj`, `CMakeLists.txt`, `meson.build`, `MODULE.bazel` / `WORKSPACE` / `WORKSPACE.bazel` (con `bazel query` sui package `BUILD`), `configure.ac` / `Makefile`, `Package.swift`.
     - *Altri ecosistemi:* `composer.json` (PHP), `Gemfile` / `*.gemspec` (Ruby), `pubspec.yaml` / `melos.yaml` (Dart/Flutter), `mix.exs` (Elixir), `*.cabal` / `stack.yaml` (Haskell), `Project.toml` (Julia), `dune-project` (OCaml), `buf.yaml` (Protobuf), `*.tf` (solo radici Terraform con `module` locali), `plugin.toml` (`schema = "daodan/v1"`).
   - *Validi nei riferimenti manuali (`examples/*/graph.json`), ma non ancora letti automaticamente da `daodan/core`:* `*.xcodeproj/project.pbxproj` (`xcode`/`xcodebuild`), `Podfile` / `*.podspec` (`cocoapods`), `Chart.yaml` (`helm`), `manifest.json` di WebExtension (`chrome-extension`), `hugo.toml` / `config.toml` (`hugo`), `flake.nix` / `default.nix` (`nix`), `wrangler.jsonc` (`wrangler`), `cypress.config.*` (`cypress`), `*.gpr` (`gnat`), `monkey.jungle` (`connect-iq`).
   - **Unica eccezione senza manifest di linguaggio:** un **`Dockerfile` autonomo** che costruisce un servizio o un'immagine del prodotto in una cartella priva di qualsiasi altro manifest di build (es. `src/accounts/accounts-db/Dockerfile` in `bank-of-anthos` o `grafana/Dockerfile` in `teslamate`). In tal caso `manifest` è il percorso esatto del `Dockerfile` e `tool` è `"docker"`.
2. **È codice o configurazione posseduta dal progetto analizzato**, non codice di terzi copiato né materiale fittizio di test.

### 2.3 Cosa non è un modulo (5 esclusioni)

Restano semplici cartelle e file del grafo, ma **non entrano mai** in `modules`:

1. **Cartelle sciolte prive di manifest di build e di `Dockerfile` autonomo:** `scripts/`, `bin/`, `docs/` con solo Markdown, `infra/` o `k8s/` con soli YAML piatti, `assets/`, `migrations/`, `sql/`, o sottocartelle sorgente interne (`src/controllers/`, `internal/db/`). I loro file appartengono al modulo padre che li contiene.
2. **Directory intermedie puramente organizzative:** cartelle come `packages/`, `apps/`, `services/` prive di manifest proprio, o directory intermedie Gradle/Maven che raggruppano sottoprogetti senza avere né `pom.xml`/`build.gradle` proprio né sorgenti.
3. **Codice vendored o dipendenze copiate nell'albero Git:** `vendor/`, `third_party/`, `extern/`, `node_modules/` committati (unica eccezione nel corpus: un crate o pacchetto sotto `vendor/` esplicitamente mantenuto/patchato come membro locale dal manifest radice, es. `vendor/axoasset` in `atuin`).
4. **Fixture di test, sample di input per parser e template di scaffolding:** ad esempio `tests/fixtures/broken-pkg/package.json`, `testdata/sample/go.mod` o `packages/create-my-app/template/package.json`. Anche se sono file `package.json` o `go.mod` validi, **sono dati su cui il programma opera o si testa**, non unità che compongono il repository.
5. **Sottocartelle CMake / Meson / Make prive di artefatto proprio:** un `CMakeLists.txt` secondario che esegue solo `add_subdirectory(...)` o alimenta variabili di sorgenti per il target del genitore senza dichiarare un proprio `add_executable` o `add_library`.

---

## 3. Confini di cartella, fusione dei manifest e calcolo di `unit_key`

### 3.1 Famiglie di ecosistema (`module_taxonomy.ecosystem_family`)

Strumenti diversi dello stesso ecosistema vengono normalizzati nella stessa **famiglia** per evitare duplicazioni nella stessa cartella:

- **`npm`:** `npm`, `pnpm`, `yarn`, `bun`, `lerna`, `nx`, `angular`, `turbo`
- **`python`:** `python`, `pip`, `poetry`, `uv`, `hatch`, `setuptools`, `pdm`, `flit`, `pipenv`
- **`dotnet`:** `dotnet`, `msbuild`
- **`bundler`:** `bundler`, `rubygems`, `gem`
- **`pub`:** `pub`, `melos`, `flutter`
- **`cabal`:** `cabal`, `stack`
- **`xcode`:** `xcode`, `xcodebuild`
- Ogni altro `tool` (`cargo`, `go`, `maven`, `gradle`, `cmake`, `meson`, `composer`, `docker`, `zig`, ecc.) fa famiglia a sé.

### 3.2 Quando più manifest nella stessa cartella (`root`) si fondono o restano separati

| Situazione nella stessa `root` | Regola obbligatoria | Esempio reale dal corpus |
| --- | --- | --- |
| **Stessa famiglia di ecosistema, stesso bersaglio** (manifest primario + manifest secondario/overlay: `package.json` + `angular.json` / `pnpm-workspace.yaml` / `nx.json` / `lerna.json` / `tsconfig.json`; oppure `pyproject.toml` + `requirements.txt` / `setup.cfg`) | **Si fondono in una sola unità**, registrando il manifest primario. Un `Dockerfile` di deploy accanto al `package.json` o `go.mod` dello stesso servizio non crea un'unità `docker`: l'eccezione di §2.2 vale solo dove manca ogni altro manifest. Creare due unità nella stessa `(root, famiglia)` con lo stesso nome o una senza nome viola `duplicate_unit_identities` | `jhipster-sample` (`.`): `package.json` + `angular.json` → 1 unità `jhipster-sample-application` |
| **Famiglie di ecosistema diverse nella stessa cartella** | **Restano unità distinte**, ognuna con il proprio `tool` e `manifest` | `bookstack` (`.`): `composer.json` (`composer`) + `package.json` (`npm`); `yaak`: `Cargo.toml` + `package.json` |
| **Stessa famiglia di ecosistema, bersagli nominati distinti** (manifest multi-target o più file progetto distinti: target Xcode in `.xcodeproj`, più eseguibili/librerie CMake o Meson, più `.csproj` o `.vcxproj` nella stessa cartella) | **Restano unità distinte**, ciascuna con il proprio `name` univoco (mai `null`) | `icecubesapp` (`.`): `IceCubesApp`, `IceCubesNotifications`, ...; `files-winui`: `.vcxproj` + `.Win32.vcxproj` |

### 3.3 Calcolo della chiave univoca `unit_key`

Dato l'elenco completo delle unità di un progetto, `module_taxonomy.unit_key(name, root, tool, all_units=...)` assegna a ciascuna la chiave canonica (`root` è sempre in forma POSIX normalizzata, `"."` per la radice del repo):

1. **Unità con `name` valorizzato:**
   - Se nessun'altra unità ha lo stesso `name` (né è un'unità senza nome la cui `root` coincide con `name`) → **`name`** (es. `@actual-app/cli`, `frontend`).
   - Se un'altra unità in un'altra cartella ha lo stesso `name`, ma `(name, root)` è unico → **`name@root`** (es. `codex-monitor@.` e `codex-monitor@src-tauri`; `clash-verge@.` e `clash-verge@src-tauri`; `simplenote@.` e `simplenote@vip`).
   - Se due unità condividono sia `name` sia `root` (ecosistemi diversi nella stessa cartella) → **`name@root@tool`** (es. `app@.@cargo` e `app@.@npm`).
2. **Unità senza nome (`name: null`):**
   - Se è l'unica unità in quella `root` (e nessun'altra unità ha `name == root`) → **`root`** (es. `.`, `services/db`).
   - Se condivide la `root` con un'altra unità → **`root@tool`** (es. `.@npm` accanto a `bookstackapp/bookstack` in `bookstack`). `tool` è lo strumento scritto nel record dell'unità, non la famiglia: con `tool: "pnpm"` la chiave sarebbe `.@pnpm`.

**Regola per i riferimenti:** in `module_edges` (`from`, `to`), `entry_points` (`module`) e `commands.json` (`unit`, `targets`, `gaps[].unit`, `environment[].units`), usare **sempre `unit_key`** ogni volta che `name` o `root` da soli toccano più di un'unità. *Attenzione:* `externals[].used_by` in `graph.json` **non** contiene `unit_key` di moduli, ma luoghi nei sorgenti (`path`, `path:line` o `path::Symbol`, validati in `real_references.PLACES`).

### 3.4 Appartenenza dei file ai moduli

- Un file appartiene all'unità di build la cui `root` lo contiene al **percorso più specifico** (un sottomodulo in `packages/cli` sottrae tutti i file sotto `packages/cli/` al modulo radice `.`).
- Tutti i file sotto `.` che non ricadono nella `root` di nessun sottomodulo appartengono al modulo con `root == "."`, dove esiste (garantendo `unassigned.count == 0` nella vista dell'App).
- Se nella stessa `root` convivono due ecosistemi (es. PHP + npm alla radice `.`), ogni file alla radice ha un solo arco `member`: un manifest va alla propria unità, gli altri file all'unità di prodotto (`module`) prima che a quella `support` (`tests/references/project_files.py`).

---

## 4. Criteri per capire di che tipo di modulo si tratta (`category` e `kind`)

La classificazione funzionale usa **quattro assi ortogonali** (`category`, `kind`, `surfaces`, `runnable`) definiti in [`daodan/core/module_taxonomy.py`](../daodan/core/module_taxonomy.py). Nessun campo può contraddire gli altri.

### 4.1 Albero decisionale rapido (in 4 domande)

```mermaid
flowchart TD
  U["Unità di build con manifest reale"] --> Q1{"1. Entra nel prodotto, gira in produzione o è importata dal prodotto?"}
  Q1 -- "NO (orchestra, testa, documenta, fa lint/CI, compila soli asset di un backend o è demo accessoria)" --> SUP["category = 'support' · surfaces = [] · runnable = false"]
  SUP --> QSUP{"Quale ruolo di supporto?"}
  QSUP --> SK["workspace · config · tooling · test · benchmark · example · docs"]

  Q1 -- "SÌ" --> MOD["category = 'module'"]
  MOD --> Q2{"2. Si avvia come processo autonomo del prodotto?"}
  Q2 -- "NO (codice passivo)" --> PASS["runnable = false · surfaces = []"]
  PASS --> QPASS{"Importato da codice o caricato da un host?"}
  QPASS -- "Importato / SDK" --> LIB["kind = 'library'"]
  QPASS -- "Estensione browser / IDE / Tauri / host" --> PLG["kind = 'plugin'"]

  Q2 -- "SÌ (runnable = true)" --> Q3{"3. Espone UI interattiva (Web, Desktop, Mobile, Webview o TUI full-screen)?"}
  Q3 -- "SÌ" --> APP["kind = 'app' · surfaces = [1 o più superfici]"]
  Q3 -- "NO (surfaces = [])" --> Q4{"4. Come opera a runtime?"}
  Q4 -- "Ascolta su rete / API / RPC / IPC / stdio server / DB" --> SRV["kind = 'service'"]
  Q4 -- "Gira in background su code / cron / job" --> WRK["kind = 'worker'"]
  Q4 -- "Comando terminale con argomenti / batch per l'utente" --> CLI["kind = 'cli'"]
```

### 4.2 Criteri dettagliati per `category: "module"` (6 `kind`)

| `kind` | `runnable` | `surfaces` | Segnali positivi (quando sceglierlo) | Falsi amici (quando NON sceglierlo) |
| --- | :---: | --- | --- | --- |
| **`app`** | `true` | **≥ 1 voce** | Processo con UI per una persona: frontend SPA/SSR (React, Next.js, Vue, Angular, SvelteKit), monolite web che renderizza pagine HTML (Django, Rails, Laravel, Spring MVC), app Electron/Tauri/Wails, GUI desktop nativa (GTK, Qt, WPF, WinUI, SwiftUI), app mobile (Android, iOS, Flutter, React Native), oppure **TUI interattiva a schermo intero** (`ratatui`, `textual`, `bubbletea`, `ncurses`, es. `btop`, `yazi`, `superfile`, `atuin` → `surfaces: ["tui"]`). | Un server API puro che espone solo JSON/OpenAPI/Swagger UI di debug (`service`); una CLI tradizionale riga-per-riga senza interfaccia TUI come `ripgrep` o `clap` (`cli`, mai `app`/`tui`); un sito Docusaurus/VitePress di documentazione (`support`/`docs`). |
| **`service`** | `true` | `[]` | Processo headless che resta attivo per rispondere a richieste: backend REST/GraphQL, microservizio gRPC, gateway/proxy, **language server LSP su stdio/socket** (es. `zls`), daemon IPC locale (es. `lapce-proxy`), immagine DB o servizio infrastrutturale custom del prodotto (`accounts-db` in `bank-of-anthos`). *Sostituisce anche il vecchio tipo abolito `engine` quando risponde a richieste/IPC.* | Un job che svuota soltanto una coda o gira a orario senza esporre endpoint/protocolli (`worker`); una libreria client API (`library`). |
| **`worker`** | `true` | `[]` | Unità di build **distinta** il cui processo gira in background: consumer Celery/BullMQ/Sidekiq/Kafka con manifest o Dockerfile proprio, cron runner autonomo, sincronizzatore o daemon ausiliario senza API pubblica né UI. | Un worker avviato come comando secondario dello **stesso** manifest Python/Node di un'app web (es. `manage.py sendalerts` in `healthchecks` o i task Huey dentro il modulo Python `linkding`: non generano un modulo `worker` aggiuntivo). |
| **`cli`** | `true` | `[]` | Strumento a riga di comando pensato per essere invocato dall'utente finale con argomenti/flag/pipe (`ripgrep`, `fd`, `@actual-app/cli`, `czkawka_cli`), **incluso** un pacchetto Python/JS/Rust che è importabile come libreria ma dichiara ed espone ufficialmente una CLI utente del prodotto (`[project.scripts]` / `"bin"` documentato per l'utente, es. `pysemver` in `python-semver`). | Un programma da terminale che apre una TUI interattiva Ratatui/Textual come `atuin` (`app` con `surfaces: ["tui"]`); `manage.py` di Django o un entrypoint `mealie` senza argomenti che lancia solo uvicorn/gunicorn (`app` o `service`, non `cli`); uno script interno di codegen o migrazione DB dentro una libreria (`library`). |
| **`library`** | `false` | `[]` | Codice passivo importato/linkato da altri moduli del repository (`@actual-app/components`, `@actual-app/api`, `linkding-frontend`, crate comuni `*-core`) oppure libreria/SDK pubblicata su un registro (`javapoet`, `clsx`, `chalk`, `sqlmodel`, `axum`, `ratatui-lib`). | Un pacchetto che dichiara ed espone una CLI del prodotto per l'utente finale (`cli`, anche se resta importabile); script interni di build, migrazione o manutenzione non bastano. |
| **`plugin`** | `false` | `[]` | Estensione del prodotto caricata dentro un programma host: WebExtension per browser (`manifest.json`), estensione VS Code/JetBrains, plugin Tauri, service worker di plugin caricato dal client (`plugins-service` in `actual`), estensione Safari/QuickLook. Non si avvia da sola (`runnable: false`), ma entra nel prodotto distribuito. | Un plugin ESLint, Babel, Vite o Gradle scritto nel monorepo **solo** per compilare o lintare il repository stesso va in `support`/`tooling` (regola di confine 8 in [`04-find-modules.md`](architecture/steps/04-find-modules.md)). *Scostamento aperto nel corpus: in `examples/actual/graph.json` `eslint-plugin-actual` e `@actual-app/vite-plugin-peggy` sono ancora `module`/`plugin`.* |

### 4.3 Criteri dettagliati per `category: "support"` (7 `kind`, sempre `runnable: false` e `surfaces: []`)

| `kind` | Quando sceglierlo | Regola critica |
| --- | --- | --- |
| **`workspace`** | Radice o aggregatore multi-modulo (`package.json` con `"workspaces"`, `Cargo.toml` virtuale con solo `[workspace]`, `pnpm-workspace.yaml`, `go.work`, `*.sln`/`*.slnx`, root `settings.gradle` senza sorgenti) privo di codice di prodotto proprio. | **Non può mai avere comandi `starts` propri:** gli script radice come `npm run dev` o `yarn start:browser` che avviano i sottomoduli si registrano con `whole_system: true` (`unit: null`) oppure con `targets: ["<unit_key>", ...]`. Se invece la radice contiene codice di prodotto proprio, **non** è `workspace`: si classifica per ciò che fa (`app`, `service`, `cli`, `library`). |
| **`config`** | Unità con manifest dedicata solo a configurazione, deploy o packaging dichiarativo (chart Helm `charts/Chart.yaml` in `apache-answer`, moduli Terraform infrastrutturali, `com.biffweb/defaults` in `biff`, `misc/add_icon_exe` in `czkawka`). | Se contiene codice eseguibile di sviluppo/CI (script JS/Python che generano file o controllano release), usare `tooling`, non `config`; se è un server wrapper che serve l'app compilata in produzione (es. `simplenote@vip`, server Express per WordPress VIP), è `module`/`app` `["web"]`. |
| **`tooling`** | Strumenti interni di manutenzione del repository (`@actual-app/ci-actions`, generatori di codice/icone interni, linter custom) **oppure** un `package.json` di sola pipeline asset (Vite/Webpack/Laravel Mix che compila CSS/JS statici serviti direttamente da un backend PHP/Ruby/Python nella stessa cartella, come `.@npm` in `bookstack`). | Se il `package.json` frontend è una vera SPA autonoma con proprio router client e dev server separato dal backend API, è `module`/`app` (`surfaces: ["web"]`), non `tooling`. Se ha sorgenti propri (componenti, script) che le pagine del prodotto caricano, è `module`/`library`, come `linkding-frontend`. |
| **`test`** | Suite di test automatici (E2E Playwright/Cypress, test di integrazione o conformance) isolata in un proprio manifest di build. | I test dentro `tests/` o `src/**/*.test.ts` privi di manifest proprio **non** sono un modulo `test`: fanno parte del modulo che li contiene. |
| **`benchmark`** | Suite di benchmark o stress/load test con proprio manifest (`benches/Cargo.toml`, modulo JMH Gradle/Maven, k6/Locust package). | Come per `test`, una semplice cartella `benchmarks/` senza manifest non è un modulo. |
| **`example`** | App dimostrativa, sample o tutorial con proprio manifest posta accanto a una libreria o a un prodotto (`examples/*/Cargo.toml` in `axum` o `ratatui-lib`). | Vale **solo** per esempi accessori dentro un altro progetto. Se l'intero repository analizzato **è** un'applicazione dimostrativa/reference architecture (`bank-of-anthos`, `spring-petclinic`, `sveltekit-realworld`, `bakerydemo`), i suoi moduli sono **`module`** (`app`, `service`, ecc.), mai `support`/`example`! |
| **`docs`** | Sito o pacchetto di documentazione con proprio manifest (Docusaurus, VitePress, Nextra, Starlight, MkDocs con `pyproject.toml`, `hugo.toml`), **anche se possiede script `dev`/`start`/`serve`**. | Un server locale di anteprima della documentazione non è un flusso del prodotto (`runnable: false`, `surfaces: []`). Eccezione unica: un portale web che espone direttamente API o flussi operativi del prodotto stesso è `module`/`app` `["web"]`. |

### 4.4 Casi di confine risolti sul corpus reale (riferimento rapido)

| Caso reale / pattern | Classificazione corretta | Perché |
| --- | --- | --- |
| `@chakra-ui/www` (sito docs + playground del design system con `next dev`) | `support` / `docs`, `surfaces: []`, `runnable: false` | Documenta la libreria UI; il dev server serve solo la documentazione, non un prodotto SaaS. |
| `python-semver` (libreria Python che espone lo script `pysemver`) | `module` / `cli`, `surfaces: []`, `runnable: true` | La CLI `pysemver` è esposta e documentata per l'utente finale, non è uno script interno di manutenzione. |
| `@blueprintjs/core` o `sqlmodel` (libreria con script interni di build/migrazione) | `module` / `library`, `surfaces: []`, `runnable: false` | Non espone una CLI del prodotto per l'utente finale: gli script di build o migrazione sono interni. |
| `bookstack` (`.` ha `composer.json` con `"name": "bookstackapp/bookstack"` + `package.json` senza nome che compila CSS/JS del tema) | `bookstackapp/bookstack` → `module`/`app` `["web"]`; `.@npm` → `support`/`tooling` `[]` | Il browser parla con Laravel (PHP, la cui chiave è il `name` unico del `composer.json`); il `package.json` anonimo nella stessa radice prende `.@npm` ed è solo pipeline di bundling asset. |
| `linkding` (`.` ha `pyproject.toml` Django + `package.json` `linkding-frontend` con web component Lit + `docs/package.json` Astro) | `linkding` → `module`/`app` `["web"]`; `linkding-frontend` → `module`/`library` `[]`; `linkding-docs` → `support`/`docs` `[]` | Tre manifest distinti producono 3 unità: `linkding-frontend` esporta componenti client caricati da Django (`library`), mentre i task Huey interni a Django non creano un quarto modulo `worker`. |
| `healthchecks` e `tududi` (intero repo con un solo manifest alla radice `.` e task secondari nello stesso pacchetto) | Un solo modulo `module` / `app` `["web"]`, `runnable: true` | C'è un solo manifest in tutto il repo: i comandi secondari (`manage.py sendalerts`, server MCP interno) non creano altri moduli né rendono `manage.py` una `cli`. |
| `mealie` (3 unità: `.` backend FastAPI `uv`, `frontend` Nuxt `pnpm`, `tests/e2e` `pnpm`) | `.` → `module`/`service`; `frontend` → `module`/`app` `["web"]`; `e2e` → `support`/`test` | Lo script `mealie` nel backend accende solo il server HTTP senza argomenti utente: il backend resta `service`, non `cli`. |
| `biff` (19 unità `clojure-deps`: radice `.`, `deps`, 14 librerie `libs/*`, `libs/defaults`, `libs/run/demo`, `e2e-app`) | `.` → `support`/`workspace`; le 14 librerie `com.biffweb/*` → `module`/`library`; `deps` e `com.biffweb/defaults` → `support`/`config`; `libs/run/demo` → `support`/`example`; `e2e-app` → `support`/`test` | La radice `.` orchestra solo i sottoprogetti Clojure (`workspace`), le librerie sono passive e la demo vive nella propria unità `example`. |
| `atuin` (`crates/atuin`: binario da terminale con ricerca interattiva Ratatui + sottocomandi CLI/sync) | `module` / `app`, `surfaces: ["tui"]`, `runnable: true` | Poiché offre un'interfaccia TUI interattiva a schermo intero (Ratatui), è `app` `["tui"]` e non `cli` pura. |
| `plugins-service` in `actual` (service worker compilato con Vite e caricato dal web client per servire i plugin) | `module` / `plugin`, `surfaces: []`, `runnable: false` | Viene caricato dal client web a runtime come host-loaded worker (`plugin`), ma non si avvia come processo standalone (`vite build --watch` è solo build). |
| `bsky.app` (`bluesky-social-app`) e `mobile-client` (`actual`) | `bsky.app`: `module`/`app` `["android", "ios", "web"]`; `mobile-client`: `module`/`app` `["android", "ios"]` | Ogni modulo multipiattaforma elenca tutte le superfici target che serve. |
| `simplenote-electron` (`.` app Electron `name: "simplenote"`, `vip/` server Express `name: "simplenote"`, `.` Gemfile Fastlane) | `simplenote@.` → `module`/`app` `["webview"]`; `simplenote@vip` → `module`/`app` `["web"]`; `.@bundler` → `support`/`tooling` | Stesso `name` su due cartelle disambiguato con `name@root`, ciascuno con la propria superficie (`webview` vs `web`). |
| `lapce-proxy` (daemon headless RPC/LSP dell'editor Lapce) e `zls` (language server Zig su stdio) | `module` / `service`, `surfaces: []`, `runnable: true` | Processi server headless che rispondono a un protocollo continuo (RPC/LSP), non comandi CLI one-shot né `engine`. |

---

## 5. Le proprietà di un modulo

Di seguito trovi le proprietà di un modulo che Daodan e i controlli leggono (un riferimento può portare altri campi descrittivi liberi, come `build`, `lint` o `note`), con tipo, significato, regole di compilazione manuale e corrispondenza tra i file (`graph.json`, `modules.json`, `runnable-box.json`, involucro `daodan/visual@1` / database `.daodan`).

### 5.1 Identità, posizione e file

| Proprietà | Tipo | Dove sta | Definizione e regole |
| --- | --- | --- | --- |
| **`name`** | `string \| null` | Ovunque | Nome dichiarato dal manifest (`"name"` in `package.json`/`Cargo.toml`/`pyproject.toml`, `artifactId` in Maven, `module` in `go.mod`, nome progetto in `.csproj`/CMake). `null` solo se il manifest non dichiara alcun nome (es. un `Dockerfile` autonomo o un `requirements.txt`): non inventare nomi fittizi quando il manifest è anonimo, salvo nei target multipli dove il nome del target è obbligatorio. |
| **`unit_key` / `id`** | `string` | Calcolato (`unit_key`), `modules.json["id"]` | Identificativo univoco nel progetto (§3.3). Nel database `.daodan` diventa `ref = "module:<unit_key>"`; nell'involucro `visual.py` usa il prefisso della provenienza (`build:<id>`, `virtual:<id>`, `component:<id>`, `feature:<id>`, `external:<id>`). |
| **`named`** | `bool` | `modules.json` | `true` se il nome proviene da un campo esplicito del manifest; `false` se la pipeline ripiega sul nome della cartella. Vale solo in `modules.json`: in un riferimento `graph.json` il `name` di un manifest anonimo resta `null`. |
| **`aliases`** | `list[string]` | `modules.json` | Nomi alternativi risolubili per le dipendenze interne (es. `groupId:artifactId` in Maven o nomi secondari di manifest fusi nella stessa cartella). |
| **`root`** | `string` | `graph.json`, `premap.json`, `runnable-box.json` | Cartella radice dell'unità relativa al repository, in formato POSIX senza `/` iniziale o finale; `"."` per la radice del repository. Deve esistere come directory nell'albero Git al commit analizzato. |
| **`manifest`** (`manifests` in `modules.json`) | `string` (`list[string]`) | Ovunque | Percorso POSIX relativo del file manifest primario (obbligatorio, **mai `null`**, deve essere un file blob reale in Git, mai una directory). In `modules.json` `manifests` elenca tutti i manifest fusi nell'unità. |
| **`lockfile`** | `string \| null` | `graph.json` | Percorso POSIX relativo del lockfile che governa la risoluzione delle dipendenze dell'unità (`yarn.lock`, `pnpm-lock.yaml`, `package-lock.json`, `Cargo.lock`, `uv.lock`, `poetry.lock`, `go.sum`, `composer.lock`, `Gemfile.lock`, `packages.lock.json`), anche quando risiede nella cartella workspace padre; `null` se assente. |
| **`registered_by`** | `list[string]` | `modules.json` | Percorsi dei manifest workspace padre che elencano questa unità tra i propri membri. |
| **`files` / `paths` / `excluded`** | `list[string]` | `modules.json` | File inventariati posseduti dal modulo (esclusi quelli dei sottomoduli annidati), percorsi di lettura e sotto-percorsi esclusi. |

### 5.2 Stack tecnologico, linguaggi e dipendenze

| Proprietà | Tipo | Dove sta | Definizione e regole |
| --- | --- | --- | --- |
| **`tool`** (`ecosystems` in `modules.json`) | `string` (`list[string]`) | `graph.json`, `premap.json` | Strumento di build/gestore effettivo dell'unità (`npm`, `pnpm`, `yarn`, `bun`, `cargo`, `go`, `uv`, `poetry`, `pip`, `python`, `maven`, `gradle`, `sbt`, `dotnet`, `msbuild`, `cmake`, `meson`, `bazel`, `make`, `composer`, `bundler`, `pub`, `flutter`, `mix`, `swiftpm`, `xcode`, `zig`, `docker`, ecc.). Scegliere il gestore reale provato dal lockfile/`packageManager` (es. `"pnpm"` se c'è `pnpm-lock.yaml`, non `"npm"` generico). |
| **`languages`** | `list[string]` in `graph.json`; `dict[lang, count]` in `modules.json` | Ovunque | Linguaggi dei file posseduti dal modulo (esclusi i sottomoduli annidati). Nei prompt di `runnable` vengono passati i primi 3 per numero di file. |
| **`toolchains`** | `list[{tool, version, declared_in}]` | `graph.json`, `modules.json`, `visual` | Versioni esatte o vincoli di runtime/SDK/build tool richiesti dal modulo (`node`, `python`, `java`, `kotlin`, `go`, `rust`, `dotnet`, `yarn`, `pnpm`, `gradle`, ecc.), inclusi quelli **ereditati** da file nella radice del workspace (`.nvmrc`, `.node-version`, `.python-version`, `rust-toolchain.toml`, `global.json`, `gradle-wrapper.properties`). `declared_in` cita il file reale che dichiara il vincolo. |
| **`technologies`** | `list[string]` | `graph.json`, `technologies.json`, `visual` | Identificativi delle tecnologie usate dal modulo (framework, librerie rilevanti e tool). **Regola sugli alias (`TECH_ALIASES`):** usare sempre l'`id` canonico di [`daodan/data/service-registry.json`](../daodan/data/service-registry.json) — in particolare `github.actions` (mai `github-actions`), `tailwind` (mai `tailwindcss`), `junit` (mai `junit4` o `junit5`). Nel grafo visuale solo le voci con `category` `"framework"` o `"tool"` diventano nodi sotto `group:technologies`; le `"library"` restano tessere dello stack del modulo. |
| **`dependencies` / `versions` / `path_dependencies` / `external`** | liste / dict | `modules.json` | Dipendenze dichiarate nel manifest, vincoli di versione letterali, dipendenze locali per percorso (`file:`, `link:`, `path = "..."`, `replace => ./local`) e pacchetti che non corrispondono a nessuna unità interna del repo (`external`). |

### 5.3 Classificazione funzionale e descrizione

| Proprietà | Nome in `visual` / `.daodan` | Tipo | Regola sintetica |
| --- | --- | --- | --- |
| **`category`** | `module_category` | `"module" \| "support"` | Obbligatoria nei riferimenti (`null` ammesso solo nell'output grezzo di `runnable` quando i dati statici sono indecidibili). |
| **`kind`** | `module_kind` | Uno dei 13 valori di `ALL_KINDS` | 6 valori per `module` (`app`, `service`, `worker`, `cli`, `library`, `plugin`), 7 per `support` (`workspace`, `config`, `tooling`, `test`, `benchmark`, `example`, `docs`). *Attenzione:* in `modules.json` il campo `kind` indica invece il formato tecnico del manifest (`npm-package`, `cargo-crate`, `maven-module`, ecc.), perciò nelle viste il ruolo funzionale si chiama `module_kind`. |
| **`surfaces`** | `surfaces` | `list[string]` | Lista senza duplicati da `SURFACES`; **≥ 1 elemento se e solo se `category == "module"` e `kind == "app"`**, altrimenti `[]`. |
| **`runnable`** | `runnable` | `bool` | **`true` se e solo se `category == "module"` e `kind in {"app", "service", "worker", "cli"}`**; `false` in tutti gli altri casi. |
| **`description`** (`responsibility` nei moduli logici) | `description` | `string` (1 frase chiara) | Obbligatoria in ogni riferimento manuale (`strict_shape` rifiuta descrizioni vuote): spiega in una frase **che cosa fa concretamente quel modulo** nel sistema, basandosi sui fatti del codice e del manifest, senza frasi vaghe («Modulo principale del progetto»). |

### 5.4 Guida completa alla proprietà `surfaces`

L'elenco chiuso `SURFACES` (definito in [`daodan/core/registry_build.py`](../daodan/core/registry_build.py) e riesportato da `module_taxonomy.py`) contiene **7 valori esatti**:

| Valore `surface` | Cosa identifica | Tecnologie / segni tipici | Stato di esecuzione in Daodan (`run_and_observe`) |
| --- | --- | --- | --- |
| **`web`** | Interfaccia servita o aperta in un browser HTTP/HTTPS (SPA, SSR, MPA server-rendered, PWA, target web di Flutter/Expo) | React, Next.js, Vue, Nuxt, Angular, SvelteKit, Astro, Blade/Jinja/ERB/Thymeleaf, HTML+JS, Streamlit, Gradio, Reflex | **Attiva** nel container (Chromium headless + Playwright) |
| **`webview`** | Finestra desktop il cui contenuto UI è renderizzato in una webview integrata con bridge nativo | Electron, Tauri, Wails, PyWebView, Neutralino, Capacitor desktop | **Attiva** nel container su `Xvfb` per Electron (CDP) e Tauri (WebKitGTK Inspector); Wails ancora lacuna |
| **`desktop`** | Finestra GUI desktop nativa non webview e non solo-Windows: multipiattaforma, Linux/X11/Wayland o macOS | GTK, Qt / PyQt / PySide, Tkinter / CustomTkinter, wxWidgets, JavaFX / Swing, Avalonia, Slint, Iced, egui, Fyne, Flutter desktop | **Differita** (`ui_execution_deferred:desktop`) |
| **`tui`** | Interfaccia testuale **interattiva a schermo intero** o a pannelli nel terminale (gestione cursore/event loop/tasti) | Ratatui, Cursive, Bubble Tea, Lipgloss/Huh TUI, Textual, Urwid, Blessed/Ink interattivo, ncurses/notcurses | **Differita** (`ui_execution_deferred:tui`) |
| **`android`** | Applicazione mobile nativa o cross-platform con target Android (`com.android.application`, cartella `android/`, Tauri/Capacitor/Expo/Flutter Android) | Android SDK / Jetpack Compose, Kotlin Multiplatform Android, React Native, Expo, Flutter, .NET MAUI Android | **Differita** (`ui_execution_deferred:android`) |
| **`ios`** | Applicazione mobile con target iOS/iPadOS (`.xcodeproj` iOS, `ios/`, `tauri.ios.conf.*`, `gen/apple`, Expo/Flutter/RN iOS) | UIKit, SwiftUI iOS, React Native, Expo, Flutter, Kotlin Multiplatform iOS | **Differita / fuori perimetro Linux** (`ui_execution_deferred:ios`) |
| **`windows`** | Applicazione GUI nativa specifica per API Windows | WinUI 3 (`Windows App SDK`), WPF, WinForms, UWP, Win32 GUI C++ | **Differita** (`ui_execution_deferred:windows`) |

**Cinque regole su `surfaces`:**
1. **`cli` vs `tui`:** un comando che legge argomenti/stdin, stampa output o tabelle ANSI/barre di avanzamento (`rich`, `tqdm`, `clap`, `commander`, `typer`) e termina **è `kind: "cli"` con `surfaces: []`**. È `kind: "app"` con `surfaces: ["tui"]` solo se prende il controllo interattivo del terminale (loop di eventi, navigazione da tastiera/mouse su schermate, come `btop`, `yazi`, `elia`, `posting`).
2. **Multipiattaforma senza tagli arbitrari:** se un singolo modulo dichiara più target UI reali (es. un'app Flutter o Expo con target `android`, `ios` e `web`, o un client che gira sia nel browser sia in Electron), `surfaces` deve elencarli **tutti** (es. `["android", "ios", "web"]`), senza duplicati.
3. **Indipendenza dai limiti attuali del runner di Daodan:** anche se `ios` o `windows` non girano in un container Linux, nella definizione del modulo **vanno sempre dichiarati**! Nascondere `ios` o `tui` per evitare una superficie differita falsifica la mappa e la ground truth.
4. **Deduzione oltre il catalogo statico:** se un modulo è chiaramente un'app GUI/web (dal manifest, dagli script, dai sorgenti XAML/HTML/SwiftUI o dalla descrizione) ma usa API di sistema o librerie non presenti in `service-registry.json`, `surfaces` **deve comunque essere valorizzato** (non può mai restare `[]` su un `module/app`).
5. **App macOS nativa pura (`AppKit` / `SwiftUI` macOS):** fuori da `windows`/`ios`/`android`, un'app desktop nativa macOS usa `surfaces: ["desktop"]` (mentre se lo stesso target Xcode compila sia iOS sia macOS dichiara `["desktop", "ios"]`).

### 5.5 Comandi del modulo (`start`, `test` e coerenza con `commands.json`)

- In `graph.json`, ogni modulo porta due campi sintetici:
  - **`start`:** `{"command": "<stringa>", "declared_in": "<file>", "port": <int opzionale>}` se il modulo dichiara un avvio diretto, altrimenti `null`.
  - **`test`:** `{"command": "<stringa>", "declared_in": "<file>"}` se dichiara una suite di test propria, altrimenti `null`.
- In `commands.json` (`daodan/real-commands-expected/v1`), la coerenza tra la tassonomia del modulo e i comandi (`tests`, `starts`, `builds`, `prepares`, `debug`) è verificata meccanicamente da `strict_commands_shape`:
  1. **Modulo di prodotto avviabile (`category: "module", runnable: true`):** deve essere coperto sia da almeno un comando **`starts`** sia da almeno un comando **`tests`** (come suo `unit` o elencato in `targets`), **oppure** avere un `gap` di quel modulo per il tipo che manca: contano solo le classi di `commands.LABELLED_GAPS`, ognuna per il suo tipo di comando (`not_started` e `no_start_outside_containers` per `starts`; `no_tests`, `no_unit_tests` e `no_ui_tests` per `tests`).
  2. **Modulo di prodotto non avviabile (`category: "module", runnable: false`, cioè `library` e `plugin`):** non si avvia da solo, ma deve avere almeno un comando tra **`builds`**, **`tests`** o **`starts`**, oppure un `gap` di qualsiasi classe con quel modulo come `unit`.
  3. **Unità di supporto (`category: "support"`):** non ha alcun obbligo di comandi (`0` comandi è lo stato normale; eventuali comandi dichiarati si conservano). Un modulo con `kind: "workspace"` **non può mai** essere `unit` di un comando `starts`: i comandi radice che alzano più servizi usano `whole_system: true, unit: null` oppure `targets: ["<unit_key_1>", "<unit_key_2>"]`.
  4. **Citazioni verificabili:** un comando `dichiarato` (`source` in `{"ci", "project", "convention"}`) deve citare `declared_in` (`path:line` non vuota) e `has` (sottostringa reale presente entro ±3 righe); un comando `proposto` (`source: "proposal"`, `grade: "proposto"`) non ha `declared_in`, ma cita `rests_on` (lista di luoghi reali) e `why`.

**Forma di `commands.json`.** Il file ha esattamente otto campi: `schema` (`daodan/real-commands-expected/v1`), `case`, `commit`, `made` (la data di scrittura), `commands`, `environment`, `logins` e `gaps`; una lista senza voci è `[]`. I campi sotto sono quelli che `strict_commands_shape` controlla; una voce può portarne altri descrittivi (`before`, `port`, `note`, ...). Un esempio intero è in §8.2.

| Campo di un comando (`commands[]`) | Regola |
| --- | --- |
| `kind` | `tests`, `starts`, `builds`, `prepares` o `debug`. |
| `unit` | Il modulo del comando, con il suo `unit_key`; `null` solo con `whole_system: true`. |
| `targets` | Facoltativo: i moduli su cui il comando agisce. Contano come `unit` per le regole 1 e 2. |
| `root`, `argv` | La cartella da cui si lancia e le parole del comando, una per elemento, senza operatori di shell. `argv` è vuoto solo accanto a un `launcher`. |
| `source`, `grade` | `ci` (lo scrive un workflow di CI) o `project` (lo scrive un altro file del progetto), oppure `convention` (il comando proprio dello strumento, come `cargo test` dove c'è un `Cargo.toml`): tutti con `grade: "dichiarato"`. `proposal` va con `grade: "proposto"`. |
| `declared_in`, `has`, oppure `rests_on`, `why` | Le citazioni della regola 4. Per `convention`, `declared_in` è la riga del manifest che rende valido il comando. |
| `runner`, `scope` | `runner` è obbligatorio per `tests` (lo strumento di test); `scope`, facoltativo, è `unit`, `integration` o `ui`. |
| `surface`, `interface` | Facoltativi: una delle 7 superfici (§5.4) e il nome di un nodo di `system.json`. |
| `needs.env[].name` | Ogni variabile che il comando chiede compare in `environment`. |
| `what`, `in_daodan` | Una frase su che cosa fa il comando; `in_daodan` è sempre `"not measured"` (un riferimento non è un'esecuzione di Daodan). |

- **Lacuna (`gaps[]`):** `class`, `what` e `why` sono obbligatori; `unit`, quando c'è, è un modulo. Le classi sono quindici:
  - sui comandi: `no_tests`, `no_unit_tests`, `no_ui_tests`, `not_started`, `no_start_outside_containers`, `no_debug`, `other_kind` (script che non sono di nessuno dei cinque `kind`, come lint o release), `port_not_declared`;
  - su ambiente e accesso: `environment_file`, `secret_in_source`, `no_login`, `no_test_account`, `external_account_required`;
  - sul perimetro: `outside_repository` (serve qualcosa che sta fuori dal repository), `not_established` (la lettura non ha potuto stabilirlo).
- **Variabile (`environment[]`):** una voce per `name`, con `secret` e `required` (booleani), `read_in` (dove il codice la legge), `default_in` (un luogo o `null`), `units` (i moduli che la usano) e `what`. `used_for` sta tra `tests`, `starts`, `builds`, `prepares`, `debug` e `release`. Ogni voce di `set_in` ha `where` (`ci`, `compose`, `dockerfile`, `deployment`, `template`, `env file`, `script`, `docs`) e `how` (`literal`, `secret`, `variable`, `reference`, `empty`). Di un segreto si scrivono il nome e la riga, mai il valore.
- **Accesso (`logins[]`):** `method` (`form`, `external provider`, `token`, `basic`, `api key`, `certificate`), `at` e `has` (la riga dell'accesso e il suo testo), `what`, e `account` con `from` (`seed`, `fixture`, `registration`, `external`, `none`) ed `env` (variabili elencate in `environment`). `unit` è un modulo, oppure `null` con `external` uguale al nome di un nodo di `system.json`; `interface` è `null` o il nome di un nodo.

### 5.6 Proprietà nel grafo della mappa, nel `.daodan` e nei moduli logici (`codebase-modules.json`)

- **Nel modello unificato dei nodi ([`node_model.py`](../daodan/core/node_model.py) e SQLite `.daodan`):**
  - `species`: `"modulo"`; `"funzionalità"` per un record `feature` di `codebase-modules.json`.
  - `natures` (derivata, mai scritta a mano): `["codice"]` (per `"funzionalità"` è `["logico"]`).
  - `abstraction` / `concrete`: `"concreto"` (`true`) per tutte le build unit; `"astratto"` (`false`) per i moduli logici (`nature: "logical"`).
  - `position`: `"interno"` (codice nel repo), `"esterno"` (sistema esterno) o `"non visto"` (parte del sistema in un altro repository non presente nello snapshot).
  - `provenance` e `status`: `build` → `confirmed`; `declared` → `confirmed` se tutti i membri e le prove risolvono, altrimenti `incomplete`; `proposed` → `inferred` (mai promosso automaticamente a `confirmed`); bozze di riferimento non ancora confermate dal proprietario → nodo `dedotto` e archi `dichiarato`.
- **Schema per dichiarare moduli logici manuali in `codebase-modules.json` ([`module_records.py`](../daodan/core/module_records.py)):**
  - Formato alla radice del progetto: `{"schema": "daodan/declared-modules/v1", "modules": [...]}` (max 500 moduli).
  - Campi chiusi di ogni record:
    - `name` (`string`, 1–100 caratteri, slug distinti);
    - `kind`: `"component"` (parte con confine proprio, disegnata come nodo nella mappa) oppure `"feature"` (funzionalità trasversale su più componenti, evidenziata sulla mappa);
    - `location`: `"internal"` (default) o `"external"` (ammesso solo su `"component"`, mai su `"feature"`);
    - `responsibility` (`string`, ≤ 1.000 caratteri);
    - `members`: per `"internal"`, da 1 a 500 percorsi/simboli (`"dir/file.py"`, `"dir"`, `"dir/file.py::Simbolo"`); per `"external"`, obbligatoriamente `[]`;
    - `evidence`: lista di riferimenti `"path"`, `"path:line"` o `"path#heading"`: senza, il modulo resta `incomplete` (lacuna `evidence_missing`); per un modulo `external` sono i file interni che lo chiamano.

### 5.7 Archi tra moduli (`MODULE_EDGE_KINDS`) e confine Tecnologie vs Esterni

In `graph.json["module_edges"]` ogni arco `{"from": "<unit_key>", "to": "<unit_key>", "kind": "<valore>", "declared_in"?: "<place>"}` deve avere `from != to` (zero self-loop), riferimenti non ambigui e `kind` scelto esclusivamente tra i **18 valori chiusi** di `module_taxonomy.MODULE_EDGE_KINDS`:

| Gruppo | Valori `kind` ammessi | Quando usarli |
| --- | --- | --- |
| **Build e struttura** | `dependency`, `dev-dependency`, `build-dependency`, `workspace-member`, `project-reference` | Dipendenza runtime nel manifest (`dependencies`), dipendenza solo di sviluppo/test (`devDependencies`), dipendenza di compilazione/build script (`build-dependencies`), appartenenza di un pacchetto alla radice `workspace`, riferimento MSBuild/TS (`ProjectReference`, `tsconfig` `references`). |
| **Comunicazione runtime** | `http`, `rpc`, `ipc`, `message` | Chiamate HTTP/REST/GraphQL/WebSocket tra moduli, chiamate gRPC/tRPC/JSON-RPC, ponte IPC locale (es. frontend JS ↔ core Rust Tauri `invoke` o renderer ↔ main Electron, FFI in-process), scambio asincrono su broker/code/event bus. |
| **Dati e asset** | `database`, `shared-storage`, `assets`, `codegen` | Due moduli che leggono/scrivono lo stesso schema DB, condivisione di volume/filesystem, inclusione di bundle statici compilati da un altro modulo, generazione di codice/tipi consumati da un altro modulo. |
| **Composizione e ciclo di vita** | `embeds`, `launches`, `tests`, `config`, `docs` | Packaging/incorporamento binario di un modulo dentro un altro, avvio di un eseguibile figlio a runtime, modulo `support/test` che collauda un modulo prodotto, modulo `support/config` che configura/deploya un modulo, modulo `support/docs` che documenta un modulo. |

**Distinzione tassativa tra Tecnologie ed Esterni (`externals`):**
- **NON mettere mai in `externals`** framework (`laravel`, `nextjs`, `sveltekit`, `spring-boot`, `customtkinter`), librerie UI/editor (`codemirror`, `react`, `lexicaleditor`) o strumenti locali di build/test/lint (`phpunit`, `phpstan`, `jest`, `vitest`, `eslint`, `esbuild`, `vite`): vanno solo in `technologies` dei moduli che li usano.
- **Mettere in `externals`** solo sistemi esterni contattati o avviati a runtime (database come PostgreSQL/Redis, SaaS/API esterne come Stripe/Auth0/S3/OpenAI, broker Kafka/RabbitMQ, daemon esterni), usando una **specie esterna valida** (`attore`, `dispositivo`, `filesystem`, `servizio o API`, `gateway`, `database`, `coda`, `autenticazione`, `applicazione`, `altro`) identica tra `system.json` e `graph.json` quando condividono lo stesso `registry`.

**Forma di una voce di `externals`:**

| Campo | Regola |
| --- | --- |
| `type` | Obbligatorio: una delle dieci specie esterne qui sopra. |
| `registry` | L'`id` di `service-registry.json`, quando il servizio è nel catalogo (mai una voce `framework` o `library`). |
| `name` | Il nome del servizio, quando non è nel catalogo o quando più voci condividono lo stesso `registry`; `url` può accompagnarlo. |
| `declared_in` | Il luogo, o i luoghi, in cui il progetto lo dichiara (dipendenza, configurazione, Compose). |
| `used_by` | I luoghi dei sorgenti che lo usano (`path`, `path:line` o `path::Symbol`), non `unit_key`. |

Ogni nodo esterno di `system.json` che ha un `registry` (tranne `attore`, `dispositivo` e `filesystem`) ha la sua voce in `graph.json`, con la stessa specie. Da `linkding`:

```json
{"registry": "postgresql", "type": "database",
 "declared_in": ["bookmarks/settings/base.py:271", "pyproject.toml:29"],
 "used_by": ["bookmarks/settings/base.py:273", "scripts/run-postgres.sh"]}
```

---

## 6. Come i moduli si collegano a Punti di ingresso e Flussi

Una volta fissata l'architettura dei moduli, Daodan (o l'analista manuale) vi ancora **ingressi** e **flussi**:

1. **Punti di ingresso (`entry points`):** ogni punto in cui un attore, una richiesta HTTP, un comando CLI, un evento IPC/messaggio o un timer entra in un modulo, legato a una funzione esatta (`file:line` / `file::Simbolo`) tramite [`binder.py`](../daodan/core/binder.py).
   - **I 10 tipi chiusi (`entry_kinds` in [`entry-queries.json`](../daodan/data/entry-queries.json)):** `controllo dell'interfaccia`, `rotta`, `comando`, `messaggio`, `evento hardware`, `orario`, `cambio di un dato`, `avvio di un processo`, `evento del repository`, `evento del sistema operativo`.
   - **Fonti in ordine di priorità:** (1) introspettore ufficiale del framework nel container (`next typegen`, `react-router routes`, `nuxt prepare`, `svelte-kit sync`, compilatori Angular/Astro); (2) scanner backend OWASP Noir + entrypoint dei manifest della pre-mappa; (3) query tree-sitter sull'host ([`entries.py`](../daodan/core/entries.py)) + click reali osservati in `run_and_observe`.
   - **Regola coi moduli:** in `graph.json["entry_points"]` il campo `module` (quando presente) deve risolvere a un `unit_key` esistente e non ambiguo del progetto (`strict_shape` ammette sia unità `module` sia unità `support`: nel corpus ~1.400 ingressi appartengono a suite `test`, siti `docs`, `example` o script `workspace`).
   - **Forma in `graph.json`:** `entry_points` è un oggetto. Ogni chiave è un nome di tipo scelto da chi scrive il riferimento (nel corpus i più usati sono `route`, `test`, `page`, `action`, `main`, `event`, `scheduled`), non uno dei 10 tipi della pipeline; il valore è la lista degli ingressi di quel tipo. I controlli chiedono tre cose: `module`, quando c'è, risolve; ogni luogo citato (`at`, `handler`, `symbol`, `template`, `rendered_by`, `in`, `middleware`, `declared_in`) esiste al commit; una voce di `route` ha `path` e `at` (`path:line`), e quella riga contiene `literal` oppure, senza `literal`, il `path` fino al primo `*`. Da `linkding`:

     ```json
     {"route": [{"module": "linkding", "method": "GET", "path": "/", "literal": "r\"^$\"",
                 "handler": "bookmarks/views/root.py::root", "at": "bookmarks/urls.py:23"}],
      "main":  [{"module": "linkding", "symbol": "manage.py::main", "at": "manage.py:7",
                 "what": "Django CLI entry point for runserver, migrate, run_huey, collectstatic, and custom management commands"}]}
     ```
2. **Flussi (`flows`):** percorsi ordinati di passi verificati che partono da uno o più `entries`, attraversano funzioni, moduli e confini (chiamate risolte da SCIP, match HTTP client → rotta, IPC, letture/scritture su `stores`) e arrivano agli `effects`.
   - **Flussi runtime di prodotto vs flussi `devops`/docs:** la non-appartenenza ai **flussi runtime del prodotto** è il criterio che definisce `category: "support"` (`runnable: false`), ma nella mappa di sistema (`system.json`) i flussi di tipo `devops` (CI, test, build, release) o di consultazione docs/demo possono legittimamente toccare nodi i cui `members` risiedono in unità `support` (351 flussi su 6.159 nel corpus; il livello L2 della verifica, §8 passo 7, non lo vieta).
   - **Nessun salto non provato:** il fatto che due funzioni stiano nello stesso modulo o nello stesso gruppo non dimostra che formino un flusso se manca l'arco che le congiunge.
   - **6 tipi di flusso (`system_map.FLOW_TYPES`):** `funzionale`, `operativo`, `tecnico`, `dati`, `hardware`, `devops`; ogni flusso può avere **varianti** per profilo di deploy (es. Kubernetes microservizi vs monolite).

---

## 7. Limiti strutturali e casi particolari

1. **Progetti senza build tool o monoliti in un'unica radice:** se un repository C/Python/PHP/script non ha alcun manifest, oppure ha un solo manifest alla radice `.` con molte cartelle interne (70 casi su 238 nel corpus hanno una sola unità, es. `healthchecks`, `tududi`, `astro-paper`, `chalk`, `echo`), `find_modules` non inventa sottomoduli dalle directory (ed emette `code_outside_units` per codice fuori da ogni unità). Per documentare l'architettura interna si usano `codebase-modules.json` (`declared`) o i nodi `funzionalità` / `servizio o API` di `system.json`, mai falsi record con `manifest: null` in `modules`.
2. **Build script valutabili solo nel container (`fast_scan`, la scansione dei soli lettori senza comandi nel container, o assenza del container):** su sistemi come Zig (`build.zig`, es. `zls`), Gradle Kotlin DSL complesso o CMake dinamico, senza eseguire lo strumento ufficiale nel container la riga statica può avere `entries: []` e `starts: []`. Per questo in pipeline `runnable.units` applica una **regola conservativa**: se il modello non risponde o il box non ha girato, l'unità **non viene scartata** dal passo successivo.
3. **Incoerenze del modello vs curatela manuale:** in esecuzione automatica `runnable.check()` **non riscrive mai in silenzio** la risposta di un modello che sbaglia una combinazione (es. `support` con `runnable: true`), ma conserva il verdetto e accende la lacuna `box_module_inconsistent`. In una definizione manuale (`graph.json`), invece, `validate_module_classification` è un **blocco duro** (0 errori ammessi in L2).
4. **Superfici differite e fuori perimetro Linux:** Daodan esegue dinamicamente oggi `web` e `webview` (Electron/Tauri); `desktop`, `tui`, `android` e `windows` sono differite e `ios`/macOS non hanno simulatore Linux. Questo è un **limite del runner dinamico**, non del modello dei moduli: `surfaces` e `commands.json` devono comunque descrivere fedelmente tutti i target reali del progetto, registrando il relativo `gap` dove l'avvio richiede un dispositivo/emulatore esterno.
5. **Parti ancora prive di specifica dedicata nella roadmap:** il benchmark a 4 bracci per scegliere un modello piccolo locale sul box `commands` ([`backlog.md`](backlog.md)) e l'estensione del box `commands` in pipeline oltre `starts`/`tests` verso `builds`/`prepares`/`debug` ([`specs/architettura.md`](specs/architettura.md)).

---

## 8. Procedura operativa manuale (Playbook in 7 passi) e Best Practices

Se devi definire manualmente i moduli di un repository (al commit che `source.json` del caso fissa, in `examples/<caso>/`):

1. **Elenca tutti i manifest tracciati da Git** (`git ls-tree -r --name-only <commit>`), senza eseguire nulla. Scarta ciò che §2.3 esclude (`vendor/`, `third_party/`, `extern/`, `node_modules/`, `tests/fixtures/`, `testdata/`, template di generatori, sottocartelle CMake/Meson senza artefatto), salvo un pacchetto sotto `vendor/` che il manifest radice dichiara come membro locale.
2. **Raggruppa per cartella `root` e famiglia di ecosistema (§3.1–3.2):** fondi i manifest overlay dello stesso ecosistema (`package.json` + `angular.json` / `tsconfig.json`; `pyproject.toml` + `requirements.txt`); tieni separati ecosistemi diversi nella stessa `root` (`composer.json` vs `package.json`) e multi-target con nomi propri (Xcode, `.csproj`/`.vcxproj` multipli, target CMake distinti). Aggiungi eventuali cartelle con `Dockerfile` di prodotto prive di altro manifest (`tool: "docker"`).
3. **Calcola `unit_key` (§3.3)** su tutta la lista risultante e verifica che non esistano collisioni (`duplicate_unit_identities == []`).
4. **Classifica ogni unità con l'albero decisionale (§4.1–4.4):** assegna `category` (`module` vs `support`), `kind`, `surfaces` (non vuoto **solo** su `module/app`, includendo **tutte** le superfici multipiattaforma) e `runnable` (`true` **solo** su `module` + `app`/`service`/`worker`/`cli`). Scrivi una `description` fattuale di una frase.
5. **Compila stack e toolchain (§5.2):** assegna `tool` reale dal lockfile, `languages`, `toolchains` (incluse quelle ereditate dalla radice) e `technologies` risolvendo sempre gli alias (`github.actions`, `tailwind`, `junit`). Metti i servizi/DB runtime in `externals`, mai i framework o i linter.
6. **Traccia `module_edges` (§5.7) e `commands.json` (§5.5):** usa solo i 18 `MODULE_EDGE_KINDS` e `unit_key` non ambigui, zero self-loop; assicurati che nessun `workspace` sia `unit` di uno `starts` (il comando usa `whole_system` o `targets`) e che ogni `module` abbia i comandi attesi o il proprio `gap`, con `declared_in` (`path:line` non vuota) + `has` verificato nel file.
7. **Verifica senza eseguire il progetto (L1–L4):** rigenera il `.daodan` con `python tests/references/project_files.py --strict <caso>` e valida con `python tests/references/verify_corpus.py --cases <caso>`; nessuno dei due esegue codice del progetto analizzato. I quattro livelli, descritti in [`08-assemble-graph.md`](architecture/steps/08-assemble-graph.md#reference-corpus-daodan-generation-and-l1l4-verification), devono dare 0 errori: **L1** integrità del `.daodan` e sincronia con il generatore; **L2** coerenza tra i file (forma, tassonomia, comandi, parità `system.json` ↔ `graph.json`); **L3** completezza dei manifest ed `expected.json` allineato; **L4** citazioni riga per riga sul commit di GitHub.

### 8.1 Esempio di `modules` e `module_edges` (`graph.json` multi-modulo)

L'esempio mostra solo i due campi che questa guida descrive. Un `graph.json` che passa `strict_shape` ha esattamente i campi `schema` (`daodan/real-graph-expected/v1`), `case`, `modules`, `module_edges`, `externals`, `entry_points`, `routes`, `external_calls`, `stores`, `config` e `gaps`: qui gli altri sono omessi (PostgreSQL, per esempio, starebbe in `externals`).

```json
{
  "modules": [
    {
      "name": "acme-root",
      "root": ".",
      "tool": "pnpm",
      "manifest": "package.json",
      "lockfile": "pnpm-lock.yaml",
      "languages": ["typescript", "yaml"],
      "toolchains": [{"tool": "node", "version": "22.14.0", "declared_in": ".nvmrc"}],
      "technologies": ["pnpm", "typescript", "github.actions"],
      "start": null,
      "test": null,
      "category": "support",
      "kind": "workspace",
      "surfaces": [],
      "runnable": false,
      "description": "Pnpm workspace root that coordinates build, lint and CI scripts across the monorepo."
    },
    {
      "name": "@acme/web",
      "root": "apps/web",
      "tool": "pnpm",
      "manifest": "apps/web/package.json",
      "lockfile": "pnpm-lock.yaml",
      "languages": ["typescript", "css", "markup"],
      "toolchains": [{"tool": "node", "version": "22.14.0", "declared_in": ".nvmrc"}],
      "technologies": ["nextjs", "react", "tailwind", "typescript", "playwright"],
      "start": {"command": "pnpm --filter @acme/web dev", "declared_in": "apps/web/package.json", "port": 3000},
      "test": {"command": "pnpm --filter @acme/web test", "declared_in": "apps/web/package.json"},
      "category": "module",
      "kind": "app",
      "surfaces": ["web"],
      "runnable": true,
      "description": "Next.js web application where customers browse products and submit orders."
    },
    {
      "name": "acme-api",
      "root": "services/api",
      "tool": "uv",
      "manifest": "services/api/pyproject.toml",
      "lockfile": "services/api/uv.lock",
      "languages": ["python"],
      "toolchains": [{"tool": "python", "version": ">=3.12", "declared_in": "services/api/pyproject.toml"}],
      "technologies": ["fastapi", "sqlalchemy", "pytest"],
      "start": {"command": "uv run fastapi dev app/main.py", "declared_in": "services/api/pyproject.toml", "port": 8000},
      "test": {"command": "uv run pytest", "declared_in": "services/api/pyproject.toml"},
      "category": "module",
      "kind": "service",
      "surfaces": [],
      "runnable": true,
      "description": "FastAPI HTTP backend that validates orders and persists them in PostgreSQL."
    },
    {
      "name": "@acme/shared",
      "root": "packages/shared",
      "tool": "pnpm",
      "manifest": "packages/shared/package.json",
      "lockfile": "pnpm-lock.yaml",
      "languages": ["typescript"],
      "toolchains": [{"tool": "node", "version": "22.14.0", "declared_in": ".nvmrc"}],
      "technologies": ["typescript", "vitest"],
      "start": null,
      "test": {"command": "vitest --run", "declared_in": "packages/shared/package.json"},
      "category": "module",
      "kind": "library",
      "surfaces": [],
      "runnable": false,
      "description": "Shared TypeScript schemas and formatting helpers imported by @acme/web."
    }
  ],
  "module_edges": [
    {"from": "acme-root", "to": "@acme/web", "kind": "workspace-member", "declared_in": "pnpm-workspace.yaml:2"},
    {"from": "acme-root", "to": "@acme/shared", "kind": "workspace-member", "declared_in": "pnpm-workspace.yaml:2"},
    {"from": "@acme/web", "to": "@acme/shared", "kind": "dependency", "declared_in": "apps/web/package.json:18"},
    {"from": "@acme/web", "to": "acme-api", "kind": "http", "declared_in": "apps/web/src/api/orders.ts:14"}
  ]
}
```

### 8.2 Esempio di `commands.json` (lo stesso progetto di §8.1)

La radice `acme-root` è un `workspace`: il suo script `dev` è del sistema intero e nomina in `targets` i due moduli che avvia, così `@acme/web` e `acme-api` hanno il loro `starts`. I tre comandi `tests` coprono i tre moduli di prodotto; gli script di lint della radice sono una lacuna `other_kind`.

```json
{
  "schema": "daodan/real-commands-expected/v1",
  "case": "acme",
  "commit": "<commit di source.json>",
  "made": "2026-12-09",
  "commands": [
    {
      "kind": "starts", "unit": null, "whole_system": true, "targets": ["@acme/web", "acme-api"],
      "root": ".", "argv": ["pnpm", "dev"],
      "source": "project", "grade": "dichiarato", "declared_in": "package.json:6", "has": "\"dev\"",
      "what": "Starts the web application and the API together for local work.", "in_daodan": "not measured"
    },
    {
      "kind": "tests", "unit": "@acme/web", "root": ".", "argv": ["pnpm", "--filter", "@acme/web", "test"],
      "runner": "playwright", "scope": "ui", "surface": "web",
      "source": "ci", "grade": "dichiarato", "declared_in": ".github/workflows/ci.yml:24", "has": "pnpm --filter @acme/web test",
      "what": "Runs the browser tests of the web application.", "in_daodan": "not measured"
    },
    {
      "kind": "tests", "unit": "acme-api", "root": "services/api", "argv": ["uv", "run", "pytest"],
      "runner": "pytest", "scope": "integration",
      "source": "convention", "grade": "dichiarato", "declared_in": "services/api/pyproject.toml:21", "has": "pytest",
      "needs": {"env": [{"name": "DATABASE_URL", "at": "services/api/app/settings.py:8"}]},
      "what": "Runs the API tests against a PostgreSQL database.", "in_daodan": "not measured"
    },
    {
      "kind": "tests", "unit": "@acme/shared", "root": "packages/shared", "argv": ["vitest", "--run"],
      "runner": "vitest", "scope": "unit",
      "source": "project", "grade": "dichiarato", "declared_in": "packages/shared/package.json:8", "has": "vitest --run",
      "what": "Runs the unit tests of the shared schemas.", "in_daodan": "not measured"
    }
  ],
  "environment": [
    {
      "name": "DATABASE_URL", "secret": true, "required": true, "units": ["acme-api"], "used_for": ["starts", "tests"],
      "read_in": "services/api/app/settings.py:8", "default_in": null,
      "set_in": [{"where": "ci", "at": ".github/workflows/ci.yml:31", "how": "secret"}],
      "what": "Connection string of the PostgreSQL database the API reads and writes."
    }
  ],
  "logins": [],
  "gaps": [
    {
      "class": "other_kind", "unit": "acme-root",
      "what": "The root scripts lint and typecheck.",
      "why": "Lint and type checks are none of the five kinds."
    }
  ]
}
```

### 8.3 Tabella degli errori frequenti (Anti-pattern → Regola corretta)

| Anti-pattern frequente | Perché è sbagliato | Correzione normativa |
| --- | --- | --- |
| Creare un modulo per `scripts/` o `src/auth/` con `manifest: null` | Ogni build unit richiede un manifest blob reale | Ometterlo da `modules` (i file appartengono al modulo padre); usare `codebase-modules.json` o `system.json` se serve un raggruppamento logico |
| Mettere `surfaces: ["tui"]` su una CLI classica (`ripgrep`, `clap`, `pysemver`) | `surfaces` è ammesso solo su `module/app`; una CLI a riga di comando non è una TUI full-screen | `kind: "cli"`, `surfaces: []`, `runnable: true` |
| Mettere `surfaces: ["web"]` o `runnable: true` su un sito Docusaurus/VitePress | L'anteprima docs non è un flusso del prodotto | `category: "support"`, `kind: "docs"`, `surfaces: []`, `runnable: false` |
| Assegnare `npm run dev` come comando `starts` con `unit: "<workspace>"` | Lo script della radice avvia altri moduli, non la radice: `strict_commands_shape` rifiuta uno `starts` che ha un `workspace` come `unit` | Registrare il comando in `commands.json` con `whole_system: true, unit: null` oppure con `targets: [...]` sui moduli avviati |
| Scegliere una sola superficie (`["web"]`) per un'app Expo/Flutter multipiattaforma | Nasconde le superfici mobile/desktop effettive del modulo | Elencare tutte le superfici target reali (`["android", "ios", "web"]`) |
| Usare `"engine"` come `kind` di un daemon o core locale | `"engine"` è stato rimosso dalla tassonomia | Usare `"service"` (se risponde a RPC/IPC/LSP/rete) o `"worker"` (se processa job in background) |
| Creare due record per `package.json` e `angular.json` (o `tsconfig.json`) nella stessa cartella | Stessa famiglia di ecosistema (`npm`) e stesso bersaglio | Fondere in una sola unità col manifest primario `package.json` |
| Inserire `nextjs`, `laravel`, `codemirror` o `vitest` in `externals` | Framework, librerie e tool locali non sono servizi esterni runtime | Spostarli in `technologies` del modulo; lasciare in `externals` solo DB, API/SaaS e daemon esterni |
| Scrivere `"from": "app"` quando esistono `apps/web` (`name: "app"`) e `apps/mobile` (`name: "app"`) | Nome ambiguo su più cartelle | Usare `unit_key`: `"app@apps/web"` e `"app@apps/mobile"` |
