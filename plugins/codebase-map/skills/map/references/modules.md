# Modules

`daodan modules` derives the modules of a snapshot and the relations
between them, beside the manifest: `modules.json` (`daodan/module-graph/v1`)
and its `modules.md` view. `snapshot.py write` and `codebase_map_create_run`
build it (`--no-modules` skips it); `modules.py build MANIFEST [--check]`
repairs or reports it. No Markdown is interpreted and no model is called: the
code reads what build systems declare, verifies what the project and a model
say, and stops there.

## Three provenances, one record

| Provenance | Source | Status |
|---|---|---|
| `build` | the manifests below, read programmatically | `confirmed` |
| `declared` | `codebase-modules.json` at the project root (`{"schema": "daodan/declared-modules/v1", "modules": [...]}`) | `confirmed` when every member resolves and evidence is cited, else `incomplete` |
| `proposed` | `proposals.json` beside the manifest, written from a model's answer by `modules.py propose MANIFEST FILE` or `codebase_map_modules(proposals=[...])` | `inferred`, never more; `incomplete` when no member resolves or no evidence is cited |

A declared or proposed record is `{"name", "kind", "location", "responsibility", "members", "evidence"}`.
`kind` is required: `component` (a part with its own boundary, a node of the
graphic map) or `feature` (a macro-feature across components, a highlight on
the map, not a node). `location` is `internal` (default) or `external` (a
service, database or device outside the repository: a component with no
members, anchored by its evidence, the files that bind to it; a feature is
never external). Members are `path::Symbol` (a symbol of the snapshot, exact
name), a file or a directory. Evidence is `path` or `path#heading`, at least
one; an external module resolves through its evidence as an internal one does
through its members. A proposal with the name of
a declared module is superseded (graph gap `proposal_superseded`); the ledger
keeps it. Promotion is a human copying the record into
`codebase-modules.json`.

### Build units: the manifests read

27 ecosystems, 32 manifests (`READERS` and `SUFFIX_READERS` in `modules.py`).
"Parser" says what the reader trusts: a structured parser from the standard
library, or a regular expression over a file that is really a program
(Gradle, sbt, Swift, Mix, `setup.py`), which reads only literal declarations.

