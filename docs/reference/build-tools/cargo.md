# Cargo (Rust)

Cargo is Rust's official build tool and package manager (`Cargo.toml`, `Cargo.lock`). It belongs to no family page:
this card is complete by itself ([index of the cards](README.md)).

The problems met with it, the rule that holds today and the tests to run when it changes are in the
[tool playbook](../tool-playbook.md#rust-go-net-and-zig).

## At a glance

| Field | Value |
| --- | --- |
| Support level | 5/5 ([scale](README.md#support-scale)) |
| Capabilities | Read on host: yes. Model: yes. Command nodes: partial (no `command_files`; the model states `starts`, `builds` and `tests`). Restore: yes. Index: yes. Run and test: yes |
| Official site | [doc.rust-lang.org/cargo](https://doc.rust-lang.org/cargo/) |
| Bundled tools | Rust and Cargo `1.99.1` (`VERSION` in `daodan/core/preparation/rust.py`; the same in `daodan/core/premap/cargo.py`), rust-analyzer `2026-11-09` (`RUST_ANALYZER_RELEASE` in `daodan/core/engine_tools.py`), Valgrind `3.22.0`, elfutils `0.194` and `libc6-dbg` `2.39-0ubuntu8.9` (`VALGRIND_VERSION`, `ELFUTILS_VERSION` and `LOADER_VERSION` in `daodan/core/dynamic/callgrind.py`) |
| Trigger files | `Cargo.toml` (model, restore), `Cargo.lock` (locked restore), `rust-toolchain`, `rust-toolchain.toml` (toolchain), `*.service` (the subcommand of a second start) |
| Gate | `"cargo": ["cargo"]` in `daodan/data/build-tools.json`: the model source runs when [step 3](../../architecture/steps/03-recognize-stack.md) names `cargo` |

## In the pipeline

Every command of Cargo runs in Daodan's container
([Run project code only in Daodan's container](../../adr/2026-12-11-run-project-code-only-in-daodans-container.md)).

| Step | Where it runs | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| [3 `recognize_stack`](../../architecture/steps/03-recognize-stack.md) | Host | Reads the releases of `Cargo.lock` and the registry, the repository or the folder of each one. The file does not say who needs them | [`lockfiles`](../../architecture/steps/03-recognize-stack.md#lockfiles) |
| [4 `find_modules`](../../architecture/steps/04-find-modules.md) | Host (literal version constraints via `tomllib`), then container (`cargo metadata`) | The workspace members with their targets, edition, features and build script, the path dependencies, the resolved package graph and its registries. No build script runs | `units` (`cargo-crate`), `workspace`, `toolchains`, `package_graphs` (ecosystem `crates`), a `starts` entry for each `bin` target, a second one with the subcommand its systemd service gives, and one `builds` entry for each member that has a `bin`; one `tests` entry per workspace. The CI's `cargo nextest run` suites and the profiles of `.config/nextest.toml` come from the readers `mercury-ci` and `nextest` |
| [5 `link_calls`](../../architecture/steps/05-link-calls.md) | Container (analyzer `scip-rust`, `NEEDS_CONTAINER = True`) | In each workspace root and each crate outside one: `cargo check` through rust-analyzer's compiler wrapper, which builds only build scripts and procedural macros, then `rust-analyzer scip` | One SCIP index per root, with a `.cfg.json` beside it that says whether the build scripts ran and the cfgs they set |
| [7 `run_and_observe`](../../architecture/steps/07-run-and-observe.md) | Container (observer `dynamic-callgrind-rust`; `dynamic/runner.py` for builds and starts) | `cargo test` with each test executable under Valgrind's Callgrind, also for a [suite of cargo-nextest](#a-suite-of-cargo-nextest); `cargo build` and `cargo run --bin <name> [-- <word>]` for a start | Observed call sites; the start of a binary |

The restore is `cargo fetch`, in the preparation of each run
([Restore dependencies in the preparation](../../adr/2026-11-28-restore-dependencies-in-the-preparation-and-run-from-what-it-restored.md)).
The execution runs with `CARGO_NET_OFFLINE=true`. For a Tauri desktop app the restored crate is its `src-tauri` folder
(`crates_root`).

Without a declaration mise installs the current stable Rust release. A `rust-toolchain` or `rust-toolchain.toml` that names a whole or partial version or a channel (`stable`, `beta`,
`nightly`, `nightly-2026-08-13`) is installed by mise
(the nearest file covering the root, `toolchain_at`)
([Resolve project toolchains in Kiri and use the latest stable release by default](../../adr/2026-12-23-resolve-project-toolchains-and-use-the-latest-stable-by-default.md)).
The [`rust-version` field](https://doc.rust-lang.org/cargo/reference/rust-version.html) in `Cargo.toml`
records the minimum supported Rust version. It stays in the inventory and does not select a toolchain.

**Example.** One crate in the shop supports Rust 1.77.2 and another requires 1.85. With only these
minimums, Daodan asks mise for the latest stable Rust. With an explicit `rust-toolchain.toml` pin of
1.85.1, Daodan asks for 1.85.1, and the module shows 1.85.1 in place of the minimum.

Cargo gives the folder of each path dependency, and the link between the two crates
[keeps it](../../adr/2026-12-21-keep-the-resolved-directory-on-local-dependencies.md): two workspaces of one repository
can hold crates of the same name.

A crate of the workspace can share its name with a published crate of the same `Cargo.lock`. Cargo tells the two apart by
their source, and the published one is in the inventory. The
[dependency check](../../architecture/services/security.md#packages-from-another-source) compares it with the advisories.
A name that the lockfile holds from a folder alone, as with `[patch]`, is not compared.

**Example.** The shop's workspace has an example crate called `tracing`, and its `Cargo.lock` also holds `tracing` 0.1.44
from crates.io. Daodan compares 0.1.44 with the advisories. The example crate is the shop's own code and is not compared.

[`[replace]`](https://doc.rust-lang.org/cargo/reference/overriding-dependencies.html#the-replace-section) builds another
crate in the place of a published one. `Cargo.lock` keeps the row of the published one, with a `replace` field, and Daodan
leaves that row out, because Cargo does not build it. Where a Git repository takes the place, the release stays with the
origin of that repository.

**Example.** The shop replaces `widget` 1.5.0 with its own `vendor/widget`. The advisories of the published 1.5.0 do not
appear, because the shop does not compile it.

Without a `Cargo.lock` only the members' requests say where a crate comes from. A folder that one member names says nothing
of what another member asks of crates.io.

**Example.** `tool` takes `widget` from a folder of the workspace, and `app` asks crates.io for `widget = "1.9"`. Daodan
keeps the request of `app` among those to check.

A request that `[patch]` or `[replace]` sends to a folder keeps the registry as its source. Only Cargo's resolved graph says
which crate is built there. Daodan links the member to that folder, and the request is no longer one to check. A published
release of the same crate that another package takes is still compared with the advisories.

**Example.** `[patch.crates-io]` sends the shop's `widget = "1.5"` to `vendor/widget`, and `other` takes `widget` 0.9.9 from
crates.io. The map links the app to `vendor/widget`, and only 0.9.9 is compared.

**Open:** without that graph, in a fast scan or in a project without a `Cargo.lock`, the link to the folder is unknown. The
request then stays one to check, unless the lock holds that crate from a folder alone.

## Commands Daodan runs

Step 4, once for each workspace, with `CARGO_TERM_COLOR=never RUSTUP_TOOLCHAIN=1.99.1 RUSTUP_AUTO_INSTALL=0`:

```sh
cargo metadata --format-version 1 --locked     # preparation: reaches the registries, never rewrites Cargo.lock
cargo metadata --format-version 1 --no-deps    # execution: no resolution
```

Each folder that holds a `Cargo.toml` first asks Cargo for its workspace (`cargo locate-project --workspace
--message-format plain`, in `cargo.GUARD`). The workspace's root runs `cargo metadata`, which describes the whole
workspace; each other member prints the root's folder and has the root's answer, with its gaps. Each folder is a
command of its own: one shell loop over the folders would merge their output and errors into one stream that Daodan
would have to split by hand. The `--locked` answer is kept; where it fails the `--no-deps` one is.

Restore, in the preparation:

```sh
if [ -f Cargo.lock ]; then cargo fetch --locked; else cargo fetch; fi
```

Step 5, in the execution, with `CARGO_NET_OFFLINE=true CARGO_TERM_COLOR=never
CARGO_TARGET_DIR=/tmp/daodan-rust-target`; each command stops after 3600 seconds (`timeout -k 30`):

```sh
env RUSTC_WRAPPER=/daodan/state/in/rust-analyzer RA_RUSTC_WRAPPER=1 \
  cargo check --quiet --workspace --message-format=json --all-features --keep-going --all-targets
/daodan/state/in/rust-analyzer scip . --output $OUT/index-<n>.scip --config-path $OUT/config.json
```

`config.json` is `{"cargo": {"features": "all"}}`. A toolchain that rejects `--keep-going` runs the check again
without it.

Step 7, in the execution, with `CARGO_NET_OFFLINE=true CARGO_PROFILE_DEV_DEBUG=line-tables-only
CARGO_PROFILE_TEST_DEBUG=line-tables-only` and
`CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_RUNNER="/usr/bin/env -u ... callgrind_run.py libtest ... valgrind -q
--tool=callgrind ..."`; each root stops after 3600 seconds:

```sh
cargo test --workspace --no-fail-fast    # or the command a `tests` entry of the pre-map declares
cargo build                              # the build of a start
cargo run --bin <name> [-- <word>]       # the start
```

**Example.** `shopd` is a binary of the workspace, and the project's `packaging/shopd.service` holds
`ExecStart=/usr/bin/shopd serve --config /etc/shopd.toml`. Daodan runs `cargo run --bin shopd -- serve`, and the App
also offers `cargo run --bin shopd`. The option stays out: that file exists only where the shop is installed. With a
second service that runs `shopd worker`, only the start without a word is left.

Cargo knows no program's arguments. The `<word>` is the subcommand that the project's systemd services agree on
([decision](../../adr/2026-12-24-start-a-cargo-binary-with-the-subcommand-its-systemd-service-gives.md)).

### A suite of cargo-nextest

A project can run its tests in the CI with [`cargo nextest run`](https://nexte.st/docs/running/). The pre-map keeps that
command as the suite, with its profile (`nextest_profile`) and the file that holds it (`nextest_config`). The container
has no nextest, so step 7 runs the `cargo test` command of the same test programs, with the packages, the steps and the
variables of the suite's own job ([decision](../../adr/2026-12-27-observe-nextest-suites-with-cargo-test-under-callgrind.md)).

| In the project's command | In the command step 7 runs |
| --- | --- |
| `-p`, `--exclude`, `--workspace`, `--manifest-path`, features, `--lib`, `--test` and the other targets, `--release`, `--locked` | the same words |
| no target | `--tests`: nextest runs no documentation example |
| `--cargo-profile <name>`, `--build-jobs <n>` | `--profile <name>`, `--jobs <n>` |
| the names of tests, `--run-ignored`, the words after `--` | the words after `--` |
| one test at a time: `--test-threads 1`, `-j 1`, `--no-capture`, `NEXTEST_TEST_THREADS`, the profile's `test-threads` | `env RUST_TEST_THREADS=1` before the command: libtest reads it, and a benchmark with a harness of its own does not refuse it |
| `-P` and `--profile`, retries, timeouts, another number of threads, reports | left out: they are nextest's |
| `-E`, `--partition`, `+<toolchain>`, the profile's `default-filter`, `run-extra-args` and `scripts`, the settings of a profile that the shell or an unresolved CI job chooses | left out, with the gap `test_selection_widened` |
| `--archive-file` and the other builds made elsewhere, an unknown option, a word the shell computes that `cargo test` would take, `cross-env` or `env -u` before `cargo` | the suite does not run, with the gap `runner_not_observed` |

**Example.** The shop's CI runs `cargo nextest run --profile ci -p inventory`. The App shows that command, and Daodan
runs `cargo test -p inventory --tests --no-fail-fast`. `ci` stays out: Cargo would look for that profile in
`Cargo.toml`.

**Example.** The shop's `ci` profile has `test-threads = 1`, as its tests write the same database. Daodan runs
`env RUST_TEST_THREADS=1 cargo test --tests --no-fail-fast`, so no test finds the rows of another.

**Example.** The shop holds `.config/nextest.toml`, and its CI runs `cargo test`. The profiles are facts of the pre-map,
and the suite is `cargo test` alone.

A suite runs in the folder where the CI runs it, `cargo test` too. When its manifest is in another folder, it runs beside
the convention of its package.

**Example.** The shop's CI runs `cargo nextest run --manifest-path src-tauri/Cargo.toml` from the root. Daodan fetches the
crates in `src-tauri`, runs `cargo test` there as for any package, and runs the suite from the root with the packages
of its job. A suite in a folder that the project does not hold, or that no package of the pre-map holds, gives the gap
`not_planned`.

## Programs with a window

A binary starts on the `desktop` surface when its entry file names a crate whose own dependencies lead to `winit` or
`gtk4-sys` ([decision](../../adr/2026-12-27-read-the-window-of-a-start-from-its-build-tool-and-its-desktop-entry.md)).
Cargo's resolved graph gives the crates. The surface is inferred: a `ui.json` of the project can state another.

- A dependency for one platform, a test or a build says nothing. Nor does code under `cfg`.
- The package's own library counts too, when the package has such a crate.
- Without a `Cargo.lock` only a direct dependency on `winit` counts, because the toolkits' own dependencies are unknown.
- Tauri's programs do not count here. Tauri's own command starts them.
- The preparation installs the X11, keyboard and software rendering libraries that `winit` opens while it runs
  (`DESKTOP` in `daodan/core/preparation/display.py`). The linker cannot name them.
- It also installs, before the build, the development packages of the libraries that the crates of the program declare for
  [system-deps](https://docs.rs/system-deps) (`[package.metadata.system-deps]`), as those of GTK do. `cargo metadata` has
  the tables, and Ubuntu's index gives the package of each name (`_system_packages` in `daodan/core/premap/cargo.py`).
  The workspace's tests get them too, because `cargo test --workspace` builds the program. So does a program whose window
  only a menu entry of the project declares. A crate used on another platform alone counts as the others do.
- A crate that asks pkg-config by itself, such as `alsa-sys`, declares nothing. Before the build Daodan has Cargo run the
  build scripts of the program's crates, with a `cargo check` whose compiler answers at once for the crates that no script
  or procedural macro needs. The libraries they link and the modules they ask for in vain give the other packages. A
  script stops at the first module it lacks, so Daodan asks again after each installation
  ([decision](../../adr/2026-12-27-ask-go-and-cargo-which-system-libraries-a-program-with-a-window-is-compiled-with.md)).
  The tests of step 7 do not get these packages: their gap `system_package_unavailable` names each.
- A library that a crate names only in its source (`#[link(name = "xdo")]`) is not read. The build's error names it.

**Example.** The shop's package has two binaries, `till` and `stock-sync`. `till` begins with `use iced::widget::button`,
and iced's own crates depend on `winit`: Daodan waits for its window. `stock-sync` names no such crate, so Daodan waits
for its port, as before.

**Example.** The shop's `labels` is a Rust program with GTK 4. Its dependency `gdk4-sys` declares the library `gtk4`, so
Daodan installs `libgtk-4-dev` before it builds the program. The inventory shows that package, declared by
`labels/Cargo.toml`.

**Example.** `till` plays a sound when a sale ends, with the crate `alsa-sys`. Its build script asks pkg-config for
`alsa` and stops, because the image has no `alsa.pc`. Daodan installs `libasound2-dev`, asks again and builds the till.

## CPU and memory in the container

- **What Cargo counts.** Daodan passes Cargo no job count and no memory setting. Every run has the CPUs of its shape.
  The step-4 container has them as its limit (`--cpus`). The scripts of the analyzer, of the observer and of the builds
  and starts of `dynamic/runner.py` are pinned to them with `taskset` and receive their number as `DAODAN_CPUS`, so
  Cargo and rustc count those alone. `RUST_TEST_THREADS` gets the same number, unless a smaller one is set.
- **Which parameter receives `container.shape`.** None of Cargo's own. `container.shape` gives a memory to each run over
  the least its module states: 2 GB at step 4 (`container_runner.py`), 8 GB for the analyzer (`MEMORY` in
  `indexers/rust.py`), 6 GB for the observer (`MEMORY` in `dynamic/rust.py`). Every run takes its CPUs as well as its
  memory ([Size project containers like a CI
  runner](../../adr/2026-12-10-size-project-containers-like-a-ci-runner-from-free-memory.md)). Cargo has no entry in
  `VERSION_RULES` ([Version rules: how they are
  maintained](../../upstream-gaps.md#version-rules-how-they-are-maintained)).
- **How a process killed for memory reaches the person.**
  - Step 4: the killed command is a `model_failed` gap with the end of its error output, and a second one on its
    folder whose cause names the memory limit of its run in GB.
  - Step 5: the analyzer does not start with less than 8 GB free, and says the free and the needed memory. A check
    that ends with an exit code and no message, or is cut at its time limit, is a `build_scripts_not_run` gap with the
    cause, and the index is still made. A root whose rust-analyzer did not end with code 0 is a failed run, and the
    other roots stay ([what a cut run leaves](../../architecture/steps/05-link-calls.md#what-a-cut-or-failed-run-leaves)). An analyzer that runs out of memory stops the heavier ones after it
    ([Run analyzers lightest first](../../adr/2026-12-11-run-analyzers-lightest-first-and-stop-heavier-ones-after-an-out-of-memory.md)).
  - Step 7, tests: an exit code 137 before the time limit is the `tests_killed` gap, which states the container's
    memory limit in GB and that a killed process writes no trace.
  - Step 7, builds and starts: the kernel's kill count of the container rises during the step, and the gap is
    `memory_limit_reached`, with the limit and the remedy (give the project's containers more memory, or free some).

## Progress

[`total`](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool) for the packages, returned in steps 5
and 7, and `events` for the tests.

**Example.** The shop's `inventory` needs 150 packages. While `cargo test` compiles them the page says «39 di 150
pacchetti, 26%», and then «12 test finora». Before its start Daodan runs `cargo build` and then the tests, which compile
only what they add: the page says «3 pacchetti finora», with no percentage.

- **The total** is the number of packages of [`cargo tree`](https://doc.rust-lang.org/cargo/commands/cargo-tree.html) with
  the selection of the command, each once, from the lockfile the restore left (`--frozen`). The manual calls it "pretty
  close" to what a build or a test compiles: it also has what a package needs for a build script it does not have, which
  Cargo never compiles. So a count can end a little below its total.
- **The check of step 5.** [`--message-format=json`](https://doc.rust-lang.org/cargo/reference/external-tools.html) has a
  `compiler-artifact` message for each unit, as it ends or is found compiled. A package counts with the first one that is
  not of its build script.
- **The builds and the tests of step 7** write
  [a line as each package begins](https://doc.rust-lang.org/book/ch11-01-writing-tests.html), `Compiling <name> v<version>`,
  and none as it ends. So a package counts when the next one begins. Cargo compiles several at once: a few of those
  counted are still under way. The count stands still for the last one, often the project's own: 19 seconds of the 35 of
  a release build of tokei.
  The total is there for `cargo build` and `cargo test`, also with `--release`, for `cargo test --workspace` and for the
  observer's command, only where the target folder that `cargo metadata` names does not exist yet. After that Cargo
  compiles again only what changed, and nothing says how many packages those are.
- **The tests of step 7.** The test program prints [one line per test](https://doc.rust-lang.org/rustc/tests/index.html),
  `test <name> ... ok`, `FAILED` or `ignored`. The observer and the checks before a start count them. There is no total:
  only the test programs know it, and asking them (`-- --list`) would run twice one that has a harness of its own.

Other forms are not used:

- In step 7 `--message-format=json` would change what the command prints. `RUSTC_WRAPPER` would take the place of the
  wrapper that a project sets in its Cargo configuration, and the tests would inherit it.
- [`term.progress`](https://doc.rust-lang.org/cargo/reference/config.html) with `term-integration`, `when=always` and a
  `width` (Cargo 1.87) writes a percentage of the units to the error output, without a terminal too. The manual does not
  describe the bytes: it would be `undocumented`.
- The JSON output of the test programs needs `-Z unstable-options`, which a stable toolchain refuses.

`cargo fetch` says nothing to a program for the crates of a registry.

## Code

- The dependency tables as written (version spelling, table as `group`, `target`, `alias`, `inherited` and line) come
  from the stack step: Stack Analyzer declares them (`premap.stack_packages`). Daodan reads no Cargo.toml for
  packages. Crates, workspace members and local path edges wait for Cargo. A missing model leaves a gap for the
  manifest; a crate without a usable `Cargo.lock` keeps the `--no-deps` model with the cause and remedy.
- [`daodan/core/premap/cargo.py`](../../../daodan/core/premap/cargo.py): the model source.
- [`daodan/core/premap/nextest.py`](../../../daodan/core/premap/nextest.py): the profiles of cargo-nextest;
  [`daodan/core/test_runners.py`](../../../daodan/core/test_runners.py): its command line and the `cargo test` command in
  its place.
- [`daodan/core/preparation/rust.py`](../../../daodan/core/preparation/rust.py): the pins with their SHA-256, the
  restore line, the toolchain lookup; [`daodan/core/container_runner.py`](../../../daodan/core/container_runner.py)
  (`TOOLS["cargo"]`).
- [`daodan/core/indexers/rust.py`](../../../daodan/core/indexers/rust.py): the analyzer.
- [`daodan/core/dynamic/rust.py`](../../../daodan/core/dynamic/rust.py),
  [`callgrind.py`](../../../daodan/core/dynamic/callgrind.py) and
  [`callgrind_run.py`](../../../daodan/core/dynamic/callgrind_run.py): the observer;
  [`dynamic/runner.py`](../../../daodan/core/dynamic/runner.py): builds and starts (family `cargo`).

## Limits and known gaps

- A missing or stale lockfile: `cargo metadata --locked` fails, the `--no-deps` answer is kept and the gap is
  `model_partial` (no package graph, registries unknown). Both failing is `model_failed`.
- A crate with a build script gets a `not_executed` gap at step 4: `cargo metadata` does not run it.
- Step 5: a build script that fails is `build_script_failed`, a procedural macro that does not build is
  `proc_macro_not_built`, a sysroot without the proc-macro server is `proc_macros_not_expanded`. rust-analyzer then
  reads the crate as with build scripts or procedural macros off.
- Step 7 does not observe a closure the standard library calls, or a closure made a function pointer. Nor does it
  observe what a doctest calls: rustdoc deletes its program before the traces are read, and the gap `recorder_messages`
  counts these programs. Of a test that runs `cargo` itself, the programs that this Cargo starts are not recorded. A
  root whose crates hold no test is `no_tests`; the other outcomes are `tests_not_started`, `tests_failed`,
  `tests_timeout` and `tests_killed`.
- A test that fails under Callgrind with an error that holds the words of a timeout runs once more, alone, at normal
  speed ([decision](../../adr/2026-12-26-run-a-test-that-timed-out-under-callgrind-once-at-normal-speed.md)). One that
  passes is `recorder_timeouts`. libtest has no status for a timeout: a test that reports one in words of its own is
  `tests_failed`. So is a doctest, and a test whose command asks for `--nocapture`: libtest then prints no error of its
  own for it. In edition 2024 rustdoc joins the doctests in one program that cannot run one alone. After a timeout it
  starts once more and runs them all. That counts as `not_run`, and the failure stays `tests_failed`.
- A suite of cargo-nextest runs without the retries, the timeouts, the overrides and the other settings of its profile
  that the [table](#a-suite-of-cargo-nextest) does not name. nextest runs each test in a process of its own, `cargo test`
  the tests of a program in one: a test that needs that isolation can fail here and pass in the CI. A `default-filter`
  for one platform (`[[profile.ci.overrides]]`) has no gap. A command such as `cargo llvm-cov nextest`, an alias of Cargo
  and a suite behind `make`, `timeout` or `xvfb-run` are not read. The suites of an
  invented shop and of Neovide have run in Kiri ([register](../../upstream-gaps.md#toolchains-and-build-tools)).
- Two jobs that run the same words in the same folder are one suite, the first job's. The packages and variables of the
  second, `NEXTEST_PROFILE` too, do not reach it.

  **Example.** The shop's `quick` and `full` jobs run `cargo nextest run`, and each sets its own `NEXTEST_PROFILE`. The App
  shows one suite, with the profile of `quick`.
- A `--cargo-profile` of the project, like the `--profile` of `cargo test`, keeps its own `debug` setting: without line
  tables Callgrind finds no call site.
- A binary that needs a subcommand which no systemd service of the project gives ends with its usage: the gap of the
  start is `app_not_started`, with what the program printed.
- A toolchain that is a range, or that no installer has, is `toolchain_unavailable`; a failed `cargo fetch` is
  `restore_failed`.
- A registry or git host outside the package registries opens only after the person approves it
  ([Open only package registries and toolchain hosts without asking](../../adr/2026-11-27-open-only-package-registries-and-toolchain-hosts-without-asking.md)).

## Tests

- [`tests/test_codebase_map_premap.py`](../../../tests/test_codebase_map_premap.py)
- [`tests/test_cargo_resolution.py`](../../../tests/test_cargo_resolution.py)
- [`benchmarks/mercury-kiri/native/test_go_cargo.py`](../../../benchmarks/mercury-kiri/native/test_go_cargo.py): each
  `Cargo.lock` of 10 public projects beside `cargo metadata --locked` in Kiri, by hand
  ([Real proofs](../../development.md#real-proofs))
- [`tests/test_preparation_native_libraries.py`](../../../tests/test_preparation_native_libraries.py): the libraries of a
  program with a window
- [`tests/test_codebase_map_indexers_rust.py`](../../../tests/test_codebase_map_indexers_rust.py)
- [`tests/test_codebase_map_dynamic_rust.py`](../../../tests/test_codebase_map_dynamic_rust.py)
- [`tests/test_cargo_nextest.py`](../../../tests/test_cargo_nextest.py): the suites and profiles of cargo-nextest, and
  two real ones in Kiri by hand ([Real proofs](../../development.md#real-proofs))
- [`tests/test_callgrind_run.py`](../../../tests/test_callgrind_run.py): the second run at normal speed
- [`tests/test_tool_progress.py`](../../../tests/test_tool_progress.py), with a Cargo on the `PATH`
- [`tests/test_real_compiled_build_tools.py`](../../../tests/test_real_compiled_build_tools.py), with the real tools.

Measures on real projects: [`benchmarks/tool-coverage/`](../../../benchmarks/tool-coverage/compiled-languages.md).
