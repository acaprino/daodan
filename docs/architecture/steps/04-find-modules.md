# Step 04 · `find_modules` — Module discovery

[← Recognize stack](03-recognize-stack.md) · [L3 · Pipeline 4 of 9](../../README.md#l3--architecture) · [Link calls →](05-link-calls.md)

> **Pipeline position:** Step 4 (`find_modules`, second step inside `pipeline.STEPS`)  
> **Guide:** [How Daodan Works](../../overview/how-daodan-works.md#step-4-of-9--find_modules-build-the-module-and-command-model) · **Index:** [`docs/architecture/README.md`](../README.md) · **Related:** [Build tool cards](../../reference/build-tools/README.md) · [`daodan.ui`](../../../daodan/ui/README.md) · [Measured against the corpus](../../../benchmarks/module-discovery/README.md)

## Responsibility

Build the project's build model, the [pre-map](../../concepts/glossary.md), by asking each ecosystem's own build
tool: build units, workspaces, toolchains, package graphs, the test, start and build commands, CI services and
steps, Dockerfile stages
([Collect dependencies during module discovery and indexing](../../adr/2026-12-13-collect-dependencies-during-module-discovery-and-indexing.md)).
Derive the modules from that model
([Take modules from the build](../../adr/2026-12-09-take-modules-from-the-build-and-pagerank-only-as-a-reading-order.md))
and give each module the technologies its files declare. What a module is, its identity, classification, provenance
and edges are defined in [Modules](../../concepts/modules.md).

**Example.** `api/` has a `pyproject.toml` with the name `shop-api`, so it is a module with that name. `scripts/`
holds two Python files and no build file, so it is not a module, however tidy the folder looks. The map still has the
two files, and the gap `code_outside_units` counts them.

Keep the constraints the project declares in `packages` and each native resolution in `package_graphs`.
For example, Cargo can describe the workspace with `--no-deps` even if `cargo metadata --locked` fails.
The map keeps the available declarations and the reason the graph is missing. A complete graph here still
leaves [Step 5](05-link-calls.md) to identify what the selected build and its index actually reference.
For Python, pip's parser preserves the conditions on versions selected by `uv pip compile --universal`.
The map carries these markers and the producing tool alongside the resolution. A failed model can be
retried on the next analysis with a runner. Reading the existing map runs no build tool.

## Contract

| Aspect | Value |
|---|---|
| **Step ID** | `find_modules` (`FindModules` in `daodan/core/pipeline/__init__.py`) |
| **Reads** | `inventory`, `stack` (`stack.json`); the project's `codebase-modules.json` and the proposals ledger `proposals.json` beside the snapshot, when present |
| **Writes** | `premap.json` (`daodan/premap/v1`), `modules.json` (`daodan/module-graph/v1`, initially `structure_only` without `imports` or `calls` edges) and its view `modules.md`, `technologies.json` (`daodan/technologies/v1`), `runnable-box.json`, `compose-services-box.json` and `ui.json` (`daodan/ui/v1`). Build tool runs leave records in `premap-runs/<tool>/`. |
| **Executes project code** | Only in Daodan's container (`EXECUTES = "container"`, through `container_runner`). Host readers execute nothing ([ADR](../../adr/2026-12-11-run-project-code-only-in-daodans-container.md)) |
| **Failure policy** | Fatal (`WITHOUT = None`) when the module structure, the pre-map or their sync cannot be built. A failure of `technologies.ensure` is logged with its remedy and the run goes on; a failure of `runnable`, `compose_services` or `ui.json` is a non-blocking gap or warning |
| **Freshness** | `FindModules.fresh` checks the module graph, the pre-map for the active runner, the matching pre-map digest, the technology record, `runnable-box.json`, `compose-services-box.json` and `ui.json`. |

`runnable` classifies each module's category, kind, surfaces, `runnable` flag and description in `runnable-box.json`.
Read-time views (`technologies.runtime_stack`, `MapService.modules`, `app_view.premap`, `visual.build_envelope`)
consolidate `runnable` and `ui.json` with `provenance: "model"` without overwriting raw `technologies.json`
declarations read by Step 9 security. Without an engine each task records a stub. The step does not ask `hosts` or
[`stack_review`](../../../daodan/core/delegated_tasks/README.md#the-stack_review-task), which run only on request with `daodan delegate`
([ADR](../../adr/2026-12-28-run-configured-ai-profiles-across-non-mechanical-pipeline-steps.md)).

**Example.** `shop-api` configures Redis in two Python files without declaring a Redis client in `pyproject.toml`.
`runnable` classifies `shop-api` as a runnable `service`, and the map shows it with that role. No model suggests Redis:
`technologies.json` and Step 9 dependency checks keep only the packages `pyproject.toml` and `uv.lock` declare. See the
[data model](../../concepts/data-model.md) for the records and their readers.

`compose_services` says [which module each Compose service starts](#which-module-each-compose-service-starts-compose_services),
or that the service is somebody else's product, in `compose-services-box.json`. The map draws the answer as a relation,
runs on (`on`), from the module to the service. No module is removed. A project without a Compose service costs no call.

**Example.** The shop's `compose.yaml` has `admin`, with the image `example/shop-admin`, and `db`, with `postgres:16`.
The model answers that `admin` starts the module `shop-admin` and that `db` is somebody else's product. The map draws a
line from `shop-admin` to `admin`, «1 esecuzione su · proposta dell’IA», and `db` stays a service of its own.

### Pre-map ownership and recovery

Only `FindModules.ensure_premap` decides whether to reuse or rebuild `premap.json`. Step 4 resolves the
optional stack input before choosing the sources. On a rebuild, `premap.write` checks that the snapshot
stayed unchanged during discovery, validates the record and replaces the file atomically.

`premap.load_record` checks the schema and rows, then compares the inventory digest, root, unread files
and exclusions with the snapshot. It also accepts records built from a caller-selected subset of sources.
Steps 5 to 9 use `premap.current(manifest)`, which also verifies the selected sources and their inputs.
It returns the checked record or raises `premap.Unavailable`. Step 8 checks through `modules.ensure_graph`
before using the graph, index or cached links. The read-only `premap.state(manifest)` reports
`fresh`, `missing`, `corrupt` (unreadable or malformed) or `stale`
(different snapshot or inputs). Only Step 4 retries deferred or failed model commands with a runner.

To restore the record on a published snapshot, run
`pipeline.run(manifest, start="find_modules", stop="find_modules", fast_scan=True)`.
Check the `find_modules` result before resuming the interrupted step. Omit `fast_scan=True` to include
native model commands, or omit `stop` to continue through the remaining steps.
The [ownership tests](../../../tests/test_premap_ownership.py) cover recovery, partial runs and stepwise sessions.

### Contract departures

- **Recognition of build tools has two owners.** `build-tools.json` gates only the source names it lists; every other
  source of `premap.SOURCES` looks for its own manifests whatever Step 3 recognized (CMake, Meson, Bazel, Make,
  autotools, sbt, .NET among them). The contract asks for one owner per fact
  ([`pipeline-contract.md`](../../specs/pipeline-contract.md#principles)).
- **Engine inside a step.** `ui_context.ensure` (`ui_context._runtime_engine`) and the questions of `FindModules.TASKS`
  (`delegated_tasks.ensure`) resolve their own model engine, while the contract says a step knows no model engine.

## Mechanics

| Module | Role |
|---|---|
| [`daodan/core/premap/__init__.py`](../../../daodan/core/premap/__init__.py) | Chooses the sources (`_chosen`), runs them (`_run`), joins their facts (`join`), derives the coverage gaps, writes and checks `premap.json` |
| `daodan/core/premap/*.py` | One thin adapter per build or command file (`NAME`, `VERSION`, `RANK`): a reader (`run`) or a model source (`commands`, `read`) |
| [`daodan/core/container_runner.py`](../../../daodan/core/container_runner.py) | Runs a source's commands in one container run over a copy of the project, with the tool files of `TOOLS` |
| `daodan/core/preparation/` | One specialist per build tool: prepares the declared toolchains and restores what a model command needs ([ADR](../../adr/2026-12-23-resolve-project-toolchains-and-use-the-latest-stable-by-default.md)) |
| [`daodan/core/modules.py`](../../../daodan/core/modules.py), `module_derive.py`, `module_inventory.py`, `build_units.py` | `modules.json`: the manifest readers (`build_units`), the derivation (`module_derive.derive`, `enrich_with_premap`), the snapshot as the derivation reads it (`_Inventory`), the lifecycle (`ensure_structure`, `sync_with_premap`, `ensure_graph`) |
| [`daodan/core/technologies.py`](../../../daodan/core/technologies.py) | `technologies.json`: merges the signs of Step 3 (`merge`) and attributes them to modules (`derive`, `ensure`) |
| [`daodan/core/ui_context.py`](../../../daodan/core/ui_context.py), `ui_runtime.py`, [`daodan/ui/`](../../../daodan/ui/README.md) | `ui.json`: the packet for the standalone `daodan.ui` detector and its cached answer |
| [`daodan/data/build-tools.json`](../../../daodan/data/build-tools.json) | Build-tool id of Step 3 → the pre-map source names it gates |

1. **Structure.** `FindModules.run` shares a snapshot inventory between the pre-map and the module graph.
   The inventory holds one reading of the static units and parsed Python documents for this pass only.
   `build_units.py` uses format parsers and syntax trees. Entries in `MODEL_MANIFESTS` identify the expected
   tool and let the join report missing answers. The tool supplies the unit. See the
   [reader matrix and measurements](../../../benchmarks/box-context/dependency-sources/build-units-audit.md).
2. **Choice of sources.** `premap._chosen` passes `stack.json`'s `tools` to
   `CatalogRouter("premap.build_tools", BUILD_TOOLS, …)`. A source that `build-tools.json` names (`cargo`, `go`,
   `gradle`, `maven`, `npm`, `npm-files`, `npm-tests`, `npm-start`, `requirements`, `uv-pip`, `poetry`, `uv`, `tox`,
   `python-tests`, `tsc`) runs only when Step 3 found one of its tools. Every other source of `SOURCES` runs on every
   project and looks for its own files. With `tools` `null`, all run.
3. **Readers first.** The sources without a `commands` function run on the host and execute nothing: they state
   units, scripts and declared toolchains from the manifests.
4. **Model sources.** A source with `commands(context)` returns command specifications as data; the runner executes
   them in the container and `read` turns the output into facts. The split is on `commands`, not on `RANK`
   (`mercury-yarn` has `RANK = "reader"` and runs commands). They run in `SOURCES`' order; each sees the join of what the
   earlier ones stated (`Context.stated`), and the toolchains stated so far go to the runner. A command the memory
   limit of its run killed (exit 137 outside `timeout`, or no exit status) is also a `model_failed` gap of its
   source, on its folder, whose cause names that limit in GB; where the kill ended the run's shell, only the first
   command without a status has it, as the ones after it never started. Where the run had the most memory a pre-map
   run gets (`container.MEMORY`, 16 GB), its remedy says the tool needs more, not to free memory. A run whose
   commands do not end in their 1800 seconds (`container_runner.SECONDS`) is the source's `source_failed` gap, which
   names those seconds. A configure of CMake or Meson that fails, but a preset's, runs once more, in a second container where
   Daodan installs the [system packages it lacks](../../reference/build-tools/cmake.md#system-packages-the-configure-lacks).
   One that passes does so where no configure of the same tool builds a program that a menu entry opens.
   Among the commands:
   `npm query`, `tsc --showConfig`, `cargo metadata`, `go`, a Gradle init script, `mvn help:effective-pom`, `sbt`,
   `dotnet msbuild`, the CMake file API, `meson introspect`, `bazel query`, `make -pnk`, `zig build --list-steps`,
   `just --dump`, `mise tasks ls`, `task --list-all`, `docker-compose config`, BuildKit's Dockerfile frontend
   (`dockerfile.VERSION`). The command files they list become `command_files`
   ([ADR](../../adr/2026-12-05-take-command-nodes-from-the-build-tool-first-and-read-files-statically-as-a-fallback.md)).
   Each tool's card is in [Build tool cards](../../reference/build-tools/README.md).
   The `mercury-ci-files` reader reports recognized pipelines outside the supported set from the snapshot.
   In the container, `mercury-ci` reads GitHub, Forgejo and Gitea Actions, `.gitlab-ci.yml` and SourceHut
   manifests. It retains each external action ref and associates literal setup versions with their steps. The version that
   a Windows or macOS job sets up counts only where no job that Daodan can run sets that tool up and no other source gives
   its version ([example](../../reference/tool-playbook.md#ci-evaluation--apt-prerequisites)).
   A separate `mercury-yarn` command reads registry origins and checks local paths before any restore.
   Both use Mercury's verified archive. Project bot settings cannot disable extraction or request outbound access.
   The Bash grammar identifies commands in the resulting script values. A GitHub step that needs an
   expression records a reason to skip replay. Its commands before the statement with the expression are still read for
   the tests they run. GitLab variable substitution supports a single pass over
   `$NAME`, `${NAME}` and `$$`. Other forms and unknown variables remain marked as computed. A service image that
   names an unknown variable gives a `model_partial` gap and no service.
   Mercury takes constraints from explicit declaration fields. Comments, descriptions and
   lockfile format numbers supply no runtime version. Malformed files have a gap at the affected path.
5. **Join.** `premap.join` keeps one entry per fact, keyed by `IDENTITY` per facet (`excluded`, `units`, `workspace`,
   `toolchains`, `tests`, `test_profiles`, `starts`, `builds`, `command_files`, `targets`, `services`, `configured_services`,
   `workflow_triggers`, `compose`, `ci_builds`, `ci_jobs`, `ci_steps`, `docker_builds`, `profiles`, `node_declarations`, `packages`,
   `package_graphs`), with the sources that state it. Where two sources disagree on a field, the value of the higher
   rank stays (`RANKS`: `model`, `reader`, `scanner`; between equals, the earlier in `SOURCES`) and the other goes to
   the entry's `conflicts`; a unit's `registries` add up. The header's `excluded` enters as the source `list_files`.
   A source that answers for every unit or gap of a kind at a path (`covers`) closes what the other sources state
   there: their units of that kind become `superseded` gaps and their gaps of that kind go (Gradle's model: the Java
   version of each build it configured); a `model_unit_missing` cover means the module graph asks that source for no
   unit there (Gradle: a TestKit fixture among a configured project's resources). It can also answer for every package
   of a file, and the rows that the others read there leave the map (the go command: each `go.mod` it read).

   **Example.** `examples/demo` is a member of the shop's Go workspace and replaces `wire` with a fork. Mercury does not
   open that folder and lists `wire` for `app`. Go lists the fork, so the row of `wire` leaves the map. Where Go could
   not read a `go.mod`, the rows of Mercury stay.

   **Example.** Daodan's own reader finds the name `shop` in a build file, and the build tool, asked in the
   container, answers `shop-api`. The module is called `shop-api`, because the tool knows what the build really
   makes. The record keeps `shop` too, under `conflicts`, with the source that said it.

   Two spellings of one Python constraint are no disagreement (`versions.library_request`).

   **Example.** One reader gives `>=4,<8` for the shop's `gadget` and the other `<8,>=4`. The package has one version and no
   conflict. If the second said `<9,>=4`, the entry would keep it under `conflicts`.

   After the join, `premap.desktop_entries` puts a start on the `desktop` surface where a desktop entry of the project
   runs its program alone, outside a terminal ([example](../services/desktop-windows.md#the-path-of-one-app)). It adds
   no start.

6. **Per-unit `run`.** `_run_facts` marks each unit whose model or index exists only when the build runs project code
   (`EXECUTES` by unit kind).
7. **Sync.** `modules.ensure_structure` takes the pre-map just obtained and publishes the enriched graph once.
   `modules.sync_with_premap` uses the same path for a supplied model. `premap_digest` binds the structure to
   the model, workspace, packages, toolchains, exclusions and gaps. Changed or removed on-disk evidence
   invalidates the structure. An in-memory model can still receive edges before a pre-map file exists.
   Workspace membership supplies `contains`,
   model references supply `declares`, and a package belongs to the unit of its use site when that unit is unique.
   The second write resolves imports and calls against these same physical scopes.
   Any other write of the graph (`modules.write_graph`: a proposal, a forced build, a stale graph) applies the
   pre-map beside the manifest in the same way when it is bound to the same snapshot.
8. **Technologies.** `technologies.ensure` gives each module the technologies with a `declared` sign in its files; a
   package that stands in a file only to have its version does not make that file's module the owner, nor is it one of its
   `libraries`: a version catalog (`*.versions.toml`, `Directory.Packages.props`, the `msbuild-sdks` of `global.json`), a
   pnpm or Yarn catalog, a file that pip takes only as a constraint. For the last two the row says it: it has a `catalog`,
   no `version_from`, and its own file is not in its `used_in`. Entries with only `mentioned` signs stay under `mentioned`.
   Each sign carries `scan`, the pre-map `inputs_digest` of the scan that made it. For build modules, `technologies._resolved_libraries`
   follows each member's graph to give the direct and transitive packages in `resolved_libraries`. The original
   requirements stay in `libraries`, including separate groups, markers, aliases and target constraints.
   An npm lock location supplies a resolution. It cannot prove which of two differently constrained
   requests is satisfied or whether the package was installed. An installed tree supplies
   `installed_libraries`. An observed reference is evidence from the index or a run.

   **Example.** The shop's `pnpm-workspace.yaml` gives a version to `react` and to `vue`, and only `ui/package.json`
   takes one, React's. React is a library and a technology of `ui`. Vue is of no module, and the root has neither.

   `libraries` starts with what the module asks for. What only its dependencies need, the `// indirect` lines of a
   `go.mod`, comes after. The commands step gives a model the first 20 (`commands.LIST_ITEMS`) and `daodan/ui` the first 12.

   **Example.** The shop's `go.mod` asks for 2 modules and lists 30 more as `// indirect`. The model sees those 2 first,
   then 18 of the others and `+12`.
9. **Questions on the modules** (`FindModules.TASKS`). `runnable` asks what each module is, for the plan of step 7 and
   the views (above). `compose_services` asks which module each Compose service starts, for the map
   ([below](#which-module-each-compose-service-starts-compose_services)). Each has its own record. A failed or partial
   answer leaves the build model current.
10. **UI detection.** `ui_context.ensure` caches `ui.json` (below).

### Fast scan

The inventory includes the version files of nvm, nodenv, uv, asdf, mise, proto, rustup and Pipenv.
Changing their contents invalidates the build model even when the byte count stays the same. A Node
installation timestamp schedules a later restore. An identical installation updates the time shown
on read while retaining the technology input digest. Changed packages still invalidate that digest.

`pipeline.initial_map` uses `fast_scan=True` for the App, MCP, refresh and the default
`snapshot write`. The CLI's standalone `--no-engine` keeps tool-backed discovery
because it schedules no follow-up pass. With `fast_scan=True` the step gets `runner=None` and makes no Step 4 model
calls under shared engine settings (`DAODAN_TASK`, `DAODAN_PROFILE`, `DAODAN_ENGINE`), writing or keeping stubs (while
preserving any fresh `ran` records from an earlier full pass) unless a task-specific `DAODAN_TASK_<NAME>` or UI engine
variable explicitly asks for that task. The
readers run, each model source with commands for the project records `not_run`, and the map opens.
A `model_not_run` gap with the cause `deferred` explains the deferral and gives its remedy; the plan keeps the source's
action `pending`, and `premap.state` counts these sources in `pending_sources`.
When an expected unit or workspace is absent, `model_unit_missing` identifies its manifest, the source state and a remedy.
A manifest a reader cannot read, while its build tool has not run, has its `manifest_unreadable` instead.
A syntax reader uses `manifest_syntax.tree` for strict parsing. Command readers can inspect individual subtrees.
In a full pass (`resolve_edges.py --pass`), Step 4 uses the runner to retry `not_run` sources unless the
container remains switched off (`DAODAN_CONTAINER=off`) and that is the recorded cause. A run starting
after Step 4 reads the available facts and keeps the pending work visible.

**Example.** You open the shop for the first time, and `web/` is not a module yet. Daodan lets npm itself say what
`web/package.json` describes, and npm has not run so far. The gap `model_unit_missing` names the file and tells you to
complete the scan with the container enabled.

A file outside every build unit can appear under a virtual source tree. When assigning technologies,
`technologies.owned_files` keeps a nested `pyproject.toml` and its sibling `uv.lock` together and respects
the pre-map's groups of requirements files. The virtual root cannot claim another folder's Python
declarations merely because its model is pending. The project keeps the signs and Step 9 can still
read declarations without an owning module.

The pre-map lists image registries as preparation services. `technologies.json` keeps their
`image_registries` sites with the host and a basis of `explicit` or `default`. The latter uses Docker's
short-name resolution for a clean environment. A possible local build without an explicit pull, a
disabled pull or an unresolved registry leaves the origin open. These facts cannot add a runtime
call or a network permission. See the [registry cases](../../../benchmarks/stack-coverage/registries.md).

The following table describes what a
person sees when opening a map before the container pass. The full scan replaces the pending view.

| Family | Available when the map opens | Supplied by the tool in the container |
|---|---|---|
| Go and Rust | Manifest paths in gaps; Cargo tables, constraints, targets, aliases and lines from the stack step's Stack Analyzer | Go modules, crates, workspace members and local dependencies |
| Maven, Gradle, sbt and Clojure | Literal package and toolchain declarations where supported | Reactor and build projects, sbt project names and edges, tools.deps units |
| .NET and Visual C++ | XML package references and Visual C++ project declarations | Solution membership for `.sln` and `.slnx`, SDK projects and MSBuild references |
| CMake, Autotools, Meson, Make and Bazel | Static configuration and commands where available | Configured projects, targets and build relationships |
| Node and Deno | npm declarations and scripts, standalone Nx declarations and Deno units | [The project's Node manager](../../adr/2026-12-21-query-node-projects-at-their-declared-workspace-scope.md) supplies package and workspace evidence, alongside Nx, Lerna and Angular models |
| Python | Units outside frozen uv projects, requirements and literal settings | Frozen uv units and membership, evaluated tox settings |
| Dev Containers | Lifecycle commands, the servers among them, the image and the published Features of `devcontainer.json`, and the language release that an official one installs. The module shows it where no other file of that folder or above states one, and [most installations do not follow it](../../reference/tool-playbook.md#ci-evaluation--apt-prerequisites) | Nothing: the official CLI is not run |
| Docker and Compose | Literal Compose service declarations | Resolved Compose configuration and external base images from BuildKit |

A failed source, an unreadable declaration, a partial model result, a command without its origin, a tsconfig no unit
holds, and a script that starts nothing or a start without its build carry a cause and a remedy in both records
(`_REMEDIES`, by kind). The adapter's advice takes precedence over general recovery instructions.

Indexers take their build roots from the recorded units and workspaces. A model can finish before the
container becomes unavailable for indexing. In that case the roots remain in the pre-map and the index
stage reports the container error and its remedy.

### Evidence for declarations

The module graph retains each manifest’s dependency names until the package facts have been emitted.
Files sharing a directory can declare separate constraints. A local Deno import map owns the aliases it declares; an alias of an `npm:`, `jsr:` or URL specifier is not a package.
A package's `ecosystem` is the namespace its manifest's tool names it in, not the host it is fetched from.
A dependency taken from a repository or a URL (an npm Git URL or hosted shorthand, a PEP 508 `name @ URL`, a uv git or URL source, a Cargo, Mix or Bundler git source) is a package of that ecosystem, with the version its manifest writes, if any.
The graph skips local name matching for remote PEP 508 references in `pyproject.toml`, `setup.cfg` and `setup.py`,
Poetry `git` and `url` tables, uv repository sources, pub `git` and `hosted` sources, SwiftPM `.package(url:)`,
Bundler and Mix git sources and Zig URLs.

**Example.** `api/pyproject.toml` takes `widget` from a Git address, and the project also has a package of its own
called `widget`, in `libs/widget`. The same name does not make them the same code, so that line gives no arrow from
`api` to `libs/widget`. If the file asked for plain `widget`, the arrow would be there.

The Python reader requires a `setup()` call in the syntax tree before `setup.py` can declare a unit or
set the working directory for a nested `conftest.py`. A call with no static name still declares a unit
with a gap. The reader takes literal `install_requires` and `extras_require` from the same tree.
For strings and items in lists or tuples, pip's line reader handles multiline declarations, continuations
and comments. Each requirement is validated separately, preserving URL fragments such as `#subdirectory=pkg`.
Computed requirements leave a gap with a remedy. Conditional Python sources can give both a local edge
and an external package. Frozen uv projects take their local edges from uv.
Cargo's model links only path dependencies.
Go and Cargo also give the folder of each local dependency, so two workspaces of one repository can hold modules or
crates of the same name ([decision](../../adr/2026-12-21-keep-the-resolved-directory-on-local-dependencies.md)).
Zig has no package ecosystem, so its URL dependencies are no package.
Where a unit's packages come from is its `registries`. The facet `package_origins` says which package each source gives:
a row for a folder, or for a requirements file, with the origin of each package that a lockfile, the manager's own model
or a declared URL names (`file:` for a path). `@scope/` stands for an npm scope, `*` for every package when a
configuration sets the registry and `==` for every other package of a lockfile that takes them from the public registry.
`?` stands for a package that a lockfile holds without an address, and that no other lockfile of the folder holds with one:
only the settings can say its registry, and `==` does not speak of it
([origins.py](../../../daodan/core/premap/origins.py)).
The origins of `yarn.lock`, `Cargo.lock`, `Pipfile.lock`, `pdm.lock`, `pylock.toml` and `pylock.*.toml` are the ones that
[Step 3 read](03-recognize-stack.md#lockfiles).
Of two origins of one name, the one that is not public stays. In `Cargo.lock` a crate of the workspace has no source, so
it does not take the place of a published crate of the same name
([example](../../reference/build-tools/cargo.md#in-the-pipeline)).
A lockfile is read also where its `package.json` or `pyproject.toml` is missing or no parser can read it.

**Example.** The shop moved from npm to Yarn and left its `package-lock.json`, which takes every package from npm (`==`).
`yarn.lock` holds `@shop/ui` without an address, and `.yarnrc.yml` gives the scope `@shop` a private registry. `@shop/ui`
has `?`, so the dependency check takes the registry from `.yarnrc.yml` and never compares the package with the public one.

**Example.** The shop's service and test runner both require the same version of a library. Daodan follows
each path and shows production and development together. Another version with no path stays unclassified.

[Mercury's bridge](../../../daodan/core/mercury.py) follows each group from the roots of one lockfile with
`graph_algorithms.reachable`. Yarn descriptors and Bun slots preserve the selected package until after the walk.
uv supplies the local project's groups. Cargo and Bundler use the corresponding manifest declarations.
A missing link prevents a development-only claim. The [format table](../../upstream-gaps.md#lockfile-readers)
lists the limits of each reader.

The facet `lockfiles` has the releases that each lockfile records, with the groups derived from
[Step 3 evidence](03-recognize-stack.md#lockfiles). It says what the project asks to install. A graph in `package_graphs`
is the answer of the project's own tool, and neither one is an installation.
Source locations come from the format parser or an unambiguous syntax node.
A missing or ambiguous location leaves the file as evidence without a line.
The graph digest includes workspace, package and gap facts so a completed model replaces the pending view.

### Static manifest declarations

`documented_setup` checks Markdown README code blocks for a single literal
shell invocation of a local script. A matching snapshot entry supplies its
digest. The source records a cited, optional preparation for that folder
without inspecting script output. See the [selection rule](../../adr/2026-12-22-offer-local-setup-scripts-by-citation-and-content.md).

Both scans read the following declarations from syntax trees. A computed value outside the supported literals
leaves a `manifest_partial` gap with the file, cause and remedy. Reading a manifest never executes it.

- Ruby uses the arguments to `gem` in a Gemfile and the block parameter of `Gem::Specification.new` in a
  gemspec. The module gets the specification name, literal dependency names and requirements, and local paths.
  A declaration under a condition or a loop, or one dependency declared with different requirements, keeps its
  name without a version and leaves a gap. Step 3 can still have read a version for it. A Bundler
  git source (`git:`, `github:`, `gist:`, `bitbucket:`) marks the dependency as a repository: no unit of the project
  takes it by its name, and it stays a `rubygems` package.

  **Example.** A Gemfile asks for `widget` 1.2, and for `gadget` 2.0 only when the variable `CI` is set. The module
  lists both. For `gadget`, `manifest_partial` says that only Ruby can tell whether the line applies: Daodan reads the
  Gemfile and does not run it.

- SwiftPM uses the `Package` declaration and the `.package` calls in its dependency array. A path links a
  local module. A URL identifies a package, with its version requirement when present (`from`, `exact`, a
  range or `.upToNextMajor`), written as its kind and bounds, by this reader and by step 3. Branches and revisions
  identify commits. A change to the `dependencies` of the variable bound to the declaration, outside it, leaves a gap.
  The Swift tools version comes from the directive in the first line comment.

- Mix uses the keyword list returned by `project/0`. It reads `app`, `apps_path` and the dependency tuples in
  `deps`, including a list returned by a local zero-argument function. Path and umbrella options link local
  modules. A `git:` or `github:` option marks the dependency as a repository: no unit of the project takes it
  by its name, and it stays a `hex` package. The `tag`, `branch` or `ref` of a repository is no version. Unrelated
  tuples in aliases or other functions do not contribute packages.

- Terraform links a local member only for a literal `./` or `../` source on a top-level `module` block.
  A `source` key inside an object belongs to that object. A `.tf.json` file is read the same way with JSON.

- Zig reads the root `.name`, the local paths and the URL dependencies under `.dependencies` from the anonymous
  struct in `build.zig.zon`. The [Zig model](../../reference/build-tools/zig.md) lists the steps of `build.zig`.

### Manifest registration without a parser

In both scans the manifest path establishes a unit. The folder supplies a display label. A
[`manifest_partial` gap](../../upstream-gaps.md#manifest-coverage) identifies the unsupported declaration.

- A `.cabal` file registers a package folder. Its declared name and build dependencies remain unknown.
  Stack workspace membership comes from `stack.yaml` independently.

- A `dune-project` file registers its project folder. Its declared name remains unknown.

### Python workspace scope

For [Python](../../reference/build-tools/families/python.md#the-model-step-4), a project with a sibling
`uv.lock` and its selected workspace projects wait for uv to supply their units and local edges. The host can
still report declared requirements and scripts. Build settings augment the units uv reports. Projects
outside the scope of a frozen uv model keep their declared units. For direct local
dependencies, `uv tree` supplies the name and the matching `uv export` supplies a
[resolved directory](../../adr/2026-12-21-keep-the-resolved-directory-on-local-dependencies.md) when unique. The graph matches
the name in `depends_on` and the optional path in `dependency_roots` together.

Test dependencies that require tox
evaluation wait for `tox config`.

### Canonical module taxonomy (`module_taxonomy.py`)

[`daodan/core/module_taxonomy.py`](../../../daodan/core/module_taxonomy.py) is the one owner in code of the
classification of a build unit (`CATEGORIES`, `MODULE_KINDS`, `SUPPORT_KINDS`, `RUNNABLE_KINDS`, with `SURFACES`
imported from `registry_build`), of `validate_module_classification`, `unit_key`, `duplicate_unit_identities`,
`ecosystem_family` and the 18 `MODULE_EDGE_KINDS` of the reference corpus. The delegated tasks `runnable` and
`commands`, `project_rows.py` (`from_legacy_type`) and the corpus verifiers in `tests/references/` import it. The
`runnable` prompt (`runnable.SYSTEM`) writes the same words out, with the boundary cases between kinds.

Step 4 does not classify: `modules.json` holds no `category`, `kind` of that taxonomy, `surfaces` or `runnable`. The
meanings, the table of `unit_key` forms and the edge kinds are in [Modules](../../concepts/modules.md); the decisions
are [Preserve technical module identity across nested builds](../../adr/2026-12-21-preserve-technical-module-identity-across-nested-builds.md)
and [Classify modules with `runnable` v10](../../adr/2026-12-09-classify-modules-with-runnable-v10-on-the-canonical-taxonomy.md).

### Which module each Compose service starts (`compose_services`)

| Aspect | Value |
|---|---|
| **Purpose** | Compose says which image or which folder a service runs, and no tool says which module of the project that is. [`compose_services`](../../../daodan/core/delegated_tasks/compose_services.py) asks a model ([ADR](../../adr/2026-12-28-ask-a-model-which-module-each-compose-service-starts.md)) |
| **Input** | `given`: the repository's name at its origin, else its folder's name. The modules the build tools declare, numbered, each with its kind, folder, manifest, count of source files and whether a start is known. The Compose services, numbered, each with its image or its build folder and Dockerfile, the first 160 characters of its command, its Compose file and the services it waits for. No source file. A value from an environment file stays its variable, except a boolean word and a number of at most five digits, which Compose needs for ports. The words of a command pass the secret check one by one and together, before the cut. A service that only a CI step starts has no command here, because Compose writes in it the values of the step's environment |
| **Calls** | One, with all the modules and all the services. Services that do not fit in 24,000 characters go in more calls, each with all the modules. The services always have room for 12,000 characters, so with many modules a call is longer. With no Compose service, none |
| **Answer** | For each service, `whose` (`project` or `others`) and `module`: a number of the list, or 0 where no module of the list is what it starts |
| **Checks** | `check` drops an answer for a service that is not in the list, a second one for the same service, one whose module is not in the list and one that gives a module to somebody else's product (`box_modules_dropped`). A service left without an answer is told (`box_modules_unanswered`), and the next analysis asks again |
| **Asked again** | When the modules, the services, the project's name, the engine or the version of the task change, a call failed or a service has no answer |
| **Effect** | `visual.build_envelope` draws `on` from the module to the service: `inferred`, `generators: ["model"]`, with the service's own line as evidence. A service of others, or one that starts no module of the list, gets no relation. No module, command or plan changes |
| **Measured** | [40 projects, 183 services, three times](../../../benchmarks/service-modules/README.md#result), on the Janura model on 28 December 2026: right on 172, 171 and 168. The better of the two rules without a model is right on 162 |
| **Tests** | [`tests/test_box_compose_services.py`](../../../tests/test_box_compose_services.py), with recorded answers |

For the shop of the [contract](#contract), after the fixed instructions (`compose_services.SYSTEM`), the model receives this
text and answers with this JSON:

```text
Project: example/shop

## Modules
[1] shop-admin: npm-package, folder admin, admin/package.json, 4 source files, starts a program
[2] shop-api: python-project, folder api, api/pyproject.toml, 12 source files

## Services
[3] admin: image example/shop-admin, in compose.yaml, waits for [4]
[4] db: image postgres:16, in compose.yaml
```

```json
{"services": [{"service": 3, "whose": "project", "module": 1}, {"service": 4, "whose": "others", "module": 0}]}
```

**Example.** The shop publishes one image, `example/shop`, that holds the API and a worker. The service `jobs` runs it with
the command `python -m worker`, and the model answers the module `shop-worker`. If it answers number 40 and the list ends
at 12, Daodan drops the answer. `box_modules_dropped` says why, `box_modules_unanswered` names `jobs`, and on the
map `jobs` stays without the relation.

### The `ui.json` record

`ui.json` holds what [`daodan.ui`](../../../daodan/ui/README.md) detects of the project's user interfaces: `state`
(`ran` or `stub`), `stack`, `targets`, `gaps` and `inputs_digest`. The detector reads a packet of the records of
Steps 1 to 4 and hash-verified file snippets; nothing executes. No model is pinned by default
(`ui_runtime.GGUF_ASSET` is `None`); how a person configures one, the guards and the provenance are in
[AI touchpoints](../services/ai-touchpoints.md#ui-detection-model). `inputs_digest` covers those records and the engine:
changing either asks again. `pipeline.plan`, the dynamic step and `visual`
read the record; `script_discovery` turns its targets into start proposals (`ui_context.merge_proposed_starts`).

## Gaps

The record of a gap is in [Gaps](../../concepts/gaps.md). Each source of the pre-map ends in one state (`ran`,
`not_needed`, `not_run`, `failed`, `unavailable`), kept under `sources` with its rank and seconds.

| Record | Kind | Cause |
|---|---|---|
| `premap.json` | `model_not_run` | A source's model commands did not run: no runner (fast scan), or no container, with its cause and remedy |
| | `model_unit_missing` | A model supplied no unit or workspace for a manifest that requires one, and named no failure at that file or its folder nor answered that no unit belongs there (`covers`); while the source has not run, a file a source cannot read has its `manifest_unreadable` instead; the remedy follows the source's state |
| | `source_failed` | A source raised, or stated a facet outside `IDENTITY` |
| | `source_unavailable` | A source's tool could not be installed; the remedy says how |
| | `superseded` | A unit that a reader stated in a folder where a model source answers for every unit of that kind without it |
| | `not_executed` | A Cargo build script, a `setup.py`, a build backend, a makefile or an install script is read and not run: what it computes is unknown |
| | `manifest_partial` | A declaration the reader cannot read whole: a computed or dynamic field, a requirements file directive, a Gradle dependency that is no literal coordinate or catalog use |
| | `deno_specifier_unread` | Deno's `npm:`, `jsr:` and URL import specifiers, whose packages and versions are not stated |
| | `code_outside_units` | Files of a language that no unit able to index it holds, per outermost folder |
| | `no_analyzer` | Unread files of a programming language that no analyzer lists |
| | `attributes_unread` | The inventory's `excluded_unknown`, restated |
| | `approval_required`, `host_denied` | A model command needs a network host nobody approved, or one the person refused ([Container & Egress](../services/container-and-egress.md#network-egress-with-approval)). Step 4 retries with a runner when an answer recorded by `premap.egress_state` changes |
| | the inventory's kinds | The header gaps of [Step 1](01-list-files.md#gaps), restated with source `list_files` |
| `modules.json` | `manifest_unreadable`, `directory_missing` | A manifest that cannot be parsed; a unit whose folder is absent from the snapshot |
| | `member_missing`, `evidence_missing` | A member or an evidence line of a declared or proposed module does not resolve |
| | `dependency_ambiguous`, `dependency_unresolved` | A dependency that several units match; a path dependency with no unit at its path |
| | `modules_unreadable`, `proposal_superseded` | `codebase-modules.json` cannot be read; a proposal the project declares itself |
| | `ownership_ambiguous` | Files whose folder several build modules claim equally |
| `technologies.json` | `signs_kept` | The scanner failed. Retained signs require an existing file in scope. A host mention also requires the same stack input digest and a matching version and catalogue pair |
| `runnable-box.json`, `compose-services-box.json` | the `box_*` kinds | An answer, or a part of it, that is missing or was dropped ([list](../../reference/gap-kinds.md)) |
| `ui.json` | `ui_model_unavailable`, `ui_runtime_error` | No model is configured (`stub`, no targets); the configured engine could not be built |
| | `ui_model_error`, `ui_model_malformed`, `ui_command_rejected` | The model call failed; its answer, or one target of it, is not of the expected shape; a target's start command cannot be built or was refused, and the target is kept without it |

**Example.** One folder holds a `composer.json` and a `pyproject.toml`, so two modules start in the same place. Daodan
gives files to modules by folder, so it lists `main.py` under both, and `ownership_ambiguous` gives the two names. A
file in `lib/`, which has a `pyproject.toml` of its own, belongs to `lib` alone.

[Gap kinds](../../reference/gap-kinds.md#find_modules) has more examples: a build tool that never started and one that
failed, a listed folder that is not there, a shop with no UI model.

Without a container no model command falls back to the host. `premap.json` holds build facts only: routes, pages and
UI events belong to Step 6.

## Handoffs

- [09 · `check_dependencies`](09-check-dependencies.md) reads the recorded versions, including npm locks,
  installed packages and registry tag observations. Kiri also performs a narrower [pre-installation check](../services/security.md#before-an-npm-restore).
- [05 · `link_calls`](05-link-calls.md) reads the build units, the toolchains and the Dockerfile stages.
- [06 · `find_entry_points`](06-find-entry-points.md) reads `premap.json` for toolchains, declared `packages` and the
  restores a source refused (`preparation.refusals`).
- [07 · `run_and_observe`](07-run-and-observe.md) reads `tests`, `starts`, `builds`, `targets`, `services` and
  `ci_steps`, `technologies.json` and `ui.json`.
- [08 · `assemble_graph`](08-assemble-graph.md) completes `modules.json` with the `imports` and `calls` edges
  (`modules.ensure_graph`; any reader of the module graph can trigger the same call earlier).
- [Pipeline orchestration](../services/pipeline-orchestration.md) supplies the runner (`pipeline._runner`) and
  describes `CatalogRouter`.

---

[Reading guide](../../README.md#l3--architecture) · [Which function does a call reach? →](05-link-calls.md)
