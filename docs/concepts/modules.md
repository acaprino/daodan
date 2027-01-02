# Modules

[← Gaps](gaps.md) · [L2 · Concepts 4 of 5](../README.md#l2--concepts) · [Data model →](data-model.md)

A **technical module** is a unit that can be built, run or used independently. A web application,
an API, a reusable library and a Terraform configuration can each be a technical module.
A library needs no start command. Technical identity follows evidence from the project.

A technical module can itself contain technical modules. A build may include a library
that in turn registers plugins. Each keeps its own identity and owns its own files.
Record each direct membership with its evidence. A child of the library becomes a direct
member of the outer build only if that build also registers it. Folder nesting determines
file ownership. It cannot establish membership, a dependency or a functional grouping by itself.

An independently usable development environment or orchestrator can be a technical parent.
Check what the tools actually configure and which members they identify. A package manager
version or an empty lockfile importer alone leaves both questions open. If a probe fails,
preserve the declarations and report the gap.

A Node package outside a workspace can still own a module. When a workspace omits it,
Step 4 looks for its own dependencies and script source within its nearest package boundary.
After a failed probe, the package also needs its own lock, a script or public entry, and
no other package in that manager scope. A workspace definition leaves the decision
to the manager. A package with a `workspace:` request needs evidence of its own
start and build. If the inventory contains exposed script sources, at least one must
parse. The declaration keeps its gap and cannot establish membership or a resolved
dependency. See [Node project scope](../adr/2026-12-21-query-node-projects-at-their-declared-workspace-scope.md).

A **functional module** groups the parts that carry out a responsibility. In the
[example shop](../overview/what-is-daodan.md), “Orders” can include the web form, its API
handlers and part of a shared library. A payment function can also coincide exactly with
one technical module. Either way, file ownership and the technical count stay unchanged.

Workflows, work cards and semantic analysis supply evidence for functional boundaries.
Step 4 preserves explicit declarations and proposals. Inferring functions belongs to flow
analysis. A folder name alone cannot establish one.

To follow a request between the two modules, see [Flows and links](flows-and-links.md). To see how Daodan
finds the modules themselves, see [Module discovery](../architecture/steps/04-find-modules.md) and the
[data model](data-model.md).

## What a module is

`modules.json` records four kinds of node. Its existing wire names distinguish structural
nodes from logical groupings. In particular, `nature: virtual` denotes a structural container
such as a workspace or a fallback source tree. It establishes no functional boundary.

| Module | Where it comes from | `provenance` | `nature` |
|---|---|---|---|
| Build unit | a manifest that a build tool reads, such as `package.json` or `Cargo.toml` | `build` | `concrete`; `virtual` when it is made only of workspace manifests (`pnpm-workspace.yaml`, `go.work`, a `.sln`) or is an unnamed workspace root |
| Source tree | code or runtime files that no build unit at the root holds | `virtual` | `virtual` |
| Declared module | `codebase-modules.json` at the project's root, written by the project | `declared` | `logical` |
| Proposed module | the proposals ledger `proposals.json` beside the snapshot, written from a model's answer | `proposed` | `logical` |

The first two are the *physical* level: they follow folders, and every file belongs to them by its path. The last two
are the *logical* level: a responsibility that a person or a model names, with members that are files, folders or
symbols (`path::Symbol`).

Three rules hold everywhere:

1. **A technical module needs evidence of independent use.** A project with `src/auth/`,
   `src/billing/` and `src/orders/` under one `pyproject.toml` has one build unit. A split by responsibility is a
   declared or proposed module. See the
   [ADR](../adr/2026-12-09-take-modules-from-the-build-and-pagerank-only-as-a-reading-order.md).
2. **Facts first, judgement after.** Code gathers what is certain: manifests, folders, languages, dependencies,
   declared commands. The role of a unit (see [Classification](#classification-category-kind-surfaces-runnable)) is
   a model's judgement, checked against fixed constraints.
3. **Nothing is lost silently.** What cannot be established is a [gap](gaps.md) with its cause.

## The build unit

Build tools supply units from their models in the container. Host readers use format parsers and syntax trees
for declarations outside those models. The following manifests identify the projects involved.

| Ecosystem | Manifests |
|---|---|
| JavaScript, TypeScript | `package.json`, `pnpm-workspace.yaml`, `lerna.json`, `deno.json`, `deno.jsonc`, `project.json` (Nx), `angular.json` |
| Python | `pyproject.toml`, `setup.cfg`, `setup.py` with a `setup()` call |
| Rust, Go, Zig | `Cargo.toml`, `go.mod`, `go.work`, `build.zig.zon` |
| JVM | `pom.xml`, `build.gradle`, `build.gradle.kts`, `settings.gradle`, `settings.gradle.kts`, `build.sbt`, `deps.edn` |
| .NET, C, C++ | `*.sln`, `*.slnx`, `*.csproj`, `*.fsproj`, `*.vbproj`, `*.vcxproj`, `*.vcproj`, `CMakeLists.txt` |
| Others | `composer.json`, `Gemfile`, `*.gemspec`, `pubspec.yaml`, `melos.yaml`, `Package.swift`, `mix.exs`, `*.cabal`, `stack.yaml`, `Project.toml` (Julia), `dune-project`, `buf.yaml`, `*.tf`, `*.tf.json`, `plugin.toml` |

During a [fast scan](../architecture/steps/04-find-modules.md#fast-scan), a project awaiting its tool has
a gap with the manifest, cause and remedy. The full pass adds the model's units, such as npm packages, Go modules
and CMake targets. It updates file ownership and dependency edges for those units.

A unit whose folder is absent from the snapshot is the gap `directory_missing`; a manifest that cannot be parsed
is the gap `manifest_unreadable`.

### What is not a module

- **A folder without a manifest**, such as `scripts/` or `src/controllers/`, and a grouping folder such as
  `packages/`. Its files belong to the build unit whose folder holds them.
- **A member that a glob only selects.** A workspace pattern such as `packages/*` selects the units found there; it
  declares none. A member named without a glob and absent from the snapshot is the gap `member_missing`.
- **A supporting file on its own.** A requirements list describes an environment. Adjacent Python
  source gives the installer a usable project to describe. A valid Terraform configuration can
  stand alone even when it calls no local modules. Comments alone supply no configuration.
- **A file name or folder label.** A Compose service that can run independently is a technical
  unit. Its image can come from an external registry. A Dockerfile, Helm chart or CocoaPods
  declaration needs evidence of the corresponding build, distribution or usable target.
  Keep the declaration and its links visible while that evidence is missing.
- **An assumption about ownership.** Apply the same evidence rule to examples, templates,
  generated files, caches and vendored code. A separate library can be maintained by the same
  team. An external relationship preserves analysis of the files and the link to the consumer.

Where the root holds no build unit and some file with a language, or a runtime file, lies outside every build unit,
Daodan adds one module of provenance `virtual` and kind `source-tree` at `.`, so that those files have an owner.

### Manifests that share a folder

Complementary declarations in one folder share a unit. Independent model targets and project files can share
a directory and retain their own identities. For merging declarations, `pnpm`, `lerna`, `nx` and `angular` count as
`npm`, `rubygems` as `bundler`, `melos` as `pub` and `stack` as `cabal`; every other ecosystem is a family of its own.

| Manifests in one folder | Result |
|---|---|
| Same family (`package.json` with `angular.json` or `pnpm-workspace.yaml`; `pyproject.toml` with `setup.cfg`) | One unit. Its `manifests` lists them all; the first name found is the unit's `name`, a second one becomes an alias. |
| Different families (`composer.json` and `package.json`; `Cargo.toml` and `package.json`) | Distinct units, one per family. |
| Independent project files (several `.vcxproj` or `.csproj`) | Distinct units with their own project evidence. |

## Identity: `id` and `unit_key`

The key of a module in `modules.json` is `id`: the name in lower case, with every run of characters other than
`a`-`z` and `0`-`9` turned into `-`. Where two modules give the same `id`, each takes `<id>@<folder>`
(a logical module, `<id>@<provenance>`).

`unit_key` (`module_taxonomy.unit_key`) is the name by which a model is told of a unit and answers about it: the
delegated tasks `runnable` and `commands` compute it for each physical module from its name, folder and first build
tool. The reference corpus uses the same function. `root` is the unit's folder in POSIX form, `.` for the repository
root.

| Unit | Key | Example |
|---|---|---|
| Named, the name is unique | `name` | `@acme/web` |
| Named, another folder has the same name | `name@root` | `app@.` and `app@src-tauri` |
| Named, same name and folder in two ecosystems | `name@root@tool` | `app@.@cargo` and `app@.@npm` |
| Unnamed, alone in its folder | `root` | `services/db` |
| Unnamed, sharing its folder | `root@tool` | `.@npm` |

A name counts as taken also when an unnamed unit sits in a folder of that name. `tool` is the tool as written, not
its family. In `modules.json` every module has a name, so the tasks use only the first three forms. See the
[ADR](../adr/2026-12-21-preserve-technical-module-identity-across-nested-builds.md).

## File membership

- A file belongs to the physical module whose folder holds it at the most specific path: a unit at `packages/cli`
  takes every file under it away from the unit at `.`. Each unit lists the nested units' folders in `excluded`.
- Two units in one folder hold its files at the same depth. `modules.json` then carries the gap
  `ownership_ambiguous` naming them.
- A logical module holds exactly the members it lists. A member that two logical modules list is the conflict
  `shared_member` on both.
- For a logical module, a query also returns in `read_scope` the physical units that own its files, with the
  relation `owned_by`. Daodan computes it; nobody writes it.

## Classification: `category`, `kind`, `surfaces`, `runnable`

Four fields say what a build unit is for. None may contradict another
(`module_taxonomy.validate_module_classification`).

| Field | Values | Constraint |
|---|---|---|
| `category` | `module`, `support` | `module`: code or artifacts of the product, in its runtime or link flows. `support`: a unit outside the product's flows. |
| `kind` | for `module`: `app`, `service`, `worker`, `cli`, `library`, `plugin`; for `support`: `workspace`, `config`, `tooling`, `test`, `benchmark`, `example`, `docs` | The kind must belong to the category. |
| `surfaces` | a list without repeats from `web`, `webview`, `desktop`, `tui`, `android`, `ios`, `windows` | At least one if and only if the unit is `module` / `app`; otherwise `[]`. |
| `runnable` | `true`, `false` | `true` if and only if the unit is a `module` of kind `app`, `service`, `worker` or `cli`. |

The judgement is a model's. The [delegated task](../architecture/services/ai-touchpoints.md) `runnable` sends one row
of facts per physical module and receives the four fields and a one-sentence `description`. With an AI profile
[step 4](../architecture/steps/04-find-modules.md) asks it, and so does `daodan delegate runnable` on request. Its
record, `runnable-box.json`, stays beside the snapshot. Where that record exists, the envelope shows the fields on the
module as `module_category`, `module_kind`, `surfaces` and `runnable`; the prefix is there because `kind` in
`modules.json` is the manifest's format (`npm-package`, `cargo-crate`, `maven-module`). Daodan does not correct the
answer (see [Structural limits](#structural-limits)). See the
[ADR](../adr/2026-12-09-classify-modules-with-runnable-v10-on-the-canonical-taxonomy.md).

### Kinds

| `category` | `kind` | What it is | It is not |
|---|---|---|---|
| `module` | `app` | A program with an interface for a person, on one or more surfaces. | An API server (`service`); a documentation site (`support` / `docs`). |
| `module` | `service` | A headless process that stays up and answers: an API, a backend, a daemon, a proxy. | A job that only empties a queue (`worker`). |
| `module` | `worker` | A background job, queue consumer or helper process, in a build unit of its own. | |
| `module` | `cli` | A command-line tool, or a package whose declared commands include a command line for the product's user, even when it can also be imported. | A package whose only scripts are internal migration or maintenance (`library`). |
| `module` | `library` | Code that other code imports or links, with no command line for the product's user. | |
| `module` | `plugin` | An extension that a host loads: a browser, an IDE, a Tauri application. | A lint or build plugin written only for this repository (`support` / `tooling`). |
| `support` | `workspace` | A root or container with no product code and no start of its own. | A root that holds product code or its own process is a `module`, classified by what it does. |
| `support` | `config` | Configuration, deployment or packaging alone. | |
| `support` | `tooling` | Helpers for developing the repository: lint and build plugins, bundlers of a backend's assets. | |
| `support` | `test`, `benchmark` | A test or benchmark suite with a manifest of its own. | Tests inside a module's folder belong to that module. |
| `support` | `example` | A demo or sample beside the product. | |
| `support` | `docs` | A documentation site, even with a development preview server. | |

### The module a Compose service starts

Each service of a Compose file is a build unit of its own, beside the module whose program it starts. No build tool says that
the two go together. With an AI profile, step 4 asks a model which module each service starts, and the map draws the relation
runs on (`on`) from the module to the service. Both stay on the map. A service that is somebody else's product gets no relation. See
[the question](../architecture/steps/04-find-modules.md#which-module-each-compose-service-starts-compose_services) and
[an example](../architecture/steps/04-find-modules.md#contract).

### Surfaces

A surface is the kind of interface a module shows a person. The registry of technologies
(`daodan/data/service-registry.json`) states the surface of the toolkits it knows.

| Surface | Interface | Toolkits the registry places there |
|---|---|---|
| `web` | pages in a browser | |
| `webview` | a desktop window that renders web content | Electron, Tauri, Wails, pywebview |
| `desktop` | a native desktop window | GTK, Avalonia, CustomTkinter |
| `tui` | a terminal user interface | Ratatui, Textual, Ink |
| `android` | a mobile application | Android, React Native, Flutter |
| `ios` | a mobile application | none |
| `windows` | a window of a Windows-only toolkit | WinUI, WPF, WinForms |

A module that targets several platforms lists every surface. `surfaces` describes the project, not what Daodan can
run.

## Properties of a module

A record of `modules.json` carries these fields. How the envelope shows a module is in the
[visual envelope spec](../specs/visual-envelope.md).

| Field | Meaning |
|---|---|
| `id`, `name`, `named`, `aliases` | The key; the name the manifest states, or the folder's name when it states none (`named: false`); other names that resolve to the module, the folder's name among them. |
| `provenance`, `nature`, `status` | See [Provenance and status](#provenance-and-status). |
| `kind` | For a build unit the manifest's format, joined with `+` when merged manifests differ; `source-tree`; for a logical module `component` or `feature`. |
| `location` | `internal`, or `external` for a declared component that lies outside the repository. |
| `ecosystems`, `manifests`, `registered_by` | The build tools that read the unit; its manifests; the folders of the workspaces that list it as a member. |
| `members`, `excluded`, `files`, `paths` | What the module is made of (for a physical module, its folder); nested units' folders; the inventoried files it owns; the paths to read it by. |
| `languages` | The number of owned files per language, manifests left out. |
| `toolchains` | `{tool, version, declared_in}` for each runtime, SDK or build tool the module needs, including those a file of an enclosing folder declares. |
| `dependencies`, `external` | The dependencies the manifest declares and those the project does not provide. Remote PEP 508 references, Poetry `git` and `url` tables, uv `git`, `url` or `index` sources, pub `git` and `hosted` sources, SwiftPM `.package(url:)`, Bundler git sources, Mix `git:` or `github:` options, Zig URLs and local paths with no unit there remain external even when a unit has their name. What a tool resolves before it reads the dependencies is in neither field: the SDKs of an MSBuild project, the parent of a pom and the BOMs it imports. Nor is a line that `go.mod` marks `// indirect`. The inventory and the dependency check list them all. |
| `description`, `responsibility` | What the manifest says of the unit; what a declared or proposed module is responsible for. |
| `evidence`, `gaps`, `conflicts`, `coverage` | The lines that prove the module; what could not be established for it; members shared with another module; counts of members and files. |

**Example.** `orders` imports the BOM `junit-bom` and uses `junit-jupiter-api`. Its module depends on `junit-jupiter-api`
alone. The dependency check lists both.

### Declared and proposed modules

`codebase-modules.json` has the form `{"schema": "daodan/declared-modules/v1", "modules": [...]}`, with at most 500
records. A record has only these fields:

| Field | Rule |
|---|---|
| `name` | Text of 1 to 100 characters; names must stay distinct once reduced to an `id`. |
| `kind` | `component`, a part with a boundary of its own, or `feature`, a function that cuts across components. |
| `location` | `internal` (the default) or `external`; a `feature` is always internal. |
| `responsibility` | Text of at most 1000 characters. |
| `members` | For `internal`, 1 to 500 paths or symbols: `dir`, `dir/file.py`, `dir/file.py::Symbol`. For `external`, none. |
| `evidence` | References `path`, `path:line` or `path#heading`. For an `external` module they are the internal files that bind to it. |

The proposals ledger holds the same records under the schema `daodan/module-proposals/v1`. A proposal whose name the
project declares gives way to the declared module, with the gap `proposal_superseded`.

## Provenance and status

`provenance` says where a module comes from; `status` says how far Daodan vouches for it.

| `provenance` | `status` |
|---|---|
| `build`, `virtual` | `confirmed`: read from the manifests and the inventory. |
| `declared` | `confirmed` when it cites evidence and every member resolves in the snapshot (for an external module, every evidence line); otherwise `incomplete`. |
| `proposed` | `inferred`; with no evidence, or no member that resolves, `incomplete`. It is never `confirmed`: for that the project declares it. |

A member or an evidence line that does not resolve is the gap `member_missing` or `evidence_missing` on the module.
In the envelope a module's reference starts with its level: `build:<id>`, `virtual:<id>`, `component:<id>`,
`feature:<id>`, or `external:<id>` for an external one.

## Commands of a module

How a module starts and how its tests run are facts of the build tool first, and a judgement only where the tool
says nothing.

1. The pre-map reads each build tool's configuration and states `starts`, `tests` and `builds` per folder.
2. The delegated task `commands` confirms, corrects or adds the starts and tests of each physical module, each with
   the line that declares it (`declared_in`, `has`) or the places a proposal rests on (`rests_on`, `why`). Its record
   is `commands-box.json`.
3. A person, or an assistant through MCP, can state a command for a folder (`daodan/core/commands.py`): kind
   `tests`, `starts` or `builds`, folder, `argv`.

A command of the person has the grade `confermato` (confirmed); one of the assistant or of the task `commands` has
`proposto` (proposed) and runs only after the person confirms it. The order of the sources, the preselection and
the confirmation are fixed by [How commands are known](../specs/pipeline-contract.md#how-commands-are-known). Every
command runs in the container ([safety model](../overview/safety-model.md)).

`commands` is asked for every module, unless its setting selects the per-module planner, which plans only the
modules `runnable` keeps. `runnable` judges each module; selecting among the commands the per-unit task gathered by
that judgement is not applied yet
([ADR](../adr/2026-12-23-plan-module-commands-with-the-model-and-resolve-tool-versions-in-preparation.md)).

## Edges between modules

`modules.json` has five kinds of edge, each with the lines that prove it:

| `kind` | From → to | Source |
|---|---|---|
| `declares` | a build unit → the build unit it depends on | a dependency in the manifest that resolves to one unit of the project, by path or by name within the family; a dependency between two units of the pre-map |
| `contains` | a technical parent → its direct member | a membership declaration or the build model, including nested workspaces |
| `imports` | a module → the module that owns the imported file or symbol | resolved imports of the snapshot |
| `calls` | a module → the module that owns the called symbol | resolved and observed calls between physical units or between responsibility modules, deduplicated by reference and target |
| `uses` | a module → an external module | the evidence lines of the external module |

An edge never joins the physical level to the logical one, except `uses`, which reaches an external module from
either. `declares` and `contains` are `confirmed`; `imports`, `calls` and `uses` are `confirmed` only between two
confirmed modules, otherwise `inferred`. A dependency that several units match is the gap `dependency_ambiguous`; a
path dependency with no unit at its path is `dependency_unresolved`. `imports` and `calls` are written after the
code is read, so a graph marked `structure_only` does not hold them yet. An edge keeps at most 20 evidence lines and
the total count.

A call between two modules over HTTP or a queue is not a module edge: it is a [link](flows-and-links.md). A
framework or a tool that a module uses, and a system the product talks to at run time, are nodes of the map, not
modules of `modules.json`, unless the project declares an external module: see the [map model](map-model.md), which
also holds the edge families.

## The reference corpus

The product and the reference corpus share the classification of a unit and `unit_key`, defined in
`daodan/core/module_taxonomy.py`. Their records differ.

| | The product | The reference corpus |
|---|---|---|
| What it is | what Daodan writes for a run | the answer a correct analysis should give for a public repository, written by hand |
| Files | `modules.json` (`daodan/module-graph/v1`) beside the snapshot | `graph.json` and `commands.json` in `examples/<case>/`, checked by `tests/references/` |
| Key of a module | `id`, a slug of the name | `unit_key` |
| Edges between modules | `declares`, `contains`, `imports`, `calls`, `uses` | the 18 kinds of `MODULE_EDGE_KINDS` |

A case of the corpus names the same things as a person would; the files of a case and the rules they satisfy are
in [Reference corpus](../reference/reference-corpus.md). Its `graph.json` (`daodan/real-graph-expected/v1`)
lists `modules`, each a build unit with `name`, `root`, `tool`, `manifest`, the four classification fields and a
`description`, and `module_edges`. Three points differ from the product:

- **Key.** Every cross-reference (an edge's `from` and `to`, the `unit` and `targets` of a command) must resolve to
  exactly one unit; `unit_key` is the form that always does.
- **Families.** `duplicate_unit_identities` rejects two units with the same folder, family and name, and an unnamed
  unit beside another of its family. It uses the wider families of `module_taxonomy.ecosystem_family`, which also
  join the package managers of one ecosystem (`npm`, `pnpm`, `yarn`, `bun`; `pip`, `poetry`, `uv`; `dotnet`,
  `msbuild`).
- **Edges.** An edge joins two different modules and takes its `kind` from the 18 values of
  `module_taxonomy.MODULE_EDGE_KINDS`, which name runtime relations too:

| Group | Kinds |
|---|---|
| Build and structure | `dependency`, `dev-dependency`, `build-dependency`, `workspace-member`, `project-reference` |
| Runtime communication | `http`, `rpc`, `ipc`, `message` |
| Data and assets | `database`, `shared-storage`, `assets`, `codegen` |
| Composition and lifecycle | `embeds`, `launches`, `tests`, `config`, `docs` |

The classification constraints, which the product only flags, are errors in a reference. A case's `commands.json`
(`daodan/real-commands-expected/v1`) lists the commands of each unit with the kinds `tests`, `starts`, `builds`,
`prepares`, `debug`, `deploys`, `checks` and `maintains`. A declared command has the grade `dichiarato` (declared), a proposal `proposto`.
The corpus accepts the last three only as declared commands, never as proposals. It grants no permission to run them.

## Structural limits

- **No module from a folder.** A repository with one manifest at the root has one build unit, however many folders
  it has. Code in a language that no unit able to index it holds is the pre-map gap `code_outside_units`. The inner
  structure is described with declared modules.
- **Units that need the build tool.** A model command runs only in the container. Without one its source is
  `not_run` with the gap `model_not_run`, and the units only it shows are missing.
- **The model's answer stands.** `runnable` drops an answer for a unit that does not exist or is answered twice
  (`box_modules_dropped`), tells the units left without an answer (`box_modules_unanswered`), and flags an answer
  that breaks the constraints (`box_module_inconsistent`) without rewriting it. A `runnable: false` that breaks them
  does not take the module out of the plan
  ([example](../../daodan/core/delegated_tasks/README.md#the-runnable-task)). In the same way `compose_services` drops an
  answer that does not fit the list. A wrong module of the list stays on the map, as a relation that a model gave.
- **Surfaces the dynamic step does not run.** The step explores `web`, `webview` and, where a start states it,
  `desktop`. A module on another surface keeps its surface and gets the gap `ui_execution_deferred:<surface>`. See
  [07 · Run and observe](../architecture/steps/07-run-and-observe.md).
- **Sizes.** At most 500 declared or proposed modules per file and 500 members per module.

## Worked example

A small monorepo: at the root a `package.json` named `acme-root` and a `pnpm-workspace.yaml` that lists `apps/*` and
`packages/*`; a Next.js application `@acme/web` in `apps/web`, which depends on `@acme/shared` in `packages/shared`
and calls over HTTP the FastAPI service `acme-api` in `services/api` (a `pyproject.toml`).

In `modules.json`:

| `id` | `kind` | Notes |
|---|---|---|
| `acme-root` | `npm-package+pnpm-workspace` | the two root manifests are of one family, so one unit; `excluded` lists the three nested folders |
| `acme-web` | `npm-package` | `registered_by: ["."]` |
| `acme-shared` | `npm-package` | `registered_by: ["."]` |
| `acme-api` | `python-package` | no workspace lists it |

The edges are `contains:acme-root->acme-web`, `contains:acme-root->acme-shared` and `declares:acme-web->acme-shared`.
The HTTP call is no module edge. Every name is unique, so the tasks call the units `acme-root`, `@acme/web`,
`@acme/shared` and `acme-api`. An answer of `runnable` for two of them:

```json
{"modules": [
  {"unit": "acme-root", "category": "support", "kind": "workspace", "surfaces": [], "runnable": false,
   "description": "Pnpm workspace root that coordinates build and lint scripts across the monorepo."},
  {"unit": "@acme/web", "category": "module", "kind": "app", "surfaces": ["web"], "runnable": true,
   "description": "Next.js web application where customers browse products and submit orders."}
]}
```

A reference case for the same repository names the units by the same keys and writes the HTTP call as an edge:

```json
{"module_edges": [
  {"from": "acme-root", "to": "@acme/web", "kind": "workspace-member", "declared_in": "pnpm-workspace.yaml:2"},
  {"from": "@acme/web", "to": "@acme/shared", "kind": "dependency", "declared_in": "apps/web/package.json:18"},
  {"from": "@acme/web", "to": "acme-api", "kind": "http", "declared_in": "apps/web/src/api/orders.ts:14"}
]}
```

---

[Reading guide](../README.md#l2--concepts) · [Where does Daodan keep the evidence? →](data-model.md)
