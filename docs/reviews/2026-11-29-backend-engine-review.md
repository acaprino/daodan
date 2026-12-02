# Review Completa dell'Engine Backend di Daodan + Blueprint Modulare

**29 novembre 2026** (stato di avanzamento aggiornato al **30 novembre 2026**).

**Perimetro analizzato (29 novembre 2026):** 272 file backend tracciati (213 `.py` + helper `.js`/`.cjs`/`.mjs`/`.java`/`.cs`/`.go`/`.kt`/`.gradle`/`.sql` + anagrafiche `daodan/data/`, escluse le 773 tessere `.svg`), verificati in sola lettura contro [`AGENTS.md`](../../AGENTS.md), [`docs/specs/architettura.md`](../specs/architettura.md) e [`docs/plans/refactoring.md`](../plans/refactoring.md).

> [!NOTE]
> **Stato di avanzamento al 30 novembre 2026:** gran parte delle ondate 1–2 e porzioni significative delle ondate 3–4 sono già state implementate e verificate su `develop` (Modal CI 32/32 verde). Le voci ancora aperte sono state riportate in [`docs/backlog.md`](../backlog.md#7-review-backend-engine-2930-novembre-2026).

## Stato di avanzamento (chiuso su `develop` al 30 novembre 2026)

| Intervento | Commit su `develop` | Esito |
| --- | --- | --- |
| **Hardening sicurezza, bug critici, pattern base e scalabilità 80k (Ondate 1–4 base)**: DNS exfil (`egress.py`), SSRF (`docker_build.py`, `PROXY_SCRIPT`, `engines.py`), `/api/app/project/save`, `git` nudo (`review_experience.py`, `repository.py`), `pipeline._runner(refused)`, `gitmodules`, `confinement.py`, `network_guard.py`, cache key `stylesheet`, `comments.py` $O(n^2)$ + `tree_comments`, `csharp.py` $O(k^2)$, `semantic_store.py` (`'method'`, transazioni, SQLite 3.38), `code_graph.py`, `edge_view.py`, `http_wrappers.py`, `project_file.resolve()`, `project_rows` grade, rimozione `cascade_scan.py` (1.001 LOC) e `daodan/core/tests/test_modules.py`, cache `service_registry`, trigger post-bulk `snapshot_store`, `llm_orchestrator.py`, `analyzer_strategy.py`, `link_strategies.py`, `sandbox_factory.py`, `router.py` | `e8cf1389e`, `63d7c94f5`, `26b075be2` | Chiuso |
| **Indicizzazione dichiarazioni C#/Kotlin via `SnapshotStore`** | `638621236` | Chiuso |
| **Unificazione dei 5 parser/rewriter SCIP protobuf su `scip_pb2`** | `a05bb3678` | Chiuso |
| **Migrazione `sfc.py`, `markup.py`, `cfamily.py` e `stylesheet.py` (CSS/SCSS/LESS) su tree-sitter** (34→0 regex in `stylesheet.py`, rimosso monkey-patch `css.py`, cap regex `<= 600`) | `be14938b2`, `9177da1bd`, `541d0fd56`, `40ee5ebc3` | Chiuso |
| **Kiri 0.3.0 con `gateway_mode_ipv4=isolated` su Windows** | `f8ae16ff7`, `4ac3d9341` | Chiuso |
| **Import canonici `daodan.core.*` e rimozione di tutti i `sys.path.insert` del core** (`daodan/core/__init__.py`, `pythonpath = ["."]`, `daodan/__main__.py` via `runpy.run_module`, test AST di guardia) | `bb68716f3`, `3bed5292b` | Chiuso |
| **Pin SHA-256 hardcoded di Node `v22.23.4` + hardening confini host CSS/uv** (`tailwind` solo in container, isolamento env `uv`) | `79da233ab` | Chiuso |
| **Cache `_manifest_binding`, lookup SQL diretto in `project_file.find()`/`applied()`, rottura inversioni di layer** (`flows.py` / `premap/renovate.py` via `test_runners.py`) + fix test | `b0fb232d8`, `a1296ec80` | Chiuso |
| **Migrazione regex su `build_units.py` (`ast.parse`), `premap/jvm_files.py` (`tomllib`), `premap/npm_tests.py` (tree-sitter bash), `doc_review.py` (AST/tree-sitter)** (cap regex `<= 580`, -18 ulteriori `re.*`) | `38e4af656`, `782d6a529` | Chiuso |
| **Pilota Tauri Web Inspector (`dynamic/app.py` webview) e bersagli mobili/Wails** | `043eb24b2`, `6aec50dc2`, `c3eff260d`, `54fef53fd` | Chiuso |

**Voci ancora aperte:** tracciate in [`docs/backlog.md`](../backlog.md#7-review-backend-engine-2930-novembre-2026) (containerizzazione completa di `indexers/python.py` e `indexers/css.py` con `NEEDS_CONTAINER=True`; eliminazione degli 8 moduli morti in `entry_points/`; split strutturale dei god-module >1.000 LOC; rimozione dell'overfitting residuo di framework nel core e delle regex rimanenti sotto cap 580).

---

## Report originale della review (29 novembre 2026)

> [!CAUTION]
> **Sintesi alla data della fotografia (29 novembre 2026):** l'architettura concettuale della pipeline a 8 step è solida e ben documentata, ma l'implementazione presentava **11 vulnerabilità/difetti Critici** (esecuzione su host, DNS exfiltration, SSRF su registry/API, overwrite arbitrario di file, spoofing autore `.daodan`, cache stylesheet sempre stale, DoS $O(n^2)$ nei commenti), **~3.700 LOC di codice morto/orfano** e **10 god-module tra 1.000 e 2.657 LOC** che mescolavano orchestrazione, parsing, container e trasporti.

### 1. Scorecard del Backend (fotografia 29 novembre 2026)

| Area | Stato (29 nov) | Esito sintetico |
| --- | --- | --- |
| **Step 1–2 (`list_files`, `read_code`)** | Critico su performance/gap | Buona igiene su Git/perimetro, ma `comments.py` era $O(n^2)$, file >20 MB/`OSError` cadevano nel silenzio, `csharp.py` duplicava classi annidate $O(k^2)$, `stylesheet.py`/`sfc.py`/`markup.py`/`cfamily.py` usavano regex/scanner manuali. |
| **Step 3 (`recognize_stack`)** | Solido (con 2 falle) | `stack-analyser-daodan` pin SHA-256 + isolamento `cwd`/`NODE_*` ben fatti; ma `runtime.node()` non aveva pin SHA-256 hardcoded e `service_registry.load()` rileggeva e hashava 638 KB a ogni poll da 1,5 s. |
| **Step 4 (`find_modules`, `premap/`)** | Fragile & sovraccarico | `pipeline._runner()` perdeva `refused` (bypass `yarn.lock`), `gitmodules.py` aveva path traversal su host, `build-tools.json` filtrava solo 13/28 sorgenti, `renovate.py` (1.037 LOC) svolgeva 5 ruoli, `build_units.py` aveva un parser YAML a regex con bug attivo. |
| **Step 5 (`find_entry_points`)** | Parzialmente pulito | 7 sorgenti cablate correttamente in container (`noir`, `nextjs`, `react_router`, `nuxt`, `sveltekit`, `angular`, `astro`), ma restano **8 moduli morti (~2.324 LOC)** e `plan.py` dichiarava `project_code: False` per questo step. |
| **Step 6 (`link_calls`, SCIP & CSS)** | Bug critici & violazioni host | `engine_pass._inputs()` produceva `"files": {}` per `stylesheet` (cache stale per sempre); `indexers/python.py` e `indexers/css.py` violano `NEEDS_CONTAINER` e bypassano `egress.preflight`; bug in `semantic_store.py` (mancava `'method'` in edit-impact, `commit()` nel `finally`), `edge_view.py` e `code_graph.py`. |
| **Step 7 (`run_and_observe`, `dynamic/`)** | Falle sicurezza & lifecycle | 7 recorder esatti + Playwright ben progettati, ma tutti i container `execute` giravano da `root` senza `--cap-drop ALL`, `egress.resolve()` su host apriva exfil DNS, `docker_build.pinned()` aveva SSRF/arbitrary-scheme `urlopen`, Kiri daemon leak su errore di `preflight`, `webview` marcata attiva senza implementazione. |
| **Step 8, `.daodan`, Trasporti & LLM** | Decoupling rotto & race | Schema `.daodan` ben pensato, ma `/api/app/project/save` sovrascriveva file arbitrari, `review_experience.py` lanciava `git` nudo su host, `app.py` (1.111 LOC) era un monolite LLM/stato con race su `ThreadingHTTPServer`, `flows.py` importava `mcp_service` e hardcodava Tauri/React. |

---

### 2. Mappa End-to-End dell'Engine Backend

```mermaid
flowchart LR
  S1["1. list_files\nfile_inventory.py\n(Host)"] --> S2["2. read_code\nsnapshot.py + languages/*\n(Host AST/TS)"]
  S2 --> S3["3. recognize_stack\nstack_analyser.py\n(Host Node pinned)"]
  S3 --> S4["4. find_modules\npremap/* + modules.py\n(11 Host + 17 Container)"]
  S4 --> S5["5. find_entry_points\nentry_points/* + binder.py\n(Container + Host AST)"]
  S5 --> S6["6. link_calls\nengine_pass + indexers/* + code_graph\n(7 Container + 2 Hybrid/Host)"]
  S6 --> S7["7. run_and_observe\ndynamic/* + container.py\n(Container + Proxy)"]
  S7 --> S8["8. assemble_graph\npipeline + flows + visual\n(Host)"]
  S8 --> DB[("project.daodan\nSQLite STRICT")]
  S8 --> UI["Trasporti\napp.py HTTP | mcp_server.py"]
```

#### 2.1 Inventario Tecnologico e Dipendenze Runtime

- **Core Python (`>=3.12`)** ([`pyproject.toml`](../../pyproject.toml), [`daodan/core/requirements.txt`](../../daodan/core/requirements.txt)): `mcp>=2,<3`, `tree-sitter==0.26.0`, `tree-sitter-language-pack==1.13.5`, `sqlglot>=30`, `keyring>=25`, `PyYAML>=6`, `protobuf==7.36.2`, `pip-requirements-parser==32.0.1`, `jsonpointer==3.0.0`, SQLite stdlib (`STRICT`, FTS5).
- **Strumenti scaricati su host**: Node `v22.23.4` (`indexers/runtime.py`), `stack-analyser-daodan` (SHA-256), `uv@0.11.28` (SHA-256), `EmbeddingGemma2` ONNX q4 offline (`embedding_worker.py`, SHA-256), Kiri + Alpine WSL2 su Windows (`container.py`, SHA-256).
- **Strumenti in container**: Node `v24.22.3`, Renovate `44.239.1`, OWASP Noir `1.5.0`, Playwright Chromium `1.64.1`, `scip-typescript@0.6.2`, `scip-python@0.6.8` + `pyright@1.1.414`, `scip-java@0.14.2` + Kotlin Analysis API `2.3.13`/`2.4.21`, `scip-go@v0.2.9` (Go `1.27.3`), `rust-analyzer@2026-11-09` (Rust `1.99.1`), `scip-dotnet@0.2.16` (patchato), `scip-clang@v0.4.1` (Clang `21.1.8` + Bear `3.1.3`), motori CSS (`@eslint/css-tree`, `sass-parser`, `less`, `stylus`, `@vue/compiler-sfc`, `svelte`, `@astrojs/compiler`), recorder runtime (Python `sys.monitoring`, JS Babel+V8 Inspector, JVM ASM `9.11.1`, .NET Mono.Cecil `0.11.6`, Go AST, Rust/C++ Valgrind Callgrind `3.22.0`).

#### 2.2 Stato dei 9 Analizzatori (`indexers/`)

| Analizzatore (`indexers/`) | Linguaggi | `NEEDS_CONTAINER` | Esecuzione reale | Cache / Output | Problema rilevato |
| --- | --- | --- | --- | --- | --- |
| `stylesheet` ([`css.py`](../../daodan/core/indexers/css.py)) | `stylesheet` (`SNAPSHOT_LANGUAGES`: `css`, `markup`, `vue`, `svelte`, `astro`) | `False` | **Ibrida**: 7 parser Node su **host** + container per TS/Tailwind/pkg | `edge_store` diretto (no `.scip`) | Cache key `{}` (chiuso in `e8cf1389e`); fallback host Tailwind chiuso in `79da233ab`; **aperto:** portare integralmente in container con `NEEDS_CONTAINER=True`. |
| `scip-python` ([`python.py`](../../daodan/core/indexers/python.py)) | `python` | `False` | **Host su Linux/macOS**, container su Windows | `.scip` + `.unbound.jsonl` | Isolamento env `uv` indurito in `79da233ab`/`b0fb232d8`; **aperto:** spostare integralmente in container su POSIX con `NEEDS_CONTAINER=True` e sostituire le 12 regex. |
| `scip-typescript` ([`typescript.py`](../../daodan/core/indexers/typescript.py)) | `typescript`, `javascript`, `vue`, `svelte` | `True` | Container | `.scip` (riscritto via `scip_pb2`) + `.unbound.jsonl` | Oneof tipizzati SCIP chiusi in `e8cf1389e`/`a05bb3678`; **aperto:** hardcoding React/SvelteKit. |
| `scip-java` ([`java.py`](../../daodan/core/indexers/java.py), [`jvm.py`](../../daodan/core/indexers/jvm.py)) | `java` | `True` | Container | `.scip` + `javap.json` | `json.loads` protetto in `e8cf1389e`/`63d7c94f5`; **aperto:** verifica offset UTF-16 su `str` Python (`java.py`). |
| `scip-kotlin` ([`kotlin.py`](../../daodan/core/indexers/kotlin.py), [`KotlinAsk.kt`](../../daodan/core/indexers/KotlinAsk.kt)) | `kotlin` | `True` | Container | `.scip` + `kotlin-answers.jsonl` | **Aperto:** `lineOf` $O(L)$ lineare per nodo AST; `runCatching` silenzioso. |
| `scip-go` ([`go.py`](../../daodan/core/indexers/go.py)) | `go` | `True` | Container (fino a 8 pass build-tag) | `.scip` via `scip_pb2` | SSRF `docker_build.pinned()` chiusa in `e8cf1389e`; protobuf unificato in `a05bb3678`; **aperto:** regex `CGO` su `import ("C")` multilinea. |
| `scip-rust` ([`rust.py`](../../daodan/core/indexers/rust.py)) | `rust` | `True` | Container (`MIN_FREE = 8 GiB`) | `.scip` + `.cfg.json` | Pulito; cache a granularità intero linguaggio. |
| `scip-dotnet` ([`csharp.py`](../../daodan/core/indexers/csharp.py)) | `csharp` | `True` | Container | `.scip` | **Aperto:** gestione difensiva `Failure:` su `step sdk`. |
| `scip-clang` ([`clang.py`](../../daodan/core/indexers/clang.py), [`clang_run.py`](../../daodan/core/indexers/clang_run.py)) | `c`, `cpp` | `True` | Container (`STAGE_MEMORY = 8 GiB`) | `.scip` + `result.json` | **Aperto:** 18 regex (`clang.py` + `clang_run.py`) e assemblaggio script shell inline. |

**Ingressi (`entry_points/`):** 7 sorgenti attive (`noir`, `nextjs`, `react_router`, `nuxt`, `sveltekit`, `angular`, `astro`) + `flow_entries.py`; restano **8 file morti non cablati** (`django_app.py`, `django_routes.py`, `fastapi_app.py`, `fastapi_routes.py`, `flask_app.py`, `flask_routes.py`, `python_script.py`, `express.py`, ~2.324 LOC).

---

### 3. Finding Critici e Alti (Verificati su Codice)

#### 3.1 Sicurezza & Confine Host/Container (`AGENTS.md` — Regola Invalicabile)

| Sev | Titolo | Sede | Stato (30 nov) & Rimedio |
| --- | --- | --- | --- |
| **CRIT** | **Exfiltration DNS su host che aggira il proxy** | [`egress.py`](../../daodan/core/egress.py), [`container.py`](../../daodan/core/container.py) | **Chiuso** (`e8cf1389e`, `63d7c94f5`): nessuna risoluzione automatica di host non approvati. |
| **CRIT** | **SSRF e `urlopen` con schema arbitrario in `docker_build.pinned()` + pull non approvati** | [`docker_build.py`](../../daodan/core/docker_build.py), [`container.py`](../../daodan/core/container.py) | **Chiuso** (`e8cf1389e`, `63d7c94f5`): validazione `https://` + `network_guard.is_public_ip` + controllo `egress`. |
| **CRIT** | **Sovrascrittura arbitraria di file via `/api/app/project/save`** | [`app.py`](../../daodan/core/app.py), [`project_file.py`](../../daodan/core/project_file.py) | **Chiuso** (`e8cf1389e`, `63d7c94f5`): validazione estensione `.daodan` e controllo confine. |
| **CRIT** | **`git` nudo su host in `review_experience.py` e `repository.py`** | [`review_experience.py`](../../daodan/core/review_experience.py), [`repository.py`](../../daodan/core/repository.py) | **Chiuso** (`e8cf1389e`): uso di `tree_scope.git_executable()` + `GIT_OPTIONS`. |
| **CRIT** | **Spoofing banale autore `.daodan` & caricamento `.daodan` in-repo** | [`egress.py`](../../daodan/core/egress.py), [`project_file.py`](../../daodan/core/project_file.py), [`commands.py`](../../daodan/core/commands.py) | **Chiuso** (`e8cf1389e`, `63d7c94f5`): verifica perimetro `project_file_of()` e trust locale. |
| **CRIT** | **Esecuzione su host & bypass `egress.preflight` in `indexers/python.py` e `indexers/css.py`** | [`indexers/python.py`](../../daodan/core/indexers/python.py), [`indexers/css.py`](../../daodan/core/indexers/css.py), [`engine_tools.py`](../../daodan/core/engine_tools.py) | **Parziale** (`79da233ab`, `b0fb232d8` chiudono fallback Tailwind su host e hardening env `uv`); **aperto:** spostare entrambi in container con `NEEDS_CONTAINER=True`. |
| **CRIT** | **Bypass confinement `yarn.lock` + Path traversal `.gitmodules` + Symlink/Junction host** | [`pipeline/__init__.py`](../../daodan/core/pipeline/__init__.py), [`premap/gitmodules.py`](../../daodan/core/premap/gitmodules.py), [`container.py`](../../daodan/core/container.py), [`source_reader.py`](../../daodan/core/source_reader.py) | **Chiuso** (`e8cf1389e`, `63d7c94f5`): `refused` nel runner, confine `.gitmodules`, `confinement.py` unificato. |
| **CRIT** | **Host Node senza SHA-256 hardcoded** | [`indexers/runtime.py`](../../daodan/core/indexers/runtime.py) | **Chiuso** (`79da233ab`): tabella `NODE_SHASUMS` per piattaforma pinnata nel repo. |
| **HIGH** | **Exfiltration API Key OpenAI & SSRF via `base_url`** | [`app.py`](../../daodan/core/app.py), [`engines.py`](../../daodan/core/engines.py) | **Chiuso** (`e8cf1389e`, `63d7c94f5`). |
| **HIGH** | **Container `execute`/`prepare` root senza `--cap-drop ALL` + SSRF `PROXY_SCRIPT.fetch()`** | [`container.py`](../../daodan/core/container.py), [`docker_build.py`](../../daodan/core/docker_build.py) | **Parziale** (`e8cf1389e`, `63d7c94f5`, Kiri 0.3.0 `f8ae16ff7`); **aperto:** restanti preparatori root tracciati in `docs/backlog.md` sez. 6. |
| **HIGH** | **Shell injection nei container + bypass `secret_mask` + Zip Slip `unpack()`** | [`preparation.py`](../../daodan/core/preparation.py), [`secret_mask.py`](../../daodan/core/secret_mask.py), [`engine_tools.py`](../../daodan/core/engine_tools.py) | **Chiuso** (`e8cf1389e`, `63d7c94f5`). |

#### 3.2 Bug Funzionali, SCIP & Integrità Dati

1. **[CRIT — Chiuso `e8cf1389e`] Cache key `stylesheet` sempre vuota (`"files": {}`)** in [`engine_pass.py`](../../daodan/core/engine_pass.py).
2. **[CRIT — Chiuso `e8cf1389e`] DoS $O(n^2)$ nello scanner di commenti** in [`languages/comments.py`](../../daodan/core/languages/comments.py) + adozione `extract_tree_comments()` nei 9 adapter tree-sitter.
3. **[CRIT — Chiuso `e8cf1389e`] File illeggibili e >20 MB scartati in silenzio** in [`file_inventory.py`](../../daodan/core/file_inventory.py) e [`snapshot.py`](../../daodan/core/snapshot.py).
4. **[HIGH — Chiuso `e8cf1389e`] `build_edit_impact` mancava `'method'`** in [`semantic_store.py`](../../daodan/core/semantic_store.py).
5. **[HIGH — Chiuso `e8cf1389e`] Commit nel `finally:` + compatibilità SQLite 3.38** in [`semantic_store.py`](../../daodan/core/semantic_store.py) e [`snapshot_store.py`](../../daodan/core/snapshot_store.py).
6. **[HIGH — Chiuso `e8cf1389e`] Duplicazione $O(k^2)$ dei tipi annidati C#** in [`languages/csharp.py`](../../daodan/core/languages/csharp.py).
7. **[HIGH — Chiuso `e8cf1389e`/`63d7c94f5`] Bug SCIP (`code_graph.py`, `edge_view.py`, `http_wrappers.py`)**: memo cicli in `Traversal.ends()`, merge `self.info`, chiave con colonna, `uncertain` sorelle, `http_wrappers.applied()`.
8. **[HIGH — Chiuso `e8cf1389e`/`63d7c94f5`/`043eb24b2`] Integrità `.daodan`, Moduli, Dynamic**: `project_file.resolve()` con chiusura a cascata, `project_rows` grade key, `modules.py`, `node_preparation.py` `Asked`, `dynamic/app.py` Web Inspector Tauri, `dynamic/javascript.py`, `parser_identity.py`, `source_files.py`, `languages/sql.py`.

#### 3.3 Concorrenza, Ciclo di Vita & Scalabilità (Target 80.000 nodi)

- **Race condition & leak chiusi** (`e8cf1389e`, `63d7c94f5`, `26b075be2`): lock su stato in `app.py`, `flow_paths.py`, `engine_pass.py`, rimozione `redirect_stdout` in `stack_analyser.py`, lease Kiri/container in `dynamic/__init__.py` e `container.py`, recovery `.lock` in `embedding_worker.py`, chiusura stream ELF in `callgrind_sites.py`.
- **Colli di bottiglia 80k nodi chiusi** (`e8cf1389e`, `638621236`, `b0fb232d8`, `a1296ec80`):
  1. Cache directory stamps in `mcp_service._manifest_binding()` (`b0fb232d8`, `a1296ec80`).
  2. Cache `service_registry.load()` (`e8cf1389e`).
  3. Trigger tamper `snapshot_store.py` creati post-bulk (`e8cf1389e`).
  4. Lookup SQL diretto in `project_file.find()` e `project_file.applied()` (`b0fb232d8`) + batch update in `store_graph_metrics.py` (`e8cf1389e`).
- **Ancora aperto:** data race su `outside`/`table` in [`Recorder.java`](../../daodan/core/dynamic/jvm_record/Recorder.java) e streaming/paginazione completa lato `visual.py` / `app_view.py` su grafi ≥80k nodi.

---

### 4. Conformità `AGENTS.md` e Debito Strutturale

#### 4.1 Stato "Tree-sitter / Librerie pronte vs Regex / Scanner Manuali"

- **Migrati (cap regex da 650 a `<= 580`, -73 `re.*`):**
  - `languages/stylesheet.py` (34→0, tree-sitter CSS/SCSS/LESS, `9177da1bd`), `languages/sfc.py` (3→0, `be14938b2`), `languages/markup.py` (2→0, `be14938b2`), `languages/cfamily.py` (18→14, `be14938b2`), `languages/comments.py` (`tree_comments`, `e8cf1389e`).
  - `build_units.py` (`PyYAML` in `e8cf1389e`, `ast.parse` per `setup.py` in `38e4af656`: 46→41), `premap/jvm_files.py` (`tomllib` per `libs.versions.toml`: 13→6), `premap/npm_tests.py` (tree-sitter bash `shell.py`: 11→9), `doc_review.py` (AST/tree-sitter per tutte le estensioni supportate: 23→18).
  - Unificati tutti i 5 rewriter SCIP protobuf su `scip_pb2` (`a05bb3678`) e rimossi tutti i `sys.path.insert` dal core (`bb68716f3`).
- **Residui aperti (vedi [`docs/backlog.md`](../backlog.md#7-review-backend-engine-2930-novembre-2026)):**
  - `indexers/css.py` (58 `re.*`), `build_units.py` (41 `re.*` su Gradle/Ruby/Swift/Mix/CMake/SBT/HCL/Zig), `comment_rewriter.py` (39 `re.*`), `review_roster.py` (31 `re.*`), `languages/sql.py` (19 `re.*` — già in backlog sez. 6), `indexers/clang.py` + `clang_run.py` (18 `re.*`), `indexers/python.py` (12 `re.*`), `premap/renovate.py` (14 `re.*`), `premap/compose.py` / `python_tests.py` (10 ciascuno), `_closes()` in `code_graph.py`.

#### 4.2 Overfitting, Codice Morto & God-Module Residui

- **Chiuso:** `cascade_scan.py` (1.001 LOC) rimosso, `daodan/core/tests/test_modules.py` rimosso dal package, inversioni di layer `flows.py -> mcp_service` e `premap/renovate.py -> dynamic` eliminate con test AST (`b0fb232d8`), `sys.path.insert` rimossi dal core (`bb68716f3`).
- **Aperto:**
  - **8 moduli morti in `daodan/core/entry_points/` (~2.324 LOC):** `django_app.py`, `django_routes.py`, `fastapi_app.py`, `fastapi_routes.py`, `flask_app.py`, `flask_routes.py`, `python_script.py`, `express.py` (in coerenza con `docs/backlog.md` «Fermo o ritirato»).
  - **Overfitting di framework nel core:** riferimenti Tauri in più moduli core (già citati in parte in `backlog.md` sez. 6 per `flows.link_facts`), React/SvelteKit in `indexers/typescript.py`/`javascript.py`, Firebase/Protobuf in `indexers/jvm.py`, 13 librerie CSS-in-JS in `css_typescript.js`.
  - **Duplicazioni residue:** 5 copie di `_ThreadLocalErrorHolder`, 2 resolver lessicali paralleli (`semantic_store._Resolver` vs `semantic_index.py`), esecuzioni ripetute di `build_units._read_units()`.
  - **Split dei god-module >1.000 LOC:** `indexers/css.py` (~2.687 LOC), `container.py` (~2.377 LOC), `semantic_store.py` (~2.315 LOC), `languages/semantic.py` (~2.177 LOC), `snapshot.py` (~2.170 LOC), `flows.py` (~2.130 LOC), `mcp_service.py` (~1.506 LOC), `code_graph.py` (~1.403 LOC), `indexers/clang.py` (~1.343 LOC), `system_map.py` (~1.258 LOC), `entries.py` (~1.142 LOC), `app.py` (~1.111 LOC), `premap/renovate.py` (~1.037 LOC).

---

### 5. Blueprint Modulare Target

> [!IMPORTANT]
> **Vincolo di `AGENTS.md`:** nessun boilerplate. Ogni pattern entra **solo** dove sostituisce duplicazione misurata, god-module, catene `if/elif` o confini violati, usando `typing.Protocol`, `@dataclass(frozen=True)` e registry guidati da `daodan/data/`.

#### 5.1 Architettura a 4 Strati Aciclici (già presidiata da test AST in `tests/test_codebase_map_backend_hardening.py`)

```mermaid
flowchart TD
  T["Layer 4: Trasporti & CLI\ntransports/{http_app,mcp_server,cli}.py"] --> F["Layer 3: Application Facade & LLM\napp_facade.py | llm_orchestrator.py | engines.py"]
  F --> P["Layer 2: Pipeline Steps & Routers\npipeline/ -> inventory | parsing | stack | premap | entrypoints | scip | dynamic | graph"]
  P --> S["Layer 1: Servizi Comuni & Storage\nsandbox/ | storage/ | data/ | confinement.py | network_guard.py"]
```

#### 5.2 Split Mirato dei 6 God-Module Prioritari (Proposta Backlog)

1. `container.py` → `sandbox/{runtimes.py, kiri_wsl.py, perimeter_tar.py, proxy.py, dotenv_mask.py, pod.py, session.py}`
2. `indexers/css.py` → `indexers/css/{runner.py, markup.py, resolver.py, graph.py, rows.py}` (tutti i motori Node dentro una singola sessione container)
3. `semantic_store.py` + `semantic_index.py` → `storage/{semantic_schema.py, semantic_resolver.py, edit_impact.py, packet_builder.py}` (un solo resolver)
4. `snapshot.py` → `parsing/{read_code.py, working_run.py, diff.py}` + `transports/snapshot_cli.py`
5. `premap/renovate.py` → `premap/{renovate_deps.py, ci_workflows.py, yarn_audit.py, npm_compose.py}`
6. `app.py` + `mcp_service.py` → estrazione completa di `facades/{analysis.py, project.py}` e sottili adattatori HTTP/MCP (proseguendo il lavoro iniziato con `llm_orchestrator.py`).
