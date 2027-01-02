# Pre-map of the project: what Daodan does and which existing tools give it

This survey founds the pre-map, the build model that step 4 (`find_modules`) writes before any analysis, in
`daodan/core/premap/` (one thin adapter per tool, joined by `premap.join`), and the installation of the declared
toolchains in `daodan/core/preparation/`. The decisions are
[Collect dependencies during module discovery and indexing](../adr/2026-12-13-collect-dependencies-during-module-discovery-and-indexing.md)
and [Resolve project toolchains in Kiri and use the latest stable release by default](../adr/2026-12-23-resolve-project-toolchains-and-use-the-latest-stable-by-default.md);
the mechanics are in [04 · Module discovery](../architecture/steps/04-find-modules.md).

**Sources:** every external datum comes from the primary source (repository, release page or API, licence file,
documentation, package registry), read on 14 November 2026; versions and release dates are those of that day. Where
that was not possible it says **not verified**. Nothing of the surveyed tools was installed or run for the survey.

## In brief

- **The rule.** Maintained tools supply languages, frameworks, build tools, structure and toolchain versions.
  Thin adapters collect declarations and any dependency graphs the tools can resolve during module discovery.
  The pre-map gives the initial modules and guides the analyzers. Each analyzer then prepares its own build
  in the container and can identify further dependencies through the compiler's index.
- **No tool gives the pre-map by itself.** Those that read the files without running anything (Trivy, Syft,
  component-detection, Renovate) give manifests, lockfiles, packages with versions and sometimes the members of the
  workspace. They do not give source folders, source sets, compile tasks, files per unit, languages per unit or
  `tsconfig`. Those that give units with source sets and dependencies (BSP, Gradle Tooling API, ORT, Nx) run the
  build: they belong in the container.
- **The combination the survey proposes.** Three pieces, normalized in the `BuildTarget` model of BSP:
  - a file scanner for the inventory (Trivy or Syft);
  - on the host, the model commands of the build tools that run no project code: `go list`,
    `cargo metadata --frozen`, `pnpm`/`npm ls` in lockfile-only mode, `uv --frozen --no-build`, `tsc --showConfig`;
  - in the container, the native model of Gradle, Maven, .NET, CMake and Bazel.

  Daodan departs from it on two points: it uses no file scanner, and every model command, those of the second piece
  included, runs in the container and never on the host (section 1).
