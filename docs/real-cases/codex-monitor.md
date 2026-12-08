# Codex Monitor (`codex-monitor`)

Written by `python tests/references/case_pages.py` from the references in `examples/codex-monitor/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/Dimillian/CodexMonitor |
| commit | dd61b9abd37de5ded86e82b9fe8a83fd49d46fa5 |
| licence | MIT |
| why | React + Vite + Tauri 2 desktop and iOS app declaring mobile target (src-tauri/tauri.ios.conf.json, src-tauri/gen/apple) |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 59 |
| flows | 31 |
| flow steps | 194 |
| modules | 3 |
| entry points | 461 |
| routes joined to callers | 217 |
| external calls | 32 |
| stores | 16 |
| declared commands | 36 |
| proposed commands | 2 |
| environment variables | 48 |
| of which secret | 9 |
| logins | 3 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Codex Monitor | altro |  |  |  | The whole system: a cross-platform Tauri 2 desktop and iOS application for orchestrating multiple Codex agents across workspaces, its headless TCP remote daemon and control CLI, its public website, and its CI/release automation. | . | `[{"at": "src-tauri/tauri.conf.json:3", "has": "\"productName\": \"Codex Monitor\""}, {"at": "package.json:2", "has": "\"name\": \"codex-monitor\""}, {"at": "src-tauri/Cargo.toml:2", "has": "name = \"codex-monitor\""}]` |  |  |  |  |  |
| Web UI | applicazione |  | Codex Monitor | Mac, Windows PC, Linux PC, iPhone and iPad | The React 19 + Vite single-page webview interface rendered inside the Tauri desktop and iOS windows: home dashboard, workspace sidebar, agent chat and composer, git/GitHub diff viewer, file tree, prompts, settings, terminal dock, debug log, and about window. | index.html, src, public, package.json, vite.config.ts, tsconfig.json, tsconfig.node.json, .eslintrc.cjs, .eslintignore | `[{"at": "index.html:16", "has": "src=\"/src/main.tsx\""}, {"at": "src/App.tsx:51", "has": "export default function App()"}, {"at": "vite.config.ts:97", "has": "port: 1420"}]` |  |  |  |  |  |
| Tauri shell | applicazione |  | Codex Monitor | Mac, Windows PC, Linux PC, iPhone and iPad | The native Tauri 2 Rust host and iOS Xcode app wrapper that creates desktop/mobile webview windows, exposes 125 IPC commands, manages local codex app-server processes, Git/GitHub operations, PTY terminals, Whisper voice dictation, OS menus/tray, and remote TCP backend proxying. | src-tauri/src/main.rs, src-tauri/src/lib.rs, src-tauri/build.rs, src-tauri/Cargo.toml, src-tauri/Cargo.lock, src-tauri/tauri.conf.json, src-tauri/tauri.ios.conf.json, src-tauri/tauri.linux.conf.json, src-tauri/tauri.windows.conf.json, src-tauri/capabilities, src-tauri/icons, src-tauri/Info.plist, src-tauri/Entitlements.plist, src-tauri/gen/apple, src-tauri/tests | `[{"at": "src-tauri/src/main.rs:8", "has": "codex_monitor_lib::run()"}, {"at": "src-tauri/src/lib.rs:70", "has": "pub fn run()"}, {"at": "src-tauri/gen/apple/Sources/codex-monitor/main.mm:4", "has": "ffi::start_app();"}]` |  |  |  |  |  |
| Remote daemon | servizio o API |  | Codex Monitor | Mac, Windows PC, Linux PC | The headless TCP JSON-RPC server (codex_monitor_daemon, default port 4732) that hosts workspaces, Codex app-server sessions, Git/GitHub operations, and prompts for remote iOS or desktop clients over LAN or Tailscale. | src-tauri/src/bin/codex_monitor_daemon.rs, src-tauri/src/bin/codex_monitor_daemon | `[{"at": "src-tauri/src/bin/codex_monitor_daemon.rs:1913", "has": "fn main()"}, {"at": "src-tauri/src/bin/codex_monitor_daemon.rs:1935", "has": "TcpListener::bind(config.listen)"}]` |  |  |  |  |  |
| Daemon CLI | applicazione |  | Codex Monitor | Mac, Windows PC, Linux PC | The standalone command-line tool (codex_monitor_daemonctl) that starts, stops, inspects, and previews launch commands for the headless remote daemon without opening the desktop GUI. | src-tauri/src/bin/codex_monitor_daemonctl.rs, src-tauri/src/daemon_binary.rs | `[{"at": "src-tauri/src/bin/codex_monitor_daemonctl.rs:74", "has": "fn main()"}, {"at": "src-tauri/src/bin/codex_monitor_daemonctl.rs:45", "has": "enum CliCommand"}]` |  |  |  |  |  |
| Website | applicazione |  | Codex Monitor | Browser, GitHub Pages | The static marketing landing page and dynamic GitHub Releases changelog hosted at www.codexmonitor.app from docs/. | docs/index.html, docs/changelog.html, docs/styles.css, docs/CNAME, docs/assets, docs/screenshots | `[{"at": "docs/CNAME:1", "has": "www.codexmonitor.app"}, {"at": "docs/index.html:6", "has": "Codex Monitor - Orchestrate Codex agents across your workspaces"}]` |  |  |  |  |  |
| CI and release automation | funzionalità |  | Codex Monitor | GitHub Actions | GitHub Actions CI/release workflows, Nix flake packaging, desktop signing/OpenSSL bundling scripts, doctor/icon-sync scripts, and iOS simulator/device/TestFlight build scripts. | .github/workflows, scripts, flake.nix, flake.lock, .testflight.local.env.example | `[{"at": ".github/workflows/ci.yml:1", "has": "name: CI"}, {"at": ".github/workflows/release.yml:1", "has": "name: Release"}, {"at": "flake.nix:2", "has": "CodexMonitor Tauri app"}]` |  |  |  |  |  |
| Home dashboard | schermata |  | Web UI | Mac, Windows PC, Linux PC, iPhone and iPad | The landing screen inside the app showing quick workspace actions, latest agent runs across workspaces, local token/time usage charts, and account rate limits. | src/features/home | `[{"at": "src/features/home/components/Home.tsx:35", "has": "export function Home("}, {"at": "src/features/home/hooks/useLocalUsage.ts:43", "has": "localUsageSnapshot(30"}]` |  |  |  |  |  |
| Workspace home | schermata |  | Web UI | Mac, Windows PC, Linux PC, iPhone and iPad | The per-workspace launch view where the developer starts single or multi-model runs in local or worktree mode, inspects recent workspace runs, initializes Git, and edits the workspace AGENTS.md file. | src/features/workspaces/components/WorkspaceHome.tsx, src/features/workspaces/components/WorkspaceHomeHistory.tsx, src/features/workspaces/components/WorkspaceHomeRunControls.tsx, src/features/workspaces/components/WorkspaceHomeGitInitBanner.tsx, src/features/workspaces/hooks/useWorkspaceHome.ts, src/features/workspaces/hooks/useWorkspaceAgentMd.ts | `[{"at": "src/features/workspaces/hooks/useWorkspaceHome.ts:487", "has": "startThreadForWorkspace(activeWorkspace.id"}, {"at": "src/features/workspaces/hooks/useWorkspaceAgentMd.ts:27", "has": "readAgentMd(requestWorkspaceId)"}]` |  |  |  |  |  |
| Agent conversation | schermata |  | Web UI | Mac, Windows PC, Linux PC, iPhone and iPad | The main conversation workspace showing streaming Codex messages, diffs, tool calls, plan view, approval toasts, and the composer with model/effort/access pickers, image attachments, autocomplete, and voice dictation. | src/features/threads, src/features/messages, src/features/composer, src/features/plan, src/features/collaboration, src/features/models, src/features/skills, src/features/apps, src/features/dictation, src/features/shared, src/features/design-system | `[{"at": "src/features/threads/hooks/useThreadMessaging.ts:251", "has": "sendUserMessageService("}, {"at": "src/features/composer/components/Composer.tsx:405", "has": "onSend(trimmed, attachedImages"}, {"at": "src/features/dictation/hooks/useDictation.ts:86", "has": "startDictation(preferredLanguage)"}]` |  |  |  |  |  |
| Workspace sidebar | schermata |  | Web UI | Mac, Windows PC, Linux PC, iPhone and iPad | The workspace navigation tree with grouped projects, worktree/clone/Git-URL creation modals, thread lists, external editor launch menu, and account status/switching popover. | src/features/app/components/Sidebar.tsx, src/features/app/components/SidebarHeader.tsx, src/features/app/components/SidebarBottomRail.tsx, src/features/app/components/SidebarWorkspaceGroups.tsx, src/features/app/components/OpenAppMenu.tsx, src/features/app/components/AppModals.tsx, src/features/app/hooks/useWorkspaceActions.ts, src/features/workspaces/components | `[{"at": "src/features/app/components/Sidebar.tsx:160", "has": "export const Sidebar"}, {"at": "src/features/app/hooks/useWorkspaceActions.ts:55", "has": "addWorkspace()"}, {"at": "src/features/app/components/OpenAppMenu.tsx:142", "has": "openWorkspaceIn(path"}]` |  |  |  |  |  |
| Git and GitHub panel | schermata |  | Web UI | Mac, Windows PC, Linux PC, iPhone and iPad | The Git status, staged/unstaged diff viewer, commit/push/pull/sync controls, branch switcher, commit log, and GitHub Issues and Pull Requests inspector with Ask PR thread launch. | src/features/git, src/features/app/hooks/useGitCommitController.ts | `[{"at": "src/features/git/components/GitDiffPanel.tsx:149", "has": "export function GitDiffPanel"}, {"at": "src/features/git/hooks/useGitDiffs.ts:51", "has": "getGitDiffs(workspaceId)"}, {"at": "src/features/git/hooks/useGitHubPullRequests.ts:37", "has": "getGitHubPullRequests(workspaceId)"}]` |  |  |  |  |  |
| File explorer panel | schermata |  | Web UI | Mac, Windows PC, Linux PC, iPhone and iPad | The searchable workspace file tree with material icons and inline read-only file preview popover. | src/features/files | `[{"at": "src/features/files/components/FileTreePanel.tsx:163", "has": "export function FileTreePanel"}, {"at": "src/features/files/components/FileTreePanel.tsx:393", "has": "readWorkspaceFile(workspaceId, previewPath)"}]` |  |  |  |  |  |
| Prompt library panel | schermata |  | Web UI | Mac, Windows PC, Linux PC, iPhone and iPad | The panel for browsing, creating, editing, deleting, moving, and invoking global and workspace-scoped Markdown prompt templates. | src/features/prompts | `[{"at": "src/features/prompts/components/PromptPanel.tsx:73", "has": "export function PromptPanel"}, {"at": "src/features/prompts/hooks/useCustomPrompts.ts:56", "has": "getPromptsList(workspaceId)"}]` |  |  |  |  |  |
| Terminal dock | schermata |  | Web UI | Mac, Windows PC, Linux PC | The multi-tab xterm.js terminal dock connected to native PTY shell sessions on desktop. | src/features/terminal | `[{"at": "src/features/terminal/components/TerminalDock.tsx:15", "has": "export function TerminalDock"}, {"at": "src/features/terminal/hooks/useTerminalSession.ts:337", "has": "openTerminalSession(activeWorkspace.id"}]` |  |  |  |  |  |
| Settings | schermata |  | Web UI | Mac, Windows PC, Linux PC, iPhone and iPad | The 13-section settings modal covering projects, environments, display/sound, composer presets, Whisper dictation models, keyboard shortcuts, open-in apps, Git, remote server/Tailscale daemon, multi-agent configs, Codex CLI doctor/update, and feature flags. | src/features/settings | `[{"at": "src/features/settings/components/SettingsView.tsx:70", "has": "export function SettingsView("}, {"at": "src/features/settings/hooks/useAppSettings.ts:315", "has": "updateAppSettings(normalized)"}]` |  |  |  |  |  |
| Mobile server setup | schermata |  | Web UI | iPhone and iPad | The onboarding modal on mobile that captures the desktop Tailscale daemon host and shared token, saves settings, and validates connectivity. | src/features/mobile | `[{"at": "src/features/mobile/components/MobileServerSetupWizard.tsx:18", "has": "export function MobileServerSetupWizard"}, {"at": "src/features/mobile/hooks/useMobileServerSetup.ts:98", "has": "listWorkspaces()"}]` |  |  |  |  |  |
| Debug log panel | schermata |  | Web UI | Mac, Windows PC, Linux PC, iPhone and iPad | The diagnostic drawer showing raw Codex app-server events, client requests, errors, and copy/clear controls. | src/features/debug | `[{"at": "src/features/debug/components/DebugPanel.tsx:28", "has": "export function DebugPanel"}, {"at": "src/features/debug/hooks/useDebugLog.ts:25", "has": "export function useDebugLog()"}]` |  |  |  |  |  |
| About window | schermata |  | Web UI | Mac, Windows PC, Linux PC | The secondary Tauri window (label 'about') displaying the Codex Monitor version and links to GitHub and X. | src/features/about | `[{"at": "src/App.tsx:54", "has": "windowLabel === \"about\""}, {"at": "src/features/about/components/AboutView.tsx:8", "has": "export function AboutView()"}]` |  |  |  |  |  |
| Tauri bridge | funzionalità |  | Web UI |  | The typed IPC client (src/services/tauri.ts) invoking all 125 Tauri commands, the Tauri event subscription hub (src/services/events.ts), root shell orchestration, layout controllers, and account-switching bridge. | src/services, src/features/app, src/features/layout, src/hooks, src/utils, src/styles, src/types.ts, src/main.tsx, src/App.tsx | `[{"at": "src/services/tauri.ts:481", "has": "invoke(\"send_user_message\""}, {"at": "src/services/events.ts:89", "has": "createEventHub<AppServerEvent>(\"app-server-event\")"}]` |  |  |  |  |  |
| Update manager | funzionalità |  | Web UI | Mac, Windows PC, Linux PC | Checks for signed Tauri app updates, streams download/install progress in a toast, triggers app relaunch, and fetches GitHub release notes after updating. | src/features/update, src/features/app/hooks/useUpdaterController.ts | `[{"at": "src/features/update/hooks/useUpdater.ts:102", "has": "await check()"}, {"at": "src/features/update/utils/postUpdateRelease.ts:100", "has": "await fetch(url"}]` |  |  |  |  |  |
| Notifications and audio | funzionalità |  | Web UI |  | Delivers in-app error toasts, OS notifications for completed or approval-blocked agent turns, and success/error notification sounds. | src/features/notifications, src/utils/notificationSounds.ts, src/assets | `[{"at": "src/features/notifications/hooks/useAgentSystemNotifications.ts:58", "has": "sendNotification(title, body"}, {"at": "src/features/notifications/hooks/useAgentSoundNotifications.ts:37", "has": "playNotificationSound(url, label"}]` |  |  |  |  |  |
| Browser local storage | database |  | Web UI | Mac, Windows PC, Linux PC, iPhone and iPad | Webview localStorage keys holding UI layout sizes, collapsed workspace groups, thread sort order, custom thread names/pins/activity, prompt history, preferred open-in app, and pending post-update version. | src/features/threads/utils/threadStorage.ts, src/features/layout/hooks/useResizablePanels.ts, src/features/app/hooks/useCollapsedGroups.ts, src/features/app/hooks/useThreadListSortKey.ts, src/features/composer/hooks/usePromptHistory.ts, src/features/update/utils/postUpdateRelease.ts, store:localStorage/codexmonitor.pendingPostUpdateVersion, store:localStorage/open-workspace-app | `[{"at": "src/features/threads/utils/threadStorage.ts:63", "has": "window.localStorage.setItem"}, {"at": "src/features/update/utils/postUpdateRelease.ts:47", "has": "window.localStorage.setItem"}]` |  |  |  |  |  |
| Codex IPC and session manager | servizio o API |  | Tauri shell |  | Spawns per-workspace codex app-server child processes over JSON-RPC stdio, manages threads, turns, reviews, approvals, OpenAI/ChatGPT login, multi-agent TOML configs, approval prefix rules, and Codex CLI doctor/update. | src-tauri/src/codex, src-tauri/src/backend, src-tauri/src/event_sink.rs, src-tauri/src/rules.rs, src-tauri/src/shared/codex_core.rs, src-tauri/src/shared/codex_aux_core.rs, src-tauri/src/shared/codex_update_core.rs, src-tauri/src/shared/agents_config_core.rs, src-tauri/src/shared/config_toml_core.rs, src-tauri/src/shared/account.rs | `[{"at": "src-tauri/src/backend/app_server.rs:763", "has": "vec![\"app-server\".to_string()]"}, {"at": "src-tauri/src/codex/mod.rs:339", "has": "pub(crate) async fn send_user_message("}, {"at": "src-tauri/src/event_sink.rs:18", "has": "self.app.emit(\"app-server-event\""}]` |  |  |  |  |  |
| Workspace IPC | servizio o API |  | Tauri shell |  | Handles workspace CRUD, Git URL cloning, worktree and clone agent creation, workspace file tree listing and preview reading, AGENTS.md and global config.toml editing, and launching workspaces in external apps. | src-tauri/src/workspaces, src-tauri/src/files, src-tauri/src/shared/files_core.rs, src-tauri/src/shared/workspaces_core.rs, src-tauri/src/shared/workspaces_core, src-tauri/src/shared/worktree_core.rs, src-tauri/src/shared/workspace_rpc.rs | `[{"at": "src-tauri/src/workspaces/commands.rs:146", "has": "pub(crate) async fn add_workspace("}, {"at": "src-tauri/src/workspaces/commands.rs:241", "has": "pub(crate) async fn add_worktree("}, {"at": "src-tauri/src/files/ops.rs:6", "has": "pub(crate) fn read_with_policy("}]` |  |  |  |  |  |
| Git and GitHub IPC | servizio o API |  | Tauri shell |  | Computes Git status, diffs, logs, and branches via libgit2 and git CLI, runs stage/revert/commit/push/pull/fetch/sync operations, and queries GitHub Issues and Pull Requests via the gh CLI. | src-tauri/src/git, src-tauri/src/git_utils.rs, src-tauri/src/shared/git_core.rs, src-tauri/src/shared/git_rpc.rs, src-tauri/src/shared/git_ui_core.rs, src-tauri/src/shared/git_ui_core | `[{"at": "src-tauri/src/git/mod.rs:375", "has": "pub(crate) async fn get_git_diffs("}, {"at": "src-tauri/src/git/mod.rs:249", "has": "pub(crate) async fn commit_git("}, {"at": "src-tauri/src/shared/git_ui_core/github.rs:178", "has": "tokio_command(\"gh\")"}]` |  |  |  |  |  |
| Settings and usage IPC | servizio o API |  | Tauri shell |  | Loads and persists app settings, manages workspace and global Markdown prompts, and scans local Codex session JSONL logs to compute token and agent-time usage snapshots. | src-tauri/src/settings, src-tauri/src/shared/settings_core.rs, src-tauri/src/prompts.rs, src-tauri/src/shared/prompts_core.rs, src-tauri/src/local_usage.rs, src-tauri/src/shared/local_usage_core.rs, src-tauri/src/state.rs, src-tauri/src/storage.rs, src-tauri/src/types.rs | `[{"at": "src-tauri/src/settings/mod.rs:21", "has": "pub(crate) async fn update_app_settings("}, {"at": "src-tauri/src/prompts.rs:32", "has": "pub(crate) async fn prompts_create("}, {"at": "src-tauri/src/local_usage.rs:10", "has": "pub(crate) async fn local_usage_snapshot("}]` |  |  |  |  |  |
| Remote backend client | funzionalità |  | Tauri shell |  | Proxies IPC calls over a token-authenticated TCP JSON-RPC stream to the remote daemon, forwards live daemon events to the webview, detects Tailscale hostnames, and starts/stops the desktop-managed daemon process. | src-tauri/src/remote_backend, src-tauri/src/tailscale | `[{"at": "src-tauri/src/remote_backend/tcp_transport.rs:15", "has": "TcpStream::connect(host.clone())"}, {"at": "src-tauri/src/tailscale/mod.rs:419", "has": "pub(crate) async fn tailscale_status()"}, {"at": "src-tauri/src/tailscale/daemon_commands.rs:215", "has": "tokio_command(&daemon_binary)"}]` |  |  |  |  |  |
| PTY terminal service | servizio o API |  | Tauri shell | Mac, Windows PC, Linux PC | Spawns interactive OS shell sessions with portable-pty on desktop, forwards terminal input/resize/close commands, and emits terminal-output and terminal-exit events (stubbed on mobile). | src-tauri/src/terminal.rs, src-tauri/src/terminal_mobile.rs | `[{"at": "src-tauri/src/terminal.rs:199", "has": "pub(crate) async fn terminal_open("}, {"at": "src-tauri/src/terminal.rs:221", "has": "native_pty_system()"}]` |  |  |  |  |  |
| Voice dictation service | servizio o API |  | Tauri shell | Mac, Windows PC, Linux PC | Downloads and SHA-256 verifies Whisper GGML models from Hugging Face, captures desktop microphone audio with cpal, transcribes speech locally via whisper-rs, and emits dictation-download and dictation-event updates (stubbed on mobile). | src-tauri/src/dictation | `[{"at": "src-tauri/src/dictation/real.rs:380", "has": "pub(crate) async fn dictation_download_model("}, {"at": "src-tauri/src/dictation/real.rs:740", "has": "pub(crate) async fn dictation_start("}, {"at": "src-tauri/src/dictation/real.rs:954", "has": "WhisperContext::new_with_params"}]` |  |  |  |  |  |
| Native desktop shell | funzionalità |  | Tauri shell | Mac, Windows PC, Linux PC, iPhone and iPad | Builds native application menus and shortcuts, maintains the macOS status-bar tray icon with recent threads and session usage, manages the About window and iOS edge-to-edge webview, and dispatches macOS osascript notification fallbacks. | src-tauri/src/menu.rs, src-tauri/src/menu_mobile.rs, src-tauri/src/tray.rs, src-tauri/src/window.rs, src-tauri/src/notifications.rs, src-tauri/src/shared/process_core.rs, src-tauri/src/utils.rs, src-tauri/src/shared/mod.rs | `[{"at": "src-tauri/src/menu.rs:63", "has": "pub(crate) fn build_menu"}, {"at": "src-tauri/src/tray.rs:67", "has": "pub(crate) fn set_tray_recent_threads"}, {"at": "src-tauri/src/notifications.rs:28", "has": "pub(crate) async fn send_notification_fallback"}]` |  |  |  |  |  |
| App data folder | filesystem |  | Tauri shell | Mac, Windows PC, Linux PC, iPhone and iPad | The platform application data directory storing workspaces.json, settings.json, managed Git worktrees, downloaded Whisper GGML models, and workspace-scoped prompt files. | src-tauri/src/state.rs, src-tauri/src/storage.rs, src-tauri/src/dictation/real.rs, src-tauri/src/shared/prompts_core.rs, src-tauri/src/shared/worktree_core.rs, store:app_data/workspaces.json, store:app_data/settings.json, store:app_data/worktrees, store:app_data/dictation, store:app_data/workspaces/prompts | `[{"at": "src-tauri/src/state.rs:52", "has": "data_dir.join(\"workspaces.json\")"}, {"at": "src-tauri/src/state.rs:53", "has": "data_dir.join(\"settings.json\")"}]` |  |  |  |  |  |
| Codex home folder | filesystem |  | Tauri shell | Mac, Windows PC, Linux PC | The Codex CLI home directory (~/.codex or CODEX_HOME) holding config.toml, auth.json, global AGENTS.md, managed multi-agent TOML files, global prompts, approval rules/default.rules, and sessions JSONL logs. | src-tauri/src/codex/home.rs, src-tauri/src/codex/config.rs, src-tauri/src/shared/account.rs, src-tauri/src/shared/agents_config_core.rs, src-tauri/src/shared/local_usage_core.rs, src-tauri/src/rules.rs, store:codex_home/config.toml, store:codex_home/auth.json, store:codex_home/agents, store:codex_home/prompts, store:codex_home/rules/default.rules, store:codex_home/sessions | `[{"at": "src-tauri/src/codex/home.rs:14", "has": "env::var(\"CODEX_HOME\")"}, {"at": "src-tauri/src/shared/account.rs:65", "has": "codex_home.join(\"auth.json\")"}, {"at": "src-tauri/src/rules.rs:11", "has": "codex_home.join(RULES_DIR).join(DEFAULT_RULES_FILE)"}]` |  |  |  |  |  |
| Local git repositories | filesystem |  | Tauri shell | Mac, Windows PC, Linux PC | The developer's local project directories, Git repositories, worktrees, and workspace AGENTS.md files read and modified by the app and Codex agents. | src-tauri/src/workspaces/files.rs, src-tauri/src/files/ops.rs, src-tauri/src/shared/git_core.rs, src-tauri/src/shared/git_ui_core/diff.rs | `[{"at": "src-tauri/src/workspaces/files.rs:17", "has": "pub(crate) fn list_workspace_files_inner"}, {"at": "src-tauri/src/files/policy.rs:32", "has": "filename: AGENTS_FILENAME"}]` |  |  |  |  |  |
| Daemon TCP RPC server | servizio o API |  | Remote daemon | Mac, Windows PC, Linux PC | Handles newline-delimited JSON-RPC connections over TCP (default 127.0.0.1:4732; 0.0.0.0:4732 when launched via daemonctl/Tailscale), validates the shared auth token, dispatches 104 daemon/workspace/codex/git/prompt RPC methods, and broadcasts live app-server events. | src-tauri/src/bin/codex_monitor_daemon/transport.rs, src-tauri/src/bin/codex_monitor_daemon/rpc.rs, src-tauri/src/bin/codex_monitor_daemon/rpc | `[{"at": "src-tauri/src/bin/codex_monitor_daemon/transport.rs:59", "has": "if method != \"auth\""}, {"at": "src-tauri/src/bin/codex_monitor_daemon/rpc/dispatcher.rs:3", "has": "pub(super) async fn dispatch_rpc_request("}]` |  |  |  |  |  |
| Landing page | schermata |  | Website | Browser | The public marketing page presenting Codex Monitor features, screenshots, workflow overview, and GitHub download links. | docs/index.html, docs/styles.css | `[{"at": "docs/index.html:64", "has": "<h1>Monitor your Codex situation.</h1>"}]` |  |  |  |  |  |
| Changelog page | schermata |  | Website | Browser | The public changelog page that fetches and renders GitHub release notes dynamically in the browser. | docs/changelog.html | `[{"at": "docs/changelog.html:102", "has": "https://api.github.com/repos/Dimillian/CodexMonitor/releases"}]` |  |  |  |  |  |
| CI pipeline | funzionalità |  | CI and release automation | GitHub Actions | Runs ESLint, TypeScript typecheck, Vitest JS tests, cross-platform Rust cargo tests, and cross-platform Tauri debug builds on pushes and pull requests to main. | .github/workflows/ci.yml | `[{"at": ".github/workflows/ci.yml:45", "has": "run: npm run test"}, {"at": ".github/workflows/ci.yml:97", "has": "run: cargo test"}]` |  |  |  |  |  |
| Desktop release pipeline | funzionalità |  | CI and release automation | GitHub Actions | Builds signed macOS, Linux (AppImage/RPM), and Windows (NSIS/MSI) Tauri bundles plus daemon binaries, notarizes the macOS app with Apple, generates latest.json, and publishes the GitHub Release. | .github/workflows/release.yml, scripts/macos-fix-openssl.sh | `[{"at": ".github/workflows/release.yml:91", "has": "npm run tauri -- build --bundles app"}, {"at": ".github/workflows/release.yml:587", "has": "gh release create"}]` |  |  |  |  |  |
| iOS build and TestFlight scripts | funzionalità |  | CI and release automation | Mac | Shell scripts that build, install, and launch the iOS app on Simulator or USB devices and archive, upload, and submit TestFlight builds via the asc CLI. | scripts/build_run_ios.sh, scripts/build_run_ios_device.sh, scripts/release_testflight_ios.sh, .testflight.local.env.example | `[{"at": "scripts/build_run_ios.sh:160", "has": "run tauri -- ios build"}, {"at": "scripts/release_testflight_ios.sh:275", "has": "asc builds upload"}]` |  |  |  |  |  |
| Developer | attore | external |  |  | A software developer using Codex Monitor on desktop or iOS to run and monitor Codex agents, inspect diffs, manage workspaces, and run commands. |  | `[{"at": "README.md:7", "has": "orchestrating multiple Codex agents across local workspaces"}]` | README.md:7, src/features/home/components/Home.tsx:59 |  |  |  |  |
| Visitor | attore | external |  |  | A person visiting the public Codex Monitor website and changelog in a web browser. |  | `[{"at": "docs/index.html:70", "has": "Get the app"}]` | docs/index.html:64, docs/changelog.html:64 |  |  |  |  |
| Maintainer | attore | external |  |  | A repository maintainer triggering CI, dispatching cross-platform desktop releases, or publishing iOS TestFlight builds. |  | `[{"at": ".github/workflows/release.yml:4", "has": "workflow_dispatch:"}]` | .github/workflows/release.yml:4, scripts/release_testflight_ios.sh:37 |  |  |  |  |
| Mac | dispositivo | external |  |  | macOS computer running the desktop Tauri app (with vibrancy, menu bar, tray icon, microphone, PTY shell, and daemon) and iOS Xcode builds. |  | `[{"at": "src-tauri/tauri.conf.json:59", "has": "\"macOS\": {"}]` | src-tauri/tauri.conf.json:59, src-tauri/Info.plist:1, src-tauri/src/tray.rs:114 |  |  |  |  |
| Windows PC | dispositivo | external |  |  | Windows computer running the desktop Tauri app (NSIS/MSI bundles, custom window decorations, PowerShell/cmd PTY, and daemon). |  | `[{"at": "package.json:34", "has": "src-tauri/tauri.windows.conf.json"}]` | src-tauri/tauri.windows.conf.json:1, package.json:34 |  |  |  |  |
| Linux PC | dispositivo | external |  |  | Linux computer running the desktop Tauri app (AppImage/RPM bundles, WebKitGTK, PTY shell, and daemon). |  | `[{"at": "src-tauri/src/lib.rs:71", "has": "#[cfg(target_os = \"linux\")]"}]` | src-tauri/tauri.linux.conf.json:1, src-tauri/src/lib.rs:71 |  |  |  |  |
| iPhone and iPad | dispositivo | external |  |  | iOS/iPadOS mobile device running the Tauri iOS app in remote-backend mode connected to a desktop daemon over Tailscale. |  | `[{"at": "src-tauri/tauri.ios.conf.json:3", "has": "com.dimillian.codexmonitor.ios"}]` | src-tauri/tauri.ios.conf.json:3, src-tauri/gen/apple/project.yml:4 |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser used to view the public website/changelog and complete OpenAI OAuth sign-in or open external GitHub links. |  | `[{"at": "src/features/app/hooks/useAccountSwitching.ts:172", "has": "openUrl(authUrl)"}]` | docs/index.html:1, src/features/app/hooks/useAccountSwitching.ts:172 |  |  |  |  |
| OpenAI Codex CLI | servizio o API | external |  |  | The external OpenAI Codex CLI (codex app-server) spawned per workspace to run agent threads, stream reasoning/tool events, check account rate limits, and perform OpenAI login. |  | `[{"at": "src-tauri/src/backend/app_server.rs:763", "has": "\"app-server\""}, {"at": "src-tauri/src/shared/account.rs:76", "has": "https://api.openai.com/auth"}]` | src-tauri/src/backend/app_server.rs:763, src-tauri/src/shared/account.rs:76, src-tauri/src/shared/codex_core.rs:681 | openai | provider | AI coding agent runtime, model provider, and ChatGPT/OpenAI account authentication | local codex app-server subprocess over JSON-RPC stdio and browser OAuth |
| GitHub | servizio o API | external |  |  | GitHub platform queried via gh CLI for repository issues/PRs and via HTTPS API/releases for Tauri app updates and changelog release notes. |  | `[{"at": "src-tauri/tauri.conf.json:68", "has": "https://github.com/Dimillian/CodexMonitor/releases/latest/download/latest.json"}, {"at": "src/features/update/utils/postUpdateRelease.ts:4", "has": "https://api.github.com/repos/Dimillian/CodexMonitor/releases"}]` | src-tauri/src/shared/git_ui_core/github.rs:178, src-tauri/tauri.conf.json:68, src/features/update/utils/postUpdateRelease.ts:4, docs/changelog.html:102 | github | piattaforma di integrazione | GitHub issues and pull requests integration, desktop updater feed, and release notes host | gh CLI subprocesses, Tauri updater HTTPS JSON endpoint, and HTTPS REST API calls |
| Hugging Face | servizio o API | external |  |  | Hugging Face model hub hosting ggerganov/whisper.cpp GGML model files downloaded on demand for local voice dictation. |  | `[{"at": "src-tauri/src/dictation/real.rs:125", "has": "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-tiny.bin"}]` | src-tauri/src/dictation/real.rs:125, src-tauri/src/dictation/real.rs:485 | huggingface | provider | download host for Whisper GGML speech-to-text model binaries | HTTPS streaming file downloads via reqwest with SHA-256 verification |
| Sentry | servizio o API | external |  |  | Sentry observability service initialized at Web UI startup to capture unhandled and explicit errors plus usage metrics (app_open, prompt_sent, thread_switched, workspace_added, workspace_switched, agent_created, worktree_agent_created, clone_agent_created). |  | `[{"at": "src/main.tsx:11", "has": "Sentry.init({"}, {"at": "src/main.tsx:17", "has": "Sentry.metrics.count(\"app_open\""}]` | src/main.tsx:3, src/main.tsx:11, package.json:40 | sentry | provider | frontend crash reporting and usage metric telemetry | HTTPS SDK ingestion via @sentry/react |
| Tailscale | gateway | external |  |  | Tailscale VPN mesh queried via local CLI for DNS hostnames and used to reach the desktop remote daemon from iOS or another machine. |  | `[{"at": "src-tauri/src/tailscale/mod.rs:99", "has": "OsString::from(\"tailscale\")"}]` | src-tauri/src/tailscale/mod.rs:99, src-tauri/src/remote_backend/tcp_transport.rs:15 | tailscale | provider | private mesh tailnet linking mobile or remote clients to the desktop daemon | local tailscale CLI status inspection and TCP connections to tailnet host:4732 |
| GitHub Actions | servizio o API | external |  |  | GitHub Actions CI/CD platform running lint, typecheck, JS/Rust tests, and multi-OS release builds. |  | `[{"at": ".github/workflows/ci.yml:11", "has": "runs-on: ubuntu-latest"}]` | .github/workflows/ci.yml:1, .github/workflows/release.yml:1 | github.actions | provider | continuous integration and cross-platform desktop release builds | YAML workflows executed on GitHub-hosted runners |
| GitHub Pages | servizio o API | external |  |  | GitHub Pages hosting serving the static marketing site and changelog from docs/. |  | `[{"at": "docs/index.html:17", "has": "https://dimillian.github.io/CodexMonitor/"}]` | docs/CNAME:1, docs/index.html:17 | github.pages | provider | static website hosting for www.codexmonitor.app | static HTML/CSS/assets published from docs/ with custom domain CNAME |
| App Store Connect | servizio o API | external |  |  | Apple App Store Connect and notarization service used by the macOS release workflow and the iOS TestFlight script. |  | `[{"at": "scripts/release_testflight_ios.sh:275", "has": "asc builds upload"}, {"at": ".github/workflows/release.yml:112", "has": "xcrun notarytool submit"}]` | scripts/release_testflight_ios.sh:275, .github/workflows/release.yml:112 | app-store | provider | iOS TestFlight distribution, beta review submission, and macOS app notarization | asc CLI API calls and xcrun notarytool submission |
| Google Fonts | servizio o API | external |  |  | Google Fonts CDN delivering DM Sans and Space Grotesk fonts to the public website. |  | `[{"at": "docs/index.html:29", "has": "https://fonts.googleapis.com/css2"}]` | docs/index.html:29, docs/changelog.html:29 |  | provider | web typography stylesheets for the public website | HTTPS stylesheet link tags in HTML |
| npm and Homebrew | servizio o API | external |  |  | External Homebrew and npm package registries called when the user upgrades @openai/codex from Settings. |  | `[{"at": "src-tauri/src/shared/codex_update_core.rs:191", "has": "run_npm_install_latest(\"@openai/codex\")"}, {"at": "src-tauri/src/shared/codex_update_core.rs:68", "has": "tokio_command(\"brew\")"}]` | src-tauri/src/shared/codex_update_core.rs:68, src-tauri/src/shared/codex_update_core.rs:128 | npm | provider | package managers invoked in-app to upgrade the installed Codex CLI | local npm install -g and brew upgrade subprocesses |
| External editors and apps | applicazione | external |  |  | User-selected local desktop applications (VS Code, Cursor, Zed, Ghostty, Antigravity, Finder, or custom commands) opened on a workspace path. |  | `[{"at": "src-tauri/src/shared/workspaces_core/io.rs:252", "has": "tokio_command(\"open\")"}]` | src-tauri/src/shared/workspaces_core/io.rs:252, src/features/app/components/OpenAppMenu.tsx:142 |  | piattaforma di integrazione | local IDEs, terminals, and file managers launched on a workspace directory | local OS open command or direct CLI invocation |

## 4. Flows

### Codex account sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale, hardware |
| nodes | Developer, Workspace sidebar, Tauri bridge, Codex IPC and session manager, OpenAI Codex CLI, Browser, Codex home folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Clicks Sign in / Switch account in the workspace sidebar |

**Effects**

| node | what |
| --- | --- |
| Browser | Opens the OpenAI OAuth authorization URL returned by codex app-server |
| Workspace sidebar | Displays the updated OpenAI/ChatGPT account email and plan type |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Workspace sidebar | account switch action | attiva | src/features/app/hooks/useAccountSwitching.ts:145 | handleSwitchAccount |
| 2 | Workspace sidebar | Tauri bridge | workspace id for Codex login | chiama | src/features/app/hooks/useAccountSwitching.ts:155 | runCodexLogin(workspaceId) |
| 3 | Tauri bridge | Codex IPC and session manager | codex_login IPC command | chiama | src/services/tauri.ts:772 | invoke<{ loginId: string; authUrl: string |
| 4 | Codex IPC and session manager | OpenAI Codex CLI | account/login/start JSON-RPC request | chiama | src-tauri/src/shared/codex_core.rs:681 | "account/login/start" |
| 5 | Tauri bridge | Browser | OpenAI auth URL via opener plugin | attiva | src/features/app/hooks/useAccountSwitching.ts:172 | openUrl(authUrl) |
| 6 | OpenAI Codex CLI | Codex IPC and session manager | account/updated notification | trasferisce | src-tauri/src/backend/app_server.rs:1069 | emit_app_server_event |
| 7 | Codex home folder | Codex IPC and session manager | auth.json JWT email and plan fallback | legge | src-tauri/src/shared/account.rs:65 | codex_home.join("auth.json") |
| 8 | Codex IPC and session manager | Tauri bridge | account/updated app-server event | trasferisce | src-tauri/src/event_sink.rs:18 | self.app.emit("app-server-event" |
| 9 | Tauri bridge | Workspace sidebar | refreshed account email and rate limits | trasferisce | src/features/app/hooks/useAccountSwitching.ts:129 | method === "account/updated" |
| 10 | OpenAI Codex CLI | Codex home folder | OAuth tokens persisted to ~/.codex/auth.json | scrive | src-tauri/src/shared/account.rs:65 | codex_home.join("auth.json") |

### Remote daemon token authentication

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale, tecnico |
| nodes | Developer, Mobile server setup, Tauri bridge, Settings and usage IPC, App data folder, Workspace IPC, Remote backend client, Tailscale, Daemon TCP RPC server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Enters desktop Tailscale host and remote backend token and taps Connect & test |

**Effects**

| node | what |
| --- | --- |
| App data folder | Persists remote host and token in settings.json |
| Daemon TCP RPC server | Authenticates the TCP client session and returns workspace list |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Mobile server setup | Tailscale host and shared token | attiva | src/features/mobile/components/MobileServerSetupWizard.tsx:83 | onClick={onConnectTest} |
| 2 | Mobile server setup | Tauri bridge | updated remote backend settings | chiama | src/features/mobile/hooks/useMobileServerSetup.ts:147 | queueSaveSettings( |
| 3 | Tauri bridge | Settings and usage IPC | update_app_settings IPC call | chiama | src/services/tauri.ts:872 | export async function updateAppSettings |
| 4 | Settings and usage IPC | App data folder | settings.json with remote host and token | scrive | src-tauri/src/shared/settings_core.rs:56 | write_settings(settings_path |
| 5 | Mobile server setup | Tauri bridge | connectivity check via listWorkspaces | chiama | src/features/mobile/hooks/useMobileServerSetup.ts:98 | listWorkspaces() |
| 6 | Tauri bridge | Workspace IPC | list_workspaces IPC call | chiama | src-tauri/src/lib.rs:196 | workspaces::list_workspaces |
| 7 | Workspace IPC | Remote backend client | remote call forwarding in Remote mode | chiama | src-tauri/src/remote_backend/mod.rs:115 | pub(crate) async fn call_remote( |
| 8 | Remote backend client | Tailscale | TCP connection to remote tailnet host:4732 | chiama | src-tauri/src/remote_backend/tcp_transport.rs:15 | TcpStream::connect(host.clone()) |
| 9 | Tailscale | Daemon TCP RPC server | JSON-RPC auth handshake with shared token | trasferisce | src-tauri/src/remote_backend/mod.rs:219 | .call("auth", json!({ "token": token })) |

### Workspace addition and Codex session connection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Workspace sidebar, Tauri bridge, Workspace IPC, App data folder, Codex IPC and session manager, OpenAI Codex CLI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Adds a local project folder or clones from Git URL in the sidebar |

**Effects**

| node | what |
| --- | --- |
| App data folder | Saves the new workspace entry to workspaces.json |
| OpenAI Codex CLI | Runs a per-workspace codex app-server child process |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Workspace sidebar | selected workspace path or Git URL | attiva | src/features/app/components/Sidebar.tsx:878 | onAddWorkspace={onAddWorkspace} |
| 2 | Workspace sidebar | Tauri bridge | add workspace or clone URL request | chiama | src/features/app/hooks/useWorkspaceActions.ts:55 | addWorkspace() |
| 3 | Tauri bridge | Workspace IPC | add_workspace / connect_workspace IPC | chiama | src/services/tauri.ts:377 | invoke("connect_workspace" |
| 4 | Workspace IPC | App data folder | updated workspaces.json list | scrive | src-tauri/src/shared/workspaces_core/crud_persistence.rs:79 | write_workspaces(storage_path |
| 5 | Workspace IPC | Codex IPC and session manager | spawn workspace Codex session | chiama | src-tauri/src/shared/workspaces_core/connect.rs:94 | spawn_session(entry.clone() |
| 6 | Codex IPC and session manager | OpenAI Codex CLI | codex app-server process spawn over stdio | attiva | src-tauri/src/backend/app_server.rs:773 | command.spawn() |

### Worktree and clone workspace creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Workspace sidebar, Tauri bridge, Workspace IPC, Local git repositories, App data folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Submits the New Worktree or New Clone modal from a workspace |

**Effects**

| node | what |
| --- | --- |
| Local git repositories | Creates an isolated Git worktree or cloned repository copy |
| App data folder | Stores the worktree directory and persists the child workspace in workspaces.json |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Workspace sidebar | branch name, worktree name, and setup options | attiva | src/features/app/components/AppModals.tsx:214 | <WorktreePrompt |
| 2 | Workspace sidebar | Tauri bridge | worktree creation parameters | chiama | src/services/tauri.ts:300 | invoke<WorkspaceInfo>("add_worktree" |
| 3 | Tauri bridge | Workspace IPC | add_worktree IPC command | chiama | src-tauri/src/workspaces/commands.rs:241 | pub(crate) async fn add_worktree( |
| 4 | Workspace IPC | Local git repositories | git worktree add / clone operation | scrive | src-tauri/src/shared/workspaces_core/worktree.rs:165 | "worktree", "add" |
| 5 | Workspace IPC | App data folder | child worktree entry in workspaces.json | scrive | src-tauri/src/shared/workspaces_core/worktree.rs:243 | write_workspaces(storage_path |

### Agent conversation turn and streaming output

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Agent conversation, Tauri bridge, Codex IPC and session manager, OpenAI Codex CLI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Sends a prompt (with optional images, model, effort, or steer intent) in the composer |

**Effects**

| node | what |
| --- | --- |
| Agent conversation | Streams reasoning, tool calls, diffs, and assistant reply into the thread timeline |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Agent conversation | prompt text, images, and model settings | attiva | src/features/composer/components/Composer.tsx:405 | onSend(trimmed, attachedImages |
| 2 | Agent conversation | Tauri bridge | thread turn request | chiama | src/features/threads/hooks/useThreadMessaging.ts:251 | sendUserMessageService( |
| 3 | Tauri bridge | Codex IPC and session manager | send_user_message IPC call | chiama | src/services/tauri.ts:481 | invoke("send_user_message" |
| 4 | Codex IPC and session manager | OpenAI Codex CLI | turn/start JSON-RPC request over stdin | chiama | src-tauri/src/shared/codex_core.rs:524 | "turn/start" |
| 5 | OpenAI Codex CLI | Codex IPC and session manager | streaming JSON-RPC event lines over stdout | trasferisce | src-tauri/src/backend/app_server.rs:801 | lines.next_line().await |
| 6 | Codex IPC and session manager | Tauri bridge | app-server-event Tauri emission | trasferisce | src-tauri/src/event_sink.rs:18 | self.app.emit("app-server-event" |
| 7 | Tauri bridge | Agent conversation | dispatched thread deltas and tool items | trasferisce | src/features/app/hooks/useAppServerEvents.ts:178 | subscribeAppServerEvents( |

### Tool approval response and prefix rule persistence

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | OpenAI Codex CLI, Codex IPC and session manager, Tauri bridge, Agent conversation, Developer, Codex home folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | OpenAI Codex CLI | Requests user approval for a command execution or file change |
| controllo dell'interfaccia | Developer | Approves, denies, or remembers an allow prefix rule in the approval toast |

**Effects**

| node | what |
| --- | --- |
| OpenAI Codex CLI | Receives the JSON-RPC approval decision to resume or decline the action |
| Codex home folder | Appends remembered prefix_rule allow entries to rules/default.rules |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | OpenAI Codex CLI | Codex IPC and session manager | server approval request event | trasferisce | src-tauri/src/backend/app_server.rs:922 | emit_app_server_event |
| 2 | Codex IPC and session manager | Tauri bridge | app-server-event approval payload | trasferisce | src-tauri/src/event_sink.rs:18 | self.app.emit("app-server-event" |
| 3 | Tauri bridge | Agent conversation | queued approval toast prompt | trasferisce | src/features/app/hooks/useAppServerEvents.ts:178 | subscribeAppServerEvents( |
| 4 | Developer | Agent conversation | approval decision and optional remember command | attiva | src/features/threads/hooks/useThreadApprovals.ts:38 | const handleApprovalDecision = useCallback( |
| 5 | Agent conversation | Tauri bridge | server request response and prefix pattern | chiama | src/features/threads/hooks/useThreadApprovals.ts:57 | rememberApprovalRule( |
| 6 | Tauri bridge | Codex IPC and session manager | respond_to_server_request and remember_approval_rule IPC | chiama | src/services/tauri.ts:532 | invoke("respond_to_server_request" |
| 7 | Codex IPC and session manager | OpenAI Codex CLI | JSON-RPC approval reply | trasferisce | src-tauri/src/codex/mod.rs:839 | pub(crate) async fn respond_to_server_request( |
| 8 | Codex IPC and session manager | Codex home folder | prefix_rule entry appended to default.rules | scrive | src-tauri/src/shared/codex_core.rs:874 | rules::append_prefix_rule(&rules_path |

### Workspace home run launch and AGENTS.md editing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Workspace home, Tauri bridge, Workspace IPC, Local git repositories, Codex IPC and session manager, OpenAI Codex CLI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Edits AGENTS.md or launches one or more agent runs from the workspace home screen |

**Effects**

| node | what |
| --- | --- |
| Local git repositories | Writes updated workspace AGENTS.md instructions |
| OpenAI Codex CLI | Starts new Codex thread(s) with the submitted prompt |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Workspace home | AGENTS.md edits or multi-instance run prompt | attiva | src/features/workspaces/hooks/useWorkspaceHome.ts:487 | startThreadForWorkspace(activeWorkspace.id |
| 2 | Workspace home | Tauri bridge | read/write AGENTS.md and startThread calls | chiama | src/features/workspaces/hooks/useWorkspaceAgentMd.ts:62 | writeAgentMd(requestWorkspaceId, content) |
| 3 | Tauri bridge | Workspace IPC | file_read and file_write IPC for AGENTS.md | chiama | src/services/tauri.ts:939 | export async function writeAgentMd |
| 4 | Local git repositories | Workspace IPC | workspace AGENTS.md content | legge | src-tauri/src/files/ops.rs:6 | pub(crate) fn read_with_policy( |
| 5 | Workspace IPC | Local git repositories | updated AGENTS.md text | scrive | src-tauri/src/files/ops.rs:20 | pub(crate) fn write_with_policy( |
| 6 | Tauri bridge | Codex IPC and session manager | start_thread IPC command | chiama | src/services/tauri.ts:391 | invoke<any>("start_thread" |
| 7 | Codex IPC and session manager | OpenAI Codex CLI | thread/start JSON-RPC call | chiama | src-tauri/src/shared/codex_core.rs:263 | "thread/start" |

### Git diff inspection, commit, and push

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Git and GitHub panel, Tauri bridge, Git and GitHub IPC, Local git repositories |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Views workspace diffs, enters a commit message, and commits or pushes |

**Effects**

| node | what |
| --- | --- |
| Git and GitHub panel | Displays file diffs, status, branches, and commit history |
| Local git repositories | Stages, commits, and pushes changes in the Git repository |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Git and GitHub panel | diff inspection and commit/push trigger | attiva | src/features/git/components/GitDiffPanel.tsx:128 | onCommit?: |
| 2 | Git and GitHub panel | Tauri bridge | getGitDiffs, commitGit, and pushGit calls | chiama | src/features/app/hooks/useGitCommitController.ts:179 | commitGit(activeWorkspace.id |
| 3 | Tauri bridge | Git and GitHub IPC | get_git_diffs, commit_git, and push_git IPC | chiama | src/services/tauri.ts:661 | invoke("commit_git" |
| 4 | Local git repositories | Git and GitHub IPC | working tree and staged diffs | legge | src-tauri/src/shared/git_ui_core/diff.rs:465 | pub(super) async fn get_git_diffs_inner( |
| 5 | Git and GitHub IPC | Tauri bridge | file diff list returned from get_git_diffs | trasferisce | src/services/tauri.ts:616 | return invoke("get_git_diffs" |
| 6 | Tauri bridge | Git and GitHub panel | rendered file diffs for active workspace | trasferisce | src/features/git/hooks/useGitDiffs.ts:51 | const diffs = await getGitDiffs(workspaceId); |
| 7 | Git and GitHub IPC | Local git repositories | git commit and push mutations | scrive | src-tauri/src/shared/git_ui_core/commands.rs:471 | pub(super) async fn commit_git_inner( |

### File tree browsing and preview

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, File explorer panel, Tauri bridge, Workspace IPC, Local git repositories |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Searches the workspace file tree and selects a file to preview |

**Effects**

| node | what |
| --- | --- |
| File explorer panel | Displays the syntax-highlighted preview of the selected file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | File explorer panel | file selection in tree | attiva | src/features/files/components/FileTreePanel.tsx:163 | export function FileTreePanel |
| 2 | File explorer panel | Tauri bridge | readWorkspaceFile request | chiama | src/features/files/components/FileTreePanel.tsx:393 | readWorkspaceFile(workspaceId, previewPath) |
| 3 | Tauri bridge | Workspace IPC | list_workspace_files and read_workspace_file IPC | chiama | src/services/tauri.ts:929 | invoke<{ content: string; truncated: boolean }>("read_workspace_file" |
| 4 | Local git repositories | Workspace IPC | directory walk and bounded UTF-8 file contents | legge | src-tauri/src/workspaces/files.rs:69 | pub(crate) fn read_workspace_file_inner( |
| 5 | Workspace IPC | Local git repositories | workspace file path open request | usa | src-tauri/src/workspaces/files.rs:69 | pub(crate) fn read_workspace_file_inner( |
| 6 | Workspace IPC | Tauri bridge | file path list and UTF-8 preview content | trasferisce | src/services/tauri.ts:929 | invoke<{ content: string; truncated: boolean }>("read_workspace_file" |
| 7 | Tauri bridge | File explorer panel | resolved file preview text | trasferisce | src/features/files/components/FileTreePanel.tsx:393 | readWorkspaceFile(workspaceId, previewPath) |

### Custom prompt library authoring

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Prompt library panel, Tauri bridge, Settings and usage IPC, App data folder, Codex home folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Lists, creates, edits, moves, or deletes a workspace or global custom prompt |

**Effects**

| node | what |
| --- | --- |
| App data folder | Stores workspace-scoped prompt Markdown files |
| Codex home folder | Stores global prompt Markdown files under CODEX_HOME/prompts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Prompt library panel | prompt form submission | attiva | src/features/prompts/components/PromptPanel.tsx:231 | onCreatePrompt({ |
| 2 | Prompt library panel | Tauri bridge | getPromptsList and createPrompt calls | chiama | src/features/prompts/hooks/useCustomPrompts.ts:56 | getPromptsList(workspaceId) |
| 3 | Tauri bridge | Settings and usage IPC | prompts_list and prompts_create IPC | chiama | src/services/tauri.ts:819 | invoke<any>("prompts_create" |
| 4 | Settings and usage IPC | App data folder | workspace prompt Markdown file | scrive | src-tauri/src/shared/prompts_core.rs:366 | fs::write(&path, body) |
| 5 | Settings and usage IPC | Codex home folder | global prompt Markdown file in CODEX_HOME/prompts | scrive | src-tauri/src/shared/prompts_core.rs:38 | home.join("prompts") |

### Integrated PTY terminal session

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | Developer, Terminal dock, Tauri bridge, PTY terminal service, Mac |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Opens a terminal tab and types shell input |

**Effects**

| node | what |
| --- | --- |
| Mac | Executes interactive shell commands inside a native PTY |
| Terminal dock | Renders streaming terminal output in xterm.js |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Terminal dock | terminal open and keyboard input | attiva | src/features/terminal/hooks/useTerminalSession.ts:284 | writeTerminalSession(workspace.id |
| 2 | Terminal dock | Tauri bridge | openTerminalSession and writeTerminalSession calls | chiama | src/features/terminal/hooks/useTerminalSession.ts:337 | openTerminalSession(activeWorkspace.id |
| 3 | Tauri bridge | PTY terminal service | terminal_open and terminal_write IPC | chiama | src/services/tauri.ts:1013 | export async function openTerminalSession( |
| 4 | PTY terminal service | Mac | native PTY spawn and stdin bytes | usa | src-tauri/src/terminal.rs:221 | native_pty_system() |
| 5 | PTY terminal service | Tauri bridge | terminal-output and terminal-exit events | trasferisce | src-tauri/src/terminal.rs:128 | event_sink.emit_terminal_output(payload) |
| 6 | Tauri bridge | Terminal dock | decoded UTF-8 stream written to xterm.js | trasferisce | src/features/terminal/hooks/useTerminalSession.ts:206 | subscribeTerminalOutput( |

### Voice dictation capture and Whisper transcription

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | Developer, Agent conversation, Tauri bridge, Voice dictation service, Mac, App data folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento hardware | Developer | Holds or toggles dictation shortcut to speak into the desktop microphone |

**Effects**

| node | what |
| --- | --- |
| Agent conversation | Inserts the locally transcribed text into the composer |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Agent conversation | dictation start/stop trigger | attiva | src/features/composer/components/Composer.tsx:634 | onToggleDictation={onToggleDictation} |
| 2 | Agent conversation | Tauri bridge | startDictation and stopDictation calls | chiama | src/features/dictation/hooks/useDictation.ts:86 | startDictation(preferredLanguage) |
| 3 | Tauri bridge | Voice dictation service | dictation_start and dictation_stop IPC | chiama | src/services/tauri.ts:995 | export async function startDictation( |
| 4 | Mac | Voice dictation service | microphone PCM audio stream via cpal | trasferisce | src-tauri/src/dictation/real.rs:740 | pub(crate) async fn dictation_start( |
| 5 | App data folder | Voice dictation service | local Whisper GGML model binary | legge | src-tauri/src/dictation/real.rs:954 | WhisperContext::new_with_params |
| 6 | Voice dictation service | Tauri bridge | dictation-event waveform levels and transcript | trasferisce | src-tauri/src/dictation/real.rs:286 | app.emit("dictation-event" |
| 7 | Tauri bridge | Agent conversation | transcribed text inserted into composer | trasferisce | src/features/dictation/hooks/useDictation.ts:34 | subscribeDictationEvents( |
| 8 | Voice dictation service | Mac | cpal audio input stream request | usa | src-tauri/src/dictation/real.rs:740 | pub(crate) async fn dictation_start( |
| 9 | Voice dictation service | App data folder | Whisper model path lookup | usa | src-tauri/src/dictation/real.rs:954 | WhisperContext::new_with_params |

### Multi-agent configuration

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Settings, Tauri bridge, Codex IPC and session manager, Codex home folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Creates, updates, or deletes a managed Codex sub-agent in Settings > Agents |

**Effects**

| node | what |
| --- | --- |
| Codex home folder | Updates config.toml multi-agent settings and writes agents/<name>.toml |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Settings | agent name, instructions, model, and concurrency limits | attiva | src/features/settings/hooks/useSettingsAgentsSection.ts:192 | createAgent(input) |
| 2 | Settings | Tauri bridge | getAgentsSettings and createAgent calls | chiama | src/features/settings/hooks/useSettingsAgentsSection.ts:111 | getAgentsSettings() |
| 3 | Tauri bridge | Codex IPC and session manager | get_agents_settings and create_agent IPC | chiama | src/services/tauri.ts:228 | invoke<AgentsSettings>("create_agent" |
| 4 | Codex home folder | Codex IPC and session manager | existing CODEX_HOME/config.toml | legge | src-tauri/src/shared/agents_config_core.rs:92 | load_global_config_document(&codex_home) |
| 5 | Codex IPC and session manager | Codex home folder | updated config.toml and agent TOML file | scrive | src-tauri/src/shared/agents_config_core.rs:157 | std::fs::write(&target_path, template_content) |

### Workspace launch in external editor

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Workspace sidebar, Tauri bridge, Workspace IPC, External editors and apps |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Picks an editor, terminal, or Finder from the Open in menu |

**Effects**

| node | what |
| --- | --- |
| External editors and apps | Opens the workspace directory in the selected desktop application |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Workspace sidebar | chosen open-in target | attiva | src/features/app/components/OpenAppMenu.tsx:142 | openWorkspaceIn(path |
| 2 | Workspace sidebar | Tauri bridge | workspace path and app target | chiama | src/services/tauri.ts:352 | export async function openWorkspaceIn( |
| 3 | Tauri bridge | Workspace IPC | open_workspace_in IPC command | chiama | src-tauri/src/workspaces/commands.rs:643 | pub(crate) async fn open_workspace_in( |
| 4 | Workspace IPC | External editors and apps | OS open or CLI spawn with workspace path | attiva | src-tauri/src/shared/workspaces_core/io.rs:252 | tokio_command("open") |

### App settings and UI preference persistence

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Developer, Settings, Tauri bridge, Settings and usage IPC, App data folder, Codex home folder, Browser local storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Changes application preferences in Settings or resizes/sorts UI panels |

**Effects**

| node | what |
| --- | --- |
| App data folder | Persists normalized AppSettings in settings.json |
| Codex home folder | Syncs Codex feature flags and personality into $CODEX_HOME/config.toml |
| Browser local storage | Persists webview UI state such as panel widths, open-in app, and thread pins |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Settings | preference updates | attiva | src/features/settings/components/SettingsView.tsx:118 | onUpdateAppSettings, |
| 2 | Settings | Tauri bridge | updateAppSettings call | chiama | src/features/settings/hooks/useAppSettings.ts:315 | updateAppSettings(normalized) |
| 3 | Tauri bridge | Settings and usage IPC | update_app_settings IPC call | chiama | src-tauri/src/settings/mod.rs:21 | pub(crate) async fn update_app_settings( |
| 4 | Settings and usage IPC | Codex home folder | Codex feature flags and personality in config.toml | scrive | src-tauri/src/shared/settings_core.rs:51 | codex_config::write_collaboration_modes_enabled( |
| 5 | Settings and usage IPC | App data folder | serialized settings.json | scrive | src-tauri/src/storage.rs:173 | pub(crate) fn write_settings( |
| 6 | Settings | Browser local storage | selected open-in app and UI preferences | scrive | src/features/settings/hooks/useSettingsOpenAppDrafts.ts:139 | window.localStorage.setItem(OPEN_APP_STORAGE_KEY |

### Local token usage analytics snapshot

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Developer, Home dashboard, Tauri bridge, Settings and usage IPC, Codex home folder, Codex IPC and session manager, OpenAI Codex CLI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Opens or refreshes the Home dashboard usage view |

**Effects**

| node | what |
| --- | --- |
| Home dashboard | Displays 30-day token/time usage charts, cache hit rate, and live Codex account rate limits |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Home dashboard | usage metric or workspace filter selection | attiva | src/features/home/components/Home.tsx:78 | onUsageMetricChange={onUsageMetricChange} |
| 2 | Home dashboard | Tauri bridge | localUsageSnapshot query | chiama | src/features/home/hooks/useLocalUsage.ts:43 | localUsageSnapshot(30 |
| 3 | Tauri bridge | Settings and usage IPC | local_usage_snapshot IPC call | chiama | src/services/tauri.ts:730 | invoke("local_usage_snapshot" |
| 4 | Codex home folder | Settings and usage IPC | session JSONL token and run logs | legge | src-tauri/src/shared/local_usage_core.rs:95 | scan_file(&path, &mut daily |
| 5 | Tauri bridge | Codex IPC and session manager | account_rate_limits IPC call | chiama | src/services/tauri.ts:764 | invoke<any>("account_rate_limits" |
| 6 | OpenAI Codex CLI | Codex IPC and session manager | account rate-limit snapshot | trasferisce | src-tauri/src/shared/codex_core.rs:617 | pub(crate) async fn account_rate_limits_core( |
| 7 | Settings and usage IPC | Codex home folder | sessions directory scan request | usa | src-tauri/src/shared/local_usage_core.rs:49 | resolve_sessions_roots( |
| 8 | Settings and usage IPC | Tauri bridge | aggregated LocalUsageSnapshot | trasferisce | src-tauri/src/shared/local_usage_core.rs:56 | Ok(snapshot) |
| 9 | Codex IPC and session manager | OpenAI Codex CLI | account/rateLimits/read JSON-RPC request | chiama | src-tauri/src/shared/codex_core.rs:617 | pub(crate) async fn account_rate_limits_core( |
| 10 | Codex IPC and session manager | Tauri bridge | account rate-limit response | trasferisce | src/services/tauri.ts:764 | invoke<any>("account_rate_limits" |
| 11 | Tauri bridge | Home dashboard | usage charts and rate limits data | trasferisce | src/features/home/hooks/useLocalUsage.ts:43 | localUsageSnapshot(30 |

### Shared workspace and settings store across desktop and daemon

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati, tecnico |
| nodes | App data folder, Settings and usage IPC, Daemon TCP RPC server, Daemon CLI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | App data folder | Provides the canonical workspaces.json and settings.json files at process startup |

**Effects**

| node | what |
| --- | --- |
| Settings and usage IPC | Loads desktop workspaces and settings into AppState |
| Daemon TCP RPC server | Loads the same workspaces.json and settings.json into DaemonState |
| Daemon CLI | Reads host and token configuration from settings.json |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | App data folder | Settings and usage IPC | workspaces.json and settings.json | legge | src-tauri/src/state.rs:54 | read_workspaces(&storage_path) |
| 2 | App data folder | Daemon TCP RPC server | workspaces.json and settings.json | legge | src-tauri/src/bin/codex_monitor_daemon.rs:173 | read_workspaces(&storage_path) |
| 3 | App data folder | Daemon CLI | settings.json listen address and remote token | legge | src-tauri/src/bin/codex_monitor_daemonctl.rs:91 | load_settings(&data_dir) |
| 4 | Settings and usage IPC | Daemon TCP RPC server | shared workspaces.json and settings.json schema | stessa informazione | src-tauri/src/bin/codex_monitor_daemon.rs:87 | use storage::{read_settings, read_workspaces} |

### GitHub issues and pull requests inspection

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Developer, Git and GitHub panel, Tauri bridge, Git and GitHub IPC, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Switches the right panel to GitHub Issues or Pull Requests or checks out a PR |

**Effects**

| node | what |
| --- | --- |
| Git and GitHub panel | Renders open issues, pull requests, PR diffs, and comments from GitHub |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Git and GitHub panel | GitHub issues/PRs tab selection | attiva | src/features/git/hooks/useGitHubPullRequests.ts:37 | getGitHubPullRequests(workspaceId) |
| 2 | Git and GitHub panel | Tauri bridge | getGitHubIssues and getGitHubPullRequests calls | chiama | src/features/git/hooks/useGitHubIssues.ts:37 | getGitHubIssues(workspaceId) |
| 3 | Tauri bridge | Git and GitHub IPC | get_github_issues / get_github_pull_requests IPC | chiama | src/services/tauri.ts:689 | invoke("get_github_pull_requests" |
| 4 | Git and GitHub IPC | GitHub | gh issue/pr list, diff, view, and checkout commands | chiama | src-tauri/src/shared/git_ui_core/github.rs:178 | tokio_command("gh") |
| 5 | GitHub | Git and GitHub IPC | JSON issues, pull requests, diffs, and comments | trasferisce | src-tauri/src/shared/git_ui_core/github.rs:262 | serde_json::from_slice(&output.stdout) |
| 6 | Git and GitHub IPC | Tauri bridge | parsed GitHub issues and PR payloads | trasferisce | src/services/tauri.ts:689 | invoke("get_github_pull_requests" |
| 7 | Tauri bridge | Git and GitHub panel | rendered GitHub issue and PR lists | trasferisce | src/features/git/hooks/useGitHubPullRequests.ts:37 | getGitHubPullRequests(workspaceId) |

### Whisper dictation model download

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Developer, Settings, Tauri bridge, Voice dictation service, Hugging Face, App data folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Clicks Download model in Settings > Dictation |

**Effects**

| node | what |
| --- | --- |
| App data folder | Saves the SHA-256 verified Whisper GGML binary under dictation/ |
| Settings | Shows live download progress and ready state |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Settings | selected Whisper model id | attiva | src/features/dictation/hooks/useDictationModel.ts:57 | downloadDictationModel(modelId) |
| 2 | Settings | Tauri bridge | downloadDictationModel call | chiama | src/services/tauri.ts:968 | export async function downloadDictationModel( |
| 3 | Tauri bridge | Voice dictation service | dictation_download_model IPC call | chiama | src-tauri/src/dictation/real.rs:380 | pub(crate) async fn dictation_download_model( |
| 4 | Voice dictation service | Hugging Face | HTTPS GET for ggml-*.bin model file | chiama | src-tauri/src/dictation/real.rs:504 | client.get(url).send().await |
| 5 | Voice dictation service | App data folder | verified GGML model file on disk | scrive | src-tauri/src/dictation/real.rs:591 | file.write_all(&chunk).await |
| 6 | Voice dictation service | Tauri bridge | dictation-download progress event | trasferisce | src-tauri/src/dictation/real.rs:282 | app.emit("dictation-download" |
| 7 | Tauri bridge | Settings | updated model download status | trasferisce | src/services/events.ts:90 | createEventHub<DictationModelStatus>("dictation-download") |
| 8 | Hugging Face | Voice dictation service | streamed GGML binary chunks | trasferisce | src-tauri/src/dictation/real.rs:573 | response.chunk().await |

### Remote Codex orchestration over Tailscale daemon

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, hardware, tecnico |
| nodes | Developer, Agent conversation, Tauri bridge, Codex IPC and session manager, Remote backend client, Tailscale, Daemon TCP RPC server, OpenAI Codex CLI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Sends a prompt from iOS or a remote desktop client in remote backend mode |

**Effects**

| node | what |
| --- | --- |
| Agent conversation | Receives live Codex agent output streamed back from the remote desktop daemon |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Agent conversation | prompt submitted on iOS or remote client | attiva | src/features/threads/hooks/useThreadMessaging.ts:251 | sendUserMessageService( |
| 2 | Agent conversation | Tauri bridge | send_user_message invocation | chiama | src/services/tauri.ts:481 | invoke("send_user_message" |
| 3 | Tauri bridge | Codex IPC and session manager | send_user_message IPC command | chiama | src-tauri/src/codex/mod.rs:339 | pub(crate) async fn send_user_message( |
| 4 | Codex IPC and session manager | Remote backend client | remote JSON-RPC dispatch when backend_mode is Remote | chiama | src-tauri/src/remote_backend/mod.rs:115 | pub(crate) async fn call_remote( |
| 5 | Remote backend client | Tailscale | JSON-RPC send_user_message line over TCP | trasferisce | src-tauri/src/remote_backend/tcp_transport.rs:15 | TcpStream::connect(host.clone()) |
| 6 | Tailscale | Daemon TCP RPC server | tunneled JSON-RPC request | trasferisce | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:159 | "send_user_message" => |
| 7 | Daemon TCP RPC server | OpenAI Codex CLI | turn/start JSON-RPC request to desktop codex app-server | chiama | src-tauri/src/bin/codex_monitor_daemon.rs:819 | codex_core::send_user_message_core( |
| 8 | Daemon TCP RPC server | Remote backend client | broadcast app-server-event notifications over TCP | trasferisce | src-tauri/src/bin/codex_monitor_daemon/rpc.rs:158 | pub(super) async fn forward_events( |
| 9 | Remote backend client | Tauri bridge | re-emitted app-server-event to webview | trasferisce | src-tauri/src/remote_backend/transport.rs:136 | app.emit("app-server-event" |
| 10 | Tauri bridge | Agent conversation | live streaming reply on mobile/remote client | trasferisce | src/features/app/hooks/useRemoteThreadLiveConnection.ts:335 | subscribeAppServerEvents( |
| 11 | OpenAI Codex CLI | Daemon TCP RPC server | streaming JSON-RPC events via DaemonEventSink | trasferisce | src-tauri/src/bin/codex_monitor_daemon.rs:132 | fn emit_app_server_event(&self, event: AppServerEvent) |

### Frontend error and app-open telemetry

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo, tecnico |
| nodes | Web UI, Sentry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Web UI | Initializes Sentry SDK when the webview boots |

**Effects**

| node | what |
| --- | --- |
| Sentry | Records usage metrics (app_open, prompt_sent, thread/workspace/agent counts) and unhandled or captured frontend exceptions |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web UI | Sentry | SDK init, usage metrics, and runtime/captured errors | trasferisce | src/main.tsx:11 | Sentry.init({ |

### Codex CLI upgrade from settings

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Developer, Settings, Tauri bridge, Codex IPC and session manager, npm and Homebrew |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Clicks Update Codex in Settings > Codex |

**Effects**

| node | what |
| --- | --- |
| npm and Homebrew | Upgrades the locally installed Codex CLI via Homebrew or npm global install |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Settings | Codex update trigger | attiva | src/features/settings/hooks/useSettingsViewOrchestration.ts:200 | onRunCodexUpdate, |
| 2 | Settings | Tauri bridge | runCodexUpdate call | chiama | src/features/app/hooks/useAppSettingsController.ts:38 | runCodexUpdate(codexBin, codexArgs) |
| 3 | Tauri bridge | Codex IPC and session manager | codex_update IPC command | chiama | src/services/tauri.ts:914 | export async function runCodexUpdate( |
| 4 | Codex IPC and session manager | npm and Homebrew | brew upgrade or npm install -g @openai/codex@latest | chiama | src-tauri/src/shared/codex_update_core.rs:191 | run_npm_install_latest("@openai/codex") |

### Agent completion and approval desktop notifications

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo, funzionale |
| nodes | OpenAI Codex CLI, Codex IPC and session manager, Tauri bridge, Notifications and audio, Native desktop shell, Mac |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | OpenAI Codex CLI | Emits turn completion, error, or approval-required event |

**Effects**

| node | what |
| --- | --- |
| Mac | Displays a native OS notification (or macOS osascript fallback) and plays an audio chime |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | OpenAI Codex CLI | Codex IPC and session manager | turn completion or approval-needed JSON-RPC event | trasferisce | src-tauri/src/backend/app_server.rs:984 | emit_app_server_event |
| 2 | Codex IPC and session manager | Tauri bridge | app-server-event notification | trasferisce | src-tauri/src/event_sink.rs:18 | self.app.emit("app-server-event" |
| 3 | Tauri bridge | Notifications and audio | agent completion/approval trigger | attiva | src/features/notifications/hooks/useAgentSystemNotifications.ts:58 | sendNotification(title, body |
| 4 | Notifications and audio | Native desktop shell | Tauri notification plugin or send_notification_fallback IPC | chiama | src/services/tauri.ts:1141 | invoke("send_notification_fallback" |
| 5 | Native desktop shell | Mac | OS notification banner via notification plugin or osascript | trasferisce | src-tauri/src/notifications.rs:38 | Command::new("/usr/bin/osascript") |

### macOS menu bar, tray sync, and About window

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale, tecnico |
| nodes | Tauri bridge, Native desktop shell, Developer, Mac, Agent conversation, About window |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Tauri bridge | Pushes recent threads and session usage labels to the macOS tray |
| evento del sistema operativo | Developer | Clicks a macOS tray thread entry or native menu item |

**Effects**

| node | what |
| --- | --- |
| Mac | Updates the macOS status-bar tray menu |
| Agent conversation | Focuses the main window and opens the chosen thread or menu action |
| About window | Opens the native About Codex Monitor window |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Tauri bridge | Native desktop shell | set_tray_recent_threads and set_tray_session_usage IPC | chiama | src/features/app/hooks/useTrayRecentThreads.ts:105 | setTrayRecentThreads(syncEntries) |
| 2 | Native desktop shell | Mac | rebuilt macOS tray menu items | scrive | src-tauri/src/tray.rs:67 | pub(crate) fn set_tray_recent_threads |
| 3 | Developer | Mac | click on tray thread or application menu item | attiva | src-tauri/src/menu.rs:327 | pub(crate) fn handle_menu_event |
| 4 | Mac | Native desktop shell | native menu or tray click callback | attiva | src-tauri/src/lib.rs:98 | .on_menu_event(menu::handle_menu_event) |
| 5 | Native desktop shell | Tauri bridge | tray-open-thread or menu-* event | trasferisce | src-tauri/src/tray.rs:487 | window.emit(TRAY_OPEN_THREAD_EVENT |
| 6 | Tauri bridge | Agent conversation | selected workspace and thread focus | attiva | src/services/events.ts:95 | createEventHub<TrayOpenThreadPayload>("tray-open-thread") |
| 7 | Native desktop shell | About window | WebviewWindowBuilder creation for 'about' | attiva | src-tauri/src/menu.rs:338 | WebviewWindowBuilder::new(app, "about" |

### Desktop app self-update and release notes

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, funzionale |
| nodes | Update manager, GitHub, Browser local storage, Native desktop shell |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Update manager | Checks for updates on desktop startup or via Check for Updates menu event |

**Effects**

| node | what |
| --- | --- |
| Native desktop shell | Downloads, installs, and relaunches the updated desktop app |
| Update manager | Shows post-update GitHub release notes after relaunch |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Update manager | GitHub | Tauri updater check against latest.json and signed artifact download | chiama | src/features/update/hooks/useUpdater.ts:102 | await check() |
| 2 | Update manager | Browser local storage | pending post-update version string | scrive | src/features/update/utils/postUpdateRelease.ts:47 | STORAGE_KEY_PENDING_POST_UPDATE_VERSION |
| 3 | Update manager | Native desktop shell | process plugin relaunch after install | attiva | src/features/update/hooks/useUpdater.ts:194 | await relaunch() |
| 4 | Browser local storage | Update manager | pending post-update version on next launch | legge | src/features/update/utils/postUpdateRelease.ts:61 | window.localStorage.getItem(STORAGE_KEY_PENDING_POST_UPDATE_VERSION) |
| 5 | Update manager | GitHub | HTTPS GET /repos/Dimillian/CodexMonitor/releases/tags/<v> | chiama | src/features/update/utils/postUpdateRelease.ts:100 | await fetch(url |
| 6 | GitHub | Update manager | updater manifest, signed installer, and release notes JSON | trasferisce | src/features/update/utils/postUpdateRelease.ts:111 | await response.json() |

### Desktop managed daemon and headless CLI lifecycle

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, funzionale |
| nodes | Developer, Settings, Tauri bridge, Remote backend client, Tailscale, Daemon TCP RPC server, Daemon CLI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Detects Tailscale and starts or stops the mobile access daemon in Settings > Server |
| comando | Developer | Runs codex_monitor_daemonctl start\|stop\|status from a terminal |

**Effects**

| node | what |
| --- | --- |
| Daemon TCP RPC server | Starts, reports status, or shuts down cleanly on TCP port 4732 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Settings | Detect Tailscale or Start/Stop daemon click | attiva | src/features/settings/hooks/useSettingsServerSection.ts:614 | runTcpDaemonAction("start", tailscaleDaemonStart) |
| 2 | Settings | Tauri bridge | tailscaleStatus and tailscaleDaemonStart/Stop calls | chiama | src/features/settings/hooks/useSettingsServerSection.ts:546 | fetchTailscaleStatus() |
| 3 | Tauri bridge | Remote backend client | tailscale_status and tailscale_daemon_start/stop IPC | chiama | src/services/tauri.ts:885 | invoke<TcpDaemonStatus>("tailscale_daemon_start") |
| 4 | Remote backend client | Tailscale | local tailscale status --json CLI check | chiama | src-tauri/src/tailscale/mod.rs:419 | pub(crate) async fn tailscale_status() |
| 5 | Remote backend client | Daemon TCP RPC server | spawns codex_monitor_daemon child or sends daemon_shutdown RPC | attiva | src-tauri/src/tailscale/daemon_commands.rs:215 | tokio_command(&daemon_binary) |
| 6 | Developer | Daemon CLI | codex_monitor_daemonctl start\|stop\|status command | attiva | src-tauri/src/bin/codex_monitor_daemonctl.rs:134 | daemon_start( |
| 7 | Daemon CLI | Daemon TCP RPC server | spawns daemon binary or probes/shuts down over TCP RPC | chiama | src-tauri/src/bin/codex_monitor_daemonctl.rs:1098 | Command::new(daemon_binary) |
| 8 | Tailscale | Remote backend client | tailnet DNS name and status JSON | trasferisce | src-tauri/src/tailscale/mod.rs:419 | pub(crate) async fn tailscale_status() |

### App-server debug event inspection

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | OpenAI Codex CLI, Codex IPC and session manager, Tauri bridge, Debug log panel |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | OpenAI Codex CLI | Emits raw JSON-RPC events or parse errors |

**Effects**

| node | what |
| --- | --- |
| Debug log panel | Logs timestamped entries for inspection and clipboard export |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | OpenAI Codex CLI | Codex IPC and session manager | raw app-server stdout events and parse errors | trasferisce | src-tauri/src/backend/app_server.rs:815 | emit_app_server_event |
| 2 | Codex IPC and session manager | Tauri bridge | app-server-event payload | trasferisce | src-tauri/src/event_sink.rs:18 | self.app.emit("app-server-event" |
| 3 | Tauri bridge | Debug log panel | structured DebugEntry records | scrive | src/features/debug/hooks/useDebugLog.ts:48 | addDebugEntry = useCallback |

### Public website and dynamic changelog

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | Visitor, Landing page, Changelog page, Google Fonts, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Visitor | Opens www.codexmonitor.app or changelog.html in a browser |

**Effects**

| node | what |
| --- | --- |
| Landing page | Displays product overview and download links |
| Changelog page | Renders published GitHub release cards |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Landing page | HTTP request for index.html | attiva | docs/index.html:64 | <h1>Monitor your Codex situation.</h1> |
| 2 | Landing page | Google Fonts | CSS font stylesheet request | usa | docs/index.html:29 | https://fonts.googleapis.com/css2 |
| 3 | Visitor | Changelog page | navigation to changelog.html | attiva | docs/index.html:49 | href="changelog.html" |
| 4 | Changelog page | GitHub | fetch of published releases JSON | chiama | docs/changelog.html:255 | fetch(apiUrl) |
| 5 | Google Fonts | Landing page | DM Sans and Space Grotesk CSS | trasferisce | docs/index.html:30 | rel="stylesheet" |
| 6 | GitHub | Changelog page | published releases JSON array | trasferisce | docs/changelog.html:262 | .then((releases) => { |

### Continuous integration checks and builds

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, CI pipeline, Web UI, Tauri shell |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Maintainer | Pushes or opens a pull request targeting main |

**Effects**

| node | what |
| --- | --- |
| Web UI | Verified by ESLint, tsc typecheck, and Vitest test suite |
| Tauri shell | Verified by macOS/Linux/Windows cargo test and Tauri debug build |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | CI pipeline | push or pull_request event on main | attiva | .github/workflows/ci.yml:4 | push: |
| 2 | CI pipeline | Web UI | npm ci, lint, typecheck, and vitest test runs | usa | .github/workflows/ci.yml:45 | run: npm run test |
| 3 | CI pipeline | Tauri shell | cargo test and tauri build --debug --no-bundle | usa | .github/workflows/ci.yml:97 | run: cargo test |

### Cross-platform desktop release and notarization

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Desktop release pipeline, Tauri shell, Remote daemon, Daemon CLI, App Store Connect, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Maintainer | Manually dispatches the Release workflow on GitHub Actions |

**Effects**

| node | what |
| --- | --- |
| App Store Connect | Notarizes the signed macOS app bundle |
| GitHub | Publishes signed macOS/Linux/Windows installers, updater signatures, and latest.json |
| Tauri shell | Built into signed macOS .app, Linux AppImage/RPM, and Windows NSIS/MSI bundles |
| Remote daemon | Compiled into release codex_monitor_daemon binary |
| Daemon CLI | Compiled into release codex_monitor_daemonctl binary |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Desktop release pipeline | workflow_dispatch trigger | attiva | .github/workflows/release.yml:4 | workflow_dispatch: |
| 2 | Desktop release pipeline | Tauri shell | signed Tauri bundles for macOS, Linux, and Windows | usa | .github/workflows/release.yml:91 | npm run tauri -- build --bundles app |
| 3 | Desktop release pipeline | Remote daemon | release build of codex_monitor_daemon binary | usa | .github/workflows/release.yml:97 | cargo build --release --bin codex_monitor_daemon |
| 4 | Desktop release pipeline | Daemon CLI | release build of codex_monitor_daemonctl binary | usa | .github/workflows/release.yml:97 | --bin codex_monitor_daemonctl |
| 5 | Desktop release pipeline | App Store Connect | macOS zip archive notarization via xcrun notarytool | chiama | .github/workflows/release.yml:112 | xcrun notarytool submit CodexMonitor.zip |
| 6 | Desktop release pipeline | GitHub | GitHub release with platform bundles and latest.json | scrive | .github/workflows/release.yml:587 | gh release create |

### iOS archive and TestFlight release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, iOS build and TestFlight scripts, Tauri shell, App Store Connect |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Maintainer | Runs scripts/release_testflight_ios.sh on macOS |

**Effects**

| node | what |
| --- | --- |
| App Store Connect | Uploads the signed iOS IPA, assigns export compliance and TestFlight group, and submits for external beta review |
| Tauri shell | Archived and exported into a signed iOS .ipa bundle |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | iOS build and TestFlight scripts | CLI options and .testflight.local.env metadata | attiva | scripts/release_testflight_ios.sh:12 | . "$ENV_FILE" |
| 2 | iOS build and TestFlight scripts | Tauri shell | tauri ios build archive and IPA export | usa | scripts/release_testflight_ios.sh:265 | run tauri -- ios build --target |
| 3 | iOS build and TestFlight scripts | App Store Connect | IPA upload, compliance declaration, and TestFlight review submission via asc | chiama | scripts/release_testflight_ios.sh:275 | asc builds upload |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | yes |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| npm-package | . | package.json |
| cargo-crate | src-tauri | src-tauri/Cargo.toml |
| xcode-target | src-tauri/gen/apple | src-tauri/gen/apple/codex-monitor.xcodeproj/project.pbxproj |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | build | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| codex-monitor | module | app | webview | yes | . | npm | package.json | package-lock.json | typescript, tsx, javascript, css, html, shell, nix | `[{"tool": "node", "version": "20", "declared_in": ".github/workflows/ci.yml:16"}, {"tool": "node", "version": "20", "declared_in": ".github/workflows/release.yml:30"}, {"tool": "node", "version": "lts/*", "declared_in": ".github/workflows/release.yml:195"}, {"tool": "node", "version": "nodejs_20", "declared_in": "flake.nix:30"}]` | react, react-dom, typescript, vite, vitest, testing-library, jsdom, tauri, tauri-cli, tauri-plugin-dialog, tauri-plugin-notification, tauri-plugin-opener, tauri-plugin-process, tauri-plugin-updater, tauri-plugin-liquid-glass, sentry, xterm, tanstack-virtual, pierre-diffs, prismjs, react-markdown, remark-gfm, lucide-react, vscode-material-icons, eslint, typescript-eslint, npm, nix | `{"command": "npm run dev", "declared_in": "package.json:10", "port": 1420}` | `{"command": "npm run build", "declared_in": "package.json:12"}` | `{"command": "npm run test", "declared_in": "package.json:24", "runner": "vitest", "source": "project"}` | React and Vite front end of the Codex Monitor Tauri app that manages Codex agents across workspaces. |
| codex-monitor | module | app | webview | yes | src-tauri | cargo | src-tauri/Cargo.toml | src-tauri/Cargo.lock | rust | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:62"}, {"tool": "rust", "version": "stable", "declared_in": ".github/workflows/release.yml:34"}]` | rust, cargo, tauri, tauri-build, tauri-plugin-dialog, tauri-plugin-notification, tauri-plugin-opener, tauri-plugin-process, tauri-plugin-updater, tauri-plugin-window-state, tauri-plugin-liquid-glass, tokio, serde, serde_json, reqwest, rustls, git2, libgit2, openssl, portable-pty, whisper-rs, cpal, sha2, chrono, uuid, toml_edit, ignore, shell-words, base64, objc2, block2, futures-util, libc, fix-path-env, tokio-tungstenite | `{"command": "npm run tauri:dev", "declared_in": "package.json:30", "port": 1420}` | `{"command": "npm run tauri:build", "declared_in": "package.json:32"}` | `{"command": "cargo test", "declared_in": ".github/workflows/ci.yml:97", "runner": "cargo test", "source": "ci"}` | Rust Tauri host of Codex Monitor, with the remote daemon and its control binary. |
| codex-monitor_iOS | module | app | ios | yes | src-tauri/gen/apple | xcode | src-tauri/gen/apple/codex-monitor.xcodeproj/project.pbxproj |  | objective-c++, c++, ruby, xml | `[{"tool": "ios", "version": "14.0", "declared_in": "src-tauri/gen/apple/project.yml:5"}, {"tool": "macos", "version": "11.0", "declared_in": "src-tauri/gen/apple/Podfile:9"}]` | ios, xcode, xcodegen, cocoapods, tauri, uikit, webkit, metal, coregraphics |  | `{"command": "./scripts/build_run_ios.sh", "declared_in": "scripts/build_run_ios.sh:160"}` |  | Xcode project generated by Tauri that packages Codex Monitor as an iOS app. |

