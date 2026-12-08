# EcoPaste (`ecopaste`)

Written by `python tests/references/case_pages.py` from the references in `examples/ecopaste/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/ayangweb/EcoPaste |
| commit | 5139d30b0f4c1309356a9b308c05092f1038bc9b |
| licence | Apache-2.0 |
| why | Local-first macOS and Windows clipboard manager. A React/Vite webview calls a Rust Tauri application that watches the system clipboard, stores indexed history in SQLite, exports local backup archives, and builds native release bundles in a four-target CI matrix. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 17 |
| flows | 8 |
| flow steps | 36 |
| modules | 2 |
| entry points | 8 |
| routes joined to callers | 6 |
| external calls | 3 |
| stores | 4 |
| declared commands | 14 |
| proposed commands | 0 |
| environment variables | 10 |
| of which secret | 3 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | members | proof | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EcoPaste | applicazione |  |  | Local clipboard history manager for macOS and Windows. | . | `[{"at": "src-tauri/tauri.conf.json:82", "has": "\"productName\": \"EcoPaste\""}]` |  |  |  |  |
| Clipboard webview | schermata |  | EcoPaste | React webview routes the clipboard window and related application screens. | src, vite.config.ts | `[{"at": "src/main.tsx:10", "has": "ReactDOM.createRoot"}]` |  |  |  |  |
| Native desktop application | applicazione |  | EcoPaste | Rust Tauri host initializes persistent settings, SQLite, clipboard monitoring and desktop controls. | src-tauri | `[{"at": "src-tauri/src/main.rs:5", "has": "eco_paste_lib::run()"}]` |  |  |  |  |
| Tauri command bridge | funzionalità |  | Native desktop application | Typed frontend wrappers and registered Rust Tauri handlers. | src/commands, src-tauri/src/commands, src-tauri/src/lib.rs | `[{"at": "src-tauri/src/lib.rs:97", "has": "tauri::generate_handler!"}]` |  |  |  |  |
| Clipboard watcher | funzionalità |  | Native desktop application | Watches clipboard changes, filters and normalizes clipboard content, and prevents duplicate writes. | src-tauri/src/clipboard | `[{"at": "src-tauri/src/clipboard/watcher.rs:261", "has": "fn on_clipboard_change"}]` |  |  |  |  |
| History repository | funzionalità |  | Native desktop application | Maintains local SQLite tables and supports history queries and deduplication. | src-tauri/src/db, src-tauri/migrations | `[{"at": "src-tauri/src/db/init.rs:26", "has": "sqlx::migrate!"}]` |  |  |  |  |
| Settings store | funzionalità |  | Native desktop application | Reads and atomically persists JSON settings and holds the native snapshot. | src-tauri/src/settings | `[{"at": "src-tauri/src/settings/store.rs:90", "has": "write_atomic(&path, &next)"}]` |  |  |  |  |
| Backup operations | funzionalità |  | Native desktop application | Exports local history and resources and supports import with merge or overwrite modes. | src-tauri/src/backup, src-tauri/src/commands/backup.rs | `[{"at": "src-tauri/src/backup/mod.rs:252", "has": "pub async fn import_history_backup"}]` |  |  |  |  |
| Release updater | lavoro a orario |  | Native desktop application | Checks selected release channels automatically according to settings and on explicit request. | src-tauri/src/update.rs, src-tauri/src/commands/update.rs | `[{"at": "src-tauri/src/update.rs:264", "has": "pub fn schedule_auto_check"}]` |  |  |  |  |
| Build and release automation | funzionalità |  | EcoPaste | Generates target icons, runs native checks and builds desktop release artifacts. | .github/workflows, scripts/buildIcon.ts, src-tauri/tauri.conf.json | `[{"at": ".github/workflows/release.yml:260", "has": "uses: tauri-apps/tauri-action@v1"}]` |  |  |  |  |
| Desktop user | attore | external |  | Copies text, images or files and uses the history window to retrieve an item. |  | `[{"at": "src/commands/index.ts:998", "has": "TAURI_COMMAND.PASTE_CLIPBOARD_ITEM"}]` |  |  |  |  |
| OS clipboard | servizio o API | external |  | Platform clipboard read and write service. |  | `[{"at": "src-tauri/src/clipboard/watcher.rs:301", "has": "self.reader.read_with_capture"}]` | provider | System clipboard | Native OS API |  |
| Local history database | database | external |  | SQLite file in the application data directory. |  | `[{"at": "src-tauri/src/db/path.rs:8", "has": "\"clipboard.db\""}]` | provider | Local history database | Embedded SQLite file |  |
| Local settings file | filesystem | external |  | JSON settings file in the app configuration directory. |  | `[{"at": "src-tauri/src/settings/store.rs:22", "has": "\"settings.json\""}]` |  |  |  |  |
| Backup archive | filesystem | external |  | A user-selected local EcoPaste backup archive. |  | `[{"at": "src-tauri/tauri.conf.json:54", "has": "\"name\": \"EcoPaste Backup\""}]` |  |  |  |  |
| EcoPaste release feed | servizio o API | external |  | Hosts stable, beta and nightly release metadata. |  | `[{"at": "src-tauri/src/update.rs:16", "has": "https://releases.ecopaste.cn/update?channel=stable"}]` | provider | Update metadata | HTTPS |  |
| Github Actions | servizio o API | external |  | Provides hosted PR checks and release builds. |  | `[{"at": ".github/workflows/release.yml:260", "has": "uses: tauri-apps/tauri-action@v1"}]` | provider | Continuous integration | CI workflow | github.actions |

## 4. Flows

### Native application initialization

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Desktop user, Native desktop application, Settings store, Local settings file, History repository, Clipboard watcher |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Desktop user | Launches the application. |

**Effects**

| node | what |
| --- | --- |
| Clipboard watcher | The native watcher is ready. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop user | Native desktop application | Native entry point | attiva | src-tauri/src/main.rs:5 | eco_paste_lib::run() |
| 2 | Native desktop application | Settings store | Initialize native settings | attiva | src-tauri/src/lib.rs:204 | settings::init(&handle) |
| 3 | Local settings file | Settings store | Persisted local settings | legge | src-tauri/src/settings/store.rs:155 | fs::read_to_string(path) |
| 4 | Native desktop application | History repository | Open and migrate database | attiva | src-tauri/src/lib.rs:211 | db::init(&handle_db) |
| 5 | Native desktop application | Clipboard watcher | Start clipboard monitoring | attiva | src-tauri/src/lib.rs:216 | clipboard::init(&handle_db) |

### Capture clipboard history

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | OS clipboard, Clipboard watcher, Settings store, History repository, Local history database, Clipboard webview |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | OS clipboard | The platform clipboard changes. |

**Effects**

| node | what |
| --- | --- |
| Clipboard webview | Receives an event indicating history changed. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | OS clipboard | Clipboard watcher | Clipboard change callback | attiva | src-tauri/src/clipboard/watcher.rs:261 | fn on_clipboard_change |
| 2 | OS clipboard | Clipboard watcher | Clipboard content | legge | src-tauri/src/clipboard/watcher.rs:301 | self.reader.read_with_capture |
| 3 | Settings store | Clipboard watcher | Current capture settings | trasferisce | src-tauri/src/clipboard/watcher.rs:296 | .map(\|s\| s.snapshot()) |
| 4 | Clipboard watcher | History repository | Normalized history entry | chiama | src-tauri/src/clipboard/watcher.rs:143 | upsert_item(pool, &item_to_write) |
| 5 | History repository | Local history database | Clipboard record | scrive | src-tauri/src/db/items.rs:106 | INSERT INTO clipboard_items |
| 6 | Clipboard watcher | Clipboard webview | Clipboard history update event | trasferisce | src-tauri/src/clipboard/watcher.rs:146 | CLIPBOARD_UPDATED_EVENT |

### Browse history and reuse an item

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Desktop user, Clipboard webview, Tauri command bridge, History repository, Local history database, OS clipboard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Desktop user | Opens the history list or chooses an item. |

**Effects**

| node | what |
| --- | --- |
| Desktop user | The selected item is pasted in the foreground application. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop user | Clipboard webview | Browse or select a history item | attiva | src/commands/index.ts:830 | export const listClipboardItems |
| 2 | Clipboard webview | Tauri command bridge | History query command | chiama | src/commands/index.ts:832 | TAURI_COMMAND.LIST_CLIPBOARD_ITEMS |
| 3 | Tauri command bridge | History repository | Filtered history page query | chiama | src-tauri/src/commands/clipboard.rs:530 | query_items_page |
| 4 | Local history database | History repository | Stored items and filtered count | legge | src-tauri/src/db/items.rs:155 | fetch_items(pool, q, keyword.clone()) |
| 5 | Clipboard webview | Tauri command bridge | Paste item command | chiama | src/commands/index.ts:998 | TAURI_COMMAND.PASTE_CLIPBOARD_ITEM |
| 6 | Tauri command bridge | OS clipboard | History item restored to system clipboard | scrive | src-tauri/src/commands/clipboard.rs:423 | write_to_clipboard |
| 7 | Tauri command bridge | Desktop user | Paste delivered to active application | trasferisce | src-tauri/src/commands/clipboard.rs:441 | simulate_paste() |

### Persist settings changes

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Clipboard webview, Tauri command bridge, Settings store, Local settings file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Clipboard webview | Edits a setting in the application. |

**Effects**

| node | what |
| --- | --- |
| Local settings file | Contains the updated settings snapshot. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Clipboard webview | Tauri command bridge | Settings patch | chiama | src/commands/index.ts:461 | TAURI_COMMAND.UPDATE_SETTINGS |
| 2 | Tauri command bridge | Settings store | Validate and apply patch to snapshot | chiama | src-tauri/src/commands/settings.rs:54 | app.state::<SettingsStore>().update |
| 3 | Settings store | Local settings file | Settings JSON | scrive | src-tauri/src/settings/store.rs:90 | write_atomic(&path, &next) |
| 4 | Tauri command bridge | Clipboard webview | Settings refresh event | trasferisce | src-tauri/src/commands/settings.rs:72 | emit_settings_updated |

### Export a local backup archive

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Clipboard webview, Tauri command bridge, Backup operations, Local history database, Backup archive |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Clipboard webview | Selects backup options and a file destination. |

**Effects**

| node | what |
| --- | --- |
| Backup archive | Contains the history backup. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Clipboard webview | Tauri command bridge | Export backup command | chiama | src/commands/index.ts:638 | TAURI_COMMAND.EXPORT_HISTORY_BACKUP |
| 2 | Tauri command bridge | Backup operations | Export history and resources | chiama | src-tauri/src/commands/backup.rs:49 | crate::backup::export_history_backup |
| 3 | Local history database | Backup operations | History data in SQLite | legge | src-tauri/src/backup/mod.rs:232 | checkpoint_database(pool) |
| 4 | Backup operations | Backup archive | Persist backup archive | scrive | src-tauri/src/backup/mod.rs:741 | temp.persist(target) |

### Restore history from a backup

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Clipboard webview, Tauri command bridge, Backup operations, Backup archive, Local history database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Clipboard webview | Selects an archive and an import mode. |

**Effects**

| node | what |
| --- | --- |
| Local history database | History is merged or replaced based on the chosen mode. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Clipboard webview | Tauri command bridge | Import backup command | chiama | src/commands/index.ts:720 | TAURI_COMMAND.IMPORT_HISTORY_BACKUP |
| 2 | Tauri command bridge | Backup operations | Validate and restore local archive | chiama | src-tauri/src/commands/backup.rs:85 | crate::backup::import_history_backup |
| 3 | Backup archive | Backup operations | Archive payload | legge | src-tauri/src/backup/mod.rs:262 | read_backup_payload |
| 4 | Backup operations | Local history database | Merge or overwrite history | scrive | src-tauri/src/backup/mod.rs:271 | overwrite_import(app, db, temp.path(), &options) |

### Check for new releases

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Settings store, Release updater, EcoPaste release feed |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Release updater | The configured automatic update check becomes due. |

**Effects**

| node | what |
| --- | --- |
| Release updater | Updates current release status if a release is found. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Settings store | Release updater | Update channel choices | trasferisce | src-tauri/src/update.rs:162 | app.state::<SettingsStore>().snapshot() |
| 2 | Release updater | EcoPaste release feed | Request release metadata | chiama | src-tauri/src/update.rs:175 | .check() |
| 3 | EcoPaste release feed | Release updater | Available release response | trasferisce | src-tauri/src/update.rs:180 | if let Some(update) = found |

### Package desktop releases

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico, devops |
| nodes | Github Actions, Build and release automation, Clipboard webview, Native desktop application |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | A release or nightly workflow enters its target build matrix. |

**Effects**

| node | what |
| --- | --- |
| Native desktop application | The workflow packages a platform release bundle. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Build and release automation | Tauri release action configured by matrix | attiva | .github/workflows/release.yml:260 | uses: tauri-apps/tauri-action@v1 |
| 2 | Build and release automation | Clipboard webview | Frontend build prerequisite | chiama | src-tauri/tauri.conf.json:36 | "beforeBuildCommand": "pnpm build" |
| 3 | Build and release automation | Native desktop application | Target-specific app packaging | chiama | .github/workflows/release.yml:268 | args: --target |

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

None.

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| eco-paste | module | app | webview | yes | . | pnpm | package.json | pnpm-lock.yaml | typescript, javascript, scss, html | `[{"tool": "node", "version": ">=20", "declared_in": "package.json:19"}, {"tool": "node", "version": "24", "declared_in": ".github/workflows/pr-check.yml:70"}, {"tool": "pnpm", "version": "10.33.1", "declared_in": "package.json:17"}]` | pnpm, React, Ant Design, Valtio, UnoCSS, Vite, TypeScript | React and Vite front end of the EcoPaste clipboard manager, shown in the Tauri webview. |
| EcoPaste | module | app | webview | yes | src-tauri | cargo | src-tauri/Cargo.toml | src-tauri/Cargo.lock | rust, sql | `[{"tool": "rust", "version": "1.96.0", "declared_in": "rust-toolchain.toml:2"}]` | Rust, Cargo, Tauri, Tokio, SQLx, SQLite, clipboard-rs | Rust Tauri application of EcoPaste that watches the system clipboard, stores history in SQLite and hosts the webview. |

## 7. Edges between modules

| kind | from | to | what | at | via |
| --- | --- | --- | --- | --- | --- |
| dependency | eco-paste | EcoPaste | Typed frontend wrappers invoke Tauri handlers. | src/commands/index.ts:832 | invoke |

## 8. External services and projects

| name | type | declared_in | used_by | registry |
| --- | --- | --- | --- | --- |
| OS clipboard | servizio o API | src-tauri/src/clipboard/watcher.rs:261 | src-tauri/src/clipboard/watcher.rs:301, src-tauri/src/commands/clipboard.rs:423 |  |
| EcoPaste release feed | servizio o API | src-tauri/src/update.rs:16 | src-tauri/src/update.rs:175 |  |
| Github Actions | servizio o API | .github/workflows/release.yml:260 | .github/workflows/release.yml | github.actions |

## 9. Entry points

### main

| module | what | symbol | at |
| --- | --- | --- | --- |
| eco-paste | Mounts the React app. | src/main.tsx | src/main.tsx:10 |
| EcoPaste | Native binary entry point. | src-tauri/src/main.rs::main | src-tauri/src/main.rs:4 |
| EcoPaste | Sets up the Rust desktop app and command registrations. | src-tauri/src/lib.rs::run | src-tauri/src/lib.rs:25 |

### event

| module | what | symbol | at |
| --- | --- | --- | --- |
| EcoPaste | Handles changes from the platform clipboard watcher. | src-tauri/src/clipboard/watcher.rs::on_clipboard_change | src-tauri/src/clipboard/watcher.rs:261 |
| EcoPaste | Emits clipboard://updated when history changes. |  | src-tauri/src/clipboard/watcher.rs:146 |

### scheduled

| module | what | symbol | at |
| --- | --- | --- | --- |
| EcoPaste | Starts the automatic release-check loop according to local settings. | src-tauri/src/update.rs::schedule_auto_check | src-tauri/src/update.rs:264 |

### test

| module | what | at | runner | scope |
| --- | --- | --- | --- | --- |
| EcoPaste | Rust test exercises capture and deduplication. | src-tauri/src/clipboard/watcher.rs:428 | cargo test | integration |
| EcoPaste | Updater unit tests. | src-tauri/src/update.rs:427 | cargo test | unit |

## 10. Routes and their callers

| method | path | what | caller | handler |
| --- | --- | --- | --- | --- |
| INVOKE | update_settings | Updates persistent application settings. | src/commands/index.ts:461 | src-tauri/src/commands/settings.rs:31 |
| INVOKE | check_for_updates | Checks configured updater channels. | src/commands/index.ts:506 | src-tauri/src/commands/update.rs:13 |
| INVOKE | export_history_backup | Exports a local history backup archive. | src/commands/index.ts:638 | src-tauri/src/commands/backup.rs:42 |
| INVOKE | import_history_backup | Imports a local history backup archive. | src/commands/index.ts:720 | src-tauri/src/commands/backup.rs:79 |
| INVOKE | list_clipboard_items | Reads a filtered page from local history. | src/commands/index.ts:832 | src-tauri/src/commands/clipboard.rs:520 |
| INVOKE | paste_clipboard_item | Pastes a chosen history item into the foreground application. | src/commands/index.ts:998 | src-tauri/src/commands/clipboard.rs:402 |

## 11. Calls to external services

| kind | method | to | what | caller | at |
| --- | --- | --- | --- | --- | --- |
| native read |  | OS clipboard |  | src-tauri/src/clipboard/watcher.rs:301 | src-tauri/src/clipboard/watcher.rs:301 |
| native write |  | OS clipboard |  | src-tauri/src/commands/clipboard.rs:423 | src-tauri/src/clipboard/write.rs:92 |
|  | GET | EcoPaste release feed | Fetches update metadata from one or more channels selected by the user. | src-tauri/src/update.rs:175 | src-tauri/src/update.rs:16 |

## 12. Stores

| store | kind | declared_in | reads | writes |
| --- | --- | --- | --- | --- |
| clipboard.db | sqlite | src-tauri/src/db/path.rs:8 | src-tauri/src/db/items.rs:155, src-tauri/src/commands/clipboard.rs:411 | src-tauri/src/db/items.rs:106 |
| settings.json | json | src-tauri/src/settings/store.rs:22 | src-tauri/src/settings/store.rs:155 | src-tauri/src/settings/store.rs:90 |
| Clipboard images | filesystem | src-tauri/src/clipboard/storage.rs:85 | src-tauri/src/clipboard/storage.rs:112 | src-tauri/src/clipboard/storage.rs:90, src-tauri/src/clipboard/storage.rs:115 |
| Backup archive | filesystem | src-tauri/tauri.conf.json:54 | src-tauri/src/backup/mod.rs:263 | src-tauri/src/backup/mod.rs:741 |

## 13. Configuration

| what | at |
| --- | --- |
| Vite development server uses port 1420 with strict port binding. | vite.config.ts:32 |
| Tauri delegates renderer compilation and icon generation to pnpm build. | src-tauri/tauri.conf.json:36 |
| Tauri launches pnpm dev for the development renderer. | src-tauri/tauri.conf.json:37 |
| Desktop packaging declares NSIS, DMG and app bundles. | src-tauri/tauri.conf.json:69 |
| SQLite migration declares clipboard_items. | src-tauri/migrations/0001_init.sql:20 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | in_daodan | from_docs | needs | also_in | before | surface | port | port_in | whole_system | targets | runner | scope | launcher |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | eco-paste |  | . | pnpm, install | project | dichiarato | CONTRIBUTING.md:78 | pnpm install | Installs JavaScript dependencies through the declared package manager and runs the package lifecycle hooks. | not measured | yes | `{"tools": [{"name": "Node.js 20 or newer", "at": "package.json:19"}, {"name": "pnpm 10.33.1", "at": "package.json:17"}]}` |  |  |  |  |  |  |  |  |  |  |
| prepares | eco-paste |  | . | pnpm, install, --frozen-lockfile | ci | dichiarato | .github/workflows/pr-check.yml:74 | pnpm install --frozen-lockfile | Installs locked frontend and build-tool dependencies in CI. | not measured |  | `{"tools": [{"name": "Node.js 20 or newer", "at": "package.json:19"}, {"name": "pnpm 10.33.1", "at": "package.json:17"}]}` | .github/workflows/pr-check.yml:112, .github/workflows/release.yml:187, .github/workflows/nightly.yml:197 |  |  |  |  |  |  |  |  |  |
| prepares | eco-paste | Native desktop application | . | pnpm, build:icon | project | dichiarato | package.json:27 | "build:icon": "tsx scripts/buildIcon.ts" | Generates Tauri icon assets from the logo selected for the platform. | not measured |  | `{"tools": [{"name": "Node.js 20 or newer", "at": "package.json:19"}, {"name": "pnpm 10.33.1", "at": "package.json:17"}]}` | .github/workflows/pr-check.yml:115, .github/workflows/release.yml:190, .github/workflows/nightly.yml:235 | `[{"argv": ["pnpm", "install"], "root": ".", "declared_in": "CONTRIBUTING.md:78"}]` |  |  |  |  |  |  |  |  |
| starts | eco-paste | Clipboard webview | . | pnpm, dev | project | dichiarato | package.json:23 | run-s build:icon dev:vite | Runs icon generation and then starts the Vite frontend. This is the hook called by Tauri development. | not measured |  | `{"tools": [{"name": "Node.js 20 or newer", "at": "package.json:19"}, {"name": "pnpm 10.33.1", "at": "package.json:17"}]}` | src-tauri/tauri.conf.json:37 | `[{"argv": ["pnpm", "install"], "root": ".", "declared_in": "CONTRIBUTING.md:78"}]` | web | 1420 | vite.config.ts:32 |  |  |  |  |  |
| starts | eco-paste | Clipboard webview | . | pnpm, dev:vite | project | dichiarato | package.json:26 | "dev:vite": "vite" | Runs the Vite frontend without the icon step or native Tauri host. | not measured |  | `{"tools": [{"name": "Node.js 20 or newer", "at": "package.json:19"}, {"name": "pnpm 10.33.1", "at": "package.json:17"}]}` |  | `[{"argv": ["pnpm", "install"], "root": ".", "declared_in": "CONTRIBUTING.md:78"}]` | web | 1420 | vite.config.ts:32 |  |  |  |  |  |
| starts | eco-paste | Clipboard webview | . | pnpm, preview | project | dichiarato | package.json:29 | "preview": "vite preview" | Previews the built renderer through Vite. Desktop clipboard IPC requires the native app. | not measured |  | `{"tools": [{"name": "Node.js 20 or newer", "at": "package.json:19"}, {"name": "pnpm 10.33.1", "at": "package.json:17"}]}` |  | `[{"argv": ["pnpm", "install"], "root": ".", "declared_in": "CONTRIBUTING.md:78"}, {"argv": ["pnpm", "build:vite"], "root": ".", "declared_in": "package.json:28"}]` | web |  |  |  |  |  |  |  |
| starts |  | Native desktop application | . | pnpm, tauri, dev | project | dichiarato | CONTRIBUTING.md:84 | pnpm tauri dev | Starts the native desktop development application and runs pnpm dev through the Tauri hook. | not measured | yes | `{"tools": [{"name": "Node.js 20 or newer", "at": "package.json:19"}, {"name": "pnpm 10.33.1", "at": "package.json:17"}, {"name": "Rust 1.96.0", "at": "rust-toolchain.toml:2"}, {"name": "Tauri platform prerequisites for macOS or Windows", "at": "CONTRIBUTING.md:70"}]}` | src-tauri/tauri.conf.json:37 | `[{"argv": ["pnpm", "install"], "root": ".", "declared_in": "CONTRIBUTING.md:78"}]` | webview | 1420 | src-tauri/tauri.conf.json:38 | yes | eco-paste, EcoPaste |  |  |  |
| builds | eco-paste | Clipboard webview | . | pnpm, build:vite | project | dichiarato | package.json:28 | "build:vite": "vite build" | Compiles the frontend renderer assets through Vite. | not measured |  | `{"tools": [{"name": "Node.js 20 or newer", "at": "package.json:19"}, {"name": "pnpm 10.33.1", "at": "package.json:17"}]}` |  | `[{"argv": ["pnpm", "install"], "root": ".", "declared_in": "CONTRIBUTING.md:78"}]` |  |  |  |  |  |  |  |  |
| builds | eco-paste | Clipboard webview | . | pnpm, build | project | dichiarato | package.json:24 | run-s tsc build:* | Type checks the frontend, generates Tauri icons and builds the renderer assets. | not measured |  | `{"tools": [{"name": "Node.js 20 or newer", "at": "package.json:19"}, {"name": "pnpm 10.33.1", "at": "package.json:17"}]}` | src-tauri/tauri.conf.json:36 | `[{"argv": ["pnpm", "install"], "root": ".", "declared_in": "CONTRIBUTING.md:78"}]` |  |  |  |  |  |  |  |  |
| builds |  | Native desktop application | . | pnpm, tauri, build | project | dichiarato | CONTRIBUTING.md:90 | pnpm tauri build | Builds the platform desktop package. Tauri first runs pnpm build for the renderer and assets. | not measured | yes | `{"tools": [{"name": "Node.js 20 or newer", "at": "package.json:19"}, {"name": "pnpm 10.33.1", "at": "package.json:17"}, {"name": "Rust 1.96.0", "at": "rust-toolchain.toml:2"}, {"name": "Tauri platform prerequisites for macOS or Windows", "at": "CONTRIBUTING.md:70"}]}` | src-tauri/tauri.conf.json:36, src-tauri/tauri.conf.json:69 | `[{"argv": ["pnpm", "install"], "root": ".", "declared_in": "CONTRIBUTING.md:78"}]` |  |  |  | yes |  |  |  |  |
| tests | EcoPaste |  | src-tauri | cargo, test | project | dichiarato | CONTRIBUTING.md:108 | cargo test | Runs the Rust tests from the native crate directory. | not measured | yes | `{"tools": [{"name": "Node.js 20 or newer", "at": "package.json:19"}, {"name": "pnpm 10.33.1", "at": "package.json:17"}, {"name": "Rust 1.96.0", "at": "rust-toolchain.toml:2"}, {"name": "Tauri platform prerequisites for macOS or Windows", "at": "CONTRIBUTING.md:70"}]}` |  | `[{"argv": ["pnpm", "install"], "root": ".", "declared_in": "CONTRIBUTING.md:78"}, {"argv": ["pnpm", "build:icon"], "root": ".", "declared_in": "package.json:27"}]` |  |  |  |  |  | cargo test | unit |  |
| tests | EcoPaste |  | src-tauri | cargo, test, --all-targets, --all-features | ci | dichiarato | .github/workflows/pr-check.yml:134 | cargo test --all-targets --all-features | Runs the all-target and all-feature native tests on the macOS and Windows PR matrix. | not measured |  | `{"tools": [{"name": "Node.js 20 or newer", "at": "package.json:19"}, {"name": "pnpm 10.33.1", "at": "package.json:17"}, {"name": "Rust 1.96.0", "at": "rust-toolchain.toml:2"}, {"name": "Tauri platform prerequisites for macOS or Windows", "at": "CONTRIBUTING.md:70"}]}` | .github/workflows/pr-check.yml:117 | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "root": ".", "declared_in": ".github/workflows/pr-check.yml:112"}, {"argv": ["pnpm", "build:icon"], "root": ".", "declared_in": ".github/workflows/pr-check.yml:115"}]` |  |  |  |  |  | cargo test | unit |  |
| builds |  | Native desktop application | . |  | ci | dichiarato | .github/workflows/release.yml:260 | uses: tauri-apps/tauri-action@v1 | Builds and uploads the release desktop artifacts for the selected target. | not measured |  | `{"tools": [{"name": "Node.js 20 or newer", "at": "package.json:19"}, {"name": "pnpm 10.33.1", "at": "package.json:17"}, {"name": "Rust 1.96.0", "at": "rust-toolchain.toml:2"}, {"name": "Tauri platform prerequisites for macOS or Windows", "at": "CONTRIBUTING.md:70"}], "env": [{"name": "GITHUB_TOKEN", "at": ".github/workflows/release.yml:263"}, {"name": "TAURI_SIGNING_PRIVATE_KEY", "at": ".github/workflows/release.yml:265"}, {"name": "TAURI_SIGNING_PRIVATE_KEY_PASSWORD", "at": ".github/workflows/release.yml:266"}]}` | .github/workflows/release.yml:268, .github/workflows/release.yml:175 | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "root": ".", "declared_in": ".github/workflows/release.yml:187"}, {"argv": ["pnpm", "build:icon"], "root": ".", "declared_in": ".github/workflows/release.yml:190"}]` |  |  |  | yes |  |  |  | `{"type": "Github Actions step", "action": "tauri-apps/tauri-action@v1", "job": "build-app", "args": "--target ${{ matrix.target }}", "platforms": ["macOS Apple Silicon", "macOS Intel", "Windows x64", "Windows ARM64"]}` |
| builds |  | Native desktop application | . |  | ci | dichiarato | .github/workflows/nightly.yml:245 | uses: tauri-apps/tauri-action@v1 | Builds and uploads the nightly desktop artifacts for the selected target. | not measured |  | `{"tools": [{"name": "Node.js 20 or newer", "at": "package.json:19"}, {"name": "pnpm 10.33.1", "at": "package.json:17"}, {"name": "Rust 1.96.0", "at": "rust-toolchain.toml:2"}, {"name": "Tauri platform prerequisites for macOS or Windows", "at": "CONTRIBUTING.md:70"}], "env": [{"name": "GITHUB_TOKEN", "at": ".github/workflows/nightly.yml:248"}, {"name": "TAURI_SIGNING_PRIVATE_KEY", "at": ".github/workflows/nightly.yml:250"}, {"name": "TAURI_SIGNING_PRIVATE_KEY_PASSWORD", "at": ".github/workflows/nightly.yml:251"}]}` | .github/workflows/nightly.yml:253, .github/workflows/nightly.yml:185 | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "root": ".", "declared_in": ".github/workflows/nightly.yml:197"}, {"argv": ["pnpm", "build:icon"], "root": ".", "declared_in": ".github/workflows/nightly.yml:235"}]` |  |  |  | yes |  |  |  | `{"type": "Github Actions step", "action": "tauri-apps/tauri-action@v1", "job": "build-app", "args": "--target ${{ matrix.target }}", "platforms": ["macOS Apple Silicon", "macOS Intel", "Windows x64", "Windows ARM64"]}` |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | required | read_in | default_in | units | used_for | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PLATFORM | Overrides host-platform detection for icon generation. | no | no | scripts/buildIcon.ts:6 | scripts/buildIcon.ts:6 | eco-paste | prepares, builds | `[{"where": "ci", "how": "reference", "at": ".github/workflows/pr-check.yml:117"}, {"where": "ci", "how": "reference", "at": ".github/workflows/release.yml:192"}]` |
| TAURI_DEV_HOST | Optional Tauri development host override. Vite binds the development port 1420 and uses HMR port 1421 when a host is provided. | no | no | vite.config.ts:6 | vite.config.ts:31 | eco-paste | starts, debug |  |
| ECOPASTE_UPDATE_ENDPOINT | Optional runtime override of the stable update metadata endpoint. | no | no | src-tauri/src/update.rs:313 | src-tauri/src/update.rs:16 | EcoPaste | starts |  |
| ECOPASTE_UPDATE_BETA_ENDPOINT | Optional runtime override of the beta update metadata endpoint. | no | no | src-tauri/src/update.rs:315 | src-tauri/src/update.rs:17 | EcoPaste | starts |  |
| ECOPASTE_UPDATE_NIGHTLY_ENDPOINT | Optional runtime override of the nightly update metadata endpoint. | no | no | src-tauri/src/update.rs:317 | src-tauri/src/update.rs:18 | EcoPaste | starts |  |
| TAURI_UPDATER_PUBLIC_KEY | Optional verification public-key override for the updater. | no | no | src-tauri/src/lib.rs:83 | src-tauri/tauri.conf.json:76 | EcoPaste | starts |  |
| TAURI_SIGNING_PUBLIC_KEY | Fallback verification public-key override when the first environment variable is absent. | no | no | src-tauri/src/lib.rs:84 | src-tauri/tauri.conf.json:76 | EcoPaste | starts |  |
| GITHUB_TOKEN | Allows the CI release step to upload artifacts to the GitHub release. | yes | yes | .github/workflows/release.yml:263, .github/workflows/nightly.yml:248 |  | EcoPaste | builds, release | `[{"where": "ci", "how": "secret", "at": ".github/workflows/release.yml:263"}, {"where": "ci", "how": "secret", "at": ".github/workflows/nightly.yml:248"}]` |
| TAURI_SIGNING_PRIVATE_KEY | Signs updater artifacts during CI packaging. | yes | yes | .github/workflows/release.yml:265, .github/workflows/nightly.yml:250 |  | EcoPaste | builds, release | `[{"where": "ci", "how": "secret", "at": ".github/workflows/release.yml:265"}, {"where": "ci", "how": "secret", "at": ".github/workflows/nightly.yml:250"}]` |
| TAURI_SIGNING_PRIVATE_KEY_PASSWORD | Unlocks the CI signing key when it is password protected. | yes | no | .github/workflows/release.yml:266, .github/workflows/nightly.yml:251 |  | EcoPaste | builds, release | `[{"where": "ci", "how": "secret", "at": ".github/workflows/release.yml:266"}, {"where": "ci", "how": "secret", "at": ".github/workflows/nightly.yml:251"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Operating-system clipboard content and application data are not measured. | They depend on the user’s running applications, permissions and device. |
| Release service implementation is outside this checkout. | The updater specifies endpoints and consumes release metadata; the server implementation is not present. |

### Of the graph

| what | why |
| --- | --- |
| Tauri route coverage is representative. | Six exact command links cover history, settings, backups and updater; the complete registration is in src-tauri/src/lib.rs. |
| Actual system clipboard content and backups are runtime data. | Only static boundaries and persistence structures are modeled. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| eco-paste | Frontend PR checks run Biome and TypeScript. | The root package does not declare a JavaScript test runner; cargo test covers the native project. | no_tests |
|  | No debugger launch configuration was identified. | The documented pnpm tauri dev launches development mode; the checked-in editor files provide settings and recommendations. | no_debug |
| EcoPaste | Clipboard history is available without a service account. | The application stores history locally. Optional archive protection applies to files, while CI uses separate signing credentials. | no_login |
|  | Publication, version bumping and static checks have separate commands. | The manifests and workflows declare release-it, Biome, rustfmt, Clippy, and TypeScript checks outside these lifecycle command records. | other_kind |
