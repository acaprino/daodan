# Yazi (`yazi`)

Written by `python tests/references/case_pages.py` from the references in `examples/yazi/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/sxyazi/yazi |
| commit | 80a63dd5dda6cf69170129dc92aff8f5b2b6401a |
| licence | MIT |
| why | 32-crate Rust Cargo workspace implementing the Yazi Ratatui terminal file manager (yazi) alongside its companion CLI and GitHub package manager (ya), embedded Lua 5.5 plugin runtime, async terminal image protocols, SFTP virtual filesystem, and Unix-socket DDS IPC. |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 48 |
| flows | 14 |
| flow steps | 114 |
| modules | 33 |
| entry points | 111 |
| routes joined to callers | 0 |
| external calls | 33 |
| stores | 17 |
| declared commands | 32 |
| proposed commands | 1 |
| environment variables | 50 |
| of which secret | 5 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Yazi | altro |  |  |  | Async terminal file manager written in Rust on Ratatui and Tokio, with an embedded Lua 5.5 plugin runtime, cross-instance Unix-socket DDS pub-sub IPC, SFTP/Lua virtual filesystems, and the ya companion CLI. | . | `[{"at": "Cargo.toml:3", "has": "members         = [ \"yazi-*\" ]"}, {"at": "README.md:9", "has": "Blazing Fast Terminal File Manager"}]` |  |  |  |  |  |
| Terminal file manager | applicazione |  | Yazi | Terminal | The interactive yazi TUI binary providing multi-tab file browsing, live previews, inline terminal image rendering, async file task scheduling, and local/SFTP/Lua virtual filesystems. | yazi-fm, yazi-actor, yazi-core, yazi-parser, yazi-proxy, yazi-widgets, yazi-tui, yazi-term, yazi-tty, yazi-emulator, yazi-adapter, yazi-boot, yazi-headless, yazi-config, yazi-scheduler, yazi-watcher, yazi-fs, yazi-vfs, yazi-sftp, yazi-shared, yazi-shim, yazi-ffi, yazi-macro, yazi-codegen, yazi-version | `[{"at": "yazi-fm/Cargo.toml:2", "has": "name                   = \"yazi-fm\""}, {"at": "yazi-fm/src/main.rs:51", "has": "app::App::serve(events).await"}]` |  |  |  |  |  |
| Plugin runtime | funzionalità |  | Yazi |  | Embedded Lua 5.5 virtual machine, Rust-to-Lua API bindings, preset UI components and plugins, and concurrent worker runners for previewers, preloaders, spotters, fetchers, and VFS providers. | yazi-plugin, yazi-runner, yazi-binding | `[{"at": "yazi-plugin/src/lib.rs:5", "has": "pub async fn setup()"}, {"at": "yazi-runner/src/lib.rs:1", "has": "entry evaluator fetcher loader preloader previewer provider spot sync"}]` |  |  |  |  |  |
| Data Distribution Service | servizio o API |  | Yazi |  | Client-server cross-instance pub-sub IPC bus over a local Unix domain socket with automatic server election and persistent @-state synchronization. | yazi-dds | `[{"at": "yazi-dds/src/lib.rs:24", "has": "pub fn serve()"}, {"at": "yazi-dds/src/stream.rs:51", "has": "Ok(p.join(\".dds.sock\"))"}]` |  |  |  |  |  |
| Companion CLI | applicazione |  | Yazi | Terminal | The ya command-line tool for DDS remote commands and pub-sub, GitHub plugin/flavor package management, cache clearing, environment diagnostics, and shell completions. | yazi-cli | `[{"at": "yazi-cli/Cargo.toml:2", "has": "name                   = \"yazi-cli\""}, {"at": "yazi-cli/src/main.rs:20", "has": "match Args::parse().command"}]` |  |  |  |  |  |
| Build and packaging | altro |  | Yazi |  | Release build runner (cargo xtask via yazi-build), Debian package metadata, Nix flake and wrappers, Snapcraft recipe, Windows MSI installer definition, desktop entry, and shell completions. | yazi-build, yazi-packing, scripts, nix, snap, assets, .cargo, flake.nix, flake.lock, .envrc | `[{"at": ".cargo/config.toml:2", "has": "xtask = \"run --locked --package yazi-build --\""}, {"at": "flake.nix:11", "has": "outputs ="}]` |  |  |  |  |  |
| Repository automation | altro |  | Yazi |  | GitHub Actions workflows for multi-OS CI testing, linting, Cachix flake publishing, cross-platform release packaging, Snap/WinGet/APT publishing, issue moderation, and Dependabot updates. | .github | `[{"at": ".github/workflows/test.yml:1", "has": "name: Test"}, {"at": ".github/workflows/draft.yml:1", "has": "name: Draft"}]` |  |  |  |  |  |
| File manager workspace | schermata |  | Terminal file manager | Terminal | Main three-column TUI layout rendered by Ratatui and Lua layout components: header, tab bar, parent/current/preview panes, status bar, rails, markers, and modal backdrop. | yazi-fm/src/root.rs, yazi-fm/src/mgr, yazi-plugin/preset/components | `[{"at": "yazi-fm/src/root.rs:25", "has": "fn render(self, area: Rect, buf: &mut Buffer)"}, {"at": "yazi-plugin/preset/components/root.lua:26", "has": "function Root:build()"}]` |  |  |  |  |  |
| Task manager overlay | schermata |  | Terminal file manager | Terminal | Centered modal overlay showing running and queued background tasks, live progress percentages, and task cancellation controls. | yazi-fm/src/tasks, yazi-core/src/tasks | `[{"at": "yazi-fm/src/root.rs:32", "has": "tasks::Tasks::new(self.core).render(area, buf)"}, {"at": "yazi-fm/src/tasks/tasks.rs:33", "has": "fn render(self, area: Rect, buf: &mut Buffer)"}]` |  |  |  |  |  |
| File spotter overlay | schermata |  | Terminal file manager | Terminal | Modal table displaying file metadata, MIME classification, image/video properties, and matched plugins for the hovered or selected files. | yazi-fm/src/spot, yazi-core/src/spot | `[{"at": "yazi-fm/src/root.rs:36", "has": "spot::Spot::new(self.core).render(area, buf)"}, {"at": "yazi-fm/src/spot/spot.rs:14", "has": "fn render(self, win: Rect, buf: &mut Buffer)"}]` |  |  |  |  |  |
| Interactive overlays | schermata |  | Terminal file manager | Terminal | Popup dialogs and overlays rendered above the workspace: Vim-like input prompt, open-with picker, confirmation dialog, path completion popup, which-key chord menu, keymap help overlay, and toast notifications. | yazi-fm/src/input, yazi-fm/src/pick, yazi-fm/src/confirm, yazi-fm/src/cmp, yazi-fm/src/which, yazi-fm/src/help, yazi-fm/src/notify | `[{"at": "yazi-fm/src/root.rs:44", "has": "input::Input::new(self.core).render(area, buf)"}, {"at": "yazi-fm/src/root.rs:48", "has": "confirm::Confirm::new(self.core).render(area, buf)"}, {"at": "yazi-fm/src/notify/notify.rs:6", "has": "pub(crate) struct Notify<'a>"}]` |  |  |  |  |  |
| Event loop and actor dispatcher | funzionalità |  | Terminal file manager |  | Async Tokio event loop that routes terminal input, OS signals, and DDS or internal actions across UI layers into typed actors and application state updates. | yazi-fm/src/main.rs, yazi-fm/src/app, yazi-fm/src/dispatcher.rs, yazi-fm/src/router.rs, yazi-fm/src/executor.rs, yazi-fm/src/signals.rs, yazi-actor, yazi-core, yazi-parser, yazi-proxy | `[{"at": "yazi-fm/src/app/app.rs:32", "has": "pub(crate) async fn serve(mut rx: EventRx)"}, {"at": "yazi-fm/src/dispatcher.rs:17", "has": "pub(super) fn dispatch(&mut self, event: Event)"}]` |  |  |  |  |  |
| Terminal and image adapter | funzionalità |  | Terminal file manager | Terminal | Low-level TTY and virtual terminal driver, emulator capability probing, Ratatui frame buffer diffing, and inline graphics rendering (Kitty, Sixel, iTerm2, Ueberzug++, Chafa). | yazi-tui, yazi-term, yazi-tty, yazi-emulator, yazi-adapter | `[{"at": "yazi-tui/src/raterm.rs:17", "has": "pub struct Raterm"}, {"at": "yazi-adapter/src/adapter.rs:34", "has": "pub async fn image_show"}]` |  |  |  |  |  |
| Task scheduler | coda |  | Terminal file manager |  | Multi-worker priority channel scheduler executing async file copies, moves, deletions, downloads, uploads, shell processes, directory sizing, MIME fetchers, and preloaders. | yazi-scheduler | `[{"at": "yazi-scheduler/src/scheduler.rs:24", "has": "pub fn serve() -> Self"}, {"at": "yazi-scheduler/src/worker.rs:27", "has": "async_priority_channel::unbounded()"}]` |  |  |  |  |  |
| Virtual filesystem engine | funzionalità |  | Terminal file manager |  | Unified async filesystem engine dispatching URL operations to local disk, pooled russh/yazi-sftp SFTP connections, and Lua VFS providers such as trash and fd/rg views. | yazi-vfs, yazi-fs, yazi-sftp | `[{"at": "yazi-vfs/src/engine/engines.rs:83", "has": "match url.kind()"}, {"at": "yazi-vfs/src/engine/sftp/conn.rs:108", "has": "channel.request_subsystem(true, \"sftp\")"}]` |  |  |  |  |  |
| File watcher | funzionalità |  | Terminal file manager |  | OS filesystem notification backend and periodic remote directory refresher keeping visible tabs and previews synchronized with disk changes. | yazi-watcher | `[{"at": "yazi-watcher/src/watcher.rs:16", "has": "pub fn serve() -> Self"}, {"at": "yazi-watcher/src/refresher.rs:18", "has": "pub(super) fn serve() -> Self"}]` |  |  |  |  |  |
| Configuration loader | funzionalità |  | Terminal file manager |  | Parses CLI arguments and merges user yazi.toml, keymap.toml, theme.toml, vfs.toml, and flavor files over embedded preset defaults. | yazi-config, yazi-boot, yazi-headless | `[{"at": "yazi-config/src/lib.rs:31", "has": "pub fn try_init(merge: bool)"}, {"at": "yazi-boot/src/args.rs:11", "has": "pub struct Args"}]` |  |  |  |  |  |
| Configuration directory | filesystem |  | Terminal file manager |  | User configuration directory ($YAZI_CONFIG_HOME or $XDG_CONFIG_HOME/yazi) storing yazi.toml, keymap.toml, theme.toml, vfs.toml, init.lua, package.toml, plugins/, and flavors/. | yazi-fs/src/xdg.rs::Xdg.config_dir, yazi-config/preset | `[{"at": "yazi-fs/src/xdg.rs:22", "has": "env::var_os(\"YAZI_CONFIG_HOME\")"}, {"at": "yazi-config/src/yazi.rs:24", "has": "Xdg::config_dir().join(\"yazi.toml\")"}]` |  |  |  |  |  |
| Preview cache directory | filesystem |  | Terminal file manager |  | Temporary cache directory ($TMPDIR/yazi-<uid> or preview.cache_dir) storing preloaded media previews, remote file cache buckets, and temporary bulk-rename lists. | yazi-config/src/preview/preview.rs, yazi-fs/src/xdg.rs::Xdg.temp_dir | `[{"at": "yazi-config/src/preview/preview.rs:54", "has": "Ok(Xdg::temp_dir().to_owned())"}, {"at": "yazi-plugin/src/utils/cache.rs:32", "has": "YAZI.preview.cache_dir.join"}]` |  |  |  |  |  |
| State and log directory | filesystem |  | Terminal file manager |  | Persistent state directory ($XDG_STATE_HOME/yazi) holding the debug trace log yazi.log (when YAZI_LOG is set) and persisted DDS state file .dds. | yazi-fs/src/xdg.rs::Xdg.state_dir, yazi-fm/src/logs.rs | `[{"at": "yazi-fs/src/xdg.rs:76", "has": "env::var_os(\"XDG_STATE_HOME\")"}, {"at": "yazi-fm/src/logs.rs:28", "has": "let log_path = state_dir.join(\"yazi.log\")"}]` |  |  |  |  |  |
| Local filesystem | filesystem |  | Terminal file manager |  | Local host directories and files browsed and modified by Yazi, plus optional --cwd-file and --chooser-file output files written on exit. | yazi-fs/src/engine/local | `[{"at": "yazi-fs/src/engine/local/local.rs:9", "has": "pub struct Local<'a>"}, {"at": "yazi-actor/src/app/quit.rs:48", "has": "BOOT.cwd_file.as_ref()"}]` |  |  |  |  |  |
| Lua runtime and bindings | funzionalità |  | Plugin runtime |  | Initializes the Lua 5.5 VM, registers ui/ya/fs/vf/ps/rt/km/th globals and HTTP client bindings, executes user init.lua, and runs isolated Lua worker coroutines. | yazi-plugin/src, yazi-runner/src, yazi-binding/src | `[{"at": "yazi-plugin/src/standard.rs:22", "has": "fn stage_1(lua: &Lua)"}, {"at": "yazi-runner/src/loader/loader.rs:107", "has": "Xdg::config_dir().join(format!(\"plugins/{plugin}.yazi/{entry}.lua\"))"}]` |  |  |  |  |  |
| Preset Lua plugins | funzionalità |  | Plugin runtime |  | Embedded Lua plugins implementing built-in previewers, preloaders, spotters, MIME fetchers, archive extraction, fd/rg/fzf/zoxide search, trash VFS, session sync, and DDS remote command execution. | yazi-plugin/preset/plugins, yazi-plugin/preset/setup.lua | `[{"at": "yazi-plugin/preset/setup.lua:3", "has": "require(\"dds\"):setup()"}, {"at": "yazi-runner/src/loader/loader.rs:32", "has": "(\"dds\".into(), preset!(\"plugins/dds\").into())"}]` |  |  |  |  |  |
| DDS IPC broker | servizio o API |  | Data Distribution Service |  | Peer-elected DDS server and client transport routing line-delimited pub-sub payloads between Yazi instances and ya CLI commands, and batching filesystem mutation events. | yazi-dds/src/server.rs, yazi-dds/src/client.rs, yazi-dds/src/pubsub.rs, yazi-dds/src/pump.rs, yazi-dds/src/stream.rs | `[{"at": "yazi-dds/src/server.rs:20", "has": "pub(super) async fn make()"}, {"at": "yazi-dds/src/client.rs:96", "has": "match Server::make().await"}]` |  |  |  |  |  |
| DDS socket file | filesystem |  | Data Distribution Service |  | Unix domain socket (or Windows UDS) at $XDG_RUNTIME_DIR/yazi+<uid>/.dds.sock where the elected DDS server accepts peer connections. | yazi-dds/src/stream.rs::Stream.socket_file | `[{"at": "yazi-dds/src/stream.rs:44", "has": "async fn socket_file()"}, {"at": "yazi-dds/src/stream.rs:51", "has": "Ok(p.join(\".dds.sock\"))"}]` |  |  |  |  |  |
| DDS persisted state | entità |  | Data Distribution Service | State and log directory | Keyed @-prefixed cross-instance state (such as @yank) synchronized across peers and persisted to $XDG_STATE_HOME/yazi/.dds. | yazi-dds/src/state.rs::State, store:state/dds | `[{"at": "yazi-dds/src/state.rs:15", "has": "pub struct State"}, {"at": "yazi-dds/src/state.rs:64", "has": "RwFile::create(state_dir.join(\".dds\"))"}]` |  |  |  |  |  |
| DDS CLI commands | funzionalità |  | Companion CLI |  | Subcommands ya emit, emit-to, exec, pub, pub-to, and sub that connect to the DDS socket to control running Yazi instances or stream pub-sub events. | yazi-cli/src/dds, yazi-cli/src/main.rs, yazi-cli/src/args.rs | `[{"at": "yazi-cli/src/main.rs:24", "has": "dds::Dds::shot(\"dds-emit\""}, {"at": "yazi-cli/src/main.rs:43", "has": "match dds::Dds::exec(cmd).await"}]` |  |  |  |  |  |
| Package manager | funzionalità |  | Companion CLI |  | Subcommands ya pkg add/delete/install/list/upgrade that clone or fetch plugin and flavor repositories from GitHub, maintain package.toml, and deploy files into config plugins/ and flavors/. | yazi-cli/src/package | `[{"at": "yazi-cli/src/main.rs:55", "has": "let mut pkg = package::Package::load().await?"}, {"at": "yazi-cli/src/package/dependency.rs:32", "has": "format!(\"https://github.com/{}.git\", self.parent)"}]` |  |  |  |  |  |
| Package cache directory | filesystem |  | Companion CLI |  | Local Git repository cache at $XDG_CACHE_HOME/yazi/packages/<xxhash> storing cloned plugin and flavor repositories before deployment. | yazi-cli/src/package/dependency.rs::Dependency.local, yazi-fs/src/xdg.rs::Xdg.asset_dir | `[{"at": "yazi-cli/src/package/dependency.rs:25", "has": "Xdg::asset_dir()"}, {"at": "yazi-cli/src/package/dependency.rs:26", "has": ".join(\"packages\")"}]` |  |  |  |  |  |
| CLI diagnostics and cache commands | funzionalità |  | Companion CLI |  | Subcommands ya env (prints config, terminal probe, adapter, and tool versions), ya cache clear (deletes default preview cache), and ya cmp (shell completion). | yazi-cli/src/env, yazi-cli/src/cache, yazi-cli/src/cmp | `[{"at": "yazi-cli/src/cache/clear.rs:13", "has": "std::fs::remove_dir_all(path)?"}, {"at": "yazi-cli/src/env/env.rs:16", "has": "pub(crate) async fn print()"}]` |  |  |  |  |  |
| Build xtask tool | altro |  | Build and packaging |  | Workspace build automation crate invoked via cargo xtask (build, dist, install) and scripts/build.sh, plus crates.io build.rs self-bootstrapping installer. | yazi-build, scripts, .cargo | `[{"at": "yazi-build/src/main.rs:5", "has": "Args::Build(target) => Build::new(target).run()"}, {"at": "scripts/build.sh:10", "has": "cargo xtask dist --target \"$1\""}]` |  |  |  |  |  |
| Distribution packages | altro |  | Build and packaging |  | Packaging definitions for Debian (.deb via cargo-deb), Nix flake and wrapped derivation, Ubuntu Snapcraft, Windows WiX MSI installer, desktop entry, and shell completions. | yazi-packing, nix, snap, assets, flake.nix, flake.lock, .envrc | `[{"at": "yazi-packing/Cargo.toml:15", "has": "[package.metadata.deb]"}, {"at": "snap/snapcraft.yaml:1", "has": "name: yazi"}]` |  |  |  |  |  |
| CI test and check workflows | altro |  | Repository automation | Github Actions | GitHub Actions workflows running cargo build and cargo test across Linux/macOS/Windows/FreeBSD, clippy, nightly rustfmt, stylua, and Nix flake builds cached on Cachix. | .github/workflows/test.yml, .github/workflows/check.yml, .github/workflows/cachix.yml | `[{"at": ".github/workflows/test.yml:38", "has": "cargo test --workspace --verbose"}, {"at": ".github/workflows/check.yml:31", "has": "cargo clippy --all"}]` |  |  |  |  |  |
| Release and publish workflows | altro |  | Repository automation | Github Actions | GitHub Actions workflows cross-compiling release archives, Debian, Snap, and MSI installers, drafting GitHub Releases, pushing nightly builds, and publishing to Snap Store, WinGet, and APT. | .github/workflows/draft.yml, .github/workflows/publish.yml | `[{"at": ".github/workflows/draft.yml:236", "has": "softprops/action-gh-release@v3"}, {"at": ".github/workflows/publish.yml:48", "has": "vedantmgoyal9/winget-releaser@main"}]` |  |  |  |  |  |
| Issue and dependency bots | altro |  | Repository automation | Github Actions | Dependabot weekly GitHub Actions update configuration and automated issue/PR validation, locking, and moderation workflows. | .github/dependabot.yml, .github/workflows/lock.yml, .github/workflows/moderate.yml, .github/workflows/no-response.yml, .github/workflows/validate-issue.yml, .github/workflows/validate-pr.yml | `[{"at": ".github/dependabot.yml:3", "has": "package-ecosystem: \"github-actions\""}, {"at": ".github/workflows/lock.yml:5", "has": "cron: \"5 3 * * *\""}]` |  |  |  |  |  |
| User | attore | external |  |  | Person using yazi interactively in a terminal or invoking ya CLI commands for scripting and package management. |  | `[{"at": "yazi-fm/src/router.rs:17", "has": "pub(super) fn route(&mut self, key: KeyEvent)"}, {"at": "yazi-cli/src/args.rs:22", "has": "pub(super) enum Command"}]` | yazi-fm/src/router.rs:17, yazi-cli/src/main.rs:20 |  |  |  |  |
| Developer | attore | external |  |  | Contributor or maintainer building, testing, linting, and releasing Yazi. |  | `[{"at": "AGENTS.md:61", "has": "cargo test -p <package>"}, {"at": ".github/workflows/test.yml:4", "has": "push:"}]` | AGENTS.md:59, .github/workflows/test.yml:4 |  |  |  |  |
| Terminal | dispositivo | external |  |  | Terminal emulator and TTY device delivering keyboard, mouse, resize, paste, and drag-and-drop events and displaying Ratatui frames and inline graphics. |  | `[{"at": "yazi-emulator/src/brand.rs:55", "has": "pub fn from_env()"}, {"at": "assets/yazi.desktop:5", "has": "Terminal=true"}]` | yazi-tui/src/raterm.rs:17, yazi-emulator/src/brand.rs:55, assets/yazi.desktop:5 |  |  |  |  |
| GitHub | servizio o API | external |  |  | GitHub repositories hosting Yazi plugins and flavors installed by ya pkg, Yazi itself for yazi-build bootstrapping, and releases/APT dispatch targets. |  | `[{"at": "yazi-cli/src/package/dependency.rs:32", "has": "https://github.com/{}.git"}, {"at": "yazi-build/build.rs:60", "has": "https://github.com/sxyazi/yazi.git"}]` | yazi-cli/src/package/dependency.rs:32, yazi-build/build.rs:60, .github/workflows/draft.yml:236, .github/workflows/publish.yml:34 | github | piattaforma di integrazione | host of plugin, flavor, manpage, and Yazi source repositories | Git clone and fetch over HTTPS, Nix fetchFromGitHub, GitHub Releases, and repository dispatch |
| Remote SFTP server | servizio o API | external |  |  | User-configured SSH/SFTP server defined in vfs.toml for remote directory listing, previews, downloads, uploads, and file management. |  | `[{"at": "yazi-vfs/src/engine/sftp/conn.rs:116", "has": "russh::client::connect"}, {"at": "yazi-config/src/vfs/sftp.rs:9", "has": "pub struct ServiceSftp"}]` | yazi-vfs/src/engine/sftp/conn.rs:116, yazi-config/src/vfs/sftp.rs:9, yazi-sftp/src/session.rs:5 |  | piattaforma di integrazione | remote filesystem accessed as a VFS mount | pooled SSH/SFTP sessions via russh and yazi-sftp |
| Local external CLI tools | servizio o API | external |  |  | External host programs invoked at runtime by Yazi and its preset Lua plugins (file, ffmpeg, ffprobe, pdftoppm, magick, resvg, jq, 7zz, fd, rg, fzf, zoxide, ueberzugpp, chafa, git, tmux, sh/cmd.exe, $EDITOR). |  | `[{"at": "yazi-scheduler/src/process/shell.rs:38", "has": "Command::new(\"sh\")"}, {"at": "yazi-plugin/preset/plugins/video.lua:56", "has": "Command(\"ffmpeg\")"}]` | yazi-scheduler/src/process/shell.rs:38, yazi-plugin/preset/plugins/video.lua:56, yazi-plugin/preset/plugins/pdf.lua:37, yazi-adapter/src/drivers/ueberzug.rs:90, yazi-adapter/src/drivers/chafa.rs:17 |  | provider | optional host executables for media preview, search, archive inspection, image display, and file opening | subprocess spawning via Tokio Command and user shell |
| Github Actions | servizio o API | external |  |  | Runs multi-platform Rust tests, clippy/rustfmt/stylua checks, cross-compiled release packaging, and scheduled issue maintenance. |  | `[{"at": ".github/workflows/test.yml:22", "has": "runs-on: ${{ matrix.os }}"}]` | .github/workflows/test.yml:1, .github/workflows/check.yml:1, .github/workflows/draft.yml:1, .github/workflows/publish.yml:1 | github.actions | provider | CI, linting, cross-compilation, and release runner | GitHub Actions workflow files triggered on push, pull request, release, and schedule |
| Dependabot | servizio o API | external |  |  | GitHub Dependabot service proposing weekly updates for github-actions versions. |  | `[{"at": ".github/dependabot.yml:6", "has": "interval: \"weekly\""}]` | .github/dependabot.yml:1 | dependabot | provider | automated workflow dependency updates | weekly schedule declared in .github/dependabot.yml |
| Cachix | servizio o API | external |  |  | Cachix binary cache named yazi populated on pushes to main after nix build -L. |  | `[{"at": ".github/workflows/cachix.yml:24", "has": "cachix/cachix-action@v17"}]` | .github/workflows/cachix.yml:24 |  | provider | Nix binary cache | cachix-action upload from CI workflow with auth token |
| Snap Store | servizio o API | external |  |  | Canonical Snap Store receiving edge/candidate uploads from draft.yml and stable promotions from publish.yml. |  | `[{"at": ".github/workflows/draft.yml:215", "has": "snapcraft upload -v --release latest/candidate"}, {"at": ".github/workflows/publish.yml:63", "has": "snapcraft promote yazi"}]` | .github/workflows/draft.yml:215, .github/workflows/publish.yml:63 |  | provider | Linux Snap package distribution | snapcraft upload and channel promotion in CI |
| WinGet | servizio o API | external |  |  | Windows Package Manager catalog updated with sxyazi.yazi zip and MSI installers on release. |  | `[{"at": ".github/workflows/publish.yml:50", "has": "identifier: sxyazi.yazi"}]` | .github/workflows/publish.yml:48 |  | provider | Windows package manager distribution | winget-releaser GitHub Action on release publication |
| GitHub Container Registry | servizio o API | external |  |  | ghcr.io hosting cross-rs Linux musl cross-compilation container images used in build-musl. |  | `[{"at": ".github/workflows/draft.yml:109", "has": "ghcr.io/cross-rs/"}]` | .github/workflows/draft.yml:109 |  | provider | source of cross-rs musl build containers | container image pull in CI workflow |
| crates.io | servizio o API | external |  |  | Rust package registry from which cargo install yazi-build triggers self-bootstrapping and cargo install cargo-deb fetches the Debian packager. |  | `[{"at": "yazi-build/build.rs:22", "has": "/registry/src/index.crates.io-"}, {"at": "yazi-build/src/dest.rs:35", "has": "args([\"install\", \"cargo-deb\"])"}]` | yazi-build/build.rs:22, yazi-fm/build.rs:26, yazi-build/src/dest.rs:35 | crates-io | provider | Rust crate registry and cargo-deb / yazi-build install origin | Cargo registry path detection in build.rs and cargo install cargo-deb during dist packaging |

## 4. Flows

### Startup and configuration loading

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | User, Terminal, Event loop and actor dispatcher, Configuration loader, Configuration directory, State and log directory, Terminal and image adapter, DDS IPC broker, DDS socket file, DDS persisted state, Lua runtime and bindings, Preset Lua plugins, File manager workspace |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Event loop and actor dispatcher | yazi binary launched from a terminal |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | File manager workspace | initial three-pane file manager frame displayed on the terminal |
| state change | DDS IPC broker | instance joined or elected as DDS broker on .dds.sock |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Terminal | yazi launch command with optional entries and flags | attiva | yazi-fm/src/main.rs:12 | async fn main() |
| 2 | Terminal | Event loop and actor dispatcher | TTY process start and terminal input stream | attiva | yazi-fm/src/main.rs:25 | yazi_fm::serve(events) |
| 3 | Event loop and actor dispatcher | State and log directory | debug trace log stream when YAZI_LOG is set | scrive | yazi-fm/src/logs.rs:29 | File::create(&log_path) |
| 4 | Event loop and actor dispatcher | Terminal and image adapter | terminal raw mode setup and emulator capability probe | chiama | yazi-fm/src/main.rs:43 | yazi_emulator::setup() |
| 5 | Terminal and image adapter | Terminal | terminal query escape sequences and alternate screen switch | chiama | yazi-fm/src/app/app.rs:33 | Raterm::start() |
| 6 | Event loop and actor dispatcher | Configuration loader | configuration initialization request | chiama | yazi-fm/src/main.rs:45 | yazi_config::setup() |
| 7 | Configuration directory | Configuration loader | yazi.toml, keymap.toml, theme.toml, vfs.toml, and flavor files | legge | yazi-config/src/lib.rs:38 | yazi::Yazi::read() |
| 8 | Event loop and actor dispatcher | DDS IPC broker | background DDS client and server election start | chiama | yazi-fm/src/main.rs:47 | yazi_dds::serve() |
| 9 | DDS IPC broker | DDS socket file | connect to existing socket or bind new DDS server listener | usa | yazi-dds/src/client.rs:89 | Stream::connect().await |
| 10 | State and log directory | DDS persisted state | persisted @-prefixed state lines from .dds | legge | yazi-dds/src/state.rs:76 | Xdg::state_dir().join(".dds") |
| 11 | DDS persisted state | DDS IPC broker | restored cross-instance state broadcast on server election | legge | yazi-dds/src/client.rs:99 | STATE.load_or_create().await |
| 12 | Event loop and actor dispatcher | Lua runtime and bindings | Lua 5.5 VM initialization request | chiama | yazi-fm/src/main.rs:49 | yazi_plugin::setup().await |
| 13 | Configuration directory | Lua runtime and bindings | user init.lua startup script | legge | yazi-plugin/src/standard.rs:75 | Xdg::config_dir().join("init.lua") |
| 14 | Lua runtime and bindings | Preset Lua plugins | setup of dds, extract, place, and trash plugins | chiama | yazi-plugin/preset/setup.lua:3 | require("dds"):setup() |
| 15 | Event loop and actor dispatcher | File manager workspace | initial Root layout reflow and Ratatui frame render | chiama | yazi-fm/src/app/render.rs:35 | Root::new(core) |
| 16 | File manager workspace | Terminal | rendered terminal cell buffer | trasferisce | yazi-fm/src/root.rs:26 | Renderer::new(self.core, "Root") |

### Directory browsing and live file watching

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, File manager workspace, Event loop and actor dispatcher, Virtual filesystem engine, Local filesystem, File watcher, DDS IPC broker, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | File manager workspace | keyboard or mouse directory navigation |
| evento del sistema operativo | File watcher | filesystem change event in a watched directory |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | File manager workspace | updated directory contents in parent and current panes |
| state change | DDS IPC broker | cd event broadcast to local and remote subscribers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | File manager workspace | navigation key or mouse click (enter, leave, arrow, cd) | attiva | yazi-fm/src/router.rs:17 | pub(super) fn route(&mut self, key: KeyEvent) |
| 2 | File manager workspace | Event loop and actor dispatcher | matched keymap chord dispatched as cd or refresh action | chiama | yazi-fm/src/router.rs:55 | Dispatcher::new(self.app).dispatch_seq |
| 3 | Event loop and actor dispatcher | File watcher | directory refresh request and watched folder set | chiama | yazi-actor/src/mgr/refresh.rs:22 | cx.core.mgr.watcher.refresher.request( |
| 4 | Local filesystem | Virtual filesystem engine | directory entries and file metadata | legge | yazi-vfs/src/engine/engines.rs:94 | async fn read_dir(self) |
| 5 | Virtual filesystem engine | File watcher | scanned directory listing for active and parent folders | legge | yazi-watcher/src/refresher.rs:148 | Entries::from_dir_bulk(&prev.url) |
| 6 | Local filesystem | File watcher | OS filesystem modification notifications | attiva | yazi-watcher/src/watcher.rs:92 | backend.watch(&mut watchee) |
| 7 | File watcher | Event loop and actor dispatcher | FilesOp updates pushed into event queue | chiama | yazi-watcher/src/watcher.rs:55 | self.reporter.report(urls) |
| 8 | Event loop and actor dispatcher | DDS IPC broker | after-cd event payload published to subscribers | scrive | yazi-actor/src/mgr/cd.rs:53 | Pubsub::pub_after_cd |
| 9 | Event loop and actor dispatcher | File manager workspace | updated parent, current, and hovered folder state | chiama | yazi-fm/src/app/render.rs:35 | Root::new(core) |
| 10 | File manager workspace | Terminal | redrawn file lists and header path | trasferisce | yazi-fm/src/root.rs:26 | Renderer::new(self.core, "Root") |

### File preview and inline image rendering

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | User, File manager workspace, Event loop and actor dispatcher, Task scheduler, Lua runtime and bindings, Preset Lua plugins, Local external CLI tools, Preview cache directory, Terminal and image adapter, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | File manager workspace | moving cursor onto a file or scrolling the preview pane |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Terminal | syntax-highlighted text, directory listing, archive tree, or inline raster image rendered in the preview pane |
| state change | Preview cache directory | preloaded preview artifacts cached on disk |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | File manager workspace | hover or scroll preview action | attiva | yazi-actor/src/mgr/peek.rs:16 | fn act(cx: &mut Ctx, form: Self::Form) |
| 2 | File manager workspace | Event loop and actor dispatcher | peek action for hovered file and MIME type | chiama | yazi-actor/src/mgr/peek.rs:61 | cx.preview_mut().go(hovered, mime, form.force) |
| 3 | Event loop and actor dispatcher | Task scheduler | background MIME fetch and media preload jobs | chiama | yazi-actor/src/mgr/update_paged.rs:23 | cx.tasks.fetch_paged(cx.tab(), targets, &cx.mgr.mimetype) |
| 4 | Task scheduler | Lua runtime and bindings | async fetcher and preloader invocations | chiama | yazi-scheduler/src/preload/preload.rs:39 | Runner::preload( |
| 5 | Event loop and actor dispatcher | Lua runtime and bindings | previewer peek job matching file MIME rule | chiama | yazi-core/src/tab/preview_mut.rs:70 | Runner::peek(&job) |
| 6 | Lua runtime and bindings | Preset Lua plugins | peek or preload call to matched plugin (code, image, video, pdf, archive, json, svg, font, file) | chiama | yazi-config/preset/yazi-default.toml:152 | previewers = [ |
| 7 | Preset Lua plugins | Local external CLI tools | subprocess invocation of ffmpeg, pdftoppm, magick, resvg, jq, 7zz, or file | chiama | yazi-plugin/preset/plugins/pdf.lua:37 | Command("pdftoppm") |
| 8 | Preset Lua plugins | Preview cache directory | rendered thumbnail or rasterized preview image | scrive | yazi-plugin/src/utils/image.rs:45 | Image::precache(src, dist) |
| 9 | Preview cache directory | Terminal and image adapter | cached preview image path for encoding | legge | yazi-plugin/src/utils/image.rs:29 | ADAPTOR.image_show(path, *rect) |
| 10 | Terminal and image adapter | Local external CLI tools | fallback display via ueberzugpp or chafa when no native graphics protocol is active | chiama | yazi-adapter/src/drivers/chafa.rs:17 | Command::new("chafa") |
| 11 | Terminal and image adapter | Terminal | Kitty, Sixel, or iTerm2 inline graphics escape sequences | trasferisce | yazi-adapter/src/adapter.rs:45 | driver.image_show(path, max).await |
| 12 | Preset Lua plugins | File manager workspace | preview text or widget layout via ya.preview_widget | trasferisce | yazi-fm/src/mgr/preview.rs:25 | for w in &lock.data |

### File inspection in spotter overlay

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, File manager workspace, Event loop and actor dispatcher, Lua runtime and bindings, Preset Lua plugins, File spotter overlay, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | File manager workspace | Tab keybinding invoking spot |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | File spotter overlay | modal file metadata and matched plugins table |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | File manager workspace | Tab key to spot hovered or selected files | attiva | yazi-config/preset/keymap-default.toml:61 | run = "spot" |
| 2 | File manager workspace | Event loop and actor dispatcher | spot action with hovered file or multi-file selection | chiama | yazi-actor/src/mgr/spot.rs:32 | cx.spot_mut().go(hovered, mime, form.force) |
| 3 | Event loop and actor dispatcher | Lua runtime and bindings | spot job for matched spotter plugin | chiama | yazi-core/src/spot/spot_mut.rs:54 | Runner::spot( |
| 4 | Lua runtime and bindings | Preset Lua plugins | spot method call on file, image, video, folder, trash, or multi spotter | chiama | yazi-plugin/preset/plugins/file.lua:20 | function M:spot(job) |
| 5 | Preset Lua plugins | File spotter overlay | structured metadata table sent via ya.spot_table | scrive | yazi-plugin/preset/plugins/file.lua:21 | ya.spot_table( |
| 6 | File spotter overlay | Terminal | centered metadata table overlay | trasferisce | yazi-fm/src/root.rs:36 | spot::Spot::new(self.core).render(area, buf) |

### Asynchronous file operations and task tracking

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | User, File manager workspace, Interactive overlays, Event loop and actor dispatcher, Task scheduler, Virtual filesystem engine, Local filesystem, DDS IPC broker, Task manager overlay, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | File manager workspace | file mutation keybinding (p, d, D, a, r) or task manager toggle (w) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Local filesystem | files copied, moved, created, trashed, or deleted |
| shown value | Task manager overlay | live task queue progress and completion state |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | File manager workspace | paste, trash, delete, rename, or create key command | attiva | yazi-config/preset/keymap-default.toml:77 | run = "remove" |
| 2 | File manager workspace | Interactive overlays | confirmation or name input dialog | chiama | yazi-actor/src/mgr/remove.rs:34 | let confirm = confirm!( |
| 3 | Interactive overlays | Event loop and actor dispatcher | confirmed targets dispatched to remove_do or paste | chiama | yazi-actor/src/mgr/remove.rs:41 | MgrProxy::remove_do |
| 4 | Event loop and actor dispatcher | Task scheduler | queued file copy, move, delete, trash, or link job | chiama | yazi-actor/src/mgr/paste.rs:22 | cx.core.tasks.file_move |
| 5 | Task scheduler | Virtual filesystem engine | async filesystem mutation operations | chiama | yazi-scheduler/src/file/file.rs:33 | engine::same_entry |
| 6 | Virtual filesystem engine | Local filesystem | copied, moved, linked, trashed, or deleted files | scrive | yazi-vfs/src/engine/engines.rs:115 | async fn remove_file(&self) |
| 7 | Task scheduler | DDS IPC broker | batched move, copy, link, trash, and delete pump events | scrive | yazi-scheduler/src/file/file.rs:215 | Pump::push_symlink |
| 8 | Task scheduler | Task manager overlay | ongoing task queue and byte/file progress counters | legge | yazi-core/src/tasks/tasks.rs:61 | self.scheduler.ongoing.lock().values() |
| 9 | Task manager overlay | Terminal | task list modal with progress and cancellation state | trasferisce | yazi-fm/src/root.rs:32 | tasks::Tasks::new(self.core).render(area, buf) |

### Interactive shell execution and file opening

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, File manager workspace, Interactive overlays, Event loop and actor dispatcher, Task scheduler, Preview cache directory, Local external CLI tools, Local filesystem, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | File manager workspace | open (Enter/o/O), shell (;/ :), or bulk rename action |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Local external CLI tools | external opener, editor, or shell command executed |
| state change | Local filesystem | bulk-renamed files updated or --chooser-file written |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | File manager workspace | open, interactive shell, or bulk rename key command | attiva | yazi-config/preset/keymap-default.toml:66 | run = "open" |
| 2 | File manager workspace | Interactive overlays | open-with picker or shell command prompt | chiama | yazi-actor/src/mgr/open_do.rs:44 | PickProxy::show( |
| 3 | Interactive overlays | Event loop and actor dispatcher | selected opener rule or shell command string | chiama | yazi-actor/src/mgr/shell.rs:41 | Some(InputEvent::Submit(e)) |
| 4 | Event loop and actor dispatcher | Preview cache directory | temporary bulk-rename path list written before opening editor | scrive | yazi-actor/src/mgr/bulk_rename.rs:49 | YAZI.preview.tmpfile("bulk-rename") |
| 5 | Event loop and actor dispatcher | Task scheduler | ShellOpt process execution request | chiama | yazi-actor/src/mgr/open_do.rs:75 | TasksProxy::process_open(ShellOpt |
| 6 | Task scheduler | Local external CLI tools | spawned shell (sh/cmd.exe), $EDITOR, or OS opener | chiama | yazi-scheduler/src/process/process.rs:27 | super::shell(task.into()).await |
| 7 | Local external CLI tools | Terminal | inherited TTY stdio during blocking interactive commands | trasferisce | yazi-scheduler/src/process/shell.rs:23 | Stdio::inherit() |
| 8 | Event loop and actor dispatcher | Local filesystem | selected file paths written to --chooser-file when opened in chooser mode | scrive | yazi-actor/src/app/quit.rs:55 | Local::regular(p).write(s.encoded_bytes()) |

### Remote SFTP browsing and file transfer

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, operativo |
| nodes | User, Configuration directory, Configuration loader, File manager workspace, Event loop and actor dispatcher, Task scheduler, Virtual filesystem engine, Remote SFTP server, Preview cache directory |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | File manager workspace | entering or opening a remote sftp:// VFS URL |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Remote SFTP server | remote files read, uploaded, or modified over SFTP |
| state change | Preview cache directory | remote file cached locally |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Configuration directory | Configuration loader | SFTP service host, port, user, and auth settings from vfs.toml | legge | yazi-config/src/vfs/vfs.rs:46 | Xdg::config_dir().join("vfs.toml") |
| 2 | Configuration loader | Virtual filesystem engine | parsed ServiceSftp configuration and SSH_AUTH_SOCK agent path | legge | yazi-vfs/src/engine/sftp/sftp.rs:157 | let config: Arc<ServiceSftp> = VFS.service(auth)?; |
| 3 | User | File manager workspace | navigation or file download/upload on an sftp:// URL | attiva | yazi-config/preset/yazi-default.toml:63 | ya emit download --open %S |
| 4 | File manager workspace | Event loop and actor dispatcher | remote directory read or download/upload action | chiama | yazi-actor/src/mgr/download.rs:23 | fn act(cx: &mut Ctx, form: Self::Form) |
| 5 | Event loop and actor dispatcher | Task scheduler | queued remote download or upload task | chiama | yazi-actor/src/mgr/download.rs:33 | scheduler.file_download(url.clone()) |
| 6 | Task scheduler | Virtual filesystem engine | SFTP file transfer or directory listing operation | chiama | yazi-vfs/src/engine/sftp/sftp.rs:158 | let pool = Conn::pool(config.clone()) |
| 7 | Virtual filesystem engine | Remote SFTP server | pooled SSH handshake, authentication, and SFTP subsystem requests | chiama | yazi-vfs/src/engine/sftp/conn.rs:108 | channel.request_subsystem(true, "sftp") |
| 8 | Remote SFTP server | Virtual filesystem engine | remote directory entries and file byte streams | trasferisce | yazi-vfs/src/engine/sftp/conn.rs:48 | yazi_sftp::Operator::make |
| 9 | Virtual filesystem engine | Preview cache directory | downloaded remote files cached locally for preview and editing | scrive | yazi-scheduler/src/file/file.rs:379 | engine::copy(&task.target, &successor, stat, false) |

### Cross-instance remote control and pub-sub via DDS

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale, tecnico |
| nodes | User, DDS CLI commands, DDS socket file, DDS IPC broker, Event loop and actor dispatcher, Lua runtime and bindings, Preset Lua plugins |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | DDS CLI commands | ya emit, ya emit-to, ya exec, ya pub, ya pub-to, or ya sub |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Event loop and actor dispatcher | remote action executed on the target Yazi instance |
| returned value | DDS CLI commands | JSON result or live pub-sub messages printed to stdout |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | DDS CLI commands | ya emit, emit-to, exec, pub, pub-to, or sub command | attiva | yazi-cli/src/main.rs:20 | match Args::parse().command |
| 2 | DDS CLI commands | DDS socket file | line-delimited Hi/Payload/Bye message over Unix domain socket | chiama | yazi-cli/src/dds/shot.rs:25 | Stream::connect().await |
| 3 | DDS socket file | DDS IPC broker | incoming client connection and serialized DDS message | legge | yazi-dds/src/server.rs:25 | listener.accept().await |
| 4 | DDS IPC broker | Event loop and actor dispatcher | dispatched accept_payload event for target instance | chiama | yazi-dds/src/payload.rs:56 | relay!(app:accept_payload) |
| 5 | Event loop and actor dispatcher | Lua runtime and bindings | remote subscription callback lookup and Lua invocation | chiama | yazi-actor/src/app/accept_payload.rs:35 | callback.call::<()>(body.clone()) |
| 6 | Lua runtime and bindings | Preset Lua plugins | dds-emit or dds-exec message handled by dds.lua | chiama | yazi-plugin/preset/plugins/dds.lua:20 | ps.sub_remote("dds-emit" |
| 7 | Preset Lua plugins | DDS IPC broker | dds-exec-result JSON reply published back to caller | scrive | yazi-plugin/preset/plugins/dds.lua:25 | ps.pub_to(t[1], "dds-exec-result" |
| 8 | DDS IPC broker | DDS CLI commands | subscribed event stream or JSON execution result | trasferisce | yazi-cli/src/dds/exec.rs:62 | Some(kind) if kind == reply_kind |

### Cross-instance state persistence

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati, tecnico |
| nodes | Event loop and actor dispatcher, DDS IPC broker, DDS persisted state, State and log directory, Local filesystem |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Event loop and actor dispatcher | yank action or quit command |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | State and log directory | persisted .dds state file updated on disk |
| state change | Local filesystem | final cwd saved to --cwd-file when configured |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Event loop and actor dispatcher | DDS IPC broker | @yank state published on yank/unyank | scrive | yazi-core/src/mgr/yanked.rs:85 | Pubsub::pub_after_yank |
| 2 | DDS IPC broker | DDS persisted state | updated @-prefixed key stored in server state map | scrive | yazi-dds/src/server.rs:76 | STATE.set(kind, sender, body) |
| 3 | DDS persisted state | State and log directory | sorted @-state entries drained to .dds on shutdown | stessa informazione | yazi-dds/src/state.rs:64 | RwFile::create(state_dir.join(".dds")) |
| 4 | Event loop and actor dispatcher | DDS persisted state | drain trigger during application quit | chiama | yazi-actor/src/app/quit.rs:32 | yazi_dds::STATE.drain() |
| 5 | Event loop and actor dispatcher | Local filesystem | final working directory written to --cwd-file on quit | scrive | yazi-actor/src/app/quit.rs:49 | Local::regular(p).write(cwd.to_strand().encoded_bytes()) |

### Plugin and flavor package installation from GitHub

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | User, Package manager, Configuration directory, GitHub, Local external CLI tools, Package cache directory, Lua runtime and bindings |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Package manager | ya pkg add, install, upgrade, or delete |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Configuration directory | plugins/ or flavors/ deployed and package.toml updated with revision and hash |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Package manager | ya pkg add, install, upgrade, or delete command | attiva | yazi-cli/src/main.rs:52 | Command::Pkg(cmd) |
| 2 | Configuration directory | Package manager | existing plugin and flavor pins from package.toml | legge | yazi-cli/src/package/package.rs:18 | Local::regular(&Self::toml()).read_to_string() |
| 3 | Package manager | Local external CLI tools | git clone, fetch, checkout, and rev-parse invocations | chiama | yazi-cli/src/package/git.rs:96 | Command::new("git") |
| 4 | Local external CLI tools | GitHub | HTTPS Git clone or fetch of https://github.com/<owner>/<repo>.git | chiama | yazi-cli/src/package/dependency.rs:32 | https://github.com/{}.git |
| 5 | GitHub | Package cache directory | cloned repository checkout cached under packages/<xxhash> | trasferisce | yazi-cli/src/package/add.rs:14 | Git::clone(&self.remote(), &path) |
| 6 | Package cache directory | Package manager | materialized Lua plugin or flavor source and asset files | legge | yazi-cli/src/package/deploy.rs:12 | self.local().join(&self.child) |
| 7 | Package manager | Configuration directory | deployed plugins/*.yazi or flavors/*.yazi files and updated package.toml | scrive | yazi-cli/src/package/package.rs:135 | Local::regular(&Self::toml()).write(s) |
| 8 | Configuration directory | Lua runtime and bindings | installed user Lua plugins loaded on demand | legge | yazi-runner/src/loader/loader.rs:107 | Xdg::config_dir().join(format!("plugins/{plugin}.yazi/{entry}.lua")) |

### Preview cache clearing and environment diagnostics

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale, tecnico |
| nodes | User, CLI diagnostics and cache commands, Configuration loader, Configuration directory, Preview cache directory, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI diagnostics and cache commands | ya cache clear or ya env |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Preview cache directory | cached previews removed when using default cache_dir |
| shown value | Terminal | diagnostic report of Yazi, config, terminal emulator, adapter, and tool versions |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | CLI diagnostics and cache commands | ya cache clear or ya env command | attiva | yazi-cli/src/main.rs:91 | Command::Cache(cmd) |
| 2 | CLI diagnostics and cache commands | Configuration loader | configuration load for preview.cache_dir and flavor settings | chiama | yazi-cli/src/main.rs:93 | yazi_config::setup()? |
| 3 | Configuration directory | Configuration loader | user yazi.toml and theme.toml settings | legge | yazi-config/src/lib.rs:38 | yazi::Yazi::read() |
| 4 | CLI diagnostics and cache commands | Preview cache directory | recursive removal of default preview cache directory | scrive | yazi-cli/src/cache/clear.rs:13 | std::fs::remove_dir_all(path)? |
| 5 | CLI diagnostics and cache commands | Terminal | emulator probe and formatted diagnostic report | chiama | yazi-cli/src/env/env.rs:18 | Emulator::probe().await? |

### Workspace CI testing, linting, and Nix caching

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, CI test and check workflows, Distribution packages, Cachix |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI test and check workflows | push to main or pull request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | CI test and check workflows | pass/fail status for Linux, macOS, Windows, FreeBSD tests, clippy, rustfmt, and stylua |
| state change | Cachix | Nix flake build outputs cached |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | push to main or pull request | attiva | .github/workflows/test.yml:4 | push: |
| 2 | Github Actions | CI test and check workflows | matrix test, clippy, rustfmt, stylua, and Nix flake jobs | attiva | .github/workflows/test.yml:21 | os: [ubuntu-latest, windows-latest, macos-latest] |
| 3 | CI test and check workflows | Distribution packages | nix build -L against flake.nix | chiama | .github/workflows/cachix.yml:30 | nix build -L |
| 4 | CI test and check workflows | Cachix | built Nix store paths pushed to yazi cache | scrive | .github/workflows/cachix.yml:24 | cachix/cachix-action@v17 |

### Cross-platform release packaging and distribution

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, Release and publish workflows, GitHub Container Registry, Build xtask tool, Distribution packages, crates.io, GitHub, Snap Store, WinGet |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Release and publish workflows | push to main, version tag v*.*.*, workflow_dispatch, or published GitHub release |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | nightly or draft GitHub Release created and APT build dispatched |
| state change | Snap Store | Snap uploaded or promoted to stable |
| state change | WinGet | WinGet manifest updated for sxyazi.yazi |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | version tag v*.*.*, push to main, or published release | attiva | .github/workflows/draft.yml:6 | tags: ["v[0-9]+.[0-9]+.[0-9]+"] |
| 2 | Github Actions | Release and publish workflows | draft.yml and publish.yml release jobs | attiva | .github/workflows/draft.yml:16 | build-unix: |
| 3 | Release and publish workflows | GitHub Container Registry | cross-rs Linux musl build container images | usa | .github/workflows/draft.yml:109 | ghcr.io/cross-rs/ |
| 4 | Release and publish workflows | Build xtask tool | scripts/build.sh and cargo xtask dist cross-compilation | chiama | .github/workflows/draft.yml:93 | cargo xtask dist --target |
| 5 | Build xtask tool | crates.io | cargo install cargo-deb during Linux archive packaging | usa | yazi-build/src/dest.rs:35 | args(["install", "cargo-deb"]) |
| 6 | Build xtask tool | Distribution packages | Debian .deb metadata (yazi-packing) and shell completions from assets/ | usa | yazi-build/src/dest.rs:40 | "yazi-packing" |
| 7 | Release and publish workflows | Distribution packages | snapcraft and WiX MSI installer builds | chiama | .github/workflows/draft.yml:190 | wix build assets/msi.wxs |
| 8 | Release and publish workflows | GitHub | draft/nightly releases, shipped tag, and yazi-rs/builds APT dispatch | scrive | .github/workflows/draft.yml:236 | softprops/action-gh-release@v3 |
| 9 | Release and publish workflows | Snap Store | snap package upload to edge/candidate and promotion to stable | scrive | .github/workflows/publish.yml:63 | snapcraft promote yazi |
| 10 | Release and publish workflows | WinGet | sxyazi.yazi Windows zip and MSI release submission | scrive | .github/workflows/publish.yml:48 | vedantmgoyal9/winget-releaser@main |

### Automated dependency and issue maintenance

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Dependabot, Github Actions, Issue and dependency bots, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Dependabot | weekly |
| orario | Issue and dependency bots | daily cron (lock.yml), hourly cron (no-response.yml), and issue/PR events |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | dependency PRs opened and inactive issues locked or closed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Issue and dependency bots | Dependabot | weekly github-actions update schedule | legge | .github/dependabot.yml:3 | package-ecosystem: "github-actions" |
| 2 | Dependabot | GitHub | automated pull requests updating workflow action versions | scrive | .github/dependabot.yml:9 | commit-message: |
| 3 | Github Actions | Issue and dependency bots | daily cron (lock.yml) and hourly cron (no-response.yml) schedules for thread locking and issue triage | attiva | .github/workflows/lock.yml:5 | cron: "5 3 * * *" |
| 4 | Issue and dependency bots | GitHub | issue/PR validation, labeling, closing, and locking updates | scrive | .github/workflows/no-response.yml:15 | lee-dohm/no-response@v0.5.0 |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | yes |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| cargo-crate | yazi-actor | yazi-actor/Cargo.toml |
| cargo-crate | yazi-adapter | yazi-adapter/Cargo.toml |
| cargo-crate | yazi-binding | yazi-binding/Cargo.toml |
| cargo-crate | yazi-boot | yazi-boot/Cargo.toml |
| cargo-crate | yazi-build | yazi-build/Cargo.toml |
| cargo-crate | yazi-cli | yazi-cli/Cargo.toml |
| cargo-crate | yazi-codegen | yazi-codegen/Cargo.toml |
| cargo-crate | yazi-config | yazi-config/Cargo.toml |
| cargo-crate | yazi-core | yazi-core/Cargo.toml |
| cargo-crate | yazi-dds | yazi-dds/Cargo.toml |
| cargo-crate | yazi-emulator | yazi-emulator/Cargo.toml |
| cargo-crate | yazi-ffi | yazi-ffi/Cargo.toml |
| cargo-crate | yazi-fm | yazi-fm/Cargo.toml |
| cargo-crate | yazi-fs | yazi-fs/Cargo.toml |
| cargo-crate | yazi-headless | yazi-headless/Cargo.toml |
| cargo-crate | yazi-macro | yazi-macro/Cargo.toml |
| cargo-crate | yazi-packing | yazi-packing/Cargo.toml |
| cargo-crate | yazi-parser | yazi-parser/Cargo.toml |
| cargo-crate | yazi-plugin | yazi-plugin/Cargo.toml |
| cargo-crate | yazi-proxy | yazi-proxy/Cargo.toml |
| cargo-crate | yazi-runner | yazi-runner/Cargo.toml |
| cargo-crate | yazi-scheduler | yazi-scheduler/Cargo.toml |
| cargo-crate | yazi-sftp | yazi-sftp/Cargo.toml |
| cargo-crate | yazi-shared | yazi-shared/Cargo.toml |
| cargo-crate | yazi-shim | yazi-shim/Cargo.toml |
| cargo-crate | yazi-term | yazi-term/Cargo.toml |
| cargo-crate | yazi-tty | yazi-tty/Cargo.toml |
| cargo-crate | yazi-tui | yazi-tui/Cargo.toml |
| cargo-crate | yazi-version | yazi-version/Cargo.toml |
| cargo-crate | yazi-vfs | yazi-vfs/Cargo.toml |
| cargo-crate | yazi-watcher | yazi-watcher/Cargo.toml |
| cargo-crate | yazi-widgets | yazi-widgets/Cargo.toml |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | languages | technologies | description | lockfile | toolchains | test | start |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | support | workspace |  | no | . | cargo | Cargo.toml | rust |  | Cargo workspace root aggregating the crates of yazi. |  |  |  |  |
| yazi-actor | module | library |  | no | yazi-actor | cargo | yazi-actor/Cargo.toml | rust | cargo, lua, mlua, ratatui, rust, tokio | Actor layer of Yazi: the handlers that carry out the file manager's commands on its state. | Cargo.lock | `[{"tool": "rust", "version": "1.99.0", "declared_in": "Cargo.toml:13"}]` | `{"command": "cargo test -p yazi-actor", "declared_in": "AGENTS.md:61", "runner": "cargo test", "source": "convention"}` |  |
| yazi-adapter | module | library |  | no | yazi-adapter | cargo | yazi-adapter/Cargo.toml | rust | ansi-to-tui, cargo, image, ratatui, rust, tokio | Image adapter of Yazi: shows images in the terminal through the Kitty, iTerm2, Sixel and other protocols. | Cargo.lock | `[{"tool": "rust", "version": "1.99.0", "declared_in": "Cargo.toml:13"}]` |  |  |
| yazi-binding | module | library |  | no | yazi-binding | cargo | yazi-binding/Cargo.toml | rust, lua | ansi-to-tui, cargo, hyper, image, lua, mlua, ratatui, reqwest, rust, serde, tokio | Lua bindings of Yazi: exposes its types and functions to the Lua plugin runtime. | Cargo.lock | `[{"tool": "rust", "version": "1.99.0", "declared_in": "Cargo.toml:13"}]` | `{"command": "cargo test -p yazi-binding", "declared_in": "AGENTS.md:61", "runner": "cargo test", "source": "convention"}` |  |
| yazi-boot | module | library |  | no | yazi-boot | cargo | yazi-boot/Cargo.toml | rust | cargo, clap, rust | Bootstrapper of Yazi: parses the startup arguments and prepares the paths and state the program starts with. | Cargo.lock | `[{"tool": "rust", "version": "1.99.0", "declared_in": "Cargo.toml:13"}]` |  |  |
| yazi-build | support | tooling |  | no | yazi-build | cargo | yazi-build/Cargo.toml | rust | cargo, rust | Yazi's build system, run as cargo xtask: builds, packages and installs the yazi and ya binaries. | Cargo.lock | `[{"tool": "rust", "version": "1.99.0", "declared_in": "Cargo.toml:13"}]` |  | `{"command": "cargo xtask --help", "declared_in": ".cargo/config.toml:2"}` |
| yazi-cli | module | cli |  | yes | yazi-cli | cargo | yazi-cli/Cargo.toml | rust | cargo, clap, clap_complete, regex, rust, serde, serde_json, tokio, toml | The ya command line: sends DDS messages to running Yazi instances and manages plugin and flavor packages. | Cargo.lock | `[{"tool": "rust", "version": "1.99.0", "declared_in": "Cargo.toml:13"}]` |  | `{"command": "cargo run --bin ya -- --help", "declared_in": "yazi-cli/Cargo.toml:2"}` |
| yazi-codegen | module | plugin |  | no | yazi-codegen | cargo | yazi-codegen/Cargo.toml | rust | cargo, proc-macro2, quote, rust, syn | Procedural macro crate of Yazi: generates code for its crates at compile time. | Cargo.lock | `[{"tool": "rust", "version": "1.99.0", "declared_in": "Cargo.toml:13"}]` |  |  |
| yazi-config | module | library |  | no | yazi-config | cargo | yazi-config/Cargo.toml | rust, toml | cargo, globset, lua, mlua, ratatui, regex, rust, serde, tokio, toml | Configuration parser of Yazi: reads yazi.toml, keymap.toml, theme.toml and the other settings files. | Cargo.lock | `[{"tool": "rust", "version": "1.99.0", "declared_in": "Cargo.toml:13"}]` | `{"command": "cargo test -p yazi-config", "declared_in": "AGENTS.md:61", "runner": "cargo test", "source": "convention"}` |  |
| yazi-core | module | library |  | no | yazi-core | cargo | yazi-core/Cargo.toml | rust | cargo, lua, mlua, ratatui, rust, serde, syntect, tokio | Core logic of Yazi: the manager, tabs, tasks and the other state of the file manager. | Cargo.lock | `[{"tool": "rust", "version": "1.99.0", "declared_in": "Cargo.toml:13"}]` | `{"command": "cargo test -p yazi-core", "declared_in": "AGENTS.md:61", "runner": "cargo test", "source": "convention"}` |  |
| yazi-dds | module | library |  | no | yazi-dds | cargo | yazi-dds/Cargo.toml | rust | cargo, lua, mlua, rust, serde, serde_json, tokio, uds_windows | Data distribution service of Yazi: the IPC events and messages between instances and with ya. | Cargo.lock | `[{"tool": "rust", "version": "1.99.0", "declared_in": "Cargo.toml:13"}]` |  |  |
| yazi-emulator | module | library |  | no | yazi-emulator | cargo | yazi-emulator/Cargo.toml | rust | cargo, rust, tokio | Terminal emulator database of Yazi: detects the terminal and its capabilities. | Cargo.lock | `[{"tool": "rust", "version": "1.99.0", "declared_in": "Cargo.toml:13"}]` |  |  |
| yazi-ffi | module | library |  | no | yazi-ffi | cargo | yazi-ffi/Cargo.toml | rust | cargo, lua, mlua, rust, serde, tokio | Foreign function interface of Yazi to system libraries. | Cargo.lock | `[{"tool": "rust", "version": "1.99.0", "declared_in": "Cargo.toml:13"}]` |  |  |
| yazi-fm | module | app | tui | yes | yazi-fm | cargo | yazi-fm/Cargo.toml | rust | cargo, clap, clap_complete, lua, mlua, ratatui, rust, signal-hook-tokio, tikv-jemallocator, tokio, tracing, tracing-appender, tracing-subscriber | The yazi program: the Ratatui terminal file manager. | Cargo.lock | `[{"tool": "rust", "version": "1.99.0", "declared_in": "Cargo.toml:13"}]` |  | `{"command": "cargo run --bin yazi", "declared_in": "yazi-fm/Cargo.toml:2"}` |
| yazi-fs | module | library |  | no | yazi-fs | cargo | yazi-fs/Cargo.toml | rust | cargo, cfg_aliases, lua, mlua, regex, rust, serde, tokio, trash | File system layer of Yazi: files, folders, sorting, filters and operations on local paths. | Cargo.lock | `[{"tool": "rust", "version": "1.99.0", "declared_in": "Cargo.toml:13"}]` | `{"command": "cargo test -p yazi-fs", "declared_in": "AGENTS.md:61", "runner": "cargo test", "source": "convention"}` |  |
| yazi-headless | module | library |  | no | yazi-headless | cargo | yazi-headless/Cargo.toml | rust | cargo, rust, tokio | Headless initialisation of Yazi: sets up its shared services, config, DDS and plugins without the terminal interface, for ya and completions. | Cargo.lock | `[{"tool": "rust", "version": "1.99.0", "declared_in": "Cargo.toml:13"}]` |  |  |
| yazi-macro | module | library |  | no | yazi-macro | cargo | yazi-macro/Cargo.toml | rust | cargo, rust | Declarative macros shared by Yazi's crates. | Cargo.lock | `[{"tool": "rust", "version": "1.99.0", "declared_in": "Cargo.toml:13"}]` |  |  |
| yazi-packing | support | config |  | no | yazi-packing | cargo | yazi-packing/Cargo.toml | rust | cargo, cargo-deb, rust | Packaging metadata crate with an empty library: the cargo-deb settings for Yazi's Debian package. | Cargo.lock | `[{"tool": "rust", "version": "1.99.0", "declared_in": "Cargo.toml:13"}]` |  |  |
| yazi-parser | module | library |  | no | yazi-parser | cargo | yazi-parser/Cargo.toml | rust | cargo, lua, mlua, ratatui, rust, serde, tokio | Parser of Yazi's command and form arguments. | Cargo.lock | `[{"tool": "rust", "version": "1.99.0", "declared_in": "Cargo.toml:13"}]` |  |  |
| yazi-plugin | module | library |  | no | yazi-plugin | cargo | yazi-plugin/Cargo.toml | rust, lua | ansi-to-tui, cargo, lua, mlua, ratatui, reqwest, rust, serde_json, tokio | Plugin system of Yazi: the Lua runtime that loads built-in and user plugins, previewers and fetchers. | Cargo.lock | `[{"tool": "rust", "version": "1.99.0", "declared_in": "Cargo.toml:13"}]` | `{"command": "cargo test -p yazi-plugin", "declared_in": "AGENTS.md:61", "runner": "cargo test", "source": "convention"}` |  |
| yazi-proxy | module | library |  | no | yazi-proxy | cargo | yazi-proxy/Cargo.toml | rust | cargo, rust, tokio | Event proxy of Yazi: sends commands to the other layers of the program. | Cargo.lock | `[{"tool": "rust", "version": "1.99.0", "declared_in": "Cargo.toml:13"}]` |  |  |
| yazi-runner | module | library |  | no | yazi-runner | cargo | yazi-runner/Cargo.toml | rust | cargo, lua, mlua, rust, syntect, tokio | Lua runner of Yazi: runs plugin code for previewers, preloaders and other isolated tasks. | Cargo.lock | `[{"tool": "rust", "version": "1.99.0", "declared_in": "Cargo.toml:13"}]` |  |  |
| yazi-scheduler | module | library |  | no | yazi-scheduler | cargo | yazi-scheduler/Cargo.toml | rust | async-priority-channel, cargo, lua, mlua, rust, serde, tokio | Task scheduler of Yazi: queues and runs file operations, plugins and preloads in the background. | Cargo.lock | `[{"tool": "rust", "version": "1.99.0", "declared_in": "Cargo.toml:13"}]` |  |  |
| yazi-sftp | module | library |  | no | yazi-sftp | cargo | yazi-sftp/Cargo.toml | rust | cargo, russh, rust, serde, tokio | SFTP client of Yazi, used by its virtual file system for remote servers. | Cargo.lock | `[{"tool": "rust", "version": "1.99.0", "declared_in": "Cargo.toml:13"}]` |  |  |
| yazi-shared | module | library |  | no | yazi-shared | cargo | yazi-shared/Cargo.toml | rust | cargo, clap, lua, mlua, rust, serde, tokio | Shared library of Yazi: common types, URLs, events and helpers. | Cargo.lock | `[{"tool": "rust", "version": "1.99.0", "declared_in": "Cargo.toml:13"}]` | `{"command": "cargo test -p yazi-shared", "declared_in": "AGENTS.md:61", "runner": "cargo test", "source": "convention"}` |  |
| yazi-shim | module | library |  | no | yazi-shim | cargo | yazi-shim/Cargo.toml | rust | cargo, clap, clap_complete, lua, mlua, ratatui, rust, rustls, serde, tokio, toml, uds_windows | Shims of Yazi over third-party crates. | Cargo.lock | `[{"tool": "rust", "version": "1.99.0", "declared_in": "Cargo.toml:13"}]` | `{"command": "cargo test -p yazi-shim", "declared_in": "AGENTS.md:61", "runner": "cargo test", "source": "convention"}` |  |
| yazi-term | module | library |  | no | yazi-term | cargo | yazi-term/Cargo.toml | rust | cargo, lua, mlua, rust, serde, signal-hook, tokio | Cross-platform virtual terminal of Yazi. | Cargo.lock | `[{"tool": "rust", "version": "1.99.0", "declared_in": "Cargo.toml:13"}]` |  |  |
| yazi-tty | module | library |  | no | yazi-tty | cargo | yazi-tty/Cargo.toml | rust | cargo, lua, mlua, ratatui, rust | TTY access layer of Yazi: reads and writes the terminal device. | Cargo.lock | `[{"tool": "rust", "version": "1.99.0", "declared_in": "Cargo.toml:13"}]` |  |  |
| yazi-tui | module | library |  | no | yazi-tui | cargo | yazi-tui/Cargo.toml | rust | cargo, ratatui, rust, tokio | Terminal user interface layer of Yazi on Ratatui. | Cargo.lock | `[{"tool": "rust", "version": "1.99.0", "declared_in": "Cargo.toml:13"}]` |  |  |
| yazi-version | module | library |  | no | yazi-version | cargo | yazi-version/Cargo.toml | rust | cargo, rust, vergen-gitcl | Version information of Yazi, from the build and git. | Cargo.lock | `[{"tool": "rust", "version": "1.99.0", "declared_in": "Cargo.toml:13"}]` |  |  |
| yazi-vfs | module | library |  | no | yazi-vfs | cargo | yazi-vfs/Cargo.toml | rust | cargo, deadpool, lua, mlua, russh, rust, tokio | Virtual file system of Yazi: local and SFTP providers behind one interface. | Cargo.lock | `[{"tool": "rust", "version": "1.99.0", "declared_in": "Cargo.toml:13"}]` | `{"command": "cargo test -p yazi-vfs", "declared_in": "AGENTS.md:61", "runner": "cargo test", "source": "convention"}` |  |
| yazi-watcher | module | library |  | no | yazi-watcher | cargo | yazi-watcher/Cargo.toml | rust | cargo, notify, rust, tokio | File watcher of Yazi: reloads folders and files when they change. | Cargo.lock | `[{"tool": "rust", "version": "1.99.0", "declared_in": "Cargo.toml:13"}]` |  |  |
| yazi-widgets | module | library |  | no | yazi-widgets | cargo | yazi-widgets/Cargo.toml | rust | cargo, clipboard-win, lua, mlua, ratatui, rust, serde, tokio | User interface widgets of Yazi: input, clipboard and other reusable components. | Cargo.lock | `[{"tool": "rust", "version": "1.99.0", "declared_in": "Cargo.toml:13"}]` |  |  |

## 7. Edges between modules

| kind | from | to | declared_in | via |
| --- | --- | --- | --- | --- |
| dependency | yazi-actor | yazi-binding | yazi-actor/Cargo.toml | cargo-dependency |
| dependency | yazi-actor | yazi-boot | yazi-actor/Cargo.toml | cargo-dependency |
| dependency | yazi-actor | yazi-config | yazi-actor/Cargo.toml | cargo-dependency |
| dependency | yazi-actor | yazi-core | yazi-actor/Cargo.toml | cargo-dependency |
| dependency | yazi-actor | yazi-dds | yazi-actor/Cargo.toml | cargo-dependency |
| dependency | yazi-actor | yazi-emulator | yazi-actor/Cargo.toml | cargo-dependency |
| dependency | yazi-actor | yazi-fs | yazi-actor/Cargo.toml | cargo-dependency |
| dependency | yazi-actor | yazi-macro | yazi-actor/Cargo.toml | cargo-dependency |
| dependency | yazi-actor | yazi-parser | yazi-actor/Cargo.toml | cargo-dependency |
| dependency | yazi-actor | yazi-plugin | yazi-actor/Cargo.toml | cargo-dependency |
| dependency | yazi-actor | yazi-proxy | yazi-actor/Cargo.toml | cargo-dependency |
| dependency | yazi-actor | yazi-runner | yazi-actor/Cargo.toml | cargo-dependency |
| dependency | yazi-actor | yazi-scheduler | yazi-actor/Cargo.toml | cargo-dependency |
| dependency | yazi-actor | yazi-shared | yazi-actor/Cargo.toml | cargo-dependency |
| dependency | yazi-actor | yazi-shim | yazi-actor/Cargo.toml | cargo-dependency |
| dependency | yazi-actor | yazi-term | yazi-actor/Cargo.toml | cargo-dependency |
| dependency | yazi-actor | yazi-tty | yazi-actor/Cargo.toml | cargo-dependency |
| dependency | yazi-actor | yazi-tui | yazi-actor/Cargo.toml | cargo-dependency |
| dependency | yazi-actor | yazi-vfs | yazi-actor/Cargo.toml | cargo-dependency |
| dependency | yazi-actor | yazi-watcher | yazi-actor/Cargo.toml | cargo-dependency |
| dependency | yazi-actor | yazi-widgets | yazi-actor/Cargo.toml | cargo-dependency |
| dependency | yazi-adapter | yazi-config | yazi-adapter/Cargo.toml | cargo-dependency |
| dependency | yazi-adapter | yazi-emulator | yazi-adapter/Cargo.toml | cargo-dependency |
| dependency | yazi-adapter | yazi-ffi | yazi-adapter/Cargo.toml | cargo-dependency |
| dependency | yazi-adapter | yazi-fs | yazi-adapter/Cargo.toml | cargo-dependency |
| dependency | yazi-adapter | yazi-macro | yazi-adapter/Cargo.toml | cargo-dependency |
| dependency | yazi-adapter | yazi-shared | yazi-adapter/Cargo.toml | cargo-dependency |
| dependency | yazi-adapter | yazi-shim | yazi-adapter/Cargo.toml | cargo-dependency |
| dependency | yazi-adapter | yazi-tty | yazi-adapter/Cargo.toml | cargo-dependency |
| dependency | yazi-adapter | yazi-widgets | yazi-adapter/Cargo.toml | cargo-dependency |
| dependency | yazi-binding | yazi-codegen | yazi-binding/Cargo.toml | cargo-dependency |
| dependency | yazi-binding | yazi-ffi | yazi-binding/Cargo.toml | cargo-dependency |
| dependency | yazi-binding | yazi-macro | yazi-binding/Cargo.toml | cargo-dependency |
| dependency | yazi-binding | yazi-shared | yazi-binding/Cargo.toml | cargo-dependency |
| dependency | yazi-binding | yazi-shim | yazi-binding/Cargo.toml | cargo-dependency |
| dependency | yazi-boot | yazi-fs | yazi-boot/Cargo.toml | cargo-dependency |
| dependency | yazi-boot | yazi-macro | yazi-boot/Cargo.toml | cargo-dependency |
| dependency | yazi-boot | yazi-shared | yazi-boot/Cargo.toml | cargo-dependency |
| dependency | yazi-boot | yazi-shim | yazi-boot/Cargo.toml | cargo-dependency |
| dependency | yazi-build | yazi-macro | yazi-build/Cargo.toml | cargo-dependency |
| build-dependency | yazi-build | yazi-tty | yazi-build/Cargo.toml | cargo-build-dependency |
| dependency | yazi-cli | yazi-adapter | yazi-cli/Cargo.toml | cargo-dependency |
| dependency | yazi-cli | yazi-boot | yazi-cli/Cargo.toml | cargo-dependency |
| dependency | yazi-cli | yazi-config | yazi-cli/Cargo.toml | cargo-dependency |
| dependency | yazi-cli | yazi-dds | yazi-cli/Cargo.toml | cargo-dependency |
| dependency | yazi-cli | yazi-emulator | yazi-cli/Cargo.toml | cargo-dependency |
| dependency | yazi-cli | yazi-fs | yazi-cli/Cargo.toml | cargo-dependency |
| dependency | yazi-cli | yazi-headless | yazi-cli/Cargo.toml | cargo-dependency |
| dependency | yazi-cli | yazi-macro | yazi-cli/Cargo.toml | cargo-dependency |
| dependency | yazi-cli | yazi-shared | yazi-cli/Cargo.toml | cargo-dependency |
| dependency | yazi-cli | yazi-shim | yazi-cli/Cargo.toml | cargo-dependency |
| dependency | yazi-cli | yazi-term | yazi-cli/Cargo.toml | cargo-dependency |
| dependency | yazi-cli | yazi-tty | yazi-cli/Cargo.toml | cargo-dependency |
| dependency | yazi-cli | yazi-version | yazi-cli/Cargo.toml | cargo-dependency |
| dependency | yazi-config | yazi-binding | yazi-config/Cargo.toml | cargo-dependency |
| dependency | yazi-config | yazi-codegen | yazi-config/Cargo.toml | cargo-dependency |
| dependency | yazi-config | yazi-fs | yazi-config/Cargo.toml | cargo-dependency |
| dependency | yazi-config | yazi-macro | yazi-config/Cargo.toml | cargo-dependency |
| dependency | yazi-config | yazi-shared | yazi-config/Cargo.toml | cargo-dependency |
| dependency | yazi-config | yazi-shim | yazi-config/Cargo.toml | cargo-dependency |
| dependency | yazi-config | yazi-term | yazi-config/Cargo.toml | cargo-dependency |
| dependency | yazi-config | yazi-tty | yazi-config/Cargo.toml | cargo-dependency |
| dependency | yazi-config | yazi-widgets | yazi-config/Cargo.toml | cargo-dependency |
| dependency | yazi-core | yazi-adapter | yazi-core/Cargo.toml | cargo-dependency |
| dependency | yazi-core | yazi-binding | yazi-core/Cargo.toml | cargo-dependency |
| dependency | yazi-core | yazi-config | yazi-core/Cargo.toml | cargo-dependency |
| dependency | yazi-core | yazi-dds | yazi-core/Cargo.toml | cargo-dependency |
| dependency | yazi-core | yazi-fs | yazi-core/Cargo.toml | cargo-dependency |
| dependency | yazi-core | yazi-macro | yazi-core/Cargo.toml | cargo-dependency |
| dependency | yazi-core | yazi-runner | yazi-core/Cargo.toml | cargo-dependency |
| dependency | yazi-core | yazi-scheduler | yazi-core/Cargo.toml | cargo-dependency |
| dependency | yazi-core | yazi-shared | yazi-core/Cargo.toml | cargo-dependency |
| dependency | yazi-core | yazi-shim | yazi-core/Cargo.toml | cargo-dependency |
| dependency | yazi-core | yazi-term | yazi-core/Cargo.toml | cargo-dependency |
| dependency | yazi-core | yazi-tui | yazi-core/Cargo.toml | cargo-dependency |
| dependency | yazi-core | yazi-tty | yazi-core/Cargo.toml | cargo-dependency |
| dependency | yazi-core | yazi-watcher | yazi-core/Cargo.toml | cargo-dependency |
| dependency | yazi-core | yazi-widgets | yazi-core/Cargo.toml | cargo-dependency |
| dependency | yazi-dds | yazi-boot | yazi-dds/Cargo.toml | cargo-dependency |
| dependency | yazi-dds | yazi-fs | yazi-dds/Cargo.toml | cargo-dependency |
| dependency | yazi-dds | yazi-macro | yazi-dds/Cargo.toml | cargo-dependency |
| dependency | yazi-dds | yazi-shared | yazi-dds/Cargo.toml | cargo-dependency |
| dependency | yazi-dds | yazi-shim | yazi-dds/Cargo.toml | cargo-dependency |
| dependency | yazi-dds | yazi-version | yazi-dds/Cargo.toml | cargo-dependency |
| dependency | yazi-emulator | yazi-macro | yazi-emulator/Cargo.toml | cargo-dependency |
| dependency | yazi-emulator | yazi-shared | yazi-emulator/Cargo.toml | cargo-dependency |
| dependency | yazi-emulator | yazi-shim | yazi-emulator/Cargo.toml | cargo-dependency |
| dependency | yazi-emulator | yazi-term | yazi-emulator/Cargo.toml | cargo-dependency |
| dependency | yazi-emulator | yazi-tty | yazi-emulator/Cargo.toml | cargo-dependency |
| dependency | yazi-ffi | yazi-macro | yazi-ffi/Cargo.toml | cargo-dependency |
| dependency | yazi-ffi | yazi-shim | yazi-ffi/Cargo.toml | cargo-dependency |
| dependency | yazi-fm | yazi-actor | yazi-fm/Cargo.toml | cargo-dependency |
| dependency | yazi-fm | yazi-adapter | yazi-fm/Cargo.toml | cargo-dependency |
| dependency | yazi-fm | yazi-binding | yazi-fm/Cargo.toml | cargo-dependency |
| dependency | yazi-fm | yazi-boot | yazi-fm/Cargo.toml | cargo-dependency |
| dependency | yazi-fm | yazi-config | yazi-fm/Cargo.toml | cargo-dependency |
| dependency | yazi-fm | yazi-core | yazi-fm/Cargo.toml | cargo-dependency |
| dependency | yazi-fm | yazi-dds | yazi-fm/Cargo.toml | cargo-dependency |
| dependency | yazi-fm | yazi-emulator | yazi-fm/Cargo.toml | cargo-dependency |
| dependency | yazi-fm | yazi-ffi | yazi-fm/Cargo.toml | cargo-dependency |
| dependency | yazi-fm | yazi-fs | yazi-fm/Cargo.toml | cargo-dependency |
| dependency | yazi-fm | yazi-headless | yazi-fm/Cargo.toml | cargo-dependency |
| dependency | yazi-fm | yazi-macro | yazi-fm/Cargo.toml | cargo-dependency |
| dependency | yazi-fm | yazi-plugin | yazi-fm/Cargo.toml | cargo-dependency |
| dependency | yazi-fm | yazi-proxy | yazi-fm/Cargo.toml | cargo-dependency |
| dependency | yazi-fm | yazi-scheduler | yazi-fm/Cargo.toml | cargo-dependency |
| dependency | yazi-fm | yazi-shared | yazi-fm/Cargo.toml | cargo-dependency |
| dependency | yazi-fm | yazi-shim | yazi-fm/Cargo.toml | cargo-dependency |
| dependency | yazi-fm | yazi-term | yazi-fm/Cargo.toml | cargo-dependency |
| dependency | yazi-fm | yazi-tty | yazi-fm/Cargo.toml | cargo-dependency |
| dependency | yazi-fm | yazi-tui | yazi-fm/Cargo.toml | cargo-dependency |
| dependency | yazi-fm | yazi-vfs | yazi-fm/Cargo.toml | cargo-dependency |
| dependency | yazi-fm | yazi-version | yazi-fm/Cargo.toml | cargo-dependency |
| dependency | yazi-fm | yazi-watcher | yazi-fm/Cargo.toml | cargo-dependency |
| dependency | yazi-fm | yazi-widgets | yazi-fm/Cargo.toml | cargo-dependency |
| dependency | yazi-fs | yazi-binding | yazi-fs/Cargo.toml | cargo-dependency |
| dependency | yazi-fs | yazi-codegen | yazi-fs/Cargo.toml | cargo-dependency |
| dependency | yazi-fs | yazi-ffi | yazi-fs/Cargo.toml | cargo-dependency |
| dependency | yazi-fs | yazi-macro | yazi-fs/Cargo.toml | cargo-dependency |
| dependency | yazi-fs | yazi-shared | yazi-fs/Cargo.toml | cargo-dependency |
| dependency | yazi-fs | yazi-shim | yazi-fs/Cargo.toml | cargo-dependency |
| dependency | yazi-headless | yazi-boot | yazi-headless/Cargo.toml | cargo-dependency |
| dependency | yazi-headless | yazi-config | yazi-headless/Cargo.toml | cargo-dependency |
| dependency | yazi-headless | yazi-dds | yazi-headless/Cargo.toml | cargo-dependency |
| dependency | yazi-headless | yazi-fs | yazi-headless/Cargo.toml | cargo-dependency |
| dependency | yazi-headless | yazi-macro | yazi-headless/Cargo.toml | cargo-dependency |
| dependency | yazi-headless | yazi-plugin | yazi-headless/Cargo.toml | cargo-dependency |
| dependency | yazi-headless | yazi-runner | yazi-headless/Cargo.toml | cargo-dependency |
| dependency | yazi-headless | yazi-shared | yazi-headless/Cargo.toml | cargo-dependency |
| dependency | yazi-headless | yazi-shim | yazi-headless/Cargo.toml | cargo-dependency |
| dependency | yazi-headless | yazi-vfs | yazi-headless/Cargo.toml | cargo-dependency |
| dependency | yazi-parser | yazi-boot | yazi-parser/Cargo.toml | cargo-dependency |
| dependency | yazi-parser | yazi-binding | yazi-parser/Cargo.toml | cargo-dependency |
| dependency | yazi-parser | yazi-config | yazi-parser/Cargo.toml | cargo-dependency |
| dependency | yazi-parser | yazi-core | yazi-parser/Cargo.toml | cargo-dependency |
| dependency | yazi-parser | yazi-dds | yazi-parser/Cargo.toml | cargo-dependency |
| dependency | yazi-parser | yazi-fs | yazi-parser/Cargo.toml | cargo-dependency |
| dependency | yazi-parser | yazi-macro | yazi-parser/Cargo.toml | cargo-dependency |
| dependency | yazi-parser | yazi-scheduler | yazi-parser/Cargo.toml | cargo-dependency |
| dependency | yazi-parser | yazi-shared | yazi-parser/Cargo.toml | cargo-dependency |
| dependency | yazi-parser | yazi-shim | yazi-parser/Cargo.toml | cargo-dependency |
| dependency | yazi-parser | yazi-term | yazi-parser/Cargo.toml | cargo-dependency |
| dependency | yazi-parser | yazi-vfs | yazi-parser/Cargo.toml | cargo-dependency |
| dependency | yazi-parser | yazi-widgets | yazi-parser/Cargo.toml | cargo-dependency |
| dependency | yazi-plugin | yazi-adapter | yazi-plugin/Cargo.toml | cargo-dependency |
| dependency | yazi-plugin | yazi-binding | yazi-plugin/Cargo.toml | cargo-dependency |
| dependency | yazi-plugin | yazi-boot | yazi-plugin/Cargo.toml | cargo-dependency |
| dependency | yazi-plugin | yazi-codegen | yazi-plugin/Cargo.toml | cargo-dependency |
| dependency | yazi-plugin | yazi-config | yazi-plugin/Cargo.toml | cargo-dependency |
| dependency | yazi-plugin | yazi-core | yazi-plugin/Cargo.toml | cargo-dependency |
| dependency | yazi-plugin | yazi-dds | yazi-plugin/Cargo.toml | cargo-dependency |
| dependency | yazi-plugin | yazi-emulator | yazi-plugin/Cargo.toml | cargo-dependency |
| dependency | yazi-plugin | yazi-fs | yazi-plugin/Cargo.toml | cargo-dependency |
| dependency | yazi-plugin | yazi-macro | yazi-plugin/Cargo.toml | cargo-dependency |
| dependency | yazi-plugin | yazi-proxy | yazi-plugin/Cargo.toml | cargo-dependency |
| dependency | yazi-plugin | yazi-runner | yazi-plugin/Cargo.toml | cargo-dependency |
| dependency | yazi-plugin | yazi-scheduler | yazi-plugin/Cargo.toml | cargo-dependency |
| dependency | yazi-plugin | yazi-shared | yazi-plugin/Cargo.toml | cargo-dependency |
| dependency | yazi-plugin | yazi-shim | yazi-plugin/Cargo.toml | cargo-dependency |
| dependency | yazi-plugin | yazi-term | yazi-plugin/Cargo.toml | cargo-dependency |
| dependency | yazi-plugin | yazi-tty | yazi-plugin/Cargo.toml | cargo-dependency |
| dependency | yazi-plugin | yazi-vfs | yazi-plugin/Cargo.toml | cargo-dependency |
| dependency | yazi-plugin | yazi-widgets | yazi-plugin/Cargo.toml | cargo-dependency |
| dependency | yazi-proxy | yazi-config | yazi-proxy/Cargo.toml | cargo-dependency |
| dependency | yazi-proxy | yazi-core | yazi-proxy/Cargo.toml | cargo-dependency |
| dependency | yazi-proxy | yazi-macro | yazi-proxy/Cargo.toml | cargo-dependency |
| dependency | yazi-proxy | yazi-scheduler | yazi-proxy/Cargo.toml | cargo-dependency |
| dependency | yazi-proxy | yazi-dds | yazi-proxy/Cargo.toml | cargo-dependency |
| dependency | yazi-proxy | yazi-shared | yazi-proxy/Cargo.toml | cargo-dependency |
| dependency | yazi-proxy | yazi-shim | yazi-proxy/Cargo.toml | cargo-dependency |
| dependency | yazi-proxy | yazi-widgets | yazi-proxy/Cargo.toml | cargo-dependency |
| dependency | yazi-runner | yazi-binding | yazi-runner/Cargo.toml | cargo-dependency |
| dependency | yazi-runner | yazi-config | yazi-runner/Cargo.toml | cargo-dependency |
| dependency | yazi-runner | yazi-fs | yazi-runner/Cargo.toml | cargo-dependency |
| dependency | yazi-runner | yazi-macro | yazi-runner/Cargo.toml | cargo-dependency |
| dependency | yazi-runner | yazi-shared | yazi-runner/Cargo.toml | cargo-dependency |
| dependency | yazi-runner | yazi-shim | yazi-runner/Cargo.toml | cargo-dependency |
| dependency | yazi-runner | yazi-version | yazi-runner/Cargo.toml | cargo-dependency |
| dependency | yazi-scheduler | yazi-binding | yazi-scheduler/Cargo.toml | cargo-dependency |
| dependency | yazi-scheduler | yazi-config | yazi-scheduler/Cargo.toml | cargo-dependency |
| dependency | yazi-scheduler | yazi-dds | yazi-scheduler/Cargo.toml | cargo-dependency |
| dependency | yazi-scheduler | yazi-fs | yazi-scheduler/Cargo.toml | cargo-dependency |
| dependency | yazi-scheduler | yazi-macro | yazi-scheduler/Cargo.toml | cargo-dependency |
| dependency | yazi-scheduler | yazi-runner | yazi-scheduler/Cargo.toml | cargo-dependency |
| dependency | yazi-scheduler | yazi-shared | yazi-scheduler/Cargo.toml | cargo-dependency |
| dependency | yazi-scheduler | yazi-shim | yazi-scheduler/Cargo.toml | cargo-dependency |
| dependency | yazi-scheduler | yazi-term | yazi-scheduler/Cargo.toml | cargo-dependency |
| dependency | yazi-scheduler | yazi-vfs | yazi-scheduler/Cargo.toml | cargo-dependency |
| dependency | yazi-shared | yazi-codegen | yazi-shared/Cargo.toml | cargo-dependency |
| dependency | yazi-shared | yazi-macro | yazi-shared/Cargo.toml | cargo-dependency |
| dependency | yazi-shared | yazi-shim | yazi-shared/Cargo.toml | cargo-dependency |
| dependency | yazi-shared | yazi-term | yazi-shared/Cargo.toml | cargo-dependency |
| dependency | yazi-shim | yazi-codegen | yazi-shim/Cargo.toml | cargo-dependency |
| dependency | yazi-shim | yazi-macro | yazi-shim/Cargo.toml | cargo-dependency |
| dependency | yazi-term | yazi-macro | yazi-term/Cargo.toml | cargo-dependency |
| dependency | yazi-term | yazi-shim | yazi-term/Cargo.toml | cargo-dependency |
| dependency | yazi-term | yazi-tty | yazi-term/Cargo.toml | cargo-dependency |
| dependency | yazi-tty | yazi-ffi | yazi-tty/Cargo.toml | cargo-dependency |
| dependency | yazi-tty | yazi-macro | yazi-tty/Cargo.toml | cargo-dependency |
| dependency | yazi-tty | yazi-shim | yazi-tty/Cargo.toml | cargo-dependency |
| dependency | yazi-tui | yazi-config | yazi-tui/Cargo.toml | cargo-dependency |
| dependency | yazi-tui | yazi-emulator | yazi-tui/Cargo.toml | cargo-dependency |
| dependency | yazi-tui | yazi-macro | yazi-tui/Cargo.toml | cargo-dependency |
| dependency | yazi-tui | yazi-shared | yazi-tui/Cargo.toml | cargo-dependency |
| dependency | yazi-tui | yazi-shim | yazi-tui/Cargo.toml | cargo-dependency |
| dependency | yazi-tui | yazi-term | yazi-tui/Cargo.toml | cargo-dependency |
| dependency | yazi-tui | yazi-tty | yazi-tui/Cargo.toml | cargo-dependency |
| dependency | yazi-vfs | yazi-binding | yazi-vfs/Cargo.toml | cargo-dependency |
| dependency | yazi-vfs | yazi-config | yazi-vfs/Cargo.toml | cargo-dependency |
| dependency | yazi-vfs | yazi-fs | yazi-vfs/Cargo.toml | cargo-dependency |
| dependency | yazi-vfs | yazi-macro | yazi-vfs/Cargo.toml | cargo-dependency |
| dependency | yazi-vfs | yazi-runner | yazi-vfs/Cargo.toml | cargo-dependency |
| dependency | yazi-vfs | yazi-sftp | yazi-vfs/Cargo.toml | cargo-dependency |
| dependency | yazi-vfs | yazi-shared | yazi-vfs/Cargo.toml | cargo-dependency |
| dependency | yazi-vfs | yazi-shim | yazi-vfs/Cargo.toml | cargo-dependency |
| dependency | yazi-vfs | yazi-widgets | yazi-vfs/Cargo.toml | cargo-dependency |
| dependency | yazi-watcher | yazi-binding | yazi-watcher/Cargo.toml | cargo-dependency |
| dependency | yazi-watcher | yazi-dds | yazi-watcher/Cargo.toml | cargo-dependency |
| dependency | yazi-watcher | yazi-fs | yazi-watcher/Cargo.toml | cargo-dependency |
| dependency | yazi-watcher | yazi-macro | yazi-watcher/Cargo.toml | cargo-dependency |
| dependency | yazi-watcher | yazi-shared | yazi-watcher/Cargo.toml | cargo-dependency |
| dependency | yazi-watcher | yazi-shim | yazi-watcher/Cargo.toml | cargo-dependency |
| dependency | yazi-watcher | yazi-vfs | yazi-watcher/Cargo.toml | cargo-dependency |
| dependency | yazi-widgets | yazi-binding | yazi-widgets/Cargo.toml | cargo-dependency |
| dependency | yazi-widgets | yazi-macro | yazi-widgets/Cargo.toml | cargo-dependency |
| dependency | yazi-widgets | yazi-shared | yazi-widgets/Cargo.toml | cargo-dependency |
| dependency | yazi-widgets | yazi-shim | yazi-widgets/Cargo.toml | cargo-dependency |
| dependency | yazi-widgets | yazi-term | yazi-widgets/Cargo.toml | cargo-dependency |
| dependency | yazi-widgets | yazi-tty | yazi-widgets/Cargo.toml | cargo-dependency |

## 8. External services and projects

| name | type | declared_in | registry | url | used_by |
| --- | --- | --- | --- | --- | --- |
|  | servizio o API | yazi-cli/src/package/dependency.rs:32, yazi-build/build.rs:60, nix/yazi-unwrapped.nix:86, .github/workflows/draft.yml:236 | github | https://github.com | yazi-cli/src/package/add.rs::add, yazi-cli/src/package/install.rs::install, yazi-build/build.rs::clone_repo |
| Remote SFTP server | servizio o API | yazi-config/src/vfs/sftp.rs:9, yazi-vfs/src/engine/sftp/conn.rs:116 |  |  | yazi-vfs/src/engine/sftp/conn.rs::connect, yazi-vfs/src/engine/sftp/sftp.rs::Sftp, yazi-sftp/src/operator.rs::Operator |
| Local external CLI tools | servizio o API | yazi-scheduler/src/process/shell.rs:38, yazi-config/preset/yazi-default.toml:34, yazi-adapter/src/drivers/ueberzug.rs:90, yazi-adapter/src/drivers/chafa.rs:17, yazi-cli/src/package/git.rs:96 |  |  | yazi-scheduler/src/process/shell.rs::shell, yazi-adapter/src/drivers/ueberzug.rs::Ueberzug, yazi-adapter/src/drivers/chafa.rs::Chafa, yazi-emulator/src/mux.rs::Mux, yazi-cli/src/package/git.rs::Git, yazi-plugin/preset/plugins/video.lua, yazi-plugin/preset/plugins/pdf.lua, yazi-plugin/preset/plugins/magick.lua, yazi-plugin/preset/plugins/svg.lua, yazi-plugin/preset/plugins/font.lua, yazi-plugin/preset/plugins/json.lua, yazi-plugin/preset/plugins/archive.lua, yazi-plugin/preset/plugins/file.lua, yazi-plugin/preset/plugins/mime-local.lua, yazi-plugin/preset/plugins/fd.lua, yazi-plugin/preset/plugins/rg.lua, yazi-plugin/preset/plugins/fzf.lua, yazi-plugin/preset/plugins/zoxide.lua |
|  | servizio o API | .github/workflows/test.yml:1, .github/workflows/check.yml:1, .github/workflows/cachix.yml:1, .github/workflows/draft.yml:1, .github/workflows/publish.yml:1 | github.actions |  | .github/workflows/test.yml, .github/workflows/check.yml, .github/workflows/cachix.yml, .github/workflows/draft.yml, .github/workflows/publish.yml |
|  | servizio o API | .github/dependabot.yml:1 | dependabot |  | .github/dependabot.yml |
| Cachix | servizio o API | .github/workflows/cachix.yml:24 |  |  | .github/workflows/cachix.yml |
| Snap Store | servizio o API | .github/workflows/draft.yml:215, .github/workflows/publish.yml:63 |  |  | .github/workflows/draft.yml, .github/workflows/publish.yml |
| WinGet | servizio o API | .github/workflows/publish.yml:48 |  |  | .github/workflows/publish.yml |
| GitHub Container Registry | servizio o API | .github/workflows/draft.yml:109 |  | https://ghcr.io | .github/workflows/draft.yml |
|  | servizio o API | yazi-build/build.rs:22, yazi-fm/build.rs:26, yazi-build/src/dest.rs:35 | crates-io |  | yazi-build/build.rs::main, yazi-build/src/dest.rs::deb |

## 9. Entry points

### main

| kind | module | binary | symbol | at |
| --- | --- | --- | --- | --- |
| tui | yazi-fm | yazi | yazi-fm/src/main.rs::main | yazi-fm/src/main.rs:12 |
| cli | yazi-cli | ya | yazi-cli/src/main.rs::main | yazi-cli/src/main.rs:10 |
| xtask | yazi-build | yazi-build | yazi-build/src/main.rs::main | yazi-build/src/main.rs:3 |

### cli_subcommand

| module | command | at | handler |
| --- | --- | --- | --- |
| yazi-cli | ya emit | yazi-cli/src/args.rs:24 | yazi-cli/src/main.rs:21 |
| yazi-cli | ya emit-to | yazi-cli/src/args.rs:26 | yazi-cli/src/main.rs:30 |
| yazi-cli | ya exec | yazi-cli/src/args.rs:28 | yazi-cli/src/main.rs:39 |
| yazi-cli | ya pkg add | yazi-cli/src/args.rs:31 | yazi-cli/src/main.rs:57 |
| yazi-cli | ya pkg delete | yazi-cli/src/args.rs:31 | yazi-cli/src/main.rs:58 |
| yazi-cli | ya pkg install | yazi-cli/src/args.rs:31 | yazi-cli/src/main.rs:59 |
| yazi-cli | ya pkg list | yazi-cli/src/args.rs:31 | yazi-cli/src/main.rs:60 |
| yazi-cli | ya pkg upgrade | yazi-cli/src/args.rs:31 | yazi-cli/src/main.rs:61 |
| yazi-cli | ya pub | yazi-cli/src/args.rs:33 | yazi-cli/src/main.rs:65 |
| yazi-cli | ya pub-to | yazi-cli/src/args.rs:35 | yazi-cli/src/main.rs:74 |
| yazi-cli | ya sub | yazi-cli/src/args.rs:37 | yazi-cli/src/main.rs:83 |
| yazi-cli | ya cache clear | yazi-cli/src/args.rs:40 | yazi-cli/src/main.rs:96 |
| yazi-cli | ya env | yazi-cli/src/args.rs:42 | yazi-cli/src/main.rs:102 |
| yazi-cli | ya cmp | yazi-cli/src/args.rs:45 | yazi-cli/src/cmp/cmp.rs:20 |
| yazi-build | cargo xtask build | yazi-build/src/args.rs:29 | yazi-build/src/build.rs:14 |
| yazi-build | cargo xtask dist | yazi-build/src/args.rs:33 | yazi-build/src/dest.rs:15 |
| yazi-build | cargo xtask install | yazi-build/src/args.rs:38 | yazi-build/src/install.rs:14 |
| yazi-fm | yazi --completion | yazi-fm/src/main.rs:13 | yazi-fm/src/completion.rs:22 |

### tui_screen

| name | module | at | rendered_by |
| --- | --- | --- | --- |
| Root workspace | yazi-fm | yazi-fm/src/root.rs:25 | yazi-fm/src/app/render.rs:35 |
| Preview pane | yazi-fm | yazi-fm/src/mgr/preview.rs:16 | yazi-fm/src/root.rs:28 |
| Modal layer | yazi-fm | yazi-fm/src/mgr/modal.rs:17 | yazi-fm/src/root.rs:29 |
| Tasks overlay | yazi-fm | yazi-fm/src/tasks/tasks.rs:33 | yazi-fm/src/root.rs:32 |
| Spot overlay | yazi-fm | yazi-fm/src/spot/spot.rs:14 | yazi-fm/src/root.rs:36 |
| Pick overlay | yazi-fm | yazi-fm/src/pick/pick.rs:8 | yazi-fm/src/root.rs:40 |
| Input overlay | yazi-fm | yazi-fm/src/input/input.rs:10 | yazi-fm/src/root.rs:44 |
| Confirm overlay | yazi-fm | yazi-fm/src/confirm/confirm.rs:6 | yazi-fm/src/root.rs:48 |
| Help overlay | yazi-fm | yazi-fm/src/help/help.rs:9 | yazi-fm/src/root.rs:52 |
| Completion popup | yazi-fm | yazi-fm/src/cmp/cmp.rs:11 | yazi-fm/src/root.rs:56 |
| Which-key overlay | yazi-fm | yazi-fm/src/which/which.rs:12 | yazi-fm/src/root.rs:60 |
| Toast notifications | yazi-fm | yazi-fm/src/notify/notify.rs:6 | yazi-fm/src/app/render.rs:69 |

### ipc_message

| kind | module | channel | at | handler |
| --- | --- | --- | --- | --- |
| server | yazi-dds | Unix socket .dds.sock | yazi-dds/src/server.rs:22 | yazi-dds/src/server.rs:25 |
| remote-pubsub | yazi-dds | dds-emit | yazi-plugin/preset/plugins/dds.lua:20 | yazi-actor/src/app/accept_payload.rs:20 |
| remote-rpc | yazi-dds | dds-exec | yazi-plugin/preset/plugins/dds.lua:22 | yazi-actor/src/app/accept_payload.rs:20 |
| persisted-state | yazi-dds | @yank | yazi-plugin/preset/plugins/session.lua:3 | yazi-dds/src/server.rs:76 |
| remote-pubsub | yazi-dds | extract | yazi-plugin/preset/plugins/extract.lua:21 | yazi-actor/src/app/accept_payload.rs:20 |
| remote-pubsub | yazi-dds | trash-restore | yazi-plugin/preset/plugins/trash.lua:174 | yazi-actor/src/app/accept_payload.rs:20 |
| remote-pubsub | yazi-dds | trash-empty | yazi-plugin/preset/plugins/trash.lua:199 | yazi-actor/src/app/accept_payload.rs:20 |

### lua_plugin

| name | kind | module | at |
| --- | --- | --- | --- |
| setup | startup | yazi-plugin | yazi-plugin/preset/setup.lua:1 |
| dds | pubsub | yazi-plugin | yazi-plugin/preset/plugins/dds.lua:19 |
| session | pubsub | yazi-plugin | yazi-plugin/preset/plugins/session.lua:1 |
| extract | pubsub | yazi-plugin | yazi-plugin/preset/plugins/extract.lua:21 |
| place | vfs-scope | yazi-plugin | yazi-plugin/preset/plugins/place.lua:78 |
| trash | vfs-hub | yazi-plugin | yazi-plugin/preset/plugins/trash.lua:174 |
| archive | previewer | yazi-plugin | yazi-plugin/preset/plugins/archive.lua:3 |
| code | previewer | yazi-plugin | yazi-plugin/preset/plugins/code.lua:3 |
| image | previewer-preloader-spotter | yazi-plugin | yazi-plugin/preset/plugins/image.lua:3 |
| video | previewer-preloader-spotter | yazi-plugin | yazi-plugin/preset/plugins/video.lua:3 |
| pdf | previewer-preloader | yazi-plugin | yazi-plugin/preset/plugins/pdf.lua:3 |
| svg | previewer-preloader | yazi-plugin | yazi-plugin/preset/plugins/svg.lua:3 |
| font | previewer-preloader | yazi-plugin | yazi-plugin/preset/plugins/font.lua:5 |
| json | previewer | yazi-plugin | yazi-plugin/preset/plugins/json.lua:3 |
| magick | previewer-preloader | yazi-plugin | yazi-plugin/preset/plugins/magick.lua:3 |
| folder | previewer-spotter | yazi-plugin | yazi-plugin/preset/plugins/folder.lua:5 |
| file | previewer-spotter | yazi-plugin | yazi-plugin/preset/plugins/file.lua:20 |
| vfs | previewer-spotter | yazi-plugin | yazi-plugin/preset/plugins/vfs.lua:3 |
| multi | spotter | yazi-plugin | yazi-plugin/preset/plugins/multi.lua:7 |
| mime.local | fetcher | yazi-plugin | yazi-plugin/preset/plugins/mime-local.lua:6 |
| mime.remote | fetcher | yazi-plugin | yazi-plugin/preset/plugins/mime-remote.lua:16 |
| mime.dir | fetcher | yazi-plugin | yazi-plugin/preset/plugins/mime-dir.lua:3 |
| mime.trash | fetcher | yazi-plugin | yazi-plugin/preset/plugins/mime-trash.lua:3 |
| fd | vfs-view | yazi-plugin | yazi-plugin/preset/plugins/fd.lua:13 |
| rg | vfs-view | yazi-plugin | yazi-plugin/preset/plugins/rg.lua:13 |
| fzf | entry | yazi-plugin | yazi-plugin/preset/plugins/fzf.lua:13 |
| zoxide | entry-pubsub | yazi-plugin | yazi-plugin/preset/plugins/zoxide.lua:22 |
| empty | previewer | yazi-plugin | yazi-plugin/preset/plugins/empty.lua:5 |
| error | previewer-spotter-vfs | yazi-plugin | yazi-plugin/preset/plugins/error.lua:5 |
| go | vfs-provider | yazi-plugin | yazi-plugin/preset/plugins/go.lua:3 |
| noop | previewer-fetcher-preloader-spotter | yazi-plugin | yazi-plugin/preset/plugins/noop.lua:3 |

### event

| name | module | at |
| --- | --- | --- |
| Event loop dispatcher | yazi-fm | yazi-fm/src/dispatcher.rs:17 |
| Key router | yazi-fm | yazi-fm/src/router.rs:17 |
| Action executor | yazi-fm | yazi-fm/src/executor.rs:18 |
| OS signal listener | yazi-fm | yazi-fm/src/signals.rs:7 |
| Filesystem watcher loop | yazi-watcher | yazi-watcher/src/watcher.rs:16 |
| Priority task worker pools | yazi-scheduler | yazi-scheduler/src/worker.rs:26 |

### build_script

| module | what | at |
| --- | --- | --- |
| yazi-build | Clones sxyazi/yazi and runs yazi-build install when built from crates.io or git checkout | yazi-build/build.rs:10 |
| yazi-fm | Guards Windows release profile unwinding and crates.io install path | yazi-fm/build.rs:3 |
| yazi-cli | Guards crates.io install path | yazi-cli/build.rs:3 |
| yazi-fs | Registers cfg_aliases for OS mount and trash support | yazi-fs/build.rs:1 |
| yazi-version | Emits VERGEN_* build, rustc, and git metadata env vars | yazi-version/build.rs:5 |

### scheduled

| name | module | schedule | at |
| --- | --- | --- | --- |
| Lock inactive threads |  | 5 3 * * * | .github/workflows/lock.yml:5 |
| Close no-response issues |  | 10 * * * * | .github/workflows/no-response.yml:7 |
| Dependabot GitHub Actions check |  | weekly | .github/dependabot.yml:6 |

### test

| kind | module | at | runner |
| --- | --- | --- | --- |
| unit | yazi-actor | yazi-actor/src/mgr/bulk_rename.rs:270 | cargo test |
| unit | yazi-binding | yazi-binding/src/elements/line.rs:256 | cargo test |
| unit | yazi-config | yazi-config/src/pattern.rs:185 | cargo test |
| unit | yazi-core | yazi-core/src/tab/backstack.rs:98 | cargo test |
| unit | yazi-core | yazi-core/src/tab/selected.rs:156 | cargo test |
| unit | yazi-fs | yazi-fs/src/fns.rs:122 | cargo test |
| unit | yazi-fs | yazi-fs/src/normalizer.rs:186 | cargo test |
| unit | yazi-fs | yazi-fs/src/path/clean.rs:95 | cargo test |
| unit | yazi-fs | yazi-fs/src/path/expand.rs:90 | cargo test |
| unit | yazi-fs | yazi-fs/src/path/relative.rs:70 | cargo test |
| unit | yazi-fs | yazi-fs/src/path/safename.rs:65 | cargo test |
| unit | yazi-fs | yazi-fs/src/splatter/splatter.rs:232 | cargo test |
| unit | yazi-plugin | yazi-plugin/src/ui/utils.rs:224 | cargo test |
| unit | yazi-shared | yazi-shared/src/condition.rs:147 | cargo test |
| unit | yazi-shared | yazi-shared/src/loc/buf.rs:221 | cargo test |
| unit | yazi-shared | yazi-shared/src/loc/loc.rs:260 | cargo test |
| unit | yazi-shared | yazi-shared/src/natsort.rs:136 | cargo test |
| unit | yazi-shared | yazi-shared/src/path/path.rs:324 | cargo test |
| unit | yazi-shared | yazi-shared/src/shell/unix.rs:179 | cargo test |
| unit | yazi-shared | yazi-shared/src/shell/windows.rs:99 | cargo test |
| unit | yazi-shared | yazi-shared/src/translit/traits.rs:46 | cargo test |
| unit | yazi-shared | yazi-shared/src/url/buf.rs:270 | cargo test |
| unit | yazi-shared | yazi-shared/src/url/components.rs:152 | cargo test |
| unit | yazi-shared | yazi-shared/src/url/cow.rs:223 | cargo test |
| unit | yazi-shim | yazi-shim/src/wtf8/validator.rs:18 | cargo test |
| unit | yazi-vfs | yazi-vfs/src/completer.rs:230 | cargo test |

## 10. Routes and their callers

None.

## 11. Calls to external services

| to | what | caller | used_by |
| --- | --- | --- | --- |
| github | clones https://github.com/<owner>/<repo>.git via git into local package cache | yazi-cli/src/package/add.rs:14 | yazi-cli/src/main.rs:57, yazi-cli/src/main.rs:61 |
| github | clones or fetches pinned plugin/flavor repositories from GitHub | yazi-cli/src/package/install.rs:14 | yazi-cli/src/main.rs:59 |
| github | shallow-clones https://github.com/sxyazi/yazi.git during crates.io yazi-build bootstrap | yazi-build/build.rs:60 |  |
| github | fetches yazi-rs/manpages archive at build time via Nix fetchFromGitHub | nix/yazi-unwrapped.nix:86 |  |
| Remote SFTP server | opens pooled SSH/SFTP sessions using password, key, key+cert, SSH agent, or none auth | yazi-vfs/src/engine/sftp/conn.rs:116 | yazi-vfs/src/engine/sftp/sftp.rs:158 |
| Local external CLI tools | connects to local SSH identity agent over UDS or Windows named pipe | yazi-vfs/src/engine/sftp/conn.rs:223 |  |
| Dynamic Lua HTTP target | generic reqwest HTTP client exposed to user Lua plugins (no preset caller) | yazi-binding/src/http/transport.rs:24 |  |
| Dynamic Lua Unix socket HTTP target | generic hyper HTTP/1.1 client over Unix domain socket exposed to user Lua plugins | yazi-binding/src/http/transport.rs:29 |  |
| Local external CLI tools | spawns sh -c (Unix) or cmd.exe (Windows) for openers, shell commands, and bulk rename | yazi-scheduler/src/process/shell.rs:38 | yazi-actor/src/mgr/open_do.rs:75, yazi-actor/src/mgr/shell.rs:49, yazi-actor/src/mgr/bulk_rename.rs:63 |
| Local external CLI tools | spawns ueberzugpp daemon for X11/Wayland image overlay preview | yazi-adapter/src/drivers/ueberzug.rs:90 |  |
| Local external CLI tools | spawns chafa for fallback ASCII/Unicode block image preview | yazi-adapter/src/drivers/chafa.rs:17 |  |
| Local external CLI tools | queries tmux options and sixel capability | yazi-emulator/src/mux.rs:20 |  |
| Local external CLI tools | invokes git clone, fetch, checkout, rev-parse, and ls-files for package management | yazi-cli/src/package/git.rs:96 |  |
| Local external CLI tools | invokes ffmpeg and ffprobe for video thumbnails and metadata | yazi-plugin/preset/plugins/video.lua:56 |  |
| Local external CLI tools | invokes pdftoppm to rasterize PDF pages into preview cache | yazi-plugin/preset/plugins/pdf.lua:37 |  |
| Local external CLI tools | invokes ImageMagick (magick) to convert HEIC/AVIF/JXL/fonts to cached images | yazi-plugin/preset/plugins/magick.lua:67 |  |
| Local external CLI tools | invokes resvg to render SVG previews | yazi-plugin/preset/plugins/svg.lua:29 |  |
| Local external CLI tools | invokes jq to format JSON/NDJSON previews | yazi-plugin/preset/plugins/json.lua:4 |  |
| Local external CLI tools | invokes file ($YAZI_FILE_ONE) for file type classification and MIME detection | yazi-plugin/preset/plugins/file.lua:6 |  |
| Local external CLI tools | invokes fd for recursive filename search view | yazi-plugin/preset/plugins/fd.lua:112 |  |
| Local external CLI tools | invokes ripgrep (rg) for file content search view | yazi-plugin/preset/plugins/rg.lua:102 |  |
| Local external CLI tools | invokes fzf for interactive fuzzy jump | yazi-plugin/preset/plugins/fzf.lua:53 |  |
| Local external CLI tools | invokes zoxide add/query on cd and jump actions | yazi-plugin/preset/plugins/zoxide.lua:17 |  |
| Local external CLI tools | invokes 7zz or 7z to list and inspect archive contents | yazi-plugin/preset/plugins/archive.lua:68 |  |
| Local external CLI tools | invokes ImageMagick (magick) to render font specimen previews | yazi-plugin/preset/plugins/font.lua:30 |  |
| Local external CLI tools | invokes file --mime-type ($YAZI_FILE_ONE) for batch local MIME detection | yazi-plugin/preset/plugins/mime-local.lua:77 |  |
| crates-io | installs cargo-deb during Linux dist packaging | yazi-build/src/dest.rs:35 |  |
| Cachix | pushes Nix flake build artifacts to the yazi binary cache | .github/workflows/cachix.yml:24 |  |
| GitHub Container Registry | pulls cross-rs musl cross-compilation container images | .github/workflows/draft.yml:109 |  |
| Snap Store | uploads built Snap packages to edge or candidate channels | .github/workflows/draft.yml:215 |  |
| Snap Store | promotes Snap package from latest/candidate to latest/stable | .github/workflows/publish.yml:63 |  |
| WinGet | publishes sxyazi.yazi Windows zip and MSI installers | .github/workflows/publish.yml:48 |  |
| github | creates draft or nightly GitHub Releases and dispatches yazi-rs/builds APT workflow | .github/workflows/draft.yml:236 |  |

## 12. Stores

| store | kind | declared_in | node_type | reads | writes |
| --- | --- | --- | --- | --- | --- |
| config/yazi.toml | TOML user config file under $YAZI_CONFIG_HOME or $XDG_CONFIG_HOME/yazi | yazi-config/src/yazi.rs:24, yazi-config/preset/yazi-default.toml | filesystem | yazi-config/src/yazi.rs::read, yazi-config/src/lib.rs::try_init |  |
| config/keymap.toml | TOML keybinding overrides file under $YAZI_CONFIG_HOME | yazi-config/src/keymap/keymap.rs:53, yazi-config/preset/keymap-default.toml | filesystem | yazi-config/src/keymap/keymap.rs::read, yazi-config/src/lib.rs::try_init |  |
| config/theme.toml | TOML theme and flavor selection file under $YAZI_CONFIG_HOME | yazi-config/src/theme/theme.rs:44, yazi-config/preset/theme-dark.toml, yazi-config/preset/theme-light.toml | filesystem | yazi-config/src/theme/theme.rs::read, yazi-config/src/lib.rs::try_init, yazi-config/src/lib.rs::build_flavor |  |
| config/vfs.toml | TOML virtual filesystem and SFTP mount config under $YAZI_CONFIG_HOME | yazi-config/src/vfs/vfs.rs:46, yazi-config/preset/vfs-default.toml | filesystem | yazi-config/src/vfs/vfs.rs::read, yazi-config/src/lib.rs::try_init |  |
| config/init.lua | User Lua startup script under $YAZI_CONFIG_HOME | yazi-plugin/src/standard.rs:75 | filesystem | yazi-plugin/src/standard.rs::stage_2 |  |
| config/package.toml | TOML lock/manifest of installed plugins and flavors managed by ya pkg | yazi-cli/src/package/package.rs:138 | filesystem | yazi-cli/src/package/package.rs::load | yazi-cli/src/package/package.rs::save |
| config/plugins | Directory of installed Lua plugins ($YAZI_CONFIG_HOME/plugins/*.yazi) | yazi-cli/src/package/dependency.rs:39, yazi-runner/src/loader/loader.rs:107 | filesystem | yazi-runner/src/loader/loader.rs::ensure | yazi-cli/src/package/deploy.rs::deploy, yazi-cli/src/package/delete.rs::delete |
| config/flavors | Directory of installed theme flavors ($YAZI_CONFIG_HOME/flavors/*.yazi) | yazi-cli/src/package/dependency.rs:37, yazi-config/src/theme/flavor.rs:33 | filesystem | yazi-config/src/theme/flavor.rs::read | yazi-cli/src/package/deploy.rs::deploy, yazi-cli/src/package/delete.rs::delete |
| cache/preview | Preview image cache, remote file cache buckets, and temporary bulk-rename files ($TMPDIR/yazi-<uid> or preview.cache_dir) | yazi-config/src/preview/preview.rs:54, yazi-fs/src/xdg.rs:100 | filesystem | yazi-plugin/src/utils/cache.rs:32, yazi-actor/src/mgr/bulk_rename.rs::act | yazi-plugin/src/utils/image.rs::image_precache, yazi-scheduler/src/file/file.rs::download_do, yazi-actor/src/mgr/bulk_rename.rs::act, yazi-cli/src/cache/clear.rs::clear |
| cache/packages | Local Git clone cache for ya pkg ($XDG_CACHE_HOME/yazi/packages/<xxhash>) | yazi-cli/src/package/dependency.rs:25, yazi-fs/src/xdg.rs:43 | filesystem | yazi-cli/src/package/deploy.rs::deploy | yazi-cli/src/package/add.rs::add, yazi-cli/src/package/install.rs::install |
| state/yazi.log | Tracing debug log file ($XDG_STATE_HOME/yazi/yazi.log) created when YAZI_LOG is set | yazi-fm/src/logs.rs:28, yazi-fs/src/xdg.rs:64 | filesystem |  | yazi-fm/src/logs.rs::start |
| state/dds | Line-delimited persistent @-state file ($XDG_STATE_HOME/yazi/.dds) synced across Yazi instances | yazi-dds/src/state.rs:64, yazi-dds/src/state.rs:76 | entità | yazi-dds/src/state.rs::load, yazi-dds/src/state.rs::load_or_create | yazi-dds/src/state.rs::drain, yazi-actor/src/app/quit.rs::act |
| runtime/dds.sock | Unix domain socket ($XDG_RUNTIME_DIR/yazi+<uid>/.dds.sock) connecting DDS peers and ya CLI commands | yazi-dds/src/stream.rs:51, yazi-fs/src/xdg.rs:85 | filesystem | yazi-dds/src/server.rs::make, yazi-dds/src/client.rs::connect, yazi-cli/src/dds/draw.rs::draw | yazi-dds/src/server.rs::make, yazi-dds/src/client.rs::connect, yazi-cli/src/dds/shot.rs::shot, yazi-cli/src/dds/exec.rs::ask |
| fs/cwd_file | Optional shell wrapper file path (--cwd-file) receiving final working directory on quit | yazi-boot/src/args.rs:18 | filesystem |  | yazi-actor/src/app/quit.rs::cwd_to_file |
| fs/chooser_file | Optional file picker output path (--chooser-file) receiving chosen file paths on open | yazi-boot/src/args.rs:21 | filesystem |  | yazi-actor/src/app/quit.rs::selected_to_file |
| fs/local | Local host filesystem browsed and mutated via yazi-fs Local engine | yazi-fs/src/engine/local/local.rs:9 | filesystem | yazi-vfs/src/engine/engines.rs::read_dir, yazi-watcher/src/watcher.rs::serve | yazi-scheduler/src/scheduler.rs::file_move, yazi-scheduler/src/scheduler.rs::file_copy, yazi-scheduler/src/scheduler.rs::file_delete, yazi-scheduler/src/scheduler.rs::file_trash |
| sftp/remote | Remote SFTP filesystem accessed via pooled russh and yazi-sftp channels | yazi-vfs/src/engine/sftp/sftp.rs:158, yazi-config/src/vfs/sftp.rs:9 | filesystem | yazi-vfs/src/engine/sftp/conn.rs::connect, yazi-scheduler/src/scheduler.rs::file_download | yazi-scheduler/src/scheduler.rs::file_upload |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| yazi-fs/src/xdg.rs:22 | YAZI_CONFIG_HOME | yazi-fs/src/xdg.rs:22, yazi-cli/src/env/env.rs:68 |
| yazi-fs/src/xdg.rs:34 | XDG_CONFIG_HOME | yazi-fs/src/xdg.rs:34 |
| yazi-fs/src/xdg.rs:55 | XDG_CACHE_HOME | yazi-fs/src/xdg.rs:55 |
| yazi-fs/src/xdg.rs:76 | XDG_STATE_HOME | yazi-fs/src/xdg.rs:76 |
| yazi-fs/src/xdg.rs:91 | XDG_RUNTIME_DIR | yazi-fs/src/xdg.rs:91 |
| yazi-shim/src/lib.rs:14 | YAZI_LOG | yazi-shim/src/lib.rs:14 |
| yazi-dds/src/lib.rs:11 | YAZI_ID | yazi-dds/src/lib.rs:11 |
| yazi-dds/src/lib.rs:12 | YAZI_PID | yazi-cli/src/args.rs:134 |
| yazi-dds/src/lib.rs:17 | YAZI_LEVEL | yazi-dds/src/lib.rs:17 |
| yazi-plugin/preset/plugins/file.lua:4 | YAZI_FILE_ONE | yazi-plugin/preset/plugins/file.lua:4, yazi-plugin/preset/plugins/mime-local.lua:71, yazi-cli/src/env/env.rs:67 |
| yazi-plugin/preset/plugins/zoxide.lua:89 | YAZI_ZOXIDE_OPTS | yazi-plugin/preset/plugins/zoxide.lua:89, yazi-cli/src/env/env.rs:69 |
| yazi-cli/src/package/dependency.rs:53 | YA_FORCE_ANSI | yazi-cli/src/package/dependency.rs:53 |
| yazi-config/src/vfs/sftp.rs:49 | SSH_AUTH_SOCK | yazi-config/src/vfs/sftp.rs:49, yazi-cli/src/env/env.rs:70 |
| yazi-config/preset/yazi-default.toml:34 | EDITOR | yazi-cli/src/env/env.rs:65 |
| yazi-plugin/preset/plugins/zoxide.lua:85 | FZF_DEFAULT_OPTS | yazi-plugin/preset/plugins/zoxide.lua:85, yazi-cli/src/env/env.rs:71 |
| yazi-emulator/src/brand.rs:69 | TERM | yazi-emulator/src/brand.rs:69, yazi-cli/src/env/env.rs:36 |
| yazi-emulator/src/brand.rs:78 | TERM_PROGRAM | yazi-emulator/src/brand.rs:78, yazi-cli/src/env/env.rs:37 |
| yazi-adapter/src/drivers/drivers.rs:86 | XDG_SESSION_TYPE | yazi-adapter/src/drivers/drivers.rs:86, yazi-cli/src/env/env.rs:47 |
| yazi-adapter/src/drivers/drivers.rs:92 | WAYLAND_DISPLAY | yazi-adapter/src/drivers/drivers.rs:92, yazi-cli/src/env/env.rs:48 |
| yazi-adapter/src/drivers/drivers.rs:95 | DISPLAY | yazi-adapter/src/drivers/drivers.rs:95, yazi-cli/src/env/env.rs:49 |
| yazi-version/build.rs:19 | YAZI_NO_GITCL | yazi-version/build.rs:19 |
| yazi-build/build.rs:11 | YAZI_BUILD_BOOTSTRAPPED | yazi-build/build.rs:11 |
| yazi-version/src/lib.rs:5 | VERGEN_GIT_SHA | yazi-version/src/lib.rs:5, yazi-version/src/lib.rs:11 |
| yazi-version/src/lib.rs:13 | VERGEN_BUILD_DATE | yazi-version/src/lib.rs:13 |
| yazi-build/src/build.rs:17 | RUSTC_BOOTSTRAP | yazi-build/src/build.rs:17 |
| .cargo/config.toml:16 | JEMALLOC_SYS_WITH_MALLOC_CONF | .cargo/config.toml:16 |
| yazi-adapter/src/drivers/ueberzug.rs:83 | NIRI_SOCKET | yazi-adapter/src/drivers/ueberzug.rs:83, yazi-cli/src/env/env.rs:50 |
| yazi-adapter/src/drivers/ueberzug.rs:84 | SWAYSOCK | yazi-adapter/src/drivers/ueberzug.rs:84, yazi-cli/src/env/env.rs:51 |
| yazi-adapter/src/drivers/ueberzug.rs:85 | HYPRLAND_INSTANCE_SIGNATURE | yazi-adapter/src/drivers/ueberzug.rs:85, yazi-cli/src/env/env.rs:53 |
| yazi-adapter/src/drivers/ueberzug.rs:86 | WAYFIRE_SOCKET | yazi-adapter/src/drivers/ueberzug.rs:86, yazi-cli/src/env/env.rs:54 |
| yazi-shared/src/env.rs:28 | SSH_CLIENT | yazi-shared/src/env.rs:28 |
| yazi-shared/src/env.rs:28 | SSH_TTY | yazi-shared/src/env.rs:28 |
| yazi-shared/src/env.rs:28 | SSH_CONNECTION | yazi-shared/src/env.rs:28 |
| yazi-term/src/terminal/unix.rs:38 | LINES | yazi-term/src/terminal/unix.rs:38 |
| yazi-term/src/terminal/unix.rs:41 | COLUMNS | yazi-term/src/terminal/unix.rs:41 |
| yazi-cli/src/env/env.rs:22 | RUST_BACKTRACE | yazi-cli/src/env/env.rs:22 |
| yazi-build/src/common.rs:8 | CARGO_INSTALL_ROOT | yazi-build/src/common.rs:8 |
| yazi-build/src/common.rs:18 | CARGO_HOME | yazi-build/src/common.rs:18 |
| yazi-build/src/build.rs:18 | CARGO_TARGET_DIR | yazi-build/src/build.rs:18, yazi-build/build.rs:68 |
| .cargo/config.toml:5 | MACOSX_DEPLOYMENT_TARGET | .cargo/config.toml:5 |
| .cargo/config.toml:6 | JEMALLOC_SYS_WITH_LG_PAGE | .cargo/config.toml:6 |
| nix/yazi-unwrapped.nix:41 | CARGO_NET_OFFLINE | nix/yazi-unwrapped.nix:41 |
| nix/yazi-unwrapped.nix:42 | RUSTONIG_SYSTEM_LIBONIG | nix/yazi-unwrapped.nix:42 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | whole_system | also_in | needs | in_daodan | targets | before | shell | env | runner | scope | evidence | note | interactive | port | surface |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares |  |  |  | . | rustup, toolchain, install, stable, --profile, minimal | ci | dichiarato | .github/workflows/test.yml:27 | rustup toolchain install stable --profile minimal | Installs the minimal stable Rust toolchain used to build and test the workspace in CI. | yes | .github/workflows/check.yml:24 | `{"tools": [{"name": "rustup", "at": ".github/workflows/test.yml:27"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares |  |  |  | . | sudo, snap, install, --classic, snapcraft | ci | dichiarato | .github/workflows/draft.yml:149 | sudo snap install --classic snapcraft | Installs Snapcraft on Ubuntu CI runners before building or uploading Snap packages. | yes | .github/workflows/draft.yml:208, .github/workflows/publish.yml:62 | `{"tools": [{"name": "snap", "at": ".github/workflows/draft.yml:149"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares |  |  |  | . | dotnet, tool, install, --global, wix | ci | dichiarato | .github/workflows/draft.yml:184 | dotnet tool install --global wix | Installs the WiX CLI tool on Windows CI runners to package MSI installers. | yes |  | `{"tools": [{"name": "dotnet", "at": ".github/workflows/draft.yml:184"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | yazi-build |  | yazi-build/src/dest.rs | . | cargo, install, cargo-deb | project | dichiarato | yazi-build/src/dest.rs:35 | args(["install", "cargo-deb"]) | Installs cargo-deb during xtask dist on x86_64/aarch64 Linux targets. |  |  | `{"tools": [{"name": "cargo", "at": "yazi-build/src/dest.rs:35"}]}` | not measured | yazi-packing |  |  |  |  |  |  |  |  |  |  |
| builds |  |  |  | . | cargo, build, --verbose | ci | dichiarato | .github/workflows/test.yml:35 | cargo build --verbose | Builds the default workspace members (yazi-fm and yazi-cli) in debug profile. | yes | .github/workflows/test.yml:55 | `{"tools": [{"name": "cargo", "at": ".github/workflows/test.yml:35"}, {"name": "sccache", "at": ".github/workflows/test.yml:30"}]}` | not measured |  | `[{"root": ".", "argv": ["rustup", "toolchain", "install", "stable", "--profile", "minimal"], "declared_in": ".github/workflows/test.yml:27"}]` |  |  |  |  |  |  |  |  |  |
| builds |  |  |  | . | ./scripts/build.sh, ${{ matrix.target }} | ci | dichiarato | .github/workflows/draft.yml:57 | ./scripts/build.sh ${{ matrix.target }} | Runs the Unix/musl cross-target release build and archive script in CI. | yes | .github/workflows/draft.yml:121 | `{"files": [{"name": "scripts/build.sh", "at": ".github/workflows/draft.yml:57"}], "tools": [{"name": "cargo", "at": ".github/workflows/draft.yml:49"}]}` | not measured |  |  | yes |  |  |  |  |  |  |  |  |
| builds |  |  |  | . | cargo, xtask, dist, --target, ${{ matrix.target }} | ci | dichiarato | .github/workflows/draft.yml:93 | cargo xtask dist --target ${{ matrix.target }} | Builds and packages Windows release zip archives via the yazi-build xtask runner. | yes |  | `{"files": [{"name": ".cargo/config.toml", "at": ".cargo/config.toml:2"}], "tools": [{"name": "cargo", "at": ".github/workflows/draft.yml:83"}]}` | not measured |  |  | yes |  |  |  |  |  |  |  |  |
| builds |  |  | scripts/build.sh | . | cargo, xtask, dist, --target, "$1" | project | dichiarato | scripts/build.sh:10 | cargo xtask dist --target "$1" | The line of scripts/build.sh that invokes yazi-build to compile and package release binaries. | yes |  | `{"tools": [{"name": "cargo", "at": "scripts/build.sh:10"}, {"name": "zip", "at": "scripts/build.sh:6"}]}` | not measured |  |  | yes |  |  |  |  |  |  |  |  |
| builds |  |  |  | . | cargo, xtask, build, --target, ${stdenv.hostPlatform.rust.rustcTarget} | project | dichiarato | nix/yazi-unwrapped.nix:58 | cargo xtask build --target ${stdenv.hostPlatform.rust.rustcTarget} | Compiles yazi and ya release binaries during the Nix flake package build. | yes |  | `{"tools": [{"name": "cargo", "at": "nix/yazi-unwrapped.nix:58"}]}` | not measured |  |  | yes |  |  |  |  |  |  |  |  |
| builds |  |  |  | . | cargo, xtask, install, --bin-dir, "$CRAFT_PART_INSTALL" | project | dichiarato | snap/snapcraft.yaml:46 | cargo xtask install --bin-dir "$CRAFT_PART_INSTALL" | Builds and installs yazi and ya binaries during the Snapcraft part build. | yes |  | `{"tools": [{"name": "cargo", "at": "snap/snapcraft.yaml:46"}]}` | not measured |  |  | yes |  |  |  |  |  |  |  |  |
| builds |  |  |  | . | nix, build, -L | ci | dichiarato | .github/workflows/cachix.yml:30 | nix build -L | Builds the wrapped Yazi Nix flake package and caches outputs on Cachix. | yes |  | `{"files": [{"name": "flake.nix", "at": "flake.nix:1"}], "tools": [{"name": "nix", "at": ".github/workflows/cachix.yml:21"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds |  |  |  | . | snapcraft, --verbose | ci | dichiarato | .github/workflows/draft.yml:152 | snapcraft --verbose | Builds the classic-confinement Yazi Snap package for amd64 or arm64. | yes |  | `{"files": [{"name": "snap/snapcraft.yaml", "at": "snap/snapcraft.yaml:1"}], "tools": [{"name": "snapcraft", "at": ".github/workflows/draft.yml:149"}, {"name": "lxd", "at": ".github/workflows/draft.yml:146"}]}` | not measured |  | `[{"root": ".", "argv": ["sudo", "snap", "install", "--classic", "snapcraft"], "declared_in": ".github/workflows/draft.yml:149"}]` |  |  |  |  |  |  |  |  |  |
| builds |  |  |  | . | wix, build, assets/msi.wxs, -acceptEula, wix7, -arch, ${{ matrix.arch }}, -d, SourceDir=$source, -d, Version=$version, -pdbtype, none, -o, yazi-${{ matrix.target }}.msi | ci | dichiarato | .github/workflows/draft.yml:190 | wix build assets/msi.wxs | Packages the Windows release zip binaries into an MSI installer. | yes |  | `{"files": [{"name": "assets/msi.wxs", "at": ".github/workflows/draft.yml:190"}], "tools": [{"name": "wix", "at": ".github/workflows/draft.yml:184"}]}` | not measured |  | `[{"root": ".", "argv": ["dotnet", "tool", "install", "--global", "wix"], "declared_in": ".github/workflows/draft.yml:184"}]` | yes |  |  |  |  |  |  |  |  |
| builds | yazi-build |  |  | . | cargo, run, --locked, --package, yazi-build, -- | project | dichiarato | .cargo/config.toml:2 | xtask = "run --locked --package yazi-build --" | Cargo alias xtask invoking the yazi-build workspace runner (subcommands: build, dist, install). |  |  | `{"tools": [{"name": "cargo", "at": ".cargo/config.toml:2"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | yazi-build |  | yazi-build/src/build.rs | . | cargo, --config, .cargo/release.toml, build, --locked, --profile, release | project | dichiarato | yazi-build/src/build.rs:25 | cmd.args(["build", "--locked", "--profile", self.profile()]) | Release Cargo build invoked internally by yazi-build (uses profile release-windows on Windows). |  |  | `{"files": [{"name": ".cargo/release.toml", "at": "yazi-build/src/build.rs:19"}], "tools": [{"name": "cargo", "at": "yazi-build/src/build.rs:15"}]}` | not measured |  |  |  | `{"RUSTC_BOOTSTRAP": "1", "CARGO_TARGET_DIR": "target"}` |  |  |  |  |  |  |  |
| builds | yazi-build |  |  | . | cargo, install, --force, yazi-build | project | dichiarato | yazi-fm/build.rs:29 | cargo install --force yazi-build | Supported crates.io installation command whose build.rs clones sxyazi/yazi and installs yazi and ya. |  | yazi-cli/build.rs:15 | `{"tools": [{"name": "cargo", "at": "yazi-fm/build.rs:29"}, {"name": "git", "at": "yazi-build/build.rs:53"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | yazi-fm |  |  | . | cargo, build, --profile, release-windows, --locked | project | dichiarato | yazi-fm/build.rs:20 | cargo build --profile release-windows --locked | Required Windows release build command with panic=unwind (plain --release panics in yazi-fm/build.rs). |  |  | `{"tools": [{"name": "cargo", "at": "yazi-fm/build.rs:20"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | yazi-packing |  | yazi-build/src/dest.rs | . | cargo, deb, -p, yazi-packing, --no-build, --target, $TARGET, -o, yazi-$TARGET.deb | project | dichiarato | yazi-build/src/dest.rs:40 | .args(["deb", "-p", "yazi-packing", "--no-build", "--target"]) | Packages prebuilt yazi and ya release binaries into a Debian .deb archive using yazi-packing metadata. |  |  | `{"commands": [{"name": "cargo install cargo-deb", "at": "yazi-build/src/dest.rs:35"}]}` | not measured |  |  | yes |  |  |  |  |  |  |  |  |
| tests |  |  |  | . | cargo, test, --workspace, --verbose | ci | dichiarato | .github/workflows/test.yml:38 | cargo test --workspace --verbose | Runs all unit tests across the 32-crate Cargo workspace on Linux, macOS, Windows, and FreeBSD. | yes | .github/workflows/test.yml:56 | `{"tools": [{"name": "cargo", "at": ".github/workflows/test.yml:38"}]}` | not measured |  | `[{"root": ".", "argv": ["rustup", "toolchain", "install", "stable", "--profile", "minimal"], "declared_in": ".github/workflows/test.yml:27"}, {"root": ".", "argv": ["cargo", "build", "--verbose"], "declared_in": ".github/workflows/test.yml:35"}]` |  |  | cargo test | unit |  |  |  |  |  |
| tests | yazi-actor |  |  | . | cargo, test, -p, yazi-actor | convention | dichiarato | yazi-actor/Cargo.toml:2 | "yazi-actor" | Runs the Rust unit tests of yazi-actor. |  |  | `{"tools": [{"name": "cargo", "at": "AGENTS.md:61"}]}` | not measured |  |  |  |  | cargo test | unit | yazi-actor/src/mgr/bulk_rename.rs:270 | AGENTS.md:61 also documents the per-package form `cargo test -p <package>`. |  |  |  |
| tests | yazi-binding |  |  | . | cargo, test, -p, yazi-binding | convention | dichiarato | yazi-binding/Cargo.toml:2 | "yazi-binding" | Runs the Rust unit tests of yazi-binding. |  |  | `{"tools": [{"name": "cargo", "at": "AGENTS.md:61"}]}` | not measured |  |  |  |  | cargo test | unit | yazi-binding/src/elements/line.rs:256 | AGENTS.md:61 also documents the per-package form `cargo test -p <package>`. |  |  |  |
| tests | yazi-config |  |  | . | cargo, test, -p, yazi-config | convention | dichiarato | yazi-config/Cargo.toml:2 | "yazi-config" | Runs the Rust unit tests of yazi-config. |  |  | `{"tools": [{"name": "cargo", "at": "AGENTS.md:61"}]}` | not measured |  |  |  |  | cargo test | unit | yazi-config/src/pattern.rs:185 | AGENTS.md:61 also documents the per-package form `cargo test -p <package>`. |  |  |  |
| tests | yazi-core |  |  | . | cargo, test, -p, yazi-core | convention | dichiarato | yazi-core/Cargo.toml:2 | "yazi-core" | Runs the Rust unit tests of yazi-core. |  |  | `{"tools": [{"name": "cargo", "at": "AGENTS.md:61"}]}` | not measured |  |  |  |  | cargo test | unit | yazi-core/src/tab/backstack.rs:98, yazi-core/src/tab/selected.rs:156 | AGENTS.md:61 also documents the per-package form `cargo test -p <package>`. |  |  |  |
| tests | yazi-fs |  |  | . | cargo, test, -p, yazi-fs | convention | dichiarato | yazi-fs/Cargo.toml:2 | "yazi-fs" | Runs the Rust unit tests of yazi-fs. |  |  | `{"tools": [{"name": "cargo", "at": "AGENTS.md:61"}]}` | not measured |  |  |  |  | cargo test | unit | yazi-fs/src/fns.rs:122, yazi-fs/src/path/clean.rs:95 | AGENTS.md:61 also documents the per-package form `cargo test -p <package>`. |  |  |  |
| tests | yazi-plugin |  |  | . | cargo, test, -p, yazi-plugin | convention | dichiarato | yazi-plugin/Cargo.toml:2 | "yazi-plugin" | Runs the Rust unit tests of yazi-plugin. |  |  | `{"tools": [{"name": "cargo", "at": "AGENTS.md:61"}]}` | not measured |  |  |  |  | cargo test | unit | yazi-plugin/src/ui/utils.rs:224 | AGENTS.md:61 also documents the per-package form `cargo test -p <package>`. |  |  |  |
| tests | yazi-shared |  |  | . | cargo, test, -p, yazi-shared | convention | dichiarato | yazi-shared/Cargo.toml:2 | "yazi-shared" | Runs the Rust unit tests of yazi-shared. |  |  | `{"tools": [{"name": "cargo", "at": "AGENTS.md:61"}]}` | not measured |  |  |  |  | cargo test | unit | yazi-shared/src/condition.rs:147, yazi-shared/src/url/buf.rs:270 | AGENTS.md:61 also documents the per-package form `cargo test -p <package>`. |  |  |  |
| tests | yazi-shim |  |  | . | cargo, test, -p, yazi-shim | convention | dichiarato | yazi-shim/Cargo.toml:2 | "yazi-shim" | Runs the Rust unit tests of yazi-shim. |  |  | `{"tools": [{"name": "cargo", "at": "AGENTS.md:61"}]}` | not measured |  |  |  |  | cargo test | unit | yazi-shim/src/wtf8/validator.rs:18 | AGENTS.md:61 also documents the per-package form `cargo test -p <package>`. |  |  |  |
| tests | yazi-vfs |  |  | . | cargo, test, -p, yazi-vfs | convention | dichiarato | yazi-vfs/Cargo.toml:2 | "yazi-vfs" | Runs the Rust unit tests of yazi-vfs. |  |  | `{"tools": [{"name": "cargo", "at": "AGENTS.md:61"}]}` | not measured |  |  |  |  | cargo test | unit | yazi-vfs/src/completer.rs:230 | AGENTS.md:61 also documents the per-package form `cargo test -p <package>`. |  |  |  |
| starts | yazi-fm | Terminal file manager |  | . | yazi | project | dichiarato | snap/snapcraft.yaml:18 | command: yazi | Starts the installed Yazi Ratatui terminal file manager binary. |  | assets/yazi.desktop:7 |  | not measured |  |  |  |  |  |  |  | Terminal TUI application listening on no network port; binds a local Unix domain socket at $XDG_RUNTIME_DIR/yazi+<uid>/.dds.sock for DDS IPC. | yes |  | tui |
| starts | yazi-cli | Companion CLI |  | . | ya | project | dichiarato | snap/snapcraft.yaml:22 | command: ya | Starts the installed ya companion CLI (subcommands: emit, emit-to, exec, pkg, pub, pub-to, sub, cache, env, cmp). |  |  |  | not measured |  |  |  |  |  |  |  | Short-lived CLI utility listening on no network port; connects to the Yazi DDS Unix socket for IPC subcommands. |  |  |  |
| starts | yazi-fm |  |  | . | cargo, run, --bin, yazi | convention | dichiarato | yazi-fm/Cargo.toml:68 | name = "yazi" | Runs the yazi file manager from source in the terminal. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  | tui |
| starts | yazi-cli |  |  | . | cargo, run, --bin, ya | convention | dichiarato | yazi-cli/Cargo.toml:43 | name = "ya" | Runs the ya command line from source. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | env | interactive | surface | rests_on | needs | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | yazi-fm | Terminal file manager | . | cargo, run, --bin, yazi | proposal | proposto | Runs the Yazi TUI with debug-level tracing written to $XDG_STATE_HOME/yazi/yazi.log. | AGENTS.md documents running Yazi with YAZI_LOG=debug so tracing diagnostics are written to $XDG_STATE_HOME/yazi/yazi.log without corrupting the raw-mode terminal. | `{"YAZI_LOG": "debug"}` | yes | tui | AGENTS.md:57, yazi-shim/src/lib.rs:14, yazi-fm/src/logs.rs:28 | `{"env": [{"name": "YAZI_LOG", "at": "yazi-shim/src/lib.rs:14"}], "tools": [{"name": "cargo", "at": "Cargo.toml:1"}]}` | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| YAZI_CONFIG_HOME | Absolute path overriding the default Yazi configuration directory. | no | yazi-fs, yazi-cli | starts, debug | yazi-fs/src/xdg.rs:22, yazi-cli/src/env/env.rs:68 | no | custom configuration directory | yazi-fs/src/xdg.rs:34 | `[{"where": "script", "at": "nix/yazi.nix:108", "how": "reference"}]` |
| XDG_CONFIG_HOME | Unix XDG base config directory fallback when YAZI_CONFIG_HOME is unset. | no | yazi-fs | starts, debug | yazi-fs/src/xdg.rs:34 | no |  | yazi-fs/src/xdg.rs:38 |  |
| XDG_CACHE_HOME | Unix XDG cache directory holding cloned ya pkg Git repositories. | no | yazi-fs | starts | yazi-fs/src/xdg.rs:55 | no |  | yazi-fs/src/xdg.rs:59 |  |
| XDG_STATE_HOME | Unix XDG state directory holding yazi.log and persisted DDS state .dds. | no | yazi-fs | starts, debug | yazi-fs/src/xdg.rs:76 | no |  | yazi-fs/src/xdg.rs:80 |  |
| XDG_RUNTIME_DIR | Runtime directory holding the yazi+<uid>/.dds.sock Unix domain socket. | no | yazi-fs | starts | yazi-fs/src/xdg.rs:91 | no |  | yazi-fs/src/xdg.rs:94 |  |
| YAZI_LOG | Tracing log filter level (e.g. debug) enabling writing logs to $XDG_STATE_HOME/yazi/yazi.log. | no | yazi-shim | starts, debug | yazi-shim/src/lib.rs:14 | no | tracing debug log file output |  | `[{"where": "docs", "at": "AGENTS.md:57", "how": "literal"}]` |
| YAZI_ID | Unique numeric DDS instance ID inherited by child shells and copied to YAZI_PID. | no | yazi-dds | starts | yazi-dds/src/lib.rs:11 | no | DDS instance targeting from subshells | yazi-dds/src/lib.rs:14 |  |
| YAZI_PID | Parent Yazi DDS instance ID populated from YAZI_ID during yazi_dds::init. | no | yazi-cli | starts | yazi-cli/src/args.rs:134 | no | implicit target instance for ya emit, ya exec, and ya pub |  |  |
| YAZI_LEVEL | Nesting counter incremented each time a Yazi instance starts inside a Yazi subshell. | no | yazi-dds | starts | yazi-dds/src/lib.rs:17 | no |  | yazi-dds/src/lib.rs:17 |  |
| YAZI_FILE_ONE | Path to an alternative file(1) executable used by preset file and mime-local Lua plugins. | no | yazi-plugin, yazi-cli | starts | yazi-plugin/preset/plugins/file.lua:4, yazi-plugin/preset/plugins/mime-local.lua:71, yazi-cli/src/env/env.rs:67 | no | custom file(1) executable for MIME detection | yazi-plugin/preset/plugins/file.lua:4 |  |
| YAZI_ZOXIDE_OPTS | Extra fzf options appended by the preset zoxide Lua plugin. | no | yazi-plugin, yazi-cli | starts | yazi-plugin/preset/plugins/zoxide.lua:89, yazi-cli/src/env/env.rs:69 | no | custom fzf options in the zoxide jump plugin |  |  |
| YA_FORCE_ANSI | Forces ANSI styling in ya pkg output even when stdout is not a TTY. | no | yazi-cli | starts | yazi-cli/src/package/dependency.rs:53 | no | forced ANSI color output in ya pkg headers |  |  |
| SSH_AUTH_SOCK | Default Unix socket path for SSH agent authentication when connecting to SFTP servers. | no | yazi-config, yazi-cli | starts | yazi-config/src/vfs/sftp.rs:49, yazi-cli/src/env/env.rs:70 | no | SSH agent authentication for SFTP VFS mounts |  |  |
| EDITOR | Text editor invoked by the default Unix edit opener (falls back to vi). | no | yazi-config, yazi-cli | starts | yazi-config/preset/yazi-default.toml:34, yazi-cli/src/env/env.rs:65 | no | default Unix text editor opener and bulk rename editor | yazi-config/preset/yazi-default.toml:34 |  |
| FZF_DEFAULT_OPTS | Default fzf options forwarded when invoking zoxide interactive directory jump. | no | yazi-plugin, yazi-cli | starts | yazi-plugin/preset/plugins/zoxide.lua:85, yazi-cli/src/env/env.rs:71 | no | shared fzf UI flags for zoxide plugin |  |  |
| TERM | Terminal type identifier used to detect terminal brand and image protocol support. | no | yazi-emulator, yazi-cli | starts | yazi-emulator/src/brand.rs:69, yazi-cli/src/env/env.rs:36 | no | terminal emulator brand detection |  |  |
| TERM_PROGRAM | Terminal program name checked for iTerm2, WezTerm, Ghostty, Warp, VSCode, and Tabby. | no | yazi-emulator, yazi-cli | starts | yazi-emulator/src/brand.rs:78, yazi-cli/src/env/env.rs:37 | no | terminal emulator brand detection |  |  |
| XDG_SESSION_TYPE | Desktop session type (x11 or wayland) used to select the Ueberzug++ driver. | no | yazi-adapter, yazi-cli | starts | yazi-adapter/src/drivers/drivers.rs:86, yazi-cli/src/env/env.rs:47 | no | Wayland/X11 selection for Ueberzug++ image adapter |  |  |
| WAYLAND_DISPLAY | Wayland display socket presence checked when choosing Wayland vs Chafa fallback. | no | yazi-adapter, yazi-cli | starts | yazi-adapter/src/drivers/drivers.rs:92, yazi-cli/src/env/env.rs:48 | no | Wayland compositor detection for Ueberzug++ |  |  |
| DISPLAY | X11 display variable checked to enable the Ueberzug++ X11 image driver. | no | yazi-adapter, yazi-cli | starts | yazi-adapter/src/drivers/drivers.rs:95, yazi-cli/src/env/env.rs:49 | no | X11 display detection for Ueberzug++ |  |  |
| LINES | Fallback terminal row count when TTY ioctl returns zero height. | no | yazi-term | starts | yazi-term/src/terminal/unix.rs:38 | no | fallback Unix terminal height |  |  |
| COLUMNS | Fallback terminal column count when TTY ioctl returns zero width. | no | yazi-term | starts | yazi-term/src/terminal/unix.rs:41 | no | fallback Unix terminal width |  |  |
| RUST_BACKTRACE | Controls Rust panic backtrace printing and is reported by ya env. | no | yazi-cli | starts, debug | yazi-cli/src/env/env.rs:22 | no | Rust panic backtraces |  | `[{"where": "script", "at": "nix/shell.nix:24", "how": "literal"}]` |
| YAZI_NO_GITCL | Disables vergen-gitcl git SHA emission in yazi-version/build.rs. | no | yazi-version | builds | yazi-version/build.rs:19 | no | skipping git SHA lookup during build |  |  |
| VERGEN_GIT_SHA | Git commit SHA embedded into Yazi version strings at compile time. | no | yazi-version | builds | yazi-version/src/lib.rs:5, yazi-version/src/lib.rs:11 | no |  | yazi-version/build.rs:20 | `[{"where": "script", "at": "nix/yazi-unwrapped.nix:39", "how": "reference"}]` |
| VERGEN_BUILD_DATE | Build date embedded into Yazi version strings at compile time. | no | yazi-version | builds | yazi-version/src/lib.rs:13 | no |  | yazi-version/build.rs:13 | `[{"where": "script", "at": "nix/yazi-unwrapped.nix:40", "how": "reference"}]` |
| YAZI_BUILD_BOOTSTRAPPED | Internal recursion guard preventing yazi-build/build.rs from re-cloning after bootstrapping. | no | yazi-build | builds | yazi-build/build.rs:11 | no |  |  | `[{"where": "script", "at": "yazi-build/build.rs:67", "how": "literal"}]` |
| RUSTC_BOOTSTRAP | Enables unstable trim-paths and share-generics flags in .cargo/release.toml during release builds. | no | yazi-build | builds | yazi-build/src/build.rs:17 | no |  | yazi-build/src/build.rs:17 | `[{"where": "script", "at": "yazi-build/src/build.rs:17", "how": "literal"}]` |
| CARGO_INSTALL_ROOT | Overrides the target installation root for cargo xtask install. | no | yazi-build | builds | yazi-build/src/common.rs:8 | no |  | yazi-build/src/common.rs:11 |  |
| CARGO_HOME | Determines the default bin directory (~/.cargo/bin) for cargo xtask install. | no | yazi-build | builds | yazi-build/src/common.rs:18 | no |  | yazi-build/src/common.rs:19 |  |
| JEMALLOC_SYS_WITH_MALLOC_CONF | Configures tikv-jemalloc-sys to use a single allocation arena (narenas:1) at build time. | no |  | builds | .cargo/config.toml:16 | no |  | .cargo/config.toml:16 | `[{"where": "script", "at": ".cargo/config.toml:16", "how": "literal"}]` |
| RUSTONIG_SYSTEM_LIBONIG | Instructs onig_sys to link dynamically against the system Oniguruma library in Nix. | no |  | builds | nix/yazi-unwrapped.nix:42 | no | linking against system libonig in Nix builds |  | `[{"where": "script", "at": "nix/yazi-unwrapped.nix:42", "how": "literal"}]` |
| RUSTC_WRAPPER | Wraps rustc with sccache in GitHub Actions workflows. | no |  | builds, tests | .github/workflows/test.yml:11, .github/workflows/check.yml:11, .github/workflows/draft.yml:77 | no | sccache compiler caching in CI |  | `[{"where": "ci", "at": ".github/workflows/test.yml:11", "how": "literal"}]` |
| SCCACHE_GHA_ENABLED | Enables GitHub Actions cache storage for sccache in CI. | no |  | builds, tests | .github/workflows/test.yml:10, .github/workflows/check.yml:10, .github/workflows/draft.yml:10 | no | GitHub Actions cache backend for sccache |  | `[{"where": "ci", "at": ".github/workflows/test.yml:10", "how": "literal"}]` |
| NIRI_SOCKET | Niri Wayland compositor socket checked to determine Ueberzug++ Wayland support. | no | yazi-adapter, yazi-cli | starts | yazi-adapter/src/drivers/ueberzug.rs:83, yazi-cli/src/env/env.rs:50 | no | Niri Wayland compositor detection for Ueberzug++ |  |  |
| SWAYSOCK | Sway IPC socket checked to determine Ueberzug++ Wayland support. | no | yazi-adapter, yazi-cli | starts | yazi-adapter/src/drivers/ueberzug.rs:84, yazi-cli/src/env/env.rs:51 | no | Sway Wayland compositor detection for Ueberzug++ |  |  |
| HYPRLAND_INSTANCE_SIGNATURE | Hyprland session signature checked to determine Ueberzug++ Wayland support. | no | yazi-adapter, yazi-cli | starts | yazi-adapter/src/drivers/ueberzug.rs:85, yazi-cli/src/env/env.rs:53 | no | Hyprland compositor detection for Ueberzug++ |  |  |
| WAYFIRE_SOCKET | Wayfire compositor socket checked to determine Ueberzug++ Wayland support. | no | yazi-adapter, yazi-cli | starts | yazi-adapter/src/drivers/ueberzug.rs:86, yazi-cli/src/env/env.rs:54 | no | Wayfire compositor detection for Ueberzug++ |  |  |
| SSH_CLIENT | SSH client indicator checked to detect remote SSH terminal sessions. | no | yazi-shared | starts | yazi-shared/src/env.rs:28 | no | SSH session detection |  |  |
| SSH_TTY | SSH TTY indicator checked to detect remote SSH terminal sessions. | no | yazi-shared | starts | yazi-shared/src/env.rs:28 | no | SSH session detection |  |  |
| SSH_CONNECTION | SSH connection indicator checked to detect remote SSH terminal sessions. | no | yazi-shared | starts | yazi-shared/src/env.rs:28 | no | SSH session detection |  |  |
| CARGO_TARGET_DIR | Cargo build target directory forced to target by yazi-build so staged artifacts land in a known path. | no | yazi-build | builds | yazi-build/src/build.rs:18, yazi-build/build.rs:68 | no |  | yazi-build/src/build.rs:18 | `[{"where": "script", "at": "yazi-build/src/build.rs:18", "how": "literal"}, {"where": "script", "at": "yazi-build/build.rs:68", "how": "literal"}]` |
| MACOSX_DEPLOYMENT_TARGET | Minimum macOS deployment target (10.12) configured for Cargo builds in .cargo/config.toml. | no |  | builds | .cargo/config.toml:5 | no |  | .cargo/config.toml:5 | `[{"where": "script", "at": ".cargo/config.toml:5", "how": "literal"}]` |
| JEMALLOC_SYS_WITH_LG_PAGE | Configures tikv-jemalloc-sys log2 page size (16 = 64 KiB) for ARM64/cross-platform builds. | no |  | builds | .cargo/config.toml:6 | no |  | .cargo/config.toml:6 | `[{"where": "script", "at": ".cargo/config.toml:6", "how": "literal"}]` |
| CARGO_NET_OFFLINE | Forces Cargo to run offline using vendored lockfile sources during Nix builds. | no |  | builds | nix/yazi-unwrapped.nix:41 | no | offline Cargo builds inside Nix sandbox |  | `[{"where": "script", "at": "nix/yazi-unwrapped.nix:41", "how": "literal"}]` |
| CACHIX_AUTH_TOKEN | Secret token authorizing CI uploads to the yazi Cachix Nix binary cache. | yes |  | release | .github/workflows/cachix.yml:27 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/cachix.yml:27", "how": "secret"}]` |
| SNAPCRAFT_STORE_CREDENTIALS | Snap Store credentials populated from secrets.SNAPCRAFT_TOKEN for snapcraft upload and promote. | yes |  | release | .github/workflows/draft.yml:213, .github/workflows/draft.yml:220, .github/workflows/publish.yml:60 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/draft.yml:213", "how": "secret"}]` |
| BUILDS_TOKEN | GitHub token triggering repository-dispatch events on yazi-rs/builds to publish APT packages. | yes |  | release | .github/workflows/draft.yml:288, .github/workflows/publish.yml:36 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/draft.yml:288", "how": "secret"}]` |
| WINGET_TOKEN | GitHub token used by winget-releaser to submit sxyazi.yazi updates to WinGet. | yes |  | release | .github/workflows/publish.yml:52 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/publish.yml:52", "how": "secret"}]` |
| GITHUB_TOKEN | GitHub Actions token passed to stylua-action for downloading the StyLua binary. | yes |  | tests | .github/workflows/check.yml:56 | no |  |  | `[{"where": "ci", "at": ".github/workflows/check.yml:56", "how": "secret"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Root documentation, license, and formatter/linter configuration files (README.md, CHANGELOG.md, CONTRIBUTING.md, CODE_OF_CONDUCT.md, AGENTS.md, LICENSE, LICENSE-ICONS, .gitignore, .luarc.json, cspell.json, rustfmt.toml, stylua.toml) | Documentation, legal notices, and developer editor/linter settings rather than runtime or build components; covered under the root system node only. |
| User-installed Lua plugins and custom Lua HTTP/VFS targets | yazi-binding/src/http/transport.rs exposes a generic reqwest/hyper HTTP client (TCP and Unix socket) and yazi-vfs/src/engine/lua/ supports arbitrary Lua VFS providers, but no preset plugin in this repository calls external HTTP endpoints; concrete URLs depend on user-installed plugins. |
| Optional host CLI tools and terminal multiplexers | Host executables (file, ffmpeg, ffprobe, pdftoppm, magick, resvg, jq, 7zz, fd, rg, fzf, zoxide, ueberzugpp, chafa, tmux, git, $EDITOR) are grouped as one external provider node because they are optional OS binaries invoked dynamically based on file MIME type, terminal capabilities, and user config. |
| yazi-rs/builds APT repository and yazi-rs/manpages repository | Referenced externally by .github/workflows/draft.yml, publish.yml, and nix/yazi-unwrapped.nix; their source files live outside this checkout. |

### Of the graph

| what | class |
| --- | --- |
| routes is empty because Yazi is a Ratatui terminal file manager and CLI using Unix-socket DDS IPC rather than an HTTP server | no_http_routes |
| Over 150 actor handlers across 10 UI layers (yazi-actor/src/{app,mgr,tasks,spot,pick,input,confirm,help,cmp,which}) dispatched dynamically by name in yazi-fm/src/executor.rs were not enumerated individually as entry points | large_action_catalog |
| Lua previewer, preloader, spotter, fetcher, and VFS provider plugins are resolved dynamically at runtime from TOML MIME/URL rules in yazi.toml and vfs.toml and from user files under $YAZI_CONFIG_HOME/plugins/ | dynamic_dispatch |
| yazi-binding/src/http/transport.rs exposes a generic reqwest/hyper HTTP client (TCP and Unix socket) to Lua plugins; no preset plugin invokes it, so target hosts exist only in user-installed plugins | dynamic_url |
| Remote SFTP server host, port, user, and authentication method (password, private key, certificate, or SSH_AUTH_SOCK agent) come from user-supplied vfs.toml at runtime | address_from_config |
| Preset TOML configs (yazi-config/preset/) and preset Lua components/plugins (yazi-plugin/preset/) are embedded into the compiled binary via macros in yazi-macro/src/asset.rs | compile_time_embedding |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | Yazi has no user login or application authentication | Both yazi (TUI) and ya (CLI) are local terminal programs; optional remote SFTP servers configured in vfs.toml use outbound user SSH credentials rather than signing in to Yazi. | no_login |
| yazi-fm | Terminal file manager has no automated PTY or interactive TUI tests | yazi-fm has no test files and CI runs only unit tests across library crates. | no_ui_tests |
| yazi-cli | Companion CLI has no automated CLI or DDS integration tests | yazi-cli has no test files in the repository. | no_ui_tests |
| yazi-fm | No native debugger configuration (.vscode/launch.json or lldb/gdb launcher) is declared for yazi | Only YAZI_LOG=debug tracing is documented (AGENTS.md:57); attaching a native debugger to a raw-mode TUI requires a separate terminal and is not declared. | no_debug |
| yazi-cli | No debug command or launcher is declared for ya | No debugger configuration exists in the repository. | no_debug |
|  | Workspace lint, format, type-check, and release upload commands: cargo clippy --all (.github/workflows/check.yml:31), rustfmt +nightly --check (.github/workflows/check.yml:48), stylua --color always --check . (.github/workflows/check.yml:58), cargo check -p <package> (AGENTS.md:60), scripts/bump.sh, scripts/icons/generate.lua, snapcraft upload/promote (.github/workflows/draft.yml:215, .github/workflows/publish.yml:63) | Static analysis, formatting, version bumping, icon generation, and store publishing are outside the five command kinds. | other_kind |
|  | External APT packaging repository yazi-rs/builds and manpage repository yazi-rs/manpages | Dispatched from .github/workflows/draft.yml:289 and .github/workflows/publish.yml:37 and fetched in nix/yazi-unwrapped.nix:89; their build scripts live outside this checkout. | outside_repository |
| yazi-adapter | yazi-adapter has no unit or integration tests | No #[test], #[tokio::test], or tests/ directory exists under yazi-adapter/. | no_tests |
| yazi-boot | yazi-boot has no unit or integration tests | No #[test], #[tokio::test], or tests/ directory exists under yazi-boot/. | no_tests |
| yazi-cli | yazi-cli has no unit or integration tests | No #[test], #[tokio::test], or tests/ directory exists under yazi-cli/. | no_tests |
| yazi-codegen | yazi-codegen has no unit or integration tests | No #[test], #[tokio::test], or tests/ directory exists under yazi-codegen/. | no_tests |
| yazi-dds | yazi-dds has no unit or integration tests | No #[test], #[tokio::test], or tests/ directory exists under yazi-dds/. | no_tests |
| yazi-emulator | yazi-emulator has no unit or integration tests | No #[test], #[tokio::test], or tests/ directory exists under yazi-emulator/. | no_tests |
| yazi-ffi | yazi-ffi has no unit or integration tests | No #[test], #[tokio::test], or tests/ directory exists under yazi-ffi/. | no_tests |
| yazi-fm | yazi-fm has no unit or integration tests | No #[test], #[tokio::test], or tests/ directory exists under yazi-fm/. | no_tests |
| yazi-headless | yazi-headless has no unit or integration tests | No #[test], #[tokio::test], or tests/ directory exists under yazi-headless/. | no_tests |
| yazi-macro | yazi-macro has no unit or integration tests | No #[test], #[tokio::test], or tests/ directory exists under yazi-macro/. | no_tests |
| yazi-parser | yazi-parser has no unit or integration tests | No #[test], #[tokio::test], or tests/ directory exists under yazi-parser/. | no_tests |
| yazi-proxy | yazi-proxy has no unit or integration tests | No #[test], #[tokio::test], or tests/ directory exists under yazi-proxy/. | no_tests |
| yazi-runner | yazi-runner has no unit or integration tests | No #[test], #[tokio::test], or tests/ directory exists under yazi-runner/. | no_tests |
| yazi-scheduler | yazi-scheduler has no unit or integration tests | No #[test], #[tokio::test], or tests/ directory exists under yazi-scheduler/. | no_tests |
| yazi-sftp | yazi-sftp has no unit or integration tests | No #[test], #[tokio::test], or tests/ directory exists under yazi-sftp/. | no_tests |
| yazi-term | yazi-term has no unit or integration tests | No #[test], #[tokio::test], or tests/ directory exists under yazi-term/. | no_tests |
| yazi-tty | yazi-tty has no unit or integration tests | No #[test], #[tokio::test], or tests/ directory exists under yazi-tty/. | no_tests |
| yazi-tui | yazi-tui has no unit or integration tests | No #[test], #[tokio::test], or tests/ directory exists under yazi-tui/. | no_tests |
| yazi-version | yazi-version has no unit or integration tests | No #[test], #[tokio::test], or tests/ directory exists under yazi-version/. | no_tests |
| yazi-watcher | yazi-watcher has no unit or integration tests | No #[test], #[tokio::test], or tests/ directory exists under yazi-watcher/. | no_tests |
| yazi-widgets | yazi-widgets has no unit or integration tests | No #[test], #[tokio::test], or tests/ directory exists under yazi-widgets/. | no_tests |