## 7. Edges between modules

| kind | from | to | declared_in | from_root | to_root | note | via |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ipc | codex-monitor@. | codex-monitor@src-tauri | src-tauri/tauri.conf.json:10, src/services/tauri.ts:1, src/services/events.ts:1 | . | src-tauri | Vite builds dist/ which Tauri embeds via frontendDist ../dist; runtime webview invokes 125 Rust commands and subscribes to 25 distinct Tauri events (29 event hubs) | tauri frontend bundle and IPC |
| ipc | codex-monitor_iOS | codex-monitor@src-tauri | src-tauri/gen/apple/project.yml:76, src-tauri/gen/apple/project.yml:87, src-tauri/gen/apple/Sources/codex-monitor/main.mm:4 | src-tauri/gen/apple | src-tauri | Xcode pre-build script runs npm run -- tauri ios xcode-script to compile codex_monitor_lib into libapp.a and calls ffi::start_app() | native static library FFI |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
| OpenAI Codex CLI | servizio o API | src-tauri/src/backend/app_server.rs:763, src-tauri/src/shared/account.rs:76, src-tauri/src/shared/codex_core.rs:681 | openai | src-tauri/src/backend/app_server.rs::spawn_workspace_session, src-tauri/src/shared/codex_core.rs::codex_login_core, src-tauri/src/shared/account.rs::read_auth_account |  |
| GitHub | servizio o API | src-tauri/tauri.conf.json:68, src/features/update/utils/postUpdateRelease.ts:4, src-tauri/src/shared/git_ui_core/github.rs:178, docs/changelog.html:102 | github | src/features/update/utils/postUpdateRelease.ts::fetchReleaseNotesForVersion, src/features/update/hooks/useUpdater.ts::useUpdater, src-tauri/src/shared/git_ui_core/github.rs::get_github_issues_inner, src-tauri/src/shared/git_ui_core/github.rs::checkout_github_pull_request_inner, docs/changelog.html |  |
| Hugging Face | servizio o API | src-tauri/src/dictation/real.rs:125, src-tauri/src/dictation/real.rs:485 | huggingface | src-tauri/src/dictation/real.rs::dictation_download_model |  |
| Sentry | servizio o API | package.json:40, src/main.tsx:3, src/main.tsx:11 | sentry | src/main.tsx, src/features/app/components/OpenAppMenu.tsx, src/features/app/hooks/useWorkspaceActions.ts, src/features/messages/hooks/useFileLinkOpener.ts, src/features/threads/hooks/useThreadMessaging.ts, src/features/threads/hooks/useThreads.ts, src/features/workspaces/hooks/useWorkspaceCrud.ts, src/features/workspaces/hooks/useWorkspaceSelection.ts, src/features/workspaces/hooks/useWorktreeOps.ts |  |
| Tailscale | gateway | src-tauri/src/tailscale/mod.rs:99, src-tauri/src/remote_backend/tcp_transport.rs:15 | tailscale | src-tauri/src/tailscale/mod.rs::tailscale_status, src-tauri/src/remote_backend/tcp_transport.rs::TcpTransport |  |
| GitHub Actions | servizio o API | .github/workflows/ci.yml:1, .github/workflows/release.yml:1 | github.actions | .github/workflows/ci.yml, .github/workflows/release.yml |  |
| GitHub Pages | servizio o API | docs/CNAME:1, docs/index.html:17 | github.pages | docs/index.html, docs/changelog.html |  |
| App Store Connect | servizio o API | scripts/release_testflight_ios.sh:248, .github/workflows/release.yml:112 | app-store | scripts/release_testflight_ios.sh, .github/workflows/release.yml |  |
| Google Fonts | servizio o API | docs/index.html:26, docs/changelog.html:26 |  | docs/index.html, docs/changelog.html | https://fonts.googleapis.com |
| npm and Homebrew | servizio o API | src-tauri/src/shared/codex_update_core.rs:68, src-tauri/src/shared/codex_update_core.rs:128 | npm | src-tauri/src/shared/codex_update_core.rs::codex_update_core |  |
| External editors and apps | applicazione | src-tauri/src/shared/workspaces_core/io.rs:252, src/features/app/components/OpenAppMenu.tsx:142 |  | src-tauri/src/shared/workspaces_core/io.rs::open_workspace_in_core |  |

