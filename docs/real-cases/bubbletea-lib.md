# Bubble Tea (`bubbletea-lib`)

Written by `python tests/references/case_pages.py` from the references in `examples/bubbletea-lib/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/charmbracelet/bubbletea |
| commit | 61462ec8dab90dc853fcbe9de2c1316db4b1e8dc |
| licence | MIT |
| why | Go TUI framework library (charm.land/bubbletea/v2) built on The Elm Architecture with three independent Go modules (root library, examples/ with 65 TUI apps, and tutorials/ named tutorial with 2 TUI apps), local replace directives instead of a go.work workspace, multi-platform OS/WASM build tags, Taskfile/CI workflows delegating to external charmbracelet/meta reusable workflows, and an entirely commented-out example test file. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 19 |
| flows | 8 |
| flow steps | 34 |
| modules | 3 |
| entry points | 84 |
| routes joined to callers | 0 |
| external calls | 4 |
| stores | 2 |
| declared commands | 13 |
| proposed commands | 5 |
| environment variables | 16 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Bubble Tea | altro |  |  |  | Go terminal UI framework library (charm.land/bubbletea/v2) built on The Elm Architecture, accompanied by runnable example and tutorial TUI applications and CI automation. | . | `[{"at": "go.mod:1", "has": "module charm.land/bubbletea/v2"}, {"at": "tea.go:66", "has": "type Model interface {"}]` |  |  |  |  |  |
| Bubble Tea core library | altro |  | Bubble Tea |  | Importable Go package charm.land/bubbletea/v2 providing the Elm-style Program runtime, cell-based terminal renderer, cross-platform TTY/signal layer, input protocol types, subprocess handoff, and file logging. | go.mod, go.sum, tea.go, options.go, commands.go, environ.go, raw.go, cursed_renderer.go, renderer.go, nil_renderer.go, profile.go, programresume.go, programstatus.go, tty.go, tty_unix.go, tty_windows.go, tty_other.go, termios_unix.go, termios_bsd.go, termios_windows.go, termios_other.go, signals_unix.go, signals_windows.go, signals_other.go, input.go, key.go, keyboard.go, mod.go, mouse.go, paste.go, focus.go, screen.go, color.go, clipboard.go, cursor.go, termcap.go, xterm.go, exec.go, logging.go | `[{"at": "go.mod:1", "has": "module charm.land/bubbletea/v2"}, {"at": "tea.go:662", "has": "func NewProgram(model Model, opts ...ProgramOption) *Program {"}]` |  |  |  |  |  |
| Program runtime and event loop | altro |  | Bubble Tea core library |  | Core Program lifecycle, option configuration, message channel dispatch, Model Init/Update/View loop, async Cmd execution (Batch, Sequence, Tick, Every), signal handling, panic recovery, and TEA_TRACE logging. | tea.go, options.go, commands.go, environ.go, raw.go | `[{"at": "tea.go:823", "has": "func (p *Program) eventLoop(model Model, cmds chan Cmd) (Model, error) {"}, {"at": "tea.go:1088", "has": "func (p *Program) Run() (returnModel Model, returnErr error) {"}]` |  |  |  |  |  |
| Cell-based terminal renderer | altro |  | Bubble Tea core library |  | Differential cell-buffer renderer (cursedRenderer backed by Ultraviolet) with FPS throttling and idle ticker parking, altscreen and synchronized output, color downsampling, Println/Printf, program status/resume protocols, and nilRenderer. | cursed_renderer.go, renderer.go, nil_renderer.go, profile.go, programresume.go, programstatus.go | `[{"at": "cursed_renderer.go:48", "has": "func newCursedRenderer(w io.Writer, env []string, width, height int) (s *cursedRenderer) {"}, {"at": "cursed_renderer.go:694", "has": "func (s *cursedRenderer) render(v View) {"}]` |  |  |  |  |  |
| Terminal I/O and platform layer | altro |  | Bubble Tea core library |  | Cross-platform TTY opening, raw-mode setup and restoration, cancelable input streaming, in-flight query reply draining, SIGWINCH resize and SIGTSTP/SIGCONT suspend handling, and Windows/WASM platform adapters. | tty.go, tty_unix.go, tty_windows.go, tty_other.go, termios_unix.go, termios_bsd.go, termios_windows.go, termios_other.go, signals_unix.go, signals_windows.go, signals_other.go | `[{"at": "tty.go:295", "has": "func OpenTTY() (*os.File, *os.File, error) {"}, {"at": "tty_unix.go:18", "has": "p.previousTtyInputState, err = term.MakeRaw(p.ttyInput.Fd())"}]` |  |  |  |  |  |
| Input and terminal protocol messages | altro |  | Bubble Tea core library |  | Translation of Ultraviolet events into typed Bubble Tea messages covering keyboard presses/releases, Kitty enhancements, mouse events, bracketed paste, focus/blur, window size/mode reports, clipboard, cursor, color, termcap, and terminal version queries. | input.go, key.go, keyboard.go, mod.go, mouse.go, paste.go, focus.go, screen.go, color.go, clipboard.go, cursor.go, termcap.go, xterm.go | `[{"at": "input.go:8", "has": "func (p *Program) translateInputEvent(e uv.Event) Msg {"}, {"at": "key.go:259", "has": "type KeyMsg interface {"}]` |  |  |  |  |  |
| Subprocess execution and file logging | altro |  | Bubble Tea core library |  | Blocking interactive subprocess handoff (Exec and ExecProcess) that releases and restores the terminal around child commands, plus append-mode debug log file helpers (LogToFile and LogToFileWith). | exec.go, logging.go | `[{"at": "exec.go:54", "has": "func ExecProcess(c *exec.Cmd, fn ExecCallback) Cmd {"}, {"at": "logging.go:24", "has": "func LogToFile(path string, prefix string) (*os.File, error) {"}]` |  |  |  |  |  |
| Example TUI applications | applicazione |  | Bubble Tea | Terminal | Standalone Go module (examples) containing 65 runnable Bubble Tea v2 demonstration TUI programs covering layouts, Bubbles components, Lip Gloss styling, Glamour Markdown, HTTP calls, downloads, file reading, and editor exec. | examples | `[{"at": "examples/go.mod:1", "has": "module examples"}, {"at": "examples/simple/main.go:25", "has": "p := tea.NewProgram(model(5))"}]` |  |  |  |  |  |
| Tutorial TUI applications | applicazione |  | Bubble Tea | Terminal | Standalone Go module (module tutorial in tutorials/) containing the two step-by-step tutorial TUI programs: basics (shopping list) and commands (async HTTP status check). | tutorials | `[{"at": "tutorials/go.mod:1", "has": "module tutorial"}, {"at": "tutorials/basics/main.go:84", "has": "func main() {"}]` |  |  |  |  |  |
| CI and task automation | altro |  | Bubble Tea |  | Local Taskfile automation (lint, race tests, semver tag release), golangci-lint and GoReleaser configs, and GitHub Actions workflows for native/WASM builds, tests, coverage upload, and module tidying. | Taskfile.yaml, .golangci.yml, .goreleaser.yml, .github/workflows | `[{"at": "Taskfile.yaml:14", "has": "go test -race -count 4 -cpu 1,4 ./..."}, {"at": ".github/workflows/build.yml:44", "has": "run: go test ./..."}]` |  |  |  |  |  |
| Host application developer | attore | external |  |  | Go developer importing charm.land/bubbletea/v2 to implement tea.Model and embed tea.Program in a terminal application. |  | `[{"at": "tea.go:66", "has": "type Model interface {"}]` | tea.go:66 |  |  |  |  |
| Terminal user | attore | external |  |  | Human user operating a Bubble Tea TUI application with keyboard and mouse input in a terminal. |  | `[{"at": "examples/simple/main.go:47", "has": "case tea.KeyPressMsg:"}]` | examples/simple/main.go:47 |  |  |  |  |
| Terminal | dispositivo | external |  |  | Terminal emulator or TTY device (/dev/tty, Unix PTY, Windows console, or WASM stdio) providing raw input, resize signals, capability replies, and ANSI rendering surface. |  | `[{"at": "tty.go:295", "has": "func OpenTTY() (*os.File, *os.File, error) {"}]` | tty.go:295 |  |  |  |  |
| Interactive child process | servizio o API | external |  |  | External interactive CLI process such as $EDITOR (vim) executed via tea.ExecProcess while Bubble Tea temporarily releases the terminal. |  | `[{"at": "exec.go:54", "has": "func ExecProcess(c *exec.Cmd, fn ExecCallback) Cmd {"}]` | exec.go:54 | provider | interactive external command | blocking os/exec stdio handoff |  |
| Log and trace files | filesystem | external |  |  | Local files written at runtime for debug logging (LogToFile), TEA_TRACE output logs, TEA_DEBUG panic dumps, and downloaded files in progress-download. |  | `[{"at": "logging.go:37", "has": "os.OpenFile(path, os.O_WRONLY\|os.O_CREATE\|os.O_APPEND"}]` | logging.go:37 |  |  |  |  |
| Pager sample file | filesystem | external |  |  | Local Markdown file (artichoke.md) read from disk at startup by the pager TUI example. |  | `[{"at": "examples/pager/main.go:120", "has": "content, err := os.ReadFile(\"artichoke.md\")"}]` | examples/pager/main.go:120 |  |  |  |  |
| GitHub API | servizio o API | external |  |  | Public GitHub REST API queried by examples/autocomplete to populate Charmbracelet repository suggestions. |  | `[{"at": "examples/autocomplete/main.go:32", "has": "const reposURL = \"https://api.github.com/orgs/charmbracelet/repos\""}]` | examples/autocomplete/main.go:32 | piattaforma di integrazione | repository list source | HTTPS GET JSON request | github |
| Charm website | servizio o API | external |  |  | Public web endpoint https://charm.sh/ queried by examples/http and tutorials/commands to demonstrate asynchronous HTTP commands. |  | `[{"at": "examples/http/main.go:14", "has": "const url = \"https://charm.sh/\""}]` | examples/http/main.go:14 | piattaforma di integrazione | HTTP status check target | HTTPS GET request |  |
| Codecov | servizio o API | external |  |  | External coverage platform receiving coverage.txt uploaded by the coverage GitHub Actions workflow. |  | `[{"at": ".github/workflows/coverage.yml:26", "has": "uses: codecov/codecov-action@v6"}]` | .github/workflows/coverage.yml:26 | provider | test coverage reporting | GitHub Actions report upload | codecov |

## 4. Flows

### Elm architecture input, update and render cycle

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Terminal user, Terminal, Terminal I/O and platform layer, Input and terminal protocol messages, Program runtime and event loop, Cell-based terminal renderer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Terminal user | Types keystrokes or uses the mouse in the terminal |

**Effects**

| kind | node | what |
| --- | --- | --- |
| visualizzazione | Terminal | Displays differential ANSI cell updates from the model View |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal user | Terminal | keyboard and mouse input | attiva | examples/simple/main.go:47 | case tea.KeyPressMsg: |
| 2 | Terminal | Terminal I/O and platform layer | raw TTY input stream | legge | tty.go:106 | scanner.StreamEvents(ctx, p.msgs) |
| 3 | Terminal I/O and platform layer | Input and terminal protocol messages | Ultraviolet input events | chiama | tea.go:833 | msg = p.translateInputEvent(msg) |
| 4 | Input and terminal protocol messages | Program runtime and event loop | typed tea.Msg values | trasferisce | input.go:8 | func (p *Program) translateInputEvent(e uv.Event) Msg { |
| 5 | Program runtime and event loop | Cell-based terminal renderer | updated tea.View frame | chiama | tea.go:975 | p.renderer.render(model.View()) |
| 6 | Cell-based terminal renderer | Terminal | ANSI cell diff sequences | scrive | cursed_renderer.go:596 | if err := s.scr.Flush(); err != nil { |

### Program startup, terminal initialization and shutdown

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Host application developer, Program runtime and event loop, Terminal I/O and platform layer, Cell-based terminal renderer, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Host application developer | Constructs tea.NewProgram with a Model and calls Run() |

**Effects**

| kind | node | what |
| --- | --- | --- |
| stato | Terminal | Enters raw mode for the session and restores original terminal state on exit |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Host application developer | Program runtime and event loop | Model and ProgramOptions | attiva | tea.go:662 | func NewProgram(model Model, opts ...ProgramOption) *Program { |
| 2 | Program runtime and event loop | Terminal I/O and platform layer | terminal initialization request | chiama | tea.go:1176 | if err := p.initTerminal(); err != nil { |
| 3 | Terminal I/O and platform layer | Terminal | raw-mode termios and console flags | scrive | tty_unix.go:18 | p.previousTtyInputState, err = term.MakeRaw(p.ttyInput.Fd()) |
| 4 | Program runtime and event loop | Cell-based terminal renderer | FPS render loop startup | chiama | tea.go:1258 | p.startRenderer() |
| 5 | Program runtime and event loop | Terminal I/O and platform layer | shutdown terminal restoration | chiama | tea.go:1477 | _ = p.restoreTerminalState() |

### Interactive subprocess execution with terminal handoff

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | Example TUI applications, Program runtime and event loop, Subprocess execution and file logging, Terminal I/O and platform layer, Interactive child process |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Example TUI applications | Returns a tea.ExecProcess Cmd to launch an external editor |

**Effects**

| kind | node | what |
| --- | --- | --- |
| processo | Interactive child process | Runs interactively attached to the terminal before returning control to Bubble Tea |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Example TUI applications | Subprocess execution and file logging | exec.Cmd and completion callback | chiama | examples/exec/main.go:17 | return tea.ExecProcess(c, func(err error) tea.Msg { |
| 2 | Program runtime and event loop | Subprocess execution and file logging | blocking execMsg dispatch | chiama | tea.go:920 | p.exec(msg.cmd, msg.fn) |
| 3 | Subprocess execution and file logging | Terminal I/O and platform layer | terminal release before child start | chiama | exec.go:116 | if err := p.releaseTerminal(false); err != nil { |
| 4 | Subprocess execution and file logging | Interactive child process | stdin, stdout, stderr handoff | attiva | exec.go:137 | if err := c.Run(); err != nil { |
| 5 | Subprocess execution and file logging | Terminal I/O and platform layer | terminal restore after child exit | chiama | exec.go:146 | err := p.RestoreTerminal() |

### Terminal resize signaling and capability negotiation

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico, hardware |
| nodes | Terminal, Terminal I/O and platform layer, Program runtime and event loop, Input and terminal protocol messages, Cell-based terminal renderer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Terminal | Emits SIGWINCH on window resize and answers ANSI mode queries |

**Effects**

| kind | node | what |
| --- | --- | --- |
| stato | Cell-based terminal renderer | Resizes cell buffer and enables synchronized updates or grapheme width mode |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal | Terminal I/O and platform layer | SIGWINCH resize signal | attiva | signals_unix.go:16 | signal.Notify(sig, syscall.SIGWINCH) |
| 2 | Terminal I/O and platform layer | Program runtime and event loop | WindowSizeMsg dimensions | trasferisce | tty.go:291 | p.Send(WindowSizeMsg{Width: w, Height: h}) |
| 3 | Program runtime and event loop | Cell-based terminal renderer | new terminal width and height | chiama | tea.go:937 | p.renderer.resize(msg.Width, msg.Height) |
| 4 | Program runtime and event loop | Terminal | DECRQM mode 2026 and 2027 queries | scrive | tea.go:1264 | p.executeQuery(ansi.RequestModeSynchronizedOutput + |
| 5 | Terminal | Input and terminal protocol messages | ModeReportMsg capability reply | legge | tea.go:870 | case ModeReportMsg: |

### Debug file logging, trace output and panic dumps

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Example TUI applications, Subprocess execution and file logging, Program runtime and event loop, Log and trace files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Example TUI applications | Enables file logging or runs with TEA_TRACE / TEA_DEBUG set |

**Effects**

| kind | node | what |
| --- | --- | --- |
| scrittura | Log and trace files | Appends debug logs, trace records, or panic stack dumps to disk |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Example TUI applications | Subprocess execution and file logging | log file path and prefix | chiama | examples/simple/main.go:19 | tea.LogToFile(logfilePath, "simple") |
| 2 | Subprocess execution and file logging | Log and trace files | formatted debug log entries | scrive | logging.go:37 | os.OpenFile(path, os.O_WRONLY\|os.O_CREATE\|os.O_APPEND |
| 3 | Program runtime and event loop | Log and trace files | TEA_TRACE event and output logs | scrive | tea.go:1109 | os.OpenFile(p.tracePath, os.O_RDWR\|os.O_CREATE\|os.O_APPEND |
| 4 | Program runtime and event loop | Log and trace files | TEA_DEBUG panic stack trace dump | scrive | tea.go:1496 | os.Create(fmt.Sprintf("bubbletea-panic-%d.log" |

### Example and tutorial asynchronous HTTP requests

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Terminal user, Example TUI applications, Tutorial TUI applications, GitHub API, Charm website |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Terminal user | Launches the autocomplete, http, or tutorial commands TUI app |

**Effects**

| kind | node | what |
| --- | --- | --- |
| visualizzazione | Example TUI applications | Displays fetched repository suggestions or HTTP status codes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal user | Example TUI applications | TUI startup | attiva | examples/autocomplete/main.go:18 | if _, err := p.Run(); err != nil { |
| 2 | Example TUI applications | GitHub API | GET /orgs/charmbracelet/repos request | chiama | examples/autocomplete/main.go:43 | resp, err := http.DefaultClient.Do(req) |
| 3 | Example TUI applications | Charm website | GET https://charm.sh/ status check | chiama | examples/http/main.go:75 | res, err := c.Get(url) |
| 4 | Tutorial TUI applications | Charm website | GET https://charm.sh/ status check | chiama | tutorials/commands/main.go:21 | res, err := c.Get(url) |

### Example pager Markdown file loading

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Pager sample file, Example TUI applications, Program runtime and event loop |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Example TUI applications | Starts examples/pager and reads artichoke.md from the working directory |

**Effects**

| kind | node | what |
| --- | --- | --- |
| visualizzazione | Example TUI applications | Renders scrollable Markdown content inside a viewport |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Pager sample file | Example TUI applications | artichoke.md Markdown bytes | legge | examples/pager/main.go:120 | content, err := os.ReadFile("artichoke.md") |
| 2 | Example TUI applications | Program runtime and event loop | initialized pager model | chiama | examples/pager/main.go:130 | if _, err := p.Run(); err != nil { |

### CI testing, WebAssembly verification and coverage reporting

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | CI and task automation, Bubble Tea core library, Example TUI applications, Codecov |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI and task automation | Triggered on push or pull request via GitHub Actions |

**Effects**

| kind | node | what |
| --- | --- | --- |
| stato | Codecov | Stores atomic race coverage metrics for the commit |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CI and task automation | Bubble Tea core library | go test on native, wasip1/wasm, and js/wasm targets | chiama | .github/workflows/build.yml:44 | run: go test ./... |
| 2 | CI and task automation | Example TUI applications | WASM compilation check across compatible examples | chiama | .github/workflows/build.yml:83 | if ! go build -o /dev/null ./"$d"; then |
| 3 | CI and task automation | Codecov | coverage.txt profile upload | scrive | .github/workflows/coverage.yml:28 | file: ./coverage.txt |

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
| go-module | . | go.mod |
| go-module | examples | examples/go.mod |
| go-module | tutorials | tutorials/go.mod |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies |
| --- | --- | --- | --- | --- | --- | --- | --- |
| charm.land/bubbletea/v2 | . | go | go.mod | go.sum | go | `[{"tool": "go", "version": "1.26.0", "declared_in": "go.mod:5"}]` | ansi, bubbletea, cancelreader, colorprofile, go, go-colorful, ultraviolet |
| examples | examples | go | examples/go.mod | examples/go.sum | go | `[{"tool": "go", "version": "1.26.7", "declared_in": "examples/go.mod:3"}]` | ansi, bubbles, bubbletea, colorprofile, glamour, go, go-colorful, harmonica, ksuid, lipgloss |
| tutorial | tutorials | go | tutorials/go.mod | tutorials/go.sum | go | `[{"tool": "go", "version": "1.24.2", "declared_in": "tutorials/go.mod:3"}, {"tool": "go", "version": "go1.24.10", "declared_in": "tutorials/go.mod:5"}]` | bubbletea, go |

## 7. Edges between modules

| kind | from | to | declared_in | at |
| --- | --- | --- | --- | --- |
| replace | examples | charm.land/bubbletea/v2 | examples/go.mod:5 | examples/go.mod:5 |
| replace | tutorial | charm.land/bubbletea/v2 | tutorials/go.mod:29 | tutorials/go.mod:29 |

## 8. External services and projects

| name | type | declared_in | what | registry |
| --- | --- | --- | --- | --- |
| GitHub API | servizio o API | examples/autocomplete/main.go:32 |  | github |
| Charm website | servizio o API | examples/http/main.go:14 |  |  |
| Codecov | servizio o API | .github/workflows/coverage.yml:26 |  | codecov |
| User-supplied HTTP URL | servizio o API | examples/progress-download/main.go:43 | The progress-download example fetches the URL selected by the user. |  |

## 9. Entry points

### main

| name | module | at |
| --- | --- | --- |
| altscreen-toggle | examples | examples/altscreen-toggle/main.go:79 |
| autocomplete | examples | examples/autocomplete/main.go:16 |
| canvas | examples | examples/canvas/main.go:90 |
| capability | examples | examples/capability/main.go:59 |
| cellbuffer | examples | examples/cellbuffer/main.go:194 |
| chat | examples | examples/chat/main.go:18 |
| clickable | examples | examples/clickable/main.go:342 |
| colorprofile | examples | examples/colorprofile/main.go:46 |
| composable-views | examples | examples/composable-views/main.go:157 |
| cursor-style | examples | examples/cursor-style/main.go:73 |
| debounce | examples | examples/debounce/main.go:61 |
| doom-fire | examples | examples/doom-fire/main.go:128 |
| dynamic-textarea | examples | examples/dynamic-textarea/main.go:12 |
| exec | examples | examples/exec/main.go:63 |
| eyes | examples | examples/eyes/main.go:46 |
| file-picker | examples | examples/file-picker/main.go:85 |
| focus-blur | examples | examples/focus-blur/main.go:11 |
| fullscreen | examples | examples/fullscreen/main.go:18 |
| glamour | examples | examples/glamour/main.go:136 |
| help | examples | examples/help/main.go:133 |
| http | examples | examples/http/main.go:27 |
| isbn-form | examples | examples/isbn-form/main.go:15 |
| keyboard-enhancements | examples | examples/keyboard-enhancements/main.go:103 |
| list-default | examples | examples/list-default/main.go:52 |
| list-fancy | examples | examples/list-fancy/main.go:218 |
| list-simple | examples | examples/list-simple/main.go:146 |
| mouse | examples | examples/mouse/main.go:12 |
| package-manager | examples | examples/package-manager/main.go:126 |
| pager | examples | examples/pager/main.go:118 |
| paginator | examples | examples/paginator/main.go:94 |
| pipe | examples | examples/pipe/main.go:20 |
| prevent-quit | examples | examples/prevent-quit/main.go:22 |
| print-key | examples | examples/print-key/main.go:46 |
| program-resume | examples | examples/program-resume/main.go:71 |
| program-status | examples | examples/program-status/main.go:89 |
| progress-animated | examples | examples/progress-animated/main.go:28 |
| progress-bar | examples | examples/progress-bar/main.go:60 |
| progress-download | examples | examples/progress-download/main.go:53 |
| progress-static | examples | examples/progress-static/main.go:41 |
| query-term | examples | examples/query-term/main.go:97 |
| realtime | examples | examples/realtime/main.go:80 |
| result | examples | examples/result/main.go:72 |
| send-msg | examples | examples/send-msg/main.go:104 |
| sequence | examples | examples/sequence/main.go:66 |
| set-terminal-color | examples | examples/set-terminal-color/main.go:187 |
| set-window-title | examples | examples/set-window-title/main.go:37 |
| simple | examples | examples/simple/main.go:14 |
| space | examples | examples/space/main.go:126 |
| spinner | examples | examples/spinner/main.go:67 |
| spinners | examples | examples/spinners/main.go:31 |
| splash | examples | examples/splash/main.go:170 |
| split-editors | examples | examples/split-editors/main.go:230 |
| stopwatch | examples | examples/stopwatch/main.go:73 |
| suspend | examples | examples/suspend/main.go:49 |
| table-resize | examples | examples/table-resize/main.go:55 |
| table | examples | examples/table/main.go:49 |
| tabs | examples | examples/tabs/main.go:121 |
| textarea | examples | examples/textarea/main.go:15 |
| textinput | examples | examples/textinput/main.go:14 |
| textinputs | examples | examples/textinputs/main.go:191 |
| timer | examples | examples/timer/main.go:93 |
| tui-daemon-combo | examples | examples/tui-daemon-combo/main.go:23 |
| vanish | examples | examples/vanish/main.go:31 |
| views | examples | examples/views/main.go:43 |
| window-size | examples | examples/window-size/main.go:11 |
| basics | tutorial | tutorials/basics/main.go:84 |
| commands | tutorial | tutorials/commands/main.go:73 |

### test

| name | module | at |
| --- | --- | --- |
| TestEvery | charm.land/bubbletea/v2 | commands_test.go:8 |
| TestCursedRendererEnablesUnicodeModeForGraphemeWidth | charm.land/bubbletea/v2 | cursed_renderer_test.go:15 |
| TestTeaExec | charm.land/bubbletea/v2 | exec_test.go:55 |
| TestLogToFile | charm.land/bubbletea/v2 | logging_test.go:11 |
| TestOptions | charm.land/bubbletea/v2 | options_test.go:11 |
| TestCursedRenderer_programResume | charm.land/bubbletea/v2 | programresume_test.go:47 |
| TestCursedRenderer_programStatus | charm.land/bubbletea/v2 | programstatus_test.go:12 |
| TestProgramQuitUnstarted | charm.land/bubbletea/v2 | quit_lifecycle_test.go:41 |
| TestRendererStopsTickingWhenIdle | charm.land/bubbletea/v2 | renderer_park_test.go:205 |
| TestViewModel | charm.land/bubbletea/v2 | screen_test.go:61 |
| TestShutdownWaitsForCancelableInput | charm.land/bubbletea/v2 | shutdown_input_test.go:25 |
| TestHandleSignalsReturnsAfterContextCancelDuringPendingSend | charm.land/bubbletea/v2 | signals_test.go:18 |
| TestTeaModel | charm.land/bubbletea/v2 | tea_test.go:74 |
| TestRunDefaultInputWASM | charm.land/bubbletea/v2 | tea_webasm_test.go:13 |
| TestDrainQueryReplies | charm.land/bubbletea/v2 | tty_drain_test.go:82 |
| TestReleaseRestoreTerminalClosesCancelReader | charm.land/bubbletea/v2 | tty_linux_test.go:50 |
| TestFallbackDimensions | charm.land/bubbletea/v2 | tty_test.go:31 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| module | method | to | target | at | caller |
| --- | --- | --- | --- | --- | --- |
| examples | GET | GitHub API | https://api.github.com/orgs/charmbracelet/repos | examples/autocomplete/main.go:43 | examples/autocomplete/main.go:43 |
| examples | GET | Charm website | https://charm.sh/ | examples/http/main.go:75 | examples/http/main.go:75 |
| tutorial | GET | Charm website | https://charm.sh/ | tutorials/commands/main.go:21 | tutorials/commands/main.go:21 |
| examples | GET | User-supplied HTTP URL | dynamic --url flag | examples/progress-download/main.go:43 | examples/progress-download/main.go:43 |

## 12. Stores

| store | kind | writes | reads |
| --- | --- | --- | --- |
| log_and_trace_files | filesystem | logging.go:37, tea.go:1109, tea.go:1496, tea.go:1528, examples/progress-download/main.go:77 |  |
| pager_sample_file | filesystem |  | examples/pager/main.go:120 |

## 13. Configuration

| what | at |
| --- | --- |
| Root Go module manifest (charm.land/bubbletea/v2) | go.mod |
| Examples Go module manifest with local replace directive | examples/go.mod |
| Tutorials Go module manifest (module tutorial) with local replace directive | tutorials/go.mod |
| Task runner defining lint, test, release, and fetch-tags tasks | Taskfile.yaml |
| golangci-lint v2 linter and formatter configuration | .golangci.yml |
| GoReleaser v2 config including remote charmbracelet/meta/main/goreleaser-lib.yaml | .goreleaser.yml |
| CI workflow for native reusable builds and wasip1/js WASM tests and example builds | .github/workflows/build.yml |
| CI workflow running race coverage tests and uploading coverage.txt to Codecov | .github/workflows/coverage.yml |
| CI workflow tidying examples/ and tutorials/ Go modules | .github/workflows/examples.yml |
| CI workflow delegating golangci-lint to charmbracelet/meta | .github/workflows/lint.yml |
| CI workflow delegating tag releases to charmbracelet/meta goreleaser workflow | .github/workflows/release.yml |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | runner | scope | in_daodan | env | needs | before | note | also_in | from_docs | surface | interactive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | charm.land/bubbletea/v2 |  | . | go, test, -race, -count, 4, -cpu, 1,4, ./... | project | dichiarato | Taskfile.yaml:14 | go test -race -count 4 -cpu 1,4 ./... | Run the root Bubble Tea Go unit test suite four times with the race detector across 1 and 4 CPUs. | go test | unit | not measured |  |  |  |  |  |  |  |  |
| tests | charm.land/bubbletea/v2 |  | . | go, test, -race, -covermode=atomic, -coverprofile=coverage.txt, ./... | ci | dichiarato | .github/workflows/coverage.yml:24 | go test -race -covermode=atomic -coverprofile=coverage.txt ./... | Run the root Bubble Tea unit tests with race detection and write an atomic coverage profile. | go test | unit | not measured | `{"GO111MODULE": "on"}` |  |  |  |  |  |  |  |
| tests | charm.land/bubbletea/v2 |  | . | go, test, ./... | ci | dichiarato | .github/workflows/build.yml:44 | go test ./... | Run the Bubble Tea WebAssembly unit tests targeting wasip1/wasm using Go's wasm exec wrapper and wasmtime. | go test | unit | not measured | `{"GOOS": "wasip1", "GOARCH": "wasm"}` | `{"tools": [{"name": "wasmtime", "at": ".github/workflows/build.yml:36"}]}` | `[{"root": ".", "argv": ["bash", "-c", "echo \"$(go env GOROOT)/lib/wasm\" >> \"$GITHUB_PATH\""], "declared_in": ".github/workflows/build.yml:39"}]` | The PATH preparation is a GitHub Actions step using GITHUB_PATH. The workflow installs wasmtime before that step. |  |  |  |  |
| tests | charm.land/bubbletea/v2 |  | . | go, test, ./... | ci | dichiarato | .github/workflows/build.yml:44 | go test ./... | Run the Bubble Tea WebAssembly unit tests targeting js/wasm using Go's wasm exec wrapper. | go test | unit | not measured | `{"GOOS": "js", "GOARCH": "wasm"}` |  | `[{"root": ".", "argv": ["bash", "-c", "echo \"$(go env GOROOT)/lib/wasm\" >> \"$GITHUB_PATH\""], "declared_in": ".github/workflows/build.yml:39"}]` | The PATH preparation is a GitHub Actions step using GITHUB_PATH. |  |  |  |  |
| prepares | examples |  | examples | go, mod, tidy | ci | dichiarato | .github/workflows/build.yml:64 | go mod tidy | Synchronize examples/go.mod and examples/go.sum dependencies against the local Bubble Tea module. |  |  | not measured |  |  |  |  | .github/workflows/examples.yml:30 |  |  |  |
| builds | examples |  | examples/progress-download | go, build, . | project | dichiarato | examples/progress-download/README.md:11 | go build . | Compile the progress-download example TUI binary. |  |  | not measured |  |  |  |  |  | yes | tui |  |
| builds | examples |  | examples | bash, -e, -c, fail=0 for d in */; do   d="${d%/}"   ls "$d"/*.go >/dev/null 2>&1 \|\| continue   # atotto/clipboard has no wasm implementation, so examples that   # depend on it (e.g. via bubbles/textinput) cannot build.   if go list -deps ./"$d" \| grep -qx github.com/atotto/clipboard; then     echo "skip $d (depends on atotto/clipboard)"     continue   fi   echo "build $d"   if ! go build -o /dev/null ./"$d"; then     fail=1   fi done exit $fail | ci | dichiarato | .github/workflows/build.yml:73 | for d in */; do | Checks that each eligible example builds for wasip1/wasm, skipping packages that depend on atotto/clipboard. |  |  | not measured | `{"GOOS": "wasip1", "GOARCH": "wasm"}` |  | `[{"root": "examples", "argv": ["go", "mod", "tidy"], "declared_in": ".github/workflows/build.yml:64"}, {"root": "examples", "argv": ["git", "diff", "--exit-code", "--", "go.mod", "go.sum"], "declared_in": ".github/workflows/build.yml:65"}]` |  |  |  | tui |  |
| builds | examples |  | examples | bash, -e, -c, fail=0 for d in */; do   d="${d%/}"   ls "$d"/*.go >/dev/null 2>&1 \|\| continue   # atotto/clipboard has no wasm implementation, so examples that   # depend on it (e.g. via bubbles/textinput) cannot build.   if go list -deps ./"$d" \| grep -qx github.com/atotto/clipboard; then     echo "skip $d (depends on atotto/clipboard)"     continue   fi   echo "build $d"   if ! go build -o /dev/null ./"$d"; then     fail=1   fi done exit $fail | ci | dichiarato | .github/workflows/build.yml:73 | for d in */; do | Checks that each eligible example builds for js/wasm, skipping packages that depend on atotto/clipboard. |  |  | not measured | `{"GOOS": "js", "GOARCH": "wasm"}` |  | `[{"root": "examples", "argv": ["go", "mod", "tidy"], "declared_in": ".github/workflows/build.yml:64"}, {"root": "examples", "argv": ["git", "diff", "--exit-code", "--", "go.mod", "go.sum"], "declared_in": ".github/workflows/build.yml:65"}]` |  |  |  | tui |  |
| builds | examples |  | examples/program-resume | go, build, -o, counter, . | project | dichiarato | examples/program-resume/main.go:5 | go build -o counter . | Build the persistent counter binary for testing the OSC 7577 program resume protocol. |  |  | not measured |  |  |  |  |  | yes | tui |  |
| starts | examples | Example TUI applications | examples/program-resume | ./counter | project | dichiarato | examples/program-resume/main.go:5 | go build -o counter . && ./counter | Starts the counter TUI used to exercise program resume. |  |  | not measured |  |  | `[{"root": "examples/program-resume", "argv": ["go", "build", "-o", "counter", "."], "declared_in": "examples/program-resume/main.go:5"}]` |  |  | yes | tui | yes |
| starts | examples | Example TUI applications | examples | go, run, ./isbn-form | project | dichiarato | examples/isbn-form/isbn-form.tape:1 | go run ./isbn-form | Run the isbn-form interactive Bubble Tea TUI example as recorded in its VHS tape. |  |  | not measured |  |  |  |  |  |  | tui | yes |
| starts | examples | Example TUI applications | examples/progress-download | ./progress-download, --url=https://download.blender.org/demo/color_vortex.blend | project | dichiarato | examples/progress-download/README.md:15 | ./progress-download --url= | Start the compiled progress-download TUI example to download a remote file with a progress bar. |  |  | not measured |  |  | `[{"root": "examples/progress-download", "argv": ["go", "build", "."], "declared_in": "examples/progress-download/README.md:11"}]` |  |  | yes | tui | yes |
| prepares | tutorial |  | tutorials | go, mod, tidy | ci | dichiarato | .github/workflows/examples.yml:31 | go mod tidy | Synchronize tutorials/go.mod and tutorials/go.sum dependencies against the local Bubble Tea module. |  |  | not measured |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | interactive | rests_on | in_daodan | port | port_in | needs | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | examples | Example TUI applications | examples | go, run, ./simple | proposal | proposto | Run the minimal countdown Bubble Tea example TUI application. | examples/simple/main.go defines a minimal standalone main package under the examples Go module that runs a 5-second countdown TUI without external network access. | tui | yes | examples/go.mod:1, examples/simple/main.go:14 | not measured |  |  |  |  |
| debug | examples | Example TUI applications | examples/simple | dlv, debug, --headless, --api-version=2, --listen=127.0.0.1:43000, . | proposal | proposto | Starts the simple TUI under Delve with a loopback listener. | The README documents a headless Delve server so the debugger client and TUI can use separate terminals. This proposal sets the directory of the existing main package. | tui |  | examples/go.mod:1, examples/simple/main.go:14, README.md:283, README.md:287 | not measured | 43000 | README.md:283 | `{"tools": [{"name": "Delve", "at": "README.md:276"}]}` | Connect from a second terminal with dlv connect 127.0.0.1:43000. |
| starts | tutorial | Tutorial TUI applications | tutorials | go, run, ./basics | proposal | proposto | Run the Bubble Tea basics shopping-list tutorial TUI application. | tutorials/basics/main.go defines the standalone shopping-list tutorial main package inside the tutorial Go module. | tui | yes | tutorials/go.mod:1, tutorials/basics/main.go:84 | not measured |  |  |  |  |
| starts | tutorial | Tutorial TUI applications | tutorials | go, run, ./commands | proposal | proposto | Run the Bubble Tea commands HTTP-check tutorial TUI application. | tutorials/commands/main.go defines the standalone HTTP command tutorial main package inside the tutorial Go module. | tui | yes | tutorials/go.mod:1, tutorials/commands/main.go:73 | not measured |  |  |  |  |
| debug | tutorial | Tutorial TUI applications | tutorials/basics | dlv, debug, --headless, --api-version=2, --listen=127.0.0.1:43000, . | proposal | proposto | Starts the basics TUI under Delve with a loopback listener. | The README documents a headless Delve server so the debugger client and TUI can use separate terminals. This proposal sets the directory of the existing main package. | tui |  | tutorials/go.mod:1, tutorials/basics/main.go:84, README.md:283, README.md:287 | not measured | 43000 | README.md:283 | `{"tools": [{"name": "Delve", "at": "README.md:276"}]}` | Connect from a second terminal with dlv connect 127.0.0.1:43000. |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TEA_TRACE | File path to which Program appends internal input and ANSI output trace logs when set. | no | charm.land/bubbletea/v2 | starts, tests, debug | tea.go:701 | no | runtime output and event trace log file |  |  |
| TEA_DEBUG | Boolean flag enabling writing bubbletea-panic-<unix>.log files on recovered panics. | no | charm.land/bubbletea/v2 | starts, tests, debug | tea.go:1495, tea.go:1527 | no | panic stack dump files |  |  |
| TERM | Terminal type used by Ultraviolet's input reader, renderer, and synchronized-output capability probe. | no | charm.land/bubbletea/v2 | starts, tests | cursed_renderer.go:52, tea.go:1070, tty.go:77, tty.go:207 | no | terminal capability and input decoder selection |  |  |
| TERM_PROGRAM | Terminal emulator identifier checked to avoid synchronized-output probes on Apple Terminal. | no | charm.land/bubbletea/v2 | starts | tea.go:1071 | no | synchronized output capability heuristic |  |  |
| SSH_TTY | SSH TTY marker used to suppress automatic synchronized-output probing over SSH unless overridden by terminal type. | no | charm.land/bubbletea/v2 | starts | tea.go:1072 | no | SSH synchronized output heuristic |  |  |
| WT_SESSION | Windows Terminal session marker indicating synchronized output mode 2026 can be queried. | no | charm.land/bubbletea/v2 | starts | tea.go:1073 | no | Windows Terminal synchronized output detection |  |  |
| COLUMNS | Fallback terminal column width used when TTY size reporting returns non-positive width or under WASM (defaults to 80). | no | charm.land/bubbletea/v2 | starts, tests | tty.go:244, tty.go:246 | no | fallback terminal width | tty.go:234 |  |
| LINES | Fallback terminal row height used when TTY size reporting returns non-positive height or under WASM (defaults to 24). | no | charm.land/bubbletea/v2 | starts, tests | tty.go:257, tty.go:259 | no | fallback terminal height | tty.go:235 |  |
| OSC7577_TOKEN | Terminal-provided session token enabling OSC 7577 Program Resume reporting (read via ansi.ProgramResumeTokenEnv in cursed_renderer.go). | no | charm.land/bubbletea/v2, examples | starts, tests | cursed_renderer.go:53, examples/program-resume/main.go:32 | no | OSC 7577 program resume protocol |  |  |
| BUBBLETEA_LOG | Optional log file path passed to tea.LogToFile by examples/simple. | no | examples | starts, debug | examples/simple/main.go:17 | no | simple example file logging |  |  |
| TEA_LOGFILE | Optional log file path passed to tea.LogToFile by examples/clickable. | no | examples | starts, debug | examples/clickable/main.go:345 | no | clickable example file logging |  |  |
| HELP_DEBUG | Non-empty flag causing examples/help to write logs to debug.log via tea.LogToFile. | no | examples | starts, debug | examples/help/main.go:134 | no | help example debug.log output |  |  |
| EDITOR | Editor executable launched via tea.ExecProcess in examples/exec (defaults to vim). | no | examples | starts | examples/exec/main.go:15 | no | external editor binary for exec example | examples/exec/main.go:15 |  |
| GO111MODULE | Forces Go module mode on during the coverage GitHub Actions workflow. | no | charm.land/bubbletea/v2 | tests | .github/workflows/coverage.yml:12 | no | explicit Go module mode in CI coverage job |  | `[{"where": "ci", "at": ".github/workflows/coverage.yml:12", "how": "literal"}]` |
| GOOS | Go target operating system set to wasip1 or js in WebAssembly CI test and build jobs. | no | charm.land/bubbletea/v2, examples | tests, builds | .github/workflows/build.yml:42, .github/workflows/build.yml:69 | no | cross-compilation OS target (wasip1, js) |  | `[{"where": "ci", "at": ".github/workflows/build.yml:42", "how": "variable"}, {"where": "ci", "at": ".github/workflows/build.yml:69", "how": "variable"}]` |
| GOARCH | Go target architecture set to wasm in WebAssembly CI test and build jobs. | no | charm.land/bubbletea/v2, examples | tests, builds | .github/workflows/build.yml:43, .github/workflows/build.yml:70 | no | cross-compilation architecture target (wasm) |  | `[{"where": "ci", "at": ".github/workflows/build.yml:43", "how": "variable"}, {"where": "ci", "at": ".github/workflows/build.yml:70", "how": "variable"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Root Go unit test files (*_test.go) and testdata/ golden snapshots | Unit test files and golden snapshot fixtures verify the core library during development and are not runtime architecture components. |
| Repository documentation and GitHub metadata (README.md, UPGRADE_GUIDE_V2.md, LICENSE, .gitattributes, .gitignore, .github/ISSUE_TEMPLATE/, .github/dependabot.yml) | Documentation, licence, git settings, issue templates, and Dependabot config are repository tooling/docs rather than runtime code. |
| External reusable CI workflows and GoReleaser include in charmbracelet/meta | .github/workflows/build.yml, lint.yml, release.yml, dependabot-sync.yml, lint-sync.yml, and .goreleaser.yml reference files in the external charmbracelet/meta repository outside this checkout. |

### Of the graph

| what | why |
| --- | --- |
| No active tests in examples or tutorial modules | examples/simple/main_test.go is completely wrapped in a /* ... */ block comment, and tutorials/ contains no *_test.go files. |
| No HTTP routes or databases | Bubble Tea is a Go terminal UI framework library and collection of standalone TUI examples; it exposes no HTTP server routes or database schemas. |
| External reusable CI workflows and GoReleaser template | .github/workflows/build.yml, lint.yml, release.yml, dependabot-sync.yml, lint-sync.yml, and .goreleaser.yml delegate to charmbracelet/meta outside this repository. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| charm.land/bubbletea/v2 | Root module is a Go library with no main package | charm.land/bubbletea/v2 is imported by host applications and exposes no executable entrypoint of its own. | not_started |
| charm.land/bubbletea/v2 | No standalone debug launch command for the root library | The root module is a library without a runnable main package; debugging happens through go test or a host application. | no_debug |
| examples | No active automated tests in the examples module | The only test file, examples/simple/main_test.go, has its entire body commented out inside a /* ... */ block comment. | no_tests |
| examples | No active TUI UI tests for Example TUI applications | The teatest-based tests in examples/simple/main_test.go are disabled and commented out. | no_ui_tests |
| tutorial | No test files in the tutorial module | tutorials/ contains only main.go files and README.md files with no *_test.go files. | no_tests |
| tutorial | No TUI UI tests for Tutorial TUI applications | tutorials/ has no automated UI test suite. | no_ui_tests |
|  | No authentication or user login flows | Bubble Tea and its bundled example/tutorial apps require no login or user accounts (GitHub API and charm.sh calls are unauthenticated GET requests). | no_login |
| charm.land/bubbletea/v2 | Non-lifecycle Taskfile tasks: lint (golangci-lint run), release (semver git tag/push), and fetch-tags (git fetch --tags) | Declared in Taskfile.yaml lines 6-38; linting and git tag release tasks fall outside tests, starts, builds, prepares, and debug. | other_kind |
| charm.land/bubbletea/v2 | Reusable CI workflows and GoReleaser configuration in charmbracelet/meta | .github/workflows/build.yml, lint.yml, release.yml, dependabot-sync.yml, lint-sync.yml, and .goreleaser.yml delegate native build, lint, sync, and release steps to charmbracelet/meta outside this checkout. | outside_repository |
