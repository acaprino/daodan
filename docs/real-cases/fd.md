# fd (`fd`)

Written by `python tests/references/case_pages.py` from the references in `examples/fd/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/sharkdp/fd |
| commit | c74413f5015d0f99006592321321e96521e5168b |
| licence | MIT OR Apache-2.0 |
| why | Rust command-line file finder with parallel traversal, Git-style ignore rules, smart-case regex and other match modes, streamed output, and optional per-result or batched command execution. CI exercises a target matrix with Cargo or cross. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 11 |
| flows | 3 |
| flow steps | 11 |
| modules | 1 |
| entry points | 4 |
| routes joined to callers | 0 |
| external calls | 0 |
| stores | 2 |
| declared commands | 10 |
| proposed commands | 1 |
| environment variables | 3 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | members | proof | family | role | mode | registry | evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| fd | applicazione |  |  | File-search binary fd from the fd-find Cargo package. | Cargo.toml, Cargo.lock, src | `[{"at": "Cargo.toml:30", "has": "name = \"fd\""}]` |  |  |  |  |  |
| Command and matching | funzionalità |  | fd | Parses options, resolves starting paths, and builds the smart-case pattern matcher. | src/main.rs, src/cli.rs, src/patterns.rs | `[{"at": "src/main.rs:84", "has": "Opts::parse()"}]` |  |  |  |  |  |
| Parallel traversal | funzionalità |  | fd | Walks directories concurrently and filters entries using ignore rules and search configuration. | src/walk.rs, src/filter | `[{"at": "src/walk.rs:400", "has": "build_parallel()"}]` |  |  |  |  |  |
| Result formatter | funzionalità |  | fd | Streams paths with optional custom format, colors, hyperlinks, and NUL separators. | src/output.rs, src/fmt | `[{"at": "src/output.rs:17", "has": "fn print_entry"}]` |  |  |  |  |  |
| Command runner | funzionalità |  | fd | Applies user-selected commands to individual results or groups, with output and exit-code handling. | src/exec | `[{"at": "src/exec/command.rs:76", "has": "cmd.spawn()"}]` |  |  |  |  |  |
| Build and test automation | altro |  | fd | Cargo CI checks the minimum Rust version and builds and tests the cross-platform release targets. | .github/workflows/CICD.yml, Makefile, tests | `[{"at": ".github/workflows/CICD.yml:184", "has": "build --locked --release"}]` |  |  |  |  |  |
| Terminal user | attore | external |  | Supplies a pattern and optional paths and consumes the results. |  | `[{"at": "README.md:102", "has": "fd -e md"}]` |  |  |  |  |  |
| Local filesystem | filesystem | external |  | Searchable paths and directory metadata, Git ignore files, local .fdignore, and the optional per-user fd ignore file. |  | `[{"at": "src/walk.rs:350", "has": "WalkBuilder::new(first_path)"}]` |  |  |  |  |  |
| Terminal or pipe | dispositivo | external |  | Receives paths or command output on standard output. |  | `[{"at": "src/output.rs:41", "has": "writeln!(stdout)"}]` |  |  |  |  |  |
| User-selected child command | servizio o API | external |  | Executable chosen by the user for command execution mode. |  | `[{"at": "src/exec/command.rs:72", "has": "let output = if enable_output_buffering"}]` | provider | user-selected command execution | local subprocess |  |  |
| Github Actions | servizio o API | external |  | Runs Cargo build and test jobs for declared CI triggers. |  | `[{"at": ".github/workflows/CICD.yml:1", "has": "name: CICD"}]` | provider | continuous integration | repository events | github.actions | .github/workflows/CICD.yml:1 |

## 4. Flows

### Search for matching paths

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Terminal user, Command and matching, Parallel traversal, Local filesystem, Result formatter, Terminal or pipe |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Terminal user | Supplies a pattern or filters to fd. |

**Effects**

| node | what |
| --- | --- |
| Terminal or pipe | Receives the matching paths. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal user | Command and matching | Command arguments | attiva | src/main.rs:84 | Opts::parse() |
| 2 | Command and matching | Parallel traversal | Paths, matcher, and configuration | chiama | src/main.rs:118 | walk::scan(&search_paths, matcher, config) |
| 3 | Local filesystem | Parallel traversal | Directory entries and ignore rules | legge | src/walk.rs:350 | WalkBuilder::new(first_path) |
| 4 | Parallel traversal | Result formatter | Matching directory entry | chiama | src/walk.rs:251 | output::print_entry |
| 5 | Result formatter | Terminal or pipe | Formatted output with record separator | scrive | src/output.rs:41 | writeln!(stdout) |

### Run a command for search results

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Terminal user, Command and matching, Parallel traversal, Command runner, User-selected child command |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Terminal user | Supplies search options together with a command to run on matching paths. |

**Effects**

| node | what |
| --- | --- |
| User-selected child command | Runs with the matched paths according to the selected command mode. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal user | Command and matching | Search and optional exec flags | attiva | src/cli.rs:36 | args(&["exec", "exec_batch", "list_details"]) |
| 2 | Command and matching | Parallel traversal | Search configuration including command mode | chiama | src/main.rs:118 | walk::scan(&search_paths, matcher, config) |
| 3 | Parallel traversal | Command runner | Matches forwarded to command job | chiama | src/walk.rs:423 | exec::job |
| 4 | Command runner | User-selected child command | Command execution with substituted result paths | attiva | src/exec/command.rs:76 | cmd.spawn() |

### Build and test target binaries

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Build and test automation, fd |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | Starts the declared build and test matrix for a repository event. |

**Effects**

| node | what |
| --- | --- |
| fd | Gets a target build and test result. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Build and test automation | Build matrix target | attiva | .github/workflows/CICD.yml:184 | build --locked --release |
| 2 | Build and test automation | fd | Target-specific test execution | attiva | .github/workflows/CICD.yml:220 | test --locked --target |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | no |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| name | path | manifest |
| --- | --- | --- |
| fd-find | . | Cargo.toml |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| fd-find | module | cli |  | yes | . | cargo | Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "1.90.0", "declared_in": "Cargo.toml:21"}]` | rust, cargo, clap, ignore, crossbeam-channel, regex, globset | fd, a simple, fast and user-friendly command-line alternative to find that searches the file system in parallel with ignore rules and regex or glob patterns. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry |
| --- | --- | --- | --- |
| Github Actions | servizio o API | .github/workflows/CICD.yml:1 | github.actions |

