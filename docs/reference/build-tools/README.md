# Build tools

[← Languages and tools](../languages.md) · [L4 · Tools and catalogs](../../README.md#tools-and-catalogs) · [Service registry →](../service-registry.md)

This folder holds one card for each build tool, task runner and package manager that Daodan integrates, and one page
for each family of tools that share their mechanisms. A card says how far its tool goes through the
[pipeline](../../overview/how-daodan-works.md): which files start it, what each step uses it for, the exact commands
Daodan runs, the version it selects, the gaps it leaves and the tests that hold it. A family page states once what
its tools share; a card keeps only the differences.

The [tool playbook](../tool-playbook.md) keeps the problems met with each tool, the rule that holds today and the
reference tests to run when a tool changes.

The [coverage roadmap](../../plans/copertura-dipendenze.md) also lists missing integrations,
system packages and the separate coverage of the step 9 advisory catalog.

The measures on real projects are in [`benchmarks/tool-coverage/`](../../../benchmarks/tool-coverage/).

## How to read a card

The first line under the title says what the tool is and links its family page. Then every card has the same
sections, in this order.

| Section | What it holds |
| --- | --- |
| At a glance | Support level, capabilities, official site, project version selection, any bundled pins and their source, trigger files and gate in `daodan/data/build-tools.json`. Update the [version register](../../upstream-gaps.md#maintaining-version-support) when the integration changes. |
| In the pipeline | For each step: where the tool runs (host or container), what Daodan uses it for, what it produces |
| Commands Daodan runs | The commands as the code writes them |
| Progress | Whether the tool tells a program how far it is, with the source: one of the [five states](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool), and where the page shows it today |
| Code | The modules that hold the integration |
| Limits and known gaps | What is not covered, with the gap identifiers ([gap kinds](../gap-kinds.md)) |
| Tests | The test files, and the benchmark folder that holds a measure on a real project |

A card of a tool with no family also has `CPU and memory in the container`, after the commands; for the other tools
that section is on the family page. [Docker Compose](docker-compose.md) and [BuildKit](buildkit.md), whose step 7
differs from their family's, keep their own sizes under `Limits and known gaps`.

Terms used on the cards: a *model source* is a module of `daodan/core/premap/` that asks a build tool for its own
model in [step 4](../../architecture/steps/04-find-modules.md); a *command node* is one named command a file declares
(`command_files` in `premap.json`), or a launch file itself, a shell script or a Python program, which the command
discovery task reads beside them; a *restore* downloads the project's dependencies in the preparation of a container
run, the only phase that reaches the package registries; an *analyzer* is the indexer
[step 5](../../architecture/steps/05-link-calls.md) runs for a language; an *observer* runs the project's tests in
[step 7](../../architecture/steps/07-run-and-observe.md) under a *recorder*, which writes down the calls the tests
make. The [glossary](../../concepts/glossary.md) has the rest, the pre-map (`premap.json`), the snapshot and the
preparation among them.

## Support scale

Each card states one level from 1 to 5
([Rate each build tool's support on a 1–5 scale](../../adr/2026-12-11-rate-build-tool-support-on-a-one-to-five-scale-by-role.md)).
The card owns the level. The [support guide](../../technology-support.md#build-tools) expresses it as a fraction of five.
Level 5 covers the tool's role. For example, a Gradle build can support Android indexing while
[native Android UI execution](../../technology-support.md#interfaces-and-devices) remains unavailable.

| Level | Meaning |
| --- | --- |
| 5 | End to end: the model at step 4, the index at step 5, and at step 7 the restore, observed tests and a started app |
| 4 | Reaches step 7 with limits on the step 5 index, such as Ant and sbt with scip-java or the absence of a SCIP indexer for `.zig` and `.clj` |
| 3 | The model plus either the restore or the step 5 index |
| 2 | The tool's own model in the container at step 4, or dedicated scripts only |
| 1 | Static reading on the host only; the tool's CLI never runs |

A tool whose role excludes some steps reaches 5 by the definition of its role.

| Role | Level 5 means |
| --- | --- |
| Container orchestrator | The model, the command nodes, and build and start in the pod |
| Task runner | The native model at step 4, the static fallback, command nodes, and real runs of targets or recipes at step 7 |
| C/C++ package manager | Manifest reading, `packages` and `package_graphs` at step 4, and an isolated restore carried to steps 4, 5 and 7 without breaking step 7's Debug build |
| Kubernetes profile tool | Full offline rendering at step 4; ports, workloads, images and artefacts extracted and linked to the graph's modules up to step 8 |

## Families

| Family page | Tools | What the page states |
| --- | --- | --- |
| [Node](families/node.md) | [npm](npm.md), [pnpm](pnpm.md), [Yarn](yarn.md), [Bun](bun.md), [TypeScript (`tsc`)](tsc.md), [Angular CLI](angular-cli.md) | The package managers and compilers of a JavaScript or TypeScript project |
| [JavaScript monorepos](families/js-monorepos.md) | [Nx](nx.md), [Turborepo](turborepo.md), [Lerna](lerna.md) | The task orchestrators that run on top of a Node package manager |
| [Python](families/python.md) | [pip](pip.md), [Poetry](poetry.md), [uv](uv.md), [tox](tox.md) | The installers and environment managers of a Python project |
| [JVM](families/jvm.md) | [Maven](maven.md), [Gradle](gradle.md), [sbt](sbt.md), [Ant](ant.md), [Clojure CLI](clojure-cli.md) | The build tools that run on a JDK |
| [C and C++](families/c-cpp.md) | [CMake](cmake.md), [Meson](meson.md), [Autotools](autotools.md), [Conan](conan.md), [vcpkg](vcpkg.md) | The build systems and package managers behind a compilation database |
| [Task runners](families/task-runners.md) | [Make](make.md), [Just](just.md), [Task](task.md), [mise](mise.md) | The tools that run named commands a file declares |
| [Kubernetes profiles](families/kubernetes-profiles.md) | [Helm](helm.md), [Kustomize](kustomize.md), [Skaffold](skaffold.md), [Docker Compose](docker-compose.md), [BuildKit](buildkit.md) | The tools that describe images, services and deployments |

[Cargo](cargo.md), [Go](go.md), [.NET](dotnet.md), [Bazel](bazel.md) and [Zig](zig.md) belong to no family: each
card is complete by itself.

## Capability matrix

`yes` is supported, `partial` is partial or indirect (the card says how), `-` is absent.

The last column describes **version selection**. For **versions with test or benchmark evidence**, see
[support by operation](../../upstream-gaps.md#toolchains-and-build-tools). A bundled version identifies a Daodan
input. Project commands can use a different installation. “Project selection” follows the
[toolchain rules](../tool-playbook.md#how-versions-and-toolchains-are-resolved), including the latest stable
release when unconstrained. Each card explains its exceptions.

- *Step-3 gate*: the names of [step 3](../../architecture/steps/03-recognize-stack.md) that enable the tool's sources
  in `daodan/data/build-tools.json`; `-` means the source is not gated and runs on every project, where its trigger
  files exist.
- *Read on host*: a static reader that runs nothing.
- *Model source*: the name of the source of `daodan/core/premap/` that asks the tool for its model in the container
  at step 4; `partial` where the model comes through another tool's source.
- *Command nodes*: the tool's named commands in `command_files`.
- *Restore*: the dependency download of the preparation; `partial` where another tool restores for it, or where it
  installs toolchains only.
- *Index*: `partial` where only some targets are indexed.
- *Run and test*: `partial` where builds and starts run and no observer records the calls of the tests.
- *Progress*: the best [state](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool) among the tool's
  commands; the card says which ones and when. `returned` where the page shows it today, for at least one of them.

| Tool | Family | Level | Step-3 gate | Read on host | Model source (step 4) | Command nodes | Restore | Index (step 5) | Run and test (step 7) | Progress | Version selection |
| --- | --- | :---: | --- | :---: | --- | :---: | :---: | :---: | :---: | --- | --- |
| [Angular CLI](angular-cli.md) | Node | 5 | - | yes | `angular-workspace` | yes | yes | yes | yes | `total` | The project's own `@angular/cli` |
| [Ant](ant.md) | JVM | 4 | - | yes | `ant` | yes | - | - | yes | `events` | Bundled `1.10.18` |
| [Autotools](autotools.md) | C and C++ | 5 | - | yes | `autotools-model` | yes | - | yes | yes | `events` | The image's own (Ubuntu 24.04), with Bear `3.1.3` |
| [Bazel](bazel.md) | none | 5 | - | - | `bazel` | yes | yes | partial | yes | `total` | Bundled `9.3.1`, project selection for builds |
| [BuildKit](buildkit.md) | Kubernetes profiles | 5 | - | partial | `buildkit` | yes | - | partial | yes | `undocumented` | `v0.35.1` with Buildx `v0.39.1`; the step-7 image by digest |
| [Bun](bun.md) | Node | 5 | `bunsh` | yes | partial: `npm` | yes | yes | yes | yes | `events` | Project selection |
| [Cargo](cargo.md) | none | 5 | `cargo` | yes | `cargo` | partial | yes | yes | yes | `total`, returned | Rust toolchain, bundled `1.99.1` |
| [Clojure CLI](clojure-cli.md) | JVM | 4 | - | yes | `clojure` | yes | yes | - | partial | `none` | Bundled `1.12.8.1686` |
| [CMake](cmake.md) | C and C++ | 5 | - | yes | `cmake` | yes | partial | yes | yes | `total`, returned | Project selection, else the latest stable release. The CMake minimum is not a request |
| [Conan](conan.md) | C and C++ | 5 | - | - | partial: `mercury-manifests`, `cmake` | - | yes | yes | yes | `total` | Project selection via PyPI |
| [Docker Compose](docker-compose.md) | Kubernetes profiles | 5 | - | yes | `compose` | yes | - | - | yes | `none` | `5.6.1` |
| [.NET](dotnet.md) | none | 5 | - | yes | `dotnet` | partial | yes | yes | yes | `total`, returned | Project SDK selection, bundled `10.0.404` |
| [Go](go.md) | none | 5 | `golang` | yes | `go` | partial | yes | yes | yes | `total`, returned | Project minimum can admit bundled `1.27.3` |
| [Gradle](gradle.md) | JVM | 5 | `gradle` | yes | `gradle` | partial | yes | yes | yes | `total`, returned | Verified wrapper distribution or project selection |
| [Helm](helm.md) | Kubernetes profiles | 5 | - | - | `profiles` | - | - | - | - | `none` | `4.3.2` |
| [Just](just.md) | Task runners | 5 | - | yes | `just` | yes | - | - | yes | `none` | Project selection |
| [Kustomize](kustomize.md) | Kubernetes profiles | 5 | - | - | `profiles` | - | - | - | - | `none` | `5.8.3` |
| [Lerna](lerna.md) | JavaScript monorepos | 5 | - | yes | `lerna` | yes | yes | yes | yes | `none` | The project's own |
| [Make](make.md) | Task runners | 5 | - | yes | `make` | yes | - | yes | yes | `none` | `4.3`, the image's own |
| [Maven](maven.md) | JVM | 5 | `maven` | yes | `maven` | partial | yes | yes | yes | `total`, returned | Verified wrapper distribution or project selection |
| [Meson](meson.md) | C and C++ | 5 | - | - | `meson` | yes | - | yes | yes | `total`, returned | Project selection for Meson and Ninja separately |
| [mise](mise.md) | Task runners | 5 | - | yes | `mise` | yes | partial | - | yes | `none` | `2026.11.8` |
| [npm](npm.md) | Node | 5 | `nodejs`, `npm` | yes | `npm` | yes | yes | yes | yes | `undocumented` | Project request, else npm from constrained Node or latest stable npm |
| [Nx](nx.md) | JavaScript monorepos | 5 | - | yes | `nx` | yes | yes | yes | yes | `none` | The project's own |
| [pip](pip.md) | Python | 5 | `pip`, `python` | yes | `requirements`, `uv-pip` | - | yes | yes | yes | `events` | `pip-requirements-parser==32.0.1`, installed with uv |
| [pnpm](pnpm.md) | Node | 5 | `pnpm` | yes | partial: `npm` | yes | yes | yes | yes | `undocumented` | Through Corepack |
| [Poetry](poetry.md) | Python | 5 | `poetry` | yes | `poetry` | yes | yes | yes | yes | `none` | Project selection |
| [sbt](sbt.md) | JVM | 4 | - | yes | `sbt` | yes | yes | - | yes | `events` | Project selection for the launcher, `sbt.version` for the build |
| [Skaffold](skaffold.md) | Kubernetes profiles | 5 | - | partial | `profiles` | - | - | - | - | `none` | `2.25.0` |
| [Task](task.md) | Task runners | 5 | - | yes | `task` | yes | - | - | yes | `none` | Project selection |
| [tox](tox.md) | Python | 5 | `python` | yes | `tox` | yes | yes | yes | yes | `total`, returned | Project selection |
| [TypeScript (`tsc`)](tsc.md) | Node | 5 | `typescript` | - | `tsc` | yes | yes | yes | yes | `none` | The project's own, else `6.0.3`; scip-typescript `0.6.2` |
| [Turborepo](turborepo.md) | JavaScript monorepos | 5 | - | yes | `turbo` | yes | yes | yes | yes | `events` | The project's own |
| [uv](uv.md) | Python | 5 | `uv`, `python` | yes | `uv` | partial | yes | yes | yes | `none` | Bundled `0.11.28` |
| [vcpkg](vcpkg.md) | C and C++ | 5 | - | yes | partial: `vcpkg` (host), `cmake` | - | yes | yes | yes | `none` | Project selection for the tool, manifest baseline for packages |
| [Yarn](yarn.md) | Node | 5 | `yarn` | yes | partial: `npm` | yes | yes | yes | yes | `undocumented` | Through Corepack; `@yarnpkg/parsers` `3.1.0` |
| [Zig](zig.md) | none | 4 | - | partial | `zig` | yes | yes | - | partial | `undocumented` | Bundled `0.16.0` |

The [preparation registry](../../../daodan/core/preparation/__init__.py) lists installers in `PROJECT_HOSTS`.
The smaller `RESOLVERS` table handles ranges for Node, npm, Bun, Deno, Go, .NET and Python. An unsupported
range produces a [toolchain gap](../../adr/2026-12-23-resolve-project-toolchains-and-use-the-latest-stable-by-default.md).

## Tools without a card

**Run through another tool.**

- Ninja (`1.13.2`, `DOWNLOAD` in `daodan/core/premap/meson.py`) is the backend of [CMake](cmake.md) and
  [Meson](meson.md).
- Vite and Webpack have no model source of their own: they run through the scripts a `package.json` declares, as
  [npm](npm.md), [pnpm](pnpm.md), [Yarn](yarn.md) or [Bun](bun.md) run them.
- cargo-nextest has its profiles (`.config/nextest.toml`) read on the host and its CI suites kept as the project wrote
  them. In step 7 [Cargo](cargo.md#a-suite-of-cargo-nextest) runs their tests with `cargo test`.
- Poe the Poet, Hatch, PDM, Taskipy and Pipenv have their declarative script tables read statically on the host and
  unwrapped in CI (`premap/poe.py`, `premap/python_scripts.py`), and run inside the Python environment in step 7
  ([Task runners](families/task-runners.md)).

**Read from the manifest only.** `daodan/core/build_units.py` (`READERS`, `SUFFIX_READERS`) reads these manifests on
the host as build units; `daodan/data/build-tools.json` names none of them and no command of theirs runs in the
container. They get no level.

| Tool | Manifest |
| --- | --- |
| Composer | `composer.json` |
| Bundler and RubyGems | `Gemfile`, `*.gemspec` |
| Pub and Melos | `pubspec.yaml`, `melos.yaml` |
| SwiftPM | `Package.swift` |
| Mix | `mix.exs` |
| Deno | `deno.json`, `deno.jsonc` |
| Cabal and Stack | `*.cabal`, `stack.yaml` |
| Dune | `dune-project` |
| MSBuild for C++ | `*.vcxproj`, `*.vcproj` |
| Terraform | `*.tf`, `*.tf.json` |
| Julia | `Project.toml` |
| Buf | `buf.yaml` |
