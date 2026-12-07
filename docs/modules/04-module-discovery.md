# Module 04 · Module discovery (`find_modules`)

> **Pipeline position:** Step 4 (`find_modules`, second step inside `pipeline.STEPS`)  
> **Guide:** [How Daodan Works](../how-daodan-works.md#step-4-of-8--find_modules-build-the-module-and-command-model) · **Module index:** [`docs/modules/README.md`](README.md)

## Responsibility

Derive the project's build model (modules, build units, workspaces, toolchains, resolved package graphs, test/start/build commands, CI services and steps, and Dockerfile build stages) by querying each ecosystem's official build tool. Attribute Step 3's technologies to the modules whose files declare them.

## Contract

| Aspect | Value |
|---|---|
| **Step ID** | `find_modules` (`FindModules` in `daodan/core/pipeline/__init__.py`) |
| **Inputs** | Step 1 `inventory`, Step 3 `stack` (`stack.json`) |
| **Outputs** | `premap.json` (`daodan/premap/v1`), `modules.json` (`daodan/module-graph/v1`, structure without `imports`/`calls` edges yet) with its view `modules.md`, `technologies.json` (`daodan/technologies/v1`), `ui.json` (`daodan/ui/v1`, see «The `ui.json` record») |
| **Executes project code?** | Yes, only inside Daodan's container (`EXECUTES = "container"` via `container_runner`); host readers execute nothing; `fast_scan=True` skips container model commands |
| **Failure policy** | Fatal if the `modules.json` structure, the pre-map or its sync cannot be built (`WITHOUT = None`: any unforeseen error is `step.failed` and reaches the caller); non-fatal if per-module `technologies.ensure` fails (logged with remedy and the run continues); a `ui.json` failure is meant to be a non-fatal warning (see «Known defects») |
| **Freshness** | `FindModules.fresh` checks `modules.graph_state`, `premap.state` (matching the active `runner`), `premap_digest` sync, `technologies.state`, and `ui_context.state` |

## Source modules and data catalogs

| File | Role | Status |
|---|---|---|
| [`daodan/core/premap/__init__.py`](../../daodan/core/premap/__init__.py) | Orchestrates all 30 pre-map `SOURCES`, gates build-tool sources via `CatalogRouter` (`_chosen`), joins facts with `RANKS` precedence (`model > reader > scanner`), and records `conflicts` and `gaps` | Package in `daodan/core/` |
| `daodan/core/premap/*.py` | 12 host readers, the sources without `commands` (`module_graph`, `python_build`, `requirements`, `python_tests`, `npm_lock`, `npm_tests`, `npm_start`, `jvm_files`, `project_files`, `gitmodules`, `autotools`, `profiles.FILES_READER`) and 18 container sources, the ones with `commands` (`renovate`, `compose`, `profiles`, `dockerfile`, `go`, `cargo`, `uv`, `tsc`, `angular_workspace`, `npm`, `cmake`, `meson`, `bazel`, `make`, `gradle`, `maven`, `sbt`, `dotnet`) | Package in `daodan/core/` |
| [`daodan/core/modules.py`](../../daodan/core/modules.py), `module_derive.py`, `build_units.py` | Derives `modules.json` from build manifests (provenance `build`, status `confirmed`), optional `codebase-modules.json` (`declared`), and the proposals ledger (`proposed`, status `inferred`); syncs with `premap.json` (`sync_with_premap`) | In `daodan/core/` |
| [`daodan/core/technologies.py`](../../daodan/core/technologies.py) | Merges Step 3 signs (`merge`) and attaches frameworks, libraries, resolved packages, configured services, and toolchains to each module (`derive`, `ensure`) | In `daodan/core/` |
| [`daodan/core/ui_context.py`](../../daodan/core/ui_context.py), `ui_runtime.py`, [`daodan/ui/`](../../daodan/ui/README.md) | Builds a `ContextPacket` from the records of Steps 1 to 4 and caches what the standalone `daodan.ui` detects in `ui.json` | `daodan.ui` standalone (no import from `daodan.core`); adapter in `daodan/core/` |
| [`daodan/data/build-tools.json`](../../daodan/data/build-tools.json) | Maps Step 3 build-tool IDs (`cargo`, `golang`, `gradle`, `maven`, `nodejs`/`npm`/`pnpm`/`yarn`, `pip`/`poetry`/`python`/`uv`, `typescript`) to gated pre-map adapter names | Data catalog |

## Mechanics

1. `premap._chosen` selects adapters dynamically: `CatalogRouter("premap.build_tools", BUILD_TOOLS, lambda s: s.NAME)` reads the `tools` list from `stack.json`.
   - Gated adapters run only when Step 3 recognized their build tool (e.g. `cargo` runs only if `"cargo"` was found; `tsc` only if `"typescript"` was found).
   - The 17 sources `build-tools.json` does not name (`module_graph`, `gitmodules`, `compose`, `dockerfile`, `renovate`, `profiles`, `profiles.FILES_READER`, `jvm_files`, `project_files`, `autotools`, `cmake`, `meson`, `bazel`, `make`, `sbt`, `dotnet`, `angular_workspace`) always pass the router: each looks for its own files and ends `not_needed` when the project has none.
   - If Step 3 did not run (`tools is None`), all candidates run as a safe fallback.
2. In Wave 1, the sources without a `commands` function run on the host: they inspect manifests without executing code to produce initial units, test/start/build scripts, and declared toolchains (e.g. `.python-version`, `packageManager`, Gradle/Maven JDKs).
3. In Wave 2, each source with `commands(context)` returns declarative command specs. The split is on `commands`, not on `RANK`: `renovate` has `RANK = "reader"` and runs here; `RANK` only orders the join (step 4). `container_runner` executes them inside Daodan's isolated container behind the egress firewall, using the toolchains discovered in Wave 1:
   - `npm query ":root, .workspace"`, `tsc --showConfig`, `@angular-devkit/core` `readWorkspace`;
   - `uv` (offline from `uv.lock`), `cargo metadata`, `go`, `gradle` (init script), `maven help:effective-pom`, `sbt`, `dotnet msbuild -getProperty -getItem`;
   - `cmake` (file API `codemodel-v2`), `meson introspect`, `bazel query` / `mod graph`, `make -pn`;
   - `docker compose config`, BuildKit (`v0.34.2`) for Dockerfile build stages, and Renovate local extraction.
   - Each model source receives `Context.stated` containing facts already established by earlier sources (for example, `compose` reads CI steps discovered by `renovate`).
4. Identical facts (keyed by `IDENTITY` per facet: `excluded`, `units`, `workspace`, `toolchains`, `tests`, `starts`, `builds`, `targets`, `services`, `configured_services`, `workflow_triggers`, `compose`, `ci_steps`, `docker_builds`, `profiles`, `packages`, `package_graphs`) merge with `model > reader > scanner` precedence. Disagreements are preserved in `conflicts` with provenance; unit `registries` union cleanly. A fact of a facet outside `IDENTITY` fails its source (`source_failed`), not the pre-map.
5. Interactive callers (`MapService.create_run`, editor hooks) pass `fast_scan=True` (`runner=None`), so Wave 1 runs immediately and Wave 2 model sources record `state = "not_run"` to open the map fast. The detached background pass (`resolve_edges.py --pass`) runs with a container runner and completes Wave 2.
6. `modules.sync_with_premap` updates `modules.json` with pre-map units, `technologies.ensure` assigns Step 3's recognized technologies to each owning module (excluding version-only catalogs like `libs.versions.toml` and `Directory.Packages.props` from falsely owning libraries), and `ui_context.ensure` caches `ui.json`.

## Explicit gaps and edge cases

- Without a container engine (or under `fast_scan=True`), every model command emits `model_not_run` / `not_run` rather than falling back to the host.
- If a model command hits an unapproved network host (e.g. a Renovate preset or custom Gradle repo), it pauses in the App (`awaiting_approval`) or records `approval_required` / `host_denied` under MCP/CLI; `premap.state` tracks egress answers (`premap.egress_state`) so a fresh run re-executes only when an answer changes.
- Each source ends in one state (`ran`, `not_needed`, `not_run`, `failed`, `unavailable`), kept in `premap.json` under `sources` with its rank, seconds and tools. Gap kinds of the pre-map: `model_not_run`, `source_failed`, `source_unavailable`, `superseded`, `not_executed`, `code_outside_units`, `no_analyzer`, `attributes_unread`.
- `premap.json` holds build model facts only; routes, pages, and UI events belong exclusively to Step 5 (`find_entry_points`).

## The `ui.json` record

`ui.json` is the fourth output of the step (`FindModules.OUTPUTS`): what `daodan.ui` detects of the project's user interfaces (`targets`: technology, kind, surface, root, optional start command) from a `ContextPacket` built only from the records of Steps 1 to 4, with `state`, `gaps` and `inputs_digest`.

- **Default:** no model is pinned (`ui_runtime.GGUF_ASSET` is `None`), so the record is a `stub` with no targets and the gap `ui_model_unavailable`.
- **A model runs** only when one is configured: `DAODAN_UI_MODEL_URL` (an OpenAI-compatible server), or a local `llama-server` with a SHA-256 verified GGUF (`DAODAN_UI_GGUF_PATH`, or `DAODAN_UI_GGUF_URL` with `DAODAN_UI_GGUF_SHA256`). A runtime that cannot start gives a `stub` with the gap `ui_runtime_error`.
- **Readers:** `pipeline.plan`, `dynamic` (validated targets become start proposals that are never preselected, `ui_context.merge_proposed_starts`) and `visual`.

## Known defects

- **A `ui.json` failure stops the step.** The handler of `ui_context.ensure` in `FindModules.run` emits a `warning` with a `cause` and no `remedy`; `Bus.emit` refuses a warning without both, so the error leaves a step whose `WITHOUT` is `None` and ends the run, against the handler's own comment. Read in the code, not reproduced by a test.
- **Recognition of build tools has two owners.** `build-tools.json` gates 13 source names; the other 17 sources find their own manifests whatever Step 3 recognized (CMake, Meson, Bazel, Make, autotools, sbt, .NET among them). The contract («Chi riconosce è uno solo») asks for one.

## Handoffs

- **Upstream:** [01 · File Inventory](01-file-inventory.md), [03 · Stack Recognition](03-stack-recognition.md), [Dynamic Planner & Router](dynamic-planner.md).
- **Downstream:**
  - [05 · Entry Points](05-entry-points.md) reads `premap.json` for toolchains, package restores, and workspaces.
  - [06 · Call Resolution](06-call-resolution.md) reads `premap.json` for build units, JDKs, compile databases, and Dockerfile build stages.
  - [07 · Dynamic Observation](07-dynamic-observation.md) reads `tests`, `starts`, `builds`, `targets`, `services`, and `ci_steps` from `premap.json`.
  - [08 · Graph Assembly](08-graph-assembly.md) finishes `modules.json` by adding inter-module `imports` and `calls` edges (`modules.ensure_graph`; any reader of the module graph can trigger the same call earlier, see its «Known defects»).
