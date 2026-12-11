# Step 04 · `find_modules` — Module discovery

> **Pipeline position:** Step 4 (`find_modules`, second step inside `pipeline.STEPS`)  
> **Guide:** [How Daodan Works](../../overview/how-daodan-works.md#step-4-of-8--find_modules-build-the-module-and-command-model) · **Index:** [`docs/architecture/README.md`](../README.md) · **Related:** [Build tool cards](../../build-tools/README.md) · [`daodan.ui`](../../../daodan/ui/README.md)

## Responsibility

Derive the project's build model (modules, build units, workspaces, toolchains, resolved package graphs, test/start/build commands, CI services and steps, and Dockerfile build stages) by querying each ecosystem's official build tool. Attribute Step 3's technologies to the modules whose files declare them.

## Contract

| Aspect | Value |
|---|---|
| **Step ID** | `find_modules` (`FindModules` in `daodan/core/pipeline/__init__.py`) |
| **Inputs** | Step 1 `inventory`, Step 3 `stack` (`stack.json`) |
| **Outputs** | `premap.json` (`daodan/premap/v1`), `modules.json` (`daodan/module-graph/v1`, structure without `imports`/`calls` edges yet) with its view `modules.md`, `technologies.json` (`daodan/technologies/v1`), `ui.json` (`daodan/ui/v1`, see [The `ui.json` record](#the-uijson-record)) |
| **Executes project code** | Yes, only inside Daodan's container (`EXECUTES = "container"` via `container_runner`); host readers execute nothing; `fast_scan=True` skips container model commands |
| **Failure policy** | Fatal if the `modules.json` structure, the pre-map or its sync cannot be built (`WITHOUT = None`: any unforeseen error is `step.failed` and reaches the caller); non-fatal if per-module `technologies.ensure` fails (logged with remedy and the run continues); a `ui.json` failure is a warning with its cause and remedy, and the step finishes |
| **Freshness** | `FindModules.fresh` checks `modules.graph_state`, `premap.state` (matching the active `runner`), `premap_digest` sync, `technologies.state`, and `ui_context.state` |

## Source modules and catalogs

| File | Role | Status |
|---|---|---|
| [`daodan/core/premap/__init__.py`](../../../daodan/core/premap/__init__.py) | Orchestrates the pre-map `SOURCES`, gates build-tool sources via `CatalogRouter` (`_chosen`), joins facts with `RANKS` precedence (`model > reader > scanner`), and records `conflicts` and `gaps` | Package in `daodan/core/` |
| `daodan/core/premap/*.py` | Host readers and container model adapters for the build and command files | Package in `daodan/core/` |
| [Native command listings](../../../benchmarks/tool-coverage/REPORT.md) | GNU Make, autotools, Just, Mise, Task, npm, Nx, Lerna, Turborepo, Angular, tsc, tox, Compose, BuildKit, CMake, Meson, Bazel, sbt, Ant, Zig and Clojure CLI publish command nodes with their working folder and source. A Compose build and start can follow a module's Dockerfile and still run from the Compose folder. The command boxes fall back to available source readers when a listing is unavailable or partial. | Container |
| [`daodan/core/modules.py`](../../../daodan/core/modules.py), `module_derive.py`, `build_units.py`, [`module_taxonomy.py`](../../../daodan/core/module_taxonomy.py) | Derives `modules.json` from build manifests (provenance `build`, status `confirmed`), optional `codebase-modules.json` (`declared`), and the proposals ledger (`proposed`, status `inferred`); syncs with `premap.json` (`sync_with_premap`). `module_taxonomy.py` owns the canonical boundary between product modules (`category="module"`) and support units (`category="support"`), their `kind`, `surfaces`, `runnable`, `MODULE_EDGE_KINDS`, and deterministic `unit_key` ([taxonomy below](#canonical-module-taxonomy-module_taxonomypy)) | In `daodan/core/` |
| [`daodan/core/technologies.py`](../../../daodan/core/technologies.py) | Merges Step 3 signs (`merge`) and attaches frameworks, libraries, resolved packages, configured services, and toolchains to each module (`derive`, `ensure`) | In `daodan/core/` |
| [`daodan/core/ui_context.py`](../../../daodan/core/ui_context.py), `ui_runtime.py`, [`daodan/ui/`](../../../daodan/ui/README.md) | Builds a `ContextPacket` from the records of Steps 1 to 4 and hash-verified snippets of the project's files, and caches what the standalone `daodan.ui` detects in `ui.json` | `daodan.ui` standalone (no import from `daodan.core`); adapter in `daodan/core/` |
| [`daodan/data/build-tools.json`](../../../daodan/data/build-tools.json) | Maps Step 3 build-tool IDs (`cargo`, `golang`, `gradle`, `maven`, `bunsh`/`nodejs`/`npm`/`pnpm`/`yarn`, `pip`/`poetry`/`python`/`uv`, `typescript`) to gated pre-map adapter names | Data catalog |

## Mechanics

1. `premap._chosen` selects adapters dynamically: `CatalogRouter("premap.build_tools", BUILD_TOOLS, lambda s: s.NAME)` reads the `tools` list from `stack.json`.
   - Gated adapters run only when Step 3 recognized their build tool (e.g. `cargo` runs only if `"cargo"` was found; `tsc` only if `"typescript"` was found).
   - Universal sources are the ones of `SOURCES` that `build-tools.json` does not name: `module_graph`, `python_build`, `jvm_files`, `project_files`, `gitmodules`, `autotools`, `vcpkg`, `profiles.FILES_READER`, `renovate`, `compose`, `profiles`, `dockerfile`, `angular_workspace`, `nx`, `lerna`, `turbo`, `cmake`, `meson`, `bazel`, `make`, `autotools.MODEL`, `task_commands.SOURCES` (`just`, `mise`, `task`), `zig`, `clojure`, `ant`, `sbt`, `dotnet`. They always pass the router and look for their own files. A source that returns nothing ends `not_needed`.
   - If Step 3 did not run (`tools is None`), all candidates run as a safe fallback.
2. In Wave 1, the sources without a `commands` function run on the host: they inspect manifests without executing code to produce initial units, test/start/build scripts, and declared toolchains (e.g. Gradle/Maven JDKs in `jvm_files`, `swift-tools-version` and `TargetFramework` in `project_files`).
3. In Wave 2, each source with `commands(context)` returns declarative command specs. The split is on `commands`, not on `RANK`: `renovate` has `RANK = "reader"` and runs here; `RANK` orders the join (step 4). `container_runner` executes them inside Daodan's isolated container behind the egress firewall, using the toolchains the sources before them stated. Each model source receives `Context.stated` containing facts already established by earlier sources (for example, `compose` reads CI steps discovered by `renovate`). Among the commands:
   - `npm query ":root, .workspace"`, `tsc --showConfig`, `@angular-devkit/core` `readWorkspace`;
   - `uv` (offline from `uv.lock`), `cargo metadata`, `go`, `gradle` (init script), `maven help:effective-pom`, `sbt`, `dotnet msbuild -getProperty -getItem`;
   - `cmake` (file API `codemodel-v2`), `meson introspect`, `bazel query` / `mod graph`, `make -pnk`, `zig build --list-steps`;
   - `just --dump --dump-format json`, `mise tasks ls --json --hidden`, `task --list-all --json`;
   - `docker compose config`, BuildKit (`dockerfile.VERSION`, `v0.35.1`) for Dockerfile build stages, and Renovate local extraction.
4. Identical facts (keyed by `IDENTITY` per facet: `excluded`, `units`, `workspace`, `toolchains`, `tests`, `starts`, `builds`, `command_files`, `targets`, `services`, `configured_services`, `workflow_triggers`, `compose`, `ci_builds`, `ci_steps`, `docker_builds`, `profiles`, `packages`, `package_graphs`) merge with `model > reader > scanner` precedence. Disagreements are preserved in `conflicts` with provenance; unit `registries` union cleanly. A fact of a facet outside `IDENTITY` fails its source (`source_failed`), not the pre-map.
5. Interactive callers (`MapService.create_run`, editor hooks) pass `fast_scan=True` (`runner=None`), so Wave 1 runs immediately and Wave 2 model sources record `state = "not_run"` to open the map fast. The detached background pass (`resolve_edges.py --pass`) runs with a container runner and completes Wave 2.
6. `modules.sync_with_premap` updates `modules.json` with pre-map units.
7. `technologies.ensure` assigns Step 3's recognized technologies to each owning module, excluding version-only catalogs like `libs.versions.toml` and `Directory.Packages.props` from falsely owning libraries.
8. `ui_context.ensure` caches `ui.json`.

### The `ui.json` record

`ui.json` is the fourth output of the step (`FindModules.OUTPUTS`). It holds what [`daodan.ui`](../../../daodan/ui/README.md) detects of the project's user interfaces (`targets`: technology, kind, surface, root, optional start command), with `state`, `stack`, `gaps` and `inputs_digest`, from a `ContextPacket` of Steps 1–4 records and hash-verified file snippets (nothing executes).

- **Default:** no model is pinned (`ui_runtime.GGUF_ASSET` is `None`), so `ui.json` is a `stub` with no targets and the gap `ui_model_unavailable`.
- **When configured:** runs on `DAODAN_UI_MODEL_URL` (OpenAI-compatible loopback server) or managed `llama-server` (`DAODAN_UI_GGUF_PATH` / `DAODAN_UI_GGUF_URL` + SHA-256). A failing runtime gives `stub` + `ui_runtime_error`. Model guards, provenance and unmasked-packet gaps are in [AI touchpoints](../services/ai-touchpoints.md#ui-detection-model).
- **Readers:** `pipeline.plan`, `dynamic` (validated targets become un-preselected start proposals via `ui_context.merge_proposed_starts`), and `visual`.

## Canonical module taxonomy (`module_taxonomy.py`)

Single vocabulary owner in code: [`daodan/core/module_taxonomy.py`](../../../daodan/core/module_taxonomy.py) (imports `SURFACES` from [`daodan/core/registry_build.py`](../../../daodan/core/registry_build.py)). The black boxes (`runnable`: its JSON schema and check; `commands`: `unit_key`), `project_rows.py` (`from_legacy_type`), and the corpus verifiers (`tests/references/`) import from here instead of declaring duplicate lists; the prompts and the plugin's `map` skill (`references/modules.md`) write the same words out but do not import them.

### Build units, same-folder merging, `unit_key`, and non-modules

An entry belongs in `modules` if and only if it satisfies **both** structural requirements:
1. **Real tracked build manifest blob** (never a directory or `null`) recognized by a build/packaging ecosystem (`package.json`, `Cargo.toml`, `pyproject.toml`, `go.mod`, `pom.xml`, `build.gradle*`, `*.csproj`, `*.vcxproj`, `*.xcodeproj/project.pbxproj`, `Package.swift`, `composer.json`, `Gemfile`, `pubspec.yaml`, `mix.exs`, `CMakeLists.txt`, `meson.build`, `build.sbt`, `Chart.yaml`, `buf.yaml`, browser-extension `manifest.json`, `hugo.toml`, etc.). **Sole exception:** a standalone `Dockerfile` building a product service/image in a folder with no other manifest (`manifest` points to the exact `Dockerfile`, `tool = "docker"`).
2. **Owned by the analyzed project** (not vendored, not a test fixture/template, not generated).

Same-directory manifest resolution (`root`):

| Case | Rule | Example |
|---|---|---|
| Same folder, same ecosystem, same target (overlay/secondary manifest: `angular.json`, `pnpm-workspace.yaml`, `nx.json`, `lerna.json`, `tsconfig.json` beside `package.json`; `requirements.txt` beside `pyproject.toml`) | **Merge into one unit** (single record, primary manifest) | `jhipster-sample` (`.`): `package.json` + `angular.json` → one unit |
| Same folder, different ecosystems | **Stay distinct units**, keyed by `(root, ecosystem)` | `bookstack` (`.`): `composer.json` + `package.json`; `yaak`: `Cargo.toml` + `package.json` |
| Same folder, same ecosystem, distinct named targets (Xcode `.xcodeproj`, `CMakeLists.txt`, `meson.build`, separate `.csproj`/`.vcxproj`) | **Stay distinct units**, each with its own unique `name` | `icecubesapp` (`.`): `IceCubesApp`, `IceCubesNotifications`, ...; `files-winui` |

Deterministic `module_taxonomy.unit_key(name, root, tool, all_units=...)`: unique `name` → `name`; duplicate `name` across folders → `f"{name}@{root}"`; duplicate `(name, root)` across ecosystems → `f"{name}@{root}@{tool}"`; unnamed (`name: null`) alone in its folder → `root`; unnamed sharing a folder → `f"{root}@{tool}"`. **Invariant:** no two units share `(root, ecosystem_family(tool), name)` or `unit_key`, and cross-module references (`module_edges`, `entry_points[].module`, `commands.json` `unit`/`targets`) never use an ambiguous name (`externals[].used_by` holds source file places, not module keys).

**Excluded non-modules** (stay plain folders/files, never in `modules`): (1) loose folders without a build manifest or runnable `Dockerfile` (`scripts/`, Markdown-only `docs/`, `infra/`, `assets/`, `migrations/`); (2) empty intermediate multi-project build folders (Gradle/Maven grouping parents with no build/source of their own); (3) vendored/third-party code (`vendor/`, `third_party/`, `node_modules/`); (4) scaffolder templates and test fixtures (`test/fixtures/*/package.json`); (5) CMake/Meson/Make subdirs without an artifact of their own (`add_subdirectory` only).

### Orthogonal classification (`category`, `kind`, `surfaces`, `runnable`)

| Field | Closed domain | Rule |
|---|---|---|
| `category` | `"module"`, `"support"` | Product code/artifact in runtime or link flows vs support unit outside product flows |
| `kind` (`module`) | `"app"`, `"service"`, `"worker"`, `"cli"`, `"library"`, `"plugin"` | Module role (`"engine"` is removed; folded into `"service"` or `"worker"`). Runnable kinds: `app` (has UI in `surfaces`, including full-screen `tui`), `service` (headless API/RPC/IPC/DB), `worker` (background/cron/daemon), `cli` (command/batch executable). Passive kinds: `library` (imported/SDK), `plugin` (host-loaded extension) |
| `kind` (`support`) | `"workspace"`, `"config"`, `"tooling"`, `"test"`, `"benchmark"`, `"example"`, `"docs"` | Support role (always `surfaces = []`, `runnable = false`): multi-module virtual root/orchestrator, pure config/deploy/Helm, internal repo tooling/lint, test suite, benchmark suite, sample/demo, documentation site |
| `surfaces` | Deduplicated list from `registry_build.SURFACES` (`web`, `webview`, `desktop`, `tui`, `android`, `ios`, `windows`) | **Required (≥ 1 entry) iff `category == "module"` and `kind == "app"`**; `[]` otherwise |
| `runnable` | `bool` | **`true` iff `category == "module"` and `kind in {"app", "service", "worker", "cli"}`**; `false` for `library`, `plugin`, and all `support` |

Ten corpus-verified boundary rules:

| # | Boundary case | Canonical classification | Rationale |
|---|---|---|---|
| 1 | `docs` site with own `dev`/`start` (Docusaurus, VitePress, Hugo, Mintlify, Nextra) | `support` / `docs`, `surfaces=[]`, `runnable=false` | Local server only previews docs, not a product flow |
| 2 | Docs/showcase site exposing product APIs or flows | `module` / `app`, `surfaces=["web"]`, `runnable=true` | Only when participating in product flows (design-system docs like `@chakra-ui/www` stay `support`/`docs`) |
| 3 | Virtual `workspace` root orchestrating submodules (`workspaces`, virtual `Cargo.toml`, `pnpm-workspace.yaml`, `*.slnx`) | `support` / `workspace`, `surfaces=[]`, `runnable=false` | Root orchestrator scripts belong to `whole_system` / `targets` in `commands.json`, never as the workspace's own start |
| 4 | Workspace root with own product code or entrypoint | Classified by what it does (`module` / `app`, `service`, `cli`, `library`, ...) | Declaring workspace members does not turn a code-owning root into `workspace` |
| 5 | Library with accessory `bin`/CLI script (`@blueprintjs/core`, `sqlmodel`, migrator/codegen) | `module` / `library`, `surfaces=[]`, `runnable=false` | Primary role is being imported as a library |
| 6 | Package whose primary product is a CLI executable (even if exporting helpers) | `module` / `cli`, `surfaces=[]`, `runnable=true` | End users install and run the CLI binary as the product |
| 7 | Static frontend asset bundler without own server (`package.json` compiling CSS/JS for Laravel/Rails/Django at same root) | `support` / `tooling` (`runnable=false`) or `module` / `library` (shared components); `module` / `app` (`["web"]`) only if an independent SPA with own dev server and routes | Separates an asset pipeline (`bookstack` npm) from a standalone SPA (`koel`/`jhipster`) |
| 8 | Product plugin vs internal lint/build plugin | Host/product extension (browser, IDE, Tauri) → `module` / `plugin`; ESLint/Babel/Vite repo dev plugin → `support` / `tooling` | Internal dev plugins never ship in the product |
| 9 | Repo that is itself a demo app vs `examples/` subfolder in a library/product | Demo-app repo (`bank-of-anthos`, `bakerydemo`, `sveltekit-realworld`): `module`; library subfolders (`axum`, `ratatui-lib`, `sqlmodel`): `support` / `example` | In the former the app is the subject; in the latter examples are accessory |
| 10 | Multiplatform app (`bsky.app`, Tauri mobile, Flutter) and former `engine` (`lapce-proxy`) | Multiplatform: `module` / `app` listing **all** declared surfaces (e.g. `["android", "ios", "web"]`). Former `engine`: `module` / `service` (RPC/IPC/network) or `worker` | Eliminates single-surface compromise and removes orphan `engine` kind |

### Inter-module edge kinds (`MODULE_EDGE_KINDS`) and black-box guidelines

`module_taxonomy.MODULE_EDGE_KINDS` closes inter-module edge kinds to 18 values across 4 groups (no free text):
- **Build & structure:** `dependency`, `dev-dependency`, `build-dependency`, `workspace-member`, `project-reference`
- **Runtime communication:** `http`, `rpc`, `ipc`, `message`
- **Data & assets:** `database`, `shared-storage`, `assets`, `codegen`
- **Composition & lifecycle:** `embeds`, `launches`, `tests`, `config`, `docs`

Guidelines for black boxes and prompts:
- **`runnable` box (`daodan/core/delegated_tasks/runnable.py`):** sends only certain facts and asks the model for `{unit, category, kind, surfaces, runnable, description}`; `runnable.check()` preserves the model's verdict and flags orthogonal contradictions as `box_module_inconsistent` via `validate_module_classification()` without overwriting or guessing.
- **`commands` box (`daodan/core/delegated_tasks/commands.py`):** its prompt gives workspace-root orchestration commands to the whole system (a command of the whole system has `unit: null`) or to the modules they start, never as `starts` of the `workspace`; `whole_system` and `targets` are fields of the corpus `commands.json` only; non-unique module names always use `unit_key`.
- **Host isolation:** no prompt, verification script, or regeneration tool executes analyzed project code on the host.

## Explicit gaps and edge cases

- Without a container engine (or under `fast_scan=True`), every model command emits `model_not_run` / `not_run` rather than falling back to the host.
- If a model command hits an unapproved network host (e.g. a Renovate preset or custom Gradle repo), it pauses in the App (`awaiting_approval`) or records `approval_required` / `host_denied` under MCP/CLI; `premap.state` tracks egress answers (`premap.egress_state`) so a fresh run re-executes only when an answer changes.
- Each source ends in one state (`ran`, `not_needed`, `not_run`, `failed`, `unavailable`), kept in `premap.json` under `sources` with its rank, its seconds and, for a source with commands, its tools. Gap kinds `premap/__init__.py` itself states: `model_not_run`, `source_failed`, `source_unavailable`, `superseded`, `not_executed`, `code_outside_units`, `no_analyzer`, `attributes_unread`.
- `premap.json` holds build model facts only; routes, pages, and UI events belong exclusively to Step 5 (`find_entry_points`).

## Contract departures

- **Recognition of build tools has two owners.** `build-tools.json` gates only the source names it lists; every other source of `premap.SOURCES` finds its own manifests whatever Step 3 recognized (CMake, Meson, Bazel, Make, autotools, sbt, .NET among them). The contract ([`pipeline-contract.md`](../../specs/pipeline-contract.md#principles), «Principles»: one owner per fact) asks for one.

## Handoffs

- **Upstream:** [01 · `list_files`](01-list-files.md), [03 · `recognize_stack`](03-recognize-stack.md), [Pipeline orchestration](../services/pipeline-orchestration.md).
- **Downstream:**
  - [05 · `find_entry_points`](05-find-entry-points.md) reads `premap.json` for toolchains, declared `packages`, and the restores it refused (`preparation.refusals`).
  - [06 · `link_calls`](06-link-calls.md) reads `premap.json` for build units (the builds that give a compilation database among them), JDKs, and Dockerfile build stages.
  - [07 · `run_and_observe`](07-run-and-observe.md) reads `tests`, `starts`, `builds`, `targets`, `services`, and `ci_steps` from `premap.json`.
  - [08 · `assemble_graph`](08-assemble-graph.md) finishes `modules.json` by adding inter-module `imports`, `calls`, and `uses` edges (`modules.ensure_graph`; any reader of the module graph can trigger the same call earlier).
