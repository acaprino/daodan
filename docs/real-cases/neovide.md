# Neovide (`neovide`)

Written by `python tests/references/case_pages.py` from the references in `examples/neovide/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/neovide/neovide |
| commit | 89ef6d59254cd546e7f12ddf7ef75fe74575d095 |
| licence | MIT |
| why | Rust desktop GUI for Neovim with a separate settings derive crate, embedded process lifecycle and redraw RPC, and a cross-platform desktop build and test matrix. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 10 |
| flows | 3 |
| flow steps | 10 |
| modules | 2 |
| entry points | 3 |
| routes joined to callers | 0 |
| external calls | 2 |
| stores | 0 |
| declared commands | 11 |
| proposed commands | 0 |
| environment variables | 1 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | members | proof | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Neovide | altro |  |  | GPU-accelerated GUI client for Neovim. | . | `[{"at": "src/window/application/mod.rs:214", "has": "run_app(self)"}]` |  |  |  |  |
| Editor user | attore | external |  | Starts a graphical editor session. |  | `[{"at": "src/main.rs:169", "has": "application.run(event_loop)"}]` |  |  |  |  |
| Neovide window | applicazione |  | Neovide | Runs the winit desktop event loop and opens an editor window. | src/main.rs, src/window | `[{"at": "src/window/application/mod.rs:214", "has": "run_app(self)"}]` |  |  |  |  |
| Neovim RPC bridge | funzionalità |  | Neovide window | Launches or connects to Neovim, attaches its UI and processes messagepack RPC. | src/bridge | `[{"at": "src/bridge/mod.rs:336", "has": ".ui_attach("}]` |  |  |  |  |
| Embedded Neovim | servizio o API | external |  | Executes the editor core and sends redraw events through its embedded RPC channel. |  | `[{"at": "src/bridge/session.rs:389", "has": "spawn()?"}]` | provider | editor core | local child process and stdio RPC |  |
| Editor renderer | funzionalità |  | Neovide window | Processes editor events and draws window frames. | src/editor, src/renderer | `[{"at": "src/window/application/mod.rs:495", "has": "draw_frame(window_id, last_dt)"}]` |  |  |  |  |
| Desktop display | dispositivo | external |  | Displays graphical frames for the desktop session. |  | `[{"at": "src/window/application/mod.rs:495", "has": "draw_frame(window_id, last_dt)"}]` |  |  |  |  |
| Settings derive macro | altro |  | Neovide | Provides a procedural derive for Neovide settings. | neovide-derive | `[{"at": "neovide-derive/src/lib.rs:23", "has": "proc_macro_derive(SettingGroup"}]` |  |  |  |  |
| Github Actions | servizio o API | external |  | Runs workflow jobs on GitHub runners. |  | `[{"at": ".github/workflows/build.yml:88", "has": "cargo nextest run --profile ci"}]` | provider | continuous integration | repository events | github.actions |
| Build and test workflow | altro |  | Neovide | Declares a test matrix and desktop release builds. | .github/workflows/build.yml, .config/nextest.toml | `[{"at": ".github/workflows/build.yml:88", "has": "cargo nextest run --profile ci"}]` |  |  |  |  |

## 4. Flows

### Open an embedded editor session

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Editor user, Neovide window, Neovim RPC bridge, Embedded Neovim, Editor renderer, Desktop display |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Editor user | Starts the editor in a desktop session. |

**Effects**

| node | what |
| --- | --- |
| Desktop display | Displays the embedded Neovim editor. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Editor user | Neovide window | Desktop editor starts | attiva | src/main.rs:169 | application.run(event_loop) |
| 2 | Neovide window | Neovim RPC bridge | Initial Neovim session | chiama | src/window/wrapper/mod.rs:391 | runtime.launch( |
| 3 | Neovim RPC bridge | Embedded Neovim | Piped Neovim child | attiva | src/bridge/session.rs:389 | spawn()? |
| 4 | Neovim RPC bridge | Embedded Neovim | Attach graphical UI using RPC | chiama | src/bridge/mod.rs:336 | .ui_attach( |
| 5 | Embedded Neovim | Neovim RPC bridge | Neovim redraw notifications | trasferisce | src/bridge/handler.rs:321 | parse_redraw_event(events) |
| 6 | Neovim RPC bridge | Editor renderer | Parsed editor redraw events | trasferisce | src/bridge/handler.rs:341 | redraw_event_sender.send(parsed_event) |
| 7 | Editor renderer | Desktop display | Rendered desktop frame | scrive | src/window/application/mod.rs:495 | draw_frame(window_id, last_dt) |

### Report Neovim exit

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Embedded Neovim, Neovim RPC bridge, Neovide window |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Embedded Neovim | The Neovim session ends. |

**Effects**

| node | what |
| --- | --- |
| Neovide window | The window event loop receives the exit event for the affected route. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Embedded Neovim | Neovim RPC bridge | Session termination | trasferisce | src/bridge/mod.rs:376 | UserEvent::NeovimExited |
| 2 | Neovim RPC bridge | Neovide window | Route-specific Neovim exit event | chiama | src/bridge/mod.rs:376 | UserEvent::NeovimExited |

### Run the desktop test matrix

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Github Actions, Build and test workflow |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Github Actions | The GitHub workflow starts its test job. |

**Effects**

| node | what |
| --- | --- |
| Build and test workflow | Tests run across the declared desktop platforms and toolchains. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Build and test workflow | Nextest CI profile | attiva | .github/workflows/build.yml:88 | cargo nextest run --profile ci |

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
| neovide | . | Cargo.toml |
| neovide-derive | neovide-derive | neovide-derive/Cargo.toml |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| neovide | module | app | desktop | yes | . | cargo | Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "nightly-2026-10-18", "declared_in": "rust-toolchain.toml:2"}, {"tool": "rust", "version": "stable", "declared_in": ".github/workflows/build.yml:161"}]` | Rust, winit, Skia, Tokio, nvim-rs | Neovide, a graphical user interface for Neovim rendered with Skia in a winit window. |
| neovide-derive | module | plugin |  | no | neovide-derive | cargo | neovide-derive/Cargo.toml | Cargo.lock | rust |  | Rust, procedural macros, syn | Derive macros for the settings of the Neovide GUI. |

