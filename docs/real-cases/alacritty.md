# Alacritty (`alacritty`)

Written by `python tests/references/case_pages.py` from the references in `examples/alacritty/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/alacritty/alacritty |
| commit | 791efff6d74c66bee390c259e322626ca93aadb6 |
| licence | Apache-2.0 |
| why | Alacritty is a cross-platform OpenGL terminal emulator written as a Cargo workspace of four Rust crates (the winit/glutin desktop application, the reusable terminal library, and two configuration crates including a proc-macro), and the case proves a native desktop GUI with a PTY, a Unix-socket IPC client subcommand, a watched TOML configuration, symlinked crate files, and CI on GitHub Actions and sourcehut with a tag-driven release that uploads assets to GitHub. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 38 |
| flows | 16 |
| flow steps | 80 |
| modules | 4 |
| entry points | 48 |
| routes joined to callers | 0 |
| external calls | 6 |
| stores | 7 |
| declared commands | 32 |
| proposed commands | 1 |
| environment variables | 19 |
| of which secret | 1 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Alacritty | altro |  |  |  | A cross-platform OpenGL terminal emulator: a Cargo workspace with the desktop application, the reusable terminal library, two configuration crates, desktop integration files and its CI and release pipelines. | alacritty, alacritty_terminal, alacritty_config, alacritty_config_derive, extra, scripts, .github, .builds, Cargo.toml, Cargo.lock, Makefile, rustfmt.toml | `[{"at": "Cargo.toml:2", "has": "members = ["}, {"at": "alacritty/Cargo.toml:6", "has": "A fast, cross-platform, OpenGL terminal emulator"}]` |  |  |  |  |  |
| Terminal application | applicazione |  | Alacritty | Desktop computer | The alacritty binary: a winit and glutin desktop program that opens terminal windows, runs a shell in each through a pseudoterminal, renders the grid with OpenGL, and also answers the msg and migrate subcommands. | alacritty/Cargo.toml, alacritty/build.rs, alacritty/src, alacritty/res, alacritty/windows | `[{"at": "alacritty/Cargo.toml:2", "has": "name = \"alacritty\""}, {"at": "alacritty/src/main.rs:69", "has": "fn main()"}]` |  |  |  |  |  |
| Terminal emulation library | funzionalità |  | Alacritty |  | The alacritty_terminal crate: terminal state and grid, the escape-sequence handler driven by vte, selection, search and vi mode, the PTY I/O loop and the Unix and Windows (ConPTY) pseudoterminals. | alacritty_terminal | `[{"at": "alacritty_terminal/Cargo.toml:6", "has": "Library for writing terminal emulators"}]` |  |  |  |  |  |
| Configuration library | funzionalità |  | Alacritty |  | The alacritty_config crate: the SerdeReplace trait that replaces parts of a loaded configuration with values given on the command line or over IPC. | alacritty_config | `[{"at": "alacritty_config/src/lib.rs:9", "has": "pub trait SerdeReplace"}]` |  |  |  |  |  |
| Configuration derive macro | funzionalità |  | Alacritty |  | The alacritty_config_derive proc-macro crate: derives ConfigDeserialize (failure-tolerant deserialization that logs bad fields) and SerdeReplace for the configuration structs. | alacritty_config_derive | `[{"at": "alacritty_config_derive/src/lib.rs:18", "has": "#[proc_macro_derive(ConfigDeserialize"}, {"at": "alacritty_config_derive/Cargo.toml:13", "has": "proc-macro = true"}]` |  |  |  |  |  |
| Desktop integration files | altro |  | Alacritty |  | Files installed beside the binary: the terminfo source, shell completions, the Linux desktop entry and AppStream data, the macOS app bundle template, logos and scdoc man pages. | extra/alacritty.info, extra/completions, extra/linux, extra/osx, extra/logo, extra/man | `[{"at": "Makefile:10", "has": "TERMINFO = $(ASSETS_DIR)/alacritty.info"}, {"at": "extra/alacritty.info:1", "has": "alacritty terminal emulator"}]` |  |  |  |  |  |
| Packaging and CI | altro |  | Alacritty |  | The GitHub Actions workflows, the sourcehut build manifests and the Makefile that builds the macOS app bundle and disk image. | .github, .builds, Makefile | `[{"at": ".github/workflows/ci.yml:1", "has": "name: CI"}, {"at": "Makefile:45", "has": "app: $(APP_NAME)-native"}]` |  |  |  |  |  |
| Developer scripts | altro |  | Alacritty |  | Shell scripts for developers: a flamegraph recorder and three scripts that print colour test patterns inside a terminal. | scripts | `[{"at": "scripts/create-flamegraph.sh:22", "has": "cargo flamegraph --bin=alacritty"}]` |  |  |  |  |  |
| Entry point and options | funzionalità |  | Terminal application |  | The clap command line (options, the msg and migrate subcommands, per-window options parsed as TOML) and the main function that dispatches them and starts the application. | alacritty/src/cli.rs, alacritty/src/main.rs::main, alacritty/src/main.rs::alacritty, alacritty/src/main.rs::TemporaryFiles | `[{"at": "alacritty/src/cli.rs:235", "has": "pub enum Subcommands"}, {"at": "alacritty/src/main.rs:136", "has": "fn alacritty(mut options: Options)"}]` |  |  |  |  |  |
| Event processor | funzionalità |  | Terminal application |  | The winit application handler: dispatches window, IPC, configuration and terminal events to the window contexts and implements the actions behind key bindings (copy, paste, hints, new window). | alacritty/src/event.rs, alacritty/src/scheduler.rs | `[{"at": "alacritty/src/event.rs:87", "has": "pub struct Processor"}, {"at": "alacritty/src/event.rs:285", "has": "fn user_event"}]` |  |  |  |  |  |
| Input handling | funzionalità |  | Terminal application |  | Keyboard and mouse handling: bindings, selection, hint clicks and the bytes sent to the shell for each key. | alacritty/src/input | `[{"at": "alacritty/src/input/keyboard.rs:22", "has": "pub fn key_input"}]` |  |  |  |  |  |
| Terminal window | schermata |  | Terminal application | Desktop computer | A terminal window: the OpenGL-rendered grid with cursor, selection, search bar, hints, visual bell and message bar, and the per-window context that owns the terminal and its PTY loop. | alacritty/src/window_context.rs, alacritty/src/display, alacritty/src/renderer, alacritty/src/message_bar.rs, alacritty/res | `[{"at": "alacritty/src/display/mod.rs:342", "has": "pub struct Display"}, {"at": "alacritty/src/window_context.rs:366", "has": "pub fn draw"}]` |  |  |  |  |  |
| Configuration loader | funzionalità |  | Terminal application |  | Finds, reads and merges the TOML configuration with its imports into UiConfig, and applies command-line overrides. | alacritty/src/config | `[{"at": "alacritty/src/config/mod.rs:121", "has": "pub fn load(options: &mut Options)"}]` |  |  |  |  |  |
| Configuration watcher | funzionalità |  | Configuration loader |  | A notify watcher on the directories of the configuration files that asks for a reload after a debounce. | alacritty/src/config/monitor.rs | `[{"at": "alacritty/src/config/monitor.rs:33", "has": "pub fn new"}]` |  |  |  |  |  |
| Configuration migration | funzionalità |  | Terminal application |  | The alacritty migrate subcommand: converts a legacy YAML configuration to TOML and renames moved TOML keys, recursively through imports. | alacritty/src/migrate | `[{"at": "alacritty/src/migrate/mod.rs:16", "has": "pub fn migrate(options: MigrateOptions)"}]` |  |  |  |  |  |
| Message command | funzionalità |  | Terminal application |  | The alacritty msg subcommand (Unix only): finds the socket of a running Alacritty and sends it a JSON message, printing the reply of get-config. | alacritty/src/main.rs::msg, alacritty/src/polling/ipc.rs::send_message, alacritty/src/polling/ipc.rs::find_socket, alacritty/src/polling/ipc.rs::handle_reply | `[{"at": "alacritty/src/main.rs:97", "has": "fn msg(mut options: MessageOptions)"}, {"at": "alacritty/src/polling/ipc.rs:95", "has": "pub fn send_message"}]` |  |  |  |  |  |
| IPC and signal listener | servizio o API |  | Terminal application |  | A background thread (Unix only) that listens on the Unix socket for create-window, config and get-config messages and on a pipe for SIGINT and SIGTERM, and forwards them as events. | alacritty/src/polling/mod.rs, alacritty/src/polling/ipc.rs::IpcListener, alacritty/src/polling/ipc.rs::send_reply, alacritty/src/polling/signal.rs | `[{"at": "alacritty/src/polling/ipc.rs:24", "has": "pub struct IpcListener"}, {"at": "alacritty/src/polling/mod.rs:39", "has": "pub fn spawn("}]` |  |  |  |  |  |
| Clipboard | funzionalità |  | Terminal application |  | Access to the system clipboard and the X11 or Wayland primary selection through copypasta. | alacritty/src/clipboard.rs | `[{"at": "alacritty/src/clipboard.rs:15", "has": "pub struct Clipboard"}]` |  |  |  |  |  |
| Logger | funzionalità |  | Terminal application |  | The log backend: writes records to stdout and a temporary log file and sends errors and warnings to the message bar. | alacritty/src/logging.rs | `[{"at": "alacritty/src/logging.rs:61", "has": "pub fn initialize("}]` |  |  |  |  |  |
| Program launcher | funzionalità |  | Terminal application |  | Starts detached external programs: hint actions such as xdg-open, the bell command and new Alacritty instances. | alacritty/src/daemon.rs | `[{"at": "alacritty/src/daemon.rs:36", "has": "pub fn spawn_daemon"}]` |  |  |  |  |  |
| Configuration file | filesystem |  | Terminal application |  | alacritty.toml (or a legacy alacritty.yml) in the XDG configuration directories, $HOME or /etc/alacritty, or %APPDATA%\alacritty on Windows, with the files it imports. | alacritty/src/config/mod.rs::installed_config, alacritty/src/config/mod.rs::deserialize_config | `[{"at": "alacritty/src/config/mod.rs:367", "has": "$XDG_CONFIG_HOME/alacritty/alacritty.toml"}]` |  |  |  |  |  |
| Log file | filesystem |  | Terminal application |  | Alacritty-<pid>.log in the temporary directory, created on the first record and deleted at exit unless persistent logging is on. | alacritty/src/logging.rs::OnDemandLogFile | `[{"at": "alacritty/src/logging.rs:201", "has": "Alacritty-{}.log"}]` |  |  |  |  |  |
| IPC socket file | filesystem |  | Terminal application |  | The Unix socket Alacritty-<display>-<pid>.sock in the XDG runtime directory (or the temporary directory), removed at exit. | alacritty/src/polling/ipc.rs::socket_dir, alacritty/src/polling/ipc.rs::socket_prefix | `[{"at": "alacritty/src/polling/ipc.rs:225", "has": "format!(\"Alacritty-{}\""}]` |  |  |  |  |  |
| Terminal state | funzionalità |  | Terminal emulation library |  | Term and its grid with scrollback: applies parsed escape sequences, and holds selection, regex search and vi-mode cursor. | alacritty_terminal/src/term, alacritty_terminal/src/grid, alacritty_terminal/src/selection.rs, alacritty_terminal/src/vi_mode.rs, alacritty_terminal/src/index.rs | `[{"at": "alacritty_terminal/src/term/mod.rs:268", "has": "pub struct Term<T>"}, {"at": "alacritty_terminal/src/grid/mod.rs:110", "has": "pub struct Grid<T>"}]` |  |  |  |  |  |
| PTY event loop | funzionalità |  | Terminal emulation library |  | The PTY reader thread: polls the pseudoterminal, feeds its output through the vte parser into the terminal state, writes queued input and wakes the window. | alacritty_terminal/src/event_loop.rs, alacritty_terminal/src/event.rs, alacritty_terminal/src/sync.rs, alacritty_terminal/src/thread.rs | `[{"at": "alacritty_terminal/src/event_loop.rs:46", "has": "pub struct EventLoop"}, {"at": "alacritty_terminal/src/event_loop.rs:205", "has": "pub fn spawn"}]` |  |  |  |  |  |
| Pseudoterminal | funzionalità |  | Terminal emulation library |  | Creates the pseudoterminal (openpty on Unix, ConPTY on Windows), spawns the shell on its other side and sets TERM and COLORTERM. | alacritty_terminal/src/tty | `[{"at": "alacritty_terminal/src/tty/unix.rs:195", "has": "pub fn new(config: &Options"}, {"at": "alacritty_terminal/src/tty/windows/conpty.rs:110", "has": "pub fn new(config: &Options"}]` |  |  |  |  |  |
| Reference tests | altro |  | Terminal emulation library |  | Replays each recorded session through the parser and compares the resulting grid with the recorded one. | alacritty_terminal/tests/ref.rs | `[{"at": "alacritty_terminal/tests/ref.rs:100", "has": "fn ref_test(dir: &Path)"}]` |  |  |  |  |  |
| Reference test recordings | filesystem |  | Terminal emulation library |  | 45 recorded sessions, each an alacritty.recording of raw PTY bytes with the grid.json, size.json and config.json written by alacritty --ref-test. | alacritty_terminal/tests/ref | `[{"at": "alacritty_terminal/tests/ref.rs:101", "has": "alacritty.recording"}]` |  |  |  |  |  |
| CI workflow | altro |  | Packaging and CI | Github Actions | Runs cargo test (stable, without default features of alacritty_terminal, and on the minimum Rust version) and clippy on Windows and macOS, and cross-checks the macOS x86_64 build. | .github/workflows/ci.yml | `[{"at": ".github/workflows/ci.yml:19", "has": "run: cargo test"}]` |  |  |  |  |  |
| Release workflow | altro |  | Packaging and CI | Github Actions | On a version tag: tests and builds release binaries for macOS (universal DMG through the Makefile), Windows (portable exe and WiX MSI) and Linux (man pages, terminfo, completions, logo), and uploads them to a draft GitHub release. | .github/workflows/release.yml, .github/workflows/upload_asset.sh, Makefile, alacritty/windows/wix | `[{"at": ".github/workflows/release.yml:5", "has": "tags: [\"v[0-9]+.[0-9]+.[0-9]+*\"]"}]` |  |  |  |  |  |
| SourceHut build manifests | altro |  | Packaging and CI | SourceHut builds | Arch Linux and FreeBSD builds: rustfmt check on nightly, man page validation with scdoc, cargo test on stable and on the minimum Rust version, clippy, and the wayland-only and x11-only feature builds. | .builds | `[{"at": ".builds/linux.yml:1", "has": "image: archlinux"}, {"at": ".builds/freebsd.yml:1", "has": "image: freebsd/latest"}]` |  |  |  |  |  |
| User | attore | external |  |  | The person who types in the terminal windows and runs the alacritty command and its subcommands. |  | `[{"at": "alacritty/src/input/keyboard.rs:22", "has": "pub fn key_input"}]` | alacritty/src/input/keyboard.rs:22, alacritty/src/main.rs:84 |  |  |  |  |
| Developer | attore | external |  |  | A contributor who records reference tests and profiles Alacritty. |  | `[{"at": "CONTRIBUTING.md:66", "has": "To record a new ref test"}]` | CONTRIBUTING.md:66, scripts/README.md:11 |  |  |  |  |
| Desktop computer | dispositivo | external |  |  | The Linux or BSD (X11 or Wayland), macOS or Windows computer: its display server, GPU through OpenGL/EGL/GLX/WGL, keyboard, clipboard, signals and the programs it opens. |  | `[{"at": "alacritty/Cargo.toml:89", "has": "default = [\"wayland\", \"x11\"]"}]` | alacritty/Cargo.toml:89, alacritty/src/renderer/platform.rs:21, alacritty/src/clipboard.rs:13 |  |  |  |  |
| Shell | altro | external |  |  | The program Alacritty starts in each window: $SHELL, the user's login shell, or the command given with -e. |  | `[{"at": "alacritty_terminal/src/tty/unix.rs:149", "has": "env::var(\"SHELL\")"}]` | alacritty_terminal/src/tty/unix.rs:149, alacritty_terminal/src/tty/unix.rs:288 | provider | program run inside the terminal (the login shell or the -e command) | child process attached to the slave side of a pseudoterminal |  |
| GitHub | servizio o API | external |  |  | The repository host whose Releases API receives the built artifacts. |  | `[{"at": ".github/workflows/upload_asset.sh:35", "has": "https://api.github.com/repos/$repo/releases"}]` | .github/workflows/upload_asset.sh:35, .github/workflows/release.yml:5 | provider | source repository and host of the release downloads | REST API calls with curl that create a draft release and upload assets; tag pushes that start workflows | github |
| Github Actions | servizio o API | external |  |  | Runs the CI and release workflows on Windows, macOS and Ubuntu runners. |  | `[{"at": ".github/workflows/ci.yml:3", "has": "on: [push, pull_request]"}]` | .github/workflows/ci.yml:14, .github/workflows/release.yml:13 | provider | CI and release build runner | workflow YAML run on push, pull request and version tags | github.actions |
| SourceHut builds | servizio o API | external |  |  | The builds.sr.ht service that runs the manifests of .builds/. |  | `[{"at": ".builds/linux.yml:14", "has": "https://github.com/alacritty/alacritty"}]` | .builds/linux.yml:14, .builds/freebsd.yml:14 | provider | Linux and FreeBSD CI runner | build manifests that clone the GitHub repository and run shell tasks |  |

## 4. Flows

### Shell session in a terminal window

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | User, Input handling, PTY event loop, Pseudoterminal, Shell, Terminal state, Event processor, Terminal window, Desktop computer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | a key typed in a terminal window |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Desktop computer | the shell's output drawn in the window |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Input handling | key press | attiva | alacritty/src/input/keyboard.rs:22 | pub fn key_input |
| 2 | Input handling | PTY event loop | bytes encoding the key | chiama | alacritty/src/input/keyboard.rs:101 | self.ctx.write_to_pty(bytes) |
| 3 | PTY event loop | Pseudoterminal | queued input bytes | scrive | alacritty_terminal/src/event_loop.rs:179 | self.pty.writer().write( |
| 4 | Pseudoterminal | Shell | input on the slave side of the pseudoterminal | trasferisce | alacritty_terminal/src/tty/unix.rs:196 | openpty(None |
| 5 | Shell | Pseudoterminal | program output with escape sequences | trasferisce | alacritty_terminal/src/tty/unix.rs:196 | openpty(None |
| 6 | Pseudoterminal | PTY event loop | output bytes | legge | alacritty_terminal/src/event_loop.rs:122 | self.pty.reader().read( |
| 7 | PTY event loop | Terminal state | parsed text and escape sequences | scrive | alacritty_terminal/src/event_loop.rs:154 | state.parser.advance(&mut **terminal |
| 8 | PTY event loop | Event processor | wakeup event | attiva | alacritty_terminal/src/event_loop.rs:167 | send_event(Event::Wakeup) |
| 9 | Event processor | Terminal window | redraw request | chiama | alacritty/src/event.rs:413 | request_redraw() |
| 10 | Terminal state | Terminal window | visible grid cells and cursor | legge | alacritty/src/window_context.rs:390 | let terminal = self.terminal.lock(); |
| 11 | Terminal window | Desktop computer | rendered frame | scrive | alacritty/src/display/mod.rs:618 | surface.swap_buffers(context) |

### Terminal window opening at startup

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Entry point and options, Logger, Log file, Configuration loader, Configuration file, IPC and signal listener, IPC socket file, Event processor, Terminal window, Desktop computer, Pseudoterminal, Shell, PTY event loop |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Entry point and options | alacritty started without a subcommand |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Desktop computer | a terminal window opened |
| state change | Shell | the shell running in the window |
| state change | Log file | the log file written in the temporary directory |
| state change | IPC socket file | the IPC socket created (Unix only) |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Entry point and options | Logger | log level and event proxy | chiama | alacritty/src/main.rs:141 | logging::initialize(&options |
| 2 | Logger | Log file | log records | scrive | alacritty/src/logging.rs:217 | create_new(true).open(&self.path) |
| 3 | Entry point and options | Configuration loader | command-line options | chiama | alacritty/src/main.rs:163 | config::load(&mut options) |
| 4 | Configuration file | Configuration loader | TOML configuration | legge | alacritty/src/config/mod.rs:212 | fs::read_to_string(path) |
| 5 | Entry point and options | IPC and signal listener | configuration, options and event proxy for the I/O thread | chiama | alacritty/src/main.rs:190 | IoListener::spawn(&config, &options |
| 6 | IPC and signal listener | IPC socket file | bound Unix socket | scrive | alacritty/src/polling/ipc.rs:38 | UnixListener::bind(path) |
| 7 | Entry point and options | Event processor | loaded configuration and options | chiama | alacritty/src/main.rs:208 | Processor::new(config, options |
| 8 | Event processor | Terminal window | initial window options | chiama | alacritty/src/event.rs:156 | WindowContext::initial( |
| 9 | Terminal window | Desktop computer | window and OpenGL display request | chiama | alacritty/src/window_context.rs:95 | create_gl_display( |
| 10 | Terminal window | Pseudoterminal | shell options and window size | chiama | alacritty/src/window_context.rs:201 | tty::new(&pty_config |
| 11 | Pseudoterminal | Shell | spawned child process | attiva | alacritty_terminal/src/tty/unix.rs:288 | match builder.spawn() |
| 12 | Terminal window | PTY event loop | terminal and PTY handed to the I/O thread | chiama | alacritty/src/window_context.rs:214 | PtyEventLoop::new( |

### Configuration reload on file change

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, tecnico |
| nodes | Configuration file, Configuration watcher, Event processor, Configuration loader, Terminal window |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Configuration file | the user saves alacritty.toml or an imported file |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Terminal window | every window redrawn with the new configuration |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Configuration file | Configuration watcher | change events on the configuration directories | legge | alacritty/src/config/monitor.rs:87 | watcher.watch(parent |
| 2 | Configuration watcher | Event processor | ConfigReload event | attiva | alacritty/src/config/monitor.rs:139 | EventType::ConfigReload( |
| 3 | Event processor | Configuration loader | path of the primary configuration file | chiama | alacritty/src/event.rs:353 | config::reload(&path |
| 4 | Configuration file | Configuration loader | TOML configuration and its imports | legge | alacritty/src/config/mod.rs:212 | fs::read_to_string(path) |
| 5 | Event processor | Terminal window | new configuration | chiama | alacritty/src/event.rs:368 | window_context.update_config( |

### Window creation over IPC

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Message command, IPC socket file, IPC and signal listener, Event processor, Terminal window |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | User | alacritty msg create-window |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Terminal window | a new window in the running Alacritty process |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Message command | alacritty msg create-window | attiva | alacritty/src/main.rs:86 | Subcommands::Msg(options) |
| 2 | IPC socket file | Message command | path of a live Alacritty socket | legge | alacritty/src/polling/ipc.rs:189 | fs::read_dir(socket_dir()) |
| 3 | Message command | IPC and signal listener | JSON CreateWindow message | chiama | alacritty/src/polling/ipc.rs:100 | socket.write_all(message_json.as_bytes()) |
| 4 | IPC and signal listener | Event processor | CreateWindow event | attiva | alacritty/src/polling/ipc.rs:73 | EventType::CreateWindow(options) |
| 5 | Event processor | Terminal window | window options | chiama | alacritty/src/event.rs:388 | self.create_window(event_loop, options) |

### Window option override over IPC

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, Message command, IPC and signal listener, Event processor, Entry point and options, Configuration library, Terminal window |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | User | alacritty msg config |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Terminal window | the window redrawn with the overridden options |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Message command | alacritty msg config with TOML options | attiva | alacritty/src/main.rs:86 | Subcommands::Msg(options) |
| 2 | Message command | IPC and signal listener | JSON Config message | chiama | alacritty/src/polling/ipc.rs:100 | socket.write_all(message_json.as_bytes()) |
| 3 | IPC and signal listener | Event processor | IpcConfig event for one or all windows | attiva | alacritty/src/polling/ipc.rs:79 | EventType::IpcConfig(ipc_config) |
| 4 | Event processor | Entry point and options | options to parse as TOML | chiama | alacritty/src/event.rs:296 | ParsedOptions::from_options(&ipc_config.options) |
| 5 | Entry point and options | Configuration library | parsed values replacing configuration fields | chiama | alacritty/src/cli.rs:385 | config.replace(parsed.clone()) |
| 6 | Event processor | Terminal window | per-window option overrides | chiama | alacritty/src/event.rs:307 | window_context.add_window_config( |

### Configuration query over IPC

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, Message command, IPC and signal listener, Event processor |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | User | alacritty msg get-config |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | User | the effective configuration as JSON on stdout |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Message command | alacritty msg get-config | attiva | alacritty/src/main.rs:86 | Subcommands::Msg(options) |
| 2 | Message command | IPC and signal listener | JSON GetConfig message | chiama | alacritty/src/polling/ipc.rs:100 | socket.write_all(message_json.as_bytes()) |
| 3 | IPC and signal listener | Event processor | IpcGetConfig event with the open stream | attiva | alacritty/src/polling/ipc.rs:85 | EventType::IpcGetConfig(Arc::new(stream)) |
| 4 | Event processor | Message command | configuration of the window as JSON | trasferisce | alacritty/src/event.rs:340 | ipc::send_reply(&mut stream, SocketReply::GetConfig(config_json)) |
| 5 | Message command | User | configuration printed on stdout | trasferisce | alacritty/src/polling/ipc.rs:129 | println!("{config}") |

### Configuration file migration

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | User, Entry point and options, Configuration migration, Configuration file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | User | alacritty migrate |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Configuration file | configuration rewritten in the current TOML format |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Entry point and options | alacritty migrate | attiva | alacritty/src/main.rs:87 | Subcommands::Migrate(options) |
| 2 | Entry point and options | Configuration migration | migrate options | chiama | alacritty/src/main.rs:87 | migrate::migrate(options) |
| 3 | Configuration file | Configuration migration | current TOML or YAML configuration | legge | alacritty/src/migrate/mod.rs:89 | fs::read_to_string(path) |
| 4 | Configuration migration | Configuration file | migrated TOML replacing the file atomically | scrive | alacritty/src/migrate/mod.rs:242 | tmp.persist(path) |

### URL opening from a hint

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Event processor, Terminal state, Program launcher, Desktop computer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | a URL hint selected with the keyboard or the mouse |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Desktop computer | the URL opened by the desktop's default handler |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Event processor | hint label typed or hint clicked | attiva | alacritty/src/event.rs:1226 | hint_state.keyboard_input |
| 2 | Terminal state | Event processor | text of the matched URL | legge | alacritty/src/event.rs:1240 | hint.text(self.terminal) |
| 3 | Event processor | Program launcher | program and URL | chiama | alacritty/src/event.rs:1250 | self.spawn_daemon(command.program(), &args) |
| 4 | Program launcher | Desktop computer | xdg-open or open process with the URL | attiva | alacritty/src/daemon.rs:45 | Command::new(program) |

### Selection copy to the clipboard

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Input handling, Event processor, Terminal state, Clipboard, Desktop computer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | the Copy key binding |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Desktop computer | the selection in the system clipboard |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Input handling | copy binding | attiva | alacritty/src/input/mod.rs:323 | Action::Copy => ctx.copy_selection(ClipboardType::Clipboard) |
| 2 | Input handling | Event processor | copy request | chiama | alacritty/src/input/mod.rs:323 | ctx.copy_selection( |
| 3 | Terminal state | Event processor | selected text | legge | alacritty/src/event.rs:745 | self.terminal.selection_to_string() |
| 4 | Event processor | Clipboard | selected text | chiama | alacritty/src/event.rs:753 | self.clipboard.store(ty, text) |
| 5 | Clipboard | Desktop computer | clipboard contents | scrive | alacritty/src/clipboard.rs:65 | set_contents(text.into()) |

### Log message display

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Logger, Log file, Event processor, Terminal window |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Logger | an error or warning logged by any part of the application |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Terminal window | the message bar with the error and the log file path |
| state change | Log file | the record appended to the log file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Logger | Log file | formatted log record | scrive | alacritty/src/logging.rs:217 | create_new(true).open(&self.path) |
| 2 | Logger | Event processor | Message event for an error or warning | attiva | alacritty/src/logging.rs:123 | EventType::Message(message) |
| 3 | Event processor | Terminal window | message bar entry | chiama | alacritty/src/event.rs:1864 | self.ctx.message_buffer.push(message) |

### Shutdown on a termination signal

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Desktop computer, IPC and signal listener, Event processor, Entry point and options, IPC socket file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Desktop computer | SIGINT or SIGTERM delivered to the process |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | IPC socket file | socket removed and the process exited |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop computer | IPC and signal listener | SIGINT or SIGTERM | attiva | alacritty/src/polling/signal.rs:21 | pipe::register(SIGINT |
| 2 | IPC and signal listener | Event processor | Shutdown event | attiva | alacritty/src/polling/signal.rs:29 | EventType::Shutdown |
| 3 | Event processor | Entry point and options | end of the event loop | attiva | alacritty/src/event.rs:394 | event_loop.exit() |
| 4 | Entry point and options | IPC socket file | removal of the socket file | scrive | alacritty/src/main.rs:120 | fs::remove_file(socket_path) |

### Reference test recording

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, PTY event loop, Terminal window, Reference test recordings, Reference tests |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | alacritty --ref-test, then the files copied to alacritty_terminal/tests/ref/NAME |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Reference tests | a regression test that replays the session and compares grids |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | PTY event loop | alacritty --ref-test session | attiva | alacritty/src/window_context.rs:219 | config.debug.ref_test |
| 2 | PTY event loop | Reference test recordings | raw PTY bytes | scrive | alacritty_terminal/src/event_loop.rs:222 | File::create("./alacritty.recording") |
| 3 | Terminal window | Reference test recordings | final grid, size and history size | scrive | alacritty/src/window_context.rs:516 | File::create("./grid.json") |
| 4 | Reference test recordings | Reference tests | recording and expected grid | legge | alacritty_terminal/tests/ref.rs:101 | read_u8(dir.join("alacritty.recording")) |

### Continuous integration on GitHub Actions

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, CI workflow, Terminal application, Terminal emulation library |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | push or pull request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | CI workflow | test and clippy status on Windows and macOS |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | CI workflow | push or pull request | attiva | .github/workflows/ci.yml:3 | on: [push, pull_request] |
| 2 | CI workflow | Terminal application | cargo test and clippy of the workspace | chiama | .github/workflows/ci.yml:19 | run: cargo test |
| 3 | CI workflow | Terminal emulation library | tests without default features | chiama | .github/workflows/ci.yml:21 | cargo test -p alacritty_terminal --no-default-features |

### Build checks on SourceHut

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | SourceHut builds, SourceHut build manifests, Terminal application, Desktop integration files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | SourceHut builds | a build job on the Arch Linux and FreeBSD images |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | SourceHut build manifests | format, test, lint and man page status |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | SourceHut builds | SourceHut build manifests | clone of the repository and build job | attiva | .builds/linux.yml:14 | https://github.com/alacritty/alacritty |
| 2 | SourceHut build manifests | Terminal application | rustfmt, cargo test, clippy and single-backend feature builds | chiama | .builds/linux.yml:47 | cargo test --no-default-features --features=wayland |
| 3 | Desktop integration files | SourceHut build manifests | man page sources validated by scdoc | legge | .builds/linux.yml:28 | extra/man/alacritty.1.scd \| scdoc |

### Tagged release packaging

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, Release workflow, Terminal application, Desktop integration files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | a tag vX.Y.Z pushed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | assets uploaded to a draft release of the tag |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Release workflow | version tag push | attiva | .github/workflows/release.yml:5 | tags: ["v[0-9]+.[0-9]+.[0-9]+*"] |
| 2 | Release workflow | Terminal application | release builds and tests | chiama | .github/workflows/release.yml:52 | run: cargo build --release |
| 3 | Desktop integration files | Release workflow | man pages, logo, terminfo and completions | legge | .github/workflows/release.yml:84 | scdoc < extra/man/alacritty.1.scd |
| 4 | Release workflow | GitHub | DMG, portable exe, MSI installers and Linux assets | scrive | .github/workflows/upload_asset.sh:89 | $upload_url?name=$file_name |

### Flamegraph profiling

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Developer scripts, Terminal application |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | scripts/create-flamegraph.sh |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Developer scripts | a flamegraph SVG of the session |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Developer scripts | ./create-flamegraph.sh | attiva | scripts/create-flamegraph.sh:22 | cargo flamegraph --bin=alacritty |
| 2 | Developer scripts | Terminal application | run of the alacritty binary under perf | chiama | scripts/create-flamegraph.sh:22 | cargo flamegraph --bin=alacritty -- $@ |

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
| cargo-crate | alacritty | alacritty/Cargo.toml |
| cargo-crate | alacritty_terminal | alacritty_terminal/Cargo.toml |
| cargo-crate | alacritty_config | alacritty_config/Cargo.toml |
| cargo-crate | alacritty_config_derive | alacritty_config_derive/Cargo.toml |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies |
| --- | --- | --- | --- | --- | --- | --- | --- |
| alacritty | alacritty | cargo | alacritty/Cargo.toml | Cargo.lock | rust, glsl, xml, windows-resource | `[{"tool": "rust", "version": "1.85.0", "declared_in": "Cargo.toml:12"}, {"tool": "rust-edition", "version": "2024", "declared_in": "Cargo.toml:11"}, {"tool": "macos-deployment-target", "version": "10.12", "declared_in": "Makefile:39"}, {"tool": "wix", "version": "4.0.5", "declared_in": ".github/workflows/release.yml:59"}]` | rust, cargo, cargo-features, build-script, winit, glutin, opengl, glsl, egl, glx, wgl, x11, wayland, crossfont, freetype, fontconfig, clap, clap_complete, serde, serde_json, serde_yaml, toml, toml_edit, notify, polling, signal-hook, unix-socket-ipc, copypasta, xdg, png, objc2, appkit, windows-sys, win32, embed-resource, gl_generator, tempfile, log, parking_lot, unicode-width, terminfo, scdoc, make, wix, dmg, cargo-test, github-actions, sourcehut-builds |
| alacritty_terminal | alacritty_terminal | cargo | alacritty_terminal/Cargo.toml | Cargo.lock | rust, json | `[{"tool": "rust", "version": "1.85.0", "declared_in": "Cargo.toml:12"}, {"tool": "rust-edition", "version": "2024", "declared_in": "Cargo.toml:11"}]` | rust, cargo, cargo-features, vte, ansi-escape-sequences, regex-automata, parking_lot, polling, rustix, rustix-openpty, pty, conpty, windows-sys, miow, piper, signal-hook, serde, base64, unicode-width, log, serde_json, cargo-test |
| alacritty_config | alacritty_config | cargo | alacritty_config/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "1.85.0", "declared_in": "Cargo.toml:12"}, {"tool": "rust-edition", "version": "2024", "declared_in": "Cargo.toml:11"}]` | rust, cargo, serde, toml, log, cargo-test |
| alacritty_config_derive | alacritty_config_derive | cargo | alacritty_config_derive/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "1.85.0", "declared_in": "Cargo.toml:12"}, {"tool": "rust-edition", "version": "2024", "declared_in": "Cargo.toml:11"}]` | rust, cargo, proc-macro, syn, quote, proc-macro2, serde, toml, log, cargo-test |

## 7. Edges between modules

| kind | from | to | at | note |
| --- | --- | --- | --- | --- |
| dependency | alacritty | alacritty_terminal | alacritty/Cargo.toml:13 | path dependency ../alacritty_terminal |
| dependency | alacritty | alacritty_config_derive | alacritty/Cargo.toml:17 | path dependency; the proc-macro derives ConfigDeserialize and SerdeReplace for the configuration structs |
| dependency | alacritty | alacritty_config | alacritty/Cargo.toml:21 | path dependency; SerdeReplace applies command-line and IPC overrides (alacritty/src/cli.rs:385) |
| dev_dependency | alacritty_config | alacritty_config_derive | alacritty_config/Cargo.toml:18 | only for the tests of alacritty_config |
| dev_dependency | alacritty_config_derive | alacritty_config | alacritty_config_derive/Cargo.toml:20 | only for alacritty_config_derive/tests/config.rs |

## 8. External services and projects

| name | type | declared_in | registry | url | used_by |
| --- | --- | --- | --- | --- | --- |
|  | servizio o API | .github/workflows/upload_asset.sh:9, .github/workflows/upload_asset.sh:35, .github/workflows/upload_asset.sh:56 | github | https://api.github.com/repos/alacritty/alacritty/releases | .github/workflows/upload_asset.sh, .github/workflows/release.yml |
| GitHub (x11-clipboard git source) | servizio o API | Cargo.toml:25, Cargo.lock:2730 | github | https://github.com/quininer/x11-clipboard.git | Cargo.toml |
|  | servizio o API | .github/workflows/ci.yml:1, .github/workflows/release.yml:1 | github.actions |  | .github/workflows/ci.yml, .github/workflows/release.yml |
| SourceHut builds | servizio o API | .builds/linux.yml:1, .builds/freebsd.yml:1 |  |  | .builds/linux.yml, .builds/freebsd.yml |
| Shell | altro | alacritty_terminal/src/tty/unix.rs:149, alacritty_terminal/src/tty/windows/mod.rs:159 |  |  | alacritty_terminal/src/tty/unix.rs::new, alacritty_terminal/src/tty/windows/conpty.rs::new |
| Desktop computer | dispositivo | alacritty/src/config/ui_config.rs:270, alacritty/src/config/ui_config.rs:272, alacritty/src/clipboard.rs:13 |  |  | alacritty/src/daemon.rs::spawn_daemon, alacritty/src/clipboard.rs::Clipboard, alacritty/src/renderer/platform.rs::create_gl_display |

## 9. Entry points

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| alacritty | alacritty/src/main.rs::main | alacritty/src/main.rs:69 | the alacritty binary; dispatches to the terminal, msg or migrate |

### build_script

| module | what | symbol | at |
| --- | --- | --- | --- |
| alacritty | sets VERSION with the git commit, writes gl_bindings.rs into OUT_DIR with gl_generator, and on Windows embeds alacritty/windows/alacritty.rc | alacritty/build.rs::main | alacritty/build.rs:8 |

### proc_macro

| module | what | symbol | at |
| --- | --- | --- | --- |
| alacritty_config_derive | #[derive(ConfigDeserialize)] | alacritty_config_derive/src/lib.rs::derive_config_deserialize | alacritty_config_derive/src/lib.rs:18 |
| alacritty_config_derive | #[derive(SerdeReplace)] | alacritty_config_derive/src/lib.rs::derive_serde_replace | alacritty_config_derive/src/lib.rs:23 |

### cli

| module | command | role | handler | at |
| --- | --- | --- | --- | --- |
| alacritty | alacritty | open a terminal window (or start a window-less daemon with --daemon) | alacritty/src/main.rs::alacritty | alacritty/src/main.rs:88 |
| alacritty | alacritty msg create-window | ask a running instance for a new window (Unix only) | alacritty/src/main.rs::msg | alacritty/src/cli.rs:259 |
| alacritty | alacritty msg config | override options of one or all windows of a running instance | alacritty/src/main.rs::msg | alacritty/src/cli.rs:262 |
| alacritty | alacritty msg get-config | print the effective configuration of a window as JSON | alacritty/src/main.rs::msg | alacritty/src/cli.rs:265 |
| alacritty | alacritty migrate | migrate the configuration file to the current TOML format | alacritty/src/migrate/mod.rs::migrate | alacritty/src/main.rs:87 |

### ipc

| module | method | declared_in | transport | handler | at |
| --- | --- | --- | --- | --- | --- |
| alacritty | CreateWindow | alacritty/src/cli.rs:259 | Unix socket, one JSON SocketMessage per connection | alacritty/src/polling/ipc.rs::process_message | alacritty/src/polling/ipc.rs:72 |
| alacritty | Config | alacritty/src/cli.rs:262 | Unix socket, one JSON SocketMessage per connection | alacritty/src/polling/ipc.rs::process_message | alacritty/src/polling/ipc.rs:76 |
| alacritty | GetConfig | alacritty/src/cli.rs:265 | Unix socket, one JSON SocketMessage per connection, JSON SocketReply | alacritty/src/polling/ipc.rs::process_message | alacritty/src/polling/ipc.rs:82 |

### screen

| name | module | title | at |
| --- | --- | --- | --- |
| Terminal window | alacritty | Alacritty (or the title set by the shell) | alacritty/src/window_context.rs:74 |

### event

| name | kind | module | handler | at |
| --- | --- | --- | --- | --- |
| SIGINT and SIGTERM | signal | alacritty | alacritty/src/polling/signal.rs::process_signal | alacritty/src/polling/signal.rs:21 |
| configuration file change | file_watch | alacritty | alacritty/src/config/monitor.rs::new | alacritty/src/config/monitor.rs:87 |
| winit window, keyboard and mouse events | window_event | alacritty | alacritty/src/event.rs::window_event | alacritty/src/event.rs:249 |
| terminal, IPC, configuration and timer events | user_event | alacritty | alacritty/src/event.rs::user_event | alacritty/src/event.rs:285 |

### test

| module | at | symbol | runner | tests | note |
| --- | --- | --- | --- | --- | --- |
| alacritty | alacritty/src/cli.rs:442 | alacritty/src/cli.rs::tests | cargo test | 12 | includes completions(), which compares extra/completions with clap_complete output through the alacritty/extra symlink |
| alacritty | alacritty/src/config/bindings.rs:1267 | alacritty/src/config/bindings.rs::tests | cargo test | 16 |  |
| alacritty | alacritty/src/config/mod.rs:410 | alacritty/src/config/mod.rs::tests | cargo test | 3 |  |
| alacritty | alacritty/src/config/serde_utils.rs:39 | alacritty/src/config/serde_utils.rs::tests | cargo test | 3 |  |
| alacritty | alacritty/src/config/ui_config.rs:702 | alacritty/src/config/ui_config.rs::tests | cargo test | 4 |  |
| alacritty | alacritty/src/display/damage.rs:305 | alacritty/src/display/damage.rs::tests | cargo test | 3 |  |
| alacritty | alacritty/src/display/hint.rs:599 | alacritty/src/display/hint.rs::tests | cargo test | 4 |  |
| alacritty | alacritty/src/input/mod.rs:1292 | alacritty/src/input/mod.rs::tests | cargo test | 2 | plus the tests generated by the test_clickstate! and test_process_binding! macros of the same module |
| alacritty | alacritty/src/message_bar.rs:198 | alacritty/src/message_bar.rs::tests | cargo test | 15 |  |
| alacritty | alacritty/src/migrate/mod.rs:285 | alacritty/src/migrate/mod.rs::tests | cargo test | 2 |  |
| alacritty | alacritty/src/renderer/text/builtin_font.rs:1003 | alacritty/src/renderer/text/builtin_font.rs::tests | cargo test | 2 |  |
| alacritty | alacritty/src/string.rs:168 | alacritty/src/string.rs::tests | cargo test | 2 |  |
| alacritty | alacritty/src/macos/proc.rs:155 | alacritty/src/macos/proc.rs::tests | cargo test | 1 | compiled only on macOS |
| alacritty_terminal | alacritty_terminal/src/term/mod.rs:2521 | alacritty_terminal/src/term/mod.rs::tests | cargo test | 23 |  |
| alacritty_terminal | alacritty_terminal/src/term/search.rs:695 | alacritty_terminal/src/term/search.rs::tests | cargo test | 33 |  |
| alacritty_terminal | alacritty_terminal/src/term/cell.rs:307 | alacritty_terminal/src/term/cell.rs::tests | cargo test | 3 |  |
| alacritty_terminal | alacritty_terminal/src/grid/tests.rs:26 | alacritty_terminal/src/grid/tests.rs | cargo test | 12 |  |
| alacritty_terminal | alacritty_terminal/src/grid/storage.rs:292 | alacritty_terminal/src/grid/storage.rs::tests | cargo test | 14 |  |
| alacritty_terminal | alacritty_terminal/src/selection.rs:413 | alacritty_terminal/src/selection.rs::tests | cargo test | 16 |  |
| alacritty_terminal | alacritty_terminal/src/vi_mode.rs:427 | alacritty_terminal/src/vi_mode.rs::tests | cargo test | 19 |  |
| alacritty_terminal | alacritty_terminal/src/index.rs:357 | alacritty_terminal/src/index.rs::tests | cargo test | 11 |  |
| alacritty_terminal | alacritty_terminal/src/tty/unix.rs:444 | alacritty_terminal/src/tty/unix.rs::test_get_pw_entry | cargo test | 1 | Unix only |
| alacritty_terminal | alacritty_terminal/src/tty/windows/mod.rs:187 | alacritty_terminal/src/tty/windows/mod.rs::test | cargo test | 2 | Windows only |
| alacritty_terminal | alacritty_terminal/src/tty/windows/child.rs:145 | alacritty_terminal/src/tty/windows/child.rs::tests | cargo test | 1 | Windows only |
| alacritty_terminal | alacritty_terminal/tests/ref.rs:30 | alacritty_terminal/tests/ref.rs::ref_test | cargo test | 45 | integration test generated by the ref_tests! macro, one per folder of alacritty_terminal/tests/ref; needs the serde feature (#![cfg(feature = "serde")]) |
| alacritty_config | alacritty_config/src/lib.rs:83 | alacritty_config/src/lib.rs::tests | cargo test | 1 |  |
| alacritty_config_derive | alacritty_config_derive/tests/config.rs:84 | alacritty_config_derive/tests/config.rs | cargo test | 7 |  |

### workflow

| module | what | at |
| --- | --- | --- |
| alacritty | CI on push and pull request: cargo test, no-default-features tests of alacritty_terminal, oldstable tests and clippy on Windows x64, Windows ARM and macOS; macOS x86_64 cross build | .github/workflows/ci.yml:3 |
| alacritty | release on a vX.Y.Z tag: macOS universal DMG, Windows portable exe and MSI for x64 and arm64, Linux man pages and assets, uploaded to a draft GitHub release | .github/workflows/release.yml:5 |
| alacritty | sourcehut Arch Linux tasks: rustup, rustfmt on nightly, man pages, test, oldstable, clippy, wayland-only and x11-only feature tests | .builds/linux.yml:19 |
| alacritty | sourcehut FreeBSD tasks: rustup, test, oldstable, clippy, wayland-only and x11-only feature tests | .builds/freebsd.yml:19 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| kind | method | external | url | caller | at | note |
| --- | --- | --- | --- | --- | --- | --- |
| http | GET | GitHub | https://api.github.com/repos/$repo/releases | .github/workflows/upload_asset.sh | .github/workflows/upload_asset.sh:35 | finds the upload URL of the draft release of the current tag; authenticated with the token passed as the second argument |
| http | POST | GitHub | https://api.github.com/repos/$repo/releases | .github/workflows/upload_asset.sh | .github/workflows/upload_asset.sh:56 | creates a draft release when none exists for the tag |
| http | POST | GitHub | $upload_url?name=$file_name | .github/workflows/upload_asset.sh | .github/workflows/upload_asset.sh:89 | uploads one asset as application/octet-stream |
| process_spawn |  | Shell |  | alacritty_terminal/src/tty/unix.rs::new | alacritty_terminal/src/tty/unix.rs:288 | spawns $SHELL (or /usr/bin/login on macOS, or the -e command) on the slave side of the pseudoterminal |
| process_spawn |  | Shell |  | alacritty_terminal/src/tty/windows/conpty.rs::new | alacritty_terminal/src/tty/windows/conpty.rs:110 | Windows: powershell by default (alacritty_terminal/src/tty/windows/mod.rs:159) inside a ConPTY |
| process_spawn |  | Desktop computer |  | alacritty/src/daemon.rs::spawn_daemon | alacritty/src/daemon.rs:45 | hint actions (xdg-open, open, cmd /c start), the bell command and new Alacritty instances, detached |

## 12. Stores

| store | kind | declared_in | path_note | writes | reads |
| --- | --- | --- | --- | --- | --- |
| alacritty.toml | filesystem | alacritty/src/config/mod.rs:373 | $XDG_CONFIG_HOME/alacritty/alacritty.toml, $XDG_CONFIG_HOME/alacritty.toml, $HOME/.config/alacritty/alacritty.toml, $HOME/.alacritty.toml, /etc/alacritty/alacritty.toml; %APPDATA%\alacritty\alacritty.toml on Windows; legacy alacritty.yml; plus its imports | alacritty/src/migrate/mod.rs:242 | alacritty/src/config/mod.rs:212, alacritty/src/migrate/mod.rs:89, alacritty/src/config/monitor.rs:87 |
| Alacritty-<pid>.log | filesystem | alacritty/src/logging.rs:201 | temporary directory; removed at exit unless debug.persistent_logging | alacritty/src/logging.rs:217, alacritty/src/main.rs:125 |  |
| Alacritty-<display>-<pid>.sock | unix_socket | alacritty/src/polling/mod.rs:51 | $XDG_RUNTIME_DIR/alacritty/ or the temporary directory; --socket overrides it; exported as ALACRITTY_SOCKET | alacritty/src/polling/ipc.rs:38, alacritty/src/polling/ipc.rs:208, alacritty/src/main.rs:120 | alacritty/src/polling/ipc.rs:183, alacritty/src/polling/ipc.rs:189 |
| Reference test recordings | filesystem | alacritty_terminal/src/event_loop.rs:222 | ./alacritty.recording, ./grid.json, ./size.json, ./config.json in the working directory of alacritty --ref-test; committed copies in alacritty_terminal/tests/ref/<name>/ | alacritty_terminal/src/event_loop.rs:150, alacritty/src/window_context.rs:516, alacritty/src/window_context.rs:520, alacritty/src/window_context.rs:524 | alacritty_terminal/tests/ref.rs:101, alacritty_terminal/tests/ref.rs:102, alacritty_terminal/tests/ref.rs:103, alacritty_terminal/tests/ref.rs:104 |
| System clipboard | os_clipboard | alacritty/src/clipboard.rs:15 | clipboard and the X11/Wayland primary selection through copypasta | alacritty/src/clipboard.rs:65 | alacritty/src/clipboard.rs:76 |
| Terminal state | memory | alacritty/src/window_context.rs:194 | Arc<FairMutex<Term>> shared by the PTY reader thread and the window | alacritty_terminal/src/event_loop.rs:154 | alacritty/src/window_context.rs:390 |
| Child process environment | environment | alacritty_terminal/src/tty/mod.rs:105 | variables Alacritty sets for the shell it spawns | alacritty_terminal/src/tty/mod.rs:105, alacritty_terminal/src/tty/mod.rs:108, alacritty/src/polling/ipc.rs:42, alacritty/src/logging.rs:204, alacritty_terminal/src/tty/unix.rs:230, alacritty_terminal/src/tty/unix.rs:234, alacritty/src/main.rs:174 |  |

## 13. Configuration

| name | at | keys | note |
| --- | --- | --- | --- |
| Cargo features of alacritty | alacritty/Cargo.toml:88 | default, x11, wayland, nightly |  |
| Cargo features of alacritty_terminal | alacritty_terminal/Cargo.toml:13 | default, serde |  |
| Release profile | Cargo.toml:14 | lto, debug, incremental |  |
| Workspace package settings | Cargo.toml:10 | edition, rust-version |  |
| rustfmt.toml | rustfmt.toml:1 |  | formatting rules; several of them are nightly-only, hence cargo +nightly fmt in .builds/linux.yml:25 |
| User configuration alacritty.toml | alacritty/src/config/ui_config.rs:180 |  | UiConfig sections (general, env, window, scrolling, font, colors, bell, selection, cursor, terminal, mouse, hints, keyboard, debug) documented in extra/man/alacritty.5.scd |
| Environment variables read at run time | alacritty/src/polling/ipc.rs:181 | ALACRITTY_SOCKET, ALACRITTY_WINDOW_ID, ALACRITTY_EXTRA_LOG_TARGETS, XDG_ACTIVATION_TOKEN, DESKTOP_STARTUP_ID, WAYLAND_DISPLAY, DISPLAY, HOME, USER, SHELL, TERMINFO, TERMINFO_DIRS, PREFIX |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | whole_system | runner | scope | also_in | needs | note | in_daodan | before | env | surface | shell | from_docs | configured_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests |  |  |  | . | cargo, test | ci | dichiarato | .github/workflows/ci.yml:19 | run: cargo test | Runs the unit tests of all four workspace crates and the 45 reference tests of alacritty_terminal. | yes | cargo test | unit | .github/workflows/ci.yml:25, .builds/linux.yml:34, .builds/linux.yml:40, .builds/freebsd.yml:24, .builds/freebsd.yml:30 | `{"tools": [{"name": "Rust toolchain with Cargo (rust-version 1.85.0)", "at": "Cargo.toml:12"}, {"name": "freetype, fontconfig, libxcb and libxkbcommon development packages on Linux and BSD", "at": ".builds/linux.yml:7"}]}` | ci.yml:25 and the oldstable tasks of .builds run it after switching to the rust-version of Cargo.toml (see the rustup default entry); the sourcehut tasks first cd into the clone folder named alacritty, which is the repository root. | not measured |  |  |  |  |  |  |
| tests |  |  |  | . | cargo, test, --release | ci | dichiarato | .github/workflows/release.yml:50 | run: cargo test --release | Runs the workspace tests in release mode before the Windows and Linux release builds. | yes | cargo test | unit | .github/workflows/release.yml:81 |  | The apt step is the Linux job's (release.yml:77-79); the Windows job runs it with no preparation. | not measured | `[{"root": ".", "argv": ["sudo", "apt", "update"], "declared_in": ".github/workflows/release.yml:77"}, {"root": ".", "argv": ["sudo", "apt", "install", "cmake", "pkg-config", "libfreetype6-dev", "libfontconfig1-dev", "libxcb-xfixes0-dev", "libxkbcommon-dev", "python3", "scdoc"], "declared_in": ".github/workflows/release.yml:78"}]` |  |  |  |  |  |
| tests |  |  |  | . | cargo, test, --release, --target=x86_64-apple-darwin | ci | dichiarato | .github/workflows/release.yml:22 | cargo test --release --target=x86_64-apple-darwin | Runs the workspace tests for the x86_64 macOS target in the macOS release job. | yes | cargo test | unit |  |  |  | not measured | `[{"root": ".", "argv": ["brew", "install", "scdoc"], "declared_in": ".github/workflows/release.yml:18"}, {"root": ".", "argv": ["rustup", "update", "&&", "rustup", "target", "add", "aarch64-apple-darwin", "&&", "rustup", "target", "add", "x86_64-apple-darwin"], "declared_in": ".github/workflows/release.yml:20"}]` |  |  |  |  |  |
| tests | alacritty_terminal |  |  | . | cargo, test, -p, alacritty_terminal, --no-default-features | ci | dichiarato | .github/workflows/ci.yml:21 | cargo test -p alacritty_terminal --no-default-features | Tests alacritty_terminal without its default serde feature. |  | cargo test | unit |  |  | Without serde the reference tests are compiled out (alacritty_terminal/tests/ref.rs:1). | not measured |  |  |  |  |  |  |
| tests | alacritty |  |  | alacritty | cargo, test, --no-default-features, --features=wayland | ci | dichiarato | .builds/linux.yml:47 | cargo test --no-default-features --features=wayland | Builds and tests the alacritty crate with only the Wayland backend, warnings as errors. |  | cargo test | unit | .builds/freebsd.yml:37 | `{"env": [{"name": "RUSTFLAGS", "at": ".builds/linux.yml:47"}]}` | The task runs cd alacritty/alacritty: the clone folder, then the crate folder. | not measured |  | `{"RUSTFLAGS": "-D warnings"}` |  |  |  |  |
| tests | alacritty |  |  | alacritty | cargo, test, --no-default-features, --features=x11 | ci | dichiarato | .builds/linux.yml:50 | cargo test --no-default-features --features=x11 | Builds and tests the alacritty crate with only the X11 backend, warnings as errors. |  | cargo test | unit | .builds/freebsd.yml:40 | `{"env": [{"name": "RUSTFLAGS", "at": ".builds/linux.yml:50"}]}` |  | not measured |  | `{"RUSTFLAGS": "-D warnings"}` |  |  |  |  |
| starts | alacritty | Terminal window |  | . | alacritty | project | dichiarato | extra/linux/Alacritty.desktop:4 | Exec=alacritty | The desktop entry's launch command: opens an Alacritty terminal window running the user's shell. |  |  |  | extra/linux/Alacritty.desktop:18 | `{"commands": [{"name": "cargo build --release", "at": "INSTALL.md:242"}], "files": [{"name": "the alacritty binary copied into $PATH", "at": "INSTALL.md:307"}], "tools": [{"name": "an X11 or Wayland display server and an OpenGL 3.3 or GLES2 driver", "at": "alacritty/Cargo.toml:89"}]}` | Line 18 is the New Terminal action of the same entry. The binary must be built and installed first (INSTALL.md:307-310 copy it into /usr/local/bin and install the entry with desktop-file-install); the macOS bundle names the same executable (extra/osx/Alacritty.app/Contents/Info.plist:8). | not measured |  |  | desktop |  |  |  |
| builds |  |  |  | . | cargo, build, --target=x86_64-apple-darwin | ci | dichiarato | .github/workflows/ci.yml:37 | cargo build --target=x86_64-apple-darwin | Cross-builds the workspace for x86_64 macOS on an ARM macOS runner. | yes |  |  |  |  |  | not measured | `[{"root": ".", "argv": ["rustup", "update", "&&", "rustup", "target", "add", "x86_64-apple-darwin"], "declared_in": ".github/workflows/ci.yml:35"}]` |  |  |  |  |  |
| builds |  |  |  | . | cargo, build, --release | ci | dichiarato | .github/workflows/release.yml:52 | run: cargo build --release | Builds the release binary target/release/alacritty(.exe) in the Windows release job. | yes |  |  |  |  |  | not measured |  |  |  |  |  |  |
| builds |  |  |  | . | cargo, build, --release, --target=aarch64-apple-darwin | ci | dichiarato | .github/workflows/release.yml:24 | cargo build --release --target=aarch64-apple-darwin | Builds the ARM macOS release binary in the macOS release job. | yes |  |  |  |  |  | not measured |  |  |  |  |  |  |
| builds | alacritty |  |  | . | make, dmg-universal | ci | dichiarato | .github/workflows/release.yml:26 | run: make dmg-universal | Builds the universal macOS binary, the Alacritty.app bundle and the Alacritty.dmg disk image. |  |  |  |  | `{"tools": [{"name": "scdoc", "at": ".github/workflows/release.yml:18"}, {"name": "Xcode command line tools (lipo, codesign, hdiutil, tic)", "at": "Makefile:43"}]}` |  | not measured |  |  |  |  |  |  |
| builds | alacritty |  |  | . | make, binary | project | dichiarato | Makefile:36 | binary: $(TARGET)-native | Builds the release binary for the host architecture with MACOSX_DEPLOYMENT_TARGET 10.12. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |
| builds | alacritty |  | Makefile:38 | . | cargo, build, --release | project | dichiarato | Makefile:39 | MACOSX_DEPLOYMENT_TARGET="10.12" cargo build --release | The recipe line of $(TARGET)-native that make binary, make app and make dmg run. |  |  |  |  | `{"env": [{"name": "MACOSX_DEPLOYMENT_TARGET", "at": "Makefile:39"}]}` |  | not measured |  | `{"MACOSX_DEPLOYMENT_TARGET": "10.12"}` |  |  |  |  |
| builds | alacritty |  |  | . | make, binary-universal | project | dichiarato | Makefile:37 | binary-universal: $(TARGET)-universal | Builds x86_64 and aarch64 macOS release binaries and joins them with lipo into target/release/alacritty. |  |  |  |  |  | The recipe is Makefile:41-43 (two cargo builds with MACOSX_DEPLOYMENT_TARGET="10.12", then lipo). | not measured |  |  |  |  |  |  |
| builds | alacritty |  |  | . | make, app | project | dichiarato | Makefile:45 | app: $(APP_NAME)-native | Builds target/release/osx/Alacritty.app with man pages, terminfo and completions, ad-hoc signed. |  |  |  |  |  | Recipe Makefile:48-63: mkdir, scdoc \| gzip for five man pages, tic -xe alacritty,alacritty-direct, cp of the template, binary and completions, codesign. | not measured |  |  |  |  |  |  |
| builds | alacritty |  |  | . | make, app-universal | project | dichiarato | Makefile:46 | app-universal: $(APP_NAME)-universal | Builds the Alacritty.app bundle around the universal binary. |  |  |  |  |  | INSTALL.md:271-272 documents adding both macOS targets with rustup first. | not measured |  |  |  |  |  |  |
| builds | alacritty |  |  | . | make, dmg | project | dichiarato | Makefile:65 | dmg: $(DMG_NAME)-native | Packs the native Alacritty.app into target/release/osx/Alacritty.dmg with hdiutil. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |
| builds | alacritty |  |  | . | make, dmg-universal | project | dichiarato | Makefile:66 | dmg-universal: $(DMG_NAME)-universal | Packs the universal Alacritty.app into a disk image. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |
| builds | alacritty |  |  | . | wix, build, -arch, ${{ matrix.arch }}, -ext, WixToolset.UI.wixext, -ext, WixToolset.Util.wixext, -out, ./Alacritty-${GITHUB_REF##*/}-${{ matrix.arch }}-installer.msi, alacritty/windows/wix/alacritty.wxs | ci | dichiarato | .github/workflows/release.yml:63 | wix build -arch "${{ matrix.arch }}" | Builds the Windows MSI installer for x64 or arm64 from the WiX source. |  |  |  |  | `{"commands": [{"name": "cargo build --release", "at": ".github/workflows/release.yml:52"}], "tools": [{"name": ".NET SDK for dotnet tool", "at": ".github/workflows/release.yml:59"}]}` | The command continues on release.yml:64. | not measured | `[{"root": ".", "argv": ["dotnet", "tool", "install", "--global", "wix", "--version", "4.0.5"], "declared_in": ".github/workflows/release.yml:59"}, {"root": ".", "argv": ["wix", "extension", "add", "WixToolset.UI.wixext/4.0.5", "WixToolset.Util.wixext/4.0.5"], "declared_in": ".github/workflows/release.yml:62"}]` |  |  | yes |  |  |
| builds | alacritty |  |  | . | scdoc, <, extra/man/alacritty.1.scd, \|, gzip, -c, >, ./alacritty.1.gz | ci | dichiarato | .github/workflows/release.yml:84 | scdoc < extra/man/alacritty.1.scd \| gzip -c | Builds the gzipped alacritty(1) man page for the Linux release assets. |  |  |  |  | `{"tools": [{"name": "scdoc", "at": ".github/workflows/release.yml:79"}]}` | release.yml:85-88 do the same for alacritty-msg.1, alacritty.5, alacritty-bindings.5 and alacritty-escapes.7. | not measured |  |  |  | yes |  |  |
| builds | alacritty |  |  | . | cargo, build, --release, --no-default-features, --features=wayland | project | dichiarato | INSTALL.md:250 | cargo build --release --no-default-features --features=wayland | Builds a release binary with only the Wayland backend. |  |  |  |  |  |  | not measured |  |  |  |  | yes | alacritty/Cargo.toml:97 |
| builds | alacritty |  |  | . | cargo, build, --release, --no-default-features, --features=x11 | project | dichiarato | INSTALL.md:253 | cargo build --release --no-default-features --features=x11 | Builds a release binary with only the X11 backend. |  |  |  |  |  |  | not measured |  |  |  |  | yes | alacritty/Cargo.toml:90 |
| prepares |  |  |  | . | curl, https://sh.rustup.rs, -sSf, \|, sh, -s, --, -y, --default-toolchain, stable, --profile, minimal | ci | dichiarato | .builds/linux.yml:21 | curl https://sh.rustup.rs -sSf \| sh -s -- -y --default-toolchain stable --profile minimal | Installs rustup with the stable Rust toolchain on the sourcehut images. | yes |  |  | .builds/freebsd.yml:21 |  |  | not measured |  |  |  | yes |  |  |
| prepares |  |  |  | . | rustup, default, $(cat Cargo.toml \| grep "rust-version" \| sed 's/.*"\(.*\)".*/\1/') | ci | dichiarato | .github/workflows/ci.yml:24 | rustup default $(cat Cargo.toml \| grep "rust-version" | Switches to the minimum supported Rust version read from Cargo.toml (1.85.0) before the oldstable tests. | yes |  |  |  |  | .builds/linux.yml:37-39 and .builds/freebsd.yml:27-29 do the same with rustup toolchain install --profile minimal $oldstable first. | not measured |  |  |  | yes |  |  |
| prepares |  |  |  | . | rustup, toolchain, install, nightly, -c, rustfmt | ci | dichiarato | .builds/linux.yml:24 | rustup toolchain install nightly -c rustfmt | Installs the nightly toolchain with rustfmt for the format check. | yes |  |  |  |  |  | not measured |  |  |  |  |  |  |
| prepares | alacritty |  |  | . | sudo, apt, install, cmake, pkg-config, libfreetype6-dev, libfontconfig1-dev, libxcb-xfixes0-dev, libxkbcommon-dev, python3, scdoc | ci | dichiarato | .github/workflows/release.yml:78 | sudo apt install cmake pkg-config libfreetype6-dev libfontconfig1-dev | Installs the native libraries and tools the Linux build needs. |  |  |  |  |  | The package list continues on release.yml:79. | not measured | `[{"root": ".", "argv": ["sudo", "apt", "update"], "declared_in": ".github/workflows/release.yml:77"}]` |  |  |  |  |  |
| prepares | alacritty |  |  | . | brew, install, scdoc | ci | dichiarato | .github/workflows/release.yml:18 | brew install scdoc | Installs scdoc for the man pages of the macOS app bundle. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |
| prepares |  |  |  | . | rustup, update, &&, rustup, target, add, aarch64-apple-darwin, &&, rustup, target, add, x86_64-apple-darwin | ci | dichiarato | .github/workflows/release.yml:20 | rustup target add aarch64-apple-darwin | Adds both macOS targets for the universal release build. | yes |  |  |  |  |  | not measured |  |  |  | yes |  |  |
| prepares |  |  |  | . | rustup, update, &&, rustup, target, add, x86_64-apple-darwin | ci | dichiarato | .github/workflows/ci.yml:35 | rustup update && rustup target add x86_64-apple-darwin | Adds the x86_64 macOS target for the CI cross build. | yes |  |  |  |  |  | not measured |  |  |  | yes |  |  |
| prepares | alacritty |  |  | . | dotnet, tool, install, --global, wix, --version, 4.0.5 | ci | dichiarato | .github/workflows/release.yml:59 | dotnet tool install --global wix --version 4.0.5 | Installs the WiX 4.0.5 toolset for the MSI installer. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |
| prepares | alacritty |  |  | . | wix, extension, add, WixToolset.UI.wixext/4.0.5, WixToolset.Util.wixext/4.0.5 | ci | dichiarato | .github/workflows/release.yml:62 | wix extension add WixToolset.UI.wixext/4.0.5 | Adds the WiX UI and Util extensions the installer source uses. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |
| prepares | alacritty |  |  | . | sudo, tic, -xe, alacritty,alacritty-direct, extra/alacritty.info | project | dichiarato | INSTALL.md:298 | sudo tic -xe alacritty,alacritty-direct extra/alacritty.info | Installs the alacritty terminfo entry so that TERM=alacritty is used instead of xterm-256color. |  |  |  |  |  | alacritty_terminal/src/tty/mod.rs:104 falls back to xterm-256color when the entry is missing. | not measured |  |  |  |  | yes | extra/alacritty.info:1 |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | rests_on | needs | note | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | alacritty | Terminal window | . | cargo, run, --release, -p, alacritty | proposal | proposto | Builds and opens an Alacritty terminal window running the user's shell. | No file runs the program from the checkout (the desktop entry runs an installed binary); the project builds the alacritty binary with cargo build --release and its entry is main in alacritty/src/main.rs, so cargo run of that package builds and opens a terminal window. | desktop | alacritty/Cargo.toml:2, alacritty/src/main.rs:69, .github/workflows/release.yml:52, INSTALL.md:242 | `{"tools": [{"name": "Rust toolchain with Cargo (rust-version 1.85.0)", "at": "Cargo.toml:12"}, {"name": "cmake, pkg-config, freetype, fontconfig, libxcb-xfixes and libxkbcommon development packages on Linux", "at": ".github/workflows/release.yml:78"}, {"name": "an X11 or Wayland display server and an OpenGL 3.3 or GLES2 driver", "at": "alacritty/Cargo.toml:89"}]}` | A desktop program: it listens on no port. On Unix it also creates its IPC socket. | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GITHUB_TOKEN | Token passed to upload_asset.sh to create the draft release and upload the assets on GitHub. | yes |  | release | .github/workflows/release.yml:30, .github/workflows/upload_asset.sh:11 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:8", "how": "secret"}]` |  |
| CARGO_TERM_COLOR | Forces coloured Cargo output in the GitHub Actions logs. | no |  | tests, builds | .github/workflows/ci.yml:6, .github/workflows/release.yml:9 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:6", "how": "literal"}, {"where": "ci", "at": ".github/workflows/release.yml:9", "how": "literal"}]` | coloured Cargo output in CI logs |
| RUSTFLAGS | Compiler flags (-D warnings) for the wayland-only and x11-only tests. | no | alacritty | tests | .builds/linux.yml:47, .builds/linux.yml:50, .builds/freebsd.yml:37, .builds/freebsd.yml:40 | no |  | `[{"where": "ci", "at": ".builds/linux.yml:47", "how": "literal"}, {"where": "ci", "at": ".builds/freebsd.yml:37", "how": "literal"}]` | warnings as errors in the single-backend feature tests |
| MACOSX_DEPLOYMENT_TARGET | Minimum macOS version the Makefile builds the binary for. | no | alacritty | builds | Makefile:39, Makefile:41, Makefile:42 | no |  | `[{"where": "script", "at": "Makefile:39", "how": "literal"}]` | macOS 10.12 as the minimum system of the binary |
| ALACRITTY_SOCKET | Socket path that alacritty msg tries first; Alacritty sets it for its shells (alacritty/src/polling/ipc.rs:42). | no | alacritty | starts | alacritty/src/polling/ipc.rs:181 | no |  |  | alacritty msg reaching the instance it runs in |
| ALACRITTY_WINDOW_ID | Default window id of msg config and get-config; Alacritty sets it for the shell of each window (alacritty_terminal/src/tty/unix.rs:230). | no | alacritty | starts | alacritty/src/cli.rs:336, alacritty/src/cli.rs:351 | no |  |  | alacritty msg config and get-config targeting the current window |
| ALACRITTY_EXTRA_LOG_TARGETS | Semicolon-separated log targets to log beside Alacritty's own. | no | alacritty | starts, debug | alacritty/src/logging.rs:44 | no |  |  | logging of extra crates' targets |
| XDG_ACTIVATION_TOKEN | Wayland activation token forwarded with create-window. | no | alacritty | starts | alacritty/src/main.rs:101 | no |  |  | focus activation of a window created with alacritty msg create-window |
| DESKTOP_STARTUP_ID | X11 startup notification id, the fallback of XDG_ACTIVATION_TOKEN. | no | alacritty | starts | alacritty/src/main.rs:101 | no |  |  | startup notification of a window created with alacritty msg create-window |
| WAYLAND_DISPLAY | Wayland display name, part of the socket file name; winit also uses it to connect to the compositor. | no | alacritty | starts | alacritty/src/polling/ipc.rs:224 | no |  |  | one IPC socket name per display |
| DISPLAY | X11 display name, part of the socket file name when WAYLAND_DISPLAY is unset; winit also uses it to connect to X. | no | alacritty | starts | alacritty/src/polling/ipc.rs:224 | no |  |  | one IPC socket name per display |
| XDG_CONFIG_HOME | First directory searched for alacritty.toml, read through the xdg crate. | no | alacritty | starts | alacritty/src/config/mod.rs:377 | no |  |  | configuration file lookup in a custom directory |
| XDG_RUNTIME_DIR | Directory of the IPC socket, read through the xdg crate. | no | alacritty | starts | alacritty/src/polling/ipc.rs:156 | no |  |  | IPC socket in the runtime directory instead of the temporary directory |
| HOME | Home directory for configuration fallbacks and the shell's environment; passwd is the fallback. | no | alacritty, alacritty_terminal | starts | alacritty/src/config/mod.rs:381, alacritty_terminal/src/tty/unix.rs:141 | no |  |  | configuration fallback paths |
| USER | User name passed to the shell; passwd is the fallback. | no | alacritty_terminal | starts | alacritty_terminal/src/tty/unix.rs:133 | no |  |  |  |
| SHELL | Shell started in each window when the configuration gives none; passwd is the fallback. | no | alacritty_terminal | starts | alacritty_terminal/src/tty/unix.rs:149 | no |  |  |  |
| TERMINFO | Terminfo directory searched to decide between TERM=alacritty and xterm-256color. | no | alacritty_terminal | starts | alacritty_terminal/src/tty/mod.rs:128 | no |  |  | finding the alacritty terminfo entry in a custom directory |
| TERMINFO_DIRS | Colon-separated terminfo directories searched for the alacritty entry. | no | alacritty_terminal | starts | alacritty_terminal/src/tty/mod.rs:134 | no |  |  | finding the alacritty terminfo entry in extra directories |
| PREFIX | Installation prefix whose etc, lib and share terminfo folders are searched. | no | alacritty_terminal | starts | alacritty_terminal/src/tty/mod.rs:140 | no |  |  | finding the alacritty terminfo entry under an installation prefix |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| docs/ and the top-level Markdown files are not owned by a node | documentation only (docs/features.md, README, INSTALL, CONTRIBUTING, CHANGELOG) |
| extra/promo/ is not owned by a node | a README screenshot (binary image), not used by the program or the packaging |
| the IPC socket, the msg subcommand and the signal listener do not exist on Windows | alacritty/src/main.rs:44 compiles the polling module only with cfg(unix); on Windows only the window, configuration and PTY (ConPTY) flows apply |
| the Windows ConPTY path of the shell session is not drawn as its own flow | alacritty_terminal/src/tty/windows/ replaces openpty with ConPTY behind the same Pty interface; the arrows cite the Unix implementation |
| keyboard events reach Input handling through winit and the window context, not drawn arrow by arrow | the Event processor forwards WindowEvent to WindowContext::handle_event (alacritty/src/event.rs:271), which calls the input processor; the flow draws the user acting on Input handling directly |
| the bell command, OSC 52 clipboard access, paste, search, vi mode and new-instance spawning are not drawn as flows | they are further actions of the same terminal window built from the nodes already present (alacritty/src/event.rs:1879, :1902, :1369, :881); left out to keep the map at the level a user names |
| the macOS app bundle and DMG step of the release is part of the Release workflow node, not its own node | release.yml:26 runs make dmg-universal, whose recipe is in the Makefile; it is one step of the same release flow |
| the Reference test recording flow writes into the working directory, not into alacritty_terminal/tests/ref | alacritty --ref-test creates ./alacritty.recording, ./grid.json, ./size.json and ./config.json (alacritty_terminal/src/event_loop.rs:222, alacritty/src/window_context.rs:516); the developer copies them by hand into tests/ref/NEW_TEST_NAME and adds the name to ref_tests! (CONTRIBUTING.md:66-69), a step no code performs |

