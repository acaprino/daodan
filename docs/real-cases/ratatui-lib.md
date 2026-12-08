# Hello World example (`ratatui-lib`)

Written by `python tests/references/case_pages.py` from the references in `examples/ratatui-lib/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/ratatui/ratatui |
| commit | 9ecdde77b658b899a447c076c264f9011df2d8a6 |
| licence | MIT |
| why | Rust terminal UI workspace with a public library, independent backend and widget crates, and runnable examples that exercise rendering and terminal lifecycle. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 9 |
| flows | 3 |
| flow steps | 11 |
| modules | 44 |
| entry points | 4 |
| routes joined to callers | 0 |
| external calls | 2 |
| stores | 0 |
| declared commands | 12 |
| proposed commands | 0 |
| environment variables | 0 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | what | proof | members | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Terminal user | attore | external | Starts an example and can press q to leave. | `[{"at": "examples/apps/hello-world/README.md:8", "has": "cargo run -p hello-world"}]` |  |  |  |  |  |
| Hello World example | applicazione |  | Draws a greeting and checks for q. | `[{"at": "examples/apps/hello-world/src/main.rs:24", "has": "ratatui::run(run)"}]` | examples/apps/hello-world |  |  |  |  |
| Ratatui terminal lifecycle | funzionalità |  | Initializes the default terminal and restores it after the callback. | `[{"at": "ratatui/src/init.rs:327", "has": "run_terminal(init(), f, restore)"}]` | ratatui/src/init.rs |  |  |  |  |
| Core frame renderer | funzionalità |  | Runs frame callbacks and forwards changed cells to the backend. | `[{"at": "ratatui-core/src/terminal/buffers.rs:107", "has": "self.backend.draw(updates)"}]` | ratatui-core/src/terminal |  |  |  |  |
| Paragraph widget | funzionalità |  | Provides the Paragraph widget drawn by the app. | `[{"at": "examples/apps/hello-world/src/main.rs:45", "has": "frame.render_widget("}]` | ratatui-widgets/src |  |  |  |  |
| Crossterm backend | funzionalità |  | Writes changed cells using Crossterm. | `[{"at": "ratatui-crossterm/src/lib.rs:284", "has": "Print(cell.symbol())"}]` | ratatui-crossterm/src |  |  |  |  |
| Interactive terminal | dispositivo | external | Displays output and supplies input events. | `[{"at": "ratatui-crossterm/src/lib.rs:284", "has": "Print(cell.symbol())"}]` |  |  |  |  |  |
| Github Actions | servizio o API | external | Runs workflow tasks on repository events. | `[{"at": ".github/workflows/ci.yml:288", "has": "cargo xtask test-libs"}]` |  | github.actions | provider | continuous integration | repository events |
| Workspace test tasks | altro |  | Defines test and build jobs and dispatches tests through xtask. | `[{"at": ".github/workflows/ci.yml:288", "has": "cargo xtask test-libs"}]` | .github/workflows/ci.yml, xtask |  |  |  |  |

## 4. Flows

### Draw a greeting in the terminal

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Terminal user, Hello World example, Ratatui terminal lifecycle, Core frame renderer, Paragraph widget, Crossterm backend, Interactive terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Terminal user | Starts the Hello World terminal example. |

**Effects**

| node | what |
| --- | --- |
| Interactive terminal | Shows the greeting and quit prompt. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal user | Hello World example | Workspace example command | attiva | examples/apps/hello-world/README.md:8 | cargo run -p hello-world |
| 2 | Hello World example | Ratatui terminal lifecycle | Initialize default terminal and run application callback | chiama | examples/apps/hello-world/src/main.rs:24 | ratatui::run(run) |
| 3 | Hello World example | Core frame renderer | Render callback | chiama | examples/apps/hello-world/src/main.rs:33 | terminal.draw(render) |
| 4 | Hello World example | Paragraph widget | Greeting paragraph rendered into the frame | chiama | examples/apps/hello-world/src/main.rs:45 | frame.render_widget( |
| 5 | Core frame renderer | Crossterm backend | Changed cells | chiama | ratatui-core/src/terminal/buffers.rs:107 | self.backend.draw(updates) |
| 6 | Crossterm backend | Interactive terminal | Terminal cell text and formatting | scrive | ratatui-crossterm/src/lib.rs:284 | Print(cell.symbol()) |

### Quit and restore the terminal

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Terminal user, Interactive terminal, Hello World example, Ratatui terminal lifecycle |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Terminal user | Presses q during the example session. |

**Effects**

| node | what |
| --- | --- |
| Interactive terminal | Restores the terminal settings on return. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal user | Interactive terminal | q key press | attiva | examples/apps/hello-world/src/main.rs:58 | KeyCode::Char('q') |
| 2 | Interactive terminal | Hello World example | Terminal input events | trasferisce | examples/apps/hello-world/src/main.rs:54 | event::poll( |
| 3 | Hello World example | Ratatui terminal lifecycle | The callback returns after breaking the loop | trasferisce | ratatui/src/init.rs:327 | run_terminal(init(), f, restore) |
| 4 | Ratatui terminal lifecycle | Interactive terminal | Leave the alternate screen | scrive | ratatui/src/init.rs:626 | LeaveAlternateScreen |

### Run library tests in CI

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Github Actions, Workspace test tasks |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Github Actions | A repository event starts the library test job. |

**Effects**

| node | what |
| --- | --- |
| Workspace test tasks | Runs the stable toolchain library checks. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Workspace test tasks | Cargo xtask test-libs | attiva | .github/workflows/ci.yml:288 | cargo xtask test-libs |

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
| hello-world | examples/apps/hello-world | examples/apps/hello-world/Cargo.toml |
| ratatui | ratatui | ratatui/Cargo.toml |
| ratatui-core | ratatui-core | ratatui-core/Cargo.toml |
| ratatui-crossterm | ratatui-crossterm | ratatui-crossterm/Cargo.toml |
| ratatui-widgets | ratatui-widgets | ratatui-widgets/Cargo.toml |
| xtask | xtask | xtask/Cargo.toml |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | technologies | runnable | description | toolchains |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| advanced-widget-impl | example | examples/apps/advanced-widget-impl | cargo | examples/apps/advanced-widget-impl/Cargo.toml | Cargo.lock | rust | Rust | no | Example terminal app showing an advanced implementation of Ratatui widgets. |  |
| async-github | example | examples/apps/async-github | cargo | examples/apps/async-github/Cargo.toml | Cargo.lock | rust | Rust | no | Example terminal app that loads GitHub pull requests asynchronously and renders them with Ratatui. |  |
| canvas | example | examples/apps/canvas | cargo | examples/apps/canvas/Cargo.toml | Cargo.lock | rust | Rust | no | Example terminal app demonstrating the Ratatui canvas widget. |  |
| chart | example | examples/apps/chart | cargo | examples/apps/chart/Cargo.toml | Cargo.lock | rust | Rust | no | Example terminal app demonstrating the Ratatui chart widget. |  |
| color-explorer | example | examples/apps/color-explorer | cargo | examples/apps/color-explorer/Cargo.toml | Cargo.lock | rust | Rust | no | Example terminal app that demonstrates how to handle colors in Ratatui. |  |
| colors-rgb | example | examples/apps/colors-rgb | cargo | examples/apps/colors-rgb/Cargo.toml | Cargo.lock | rust | Rust | no | Example terminal app showing the full range of RGB colors the terminal can display. |  |
| constraint-explorer | example | examples/apps/constraint-explorer | cargo | examples/apps/constraint-explorer/Cargo.toml | Cargo.lock | rust | Rust | no | Example terminal app for exploring Ratatui layout constraints interactively. |  |
| constraints | example | examples/apps/constraints | cargo | examples/apps/constraints/Cargo.toml | Cargo.lock | rust | Rust | no | Example terminal app demonstrating Ratatui layout constraints. |  |
| custom-widget | example | examples/apps/custom-widget | cargo | examples/apps/custom-widget/Cargo.toml | Cargo.lock | rust | Rust | no | Example terminal app showing how to write a custom Ratatui widget. |  |
| demo | example | examples/apps/demo | cargo | examples/apps/demo/Cargo.toml | Cargo.lock | rust | Rust | no | The original Ratatui demo terminal app showing many widgets. |  |
| demo2 | example | examples/apps/demo2 | cargo | examples/apps/demo2/Cargo.toml | Cargo.lock | rust | Rust | no | Second Ratatui demo terminal app showcasing widgets and styling. |  |
| flex | example | examples/apps/flex | cargo | examples/apps/flex/Cargo.toml | Cargo.lock | rust | Rust | no | Example terminal app demonstrating Ratatui flex layouts. |  |
| gauge | example | examples/apps/gauge | cargo | examples/apps/gauge/Cargo.toml | Cargo.lock | rust | Rust | no | Example terminal app demonstrating the Ratatui gauge widget. |  |
| hello-world | example | examples/apps/hello-world | cargo | examples/apps/hello-world/Cargo.toml | Cargo.lock | rust | Rust | no | Minimal hello world terminal app built with Ratatui. |  |
| hyperlink | example | examples/apps/hyperlink | cargo | examples/apps/hyperlink/Cargo.toml | Cargo.lock | rust | Rust | no | Example terminal app showing hyperlinks in Ratatui. |  |
| inline | example | examples/apps/inline | cargo | examples/apps/inline/Cargo.toml | Cargo.lock | rust | Rust | no | Example terminal app demonstrating the inline viewport. |  |
| inline-resizable | example | examples/apps/inline-resizable | cargo | examples/apps/inline-resizable/Cargo.toml | Cargo.lock | rust | Rust | no | Example terminal app demonstrating the resizable inline viewport. |  |
| input-form | example | examples/apps/input-form | cargo | examples/apps/input-form/Cargo.toml | Cargo.lock | rust | Rust | no | Example terminal app that demonstrates input form focus handling. |  |
| minimal | example | examples/apps/minimal | cargo | examples/apps/minimal/Cargo.toml | Cargo.lock | rust | Rust | no | A minimal example of a Ratatui application. |  |
| modifiers | example | examples/apps/modifiers | cargo | examples/apps/modifiers/Cargo.toml | Cargo.lock | rust | Rust | no | Example terminal app demonstrating text style modifiers. |  |
| mouse-drawing | example | examples/apps/mouse-drawing | cargo | examples/apps/mouse-drawing/Cargo.toml | Cargo.lock | rust | Rust | no | Example terminal app that draws with mouse events. |  |
| panic | example | examples/apps/panic | cargo | examples/apps/panic/Cargo.toml | Cargo.lock | rust | Rust | no | Example terminal app showing how to restore the terminal on panic. |  |
| popup | example | examples/apps/popup | cargo | examples/apps/popup/Cargo.toml | Cargo.lock | rust | Rust | no | Example terminal app that demonstrates how to handle popups. |  |
| release-header | tooling | examples/apps/release-header | cargo | examples/apps/release-header/Cargo.toml | Cargo.lock | rust | Rust | no | Release helper that renders the terminal banner used in Ratatui's README, docs and release materials. |  |
| scrollbar | example | examples/apps/scrollbar | cargo | examples/apps/scrollbar/Cargo.toml | Cargo.lock | rust | Rust | no | Example terminal app demonstrating the Ratatui scrollbar widget. |  |
| table | example | examples/apps/table | cargo | examples/apps/table/Cargo.toml | Cargo.lock | rust | Rust | no | Example terminal app demonstrating the Ratatui table widget. |  |
| table-detail-tea | example | examples/apps/table-detail-tea | cargo | examples/apps/table-detail-tea/Cargo.toml | Cargo.lock | rust | Rust | no | Example terminal app showing the Elm architecture with a table and a detail view. |  |
| todo-list | example | examples/apps/todo-list | cargo | examples/apps/todo-list/Cargo.toml | Cargo.lock | rust | Rust | no | Example terminal app implementing a todo list with Ratatui. |  |
| tracing | example | examples/apps/tracing | cargo | examples/apps/tracing/Cargo.toml | Cargo.lock | rust | Rust | no | Example terminal app showing how to use tracing with Ratatui. |  |
| user-input | example | examples/apps/user-input | cargo | examples/apps/user-input/Cargo.toml | Cargo.lock | rust | Rust | no | Example terminal app demonstrating text user input. |  |
| volatility-surface | example | examples/apps/volatility-surface | cargo | examples/apps/volatility-surface/Cargo.toml | Cargo.lock | rust | Rust | no | Example terminal app demonstrating 3D perspective projection in the terminal. |  |
| weather | example | examples/apps/weather | cargo | examples/apps/weather/Cargo.toml | Cargo.lock | rust | Rust | no | Example terminal app rendering weather data with the BarChart widget. |  |
| widget-ref-container | example | examples/apps/widget-ref-container | cargo | examples/apps/widget-ref-container/Cargo.toml | Cargo.lock | rust | Rust | no | Example showing how to store heterogeneous widgets in a container with WidgetRef. |  |
| ratatui-state-examples | example | examples/concepts/state | cargo | examples/concepts/state/Cargo.toml | Cargo.lock | rust | Rust | no | Examples of state management patterns in Ratatui applications. |  |
| ratatui | library | ratatui | cargo | ratatui/Cargo.toml | Cargo.lock | rust | Rust | no | Library for building terminal user interfaces in Rust. | `[{"tool": "rust", "version": "1.88.0", "declared_in": "Cargo.toml:29"}]` |
| ratatui-calendar | library | ratatui-calendar | cargo | ratatui-calendar/Cargo.toml | Cargo.lock | rust | Rust | no | A calendar widget for Ratatui terminal user interfaces. |  |
| ratatui-core | library | ratatui-core | cargo | ratatui-core/Cargo.toml | Cargo.lock | rust | Rust | no | Core types and traits of Ratatui shared by widget and backend crates. |  |
| ratatui-crossterm | library | ratatui-crossterm | cargo | ratatui-crossterm/Cargo.toml | Cargo.lock | rust | Rust | no | Crossterm backend for the Ratatui terminal UI library. |  |
| ratatui-macros | library | ratatui-macros | cargo | ratatui-macros/Cargo.toml | Cargo.lock | rust | Rust | no | Macros that simplify building Ratatui layouts and text. |  |
| ratatui-termina | library | ratatui-termina | cargo | ratatui-termina/Cargo.toml | Cargo.lock | rust | Rust | no | Termina backend for the Ratatui terminal UI library. |  |
| ratatui-termion | library | ratatui-termion | cargo | ratatui-termion/Cargo.toml | Cargo.lock | rust | Rust | no | Termion backend for the Ratatui terminal UI library. |  |
| ratatui-termwiz | library | ratatui-termwiz | cargo | ratatui-termwiz/Cargo.toml | Cargo.lock | rust | Rust | no | Termwiz backend for the Ratatui terminal UI library. |  |
| ratatui-widgets | library | ratatui-widgets | cargo | ratatui-widgets/Cargo.toml | Cargo.lock | rust | Rust | no | The built-in widgets of Ratatui. |  |
| xtask | tooling | xtask | cargo | xtask/Cargo.toml | Cargo.lock | rust | Rust | no | Development task runner of the repository for CI, linting, testing and docs. |  |

## 7. Edges between modules

| kind | from | to | at | scopes |
| --- | --- | --- | --- | --- |
| depends_on | advanced-widget-impl | ratatui | examples/apps/advanced-widget-impl/Cargo.toml | runtime |
| depends_on | async-github | ratatui | examples/apps/async-github/Cargo.toml | runtime |
| depends_on | canvas | ratatui | examples/apps/canvas/Cargo.toml | runtime |
| depends_on | chart | ratatui | examples/apps/chart/Cargo.toml | runtime |
| depends_on | color-explorer | ratatui | examples/apps/color-explorer/Cargo.toml | runtime |
| depends_on | colors-rgb | ratatui | examples/apps/colors-rgb/Cargo.toml | runtime |
| depends_on | constraint-explorer | ratatui | examples/apps/constraint-explorer/Cargo.toml | runtime |
| depends_on | constraints | ratatui | examples/apps/constraints/Cargo.toml | runtime |
| depends_on | custom-widget | ratatui | examples/apps/custom-widget/Cargo.toml | runtime |
| depends_on | demo | ratatui | examples/apps/demo/Cargo.toml | runtime |
| depends_on | demo2 | ratatui | examples/apps/demo2/Cargo.toml | runtime |
| depends_on | flex | ratatui | examples/apps/flex/Cargo.toml | runtime |
| depends_on | gauge | ratatui | examples/apps/gauge/Cargo.toml | runtime |
| depends_on | hello-world | ratatui | examples/apps/hello-world/Cargo.toml | runtime |
| depends_on | hyperlink | ratatui | examples/apps/hyperlink/Cargo.toml | runtime |
| depends_on | inline | ratatui | examples/apps/inline/Cargo.toml | runtime |
| depends_on | inline-resizable | ratatui | examples/apps/inline-resizable/Cargo.toml | runtime |
| depends_on | input-form | ratatui | examples/apps/input-form/Cargo.toml | runtime |
| depends_on | minimal | ratatui | examples/apps/minimal/Cargo.toml | runtime |
| depends_on | modifiers | ratatui | examples/apps/modifiers/Cargo.toml | runtime |
| depends_on | mouse-drawing | ratatui | examples/apps/mouse-drawing/Cargo.toml | runtime |
| depends_on | panic | ratatui | examples/apps/panic/Cargo.toml | runtime |
| depends_on | popup | ratatui | examples/apps/popup/Cargo.toml | runtime |
| depends_on | release-header | ratatui | examples/apps/release-header/Cargo.toml | runtime |
| depends_on | scrollbar | ratatui | examples/apps/scrollbar/Cargo.toml | runtime |
| depends_on | table | ratatui | examples/apps/table/Cargo.toml | runtime |
| depends_on | table-detail-tea | ratatui | examples/apps/table-detail-tea/Cargo.toml | runtime |
| depends_on | todo-list | ratatui | examples/apps/todo-list/Cargo.toml | runtime |
| depends_on | tracing | ratatui | examples/apps/tracing/Cargo.toml | runtime |
| depends_on | user-input | ratatui | examples/apps/user-input/Cargo.toml | runtime |
| depends_on | volatility-surface | ratatui | examples/apps/volatility-surface/Cargo.toml | runtime |
| depends_on | weather | ratatui | examples/apps/weather/Cargo.toml | runtime |
| depends_on | widget-ref-container | ratatui | examples/apps/widget-ref-container/Cargo.toml | runtime |
| depends_on | ratatui-state-examples | ratatui | examples/concepts/state/Cargo.toml | runtime |
| depends_on | ratatui | ratatui-calendar | ratatui/Cargo.toml | runtime |
| depends_on | ratatui | ratatui-core | ratatui/Cargo.toml | runtime |
| depends_on | ratatui | ratatui-crossterm | ratatui/Cargo.toml | runtime |
| depends_on | ratatui | ratatui-macros | ratatui/Cargo.toml | runtime |
| depends_on | ratatui | ratatui-termina | ratatui/Cargo.toml | runtime |
| depends_on | ratatui | ratatui-termwiz | ratatui/Cargo.toml | runtime |
| depends_on | ratatui | ratatui-widgets | ratatui/Cargo.toml | runtime |
| depends_on | ratatui | ratatui-termion | ratatui/Cargo.toml | runtime |
| depends_on | ratatui-calendar | ratatui-core | ratatui-calendar/Cargo.toml | runtime |
| depends_on | ratatui-calendar | ratatui-widgets | ratatui-calendar/Cargo.toml | runtime |
| depends_on | ratatui-calendar | ratatui | ratatui-calendar/Cargo.toml | test |
| depends_on | ratatui-crossterm | ratatui-core | ratatui-crossterm/Cargo.toml | runtime |
| depends_on | ratatui-macros | ratatui-core | ratatui-macros/Cargo.toml | runtime |
| depends_on | ratatui-macros | ratatui-widgets | ratatui-macros/Cargo.toml | runtime |
| depends_on | ratatui-termina | ratatui-core | ratatui-termina/Cargo.toml | runtime |
| depends_on | ratatui-termina | ratatui | ratatui-termina/Cargo.toml | test |
| depends_on | ratatui-termion | ratatui-core | ratatui-termion/Cargo.toml | runtime |
| depends_on | ratatui-termwiz | ratatui-core | ratatui-termwiz/Cargo.toml | runtime |
| depends_on | ratatui-termwiz | ratatui | ratatui-termwiz/Cargo.toml | test |
| depends_on | ratatui-widgets | ratatui-core | ratatui-widgets/Cargo.toml | runtime |
| depends_on | ratatui-widgets | ratatui | ratatui-widgets/Cargo.toml | test |

## 8. External services and projects

| name | type | declared_in | registry |
| --- | --- | --- | --- |
| Interactive terminal | dispositivo | ratatui-crossterm/src/lib.rs:284 |  |
| Github Actions | servizio o API | .github/workflows/ci.yml:288 | github.actions |

## 9. Entry points

### library

| module | symbol | at |
| --- | --- | --- |
| ratatui | ratatui/src/init.rs::run | ratatui/src/init.rs:323 |

### cli

| module | symbol | at |
| --- | --- | --- |
| hello-world | examples/apps/hello-world/src/main.rs::main | examples/apps/hello-world/src/main.rs:22 |
| xtask | xtask/src/main.rs::main | xtask/src/main.rs:38 |

### test

| name | module | at |
| --- | --- | --- |
| Trybuild UI tests | ratatui-macros | ratatui-macros/tests/macros.rs:103 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| kind | to | what | caller | at |
| --- | --- | --- | --- | --- |
| terminal output | Interactive terminal | Prints the changed terminal cell text. | ratatui-crossterm/src/lib.rs:284 | ratatui-crossterm/src/lib.rs:284 |
| terminal input | Interactive terminal | Polls for input events in the Hello World example. | examples/apps/hello-world/src/main.rs:54 | examples/apps/hello-world/src/main.rs:54 |

## 12. Stores

None.

## 13. Configuration

| what | at |
| --- | --- |
| Virtual workspace with explicit default members. | Cargo.toml:1 |
| Cargo alias runs the xtask workspace member. | .cargo/config.toml:2 |

## 14. Commands the project declares

| kind | unit | root | argv | source | grade | declared_in | has | what | in_daodan | whole_system | runner | scope | note | targets | from_docs | surface | interactive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests |  | . | cargo, xtask, test-libs | ci | dichiarato | .github/workflows/ci.yml:288 | cargo xtask test-libs | Runs library tests through cargo-hack and exercises Crossterm feature versions. | not measured | yes | cargo test | unit | CI installs cargo-hack and uses stable Rust. | ratatui, ratatui-calendar, ratatui-core, ratatui-crossterm, ratatui-macros, ratatui-termina, ratatui-termwiz, ratatui-widgets |  |  |  |
| tests |  | . | cargo, xtask, test-docs | ci | dichiarato | .github/workflows/ci.yml:266 | cargo xtask test-docs | Runs documentation tests through the xtask helper. | not measured | yes | cargo test | unit | CI installs cargo-hack and uses stable Rust. |  |  |  |  |
| tests | ratatui-crossterm | . | cargo, xtask, test-backend, crossterm | ci | dichiarato | .github/workflows/ci.yml:311 | cargo xtask test-backend | Runs backend tests for the CI matrix entry. | not measured |  | cargo test | integration | CI runs the backend on Linux, macOS and Windows. |  |  |  |  |
| tests | ratatui-termion | . | cargo, xtask, test-backend, termion | ci | dichiarato | .github/workflows/ci.yml:311 | cargo xtask test-backend | Runs backend tests for the CI matrix entry. | not measured |  | cargo test | integration | CI excludes Windows for Termion. |  |  |  |  |
| tests | ratatui-termina | . | cargo, xtask, test-backend, termina | ci | dichiarato | .github/workflows/ci.yml:311 | cargo xtask test-backend | Runs backend tests for the CI matrix entry. | not measured |  | cargo test | integration | CI runs the backend on Linux, macOS and Windows. |  |  |  |  |
| tests | ratatui-termwiz | . | cargo, xtask, test-backend, termwiz | ci | dichiarato | .github/workflows/ci.yml:311 | cargo xtask test-backend | Runs backend tests for the CI matrix entry. | not measured |  | cargo test | integration | CI runs the backend on Linux, macOS and Windows. |  |  |  |  |
| tests |  | . | cargo, test, --workspace, --exclude, ratatui-macros, --all-features, --lib, --tests | ci | dichiarato | .github/workflows/daily.yml:35 | cargo test --workspace --exclude ratatui-macros --all-features --lib --tests | Runs the daily workspace test suite with the declared exclusion. | not measured | yes | cargo test | integration |  |  |  |  |  |
| builds | ratatui-core | . | cargo, build, --target, x86_64-unknown-none, -p, ratatui-core | ci | dichiarato | .github/workflows/ci.yml:198 | cargo build --target x86_64-unknown-none -p ratatui-core | Builds a no-std library for the declared bare-metal target. | not measured |  |  |  | Requires the x86_64-unknown-none Rust target, installed by CI. |  |  |  |  |
| builds | ratatui-widgets | . | cargo, build, --target, x86_64-unknown-none, -p, ratatui-widgets | ci | dichiarato | .github/workflows/ci.yml:199 | cargo build --target x86_64-unknown-none -p ratatui-widgets | Builds a no-std library for the declared bare-metal target. | not measured |  |  |  | Requires the x86_64-unknown-none Rust target, installed by CI. |  |  |  |  |
| builds | ratatui-macros | . | cargo, build, --target, x86_64-unknown-none, -p, ratatui-macros | ci | dichiarato | .github/workflows/ci.yml:200 | cargo build --target x86_64-unknown-none -p ratatui-macros | Builds a no-std library for the declared bare-metal target. | not measured |  |  |  | Requires the x86_64-unknown-none Rust target, installed by CI. |  |  |  |  |
| builds | ratatui | . | cargo, build, --target, x86_64-unknown-none, -p, ratatui, --no-default-features | ci | dichiarato | .github/workflows/ci.yml:201 | cargo build --target x86_64-unknown-none -p ratatui --no-default-features | Builds a no-std library for the declared bare-metal target. | not measured |  |  |  | Requires the x86_64-unknown-none Rust target, installed by CI. |  |  |  |  |
| starts | hello-world | . | cargo, run, -p, hello-world | project | dichiarato | examples/apps/hello-world/README.md:8 | cargo run -p hello-world | Runs the workspace Hello World example. | not measured |  |  |  | Run from the workspace with an interactive terminal. Press q to exit. |  | yes | tui | yes |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

None.

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Representative Crossterm example | Ratatui supports other backend crates and rendering examples. The map follows Hello World without imposing one application loop on library consumers. |

### Of the graph

| what | why |
| --- | --- |
| Representative Crossterm example | Ratatui supports other backend crates and rendering examples. The map follows Hello World without imposing one application loop on library consumers. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| ratatui | Other CI checks include portable-atomic and documentation linting. | Those jobs check compiler configurations and documentation rather than starting an application. | other_kind |
