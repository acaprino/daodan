# How Daodan analyzes a codebase

Point Daodan at a local folder (`daodan app`, `daodan mcp`, or `daodan snapshot write`): eight separate modules run in sequence to turn raw files into a verifiable code graph, written in the run snapshot (`manifest.sqlite` and the step records beside it, such as `modules.json` and `engine-report.json`). The App keeps the result and its history in the `.daodan` project file.

- Interactive simulator: [`docs/daodan-pipeline-explainer.html`](daodan-pipeline-explainer.html) · Tool & version tree: [`docs/pipeline/`](pipeline/index.html)
- Architecture technical index: [`docs/architecture/README.md`](architecture/README.md) · Build-tool cards: [`docs/build-tools/README.md`](build-tools/README.md) · Architecture contract: [`docs/specs/architettura.md`](specs/architettura.md)
- The algorithms behind every traversal, metric and tree walk, by name: [Graph algorithms](architecture/README.md#graph-algorithms) · [Syntax tree walks](architecture/README.md#syntax-tree-walks)

---

## Five rules every module follows

1. **One job per module.** File listing never parses symbols; stack recognition never finds modules; module discovery never resolves calls.
2. **One owner per fact.** Every step reads the record written by an earlier step instead of rediscovering it.
3. **Official tools first.** A step uses the language's, framework's or build tool's own parser, command, or compiler as far as it can, behind a thin adapter. Today Step 2 reads most languages with tree-sitter grammars (SQL and PL/SQL with regex readers), Step 3 runs a fork of Specfy's `stack-analyser`, and Step 5 reads backend routes with the scanner OWASP Noir.
4. **Project code runs only in Daodan's container.** Build scripts, macros, framework CLIs, tests, and apps never run on the host.
5. **No silent drops.** Anything skipped, blocked, or unresolved is written as a gap with its cause, and with a remedy where there is one. Today these skips state no gap: a source the router does not select runs no command, and an app whose starts are offered and none picked does not start.

---

## The 8-step pipeline

<div align="center">

```mermaid
%%{init: {'theme': 'base', 'flowchart': {'curve': 'basis', 'nodeSpacing': 22, 'rankSpacing': 32, 'padding': 14}, 'themeVariables': {'fontFamily': 'Inter, system-ui, sans-serif', 'fontSize': '14px', 'lineColor': '#64748b'}}}%%
flowchart TD
  subgraph Host1["HOST · read-only, no project code runs"]
    direction LR
    Repo(["Local repo"])
    S1("`**1 · list_files**
    Files · secrets · langs`")
    S2("`**2 · read_code**
    Symbols · imports · calls`")
    S3("`**3 · recognize_stack**
    Tools · frameworks`")
    Repo --> S1 --> S2 --> S3
  end

  Plan(["`**CatalogRouter + pipeline.plan** · selects only matching adapters`"])

  subgraph Container["CONTAINER · isolated behind egress_proxy"]
    direction LR
    S4("`**4 · find_modules**
    Modules · commands`")
    S5("`**5 · find_entry_points**
    Routes · UI entries`")
    S6("`**6 · link_calls**
    SCIP compiler edges`")
    S7("`**7 · run_and_observe**
    Tests · live UI (opt-in)`")
    S4 --> S5 --> S6 --> S7
  end

  subgraph Host2["HOST · final assembly"]
    direction LR
    S8("`**8 · assemble_graph**
    Rollup · HTTP · gaps`")
    Out[("Code graph · run snapshot")]
    S8 --> Out
  end

  Host1 --> Plan --> Container --> Host2

  classDef io fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#0f172a
  classDef host fill:#eff6ff,stroke:#3b82f6,stroke-width:1.5px,color:#1e3a8a
  classDef plan fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#713f12
  classDef box fill:#f0fdf4,stroke:#16a34a,stroke-width:1.5px,color:#14532d
  class Repo,Out io
  class S1,S2,S3,S8 host
  class Plan plan
  class S4,S5,S6,S7 box
  style Host1 fill:#f8fafc,stroke:#93c5fd,stroke-width:1.5px,color:#1e3a8a
  style Container fill:#f8fafc,stroke:#86efac,stroke-width:1.5px,color:#14532d
  style Host2 fill:#f8fafc,stroke:#93c5fd,stroke-width:1.5px,color:#1e3a8a
```

</div>

| Step | ID | Question answered | Runs project code | Output | Module spec |
|---|---|---|---|---|---|
| 1/8 | `list_files` | Which files exist, in what language, and what stays out? | No (host) | Inventory rows in a staged store (Step 2 publishes them in `manifest.sqlite`) | [01 · File inventory](architecture/steps/01-list-files.md) · [`daodan.formats`](../daodan/formats/README.md) · [`daodan.secrets`](../daodan/secrets/README.md) |
| 2/8 | `read_code` | What symbols, imports, and call sites are in each file? | No (host) | Full `manifest.sqlite` (then `retrieval.sqlite`, built by the caller) | [02 · Code reader](architecture/steps/02-read-code.md) |
| 3/8 | `recognize_stack` | Which build tools, frameworks, libraries, and services are declared? | No (host, pinned Node) | `stack.json` | [03 · Stack recognition](architecture/steps/03-recognize-stack.md) |
| 4/8 | `find_modules` | What modules, packages, and test/start commands exist? | Container | `premap.json`, `modules.json`, `technologies.json`, `ui.json` | [04 · Module discovery](architecture/steps/04-find-modules.md) |
| 5/8 | `find_entry_points` | Where do HTTP requests and UI actions enter, and into which function? | Container | `entry-points.json` | [05 · Entry points](architecture/steps/05-find-entry-points.md) |
| 6/8 | `link_calls` | Which target definition does each call reach? | Container | `engine-edges.sqlite`, `engine-report.json` | [06 · Call resolution](architecture/steps/06-link-calls.md) |
| 7/8 | `run_and_observe` | What gets called when tests run or UI controls are pressed? | Container (opt-in) | `commands-box.json`, `offered.json`, observed edges, `observed-controls.json` | [07 · Dynamic observation](architecture/steps/07-run-and-observe.md) |
| 8/8 | `assemble_graph` | How do modules and routes connect, and what is still missing? | No (host) | Module edges in `modules.json`, the gap ledger and `graph.ready` (the links stay in the cache `flow-links.json`) | [08 · Graph assembly](architecture/steps/08-assemble-graph.md) |

---

## Running example: `shop/`

Point Daodan at a local `shop/` folder and follow two files from Step 1 to Step 8:

```text
shop/
├── web/package.json              # Next.js + React + TypeScript (pnpm)
├── web/app/api/orders/route.ts   # POST /api/orders -> calls fetch("/orders")
├── api/pyproject.toml            # FastAPI + SQLAlchemy + pytest (uv)
├── api/orders/service.py         # create_order() -> writes to Postgres
├── docker-compose.yml            # postgres:16
├── .env                          # DATABASE_URL=postgres://...
└── node_modules/                 # installed dependencies
```

---

## Step 1 of 8 · `list_files`: list and classify project files

You just pointed Daodan at `shop/`, and nothing is indexed yet. Every later module needs one clean file list with known languages, no secrets, and no `node_modules/` noise.

- **Input:** Local target folder (`shop/`).
- **Module:** [01 · `list_files`](architecture/steps/01-list-files.md) (`file_inventory.py`, `tree_scope.py`, `source_files.py`) and standalone [`daodan.formats`](../daodan/formats/README.md) + [`daodan.secrets`](../daodan/secrets/README.md). Runs on the host without executing project code.
- **Output:** Inventory rows `{path, size, mtime, raw_hash, language}`, plus the header's `excluded` (a list of `{path, why}`) and `unread` (a count by Linguist name), in a staged SQLite store beside the snapshot (`reading: "not-started"`). Step 2 copies them into `manifest.sqlite`.
- **On failure:** Stops the run.

### Substeps

| Substep | Where | What it does |
|---|---|---|
| **1.1 · Walk project files** | Host | Walks the folder once, skipping Git-ignored paths, build/dependency folders (`node_modules`, `dist`, `venv`), dot-folders (except those of `READ_DOT_DIRECTORIES`: `.github/`, `.maestro/`, `.config/`, `.mise/`), huge files, and symlinks. |
| **1.2 · Block secrets & `.env`** | Host | Flags `.env` files (examples included), keys, and credential paths (`.aws/credentials`, `.kube/config`, `.docker/config.json`) as `forbidden` by name or path alone, without opening them; a file whose name only speaks of secrets (`*secret*`, `*credential*`) is scanned and kept out only when it holds a generated value. |
| **1.3 · Detect languages** | Host | Maps file extensions to languages and disambiguates ambiguous ones (`.ts`, `.sql`, `.h` headers). |
| **1.4 · Mark exclusions & unread** | Host | Separates vendored, generated, documentation, binary, and forbidden files into `excluded`, and counts the files no reader reads under `unread`, by Linguist name. |
| **1.5 · Save file inventory** | Host | Hashes each file (SHA-256) and writes `{path, size, mtime, raw_hash, language}` atomically to the staged inventory store. `snapshot.read_project` removes that store when Step 2 ends. |

In `shop/`:
- `node_modules/` is skipped; `.env` is marked `forbidden` and never opened.
- `web/app/api/orders/route.ts` is recorded as `typescript` with its SHA-256 hash.
- `api/orders/service.py` is recorded as `python` with its SHA-256 hash.

---

## Step 2 of 8 · `read_code`: parse symbols, imports, and call sites

Step 1 produced the clean file list and language tags. Later steps need exact function spans, imports, and call sites extracted from syntax trees without running code.

- **Input:** Step 1 file inventory.
- **Module:** [02 · `read_code`](architecture/steps/02-read-code.md) (`snapshot.py`, `languages/`, `resolution.py`, `retrieval.py`). Runs on the host without executing project code.
- **Output:** Atomic `manifest.sqlite` (symbols, digests, imports, call sites, parse coverage); the caller then builds the BM25 search index `retrieval.sqlite` beside it (`retrieval.ensure_index`).
- **On failure:** Stops the run (any prior snapshot stays intact); one file that fails to parse is only that file's `parse-error`, and a search index that fails is its caller's to report: the published snapshot stays.

### Substeps

| Substep | Where | What it does |
|---|---|---|
| **2.1 · Plan & reuse cache** | Host | Groups files by language and reuses unchanged files from the previous snapshot after checking their byte hash. |
| **2.2 · Parse syntax trees** | Host | Parses files across the 17 languages of `SUPPORTED_LANGUAGES` using Python `ast`, tree-sitter, and dedicated SQL/CSS/markup readers. A file with syntax errors is a `parse-error` entry. A tree-sitter reader keeps the facts read around the errors (`partial` in `sem_coverage`); Python keeps only the definitions closed before the error. |
| **2.3 · C/C++ header context** | Host | Connects C/C++ `#include` headers across compilation units in the snapshot. |
| **2.4 · Newer-Python fallback** | Host | Re-parses `.py` files using newer syntax via a clean `uv`-fetched Python outside the project (no project packages). |
| **2.5 · Imports & local links** | Host | Resolves imports, links unambiguous local calls, computes file PageRank and import cycles, and builds the snapshot digests. |
| **2.6 · Publish & search index** | Host | Atomically updates `manifest.sqlite`; the caller then refreshes the full-text search index (`retrieval.sqlite`, `retrieval.ensure_index`). |

In `shop/`:
- `route.ts` yields symbol `POST` (lines 4–19) and an unresolved call site `fetch(...)` at line 11.
- `service.py` yields symbol `create_order` (lines 8–24), which calls `session.add` and `session.commit`.

---

## Step 3 of 8 · `recognize_stack`: detect build tools, frameworks, and services

Files and syntax trees are saved, while the ecosystems `shop/` uses are still unknown. Steps 4 and 5 must know which build tools and frameworks exist before launching any container tool.

- **Input:** Step 1 file inventory and exclusion perimeter.
- **Module:** [03 · `recognize_stack`](architecture/steps/03-recognize-stack.md) (`stack_recognition.py`, `stack_analyser.py`, `registry_hosts.py`, `service-registry.json`). Runs on the host on Daodan's pinned Node (`v22.23.4`) without executing project code.
- **Output:** `stack.json` (`found` technologies with file and line evidence signs, plus the `tools` build-tool list).
- **On failure:** Logs `checker_failed` with a remedy and continues.

### Substeps

| Substep | Where | What it does |
|---|---|---|
| **3.1 · Check freshness** | Host | Skips the step when `stack.json` already matches Step 1's digest and checker version. |
| **3.2 · Scan manifests** | Host | Runs Daodan's pinned `stack-analyser` on perimeter files in a clean temporary folder without running project code. |
| **3.3 · Scan service URLs** | Host | Checks syntax trees for known external service URLs and records them as `mentioned` (never `declared`). |
| **3.4 · Map metadata & save** | Host | Maps detected IDs through `service-registry.json` (each entry's name, category, type, site and mark; the ids of category `tool` are the `tools`) and writes `stack.json`. |

In `shop/`:
- Declared tools and frameworks: `pnpm`, `nodejs`, `typescript`, `nextjs`, `react`, `uv`, `python`, `fastapi`, `sqlalchemy`, `pytest`, `docker`.
- Declared service: `postgresql` (from `docker-compose.yml`).

---

## Between Step 3 and Step 4: dynamic subgraph composition

Steps 1–3 identified the project's languages, build tools, and frameworks without running project code. From those records, Daodan composes the exact adapter subgraph for Steps 4–7 instead of running every tool it owns.

- **Module:** [Pipeline orchestration](architecture/services/pipeline-orchestration.md) (`daodan/core/router.py`, `daodan/core/pipeline/plan.py`, `daodan/core/pipeline/__init__.py`).

```mermaid
flowchart LR
  S3["Step 3\nstack.json"]
  Router["CatalogRouter"]
  S4["Step 4\nMatching build tools"]
  S5["Step 5\nMatching frameworks + Noir"]

  S12["Steps 1-2\nLanguages"]
  Plan["pipeline.plan"]
  S6["Step 6\nMatching compilers (RAM order)"]
  S7["Step 7\nMatching observers (after Step 6)"]

  S3 --> Router
  Router --> S4
  Router --> S5

  S12 --> Plan
  Plan --> S6
  Plan --> S7
```

1. **`CatalogRouter` (Steps 4–5):** a source that `build-tools.json` (Step 4) or `registry_build.READERS` (Step 5) names runs only for a build tool or framework Step 3 found. When Step 3's tool did not run (`checker_failed`), or there is no stack record of this inventory, every source runs. A source neither catalog names always runs (Noir, Compose, and also CMake, Meson, Bazel, Make, sbt and .NET): a pre-map source looks for its own files and ends `not_needed` when there are none.
2. **`pipeline.plan` (Steps 6–7):** pairs each language with its compiler indexer (lightest to heaviest RAM by each adapter's `MIN_FREE`, 1.5 GiB CSS to 8 GiB Rust) and runs each observer after its indexer finishes.
3. **Explicit gaps:** missing indexers or observers emit `no-analyzer` / `no-observer`, and a failed upstream node marks dependents `not_possible`.

Subgraph composed for `shop/`:
- Step 4 runs `npm*`, `tsc`, `python*`, `uv`, and `compose`; the router drops Cargo, Gradle, Maven and Go, while ungated sources such as CMake and .NET pass through and end `not_needed`.
- Step 5 runs `nextjs` and `noir`; it skips Angular, Astro, Nuxt, and SvelteKit.
- Step 6 schedules `scip-python` (1.9 GiB) followed by `scip-typescript` (3 GiB); it skips JVM, Rust, Go, C#, and C/C++.

---

## Step 4 of 8 · `find_modules`: build the module and command model

`CatalogRouter` selected the matching build adapters for `shop/`. Steps 5–7 need workspace boundaries, toolchains, restored packages, and runnable test and start commands.

- **Input:** Step 1 inventory and Step 3 `stack.json`.
- **Module:** [04 · `find_modules`](architecture/steps/04-find-modules.md) (`daodan/core/premap/`, `modules.py`, `technologies.py`). Runs host readers first, then build tools inside the container.
- **Output:** `premap.json` (units, toolchains, package graphs, commands, profiles, CI services), `modules.json` (module structure), `technologies.json` (per-module stack), and `ui.json` (cached UI classification by `daodan.ui`: a stub with the gap `ui_model_unavailable` until a model is configured).
- **On failure:** Stops if the module graph or the pre-map fails; logs and continues if `technologies.json` or `ui.json` fails.

### Substeps

| Substep | Where | What it does |
|---|---|---|
| **4.1 · Static module skeleton** | Host | Finds initial module roots and boundaries from tracked manifests without containers. |
| **4.2 · Filter build sources** | Host | Runs a source `build-tools.json` names only for a build tool Step 3 found (`premap._chosen`); every other source (including `compose`, `buildkit`, `profiles`, `renovate`, `gitmodules`, task runners, and also `cmake`, `meson`, `bazel`, `make`, `sbt`, `dotnet`) always runs. When Step 3's tool did not run, or there is no stack record of this inventory, every source runs. |
| **4.3 · Read manifests on host** | Host | Runs read-only manifest readers first (lockfiles, test/start configs, toolchains, and refusal checks). |
| **4.4 · Run official build CLIs** | Container | Runs each selected build tool's CLI in a disposable container (Cargo, Go, uv, Poetry, npm/tsc, Gradle, Maven, CMake, .NET, Compose, etc.; see [Build-tool cards](build-tools/README.md)). |
| **4.5 · Merge facts & conflicts** | Host | Merges results by priority (`model > reader > scanner`), logs disagreements in `conflicts`, and writes `premap.json`. |
| **4.6 · Sync modules & UI cache** | Host | Updates `modules.json`, attaches Step 3 technologies per module (`technologies.json`), and caches UI surfaces (`ui.json`). |

In `shop/`:
- Module `web`: `npm-package`, start script `pnpm run dev` on surface `web`, stack Next.js, React, TS.
- Module `api`: `python-package`, `uv.lock` package graph, test command `pytest`, stack FastAPI, SQLAlchemy.

---

## Step 5 of 8 · `find_entry_points`: find routes and UI entry handlers

Modules, toolchains, and snapshot functions are in place. Next, Daodan finds where external requests or clicks enter the code and binds each entry to a snapshot function.

- **Input:** Step 1 inventory, Step 2 snapshot, Step 3 `stack.json`, and Step 4 `premap.json`.
- **Module:** [05 · `find_entry_points`](architecture/steps/05-find-entry-points.md) (`daodan/core/entry_points/`, `binder.py`; `entries.py` reads the trees later, when the links are made). Runs framework tools and Noir inside the container.
- **Output:** `entry-points.json` (`framework_entries`, `noir_entries`, `bound` symbol links, `gaps`).
- **On failure:** Logs the cause and continues (Step 6 does not need routes).

### Substeps

| Substep | Where | What it does |
|---|---|---|
| **5.1 · Check freshness & route** | Host | Skips if fresh; otherwise selects only framework adapters matching Step 3's stack (Noir always runs). When Step 3's tool did not run, or there is no stack record of this inventory, every adapter runs. |
| **5.2 · Scan backend routes** | Container | Runs OWASP Noir across backend files without executing project code to collect `noir_entries`. |
| **5.3 · Run framework compilers** | Container | Runs each detected framework's official tool (Next.js, React Router, Nuxt, SvelteKit, Angular, Astro) to collect `framework_entries`. |
| **5.4 · Bind routes to functions** | Host | Once the snapshot is read, links each route to its Step 2 snapshot function (by module export, or by `handler` name and `file:line`) and writes `entry-points.json`. |
| **5.5 · Query UI & handler trees** | Host | Not run by the step: when the links are made (Step 8 and every later read of the flows), `entries.py` extracts JSX, Vue, Svelte, and decorator handlers from the files' syntax trees with the queries of `entry-queries.json` (plus Angular/Astro templates), and Noir's routes are united with the frameworks' (`entry_points.one_entry`). |

In `shop/`:
- `next typegen` and `binder.py` bind `POST /api/orders` to `web/app/api/orders/route.ts::POST`.
- OWASP Noir and `binder.py` bind `POST /orders` to `api/orders/service.py::create_order`.

---

## Step 6 of 8 · `link_calls`: resolve call targets with compilers

Step 2 recorded syntax call sites and Step 4 mapped build units and toolchains, but overloaded and cross-file typed calls remain unlinked. Official SCIP compilers resolve exact call targets to produce a proven static call graph.

- **Input:** Step 2 full snapshot and Step 4 `premap.json`.
- **Module:** [06 · `link_calls`](architecture/steps/06-link-calls.md) (`daodan/core/indexers/`, `engine_pass.py`, `code_graph.py`, `edge_view.py`). Runs all 9 analyzers (including `scip-python` via `python_prep.py` and `stylesheet`) exclusively inside Daodan's container via `SandboxSession`, never on the host.
- **Output:** `engine-edges.sqlite` and `engine-report.json` (proven `confirmed` edges, `uncertain` candidates, `externals`, typed `holes`).
- **On failure:** Failure in one stage leaves other languages intact; an OOM halts heavier remaining stages and keeps lighter completed ones.

### Substeps

| Substep | Where | What it does |
|---|---|---|
| **6.1 · Order stages by RAM** | Host | Checks that Step 2 parsed files, skips fresh analyzers, and sorts languages from lightest to heaviest RAM (CSS 1.5 GiB up to Rust 8 GiB). |
| **6.2 · Prepare environments** | Container | Restores packages and compiler inputs per language inside the container (wheels-only Python venvs via `python_prep.py`, lockfile + `@types`/Volar, CSS compilers, or build-tool restores). |
| **6.3 · Run compiler indexers** | Container | Runs each SCIP indexer (or CSS graph) inside `SandboxSession` with memory guards; an OOM stops heavier stages while keeping completed ones. |
| **6.4 · Walk symbols & diagnose** | Host / Container | Follows every Step 2 call site to a project function, an external symbol (its package in `externals`), a project value, or a dead end, which is a typed hole (`call-result`, `element`, `super-call`, `computed-callee`, …); an adapter may mark an edge `uncertain`, and type checkers give the cause of unbound calls. |
| **6.5 · Check coverage & save** | Host | Verifies `sites = answered + holes` per language (a violation fails the stage) and writes `engine-edges.sqlite` and `engine-report.json`. |

In `shop/`:
- `scip-python` resolves `session.add` and `session.commit` in `create_order` to external `sqlalchemy` and links internal Python helpers.
- `scip-typescript` resolves `fetch("/orders", {method: "POST"})` in `route.ts::POST` to the external `fetch`; the links then read it through the client table `http-clients.json`.

---

## Step 7 of 8 · `run_and_observe`: observe real tests and live UI (opt-in)

The static call graph is complete, while dynamic dispatch holes and runtime-wired UI buttons remain unproven. Running declared tests and pressing live app controls inside a container records what executes at runtime.

- **Input:** Step 2 snapshot, Step 4 `premap.json`, Step 6 `engine-edges.sqlite`, and the `run_commands` setting (`none` by default, `preselected`, or `chosen`).
- **Module:** [07 · `run_and_observe`](architecture/steps/07-run-and-observe.md) (`daodan/core/dynamic/`, `daodan/core/delegated_tasks/`, `commands.py`). Always runs project code inside the container.
- **Output:** `commands-box.json` and `dynamic-runs/offered.json` (always); observed edges in `engine-edges.sqlite`, `dynamic-runs/stages/stages.json`, and `observed-controls.json` (when enabled).
- **On failure (or when off):** Ends as `step.skipped` or logs the gap; the static graph stays intact.

### Substeps

| Substep | Where | What it does |
|---|---|---|
| **7.1 · Propose missing commands** | Host | Runs the `commands` task (`commands-box.json`) to confirm, correct, or add start and test commands (a stub record when no engine is set). |
| **7.2 · Plan runnable offers** | Host | Lists every test and app start option in `offered.json` without starting containers; stops here (`step.skipped`) when `run_commands="none"`, or `"chosen"` with no saved choice. |
| **7.3 · Preflight & start services** | Host + Container | Checks the execution cache and egress policy, starts the services the CI declares beside its tests (service containers, or the Compose services a CI step starts, such as `postgres:16`) in a shared pod, and runs declared pre-steps. |
| **7.4 · Run observed tests** | Container | Runs picked test commands under language call recorders and stores observed calls in `engine-edges.sqlite`. |
| **7.5 · Run CI Dockerfile tests** | Container | Builds test stages named by CI steps (`--target`) via BuildKit and saves results to `stages.json`. |
| **7.6 · Explore live UI** | Container | For web and webview apps, exercises controls with Playwright or WebKitGTK and saves `observed-controls.json`. For a supported Python desktop start, launches the selected command on a private X11 display and records when a top-level window becomes visible. |

For a Python desktop project, a launcher declared in `[project.gui-scripts]` is available with the delegate disabled. If the project only supplies source code, Stack Analyser can still record where a toolkit is imported. With `commands` configured, the delegate can use that evidence together with entry points, source files and documentation to propose the working directory and command. The user selects the proposal before execution. [Delegated command discovery](../daodan/core/delegated_tasks/README.md#il-compito-commands)

In `shop/`:
- Default (`none`): writes `pytest` (`api/`) and `pnpm run dev` (`web/`) to `offered.json` and skips execution.
- Enabled: runs `pytest` under the Python recorder to close dynamic Python holes (`postgres:16` starts beside it only where a CI step starts that Compose file), and clicks Next.js controls in Chromium to record live handlers.

---

## Step 8 of 8 · `assemble_graph`: join modules, routes, and gaps

The snapshot, modules, routes, compiler edges, and optional runtime edges are all on disk. One final host pass joins cross-module and HTTP edges, audits every blind spot, and marks the graph ready.

- **Input:** Snapshot, `modules.json`, `entry-points.json`, `engine-edges.sqlite`, and Step 7 results.
- **Module:** [08 · `assemble_graph`](architecture/steps/08-assemble-graph.md) (`AssembleGraph` in `pipeline/__init__.py`, `modules.ensure_graph`, `flows.py`, `http_wrappers.py`). Runs on the host without executing project code.
- **Output:** Inter-module `imports`, `calls` and `uses` edges in `modules.json`, the counts of the static HTTP-to-route links (the links themselves stay in the cache `flow-links.json`), the gap ledger, and the `graph.ready` event.
- **On failure:** Stops the run (sub-report errors are logged individually without discarding the graph).

### Substeps

| Substep | Where | What it does |
|---|---|---|
| **8.1 · Roll up module edges** | Host | Completes `modules.json` with module-to-module `imports`, `calls` and `uses` edges (`modules.ensure_graph`): `imports` from the resolved imports, `calls` from the lexical resolver overridden by the engine edge store. Step 7's `commands` task and any reader of the links make the same call before the step does. |
| **8.2 · Audit coverage gaps** | Host | Records per-language gaps for missing graphs (`no-graph`), unindexed files (`files-missing`), tests that did not run to their end (`tests-not-run`), files no test executed (`files-not-executed`), unobserved languages (`not-observed`), and static-vs-runtime conflicts (`observed-conflict`). |
| **8.3 · Mark seams & unserved languages** | Host | Flags languages without an indexer (`no-analyzer`) and cross-language boundaries (`not-joined`, such as Java/Kotlin or Python/C). |
| **8.4 · Join HTTP calls to routes** | Host | Matches HTTP client calls (and proven wrappers) to Step 5 routes by method and path, flagging unmatched calls as `routes-not-joined`. |
| **8.5 · Seal graph & report** | Host | Emits `graph.ready` (`graph.failed` when the module graph is not fresh) with language and UI states and marks `engine-report.json` `pipeline_complete`. |

In `shop/`:
- Connects `web/app/api/orders/route.ts::POST` to HTTP `POST /orders` and `api/orders/service.py::create_order`; emits `graph.ready`.

---

## Container isolation, firewall, and post-pipeline use

Steps 4–7 copy perimeter files, as a tar, into a disposable container ([Container & Egress](architecture/services/container-and-egress.md)). The engine is always and only Daodan's Kiri, never the user's Docker or Podman, by the owner's decision of 7 December 2026 ([`architettura.md`](specs/architettura.md), «Servizi comuni»). On Windows it is Kiri in a WSL 2 distribution of its own; on Linux as root it is Kiri in isolated namespaces of its own (`kiri_linux`, with `pivot_root`, a `daemon` cgroup leaf, and AppArmor/SELinux hosts kept as a gap until measured); on non-root Linux (`NO_KIRI_LINUX_USER`) and macOS (`NO_KIRI_HERE`) every step that runs the project's code ends in a gap until Kiri runs there. The internal network admits only Kiri 0.3.0 or later. Every phase that runs the project's code sits on an `--internal` network whose only way out is `egress_proxy`; image pulls go through the engine, outside the proxy.

The proxy opens port 443 to the registries of `package-managers.json` and to hosts a person approved in the App's Requests drawer; under MCP or CLI an unapproved host is refused. It does not inspect traffic inside an open tunnel. Untracked `.env` files never enter the container; tracked non-example `.env` files are read inside a `--network none` container to mask kept outputs and rewritten to placeholders in `/work` (`_named_copy`) before project code starts ([Secrets & Masking](architecture/services/secrets-and-masking.md)). Secretlint masks the prompts Daodan sends to a model engine, for the formats it recognises ([AI touchpoints](architecture/services/ai-touchpoints.md)).

After `graph.ready` ([08 · `assemble_graph`](architecture/steps/08-assemble-graph.md)), LLM passes optionally add digest-bound semantic cards (`cards.sqlite`) and store/route rules (`flow-rules.json`). The `.daodan` SQLite project files version revisions, manual edits, network approvals, and commands. `daodan app`, `daodan mcp` (up to 28 `codebase_map_*` tools, the `@expose` functions of `mcp_server.py`; `--allow-tools` narrows them), and `senior-review` query the finished graph directly.

---

## Where to go next

1. Inspect any single step or cross-cutting service contract in [`docs/architecture/README.md`](architecture/README.md), or any build tool's support level in [`docs/build-tools/README.md`](build-tools/README.md).
2. Open [`docs/daodan-pipeline-explainer.html`](daodan-pipeline-explainer.html) to run a simulated analysis interactively.
3. Browse every language reader, build adapter, SCIP version, and observer in [`docs/pipeline/`](pipeline/index.html).
