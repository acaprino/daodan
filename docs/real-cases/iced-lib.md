# Iced (`iced-lib`)

Written by `python tests/references/case_pages.py` from the references in `examples/iced-lib/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/iced-rs/iced |
| commit | 280cd8f8a6e6478417872597800131e8cbd2bfa6 |
| licence | MIT AND Apache-2.0 (Druid-derived layout material; core/src/layout/DRUID_LICENSE) AND OFL-1.1 (Fira Sans; embedded notice permits later versions) |
| why | Rust cross-platform Elm-inspired GUI library and Cargo workspace, with separate widget, window, runtime and rendering crates, runnable desktop and WASM examples, native/browser persistence in Todos, and a headless snapshot test backend. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 11 |
| flows | 4 |
| flow steps | 13 |
| modules | 73 |
| entry points | 4 |
| routes joined to callers | 0 |
| external calls | 0 |
| stores | 2 |
| declared commands | 26 |
| proposed commands | 0 |
| environment variables | 3 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | members | proof | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Iced | altro |  |  | Cross-platform GUI library for Rust with runtime, renderers, and examples. | . | `[{"at": "src/application.rs:82", "has": "pub fn application"}]` |  |  |  |  |
| Iced application API | funzionalità |  | Iced | Combines boot, update and view functions to construct and run an application. | src | `[{"at": "src/application.rs:82", "has": "pub fn application"}]` |  |  |  |  |
| Window and event runtime | funzionalità |  | Iced | Runs native window events and updates the widget interface. | winit/src, runtime/src, program/src | `[{"at": "winit/src/lib.rs:423", "has": "event_loop.run_app"}]` |  |  |  |  |
| Widgets and rendering | funzionalità |  | Iced | Renders composed widgets using the selected GPU or CPU backend. | widget/src, renderer/src, wgpu/src, vello_cpu/src | `[{"at": "runtime/src/user_interface.rs:557", "has": "pub fn draw"}]` |  |  |  |  |
| Todos example | applicazione |  | Iced | Desktop or browser task tracker with asynchronous state persistence. | examples/todos | `[{"at": "examples/todos/src/main.rs:23", "has": "iced::application(Todos::new, Todos::update, Todos::view)"}]` |  |  |  |  |
| Workspace test automation | altro |  | Iced | Runs workspace targets on a cross-platform Rust matrix using a software backend. | .github/workflows, test/src, tester/src | `[{"at": ".github/workflows/test.yml:8", "has": "ICED_TEST_BACKEND: vello_cpu"}]` |  |  |  |  |
| Example user | attore | external |  | Starts the example and interacts with its widgets. |  | `[{"at": "examples/README.md:41", "has": "cargo run --package todos"}]` |  |  |  |  |
| Native GUI display | dispositivo | external |  | Shows the rendered widget tree and provides window events. |  | `[{"at": "winit/src/lib.rs:176", "has": "ApplicationHandler"}]` |  |  |  |  |
| Todos JSON file | filesystem | external |  | Holds the example's native tasks in the user data directory. |  | `[{"at": "examples/todos/src/main.rs:508", "has": "path.push(\"todos.json\")"}]` |  |  |  |  |
| Browser local storage | filesystem | external |  | Holds example tasks under the state key in a browser. |  | `[{"at": "examples/todos/src/main.rs:552", "has": "window.local_storage()"}]` |  |  |  |  |
| Github Actions | servizio o API | external |  | Builds examples and validates the workspace. |  | `[{"at": ".github/workflows/test.yml:1", "has": "name: Test"}]` | github.actions | provider | Rust builds and tests | GitHub Actions workflow |

## 4. Flows

### Launch and render the Todos example

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Example user, Todos example, Iced application API, Window and event runtime, Widgets and rendering, Native GUI display |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Example user | Run the Todos example |

**Effects**

| node | what |
| --- | --- |
| Native GUI display | Todos window displayed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Example user | Todos example | Launch the native example | attiva | examples/README.md:41 | cargo run --package todos |
| 2 | Todos example | Iced application API | Register boot, update and view callbacks | chiama | examples/todos/src/main.rs:23 | iced::application(Todos::new, Todos::update, Todos::view) |
| 3 | Iced application API | Window and event runtime | Run the native window loop | chiama | winit/src/lib.rs:423 | event_loop.run_app |
| 4 | Window and event runtime | Widgets and rendering | Draw the current widget layout | chiama | winit/src/lib.rs:905 | interface.draw |
| 5 | Widgets and rendering | Native GUI display | Render the visible widgets | scrive | runtime/src/user_interface.rs:557 | pub fn draw |

### Persist native Todos state

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Example user, Todos example, Todos JSON file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Example user | Open or modify a native list |

**Effects**

| node | what |
| --- | --- |
| Todos JSON file | Native tasks available on restart |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Example user | Todos example | Open or change the list | attiva | examples/todos/src/main.rs:77 | fn update |
| 2 | Todos JSON file | Todos example | Restore task records from the native data path | legge | examples/todos/src/main.rs:514 | tokio::fs::read_to_string |
| 3 | Todos example | Todos JSON file | Persist local task state as JSON | scrive | examples/todos/src/main.rs:535 | tokio::fs::write |

### Persist browser Todos state

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Example user, Todos example, Browser local storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Example user | Open or modify a browser list |

**Effects**

| node | what |
| --- | --- |
| Browser local storage | Browser task state persisted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Example user | Todos example | Open or change the browser example | attiva | examples/todos/src/main.rs:77 | fn update |
| 2 | Browser local storage | Todos example | Read saved state from the browser | legge | examples/todos/src/main.rs:559 | .get_item("state") |
| 3 | Todos example | Browser local storage | Write the updated example list | scrive | examples/todos/src/main.rs:572 | .set_item("state", &json) |

### Run the Rust workspace test matrix

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Workspace test automation, Widgets and rendering |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | Run CI on push or pull request |

**Effects**

| node | what |
| --- | --- |
| Workspace test automation | Test outcomes for three suites and platform/toolchain matrix |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Workspace test automation | Select the test matrix and run workspace suites | attiva | .github/workflows/test.yml:26 | cargo test --verbose --workspace |
| 2 | Workspace test automation | Widgets and rendering | Test using the vello_cpu software backend | chiama | .github/workflows/test.yml:8 | ICED_TEST_BACKEND: vello_cpu |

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
| cargo-crate | beacon | beacon/Cargo.toml |
| cargo-crate | core | core/Cargo.toml |
| cargo-crate | debug | debug/Cargo.toml |
| cargo-crate | devtools | devtools/Cargo.toml |
| cargo-crate | examples/arc | examples/arc/Cargo.toml |
| cargo-crate | examples/bezier_tool | examples/bezier_tool/Cargo.toml |
| cargo-crate | examples/changelog | examples/changelog/Cargo.toml |
| cargo-crate | examples/checkbox | examples/checkbox/Cargo.toml |
| cargo-crate | examples/clock | examples/clock/Cargo.toml |
| cargo-crate | examples/color_palette | examples/color_palette/Cargo.toml |
| cargo-crate | examples/combo_box | examples/combo_box/Cargo.toml |
| cargo-crate | examples/component | examples/component/Cargo.toml |
| cargo-crate | examples/counter | examples/counter/Cargo.toml |
| cargo-crate | examples/custom_quad | examples/custom_quad/Cargo.toml |
| cargo-crate | examples/custom_shader | examples/custom_shader/Cargo.toml |
| cargo-crate | examples/custom_widget | examples/custom_widget/Cargo.toml |
| cargo-crate | examples/delineate | examples/delineate/Cargo.toml |
| cargo-crate | examples/download_progress | examples/download_progress/Cargo.toml |
| cargo-crate | examples/editor | examples/editor/Cargo.toml |
| cargo-crate | examples/events | examples/events/Cargo.toml |
| cargo-crate | examples/exit | examples/exit/Cargo.toml |
| cargo-crate | examples/ferris | examples/ferris/Cargo.toml |
| cargo-crate | examples/gallery | examples/gallery/Cargo.toml |
| cargo-crate | examples/game_of_life | examples/game_of_life/Cargo.toml |
| cargo-crate | examples/geometry | examples/geometry/Cargo.toml |
| cargo-crate | examples/gradient | examples/gradient/Cargo.toml |
| cargo-crate | examples/integration | examples/integration/Cargo.toml |
| cargo-crate | examples/layout | examples/layout/Cargo.toml |
| cargo-crate | examples/lazy | examples/lazy/Cargo.toml |
| cargo-crate | examples/loading_spinners | examples/loading_spinners/Cargo.toml |
| cargo-crate | examples/loupe | examples/loupe/Cargo.toml |
| cargo-crate | examples/markdown | examples/markdown/Cargo.toml |
| cargo-crate | examples/modal | examples/modal/Cargo.toml |
| cargo-crate | examples/multi_window | examples/multi_window/Cargo.toml |
| cargo-crate | examples/multitouch | examples/multitouch/Cargo.toml |
| cargo-crate | examples/pane_grid | examples/pane_grid/Cargo.toml |
| cargo-crate | examples/pick_list | examples/pick_list/Cargo.toml |
| cargo-crate | examples/pokedex | examples/pokedex/Cargo.toml |
| cargo-crate | examples/progress_bar | examples/progress_bar/Cargo.toml |
| cargo-crate | examples/qr_code | examples/qr_code/Cargo.toml |
| cargo-crate | examples/sandpiles | examples/sandpiles/Cargo.toml |
| cargo-crate | examples/screenshot | examples/screenshot/Cargo.toml |
| cargo-crate | examples/scrollable | examples/scrollable/Cargo.toml |
| cargo-crate | examples/sierpinski_triangle | examples/sierpinski_triangle/Cargo.toml |
| cargo-crate | examples/slider | examples/slider/Cargo.toml |
| cargo-crate | examples/solar_system | examples/solar_system/Cargo.toml |
| cargo-crate | examples/stopwatch | examples/stopwatch/Cargo.toml |
| cargo-crate | examples/styling | examples/styling/Cargo.toml |
| cargo-crate | examples/svg | examples/svg/Cargo.toml |
| cargo-crate | examples/system_information | examples/system_information/Cargo.toml |
| cargo-crate | examples/table | examples/table/Cargo.toml |
| cargo-crate | examples/text | examples/text/Cargo.toml |
| cargo-crate | examples/the_matrix | examples/the_matrix/Cargo.toml |
| cargo-crate | examples/toast | examples/toast/Cargo.toml |
| cargo-crate | examples/todos | examples/todos/Cargo.toml |
| cargo-crate | examples/tour | examples/tour/Cargo.toml |
| cargo-crate | examples/url_handler | examples/url_handler/Cargo.toml |
| cargo-crate | examples/vectorial_text | examples/vectorial_text/Cargo.toml |
| cargo-crate | examples/websocket | examples/websocket/Cargo.toml |
| cargo-crate | futures | futures/Cargo.toml |
| cargo-crate | graphics | graphics/Cargo.toml |
| cargo-crate | highlighter | highlighter/Cargo.toml |
| cargo-crate | program | program/Cargo.toml |
| cargo-crate | renderer | renderer/Cargo.toml |
| cargo-crate | runtime | runtime/Cargo.toml |
| cargo-crate | selector | selector/Cargo.toml |
| cargo-crate | test | test/Cargo.toml |
| cargo-crate | tester | tester/Cargo.toml |
| cargo-crate | vello_cpu | vello_cpu/Cargo.toml |
| cargo-crate | wgpu | wgpu/Cargo.toml |
| cargo-crate | widget | widget/Cargo.toml |
| cargo-crate | winit | winit/Cargo.toml |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| iced | module | library |  | no | . | cargo | Cargo.toml | Cargo.lock | rust | cargo, rust | Cross-platform GUI library inspired by Elm that re-exports the iced crates as one API. |
| iced_beacon | module | library |  | no | beacon | cargo | beacon/Cargo.toml | Cargo.lock | rust | cargo, rust | Client/server protocol used to monitor and supervise iced applications. |
| iced_core | module | library |  | no | core | cargo | core/Cargo.toml | Cargo.lock | rust | cargo, rust | Core types and ideas of iced shared by every other crate (layout, widgets, events, colors). |
| iced_debug | module | library |  | no | debug | cargo | debug/Cargo.toml | Cargo.lock | rust | cargo, rust | Pluggable debugging API that iced applications call to report metrics and hot reloading. |
| iced_devtools | module | library |  | no | devtools | cargo | devtools/Cargo.toml | Cargo.lock | rust | cargo, rust | Developer tools overlay that can be attached to any iced program. |
| arc | support | example |  | no | examples/arc | cargo | examples/arc/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example: An application that uses the `Canvas` widget to draw a rotating arc. |
| bezier_tool | support | example |  | no | examples/bezier_tool | cargo | examples/bezier_tool/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example: A Paint-like tool for drawing Bézier curves using the `Canvas` widget. |
| changelog | support | example |  | no | examples/changelog | cargo | examples/changelog/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example application demonstrating changelog. |
| checkbox | support | example |  | no | examples/checkbox | cargo | examples/checkbox/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example: A box that can be checked. |
| clock | support | example |  | no | examples/clock | cargo | examples/clock/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example: An application that uses the `Canvas` widget to draw a clock and its hands to display the current time. |
| color_palette | support | example |  | no | examples/color_palette | cargo | examples/color_palette/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example: A color palette generator, based on a user-defined root color. |
| combo_box | support | example |  | no | examples/combo_box | cargo | examples/combo_box/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example: A dropdown list of searchable and selectable options. |
| component | support | example |  | no | examples/component | cargo | examples/component/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example application demonstrating component. |
| counter | support | example |  | no | examples/counter | cargo | examples/counter/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example: The classic counter example explained in the `README`. |
| custom_quad | support | example |  | no | examples/custom_quad | cargo | examples/custom_quad/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example application demonstrating custom quad. |
| custom_shader | support | example |  | no | examples/custom_shader | cargo | examples/custom_shader/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example application demonstrating custom shader. |
| custom_widget | support | example |  | no | examples/custom_widget | cargo | examples/custom_widget/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example: A demonstration of how to build a custom widget that draws a circle. |
| delineate | support | example |  | no | examples/delineate | cargo | examples/delineate/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example application demonstrating delineate. |
| download_progress | support | example |  | no | examples/download_progress | cargo | examples/download_progress/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example: A basic application that asynchronously downloads multiple dummy files of 100 MB and tracks the download progress. |
| editor | support | example |  | no | examples/editor | cargo | examples/editor/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example application demonstrating editor. |
| events | support | example |  | no | examples/events | cargo | examples/events/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example: A log of native events displayed using a conditional `Subscription`. |
| exit | support | example |  | no | examples/exit | cargo | examples/exit/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example: how to exit an application based on user input. |
| ferris | support | example |  | no | examples/ferris | cargo | examples/ferris/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example application demonstrating ferris. |
| gallery | support | example |  | no | examples/gallery | cargo | examples/gallery/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example application demonstrating gallery. |
| game_of_life | support | example |  | no | examples/game_of_life | cargo | examples/game_of_life/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example: An interactive version of the Game of Life, invented by John Horton Conway. |
| geometry | support | example |  | no | examples/geometry | cargo | examples/geometry/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example: A custom widget showcasing how to draw geometry with the `Mesh2D` primitive in `iced_wgpu`. |
| gradient | support | example |  | no | examples/gradient | cargo | examples/gradient/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example application demonstrating gradient. |
| integration | support | example |  | no | examples/integration | cargo | examples/integration/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example: A demonstration of how to integrate Iced in an existing `wgpu` application. |
| layout | support | example |  | no | examples/layout | cargo | examples/layout/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example application demonstrating layout. |
| lazy | support | example |  | no | examples/lazy | cargo | examples/lazy/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example application demonstrating lazy. |
| loading_spinners | support | example |  | no | examples/loading_spinners | cargo | examples/loading_spinners/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example: Example implementation of animated indeterminate loading spinners. |
| loupe | support | example |  | no | examples/loupe | cargo | examples/loupe/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example application demonstrating loupe. |
| markdown | support | example |  | no | examples/markdown | cargo | examples/markdown/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example application demonstrating markdown. |
| modal | support | example |  | no | examples/modal | cargo | examples/modal/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example application demonstrating modal. |
| multi_window | support | example |  | no | examples/multi_window | cargo | examples/multi_window/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example application demonstrating multi window. |
| multitouch | support | example |  | no | examples/multitouch | cargo | examples/multitouch/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example application demonstrating multitouch. |
| pane_grid | support | example |  | no | examples/pane_grid | cargo | examples/pane_grid/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example: A grid of panes that can be split, resized, and reorganized. |
| pick_list | support | example |  | no | examples/pick_list | cargo | examples/pick_list/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example: A dropdown list of selectable options. |
| pokedex | support | example |  | no | examples/pokedex | cargo | examples/pokedex/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example: An application that loads a random Pokédex entry using the PokéAPI. |
| progress_bar | support | example |  | no | examples/progress_bar | cargo | examples/progress_bar/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example: A simple progress bar that can be filled by using a slider. |
| qr_code | support | example |  | no | examples/qr_code | cargo | examples/qr_code/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example: A basic QR code generator that showcases the `QRCode` widget. |
| sandpiles | support | example |  | no | examples/sandpiles | cargo | examples/sandpiles/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example application demonstrating sandpiles. |
| screenshot | support | example |  | no | examples/screenshot | cargo | examples/screenshot/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example application demonstrating screenshot. |
| scrollable | support | example |  | no | examples/scrollable | cargo | examples/scrollable/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example: An example showcasing the various size and style options for the Scrollable. |
| sierpinski_triangle | support | example |  | no | examples/sierpinski_triangle | cargo | examples/sierpinski_triangle/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example: A simple Sierpiński triangle Emulator, use canvas and slider. |
| slider | support | example |  | no | examples/slider | cargo | examples/slider/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example: A `Slider` is a bar and a handle that selects a single value from a range of values. |
| solar_system | support | example |  | no | examples/solar_system | cargo | examples/solar_system/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example: An animated solar system drawn using the `Canvas` widget and showcasing how to compose different transforms. |
| stopwatch | support | example |  | no | examples/stopwatch | cargo | examples/stopwatch/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example: A watch with start/stop and reset buttons showcasing how to listen to time. |
| styling | support | example |  | no | examples/styling | cargo | examples/styling/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example: An example showcasing custom styling with a light and dark theme. |
| svg | support | example |  | no | examples/svg | cargo | examples/svg/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example: An application that renders the Ghostscript Tiger by leveraging the `Svg` widget. |
| system_information | support | example |  | no | examples/system_information | cargo | examples/system_information/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example application demonstrating system information. |
| table | support | example |  | no | examples/table | cargo | examples/table/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example application demonstrating table. |
| text | support | example |  | no | examples/text | cargo | examples/text/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example application demonstrating text. |
| the_matrix | support | example |  | no | examples/the_matrix | cargo | examples/the_matrix/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example application demonstrating the matrix. |
| toast | support | example |  | no | examples/toast | cargo | examples/toast/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example application demonstrating toast. |
| todos | support | example |  | no | examples/todos | cargo | examples/todos/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example: A todos tracker inspired by TodoMVC. |
| tour | support | example |  | no | examples/tour | cargo | examples/tour/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example: A simple UI tour that can run both on native platforms and the web! It showcases different widgets that can be built using Iced. |
| url_handler | support | example |  | no | examples/url_handler | cargo | examples/url_handler/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example application demonstrating url handler. |
| vectorial_text | support | example |  | no | examples/vectorial_text | cargo | examples/vectorial_text/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example application demonstrating vectorial text. |
| websocket | support | example |  | no | examples/websocket | cargo | examples/websocket/Cargo.toml | Cargo.lock | rust | cargo, rust | Iced example: A simple example that keeps a WebSocket connection open to an echo server. |
| iced_futures | module | library |  | no | futures | cargo | futures/Cargo.toml | Cargo.lock | rust | cargo, rust | Commands, subscriptions and future executors used by the iced runtime. |
| iced_graphics | module | library |  | no | graphics | cargo | graphics/Cargo.toml | Cargo.lock | rust | cargo, rust | Backend-agnostic graphics types used to build an iced renderer. |
| iced_highlighter | module | library |  | no | highlighter | cargo | highlighter/Cargo.toml | Cargo.lock | rust | cargo, rust | Syntax highlighter for iced text editors. |
| iced_program | module | library |  | no | program | cargo | program/Cargo.toml | Cargo.lock | rust | cargo, rust | Definition of an iced program shared by the runtimes and tools. |
| iced_renderer | module | library |  | no | renderer | cargo | renderer/Cargo.toml | Cargo.lock | rust | cargo, rust | Official iced renderer that selects between the wgpu and vello_cpu backends. |
| iced_runtime | module | library |  | no | runtime | cargo | runtime/Cargo.toml | Cargo.lock | rust | cargo, rust | Renderer-agnostic runtime of iced that drives the user interface and tasks. |
| iced_selector | module | library |  | no | selector | cargo | selector/Cargo.toml | Cargo.lock | rust | cargo, rust | Abstractions for selecting data from the iced widget tree. |
| iced_test | support | test |  | no | test | cargo | test/Cargo.toml | Cargo.lock | rust | cargo, rust | Library for testing iced applications in headless mode. |
| iced_tester | module | library |  | no | tester | cargo | tester/Cargo.toml | Cargo.lock | rust | cargo, rust | Test recorder, editor and runner attached to an iced application at run time through the tester feature. |
| iced_vello_cpu | module | library |  | no | vello_cpu | cargo | vello_cpu/Cargo.toml | Cargo.lock | rust | cargo, rust | Software renderer for iced built on vello_cpu. |
| iced_wgpu | module | library |  | no | wgpu | cargo | wgpu/Cargo.toml | Cargo.lock | rust | cargo, rust, wgpu | GPU renderer for iced built on wgpu. |
| iced_widget | module | library |  | no | widget | cargo | widget/Cargo.toml | Cargo.lock | rust | cargo, rust | Built-in widgets of iced. |
| iced_winit | module | library |  | no | winit | cargo | winit/Cargo.toml | Cargo.lock | rust | cargo, rust, winit | Native windowing runtime for iced built on winit. |

## 7. Edges between modules

| kind | from | to | at | scope | via |
| --- | --- | --- | --- | --- | --- |
| dependency | iced | iced_debug | Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced | iced_core | Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced | iced_futures | Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced | iced_renderer | Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced | iced_runtime | Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced | iced_widget | Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced | iced_winit | Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced | iced_devtools | Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced | iced_tester | Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced | iced_highlighter | Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced | iced | Cargo.toml | dev | cargo-path-dependency |
| dependency | iced | iced_test | Cargo.toml | dev | cargo-path-dependency |
| dependency | iced | iced_wgpu | Cargo.toml | dev | cargo-path-dependency |
| dependency | iced_beacon | iced_core | beacon/Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced_debug | iced_core | debug/Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced_debug | iced_futures | debug/Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced_debug | iced_beacon | debug/Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced_devtools | iced_debug | devtools/Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced_devtools | iced_widget | devtools/Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced_devtools | iced_program | devtools/Cargo.toml | runtime | cargo-path-dependency |
| dependency | arc | iced | examples/arc/Cargo.toml | runtime | cargo-path-dependency |
| dependency | bezier_tool | iced | examples/bezier_tool/Cargo.toml | runtime | cargo-path-dependency |
| dependency | changelog | iced | examples/changelog/Cargo.toml | runtime | cargo-path-dependency |
| dependency | checkbox | iced | examples/checkbox/Cargo.toml | runtime | cargo-path-dependency |
| dependency | clock | iced | examples/clock/Cargo.toml | runtime | cargo-path-dependency |
| dependency | color_palette | iced | examples/color_palette/Cargo.toml | runtime | cargo-path-dependency |
| dependency | combo_box | iced | examples/combo_box/Cargo.toml | runtime | cargo-path-dependency |
| dependency | component | iced | examples/component/Cargo.toml | runtime | cargo-path-dependency |
| dependency | counter | iced | examples/counter/Cargo.toml | runtime | cargo-path-dependency |
| dependency | counter | iced_test | examples/counter/Cargo.toml | dev | cargo-path-dependency |
| dependency | custom_quad | iced | examples/custom_quad/Cargo.toml | runtime | cargo-path-dependency |
| dependency | custom_shader | iced | examples/custom_shader/Cargo.toml | runtime | cargo-path-dependency |
| dependency | custom_widget | iced | examples/custom_widget/Cargo.toml | runtime | cargo-path-dependency |
| dependency | delineate | iced | examples/delineate/Cargo.toml | runtime | cargo-path-dependency |
| dependency | download_progress | iced | examples/download_progress/Cargo.toml | runtime | cargo-path-dependency |
| dependency | editor | iced | examples/editor/Cargo.toml | runtime | cargo-path-dependency |
| dependency | events | iced | examples/events/Cargo.toml | runtime | cargo-path-dependency |
| dependency | exit | iced | examples/exit/Cargo.toml | runtime | cargo-path-dependency |
| dependency | ferris | iced | examples/ferris/Cargo.toml | runtime | cargo-path-dependency |
| dependency | gallery | iced | examples/gallery/Cargo.toml | runtime | cargo-path-dependency |
| dependency | game_of_life | iced | examples/game_of_life/Cargo.toml | runtime | cargo-path-dependency |
| dependency | geometry | iced | examples/geometry/Cargo.toml | runtime | cargo-path-dependency |
| dependency | gradient | iced | examples/gradient/Cargo.toml | runtime | cargo-path-dependency |
| dependency | integration | iced_winit | examples/integration/Cargo.toml | runtime | cargo-path-dependency |
| dependency | integration | iced_wgpu | examples/integration/Cargo.toml | runtime | cargo-path-dependency |
| dependency | integration | iced_widget | examples/integration/Cargo.toml | runtime | cargo-path-dependency |
| dependency | layout | iced | examples/layout/Cargo.toml | runtime | cargo-path-dependency |
| dependency | lazy | iced | examples/lazy/Cargo.toml | runtime | cargo-path-dependency |
| dependency | loading_spinners | iced | examples/loading_spinners/Cargo.toml | runtime | cargo-path-dependency |
| dependency | loupe | iced | examples/loupe/Cargo.toml | runtime | cargo-path-dependency |
| dependency | markdown | iced | examples/markdown/Cargo.toml | runtime | cargo-path-dependency |
| dependency | modal | iced | examples/modal/Cargo.toml | runtime | cargo-path-dependency |
| dependency | multi_window | iced | examples/multi_window/Cargo.toml | runtime | cargo-path-dependency |
| dependency | multitouch | iced | examples/multitouch/Cargo.toml | runtime | cargo-path-dependency |
| dependency | pane_grid | iced | examples/pane_grid/Cargo.toml | runtime | cargo-path-dependency |
| dependency | pick_list | iced | examples/pick_list/Cargo.toml | runtime | cargo-path-dependency |
| dependency | pokedex | iced | examples/pokedex/Cargo.toml | runtime | cargo-path-dependency |
| dependency | progress_bar | iced | examples/progress_bar/Cargo.toml | runtime | cargo-path-dependency |
| dependency | qr_code | iced | examples/qr_code/Cargo.toml | runtime | cargo-path-dependency |
| dependency | sandpiles | iced | examples/sandpiles/Cargo.toml | runtime | cargo-path-dependency |
| dependency | screenshot | iced | examples/screenshot/Cargo.toml | runtime | cargo-path-dependency |
| dependency | scrollable | iced | examples/scrollable/Cargo.toml | runtime | cargo-path-dependency |
| dependency | sierpinski_triangle | iced | examples/sierpinski_triangle/Cargo.toml | runtime | cargo-path-dependency |
| dependency | slider | iced | examples/slider/Cargo.toml | runtime | cargo-path-dependency |
| dependency | solar_system | iced | examples/solar_system/Cargo.toml | runtime | cargo-path-dependency |
| dependency | stopwatch | iced | examples/stopwatch/Cargo.toml | runtime | cargo-path-dependency |
| dependency | styling | iced | examples/styling/Cargo.toml | runtime | cargo-path-dependency |
| dependency | styling | iced_test | examples/styling/Cargo.toml | dev | cargo-path-dependency |
| dependency | svg | iced | examples/svg/Cargo.toml | runtime | cargo-path-dependency |
| dependency | system_information | iced | examples/system_information/Cargo.toml | runtime | cargo-path-dependency |
| dependency | table | iced | examples/table/Cargo.toml | runtime | cargo-path-dependency |
| dependency | text | iced | examples/text/Cargo.toml | runtime | cargo-path-dependency |
| dependency | the_matrix | iced | examples/the_matrix/Cargo.toml | runtime | cargo-path-dependency |
| dependency | toast | iced | examples/toast/Cargo.toml | runtime | cargo-path-dependency |
| dependency | todos | iced | examples/todos/Cargo.toml | runtime | cargo-path-dependency |
| dependency | todos | iced_test | examples/todos/Cargo.toml | dev | cargo-path-dependency |
| dependency | tour | iced | examples/tour/Cargo.toml | runtime | cargo-path-dependency |
| dependency | url_handler | iced | examples/url_handler/Cargo.toml | runtime | cargo-path-dependency |
| dependency | vectorial_text | iced | examples/vectorial_text/Cargo.toml | runtime | cargo-path-dependency |
| dependency | websocket | iced | examples/websocket/Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced_futures | iced_core | futures/Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced_graphics | iced_core | graphics/Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced_graphics | iced_futures | graphics/Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced_highlighter | iced_core | highlighter/Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced_program | iced_graphics | program/Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced_program | iced_runtime | program/Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced_renderer | iced_graphics | renderer/Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced_renderer | iced_vello_cpu | renderer/Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced_renderer | iced_wgpu | renderer/Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced_runtime | iced_core | runtime/Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced_runtime | iced_futures | runtime/Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced_runtime | iced_selector | runtime/Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced_selector | iced_core | selector/Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced_test | iced_runtime | test/Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced_test | iced_program | test/Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced_test | iced_selector | test/Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced_test | iced_futures | test/Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced_test | iced_renderer | test/Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced_tester | iced_test | tester/Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced_tester | iced_widget | tester/Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced_vello_cpu | iced_debug | vello_cpu/Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced_vello_cpu | iced_graphics | vello_cpu/Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced_wgpu | iced_debug | wgpu/Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced_wgpu | iced_graphics | wgpu/Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced_widget | iced_renderer | widget/Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced_widget | iced_runtime | widget/Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced_widget | iced_highlighter | widget/Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced_widget | iced_test | widget/Cargo.toml | dev | cargo-path-dependency |
| dependency | iced_widget | iced_widget | widget/Cargo.toml | dev | cargo-path-dependency |
| dependency | iced_winit | iced_debug | winit/Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced_winit | iced_program | winit/Cargo.toml | runtime | cargo-path-dependency |
| dependency | iced_winit | iced_runtime | winit/Cargo.toml | runtime | cargo-path-dependency |

## 8. External services and projects

| name | type | registry | used_by |
| --- | --- | --- | --- |
| Github Actions | servizio o API | github.actions | .github/workflows/test.yml:26 |

## 9. Entry points

### library

| module | at | symbol |
| --- | --- | --- |
| iced | src/application.rs:82 | src/application.rs::application |

### main

| module | at | symbol |
| --- | --- | --- |
| todos | examples/todos/src/main.rs:15 | examples/todos/src/main.rs::main |
| tour | examples/tour/src/main.rs:9 | examples/tour/src/main.rs::main |

### test

| module | at | symbol |
| --- | --- | --- |
| iced_test | test/src/simulator.rs:260 | test/src/simulator.rs::snapshot |

## 10. Routes and their callers

None.

## 11. Calls to external services

None.

## 12. Stores

| store | kind | declared_in | reads | writes |
| --- | --- | --- | --- | --- |
| todos_json | filesystem | examples/todos/src/main.rs:508 | examples/todos/src/main.rs:514 | examples/todos/src/main.rs:535 |
| todos_browser | browser local storage | examples/todos/src/main.rs:552 | examples/todos/src/main.rs:559 | examples/todos/src/main.rs:572 |

## 13. Configuration

| name | at |
| --- | --- |
| Default features and renderer selection | Cargo.toml:25 |
| Workspace Rust MSRV | Cargo.toml:178 |
| Headless test renderer | .github/workflows/test.yml:8 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | in_daodan | from_docs | surface | needs | note | also_in | env | before | whole_system | runner | targets |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | tour |  | . | cargo, run, --package, tour | project | dichiarato | examples/README.md:25 | cargo run --package tour | Open the widget tour native window. | not measured | yes | desktop |  |  |  |  |  |  |  |  |
| starts | todos | Todos example | . | cargo, run, --package, todos | project | dichiarato | examples/README.md:41 | cargo run --package todos | Open the Todos example in a native window. | not measured | yes | desktop |  |  |  |  |  |  |  |  |
| starts | game_of_life |  | . | cargo, run, --package, game_of_life | project | dichiarato | examples/README.md:59 | cargo run --package game_of_life | Run the interactive Game of Life example. | not measured | yes | desktop |  |  |  |  |  |  |  |  |
| starts | styling |  | . | cargo, run, --package, styling | project | dichiarato | examples/README.md:76 | cargo run --package styling | Open the custom styling demonstration. | not measured | yes | desktop |  |  |  |  |  |  |  |  |
| builds | todos |  | . | cargo, build, --verbose, --profile, release-opt, --package, todos | ci | dichiarato | .github/workflows/build.yml:20 | cargo build --verbose --profile release-opt --package todos | Build the optimized Linux example binary. | not measured |  |  | `{"tools": [{"name": "Linux libxkbcommon-dev", "at": ".github/workflows/build.yml:18"}]}` |  |  |  |  |  |  |  |
| builds | todos |  | . | cargo, build, --verbose, --profile, release-opt, --package, todos | ci | dichiarato | .github/workflows/build.yml:49 | cargo build --verbose --profile release-opt --package todos | Build the optimized Windows example binary. | not measured |  |  |  | CI adjusts CRT linkage and the example subsystem before the build. | .github/workflows/build.yml:43, .github/workflows/build.yml:47 |  |  |  |  |  |
| builds | todos |  | . | cargo, build, --verbose, --profile, release-opt, --package, todos | ci | dichiarato | .github/workflows/build.yml:64 | cargo build --verbose --profile release-opt --package todos | Build the optimized macOS example binary. | not measured |  |  |  |  |  | `{"MACOSX_DEPLOYMENT_TARGET": "10.14"}` |  |  |  |  |
| prepares | todos |  | . | cargo, install, cargo-deb | ci | dichiarato | .github/workflows/build.yml:12 | cargo install cargo-deb | Install the Debian packaging helper for the Linux example release. | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | todos |  | . | cargo, deb, --no-build, --profile, release-opt, --package, todos | ci | dichiarato | .github/workflows/build.yml:27 | cargo deb --no-build | Package the previously built Linux example as a Debian archive. | not measured |  |  |  |  |  |  | `[{"root": ".", "argv": ["cargo", "install", "cargo-deb"], "declared_in": ".github/workflows/build.yml:12"}, {"root": ".", "argv": ["cargo", "build", "--verbose", "--profile", "release-opt", "--package", "todos"], "declared_in": ".github/workflows/build.yml:20"}]` |  |  |  |
| prepares | todos |  | . | cargo, install, cross | ci | dichiarato | .github/workflows/build.yml:79 | cargo install cross | Install the cross-compilation adapter used in the Raspberry Pi example builds. | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | todos |  | . | cross, build, --verbose, --profile, release-opt, --package, todos, --target, aarch64-unknown-linux-gnu | ci | dichiarato | .github/workflows/build.yml:81 | cross build --verbose | Cross-compile the optimized Todos binary for aarch64-unknown-linux-gnu. | not measured |  |  |  |  |  |  | `[{"root": ".", "argv": ["cargo", "install", "cross"], "declared_in": ".github/workflows/build.yml:79"}]` |  |  |  |
| builds | todos |  | . | cross, build, --verbose, --profile, release-opt, --package, todos, --target, armv7-unknown-linux-gnueabihf | ci | dichiarato | .github/workflows/build.yml:88 | cross build --verbose | Cross-compile the optimized Todos binary for armv7-unknown-linux-gnueabihf. | not measured |  |  |  |  |  |  | `[{"root": ".", "argv": ["cargo", "install", "cross"], "declared_in": ".github/workflows/build.yml:79"}]` |  |  |  |
| builds | iced |  | . | cargo, check, --package, iced, --target, wasm32-unknown-unknown | ci | dichiarato | .github/workflows/check.yml:13 | cargo check --package iced | Compile-check the library for browser WebAssembly. | not measured |  |  | `{"tools": [{"name": "Rust wasm32-unknown-unknown target", "at": ".github/workflows/check.yml:10"}]}` |  |  |  |  |  |  |  |
| builds | tour |  | . | cargo, build, --package, tour, --target, wasm32-unknown-unknown | ci | dichiarato | .github/workflows/check.yml:15 | cargo build --package tour | Build the tour example for browser WebAssembly. | not measured |  |  | `{"tools": [{"name": "Rust wasm32-unknown-unknown target", "at": ".github/workflows/check.yml:10"}]}` |  |  |  |  |  |  |  |
| builds | todos |  | . | cargo, build, --package, todos, --target, wasm32-unknown-unknown | ci | dichiarato | .github/workflows/check.yml:17 | cargo build --package todos | Build the todos example for browser WebAssembly. | not measured |  |  | `{"tools": [{"name": "Rust wasm32-unknown-unknown target", "at": ".github/workflows/check.yml:10"}]}` |  |  |  |  |  |  |  |
| builds | iced_widget |  | . | cargo, check, --package, iced_widget, --features, image,svg,canvas | ci | dichiarato | .github/workflows/check.yml:25 | cargo check --package iced_widget | Compile-check the standalone widget crate with image, SVG and canvas features. | not measured |  |  |  |  |  |  |  |  |  |  |
| tests |  |  | . | cargo, test, --verbose, --workspace | ci | dichiarato | .github/workflows/test.yml:26 | cargo test --verbose --workspace | Run the standard workspace tests. | not measured |  |  | `{"tools": [{"name": "Rust stable, beta, or 1.93 on the CI matrix", "at": ".github/workflows/test.yml:12"}, {"name": "Linux libxkbcommon-dev and libgtk-3-dev", "at": ".github/workflows/test.yml:23"}]}` |  |  | `{"RUSTFLAGS": "--deny warnings", "ICED_TEST_BACKEND": "vello_cpu"}` |  | yes | cargo test | iced, iced_core, iced_futures, iced_graphics, iced_highlighter, iced_runtime, iced_vello_cpu, iced_wgpu, iced_widget, iced_winit |
| tests |  |  | . | cargo, test, --verbose, --workspace, --, --ignored | ci | dichiarato | .github/workflows/test.yml:27 | cargo test --verbose --workspace | Run the ignored workspace tests. | not measured |  |  | `{"tools": [{"name": "Rust stable, beta, or 1.93 on the CI matrix", "at": ".github/workflows/test.yml:12"}, {"name": "Linux libxkbcommon-dev and libgtk-3-dev", "at": ".github/workflows/test.yml:23"}]}` |  |  | `{"RUSTFLAGS": "--deny warnings", "ICED_TEST_BACKEND": "vello_cpu"}` |  | yes | cargo test |  |
| tests |  |  | . | cargo, test, --verbose, --workspace, --all-features | ci | dichiarato | .github/workflows/test.yml:28 | cargo test --verbose --workspace | Run workspace tests with all features. | not measured |  |  | `{"tools": [{"name": "Rust stable, beta, or 1.93 on the CI matrix", "at": ".github/workflows/test.yml:12"}, {"name": "Linux libxkbcommon-dev and libgtk-3-dev", "at": ".github/workflows/test.yml:23"}]}` |  |  | `{"RUSTFLAGS": "--deny warnings", "ICED_TEST_BACKEND": "vello_cpu"}` |  | yes | cargo test |  |
| builds | iced_beacon |  | beacon | cargo, build | convention | dichiarato | beacon/Cargo.toml:2 | name = "iced_beacon" | Compiles the crate, which has no test of its own. | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | iced_debug |  | debug | cargo, build | convention | dichiarato | debug/Cargo.toml:2 | name = "iced_debug" | Compiles the crate, which has no test of its own. | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | iced_devtools |  | devtools | cargo, build | convention | dichiarato | devtools/Cargo.toml:2 | name = "iced_devtools" | Compiles the crate, which has no test of its own. | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | iced_program |  | program | cargo, build | convention | dichiarato | program/Cargo.toml:2 | name = "iced_program" | Compiles the crate, which has no test of its own. | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | iced_renderer |  | renderer | cargo, build | convention | dichiarato | renderer/Cargo.toml:2 | name = "iced_renderer" | Compiles the crate, which has no test of its own. | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | iced_selector |  | selector | cargo, build | convention | dichiarato | selector/Cargo.toml:2 | name = "iced_selector" | Compiles the crate, which has no test of its own. | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | iced_tester |  | tester | cargo, build | convention | dichiarato | tester/Cargo.toml:2 | name = "iced_tester" | Compiles the crate, which has no test of its own. | not measured |  |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | required | read_in | default_in | units | used_for |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MACOSX_DEPLOYMENT_TARGET | Minimum macOS deployment target selected by the native CI task. | no | no | .github/workflows/build.yml:64 | .github/workflows/build.yml:63 | todos | builds |
| RUSTFLAGS | Rust flags treating warnings as errors in the CI workspace matrix. | no | no | .github/workflows/test.yml:26 | .github/workflows/test.yml:7 | iced | tests |
| ICED_TEST_BACKEND | Selects the image and snapshot renderer. CI uses vello_cpu. | no | no | test/src/simulator.rs:67 | .github/workflows/test.yml:8 | iced_test | tests |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Full example catalog and external endpoints | The module graph includes the Cargo examples. The representative flows use Todos rather than drawing each demonstration's behaviors. |
| Separate notices for the bundled icon fonts are not established. | The Fira Sans font metadata states OFL 1.1 or later. The bundled icon fonts do not expose an embedded license description. |

### Of the graph

| what | why |
| --- | --- |
| No inbound application routes in the representative library and Todos flows | The application API uses local messages and event callbacks. Optional networking demonstrations are not modeled as library-wide routes. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| iced | No standalone debugger launcher is declared for the library. | Use a concrete example or downstream app to reach GUI code. The workspace documents run and test commands. | no_debug |
|  | Further example packages and automation tasks remain grouped. | examples/README.md:103 gives a generic package selector; representative launches are listed. Formatting, linting and documentation are separate workflows. | other_kind |
