# jjui (`jjui`)

Written by `python tests/references/case_pages.py` from the references in `examples/jjui/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/idursun/jjui |
| commit | 1c649b77f6dd2026951cdfaeeb09d43ce857cff5 |
| licence | MIT |
| why | Go Bubble Tea terminal UI for Jujutsu (jj) featuring immediate-mode rendering, embedded GopherLua scripting, a Unix-socket askpass credential server, a code-generated action catalog, Nix packaging, and a separate cgo/libghostty PTY end-to-end test module. |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 41 |
| flows | 19 |
| flow steps | 127 |
| modules | 2 |
| entry points | 67 |
| routes joined to callers | 0 |
| external calls | 18 |
| stores | 12 |
| declared commands | 25 |
| proposed commands | 1 |
| environment variables | 23 |
| of which secret | 3 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| jjui | altro |  |  |  | Terminal user interface (TUI) for the Jujutsu (jj) version control system, built in Go with Bubble Tea v2, immediate-mode rendering, embedded GopherLua scripting, a Unix-socket askpass backchannel, Nix packaging, and a libghostty PTY end-to-end test suite. | . | `[{"at": "go.mod:1", "has": "module github.com/idursun/jjui"}, {"at": "README.md:3", "has": "# Jujutsu UI"}]` |  |  |  |  |  |
| TUI application | applicazione |  | jjui | Terminal | The interactive Bubble Tea v2 terminal application that renders the Jujutsu revision graph, diff, review annotation, file blame, operation log, and dialogs over the local jj CLI. | cmd/jjui, internal | `[{"at": "cmd/jjui/main.go:239", "has": "tea.NewProgram(ui.New(appContext)"}, {"at": "internal/ui/ui.go:829", "has": "func NewUI("}]` |  |  |  |  |  |
| Action catalog generator | altro |  | jjui |  | The go:generate tool that parses //jjui:bind annotations on intent types and emits the builtin action catalog, action metadata, and LuaLS type definitions. | cmd/genactions, internal/ui/actions/generate.go | `[{"at": "internal/ui/actions/generate.go:3", "has": "//go:generate go run ../../../cmd/genactions"}, {"at": "cmd/genactions/main.go:55", "has": "func main()"}]` |  |  |  |  |  |
| Unit test harness | altro |  | jjui |  | Shared Go test utilities, mock command runner, render helpers, and jj log fixture generator used by unit tests across the root module. | test | `[{"at": "test/test_command_runner.go:19", "has": "type ExpectedCommand struct"}, {"at": "test/testdata/generate.sh:1", "has": "#!/usr/bin/env bash"}]` |  |  |  |  |  |
| PTY end-to-end test suite | altro |  | jjui |  | Separate Go module (github.com/idursun/jjui/e2e) and Docker Compose environment that builds jjui and exercises it inside a libghostty PTY terminal emulator against isolated jj repositories. | e2e | `[{"at": "e2e/go.mod:1", "has": "module github.com/idursun/jjui/e2e"}, {"at": "e2e/compose.yaml:15", "has": "JJUI_BIN=/tmp/jjui go test -tags=e2e"}]` |  |  |  |  |  |
| Nix packaging and dev shell | altro |  | jjui |  | Nix flake package, overlay, devShell, flake-compat shims, direnv integration, and Taskfile developer tasks. | flake.nix, flake.lock, default.nix, shell.nix, .envrc, nix, Taskfile.yml | `[{"at": "flake.nix:9", "has": "flake-parts.lib.mkFlake"}, {"at": "Taskfile.yml:4", "has": "run:"}]` |  |  |  |  |  |
| Repository automation | altro |  | jjui |  | GitHub Actions workflows for Go formatting/tests, Nix flake checks, cross-platform binary releases, plus CODEOWNERS and issue templates. | .github | `[{"at": ".github/workflows/go.yml:1", "has": "name: Build & Test"}, {"at": ".github/CODEOWNERS:4", "has": "* @idursun"}]` |  |  |  |  |  |
| CLI entry point | altro |  | TUI application |  | Process entry point handling CLI flags (--revset, --period, --limit, --version, --config, --install-lua-types), askpass helper subprocess mode, jj root discovery, config/theme/Lua setup, SIGUSR1 reload watching, and Bubble Tea lifecycle. | cmd/jjui | `[{"at": "cmd/jjui/main.go:61", "has": "func main()"}, {"at": "cmd/jjui/signals_unix.go:17", "has": "signal.Notify(signals, syscall.SIGUSR1)"}]` |  |  |  |  |  |
| Root UI shell and dispatcher | funzionalità |  | TUI application |  | Root Bubble Tea model and 8ms frame-throttled wrapper owning the view layer stack, scope-based key-to-action-to-intent resolution, immediate-mode DisplayContext rendering, split layout, and terminal appearance sync. | internal/ui/ui.go, internal/ui/layers.go, internal/ui/split.go, internal/ui/appearance.go, internal/ui/terminal_palette.go, internal/ui/dispatch, internal/ui/bindings, internal/ui/actions, internal/ui/actionmeta, internal/ui/actionargs, internal/ui/intents, internal/ui/common, internal/ui/layout, internal/ui/render, internal/ui/theme | `[{"at": "internal/ui/ui.go:48", "has": "type Model struct"}, {"at": "internal/ui/ui.go:798", "has": "tea.Tick(time.Millisecond*8"}]` |  |  |  |  |  |
| Revisions graph | schermata |  | TUI application | Terminal | Primary interactive revision log graph with streaming jj log output, text-object focus (change IDs, bookmarks, tags, workspaces, conflicts), and inline/overlay revision operations (rebase, squash, abandon, absorb, describe, file details, evolog, duplicate, revert, set parents, new between, diff range, bookmark/tag/workspace ops, ace jump, target picker). | internal/ui/revisions, internal/ui/graph, internal/parser, internal/screen, internal/ui/operations | `[{"at": "internal/ui/revisions/revisions.go:57", "has": "type Model struct"}, {"at": "internal/ui/graph/graph_streamer.go:33", "has": "func NewGraphStreamer("}]` |  |  |  |  |  |
| Revset and bookmarks bar | schermata |  | TUI application | Terminal | Top header bar for editing revsets with autocompletion and toggling the bookmarks/remotes filter strip with Git remote fetch, push, rename, and remove actions. | internal/ui/revset, internal/ui/common/autocompletion | `[{"at": "internal/ui/revset/revset.go:51", "has": "type Model struct"}, {"at": "internal/ui/revset/bookmarks.go:37", "has": "type bookmarksView struct"}]` |  |  |  |  |  |
| Preview pane | schermata |  | TUI application | Terminal | Resizable right or bottom split pane beside Revisions, Op log, or File view that renders debounced jj show, jj diff, jj op show, jj evolog, bookmark, and remote output for the currently highlighted item. | internal/ui/preview, internal/ui/split | `[{"at": "internal/ui/preview/preview.go:24", "has": "type Model struct"}, {"at": "internal/ui/split.go:47", "has": "preview.New(m.context)"}]` |  |  |  |  |  |
| Diff view | schermata |  | TUI application | Terminal | Full-screen scrollable ANSI diff viewer supporting line wrapping and jumping to individual changed files via the target picker. | internal/ui/diff | `[{"at": "internal/ui/diff/diff.go:403", "has": "func NewWithContext("}, {"at": "internal/ui/ui.go:635", "has": "case intents.DiffShow:"}]` |  |  |  |  |  |
| Code review annotations | schermata |  | TUI application | Terminal | Full-screen Chroma-highlighted diff and file review screen where the user attaches line-range comments across changed files and copies formatted review feedback to the system clipboard. | internal/ui/annotation, internal/ui/syntax | `[{"at": "internal/ui/annotation/model.go:50", "has": "type Model struct"}, {"at": "internal/ui/annotation/model.go:279", "has": "m.clipboardWriter(text)"}]` |  |  |  |  |  |
| File annotation view | schermata |  | TUI application | Terminal | Full-screen line-by-line file blame viewer backed by jj file list and jj file annotate, with fuzzy path selection, in-file search, and a revision history navigation stack. | internal/ui/file_view | `[{"at": "internal/ui/file_view/file_view.go:87", "has": "type Model struct"}, {"at": "internal/ui/file_view/file_view.go:175", "has": "jj.FileAnnotate("}]` |  |  |  |  |  |
| Operation log | schermata |  | TUI application | Terminal | Full-screen browser of jj op log entries supporting quick search, operation diff display, and jj op restore / jj op revert actions. | internal/ui/oplog | `[{"at": "internal/ui/oplog/operation_log.go:42", "has": "type Model struct"}, {"at": "internal/ui/oplog/operation_log.go:88", "has": "jj.OpLogLabelled("}]` |  |  |  |  |  |
| Dialogs and command prompts | schermata |  | TUI application | Terminal | Modal dialogs, status bar, flash notifications, command history, help overlay, undo/redo confirmations, quick search input, exec jj/shell prompt, and Lua choose/input prompts. | internal/ui/exec_prompt, internal/ui/quick_search, internal/ui/undo, internal/ui/redo, internal/ui/help, internal/ui/choose, internal/ui/input, internal/ui/confirmation, internal/ui/fuzzy_input, internal/ui/fuzzy_search, internal/ui/flash, internal/ui/status | `[{"at": "internal/ui/exec_prompt/exec_prompt.go:34", "has": "func New(ctx *context.MainContext"}, {"at": "internal/ui/undo/undo.go:70", "has": "func NewModel("}]` |  |  |  |  |  |
| Askpass password prompt | schermata |  | TUI application | Terminal | Top-priority TUI credential prompt overlay triggered by the askpass server whenever a jj git/ssh subprocess requests a username, password, or passphrase. | internal/ui/password | `[{"at": "internal/ui/password/password.go:23", "has": "func New(msg common.TogglePasswordMsg)"}, {"at": "internal/ui/ui.go:470", "has": "if m.password != nil"}]` |  |  |  |  |  |
| Jujutsu command bridge | funzionalità |  | TUI application |  | Command builder and subprocess execution bridge that invokes jj in immediate, streaming, background (with askpass env), and interactive TTY modes, as well as user $SHELL commands. | internal/ui/context, internal/jj, internal/ui/exec_process | `[{"at": "internal/ui/context/command_runner.go:31", "has": "type MainCommandRunner struct"}, {"at": "internal/ui/exec_process/exec_process.go:36", "has": "func ExecLine("}]` |  |  |  |  |  |
| Askpass backchannel server | autenticazione |  | TUI application |  | Local Unix domain socket server with peer-credential descendant-PID verification (tailscale/peercred) that intercepts GIT_ASKPASS and SSH_ASKPASS from jj child processes and relays prompts to the TUI. | internal/askpass | `[{"at": "internal/askpass/server.go:108", "has": "func (s *Server) StartListening()"}, {"at": "internal/askpass/server.go:284", "has": "func ensureConnFromDescendant("}]` |  |  |  |  |  |
| Configuration and theme loader | funzionalità |  | TUI application |  | Loads embedded defaults, global and repository TOML configs, bindings profiles, custom themes layered with jj config colors, LuaLS type definitions, and persistent prompt history. | internal/config | `[{"at": "internal/config/config.go:14", "has": "//go:embed default/*.toml default/types.lua"}, {"at": "internal/config/loader.go:398", "has": "func ResolveTheme("}]` |  |  |  |  |  |
| Lua scripting runtime | funzionalità |  | TUI application |  | Embedded GopherLua VM that evaluates config.lua setup(config) hooks and executes coroutine-based custom actions with access to UI state, builtin actions, jj, $SHELL, dialogs, and clipboard. | internal/scripting | `[{"at": "internal/scripting/config.go:20", "has": "func InitVM("}, {"at": "internal/scripting/lua.go:43", "has": "func RunScript("}]` |  |  |  |  |  |
| Configuration and Lua scripts | filesystem |  | TUI application |  | User ($JJUI_CONFIG_DIR or $XDG_CONFIG_HOME/jjui) and repository (.jjui/) config.toml, bindings profiles, config.lua, Lua modules, and generated types.lua/.luarc.json files on disk. | internal/config/loader.go::LoadConfigFile, internal/config/loader.go::LoadRepoConfigFile, internal/config/loader.go::LoadLuaConfigFile, internal/config/loader.go::LoadRepoLuaConfigFile, internal/config/loader.go::SetupLuaTypes | `[{"at": "internal/config/loader.go:213", "has": "os.ReadFile(configFile)"}, {"at": "internal/config/loader.go:354", "has": "os.WriteFile(dest, data"}]` |  |  |  |  |  |
| Theme files | filesystem |  | TUI application |  | User TOML theme files under <configDir>/themes/<name>.toml read at startup, on runtime theme switches, on OS color scheme change, and on SIGUSR1. | internal/config/loader.go::LoadTheme | `[{"at": "internal/config/loader.go:326", "has": "filepath.Join(filepath.Dir(configFilePath), \"themes\""}, {"at": "internal/config/loader.go:328", "has": "os.ReadFile(themeFile)"}]` |  |  |  |  |  |
| Prompt history cache | filesystem |  | TUI application |  | Per-mode line history files (search, exec_jj, exec_sh) stored under <UserCacheDir>/jjui/history/, read lazily on prompt open and appended on program exit. | internal/config/history.go::History | `[{"at": "internal/config/history.go:64", "has": "os.ReadFile(h.historyFile())"}, {"at": "internal/config/history.go:130", "has": "filepath.Join(cacheDir, \"jjui\", \"history\""}]` |  |  |  |  |  |
| Debug log file | filesystem |  | TUI application |  | Optional debug.log file created in the working directory when JJUI_DEBUG is set. | cmd/jjui/main.go::run | `[{"at": "cmd/jjui/main.go:131", "has": "os.Getenv(\"JJUI_DEBUG\")"}, {"at": "cmd/jjui/main.go:132", "has": "tea.LogToFile(\"debug.log\""}]` |  |  |  |  |  |
| Askpass Unix socket | filesystem |  | TUI application |  | Ephemeral Unix domain socket file in $TMPDIR/jjui-askpass-<pid>-<rand>.sock connecting the askpass helper subprocess to the running jjui instance. | internal/askpass/server.go::Server | `[{"at": "internal/askpass/server.go:36", "has": "filepath.Join(os.TempDir(), name)"}, {"at": "internal/askpass/server.go:109", "has": "net.ListenUnix(\"unix\""}]` |  |  |  |  |  |
| Go CI workflow | altro |  | Repository automation | Github Actions | Checks go fmt and go mod tidy, then runs go test -v ./... on ubuntu-latest and macos-latest on pushes and pull requests to main. | .github/workflows/go.yml | `[{"at": ".github/workflows/go.yml:19", "has": "go fmt ./..."}, {"at": ".github/workflows/go.yml:35", "has": "go test -v ./..."}]` |  |  |  |  |  |
| Nix flake check workflow | altro |  | Repository automation | Github Actions | Installs Nix and runs nix flake check on ubuntu-latest for pull requests and pushes to main. | .github/workflows/nix.yml | `[{"at": ".github/workflows/nix.yml:12", "has": "cachix/install-nix-action"}, {"at": ".github/workflows/nix.yml:13", "has": "nix flake check"}]` |  |  |  |  |  |
| Release workflow | altro |  | Repository automation | Github Actions | Cross-compiles jjui binaries for darwin, windows, and linux (amd64 and arm64) and uploads zip archives to GitHub Releases. | .github/workflows/release.yml | `[{"at": ".github/workflows/release.yml:37", "has": "go build -ldflags="}, {"at": ".github/workflows/release.yml:40", "has": "softprops/action-gh-release"}]` |  |  |  |  |  |
| Developer | attore | external |  |  | The user operating jjui in a terminal to inspect and modify a Jujutsu repository, or a contributor running tests and releases. |  | `[{"at": "cmd/jjui/main.go:55", "has": "Usage: jjui [flags] [location]"}]` | cmd/jjui/main.go:55, README.md:5 |  |  |  |  |
| Terminal | dispositivo | external |  |  | Interactive terminal emulator (TTY or PTY) hosting the Bubble Tea alternate screen, mouse/keyboard input, window title, and OSC 11 / mode 2031 light-dark color scheme queries. |  | `[{"at": "internal/ui/ui.go:820", "has": "v.AltScreen = true"}, {"at": "internal/ui/appearance.go:79", "has": "ansi.SetModeLightDark"}]` | cmd/jjui/main.go:239, internal/ui/ui.go:820, internal/ui/appearance.go:79 |  |  |  |  |
| Jujutsu CLI (jj) | servizio o API | external |  |  | External jj binary executed as a subprocess for every repository query, graph stream, diff, annotation, operation log, revision mutation, and Git sync. |  | `[{"at": "cmd/jjui/main.go:119", "has": "exec.Command(\"jj\", \"root\""}, {"at": "internal/ui/context/command_runner.go:38", "has": "exec.Command(\"jj\", args...)"}]` | cmd/jjui/main.go:119, internal/ui/context/command_runner.go:38, internal/ui/context/command_runner.go:58, internal/ui/context/command_runner.go:88, internal/ui/context/command_runner.go:146 | provider | local version control engine | local subprocess invocations over pipes and TTY |  |
| Jujutsu repository | filesystem | external |  |  | The local Jujutsu repository working copy and .jj store operated on by jj, which may also hold repo-local .jjui/config.toml and .jjui/config.lua files. |  | `[{"at": "cmd/jjui/main.go:129", "has": "rootLocation := strings.TrimSpace"}, {"at": "internal/config/loader.go:221", "has": "filepath.Join(repoRoot, \".jjui\", \"config.toml\")"}]` | cmd/jjui/main.go:119, internal/config/loader.go:221 |  |  |  |  |
| External editor and shell | servizio o API | external |  |  | The user's $EDITOR/$VISUAL (opened by jjui --config) and $SHELL (executed by the exec-shell prompt and Lua exec_shell). |  | `[{"at": "internal/config/config.go:333", "has": "exec.Command(editor, configFile)"}, {"at": "internal/ui/exec_process/exec_process.go:54", "has": "os.Getenv(\"SHELL\")"}]` | internal/config/config.go:333, internal/ui/exec_process/exec_process.go:54, internal/ui/exec_process/exec_process.go:98 | provider | interactive command shell and configuration editor | local subprocess inheriting TTY stdio |  |
| System clipboard | dispositivo | external |  |  | Host OS clipboard written to by Code review annotations and the Lua copy_to_clipboard helper via github.com/atotto/clipboard. |  | `[{"at": "internal/ui/annotation/model.go:101", "has": "clipboardWriter: clipboard.WriteAll"}, {"at": "internal/scripting/lua.go:317", "has": "clipboard.WriteAll(text)"}]` | internal/ui/annotation/model.go:101, internal/scripting/lua.go:317 |  |  |  |  |
| Git and SSH remotes | servizio o API | external |  |  | Configured Git remotes synchronized via jj git fetch and jj git push, whose authentication prompts are relayed through jjui's askpass server. |  | `[{"at": "internal/jj/commands.go:373", "has": "\"git\", \"fetch\""}, {"at": "internal/askpass/server.go:268", "has": "\"GIT_ASKPASS=\""}]` | internal/jj/commands.go:372, internal/jj/commands.go:380, internal/askpass/server.go:268 | piattaforma di integrazione | remote Git repositories for fetch and push | reached through jj git fetch/push subprocesses with GIT_ASKPASS and SSH_ASKPASS callbacks |  |
| Github Actions | servizio o API | external |  |  | Executes the Go lint/test matrix, Nix flake check, and cross-platform release publishing workflows. |  | `[{"at": ".github/workflows/go.yml:9", "has": "runs-on: ubuntu-latest"}, {"at": ".github/workflows/release.yml:20", "has": "runs-on: ubuntu-22.04"}]` | .github/workflows/go.yml, .github/workflows/nix.yml, .github/workflows/release.yml | provider | CI and release workflow runner | GitHub Actions YAML workflows triggered by pushes, pull requests, and releases | github.actions |
| GitHub | servizio o API | external |  |  | Hosts release zips uploaded by CI, the pinned jj binary and Ghostty sources fetched by e2e/Dockerfile, and Nix flake inputs. |  | `[{"at": "e2e/Dockerfile:42", "has": "https://github.com/jj-vcs/jj/releases/download"}, {"at": "e2e/Dockerfile:51", "has": "https://github.com/ghostty-org/ghostty.git"}]` | .github/workflows/release.yml:40, e2e/Dockerfile:42, e2e/Dockerfile:51, flake.nix:5, default.nix:8 | provider | release artifact host and source host for jj, Ghostty, and Nix inputs | HTTPS tarball/git fetches at build time and release asset upload via action-gh-release | github |
| Docker Hub | altro | external |  |  | Supplies the golang:1.27-trixie base image for e2e tests and nixos/nix:latest for Taskfile's nix:update-vendor-hash task. |  | `[{"at": "e2e/Dockerfile:4", "has": "FROM golang:1.27-trixie"}, {"at": "Taskfile.yml:73", "has": "nixos/nix:latest"}]` | e2e/Dockerfile:4, Taskfile.yml:73 | provider | container registry for base images | Docker image pull during e2e container builds and Nix vendor-hash updates | docker-hub |
| Zig downloads | servizio o API | external |  |  | ziglang.org, from which e2e/Dockerfile downloads Zig 0.16.0 to compile libghostty-vt. |  | `[{"at": "e2e/Dockerfile:28", "has": "https://ziglang.org/download/"}]` | e2e/Dockerfile:28 | provider | source of the pinned Zig compiler tarball | HTTPS archive download during e2e Docker image build |  |

## 4. Flows

### Startup and revision graph streaming

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico, funzionale |
| nodes | Developer, CLI entry point, Jujutsu CLI (jj), Jujutsu repository, Debug log file, Configuration and Lua scripts, Theme files, Configuration and theme loader, Lua scripting runtime, Askpass backchannel server, Askpass Unix socket, Root UI shell and dispatcher, Revisions graph, Jujutsu command bridge, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | CLI entry point | jjui [flags] [location] started by the user |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Terminal | interactive revision graph rendered in alternate screen |
| state change | Askpass Unix socket | listening askpass socket created on Unix platforms |
| state change | Debug log file | debug.log opened when JJUI_DEBUG is non-empty |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | CLI entry point | jjui invocation with optional flags and repository path | attiva | cmd/jjui/main.go:73 | flag.Parse() |
| 2 | CLI entry point | Jujutsu CLI (jj) | jj root --color=always in target location | chiama | cmd/jjui/main.go:119 | exec.Command("jj", "root" |
| 3 | Jujutsu repository | Jujutsu CLI (jj) | resolved repository root path | legge | cmd/jjui/main.go:129 | rootLocation := strings.TrimSpace |
| 4 | CLI entry point | Debug log file | debug trace lines when JJUI_DEBUG is set | scrive | cmd/jjui/main.go:132 | tea.LogToFile("debug.log" |
| 5 | CLI entry point | Jujutsu command bridge | workspace root and jj config list query | chiama | cmd/jjui/main.go:142 | context.NewAppContext(rootLocation |
| 6 | Jujutsu command bridge | Jujutsu CLI (jj) | jj config list --include-defaults | chiama | internal/ui/context/main_context.go:72 | RunCommandImmediate(jj.ConfigListAll()) |
| 7 | Configuration and Lua scripts | Configuration and theme loader | global and repo-local config.toml and config.lua contents | legge | cmd/jjui/main.go:145 | config.LoadConfigFile() |
| 8 | CLI entry point | Configuration and theme loader | loaded TOML configuration and theme resolution request | chiama | cmd/jjui/main.go:216 | config.ResolveTheme( |
| 9 | Theme files | Configuration and theme loader | configured user theme TOML colors | legge | internal/config/loader.go:328 | os.ReadFile(themeFile) |
| 10 | CLI entry point | Lua scripting runtime | config.lua setup(config) initialization | chiama | cmd/jjui/main.go:187 | scripting.RunSetup( |
| 11 | CLI entry point | Askpass backchannel server | listener start when askpass.enabled is true | chiama | cmd/jjui/main.go:243 | askpassServer.StartListening() |
| 12 | Askpass backchannel server | Askpass Unix socket | bound Unix socket file in $TMPDIR | scrive | internal/askpass/server.go:109 | net.ListenUnix("unix" |
| 13 | CLI entry point | Root UI shell and dispatcher | Bubble Tea program startup | attiva | cmd/jjui/main.go:239 | tea.NewProgram(ui.New(appContext) |
| 14 | Root UI shell and dispatcher | Revisions graph | initial graph load command | chiama | internal/ui/ui.go:89 | m.revisions.Init() |
| 15 | Revisions graph | Jujutsu command bridge | streaming jj log request with revset and template | chiama | internal/ui/graph/graph_streamer.go:36 | runner.RunCommandStreaming(ctx, jj.Log( |
| 16 | Jujutsu command bridge | Jujutsu CLI (jj) | jj log --color debug subprocess stream | chiama | internal/ui/context/command_runner.go:58 | exec.CommandContext(ctx, "jj", args...) |
| 17 | Jujutsu CLI (jj) | Revisions graph | labelled revision graph rows parsed in batches | trasferisce | internal/ui/graph/graph_streamer.go:96 | parser.ParseRowsStreaming( |
| 18 | Root UI shell and dispatcher | Terminal | cached ANSI alternate-screen frames rendered at up to 8ms cadence | trasferisce | internal/ui/ui.go:811 | tea.NewView(w.cachedFrame) |

### Revision mutations via operations

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Terminal, Root UI shell and dispatcher, Revisions graph, Jujutsu command bridge, Jujutsu CLI (jj), Jujutsu repository |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Revisions graph | key binding or mouse click triggering a revision or file operation |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Jujutsu repository | repository state modified by jj and revision graph refreshed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Terminal | key press or mouse click on a revision or text object | attiva | internal/ui/ui.go:225 | case tea.KeyMsg: |
| 2 | Terminal | Root UI shell and dispatcher | Bubble Tea key or mouse event | trasferisce | internal/ui/ui.go:228 | m.resolver.ResolveKey(msg, scopes) |
| 3 | Root UI shell and dispatcher | Revisions graph | resolved operation intent (rebase, squash, abandon, describe, details, bookmark, tag, workspace) | chiama | internal/ui/ui.go:250 | common.RouteIntent(scopes[start:], result.Intent) |
| 4 | Revisions graph | Jujutsu command bridge | jj mutation arguments (e.g. rebase, squash, abandon, split, restore, describe, new, edit) | chiama | internal/ui/operations/rebase/rebase_operation.go:142 | r.context.RunCommand(jj.Rebase( |
| 5 | Jujutsu command bridge | Jujutsu CLI (jj) | background or interactive jj mutation subprocess | chiama | internal/ui/context/command_runner.go:88 | exec.Command("jj", args...) |
| 6 | Jujutsu CLI (jj) | Jujutsu repository | updated commits, bookmarks, tags, files, or workspaces | scrive | internal/ui/operations/squash/squash_operation.go:89 | s.context.RunCommand(args, continuation) |

### Revset filtering and bookmarks view

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Revset and bookmarks bar, Jujutsu command bridge, Jujutsu CLI (jj), Root UI shell and dispatcher, Revisions graph |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Revset and bookmarks bar | revset editor or bookmarks/remotes filter activation |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Revisions graph | revision log re-queried and filtered by the active revset |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Revset and bookmarks bar | revset expression or bookmark filter input | attiva | internal/ui/ui.go:612 | case intents.Edit: |
| 2 | Revset and bookmarks bar | Jujutsu command bridge | revset validation and remote listing queries | chiama | internal/ui/revset/revset.go:310 | RunCommandImmediate(jj.RevsetValidate(value)) |
| 3 | Jujutsu command bridge | Jujutsu CLI (jj) | jj log -r <revset> -n 1 and jj git remote list | chiama | internal/ui/revset/bookmarks.go:218 | RunCommandImmediate(jj.GitRemoteList()) |
| 4 | Revset and bookmarks bar | Root UI shell and dispatcher | UpdateRevSetMsg with new revset | trasferisce | internal/ui/ui.go:287 | case common.UpdateRevSetMsg: |
| 5 | Root UI shell and dispatcher | Revisions graph | refresh trigger with updated CurrentRevset | attiva | internal/ui/ui.go:297 | return common.Refresh |

### Live selection preview

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Developer, Revisions graph, Root UI shell and dispatcher, Preview pane, Jujutsu command bridge, Jujutsu CLI (jj), Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Preview pane | preview toggle hotkey or cursor movement while preview is open |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Terminal | updated preview output rendered in the split pane |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Revisions graph | navigation moving highlight across revisions, files, objects, or operations | attiva | internal/ui/ui.go:158 | highlighted := m.Selection().Highlighted |
| 2 | Revisions graph | Root UI shell and dispatcher | SelectionChangedMsg for newly highlighted item | trasferisce | internal/ui/ui.go:163 | common.SelectionChanged(highlighted) |
| 3 | Root UI shell and dispatcher | Preview pane | selection change and split-pane visibility update | chiama | internal/ui/split.go:83 | m.splitContainer.ToggleContent(previewContentID) |
| 4 | Preview pane | Jujutsu command bridge | debounced templated preview command (jj show, jj diff, jj op show, jj evolog) with terminal width env | chiama | internal/ui/preview/preview.go:257 | RunCommandImmediateWithEnv(args, env) |
| 5 | Jujutsu command bridge | Jujutsu CLI (jj) | jj preview subprocess with DFT_WIDTH/COLUMNS/LINES | chiama | internal/ui/context/command_runner.go:41 | c.Env = append(os.Environ(), env...) |
| 6 | Jujutsu CLI (jj) | Preview pane | ANSI-colored preview text | trasferisce | internal/ui/preview/preview.go:160 | case updatePreviewContentMsg: |
| 7 | Preview pane | Terminal | rendered split viewport beside primary view | trasferisce | internal/ui/split.go:134 | m.splitContainer.Render(m.displayContext |

### Full-screen diff inspection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Revisions graph, Root UI shell and dispatcher, Diff view, Jujutsu command bridge, Jujutsu CLI (jj), Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Revisions graph | show diff hotkey on a revision, bookmark, file, or oplog entry |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Terminal | full-screen diff displayed with optional per-file navigation |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Revisions graph | show-diff action on revision, file, or bookmark branch | attiva | internal/ui/revisions/revisions.go:1454 | args := jj.Diff( |
| 2 | Revisions graph | Jujutsu command bridge | initial jj diff or jj diff --from/--to query | chiama | internal/ui/revisions/revisions.go:1459 | RunCommandImmediateWithEnv(args, m.context.DiffEnv()) |
| 3 | Revisions graph | Root UI shell and dispatcher | DiffShow intent carrying diff output and args | trasferisce | internal/ui/revisions/revisions.go:1460 | intents.DiffShow{Content: |
| 4 | Root UI shell and dispatcher | Diff view | open full-screen diff layer | attiva | internal/ui/ui.go:640 | m.openScreen(model) |
| 5 | Diff view | Jujutsu command bridge | per-file diff and changed-file summary requests | chiama | internal/ui/diff/diff.go:453 | RunCommandImmediateWithEnv(args, env) |
| 6 | Jujutsu command bridge | Jujutsu CLI (jj) | jj diff subprocess execution | chiama | internal/ui/context/command_runner.go:38 | exec.Command("jj", args...) |
| 7 | Diff view | Terminal | scrollable or wrapped ANSI diff lines | trasferisce | internal/ui/diff/diff.go:69 | dl.AddDraw(box.R, buf.Render() |

### Code review annotation and clipboard export

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Developer, Revisions graph, Root UI shell and dispatcher, Code review annotations, Jujutsu command bridge, Jujutsu CLI (jj), System clipboard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Revisions graph | open annotation view hotkey |
| controllo dell'interfaccia | Code review annotations | copy review comments action |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | System clipboard | formatted review comments copied to OS clipboard |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Revisions graph | open code review annotation action on a revision or bookmark | attiva | internal/ui/revisions/revisions.go:1472 | intents.AnnotationShow{ChangeID: |
| 2 | Revisions graph | Root UI shell and dispatcher | AnnotationShow intent with change ID and optional range base | trasferisce | internal/ui/ui.go:642 | case intents.AnnotationShow: |
| 3 | Root UI shell and dispatcher | Code review annotations | open full-screen annotation review layer | attiva | internal/ui/ui.go:647 | m.openScreen(model) |
| 4 | Code review annotations | Jujutsu command bridge | requests for git-format diff, commit description, and full file contents | chiama | internal/ui/annotation/loader.go:58 | RunCommandImmediate(diffArgs) |
| 5 | Jujutsu command bridge | Jujutsu CLI (jj) | jj diff --git and jj file show invocations | chiama | internal/ui/annotation/loader.go:95 | RunCommandImmediate(jj.FileShow( |
| 6 | Code review annotations | System clipboard | formatted line-anchored review comments | scrive | internal/ui/annotation/model.go:279 | m.clipboardWriter(text) |

### File blame inspection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Root UI shell and dispatcher, File annotation view, Jujutsu command bridge, Jujutsu CLI (jj), Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Root UI shell and dispatcher | open file annotation view hotkey |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Terminal | annotated file blame view shown with revision history navigation |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Root UI shell and dispatcher | FileViewOpen intent for selected revision and optional file | attiva | internal/ui/ui.go:620 | case intents.FileViewOpen: |
| 2 | Root UI shell and dispatcher | File annotation view | open full-screen file view layer | attiva | internal/ui/ui.go:631 | m.openScreen(model) |
| 3 | File annotation view | Jujutsu command bridge | jj file list and jj file annotate queries | chiama | internal/ui/file_view/file_view.go:155 | jj.FilesInRevision(m.commit) |
| 4 | Jujutsu command bridge | Jujutsu CLI (jj) | jj file annotate --color debug subprocess | chiama | internal/ui/file_view/file_view.go:175 | jj.FileAnnotate(f.revision, m.path) |
| 5 | Jujutsu CLI (jj) | File annotation view | line-by-line blame attribution and source lines | trasferisce | internal/ui/file_view/file_view.go:181 | parseAnnotation(out) |
| 6 | File annotation view | Terminal | syntax-highlighted annotated file lines | trasferisce | internal/ui/ui.go:446 | m.renderSplit(screen, content) |

### Operation log browsing and undo/redo

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Root UI shell and dispatcher, Operation log, Dialogs and command prompts, Jujutsu command bridge, Jujutsu CLI (jj), Jujutsu repository |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Operation log | open oplog view and restore/revert an operation |
| controllo dell'interfaccia | Dialogs and command prompts | undo or redo confirmation dialog |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Jujutsu repository | repository rolled back or restored to selected operation |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Root UI shell and dispatcher | OpLogOpen, Undo, or Redo intent | attiva | internal/ui/ui.go:590 | case intents.OpLogOpen: |
| 2 | Root UI shell and dispatcher | Operation log | open operation log screen | attiva | internal/ui/ui.go:592 | m.openScreen(model) |
| 3 | Root UI shell and dispatcher | Dialogs and command prompts | open undo or redo confirmation dialog | attiva | internal/ui/ui.go:595 | undo.NewModel(m.context) |
| 4 | Operation log | Jujutsu command bridge | jj op log, jj op show, jj op restore, or jj op revert command | chiama | internal/ui/oplog/operation_log.go:231 | RunCommand(jj.OpRestore(opId) |
| 5 | Dialogs and command prompts | Jujutsu command bridge | jj undo or jj redo command after confirmation | chiama | internal/ui/undo/undo.go:77 | context.RunCommand(jj.Undo() |
| 6 | Jujutsu command bridge | Jujutsu CLI (jj) | operation log query or rollback subprocess | chiama | internal/ui/redo/redo.go:77 | context.RunCommand(jj.Redo() |
| 7 | Jujutsu CLI (jj) | Jujutsu repository | restored or reverted repository operation state | scrive | internal/ui/oplog/operation_log.go:242 | RunCommand(jj.OpRevert(opId) |

### Git remote synchronization

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Developer, Revset and bookmarks bar, Jujutsu command bridge, Jujutsu CLI (jj), Git and SSH remotes, Jujutsu repository |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Revset and bookmarks bar | Git fetch/push/remote action on the remotes strip or focused bookmark |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Git and SSH remotes | pushed bookmarks or tags updated on remote |
| state change | Jujutsu repository | fetched commits and remote bookmarks recorded locally |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Revset and bookmarks bar | fetch or push action on a remote or bookmark | attiva | internal/ui/revset/bookmarks.go:327 | RunCommand(jj.GitFetch( |
| 2 | Revset and bookmarks bar | Jujutsu command bridge | jj git fetch, jj git push, or remote rename/remove args | chiama | internal/ui/revset/bookmarks.go:344 | RunCommand(jj.GitPush( |
| 3 | Jujutsu command bridge | Jujutsu CLI (jj) | jj git subprocess with askpass environment | chiama | internal/ui/context/command_runner.go:88 | exec.Command("jj", args...) |
| 4 | Jujutsu CLI (jj) | Git and SSH remotes | Git pack fetch or push over HTTPS or SSH | chiama | internal/jj/commands.go:381 | "git", "push" |
| 5 | Jujutsu CLI (jj) | Jujutsu repository | updated remote-tracking bookmarks and commits | scrive | internal/jj/commands.go:373 | "git", "fetch" |

### Askpass credential prompt

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale, tecnico |
| nodes | Jujutsu command bridge, Jujutsu CLI (jj), Git and SSH remotes, CLI entry point, Askpass Unix socket, Askpass backchannel server, Root UI shell and dispatcher, Askpass password prompt, Developer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | CLI entry point | jjui re-invoked by git or ssh with JJUI_ASKPASS_ADDR set |
| controllo dell'interfaccia | Askpass password prompt | credential submitted or cancelled in the TUI password overlay |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | CLI entry point | credential printed to stdout of the askpass helper subprocess and cleared from server memory |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Jujutsu command bridge | Askpass backchannel server | subprocess registration returning ephemeral key and askpass env vars | chiama | internal/ui/context/command_runner.go:83 | a.Askpass.NewSubprocess( |
| 2 | Jujutsu command bridge | Jujutsu CLI (jj) | jj command with GIT_ASKPASS, SSH_ASKPASS, JJUI_ASKPASS_ADDR, and JJUI_ASKPASS_KEY | chiama | internal/askpass/server.go:268 | "GIT_ASKPASS=" |
| 3 | Jujutsu CLI (jj) | Git and SSH remotes | authenticated remote operation triggering credential prompt | chiama | internal/askpass/server.go:270 | "SSH_ASKPASS=" |
| 4 | Jujutsu CLI (jj) | CLI entry point | re-invocation of jjui binary as GIT_ASKPASS/SSH_ASKPASS helper with prompt argument | attiva | cmd/jjui/main.go:69 | askpassServer.IsSubprocess() |
| 5 | CLI entry point | Askpass Unix socket | ephemeral key and prompt line over Unix socket | scrive | internal/askpass/server.go:76 | net.Dial("unix", addr) |
| 6 | Askpass Unix socket | Askpass backchannel server | peer connection verified as descendant PID via tailscale/peercred | legge | internal/askpass/server.go:205 | ensureConnFromDescendant(conn, *sub.pid) |
| 7 | Askpass backchannel server | Root UI shell and dispatcher | TogglePasswordMsg with sanitized prompt and response channel | trasferisce | cmd/jjui/main.go:266 | send(common.TogglePasswordMsg{ |
| 8 | Root UI shell and dispatcher | Askpass password prompt | open credential input overlay | attiva | internal/ui/ui.go:375 | password.New(msg) |
| 9 | Developer | Askpass password prompt | entered username, password, or passphrase | attiva | internal/ui/password/password.go:58 | m.passwordCh <- []byte |
| 10 | Askpass password prompt | Askpass backchannel server | submitted credential bytes | trasferisce | cmd/jjui/main.go:277 | case pw := <-password: |
| 11 | Askpass backchannel server | Askpass Unix socket | credential payload written back to verified askpass peer | scrive | internal/askpass/server.go:233 | conn.Write(append([]byte{' '}, pass...)) |
| 12 | Askpass Unix socket | CLI entry point | credential forwarded to stdout for git or ssh | legge | internal/askpass/server.go:99 | os.Stdout.ReadFrom(conn) |

### Custom jj and shell command execution

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Developer, Root UI shell and dispatcher, Dialogs and command prompts, Jujutsu command bridge, Jujutsu CLI (jj), External editor and shell |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Dialogs and command prompts | submission of a custom jj or shell command in the exec prompt |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Root UI shell and dispatcher | TTY restored after command completion and revision graph refreshed (reopening prompt on error) |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Root UI shell and dispatcher | ExecJJ or ExecShell prompt intent | attiva | internal/ui/ui.go:614 | case intents.ExecJJ: |
| 2 | Root UI shell and dispatcher | Dialogs and command prompts | open exec prompt with history suggestions | attiva | internal/ui/ui.go:615 | exec_prompt.New(m.context, common.ExecJJ |
| 3 | Dialogs and command prompts | Root UI shell and dispatcher | ExecMsg carrying command line and mode | trasferisce | internal/ui/exec_prompt/exec_prompt.go:101 | exec_process.ExecMsgFromLine(prompt, input) |
| 4 | Root UI shell and dispatcher | Jujutsu command bridge | ExecLine handoff releasing TTY via tea.Exec | chiama | internal/ui/ui.go:275 | exec_process.ExecLine(m.context, msg) |
| 5 | Jujutsu command bridge | Jujutsu CLI (jj) | custom templated jj arguments on the live TTY | chiama | internal/ui/exec_process/exec_process.go:50 | execProgram("jj", args |
| 6 | Jujutsu command bridge | External editor and shell | $SHELL -c <line> with context placeholder env vars | chiama | internal/ui/exec_process/exec_process.go:59 | execProgram(program, args, ctx.Location, replacements |

### Lua script action execution

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Developer, Root UI shell and dispatcher, Lua scripting runtime, Dialogs and command prompts, Jujutsu command bridge, System clipboard, External editor and shell |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Root UI shell and dispatcher | key binding resolving to a TOML or config.lua Lua action |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Root UI shell and dispatcher | Lua coroutine runs builtin actions, dialogs, jj/shell commands, or clipboard writes in sequence |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Root UI shell and dispatcher | key bound to a built-in or user-defined Lua action | attiva | internal/ui/ui.go:240 | if result.LuaScript != "" |
| 2 | Root UI shell and dispatcher | Lua scripting runtime | coroutine script launch and async Bubble Tea message resumption | chiama | internal/ui/ui.go:670 | scripting.RunScript(m.context, script) |
| 3 | Lua scripting runtime | Dialogs and command prompts | choose() or input() dialog requests yielding until user replies | chiama | internal/scripting/lua.go:379 | choose.ShowOrdered( |
| 4 | Lua scripting runtime | Jujutsu command bridge | jj(), jj_async(), and jj_interactive() subprocess calls | chiama | internal/scripting/lua.go:286 | ctx.RunCommandImmediate(args) |
| 5 | Lua scripting runtime | System clipboard | text written by copy_to_clipboard() | scrive | internal/scripting/lua.go:317 | clipboard.WriteAll(text) |
| 6 | Lua scripting runtime | External editor and shell | shell command invoked via exec_shell() | chiama | internal/scripting/lua.go:332 | exec_process.ExecLine(ctx, msg) |

### Configuration editing and LuaLS setup

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Developer, CLI entry point, Configuration and theme loader, Configuration and Lua scripts, External editor and shell |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI entry point | jjui --config or jjui --install-lua-types |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Configuration and Lua scripts | config.toml created/edited or types.lua and .luarc.json written in config directory |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | CLI entry point | jjui --config or jjui --install-lua-types invocation | attiva | cmd/jjui/main.go:88 | case installLuaTypes: |
| 2 | CLI entry point | Configuration and theme loader | SetupLuaTypes() or Edit() dispatch | chiama | cmd/jjui/main.go:102 | return config.Edit() |
| 3 | Configuration and theme loader | Configuration and Lua scripts | created config.toml or written types.lua and .luarc.json | scrive | internal/config/loader.go:388 | os.WriteFile(luaRCPath, content |
| 4 | Configuration and theme loader | External editor and shell | $EDITOR/$VISUAL launched on config.toml | chiama | internal/config/config.go:333 | exec.Command(editor, configFile) |

### Prompt history persistence

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | tecnico, dati |
| nodes | Prompt history cache, Dialogs and command prompts, CLI entry point, Configuration and theme loader |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Dialogs and command prompts | opening or submitting exec_prompt or quick_search |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Prompt history cache | new entries persisted under <UserCacheDir>/jjui/history/ on exit |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Prompt history cache | Dialogs and command prompts | saved search and exec command entries loaded lazily on prompt open | legge | internal/ui/exec_prompt/exec_prompt.go:45 | m.history().Entries() |
| 2 | Dialogs and command prompts | Configuration and theme loader | newly submitted search or exec lines appended in memory | scrive | internal/ui/quick_search/quick_search.go:75 | m.history().Append(input) |
| 3 | CLI entry point | Configuration and theme loader | deferred Histories.Flush() on process exit | chiama | cmd/jjui/main.go:143 | defer appContext.Histories.Flush() |
| 4 | Configuration and theme loader | Prompt history cache | new unique history lines appended to cache files | scrive | internal/config/history.go:116 | os.OpenFile(file, os.O_APPEND\|os.O_CREATE\|os.O_WRONLY |

### Live theme reload and appearance sync

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico, hardware |
| nodes | Terminal, CLI entry point, Root UI shell and dispatcher, Theme files, Configuration and theme loader |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | CLI entry point | SIGUSR1 sent to the jjui process on Unix |
| evento hardware | Terminal | OS light/dark appearance change via DEC mode 2031 or 1s OSC 11 poll |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Root UI shell and dispatcher | DefaultPalette updated and ThemeChangedMsg broadcast to redraw views |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal | Root UI shell and dispatcher | mode 2031 light/dark events or OSC 11 background/palette replies | trasferisce | internal/ui/appearance.go:55 | case uv.DarkColorSchemeEvent: |
| 2 | CLI entry point | Root UI shell and dispatcher | ReloadThemeMsg triggered by Unix SIGUSR1 signal | attiva | cmd/jjui/signals_unix.go:20 | p.Send(common.ReloadThemeMsg{}) |
| 3 | Root UI shell and dispatcher | Configuration and theme loader | ResolveTheme request for active dark/light mode | chiama | internal/ui/appearance.go:162 | config.ResolveTheme( |
| 4 | Theme files | Configuration and theme loader | re-read user theme TOML colors | legge | internal/config/loader.go:328 | os.ReadFile(themeFile) |
| 5 | Configuration and theme loader | Root UI shell and dispatcher | resolved palette and background_blend update | trasferisce | internal/ui/appearance.go:173 | theme.DefaultPalette.Update( |

### Periodic auto-refresh

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Root UI shell and dispatcher, Revisions graph, Jujutsu command bridge, Jujutsu CLI (jj) |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Root UI shell and dispatcher | periodic tick every ui.auto_refresh_interval seconds (or --period flag) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Revisions graph | revision list reloaded automatically when the latest jj operation ID changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Root UI shell and dispatcher | Revisions graph | AutoRefreshMsg emitted on auto_refresh_interval timer | attiva | internal/ui/ui.go:502 | tea.Tick(time.Duration(interval)*time.Second |
| 2 | Revisions graph | Jujutsu command bridge | jj op log --limit 1 id check | chiama | internal/ui/revisions/revisions.go:720 | RunCommandImmediate(jj.OpLogId(true)) |
| 3 | Jujutsu command bridge | Jujutsu CLI (jj) | jj op log subprocess snapshotting working copy | chiama | internal/jj/commands.go:504 | "op", "log" |
| 4 | Jujutsu CLI (jj) | Revisions graph | latest operation ID triggering graph reload when changed | trasferisce | internal/ui/revisions/revisions.go:725 | if msg.id != m.previousOpLogId |

### Action catalog code generation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Action catalog generator, Root UI shell and dispatcher, Configuration and theme loader |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Action catalog generator | go generate ./... (task generate) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Root UI shell and dispatcher | catalog_gen.go and builtins_gen.go updated |
| state change | Configuration and theme loader | default/types.lua updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Action catalog generator | go generate ./... or task generate | attiva | Taskfile.yml:12 | go generate ./... |
| 2 | Root UI shell and dispatcher | Action catalog generator | intent Go types and //jjui:bind directive comments | legge | cmd/genactions/main.go:73 | collectBindRules( |
| 3 | Action catalog generator | Root UI shell and dispatcher | generated catalog_gen.go and builtins_gen.go | scrive | cmd/genactions/main.go:107 | internal/ui/actions/catalog_gen.go |
| 4 | Action catalog generator | Configuration and theme loader | generated embedded types.lua definitions | scrive | cmd/genactions/main.go:132 | internal/config/default/types.lua |

### CI verification and release publishing

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, Go CI workflow, Nix flake check workflow, Release workflow, TUI application, Nix packaging and dev shell, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Go CI workflow | push or pull request targeting main |
| evento del repository | Nix flake check workflow | pull request or push to main |
| evento del repository | Release workflow | GitHub release created |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Go CI workflow | pass or fail of formatting, tidy, and unit tests on Linux and macOS |
| state change | GitHub | six platform zip archives attached to the GitHub Release |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | push to main, pull request, or created GitHub release | attiva | .github/workflows/go.yml:3 | push: |
| 2 | Github Actions | Go CI workflow | lint and cross-OS test jobs | attiva | .github/workflows/go.yml:25 | platform: [ubuntu-latest, macos-latest] |
| 3 | Go CI workflow | TUI application | go fmt, go mod tidy, and go test -v ./... | chiama | .github/workflows/go.yml:35 | go test -v ./... |
| 4 | Github Actions | Nix flake check workflow | Nix build and check job | attiva | .github/workflows/nix.yml:13 | nix flake check |
| 5 | Nix flake check workflow | Nix packaging and dev shell | flake package and check evaluation | chiama | nix/jjui.nix:16 | checks = { |
| 6 | Github Actions | Release workflow | release created event | attiva | .github/workflows/release.yml:3 | release: |
| 7 | Release workflow | TUI application | six-target GOOS/GOARCH go build ./cmd/jjui matrix | chiama | .github/workflows/release.yml:37 | go build -ldflags= |
| 8 | Release workflow | GitHub | zipped platform binaries uploaded via action-gh-release | scrive | .github/workflows/release.yml:40 | softprops/action-gh-release |

### PTY end-to-end test execution

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Nix packaging and dev shell, PTY end-to-end test suite, Docker Hub, Zig downloads, GitHub, CLI entry point, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | PTY end-to-end test suite | task test:e2e (or task test inside e2e/) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | PTY end-to-end test suite | pass or fail of the 124 PTY tests (123 scenario tests against isolated jj repositories plus 1 PTY terminal-query harness test) |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Nix packaging and dev shell | task test:e2e command | attiva | Taskfile.yml:22 | task --dir e2e test |
| 2 | Nix packaging and dev shell | PTY end-to-end test suite | docker compose run --rm --build test | attiva | e2e/Taskfile.yml:7 | docker compose run --rm --build |
| 3 | PTY end-to-end test suite | Docker Hub | golang:1.27-trixie base image pull | usa | e2e/Dockerfile:4 | FROM golang:1.27-trixie |
| 4 | PTY end-to-end test suite | Zig downloads | Zig 0.16.0 compiler tarball | usa | e2e/Dockerfile:28 | https://ziglang.org/download/ |
| 5 | PTY end-to-end test suite | GitHub | jj v0.47.1 binary release and pinned Ghostty source checkout | usa | e2e/Dockerfile:42 | https://github.com/jj-vcs/jj/releases/download |
| 6 | PTY end-to-end test suite | CLI entry point | go -C /jjui build -o /tmp/jjui ./cmd/jjui and PTY launch via JJUI_BIN | attiva | e2e/compose.yaml:15 | go -C /jjui build -o /tmp/jjui ./cmd/jjui |
| 7 | PTY end-to-end test suite | Terminal | keystrokes sent and styled screen snapshots asserted over libghostty PTY | usa | e2e/pty.go:62 | pty.StartWithSize(cmd |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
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
| go-module | e2e | e2e/go.mod |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | build | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/idursun/jjui | module | app | tui | yes | . | go | go.mod | go.sum | go, lua, nix, shell | `[{"tool": "go", "version": "1.27.0", "declared_in": "go.mod"}, {"tool": "go", "version": "1.27.0", "declared_in": ".github/workflows/go.yml"}, {"tool": "go", "version": "1.27.0", "declared_in": ".github/workflows/release.yml"}, {"tool": "go", "version": "1.27", "declared_in": "nix/package.nix"}, {"tool": "go", "version": "1.27", "declared_in": "nix/shells.nix"}]` | golang, bubbletea, bubbles, lipgloss, ultraviolet, gopher-lua, lua, chroma, toml, clipboard, fuzzy, go-shellwords, peercred, testify, jujutsu, nix, flake-parts, direnv, taskfile, github.actions, bash | `{"command": "go run ./cmd/jjui", "declared_in": "Taskfile.yml:7", "port": null}` | `{"command": "go install ./cmd/jjui/", "declared_in": "Taskfile.yml:27"}` | `{"command": "go test ./...", "declared_in": "Taskfile.yml:17", "runner": "go test", "source": "project"}` | Bubble Tea terminal UI for the Jujutsu version control system, with Lua scripting and an askpass credential server. |
| github.com/idursun/jjui/e2e | support | test |  | no | e2e | go | e2e/go.mod | e2e/go.sum | go, dockerfile | `[{"tool": "go", "version": "1.27.0", "declared_in": "e2e/go.mod"}, {"tool": "go", "version": "1.27", "declared_in": "e2e/Dockerfile"}, {"tool": "zig", "version": "0.16.0", "declared_in": "e2e/Dockerfile"}, {"tool": "jj", "version": "0.47.1", "declared_in": "e2e/Dockerfile"}]` | golang, cgo, libghostty, pty, zig, jujutsu, git, docker, docker-compose, taskfile |  |  | `{"command": "docker compose run --rm --build test", "declared_in": "e2e/Taskfile.yml:7", "runner": "go test", "source": "project"}` | PTY end-to-end test suite that drives the compiled jjui binary through libghostty inside Docker. |

## 7. Edges between modules

| kind | from | to | declared_in | at | via |
| --- | --- | --- | --- | --- | --- |
| launches | github.com/idursun/jjui/e2e | github.com/idursun/jjui | e2e/compose.yaml:15, e2e/setup.go:64, Taskfile.yml:22 | e2e/setup.go:46 | compiles ./cmd/jjui to /tmp/jjui and spawns it in a PTY via JJUI_BIN |

## 8. External services and projects

| name | type | declared_in | used_by | registry | url |
| --- | --- | --- | --- | --- | --- |
| Jujutsu CLI (jj) | servizio o API | cmd/jjui/main.go:119, internal/ui/context/command_runner.go:38, e2e/Dockerfile:42 | cmd/jjui/main.go::run, internal/ui/context/command_runner.go::MainCommandRunner.RunCommandImmediateWithEnv, internal/ui/context/command_runner.go::MainCommandRunner.RunCommandStreaming, internal/ui/context/command_runner.go::MainCommandRunner.runCommandWithInput, internal/ui/context/command_runner.go::MainCommandRunner.RunInteractiveCommand, internal/ui/exec_process/exec_process.go::ExecLine, e2e/setup.go::newTestRepo |  |  |
| External editor and shell | servizio o API | internal/config/config.go:288, internal/ui/exec_process/exec_process.go:54 | internal/config/config.go::Edit, internal/ui/exec_process/exec_process.go::ExecLine, internal/scripting/lua.go::registerAPI |  |  |
| System clipboard | dispositivo | go.mod:11, internal/ui/annotation/model.go:101, internal/scripting/lua.go:317 | internal/ui/annotation/model.go::New, internal/scripting/lua.go::registerAPI |  |  |
| Git and SSH remotes | servizio o API | internal/jj/commands.go:372, internal/jj/commands.go:380, internal/askpass/server.go:268 | internal/ui/revset/bookmarks.go::bookmarksView, internal/askpass/server.go::Server.NewSubprocess |  |  |
|  | servizio o API | .github/workflows/go.yml, .github/workflows/nix.yml, .github/workflows/release.yml |  | github.actions |  |
|  | servizio o API | .github/workflows/release.yml:40, e2e/Dockerfile:42, e2e/Dockerfile:51, flake.nix:5, default.nix:8 | e2e/Dockerfile, flake.nix, default.nix, shell.nix | github | https://github.com |
|  | altro | e2e/Dockerfile:4, Taskfile.yml:73 | e2e/Dockerfile, Taskfile.yml | docker-hub |  |
| Zig downloads | servizio o API | e2e/Dockerfile:28 | e2e/Dockerfile |  | https://ziglang.org |

## 9. Entry points

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| github.com/idursun/jjui | cmd/jjui/main.go::main | cmd/jjui/main.go:61 | go run ./cmd/jjui, installed jjui binary, or askpass subprocess re-invocation when JJUI_ASKPASS_ADDR is set |
| github.com/idursun/jjui | cmd/genactions/main.go::main | cmd/genactions/main.go:55 | go generate ./... (internal/ui/actions/generate.go:3) or task generate |
| github.com/idursun/jjui/e2e | e2e/main.go::main | e2e/main.go:90 | standalone libghostty VT encoding demo |
| github.com/idursun/jjui | test/testdata/generate.sh | test/testdata/generate.sh:1 | developer script regenerating jj log --color=debug testdata fixtures |

### command

| module | what | symbol | at |
| --- | --- | --- | --- |
| github.com/idursun/jjui | jjui [flags] [location] interactive TUI | cmd/jjui/main.go::run | cmd/jjui/main.go:65 |
| github.com/idursun/jjui | jjui --config (create/open config.toml in $EDITOR/$VISUAL) | internal/config/config.go::Edit | cmd/jjui/main.go:101 |
| github.com/idursun/jjui | jjui --install-lua-types (write types.lua and .luarc.json) | internal/config/loader.go::SetupLuaTypes | cmd/jjui/main.go:88 |
| github.com/idursun/jjui | jjui --version | cmd/jjui/main.go::run | cmd/jjui/main.go:78 |
| github.com/idursun/jjui | jjui --help | cmd/jjui/main.go::run | cmd/jjui/main.go:75 |
| github.com/idursun/jjui | jjui askpass helper subprocess (GIT_ASKPASS / SSH_ASKPASS) | internal/askpass/server.go::Server.IsSubprocess | cmd/jjui/main.go:69 |

### screen

| name | module | symbol | at | created_by |
| --- | --- | --- | --- | --- |
| Root UI shell | github.com/idursun/jjui | internal/ui/ui.go::Model | internal/ui/ui.go:48 | internal/ui/ui.go:829 |
| Revisions graph | github.com/idursun/jjui | internal/ui/revisions/revisions.go::Model | internal/ui/revisions/revisions.go:57 | internal/ui/ui.go:830 |
| Revset and bookmarks bar | github.com/idursun/jjui | internal/ui/revset/revset.go::Model | internal/ui/revset/revset.go:51 | internal/ui/ui.go:833 |
| Preview pane | github.com/idursun/jjui | internal/ui/preview/preview.go::Model | internal/ui/preview/preview.go:24 | internal/ui/split.go:47 |
| Diff view | github.com/idursun/jjui | internal/ui/diff/diff.go::Model | internal/ui/diff/diff.go:403 | internal/ui/ui.go:638 |
| Code review annotations | github.com/idursun/jjui | internal/ui/annotation/model.go::Model | internal/ui/annotation/model.go:50 | internal/ui/ui.go:646 |
| File annotation view | github.com/idursun/jjui | internal/ui/file_view/file_view.go::Model | internal/ui/file_view/file_view.go:87 | internal/ui/ui.go:630 |
| Operation log | github.com/idursun/jjui | internal/ui/oplog/operation_log.go::Model | internal/ui/oplog/operation_log.go:42 | internal/ui/ui.go:591 |

### dialog

| name | module | symbol | at |
| --- | --- | --- | --- |
| Exec prompt | github.com/idursun/jjui | internal/ui/exec_prompt/exec_prompt.go::Model | internal/ui/exec_prompt/exec_prompt.go:34 |
| Quick search | github.com/idursun/jjui | internal/ui/quick_search/quick_search.go::Model | internal/ui/quick_search/quick_search.go:31 |
| Undo confirmation | github.com/idursun/jjui | internal/ui/undo/undo.go::Model | internal/ui/undo/undo.go:70 |
| Redo confirmation | github.com/idursun/jjui | internal/ui/redo/redo.go::Model | internal/ui/redo/redo.go:70 |
| Help overlay | github.com/idursun/jjui | internal/ui/help/help.go::Model | internal/ui/help/help.go:343 |
| Choose dialog | github.com/idursun/jjui | internal/ui/choose/choose.go::Model | internal/ui/choose/choose.go:54 |
| Input dialog | github.com/idursun/jjui | internal/ui/input/input.go::Model | internal/ui/input/input.go:36 |
| Target picker | github.com/idursun/jjui | internal/ui/operations/target_picker/target_picker.go::Model | internal/ui/operations/target_picker/target_picker.go:90 |
| Command history | github.com/idursun/jjui | internal/ui/flash/command_history.go::CommandHistoryModel | internal/ui/flash/command_history.go:36 |
| Askpass password prompt | github.com/idursun/jjui | internal/ui/password/password.go::Model | internal/ui/password/password.go:23 |
| Status bar | github.com/idursun/jjui | internal/ui/status/status.go::Model | internal/ui/status/status.go:399 |
| Flash notifications | github.com/idursun/jjui | internal/ui/flash/flash.go::Model | internal/ui/flash/flash.go:236 |

### operation

| name | module | symbol | at |
| --- | --- | --- | --- |
| Abandon | github.com/idursun/jjui | internal/ui/operations/abandon/abandon.go::NewOperation | internal/ui/operations/abandon/abandon.go:174 |
| Absorb | github.com/idursun/jjui | internal/ui/operations/absorb/absorb.go::NewOperation | internal/ui/operations/absorb/absorb.go:161 |
| Ace jump | github.com/idursun/jjui | internal/ui/operations/ace_jump/operation.go::NewOperation | internal/ui/operations/ace_jump/operation.go:49 |
| Set bookmark | github.com/idursun/jjui | internal/ui/operations/bookmark/set_bookmark.go::NewSetBookmarkOperation | internal/ui/operations/bookmark/set_bookmark.go:250 |
| Move bookmark | github.com/idursun/jjui | internal/ui/operations/bookmark/move_bookmark.go::NewMoveBookmarkOperation | internal/ui/operations/bookmark/move_bookmark.go:52 |
| Rename bookmark | github.com/idursun/jjui | internal/ui/operations/bookmark/rename_bookmark.go::NewRenameBookmarkOperation | internal/ui/operations/bookmark/rename_bookmark.go:36 |
| Inline describe | github.com/idursun/jjui | internal/ui/operations/describe/describe.go::NewOperation | internal/ui/operations/describe/describe.go:246 |
| Revision details | github.com/idursun/jjui | internal/ui/operations/details/details.go::NewOperation | internal/ui/operations/details/details.go:619 |
| Diff range | github.com/idursun/jjui | internal/ui/operations/diff_range/diff_range_operation.go::New | internal/ui/operations/diff_range/diff_range_operation.go:180 |
| Duplicate | github.com/idursun/jjui | internal/ui/operations/duplicate/duplicate_operation.go::NewOperation | internal/ui/operations/duplicate/duplicate_operation.go:188 |
| Evolution log | github.com/idursun/jjui | internal/ui/operations/evolog/evolog_operation.go::NewOperation | internal/ui/operations/evolog/evolog_operation.go:264 |
| New between | github.com/idursun/jjui | internal/ui/operations/new_between/new_between_operation.go::New | internal/ui/operations/new_between/new_between_operation.go:116 |
| Rebase | github.com/idursun/jjui | internal/ui/operations/rebase/rebase_operation.go::NewOperation | internal/ui/operations/rebase/rebase_operation.go:288 |
| Revert | github.com/idursun/jjui | internal/ui/operations/revert/revert_operation.go::NewOperation | internal/ui/operations/revert/revert_operation.go:204 |
| Set parents | github.com/idursun/jjui | internal/ui/operations/set_parents/set_parents_operation.go::NewModel | internal/ui/operations/set_parents/set_parents_operation.go:137 |
| Squash | github.com/idursun/jjui | internal/ui/operations/squash/squash_operation.go::NewOperation | internal/ui/operations/squash/squash_operation.go:154 |
| Set tag | github.com/idursun/jjui | internal/ui/operations/tag/set_tag.go::NewSetTagOperation | internal/ui/operations/tag/set_tag.go:29 |
| Add workspace | github.com/idursun/jjui | internal/ui/operations/workspace/add_workspace.go::NewAddWorkspaceOperation | internal/ui/operations/workspace/add_workspace.go:29 |
| Remove workspace | github.com/idursun/jjui | internal/ui/operations/workspace/remove_workspace.go::NewRemoveWorkspaceOperation | internal/ui/operations/workspace/remove_workspace.go:29 |
| Rename workspace | github.com/idursun/jjui | internal/ui/operations/workspace/rename_workspace.go::NewRenameWorkspaceOperation | internal/ui/operations/workspace/rename_workspace.go:36 |

### socket

| module | what | symbol | at | started_at |
| --- | --- | --- | --- | --- |
| github.com/idursun/jjui | Askpass Unix domain socket server ($TMPDIR/jjui-askpass-<pid>-<rand>.sock) | internal/askpass/server.go::Server.Serve | internal/askpass/server.go:166 | cmd/jjui/main.go:246 |

### signal

| module | what | symbol | at |
| --- | --- | --- | --- |
| github.com/idursun/jjui | SIGUSR1 live theme reload on Unix | cmd/jjui/signals_unix.go::watchThemeReloadSignals | cmd/jjui/signals_unix.go:17 |

### scheduled

| module | what | symbol | at | every |
| --- | --- | --- | --- | --- |
| github.com/idursun/jjui | 8ms frame render throttle tick | internal/ui/ui.go::wrapper.Update | internal/ui/ui.go:798 | 8 milliseconds |
| github.com/idursun/jjui | OSC 11 terminal background/color-scheme poll (stops when mode 2031 is confirmed) | internal/ui/appearance.go::scheduleColorSchemePoll | internal/ui/appearance.go:89 | 1 second |
| github.com/idursun/jjui | Optional periodic jj op log auto-refresh | internal/ui/ui.go::Model.scheduleAutoRefresh | internal/ui/ui.go:502 | ui.auto_refresh_interval seconds (disabled by default: 0) |

### event

| module | what | symbol | at | runs_in |
| --- | --- | --- | --- | --- |
| github.com/idursun/jjui | Bubble Tea key, mouse, focus, resize, mode report, and color-scheme events | internal/ui/ui.go::Model.Update | internal/ui/ui.go:155 |  |
| github.com/idursun/jjui | Terminal light/dark and OSC palette appearance events | internal/ui/appearance.go::Model.handleAppearanceMsg | internal/ui/appearance.go:24 |  |
|  | Go lint and test workflow on push/pull_request to main |  | .github/workflows/go.yml:2 | Github Actions |
|  | Nix flake check workflow on pull_request/push to main |  | .github/workflows/nix.yml:2 | Github Actions |
|  | Cross-platform binary release workflow on release created |  | .github/workflows/release.yml:2 | Github Actions |

### generator

| module | what | symbol | at |
| --- | --- | --- | --- |
| github.com/idursun/jjui | go:generate action catalog, metadata, and LuaLS types generator | cmd/genactions/main.go::main | internal/ui/actions/generate.go:3 |

### test

| module | symbol | at | runner | build_tag | note |
| --- | --- | --- | --- | --- | --- |
| github.com/idursun/jjui | cmd/jjui/main_test.go::TestIsSecretPromptFailsSafe | cmd/jjui/main_test.go:8 | go test |  |  |
| github.com/idursun/jjui | internal/ui/revisions/revisions_test.go::TestModel_highlightChanges | internal/ui/revisions/revisions_test.go:21 | go test |  |  |
| github.com/idursun/jjui/e2e | e2e/pty_test.go::Test_PTY_AnswersTerminalQueries | e2e/pty_test.go:13 | go test | e2e |  |
| github.com/idursun/jjui/e2e | e2e/scenario_preview_objects_test.go::Test_PreviewObjects_FollowsFocusedBookmark | e2e/scenario_preview_objects_test.go:9 | go test |  | untagged e2e scenario file |
| github.com/idursun/jjui/e2e | e2e/scenario_text_objects_test.go::Test_TextObjects_DeletesFocusedBookmark | e2e/scenario_text_objects_test.go:52 | go test |  | untagged e2e scenario file |
| github.com/idursun/jjui/e2e | e2e/scenario_workspace_objects_test.go::Test_WorkspaceObjects_ForgetsFocusedWorkspace | e2e/scenario_workspace_objects_test.go:25 | go test |  | untagged e2e scenario file |

## 10. Routes and their callers

None.

## 11. Calls to external services

| to | what | caller | used_by |
| --- | --- | --- | --- |
| Jujutsu CLI (jj) | jj root --color=always to resolve repository root at startup | cmd/jjui/main.go:119 |  |
| Jujutsu CLI (jj) | immediate jj commands (config list, diff, show, file annotate, file list, op log, bookmark/tag/remote queries, revset validation) | internal/ui/context/command_runner.go:38 |  |
| Jujutsu CLI (jj) | streaming jj log --color debug for incremental revision graph loading | internal/ui/context/command_runner.go:58 | internal/ui/graph/graph_streamer.go:36 |
| Jujutsu CLI (jj) | background jj mutations and git fetch/push with GIT_ASKPASS and SSH_ASKPASS env injection | internal/ui/context/command_runner.go:88 |  |
| Jujutsu CLI (jj) | interactive TTY jj commands via tea.ExecProcess (commit, describe --editor, diffedit, split, interactive squash/restore) | internal/ui/context/command_runner.go:146 |  |
| Jujutsu CLI (jj) | user-entered jj command line from exec prompt with template placeholders | internal/ui/exec_process/exec_process.go:50 |  |
| External editor and shell | $SHELL -c <line> (fallback sh) with jjui context env vars | internal/ui/exec_process/exec_process.go:59 | internal/ui/ui.go:275, internal/scripting/lua.go:332 |
| External editor and shell | $EDITOR / $VISUAL (or nano/vim/vi/notepad.exe fallback) on config.toml via jjui --config | internal/config/config.go:333 |  |
| System clipboard | copies formatted line-level code review comments to OS clipboard via atotto/clipboard | internal/ui/annotation/model.go:279 |  |
| System clipboard | copies arbitrary text to OS clipboard from Lua copy_to_clipboard() | internal/scripting/lua.go:317 |  |
| docker-hub | pulls golang:1.27-trixie base image for e2e container | e2e/Dockerfile:4 |  |
| docker-hub | runs nixos/nix:latest container to update nix/vendor-hash | Taskfile.yml:73 |  |
| Zig downloads | downloads Zig 0.16.0 Linux tarball to build libghostty-vt | e2e/Dockerfile:28 |  |
| github | downloads pinned jj v0.47.1 musl release archive | e2e/Dockerfile:42 |  |
| github | fetches pinned Ghostty source commit to compile libghostty-vt | e2e/Dockerfile:51 |  |
| github | fetches nixpkgs and flake-parts flake inputs | flake.nix:5 |  |
| github | fetches NixOS/flake-compat tarball | default.nix:8 |  |
| github | uploads zipped release binaries via softprops/action-gh-release | .github/workflows/release.yml:40 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | through |
| --- | --- | --- | --- | --- | --- | --- |
| files/config.toml | user TOML configuration at $JJUI_CONFIG_DIR/config.toml or <UserConfigDir>/jjui/config.toml | internal/config/loader.go:35, internal/config/loader.go:207 | filesystem | internal/config/config.go::Edit | internal/config/loader.go::LoadConfigFile |  |
| files/repo-config.toml | repository-local TOML configuration at <repoRoot>/.jjui/config.toml (skipped when JJUI_CONFIG_DIR is set) | internal/config/loader.go:220 | filesystem |  | internal/config/loader.go::LoadRepoConfigFile |  |
| files/bindings-profile | optional custom bindings profile TOML file referenced by bindings_profile | internal/config/loader.go:158 | filesystem |  | internal/config/loader.go::Config.Load |  |
| files/config.lua | user Lua setup script (<configDir>/config.lua) and require-able Lua modules in <configDir> | internal/config/loader.go:191, internal/scripting/config.go:311 | filesystem |  | internal/config/loader.go::LoadLuaConfigFile, internal/scripting/config.go::RunSetup |  |
| files/repo-config.lua | repository-local Lua setup script at <repoRoot>/.jjui/config.lua (skipped when JJUI_CONFIG_DIR is set) | internal/config/loader.go:229 | filesystem |  | internal/config/loader.go::LoadRepoLuaConfigFile |  |
| files/themes | user theme TOML files under <configDir>/themes/<name>.toml | internal/config/loader.go:324 | filesystem |  | internal/config/loader.go::LoadTheme |  |
| files/lua-types | LuaLS type definition file (<configDir>/types.lua) and workspace config (<configDir>/.luarc.json) | internal/config/loader.go:341 | filesystem | internal/config/loader.go::SetupLuaTypes, internal/config/loader.go::ensureLuaRC |  |  |
| files/history | per-mode prompt history files (search, exec_jj, exec_sh) under <UserCacheDir>/jjui/history/ | internal/config/history.go:125 | filesystem | internal/config/history.go::History.flush | internal/config/history.go::History.Entries | `{"writes": ["cmd/jjui/main.go::run", "internal/ui/exec_prompt/exec_prompt.go::Model.apply", "internal/ui/quick_search/quick_search.go::Model.HandleIntent"], "reads": ["internal/ui/exec_prompt/exec_prompt.go::New", "internal/ui/quick_search/quick_search.go::New"]}` |
| files/debug.log | Bubble Tea debug log written in working directory when JJUI_DEBUG is non-empty | cmd/jjui/main.go:131 | filesystem | cmd/jjui/main.go::run |  |  |
| unix-socket/jjui-askpass | Unix domain socket in $TMPDIR/jjui-askpass-<pid>-<rand>.sock carrying askpass prompts and responses | internal/askpass/server.go:36, internal/askpass/server.go:109 | filesystem | internal/askpass/server.go::dialServer, internal/askpass/server.go::Server.handle | internal/askpass/server.go::dialServer, internal/askpass/server.go::Server.handle |  |
| clipboard/os-clipboard | Host OS clipboard written via github.com/atotto/clipboard | internal/ui/annotation/model.go:101, internal/scripting/lua.go:317 | dispositivo | internal/ui/annotation/model.go::Model.HandleIntent, internal/scripting/lua.go::registerAPI |  |  |
| jj-repo/working-copy | Local Jujutsu repository read and mutated exclusively via jj CLI subprocesses | cmd/jjui/main.go:119, internal/ui/context/command_runner.go:38 | filesystem | internal/ui/context/command_runner.go::MainCommandRunner.runCommandWithInput, internal/ui/context/command_runner.go::MainCommandRunner.RunInteractiveCommand | cmd/jjui/main.go::run, internal/ui/context/command_runner.go::MainCommandRunner.RunCommandImmediateWithEnv, internal/ui/context/command_runner.go::MainCommandRunner.RunCommandStreaming |  |

## 13. Configuration

| kind | declared_in | key | value | reads |
| --- | --- | --- | --- | --- |
| environment variable set by jjui for subprocesses | cmd/jjui/main.go:67 | JJUI | 1 |  |
|  | cmd/jjui/main.go:131 | JJUI_DEBUG |  | cmd/jjui/main.go:131 |
|  | internal/config/loader.go:25 | JJUI_CONFIG_DIR |  | internal/config/loader.go:25, cmd/jjui/main.go:158, cmd/jjui/main.go:194 |
| shellHook hint variable in nix/shells.nix (mismatched spelling vs JJUI_CONFIG_DIR in loader.go) | nix/shells.nix:19 | JJUI_CONF_DIR |  | nix/shells.nix:19 |
|  | internal/config/loader.go:46 | XDG_CONFIG_HOME |  | internal/config/loader.go:46 |
|  | internal/config/loader.go:45 | HOME |  | internal/config/loader.go:45 |
|  | internal/config/config.go:288 | EDITOR |  | internal/config/config.go:288 |
|  | internal/config/config.go:290 | VISUAL |  | internal/config/config.go:290 |
|  | internal/ui/exec_process/exec_process.go:54 | SHELL |  | internal/ui/exec_process/exec_process.go:54 |
|  | internal/askpass/server.go:58, internal/askpass/server.go:272 | JJUI_ASKPASS_ADDR |  | internal/askpass/server.go:58 |
|  | internal/askpass/server.go:59, internal/askpass/server.go:273 | JJUI_ASKPASS_KEY |  | internal/askpass/server.go:59 |
| legacy compatibility askpass env var | internal/askpass/server.go:63 | JJUI_SSH_ASKPASS_ADDR |  | internal/askpass/server.go:63 |
| legacy compatibility askpass env var | internal/askpass/server.go:64 | JJUI_SSH_ASKPASS_KEY |  | internal/askpass/server.go:64 |
| injected into jj subprocesses by askpass server | internal/askpass/server.go:268 | GIT_ASKPASS |  |  |
| injected into jj subprocesses by askpass server | internal/askpass/server.go:269 | GIT_TERMINAL_PROMPT | 0 |  |
| injected into jj subprocesses by askpass server | internal/askpass/server.go:270 | SSH_ASKPASS |  |  |
| injected into jj subprocesses by askpass server | internal/askpass/server.go:271 | SSH_ASKPASS_REQUIRE | force |  |
| injected into diff/preview jj subprocesses | internal/ui/context/main_context.go:98, internal/ui/preview/preview.go:250, internal/ui/diff/diff.go:448 | DFT_WIDTH |  |  |
| injected into diff/preview jj subprocesses | internal/ui/context/main_context.go:99, internal/ui/preview/preview.go:251, internal/ui/diff/diff.go:449 | COLUMNS |  |  |
| injected into diff/preview jj subprocesses | internal/ui/context/main_context.go:100, internal/ui/preview/preview.go:252, internal/ui/diff/diff.go:450 | LINES |  |  |
|  | e2e/setup.go:64, e2e/compose.yaml:15 | JJUI_BIN |  | e2e/setup.go:64 |
|  | e2e/compose.yaml:7 | JJUI_PATH |  | e2e/compose.yaml:7 |
|  | e2e/compose.yaml:11, e2e/Taskfile.yml:7 | E2E_TEST |  | e2e/compose.yaml:15 |
|  | e2e/compose.yaml:15 | E2E_PARALLEL |  | e2e/compose.yaml:15 |
|  | e2e/compose.yaml:15 | E2E_SHUFFLE |  | e2e/compose.yaml:15 |
|  | e2e/Dockerfile:10, nix/shells.nix:16 | CGO_ENABLED |  |  |
|  | e2e/Dockerfile:11 | PKG_CONFIG_PATH |  |  |
|  | e2e/Dockerfile:59 | GOCACHE |  |  |
| Docker build ARG | e2e/Dockerfile:6 | GHOSTTY_COMMIT |  | e2e/Dockerfile:52, e2e/Dockerfile:59 |
| Docker build ARG | e2e/Dockerfile:7 | ZIG_VERSION |  | e2e/Dockerfile:28, e2e/Dockerfile:59 |
| Docker build ARG | e2e/Dockerfile:8 | JJ_VERSION |  | e2e/Dockerfile:42 |
|  | Taskfile.yml:70 | NIX_CONFIG |  |  |
|  | .github/workflows/release.yml:33 | VERSION |  | .github/workflows/release.yml:37 |
|  | .github/workflows/release.yml:34 | GOOS |  |  |
|  | .github/workflows/release.yml:35 | GOARCH |  |  |
|  | .github/workflows/release.yml:44 | GITHUB_TOKEN |  |  |
| compile-time go:embed defaults | internal/config/config.go:14 | embedded default/*.toml and default/types.lua |  | internal/config/loader.go:78, internal/config/loader.go:90, internal/config/loader.go:317, internal/config/loader.go:346 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | runner | scope | needs | in_daodan | surface | shell | note | targets | env | before | whole_system | interactive | port | from_docs | configured_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | github.com/idursun/jjui |  |  | . | go, test, -v, ./... | ci | dichiarato | .github/workflows/go.yml:35 | go test -v ./... | Runs the Go unit test suite across the root module on Linux and macOS in CI. | go test | unit | `{"tools": [{"name": "go", "at": ".github/workflows/go.yml:33"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/idursun/jjui |  |  | . | task, test | project | dichiarato | Taskfile.yml:14 | test: | Taskfile wrapper that runs the Go unit tests for the root module. | go test | unit | `{"tools": [{"name": "task", "at": "Taskfile.yml:1"}, {"name": "go", "at": "go.mod:3"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/idursun/jjui |  | Taskfile.yml | . | go, test, ./... | project | dichiarato | Taskfile.yml:17 | go test ./... | Runs the 905 Go unit tests across the root module. | go test | unit | `{"tools": [{"name": "go", "at": "go.mod:3"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/idursun/jjui |  |  | . | nix, flake, check | ci | dichiarato | .github/workflows/nix.yml:13 | nix flake check | Builds the Nix package and runs its Go unit test check phase (doCheck = true). | nix | unit | `{"tools": [{"name": "nix", "at": ".github/workflows/nix.yml:12"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/idursun/jjui | TUI application |  | . | task, test:e2e | project | dichiarato | Taskfile.yml:19 | test:e2e: | Root Taskfile wrapper forwarding to the Dockerized PTY end-to-end test suite in e2e/. | go test | ui | `{"tools": [{"name": "task", "at": "Taskfile.yml:1"}, {"name": "docker", "at": "e2e/Taskfile.yml:7"}]}` | not measured | tui |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/idursun/jjui | TUI application | Taskfile.yml | . | task, --dir, e2e, test, --, {{.CLI_ARGS}} | project | dichiarato | Taskfile.yml:22 | task --dir e2e test | Forwards optional test filter arguments to e2e/Taskfile.yml. | go test | ui | `{"tools": [{"name": "task", "at": "Taskfile.yml:1"}]}` | not measured | tui | yes |  |  |  |  |  |  |  |  |  |
| tests | github.com/idursun/jjui/e2e | TUI application | e2e/Taskfile.yml | e2e | docker, compose, run, --rm, --build, test | project | dichiarato | e2e/Taskfile.yml:7 | docker compose run --rm --build | Builds the e2e container image and executes the libghostty PTY scenario suite against jjui. | go test | ui | `{"tools": [{"name": "docker", "at": "e2e/Taskfile.yml:7"}], "files": [{"name": "e2e/compose.yaml", "at": "e2e/compose.yaml:1"}, {"name": "e2e/Dockerfile", "at": "e2e/Dockerfile:1"}], "env": [{"name": "JJUI_PATH", "at": "e2e/compose.yaml:7"}, {"name": "E2E_TEST", "at": "e2e/compose.yaml:11"}, {"name": "E2E_PARALLEL", "at": "e2e/compose.yaml:15"}, {"name": "E2E_SHUFFLE", "at": "e2e/compose.yaml:15"}]}` | not measured | tui |  | Accepts optional -e E2E_TEST=<regex> via Taskfile CLI_ARGS. | github.com/idursun/jjui |  |  |  |  |  |  |  |
| tests | github.com/idursun/jjui/e2e | TUI application | e2e/compose.yaml | e2e | go, test, -tags=e2e, -count=1, -parallel=${E2E_PARALLEL:-4}, -shuffle=${E2E_SHUFFLE:-on}, -run, $E2E_TEST, -v, ./... | project | dichiarato | e2e/compose.yaml:15 | JJUI_BIN=/tmp/jjui go test -tags=e2e | Compiles ./cmd/jjui inside the e2e container and runs all 124 PTY tests (123 scenario tests and 1 PTY harness test) with -tags=e2e. | go test | ui | `{"tools": [{"name": "go", "at": "e2e/Dockerfile:4"}, {"name": "jj", "at": "e2e/Dockerfile:8"}, {"name": "zig", "at": "e2e/Dockerfile:7"}], "env": [{"name": "JJUI_BIN", "at": "e2e/setup.go:64"}, {"name": "CGO_ENABLED", "at": "e2e/Dockerfile:10"}, {"name": "PKG_CONFIG_PATH", "at": "e2e/Dockerfile:11"}, {"name": "E2E_TEST", "at": "e2e/compose.yaml:11"}, {"name": "E2E_PARALLEL", "at": "e2e/compose.yaml:15"}, {"name": "E2E_SHUFFLE", "at": "e2e/compose.yaml:15"}]}` | not measured | tui |  |  | github.com/idursun/jjui | `{"JJUI_BIN": "/tmp/jjui"}` | `[{"root": "e2e", "argv": ["go", "-C", "/jjui", "build", "-o", "/tmp/jjui", "./cmd/jjui"], "declared_in": "e2e/compose.yaml:15"}]` |  |  |  |  |  |
| tests | github.com/idursun/jjui/e2e | TUI application |  | e2e | go, test, ./... | project | dichiarato | e2e/Dockerfile:66 | CMD ["go", "test", "./..."] | Default container CMD in e2e/Dockerfile (overridden by e2e/compose.yaml). | go test | ui | `{"tools": [{"name": "go", "at": "e2e/Dockerfile:4"}, {"name": "jj", "at": "e2e/Dockerfile:8"}], "env": [{"name": "JJUI_BIN", "at": "e2e/setup.go:64"}, {"name": "CGO_ENABLED", "at": "e2e/Dockerfile:10"}, {"name": "PKG_CONFIG_PATH", "at": "e2e/Dockerfile:11"}]}` | not measured | tui |  | Omits -tags=e2e and JJUI_BIN; only the three untagged scenario files (scenario_preview_objects_test.go, scenario_text_objects_test.go, scenario_workspace_objects_test.go) compile under plain go test ./... and require JJUI_BIN. | github.com/idursun/jjui |  |  |  |  |  |  |  |
| tests |  |  |  | . | task, check | project | dichiarato | Taskfile.yml:36 | check: | Runs formatting, go mod tidy verification, Go unit tests, and the Dockerized PTY E2E suite. | go test | integration | `{"tools": [{"name": "task", "at": "Taskfile.yml:1"}, {"name": "go", "at": "go.mod:3"}, {"name": "docker", "at": "e2e/Taskfile.yml:7"}]}` | not measured |  |  |  |  |  |  | yes |  |  |  |  |
| starts | github.com/idursun/jjui | TUI application | Taskfile.yml | . | go, run, ./cmd/jjui | project | dichiarato | Taskfile.yml:7 | go run ./cmd/jjui | Starts the jjui interactive Bubble Tea TUI against the current or specified Jujutsu repository. |  |  | `{"tools": [{"name": "go", "at": "go.mod:3"}, {"name": "jj", "at": "cmd/jjui/main.go:119"}]}` | not measured | tui |  |  |  |  |  |  | yes |  |  |  |
| starts |  | TUI application |  | . | task, run | project | dichiarato | Taskfile.yml:4 | run: | Taskfile entry that starts the complete jjui TUI application locally. |  |  | `{"tools": [{"name": "task", "at": "Taskfile.yml:1"}, {"name": "go", "at": "go.mod:3"}, {"name": "jj", "at": "cmd/jjui/main.go:119"}]}` | not measured | tui |  |  |  |  |  | yes | yes |  |  |  |
| starts | github.com/idursun/jjui | TUI application |  | . | nix, run, github:idursun/jjui | project | dichiarato | README.md:143 | nix run github:idursun/jjui | Builds and launches jjui via its Nix flake default package. |  |  | `{"tools": [{"name": "nix", "at": "flake.nix:1"}, {"name": "jj", "at": "cmd/jjui/main.go:119"}]}` | not measured | tui |  |  |  |  |  |  | yes |  | yes | flake.nix:9 |
| builds | github.com/idursun/jjui |  | Taskfile.yml | . | go, install, ./cmd/jjui/ | project | dichiarato | Taskfile.yml:27 | go install ./cmd/jjui/ | Compiles and installs the jjui binary into GOPATH/bin. |  |  | `{"tools": [{"name": "go", "at": "go.mod:3"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/idursun/jjui |  |  | . | go, build, ./cmd/jjui | project | dichiarato | README.md:192 | go build ./cmd/jjui | Compiles the jjui binary from source in the repository root. |  |  | `{"tools": [{"name": "go", "at": "go.mod:3"}]}` | not measured |  |  |  |  |  |  |  |  |  | yes |  |
| builds | github.com/idursun/jjui |  | e2e/compose.yaml | . | go, -C, /jjui, build, -o, /tmp/jjui, ./cmd/jjui | project | dichiarato | e2e/compose.yaml:15 | go -C /jjui build -o /tmp/jjui ./cmd/jjui | Compiles the jjui binary inside the e2e container before running PTY tests. |  |  | `{"tools": [{"name": "go", "at": "e2e/Dockerfile:4"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/idursun/jjui |  |  | . | go, build, -ldflags=-X 'main.Version=$VERSION', -o, release/jjui-$VERSION-${{ matrix.os }}-${{ matrix.arch }}${{matrix.extension}}, ./cmd/jjui | ci | dichiarato | .github/workflows/release.yml:37 | go build -ldflags= | Cross-compiles versioned jjui release binaries for darwin, windows, and linux (amd64/arm64). |  |  | `{"tools": [{"name": "go", "at": ".github/workflows/release.yml:27"}], "env": [{"name": "VERSION", "at": ".github/workflows/release.yml:33"}, {"name": "GOOS", "at": ".github/workflows/release.yml:34"}, {"name": "GOARCH", "at": ".github/workflows/release.yml:35"}]}` | not measured |  | yes |  |  |  |  |  |  |  |  |  |
| builds | github.com/idursun/jjui |  | nix/utils.nix | . | nix, build, .#jjui, --no-link | project | dichiarato | nix/utils.nix:16 | nix build .#jjui --no-link | Builds the jjui Nix package via buildGo127Module. |  |  | `{"tools": [{"name": "nix", "at": "flake.nix:1"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/idursun/jjui/e2e |  |  | e2e | docker, build, . | convention | dichiarato | e2e/Dockerfile:4 | FROM golang:1.27-trixie | Builds the Linux e2e container image containing Go 1.27, Zig 0.16.0, jj 0.47.1, and libghostty-vt. |  |  | `{"tools": [{"name": "docker", "at": "e2e/Dockerfile:4"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/idursun/jjui |  | Taskfile.yml | . | go, generate, ./... | project | dichiarato | Taskfile.yml:12 | go generate ./... | Regenerates internal/ui/actions/catalog_gen.go, internal/ui/actionmeta/builtins_gen.go, and internal/config/default/types.lua. |  |  | `{"tools": [{"name": "go", "at": "go.mod:3"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/idursun/jjui |  | internal/ui/actions/generate.go | internal/ui/actions | go, run, ../../../cmd/genactions | project | dichiarato | internal/ui/actions/generate.go:3 | //go:generate go run ../../../cmd/genactions | Runs the action catalog generator directly from the go:generate directive. |  |  | `{"tools": [{"name": "go", "at": "go.mod:3"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/idursun/jjui |  |  | . | nix, develop, github:idursun/jjui | project | dichiarato | README.md:148 | nix develop github:idursun/jjui | Enters the Nix development shell providing Go 1.27, gotools, and jujutsu. |  |  | `{"tools": [{"name": "nix", "at": "flake.nix:1"}]}` | not measured |  |  |  |  |  |  |  |  |  | yes | nix/shells.nix:5 |
| prepares | github.com/idursun/jjui |  |  | . | ./test/testdata/generate.sh | project | dichiarato | test/testdata/generate.sh:3 | ./test/testdata/generate.sh | Regenerates deterministic jj log --color=debug testdata fixtures for parser and revisions tests. |  |  | `{"tools": [{"name": "bash", "at": "test/testdata/generate.sh:1"}, {"name": "jj", "at": "test/testdata/generate.sh:21"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/idursun/jjui/e2e |  | e2e/Dockerfile | e2e | zig, build, -Demit-lib-vt, --prefix, /opt/libghostty-vt | project | dichiarato | e2e/Dockerfile:55 | zig build -Demit-lib-vt --prefix /opt/libghostty-vt | Compiles the pinned libghostty-vt C library and pkg-config file needed by cgo in e2e. |  |  | `{"tools": [{"name": "zig", "at": "e2e/Dockerfile:7"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/idursun/jjui/e2e |  | e2e/Dockerfile | e2e | go, mod, download | project | dichiarato | e2e/Dockerfile:63 | RUN go mod download | Pre-downloads Go module dependencies for the e2e test container. |  |  | `{"tools": [{"name": "go", "at": "e2e/Dockerfile:4"}], "files": [{"name": "e2e/go.mod", "at": "e2e/Dockerfile:62"}, {"name": "e2e/go.sum", "at": "e2e/Dockerfile:62"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | env | needs | rests_on | note | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | github.com/idursun/jjui | TUI application | . | dlv, debug, ./cmd/jjui, --headless, --listen=:2345, --api-version=2 | proposal | proposto | Starts jjui under a headless Delve debug server with debug.log enabled. | Delve (dlv) is the standard Go debugger and headless mode avoids colliding with Bubble Tea's interactive TTY while JJUI_DEBUG=1 writes traces to debug.log. | tui | `{"JJUI_DEBUG": "1"}` | `{"tools": [{"name": "dlv", "at": "go.mod:3"}, {"name": "jj", "at": "cmd/jjui/main.go:119"}], "env": [{"name": "JJUI_DEBUG", "at": "cmd/jjui/main.go:131"}]}` | cmd/jjui/main.go:61, cmd/jjui/main.go:131, Taskfile.yml:7, go.mod:1 | dlv is not in go.mod and must be installed separately. | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| JJUI_DEBUG | When non-empty, redirects Go and Bubble Tea logs to debug.log in the current directory. | no | github.com/idursun/jjui | starts, debug | cmd/jjui/main.go:131 | no | writing debug logs to debug.log |  |  |
| JJUI_CONFIG_DIR | Overrides the directory containing config.toml, config.lua, themes/, and types.lua, and disables loading repo-local .jjui/ configs. | no | github.com/idursun/jjui | starts, tests | internal/config/loader.go:25, cmd/jjui/main.go:158, cmd/jjui/main.go:194 | no | custom global configuration directory overriding standard paths and repo .jjui/ |  | `[{"where": "script", "at": "e2e/setup.go:110", "how": "literal"}]` |
| JJUI_CONF_DIR | Checked by nix/shells.nix shellHook to print a developer tip; not read by the Go binary. | no | github.com/idursun/jjui | prepares | nix/shells.nix:19 | no | nix devShell startup tip (mismatched name compared to JJUI_CONFIG_DIR) |  |  |
| XDG_CONFIG_HOME | Base directory for jjui/config.toml on Linux (via os.UserConfigDir) and macOS. | no | github.com/idursun/jjui | starts, tests | internal/config/loader.go:46 | no | custom XDG configuration base directory |  | `[{"where": "script", "at": "e2e/setup.go:109", "how": "literal"}]` |
| HOME | User home directory used for ~/.config/jjui on darwin and tilde path formatting. | no | github.com/idursun/jjui | starts, tests | internal/config/loader.go:45 | no | macOS ~/.config/jjui config lookup and home-path abbreviation |  | `[{"where": "script", "at": "e2e/setup.go:107", "how": "literal"}]` |
| EDITOR | Preferred external text editor invoked by jjui --config. | no | github.com/idursun/jjui | starts | internal/config/config.go:288 | no | editing config.toml via jjui --config | internal/config/config.go:295 |  |
| VISUAL | Fallback external text editor used when EDITOR is empty. | no | github.com/idursun/jjui | starts | internal/config/config.go:290 | no | fallback editor for jjui --config when EDITOR is unset | internal/config/config.go:295 |  |
| SHELL | Shell binary run with -c for user shell commands (defaults to sh). | no | github.com/idursun/jjui | starts | internal/ui/exec_process/exec_process.go:54 | no | custom shell commands from exec-shell prompt and Lua exec_shell() | internal/ui/exec_process/exec_process.go:56 |  |
| JJUI_ASKPASS_ADDR | Unix socket path injected into jj subprocesses so re-invoked jjui helpers connect back to the parent UI. | no | github.com/idursun/jjui | starts | internal/askpass/server.go:58 | no | internal askpass helper subprocess mode |  | `[{"where": "script", "at": "internal/askpass/server.go:272", "how": "reference"}]` |
| JJUI_ASKPASS_KEY | Ephemeral random per-subprocess key authenticating an askpass helper connection. | yes | github.com/idursun/jjui | starts | internal/askpass/server.go:59 | no | internal askpass helper authentication |  | `[{"where": "script", "at": "internal/askpass/server.go:273", "how": "reference"}]` |
| JJUI_SSH_ASKPASS_ADDR | Legacy fallback variable name for JJUI_ASKPASS_ADDR. | no | github.com/idursun/jjui | starts | internal/askpass/server.go:63 | no | backward-compatible askpass socket address during upgrades |  |  |
| JJUI_SSH_ASKPASS_KEY | Legacy fallback variable name for JJUI_ASKPASS_KEY. | yes | github.com/idursun/jjui | starts | internal/askpass/server.go:64 | no | backward-compatible askpass key during upgrades |  |  |
| JJUI_BIN | Path to the compiled jjui binary spawned inside a PTY by every e2e scenario test. | no | github.com/idursun/jjui/e2e | tests | e2e/setup.go:64 | yes |  |  | `[{"where": "compose", "at": "e2e/compose.yaml:15", "how": "literal"}]` |
| JJUI_PATH | Host path of the jjui checkout mounted read-only at /jjui (defaults to ..). | no | github.com/idursun/jjui/e2e | tests | e2e/compose.yaml:7 | no | overriding the repository path mounted into the e2e container | e2e/compose.yaml:7 |  |
| E2E_TEST | Regular expression passed to go test -run inside the e2e container. | no | github.com/idursun/jjui/e2e | tests | e2e/compose.yaml:11, e2e/compose.yaml:15 | no | filtering which e2e test functions run | e2e/compose.yaml:11 | `[{"where": "script", "at": "e2e/Taskfile.yml:7", "how": "reference"}]` |
| E2E_PARALLEL | Concurrency passed to go test -parallel in e2e/compose.yaml (defaults to 4). | no | github.com/idursun/jjui/e2e | tests | e2e/compose.yaml:15 | no | e2e test parallelism tuning | e2e/compose.yaml:15 |  |
| E2E_SHUFFLE | Value or seed passed to go test -shuffle in e2e/compose.yaml (defaults to on). | no | github.com/idursun/jjui/e2e | tests | e2e/compose.yaml:15 | no | e2e test ordering or deterministic seed | e2e/compose.yaml:15 |  |
| CGO_ENABLED | Enables cgo so go.mitchellh.com/libghostty links against libghostty-vt in the e2e container. | no | github.com/idursun/jjui/e2e | tests, builds | e2e/Dockerfile:10 | yes |  |  | `[{"where": "dockerfile", "at": "e2e/Dockerfile:10", "how": "literal"}]` |
| PKG_CONFIG_PATH | Points pkg-config to /opt/libghostty-vt/share/pkgconfig when compiling the e2e module. | no | github.com/idursun/jjui/e2e | tests, builds | e2e/Dockerfile:11 | yes |  |  | `[{"where": "dockerfile", "at": "e2e/Dockerfile:11", "how": "literal"}]` |
| VERSION | Release tag version injected into main.Version and output zip filenames. | no | github.com/idursun/jjui | builds, release | .github/workflows/release.yml:37 | no | embedding release version into main.Version via -ldflags | cmd/jjui/main.go:81 | `[{"where": "ci", "at": ".github/workflows/release.yml:33", "how": "reference"}]` |
| GOOS | Target operating system for Go release cross-compilation. | no | github.com/idursun/jjui | builds, release | .github/workflows/release.yml:34 | no | cross-compilation target operating system |  | `[{"where": "ci", "at": ".github/workflows/release.yml:34", "how": "variable"}]` |
| GOARCH | Target CPU architecture for Go release cross-compilation. | no | github.com/idursun/jjui | builds, release | .github/workflows/release.yml:35 | no | cross-compilation target architecture |  | `[{"where": "ci", "at": ".github/workflows/release.yml:35", "how": "variable"}]` |
| GITHUB_TOKEN | GitHub Actions token authorizing softprops/action-gh-release to upload release zip archives. | yes |  | release | .github/workflows/release.yml:44 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:44", "how": "secret"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Root documentation and repository metadata files (README.md, ARCHITECTURE.md, AGENTS.md, CONTRIBUTING.md, SECURITY.md, LICENSE, .editorconfig, .gitignore) | documentation and editor/VCS metadata, not runtime code |
| External Git/SSH remote endpoints and credentials | configured dynamically by the user in their local jj/git configuration outside this repository |
| User-authored config.toml, bindings profiles, config.lua plugins, and theme TOML files | loaded at runtime from $JJUI_CONFIG_DIR, $XDG_CONFIG_HOME/jjui, or <repo>/.jjui/ outside this checkout |
| E2E suite execution in GitHub Actions | no workflow in .github/workflows/ runs the e2e Docker Compose suite; only Taskfile.yml and e2e/Taskfile.yml declare it |

### Of the graph

| what | class |
| --- | --- |
| 373 generated built-in actions across 59 scopes (internal/ui/actions/catalog_gen.go, internal/ui/actionmeta/builtins_gen.go) and 24 inline Lua actions in internal/config/default/config.toml were not individually enumerated in entry_points | not_enumerated |
| 905 Go unit tests across 113 *_test.go files in github.com/idursun/jjui and 124 PTY tests across 39 *_test.go files (123 scenario tests in 38 scenario_*_test.go files plus 1 PTY harness test in e2e/pty_test.go) in github.com/idursun/jjui/e2e were not individually enumerated; representative entries are listed | not_enumerated |
| Bubble Tea key routing resolves key -> scope binding -> action -> generated catalog or Lua script -> intent -> ScopeHandler dynamically via internal/ui/dispatch/resolver.go and internal/ui/ui.go::dispatchScopes | dynamic_dispatch |
| Preview commands (preview.object.*.command in internal/config/default/config.toml) and custom exec_prompt/Lua jj commands construct jj arguments dynamically at runtime with template placeholders | dynamic_dispatch |
| Mouse click, wheel, and drag targets are registered per frame into immediate-mode DisplayContext rather than static widget handlers (internal/ui/render/interaction.go) | framework_callback |
| github.com/idursun/jjui/e2e has no Go module dependency on github.com/idursun/jjui; e2e/compose.yaml compiles ./cmd/jjui externally and passes its path via JJUI_BIN | indirect_call |
| e2e/scenario_preview_objects_test.go, e2e/scenario_text_objects_test.go, and e2e/scenario_workspace_objects_test.go omit //go:build e2e (unlike the other 36 e2e test files) and fail if run without JJUI_BIN | note |
| nix/shells.nix checks JJUI_CONF_DIR whereas internal/config/loader.go reads JJUI_CONFIG_DIR | note |
| Live TUI screens, askpass prompts, and jj subprocess interactions require a terminal/PTY and an installed jj v0.47+ binary | needs_live_service |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | jjui has no application login or user account system | it is a local terminal UI operating on a local Jujutsu repository; Git/SSH credentials are only forwarded on demand via askpass when pushing to or fetching from authenticated remotes | no_login |
| github.com/idursun/jjui | declared lint, dependency-update, and release commands: go fmt ./... and go mod tidy (.github/workflows/go.yml:19-20, Taskfile.yml:50,60), go get -u ./... and task nix:update-vendor-hash (Taskfile.yml:29-34, 65-74; nix/utils.nix:5), and zip/action-gh-release (.github/workflows/release.yml:38-40) | formatting, dependency maintenance, and release packaging are outside the five command kinds | other_kind |
| github.com/idursun/jjui/e2e | hardcoded test credential literals at e2e/scenario_git_askpass_test.go:55 and e2e/scenario_ssh_askpass_test.go:27 | used by the askpass PTY tests to verify password masking and forwarding; values were not read | secret_in_source |
| github.com/idursun/jjui | hardcoded test password literal at internal/askpass/server_test.go:97 | used by the local askpass Unix-socket unit test; value was not read | secret_in_source |
| github.com/idursun/jjui | whether nix/shells.nix:19 intended JJUI_CONFIG_DIR instead of JJUI_CONF_DIR | the Go config loader only reads JJUI_CONFIG_DIR (internal/config/loader.go:25) | not_established |
| github.com/idursun/jjui | runtime verification of TUI startup and jj subprocess interactions | requires an interactive TTY/PTY and an installed jj v0.47+ binary (pinned to v0.47.1 in e2e/Dockerfile:8) | not_established |