- **Toolchain versions.** The pre-map reports the versions the project declares, read by Mercury
  (`premap/mercury_manifests.py`), and the preparation installs them in the container with mise
  (`preparation/mise.py`). The tool's own resolver turns a range such as `>=20` into one release
  ([rules](../reference/build-tools/mise.md#project-toolchains)). Frameworks come from Stack Analyzer.
- **Projects without a build tool.** Honest readers exist: uv for PEP 723 scripts; deptry for Python,
  dependency-cruiser for JS/TS and `go list` for Go, when there are only imports. Each however guesses or runs
  something at a precise point, written below. For an unpinned list (`requests>=2`), only OSV-SCALIBR keeps the
  constraint without inventing a version. For HTML import maps nothing exists.

## 1. What Daodan does

### 1.1 By responsibility

| Responsibility | What Daodan uses | Code |
| --- | --- | --- |
| Language per file | GitHub Linguist's data, pinned and static, in the file-format register ([ADR](../adr/2026-11-27-use-github-linguist-only-as-pinned-static-data.md)) | `daodan/formats/` |
| Build units and workspaces | Readers that read manifests on the host and run nothing; model sources, the build tool's own command, run only in the container (`go list`, `cargo metadata`, `npm query`, a Gradle init script, `mvn help:effective-pom`, the CMake file API and the others of [step 4](../architecture/steps/04-find-modules.md)). Without a container a model source is `model_not_run`, never a run on the host | `daodan/core/premap/`, `daodan/core/build_units.py`, `daodan/core/container_runner.py` |
| Configuration for the indexers | `tsc --showConfig`, in the container | `daodan/core/premap/tsc.py` |
| Toolchain versions | Mercury reads what the files declare; mise installs it in the container | `daodan/core/premap/mercury_manifests.py`, `daodan/core/preparation/mise.py` |
| Dependencies | Step 3 reads the releases of the lockfiles with Mercury's readers and OSV-SCALIBR's ([ADR](../adr/2026-12-31-read-lockfiles-with-osv-scalibrs-readers.md)). Step 4 keeps the original requirements and each available native graph. Step 5 resolves the build inputs and records references to external packages. | `mercury/scalibr/`, `daodan/core/premap/`, `daodan/core/preparation/`, `daodan/core/code_graph.py` |
| Frameworks and services | Daodan's internal stack recognizer in step 3 ([ADR](../adr/2026-12-14-recognize-the-stack-from-the-inventory-with-daodans-internal-package.md)) | `mercury/`, `daodan/core/stack_analyser.py` |
| Git submodules | `.gitmodules`, read as a file; a submodule whose folder is missing or empty is a `submodule_absent` gap | `daodan/core/premap/gitmodules.py` |

Of the tools surveyed in section 2, Daodan uses mise, the native model commands, `tsc --showConfig`,
Linguist's data, stack-analyser and, since 31 December 2026, the lockfile readers of OSV-SCALIBR. It does not use Trivy,
Syft, component-detection, ORT, a BSP server, go-enry, deptry or dependency-cruiser.

### 1.2 Versions declared by the project: what Daodan honours

- The declared versions are facts of the pre-map (`toolchains`, each with `tool`, `version`, `declared_in`), stated by
  the Mercury source from the version files, the engine fields of manifests and the `go` and `requires-python`
  directives.
- The preparation installs an exact version with mise, in the container, for the tools mise has a host for
  (`preparation.MISE_HOSTS`).
- A range that no resolver reads, a tool with no installer, or a JDK vendor mise does not carry is a
  `toolchain_unavailable` gap with its cause; nothing is guessed in its place.
- A file that states a minimum (the `go` directive) asks for at least that version: a bundled or requested newer one
  satisfies it.

### 1.3 Projects without a build tool

- A `requirements*.txt` list is read by the `requirements` source of the pre-map.
- Files of a language that no unit able to index it holds are a `code_outside_units` gap, per outermost folder.
- The pre-map has no source for PEP 723 blocks, for imports without a declaration or for HTML import maps: the
  readers of section 2.6 are not adopted.

## 2. Existing tools

The five constraints hold for every candidate:

1. it runs no project code on the host;
2. it works on Windows;
3. it works offline after the first download;
4. the licence allows redistributing it or downloading it at first use;
5. it is maintained in 2026.

### 2.1 Project models over several ecosystems

| Tool | What it gives | How it gets it | Constraints |
| --- | --- | --- | --- |
| [Trivy](https://trivy.dev/latest/docs/coverage/language/) `fs` | One `Result` per manifest or lockfile (`Target`, `Type`). For each package it gives `Name`, `Version`, `Relationship` (`root`, `workspace`, `direct`, `indirect`), `DependsOn` and `Locations`. Lockfiles of Ruby, Python (uv too), PHP, Node (bun too), .NET, Go `go.mod`, Cargo, Conan, Mix, Pub, Swift, Julia; Java `pom.xml` and Gradle and sbt lockfiles | Reads the files. For `pom.xml` it uses the local parents or `~/.m2`, otherwise the remote repositories; `--offline-scan` prevents it and "may skip some dependencies" | Apache-2.0, v0.76.2 of 2026-11-05, 51 MB zip for Windows. That it never runs a package manager is **not verified**; how to list without downloading the vulnerability database is **not verified** |
| [Syft](https://oss.anchore.com/docs/guides/sbom/json/) | `artifacts` with `name`, `version`, `type`, `language`, `purl`, `locations[]` (primary or supporting evidence); `artifactRelationships` (`contains`, `dependency-of`) | Reads the files; `golang.use-packages-lib` would run the Go tools of the PATH (default shown empty: to be switched off) | Apache-2.0, v1.57.1 of 2026-11-09, 29-30 MB. Remote enrichments off by default; update check on, to be switched off |
| [microsoft/component-detection](https://github.com/microsoft/component-detection/blob/main/docs/detectors/README.md) | `componentsFound` with `locationsFoundAt`, `dependencyScope`, `topLevelReferrers`; `dependencyGraphs` (string key: that it is the manifest's path is **not verified**) | **Runs** `mvn dependency:tree`, `go list -m -json all`, `cargo metadata`, `pip install --report`; the legacy pip detector runs `setup.py`. They are switched off with `CD_MAVEN_DISABLE_CLI`, `DisableGoCliScan`, `DisableRustCliScan`. Gradle only from a lockfile | MIT, v9.1.0 of 2026-11-12, 86.7 MB exe for Windows |
| [ORT analyzer](https://oss-review-toolkit.org/ort/docs/tools/analyzer) | `Project` with `definitionFilePath` and `scopes`; `PROJECT_DYNAMIC`/`PROJECT_STATIC` link between subprojects. Covers Bazel, Gradle, Maven, npm, pnpm, Yarn, Bun, Cargo, GoMod, NuGet, SwiftPM, Pip, Poetry and others | **Runs** the build tools: Gradle with the Tooling API, embedded Maven, `npm ci`; Pip with `analyzeSetupPyInsecurely` true by default | Apache-2.0, 99.0.0 of 2026-11-12, Java 25 or later, 251 MB zip, container image. Not offline |
| [Build Server Protocol 2.2.0](https://build-server-protocol.github.io/docs/specification) | The right model for the pre-map: `BuildTarget{id, displayName, baseDirectory, tags, languageIds, dependencies, capabilities, dataKind, data}`. Then `buildTarget/sources` with `roots` and `generated`, `resources`, `outputPaths`, `dependencyModules` (name and version). `jvm` data (`javaHome`, `javaVersion`), `cargo` (`edition`, `requiredFeatures`), `python` (`version`, `interpreter`), `cpp` | Every server runs the build: [build-server-for-gradle](https://github.com/microsoft/build-server-for-gradle) adds a plugin with an init script. sbt and Mill are servers of themselves; Maven goes only through Bloop | Gradle: MIT, 0.4.0 of 2026-06-26, JDK 17. bazel-bsp is archived since 2025-12-21; cargo-bsp has been still since 2023; for Python there is no server |
| [Nx](https://github.com/nrwl/nx/blob/master/packages/nx/src/config/project-graph.ts) | `ProjectGraph` with nodes (`root`, `sourceRoot`, `targets`), `externalNodes` `npm:pkg@ver`, `static`, `dynamic`, `implicit` dependencies | **Runs**: `@nx/vite` evaluates `vite.config.*`; `@nx/gradle` launches `gradlew`; `@nx/maven` launches `mvn`; `@nx/dotnet` does an MSBuild evaluation | MIT, 24.0.6 of 2026-11-10 |
| [moon](https://moonrepo.dev/docs/config/workspace) | Projects and languages | Requires `.moon/workspace.*`: it does not deduce a project without configuration | MIT, v2.6.5 |
| [Renovate](https://docs.renovatebot.com/modules/platform/local/) `--platform=local --dry-run=extract` | 122 managers: packages per manifest and the version files (`gomod` with `go` and `toolchain`, `rust-toolchain`, `nvm`, `pyenv`, `asdf`, `mise`, `gradle-wrapper`, `maven-wrapper`), `git-submodules`, `pep723`, `kotlin-script`, `deno` | Static parsers: the `gradle` manager "does not call `gradle` directly". The local platform is experimental | AGPL-3.0, 44.239.1 of 2026-11-13, Node `^24.11.0 \|\| ^26.13.0`. The maintainers plan to drop official support for Windows (discussion #32751). Output format and network during extraction: **not verified** |

### 2.2 Model commands of the build tools

| Command | On the host without project code | What it gives for the pre-map |
| --- | --- | --- |
| `go list -m -json`, `go list -json ./...` | Yes: Go has no build scripts; avoid `-compiled` and `-export`; `GOPROXY=off` so as not to use the network | Module with `Dir` and `GoMod`; packages with files and `Imports`. `./...` skips `_x`, `.x`, `testdata` and the nested modules, which are to be found as `go.mod` files |
| `cargo metadata --format-version 1 --frozen` | Likely: the page does not say it runs `build.rs` (**not verified**) | `workspace_members`, `packages` with `targets` (kind, `src_path`, `edition`), `resolve` graph with versions from `Cargo.lock` |
| `npm ls --json --all --package-lock-only`, `pnpm list --json -r --lockfile-only` | Likely (that they run no scripts is **not verified**) | Logical tree, members of the workspace (`--only-projects`) |
| `uv export --frozen --no-build`, `uv tree --frozen` | Yes with `--frozen --no-build`; without, they redo the lock and can run `setup.py` | Packages and versions from `uv.lock`, members of the workspace (`--all-packages`) |
| `tsc --showConfig -p <tsconfig>` | Yes: the `plugins` are only the language service's, tsc does not load them | Final configuration with `extends` merged and relative `paths`; `include`/`exclude` as written; `references` listed but **not followed**. TypeScript 6.0.3 on Node or 7.0.2 native |
| gopls `gopls.modules` | As `go list` | Only modules of the views already loaded: it does not look for the `go.mod` files on disk |
| Maven `help:effective-pom`, Gradle Tooling API, `dotnet list package`, `bazel query`, `swift package dump-package`, CMake File API | **No**: Maven extensions, Gradle scripts, MSBuild, Bazel rules, `Package.swift` and `CMakeLists.txt` are code | Only in the container |

The column «on the host» is the survey's finding about each command. Daodan runs all of them in the container.

### 2.3 Language per file

| Tool | Constraints | Note |
| --- | --- | --- |
| [Linguist](https://github.com/github-linguist/linguist) | MIT, v9.7.0 of 2026-08-26; Ruby gem with native extensions, Windows **not verified** | The data (`languages.yml`, `heuristics.yml`, `vendor.yml`, `documentation.yml`) are reusable; `generated.rb` and the classifier are Ruby code |
| [go-enry](https://github.com/go-enry/go-enry) | Apache-2.0, v2.9.6 of 2026-04-04, commits up to November 2026; no published binary | A port of Linguist (it follows 9.5.0) with `IsVendor`, `IsGenerated`, `IsTest`, `IsDocumentation`; it would have to be compiled with a Go toolchain |
| scc, tokei, Magika | MIT; MIT or Apache-2.0; Apache-2.0 | They count lines or classify the content: they do not replace Linguist |

### 2.4 Toolchain versions

| Tool | Constraints | What it reads |
| --- | --- | --- |
| [mise](https://mise.jdx.dev/configuration/settings.html) `ls --current --json` | MIT, v2026.11.8 of 2026-11-13, 87 MB for Windows. `MISE_SAFE` ("Load project config without letting it run code or change the environment") and `MISE_OFFLINE` ("Block every HTTP request") verified | With `idiomatic_version_file_enable_tools` (empty by default) it reads `.nvmrc`, `.node-version`, `package.json`, `.python-version`, `.java-version`, `.sdkmanrc`, `rust-toolchain.toml` (not the legacy one), `.go-version`, `go.mod`/`go.work` (the `toolchain` line or an exact `go X.Y.Z`) |
| [Go `GOTOOLCHAIN`](https://go.dev/doc/toolchain) | BSD-3-Clause, go1.27.4 of 2026-11-10; downloads verified by the checksum database | `go` and `toolchain`; a module with a newer `go` line is refused |
| [uv](https://docs.astral.sh/uv/concepts/python-versions/) | MIT or Apache-2.0, 0.13.8 of 2026-11-12, `UV_OFFLINE` | `.python-version`, `requires-python` |
| [rustup](https://rust-lang.github.io/rustup/overrides.html) | Apache-2.0 | `rust-toolchain.toml` and legacy; it installs by itself from 1.28.1 unless `RUSTUP_AUTO_INSTALL=0` |
| proto, Railpack, CNB/Paketo, Nixpacks, Devbox, asdf, SDKMAN, Volta | Various | Discarded: network to resolve (Railpack), detect only in a Linux environment with Docker (CNB), maintenance stopped (Nixpacks, Volta), no Windows (asdf, SDKMAN, Devbox) |

None reads the Java release of `pom.xml` or the `toolchain` block of Gradle without running Gradle.

### 2.5 Frameworks and services

| Tool | Constraints | Note |
| --- | --- | --- |
| [Specfy stack-analyser](https://github.com/specfy/stack-analyser) | MIT, 1.27.6 of 2026-01-18, no release since; Node; offline with `FSProvider` | Over 700 technologies, SaaS included, over several ecosystems; Java and C# partial. Daodan's Stack Analyzer is derived from it |
| [@vercel/fs-detectors](https://registry.npmjs.org/@vercel%2ffs-detectors/latest) | Apache-2.0, 7.12.1 of 2026-11-13; Node; offline | JS frameworks with version, workspaces and monorepos, JS ecosystem only |
| [@netlify/build-info](https://github.com/netlify/build/tree/main/packages/build-info) | MIT, 11.3.1 of 2026-10-23; Node 22.12 or later | JS only |
| [devfile/alizer](https://github.com/devfile/alizer) | Apache-2.0, v1.11.0; Go binary for Windows | Languages, frameworks, ports; the matching to devfiles calls a registry on the network |
| [webappanalyzer](https://github.com/enthec/webappanalyzer), [deps.dev](https://docs.deps.dev/api/v3/) | GPL-3.0; network service | Running sites, not code; online only |

### 2.6 Projects without a build tool

| Case | Tool | What it reports | Where it guesses or runs | Constraints |
| --- | --- | --- | --- | --- |
| Python PEP 723 script | [uv](https://docs.astral.sh/uv/guides/scripts/) `export --script`, `tree --script` (from 0.5.17) | The dependencies of the block, **resolved** to versions | It can build sdists; `--no-build` makes that an error; `--offline` uses only the cache | MIT or Apache-2.0, 0.13.8 |
| Python PEP 723 script | Renovate `pep723` | The PEP 508 strings as written | Static, but active only with `managerFilePatterns` | AGPL-3.0, Windows on the way out |
| Unpinned list (`requests>=2`) | [OSV-SCALIBR](https://github.com/google/osv-scalibr/blob/main/extractor/filesystem/language/python/requirements/requirements.go) | Name, version and comparator, plus the original line in `Requirement` | No "unresolved" indicator; `>2.0` is discarded | Apache-2.0, v0.5.3, Windows "experimental", Go library only |
| Unpinned list | Syft | The lines without an exact version are **skipped** with an error; `python.guess-unpinned-requirements` turns `>=2` into "2" | It guesses only if asked to | as above |
| Unpinned list | Trivy | Only `==` by default | `--detection-priority comprehensive` takes the minimum | as above |
| Imports only, Python | [deptry](https://deptry.com/rules-violations/) DEP001 | The imported **module** that corresponds to no declared package | Without the package installed it translates the name (`Foo-Bar` becomes `foo_bar`); that it never imports the modules is **not verified** | MIT, 0.25.1 of 2026-03-18, wheel for Windows |
| Imports only, JS and TS | [dependency-cruiser](https://github.com/sverweij/dependency-cruiser/blob/main/doc/rules-reference.md) | The unresolved imports as `unknown`, without inventing the package; rule `npm-no-pkg` | It loads the JS configurations of webpack and babel and its own `.dependency-cruiser.js`: to be used without a JS configuration file | MIT, v18.7.2 of 2026-11-02, Node |
| Imports only, Go | `go list -json file.go` | Outside a module it loads only the standard library and the named files: `Imports` gives the raw list | Nothing | as Go |
| To discard | pipreqs (a table plus a search on PyPI, looking for a maintainer), pigar (asks the user), FawltyDeps (identity map by default, still since mid-2025), Knip (runs the configuration files with jiti), depcheck (archived) | | | |
| Scripts with dependencies in other languages | JBang `info tools` (JSON, "still quite experimental", can install a JDK); Renovate `kotlin-script`, `deno`; cargo script still unstable (`-Zscript`) | | | |
| HTML import map | No maintained inventory tool: jspm 4.7.0 is a generator that resolves through a CDN | | | |

## 3. Verdict

### 3.1 By responsibility

The first three columns are the survey's proposal; the last says what Daodan does (section 1).

| Responsibility | Tool, or small set, the survey proposes | What the adapter does | What stays uncovered | In Daodan |
| --- | --- | --- | --- | --- |
| **Pre-map of the explicit modules** | Three pieces: the file scanner Trivy or Syft for manifests, lockfiles, packages and relationships; on the host `go list`, `cargo metadata --frozen`, `npm`/`pnpm ls` with lockfile only, `uv --frozen --no-build`, `tsc --showConfig`; in the container the native model of Gradle (BSP or Tooling API), Maven (`help:effective-pom`), .NET, CMake (File API), Bazel | Puts each output in a `BuildTarget` (root, languages, dependencies between units, sources, external dependencies with version). One adapter per command, tens of lines each | Files per unit where there is no model command: for a Python package, without running its build backend, nothing fits. Gradle and Maven without a container: a declared gap. Rust modules shared between test crates: only rust-analyzer sees them | One adapter per source in `daodan/core/premap/`, joined per facet with every source that states a fact. No scanner is used, no `BuildTarget` type exists, and every model command runs in the container |
| Language per file | go-enry, compiled once; or Linguist's data | Translates go-enry's language name and uses `IsVendor`, `IsGenerated`, `IsDocumentation` for the perimeter | go-enry follows Linguist 9.5.0 and lacks some heuristics (RE2). With Linguist's data alone the order of the strategies has to be rewritten: that is own code | Linguist's data, pinned; go-enry is not used |
| Configuration for the indexers | `tsc --showConfig -p` for each `tsconfig`; `cargo metadata` for the targets; `go list` for the packages; in the container, the source folders of BSP | Follows the `references` of the root `tsconfig` and launches `--showConfig` on each | The options Vite or webpack add at runtime (aliases, `additionalData` of the CSS) exist only by running their configuration: a declared gap | `tsc --showConfig`, `cargo metadata` and `go list` are pre-map sources, in the container; no BSP server |
| Toolchain versions | mise (`MISE_SAFE`, `MISE_OFFLINE`, idiomatic files on) to read; `GOTOOLCHAIN`, uv and rustup's semantics to honour | Passes the version read to a verified download, or to the native mechanism | Java release of the pom, Gradle `toolchain`, `go X.Y` without patch, ranges such as `>=18` or `lts/*` (the network is needed). The Java version is read only from the native model in the container: **nothing fits on the host** | Mercury reads, mise installs in the container; the tool's own resolver turns a range into one release |
| Dependencies and files on disk | Inventory: Trivy or Syft. Files on disk: the native commands, plus the project's package manager (pnpm, yarn) with `--ignore-scripts` and lockfile | Converts the inventory into the list to install; chooses the manager from the lockfile | Gradle without a lockfile (only the native model in the container); no SBOM downloads the files | No scanner; the preparation restores with each ecosystem's own tool ([ADR](../adr/2026-11-28-restore-dependencies-in-the-preparation-and-run-from-what-it-restored.md)) |
| Frameworks and services | Specfy stack-analyser for all the ecosystems; @vercel/fs-detectors if the version of the JS framework is needed | The registry is the adapter (data from Specfy's rules) | Specfy has no release since January 2026; Java and C# partial; no maintained catalog covers code-side services for all the languages | Daodan's pinned Stack Analyzer; @vercel/fs-detectors is not used |
| Project with only a list of dependencies | uv (`--script`, `--frozen`, `--no-build`) for Python; OSV-SCALIBR to keep the constraints | Marks "declared, not pinned" every line without `==` | No tool reports by itself that a version is not pinned | Not adopted; the `requirements` source reads the list |
| Project that declares nothing | deptry (Python), dependency-cruiser without JS configuration (JS and TS), `go list` on the files (Go) | Reports the imported module as a gap "imported, not declared", never a guessed package name | HTML import maps, Deno without network, Groovy `@Grab`: nothing fits | Not adopted; the files are a `code_outside_units` gap |

### 3.2 Cases seen on real projects: who reports them before the analysis

| Case | Who gives it before the analysis | Notes |
| --- | --- | --- |
| chi: nested Go modules in `_examples/*` that `./...` skips | Trivy, Syft, Renovate: one result per `go.mod`; then `go list -m -json` in each | gopls `gopls.modules` no: it looks only at the loaded views |
| tududi: installed from a single root `package.json` | Trivy and Syft (a single lockfile, `root` relationship); `npm ls --package-lock-only` | |
| React app: alias `@/` in `tsconfig.app.json` over a base `tsconfig` | Only `tsc --showConfig -p tsconfig.app.json`, following the root's `references` by hand | No scanner reads `tsconfig`; Nx would deduce it but runs `vite.config` |
| Rust workspace: a test module shared between several test crates | `cargo metadata` lists every test crate with its `src_path` | Which crates include the shared file only rust-analyzer knows, at load |
| Kotlin: several compile tasks, overloads referenced between them | Only the Gradle model (BSP or Tooling API), in the container | Nothing static |
| Android Gradle: needs the SDK and calls cargo | First: the plugin ids from Renovate's static parser (dependencies of type `plugin`). Fully: only Gradle in the container, which without the SDK fails and becomes a gap | Translating a plugin id into a requirement is own code, small |
| Git submodules absent from an archive | Git itself: `git config -f .gitmodules --get-regexp path`, which works without `.git` too; `git ls-files --stage` (mode 160000) in a checkout. Renovate `git-submodules` too | Daodan reads `.gitmodules` as a file (`premap/gitmodules.py`) |
| Python project with versions in `uv.lock` | Trivy, Syft, component-detection; `uv export --frozen` | |
| Vue app: global stylesheets loaded from `main.ts` | None: it is an import in the source, the graph finds it (stylesheet adapter) | What `vite.config` adds stays a gap |

### 3.3 Constraints of the chosen candidates

| Candidate | No code on the host | Windows | Offline | Licence | Maintained |
| --- | --- | --- | --- | --- | --- |
| Trivy | Yes when reading; that it never runs tools is **not verified** | Yes | With `--offline-scan` | Apache-2.0 | Yes |
| Syft | Yes with `golang.use-packages-lib` off | Yes | Yes, update check off | Apache-2.0 | Yes |
| `go list`, `cargo metadata`, `npm`/`pnpm ls`, `uv`, `tsc` | Yes; `cargo` and `npm`/`pnpm` **not verified** fully | Yes | Yes, with the cache full | BSD-3, MIT/Apache, Artistic-2.0 (npm, **not verified**), MIT, Apache-2.0 | Yes |
| BSP for Gradle, Tooling API, Maven | No: only in the container | In the container | After the preparation | MIT, Apache-2.0 | Yes |
| mise | Yes with `MISE_SAFE` | Yes | `MISE_OFFLINE` | MIT | Yes |
| go-enry | Yes | Yes, compiled | Yes | Apache-2.0 | Yes, behind Linguist |
| Specfy stack-analyser | Yes | Node | `FSProvider` | MIT | Doubtful: no release since January 2026 |
| deptry | **Not verified** | Yes | Yes | MIT | Yes |
| dependency-cruiser | Yes without JS configurations | Node | Yes | MIT | Yes |
| Renovate | Yes for the parsers | On the way out | **Not verified** | AGPL-3.0 | Yes |

## 4. Five adoptions to measure

These are the measures the survey proposes. No benchmark in `benchmarks/` runs them as written; the scanner
comparison (1) and the readers for projects without a build tool (5) concern tools Daodan does not use. All of them
run in a container, never on the host, and the second execution always with `--network none`.

1. **A file scanner as the base of the pre-map: Trivy against Syft.** Cases: seven (chi, semver, tududi,
   python-semver, javapoet, klaxon and a private project). Count:
   - units found against `modules.json`, including the `go.mod` files of `_examples` in chi;
   - members of the workspace and versions from `uv.lock`;
   - packages per ecosystem: in common, tool only, Daodan only;
   - the Gradle gap on klaxon;
   - time, memory and network attempts.
2. **Safe model commands, normalized in `BuildTarget`.** Commands: `go list` for each `go.mod`,
   `cargo metadata --frozen`, `npm`/`pnpm ls` lockfile only, `uv export --frozen --no-build --all-packages`,
   `tsc --showConfig` for each `tsconfig` following the `references`. Cases: chi, semver, tududi, python-semver, the
   TypeScript app of a private project. Count:
   - targets and files per unit against `modules.json`;
   - `@/` imports resolved against the snapshot's path configuration;
   - child processes launched, to be checked with a bait file in the configuration;
   - success offline.
3. **JVM model in the container.** Tools: build-server-for-gradle or a model of the Tooling API, and
   `mvn help:effective-pom`. Cases: javapoet, klaxon. Count:
   - source sets and compile tasks;
   - coordinates against the JVM coordinates Daodan resolves;
   - the JDK version asked, read before the build;
   - time and memory against the preparation of scip-java.
4. **Declared versions read by mise and honoured by the native mechanisms.** mise with
   `MISE_SAFE=1 MISE_OFFLINE=1` and the idiomatic files on; `GOTOOLCHAIN=auto` with the module cache shared; uv
   without `--python`. Cases: the seven, plus a copy of chi with `toolchain go1.27.4`, with a list of the version
   files made by hand. Count:
   - files found and versions honoured;
   - downloads verified;
   - success offline of the second execution.
5. **Projects without a build tool.** Tools: deptry, dependency-cruiser without JS configuration, `go list` on the
   files, `uv export --script --no-build`. Cases: three local fixtures without a manifest (one per language), a
   PEP 723 script, a `package.json` without a lockfile. Count:
   - imports reported;
   - invented package names (they must be zero);
   - code executed (it must be zero; a bait module that writes a file when it is imported);
   - success offline.

Outside the five: go-enry in place of the language table, counting on tududi, javapoet, zlib and tinyxml2 the files
excluded as vendored, generated or documentation and the disagreements on `.h` and `.sql`. Daodan uses Linguist's
pinned data instead.

## Not verified

- Trivy: that it never runs a package manager; how to list the packages without downloading the vulnerability
  database.
- Syft: default value of `golang.use-packages-lib`.
- `cargo metadata`: that it does not run `build.rs`. `npm ls` and `pnpm list` lockfile only: that they run no
  scripts. Licence of npm.
- component-detection: key of `dependencyGraphs`; need for a .NET runtime.
- Renovate: output format, network during extraction, future of the support for Windows.
- deptry: that it reads the imports without importing the modules.
- uv: whether `uv build` of its backend can list the files of a package without building it.
- Linguist on Windows; bazel-bsp in JetBrains' monorepo as a server of its own.
- Inferences, to be measured: rustup, run beside a project's `rust-toolchain.toml`, chooses and from 1.28.1 installs
  the toolchain asked; Java syntax newer than the level a language server is set to; offline behaviour of
  `GOTOOLCHAIN=auto` with the toolchain already in the cache.

## Sources

- Models over several ecosystems: [Trivy, languages](https://trivy.dev/latest/docs/coverage/language/), [Trivy, Java](https://trivy.dev/latest/docs/coverage/language/java/), [Syft JSON](https://oss.anchore.com/docs/guides/sbom/json/), [Syft configuration](https://oss.anchore.com/docs/reference/syft/configuration/), [component-detection](https://github.com/microsoft/component-detection/blob/main/docs/detectors/README.md), [ScanResult.cs](https://github.com/microsoft/component-detection/blob/main/src/Microsoft.ComponentDetection.Contracts/BcdeModels/ScanResult.cs), [ORT analyzer](https://oss-review-toolkit.org/ort/docs/tools/analyzer), [ORT's Project.kt](https://github.com/oss-review-toolkit/ort/blob/main/model/src/main/kotlin/Project.kt), [BSP](https://build-server-protocol.github.io/docs/specification), [BSP implementations](https://build-server-protocol.github.io/docs/overview/implementations), [build-server-for-gradle](https://github.com/microsoft/build-server-for-gradle/blob/develop/ARCHITECTURE.md), [Nx project graph](https://github.com/nrwl/nx/blob/master/packages/nx/src/config/project-graph.ts), [Nx's Vite plugin](https://github.com/nrwl/nx/blob/master/packages/vite/src/plugins/plugin.ts), [moon](https://moonrepo.dev/docs/config/workspace), [Renovate local](https://docs.renovatebot.com/modules/platform/local/), [Renovate managers](https://docs.renovatebot.com/modules/manager/), [gradle manager](https://docs.renovatebot.com/modules/manager/gradle/), [gomod manager](https://docs.renovatebot.com/modules/manager/gomod/), [renovate package](https://registry.npmjs.org/renovate/latest).
- Native commands: [cmd/go](https://pkg.go.dev/cmd/go), [go.dev/ref/mod](https://go.dev/ref/mod), [cargo metadata](https://doc.rust-lang.org/cargo/commands/cargo-metadata.html), [npm ls](https://docs.npmjs.com/cli/v11/commands/npm-ls), [pnpm list](https://pnpm.io/cli/list), [uv CLI](https://docs.astral.sh/uv/reference/cli/), [tsc options](https://www.typescriptlang.org/docs/handbook/compiler-options.html), [project references](https://www.typescriptlang.org/docs/handbook/project-references.html), [commandLineParser.ts 6.0.3](https://github.com/microsoft/TypeScript/blob/v6.0.3/src/compiler/commandLineParser.ts), [gopls commands](https://github.com/golang/tools/blob/master/gopls/internal/protocol/command/interface.go), [Gradle Tooling API](https://docs.gradle.org/current/userguide/tooling_api.html), [Maven extensions](https://maven.apache.org/guides/mini/guide-using-extensions.html), [dotnet package list](https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-package-list), [bazel mod](https://bazel.build/external/mod-command).
- Language: [Linguist](https://github.com/github-linguist/linguist), [go-enry](https://github.com/go-enry/go-enry), [scc](https://github.com/boyter/scc), [tokei](https://github.com/XAMPPRocky/tokei), [Magika](https://github.com/google/magika).
- Toolchains: [mise, settings](https://mise.jdx.dev/configuration/settings.html), [mise, versions](https://mise.jdx.dev/dev-tools/versions.html), [Go toolchain](https://go.dev/doc/toolchain), [uv, Python versions](https://docs.astral.sh/uv/concepts/python-versions/), [rustup, overrides](https://rust-lang.github.io/rustup/overrides.html), [Gradle toolchains](https://docs.gradle.org/current/userguide/toolchains.html), [Railpack](https://railpack.com/reference/cli), [CNB detect](https://buildpacks.io/docs/for-platform-operators/concepts/lifecycle/detect/), [proto](https://moonrepo.dev/docs/proto/detection).
- Frameworks and services: [Specfy stack-analyser](https://github.com/specfy/stack-analyser), [@vercel/fs-detectors](https://raw.githubusercontent.com/vercel/vercel/main/packages/fs-detectors/src/index.ts), [@netlify/build-info](https://github.com/netlify/build/tree/main/packages/build-info), [alizer](https://github.com/devfile/alizer), [webappanalyzer](https://github.com/enthec/webappanalyzer), [deps.dev](https://docs.deps.dev/api/v3/).
- Without a build tool: [scripts with uv](https://docs.astral.sh/uv/guides/scripts/), [Renovate pep723](https://docs.renovatebot.com/modules/manager/pep723/), [SCALIBR's requirements](https://github.com/google/osv-scalibr/blob/main/extractor/filesystem/language/python/requirements/requirements.go), [Syft's requirements](https://github.com/anchore/syft/blob/main/syft/pkg/cataloger/python/parse_requirements.go), [deptry](https://deptry.com/rules-violations/), [FawltyDeps](https://tweag.github.io/FawltyDeps/explanation/), [pipreqs](https://github.com/bndr/pipreqs/blob/master/pipreqs/pipreqs.py), [Knip's loader](https://github.com/webpro-nl/knip/blob/main/packages/knip/src/util/loader.ts), [dependency-cruiser rules](https://github.com/sverweij/dependency-cruiser/blob/main/doc/rules-reference.md), [dependency-cruiser options](https://github.com/sverweij/dependency-cruiser/blob/main/doc/options-reference.md), [Go outside modules](https://github.com/golang/go/blob/master/src/cmd/go/testdata/script/mod_outside.txt), [JBang](https://www.jbang.dev/documentation/jbang/latest/dependencies.html), [cargo script](https://doc.rust-lang.org/cargo/reference/unstable.html), [jspm](https://jspm.org/docs/cli/).