## 7. Edges between modules

| kind | from | to | at | via |
| --- | --- | --- | --- | --- |
| dependency | neovide | neovide-derive | Cargo.toml:69 | depends_on |

## 8. External services and projects

| name | type | declared_in | registry |
| --- | --- | --- | --- |
| Embedded Neovim | servizio o API | src/bridge/session.rs:389 |  |
| Github Actions | servizio o API | .github/workflows/build.yml:88 | github.actions |

## 9. Entry points

### desktop

| module | symbol | at |
| --- | --- | --- |
| neovide | src/main.rs::main | src/main.rs:99 |

### test

| module | symbol | at |
| --- | --- | --- |
| neovide | src/bridge/session.rs::ui_detach_finishes_session_without_eof | src/bridge/session.rs:606 |

### macro

| module | symbol | at |
| --- | --- | --- |
| neovide-derive | neovide-derive/src/lib.rs::setting_group | neovide-derive/src/lib.rs:24 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| kind | to | what | caller | at |
| --- | --- | --- | --- | --- |
| local subprocess | Embedded Neovim | Opens the embedded editor with piped stdio. | src/bridge/session.rs:366 | src/bridge/session.rs:389 |
| messagepack RPC | Embedded Neovim | Attaches the graphical UI to the Neovim session. | src/bridge/mod.rs:336 | src/bridge/mod.rs:336 |

## 12. Stores

None.

## 13. Configuration

| what | at |
| --- | --- |
| Per-user Neovide TOML configuration. | src/settings/config.rs:28 |
| CI runner JUnit configuration. | .config/nextest.toml:1 |
| Cargo feature flags allow alternative profiling builds. | Cargo.toml:225 |
| The application declares build.rs as its Cargo build script. | Cargo.toml:8 |
| The workspace member is a procedural macro crate. | neovide-derive/Cargo.toml:11 |

## 14. Commands the project declares