### Of the graph

| what | why |
| --- | --- |
| no HTTP routes | Alacritty is a native desktop program; its entry points are the command line, the Unix-socket IPC messages (entry_points.ipc), signals and window events |
| the gl module exists only after the build | alacritty/src/main.rs:53 includes gl_bindings.rs, which alacritty/build.rs:16 writes into OUT_DIR at build time |
| the code generated by the ConfigDeserialize and SerdeReplace derives is not enumerated | it is produced by the alacritty_config_derive proc-macro at compile time for each configuration struct of alacritty/src/config/ |
| individual #[test] functions are counted per module, not listed | about 280 tests (45 of them reference tests); the input/mod.rs macros generate further tests whose number is not counted |
| the IPC entry points and signal listener are Unix only | alacritty/src/main.rs:44 compiles the polling module only with cfg(unix) |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | Alacritty has no login | A local desktop program; the IPC socket is a Unix socket in the user's runtime directory with no authentication, and the only credential is the CI token of the release upload. | no_login |
| alacritty_terminal | alacritty_terminal is not started on its own | A library crate with no binary; it runs inside the alacritty program. | not_started |
| alacritty_config | alacritty_config is not started | A library crate with only the SerdeReplace trait. | not_started |
| alacritty_config_derive | alacritty_config_derive is not started | A proc-macro crate; it runs inside the compiler when dependent crates build. | not_started |
| alacritty | the Terminal window has no interface tests | No test drives a window; the reference tests replay PTY recordings through the library without opening a window. | no_ui_tests |
| alacritty | no debug command or configuration | No .vscode or debugger configuration exists, and Rust has no attach convention like node --inspect; the --print-events and -vvv options and --ref-test are logging and recording aids, not a debugger. | no_debug |
| alacritty_terminal | no debug command | A library; nothing is started to attach to. | no_debug |
| alacritty_config | no debug command | A library; nothing is started to attach to. | no_debug |
| alacritty_config_derive | no debug command | A proc-macro crate that runs inside the compiler; nothing is started to attach to. | no_debug |
| alacritty | lint, format, documentation check, release, profiling and housekeeping commands | cargo clippy --all-targets (.github/workflows/ci.yml:29, .builds/linux.yml:44, .builds/freebsd.yml:34) is lint; cargo +nightly fmt -- --check (.builds/linux.yml:25) is format; the scdoc > /dev/null tasks (.builds/linux.yml:28) validate man pages; .github/workflows/upload_asset.sh (release.yml:56) uploads release assets; scripts/create-flamegraph.sh:22 profiles with cargo flamegraph; scripts/colors.sh, fg-bg.sh and 24-bit-color.sh print colour test patterns; make install (Makefile:77) opens the DMG, make clean (Makefile:84) and make help (Makefile:33); recording a new reference test by running the release binary with --ref-test (CONTRIBUTING.md:66, alacritty/src/cli.rs:30) produces test data that is then copied by hand, no command words given; the documented installation steps (INSTALL.md:307-310 desktop entry, INSTALL.md:325-329 man pages, INSTALL.md:344-379 shell completions) install files into the system. | other_kind |
|  | no whole-system start beside the start of alacritty | The system is one program: the start proposal of the alacritty module (cargo run --release -p alacritty) is the whole system; no file starts several parts together. | not_established |
| alacritty | variables set by Cargo are not listed in environment | OUT_DIR (alacritty/build.rs:15), CARGO_PKG_VERSION, CARGO_PKG_NAME and CARGO_MANIFEST_DIR are given by Cargo during the build, not by a person. | not_established |
