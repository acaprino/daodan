# Lapce (`lapce`)

Written by `python tests/references/case_pages.py` from the references in `examples/lapce/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/lapce/lapce |
| commit | fbd06b35ba353d19e09a211509d902a2eb3ca294 |
| licence | Apache-2.0 (LICENSE and the workspace manifest); lapce-core/src/syntax/mod.rs, lapce-core/src/syntax/highlight.rs and lapce-rpc/src/dap_types.rs carry MPL-2.0 headers (adapted from Helix); icons/codicons/ is vendored Microsoft vscode-codicons under CC-BY-4.0 (icons/codicons/LICENSE); the bundled DejaVu fonts under extra/fonts/DejaVu keep their own Bitstream Vera/DejaVu font licence (extra/fonts/DejaVu/LICENSE) |
| why | Rust Cargo workspace (root crate plus four members) for a native desktop code editor on the Floem toolkit: one GUI app and a separate proxy process (local thread, SSH or WSL remote) joined by a JSON-RPC protocol of 76 request and notification variants, with LSP, DAP and WASI plugins, a plugin registry, self-update and Docker Bake packaging per Linux distribution. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 63 |
| flows | 22 |
| flow steps | 137 |
| modules | 5 |
| entry points | 124 |
| routes joined to callers | 72 |
| external calls | 22 |
| stores | 19 |
| declared commands | 50 |
| proposed commands | 1 |
| environment variables | 26 |
| of which secret | 6 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Lapce | altro |  |  |  | Native code editor written in Rust on the Floem UI toolkit: a desktop GUI app and a proxy that serves files, git, terminals, search and plugins over a JSON-RPC protocol, locally in a thread or remotely over SSH or WSL, with its CI, release and Linux packaging automation. | . | `[{"at": "Cargo.toml:2", "has": "= \"lapce\""}, {"at": "Cargo.toml:26", "has": "members = [\"lapce-app\", \"lapce-proxy\", \"lapce-rpc\", \"lapce-core\"]"}]` |  |  |  |  |  |
| Desktop editor | applicazione |  | Lapce | Desktop computer | The lapce GUI binary: windows, workspace tabs, editors, panels, palette and settings built with Floem, holding the client side of the proxy protocol, the plugin registry browser, the updater and the grammar downloader. | lapce-app, defaults, icons, extra/fonts | `[{"at": "lapce-app/src/bin/lapce.rs:6", "has": "app::launch();"}, {"at": "lapce-app/src/app.rs:3790", "has": "pub fn launch()"}]` |  |  |  |  |  |
| Proxy | servizio o API |  | Lapce | Desktop computer, SSH remote host, WSL distribution | Workspace back end: serves the editor's requests and notifications on files, buffers, git, search, terminals, LSP, DAP and WASI plugins. For a local workspace it runs as a thread of the editor process; for SSH and WSL it is the lapce binary started with --proxy on the remote side, speaking JSON-RPC on stdio. | lapce-proxy | `[{"at": "lapce-proxy/src/lib.rs:46", "has": "pub fn mainloop()"}, {"at": "lapce-app/src/proxy.rs:80", "has": "Dispatcher::new(core_rpc, proxy_rpc)"}]` |  |  |  |  |  |
| RPC protocol | altro |  | Lapce |  | Shared message types and handlers between editor and proxy: 42 ProxyRequest and 34 ProxyNotification variants sent by the editor, 27 CoreNotification variants sent back, serialised as JSON lines with snake_case method names over stdio or in-process channels. | lapce-rpc | `[{"at": "lapce-rpc/src/proxy.rs:69", "has": "pub enum ProxyRequest"}, {"at": "lapce-rpc/src/core.rs:46", "has": "pub enum CoreNotification"}]` |  |  |  |  |  |
| Editor core library | altro |  | Lapce |  | Shared library of language definitions, tree-sitter syntax highlighting, encodings, platform directories and build metadata used by both the editor and the proxy. | lapce-core | `[{"at": "lapce-core/src/directory.rs:16", "has": "ProjectDirs::from(\"dev\", \"lapce\", NAME)"}, {"at": "lapce-core/Cargo.toml:2", "has": "= \"lapce-core\""}]` |  |  |  |  |  |
| Repository automation | altro |  | Lapce |  | Build, check and release automation: GitHub Actions workflows, the Cargo ci profile, the macOS Makefile, Docker Bake targets and Dockerfiles per Linux distribution, the RPM spec, the WiX installer and the devcontainer. | .github, .cargo, .devcontainer, Makefile, docker-bake.hcl, lapce.spec, deny.toml, _typos.toml, extra/linux, extra/windows, extra/macos, extra/entitlements.plist, build.rs | `[{"at": "docker-bake.hcl:42", "has": "target \"binary\""}, {"at": "Makefile:64", "has": "dmg-universal"}]` |  |  |  |  |  |
| CI workflow | altro |  | Repository automation | Github Actions | Push and pull request workflow: rustfmt and typos checks, clippy and a ci-profile build on Ubuntu, macOS and Windows, a portable Windows build, doc tests of the workspace and uploaded build artifacts. | .github/workflows/ci.yml, .cargo/config.toml, _typos.toml | `[{"at": ".github/workflows/ci.yml:74", "has": "cargo test --profile ci --doc --workspace"}, {"at": ".github/workflows/ci.yml:119", "has": "cargo clippy --profile ci"}]` |  |  |  |  |  |
| Release workflow | lavoro a orario |  | Repository automation | Github Actions | Nightly schedule, tag push and manual release workflow building the Windows msi and portable zip, Linux tarballs, deb and rpm packages and static proxy binaries through Docker Bake, the signed and notarized macOS dmg, and publishing them as a GitHub release. | .github/workflows/release.yml | `[{"at": ".github/workflows/release.yml:5", "has": "0 0 * * *"}, {"at": ".github/workflows/release.yml:373", "has": "gh release create $TAG_NAME"}]` |  |  |  |  |  |
| Linux package builds | altro |  | Repository automation | Docker | Docker Bake targets and multi-stage Dockerfiles for Debian, Ubuntu, Fedora and Alpine that cross-compile the editor into tarballs, deb and rpm packages and the proxy into static musl binaries, plus an RPM spec for git-based builds. | docker-bake.hcl, extra/linux, lapce.spec | `[{"at": "docker-bake.hcl:99", "has": "extra/linux/docker/${os_name}/Dockerfile"}, {"at": "lapce.spec:22", "has": "cargo build --profile release-lto --package lapce-app --frozen"}]` |  |  |  |  |  |
| macOS bundle build | altro |  | Repository automation |  | Makefile targets that build x86_64 and aarch64 binaries, join them with lipo, assemble and codesign Lapce.app and package it into a dmg. | Makefile, extra/macos, extra/entitlements.plist | `[{"at": "Makefile:47", "has": "lipo"}, {"at": "Makefile:68", "has": "hdiutil create"}]` |  |  |  |  |  |
| Windows installer build | altro |  | Repository automation |  | WiX source, icon and licence for the Lapce-windows.msi installer, and the root build script that embeds the Windows icon resource. | extra/windows, build.rs | `[{"at": "build.rs:5", "has": "CARGO_CFG_TARGET_OS"}, {"at": ".github/workflows/release.yml:81", "has": "Lapce-windows.msi"}]` |  |  |  |  |  |
| Application launcher | funzionalità |  | Desktop editor |  | Start-up of the editor: command line parsing, logging, login shell environment, single-instance handoff, state and settings load, window creation and the background threads for grammars, updates and the local socket. | lapce-app/src/bin/lapce.rs, lapce-app/src/app.rs::launch, lapce-app/src/app.rs::load_shell_env, lapce-app/src/app/logging.rs | `[{"at": "lapce-app/src/app.rs:3828", "has": "load_shell_env();"}, {"at": "lapce-app/src/app/logging.rs:16", "has": "Rotation::DAILY"}]` |  |  |  |  |  |
| Single-instance handoff | funzionalità |  | Desktop editor |  | Sends the paths of a new launch to an editor already running through the local socket, and in the running editor listens on that socket and turns each message into an OpenPaths notification. | lapce-app/src/app.rs::get_socket, lapce-app/src/app.rs::try_open_in_existing_process, lapce-app/src/app.rs::listen_local_socket | `[{"at": "lapce-app/src/app.rs:4178", "has": "pub fn try_open_in_existing_process("}, {"at": "lapce-app/src/app.rs:4206", "has": "fn listen_local_socket"}]` |  |  |  |  |  |
| Proxy connection | funzionalità |  | Desktop editor |  | Creates the proxy for a workspace: an in-process Dispatcher thread for a local folder, or for SSH and WSL a version check, install script or upload of the proxy binary and a --proxy process on the remote side joined over stdio; it also routes terminal output to the terminal views. | lapce-app/src/proxy.rs, lapce-app/src/proxy, extra/proxy.sh, extra/proxy.ps1 | `[{"at": "lapce-app/src/proxy.rs:48", "has": "pub fn new_proxy("}, {"at": "lapce-app/src/proxy/remote.rs:76", "has": "pub fn start_remote("}]` |  |  |  |  |  |
| Core notification handler | funzionalità |  | Desktop editor |  | Applies each CoreNotification from the proxy to the workspace tab: proxy status, diffs, completions, diagnostics, server status, terminals, debugger state, opened paths, plugin installs and file changes. | lapce-app/src/window_tab.rs::handle_core_notification | `[{"at": "lapce-app/src/window_tab.rs:2125", "has": "fn handle_core_notification"}]` |  |  |  |  |  |
| Settings and keymaps loader | funzionalità |  | Desktop editor |  | Merges the bundled default settings, themes and keymaps with the user's settings.toml, keymaps.toml, theme and plugin files and the workspace .lapce/settings.toml, and reloads them when the config folders change. | lapce-app/src/config.rs, lapce-app/src/config, lapce-app/src/keypress.rs, lapce-app/src/keypress, defaults | `[{"at": "lapce-app/src/config.rs:132", "has": "pub fn load("}, {"at": "lapce-app/src/app.rs:3917", "has": "ConfigWatcher::new(tx)"}]` |  |  |  |  |  |
| Updater | funzionalità |  | Desktop editor |  | Checks the latest stable or nightly GitHub release every hour, and on request downloads the platform asset, replaces the running binary and restarts the editor. | lapce-app/src/update.rs | `[{"at": "lapce-app/src/update.rs:22", "has": "pub fn get_latest_release()"}, {"at": "lapce-app/src/update.rs:28", "has": "api.github.com/repos/lapce/lapce/releases/tags/nightly"}]` |  |  |  |  |  |
| Grammar downloader | funzionalità |  | Desktop editor |  | At start-up finds the tree-sitter grammar release matching the editor version and downloads and extracts the grammar libraries and highlight queries when the local version differs. | lapce-app/src/app/grammars.rs | `[{"at": "lapce-app/src/app/grammars.rs:22", "has": "pub fn find_grammar_release()"}, {"at": "lapce-app/src/app/grammars.rs:24", "has": "api.github.com/repos/lapce/tree-sitter-grammars/releases"}]` |  |  |  |  |  |
| Main window | schermata |  | Desktop editor |  | Editor window with its workspace tabs, title bar, status bar, about and alert dialogs; each workspace tab owns its proxy and dispatches the workbench commands. | lapce-app/src/window.rs, lapce-app/src/window_tab.rs, lapce-app/src/workspace.rs, lapce-app/src/title.rs, lapce-app/src/status.rs, lapce-app/src/about.rs, lapce-app/src/alert.rs | `[{"at": "lapce-app/src/app.rs:3373", "has": "fn window_tab("}, {"at": "lapce-app/src/window_tab.rs:339", "has": "new_proxy("}]` |  |  |  |  |  |
| Code editor | schermata |  | Desktop editor |  | Split editor area with editor tabs, diff editors, completion, hover, code actions, code lens, inline completions, rename, find and the breakpoint gutter. | lapce-app/src/editor.rs, lapce-app/src/editor, lapce-app/src/doc.rs, lapce-app/src/main_split.rs, lapce-app/src/editor_tab.rs, lapce-app/src/completion.rs, lapce-app/src/hover.rs, lapce-app/src/code_action.rs, lapce-app/src/code_lens.rs, lapce-app/src/rename.rs, lapce-app/src/inline_completion.rs, lapce-app/src/find.rs, lapce-app/src/snippet.rs | `[{"at": "lapce-app/src/editor/view.rs:148", "has": "pub fn editor_view("}]` |  |  |  |  |  |
| File explorer | schermata |  | Desktop editor |  | Workspace tree panel listing folders through the proxy, with inline naming for new, renamed and duplicated files and moving entries to the trash. | lapce-app/src/file_explorer | `[{"at": "lapce-app/src/file_explorer/view.rs:63", "has": "pub fn file_explorer_panel("}]` |  |  |  |  |  |
| Command palette | schermata |  | Desktop editor |  | Palette for files, lines, commands, workspaces, symbols, SSH and WSL hosts, run and debug configurations, themes, languages and terminal profiles. | lapce-app/src/palette.rs, lapce-app/src/palette | `[{"at": "lapce-app/src/app.rs:2859", "has": "fn palette("}, {"at": "lapce-app/src/palette.rs:580", "has": "get_files"}]` |  |  |  |  |  |
| Terminal panel | schermata |  | Desktop editor |  | Panel of terminal tabs rendering the proxy's pseudo terminals; it also starts run and debug configurations and drives the debugger controls. | lapce-app/src/terminal, lapce-app/src/panel/terminal_view.rs | `[{"at": "lapce-app/src/panel/terminal_view.rs:32", "has": "pub fn terminal_panel("}]` |  |  |  |  |  |
| Source control panel | schermata |  | Desktop editor |  | Changed files, commit message box and commit button of the workspace git repository. | lapce-app/src/source_control.rs, lapce-app/src/panel/source_control_view.rs | `[{"at": "lapce-app/src/panel/source_control_view.rs:34", "has": "pub fn source_control_panel("}]` |  |  |  |  |  |
| Plugin panel | schermata |  | Desktop editor |  | Installed and available plugins with search against the plugin registry, install, enable, disable, uninstall and the plugin detail page. | lapce-app/src/plugin.rs, lapce-app/src/panel/plugin_view.rs | `[{"at": "lapce-app/src/panel/plugin_view.rs:68", "has": "pub fn plugin_panel("}, {"at": "lapce-app/src/plugin.rs:701", "has": "pub fn plugin_info_view("}]` |  |  |  |  |  |
| Debug panel | schermata |  | Desktop editor |  | Running debug processes, stack frames, variables and breakpoints of the active debug session. | lapce-app/src/debug.rs, lapce-app/src/panel/debug_view.rs | `[{"at": "lapce-app/src/panel/debug_view.rs:35", "has": "pub fn debug_panel("}]` |  |  |  |  |  |
| Search panel | schermata |  | Desktop editor |  | Workspace-wide text search with case, whole-word and regex options and results grouped by file. | lapce-app/src/global_search.rs, lapce-app/src/panel/global_search_view.rs | `[{"at": "lapce-app/src/panel/global_search_view.rs:26", "has": "pub fn global_search_panel("}]` |  |  |  |  |  |
| Problems panel | schermata |  | Desktop editor |  | Errors and warnings published by language servers, grouped by file. | lapce-app/src/panel/problem_view.rs | `[{"at": "lapce-app/src/panel/problem_view.rs:27", "has": "pub fn problem_panel("}]` |  |  |  |  |  |
| Code navigation panels | schermata |  | Desktop editor |  | Call hierarchy, document symbol outline, references and implementations panels filled from language server answers. | lapce-app/src/panel/call_hierarchy_view.rs, lapce-app/src/panel/document_symbol.rs, lapce-app/src/panel/references_view.rs, lapce-app/src/panel/implementation_view.rs | `[{"at": "lapce-app/src/panel/references_view.rs:10", "has": "pub fn references_panel("}, {"at": "lapce-app/src/panel/call_hierarchy_view.rs:125", "has": "pub fn show_hierarchy_panel("}]` |  |  |  |  |  |
| Settings editor | schermata |  | Desktop editor |  | Settings, theme colour and keymap editors that write the user's settings.toml and keymaps.toml. | lapce-app/src/settings.rs, lapce-app/src/keymap.rs | `[{"at": "lapce-app/src/settings.rs:325", "has": "pub fn settings_view("}, {"at": "lapce-app/src/keymap.rs:36", "has": "pub fn keymap_view("}]` |  |  |  |  |  |
| Configuration files | filesystem |  | Desktop editor | Desktop computer | The user's config folder with settings.toml, keymaps.toml and themes, plus the workspace's .lapce/settings.toml. | lapce-app/src/config.rs::settings_file, lapce-app/src/config.rs::keymaps_file, lapce-core/src/directory.rs::config_directory, lapce-core/src/directory.rs::themes_directory | `[{"at": "lapce-app/src/config.rs:566", "has": "join(\"settings.toml\")"}, {"at": "lapce-app/src/config.rs:217", "has": ".lapce/settings.toml"}]` |  |  |  |  |  |
| Workspace state files | filesystem |  | Desktop editor | Desktop computer | JSON state files in the config folder's db directory: app and window layout, recent workspaces, disabled plugins, panel orders and per-workspace info and document positions under workspaces/. | lapce-app/src/db.rs | `[{"at": "lapce-app/src/db.rs:53", "has": "folder.join(\"workspaces\")"}, {"at": "lapce-app/src/db.rs:147", "has": "DISABLED_VOLTS"}]` |  |  |  |  |  |
| Log files | filesystem |  | Desktop editor | Desktop computer | Daily rotating log files in the data folder's logs directory, and the stdout and stderr logs of a relaunched process. | lapce-app/src/app/logging.rs, lapce-core/src/directory.rs::logs_directory | `[{"at": "lapce-app/src/app/logging.rs:12", "has": "Directory::logs_directory()"}]` |  |  |  |  |  |
| Grammar and query files | filesystem |  | Desktop editor | Desktop computer | Downloaded tree-sitter grammar shared libraries and highlight query files, each folder with a version file. | lapce-core/src/directory.rs::grammars_directory, lapce-core/src/directory.rs::queries_directory | `[{"at": "lapce-core/src/language.rs:1826", "has": "Directory::grammars_directory()"}, {"at": "lapce-app/src/app/grammars.rs:137", "has": "dir.join(\"version\")"}]` |  |  |  |  |  |
| Update downloads | filesystem |  | Desktop editor | Desktop computer | Folder holding the downloaded release archive or installer before the running binary is replaced. | lapce-core/src/directory.rs::updates_directory | `[{"at": "lapce-app/src/update.rs:57", "has": "Directory::updates_directory()"}]` |  |  |  |  |  |
| Single-instance socket | filesystem |  | Desktop editor | Desktop computer | Local socket local.sock in the data folder on which a running editor receives paths from new launches. | lapce-core/src/directory.rs::local_socket | `[{"at": "lapce-core/src/directory.rs:146", "has": "local.sock"}]` |  |  |  |  |  |
| RPC dispatcher | funzionalità |  | Proxy |  | Handles every ProxyRequest and ProxyNotification of the editor, owns the open buffers, the file watcher and the plugin catalog handle, and sends CoreNotifications back. | lapce-proxy/src/dispatch.rs | `[{"at": "lapce-proxy/src/dispatch.rs:404", "has": "fn handle_request"}, {"at": "lapce-proxy/src/dispatch.rs:71", "has": "Initialize {"}]` |  |  |  |  |  |
| Buffer service | funzionalità |  | Proxy |  | Proxy-side copy of each open document: loads it from disk, applies the editor's deltas and saves it through a backup copy. | lapce-proxy/src/buffer.rs | `[{"at": "lapce-proxy/src/buffer.rs:65", "has": "pub fn save("}, {"at": "lapce-proxy/src/buffer.rs:195", "has": "pub fn load_file"}]` |  |  |  |  |  |
| Git service | funzionalità |  | Proxy |  | git2 operations on the workspace repository: init, commit, checkout, discard, head content of a file and the diff of branches and changed files. | lapce-proxy/src/dispatch.rs::git_init, lapce-proxy/src/dispatch.rs::git_commit, lapce-proxy/src/dispatch.rs::git_checkout, lapce-proxy/src/dispatch.rs::git_discard_workspace_changes, lapce-proxy/src/dispatch.rs::git_diff_new, lapce-proxy/src/dispatch.rs::file_get_head | `[{"at": "lapce-proxy/src/dispatch.rs:1423", "has": "fn git_commit("}, {"at": "lapce-proxy/src/dispatch.rs:1395", "has": "git_diff_new(&workspace)"}]` |  |  |  |  |  |
| Workspace search | funzionalità |  | Proxy |  | Walks the workspace with the ignore crate and matches file contents with the grep crates on a worker thread. | lapce-proxy/src/dispatch.rs::search_in_path | `[{"at": "lapce-proxy/src/dispatch.rs:1713", "has": "fn search_in_path("}, {"at": "lapce-proxy/src/dispatch.rs:476", "has": "ignore::Walk::new(p)"}]` |  |  |  |  |  |
| File watcher | funzionalità |  | Proxy |  | notify-based watcher on the workspace and the open files that batches events for the dispatcher. | lapce-proxy/src/watcher.rs | `[{"at": "lapce-proxy/src/watcher.rs:64", "has": "recommended_watcher(tx_event)"}]` |  |  |  |  |  |
| Terminal host | funzionalità |  | Proxy |  | Runs each terminal's shell in an alacritty pseudo terminal and streams its output to the editor. | lapce-proxy/src/terminal.rs | `[{"at": "lapce-proxy/src/terminal.rs:92", "has": "alacritty_terminal::tty::new"}]` |  |  |  |  |  |
| Plugin catalog | funzionalità |  | Proxy |  | Registry of running plugins and language servers in the proxy: installs, removes and starts plugins, routes LSP requests by language, answers the Plugin Server Protocol requests of plugins and starts debug adapters. | lapce-proxy/src/plugin/mod.rs, lapce-proxy/src/plugin/catalog.rs, lapce-proxy/src/plugin/psp.rs | `[{"at": "lapce-proxy/src/plugin/mod.rs:1627", "has": "pub fn install_volt("}, {"at": "lapce-proxy/src/plugin/catalog.rs:285", "has": "handle_did_open_text_document"}]` |  |  |  |  |  |
| WASI plugin runtime | funzionalità |  | Proxy |  | Loads volt.toml manifests and runs each plugin's wasm module in wasmtime with WASI, experimental HTTP open to every host, and VOLT_OS, VOLT_ARCH and VOLT_LIBC in its environment. | lapce-proxy/src/plugin/wasi.rs, lapce-proxy/src/plugin/wasi | `[{"at": "lapce-proxy/src/plugin/wasi.rs:416", "has": "pub fn start_volt("}, {"at": "lapce-proxy/src/plugin/wasi.rs:423", "has": "wasmtime::Module::from_file"}]` |  |  |  |  |  |
| Language server client | funzionalità |  | Proxy |  | Spawns a language server process named by a plugin and exchanges LSP JSON-RPC messages on its stdio. | lapce-proxy/src/plugin/lsp.rs | `[{"at": "lapce-proxy/src/plugin/lsp.rs:326", "has": "pub fn start("}, {"at": "lapce-proxy/src/plugin/lsp.rs:445", "has": "Command::new(server)"}]` |  |  |  |  |  |
| Debug adapter client | funzionalità |  | Proxy |  | Spawns the debug adapter registered by a plugin and drives a Debug Adapter Protocol session on its stdio. | lapce-proxy/src/plugin/dap.rs | `[{"at": "lapce-proxy/src/plugin/dap.rs:75", "has": "pub fn start("}, {"at": "lapce-proxy/src/plugin/dap.rs:165", "has": "Command::new(server)"}]` |  |  |  |  |  |
| Proxy command line | funzionalità |  | Proxy |  | Entry of a proxy process: with --proxy it serves JSON-RPC on stdin and stdout and listens on the local socket; without it, it hands its paths to a running editor. | lapce-proxy/src/bin/lapce-proxy.rs, lapce-proxy/src/lib.rs, lapce-proxy/src/cli.rs | `[{"at": "lapce-proxy/src/lib.rs:35", "has": "proxy: bool"}, {"at": "lapce-proxy/src/lib.rs:60", "has": "stdio_transport(stdout()"}]` |  |  |  |  |  |
| Plugins directory | filesystem |  | Proxy | Desktop computer, SSH remote host, WSL distribution | Folder of installed plugins, one subfolder per volt with its volt.toml, wasm module and themes. | lapce-core/src/directory.rs::plugins_directory | `[{"at": "lapce-proxy/src/plugin/mod.rs:1605", "has": "Directory::plugins_directory()"}, {"at": "lapce-proxy/src/plugin/wasi.rs:369", "has": "pub fn load_volt"}]` |  |  |  |  |  |
| Workspace files | filesystem |  | Proxy | Desktop computer, SSH remote host, WSL distribution | The files and git repository of the workspace on the machine where the proxy runs. | lapce-proxy/src/buffer.rs::load_file, lapce-proxy/src/buffer.rs::save | `[{"at": "lapce-proxy/src/buffer.rs:195", "has": "pub fn load_file"}, {"at": "lapce-proxy/src/dispatch.rs:917", "has": "std::fs::create_dir_all"}]` |  |  |  |  |  |
| Syntax highlighting | funzionalità |  | Editor core library |  | Language table and tree-sitter parsing and highlighting, loading grammar shared libraries and queries from the grammar folders. | lapce-core/src/language.rs, lapce-core/src/syntax | `[{"at": "lapce-core/src/language.rs:1940", "has": "libloading::Library::new(&library_path)"}]` |  |  |  |  |  |
| Build metadata | altro |  | Editor core library |  | Build script that writes meta.rs with the release name, version and commit, taking RELEASE_TAG_NAME for distribution builds. | lapce-core/build.rs, lapce-core/src/meta.rs | `[{"at": "lapce-core/build.rs:52", "has": "RELEASE_TAG_NAME"}, {"at": "lapce-core/src/meta.rs:8", "has": "/meta.rs"}]` |  |  |  |  |  |
| Developer | attore | external |  |  | Person who edits code in Lapce, locally or on a remote host. |  | `[{"at": "lapce-app/src/bin/lapce.rs:6", "has": "app::launch();"}]` | lapce-app/src/bin/lapce.rs:6, lapce-app/src/app.rs:117 |  |  |  |  |
| Maintainer | attore | external |  |  | Contributor who pushes changes, opens pull requests and triggers releases. |  | `[{"at": "CONTRIBUTING.md:41", "has": "cargo clippy"}]` | CONTRIBUTING.md:41, .github/workflows/release.yml:5 |  |  |  |  |
| Desktop computer | dispositivo | external |  |  | Windows, macOS or Linux computer running the editor, its local proxy thread and their files. |  | `[{"at": "lapce-app/src/update.rs:157", "has": "Command::new(\"open\")"}]` | lapce-core/src/directory.rs:16, lapce-app/src/update.rs:157 |  |  |  |  |
| SSH remote host | dispositivo | external |  |  | Machine reached with ssh and scp where the remote proxy is installed and runs on the workspace. |  | `[{"at": "lapce-app/src/proxy/ssh.rs:52", "has": "new_command(\"ssh\")"}]` | lapce-app/src/proxy/ssh.rs:52, lapce-app/src/proxy/ssh.rs:32 |  |  |  |  |
| WSL distribution | dispositivo | external |  |  | Windows Subsystem for Linux distribution reached with the wsl command, where the remote proxy runs. |  | `[{"at": "lapce-app/src/proxy/wsl.rs:29", "has": "new_command(\"wsl\")"}]` | lapce-app/src/proxy/wsl.rs:29 |  |  |  |  |
| GitHub | servizio o API | external |  |  | Hosts lapce/lapce releases (editor installers and proxy binaries) and lapce/tree-sitter-grammars releases. |  | `[{"at": "lapce-app/src/proxy/remote.rs:350", "has": "github.com/lapce/lapce/releases/download"}]` | lapce-app/src/update.rs:28, lapce-app/src/app/grammars.rs:24, lapce-app/src/proxy/remote.rs:350, .github/workflows/release.yml:373 | github | provider | release metadata and assets for the updater, the grammar download and the remote proxy, and target of published releases | HTTPS GET to the GitHub releases API and release download URLs; gh release create in the release workflow |
| Github Actions | servizio o API | external |  |  | GitHub's workflow service running the check, build and release jobs on Ubuntu, macOS and Windows runners. |  | `[{"at": ".github/workflows/ci.yml:56", "has": "cargo build --profile ci --frozen"}]` | .github/workflows/ci.yml:56, .github/workflows/release.yml:5 | github.actions | provider | runners for the CI and release workflows | workflow files in .github/workflows |
| Lapce plugin registry | servizio o API | external |  |  | The plugins.lapce.dev registry of Lapce plugins (volts). |  | `[{"at": "lapce-app/src/plugin.rs:472", "has": "plugins.lapce.dev/api/v1/plugins?q="}]` | lapce-app/src/plugin.rs:472, lapce-proxy/src/plugin/mod.rs:1581 |  | piattaforma di integrazione | plugin search, metadata, icons, readmes and downloads | HTTPS GET to plugins.lapce.dev/api/v1 with a reqwest blocking client |
| Language servers | servizio o API | external |  |  | Language server programs named by installed plugins. |  | `[{"at": "lapce-proxy/src/plugin/lsp.rs:445", "has": "Command::new(server)"}]` | lapce-proxy/src/plugin/lsp.rs:445, lapce-proxy/src/plugin/psp.rs:1011 |  | provider | completion, hover, navigation, formatting, diagnostics and other code intelligence | child process started by the proxy, LSP JSON-RPC on stdio |
| Debug adapters | servizio o API | external |  |  | Debug adapter programs registered by installed plugins. |  | `[{"at": "lapce-proxy/src/plugin/dap.rs:165", "has": "Command::new(server)"}]` | lapce-proxy/src/plugin/dap.rs:165, lapce-proxy/src/plugin/catalog.rs:603 |  | provider | debugging of the user's programs | child process started by the proxy, Debug Adapter Protocol on stdio |
| Docker | altro | external |  |  | Docker Buildx running the Bake targets and the distribution Dockerfiles. |  | `[{"at": ".github/workflows/release.yml:121", "has": "docker buildx bake --pull ubuntu-focal-binary"}]` | .github/workflows/release.yml:121, docker-bake.hcl:99 | docker | provider | container builds of the Linux packages and proxy binaries | docker buildx bake on the release workflow runners |
| Apple notarization | servizio o API | external |  |  | Apple's notary service that checks the signed Lapce.app before distribution. |  | `[{"at": ".github/workflows/release.yml:294", "has": "lando/notarize-action"}]` | .github/workflows/release.yml:294, .github/workflows/release.yml:304 | apple | provider | notarization and stapling of the macOS dmg | lando/notarize-action and xcode-staple steps of the release workflow with App Store Connect secrets |

## 4. Flows

### Editor start-up

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale, tecnico |
| nodes | Developer, Application launcher, Log files, Single-instance handoff, Workspace state files, Configuration files, Settings and keymaps loader, Main window, Proxy connection |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | lapce launched from a shell or a desktop entry |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Main window | restored windows and tabs |
| state change | Proxy connection | a proxy started for each workspace tab |
| state change | Log files | log of the session |
| state change | Single-instance handoff | paths passed to a running editor, which then exits this launch |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Application launcher | lapce command or desktop launch with optional paths | attiva | lapce-app/src/bin/lapce.rs:6 | app::launch(); |
| 2 | Application launcher | Log files | daily rotating log records | scrive | lapce-app/src/app/logging.rs:16 | Rotation::DAILY |
| 3 | Application launcher | Single-instance handoff | paths to hand to an editor already running | chiama | lapce-app/src/app.rs:3880 | try_open_in_existing_process(socket, &cli.paths) |
| 4 | Workspace state files | Application launcher | saved app, window and workspace state | legge | lapce-app/src/app.rs:3897 | LapceDb::new() |
| 5 | Configuration files | Settings and keymaps loader | settings.toml, keymaps.toml and themes | legge | lapce-app/src/config.rs:566 | join("settings.toml") |
| 6 | Application launcher | Settings and keymaps loader | load request with the plugin paths | chiama | lapce-app/src/app.rs:3942 | LapceConfig::load( |
| 7 | Application launcher | Main window | restored windows and workspace tabs | chiama | lapce-app/src/app.rs:3961 | create_windows(db.clone(), cli.paths) |
| 8 | Main window | Proxy connection | workspace of each tab | chiama | lapce-app/src/window_tab.rs:339 | new_proxy( |

### Opening paths in a running editor

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Developer, Single-instance handoff, Single-instance socket, Main window, Code editor |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | lapce launched with paths while an editor is running |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Code editor | the files opened in the running editor |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Single-instance handoff | file and folder paths of a second lapce launch | attiva | lapce-app/src/app.rs:3880 | try_open_in_existing_process |
| 2 | Single-instance handoff | Single-instance socket | OpenPaths message | scrive | lapce-app/src/app.rs:4185 | write_msg(&mut socket, msg) |
| 3 | Single-instance socket | Single-instance handoff | OpenPaths message of the new launch | legge | lapce-app/src/app.rs:4206 | fn listen_local_socket |
| 4 | Single-instance handoff | Main window | OpenPaths notification forwarded to the active workspace tab | chiama | lapce-app/src/app.rs:4068 | window_tab.open_paths(&paths) |
| 5 | Main window | Code editor | paths to open in editor tabs | chiama | lapce-app/src/window_tab.rs:2881 | InternalCommand::GoToLocation |

### Workspace connection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico, hardware |
| nodes | Main window, Proxy connection, RPC dispatcher, SSH remote host, WSL distribution, GitHub, Proxy command line, Plugin catalog, Core notification handler |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Main window | a workspace opened from the palette, the recent list or the command line |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Main window | workspace tab connected to its proxy |
| state change | Plugin catalog | plugins loaded for the workspace |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Main window | Proxy connection | local folder, SSH host or WSL distribution of the workspace | chiama | lapce-app/src/window_tab.rs:339 | new_proxy( |
| 2 | Proxy connection | RPC dispatcher | Initialize and the other proxy messages over in-process channels for a local workspace | chiama | lapce-app/src/proxy.rs:80 | Dispatcher::new(core_rpc, proxy_rpc) |
| 3 | Proxy connection | SSH remote host | version check, install script or scp upload, then lapce --proxy over ssh | chiama | lapce-app/src/proxy/remote.rs:151 | .arg("--proxy") |
| 4 | Proxy connection | WSL distribution | lapce --proxy started with the wsl command | chiama | lapce-app/src/proxy/wsl.rs:29 | new_command("wsl") |
| 5 | GitHub | Proxy connection | gzipped lapce-proxy release asset when the remote cannot fetch it | legge | lapce-app/src/proxy/remote.rs:353 | lapce_proxy::get_url(url, None) |
| 6 | SSH remote host | Proxy command line | proxy process speaking JSON-RPC on stdin and stdout | attiva | lapce-proxy/src/lib.rs:60 | stdio_transport(stdout() |
| 7 | WSL distribution | Proxy command line | proxy process speaking JSON-RPC on stdin and stdout | attiva | lapce-proxy/src/lib.rs:46 | pub fn mainloop() |
| 8 | Proxy command line | RPC dispatcher | decoded proxy requests and notifications | chiama | lapce-proxy/src/lib.rs:56 | Dispatcher::new(core_rpc.clone(), proxy_rpc.clone()) |
| 9 | RPC dispatcher | Plugin catalog | workspace, disabled plugins, extra plugin paths and plugin settings | chiama | lapce-proxy/src/dispatch.rs:95 | PluginCatalog::new( |
| 10 | RPC dispatcher | Core notification handler | ProxyStatus connected and the home folder | chiama | lapce-proxy/src/dispatch.rs:104 | CoreNotification::ProxyStatus |
| 11 | Core notification handler | Main window | proxy status of the tab | chiama | lapce-app/src/window_tab.rs:2128 | CoreNotification::ProxyStatus |

### File opening

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Code editor, RPC dispatcher, Buffer service, Workspace files, File watcher, Plugin catalog |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Code editor | a file opened from the explorer, the palette or a link |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Code editor | file content in an editor tab |
| state change | File watcher | file watched for outside changes |
| state change | Plugin catalog | document opened in the language servers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Code editor | RPC dispatcher | NewBuffer request with buffer id and path | chiama | lapce-app/src/main_split.rs:664 | .new_buffer( |
| 2 | RPC dispatcher | Buffer service | path of the file to load | chiama | lapce-proxy/src/dispatch.rs:408 | Buffer::new(buffer_id, path.clone()) |
| 3 | Workspace files | Buffer service | file text | legge | lapce-proxy/src/buffer.rs:195 | pub fn load_file |
| 4 | RPC dispatcher | Plugin catalog | didOpen of the document for language servers | chiama | lapce-proxy/src/dispatch.rs:411 | did_open_document( |
| 5 | RPC dispatcher | File watcher | watch on the opened file | chiama | lapce-proxy/src/dispatch.rs:417 | self.file_watcher.watch(&path, false, OPEN_FILE_EVENT_TOKEN) |
| 6 | RPC dispatcher | Code editor | NewBufferResponse with content and read-only flag | trasferisce | lapce-app/src/main_split.rs:664 | .new_buffer( |

### File saving

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Code editor, RPC dispatcher, Buffer service, Workspace files, Plugin catalog |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Code editor | typing in a file and the save command |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Workspace files | file saved on disk |
| state change | Plugin catalog | language servers told of the save |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Code editor | RPC dispatcher | text deltas of each edit | chiama | lapce-app/src/doc.rs:667 | self.common.proxy.update( |
| 2 | Code editor | RPC dispatcher | Save request with revision and path | chiama | lapce-app/src/doc.rs:1476 | self.common.proxy.save( |
| 3 | RPC dispatcher | Buffer service | save at the editor's revision | chiama | lapce-proxy/src/dispatch.rs:882 | .save(rev, create_parents) |
| 4 | Buffer service | Workspace files | file text written after a backup copy | scrive | lapce-proxy/src/buffer.rs:99 | fs::OpenOptions::new() |
| 5 | RPC dispatcher | Plugin catalog | didSave of the document | chiama | lapce-proxy/src/dispatch.rs:884 | self.catalog_rpc |

### File and folder management

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, File explorer, Main window, RPC dispatcher, Workspace files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | explorer tree and its context menu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Workspace files | files and folders changed |
| shown value | File explorer | updated tree |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | File explorer | expand, new file, rename, duplicate or delete command | attiva | lapce-app/src/file_explorer/view.rs:63 | pub fn file_explorer_panel( |
| 2 | Developer | Main window | name typed for a new or renamed entry | attiva | lapce-app/src/window_tab.rs:1781 | .rename_path( |
| 3 | File explorer | RPC dispatcher | ReadDir and TrashPath requests | chiama | lapce-app/src/file_explorer/data.rs:170 | .trash_path( |
| 4 | Main window | RPC dispatcher | CreateFile, CreateDirectory, RenamePath and DuplicatePath requests | chiama | lapce-app/src/window_tab.rs:1819 | .create_file(path, send) |
| 5 | RPC dispatcher | Workspace files | created, renamed, duplicated or trashed files and folders | scrive | lapce-proxy/src/dispatch.rs:917 | std::fs::create_dir_all |
| 6 | Workspace files | RPC dispatcher | folder entries | legge | lapce-proxy/src/dispatch.rs:823 | ReadDir { path } |
| 7 | RPC dispatcher | File explorer | ReadDirResponse items | trasferisce | lapce-app/src/file_explorer/data.rs:286 | .read_dir( |

### Workspace search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Search panel, RPC dispatcher, Workspace search, Workspace files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | search box of the search panel |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Search panel | matches grouped by file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Search panel | pattern and case, whole-word and regex options | attiva | lapce-app/src/panel/global_search_view.rs:26 | pub fn global_search_panel( |
| 2 | Search panel | RPC dispatcher | GlobalSearch request | chiama | lapce-app/src/global_search.rs:142 | .global_search( |
| 3 | RPC dispatcher | Workspace search | pattern and workspace folder on a worker thread | chiama | lapce-proxy/src/dispatch.rs:476 | ignore::Walk::new(p) |
| 4 | Workspace files | Workspace search | file contents not ignored by .gitignore | legge | lapce-proxy/src/dispatch.rs:1713 | fn search_in_path( |
| 5 | RPC dispatcher | Search panel | GlobalSearchResponse matches by file | trasferisce | lapce-app/src/global_search.rs:148 | send(result) |

### Code intelligence

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Code editor, RPC dispatcher, Plugin catalog, Language server client, Language servers, Core notification handler |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Code editor | typing, hovering or a go-to command in an editor |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Code editor | completions, hover text, jumps and edits |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Code editor | RPC dispatcher | hover, definition, references, code actions, formatting and other LSP requests | chiama | lapce-app/src/editor.rs:3034 | .get_hover( |
| 2 | RPC dispatcher | Plugin catalog | LSP request for a path and position | chiama | lapce-proxy/src/dispatch.rs:512 | self.catalog_rpc.hover( |
| 3 | Plugin catalog | Language server client | request routed to the servers of the document's language | chiama | lapce-proxy/src/plugin/mod.rs:1115 | pub fn hover( |
| 4 | Language server client | Language servers | LSP JSON-RPC requests on the server's stdin | chiama | lapce-proxy/src/plugin/lsp.rs:445 | Command::new(server) |
| 5 | Language servers | Language server client | LSP responses on the server's stdout | trasferisce | lapce-proxy/src/plugin/lsp.rs:458 | .spawn()? |
| 6 | Plugin catalog | Core notification handler | CompletionResponse with items and plugin id | chiama | lapce-proxy/src/plugin/mod.rs:1176 | .completion_response(request_id, input, resp, plugin_id) |
| 7 | Core notification handler | Code editor | completion items for the active editor | chiama | lapce-app/src/window_tab.rs:2157 | CoreNotification::CompletionResponse |
| 8 | RPC dispatcher | Code editor | hover, definition and other responses | trasferisce | lapce-app/src/editor.rs:3034 | .get_hover( |

### Diagnostics

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Language servers, Language server client, Plugin catalog, Core notification handler, Problems panel |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Language servers | publishDiagnostics from a language server |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Problems panel | errors and warnings by file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Language servers | Language server client | publishDiagnostics notifications | trasferisce | lapce-proxy/src/plugin/lsp.rs:458 | .spawn()? |
| 2 | Language server client | Plugin catalog | server notification for the plugin host | chiama | lapce-proxy/src/plugin/psp.rs:1140 | publish_diagnostics(diagnostics) |
| 3 | Plugin catalog | Core notification handler | PublishDiagnostics | chiama | lapce-proxy/src/plugin/psp.rs:1140 | core_rpc.publish_diagnostics |
| 4 | Core notification handler | Problems panel | diagnostics of a file | chiama | lapce-app/src/window_tab.rs:2178 | CoreNotification::PublishDiagnostics |

### Plugin installation

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, tecnico |
| nodes | Developer, Plugin panel, Lapce plugin registry, RPC dispatcher, Plugin catalog, Plugins directory, WASI plugin runtime, Core notification handler |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Install button of the plugin panel |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Plugins directory | plugin files on disk |
| state change | WASI plugin runtime | plugin running |
| shown value | Plugin panel | plugin listed as installed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Plugin panel | search text and Install click | attiva | lapce-app/src/panel/plugin_view.rs:245 | plugin.install_volt( |
| 2 | Lapce plugin registry | Plugin panel | matching plugins with metadata | legge | lapce-app/src/plugin.rs:474 | lapce_proxy::get_url(url, None)?.json()? |
| 3 | Plugin panel | RPC dispatcher | InstallVolt notification | chiama | lapce-app/src/plugin.rs:505 | self.common.proxy.install_volt(info) |
| 4 | RPC dispatcher | Plugin catalog | plugin to install | chiama | lapce-proxy/src/dispatch.rs:318 | catalog_rpc.install_volt(volt) |
| 5 | Lapce plugin registry | Plugin catalog | download URL and plugin archive | legge | lapce-proxy/src/plugin/mod.rs:1585 | crate::get_url(url, None)? |
| 6 | Plugin catalog | Plugins directory | unpacked plugin files | scrive | lapce-proxy/src/plugin/mod.rs:1620 | archive.unpack(&plugin_dir) |
| 7 | Plugin catalog | WASI plugin runtime | start of the installed plugin | chiama | lapce-proxy/src/plugin/mod.rs:1644 | start_volt(workspace, configurations |
| 8 | Plugin catalog | Core notification handler | VoltInstalled with its icon | chiama | lapce-proxy/src/plugin/mod.rs:1649 | volt_installed(meta, icon) |
| 9 | Core notification handler | Plugin panel | installed plugin | chiama | lapce-app/src/window_tab.rs:2305 | CoreNotification::VoltInstalled |

### Plugin enabling and disabling

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, dati |
| nodes | Developer, Plugin panel, Workspace state files, RPC dispatcher, Plugin catalog |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Enable and Disable buttons of the plugin panel |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Workspace state files | disabled plugins kept across sessions |
| state change | Plugin catalog | plugin stopped or started |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Plugin panel | Enable or Disable click | attiva | lapce-app/src/plugin.rs:547 | disable_volt(volt) |
| 2 | Plugin panel | Workspace state files | list of disabled plugins | scrive | lapce-app/src/plugin.rs:549 | db.save_disabled_volts( |
| 3 | Plugin panel | RPC dispatcher | EnableVolt or DisableVolt notification | chiama | lapce-app/src/plugin.rs:536 | enable_volt(volt) |
| 4 | RPC dispatcher | Plugin catalog | plugin to stop or start | chiama | lapce-proxy/src/dispatch.rs:330 | DisableVolt { volt } |

### Plugin and language server start

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | RPC dispatcher, Plugin catalog, Plugins directory, WASI plugin runtime, Language server client, Language servers |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | RPC dispatcher | Initialize notification from the editor |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Language servers | language server running for the workspace |
| state change | WASI plugin runtime | plugins running |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | RPC dispatcher | Plugin catalog | Initialize with disabled plugins, extra plugin paths and plugin settings | chiama | lapce-proxy/src/dispatch.rs:95 | PluginCatalog::new( |
| 2 | Plugins directory | WASI plugin runtime | volt.toml manifests and wasm modules | legge | lapce-proxy/src/plugin/wasi.rs:369 | pub fn load_volt(path: &Path) |
| 3 | Plugin catalog | WASI plugin runtime | start of each enabled plugin | chiama | lapce-proxy/src/plugin/catalog.rs:214 | start_volt(workspace, configurations, plugin_rpc, meta) |
| 4 | WASI plugin runtime | Plugin catalog | StartLspServer request of the plugin with command, arguments and document selector | chiama | lapce-proxy/src/plugin/psp.rs:1011 | LspClient::start( |
| 5 | Plugin catalog | Language server client | server command and initialization options | chiama | lapce-proxy/src/plugin/psp.rs:1011 | LspClient::start( |
| 6 | Language server client | Language servers | spawned language server process | attiva | lapce-proxy/src/plugin/lsp.rs:458 | .spawn()? |

### Integrated terminal

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Terminal panel, RPC dispatcher, Terminal host, Proxy connection |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | terminal panel |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Terminal panel | shell output |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Terminal panel | new terminal command and keystrokes | attiva | lapce-app/src/panel/terminal_view.rs:32 | pub fn terminal_panel( |
| 2 | Terminal panel | RPC dispatcher | NewTerminal with the shell profile, then TerminalWrite and TerminalResize | chiama | lapce-app/src/terminal/data.rs:425 | .new_terminal( |
| 3 | RPC dispatcher | Terminal host | terminal id, profile and input bytes | chiama | lapce-proxy/src/dispatch.rs:186 | Terminal::new(term_id, profile, 50, 10) |
| 4 | Terminal host | Proxy connection | UpdateTerminal with the pty output bytes | trasferisce | lapce-proxy/src/terminal.rs:234 | core_rpc.update_terminal( |
| 5 | Proxy connection | Terminal panel | terminal output for its view | chiama | lapce-app/src/proxy.rs:141 | CoreNotification::UpdateTerminal |

### Debugging session

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Developer, Code editor, Terminal panel, RPC dispatcher, Plugin catalog, Debug adapter client, Debug adapters, Core notification handler, Debug panel |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | breakpoint gutter and run and debug palette |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Debug panel | stack and variables of the paused program |
| state change | Debug adapters | program under debugging |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Code editor | breakpoint toggled in the gutter | attiva | lapce-app/src/editor/view.rs:1509 | .dap_set_breakpoints( |
| 2 | Code editor | RPC dispatcher | DapSetBreakpoints | chiama | lapce-app/src/editor/view.rs:1509 | .dap_set_breakpoints( |
| 3 | Developer | Terminal panel | run and debug configuration | attiva | lapce-app/src/terminal/panel.rs:414 | .dap_start( |
| 4 | Terminal panel | RPC dispatcher | DapStart with the configuration and breakpoints, then continue, step and stop | chiama | lapce-app/src/terminal/panel.rs:414 | .dap_start( |
| 5 | RPC dispatcher | Plugin catalog | debug configuration and breakpoints | chiama | lapce-proxy/src/dispatch.rs:246 | self.catalog_rpc.dap_start(config, breakpoints) |
| 6 | Plugin catalog | Debug adapter client | debugger registered by a plugin for the configuration's type | chiama | lapce-proxy/src/plugin/catalog.rs:603 | DapClient::start( |
| 7 | Debug adapter client | Debug adapters | Debug Adapter Protocol messages on the adapter's stdio | chiama | lapce-proxy/src/plugin/dap.rs:165 | Command::new(server) |
| 8 | Debug adapter client | Core notification handler | DapStopped with stack frames | chiama | lapce-proxy/src/plugin/dap.rs:273 | dap_stopped( |
| 9 | Core notification handler | Debug panel | stopped thread and stack | chiama | lapce-app/src/window_tab.rs:2248 | CoreNotification::DapStopped |
| 10 | Debug panel | RPC dispatcher | DapVariable request | chiama | lapce-app/src/debug.rs:391 | .dap_variable( |

### Source control commit

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Developer, Source control panel, RPC dispatcher, Git service, Workspace files, Core notification handler |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Commit button of the source control panel |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Workspace files | new commit |
| shown value | Source control panel | remaining changes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Source control panel | commit message and selected changes | attiva | lapce-app/src/panel/source_control_view.rs:34 | pub fn source_control_panel( |
| 2 | Source control panel | RPC dispatcher | GitCommit notification | chiama | lapce-app/src/source_control.rs:102 | .git_commit( |
| 3 | RPC dispatcher | Git service | message and file diffs | chiama | lapce-proxy/src/dispatch.rs:340 | git_commit(workspace, &message, diffs) |
| 4 | Git service | Workspace files | commit in the workspace repository | scrive | lapce-proxy/src/dispatch.rs:1423 | fn git_commit( |
| 5 | Git service | Core notification handler | DiffInfo with branches and changed files | chiama | lapce-proxy/src/dispatch.rs:1395 | git_diff_new(&workspace) |
| 6 | Core notification handler | Source control panel | changed files and current branch | chiama | lapce-app/src/window_tab.rs:2131 | CoreNotification::DiffInfo |

### File change watching

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico, dati |
| nodes | Workspace files, File watcher, RPC dispatcher, Git service, Core notification handler, File explorer, Code editor |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Workspace files | a file created, changed or removed outside the editor |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | File explorer | refreshed tree |
| shown value | Code editor | reloaded file content |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Workspace files | File watcher | file system events | legge | lapce-proxy/src/watcher.rs:64 | recommended_watcher(tx_event) |
| 2 | File watcher | RPC dispatcher | batched watch events | chiama | lapce-proxy/src/dispatch.rs:1284 | fn notify(&self, events |
| 3 | RPC dispatcher | Core notification handler | OpenFileChanged and WorkspaceFileChange | chiama | lapce-proxy/src/dispatch.rs:1393 | core_rpc.workspace_file_change() |
| 4 | RPC dispatcher | Git service | diff refresh after changes | chiama | lapce-proxy/src/dispatch.rs:1395 | git_diff_new(&workspace) |
| 5 | Git service | Core notification handler | DiffInfo | chiama | lapce-proxy/src/dispatch.rs:1398 | diff_info(diff.clone()) |
| 6 | Core notification handler | File explorer | workspace changed, tree to refresh | chiama | lapce-app/src/window_tab.rs:2367 | CoreNotification::WorkspaceFileChange |
| 7 | Core notification handler | Code editor | new content of an open file changed on disk | chiama | lapce-app/src/window_tab.rs:2302 | CoreNotification::OpenFileChanged |

### Settings change

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Developer, Settings editor, Configuration files, Settings and keymaps loader, Main window, RPC dispatcher, Plugin catalog |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | settings and keymap editors |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Configuration files | settings kept in settings.toml |
| shown value | Main window | new look and behaviour |
| state change | Plugin catalog | plugins given their new settings |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Settings editor | changed setting or key binding | attiva | lapce-app/src/settings.rs:325 | pub fn settings_view( |
| 2 | Settings editor | Configuration files | updated settings.toml | scrive | lapce-app/src/settings.rs:641 | LapceConfig::update_file(&kind, &field, value) |
| 3 | Configuration files | Settings and keymaps loader | re-read settings, keymaps and themes after a change event | legge | lapce-app/src/config.rs:566 | join("settings.toml") |
| 4 | Settings and keymaps loader | Main window | reloaded configuration | trasferisce | lapce-app/src/window_tab.rs:649 | LapceConfig::load( |
| 5 | Main window | RPC dispatcher | UpdatePluginConfigs with the plugin settings | chiama | lapce-app/src/window_tab.rs:673 | .update_plugin_configs(config.plugins.clone()) |
| 6 | RPC dispatcher | Plugin catalog | new plugin settings | chiama | lapce-proxy/src/dispatch.rs:180 | UpdatePluginConfigs { configs } |

### Self-update

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Application launcher, Main window, Updater, GitHub, Update downloads, Desktop computer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Application launcher | update check every hour |
| controllo dell'interfaccia | Main window | restart to update |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Update downloads | release asset on disk |
| state change | Desktop computer | new version running |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application launcher | Updater | hourly check of the latest release | chiama | lapce-app/src/app.rs:4050 | crate::update::get_latest_release() |
| 2 | GitHub | Updater | latest or nightly release with its assets | legge | lapce-app/src/update.rs:28 | api.github.com/repos/lapce/lapce/releases/tags/nightly |
| 3 | Main window | Updater | restart-to-update command | chiama | lapce-app/src/window_tab.rs:1406 | crate::update::download_release(&release) |
| 4 | Updater | Update downloads | downloaded release asset | scrive | lapce-app/src/update.rs:79 | std::fs::File::create(&file_path) |
| 5 | Updater | Desktop computer | replaced binary started again | attiva | lapce-app/src/update.rs:157 | Command::new("open") |

### Grammar download

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Application launcher, Grammar downloader, GitHub, Grammar and query files, Syntax highlighting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Application launcher | editor start-up |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Grammar and query files | grammars matching the editor version |
| state change | Syntax highlighting | languages highlighted with the new grammars |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application launcher | Grammar downloader | grammar check at start-up | chiama | lapce-app/src/app.rs:4003 | fetch_grammars(&release) |
| 2 | GitHub | Grammar downloader | tree-sitter grammar and query release assets | legge | lapce-app/src/app/grammars.rs:24 | api.github.com/repos/lapce/tree-sitter-grammars/releases |
| 3 | Grammar downloader | Grammar and query files | extracted grammar libraries, queries and version file | scrive | lapce-app/src/app/grammars.rs:130 | archive.extract(&dir) |
| 4 | Grammar and query files | Syntax highlighting | grammar shared library and highlight queries | legge | lapce-core/src/language.rs:1940 | libloading::Library::new(&library_path) |

### Session state saving

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Application launcher, Main window, Code editor, Workspace state files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Application launcher | application about to terminate |
| controllo dell'interfaccia | Main window | workspace opened, closed or rearranged |
| controllo dell'interfaccia | Code editor | cursor moved or editor closed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Workspace state files | state restored at the next start |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application launcher | Workspace state files | windows, tabs and layout when the app terminates | scrive | lapce-app/src/app.rs:4094 | db.insert_app(app_data.clone()) |
| 2 | Main window | Workspace state files | workspace info and recent workspaces | scrive | lapce-app/src/db.rs:257 | folder.join(WORKSPACE_INFO) |
| 3 | Code editor | Workspace state files | cursor position of each document | scrive | lapce-app/src/editor.rs:2517 | db.save_doc_position( |

### Continuous integration

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Github Actions, CI workflow, Desktop editor, Proxy |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Maintainer | push or pull request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Github Actions | check results and build artifacts |
| state change | Desktop editor | editor checked and built |
| state change | Proxy | doc tests run |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Github Actions | push to master or pull request | attiva | .github/workflows/ci.yml:5 | pull_request: |
| 2 | Github Actions | CI workflow | jobs on Ubuntu, macOS and Windows runners | attiva | .github/workflows/ci.yml:34 | os: [ubuntu-latest, macos-latest, windows-latest] |
| 3 | CI workflow | Desktop editor | ci-profile build, fmt and clippy of the workspace | usa | .github/workflows/ci.yml:56 | cargo build --profile ci --frozen |
| 4 | CI workflow | Proxy | doc tests of every workspace crate | usa | .github/workflows/ci.yml:74 | cargo test --profile ci --doc --workspace |
| 5 | CI workflow | Github Actions | built binaries uploaded as artifacts | trasferisce | .github/workflows/ci.yml:58 | actions/upload-artifact |

### Release publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Release workflow, Windows installer build, Linux package builds, Docker, Build metadata, macOS bundle build, Apple notarization, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Github Actions | nightly cron, tag push or manual dispatch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | nightly or tagged release published |
| state change | Windows installer build | msi and portable zip |
| state change | macOS bundle build | signed dmg |
| state change | Apple notarization | notarized and stapled dmg |
| state change | Docker | Linux packages and proxy binaries |
| state change | Build metadata | version with the release tag |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Release workflow | nightly schedule, tag push or manual dispatch | attiva | .github/workflows/release.yml:5 | 0 0 * * * |
| 2 | Release workflow | Windows installer build | release-lto build packed into the WiX msi and the portable zip | chiama | .github/workflows/release.yml:77 | candle.exe |
| 3 | Release workflow | Linux package builds | Bake target per distribution and version | chiama | .github/workflows/release.yml:180 | docker buildx bake --pull |
| 4 | Linux package builds | Docker | multi-stage Dockerfile builds | usa | docker-bake.hcl:99 | extra/linux/docker/${os_name}/Dockerfile |
| 5 | Linux package builds | Build metadata | RELEASE_TAG_NAME baked into the version | usa | lapce-core/build.rs:52 | RELEASE_TAG_NAME |
| 6 | Release workflow | macOS bundle build | universal dmg build and codesigning | chiama | .github/workflows/release.yml:282 | make dmg-universal |
| 7 | Release workflow | Apple notarization | Lapce-macos.dmg to notarize and staple | trasferisce | .github/workflows/release.yml:294 | lando/notarize-action |
| 8 | Release workflow | GitHub | release with the msi, zip, dmg, tarballs, deb, rpm and proxy archives | trasferisce | .github/workflows/release.yml:373 | gh release create $TAG_NAME |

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
| cargo-crate | lapce-app | lapce-app/Cargo.toml |
| cargo-crate | lapce-proxy | lapce-proxy/Cargo.toml |
| cargo-crate | lapce-rpc | lapce-rpc/Cargo.toml |
| cargo-crate | lapce-core | lapce-core/Cargo.toml |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lapce | module | app | desktop | yes | . | cargo | Cargo.toml | Cargo.lock | rust, toml, yaml, dockerfile, hcl, makefile, shell, powershell, wix | `[{"tool": "rust", "version": "1.98.0", "declared_in": "Cargo.toml:31"}, {"tool": "rust", "version": "edition 2024", "declared_in": "Cargo.toml:30"}]` | rust, cargo, winresource, github.actions, docker-buildx-bake, wix, dpkg-deb, rpmbuild, make, codesign, hdiutil, typos, rustfmt, clippy | `{"command": "cargo run --profile fastdev --bin lapce", "declared_in": "Cargo.toml:144", "port": null}` | `{"command": "cargo test --profile ci --doc --workspace", "declared_in": ".github/workflows/ci.yml:74", "runner": "cargo test", "source": "ci"}` | Root package of the Lapce code editor that builds its two delivered binaries, the lapce editor and the lapce-proxy process. |
| lapce-app | module | app | desktop | yes | lapce-app | cargo | lapce-app/Cargo.toml | Cargo.lock | rust, toml | `[{"tool": "rust", "version": "1.98.0", "declared_in": "lapce-app/Cargo.toml:7"}]` | floem, alacritty_terminal, lsp-types, reqwest, notify, interprocess, include_dir, tracing, tracing-appender, toml_edit, nucleo, pulldown-cmark, zip, criterion | `{"command": "cargo run --profile fastdev --bin lapce", "declared_in": "Cargo.toml:144", "port": null}` | `{"command": "cargo test --profile ci --doc --workspace", "declared_in": ".github/workflows/ci.yml:74", "runner": "cargo test", "source": "ci"}` | The Lapce editor application on the Floem toolkit: windows, editor, panels, terminal, settings and plugin management. |
| lapce-proxy | module | service |  | yes | lapce-proxy | cargo | lapce-proxy/Cargo.toml | Cargo.lock | rust, toml | `[{"tool": "rust", "version": "1.98.0", "declared_in": "lapce-proxy/Cargo.toml:7"}]` | git2, wasmtime, wasmtime-wasi, wasi-common, wasi-experimental-http-wasmtime, psp-types, lsp-types, jsonrpc-lite, alacritty_terminal, notify, ignore, grep-searcher, grep-regex, trash, reqwest, floem-editor-core |  | `{"command": "cargo test --profile ci --doc --workspace", "declared_in": ".github/workflows/ci.yml:74", "runner": "cargo test", "source": "ci"}` | Proxy process of Lapce that serves the editor's file, search, terminal, LSP, DAP and WASI plugin requests over JSON-RPC, locally or over SSH and WSL. |
| lapce-rpc | module | library |  | no | lapce-rpc | cargo | lapce-rpc/Cargo.toml | Cargo.lock | rust, toml | `[{"tool": "rust", "version": "1.98.0", "declared_in": "lapce-rpc/Cargo.toml:8"}]` | serde, serde_json, lsp-types, crossbeam-channel, lapce-xi-rope |  | `{"command": "cargo test --profile ci --doc --workspace", "declared_in": ".github/workflows/ci.yml:74", "runner": "cargo test", "source": "ci"}` | JSON-RPC message types and channels shared by the Lapce editor and its proxy. |
| lapce-core | module | library |  | no | lapce-core | cargo | lapce-core/Cargo.toml | Cargo.lock | rust, toml | `[{"tool": "rust", "version": "1.98.0", "declared_in": "lapce-core/Cargo.toml:7"}]` | tree-sitter, libloading, directories, floem-editor-core, lapce-xi-rope, git2 |  | `{"command": "cargo test --profile ci --doc --workspace", "declared_in": ".github/workflows/ci.yml:74", "runner": "cargo test", "source": "ci"}` | Core editing library of Lapce: syntax highlighting with tree-sitter, language and grammar loading, and directories. |

## 7. Edges between modules

| kind | from | to | declared_in | via |
| --- | --- | --- | --- | --- |
| dependency | lapce | lapce-app | Cargo.toml:11 | path_dependency |
| dependency | lapce | lapce-proxy | Cargo.toml:12 | path_dependency |
| dependency | lapce-app | lapce-core | lapce-app/Cargo.toml:23 | workspace_dependency |
| dependency | lapce-app | lapce-proxy | lapce-app/Cargo.toml:24 | workspace_dependency |
| dependency | lapce-app | lapce-rpc | lapce-app/Cargo.toml:25 | workspace_dependency |
| dependency | lapce-proxy | lapce-core | lapce-proxy/Cargo.toml:37 | workspace_dependency |
| dependency | lapce-proxy | lapce-rpc | lapce-proxy/Cargo.toml:38 | workspace_dependency |
| dependency | lapce-core | lapce-rpc | lapce-core/Cargo.toml:22 | workspace_dependency |

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | servizio o API | lapce-app/src/update.rs:28, lapce-app/src/app/grammars.rs:24, lapce-app/src/proxy/remote.rs:350, extra/proxy.sh:74, extra/proxy.ps1:27, .github/workflows/release.yml:373 | github | lapce-app/src/update.rs::get_latest_release, lapce-app/src/update.rs::download_release, lapce-app/src/app/grammars.rs::find_grammar_release, lapce-app/src/proxy/remote.rs::download_remote |
| Lapce plugin registry | servizio o API | lapce-app/src/plugin.rs:289, lapce-app/src/plugin.rs:416, lapce-app/src/plugin.rs:457, lapce-app/src/plugin.rs:472, lapce-proxy/src/plugin/mod.rs:1581 |  | lapce-app/src/plugin.rs:298, lapce-app/src/plugin.rs:433, lapce-app/src/plugin.rs:460, lapce-app/src/plugin.rs:474, lapce-proxy/src/plugin/mod.rs::download_volt |
| Language servers | servizio o API | lapce-proxy/src/plugin/lsp.rs:445 |  | lapce-proxy/src/plugin/lsp.rs::start, lapce-proxy/src/plugin/psp.rs:1011 |
| Debug adapters | servizio o API | lapce-proxy/src/plugin/dap.rs:165 |  | lapce-proxy/src/plugin/dap.rs::start, lapce-proxy/src/plugin/catalog.rs:603 |
| SSH remote host | dispositivo | lapce-app/src/proxy/ssh.rs:52, lapce-app/src/proxy/ssh.rs:32 |  | lapce-app/src/proxy/remote.rs::start_remote |
| WSL distribution | dispositivo | lapce-app/src/proxy/wsl.rs:29 |  | lapce-app/src/proxy/remote.rs::start_remote |
|  | altro | lapce-proxy/Cargo.toml:59 | wasmtime | lapce-proxy/src/plugin/wasi.rs::start_volt |
|  | servizio o API | .github/workflows/ci.yml:56, .github/workflows/release.yml:5 | github.actions | .github/workflows/ci.yml, .github/workflows/release.yml |
|  | altro | .github/workflows/release.yml:121, docker-bake.hcl:99 | docker | .github/workflows/release.yml, docker-bake.hcl |
|  | servizio o API | .github/workflows/release.yml:294, .github/workflows/release.yml:304 | apple | .github/workflows/release.yml |

## 9. Entry points

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| lapce | lapce-app/src/bin/lapce.rs::main | lapce-app/src/bin/lapce.rs:5 | [[bin]] lapce of the root package (Cargo.toml:19), the default-run binary |
| lapce-app | lapce-app/src/bin/lapce.rs::main | lapce-app/src/bin/lapce.rs:5 | auto-discovered src/bin target lapce of lapce-app; the Linux Dockerfiles and lapce.spec build it with --package lapce-app |
| lapce | lapce-proxy/src/bin/lapce-proxy.rs::main | lapce-proxy/src/bin/lapce-proxy.rs:3 | [[bin]] lapce-proxy of the root package (Cargo.toml:23) |
| lapce-proxy | lapce-proxy/src/bin/lapce-proxy.rs::main | lapce-proxy/src/bin/lapce-proxy.rs:3 | auto-discovered src/bin target lapce-proxy of lapce-proxy |
| lapce | build.rs::main | build.rs:1 | build script embedding the Windows icon with winresource |
| lapce-core | lapce-core/build.rs::main | lapce-core/build.rs:11 | build script writing meta.rs with release name, version and commit |
| lapce-app | lapce-app/benches/visual_line.rs | lapce-app/benches/visual_line.rs:278 | criterion bench visual_line (harness = false, lapce-app/Cargo.toml:83) |

### cli

| module | what | symbol | at |
| --- | --- | --- | --- |
| lapce-app | lapce [--new] [--wait] [--plugin-path ...] [paths] | lapce-app/src/app.rs::Cli | lapce-app/src/app.rs:117 |
| lapce-proxy | --proxy to serve JSON-RPC on stdio, otherwise paths handed to a running editor | lapce-proxy/src/lib.rs::Cli | lapce-proxy/src/lib.rs:33 |

### route

| kind | module | method | path | literal | at | handler |
| --- | --- | --- | --- | --- | --- | --- |
| notification | lapce-proxy | RPC | initialize | Initialize | lapce-rpc/src/proxy.rs:240 | lapce-proxy/src/dispatch.rs:71 |
| notification | lapce-proxy | RPC | open_file_changed | OpenFileChanged | lapce-rpc/src/proxy.rs:249 | lapce-proxy/src/dispatch.rs:119 |
| notification | lapce-proxy | RPC | open_paths | OpenPaths | lapce-rpc/src/proxy.rs:252 | lapce-proxy/src/dispatch.rs:115 |
| notification | lapce-proxy | RPC | shutdown | Shutdown | lapce-rpc/src/proxy.rs:255 | lapce-proxy/src/dispatch.rs:161 |
| notification | lapce-proxy | RPC | completion | Completion | lapce-rpc/src/proxy.rs:256 | lapce-proxy/src/dispatch.rs:145 |
| notification | lapce-proxy | RPC | signature_help | SignatureHelp | lapce-rpc/src/proxy.rs:262 | lapce-proxy/src/dispatch.rs:154 |
| notification | lapce-proxy | RPC | update | Update | lapce-rpc/src/proxy.rs:267 | lapce-proxy/src/dispatch.rs:168 |
| notification | lapce-proxy | RPC | update_plugin_configs | UpdatePluginConfigs | lapce-rpc/src/proxy.rs:272 | lapce-proxy/src/dispatch.rs:180 |
| notification | lapce-proxy | RPC | new_terminal | NewTerminal | lapce-rpc/src/proxy.rs:275 | lapce-proxy/src/dispatch.rs:185 |
| notification | lapce-proxy | RPC | install_volt | InstallVolt | lapce-rpc/src/proxy.rs:279 | lapce-proxy/src/dispatch.rs:316 |
| notification | lapce-proxy | RPC | remove_volt | RemoveVolt | lapce-rpc/src/proxy.rs:282 | lapce-proxy/src/dispatch.rs:327 |
| notification | lapce-proxy | RPC | reload_volt | ReloadVolt | lapce-rpc/src/proxy.rs:285 | lapce-proxy/src/dispatch.rs:322 |
| notification | lapce-proxy | RPC | disable_volt | DisableVolt | lapce-rpc/src/proxy.rs:288 | lapce-proxy/src/dispatch.rs:330 |
| notification | lapce-proxy | RPC | enable_volt | EnableVolt | lapce-rpc/src/proxy.rs:291 | lapce-proxy/src/dispatch.rs:333 |
| notification | lapce-proxy | RPC | git_commit | GitCommit | lapce-rpc/src/proxy.rs:294 | lapce-proxy/src/dispatch.rs:338 |
| notification | lapce-proxy | RPC | git_checkout | GitCheckout | lapce-rpc/src/proxy.rs:298 | lapce-proxy/src/dispatch.rs:354 |
| notification | lapce-proxy | RPC | git_discard_files_changes | GitDiscardFilesChanges | lapce-rpc/src/proxy.rs:301 | lapce-proxy/src/dispatch.rs:362 |
| notification | lapce-proxy | RPC | git_discard_workspace_changes | GitDiscardWorkspaceChanges | lapce-rpc/src/proxy.rs:304 | lapce-proxy/src/dispatch.rs:373 |
| notification | lapce-proxy | RPC | git_init | GitInit | lapce-rpc/src/proxy.rs:305 | lapce-proxy/src/dispatch.rs:381 |
| notification | lapce-proxy | RPC | lsp_cancel | LspCancel | lapce-rpc/src/proxy.rs:306 | lapce-proxy/src/dispatch.rs:389 |
| notification | lapce-proxy | RPC | terminal_write | TerminalWrite | lapce-rpc/src/proxy.rs:309 | lapce-proxy/src/dispatch.rs:216 |
| notification | lapce-proxy | RPC | terminal_resize | TerminalResize | lapce-rpc/src/proxy.rs:313 | lapce-proxy/src/dispatch.rs:221 |
| notification | lapce-proxy | RPC | terminal_close | TerminalClose | lapce-rpc/src/proxy.rs:318 | lapce-proxy/src/dispatch.rs:237 |
| notification | lapce-proxy | RPC | dap_start | DapStart | lapce-rpc/src/proxy.rs:321 | lapce-proxy/src/dispatch.rs:242 |
| notification | lapce-proxy | RPC | dap_process_id | DapProcessId | lapce-rpc/src/proxy.rs:325 | lapce-proxy/src/dispatch.rs:250 |
| notification | lapce-proxy | RPC | dap_continue | DapContinue | lapce-rpc/src/proxy.rs:330 | lapce-proxy/src/dispatch.rs:261 |
| notification | lapce-proxy | RPC | dap_step_over | DapStepOver | lapce-rpc/src/proxy.rs:334 | lapce-proxy/src/dispatch.rs:271 |
| notification | lapce-proxy | RPC | dap_step_into | DapStepInto | lapce-rpc/src/proxy.rs:338 | lapce-proxy/src/dispatch.rs:276 |
| notification | lapce-proxy | RPC | dap_step_out | DapStepOut | lapce-rpc/src/proxy.rs:342 | lapce-proxy/src/dispatch.rs:281 |
| notification | lapce-proxy | RPC | dap_pause | DapPause | lapce-rpc/src/proxy.rs:346 | lapce-proxy/src/dispatch.rs:266 |
| notification | lapce-proxy | RPC | dap_stop | DapStop | lapce-rpc/src/proxy.rs:350 | lapce-proxy/src/dispatch.rs:286 |
| notification | lapce-proxy | RPC | dap_disconnect | DapDisconnect | lapce-rpc/src/proxy.rs:353 | lapce-proxy/src/dispatch.rs:291 |
| notification | lapce-proxy | RPC | dap_restart | DapRestart | lapce-rpc/src/proxy.rs:356 | lapce-proxy/src/dispatch.rs:296 |
| notification | lapce-proxy | RPC | dap_set_breakpoints | DapSetBreakpoints | lapce-rpc/src/proxy.rs:360 | lapce-proxy/src/dispatch.rs:304 |
| request | lapce-proxy | RPC | new_buffer | NewBuffer | lapce-rpc/src/proxy.rs:70 | lapce-proxy/src/dispatch.rs:407 |
| request | lapce-proxy | RPC | buffer_head | BufferHead | lapce-rpc/src/proxy.rs:74 | lapce-proxy/src/dispatch.rs:424 |
| request | lapce-proxy | RPC | global_search | GlobalSearch | lapce-rpc/src/proxy.rs:77 | lapce-proxy/src/dispatch.rs:446 |
| request | lapce-proxy | RPC | completion_resolve | CompletionResolve | lapce-rpc/src/proxy.rs:83 | lapce-proxy/src/dispatch.rs:488 |
| request | lapce-proxy | RPC | code_action_resolve | CodeActionResolve | lapce-rpc/src/proxy.rs:87 | lapce-proxy/src/dispatch.rs:1104 |
| request | lapce-proxy | RPC | get_hover | GetHover | lapce-rpc/src/proxy.rs:91 | lapce-proxy/src/dispatch.rs:506 |
| request | lapce-proxy | RPC | get_signature | GetSignature | lapce-rpc/src/proxy.rs:96 | lapce-proxy/src/dispatch.rs:520 |
| request | lapce-proxy | RPC | get_selection_range | GetSelectionRange | lapce-rpc/src/proxy.rs:100 | lapce-proxy/src/dispatch.rs:1091 |
| request | lapce-proxy | RPC | git_get_remote_file_url | GitGetRemoteFileUrl | lapce-rpc/src/proxy.rs:104 | lapce-proxy/src/dispatch.rs:534 |
| request | lapce-proxy | RPC | get_references | GetReferences | lapce-rpc/src/proxy.rs:107 | lapce-proxy/src/dispatch.rs:521 |
| request | lapce-proxy | RPC | goto_implementation | GotoImplementation | lapce-rpc/src/proxy.rs:111 | lapce-proxy/src/dispatch.rs:1187 |
| request | lapce-proxy | RPC | get_definition | GetDefinition | lapce-rpc/src/proxy.rs:115 | lapce-proxy/src/dispatch.rs:545 |
| request | lapce-proxy | RPC | show_call_hierarchy | ShowCallHierarchy | lapce-rpc/src/proxy.rs:120 | lapce-proxy/src/dispatch.rs:585 |
| request | lapce-proxy | RPC | call_hierarchy_incoming | CallHierarchyIncoming | lapce-rpc/src/proxy.rs:124 | lapce-proxy/src/dispatch.rs:598 |
| request | lapce-proxy | RPC | get_type_definition | GetTypeDefinition | lapce-rpc/src/proxy.rs:128 | lapce-proxy/src/dispatch.rs:565 |
| request | lapce-proxy | RPC | get_inlay_hints | GetInlayHints | lapce-rpc/src/proxy.rs:133 | lapce-proxy/src/dispatch.rs:614 |
| request | lapce-proxy | RPC | get_inline_completions | GetInlineCompletions | lapce-rpc/src/proxy.rs:136 | lapce-proxy/src/dispatch.rs:628 |
| request | lapce-proxy | RPC | get_semantic_tokens | GetSemanticTokens | lapce-rpc/src/proxy.rs:141 | lapce-proxy/src/dispatch.rs:646 |
| request | lapce-proxy | RPC | lsp_folding_range | LspFoldingRange | lapce-rpc/src/proxy.rs:144 | lapce-proxy/src/dispatch.rs:1156 |
| request | lapce-proxy | RPC | prepare_rename | PrepareRename | lapce-rpc/src/proxy.rs:147 | lapce-proxy/src/dispatch.rs:740 |
| request | lapce-proxy | RPC | rename | Rename | lapce-rpc/src/proxy.rs:151 | lapce-proxy/src/dispatch.rs:752 |
| request | lapce-proxy | RPC | get_code_actions | GetCodeActions | lapce-rpc/src/proxy.rs:156 | lapce-proxy/src/dispatch.rs:693 |
| request | lapce-proxy | RPC | get_code_lens | GetCodeLens | lapce-rpc/src/proxy.rs:161 | lapce-proxy/src/dispatch.rs:1146 |
| request | lapce-proxy | RPC | get_code_lens_resolve | GetCodeLensResolve | lapce-rpc/src/proxy.rs:164 | lapce-proxy/src/dispatch.rs:1171 |
| request | lapce-proxy | RPC | get_document_symbols | GetDocumentSymbols | lapce-rpc/src/proxy.rs:168 | lapce-proxy/src/dispatch.rs:711 |
| request | lapce-proxy | RPC | get_workspace_symbols | GetWorkspaceSymbols | lapce-rpc/src/proxy.rs:171 | lapce-proxy/src/dispatch.rs:720 |
| request | lapce-proxy | RPC | get_document_formatting | GetDocumentFormatting | lapce-rpc/src/proxy.rs:175 | lapce-proxy/src/dispatch.rs:730 |
| request | lapce-proxy | RPC | get_open_files_content | GetOpenFilesContent | lapce-rpc/src/proxy.rs:178 | lapce-proxy/src/dispatch.rs:809 |
| request | lapce-proxy | RPC | get_files | GetFiles | lapce-rpc/src/proxy.rs:179 | lapce-proxy/src/dispatch.rs:769 |
| request | lapce-proxy | RPC | read_dir | ReadDir | lapce-rpc/src/proxy.rs:182 | lapce-proxy/src/dispatch.rs:823 |
| request | lapce-proxy | RPC | save | Save | lapce-rpc/src/proxy.rs:185 | lapce-proxy/src/dispatch.rs:875 |
| request | lapce-proxy | RPC | save_buffer_as | SaveBufferAs | lapce-rpc/src/proxy.rs:191 | lapce-proxy/src/dispatch.rs:894 |
| request | lapce-proxy | RPC | create_file | CreateFile | lapce-rpc/src/proxy.rs:199 | lapce-proxy/src/dispatch.rs:914 |
| request | lapce-proxy | RPC | create_directory | CreateDirectory | lapce-rpc/src/proxy.rs:202 | lapce-proxy/src/dispatch.rs:931 |
| request | lapce-proxy | RPC | trash_path | TrashPath | lapce-rpc/src/proxy.rs:205 | lapce-proxy/src/dispatch.rs:940 |
| request | lapce-proxy | RPC | duplicate_path | DuplicatePath | lapce-rpc/src/proxy.rs:208 | lapce-proxy/src/dispatch.rs:949 |
| request | lapce-proxy | RPC | rename_path | RenamePath | lapce-rpc/src/proxy.rs:212 | lapce-proxy/src/dispatch.rs:980 |
| request | lapce-proxy | RPC | test_create_at_path | TestCreateAtPath | lapce-rpc/src/proxy.rs:216 | lapce-proxy/src/dispatch.rs:1059 |
| request | lapce-proxy | RPC | dap_variable | DapVariable | lapce-rpc/src/proxy.rs:219 | lapce-proxy/src/dispatch.rs:1122 |
| request | lapce-proxy | RPC | dap_get_scopes | DapGetScopes | lapce-rpc/src/proxy.rs:223 | lapce-proxy/src/dispatch.rs:1134 |
| request | lapce-proxy | RPC | references_resolve | ReferencesResolve | lapce-rpc/src/proxy.rs:227 | lapce-proxy/src/dispatch.rs:1203 |
| request | lapce-proxy | RPC | get_document_highlights | GetDocumentHighlights | lapce-rpc/src/proxy.rs:230 | lapce-proxy/src/dispatch.rs:1227 |

### event

| name | module | what | at | handler |
| --- | --- | --- | --- | --- |
| ProxyStatus | lapce-app | CoreNotification from the proxy | lapce-app/src/window_tab.rs:2128 | lapce-app/src/window_tab.rs::handle_core_notification |
| DiffInfo | lapce-app | CoreNotification from the proxy | lapce-app/src/window_tab.rs:2131 | lapce-app/src/window_tab.rs::handle_core_notification |
| CompletionResponse | lapce-app | CoreNotification from the proxy | lapce-app/src/window_tab.rs:2157 | lapce-app/src/window_tab.rs::handle_core_notification |
| PublishDiagnostics | lapce-app | CoreNotification from the proxy | lapce-app/src/window_tab.rs:2178 | lapce-app/src/window_tab.rs::handle_core_notification |
| ServerStatus | lapce-app | CoreNotification from the proxy | lapce-app/src/window_tab.rs:2201 | lapce-app/src/window_tab.rs::handle_core_notification |
| TerminalProcessStopped | lapce-app | CoreNotification from the proxy | lapce-app/src/window_tab.rs:2215 | lapce-app/src/window_tab.rs::handle_core_notification |
| TerminalLaunchFailed | lapce-app | CoreNotification from the proxy | lapce-app/src/window_tab.rs:2236 | lapce-app/src/window_tab.rs::handle_core_notification |
| RunInTerminal | lapce-app | CoreNotification from the proxy | lapce-app/src/window_tab.rs:2239 | lapce-app/src/window_tab.rs::handle_core_notification |
| TerminalProcessId | lapce-app | CoreNotification from the proxy | lapce-app/src/window_tab.rs:2242 | lapce-app/src/window_tab.rs::handle_core_notification |
| DapStopped | lapce-app | CoreNotification from the proxy | lapce-app/src/window_tab.rs:2248 | lapce-app/src/window_tab.rs::handle_core_notification |
| OpenPaths | lapce-app | CoreNotification from the proxy (the editor's local socket handles OpenPaths directly at lapce-app/src/app.rs:4066) | lapce-app/src/window_tab.rs:2258 | lapce-app/src/window_tab.rs::handle_core_notification |
| DapContinued | lapce-app | CoreNotification from the proxy | lapce-app/src/window_tab.rs:2261 | lapce-app/src/window_tab.rs::handle_core_notification |
| DapBreakpointsResp | lapce-app | CoreNotification from the proxy | lapce-app/src/window_tab.rs:2264 | lapce-app/src/window_tab.rs::handle_core_notification |
| OpenFileChanged | lapce-app | CoreNotification from the proxy | lapce-app/src/window_tab.rs:2302 | lapce-app/src/window_tab.rs::handle_core_notification |
| VoltInstalled | lapce-app | CoreNotification from the proxy | lapce-app/src/window_tab.rs:2305 | lapce-app/src/window_tab.rs::handle_core_notification |
| VoltRemoved | lapce-app | CoreNotification from the proxy | lapce-app/src/window_tab.rs:2308 | lapce-app/src/window_tab.rs::handle_core_notification |
| WorkDoneProgress | lapce-app | CoreNotification from the proxy | lapce-app/src/window_tab.rs:2311 | lapce-app/src/window_tab.rs::handle_core_notification |
| ShowMessage | lapce-app | CoreNotification from the proxy or the plugin panel | lapce-app/src/window_tab.rs:2314 | lapce-app/src/window_tab.rs::handle_core_notification |
| Log | lapce-app | CoreNotification from the proxy | lapce-app/src/window_tab.rs:2317 | lapce-app/src/window_tab.rs::handle_core_notification |
| LogMessage | lapce-app | CoreNotification from the proxy | lapce-app/src/window_tab.rs:2345 | lapce-app/src/window_tab.rs::handle_core_notification |
| WorkspaceFileChange | lapce-app | CoreNotification from the proxy | lapce-app/src/window_tab.rs:2367 | lapce-app/src/window_tab.rs::handle_core_notification |
| UpdateTerminal | lapce-app | CoreNotification from the proxy, routed to the terminal before the tab handler | lapce-app/src/proxy.rs:141 | lapce-app/src/proxy.rs:141 |

### scheduled

| module | what | schedule | at |
| --- | --- | --- | --- |
| lapce | nightly release build and publication | 0 0 * * * | .github/workflows/release.yml:5 |
| lapce-app | background thread checking the latest GitHub release | every hour | lapce-app/src/app.rs:4050 |
| lapce | Dependabot GitHub Actions updates | monthly | .github/dependabot.yml:6 |
| lapce | Dependabot Cargo updates | monthly | .github/dependabot.yml:15 |

### test

| module | symbol | at | count |
| --- | --- | --- | --- |
| lapce-app | lapce-app/src/config/color_theme.rs::tests | lapce-app/src/config/color_theme.rs:184 | 1 |
| lapce-app | lapce-app/src/config/icon_theme.rs::tests | lapce-app/src/config/icon_theme.rs:60 | 9 |
| lapce-app | lapce-app/src/debug.rs::tests | lapce-app/src/debug.rs:517 | 1 |
| lapce-app | lapce-app/src/keypress/condition.rs::test | lapce-app/src/keypress/condition.rs:79 | 2 |
| lapce-app | lapce-app/src/keypress/loader.rs::tests | lapce-app/src/keypress/loader.rs:139 | 1 |
| lapce-app | lapce-app/src/snippet.rs::tests | lapce-app/src/snippet.rs:284 | 4 |
| lapce-core | lapce-core/src/encoding.rs::tests | lapce-core/src/encoding.rs:99 | 2 |
| lapce-core | lapce-core/src/language.rs::tests | lapce-core/src/language.rs:2106 | 7 |
| lapce-core | lapce-core/src/lens.rs::tests | lapce-core/src/lens.rs:319 | 2 |
| lapce-core | lapce-core/src/syntax/mod.rs::tests | lapce-core/src/syntax/mod.rs:1245 | 2 |
| lapce-proxy | lapce-proxy/src/cli.rs::tests | lapce-proxy/src/cli.rs:94 | 10 |
| lapce-proxy | lapce-proxy/src/plugin/wasi.rs::tests | lapce-proxy/src/plugin/wasi.rs:2 | 2 |
| lapce-rpc | lapce-rpc/src/plugin.rs::tests | lapce-rpc/src/plugin.rs:144 | 3 |

## 10. Routes and their callers

| kind | module | method | path | caller | handler |
| --- | --- | --- | --- | --- | --- |
| notification | lapce-proxy | RPC | initialize | lapce-app/src/proxy.rs:67 | lapce-proxy/src/dispatch.rs:71 |
| notification | lapce-proxy | RPC | open_paths | lapce-proxy/src/lib.rs:181 | lapce-proxy/src/dispatch.rs:115 |
| notification | lapce-proxy | RPC | open_paths | lapce-proxy/src/cli.rs:86 | lapce-proxy/src/dispatch.rs:115 |
| notification | lapce-proxy | RPC | open_file_changed | lapce-proxy/src/dispatch.rs:1342 | lapce-proxy/src/dispatch.rs:119 |
| notification | lapce-proxy | RPC | completion | lapce-app/src/completion.rs:134 | lapce-proxy/src/dispatch.rs:145 |
| notification | lapce-proxy | RPC | shutdown | lapce-app/src/proxy.rs:43 | lapce-proxy/src/dispatch.rs:161 |
| notification | lapce-proxy | RPC | update | lapce-app/src/doc.rs:667 | lapce-proxy/src/dispatch.rs:168 |
| notification | lapce-proxy | RPC | update_plugin_configs | lapce-app/src/window_tab.rs:673 | lapce-proxy/src/dispatch.rs:180 |
| notification | lapce-proxy | RPC | new_terminal | lapce-app/src/terminal/data.rs:425 | lapce-proxy/src/dispatch.rs:185 |
| notification | lapce-proxy | RPC | terminal_write | lapce-app/src/terminal/raw.rs:29 | lapce-proxy/src/dispatch.rs:216 |
| notification | lapce-proxy | RPC | terminal_resize | lapce-app/src/terminal/view.rs:623 | lapce-proxy/src/dispatch.rs:221 |
| notification | lapce-proxy | RPC | terminal_close | lapce-app/src/terminal/data.rs:758 | lapce-proxy/src/dispatch.rs:237 |
| notification | lapce-proxy | RPC | dap_start | lapce-app/src/terminal/panel.rs:414 | lapce-proxy/src/dispatch.rs:242 |
| notification | lapce-proxy | RPC | dap_start | lapce-app/src/window_tab.rs:2792 | lapce-proxy/src/dispatch.rs:242 |
| notification | lapce-proxy | RPC | dap_process_id | lapce-app/src/terminal/panel.rs:637 | lapce-proxy/src/dispatch.rs:250 |
| notification | lapce-proxy | RPC | dap_continue | lapce-app/src/terminal/panel.rs:682 | lapce-proxy/src/dispatch.rs:261 |
| notification | lapce-proxy | RPC | dap_pause | lapce-app/src/terminal/panel.rs:696 | lapce-proxy/src/dispatch.rs:266 |
| notification | lapce-proxy | RPC | dap_step_over | lapce-app/src/terminal/panel.rs:710 | lapce-proxy/src/dispatch.rs:271 |
| notification | lapce-proxy | RPC | dap_step_into | lapce-app/src/terminal/panel.rs:724 | lapce-proxy/src/dispatch.rs:276 |
| notification | lapce-proxy | RPC | dap_step_out | lapce-app/src/terminal/panel.rs:738 | lapce-proxy/src/dispatch.rs:281 |
| notification | lapce-proxy | RPC | dap_stop | lapce-app/src/terminal/data.rs:756 | lapce-proxy/src/dispatch.rs:286 |
| notification | lapce-proxy | RPC | dap_restart | lapce-app/src/terminal/panel.rs:509 | lapce-proxy/src/dispatch.rs:296 |
| notification | lapce-proxy | RPC | dap_set_breakpoints | lapce-app/src/editor/view.rs:1509 | lapce-proxy/src/dispatch.rs:304 |
| notification | lapce-proxy | RPC | install_volt | lapce-app/src/plugin.rs:505 | lapce-proxy/src/dispatch.rs:316 |
| notification | lapce-proxy | RPC | reload_volt | lapce-app/src/plugin.rs:607 | lapce-proxy/src/dispatch.rs:322 |
| notification | lapce-proxy | RPC | reload_volt | lapce-app/src/window_tab.rs:690 | lapce-proxy/src/dispatch.rs:322 |
| notification | lapce-proxy | RPC | remove_volt | lapce-app/src/plugin.rs:582 | lapce-proxy/src/dispatch.rs:327 |
| notification | lapce-proxy | RPC | disable_volt | lapce-app/src/plugin.rs:547 | lapce-proxy/src/dispatch.rs:330 |
| notification | lapce-proxy | RPC | enable_volt | lapce-app/src/plugin.rs:536 | lapce-proxy/src/dispatch.rs:333 |
| notification | lapce-proxy | RPC | git_commit | lapce-app/src/source_control.rs:102 | lapce-proxy/src/dispatch.rs:338 |
| notification | lapce-proxy | RPC | git_checkout | lapce-app/src/window_tab.rs:1346 | lapce-proxy/src/dispatch.rs:354 |
| notification | lapce-proxy | RPC | git_discard_files_changes | lapce-app/src/window_tab.rs:1365 | lapce-proxy/src/dispatch.rs:362 |
| notification | lapce-proxy | RPC | git_init | lapce-app/src/window_tab.rs:1341 | lapce-proxy/src/dispatch.rs:381 |
| request | lapce-proxy | RPC | new_buffer | lapce-app/src/main_split.rs:664 | lapce-proxy/src/dispatch.rs:407 |
| request | lapce-proxy | RPC | buffer_head | lapce-app/src/doc.rs:1409 | lapce-proxy/src/dispatch.rs:424 |
| request | lapce-proxy | RPC | buffer_head | lapce-app/src/editor/diff.rs:84 | lapce-proxy/src/dispatch.rs:424 |
| request | lapce-proxy | RPC | global_search | lapce-app/src/global_search.rs:142 | lapce-proxy/src/dispatch.rs:446 |
| request | lapce-proxy | RPC | completion_resolve | lapce-app/src/editor.rs:1751 | lapce-proxy/src/dispatch.rs:488 |
| request | lapce-proxy | RPC | code_action_resolve | lapce-app/src/main_split.rs:2220 | lapce-proxy/src/dispatch.rs:1104 |
| request | lapce-proxy | RPC | get_hover | lapce-app/src/editor.rs:3034 | lapce-proxy/src/dispatch.rs:506 |
| request | lapce-proxy | RPC | git_get_remote_file_url | lapce-app/src/window_tab.rs:1488 | lapce-proxy/src/dispatch.rs:534 |
| request | lapce-proxy | RPC | get_references | lapce-app/src/editor.rs:1324 | lapce-proxy/src/dispatch.rs:521 |
| request | lapce-proxy | RPC | goto_implementation | lapce-app/src/editor.rs:1526 | lapce-proxy/src/dispatch.rs:1187 |
| request | lapce-proxy | RPC | get_definition | lapce-app/src/editor.rs:1297 | lapce-proxy/src/dispatch.rs:545 |
| request | lapce-proxy | RPC | show_call_hierarchy | lapce-app/src/editor.rs:1403 | lapce-proxy/src/dispatch.rs:585 |
| request | lapce-proxy | RPC | call_hierarchy_incoming | lapce-app/src/window_tab.rs:3020 | lapce-proxy/src/dispatch.rs:598 |
| request | lapce-proxy | RPC | get_inlay_hints | lapce-app/src/doc.rs:1089 | lapce-proxy/src/dispatch.rs:614 |
| request | lapce-proxy | RPC | get_inline_completions | lapce-app/src/editor.rs:1691 | lapce-proxy/src/dispatch.rs:628 |
| request | lapce-proxy | RPC | get_semantic_tokens | lapce-app/src/doc.rs:945 | lapce-proxy/src/dispatch.rs:646 |
| request | lapce-proxy | RPC | prepare_rename | lapce-app/src/editor.rs:2601 | lapce-proxy/src/dispatch.rs:740 |
| request | lapce-proxy | RPC | rename | lapce-app/src/rename.rs:143 | lapce-proxy/src/dispatch.rs:752 |
| request | lapce-proxy | RPC | get_code_actions | lapce-app/src/editor.rs:2282 | lapce-proxy/src/dispatch.rs:693 |
| request | lapce-proxy | RPC | get_code_lens | lapce-app/src/doc.rs:1018 | lapce-proxy/src/dispatch.rs:1146 |
| request | lapce-proxy | RPC | get_document_symbols | lapce-app/src/doc.rs:1058 | lapce-proxy/src/dispatch.rs:711 |
| request | lapce-proxy | RPC | get_workspace_symbols | lapce-app/src/palette.rs:875 | lapce-proxy/src/dispatch.rs:720 |
| request | lapce-proxy | RPC | get_document_formatting | lapce-app/src/doc.rs:798 | lapce-proxy/src/dispatch.rs:730 |
| request | lapce-proxy | RPC | get_open_files_content | lapce-proxy/src/plugin/catalog.rs:493 | lapce-proxy/src/dispatch.rs:809 |
| request | lapce-proxy | RPC | get_files | lapce-app/src/palette.rs:580 | lapce-proxy/src/dispatch.rs:769 |
| request | lapce-proxy | RPC | read_dir | lapce-app/src/file_explorer/data.rs:286 | lapce-proxy/src/dispatch.rs:823 |
| request | lapce-proxy | RPC | read_dir | lapce-app/src/palette.rs:504 | lapce-proxy/src/dispatch.rs:823 |
| request | lapce-proxy | RPC | save | lapce-app/src/doc.rs:1476 | lapce-proxy/src/dispatch.rs:875 |
| request | lapce-proxy | RPC | save_buffer_as | lapce-app/src/main_split.rs:2474 | lapce-proxy/src/dispatch.rs:894 |
| request | lapce-proxy | RPC | create_file | lapce-app/src/window_tab.rs:1819 | lapce-proxy/src/dispatch.rs:914 |
| request | lapce-proxy | RPC | create_directory | lapce-app/src/window_tab.rs:1817 | lapce-proxy/src/dispatch.rs:931 |
| request | lapce-proxy | RPC | trash_path | lapce-app/src/file_explorer/data.rs:170 | lapce-proxy/src/dispatch.rs:940 |
| request | lapce-proxy | RPC | duplicate_path | lapce-app/src/window_tab.rs:1840 | lapce-proxy/src/dispatch.rs:949 |
| request | lapce-proxy | RPC | rename_path | lapce-app/src/window_tab.rs:1781 | lapce-proxy/src/dispatch.rs:980 |
| request | lapce-proxy | RPC | test_create_at_path | lapce-app/src/window_tab.rs:1704 | lapce-proxy/src/dispatch.rs:1059 |
| request | lapce-proxy | RPC | dap_variable | lapce-app/src/debug.rs:391 | lapce-proxy/src/dispatch.rs:1122 |
| request | lapce-proxy | RPC | dap_get_scopes | lapce-app/src/terminal/panel.rs:815 | lapce-proxy/src/dispatch.rs:1134 |
| request | lapce-proxy | RPC | references_resolve | lapce-app/src/editor.rs:1479 | lapce-proxy/src/dispatch.rs:1203 |
| request | lapce-proxy | RPC | get_document_highlights | lapce-app/src/doc.rs:1652 | lapce-proxy/src/dispatch.rs:1227 |

## 11. Calls to external services

| kind | to | what | caller |
| --- | --- | --- | --- |
| https | github | GET of the latest or nightly lapce release metadata | lapce-app/src/update.rs:33 |
| https | github | download of the platform release asset | lapce-app/src/update.rs:75 |
| https | github | GET of the lapce/tree-sitter-grammars releases list | lapce-app/src/app/grammars.rs:14 |
| https | github | download of the grammar or query archive | lapce-app/src/app/grammars.rs:113 |
| https | github | download of the gzipped lapce-proxy for the remote's OS and architecture | lapce-app/src/proxy/remote.rs:353 |
| https | github | curl of the lapce-proxy release asset on the remote host (wget at line 87 as fallback) | extra/proxy.sh:83 |
| https | github | PowerShell WebClient download of the gzipped Windows lapce-proxy release asset | extra/proxy.ps1:31 |
| https | Lapce plugin registry | latest version of an installed plugin | lapce-app/src/plugin.rs:298 |
| https | Lapce plugin registry | download of a plugin icon | lapce-app/src/plugin.rs:433 |
| https | Lapce plugin registry | download of a plugin README | lapce-app/src/plugin.rs:460 |
| https | Lapce plugin registry | plugin search with query and offset | lapce-app/src/plugin.rs:474 |
| https | Lapce plugin registry | download URL of a plugin version | lapce-proxy/src/plugin/mod.rs:1585 |
| https | Lapce plugin registry | download of the plugin archive from the returned URL | lapce-proxy/src/plugin/mod.rs:1593 |
| process | SSH remote host | ssh command for version check, install script and the --proxy process | lapce-app/src/proxy/ssh.rs:52 |
| process | SSH remote host | scp upload of the proxy binary | lapce-app/src/proxy/ssh.rs:32 |
| process | WSL distribution | wsl command running the proxy in the distribution | lapce-app/src/proxy/wsl.rs:29 |
| process | Language servers | language server spawned with piped stdio | lapce-proxy/src/plugin/lsp.rs:445 |
| process | Debug adapters | debug adapter spawned with piped stdio | lapce-proxy/src/plugin/dap.rs:165 |
| library | wasmtime | plugin wasm module compiled and run with WASI | lapce-proxy/src/plugin/wasi.rs:423 |
| process | notify-send | desktop notification of a fatal error | lapce-app/src/app/logging.rs:140 |
| cli | github | gh release create with the built artifacts | .github/workflows/release.yml:373 |
| action | apple | notarization of Lapce-macos.dmg | .github/workflows/release.yml:294 |

## 12. Stores

| store | kind | declared_in | node_type | reads | writes |
| --- | --- | --- | --- | --- | --- |
| config_dir/settings.toml | filesystem | lapce-app/src/config.rs:566 | filesystem | lapce-app/src/config.rs:206, lapce-app/src/config.rs:951 | lapce-app/src/config.rs:975, lapce-app/src/config.rs:1016 |
| config_dir/keymaps.toml | filesystem | lapce-app/src/config.rs:582 | filesystem | lapce-app/src/keypress.rs:607 | lapce-app/src/keypress.rs:690 |
| workspace/.lapce/settings.toml | filesystem | lapce-app/src/config.rs:217 | filesystem | lapce-app/src/config.rs:217 |  |
| config_dir/db/app | json-file | lapce-app/src/db.rs:23 | filesystem | lapce-app/src/db.rs:312 | lapce-app/src/db.rs:286 |
| config_dir/db/window | json-file | lapce-app/src/db.rs:24 | filesystem | lapce-app/src/db.rs:326 | lapce-app/src/db.rs:354 |
| config_dir/db/workspaces/*/workspace_info | json-file | lapce-app/src/db.rs:25 | filesystem | lapce-app/src/db.rs:238 | lapce-app/src/db.rs:257 |
| config_dir/db/panel_orders | json-file | lapce-app/src/db.rs:27 | filesystem | lapce-app/src/db.rs:369 | lapce-app/src/db.rs:392 |
| config_dir/db/disabled_volts | json-file | lapce-app/src/db.rs:28 | filesystem | lapce-app/src/db.rs:121, lapce-app/src/db.rs:173 | lapce-app/src/db.rs:147, lapce-app/src/db.rs:164 |
| config_dir/db/recent_workspaces | json-file | lapce-app/src/db.rs:29 | filesystem | lapce-app/src/db.rs:180 | lapce-app/src/db.rs:218 |
| config_dir/db/workspaces/*/workspace_files/<document> | json-file | lapce-app/src/db.rs:26, lapce-app/src/db.rs:423 | filesystem | lapce-app/src/db.rs:436 | lapce-app/src/db.rs:423 |
| data_local_dir/local.sock | ipc-socket | lapce-core/src/directory.rs:146 | filesystem | lapce-app/src/app.rs:4206, lapce-proxy/src/lib.rs:176 | lapce-app/src/app.rs:4185, lapce-proxy/src/cli.rs:89 |
| data_local_dir/logs | filesystem | lapce-core/src/directory.rs:52 | filesystem |  | lapce-app/src/app/logging.rs:12 |
| data_local_dir/cache | filesystem | lapce-core/src/directory.rs:67 | filesystem | lapce-app/src/plugin.rs:428 | lapce-app/src/plugin.rs:440 |
| data_local_dir/proxy | filesystem | lapce-core/src/directory.rs:84 | filesystem | lapce-app/src/proxy/remote.rs:271 | lapce-app/src/proxy/remote.rs:268, lapce-app/src/proxy/remote.rs:355 |
| data_local_dir/themes | filesystem | lapce-core/src/directory.rs:99 | filesystem | lapce-app/src/config.rs:424 |  |
| data_local_dir/plugins/* | filesystem | lapce-core/src/directory.rs:115 | filesystem | lapce-proxy/src/plugin/wasi.rs:275, lapce-proxy/src/plugin/wasi.rs:369 | lapce-proxy/src/plugin/mod.rs:1620 |
| data_local_dir/grammars | filesystem | lapce-core/src/directory.rs:178 | filesystem | lapce-core/src/language.rs:1826 | lapce-app/src/app/grammars.rs:130, lapce-app/src/app/grammars.rs:137 |
| config_dir/queries | filesystem | lapce-core/src/directory.rs:163 | filesystem | lapce-core/src/language.rs:1871 | lapce-app/src/app/grammars.rs:130, lapce-app/src/app/grammars.rs:137 |
| data_local_dir/updates | filesystem | lapce-core/src/directory.rs:149 | filesystem | lapce-app/src/update.rs:115 | lapce-app/src/update.rs:79 |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| lapce-app/src/app/logging.rs:36, lapce-app/src/app.rs:3866 | LAPCE_LOG | lapce-app/src/app/logging.rs:36 |
| lapce-app/src/proxy/ssh.rs:61 | LAPCE_DEBUG | lapce-app/src/proxy/ssh.rs:61 |
| lapce-app/src/app.rs:4116 | SHELL | lapce-app/src/app.rs:4116 |
| lapce-app/src/app.rs:332 | WSL_DISTRO_NAME | lapce-app/src/app.rs:332 |
| lapce-app/src/app.rs:335 | WSL_INTEROP | lapce-app/src/app.rs:335 |
| lapce-proxy/src/lib.rs:193 | https_proxy | lapce-proxy/src/lib.rs:193 |
| lapce-proxy/src/lib.rs:145 | PATH | lapce-proxy/src/lib.rs:145 |
| lapce-core/build.rs:52, docker-bake.hcl:13, .github/workflows/release.yml:57 | RELEASE_TAG_NAME | lapce-core/build.rs:52 |
| lapce-core/build.rs:44, lapce-core/Cargo.toml:37 | CARGO_FEATURE_DISTRIBUTION | lapce-core/build.rs:44 |
| build.rs:5 | CARGO_CFG_TARGET_OS | build.rs:5 |
| defaults/settings.toml, lapce-app/src/config.rs:45 | settings | lapce-app/src/config.rs:132 |
| defaults/keymaps-common.toml, defaults/keymaps-macos.toml, defaults/keymaps-nonmacos.toml | keymaps | lapce-app/src/keypress/loader.rs |
| defaults/dark-theme.toml, defaults/light-theme.toml, defaults/icon-theme.toml, lapce-app/src/config.rs:46 | themes | lapce-app/src/config.rs:132 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | port | surface | needs | note | in_daodan | whole_system | runner | scope | configured_in | before | evidence | shell | also_in | env | from_docs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | lapce | Desktop editor |  | . | cargo, run, --profile, fastdev, --bin, lapce | project | dichiarato | Cargo.toml:144 | cargo run --profile fastdev --bin lapce | Builds Lapce's own crates in dev mode and its dependencies optimised, then launches the desktop editor. |  | desktop | `{"tools": [{"name": "cargo", "at": "Cargo.toml:1"}]}` | Written in a comment of the root manifest above [profile.fastdev] (Cargo.toml:148). A local workspace runs the proxy in a thread of the editor (lapce-app/src/proxy.rs:80); the editor listens on no TCP port, only on the single-instance local socket (lapce-core/src/directory.rs:146). | not measured |  |  |  |  |  |  |  |  |  |  |
| starts | lapce | Desktop editor |  | . | cargo, run | convention | dichiarato | Cargo.toml:2 | = "lapce" | Builds and launches the desktop editor, the root package's default-run binary lapce. |  | desktop | `{"tools": [{"name": "cargo", "at": "Cargo.toml:1"}]}` | default-run = "lapce" at Cargo.toml:8 picks the editor among the root package's two binaries (Cargo.toml:19 and Cargo.toml:23). | not measured |  |  |  |  |  |  |  |  |  |  |
| starts | lapce-app | Desktop editor |  | . | cargo, run, -p, lapce-app | convention | dichiarato | lapce-app/Cargo.toml:2 | = "lapce-app" | Builds and launches the editor from the lapce-app member, whose only binary is the auto-discovered src/bin/lapce.rs. |  | desktop | `{"tools": [{"name": "cargo", "at": "lapce-app/Cargo.toml:1"}]}` | The same file lapce-app/src/bin/lapce.rs is also the [[bin]] lapce of the root package (Cargo.toml:19). | not measured |  |  |  |  |  |  |  |  |  |  |
| tests |  |  |  | . | cargo, test, --profile, ci, --doc, --workspace | ci | dichiarato | .github/workflows/ci.yml:74 | cargo test --profile ci --doc --workspace | Runs only the documentation tests of the four workspace members on Ubuntu, macOS and Windows. |  |  | `{"tools": [{"name": "rust", "at": ".github/workflows/ci.yml:47"}], "files": [{"name": "Cargo.lock", "at": ".github/workflows/ci.yml:53"}]}` | --doc skips the 46 #[test] functions; CI runs no unit test. The ci profile is declared in .cargo/config.toml:5 (inherits dev, opt-level 0). The make ubuntu-deps step runs only on Ubuntu (ci.yml:42). | not measured | yes | cargo test | unit | .cargo/config.toml:5 | `[{"root": ".", "argv": ["sudo", "make", "ubuntu-deps"], "declared_in": ".github/workflows/ci.yml:43"}, {"root": ".", "argv": ["cargo", "fetch", "--locked"], "declared_in": ".github/workflows/ci.yml:53"}, {"root": ".", "argv": ["cargo", "build", "--profile", "ci", "--frozen"], "declared_in": ".github/workflows/ci.yml:56"}]` |  |  |  |  |  |
| tests | lapce-app |  |  | . | cargo, test, -p, lapce-app | convention | dichiarato | lapce-app/Cargo.toml:2 | = "lapce-app" | Runs the 18 unit tests of the editor crate (themes, icon themes, debug, key conditions, keymap loader, snippets). |  |  | `{"tools": [{"name": "cargo", "at": "lapce-app/Cargo.toml:1"}]}` |  | not measured |  | cargo test | unit |  |  | lapce-app/src/config/icon_theme.rs:60, lapce-app/src/snippet.rs:284, lapce-app/src/keypress/condition.rs:79 |  |  |  |  |
| tests | lapce-core |  |  | . | cargo, test, -p, lapce-core | convention | dichiarato | lapce-core/Cargo.toml:2 | = "lapce-core" | Runs the 13 unit tests of the core library (encoding, languages, lens, syntax). |  |  | `{"tools": [{"name": "cargo", "at": "lapce-core/Cargo.toml:1"}]}` |  | not measured |  | cargo test | unit |  |  | lapce-core/src/language.rs:2106, lapce-core/src/encoding.rs:99, lapce-core/src/syntax/mod.rs:1245 |  |  |  |  |
| tests | lapce-proxy |  |  | . | cargo, test, -p, lapce-proxy | convention | dichiarato | lapce-proxy/Cargo.toml:2 | = "lapce-proxy" | Runs the 12 unit tests of the proxy (command-line path parsing and WASI plugin helpers). |  |  | `{"tools": [{"name": "cargo", "at": "lapce-proxy/Cargo.toml:1"}]}` |  | not measured |  | cargo test | unit |  |  | lapce-proxy/src/cli.rs:94, lapce-proxy/src/plugin/wasi.rs:2 |  |  |  |  |
| tests | lapce-rpc |  |  | . | cargo, test, -p, lapce-rpc | convention | dichiarato | lapce-rpc/Cargo.toml:2 | = "lapce-rpc" | Runs the 3 unit tests of the RPC data formats crate. |  |  | `{"tools": [{"name": "cargo", "at": "lapce-rpc/Cargo.toml:1"}]}` |  | not measured |  | cargo test | unit |  |  | lapce-rpc/src/plugin.rs:144 |  |  |  |  |
| builds | lapce |  |  | . | cargo, build, --profile, ci, --frozen | ci | dichiarato | .github/workflows/ci.yml:56 | cargo build --profile ci --frozen | Builds the root package's lapce and lapce-proxy binaries with the ci profile on Ubuntu, macOS and Windows and uploads target/ci/lapce*. |  |  | `{"files": [{"name": "Cargo.lock", "at": ".github/workflows/ci.yml:53"}]}` |  | not measured |  |  |  | .cargo/config.toml:5 | `[{"root": ".", "argv": ["sudo", "make", "ubuntu-deps"], "declared_in": ".github/workflows/ci.yml:43"}, {"root": ".", "argv": ["cargo", "fetch", "--locked"], "declared_in": ".github/workflows/ci.yml:53"}]` |  |  |  |  |  |
| builds | lapce |  |  | . | cargo, build, --profile, ci, --frozen, --features, lapce-app/portable | ci | dichiarato | .github/workflows/ci.yml:67 | --features lapce-app/portable | Builds the portable variant on Windows only (ci.yml:66), which keeps configuration next to the executable. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | lapce |  |  | . | cargo, build, --frozen, --profile, release-lto | ci | dichiarato | .github/workflows/release.yml:73 | cargo build --frozen --profile release-lto | Builds the Windows release binaries with link-time optimisation in the release workflow. |  |  | `{"env": [{"name": "RELEASE_TAG_NAME", "at": ".github/workflows/release.yml:57"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | lapce |  |  | . | candle.exe, -arch, "x64", -ext, WixUIExtension, -ext, WixUtilExtension, -out, "./lapce.wixobj", "extra/windows/wix/lapce.wxs" | ci | dichiarato | .github/workflows/release.yml:77 | candle.exe -arch "x64" | Compiles the WiX installer source into lapce.wixobj. |  |  | `{"files": [{"name": "extra/windows/wix/lapce.wxs", "at": ".github/workflows/release.yml:78"}], "tools": [{"name": "WiX Toolset", "at": ".github/workflows/release.yml:77"}]}` |  | not measured |  |  |  |  |  |  | yes |  |  |  |
| builds | lapce |  |  | . | light.exe, -ext, WixUIExtension, -ext, WixUtilExtension, -out, "./Lapce-windows.msi", -sice:ICE61, -sice:ICE91, "./lapce.wixobj" | ci | dichiarato | .github/workflows/release.yml:80 | light.exe -ext WixUIExtension | Links lapce.wixobj into the Lapce-windows.msi installer. |  |  |  |  | not measured |  |  |  |  |  |  | yes |  |  |  |
| builds | lapce |  |  | . | cargo, build, --profile, release-lto, --features, lapce-app/portable | ci | dichiarato | .github/workflows/release.yml:87 | cargo build --profile release-lto --features lapce-app/portable | Builds the portable Windows release, then zipped by Compress-Archive (release.yml:88). |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | lapce |  |  | . | docker, buildx, bake, --pull, ubuntu-focal-binary | ci | dichiarato | .github/workflows/release.yml:121 | docker buildx bake --pull ubuntu-focal-binary | Builds the generic Linux lapce binaries (amd64 and arm64) in the Ubuntu builder container and packs them as tarballs. |  |  | `{"tools": [{"name": "docker buildx", "at": ".github/workflows/release.yml:120"}], "files": [{"name": "docker-bake.hcl", "at": "docker-bake.hcl:42"}], "env": [{"name": "RELEASE_TAG_NAME", "at": "docker-bake.hcl:13"}]}` |  | not measured |  |  |  |  | `[{"root": ".", "argv": ["docker", "buildx", "create", "--driver=docker-container", "--use"], "declared_in": ".github/workflows/release.yml:120"}]` |  |  |  |  |  |
| builds | lapce |  |  | . | docker, buildx, bake, --pull, ${{, matrix.os-name, }}-${{, matrix.os-version, }}-package | ci | dichiarato | .github/workflows/release.yml:180 | }}-package | Builds the .deb packages for Debian bookworm and bullseye and Ubuntu jammy, noble and plucky (release.yml:164, targeting lapce-app), and the .rpm packages for Fedora 42 and 43 (release.yml:201, targeting root bin lapce). |  |  | `{"files": [{"name": "docker-bake.hcl", "at": "docker-bake.hcl:61"}], "env": [{"name": "RELEASE_TAG_NAME", "at": ".github/workflows/release.yml:156"}]}` |  | not measured |  |  |  |  |  |  | yes | .github/workflows/release.yml:211 |  |  |
| builds | lapce |  |  | . | docker, buildx, bake, --pull, ${{, matrix.os-name, }}-${{, matrix.os-version, }} | ci | dichiarato | .github/workflows/release.yml:242 | docker buildx bake --pull | Builds the statically linked lapce-proxy for Linux in the Alpine container (matrix at release.yml:231). |  |  | `{"files": [{"name": "docker-bake.hcl", "at": "docker-bake.hcl:214"}], "env": [{"name": "RELEASE_TAG_NAME", "at": ".github/workflows/release.yml:224"}]}` |  | not measured |  |  |  |  |  |  | yes |  |  |  |
| builds | lapce |  |  | . | make, dmg-universal | ci | dichiarato | .github/workflows/release.yml:282 | make dmg-universal | Builds, signs and packs the universal macOS Lapce.dmg in the release workflow. |  |  | `{"env": [{"name": "MACOS_CERTIFICATE", "at": ".github/workflows/release.yml:275"}, {"name": "MACOS_CERTIFICATE_PWD", "at": ".github/workflows/release.yml:276"}]}` | The signing certificate is imported by Apple-Actions/import-codesign-certs (release.yml:273) before the Makefile signs with its own CODESIGN_IDENTITY (Makefile:48). | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | lapce |  |  | . | cargo, build, --profile, fastdev | project | dichiarato | Cargo.toml:143 | cargo build --profile fastdev | Builds Lapce's own crates in dev mode and its dependencies optimised using the fastdev profile. |  |  | `{"tools": [{"name": "cargo", "at": "Cargo.toml:1"}]}` | Written in a comment of the root manifest above [profile.fastdev] (Cargo.toml:148). | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | lapce |  |  | . | make, binary | project | dichiarato | Makefile:39 | binary: $(TARGET)-native | Builds a native macOS release binary of lapce. |  |  | `{"tools": [{"name": "lipo", "at": "Makefile:43"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | lapce |  | Makefile | . | cargo, build, --profile, release-lto | project | dichiarato | Makefile:42 | MACOSX_DEPLOYMENT_TARGET="10.11" cargo build --profile release-lto | Compiles the native macOS release binaries for make binary. |  |  |  |  | not measured |  |  |  |  |  |  |  |  | `{"MACOSX_DEPLOYMENT_TARGET": "10.11"}` |  |
| builds | lapce |  |  | . | make, binary-universal | project | dichiarato | Makefile:40 | binary-universal: $(TARGET)-universal | Builds x86_64 and aarch64 macOS binaries, joins them with lipo and signs the result. |  |  | `{"tools": [{"name": "lipo", "at": "Makefile:47"}, {"name": "codesign", "at": "Makefile:48"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | lapce |  | Makefile | . | cargo, build, --profile, release-lto, --target=x86_64-apple-darwin | project | dichiarato | Makefile:45 | --target=x86_64-apple-darwin | Compiles the Intel macOS release binaries for the universal build. |  |  |  |  | not measured |  |  |  |  |  |  |  |  | `{"MACOSX_DEPLOYMENT_TARGET": "10.11"}` |  |
| builds | lapce |  | Makefile | . | cargo, build, --profile, release-lto, --target=aarch64-apple-darwin | project | dichiarato | Makefile:46 | --target=aarch64-apple-darwin | Compiles the Apple silicon macOS release binaries for the universal build. |  |  |  |  | not measured |  |  |  |  |  |  |  |  | `{"MACOSX_DEPLOYMENT_TARGET": "10.11"}` |  |
| builds | lapce |  |  | . | make, app | project | dichiarato | Makefile:50 | app: $(APP_NAME)-native | Creates a signed native Lapce.app bundle from the template in extra/macos. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | lapce |  |  | . | make, app-universal | project | dichiarato | Makefile:51 | app-universal: $(APP_NAME)-universal | Creates a signed universal Lapce.app bundle from the template in extra/macos. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | lapce |  |  | . | make, dmg | project | dichiarato | Makefile:63 | dmg: $(DMG_NAME)-native | Packs the native Lapce.app into a signed Lapce.dmg disk image. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | lapce |  |  | . | make, dmg-universal | project | dichiarato | Makefile:64 | dmg-universal: $(DMG_NAME)-universal | Packs the universal Lapce.app into a signed Lapce.dmg disk image. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | lapce |  | Makefile | . | hdiutil, create, $(DMG_DIR)/$(DMG_NAME), -volname, "Lapce", -fs, HFS+, -srcfolder, $(APP_DIR), -ov, -format, UDZO | project | dichiarato | Makefile:68 | @hdiutil create $(DMG_DIR)/$(DMG_NAME) | Creates the compressed disk image for the dmg targets. |  |  |  |  | not measured |  |  |  |  |  |  | yes |  |  |  |
| builds | lapce-app |  | extra/linux/docker/ubuntu/Dockerfile | extra/linux/docker/ubuntu | xx-cargo, build, --frozen, --package, lapce-app, --profile, release-lto, --no-default-features | project | dichiarato | extra/linux/docker/ubuntu/Dockerfile:125 | xx-cargo build | Cross-compiles the editor binary of lapce-app without the updater and vendored fonts in the Ubuntu builder image. |  |  | `{"env": [{"name": "RELEASE_TAG_NAME", "at": "docker-bake.hcl:21"}]}` | Runs with image WORKDIR /source (Dockerfile:53) on build context '.' (docker-bake.hcl:16). | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | lapce-app |  | extra/linux/docker/debian/Dockerfile | extra/linux/docker/debian | xx-cargo, build, --frozen, --package, lapce-app, --profile, release-lto, --no-default-features | project | dichiarato | extra/linux/docker/debian/Dockerfile:100 | xx-cargo build | Cross-compiles the editor binary of lapce-app without default features in the Debian builder image. |  |  |  | Runs with image WORKDIR /source (Dockerfile:28) on build context '.' (docker-bake.hcl:16). | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | lapce |  | extra/linux/docker/fedora/Dockerfile | extra/linux/docker/fedora | xx-cargo, build, --profile, release-lto, --bin, lapce, --frozen | project | dichiarato | extra/linux/docker/fedora/Dockerfile:143 | xx-cargo build --profile release-lto --bin lapce --frozen | Cross-compiles the lapce binary in the %build section of the RPM spec that the Fedora Dockerfile writes (Dockerfile:123). |  |  |  | Runs with image WORKDIR /source (Dockerfile:40) on build context '.' (docker-bake.hcl:16). With no --package, --bin lapce selects the root package's [[bin]], so this build keeps default features, unlike the deb builds. | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | lapce |  | extra/linux/docker/alpine/Dockerfile | extra/linux/docker/alpine | xx-cargo, build, --verbose, --frozen, --bin, lapce-proxy, --profile, release-lto, --no-default-features | project | dichiarato | extra/linux/docker/alpine/Dockerfile:104 | xx-cargo build | Cross-compiles the lapce-proxy binary against musl in the Alpine builder image. |  |  |  | Runs with image WORKDIR /source (Dockerfile:29) on build context '.' (docker-bake.hcl:16). | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | lapce-app |  | extra/linux/docker/ubuntu/Dockerfile | extra/linux/docker/ubuntu | dpkg-deb, --root-owner-group, --build, ., "${OUTPUT_DIR}"/"${PACKAGE_NAME}.${ID}.${VERSION_CODENAME}.${_PACKAGE_ARCHITECTURE}.deb" | project | dichiarato | extra/linux/docker/ubuntu/Dockerfile:206 | dpkg-deb --root-owner-group --build . | Packs the built editor, desktop file, metainfo and icon into a .deb package. |  |  |  | Runs in the package-prepare / build stage with image WORKDIR /output (ubuntu/Dockerfile:149, debian/Dockerfile:114). | not measured |  |  |  |  |  |  | yes | extra/linux/docker/debian/Dockerfile:170 |  |  |
| builds | lapce |  | extra/linux/docker/fedora/Dockerfile | extra/linux/docker/fedora | /usr/bin/rpmbuild, --build-in-place, --noclean, --noprep, -bb, --rmspec, lapce.spec, --verbose, -D, 'debug_package %{nil}' | project | dichiarato | extra/linux/docker/fedora/Dockerfile:165 | /usr/bin/rpmbuild --build-in-place | Builds the .rpm package from the spec written at Dockerfile:123, which overwrites the repository's lapce.spec in the build context. |  |  |  | Runs with image WORKDIR /source (Dockerfile:40) on build context '.' (docker-bake.hcl:16). | not measured |  |  |  |  |  |  | yes |  |  |  |
| builds | lapce-app |  | lapce.spec | . | cargo, build, --profile, release-lto, --package, lapce-app, --frozen | project | dichiarato | lapce.spec:22 | cargo build --profile release-lto --package lapce-app --frozen | Builds the editor in the %build section of the repository's RPM spec. |  |  |  | No workflow, Makefile or Dockerfile of the repository uses this file; the Fedora Dockerfile writes its own lapce.spec. | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | lapce |  |  | . | cargo, install, --path, ., --bin, lapce, --profile, release-lto, --locked | project | dichiarato | docs/building-from-source.md:33 | cargo install --path . --bin lapce --profile release-lto --locked | Builds the editor with link-time optimisation and installs it into $HOME/.cargo/bin. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  | yes |
| builds | lapce |  |  | . | docker, buildx, bake, ubuntu | project | dichiarato | docs/building-from-source.md:43 | RELEASE_TAG_NAME=nightly docker buildx bake ubuntu | Builds the Ubuntu packages of every Ubuntu version of the bake matrix in containers. |  |  |  |  | not measured |  |  |  | docker-bake.hcl:119 |  |  |  |  | `{"RELEASE_TAG_NAME": "nightly"}` | yes |
| builds | lapce |  |  | . | docker, buildx, bake, ubuntu-focal | project | dichiarato | docs/building-from-source.md:44 | RELEASE_TAG_NAME=nightly docker buildx bake ubuntu-focal | Builds only the Ubuntu Focal package in a container. |  |  |  |  | not measured |  |  |  | docker-bake.hcl:119 |  |  |  |  | `{"RELEASE_TAG_NAME": "nightly"}` | yes |
| prepares | lapce |  |  | . | sudo, make, ubuntu-deps | ci | dichiarato | .github/workflows/ci.yml:43 | sudo make ubuntu-deps | Installs the native Linux build libraries on the Ubuntu CI runners. |  |  |  |  | not measured |  |  |  |  |  |  |  | .github/workflows/ci.yml:110 |  |  |
| prepares | lapce |  |  | . | make, ubuntu-deps | project | dichiarato | Makefile:35 | ubuntu-deps: | Installs clang, xkbcommon, Vulkan, GTK 3, Wayland, X.org and XCB development packages with apt-get (Makefile:36-37). |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | lapce |  | Makefile | . | apt-get, install, -y, clang, libxkbcommon-x11-dev, pkg-config, libvulkan-dev, libgtk-3-dev, libwayland-dev, xorg-dev, libxcb-shape0-dev, libxcb-xfixes0-dev | project | dichiarato | Makefile:37 | apt-get install -y clang libxkbcommon-x11-dev | Installs the native libraries the editor links against on Ubuntu. |  |  |  |  | not measured |  |  |  |  | `[{"root": ".", "argv": ["apt-get", "update", "-y"], "declared_in": "Makefile:36"}]` |  |  |  |  |  |
| prepares | lapce |  |  | . | cargo, fetch, --locked | ci | dichiarato | .github/workflows/ci.yml:53 | cargo fetch --locked | Downloads every locked crate and git dependency before the frozen builds. |  |  |  |  | not measured |  |  |  |  |  |  |  | .github/workflows/ci.yml:116, .github/workflows/release.yml:70, .github/workflows/release.yml:136, .github/workflows/release.yml:279 |  |  |
| prepares | lapce |  | extra/linux/docker/ubuntu/Dockerfile | extra/linux/docker/ubuntu | cargo, fetch, --locked | project | dichiarato | extra/linux/docker/ubuntu/Dockerfile:68 | cargo fetch --locked | Downloads the locked crates in the build-prep stage of the Linux builder images. |  |  |  | Runs with image WORKDIR /source (ubuntu/Dockerfile:53, debian/Dockerfile:28, fedora/Dockerfile:40) on build context '.' (docker-bake.hcl:16). | not measured |  |  |  |  |  |  |  | extra/linux/docker/debian/Dockerfile:43, extra/linux/docker/fedora/Dockerfile:58 |  |  |
| prepares | lapce |  | lapce.spec | . | cargo, fetch, --locked | project | dichiarato | lapce.spec:19 | cargo fetch --locked | Downloads the locked crates in the %prep section of the repository's RPM spec. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | lapce |  | extra/linux/docker/alpine/Dockerfile | extra/linux/docker/alpine | xx-cargo, fetch, --locked | project | dichiarato | extra/linux/docker/alpine/Dockerfile:44 | xx-cargo fetch --locked | Downloads the locked crates for the target platform in the Alpine builder image. |  |  |  | Runs with image WORKDIR /source (Dockerfile:29) on build context '.' (docker-bake.hcl:16). | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | lapce |  |  | . | cargo, vendor, --frozen, >, ./vendor-config.toml | ci | dichiarato | .github/workflows/release.yml:140 | cargo vendor --frozen > ./vendor-config.toml | Vendors every dependency into ./vendor and packs it as vendor.tar.gz for offline builds of the release. |  |  |  |  | not measured |  |  |  |  | `[{"root": ".", "argv": ["cargo", "fetch", "--locked"], "declared_in": ".github/workflows/release.yml:136"}]` |  | yes |  |  |  |
| prepares | lapce |  |  | . | sudo, apt, install, clang, libxkbcommon-x11-dev, pkg-config, libvulkan-dev, libwayland-dev, xorg-dev, libxcb-shape0-dev, libxcb-xfixes0-dev | project | dichiarato | docs/building-from-source.md:11 | sudo apt install clang libxkbcommon-x11-dev | Installs the native build dependencies on Ubuntu before building from source. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  | yes |
| prepares | lapce |  |  | . | sudo, dnf, install, clang, libxkbcommon-x11-devel, libxcb-devel, vulkan-loader-devel, wayland-devel, openssl-devel, pkgconf | project | dichiarato | docs/building-from-source.md:15 | sudo dnf install clang libxkbcommon-x11-devel | Installs the native build dependencies on Fedora before building from source. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  | yes |
| prepares | lapce |  |  | . | sudo, xbps-install, -S, base-devel, clang, libxkbcommon-devel, vulkan-loader, wayland-devel | project | dichiarato | docs/building-from-source.md:19 | sudo xbps-install -S base-devel clang | Installs the native build dependencies on Void Linux before building from source. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  | yes |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | whole_system | port | surface | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  | Desktop editor | . | cargo, run, --bin, lapce | proposal | proposto | Starts the desktop editor together with its in-process proxy. | For a local workspace the editor creates the proxy's Dispatcher and runs its mainloop in its own process, so starting the editor starts the whole system; only SSH and WSL workspaces start a separate lapce-proxy --proxy. | yes |  | desktop | Cargo.toml:8, Cargo.toml:19, lapce-app/src/proxy.rs:80, lapce-app/src/proxy.rs:82 | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LAPCE_LOG | Tracing target filter for console output; the editor sets it on the child it spawns at lapce-app/src/app.rs:3866. | no | lapce-app | starts | lapce-app/src/app/logging.rs:36 | no | console log filter |  |  |
| LAPCE_DEBUG | When not empty, adds -v to the ssh commands of remote workspaces. | no | lapce-app | starts | lapce-app/src/proxy/ssh.rs:61 | no | verbose ssh output |  |  |
| SHELL | Shell whose environment the editor loads on non-Windows systems; without it the error is logged and start-up goes on. | no | lapce-app | starts | lapce-app/src/app.rs:4116 | no | loading the login shell environment |  |  |
| WSL_DISTRO_NAME | On Windows, a non-empty value makes a workspace path a WSL remote workspace. | no | lapce-app | starts | lapce-app/src/app.rs:332 | no |  |  |  |
| WSL_INTEROP | On Windows, a non-empty value also marks the workspace as a WSL remote workspace. | no | lapce-app | starts | lapce-app/src/app.rs:335 | no |  |  |  |
| https_proxy | Proxy used by get_url for updates, grammars, plugins and proxy downloads. | no | lapce-proxy | starts | lapce-proxy/src/lib.rs:193 | no | HTTP proxy for downloads |  |  |
| PATH | Search path that the proxy extends with its own executable's folder (lib.rs:156) so the lapce command is found; if unset, register_lapce_path logs the error (lib.rs:132-134) and mainloop goes on. | no | lapce-proxy | starts | lapce-proxy/src/lib.rs:145 | no | registering the lapce binary folder on PATH |  |  |
| RELEASE_TAG_NAME | Release tag read by the core build script; a plain cargo build goes on with an empty value, while the docs call it required for the Docker Bake builds. | no | lapce-core | builds, release | lapce-core/build.rs:52, docker-bake.hcl:21 | no | release name and version baked into the binary |  | `[{"where": "ci", "at": ".github/workflows/release.yml:57", "how": "reference"}, {"where": "ci", "at": ".github/workflows/release.yml:113", "how": "reference"}, {"where": "ci", "at": ".github/workflows/release.yml:156", "how": "reference"}, {"where": "ci", "at": ".github/workflows/release.yml:193", "how": "reference"}, {"where": "ci", "at": ".github/workflows/release.yml:224", "how": "reference"}, {"where": "ci", "at": ".github/workflows/release.yml:260", "how": "reference"}, {"where": "docs", "at": "docs/building-from-source.md:43", "how": "literal"}]` |
| CARGO_FEATURE_DISTRIBUTION | Set by Cargo when lapce-core's distribution feature (lapce-core/Cargo.toml:37) is on. | no | lapce-core | builds | lapce-core/build.rs:44 | no | distribution build metadata |  |  |
| CARGO_CFG_TARGET_OS | Set by Cargo for build scripts; on windows the root build script embeds the icon with winresource. | no | lapce | builds | build.rs:5 | no |  |  |  |
| OUT_DIR | Set by Cargo; the core build script writes its generated metadata there. | no | lapce-core | builds | lapce-core/build.rs:23 | yes |  |  |  |
| CARGO_MANIFEST_DIR | Set by Cargo; lapce-core/build.rs uses it to discover the git repository and lapce-app uses it to embed fonts and icons. | no | lapce-core, lapce-app | builds | lapce-core/build.rs:83, lapce-app/src/app.rs:3805 | no |  |  |  |
| CARGO_PKG_VERSION | Set by Cargo from package.version; baked into build metadata and nightly release version strings. | no | lapce-core, lapce-app | builds | lapce-core/build.rs:41, lapce-app/src/update.rs:42 | yes |  |  |  |
| CARGO_TERM_COLOR | Forces coloured Cargo output in the CI and release workflows. | no | lapce | builds, tests, prepares, release | .github/workflows/ci.yml:21, .github/workflows/release.yml:25 | no |  |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:21", "how": "literal"}, {"where": "ci", "at": ".github/workflows/release.yml:25", "how": "literal"}]` |
| CARGO_REGISTRIES_CRATES_IO_PROTOCOL | Selects the sparse crates.io index protocol for Cargo in CI and Linux Docker builds. | no | lapce | prepares, builds, tests | .github/workflows/ci.yml:22, extra/linux/docker/alpine/Dockerfile:34, extra/linux/docker/debian/Dockerfile:33, extra/linux/docker/fedora/Dockerfile:44 | no |  |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:22", "how": "literal"}, {"where": "dockerfile", "at": "extra/linux/docker/alpine/Dockerfile:34", "how": "literal"}, {"where": "dockerfile", "at": "extra/linux/docker/debian/Dockerfile:33", "how": "literal"}, {"where": "dockerfile", "at": "extra/linux/docker/fedora/Dockerfile:44", "how": "literal"}]` |
| MACOSX_DEPLOYMENT_TARGET | Minimum macOS deployment target (10.11) passed to Cargo release-lto builds in the Makefile. | no | lapce | builds | Makefile:42, Makefile:45, Makefile:46 | no |  |  | `[{"where": "script", "at": "Makefile:42", "how": "literal"}, {"where": "script", "at": "Makefile:45", "how": "literal"}, {"where": "script", "at": "Makefile:46", "how": "literal"}]` |
| GITHUB_TOKEN | Workflow-level GitHub token of the release workflow. | yes |  | release | .github/workflows/release.yml:24 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:24", "how": "secret"}]` |
| GH_TOKEN | Token the gh command uses to delete the old nightly and create the GitHub release. | yes |  | release | .github/workflows/release.yml:373 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:327", "how": "secret"}]` |
| GH_REPO | Repository the gh command publishes the release to. | no |  | release | .github/workflows/release.yml:373 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:326", "how": "reference"}]` |
| TAG_NAME | Tag of the published release: the dispatch input, pushed tag, or nightly on the schedule. | no |  | release | .github/workflows/release.yml:51, .github/workflows/release.yml:373 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:40", "how": "reference"}, {"where": "ci", "at": ".github/workflows/release.yml:43", "how": "reference"}, {"where": "ci", "at": ".github/workflows/release.yml:48", "how": "reference"}, {"where": "ci", "at": ".github/workflows/release.yml:338", "how": "reference"}, {"where": "ci", "at": ".github/workflows/release.yml:341", "how": "literal"}, {"where": "ci", "at": ".github/workflows/release.yml:346", "how": "reference"}]` |
| PRERELEASE | Passes --prerelease to gh release create for nightly builds and empty for stable releases. | no |  | release | .github/workflows/release.yml:373 | no |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:352", "how": "literal"}, {"where": "ci", "at": ".github/workflows/release.yml:365", "how": "empty"}]` |
| DEBUG | Enables GitHub CLI API debug logging (DEBUG=api) during gh release create. | no |  | release | .github/workflows/release.yml:373 | no |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:371", "how": "literal"}]` |
| NOTARIZE_USERNAME | Apple account name for notarizing the macOS disk image. | yes |  | release | .github/workflows/release.yml:297 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:262", "how": "secret"}]` |
| NOTARIZE_PASSWORD | Apple app-specific password for notarizing the macOS disk image. | yes |  | release | .github/workflows/release.yml:298 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:263", "how": "secret"}]` |
| MACOS_CERTIFICATE | Base64 PKCS#12 signing certificate imported into the macOS keychain before make dmg-universal. | yes |  | release | .github/workflows/release.yml:275 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:275", "how": "secret"}]` |
| MACOS_CERTIFICATE_PWD | Password of the macOS signing certificate. | yes |  | release | .github/workflows/release.yml:276 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:276", "how": "secret"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Repository documentation and metadata (README.md, CHANGELOG.md, CONTRIBUTING.md, LICENSE, docs/, .github/ISSUE_TEMPLATE, .github/dependabot.yml, .rustfmt.toml, .taplo.toml, extra/images, extra/schemas) | Documentation, templates and editor schemas, not part of a runtime flow; owned by the Lapce node only |
| Plugin-run processes and network access: the PSP ExecuteProcess request runs any program a plugin names, and WASI plugins get experimental HTTP to every host | Targets are chosen by third-party plugins at run time (lapce-proxy/src/plugin/psp.rs:977, lapce-proxy/src/plugin/wasi.rs:431), not by this repository |
| Opening links and running commands on the host (about links, web links, notify-send error notifications, run-in-terminal programs) | Hand-offs to the operating system's browser, notification daemon and shell rather than flows of the product |
| The devcontainer image ghcr.io/lapce/lapdev-devcontainer-lapce with VNC on port 6080 | Image built outside this repository; .devcontainer/devcontainer.json only names it |
| The proxy's own local socket listener (lapce-proxy/src/lib.rs:162) and the lapce-proxy binary without --proxy handing paths to a running editor | Same OpenPaths handoff as the editor's single-instance flow, not drawn twice |

### Of the graph

| what | why |
| --- | --- |
| Proxy messages declared without an editor caller: ProxyNotification lsp_cancel, signature_help, git_discard_workspace_changes and dap_disconnect; ProxyRequest get_type_definition, lsp_folding_range (caller commented out at lapce-app/src/doc.rs:1180), get_code_lens_resolve, get_selection_range, get_signature (no client method, empty arm at lapce-proxy/src/dispatch.rs:520) | Listed in entry_points.route with their handlers; routes joins only the call sites found in lapce-app (and the proxy's own callers of open_paths, open_file_changed and get_open_files_content) |
| CoreNotification variants SignatureHelpResponse, LspCancel, HomeDir, VoltInstalling and VoltRemoving have no arm in handle_core_notification | The editor ignores them; entry_points.event lists only the handled variants |
| Plugin Server Protocol messages between WASI plugins and the proxy (ExecuteProcess, RegisterDebuggerType, StartLspServer, SendLspNotification, SendLspRequest in lapce-proxy/src/plugin/psp.rs) | Defined by the psp-types git dependency, not by lapce-rpc; only the proxy-side handlers are in this repository |
| Doc tests run by CI (cargo test --doc --workspace) | Code blocks in doc comments exist in lapce-proxy/src/plugin/wasi.rs and lapce-rpc/src/file.rs; how many compile as tests was not established without running them |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | The editor has no login of its own | Remote workspaces authenticate through the system ssh client (lapce-app/src/proxy/ssh.rs:52) and the plugin registry is read anonymously (lapce-app/src/plugin.rs:298); no form, token or key is checked by Lapce. | no_login |
| lapce | The root package has no tests of its own | Its two binaries are files of the members (Cargo.toml:19 and :23) with no #[test]; tests live in the four member crates. | no_tests |
| lapce-app | The desktop editor has no automated UI tests | The 18 tests of lapce-app are unit tests of themes, key handling, debug and snippets; no UI driver is declared. | no_ui_tests |
| lapce-proxy | The proxy is not started by a person for local use | The editor runs it in-process for local workspaces (lapce-app/src/proxy.rs:80) and starts lapce-proxy --proxy over SSH or WSL (lapce-app/src/proxy/remote.rs:151). | not_started |
| lapce | No debug command or configuration | No .vscode, launch configuration or debugger script is tracked; the fastdev profile comment (Cargo.toml:137-144) is the only debugging advice. | no_debug |
| lapce-app | No debug command or configuration | As for the root package: no debugger configuration is tracked. | no_debug |
| lapce | cargo fmt --all --check (ci.yml:88), crate-ci/typos (ci.yml:91), cargo clippy --profile ci (ci.yml:119), cargo fmt --all and cargo clippy (CONTRIBUTING.md:41), cargo clean (ci.yml:71, Makefile:84), make install (Makefile:76), gzip of the macOS proxies (release.yml:290), notarization (release.yml:294), stapling (release.yml:304) and gh release create (release.yml:373) | Lint, format, spelling, cleaning, mounting and release steps are none of the five kinds. | other_kind |
| lapce-app | Criterion bench visual_line (lapce-app/Cargo.toml:83, lapce-app/benches/visual_line.rs:278) | A benchmark is none of the five kinds; no file declares a cargo bench command. | other_kind |
|  | How many documentation tests the CI doc-test step runs | Code blocks in doc comments exist in lapce-proxy/src/plugin/wasi.rs and lapce-rpc/src/file.rs; which of them compile as tests is known only by running them. | not_established |
