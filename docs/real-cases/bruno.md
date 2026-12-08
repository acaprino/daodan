# Bruno (`bruno`)

Written by `python tests/references/case_pages.py` from the references in `examples/bruno/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/usebruno/bruno |
| commit | ad05959d45893743d618b2c3c73b05a8d18566db |
| licence | MIT |
| why | Large npm-workspaces Electron, React/Rsbuild, and Node.js CLI monorepo (18 workspace packages plus one non-workspace stub package) with 264 Electron IPC channels, embedded SQLite cache via node:sqlite, electron-store JSON stores, file-based .bru and OpenCollection YAML storage, an Express mock server, AI provider integrations including GitHub Copilot OAuth device flow, and Jest plus Playwright E2E suites. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 40 |
| flows | 10 |
| flow steps | 53 |
| modules | 20 |
| entry points | 59 |
| routes joined to callers | 7 |
| external calls | 12 |
| stores | 13 |
| declared commands | 57 |
| proposed commands | 0 |
| environment variables | 25 |
| of which secret | 3 |
| logins | 3 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Bruno | altro | internal |  |  | Open-source local-first API client spanning an Electron desktop app, React UI, Node.js CLI, local mock server, and shared protocol and file-format libraries. | . | `[{"at": "package.json:2", "has": "\"name\": \"usebruno\""}]` |  |  |  |  |  |  |
| Desktop Shell | applicazione | internal | Bruno | Desktop computer | Electron main process hosting the browser window, 264 IPC handlers, file watchers, OS keychain encryption, PTY terminal, and deep-link protocol handler. | packages/bruno-electron | `[{"at": "packages/bruno-electron/src/index.js:255", "has": "mainWindow = new BrowserWindow"}]` |  |  |  |  |  |  |
| Desktop UI | applicazione | internal | Bruno | Desktop Shell | React and Redux Toolkit renderer bundled by Rsbuild and loaded inside the Electron BrowserWindow. | packages/bruno-app, packages/bruno-graphql-docs | `[{"at": "packages/bruno-app/src/index.js:40", "has": "ReactDOM.createRoot(rootElement)"}, {"at": "packages/bruno-electron/src/index.js:382", "has": "mainWindow.loadURL(url)"}]` |  |  |  |  |  |  |
| CLI | applicazione | internal | Bruno | Desktop computer | Command-line runner (bru) for executing API collections, importing specs, and generating API documentation. | packages/bruno-cli | `[{"at": "packages/bruno-cli/bin/bru.js:13", "has": "require('../src').run()"}]` |  |  |  |  |  |  |
| Local Mock Server | servizio o API | internal | Bruno | Desktop Shell | Embedded Express HTTP server serving mock API responses generated from collection examples or OpenAPI specifications. | packages/bruno-mock-server | `[{"at": "packages/bruno-mock-server/src/mock-server.js:615", "has": "app.all('*', (req, res) => handleRequest"}]` | ALL * |  |  |  |  |  |
| Core Libraries | funzionalità | internal | Bruno |  | Shared workspace libraries for .bru and OpenCollection YAML parsing, filestore IO, request execution, JS scripting sandbox, format converters, and validation schemas. | packages/bruno-common, packages/bruno-converters, packages/bruno-filestore, packages/bruno-io, packages/bruno-js, packages/bruno-lang, packages/bruno-query, packages/bruno-requests, packages/bruno-schema, packages/bruno-schema-types, packages/bruno-toml | `[{"at": "packages/bruno-requests/src/index.ts:16", "has": "createVaultClient"}, {"at": "packages/bruno-js/package.json:2", "has": "\"name\": \"@usebruno/js\""}]` |  |  |  |  |  |  |
| Local SQLite Database | database | internal | Bruno | Local Disk | Embedded node:sqlite database (bruno.db) with companion blob storage (sqlite-files) storing file index entries, runner exchanges, and recent collections. | packages/bruno-sqlite, packages/bruno-electron/src/services/sqlite, packages/bruno-electron/src/ipc/sqlite.js | `[{"at": "packages/bruno-electron/src/services/sqlite/index.js:31", "has": "createDatabase(path.join(userData, 'bruno.db')"}]` |  |  |  |  |  |  |
| Test Server | servizio o API | internal | Bruno | Desktop computer | Local Express, GraphQL, WebSocket, and gRPC testbench server used by CLI and Playwright E2E test suites. | packages/bruno-tests | `[{"at": "packages/bruno-tests/src/index.js:70", "has": "app.get('/ping'"}, {"at": "packages/bruno-tests/src/grpc/index.js:48", "has": "helloService = proto.hello.HelloService.service"}]` | GET /ping, ALL /api/echo/everything, POST /api/auth/basic/protected, GET /api/auth/oauth2/authorization_code/authorize |  |  |  |  |  |
| Build and Release Automation | altro | internal | Bruno |  | Workspace setup, local development launchers, Electron packaging and notarization scripts, Playwright E2E configs, and GitHub Actions CI workflows. | scripts, .github/workflows, .github/actions, package.json, lerna.json, playwright.config.ts, playwright.benchmark.config.ts, playwright.merge.config.ts, eslint.config.js | `[{"at": "scripts/dev.js:38", "has": "const webProcess = spawn('npm', ['run', 'dev']"}, {"at": ".github/workflows/tests-windows.yml:1", "has": "name:"}]` |  |  |  |  |  |  |
| Workspace and Request Studio | schermata | internal | Desktop UI | Desktop Shell | Primary desktop view combining workspace overview, collection sidebar, and HTTP, GraphQL, gRPC, and WebSocket request and response panes. | packages/bruno-app/src/pages/Bruno, packages/bruno-app/src/components/WorkspaceHome, packages/bruno-app/src/components/Sidebar, packages/bruno-app/src/components/RequestTabPanel, packages/bruno-app/src/components/RequestPane, packages/bruno-app/src/components/ResponsePane | `[{"at": "packages/bruno-app/src/pages/Bruno/index.js:49", "has": "export default function Main()"}, {"at": "packages/bruno-app/src/components/RequestPane/QueryUrl/index.js:31", "has": "const QueryUrl ="}]` |  |  |  |  |  |  |
| Collection Runner View | schermata | internal | Desktop UI | Desktop Shell | Batch collection runner screen displaying run configuration, live progress, assertions, and stored response exchanges. | packages/bruno-app/src/components/RunnerResults, packages/bruno-app/src/hooks/useStoredRunnerExchange | `[{"at": "packages/bruno-app/src/components/RunnerResults/index.jsx:72", "has": "export default function RunnerResults({ collection })"}]` |  |  |  |  |  |  |
| AI Chat Sidebar | schermata | internal | Desktop UI | Desktop Shell | Interactive AI assistant panel and editor autocomplete for generating Bruno scripts, tests, app views, and docs. | packages/bruno-app/src/components/AiChatSidebar, packages/bruno-app/src/components/AIAssist, packages/bruno-app/src/providers/ReduxStore/slices/chat.js | `[{"at": "packages/bruno-app/src/providers/ReduxStore/slices/chat.js:388", "has": "ipcRenderer.send('renderer:ai-chat-stream'"}]` |  |  |  |  |  |  |
| Mock Server Dashboard | schermata | internal | Desktop UI | Desktop Shell | Screen for creating, starting, stopping, and inspecting local mock servers, route tables, and request logs. | packages/bruno-app/src/components/MockServer, packages/bruno-app/src/providers/ReduxStore/slices/mock-server | `[{"at": "packages/bruno-app/src/components/MockServer/MockServerDashboard/index.js:43", "has": "const MockServerDashboard = ({ instance, collection })"}]` |  |  |  |  |  |  |
| OpenAPI Sync View | schermata | internal | Desktop UI | Desktop Shell | Screen for viewing OpenAPI specifications, checking remote spec updates, inspecting drift, and syncing collection requests. | packages/bruno-app/src/components/OpenAPISyncTab, packages/bruno-app/src/components/ApiSpecPanel, packages/bruno-app/src/providers/ReduxStore/slices/openapi-sync.js | `[{"at": "packages/bruno-app/src/components/OpenAPISyncTab/index.js:18", "has": "const OpenAPISyncTab ="}]` |  |  |  |  |  |  |
| Preferences and AI Settings | schermata | internal | Desktop UI | Desktop Shell | Settings modal managing SSL/TLS, proxy, themes, keybindings, AI provider API keys, and GitHub Copilot sign-in. | packages/bruno-app/src/components/Preferences | `[{"at": "packages/bruno-app/src/components/Preferences/index.js:32", "has": "const Preferences = () =>"}, {"at": "packages/bruno-app/src/components/Preferences/AI/CopilotProviderCard/index.js:80", "has": "handleSignIn ="}]` |  |  |  |  |  |  |
| Notifications Panel | schermata | internal | Desktop UI | Desktop Shell | In-app notifications popover displaying product updates fetched from the Bruno App Info API. | packages/bruno-app/src/components/Notifications | `[{"at": "packages/bruno-app/src/components/Notifications/index.js:7", "has": "const Notifications = () =>"}]` |  |  |  |  |  |  |
| Integrated Devtools | schermata | internal | Desktop UI | Desktop Shell | Bottom drawer hosting request console logs, network inspector, and embedded PTY terminal sessions. | packages/bruno-app/src/components/Devtools | `[{"at": "packages/bruno-app/src/components/Devtools/index.js:11", "has": "const Devtools ="}]` |  |  |  |  |  |  |
| Network Execution IPC | servizio o API | internal | Desktop Shell |  | Electron main-process handlers executing HTTP, GraphQL, gRPC, WebSocket, OAuth2, and batch collection runner requests. | packages/bruno-electron/src/ipc/network | `[{"at": "packages/bruno-electron/src/ipc/network/index.js:1398", "has": "ipcMain.handle('send-http-request'"}, {"at": "packages/bruno-electron/src/ipc/network/index.js:1469", "has": "'renderer:run-collection-folder'"}]` |  |  |  |  |  |  |
| Collection and Workspace IPC | servizio o API | internal | Desktop Shell |  | Main-process IPC handlers and Chokidar watchers reading, writing, mounting, searching, and migrating local collections and workspaces. | packages/bruno-electron/src/ipc/collection.js, packages/bruno-electron/src/ipc/workspace.js, packages/bruno-electron/src/ipc/mount.js, packages/bruno-electron/src/ipc/collection-scan.js, packages/bruno-electron/src/ipc/collection-search.js, packages/bruno-electron/src/ipc/collection-export.js, packages/bruno-electron/src/ipc/yml-migration.js, packages/bruno-electron/src/ipc/global-environments.js, packages/bruno-electron/src/ipc/apiSpec.js, packages/bruno-electron/src/app/collection-watcher.js, packages/bruno-electron/src/app/workspace-watcher.js | `[{"at": "packages/bruno-electron/src/ipc/collection.js:587", "has": "ipcMain.handle('renderer:save-request'"}, {"at": "packages/bruno-electron/src/ipc/mount.js:9", "has": "'renderer:mount-collection-v2'"}]` |  |  |  |  |  |  |
| AI Provider IPC | servizio o API | internal | Desktop Shell |  | Main-process AI orchestration managing OpenAI, Anthropic, GitHub Copilot, and custom OpenAI-compatible chat streams, script generation, and autocomplete. | packages/bruno-electron/src/ipc/ai, packages/bruno-electron/src/utils/github-device-flow.js, packages/bruno-electron/src/utils/github-cli.js | `[{"at": "packages/bruno-electron/src/ipc/ai/chat.js:112", "has": "ipcMain.on('renderer:ai-chat-stream'"}, {"at": "packages/bruno-electron/src/ipc/ai/copilot.js:408", "has": "ipcMain.handle('renderer:ai-copilot-sign-in'"}]` |  |  |  |  |  |  |
| Git and OpenAPI Sync IPC | servizio o API | internal | Desktop Shell |  | Main-process handlers cloning Git repositories via simple-git and fetching remote OpenAPI specifications to detect and merge collection drift. | packages/bruno-electron/src/ipc/git.js, packages/bruno-electron/src/ipc/openapi-sync.js, packages/bruno-electron/src/utils/git.js | `[{"at": "packages/bruno-electron/src/ipc/git.js:33", "has": "ipcMain.handle('renderer:clone-git-repository'"}, {"at": "packages/bruno-electron/src/ipc/openapi-sync.js:1159", "has": "ipcMain.handle('renderer:check-openapi-updates'"}]` |  |  |  |  |  |  |
| Preferences and Notifications IPC | servizio o API | internal | Desktop Shell |  | Main-process handlers for application preferences, product notifications polling, mock server lifecycle IPC, and integrated PTY terminals. | packages/bruno-electron/src/ipc/preferences.js, packages/bruno-electron/src/ipc/notifications.js, packages/bruno-electron/src/ipc/mock-server, packages/bruno-electron/src/ipc/terminal.js | `[{"at": "packages/bruno-electron/src/ipc/preferences.js:56", "has": "ipcMain.handle('renderer:save-preferences'"}, {"at": "packages/bruno-electron/src/ipc/notifications.js:22", "has": "ipcMain.on('renderer:notifications-opened'"}]` |  |  |  |  |  |  |
| Electron App Stores | filesystem | internal | Desktop Shell | Local Disk | JSON configuration and encrypted credential stores managed via electron-store and Electron safeStorage (preferences, cookies, secrets, oauth2, ai-keys, ai-copilot, collection-security, global-environments). | packages/bruno-electron/src/store, packages/bruno-electron/src/utils/encryption.js | `[{"at": "packages/bruno-electron/src/store/preferences.js:282", "has": "this.store = new Store("}, {"at": "packages/bruno-electron/src/utils/encryption.js:72", "has": "safeStorage.encryptString(str)"}]` |  |  |  |  |  |  |
| File Index Entry | entità | internal | Local SQLite Database | Local SQLite Database | Cached parsed metadata and content hashes of mounted collection files stored in SQLite for fast collection loading. | packages/bruno-sqlite/migrations/0000002_file_index_entries.ts, packages/bruno-electron/src/services/mount/file-index.js, store:sqlite/file_index_entries | `[{"at": "packages/bruno-electron/src/services/mount/file-index.js:137", "has": "this.#statements.execute('file_index_upsert'"}]` |  |  |  |  |  |  |
| Runner Response | entità | internal | Local SQLite Database | Local SQLite Database | Stored request and response payloads from collection runner iterations backed by the runner_responses and files SQLite tables. | packages/bruno-sqlite/migrations/0000001_runner_responses.ts, packages/bruno-sqlite/migrations/0000003_files.ts, packages/bruno-electron/src/services/runner-exchange/index.js, store:sqlite/runner_responses | `[{"at": "packages/bruno-electron/src/services/runner-exchange/index.js:42", "has": "getStatements().execute('upsert_runner_response'"}]` |  |  |  |  |  |  |
| Recent Collection | entità | internal | Local SQLite Database | Local SQLite Database | Record of recently opened local collections persisted in the recent_collections SQLite table. | packages/bruno-sqlite/migrations/0000008_recent_collections.ts, packages/bruno-electron/src/services/recent-collections/index.js, store:sqlite/recent_collections | `[{"at": "packages/bruno-electron/src/services/recent-collections/index.js:50", "has": "statements.execute('record_recent_collection'"}]` |  |  |  |  |  |  |
| Developer | attore | external |  |  | API developer or QA engineer using the Bruno desktop application or bru CLI to build, test, mock, and sync API collections. |  | `[{"at": "packages/bruno-app/src/pages/Bruno/index.js:49", "has": "export default function Main()"}]` |  | packages/bruno-app/src/pages/Bruno/index.js:49, packages/bruno-cli/bin/bru.js:13 |  |  |  |  |
| Desktop computer | dispositivo | external |  |  | macOS, Windows, or Linux workstation executing the Electron desktop application, bru CLI, and local test servers. |  | `[{"at": "packages/bruno-electron/electron-builder-config.js:6", "has": "appId: 'com.usebruno.app'"}]` |  | packages/bruno-electron/electron-builder-config.js:27, packages/bruno-electron/electron-builder-config.js:60 |  |  |  |  |
| Local Disk | filesystem | external |  |  | User filesystem holding .bru and OpenCollection YAML collection folders, .env files, bruno.db SQLite storage, and electron-store JSON files. |  | `[{"at": "packages/bruno-electron/src/ipc/collection.js:599", "has": "await writeFile(pathname, content)"}]` |  | packages/bruno-electron/src/ipc/collection.js:599, packages/bruno-electron/src/services/sqlite/index.js:31 |  |  |  |  |
| Target API Server | servizio o API | external |  |  | External user-configured HTTP, GraphQL, gRPC, or WebSocket API endpoints targeted by Bruno requests and collection runs. |  | `[{"at": "packages/bruno-electron/src/ipc/network/index.js:1087", "has": "await axiosInstance(refreshExplicitHeaderNames(request))"}]` |  | packages/bruno-electron/src/ipc/network/index.js:1087, packages/bruno-cli/src/runner/run-single-request.js:751 | piattaforma di integrazione | user-configured API endpoints under exploration and testing | HTTP, GraphQL, gRPC, and WebSocket requests with optional OAuth2 or mutual TLS |  |
| Openai API | servizio o API | external |  |  | OpenAI HTTPS API used for AI assistant chat streaming, script generation, autocomplete, and API key validation. |  | `[{"at": "packages/bruno-electron/src/ipc/ai/providers.js:32", "has": "https://api.openai.com/v1/models"}]` |  | packages/bruno-electron/src/ipc/ai/providers.js:31, packages/bruno-electron/src/ipc/ai/providers.js:32 | provider | LLM inference for AI chat, script generation, and inline autocomplete | HTTPS REST and streaming API via @ai-sdk/openai | openai |
| Anthropic API | servizio o API | external |  |  | Anthropic Claude HTTPS API used for AI assistant chat streaming, script generation, autocomplete, and API key validation. |  | `[{"at": "packages/bruno-electron/src/ipc/ai/providers.js:43", "has": "https://api.anthropic.com/v1/models"}]` |  | packages/bruno-electron/src/ipc/ai/providers.js:42, packages/bruno-electron/src/ipc/ai/providers.js:43 | provider | LLM inference for AI chat, script generation, and inline autocomplete | HTTPS REST and streaming API via @ai-sdk/anthropic | anthropic |
| GitHub Copilot and OAuth | servizio o API | external |  |  | GitHub OAuth device-code endpoints and GitHub Copilot inference API used to authenticate users and power AI chat and autocomplete. |  | `[{"at": "packages/bruno-electron/src/ipc/ai/copilot.js:18", "has": "https://api.githubcopilot.com"}, {"at": "packages/bruno-electron/src/utils/github-device-flow.js:4", "has": "https://github.com/login/device/code"}]` |  | packages/bruno-electron/src/ipc/ai/copilot.js:17, packages/bruno-electron/src/ipc/ai/copilot.js:18, packages/bruno-electron/src/utils/github-device-flow.js:4 | provider | GitHub device-flow authentication and Copilot LLM inference | OAuth 2.0 device code flow and HTTPS Copilot API | github |
| PostHog Analytics | servizio o API | external |  |  | PostHog analytics endpoint receiving optional anonymous desktop telemetry events when NEXT_PUBLIC_POSTHOG_API_KEY is configured. |  | `[{"at": "packages/bruno-app/src/providers/App/useTelemetry.js:56", "has": "client.capture("}]` |  | packages/bruno-app/src/providers/App/useTelemetry.js:10, packages/bruno-electron/src/index.js:100 | provider | anonymous desktop usage telemetry | HTTPS event capture via posthog-node | posthog |
| Bruno App Info API | servizio o API | external |  |  | Hosted Bruno notifications endpoint (appinfo.usebruno.com) polled on app startup and when opening the notifications panel. |  | `[{"at": "packages/bruno-electron/src/ipc/notifications.js:6", "has": "https://appinfo.usebruno.com"}]` |  | packages/bruno-electron/src/ipc/notifications.js:6 | provider | in-app release and product notifications feed | HTTPS GET polling on launch and panel open |  |
| Remote Git Host | servizio o API | external |  |  | User-specified remote Git server cloned or queried for branches via simple-git when managing version-controlled API collections. |  | `[{"at": "packages/bruno-electron/src/ipc/git.js:33", "has": "renderer:clone-git-repository"}]` |  | packages/bruno-electron/src/ipc/git.js:33, packages/bruno-electron/src/utils/git.js:1 | piattaforma di integrazione | version-controlled remote repository for API collections | Git clone and remote branch listing via simple-git |  |
| Remote OpenAPI Spec Host | servizio o API | external |  |  | User-configured remote HTTP endpoint serving OpenAPI specifications fetched to compare drift and sync Bruno collections. |  | `[{"at": "packages/bruno-electron/src/ipc/openapi-sync.js:222", "has": "axiosInstance.get(cacheBustUrl"}]` |  | packages/bruno-electron/src/ipc/openapi-sync.js:222 | piattaforma di integrazione | upstream OpenAPI specification source for collection synchronization | HTTPS GET fetch via axios |  |
| Vault Secrets Server | servizio o API | external |  |  | HashiCorp Vault server accessed through the custom Vault client exported by @usebruno/requests. |  | `[{"at": "packages/bruno-requests/src/utils/node-vault.ts:259", "has": "process.env.VAULT_ADDR"}]` |  | packages/bruno-requests/src/utils/node-vault.ts:259 | piattaforma di integrazione | external secret retrieval for request environments and scripts | HTTPS REST API via custom Vault client in @usebruno/requests | hashicorp_vault |
| Apple Notary Service | servizio o API | external |  |  | Apple notarization service invoked by packages/bruno-electron/notarize.js after macOS code signing. |  | `[{"at": "packages/bruno-electron/notarize.js:23", "has": "await notarize("}]` |  | packages/bruno-electron/notarize.js:22 | provider | macOS desktop package notarization during release builds | HTTPS submission via @electron/notarize | apple |
| Github Actions CI | servizio o API | external |  |  | GitHub Actions workflows executing linting, unit tests, CLI tests, SSL/OAuth suites, Playwright E2E tests, and benchmarks. |  | `[{"at": ".github/workflows/lint-checks.yml:1", "has": "name: Lint Checks"}]` |  | .github/workflows/tests-linux.yml:1, .github/workflows/lint-checks.yml:1 | provider | continuous integration, lint checks, unit tests, Playwright E2E, and benchmarks | GitHub Actions workflows and composite actions | github.actions |

## 4. Flows

### Interactive API request execution

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Workspace and Request Studio, Network Execution IPC, Electron App Stores, Target API Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Developer triggers Send on an HTTP, GraphQL, gRPC, or WebSocket request |

**Effects**

| node | what |
| --- | --- |
| Target API Server | Target API receives the prepared request and returns a response |
| Workspace and Request Studio | Response payload, headers, timing, and test results are rendered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Workspace and Request Studio | request parameters and send trigger | attiva | packages/bruno-app/src/components/RequestPane/QueryUrl/index.js:31 | const QueryUrl = ({ item, collection, handleRun }) |
| 2 | Workspace and Request Studio | Network Execution IPC | request item, collection, environment, and runtime variables over IPC | chiama | packages/bruno-app/src/utils/network/index.js:52 | .invoke('send-http-request', item, collection, environment, runtimeVariables) |
| 3 | Electron App Stores | Network Execution IPC | TLS, proxy, cookie jar, and OAuth2 settings | legge | packages/bruno-electron/src/store/preferences.js:455 | request.sslVerification |
| 4 | Network Execution IPC | Target API Server | prepared HTTP request with interpolated variables and auth headers | chiama | packages/bruno-electron/src/ipc/network/index.js:1087 | await axiosInstance(refreshExplicitHeaderNames(request)) |
| 5 | Network Execution IPC | Workspace and Request Studio | response status, headers, body, and script test results | trasferisce | packages/bruno-electron/src/ipc/network/index.js:1437 | return response; |

### Collection runner batch execution

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Developer, Collection Runner View, Network Execution IPC, Target API Server, Runner Response |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Developer starts a collection or folder run in the runner panel |

**Effects**

| node | what |
| --- | --- |
| Runner Response | Request and response payloads are persisted in SQLite runner_responses and files tables |
| Collection Runner View | Pass/fail summary and inspectable response exchanges are displayed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Collection Runner View | selected requests, tags, delay, and environment | attiva | packages/bruno-app/src/components/RunnerResults/index.jsx:194 | dispatch(runCollectionFolder(collection.uid |
| 2 | Collection Runner View | Network Execution IPC | collection runner execution command | chiama | packages/bruno-app/src/providers/ReduxStore/slices/collections/actions.js:872 | 'renderer:run-collection-folder' |
| 3 | Network Execution IPC | Target API Server | sequential API requests across collection items | chiama | packages/bruno-electron/src/ipc/network/index.js:1935 | await axiosInstance(refreshExplicitHeaderNames(request)) |
| 4 | Network Execution IPC | Runner Response | serialized request and response payloads | scrive | packages/bruno-electron/src/services/runner-exchange/index.js:42 | getStatements().execute('upsert_runner_response' |
| 5 | Runner Response | Collection Runner View | stored runner exchange retrieved via SQLite IPC | legge | packages/bruno-app/src/hooks/useStoredRunnerExchange/index.js:14 | 'datastore:runner_responses:get_runner_response' |

### Local collection authoring and file-index caching

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati, tecnico |
| nodes | Developer, Workspace and Request Studio, Collection and Workspace IPC, Local Disk, File Index Entry, Recent Collection |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Developer opens or saves a request inside a local Bruno collection |

**Effects**

| node | what |
| --- | --- |
| Local Disk | Collection .bru or OpenCollection YAML file is written on disk |
| File Index Entry | Parsed file metadata and hash are cached in SQLite |
| Recent Collection | Opened collection path is recorded in SQLite recent_collections |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Workspace and Request Studio | edited request definition and save command | attiva | packages/bruno-app/src/providers/ReduxStore/slices/collections/actions.js:179 | ipcRenderer.invoke('renderer:save-request' |
| 2 | Workspace and Request Studio | Collection and Workspace IPC | validated request JSON and target pathname | chiama | packages/bruno-electron/src/ipc/collection.js:587 | ipcMain.handle('renderer:save-request' |
| 3 | Collection and Workspace IPC | Local Disk | serialized .bru or YAML request file | scrive | packages/bruno-electron/src/ipc/collection.js:599 | await writeFile(pathname, content) |
| 4 | Local Disk | Collection and Workspace IPC | filesystem change notifications from Chokidar watcher | legge | packages/bruno-electron/src/app/collection-watcher.js:833 | chokidar.watch(watchPath |
| 5 | Collection and Workspace IPC | File Index Entry | parsed file entry metadata and content hash | scrive | packages/bruno-electron/src/services/mount/file-index.js:137 | this.#statements.execute('file_index_upsert' |
| 6 | Collection and Workspace IPC | Recent Collection | collection path and timestamp | scrive | packages/bruno-electron/src/services/recent-collections/index.js:50 | statements.execute('record_recent_collection' |

### CLI collection execution

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | Developer, CLI, Local Disk, Core Libraries, Target API Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | Developer or CI job runs bru run on a local collection directory |

**Effects**

| node | what |
| --- | --- |
| Target API Server | Collection requests are executed headlessly against target APIs |
| Local Disk | Optional JSON, JUnit, or HTML test reports are written to disk |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | CLI | bru run arguments, environment name, and reporter options | attiva | packages/bruno-cli/src/commands/run.js:23 | const command = 'run [paths...]' |
| 2 | Local Disk | CLI | collection .bru or OpenCollection YAML files and environment definitions | legge | packages/bruno-cli/src/commands/run.js:379 | const collection = createCollectionJsonFromPathname(collectionPath); |
| 3 | CLI | Core Libraries | request scripts, assertions, and auth helpers | chiama | packages/bruno-cli/src/runner/run-single-request.js:22 | require('@usebruno/requests') |
| 4 | CLI | Target API Server | HTTP requests via configured axios instance | chiama | packages/bruno-cli/src/runner/run-single-request.js:751 | await axiosInstance(refreshExplicitHeaderNames(request)) |
| 5 | CLI | Local Disk | JUnit, JSON, or HTML execution report | scrive | packages/bruno-cli/src/commands/run.js:1027 | fs.writeFileSync(path, JSON.stringify(outputJson, null, 2)) |

### Local mock server hosting

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | Developer, Mock Server Dashboard, Preferences and Notifications IPC, Local Mock Server, Local Disk |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Developer starts a mock server for a collection or OpenAPI spec |

**Effects**

| node | what |
| --- | --- |
| Local Mock Server | Local Express HTTP listener serves matching mock responses on the configured port |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Mock Server Dashboard | mock server configuration and start action | attiva | packages/bruno-app/src/components/MockServer/MockServerDashboard/index.js:141 | dispatch(startMockServer(payload)) |
| 2 | Mock Server Dashboard | Preferences and Notifications IPC | mock server start payload over IPC | chiama | packages/bruno-app/src/providers/ReduxStore/slices/mock-server/index.js:29 | window.ipcRenderer.invoke('renderer:mock-server-start', payload) |
| 3 | Preferences and Notifications IPC | Local Mock Server | start command with port and collection or spec location | chiama | packages/bruno-electron/src/ipc/mock-server/index.js:90 | mockServer.start(payload) |
| 4 | Local Disk | Local Mock Server | mock response definitions and OpenAPI spec routes | legge | packages/bruno-mock-server/src/mock-server.js:58 | buildRouteMapFromMockResponses(resolvedLocation) |

### GitHub Copilot device-flow sign-in and AI key configuration

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Developer, Preferences and AI Settings, AI Provider IPC, GitHub Copilot and OAuth, Openai API, Anthropic API, Electron App Stores |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Developer initiates GitHub Copilot sign-in or enters an OpenAI or Anthropic API key |

**Effects**

| node | what |
| --- | --- |
| Electron App Stores | Encrypted Copilot OAuth token or provider API key is persisted in ai-copilot and ai-keys stores |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Preferences and AI Settings | Copilot sign-in click or provider API key | attiva | packages/bruno-app/src/components/Preferences/AI/CopilotProviderCard/index.js:82 | await copilotSignIn() |
| 2 | Preferences and AI Settings | AI Provider IPC | sign-in or API key save IPC request | chiama | packages/bruno-app/src/utils/ai/index.js:35 | callIpc('renderer:ai-copilot-sign-in') |
| 3 | AI Provider IPC | GitHub Copilot and OAuth | OAuth device code request and token polling | chiama | packages/bruno-electron/src/ipc/ai/copilot.js:364 | requestDeviceCode({ clientId: COPILOT_OAUTH_CLIENT_ID |
| 4 | AI Provider IPC | Openai API | API key validation request to /v1/models | chiama | packages/bruno-electron/src/ipc/ai/providers.js:32 | https://api.openai.com/v1/models |
| 5 | AI Provider IPC | Anthropic API | API key validation request to /v1/models | chiama | packages/bruno-electron/src/ipc/ai/providers.js:43 | https://api.anthropic.com/v1/models |
| 6 | AI Provider IPC | Electron App Stores | encrypted OAuth session and provider API keys | scrive | packages/bruno-electron/src/store/ai-keys.js:12 | setKey(providerId, apiKey) |

### AI assistant chat and script generation

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Developer, AI Chat Sidebar, AI Provider IPC, Electron App Stores, Openai API, Anthropic API, GitHub Copilot and OAuth |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Developer submits a prompt in the AI Chat Sidebar for script or docs generation |

**Effects**

| node | what |
| --- | --- |
| AI Chat Sidebar | Streamed assistant reply and proposed script edits are displayed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | AI Chat Sidebar | prompt text and selected model | attiva | packages/bruno-app/src/providers/ReduxStore/slices/chat.js:388 | ipcRenderer.send('renderer:ai-chat-stream' |
| 2 | AI Chat Sidebar | AI Provider IPC | chat messages, active request context, and target content type | chiama | packages/bruno-electron/src/ipc/ai/chat.js:112 | ipcMain.on('renderer:ai-chat-stream' |
| 3 | Electron App Stores | AI Provider IPC | decrypted provider API key or Copilot token | legge | packages/bruno-electron/src/store/ai-copilot.js:11 | getSession() |
| 4 | AI Provider IPC | Openai API | streaming LLM completion request | chiama | packages/bruno-electron/src/ipc/ai/chat.js:280 | const result = streamText( |
| 5 | AI Provider IPC | Anthropic API | streaming LLM completion request | chiama | packages/bruno-electron/src/ipc/ai/providers.js:42 | createAnthropic({ apiKey, fetch: fetchWithProxyAndCa }) |
| 6 | AI Provider IPC | GitHub Copilot and OAuth | streaming Copilot chat completion request | chiama | packages/bruno-electron/src/ipc/ai/copilot.js:279 | createCopilotSdk = ({ token, apiEndpoint }) => createOpenAI( |

### Remote OpenAPI synchronization and Git cloning

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Developer, OpenAPI Sync View, Workspace and Request Studio, Git and OpenAPI Sync IPC, Remote OpenAPI Spec Host, Remote Git Host, Local Disk |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Developer checks for OpenAPI spec updates or clones a Git collection repository |

**Effects**

| node | what |
| --- | --- |
| Local Disk | Cloned Git repository or synchronized collection requests are written locally |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | OpenAPI Sync View | check for spec updates action | attiva | packages/bruno-app/src/components/OpenAPISyncTab/index.js:18 | const OpenAPISyncTab = ({ collection }) |
| 2 | OpenAPI Sync View | Git and OpenAPI Sync IPC | OpenAPI sync check request | chiama | packages/bruno-app/src/providers/ReduxStore/slices/openapi-sync.js:172 | ipcRenderer.invoke('renderer:check-openapi-updates' |
| 3 | Git and OpenAPI Sync IPC | Remote OpenAPI Spec Host | HTTPS GET fetch for OpenAPI schema document | chiama | packages/bruno-electron/src/ipc/openapi-sync.js:222 | axiosInstance.get(cacheBustUrl |
| 4 | Developer | Workspace and Request Studio | Git repository URL and destination path | attiva | packages/bruno-app/src/providers/ReduxStore/slices/collections/actions.js:3849 | ipcRenderer.invoke('renderer:clone-git-repository', data) |
| 5 | Workspace and Request Studio | Git and OpenAPI Sync IPC | clone repository IPC invocation | chiama | packages/bruno-electron/src/ipc/git.js:33 | ipcMain.handle('renderer:clone-git-repository' |
| 6 | Git and OpenAPI Sync IPC | Remote Git Host | git clone over HTTPS or SSH | chiama | packages/bruno-electron/src/utils/git.js:13 | simpleGit({ baseDir, config: ['core.longpaths=true'] }) |
| 7 | Git and OpenAPI Sync IPC | Local Disk | cloned repository files and updated collection definitions | scrive | packages/bruno-electron/src/ipc/git.js:38 | await cloneGitRepository(mainWindow, { url, path, processUid, branch, sshKeyName }); |

### Product notifications and anonymous telemetry

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo, tecnico |
| nodes | Desktop Shell, Preferences and Notifications IPC, Bruno App Info API, Notifications Panel, Desktop UI, PostHog Analytics |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Desktop Shell | Electron finishes loading the main window on startup |

**Effects**

| node | what |
| --- | --- |
| Notifications Panel | Product announcements are pushed to the renderer |
| PostHog Analytics | Anonymous desktop startup and edition events are captured when configured |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop Shell | Preferences and Notifications IPC | did-finish-load lifecycle signal | attiva | packages/bruno-electron/src/ipc/notifications.js:21 | mainWindow.webContents.on('did-finish-load', () => pushNotifications(mainWindow)) |
| 2 | Preferences and Notifications IPC | Bruno App Info API | HTTPS GET request for notifications JSON | chiama | packages/bruno-electron/src/ipc/notifications.js:7 | await fetch(url).then((res) => res.json()) |
| 3 | Preferences and Notifications IPC | Notifications Panel | notifications list via main:load-notifications event | trasferisce | packages/bruno-electron/src/ipc/notifications.js:14 | mainWindow.webContents.send('main:load-notifications', notifications) |
| 4 | Desktop Shell | Desktop UI | loaded renderer document | attiva | packages/bruno-electron/src/index.js:382 | mainWindow.loadURL(url) |
| 5 | Desktop UI | PostHog Analytics | anonymous usage telemetry events | chiama | packages/bruno-app/src/providers/App/useTelemetry.js:56 | client.capture( |

### CI verification and desktop release notarization

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions CI, Build and Release Automation, Test Server, Desktop Shell, Apple Notary Service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions CI | Push, pull request, or workflow dispatch triggers CI tests or release packaging |

**Effects**

| node | what |
| --- | --- |
| Apple Notary Service | Packaged macOS desktop builds are submitted for Apple notarization |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions CI | Build and Release Automation | workflow run invoking setup, unit tests, CLI tests, and Playwright E2E | attiva | .github/actions/tests/run-unit-tests/action.yml:13 | npm run test:ci --workspace=packages/bruno-js |
| 2 | Build and Release Automation | Test Server | local Express and gRPC test server startup for E2E and CLI suites | attiva | playwright.config.ts:68 | npm start --workspace=packages/bruno-tests |
| 3 | Build and Release Automation | Desktop Shell | electron-builder packaging of desktop binaries | chiama | scripts/build-electron.sh:28 | npm run dist:mac --workspace=packages/bruno-electron |
| 4 | Desktop Shell | Apple Notary Service | signed macOS .app bundle and Apple ID credentials | chiama | packages/bruno-electron/notarize.js:23 | await notarize( |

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
| npm-package | packages/bruno-app | packages/bruno-app/package.json |
| npm-package | packages/bruno-electron | packages/bruno-electron/package.json |
| npm-package | packages/bruno-cli | packages/bruno-cli/package.json |
| npm-package | packages/bruno-common | packages/bruno-common/package.json |
| npm-package | packages/bruno-converters | packages/bruno-converters/package.json |
| npm-package | packages/bruno-filestore | packages/bruno-filestore/package.json |
| npm-package | packages/bruno-graphql-docs | packages/bruno-graphql-docs/package.json |
| npm-package | packages/bruno-io | packages/bruno-io/package.json |
| npm-package | packages/bruno-js | packages/bruno-js/package.json |
| npm-package | packages/bruno-lang | packages/bruno-lang/package.json |
| npm-package | packages/bruno-mock-server | packages/bruno-mock-server/package.json |
| npm-package | packages/bruno-query | packages/bruno-query/package.json |
| npm-package | packages/bruno-requests | packages/bruno-requests/package.json |
| npm-package | packages/bruno-schema | packages/bruno-schema/package.json |
| npm-package | packages/bruno-schema-types | packages/bruno-schema-types/package.json |
| npm-package | packages/bruno-sqlite | packages/bruno-sqlite/package.json |
| npm-package | packages/bruno-tests | packages/bruno-tests/package.json |
| npm-package | packages/bruno-toml | packages/bruno-toml/package.json |
| npm-package | packages/bruno-docs | packages/bruno-docs/package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| usebruno | support | workspace |  | no | . | npm | package.json | package-lock.json | javascript, typescript, shell | `[{"tool": "node", "version": "v24.22.3", "declared_in": ".nvmrc"}]` | npm-workspaces, lerna-lite, playwright, jest, eslint, husky | `{"command": "node ./scripts/dev.js", "declared_in": "package.json:63", "port": 3000}` | `{"command": "playwright test --project=default --project=system-pac --project=mock-server", "declared_in": "package.json:93", "runner": "playwright", "source": "project"}` | npm workspace root: the scripts, lint and Playwright end-to-end configuration of the Bruno packages. |
| @usebruno/app | module | app | web | yes | packages/bruno-app | npm | packages/bruno-app/package.json | package-lock.json | javascript, css | `[{"tool": "node", "version": "v24.22.3", "declared_in": ".nvmrc"}]` | react, redux-toolkit, rsbuild, rspack, tailwind, styled-components, codemirror, storybook, jest, posthog-node | `{"command": "rsbuild dev", "declared_in": "packages/bruno-app/package.json:7", "port": 3000}` | `{"command": "jest", "declared_in": "packages/bruno-app/package.json:11", "runner": "jest", "source": "project"}` | The React user interface of Bruno, served by Rsbuild in development and loaded by the Electron window. |
| bruno | module | app | webview | yes | packages/bruno-electron | npm | packages/bruno-electron/package.json | package-lock.json | javascript, css, nsis | `[{"tool": "node", "version": "v24.22.3", "declared_in": ".nvmrc"}]` | electron, electron-builder, electron-store, chokidar, simple-git, node-pty, vercel-ai-sdk, axios, jest | `{"command": "electron .", "declared_in": "packages/bruno-electron/package.json:15", "port": null}` | `{"command": "node --experimental-vm-modules ../../node_modules/jest/bin/jest.js", "declared_in": "packages/bruno-electron/package.json:25", "runner": "jest", "source": "project"}` | The Electron desktop app of Bruno, an open-source API client for exploring and testing APIs. |
| @usebruno/cli | module | cli |  | yes | packages/bruno-cli | npm | packages/bruno-cli/package.json | package-lock.json | javascript, dockerfile, html | `[{"tool": "node", "version": "v24.22.3", "declared_in": ".nvmrc"}, {"tool": "node", "version": "24.22.3-alpine", "declared_in": "packages/bruno-cli/docker/images/alpine/Dockerfile:1"}, {"tool": "node", "version": "24.22.3-slim", "declared_in": "packages/bruno-cli/docker/images/debian/Dockerfile:1"}]` | nodejs, yargs, axios, jest, docker |  | `{"command": "node --experimental-vm-modules ../../node_modules/jest/bin/jest.js", "declared_in": "packages/bruno-cli/package.json:40", "runner": "jest", "source": "project"}` | The bru command line, which runs API collections from a terminal or a CI pipeline. |
| @usebruno/common | module | library |  | no | packages/bruno-common | npm | packages/bruno-common/package.json | package-lock.json | typescript, javascript |  | typescript, rollup, jest |  | `{"command": "jest", "declared_in": "packages/bruno-common/package.json:32", "runner": "jest", "source": "project"}` | Common utilities used across the Bruno app, Electron and CLI packages. |
| @usebruno/converters | module | library |  | no | packages/bruno-converters | npm | packages/bruno-converters/package.json | package-lock.json | typescript, javascript |  | typescript, rollup, jest, js-yaml |  | `{"command": "node --experimental-vm-modules ../../node_modules/jest/bin/jest.js --colors --collectCoverage", "declared_in": "packages/bruno-converters/package.json:15", "runner": "jest", "source": "project"}` | Converts collections of other formats (Postman, Insomnia, OpenAPI) to and from Bruno collections. |
| @usebruno/filestore | module | library |  | no | packages/bruno-filestore | npm | packages/bruno-filestore/package.json | package-lock.json | typescript, javascript |  | typescript, rollup, jest |  | `{"command": "jest", "declared_in": "packages/bruno-filestore/package.json:18", "runner": "jest", "source": "project"}` | Generic file storage and parsing of Bruno collections. |
| @usebruno/graphql-docs | module | library |  | no | packages/bruno-graphql-docs | npm | packages/bruno-graphql-docs/package.json | package-lock.json | typescript, css |  | react, graphql, typescript, rollup, jest |  | `{"command": "jest", "declared_in": "packages/bruno-graphql-docs/package.json:14", "runner": "jest", "source": "project"}` | GraphQL docs explorer React component forked from GraphiQL. |
| @usebruno/io | module | library |  | no | packages/bruno-io | npm | packages/bruno-io/package.json | package-lock.json | typescript, javascript |  | typescript, rollup, jest |  | `{"command": "jest", "declared_in": "packages/bruno-io/package.json:18", "runner": "jest", "source": "project"}` | Writes a converted collection to disk. |
| @usebruno/js | module | library |  | no | packages/bruno-js | npm | packages/bruno-js/package.json | package-lock.json | javascript, typescript |  | nodejs, quickjs, rollup, typescript, jest |  | `{"command": "node --experimental-vm-modules ../../node_modules/jest/bin/jest.js --testPathIgnorePatterns test.js", "declared_in": "packages/bruno-js/package.json:13", "runner": "jest", "source": "project"}` | The script, test, vars and assert runtimes of Bruno requests. |
| @usebruno/lang | module | library |  | no | packages/bruno-lang | npm | packages/bruno-lang/package.json | package-lock.json | javascript |  | ohm-js, jest |  | `{"command": "jest", "declared_in": "packages/bruno-lang/package.json:13", "runner": "jest", "source": "project"}` | Language utilities to parse and write .bru files. |
| @usebruno/mock-server | module | library |  | no | packages/bruno-mock-server | npm | packages/bruno-mock-server/package.json | package-lock.json | javascript |  | express, cors, jest |  | `{"command": "node ../../node_modules/jest/bin/jest.js", "declared_in": "packages/bruno-mock-server/package.json:12", "runner": "jest", "source": "project"}` | Mock server runtime and workspace mock server storage, shared by the Bruno app and CLI. |
| @usebruno/query | module | library |  | no | packages/bruno-query | npm | packages/bruno-query/package.json | package-lock.json | typescript |  | typescript, rollup, jest |  | `{"command": "jest", "declared_in": "packages/bruno-query/package.json:17", "runner": "jest", "source": "project"}` | Query of response data with deep navigation, filter and map support. |
| @usebruno/requests | module | library |  | no | packages/bruno-requests | npm | packages/bruno-requests/package.json | package-lock.json | typescript, javascript |  | axios, grpc, ws, typescript, rollup, jest |  | `{"command": "jest", "declared_in": "packages/bruno-requests/package.json:18", "runner": "jest", "source": "project"}` | Request clients of Bruno (HTTP, gRPC, WebSocket) and their helpers. |
| @usebruno/schema | module | library |  | no | packages/bruno-schema | npm | packages/bruno-schema/package.json | package-lock.json | javascript |  | yup, jest |  | `{"command": "jest", "declared_in": "packages/bruno-schema/package.json:11", "runner": "jest", "source": "project"}` | Yup schema definitions that validate collections and requests. |
| @usebruno/schema-types | module | library |  | no | packages/bruno-schema-types | npm | packages/bruno-schema-types/package.json | package-lock.json | typescript |  | typescript |  |  | TypeScript types for the Bruno schema. |
| @usebruno/sqlite | module | library |  | no | packages/bruno-sqlite | npm | packages/bruno-sqlite/package.json | package-lock.json | typescript, sql |  | node-sqlite, typescript, rollup, tsx, jest |  | `{"command": "cross-env NODE_OPTIONS=\"--experimental-sqlite\" jest", "declared_in": "packages/bruno-sqlite/package.json:34", "runner": "jest", "source": "project"}` | SQLite storage for the Electron main process, compiled from TypeScript migrations and SQL statements. |
| @usebruno/tests | support | test |  | no | packages/bruno-tests | npm | packages/bruno-tests/package.json | package-lock.json | javascript, protocol-buffer, yaml | `[{"tool": "node", "version": "v22.23.5", "declared_in": "packages/bruno-tests/.nvmrc"}]` | express, graphql, grpc, ws | `{"command": "node .", "declared_in": "packages/bruno-tests/package.json:15", "port": 8081}` |  | Local test servers (HTTP, GraphQL, WebSocket, gRPC) and fixture collections used to test the Bruno CLI and app. |
| @usebruno/toml | module | library |  | no | packages/bruno-toml | npm | packages/bruno-toml/package.json | package-lock.json | javascript |  | nodejs, jest |  | `{"command": "jest", "declared_in": "packages/bruno-toml/package.json:12", "runner": "jest", "source": "project"}` | Thin wrapper over @iarna/toml to read and write TOML collections. |
| @usebruno/docs | support | config |  | no | packages/bruno-docs | npm | packages/bruno-docs/package.json |  |  |  |  |  |  | Placeholder package for generating hosted HTML documentation of a collection: only a manifest and a readme. |

## 7. Edges between modules

| kind | from | to | declared_in | note | via |
| --- | --- | --- | --- | --- | --- |
| ipc | @usebruno/app | bruno | packages/bruno-electron/src/preload.js:32, packages/bruno-app/src/utils/network/index.js:52, packages/bruno-electron/src/ipc/network/index.js:1398 | Renderer invokes 264 main-process IPC channels exposed via contextBridge in preload.js. | electron-ipc |
| embeds | bruno | @usebruno/app | packages/bruno-electron/src/utils/trusted-url.js:10, scripts/build-electron.js:78 | Electron loads Rsbuild dev server on port 3000 in development and packaged packages/bruno-app/dist copied into packages/bruno-electron/web in production. | embedded-assets |
| dependency | @usebruno/app | @usebruno/common | packages/bruno-app/package.json |  | workspace-dependency |
| dependency | @usebruno/app | @usebruno/graphql-docs | packages/bruno-app/package.json |  | workspace-dependency |
| dependency | @usebruno/app | @usebruno/schema | packages/bruno-app/package.json |  | workspace-dependency |
| dependency | bruno | @usebruno/common | packages/bruno-electron/package.json |  | workspace-dependency |
| dependency | bruno | @usebruno/converters | packages/bruno-electron/package.json |  | workspace-dependency |
| dependency | bruno | @usebruno/filestore | packages/bruno-electron/package.json |  | workspace-dependency |
| dependency | bruno | @usebruno/js | packages/bruno-electron/package.json |  | workspace-dependency |
| dependency | bruno | @usebruno/mock-server | packages/bruno-electron/package.json |  | workspace-dependency |
| dependency | bruno | @usebruno/requests | packages/bruno-electron/package.json |  | workspace-dependency |
| dependency | bruno | @usebruno/schema | packages/bruno-electron/package.json |  | workspace-dependency |
| dependency | bruno | @usebruno/sqlite | packages/bruno-electron/package.json |  | workspace-dependency |
| dependency | @usebruno/cli | @usebruno/common | packages/bruno-cli/package.json |  | workspace-dependency |
| dependency | @usebruno/cli | @usebruno/converters | packages/bruno-cli/package.json |  | workspace-dependency |
| dependency | @usebruno/cli | @usebruno/filestore | packages/bruno-cli/package.json |  | workspace-dependency |
| dependency | @usebruno/cli | @usebruno/io | packages/bruno-cli/package.json |  | workspace-dependency |
| dependency | @usebruno/cli | @usebruno/js | packages/bruno-cli/package.json |  | workspace-dependency |
| dependency | @usebruno/cli | @usebruno/lang | packages/bruno-cli/package.json |  | workspace-dependency |
| dependency | @usebruno/cli | @usebruno/requests | packages/bruno-cli/package.json |  | workspace-dependency |
| dependency | @usebruno/converters | @usebruno/common | packages/bruno-converters/package.json |  | workspace-dependency |
| dependency | @usebruno/converters | @usebruno/schema | packages/bruno-converters/package.json |  | workspace-dependency |
| dependency | @usebruno/converters | @usebruno/schema-types | packages/bruno-converters/package.json |  | workspace-dependency |
| dependency | @usebruno/filestore | @usebruno/common | packages/bruno-filestore/package.json |  | workspace-dependency |
| dependency | @usebruno/filestore | @usebruno/lang | packages/bruno-filestore/package.json |  | workspace-dependency |
| dependency | @usebruno/filestore | @usebruno/schema-types | packages/bruno-filestore/package.json |  | workspace-dependency |
| dependency | @usebruno/io | @usebruno/common | packages/bruno-io/package.json |  | workspace-dependency |
| dependency | @usebruno/io | @usebruno/filestore | packages/bruno-io/package.json |  | workspace-dependency |
| dependency | @usebruno/io | @usebruno/schema-types | packages/bruno-io/package.json |  | workspace-dependency |
| dependency | @usebruno/js | @usebruno/common | packages/bruno-js/package.json |  | workspace-dependency |
| dependency | @usebruno/js | @usebruno/query | packages/bruno-js/package.json |  | workspace-dependency |
| dependency | @usebruno/js | @usebruno/requests | packages/bruno-js/package.json |  | workspace-dependency |
| dependency | @usebruno/mock-server | @usebruno/common | packages/bruno-mock-server/package.json |  | workspace-dependency |
| dependency | @usebruno/mock-server | @usebruno/filestore | packages/bruno-mock-server/package.json |  | workspace-dependency |
| dependency | @usebruno/requests | @usebruno/common | packages/bruno-requests/package.json |  | workspace-dependency |

## 8. External services and projects

| name | type | declared_in | registry | url | used_by |
| --- | --- | --- | --- | --- | --- |
| Openai API | servizio o API | packages/bruno-electron/src/ipc/ai/providers.js:31, packages/bruno-electron/src/ipc/ai/providers.js:32 | openai | https://api.openai.com/v1/models | packages/bruno-electron/src/ipc/ai/providers.js:31, packages/bruno-electron/src/ipc/ai/chat.js:280 |
| Anthropic API | servizio o API | packages/bruno-electron/src/ipc/ai/providers.js:42, packages/bruno-electron/src/ipc/ai/providers.js:43 | anthropic | https://api.anthropic.com/v1/models | packages/bruno-electron/src/ipc/ai/providers.js:42, packages/bruno-electron/src/ipc/ai/chat.js:280 |
| GitHub Copilot and OAuth | servizio o API | packages/bruno-electron/src/ipc/ai/copilot.js:17, packages/bruno-electron/src/ipc/ai/copilot.js:18, packages/bruno-electron/src/utils/github-device-flow.js:4, packages/bruno-electron/src/utils/github-device-flow.js:5 | github | https://api.githubcopilot.com | packages/bruno-electron/src/ipc/ai/copilot.js:279, packages/bruno-electron/src/ipc/ai/copilot.js:364 |
| PostHog Analytics | servizio o API | packages/bruno-app/src/providers/App/useTelemetry.js:10, packages/bruno-app/src/components/Sidebar/GoldenEdition/index.js:3, packages/bruno-electron/src/index.js:100 | posthog | https://*.posthog.com | packages/bruno-app/src/providers/App/useTelemetry.js:56, packages/bruno-app/src/components/Sidebar/GoldenEdition/index.js:68 |
| Bruno App Info API | servizio o API | packages/bruno-electron/src/ipc/notifications.js:6 |  | https://appinfo.usebruno.com | packages/bruno-electron/src/ipc/notifications.js:7 |
| Vault Secrets Server | servizio o API | packages/bruno-requests/src/utils/node-vault.ts:259 | hashicorp_vault | http://127.0.0.1:8200 | packages/bruno-requests/src/utils/node-vault.ts:271 |
| Apple Notary Service | servizio o API | packages/bruno-electron/notarize.js:22 | apple |  | packages/bruno-electron/notarize.js:23 |
| AWS CloudFront | servizio o API | packages/bruno-app/rsbuild.config.mjs:27 | aws.cloudfront | https://d3icksk7srk4uh.cloudfront.net | packages/bruno-app/rsbuild.config.mjs:44 |
| Github Actions CI | servizio o API | .github/workflows/tests-linux.yml:1, .github/workflows/tests-macos.yml:1, .github/workflows/tests-windows.yml:1, .github/workflows/lint-checks.yml:1, .github/workflows/benchmarks.yml:1 | github.actions |  | .github/workflows/tests-linux.yml, .github/workflows/lint-checks.yml |

## 9. Entry points

### main

| module | what | at |
| --- | --- | --- |
| bruno | Electron BrowserWindow and main-process startup | packages/bruno-electron/src/index.js:255 |
| @usebruno/app | React renderer mount | packages/bruno-app/src/index.js:40 |
| @usebruno/cli | bru CLI executable entry | packages/bruno-cli/bin/bru.js:13 |
| @usebruno/tests | Local Express, GraphQL, WebSocket, and gRPC test server | packages/bruno-tests/src/index.js:19 |
| @usebruno/tests | Standalone gRPC testbench server | packages/bruno-tests/src/grpc/index.js:48 |

### page

| module | what | at |
| --- | --- | --- |
| @usebruno/app | Main Bruno desktop workspace and request studio view | packages/bruno-app/src/pages/Bruno/index.js:49 |
| @usebruno/app | Collection runner results view | packages/bruno-app/src/components/RunnerResults/index.jsx:72 |
| @usebruno/app | Mock server dashboard view | packages/bruno-app/src/components/MockServer/MockServerDashboard/index.js:43 |
| @usebruno/app | OpenAPI specification sync view | packages/bruno-app/src/components/OpenAPISyncTab/index.js:18 |
| @usebruno/app | Preferences and AI settings modal | packages/bruno-app/src/components/Preferences/index.js:32 |

### route

| module | method | path | literal | at | handler |
| --- | --- | --- | --- | --- | --- |
| @usebruno/mock-server | ALL | /* | * | packages/bruno-mock-server/src/mock-server.js:615 | packages/bruno-mock-server/src/mock-server.js:615 |
| @usebruno/tests | GET | /ping |  | packages/bruno-tests/src/index.js:70 | packages/bruno-tests/src/index.js:70 |
| @usebruno/tests | GET | /headers |  | packages/bruno-tests/src/index.js:74 | packages/bruno-tests/src/index.js:74 |
| @usebruno/tests | GET | /query |  | packages/bruno-tests/src/index.js:78 | packages/bruno-tests/src/index.js:78 |
| @usebruno/tests | GET | /redirect-to-ping |  | packages/bruno-tests/src/index.js:82 | packages/bruno-tests/src/index.js:82 |
| @usebruno/tests | ALL | /api/echo/everything |  | packages/bruno-tests/src/index.js:87 | packages/bruno-tests/src/index.js:87 |
| @usebruno/tests | POST | /api/auth/basic/protected | /protected | packages/bruno-tests/src/auth/basic.js:15 | packages/bruno-tests/src/auth/basic.js:15 |
| @usebruno/tests | GET | /api/auth/bearer/protected | /protected | packages/bruno-tests/src/auth/bearer.js:14 | packages/bruno-tests/src/auth/bearer.js:14 |
| @usebruno/tests | POST | /api/auth/cookie/login | /login | packages/bruno-tests/src/auth/cookie.js:20 | packages/bruno-tests/src/auth/cookie.js:20 |
| @usebruno/tests | GET | /api/auth/oauth2/authorization_code/authorize | /authorize | packages/bruno-tests/src/auth/oauth2/authorizationCode.js:27 | packages/bruno-tests/src/auth/oauth2/authorizationCode.js:27 |
| @usebruno/tests | POST | /api/auth/oauth2/authorization_code/token | /token | packages/bruno-tests/src/auth/oauth2/authorizationCode.js:104 | packages/bruno-tests/src/auth/oauth2/authorizationCode.js:104 |
| @usebruno/tests | POST | /api/auth/oauth2/client_credentials/token | /token | packages/bruno-tests/src/auth/oauth2/clientCredentials.js:18 | packages/bruno-tests/src/auth/oauth2/clientCredentials.js:18 |
| @usebruno/tests | POST | /api/auth/oauth2/password_credentials/token | /token | packages/bruno-tests/src/auth/oauth2/passwordCredentials.js:12 | packages/bruno-tests/src/auth/oauth2/passwordCredentials.js:12 |
| @usebruno/tests | POST | /api/auth/oauth1/request_token | /request_token | packages/bruno-tests/src/auth/oauth1/index.js:357 | packages/bruno-tests/src/auth/oauth1/index.js:357 |
| @usebruno/tests | GET | /api/sse/stream | /stream | packages/bruno-tests/src/sse/index.js:9 | packages/bruno-tests/src/sse/index.js:9 |

### ipc

| module | channel | at |
| --- | --- | --- |
| bruno | send-http-request | packages/bruno-electron/src/ipc/network/index.js:1398 |
| bruno | renderer:run-collection-folder | packages/bruno-electron/src/ipc/network/index.js:1469 |
| bruno | renderer:save-request | packages/bruno-electron/src/ipc/collection.js:587 |
| bruno | renderer:mount-collection-v2 | packages/bruno-electron/src/ipc/mount.js:9 |
| bruno | renderer:ai-chat-stream | packages/bruno-electron/src/ipc/ai/chat.js:112 |
| bruno | renderer:ai-copilot-sign-in | packages/bruno-electron/src/ipc/ai/copilot.js:408 |
| bruno | renderer:mock-server-start | packages/bruno-electron/src/ipc/mock-server/index.js:88 |
| bruno | renderer:check-openapi-updates | packages/bruno-electron/src/ipc/openapi-sync.js:1159 |
| bruno | renderer:clone-git-repository | packages/bruno-electron/src/ipc/git.js:33 |
| bruno | renderer:save-preferences | packages/bruno-electron/src/ipc/preferences.js:56 |
| bruno | datastore:runner_responses:get_runner_response | packages/bruno-electron/src/ipc/sqlite.js:28 |
| bruno | terminal:create | packages/bruno-electron/src/ipc/terminal.js:15 |

### cli

| module | command | at |
| --- | --- | --- |
| @usebruno/cli | bru run [paths...] | packages/bruno-cli/src/commands/run.js:23 |
| @usebruno/cli | bru import <type> | packages/bruno-cli/src/commands/import.js:14 |
| @usebruno/cli | bru docs <command> | packages/bruno-cli/src/commands/docs.js:3 |

### event

| module | event | at |
| --- | --- | --- |
| bruno | chokidar-collection-watch | packages/bruno-electron/src/app/collection-watcher.js:833 |
| bruno | bruno-protocol-deeplink | packages/bruno-electron/src/index.js:175 |

### test

| module | runner | at |
| --- | --- | --- |
| usebruno | playwright | e2e/tests/ai-assist/ai-assist-placement.spec.ts:19 |
| @usebruno/app | jest | packages/bruno-app/plugins/remote-images/utils.spec.js:10 |
| bruno | jest | packages/bruno-electron/src/app/collection-watcher.spec.js:77 |
| @usebruno/cli | jest | packages/bruno-cli/tests/commands/docs/generate.spec.js:20 |
| @usebruno/common | jest | packages/bruno-common/src/api-docs/index.spec.ts:19 |
| @usebruno/converters | jest | packages/bruno-converters/tests/bruno/bruno-to-postman-translations/cookies.test.js:3 |
| @usebruno/filestore | jest | packages/bruno-filestore/src/formats/bru/tests/example-status-swap.spec.js:3 |
| @usebruno/graphql-docs | jest | packages/bruno-graphql-docs/src/components/DocExplorer/MarkdownContent.test.tsx:3 |
| @usebruno/io | jest | packages/bruno-io/src/writeCollection/index.spec.ts:26 |
| @usebruno/js | jest | packages/bruno-js/src/sandbox/node-vm/index.spec.js:38 |
| @usebruno/lang | jest | packages/bruno-lang/v1/tests/body-tag.spec.js:3 |
| @usebruno/mock-server | jest | packages/bruno-mock-server/tests/mock-example-generator.test.js:3 |
| @usebruno/query | jest | packages/bruno-query/tests/index.spec.ts:29 |
| @usebruno/requests | jest | packages/bruno-requests/src/auth/digestauth-helper.spec.js:28 |
| @usebruno/schema | jest | packages/bruno-schema/src/collections/annotationsSchema.spec.js:3 |
| @usebruno/sqlite | jest | packages/bruno-sqlite/tests/node/create-database.spec.ts:27 |
| @usebruno/toml | jest | packages/bruno-toml/tests/index.spec.js:22 |

## 10. Routes and their callers

| method | path | handler | callers | note |
| --- | --- | --- | --- | --- |
| ALL | /* | packages/bruno-mock-server/src/mock-server.js:615 |  | Catch-all Express route of the local mock server matching configured collection examples and OpenAPI routes. |
| GET | /ping | packages/bruno-tests/src/index.js:70 | playwright.config.ts:69, playwright.benchmark.config.ts:35 |  |
| ALL | /api/echo/everything | packages/bruno-tests/src/index.js:87 |  |  |
| POST | /api/auth/basic/protected | packages/bruno-tests/src/auth/basic.js:15 |  |  |
| GET | /api/auth/oauth2/authorization_code/authorize | packages/bruno-tests/src/auth/oauth2/authorizationCode.js:27 |  |  |
| POST | /api/auth/oauth2/authorization_code/token | packages/bruno-tests/src/auth/oauth2/authorizationCode.js:104 |  |  |
| POST | /api/auth/oauth1/request_token | packages/bruno-tests/src/auth/oauth1/index.js:357 |  |  |

## 11. Calls to external services

| method | to | at | url | caller |
| --- | --- | --- | --- | --- |
| GET | Openai API | packages/bruno-electron/src/ipc/ai/providers.js:32 | https://api.openai.com/v1/models | packages/bruno-electron/src/ipc/ai/providers.js:32 |
| GET | Anthropic API | packages/bruno-electron/src/ipc/ai/providers.js:43 | https://api.anthropic.com/v1/models | packages/bruno-electron/src/ipc/ai/providers.js:43 |
| POST | GitHub Copilot and OAuth | packages/bruno-electron/src/utils/github-device-flow.js:33 | https://github.com/login/device/code | packages/bruno-electron/src/utils/github-device-flow.js:33 |
| POST | GitHub Copilot and OAuth | packages/bruno-electron/src/utils/github-device-flow.js:77 | https://github.com/login/oauth/access_token | packages/bruno-electron/src/utils/github-device-flow.js:77 |
| POST | GitHub Copilot and OAuth | packages/bruno-electron/src/ipc/ai/copilot.js:279 | https://api.githubcopilot.com | packages/bruno-electron/src/ipc/ai/copilot.js:279 |
| POST | PostHog Analytics | packages/bruno-app/src/providers/App/useTelemetry.js:56 | https://us.i.posthog.com | packages/bruno-app/src/providers/App/useTelemetry.js:56 |
| GET | Bruno App Info API | packages/bruno-electron/src/ipc/notifications.js:7 | https://appinfo.usebruno.com | packages/bruno-electron/src/ipc/notifications.js:7 |
| GET | Remote OpenAPI Spec Host | packages/bruno-electron/src/ipc/openapi-sync.js:222 | user-configured OpenAPI URL | packages/bruno-electron/src/ipc/openapi-sync.js:222 |
| ANY | Target API Server | packages/bruno-electron/src/ipc/network/index.js:1087 | user-configured request URL | packages/bruno-electron/src/ipc/network/index.js:1087 |
| ANY | Target API Server | packages/bruno-cli/src/runner/run-single-request.js:751 | user-configured request URL | packages/bruno-cli/src/runner/run-single-request.js:751 |
| GET | Vault Secrets Server | packages/bruno-requests/src/utils/node-vault.ts:271 | VAULT_ADDR/v1/* | packages/bruno-requests/src/utils/node-vault.ts:271 |
| POST | Apple Notary Service | packages/bruno-electron/notarize.js:23 | Apple Notary API via @electron/notarize | packages/bruno-electron/notarize.js:23 |

## 12. Stores

| store | kind | declared_in | writes | reads |
| --- | --- | --- | --- | --- |
| sqlite/file_index_entries | sqlite | packages/bruno-sqlite/migrations/0000002_file_index_entries.ts:1 | packages/bruno-electron/src/services/mount/file-index.js:80, packages/bruno-electron/src/services/mount/file-index.js:103, packages/bruno-electron/src/services/mount/file-index.js:132, packages/bruno-electron/src/services/mount/file-index.js:137, packages/bruno-electron/src/ipc/sqlite.js:25 | packages/bruno-electron/src/services/mount/file-index.js:84, packages/bruno-electron/src/services/mount/file-index.js:96, packages/bruno-electron/src/services/mount/file-index.js:115, packages/bruno-electron/src/services/mount/file-index.js:182, packages/bruno-electron/src/ipc/sqlite.js:21 |
| sqlite/runner_responses | sqlite | packages/bruno-sqlite/migrations/0000001_runner_responses.ts:1 | packages/bruno-electron/src/services/runner-exchange/index.js:42, packages/bruno-electron/src/services/runner-exchange/index.js:117, packages/bruno-electron/src/services/runner-exchange/index.js:124 | packages/bruno-electron/src/services/runner-exchange/index.js:72, packages/bruno-electron/src/services/runner-exchange/index.js:98, packages/bruno-electron/src/ipc/sqlite.js:30 |
| sqlite/files | sqlite | packages/bruno-sqlite/migrations/0000003_files.ts:1 | packages/bruno-electron/src/services/runner-exchange/index.js:31, packages/bruno-electron/src/services/runner-exchange/index.js:37, packages/bruno-electron/src/services/runner-exchange/index.js:39, packages/bruno-electron/src/services/runner-exchange/index.js:111 | packages/bruno-electron/src/services/runner-exchange/index.js:60, packages/bruno-electron/src/services/runner-exchange/index.js:68, packages/bruno-electron/src/services/runner-exchange/index.js:101 |
| sqlite/recent_collections | sqlite | packages/bruno-sqlite/migrations/0000008_recent_collections.ts:1 | packages/bruno-electron/src/services/recent-collections/index.js:50, packages/bruno-electron/src/services/recent-collections/index.js:60, packages/bruno-electron/src/services/recent-collections/index.js:68, packages/bruno-electron/src/services/recent-collections/index.js:81, packages/bruno-electron/src/services/recent-collections/index.js:90 | packages/bruno-electron/src/services/recent-collections/index.js:40, packages/bruno-electron/src/ipc/sqlite.js:39 |
| electron-store/preferences | electron-store | packages/bruno-electron/src/store/preferences.js:282 | packages/bruno-electron/src/store/preferences.js:418, packages/bruno-electron/src/store/window-state.js:28, packages/bruno-electron/src/store/last-opened-collections.js:26, packages/bruno-electron/src/store/last-opened-workspaces.js:23 | packages/bruno-electron/src/store/preferences.js:289, packages/bruno-electron/src/store/window-state.js:18, packages/bruno-electron/src/store/last-opened-collections.js:16, packages/bruno-electron/src/store/last-opened-workspaces.js:12 |
| electron-store/cookies | electron-store | packages/bruno-electron/src/store/cookies.js:16 | packages/bruno-electron/src/store/cookies.js:43, packages/bruno-electron/src/store/cookies.js:109 | packages/bruno-electron/src/store/cookies.js:33, packages/bruno-electron/src/store/cookies.js:56 |
| electron-store/secrets | electron-store | packages/bruno-electron/src/store/env-secrets.js:27 | packages/bruno-electron/src/store/env-secrets.js:60, packages/bruno-electron/src/store/env-secrets.js:76, packages/bruno-electron/src/store/env-secrets.js:82, packages/bruno-electron/src/store/env-secrets.js:115, packages/bruno-electron/src/store/env-secrets.js:127 | packages/bruno-electron/src/store/env-secrets.js:45, packages/bruno-electron/src/store/env-secrets.js:87, packages/bruno-electron/src/store/env-secrets.js:103, packages/bruno-electron/src/store/env-secrets.js:120 |
| electron-store/oauth2 | electron-store | packages/bruno-electron/src/store/oauth2.js:25 | packages/bruno-electron/src/store/oauth2.js:49, packages/bruno-electron/src/store/oauth2.js:64, packages/bruno-electron/src/store/oauth2.js:111 | packages/bruno-electron/src/store/oauth2.js:33 |
| electron-store/ai-keys | electron-store | packages/bruno-electron/src/store/ai-keys.js:6 | packages/bruno-electron/src/store/ai-keys.js:18, packages/bruno-electron/src/store/ai-keys.js:37 | packages/bruno-electron/src/store/ai-keys.js:22, packages/bruno-electron/src/store/ai-keys.js:41 |
| electron-store/ai-copilot | electron-store | packages/bruno-electron/src/store/ai-copilot.js:5 | packages/bruno-electron/src/store/ai-copilot.js:17, packages/bruno-electron/src/store/ai-copilot.js:21, packages/bruno-electron/src/store/ai-copilot.js:29 | packages/bruno-electron/src/store/ai-copilot.js:12, packages/bruno-electron/src/store/ai-copilot.js:25 |
| electron-store/collection-security | electron-store | packages/bruno-electron/src/store/collection-security.js:6 | packages/bruno-electron/src/store/collection-security.js:24, packages/bruno-electron/src/store/collection-security.js:29 | packages/bruno-electron/src/store/collection-security.js:13, packages/bruno-electron/src/store/collection-security.js:33 |
| electron-store/global-environments | electron-store | packages/bruno-electron/src/store/global-environments.js:10 | packages/bruno-electron/src/store/global-environments.js:95, packages/bruno-electron/src/store/global-environments.js:113, packages/bruno-electron/src/store/global-environments.js:121, packages/bruno-electron/src/store/global-environments.js:128 | packages/bruno-electron/src/store/global-environments.js:67, packages/bruno-electron/src/store/global-environments.js:91, packages/bruno-electron/src/store/global-environments.js:101 |
| filesystem/collections | filesystem | packages/bruno-electron/src/ipc/collection.js:599 | packages/bruno-electron/src/ipc/collection.js:246, packages/bruno-electron/src/ipc/collection.js:599, packages/bruno-electron/src/ipc/collection.js:1560 | packages/bruno-electron/src/app/collection-watcher.js:833, packages/bruno-cli/src/commands/run.js:379, packages/bruno-mock-server/src/mock-server.js:58 |

## 13. Configuration

| what |
| --- |
| workspace |
| lerna |
| rsbuild |
| electron_builder |
| playwright |
| playwright_benchmark |
| eslint |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | whole_system | targets | in_daodan | also_in | surface | port | port_in | before | needs | shell | runner | scope | configured_in | from_docs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares |  |  | . | npm, ci, --legacy-peer-deps | ci | dichiarato | .github/actions/common/setup-node-deps/action.yml:24 | npm ci --legacy-peer-deps | Install locked npm workspace dependencies in CI. | yes | @usebruno/graphql-docs, @usebruno/query, @usebruno/common, @usebruno/js, @usebruno/converters, @usebruno/requests, @usebruno/schema-types, @usebruno/filestore, @usebruno/io, @usebruno/sqlite, @usebruno/app | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares |  |  | . | node, ./scripts/setup.js | project | dichiarato | package.json:61 | "setup": "node ./scripts/setup.js" | Clean workspace, install dependencies including platform node-pty packages, and build required internal libraries. | yes |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @usebruno/js |  | packages/bruno-js | node, ./src/sandbox/bundle-libraries.js | project | dichiarato | packages/bruno-js/package.json:14 | "sandbox:bundle-libraries": "node ./src/sandbox/bundle-libraries.js" | Bundle browser sandbox libraries required before Electron dev startup. |  | @usebruno/js, bruno | not measured | .github/actions/common/setup-node-deps/action.yml:33 |  |  |  |  |  |  |  |  |  |  |
| prepares | @usebruno/js |  | . | npm, run, generate:script-api, --workspace=packages/bruno-js, --, --manifest-only, --manifest-out, packages/bruno-app/src/utils/codemirror/generated/script-api-manifest.json | project | dichiarato | package.json:81 | "generate:script-api-manifest": | Generate the CodeMirror script API autocomplete manifest for @usebruno/app. |  | @usebruno/js, @usebruno/app | not measured | .github/actions/common/setup-node-deps/action.yml:40 |  |  |  |  |  |  |  |  |  |  |
| prepares | @usebruno/sqlite |  | packages/bruno-sqlite | tsx, scripts/generate-artifacts.ts | project | dichiarato | packages/bruno-sqlite/package.json:28 | "generate": "tsx scripts/generate-artifacts.ts" | Generate TypeScript migration and SQL statement artifacts before building or testing @usebruno/sqlite. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts |  | Desktop Shell | . | node, ./scripts/dev.js | project | dichiarato | package.json:63 | "dev": "node ./scripts/dev.js" | Start the Rsbuild renderer dev server and launch the Electron desktop app once the dev port is detected. | yes | @usebruno/app, bruno | not measured |  | webview | 3000 | packages/bruno-electron/src/utils/trusted-url.js:6 | `[{"root": ".", "argv": ["node", "./scripts/setup.js"], "declared_in": "package.json:61"}]` |  |  |  |  |  |  |
| starts |  | Desktop Shell | . | node, ./scripts/dev-hot-reload.js | project | dichiarato | package.json:65 | "dev:watch": "node ./scripts/dev-hot-reload.js" | Start the desktop development environment with hot reloading across workspace packages. | yes | @usebruno/app, bruno | not measured |  | webview | 3000 | packages/bruno-electron/src/utils/trusted-url.js:6 |  |  |  |  |  |  |  |
| starts | @usebruno/app | Desktop UI | packages/bruno-app | rsbuild, dev | project | dichiarato | packages/bruno-app/package.json:7 | "dev": "rsbuild dev" | Start the Rsbuild development server for the React desktop renderer. |  |  | not measured | package.json:66 | web | 3000 | packages/bruno-electron/src/utils/trusted-url.js:6 |  |  |  |  |  |  |  |
| starts | bruno | Desktop Shell | packages/bruno-electron | electron, . | project | dichiarato | packages/bruno-electron/package.json:15 | "dev": "electron ." | Launch the Electron main process pointing at the local Rsbuild dev server. |  |  | not measured | package.json:68 | webview |  |  | `[{"root": "packages/bruno-js", "argv": ["node", "./src/sandbox/bundle-libraries.js"], "declared_in": "packages/bruno-js/package.json:14"}, {"root": "packages/bruno-app", "argv": ["rsbuild", "dev"], "declared_in": "packages/bruno-app/package.json:7"}]` | `{"env": [{"name": "BRUNO_DEV_PORT", "at": "packages/bruno-electron/src/utils/trusted-url.js:6"}]}` |  |  |  |  |  |
| debug | bruno | Desktop Shell | packages/bruno-electron | electron, ., --inspect=9229 | project | dichiarato | packages/bruno-electron/package.json:16 | "debug": "electron . --inspect=9229" | Launch Electron with the Node.js V8 inspector listening on port 9229. |  |  | not measured | package.json:69 | webview | 9229 | packages/bruno-electron/package.json:16 |  |  |  |  |  |  |  |
| starts | @usebruno/tests |  | packages/bruno-tests | node, . | project | dichiarato | packages/bruno-tests/package.json:15 | "start": "node ." | Start the local Express, GraphQL, WebSocket, and gRPC test server on port 8081. |  |  | not measured | playwright.config.ts:68 |  | 8081 | packages/bruno-tests/src/index.js:20 |  |  |  |  |  |  |  |
| starts | @usebruno/tests |  | packages/bruno-tests | node, ./src/grpc/index.js | project | dichiarato | packages/bruno-tests/package.json:16 | "start:grpc": "node ./src/grpc/index.js" | Start the standalone gRPC HelloService testbench server on port 50051. |  |  | not measured |  |  | 50051 | packages/bruno-tests/src/grpc/index.js:113 |  |  |  |  |  |  |  |
| builds | @usebruno/app |  | packages/bruno-app | rsbuild, build, -m, production | project | dichiarato | packages/bruno-app/package.json:8 | "build": "rsbuild build -m production" | Build the production React renderer bundle with Rsbuild. |  |  | not measured | package.json:67 |  |  |  |  |  |  |  |  |  |  |
| builds | usebruno |  | . | node, ./scripts/build-electron.js | project | dichiarato | package.json:82 | "build:electron": "node ./scripts/build-electron.js" | Copy the built renderer assets into packages/bruno-electron/web and package Electron distribution artifacts. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | bruno |  | packages/bruno-electron | electron-builder, --dir | project | dichiarato | packages/bruno-electron/package.json:23 | "pack": "electron-builder --dir" | Package an unpacked Electron desktop directory with electron-builder. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | @usebruno/common |  | packages/bruno-common | rollup, -c, rollup.config.js | project | dichiarato | packages/bruno-common/package.json:35 | "build": "rollup -c rollup.config.js" | Bundle @usebruno/common CJS, ESM, and type declarations with Rollup. |  |  | not measured | package.json:71 |  |  |  |  |  |  |  |  |  |  |
| builds | @usebruno/converters |  | packages/bruno-converters | rollup, -c | project | dichiarato | packages/bruno-converters/package.json:17 | "build": "rollup -c" | Bundle @usebruno/converters with Rollup. |  |  | not measured | package.json:76 |  |  |  |  |  |  |  |  |  |  |
| builds | @usebruno/filestore |  | packages/bruno-filestore | rollup, -c, &&, tsc, --emitDeclarationOnly, -p, tsconfig.build.json | project | dichiarato | packages/bruno-filestore/package.json:16 | "build": "rollup -c && tsc --emitDeclarationOnly -p tsconfig.build.json" | Bundle @usebruno/filestore with Rollup and emit TypeScript declarations. |  |  | not measured | package.json:73 |  |  |  |  |  | yes |  |  |  |  |
| builds | @usebruno/graphql-docs |  | packages/bruno-graphql-docs | rollup, -c | project | dichiarato | packages/bruno-graphql-docs/package.json:12 | "build": "rollup -c" | Bundle @usebruno/graphql-docs React components with Rollup. |  |  | not measured | package.json:78 |  |  |  |  |  |  |  |  |  |  |
| builds | @usebruno/io |  | packages/bruno-io | rollup, -c, &&, tsc, --emitDeclarationOnly, -p, tsconfig.build.json | project | dichiarato | packages/bruno-io/package.json:16 | "build": "rollup -c && tsc --emitDeclarationOnly -p tsconfig.build.json" | Bundle @usebruno/io with Rollup and emit TypeScript declarations. |  |  | not measured | package.json:74 |  |  |  |  |  | yes |  |  |  |  |
| builds | @usebruno/query |  | packages/bruno-query | rollup, -c | project | dichiarato | packages/bruno-query/package.json:19 | "build": "rollup -c" | Bundle @usebruno/query with Rollup. |  |  | not measured | package.json:77 |  |  |  |  |  |  |  |  |  |  |
| builds | @usebruno/requests |  | packages/bruno-requests | rollup, -c | project | dichiarato | packages/bruno-requests/package.json:16 | "build": "rollup -c" | Bundle @usebruno/requests with Rollup. |  |  | not measured | package.json:72 |  |  |  |  |  |  |  |  |  |  |
| builds | @usebruno/schema-types |  | packages/bruno-schema-types | tsc, -p, tsconfig.json | project | dichiarato | packages/bruno-schema-types/package.json:14 | "build": "tsc -p tsconfig.json" | Compile @usebruno/schema-types TypeScript declarations and JS output. |  |  | not measured | package.json:79 |  |  |  |  |  |  |  |  |  |  |
| builds | @usebruno/sqlite |  | packages/bruno-sqlite | rollup, -c | project | dichiarato | packages/bruno-sqlite/package.json:31 | "build": "rollup -c" | Bundle @usebruno/sqlite with Rollup after generating SQLite migration artifacts. |  |  | not measured | package.json:75 |  |  |  | `[{"root": "packages/bruno-sqlite", "argv": ["tsx", "scripts/generate-artifacts.ts"], "declared_in": "packages/bruno-sqlite/package.json:28"}]` |  |  |  |  |  |  |
| tests |  | Desktop Shell | . | playwright, test, --project=default, --project=system-pac, --project=mock-server | project | dichiarato | package.json:93 | "test:e2e": "playwright test --project=default --project=system-pac --project=mock-server" | Run Playwright desktop end-to-end UI tests against Electron, the Rsbuild dev server, and the local test server. | yes |  | not measured |  | webview | 3000 | packages/bruno-electron/src/utils/trusted-url.js:6 |  |  |  | playwright | ui | playwright.config.ts:12 |  |
| tests |  | Desktop Shell | . | npm, run, test:e2e | ci | dichiarato | .github/actions/tests/run-e2e-tests/action.yml:35 | run: npm run test:e2e | Run Playwright desktop E2E tests in GitHub Actions CI. | yes |  | not measured |  | webview | 3000 | packages/bruno-electron/src/utils/trusted-url.js:6 | `[{"root": ".", "argv": ["npm", "ci", "--prefix", "packages/bruno-tests/collection"], "declared_in": ".github/actions/tests/run-e2e-tests/action.yml:20"}]` |  |  | playwright | ui | playwright.config.ts:12 |  |
| tests | @usebruno/app |  | packages/bruno-app | jest | project | dichiarato | packages/bruno-app/package.json:11 | "test": "jest" | Run Jest unit tests for @usebruno/app. |  |  | not measured |  |  |  |  |  |  |  | jest | unit | packages/bruno-app/jest.config.js:1 |  |
| tests | @usebruno/app |  | . | npm, run, test, --workspace=packages/bruno-app | ci | dichiarato | .github/actions/tests/run-unit-tests/action.yml:33 | npm run test --workspace=packages/bruno-app | Run @usebruno/app Jest unit tests in CI. |  |  | not measured |  |  |  |  |  |  |  | jest | unit |  |  |
| tests | bruno |  | packages/bruno-electron | node, --experimental-vm-modules, ../../node_modules/jest/bin/jest.js | project | dichiarato | packages/bruno-electron/package.json:25 | "test:ci": "node --experimental-vm-modules ../../node_modules/jest/bin/jest.js" | Run Jest unit tests for packages/bruno-electron. |  |  | not measured |  |  |  |  |  |  |  | jest | unit |  |  |
| tests | bruno |  | . | npm, run, test:ci, --workspace=packages/bruno-electron | ci | dichiarato | .github/actions/tests/run-unit-tests/action.yml:45 | npm run test:ci --workspace=packages/bruno-electron | Run packages/bruno-electron Jest unit tests in CI. |  |  | not measured |  |  |  |  |  |  |  | jest | unit |  |  |
| tests | @usebruno/cli |  | packages/bruno-cli | node, --experimental-vm-modules, ../../node_modules/jest/bin/jest.js | project | dichiarato | packages/bruno-cli/package.json:40 | "test:ci": "node --experimental-vm-modules ../../node_modules/jest/bin/jest.js" | Run Jest unit tests for @usebruno/cli. |  |  | not measured |  |  |  |  |  |  |  | jest | unit |  |  |
| tests | @usebruno/cli |  | . | npm, run, test:ci, --workspace=packages/bruno-cli | ci | dichiarato | .github/actions/tests/run-unit-tests/action.yml:17 | npm run test:ci --workspace=packages/bruno-cli | Run @usebruno/cli Jest unit tests in CI. |  |  | not measured |  |  |  |  |  |  |  | jest | unit |  |  |
| tests | @usebruno/common |  | packages/bruno-common | jest | project | dichiarato | packages/bruno-common/package.json:32 | "test": "jest" | Run Jest unit tests for @usebruno/common. |  |  | not measured |  |  |  |  |  |  |  | jest | unit | packages/bruno-common/jest.config.js:1 |  |
| tests | @usebruno/common |  | . | npm, run, test, --workspace=packages/bruno-common | ci | dichiarato | .github/actions/tests/run-unit-tests/action.yml:37 | npm run test --workspace=packages/bruno-common | Run @usebruno/common Jest unit tests in CI. |  |  | not measured |  |  |  |  |  |  |  | jest | unit |  |  |
| tests | @usebruno/converters |  | packages/bruno-converters | node, --experimental-vm-modules, ../../node_modules/jest/bin/jest.js, --colors, --collectCoverage | project | dichiarato | packages/bruno-converters/package.json:15 | "test:ci": "node --experimental-vm-modules ../../node_modules/jest/bin/jest.js --colors --collectCoverage" | Run Jest unit tests with coverage for @usebruno/converters. |  |  | not measured |  |  |  |  |  |  |  | jest | unit | packages/bruno-converters/jest.config.js:1 |  |
| tests | @usebruno/converters |  | . | npm, run, test:ci, --workspace=packages/bruno-converters | ci | dichiarato | .github/actions/tests/run-unit-tests/action.yml:41 | npm run test:ci --workspace=packages/bruno-converters | Run @usebruno/converters Jest unit tests in CI. |  |  | not measured |  |  |  |  |  |  |  | jest | unit |  |  |
| tests | @usebruno/filestore |  | packages/bruno-filestore | jest | project | dichiarato | packages/bruno-filestore/package.json:18 | "test": "jest" | Run Jest unit tests for @usebruno/filestore. |  |  | not measured |  |  |  |  |  |  |  | jest | unit | packages/bruno-filestore/jest.config.js:1 |  |
| tests | @usebruno/filestore |  | . | npm, run, test, --workspace=packages/bruno-filestore | ci | dichiarato | .github/actions/tests/run-unit-tests/action.yml:57 | npm run test --workspace=packages/bruno-filestore | Run @usebruno/filestore Jest unit tests in CI. |  |  | not measured |  |  |  |  |  |  |  | jest | unit |  |  |
| tests | @usebruno/graphql-docs |  | packages/bruno-graphql-docs | jest | project | dichiarato | packages/bruno-graphql-docs/package.json:14 | "test": "jest" | Run Jest unit tests for @usebruno/graphql-docs. |  |  | not measured |  |  |  |  |  |  |  | jest | unit | packages/bruno-graphql-docs/jest.config.js:1 |  |
| tests | @usebruno/io |  | packages/bruno-io | jest | project | dichiarato | packages/bruno-io/package.json:18 | "test": "jest" | Run Jest unit tests for @usebruno/io. |  |  | not measured |  |  |  |  |  |  |  | jest | unit | packages/bruno-io/jest.config.js:1 |  |
| tests | @usebruno/io |  | . | npm, run, test, --workspace=packages/bruno-io | ci | dichiarato | .github/actions/tests/run-unit-tests/action.yml:61 | npm run test --workspace=packages/bruno-io | Run @usebruno/io Jest unit tests in CI. |  |  | not measured |  |  |  |  |  |  |  | jest | unit |  |  |
| tests | @usebruno/js |  | packages/bruno-js | node, --experimental-vm-modules, ../../node_modules/jest/bin/jest.js, --testPathIgnorePatterns, test.js | project | dichiarato | packages/bruno-js/package.json:13 | "test:ci": "node --experimental-vm-modules ../../node_modules/jest/bin/jest.js --testPathIgnorePatterns test.js" | Run Jest unit tests for @usebruno/js. |  |  | not measured |  |  |  |  |  |  |  | jest | unit |  |  |
| tests | @usebruno/js |  | . | npm, run, test:ci, --workspace=packages/bruno-js | ci | dichiarato | .github/actions/tests/run-unit-tests/action.yml:13 | npm run test:ci --workspace=packages/bruno-js | Run @usebruno/js Jest unit tests in CI. |  |  | not measured |  |  |  |  |  |  |  | jest | unit |  |  |
| tests | @usebruno/lang |  | packages/bruno-lang | jest | project | dichiarato | packages/bruno-lang/package.json:13 | "test": "jest" | Run Jest unit tests for @usebruno/lang. |  |  | not measured |  |  |  |  |  |  |  | jest | unit |  |  |
| tests | @usebruno/lang |  | . | npm, run, test, --workspace=packages/bruno-lang | ci | dichiarato | .github/actions/tests/run-unit-tests/action.yml:25 | npm run test --workspace=packages/bruno-lang | Run @usebruno/lang Jest unit tests in CI. |  |  | not measured |  |  |  |  |  |  |  | jest | unit |  |  |
| tests | @usebruno/mock-server |  | packages/bruno-mock-server | jest | project | dichiarato | packages/bruno-mock-server/package.json:11 | "test": "jest" | Run Jest unit tests for @usebruno/mock-server. |  |  | not measured |  |  |  |  |  |  |  | jest | unit |  |  |
| tests | @usebruno/mock-server |  | . | npm, run, test:ci, --workspace=packages/bruno-mock-server | ci | dichiarato | .github/actions/tests/run-unit-tests/action.yml:49 | npm run test:ci --workspace=packages/bruno-mock-server | Run @usebruno/mock-server Jest unit tests in CI. |  |  | not measured |  |  |  |  |  |  |  | jest | unit |  |  |
| tests | @usebruno/query |  | packages/bruno-query | jest | project | dichiarato | packages/bruno-query/package.json:17 | "test": "jest" | Run Jest unit tests for @usebruno/query. |  |  | not measured |  |  |  |  |  |  |  | jest | unit | packages/bruno-query/jest.config.js:1 |  |
| tests | @usebruno/query |  | . | npm, run, test, --workspace=packages/bruno-query | ci | dichiarato | .github/actions/tests/run-unit-tests/action.yml:21 | npm run test --workspace=packages/bruno-query | Run @usebruno/query Jest unit tests in CI. |  |  | not measured |  |  |  |  |  |  |  | jest | unit |  |  |
| tests | @usebruno/requests |  | packages/bruno-requests | jest | project | dichiarato | packages/bruno-requests/package.json:18 | "test": "jest" | Run Jest unit tests for @usebruno/requests. |  |  | not measured |  |  |  |  |  |  |  | jest | unit | packages/bruno-requests/jest.config.js:1 |  |
| tests | @usebruno/requests |  | . | npm, run, test, --workspace=packages/bruno-requests | ci | dichiarato | .github/actions/tests/run-unit-tests/action.yml:53 | npm run test --workspace=packages/bruno-requests | Run @usebruno/requests Jest unit tests in CI. |  |  | not measured |  |  |  |  |  |  |  | jest | unit |  |  |
| tests | @usebruno/schema |  | packages/bruno-schema | jest | project | dichiarato | packages/bruno-schema/package.json:11 | "test": "jest" | Run Jest unit tests for @usebruno/schema. |  |  | not measured |  |  |  |  |  |  |  | jest | unit |  |  |
| tests | @usebruno/schema |  | . | npm, run, test, --workspace=packages/bruno-schema | ci | dichiarato | .github/actions/tests/run-unit-tests/action.yml:29 | npm run test --workspace=packages/bruno-schema | Run @usebruno/schema Jest unit tests in CI. |  |  | not measured |  |  |  |  |  |  |  | jest | unit |  |  |
| tests | @usebruno/sqlite |  | packages/bruno-sqlite | cross-env, NODE_OPTIONS=--experimental-sqlite, jest | project | dichiarato | packages/bruno-sqlite/package.json:34 | "test": "cross-env NODE_OPTIONS=\"--experimental-sqlite\" jest" | Run Jest unit tests for @usebruno/sqlite with Node's experimental SQLite module enabled. |  |  | not measured |  |  |  |  | `[{"root": "packages/bruno-sqlite", "argv": ["tsx", "scripts/generate-artifacts.ts"], "declared_in": "packages/bruno-sqlite/package.json:28"}]` |  |  | jest | unit | packages/bruno-sqlite/jest.config.js:1 |  |
| tests | @usebruno/sqlite |  | . | npm, run, test, --workspace=packages/bruno-sqlite | ci | dichiarato | .github/actions/tests/run-unit-tests/action.yml:65 | npm run test --workspace=packages/bruno-sqlite | Run @usebruno/sqlite Jest unit tests in CI. |  |  | not measured |  |  |  |  |  |  |  | jest | unit |  |  |
| tests | @usebruno/toml |  | packages/bruno-toml | jest | project | dichiarato | packages/bruno-toml/package.json:12 | "test": "jest" | Run Jest unit tests for @usebruno/toml. |  |  | not measured |  |  |  |  |  |  |  | jest | unit |  |  |
| starts | @usebruno/cli |  | packages/bruno-tests/collection | node, ../../bruno-cli/bin/bru.js, run, --env, Local, --output, junit.xml, --format, junit | project | dichiarato | packages/bruno-tests/readme.md:24 | node ../../bruno-cli/bin/bru.js run --env Local | Runs the bru command line from source on the test collection against the local test server. |  |  | not measured |  |  |  |  |  |  |  |  |  |  | yes |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BRUNO_DEV_PORT | Port of the local Rsbuild dev server loaded by Electron in development (defaults to 3000). | no | bruno | starts, debug | packages/bruno-electron/src/utils/trusted-url.js:6 | no | packages/bruno-electron/src/utils/trusted-url.js:6 | `[{"where": "script", "at": "scripts/dev.js:77", "how": "reference"}]` |  |
| BRUNO_INFO_ENDPOINT | Endpoint URL for fetching Bruno product notifications (defaults to https://appinfo.usebruno.com). | no | bruno | starts | packages/bruno-electron/src/ipc/notifications.js:6 | no | packages/bruno-electron/src/ipc/notifications.js:6 | `[{"where": "template", "at": "packages/bruno-electron/.env.sample:1", "how": "literal"}]` |  |
| DISABLE_SAMPLE_COLLECTION_IMPORT | Skip importing the default sample collection on first launch when set to true. | no | bruno | starts, tests | packages/bruno-electron/src/app/onboarding.js:95 | no | packages/bruno-electron/src/app/onboarding.js:95 | `[{"where": "template", "at": "packages/bruno-electron/.env.sample:2", "how": "literal"}]` |  |
| DISABLE_SINGLE_INSTANCE | Allow multiple concurrent Electron instances when set to true. | no | bruno | starts, tests | packages/bruno-electron/src/index.js:163 | no | packages/bruno-electron/src/index.js:163 |  |  |
| ELECTRON_USER_DATA_PATH | Override Electron's userData directory path in development or automated test runs. | no | bruno | starts, tests | packages/bruno-electron/src/index.js:25 | no |  |  |  |
| BRUNO_BENCHMARK | Enable performance benchmark instrumentation in the renderer and Electron main process. | no | @usebruno/app, bruno | builds, starts, tests | packages/bruno-app/rsbuild.config.mjs:51, packages/bruno-electron/electron-builder-config.js:3, packages/bruno-electron/src/utils/benchmark.js:10 | no |  | `[{"where": "script", "at": "package.json:83", "how": "literal"}, {"where": "script", "at": "packages/bruno-app/package.json:9", "how": "literal"}]` |  |
| BRUNO_BENCHMARK_LOG_DIR | Override directory for benchmark checkpoint WAL files. | no | bruno | tests | packages/bruno-electron/src/benchmark/wal-writer.js:16 | no | packages/bruno-electron/src/benchmark/wal-writer.js:17 |  |  |
| BRUNO_REMOTE_IMAGE_DOMAINS | Comma-separated domains allowed by the Rsbuild remote-images plugin. | no | @usebruno/app | builds, starts | packages/bruno-app/rsbuild.config.mjs:27 | no | packages/bruno-app/rsbuild.config.mjs:27 |  |  |
| NEXT_PUBLIC_POSTHOG_API_KEY | PostHog project API key enabling anonymous desktop telemetry when provided at build time. | yes | @usebruno/app | builds, starts | packages/bruno-app/src/providers/App/useTelemetry.js:14, packages/bruno-app/src/components/Sidebar/GoldenEdition/index.js:11 | no |  |  | anonymous PostHog telemetry |
| PLAYWRIGHT | Flag signaling Playwright E2E execution to disable telemetry and shell-env probing. | no | @usebruno/app, bruno | tests | packages/bruno-app/src/providers/App/useTelemetry.js:18, packages/bruno-electron/src/preload.js:11, packages/bruno-electron/src/store/shell-env-state.js:10 | no |  |  |  |
| PORT | Listening port for the local Express test server (defaults to 8081). | no | @usebruno/tests | starts, tests | packages/bruno-tests/src/index.js:20 | no | packages/bruno-tests/src/index.js:20 |  |  |
| GRPC_PORT | Listening port for the local gRPC HelloService testbench (defaults to 50051). | no | @usebruno/tests | starts, tests | packages/bruno-tests/src/grpc/index.js:113 | no | packages/bruno-tests/src/grpc/index.js:113 |  |  |
| DB_PATH | Absolute path to an existing SQLite database used by the migration:verify script. | no | @usebruno/sqlite | tests | packages/bruno-sqlite/scripts/verify-migrations.ts:11 | yes |  | `[{"where": "template", "at": "packages/bruno-sqlite/.env.example:1", "how": "literal"}]` | SQLite migration verification script |
| VAULT_ADDR | Base URL of the HashiCorp Vault server (defaults to http://127.0.0.1:8200). | no | @usebruno/requests | starts | packages/bruno-requests/src/utils/node-vault.ts:259 | no | packages/bruno-requests/src/utils/node-vault.ts:259 |  | HashiCorp Vault secret integration |
| VAULT_TOKEN | Authentication token for reading secrets from HashiCorp Vault. | yes | @usebruno/requests | starts | packages/bruno-requests/src/utils/node-vault.ts:260 | no |  |  | HashiCorp Vault secret integration |
| VAULT_NAMESPACE | Optional HashiCorp Vault namespace header value. | no | @usebruno/requests | starts | packages/bruno-requests/src/utils/node-vault.ts:261 | no |  |  | HashiCorp Vault secret integration |
| NODE_EXTRA_CA_CERTS | Path to extra PEM root CA certificates merged into TLS request verification. | no | @usebruno/requests | starts, tests | packages/bruno-requests/src/utils/ca-cert.ts:54 | no |  |  | custom root CA certificates |
| APPLE_ID | Apple Developer account ID used to notarize macOS desktop release builds. | no | bruno | release | packages/bruno-electron/notarize.js:25 | yes |  |  |  |
| APPLE_ID_PASSWORD | App-specific Apple ID password used by @electron/notarize during macOS releases. | yes | bruno | release | packages/bruno-electron/notarize.js:26 | yes |  |  |  |
| DOTENV_PATH | Optional path to a dotenv file loaded during electron-builder packaging and notarization. | no | bruno | builds, release | packages/bruno-electron/electron-builder-config.js:1, packages/bruno-electron/notarize.js:1 | no |  |  |  |
| BRUNO_VERSION | Optional semver version pinned when installing @usebruno/cli in the CLI Docker images. | no | @usebruno/cli | builds, release | packages/bruno-cli/docker/images/alpine/Dockerfile:6, packages/bruno-cli/docker/images/debian/Dockerfile:6 | no |  | `[{"where": "dockerfile", "at": "packages/bruno-cli/docker/images/alpine/Dockerfile:5", "how": "reference"}, {"where": "dockerfile", "at": "packages/bruno-cli/docker/images/debian/Dockerfile:5", "how": "reference"}]` |  |
| CI | CI flag enabling retries, forbidOnly, GitHub reporter, and disabling webServer reuse in Playwright. | no | usebruno | tests | playwright.config.ts:5, playwright.benchmark.config.ts:5 | no |  |  |  |
| ENV | Environment name declared in the tracked packages/bruno-app/.env.production file. | no | @usebruno/app | builds | packages/bruno-app/package.json:8 | no |  | `[{"where": "env file", "at": "packages/bruno-app/.env.production", "how": "literal"}]` |  |
| NEXT_PUBLIC_ENV | Legacy public environment name declared in the tracked packages/bruno-app/.env.production file. | no | @usebruno/app | builds | packages/bruno-app/package.json:8 | no |  | `[{"where": "env file", "at": "packages/bruno-app/.env.production", "how": "literal"}]` |  |
| PROC_ENV_VAR | Test collection process-env fixture variable declared in tracked test collection .env files. | no | @usebruno/tests | tests | packages/bruno-tests/collection/environments/Prod.bru:9, packages/bruno-tests/collection/scripting/api/bru/getProcessEnv.bru:16 | no |  | `[{"where": "env file", "at": "packages/bruno-tests/collection/.env", "how": "literal"}, {"where": "env file", "at": "packages/bruno-tests/collection_oauth2/.env", "how": "literal"}]` |  |

## 17. Logins

| unit | interface | method | has | what | external | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | Preferences and AI Settings | external provider | const status = await copilotSignIn(); | Optional GitHub Copilot sign-in via GitHub OAuth device code flow or existing GitHub CLI token in Preferences > AI. | GitHub Copilot and OAuth | packages/bruno-app/src/components/Preferences/AI/CopilotProviderCard/index.js:82 | packages/bruno-electron/src/ipc/ai/copilot.js:364 | `{"from": "external", "env": [], "at": "packages/bruno-electron/src/ipc/ai/copilot.js:364"}` | GitHub Copilot device-flow sign-in and AI key configuration, AI assistant chat and script generation |
|  | Preferences and AI Settings | api key | const status = await setAiApiKey({ providerId: provider.id, apiKey: trimmed }); | Optional OpenAI API key entered in Preferences > AI and validated against https://api.openai.com/v1/models. | Openai API | packages/bruno-app/src/components/Preferences/AI/ProviderCard.js:78 | packages/bruno-electron/src/ipc/ai/providers.js:32 | `{"from": "external", "env": [], "at": "packages/bruno-electron/src/ipc/ai/providers.js:32"}` | AI assistant chat and script generation |
|  | Preferences and AI Settings | api key | const status = await setAiApiKey({ providerId: provider.id, apiKey: trimmed }); | Optional Anthropic API key entered in Preferences > AI and validated against https://api.anthropic.com/v1/models. | Anthropic API | packages/bruno-app/src/components/Preferences/AI/ProviderCard.js:78 | packages/bruno-electron/src/ipc/ai/providers.js:43 | `{"from": "external", "env": [], "at": "packages/bruno-electron/src/ipc/ai/providers.js:43"}` | AI assistant chat and script generation |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Top-level docs/ and root Markdown files (readme.md, contributing.md, governance.md, publishing.md, security.md, CODING_STANDARDS.md, license.md) | Documentation and project governance files rather than runtime code. |
| Top-level assets/ folder | Static marketing and README PNG images, not runtime source. |
| Top-level e2e/ directory (2,261 files) | Playwright end-to-end tests, SSL/OAuth test fixtures, and benchmark specs rather than production runtime modules. |
| Top-level .claude/ and .husky/ directories | Developer editor/AI prompts and Git hook tooling, not runtime code. |
| packages/bruno-docs stub package | Contains only package.json and readme.md, is not listed in root npm workspaces, and holds no source files. |
| HashiCorp Vault secret client runtime flow | packages/bruno-requests/src/utils/node-vault.ts exports createVaultClient reading VAULT_ADDR/VAULT_TOKEN/VAULT_NAMESPACE, but no in-repo desktop IPC handler wires it into an automatic runtime flow. |
| Integrated Devtools terminal PTY flow and 264 Electron IPC channels | Only the primary end-to-end product flows are modeled; auxiliary IPC channels (system monitor, WSDL ref resolver, collection scan/search, app-document protocol, benchmark WAL) are grouped inside their owning Desktop Shell IPC nodes. |

### Of the graph

| what | why |
| --- | --- |
| Exhaustive enumeration of all 264 Electron IPC channels and their renderer callers | packages/bruno-electron/src/ipc/ registers 264 ipcMain.handle/on channels across 28 files; 12 representative primary channels are enumerated in entry_points.ipc. |
| Exhaustive enumeration of all 50+ Express routes in packages/bruno-tests/src/ | packages/bruno-tests is a local testbench server with 50+ echo/auth/redirect/SSE/multipart routes; 14 representative routes plus the mock-server catch-all are enumerated. |
| Exhaustive enumeration of all 721 unit test files and Playwright specs | The repository contains 721 unit test files across 16 packages plus 2,261 files under e2e/; one verified test entry point per tested module is listed in entry_points.test. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| @usebruno/app | Tracked file packages/bruno-app/.env.production | Only variable names (ENV, NEXT_PUBLIC_ENV) were extracted without opening or reading values. | environment_file |
| @usebruno/tests | Tracked files packages/bruno-tests/collection/.env and packages/bruno-tests/collection_oauth2/.env | Only variable names (PROC_ENV_VAR) were extracted without opening or reading values. | environment_file |
| bruno | External credentials for OpenAI, Anthropic, GitHub Copilot, and Apple Notary Service | Core local API client features require no login, but AI assistant providers need third-party API keys or a GitHub Copilot seat, and macOS release notarization requires Apple Developer credentials. | external_account_required |
| @usebruno/schema-types | No test files or test script in packages/bruno-schema-types | TypeScript type-definition package compiled via tsc. | no_tests |
| @usebruno/app | No dedicated debug script declared outside packages/bruno-electron | Only packages/bruno-electron declares a debug script (electron . --inspect=9229); @usebruno/app and @usebruno/tests have no dedicated debug scripts. | no_debug |
| usebruno | Non-lifecycle scripts in root and workspace package.json manifests | Scripts such as lint, lint:fix, prepare (husky), watch:*, clean, storybook, build-storybook, test:codegen, test:benchmark, version:bump, version:since:last, migration:new, schema, and migration:verify are linting, watching, formatting, storybook, or release helpers. | other_kind |
