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
| **Outputs** | `premap.json` (`daodan/premap/v1`), `modules.json` (`daodan/module-graph/v1`, structure without `imports`/`calls` edges yet), `technologies.json` (`daodan/technologies/v1`) |
| **Executes project code?** | Yes, only inside Daodan's container (`EXECUTES = "container"` via `container_runner`); host readers execute nothing; `fast_scan=True` skips container model commands |
| **Failure policy** | Fatal if `modules.json` structure cannot be built; non-fatal if per-module `technologies.ensure` fails (logged with remedy and run continues) |
| **Freshness** | `FindModules.fresh` checks `modules.graph_state`, `premap.state` (matching the active `runner`), `premap_digest` sync, and `technologies.state` |

## Source modules and data catalogs

| File | Role | Status |
|---|---|---|
| [`daodan/core/premap/__init__.py`](../../daodan/core/premap/__init__.py) | Orchestrates the pre-map `SOURCES`, gates build-tool sources via `CatalogRouter` (`_chosen`), joins facts with `RANKS` precedence (`model > reader > scanner`), and records `conflicts` and `gaps` | Package in `daodan/core/` |
| `daodan/core/premap/*.py` | Host readers and container model adapters for the build and command files | Package in `daodan/core/` |
| [Native command listings](../../benchmarks/tool-coverage/REPORT.md) | GNU Make, Just, Mise, Task, npm, Compose, BuildKit, Ant, Zig, Nx and Clojure CLI publish command nodes with their working folder and source. A Compose build and start can follow a module's Dockerfile and still run from the Compose folder. The command boxes fall back to available source readers when a listing is unavailable or partial. | Container |
| [`daodan/core/modules.py`](../../daodan/core/modules.py), `module_derive.py`, `build_units.py` | Derives `modules.json` from build manifests (`confirmed`), optional `codebase-modules.json` (`declared`), and model proposals (`proposed`); syncs with `premap.json` (`sync_with_premap`) | In `daodan/core/` |
| [`daodan/core/technologies.py`](../../daodan/core/technologies.py) | Merges Step 3 signs (`merge`) and attaches frameworks, libraries, resolved packages, configured services, and toolchains to each module (`derive`, `ensure`) | In `daodan/core/` |
| [`daodan/data/build-tools.json`](../../daodan/data/build-tools.json) | Maps Step 3 build-tool IDs (`cargo`, `golang`, `gradle`, `maven`, `nodejs`/`npm`/`pnpm`/`yarn`, `pip`/`python`/`uv`, `typescript`) to gated pre-map adapter names | Data catalog |

## Mechanics

1. `premap._chosen` selects adapters dynamically: `CatalogRouter("premap.build_tools", BUILD_TOOLS, lambda s: s.NAME)` reads the `tools` list from `stack.json`.
   - Gated adapters run only when Step 3 recognized their build tool (e.g. `cargo` runs only if `"cargo"` was found; `tsc` only if `"typescript"` was found).
   - Universal sources (`module_graph`, `python_build`, `gitmodules`, `compose`, `dockerfile`, `renovate`, `jvm_files`, `project_files`, `autotools`, `cmake`, `meson`, `bazel`, `make`, `sbt`, `dotnet`, `angular_workspace`) pass through according to the files they inspect.
   - If Step 3 did not run (`tools is None`), all candidates run as a safe fallback.
2. In Wave 1 (`RANK = "reader"`), host readers inspect manifests without executing code to produce initial units, test/start/build scripts, and declared toolchains (e.g. `.python-version`, `packageManager`, Gradle/Maven JDKs).
3. In Wave 2 (`RANK = "model"`), each model source returns declarative command specs (`commands(context)`). `container_runner` executes them inside Daodan's isolated container behind the egress firewall, using the toolchains discovered in Wave 1:
   - `npm query ":root, .workspace"`, `tsc --showConfig`, `@angular-devkit/core` `readWorkspace`;
   - `uv` (offline from `uv.lock`), `cargo metadata`, `go`, `gradle` (init script), `maven help:effective-pom`, `sbt`, `dotnet msbuild -getProperty -getItem`;
   - `cmake` (file API `codemodel-v2`), `meson introspect`, `bazel query` / `mod graph`, `make -pn`, `zig build --list-steps`;
   - `just --dump --dump-format json`, `mise tasks ls --json`, `task --list-all --json`;
   - `docker compose config`, BuildKit (`v0.34.2`) for Dockerfile build stages, and Renovate local extraction.
   - Each model source receives `Context.stated` containing facts already established by earlier sources (for example, `compose` reads CI steps discovered by `renovate`).
4. Identical facts (keyed by `IDENTITY` per facet: `units`, `workspace`, `toolchains`, `tests`, `starts`, `builds`, `targets`, `services`, `configured_services`, `ci_steps`, `docker_builds`, `packages`, `package_graphs`) merge with `model > reader > scanner` precedence. Disagreements are preserved in `conflicts` with provenance; unit `registries` union cleanly.
5. Interactive callers (`MapService.create_run`, editor hooks) pass `fast_scan=True` (`runner=None`), so Wave 1 runs immediately and Wave 2 model sources record `state = "not_run"` to open the map fast. The detached background pass (`resolve_edges.py --pass`) runs with a container runner and completes Wave 2.
6. `modules.sync_with_premap` updates `modules.json` with pre-map units, and `technologies.ensure` assigns Step 3's recognized technologies to each owning module (excluding version-only catalogs like `libs.versions.toml` and `Directory.Packages.props` from falsely owning libraries).

## Explicit gaps and edge cases

- Without a container engine (or under `fast_scan=True`), every model command emits `model_not_run` / `not_run` rather than falling back to the host.
- If a model command hits an unapproved network host (e.g. a Renovate preset or custom Gradle repo), it pauses in the App (`awaiting_approval`) or records `approval_required` / `host_denied` under MCP/CLI; `premap.state` tracks egress answers (`premap.egress_state`) so a fresh run re-executes only when an answer changes.
- `premap.json` holds build model facts only; routes, pages, and UI events belong exclusively to Step 5 (`find_entry_points`).

## Handoffs

- **Upstream:** [01 · File Inventory](01-file-inventory.md), [03 · Stack Recognition](03-stack-recognition.md), [Dynamic Planner & Router](dynamic-planner.md).
- **Downstream:**
  - [05 · Entry Points](05-entry-points.md) reads `premap.json` for toolchains, package restores, and workspaces.
  - [06 · Call Resolution](06-call-resolution.md) reads `premap.json` for build units, JDKs, compile databases, and Dockerfile build stages.
  - [07 · Dynamic Observation](07-dynamic-observation.md) reads `tests`, `starts`, `builds`, `targets`, `services`, and `ci_steps` from `premap.json`.
  - [08 · Graph Assembly](08-graph-assembly.md) finishes `modules.json` by adding inter-module `imports` and `calls` edges.
