# Beekeeper Studio (`beekeeper-studio`)

Written by `python tests/references/case_pages.py` from the references in `examples/beekeeper-studio/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/beekeeper-studio/beekeeper-studio |
| commit | ec4c91edbf5ae8dd22be572a5e748fceba35498f |
| licence | GPL-3.0-or-later (LICENSE.md); Commercial (**/src-commercial); AGPL-3.0-only OR Commercial (apps/ui-kit/LICENSE); MIT declared by the root and HTML example package.json manifests |
| why | Cross-platform Electron and Vue 2 SQL editor and database manager monorepo with a dedicated Node UtilityProcess worker for 20+ database engines, a local TypeORM SQLite app store, team cloud workspace sync, plugin and theme registries, and a reusable UI component library. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 37 |
| flows | 13 |
| flow steps | 57 |
| modules | 5 |
| entry points | 40 |
| routes joined to callers | 3 |
| external calls | 12 |
| stores | 5 |
| declared commands | 30 |
| proposed commands | 0 |
| environment variables | 24 |
| of which secret | 9 |
| logins | 1 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Beekeeper Studio | altro |  |  |  | Cross-platform Electron and Vue 2 SQL editor and database management desktop application with an isolated Node UtilityProcess worker for 20+ database engines, a local SQLite application database, optional cloud team workspace synchronization, plugin and theme registries, and a reusable UI component library. | . | `[{"at": "README.md:5", "has": "# Beekeeper Studio"}, {"at": "apps/studio/package.json:2", "has": "\"name\": \"beekeeper-studio\""}]` |  |  |  |  |  |
| Desktop shell | applicazione |  | Beekeeper Studio | Desktop computer | Electron main process and preload bridge that manages native windows, custom app://, plugin://, and theme:// protocols, native menus, clipboard, file save dialogs, utility process lifecycle, and automatic updates. | apps/studio/src-commercial/entrypoints/main.ts, apps/studio/src-commercial/entrypoints/preload.ts, apps/studio/src/background, apps/studio/src/backend/lib/FileHelpers.ts, apps/studio/src/backend/lib/security.ts, apps/studio/esbuild.mjs, apps/studio/electron-builder-config.js, apps/studio/build, apps/studio/extra_resources | `[{"at": "apps/studio/src-commercial/entrypoints/main.ts:69", "has": "electron.utilityProcess.fork("}, {"at": "apps/studio/src/background/WindowBuilder.ts:91", "has": "this.win = new BrowserWindow({"}]` |  |  |  |  |  |
| Renderer UI | applicazione |  | Beekeeper Studio | Desktop computer | Vue 2 and Vuex desktop interface served by Vite in development or app:// in production, providing connection forms, multi-tab SQL and NoSQL editors, table grids, import/export/backup wizards, cloud workspace sync, and plugin/theme management. | apps/studio/index.html, apps/studio/src-commercial/entrypoints/renderer.ts, apps/studio/src/App.vue, apps/studio/src/components, apps/studio/src/store, apps/studio/src/plugins, apps/studio/src/mixins, apps/studio/src/filters, apps/studio/src/assets, apps/studio/src/frontend, apps/studio/src/@types, apps/studio/public, apps/studio/vite.config.mjs | `[{"at": "apps/studio/index.html:27", "has": "src-commercial/entrypoints/renderer.ts"}, {"at": "apps/studio/src/App.vue:10", "has": "<connection-interface v-if=\"!connected\" />"}]` |  |  |  |  |  |
| Database and service worker | servizio o API |  | Beekeeper Studio | Desktop computer | Electron UtilityProcess worker receiving MessagePort RPC calls from the renderer to run database drivers, SSH tunnels, SQL queries, file imports/exports, CLI backups, TypeORM SQLite persistence, plugin/theme registries, and driver dependency downloads. | apps/studio/src-commercial/entrypoints/utility.ts, apps/studio/src-commercial/backend, apps/studio/src/handlers, apps/studio/src/services, apps/studio/src/lib, apps/studio/src/shared, apps/studio/src/common, apps/studio/src/config, apps/studio/src/types.ts, apps/studio/src/typings, apps/studio/src/backend/lib/OfflineLicense.ts, apps/studio/src/backend/lib/objectimport | `[{"at": "apps/studio/src-commercial/entrypoints/utility.ts:85", "has": "export const handlers: Handlers = {"}, {"at": "apps/studio/src-commercial/entrypoints/utility.ts:154", "has": "async function runHandler("}]` |  |  |  |  |  |
| Local application database | database |  | Beekeeper Studio | Application data folder | Local SQLite database (app.db or app-dev.db) managed by TypeORM and better-sqlite3 with 24 entities and schema migrations storing saved connections, favorite queries, tabs, user settings, cloud credentials, licenses, and extension caches. | apps/studio/src/common/appdb, apps/studio/src/migration | `[{"at": "apps/studio/src/common/appdb/Connection.ts:71", "has": "type: 'better-sqlite3'"}, {"at": "apps/studio/src/common/platform_info/mainPlatformInfo.ts:133", "has": "appDbPath: join(userDirectory, isDevEnv ? 'app-dev.db' : 'app.db')"}]` |  |  |  |  |  |
| UI Kit library | altro |  | Beekeeper Studio |  | Publishable @beekeeperstudio/ui-kit component library providing CodeMirror 6 SQL/text/data editors, Tabulator table grids, entity lists, trees, and context menus for Vue 2 and Web Components, along with HTML and React usage examples. | apps/ui-kit | `[{"at": "apps/ui-kit/package.json:2", "has": "\"name\": \"@beekeeperstudio/ui-kit\""}, {"at": "apps/ui-kit/vite.config.vue.ts:25", "has": "index: resolve(__dirname, \"lib/index.ts\")"}]` |  |  |  |  |  |
| Build, test, and release automation | altro |  | Beekeeper Studio |  | pnpm workspace configuration, GitHub Actions CI and release workflows, Vitest unit/integration and Playwright E2E test suites, Docker database fixtures for 20+ engines, and release helper scripts. | .github, .vscode, .husky, bin, dev, docker-compose.yml, package.json, pnpm-workspace.yaml, pnpm-lock.yaml, mise.toml, .nvmrc, tsconfig.base.json, apps/studio/tests, apps/studio/e2e, apps/studio/package.json | `[{"at": "pnpm-workspace.yaml:2", "has": "- apps/*"}, {"at": ".github/workflows/studio-test.yml:1", "has": "name: Studio Tests"}]` |  |  |  |  |  |
| Documentation site | altro |  | Beekeeper Studio |  | MkDocs Material documentation site and custom Python link-validation hook deployed via GitHub Actions. | docs, mkdocs.yml, requirements.txt, bin/mkdocs_hooks | `[{"at": "mkdocs.yml:33", "has": "bin/mkdocs_hooks/check_site_links.py"}, {"at": ".github/workflows/docs-check.yml:37", "has": "python -m mkdocs build --strict"}]` |  |  |  |  |  |
| Window and protocol host | funzionalità |  | Desktop shell |  | Creates BrowserWindows, registers app://, plugin://, and theme:// protocols, forks the UtilityProcess, wires MessageChannel ports between renderer and worker, and handles window/menu/clipboard/file-save IPC channels. | apps/studio/src-commercial/entrypoints/main.ts, apps/studio/src-commercial/entrypoints/preload.ts, apps/studio/src/background/WindowBuilder.ts, apps/studio/src/background/lib/electron/ProtocolBuilder.ts, apps/studio/src/background/lib/electron/ThemeProtocol.ts, apps/studio/src/background/NativeMenuBuilder.ts, apps/studio/src/background/NativeMenuActionHandlers.ts, apps/studio/src/background/lib/electron/WindowCloseGuard.ts, apps/studio/src/background/lib/electron/safeOpenExternal.ts, apps/studio/src/backend/lib/FileHelpers.ts, apps/studio/src/backend/lib/security.ts | `[{"at": "apps/studio/src/background/WindowBuilder.ts:213", "has": "await this.win.loadURL(this.appUrl)"}, {"at": "apps/studio/src/background/lib/electron/ProtocolBuilder.ts:35", "has": "protocol.registerBufferProtocol("}]` |  |  |  |  |  |
| Auto-updater | funzionalità |  | Desktop shell |  | Periodic and renderer-triggered electron-updater controller checking GitHub Releases, downloading installers, and restarting the desktop application to apply updates. | apps/studio/src/background/update_manager.ts, apps/studio/src/vendor/electron-builder/PickyMacUpdater.ts | `[{"at": "apps/studio/src/background/update_manager.ts:39", "has": "autoUpdater.checkForUpdates()"}, {"at": "apps/studio/src/background/update_manager.ts:97", "has": "autoUpdater.downloadUpdate()"}]` |  |  |  |  |  |
| Connection screen | schermata |  | Renderer UI | Desktop computer | Initial connection configuration screen where users pick a database engine, enter connection and SSH/SSL/cloud auth parameters, test connectivity, save connections, and launch database sessions. | apps/studio/src/components/ConnectionInterface.vue, apps/studio/src/components/connection | `[{"at": "apps/studio/src/components/ConnectionInterface.vue:597", "has": "async submit() {"}, {"at": "apps/studio/src/components/ConnectionInterface.vue:629", "has": "async testConnection() {"}]` |  |  |  |  |  |
| Query editor and workspace screen | schermata |  | Renderer UI | Desktop computer | Main connected workspace featuring schema sidebar, SQL/MongoDB/Redis query editor tabs, Tabulator table data viewer with inline edits, schema builder, and isolated plugin views. | apps/studio/src/components/CoreInterface.vue, apps/studio/src/components/CoreTabs.vue, apps/studio/src/components/TabQueryEditor.vue, apps/studio/src/components/TabShell.vue, apps/studio/src/components/TabPluginShell.vue, apps/studio/src/components/TabTableBuilder.vue, apps/studio/src/components/TabTableProperties.vue, apps/studio/src/components/sidebar, apps/studio/src/components/editor, apps/studio/src/components/tableview, apps/studio/src/components/tableinfo | `[{"at": "apps/studio/src/components/TabQueryEditor.vue:1688", "has": "async submitCurrentQuery() {"}, {"at": "apps/studio/src/components/tableview/TableTable.vue:1902", "has": "const result = await this.connection.applyChanges(payload);"}]` |  |  |  |  |  |
| Data import, export, and backup screens | schermata |  | Renderer UI | Desktop computer | Wizard tabs and modals for exporting query results or tables to CSV/JSON/JSONL/SQL, importing files into tables, and running native database backup/restore commands. | apps/studio/src/components/TabImportTable.vue, apps/studio/src/components/TabDatabaseBackup.vue, apps/studio/src/components/importtable, apps/studio/src/components/export, apps/studio/src/components/backup, apps/studio/src/components/importexportdatabase | `[{"at": "apps/studio/src/components/TabImportTable.vue:310", "has": "this.$util.send('import/init'"}, {"at": "apps/studio/src/components/export/ExportManager.vue:60", "has": "this.$util.send('export/add'"}]` |  |  |  |  |  |
| Workspace sign-in and license modals | schermata |  | Renderer UI | Desktop computer | Modals for authenticating into Beekeeper Studio Cloud team workspaces, creating or managing cloud workspaces, and entering or inspecting commercial license keys. | apps/studio/src/components/data/WorkspaceSignInModal.vue, apps/studio/src/components/ultimate/EnterLicenseModal.vue, apps/studio/src/components/ultimate/LicenseInformation.vue, apps/studio/src/components/license, apps/studio/src/components/data/WorkspaceCreateModal.vue, apps/studio/src/components/data/WorkspaceRenameModal.vue, apps/studio/src/components/data/WorkspaceDeleteModal.vue, apps/studio/src/components/upsell | `[{"at": "apps/studio/src/components/data/WorkspaceSignInModal.vue:7", "has": "<form @submit.prevent=\"login\">"}, {"at": "apps/studio/src/components/ultimate/EnterLicenseModal.vue:3", "has": "<form @submit.prevent=\"submitLicense\">"}]` |  |  |  |  |  |
| Plugin, theme, and settings modals | schermata |  | Renderer UI | Desktop computer | Configuration and extension dialogs for browsing and installing plugins and themes, triggering on-demand driver dependency downloads (Oracle Instant Client), editing INI settings, and responding to auto-update notifications. | apps/studio/src/components/plugins, apps/studio/src/components/common/modals/PluginsConfig.vue, apps/studio/src/components/common/modals/ThemesConfig.vue, apps/studio/src/components/common/modals/ThemePlaygroundModal.vue, apps/studio/src/components/common/modals/ConfigModal.vue, apps/studio/src/components/common/form/AutoDownloadButton.vue, apps/studio/src/components/AutoUpdater.vue | `[{"at": "apps/studio/src/components/common/modals/PluginsConfig.vue:408", "has": "await this.$plugin.install(id);"}, {"at": "apps/studio/src/components/AutoUpdater.vue:19", "has": "window.main.updaterReady();"}]` |  |  |  |  |  |
| State store and cloud sync | funzionalità |  | Renderer UI |  | Vuex store, ElectronUtilityConnectionClient MessagePort proxy, WebPluginManager, Axios CloudClient, and DataManager periodic poller coordinating local persistence and Beekeeper Studio Cloud synchronization. | apps/studio/src/store, apps/studio/src/lib/cloud, apps/studio/src/lib/utility, apps/studio/src/components/data/DataManager.vue, apps/studio/src/services/plugin/web | `[{"at": "apps/studio/src/store/index.ts:576", "has": "Vue.prototype.$util.send('conn/create'"}, {"at": "apps/studio/src/components/data/DataManager.vue:21", "has": "setInterval(this.poll"}]` |  |  |  |  |  |
| Database connection and query handlers | servizio o API |  | Database and service worker |  | UtilityProcess RPC handlers opening database connections across 20+ drivers with optional SSH tunnels and AWS/Azure/GCP auth, executing SQL/NoSQL queries, inspecting schemas, and applying table edits. | apps/studio/src-commercial/backend/handlers/connHandlers.ts, apps/studio/src/handlers/queryHandlers.ts, apps/studio/src-commercial/backend/handlers/awsHandlers.ts, apps/studio/src-commercial/backend/lib/db, apps/studio/src-commercial/backend/lib/connection-provider.ts, apps/studio/src/lib/db, apps/studio/src/lib/ssh | `[{"at": "apps/studio/src-commercial/backend/handlers/connHandlers.ts:178", "has": "'conn/create': async function("}, {"at": "apps/studio/src/handlers/queryHandlers.ts:13", "has": "'query/execute': async function("}]` |  |  |  |  |  |
| Import, export, and backup handlers | servizio o API |  | Database and service worker |  | UtilityProcess RPC handlers streaming table exports to disk, parsing CSV/JSON/JSONL/Excel files for bulk table import, and spawning external database backup/restore CLI binaries. | apps/studio/src-commercial/backend/handlers/exportHandlers.ts, apps/studio/src-commercial/backend/handlers/importHandlers.ts, apps/studio/src-commercial/backend/handlers/backupHandlers.ts, apps/studio/src-commercial/backend/handlers/cliHandlers.ts, apps/studio/src/lib/export, apps/studio/src-commercial/backend/lib/import, apps/studio/src/backend/lib/objectimport | `[{"at": "apps/studio/src-commercial/backend/handlers/exportHandlers.ts:53", "has": "'export/add': async function("}, {"at": "apps/studio/src-commercial/backend/handlers/backupHandlers.ts:42", "has": "state(sId).backupProc = spawn("}]` |  |  |  |  |  |
| App database, config, and license handlers | servizio o API |  | Database and service worker |  | UtilityProcess RPC handlers executing CRUD operations against the local TypeORM SQLite database, validating offline/online licenses, managing user PIN locks, and reading/writing INI configuration files. | apps/studio/src/handlers/appDbHandlers.ts, apps/studio/src/handlers/licenseHandlers.ts, apps/studio/src/handlers/configHandlers.ts, apps/studio/src/handlers/workspaceHandlers.ts, apps/studio/src/handlers/lockHandlers.ts, apps/studio/src/handlers/tabHistoryHandlers.ts, apps/studio/src/handlers/formatterPresetHandlers.ts, apps/studio/src/handlers/fileHandlers.ts, apps/studio/src/handlers/tempHandlers.ts, apps/studio/src/backend/lib/OfflineLicense.ts, apps/studio/src/common/bksConfig | `[{"at": "apps/studio/src/handlers/appDbHandlers.ts:209", "has": "export const AppDbHandlers = {"}, {"at": "apps/studio/src/handlers/licenseHandlers.ts:18", "has": "\"license/createTrialLicense\": async function"}]` |  |  |  |  |  |
| Plugin, theme, and driver dependency services | servizio o API |  | Database and service worker |  | UtilityProcess services fetching plugin and theme registries from GitHub, downloading and extracting extension archives into the user data folder, and installing on-demand driver dependencies such as Oracle Instant Client. | apps/studio/src/handlers/pluginHandlers.ts, apps/studio/src/handlers/themeHandlers.ts, apps/studio/src/handlers/driverDepHandlers.ts, apps/studio/src/services/plugin, apps/studio/src/services/theme, apps/studio/src/services/extension, apps/studio/src/services/driverDeps | `[{"at": "apps/studio/src/handlers/pluginHandlers.ts:113", "has": "\"plugin/install\": async ({ id }) => {"}, {"at": "apps/studio/src/handlers/driverDepHandlers.ts:42", "has": "\"driverDep/install\": async ("}]` |  |  |  |  |  |
| Saved connection | entità |  | Local application database | Local application database | Persisted database connection profile including host, port, credentials, SSH tunnel settings, and driver options. | apps/studio/src/common/appdb/models/saved_connection.ts, store:appdb/saved_connection | `[{"at": "apps/studio/src/common/appdb/models/saved_connection.ts:292", "has": "@Entity({ name: 'saved_connection' })"}]` |  |  |  |  |  |
| Saved query | entità |  | Local application database | Local application database | Named SQL or NoSQL query saved by the user locally or synced with a cloud team workspace. | apps/studio/src/common/appdb/models/favorite_query.ts, store:appdb/favorite_query | `[{"at": "apps/studio/src/common/appdb/models/favorite_query.ts:8", "has": "@Entity({ name: 'favorite_query' })"}]` |  |  |  |  |  |
| Cloud credential | entità |  | Local application database | Local application database | Stored Beekeeper Studio Cloud account email, app ID, and encrypted authentication token. | apps/studio/src/common/appdb/models/CloudCredential.ts, store:appdb/cloud_credential | `[{"at": "apps/studio/src/common/appdb/models/CloudCredential.ts:9", "has": "@Entity({ name: 'cloud_credential'})"}]` |  |  |  |  |  |
| License key | entità |  | Local application database | Local application database | Stored trial, subscription, or lifetime commercial license key metadata used to unlock paid features. | apps/studio/src/common/appdb/models/LicenseKey.ts, store:appdb/license_keys | `[{"at": "apps/studio/src/common/appdb/models/LicenseKey.ts:68", "has": "@Entity({ name: 'license_keys' })"}]` |  |  |  |  |  |
| User setting | entità |  | Local application database | Local application database | Key-value user preference record persisted in the local application SQLite database. | apps/studio/src/common/appdb/models/user_setting.ts, store:appdb/user_setting | `[{"at": "apps/studio/src/common/appdb/models/user_setting.ts:69", "has": "@Entity({name: 'user_setting'})"}]` |  |  |  |  |  |
| Database user | attore | external |  |  | Developer, DBA, or analyst using the desktop application to connect to databases, run queries, inspect tables, and sync team workspaces. |  | `[{"at": "apps/studio/src/components/ConnectionInterface.vue:597", "has": "async submit() {"}]` | apps/studio/src/components/ConnectionInterface.vue:597, apps/studio/src/components/TabQueryEditor.vue:1688 |  |  |  |  |
| Desktop computer | dispositivo | external |  |  | macOS, Windows, or Linux workstation hosting the Electron desktop shell, renderer window, UtilityProcess worker, and optional local CLI backup tools. |  | `[{"at": "apps/studio/src/common/platform_info/mainPlatformInfo.ts:56", "has": "const easyPlatform = isWindows ? 'windows' : (isMac ? 'mac' : 'linux')"}]` | apps/studio/electron-builder-config.js:55, apps/studio/src/common/platform_info/mainPlatformInfo.ts:56 |  |  |  |  |
| Application data folder | filesystem | external |  |  | Per-user application data directory holding app.db/app-dev.db, user.config.ini, installed plugins/, themes/, and downloaded driver-deps/ binaries. |  | `[{"at": "apps/studio/src/common/platform_info/mainPlatformInfo.ts:69", "has": "e.app.getPath(\"userData\")"}]` | apps/studio/src/common/platform_info/mainPlatformInfo.ts:69, apps/studio/src/common/platform_info/mainPlatformInfo.ts:75, apps/studio/src/common/platform_info/mainPlatformInfo.ts:133 |  |  |  |  |
| User data files | filesystem | external |  |  | User-selected CSV, JSON, JSONL, Excel, SQL, and database dump files read during import or written during export and backup. |  | `[{"at": "apps/studio/src/lib/export/export.ts:239", "has": "async exportToFile(): Promise<void> {"}]` | apps/studio/src/lib/export/export.ts:239, apps/studio/src-commercial/backend/lib/import/formats/csv.ts:87 |  |  |  |  |
| Target database servers | database | external |  |  | External or local database engines configured by the user, including PostgreSQL, MySQL, MariaDB, SQLite, SQL Server, Oracle, Redshift, CockroachDB, Cassandra, ScyllaDB, ClickHouse, Firebird, MongoDB, DuckDB, Snowflake, Redis, Trino, SurrealDB, LibSQL, StarRocks, Greengage, DynamoDB, and SQL Anywhere. |  | `[{"at": "apps/studio/src-commercial/backend/lib/db/client.ts:75", "has": "export function createConnection("}]` | apps/studio/src-commercial/backend/lib/db/client.ts:75, apps/studio/src-commercial/backend/lib/db/server.ts:8 | piattaforma di integrazione | user-configured SQL and NoSQL database servers queried, edited, and backed up by the application | native database client protocols and optional SSH tunnels |  |
| Beekeeper Studio Cloud | servizio o API | external |  |  | Hosted Beekeeper Studio Cloud backend (app.beekeeperstudio.io) authenticating team workspace users, syncing shared queries and connections, validating license keys, and relaying Azure OAuth callbacks. |  | `[{"at": "apps/studio/src/lib/cloud/CloudClient.ts:58", "has": "static async login(baseUrl, email, password, app)"}]` | apps/studio/src/lib/cloud/CloudClient.ts:58, apps/studio/src/common/platform_info/mainPlatformInfo.ts:145, apps/studio/src/common/globals.ts:28 | provider | cloud team workspace synchronization, commercial license verification, plugin registry proxy, and Azure OAuth token relay | HTTPS REST API calls via Axios |  |
| GitHub | servizio o API | external |  |  | GitHub API and release hosting serving official and community plugin/theme manifests, extension archives, and desktop installer updates. |  | `[{"at": "apps/studio/src/services/extension/ExtensionRepositoryService.ts:25", "has": "this.octokit = new Octokit({"}]` | apps/studio/src/services/extension/ExtensionRepositoryService.ts:25, apps/studio/src/common/globals.ts:49, apps/studio/src/background/update_manager.ts:39 | provider | plugin and theme registry distribution and Electron auto-update release feed | GitHub REST API via Octokit and electron-updater release downloads | github |
| AWS | servizio o API | external |  |  | Amazon Web Services IAM, RDS Signer, Redshift, and DynamoDB APIs used to authenticate cloud database connections. |  | `[{"at": "apps/studio/src/lib/db/authentication/amazon-redshift.ts:139", "has": "new GetClusterCredentialsCommand({"}]` | apps/studio/src/lib/db/authentication/amazon-redshift.ts:139, apps/studio/src/lib/db/clients/utils.ts:431, apps/studio/src-commercial/backend/handlers/awsHandlers.ts:11 | piattaforma di integrazione | IAM authentication tokens and temporary cluster credentials for RDS, Redshift, and DynamoDB connections | AWS SDK v3 API calls and local AWS CLI profile discovery | aws |
| Microsoft Entra ID OAuth | autenticazione | external |  |  | Microsoft Entra ID (Azure AD) identity service authenticating SQL Server connections via MSAL Node. |  | `[{"at": "apps/studio/src/lib/db/authentication/azure.ts:184", "has": "new msal.PublicClientApplication(clientConfig)"}]` | apps/studio/src/lib/db/authentication/azure.ts:184, apps/studio/src/lib/db/authentication/azure.ts:315 | piattaforma di integrazione | OAuth 2.0 interactive and silent token acquisition for Azure SQL Server connections | MSAL Node authorization code and refresh token flows | microsoft-entra-oauth |
| Cloud BigQuery | database | external |  |  | Google Cloud BigQuery serverless data warehouse accessed using IAM or service account credentials. |  | `[{"at": "apps/studio/src/lib/db/clients/bigquery.ts:123", "has": "this.client = new bq.BigQuery(this.config);"}]` | apps/studio/src/lib/db/clients/bigquery.ts:123 | piattaforma di integrazione | Google Cloud BigQuery datasets queried through the BigQuery driver | Google Cloud BigQuery Node.js SDK | gcp.bigquery |
| Oracle Instant Client CDN | servizio o API | external |  |  | Oracle download host serving platform-specific Instant Client zip archives fetched when users opt in to thick-mode Oracle support. |  | `[{"at": "apps/studio/src/services/driverDeps/providers/OracleInstantClientProvider.ts:19", "has": "download.oracle.com"}]` | apps/studio/src/services/driverDeps/providers/OracleInstantClientProvider.ts:19, apps/studio/src/services/driverDeps/DriverDepFileManager.ts:45 | provider | on-demand download of Oracle Instant Client native binaries for thick-mode Oracle connections | HTTPS zip archive download |  |
| Github Actions | servizio o API | external |  |  | GitHub Actions workflows running Vitest, Playwright E2E, database container integration suites, electron-builder releases, UI Kit npm publishes, and documentation checks. |  | `[{"at": ".github/workflows/studio-test.yml:1", "has": "name: Studio Tests"}]` | .github/workflows/studio-test.yml:1, .github/workflows/studio-publish.yml:1, .github/workflows/ui-kit-publish.yml:1 | provider | CI testing, cross-platform Electron builds, npm publishing, and MkDocs deployment | GitHub Actions YAML workflows | github.actions |

## 4. Flows

### Database connection and query execution

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Database user, Connection screen, State store and cloud sync, Database connection and query handlers, Target database servers, Query editor and workspace screen |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Database user | connects to a database and executes a query |

**Effects**

| kind | node | what |
| --- | --- | --- |
| scrittura | Target database servers | executes SQL or NoSQL statements on the target server |
| risposta | Query editor and workspace screen | renders query result rows and execution metadata |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Database user | Connection screen | connection credentials and submit action | attiva | apps/studio/src/components/ConnectionInterface.vue:597 | async submit() { |
| 2 | Connection screen | State store and cloud sync | connect dispatch with connection config | chiama | apps/studio/src/components/ConnectionInterface.vue:614 | this.$store.dispatch('connect' |
| 3 | State store and cloud sync | Database connection and query handlers | conn/create MessagePort RPC request | chiama | apps/studio/src/store/index.ts:576 | Vue.prototype.$util.send('conn/create' |
| 4 | Database connection and query handlers | Target database servers | driver session handshake and optional SSH tunnel | chiama | apps/studio/src-commercial/backend/handlers/connHandlers.ts:210 | server.createConnection(database) |
| 5 | Database user | Query editor and workspace screen | SQL or NoSQL query submission | attiva | apps/studio/src/components/TabQueryEditor.vue:1688 | async submitCurrentQuery() { |
| 6 | Query editor and workspace screen | State store and cloud sync | connection.query execution request | chiama | apps/studio/src/components/TabQueryEditor.vue:1817 | await this.connection.query( |
| 7 | State store and cloud sync | Database connection and query handlers | query/execute MessagePort RPC call | chiama | apps/studio/src/lib/utility/ElectronUtilityConnectionClient.ts:93 | Vue.prototype.$util.send('query/execute' |
| 8 | Database connection and query handlers | Target database servers | SQL or NoSQL query execution | chiama | apps/studio/src/handlers/queryHandlers.ts:20 | const result = await query.execute(); |

### Table data browsing and inline editing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Database user, Query editor and workspace screen, State store and cloud sync, Database connection and query handlers, Target database servers |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Database user | opens a table grid and commits cell edits |

**Effects**

| kind | node | what |
| --- | --- | --- |
| scrittura | Target database servers | applies INSERT, UPDATE, and DELETE changes to table rows |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Database user | Query editor and workspace screen | table open, filter, and inline row edit actions | attiva | apps/studio/src/components/tableview/TableTable.vue:1902 | this.connection.applyChanges(payload) |
| 2 | Query editor and workspace screen | State store and cloud sync | selectTop and applyChanges requests | chiama | apps/studio/src/components/tableview/TableTable.vue:2078 | await this.connection.selectTop( |
| 3 | State store and cloud sync | Database connection and query handlers | conn/selectTop and conn/applyChanges RPC calls | chiama | apps/studio/src/lib/utility/ElectronUtilityConnectionClient.ts:214 | Vue.prototype.$util.send('conn/applyChanges' |
| 4 | Target database servers | Database connection and query handlers | paginated table rows via SELECT | legge | apps/studio/src-commercial/backend/handlers/connHandlers.ts:585 | 'conn/selectTop': async function( |
| 5 | Database connection and query handlers | Target database servers | transactional INSERT, UPDATE, and DELETE mutations | scrive | apps/studio/src-commercial/backend/handlers/connHandlers.ts:550 | 'conn/applyChanges': async function( |

### Table data export to disk

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Database user, Data import, export, and backup screens, Import, export, and backup handlers, Target database servers, User data files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Database user | configures export format and destination path |

**Effects**

| kind | node | what |
| --- | --- | --- |
| scrittura | User data files | writes exported CSV, JSON, JSONL, or SQL file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Database user | Data import, export, and backup screens | export format, filters, and output path | attiva | apps/studio/src/components/export/ExportModal.vue:297 | async submit() { |
| 2 | Data import, export, and backup screens | Import, export, and backup handlers | export/add and export/start RPC requests | chiama | apps/studio/src/components/export/ExportManager.vue:60 | this.$util.send('export/add' |
| 3 | Target database servers | Import, export, and backup handlers | streamed table rows | legge | apps/studio/src-commercial/backend/handlers/exportHandlers.ts:108 | 'export/start': async function( |
| 4 | Import, export, and backup handlers | User data files | formatted export output stream | scrive | apps/studio/src/lib/export/export.ts:239 | async exportToFile(): Promise<void> { |

### File import into database table

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Database user, Data import, export, and backup screens, Import, export, and backup handlers, User data files, Target database servers |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Database user | selects a local file and column mappings to import |

**Effects**

| kind | node | what |
| --- | --- | --- |
| scrittura | Target database servers | inserts parsed rows into the destination table |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Database user | Data import, export, and backup screens | source file selection and column mapping | attiva | apps/studio/src/components/TabImportTable.vue:310 | this.$util.send('import/init' |
| 2 | Data import, export, and backup screens | Import, export, and backup handlers | import/init and import/importFile RPC calls | chiama | apps/studio/src/components/TabImportTable.vue:325 | this.$util.send('import/importFile' |
| 3 | User data files | Import, export, and backup handlers | CSV, JSON, JSONL, or Excel file stream | legge | apps/studio/src-commercial/backend/lib/import/formats/csv.ts:87 | fs.createReadStream(fileName) |
| 4 | Import, export, and backup handlers | Target database servers | CREATE TABLE and batched row inserts | scrive | apps/studio/src-commercial/backend/handlers/importHandlers.ts:103 | 'import/importFile': async function( |

### Database backup via CLI tools

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Database user, Data import, export, and backup screens, Import, export, and backup handlers, Target database servers, User data files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Database user | starts a database backup or restore wizard |

**Effects**

| kind | node | what |
| --- | --- | --- |
| scrittura | User data files | produces database dump archive on disk |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Database user | Data import, export, and backup screens | backup options and target dump path | attiva | apps/studio/src/components/TabDatabaseBackup.vue:236 | runBackup() { |
| 2 | Data import, export, and backup screens | Import, export, and backup handlers | backup/runCommand RPC call with CLI arguments | chiama | apps/studio/src/lib/db/BaseCommandClient.ts:489 | Vue.prototype.$util.send('backup/runCommand' |
| 3 | Target database servers | Import, export, and backup handlers | database dump stream via pg_dump, mysqldump, or sqlite3 | legge | apps/studio/src-commercial/backend/handlers/backupHandlers.ts:42 | state(sId).backupProc = spawn( |
| 4 | Import, export, and backup handlers | User data files | backup archive file written by spawned CLI process | scrive | apps/studio/src-commercial/backend/handlers/backupHandlers.ts:15 | 'backup/runCommand': async function( |

### Team workspace cloud sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Database user, Workspace sign-in and license modals, State store and cloud sync, Beekeeper Studio Cloud, App database, config, and license handlers, Cloud credential |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Database user | submits Beekeeper Studio Cloud email and password |

**Effects**

| kind | node | what |
| --- | --- | --- |
| scrittura | Cloud credential | persists cloud session token in local SQLite database |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Database user | Workspace sign-in and license modals | cloud account email and password | attiva | apps/studio/src/components/data/WorkspaceSignInModal.vue:7 | <form @submit.prevent="login"> |
| 2 | Workspace sign-in and license modals | State store and cloud sync | credentials/login Vuex action | chiama | apps/studio/src/components/data/WorkspaceSignInModal.vue:118 | this.$store.dispatch('credentials/login' |
| 3 | State store and cloud sync | Beekeeper Studio Cloud | POST /api/login with email, password, and app ID | chiama | apps/studio/src/lib/cloud/CloudClient.ts:61 | cli.post('/api/login' |
| 4 | State store and cloud sync | App database, config, and license handlers | appdb/credential/save RPC call with auth token | chiama | apps/studio/src/store/modules/CredentialsModule.ts:144 | Vue.prototype.$util.send('appdb/credential/save' |
| 5 | App database, config, and license handlers | Cloud credential | encrypted cloud credential row | scrive | apps/studio/src/handlers/appDbHandlers.ts:222 | handlersFor<TransportCloudCredential>('credential', CloudCredential) |

### Periodic team workspace synchronization

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo, dati |
| nodes | State store and cloud sync, Beekeeper Studio Cloud, App database, config, and license handlers, Saved connection, Saved query |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | State store and cloud sync | DataManager polls active cloud workspace modules on workspaceSyncInterval |

**Effects**

| kind | node | what |
| --- | --- | --- |
| scrittura | Beekeeper Studio Cloud | upserts shared queries and connections in team workspace |
| scrittura | Saved connection | updates local connection records when in local workspace |
| scrittura | Saved query | updates local saved query records when in local workspace |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | State store and cloud sync | Beekeeper Studio Cloud | GET /api/*/changed polls and POST upserts for queries and connections | chiama | apps/studio/src/lib/cloud/controllers/GenericController.ts:49 | this.axios.get(url(this.path, 'changed') |
| 2 | State store and cloud sync | App database, config, and license handlers | appdb/saved/save and appdb/query/save local persistence calls | chiama | apps/studio/src/store/modules/data/connection/UtilityConnectionModule.ts:113 | Vue.prototype.$util.send('appdb/saved/save' |
| 3 | App database, config, and license handlers | Saved connection | saved connection entity upsert | scrive | apps/studio/src/handlers/appDbHandlers.ts:210 | handlersFor<IConnection>('saved', SavedConnection |
| 4 | App database, config, and license handlers | Saved query | favorite query entity upsert | scrive | apps/studio/src/handlers/appDbHandlers.ts:214 | handlersFor<TransportFavoriteQuery>('query', FavoriteQuery) |

### Commercial license activation and verification

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Database user, Workspace sign-in and license modals, State store and cloud sync, Beekeeper Studio Cloud, App database, config, and license handlers, License key |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Database user | enters a commercial license email and key |

**Effects**

| kind | node | what |
| --- | --- | --- |
| scrittura | License key | saves validated license key in local SQLite database |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Database user | Workspace sign-in and license modals | license email and key submission | attiva | apps/studio/src/components/ultimate/EnterLicenseModal.vue:3 | <form @submit.prevent="submitLicense"> |
| 2 | Workspace sign-in and license modals | State store and cloud sync | licenses/add Vuex action | chiama | apps/studio/src/components/ultimate/EnterLicenseModal.vue:105 | this.$store.dispatch('licenses/add' |
| 3 | State store and cloud sync | Beekeeper Studio Cloud | GET /api/license_keys/:key verification request | chiama | apps/studio/src/lib/cloud/controllers/LicenseKeyController.ts:53 | this.axios.get(url(this.path, key) |
| 4 | State store and cloud sync | App database, config, and license handlers | appdb/license/save RPC call | chiama | apps/studio/src/store/modules/LicenseModule.ts:194 | Vue.prototype.$util.send('appdb/license/save' |
| 5 | App database, config, and license handlers | License key | validated license key record | scrive | apps/studio/src/handlers/appDbHandlers.ts:223 | handlersFor<TransportLicenseKey>('license', LicenseKey |

### Plugin and theme installation from GitHub

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Database user, Plugin, theme, and settings modals, State store and cloud sync, Plugin, theme, and driver dependency services, Beekeeper Studio Cloud, GitHub, Application data folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Database user | clicks install on a plugin or theme entry |

**Effects**

| kind | node | what |
| --- | --- | --- |
| scrittura | Application data folder | extracts extension archive into plugins/ or themes/ |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Database user | Plugin, theme, and settings modals | plugin install action | attiva | apps/studio/src/components/common/modals/PluginsConfig.vue:405 | async install({ id }) { |
| 2 | Plugin, theme, and settings modals | State store and cloud sync | WebPluginManager install call | chiama | apps/studio/src/components/common/modals/PluginsConfig.vue:408 | await this.$plugin.install(id); |
| 3 | State store and cloud sync | Plugin, theme, and driver dependency services | plugin/install MessagePort RPC request | chiama | apps/studio/src/services/plugin/web/WebPluginManager.ts:107 | this.utilityConnection.send("plugin/install" |
| 4 | Beekeeper Studio Cloud | Plugin, theme, and driver dependency services | proxied official and community plugin registry and repository metadata | legge | apps/studio/src/services/extension/ExtensionRepositoryService.ts:56 | this.controller.getRepository(owner, repo) |
| 5 | GitHub | Plugin, theme, and driver dependency services | direct GitHub registry manifest (custom or unproxied) and release zip archive | legge | apps/studio/src/services/extension/ExtensionRepositoryService.ts:25 | this.octokit = new Octokit({ |
| 6 | Plugin, theme, and driver dependency services | Application data folder | extracted plugin or theme files | scrive | apps/studio/src/services/extension/ExtensionFileManager.ts:82 | await extract(archivePath, { dir: extractDir }); |

### Oracle Instant Client on-demand installation

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Database user, Plugin, theme, and settings modals, Plugin, theme, and driver dependency services, Oracle Instant Client CDN, Application data folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Database user | confirms download of Oracle Instant Client |

**Effects**

| kind | node | what |
| --- | --- | --- |
| scrittura | Application data folder | extracts Instant Client binaries into driver-deps/ |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Database user | Plugin, theme, and settings modals | download trigger after license confirmation | attiva | apps/studio/src/components/common/form/AutoDownloadButton.vue:164 | this.$util.send("driverDep/install" |
| 2 | Plugin, theme, and settings modals | Plugin, theme, and driver dependency services | driverDep/install RPC request | chiama | apps/studio/src/handlers/driverDepHandlers.ts:42 | "driverDep/install": async ( |
| 3 | Oracle Instant Client CDN | Plugin, theme, and driver dependency services | platform-specific Instant Client zip archive | legge | apps/studio/src/services/driverDeps/DriverDepFileManager.ts:45 | const downloader = new Downloader({ |
| 4 | Plugin, theme, and driver dependency services | Application data folder | extracted Oracle native libraries in driver-deps/ | scrive | apps/studio/src/services/driverDeps/DriverDepFileManager.ts:127 | await extract(archivePath, { dir: tmpDirectory }); |

### Cloud database authentication via AWS, Entra ID, and BigQuery

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale, tecnico |
| nodes | Database connection and query handlers, AWS, Microsoft Entra ID OAuth, Beekeeper Studio Cloud, Cloud BigQuery |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Database connection and query handlers | resolves cloud IAM or OAuth credentials during conn/create |

**Effects**

| kind | node | what |
| --- | --- | --- |
| risposta | AWS | returns temporary IAM RDS or Redshift credentials |
| risposta | Microsoft Entra ID OAuth | issues Azure SQL OAuth access tokens |
| risposta | Beekeeper Studio Cloud | relays Azure OAuth authorization codes |
| risposta | Cloud BigQuery | authenticates and executes BigQuery client queries |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Database connection and query handlers | AWS | RDS Signer token request and Redshift GetClusterCredentials | chiama | apps/studio/src/lib/db/authentication/amazon-redshift.ts:139 | new GetClusterCredentialsCommand({ |
| 2 | Database connection and query handlers | Beekeeper Studio Cloud | POST /api/cloud_tokens to coordinate Azure OAuth callback | chiama | apps/studio/src/lib/db/authentication/azure.ts:283 | axios.post(globals.azureCloudTokenUrl) |
| 3 | Database connection and query handlers | Microsoft Entra ID OAuth | MSAL authorization code and refresh token exchange | chiama | apps/studio/src/lib/db/authentication/azure.ts:315 | this.pca.acquireTokenByCode(tokenRequest) |
| 4 | Database connection and query handlers | Cloud BigQuery | BigQuery SDK query and dataset API requests | chiama | apps/studio/src/lib/db/clients/bigquery.ts:123 | this.client = new bq.BigQuery(this.config); |

### Application auto-update check and install

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Plugin, theme, and settings modals, Auto-updater, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Plugin, theme, and settings modals | AutoUpdater mounts and sends updater-ready IPC signal |
| orario | Auto-updater | periodic setInterval checks for new desktop releases |

**Effects**

| kind | node | what |
| --- | --- | --- |
| chiamata | Auto-updater | downloads installer and calls autoUpdater.quitAndInstall() |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Plugin, theme, and settings modals | Auto-updater | updater-ready, download-update, and install-update IPC signals | chiama | apps/studio/src/components/AutoUpdater.vue:19 | window.main.updaterReady(); |
| 2 | GitHub | Auto-updater | release metadata and signed platform installer | legge | apps/studio/src/background/update_manager.ts:39 | autoUpdater.checkForUpdates() |

### Desktop build, test, and release pipeline

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Build, test, and release automation, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push, pull request, or release tag triggers CI and publish workflows |

**Effects**

| kind | node | what |
| --- | --- | --- |
| scrittura | GitHub | publishes signed macOS, Windows, and Linux Electron installers to GitHub Releases |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Build, test, and release automation | Vitest unit/integration, Playwright E2E, and electron-builder jobs | attiva | .github/workflows/studio-test.yml:126 | pnpm -F beekeeper-studio run test:unit |
| 2 | Build, test, and release automation | GitHub | published release installers and update YAML manifests | scrive | .github/workflows/studio-publish.yml:288 | pnpm run electron:build --publish always |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | yes |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| npm-package | . | package.json |
| npm-package | apps/studio | apps/studio/package.json |
| npm-package | apps/ui-kit | apps/ui-kit/package.json |
| npm-package | apps/ui-kit/examples/html | apps/ui-kit/examples/html/package.json |
| npm-package | apps/ui-kit/examples/react | apps/ui-kit/examples/react/package.json |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| bks-root |  | . | pnpm | package.json | pnpm-lock.yaml | json, yaml, shell, python, sql, dockerfile, toml, markdown | `[{"tool": "pnpm", "version": "12.22.0", "declared_in": "package.json:36"}, {"tool": "node", "version": "v24.21.0", "declared_in": ".nvmrc:1"}, {"tool": "node", "version": "24", "declared_in": "mise.toml:2"}, {"tool": "pnpm", "version": "12", "declared_in": "mise.toml:3"}, {"tool": "python", "version": "3.12", "declared_in": "mise.toml:4"}, {"tool": "jq", "version": "1.7", "declared_in": "mise.toml:5"}]` | pnpm-workspace, husky, docker-compose, mkdocs-material, github-actions, mise | no | Private pnpm workspace root: scripts that delegate to the studio app and the UI kit, husky hooks and shared configuration. |
| beekeeper-studio | webview | apps/studio | pnpm | apps/studio/package.json | pnpm-lock.yaml | typescript, vue, javascript, scss, html, ini, json | `[{"tool": "pnpm", "version": "12.22.0", "declared_in": "package.json:36"}, {"tool": "node", "version": "v24.21.0", "declared_in": ".nvmrc:1"}]` | electron, electron-builder, electron-updater, electron-log, vue2, vuex, typescript, vite, esbuild, typeorm, better-sqlite3, knex, codemirror, tabulator, axios, octokit, ssh2, aws-sdk-v3, msal-node, bigquery, pg, mysql2, mssql, oracledb, mongodb, duckdb, clickhouse, cassandra-driver, snowflake-sdk, redis, surrealdb, trino, libsql, node-firebird, sqlanywhere, vitest, playwright, testcontainers, eslint | yes | An easy-to-use SQL query editor and database UI for Mac, Windows and Linux, an Electron app with a Vue renderer and a utility process for the database engines. |
| @beekeeperstudio/ui-kit | library | apps/ui-kit | pnpm | apps/ui-kit/package.json | pnpm-lock.yaml | typescript, vue, javascript, scss, css, html, json | `[{"tool": "pnpm", "version": "12.22.0", "declared_in": "package.json:36"}, {"tool": "node", "version": "v24.21.0", "declared_in": ".nvmrc:1"}]` | vue2, web-components, typescript, vite, codemirror6, tabulator, sql-formatter, highlight.js, sass, vitest, happy-dom | no | UI components library for Beekeeper Studio, as Vue components and web components. |
| html | web | apps/ui-kit/examples/html | npm | apps/ui-kit/examples/html/package.json |  | html, javascript, css, json | `[{"tool": "node", "version": "v24.21.0", "declared_in": ".nvmrc:1"}]` | vite, web-components, html | yes | Vite example page that uses the UI kit's web components from plain HTML. |
| react | web | apps/ui-kit/examples/react | npm | apps/ui-kit/examples/react/package.json |  | typescript, tsx, javascript, css, html, json | `[{"tool": "node", "version": "v24.21.0", "declared_in": ".nvmrc:1"}]` | react, typescript, vite, eslint, web-components | yes | Vite and React example app that uses the UI kit's web components. |

## 7. Edges between modules

| kind | from | to | at | note |
| --- | --- | --- | --- | --- |
| dev_dependency | bks-root | beekeeper-studio | package.json:34 | workspace:* link in root devDependencies; root scripts delegate via pnpm -F |
| dependency | beekeeper-studio | @beekeeperstudio/ui-kit | apps/studio/package.json:49 | workspace:* dependency providing CodeMirror 6 editors, Tabulator table wrappers, entity list, tree, and context menu |
| dependency | html | @beekeeperstudio/ui-kit | apps/ui-kit/examples/html/package.json:13 | link:../.. local filesystem dependency |
| dependency | react | @beekeeperstudio/ui-kit | apps/ui-kit/examples/react/package.json:13 | link:../.. local filesystem dependency |

## 8. External services and projects

| name | type | declared_in | url | used_by | registry |
| --- | --- | --- | --- | --- | --- |
| Beekeeper Studio Cloud | servizio o API | apps/studio/src/common/platform_info/mainPlatformInfo.ts:145, apps/studio/src/common/globals.ts:28 | https://app.beekeeperstudio.io | apps/studio/src/lib/cloud/CloudClient.ts::CloudClient, apps/studio/src/lib/cloud/controllers/LicenseKeyController.ts::LicenseKeyController, apps/studio/src/lib/cloud/controllers/PluginsController.ts::PluginsController, apps/studio/src/lib/db/authentication/azure.ts |  |
| GitHub | servizio o API | apps/studio/src/services/extension/ExtensionRepositoryService.ts:25, apps/studio/src/common/globals.ts:49, apps/studio/src/background/update_manager.ts:39 | https://api.github.com | apps/studio/src/services/extension/ExtensionRepositoryService.ts, apps/studio/src/background/update_manager.ts::manageUpdates | github |
| AWS | servizio o API | apps/studio/src/lib/db/authentication/amazon-redshift.ts:1, apps/studio/src/lib/db/clients/utils.ts:9 |  | apps/studio/src/lib/db/authentication/amazon-redshift.ts::RedshiftCredentialResolver, apps/studio/src/lib/db/clients/utils.ts, apps/studio/src-commercial/backend/lib/db/clients/dynamodb.ts | aws |
| Microsoft Entra ID OAuth | autenticazione | apps/studio/src/common/globals.ts:29, apps/studio/src/lib/db/authentication/azure.ts:184 | https://database.windows.net/.default | apps/studio/src/lib/db/authentication/azure.ts | microsoft-entra-oauth |
| Cloud BigQuery | database | apps/studio/src/lib/db/clients/bigquery.ts:123 |  | apps/studio/src/lib/db/clients/bigquery.ts::BigQueryClient | gcp.bigquery |
| Oracle Instant Client CDN | servizio o API | apps/studio/src/services/driverDeps/providers/OracleInstantClientProvider.ts:19 | https://download.oracle.com | apps/studio/src/services/driverDeps/DriverDepFileManager.ts |  |
| Target database servers | database | apps/studio/src-commercial/backend/lib/db/client.ts:75, apps/studio/src-commercial/backend/lib/db/server.ts:8 |  | apps/studio/src-commercial/backend/handlers/connHandlers.ts::ConnHandlers, apps/studio/src/handlers/queryHandlers.ts::QueryHandlers |  |
| Github Actions | servizio o API | .github/workflows/studio-test.yml:1, .github/workflows/studio-publish.yml:1, .github/workflows/ui-kit-publish.yml:1 |  | .github/workflows/studio-test.yml, .github/workflows/studio-publish.yml, .github/workflows/ui-kit-publish.yml | github.actions |
| Desktop computer | dispositivo | apps/studio/electron-builder-config.js:55, apps/studio/src/common/platform_info/mainPlatformInfo.ts:56 |  | apps/studio/src-commercial/entrypoints/main.ts, apps/studio/src/background/WindowBuilder.ts::buildWindow |  |

## 9. Entry points

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| beekeeper-studio | apps/studio/src-commercial/entrypoints/main.ts::createUtilityProcess | apps/studio/src-commercial/entrypoints/main.ts:59 | Electron main process entry compiled by esbuild.mjs to dist/main.js |
| beekeeper-studio | apps/studio/src-commercial/entrypoints/preload.ts | apps/studio/src-commercial/entrypoints/preload.ts:16 | Electron preload script compiled by esbuild.mjs exposing window.main IPC bridge |
| beekeeper-studio | apps/studio/src-commercial/entrypoints/utility.ts::handlers | apps/studio/src-commercial/entrypoints/utility.ts:85 | Electron UtilityProcess worker forked by main.ts running database drivers, handlers, and TypeORM SQLite |
| beekeeper-studio | apps/studio/src-commercial/entrypoints/renderer.ts | apps/studio/src-commercial/entrypoints/renderer.ts:49 | Vue 2 renderer process bootstrap loaded by apps/studio/index.html |
| @beekeeperstudio/ui-kit | apps/ui-kit/lib/index.ts | apps/ui-kit/lib/index.ts:3 | Published library entry point bundled by Vite for Web Components and Vue 2 |
| @beekeeperstudio/ui-kit | apps/ui-kit/src/main.ts | apps/ui-kit/src/main.ts:5 | Local dev sandbox Vite app mounting apps/ui-kit/src/App.vue |
| html | apps/ui-kit/examples/html/index.html | apps/ui-kit/examples/html/index.html:11 | Plain HTML Web Component usage example served by Vite |
| react | apps/ui-kit/examples/react/src/main.tsx | apps/ui-kit/examples/react/src/main.tsx:9 | React 18 usage example mounting @beekeeperstudio/ui-kit Web Components |

### ipc

| module | method | declared_in | transport | handler | at |
| --- | --- | --- | --- | --- | --- |
| beekeeper-studio | requestPorts | apps/studio/src-commercial/entrypoints/main.ts:296 | Electron ipcMain.handle | apps/studio/src-commercial/entrypoints/main.ts | apps/studio/src-commercial/entrypoints/main.ts:296 |
| beekeeper-studio | platformInfo / bksConfigSource / window controls / clipboard | apps/studio/src-commercial/entrypoints/main.ts:201 | Electron ipcMain.handle | apps/studio/src-commercial/entrypoints/main.ts | apps/studio/src-commercial/entrypoints/main.ts:201 |
| beekeeper-studio | fileHelpers:save | apps/studio/src/backend/lib/FileHelpers.ts:33 | Electron ipcMain.handle | apps/studio/src/backend/lib/FileHelpers.ts::initializeFileHelpers | apps/studio/src/backend/lib/FileHelpers.ts:33 |
| beekeeper-studio | updater-ready / download-update / install-update | apps/studio/src/background/update_manager.ts:82 | Electron ipcMain.on | apps/studio/src/background/update_manager.ts::manageUpdates | apps/studio/src/background/update_manager.ts:82 |
| beekeeper-studio | conn/* (164 database connection and schema handlers) | apps/studio/src-commercial/entrypoints/utility.ts:86 | Electron MessagePort RPC (UtilityProcess) | apps/studio/src-commercial/backend/handlers/connHandlers.ts::ConnHandlers | apps/studio/src-commercial/backend/handlers/connHandlers.ts:177 |
| beekeeper-studio | query/execute, query/cancel | apps/studio/src-commercial/entrypoints/utility.ts:87 | Electron MessagePort RPC (UtilityProcess) | apps/studio/src/handlers/queryHandlers.ts::QueryHandlers | apps/studio/src/handlers/queryHandlers.ts:12 |
| beekeeper-studio | appdb/* (TypeORM SQLite CRUD handlers for 17 entities) | apps/studio/src-commercial/entrypoints/utility.ts:91 | Electron MessagePort RPC (UtilityProcess) | apps/studio/src/handlers/appDbHandlers.ts::AppDbHandlers | apps/studio/src/handlers/appDbHandlers.ts:209 |
| beekeeper-studio | export/*, import/*, backup/*, cli/which, aws/getProfiles | apps/studio/src-commercial/entrypoints/utility.ts:89 | Electron MessagePort RPC (UtilityProcess) | apps/studio/src-commercial/backend/handlers/exportHandlers.ts::ExportHandlers | apps/studio/src-commercial/backend/handlers/exportHandlers.ts:52 |
| beekeeper-studio | plugin/*, theme/*, driverDep/*, license/*, config/*, workspace/*, lock/* | apps/studio/src-commercial/entrypoints/utility.ts:100 | Electron MessagePort RPC (UtilityProcess) | apps/studio/src/handlers/pluginHandlers.ts::PluginHandlers | apps/studio/src/handlers/pluginHandlers.ts:50 |

### protocol

| module | what | scheme | handler | at |
| --- | --- | --- | --- | --- |
| beekeeper-studio | Serves production renderer bundle from dist/renderer | app:// | apps/studio/src/background/lib/electron/ProtocolBuilder.ts::ProtocolBuilder | apps/studio/src/background/lib/electron/ProtocolBuilder.ts:35 |
| beekeeper-studio | Serves installed plugin static assets to isolated plugin iframes | plugin:// | apps/studio/src/background/lib/electron/ProtocolBuilder.ts::ProtocolBuilder | apps/studio/src/background/lib/electron/ProtocolBuilder.ts:94 |
| beekeeper-studio | Serves bundled and user-installed theme CSS and assets | theme:// | apps/studio/src/background/lib/electron/ThemeProtocol.ts::ThemeProtocol | apps/studio/src/background/lib/electron/ThemeProtocol.ts:32 |

### screen

| name | module | at |
| --- | --- | --- |
| Connection screen | beekeeper-studio | apps/studio/src/components/ConnectionInterface.vue:597 |
| Query editor and workspace screen | beekeeper-studio | apps/studio/src/components/CoreInterface.vue:27 |
| Data import, export, and backup screens | beekeeper-studio | apps/studio/src/components/TabImportTable.vue:310 |
| Workspace sign-in and license modals | beekeeper-studio | apps/studio/src/components/data/WorkspaceSignInModal.vue:7 |
| Plugin, theme, and settings modals | beekeeper-studio | apps/studio/src/components/common/modals/PluginsConfig.vue:405 |

### scheduled

| name | module | what | at |
| --- | --- | --- | --- |
| Workspace data sync poller | beekeeper-studio | setInterval polling active cloud workspace modules on workspaceSyncInterval | apps/studio/src/components/data/DataManager.vue:21 |
| Periodic auto-update check | beekeeper-studio | setInterval running autoUpdater.checkForUpdates() on checkForUpdatesInterval | apps/studio/src/background/update_manager.ts:110 |

### test

| module | at | runner | scope | note |
| --- | --- | --- | --- | --- |
| beekeeper-studio | apps/studio/tests/vitest/unit/backend/handlers/connCreateRecordsUsed.spec.ts:55 | vitest | unit | Representative of 182 unit specs under apps/studio/tests/vitest/unit/ |
| beekeeper-studio | apps/studio/tests/vitest/unit/common/appdb/models/license.spec.ts:56 | vitest | unit | TypeORM LicenseKey unit tests |
| beekeeper-studio | apps/studio/tests/vitest/integration/plugins/PluginManager.spec.ts:20 | vitest | integration | Representative of 14 non-DB integration specs run by vitest:ci |
| beekeeper-studio | apps/studio/tests/vitest/integration/lib/db/clients/clickhouse.spec.ts:26 | vitest | integration | Representative of 39 Docker database integration specs under apps/studio/tests/vitest/integration/lib/db/ |
| beekeeper-studio | apps/studio/tests/vitest/integration/codemirror/mongodb.spec.ts:10 | vitest | integration | CodeMirror jsdom completion spec run by test:codemirror |
| beekeeper-studio | apps/studio/e2e/tests/appLaunch.test.ts:14 | playwright | ui | Smoke E2E test launching packaged/built Electron app; representative of 14 E2E specs under apps/studio/e2e/tests/ |
| @beekeeperstudio/ui-kit | apps/ui-kit/tests/unit/sql-text-editor/SqlTextEditor.spec.ts:50 | vitest | unit | Representative of 10 UI Kit Vitest specs under apps/ui-kit/tests/ |

### workflow

| module | what | at |
| --- | --- | --- |
| bks-root | Lint, script checks, UI Kit build & test, studio unit/vitest:ci, and Docker matrix DB integration tests | .github/workflows/studio-test.yml:20 |
| bks-root | Playwright Electron E2E suite against docker compose psql15 under Xvfb | .github/workflows/e2e-tests.yml:19 |
| bks-root | Cross-platform Electron appLaunch smoke test on Linux, macOS, and Windows | .github/workflows/e2e-smoke-test.yml:20 |
| bks-root | Signed cross-platform electron-builder release build and publish to GitHub Releases | .github/workflows/studio-publish.yml:12 |
| bks-root | Tests, builds, and publishes @beekeeperstudio/ui-kit to npm | .github/workflows/ui-kit-publish.yml:11 |
| bks-root | Installs requirements.txt and runs strict MkDocs documentation build | .github/workflows/docs-check.yml:20 |

## 10. Routes and their callers

| method | path | caller | handler |
| --- | --- | --- | --- |
| INVOKE | requestPorts | apps/studio/src-commercial/entrypoints/preload.ts:210 | apps/studio/src-commercial/entrypoints/main.ts:296 |
| INVOKE | fileHelpers:save | apps/studio/src-commercial/entrypoints/preload.ts:214 | apps/studio/src/backend/lib/FileHelpers.ts:33 |
| RPC | query/execute | apps/studio/src/lib/utility/ElectronUtilityConnectionClient.ts:93 | apps/studio/src/handlers/queryHandlers.ts:13 |

## 11. Calls to external services

| kind | method | to | url | caller | at | note |
| --- | --- | --- | --- | --- | --- | --- |
| http | POST | Beekeeper Studio Cloud | ${baseUrl}/api/login | apps/studio/src/lib/cloud/CloudClient.ts::CloudClient | apps/studio/src/lib/cloud/CloudClient.ts:61 | Authenticates team workspace user and returns session token |
| http | GET | Beekeeper Studio Cloud | ${baseUrl}/api/license_keys/${key} | apps/studio/src/lib/cloud/controllers/LicenseKeyController.ts::LicenseKeyController | apps/studio/src/lib/cloud/controllers/LicenseKeyController.ts:53 | Validates commercial license key with installation info |
| http | GET | Beekeeper Studio Cloud | ${baseUrl}/api/${path}/changed | apps/studio/src/lib/cloud/controllers/GenericController.ts::GenericController | apps/studio/src/lib/cloud/controllers/GenericController.ts:49 | Polls incremental workspace changes for queries, connections, folders, and memberships |
| http | POST | Beekeeper Studio Cloud | https://app.beekeeperstudio.io/api/cloud_tokens | apps/studio/src/lib/db/authentication/azure.ts | apps/studio/src/lib/db/authentication/azure.ts:283 | Creates and polls relay token for interactive Azure OAuth desktop login |
| http | GET | Beekeeper Studio Cloud | ${baseUrl}/api/plugins/registries/${name} | apps/studio/src/lib/cloud/controllers/PluginsController.ts::PluginsController | apps/studio/src/lib/cloud/controllers/PluginsController.ts:16 | Proxies official and community plugin/theme registries when proxyGithubPluginRequests is enabled (default) |
| http | GET | GitHub | https://api.github.com | apps/studio/src/services/extension/ExtensionRepositoryService.ts | apps/studio/src/services/extension/ExtensionRepositoryService.ts:25 | Fetches official and community plugin/theme registries and release assets via Octokit |
| http | GET | GitHub | https://github.com/beekeeper-studio/beekeeper-studio/releases | apps/studio/src/background/update_manager.ts::manageUpdates | apps/studio/src/background/update_manager.ts:39 | Checks and downloads desktop updates via electron-updater |
| sdk | GetClusterCredentialsCommand | AWS |  | apps/studio/src/lib/db/authentication/amazon-redshift.ts::RedshiftCredentialResolver | apps/studio/src/lib/db/authentication/amazon-redshift.ts:139 | Requests temporary Redshift cluster credentials via @aws-sdk/client-redshift |
| sdk | Signer.getAuthToken | AWS |  | apps/studio/src/lib/db/clients/utils.ts | apps/studio/src/lib/db/clients/utils.ts:431 | Generates AWS RDS IAM auth token via @aws-sdk/rds-signer |
| sdk | acquireTokenByCode | Microsoft Entra ID OAuth | https://database.windows.net/.default | apps/studio/src/lib/db/authentication/azure.ts | apps/studio/src/lib/db/authentication/azure.ts:315 | Acquires Azure SQL access tokens through @azure/msal-node |
| sdk | BigQuery.createQueryStream | Cloud BigQuery |  | apps/studio/src/lib/db/clients/bigquery.ts::BigQueryClient | apps/studio/src/lib/db/clients/bigquery.ts:123 | Connects to Google Cloud BigQuery datasets via @google-cloud/bigquery |
| http | GET | Oracle Instant Client CDN | https://download.oracle.com/otn_software/linux/instantclient/2117000/instantclient-basic-linux.x64-21.17.0.0.0dbru.zip | apps/studio/src/services/driverDeps/DriverDepFileManager.ts | apps/studio/src/services/driverDeps/DriverDepFileManager.ts:45 | Downloads platform-specific Oracle Instant Client zip archive on user request |

## 12. Stores

| store | kind | declared_in | path_note | writes | reads |
| --- | --- | --- | --- | --- | --- |
| Local SQLite application database (app.db) | sqlite | apps/studio/src/common/appdb/Connection.ts:69 | join(userDirectory, isDevEnv ? 'app-dev.db' : 'app.db'); 24 TypeORM entities in apps/studio/src/common/appdb/models/ | apps/studio/src/handlers/appDbHandlers.ts:114, apps/studio/src/handlers/appDbHandlers.ts:242, apps/studio/src/handlers/licenseHandlers.ts:19 | apps/studio/src/handlers/appDbHandlers.ts:151, apps/studio/src/handlers/licenseHandlers.ts:55 |
| INI configuration files | filesystem | apps/studio/src/common/bksConfig/mainBksConfig.ts:164 | default.config.ini, system.config.ini, user.config.ini, local.config.ini, deprecated.config.ini | apps/studio/src/handlers/configHandlers.ts:10 | apps/studio/src/common/bksConfig/mainBksConfig.ts:153 |
| Browser localStorage | web_storage | apps/studio/src/common/LocalStorage.ts:3 | Chromium renderer localStorage wrapped by SmartLocalStorage for UI preferences and last export directory | apps/studio/src/common/LocalStorage.ts:5, apps/studio/src/components/export/ExportModal.vue:229 | apps/studio/src/common/LocalStorage.ts:8, apps/studio/src/components/export/ExportModal.vue:272 |
| Extension and driver directories | filesystem | apps/studio/src/common/platform_info/mainPlatformInfo.ts:75 | plugins/, themes/, and driver-deps/ under userData directory | apps/studio/src/services/extension/ExtensionFileManager.ts:82, apps/studio/src/services/driverDeps/DriverDepFileManager.ts:127 | apps/studio/src/services/extension/ExtensionFileManager.ts:266, apps/studio/src/services/driverDeps/DriverDepFileManager.ts:247 |
| User export, import, and backup files | filesystem | apps/studio/src/lib/export/export.ts:239 | User-selected CSV, JSON, JSONL, Excel, SQL, and database dump paths | apps/studio/src/lib/export/export.ts:239, apps/studio/src-commercial/backend/handlers/backupHandlers.ts:42 | apps/studio/src-commercial/backend/lib/import/formats/csv.ts:87 |

## 13. Configuration

| name | at | keys | note |
| --- | --- | --- | --- |
| pnpm workspace and overrides | pnpm-workspace.yaml:1 | packages, overrides, allowBuilds, minimumReleaseAgeExclude |  |
| Beekeeper Studio default INI configuration | apps/studio/default.config.ini:1 |  | Master INI schema compiled to apps/studio/src/typings/bksConfig.d.ts by apps/studio/src/config/typesGenerator.ts |
| Vite renderer dev server and bundler | apps/studio/vite.config.mjs:66 | port: 3003, strictPort: true, outDir: dist/renderer |  |
| Electron Builder packaging config | apps/studio/electron-builder-config.js:55 | asarUnpack, extraResources, fileAssociations, protocols |  |
| Test database compose definitions | docker-compose.yml:29 |  | 25+ Docker database services used for integration and Playwright E2E test suites |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | targets | env | also_in | needs | in_daodan | port | port_in | surface | before | whole_system | runner | scope | configured_in | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | bks-root |  | . | pnpm, install, --frozen-lockfile, --fetch-timeout, 100000 | ci | dichiarato | .github/workflows/studio-test.yml:59 | pnpm install --frozen-lockfile --fetch-timeout 100000 | Installs workspace dependencies and builds native Electron addons via postinstall. | bks-root, beekeeper-studio, @beekeeperstudio/ui-kit | `{"HUSKY": "0"}` | .github/workflows/e2e-tests.yml:51, .github/workflows/e2e-smoke-test.yml:71, .github/workflows/ui-kit-publish.yml:22 | `{"tools": [{"name": "node", "at": "mise.toml:2"}, {"name": "pnpm", "at": "package.json:36"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| prepares | beekeeper-studio |  | apps/studio | pnpm, config:build | project | dichiarato | apps/studio/package.json:29 | "config:build": "CLI_MODE=1 tsx ./src/config/typesGenerator.ts" | Generates apps/studio/src/typings/bksConfig.d.ts from default.config.ini. |  |  | package.json:11 |  | not measured |  |  |  |  |  |  |  |  |  |
| prepares | beekeeper-studio |  | apps/studio | pnpm, test:integration:setup | project | dichiarato | apps/studio/package.json:32 | "test:integration:setup": "../../bin/get-instant-client.sh .instant" | Downloads Oracle Instant Client into apps/studio/.instant for Oracle integration tests. |  |  | package.json:19, .github/workflows/studio-test.yml:194 |  | not measured |  |  |  |  |  |  |  |  |  |
| prepares | beekeeper-studio |  | . | pnpm, -F, beekeeper-studio, exec, playwright, install, chromium | ci | dichiarato | .github/workflows/e2e-tests.yml:64 | pnpm -F beekeeper-studio exec playwright install chromium | Installs Playwright Chromium browser binary for E2E tests. |  |  | .github/workflows/e2e-smoke-test.yml:90 |  | not measured |  |  |  |  |  |  |  |  |  |
| starts | beekeeper-studio | Desktop shell | apps/studio | pnpm, electron:serve | project | dichiarato | apps/studio/package.json:28 | "electron:serve": | Builds workspace dependencies, runs Vite dev server on port 3003 and esbuild watch, and spawns Electron. |  |  | package.json:10, package.json:15 |  | not measured | 3003 | apps/studio/vite.config.mjs:67 | webview | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile", "--fetch-timeout", "100000"], "env": {"HUSKY": "0"}, "declared_in": ".github/workflows/studio-test.yml:59"}]` |  |  |  |  |  |
| starts | beekeeper-studio | Renderer UI | apps/studio | pnpm, dev:vite | project | dichiarato | apps/studio/package.json:34 | "dev:vite": "vite dev" | Starts the Vite development server for the Vue 2 renderer UI on port 3003. |  |  |  |  | not measured | 3003 | apps/studio/vite.config.mjs:67 | web |  |  |  |  |  |  |
| starts | @beekeeperstudio/ui-kit |  | apps/ui-kit | pnpm, dev | project | dichiarato | apps/ui-kit/package.json:158 | "dev": "vite -c vite.config.dev.ts" | Starts the local Vite sandbox app for developing UI Kit components. |  |  |  |  | not measured |  |  | web |  |  |  |  |  |  |
| prepares | html |  | apps/ui-kit/examples/html | npm, install | project | dichiarato | apps/ui-kit/examples/html/README.md:9 | npm install | Installs dependencies for the html UI Kit example as documented. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| starts | html |  | apps/ui-kit/examples/html | npm, run, dev | project | dichiarato | apps/ui-kit/examples/html/README.md:14 | npm run dev | Starts the Vite dev server for the plain HTML UI Kit example. |  |  | apps/ui-kit/examples/html/package.json:8 |  | not measured |  |  | web | `[{"root": "apps/ui-kit/examples/html", "argv": ["npm", "install"], "declared_in": "apps/ui-kit/examples/html/README.md:9"}]` |  |  |  |  |  |
| prepares | react |  | apps/ui-kit/examples/react | yarn, install | project | dichiarato | apps/ui-kit/examples/react/README.md:6 | yarn install | Installs dependencies for the react UI Kit example as documented. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| starts | react |  | apps/ui-kit/examples/react | yarn, dev | project | dichiarato | apps/ui-kit/examples/react/README.md:7 | yarn dev | Starts the Vite dev server for the React UI Kit example. |  |  | apps/ui-kit/examples/react/package.json:7 |  | not measured |  |  | web | `[{"root": "apps/ui-kit/examples/react", "argv": ["yarn", "install"], "declared_in": "apps/ui-kit/examples/react/README.md:6"}]` |  |  |  |  |  |
| starts |  | Desktop shell | . | pnpm, bks:dev | project | dichiarato | package.json:10 | "bks:dev": "pnpm -F beekeeper-studio electron:serve" | Starts the full desktop application (UI Kit build, esbuild main/utility watch, Vite renderer on 3003, and Electron). | beekeeper-studio |  | package.json:15 |  | not measured | 3003 | apps/studio/vite.config.mjs:67 | webview | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile", "--fetch-timeout", "100000"], "env": {"HUSKY": "0"}, "declared_in": ".github/workflows/studio-test.yml:59"}]` | yes |  |  |  |  |
| builds | @beekeeperstudio/ui-kit |  | apps/ui-kit | pnpm, build | project | dichiarato | apps/ui-kit/package.json:162 | "build": "vite build -c vite.config.ts --mode production | Builds Web Component and Vue 2 bundles plus TypeScript declarations for @beekeeperstudio/ui-kit. |  |  | package.json:13, .github/workflows/studio-test.yml:123, .github/workflows/ui-kit-publish.yml:28 |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | beekeeper-studio |  | apps/studio | pnpm, build | project | dichiarato | apps/studio/package.json:16 | "build": "pnpm build:deps && concurrently | Builds UI Kit dependency, esbuild main/preload/utility bundles, and Vite production renderer bundle. |  |  | .github/workflows/e2e-tests.yml:103, .github/workflows/e2e-smoke-test.yml:97 |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | beekeeper-studio |  | apps/studio | pnpm, electron:build | project | dichiarato | apps/studio/package.json:27 | "electron:build": "pnpm build && pnpm electron-builder --config ./electron-builder-config.js" | Builds application bundles and packages platform desktop installers via electron-builder. |  |  | package.json:9, package.json:14, .github/workflows/studio-build-non-production.yml:116 |  | not measured |  |  |  |  |  |  |  |  |  |
| builds |  |  | . | pnpm, bks:build | project | dichiarato | package.json:9 | "bks:build": "pnpm -F beekeeper-studio electron:build" | Runs the desktop packaging build from the workspace root. | beekeeper-studio |  | package.json:14, CLAUDE.md:48 |  | not measured |  |  |  | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile", "--fetch-timeout", "100000"], "env": {"HUSKY": "0"}, "declared_in": ".github/workflows/studio-test.yml:59"}]` | yes |  |  |  |  |
| builds | html |  | apps/ui-kit/examples/html | npm, run, build | project | dichiarato | apps/ui-kit/examples/html/package.json:9 | "build": "vite build" | Builds the plain HTML UI Kit example with Vite. |  |  |  |  | not measured |  |  |  | `[{"root": "apps/ui-kit/examples/html", "argv": ["npm", "install"], "declared_in": "apps/ui-kit/examples/html/README.md:9"}]` |  |  |  |  |  |
| builds | react |  | apps/ui-kit/examples/react | yarn, build | project | dichiarato | apps/ui-kit/examples/react/package.json:8 | "build": "vite build" | Builds the React UI Kit example with Vite. |  |  |  |  | not measured |  |  |  | `[{"root": "apps/ui-kit/examples/react", "argv": ["yarn", "install"], "declared_in": "apps/ui-kit/examples/react/README.md:6"}]` |  |  |  |  |  |
| tests | beekeeper-studio |  | apps/studio | pnpm, test:unit | project | dichiarato | apps/studio/package.json:19 | "test:unit": "cross-env TEST_MODE=1 ELECTRON_RUN_AS_NODE=1 | Runs the 182 Vitest unit test specs under Electron-as-Node in jsdom. |  |  |  |  | not measured |  |  |  |  |  | vitest | unit | apps/studio/vitest.config.mjs:1 |  |
| tests | bks-root |  | . | pnpm, test:unit | project | dichiarato | package.json:20 | "test:unit": "pnpm -F beekeeper-studio test:unit && pnpm -F ui-kit test" | Runs Studio and UI Kit unit test scripts from the workspace root. | beekeeper-studio, @beekeeperstudio/ui-kit |  | CLAUDE.md:54 |  | not measured |  |  |  | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile", "--fetch-timeout", "100000"], "env": {"HUSKY": "0"}, "declared_in": ".github/workflows/studio-test.yml:59"}]` | no | vitest | unit |  |  |
| tests | beekeeper-studio |  | . | pnpm, -F, beekeeper-studio, run, test:unit, --silent | ci | dichiarato | .github/workflows/studio-test.yml:126 | pnpm -F beekeeper-studio run test:unit --silent | Runs studio unit tests in GitHub Actions CI. |  |  |  |  | not measured |  |  |  | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile", "--fetch-timeout", "100000"], "declared_in": ".github/workflows/studio-test.yml:97"}, {"root": ".", "argv": ["pnpm", "lib:build"], "declared_in": ".github/workflows/studio-test.yml:123"}]` |  | vitest | unit |  |  |
| tests | beekeeper-studio |  | apps/studio | pnpm, vitest:ci | project | dichiarato | apps/studio/package.json:22 | "vitest:ci": "cross-env TEST_MODE=1 ELECTRON_RUN_AS_NODE=1 | Runs non-Docker integration tests (models, logging, exports, plugins). |  |  | apps/studio/package.json:18, package.json:23, package.json:24 |  | not measured |  |  |  |  |  | vitest | integration | apps/studio/vitest.ci.config.mjs:1 |  |
| tests | beekeeper-studio |  | . | pnpm, -F, beekeeper-studio, run, vitest:ci, --silent | ci | dichiarato | .github/workflows/studio-test.yml:129 | pnpm -F beekeeper-studio run vitest:ci --silent | Runs non-Docker studio integration tests in GitHub Actions CI. |  |  |  |  | not measured |  |  |  |  |  | vitest | integration |  |  |
| tests | beekeeper-studio |  | apps/studio | pnpm, test:integration | project | dichiarato | apps/studio/package.json:31 | "test:integration": "../../bin/integration-tests.sh" | Runs Docker-backed database driver integration tests via bin/integration-tests.sh. |  |  | package.json:18, .github/workflows/studio-test.yml:206 | `{"tools": [{"name": "docker", "at": "apps/studio/tests/vitest/integration/lib/db/backup-clients/postgres-backup.spec.ts:112"}, {"name": "Oracle Instant Client (Oracle thick driver)", "at": "apps/studio/package.json:32"}, {"name": "PostgreSQL 15 CLI tools (backup suite)", "at": ".github/workflows/studio-test.yml:198"}]}` | not measured |  |  |  |  |  | vitest | integration | apps/studio/vitest.integration.config.mjs:1 | Database suites can start containers through Testcontainers. Oracle requires Instant Client when exercising its thick driver, and the PostgreSQL backup suite requires the PostgreSQL 15 CLI tools. |
| tests | beekeeper-studio |  | apps/studio | pnpm, test:codemirror | project | dichiarato | apps/studio/package.json:17 | "test:codemirror": "cross-env TEST_MODE=1 ELECTRON_RUN_AS_NODE=1 | Runs CodeMirror SQL/MongoDB completion specs in jsdom. |  |  | package.json:25 |  | not measured |  |  |  |  |  | vitest | integration | apps/studio/vitest.codemirror.config.mjs:1 |  |
| tests | beekeeper-studio | Desktop shell | apps/studio | pnpm, test:e2e | project | dichiarato | apps/studio/package.json:23 | "test:e2e": "cross-env TEST_MODE=1 pnpm playwright test --config=playwright.config.ts" | Runs Playwright Electron E2E tests against the built desktop application. |  |  | package.json:16 |  | not measured |  |  | webview | `[{"root": "apps/studio", "argv": ["pnpm", "build"], "declared_in": "apps/studio/package.json:16"}]` |  | playwright | ui | apps/studio/playwright.config.ts:1 |  |
| tests | beekeeper-studio | Desktop shell | . | pnpm, -F, beekeeper-studio, test:e2e:ci | ci | dichiarato | .github/workflows/e2e-tests.yml:112 | pnpm -F beekeeper-studio test:e2e:ci | Runs Playwright Electron E2E suite in CI under Xvfb against Docker PostgreSQL 15. |  | `{"ELECTRON_ENABLE_LOGGING": "1", "ELECTRON_DISABLE_SANDBOX": "1", "ELECTRON_EXTRA_LAUNCH_ARGS": "--disable-gpu"}` |  | `{"services": [{"name": "psql15", "at": ".github/workflows/e2e-tests.yml:106"}]}` | not measured |  |  | webview | `[{"root": ".", "argv": ["pnpm", "-F", "beekeeper-studio", "build"], "declared_in": ".github/workflows/e2e-tests.yml:103"}, {"root": ".", "argv": ["docker", "compose", "up", "psql15", "-d", "--wait"], "declared_in": ".github/workflows/e2e-tests.yml:106"}]` |  | playwright | ui | apps/studio/playwright.ci.config.ts:1 |  |
| tests | beekeeper-studio | Desktop shell | . | pnpm, -F, beekeeper-studio, test:e2e:smoke | ci | dichiarato | .github/workflows/e2e-smoke-test.yml:104 | pnpm -F beekeeper-studio test:e2e:smoke | Runs Playwright Electron appLaunch smoke test in CI. |  | `{"ELECTRON_ENABLE_LOGGING": "1", "ELECTRON_DISABLE_SANDBOX": "1", "ELECTRON_EXTRA_LAUNCH_ARGS": "--disable-gpu"}` | apps/studio/package.json:25 |  | not measured |  |  | webview | `[{"root": ".", "argv": ["pnpm", "-F", "beekeeper-studio", "build"], "declared_in": ".github/workflows/e2e-smoke-test.yml:97"}]` |  | playwright | ui | apps/studio/playwright.smoke.config.ts:1 |  |
| tests | @beekeeperstudio/ui-kit |  | apps/ui-kit | pnpm, test | project | dichiarato | apps/ui-kit/package.json:161 | "test": "vitest run" | Runs the 10 Vitest component unit tests for @beekeeperstudio/ui-kit in happy-dom. |  |  |  |  | not measured |  |  |  |  |  | vitest | unit | apps/ui-kit/vitest.config.js:1 |  |
| tests | @beekeeperstudio/ui-kit |  | . | pnpm, -F, @beekeeperstudio/ui-kit, run, test, --silent | ci | dichiarato | .github/workflows/studio-test.yml:132 | pnpm -F @beekeeperstudio/ui-kit run test --silent | Runs UI Kit Vitest unit tests in GitHub Actions CI. |  |  | .github/workflows/ui-kit-publish.yml:25 |  | not measured |  |  |  |  |  | vitest | unit |  |  |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TEST_MODE | Switches platform paths to ./tmp and disables packaged Electron behaviors during Vitest and Playwright runs. | no | beekeeper-studio | tests | apps/studio/src/common/platform_info/mainPlatformInfo.ts:49, apps/studio/src-commercial/entrypoints/preload.ts:16 | yes |  | `[{"where": "script", "at": "apps/studio/package.json:19", "how": "literal"}, {"where": "script", "at": "bin/integration-tests.sh:9", "how": "literal"}]` |  |
| ELECTRON_RUN_AS_NODE | Runs the bundled Electron binary in plain Node.js mode so Vitest executes against Electron-compiled native modules. | no | beekeeper-studio | tests, builds | apps/studio/package.json:19 | yes |  | `[{"where": "script", "at": "apps/studio/package.json:19", "how": "literal"}, {"where": "script", "at": "bin/integration-tests.sh:8", "how": "literal"}, {"where": "ci", "at": ".github/workflows/studio-build-non-production.yml:99", "how": "literal"}]` |  |
| NODE_ENV | Selects development or production build and logging behavior. | no | beekeeper-studio | starts, builds, tests | apps/studio/src/common/platform_info/mainPlatformInfo.ts:39, apps/studio/esbuild.mjs:87 | no | apps/studio/esbuild.mjs:77 |  |  |
| BKS_LOG_LEVEL | Overrides the electron-log verbosity level (error, warn, info, verbose, debug, silly). | no | beekeeper-studio | starts, debug | apps/studio/src/common/platform_info/mainPlatformInfo.ts:37 | no | apps/studio/src/common/platform_info/mainPlatformInfo.ts:40 |  |  |
| DEBUG | Enables verbose silly logging and debug helpers across Electron processes. | no | beekeeper-studio | starts, debug | apps/studio/src/common/platform_info/mainPlatformInfo.ts:122 | no |  |  |  |
| BEEKEEPER_DISABLE_UPDATES | Disables automatic GitHub release update checks at startup. | no | beekeeper-studio | starts | apps/studio/src/common/platform_info/mainPlatformInfo.ts:59 | no |  |  | automatic update checks |
| BKS_PLUGIN_GITHUB_TOKEN | Optional GitHub personal access token raising API rate limits for plugin and theme registry lookups. | yes | beekeeper-studio | starts, tests | apps/studio/src/services/extension/ExtensionRepositoryService.ts:28 | no |  |  | authenticated GitHub plugin/theme registry requests |
| BKS_PLUGIN_GITHUB_API_BASE_URL | Optional custom GitHub API base URL for plugin and theme repository discovery. | no | beekeeper-studio | starts, tests | apps/studio/src/services/extension/ExtensionRepositoryService.ts:26 | no |  |  |  |
| CLI_MODE | Runs config type generation outside the Electron runtime. | no | beekeeper-studio | prepares | apps/studio/src/config/typesGenerator.ts:44, apps/studio/src/common/bksConfig/mainBksConfig.ts:234 | no |  | `[{"where": "script", "at": "apps/studio/package.json:29", "how": "literal"}]` |  |
| PORTABLE_EXECUTABLE_DIR | Directory used by Windows portable builds to store beekeeper_studio_data beside the executable. | no | beekeeper-studio | starts | apps/studio/src/common/platform_info/mainPlatformInfo.ts:72, apps/studio/src-commercial/entrypoints/preload.ts:18 | no |  |  | Windows portable mode data directory |
| ORACLE_CLI_PATH | Path to the downloaded Oracle Instant Client directory used during Oracle integration tests. | no | beekeeper-studio | tests | apps/studio/tests/vitest/integration/lib/db/clients/oracle.spec.js:82, apps/studio/tests/vitest/integration/lib/db/clients/oracle/roleTests.ts:11 | no |  | `[{"where": "script", "at": "bin/integration-tests.sh:33", "how": "reference"}]` | Oracle thick-mode integration tests |
| HUSKY | Set to 0 in CI to skip husky Git hook installation during pnpm install. | no | bks-root | prepares | package.json:27 | no |  | `[{"where": "ci", "at": ".github/workflows/studio-test.yml:61", "how": "literal"}]` |  |
| ELECTRON_ENABLE_LOGGING | Enables Electron internal stdout/stderr logging during headless Playwright E2E runs. | no | beekeeper-studio | tests | .github/workflows/e2e-tests.yml:115 | no |  | `[{"where": "ci", "at": ".github/workflows/e2e-tests.yml:115", "how": "literal"}, {"where": "ci", "at": ".github/workflows/e2e-smoke-test.yml:107", "how": "literal"}]` |  |
| ELECTRON_DISABLE_SANDBOX | Disables Chromium sandbox for Linux CI container E2E test execution. | no | beekeeper-studio | tests | .github/workflows/e2e-tests.yml:116 | no |  | `[{"where": "ci", "at": ".github/workflows/e2e-tests.yml:116", "how": "literal"}, {"where": "ci", "at": ".github/workflows/e2e-smoke-test.yml:108", "how": "literal"}]` |  |
| ELECTRON_EXTRA_LAUNCH_ARGS | Passes extra Electron flags such as --disable-gpu in headless CI runners. | no | beekeeper-studio | tests | .github/workflows/e2e-tests.yml:117 | no |  | `[{"where": "ci", "at": ".github/workflows/e2e-tests.yml:117", "how": "literal"}, {"where": "ci", "at": ".github/workflows/e2e-smoke-test.yml:109", "how": "literal"}]` |  |
| GH_TOKEN | GitHub token used by electron-builder to upload signed release artifacts. | yes | beekeeper-studio | release | .github/workflows/studio-publish.yml:285 | yes |  | `[{"where": "ci", "at": ".github/workflows/studio-publish.yml:285", "how": "secret"}, {"where": "ci", "at": ".github/workflows/studio-publish.yml:299", "how": "secret"}]` |  |
| GCP_ACCESS_TOKEN | Short-lived Google Cloud OAuth access token authenticating jsign against Cloud KMS for Windows installer signing. | yes | beekeeper-studio | release | apps/studio/build/win/sign.js:30 | yes |  | `[{"where": "ci", "at": ".github/workflows/studio-publish.yml:283", "how": "secret"}]` | Windows code signing via GCP Cloud KMS |
| GCP_KMS_KEYRING | GCP Cloud KMS keyring resource path used by jsign during Windows release signing. | yes | beekeeper-studio | release | apps/studio/build/win/sign.js:11 | no |  | `[{"where": "ci", "at": ".github/workflows/studio-publish.yml:281", "how": "secret"}]` | Windows code signing via GCP Cloud KMS |
| GCP_KMS_KEY | GCP Cloud KMS key alias used by jsign during Windows release signing. | yes | beekeeper-studio | release | apps/studio/build/win/sign.js:13 | no |  | `[{"where": "ci", "at": ".github/workflows/studio-publish.yml:282", "how": "secret"}]` | Windows code signing via GCP Cloud KMS |
| WIN_CERT_FILE | Path to the decoded public EV certificate chain PEM file passed to jsign. | no | beekeeper-studio | release | apps/studio/build/win/sign.js:16 | no |  | `[{"where": "ci", "at": ".github/workflows/studio-publish.yml:149", "how": "reference"}]` | Windows code signing via GCP Cloud KMS |
| APPLE_ID | Apple Developer account email used by electron-builder for macOS app notarization. | yes | beekeeper-studio | release | .github/workflows/studio-publish.yml:293 | no |  | `[{"where": "ci", "at": ".github/workflows/studio-publish.yml:293", "how": "secret"}]` | macOS release notarization |
| APPLE_APP_SPECIFIC_PASSWORD | Apple app-specific password authenticating macOS notarization in release builds. | yes | beekeeper-studio | release | .github/workflows/studio-publish.yml:295 | no |  | `[{"where": "ci", "at": ".github/workflows/studio-publish.yml:295", "how": "secret"}]` | macOS release notarization |
| CSC_KEY_PASSWORD | Password unlocking the macOS signing certificate bundle (CSC_LINK) during electron-builder releases. | yes | beekeeper-studio | release | .github/workflows/studio-publish.yml:298 | no |  | `[{"where": "ci", "at": ".github/workflows/studio-publish.yml:298", "how": "secret"}]` | macOS code signing |
| NODE_AUTH_TOKEN | npm publish token used by CI to release @beekeeperstudio/ui-kit. | yes | @beekeeperstudio/ui-kit | release | .github/workflows/ui-kit-publish.yml:33 | yes |  | `[{"where": "ci", "at": ".github/workflows/ui-kit-publish.yml:33", "how": "secret"}]` |  |

## 17. Logins

| unit | interface | method | has | what | external | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | Workspace sign-in and license modals | form | <form @submit.prevent="login"> | Optional email and password sign-in to a Beekeeper Studio Cloud team workspace; local database features work without signing in. | Beekeeper Studio Cloud | apps/studio/src/components/data/WorkspaceSignInModal.vue:7 | apps/studio/src/lib/cloud/CloudClient.ts:61 | `{"from": "external", "env": [], "at": "apps/studio/src/components/data/WorkspaceSignInModal.vue:48"}` | Team workspace cloud sign-in, Periodic team workspace synchronization |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Top-level .claude directory and root dotfiles (.editorconfig, .eslintrc.js, .gitattributes, .gitignore, postcss.config.js, vetur.config.js) and localized README/markdown files | Editor/agent tooling, lint/style configs, and documentation files owned at the repository root rather than runtime system components. |
| Individual database driver protocols (20+ engines) and per-entity TypeORM tables beyond the five core domain entities | Summarized under Target database servers and Local application database (24 TypeORM entities total in apps/studio/src/common/appdb/models/) to stay at system-map granularity. |
| Beekeeper Studio Cloud backend server implementation | The cloud API server (app.beekeeperstudio.io) lives outside this repository; only its client calls in apps/studio/src/lib/cloud/ are present here. |
| Bundled plugin source code (@beekeeperstudio/bks-ai-shell and @beekeeperstudio/bks-er-diagram) | Installed as npm dependencies and packaged into extraResources at build time; their source repositories live outside this checkout. |

### Of the graph

| what | why |
| --- | --- |
| No HTTP server routes | The desktop app has no HTTP router. Representative Electron IPC and UtilityProcess RPC calls are recorded in routes, with channel families in entry_points.ipc. |
| Individual MessagePort RPC handlers (280+ keys across 22 handler modules) are grouped by handler family rather than enumerated one by one | connHandlers.ts alone defines 164 handler keys and appDbHandlers.ts generates CRUD handlers dynamically via handlersFor() for 17 TypeORM entities. |
| 260 test spec files (182 studio unit, 39 DB integration, 14 non-DB integration, 1 codemirror, 14 Playwright E2E, 10 UI Kit unit) are represented by one entry per suite/category | Enumerating every spec file in a 2,095-file monorepo would exceed useful graph reference density while adding no structural distinction. |
| Database driver runtime protocol calls across 20+ SQL and NoSQL clients | Summarized under Target database servers rather than listing each driver's socket/HTTP dialect call separately. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| bks-root | bks-root has no runtime of its own | Private pnpm workspace root; its bks:dev and electron:serve scripts delegate to apps/studio. | not_started |
| html | apps/ui-kit/examples/html has no test suite | Standalone Vite HTML demo with dev, build, and preview scripts only. | no_tests |
| react | apps/ui-kit/examples/react has no test suite | Standalone Vite React demo with dev, build, lint, and preview scripts only. | no_tests |
| @beekeeperstudio/ui-kit | No declared debug command for @beekeeperstudio/ui-kit, html, or react | Only apps/studio has VS Code Electron debug launch configurations in .vscode/launch.json. | no_debug |
| @beekeeperstudio/ui-kit | Dev server ports for @beekeeperstudio/ui-kit, html, and react are not pinned in config | vite.config.dev.ts and the example vite configs rely on Vite's default port (5173) without declaring server.port. | port_not_declared |
| beekeeper-studio | No seeded or fixture Beekeeper Studio Cloud account in the repository | Team workspace sign-in authenticates against the external app.beekeeperstudio.io service (or a separate local cloud backend on localhost:3000 in development). | no_test_account |
| beekeeper-studio | Cloud workspace sync, commercial license verification, AWS/Entra/BigQuery cloud auth, and release signing require external accounts | Credentials for Beekeeper Studio Cloud, AWS, Microsoft Entra ID, Google Cloud, Apple notarization, and GCP KMS are external to the repository. | external_account_required |
| bks-root | Lint, script checks, release scripts, and MkDocs documentation commands | Root package.json declares all:lint, postinstall, prepack, postpack; bin/ holds check-* and release scripts; docs-check.yml runs python -m mkdocs build --strict. | other_kind |
| beekeeper-studio | ESLint and code-signing/packaging helper scripts | apps/studio/package.json declares lint and postinstall; apps/studio/build/ holds packaging and signing hooks. | other_kind |
| react | ESLint script in React UI Kit example | apps/ui-kit/examples/react/package.json declares lint (eslint .). | other_kind |
| beekeeper-studio | No current launch or attach configuration established for the Electron desktop app. | The declared VS Code entries at .vscode/launch.json:5 and :23 depend on an obsolete launch path. The main configuration points at dist_electron and calls vue-cli-service through .vscode/tasks.json, while electron:serve now starts Vite and esbuild from apps/studio/package.json:28. | no_debug |