| Ecosystem | Manifest | Unit kind | Reads | Parser |
|---|---|---|---|---|
| npm | `package.json` | `npm-package`, `npm-workspace` | name, description, `dependencies`, `devDependencies`, `peerDependencies`, `optionalDependencies` (a `file:` or `link:` one by its path), `workspaces` | JSON |
| pnpm | `pnpm-workspace.yaml` | `pnpm-workspace` | `packages` (negations skipped) | YAML |
| lerna | `lerna.json` | `lerna-workspace` | `packages` | JSON |
| deno | `deno.json`, `deno.jsonc` | `deno-package`, `deno-workspace` | name, `workspace` members, `imports` and the `importMap` file (local paths skipped) | JSON |
| nx | `project.json` | `nx-project` | name, `implicitDependencies` | JSON |
| angular | `angular.json` | `angular-workspace`, one `angular-project` per project | `projects`: name and `root` | JSON |
| python | `pyproject.toml` | `python-package`, `uv-workspace` | `project` or `tool.poetry` name and description, dependencies, optional groups and development groups (`dependency-groups`, PDM, Poetry, Hatch environments), `tool.uv.workspace.members`, `tool.uv.sources` and poetry `path` dependencies | TOML |
| python | `setup.cfg` | `python-package` | `metadata.name`, `install_requires`, `extras_require` | INI |
| python | `setup.py` | `python-package` | `name=` literal | regex |
| cargo | `Cargo.toml` | `cargo-crate`, `cargo-workspace` | package name and description, `dependencies`, `dev-dependencies`, `build-dependencies` with `path`, also under `target.*`, by their `package` name, `workspace.members` | TOML |
| go | `go.mod` | `go-module` | `module`, `require`, `replace ... => ./local` | regex |
| go | `go.work` | `go-workspace` | `use` directories | regex |
| maven | `pom.xml` | `maven-module`, `maven-aggregator` | `artifactId`, `groupId` (own or parent) as alias `group:artifact`, description, dependency `artifactId`s, build plugins with their dependencies and annotation processor paths, `modules` | XML |
| gradle | `settings.gradle`, `settings.gradle.kts` | `gradle-build` | `rootProject.name`, `include`, `includeBuild` | regex |
| gradle | `build.gradle`, `build.gradle.kts` | `gradle-project` | `project(":x")` references | regex |
| dotnet | `*.sln` | `dotnet-solution`, one `dotnet-project` per listed project | `Project(...)` entries ending in `.csproj`, `.fsproj`, `.vbproj` | regex |
| dotnet | `*.slnx` | `dotnet-solution` | `Project Path` entries ending in `.csproj`, `.fsproj`, `.vbproj` | XML |
| dotnet | `*.csproj`, `*.fsproj`, `*.vbproj` | `dotnet-project` | `AssemblyName`, `ProjectReference`, `PackageReference` | XML |
| msbuild | `*.vcxproj`, `*.vcproj` | `msbuild-project`, one per file | file name, `ProjectReference` | XML |
| composer | `composer.json` | `composer-package` | name, description, `require`, `require-dev` (platform requirements such as `php` and `ext-*` skipped), `path` repositories | JSON |
| rubygems | `*.gemspec` | `ruby-gem` | `.name`, `add_dependency`, `add_runtime_dependency`, `add_development_dependency` | regex |
| bundler | `Gemfile` | `ruby-bundle` | `gem` names, `gem ... path:` | regex |
| pub | `pubspec.yaml` | `dart-package`, `dart-workspace` | name, description, `dependencies` and `dev_dependencies` with `path` (`sdk:` ones skipped), `workspace` | YAML |
| melos | `melos.yaml` | `melos-workspace` | name, `packages` | YAML |
| swiftpm | `Package.swift` | `swift-package` | `Package(name:)`, `.package(path:)`, `.package(url:)` | regex |
| mix | `mix.exs` | `mix-project`, `mix-umbrella` | `app:`, `apps_path:`, deps with `path:` or `in_umbrella: true`, versioned deps | regex |
| cmake | `CMakeLists.txt` | `cmake-project` | `project()`, `add_subdirectory()` | regex |
| cabal | `*.cabal` | `cabal-package` | `name`, `build-depends` | regex |
| stack | `stack.yaml` | `stack-workspace` | `packages` (string or `location`) | YAML |
| sbt | `build.sbt` | `sbt-project` | `lazy val x = project in file("...")`, `dependsOn`, `name :=` | regex |
| terraform | `*.tf` | `terraform-root` | `module "x" { source = "./y" }` local sources (no unit without one) | regex |
| zig | `build.zig.zon` | `zig-package` | `.name`, dependencies with `.path` | regex |
| julia | `Project.toml` | `julia-package` | name, `deps` | TOML |
| dune | `dune-project` | `dune-project` | `(name x)` | regex |
| buf | `buf.yaml` | `buf-module` | `modules` paths and names (the file's folder without them), `deps` | YAML |
| daodan | `plugin.toml` | `daodan-plugin` | `schema = "daodan/v1"` (else ignored), name, description, `dependencies.required` and `.optional` | TOML |

Manifests in one directory merge into one unit; the first name wins, the
others become aliases, the directory name too. Visual Studio C++ projects do
not merge: each file is a unit. `named` is false when no manifest names the
unit and its folder does. A workspace pattern (`*`
inside a segment, `**` across) registers its member directories, with a
`workspace-member` unit where no manifest exists. A nested unit is excluded
from its parent's files. An unreadable manifest or a unit whose directory is
not in the tree is a graph gap.

A project with no build manager, or one whose folders are split by function,
technology or architectural role beyond what any manifest says, gets no build
unit for that split: the code never infers a module from a directory name.
That split enters the graph through the other two provenances, `declared` by
the project or `proposed` by a model and verified member by member.

### Canonical classification (`daodan/core/module_taxonomy.py`)

Every build unit is classified along four orthogonal fields (normative spec:
`docs/specs/2026-12-08-moduli-e-protocollo-daodan.md`):

- `category`: `module` (product code/artifact participating in runtime or link flows) or `support` (build unit outside product flows: never runnable, `surfaces == []`).
- `kind`: for `module`, one of `app`, `service`, `worker`, `cli`, `library`, `plugin` (`engine` is removed); for `support`, one of `workspace`, `config`, `tooling`, `test`, `benchmark`, `example`, `docs`.
- `surfaces`: non-empty subset of `registry_build.SURFACES` (`web`, `webview`, `desktop`, `tui`, `android`, `ios`, `windows`) iff `category == "module"` and `kind == "app"`; empty `[]` otherwise.
- `runnable`: `true` iff `category == "module"` and `kind in {"app", "service", "worker", "cli"}`; `false` for `library`, `plugin`, and all `support`.

Same-directory manifests of the same ecosystem family describing the same target merge into one unit (e.g. `package.json` + `angular.json`); different ecosystems in the same directory (`composer.json` + `package.json`, `Cargo.toml` + `package.json`) or distinct named targets in multi-target manifests remain distinct units keyed by `module_taxonomy.unit_key()`.

## Node

| Field | Meaning |
|---|---|
| `id` | the name's slug when unique, otherwise `slug@directory` or `slug@provenance` |
| `name`, `aliases`, `description` | as declared; the description only when a manifest states one |
| `provenance`, `kind`, `location`, `ecosystems` | `build`, `declared` or `proposed`; the manifest kind (`npm-workspace`, `cargo-crate`, `maven-aggregator`, `workspace-member`...), `component` or `feature`; `internal` (every build unit) or `external` |
| `responsibility` | the declared or proposed text |
| `members` | each with `kind` (`symbol`, `file`, `directory`), `resolved` and, unresolved, the `reason`: absent from the tree, ignored by Git, inside a dot or dependency directory, a file type the map does not inventory, a symbol not in the snapshot of its file |
| `paths`, `excluded`, `files` | the paths to review and every inventoried file the module owns; for a declared or proposed module a directory enters `paths` only when every inventoried file in it is a member |
| `manifests`, `registered_by`, `evidence` | manifests read, workspace roots listing the unit, cited sites `{path, line}` |
| `dependencies`, `external` | declared names, and those matching no unit |
| `conflicts` | `shared_member`: a member two declared or proposed modules claim |
| `gaps` | `member_missing`, `evidence_missing` (a cited path unresolved, or none cited), `dependency_unresolved` |
| `status`, `coverage`, `members_digest` | `confirmed`, `inferred`, `incomplete`; counts; what `changes` compares |

## Edges

`declares` (manifest dependency resolved to a unit by name, alias or path),
`contains` (workspace registration), `imports` (resolved static import: the
importing file's owner to the imported file's owner, or to the module owning
the exact symbol the statement names), `calls` (resolved call references
between members, from the semantic store), `uses` (from every module owning a
file an external module cites as evidence to that module). Build units and
responsibility modules are two layers: edges other than `uses` never cross
them; a module's `read_scope` lists
the build units holding its files as `owned_by`. Status `confirmed` between
two confirmed modules, else `inferred`. Each edge keeps up to 20 cited sites.
A missing call edge proves no independence: the lexical resolver does not see
calls through attributes.

## Freshness

The graph binds the snapshot's logical digest and the ledger. A new snapshot
or a changed ledger makes it `stale`; `ensure_graph` rebuilds it and reports
`changes`: `added`, `removed`, `changed` (members or member files differ) and
`unchanged`. Nothing stale is kept: proposals are re-verified against the new
snapshot on every build, and a file edited since the snapshot refuses to
serve as evidence (`source changed since the snapshot`).

## Query

`modules.py query MANIFEST NAME`, `query_manifest` and
`codebase_map_modules(query=NAME)` return `daodan/module-query/v1`: `status`
`resolved` (one confirmed module by name or alias, graph fresh),
`needs_clarification` (several matches, a shared member, or only partial and
path matches), `incomplete` (an inferred or incomplete match, or a stale
graph) or `unknown`; `candidates` with `match` (`exact`, `alias`, `path`,
`partial`), the node fields, `relations` and `read_scope` (related modules
with relation, direction, status and paths). The query never promotes a
candidate and never adds a path the graph does not hold.

## The model loop

`modules.py brief MANIFEST [--symbol-limit N]` or
`codebase_map_modules(brief=true)` prints what a model needs: modules so far,
symbols per file in source order (top level and one level down, 2000 names
then whole files omitted with a hint; a 500-file project needs
`--symbol-limit 6000`, about 190 KB), member format and rule. The model
answers with proposals; `propose` validates them (fields, names, members),
records them and rebuilds; the report says what resolved. Group by
responsibility (components, macro-features, parts across build units), not by
directory: a build unit already covers the directory.
The brief's `rule` also asks for kind and location, the hidden design decision, at
least one evidence, incoming contract and exclusions, shared members listed in
both modules and unassigned files. It does not infer physical nodes without
deployment evidence, and proposals keep the record contract above.