## 9. Entry points

### route

None.

### ipc

| name | kind | module | module_root | handler | at | registered_at | mobile_stub |
| --- | --- | --- | --- | --- | --- | --- | --- |
| get_app_settings | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/settings/mod.rs::get_app_settings | src-tauri/src/settings/mod.rs:11 | src-tauri/src/lib.rs:183 |  |
| update_app_settings | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/settings/mod.rs::update_app_settings | src-tauri/src/settings/mod.rs:21 | src-tauri/src/lib.rs:184 |  |
| get_codex_config_path | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/settings/mod.rs::get_codex_config_path | src-tauri/src/settings/mod.rs:38 | src-tauri/src/lib.rs:185 |  |
| file_read | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/files/mod.rs::file_read | src-tauri/src/files/mod.rs:65 | src-tauri/src/lib.rs:186 |  |
| file_write | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/files/mod.rs::file_write | src-tauri/src/files/mod.rs:76 | src-tauri/src/lib.rs:187 |  |
| read_image_as_data_url | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/files/mod.rs::read_image_as_data_url | src-tauri/src/files/mod.rs:88 | src-tauri/src/lib.rs:188 |  |
| write_text_file | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/files/mod.rs::write_text_file | src-tauri/src/files/mod.rs:114 | src-tauri/src/lib.rs:189 |  |
| get_config_model | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::get_config_model | src-tauri/src/codex/mod.rs:871 | src-tauri/src/lib.rs:190 |  |
| menu_set_accelerators | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/menu.rs::menu_set_accelerators | src-tauri/src/menu.rs:50 | src-tauri/src/lib.rs:191 | src-tauri/src/menu_mobile.rs:24 |
| set_tray_recent_threads | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/tray.rs::set_tray_recent_threads | src-tauri/src/tray.rs:67 | src-tauri/src/lib.rs:192 |  |
| set_tray_session_usage | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/tray.rs::set_tray_session_usage | src-tauri/src/tray.rs:91 | src-tauri/src/lib.rs:193 |  |
| codex_doctor | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::codex_doctor | src-tauri/src/codex/mod.rs:55 | src-tauri/src/lib.rs:194 |  |
| codex_update | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::codex_update | src-tauri/src/codex/mod.rs:65 | src-tauri/src/lib.rs:195 |  |
| list_workspaces | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/workspaces/commands.rs::list_workspaces | src-tauri/src/workspaces/commands.rs:74 | src-tauri/src/lib.rs:196 |  |
| is_workspace_path_dir | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/workspaces/commands.rs::is_workspace_path_dir | src-tauri/src/workspaces/commands.rs:126 | src-tauri/src/lib.rs:197 |  |
| add_workspace | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/workspaces/commands.rs::add_workspace | src-tauri/src/workspaces/commands.rs:146 | src-tauri/src/lib.rs:198 |  |
| add_workspace_from_git_url | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/workspaces/commands.rs::add_workspace_from_git_url | src-tauri/src/workspaces/commands.rs:178 | src-tauri/src/lib.rs:199 |  |
| add_clone | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/workspaces/commands.rs::add_clone | src-tauri/src/workspaces/commands.rs:218 | src-tauri/src/lib.rs:200 |  |
| add_worktree | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/workspaces/commands.rs::add_worktree | src-tauri/src/workspaces/commands.rs:241 | src-tauri/src/lib.rs:201 |  |
| worktree_setup_status | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/workspaces/commands.rs::worktree_setup_status | src-tauri/src/workspaces/commands.rs:303 | src-tauri/src/lib.rs:202 |  |
| worktree_setup_mark_ran | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/workspaces/commands.rs::worktree_setup_mark_ran | src-tauri/src/workspaces/commands.rs:328 | src-tauri/src/lib.rs:203 |  |
| remove_workspace | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/workspaces/commands.rs::remove_workspace | src-tauri/src/workspaces/commands.rs:353 | src-tauri/src/lib.rs:204 |  |
| remove_worktree | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/workspaces/commands.rs::remove_worktree | src-tauri/src/workspaces/commands.rs:392 | src-tauri/src/lib.rs:205 |  |
| rename_worktree | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/workspaces/commands.rs::rename_worktree | src-tauri/src/workspaces/commands.rs:429 | src-tauri/src/lib.rs:206 |  |
| rename_worktree_upstream | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/workspaces/commands.rs::rename_worktree_upstream | src-tauri/src/workspaces/commands.rs:485 | src-tauri/src/lib.rs:207 |  |
| apply_worktree_changes | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/workspaces/commands.rs::apply_worktree_changes | src-tauri/src/workspaces/commands.rs:545 | src-tauri/src/lib.rs:208 |  |
| update_workspace_settings | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/workspaces/commands.rs::update_workspace_settings | src-tauri/src/workspaces/commands.rs:553 | src-tauri/src/lib.rs:209 |  |
| set_workspace_runtime_codex_args | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/workspaces/commands.rs::set_workspace_runtime_codex_args | src-tauri/src/workspaces/commands.rs:93 | src-tauri/src/lib.rs:210 |  |
| start_thread | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::start_thread | src-tauri/src/codex/mod.rs:75 | src-tauri/src/lib.rs:211 |  |
| send_user_message | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::send_user_message | src-tauri/src/codex/mod.rs:339 | src-tauri/src/lib.rs:212 |  |
| turn_steer | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::turn_steer | src-tauri/src/codex/mod.rs:402 | src-tauri/src/lib.rs:213 |  |
| turn_interrupt | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::turn_interrupt | src-tauri/src/codex/mod.rs:467 | src-tauri/src/lib.rs:214 |  |
| start_review | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::start_review | src-tauri/src/codex/mod.rs:488 | src-tauri/src/lib.rs:215 |  |
| respond_to_server_request | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::respond_to_server_request | src-tauri/src/codex/mod.rs:839 | src-tauri/src/lib.rs:216 |  |
| remember_approval_rule | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::remember_approval_rule | src-tauri/src/codex/mod.rs:862 | src-tauri/src/lib.rs:217 |  |
| generate_commit_message | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::generate_commit_message | src-tauri/src/codex/mod.rs:891 | src-tauri/src/lib.rs:218 |  |
| generate_run_metadata | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::generate_run_metadata | src-tauri/src/codex/mod.rs:944 | src-tauri/src/lib.rs:219 |  |
| generate_agent_description | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::generate_agent_description | src-tauri/src/codex/mod.rs:985 | src-tauri/src/lib.rs:220 |  |
| resume_thread | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::resume_thread | src-tauri/src/codex/mod.rs:94 | src-tauri/src/lib.rs:221 |  |
| read_thread | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::read_thread | src-tauri/src/codex/mod.rs:114 | src-tauri/src/lib.rs:222 |  |
| thread_live_subscribe | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::thread_live_subscribe | src-tauri/src/codex/mod.rs:134 | src-tauri/src/lib.rs:223 |  |
| thread_live_unsubscribe | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::thread_live_unsubscribe | src-tauri/src/codex/mod.rs:174 | src-tauri/src/lib.rs:224 |  |
| fork_thread | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::fork_thread | src-tauri/src/codex/mod.rs:210 | src-tauri/src/lib.rs:225 |  |
| list_threads | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::list_threads | src-tauri/src/codex/mod.rs:230 | src-tauri/src/lib.rs:226 |  |
| list_mcp_server_status | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::list_mcp_server_status | src-tauri/src/codex/mod.rs:257 | src-tauri/src/lib.rs:227 |  |
| archive_thread | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::archive_thread | src-tauri/src/codex/mod.rs:278 | src-tauri/src/lib.rs:228 |  |
| compact_thread | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::compact_thread | src-tauri/src/codex/mod.rs:298 | src-tauri/src/lib.rs:229 |  |
| set_thread_name | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::set_thread_name | src-tauri/src/codex/mod.rs:318 | src-tauri/src/lib.rs:230 |  |
| collaboration_mode_list | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::collaboration_mode_list | src-tauri/src/codex/mod.rs:448 | src-tauri/src/lib.rs:231 |  |
| connect_workspace | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/workspaces/commands.rs::connect_workspace | src-tauri/src/workspaces/commands.rs:589 | src-tauri/src/lib.rs:232 |  |
| get_git_status | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/git/mod.rs::get_git_status | src-tauri/src/git/mod.rs:82 | src-tauri/src/lib.rs:233 |  |
| init_git_repo | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/git/mod.rs::init_git_repo | src-tauri/src/git/mod.rs:100 | src-tauri/src/lib.rs:234 |  |
| create_github_repo | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/git/mod.rs::create_github_repo | src-tauri/src/git/mod.rs:128 | src-tauri/src/lib.rs:235 |  |
| list_git_roots | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/git/mod.rs::list_git_roots | src-tauri/src/git/mod.rs:341 | src-tauri/src/lib.rs:236 |  |
| get_git_diffs | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/git/mod.rs::get_git_diffs | src-tauri/src/git/mod.rs:375 | src-tauri/src/lib.rs:237 |  |
| get_git_log | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/git/mod.rs::get_git_log | src-tauri/src/git/mod.rs:394 | src-tauri/src/lib.rs:238 |  |
| get_git_commit_diff | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/git/mod.rs::get_git_commit_diff | src-tauri/src/git/mod.rs:415 | src-tauri/src/lib.rs:239 |  |
| get_git_remote | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/git/mod.rs::get_git_remote | src-tauri/src/git/mod.rs:437 | src-tauri/src/lib.rs:240 |  |
| stage_git_file | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/git/mod.rs::stage_git_file | src-tauri/src/git/mod.rs:153 | src-tauri/src/lib.rs:241 |  |
| stage_git_all | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/git/mod.rs::stage_git_all | src-tauri/src/git/mod.rs:173 | src-tauri/src/lib.rs:242 |  |
| unstage_git_file | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/git/mod.rs::unstage_git_file | src-tauri/src/git/mod.rs:191 | src-tauri/src/lib.rs:243 |  |
| revert_git_file | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/git/mod.rs::revert_git_file | src-tauri/src/git/mod.rs:211 | src-tauri/src/lib.rs:244 |  |
| revert_git_all | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/git/mod.rs::revert_git_all | src-tauri/src/git/mod.rs:231 | src-tauri/src/lib.rs:245 |  |
| commit_git | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/git/mod.rs::commit_git | src-tauri/src/git/mod.rs:249 | src-tauri/src/lib.rs:246 |  |
| push_git | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/git/mod.rs::push_git | src-tauri/src/git/mod.rs:269 | src-tauri/src/lib.rs:247 |  |
| pull_git | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/git/mod.rs::pull_git | src-tauri/src/git/mod.rs:287 | src-tauri/src/lib.rs:248 |  |
| fetch_git | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/git/mod.rs::fetch_git | src-tauri/src/git/mod.rs:305 | src-tauri/src/lib.rs:249 |  |
| sync_git | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/git/mod.rs::sync_git | src-tauri/src/git/mod.rs:323 | src-tauri/src/lib.rs:250 |  |
| get_github_issues | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/git/mod.rs::get_github_issues | src-tauri/src/git/mod.rs:456 | src-tauri/src/lib.rs:251 |  |
| get_github_pull_requests | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/git/mod.rs::get_github_pull_requests | src-tauri/src/git/mod.rs:475 | src-tauri/src/lib.rs:252 |  |
| get_github_pull_request_diff | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/git/mod.rs::get_github_pull_request_diff | src-tauri/src/git/mod.rs:494 | src-tauri/src/lib.rs:253 |  |
| get_github_pull_request_comments | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/git/mod.rs::get_github_pull_request_comments | src-tauri/src/git/mod.rs:515 | src-tauri/src/lib.rs:254 |  |
| checkout_github_pull_request | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/git/mod.rs::checkout_github_pull_request | src-tauri/src/git/mod.rs:537 | src-tauri/src/lib.rs:255 |  |
| list_workspace_files | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/workspaces/commands.rs::list_workspace_files | src-tauri/src/workspaces/commands.rs:619 | src-tauri/src/lib.rs:256 |  |
| read_workspace_file | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/workspaces/commands.rs::read_workspace_file | src-tauri/src/workspaces/commands.rs:46 | src-tauri/src/lib.rs:257 |  |
| open_workspace_in | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/workspaces/commands.rs::open_workspace_in | src-tauri/src/workspaces/commands.rs:643 | src-tauri/src/lib.rs:258 |  |
| get_open_app_icon | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/workspaces/commands.rs::get_open_app_icon | src-tauri/src/workspaces/commands.rs:655 | src-tauri/src/lib.rs:259 |  |
| list_git_branches | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/git/mod.rs::list_git_branches | src-tauri/src/git/mod.rs:557 | src-tauri/src/lib.rs:260 |  |
| checkout_git_branch | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/git/mod.rs::checkout_git_branch | src-tauri/src/git/mod.rs:575 | src-tauri/src/lib.rs:261 |  |
| create_git_branch | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/git/mod.rs::create_git_branch | src-tauri/src/git/mod.rs:595 | src-tauri/src/lib.rs:262 |  |
| model_list | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::model_list | src-tauri/src/codex/mod.rs:522 | src-tauri/src/lib.rs:263 |  |
| experimental_feature_list | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::experimental_feature_list | src-tauri/src/codex/mod.rs:541 | src-tauri/src/lib.rs:264 |  |
| set_codex_feature_flag | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::set_codex_feature_flag | src-tauri/src/codex/mod.rs:566 | src-tauri/src/lib.rs:265 |  |
| get_agents_settings | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::get_agents_settings | src-tauri/src/codex/mod.rs:590 | src-tauri/src/lib.rs:266 |  |
| set_agents_core_settings | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::set_agents_core_settings | src-tauri/src/codex/mod.rs:604 | src-tauri/src/lib.rs:267 |  |
| create_agent | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::create_agent | src-tauri/src/codex/mod.rs:624 | src-tauri/src/lib.rs:268 |  |
| update_agent | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::update_agent | src-tauri/src/codex/mod.rs:640 | src-tauri/src/lib.rs:269 |  |
| delete_agent | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::delete_agent | src-tauri/src/codex/mod.rs:656 | src-tauri/src/lib.rs:270 |  |
| read_agent_config_toml | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::read_agent_config_toml | src-tauri/src/codex/mod.rs:672 | src-tauri/src/lib.rs:271 |  |
| write_agent_config_toml | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::write_agent_config_toml | src-tauri/src/codex/mod.rs:692 | src-tauri/src/lib.rs:272 |  |
| account_rate_limits | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::account_rate_limits | src-tauri/src/codex/mod.rs:716 | src-tauri/src/lib.rs:273 |  |
| account_read | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::account_read | src-tauri/src/codex/mod.rs:735 | src-tauri/src/lib.rs:274 |  |
| codex_login | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::codex_login | src-tauri/src/codex/mod.rs:754 | src-tauri/src/lib.rs:275 |  |
| codex_login_cancel | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::codex_login_cancel | src-tauri/src/codex/mod.rs:773 | src-tauri/src/lib.rs:276 |  |
| skills_list | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::skills_list | src-tauri/src/codex/mod.rs:793 | src-tauri/src/lib.rs:277 |  |
| apps_list | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/codex/mod.rs::apps_list | src-tauri/src/codex/mod.rs:812 | src-tauri/src/lib.rs:278 |  |
| prompts_list | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/prompts.rs::prompts_list | src-tauri/src/prompts.rs:7 | src-tauri/src/lib.rs:279 |  |
| prompts_create | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/prompts.rs::prompts_create | src-tauri/src/prompts.rs:32 | src-tauri/src/lib.rs:280 |  |
| prompts_update | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/prompts.rs::prompts_update | src-tauri/src/prompts.rs:55 | src-tauri/src/lib.rs:281 |  |
| prompts_delete | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/prompts.rs::prompts_delete | src-tauri/src/prompts.rs:78 | src-tauri/src/lib.rs:282 |  |
| prompts_move | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/prompts.rs::prompts_move | src-tauri/src/prompts.rs:88 | src-tauri/src/lib.rs:283 |  |
| prompts_workspace_dir | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/prompts.rs::prompts_workspace_dir | src-tauri/src/prompts.rs:15 | src-tauri/src/lib.rs:284 |  |
| prompts_global_dir | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/prompts.rs::prompts_global_dir | src-tauri/src/prompts.rs:24 | src-tauri/src/lib.rs:285 |  |
| terminal_open | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/terminal.rs::terminal_open | src-tauri/src/terminal.rs:199 | src-tauri/src/lib.rs:286 | src-tauri/src/terminal_mobile.rs:18 |
| terminal_write | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/terminal.rs::terminal_write | src-tauri/src/terminal.rs:290 | src-tauri/src/lib.rs:287 | src-tauri/src/terminal_mobile.rs:33 |
| terminal_resize | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/terminal.rs::terminal_resize | src-tauri/src/terminal.rs:322 | src-tauri/src/lib.rs:288 | src-tauri/src/terminal_mobile.rs:43 |
| terminal_close | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/terminal.rs::terminal_close | src-tauri/src/terminal.rs:356 | src-tauri/src/lib.rs:289 | src-tauri/src/terminal_mobile.rs:54 |
| dictation_model_status | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/dictation/real.rs::dictation_model_status | src-tauri/src/dictation/real.rs:370 | src-tauri/src/lib.rs:290 | src-tauri/src/dictation/stub.rs:65 |
| dictation_download_model | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/dictation/real.rs::dictation_download_model | src-tauri/src/dictation/real.rs:380 | src-tauri/src/lib.rs:291 | src-tauri/src/dictation/stub.rs:80 |
| dictation_cancel_download | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/dictation/real.rs::dictation_cancel_download | src-tauri/src/dictation/real.rs:685 | src-tauri/src/lib.rs:292 | src-tauri/src/dictation/stub.rs:89 |
| dictation_remove_model | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/dictation/real.rs::dictation_remove_model | src-tauri/src/dictation/real.rs:710 | src-tauri/src/lib.rs:293 | src-tauri/src/dictation/stub.rs:98 |
| dictation_start | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/dictation/real.rs::dictation_start | src-tauri/src/dictation/real.rs:740 | src-tauri/src/lib.rs:294 | src-tauri/src/dictation/stub.rs:107 |
| dictation_request_permission | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/dictation/real.rs::dictation_request_permission | src-tauri/src/dictation/real.rs:864 | src-tauri/src/lib.rs:295 | src-tauri/src/dictation/stub.rs:116 |
| dictation_stop | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/dictation/real.rs::dictation_stop | src-tauri/src/dictation/real.rs:869 | src-tauri/src/lib.rs:296 | src-tauri/src/dictation/stub.rs:121 |
| dictation_cancel | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/dictation/real.rs::dictation_cancel | src-tauri/src/dictation/real.rs:1047 | src-tauri/src/lib.rs:297 | src-tauri/src/dictation/stub.rs:129 |
| local_usage_snapshot | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/local_usage.rs::local_usage_snapshot | src-tauri/src/local_usage.rs:10 | src-tauri/src/lib.rs:298 |  |
| is_macos_debug_build | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/notifications.rs::is_macos_debug_build | src-tauri/src/notifications.rs:5 | src-tauri/src/lib.rs:299 |  |
| app_build_type | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/notifications.rs::app_build_type | src-tauri/src/notifications.rs:10 | src-tauri/src/lib.rs:300 |  |
| send_notification_fallback | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/notifications.rs::send_notification_fallback | src-tauri/src/notifications.rs:28 | src-tauri/src/lib.rs:301 |  |
| tailscale_status | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/tailscale/mod.rs::tailscale_status | src-tauri/src/tailscale/mod.rs:419 | src-tauri/src/lib.rs:302 |  |
| tailscale_daemon_command_preview | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/tailscale/mod.rs::tailscale_daemon_command_preview | src-tauri/src/tailscale/mod.rs:660 | src-tauri/src/lib.rs:303 |  |
| tailscale_daemon_start | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/tailscale/mod.rs::tailscale_daemon_start | src-tauri/src/tailscale/mod.rs:667 | src-tauri/src/lib.rs:304 |  |
| tailscale_daemon_stop | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/tailscale/mod.rs::tailscale_daemon_stop | src-tauri/src/tailscale/mod.rs:674 | src-tauri/src/lib.rs:305 |  |
| tailscale_daemon_status | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/tailscale/mod.rs::tailscale_daemon_status | src-tauri/src/tailscale/mod.rs:681 | src-tauri/src/lib.rs:306 |  |
| is_mobile_runtime | ipc_command | codex-monitor@. | src-tauri | src-tauri/src/lib.rs::is_mobile_runtime | src-tauri/src/lib.rs:65 | src-tauri/src/lib.rs:307 |  |