## 9. Entry points

### cli

| name | module | symbol | at |
| --- | --- | --- | --- |
| fd | fd-find | src/main.rs::main | src/main.rs:68 |

### test

| module | symbol | at |
| --- | --- | --- |
| fd-find | tests/tests.rs::test_simple | tests/tests.rs:64 |

### ci

| module | what | at |
| --- | --- | --- |
| fd-find | Minimum supported Rust version test. | .github/workflows/CICD.yml:84 |
| fd-find | Cargo or cross matrix release build. | .github/workflows/CICD.yml:184 |

## 10. Routes and their callers

None.

## 11. Calls to external services

None.

## 12. Stores

| store | kind | reads | writes |
| --- | --- | --- | --- |
| local search paths | filesystem | src/walk.rs:350 |  |
| ignore files | filesystem | src/walk.rs:356, src/walk.rs:367, src/walk.rs:374 |  |

## 13. Configuration

| what | at |
| --- | --- |
| Custom debugging profile inherits dev and enables debuginfo. | Cargo.toml:86 |
| NO_COLOR suppresses automatic colored output. | src/main.rs:279 |
| LS_COLORS overrides the default file color palette. | src/main.rs:285 |
| Global fd ignore file under the user configuration base. | src/walk.rs:372 |

## 14. Commands the project declares

