# Go

Go's toolchain is also its build system and module manager (`go.mod`, `go.work`). It belongs to no family page: this
card is complete by itself ([index of the cards](README.md)).

The problems met with it, the rule that holds today and the tests to run when it changes are in the
[tool playbook](../tool-playbook.md#rust-go-net-and-zig).

## At a glance

| Field | Value |
| --- | --- |
| Support level | 5/5 ([scale](README.md#support-scale)) |
| Capabilities | Module discovery in the container. Model: yes. Command nodes: partial (no `command_files`; the model states `starts`). Restore: yes. Index: yes (Go, and the C files of cgo through scip-clang). Run and test: yes |
| Official site | [go.dev](https://go.dev/) |
| Bundled tools | Go `1.27.3` (`VERSION` in `daodan/core/preparation/go.py`; the same in `daodan/core/premap/go.py`), scip-go `v0.2.9` (`VERSION` in `daodan/core/indexers/go.py`), recorder `dynamic-record-go` version `1` (`daodan/core/dynamic/go.py`) |
| Trigger files | `go.mod` (model, restore, nested modules too), `go.work` (workspace) |
| Gate | `"golang": ["go"]` in `daodan/data/build-tools.json`: the model source runs when [step 3](../../architecture/steps/03-recognize-stack.md) names `golang` |

## In the pipeline

Every `go` command runs in Daodan's container
([Run project code only in Daodan's container](../../adr/2026-12-11-run-project-code-only-in-daodans-container.md)).

| Step | Where it runs | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| [4 `find_modules`](../../architecture/steps/04-find-modules.md) | Container (`go`) | The modules, nested ones too, their packages, ignored files, cgo packages, `replace` lines, the workspace of a `go.work`, `GOPROXY`, and the packages named `main` | `units` (`go-module`), `workspace`, `toolchains`, one `starts` entry (`go run .` or `go run ./<dir>`) per `main` package, and one `builds` entry for the module's [programs with a window](#programs-with-a-window) |
| [5 `link_calls`](../../architecture/steps/05-link-calls.md) | Container (analyzer `scip-go`, `NEEDS_CONTAINER = True`; `scip-clang` for cgo) | scip-go in each module that holds a Go file; up to 8 further runs for files the first build leaves out (another GOOS, GOARCH, cgo or tags); a Go file that only a Dockerfile's build stage copies in is indexed in that stage; a module's cgo packages are built under Bear for scip-clang ([C and C++](families/c-cpp.md)) | One SCIP index per run; a compilation database for the cgo C files |
| [7 `run_and_observe`](../../architecture/steps/07-run-and-observe.md) | Container (observer `dynamic-record-go`; `dynamic/runner.py` for starts) | Daodan's recorder `go_record.go` rewrites the copy's sources, then `go test` runs in each module that holds a `_test.go` file; `go run` for a start | `calls.tsv` and the recorder's table, read as observed call sites; the start of a `main` package |

Go reports the requirements of each module through `go mod edit -json`. A direct requirement links two modules of the
project when both are members of one `go.work`, or when a `replace` names a folder. Otherwise it is a package, with the
name and the version of the fork when a `replace` names one. A missing replacement directory leaves a gap.

In a workspace the `replace` lines hold [as Go applies them](https://go.dev/ref/mod#go-work-file-replace):

- a member is never replaced;
- the `go.work` comes first, then the `go.mod` of any member, whose `replace` holds for the whole workspace;
- a module outside the workspace follows its own `go.mod` alone.

Go refuses a whole workspace when the folder of one member is missing. The gap keeps Go's reason, and Daodan asks Go
about each module alone, with `GOWORK=off`. The links and the `replace` lines of the workspace still hold. Two
workspaces can hold modules of the same name, so each link keeps
[its folder](../../adr/2026-12-21-keep-the-resolved-directory-on-local-dependencies.md).

**Example.** The shop's `go.work` lists `./api` and `./tools/gen`. The `go.mod` of `gen` replaces `example.org/codec`
with the folder `codec`, and `api` requires `example.org/codec`. Daodan links `api` to that folder, because Go builds it
from there, and lists no published release.

**Example.** The `go.work` also lists `./legacy`, which the copy lacks. The page shows why Go refused the workspace. `api`
and `gen` keep their versions, their links and their starts.

Go also refuses a workspace whose members put different things in the place of one module. The gap keeps that reason too.
For that module each member follows its own `go.mod`, as Go builds it with `GOWORK=off`, and the other links of the
workspace stay. **Example.** `api` replaces `example.org/codec` with `fork-a`, and `gen` replaces it with `fork-b`. The
map gives `fork-a` to `api` and `fork-b` to `gen`.

A `go.mod` without a `module` line is often an empty file that keeps its folder out of the module around it. No module
can ask for it, so its gap keeps Go's reason and the links of the others stay. **Example.** `testdata/go.mod` is empty.
`api` keeps its link to `lib`.

A fast scan, which asks Go nothing, follows the same rules on the files, for direct and `// indirect` requirements. A
module taken from a folder or from a member is no published package. A fork takes the place of the original. Its row
keeps the path that `go.mod` requires as an alias, which also tells the technology. **Example.** `api` requires
`example.org/codec` v1.0.0, a member of the workspace. The fast scan lists no published package for it. The full
analysis also links `api` to its folder.

**Example.** `api` requires `github.com/openai/openai-go` and replaces it with `example.org/openai-go` v1.2.1. The map
lists `example.org/openai-go`, and OpenAI is still a technology of `api`.

**Open:** Mercury opens no folder of examples, so a fast scan misses the `replace` of a member that is there. The full
analysis has Go's answer for every `go.mod` that Go read. **Example.** `api` requires `example.org/wire`, and the
member `examples/demo` replaces it with a fork. The fast scan lists the original, the full analysis lists the fork.

A [`tool` line](https://go.dev/ref/mod#go-mod-file-tool) makes a program a dependency of the module. Go writes
`// indirect` beside its requirement when no package imports it, and the module asks for it all the same. Its module is
the one with the longest path that holds the program's. **Example.** `api` has `tool example.org/gen/cmd/gen` and requires
`example.org/gen` v1.0.0 `// indirect`. `gen` is among the dependencies of `api`. Its other `// indirect` lines are not.

**Open:** a fast scan says nothing of a requirement that a `replace` sends to a folder outside the copy. The full analysis
has a gap there. **Example.** `api` replaces `example.org/codec` with `../../codec`, a folder of another repository. The
fast scan lists no `codec` and gives no reason.

The restore is `go mod download` in each module, in the preparation
([Restore dependencies in the preparation](../../adr/2026-11-28-restore-dependencies-in-the-preparation-and-run-from-what-it-restored.md)).
The execution runs with `GOPROXY=off`.

A module with C code is prepared with a download also when only the local modules it builds ask for published ones.
**Example.** `app` holds C code and requires only the folder `../codec`, which requires `example.org/wire`. The
preparation downloads `wire` before it builds `app`.

With no declaration mise installs the current stable Go release. A version in `go.mod` or `go.work` is a minimum.
A bundled Go that satisfies the minimum can run these commands. A separate exact request takes precedence
([Resolve project toolchains in Kiri and use the latest stable release by default](../../adr/2026-12-23-resolve-project-toolchains-and-use-the-latest-stable-by-default.md)).
The CI's `stable` (`go-version` of `actions/setup-go`) is the newest release. Its `oldstable` leaves a gap.
Every command has `GOTOOLCHAIN=local`, so a `toolchain` line downloads no Go by itself, and `GOTELEMETRY=off`.

## Programs with a window

`go list` names every package a program depends on (`Deps`). One that depends on the package where Fyne
(`fyne.io/fyne/v2/app`) or Gio (`gioui.org/app`) creates its windows starts on the `desktop` surface
([decision](../../adr/2026-12-27-read-the-window-of-a-start-from-its-build-tool-and-its-desktop-entry.md)). The surface is inferred: a `ui.json` of the project can state another.

- The preparation installs the development packages both toolkits ask for on Linux, and their C code is compiled by a
  `go build` of its own before the start.
- It also installs, before that build, the packages of the other C libraries the module's packages are compiled with. The
  go command reads them from the [`#cgo` lines](https://pkg.go.dev/cmd/cgo#hdr-Using_cgo_with_the_go_command) of every
  package, and Ubuntu's indexes give the package of each one the image lacks
  ([decision](../../adr/2026-12-27-ask-go-and-cargo-which-system-libraries-a-program-with-a-window-is-compiled-with.md)).
  A name in no package, or in several, is a line of the preparation's log.
- Wails is not read: its programs need the `wails` command and build tags.

**Example.** The shop's module holds `cmd/till`, with a Fyne window, and `cmd/api`, a server. Daodan compiles `cmd/till`,
starts it on a private screen and waits for its window. It starts `cmd/api` as before and waits for its port.

**Example.** The till plays a video at the end of a sale, and its package `player` has `#cgo LDFLAGS: -lmpv`. Ubuntu has
`libmpv.so` in `libmpv-dev`: Daodan installs that package before it compiles the till.

## Commands Daodan runs

Step 4, with `GOFLAGS=-mod=readonly GOTOOLCHAIN=local CGO_ENABLED=1`; the module commands also with `GOWORK=off`, and
once more in workspace mode for a module under a `go.work`:

```sh
go env -json GOPROXY           # project root
go work edit -json             # each folder with a go.work
go mod edit -json              # each folder with a go.mod
go list -m -json
go list -e -json ./...         # the only one in the preparation
```

Restore, in the preparation, in each module:

```sh
go mod download
```

Then, in each module with a program that opens a window. It compiles nothing:

```sh
go list -e -deps [-tags <those of the build>] -f '<CgoPkgConfig and CgoLDFLAGS of each package>' ./...
```

Step 5, scip-go built in the preparation with Daodan's Go, then run in the execution with `CGO_ENABLED=1
GOFLAGS=-mod=readonly GOPROXY=off GOTOOLCHAIN=local`; each run stops after 3600 seconds:

```sh
go install github.com/scip-code/scip-go/cmd/scip-go@v0.2.9
scip-go --output=$OUT/index-<n>.scip <patterns>
bear --force-wrapper --output <compile_commands.json> -- \
  env CGO_ENABLED=1 GOFLAGS= GOPATH=<path> GOCACHE=<path> GOPROXY=off GOTOOLCHAIN=local go build -work <cgo packages>
```

Step 7, in the execution, with `GOPROXY=off`; each module's tests stop after 1800 seconds:

```sh
go build -o daodan-go-record go_record.go      # Daodan's Go, GOTOOLCHAIN=local GOFLAGS= GOWORK=off
daodan-go-record /work $OUT/table.json <module roots>
go list -e -f '{{if or .TestGoFiles .XTestGoFiles}}{{.ImportPath}}{{end}}' ./...     # how many packages have tests
DAODAN_GO_RECORD=$OUT/calls.tsv go test -vet=off ./...     # or the command a `tests` entry declares
go build -o /dev/null ./<dir> ...              # first, for the module's programs with a window
go run .                                       # the start; `go run ./<dir>` for a package below the module
```

## CPU and memory in the container

- **What Go counts.** The analyzer, the observer and the starts get `GOMAXPROCS` from the run's shape (`WORKERS` in
  `preparation/go.py`), and Daodan passes `go test` and `go build` no `-p`. The step-4 run has a memory limit alone, so the
  go command sizes its parallelism by the CPUs the container shows. The starts of `dynamic/runner.py` run on the CPUs of the run's shape:
  the script is pinned to them with `taskset` and receives their number as `DAODAN_CPUS`.
- **Which parameter receives `container.shape`.** None of the command line: `GOMAXPROCS` is the count of the run's
  shape for the build of scip-go and for scip-go too. `container.shape` gives a memory to each
  run over the least its module states: 2 GB at step 4, 4 GB for the analyzer (`MEMORY` in `indexers/go.py`), 4 GB
  for the observer (`MEMORY` in `dynamic/go.py`)
  ([Size project containers like a CI runner](../../adr/2026-12-10-size-project-containers-like-a-ci-runner-from-free-memory.md)).
  Go has no entry in `VERSION_RULES`
  ([Version rules: how they are maintained](../../upstream-gaps.md#version-rules-how-they-are-maintained)).
- **How a process killed for memory reaches the person.**
  - Step 4: the killed command is a `model_failed` gap with the end of its output, and a second one on its folder
    whose cause names the memory limit of its run in GB.
  - Step 5: the analyzer does not start with less than 4 GB free, and says the free and the needed memory. A module
    whose scip-go did not end with code 0 is reported with that code or with the time limit, and each of its files says
    so: the other modules stay ([what a cut run leaves](../../architecture/steps/05-link-calls.md#what-a-cut-or-failed-run-leaves)). An
    analyzer that runs out of memory stops the heavier ones after it
    ([Run analyzers lightest first](../../adr/2026-12-11-run-analyzers-lightest-first-and-stop-heavier-ones-after-an-out-of-memory.md)).
  - Step 7, tests: an exit code 137 is the `tests_killed` gap, which states the container's memory limit in GB and
    the time limit. The recorder writes each call as it happens, so what ran until then is observed.
  - Step 7, starts: the gap is `memory_limit_reached`, with the limit and the remedy.

## Progress

[`total`](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool), returned in step 7 for the tests.

[`go test`](https://pkg.go.dev/cmd/go#hdr-Test_packages) prints a line for each package that ended, `ok` or `FAIL` with
its name. The observer and the checks before a start count those lines, and ask `go list` just before how many packages
have a test file. The unit is `packages`.

- The total is that of `go test ./...`, with or without `-vet=off`. Another command of the project can choose other
  packages, with options and patterns of its own: it has the count alone.
- Go prints the packages in their order, so a long one holds back those that ended after it.
- `go build -v -json` says only when a package starts, and `go mod download -json` writes nothing until all the
  downloads have ended.

## Code

- A fast scan leaves the names of the modules and the links between them to Go.
- [`daodan/core/premap/go.py`](../../../daodan/core/premap/go.py): the model source.
- [`daodan/core/preparation/go.py`](../../../daodan/core/preparation/go.py): the pin with its SHA-256, the files whose
  version is a minimum (`MINIMUMS`), the restore line;
  [`daodan/core/container_runner.py`](../../../daodan/core/container_runner.py) (`TOOLS["go"]`).
- [`daodan/core/preparation/go_modules.py`](../../../daodan/core/preparation/go_modules.py): not the project's modules
  but those of Daodan's own Go helper (`daodan-dockerfile`, see [BuildKit](buildkit.md)). Daodan downloads on the
  host each file its `go.sum` names from `proxy.golang.org`, and the container builds the helper with
  `GOPROXY=file://...` and no network.
- [`daodan/core/indexers/go.py`](../../../daodan/core/indexers/go.py): the analyzer;
  [`indexers/clang_run.py`](../../../daodan/core/indexers/clang_run.py) (`go`): the cgo build under Bear.
- [`daodan/core/dynamic/go.py`](../../../daodan/core/dynamic/go.py) and
  [`go_record.go`](../../../daodan/core/dynamic/go_record.go): the observer and its recorder;
  [`dynamic/runner.py`](../../../daodan/core/dynamic/runner.py): starts (family `go`).

## Limits and known gaps

- A `go` command that fails, a package `go list` reports broken, or a module no command names is a `model_failed` gap.
- A cgo file (`import "C"`) has no document in the scip-go index, nor has a file no configuration builds or one past
  the 8 further runs; each is reported with its reason. Calls between Go and C are the `not-joined` gap
  ([Report separately indexed language pairs as not joined](../../adr/2026-12-11-report-separately-indexed-language-pairs-as-not-joined.md)).
- A Dockerfile stage is replayed only up to its `go build` or `go install`
  ([Widen Dockerfile stage replay only with an indexer that reads it](../../adr/2026-12-06-widen-dockerfile-stage-replay-only-with-an-indexer-that-reads-it.md)).
- The recorder does not see callees outside the modules, functions the runtime starts or foreign code calls back,
  deferred calls, and files it could not give site numbers (`sites_unrecorded`). A recorder that does not build or
  run is `recorder_failed`. The test outcomes are `no_tests`, `tests_not_started`, `tests_failed`, `tests_timeout` and
  `tests_killed`.
- A failed `go mod download` is `restore_failed`; a Go version no installer has is `toolchain_unavailable`.
- A module host outside the package registries opens only after the person approves it
  ([Open only package registries and toolchain hosts without asking](../../adr/2026-11-27-open-only-package-registries-and-toolchain-hosts-without-asking.md)).

## Tests

- [`tests/test_go_workspaces.py`](../../../tests/test_go_workspaces.py): the rules of a workspace, for Go's answers and
  for Mercury's reading of the same files, as they are written and with every request written as `// indirect`
- [`benchmarks/mercury-kiri/native/test_go_cargo.py`](../../../benchmarks/mercury-kiri/native/test_go_cargo.py): the same
  workspaces and 12 public projects with the real `go` command in Kiri, by hand
  ([Real proofs](../../development.md#real-proofs))
- [`tests/test_codebase_map_indexers_go.py`](../../../tests/test_codebase_map_indexers_go.py)
- [`tests/test_codebase_map_dynamic_go.py`](../../../tests/test_codebase_map_dynamic_go.py)
- [`tests/test_preparation_native_libraries.py`](../../../tests/test_preparation_native_libraries.py): the libraries of a
  program with a window
- [`tests/test_tool_progress.py`](../../../tests/test_tool_progress.py), with a Go on the `PATH`
- [`tests/test_real_compiled_build_tools.py`](../../../tests/test_real_compiled_build_tools.py), with the real tools.

Measures on real projects: [`benchmarks/tool-coverage/`](../../../benchmarks/tool-coverage/compiled-languages.md).
