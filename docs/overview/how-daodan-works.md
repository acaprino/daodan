# How Daodan analyzes a codebase

[← What is Daodan](what-is-daodan.md) · [L1 · Overview 2 of 2](../README.md#l1--overview) · [The map model →](../concepts/map-model.md)

In the [example shop](what-is-daodan.md), the web app sends an order to a Python service. The web app knows
the address but never names the Python function. Daodan finds the connection by reading both sides of the request.

## The picture

1. **Find the pieces (steps 1–3).** Daodan finds the web and server files, reads their functions and calls,
   and identifies the tools the shop uses.
2. **Find both ends of the request (steps 4–6).** The web app sends `POST /orders`. The server registers
   `create_order` for that same method and path.
3. **Observe calls (step 7).** Daodan runs selected tests and apps in Kiri by default.
   You can [skip observation](safety-model.md#what-runs-by-default). Source alone is enough to match this route.
4. **Connect the pieces (step 8).** A single matching route links the web app to `create_order`. If several
   handlers tie and the deployment settings cannot distinguish them, Daodan records the alternatives in a gap.
5. **Check dependencies (step 9).** Daodan checks the versions it found against a local advisory catalog and
   reports the results separately.

**[Read the map →](../concepts/map-model.md)**

For a closer look at the analysis, use the diagram below or [follow the shop files step by step](#running-example-shop).

## The nine steps in detail

The [nine steps](../adr/2026-12-22-run-independent-checks-within-the-selected-analysis-steps.md) describe a full pass.
Discovery can check dependencies before the full pass, and a later pass can reuse fresh results.
Each step answers one question and writes its answer where later steps read it, instead of finding the same facts
again. Between steps 3 and 4 a plan picks the adapters that steps 4–7 run for this project.

Steps 1–3, 8 and 9 run on the host and execute nothing of the project. Steps 4–7 split their work. On the host, Daodan's
code reads files, plans and reads results. In Daodan's container run the tools those steps start: the project's build
tools, OWASP Noir, the compilers' indexers, the project's tests and its app. Everything that can execute the project's
code is on the container side. The container is a disposable Linux container on Daodan's own engine, Kiri, and its
only way out to the network is Daodan's egress proxy.

```mermaid
flowchart TD
  Repo(["Project folder"]) --> R13

  subgraph R13["Steps 1–3 · host only"]
    direction LR
    S1["1 · list_files<br/>files, languages"] --> S2["2 · read_code<br/>symbols, imports, calls"] --> S3["3 · recognize_stack<br/>tools, frameworks, services"]
  end

  R13 --> Plan(["Plan: CatalogRouter + pipeline.plan<br/>picks the adapters that match"])
  Plan --> P4

  subgraph P4["4 · find_modules"]
    direction LR
    H4["host: manifest readers,<br/>module graph, UI detection"] <--> C4["container: the build<br/>tools' own commands"]
  end
  subgraph P5["5 · link_calls"]
    direction LR
    H5["host: stage order,<br/>read indexes, coverage"] <--> C5["container: restores,<br/>SCIP indexers"]
  end
  subgraph P6["6 · find_entry_points"]
    direction LR
    H6["host: bind each route<br/>to its function"] <--> C6["container: OWASP Noir,<br/>framework tools"]
  end
  subgraph P7["7 · run_and_observe"]
    direction LR
    H7["host: commands task,<br/>list of offers"] <--> C7["container: selected tests,<br/>apps and UI exploration"]
  end
  P4 --> P5 --> P6 --> P7 --> R8

  subgraph R8["Step 8 · host only"]
    direction LR
    S8["8 · assemble_graph<br/>module edges, HTTP links, gaps"] --> Out[("Graph: the snapshot<br/>and the records beside it")]
  end

  R8 --> S9["9 · check_dependencies<br/>local catalog + recorded versions"] --> Report[("security.json")]
  P4 -.-> S9
  P5 -.-> S9

  classDef host fill:#eff6ff,stroke:#3b82f6,color:#1e3a8a
  classDef box fill:#f0fdf4,stroke:#16a34a,color:#14532d
  classDef plan fill:#fefce8,stroke:#ca8a04,color:#713f12
  class S1,S2,S3,H4,H5,H6,H7,S8,S9 host
  class C4,C5,C6,C7 box
  class Plan plan
```

Blue runs on the host and executes nothing of the project. Green runs in the container.

| Step | Id | Question | On the host | In the container | Main output | Architecture |
|---|---|---|---|---|---|---|
| 1 | `list_files` | Which files exist, in which language, and what is left out? | The whole step | — | The file inventory, copied into `manifest.sqlite` by step 2 | [01 · File inventory](../architecture/steps/01-list-files.md) |
| 2 | `read_code` | Which symbols, imports and call sites does each file hold? | The whole step | — | `manifest.sqlite`, the snapshot | [02 · Code reader](../architecture/steps/02-read-code.md) |
| 3 | `recognize_stack` | Which build tools, frameworks, libraries and services does the project declare? | The whole step | — | `stack.json` | [03 · Stack recognition](../architecture/steps/03-recognize-stack.md) |
| 4 | `find_modules` | Which modules, packages, toolchains and commands exist? | Manifest readers, the merge, the module graph, UI detection | The build tools' own commands | `premap.json`, `modules.json`, `technologies.json`, `ui.json` | [04 · Module discovery](../architecture/steps/04-find-modules.md) |
| 5 | `link_calls` | Which definition does each call reach? | Stage order, reading each index, the coverage check | Package restores and the SCIP indexers | `engine-edges.sqlite`, `engine-report.json` | [05 · Call resolution](../architecture/steps/05-link-calls.md) |
| 6 | `find_entry_points` | Where do requests and UI actions enter, and into which function? | Binding each route to its function | OWASP Noir and each framework's own tool | `entry-points.json` | [06 · Entry points](../architecture/steps/06-find-entry-points.md) |
| 7 | `run_and_observe` | What ran during tests or UI interactions? | Command discovery and planning | Selected tests, apps and UI exploration | Command plans and, when recorded, calls and `observed-controls.json` | [07 · Dynamic observation](../architecture/steps/07-run-and-observe.md) |
| 8 | `assemble_graph` | How do modules and routes connect, and what is still missing? | The whole step | — | Module edges in `modules.json`, the gaps, the event `graph.ready` | [08 · Graph assembly](../architecture/steps/08-assemble-graph.md) |
| 9 | `check_dependencies` | Which recorded versions match advisories, and which remain uncertain? | The whole step | — | `security.json` | [09 · Dependency security](../architecture/steps/09-check-dependencies.md) |

In the code, `pipeline.IDS` (`daodan/core/pipeline/__init__.py`) lists the nine ids. `snapshot.read_project` runs
steps 1 and 2 (`file_inventory.write`, then `snapshot.write_reading`) and publishes the snapshot. `pipeline.run` runs
the seven classes of `pipeline.STEPS` from `RecognizeStack` to `CheckDependencies`. Each class declares
its `INPUTS`, its `OUTPUTS`, `WITHOUT` (whether the run goes on when it fails) and `EXECUTES` (`no`, or `container`).
The run's events (`step.started`, `step.skipped`, `gap`, `graph.ready`, …) go to the journal `pipeline-events.jsonl`
beside the snapshot ([Pipeline orchestration](../architecture/services/pipeline-orchestration.md)).

---

## Five rules every step follows

1. **One job per step.** File listing never parses symbols, stack recognition never finds modules, and module
   discovery never resolves calls.
2. **One owner per fact.** A step reads the record an earlier step wrote instead of finding the fact again.
3. **Official tools first.** A step uses the language's, framework's or build tool's own parser, command or compiler,
   behind a thin adapter. Step 2 reads most languages with tree-sitter grammars and SQL and PL/SQL with declared regex
   readers ([ADR](../adr/2026-11-27-read-source-code-with-tree-sitter-except-sql-and-pl-sql.md)). Step 3 runs Daodan's
   [internal stack recognizer](../adr/2026-12-14-recognize-the-stack-from-the-inventory-with-daodans-internal-package.md), based on Specfy's `stack-analyser`.
   Step 6 reads backend routes with OWASP Noir, and step 5 resolves calls with the compilers' own indexers.
4. **Project code runs only in Daodan's container.** Build scripts, macros, framework CLIs, tests and the app never
   run on the host. Without a container, the step that needs one records a gap instead
   ([ADR](../adr/2026-12-11-run-project-code-only-in-daodans-container.md)).
5. **No silent drops.** Whatever is skipped, blocked or unresolved is written as a gap: a record of what Daodan could
   not do or establish, with its cause and, where there is one, a remedy. Two skips record no gap: a source the
   router does not select runs no command, and an app whose starts are offered and none is picked does not start.

The architecture index lists [where the code departs from these rules](../architecture/README.md#where-the-code-departs-from-the-contract).

---

## What depends on the machine and the settings

- **Platform.** The container runs on Windows, in a WSL 2 distribution of Daodan's own, and on Linux as root. On
  macOS and on Linux without root there is no container
  ([ADR](../adr/2026-12-07-use-only-daodans-own-kiri-as-the-container-engine.md)); the full list is in
  [Platforms without a container](../architecture/services/container-and-egress.md#platforms-without-a-container).
  There, the container side of steps 4–7 ends in gaps that say so, and the rest of the analysis runs.
- **Models are off by default.** With an [engine configured](getting-started.md), a model can classify
  the modules, say which one each Compose service starts and identify UI targets in step 4, and propose commands in step 7. Without an engine the analysis
  continues. UI detection records the gap `ui_model_unavailable`. See [AI touchpoints](../architecture/services/ai-touchpoints.md)
  for the inputs and results of each task.
- **Observation uses saved choices or the preselection.** [Skip tests and apps](safety-model.md#what-runs-by-default)
  before starting a pass. Build tools can still run in Kiri during preparation and indexing.

---

## Running example: `shop/`

Follow two files through the nine steps of an illustrative analysis.

```text
shop/
├── web/package.json              # Next.js + React + TypeScript (pnpm)
├── web/app/api/orders/route.ts   # POST /api/orders -> calls fetch("/orders")
├── api/pyproject.toml            # FastAPI + SQLAlchemy + pytest (uv)
├── api/uv.lock                   # resolved Python packages
├── api/orders/service.py         # create_order() -> writes to Postgres
├── docker-compose.yml            # postgres:16
├── .env                          # DATABASE_URL=postgres://...
└── node_modules/                 # installed dependencies
```

---

## Step 1 of 9 · `list_files`: list and classify project files

Nothing is indexed yet. Every later step needs one file list with known languages and without the noise of
`node_modules/`.

- **Input:** the target folder (`shop/`).
- **Where:** host only. Git runs with hooks and the file-system monitor turned off.
- **Code:** `file_inventory.write` (`file_inventory.py`, `tree_scope.py`, `source_files.py`) with the standalone
  [`daodan.formats`](../../daodan/formats/README.md) and [`daodan.secrets`](../../daodan/secrets/README.md).
- **Output:** one row per recorded file, `{path, size, mtime, raw_hash, language}`, and in the header `excluded` (a
  list of `{path, why}`) and `unread` (a count by GitHub Linguist's language name). The rows sit in a staged SQLite
  store beside the snapshot (`reading: "not-started"`) until step 2 copies them into `manifest.sqlite`.
- **On failure:** the run stops.

| Substep | What it does |
|---|---|
| **1.1 · Walk the perimeter** | Walks the folder once. It skips what Git ignores, dependency and build folders (`node_modules`, `dist`, `venv`, …) but those Git tracks a file in and Linguist does not call vendored, dot folders except those a reader or a scanner rule asks for, such as `.github`, `.config` and `.devcontainer` (`READ_DOT_DIRECTORIES`; of any other, only pip's requirements files that Git tracks), and links, which it never follows. |
| **1.2 · Keep the files somebody needs** | One register, `file-criteria.json`, says which files get a row and who needs each kind: the readers of Daodan (`Cargo.lock`, `gradlew`, `*.py`) and Stack Analyzer (`nginx.conf`, a Haskell `.hs`). It is written from what each of them declares, so a file two of them need is named once ([ADR](../adr/2026-12-30-collect-files-from-one-register-its-consumers-declare.md)). A file nothing of Daodan's parses gets its row with no language. No file is left out because its name suggests a secret: environment files such as `.env.local` get their row too ([ADR](../adr/2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)). |
| **1.3 · Detect languages** | Maps extensions to languages and settles ambiguous ones by content (`.ts`, `.sql`, `.h`). |
| **1.4 · Mark exclusions and unread files** | Lists vendored, generated, documentation and binary files under `excluded`, a note for later steps (step 2 still reads them). Counts under `unread` the files no reader reads. |
| **1.5 · Save the inventory** | Hashes each file (SHA-256) and writes its row. A file over 20 MB or that cannot be read gets no row and is listed as a gap (`file_too_large`, `file_unreadable`). |

In `shop/`:
- `node_modules/` is skipped.
- `.env` is recorded by its name, with no language; `daodan.secrets` names it an environment file.
- `web/app/api/orders/route.ts` is recorded as `typescript`, `api/orders/service.py` as `python`, each with its
  SHA-256 hash.

---

## Step 2 of 9 · `read_code`: parse symbols, imports, and call sites

Step 1 produced the file list and the languages. Later steps need function spans, imports and call sites, read from
syntax trees without running anything.

- **Input:** the step 1 inventory, and the previous snapshot when there is one.
- **Where:** host only; it parses and executes nothing.
- **Code:** `snapshot.write_reading` (`snapshot.py`, `languages/`, `resolution.py`, `semantic_store.py`).
- **Output:** the snapshot `manifest.sqlite`: symbols, imports, call sites, digests and parse coverage, published once
  with an atomic replace ([ADR](../adr/2026-12-11-publish-the-snapshot-once-after-two-staged-writes.md)). The caller
  then builds the BM25 full-text search index `retrieval.sqlite` beside it (`retrieval.ensure_index`).
- **On failure:** the run stops and any earlier snapshot stays as it was. A file that fails to parse is only that
  file's `parse-error`. A search index that fails is reported, and the snapshot stays usable.

| Substep | What it does |
|---|---|
| **2.1 · Reuse unchanged files** | Reuses a file's reading from the previous snapshot when its bytes, language and parser are the same. |
| **2.2 · Parse syntax trees** | Reads the 17 languages of `SUPPORTED_LANGUAGES` with Python's `ast`, tree-sitter, and dedicated stylesheet, markup and SQL readers. A tree-sitter reader keeps the facts around a syntax error (`partial` in `sem_coverage`); Python keeps the definitions closed before it. |
| **2.3 · C and C++ header context** | Reads C and C++ files after the others, with the headers they include. |
| **2.4 · Newer Python syntax** | A `.py` file that fails under Daodan's grammar, in a folder that declares a newer Python, is parsed again by a `uv`-managed interpreter outside the project, with no packages. |
| **2.5 · Imports and local links** | Resolves imports and links a call only where one binding is unambiguous ([ADR](../adr/2026-12-11-resolve-references-lexically-only-when-unambiguous.md)). Computes file PageRank on the import graph, a reading order of files ([ADR](../adr/2026-12-09-take-modules-from-the-build-and-pagerank-only-as-a-reading-order.md)), the import cycles and the symbol digests. |

In `shop/`:
- `route.ts` yields the symbol `POST` (lines 4–19) and an unresolved call site `fetch(...)` at line 11.
- `service.py` yields the symbol `create_order` (lines 8–24), which calls `session.add` and `session.commit`.

---

## Step 3 of 9 · `recognize_stack`: detect build tools, frameworks, and services

The files are read, while the ecosystems `shop/` uses are still unknown. Steps 4 and 6 need to know which build tools
and frameworks exist before they start any tool. Step 3 reads only the inventory
([ADR](../adr/2026-12-14-recognize-the-stack-from-the-inventory-with-daodans-internal-package.md)).

- **Input:** the step 1 inventory and its perimeter.
- **Where:** host only. The bundled recognizer runs on Daodan's pinned Node in its own folder and executes
  nothing of the project.
- **Code:** `RecognizeStack` (`stack_recognition.py`, `stack_analyser.py`, [`stack-analyzer/`](../../stack-analyzer/README.md),
  `daodan/data/service-registry.json`).
- **Output:** `stack.json`: the technologies `found`, each with its signs (file, line, source), `tools`, the build
  tools, and `lockfiles`, the exact releases that the lockfiles record.
- **On failure:** records the gap `checker_failed` and goes on; steps 4 and 6 then run every source.

| Substep | What it does |
|---|---|
| **3.1 · Check freshness** | Reuses a verified `stack.json` for the same inventory, registry, recognizer version and archive hash. |
| **3.2 · Scan the files** | Runs `stack-analyser` on a temporary copy of the files the inventory keeps, each checked against its inventory hash. It reads the lockfiles too, with its own readers and [OSV-SCALIBR's](../adr/2026-12-31-read-lockfiles-with-osv-scalibrs-readers.md): each release and, where the lockfile says it, whether production or only development needs it. |
| **3.3 · Scan service hosts** | Looks in the syntax trees, and in JSON and YAML values, for the hosts of known external services and records them as `mentioned`, never `declared`. |
| **3.4 · Name and save** | Maps each id through the service registry (name, category, type, site, mark; the ids of category `tool` are the `tools`) and writes `stack.json`. |

In `shop/`:
- Declared: `pnpm`, `nodejs`, `typescript`, `nextjs`, `react`, `uv`, `python`, `fastapi`, `sqlalchemy`, `pytest`,
  `docker`.
- Declared service: `postgresql`, from `docker-compose.yml`.
- Releases: those of `pnpm-lock.yaml` and `api/uv.lock`, before anything is installed.

---

## Between Step 3 and Step 4: dynamic subgraph composition

Steps 1–3 found the project's languages, build tools and frameworks. From those records Daodan composes the adapters
steps 4–7 run, instead of running every tool it owns. The plan is not a step: it is the function `plan` of
`pipeline.plan`, computed at each call and shown the same way in the App, MCP and the command line
([ADR](../adr/2026-11-25-compute-the-plan-on-each-call-and-share-it-across-surfaces.md)). The mechanics are in
[Pipeline orchestration](../architecture/services/pipeline-orchestration.md).

```mermaid
flowchart LR
  S3["Step 3<br/>stack.json"] --> Router["CatalogRouter"]
  Router --> S4["Step 4<br/>matching build tools"]
  Router --> S6["Step 6<br/>matching frameworks + Noir"]
  S12["Steps 1–2<br/>languages"] --> Plan["pipeline.plan"]
  Plan --> S5["Step 5<br/>matching indexers, lightest first"]
  Plan --> S7["Step 7<br/>matching observers, after step 5"]
```

1. **`CatalogRouter` (steps 4 and 6, `daodan/core/router.py`).** A source that `daodan/data/build-tools.json` (step 4) or
   `registry_build.READERS` (step 6) names runs only for a build tool or framework step 3 found. When step 3's tool did
   not run, or there is no stack record for this inventory, every source runs. A source neither catalog names always
   runs (Noir, Compose, CMake, Meson, Bazel, Make, sbt, .NET, …): it looks for its own files and ends `not_needed` when
   there are none.
2. **`pipeline.plan` (steps 5 and 7).** Pairs each language with its analyzer, lightest first by each adapter's memory
   floor `MIN_FREE` (1.5 GiB for stylesheets up to 8 GiB for Rust), and each observer with the analyzer of its
   languages ([ADR](../adr/2026-12-11-run-analyzers-lightest-first-and-stop-heavier-ones-after-an-out-of-memory.md)).
3. **Explicit gaps.** A language with no analyzer is the gap `no-analyzer`, one with no observer `no-observer`. A node
   whose need failed does not start, and the plan shows it `not_possible` with the cause.

For `shop/`:
- Step 4 runs the `npm*` sources and `tsc` (for `pnpm`, `nodejs`, `typescript`) and `uv`, `requirements`, `uv-pip`,
  `tox` and `python-tests` (for `python`, `uv`). It drops the sources of Cargo, Gradle, Maven and Go. Ungated sources
  such as `compose`, CMake and .NET run and end `not_needed` where they find none of their files.
- Step 6 runs the Next.js source and Noir; it skips Angular, Astro, Nuxt, React Router and SvelteKit.
- Step 5 schedules `scip-python` (1.9 GiB) and then `scip-typescript` (3 GiB); it skips JVM, Rust, Go, C# and C/C++.

---

## Step 4 of 9 · `find_modules`: build the module and command model

The router chose the build adapters for `shop/`. Steps 5–7 need the workspace boundaries, the toolchains, the restored
packages and the test and start commands. Step 4 asks the build tools for them
([ADR](../adr/2026-12-13-collect-dependencies-during-module-discovery-and-indexing.md)).

- **Input:** the step 1 inventory and `stack.json`.
- **Where:** host readers first; then, in the container, each selected build tool's own commands.
- **Code:** `FindModules` (`daodan/core/premap/`, `modules.py`, `technologies.py`, `ui_context.py`).
- **Output:** `premap.json`, the pre-map: what the build tools say about the project (units, toolchains, package
  graphs, commands, profiles, CI services) before any call is resolved. `modules.json` holds the module structure,
  `technologies.json` the stack of each module, and `ui.json` the interfaces `daodan.ui` detects (a stub without a
  model). `runnable-box.json` holds [what a model says each module is](../architecture/steps/04-find-modules.md#contract), and
  `compose-services-box.json` [which module each Compose service starts](../architecture/steps/04-find-modules.md#which-module-each-compose-service-starts-compose_services).
- **On failure:** the run stops when the module graph or the pre-map fails. It records the cause and goes on when
  `technologies.json`, `ui.json` or a question to the model fails.

| Substep | Where | What it does |
|---|---|---|
| **4.1 · Module skeleton** | Host | Finds the module roots and boundaries from the manifests in the inventory. |
| **4.2 · Choose the sources** | Host | Keeps the sources the router selects (`premap._chosen`). |
| **4.3 · Read the manifests** | Host | Runs the readers: lockfiles, test and start configuration, toolchains. |
| **4.4 · Ask the build tools** | Container | Runs each selected build tool's own command in a disposable container (Cargo, Go, uv, Poetry, npm, tsc, Gradle, Maven, CMake, .NET, Compose, …; see the [build tool cards](../reference/build-tools/README.md)). |
| **4.5 · Merge the facts** | Host | Keeps declarations in `packages` and native resolutions in `package_graphs`. For conflicting fields it uses the source rank (`model` > `reader` > `scanner`) and keeps the alternatives in `conflicts`. |
| **4.6 · Modules, technologies, interfaces** | Host | Updates `modules.json`, attaches step 3's technologies to each module (`technologies.json`) and caches the detected interfaces (`ui.json`). |

In `shop/`:
- Module `web`: kind `npm-package`, start command `pnpm run dev` on the surface `web`, stack Next.js, React,
  TypeScript.
- Module `api`: kind `python-package`, the registries of `uv.lock`, test command `pytest`, stack FastAPI,
  SQLAlchemy.

---

## Step 5 of 9 · `link_calls`: resolve call targets with compilers

Step 2 recorded the call sites and step 4 the build units and toolchains, but typed, overloaded and cross-file calls
are still unresolved. Each language's SCIP indexer, built on the compiler's own analysis, writes an index in SCIP
(Sourcegraph's code-intelligence format), and Daodan reads it into a proven call graph
([ADR](../adr/2026-11-27-resolve-calls-through-one-evidence-model-over-scip-indexes.md)).

- **Input:** the snapshot and `premap.json`.
- **Where:** all nine analyzers run in the container (`NEEDS_CONTAINER`). The host orders the stages and reads what
  they return.
- **Code:** `LinkCalls` (`resolve_edges.run_pass`; `daodan/core/indexers/`, `engine_pass.py`, `code_graph.py`).
- **Output:** `engine-edges.sqlite` and `engine-report.json`: proven `confirmed` edges, `uncertain` candidates,
  `externals` (symbols of packages outside the project) and holes. A hole is a call site no analyzer resolved, with
  its class.
- **On failure:** a failed stage leaves the other languages as they are. An out-of-memory stops the heavier stages
  still to run and keeps the lighter ones already done. When the step itself fails, step 6 (`find_entry_points`) still
  runs if selected, then the run stops.

Step 4 may already have the full dependency graph for a workspace. Step 5 still asks the build tools to
prepare the selected target. The index can identify a package behind a call even if the build selected it
indirectly. The edge store keeps the reference. The pre-map retains the original declarations and resolutions.

| Substep | Where | What it does |
|---|---|---|
| **5.1 · Order the stages** | Host | Checks that step 2 read the files, skips the analyzers whose results are fresh, and orders the rest lightest first. |
| **5.2 · Prepare the environments** | Container | Restores the packages and compiler inputs of each language (for Python, a wheel-only virtual environment built by `python_prep.py`; for TypeScript, the lockfile and the `@types` packages; or the build tool's restore). |
| **5.3 · Run the indexers** | Container | Runs each SCIP indexer, or the stylesheet graph, under memory guards. |
| **5.4 · Follow each call** | Host and container | Follows every step 2 call site to a project function, an external symbol, a project value or a dead end, which is a hole with its class (`call-result`, `element`, `super-call`, `computed-callee`, …). Type checkers, in the container, give the cause of unbound calls. |
| **5.5 · Check coverage and save** | Host | Checks per language that sites = answered + holes (a violation fails the stage) and writes `engine-edges.sqlite` and `engine-report.json`. |

In `shop/`:
- `scip-python` resolves `session.add` and `session.commit` in `create_order` to the external `sqlalchemy` and links
  the internal Python helpers.
- `scip-typescript` resolves `fetch("/orders", {method: "POST"})` in `route.ts::POST` to the external `fetch`; the
  links later read it as an HTTP call through the table `daodan/data/http-clients.json`.

---

## Step 6 of 9 · `find_entry_points`: find routes and UI entry handlers

Modules, toolchains and functions are known. Step 6 finds where external requests or clicks enter the code and binds
each entry to a function of the snapshot
([ADR](../adr/2026-11-25-find-entry-points-with-framework-tools-first-and-noir-everywhere.md)).

- **Input:** the inventory, the snapshot, `stack.json` and `premap.json`.
- **Where:** Noir and the framework tools in the container; the binding on the host.
- **Code:** `FindEntryPoints` (`entry_points.ensure`, then `entry_points.bound`; `daodan/core/entry_points/`,
  `binder.py`).
- **Output:** `entry-points.json` (`framework_entries`, `noir_entries`, the `bound` links to functions, `gaps`).
- **On failure:** records the cause and goes on; the steps after it go on without routes.

| Substep | Where | What it does |
|---|---|---|
| **6.1 · Check freshness and route** | Host | Skips the step when its record is fresh; otherwise keeps the framework sources the router selects. Noir always runs. |
| **6.2 · Scan backend routes** | Container | Runs OWASP Noir, a scanner that reads routes from backend source without running it, for `noir_entries`. |
| **6.3 · Ask the framework tools** | Container | Runs each detected framework's own tool (Next.js, React Router, Nuxt, SvelteKit, Angular, Astro) for `framework_entries`. |
| **6.4 · Bind routes to functions** | Host | Once the snapshot is read, binds each route to its step 2 function (by module export, or by handler name and `file:line`) and writes `entry-points.json`. |
| **6.5 · UI and handler queries** | Host | Not run by the step: when the links are made (step 8, and every later read of the flows), `entries.py` reads JSX, Vue, Svelte and decorator handlers from the syntax trees with the queries of `entry-queries.json`, takes the template events Angular's and Astro's own compilers read, and unites Noir's routes with the frameworks' (`entry_points.one_entry`). |

In `shop/`:
- Next.js's own list of routes and `binder.py` bind `POST /api/orders` to `web/app/api/orders/route.ts::POST`.
- Noir and `binder.py` bind `POST /orders` to `api/orders/service.py::create_order`.

---

## Step 7 of 9 · `run_and_observe`: observe real tests and live UI

Static analysis can miss calls through dynamic dispatch and handlers wired at runtime.
Running the declared tests and pressing the app's controls in the container records what executes
([ADR](../adr/2026-11-28-observe-calls-with-exact-recorders-injected-through-the-environment.md)).

- **Input:** the snapshot, `premap.json`, `technologies.json`, `modules.json`, `entry-points.json`,
  `engine-edges.sqlite`, and `run_commands` set to `none` (skip tests and apps), `preselected` (each slot's preselected command)
  or `chosen` (the default, using the local choices or the preselection if none were saved).
- **Where:** the `commands` task and the planning on the host; every test, app and browser in the container.
- **Code:** `RunAndObserve` (`dynamic.run`; `daodan/core/dynamic/`,
  [`daodan/core/delegated_tasks/`](../../daodan/core/delegated_tasks/README.md), `commands.py`).
- **Output:** always `commands-box.json`, `dynamic-runs/offered.json` and `dynamic-runs/base.json` (the base plan).
  When it runs: observed edges in `engine-edges.sqlite`, `dynamic-runs/stages/stages.json` and
  `observed-controls.json`.
- **On failure, or when off:** the step ends as `step.skipped` or records the gap, and the static graph stays as it
  is.

| Substep | Where | What it does |
|---|---|---|
| **7.1 · Propose commands** | Host | Runs the `commands` task (`commands-box.json`), which checks, corrects or adds start and test commands; a stub record when no engine is set. A proposed command (`proposto`, proposed) is never preselected: it runs only when the person picks or confirms it in the App ([ADR](../adr/2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md)). |
| **7.2 · List the offers** | Host | Writes every test and start option to `offered.json`, and what the project's declarations preselect as a plan to `base.json`, without starting a container. Stops here (`step.skipped`) with `run_commands="none"`. |
| **7.3 · Preflight and services** | Host and container | Checks the execution cache and the network approvals, starts the services the CI declares beside its tests (service containers, or the Compose services a CI step starts, such as `postgres:16`) in a shared pod, and runs the CI steps that come before the tests. |
| **7.4 · Run the tests** | Container | Runs the picked test commands under each language's call recorder and stores the observed calls in `engine-edges.sqlite`. |
| **7.5 · Build CI test stages** | Container | Builds the Dockerfile stages a CI step names as tests (`--target`) with BuildKit and saves the results to `stages.json`. |
| **7.6 · Explore the live UI** | Container | Playwright drives web pages and Electron. Tauri uses WebKitGTK's inspector. On a private Linux display, [desktop readers](../architecture/services/desktop-windows.md#readers) can operate controls exposed through Tk or AT-SPI. A window can open without exposing controls. |

In `shop/`:
- With no saved selection, the default can run `pytest` in `api/` under the Python recorder and start
  `pnpm run dev` in `web/` to explore the Next.js app in Chromium.
- With `none`, step 7 lists those commands in `offered.json` and runs neither.
- [Read the evidence](../concepts/gaps.md#what-can-i-conclude) to distinguish a recorded call from a completed order.

---

## Step 8 of 9 · `assemble_graph`: join modules, routes, and gaps

The snapshot, modules, routes, compiler edges and any observed edges are on disk. One last pass on the host joins
module and HTTP edges, records every blind spot and marks the graph ready. The step keeps no record of its own
([ADR](../adr/2026-12-22-run-independent-checks-within-the-selected-analysis-steps.md)).

- **Input:** the snapshot, `modules.json`, `entry-points.json`, `engine-edges.sqlite` and step 7's results.
- **Where:** host only.
- **Code:** `AssembleGraph` (`modules.ensure_graph`, `flows.cached_links`; `flows.py`, `http_wrappers.py`).
- **Output:** the `imports`, `calls` and `uses` edges between modules in `modules.json`; the counts of the static
  HTTP-to-route links (the links stay in the cache `flow-links.json`); the gaps; the event `graph.ready`.
- **On failure:** a report that cannot be read becomes a gap and the rest of the graph stays. When the module graph
  is not fresh the step ends with `graph.failed`.

| Substep | What it does |
|---|---|
| **8.1 · Module edges** | Completes `modules.json` with the module-to-module `imports`, `calls` and `uses` edges (`modules.ensure_graph`): `imports` from the resolved imports, `calls` from the lexical resolver, overridden by step 5's edges. |
| **8.2 · Coverage gaps** | Records per language: no graph (`no-graph`), files not in the index (`files-missing`), tests that did not run to their end (`tests-not-run`), files no test executed (`files-not-executed`), no observed edge (`not-observed`) and observed edges that contradict a proven one (`observed-conflict`). |
| **8.3 · Unserved languages and seams** | Records languages without an analyzer (`no-analyzer`) and pairs of languages indexed apart that call each other, such as Java and Kotlin or Python and C (`not-joined`, [ADR](../adr/2026-12-11-report-separately-indexed-language-pairs-as-not-joined.md)). |
| **8.4 · Join HTTP calls to routes** | Matches HTTP client calls, and the wrappers proven to make them, to step 6's routes by method and path ([ADR](../adr/2026-11-27-join-flow-links-only-on-a-shared-literal-key.md)). The calls no single route answers are the gap `routes-not-joined`. |
| **8.5 · Seal the graph** | Emits `graph.ready` (`graph.failed` when the module graph is not fresh) with each language's state. The runner marks `engine-report.json` `pipeline_complete` after the selected steps finish. |

In `shop/`:
- Connects `web/app/api/orders/route.ts::POST` through HTTP `POST /orders` to `api/orders/service.py::create_order`
  and emits `graph.ready`.

---

## Step 9 of 9 · `check_dependencies` · dependency security

Daodan checks the releases selected in the build model, the lockfiles and installed packages recorded by Kiri
or the Python indexer. The check also uses external packages identified at indexed reference sites.
A test run is optional. For example, if Kiri recorded `lib-ciao@20.1.7` and `latest`
now points to `20.1.8`, the report still checks the installed `20.1.7`. A declaration such as `^20.1.0` alone
can only yield a possible match.

The App shows coverage and alerts under **Sicurezza dipendenze**. Choose **Ricontrolla dipendenze**
to search all current results by package, advisory or file and inspect the source dates. The saved report is `security.json` beside
the snapshot. See [step 9](../architecture/steps/09-check-dependencies.md) and the
[catalog setup](../architecture/services/security.md).

---

## The container and the network

Steps 4–7 copy the project's files, those Git tracks and those the perimeter walks, into a disposable container on
Daodan's own pinned Kiri ([Container & Egress](../architecture/services/container-and-egress.md)). Every phase that
runs the project's code reaches the network only through the egress proxy. Private environment files start
with placeholders. For an approved command, Kiri can supply selected keys in the file, the process or both.
An app's private start values arrive after its build and tests. The original files stay unchanged.
See [Project settings in Kiri](../reference/configuration.md#project-settings-in-kiri) and the
[safety model](safety-model.md#secrets) for what the secret check reads and what can still appear in outputs.

---

## How an analysis is started, and where its results live

The same steps run from four entry points. Each runs steps 1–4, 6 and 9 in its own process. Steps 5 and 7–9 run in the engine
pass (`engine_pass.ensure_edges`): a detached process that runs the whole pipeline, skips what is fresh, and adds each
language's edges as its stage ends.

| Entry point | Project | Steps 1–4, 6 and 9, in the calling process | Steps 5 and 7–9 |
|---|---|---|---|
| `daodan snapshot write PROJECT --out OUT/manifest.sqlite` | A local folder | Fast discovery by default. Standalone `--no-engine` keeps the selected build and route tools in discovery | Engine pass unless `--no-engine` is set, including deferred build and route tools |
| MCP: `codebase_map_create_run` of `daodan mcp --project DIR` | A local folder | Fast discovery | Engine pass unless `engine=false`, including deferred build and route tools |
| The App: `daodan app` | A public GitHub repository and branch, cloned shallowly into the App's work folder | As MCP | Engine pass; a pass the person starts again runs what they chose (`chosen`) |
| After an edit: `daodan mcp --hook`, the Codebase Map plugin's PostToolUse hook | The project of the published MCP run | Fast discovery, reusing unchanged files | Engine pass |

A fast scan uses the host readers for steps 3, 4 and 6 and then checks dependencies offline. The container commands of steps 4 and 6 are left `not_run`,
with the gap `model_not_run`, until the engine pass runs them.

- **Where the records live.** Every record of a run sits beside its snapshot `manifest.sqlite`, with the event
  journal `pipeline-events.jsonl`. The MCP server keeps its runs under `.daodan/map/runs/<run-id>/` in the project
  folder by default (`--store` names another). The App keeps them beside its checkout, never inside it.
- **Running again.** Given the previous snapshot (the hook's refresh, `snapshot write --reuse`), step 2 reuses the
  reading of files whose bytes did not change; a new MCP or App run reads every file. Steps 3, 4 and 6 are skipped when their
  records are fresh. Step 5 skips fresh analyzers and reuses cached indexes whose inputs did not change. Step 7 reuses
  test runs that reached their end without an environmental failure
  ([ADR](../adr/2026-12-22-retry-observation-failures-caused-by-the-environment.md)). Steps 8 and 9 run whenever selected.

---

## After the pipeline

- **Map.** When the engine pass ends fresh and the App has a model engine configured, the App asks it for the
  project's link rules (`flow-rules.json`), for example where a store is written or read (`scrive`, `legge`: writes,
  reads) and where a route is called or offered (`rotta`, `offre`). Daodan applies the rules to the snapshot, so the
  same snapshot and rules always give the same links, which connect writers to readers and callers to routes; flows
  follow those links from an entry point, such as a route or a UI control. The App then maps the system. With or
  without an engine, it records the graph, mapped or not, in the repository's project file `project.daodan`: an
  SQLite file beside the checkouts that also keeps the names and descriptions a person edits, the network answers and
  the commands ([ADR](../adr/2026-11-28-keep-each-repositorys-map-and-history-in-one-sqlite-daodan-file.md)).
- **Ask.** A coding agent queries the map through the [MCP tools](../reference/mcp-tools.md#server).
  An agent can use `codebase_map_search` (entity ids, paths and line
  spans), `codebase_map_read` (hash-verified source), `codebase_map_outline`, `codebase_map_modules` and
  `codebase_map_edit_impact`. The Codebase Map plugin's agents can add semantic cards (`cards.sqlite`, written with
  `daodan snapshot meta-upsert`; the MCP server only reads them): a model's reading of one symbol (purpose, contracts,
  side effects) that carries the digests of the symbol it was written for, so a card whose symbol changed reads as
  stale.
- **Review.** The [`senior-review`](../../plugins/senior-review/README.md) plugin reviews files, a diff, a pull
  request, a document or a request in words, on a finished map run of the whole project. How it composes reviewers,
  anchors findings and verifies them is in its README.

---

## Where to go next

In the shop, the web app and the server share a route. Follow that connection on the map to see which
steps have evidence and where a trace can stop.

For implementation details, see the [architecture index](../architecture/README.md),
[graph algorithms](../architecture/algorithms.md#graph-algorithms) and
[syntax tree walks](../architecture/algorithms.md#syntax-tree-walks). For a specific technology, open the
[build tool cards](../reference/build-tools/README.md) or the [pipeline catalog](../pipeline/index.html).

---

[Reading guide](../README.md#l1--overview) · [What do the map's arrows mean? →](../concepts/map-model.md)
