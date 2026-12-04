# Bottom (`bottom`)

Written by `python tests/references/case_pages.py` from the references in `examples/bottom/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/ClementTsang/bottom |
| commit | 7f0faeb32da8b77de15c0e26680fb7ab20bc9485 |
| licence | MIT |
| why | Cross-platform Rust TUI system and process monitor (btm) built on Ratatui and Crossterm, combining multi-threaded OS telemetry collection (Linux /proc and /sys, macOS IOKit/sysctl, Windows Win32, FreeBSD sysctl, NVIDIA NVML, AMD/Intel DRM), a build.rs completion/manpage generator, PTY-driven TUI integration tests, a standalone non-workspace Cargo crate (scripts/schema_gen) with a path dependency on the root crate, and Python MkDocs and JSON Schema validation tooling. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 34 |
| flows | 11 |
| flow steps | 54 |
| modules | 4 |
| entry points | 48 |
| routes joined to callers | 0 |
| external calls | 9 |
| stores | 5 |
| declared commands | 27 |
| proposed commands | 1 |
| environment variables | 17 |
| of which secret | 2 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Bottom | altro |  |  |  | A customizable cross-platform TUI system and process monitor (btm) written in Rust on Ratatui and Crossterm, together with its JSON Schema generator and validator, MkDocs documentation site, packaging metadata, and GitHub Actions CI and release pipelines. | src, tests, build.rs, Cargo.toml, Cargo.lock, .cargo, scripts, docs, schema, sample_configs, assets, desktop, wix, .github, Cross.toml, clippy.toml, rustfmt.toml, codecov.yml | `[{"at": "Cargo.toml:2", "has": "name = \"bottom\""}, {"at": "Cargo.toml:60", "has": "name = \"btm\""}]` |  |  |  |  |  |
| System monitor application | applicazione |  | Bottom | Terminal | The bottom Rust crate and btm TUI binary: parses CLI flags and bottom.toml configuration, polls OS and hardware metrics on a background thread, renders interactive graphs and tables in the terminal, and lets the user search, filter, and kill processes. | Cargo.toml, Cargo.lock, build.rs, src, tests, sample_configs, .cargo | `[{"at": "src/bin/main.rs:5", "has": "fn main() -> anyhow::Result<()>"}, {"at": "src/lib.rs:332", "has": "pub fn start_bottom("}]` |  |  |  |  |  |
| Config schema generator | funzionalità |  | Bottom |  | Standalone schema_gen Rust crate, shell wrapper scripts, and Python jsonschema-rs validator that produce and test versioned JSON Schema files for bottom.toml. | scripts/schema_gen, scripts/schema, schema | `[{"at": "scripts/schema_gen/Cargo.toml:2", "has": "name = \"schema_gen\""}, {"at": "scripts/schema/validator.py:12", "has": "def main():"}]` |  |  |  |  |  |
| Documentation site | applicazione |  | Bottom | Browser | Versioned MkDocs Material documentation site published with mike to bottom.pages.dev, including Python build hooks for the nightly banner and latest nightly release redirect. | docs | `[{"at": "docs/mkdocs.yml:2", "has": "site_name: bottom"}, {"at": "docs/mkdocs.yml:4", "has": "site_url: https://bottom.pages.dev"}]` |  |  |  |  |  |
| Packaging and CI | altro |  | Bottom |  | GitHub Actions workflows, composite BSD VM test action, Chocolatey/WiX/deb/rpm/desktop packaging assets, Cross configuration, and developer git hook scripts. | .github, scripts/ci, scripts/hooks, scripts/windows, assets, desktop, wix, Cross.toml, codecov.yml, clippy.toml, rustfmt.toml | `[{"at": ".github/workflows/ci.yml:10", "has": "name: ci"}, {"at": "wix/main.wxs:40", "has": "Name='bottom'"}]` |  |  |  |  |  |
| Entry point and options | funzionalità |  | System monitor application |  | CLI argument parsing with clap, bottom.toml lookup and auto-creation, layout and theme resolution (including terminal light/dark detection), terminal raw-mode setup/teardown, and Ctrl-C termination handling. | src/bin/main.rs, src/lib.rs::start_bottom, src/lib.rs::cleanup_terminal, src/lib.rs::reset_stdout, src/lib.rs::panic_hook, src/options.rs, src/options, src/constants.rs, src/utils/cancellation_token.rs | `[{"at": "src/options/args.rs:795", "has": "pub fn get_args() -> BottomArgs"}, {"at": "src/options.rs:282", "has": "pub(crate) fn init_app("}]` |  |  |  |  |  |
| Terminal UI | schermata |  | System monitor application | Terminal | Ratatui-rendered TUI dashboard with CPU, memory, network, disk, disk I/O, temperature, GPU, battery, and process widgets, basic mode, process search bar, help dialog, command dialog, and process kill dialog. | src/canvas.rs, src/canvas/widgets, src/canvas/components, src/canvas/dialogs, src/canvas/drawing_utils.rs, src/components.rs, src/components, src/widgets | `[{"at": "src/canvas.rs:32", "has": "pub struct Painter"}, {"at": "src/canvas.rs:88", "has": "pub fn draw_data<B: Backend>("}]` |  |  |  |  |  |
| Event loop and input | funzionalità |  | System monitor application |  | Crossterm input polling thread and main event loop dispatching keyboard, mouse, paste, resize, data update, retention cleanup, and termination events to App state. | src/lib.rs::create_input_thread, src/event.rs, src/app.rs, src/app/layout_manager.rs, src/app/states.rs, src/app/filter.rs, src/utils/input.rs, src/utils/natural_sort.rs, src/utils/strings.rs, src/utils/conversion.rs, src/utils/data_units.rs, src/utils/general.rs, src/utils/int_hash.rs | `[{"at": "src/lib.rs:181", "has": "fn create_input_thread("}, {"at": "src/app.rs:132", "has": "pub struct App"}]` |  |  |  |  |  |
| Telemetry collector | funzionalità |  | System monitor application |  | Background collection thread harvesting CPU, memory (RAM, swap, ZFS ARC, zram, zswap), disks and I/O counters, network, temperatures, processes, batteries, and NVIDIA/AMD/Intel GPUs across platforms. | src/lib.rs::create_collection_thread, src/collection.rs, src/collection | `[{"at": "src/lib.rs:253", "has": "fn create_collection_thread("}, {"at": "src/collection.rs:442", "has": "pub fn update_data(&mut self)"}]` |  |  |  |  |  |
| Data store | funzionalità |  | System monitor application |  | In-memory DataStore holding time-series history, latest process/disk/temperature/battery snapshots, freeze mode state, and retention-based data pruning. | src/app/data | `[{"at": "src/app/data/store.rs:414", "has": "pub struct DataStore"}, {"at": "src/app/data/store.rs:462", "has": "pub fn eat_data("}]` |  |  |  |  |  |
| Process killer | funzionalità |  | System monitor application |  | Platform-specific process termination via libc::kill on Unix and OpenProcess/TerminateProcess on Windows. | src/utils/process_killer.rs | `[{"at": "src/utils/process_killer.rs:63", "has": "pub fn kill_process_given_pid(pid: Pid, signal: usize)"}, {"at": "src/utils/process_killer.rs:54", "has": "pub fn kill_process_given_pid(pid: Pid)"}]` |  |  |  |  |  |
| Debug logger | funzionalità |  | System monitor application |  | Optional fern and log backend compiled behind the logging feature flag that writes diagnostic records to debug.log. | src/utils/logging.rs | `[{"at": "src/utils/logging.rs:2", "has": "pub fn init_logger("}]` |  |  |  |  |  |
| Build-time asset generator | funzionalità |  | System monitor application |  | Cargo build script that compiles src/options/args.rs to emit shell completions (Bash, Zsh, Fish, PowerShell, Elvish, Fig, Nushell) and btm.1 manpage when BTM_GENERATE is set, and injects NIGHTLY_VERSION in CI builds. | build.rs | `[{"at": "build.rs:39", "has": "fn btm_generate() -> io::Result<()>"}, {"at": "build.rs:87", "has": "fn nightly_version()"}]` |  |  |  |  |  |
| Configuration file | filesystem |  | System monitor application |  | User TOML configuration file (bottom.toml) in the XDG/platform config directory or passed via -C, automatically created with defaults if absent. | src/options.rs::get_config_path, src/options.rs::get_or_create_config, src/options.rs::create_config_at_path | `[{"at": "src/options.rs:147", "has": "const DEFAULT_CONFIG_FILE_LOCATION: &str = \"bottom/bottom.toml\";"}, {"at": "src/options.rs:236", "has": "fs::read_to_string(path)"}]` |  |  |  |  |  |
| Debug log file | filesystem |  | System monitor application |  | Local debug.log file created in the working directory when compiled with the logging Cargo feature. | src/utils/logging.rs::init_logger | `[{"at": "src/lib.rs:340", "has": "Some(std::ffi::OsStr::new(\"debug.log\"))"}, {"at": "src/utils/logging.rs:18", "has": "fern::log_file(debug_file_name)"}]` |  |  |  |  |  |
| Integration test suite | altro |  | System monitor application |  | Integration tests verifying CLI flags, invalid TOML errors, and live btm TUI execution inside a pseudoterminal via portable-pty on Linux and macOS. | tests | `[{"at": "tests/integration/util.rs:122", "has": "pub fn spawn_btm_in_pty("}, {"at": "tests/integration/util.rs:188", "has": "pub fn run_and_kill("}]` |  |  |  |  |  |
| Schema generator CLI | funzionalità |  | Config schema generator |  | Independent schema_gen binary that reflects on bottom's Config and widget column enums with schemars and strum to emit JSON Schema definitions. | scripts/schema_gen, scripts/schema/generate.sh, scripts/schema/nightly.sh | `[{"at": "scripts/schema_gen/src/main.rs:49", "has": "schemars::schema_for!(config::Config)"}, {"at": "scripts/schema/nightly.sh:8", "has": "cargo run --manifest-path scripts/schema_gen/Cargo.toml"}]` |  |  |  |  |  |
| Schema validator | funzionalità |  | Config schema generator |  | Python CLI using jsonschema-rs and tomllib to validate sample and invalid bottom.toml files against generated JSON Schemas. | scripts/schema/validator.py, scripts/schema/requirements.txt, scripts/schema/bad_file.toml | `[{"at": "scripts/schema/validator.py:43", "has": "jsonschema_rs.validator_for(s.read())"}]` |  |  |  |  |  |
| JSON Schema files | filesystem |  | Config schema generator |  | Committed versioned JSON Schema files (schema/nightly/bottom.json and schema/v*/bottom.json) describing bottom.toml. | schema | `[{"at": "scripts/schema/nightly.sh:8", "has": "schema/nightly/bottom.json"}, {"at": "scripts/schema/generate.sh:9", "has": "schema/v$1/bottom.json"}]` |  |  |  |  |  |
| MkDocs site | schermata |  | Documentation site | Browser | Static documentation pages built with MkDocs Material and versioned with mike, served locally via docs/serve.sh or hosted at bottom.pages.dev. | docs/mkdocs.yml, docs/overrides, docs/content, docs/requirements.txt, docs/serve.sh, docs/mike.sh | `[{"at": "docs/mkdocs.yml:17", "has": "name: material"}, {"at": "docs/serve.sh:14", "has": "mkdocs serve"}]` |  |  |  |  |  |
| Nightly release hooks | funzionalità |  | Documentation site |  | MkDocs Python hooks that toggle the nightly documentation banner from MIKE_DOCS_VERSION and fetch the latest nightly tag from the GitHub Releases API for nightly-release.md redirects. | docs/hooks | `[{"at": "docs/hooks/nightly_banner.py:12", "has": "os.environ.get(\"MIKE_DOCS_VERSION\")"}, {"at": "docs/hooks/nightly_redirect.py:22", "has": "https://api.github.com/repos/ClementTsang/bottom/releases"}]` |  |  |  |  |  |
| CI and coverage workflows | altro |  | Packaging and CI | Github Actions | Automated checks running rustfmt, cargo test (including FreeBSD/NetBSD VMs), clippy, cargo-llvm-cov coverage uploads to Codecov, RustSec dependency audits, zizmor workflow audits, MkDocs build checks, and JSON Schema validation. | .github/workflows/ci.yml, .github/workflows/coverage.yml, .github/workflows/audit.yml, .github/workflows/zizmor.yml, .github/workflows/test_docs.yml, .github/workflows/validate_schema.yml, .github/actions, scripts/ci/bsd_tests.sh, codecov.yml | `[{"at": ".github/workflows/ci.yml:105", "has": "run: cargo fmt --all -- --check"}, {"at": ".github/workflows/coverage.yml:81", "has": "cargo llvm-cov --all-features"}]` |  |  |  |  |  |
| Release and deployment workflows | altro |  | Packaging and CI | Github Actions | Release automation building cross-platform binaries, SignPath-signed Windows executables, WiX MSI, Debian .deb, RPM, and Chocolatey packages, uploading GitHub releases, publishing crates.io releases, dispatching choco-bottom, and deploying versioned docs to GitHub Pages. | .github/workflows/build_releases.yml, .github/workflows/deployment.yml, .github/workflows/nightly.yml, .github/workflows/post_release.yml, .github/workflows/docs.yml, .github/workflows/publish_github_pages.yml, scripts/ci/configure_git.sh, scripts/ci/setup_windows_gnullvm.ps1, scripts/windows, wix, desktop, assets, Cross.toml | `[{"at": ".github/workflows/build_releases.yml:13", "has": "name: \"build releases\""}, {"at": ".github/workflows/post_release.yml:98", "has": "- run: cargo publish"}]` |  |  |  |  |  |
| User | attore | external |  |  | The person running btm in a terminal to monitor system telemetry, filter or kill processes, or browsing the documentation site. |  | `[{"at": "src/bin/main.rs:5", "has": "fn main() -> anyhow::Result<()>"}]` | src/bin/main.rs:5, src/event.rs:53, docs/mkdocs.yml:2 |  |  |  |  |
| Developer | attore | external |  |  | A contributor running tests, pre-push lint/format hooks, local documentation previews, or JSON Schema regeneration. |  | `[{"at": "scripts/hooks/pre-push:8", "has": "cargo fmt --all -- --check"}]` | scripts/schema/generate.sh:9, docs/serve.sh:14, scripts/hooks/pre-push:8 |  |  |  |  |
| Terminal | dispositivo | external |  |  | The user's terminal emulator providing alternate screen rendering, raw keyboard/mouse/paste input, resize events, and background theme color queries. |  | `[{"at": "src/lib.rs:428", "has": "execute!(stdout_val, EnterAlternateScreen)?"}]` | src/lib.rs:428, src/lib.rs:448, src/options/config/style.rs:153 |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser displaying the MkDocs documentation site at bottom.pages.dev or localhost. |  | `[{"at": "docs/mkdocs.yml:4", "has": "site_url: https://bottom.pages.dev"}]` | docs/mkdocs.yml:4, docs/serve.sh:14 |  |  |  |  |
| Host operating system | dispositivo | external |  |  | The Linux, macOS, Windows, FreeBSD, or NetBSD kernel, virtual filesystems (/proc, /sys), sysctl/IOKit/Win32 APIs, hardware sensors, GPUs, batteries, and running processes. |  | `[{"at": "src/collection/processes/linux/mod.rs:422", "has": "fs::read_dir(\"/proc\")"}]` | src/collection/processes/linux/mod.rs:422, src/collection/gpu/nvidia.rs:38, src/utils/process_killer.rs:66 |  |  |  |  |
| GitHub | servizio o API | external |  |  | Hosts the repository, serves release metadata to the nightly docs hook, stores stable and nightly release artifacts, and receives dispatches to ClementTsang/choco-bottom. |  | `[{"at": "docs/hooks/nightly_redirect.py:22", "has": "https://api.github.com/repos/ClementTsang/bottom/releases"}]` | docs/hooks/nightly_redirect.py:22, .github/workflows/deployment.yml:140, .github/workflows/post_release.yml:77 | github | provider | source repository, releases host, and repository dispatch endpoint | REST API calls and gh CLI release commands |
| Github Actions | servizio o API | external |  |  | Executes Linux, macOS, Windows, and BSD VM test, audit, docs, and release packaging workflows. |  | `[{"at": ".github/workflows/ci.yml:10", "has": "name: ci"}]` | .github/workflows/ci.yml:10, .github/workflows/build_releases.yml:13 | github.actions | provider | CI, coverage, schema validation, and release build runner | workflow YAML triggered by pushes, pull requests, tags, releases, and daily cron |
| Github Pages | servizio o API | external |  |  | Hosts the built versioned documentation published by docs.yml and publish_github_pages.yml. |  | `[{"at": ".github/workflows/publish_github_pages.yml:44", "has": "uses: actions/deploy-pages@"}]` | .github/workflows/publish_github_pages.yml:44, docs/README.md:3 | github.pages | provider | static hosting for versioned MkDocs documentation | mike push to gh-pages branch and actions/deploy-pages deployment |
| Codecov | servizio o API | external |  |  | Receives lcov.info coverage reports generated by cargo-llvm-cov across Linux, macOS, and Windows. |  | `[{"at": ".github/workflows/coverage.yml:87", "has": "uses: codecov/codecov-action@"}]` | .github/workflows/coverage.yml:87, codecov.yml:1 | codecov | provider | code coverage reporting service | LCOV coverage report upload from GitHub Actions |
| crates.io | servizio o API | external |  |  | Publishes the bottom crate after a GitHub release is published. |  | `[{"at": ".github/workflows/post_release.yml:98", "has": "- run: cargo publish"}]` | .github/workflows/post_release.yml:98 | crates-io | provider | Rust package registry for publishing bottom | cargo publish authenticated with CARGO_REGISTRY_TOKEN |
| SignPath | servizio o API | external |  |  | Signs Windows x86_64, i686, and ARM64 btm.exe release artifacts during build_releases.yml. |  | `[{"at": ".github/workflows/build_releases.yml:271", "has": "uses: signpath/github-action-submit-signing-request@"}]` | .github/workflows/build_releases.yml:271 |  | provider | Windows code signing service for release binaries | GitHub Action signing request submission |

## 4. Flows

### Application startup and configuration loading

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | User, Entry point and options, Debug logger, Debug log file, Configuration file, Terminal, Telemetry collector, Event loop and input, Terminal UI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | User | user launches btm in a terminal |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Terminal | initial TUI dashboard drawn on alternate screen |
| state change | Configuration file | default bottom.toml created if absent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Entry point and options | btm command and CLI flags | attiva | src/bin/main.rs:8 | start_bottom(&mut run_error_hook) |
| 2 | Entry point and options | Debug logger | log level and debug.log path (logging feature) | chiama | src/lib.rs:338 | init_logger( |
| 3 | Debug logger | Debug log file | diagnostic log records | scrive | src/utils/logging.rs:18 | fern::log_file(debug_file_name) |
| 4 | Configuration file | Entry point and options | TOML configuration | legge | src/options.rs:236 | fs::read_to_string(path) |
| 5 | Entry point and options | Configuration file | default bottom.toml when missing | scrive | src/options.rs:214 | fs::File::create(path) |
| 6 | Terminal | Entry point and options | detected light or dark terminal theme | legge | src/options/config/style.rs:153 | terminal_colorsaurus::theme_mode( |
| 7 | Entry point and options | Telemetry collector | filters, widget flags, and update interval | attiva | src/lib.rs:367 | create_collection_thread( |
| 8 | Entry point and options | Event loop and input | input polling thread and event channel | attiva | src/lib.rs:377 | create_input_thread( |
| 9 | Entry point and options | Terminal | alternate screen, mouse capture, and raw mode | scrive | src/lib.rs:428 | EnterAlternateScreen |
| 10 | Entry point and options | Terminal UI | initial frame draw | chiama | src/lib.rs:477 | try_drawing(&mut terminal, &mut app, &mut painter) |

### Periodic system telemetry collection and rendering

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo, hardware |
| nodes | Host operating system, Telemetry collector, Event loop and input, Data store, Terminal UI, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Telemetry collector | periodic collection tick every update_rate milliseconds |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Terminal | live system graphs and tables refreshed in the terminal |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Host operating system | Telemetry collector | CPU, memory, disk, network, temperature, process, battery, and GPU metrics | legge | src/collection.rs:442 | pub fn update_data(&mut self) |
| 2 | Telemetry collector | Event loop and input | BottomEvent::Update snapshot | trasferisce | src/lib.rs:318 | sender.send(event) |
| 3 | Event loop and input | Data store | new telemetry sample appended to history | scrive | src/lib.rs:504 | app.data_store.eat_data(data, &app.app_config_fields) |
| 4 | Event loop and input | Terminal UI | redraw request with updated widget states | chiama | src/lib.rs:542 | try_drawing(&mut terminal, &mut app, &mut painter) |
| 5 | Data store | Terminal UI | time-series and table data | legge | src/canvas.rs:88 | pub fn draw_data<B: Backend>( |
| 6 | Terminal UI | Terminal | rendered Ratatui frame | scrive | src/canvas.rs:93 | terminal.draw(\|f\| { |

### Interactive navigation, filtering, and process search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Terminal, Event loop and input, Terminal UI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | key press, mouse click/scroll, or pasted text in the TUI |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Terminal | focused widget, search query results, or dialog updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Terminal | keyboard, mouse, or paste input | attiva | src/lib.rs:200 | let Ok(event) = read() |
| 2 | Terminal | Event loop and input | Crossterm input event | legge | src/lib.rs:200 | let Ok(event) = read() |
| 3 | Event loop and input | Terminal UI | updated process query, selection, or dialog state | chiama | src/app.rs:1026 | proc_widget_state.update_query() |
| 4 | Terminal UI | Terminal | redrawn widgets, filtered process list, or help/command dialog | scrive | src/canvas.rs:93 | terminal.draw(\|f\| { |

### Interactive process termination

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | User, Event loop and input, Terminal UI, Process killer, Host operating system |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | user selects a process, presses dd, chooses a signal, and confirms |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Host operating system | signal delivered to or termination requested for target OS process |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Event loop and input | dd key sequence and Enter confirmation | attiva | src/app.rs:1102 | self.process_kill_dialog.start_process_kill( |
| 2 | Event loop and input | Terminal UI | confirmation forwarded to process kill dialog | chiama | src/app.rs:560 | self.process_kill_dialog.on_enter() |
| 3 | Terminal UI | Process killer | target PID and selected signal | chiama | src/canvas/dialogs/process_kill_dialog.rs:253 | process_killer::kill_process_given_pid(pid, signal) |
| 4 | Process killer | Host operating system | POSIX signal via libc::kill or Win32 TerminateProcess | attiva | src/utils/process_killer.rs:66 | libc::kill(pid, signal as i32) |

### Historical data retention cleanup

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico, operativo |
| nodes | Entry point and options, Event loop and input, Data store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Entry point and options | cleaning thread wakes every retention_ms + 60s |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Data store | time-series points older than retention window evicted from memory |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Entry point and options | Event loop and input | periodic BottomEvent::Clean signal | attiva | src/lib.rs:394 | cleaning_sender.send(BottomEvent::Clean) |
| 2 | Event loop and input | Data store | retention_ms cutoff for pruning old samples | scrive | src/lib.rs:546 | app.data_store |

### Graceful shutdown on termination signal

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Host operating system, Entry point and options, Event loop and input, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Host operating system | termination signal delivered to btm |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Terminal | terminal restored to normal screen and cursor state |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Host operating system | Entry point and options | SIGINT or SIGTERM signal | attiva | src/lib.rs:467 | ctrlc::set_handler( |
| 2 | Entry point and options | Event loop and input | BottomEvent::Terminate | attiva | src/lib.rs:470 | sender.send(BottomEvent::Terminate) |
| 3 | Event loop and input | Entry point and options | main loop exit and cancellation token signal | chiama | src/lib.rs:556 | cleanup_terminal(&mut terminal, terminal_features) |
| 4 | Entry point and options | Terminal | raw mode disabled, cursor restored, alternate screen left | scrive | src/lib.rs:110 | LeaveAlternateScreen |

### Build-time completion and manpage generation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Release and deployment workflows, Build-time asset generator, Entry point and options |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Release and deployment workflows | Cargo executes build.rs during release compilation |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Build-time asset generator | shell completions and btm.1 manpage written to COMPLETION_DIR and MANPAGE_DIR |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Release and deployment workflows | Build-time asset generator | cargo build with BTM_GENERATE=true | attiva | .github/workflows/build_releases.yml:232 | BTM_GENERATE: true |
| 2 | Entry point and options | Build-time asset generator | BottomArgs clap command definition | legge | build.rs:55 | let mut app = BottomArgs::command(); |

### Config JSON Schema generation and validation

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | devops, dati |
| nodes | Developer, Schema generator CLI, Entry point and options, Terminal UI, JSON Schema files, Schema validator |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | running schema generation scripts or CI validate_schema.yml |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | JSON Schema files | updated bottom.json schema validated against sample configs |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Schema generator CLI | scripts/schema/nightly.sh or generate.sh | attiva | scripts/schema/nightly.sh:8 | cargo run --manifest-path scripts/schema_gen/Cargo.toml |
| 2 | Entry point and options | Schema generator CLI | Config struct via generate_schema feature | legge | scripts/schema_gen/src/main.rs:49 | schemars::schema_for!(config::Config) |
| 3 | Terminal UI | Schema generator CLI | ProcColumn, DiskWidgetColumn, and TempWidgetColumn variants via generate_schema feature | legge | scripts/schema_gen/src/main.rs:52 | widgets::ProcColumn::VARIANTS |
| 4 | Schema generator CLI | JSON Schema files | pretty-printed bottom.json schema | scrive | scripts/schema_gen/src/main.rs:90 | serde_json::to_string_pretty(&schema) |
| 5 | JSON Schema files | Schema validator | nightly bottom.json schema | legge | scripts/schema/validator.py:43 | jsonschema_rs.validator_for(s.read()) |

### Continuous integration, PTY tests, and coverage

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, CI and coverage workflows, System monitor application, Integration test suite, Schema validator, MkDocs site, Codecov |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | push to main or pull request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | CI and coverage workflows | test, lint, format, schema, and docs build status |
| state change | Codecov | coverage report uploaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | CI and coverage workflows | push or pull request event | attiva | .github/workflows/ci.yml:14 | pull_request: |
| 2 | CI and coverage workflows | System monitor application | rustfmt, cargo test, clippy, and cargo-llvm-cov | chiama | .github/workflows/ci.yml:111 | command: test |
| 3 | CI and coverage workflows | Integration test suite | PTY-backed TUI and CLI tests | chiama | tests/integration/util.rs:169 | pair.slave.spawn_command(cmd) |
| 4 | CI and coverage workflows | Schema validator | sample config validation runs | chiama | .github/workflows/validate_schema.yml:58 | python3 scripts/schema/validator.py |
| 5 | CI and coverage workflows | MkDocs site | mkdocs build validation | chiama | .github/workflows/test_docs.yml:50 | mkdocs build |
| 6 | CI and coverage workflows | Codecov | lcov.info coverage report | scrive | .github/workflows/coverage.yml:87 | uses: codecov/codecov-action@ |

### Release build, signing, and publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | GitHub, Release and deployment workflows, System monitor application, SignPath, crates.io |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | version tag pushed, daily nightly cron, or release published |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | signed release artifacts published and choco-bottom triggered |
| state change | crates.io | bottom crate published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Release and deployment workflows | version tag push, nightly schedule, or published release | attiva | .github/workflows/deployment.yml:12 | tags: |
| 2 | Release and deployment workflows | System monitor application | release binaries, WiX MSI, Debian deb, RPM, and Chocolatey package builds | chiama | .github/workflows/build_releases.yml:230 | uses: ClementTsang/cargo-action@ |
| 3 | Release and deployment workflows | SignPath | unsigned Windows btm.exe artifacts for code signing | chiama | .github/workflows/build_releases.yml:271 | uses: signpath/github-action-submit-signing-request@ |
| 4 | Release and deployment workflows | GitHub | draft/nightly release artifacts and choco-bottom dispatch | scrive | .github/workflows/deployment.yml:140 | gh release create |
| 5 | Release and deployment workflows | crates.io | bottom crate publication | scrive | .github/workflows/post_release.yml:98 | - run: cargo publish |

### Versioned documentation build and GitHub Pages deploy

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | devops, operativo |
| nodes | Release and deployment workflows, MkDocs site, Nightly release hooks, GitHub, Github Pages, Browser, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Release and deployment workflows | docs.yml invoked after nightly or stable release |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Github Pages | updated versioned documentation live on bottom.pages.dev |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Release and deployment workflows | MkDocs site | mike deploy for stable or nightly version | chiama | .github/workflows/docs.yml:59 | mike deploy --push |
| 2 | MkDocs site | Nightly release hooks | MkDocs on_config hook invocation | chiama | docs/mkdocs.yml:204 | - ./hooks/nightly_redirect.py |
| 3 | GitHub | Nightly release hooks | latest nightly release tag from Releases API | legge | docs/hooks/nightly_redirect.py:22 | https://api.github.com/repos/ClementTsang/bottom/releases |
| 4 | Release and deployment workflows | Github Pages | gh-pages static site artifact deployed | scrive | .github/workflows/publish_github_pages.yml:44 | uses: actions/deploy-pages@ |
| 5 | Github Pages | Browser | hosted HTML documentation pages | trasferisce | docs/mkdocs.yml:4 | site_url: https://bottom.pages.dev |
| 6 | Browser | User | rendered documentation | trasferisce | docs/mkdocs.yml:2 | site_name: bottom |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| cargo-crate | . | Cargo.toml |
| cargo-crate | scripts/schema_gen | scripts/schema_gen/Cargo.toml |
| python-project | docs | docs/requirements.txt |
| python-project | scripts/schema | scripts/schema/requirements.txt |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies |
| --- | --- | --- | --- | --- | --- | --- | --- |
| bottom | . | cargo | Cargo.toml | Cargo.lock | rust, toml, xml, shell, powershell, svg | `[{"tool": "rust", "version": "1.95.0", "declared_in": "Cargo.toml:43"}, {"tool": "rust-edition", "version": "2024", "declared_in": "Cargo.toml:41"}, {"tool": "rust", "version": "1.100.1", "declared_in": ".github/ci/rust_version.txt:1"}, {"tool": "wix", "version": "4.0.6", "declared_in": ".github/workflows/build_releases.yml:377"}]` | rust, cargo, cargo-features, build-script, ratatui, ratatui-core, ratatui-crossterm, crossterm, clap, clap_complete, clap_complete_nushell, clap_complete_fig, clap_mangen, sysinfo, starship-battery, nvml-wrapper, terminal-colorsaurus, ctrlc, dirs, serde, toml_edit, regex, humantime, indexmap, itertools, rustc-hash, anyhow, indoc, unicode-ellipsis, unicode-segmentation, unicode-width, timeless, fern, log, schemars, strum, libc, rustix, mimalloc, core-foundation, mach2, windows-rs, sysctl, serde_json, assert_cmd, predicates, tempfile, portable-pty, cargo-test, cargo-llvm-cov, cargo-deb, cargo-generate-rpm, cargo-wix, wix, cross, github-actions |
| schema_gen | scripts/schema_gen | cargo | scripts/schema_gen/Cargo.toml | scripts/schema_gen/Cargo.lock | rust | `[{"tool": "rust-edition", "version": "2024", "declared_in": "scripts/schema_gen/Cargo.toml:4"}]` | rust, cargo, clap, schemars, serde_json, strum, itertools, anyhow |
|  | docs | pip | docs/requirements.txt |  | python, yaml, html, css, shell | `[{"tool": "python", "version": "3.12", "declared_in": ".github/workflows/docs.yml:47"}]` | python, pip, mkdocs, mkdocs-material, mike, mkdocs-redirects, mkdocs-git-revision-date-localized-plugin, github-pages |
|  | scripts/schema | pip | scripts/schema/requirements.txt |  | python, shell, toml | `[{"tool": "python", "version": "3.12", "declared_in": ".github/workflows/validate_schema.yml:51"}]` | python, pip, jsonschema-rs, tomllib |

## 7. Edges between modules

| kind | from | to | at | note |
| --- | --- | --- | --- | --- |
| dependency | schema_gen | bottom | scripts/schema_gen/Cargo.toml:9 | path dependency ../../ with generate_schema feature enabled so schema_gen reflects on bottom::options::config::Config and widget column enums |

## 8. External services and projects

| name | type | declared_in | registry | url | used_by |
| --- | --- | --- | --- | --- | --- |
|  | servizio o API | docs/hooks/nightly_redirect.py:22, .github/workflows/deployment.yml:140, .github/workflows/post_release.yml:77 | github | https://api.github.com/repos/ClementTsang/bottom/releases | docs/hooks/nightly_redirect.py::on_config, .github/workflows/deployment.yml, .github/workflows/nightly.yml, .github/workflows/post_release.yml |
|  | servizio o API | .github/workflows/ci.yml:10, .github/workflows/build_releases.yml:13 | github.actions |  | .github/workflows/ci.yml, .github/workflows/build_releases.yml, .github/workflows/coverage.yml, .github/workflows/deployment.yml, .github/workflows/nightly.yml, .github/workflows/post_release.yml, .github/workflows/docs.yml, .github/workflows/publish_github_pages.yml, .github/workflows/test_docs.yml, .github/workflows/validate_schema.yml, .github/workflows/audit.yml, .github/workflows/zizmor.yml |
|  | servizio o API | .github/workflows/publish_github_pages.yml:44, docs/mkdocs.yml:4 | github.pages | https://bottom.pages.dev | .github/workflows/publish_github_pages.yml, .github/workflows/docs.yml |
|  | servizio o API | .github/workflows/coverage.yml:87, codecov.yml:1 | codecov |  | .github/workflows/coverage.yml |
|  | servizio o API | .github/workflows/post_release.yml:98 | crates-io |  | .github/workflows/post_release.yml |
| SignPath | servizio o API | .github/workflows/build_releases.yml:271 |  |  | .github/workflows/build_releases.yml |
| Terminal | dispositivo | src/lib.rs:428, src/lib.rs:448, src/options/config/style.rs:153 |  |  | src/lib.rs::start_bottom, src/lib.rs::create_input_thread, src/canvas.rs::draw_data |
| Browser | dispositivo | docs/mkdocs.yml:4 |  |  | docs/mkdocs.yml |
| Host operating system | dispositivo | src/collection.rs:442, src/utils/process_killer.rs:66, src/utils/process_killer.rs:54 |  |  | src/collection.rs::update_data, src/utils/process_killer.rs::kill_process_given_pid |

## 9. Entry points

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| bottom | src/bin/main.rs::main | src/bin/main.rs:5 | btm binary entry point calling bottom::start_bottom and resetting stdout on error |
| schema_gen | scripts/schema_gen/src/main.rs::main | scripts/schema_gen/src/main.rs:95 | schema_gen binary generating JSON Schema for bottom.toml to stdout |
| scripts/schema | scripts/schema/validator.py::main | scripts/schema/validator.py:12 | Python CLI validating TOML configuration files against a JSON Schema |

### build_script

| module | what | symbol | at |
| --- | --- | --- | --- |
| bottom | generates shell completions (7 shells) and btm.1 manpage when BTM_GENERATE is set, and sets NIGHTLY_VERSION when BTM_BUILD_RELEASE_CALLER=ci | build.rs::main | build.rs:114 |

### cli

| module | command | role | handler | at |
| --- | --- | --- | --- | --- |
| bottom | btm | launch interactive TUI system monitor (default mode or -b/--basic mode, with -C/--config, -r/--rate, theme, layout, and widget flags) | src/lib.rs::start_bottom | src/options/args.rs:57 |
| schema_gen | schema_gen [VERSION] | emit JSON Schema for bottom.toml (defaults to nightly when version omitted) | scripts/schema_gen/src/main.rs::generate_schema | scripts/schema_gen/src/main.rs:13 |
| scripts/schema | python3 scripts/schema/validator.py -s SCHEMA -f FILE | validate a TOML config file against a bottom JSON Schema | scripts/schema/validator.py::main | scripts/schema/validator.py:12 |

### screen

| name | module | title | at |
| --- | --- | --- | --- |
| Terminal UI | bottom | bottom (btm) | src/canvas.rs:88 |
| MkDocs site | docs | bottom | docs/mkdocs.yml:2 |

### event

| name | kind | module | handler | at |
| --- | --- | --- | --- | --- |
| SIGINT and SIGTERM | signal | bottom | src/lib.rs::start_bottom | src/lib.rs:467 |
| Crossterm key, mouse, paste, and resize events | terminal_input | bottom | src/lib.rs::create_input_thread | src/lib.rs:181 |
| periodic OS telemetry collection | timer | bottom | src/lib.rs::create_collection_thread | src/lib.rs:253 |
| periodic DataStore retention cleanup | timer | bottom | src/lib.rs::start_bottom | src/lib.rs:384 |

### hook

| module | event | handler | at |
| --- | --- | --- | --- |
| docs | on_config | docs/hooks/nightly_banner.py::on_config | docs/hooks/nightly_banner.py:8 |
| docs | on_config | docs/hooks/nightly_redirect.py::on_config | docs/hooks/nightly_redirect.py:12 |

### scheduled

| module | what | schedule | at |
| --- | --- | --- | --- |
| bottom | daily nightly build, release upload, and nightly docs deployment | 0 0 * * * | .github/workflows/nightly.yml:8 |

### test

| module | at | symbol | runner | tests | note |
| --- | --- | --- | --- | --- | --- |
| bottom | tests/integration/arg_tests.rs:11 | tests/integration/arg_tests.rs::test_small_rate | cargo test | 18 | CLI argument validation integration tests via assert_cmd |
| bottom | tests/integration/invalid_config_tests.rs:8 | tests/integration/invalid_config_tests.rs::test_toml_mismatch_type | cargo test | 17 | invalid TOML config rejection integration tests via assert_cmd |
| bottom | tests/integration/valid_config_tests/linux_general.rs:12 | tests/integration/valid_config_tests/linux_general.rs::test_basic | cargo test | 35 | PTY-driven live btm TUI integration tests on x86_64 Linux via portable-pty |
| bottom | tests/integration/valid_config_tests/macos.rs:7 | tests/integration/valid_config_tests/macos.rs::test_proc_columns_all_features_macos | cargo test | 1 | PTY-driven live btm TUI integration test on macOS via portable-pty |
| bottom | src/widgets/process_table/query.rs:333 | src/widgets/process_table/query.rs::test | cargo test | 59 |  |
| bottom | src/utils/input.rs:378 | src/utils/input.rs::test | cargo test | 25 |  |
| bottom | src/canvas/components/time_series/vendored.rs:1016 | src/canvas/components/time_series/vendored.rs::tests | cargo test | 21 |  |
| bottom | src/widgets/process_table.rs:1184 | src/widgets/process_table.rs::test | cargo test | 17 |  |
| bottom | src/options/config/style/utils.rs:288 | src/options/config/style/utils.rs::test | cargo test | 14 |  |
| bottom | src/utils/int_hash.rs:94 | src/utils/int_hash.rs::test | cargo test | 13 |  |
| bottom | src/canvas/dialogs/help_dialog.rs:300 | src/canvas/dialogs/help_dialog.rs::test | cargo test | 12 |  |
| bottom | src/options.rs:1571 | src/options.rs::test | cargo test | 11 |  |
| bottom | src/utils/natural_sort.rs:164 | src/utils/natural_sort.rs::test | cargo test | 11 |  |
| bottom | src/collection/processes/linux/process.rs:448 | src/collection/processes/linux/process.rs::test | cargo test | 10 |  |
| bottom | src/components/time_series.rs:106 | src/components/time_series.rs::test | cargo test | 9 |  |
| bottom | src/options/config/process.rs:84 | src/options/config/process.rs::test | cargo test | 7 |  |
| bottom | src/canvas/components/pipe_gauge.rs:345 | src/canvas/components/pipe_gauge.rs::test | cargo test | 6 |  |
| bottom | src/options/config/layout.rs:243 | src/options/config/layout.rs::test | cargo test | 6 |  |
| bottom | src/options/config/style.rs:482 | src/options/config/style.rs::test | cargo test | 6 |  |
| bottom | src/collection.rs:820 | src/collection.rs::test | cargo test | 1 | test_data_collection exercising live DataCollector across platforms (skipped on NetBSD) |

### workflow

| module | what | at |
| --- | --- | --- |
| bottom | CI matrix on Linux, macOS, Windows, cross targets, and FreeBSD/NetBSD VMs: rustfmt, cargo test, and clippy | .github/workflows/ci.yml:10 |
| bottom | cargo-llvm-cov coverage generation on Linux, macOS, and Windows uploaded to Codecov | .github/workflows/coverage.yml:6 |
| bottom | RustSec security audit of Cargo.lock dependencies | .github/workflows/audit.yml:1 |
| bottom | zizmor static security analysis of GitHub Actions workflows | .github/workflows/zizmor.yml:3 |
| bottom | reusable workflow building binaries, SignPath-signed Windows executables, WiX MSI, .deb, and .rpm packages, plus cargo install tests | .github/workflows/build_releases.yml:13 |
| bottom | tagged release workflow invoking build_releases.yml, packaging Chocolatey files, and creating draft GitHub release | .github/workflows/deployment.yml:3 |
| bottom | scheduled daily nightly release workflow invoking build_releases.yml, publishing prerelease, and deploying nightly docs | .github/workflows/nightly.yml:4 |
| bottom | post-release workflow deploying stable docs, dispatching ClementTsang/choco-bottom, and running cargo publish to crates.io | .github/workflows/post_release.yml:5 |
| docs | reusable workflow deploying versioned docs with mike and invoking publish_github_pages.yml | .github/workflows/docs.yml:3 |
| docs | uploads and deploys gh-pages branch to GitHub Pages | .github/workflows/publish_github_pages.yml:5 |
| docs | PR check installing docs/requirements.txt and running mkdocs build | .github/workflows/test_docs.yml:3 |
| scripts/schema | CI check installing scripts/schema/requirements.txt and running validator.py against sample and invalid configs | .github/workflows/validate_schema.yml:3 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| kind | method | external | url | caller | at | note |
| --- | --- | --- | --- | --- | --- | --- |
| http | GET | GitHub | https://api.github.com/repos/ClementTsang/bottom/releases | docs/hooks/nightly_redirect.py::on_config | docs/hooks/nightly_redirect.py:22 | fetches latest nightly-* release tag at MkDocs build time unless MKDOCS_NIGHTLY_RELEASE_OVERRIDE is set |
| http | POST | GitHub | https://api.github.com/repos/ClementTsang/choco-bottom/dispatches | .github/workflows/post_release.yml | .github/workflows/post_release.yml:77 | triggers Chocolatey package repository update after a GitHub release is published |
| cli_api |  | GitHub |  | .github/workflows/deployment.yml | .github/workflows/deployment.yml:140 | creates draft stable release with gh release create; nightly.yml:141 does the same for nightly prereleases |
| github_action |  | SignPath |  | .github/workflows/build_releases.yml | .github/workflows/build_releases.yml:271 | submits unsigned Windows btm.exe artifacts for code signing |
| github_action |  | Codecov |  | .github/workflows/coverage.yml | .github/workflows/coverage.yml:87 | uploads lcov.info coverage reports |
| cli_api |  | crates.io |  | .github/workflows/post_release.yml | .github/workflows/post_release.yml:98 | publishes the bottom crate with cargo publish |
| github_action |  | Github Pages | https://bottom.pages.dev | .github/workflows/publish_github_pages.yml | .github/workflows/publish_github_pages.yml:44 | deploys built mike/MkDocs site to GitHub Pages |
| tty_query |  | Terminal |  | src/options/config/style.rs | src/options/config/style.rs:153 | queries terminal background color via terminal-colorsaurus to choose light or dark default theme |
| os_signal |  | Host operating system |  | src/utils/process_killer.rs::kill_process_given_pid | src/utils/process_killer.rs:66 | sends chosen POSIX signal with libc::kill on Unix or terminates via Win32 TerminateProcess (src/utils/process_killer.rs:32) |

## 12. Stores

| store | kind | declared_in | path_note | writes | reads |
| --- | --- | --- | --- | --- | --- |
| bottom.toml | filesystem | src/options.rs:147 | $XDG_CONFIG_HOME/bottom/bottom.toml, legacy ~/.config/bottom/bottom.toml, platform dirs::config_dir()/bottom/bottom.toml, or explicit -C/--config path | src/options.rs:214 | src/options.rs:236 |
| debug.log | filesystem | src/lib.rs:340 | ./debug.log created in current working directory only when compiled with --features logging | src/utils/logging.rs:18 |  |
| DataStore | memory | src/app/data/store.rs:414 | in-memory time-series ring buffers and latest telemetry snapshots owned by App on the main event loop thread | src/app/data/store.rs:462, src/app/data/store.rs:468, src/app/data/store.rs:473 | src/canvas.rs:88 |
| JSON Schema files | filesystem | scripts/schema/nightly.sh:8 | schema/nightly/bottom.json and schema/v*/bottom.json | scripts/schema/nightly.sh:8, scripts/schema/generate.sh:9 | scripts/schema/validator.py:41 |
| Generated completions and manpage | filesystem | build.rs:45 | COMPLETION_DIR (default ./target/tmp/bottom/completion/) and MANPAGE_DIR (default ./target/tmp/bottom/manpage/btm.1), written by build.rs when BTM_GENERATE is set | build.rs:56, build.rs:69 |  |

## 13. Configuration

| name | at | keys | note |
| --- | --- | --- | --- |
| Cargo features of bottom | Cargo.toml:64 | battery, musl_alloc, nvidia, gpu, zfs, deploy, default, logging, generate_schema |  |
| Cargo profiles | Cargo.toml:165 | dev, release, profiling |  |
| Cargo packaging metadata | Cargo.toml:45 | binstall, deb, wix, generate-rpm |  |
| Cargo lints | Cargo.toml:254 | rust, rustdoc, clippy, cargo |  |
| Cargo target config | .cargo/config.toml:1 | target.x86_64-pc-windows-msvc, target.i686-pc-windows-msvc, target.aarch64-pc-windows-gnullvm, registry |  |
| Cross build configuration | Cross.toml:1 | build.env, target.x86_64-unknown-netbsd |  |
| User configuration bottom.toml | src/options/config.rs:1 |  | sections: flags, styles, processes, cpu, disk, disk_io_graph, gpu_graph, memory_graph, network_graph, temperature, temperature_graph, row (layout) |
| MkDocs configuration | docs/mkdocs.yml:1 | site_name, theme, plugins, extra, nav, hooks |  |
| Environment variables read in code and hooks | build.rs:40 | BTM_GENERATE, COMPLETION_DIR, MANPAGE_DIR, BTM_BUILD_RELEASE_CALLER, GITHUB_SHA, NIGHTLY_VERSION, XDG_CONFIG_HOME, MIKE_DOCS_VERSION, MKDOCS_NIGHTLY_RELEASE_OVERRIDE, CARGO_TARGET_*_RUNNER, CROSS_RUNNER |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | shell | env | runner | scope | needs | note | in_daodan | before | surface | evidence | also_in | port | configured_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | bottom |  |  | . | cargo, test, --no-fail-fast, --locked, ${{ matrix.features }}, --target=${{ matrix.info.target }}, --, --nocapture, --quiet | ci | dichiarato | .github/workflows/ci.yml:112 | --no-fail-fast --locked ${{ matrix.features }} --target=${{ matrix.info.target }} | Runs bottom's unit and integration test suites across Linux, macOS, and Windows with --all-features and --no-default-features. | yes | `{"RUST_BACKTRACE": "full"}` | cargo test | unit | `{"tools": [{"name": "Rust toolchain (1.100.1 in CI, rust-version 1.95.0 in Cargo.toml)", "at": ".github/ci/rust_version.txt:1"}]}` | Invoked via ClementTsang/cargo-action with command: test (ci.yml:109-112); on x86_64 Linux and macOS this also runs the PTY-backed TUI integration tests in tests/integration/valid_config_tests/. | not measured |  |  |  |  |  |  |
| tests | bottom |  |  | . | cargo, test, --no-fail-fast, --locked, --target=${{ matrix.info.target }}, --features, generate_schema, --, --nocapture, --quiet | ci | dichiarato | .github/workflows/ci.yml:318 | --no-fail-fast --locked --target=${{ matrix.info.target }} --features generate_schema | Runs bottom's test suite on secondary/cross targets with the generate_schema feature enabled. | yes | `{"RUST_BACKTRACE": "full"}` | cargo test | unit |  |  | not measured |  |  |  |  |  |  |
| tests | bottom |  | .github/actions/test-bsd-target/action.yml:28 | . | cargo, test, --no-fail-fast, --locked, --features, generate_schema, --, --nocapture, --quiet | ci | dichiarato | scripts/ci/bsd_tests.sh:22 | cargo test --no-fail-fast --locked --features generate_schema -- --nocapture --quiet | Runs bottom's tests inside the FreeBSD CI VM. |  |  | cargo test | unit |  |  | not measured |  |  |  |  |  |  |
| tests | bottom |  | .github/actions/test-bsd-target/action.yml:71 | . | cargo, test, --no-fail-fast, --locked, --no-default-features, --, --nocapture, --quiet, --skip, test_data_collection | ci | dichiarato | scripts/ci/bsd_tests.sh:30 | cargo test --no-fail-fast --locked --no-default-features -- --nocapture --quiet --skip test_data_collection | Runs bottom's tests inside the NetBSD CI VM without default features and skipping test_data_collection. |  |  | cargo test | unit |  |  | not measured |  |  |  |  |  |  |
| tests | bottom |  |  | . | cargo, llvm-cov, --all-features, --workspace, --lcov, --output-path, lcov.info, --locked, --target=${{ matrix.info.target }} | ci | dichiarato | .github/workflows/coverage.yml:81 | cargo llvm-cov --all-features --workspace --lcov --output-path lcov.info | Runs all tests with LLVM source-based code coverage and writes lcov.info for Codecov. | yes |  | cargo llvm-cov | unit |  |  | not measured | `[{"root": ".", "argv": ["cargo", "install", "cargo-llvm-cov", "--version", "0.8.6", "--locked"], "declared_in": ".github/workflows/coverage.yml:78"}]` |  |  |  |  |  |
| tests | bottom | Terminal UI |  | . | cargo, test, --test, integration | convention | dichiarato | Cargo.toml:151 | portable-pty = "0.9.0" | Runs the integration test binary, including portable-pty tests that spawn the btm TUI inside a pseudoterminal on x86_64 Linux and macOS. |  |  | cargo test | ui | `{"tools": [{"name": "Rust toolchain with Cargo (rust-version 1.95.0)", "at": "Cargo.toml:43"}]}` |  | not measured |  | tui | tests/integration/valid_config_tests/linux_general.rs:12 |  |  |  |
| tests | scripts/schema |  |  | . | python3, scripts/schema/validator.py, -s, ./schema/nightly/bottom.json, -f, ./sample_configs/default_config.toml | ci | dichiarato | .github/workflows/validate_schema.yml:58 | python3 scripts/schema/validator.py -s ./schema/nightly/bottom.json -f ./sample_configs/default_config.toml | Validates sample_configs/default_config.toml against schema/nightly/bottom.json using jsonschema-rs. |  |  | python3 | integration | `{"tools": [{"name": "Python 3.12", "at": ".github/workflows/validate_schema.yml:51"}]}` | validate_schema.yml:59-64 also validate the uncommented default_config.toml, sample_configs/demo_config.toml, and scripts/schema/bad_file.toml with --should_fail. | not measured | `[{"root": ".", "argv": ["pip", "install", "-r", "scripts/schema/requirements.txt"], "declared_in": ".github/workflows/validate_schema.yml:54"}]` |  |  |  |  |  |
| starts | bottom | Terminal UI |  | . | btm | project | dichiarato | desktop/bottom.desktop:6 | Exec=btm | Launches the installed btm TUI system monitor from the desktop entry. |  |  |  |  | `{"files": [{"name": "installed btm binary in PATH", "at": "Cargo.toml:60"}], "tools": [{"name": "interactive terminal emulator", "at": "desktop/bottom.desktop:7"}]}` |  | not measured |  | tui |  |  |  |  |
| starts | schema_gen |  |  | . | cargo, run, --manifest-path, scripts/schema_gen/Cargo.toml | project | dichiarato | scripts/schema/nightly.sh:8 | CARGO_TARGET_DIR="./target" cargo run --manifest-path scripts/schema_gen/Cargo.toml | Builds and runs schema_gen to emit the JSON Schema for bottom.toml to stdout (redirected by nightly.sh and generate.sh into schema/). |  | `{"CARGO_TARGET_DIR": "./target"}` |  |  | `{"tools": [{"name": "Rust toolchain with Cargo", "at": "scripts/schema_gen/Cargo.toml:4"}]}` |  | not measured |  |  |  | scripts/schema/generate.sh:9 |  |  |
| starts | docs | MkDocs site | docs/serve.sh:1 | docs | $VENV_PATH/bin/mkdocs, serve | project | dichiarato | docs/serve.sh:14 | $VENV_PATH/bin/mkdocs serve; | Starts the local MkDocs live-reloading documentation server. | yes |  |  |  | `{"tools": [{"name": "Python 3 with venv and pip", "at": "docs/serve.sh:10"}]}` | docs/serve.sh creates .venv, installs requirements.txt, and runs mkdocs serve; docs/mike.sh:17 runs $VENV_PATH/bin/mike serve for versioned previews. | not measured | `[{"root": "docs", "argv": ["pip", "install", "-r", "requirements.txt"], "declared_in": "docs/serve.sh:13"}]` | web |  |  |  | docs/mkdocs.yml:2 |
| builds | bottom |  |  | . | cargo, build, --release, --locked, --features, deploy, --target, ${{ matrix.info.target }} | ci | dichiarato | .github/workflows/build_releases.yml:490 | args: --release --locked --features deploy --target ${{ matrix.info.target }} | Builds the release btm binary with deploy features and triggers build.rs generation of shell completions and btm.1 manpage. | yes | `{"BTM_GENERATE": "true"}` |  |  | `{"env": [{"name": "COMPLETION_DIR", "at": ".github/workflows/build_releases.yml:29"}, {"name": "MANPAGE_DIR", "at": ".github/workflows/build_releases.yml:30"}, {"name": "BTM_BUILD_RELEASE_CALLER", "at": ".github/workflows/build_releases.yml:487"}], "tools": [{"name": "Rust toolchain (1.100.1 in CI)", "at": ".github/ci/rust_version.txt:1"}]}` | Invoked via ClementTsang/cargo-action (optionally via cross for musl/cross targets). | not measured |  |  |  | .github/workflows/build_releases.yml:605 |  |  |
| builds | bottom |  |  | . | cargo, wix, --toolset, modern, --target, ${{ matrix.info.target }}, --nocapture | ci | dichiarato | .github/workflows/build_releases.yml:405 | cargo wix --toolset modern --target ${{ matrix.info.target }} --nocapture | Builds the Windows MSI installer from wix/main.wxs using WiX 4 and cargo-wix. | yes | `{"BTM_GENERATE": "true"}` |  |  |  |  | not measured | `[{"root": ".", "argv": ["dotnet", "tool", "install", "--global", "wix", "--version", "4.0.6"], "declared_in": ".github/workflows/build_releases.yml:377"}, {"root": ".", "argv": ["wix", "extension", "add", "--global", "WixToolset.UI.wixext/4.0.6"], "declared_in": ".github/workflows/build_releases.yml:379"}, {"root": ".", "argv": ["cargo", "install", "cargo-wix", "--git", "https://github.com/volks73/cargo-wix", "--rev", "9a8ed9486637e1fb839f209730eda6c95fd12d88", "--locked"], "declared_in": ".github/workflows/build_releases.yml:398"}]` |  |  |  |  | wix/main.wxs:40 |
| builds | bottom |  |  | . | cargo, deb, --no-build, --target, ${{ matrix.info.target }} | ci | dichiarato | .github/workflows/build_releases.yml:510 | cargo deb --no-build --target ${{ matrix.info.target }} | Packages the prebuilt Linux btm binary, manpage, completions, desktop entry, and icon into a .deb package. | yes | `{"BTM_GENERATE": "true"}` |  |  |  |  | not measured | `[{"root": ".", "argv": ["cargo", "install", "cargo-deb", "--version", "3.5.0", "--locked"], "declared_in": ".github/workflows/build_releases.yml:509"}]` |  |  |  |  | Cargo.toml:180 |
| builds | bottom |  |  | . | cargo, generate-rpm, --target, ${{ matrix.info.target }} | ci | dichiarato | .github/workflows/build_releases.yml:623 | cargo generate-rpm --target ${{ matrix.info.target }} | Packages the prebuilt Linux btm binary and assets into an .rpm package. | yes | `{"BTM_GENERATE": "true"}` |  |  |  |  | not measured | `[{"root": ".", "argv": ["cargo", "install", "cargo-generate-rpm", "--version", "0.20.0", "--locked"], "declared_in": ".github/workflows/build_releases.yml:622"}]` |  |  |  |  | Cargo.toml:242 |
| builds | bottom |  |  | . | cargo, install, --path, ., --locked | ci | dichiarato | .github/workflows/build_releases.yml:715 | cargo install --path . --locked | Verifies local locked installation of the bottom crate across Linux, macOS, and Windows. |  |  |  |  |  | build_releases.yml:722 also verifies unlocked cargo install --path . | not measured |  |  |  |  |  |  |
| builds | bottom |  |  | . | python, ./scripts/windows/choco/choco_packager.py, ./release/bottom_x86_64-pc-windows-msvc.zip, ${RELEASE_VERSION}, ./scripts/windows/choco/bottom.nuspec.template, ./scripts/windows/choco/chocolateyinstall.ps1.template, bottom.nuspec, tools/chocolateyinstall.ps1, tools/ | ci | dichiarato | .github/workflows/deployment.yml:87 | python "./scripts/windows/choco/choco_packager.py" | Generates Chocolatey bottom.nuspec and chocolateyinstall.ps1 files with the SHA-1 checksum of the Windows release zip. | yes |  |  |  |  |  | not measured |  |  |  |  |  |  |
| builds | docs |  |  | docs | mkdocs, build | ci | dichiarato | .github/workflows/test_docs.yml:50 | mkdocs build | Builds the static MkDocs Material documentation site and runs the nightly_banner and nightly_redirect hooks. |  |  |  |  |  |  | not measured | `[{"root": ".", "argv": ["pip", "install", "-r", "docs/requirements.txt"], "declared_in": ".github/workflows/test_docs.yml:45"}]` |  |  |  |  | docs/mkdocs.yml:2 |
| prepares | bottom |  |  | . | ./scripts/ci/setup_windows_gnullvm.ps1 | ci | dichiarato | .github/workflows/build_releases.yml:187 | run: ./scripts/ci/setup_windows_gnullvm.ps1 | Installs the MSYS2 CLANGARM64 toolchain needed for aarch64-pc-windows-gnullvm builds. |  |  |  |  |  |  | not measured |  |  |  | .github/workflows/build_releases.yml:372 |  |  |
| prepares | bottom |  |  | . | dotnet, tool, install, --global, wix, --version, 4.0.6 | ci | dichiarato | .github/workflows/build_releases.yml:377 | dotnet tool install --global wix --version 4.0.6 | Installs WiX Toolset 4.0.6 on Windows CI runners before building MSI installers. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |
| prepares | bottom |  |  | . | wix, extension, add, --global, WixToolset.UI.wixext/4.0.6 | ci | dichiarato | .github/workflows/build_releases.yml:379 | wix extension add --global WixToolset.UI.wixext/4.0.6 | Installs the WiX UI extension required by wix/main.wxs. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |
| prepares | bottom |  |  | . | cargo, install, cargo-wix, --git, https://github.com/volks73/cargo-wix, --rev, 9a8ed9486637e1fb839f209730eda6c95fd12d88, --locked | ci | dichiarato | .github/workflows/build_releases.yml:398 | cargo install cargo-wix --git https://github.com/volks73/cargo-wix | Installs a pinned cargo-wix revision for WiX 4 MSI packaging. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |
| prepares | bottom |  |  | . | cargo, install, cargo-deb, --version, 3.5.0, --locked | ci | dichiarato | .github/workflows/build_releases.yml:509 | cargo install cargo-deb --version 3.5.0 --locked | Installs cargo-deb 3.5.0 for Debian packaging. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |
| prepares | bottom |  |  | . | cargo, install, cargo-generate-rpm, --version, 0.20.0, --locked | ci | dichiarato | .github/workflows/build_releases.yml:622 | cargo install cargo-generate-rpm --version 0.20.0 --locked | Installs cargo-generate-rpm 0.20.0 for RPM packaging. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |
| prepares | bottom |  |  | . | cargo, install, cargo-llvm-cov, --version, 0.8.6, --locked | ci | dichiarato | .github/workflows/coverage.yml:78 | cargo install cargo-llvm-cov --version 0.8.6 --locked | Installs cargo-llvm-cov 0.8.6 for coverage runs. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |
| prepares | docs |  |  | . | pip, install, -r, docs/requirements.txt | ci | dichiarato | .github/workflows/test_docs.yml:45 | run: pip install -r docs/requirements.txt | Installs MkDocs, Material for MkDocs, mike, and documentation plugins in CI. |  |  |  |  |  |  | not measured |  |  |  | .github/workflows/docs.yml:50 |  |  |
| prepares | docs |  | docs/serve.sh:1 | docs | pip, install, -r, requirements.txt | project | dichiarato | docs/serve.sh:13 | pip install -r requirements.txt; | Installs MkDocs Python dependencies inside docs/.venv before serving docs locally. |  |  |  |  |  |  | not measured |  |  |  | docs/mike.sh:16 |  |  |
| prepares | scripts/schema |  |  | . | pip, install, -r, scripts/schema/requirements.txt | ci | dichiarato | .github/workflows/validate_schema.yml:54 | run: pip install -r scripts/schema/requirements.txt | Installs jsonschema-rs for validating bottom.toml configs against JSON Schemas. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | rests_on | needs | note | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | bottom | Terminal UI | . | cargo, run, --bin, btm | proposal | proposto | Builds and launches the btm TUI system monitor from the repository root. | No project script launches btm directly from a source checkout (desktop/bottom.desktop runs an installed binary); Cargo.toml defines the btm binary at src/bin/main.rs calling start_bottom. | tui | Cargo.toml:60, src/bin/main.rs:5, src/lib.rs:332 | `{"tools": [{"name": "Rust toolchain with Cargo (rust-version 1.95.0)", "at": "Cargo.toml:43"}, {"name": "interactive terminal emulator", "at": "src/lib.rs:125"}]}` | Interactive TUI program: listens on no network port. Automatically creates bottom.toml if absent. | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BTM_GENERATE | When non-empty during cargo build, instructs build.rs to emit shell completion scripts and the btm.1 manpage. | no | bottom | builds | build.rs:42, Cross.toml:2 | no |  | `[{"where": "ci", "at": ".github/workflows/build_releases.yml:232", "how": "literal"}, {"where": "ci", "at": ".github/workflows/build_releases.yml:403", "how": "literal"}]` | build-time generation of shell completions and btm.1 manpage |
| COMPLETION_DIR | Compile-time output directory where build.rs writes generated shell completions (defaults to ./target/tmp/bottom/completion/). | no | bottom | builds | build.rs:45 | no | build.rs:45 | `[{"where": "ci", "at": ".github/workflows/ci.yml:26", "how": "literal"}, {"where": "ci", "at": ".github/workflows/build_releases.yml:29", "how": "literal"}]` | custom output directory for generated shell completions |
| MANPAGE_DIR | Compile-time output directory where build.rs writes btm.1 (defaults to ./target/tmp/bottom/manpage/). | no | bottom | builds | build.rs:46 | no | build.rs:46 | `[{"where": "ci", "at": ".github/workflows/ci.yml:27", "how": "literal"}, {"where": "ci", "at": ".github/workflows/build_releases.yml:30", "how": "literal"}]` | custom output directory for generated manpage |
| BTM_BUILD_RELEASE_CALLER | When set to "ci", build.rs sets cargo:rustc-env=NIGHTLY_VERSION using GITHUB_SHA or git rev-parse. | no | bottom | builds, release | build.rs:90 | no |  | `[{"where": "ci", "at": ".github/workflows/build_releases.yml:233", "how": "variable"}, {"where": "ci", "at": ".github/workflows/build_releases.yml:487", "how": "variable"}, {"where": "ci", "at": ".github/workflows/build_releases.yml:600", "how": "variable"}]` | nightly version string embedding in CI release builds |
| NIGHTLY_VERSION | Compile-time version string emitted by build.rs to override CARGO_PKG_VERSION in nightly builds. | no | bottom | builds, starts | src/options/args.rs:27 | no | src/options/args.rs:29 | `[{"where": "script", "at": "build.rs:84", "how": "reference"}]` | nightly version banner in btm --version |
| XDG_CONFIG_HOME | Overrides the base configuration directory for locating bottom/bottom.toml (read via dirs on Linux and explicitly on macOS). | no | bottom | starts | src/options.rs:185 | no |  |  | custom configuration directory lookup on macOS and Linux |
| CROSS_RUNNER | Detects cross qemu-user execution in tests/integration/util.rs so binary tests invoke the target QEMU wrapper. | no | bottom | tests | tests/integration/util.rs:55 | no |  |  | QEMU user-mode execution of integration tests under cross |
| MIKE_DOCS_VERSION | Set by mike during versioned builds; enables the nightly banner in docs/hooks/nightly_banner.py when equal to "nightly". | no | docs | builds, release | docs/hooks/nightly_banner.py:12 | no |  |  | nightly warning banner on documentation pages |
| MKDOCS_NIGHTLY_RELEASE_OVERRIDE | Overrides the GitHub Releases API lookup in docs/hooks/nightly_redirect.py with an explicit nightly tag name. | no | docs | builds | docs/hooks/nightly_redirect.py:16 | no |  |  | offline override of the nightly release redirect tag |
| CARGO_TARGET_DIR | Points scripts/schema_gen builds to the repository root ./target directory. | no | schema_gen | starts, builds | scripts/schema/nightly.sh:8, scripts/schema/generate.sh:9 | no |  | `[{"where": "script", "at": "scripts/schema/nightly.sh:8", "how": "literal"}, {"where": "script", "at": "scripts/schema/generate.sh:9", "how": "literal"}]` | sharing the root Cargo target directory when building schema_gen |
| RUST_BACKTRACE | Enables backtraces on panics during CI test and release runs. | no | bottom | tests, builds | .github/workflows/ci.yml:22, .github/workflows/build_releases.yml:25, Cross.toml:2 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:22", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:116", "how": "literal"}, {"where": "ci", "at": ".github/workflows/build_releases.yml:25", "how": "literal"}]` | Rust panic backtraces in CI logs |
| CARGO_INCREMENTAL | Set to 0 in CI workflows to disable Cargo incremental compilation. | no | bottom | tests, builds | .github/workflows/ci.yml:23, .github/workflows/coverage.yml:18, .github/workflows/build_releases.yml:26 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:23", "how": "literal"}]` | disabling incremental compilation in CI |
| CARGO_PROFILE_DEV_DEBUG | Set to 0 in CI workflows to omit debug symbols from dev profile test builds. | no | bottom | tests, builds | .github/workflows/ci.yml:24, .github/workflows/build_releases.yml:27 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:24", "how": "literal"}]` | disabling debug info in CI dev builds for faster compilation |
| CARGO_HUSKY_DONT_INSTALL_HOOKS | Disables cargo-husky git hook installation on CI runners. | no | bottom | tests, builds | .github/workflows/ci.yml:25, .github/workflows/coverage.yml:19, .github/workflows/build_releases.yml:28 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:25", "how": "literal"}]` | skipping git hook installation in CI |
| CROSS_VERSION | Pins the git revision of cross-rs/cross used by ClementTsang/cargo-action. | no | bottom | tests, builds | .github/workflows/ci.yml:28, .github/workflows/build_releases.yml:31 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:28", "how": "literal"}, {"where": "ci", "at": ".github/workflows/build_releases.yml:31", "how": "literal"}]` | pinned cross revision for cross-compilation jobs |
| GITHUB_TOKEN | GitHub Actions token authenticating gh release create/edit/delete in stable and nightly release workflows. | yes |  | release | .github/workflows/deployment.yml:142, .github/workflows/nightly.yml:143 | yes |  | `[{"where": "ci", "at": ".github/workflows/deployment.yml:142", "how": "secret"}, {"where": "ci", "at": ".github/workflows/nightly.yml:143", "how": "secret"}]` |  |
| CARGO_REGISTRY_TOKEN | Short-lived crates.io OIDC publishing token from rust-lang/crates-io-auth-action (steps.auth.outputs.token) passed to cargo publish in post_release.yml. | yes | bottom | release | .github/workflows/post_release.yml:100 | yes |  | `[{"where": "ci", "at": ".github/workflows/post_release.yml:100", "how": "reference"}]` |  |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| demos/ is not owned by a runtime or CI node | demos/demo.tape and demos/demo.gif are VHS promotional recording assets for the README, not part of the application or release builds |
| top-level repository metadata and Markdown files (README.md, CHANGELOG.md, CONTRIBUTING.md, AI_POLICY.md, LICENSE, .gitignore, .all-contributorsrc, .markdownlint.json) are not owned by a node | documentation, licensing, and repository linting metadata only |
| platform-specific telemetry sub-collectors (Linux /proc and /sys, macOS IOKit/sysctl, Windows Win32, FreeBSD sysctl, NVIDIA NVML, AMD/Intel DRM, starship-battery) are grouped into the single Telemetry collector node | all platform collectors sit behind DataCollector::update_data (src/collection.rs:442) and feed the same BottomEvent::Update channel; splitting every OS/hardware backend into separate nodes would duplicate the same collection flow |
| individual TUI widget types (CPU, memory, network, disk, disk I/O, temperature table/graph, GPU, battery, process table) and dialogs (help, command, kill) are grouped inside Terminal UI | all widgets and dialogs are rendered within the single full-screen Ratatui alternate-screen canvas by Painter::draw_data (src/canvas.rs:88) |
| Windows TerminateProcess path is not drawn as a separate flow from Unix libc::kill | ProcessKillDialog::on_enter dispatches to process_killer::kill_process_given_pid on both platforms (src/canvas/dialogs/process_kill_dialog.rs:253 and :271); the flow cites the Unix path |

