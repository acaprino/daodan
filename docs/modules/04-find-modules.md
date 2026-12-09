# Module 04 · Module discovery (`find_modules`)

> **Pipeline position:** Step 4 (`find_modules`, second step inside `pipeline.STEPS`)  
> **Guide:** [How Daodan Works](../how-daodan-works.md#step-4-of-8--find_modules-build-the-module-and-command-model) · **Module index:** [`docs/modules/README.md`](README.md) · **Build tool cards:** [`docs/build-tools/README.md`](../build-tools/README.md)

## Responsibility

Derive the project's build model (modules, build units, workspaces, toolchains, resolved package graphs, test/start/build commands, CI services and steps, and Dockerfile build stages) by querying each ecosystem's official build tool. Attribute Step 3's technologies to the modules whose files declare them.

## Contract

| Aspect | Value |
|---|---|
| **Step ID** | `find_modules` (`FindModules` in `daodan/core/pipeline/__init__.py`) |
| **Inputs** | Step 1 `inventory`, Step 3 `stack` (`stack.json`) |
| **Outputs** | `premap.json` (`daodan/premap/v1`), `modules.json` (`daodan/module-graph/v1`, structure without `imports`/`calls` edges yet) with its view `modules.md`, `technologies.json` (`daodan/technologies/v1`), `ui.json` (`daodan/ui/v1`, see «The `ui.json` record») |
| **Executes project code?** | Yes, only inside Daodan's container (`EXECUTES = "container"` via `container_runner`); host readers execute nothing; `fast_scan=True` skips container model commands |
| **Failure policy** | Fatal if the `modules.json` structure, the pre-map or its sync cannot be built (`WITHOUT = None`: any unforeseen error is `step.failed` and reaches the caller); non-fatal if per-module `technologies.ensure` fails (logged with remedy and the run continues); a `ui.json` failure is a warning with its cause and remedy, and the step finishes |
| **Freshness** | `FindModules.fresh` checks `modules.graph_state`, `premap.state` (matching the active `runner`), `premap_digest` sync, `technologies.state`, and `ui_context.state` |

## Source modules and data catalogs

| File | Role | Status |
|---|---|---|
| [`daodan/core/premap/__init__.py`](../../daodan/core/premap/__init__.py) | Orchestrates the pre-map `SOURCES`, gates build-tool sources via `CatalogRouter` (`_chosen`), joins facts with `RANKS` precedence (`model > reader > scanner`), and records `conflicts` and `gaps` | Package in `daodan/core/` |
| `daodan/core/premap/*.py` | Host readers and container model adapters for the build and command files | Package in `daodan/core/` |
| [Native command listings](../../benchmarks/tool-coverage/REPORT.md) | GNU Make, autotools, Just, Mise, Task, npm, Nx, Lerna, Turborepo, Angular, tsc, tox, Compose, BuildKit, CMake, Meson, Bazel, sbt, Ant, Zig and Clojure CLI publish command nodes with their working folder and source. A Compose build and start can follow a module's Dockerfile and still run from the Compose folder. The command boxes fall back to available source readers when a listing is unavailable or partial. | Container |
| [`daodan/core/modules.py`](../../daodan/core/modules.py), `module_derive.py`, `build_units.py`, [`module_taxonomy.py`](../../daodan/core/module_taxonomy.py) | Derives `modules.json` from build manifests (provenance `build`, status `confirmed`), optional `codebase-modules.json` (`declared`), and the proposals ledger (`proposed`, status `inferred`); syncs with `premap.json` (`sync_with_premap`). `module_taxonomy.py` owns the canonical boundary between product modules (`category="module"`) and support units (`category="support"`), their `kind`, `surfaces`, `runnable`, `MODULE_EDGE_KINDS`, and deterministic `unit_key` ([spec](../specs/2026-12-08-moduli-e-protocollo-daodan.md)) | In `daodan/core/` |
| [`daodan/core/technologies.py`](../../daodan/core/technologies.py) | Merges Step 3 signs (`merge`) and attaches frameworks, libraries, resolved packages, configured services, and toolchains to each module (`derive`, `ensure`) | In `daodan/core/` |
| [`daodan/core/ui_context.py`](../../daodan/core/ui_context.py), `ui_runtime.py`, [`daodan/ui/`](../../daodan/ui/README.md) | Builds a `ContextPacket` from the records of Steps 1 to 4 and hash-verified snippets of the project's files, and caches what the standalone `daodan.ui` detects in `ui.json` | `daodan.ui` standalone (no import from `daodan.core`); adapter in `daodan/core/` |
| [`daodan/data/build-tools.json`](../../daodan/data/build-tools.json) | Maps Step 3 build-tool IDs (`cargo`, `golang`, `gradle`, `maven`, `bunsh`/`nodejs`/`npm`/`pnpm`/`yarn`, `pip`/`poetry`/`python`/`uv`, `typescript`) to gated pre-map adapter names | Data catalog |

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

## Explicit gaps and edge cases

- Without a container engine (or under `fast_scan=True`), every model command emits `model_not_run` / `not_run` rather than falling back to the host.
- If a model command hits an unapproved network host (e.g. a Renovate preset or custom Gradle repo), it pauses in the App (`awaiting_approval`) or records `approval_required` / `host_denied` under MCP/CLI; `premap.state` tracks egress answers (`premap.egress_state`) so a fresh run re-executes only when an answer changes.
- Each source ends in one state (`ran`, `not_needed`, `not_run`, `failed`, `unavailable`), kept in `premap.json` under `sources` with its rank, its seconds and, for a source with commands, its tools. Gap kinds `premap/__init__.py` itself states: `model_not_run`, `source_failed`, `source_unavailable`, `superseded`, `not_executed`, `code_outside_units`, `no_analyzer`, `attributes_unread`.
- `premap.json` holds build model facts only; routes, pages, and UI events belong exclusively to Step 5 (`find_entry_points`).

## The `ui.json` record

`ui.json` is the fourth output of the step (`FindModules.OUTPUTS`). It holds what `daodan.ui` detects of the project's user interfaces (`targets`: technology, kind, surface, root, optional start command), with `state`, `stack`, `gaps` and `inputs_digest`. `daodan.ui` detects them from a `ContextPacket` built from the records of Steps 1 to 4 and from budgeted snippets of the project's files. Each snippet is read from disk and checked against the hash the inventory holds for the file; nothing is executed.

- **Default:** no model is pinned (`ui_runtime.GGUF_ASSET` is `None`), so the record is a `stub` with no targets and the gap `ui_model_unavailable`.
- **A model runs** only when one is configured: `DAODAN_UI_MODEL_URL` (an OpenAI-compatible server), or a local `llama-server` with a GGUF (`DAODAN_UI_GGUF_PATH`, checked against `DAODAN_UI_GGUF_SHA256` when that is set, or `DAODAN_UI_GGUF_URL`, which requires `DAODAN_UI_GGUF_SHA256`). A runtime that cannot start gives a `stub` with the gap `ui_runtime_error`.
- **Readers:** `pipeline.plan`, `dynamic` (validated targets become start proposals that are never preselected, `ui_context.merge_proposed_starts`) and `visual`.

## Known defects

- **Recognition of build tools has two owners.** `build-tools.json` gates only the source names it lists; every other source of `premap.SOURCES` finds its own manifests whatever Step 3 recognized (CMake, Meson, Bazel, Make, autotools, sbt, .NET among them). The contract («Chi riconosce è uno solo», `docs/specs/architettura.md`) asks for one.

## Handoffs

- **Upstream:** [01 · File Inventory](01-file-inventory.md), [03 · Stack Recognition](03-stack-recognition.md), [Dynamic Planner & Router](dynamic-planner.md).
- **Downstream:**
  - [05 · Entry Points](05-entry-points.md) reads `premap.json` for toolchains, declared `packages`, and the restores it refused (`preparation.refusals`).
  - [06 · Call Resolution](06-call-resolution.md) reads `premap.json` for build units (the builds that give a compilation database among them), JDKs, and Dockerfile build stages.
  - [07 · Dynamic Observation](07-dynamic-observation.md) reads `tests`, `starts`, `builds`, `targets`, `services`, and `ci_steps` from `premap.json`.
  - [08 · Graph Assembly](08-graph-assembly.md) finishes `modules.json` by adding inter-module `imports` and `calls` edges (`modules.ensure_graph`; any reader of the module graph can trigger the same call earlier).