### rpc

| kind | module | method | module_root | handler | at | note |
| --- | --- | --- | --- | --- | --- | --- |
| daemon_rpc | codex-monitor@. | auth | src-tauri | src-tauri/src/bin/codex_monitor_daemon/transport.rs::handle_client | src-tauri/src/bin/codex_monitor_daemon/transport.rs:59 | mandatory TCP session authentication handshake unless --insecure-no-auth is passed |
| daemon_rpc | codex-monitor@. | get_codex_config_path | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:19 |  |
| daemon_rpc | codex-monitor@. | get_config_model | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:26 |  |
| daemon_rpc | codex-monitor@. | start_thread | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:33 |  |
| daemon_rpc | codex-monitor@. | resume_thread | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:40 |  |
| daemon_rpc | codex-monitor@. | read_thread | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:51 |  |
| daemon_rpc | codex-monitor@. | thread_live_subscribe | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:62 |  |
| daemon_rpc | codex-monitor@. | thread_live_unsubscribe | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:73 |  |
| daemon_rpc | codex-monitor@. | fork_thread | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:84 |  |
| daemon_rpc | codex-monitor@. | list_threads | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:95 |  |
| daemon_rpc | codex-monitor@. | list_mcp_server_status | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:109 |  |
| daemon_rpc | codex-monitor@. | archive_thread | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:122 |  |
| daemon_rpc | codex-monitor@. | compact_thread | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:133 |  |
| daemon_rpc | codex-monitor@. | set_thread_name | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:144 |  |
| daemon_rpc | codex-monitor@. | send_user_message | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:159 |  |
| daemon_rpc | codex-monitor@. | turn_interrupt | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:197 |  |
| daemon_rpc | codex-monitor@. | turn_steer | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:212 |  |
| daemon_rpc | codex-monitor@. | start_review | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:238 |  |
| daemon_rpc | codex-monitor@. | model_list | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:263 |  |
| daemon_rpc | codex-monitor@. | experimental_feature_list | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:270 |  |
| daemon_rpc | codex-monitor@. | collaboration_mode_list | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:283 |  |
| daemon_rpc | codex-monitor@. | set_codex_feature_flag | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:290 |  |
| daemon_rpc | codex-monitor@. | get_agents_settings | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:306 |  |
| daemon_rpc | codex-monitor@. | set_agents_core_settings | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:312 |  |
| daemon_rpc | codex-monitor@. | create_agent | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:324 |  |
| daemon_rpc | codex-monitor@. | update_agent | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:336 |  |
| daemon_rpc | codex-monitor@. | delete_agent | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:348 |  |
| daemon_rpc | codex-monitor@. | read_agent_config_toml | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:360 |  |
| daemon_rpc | codex-monitor@. | write_agent_config_toml | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:372 |  |
| daemon_rpc | codex-monitor@. | account_rate_limits | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:388 |  |
| daemon_rpc | codex-monitor@. | account_read | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:395 |  |
| daemon_rpc | codex-monitor@. | codex_login | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:402 |  |
| daemon_rpc | codex-monitor@. | codex_login_cancel | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:409 |  |
| daemon_rpc | codex-monitor@. | skills_list | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:416 |  |
| daemon_rpc | codex-monitor@. | apps_list | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:423 |  |
| daemon_rpc | codex-monitor@. | respond_to_server_request | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:437 |  |
| daemon_rpc | codex-monitor@. | remember_approval_rule | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:465 |  |
| daemon_rpc | codex-monitor@. | codex_doctor | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:476 |  |
| daemon_rpc | codex-monitor@. | generate_run_metadata | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:481 |  |
| daemon_rpc | codex-monitor@. | generate_agent_description | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:492 |  |
| daemon_rpc | codex-monitor@. | ping | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/daemon.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/daemon.rs:9 |  |
| daemon_rpc | codex-monitor@. | daemon_info | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/daemon.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/daemon.rs:10 |  |
| daemon_rpc | codex-monitor@. | daemon_shutdown | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/daemon.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/daemon.rs:11 |  |
| daemon_rpc | codex-monitor@. | menu_set_accelerators | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/daemon.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/daemon.rs:18 |  |
| daemon_rpc | codex-monitor@. | is_macos_debug_build | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/daemon.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/daemon.rs:38 |  |
| daemon_rpc | codex-monitor@. | send_notification_fallback | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/daemon.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/daemon.rs:42 |  |
| daemon_rpc | codex-monitor@. | get_git_status | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:45 |  |
| daemon_rpc | codex-monitor@. | init_git_repo | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:49 |  |
| daemon_rpc | codex-monitor@. | create_github_repo | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:58 |  |
| daemon_rpc | codex-monitor@. | list_git_roots | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:72 |  |
| daemon_rpc | codex-monitor@. | get_git_diffs | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:77 |  |
| daemon_rpc | codex-monitor@. | get_git_log | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:81 |  |
| daemon_rpc | codex-monitor@. | get_git_commit_diff | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:86 |  |
| daemon_rpc | codex-monitor@. | get_git_remote | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:93 |  |
| daemon_rpc | codex-monitor@. | stage_git_file | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:97 |  |
| daemon_rpc | codex-monitor@. | stage_git_all | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:101 |  |
| daemon_rpc | codex-monitor@. | unstage_git_file | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:105 |  |
| daemon_rpc | codex-monitor@. | revert_git_file | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:109 |  |
| daemon_rpc | codex-monitor@. | revert_git_all | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:113 |  |
| daemon_rpc | codex-monitor@. | commit_git | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:117 |  |
| daemon_rpc | codex-monitor@. | push_git | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:121 |  |
| daemon_rpc | codex-monitor@. | pull_git | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:125 |  |
| daemon_rpc | codex-monitor@. | fetch_git | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:129 |  |
| daemon_rpc | codex-monitor@. | sync_git | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:133 |  |
| daemon_rpc | codex-monitor@. | get_github_issues | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:137 |  |
| daemon_rpc | codex-monitor@. | get_github_pull_requests | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:141 |  |
| daemon_rpc | codex-monitor@. | get_github_pull_request_diff | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:145 |  |
| daemon_rpc | codex-monitor@. | get_github_pull_request_comments | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:154 |  |
| daemon_rpc | codex-monitor@. | checkout_github_pull_request | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:163 |  |
| daemon_rpc | codex-monitor@. | list_git_branches | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:172 |  |
| daemon_rpc | codex-monitor@. | checkout_git_branch | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:176 |  |
| daemon_rpc | codex-monitor@. | create_git_branch | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:180 |  |
| daemon_rpc | codex-monitor@. | generate_commit_message | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:184 |  |
| daemon_rpc | codex-monitor@. | prompts_list | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/prompts.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/prompts.rs:9 |  |
| daemon_rpc | codex-monitor@. | prompts_workspace_dir | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/prompts.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/prompts.rs:20 |  |
| daemon_rpc | codex-monitor@. | prompts_global_dir | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/prompts.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/prompts.rs:31 |  |
| daemon_rpc | codex-monitor@. | prompts_create | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/prompts.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/prompts.rs:42 |  |
| daemon_rpc | codex-monitor@. | prompts_update | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/prompts.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/prompts.rs:77 |  |
| daemon_rpc | codex-monitor@. | prompts_delete | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/prompts.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/prompts.rs:112 |  |
| daemon_rpc | codex-monitor@. | prompts_move | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/prompts.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/prompts.rs:128 |  |
| daemon_rpc | codex-monitor@. | list_workspaces | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:71 |  |
| daemon_rpc | codex-monitor@. | is_workspace_path_dir | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:72 |  |
| daemon_rpc | codex-monitor@. | add_workspace | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:78 |  |
| daemon_rpc | codex-monitor@. | add_workspace_from_git_url | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:85 |  |
| daemon_rpc | codex-monitor@. | add_worktree | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:98 |  |
| daemon_rpc | codex-monitor@. | worktree_setup_status | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:111 |  |
| daemon_rpc | codex-monitor@. | worktree_setup_mark_ran | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:115 |  |
| daemon_rpc | codex-monitor@. | connect_workspace | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:119 |  |
| daemon_rpc | codex-monitor@. | set_workspace_runtime_codex_args | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:125 |  |
| daemon_rpc | codex-monitor@. | remove_workspace | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:137 |  |
| daemon_rpc | codex-monitor@. | remove_worktree | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:141 |  |
| daemon_rpc | codex-monitor@. | rename_worktree | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:145 |  |
| daemon_rpc | codex-monitor@. | rename_worktree_upstream | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:156 |  |
| daemon_rpc | codex-monitor@. | update_workspace_settings | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:168 |  |
| daemon_rpc | codex-monitor@. | list_workspace_files | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:180 |  |
| daemon_rpc | codex-monitor@. | read_workspace_file | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:184 |  |
| daemon_rpc | codex-monitor@. | add_clone | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:191 |  |
| daemon_rpc | codex-monitor@. | file_read | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:203 |  |
| daemon_rpc | codex-monitor@. | file_write | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:217 |  |
| daemon_rpc | codex-monitor@. | get_app_settings | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:232 |  |
| daemon_rpc | codex-monitor@. | update_app_settings | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:233 |  |
| daemon_rpc | codex-monitor@. | apply_worktree_changes | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:244 |  |
| daemon_rpc | codex-monitor@. | open_workspace_in | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:248 |  |
| daemon_rpc | codex-monitor@. | get_open_app_icon | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:262 |  |
| daemon_rpc | codex-monitor@. | local_usage_snapshot | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:266 |  |

### page

| module | module_root | template | title | rendered_by | at |
| --- | --- | --- | --- | --- | --- |
| codex-monitor@. | . | index.html | Codex Monitor (main window) | src/App.tsx::App | src/App.tsx:51 |
| codex-monitor@. | . | src/features/app/components/MainApp.tsx | Main App | src/features/app/components/MainApp.tsx::MainApp | src/features/app/components/MainApp.tsx:90 |
| codex-monitor@. | . | src/features/about/components/AboutView.tsx | About Codex Monitor | src/features/about/components/AboutView.tsx::AboutView | src/features/about/components/AboutView.tsx:8 |
| codex-monitor@. | . | src/features/home/components/Home.tsx | Home | src/features/home/components/Home.tsx::Home | src/features/home/components/Home.tsx:35 |
| codex-monitor@. | . | src/features/workspaces/components/WorkspaceHome.tsx | Workspace Home | src/features/workspaces/components/WorkspaceHome.tsx::WorkspaceHome | src/features/workspaces/components/WorkspaceHome.tsx:101 |
| codex-monitor@. | . | src/features/app/components/Sidebar.tsx | Workspace Sidebar | src/features/app/components/Sidebar.tsx::Sidebar | src/features/app/components/Sidebar.tsx:160 |
| codex-monitor@. | . | src/features/git/components/GitDiffPanel.tsx | Git and GitHub Panel | src/features/git/components/GitDiffPanel.tsx::GitDiffPanel | src/features/git/components/GitDiffPanel.tsx:149 |
| codex-monitor@. | . | src/features/files/components/FileTreePanel.tsx | File Explorer Panel | src/features/files/components/FileTreePanel.tsx::FileTreePanel | src/features/files/components/FileTreePanel.tsx:163 |
| codex-monitor@. | . | src/features/prompts/components/PromptPanel.tsx | Prompt Library Panel | src/features/prompts/components/PromptPanel.tsx::PromptPanel | src/features/prompts/components/PromptPanel.tsx:73 |
| codex-monitor@. | . | src/features/terminal/components/TerminalDock.tsx | Terminal Dock | src/features/terminal/components/TerminalDock.tsx::TerminalDock | src/features/terminal/components/TerminalDock.tsx:15 |
| codex-monitor@. | . | src/features/settings/components/SettingsView.tsx | Settings | src/features/settings/components/SettingsView.tsx::SettingsView | src/features/settings/components/SettingsView.tsx:70 |
| codex-monitor@. | . | src/features/mobile/components/MobileServerSetupWizard.tsx | Mobile Server Setup | src/features/mobile/components/MobileServerSetupWizard.tsx::MobileServerSetupWizard | src/features/mobile/components/MobileServerSetupWizard.tsx:18 |
| codex-monitor@. | . | src/features/debug/components/DebugPanel.tsx | Debug Panel | src/features/debug/components/DebugPanel.tsx::DebugPanel | src/features/debug/components/DebugPanel.tsx:28 |
|  |  | docs/index.html | Codex Monitor - Orchestrate Codex agents across your workspaces |  | docs/index.html:1 |
|  |  | docs/changelog.html | Codex Monitor - Changelog |  | docs/changelog.html:1 |

### main

| module | module_root | symbol | at | how |
| --- | --- | --- | --- | --- |
| codex-monitor@. | . | src/main.tsx | src/main.tsx:1 | React webview entry point loaded by index.html |
| codex-monitor@. | src-tauri | src-tauri/src/main.rs::main | src-tauri/src/main.rs:4 | Desktop Tauri executable syncing shell PATH via fix_path_env and calling codex_monitor_lib::run() |
| codex-monitor@. | src-tauri | src-tauri/src/lib.rs::run | src-tauri/src/lib.rs:70 | Tauri application builder and mobile_entry_point for desktop and iOS |
| codex-monitor@. | src-tauri | src-tauri/src/bin/codex_monitor_daemon.rs::main | src-tauri/src/bin/codex_monitor_daemon.rs:1913 | Headless TCP JSON-RPC server (default 127.0.0.1:4732; 0.0.0.0:4732 when launched via daemonctl/Tailscale) |
| codex-monitor@. | src-tauri | src-tauri/src/bin/codex_monitor_daemonctl.rs::main | src-tauri/src/bin/codex_monitor_daemonctl.rs:74 | Standalone daemon control CLI (start, stop, status, command-preview) |
| codex-monitor@. | src-tauri | src-tauri/build.rs::main | src-tauri/build.rs:1 | Cargo build script running tauri_build::build() and linking libz/libiconv on iOS |
| codex-monitor_iOS |  | src-tauri/gen/apple/Sources/codex-monitor/main.mm::main | src-tauri/gen/apple/Sources/codex-monitor/main.mm:3 | iOS native Objective-C++ entry point invoking Rust ffi::start_app() |
| codex-monitor@. | . | scripts/sync-material-icons.mjs | scripts/sync-material-icons.mjs:1 | postinstall/predev/prebuild icon sync script |
| codex-monitor@. | . | scripts/doctor.sh | scripts/doctor.sh:1 | Unix native toolchain doctor script |
| codex-monitor@. | . | scripts/doctor.mjs | scripts/doctor.mjs:1 | Cross-platform/Windows native toolchain doctor script |
| codex-monitor@. | . | scripts/build_run_ios.sh | scripts/build_run_ios.sh:1 | iOS simulator build, install, and launch script |
| codex-monitor@. | . | scripts/build_run_ios_device.sh | scripts/build_run_ios_device.sh:1 | iOS physical USB device build, install, and launch script |
| codex-monitor@. | . | scripts/release_testflight_ios.sh | scripts/release_testflight_ios.sh:1 | iOS IPA archive, App Store Connect upload, and TestFlight review submission script |
| codex-monitor@. | . | scripts/macos-fix-openssl.sh | scripts/macos-fix-openssl.sh:1 | macOS release OpenSSL dylib bundling, daemon embedding, and codesign script |