| kind | unit | root | argv | source | grade | declared_in | has | what | in_daodan | from_docs | needs | note | env | runner | configured_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | fd-find | . | cargo, install, --path, . | project | dichiarato | README.md:763 | cargo install --path . | Builds and installs the pinned local fd binary in Cargo's bin directory. | not measured | yes | `{"tools": [{"name": "Rust and Cargo 1.90.0 or newer", "at": "Cargo.toml:21"}]}` |  |  |  |  |
| prepares | fd-find | . | make, install | project | dichiarato | Makefile:56 | install: $(EXE) completions | Installs the compiled binary, manual page, and completions into the configured installation directories. | not measured |  | `{"tools": [{"name": "Make, Cargo, and Unix install utility", "at": "Makefile:56"}]}` | The default prefix is /usr/local, which may need elevated write access. The Makefile accepts a different prefix or a staging DESTDIR. |  |  |  |
| builds | fd-find | . | cargo, build | project | dichiarato | README.md:757 | cargo build | Builds the local development binary. | not measured | yes |  |  |  |  |  |
| builds | fd-find | . | cargo, build, --release, --no-default-features | project | dichiarato | README.md:466 | cargo build --release --no-default-features | Builds the release binary without optional default features. | not measured | yes |  |  |  |  |  |
| builds | fd-find | . | make | project | dichiarato | Makefile:15 | $(EXE): Cargo.toml | Builds the default release binary through Cargo with the lockfile enforced. | not measured |  |  |  |  |  |  |
| builds | fd-find | . | bash, -c, $BUILD_CMD build --locked --release --target="${target}" | ci | dichiarato | .github/workflows/CICD.yml:184 | build --locked --release | Builds the release binary for the matrix target with Cargo or cross. | not measured |  | `{"tools": [{"name": "Stable Rust with the selected target", "at": ".github/workflows/CICD.yml:152"}, {"name": "cross (matrix entries marked use-cross)", "at": ".github/workflows/CICD.yml:158"}, {"name": "Target linker when required by the matrix", "at": ".github/workflows/CICD.yml:144"}]}` | GitHub Actions expands the values from the target matrix before running Bash. | `{"BUILD_CMD": "${{ matrix.job.use-cross && 'cross' \|\| 'cargo' }}", "target": "${{ matrix.job.target }}"}` |  |  |
| tests | fd-find | . | cargo, test | project | dichiarato | README.md:760 | cargo test | Runs Rust unit tests and the binary integration suite. | not measured | yes |  |  |  | cargo test |  |
| tests | fd-find | . | cargo, test, --locked, --all-features | ci | dichiarato | .github/workflows/CICD.yml:84 | cargo test --locked | Runs the feature-enabled test suite using the minimum supported Rust toolchain. | not measured |  |  |  |  | cargo test |  |
| tests | fd-find | . | bash, -c, $BUILD_CMD test --locked --target="${target}" "${cargo_test_options}" | ci | dichiarato | .github/workflows/CICD.yml:220 | test --locked --target | Tests binaries for CI targets where the workflow enables testing. Some targets run binary unit tests only. | not measured |  | `{"tools": [{"name": "Stable Rust with the selected target", "at": ".github/workflows/CICD.yml:152"}, {"name": "cross (matrix entries marked use-cross)", "at": ".github/workflows/CICD.yml:158"}, {"name": "Target linker when required by the matrix", "at": ".github/workflows/CICD.yml:144"}]}` | GitHub Actions expands the values from the target matrix before running Bash. The workflow selects narrower test options for some ARM targets. | `{"BUILD_CMD": "${{ matrix.job.use-cross && 'cross' \|\| 'cargo' }}", "target": "${{ matrix.job.target }}", "cargo_test_options": "${{ steps.test-options.outputs.CARGO_TEST_OPTIONS}}"}` | cargo test | .github/workflows/CICD.yml:204 |
| starts | fd-find | . | cargo, run | convention | dichiarato | Cargo.toml:30 | name = "fd" | Runs the fd binary from source. | not measured |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | root | argv | source | grade | what | why | rests_on | before | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | fd-find | . | rust-gdb, target/debugging/fd | proposal | proposto | Opens the debug-profile binary in GDB on a supported host. | The repository provides a custom debugging profile and the standard Rust launcher can use its local binary. | Cargo.toml:86, README.md:757 | `[{"root": ".", "argv": ["cargo", "build", "--profile", "debugging"]}]` | not measured |

## 16. Environment variables and credentials

| name | what | secret | required | read_in | default_in | units |
| --- | --- | --- | --- | --- | --- | --- |
| NO_COLOR | Disables automatic color selection when non-empty. | no | no | src/main.rs:279 |  | fd-find |
| LS_COLORS | Overrides default path colors when color output is active. | no | no | src/main.rs:285 | src/main.rs:63 | fd-find |
| TERM | Contributes to automatic ANSI color support detection on Windows. | no | no | src/main.rs:269 |  | fd-find |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| OS and toolchain matrix behavior was not run. | The case is a static reference to the checked-in source and pipeline. |

### Of the graph

| what | why |
| --- | --- |
| Runtime search paths and child executables are chosen at invocation time. | No server routes or fixed remote application dependencies are declared. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| fd-find | File search has no login step. | The CLI works on local files and standard streams. | no_login |
| fd-find | The project also generates shell completions, lints, and publishes artifacts. | The Makefile completions target and CI release packaging operate after compiling the binary. | other_kind |