### Of the graph

| what | why |
| --- | --- |
| no HTTP server routes | bottom is a native terminal TUI application (btm) and docs/ is a static MkDocs site; entry points are CLI flags, terminal input events, timers, OS signals, and MkDocs build hooks |
| unit test modules beyond the 16 largest/representative src/ modules are not listed individually in entry_points.test | 59 Rust source files in src/ (322 unit tests) and 4 integration test files in tests/ (71 integration tests; tests/integration/layout_movement_tests.rs:2 is commented out) contain 393 active #[test] functions across 63 files; entry_points.test enumerates all 4 active integration test files and the 16 largest or key unit test modules |
| build.rs includes src/options/args.rs directly via #[path] | build.rs:7 reuses src/options/args.rs at compile time to build clap completions and manpage without duplicating CLI definitions |
| platform-conditional OS collectors are compiled selectively per target_os | src/collection/ gates Linux (/proc, /sys, DRM), macOS (IOKit, sysctl), Windows (Win32), and FreeBSD (sysctl) modules with #[cfg(target_os = ...)] |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | bottom has no user login or authentication | btm is a local terminal system monitor and docs/ is a public static documentation site; credentials exist only in CI release/coverage/signing workflows. | no_login |
| schema_gen | schema_gen has no tests of its own | scripts/schema_gen/src/main.rs contains no #[test] functions or tests/ directory; generated schemas are validated instead by scripts/schema/validator.py. | no_tests |
| docs | docs has no automated test suite | docs/ contains MkDocs content and two small hooks with no pytest/unittest files; CI checks only mkdocs build (.github/workflows/test_docs.yml:50). | no_tests |
| docs | MkDocs site has no browser UI tests | No Playwright, Cypress, or Selenium tests exist for the static documentation site. | no_ui_tests |
| scripts/schema | scripts/schema is not started as a persistent service | scripts/schema/validator.py is a one-shot CLI validation script invoked by CI (.github/workflows/validate_schema.yml:58). | not_started |
| bottom | no debug launcher or attach command declared for bottom | No .vscode/launch.json or debugger script is committed, and Rust has no runtime attach flag convention like node --inspect (the logging Cargo feature writes debug.log for diagnostics). | no_debug |
| schema_gen | no debug command for schema_gen | One-shot Rust CLI code generator with no debugger configuration. | no_debug |
| docs | no debug command for docs | Static MkDocs site with no debugger configuration. | no_debug |
| scripts/schema | no debug command for scripts/schema | One-shot validation script with no debugger configuration. | no_debug |
| docs | local port of mkdocs serve and mike serve is not declared | docs/serve.sh:14 and docs/mike.sh:17 run mkdocs/mike serve without -a/--dev-addr, relying on MkDocs' built-in default port. | port_not_declared |
| bottom | format, lint, security audit, release publication, and git hook commands | cargo fmt --all -- --check (.github/workflows/ci.yml:105, scripts/hooks/pre-push:8) checks formatting; cargo clippy (.github/workflows/ci.yml:121, scripts/hooks/pre-push:11) lints; rustsec/audit-check (.github/workflows/audit.yml:44) and zizmor (.github/workflows/zizmor.yml:40) audit dependencies and workflows; gh release create/edit/delete (.github/workflows/deployment.yml:140, nightly.yml:141), curl choco-bottom dispatch (post_release.yml:77), and cargo publish (post_release.yml:98) perform release publication. | other_kind |
| docs | versioned documentation deployment commands | mike deploy --push (.github/workflows/docs.yml:59, :61, :63) and actions/deploy-pages (.github/workflows/publish_github_pages.yml:44) publish docs to GitHub Pages. | other_kind |
|  | no separate whole-system start beyond starting btm | bottom is a single interactive TUI binary; docs and schema_gen are auxiliary developer tools, not runtime services composed with btm. | not_established |
| bottom | Cargo/GitHub built-in env vars and action-input tokens are excluded from environment | CARGO_PKG_VERSION, CARGO_BIN_EXE_btm, and GITHUB_SHA are supplied by Cargo or GitHub Actions automatically, while Codecov, SignPath, and choco-bottom dispatch tokens are passed as masked GitHub Actions secrets/inputs rather than user-configured runtime env vars. | not_established |
