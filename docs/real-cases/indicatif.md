# Indicatif (`indicatif`)

Written by `python tests/references/case_pages.py` from the references in `examples/indicatif/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/console-rs/indicatif |
| commit | e42a8031e837efa55642c410b20be83738d9f304 |
| licence | MIT |
| why | Rust library for terminal progress bars and spinners. It separates progress state, draw targets and formatting, groups bars in MultiProgress, wraps iterators or optional async streams, and includes feature-gated in-memory rendering tests and runnable Cargo examples. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 8 |
| flows | 3 |
| flow steps | 9 |
| modules | 1 |
| entry points | 6 |
| routes joined to callers | 0 |
| external calls | 0 |
| stores | 0 |
| declared commands | 5 |
| proposed commands | 4 |
| environment variables | 1 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | proof | members | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Indicatif | altro |  |  | Rust library API, integrations and runnable Cargo examples. | `[{"at": "Cargo.toml:2", "has": "name = \"indicatif\""}]` | src, examples, tests |  |  |  |  |
| Progress state | funzionalità |  | Indicatif | Tracks position, length and completion, and schedules updates. | `[{"at": "src/progress_bar.rs:235", "has": "pub fn inc"}]` | src/progress_bar.rs, src/state.rs |  |  |  |  |
| Multiple progress bars | funzionalità |  | Indicatif | Groups multiple bars and replaces their individual draw targets with managed targets. | `[{"at": "src/multi.rs:207", "has": "pub fn add"}]` | src/multi.rs |  |  |  |  |
| Progress rendering | funzionalità |  | Indicatif | Formats state and draws on the selected terminal or in-memory target. | `[{"at": "src/state.rs:214", "has": "format_state"}]` | src/draw_target.rs, src/style.rs, src/in_memory.rs |  |  |  |  |
| Tests and cross-compilation | altro |  | Indicatif | Tests default and optional features, performs an ARM cross-build, and checks the minimum Rust version. | `[{"at": ".github/workflows/rust.yml:44", "has": "cargo test"}]` | tests, .github/workflows/rust.yml |  |  |  |  |
| Calling Rust application | attore | external |  | Embeds progress reporting and controls reported positions. | `[{"at": "examples/single.rs:7", "has": "ProgressBar::new"}]` |  |  |  |  |  |
| Terminal | dispositivo | external |  | Displays progress. Default bars use stderr. | `[{"at": "src/progress_bar.rs:48", "has": "ProgressDrawTarget::stderr()"}]` |  |  |  |  |  |
| Github Actions | servizio o API | external |  | Executes the Cargo test and cross-build pipeline. | `[{"at": ".github/workflows/rust.yml:1", "has": "name: CI"}]` |  | github.actions | provider | continuous integration | repository workflow |

## 4. Flows

### Update a terminal progress bar

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Calling Rust application, Progress state, Progress rendering, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Calling Rust application | Creates and increments a progress bar. |

**Effects**

| node | what |
| --- | --- |
| Terminal | Displays refreshed progress when the target allows drawing. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calling Rust application | Progress state | Progress increment | chiama | examples/single.rs:10 | pb.inc(1) |
| 2 | Progress state | Progress rendering | Progress state and draw request | trasferisce | src/state.rs:199 | self.draw_target.drawable |
| 3 | Progress rendering | Terminal | Default terminal progress stream | scrive | src/progress_bar.rs:48 | ProgressDrawTarget::stderr() |

### Coordinate multiple progress bars

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Calling Rust application, Multiple progress bars, Progress state, Progress rendering, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Calling Rust application | Adds work items to one MultiProgress group. |

**Effects**

| node | what |
| --- | --- |
| Terminal | Displays several bars without each owning the whole terminal region. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calling Rust application | Multiple progress bars | Progress bar added to the group | chiama | examples/multi.rs:17 | m.add(ProgressBar::new(n)) |
| 2 | Multiple progress bars | Progress state | Links the supplied bar to the group's draw target | usa | src/multi.rs:208 | self.internalize |
| 3 | Progress state | Progress rendering | Updated progress state | trasferisce | src/state.rs:214 | format_state |
| 4 | Progress rendering | Terminal | Completed draw call | scrive | src/state.rs:219 | drawable.draw() |

### Run feature and compatibility checks

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Tests and cross-compilation, Indicatif |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | Runs on a configured CI trigger. |

**Effects**

| node | what |
| --- | --- |
| Indicatif | Reports test, cross-build and compiler compatibility results. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Tests and cross-compilation | Cargo features job | attiva | .github/workflows/rust.yml:44 | cargo test |
| 2 | Tests and cross-compilation | Indicatif | Minimum supported compiler library check | attiva | .github/workflows/rust.yml:68 | cargo check --lib --all-features |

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
| indicatif | . | Cargo.toml |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies |
| --- | --- | --- | --- | --- | --- | --- | --- |
| indicatif | . | cargo | Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "1.85", "declared_in": "Cargo.toml:5"}]` | Rust, Cargo, console, Tokio, Rayon, vt100 |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry |
| --- | --- | --- | --- |
| Github Actions | servizio o API | .github/workflows/rust.yml:1 | github.actions |

