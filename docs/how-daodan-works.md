# How Daodan analyzes a codebase

Point Daodan at a local folder (`daodan app`, `daodan mcp`, or `daodan snapshot write`): eight separate modules run in sequence to turn raw files into a verifiable code graph (`.daodan`).

- Interactive simulator: [`docs/daodan-pipeline-explainer.html`](daodan-pipeline-explainer.html) · Tool & version tree: [`docs/pipeline/`](pipeline/index.html)
- Module technical specs: [`docs/modules/README.md`](modules/README.md) · Architecture contract: [`docs/specs/architettura.md`](specs/architettura.md)

---

## Five rules every module follows

1. **One job per module.** File listing never parses symbols; stack recognition never finds modules; module discovery never resolves calls.
2. **One owner per fact.** Every step reads the record written by an earlier step instead of rediscovering it.
3. **Official tools only.** Each step runs the language's or framework's own parser, build tool, or compiler behind a thin adapter.
4. **Project code runs only in Daodan's container.** Build scripts, macros, framework CLIs, tests, and apps never run on the host.
5. **No silent drops.** Anything skipped, blocked, or unresolved is written as a gap with cause and remedy.

---

## The 8-step pipeline

```mermaid
flowchart LR
  Repo[/Local Repo/] --> S1["1. list_files"] --> S2["2. read_code"] --> S3["3. recognize_stack"]
  S3 -. "CatalogRouter" .-> S4["4. find_modules"]
  S2 -. "pipeline.plan" .-> S6["6. link_calls"]
  S3 --> S4 --> S5["5. find_entry_points"] --> S6 --> S7["7. run_and_observe"] --> S8["8. assemble_graph"] --> Out[(Graph & .daodan)]
```

| Step | ID | Question answered | Runs project code | Output | Module spec |
|---|---|---|---|---|---|
| 1/8 | `list_files` | Which files exist, in what language, and what stays out? | No (host) | Inventory rows in `manifest.sqlite` | [01 · File Inventory](modules/01-file-inventory.md) · [`daodan.formats`](../daodan/formats/README.md) |
| 2/8 | `read_code` | What symbols, imports, and call sites are in each file? | No (host) | Full `manifest.sqlite` (then `retrieval.sqlite`, built by the caller) | [02 · Code Reader](modules/02-code-reader.md) |
| 3/8 | `recognize_stack` | Which build tools, frameworks, libraries, and services are declared? | No (host, pinned Node) | `stack.json` | [03 · Stack Recognition](modules/03-stack-recognition.md) |
| 4/8 | `find_modules` | What modules, packages, and test/start commands exist? | Container | `premap.json`, `modules.json`, `technologies.json`, `ui.json` | [04 · Module Discovery](modules/04-module-discovery.md) |
| 5/8 | `find_entry_points` | Where do HTTP requests and UI actions enter, and into which function? | Container | `entry-points.json` | [05 · Entry Points](modules/05-entry-points.md) |
| 6/8 | `link_calls` | Which target definition does each call reach? | Container | `engine-edges.sqlite` | [06 · Call Resolution](modules/06-call-resolution.md) |
| 7/8 | `run_and_observe` | What gets called when tests run or UI controls are pressed? | Container (opt-in) | Observed edges and `observed-controls.json` | [07 · Dynamic Observation](modules/07-dynamic-observation.md) |
| 8/8 | `assemble_graph` | How do modules and routes connect, and what is still missing? | No (host) | Module edges in `modules.json`, the gap ledger and `graph.ready` (the links stay in the cache `flow-links.json`) | [08 · Graph Assembly](modules/08-graph-assembly.md) |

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
- **Module:** [01 · File Inventory](modules/01-file-inventory.md) (`file_inventory.py`, `tree_scope.py`, `source_files.py`) and standalone [`daodan.formats`](../daodan/formats/README.md). Runs on the host without executing project code.
- **Output:** Inventory rows `{path, size, mtime, raw_hash, language}`, plus the header's `excluded` (a list of `{path, why}`) and `unread` (a count by Linguist name) in `manifest.sqlite`.
- **On failure:** Stops the run.