| kind | unit | root | argv | source | grade | declared_in | has | what | in_daodan | note | from_docs | runner | scope | surface | interactive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | neovide | . | cargo, binstall, -y, --locked, cargo-nextest | ci | dichiarato | .github/workflows/build.yml:77 | cargo binstall -y --locked cargo-nextest | Installs nextest for the CI test job. | not measured | Requires cargo-binstall, installed by a workflow action. |  |  |  |  |  |
| prepares | neovide | . | cargo, install, --path, . | project | dichiarato | website/docs/installation.md:99 | cargo install --path . | Installs the desktop executable from the local source tree. | not measured | Documented under Mac Source. Requires the Rust toolchain and CMake in that procedure. | yes |  |  |  |  |
| tests | neovide | . | cargo, nextest, run, --profile, ci | ci | dichiarato | .github/workflows/build.yml:88 | cargo nextest run --profile ci | Runs the test suite with the CI nextest profile. | not measured | Windows, macOS and Linux on stable and nightly with Neovim v0.12.0. The Ubuntu step installs Linux build and runtime libraries. Includes tests that exercise real Neovim sessions. |  | cargo nextest | integration |  |  |
| builds | neovide | . | cargo, build, --locked, --release | ci | dichiarato | .github/workflows/build.yml:241 | cargo build --locked --release | Builds the release executable for the Linux workflow runner. | not measured | Stable Rust on Ubuntu 22.04. CI installs platform-specific prerequisites. |  |  |  |  |  |
| builds | neovide | . | cargo, wix, --nocapture, --output, target/release/neovide.msi, --package, neovide | ci | dichiarato | .github/workflows/build.yml:229 | cargo wix --nocapture --output target/release/neovide.msi --package neovide | Builds the Windows executable and MSI installer. | not measured | Requires the Windows toolchain, cargo-wix, LLVM/clang-cl and WiX on the workflow runner. |  |  |  |  |  |
| builds | neovide | . | cargo, build, --locked, --release, --target=x86_64-apple-darwin | ci | dichiarato | .github/workflows/build.yml:235 | cargo build --locked --release --target=x86_64-apple-darwin | Builds a macOS architecture for the universal bundle. | not measured | Requires the matching Apple target on a macOS host. The CI job combines both architectures. |  |  |  |  |  |
| builds | neovide | . | cargo, build, --locked, --release, --target=aarch64-apple-darwin | ci | dichiarato | .github/workflows/build.yml:237 | cargo build --locked --release --target=aarch64-apple-darwin | Builds a macOS architecture for the universal bundle. | not measured | Requires the matching Apple target on a macOS host. The CI job combines both architectures. |  |  |  |  |  |
| builds | neovide | . | cargo, build, --profile, profiling, --features, profiling | project | dichiarato | website/docs/troubleshooting.md:67 | cargo build --profile profiling --features profiling | Builds the application with profiling support. | not measured |  | yes |  |  |  |  |
| starts | neovide | . | cargo, run, --profile, profiling, --features, profiling | project | dichiarato | website/docs/troubleshooting.md:91 | cargo run --profile profiling --features profiling -- | Launches the editor with profiling enabled. | not measured | The docs use an optional Neovide-argument placeholder. Requires a graphical session and Neovim. | yes |  |  | desktop | yes |
| starts | neovide | . | cargo, run | convention | dichiarato | Cargo.toml:2 | name = "neovide" | Builds and opens the editor from source. | not measured | Requires a graphical session and a compatible nvim on PATH or configured with neovim-bin. |  |  |  | desktop | yes |
| builds | neovide-derive | neovide-derive | cargo, build | convention | dichiarato | neovide-derive/Cargo.toml:2 | name = "neovide-derive" | Compiles the procedural macro crate, a compiler plugin used by neovide; it has no tests of its own. | not measured |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | required | read_in | default_in | units |
| --- | --- | --- | --- | --- | --- | --- |
| RUST_BACKTRACE | CI requests full backtraces in the nextest process. | no | no | .github/workflows/build.yml:86 |  | neovide |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Representative embedded session | Neovide can also attach to a separately launched Neovim via --server. Separate packaging paths and advanced session transitions are outside the map. |

### Of the graph

| what | why |
| --- | --- |
| Representative embedded session | Neovide can also attach to a separately launched Neovim via --server. Separate packaging paths and advanced session transitions are outside the map. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| neovide | The local editor session requires no application login. | It starts a local Neovim executable. | no_login |
| neovide | Profiling and target-specific installer packaging are separate from a debugger launch. | The profiling page declares a profiling build. The CI release workflow bundles platform-specific executables. | other_kind |