### event

| name | kind | module | what | module_root | at | handler | runs_in |
| --- | --- | --- | --- | --- | --- | --- | --- |
| app-server-event | tauri_event | codex-monitor@. |  | . | src/services/events.ts:89 |  |  |
| dictation-download | tauri_event | codex-monitor@. |  | . | src/services/events.ts:90 |  |  |
| dictation-event | tauri_event | codex-monitor@. |  | . | src/services/events.ts:91 |  |  |
| terminal-output | tauri_event | codex-monitor@. |  | . | src/services/events.ts:92 |  |  |
| terminal-exit | tauri_event | codex-monitor@. |  | . | src/services/events.ts:93 |  |  |
| updater-check | tauri_event | codex-monitor@. |  | . | src/services/events.ts:94 |  |  |
| tray-open-thread | tauri_event | codex-monitor@. |  | . | src/services/events.ts:95 |  |  |
| menu-new-agent | tauri_event | codex-monitor@. |  | . | src/services/events.ts:96 |  |  |
| menu-new-worktree-agent | tauri_event | codex-monitor@. |  | . | src/services/events.ts:97 |  |  |
| menu-new-clone-agent | tauri_event | codex-monitor@. |  | . | src/services/events.ts:98 |  |  |
| menu-add-workspace | tauri_event | codex-monitor@. |  | . | src/services/events.ts:99 |  |  |
| menu-add-workspace-from-url | tauri_event | codex-monitor@. |  | . | src/services/events.ts:100 |  |  |
| menu-open-settings | tauri_event | codex-monitor@. |  | . | src/services/events.ts:101 |  |  |
| menu-toggle-projects-sidebar | tauri_event | codex-monitor@. |  | . | src/services/events.ts:102 |  |  |
| menu-toggle-git-sidebar | tauri_event | codex-monitor@. |  | . | src/services/events.ts:103 |  |  |
| menu-toggle-debug-panel | tauri_event | codex-monitor@. |  | . | src/services/events.ts:104 |  |  |
| menu-toggle-terminal | tauri_event | codex-monitor@. |  | . | src/services/events.ts:105 |  |  |
| menu-next-agent | tauri_event | codex-monitor@. |  | . | src/services/events.ts:106 |  |  |
| menu-prev-agent | tauri_event | codex-monitor@. |  | . | src/services/events.ts:107 |  |  |
| menu-next-workspace | tauri_event | codex-monitor@. |  | . | src/services/events.ts:108 |  |  |
| menu-prev-workspace | tauri_event | codex-monitor@. |  | . | src/services/events.ts:109 |  |  |
| menu-composer-cycle-model | tauri_event | codex-monitor@. |  | . | src/services/events.ts:110 |  |  |
| menu-composer-cycle-access | tauri_event | codex-monitor@. |  | . | src/services/events.ts:111 |  |  |
| menu-composer-cycle-reasoning | tauri_event | codex-monitor@. |  | . | src/services/events.ts:112 |  |  |
| menu-composer-cycle-collaboration | tauri_event | codex-monitor@. |  | . | src/services/events.ts:113 |  |  |
|  | native_menu | codex-monitor@. | Desktop application menu event handler | src-tauri | src-tauri/src/menu.rs:327 | src-tauri/src/menu.rs::handle_menu_event |  |
|  | native_tray | codex-monitor@. | macOS status-bar tray menu initialization and thread selection | src-tauri | src-tauri/src/tray.rs:115 | src-tauri/src/tray.rs::initialize |  |
|  | workflow |  | CI workflow on push and pull_request to main |  | .github/workflows/ci.yml:3 |  | GitHub Actions |
|  | workflow |  | Release workflow on manual workflow_dispatch |  | .github/workflows/release.yml:3 |  | GitHub Actions |

### test

| module | module_root | runner | at |
| --- | --- | --- | --- |
| codex-monitor@. | . | vitest | src/features/app/components/ApprovalToasts.test.tsx |
| codex-monitor@. | . | vitest | src/features/app/components/PinnedThreadList.test.tsx |
| codex-monitor@. | . | vitest | src/features/app/components/Sidebar.test.tsx |
| codex-monitor@. | . | vitest | src/features/app/components/ThreadList.test.tsx |
| codex-monitor@. | . | vitest | src/features/app/components/WorktreeSection.test.tsx |
| codex-monitor@. | . | vitest | src/features/app/hooks/useAccountSwitching.test.tsx |
| codex-monitor@. | . | vitest | src/features/app/hooks/useAppServerEvents.test.tsx |
| codex-monitor@. | . | vitest | src/features/app/hooks/useComposerInsert.test.tsx |
| codex-monitor@. | . | vitest | src/features/app/hooks/useGitPanelController.test.tsx |
| codex-monitor@. | . | vitest | src/features/app/hooks/useHomeAccount.test.tsx |
| codex-monitor@. | . | vitest | src/features/app/hooks/useLiquidGlassEffect.test.tsx |
| codex-monitor@. | . | vitest | src/features/app/hooks/useNewAgentDraft.test.tsx |
| codex-monitor@. | . | vitest | src/features/app/hooks/usePlanReadyActions.test.tsx |
| codex-monitor@. | . | vitest | src/features/app/hooks/useRemoteThreadLiveConnection.test.tsx |
| codex-monitor@. | . | vitest | src/features/app/hooks/useRemoteThreadRefreshOnFocus.test.tsx |
| codex-monitor@. | . | vitest | src/features/app/hooks/useSidebarLayoutActions.test.tsx |
| codex-monitor@. | . | vitest | src/features/app/hooks/useSidebarMenus.test.tsx |
| codex-monitor@. | . | vitest | src/features/app/hooks/useSyncSelectedDiffPath.test.tsx |
| codex-monitor@. | . | vitest | src/features/app/hooks/useSystemNotificationThreadLinks.test.tsx |
| codex-monitor@. | . | vitest | src/features/app/hooks/useTabActivationGuard.test.tsx |
| codex-monitor@. | . | vitest | src/features/app/hooks/useTauriEvent.test.tsx |
| codex-monitor@. | . | vitest | src/features/app/hooks/useThreadListActions.test.tsx |
| codex-monitor@. | . | vitest | src/features/app/hooks/useThreadRows.test.tsx |
| codex-monitor@. | . | vitest | src/features/app/hooks/useTrayRecentThreads.test.tsx |
| codex-monitor@. | . | vitest | src/features/app/hooks/useTraySessionUsage.test.tsx |
| codex-monitor@. | . | vitest | src/features/app/hooks/useWorkspaceActions.test.tsx |
| codex-monitor@. | . | vitest | src/features/app/hooks/useWorkspaceController.test.tsx |
| codex-monitor@. | . | vitest | src/features/app/hooks/useWorkspaceLaunchScript.test.tsx |
| codex-monitor@. | . | vitest | src/features/app/hooks/useWorkspaceLaunchScripts.test.tsx |
| codex-monitor@. | . | vitest | src/features/app/orchestration/useThreadCodexOrchestration.test.ts |
| codex-monitor@. | . | vitest | src/features/app/orchestration/useThreadOrchestration.test.ts |
| codex-monitor@. | . | vitest | src/features/apps/hooks/useApps.test.ts |
| codex-monitor@. | . | vitest | src/features/apps/utils/appMentions.test.ts |
| codex-monitor@. | . | vitest | src/features/collaboration/hooks/useCollaborationModes.test.tsx |
| codex-monitor@. | . | vitest | src/features/composer/components/ComposerEditorHelpers.test.tsx |
| codex-monitor@. | . | vitest | src/features/composer/components/ComposerInput.attachments.test.tsx |
| codex-monitor@. | . | vitest | src/features/composer/components/ComposerInput.dictation.test.tsx |
| codex-monitor@. | . | vitest | src/features/composer/components/ComposerQueue.test.tsx |
| codex-monitor@. | . | vitest | src/features/composer/components/ComposerSend.test.tsx |
| codex-monitor@. | . | vitest | src/features/composer/hooks/useComposerAutocompleteState.test.tsx |
| codex-monitor@. | . | vitest | src/features/composer/hooks/useComposerImageDrop.test.ts |
| codex-monitor@. | . | vitest | src/features/composer/hooks/useComposerImages.test.ts |
| codex-monitor@. | . | vitest | src/features/composer/hooks/useComposerShortcuts.test.tsx |
| codex-monitor@. | . | vitest | src/features/composer/hooks/usePromptHistory.test.tsx |
| codex-monitor@. | . | vitest | src/features/design-system/components/modal/ModalShell.test.tsx |
| codex-monitor@. | . | vitest | src/features/design-system/components/toast/ToastPrimitives.test.tsx |
| codex-monitor@. | . | vitest | src/features/files/components/FilePreviewPopover.test.tsx |
| codex-monitor@. | . | vitest | src/features/git/components/BranchSwitcherPrompt.test.tsx |
| codex-monitor@. | . | vitest | src/features/git/components/GitDiffPanel.test.tsx |
| codex-monitor@. | . | vitest | src/features/git/components/GitDiffViewer.test.tsx |
| codex-monitor@. | . | vitest | src/features/git/hooks/useGitHubIssues.test.tsx |
| codex-monitor@. | . | vitest | src/features/git/hooks/useGitStatus.test.tsx |
| codex-monitor@. | . | vitest | src/features/git/hooks/useInitGitRepoPrompt.test.tsx |
| codex-monitor@. | . | vitest | src/features/git/hooks/usePullRequestComposer.test.tsx |
| codex-monitor@. | . | vitest | src/features/git/hooks/usePullRequestLineSelection.test.ts |
| codex-monitor@. | . | vitest | src/features/git/hooks/usePullRequestReviewActions.test.tsx |
| codex-monitor@. | . | vitest | src/features/git/utils/branchSearch.test.ts |
| codex-monitor@. | . | vitest | src/features/git/utils/branchValidation.test.ts |
| codex-monitor@. | . | vitest | src/features/git/utils/commitMessageModelSelection.test.ts |
| codex-monitor@. | . | vitest | src/features/git/utils/perFileThreadDiffs.test.ts |
| codex-monitor@. | . | vitest | src/features/git/utils/pullRequestReviewCommands.test.ts |
| codex-monitor@. | . | vitest | src/features/home/components/Home.test.tsx |
| codex-monitor@. | . | vitest | src/features/layout/components/PanelTabs.test.tsx |
| codex-monitor@. | . | vitest | src/features/layout/components/WindowCaptionControls.test.tsx |
| codex-monitor@. | . | vitest | src/features/layout/hooks/useResizablePanels.test.ts |
| codex-monitor@. | . | vitest | src/features/layout/hooks/useWindowDrag.test.tsx |
| codex-monitor@. | . | vitest | src/features/layout/hooks/useWindowFocusState.test.tsx |
| codex-monitor@. | . | vitest | src/features/messages/components/Markdown.test.tsx |
| codex-monitor@. | . | vitest | src/features/messages/components/Messages.test.tsx |
| codex-monitor@. | . | vitest | src/features/messages/hooks/useFileLinkOpener.test.tsx |
| codex-monitor@. | . | vitest | src/features/messages/utils/messageFileLinks.test.ts |
| codex-monitor@. | . | vitest | src/features/messages/utils/messageRenderUtils.test.ts |
| codex-monitor@. | . | vitest | src/features/messages/utils/remarkFileLinks.test.ts |
| codex-monitor@. | . | vitest | src/features/messages/utils/workspaceRoutePaths.test.ts |
| codex-monitor@. | . | vitest | src/features/models/hooks/useModels.test.tsx |
| codex-monitor@. | . | vitest | src/features/models/utils/modelListResponse.test.ts |
| codex-monitor@. | . | vitest | src/features/notifications/components/ErrorToasts.test.tsx |
| codex-monitor@. | . | vitest | src/features/notifications/hooks/useAgentResponseRequiredNotifications.test.tsx |
| codex-monitor@. | . | vitest | src/features/notifications/hooks/useAgentSystemNotifications.test.tsx |
| codex-monitor@. | . | vitest | src/features/plan/components/PlanPanel.test.tsx |
| codex-monitor@. | . | vitest | src/features/prompts/hooks/useCustomPrompts.test.tsx |
| codex-monitor@. | . | vitest | src/features/settings/components/SettingsView.test.tsx |
| codex-monitor@. | . | vitest | src/features/settings/components/sections/SettingsAgentsSection.test.tsx |
| codex-monitor@. | . | vitest | src/features/settings/components/sections/SettingsDisplaySection.test.tsx |
| codex-monitor@. | . | vitest | src/features/settings/hooks/useAppSettings.test.ts |
| codex-monitor@. | . | vitest | src/features/settings/hooks/useSettingsDefaultModels.test.tsx |
| codex-monitor@. | . | vitest | src/features/skills/hooks/useSkills.test.tsx |
| codex-monitor@. | . | vitest | src/features/terminal/hooks/useTerminalTabs.test.tsx |
| codex-monitor@. | . | vitest | src/features/threads/components/RenameThreadPrompt.test.tsx |
| codex-monitor@. | . | vitest | src/features/threads/hooks/useQueuedSend.test.tsx |
| codex-monitor@. | . | vitest | src/features/threads/hooks/useThreadAccountInfo.test.tsx |
| codex-monitor@. | . | vitest | src/features/threads/hooks/useThreadActions.test.tsx |
| codex-monitor@. | . | vitest | src/features/threads/hooks/useThreadApprovalEvents.test.tsx |
| codex-monitor@. | . | vitest | src/features/threads/hooks/useThreadCodexParams.test.tsx |
| codex-monitor@. | . | vitest | src/features/threads/hooks/useThreadHookEvents.test.ts |
| codex-monitor@. | . | vitest | src/features/threads/hooks/useThreadItemEvents.test.ts |
| codex-monitor@. | . | vitest | src/features/threads/hooks/useThreadMessaging.test.tsx |
| codex-monitor@. | . | vitest | src/features/threads/hooks/useThreadRateLimits.test.tsx |
| codex-monitor@. | . | vitest | src/features/threads/hooks/useThreadSelectors.test.tsx |
| codex-monitor@. | . | vitest | src/features/threads/hooks/useThreadStatus.test.tsx |
| codex-monitor@. | . | vitest | src/features/threads/hooks/useThreadStorage.test.tsx |
| codex-monitor@. | . | vitest | src/features/threads/hooks/useThreadTitleAutogeneration.test.tsx |
| codex-monitor@. | . | vitest | src/features/threads/hooks/useThreadTurnEvents.test.tsx |
| codex-monitor@. | . | vitest | src/features/threads/hooks/useThreadUserInput.test.tsx |
| codex-monitor@. | . | vitest | src/features/threads/hooks/useThreadUserInputEvents.test.tsx |
| codex-monitor@. | . | vitest | src/features/threads/hooks/useThreads.integration.test.tsx |
| codex-monitor@. | . | vitest | src/features/threads/hooks/useThreadsReducer.test.ts |
| codex-monitor@. | . | vitest | src/features/threads/utils/codexArgsProfiles.test.ts |
| codex-monitor@. | . | vitest | src/features/threads/utils/threadCodexMetadata.test.ts |
| codex-monitor@. | . | vitest | src/features/threads/utils/threadCodexParamsSeed.test.ts |
| codex-monitor@. | . | vitest | src/features/threads/utils/threadNormalize.test.ts |
| codex-monitor@. | . | vitest | src/features/threads/utils/threadRpc.test.ts |
| codex-monitor@. | . | vitest | src/features/update/components/UpdateToast.test.tsx |
| codex-monitor@. | . | vitest | src/features/update/hooks/useUpdater.test.ts |
| codex-monitor@. | . | vitest | src/features/workspaces/components/ClonePrompt.test.tsx |
| codex-monitor@. | . | vitest | src/features/workspaces/components/MobileRemoteWorkspacePrompt.test.tsx |
| codex-monitor@. | . | vitest | src/features/workspaces/components/WorkspaceHomeGitInitBanner.test.tsx |
| codex-monitor@. | . | vitest | src/features/workspaces/components/WorktreePrompt.test.tsx |
| codex-monitor@. | . | vitest | src/features/workspaces/hooks/useRenameWorktreePrompt.test.tsx |
| codex-monitor@. | . | vitest | src/features/workspaces/hooks/useWorkspaceDropZone.test.ts |
| codex-monitor@. | . | vitest | src/features/workspaces/hooks/useWorkspaceHome.test.tsx |
| codex-monitor@. | . | vitest | src/features/workspaces/hooks/useWorkspaceRefreshOnFocus.test.tsx |
| codex-monitor@. | . | vitest | src/features/workspaces/hooks/useWorkspaces.test.tsx |
| codex-monitor@. | . | vitest | src/features/workspaces/hooks/useWorktreePrompt.test.tsx |
| codex-monitor@. | . | vitest | src/main.test.tsx |
| codex-monitor@. | . | vitest | src/services/events.test.ts |
| codex-monitor@. | . | vitest | src/services/tauri.test.ts |
| codex-monitor@. | . | vitest | src/services/toasts.test.ts |
| codex-monitor@. | . | vitest | src/utils/appServerEvents.test.ts |
| codex-monitor@. | . | vitest | src/utils/codexArgsInput.test.ts |
| codex-monitor@. | . | vitest | src/utils/commitMessage.test.ts |
| codex-monitor@. | . | vitest | src/utils/fileLinks.test.ts |
| codex-monitor@. | . | vitest | src/utils/notificationSounds.test.ts |
| codex-monitor@. | . | vitest | src/utils/platformPaths.test.ts |
| codex-monitor@. | . | vitest | src/utils/pullRequestReviewPrompt.test.ts |
| codex-monitor@. | . | vitest | src/utils/shortcuts.test.ts |
| codex-monitor@. | . | vitest | src/utils/threadItems.test.ts |
| codex-monitor@. | . | vitest | src/utils/threadStatus.test.ts |
| codex-monitor@. | src-tauri | cargo test | src-tauri/src/backend/app_server.rs:1116 |
| codex-monitor@. | src-tauri | cargo test | src-tauri/src/bin/codex_monitor_daemon.rs:1687 |
| codex-monitor@. | src-tauri | cargo test | src-tauri/src/bin/codex_monitor_daemonctl.rs:1286 |
| codex-monitor@. | src-tauri | cargo test | src-tauri/src/codex/args.rs:40 |
| codex-monitor@. | src-tauri | cargo test | src-tauri/src/codex/config.rs:120 |
| codex-monitor@. | src-tauri | cargo test | src-tauri/src/codex/home.rs:199 |
| codex-monitor@. | src-tauri | cargo test | src-tauri/src/daemon_binary.rs:96 |
| codex-monitor@. | src-tauri | cargo test | src-tauri/src/files/io.rs:149 |
| codex-monitor@. | src-tauri | cargo test | src-tauri/src/files/ops.rs:54 |
| codex-monitor@. | src-tauri | cargo test | src-tauri/src/files/policy.rs:62 |
| codex-monitor@. | src-tauri | cargo test | src-tauri/src/git_utils.rs:100 |
| codex-monitor@. | src-tauri | cargo test | src-tauri/src/remote_backend/mod.rs:253 |
| codex-monitor@. | src-tauri | cargo test | src-tauri/src/settings/mod.rs:75 |
| codex-monitor@. | src-tauri | cargo test | src-tauri/src/shared/account.rs:170 |
| codex-monitor@. | src-tauri | cargo test | src-tauri/src/shared/agents_config_core.rs:862 |
| codex-monitor@. | src-tauri | cargo test | src-tauri/src/shared/codex_aux_core.rs:659 |
| codex-monitor@. | src-tauri | cargo test | src-tauri/src/shared/codex_core.rs:896 |
| codex-monitor@. | src-tauri | cargo test | src-tauri/src/shared/git_ui_core/commands.rs:784 |
| codex-monitor@. | src-tauri | cargo test | src-tauri/src/shared/git_ui_core/tests.rs:22 |
| codex-monitor@. | src-tauri | cargo test | src-tauri/src/shared/local_usage_core.rs:637 |
| codex-monitor@. | src-tauri | cargo test | src-tauri/src/shared/workspaces_core/connect.rs:186 |
| codex-monitor@. | src-tauri | cargo test | src-tauri/src/shared/workspaces_core/crud_persistence.rs:625 |
| codex-monitor@. | src-tauri | cargo test | src-tauri/src/shared/workspaces_core/helpers.rs:170 |
| codex-monitor@. | src-tauri | cargo test | src-tauri/src/shared/workspaces_core/io.rs:312 |
| codex-monitor@. | src-tauri | cargo test | src-tauri/src/shared/workspaces_core/runtime_codex_args.rs:186 |
| codex-monitor@. | src-tauri | cargo test | src-tauri/src/storage.rs:239 |
| codex-monitor@. | src-tauri | cargo test | src-tauri/src/tailscale/core.rs:299 |
| codex-monitor@. | src-tauri | cargo test | src-tauri/src/tailscale/daemon_commands.rs:438 |
| codex-monitor@. | src-tauri | cargo test | src-tauri/src/tailscale/mod.rs:529 |
| codex-monitor@. | src-tauri | cargo test | src-tauri/src/terminal.rs:379 |
| codex-monitor@. | src-tauri | cargo test | src-tauri/src/tray.rs:522 |
| codex-monitor@. | src-tauri | cargo test | src-tauri/src/types.rs:1213 |
| codex-monitor@. | src-tauri | cargo test | src-tauri/src/utils.rs:133 |
| codex-monitor@. | src-tauri | cargo test | src-tauri/src/workspaces/tests.rs:71 |
| codex-monitor@. | src-tauri | cargo test | src-tauri/tests/tauri_config.rs:6 |

## 10. Routes and their callers