1. Walk `shop/` once. Skip Git-ignored paths, `node_modules`, `dist`, `venv`, dot-folders (except `.github/` and `.maestro/`), and symlinks; disable Git hooks and fsmonitor on every host `git` call.
2. Quarantine secret filenames (`.env`, private keys) as `forbidden` by name alone without opening them; a file whose name only speaks of secrets (`*secret*`, `*credential*`) is scanned and kept out only when it holds a generated value.
3. Classify extensions and ambiguous files (`.ts` XML vs TypeScript, `.sql` vs PL/SQL, `.h` C vs C++ vs Objective-C) through [`daodan.formats`](../daodan/formats/README.md) and static GitHub Linguist YAML data.

In `shop/`:
- `node_modules/` is skipped; `.env` is marked `forbidden` and never opened.
- `web/app/api/orders/route.ts` is recorded as `typescript` with its SHA-256 hash.
- `api/orders/service.py` is recorded as `python` with its SHA-256 hash.

---

## Step 2 of 8 · `read_code`: parse symbols, imports, and call sites

Step 1 produced the clean file list and language tags. Later steps need exact function spans, imports, and call sites extracted from syntax trees without running code.

- **Input:** Step 1 file inventory.
- **Module:** [02 · Code Reader](modules/02-code-reader.md) (`snapshot.py`, `languages/`, `resolution.py`, `retrieval.py`). Runs on the host without executing project code.
- **Output:** Atomic `manifest.sqlite` (symbols, digests, imports, call sites, parse coverage); the caller then builds the BM25 search index `retrieval.sqlite` beside it (`retrieval.ensure_index`).
- **On failure:** Stops the run (any prior snapshot stays intact); one file that fails to parse is only that file's `parse-error`, and a failed search index leaves the snapshot usable.

1. Read each file in Step 1's order and language using Python `ast`, `tree-sitter`, or the regex readers of SQL and PL/SQL (17 languages total; C and C++ are parsed once their include context is known; a file with syntax errors is a `parse-error` that keeps the facts outside its `ERROR` spans, `partial` in `sem_coverage`).
2. Link local imports and calls lexically (`resolution.py`) only when a name has a single unambiguous target under one of its lexical rules (none infers a type); leave overloaded or typed calls open for Step 6.
3. Two digests are derived from the store: `inventory_digest` (files and languages; Steps 3–5 compute it and bind their records to it) and `logical_digest` (header and file entries, stored in the snapshot; used by Step 6 and search).

In `shop/`:
- `route.ts` yields symbol `POST` (lines 4–19) and an unresolved call site `fetch(...)` at line 11.
- `service.py` yields symbol `create_order` (lines 8–24), which calls `session.add` and `session.commit`.

---

## Step 3 of 8 · `recognize_stack`: detect build tools, frameworks, and services

Files and syntax trees are saved, while the ecosystems `shop/` uses are still unknown. Steps 4 and 5 must know which build tools and frameworks exist before launching any container tool.

- **Input:** Step 1 file inventory and exclusion perimeter.
- **Module:** [03 · Stack Recognition](modules/03-stack-recognition.md) (`stack_recognition.py`, `stack_analyser.py`, `registry_hosts.py`, `service-registry.json`). Runs on the host on Daodan's pinned Node (`v22.23.4`) without executing project code.
- **Output:** `stack.json` (`found` technologies with file and line evidence signs, plus the `tools` build-tool list).
- **On failure:** Logs `checker_failed` with a remedy and continues.

