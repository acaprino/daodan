# GitUI terminal app (`gitui`)

Written by `python tests/references/case_pages.py` from the references in `examples/gitui/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/gitui-org/gitui |
| commit | d7214eccb3cac52ce3f8d9ca18f218671821eeee |
| licence | MIT |
| why | Rust terminal Git interface with a Cargo workspace, Ratatui/Crossterm frontend, asynchronous Git status and index operations, a test-only path crate, native and cross-compiled builds, and Nextest on host and emulated targets. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 9 |
| flows | 3 |
| flow steps | 11 |
| modules | 7 |
| entry points | 2 |
| routes joined to callers | 0 |
| external calls | 0 |
| stores | 2 |
| declared commands | 27 |
| proposed commands | 1 |
| environment variables | 2 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | what | members | proof | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GitUI terminal app | applicazione |  | Initializes the TTY and renders tabs for Git state and actions. | src/main.rs, src/gitui.rs, src/app.rs, src/components | `[{"at": "src/main.rs:344", "has": "Terminal::new(backend)"}]` |  |  |  |  |
| Asynchronous Git operations | funzionalità |  | Reads repository status and applies Git index updates outside the UI presentation code. | asyncgit/src | `[{"at": "asyncgit/src/sync/status.rs:155", "has": "repo.statuses"}]` |  |  |  |  |
| Key bindings and themes | funzionalità |  | Loads custom key mappings and symbols with fallback configuration. | src/keys | `[{"at": "src/keys/key_config.rs:13", "has": "key_bindings.ron"}]` |  |  |  |  |
| Build and test automation | altro |  | Builds native and cross-compiled artifacts and runs workspace Nextest suites. | .github/workflows, Makefile, Cargo.toml, build.rs | `[{"at": ".github/workflows/ci.yml:66", "has": "make test"}]` |  |  |  |  |
| Repository user | attore | external | Starts GitUI in a terminal to see a local repository. |  | `[{"at": "src/main.rs:164", "has": "process_cmdline"}]` |  |  |  |  |
| Terminal device | dispositivo | external | Provides a terminal supporting raw mode and alternate-screen rendering. |  | `[{"at": "src/main.rs:239", "has": "enable_raw_mode"}]` |  |  |  |  |
| Local Git repository | filesystem | external | Holds the working tree, metadata and staging index. |  | `[{"at": "asyncgit/src/sync/staging/stage_tracked.rs:56", "has": "index.write()"}]` |  |  |  |  |
| User configuration files | filesystem | external | Hold custom RON key bindings and symbols if supplied. |  | `[{"at": "src/keys/key_config.rs:25", "has": "join(KEY_LIST_FILENAME)"}]` |  |  |  |  |
| Github Actions | servizio o API | external | Builds and tests the project on its platform and Rust matrix. |  | `[{"at": ".github/workflows/ci.yml:73", "has": "make build-release"}]` | github.actions | provider | CI platform builds and tests | GitHub Actions workflow |

## 4. Flows

### Terminal application startup

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Repository user, GitUI terminal app, Key bindings and themes, User configuration files, Terminal device |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Repository user | Start the GitUI executable |

**Effects**

| node | what |
| --- | --- |
| Terminal device | GitUI terminal is initialized |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Repository user | GitUI terminal app | Launch with a local repository path | attiva | src/main.rs:164 | process_cmdline |
| 2 | GitUI terminal app | Key bindings and themes | Resolve key mapping configuration | chiama | src/main.rs:169 | KeyConfig::init |
| 3 | User configuration files | Key bindings and themes | Load custom key mappings when present | legge | src/keys/key_config.rs:41 | KeysList::init |
| 4 | GitUI terminal app | Terminal device | Set up terminal backend and alternate-screen UI | scrive | src/main.rs:344 | Terminal::new(backend) |

### Git status and staging

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | GitUI terminal app, Asynchronous Git operations, Local Git repository, Terminal device |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | GitUI terminal app | Inspect or stage local changes |

**Effects**

| node | what |
| --- | --- |
| Local Git repository | Selected hunks can be staged in the index |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitUI terminal app | Asynchronous Git operations | Update repository status model | chiama | asyncgit/src/status.rs:184 | sync::status::get_status |
| 2 | Local Git repository | Asynchronous Git operations | Read working-tree status | legge | asyncgit/src/sync/status.rs:155 | repo.statuses |
| 3 | Asynchronous Git operations | Local Git repository | Persist staged lines to the index on a staging action | scrive | asyncgit/src/sync/staging/stage_tracked.rs:56 | index.write() |
| 4 | GitUI terminal app | Terminal device | Render the status tab | scrive | src/app.rs:291 | self.status_tab.draw |

### Workspace build and test matrix

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Build and test automation, GitUI terminal app, Asynchronous Git operations |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | Run CI for eligible repository events |

**Effects**

| node | what |
| --- | --- |
| Build and test automation | Reports compile and test outcomes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Build and test automation | Start the host matrix workspace suite | attiva | .github/workflows/ci.yml:66 | make test |
| 2 | Build and test automation | GitUI terminal app | Compile the debug binary using Cargo | chiama | .github/workflows/ci.yml:54 | cargo build |
| 3 | Build and test automation | Asynchronous Git operations | Execute workspace tests with Nextest | chiama | Makefile:94 | cargo nextest run --workspace |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | no |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| cargo-crate | . | Cargo.toml |
| cargo-crate | asyncgit | asyncgit/Cargo.toml |
| cargo-crate | filetreelist | filetreelist/Cargo.toml |
| cargo-crate | git2-hooks | git2-hooks/Cargo.toml |
| cargo-crate | git2-testing | git2-testing/Cargo.toml |
| cargo-crate | scopetime | scopetime/Cargo.toml |
| cargo-crate | invalidstring | invalidstring/Cargo.toml |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | technologies | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gitui | tui | . | cargo | Cargo.toml | Cargo.lock | rust | rust, cargo, ratatui, crossterm | yes | Terminal interface for Git, built on Ratatui and Crossterm. |
| asyncgit | library | asyncgit | cargo | asyncgit/Cargo.toml | Cargo.lock | rust | rust, cargo, git2, gix | no | Runs git2 operations asynchronously for the interface. |
| filetreelist | library | filetreelist | cargo | filetreelist/Cargo.toml | Cargo.lock | rust | rust, cargo | no | File tree over a sorted path list, with navigation, folding and scrolling. |
| git2-hooks | library | git2-hooks | cargo | git2-hooks/Cargo.toml | Cargo.lock | rust | rust, cargo | no | Runs Git hooks on top of git2. |
| git2-testing | library | git2-testing | cargo | git2-testing/Cargo.toml | Cargo.lock | rust | rust, cargo | no | Helpers to write unit tests on top of git2. |
| scopetime | library | scopetime | cargo | scopetime/Cargo.toml | Cargo.lock | rust | rust, cargo | no | Logs the run time of a scope. |
| invalidstring | library | invalidstring | cargo | invalidstring/Cargo.toml | Cargo.lock | rust | rust, cargo | no | Invalid string data for the tests of asyncgit. |

## 7. Edges between modules

| kind | from | to | at | scope |
| --- | --- | --- | --- | --- |
| cargo-path-dependency | gitui | asyncgit | Cargo.toml | runtime |
| cargo-path-dependency | gitui | filetreelist | Cargo.toml | runtime |
| cargo-path-dependency | gitui | scopetime | Cargo.toml | runtime |
| cargo-path-dependency | gitui | git2-testing | Cargo.toml | dev |
| cargo-path-dependency | asyncgit | git2-hooks | asyncgit/Cargo.toml | runtime |
| cargo-path-dependency | asyncgit | scopetime | asyncgit/Cargo.toml | runtime |
| cargo-path-dependency | asyncgit | invalidstring | asyncgit/Cargo.toml | dev |
| cargo-path-dependency | git2-hooks | git2-testing | git2-hooks/Cargo.toml | dev |

## 8. External services and projects

| name | type | registry | used_by |
| --- | --- | --- | --- |
| Github Actions | servizio o API | github.actions | .github/workflows/ci.yml:73 |

## 9. Entry points

### main

| module | at | symbol |
| --- | --- | --- |
| gitui | src/main.rs:161 | src/main.rs::main |

### test

| module | at |
| --- | --- |
| asyncgit | asyncgit/src/sync/staging/stage_tracked.rs:89 |

## 10. Routes and their callers

None.

## 11. Calls to external services

None.

## 12. Stores

| store | kind | declared_in | reads | writes |
| --- | --- | --- | --- | --- |
| git_index | Git staging index | asyncgit/src/sync/staging/stage_tracked.rs:56 |  | asyncgit/src/sync/staging/stage_tracked.rs:56 |
| key_config | RON files | src/keys/key_config.rs:13 | src/keys/key_config.rs:41 |  |

## 13. Configuration

| name | at |
| --- | --- |
| Default and alternative regex features | Cargo.toml:82 |
| Rust MSRV and workspace | Cargo.toml:7 |
| Stable default toolchain | rust-toolchain.toml:2 |
| VS Code LLDB debug launch | .vscode/launch.json:8 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | in_daodan | also_in | note | needs | before | surface | launcher | whole_system | runner | env | scope | evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | gitui |  | . | cargo, install, gitui, --locked | project | dichiarato | README.md:240 | cargo install gitui --locked | Install the published GitUI package; this is separate from the pinned local build. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | gitui |  | . | cargo, install, --path, ., --force, --locked | ci | dichiarato | .github/workflows/ci.yml:76 | cargo install --path | Install the binary from the pinned workspace with its lockfile. | not measured | .github/workflows/ci.yml:156 |  |  |  |  |  |  |  |  |  |  |
| prepares | gitui |  | . | make, install | project | dichiarato | Makefile:118 | install: | Compile and install from the pinned workspace offline. | not measured |  | The dependency sources must already be in the local Cargo cache. |  |  |  |  |  |  |  |  |  |
| prepares | gitui |  | . | make, install-timing | project | dichiarato | Makefile:121 | install-timing: | Install the pinned workspace offline with timing instrumentation. | not measured |  | The dependency sources must already be in the local Cargo cache. |  |  |  |  |  |  |  |  |  |
| builds | gitui |  | . | cargo, build | ci | dichiarato | .github/workflows/ci.yml:54 | cargo build | Build the local debug binary. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | gitui |  | . | make, build-release | ci | dichiarato | .github/workflows/ci.yml:73 | make build-release | Build the native release binary with the lockfile enforced. | not measured | Makefile:19 |  |  |  |  |  |  |  |  |  |  |
| builds | gitui |  | . | make, build-linux-musl-debug | ci | dichiarato | .github/workflows/ci.yml:145 | make build-linux-musl-debug | Build the x86-64 Linux musl debug binary. | not measured |  |  | `{"tools": [{"name": "Rust musl target and musl-tools", "at": ".github/workflows/ci.yml:139"}]}` |  |  |  |  |  |  |  |  |
| builds | gitui |  | . | make, build-linux-musl-release | ci | dichiarato | .github/workflows/ci.yml:149 | make build-linux-musl-release | Build the x86-64 Linux musl release binary. | not measured |  |  | `{"tools": [{"name": "Rust musl target and musl-tools", "at": ".github/workflows/ci.yml:139"}]}` |  |  |  |  |  |  |  |  |
| builds | gitui |  | . | make, build-linux-arm-debug | ci | dichiarato | .github/workflows/ci.yml:211 | make build-linux-arm-debug | Build the three Linux ARM debug targets. | not measured |  |  | `{"tools": [{"name": "Rust ARM target and cross GCC toolchains", "at": ".github/workflows/ci.yml:191"}]}` |  |  |  |  |  |  |  |  |
| builds | gitui |  | . | make, build-linux-arm-release | ci | dichiarato | .github/workflows/ci.yml:224 | make build-linux-arm-release | Build the three Linux ARM release targets. | not measured |  |  | `{"tools": [{"name": "Rust ARM target and cross GCC toolchains", "at": ".github/workflows/ci.yml:191"}]}` |  |  |  |  |  |  |  |  |
| builds | gitui |  | . | make, build-apple-x86-debug | project | dichiarato | Makefile:49 | build-apple-x86-debug: | Build the Intel macOS debug binary. | not measured |  |  | `{"tools": [{"name": "x86_64-apple-darwin Rust target", "at": "Makefile:50"}]}` |  |  |  |  |  |  |  |  |
| builds | gitui |  | . | make, build-apple-x86-release | project | dichiarato | Makefile:52 | build-apple-x86-release: | Build the Intel macOS release binary with the lockfile. | not measured |  |  | `{"tools": [{"name": "x86_64-apple-darwin Rust target", "at": "Makefile:50"}]}` |  |  |  |  |  |  |  |  |
| builds | gitui |  | . | cargo, wix, -p, gitui, --no-build, --nocapture, --output, ./target/wix/gitui-win.msi | ci | dichiarato | .github/workflows/ci.yml:98 | cargo wix -p gitui | Package the existing Windows release build into an MSI. | not measured |  |  | `{"tools": [{"name": "Windows WiX packaging toolchain", "at": ".github/workflows/ci.yml:93"}]}` | `[{"root": ".", "argv": ["make", "build-release"], "declared_in": ".github/workflows/ci.yml:73"}, {"root": ".", "argv": ["cargo", "install", "cargo-wix", "--version", "0.3.3", "--locked"], "declared_in": ".github/workflows/ci.yml:96"}]` |  |  |  |  |  |  |  |
| starts | gitui | GitUI terminal app | . | make, run-timing | project | dichiarato | Makefile:12 | run-timing: | Start the terminal UI with release timing instrumentation. | not measured |  |  | `{"tools": [{"name": "Make and Cargo", "at": "Makefile:12"}]}` |  | tui |  |  |  |  |  |  |
| debug | gitui | GitUI terminal app | . | make, debug | project | dichiarato | Makefile:15 | debug: | Run the terminal app with backtraces and timing enabled. | not measured |  |  | `{"tools": [{"name": "Make and Cargo", "at": "Makefile:15"}]}` |  | tui |  |  |  |  |  |  |
| debug | gitui | GitUI terminal app | . | make, profile | project | dichiarato | Makefile:9 | profile: | Profiles the release-mode terminal app with the timing feature and symbol information. | not measured |  |  | `{"tools": [{"name": "Make and cargo-flamegraph", "at": "Makefile:10"}]}` |  | tui |  |  |  |  |  |  |
| debug | gitui | GitUI terminal app | . |  | project | dichiarato | .vscode/launch.json:5 | (OSX) Launch | Launch the debug binary using the checked-in macOS VS Code LLDB configuration. | not measured |  |  | `{"tools": [{"name": "VS Code LLDB debug adapter", "at": ".vscode/launch.json:6"}]}` | `[{"root": ".", "argv": ["cargo", "build"], "declared_in": ".github/workflows/ci.yml:54"}]` | tui | `{"tool": "vscode", "type": "lldb", "name": "(OSX) Launch"}` |  |  |  |  |  |
| tests |  |  | . | make, test | ci | dichiarato | .github/workflows/ci.yml:66 | make test | Run native workspace tests with Cargo Nextest. | not measured | Makefile:94 |  | `{"tools": [{"name": "cargo-nextest", "at": ".github/workflows/ci.yml:50"}, {"name": "gpgsm on Linux and GnuPG on macOS for signing tests", "at": ".github/workflows/ci.yml:59"}]}` |  |  |  | yes | cargo nextest |  |  |  |
| tests |  |  | . | make, test-linux-musl | ci | dichiarato | .github/workflows/ci.yml:154 | make test-linux-musl | Run workspace tests with the x86-64 Linux musl target. | not measured | Makefile:62 |  | `{"tools": [{"name": "cargo-nextest and musl-tools", "at": ".github/workflows/ci.yml:135"}, {"name": "gpgsm for signing tests", "at": ".github/workflows/ci.yml:142"}]}` |  |  |  | yes | cargo nextest |  |  |  |
| tests |  |  | . | make, test-linux-arm | ci | dichiarato | .github/workflows/ci.yml:220 | make test-linux-arm | Run the aarch64 workspace tests in QEMU using the documented test filter. | not measured | Makefile:70 |  | `{"tools": [{"name": "cargo-nextest, QEMU, ARM sysroot and signing tools", "at": ".github/workflows/ci.yml:189"}]}` |  |  |  | yes | cargo nextest | `{"CARGO_TARGET_AARCH64_UNKNOWN_LINUX_GNU_RUNNER": "qemu-aarch64-static -L /usr/aarch64-linux-gnu"}` |  |  |
| tests | gitui |  | . | cargo, test | convention | dichiarato | Cargo.toml:2 | name = "gitui" | Unit tests of the binary crate. | not measured |  | The Makefile and CI run them through `cargo nextest run --workspace`. |  |  |  |  |  | cargo test |  | unit | src/components/textinput.rs:737 |
| tests | asyncgit |  | asyncgit | cargo, test | convention | dichiarato | asyncgit/Cargo.toml:2 | name = "asyncgit" | Unit tests of the crate. | not measured |  | The Makefile and CI run them through `cargo nextest run --workspace`. |  |  |  |  |  | cargo test |  | unit | asyncgit/src/asyncjob/mod.rs:225 |
| tests | filetreelist |  | filetreelist | cargo, test | convention | dichiarato | filetreelist/Cargo.toml:2 | name = "filetreelist" | Unit tests of the crate. | not measured |  | The Makefile and CI run them through `cargo nextest run --workspace`. |  |  |  |  |  | cargo test |  | unit | filetreelist/src/filetreeitems.rs:388 |
| tests | git2-hooks |  | git2-hooks | cargo, test | convention | dichiarato | git2-hooks/Cargo.toml:2 | name = "git2-hooks" | Unit tests of the crate. | not measured |  | The Makefile and CI run them through `cargo nextest run --workspace`. |  |  |  |  |  | cargo test |  | unit | git2-hooks/src/lib.rs:375 |
| builds | git2-testing |  | git2-testing | cargo, build | convention | dichiarato | git2-testing/Cargo.toml:2 | name = "git2-testing" | Compiles the crate; it has no tests of its own. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | scopetime |  | scopetime | cargo, build | convention | dichiarato | scopetime/Cargo.toml:2 | name = "scopetime" | Compiles the crate; it has no tests of its own. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | invalidstring |  | invalidstring | cargo, build | convention | dichiarato | invalidstring/Cargo.toml:2 | name = "invalidstring" | Compiles the crate; it has no tests of its own. | not measured |  |  |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | rests_on | surface | before | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | gitui | GitUI terminal app | . | gitui | proposal | proposto | Run the installed GitUI binary in the current Git repository. | The install creates the gitui binary, whose entry point accepts a local repository. | README.md:240, src/main.rs:161 | tui | `[{"root": ".", "argv": ["cargo", "install", "--path", ".", "--force", "--locked"], "declared_in": ".github/workflows/ci.yml:76"}]` | not measured |

## 16. Environment variables and credentials

| name | what | secret | required | units | read_in | default_in | used_for |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CARGO_TARGET_AARCH64_UNKNOWN_LINUX_GNU_RUNNER | Cargo runner for aarch64 CI test binaries. | no | yes | gitui | .github/workflows/ci.yml:219 | .github/workflows/ci.yml:219 | tests |
| RUST_BACKTRACE | Backtrace output for the Makefile debug run. | no | no | gitui | Makefile:16 | Makefile:16 | debug |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Remote Git services and credentials | Local repo interactions are modeled. Remote hosts and account configuration depend on the opened repository. |
| Other Git workflow tabs | History, blame, merge, stashes and signing share asynchronous Git support and are not expanded in this map. |

### Of the graph

| what | why |
| --- | --- |
| No inbound server routes | The terminal renders locally and invokes Git operations in process. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | Workspace support crates have no standalone app startup. | The root binary uses runtime and test-only path crates. | not_started |
| gitui | Release archives, clippy, formatting and license reports are separate tasks. | The Makefile packages or checks builds outside the primary lifecycle commands. | other_kind |
| gitui | Remote Git operations use current repository credentials when required. | The local terminal workflow has no separate GitUI sign-in. | external_account_required |