## 9. Entry points

### library

| module | symbol | at |
| --- | --- | --- |
| indicatif | src/progress_bar.rs::ProgressBar | src/progress_bar.rs:47 |
| indicatif | src/multi.rs::MultiProgress | src/multi.rs:159 |

### example

| name | module | at |
| --- | --- | --- |
| single | indicatif | examples/single.rs:6 |
| multi | indicatif | examples/multi.rs:8 |
| tokio | indicatif | examples/tokio.rs:7 |

### test

| module | symbol | at | feature |
| --- | --- | --- | --- |
| indicatif | tests/render.rs::basic_progress_bar | tests/render.rs:12 | in_memory |

## 10. Routes and their callers

None.

## 11. Calls to external services

None.

## 12. Stores

None.

## 13. Configuration

| what | at |
| --- | --- |
| Optional terminal rendering, Unicode and async features. | Cargo.toml:37 |
| Renderer integration tests require in_memory. | tests/render.rs:1 |
| CI configures CLICOLOR_FORCE for console output. | .github/workflows/rust.yml:11 |

## 14. Commands the project declares

| kind | unit | root | argv | source | grade | declared_in | has | what | env | in_daodan | runner | needs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | indicatif | . | cargo, test, --all-features | ci | dichiarato | .github/workflows/rust.yml:44 | cargo test | Runs all feature-gated tests, including the in-memory terminal renderer suite. | `{"CLICOLOR_FORCE": "1"}` | not measured | cargo test |  |
| tests | indicatif | . | cargo, test | ci | dichiarato | .github/workflows/rust.yml:44 | cargo test | Runs the default-feature tests in the Linux stable leg. | `{"CLICOLOR_FORCE": "1"}` | not measured | cargo test |  |
| tests | indicatif | . | cargo, test, --no-default-features | ci | dichiarato | .github/workflows/rust.yml:44 | cargo test | Tests the library without defaults in the Linux stable leg. | `{"CLICOLOR_FORCE": "1"}` | not measured | cargo test |  |
| builds | indicatif | . | cross, build, --target, armv5te-unknown-linux-gnueabi, --all-features | ci | dichiarato | .github/workflows/rust.yml:59 | cross build --target | Cross-compiles the library for the ARM target with all features. | `{"CLICOLOR_FORCE": "1"}` | not measured |  | `{"tools": [{"name": "Rust armv5te-unknown-linux-gnueabi target and cross", "at": ".github/workflows/rust.yml:58"}]}` |
| builds | indicatif | . | cargo, check, --lib, --all-features | ci | dichiarato | .github/workflows/rust.yml:68 | cargo check --lib --all-features | Checks the feature-enabled library with the minimum Rust compiler. | `{"CLICOLOR_FORCE": "1"}` | not measured |  | `{"tools": [{"name": "Rust 1.85", "at": ".github/workflows/rust.yml:67"}]}` |

## 15. Commands proposed where the project declares none

| kind | unit | root | argv | source | grade | what | why | surface | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | indicatif | . | cargo, run, --example, single | proposal | proposto | Runs the single progress display example. | The checkout has a Cargo example binary at this path. | tui | Cargo.toml:2, examples/single.rs:6 | not measured |
| starts | indicatif | . | cargo, run, --example, multi | proposal | proposto | Runs the multi progress display example. | The checkout has a Cargo example binary at this path. | tui | Cargo.toml:2, examples/multi.rs:8 | not measured |
| starts | indicatif | . | cargo, run, --example, tokio | proposal | proposto | Runs the tokio progress display example. | The checkout has a Cargo example binary at this path. | tui | Cargo.toml:2, examples/tokio.rs:7 | not measured |
| starts | indicatif | . | cargo, run, --example, long-spinner | proposal | proposto | Runs the long-spinner progress display example. | The checkout has a Cargo example binary at this path. | tui | Cargo.toml:2, examples/long-spinner.rs:1 | not measured |

## 16. Environment variables and credentials

| name | what | secret | required | read_in | default_in | units |
| --- | --- | --- | --- | --- | --- | --- |
| CLICOLOR_FORCE | CI forces console color output for reproducible progress rendering. | no | no | .github/workflows/rust.yml:11 |  | indicatif |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| The actual terminal display is platform-dependent. | The case is grounded in source and the in-memory rendering suite rather than observing a live terminal. |

### Of the graph

| what | why |
| --- | --- |
| No root executable, network routes or application services. | The crate is a library with embedded examples and mainly terminal-side effects. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| indicatif | The library has no standalone entry point. | Runnable examples use Cargo's example convention. | not_started |
| indicatif | No debugger workflow is declared. | CI covers tests and compatibility; examples provide local interactive targets. | no_debug |
| indicatif | Formatting, clippy, documentation and dependency audit run separately. | These workflow jobs are analysis and documentation, outside application startup and executable tests. | other_kind |