1. Run [`acaprino/stack-analyzer-daodan`](https://github.com/acaprino/stack-analyzer-daodan) (`1.27.6-daodan.9`, an expanded fork of Specfy's `stack-analyser` verified by SHA-256) in a clean temporary folder outside the project.
2. Scan URLs in syntax trees (`registry_hosts.py`) to mark referenced external service hosts as `mentioned` (never `declared`).
3. Map IDs against pure-data metadata in `service-registry.json` (names, categories, marks, and UI surfaces, with no detection `if`s in Python).

In `shop/`:
- Declared tools and frameworks: `pnpm`, `nodejs`, `typescript`, `nextjs`, `react`, `uv`, `python`, `fastapi`, `sqlalchemy`, `pytest`, `docker`.
- Declared service: `postgresql` (from `docker-compose.yml`).

---

## Between Step 3 and Step 4: dynamic subgraph composition

Steps 1–3 identified the project's languages, build tools, and frameworks without running project code. From those records, Daodan composes the exact adapter subgraph for Steps 4–7 instead of running every tool it owns.

- **Module:** [Dynamic Planner & Router](modules/dynamic-planner.md) (`daodan/core/router.py`, `daodan/core/pipeline/plan.py`, `daodan/core/pipeline/__init__.py`).

```mermaid
flowchart TD
  S12["Steps 1–2: Languages"] --> Plan["pipeline.plan()"]
  S3["Step 3: stack.json"] --> Router["CatalogRouter"]
  Router -->|"build-tools.json"| S4["Step 4: only matching build tools"]
  Router -->|"READERS"| S5["Step 5: only matching framework tools + Noir"]
  Plan -->|"sorted by MIN_FREE RAM"| S6["Step 6: only matching SCIP / CSS resolvers"]
  Plan -->|"needs resolver done"| S7["Step 7: only matching test / app observers"]
```

1. `CatalogRouter` gates Steps 4 and 5: `build-tools.json` enables the 13 pre-map sources it names only for a matching build tool in Step 4, and `registry_build.READERS` enables only matching framework introspectors in Step 5. A source neither catalog names always passes through (Noir, Compose, and also CMake, Meson, Bazel, Make, sbt and .NET): it looks for its own files and ends `not_needed` when there are none.
2. `pipeline.plan` builds the Step 6 to Step 7 DAG: it pairs each parsed language with its compiler indexer (sorted from lowest to highest RAM floor via `MIN_FREE`, from 1.5 GiB CSS up to 8 GiB Rust) and sets each runtime observer to wait on its language's resolver.
3. Missing adapters become explicit gaps: languages without an indexer emit `no-analyzer`, languages without a test recorder emit `no-observer`, and failed upstream nodes mark dependents `not_possible` (`plan.blocked`).

Subgraph composed for `shop/`:
- Step 4 runs `npm*`, `tsc`, `python*`, `uv`, and `compose`; the router drops Cargo, Gradle, Maven and Go, while ungated sources such as CMake and .NET pass through and end `not_needed`.
- Step 5 runs `nextjs` and `noir`; it skips Angular, Astro, Nuxt, and SvelteKit.
- Step 6 schedules `scip-python` (1.9 GiB) followed by `scip-typescript` (3 GiB); it skips JVM, Rust, Go, C#, and C/C++.

---

## Step 4 of 8 · `find_modules`: build the module and command model

`CatalogRouter` selected the matching build adapters for `shop/`. Steps 5–7 need workspace boundaries, toolchains, restored packages, and runnable test and start commands.

- **Input:** Step 1 inventory and Step 3 `stack.json`.
- **Module:** [04 · Module Discovery](modules/04-module-discovery.md) (`daodan/core/premap/`, `modules.py`, `technologies.py`). Runs host readers first, then build tools inside the container.
- **Output:** `premap.json` (units, toolchains, package graphs, commands, CI services), `modules.json` (module structure), `technologies.json` (per-module stack), and `ui.json` (what `daodan.ui` detects of the project's interfaces: a stub with the gap `ui_model_unavailable` unless a model is configured).
- **On failure:** Stops if the module graph or the pre-map fails; logs and continues if `technologies.json` fails.

1. Run the sources that have no commands on the host (`npm_lock`, `python_build`, `requirements`, and others) to read declared toolchains and scripts without executing project code.
2. Run selected build-tool commands inside the container (`npm query`, `tsc --showConfig`, `uv`, `docker compose config`), merge facts by rank (`model > reader > scanner`), and save disagreements in `conflicts`.
3. Sync `modules.json` with pre-map units and attach Step 3's technologies to each owning module (`technologies.json`).

In `shop/`:
- Module `web`: `npm-package`, start script `pnpm run dev` on surface `web`, stack Next.js, React, TS.
- Module `api`: `python-project`, `uv.lock` package graph, test command `pytest`, stack FastAPI, SQLAlchemy.

---

## Step 5 of 8 · `find_entry_points`: find routes and UI entry handlers

Modules, toolchains, and snapshot functions are in place. Next, Daodan finds where external requests or clicks enter the code and binds each entry to a snapshot function.

- **Input:** Step 1 inventory, Step 2 snapshot, Step 3 `stack.json`, and Step 4 `premap.json`.
- **Module:** [05 · Entry Points](modules/05-entry-points.md) (`daodan/core/entry_points/`, `binder.py`). Runs framework tools and Noir inside the container.
- **Output:** `entry-points.json` (`framework_entries`, `noir_entries`, `bound` symbol links, `gaps`).
- **On failure:** Logs the cause and continues (Step 6 does not need routes).

1. Run OWASP Noir across backend code and the gated framework introspectors (`next typegen`, `react-router routes`, `nuxt prepare`, `svelte-kit sync`, Angular/Astro compilers) in the container; each source's rows stay apart in the record.
2. Once the snapshot is read, bind each route (`binder.py`) to its Step 2 function via module export, or matching `handler` and `file:line`.
3. Not in the step today: the host tree-sitter queries (`entries.py`, `entry-queries.json`) for JSX, Vue and Svelte event attributes and decorators, and the union of Noir's routes with the frameworks' (`entry_points.one_entry`), both run when the links are made (Step 8 and every later read of the flows).

In `shop/`:
- `next typegen` and `binder.py` bind `POST /api/orders` to `web/app/api/orders/route.ts::POST`.
- OWASP Noir and `binder.py` bind `POST /orders` to `api/orders/service.py::create_order`.

---

## Step 6 of 8 · `link_calls`: resolve call targets with compilers

Step 2 recorded syntax call sites and Step 4 mapped build units and toolchains, but overloaded and cross-file typed calls remain unlinked. Official SCIP compilers resolve exact call targets to produce a proven static call graph.

- **Input:** Step 2 full snapshot and Step 4 `premap.json`.
- **Module:** [06 · Call Resolution](modules/06-call-resolution.md) (`daodan/core/indexers/`, `engine_pass.py`, `code_graph.py`, `edge_view.py`). Runs build-backed indexers inside the container, and `stylesheet` plus Linux/macOS `scip-python` on the host (the project's own Tailwind only in the container).
- **Output:** `engine-edges.sqlite` and `engine-report.json` (proven `confirmed` edges, `uncertain` candidates, `externals`, typed `holes`).
- **On failure:** Failure in one stage leaves other languages intact; an OOM halts heavier remaining stages and keeps lighter completed ones.

1. Run planned analyzers from lowest to highest RAM floor (`MIN_FREE`), each in its own process, with dependencies restored in the container (for Python, a wheels-only `uv` environment in Daodan's shared cache on the host; lockfile restore plus Volar/`svelte2tsx` for TS, Vue, and Svelte; Maven, Gradle, CMake, Cargo, or MSBuild where needed).
2. Walk SCIP symbol chains in `code_graph.py` at every call and read the snapshot lists until reaching a project function, an external symbol (its package in `externals`), a value, or a dead end, which is a typed hole (`call-result`, `element`, `super-call`, `computed-callee`, …); an adapter may mark an edge `uncertain`.
3. Enforce `sites = answered + holes` on every language so no call site vanishes silently; a violation fails the whole stage.

In `shop/`:
- `scip-python` resolves `session.add` and `session.commit` in `create_order` to external `sqlalchemy` and links internal Python helpers.
- `scip-typescript` resolves `fetch("/orders", {method: "POST"})` in `route.ts::POST` to the external `fetch`; the links then read it through the client table `http-clients.json`.

---

## Step 7 of 8 · `run_and_observe`: observe real tests and live UI (opt-in)

The static call graph is complete, while dynamic dispatch holes and runtime-wired UI buttons remain unproven. Running declared tests and pressing live app controls inside a container records what executes at runtime.

- **Input:** Step 2 snapshot, Step 4 `premap.json`, Step 6 `engine-edges.sqlite`, and the `run_commands` setting (`none` by default, `preselected`, or `chosen`).
- **Module:** [07 · Dynamic Observation](modules/07-dynamic-observation.md) (`daodan/core/dynamic/`, `commands.py`). Always runs inside the container.
- **Output:** `dynamic-runs/offered.json` (always); observed edges in `engine-edges.sqlite` and `observed-controls.json` (when enabled).
- **On failure (or when off):** Ends as `step.skipped` or logs the gap; the static graph stays intact.

1. Always plan runnable test and start commands into `offered.json` without starting containers; stop there (`step.skipped`) when `run_commands="none"`, or `"chosen"` with no saved choice.
2. When enabled, start CI services (such as `postgres:16`) in a shared container pod and run selected tests under exact call recorders (`sys.monitoring` for Python, JS/JVM/Go/.NET recorders, Valgrind Callgrind for Rust/C/C++).
3. Launch selected `web` or `webview` (Electron/Tauri) apps, press each accessibility-tree control once (within fixed limits of pages, presses and time) via Playwright or WebKitGTK, detect login walls (`login_not_passed`), and map triggered handlers back to snapshot functions.

In `shop/`:
- Default (`none`): writes `pytest` (`api/`) and `pnpm run dev` (`web/`) to `offered.json` and skips execution.
- Enabled: runs `pytest` beside `postgres:16` to close dynamic Python holes, and clicks Next.js controls in Chromium to record live handlers.

---

## Step 8 of 8 · `assemble_graph`: join modules, routes, and gaps

The snapshot, modules, routes, compiler edges, and optional runtime edges are all on disk. One final host pass joins cross-module and HTTP edges, audits every blind spot, and marks the graph ready.

- **Input:** Snapshot, `modules.json`, `entry-points.json`, `engine-edges.sqlite`, and Step 7 results.
- **Module:** [08 · Graph Assembly](modules/08-graph-assembly.md) (`AssembleGraph` in `pipeline/__init__.py`, `modules.ensure_graph`, `flows.py`, `http_wrappers.py`). Runs on the host without executing project code.
- **Output:** Inter-module `imports`, `calls` and `uses` edges in `modules.json`, the counts of the static HTTP-to-route links (the links themselves stay in the cache `flow-links.json`), the gap ledger, and the `graph.ready` event.
- **On failure:** Stops the run (sub-report errors are logged individually without discarding the graph).

1. Complete `modules.json` with module-to-module `imports`, `calls` and `uses` edges (`calls` from the lexical resolver overridden by the engine edge store). Any reader of the module graph can make this same call before the step does: see the known defects in [08 · Graph Assembly](modules/08-graph-assembly.md).
2. Match HTTP client calls (`http-clients.json` and compiler-proven project wrappers) to offered routes by service, HTTP method and REST path schema (`flows.cached_links`); report the number of calls linked to no route as one `routes-not-joined` gap.
3. Emit explicit gaps for missing index files (`files-missing`), unsupported languages (`no-analyzer`), cross-language seams (`not-joined`, such as Java/Kotlin or Python/C), tests that did not run (`tests-not-run`), files no test executed (`files-not-executed`), and static-vs-runtime contradictions (`observed-conflict`), then emit `graph.ready`.

In `shop/`:
- Connects `web/app/api/orders/route.ts::POST` to HTTP `POST /orders`, `api/orders/service.py::create_order`, and `postgresql`; links module `web` to `api`; emits `graph.ready`.

---

## Container isolation, firewall, and post-pipeline use

Steps 4–7 copy perimeter files into a disposable container: Kiri on WSL 2 on Windows, or Docker/Podman on Linux and macOS ([Container & Egress](modules/container-and-egress.md) · [`egress_proxy` spec](specs/egress-proxy.md)). Outbound traffic exits only through `egress_proxy`. Canonical registries (`package-managers.json`) pass, unknown hosts pause in the App's Requests drawer and never auto-approve under MCP or CLI, `.env` values are read in a `--network none` container and masked in every log and output, and Secretlint scrubs LLM prompts.

After `graph.ready` ([08 · Graph Assembly](modules/08-graph-assembly.md)), LLM passes optionally add digest-bound semantic cards (`cards.sqlite`) and store/route rules (`flow-rules.json`). The `.daodan` SQLite project files version revisions, manual edits, network approvals, and commands. `daodan app`, `daodan mcp` (28 tools), and `senior-review` query the finished graph directly.

---

## Where to go next

1. Inspect any single module's contract and edge cases in [`docs/modules/README.md`](modules/README.md).
2. Open [`docs/daodan-pipeline-explainer.html`](daodan-pipeline-explainer.html) to run a simulated analysis interactively.
3. Browse every language reader, build adapter, SCIP version, and observer in [`docs/pipeline/`](pipeline/index.html).
