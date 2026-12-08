# Clash Verge Rev (`clash-verge-rev`)

Written by `python tests/references/case_pages.py` from the references in `examples/clash-verge-rev/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/clash-verge-rev/clash-verge-rev |
| commit | 186ec116fa93ed3fb55f97ffab1e63bb6ff43cd4 |
| licence | GPL-3.0-only |
| why | Cross-platform Tauri 2 desktop application with a React/Vite webview, a pnpm package alongside a nine-crate Cargo workspace, generated TypeScript IPC bindings, sidecar assets fetched during preparation, and distinct Vitest and Cargo test entry points. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 19 |
| flows | 7 |
| flow steps | 28 |
| modules | 10 |
| entry points | 10 |
| routes joined to callers | 6 |
| external calls | 2 |
| stores | 2 |
| declared commands | 30 |
| proposed commands | 0 |
| environment variables | 2 |
| of which secret | 0 |
| logins | 1 |

## 3. System nodes

| name | type | position | inside | what | members | proof | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Clash Verge Rev | applicazione |  |  | Cross-platform desktop application composed of a React webview, a Rust Tauri application and shared Cargo libraries. | . | `[{"at": "src-tauri/tauri.conf.json:30", "has": "\"productName\": \"Clash Verge\""}]` |  |  |  |  |
| React webview | schermata |  | Clash Verge Rev | React interface with routed desktop pages, mounted by Vite in development and bundled into the native webview. | src, vite.config.mts | `[{"at": "src/main.tsx:40", "has": "createRoot"}]` |  |  |  |  |
| Tauri desktop application | applicazione |  | Clash Verge Rev | Tauri host providing startup, window lifecycle, native APIs and IPC. | src-tauri | `[{"at": "src-tauri/src/lib.rs:183", "has": "tauri::Builder::default()"}]` |  |  |  |  |
| Tauri command bridge | funzionalità |  | Tauri desktop application | Generated TypeScript calls map to the typed Rust commands registered at startup. | src/services/bindings.ts, src/services/cmds.ts, src-tauri/src/cmd, src-tauri/src/lib.rs | `[{"at": "src-tauri/src/lib.rs:240", "has": ".invoke_handler(app_init::generate_handlers())"}]` |  |  |  |  |
| Settings and profiles | funzionalità |  | Tauri desktop application | Keeps draft versions of settings and profiles and persists their YAML state. | src-tauri/src/config, crates/clash-verge-draft | `[{"at": "src-tauri/src/config/config.rs:48", "has": "profiles_config: Draft::new(IProfiles::new().await)"}]` |  |  |  |  |
| Core lifecycle | funzionalità |  | Tauri desktop application | Coordinates the packaged engine or installed service as an application dependency. | src-tauri/src/core/manager | `[{"at": "src-tauri/src/core/manager/lifecycle.rs:347", "has": "pub async fn start_core"}]` |  |  |  |  |
| Profile refresh scheduler | lavoro a orario |  | Tauri desktop application | Schedules refreshes for profiles with a configured update interval. | src-tauri/src/core/timer.rs | `[{"at": "src-tauri/src/core/timer.rs:324", "has": "fn spawn_update_task"}]` |  |  |  |  |
| Automatic backup scheduler | lavoro a orario |  | Tauri desktop application | Schedules local backup creation and retention cleanup when enabled. | src-tauri/src/core/auto_backup.rs | `[{"at": "src-tauri/src/core/auto_backup.rs:202", "has": "create_local_backup_with_namer"}]` |  |  |  |  |
| Backup operations | funzionalità |  | Tauri desktop application | Creates ZIP backups from user data and can upload the result to the configured WebDAV server. | src-tauri/src/cmd/backup.rs, src-tauri/src/cmd/webdav.rs, src-tauri/src/feat/backup.rs, src-tauri/src/core/backup.rs | `[{"at": "src-tauri/src/core/backup.rs:271", "has": "pub async fn create_backup"}]` |  |  |  |  |
| Background release updater | lavoro a orario |  | Tauri desktop application | Checks for releases when enabled, downloads eligible updates for the user and caches the result. | src-tauri/src/core/updater.rs | `[{"at": "src-tauri/src/core/updater.rs:441", "has": "pub async fn start_background_check"}]` |  |  |  |  |
| Sidecar and resource preparation | funzionalità |  | Clash Verge Rev | Downloads and stages target-specific resources and sidecar binaries before native dev or bundling. | scripts/prebuild.mjs, src-tauri/tauri.conf.json | `[{"at": "package.json:16", "has": "\"prebuild\": \"node scripts/prebuild.mjs\""}]` |  |  |  |  |
| Development and CI tasks | funzionalità |  | Clash Verge Rev | Build and verification steps for the frontend, native project and generated contract. | .github/workflows, package.json, Cargo.toml | `[{"at": ".github/workflows/frontend-check.yml:62", "has": "run: pnpm test"}]` |  |  |  |  |
| Desktop user | attore | external |  | Opens the desktop interface to inspect profiles, settings and backups. |  | `[{"at": "src/pages/_routers.tsx:6", "has": "export const router = createBrowserRouter"}]` |  |  |  |  |
| Local configuration files | filesystem | external |  | YAML settings and profile files in the platform-specific application data directory. |  | `[{"at": "src-tauri/src/utils/dirs.rs:23", "has": "\"profiles.yaml\""}]` |  |  |  |  |
| Local backup archives | filesystem | external |  | ZIP backup archives stored under the local application data directory. |  | `[{"at": "src-tauri/src/utils/dirs.rs:95", "has": "pub fn local_backup_dir"}]` |  |  |  |  |
| Mihomo sidecar | servizio o API | external |  | Separately built engine bundled with the desktop application. |  | `[{"at": "src-tauri/tauri.conf.json:17", "has": "\"externalBin\""}]` | provider | Native engine | sidecar process |  |
| GitHub Releases | servizio o API | external |  | Hosts update metadata for the packaged app. |  | `[{"at": "src-tauri/tauri.conf.json:36", "has": "/releases/download/updater/update.json"}]` | provider | Release distribution | HTTPS | github |
| WebDAV server | servizio o API | external |  | User-configured WebDAV destination for optional off-device backups. |  | `[{"at": "src-tauri/src/core/backup.rs:197", "has": "client.put"}]` | piattaforma di integrazione | Remote backup storage | WebDAV |  |
| Github Actions | servizio o API | external |  | Runs the pinned development and verification workflows. |  | `[{"at": ".github/workflows/frontend-check.yml:33", "has": "uses: pnpm/action-setup"}]` | provider | Continuous integration | CI workflows | github.actions |

## 4. Flows

### Desktop startup and renderer mount

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | Desktop user, Tauri desktop application, Tauri command bridge, React webview, Core lifecycle, Mihomo sidecar |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Desktop user | Launches the desktop application. |

**Effects**

| node | what |
| --- | --- |
| React webview | The routed React UI mounts in the native window. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop user | Tauri desktop application | Native entry point | attiva | src-tauri/src/main.rs:37 | app_lib::run() |
| 2 | Tauri desktop application | Tauri command bridge | Tauri command handler registration | attiva | src-tauri/src/lib.rs:240 | .invoke_handler(app_init::generate_handlers()) |
| 3 | Tauri desktop application | React webview | Desktop webview window | attiva | src-tauri/src/utils/resolve/mod.rs:221 | WindowManager::create_window |
| 4 | Tauri desktop application | Core lifecycle | Core initialization task | attiva | src-tauri/src/utils/resolve/mod.rs:80 | init_core_manager().await |
| 5 | Core lifecycle | Mihomo sidecar | Conditional sidecar fallback | chiama | src-tauri/src/core/manager/lifecycle.rs:661 | self.start_sidecar_after_service_failure |

### Profile list query

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Desktop user, React webview, Tauri command bridge, Local configuration files, Settings and profiles |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Desktop user | Opens the profile list. |

**Effects**

| node | what |
| --- | --- |
| React webview | The profile query returns the current in-memory list. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop user | React webview | Profile view query | attiva | src/hooks/use-profiles.ts:20 | useQuery({ |
| 2 | React webview | Tauri command bridge | get_profiles | chiama | src/services/bindings.ts:136 | 'get_profiles' |
| 3 | Local configuration files | Settings and profiles | Persisted profile YAML on initial load | legge | src-tauri/src/config/profiles.rs:104 | help::read_yaml::<Self> |
| 4 | Tauri command bridge | Settings and profiles | Current profile draft | chiama | src-tauri/src/cmd/profile.rs:40 | Config::profiles().await |
| 5 | Settings and profiles | Tauri command bridge | Current profile data | trasferisce | src-tauri/src/cmd/profile.rs:41 | draft.data_arc() |
| 6 | Tauri command bridge | React webview | Profile query result | trasferisce | src/hooks/use-profiles.ts:28 | return data |

### Scheduled profile refresh

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo, dati |
| nodes | Profile refresh scheduler, Settings and profiles, Local configuration files, React webview |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Profile refresh scheduler | The configured profile refresh deadline expires. |

**Effects**

| node | what |
| --- | --- |
| React webview | Refresh status can be reflected in the profile UI. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Profile refresh scheduler | Settings and profiles | Refreshes the profile data | chiama | src-tauri/src/core/timer.rs:371 | feat::update_profile(uid, None, false) |
| 2 | Settings and profiles | Local configuration files | Profiles metadata persisted as YAML | scrive | src-tauri/src/config/profiles.rs:142 | help::save_yaml |
| 3 | Profile refresh scheduler | React webview | Profile update completed notification | trasferisce | src-tauri/src/core/timer.rs:361 | notify_profile_update_completed |

### Scheduled local backup

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo, dati |
| nodes | Automatic backup scheduler, Backup operations, Local configuration files, Local backup archives |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Automatic backup scheduler | An enabled automatic backup interval becomes due. |

**Effects**

| node | what |
| --- | --- |
| Local backup archives | A new backup archive is retained locally. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Automatic backup scheduler | Backup operations | Create a named local backup | chiama | src-tauri/src/core/auto_backup.rs:202 | create_local_backup_with_namer |
| 2 | Local configuration files | Backup operations | Profile files to archive | legge | src-tauri/src/core/backup.rs:282 | fs::read_dir(dirs::app_profiles_dir()? |
| 3 | Backup operations | Local backup archives | Local ZIP archive | scrive | src-tauri/src/feat/backup.rs:203 | move_file(temp_file_path.clone(), target_path.clone()) |

### Backup to configured WebDAV

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, dati |
| nodes | React webview, Tauri command bridge, Backup operations, Local configuration files, WebDAV server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | React webview | Requests a WebDAV backup. |

**Effects**

| node | what |
| --- | --- |
| WebDAV server | Receives an archive from the desktop app. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | React webview | Tauri command bridge | create_webdav_backup | chiama | src/services/bindings.ts:171 | 'create_webdav_backup' |
| 2 | Tauri command bridge | Backup operations | Create archive and upload | chiama | src-tauri/src/cmd/webdav.rs:37 | feat::create_backup_and_upload_webdav |
| 3 | Local configuration files | Backup operations | Profile files to archive | legge | src-tauri/src/core/backup.rs:282 | fs::read_dir(dirs::app_profiles_dir()? |
| 4 | Backup operations | WebDAV server | Backup ZIP upload | scrive | src-tauri/src/core/backup.rs:197 | client.put |

### Periodic release check

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Background release updater, GitHub Releases |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Background release updater | The background update task wakes if checks are enabled. |

**Effects**

| node | what |
| --- | --- |
| Background release updater | Receives metadata and may stage an update. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Background release updater | GitHub Releases | Release metadata request | chiama | src-tauri/src/core/updater.rs:378 | updater.check().await |
| 2 | GitHub Releases | Background release updater | Available release response | trasferisce | src-tauri/src/core/updater.rs:379 | Ok(Some(update)) => update |

### Desktop build preparation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, tecnico |
| nodes | Github Actions, Development and CI tasks, Sidecar and resource preparation, Tauri desktop application, React webview |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | A build workflow starts for a selected target. |

**Effects**

| node | what |
| --- | --- |
| Tauri desktop application | The bundle step produces a platform artifact. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Development and CI tasks | Matrix build job prepares a target | attiva | .github/workflows/release.yml:240 | pnpm run prebuild |
| 2 | Development and CI tasks | Sidecar and resource preparation | Target-specific prebuild script | chiama | package.json:16 | node scripts/prebuild.mjs |
| 3 | Sidecar and resource preparation | Tauri desktop application | Bundled sidecar binaries | trasferisce | src-tauri/tauri.conf.json:17 | "externalBin" |
| 4 | Development and CI tasks | React webview | Frontend bundle build | chiama | src-tauri/tauri.conf.json:24 | pnpm run web:build |
| 5 | Development and CI tasks | Tauri desktop application | Native package build | chiama | .github/workflows/release.yml:395 | pnpm build --target |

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

None.

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | technologies | toolchains | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| clash-verge | module | app | webview | yes | . | pnpm | package.json | pnpm-lock.yaml | typescript, javascript, scss, html | pnpm, React, Vite, Vitest, TypeScript, Material UI | `[{"tool": "pnpm", "version": "12.25.1", "declared_in": ".tool-versions:2"}, {"tool": "node", "version": "26.14.0", "declared_in": ".tool-versions:1"}]` | React and Vite frontend of Clash Verge Rev, rendered in the Tauri webview, with its pnpm scripts that drive the whole app. |
| clash-verge | module | app | webview | yes | src-tauri | cargo | src-tauri/Cargo.toml | Cargo.lock | rust | Rust, Cargo, Tauri, Tokio, Serde | `[{"tool": "rust", "version": "1.100.1", "declared_in": "rust-toolchain.toml:2"}, {"tool": "rust", "version": "1.100", "declared_in": "src-tauri/Cargo.toml:11"}]` | Tauri 2 application of Clash Verge Rev that manages the Mihomo core, profiles, system proxy and tray, and hosts the webview. |
| clash-verge-draft | module | library |  | no | crates/clash-verge-draft | cargo | crates/clash-verge-draft/Cargo.toml | Cargo.lock | rust | Rust, Cargo, parking_lot, anyhow, tokio | `[{"tool": "rust", "version": "1.100.1", "declared_in": "rust-toolchain.toml:2"}]` | Draft-and-commit state container used by the app to edit configuration safely. |
| clash-verge-task | module | library |  | no | crates/clash-verge-task | cargo | crates/clash-verge-task/Cargo.toml | Cargo.lock | rust | Rust, Cargo, futures, parking_lot, tokio | `[{"tool": "rust", "version": "1.100.1", "declared_in": "rust-toolchain.toml:2"}]` | Single-owner task drivers (countdown, scheduled and watch tasks) with caller-managed runtime and cancellation. |
| clash-verge-media-unlock | module | library |  | no | crates/clash-verge-media-unlock | cargo | crates/clash-verge-media-unlock/Cargo.toml | Cargo.lock | rust | Rust, Cargo, specta, clash-verge-logging, chrono, log, reqwest, rust_iso3166, serde, serde_json, tokio | `[{"tool": "rust", "version": "1.100.1", "declared_in": "rust-toolchain.toml:2"}]` | Checks whether streaming and AI services (Netflix, Disney+, ChatGPT and others) are reachable through the proxy. |
| clash-verge-logging | module | library |  | no | crates/clash-verge-logging | cargo | crates/clash-verge-logging/Cargo.toml | Cargo.lock | rust | Rust, Cargo, log, parking_lot, anyhow, flexi_logger, tracing-estuary | `[{"tool": "rust", "version": "1.100.1", "declared_in": "rust-toolchain.toml:2"}]` | Logging setup and helpers of the app, built on flexi_logger. |
| clash-verge-signal | module | library |  | no | crates/clash-verge-signal | cargo | crates/clash-verge-signal/Cargo.toml | Cargo.lock | rust | Rust, Cargo, clash-verge-logging, log, tokio | `[{"tool": "rust", "version": "1.100.1", "declared_in": "rust-toolchain.toml:2"}]` | Linux termination-signal bridge that lets the app shut down cleanly when the session ends. |
| tauri-plugin-clash-verge-sysinfo | module | plugin |  | no | crates/tauri-plugin-clash-verge-sysinfo | cargo | crates/tauri-plugin-clash-verge-sysinfo/Cargo.toml | Cargo.lock | rust | Rust, Cargo, specta, tauri, tauri-plugin-clipboard-manager, parking_lot, serde, sysinfo | `[{"tool": "rust", "version": "1.100.1", "declared_in": "rust-toolchain.toml:2"}]` | Tauri plugin that exposes system information commands to the webview. |
| clash-verge-i18n | module | library |  | no | crates/clash-verge-i18n | cargo | crates/clash-verge-i18n/Cargo.toml | Cargo.lock | rust | Rust, Cargo, rust-i18n, sys-locale | `[{"tool": "rust", "version": "1.100.1", "declared_in": "rust-toolchain.toml:2"}]` | Translations and locale detection of the Rust side of the app. |
| clash-verge-limiter | module | library |  | no | crates/clash-verge-limiter | cargo | crates/clash-verge-limiter/Cargo.toml | Cargo.lock | rust | Rust, Cargo | `[{"tool": "rust", "version": "1.100.1", "declared_in": "rust-toolchain.toml:2"}]` | Time-based rate limiter used by the app. |

## 7. Edges between modules

| kind | from | to | what | at | via | target_platform |
| --- | --- | --- | --- | --- | --- | --- |
| dependency | . | src-tauri | Frontend commands call the desktop Rust backend through generated Tauri bindings. | src/services/bindings.ts:136 | invoke |  |
| dependency | src-tauri | clash-verge-draft |  | src-tauri/Cargo.toml | uses |  |
| dependency | src-tauri | clash-verge-task |  | src-tauri/Cargo.toml | uses |  |
| dependency | src-tauri | clash-verge-media-unlock |  | src-tauri/Cargo.toml | uses |  |
| dependency | src-tauri | clash-verge-logging |  | src-tauri/Cargo.toml | uses |  |
| dependency | src-tauri | clash-verge-i18n |  | src-tauri/Cargo.toml | uses |  |
| dependency | src-tauri | clash-verge-limiter |  | src-tauri/Cargo.toml | uses |  |
| dependency | src-tauri | tauri-plugin-clash-verge-sysinfo |  | src-tauri/Cargo.toml | uses |  |
| dependency | src-tauri | clash-verge-signal |  | src-tauri/Cargo.toml | uses | linux |
| dependency | crates/clash-verge-media-unlock | clash-verge-logging |  | crates/clash-verge-media-unlock/Cargo.toml | uses |  |
| dependency | crates/clash-verge-signal | clash-verge-logging |  | crates/clash-verge-signal/Cargo.toml | uses |  |

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
| GitHub Releases | servizio o API | src-tauri/tauri.conf.json:36 | github | src-tauri/src/core/updater.rs:378 |
| WebDAV server | servizio o API | src-tauri/src/core/backup.rs:197 |  | src-tauri/src/core/backup.rs:197 |
| Mihomo sidecar | servizio o API | src-tauri/tauri.conf.json:17 |  | src-tauri/src/core/manager/lifecycle.rs:661 |
|  | servizio o API | .github/workflows/frontend-check.yml:33 | github.actions |  |

## 9. Entry points

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| clash-verge@. | src/main.tsx::bootstrap | src/main.tsx:62 | React renderer bootstrap in the Tauri webview. |
| clash-verge@. | src-tauri/src/main.rs::main | src-tauri/src/main.rs:17 | Native application delegates to app_lib::run. |
| clash-verge@. | src-tauri/src/lib.rs::generate_handlers | src-tauri/src/lib.rs:240 | Registers the Rust side of generated Tauri commands. |

### scheduled

| module | what | symbol | at |
| --- | --- | --- | --- |
| clash-verge@. | Update check task waits briefly after startup and then wakes daily. | src-tauri/src/core/updater.rs::start_background_check | src-tauri/src/core/updater.rs:441 |
| clash-verge@. | Starts a scheduler task for a profile configured for refresh. | src-tauri/src/core/timer.rs::spawn_update_task | src-tauri/src/core/timer.rs:324 |
| clash-verge@. | Creates a scheduled local ZIP backup and applies retention cleanup. | src-tauri/src/core/auto_backup.rs::execute_backup | src-tauri/src/core/auto_backup.rs:201 |

### test

| module | what | at | runner | scope |
| --- | --- | --- | --- | --- |
| clash-verge@. | Node unit tests in src and tests. | vitest.config.mts:16 | vitest | unit |
| clash-verge@. | Native updater unit tests. | src-tauri/src/core/updater.rs:457 | cargo test | unit |
| clash-verge-draft |  | crates/clash-verge-draft/tests/test_me.rs | cargo test | integration |
| clash-verge-task |  | crates/clash-verge-task/tests/drivers.rs | cargo test | integration |

## 10. Routes and their callers

| method | path | what | caller | handler |
| --- | --- | --- | --- | --- |
| INVOKE | get_verge_config | Reads the current desktop settings. | src/services/bindings.ts:120 | src-tauri/src/cmd/verge.rs:13 |
| INVOKE | patch_verge_config | Applies a settings patch. | src/services/bindings.ts:123 | src-tauri/src/cmd/verge.rs:20 |
| INVOKE | get_profiles | Reads the profile list. | src/services/bindings.ts:136 | src-tauri/src/cmd/profile.rs:39 |
| INVOKE | update_profile | Updates the selected profile from its configured source. | src/services/bindings.ts:151 | src-tauri/src/cmd/profile.rs:143 |
| INVOKE | create_local_backup | Creates a local backup. | src/services/bindings.ts:161 | src-tauri/src/cmd/backup.rs:8 |
| INVOKE | create_webdav_backup | Creates and uploads a backup to the configured WebDAV server. | src/services/bindings.ts:171 | src-tauri/src/cmd/webdav.rs:36 |

## 11. Calls to external services

| method | to | what | caller | at |
| --- | --- | --- | --- | --- |
| GET | GitHub Releases | Tauri updater retrieves the signed release manifest from configured endpoints. | src-tauri/src/core/updater.rs:378 | src-tauri/tauri.conf.json:36 |
| PUT | WebDAV server | Uploads the generated backup archive to a user-configured server. | src-tauri/src/core/backup.rs:197 | src-tauri/src/core/backup.rs:197 |

## 12. Stores

| store | kind | declared_in | reads | writes |
| --- | --- | --- | --- | --- |
| profiles.yaml | yaml | src-tauri/src/utils/dirs.rs:23 | src-tauri/src/config/profiles.rs:104 | src-tauri/src/config/profiles.rs:142 |
| verge.yaml | yaml | src-tauri/src/utils/dirs.rs:22 | src-tauri/src/config/verge.rs:302 | src-tauri/src/config/verge.rs:398 |

## 13. Configuration

| what | at |
| --- | --- |
| Virtual Cargo workspace with the native application and eight library crates. | Cargo.toml:1 |
| Vite development server port is 3000. | vite.config.mts:10 |
| Tauri bundling includes native sidecar resources. | src-tauri/tauri.conf.json:17 |
| Tauri delegates the webview build to pnpm. | src-tauri/tauri.conf.json:24 |
| Tauri launches Vite for development. | src-tauri/tauri.conf.json:26 |
| Vitest tests target the Node environment. | vitest.config.mts:16 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | in_daodan | from_docs | needs | also_in | before | whole_system | surface | port | port_in | note | platform | runner | scope | configured_in | launcher | evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | clash-verge@. |  | . | npm, install, --global, corepack | project | dichiarato | CONTRIBUTING.md:57 | npm install --global corepack | Installs Corepack when it is absent from the development environment. | not measured | yes | `{"tools": [{"name": "Node.js 26.14.0", "at": ".tool-versions:1"}]}` |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | clash-verge@. |  | . | corepack, enable | project | dichiarato | CONTRIBUTING.md:58 | corepack enable | Enables Corepack shims so the project can pick the pinned pnpm version. | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | clash-verge@. |  | . | pnpm, install, --frozen-lockfile | ci | dichiarato | .github/workflows/frontend-check.yml:42 | pnpm install --frozen-lockfile | Installs the JavaScript dependency graph from the lock file and executes the package prepare lifecycle. | not measured |  | `{"tools": [{"name": "Node.js 26.14.0", "at": ".tool-versions:1"}, {"name": "pnpm 12.25.1", "at": ".tool-versions:2"}]}` | CONTRIBUTING.md:68, .github/workflows/contract-parity.yml:69 |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares |  | Tauri desktop application | . | pnpm, run, prebuild | project | dichiarato | CONTRIBUTING.md:80 | pnpm run prebuild | Downloads and stages the native core, service, and bundle resources for the current target. | not measured | yes | `{"tools": [{"name": "Node.js 26.14.0", "at": ".tool-versions:1"}, {"name": "pnpm 12.25.1", "at": ".tool-versions:2"}]}` | package.json:16, .github/workflows/release.yml:240 | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/frontend-check.yml:42"}]` | yes |  |  |  |  |  |  |  |  |  |  |
| prepares |  | Tauri desktop application | . | pnpm, run, prebuild, --force | project | dichiarato | CONTRIBUTING.md:81 | pnpm run prebuild --force | Refreshes the previously downloaded native build resources. | not measured | yes | `{"tools": [{"name": "Node.js 26.14.0", "at": ".tool-versions:1"}, {"name": "pnpm 12.25.1", "at": ".tool-versions:2"}]}` |  | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/frontend-check.yml:42"}]` | yes |  |  |  |  |  |  |  |  |  |  |
| prepares |  | Tauri desktop application | . | pnpm, run, prebuild, ${{ matrix.target }} | ci | dichiarato | .github/workflows/release.yml:240 | pnpm run prebuild | Prepares the build resources for the platform target selected by the release matrix. | not measured |  | `{"tools": [{"name": "Node.js 26.14.0", "at": ".tool-versions:1"}, {"name": "pnpm 12.25.1", "at": ".tool-versions:2"}]}` |  | `[{"root": ".", "argv": ["pnpm", "i"], "declared_in": ".github/workflows/release.yml:239"}]` | yes |  |  |  |  |  |  |  |  |  |  |
| prepares | clash-verge@. |  | . | pnpm, i18n:types | project | dichiarato | package.json:29 | "i18n:types": "node scripts/generate-i18n-keys.mjs" | Regenerates TypeScript translation key declarations from the checked-in locale files. | not measured |  | `{"tools": [{"name": "Node.js 26.14.0", "at": ".tool-versions:1"}, {"name": "pnpm 12.25.1", "at": ".tool-versions:2"}]}` | .github/workflows/frontend-check.yml:46 | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/frontend-check.yml:42"}]` |  |  |  |  |  |  |  |  |  |  |  |
| prepares |  |  | . | pnpm, gen:contract | project | dichiarato | package.json:30 | "gen:contract": "node scripts/gen-contract.mjs" | Regenerates the TypeScript bindings exported from the Rust command contract. | not measured |  | `{"tools": [{"name": "Node.js 26.14.0", "at": ".tool-versions:1"}, {"name": "pnpm 12.25.1", "at": ".tool-versions:2"}, {"name": "Rust 1.100.1", "at": "rust-toolchain.toml:2"}, {"name": "Platform Tauri prerequisites", "at": "CONTRIBUTING.md:31"}]}` |  | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/frontend-check.yml:42"}, {"root": ".", "argv": ["pnpm", "run", "prebuild"], "declared_in": "CONTRIBUTING.md:80"}]` | yes |  |  |  |  |  |  |  |  |  |  |
| starts | clash-verge@. | React webview | . | pnpm, web:dev | project | dichiarato | package.json:13 | "web:dev": "vite" | Runs the Vite frontend by itself on port 3000. | not measured |  | `{"tools": [{"name": "Node.js 26.14.0", "at": ".tool-versions:1"}, {"name": "pnpm 12.25.1", "at": ".tool-versions:2"}]}` | CONTRIBUTING.md:97, src-tauri/tauri.conf.json:26 | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/frontend-check.yml:42"}]` |  | web | 3000 | vite.config.mts:10 | Native Tauri IPC is only available in the desktop host. |  |  |  |  |  |  |
| starts | clash-verge@. | React webview | . | pnpm, web:serve | project | dichiarato | package.json:15 | "web:serve": "vite preview" | Previews the built frontend through Vite. | not measured |  | `{"tools": [{"name": "Node.js 26.14.0", "at": ".tool-versions:1"}, {"name": "pnpm 12.25.1", "at": ".tool-versions:2"}]}` |  | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/frontend-check.yml:42"}, {"root": ".", "argv": ["pnpm", "run", "web:build"], "declared_in": "src-tauri/tauri.conf.json:24"}]` |  | web |  |  |  |  |  |  |  |  |  |
| starts |  | Tauri desktop application | . | pnpm, dev | project | dichiarato | package.json:7 | tauri dev | Starts the native desktop application in development mode. Tauri starts the Vite server automatically. | not measured |  | `{"tools": [{"name": "Node.js 26.14.0", "at": ".tool-versions:1"}, {"name": "pnpm 12.25.1", "at": ".tool-versions:2"}, {"name": "Rust 1.100.1", "at": "rust-toolchain.toml:2"}, {"name": "Platform Tauri prerequisites", "at": "CONTRIBUTING.md:31"}]}` | CONTRIBUTING.md:93, src-tauri/tauri.conf.json:26 | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/frontend-check.yml:42"}, {"root": ".", "argv": ["pnpm", "run", "prebuild"], "declared_in": "CONTRIBUTING.md:80"}]` | yes | webview | 3000 | src-tauri/tauri.conf.json:27 |  |  |  |  |  |  |  |
| debug |  | Tauri desktop application | . | pnpm, dev:tauri | project | dichiarato | package.json:8 | tauri dev -f tauri-dev | Starts the desktop app in development mode with the optional Tauri DevTools plugin enabled. | not measured |  | `{"tools": [{"name": "Node.js 26.14.0", "at": ".tool-versions:1"}, {"name": "pnpm 12.25.1", "at": ".tool-versions:2"}, {"name": "Rust 1.100.1", "at": "rust-toolchain.toml:2"}, {"name": "Platform Tauri prerequisites", "at": "CONTRIBUTING.md:31"}]}` | CONTRIBUTING.md:94, src-tauri/Cargo.toml:22 | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/frontend-check.yml:42"}, {"root": ".", "argv": ["pnpm", "run", "prebuild"], "declared_in": "CONTRIBUTING.md:80"}]` | yes | webview | 3000 | src-tauri/tauri.conf.json:27 |  |  |  |  |  |  |  |
| builds | clash-verge@. | React webview | . | pnpm, web:build | project | dichiarato | package.json:14 | tsrs -p . --noEmit && vite build | Type checks the frontend and emits the renderer bundle to dist. | not measured |  | `{"tools": [{"name": "Node.js 26.14.0", "at": ".tool-versions:1"}, {"name": "pnpm 12.25.1", "at": ".tool-versions:2"}]}` | src-tauri/tauri.conf.json:24 | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/frontend-check.yml:42"}]` |  |  |  |  |  |  |  |  |  |  |  |
| builds |  | Tauri desktop application | . | pnpm, build | project | dichiarato | package.json:9 | tauri build | Builds the Tauri desktop bundle. Tauri runs the renderer build before packaging. | not measured |  | `{"tools": [{"name": "Node.js 26.14.0", "at": ".tool-versions:1"}, {"name": "pnpm 12.25.1", "at": ".tool-versions:2"}, {"name": "Rust 1.100.1", "at": "rust-toolchain.toml:2"}, {"name": "Platform Tauri prerequisites", "at": "CONTRIBUTING.md:31"}]}` | CONTRIBUTING.md:104, src-tauri/tauri.conf.json:24 | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/frontend-check.yml:42"}, {"root": ".", "argv": ["pnpm", "run", "prebuild"], "declared_in": "CONTRIBUTING.md:80"}]` | yes |  |  |  |  |  |  |  |  |  |  |
| builds |  | Tauri desktop application | . | pnpm, build:fast | project | dichiarato | package.json:10 | tauri build -- --profile fast-release | Builds the desktop application with the Cargo fast-release profile for a shorter iteration. | not measured |  | `{"tools": [{"name": "Node.js 26.14.0", "at": ".tool-versions:1"}, {"name": "pnpm 12.25.1", "at": ".tool-versions:2"}, {"name": "Rust 1.100.1", "at": "rust-toolchain.toml:2"}, {"name": "Platform Tauri prerequisites", "at": "CONTRIBUTING.md:31"}]}` | CONTRIBUTING.md:110 | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/frontend-check.yml:42"}, {"root": ".", "argv": ["pnpm", "run", "prebuild"], "declared_in": "CONTRIBUTING.md:80"}]` | yes |  |  |  |  |  |  |  |  |  |  |
| builds |  | Tauri desktop application | . | pnpm, build:macos:debug | project | dichiarato | package.json:11 | tauri build --bundles app --config src-tauri/tauri.macos.debug.conf.json | Builds the macOS app bundle with the dedicated debug packaging override. | not measured |  | `{"tools": [{"name": "Node.js 26.14.0", "at": ".tool-versions:1"}, {"name": "pnpm 12.25.1", "at": ".tool-versions:2"}, {"name": "Rust 1.100.1", "at": "rust-toolchain.toml:2"}, {"name": "Platform Tauri prerequisites", "at": "CONTRIBUTING.md:31"}]}` |  | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/frontend-check.yml:42"}, {"root": ".", "argv": ["pnpm", "run", "prebuild"], "declared_in": "CONTRIBUTING.md:80"}]` | yes |  |  |  |  | macos |  |  |  |  |  |
| builds |  | Tauri desktop application | . | pnpm, build, --target, ${{ matrix.target }} | ci | dichiarato | .github/workflows/release.yml:395 | pnpm build --target | Builds a Linux ARM release bundle for the CI matrix target. | not measured |  | `{"tools": [{"name": "Node.js 26.14.0", "at": ".tool-versions:1"}, {"name": "pnpm 12.25.1", "at": ".tool-versions:2"}, {"name": "Rust 1.100.1", "at": "rust-toolchain.toml:2"}, {"name": "Platform Tauri prerequisites", "at": "CONTRIBUTING.md:31"}]}` |  | `[{"root": ".", "argv": ["pnpm", "i"], "declared_in": ".github/workflows/release.yml:338"}, {"root": ".", "argv": ["pnpm", "run", "prebuild", "${{ matrix.target }}"], "declared_in": ".github/workflows/release.yml:339"}]` | yes |  |  |  |  | linux |  |  |  |  |  |
| tests | clash-verge@. |  | . | pnpm, test | project | dichiarato | package.json:33 | "test": "vitest run" | Runs the one-shot frontend suite in Vitest’s Node environment. | not measured |  | `{"tools": [{"name": "Node.js 26.14.0", "at": ".tool-versions:1"}, {"name": "pnpm 12.25.1", "at": ".tool-versions:2"}]}` | .github/workflows/frontend-check.yml:62, CONTRIBUTING.md:160 | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/frontend-check.yml:42"}]` |  |  |  |  |  |  | vitest | unit | vitest.config.mts:16 |  |  |
| tests | clash-verge@. |  | . | pnpm, test:watch | project | dichiarato | package.json:34 | "test:watch": "vitest" | Runs the frontend suite interactively in Vitest watch mode. | not measured |  | `{"tools": [{"name": "Node.js 26.14.0", "at": ".tool-versions:1"}, {"name": "pnpm 12.25.1", "at": ".tool-versions:2"}]}` |  | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/frontend-check.yml:42"}]` |  |  |  |  |  |  | vitest | unit | vitest.config.mts:16 |  |  |
| tests | clash-verge@src-tauri |  | src-tauri | cargo, test, --all-features, --target, x86_64-pc-windows-msvc | ci | dichiarato | .github/workflows/lint-clippy.yml:70 | cargo test --all-features --target | Runs native Rust tests using the Windows target selected by the workflow. | not measured |  | `{"tools": [{"name": "Rust 1.100.1", "at": "rust-toolchain.toml:2"}, {"name": "Platform Tauri prerequisites", "at": "CONTRIBUTING.md:31"}, {"name": "Stable Rust with x86_64-pc-windows-msvc target", "at": ".github/workflows/lint-clippy.yml:44"}]}` | .github/workflows/lint-clippy.yml:26 |  |  |  |  |  |  | windows | cargo test | unit |  |  |  |
| builds |  |  | . |  | ci | dichiarato | .github/workflows/release.yml:243 | uses: tauri-apps/tauri-action@v1.0.0 | Packages the main release matrix through the Tauri GitHub Action. | not measured |  |  |  |  | yes |  |  |  |  |  |  |  |  | `{"tool": "tauri-apps/tauri-action@v1.0.0", "args": "--target ${{ matrix.target }}"}` |  |
| builds |  |  | . |  | ci | dichiarato | .github/workflows/release.yml:480 | uses: tauri-apps/tauri-action@v1.0.0 | Packages the Windows release variant that bundles a fixed WebView2 runtime. | not measured |  |  |  |  | yes |  |  |  |  |  |  |  |  | `{"tool": "tauri-apps/tauri-action@v1.0.0", "args": "--target ${{ matrix.target }}"}` |  |
| tests | clash-verge-draft |  | crates/clash-verge-draft | cargo, test | convention | dichiarato | crates/clash-verge-draft/Cargo.toml:2 | name = "clash-verge-draft" | Unit and integration tests of the draft crate. | not measured |  |  |  |  |  |  |  |  |  |  | cargo test | unit |  |  | crates/clash-verge-draft/tests/test_me.rs:12 |
| tests | clash-verge-task |  | crates/clash-verge-task | cargo, test | convention | dichiarato | crates/clash-verge-task/Cargo.toml:2 | name = "clash-verge-task" | Integration tests of the task drivers. | not measured |  |  |  |  |  |  |  |  |  |  | cargo test | unit |  |  | crates/clash-verge-task/tests/drivers.rs:60 |
| tests | clash-verge-limiter |  | crates/clash-verge-limiter | cargo, test | convention | dichiarato | crates/clash-verge-limiter/Cargo.toml:2 | name = "clash-verge-limiter" | Unit tests of the limiter. | not measured |  |  |  |  |  |  |  |  |  |  | cargo test | unit |  |  | crates/clash-verge-limiter/src/lib.rs:77 |
| tests | clash-verge-signal |  | crates/clash-verge-signal | cargo, test | convention | dichiarato | crates/clash-verge-signal/Cargo.toml:2 | name = "clash-verge-signal" | Unit tests of the signal bridge. | not measured |  |  |  |  |  |  |  |  |  |  | cargo test | unit |  |  | crates/clash-verge-signal/src/lib.rs:77 |
| builds | clash-verge-media-unlock |  | crates/clash-verge-media-unlock | cargo, build | convention | dichiarato | crates/clash-verge-media-unlock/Cargo.toml:2 | name = "clash-verge-media-unlock" | Builds the media-unlock crate, which has no tests. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | clash-verge-logging |  | crates/clash-verge-logging | cargo, build | convention | dichiarato | crates/clash-verge-logging/Cargo.toml:2 | name = "clash-verge-logging" | Builds the logging crate, which has no tests. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | tauri-plugin-clash-verge-sysinfo |  | crates/tauri-plugin-clash-verge-sysinfo | cargo, build | convention | dichiarato | crates/tauri-plugin-clash-verge-sysinfo/Cargo.toml:2 | name = "tauri-plugin-clash-verge-sysinfo" | Builds the sysinfo Tauri plugin, which has no tests. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | clash-verge-i18n |  | crates/clash-verge-i18n | cargo, build | convention | dichiarato | crates/clash-verge-i18n/Cargo.toml:2 | name = "clash-verge-i18n" | Builds the i18n crate, which has no tests. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | required | read_in | default_in | units | used_for | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| RUST_BACKTRACE | Development scripts set full Rust backtraces in their own environment. | no | no | package.json:7 | package.json:7 | clash-verge@. | starts, debug | `[{"where": "script", "how": "literal", "at": "package.json:7"}]` |
| NODE_OPTIONS | Desktop packaging scripts set a larger Node heap for the frontend bundle. | no | no | package.json:9 | package.json:9 | clash-verge@. | builds | `[{"where": "script", "how": "literal", "at": "package.json:9"}]` |