| kind | module | method | path | from | caller | from_root | module_root | handler | at | registered_at |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tauri_ipc | codex-monitor | INVOKE | write_text_file | codex-monitor | src/services/tauri.ts:100 | . | src-tauri | src-tauri/src/files/mod.rs::write_text_file | src-tauri/src/files/mod.rs:114 | src-tauri/src/lib.rs:189 |
| tauri_ipc | codex-monitor | INVOKE | list_workspaces | codex-monitor | src/services/tauri.ts:106 | . | src-tauri | src-tauri/src/workspaces/commands.rs::list_workspaces | src-tauri/src/workspaces/commands.rs:74 | src-tauri/src/lib.rs:196 |
| tauri_ipc | codex-monitor | INVOKE | get_codex_config_path | codex-monitor | src/services/tauri.ts:119 | . | src-tauri | src-tauri/src/settings/mod.rs::get_codex_config_path | src-tauri/src/settings/mod.rs:38 | src-tauri/src/lib.rs:185 |
| tauri_ipc | codex-monitor | INVOKE | file_read | codex-monitor | src/services/tauri.ts:185 | . | src-tauri | src-tauri/src/files/mod.rs::file_read | src-tauri/src/files/mod.rs:65 | src-tauri/src/lib.rs:186 |
| tauri_ipc | codex-monitor | INVOKE | file_write | codex-monitor | src/services/tauri.ts:194 | . | src-tauri | src-tauri/src/files/mod.rs::file_write | src-tauri/src/files/mod.rs:76 | src-tauri/src/lib.rs:187 |
| tauri_ipc | codex-monitor | INVOKE | read_image_as_data_url | codex-monitor | src/services/tauri.ts:198 | . | src-tauri | src-tauri/src/files/mod.rs::read_image_as_data_url | src-tauri/src/files/mod.rs:88 | src-tauri/src/lib.rs:188 |
| tauri_ipc | codex-monitor | INVOKE | get_agents_settings | codex-monitor | src/services/tauri.ts:218 | . | src-tauri | src-tauri/src/codex/mod.rs::get_agents_settings | src-tauri/src/codex/mod.rs:590 | src-tauri/src/lib.rs:266 |
| tauri_ipc | codex-monitor | INVOKE | set_agents_core_settings | codex-monitor | src/services/tauri.ts:224 | . | src-tauri | src-tauri/src/codex/mod.rs::set_agents_core_settings | src-tauri/src/codex/mod.rs:604 | src-tauri/src/lib.rs:267 |
| tauri_ipc | codex-monitor | INVOKE | create_agent | codex-monitor | src/services/tauri.ts:228 | . | src-tauri | src-tauri/src/codex/mod.rs::create_agent | src-tauri/src/codex/mod.rs:624 | src-tauri/src/lib.rs:268 |
| tauri_ipc | codex-monitor | INVOKE | update_agent | codex-monitor | src/services/tauri.ts:232 | . | src-tauri | src-tauri/src/codex/mod.rs::update_agent | src-tauri/src/codex/mod.rs:640 | src-tauri/src/lib.rs:269 |
| tauri_ipc | codex-monitor | INVOKE | delete_agent | codex-monitor | src/services/tauri.ts:236 | . | src-tauri | src-tauri/src/codex/mod.rs::delete_agent | src-tauri/src/codex/mod.rs:656 | src-tauri/src/lib.rs:270 |
| tauri_ipc | codex-monitor | INVOKE | read_agent_config_toml | codex-monitor | src/services/tauri.ts:240 | . | src-tauri | src-tauri/src/codex/mod.rs::read_agent_config_toml | src-tauri/src/codex/mod.rs:672 | src-tauri/src/lib.rs:271 |
| tauri_ipc | codex-monitor | INVOKE | write_agent_config_toml | codex-monitor | src/services/tauri.ts:247 | . | src-tauri | src-tauri/src/codex/mod.rs::write_agent_config_toml | src-tauri/src/codex/mod.rs:692 | src-tauri/src/lib.rs:272 |
| tauri_ipc | codex-monitor | INVOKE | get_config_model | codex-monitor | src/services/tauri.ts:251 | . | src-tauri | src-tauri/src/codex/mod.rs::get_config_model | src-tauri/src/codex/mod.rs:871 | src-tauri/src/lib.rs:190 |
| tauri_ipc | codex-monitor | INVOKE | add_workspace | codex-monitor | src/services/tauri.ts:263 | . | src-tauri | src-tauri/src/workspaces/commands.rs::add_workspace | src-tauri/src/workspaces/commands.rs:146 | src-tauri/src/lib.rs:198 |
| tauri_ipc | codex-monitor | INVOKE | add_workspace_from_git_url | codex-monitor | src/services/tauri.ts:271 | . | src-tauri | src-tauri/src/workspaces/commands.rs::add_workspace_from_git_url | src-tauri/src/workspaces/commands.rs:178 | src-tauri/src/lib.rs:199 |
| tauri_ipc | codex-monitor | INVOKE | is_workspace_path_dir | codex-monitor | src/services/tauri.ts:279 | . | src-tauri | src-tauri/src/workspaces/commands.rs::is_workspace_path_dir | src-tauri/src/workspaces/commands.rs:126 | src-tauri/src/lib.rs:197 |
| tauri_ipc | codex-monitor | INVOKE | add_clone | codex-monitor | src/services/tauri.ts:287 | . | src-tauri | src-tauri/src/workspaces/commands.rs::add_clone | src-tauri/src/workspaces/commands.rs:218 | src-tauri/src/lib.rs:200 |
| tauri_ipc | codex-monitor | INVOKE | add_worktree | codex-monitor | src/services/tauri.ts:300 | . | src-tauri | src-tauri/src/workspaces/commands.rs::add_worktree | src-tauri/src/workspaces/commands.rs:241 | src-tauri/src/lib.rs:201 |
| tauri_ipc | codex-monitor | INVOKE | worktree_setup_status | codex-monitor | src/services/tauri.ts:311 | . | src-tauri | src-tauri/src/workspaces/commands.rs::worktree_setup_status | src-tauri/src/workspaces/commands.rs:303 | src-tauri/src/lib.rs:202 |
| tauri_ipc | codex-monitor | INVOKE | worktree_setup_mark_ran | codex-monitor | src/services/tauri.ts:315 | . | src-tauri | src-tauri/src/workspaces/commands.rs::worktree_setup_mark_ran | src-tauri/src/workspaces/commands.rs:328 | src-tauri/src/lib.rs:203 |
| tauri_ipc | codex-monitor | INVOKE | update_workspace_settings | codex-monitor | src/services/tauri.ts:322 | . | src-tauri | src-tauri/src/workspaces/commands.rs::update_workspace_settings | src-tauri/src/workspaces/commands.rs:553 | src-tauri/src/lib.rs:209 |
| tauri_ipc | codex-monitor | INVOKE | remove_workspace | codex-monitor | src/services/tauri.ts:326 | . | src-tauri | src-tauri/src/workspaces/commands.rs::remove_workspace | src-tauri/src/workspaces/commands.rs:353 | src-tauri/src/lib.rs:204 |
| tauri_ipc | codex-monitor | INVOKE | remove_worktree | codex-monitor | src/services/tauri.ts:330 | . | src-tauri | src-tauri/src/workspaces/commands.rs::remove_worktree | src-tauri/src/workspaces/commands.rs:392 | src-tauri/src/lib.rs:205 |
| tauri_ipc | codex-monitor | INVOKE | rename_worktree | codex-monitor | src/services/tauri.ts:337 | . | src-tauri | src-tauri/src/workspaces/commands.rs::rename_worktree | src-tauri/src/workspaces/commands.rs:429 | src-tauri/src/lib.rs:206 |
| tauri_ipc | codex-monitor | INVOKE | rename_worktree_upstream | codex-monitor | src/services/tauri.ts:345 | . | src-tauri | src-tauri/src/workspaces/commands.rs::rename_worktree_upstream | src-tauri/src/workspaces/commands.rs:485 | src-tauri/src/lib.rs:207 |
| tauri_ipc | codex-monitor | INVOKE | apply_worktree_changes | codex-monitor | src/services/tauri.ts:349 | . | src-tauri | src-tauri/src/workspaces/commands.rs::apply_worktree_changes | src-tauri/src/workspaces/commands.rs:545 | src-tauri/src/lib.rs:208 |
| tauri_ipc | codex-monitor | INVOKE | open_workspace_in | codex-monitor | src/services/tauri.ts:362 | . | src-tauri | src-tauri/src/workspaces/commands.rs::open_workspace_in | src-tauri/src/workspaces/commands.rs:643 | src-tauri/src/lib.rs:258 |
| tauri_ipc | codex-monitor | INVOKE | get_open_app_icon | codex-monitor | src/services/tauri.ts:373 | . | src-tauri | src-tauri/src/workspaces/commands.rs::get_open_app_icon | src-tauri/src/workspaces/commands.rs:655 | src-tauri/src/lib.rs:259 |
| tauri_ipc | codex-monitor | INVOKE | connect_workspace | codex-monitor | src/services/tauri.ts:377 | . | src-tauri | src-tauri/src/workspaces/commands.rs::connect_workspace | src-tauri/src/workspaces/commands.rs:589 | src-tauri/src/lib.rs:232 |
| tauri_ipc | codex-monitor | INVOKE | set_workspace_runtime_codex_args | codex-monitor | src/services/tauri.ts:384 | . | src-tauri | src-tauri/src/workspaces/commands.rs::set_workspace_runtime_codex_args | src-tauri/src/workspaces/commands.rs:93 | src-tauri/src/lib.rs:210 |
| tauri_ipc | codex-monitor | INVOKE | start_thread | codex-monitor | src/services/tauri.ts:391 | . | src-tauri | src-tauri/src/codex/mod.rs::start_thread | src-tauri/src/codex/mod.rs:75 | src-tauri/src/lib.rs:211 |
| tauri_ipc | codex-monitor | INVOKE | fork_thread | codex-monitor | src/services/tauri.ts:395 | . | src-tauri | src-tauri/src/codex/mod.rs::fork_thread | src-tauri/src/codex/mod.rs:210 | src-tauri/src/lib.rs:225 |
| tauri_ipc | codex-monitor | INVOKE | compact_thread | codex-monitor | src/services/tauri.ts:399 | . | src-tauri | src-tauri/src/codex/mod.rs::compact_thread | src-tauri/src/codex/mod.rs:298 | src-tauri/src/lib.rs:229 |
| tauri_ipc | codex-monitor | INVOKE | send_user_message | codex-monitor | src/services/tauri.ts:481 | . | src-tauri | src-tauri/src/codex/mod.rs::send_user_message | src-tauri/src/codex/mod.rs:339 | src-tauri/src/lib.rs:212 |
| tauri_ipc | codex-monitor | INVOKE | turn_interrupt | codex-monitor | src/services/tauri.ts:489 | . | src-tauri | src-tauri/src/codex/mod.rs::turn_interrupt | src-tauri/src/codex/mod.rs:467 | src-tauri/src/lib.rs:214 |
| tauri_ipc | codex-monitor | INVOKE | turn_steer | codex-monitor | src/services/tauri.ts:511 | . | src-tauri | src-tauri/src/codex/mod.rs::turn_steer | src-tauri/src/codex/mod.rs:402 | src-tauri/src/lib.rs:213 |
| tauri_ipc | codex-monitor | INVOKE | start_review | codex-monitor | src/services/tauri.ts:524 | . | src-tauri | src-tauri/src/codex/mod.rs::start_review | src-tauri/src/codex/mod.rs:488 | src-tauri/src/lib.rs:215 |
| tauri_ipc | codex-monitor | INVOKE | respond_to_server_request | codex-monitor | src/services/tauri.ts:532 | . | src-tauri | src-tauri/src/codex/mod.rs::respond_to_server_request | src-tauri/src/codex/mod.rs:839 | src-tauri/src/lib.rs:216 |
| tauri_ipc | codex-monitor | INVOKE | respond_to_server_request | codex-monitor | src/services/tauri.ts:544 | . | src-tauri | src-tauri/src/codex/mod.rs::respond_to_server_request | src-tauri/src/codex/mod.rs:839 | src-tauri/src/lib.rs:216 |
| tauri_ipc | codex-monitor | INVOKE | remember_approval_rule | codex-monitor | src/services/tauri.ts:555 | . | src-tauri | src-tauri/src/codex/mod.rs::remember_approval_rule | src-tauri/src/codex/mod.rs:862 | src-tauri/src/lib.rs:217 |
| tauri_ipc | codex-monitor | INVOKE | get_git_status | codex-monitor | src/services/tauri.ts:566 | . | src-tauri | src-tauri/src/git/mod.rs::get_git_status | src-tauri/src/git/mod.rs:82 | src-tauri/src/lib.rs:233 |
| tauri_ipc | codex-monitor | INVOKE | init_git_repo | codex-monitor | src/services/tauri.ts:579 | . | src-tauri | src-tauri/src/git/mod.rs::init_git_repo | src-tauri/src/git/mod.rs:100 | src-tauri/src/lib.rs:234 |
| tauri_ipc | codex-monitor | INVOKE | create_github_repo | codex-monitor | src/services/tauri.ts:598 | . | src-tauri | src-tauri/src/git/mod.rs::create_github_repo | src-tauri/src/git/mod.rs:128 | src-tauri/src/lib.rs:235 |
| tauri_ipc | codex-monitor | INVOKE | list_git_roots | codex-monitor | src/services/tauri.ts:610 | . | src-tauri | src-tauri/src/git/mod.rs::list_git_roots | src-tauri/src/git/mod.rs:341 | src-tauri/src/lib.rs:236 |
| tauri_ipc | codex-monitor | INVOKE | get_git_diffs | codex-monitor | src/services/tauri.ts:616 | . | src-tauri | src-tauri/src/git/mod.rs::get_git_diffs | src-tauri/src/git/mod.rs:375 | src-tauri/src/lib.rs:237 |
| tauri_ipc | codex-monitor | INVOKE | get_git_log | codex-monitor | src/services/tauri.ts:623 | . | src-tauri | src-tauri/src/git/mod.rs::get_git_log | src-tauri/src/git/mod.rs:394 | src-tauri/src/lib.rs:238 |
| tauri_ipc | codex-monitor | INVOKE | get_git_commit_diff | codex-monitor | src/services/tauri.ts:630 | . | src-tauri | src-tauri/src/git/mod.rs::get_git_commit_diff | src-tauri/src/git/mod.rs:415 | src-tauri/src/lib.rs:239 |
| tauri_ipc | codex-monitor | INVOKE | get_git_remote | codex-monitor | src/services/tauri.ts:634 | . | src-tauri | src-tauri/src/git/mod.rs::get_git_remote | src-tauri/src/git/mod.rs:437 | src-tauri/src/lib.rs:240 |
| tauri_ipc | codex-monitor | INVOKE | stage_git_file | codex-monitor | src/services/tauri.ts:638 | . | src-tauri | src-tauri/src/git/mod.rs::stage_git_file | src-tauri/src/git/mod.rs:153 | src-tauri/src/lib.rs:241 |
| tauri_ipc | codex-monitor | INVOKE | stage_git_all | codex-monitor | src/services/tauri.ts:642 | . | src-tauri | src-tauri/src/git/mod.rs::stage_git_all | src-tauri/src/git/mod.rs:173 | src-tauri/src/lib.rs:242 |
| tauri_ipc | codex-monitor | INVOKE | unstage_git_file | codex-monitor | src/services/tauri.ts:646 | . | src-tauri | src-tauri/src/git/mod.rs::unstage_git_file | src-tauri/src/git/mod.rs:191 | src-tauri/src/lib.rs:243 |
| tauri_ipc | codex-monitor | INVOKE | revert_git_file | codex-monitor | src/services/tauri.ts:650 | . | src-tauri | src-tauri/src/git/mod.rs::revert_git_file | src-tauri/src/git/mod.rs:211 | src-tauri/src/lib.rs:244 |
| tauri_ipc | codex-monitor | INVOKE | revert_git_all | codex-monitor | src/services/tauri.ts:654 | . | src-tauri | src-tauri/src/git/mod.rs::revert_git_all | src-tauri/src/git/mod.rs:231 | src-tauri/src/lib.rs:245 |
| tauri_ipc | codex-monitor | INVOKE | commit_git | codex-monitor | src/services/tauri.ts:661 | . | src-tauri | src-tauri/src/git/mod.rs::commit_git | src-tauri/src/git/mod.rs:249 | src-tauri/src/lib.rs:246 |
| tauri_ipc | codex-monitor | INVOKE | push_git | codex-monitor | src/services/tauri.ts:665 | . | src-tauri | src-tauri/src/git/mod.rs::push_git | src-tauri/src/git/mod.rs:269 | src-tauri/src/lib.rs:247 |
| tauri_ipc | codex-monitor | INVOKE | pull_git | codex-monitor | src/services/tauri.ts:669 | . | src-tauri | src-tauri/src/git/mod.rs::pull_git | src-tauri/src/git/mod.rs:287 | src-tauri/src/lib.rs:248 |
| tauri_ipc | codex-monitor | INVOKE | fetch_git | codex-monitor | src/services/tauri.ts:673 | . | src-tauri | src-tauri/src/git/mod.rs::fetch_git | src-tauri/src/git/mod.rs:305 | src-tauri/src/lib.rs:249 |
| tauri_ipc | codex-monitor | INVOKE | sync_git | codex-monitor | src/services/tauri.ts:677 | . | src-tauri | src-tauri/src/git/mod.rs::sync_git | src-tauri/src/git/mod.rs:323 | src-tauri/src/lib.rs:250 |
| tauri_ipc | codex-monitor | INVOKE | get_github_issues | codex-monitor | src/services/tauri.ts:683 | . | src-tauri | src-tauri/src/git/mod.rs::get_github_issues | src-tauri/src/git/mod.rs:456 | src-tauri/src/lib.rs:251 |
| tauri_ipc | codex-monitor | INVOKE | get_github_pull_requests | codex-monitor | src/services/tauri.ts:689 | . | src-tauri | src-tauri/src/git/mod.rs::get_github_pull_requests | src-tauri/src/git/mod.rs:475 | src-tauri/src/lib.rs:252 |
| tauri_ipc | codex-monitor | INVOKE | get_github_pull_request_diff | codex-monitor | src/services/tauri.ts:696 | . | src-tauri | src-tauri/src/git/mod.rs::get_github_pull_request_diff | src-tauri/src/git/mod.rs:494 | src-tauri/src/lib.rs:253 |
| tauri_ipc | codex-monitor | INVOKE | get_github_pull_request_comments | codex-monitor | src/services/tauri.ts:706 | . | src-tauri | src-tauri/src/git/mod.rs::get_github_pull_request_comments | src-tauri/src/git/mod.rs:515 | src-tauri/src/lib.rs:254 |
| tauri_ipc | codex-monitor | INVOKE | checkout_github_pull_request | codex-monitor | src/services/tauri.ts:716 | . | src-tauri | src-tauri/src/git/mod.rs::checkout_github_pull_request | src-tauri/src/git/mod.rs:537 | src-tauri/src/lib.rs:255 |
| tauri_ipc | codex-monitor | INVOKE | local_usage_snapshot | codex-monitor | src/services/tauri.ts:730 | . | src-tauri | src-tauri/src/local_usage.rs::local_usage_snapshot | src-tauri/src/local_usage.rs:10 | src-tauri/src/lib.rs:298 |
| tauri_ipc | codex-monitor | INVOKE | model_list | codex-monitor | src/services/tauri.ts:734 | . | src-tauri | src-tauri/src/codex/mod.rs::model_list | src-tauri/src/codex/mod.rs:522 | src-tauri/src/lib.rs:263 |
| tauri_ipc | codex-monitor | INVOKE | experimental_feature_list | codex-monitor | src/services/tauri.ts:742 | . | src-tauri | src-tauri/src/codex/mod.rs::experimental_feature_list | src-tauri/src/codex/mod.rs:541 | src-tauri/src/lib.rs:264 |
| tauri_ipc | codex-monitor | INVOKE | set_codex_feature_flag | codex-monitor | src/services/tauri.ts:749 | . | src-tauri | src-tauri/src/codex/mod.rs::set_codex_feature_flag | src-tauri/src/codex/mod.rs:566 | src-tauri/src/lib.rs:265 |
| tauri_ipc | codex-monitor | INVOKE | generate_run_metadata | codex-monitor | src/services/tauri.ts:753 | . | src-tauri | src-tauri/src/codex/mod.rs::generate_run_metadata | src-tauri/src/codex/mod.rs:944 | src-tauri/src/lib.rs:219 |
| tauri_ipc | codex-monitor | INVOKE | collaboration_mode_list | codex-monitor | src/services/tauri.ts:760 | . | src-tauri | src-tauri/src/codex/mod.rs::collaboration_mode_list | src-tauri/src/codex/mod.rs:448 | src-tauri/src/lib.rs:231 |
| tauri_ipc | codex-monitor | INVOKE | account_rate_limits | codex-monitor | src/services/tauri.ts:764 | . | src-tauri | src-tauri/src/codex/mod.rs::account_rate_limits | src-tauri/src/codex/mod.rs:716 | src-tauri/src/lib.rs:273 |
| tauri_ipc | codex-monitor | INVOKE | account_read | codex-monitor | src/services/tauri.ts:768 | . | src-tauri | src-tauri/src/codex/mod.rs::account_read | src-tauri/src/codex/mod.rs:735 | src-tauri/src/lib.rs:274 |
| tauri_ipc | codex-monitor | INVOKE | codex_login | codex-monitor | src/services/tauri.ts:772 | . | src-tauri | src-tauri/src/codex/mod.rs::codex_login | src-tauri/src/codex/mod.rs:754 | src-tauri/src/lib.rs:275 |
| tauri_ipc | codex-monitor | INVOKE | codex_login_cancel | codex-monitor | src/services/tauri.ts:778 | . | src-tauri | src-tauri/src/codex/mod.rs::codex_login_cancel | src-tauri/src/codex/mod.rs:773 | src-tauri/src/lib.rs:276 |
| tauri_ipc | codex-monitor | INVOKE | skills_list | codex-monitor | src/services/tauri.ts:785 | . | src-tauri | src-tauri/src/codex/mod.rs::skills_list | src-tauri/src/codex/mod.rs:793 | src-tauri/src/lib.rs:277 |
| tauri_ipc | codex-monitor | INVOKE | apps_list | codex-monitor | src/services/tauri.ts:794 | . | src-tauri | src-tauri/src/codex/mod.rs::apps_list | src-tauri/src/codex/mod.rs:812 | src-tauri/src/lib.rs:278 |
| tauri_ipc | codex-monitor | INVOKE | prompts_list | codex-monitor | src/services/tauri.ts:798 | . | src-tauri | src-tauri/src/prompts.rs::prompts_list | src-tauri/src/prompts.rs:7 | src-tauri/src/lib.rs:279 |
| tauri_ipc | codex-monitor | INVOKE | prompts_workspace_dir | codex-monitor | src/services/tauri.ts:802 | . | src-tauri | src-tauri/src/prompts.rs::prompts_workspace_dir | src-tauri/src/prompts.rs:15 | src-tauri/src/lib.rs:284 |
| tauri_ipc | codex-monitor | INVOKE | prompts_global_dir | codex-monitor | src/services/tauri.ts:806 | . | src-tauri | src-tauri/src/prompts.rs::prompts_global_dir | src-tauri/src/prompts.rs:24 | src-tauri/src/lib.rs:285 |
| tauri_ipc | codex-monitor | INVOKE | prompts_create | codex-monitor | src/services/tauri.ts:819 | . | src-tauri | src-tauri/src/prompts.rs::prompts_create | src-tauri/src/prompts.rs:32 | src-tauri/src/lib.rs:280 |
| tauri_ipc | codex-monitor | INVOKE | prompts_update | codex-monitor | src/services/tauri.ts:839 | . | src-tauri | src-tauri/src/prompts.rs::prompts_update | src-tauri/src/prompts.rs:55 | src-tauri/src/lib.rs:281 |
| tauri_ipc | codex-monitor | INVOKE | prompts_delete | codex-monitor | src/services/tauri.ts:850 | . | src-tauri | src-tauri/src/prompts.rs::prompts_delete | src-tauri/src/prompts.rs:78 | src-tauri/src/lib.rs:282 |
| tauri_ipc | codex-monitor | INVOKE | prompts_move | codex-monitor | src/services/tauri.ts:857 | . | src-tauri | src-tauri/src/prompts.rs::prompts_move | src-tauri/src/prompts.rs:88 | src-tauri/src/lib.rs:283 |
| tauri_ipc | codex-monitor | INVOKE | get_app_settings | codex-monitor | src/services/tauri.ts:865 | . | src-tauri | src-tauri/src/settings/mod.rs::get_app_settings | src-tauri/src/settings/mod.rs:11 | src-tauri/src/lib.rs:183 |
| tauri_ipc | codex-monitor | INVOKE | is_mobile_runtime | codex-monitor | src/services/tauri.ts:869 | . | src-tauri | src-tauri/src/lib.rs::is_mobile_runtime | src-tauri/src/lib.rs:65 | src-tauri/src/lib.rs:307 |
| tauri_ipc | codex-monitor | INVOKE | update_app_settings | codex-monitor | src/services/tauri.ts:873 | . | src-tauri | src-tauri/src/settings/mod.rs::update_app_settings | src-tauri/src/settings/mod.rs:21 | src-tauri/src/lib.rs:184 |
| tauri_ipc | codex-monitor | INVOKE | tailscale_status | codex-monitor | src/services/tauri.ts:877 | . | src-tauri | src-tauri/src/tailscale/mod.rs::tailscale_status | src-tauri/src/tailscale/mod.rs:419 | src-tauri/src/lib.rs:302 |
| tauri_ipc | codex-monitor | INVOKE | tailscale_daemon_command_preview | codex-monitor | src/services/tauri.ts:881 | . | src-tauri | src-tauri/src/tailscale/mod.rs::tailscale_daemon_command_preview | src-tauri/src/tailscale/mod.rs:660 | src-tauri/src/lib.rs:303 |
| tauri_ipc | codex-monitor | INVOKE | tailscale_daemon_start | codex-monitor | src/services/tauri.ts:885 | . | src-tauri | src-tauri/src/tailscale/mod.rs::tailscale_daemon_start | src-tauri/src/tailscale/mod.rs:667 | src-tauri/src/lib.rs:304 |
| tauri_ipc | codex-monitor | INVOKE | tailscale_daemon_stop | codex-monitor | src/services/tauri.ts:889 | . | src-tauri | src-tauri/src/tailscale/mod.rs::tailscale_daemon_stop | src-tauri/src/tailscale/mod.rs:674 | src-tauri/src/lib.rs:305 |
| tauri_ipc | codex-monitor | INVOKE | tailscale_daemon_status | codex-monitor | src/services/tauri.ts:893 | . | src-tauri | src-tauri/src/tailscale/mod.rs::tailscale_daemon_status | src-tauri/src/tailscale/mod.rs:681 | src-tauri/src/lib.rs:306 |
| tauri_ipc | codex-monitor | INVOKE | menu_set_accelerators | codex-monitor | src/services/tauri.ts:904 | . | src-tauri | src-tauri/src/menu.rs::menu_set_accelerators | src-tauri/src/menu.rs:50 | src-tauri/src/lib.rs:191 |
| tauri_ipc | codex-monitor | INVOKE | codex_doctor | codex-monitor | src/services/tauri.ts:911 | . | src-tauri | src-tauri/src/codex/mod.rs::codex_doctor | src-tauri/src/codex/mod.rs:55 | src-tauri/src/lib.rs:194 |
| tauri_ipc | codex-monitor | INVOKE | codex_update | codex-monitor | src/services/tauri.ts:918 | . | src-tauri | src-tauri/src/codex/mod.rs::codex_update | src-tauri/src/codex/mod.rs:65 | src-tauri/src/lib.rs:195 |
| tauri_ipc | codex-monitor | INVOKE | list_workspace_files | codex-monitor | src/services/tauri.ts:922 | . | src-tauri | src-tauri/src/workspaces/commands.rs::list_workspace_files | src-tauri/src/workspaces/commands.rs:619 | src-tauri/src/lib.rs:256 |
| tauri_ipc | codex-monitor | INVOKE | read_workspace_file | codex-monitor | src/services/tauri.ts:929 | . | src-tauri | src-tauri/src/workspaces/commands.rs::read_workspace_file | src-tauri/src/workspaces/commands.rs:46 | src-tauri/src/lib.rs:257 |
| tauri_ipc | codex-monitor | INVOKE | list_git_branches | codex-monitor | src/services/tauri.ts:944 | . | src-tauri | src-tauri/src/git/mod.rs::list_git_branches | src-tauri/src/git/mod.rs:557 | src-tauri/src/lib.rs:260 |
| tauri_ipc | codex-monitor | INVOKE | checkout_git_branch | codex-monitor | src/services/tauri.ts:948 | . | src-tauri | src-tauri/src/git/mod.rs::checkout_git_branch | src-tauri/src/git/mod.rs:575 | src-tauri/src/lib.rs:261 |
| tauri_ipc | codex-monitor | INVOKE | create_git_branch | codex-monitor | src/services/tauri.ts:952 | . | src-tauri | src-tauri/src/git/mod.rs::create_git_branch | src-tauri/src/git/mod.rs:595 | src-tauri/src/lib.rs:262 |
| tauri_ipc | codex-monitor | INVOKE | dictation_model_status | codex-monitor | src/services/tauri.ts:962 | . | src-tauri | src-tauri/src/dictation/real.rs::dictation_model_status | src-tauri/src/dictation/real.rs:370 | src-tauri/src/lib.rs:290 |
| tauri_ipc | codex-monitor | INVOKE | dictation_download_model | codex-monitor | src/services/tauri.ts:971 | . | src-tauri | src-tauri/src/dictation/real.rs::dictation_download_model | src-tauri/src/dictation/real.rs:380 | src-tauri/src/lib.rs:291 |
| tauri_ipc | codex-monitor | INVOKE | dictation_cancel_download | codex-monitor | src/services/tauri.ts:980 | . | src-tauri | src-tauri/src/dictation/real.rs::dictation_cancel_download | src-tauri/src/dictation/real.rs:685 | src-tauri/src/lib.rs:292 |
| tauri_ipc | codex-monitor | INVOKE | dictation_remove_model | codex-monitor | src/services/tauri.ts:989 | . | src-tauri | src-tauri/src/dictation/real.rs::dictation_remove_model | src-tauri/src/dictation/real.rs:710 | src-tauri/src/lib.rs:293 |
| tauri_ipc | codex-monitor | INVOKE | dictation_start | codex-monitor | src/services/tauri.ts:998 | . | src-tauri | src-tauri/src/dictation/real.rs::dictation_start | src-tauri/src/dictation/real.rs:740 | src-tauri/src/lib.rs:294 |
| tauri_ipc | codex-monitor | INVOKE | dictation_request_permission | codex-monitor | src/services/tauri.ts:1002 | . | src-tauri | src-tauri/src/dictation/real.rs::dictation_request_permission | src-tauri/src/dictation/real.rs:864 | src-tauri/src/lib.rs:295 |
| tauri_ipc | codex-monitor | INVOKE | dictation_stop | codex-monitor | src/services/tauri.ts:1006 | . | src-tauri | src-tauri/src/dictation/real.rs::dictation_stop | src-tauri/src/dictation/real.rs:869 | src-tauri/src/lib.rs:296 |
| tauri_ipc | codex-monitor | INVOKE | dictation_cancel | codex-monitor | src/services/tauri.ts:1010 | . | src-tauri | src-tauri/src/dictation/real.rs::dictation_cancel | src-tauri/src/dictation/real.rs:1047 | src-tauri/src/lib.rs:297 |
| tauri_ipc | codex-monitor | INVOKE | terminal_open | codex-monitor | src/services/tauri.ts:1019 | . | src-tauri | src-tauri/src/terminal.rs::terminal_open | src-tauri/src/terminal.rs:199 | src-tauri/src/lib.rs:286 |
| tauri_ipc | codex-monitor | INVOKE | terminal_write | codex-monitor | src/services/tauri.ts:1027 | . | src-tauri | src-tauri/src/terminal.rs::terminal_write | src-tauri/src/terminal.rs:290 | src-tauri/src/lib.rs:287 |
| tauri_ipc | codex-monitor | INVOKE | terminal_resize | codex-monitor | src/services/tauri.ts:1036 | . | src-tauri | src-tauri/src/terminal.rs::terminal_resize | src-tauri/src/terminal.rs:322 | src-tauri/src/lib.rs:288 |
| tauri_ipc | codex-monitor | INVOKE | terminal_close | codex-monitor | src/services/tauri.ts:1043 | . | src-tauri | src-tauri/src/terminal.rs::terminal_close | src-tauri/src/terminal.rs:356 | src-tauri/src/lib.rs:289 |
| tauri_ipc | codex-monitor | INVOKE | list_threads | codex-monitor | src/services/tauri.ts:1052 | . | src-tauri | src-tauri/src/codex/mod.rs::list_threads | src-tauri/src/codex/mod.rs:230 | src-tauri/src/lib.rs:226 |
| tauri_ipc | codex-monitor | INVOKE | list_mcp_server_status | codex-monitor | src/services/tauri.ts:1060 | . | src-tauri | src-tauri/src/codex/mod.rs::list_mcp_server_status | src-tauri/src/codex/mod.rs:257 | src-tauri/src/lib.rs:227 |
| tauri_ipc | codex-monitor | INVOKE | resume_thread | codex-monitor | src/services/tauri.ts:1064 | . | src-tauri | src-tauri/src/codex/mod.rs::resume_thread | src-tauri/src/codex/mod.rs:94 | src-tauri/src/lib.rs:221 |
| tauri_ipc | codex-monitor | INVOKE | read_thread | codex-monitor | src/services/tauri.ts:1068 | . | src-tauri | src-tauri/src/codex/mod.rs::read_thread | src-tauri/src/codex/mod.rs:114 | src-tauri/src/lib.rs:222 |
| tauri_ipc | codex-monitor | INVOKE | thread_live_subscribe | codex-monitor | src/services/tauri.ts:1072 | . | src-tauri | src-tauri/src/codex/mod.rs::thread_live_subscribe | src-tauri/src/codex/mod.rs:134 | src-tauri/src/lib.rs:223 |
| tauri_ipc | codex-monitor | INVOKE | thread_live_unsubscribe | codex-monitor | src/services/tauri.ts:1076 | . | src-tauri | src-tauri/src/codex/mod.rs::thread_live_unsubscribe | src-tauri/src/codex/mod.rs:174 | src-tauri/src/lib.rs:224 |
| tauri_ipc | codex-monitor | INVOKE | archive_thread | codex-monitor | src/services/tauri.ts:1080 | . | src-tauri | src-tauri/src/codex/mod.rs::archive_thread | src-tauri/src/codex/mod.rs:278 | src-tauri/src/lib.rs:228 |
| tauri_ipc | codex-monitor | INVOKE | set_thread_name | codex-monitor | src/services/tauri.ts:1088 | . | src-tauri | src-tauri/src/codex/mod.rs::set_thread_name | src-tauri/src/codex/mod.rs:318 | src-tauri/src/lib.rs:230 |
| tauri_ipc | codex-monitor | INVOKE | set_tray_recent_threads | codex-monitor | src/services/tauri.ts:1092 | . | src-tauri | src-tauri/src/tray.rs::set_tray_recent_threads | src-tauri/src/tray.rs:67 | src-tauri/src/lib.rs:192 |
| tauri_ipc | codex-monitor | INVOKE | set_tray_session_usage | codex-monitor | src/services/tauri.ts:1096 | . | src-tauri | src-tauri/src/tray.rs::set_tray_session_usage | src-tauri/src/tray.rs:91 | src-tauri/src/lib.rs:193 |
| tauri_ipc | codex-monitor | INVOKE | generate_commit_message | codex-monitor | src/services/tauri.ts:1103 | . | src-tauri | src-tauri/src/codex/mod.rs::generate_commit_message | src-tauri/src/codex/mod.rs:891 | src-tauri/src/lib.rs:218 |
| tauri_ipc | codex-monitor | INVOKE | generate_agent_description | codex-monitor | src/services/tauri.ts:1115 | . | src-tauri | src-tauri/src/codex/mod.rs::generate_agent_description | src-tauri/src/codex/mod.rs:985 | src-tauri/src/lib.rs:220 |
| tauri_ipc | codex-monitor | INVOKE | app_build_type | codex-monitor | src/services/tauri.ts:1121 | . | src-tauri | src-tauri/src/notifications.rs::app_build_type | src-tauri/src/notifications.rs:10 | src-tauri/src/lib.rs:300 |
| tauri_ipc | codex-monitor | INVOKE | is_macos_debug_build | codex-monitor | src/services/tauri.ts:1136 | . | src-tauri | src-tauri/src/notifications.rs::is_macos_debug_build | src-tauri/src/notifications.rs:5 | src-tauri/src/lib.rs:299 |
| tauri_ipc | codex-monitor | INVOKE | send_notification_fallback | codex-monitor | src/services/tauri.ts:1141 | . | src-tauri | src-tauri/src/notifications.rs::send_notification_fallback | src-tauri/src/notifications.rs:28 | src-tauri/src/lib.rs:301 |
| daemon_rpc | codex-monitor | RPC | start_thread | codex-monitor | src-tauri/src/codex/mod.rs:81 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:33 |  |
| daemon_rpc | codex-monitor | RPC | resume_thread | codex-monitor | src-tauri/src/codex/mod.rs:101 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:40 |  |
| daemon_rpc | codex-monitor | RPC | read_thread | codex-monitor | src-tauri/src/codex/mod.rs:121 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:51 |  |
| daemon_rpc | codex-monitor | RPC | thread_live_subscribe | codex-monitor | src-tauri/src/codex/mod.rs:141 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:62 |  |
| daemon_rpc | codex-monitor | RPC | thread_live_unsubscribe | codex-monitor | src-tauri/src/codex/mod.rs:181 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:73 |  |
| daemon_rpc | codex-monitor | RPC | fork_thread | codex-monitor | src-tauri/src/codex/mod.rs:217 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:84 |  |
| daemon_rpc | codex-monitor | RPC | list_threads | codex-monitor | src-tauri/src/codex/mod.rs:239 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:95 |  |
| daemon_rpc | codex-monitor | RPC | list_mcp_server_status | codex-monitor | src-tauri/src/codex/mod.rs:265 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:109 |  |
| daemon_rpc | codex-monitor | RPC | archive_thread | codex-monitor | src-tauri/src/codex/mod.rs:285 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:122 |  |
| daemon_rpc | codex-monitor | RPC | compact_thread | codex-monitor | src-tauri/src/codex/mod.rs:305 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:133 |  |
| daemon_rpc | codex-monitor | RPC | set_thread_name | codex-monitor | src-tauri/src/codex/mod.rs:326 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:144 |  |
| daemon_rpc | codex-monitor | RPC | send_user_message | codex-monitor | src-tauri/src/codex/mod.rs:375 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:159 |  |
| daemon_rpc | codex-monitor | RPC | turn_steer | codex-monitor | src-tauri/src/codex/mod.rs:419 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:212 |  |
| daemon_rpc | codex-monitor | RPC | collaboration_mode_list | codex-monitor | src-tauri/src/codex/mod.rs:454 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:283 |  |
| daemon_rpc | codex-monitor | RPC | turn_interrupt | codex-monitor | src-tauri/src/codex/mod.rs:475 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:197 |  |
| daemon_rpc | codex-monitor | RPC | start_review | codex-monitor | src-tauri/src/codex/mod.rs:497 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:238 |  |
| daemon_rpc | codex-monitor | RPC | model_list | codex-monitor | src-tauri/src/codex/mod.rs:528 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:263 |  |
| daemon_rpc | codex-monitor | RPC | experimental_feature_list | codex-monitor | src-tauri/src/codex/mod.rs:549 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:270 |  |
| daemon_rpc | codex-monitor | RPC | set_codex_feature_flag | codex-monitor | src-tauri/src/codex/mod.rs:573 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:290 |  |
| daemon_rpc | codex-monitor | RPC | get_agents_settings | codex-monitor | src-tauri/src/codex/mod.rs:596 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:306 |  |
| daemon_rpc | codex-monitor | RPC | set_agents_core_settings | codex-monitor | src-tauri/src/codex/mod.rs:610 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:312 |  |
| daemon_rpc | codex-monitor | RPC | create_agent | codex-monitor | src-tauri/src/codex/mod.rs:631 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:324 |  |
| daemon_rpc | codex-monitor | RPC | update_agent | codex-monitor | src-tauri/src/codex/mod.rs:647 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:336 |  |
| daemon_rpc | codex-monitor | RPC | delete_agent | codex-monitor | src-tauri/src/codex/mod.rs:663 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:348 |  |
| daemon_rpc | codex-monitor | RPC | read_agent_config_toml | codex-monitor | src-tauri/src/codex/mod.rs:678 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:360 |  |
| daemon_rpc | codex-monitor | RPC | write_agent_config_toml | codex-monitor | src-tauri/src/codex/mod.rs:699 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:372 |  |
| daemon_rpc | codex-monitor | RPC | account_rate_limits | codex-monitor | src-tauri/src/codex/mod.rs:722 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:388 |  |
| daemon_rpc | codex-monitor | RPC | account_read | codex-monitor | src-tauri/src/codex/mod.rs:741 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:395 |  |
| daemon_rpc | codex-monitor | RPC | codex_login | codex-monitor | src-tauri/src/codex/mod.rs:760 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:402 |  |
| daemon_rpc | codex-monitor | RPC | codex_login_cancel | codex-monitor | src-tauri/src/codex/mod.rs:779 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:409 |  |
| daemon_rpc | codex-monitor | RPC | skills_list | codex-monitor | src-tauri/src/codex/mod.rs:799 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:416 |  |
| daemon_rpc | codex-monitor | RPC | apps_list | codex-monitor | src-tauri/src/codex/mod.rs:821 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:423 |  |
| daemon_rpc | codex-monitor | RPC | respond_to_server_request | codex-monitor | src-tauri/src/codex/mod.rs:847 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:437 |  |
| daemon_rpc | codex-monitor | RPC | get_config_model | codex-monitor | src-tauri/src/codex/mod.rs:877 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:26 |  |
| daemon_rpc | codex-monitor | RPC | generate_commit_message | codex-monitor | src-tauri/src/codex/mod.rs:898 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:184 |  |
| daemon_rpc | codex-monitor | RPC | generate_run_metadata | codex-monitor | src-tauri/src/codex/mod.rs:951 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:481 |  |
| daemon_rpc | codex-monitor | RPC | generate_agent_description | codex-monitor | src-tauri/src/codex/mod.rs:992 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/codex.rs:492 |  |
| daemon_rpc | codex-monitor | RPC | local_usage_snapshot | codex-monitor | src-tauri/src/local_usage.rs:17 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:266 |  |
| daemon_rpc | codex-monitor | RPC | read_workspace_file | codex-monitor | src-tauri/src/workspaces/commands.rs:54 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:184 |  |
| daemon_rpc | codex-monitor | RPC | list_workspaces | codex-monitor | src-tauri/src/workspaces/commands.rs:79 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:71 |  |
| daemon_rpc | codex-monitor | RPC | set_workspace_runtime_codex_args | codex-monitor | src-tauri/src/workspaces/commands.rs:104 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:125 |  |
| daemon_rpc | codex-monitor | RPC | is_workspace_path_dir | codex-monitor | src-tauri/src/workspaces/commands.rs:133 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:72 |  |
| daemon_rpc | codex-monitor | RPC | add_workspace | codex-monitor | src-tauri/src/workspaces/commands.rs:154 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:78 |  |
| daemon_rpc | codex-monitor | RPC | add_workspace_from_git_url | codex-monitor | src-tauri/src/workspaces/commands.rs:192 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:85 |  |
| daemon_rpc | codex-monitor | RPC | add_worktree | codex-monitor | src-tauri/src/workspaces/commands.rs:257 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:98 |  |
| daemon_rpc | codex-monitor | RPC | worktree_setup_status | codex-monitor | src-tauri/src/workspaces/commands.rs:310 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:111 |  |
| daemon_rpc | codex-monitor | RPC | worktree_setup_mark_ran | codex-monitor | src-tauri/src/workspaces/commands.rs:335 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:115 |  |
| daemon_rpc | codex-monitor | RPC | remove_workspace | codex-monitor | src-tauri/src/workspaces/commands.rs:360 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:137 |  |
| daemon_rpc | codex-monitor | RPC | remove_worktree | codex-monitor | src-tauri/src/workspaces/commands.rs:399 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:141 |  |
| daemon_rpc | codex-monitor | RPC | rename_worktree | codex-monitor | src-tauri/src/workspaces/commands.rs:437 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:145 |  |
| daemon_rpc | codex-monitor | RPC | rename_worktree_upstream | codex-monitor | src-tauri/src/workspaces/commands.rs:498 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:156 |  |
| daemon_rpc | codex-monitor | RPC | update_workspace_settings | codex-monitor | src-tauri/src/workspaces/commands.rs:561 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:168 |  |
| daemon_rpc | codex-monitor | RPC | connect_workspace | codex-monitor | src-tauri/src/workspaces/commands.rs:596 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:119 |  |
| daemon_rpc | codex-monitor | RPC | list_workspace_files | codex-monitor | src-tauri/src/workspaces/commands.rs:626 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:180 |  |
| daemon_rpc | codex-monitor | RPC | file_read | codex-monitor | src-tauri/src/files/mod.rs:24 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:203 |  |
| daemon_rpc | codex-monitor | RPC | file_write | codex-monitor | src-tauri/src/files/mod.rs:46 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/workspace.rs:217 |  |
| daemon_rpc | codex-monitor | RPC | get_git_status | codex-monitor | src-tauri/src/git/mod.rs:93 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:45 |  |
| daemon_rpc | codex-monitor | RPC | init_git_repo | codex-monitor | src-tauri/src/git/mod.rs:115 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:49 |  |
| daemon_rpc | codex-monitor | RPC | create_github_repo | codex-monitor | src-tauri/src/git/mod.rs:145 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:58 |  |
| daemon_rpc | codex-monitor | RPC | stage_git_file | codex-monitor | src-tauri/src/git/mod.rs:166 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:97 |  |
| daemon_rpc | codex-monitor | RPC | stage_git_all | codex-monitor | src-tauri/src/git/mod.rs:184 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:101 |  |
| daemon_rpc | codex-monitor | RPC | unstage_git_file | codex-monitor | src-tauri/src/git/mod.rs:204 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:105 |  |
| daemon_rpc | codex-monitor | RPC | revert_git_file | codex-monitor | src-tauri/src/git/mod.rs:224 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:109 |  |
| daemon_rpc | codex-monitor | RPC | revert_git_all | codex-monitor | src-tauri/src/git/mod.rs:242 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:113 |  |
| daemon_rpc | codex-monitor | RPC | commit_git | codex-monitor | src-tauri/src/git/mod.rs:262 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:117 |  |
| daemon_rpc | codex-monitor | RPC | push_git | codex-monitor | src-tauri/src/git/mod.rs:280 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:121 |  |
| daemon_rpc | codex-monitor | RPC | pull_git | codex-monitor | src-tauri/src/git/mod.rs:298 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:125 |  |
| daemon_rpc | codex-monitor | RPC | fetch_git | codex-monitor | src-tauri/src/git/mod.rs:316 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:129 |  |
| daemon_rpc | codex-monitor | RPC | sync_git | codex-monitor | src-tauri/src/git/mod.rs:334 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:133 |  |
| daemon_rpc | codex-monitor | RPC | list_git_roots | codex-monitor | src-tauri/src/git/mod.rs:354 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:72 |  |
| daemon_rpc | codex-monitor | RPC | get_git_diffs | codex-monitor | src-tauri/src/git/mod.rs:386 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:77 |  |
| daemon_rpc | codex-monitor | RPC | get_git_log | codex-monitor | src-tauri/src/git/mod.rs:407 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:81 |  |
| daemon_rpc | codex-monitor | RPC | get_git_commit_diff | codex-monitor | src-tauri/src/git/mod.rs:428 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:86 |  |
| daemon_rpc | codex-monitor | RPC | get_git_remote | codex-monitor | src-tauri/src/git/mod.rs:448 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:93 |  |
| daemon_rpc | codex-monitor | RPC | get_github_issues | codex-monitor | src-tauri/src/git/mod.rs:467 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:137 |  |
| daemon_rpc | codex-monitor | RPC | get_github_pull_requests | codex-monitor | src-tauri/src/git/mod.rs:486 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:141 |  |
| daemon_rpc | codex-monitor | RPC | get_github_pull_request_diff | codex-monitor | src-tauri/src/git/mod.rs:507 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:145 |  |
| daemon_rpc | codex-monitor | RPC | get_github_pull_request_comments | codex-monitor | src-tauri/src/git/mod.rs:528 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:154 |  |
| daemon_rpc | codex-monitor | RPC | checkout_github_pull_request | codex-monitor | src-tauri/src/git/mod.rs:550 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:163 |  |
| daemon_rpc | codex-monitor | RPC | list_git_branches | codex-monitor | src-tauri/src/git/mod.rs:568 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:172 |  |
| daemon_rpc | codex-monitor | RPC | checkout_git_branch | codex-monitor | src-tauri/src/git/mod.rs:588 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:176 |  |
| daemon_rpc | codex-monitor | RPC | create_git_branch | codex-monitor | src-tauri/src/git/mod.rs:608 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/git.rs:180 |  |
| daemon_rpc | codex-monitor | RPC | auth | codex-monitor | src-tauri/src/remote_backend/mod.rs:219 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/transport.rs::handle_client | src-tauri/src/bin/codex_monitor_daemon/transport.rs:59 |  |
| daemon_rpc | codex-monitor | RPC | daemon_info | codex-monitor | src-tauri/src/tailscale/rpc_client.rs:150 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/daemon.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/daemon.rs:10 |  |
| daemon_rpc | codex-monitor | RPC | ping | codex-monitor | src-tauri/src/tailscale/rpc_client.rs:167 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/daemon.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/daemon.rs:9 |  |
| daemon_rpc | codex-monitor | RPC | auth | codex-monitor | src-tauri/src/tailscale/rpc_client.rs:193 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/transport.rs::handle_client | src-tauri/src/bin/codex_monitor_daemon/transport.rs:59 |  |
| daemon_rpc | codex-monitor | RPC | daemon_info | codex-monitor | src-tauri/src/bin/codex_monitor_daemonctl.rs:565 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/daemon.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/daemon.rs:10 |  |
| daemon_rpc | codex-monitor | RPC | ping | codex-monitor | src-tauri/src/bin/codex_monitor_daemonctl.rs:582 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/daemon.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/daemon.rs:9 |  |
| daemon_rpc | codex-monitor | RPC | auth | codex-monitor | src-tauri/src/bin/codex_monitor_daemonctl.rs:611 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/transport.rs::handle_client | src-tauri/src/bin/codex_monitor_daemon/transport.rs:59 |  |
| daemon_rpc | codex-monitor | RPC | daemon_shutdown | codex-monitor | src-tauri/src/tailscale/rpc_client.rs:274 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/daemon.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/daemon.rs:11 |  |
| daemon_rpc | codex-monitor | RPC | daemon_shutdown | codex-monitor | src-tauri/src/bin/codex_monitor_daemonctl.rs:689 | src-tauri | src-tauri | src-tauri/src/bin/codex_monitor_daemon/rpc/daemon.rs::try_handle | src-tauri/src/bin/codex_monitor_daemon/rpc/daemon.rs:11 |  |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| openai | spawns codex app-server subprocess per workspace and exchanges JSON-RPC messages over stdio | src-tauri/src/backend/app_server.rs:763 |
| openai | initiates ChatGPT/OpenAI OAuth login via account/login/start JSON-RPC | src-tauri/src/shared/codex_core.rs:681 |
| openai | opens the OpenAI OAuth authorization URL in the system browser | src/features/app/hooks/useAccountSwitching.ts:172 |
| github | runs gh pr checkout to check out a GitHub pull request | src-tauri/src/shared/git_ui_core/github.rs:152 |
| github | runs gh issue list to fetch open GitHub issues | src-tauri/src/shared/git_ui_core/github.rs:178 |
| github | runs gh pr list to fetch open GitHub pull requests | src-tauri/src/shared/git_ui_core/github.rs:235 |
| github | runs gh pr diff to fetch pull request diff | src-tauri/src/shared/git_ui_core/github.rs:298 |
| github | runs gh pr view to fetch pull request comments | src-tauri/src/shared/git_ui_core/github.rs:337 |
| github | runs gh repo create to initialize a GitHub remote repository | src-tauri/src/shared/git_ui_core/commands.rs:46 |
| github | checks Tauri updater endpoint https://github.com/Dimillian/CodexMonitor/releases/latest/download/latest.json | src/features/update/hooks/useUpdater.ts:102 |
| github | fetches release notes JSON from https://api.github.com/repos/Dimillian/CodexMonitor/releases/tags/<tag> | src/features/update/utils/postUpdateRelease.ts:100 |
| github | fetches published releases from https://api.github.com/repos/Dimillian/CodexMonitor/releases?per_page=50 | docs/changelog.html:255 |
| huggingface | downloads Whisper GGML model binaries from https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-*.bin | src-tauri/src/dictation/real.rs:504 |
| sentry | initializes @sentry/react error reporting and sends app_open metric | src/main.tsx:11 |
| sentry | reports external app launch failures via Sentry.captureException | src/features/app/components/OpenAppMenu.tsx:94 |
| sentry | reports file link opener failures via Sentry.captureException | src/features/messages/hooks/useFileLinkOpener.ts:103 |
| sentry | records prompt_sent usage metric via Sentry.metrics.count | src/features/threads/hooks/useThreadMessaging.ts:181 |
| sentry | records thread_switched usage metric via Sentry.metrics.count | src/features/threads/hooks/useThreads.ts:819 |
| sentry | records agent_created usage metric via Sentry.metrics.count | src/features/app/hooks/useWorkspaceActions.ts:148 |
| sentry | records workspace_added usage metric via Sentry.metrics.count | src/features/workspaces/hooks/useWorkspaceCrud.ts:138 |
| sentry | records workspace_switched usage metric via Sentry.metrics.count | src/features/workspaces/hooks/useWorkspaceSelection.ts:52 |
| sentry | records worktree_agent_created usage metric via Sentry.metrics.count | src/features/workspaces/hooks/useWorktreeOps.ts:67 |
| sentry | records clone_agent_created usage metric via Sentry.metrics.count | src/features/workspaces/hooks/useWorktreeOps.ts:113 |
| tailscale | invokes local tailscale CLI to detect tailnet status and DNS hostname | src-tauri/src/tailscale/mod.rs:40 |
| tailscale | connects over TCP (LAN or Tailscale tailnet) to remote codex_monitor_daemon port 4732 | src-tauri/src/remote_backend/tcp_transport.rs:15 |
| npm | runs brew upgrade to upgrade Codex CLI when installed via Homebrew | src-tauri/src/shared/codex_update_core.rs:68 |
| npm | runs npm install -g @openai/codex@latest to upgrade Codex CLI | src-tauri/src/shared/codex_update_core.rs:128 |
| External editors and apps | launches local editor, terminal, or Finder on a workspace path | src-tauri/src/shared/workspaces_core/io.rs:252 |
| Google Fonts | loads DM Sans and Space Grotesk CSS stylesheets | docs/index.html:29 |
| app-store | submits signed macOS CodexMonitor.zip for Apple notarization via xcrun notarytool | .github/workflows/release.yml:112 |
| github | creates a GitHub Release and uploads signed desktop bundles and latest.json | .github/workflows/release.yml:587 |
| app-store | uploads iOS IPA and submits TestFlight beta review via asc CLI | scripts/release_testflight_ios.sh:275 |

