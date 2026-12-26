# Tool coverage benchmarks

These benchmarks measure what Daodan does with the build tools of a project: which tools have an adapter, whether
the tool itself gives the commands of a module, and whether builds, starts, tests and recorded calls work on public
projects in Daodan's container. Each question has its own page with the same parts: question, component, method,
decision rule, result, limits. The per-tool reference is in
[`docs/reference/build-tools/`](../../docs/reference/build-tools/README.md).

## Shared corpus and reproduction

- **Projects:** public repositories, each pinned to a commit by the test that uses it, and a few fixtures under
  `tests/fixtures/`.
- **Where it runs:** on Modal. The cases that run a tool of the project use Daodan's engine through
  `tests/modal_engine_pytest.py --smoke <NAME>`; the cases that only recognise the stack use `tests/modal_pytest.py`.
  Nothing of an analysed project runs on the host
  ([ADR](../../docs/adr/2026-12-11-run-project-code-only-in-daodans-container.md)).
- **Results:** `--report <file>` writes a file in [`results/`](results/) with, for each case, the repository, the
  commit, the folder, the command, the exit code and the evidence. Most results files record neither the date nor
  the Modal run: the run id is written on the page, and a date only where a file or a log carries one.
- **Replay of everything:** [replay-and-scope.md](replay-and-scope.md).
- **Inventory:** [`catalog.py`](catalog.py) writes [`results/catalog.json`](results/catalog.json).

## Questions

| Question | Page | Component | Decision rule | Current result |
| --- | --- | --- | --- | --- |
| Which technologies need a version review, and which cases have proof? | [version-support.md](version-support.md) | Registry, build tool mappings, registered integrations and [`version-cases.json`](version-cases.json) | Every ID and integration has one destination. A case counts as measured only with a retained run on its versions | 1,208 of 2,712 IDs to review, 1,504 left out with a reason. Seven technologies have cases |
| Which registry technologies have an adapter, and at which step? | [tool-inventory.md](tool-inventory.md) | `daodan/data/build-tools.json`, the registered sources of each step | An id counts as covered at a step when a registered source names it or its manifest | 2,677 ids, 177 tools, 197 registered sources, 21 pre-map sources with command nodes |
| Does the build tool itself give the commands of a module? | [native-command-sources.md](native-command-sources.md) | `daodan/core/premap/` sources with `command_files` | Evidence from the tool or the owning manifest; verified only by a run | Holds for Clojure CLI, Nx, Turborepo (dry run), npm with Webpack, Ant, Compose, Zig |
| Does the recorder place Vitest calls in the sources? | [vitest-source-maps.md](vitest-source-maps.md) | `daodan/core/dynamic/javascript_record.js` | Declared commands exit with 0 and the expected call is placed | Ionic: 1,817 sites in 36 files; NestJS Config: 2,861 sites in 52 files |
| Can `bun test` be recorded without changing its outcome? | [bun-inspector.md](bun-inspector.md) | `daodan/core/dynamic/javascript_record_bun.sh`, `javascript_record_bun.cjs` | Same exit code, expected call placed | Elysia 39 sites, IDR Exchange Rates 47 sites, exit 0 |
| Does Zig list the steps of a `build.zig`? | [zig-build-steps.md](zig-build-steps.md) | `daodan/core/premap/zig.py` | `zig build --list-steps` exits with 0, shows the expected steps, leaves no `zig-out` | Holds on `libxev` and `ziglibs/ini` |
| Do task runners, Compose and BuildKit work on real projects? | [task-runners-and-containers.md](task-runners-and-containers.md) | `daodan/core/premap/make.py`, `task_commands.py`, `compose.py`, `dockerfile.py`; `daodan/core/dynamic/runner.py` | The tool's model names the command; the run ends with what the case checks | All rows pass; `tududi` falls back to the list of services |
| Do the compiled-language tools work on real projects? | [compiled-languages.md](compiled-languages.md) | `daodan/core/premap/` (`go`, `cargo`, `cmake`, `meson`, `autotools`, `bazel`, `vcpkg`); `daodan/core/dynamic/clang.py` | The same | All rows pass; call sites recorded: Meson 27, Autotools 498, Bazel 3,207 |
| Do the JVM and .NET tools work on real projects? | [jvm-and-dotnet.md](jvm-and-dotnet.md) | `daodan/core/premap/` (`ant`, `maven`, `gradle`, `sbt`, `clojure`, `dotnet`); `daodan/core/dynamic/jvm.py` | The same | All rows pass; call sites recorded: Ant 1,982, sbt 289 |
| Do the JavaScript and Python tools work on real projects? | [javascript-and-python.md](javascript-and-python.md) | `daodan/core/premap/` (`npm`, `tsc`, `nx`, `turbo`, `lerna`, `uv`, `poetry`, `tox`, and others); `daodan/core/dynamic/javascript.py`, `python.py` | The same | All rows pass; call sites recorded: tox 1,555, Nx 6, Turborepo 6, Lerna 5 |
| Can the whole measure be replayed, and what is outside it? | [replay-and-scope.md](replay-and-scope.md) | `tests/modal_engine_pytest.py`, `tests/modal_pytest.py` | Each case checks an executable, an artifact, a test result or a port | No committed whole replay; ten tool families have no case |