## 17. Logins

| unit | interface | method | has | what | external | account | at |
| --- | --- | --- | --- | --- | --- | --- | --- |
| clash-verge@. | React webview | external provider | pub async fn save_webdav_config | Stores user-supplied WebDAV connection settings for optional remote backup. The desktop application itself has no login prerequisite. | WebDAV server | `{"from": "external"}` | src-tauri/src/cmd/webdav.rs:11 |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Network engine and installed helper implementation | This checkout integrates separately produced binaries. Their internals are not represented. |
| Actual remote backup destinations and update availability | The app reads user-provided settings or remote release data at runtime. |
| Platform installer, window, and OS service behavior | Only source contracts and declared commands are checked; platform execution is not measured. |

### Of the graph

| what | why |
| --- | --- |
| The route table is representative. | Generated bindings cover additional Tauri commands and events; six exact command paths establish the frontend/backend boundary. |
| Bundled sidecar behavior is outside the graph. | The engine and platform service come from separately maintained binaries provisioned during prebuild. |
| User-defined profile and WebDAV destinations are deployment inputs. | The checkout establishes the call and persistent settings but cannot identify configured servers. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | The specialized macOS performance runner is maintained separately. | scripts/perf/GUIDE.md documents a local adapter and an external harness repository that owns its build and run commands. | outside_repository |
| clash-verge@. | The clean and portable commands in CONTRIBUTING.md have no corresponding package scripts. | The guide lists pnpm clean and pnpm portable, but the pinned package.json does not declare either script. | not_established |
|  | Native helper and sidecar runtime internals are external. | Prebuild stages these assets and Tauri bundles them; platform behavior is not executed in this reference. | outside_repository |
| clash-verge@. | Optional remote backup requires WebDAV connection settings. | save_webdav_config receives settings through the UI rather than bootstrap environment variables; a standard local dev run does not require an account. | external_account_required |
|  | Linters, formatting, publication, and signing are distinct from the lifecycle commands; so is pnpm gen:contract --check (.github/workflows/contract-parity.yml:80), which checks that the generated IPC bindings are up to date. | package.json and release workflows declare these tasks; they are outside starts, prepares, builds, tests, and debug. | other_kind |
| clash-verge@src-tauri | No dedicated starts command declared for clash-verge@src-tauri. | Root orchestration or workspace commands run at whole_system level; no module-scoped command is declared. | not_started |