## 12. Stores

| store | kind | declared_in | node_type | reads | writes |
| --- | --- | --- | --- | --- | --- |
| app_data/workspaces.json | JSON file in Tauri app_data_dir (or daemon data_dir) | src-tauri/src/state.rs:52, src-tauri/src/bin/codex_monitor_daemon.rs:173 | filesystem | src-tauri/src/storage.rs::read_workspaces, src-tauri/src/state.rs:54, src-tauri/src/bin/codex_monitor_daemon.rs:173 | src-tauri/src/storage.rs::write_workspaces, src-tauri/src/shared/workspaces_core/crud_persistence.rs:79, src-tauri/src/shared/workspaces_core/worktree.rs:243 |
| app_data/settings.json | JSON file in Tauri app_data_dir (shared with daemon and daemonctl) | src-tauri/src/state.rs:53, src-tauri/src/bin/codex_monitor_daemon.rs:174, src-tauri/src/bin/codex_monitor_daemonctl.rs:91 | filesystem | src-tauri/src/storage.rs::read_settings, src-tauri/src/state.rs:55, src-tauri/src/bin/codex_monitor_daemon.rs:174, src-tauri/src/bin/codex_monitor_daemonctl.rs:91 | src-tauri/src/storage.rs::write_settings, src-tauri/src/shared/settings_core.rs:56 |
| app_data/worktrees | default directory of managed Git worktrees under app_data/worktrees/<parent_id> | src-tauri/src/shared/workspaces_core/worktree.rs:149 | filesystem | src-tauri/src/shared/workspaces_core/worktree.rs:303 | src-tauri/src/shared/workspaces_core/worktree.rs:152, src-tauri/src/shared/workspaces_core/worktree.rs:163, src-tauri/src/shared/workspaces_core/worktree.rs:308 |
| app_data/dictation | directory of downloaded Whisper GGML binary models | src-tauri/src/dictation/real.rs:237 | filesystem | src-tauri/src/dictation/real.rs:954 | src-tauri/src/dictation/real.rs:537 |
| app_data/workspaces/prompts | per-workspace Markdown prompt files under app_data/workspaces/<id>/prompts | src-tauri/src/shared/prompts_core.rs:60 | filesystem | src-tauri/src/shared/prompts_core.rs:69 | src-tauri/src/shared/prompts_core.rs:366 |
| codex_home/config.toml | Codex CLI TOML configuration (~/.codex/config.toml or CODEX_HOME/config.toml) | src-tauri/src/codex/config.rs:84, src-tauri/src/files/policy.rs:45 | filesystem | src-tauri/src/shared/agents_config_core.rs:92, src-tauri/src/files/ops.rs::read_with_policy, src-tauri/src/shared/settings_core.rs:20, src-tauri/src/codex/config.rs::read_collaboration_modes_enabled | src-tauri/src/files/ops.rs::write_with_policy, src-tauri/src/shared/agents_config_core.rs:797, src-tauri/src/shared/settings_core.rs:51, src-tauri/src/codex/config.rs::write_collaboration_modes_enabled |
| codex_home/auth.json | Codex CLI OAuth token cache (~/.codex/auth.json) read for JWT email/plan fallback | src-tauri/src/shared/account.rs:65 | filesystem | src-tauri/src/shared/account.rs::read_auth_account |  |
| codex_home/agents | managed multi-agent TOML definition files under CODEX_HOME/agents | src-tauri/src/shared/agents_config_core.rs:16 | filesystem | src-tauri/src/shared/agents_config_core.rs:96 | src-tauri/src/shared/agents_config_core.rs:157, src-tauri/src/shared/agents_config_core.rs:379 |
| codex_home/prompts | global Markdown prompt files under CODEX_HOME/prompts | src-tauri/src/shared/prompts_core.rs:38 | filesystem | src-tauri/src/shared/prompts_core.rs:70 | src-tauri/src/shared/prompts_core.rs:366 |
| codex_home/rules/default.rules | Codex command-prefix allow rules file with lockfile | src-tauri/src/rules.rs:11 | filesystem | src-tauri/src/rules.rs:24 | src-tauri/src/rules.rs:44 |
| codex_home/sessions | Codex session JSONL logs scanned for local token and agent-time usage analytics | src-tauri/src/shared/local_usage_core.rs:49 | filesystem | src-tauri/src/shared/local_usage_core.rs:95 |  |
| workspace/AGENTS.md | workspace or global AGENTS.md instructions file | src-tauri/src/files/policy.rs:31, src-tauri/src/files/policy.rs:38 | filesystem | src-tauri/src/files/ops.rs::read_with_policy | src-tauri/src/files/ops.rs::write_with_policy, src-tauri/src/files/io.rs:135 |
| localStorage/threadState | browser localStorage keys for thread custom names, pins, activity, codex params, and detached review links | src/features/threads/utils/threadStorage.ts:3, src/features/threads/utils/threadStorage.ts:4, src/features/threads/utils/threadStorage.ts:5, src/features/threads/utils/threadStorage.ts:6, src/features/threads/utils/threadStorage.ts:7 | database | src/features/threads/utils/threadStorage.ts:44, src/features/threads/utils/threadStorage.ts:77, src/features/threads/utils/threadStorage.ts:114, src/features/threads/utils/threadStorage.ts:154, src/features/threads/utils/threadStorage.ts:187 | src/features/threads/utils/threadStorage.ts:63, src/features/threads/utils/threadStorage.ts:96, src/features/threads/utils/threadStorage.ts:136, src/features/threads/utils/threadStorage.ts:173, src/features/threads/utils/threadStorage.ts:206 |
| localStorage/layoutAndPreferences | browser localStorage keys for panel sizes, sidebar toggles, collapsed groups, sort order, transparency, open-in app, prompt history, and remote paths | src/features/layout/hooks/useResizablePanels.ts:4, src/features/app/constants.ts:8, src/features/app/components/Sidebar.tsx:43, src/features/app/hooks/useThreadListSortKey.ts:4, src/features/layout/hooks/useTransparencyPreference.ts:3 | database | src/features/layout/hooks/useResizablePanels.ts:69, src/features/app/hooks/useCollapsedGroups.ts:8, src/features/app/hooks/useThreadListSortKey.ts:11, src/features/layout/hooks/useTransparencyPreference.ts:5, src/features/composer/hooks/usePromptHistory.ts:16 | src/features/layout/hooks/useResizablePanels.ts:142, src/features/app/hooks/useCollapsedGroups.ts:28, src/features/app/hooks/useThreadListSortKey.ts:40, src/features/layout/hooks/useTransparencyPreference.ts:10, src/features/app/components/OpenAppMenu.tsx:173, src/features/composer/hooks/usePromptHistory.ts:41 |
| localStorage/codexmonitor.pendingPostUpdateVersion | browser localStorage key tracking pending post-update release notes version across relaunch | src/features/update/utils/postUpdateRelease.ts:1 | database | src/features/update/utils/postUpdateRelease.ts:61 | src/features/update/utils/postUpdateRelease.ts:47, src/features/update/utils/postUpdateRelease.ts:77 |
| localStorage/open-workspace-app | browser localStorage keys for thread custom names, pins, activity, codex params, and detached review links | src/features/threads/utils/threadStorage.ts:63 | database |  |  |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| src/main.tsx:8 | VITE_SENTRY_DSN | src/main.tsx:8 |
| vite.config.ts:8 | TAURI_DEV_HOST | vite.config.ts:8 |
| src-tauri/src/codex/home.rs:14 | CODEX_HOME | src-tauri/src/codex/home.rs:14, src-tauri/src/codex/home.rs:204 |
| src-tauri/src/bin/codex_monitor_daemon.rs:1511, src-tauri/src/bin/codex_monitor_daemonctl.rs:317 | CODEX_MONITOR_DAEMON_TOKEN | src-tauri/src/bin/codex_monitor_daemon.rs:1511, src-tauri/src/bin/codex_monitor_daemonctl.rs:317 |
| src-tauri/src/daemon_binary.rs:49 | CODEX_MONITOR_DAEMON_PATH | src-tauri/src/daemon_binary.rs:49 |
| package.json:13 | NO_STRIP | package.json:13 |
| .github/workflows/ci.yml:94, .github/workflows/release.yml:272, flake.nix:74, flake.nix:114, scripts/doctor.mjs:68 | LIBCLANG_PATH | .github/workflows/ci.yml:94, .github/workflows/release.yml:272, flake.nix:74, flake.nix:114 |
| .github/workflows/release.yml:19 | TAURI_SIGNING_PRIVATE_KEY_B64 | .github/workflows/release.yml:19, .github/workflows/release.yml:175, .github/workflows/release.yml:249 |
| .github/workflows/release.yml:18 | TAURI_SIGNING_PRIVATE_KEY_PASSWORD | .github/workflows/release.yml:18, .github/workflows/release.yml:174, .github/workflows/release.yml:248 |
| scripts/build_run_ios_device.sh:10 | APPLE_DEVELOPMENT_TEAM | scripts/build_run_ios_device.sh:10 |
| .github/workflows/release.yml:15, scripts/macos-fix-openssl.sh:5 | CODESIGN_IDENTITY | scripts/macos-fix-openssl.sh:5, .github/workflows/release.yml:102 |
| .github/workflows/release.yml:16 | NOTARY_PROFILE_NAME | .github/workflows/release.yml:75, .github/workflows/release.yml:113 |
| scripts/release_testflight_ios.sh:8, .testflight.local.env.example:1 | TESTFLIGHT_ENV_FILE | scripts/release_testflight_ios.sh:8 |
| vite.config.ts:30 | SOURCE_DATE_EPOCH | vite.config.ts:30 |
| vite.config.ts:18 | GIT_COMMIT | vite.config.ts:18 |
| vite.config.ts:42 | GIT_BRANCH | vite.config.ts:42 |
| src-tauri/src/lib.rs:82 | WEBKIT_DISABLE_DMABUF_RENDERER | src-tauri/src/lib.rs:82 |
| src-tauri/src/lib.rs:89 | WEBKIT_DISABLE_COMPOSITING_MODE | src-tauri/src/lib.rs:89 |
| src-tauri/src/lib.rs:74 | __NV_PRIME_RENDER_OFFLOAD | src-tauri/src/lib.rs:74 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | runner | scope | also_in | configured_in | before | needs | in_daodan | interactive | note | evidence | targets | from_docs | shell | env | port | port_in | surface | whole_system |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | codex-monitor@. |  |  | . | npm, run, test | ci | dichiarato | .github/workflows/ci.yml:45 | run: npm run test | Runs the 138 TypeScript/React Vitest unit and jsdom tests in CI. | vitest | unit | .codex/environments/environment.toml:14 | vite.config.ts:85 | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/ci.yml:43"}]` | `{"tools": [{"name": "node 20", "at": ".github/workflows/ci.yml:16"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | codex-monitor@. |  |  | . | vitest, run | project | dichiarato | package.json:24 | "test": "vitest run" | Runs the frontend Vitest test suite once without watch mode. | vitest | unit |  | vite.config.ts:85 | `[{"root": ".", "argv": ["npm", "install"], "declared_in": ".codex/environments/environment.toml:6"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | codex-monitor@. |  |  | . | vitest | project | dichiarato | package.json:25 | "test:watch": "vitest" | Runs Vitest in interactive watch mode for frontend development. | vitest | unit |  | vite.config.ts:85 |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |
| tests | codex-monitor@src-tauri |  |  | src-tauri | cargo, test | ci | dichiarato | .github/workflows/ci.yml:97 | run: cargo test | Runs the Rust unit and integration test suite across 35 Rust test files in src-tauri. | cargo test | unit |  |  |  | `{"tools": [{"name": "rust stable", "at": ".github/workflows/ci.yml:62"}, {"name": "cmake", "at": ".github/workflows/ci.yml:75"}, {"name": "llvm (Windows)", "at": ".github/workflows/ci.yml:90"}, {"name": "libwebkit2gtk-4.1-dev and libasound2-dev (Linux)", "at": ".github/workflows/ci.yml:82"}], "env": [{"name": "LIBCLANG_PATH", "at": ".github/workflows/ci.yml:94"}]}` | not measured |  | CI runs this on macOS, Linux, and Windows; whisper-rs and Tauri system libraries are required to compile the test binaries. |  |  |  |  |  |  |  |  |  |
| tests | codex-monitor@src-tauri |  |  | src-tauri | cargo, test | convention | dichiarato | src-tauri/Cargo.toml:1 | [package] | Runs the Rust Cargo crate tests by Cargo convention. | cargo test | unit |  |  |  |  | not measured |  |  | src-tauri/tests/tauri_config.rs:6, src-tauri/src/storage.rs:239 |  |  |  |  |  |  |  |  |
| prepares | codex-monitor@. |  |  | . | npm, ci | ci | dichiarato | .github/workflows/ci.yml:19 | run: npm ci | Installs locked npm dependencies and runs postinstall icon sync. |  |  | .github/workflows/ci.yml:31, .github/workflows/ci.yml:43, .github/workflows/ci.yml:162, .github/workflows/release.yml:45, .github/workflows/release.yml:207, .github/workflows/release.yml:276 |  |  | `{"files": [{"name": "package-lock.json", "at": ".github/workflows/ci.yml:19"}], "tools": [{"name": "node 20", "at": ".github/workflows/ci.yml:16"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | codex-monitor@. |  |  | . | npm, install | project | dichiarato | .codex/environments/environment.toml:6 | script = "npm install" | Installs npm dependencies locally and triggers postinstall sync:material-icons. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | codex-monitor@. |  |  | . | node, scripts/sync-material-icons.mjs | project | dichiarato | package.json:7 | "sync:material-icons": "node scripts/sync-material-icons.mjs" | Copies vscode-material-icons SVGs into public/assets/material-icons before dev, build, and postinstall. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | codex-monitor@. |  |  | . | sh, scripts/doctor.sh | project | dichiarato | package.json:14 | "doctor": "sh scripts/doctor.sh" | Checks whether CMake is installed on Unix systems (advisory). |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | codex-monitor@. |  |  | . | sh, scripts/doctor.sh, --strict | project | dichiarato | package.json:15 | "doctor:strict": "sh scripts/doctor.sh --strict" | Fails if CMake is missing before desktop Tauri dev or build on Unix. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | codex-monitor@. |  |  | . | node, scripts/doctor.mjs, --strict | project | dichiarato | package.json:16 | "doctor:win": "node scripts/doctor.mjs --strict" | Fails if CMake or LLVM/Clang is missing before Windows Tauri dev or build. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | codex-monitor@. |  |  | . | npm, run, doctor:win | ci | dichiarato | .github/workflows/ci.yml:165 | run: npm run doctor:win | Verifies Windows CMake and LLVM prerequisites in CI before the Tauri debug build. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | codex-monitor_iOS |  |  | . | rustup, target, add, aarch64-apple-ios, aarch64-apple-ios-sim | project | dichiarato | README.md:147 | rustup target add aarch64-apple-ios aarch64-apple-ios-sim | Installs the Rust cross-compilation targets required for iOS device and simulator builds. |  |  |  |  |  | `{"tools": [{"name": "rustup", "at": "README.md:147"}]}` | not measured |  |  |  | codex-monitor@., codex-monitor_iOS | yes |  |  |  |  |  |  |
| builds | codex-monitor@. |  |  | . | tsc, &&, vite, build | project | dichiarato | package.json:12 | "build": "tsc && vite build" | Type-checks TypeScript and builds the Vite production webview bundle into dist/. |  |  |  | vite.config.ts:64 | `[{"root": ".", "argv": ["npm", "run", "sync:material-icons"], "declared_in": "package.json:11"}]` |  | not measured |  |  |  |  |  | yes |  |  |  |  |  |
| builds | codex-monitor@. |  |  | . | npm, run, tauri, --, build, --debug, --no-bundle | ci | dichiarato | .github/workflows/ci.yml:114 | npm run tauri -- build --debug --no-bundle | Builds the frontend and debug Tauri binary on macOS and Linux CI without packaging installers. |  |  | .github/workflows/ci.yml:117 |  | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/ci.yml:162"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | codex-monitor@. |  |  | . | npm, run, tauri, --, build, --debug, --no-bundle, --config, src-tauri/tauri.windows.conf.json | ci | dichiarato | .github/workflows/ci.yml:120 | build --debug --no-bundle --config src-tauri/tauri.windows.conf.json | Builds the Windows debug Tauri binary in CI using the Windows config overlay. |  |  |  |  | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/ci.yml:162"}, {"root": ".", "argv": ["npm", "run", "doctor:win"], "declared_in": ".github/workflows/ci.yml:165"}]` | `{"env": [{"name": "LIBCLANG_PATH", "at": ".github/workflows/ci.yml:159"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | codex-monitor@. |  |  | . | npm, run, tauri, --, build, --bundles, app | ci | dichiarato | .github/workflows/release.yml:91 | npm run tauri -- build --bundles app | Builds the signed macOS .app bundle and updater archive in the Release workflow. |  |  |  |  |  | `{"env": [{"name": "TAURI_SIGNING_PRIVATE_KEY", "at": ".github/workflows/release.yml:90"}, {"name": "TAURI_SIGNING_PRIVATE_KEY_PASSWORD", "at": ".github/workflows/release.yml:18"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | codex-monitor@. |  |  | . | npm, run, tauri, --, build, --bundles, appimage,rpm | ci | dichiarato | .github/workflows/release.yml:220 | npm run tauri -- build --bundles appimage,rpm | Builds signed Linux AppImage and RPM bundles on x86_64 and aarch64 in the Release workflow. |  |  |  |  |  | `{"env": [{"name": "TAURI_SIGNING_PRIVATE_KEY", "at": ".github/workflows/release.yml:219"}, {"name": "TAURI_SIGNING_PRIVATE_KEY_PASSWORD", "at": ".github/workflows/release.yml:174"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | codex-monitor@. |  |  | . | npm, run, tauri:build:win | ci | dichiarato | .github/workflows/release.yml:300 | npm run tauri:build:win | Builds signed Windows NSIS and MSI release bundles in the Release workflow. |  |  |  |  |  | `{"env": [{"name": "LIBCLANG_PATH", "at": ".github/workflows/release.yml:272"}, {"name": "TAURI_SIGNING_PRIVATE_KEY", "at": ".github/workflows/release.yml:299"}, {"name": "TAURI_SIGNING_PRIVATE_KEY_PASSWORD", "at": ".github/workflows/release.yml:248"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | codex-monitor@. |  |  | . | npm, run, doctor:strict, &&, tauri, build | project | dichiarato | package.json:32 | "tauri:build": "npm run doctor:strict && tauri build" | Checks CMake and builds the production desktop Tauri bundles. |  |  |  |  | `[{"root": ".", "argv": ["npm", "run", "sync:material-icons"], "declared_in": "package.json:31"}]` |  | not measured |  |  |  |  |  | yes |  |  |  |  |  |
| builds | codex-monitor@. |  |  | . | npm, run, doctor:win, &&, tauri, build, --config, src-tauri/tauri.windows.conf.json | project | dichiarato | package.json:36 | "tauri:build:win": "npm run doctor:win && tauri build --config src-tauri/tauri.windows.conf.json" | Checks Windows prerequisites and builds Windows NSIS/MSI Tauri bundles. |  |  |  |  | `[{"root": ".", "argv": ["npm", "run", "sync:material-icons"], "declared_in": "package.json:35"}]` |  | not measured |  |  |  |  |  | yes |  |  |  |  |  |
| builds | codex-monitor@. |  |  | . | tauri, build, --bundles, appimage | project | dichiarato | package.json:13 | "build:appimage": "NO_STRIP=1 tauri build --bundles appimage" | Builds a Linux AppImage bundle with binary stripping disabled. |  |  |  |  |  | `{"env": [{"name": "NO_STRIP", "at": "package.json:13"}]}` | not measured |  |  |  |  |  |  | `{"NO_STRIP": "1"}` |  |  |  |  |
| builds | codex-monitor@src-tauri |  |  | src-tauri | cargo, build, --release, --bin, codex_monitor_daemon, --bin, codex_monitor_daemonctl | ci | dichiarato | .github/workflows/release.yml:97 | cargo build --release --bin codex_monitor_daemon --bin codex_monitor_daemonctl | Builds release binaries for the headless remote daemon and its CLI controller. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | codex-monitor@src-tauri |  |  | src-tauri | cargo, build, --bin, codex_monitor_daemon, --bin, codex_monitor_daemonctl | project | dichiarato | README.md:114 | cargo build --bin codex_monitor_daemon --bin codex_monitor_daemonctl | Builds debug binaries for codex_monitor_daemon and codex_monitor_daemonctl. |  |  |  |  |  |  | not measured |  |  |  |  | yes |  |  |  |  |  |  |
| builds | codex-monitor@. |  |  | . | nix, build | convention | dichiarato | flake.nix:122 | packages.default = appPackage; | Builds the frontend and Rust Tauri binary reproducibly via the Nix flake. |  |  |  |  |  | `{"tools": [{"name": "nix", "at": "flake.nix:1"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | codex-monitor_iOS |  |  | src-tauri/gen/apple | npm, run, --, tauri, ios, xcode-script, -v, --platform, ${PLATFORM_DISPLAY_NAME:?}, --sdk-root, ${SDKROOT:?}, --framework-search-paths, ${FRAMEWORK_SEARCH_PATHS:?}, --header-search-paths, ${HEADER_SEARCH_PATHS:?}, --gcc-preprocessor-definitions, ${GCC_PREPROCESSOR_DEFINITIONS:-}, --configuration, ${CONFIGURATION:?}, ${FORCE_COLOR}, ${ARCHS:?} | project | dichiarato | src-tauri/gen/apple/project.yml:87 | npm run -- tauri ios xcode-script -v | Xcode pre-build phase compiling the Rust crate into libapp.a for the iOS target. |  |  | src-tauri/gen/apple/codex-monitor.xcodeproj/project.pbxproj:440 |  |  |  | not measured |  |  |  |  |  | yes |  |  |  |  |  |
| builds | codex-monitor_iOS |  | scripts/build_run_ios.sh | . | $NPM_BIN, run, tauri, --, ios, build, -d, -t, $TARGET, ${TAURI_CONFIG_ARGS[@]}, --ci | project | dichiarato | scripts/build_run_ios.sh:160 | run tauri -- ios build -d -t | Builds the debug iOS simulator .app bundle via Tauri iOS CLI. |  |  |  |  |  | `{"tools": [{"name": "xcode", "at": "scripts/build_run_ios.sh:177"}], "env": [{"name": "TARGET", "at": "scripts/build_run_ios.sh:8"}]}` | not measured |  |  |  |  |  | yes |  |  |  |  |  |
| builds | codex-monitor_iOS |  | scripts/release_testflight_ios.sh | . | $NPM_BIN, run, tauri, --, ios, build, --target, $TARGET, ${TAURI_CONFIG_ARGS[@]}, --export-method, app-store-connect, --build-number, $BUILD_NUMBER, --ci | project | dichiarato | scripts/release_testflight_ios.sh:265 | run tauri -- ios build --target | Archives the release iOS build and exports an App Store Connect IPA. |  |  |  |  |  | `{"tools": [{"name": "xcode", "at": "scripts/release_testflight_ios.sh:265"}], "env": [{"name": "TARGET", "at": "scripts/release_testflight_ios.sh:16"}, {"name": "BUILD_NUMBER", "at": "scripts/release_testflight_ios.sh:20"}]}` | not measured |  |  |  |  |  | yes |  |  |  |  |  |
| starts | codex-monitor@. | Web UI |  | . | vite | project | dichiarato | package.json:10 | "dev": "vite" | Starts the Vite development server for the React webview UI on port 1420. |  |  |  |  | `[{"root": ".", "argv": ["npm", "run", "sync:material-icons"], "declared_in": "package.json:9"}]` |  | not measured |  | In a standalone browser without the Tauri runtime, IPC invoke calls are unavailable; Tauri dev starts this automatically via beforeDevCommand. |  |  |  |  |  | 1420 | vite.config.ts:97 | web |  |
| starts | codex-monitor@. | Web UI |  | . | vite, preview | project | dichiarato | package.json:27 | "preview": "vite preview" | Serves the built dist/ frontend locally with Vite preview. |  |  |  |  | `[{"root": ".", "argv": ["npm", "run", "build"], "declared_in": "package.json:12"}]` |  | not measured |  |  |  |  |  |  |  |  |  | web |  |
| starts | codex-monitor@. | Tauri shell |  | . | npm, run, doctor:strict, &&, tauri, dev | project | dichiarato | package.json:30 | "tauri:dev": "npm run doctor:strict && tauri dev" | Checks CMake and launches the desktop Tauri app in development mode with Vite on port 1420. |  |  |  |  | `[{"root": ".", "argv": ["npm", "run", "sync:material-icons"], "declared_in": "package.json:29"}]` | `{"tools": [{"name": "cmake", "at": "scripts/doctor.sh:10"}, {"name": "codex", "at": "README.md:55"}]}` | not measured |  |  |  |  |  | yes |  | 1420 | src-tauri/tauri.conf.json:8 | webview |  |
| starts | codex-monitor@. | Tauri shell |  | . | npm, run, doctor:win, &&, tauri, dev, --config, src-tauri/tauri.windows.conf.json | project | dichiarato | package.json:34 | "tauri:dev:win": "npm run doctor:win && tauri dev --config src-tauri/tauri.windows.conf.json" | Checks Windows prerequisites and launches the Windows desktop Tauri app in development mode. |  |  |  |  | `[{"root": ".", "argv": ["npm", "run", "sync:material-icons"], "declared_in": "package.json:33"}]` | `{"tools": [{"name": "cmake", "at": "scripts/doctor.mjs:46"}, {"name": "llvm", "at": "scripts/doctor.mjs:47"}, {"name": "codex", "at": "README.md:55"}]}` | not measured |  |  |  |  |  | yes |  | 1420 | src-tauri/tauri.conf.json:8 | webview |  |
| starts |  | Tauri shell |  | . | npm, run, tauri, dev | project | dichiarato | .codex/environments/environment.toml:21 | command = "npm run tauri dev" | Starts the whole desktop application (Vite webview on port 1420 plus Tauri Rust host). |  |  |  |  | `[{"root": ".", "argv": ["npm", "install"], "declared_in": ".codex/environments/environment.toml:6"}]` | `{"tools": [{"name": "codex", "at": "README.md:55"}, {"name": "git", "at": "README.md:56"}]}` | not measured |  |  |  |  |  |  |  | 1420 | src-tauri/tauri.conf.json:8 | webview | yes |
| starts | codex-monitor_iOS | Tauri shell |  | . | ./scripts/build_run_ios.sh | project | dichiarato | scripts/build_run_ios.sh:18 | Usage: scripts/build_run_ios.sh | Builds, installs, and launches Codex Monitor on a macOS iOS Simulator. |  |  | README.md:161 |  |  | `{"tools": [{"name": "xcode", "at": "scripts/build_run_ios.sh:177"}], "env": [{"name": "SIMULATOR_NAME", "at": "scripts/build_run_ios.sh:7"}, {"name": "TARGET", "at": "scripts/build_run_ios.sh:8"}, {"name": "BUNDLE_ID", "at": "scripts/build_run_ios.sh:9"}]}` | not measured |  |  |  |  |  |  |  |  |  | ios |  |
| starts | codex-monitor_iOS | Tauri shell |  | . | ./scripts/build_run_ios_device.sh, --device, <device name or identifier>, --team, <TEAM_ID> | project | dichiarato | README.md:182 | ./scripts/build_run_ios_device.sh --device | Builds, installs, and launches Codex Monitor on a USB-connected iPhone or iPad. |  |  |  |  |  | `{"tools": [{"name": "xcode", "at": "scripts/build_run_ios_device.sh:156"}], "env": [{"name": "APPLE_DEVELOPMENT_TEAM", "at": "scripts/build_run_ios_device.sh:10"}, {"name": "TARGET", "at": "scripts/build_run_ios_device.sh:8"}, {"name": "BUNDLE_ID", "at": "scripts/build_run_ios_device.sh:9"}]}` | not measured |  |  |  |  | yes |  |  |  |  | ios |  |
| starts | codex-monitor@src-tauri | Remote daemon |  | src-tauri | ./target/debug/codex_monitor_daemonctl, start | project | dichiarato | README.md:124 | ./target/debug/codex_monitor_daemonctl start | Starts the headless TCP remote daemon on port 4732 via codex_monitor_daemonctl. |  |  |  |  | `[{"root": "src-tauri", "argv": ["cargo", "build", "--bin", "codex_monitor_daemon", "--bin", "codex_monitor_daemonctl"], "declared_in": "README.md:114"}]` | `{"env": [{"name": "CODEX_MONITOR_DAEMON_TOKEN", "at": "src-tauri/src/bin/codex_monitor_daemonctl.rs:317"}, {"name": "CODEX_MONITOR_DAEMON_PATH", "at": "src-tauri/src/daemon_binary.rs:49"}]}` | not measured |  |  |  |  | yes |  |  | 4732 | src-tauri/src/bin/codex_monitor_daemonctl.rs:28 |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | port | port_in | rests_on | in_daodan | surface | before |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | codex-monitor@src-tauri | Remote daemon | src-tauri | cargo, run, --bin, codex_monitor_daemon, --, --insecure-no-auth | proposal | proposto | Runs the headless TCP JSON-RPC daemon directly on port 4732 for local development. | codex_monitor_daemon is a Cargo binary target supporting --insecure-no-auth for local development without requiring a pre-configured token. | 4732 | src-tauri/src/bin/codex_monitor_daemon.rs:95 | src-tauri/Cargo.toml:2, src-tauri/src/bin/codex_monitor_daemon.rs:1502, src-tauri/src/bin/codex_monitor_daemon.rs:1545, src-tauri/src/bin/codex_monitor_daemon.rs:1935 | not measured |  |  |
| debug | codex-monitor@. | Web UI | . | node, --inspect, ./node_modules/vite/bin/vite.js | proposal | proposto | Starts the Vite dev server with Node inspector debugging enabled. | Node --inspect is the standard runtime debugger attach flag for the Vite dev server; Tauri windows also enable webview devtools in src-tauri/tauri.conf.json:29. |  |  | package.json:10, vite.config.ts:97 | not measured | web | `[{"root": ".", "argv": ["npm", "run", "sync:material-icons"], "declared_in": "package.json:9"}]` |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VITE_SENTRY_DSN | Sentry DSN used by @sentry/react to report frontend errors and usage metrics. | yes | codex-monitor@. | starts, builds | src/main.tsx:8 | no | custom Sentry DSN (falls back to built-in DSN) | src/main.tsx:9 |  |
| TAURI_DEV_HOST | Host IP/name Vite binds and advertises for WebSocket HMR on port 1421. | no | codex-monitor@. | starts | vite.config.ts:8 | no | remote Vite dev server and HMR host (used for mobile dev) |  |  |
| CODEX_HOME | Directory containing Codex config.toml, auth.json, agents/, prompts/, rules/, and sessions/. | no | codex-monitor@. | starts, tests | src-tauri/src/codex/home.rs:14, src-tauri/src/codex/home.rs:204 | no | custom Codex CLI home directory | src-tauri/src/codex/home.rs:19 |  |
| CODEX_MONITOR_DAEMON_TOKEN | Shared authentication token required by TCP clients connecting to codex_monitor_daemon. | yes | codex-monitor@. | starts | src-tauri/src/bin/codex_monitor_daemon.rs:1511, src-tauri/src/bin/codex_monitor_daemonctl.rs:317 | no | TCP remote daemon shared-secret authentication |  |  |
| CODEX_MONITOR_DAEMON_PATH | Overrides automatic discovery of the codex_monitor_daemon binary. | no | codex-monitor@. | starts | src-tauri/src/daemon_binary.rs:49 | no | explicit path to codex_monitor_daemon executable |  |  |
| NO_STRIP | Tells linuxdeploy not to strip binaries when packaging the AppImage. | no | codex-monitor@. | builds | package.json:13 | no | disable binary stripping during Linux AppImage bundling |  | `[{"where": "script", "at": "package.json:13", "how": "literal"}]` |
| LIBCLANG_PATH | Directory containing libclang used by bindgen when compiling whisper-rs. | no | codex-monitor@. | builds, tests, release | .github/workflows/ci.yml:94, .github/workflows/release.yml:272, flake.nix:74, flake.nix:114 | no | LLVM libclang lookup for bindgen/whisper-rs on Windows and Nix |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:94", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:159", "how": "literal"}, {"where": "ci", "at": ".github/workflows/release.yml:272", "how": "literal"}, {"where": "script", "at": "flake.nix:74", "how": "reference"}, {"where": "script", "at": "flake.nix:114", "how": "reference"}]` |
| SOURCE_DATE_EPOCH | Unix timestamp used to stamp __APP_BUILD_DATE__ deterministically. | no | codex-monitor@. | builds | vite.config.ts:30 | no | reproducible build timestamp | vite.config.ts:37 |  |
| GIT_COMMIT | Commit hash embedded into __APP_COMMIT_HASH__ instead of running git rev-parse. | no | codex-monitor@. | builds | vite.config.ts:18 | no | override embedded build commit hash | vite.config.ts:23 |  |
| CI_COMMIT_SHA | Fallback CI commit SHA read by vite.config.ts for __APP_COMMIT_HASH__. | no | codex-monitor@. | builds | vite.config.ts:18 | no | CI fallback commit hash | vite.config.ts:23 |  |
| GIT_BRANCH | Branch name embedded into __APP_GIT_BRANCH__ instead of running git rev-parse. | no | codex-monitor@. | builds | vite.config.ts:42 | no | override embedded build git branch | vite.config.ts:47 |  |
| CI_COMMIT_REF_NAME | Fallback CI branch name read by vite.config.ts for __APP_GIT_BRANCH__. | no | codex-monitor@. | builds | vite.config.ts:42 | no | CI fallback git branch | vite.config.ts:47 |  |
| __NV_PRIME_RENDER_OFFLOAD | Controls NVIDIA PRIME render offload on Linux; defaults to 1 if unset. | no | codex-monitor@. | starts | src-tauri/src/lib.rs:74 | no | NVIDIA PRIME WebKitGTK rendering workaround on Linux | src-tauri/src/lib.rs:75 |  |
| WEBKIT_DISABLE_DMABUF_RENDERER | Disables WebKitGTK DMA-BUF renderer on Wayland NVIDIA systems when unset. | no | codex-monitor@. | starts | src-tauri/src/lib.rs:82 | no | Wayland + NVIDIA WebKitGTK DMA-BUF workaround on Linux | src-tauri/src/lib.rs:84 |  |
| WEBKIT_DISABLE_COMPOSITING_MODE | Disables WebKitGTK compositing mode on X11 when unset. | no | codex-monitor@. | starts | src-tauri/src/lib.rs:89 | no | X11 WebKitGTK blank-render workaround on Linux | src-tauri/src/lib.rs:90 |  |
| RUST_BACKTRACE | Enables full Rust panic backtraces in the iOS Xcode run scheme. | no | codex-monitor_iOS | starts, debug | src-tauri/gen/apple/project.yml:22 | no |  | src-tauri/gen/apple/project.yml:22 | `[{"where": "script", "at": "src-tauri/gen/apple/project.yml:22", "how": "literal"}]` |
| RUST_LOG | Sets the Rust log verbosity level in the iOS Xcode run scheme. | no | codex-monitor_iOS | starts, debug | src-tauri/gen/apple/project.yml:23 | no |  | src-tauri/gen/apple/project.yml:23 | `[{"where": "script", "at": "src-tauri/gen/apple/project.yml:23", "how": "literal"}]` |
| TAURI_SIGNING_PRIVATE_KEY | Tauri updater signing private key decoded from TAURI_SIGNING_PRIVATE_KEY_B64 during release builds. | yes | codex-monitor@. | release | .github/workflows/release.yml:90, .github/workflows/release.yml:219, .github/workflows/release.yml:299 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:90", "how": "reference"}]` |
| TAURI_SIGNING_PRIVATE_KEY_B64 | Base64-encoded Tauri updater private key supplied via GitHub Actions secret. | yes | codex-monitor@. | release | .github/workflows/release.yml:19, .github/workflows/release.yml:175, .github/workflows/release.yml:249 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:19", "how": "secret"}]` |
| TAURI_SIGNING_PRIVATE_KEY_PASSWORD | Passphrase unlocking the Tauri updater signing key during release builds. | yes | codex-monitor@. | release | .github/workflows/release.yml:18, .github/workflows/release.yml:174, .github/workflows/release.yml:248 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:18", "how": "secret"}]` |
| APPLE_CERTIFICATE_P12 | Base64-encoded Apple Developer ID PKCS#12 certificate for macOS code signing. | yes | codex-monitor@. | release | .github/workflows/release.yml:49 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:49", "how": "secret"}]` |
| APPLE_CERTIFICATE_PASSWORD | Password for importing the Apple Developer ID PKCS#12 certificate. | yes | codex-monitor@. | release | .github/workflows/release.yml:50 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:50", "how": "secret"}]` |
| APPLE_API_KEY_ID | App Store Connect API Key ID used by xcrun notarytool for macOS notarization. | yes | codex-monitor@. | release | .github/workflows/release.yml:68 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:68", "how": "secret"}]` |
| APPLE_API_ISSUER_ID | App Store Connect API Issuer UUID for macOS notarization. | no | codex-monitor@. | release | .github/workflows/release.yml:69 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:69", "how": "secret"}]` |
| APPLE_API_PRIVATE_KEY_B64 | Base64-encoded App Store Connect .p8 private key for macOS notarization. | yes | codex-monitor@. | release | .github/workflows/release.yml:70 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:70", "how": "secret"}]` |
| CODESIGN_IDENTITY | macOS Developer ID Application signing identity passed to codesign. | no | codex-monitor@. | release | scripts/macos-fix-openssl.sh:5, .github/workflows/release.yml:102 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:15", "how": "variable"}]` |
| NOTARY_PROFILE_NAME | Keychain profile name stored and used by xcrun notarytool during macOS release notarization. | no | codex-monitor@. | release | .github/workflows/release.yml:75, .github/workflows/release.yml:113 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:16", "how": "variable"}]` |
| APPLE_TEAM_ID | Apple Developer Team ID exported on the macOS build_macos release job. | no | codex-monitor@. | release | .github/workflows/release.yml:17 | no | macOS release job Apple Developer Team ID variable |  | `[{"where": "ci", "at": ".github/workflows/release.yml:17", "how": "variable"}]` |
| ENTITLEMENTS_PATH | Path to macOS Entitlements.plist passed to codesign when rebundling OpenSSL. | no | codex-monitor@. | release | scripts/macos-fix-openssl.sh:6 | no |  | scripts/macos-fix-openssl.sh:6 |  |
| DAEMON_BINARY_PATH | Path to the compiled codex_monitor_daemon binary embedded into the macOS .app bundle. | no | codex-monitor@. | release | scripts/macos-fix-openssl.sh:50 | no |  | scripts/macos-fix-openssl.sh:50 |  |
| DAEMONCTL_BINARY_PATH | Path to the compiled codex_monitor_daemonctl binary embedded into the macOS .app bundle. | no | codex-monitor@. | release | scripts/macos-fix-openssl.sh:51 | no |  | scripts/macos-fix-openssl.sh:51 |  |
| APPLE_DEVELOPMENT_TEAM | Apple Team ID used to sign iOS device builds when overriding tauri.ios.conf.json. | no | codex-monitor_iOS | starts, builds | scripts/build_run_ios_device.sh:10 | no | override Apple Development Team ID for physical iOS device signing | src-tauri/tauri.ios.conf.json:6 |  |
| SIMULATOR_NAME | iOS Simulator device name booted by scripts/build_run_ios.sh (default iPhone Air). | no | codex-monitor_iOS | starts | scripts/build_run_ios.sh:7 | no |  | scripts/build_run_ios.sh:7 |  |
| TARGET | Tauri iOS architecture target (aarch64-sim, x86_64-sim, or aarch64). | no | codex-monitor_iOS | starts, builds, release | scripts/build_run_ios.sh:8, scripts/build_run_ios_device.sh:8, scripts/release_testflight_ios.sh:16 | no |  | scripts/build_run_ios.sh:8 |  |
| BUNDLE_ID | iOS bundle identifier launched on simulator/device or uploaded to TestFlight. | no | codex-monitor_iOS | starts, release | scripts/build_run_ios.sh:9, scripts/build_run_ios_device.sh:9, scripts/release_testflight_ios.sh:17 | no |  | src-tauri/tauri.ios.conf.json:3 | `[{"where": "template", "at": ".testflight.local.env.example:5", "how": "literal"}]` |
| TESTFLIGHT_ENV_FILE | Path to the local TestFlight release metadata env file (default .testflight.local.env). | no | codex-monitor_iOS | release | scripts/release_testflight_ios.sh:8 | no |  | scripts/release_testflight_ios.sh:7 |  |
| APP_ID | App Store Connect numeric app ID (auto-resolved from BUNDLE_ID if unset). | no | codex-monitor_iOS | release | scripts/release_testflight_ios.sh:18 | no |  |  | `[{"where": "template", "at": ".testflight.local.env.example:4", "how": "empty"}]` |
| BUILD_NUMBER | Numeric iOS archive build number (defaults to current Unix timestamp). | no | codex-monitor_iOS | builds, release | scripts/release_testflight_ios.sh:20 | no |  | scripts/release_testflight_ios.sh:260 |  |
| BETA_GROUP_NAME | TestFlight external beta group name receiving the uploaded build. | no | codex-monitor_iOS | release | scripts/release_testflight_ios.sh:22 | no |  | scripts/release_testflight_ios.sh:22 | `[{"where": "template", "at": ".testflight.local.env.example:6", "how": "literal"}]` |
| LOCALE | Localization locale for TestFlight beta app metadata. | no | codex-monitor_iOS | release | scripts/release_testflight_ios.sh:21 | no |  | scripts/release_testflight_ios.sh:21 | `[{"where": "template", "at": ".testflight.local.env.example:7", "how": "literal"}]` |
| REVIEW_FIRST_NAME | Contact first name for App Store Connect TestFlight beta review. | no | codex-monitor_iOS | release | scripts/release_testflight_ios.sh:25 | no | TestFlight external beta review contact metadata |  | `[{"where": "template", "at": ".testflight.local.env.example:9", "how": "empty"}]` |
| REVIEW_LAST_NAME | Contact last name for App Store Connect TestFlight beta review. | no | codex-monitor_iOS | release | scripts/release_testflight_ios.sh:26 | no | TestFlight external beta review contact metadata |  | `[{"where": "template", "at": ".testflight.local.env.example:10", "how": "empty"}]` |
| REVIEW_CONTACT_EMAIL | Contact email for App Store Connect TestFlight beta review. | no | codex-monitor_iOS | release | scripts/release_testflight_ios.sh:27 | no | TestFlight external beta review contact metadata |  | `[{"where": "template", "at": ".testflight.local.env.example:11", "how": "empty"}]` |
| REVIEW_CONTACT_PHONE | Contact phone number for App Store Connect TestFlight beta review. | no | codex-monitor_iOS | release | scripts/release_testflight_ios.sh:28 | no | TestFlight external beta review contact metadata |  | `[{"where": "template", "at": ".testflight.local.env.example:12", "how": "empty"}]` |
| FEEDBACK_EMAIL | Beta feedback email address displayed in TestFlight. | no | codex-monitor_iOS | release | scripts/release_testflight_ios.sh:24 | no |  | scripts/release_testflight_ios.sh:338 | `[{"where": "template", "at": ".testflight.local.env.example:13", "how": "empty"}]` |
| BETA_DESCRIPTION | TestFlight beta app description text. | no | codex-monitor_iOS | release | scripts/release_testflight_ios.sh:23 | no |  | scripts/release_testflight_ios.sh:23 | `[{"where": "template", "at": ".testflight.local.env.example:15", "how": "literal"}]` |
| REVIEW_NOTES | Beta review notes submitted to App Store Connect. | no | codex-monitor_iOS | release | scripts/release_testflight_ios.sh:29 | no |  | scripts/release_testflight_ios.sh:29 | `[{"where": "template", "at": ".testflight.local.env.example:16", "how": "literal"}]` |
| IPA_PATH | Override path to the exported iOS .ipa archive uploaded to App Store Connect. | no | codex-monitor_iOS | release | scripts/release_testflight_ios.sh:19 | no |  | scripts/release_testflight_ios.sh:269 |  |

## 17. Logins

| unit | interface | method | has | what | external | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | Workspace sidebar | external provider | runCodexLogin(workspaceId) | Delegates OpenAI/ChatGPT OAuth sign-in to codex app-server (account/login/start), opening authUrl in the browser and caching tokens in ~/.codex/auth.json. | OpenAI Codex CLI | src/features/app/hooks/useAccountSwitching.ts:155 | src-tauri/src/shared/codex_core.rs:681 | `{"from": "external", "env": []}` | Codex account sign-in, Agent conversation turn and streaming output, Local token usage analytics snapshot |
| codex-monitor@. | Mobile server setup | token | id="mobile-setup-token" | Authenticates TCP JSON-RPC clients (iOS or remote desktop) against codex_monitor_daemon using a user-configured shared token (bypassable locally only with --insecure-no-auth). |  | src/features/mobile/components/MobileServerSetupWizard.tsx:71 | src-tauri/src/bin/codex_monitor_daemon/transport.rs:68 | `{"from": "none", "env": ["CODEX_MONITOR_DAEMON_TOKEN"]}` | Remote daemon token authentication, Remote Codex orchestration over Tailscale daemon |
| codex-monitor@. | Settings | token | placeholder="Token (required)" | Configures the remote backend shared token in Settings > Server for desktop remote mode or mobile clients authenticating against codex_monitor_daemon. |  | src/features/settings/components/sections/SettingsServerSection.tsx:376 | src-tauri/src/bin/codex_monitor_daemon/transport.rs:68 | `{"from": "none", "env": ["CODEX_MONITOR_DAEMON_TOKEN"]}` | Remote daemon token authentication, Remote Codex orchestration over Tailscale daemon |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| .codex/ directory | generated and documentation: contains autogenerated Codex environment manifest (.codex/environments/environment.toml) and agent skill markdown documentation (.codex/skills/) |
| .vscode/extensions.json | tooling: editor extension recommendations for VS Code |
| docs/*.md, README.md, AGENTS.md, REMOTE_BACKEND_POC.md, LICENSE, and .github/FUNDING.yml | documentation and repository metadata rather than runtime code |
| tokio-tungstenite dependency in src-tauri/Cargo.toml:34 | declared in Cargo.toml with no WebSocket transport call sites in src-tauri/src; remote backend uses raw newline-delimited TCP JSON-RPC |
| Android mobile target declared in src-tauri/capabilities/default.json:31 and Android launcher icons under src-tauri/icons/android/ | no src-tauri/gen/android project or Android build scripts exist in the repository; only iOS is scaffolded |

### Of the graph

| what | why |
| --- | --- |
| individual UI button/menu actions across 217 TSX components | not enumerated individually because interactive controls span hundreds of handlers across src/features/; all 125 Tauri IPC commands and their src/services/tauri.ts callers are enumerated completely |
| secondary hook callers above src/services/tauri.ts | all 126 direct invoke() sites in src/services/tauri.ts are joined to the 125 Rust #[tauri::command] handlers in routes; transitive React hook/component wrappers calling src/services/tauri.ts exports are not enumerated individually |
| unused tokio-tungstenite dependency in src-tauri/Cargo.toml:34 | no WebSocket transport implementation or call site exists in src-tauri/src; remote backend uses newline-delimited TCP JSON-RPC |
| unscaffolded Android mobile platform in src-tauri/capabilities/default.json:31 | capabilities and launcher icons mention android, but no src-tauri/gen/android project exists in this commit |
| design-system codemod scripts in scripts/codemods/*.mjs | offline developer refactoring utilities invoked manually via package.json codemod:* scripts rather than runtime entry points |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| codex-monitor_iOS | iOS Xcode target has no XCTest or XCUITest suite | src-tauri/gen/apple/project.yml and project.pbxproj declare only the application target codex-monitor_iOS | no_tests |
| codex-monitor@. | no end-to-end browser, Tauri WebDriver, or iOS UI test suite | src/ tests run in Vitest node/jsdom and src-tauri tests run via cargo test; neither drives a live Tauri webview or iOS Simulator | no_ui_tests |
| codex-monitor@. | no declared debug launch configuration for the Rust Tauri host, daemon, or daemonctl | the repository has no .vscode/launch.json or cargo/lldb debug script; webview devtools are enabled in src-tauri/tauri.conf.json:29 | no_debug |
| codex-monitor_iOS | no declared CLI debug command for the iOS target | iOS debugging is performed interactively inside Xcode (opened via scripts/build_run_ios_device.sh --open-xcode) | no_debug |
| codex-monitor@. | port of vite preview | package.json:27 and vite.config.ts configure server.port 1420 for dev only and declare no preview.port | port_not_declared |
| codex-monitor@. | a default fallback Sentry DSN is written at src/main.tsx:9 | used when VITE_SENTRY_DSN is unset; its literal value was not copied | secret_in_source |
| codex-monitor@. | external accounts required for full runtime and release flows | running Codex agents requires an authenticated OpenAI/ChatGPT Codex CLI account; GitHub Issues/PRs require gh CLI authentication; mobile remote mode requires Tailscale; macOS notarization and TestFlight release require Apple Developer and App Store Connect credentials | external_account_required |
| codex-monitor@. | lint, lint:ds, typecheck, codemod:modal-shell, codemod:panel-shell, codemod:toast-shell, codemod:ds:dry, codemod:ds, tauri passthrough (package.json:17-28), cargo check (.codex/environments/environment.toml:15), scripts/macos-fix-openssl.sh, scripts/release_testflight_ios.sh release upload, and codex_monitor_daemonctl status/stop/command-preview (README.md:121-130) | linting, typechecking, codemods, release signing/uploading, and daemon inspection/shutdown are outside the five command kinds | other_kind |
