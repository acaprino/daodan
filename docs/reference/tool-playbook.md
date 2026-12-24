# Tool playbook

[← Build tools](build-tools/README.md) · [L4 · Tools and catalogs](../README.md#tools-and-catalogs) · [Upstream gaps →](../upstream-gaps.md)

This page is the memory of what Daodan learned about each tool it recognizes, starts or relies on: how a project
shows that it uses the tool, how Daodan starts it, what went wrong, what is right today, and which test to run when
the tool changes. It was collected on 24 December 2026 from the project's pull requests (#1 to #230), its working
conversations, the decisions and the benchmarks, and each rule was checked against the code of that day.

It keeps the history and the lessons. Exact commands, pins and limits stay in one place each:

| To know | Read |
| --- | --- |
| The exact commands, pinned version and limits of a tool | its [card](build-tools/README.md) |
| A defect of an official tool and when its workaround goes away | the [register of upstream gaps](../upstream-gaps.md#register-of-forks-and-gaps) |
| How a build, a test run and a start are ordered and judged | [module preparation and start](../specs/module-preparation-and-start.md) |
| What passes the network and what does not | [container and egress](../architecture/services/container-and-egress.md#forwarding-rules) |
| Which interface a new integration implements | [analysis playbook](../architecture/analysis-playbook.md) |

**When to open it.** Before you change an integration, before you raise a pin, and when a project fails in a way that
looks familiar. If the problem is new, [add it](#add-to-this-page) in the same change.

## From a file to a running command

1. **Recognize.** Stack Analyzer names the technologies of each folder from its files, on the host, as data.
   Where a tool has a gate in [`build-tools.json`](../../daodan/data/build-tools.json), only a recognized technology
   opens its source. A source without a gate looks for its own trigger file in every project.
2. **Ask the tool.** The official tool describes the project in the container: its modules, tasks, tests and starts.
   Daodan reads that answer and does not guess from the shape of a file.
3. **Collect commands.** A command comes from one of
   [four programmatic sources](../adr/2026-12-18-take-programmatic-commands-from-four-sources.md). The model can add
   what is written elsewhere. Without the model Daodan finds fewer commands, and that is expected.
4. **Prepare.** The toolchain the project declares is installed, or the latest stable release where it declares
   none. Dependencies are restored from the lockfile with scripts off where the manager allows it.
5. **Predict, run, judge.** The [start recipe](../specs/module-preparation-and-start.md#the-start-recipe) says
   ready, to verify or incomplete. The run then records what happened, with a gap for each cause.

**Example.** The shop's `web` folder has a `package.json` and a `pnpm-lock.yaml`. Stack Analyzer recognizes pnpm, npm's
own query lists the scripts, and pnpm restores from the lockfile. Daodan runs the `test` script, then `start`, and the
person sees the page that answered on its port.

## Rules that came from mistakes

Each rule cost at least one wrong run. They hold for every tool.

| # | Rule | What happened |
| --- | --- | --- |
| 1 | Fix the shared mechanism, never one client at a time | Java, Yarn, npm, Electron, apt and BusyBox `wget` each got a proxy setting of their own, and the next client failed again (#219). The [gateway](#network) replaced all of them (#221) |
| 2 | Take the version the project states. Take the latest stable only where it states none, and never as a remedy | Paperless-ngx locks Python `>=3.11` with uv. It was given 3.15.3 and `hiredis` did not build (#220). `npm@latest` breaks on Node 14 and 18 |
| 3 | Restore and run with the same environment | pnpm saw `CI` in the run and not in the restore, installed again and stopped with `EPERM` (#170) |
| 4 | A failed test does not stop the start of its module | Starts were lost because a suite was red. The start is now attempted and called `not_verified` (#101, #171) |
| 5 | An open port is not an answer | Bank of Anthos opened its port before it could answer. Daodan waits for HTTP, and 502, 503 and 504 do not count as ready (#71) |
| 6 | A gap with a cause, never silence | CI steps that were not understood used to disappear (#39, #42) |
| 7 | Size a tool by its container, not by the machine | Next.js started 19 workers in 10 GB and the kernel killed them. A Node heap fixed at 1536 MB stayed the same however much memory scip-python's container had (#181) |
| 8 | Write the decision rule before the measurement, and remove what fails it | Installing the `-dev` packages pkg-config lacks was removed: it helped 3 or 4 projects and the rule asked for 8 (#80) |
| 9 | Run the suites you touched. A green Verify does not cover them | Verify on `develop` runs a short list. #146 and #221 found suites that had turned red unnoticed |
| 10 | Repeat only the case that was lost | Whole paid runs were repeated because a log stream had dropped while the run was still alive |

**Example.** The shop's tests fail because a courier sandbox is offline. Rule 4 applies: Daodan still starts the shop,
shows the page that answered and marks the module `not_verified`, with the failed test beside it.

## Network

**Recognized by.** Nothing: every program in a run passes here, with no setting of its own.

**Correct today.** The run's proxy is the
[transparent gateway](../adr/2026-12-24-make-the-runs-proxy-the-transparent-gateway-of-its-network.md) of the
container network. It answers DNS with its own address and reads the server name of each TLS connection. An unknown
host waits for the person, for up to ten minutes per host (#166). No tool gets a proxy variable or a settings file.
If you are about to add one, the defect is in the gateway.

| Traffic | Result |
| --- | --- |
| TLS on port 443 to an allowed host | passes |
| TLS on port 443 to an unknown host | waits for the person |
| Plain HTTP on port 80 | `403`, except the files of an apt archive (`dists/`, `pool/`) on an allowed host |
| `gpg --recv-keys` over `hkp`, certificate revocation over HTTP | `403`. Over `hkps` it passes |
| Another port, UDP, a literal IP address | no way out, and nothing is asked |

**Problems met.**

- The first relay for port 80 checked the host of the first request only. A second request on the same connection could
  reach another host. A relay that decides once must serve one request.
- Tests on real projects ran with nobody to answer host requests, and 20 minutes of paid machine time went to
  timeouts. A test answers «allow once» for its project. It never adds a host to the preapproved list.
- 31 of 234 corpus projects asked for a host over plain HTTP. This limit is still open.

**Not measured.** `resolv.conf` in a container that joins a pod, Yarn without its former settings, `apt-get` in a phase,
a real Electron download, an HTTP/2 connection reused for a second host, and an app that refuses private addresses.

**Example.** The shop's Dockerfile downloads a font with `wget https://fonts.example.org/a.zip`. The build waits, the App
asks for `fonts.example.org`, and the person allows it once. Written with `http://`, the same line fails at once with
`403`, and allowing the host does not change that.

**Reference tests.** `tests/test_egress_proxy.py`, `tests/test_codebase_map_egress.py`, the
[local trial](../../benchmarks/transparent-gateway/README.md) and `RealEngineSmokeTest` in
`tests/test_codebase_map_container.py` (gate `CONTAINER`).

## Node and its package managers

Cards: [Node family](build-tools/families/node.md) · [npm](build-tools/npm.md) · [pnpm](build-tools/pnpm.md) ·
[Yarn](build-tools/yarn.md) · [Bun](build-tools/bun.md) · [monorepos](build-tools/families/js-monorepos.md)

| Tool | Recognized by | Started with | Correct today |
| --- | --- | --- | --- |
| Node | `.nvmrc`, `.node-version`, `engines.node`, image tags | the release the project declares, else the latest stable | A range takes the newest release that satisfies it, judged by npm's own `semver` |
| npm | `package.json`, npm lockfiles | `npm ci --ignore-scripts`, then the project's scripts | Keep the npm shipped with a constrained Node. Resolve npm apart only for `packageManager`, `engines.npm` or an unconstrained Node |
| pnpm | `pnpm-lock.yaml`, `pnpm-workspace.yaml` | Corepack, frozen lockfile, scripts off | `CI=true` in the restore as in the run |
| Yarn | `yarn.lock`, `.yarnrc.yml` | Corepack, `--frozen-lockfile` on Classic, `--immutable` on Berry | Without `packageManager`: an exact `engines.yarn`, then `yarn@1` for a `# yarn lockfile v1` with no `.yarnrc.yml`, then the latest |
| Bun | `bun.lock`, `bun.lockb`, a `test` script that runs `bun test` | `bun install --frozen-lockfile --ignore-scripts` | The inspector records test calls |
| Turborepo, Nx, Lerna | `turbo.json` or `turbo.jsonc`, `nx.json`, `lerna.json` | the tool's own query of its graph, then the script | A suite another command already runs is a `tests_run_elsewhere` gap, not a second run (#111) |

**Problems met.**

- **npm on an old Node.** `npm@12.2.3` stops with `EBADENGINE` on Node 14 and `ERR_REQUIRE_ESM` on Node 18.
- **Yarn Classic opened with Berry.** The lockfile is migrated (`YN0087`), and `--immutable` then refuses it (`YN0028`).
- **A nested folder with another manager.** Corepack refuses it because of the parent's `packageManager`. The folder
  gets its own `COREPACK_HOME` and `COREPACK_ENABLE_STRICT=0`.
- **pnpm 11.5.3 to 11.28.0** installs again before `pnpm run` if `CI` changed since the restore (#170).
- **pnpm 12.6 and later** gives a script a process group of its own, so the server on the port looked like a stranger's.
  Daodan follows the session of the start, not its group (#71).
- **Workspaces.** The manager that owns the workspace restores it, not the nearest folder (#155). `npm query` cannot read
  another manager's workspace protocol, and the gap names the manager (#42). Packages from a pnpm, Yarn or Bun catalog
  are judged by the files that ask for them (#173, #174, #176).
- **Malicious releases** are refused before the restore (#132).

**Example.** The shop pins Node 18 and says nothing about npm. Daodan installs Node 18 and keeps the npm it ships with.
Its old `ui/` folder has a Yarn 1 lockfile, so Yarn 1 restores it and the lockfile does not change.

**When it changes.** For a new pnpm, check `verifyDepsBeforeRun` and the process group in its executor. For a new npm,
check the oldest Node it supports. For Yarn and Corepack, check the default version and the strict mode. For Bun, check
the lockfile name and the inspector.

**Reference tests.** `tests/test_toolchain_defaults.py`, `tests/test_codebase_map_preparation.py`,
`test_verified_web_module_follows_its_processes_into_a_process_group_of_their_own` in
`tests/test_codebase_map_dynamic_app.py`, `tests/test_real_package_build_tools.py` and
`tests/test_real_monorepo_build_tools.py` (gate `BUILD_TOOLS`), and [`pnpm-version`](../../benchmarks/pnpm-version/README.md).

### Next.js and TypeScript

- Next.js before 15.5 has no `next typegen`. It reads the word as a folder, so Daodan tells
  that answer apart from a project with no routes (#140).
- Next.js before 16.5.0 counts the CPUs of the machine. A row of `VERSION_RULES` sets `CIRCLE_NODE_TOTAL`.
- scip-typescript and scip-python run on Node. Their heap is four fifths of the container's memory (`node.heap_mb`, #181).
- At each release of Next.js, check whether the rule's range still ends in the right place, with the
  [version rule protocol](../upstream-gaps.md#version-rules-how-they-are-maintained).

## Python

Cards: [Python family](build-tools/families/python.md) · [uv](build-tools/uv.md) · [pip](build-tools/pip.md) ·
[Poetry](build-tools/poetry.md) · [tox](build-tools/tox.md)

| Tool | Recognized by | Started with | Correct today |
| --- | --- | --- | --- |
| Python | `.python-version`, `requires-python`, the range in `uv.lock`, tox's `base_python` | the interpreter uv provides | The version a file names, else one inside every range stated. uv's lockfile range counts too |
| uv | `uv.lock` beside a `pyproject.toml` | `uv sync` from the lockfile | uv chooses the interpreter, and Daodan installs one its range admits |
| pip | `requirements*.txt`, `pyproject.toml`, `setup.py` | the pinned uv | Files with other names count (`requirements/base.txt`). If one fails, the others still install |
| Poetry | `poetry.lock` beside a `pyproject.toml` | Poetry, from its lockfile | The lockfile's format does not say which Poetry to use |
| tox | `tox.toml`, `tox.ini`, `[tool.tox]`, `[tox:tox]` in `setup.cfg` | tox lists its environments, then runs one | The worker limits must be added to `pass_env`, or tox drops them |
| pytest, unittest | its configuration, a CI step, the test files | the project's own command, under the recorder | Exit code 5 is `no_tests`, not a failure |

**Problems met.**

- **The wrong interpreter** (#220). The recorder installed the latest Python and dropped the range of `uv.lock`.
- **Suites on different versions** ran on the first one's interpreter. Each now has a container of its own (#166).
- **CPUs of the machine.** Python before 3.13 ignores `PYTHON_CPU_COUNT`, so uv builds and pytest-xdist get their own
  limits.
- **A test killed for memory** looked like an ordinary failure. Exit 137 now names the limit (#111).
- **Nested requirements** (`-r` inside `-r`) and `setup.py` statements over several lines were read in part (#29, #111).
- **PyGObject and pycairo** build from source and need system packages (`SOURCE_BUILDS`).

**Example.** The shop's `api` has a `uv.lock` that says `>=3.11`, and the newest Python is 3.15. The pinned uv lists 3.14
as the newest release it can install in that range. Daodan installs that one, and the locked packages have ready builds.

**When it changes.** A new uv brings a new list of Python releases, so a project with an open range can move to a new
Python the same day. Run the uv tests and one project with compiled packages before you raise the pin.

**Reference tests.** `tests/test_codebase_map_python_environments.py`, `tests/test_codebase_map_premap_python_tests.py`,
`tests/test_codebase_map_dynamic_python.py`, `tests/test_uv_local_paths.py` (gate `UV_PATHS`), `tests/test_dynamic_workers.py`
(gate `WORKERS`) and the pip, uv, Poetry and tox cases of `tests/test_real_package_build_tools.py` (gate `BUILD_TOOLS`).

## JVM

Cards: [JVM family](build-tools/families/jvm.md) · [Maven](build-tools/maven.md) · [Gradle](build-tools/gradle.md) ·
[sbt](build-tools/sbt.md) · [Ant](build-tools/ant.md) · [Clojure CLI](build-tools/clojure-cli.md)

| Tool | Recognized by | Started with | Correct today |
| --- | --- | --- | --- |
| Maven | `pom.xml` | the effective POM, then the `test` phase, `spring-boot:run` or `exec:java` | The build and the tests follow the project's wrapper, checked. Without one, the version the project asks or the latest stable |
| Gradle | `settings.gradle(.kts)`, `build.gradle(.kts)` | Gradle's own model, then `test`, `bootRun` or `run` | One run for each nested build. The wrapper decides the version |
| sbt, Ant, Clojure | `build.sbt`, `build.xml`, `deps.edn` | the tool's own listing | A tool with no declared version takes the latest stable |

**Problems met.**

- **Nested aggregators** gave Maven modules to the wrong parent. Each aggregator owns only its direct members (#142).
- **The Java version of a Gradle build** is often in a script only Gradle can run. Until Gradle answers it is a
  `toolchain_undeclared` gap, not a guess.
- **Hosts at test time.** Surefire resolves its provider late, and a toolchain plugin downloads a JDK. Commons CSV asked
  for `archive.apache.org` and a Gradle sample for `api.foojay.io`. Both pass once the person allows them.
- **Memory.** `JAVA_TOOL_OPTIONS` gives the JVM 80% of the container and its number of CPUs.
- Proxy settings for the JVM and Maven's `settings.xml` are gone since #221. Do not bring them back.

**Example.** The shop's `billing` service has a Gradle wrapper and a second build in `tools/`. Daodan uses the wrapper's release,
asks Gradle once for each build and shows two modules. The first test asks for a host nobody allowed, and the App asks.

**When it changes.** Record the Gradle answers again (`tests/fixtures/premap/versions/gradle/record.py --all`) and the
Maven ones (`tests/fixtures/premap/maven/record.py`). Check that the plugins pinned in the commands still run on the new
release.

**Reference tests.** `tests/test_codebase_map_premap_maven.py`, `tests/test_codebase_map_dynamic_jvm.py`,
`tests/test_codebase_map_indexers_jvm.py` (gate `JVM`), `tests/test_real_jvm_build_tools.py`, `tests/test_clojure_aliases.py`
(gate `BUILD_TOOLS`) and `tests/test_ant_command_nodes.py` (gate `PREMAP`).

## Rust, Go, .NET and Zig

Cards: [Cargo](build-tools/cargo.md) · [Go](build-tools/go.md) · [.NET](build-tools/dotnet.md) · [Zig](build-tools/zig.md)

| Tool | Recognized by | Started with | Correct today |
| --- | --- | --- | --- |
| Cargo | `Cargo.toml` | `cargo metadata`, then `cargo test` and `cargo run --bin` | A server's subcommand comes from its systemd service. A refused lockfile keeps the `--no-deps` model, with its cause |
| Go | `go.mod`, `go.work` | `go list`, then `go test` and `go run` | The `go` line is a minimum |
| .NET | `.sln`, `.slnx`, `.csproj`, `.fsproj`, `.vbproj` | MSBuild's own evaluation, then `dotnet test` and `dotnet run` | NuGet sources come from `dotnet nuget list source` |
| Zig | `build.zig` | the build's own steps | Daodan passes no parallelism or memory option. The [card](build-tools/zig.md) says why |

**Problems met.**

- **LLDAP printed its usage and stopped.** Nothing in `Cargo.toml` says `run`. The project's own `.service` file does
  (#219). It now stops later and names the secret it needs, which the App asks for.
- **Cargo tables** were read by hand and called two local crates external. They come from Stack Analyzer (#38).
- **A library pkg-config lacks.** The gap `system_package_unavailable` names the Ubuntu package. Daodan does not install
  it by itself (rule 8, #80).
- **Alacritty** needed `libXcursor.so.1`, which the program loads only when it starts.
- **Go and .NET SemVer ranges** (`11.0.x`, `9.0.x`, `1.24.x`, `^1`) failed with `no resolver wired` until `go` and
  `dotnet` joined `RESOLVERS` (`node.newest` over `mise ls-remote`), with `go.mod` minimums composing as `>=version`.

**Example.** The shop's `inventory` server is a Cargo binary whose service file says `ExecStart=/usr/bin/inventory serve`.
Daodan starts `cargo run --bin inventory -- serve`. Without the service file it would start the binary with no subcommand.

**When it changes.** For Rust, raise the toolchain and rust-analyzer together. For .NET, check the fork of scip-dotnet in
the [register](../upstream-gaps.md#scip-dotnet).

**Reference tests.** `tests/test_cargo_resolution.py`, `tests/test_codebase_map_dynamic_rust.py` (gate `CARGO_RUNNER`),
`tests/test_codebase_map_premap_dotnet.py`, `tests/test_codebase_map_dynamic_dotnet.py`,
`tests/test_preparation_pkgconfig.py`, `tests/test_zig_build_steps.py` (gates `BUILD_TOOLS` and `ZIG`) and
`tests/test_native_command_nodes.py` (gate `PREMAP`).

## C and C++

Cards: [C and C++ family](build-tools/families/c-cpp.md) · [CMake](build-tools/cmake.md) · [Meson](build-tools/meson.md) ·
[Make](build-tools/make.md) · [Autotools](build-tools/autotools.md) · [Bazel](build-tools/bazel.md) ·
[Conan](build-tools/conan.md) · [vcpkg](build-tools/vcpkg.md)

- **Recognized by** the build file of each tool (`CMakeLists.txt`, `meson.build`, `Makefile`, `configure.ac`,
  `MODULE.bazel` or `WORKSPACE`, `conanfile.*`, `vcpkg.json`).
- **Started with** the tool's own model: CMake's file API, Meson's introspection, Bazel's query. The common product is a
  compilation database, which scip-clang reads. Tests run under Callgrind.
- **Correct today.** The step 4 model and the step 5 build can use different CMake releases. The [card](build-tools/cmake.md)
  names both, so check both when you raise one. Conan and vcpkg packages come from the project's manifest, and vcpkg's
  registry baseline is not the version of its program.
- **Problems met.** Callgrind slows a server enough to make its integration tests time out (LLDAP). That is a limit of the
  observer, not a broken project. The kernel can kill several compilers together, and the gap then says `tests_killed`.

**Example.** The shop's label printer has a `CMakeLists.txt` and a `vcpkg.json`. vcpkg restores the libraries, CMake writes
the compilation database, and the map shows the calls between its functions.

**Reference tests.** `tests/test_real_compiled_build_tools.py` (gate `BUILD_TOOLS`), `tests/test_codebase_map_premap_cmake.py`
and `tests/test_codebase_map_indexers_clang.py` (gate `CLANG`). Record the model again with
`tests/fixtures/premap/cmake/record.py` or the Meson one beside it.

## Images, Compose and Kubernetes

Cards: [BuildKit](build-tools/buildkit.md) · [Docker Compose](build-tools/docker-compose.md) ·
[Kubernetes profiles](build-tools/families/kubernetes-profiles.md) · [Helm](build-tools/helm.md) ·
[Kustomize](build-tools/kustomize.md) · [Skaffold](build-tools/skaffold.md)

| Tool | Recognized by | Started with | Correct today |
| --- | --- | --- | --- |
| BuildKit | any Dockerfile or `Containerfile` | BuildKit parses it, a rootless daemon builds it, the image starts in the pod | A Dockerfile nobody builds is a start only if its folder holds every source it copies |
| Compose | `compose.yaml`, `docker-compose*.yml` | Compose's own model. Services are listed first without resolving the environment | A value the project does not give is asked for or left as a gap, never invented |
| Helm, Kustomize, Skaffold | `Chart.yaml`, `kustomization.yaml`, `skaffold.yaml` | the tool renders its manifests offline | The manifests give a start its port, variables and files. No cluster is started |

**Problems met.**

- 40 image builds failed in 25 projects because Daodan guessed the build context. The guess is now an
  `image_build_unstated` gap (#28).
- An `ARG` with an empty default was taken as a missing base image (#29).
- A start that is an image has no command words. A record check refused it and stopped the analysis (#130).
- The driver keeps only the two ends of a long build log, so the step that failed is read from its exit code. The
  [register](../upstream-gaps.md#register-of-forks-and-gaps) has the row.
- `gpg --recv-keys` in a Dockerfile fails over `hkp`. The remedy is in the project: `hkps`, or the key in the repository.
- Never give a container the engine's socket, not even for Testcontainers. It would give the project's code the engine
  (#227).
- A Compose `build.context` set to a remote URL (`https://...`, `git@...`) was mangled by `posixpath.normpath` and sent
  to BuildKit as `/work/https:`. Remote contexts are now kept verbatim, predicted `incomplete` (`image_outside_project`)
  and refused before build.

**Example.** The shop has `deploy/Dockerfile` that copies `package.json`, which is in the root. No CI step or Compose file
says which folder to build from. Daodan does not try the build, and the gap names the line and the missing source.

**Reference tests.** `tests/test_codebase_map_premap_dockerfile.py` (gate `PREMAP`), `tests/test_codebase_map_docker_build.py`
(gate `MODULE_RUNTIME`), `tests/test_codebase_map_dynamic_services.py` (gate `COMPOSE`), `tests/test_premap_compose_syntax.py`,
`tests/test_real_native_task_tools.py` and `tests/test_real_k8s_profiles.py` (gate `BUILD_TOOLS`), and
[`kubernetes-starts`](../../benchmarks/kubernetes-starts/README.md).

## CI steps, apt and task runners

Cards: [task runners](build-tools/families/task-runners.md) · [just](build-tools/just.md) · [Task](build-tools/task.md) ·
[mise](build-tools/mise.md)

- **Recognized by** GitHub workflows, `justfile`, `Taskfile.yml`, `mise.toml` and shell scripts. A `.sh`
  file is shown to the model and is never a start by itself. `.bat`, `.cmd` and `.ps1` files are not read, and other CI
  systems are left to the model (#99).
- **Correct today.** An apt install of the CI job becomes a default step of the suite it serves, one step at a time. A step
  that needs an earlier repository setup is not moved before it. A matrix argument with several values stays conditional
  (#158). A job whose matrix is only Windows or macOS declares no Linux test.
- **Problems met.**
  - `sudo -E`, `DEBIAN_FRONTEND=`, `-qqy`, names such as `g++` and recommended packages were missed (#166).
  - `GITHUB_ENV`, `GITHUB_PATH` and `GITHUB_OUTPUT` mean something only on GitHub's runner. The gap is
    `ci_step_incomplete`.
  - Healthchecks asks for packages of another Ubuntu release. The step is skipped with its cause, and `coverage` is then
    missing. This is still open.
  - Alacritty lost a suite that passes on Linux because its only declaration is in a Windows and macOS job. This was kept
    on purpose.

**Example.** The shop's CI runs `sudo apt-get install -qqy libvips-dev` before the image tests. Daodan installs the same
package before that suite. If the line installs `$PACKAGES`, the App shows a gap that quotes the line.

**Reference tests.** `tests/test_findings_system_packages.py`, `tests/test_findings_ci.py` (gate `MODULE_RUNTIME`),
`tests/test_ci_prerequisites.py` (gates `CI_PACKAGES`, `NORMCAP` and `NORMCAP_DBUS`) and `tests/test_real_native_task_tools.py`
(gate `BUILD_TOOLS`).

## Desktop windows, Electron and Tauri

Page: [desktop windows](../architecture/services/desktop-windows.md)

- **Recognized by** what the start reaches on the call graph, such as Tk, Qt or GTK, or by the Electron or Tauri package.
  The name of a script proves nothing (#48, #49).
- **Started with** a private screen and a private session bus. Electron is driven by Playwright and Tauri by WebKitGTK's
  inspector. A window is read through Tk itself or through the accessibility bus (AT-SPI).
- **Problems met.**
  - A fixed pause after a press lost slow handlers. The reader now waits until the app is quiet (#133).
  - The recorder's signal waited inside the toolkit's loop. `signal.set_wakeup_fd` wakes it (#53).
  - A second window stops the presses, because the reader can no longer tell which window it holds.
  - customtkinter's own buttons, Kivy, Dear PyGui and Alacritty's canvas show no control. This is a limit, not a failure.
  - NormCap needs a desktop portal for screenshots that the container does not have.
  - Starting Electron without browser exploration (`explore=False`) crashed as `root` in Kiri without `--no-sandbox` and
    then had no port to wait for. Electron modules now export `ELECTRON_DISABLE_SANDBOX=1` (read in
    `electron_main_delegate.cc` before the `getuid() == 0` check), install `python3-xlib` and confirm readiness on
    `DISPLAY=:99` via `window_probe.py`.
- **When it changes.** For Electron and Playwright, run the Electron visits first. For GTK or Qt, check the names of the
  roles: GTK 3 says `button` where others say `push button`.

**Example.** The shop's `till` program opens a Tk window. Daodan finds it from the call graph, opens it on a private screen
and presses «Print receipt». The map links the button to the functions that ran.

**Reference tests.** `test_real_kiri_starts_a_tkinter_script_without_a_manifest` in `tests/test_codebase_map_dynamic_app.py`
(gate `MODULE_RUNTIME`), [`gui-python`](../../benchmarks/gui-python/README.md) and
[`gui-atspi`](../../benchmarks/gui-atspi/README.md) (gate `SEQUENCE`).

## The tools Daodan relies on

| Tool | What went wrong | Correct today | Where to check |
| --- | --- | --- | --- |
| Kiri | Two engines on one folder. A container larger than the WSL machine. A socket given to a project | One `engine.lock`. The memory of a container never passes that of the WSL machine (#179, #189). No socket. It needs cgroup v2, which a cloud session lacks | `tests/test_codebase_map_kiri_linux.py`, `tests/test_codebase_map_container.py` (gate `CONTAINER`), [`kiri-everywhere`](../../benchmarks/kiri-everywhere/README.md) |
| Playwright and Chromium | Chromium's own calls to `gvt1.com` asked the person for a host. A layout measure cost more than its rule allowed and was removed (#196) | Chromium does not resolve `*.gvt1.com`. Only the observer prepares browsers | `tests/test_w3_high_fixes.py`, `tests/test_codebase_map_dynamic_app.py` (gate `MODULE_RUNTIME`) |
| OWASP ZAP | An active scan would change the project's data | Passive only, on the gateway's port 3128. The version is checked in the report | `tests/test_codebase_map_zap.py`, `tests/test_zap_launcher_pairs.py` (gate `MODULE_RUNTIME`), [`zap-proxy`](../../benchmarks/zap-proxy/README.md) |
| SCIP indexers | Fixed heaps, defects in official releases | Heap from the container. A fork only at a pinned commit, with its row in the register | `tests/test_codebase_map_indexers_*.py` (gates `INDEXER`, `JVM`, `CLANG`) |
| Stack Analyzer | Its answer was not found when Windows shortened the temporary folder (#177). Manifests read twice | An internal package. Update it with the [stack catalog agent](../../.claude/agents/stack-catalog.md) | `tests/test_codebase_map_stack_analyser.py`, `tests/test_codebase_map_stack_recognition.py` |
| Mukade | The pin moved in one place and not in the others (#117, #164). A release disappeared (#154) | `MUKADE_VERSION` in `engines.py` is the source, and the bundled tools read it. `MUKADE_TAG` in `tests/llm_gateway.py` and `MUKADE_REF` in `tests/modal_live_llm.py` move with it | `tests/test_llm_gateway.py` |
| Modal | GitHub Actions was paid to wait for it (#102). Runs were started again while the first was alive | Started from a cloud session or the owner's computer, on request. If the stream drops, look at the same run | [development](../development.md) |
| The Janura model | A run outside its hours looked like a network failure | Monday to Friday, 8:30 to 19:00 Italian time. Note the date of each run: the served model can change | `DAODAN_LIVE_LLM=1` with `python tests/modal_pytest.py --live-llm` |

**Example.** A test on the shop fails at 20:10 because the model refused the connection. Before you look for a defect,
check the hour. The gateway was closed, and the same test passes the next morning.

## When a tool releases a new version

1. **Read** the tool's card, its section here and its rows in the [register](../upstream-gaps.md#register-of-forks-and-gaps).
   Then read the release notes, and the published source where a row names a file.
2. **Move the pin** with its hash, in every place the card names. If a behaviour differs between releases, use
   [`VERSION_RULES`](../upstream-gaps.md#version-rules-how-they-are-maintained) with a range. Never test for one project.
3. **Record** the fixtures again if the command words or the output changed. The recorders refuse to run outside a container.
4. **Test** in the order below, and stop at the first level that fails.
5. **Write** the result: the date in the register, the [planner card](planner-cards.md), the tool's card and, if something
   went wrong, this page.

Check in particular the [memory and CPU count](../upstream-gaps.md#version-rules-how-they-are-maintained) the new
release sees, its default for scripts, new hosts it contacts, and the oldest runtime it supports.

**Example.** pnpm releases a new major. You read that the lockfile format changed, move the pin and record the answers
again. The free tests pass, and one real project shows a new host. You allow it once and write the host in the pull request.

## Reference tests, from free to paid

| Level | Cost | Command |
| --- | --- | --- |
| 1 · Pure tests of what you touched | free, in a cloud session | `pytest <files> -q` |
| 2 · The gateway with real clients | free, in a cloud session as root | `sudo python benchmarks/transparent-gateway/trial.py --out results.json` |
| 3 · Python suites without an engine | Modal | `modal run tests/modal_pytest.py --args "<files> -q"` |
| 4 · One tool on a real Kiri | Modal, a virtual machine | `modal run tests/modal_engine_pytest.py --smoke BUILD_TOOLS --args "tests/test_real_jvm_build_tools.py -q"` |
| 5 · One pilot project | Modal | `uv run --with 'modal[api-proxy-support]' python benchmarks/module-runtime/pilot.py --groups base-1 --only <project> --out <folder>` |
| 6 · All five pilot projects | Modal, the most expensive | the same command without `--only` |

- Levels 3 to 6 start only when the owner asks, and never from GitHub Actions.
- The gate after `--smoke` is the name in each section. Without it, the real tests are skipped and the run still looks
  green: read the number of skipped tests.
- A run that asks for hosts needs an answer. Check that the test gives one before you pay for the machine.

**Example.** You change how Maven finds the shop's modules. The pure tests pass for free. You ask the owner for one run of
the Maven case on a real Kiri. The pilot is not needed, because no start changed.

### Baseline of the free tests

On 24 December 2026, at `603b86fc`, the level 1 tests this page names (without the `test_real_` files) ran in a cloud
session: **1,679 passed, 17 failed and 168 were skipped**, most of them because their gate was off. Compare a new run
with this list before you blame your change.

| Failing file | Tests | What the failure says |
| --- | ---: | --- |
| `tests/test_codebase_map_docker_build.py` | 11 | its stand-in expects two values from `container.PHASE_REPORT`, which now holds more |
| `tests/test_codebase_map_dynamic_app.py`, `tests/test_codebase_map_container.py` | 2 | they use `passive_run` and `engine_pass` where the code no longer has them |
| `tests/test_codebase_map_dynamic_rust.py`, `tests/test_findings_system_packages.py` | 2 | their stand-ins expect the former number of phases and the former `install` arguments |
| `tests/test_codebase_map_preparation.py` | 1 | a check on where the restore writes its log. Cause not established |
| `tests/test_codebase_map_dynamic_dotnet.py` | 1 | the stand-in engine does not find the Mono.Cecil package. Cause not established |

The environment needs the packages of `daodan/core/requirements.txt` with `pytest`, `keyring` and `mcp`. Without `mcp`,
two more tests fail.

### The five pilot projects

They are the shared reference for tests and starts. The last run on 24 December 2026 passed 3 of 15 suites and verified 1 of
6 starts. The [pilot page](../../benchmarks/minimum-product/pilot.md) has the cause of each miss.

| Project | What it proves | Known state |
| --- | --- | --- |
| Paperless-ngx | pnpm, Angular, Playwright, uv with an open range | The page answers on 4200. The backend suite waits for a new run after #220 |
| Alacritty | Cargo, a native window | The window opens and shows no control |
| LLDAP | a Cargo server, a systemd subcommand, a Dockerfile with `gpg` | Needs a secret from the person. The image stops at the key server |
| Healthchecks | Django, Compose, apt packages in CI | Answers HTTP 400. `coverage` is missing |
| NormCap | Qt, D-Bus, a Python window | The window is read. Three tests need a screenshot portal |

## Open points

| Point | What settles it |
| --- | --- |
| The resolver of a container that joins a pod | `test_a_pod_joiner_resolves_its_service_and_reaches_an_allowed_host_through_the_gateway` on Modal |
| Yarn, `apt-get` and Electron through the gateway | one real project for each, at level 4 |
| Downloads over plain HTTP | a decision of the owner: 31 of 234 projects need it |
| 17 reference tests are red on `develop` | see [the baseline](#baseline-of-the-free-tests) |
| Paperless-ngx backend on the Python of its lockfile | the pilot with `--only paperless-ngx` |
| A secret given in the conversation or the vault, on a real Kiri | one start that needs it, such as LLDAP |

## Add to this page

Add a problem when it cost a wrong run or a wrong fix, and it can happen again. Write what happened, the pull request, and
the rule that holds today. Put commands and pins in the card and a defect of the tool in the register. If a rule here
stops being true, change it in the pull request that changes the code. Give a new edge case an **Example.** with the shop.
