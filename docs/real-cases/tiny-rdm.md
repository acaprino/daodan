# Tiny RDM (`tiny-rdm`)

Written by `python tests/references/case_pages.py` from the references in `examples/tiny-rdm/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/tiny-craft/tiny-rdm |
| commit | c46b9934ff52cb82bc31bdd3738e77832520f1ea |
| licence | GPL-3.0-only |
| why | Tiny RDM is a Redis desktop client whose one Go module builds, by build tag, either a Wails desktop app that binds its services to a Vue front end or a Gin web server behind nginx that the same front end reaches through HTTP and WebSocket adapters aliased by Vite, so the case proves two entry points of one unit, generated IPC bindings that are not in the repository, and a release made only by CI workflows with no tests. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 64 |
| flows | 29 |
| flow steps | 148 |
| modules | 2 |
| entry points | 178 |
| routes joined to callers | 140 |
| external calls | 36 |
| stores | 13 |
| declared commands | 19 |
| proposed commands | 3 |
| environment variables | 19 |
| of which secret | 7 |
| logins | 2 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | routes | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Tiny RDM | altro |  |  |  | Redis desktop manager: one Go module built either as a Wails desktop app or, with the web build tag, as a Gin web server behind nginx, both serving the same Vue user interface. | . | `[{"at": "main.go:33", "has": "const appName = \"Tiny RDM\""}, {"at": "main_web.go:1", "has": "//go:build web"}]` |  |  |  |  |  |  |
| Desktop shell | applicazione |  | Tiny RDM | Desktop computer | Wails window of the desktop build: it starts the Go services, binds them to the web view, embeds the built front end and keeps the window size and position. | main.go, wails.json, build/darwin, build/windows, build/appicon.png | `[{"at": "main.go:62", "has": "wails.Run(&options.App{"}, {"at": "main.go:104", "has": "Bind: []interface{}{"}]` |  |  |  |  |  |  |
| User interface | applicazione |  | Tiny RDM | Desktop computer, Browser | Vue 3 single-page interface with Naive UI and Pinia: it runs in the Wails web view on the desktop and in a browser in the web build. | frontend | `[{"at": "frontend/src/main.js:19", "has": "createApp(App)"}, {"at": "frontend/index.html:12", "has": "./src/main.js"}]` |  |  |  |  |  |  |
| Core services | servizio o API |  | Tiny RDM |  | Go services shared by both builds: connections, key browsing and editing, console, monitor, pub/sub, preferences, system dialogs and analytics, with the local configuration files. | backend/services, backend/storage, backend/types, backend/utils, backend/consts | `[{"at": "backend/services/browser_service.go:97", "has": "OpenConnection"}, {"at": "backend/services/platform_desktop.go:1", "has": "//go:build !web"}]` |  |  |  |  |  |  |
| Web server | servizio o API |  | Tiny RDM |  | Gin HTTP server of the web build: it starts the same services, checks the optional login and exposes every service method as a JSON route plus a WebSocket for events. | main_web.go, backend/api | `[{"at": "main_web.go:59", "has": "api.SetupRouter()"}, {"at": "backend/api/router.go:67", "has": "api.Use(AuthMiddleware())"}]` |  |  |  |  |  |  |
| Web deployment | altro |  | Tiny RDM |  | Container image of the web build: front end served by nginx, Go server behind it, published to ghcr.io and started with Docker Compose. | Dockerfile, docker-compose.yml, docker | `[{"at": "Dockerfile:56", "has": "ENTRYPOINT [\"/entrypoint.sh\"]"}, {"at": "docker-compose.yml:3", "has": "ghcr.io/tiny-craft/tiny-rdm:latest"}]` |  |  |  |  |  |  |
| Release automation | altro |  | Tiny RDM |  | GitHub Actions workflows that, on a published release, build the desktop app for Linux, macOS and Windows and the Docker image, and upload them. | .github/workflows, build/linux, build/dmg | `[{"at": ".github/workflows/release-linux.yaml:89", "has": "wails build -platform"}, {"at": ".github/workflows/docker-publish.yml:62", "has": "docker/build-push-action@v6"}]` |  |  |  |  |  |  |
| Window and navigation | funzionalità |  | User interface | Desktop computer, Browser | Application frame: start-up, theme and language, the ribbon that switches between Data Browser, Server and Log, the menu (preferences, update check, about) and the analytics loader. | frontend/index.html, frontend/src/main.js, frontend/src/App.vue, frontend/src/AppContent.vue, frontend/src/components/sidebar/Ribbon.vue, frontend/src/components/common, frontend/src/components/icons, frontend/src/langs, frontend/src/styles, frontend/src/assets, frontend/src/consts, frontend/public, frontend/src/utils/analytics.js, frontend/src/utils/byte_convert.js, frontend/src/utils/chart.js, frontend/src/utils/date.js, frontend/src/utils/decoder_cmd.js, frontend/src/utils/discrete.js, frontend/src/utils/extra_theme.js, frontend/src/utils/glob_pattern.js, frontend/src/utils/i18n.js, frontend/src/utils/key_convert.js, frontend/src/utils/monaco.js, frontend/src/utils/platform.js, frontend/src/utils/promise.js, frontend/src/utils/render.js, frontend/src/utils/rgb.js, frontend/src/utils/theme.js, frontend/src/utils/version.js | `[{"at": "frontend/src/components/sidebar/Ribbon.vue:48", "has": "ribbon.browser"}, {"at": "frontend/src/App.vue:88", "has": "const initApp = async () => {"}]` |  |  |  |  |  |  |
| UI state stores | funzionalità |  | User interface |  | Pinia stores for connections, browser tabs and keys, preferences and dialogs; they are the only callers of the service bindings. | frontend/src/stores, frontend/src/objects | `[{"at": "frontend/src/stores/browser.js:56", "has": "defineStore('browser'"}, {"at": "frontend/src/stores/connections.js:24", "has": "defineStore('connections'"}]` |  |  |  |  |  |  |
| Web transport adapter | funzionalità |  | User interface | Browser | Web-build replacement of the Wails bindings and runtime: Vite aliases the generated imports to an HTTP client of /api and a WebSocket client of /ws. | frontend/src/utils/api.js, frontend/src/utils/wails_runtime.js, frontend/src/utils/websocket.js, frontend/vite.config.js | `[{"at": "frontend/vite.config.js:36", "has": "'wailsjs/go/services/connectionService.js': rootPath + 'src/utils/api.js'"}, {"at": "frontend/src/utils/api.js:6", "has": "const API_BASE = '/api'"}]` |  |  |  |  |  |  |
| Login | schermata |  | User interface | Browser | Sign-in page of the web build, shown when the server has an administrator account configured. | frontend/src/components/LoginPage.vue | `[{"at": "frontend/src/components/LoginPage.vue:131", "has": "await Login(username.value, password.value)"}]` |  |  |  |  |  |  |
| Server | schermata |  | User interface | Desktop computer, Browser | List of saved connections and groups, with new connection, import and export of the connection list. | frontend/src/components/sidebar/ConnectionPane.vue, frontend/src/components/sidebar/ConnectionTree.vue, frontend/src/components/sidebar/ConnectionTreeItem.vue, frontend/src/components/content/ContentServerPane.vue | `[{"at": "frontend/src/components/sidebar/ConnectionTree.vue:291", "has": "browserStore.openConnection(name)"}]` |  |  |  |  |  |  |
| Data Browser | schermata |  | User interface | Desktop computer, Browser | Key tree of an opened server and database, with the tabs of one server: Status, Key Detail, Console, Slow Log, Monitor Commands and Pub/Sub. | frontend/src/components/sidebar/BrowserPane.vue, frontend/src/components/sidebar/BrowserTree.vue, frontend/src/components/content/ContentPane.vue, frontend/src/components/content/ContentValueTab.vue | `[{"at": "frontend/src/components/sidebar/BrowserPane.vue:165", "has": "browserStore.loadMoreKeys(props.server, props.db)"}]` |  |  |  |  |  |  |
| Status | schermata |  | Data Browser | Desktop computer, Browser | Server status tab: INFO figures, key counts and charts of the opened server. | frontend/src/components/content_value/ContentServerStatus.vue | `[{"at": "frontend/src/components/content_value/ContentServerStatus.vue:83", "has": "browserStore.getServerInfo(props.server, true)"}]` |  |  |  |  |  |  |
| Key Detail | schermata |  | Data Browser | Desktop computer, Browser | Value of the selected key by type (string, hash, list, set, sorted set, stream, JSON) with decoding, formatting and editing. | frontend/src/components/content_value/ContentValueWrapper.vue, frontend/src/components/content_value/ContentValueString.vue, frontend/src/components/content_value/ContentValueHash.vue, frontend/src/components/content_value/ContentValueList.vue, frontend/src/components/content_value/ContentValueSet.vue, frontend/src/components/content_value/ContentValueZSet.vue, frontend/src/components/content_value/ContentValueStream.vue, frontend/src/components/content_value/ContentValueJson.vue, frontend/src/components/content_value/ContentEditor.vue, frontend/src/components/content_value/ContentEntryEditor.vue, frontend/src/components/content_value/ContentToolbar.vue, frontend/src/components/content_value/ContentSearchInput.vue, frontend/src/components/content_value/FormatSelector.vue | `[{"at": "frontend/src/components/content_value/ContentValueString.vue:141", "has": "browserStore.setKey({"}]` |  |  |  |  |  |  |
| Console | schermata |  | Data Browser | Desktop computer, Browser | xterm terminal that sends typed Redis commands to the server and prints the replies. | frontend/src/components/content_value/ContentCli.vue | `[{"at": "frontend/src/components/content_value/ContentCli.vue:589", "has": "EventsEmit(`cmd:input:${props.name}`, currentLine)"}]` |  |  |  |  |  |  |
| Slow Log | schermata |  | Data Browser | Desktop computer, Browser | Table of the server's slow log entries. | frontend/src/components/content_value/ContentSlog.vue | `[{"at": "frontend/src/components/content_value/ContentSlog.vue:126", "has": ".getSlowLog(props.server, data.listLimit)"}]` |  |  |  |  |  |  |
| Monitor Commands | schermata |  | Data Browser | Desktop computer, Browser | Live list of the commands the server executes (MONITOR), with filter and export to a text file. | frontend/src/components/content_value/ContentMonitor.vue | `[{"at": "frontend/src/components/content_value/ContentMonitor.vue:67", "has": "await StartMonitor(props.server)"}]` |  |  |  |  |  |  |
| Pub/Sub | schermata |  | Data Browser | Desktop computer, Browser | Subscription to every channel of the server and publication of a message to a channel. | frontend/src/components/content_value/ContentPubsub.vue | `[{"at": "frontend/src/components/content_value/ContentPubsub.vue:152", "has": "await StartSubscribe(props.server)"}]` |  |  |  |  |  |  |
| Log | schermata |  | User interface | Desktop computer, Browser | Launch log: history of the commands the app sent to the servers, with their cost. | frontend/src/components/content/ContentLogPane.vue | `[{"at": "frontend/src/components/content/ContentLogPane.vue:106", "has": "await browserStore.getCmdHistory()"}]` |  |  |  |  |  |  |
| Connection dialog | schermata |  | User interface | Desktop computer, Browser | Form of a connection (address, credentials, SSL/TLS, SSH tunnel, sentinel, cluster, proxy) with Test and Save, and the group dialog. | frontend/src/components/dialogs/ConnectionDialog.vue, frontend/src/components/dialogs/GroupDialog.vue | `[{"at": "frontend/src/components/dialogs/ConnectionDialog.vue:856", "has": "@click=\"onSaveConnection\""}]` |  |  |  |  |  |  |
| Preferences | schermata |  | User interface | Desktop computer, Browser | Preferences dialog: general, editor, CLI and custom decoder settings. | frontend/src/components/dialogs/PreferencesDialog.vue, frontend/src/components/dialogs/DecoderDialog.vue | `[{"at": "frontend/src/components/dialogs/PreferencesDialog.vue:176", "has": "await prefStore.savePreferences()"}]` |  |  |  |  |  |  |
| Key dialogs | schermata |  | User interface | Desktop computer, Browser | Dialogs that act on keys: new key, add fields, rename, TTL, delete, flush database, filter, export to CSV and import from CSV. | frontend/src/components/dialogs/NewKeyDialog.vue, frontend/src/components/dialogs/AddFieldsDialog.vue, frontend/src/components/dialogs/RenameKeyDialog.vue, frontend/src/components/dialogs/SetTtlDialog.vue, frontend/src/components/dialogs/DeleteKeyDialog.vue, frontend/src/components/dialogs/FlushDbDialog.vue, frontend/src/components/dialogs/KeyFilterDialog.vue, frontend/src/components/dialogs/ExportKeyDialog.vue, frontend/src/components/dialogs/ImportKeyDialog.vue, frontend/src/components/new_value | `[{"at": "frontend/src/components/dialogs/ExportKeyDialog.vue:46", "has": "browserStore.exportKeys(server, db, keys, file, expire)"}]` |  |  |  |  |  |  |
| About | schermata |  | User interface | Desktop computer, Browser | About dialog with version and links to the project's site and repository. | frontend/src/components/dialogs/AboutDialog.vue | `[{"at": "frontend/src/components/dialogs/AboutDialog.vue:13", "has": "BrowserOpenURL('https://github.com/tiny-craft/tiny-rdm')"}]` |  |  |  |  |  |  |
| Connection service | servizio o API |  | Core services |  | Saved connections and groups, connection test, sentinel masters, URL parsing, export and import of the list, and creation of Redis clients through TLS, SSH or a proxy. | backend/services/connection_service.go, backend/services/connection_service_web.go, backend/utils/proxy | `[{"at": "backend/services/connection_service.go:398", "has": "SaveConnection(name string, param types.ConnectionConfig)"}]` |  |  |  |  |  |  |
| Browser service | servizio o API |  | Core services |  | Opened servers and databases, key scanning, value reading and writing by type, TTL, deletion, rename, CSV export and import, flush, slow log, client list and command history. | backend/services/browser_service.go, backend/utils/redis | `[{"at": "backend/services/browser_service.go:564", "has": "LoadNextKeys"}]` |  |  |  |  |  |  |
| CLI service | servizio o API |  | Core services |  | One Redis client per console: it receives command lines as events and emits the replies. | backend/services/cli_service.go | `[{"at": "backend/services/cli_service.go:114", "has": "StartCli"}]` |  |  |  |  |  |  |
| Monitor service | servizio o API |  | Core services |  | MONITOR sessions per server, streamed as events, and export of the captured log. | backend/services/monitor_service.go | `[{"at": "backend/services/monitor_service.go:79", "has": "StartMonitor"}]` |  |  |  |  |  |  |
| Pub/Sub service | servizio o API |  | Core services |  | PUBLISH to a channel and PSUBSCRIBE to all channels per server, streamed as events. | backend/services/pubsub_service.go | `[{"at": "backend/services/pubsub_service.go:77", "has": "Publish(server, channel, payload string)"}]` |  |  |  |  |  |  |
| Preferences service | servizio o API |  | Core services |  | Preferences, window size and position, fonts, built-in decoders and the update check. | backend/services/preferences_service.go | `[{"at": "backend/services/preferences_service.go:240", "has": "CheckForUpdate()"}]` |  |  |  |  |  |  |
| System service | servizio o API |  | Core services |  | System information, native file dialogs, the window watcher and the event bridge (Wails runtime on the desktop, WebSocket hub on the web). | backend/services/system_service.go, backend/services/platform_desktop.go, backend/services/platform_web.go | `[{"at": "backend/services/system_service.go:125", "has": "loopWindowEvent()"}]` |  |  |  |  |  |  |
| Analytics reporter | funzionalità |  | Core services |  | Sends a startup event to Google Analytics when the desktop build carries a measurement id and secret. | backend/services/ga_service.go | `[{"at": "backend/services/ga_service.go:98", "has": "func (a *gaService) Startup(version string)"}]` |  |  |  |  |  |  |
| Value converters | funzionalità |  | Core services |  | Decoders and formatters of Redis values (base64, gzip, zstd, lz4, brotli, msgpack, PHP, pickle, JSON, YAML, XML, custom commands). | backend/utils/convert, backend/utils/string | `[{"at": "backend/services/browser_service.go:1282", "has": "convutil.SaveAs(str, param.Format, param.Decode"}]` |  |  |  |  |  |  |
| Configuration folder | filesystem |  | Core services |  | Folder TinyRDM (tinyrdm in the web build) under the user configuration directory, holding connections.yaml, preferences.yaml and device.txt. | backend/storage/local_storage.go, backend/consts/app_name_desktop.go, backend/consts/app_name_web.go | `[{"at": "backend/storage/local_storage.go:21", "has": "path.Join(userdir.GetConfigHome(), consts.APP_DATA_FOLDER, filename)"}]` |  |  |  |  |  |  |
| Connection | entità |  | Configuration folder | Configuration folder | A saved Redis connection or group of connections, kept in connections.yaml. | backend/types/connection.go, backend/storage/connections.go | `[{"at": "backend/storage/connections.go:20", "has": "NewLocalStore(\"connections.yaml\")"}]` | backend/storage/connections.go:20 |  |  |  |  |  |
| Preference set | entità |  | Configuration folder | Configuration folder | The user's preferences (general, editor, CLI, decoders, window state), kept in preferences.yaml. | backend/types/preferences.go, backend/storage/preferences.go | `[{"at": "backend/storage/preferences.go:21", "has": "NewLocalStore(\"preferences.yaml\")"}]` | backend/storage/preferences.go:21 |  |  |  |  |  |
| Command history | entità |  | Browser service | Browser service | In-memory list of the commands sent to the servers with their cost, filled by a go-redis hook. | backend/services/browser_service.go::cmdHistory | `[{"at": "backend/services/browser_service.go:62", "has": "cmdHistory []cmdHistoryItem"}]` | backend/services/browser_service.go:62 |  |  |  |  |  |
| Auth routes | servizio o API |  | Web server |  | Login with the administrator account from the environment, a signed rdm_token cookie, rate limiting and the middleware that guards /api. | backend/api/auth.go | `[{"at": "backend/api/auth.go:235", "has": "r.POST(\"/api/auth/login\", handleLogin)"}]` |  | POST /api/auth/login, POST /api/auth/logout, GET /api/auth/status |  |  |  |  |
| Connection routes | servizio o API |  | Web server |  | HTTP face of the Connection service. | backend/api/connection_api.go | `[{"at": "backend/api/connection_api.go:18", "has": "g.GET(\"/list\""}]` |  | GET /api/connection/list, GET /api/connection/get, POST /api/connection/save, POST /api/connection/save-sorted, POST /api/connection/test, DELETE /api/connection/delete, POST /api/connection/group/create, POST /api/connection/group/rename, DELETE /api/connection/group/delete, POST /api/connection/save-last-db, POST /api/connection/save-refresh-interval, POST /api/connection/export, POST /api/connection/import, GET /api/connection/export-download, POST /api/connection/import-upload, POST /api/connection/list-sentinel-masters, POST /api/connection/parse-url |  |  |  |  |
| Browser routes | servizio o API |  | Web server |  | HTTP face of the Browser service. | backend/api/browser_api.go | `[{"at": "backend/api/browser_api.go:16", "has": "g.POST(\"/open-connection\""}]` |  | POST /api/browser/open-connection, POST /api/browser/close-connection, POST /api/browser/open-database, POST /api/browser/server-info, POST /api/browser/load-next-keys, POST /api/browser/load-next-all-keys, POST /api/browser/load-all-keys, POST /api/browser/get-key-type, POST /api/browser/get-key-summary, POST /api/browser/get-key-detail, POST /api/browser/convert-value, POST /api/browser/set-key-value, POST /api/browser/get-hash-value, POST /api/browser/set-hash-value, POST /api/browser/add-hash-field, POST /api/browser/add-list-item, POST /api/browser/set-list-item, POST /api/browser/set-set-item, POST /api/browser/update-set-item, POST /api/browser/update-zset-value, POST /api/browser/add-zset-value, POST /api/browser/add-stream-value, POST /api/browser/remove-stream-values, POST /api/browser/set-key-ttl, POST /api/browser/batch-set-ttl, POST /api/browser/delete-key, POST /api/browser/delete-keys, POST /api/browser/delete-keys-by-pattern, POST /api/browser/rename-key, POST /api/browser/export-key, POST /api/browser/import-csv, POST /api/browser/flush-db, POST /api/browser/get-slow-logs, POST /api/browser/get-client-list, POST /api/browser/get-cmd-history, POST /api/browser/clean-cmd-history |  |  |  |  |
| CLI routes | servizio o API |  | Web server |  | HTTP face of the CLI service; the command lines themselves travel on the WebSocket. | backend/api/cli_api.go | `[{"at": "backend/api/cli_api.go:16", "has": "g.POST(\"/start\""}]` |  | POST /api/cli/start, POST /api/cli/close |  |  |  |  |
| Monitor routes | servizio o API |  | Web server |  | HTTP face of the Monitor service. | backend/api/monitor_api.go | `[{"at": "backend/api/monitor_api.go:16", "has": "g.POST(\"/start\""}]` |  | POST /api/monitor/start, POST /api/monitor/stop, POST /api/monitor/export-log |  |  |  |  |
| Pub/Sub routes | servizio o API |  | Web server |  | HTTP face of the Pub/Sub service. | backend/api/pubsub_api.go | `[{"at": "backend/api/pubsub_api.go:16", "has": "g.POST(\"/publish\""}]` |  | POST /api/pubsub/publish, POST /api/pubsub/subscribe, POST /api/pubsub/unsubscribe |  |  |  |  |
| Preferences routes | servizio o API |  | Web server |  | HTTP face of the Preferences service; the version route is public and declared in router.go. | backend/api/preferences_api.go | `[{"at": "backend/api/preferences_api.go:16", "has": "g.GET(\"/get\""}, {"at": "backend/api/router.go:58", "has": "r.GET(\"/api/preferences/version\""}]` |  | GET /api/preferences/get, POST /api/preferences/set, POST /api/preferences/update, POST /api/preferences/restore, GET /api/preferences/font-list, GET /api/preferences/buildin-decoder, GET /api/preferences/check-update, GET /api/preferences/version |  |  |  |  |
| System routes | servizio o API |  | Web server |  | System information and the web replacements of the native file dialogs (upload to the temporary folder, download from it). | backend/api/system_api.go | `[{"at": "backend/api/system_api.go:56", "has": "g.POST(\"/select-file\""}]` |  | GET /api/system/info, POST /api/system/select-file, GET /api/system/download |  |  |  |  |
| WebSocket hub | servizio o API |  | Web server |  | WebSocket that broadcasts service events to every browser and dispatches incoming events (console input) to the registered handlers. | backend/api/websocket_hub.go | `[{"at": "backend/api/router.go:63", "has": "r.GET(\"/ws\", wsAuthCheck(), Hub().HandleWebSocket)"}]` |  | GET /ws |  |  |  |  |
| Reverse proxy | gateway |  | Web deployment |  | nginx on port 8086 that serves the built front end and forwards /api and /ws to the Go server on 127.0.0.1:8088. | docker/nginx.conf, docker/entrypoint.sh | `[{"at": "docker/nginx.conf:2", "has": "listen 8086;"}, {"at": "docker/nginx.conf:15", "has": "proxy_pass http://127.0.0.1:8088;"}]` |  |  |  |  |  |  |
| Desktop release workflows | altro |  | Release automation | Github Actions | Four workflows that build the desktop app with wails build and package it as deb, AppImage, dmg, portable zip and signed NSIS installer. | .github/workflows/release-linux.yaml, .github/workflows/release-linux-webkit2-41.yaml, .github/workflows/release-macos.yaml, .github/workflows/release-windows.yaml, build/linux, build/dmg | `[{"at": ".github/workflows/release-windows.yaml:106", "has": "wails build -clean -platform"}]` |  |  |  |  |  |  |
| Docker image workflow | altro |  | Release automation | Github Actions | Workflow that builds the web image for amd64 and arm64 and pushes it to ghcr.io. | .github/workflows/docker-publish.yml | `[{"at": ".github/workflows/docker-publish.yml:16", "has": "IMAGE_NAME: tiny-craft/tiny-rdm"}]` |  |  |  |  |  |  |
| User | attore | external |  |  | Developer or operator who manages Redis servers through the app. |  | `[{"at": "frontend/src/components/sidebar/ConnectionTree.vue:291", "has": "openConnection"}]` | frontend/src/components/sidebar/ConnectionTree.vue:291, frontend/src/components/LoginPage.vue:131 |  |  |  |  |  |
| Operator | attore | external |  |  | Person who runs the web container and sets its administrator account. |  | `[{"at": "docker-compose.yml:11", "has": "ADMIN_USERNAME=admin"}]` | docker-compose.yml:11, backend/api/auth.go:101 |  |  |  |  |  |
| Maintainer | attore | external |  |  | Project maintainer who publishes a release or runs the release workflows by hand. |  | `[{"at": ".github/workflows/release-linux.yaml:6", "has": "types: [ published ]"}]` | .github/workflows/release-linux.yaml:6, .github/workflows/docker-publish.yml:7 |  |  |  |  |  |
| Desktop computer | dispositivo | external |  |  | Windows, macOS or Linux computer that runs the desktop build in a native web view. |  | `[{"at": "main.go:53", "has": "isMacOS := runtime.GOOS == \"darwin\""}]` | main.go:62, build/windows/info.json, build/darwin/Info.plist |  |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser that opens the web build. |  | `[{"at": "frontend/src/utils/platform.js:18", "has": "export function isWeb()"}]` | docker/nginx.conf:2, frontend/src/utils/platform.js:18 |  |  |  |  |  |
| Redis server | database | external |  |  | Any Redis server, sentinel or cluster the user connects to. |  | `[{"at": "backend/services/connection_service.go:273", "has": "redis.NewClient(option)"}]` | backend/services/connection_service.go:273, backend/services/browser_service.go:492 |  | redis | provider | the Redis, sentinel or cluster server the user manages | Redis protocol over TCP or a Unix socket, optionally through TLS, an SSH tunnel or a proxy |
| SSH server | servizio o API | external |  |  | SSH host through which a connection reaches Redis. |  | `[{"at": "backend/services/connection_service.go:203", "has": "ssh.Dial(\"tcp\", sshAddr, sshConfig)"}]` | backend/services/connection_service.go:203 |  |  | provider | tunnel host towards a Redis server | SSH connection with password, private key or agent, then TCP dialled through it |
| Network proxy | gateway | external |  |  | Proxy configured on a connection, or the system proxy. |  | `[{"at": "backend/services/connection_service.go:80", "has": "proxy.FromURL(&proxyUrl, proxy.Direct)"}]` | backend/services/connection_service.go:65, backend/services/connection_service.go:80 |  |  | provider | HTTP or SOCKS5 proxy towards a Redis or SSH server | proxy dialer from the system environment or from the connection's proxy address |
| Google Analytics | servizio o API | external |  |  | Google Analytics 4 Measurement Protocol endpoint. |  | `[{"at": "backend/services/ga_service.go:73", "has": "https://www.google-analytics.com/mp/collect"}]` | backend/services/ga_service.go:73 |  | google.analytics | provider | usage statistics of the desktop app | Measurement Protocol POST at start-up |
| Umami analytics | servizio o API | external |  |  | Umami instance of the authors at analytics.tinycraft.cc. |  | `[{"at": "frontend/src/utils/analytics.js:12", "has": "https://analytics.tinycraft.cc/script.js"}]` | frontend/src/utils/analytics.js:12 |  |  | provider | page and event analytics of the interface | tracking script loaded from analytics.tinycraft.cc and umami.track calls |
| Tiny RDM website | servizio o API | external |  |  | The project's site tinyrdm.com. |  | `[{"at": "backend/services/preferences_service.go:243", "has": "https://tinyrdm.com/client_version.json"}]` | backend/services/preferences_service.go:243, frontend/src/components/dialogs/AboutDialog.vue:17 |  |  | provider | source of the latest version, download page and sponsor banners | HTTP GET of client_version.json; links opened in the browser |
| GitHub Releases | servizio o API | external |  |  | Releases of the tiny-craft/tiny-rdm repository. |  | `[{"at": ".github/workflows/release-linux.yaml:172", "has": "softprops/action-gh-release@v1"}]` | .github/workflows/release-linux.yaml:172, .github/workflows/release-windows.yaml:122, .github/workflows/release-macos.yaml:129 |  | github | provider | download host of the desktop packages | release assets uploaded by the workflows |
| GitHub Container Registry | servizio o API | external |  |  | ghcr.io, where the tiny-craft/tiny-rdm image is published. |  | `[{"at": ".github/workflows/docker-publish.yml:15", "has": "REGISTRY: ghcr.io"}]` | .github/workflows/docker-publish.yml:15, docker-compose.yml:3 |  | github | provider | registry of the web image | image pushed by the workflow and pulled by Docker Compose |
| Github Actions | servizio o API | external |  |  | GitHub's CI service. |  | `[{"at": ".github/workflows/docker-publish.yml:1", "has": "name: Release Docker Image"}]` | .github/workflows/release-linux.yaml:1, .github/workflows/docker-publish.yml:1 |  | github.actions | provider | runner of the release workflows | workflows triggered by a published release or by hand |
| User-chosen files | filesystem | external |  |  | Files the user picks in a dialog: CSV exports and imports of keys, the zip of connections, monitor logs. |  | `[{"at": "backend/services/browser_service.go:2412", "has": "os.Create(path)"}]` | backend/services/browser_service.go:2412, backend/services/browser_service.go:2487, backend/services/monitor_service.go:183, backend/services/connection_service.go:536, backend/services/connection_service.go:585 |  |  |  |  |  |

## 4. Flows

### Connection creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Connection dialog, UI state stores, Connection service, Redis server, Connection |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | Test or Save in the connection dialog |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Connection | connection written to connections.yaml |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Connection dialog | connection parameters and Save click | attiva | frontend/src/components/dialogs/ConnectionDialog.vue:856 | @click="onSaveConnection" |
| 2 | User | Connection dialog | Test click before saving | attiva | frontend/src/components/dialogs/ConnectionDialog.vue:845 | @click="onTestConnection" |
| 3 | Connection dialog | Connection service | connection parameters to test | chiama | frontend/src/components/dialogs/ConnectionDialog.vue:281 | TestConnection(generalForm.value) |
| 4 | Connection service | Redis server | PING on a new client | chiama | backend/services/connection_service.go:370 | client.Ping(c.ctx) |
| 5 | Connection dialog | UI state stores | connection to save | chiama | frontend/src/components/dialogs/ConnectionDialog.vue:233 | connectionStore.saveConnection( |
| 6 | UI state stores | Connection service | connection name and parameters | chiama | frontend/src/stores/connections.js:260 | await SaveConnection(name, param) |
| 7 | Connection service | Connection | new or updated connection entry | scrive | backend/services/connection_service.go:407 | c.conns.CreateConnection(param) |

### Server opening

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Server, UI state stores, Browser service, Connection, Connection service, Redis server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | opening a connection in the Server list |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | UI state stores | server opened with its databases |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Server | choice of a saved connection | attiva | frontend/src/components/sidebar/ConnectionTree.vue:291 | browserStore.openConnection(name) |
| 2 | Server | UI state stores | connection name to open | chiama | frontend/src/components/sidebar/ConnectionTree.vue:291 | browserStore.openConnection(name) |
| 3 | UI state stores | Browser service | OpenConnection with the server name | chiama | frontend/src/stores/browser.js:246 | await OpenConnection(name) |
| 4 | Connection | Browser service | saved connection parameters | legge | backend/services/browser_service.go:99 | Connection().getConnection(name) |
| 5 | Browser service | Connection service | connection parameters for a new client | chiama | backend/services/browser_service.go:279 | Connection().createRedisClient(selConn) |
| 6 | Browser service | Redis server | INFO keyspace | chiama | backend/services/browser_service.go:160 | client.Info(ctx, "keyspace") |
| 7 | Redis server | Browser service | databases with their key counts | legge | backend/services/browser_service.go:160 | client.Info(ctx, "keyspace") |
| 8 | Browser service | UI state stores | databases of the opened server | trasferisce | frontend/src/stores/browser.js:246 | await OpenConnection(name) |

### Tunnelled connection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | Connection service, Network proxy, SSH server, Redis server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Connection service | creation of a Redis client for a connection with SSH or proxy enabled |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Redis server | Redis reached through the tunnel |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Connection service | Network proxy | TCP connection through the configured proxy | chiama | backend/services/connection_service.go:192 | dialer.Dial("tcp", sshAddr) |
| 2 | Connection service | SSH server | SSH login with password, key or agent | chiama | backend/services/connection_service.go:203 | ssh.Dial("tcp", sshAddr, sshConfig) |
| 3 | SSH server | Redis server | Redis connection dialled through the tunnel | trasferisce | backend/services/connection_service.go:212 | return dialer.Dial(network, addr) |

### Key list loading

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Data Browser, UI state stores, Browser service, Redis server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | Load more in the key tree |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Data Browser | keys shown in the tree |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Data Browser | load more keys | attiva | frontend/src/components/sidebar/BrowserPane.vue:165 | browserStore.loadMoreKeys(props.server, props.db) |
| 2 | Data Browser | UI state stores | server and database | chiama | frontend/src/components/sidebar/BrowserPane.vue:165 | browserStore.loadMoreKeys(props.server, props.db) |
| 3 | UI state stores | Browser service | match pattern, key type and exact flag | chiama | frontend/src/stores/browser.js:613 | LoadNextKeys(server, db, match, matchType, exact) |
| 4 | Browser service | Redis server | SCAN with cursor and match | chiama | backend/services/browser_service.go:492 | cli.Scan(ctx, cursor, match, scanSize) |
| 5 | Redis server | Browser service | key names | legge | backend/services/browser_service.go:492 | cli.Scan(ctx, cursor, match, scanSize) |
| 6 | Browser service | UI state stores | next page of keys | trasferisce | frontend/src/stores/browser.js:613 | resp = await LoadNextKeys( |
| 7 | UI state stores | Data Browser | key tree | trasferisce | frontend/src/components/sidebar/BrowserPane.vue:165 | fullyLoaded.value = await |

### Key value change

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Key Detail, UI state stores, Browser service, Value converters, Redis server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | Save in the value editor |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Redis server | key value replaced |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Key Detail | edited value and Save | attiva | frontend/src/components/content_value/ContentValueString.vue:141 | browserStore.setKey({ |
| 2 | Key Detail | UI state stores | key, type, value, TTL, format and decoder | chiama | frontend/src/components/content_value/ContentValueString.vue:141 | browserStore.setKey({ |
| 3 | UI state stores | Browser service | SetKeyValue parameters | chiama | frontend/src/stores/browser.js:847 | await SetKeyValue({ |
| 4 | Browser service | Value converters | value to encode back to its stored form | chiama | backend/services/browser_service.go:1282 | convutil.SaveAs(str, param.Format, param.Decode |
| 5 | Browser service | Redis server | SET of the encoded value | scrive | backend/services/browser_service.go:1286 | client.Set(ctx, key, savedValue, 0) |

### Key deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Key dialogs, UI state stores, Browser service, Redis server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | Delete in the delete-key dialog |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Redis server | keys removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Key dialogs | confirmation of the keys to delete | attiva | frontend/src/components/dialogs/DeleteKeyDialog.vue:76 | browserStore.deleteKeys(server, db, affectedKeys) |
| 2 | Key dialogs | UI state stores | affected keys | chiama | frontend/src/components/dialogs/DeleteKeyDialog.vue:76 | browserStore.deleteKeys(server, db, affectedKeys) |
| 3 | UI state stores | Browser service | keys and a serial number to cancel | chiama | frontend/src/stores/browser.js:1754 | await DeleteKeys(server, db, keys, serialNo) |
| 4 | Browser service | Redis server | DEL in pipelines | scrive | backend/services/browser_service.go:2288 | pipe.Del(ctx |

### Key export to CSV

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | User, Key dialogs, UI state stores, Browser service, Redis server, User-chosen files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | Export in the export dialog |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User-chosen files | CSV file written |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Key dialogs | keys, target file and expiry option | attiva | frontend/src/components/dialogs/ExportKeyDialog.vue:46 | browserStore.exportKeys(server, db, keys, file, expire) |
| 2 | Key dialogs | UI state stores | export request | chiama | frontend/src/components/dialogs/ExportKeyDialog.vue:46 | browserStore.exportKeys(server, db, keys, file, expire) |
| 3 | UI state stores | Browser service | ExportKey parameters | chiama | frontend/src/stores/browser.js:1887 | await ExportKey(server, db, keys, path, expire) |
| 4 | Browser service | Redis server | DUMP of each key | chiama | backend/services/browser_service.go:2442 | client.Dump(ctx, key) |
| 5 | Redis server | Browser service | serialized values | legge | backend/services/browser_service.go:2442 | client.Dump(ctx, key) |
| 6 | Browser service | User-chosen files | CSV rows of key, value and TTL | scrive | backend/services/browser_service.go:2455 | writer.Write(record) |

### Key import from CSV

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | User, Key dialogs, UI state stores, Browser service, User-chosen files, Redis server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | Import in the import dialog |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Redis server | keys restored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Key dialogs | CSV file, conflict rule and TTL | attiva | frontend/src/components/dialogs/ImportKeyDialog.vue:87 | browserStore.importKeysFromCSVFile( |
| 2 | Key dialogs | UI state stores | import request | chiama | frontend/src/components/dialogs/ImportKeyDialog.vue:87 | browserStore.importKeysFromCSVFile( |
| 3 | UI state stores | Browser service | ImportCSV parameters | chiama | frontend/src/stores/browser.js:1947 | await ImportCSV(server, db, path, conflict, ttl) |
| 4 | User-chosen files | Browser service | CSV rows | legge | backend/services/browser_service.go:2494 | csv.NewReader(file) |
| 5 | Browser service | Redis server | RESTORE of each key | scrive | backend/services/browser_service.go:2537 | client.RestoreReplace( |

### Console command

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Console, CLI service, Redis server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | Enter in the console |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Console | reply printed in the terminal |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Console | typed command line | attiva | frontend/src/components/content_value/ContentCli.vue:589 | EventsEmit(`cmd:input:${props.name}`, currentLine) |
| 2 | Console | CLI service | start of the console session | chiama | frontend/src/components/content_value/ContentCli.vue:113 | await StartCli(props.name, 0) |
| 3 | Console | CLI service | command line as a cmd:input event | trasferisce | frontend/src/components/content_value/ContentCli.vue:589 | EventsEmit(`cmd:input:${props.name}`, currentLine) |
| 4 | CLI service | Redis server | the typed command | chiama | backend/services/cli_service.go:51 | client.Do(c.ctx, args...) |
| 5 | Redis server | CLI service | command reply | legge | backend/services/cli_service.go:51 | client.Do(c.ctx, args...) |
| 6 | CLI service | Console | formatted reply as a cmd:output event | trasferisce | backend/services/cli_service.go:79 | EventsEmit(c.ctx, "cmd:output:"+server, output) |

### Command monitoring

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Monitor Commands, Monitor service, Redis server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | Start in Monitor Commands |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Monitor Commands | live command list |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Monitor Commands | start monitoring | attiva | frontend/src/components/content_value/ContentMonitor.vue:67 | await StartMonitor(props.server) |
| 2 | Monitor Commands | Monitor service | server to monitor | chiama | frontend/src/components/content_value/ContentMonitor.vue:67 | await StartMonitor(props.server) |
| 3 | Monitor service | Redis server | MONITOR | chiama | backend/services/monitor_service.go:89 | item.client.Monitor(c.ctx, item.ch) |
| 4 | Redis server | Monitor service | executed commands | legge | backend/services/monitor_service.go:89 | item.client.Monitor(c.ctx, item.ch) |
| 5 | Monitor service | Monitor Commands | batched command lines as events | trasferisce | backend/services/monitor_service.go:116 | EventsEmit(c.ctx, eventName, cache) |

### Monitor log export

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, Monitor Commands, Monitor service, User-chosen files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | Export in Monitor Commands |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User-chosen files | monitor_log_<time>.txt written |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Monitor Commands | export of the captured log | attiva | frontend/src/components/content_value/ContentMonitor.vue:101 | ExportLog(data.list) |
| 2 | Monitor Commands | Monitor service | captured command lines | chiama | frontend/src/components/content_value/ContentMonitor.vue:101 | ExportLog(data.list) |
| 3 | Monitor service | User-chosen files | text file of the lines | scrive | backend/services/monitor_service.go:183 | os.Create(filepath) |

### Message publication

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Pub/Sub, Pub/Sub service, Redis server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | Publish in Pub/Sub |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | Redis server | message delivered to the channel's subscribers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Pub/Sub | channel and message | attiva | frontend/src/components/content_value/ContentPubsub.vue:193 | PublishSend(props.server, publishData.channel |
| 2 | Pub/Sub | Pub/Sub service | server, channel and payload | chiama | frontend/src/components/content_value/ContentPubsub.vue:193 | PublishSend(props.server, publishData.channel |
| 3 | Pub/Sub service | Redis server | PUBLISH | scrive | backend/services/pubsub_service.go:85 | rdb.client.Publish(p.ctx, channel, payload) |

### Channel subscription

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Pub/Sub, Pub/Sub service, Redis server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | Subscribe in Pub/Sub |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Pub/Sub | received messages listed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Pub/Sub | start subscription | attiva | frontend/src/components/content_value/ContentPubsub.vue:152 | await StartSubscribe(props.server) |
| 2 | Pub/Sub | Pub/Sub service | server to subscribe | chiama | frontend/src/components/content_value/ContentPubsub.vue:152 | await StartSubscribe(props.server) |
| 3 | Pub/Sub service | Redis server | PSUBSCRIBE * | chiama | backend/services/pubsub_service.go:110 | item.client.PSubscribe(p.ctx, "*") |
| 4 | Redis server | Pub/Sub service | messages of every channel | legge | backend/services/pubsub_service.go:110 | item.client.PSubscribe(p.ctx, "*") |
| 5 | Pub/Sub service | Pub/Sub | batched messages as events | trasferisce | backend/services/pubsub_service.go:140 | EventsEmit(p.ctx, eventName, cache) |

### Server status view

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Status, UI state stores, Browser service, Redis server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | Status tab opened or refreshed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Status | server figures and charts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Status | refresh of the status tab | attiva | frontend/src/components/content_value/ContentServerStatus.vue:83 | browserStore.getServerInfo(props.server, true) |
| 2 | Status | UI state stores | server name | chiama | frontend/src/components/content_value/ContentServerStatus.vue:83 | browserStore.getServerInfo(props.server, true) |
| 3 | UI state stores | Browser service | ServerInfo | chiama | frontend/src/stores/browser.js:367 | await ServerInfo(server) |
| 4 | Browser service | Redis server | INFO | chiama | backend/services/browser_service.go:445 | client.Info(ctx).Result() |
| 5 | Redis server | Browser service | server information sections | legge | backend/services/browser_service.go:445 | client.Info(ctx).Result() |
| 6 | Browser service | UI state stores | parsed INFO | trasferisce | frontend/src/stores/browser.js:367 | await ServerInfo(server) |
| 7 | UI state stores | Status | status figures | trasferisce | frontend/src/components/content_value/ContentServerStatus.vue:83 | const info = await |

### Slow log view

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Slow Log, UI state stores, Browser service, Redis server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | Slow Log tab opened or refreshed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Slow Log | slow log table |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Slow Log | refresh of the slow log | attiva | frontend/src/components/content_value/ContentSlog.vue:126 | .getSlowLog(props.server, data.listLimit) |
| 2 | Slow Log | UI state stores | server and number of entries | chiama | frontend/src/components/content_value/ContentSlog.vue:126 | .getSlowLog(props.server, data.listLimit) |
| 3 | UI state stores | Browser service | GetSlowLogs | chiama | frontend/src/stores/browser.js:2085 | await GetSlowLogs(server, num) |
| 4 | Browser service | Redis server | SLOWLOG GET | chiama | backend/services/browser_service.go:2702 | client.SlowLogGet(ctx, num) |
| 5 | Redis server | Browser service | slow log entries | legge | backend/services/browser_service.go:2702 | client.SlowLogGet(ctx, num) |
| 6 | Browser service | UI state stores | slow log list | trasferisce | frontend/src/stores/browser.js:2085 | await GetSlowLogs(server, num) |
| 7 | UI state stores | Slow Log | slow log rows | trasferisce | frontend/src/components/content_value/ContentSlog.vue:126 | .getSlowLog( |

### Launch log review

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | User, Log, UI state stores, Browser service, Command history |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | Log in the ribbon |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Log | command history table |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser service | Command history | each command sent with its cost | scrive | backend/services/browser_service.go:271 | b.cmdHistory = append(b.cmdHistory, cmdHistoryItem{ |
| 2 | User | Log | opening of the Log view | attiva | frontend/src/components/content/ContentLogPane.vue:106 | await browserStore.getCmdHistory() |
| 3 | Log | UI state stores | history request | chiama | frontend/src/components/content/ContentLogPane.vue:106 | await browserStore.getCmdHistory() |
| 4 | UI state stores | Browser service | GetCmdHistory | chiama | frontend/src/stores/browser.js:2036 | await GetCmdHistory(pageNo, pageSize) |
| 5 | Command history | Browser service | recorded commands | legge | backend/services/browser_service.go:2663 | b.cmdHistory |
| 6 | Browser service | UI state stores | history page | trasferisce | frontend/src/stores/browser.js:2036 | await GetCmdHistory(pageNo, pageSize) |
| 7 | UI state stores | Log | history rows | trasferisce | frontend/src/components/content/ContentLogPane.vue:106 | const list = await |

### Preferences change

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, Preferences, UI state stores, Preferences service, Preference set |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | Save in the preferences dialog |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Preference set | preferences.yaml rewritten |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Preferences | changed settings and Save | attiva | frontend/src/components/dialogs/PreferencesDialog.vue:176 | await prefStore.savePreferences() |
| 2 | Preferences | UI state stores | settings to save | chiama | frontend/src/components/dialogs/PreferencesDialog.vue:176 | await prefStore.savePreferences() |
| 3 | UI state stores | Preferences service | whole preference set | chiama | frontend/src/stores/preferences.js:383 | await SetPreferences(pf) |
| 4 | Preferences service | Preference set | preferences.yaml content | scrive | backend/services/preferences_service.go:48 | p.pref.SetPreferences(&pf) |

### Connection list export

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | User, Server, UI state stores, Connection service, Connection, User-chosen files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | Export Connections in the Server list |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User-chosen files | zip archive written |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Server | Export Connections menu | attiva | frontend/src/components/sidebar/ConnectionPane.vue:34 | connectionStore.exportConnections() |
| 2 | Server | UI state stores | export request | chiama | frontend/src/components/sidebar/ConnectionPane.vue:34 | connectionStore.exportConnections() |
| 3 | UI state stores | Connection service | ExportConnections | chiama | frontend/src/stores/connections.js:430 | await ExportConnections() |
| 4 | Connection | Connection service | connections.yaml | legge | backend/services/connection_service.go:529 | os.Open(path.Join(userdir.GetConfigHome(), consts.APP_DATA_FOLDER, connectionFilename)) |
| 5 | Connection service | User-chosen files | zip holding connections.yaml | scrive | backend/services/connection_service.go:536 | os.Create(filepath) |

### Connection list import

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | User, Server, UI state stores, Connection service, User-chosen files, Connection |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | Import Connections in the Server list |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Connection | connection list replaced |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Server | Import Connections menu | attiva | frontend/src/components/sidebar/ConnectionPane.vue:30 | connectionStore.importConnections() |
| 2 | Server | UI state stores | import request | chiama | frontend/src/components/sidebar/ConnectionPane.vue:30 | connectionStore.importConnections() |
| 3 | UI state stores | Connection service | ImportConnections | chiama | frontend/src/stores/connections.js:446 | await ImportConnections() |
| 4 | User-chosen files | Connection service | zip of a connection list | legge | backend/services/connection_service.go:585 | zip.OpenReader(filepath) |
| 5 | Connection service | Connection | replaced connections.yaml | scrive | backend/services/connection_service.go:605 | os.Create(path.Join(userdir.GetConfigHome(), consts.APP_DATA_FOLDER, connectionFilename)) |

### Update check

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, operativo |
| nodes | User, Window and navigation, UI state stores, Preferences service, Tiny RDM website |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | Check Update in the menu |
| avvio di un processo | Window and navigation | start-up of the desktop build with automatic update check on |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | UI state stores | new-version notice |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Window and navigation | Check Update menu | attiva | frontend/src/components/sidebar/Ribbon.vue:109 | prefStore.checkForUpdate(true) |
| 2 | Window and navigation | UI state stores | update check at start-up or on request | chiama | frontend/src/App.vue:104 | prefStore.checkForUpdate() |
| 3 | UI state stores | Preferences service | CheckForUpdate | chiama | frontend/src/stores/preferences.js:498 | await CheckForUpdate() |
| 4 | Preferences service | Tiny RDM website | GET client_version.json | chiama | backend/services/preferences_service.go:243 | http.Get("https://tinyrdm.com/client_version.json") |
| 5 | Tiny RDM website | Preferences service | latest version, download page and sponsors | legge | backend/services/preferences_service.go:250 | json.NewDecoder(res.Body).Decode(&respObj) |
| 6 | Preferences service | UI state stores | current and latest version | trasferisce | frontend/src/stores/preferences.js:498 | await CheckForUpdate() |

### Startup report to Google Analytics

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Desktop shell, Analytics reporter, Configuration folder, Google Analytics |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Desktop shell | OnStartup of the Wails app |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | Google Analytics | startup event recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop shell | Analytics reporter | application version at start-up | chiama | main.go:86 | services.GA().Startup(version) |
| 2 | Configuration folder | Analytics reporter | device identifier from device.txt | legge | backend/services/ga_service.go:40 | uidByte, err := st.Load() |
| 3 | Analytics reporter | Configuration folder | new random device identifier | scrive | backend/services/ga_service.go:43 | st.Store(uidByte) |
| 4 | Analytics reporter | Google Analytics | startup event with OS, architecture and version | chiama | backend/services/ga_service.go:84 | http.DefaultClient.Do(req) |

### Usage tracking with Umami

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Window and navigation, Umami analytics |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Window and navigation | initialisation of the interface when tracking is allowed and the build is not dev |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | Umami analytics | page view and events recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Window and navigation | Umami analytics | tracking script request | chiama | frontend/src/utils/analytics.js:12 | script.setAttribute('src', 'https://analytics.tinycraft.cc/script.js') |
| 2 | Window and navigation | Umami analytics | named events such as startup with system data | trasferisce | frontend/src/utils/analytics.js:40 | umami.track( |

### Web sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Login, Web transport adapter, Reverse proxy, Auth routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | Login button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Login | session cookie set and the app loaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Login | username and password | attiva | frontend/src/components/LoginPage.vue:131 | await Login(username.value, password.value) |
| 2 | Login | Web transport adapter | credentials | chiama | frontend/src/utils/api.js:461 | post('/auth/login', { username, password }) |
| 3 | Web transport adapter | Reverse proxy | POST /api/auth/login | chiama | frontend/src/utils/api.js:9 | await fetch(`${API_BASE}${path}` |
| 4 | Reverse proxy | Auth routes | forwarded login request | chiama | docker/nginx.conf:15 | proxy_pass http://127.0.0.1:8088; |
| 5 | Auth routes | Web transport adapter | signed rdm_token cookie | trasferisce | backend/api/auth.go:277 | c.SetCookie("rdm_token", token |
| 6 | Web transport adapter | Login | login result | trasferisce | frontend/src/components/LoginPage.vue:131 | const { msg, success = false } = await Login( |

### API request relay in the web build

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | UI state stores, Web transport adapter, Reverse proxy, Browser routes, Auth routes, Browser service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | UI state stores | any action of a screen in the web build |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Browser service | JSON response of the service |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | UI state stores | Web transport adapter | service call that the Vite alias sends to the HTTP adapter | chiama | frontend/vite.config.js:37 | 'wailsjs/go/services/browserService.js': rootPath + 'src/utils/api.js' |
| 2 | Web transport adapter | Reverse proxy | JSON request under /api with the session cookie | chiama | frontend/src/utils/api.js:9 | await fetch(`${API_BASE}${path}` |
| 3 | Reverse proxy | Browser routes | forwarded request | chiama | docker/nginx.conf:15 | proxy_pass http://127.0.0.1:8088; |
| 4 | Auth routes | Browser routes | rdm_token check of the guarded group | usa | backend/api/auth.go:208 | c.Cookie("rdm_token") |
| 5 | Browser routes | Browser service | the same service method | chiama | backend/api/browser_api.go:24 | services.Browser().OpenConnection(req.Name) |

### Event push over WebSocket

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Web transport adapter, Reverse proxy, WebSocket hub, Core services |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Web transport adapter | connection of the WebSocket after login |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | Web transport adapter | events dispatched to the screens' listeners |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web transport adapter | Reverse proxy | WebSocket upgrade on /ws | chiama | frontend/src/utils/websocket.js:29 | ws = new WebSocket(getWsUrl()) |
| 2 | Reverse proxy | WebSocket hub | upgraded connection | chiama | docker/nginx.conf:25 | proxy_pass http://127.0.0.1:8088; |
| 3 | Web transport adapter | WebSocket hub | console input events | trasferisce | frontend/src/utils/websocket.js:131 | ws.send(JSON.stringify(msg)) |
| 4 | WebSocket hub | Core services | event to its registered handler | chiama | backend/api/websocket_hub.go:125 | incomingHandlers[msg.Event] |
| 5 | Core services | WebSocket hub | service events (console output, monitor, pub/sub, progress) | trasferisce | backend/services/platform_web.go:48 | EmitEventFunc(event, data[0]) |
| 6 | WebSocket hub | Web transport adapter | events as JSON messages | trasferisce | backend/api/websocket_hub.go:71 | conn.WriteMessage(websocket.TextMessage, jsonData) |

### Window state persistence

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Desktop shell, System service, Preferences service, Preference set |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Desktop shell | window closed |
| orario | System service | window watcher polling every 300 ms |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Preference set | window state saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop shell | Preferences service | window position at close | chiama | main.go:95 | prefSvc.SaveWindowPosition(x, y) |
| 2 | System service | Preferences service | window size after a change | chiama | backend/services/system_service.go:179 | Preferences().SaveWindowSize(width, height, maximised) |
| 3 | Preferences service | Preference set | window size and position | scrive | backend/services/preferences_service.go:192 | p.UpdatePreferences(map[string]any{ |
| 4 | Preference set | Desktop shell | saved window size at the next start | legge | main.go:46 | prefSvc.GetWindowSize() |

### Desktop release build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Github Actions, Desktop release workflows, Desktop shell, GitHub Releases |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Maintainer | release published |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | GitHub Releases | release assets uploaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Github Actions | published release or manual run with a tag | attiva | .github/workflows/release-linux.yaml:6 | types: [ published ] |
| 2 | Github Actions | Desktop release workflows | release job per platform | attiva | .github/workflows/release-windows.yaml:17 | runs-on: windows-latest |
| 3 | Desktop release workflows | Desktop shell | wails build with version and analytics ids | chiama | .github/workflows/release-linux.yaml:89 | wails build -platform |
| 4 | Desktop release workflows | GitHub Releases | deb, AppImage, dmg, portable zip and installer | scrive | .github/workflows/release-linux.yaml:172 | softprops/action-gh-release@v1 |

### Docker image publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Github Actions, Docker image workflow, Web deployment, GitHub Container Registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Maintainer | release published |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | GitHub Container Registry | image pushed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Github Actions | published release or manual run with a tag | attiva | .github/workflows/docker-publish.yml:6 | types: [ published ] |
| 2 | Github Actions | Docker image workflow | build-and-push job | attiva | .github/workflows/docker-publish.yml:19 | build-and-push: |
| 3 | Docker image workflow | Web deployment | multi-stage Dockerfile build for amd64 and arm64 | chiama | .github/workflows/docker-publish.yml:64 | context: . |
| 4 | Docker image workflow | GitHub Container Registry | image tagged with the version and latest | scrive | .github/workflows/docker-publish.yml:65 | push: true |

### Web container startup

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Operator, GitHub Container Registry, Web deployment, Reverse proxy, Web server, Auth routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Operator | docker compose up -d |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Web server | web build listening behind nginx on 8086 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Web deployment | docker compose up with port, administrator account and data volume | attiva | docker-compose.yml:11 | ADMIN_USERNAME=admin |
| 2 | GitHub Container Registry | Web deployment | published image | legge | docker-compose.yml:3 | image: ghcr.io/tiny-craft/tiny-rdm:latest |
| 3 | Web deployment | Reverse proxy | nginx started in the background | attiva | docker/entrypoint.sh:5 | nginx |
| 4 | Web deployment | Web server | Go server started in the foreground | attiva | docker/entrypoint.sh:8 | exec ./tinyrdm-server |
| 5 | Web server | Auth routes | administrator account from the environment | chiama | main_web.go:50 | api.InitAuth() |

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
| npm-package | frontend | frontend/package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tinyrdm | module | app | webview | yes | . | go | go.mod | go.sum | go, shell, nsis, dockerfile, nginx, yaml | `[{"tool": "go", "version": "1.25.0", "declared_in": "go.mod:3"}, {"tool": "go", "version": "1.25", "declared_in": "Dockerfile:17"}, {"tool": "go", "version": "stable", "declared_in": ".github/workflows/release-linux.yaml:58"}, {"tool": "wails", "version": "latest", "declared_in": ".github/workflows/release-linux.yaml:62"}]` | go, wails, gin, go-redis, gorilla-websocket, golang-x-crypto-ssh, golang-x-net-proxy, ssh-agent, yaml-v3, msgpack, brotli, lz4, klauspost-compress, sysfont, userdir, uuid, google-analytics-measurement-protocol, docker, docker-compose, nginx, alpine, github.actions, nsis, dpkg, linuxdeploy, create-dmg | Go module of Tiny RDM, a Redis desktop client that builds either a Wails desktop app or, with the web tag, a Gin web server for the same interface. |
| frontend | module | app | webview | yes | frontend | npm | frontend/package.json | frontend/package-lock.json | javascript, vue, scss, html, json | `[{"tool": "node", "version": "22", "declared_in": "Dockerfile:4"}, {"tool": "node", "version": "22", "declared_in": ".github/workflows/release-linux.yaml:73"}, {"tool": "npm", "version": "9", "declared_in": ".github/workflows/release-linux.yaml:78"}]` | vue, vite, pinia, naive-ui, vue-i18n, monaco-editor, xterm, chart.js, vue-chartjs, lodash, dayjs, sass, unplugin-auto-import, unplugin-vue-components, unplugin-icons, prettier, umami, wails-runtime, websocket | Vue and Naive UI interface of Tiny RDM, loaded in the Wails web view or served to a browser through HTTP and WebSocket adapters. |

## 7. Edges between modules

| kind | from | to | declared_in | note | via |
| --- | --- | --- | --- | --- | --- |
| ipc | frontend | tinyrdm | main.go:104, frontend/vite.config.js:45, frontend/src/stores/browser.js:40 | Desktop build: the stores and a few components import the Wails-generated bindings wailsjs/go/services/*.js (frontend/wailsjs, git-ignored) of the seven structs bound in main.go, and subscribe to runtime events. | wails-ipc-binding |
| http | frontend | tinyrdm | frontend/vite.config.js:33, frontend/src/utils/api.js:6, backend/api/router.go:66, docker/nginx.conf:14 | Web build (VITE_WEB=true): Vite aliases the same imports to src/utils/api.js, which calls the Gin routes under /api; nginx in the image and the Vite dev proxy forward /api to port 8088. | http-api |
| ipc | frontend | tinyrdm | frontend/vite.config.js:35, frontend/src/utils/websocket.js:21, backend/api/router.go:63, main_web.go:22 | Web build: the Wails runtime events are replaced by a WebSocket on /ws; main_web.go wires services.EmitEventFunc to the hub. | websocket-events |
| embeds | tinyrdm | frontend | main.go:24, wails.json:6 | Desktop build: main.go embeds frontend/dist, which wails build fills with npm run build. | embedded-assets |
| assets | tinyrdm | frontend | Dockerfile:39, docker/nginx.conf:5 | Web image: the built front end is copied into nginx's root, next to the Go server binary. | static-assets |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
| Redis server | database | backend/services/connection_service.go:273, backend/services/connection_service.go:318, backend/services/connection_service.go:249 | redis | backend/services/connection_service.go::createRedisClient, backend/services/browser_service.go::createRedisClient, backend/services/cli_service.go, backend/services/monitor_service.go, backend/services/pubsub_service.go |  |
| SSH server | servizio o API | backend/services/connection_service.go:203, backend/services/connection_service.go:112 |  | backend/services/connection_service.go::createRedisClient |  |
| Network proxy | gateway | backend/services/connection_service.go:65, backend/services/connection_service.go:80 |  | backend/services/connection_service.go::createRedisClient |  |
| Google Analytics | servizio o API | backend/services/ga_service.go:73 | google.analytics | backend/services/ga_service.go::sendEvent, main.go:86 | https://www.google-analytics.com/mp/collect |
| Umami analytics | servizio o API | frontend/src/utils/analytics.js:12, backend/api/auth.go:228 |  | frontend/src/utils/analytics.js::loadModule, frontend/src/utils/analytics.js::trackEvent | https://analytics.tinycraft.cc |
| Tiny RDM website | servizio o API | backend/services/preferences_service.go:243, frontend/src/components/dialogs/AboutDialog.vue:17, frontend/src/components/sidebar/Ribbon.vue:118, frontend/src/components/dialogs/PreferencesDialog.vue:156 |  | backend/services/preferences_service.go::CheckForUpdate, frontend/src/components/dialogs/AboutDialog.vue:17, frontend/src/components/sidebar/Ribbon.vue:118 | https://tinyrdm.com |
| GitHub | servizio o API | frontend/src/components/dialogs/AboutDialog.vue:13, frontend/src/components/sidebar/Ribbon.vue:112, .github/workflows/release-linux.yaml:172, .github/workflows/docker-publish.yml:15, docker-compose.yml:3 | github | frontend/src/components/dialogs/AboutDialog.vue:13, frontend/src/components/sidebar/Ribbon.vue:139, .github/workflows/release-linux.yaml:172, .github/workflows/docker-publish.yml:62, docker-compose.yml:3 | https://github.com/tiny-craft/tiny-rdm |
| Github Actions | servizio o API | .github/workflows/release-linux.yaml:1, .github/workflows/release-linux-webkit2-41.yaml:1, .github/workflows/release-macos.yaml:1, .github/workflows/release-windows.yaml:1, .github/workflows/docker-publish.yml:1 | github.actions | .github/workflows |  |
| Go module proxies goproxy.cn and goproxy.io | servizio o API | Dockerfile:21 |  | Dockerfile:22 | https://goproxy.cn |
| X (Twitter) | servizio o API | frontend/src/components/sidebar/Ribbon.vue:134 |  | frontend/src/components/sidebar/Ribbon.vue:134 | https://twitter.com/LykinHuang |

## 9. Entry points

### main

| module | symbol | at | note |
| --- | --- | --- | --- |
| tinyrdm | main.go::main | main.go:35 | desktop build (//go:build !web): wails.Run |
| tinyrdm | main_web.go::main | main_web.go:19 | web build (//go:build web): Gin server on PORT, default 8088 |
| frontend | frontend/src/main.js::setupApp | frontend/src/main.js:18 | Vue application, loaded by frontend/index.html |
| tinyrdm | docker/entrypoint.sh | docker/entrypoint.sh:8 | image entrypoint: nginx in the background, then the Go server |

### page

| module | path | at | template | note |
| --- | --- | --- | --- | --- |
| frontend | / | frontend/index.html:12 | frontend/index.html | single page; the Data Browser, Server and Log views switch on tabStore.nav, dialogs on the dialog store, and the Login page replaces the app in the web build when the server asks for a login |

### event

| name | module | direction | at | emitted_at |
| --- | --- | --- | --- | --- |
| cmd:input:<server> | tinyrdm | frontend to backend | backend/services/cli_service.go:124 | frontend/src/components/content_value/ContentCli.vue:589 |
| cmd:output:<server> | frontend | backend to frontend | frontend/src/components/content_value/ContentCli.vue:97 | backend/services/cli_service.go:79 |
| monitor:<time> | frontend | backend to frontend | frontend/src/components/content_value/ContentMonitor.vue:73 | backend/services/monitor_service.go:116 |
| sub:<time> | frontend | backend to frontend | frontend/src/components/content_value/ContentPubsub.vue:158 | backend/services/pubsub_service.go:140 |
| window_changed | frontend | backend to frontend | frontend/src/AppContent.vue:109 | backend/services/system_service.go:168 |
| export:stop:<path> | tinyrdm | frontend to backend | backend/services/browser_service.go:2422 |  |
| rdm:unauthorized | tinyrdm | frontend window event | frontend/src/utils/api.js:16 |  |

### route

| module | method | path | handler | at | public | middleware | literal |
| --- | --- | --- | --- | --- | --- | --- | --- |
| tinyrdm | POST | /api/auth/login | backend/api/auth.go::handleLogin | backend/api/auth.go:235 | yes |  |  |
| tinyrdm | POST | /api/auth/logout | backend/api/auth.go::handleLogout | backend/api/auth.go:236 | yes |  |  |
| tinyrdm | GET | /api/auth/status | backend/api/auth.go::handleAuthStatus | backend/api/auth.go:237 | yes |  |  |
| tinyrdm | GET | /api/preferences/version | backend/api/router.go:58 | backend/api/router.go:58 | yes |  |  |
| tinyrdm | GET | /ws | backend/api/websocket_hub.go::HandleWebSocket | backend/api/router.go:63 |  | backend/api/router.go::wsAuthCheck |  |
| tinyrdm | GET | /api/connection/list | backend/api/connection_api.go:18 | backend/api/connection_api.go:18 |  |  | /list |
| tinyrdm | GET | /api/connection/get | backend/api/connection_api.go:22 | backend/api/connection_api.go:22 |  |  | /get |
| tinyrdm | POST | /api/connection/save | backend/api/connection_api.go:27 | backend/api/connection_api.go:27 |  |  | /save |
| tinyrdm | POST | /api/connection/save-sorted | backend/api/connection_api.go:39 | backend/api/connection_api.go:39 |  |  | /save-sorted |
| tinyrdm | POST | /api/connection/test | backend/api/connection_api.go:50 | backend/api/connection_api.go:50 |  |  | /test |
| tinyrdm | DELETE | /api/connection/delete | backend/api/connection_api.go:59 | backend/api/connection_api.go:59 |  |  | /delete |
| tinyrdm | POST | /api/connection/group/create | backend/api/connection_api.go:64 | backend/api/connection_api.go:64 |  |  | /group/create |
| tinyrdm | POST | /api/connection/group/rename | backend/api/connection_api.go:75 | backend/api/connection_api.go:75 |  |  | /group/rename |
| tinyrdm | DELETE | /api/connection/group/delete | backend/api/connection_api.go:87 | backend/api/connection_api.go:87 |  |  | /group/delete |
| tinyrdm | POST | /api/connection/save-last-db | backend/api/connection_api.go:93 | backend/api/connection_api.go:93 |  |  | /save-last-db |
| tinyrdm | POST | /api/connection/save-refresh-interval | backend/api/connection_api.go:105 | backend/api/connection_api.go:105 |  |  | /save-refresh-interval |
| tinyrdm | POST | /api/connection/export | backend/api/connection_api.go:117 | backend/api/connection_api.go:117 |  |  | /export |
| tinyrdm | POST | /api/connection/import | backend/api/connection_api.go:121 | backend/api/connection_api.go:121 |  |  | /import |
| tinyrdm | GET | /api/connection/export-download | backend/api/connection_api.go:126 | backend/api/connection_api.go:126 |  |  | /export-download |
| tinyrdm | POST | /api/connection/import-upload | backend/api/connection_api.go:139 | backend/api/connection_api.go:139 |  |  | /import-upload |
| tinyrdm | POST | /api/connection/list-sentinel-masters | backend/api/connection_api.go:162 | backend/api/connection_api.go:162 |  |  | /list-sentinel-masters |
| tinyrdm | POST | /api/connection/parse-url | backend/api/connection_api.go:171 | backend/api/connection_api.go:171 |  |  | /parse-url |
| tinyrdm | POST | /api/browser/open-connection | backend/api/browser_api.go:16 | backend/api/browser_api.go:16 |  |  | /open-connection |
| tinyrdm | POST | /api/browser/close-connection | backend/api/browser_api.go:27 | backend/api/browser_api.go:27 |  |  | /close-connection |
| tinyrdm | POST | /api/browser/open-database | backend/api/browser_api.go:38 | backend/api/browser_api.go:38 |  |  | /open-database |
| tinyrdm | POST | /api/browser/server-info | backend/api/browser_api.go:50 | backend/api/browser_api.go:50 |  |  | /server-info |
| tinyrdm | POST | /api/browser/load-next-keys | backend/api/browser_api.go:61 | backend/api/browser_api.go:61 |  |  | /load-next-keys |
| tinyrdm | POST | /api/browser/load-next-all-keys | backend/api/browser_api.go:76 | backend/api/browser_api.go:76 |  |  | /load-next-all-keys |
| tinyrdm | POST | /api/browser/load-all-keys | backend/api/browser_api.go:91 | backend/api/browser_api.go:91 |  |  | /load-all-keys |
| tinyrdm | POST | /api/browser/get-key-type | backend/api/browser_api.go:106 | backend/api/browser_api.go:106 |  |  | /get-key-type |
| tinyrdm | POST | /api/browser/get-key-summary | backend/api/browser_api.go:115 | backend/api/browser_api.go:115 |  |  | /get-key-summary |
| tinyrdm | POST | /api/browser/get-key-detail | backend/api/browser_api.go:124 | backend/api/browser_api.go:124 |  |  | /get-key-detail |
| tinyrdm | POST | /api/browser/convert-value | backend/api/browser_api.go:133 | backend/api/browser_api.go:133 |  |  | /convert-value |
| tinyrdm | POST | /api/browser/set-key-value | backend/api/browser_api.go:146 | backend/api/browser_api.go:146 |  |  | /set-key-value |
| tinyrdm | POST | /api/browser/get-hash-value | backend/api/browser_api.go:155 | backend/api/browser_api.go:155 |  |  | /get-hash-value |
| tinyrdm | POST | /api/browser/set-hash-value | backend/api/browser_api.go:164 | backend/api/browser_api.go:164 |  |  | /set-hash-value |
| tinyrdm | POST | /api/browser/add-hash-field | backend/api/browser_api.go:173 | backend/api/browser_api.go:173 |  |  | /add-hash-field |
| tinyrdm | POST | /api/browser/add-list-item | backend/api/browser_api.go:188 | backend/api/browser_api.go:188 |  |  | /add-list-item |
| tinyrdm | POST | /api/browser/set-list-item | backend/api/browser_api.go:203 | backend/api/browser_api.go:203 |  |  | /set-list-item |
| tinyrdm | POST | /api/browser/set-set-item | backend/api/browser_api.go:212 | backend/api/browser_api.go:212 |  |  | /set-set-item |
| tinyrdm | POST | /api/browser/update-set-item | backend/api/browser_api.go:227 | backend/api/browser_api.go:227 |  |  | /update-set-item |
| tinyrdm | POST | /api/browser/update-zset-value | backend/api/browser_api.go:236 | backend/api/browser_api.go:236 |  |  | /update-zset-value |
| tinyrdm | POST | /api/browser/add-zset-value | backend/api/browser_api.go:245 | backend/api/browser_api.go:245 |  |  | /add-zset-value |
| tinyrdm | POST | /api/browser/add-stream-value | backend/api/browser_api.go:260 | backend/api/browser_api.go:260 |  |  | /add-stream-value |
| tinyrdm | POST | /api/browser/remove-stream-values | backend/api/browser_api.go:275 | backend/api/browser_api.go:275 |  |  | /remove-stream-values |
| tinyrdm | POST | /api/browser/set-key-ttl | backend/api/browser_api.go:289 | backend/api/browser_api.go:289 |  |  | /set-key-ttl |
| tinyrdm | POST | /api/browser/batch-set-ttl | backend/api/browser_api.go:303 | backend/api/browser_api.go:303 |  |  | /batch-set-ttl |
| tinyrdm | POST | /api/browser/delete-key | backend/api/browser_api.go:318 | backend/api/browser_api.go:318 |  |  | /delete-key |
| tinyrdm | POST | /api/browser/delete-keys | backend/api/browser_api.go:332 | backend/api/browser_api.go:332 |  |  | /delete-keys |
| tinyrdm | POST | /api/browser/delete-keys-by-pattern | backend/api/browser_api.go:346 | backend/api/browser_api.go:346 |  |  | /delete-keys-by-pattern |
| tinyrdm | POST | /api/browser/rename-key | backend/api/browser_api.go:359 | backend/api/browser_api.go:359 |  |  | /rename-key |
| tinyrdm | POST | /api/browser/export-key | backend/api/browser_api.go:373 | backend/api/browser_api.go:373 |  |  | /export-key |
| tinyrdm | POST | /api/browser/import-csv | backend/api/browser_api.go:388 | backend/api/browser_api.go:388 |  |  | /import-csv |
| tinyrdm | POST | /api/browser/flush-db | backend/api/browser_api.go:403 | backend/api/browser_api.go:403 |  |  | /flush-db |
| tinyrdm | POST | /api/browser/get-slow-logs | backend/api/browser_api.go:416 | backend/api/browser_api.go:416 |  |  | /get-slow-logs |
| tinyrdm | POST | /api/browser/get-client-list | backend/api/browser_api.go:428 | backend/api/browser_api.go:428 |  |  | /get-client-list |
| tinyrdm | POST | /api/browser/get-cmd-history | backend/api/browser_api.go:439 | backend/api/browser_api.go:439 |  |  | /get-cmd-history |
| tinyrdm | POST | /api/browser/clean-cmd-history | backend/api/browser_api.go:454 | backend/api/browser_api.go:454 |  |  | /clean-cmd-history |
| tinyrdm | POST | /api/cli/start | backend/api/cli_api.go:16 | backend/api/cli_api.go:16 |  |  | /start |
| tinyrdm | POST | /api/cli/close | backend/api/cli_api.go:28 | backend/api/cli_api.go:28 |  |  | /close |
| tinyrdm | POST | /api/monitor/start | backend/api/monitor_api.go:16 | backend/api/monitor_api.go:16 |  |  | /start |
| tinyrdm | POST | /api/monitor/stop | backend/api/monitor_api.go:27 | backend/api/monitor_api.go:27 |  |  | /stop |
| tinyrdm | POST | /api/monitor/export-log | backend/api/monitor_api.go:38 | backend/api/monitor_api.go:38 |  |  | /export-log |
| tinyrdm | POST | /api/pubsub/publish | backend/api/pubsub_api.go:16 | backend/api/pubsub_api.go:16 |  |  | /publish |
| tinyrdm | POST | /api/pubsub/subscribe | backend/api/pubsub_api.go:29 | backend/api/pubsub_api.go:29 |  |  | /subscribe |
| tinyrdm | POST | /api/pubsub/unsubscribe | backend/api/pubsub_api.go:40 | backend/api/pubsub_api.go:40 |  |  | /unsubscribe |
| tinyrdm | GET | /api/preferences/get | backend/api/preferences_api.go:16 | backend/api/preferences_api.go:16 |  |  | /get |
| tinyrdm | POST | /api/preferences/set | backend/api/preferences_api.go:20 | backend/api/preferences_api.go:20 |  |  | /set |
| tinyrdm | POST | /api/preferences/update | backend/api/preferences_api.go:29 | backend/api/preferences_api.go:29 |  |  | /update |
| tinyrdm | POST | /api/preferences/restore | backend/api/preferences_api.go:38 | backend/api/preferences_api.go:38 |  |  | /restore |
| tinyrdm | GET | /api/preferences/font-list | backend/api/preferences_api.go:42 | backend/api/preferences_api.go:42 |  |  | /font-list |
| tinyrdm | GET | /api/preferences/buildin-decoder | backend/api/preferences_api.go:46 | backend/api/preferences_api.go:46 |  |  | /buildin-decoder |
| tinyrdm | GET | /api/preferences/check-update | backend/api/preferences_api.go:50 | backend/api/preferences_api.go:50 |  |  | /check-update |
| tinyrdm | GET | /api/system/info | backend/api/system_api.go:51 | backend/api/system_api.go:51 |  |  | /info |
| tinyrdm | POST | /api/system/select-file | backend/api/system_api.go:56 | backend/api/system_api.go:56 |  |  | /select-file |
| tinyrdm | GET | /api/system/download | backend/api/system_api.go:82 | backend/api/system_api.go:82 |  |  | /download |
| tinyrdm | INVOKE | services.connectionService.Start | backend/services/connection_service.go::Start | backend/services/connection_service.go:56 |  |  | Start |
| tinyrdm | INVOKE | services.connectionService.ListSentinelMasters | backend/services/connection_service.go::ListSentinelMasters | backend/services/connection_service.go:329 |  |  | ListSentinelMasters |
| tinyrdm | INVOKE | services.connectionService.TestConnection | backend/services/connection_service.go::TestConnection | backend/services/connection_service.go:362 |  |  | TestConnection |
| tinyrdm | INVOKE | services.connectionService.ListConnection | backend/services/connection_service.go::ListConnection | backend/services/connection_service.go:379 |  |  | ListConnection |
| tinyrdm | INVOKE | services.connectionService.GetConnection | backend/services/connection_service.go::GetConnection | backend/services/connection_service.go:390 |  |  | GetConnection |
| tinyrdm | INVOKE | services.connectionService.SaveConnection | backend/services/connection_service.go::SaveConnection | backend/services/connection_service.go:398 |  |  | SaveConnection |
| tinyrdm | INVOKE | services.connectionService.DeleteConnection | backend/services/connection_service.go::DeleteConnection | backend/services/connection_service.go:419 |  |  | DeleteConnection |
| tinyrdm | INVOKE | services.connectionService.SaveSortedConnection | backend/services/connection_service.go::SaveSortedConnection | backend/services/connection_service.go:430 |  |  | SaveSortedConnection |
| tinyrdm | INVOKE | services.connectionService.CreateGroup | backend/services/connection_service.go::CreateGroup | backend/services/connection_service.go:441 |  |  | CreateGroup |
| tinyrdm | INVOKE | services.connectionService.RenameGroup | backend/services/connection_service.go::RenameGroup | backend/services/connection_service.go:452 |  |  | RenameGroup |
| tinyrdm | INVOKE | services.connectionService.DeleteGroup | backend/services/connection_service.go::DeleteGroup | backend/services/connection_service.go:463 |  |  | DeleteGroup |
| tinyrdm | INVOKE | services.connectionService.SaveLastDB | backend/services/connection_service.go::SaveLastDB | backend/services/connection_service.go:474 |  |  | SaveLastDB |
| tinyrdm | INVOKE | services.connectionService.SaveRefreshInterval | backend/services/connection_service.go::SaveRefreshInterval | backend/services/connection_service.go:493 |  |  | SaveRefreshInterval |
| tinyrdm | INVOKE | services.connectionService.ExportConnections | backend/services/connection_service.go::ExportConnections | backend/services/connection_service.go:511 |  |  | ExportConnections |
| tinyrdm | INVOKE | services.connectionService.ImportConnections | backend/services/connection_service.go::ImportConnections | backend/services/connection_service.go:570 |  |  | ImportConnections |
| tinyrdm | INVOKE | services.connectionService.ParseConnectURL | backend/services/connection_service.go::ParseConnectURL | backend/services/connection_service.go:623 |  |  | ParseConnectURL |
| tinyrdm | INVOKE | services.browserService.Start | backend/services/browser_service.go::Start | backend/services/browser_service.go:80 |  |  | Start |
| tinyrdm | INVOKE | services.browserService.Stop | backend/services/browser_service.go::Stop | backend/services/browser_service.go:84 |  |  | Stop |
| tinyrdm | INVOKE | services.browserService.OpenConnection | backend/services/browser_service.go::OpenConnection | backend/services/browser_service.go:97 |  |  | OpenConnection |
| tinyrdm | INVOKE | services.browserService.CloseConnection | backend/services/browser_service.go::CloseConnection | backend/services/browser_service.go:250 |  |  | CloseConnection |
| tinyrdm | INVOKE | services.browserService.ServerInfo | backend/services/browser_service.go::ServerInfo | backend/services/browser_service.go:436 |  |  | ServerInfo |
| tinyrdm | INVOKE | services.browserService.OpenDatabase | backend/services/browser_service.go::OpenDatabase | backend/services/browser_service.go:458 |  |  | OpenDatabase |
| tinyrdm | INVOKE | services.browserService.LoadNextKeys | backend/services/browser_service.go::LoadNextKeys | backend/services/browser_service.go:564 |  |  | LoadNextKeys |
| tinyrdm | INVOKE | services.browserService.LoadNextAllKeys | backend/services/browser_service.go::LoadNextAllKeys | backend/services/browser_service.go:609 |  |  | LoadNextAllKeys |
| tinyrdm | INVOKE | services.browserService.LoadAllKeys | backend/services/browser_service.go::LoadAllKeys | backend/services/browser_service.go:649 |  |  | LoadAllKeys |
| tinyrdm | INVOKE | services.browserService.GetKeyType | backend/services/browser_service.go::GetKeyType | backend/services/browser_service.go:678 |  |  | GetKeyType |
| tinyrdm | INVOKE | services.browserService.GetKeySummary | backend/services/browser_service.go::GetKeySummary | backend/services/browser_service.go:713 |  |  | GetKeySummary |
| tinyrdm | INVOKE | services.browserService.GetKeyDetail | backend/services/browser_service.go::GetKeyDetail | backend/services/browser_service.go:787 |  |  | GetKeyDetail |
| tinyrdm | INVOKE | services.browserService.ConvertValue | backend/services/browser_service.go::ConvertValue | backend/services/browser_service.go:1237 |  |  | ConvertValue |
| tinyrdm | INVOKE | services.browserService.SetKeyValue | backend/services/browser_service.go::SetKeyValue | backend/services/browser_service.go:1251 |  |  | SetKeyValue |
| tinyrdm | INVOKE | services.browserService.GetHashValue | backend/services/browser_service.go::GetHashValue | backend/services/browser_service.go:1393 |  |  | GetHashValue |
| tinyrdm | INVOKE | services.browserService.SetHashValue | backend/services/browser_service.go::SetHashValue | backend/services/browser_service.go:1432 |  |  | SetHashValue |
| tinyrdm | INVOKE | services.browserService.AddHashField | backend/services/browser_service.go::AddHashField | backend/services/browser_service.go:1526 |  |  | AddHashField |
| tinyrdm | INVOKE | services.browserService.AddListItem | backend/services/browser_service.go::AddListItem | backend/services/browser_service.go:1589 |  |  | AddListItem |
| tinyrdm | INVOKE | services.browserService.SetListItem | backend/services/browser_service.go::SetListItem | backend/services/browser_service.go:1637 |  |  | SetListItem |
| tinyrdm | INVOKE | services.browserService.SetSetItem | backend/services/browser_service.go::SetSetItem | backend/services/browser_service.go:1701 |  |  | SetSetItem |
| tinyrdm | INVOKE | services.browserService.UpdateSetItem | backend/services/browser_service.go::UpdateSetItem | backend/services/browser_service.go:1749 |  |  | UpdateSetItem |
| tinyrdm | INVOKE | services.browserService.UpdateZSetValue | backend/services/browser_service.go::UpdateZSetValue | backend/services/browser_service.go:1804 |  |  | UpdateZSetValue |
| tinyrdm | INVOKE | services.browserService.AddZSetValue | backend/services/browser_service.go::AddZSetValue | backend/services/browser_service.go:1909 |  |  | AddZSetValue |
| tinyrdm | INVOKE | services.browserService.AddStreamValue | backend/services/browser_service.go::AddStreamValue | backend/services/browser_service.go:1967 |  |  | AddStreamValue |
| tinyrdm | INVOKE | services.browserService.RemoveStreamValues | backend/services/browser_service.go::RemoveStreamValues | backend/services/browser_service.go:2010 |  |  | RemoveStreamValues |
| tinyrdm | INVOKE | services.browserService.SetKeyTTL | backend/services/browser_service.go::SetKeyTTL | backend/services/browser_service.go:2037 |  |  | SetKeyTTL |
| tinyrdm | INVOKE | services.browserService.BatchSetTTL | backend/services/browser_service.go::BatchSetTTL | backend/services/browser_service.go:2064 |  |  | BatchSetTTL |
| tinyrdm | INVOKE | services.browserService.DeleteKey | backend/services/browser_service.go::DeleteKey | backend/services/browser_service.go:2145 |  |  | DeleteKey |
| tinyrdm | INVOKE | services.browserService.DeleteOneKey | backend/services/browser_service.go::DeleteOneKey | backend/services/browser_service.go:2236 |  |  | DeleteOneKey |
| tinyrdm | INVOKE | services.browserService.DeleteKeys | backend/services/browser_service.go::DeleteKeys | backend/services/browser_service.go:2264 |  |  | DeleteKeys |
| tinyrdm | INVOKE | services.browserService.DeleteKeysByPattern | backend/services/browser_service.go::DeleteKeysByPattern | backend/services/browser_service.go:2332 |  |  | DeleteKeysByPattern |
| tinyrdm | INVOKE | services.browserService.ExportKey | backend/services/browser_service.go::ExportKey | backend/services/browser_service.go:2402 |  |  | ExportKey |
| tinyrdm | INVOKE | services.browserService.ImportCSV | backend/services/browser_service.go::ImportCSV | backend/services/browser_service.go:2477 |  |  | ImportCSV |
| tinyrdm | INVOKE | services.browserService.FlushDB | backend/services/browser_service.go::FlushDB | backend/services/browser_service.go:2587 |  |  | FlushDB |
| tinyrdm | INVOKE | services.browserService.RenameKey | backend/services/browser_service.go::RenameKey | backend/services/browser_service.go:2635 |  |  | RenameKey |
| tinyrdm | INVOKE | services.browserService.GetCmdHistory | backend/services/browser_service.go::GetCmdHistory | backend/services/browser_service.go:2658 |  |  | GetCmdHistory |
| tinyrdm | INVOKE | services.browserService.CleanCmdHistory | backend/services/browser_service.go::CleanCmdHistory | backend/services/browser_service.go:2681 |  |  | CleanCmdHistory |
| tinyrdm | INVOKE | services.browserService.GetSlowLogs | backend/services/browser_service.go::GetSlowLogs | backend/services/browser_service.go:2688 |  |  | GetSlowLogs |
| tinyrdm | INVOKE | services.browserService.GetClientList | backend/services/browser_service.go::GetClientList | backend/services/browser_service.go:2747 |  |  | GetClientList |
| tinyrdm | INVOKE | services.cliService.Start | backend/services/cli_service.go::Start | backend/services/cli_service.go:109 |  |  | Start |
| tinyrdm | INVOKE | services.cliService.StartCli | backend/services/cli_service.go::StartCli | backend/services/cli_service.go:114 |  |  | StartCli |
| tinyrdm | INVOKE | services.cliService.CloseCli | backend/services/cli_service.go::CloseCli | backend/services/cli_service.go:141 |  |  | CloseCli |
| tinyrdm | INVOKE | services.cliService.CloseAll | backend/services/cli_service.go::CloseAll | backend/services/cli_service.go:156 |  |  | CloseAll |
| tinyrdm | INVOKE | services.monitorService.Start | backend/services/monitor_service.go::Start | backend/services/monitor_service.go:74 |  |  | Start |
| tinyrdm | INVOKE | services.monitorService.StartMonitor | backend/services/monitor_service.go::StartMonitor | backend/services/monitor_service.go:79 |  |  | StartMonitor |
| tinyrdm | INVOKE | services.monitorService.StopMonitor | backend/services/monitor_service.go::StopMonitor | backend/services/monitor_service.go:141 |  |  | StopMonitor |
| tinyrdm | INVOKE | services.monitorService.StopAll | backend/services/monitor_service.go::StopAll | backend/services/monitor_service.go:160 |  |  | StopAll |
| tinyrdm | INVOKE | services.monitorService.ExportLog | backend/services/monitor_service.go::ExportLog | backend/services/monitor_service.go:170 |  |  | ExportLog |
| tinyrdm | INVOKE | services.pubsubService.Start | backend/services/pubsub_service.go::Start | backend/services/pubsub_service.go:72 |  |  | Start |
| tinyrdm | INVOKE | services.pubsubService.Publish | backend/services/pubsub_service.go::Publish | backend/services/pubsub_service.go:77 |  |  | Publish |
| tinyrdm | INVOKE | services.pubsubService.StartSubscribe | backend/services/pubsub_service.go::StartSubscribe | backend/services/pubsub_service.go:101 |  |  | StartSubscribe |
| tinyrdm | INVOKE | services.pubsubService.StopSubscribe | backend/services/pubsub_service.go::StopSubscribe | backend/services/pubsub_service.go:163 |  |  | StopSubscribe |
| tinyrdm | INVOKE | services.pubsubService.StopAll | backend/services/pubsub_service.go::StopAll | backend/services/pubsub_service.go:182 |  |  | StopAll |
| tinyrdm | INVOKE | services.preferencesService.GetPreferences | backend/services/preferences_service.go::GetPreferences | backend/services/preferences_service.go:41 |  |  | GetPreferences |
| tinyrdm | INVOKE | services.preferencesService.SetPreferences | backend/services/preferences_service.go::SetPreferences | backend/services/preferences_service.go:47 |  |  | SetPreferences |
| tinyrdm | INVOKE | services.preferencesService.UpdatePreferences | backend/services/preferences_service.go::UpdatePreferences | backend/services/preferences_service.go:59 |  |  | UpdatePreferences |
| tinyrdm | INVOKE | services.preferencesService.RestorePreferences | backend/services/preferences_service.go::RestorePreferences | backend/services/preferences_service.go:69 |  |  | RestorePreferences |
| tinyrdm | INVOKE | services.preferencesService.GetFontList | backend/services/preferences_service.go::GetFontList | backend/services/preferences_service.go:83 |  |  | GetFontList |
| tinyrdm | INVOKE | services.preferencesService.GetBuildInDecoder | backend/services/preferences_service.go::GetBuildInDecoder | backend/services/preferences_service.go:105 |  |  | GetBuildInDecoder |
| tinyrdm | INVOKE | services.preferencesService.GetLanguage | backend/services/preferences_service.go::GetLanguage | backend/services/preferences_service.go:119 |  |  | GetLanguage |
| tinyrdm | INVOKE | services.preferencesService.SetAppVersion | backend/services/preferences_service.go::SetAppVersion | backend/services/preferences_service.go:124 |  |  | SetAppVersion |
| tinyrdm | INVOKE | services.preferencesService.GetAppVersion | backend/services/preferences_service.go::GetAppVersion | backend/services/preferences_service.go:132 |  |  | GetAppVersion |
| tinyrdm | INVOKE | services.preferencesService.SaveWindowSize | backend/services/preferences_service.go::SaveWindowSize | backend/services/preferences_service.go:140 |  |  | SaveWindowSize |
| tinyrdm | INVOKE | services.preferencesService.GetWindowSize | backend/services/preferences_service.go::GetWindowSize | backend/services/preferences_service.go:155 |  |  | GetWindowSize |
| tinyrdm | INVOKE | services.preferencesService.GetWindowPosition | backend/services/preferences_service.go::GetWindowPosition | backend/services/preferences_service.go:167 |  |  | GetWindowPosition |
| tinyrdm | INVOKE | services.preferencesService.SaveWindowPosition | backend/services/preferences_service.go::SaveWindowPosition | backend/services/preferences_service.go:190 |  |  | SaveWindowPosition |
| tinyrdm | INVOKE | services.preferencesService.GetScanSize | backend/services/preferences_service.go::GetScanSize | backend/services/preferences_service.go:199 |  |  | GetScanSize |
| tinyrdm | INVOKE | services.preferencesService.GetDecoder | backend/services/preferences_service.go::GetDecoder | backend/services/preferences_service.go:208 |  |  | GetDecoder |
| tinyrdm | INVOKE | services.preferencesService.CheckForUpdate | backend/services/preferences_service.go::CheckForUpdate | backend/services/preferences_service.go:240 |  |  | CheckForUpdate |
| tinyrdm | INVOKE | services.preferencesService.UpdateEnv | backend/services/preferences_service.go::UpdateEnv | backend/services/preferences_service.go:269 |  |  | UpdateEnv |
| tinyrdm | INVOKE | services.systemService.Start | backend/services/system_service.go::Start | backend/services/system_service.go:35 |  |  | Start |
| tinyrdm | INVOKE | services.systemService.Info | backend/services/system_service.go::Info | backend/services/system_service.go:56 |  |  | Info |
| tinyrdm | INVOKE | services.systemService.SelectFile | backend/services/system_service.go::SelectFile | backend/services/system_service.go:71 |  |  | SelectFile |
| tinyrdm | INVOKE | services.systemService.SaveFile | backend/services/system_service.go::SaveFile | backend/services/system_service.go:98 |  |  | SaveFile |

## 10. Routes and their callers

| module | method | path | caller | handler | through |
| --- | --- | --- | --- | --- | --- |
| tinyrdm | POST | /api/auth/login | frontend/src/components/LoginPage.vue:131 | backend/api/auth.go::handleLogin | frontend/src/utils/api.js:461 |
| tinyrdm | POST | /api/auth/logout | frontend/src/components/sidebar/Ribbon.vue:144 | backend/api/auth.go::handleLogout | frontend/src/utils/api.js:465 |
| tinyrdm | GET | /api/auth/status | frontend/src/App.vue:44 | backend/api/auth.go::handleAuthStatus |  |
| tinyrdm | GET | /ws | frontend/src/utils/websocket.js:29 | backend/api/websocket_hub.go::HandleWebSocket |  |
| tinyrdm | GET | /api/preferences/version | frontend/src/stores/preferences.js:371 | backend/api/router.go:58 | frontend/src/utils/api.js:402 |
| tinyrdm | GET | /api/connection/list | frontend/src/stores/connections.js:73 | backend/api/connection_api.go:18 | frontend/src/utils/api.js:47 |
| tinyrdm | GET | /api/connection/get | frontend/src/stores/connections.js:133 | backend/api/connection_api.go:22 | frontend/src/utils/api.js:51 |
| tinyrdm | POST | /api/connection/save | frontend/src/stores/connections.js:260 | backend/api/connection_api.go:27 | frontend/src/utils/api.js:55 |
| tinyrdm | POST | /api/connection/save-sorted | frontend/src/stores/connections.js:294 | backend/api/connection_api.go:39 | frontend/src/utils/api.js:59 |
| tinyrdm | POST | /api/connection/test | frontend/src/components/dialogs/ConnectionDialog.vue:281 | backend/api/connection_api.go:50 | frontend/src/utils/api.js:63 |
| tinyrdm | DELETE | /api/connection/delete | frontend/src/stores/connections.js:306 | backend/api/connection_api.go:59 | frontend/src/utils/api.js:67 |
| tinyrdm | POST | /api/connection/group/create | frontend/src/stores/connections.js:320 | backend/api/connection_api.go:64 | frontend/src/utils/api.js:71 |
| tinyrdm | POST | /api/connection/group/rename | frontend/src/stores/connections.js:338 | backend/api/connection_api.go:75 | frontend/src/utils/api.js:75 |
| tinyrdm | DELETE | /api/connection/group/delete | frontend/src/stores/connections.js:353 | backend/api/connection_api.go:87 | frontend/src/utils/api.js:79 |
| tinyrdm | POST | /api/connection/save-last-db | frontend/src/stores/connections.js:368 | backend/api/connection_api.go:93 | frontend/src/utils/api.js:83 |
| tinyrdm | POST | /api/connection/save-refresh-interval | frontend/src/stores/connections.js:414 | backend/api/connection_api.go:105 | frontend/src/utils/api.js:87 |
| tinyrdm | GET | /api/connection/export-download | frontend/src/stores/connections.js:430 | backend/api/connection_api.go:126 | frontend/src/utils/api.js:93 |
| tinyrdm | POST | /api/connection/import-upload | frontend/src/stores/connections.js:446 | backend/api/connection_api.go:139 | frontend/src/utils/api.js:130 |
| tinyrdm | POST | /api/connection/list-sentinel-masters | frontend/src/components/dialogs/ConnectionDialog.vue:116 | backend/api/connection_api.go:162 | frontend/src/utils/api.js:159 |
| tinyrdm | POST | /api/connection/parse-url | frontend/src/stores/connections.js:467 | backend/api/connection_api.go:171 | frontend/src/utils/api.js:155 |
| tinyrdm | POST | /api/browser/open-connection | frontend/src/stores/browser.js:246 | backend/api/browser_api.go:16 | frontend/src/utils/api.js:165 |
| tinyrdm | POST | /api/browser/close-connection | frontend/src/stores/browser.js:292 | backend/api/browser_api.go:27 | frontend/src/utils/api.js:169 |
| tinyrdm | POST | /api/browser/open-database | frontend/src/stores/browser.js:311 | backend/api/browser_api.go:38 | frontend/src/utils/api.js:173 |
| tinyrdm | POST | /api/browser/server-info | frontend/src/stores/browser.js:367 | backend/api/browser_api.go:50 | frontend/src/utils/api.js:177 |
| tinyrdm | POST | /api/browser/load-next-keys | frontend/src/stores/browser.js:613 | backend/api/browser_api.go:61 | frontend/src/utils/api.js:181 |
| tinyrdm | POST | /api/browser/load-next-all-keys | frontend/src/stores/browser.js:616 | backend/api/browser_api.go:76 | frontend/src/utils/api.js:185 |
| tinyrdm | POST | /api/browser/load-all-keys | frontend/src/stores/browser.js:619 | backend/api/browser_api.go:91 | frontend/src/utils/api.js:189 |
| tinyrdm | POST | /api/browser/get-key-type | frontend/src/stores/browser.js:466 | backend/api/browser_api.go:106 | frontend/src/utils/api.js:193 |
| tinyrdm | POST | /api/browser/get-key-summary | frontend/src/stores/browser.js:396 | backend/api/browser_api.go:115 | frontend/src/utils/api.js:197 |
| tinyrdm | POST | /api/browser/get-key-detail | frontend/src/stores/browser.js:538 | backend/api/browser_api.go:124 | frontend/src/utils/api.js:201 |
| tinyrdm | POST | /api/browser/convert-value | frontend/src/stores/browser.js:589 | backend/api/browser_api.go:133 | frontend/src/utils/api.js:205 |
| tinyrdm | POST | /api/browser/set-key-value | frontend/src/stores/browser.js:847 | backend/api/browser_api.go:146 | frontend/src/utils/api.js:209 |
| tinyrdm | POST | /api/browser/get-hash-value | frontend/src/stores/browser.js:1027 | backend/api/browser_api.go:155 | frontend/src/utils/api.js:213 |
| tinyrdm | POST | /api/browser/set-hash-value | frontend/src/stores/browser.js:925 | backend/api/browser_api.go:164 | frontend/src/utils/api.js:217 |
| tinyrdm | POST | /api/browser/add-hash-field | frontend/src/stores/browser.js:990 | backend/api/browser_api.go:173 | frontend/src/utils/api.js:221 |
| tinyrdm | POST | /api/browser/add-list-item | frontend/src/stores/browser.js:1084 | backend/api/browser_api.go:188 | frontend/src/utils/api.js:225 |
| tinyrdm | POST | /api/browser/set-list-item | frontend/src/stores/browser.js:1181 | backend/api/browser_api.go:203 | frontend/src/utils/api.js:229 |
| tinyrdm | POST | /api/browser/set-set-item | frontend/src/stores/browser.js:1284 | backend/api/browser_api.go:212 | frontend/src/utils/api.js:233 |
| tinyrdm | POST | /api/browser/update-set-item | frontend/src/stores/browser.js:1333 | backend/api/browser_api.go:227 | frontend/src/utils/api.js:237 |
| tinyrdm | POST | /api/browser/update-zset-value | frontend/src/stores/browser.js:1471 | backend/api/browser_api.go:236 | frontend/src/utils/api.js:241 |
| tinyrdm | POST | /api/browser/add-zset-value | frontend/src/stores/browser.js:1415 | backend/api/browser_api.go:245 | frontend/src/utils/api.js:245 |
| tinyrdm | POST | /api/browser/add-stream-value | frontend/src/stores/browser.js:1560 | backend/api/browser_api.go:260 | frontend/src/utils/api.js:249 |
| tinyrdm | POST | /api/browser/remove-stream-values | frontend/src/stores/browser.js:1602 | backend/api/browser_api.go:275 | frontend/src/utils/api.js:253 |
| tinyrdm | POST | /api/browser/set-key-ttl | frontend/src/stores/browser.js:1631 | backend/api/browser_api.go:289 | frontend/src/utils/api.js:257 |
| tinyrdm | POST | /api/browser/batch-set-ttl | frontend/src/stores/browser.js:1672 | backend/api/browser_api.go:303 | frontend/src/utils/api.js:261 |
| tinyrdm | POST | /api/browser/delete-key | frontend/src/stores/browser.js:1712 | backend/api/browser_api.go:318 | frontend/src/utils/api.js:265 |
| tinyrdm | POST | /api/browser/delete-keys | frontend/src/stores/browser.js:1754 | backend/api/browser_api.go:332 | frontend/src/utils/api.js:269 |
| tinyrdm | POST | /api/browser/delete-keys-by-pattern | frontend/src/stores/browser.js:1814 | backend/api/browser_api.go:346 | frontend/src/utils/api.js:273 |
| tinyrdm | POST | /api/browser/rename-key | frontend/src/stores/browser.js:2010 | backend/api/browser_api.go:359 | frontend/src/utils/api.js:277 |
| tinyrdm | POST | /api/browser/export-key | frontend/src/stores/browser.js:1887 | backend/api/browser_api.go:373 | frontend/src/utils/api.js:281 |
| tinyrdm | POST | /api/browser/import-csv | frontend/src/stores/browser.js:1947 | backend/api/browser_api.go:388 | frontend/src/utils/api.js:285 |
| tinyrdm | POST | /api/browser/flush-db | frontend/src/stores/browser.js:1979 | backend/api/browser_api.go:403 | frontend/src/utils/api.js:289 |
| tinyrdm | POST | /api/browser/get-slow-logs | frontend/src/stores/browser.js:2085 | backend/api/browser_api.go:416 | frontend/src/utils/api.js:293 |
| tinyrdm | POST | /api/browser/get-client-list | frontend/src/stores/browser.js:2063 | backend/api/browser_api.go:428 | frontend/src/utils/api.js:297 |
| tinyrdm | POST | /api/browser/get-cmd-history | frontend/src/stores/browser.js:2036 | backend/api/browser_api.go:439 | frontend/src/utils/api.js:301 |
| tinyrdm | POST | /api/browser/clean-cmd-history | frontend/src/stores/browser.js:2050 | backend/api/browser_api.go:454 | frontend/src/utils/api.js:305 |
| tinyrdm | POST | /api/cli/start | frontend/src/components/content_value/ContentCli.vue:113 | backend/api/cli_api.go:16 | frontend/src/utils/api.js:311 |
| tinyrdm | POST | /api/cli/close | frontend/src/components/content_value/ContentCli.vue:112 | backend/api/cli_api.go:28 | frontend/src/utils/api.js:315 |
| tinyrdm | POST | /api/monitor/start | frontend/src/components/content_value/ContentMonitor.vue:67 | backend/api/monitor_api.go:16 | frontend/src/utils/api.js:321 |
| tinyrdm | POST | /api/monitor/stop | frontend/src/components/content_value/ContentMonitor.vue:85 | backend/api/monitor_api.go:27 | frontend/src/utils/api.js:325 |
| tinyrdm | POST | /api/monitor/export-log | frontend/src/components/content_value/ContentMonitor.vue:101 | backend/api/monitor_api.go:38 | frontend/src/utils/api.js:329 |
| tinyrdm | POST | /api/pubsub/publish | frontend/src/components/content_value/ContentPubsub.vue:193 | backend/api/pubsub_api.go:16 | frontend/src/utils/api.js:335 |
| tinyrdm | POST | /api/pubsub/subscribe | frontend/src/components/content_value/ContentPubsub.vue:152 | backend/api/pubsub_api.go:29 | frontend/src/utils/api.js:339 |
| tinyrdm | POST | /api/pubsub/unsubscribe | frontend/src/components/content_value/ContentPubsub.vue:170 | backend/api/pubsub_api.go:40 | frontend/src/utils/api.js:343 |
| tinyrdm | GET | /api/preferences/get | frontend/src/stores/preferences.js:311 | backend/api/preferences_api.go:16 | frontend/src/utils/api.js:349 |
| tinyrdm | POST | /api/preferences/set | frontend/src/stores/preferences.js:383 | backend/api/preferences_api.go:20 | frontend/src/utils/api.js:353 |
| tinyrdm | POST | /api/preferences/restore | frontend/src/stores/preferences.js:402 | backend/api/preferences_api.go:38 | frontend/src/utils/api.js:361 |
| tinyrdm | GET | /api/preferences/buildin-decoder | frontend/src/stores/preferences.js:357 | backend/api/preferences_api.go:46 | frontend/src/utils/api.js:398 |
| tinyrdm | GET | /api/preferences/check-update | frontend/src/stores/preferences.js:498 | backend/api/preferences_api.go:50 | frontend/src/utils/api.js:406 |
| tinyrdm | GET | /api/system/info | frontend/src/App.vue:108 | backend/api/system_api.go:51 | frontend/src/utils/api.js:413 |
| tinyrdm | POST | /api/system/select-file | frontend/src/components/common/FileOpenInput.vue:23 | backend/api/system_api.go:56 | frontend/src/utils/api.js:429 |
| tinyrdm | INVOKE | services.connectionService.ListSentinelMasters | frontend/src/components/dialogs/ConnectionDialog.vue:116 | backend/services/connection_service.go::ListSentinelMasters |  |
| tinyrdm | INVOKE | services.connectionService.TestConnection | frontend/src/components/dialogs/ConnectionDialog.vue:281 | backend/services/connection_service.go::TestConnection |  |
| tinyrdm | INVOKE | services.connectionService.ListConnection | frontend/src/stores/connections.js:73 | backend/services/connection_service.go::ListConnection |  |
| tinyrdm | INVOKE | services.connectionService.GetConnection | frontend/src/stores/connections.js:133 | backend/services/connection_service.go::GetConnection |  |
| tinyrdm | INVOKE | services.connectionService.SaveConnection | frontend/src/stores/connections.js:260 | backend/services/connection_service.go::SaveConnection |  |
| tinyrdm | INVOKE | services.connectionService.DeleteConnection | frontend/src/stores/connections.js:306 | backend/services/connection_service.go::DeleteConnection |  |
| tinyrdm | INVOKE | services.connectionService.SaveSortedConnection | frontend/src/stores/connections.js:294 | backend/services/connection_service.go::SaveSortedConnection |  |
| tinyrdm | INVOKE | services.connectionService.CreateGroup | frontend/src/stores/connections.js:320 | backend/services/connection_service.go::CreateGroup |  |
| tinyrdm | INVOKE | services.connectionService.RenameGroup | frontend/src/stores/connections.js:338 | backend/services/connection_service.go::RenameGroup |  |
| tinyrdm | INVOKE | services.connectionService.DeleteGroup | frontend/src/stores/connections.js:353 | backend/services/connection_service.go::DeleteGroup |  |
| tinyrdm | INVOKE | services.connectionService.SaveLastDB | frontend/src/stores/connections.js:368 | backend/services/connection_service.go::SaveLastDB |  |
| tinyrdm | INVOKE | services.connectionService.SaveRefreshInterval | frontend/src/stores/connections.js:414 | backend/services/connection_service.go::SaveRefreshInterval |  |
| tinyrdm | INVOKE | services.connectionService.ExportConnections | frontend/src/stores/connections.js:430 | backend/services/connection_service.go::ExportConnections |  |
| tinyrdm | INVOKE | services.connectionService.ImportConnections | frontend/src/stores/connections.js:446 | backend/services/connection_service.go::ImportConnections |  |
| tinyrdm | INVOKE | services.connectionService.ParseConnectURL | frontend/src/stores/connections.js:467 | backend/services/connection_service.go::ParseConnectURL |  |
| tinyrdm | INVOKE | services.browserService.OpenConnection | frontend/src/stores/browser.js:246 | backend/services/browser_service.go::OpenConnection |  |
| tinyrdm | INVOKE | services.browserService.CloseConnection | frontend/src/stores/browser.js:292 | backend/services/browser_service.go::CloseConnection |  |
| tinyrdm | INVOKE | services.browserService.ServerInfo | frontend/src/stores/browser.js:367 | backend/services/browser_service.go::ServerInfo |  |
| tinyrdm | INVOKE | services.browserService.OpenDatabase | frontend/src/stores/browser.js:311 | backend/services/browser_service.go::OpenDatabase |  |
| tinyrdm | INVOKE | services.browserService.LoadNextKeys | frontend/src/stores/browser.js:613 | backend/services/browser_service.go::LoadNextKeys |  |
| tinyrdm | INVOKE | services.browserService.LoadNextAllKeys | frontend/src/stores/browser.js:616 | backend/services/browser_service.go::LoadNextAllKeys |  |
| tinyrdm | INVOKE | services.browserService.LoadAllKeys | frontend/src/stores/browser.js:619 | backend/services/browser_service.go::LoadAllKeys |  |
| tinyrdm | INVOKE | services.browserService.GetKeyType | frontend/src/stores/browser.js:466 | backend/services/browser_service.go::GetKeyType |  |
| tinyrdm | INVOKE | services.browserService.GetKeySummary | frontend/src/stores/browser.js:396 | backend/services/browser_service.go::GetKeySummary |  |
| tinyrdm | INVOKE | services.browserService.GetKeyDetail | frontend/src/stores/browser.js:538 | backend/services/browser_service.go::GetKeyDetail |  |
| tinyrdm | INVOKE | services.browserService.ConvertValue | frontend/src/stores/browser.js:589 | backend/services/browser_service.go::ConvertValue |  |
| tinyrdm | INVOKE | services.browserService.SetKeyValue | frontend/src/stores/browser.js:847 | backend/services/browser_service.go::SetKeyValue |  |
| tinyrdm | INVOKE | services.browserService.GetHashValue | frontend/src/stores/browser.js:1027 | backend/services/browser_service.go::GetHashValue |  |
| tinyrdm | INVOKE | services.browserService.SetHashValue | frontend/src/stores/browser.js:925 | backend/services/browser_service.go::SetHashValue |  |
| tinyrdm | INVOKE | services.browserService.AddHashField | frontend/src/stores/browser.js:990 | backend/services/browser_service.go::AddHashField |  |
| tinyrdm | INVOKE | services.browserService.AddListItem | frontend/src/stores/browser.js:1084 | backend/services/browser_service.go::AddListItem |  |
| tinyrdm | INVOKE | services.browserService.SetListItem | frontend/src/stores/browser.js:1181 | backend/services/browser_service.go::SetListItem |  |
| tinyrdm | INVOKE | services.browserService.SetSetItem | frontend/src/stores/browser.js:1284 | backend/services/browser_service.go::SetSetItem |  |
| tinyrdm | INVOKE | services.browserService.UpdateSetItem | frontend/src/stores/browser.js:1333 | backend/services/browser_service.go::UpdateSetItem |  |
| tinyrdm | INVOKE | services.browserService.UpdateZSetValue | frontend/src/stores/browser.js:1471 | backend/services/browser_service.go::UpdateZSetValue |  |
| tinyrdm | INVOKE | services.browserService.AddZSetValue | frontend/src/stores/browser.js:1415 | backend/services/browser_service.go::AddZSetValue |  |
| tinyrdm | INVOKE | services.browserService.AddStreamValue | frontend/src/stores/browser.js:1560 | backend/services/browser_service.go::AddStreamValue |  |
| tinyrdm | INVOKE | services.browserService.RemoveStreamValues | frontend/src/stores/browser.js:1602 | backend/services/browser_service.go::RemoveStreamValues |  |
| tinyrdm | INVOKE | services.browserService.SetKeyTTL | frontend/src/stores/browser.js:1631 | backend/services/browser_service.go::SetKeyTTL |  |
| tinyrdm | INVOKE | services.browserService.BatchSetTTL | frontend/src/stores/browser.js:1672 | backend/services/browser_service.go::BatchSetTTL |  |
| tinyrdm | INVOKE | services.browserService.DeleteKey | frontend/src/stores/browser.js:1712 | backend/services/browser_service.go::DeleteKey |  |
| tinyrdm | INVOKE | services.browserService.DeleteKeys | frontend/src/stores/browser.js:1754 | backend/services/browser_service.go::DeleteKeys |  |
| tinyrdm | INVOKE | services.browserService.DeleteKeysByPattern | frontend/src/stores/browser.js:1814 | backend/services/browser_service.go::DeleteKeysByPattern |  |
| tinyrdm | INVOKE | services.browserService.ExportKey | frontend/src/stores/browser.js:1887 | backend/services/browser_service.go::ExportKey |  |
| tinyrdm | INVOKE | services.browserService.ImportCSV | frontend/src/stores/browser.js:1947 | backend/services/browser_service.go::ImportCSV |  |
| tinyrdm | INVOKE | services.browserService.FlushDB | frontend/src/stores/browser.js:1979 | backend/services/browser_service.go::FlushDB |  |
| tinyrdm | INVOKE | services.browserService.RenameKey | frontend/src/stores/browser.js:2010 | backend/services/browser_service.go::RenameKey |  |
| tinyrdm | INVOKE | services.browserService.GetCmdHistory | frontend/src/stores/browser.js:2036 | backend/services/browser_service.go::GetCmdHistory |  |
| tinyrdm | INVOKE | services.browserService.CleanCmdHistory | frontend/src/stores/browser.js:2050 | backend/services/browser_service.go::CleanCmdHistory |  |
| tinyrdm | INVOKE | services.browserService.GetSlowLogs | frontend/src/stores/browser.js:2085 | backend/services/browser_service.go::GetSlowLogs |  |
| tinyrdm | INVOKE | services.browserService.GetClientList | frontend/src/stores/browser.js:2063 | backend/services/browser_service.go::GetClientList |  |
| tinyrdm | INVOKE | services.cliService.StartCli | frontend/src/components/content_value/ContentCli.vue:113 | backend/services/cli_service.go::StartCli |  |
| tinyrdm | INVOKE | services.cliService.CloseCli | frontend/src/components/content_value/ContentCli.vue:112 | backend/services/cli_service.go::CloseCli |  |
| tinyrdm | INVOKE | services.monitorService.StartMonitor | frontend/src/components/content_value/ContentMonitor.vue:67 | backend/services/monitor_service.go::StartMonitor |  |
| tinyrdm | INVOKE | services.monitorService.StopMonitor | frontend/src/components/content_value/ContentMonitor.vue:85 | backend/services/monitor_service.go::StopMonitor |  |
| tinyrdm | INVOKE | services.monitorService.ExportLog | frontend/src/components/content_value/ContentMonitor.vue:101 | backend/services/monitor_service.go::ExportLog |  |
| tinyrdm | INVOKE | services.pubsubService.Publish | frontend/src/components/content_value/ContentPubsub.vue:193 | backend/services/pubsub_service.go::Publish |  |
| tinyrdm | INVOKE | services.pubsubService.StartSubscribe | frontend/src/components/content_value/ContentPubsub.vue:152 | backend/services/pubsub_service.go::StartSubscribe |  |
| tinyrdm | INVOKE | services.pubsubService.StopSubscribe | frontend/src/components/content_value/ContentPubsub.vue:170 | backend/services/pubsub_service.go::StopSubscribe |  |
| tinyrdm | INVOKE | services.preferencesService.GetPreferences | frontend/src/stores/preferences.js:311 | backend/services/preferences_service.go::GetPreferences |  |
| tinyrdm | INVOKE | services.preferencesService.SetPreferences | frontend/src/stores/preferences.js:383 | backend/services/preferences_service.go::SetPreferences |  |
| tinyrdm | INVOKE | services.preferencesService.RestorePreferences | frontend/src/stores/preferences.js:402 | backend/services/preferences_service.go::RestorePreferences |  |
| tinyrdm | INVOKE | services.preferencesService.GetFontList | frontend/src/stores/preferences.js:342 | backend/services/preferences_service.go::GetFontList |  |
| tinyrdm | INVOKE | services.preferencesService.GetBuildInDecoder | frontend/src/stores/preferences.js:357 | backend/services/preferences_service.go::GetBuildInDecoder |  |
| tinyrdm | INVOKE | services.preferencesService.GetAppVersion | frontend/src/stores/preferences.js:371 | backend/services/preferences_service.go::GetAppVersion |  |
| tinyrdm | INVOKE | services.preferencesService.CheckForUpdate | frontend/src/stores/preferences.js:498 | backend/services/preferences_service.go::CheckForUpdate |  |
| tinyrdm | INVOKE | services.systemService.Info | frontend/src/App.vue:108 | backend/services/system_service.go::Info |  |
| tinyrdm | INVOKE | services.systemService.SelectFile | frontend/src/components/common/FileOpenInput.vue:23 | backend/services/system_service.go::SelectFile |  |
| tinyrdm | INVOKE | services.systemService.SaveFile | frontend/src/components/common/FileSaveInput.vue:23 | backend/services/system_service.go::SaveFile |  |

## 11. Calls to external services

| method | path | to | what | caller |
| --- | --- | --- | --- | --- |
| PING |  | redis | connection test from the connection dialog | backend/services/connection_service.go:370 |
| SENTINEL get-master-addr-by-name |  | redis | resolves the master of a sentinel connection | backend/services/connection_service.go:253 |
| SENTINEL masters |  | redis | lists the masters of a sentinel for the connection dialog | backend/services/connection_service.go:339 |
| CLUSTER |  | redis | cluster client built from CLUSTER SLOTS | backend/services/connection_service.go:318 |
| INFO keyspace |  | redis | databases of an opened server | backend/services/browser_service.go:160 |
| INFO |  | redis | server status | backend/services/browser_service.go:445 |
| SCAN |  | redis | key loading page by page | backend/services/browser_service.go:492 |
| SET |  | redis | string value change | backend/services/browser_service.go:1286 |
| DEL |  | redis | deletion of selected keys | backend/services/browser_service.go:2288 |
| DUMP |  | redis | CSV export | backend/services/browser_service.go:2442 |
| RESTORE REPLACE |  | redis | CSV import | backend/services/browser_service.go:2537 |
| FLUSHDB ASYNC |  | redis | flush of a database | backend/services/browser_service.go:2598 |
| SLOWLOG GET |  | redis | slow log | backend/services/browser_service.go:2702 |
| any command |  | redis | console command | backend/services/cli_service.go:51 |
| MONITOR |  | redis | command monitoring | backend/services/monitor_service.go:89 |
| PUBLISH |  | redis | message publication | backend/services/pubsub_service.go:85 |
| PSUBSCRIBE * |  | redis | subscription to every channel | backend/services/pubsub_service.go:110 |
| SSH |  | SSH server | SSH tunnel login | backend/services/connection_service.go:203 |
| PROXY |  | Network proxy | dialer through the proxy of a connection | backend/services/connection_service.go:80 |
| POST | /mp/collect | google.analytics | startup event of the desktop build | backend/services/ga_service.go:84 |
| GET | /client_version.json | Tiny RDM website | update check | backend/services/preferences_service.go:243 |
| GET | /script.js | Umami analytics | tracking script load | frontend/src/utils/analytics.js:12 |
|  |  | Umami analytics | event tracking | frontend/src/utils/analytics.js:40 |
|  |  | github | opens the repository in the system browser | frontend/src/components/dialogs/AboutDialog.vue:13 |
|  |  | github | opens the issue tracker | frontend/src/components/sidebar/Ribbon.vue:112 |
|  |  | Tiny RDM website | opens the user guide | frontend/src/components/sidebar/Ribbon.vue:118 |
|  |  | X (Twitter) | opens the author's profile | frontend/src/components/sidebar/Ribbon.vue:134 |
|  |  | github | uploads the deb and AppImage to the release | .github/workflows/release-linux.yaml:172 |
|  |  | github | uploads the webkit2_41 deb to the release | .github/workflows/release-linux-webkit2-41.yaml:131 |
|  |  | github | uploads the dmg to the release | .github/workflows/release-macos.yaml:129 |
|  |  | github | uploads the portable zip to the release | .github/workflows/release-windows.yaml:95 |
|  |  | github | uploads the signed installer to the release | .github/workflows/release-windows.yaml:122 |
|  |  | github | pushes the image to ghcr.io | .github/workflows/docker-publish.yml:62 |
|  |  | github | downloads linuxdeploy from its releases | .github/workflows/release-linux.yaml:127 |
|  |  | github | checks out create-dmg/create-dmg | .github/workflows/release-macos.yaml:98 |
|  |  | Go module proxies goproxy.cn and goproxy.io | go mod download through the proxies set in GOPROXY | Dockerfile:22 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| file/connections.yaml | YAML file in the user configuration folder (TinyRDM, or tinyrdm in the web build) | backend/storage/connections.go:20, backend/storage/local_storage.go:21 | entità | backend/storage/connections.go:132, backend/services/connection_service.go:605 | backend/storage/connections.go:52, backend/services/connection_service.go:529, backend/services/connection_service_web.go:23 |
| file/preferences.yaml | YAML file in the user configuration folder | backend/storage/preferences.go:21 | entità | backend/storage/preferences.go:93 | backend/storage/preferences.go:34 |
| file/device.txt | random device identifier for analytics | backend/services/ga_service.go:39 | filesystem | backend/services/ga_service.go:43 | backend/services/ga_service.go:40 |
| memory/cmdHistory | slice in the browser service, filled by a go-redis hook | backend/services/browser_service.go:62 | entità | backend/services/browser_service.go:271, backend/services/browser_service.go:2682 | backend/services/browser_service.go:2663 |
| files/user-chosen | files chosen in a native dialog (desktop) or the temporary folder (web) | backend/services/system_service.go:81, backend/services/system_service.go:108 | filesystem | backend/services/browser_service.go:2412, backend/services/monitor_service.go:183, backend/services/connection_service.go:536 | backend/services/browser_service.go:2487, backend/services/connection_service.go:585 |
| files/upload-temp | uploads of the web build saved in os.TempDir() | backend/api/system_api.go:65 | filesystem | backend/api/system_api.go:68 | backend/api/system_api.go:96 |
| localStorage/rdm_theme-rdm_lang | browser localStorage keys of the login page | frontend/src/consts/localstorage_key.js:1, frontend/src/consts/localstorage_key.js:2 | entità | frontend/src/components/LoginPage.vue:66, frontend/src/components/LoginPage.vue:103 | frontend/src/components/LoginPage.vue:30, frontend/src/components/LoginPage.vue:84, frontend/src/App.vue:67, frontend/src/App.vue:68 |
| localStorage/sponsor-banner | browser localStorage keys sponsor_ad, banner and banner_next_time | frontend/src/stores/preferences.js:512 | entità | frontend/src/stores/preferences.js:512, frontend/src/stores/preferences.js:515, frontend/src/components/content/ContentServerPane.vue:24 | frontend/src/components/content/ContentServerPane.vue:29, frontend/src/components/content/ContentServerPane.vue:42, frontend/src/components/content/ContentServerPane.vue:47 |
| pinia/connections | Pinia store | frontend/src/stores/connections.js:24 | entità | frontend/src/stores/connections.js:73 | frontend/src/components/sidebar/ConnectionTree.vue:441 |
| pinia/browser | Pinia store | frontend/src/stores/browser.js:56 | entità | frontend/src/stores/browser.js:246 | frontend/src/components/sidebar/BrowserPane.vue:165 |
| pinia/preferences | Pinia store | frontend/src/stores/preferences.js:22 | entità | frontend/src/stores/preferences.js:311 | frontend/src/components/dialogs/PreferencesDialog.vue:176 |
| pinia/tab | Pinia store | frontend/src/stores/tab.js:8 | entità |  | frontend/src/AppContent.vue:47 |
| pinia/dialog | Pinia store | frontend/src/stores/dialog.js:13 | entità | frontend/src/components/sidebar/ConnectionPane.vue:52 | frontend/src/components/dialogs/ConnectionDialog.vue:256 |

## 13. Configuration

| declared_in | key | reads | value | note |
| --- | --- | --- | --- | --- |
| main_web.go:53, Dockerfile:52, docker-compose.yml:9 | PORT | main_web.go:53 | 8088 | default in main_web.go:55 |
| backend/api/auth.go:101, docker-compose.yml:11 | ADMIN_USERNAME | backend/api/auth.go:101 |  | login is enabled only when it and ADMIN_PASSWORD are both set |
| backend/api/auth.go:102, docker-compose.yml:12 | ADMIN_PASSWORD | backend/api/auth.go:102 |  | secret; value not read |
| backend/api/auth.go:110, docker-compose.yml:13 | SESSION_TTL | backend/api/auth.go:110 | 24h | default sessionTTL in backend/api/auth.go:27; commented out in the compose file |
| Dockerfile:53, docker-compose.yml:10 | GIN_MODE |  | release | read by Gin itself; router.go also sets release mode |
| Dockerfile:54 | XDG_CONFIG_HOME | backend/storage/local_storage.go:21 | /app | the configuration folder becomes /app/tinyrdm, mounted as ./data by the compose file |
| frontend/vite.config.js:9, Dockerfile:11 | VITE_WEB | frontend/vite.config.js:9 | true | switches the aliases to the web adapters and adds the dev proxy |
| backend/services/connection_service.go:65 | ALL_PROXY / NO_PROXY | backend/services/connection_service.go:65 |  | read by golang.org/x/net/proxy.FromEnvironment when a connection uses the system proxy |
| main.go:30, main_web.go:17, Dockerfile:28 | main.version |  |  | set with -ldflags -X by the Dockerfile and the release workflows |
| main.go:31, .github/workflows/release-linux.yaml:90, .github/workflows/release-windows.yaml:88, .github/workflows/release-macos.yaml:86 | main.gaMeasurementID / main.gaSecretKey |  |  | set with -ldflags -X from CI secrets; empty in local builds, so no analytics are sent |
| wails.json:5, wails.json:6, wails.json:7 | wails.json |  |  | frontend:install npm install, frontend:build npm run build, frontend:dev:watcher npm run dev |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | also_in | needs | note | in_daodan | before | env | shell | from_docs | configured_in | surface | port | port_in | whole_system | ports |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | tinyrdm |  |  | . | go, install, github.com/wailsapp/wails/v2/cmd/wails@latest | ci | dichiarato | .github/workflows/release-linux.yaml:62 | go install github.com/wailsapp/wails/v2/cmd/wails@latest | Installs the latest Wails command-line tool. | .github/workflows/release-linux-webkit2-41.yaml:62, .github/workflows/release-macos.yaml:64, .github/workflows/release-windows.yaml:65 | `{"tools": [{"name": "go (stable, actions/setup-go)", "at": ".github/workflows/release-linux.yaml:58"}]}` | README.md:78 gives the same command for a local build. | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | frontend |  |  | frontend | npm, install | ci | dichiarato | .github/workflows/release-linux.yaml:84 | npm install | Installs the front end's packages before the release build. | .github/workflows/release-linux-webkit2-41.yaml:84, .github/workflows/release-macos.yaml:80, .github/workflows/release-windows.yaml:81 | `{"tools": [{"name": "node 22 (actions/setup-node)", "at": ".github/workflows/release-linux.yaml:73"}]}` | Lines 79-83 first write the release version into wails.json and frontend/package.json with jq. | not measured | `[{"root": ".", "argv": ["npm", "install", "-g", "npm@9"], "declared_in": ".github/workflows/release-linux.yaml:78"}]` |  |  |  |  |  |  |  |  |  |
| prepares | frontend |  |  | frontend | npm, install | project | dichiarato | wails.json:5 | "frontend:install": "npm install" | Installs the front end's packages; wails build and wails dev run it from wails.json. |  |  | README.md:90 documents the same step as npm install --prefix ./frontend. | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | frontend |  |  | frontend | npm, ci, --ignore-scripts | project | dichiarato | Dockerfile:8 | npm ci --ignore-scripts | Installs the locked front-end packages without their install scripts, in the image's first stage. |  | `{"files": [{"name": "frontend/package-lock.json", "at": "Dockerfile:7"}], "tools": [{"name": "node 22 (image node:22-alpine)", "at": "Dockerfile:4"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | tinyrdm |  |  | . | go, mod, download | project | dichiarato | Dockerfile:22 | go mod download | Downloads the Go modules in the image's second stage. |  | `{"env": [{"name": "GOPROXY", "at": "Dockerfile:21"}], "files": [{"name": "go.sum", "at": "Dockerfile:20"}], "tools": [{"name": "go 1.25 (image golang:1.25-alpine)", "at": "Dockerfile:17"}]}` |  | not measured |  | `{"GOFLAGS": "-mod=mod"}` |  |  |  |  |  |  |  |  |
| builds | frontend |  |  | frontend | npm, run, build | project | dichiarato | Dockerfile:12 | RUN npm run build | Builds the front end with vite build (frontend/package.json:8) into frontend/dist. | wails.json:6 | `{"env": [{"name": "VITE_WEB", "at": "Dockerfile:11"}, {"name": "NODE_OPTIONS", "at": "Dockerfile:10"}], "commands": [{"name": "npm ci --ignore-scripts", "at": "Dockerfile:8"}]}` | In the image VITE_WEB=true selects the HTTP and WebSocket adapters; from wails.json the same script builds the desktop bundle that main.go embeds. | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | tinyrdm |  |  | . | go, build, -tags, web, -ldflags, -s -w -X main.version=${APP_VERSION}, -o, /app/tinyrdm-server, . | project | dichiarato | Dockerfile:28 | go build -tags web | Builds the web server (main_web.go and backend/api) as a static Linux binary. |  | `{"env": [{"name": "APP_VERSION", "at": "Dockerfile:27"}], "commands": [{"name": "go mod download", "at": "Dockerfile:22"}]}` |  | not measured |  | `{"CGO_ENABLED": "0", "GOOS": "linux", "GOFLAGS": "-mod=mod"}` | yes |  |  |  |  |  |  |  |
| builds | tinyrdm |  |  | . | wails, build, -platform, ${{ matrix.platform }}, -ldflags, -X main.version=v${{ steps.normalise_version.outputs.version }} -X main.gaMeasurementID=$GA_MEASUREMENT_ID -X main.gaSecretKey=$LINUX_GA_SECRET, -o, tiny-rdm | ci | dichiarato | .github/workflows/release-linux.yaml:89 | wails build -platform ${{ matrix.platform }} | Builds the Linux desktop app (front end included) for linux/amd64, then packaged as deb and AppImage. |  | `{"env": [{"name": "GA_MEASUREMENT_ID", "at": ".github/workflows/release-linux.yaml:90"}, {"name": "LINUX_GA_SECRET", "at": ".github/workflows/release-linux.yaml:90"}]}` | The command continues over lines 89-91; line 90 adds -ldflags setting main.version, main.gaMeasurementID and main.gaSecretKey. The workflow writes the two analytics values as ${{ secrets.NAME }} references; argv gives them as $NAME. | not measured | `[{"root": ".", "argv": ["go", "install", "github.com/wailsapp/wails/v2/cmd/wails@latest"], "declared_in": ".github/workflows/release-linux.yaml:62"}, {"root": ".", "argv": ["sudo", "apt-get", "install", "-y", "libgtk-3-dev", "libwebkit2gtk-4.0-dev", "libfuse-dev", "libfuse2"], "declared_in": ".github/workflows/release-linux.yaml:68"}, {"root": "frontend", "argv": ["npm", "install"], "declared_in": ".github/workflows/release-linux.yaml:84"}]` | `{"CGO_ENABLED": "1"}` | yes |  |  |  |  |  |  |  |
| builds | tinyrdm |  |  | . | wails, build, -platform, ${{ matrix.platform }}, -ldflags, -X main.version=v${{ steps.normalise_version.outputs.version }} -X main.gaMeasurementID=$GA_MEASUREMENT_ID -X main.gaSecretKey=$LINUX_GA_SECRET, -tags, webkit2_41, -o, tiny-rdm | ci | dichiarato | .github/workflows/release-linux-webkit2-41.yaml:89 | wails build -platform ${{ matrix.platform }} | Builds the Linux desktop app against WebKitGTK 4.1, packaged as a second deb. |  | `{"env": [{"name": "GA_MEASUREMENT_ID", "at": ".github/workflows/release-linux-webkit2-41.yaml:90"}, {"name": "LINUX_GA_SECRET", "at": ".github/workflows/release-linux-webkit2-41.yaml:90"}]}` | The command continues over lines 89-92; line 90 adds the -ldflags of release-linux.yaml and line 91 the webkit2_41 tag. The workflow writes the two analytics values as ${{ secrets.NAME }} references; argv gives them as $NAME. | not measured | `[{"root": ".", "argv": ["go", "install", "github.com/wailsapp/wails/v2/cmd/wails@latest"], "declared_in": ".github/workflows/release-linux-webkit2-41.yaml:62"}, {"root": ".", "argv": ["sudo", "apt-get", "install", "-y", "libgtk-3-dev", "libwebkit2gtk-4.1-dev", "libfuse-dev", "libfuse2"], "declared_in": ".github/workflows/release-linux-webkit2-41.yaml:68"}, {"root": "frontend", "argv": ["npm", "install"], "declared_in": ".github/workflows/release-linux-webkit2-41.yaml:84"}]` | `{"CGO_ENABLED": "1"}` | yes |  |  |  |  |  |  |  |
| builds | tinyrdm |  |  | . | wails, build, -platform, ${{ matrix.platform }}, -ldflags, -X main.version=${{ steps.normalise_version.outputs.version }} -X main.gaMeasurementID=$GA_MEASUREMENT_ID -X main.gaSecretKey=$MAC_GA_SECRET | ci | dichiarato | .github/workflows/release-macos.yaml:85 | wails build -platform ${{ matrix.platform }} | Builds the macOS app for darwin/amd64 and darwin/arm64, then packaged as a dmg with create-dmg. |  | `{"env": [{"name": "GA_MEASUREMENT_ID", "at": ".github/workflows/release-macos.yaml:86"}, {"name": "MAC_GA_SECRET", "at": ".github/workflows/release-macos.yaml:86"}]}` | Line 86 (-ldflags) ends the command. The workflow writes the two analytics values as ${{ secrets.NAME }} references; argv gives them as $NAME. | not measured | `[{"root": ".", "argv": ["go", "install", "github.com/wailsapp/wails/v2/cmd/wails@latest"], "declared_in": ".github/workflows/release-macos.yaml:64"}, {"root": "frontend", "argv": ["npm", "install"], "declared_in": ".github/workflows/release-macos.yaml:80"}]` | `{"CGO_ENABLED": "1"}` | yes |  |  |  |  |  |  |  |
| builds | tinyrdm |  |  | . | wails, build, -clean, -platform, ${{ matrix.platform }}, -webview2, embed, -ldflags, -X main.version=v${{ steps.normalise_version.outputs.version }} -X main.gaMeasurementID=$GA_MEASUREMENT_ID -X main.gaSecretKey=$WINDOWS_GA_SECRET | ci | dichiarato | .github/workflows/release-windows.yaml:86 | wails build -clean -platform ${{ matrix.platform }} | Builds the portable Windows executable for amd64 and arm64 with WebView2 embedded. |  | `{"env": [{"name": "GA_MEASUREMENT_ID", "at": ".github/workflows/release-windows.yaml:88"}, {"name": "WINDOWS_GA_SECRET", "at": ".github/workflows/release-windows.yaml:88"}]}` | The command continues over lines 86-88; line 88 (-ldflags) ends it. The workflow writes the two analytics values as ${{ secrets.NAME }} references; argv gives them as $NAME. | not measured | `[{"root": ".", "argv": ["go", "install", "github.com/wailsapp/wails/v2/cmd/wails@latest"], "declared_in": ".github/workflows/release-windows.yaml:65"}, {"root": "frontend", "argv": ["npm", "install"], "declared_in": ".github/workflows/release-windows.yaml:81"}]` | `{"CGO_ENABLED": "1"}` | yes |  |  |  |  |  |  |  |
| builds | tinyrdm |  |  | . | wails, build, -clean, -platform, ${{ matrix.platform }}, -nsis, -webview2, embed, -ldflags, -X main.version=v${{ steps.normalise_version.outputs.version }} -X main.gaMeasurementID=$GA_MEASUREMENT_ID -X main.gaSecretKey=$WINDOWS_GA_SECRET | ci | dichiarato | .github/workflows/release-windows.yaml:106 | wails build -clean -platform ${{ matrix.platform }} | Builds the Windows NSIS installer, then signed with WIN_SIGNING_CERT. |  | `{"env": [{"name": "GA_MEASUREMENT_ID", "at": ".github/workflows/release-windows.yaml:108"}, {"name": "WINDOWS_GA_SECRET", "at": ".github/workflows/release-windows.yaml:108"}], "tools": [{"name": "nsis (chocolatey)", "at": ".github/workflows/release-windows.yaml:61"}]}` | The command continues over lines 106-108; line 108 (-ldflags) ends it; build/windows/installer/project.nsi is the installer script. The workflow writes the two analytics values as ${{ secrets.NAME }} references; argv gives them as $NAME. | not measured |  | `{"CGO_ENABLED": "1"}` | yes |  |  |  |  |  |  |  |
| starts | tinyrdm | Desktop shell |  | . | wails, dev | project | dichiarato | README.md:103 | wails dev | Runs the desktop app in development mode with the Vite dev server of the front end and live reload. |  | `{"tools": [{"name": "wails", "at": "README.md:78"}, {"name": "go", "at": "README.md:71"}, {"name": "node >= 20", "at": "README.md:72"}], "commands": [{"name": "npm install in frontend", "at": "README.md:90"}]}` | Only the README writes it; wails.json gives the front end's install, build and dev commands that wails dev runs. | not measured |  |  |  | yes | wails.json:7 | webview |  |  |  |  |
| starts | frontend | User interface |  | frontend | npm, run, dev | project | dichiarato | wails.json:7 | "frontend:dev:watcher": "npm run dev" | Starts the Vite dev server (frontend/package.json:7) that wails dev loads in its web view. |  |  | frontend:dev:serverUrl is auto (wails.json:8): Wails reads the address Vite prints. | not measured |  |  |  |  |  | webview |  |  |  |  |
| starts | frontend | User interface |  | frontend | npm, run, preview | project | dichiarato | frontend/package.json:9 | "preview": "vite preview" | Serves the built front end with vite preview. |  | `{"commands": [{"name": "npm run build", "at": "frontend/package.json:8"}]}` |  | not measured |  |  |  |  |  | web |  |  |  |  |
| starts | tinyrdm |  | docker/entrypoint.sh | . | exec, ./tinyrdm-server | project | dichiarato | docker/entrypoint.sh:8 | exec ./tinyrdm-server | Runs the web server in the foreground of the container, after nginx (docker/entrypoint.sh:5). |  | `{"env": [{"name": "PORT", "at": "Dockerfile:52"}]}` |  | not measured |  |  | yes |  |  |  | 8088 | Dockerfile:52 |  |  |
| starts |  | User interface |  | . | /entrypoint.sh | project | dichiarato | Dockerfile:56 | ENTRYPOINT ["/entrypoint.sh"] | Starts the web image: nginx serving the front end on 8086 and proxying /api and /ws to the Go server on 8088. |  | `{"env": [{"name": "ADMIN_USERNAME", "at": "backend/api/auth.go:101"}, {"name": "ADMIN_PASSWORD", "at": "backend/api/auth.go:102"}]}` | The image is built by the Docker image workflow (docker/build-push-action) or from the Dockerfile; no file writes a docker build command. | not measured |  |  |  |  |  | web | 8086 | docker/nginx.conf:2 | yes | `[{"service": "nginx", "port": 8086, "port_in": "docker/nginx.conf:2"}, {"service": "tinyrdm-server", "port": 8088, "port_in": "Dockerfile:52"}]` |
| starts |  | User interface |  | . | docker, compose, up, -d | project | dichiarato | README.md:132 | docker compose up -d | Pulls the published image from ghcr.io and starts it with the data volume ./data. |  | `{"env": [{"name": "ADMIN_USERNAME", "at": "docker-compose.yml:11"}, {"name": "ADMIN_PASSWORD", "at": "docker-compose.yml:12"}]}` | The compose file builds nothing: it runs ghcr.io/tiny-craft/tiny-rdm:latest. | not measured |  |  |  | yes | docker-compose.yml:2 | web | 8086 | docker-compose.yml:7 | yes |  |
| starts |  | User interface |  | . | docker, run, -d, --name, tinyrdm, -p, 8086:8086, -e, ADMIN_USERNAME=admin, -e, ADMIN_PASSWORD=$ADMIN_PASSWORD, -v, ./data:/app/tinyrdm, ghcr.io/tiny-craft/tiny-rdm:latest | project | dichiarato | README.md:140 | docker run -d --name tinyrdm | Starts the published image with docker run. |  | `{"env": [{"name": "ADMIN_USERNAME", "at": "README.md:142"}, {"name": "ADMIN_PASSWORD", "at": "README.md:153"}]}` | Lines 140-145 of the README; the password written there is replaced by $ADMIN_PASSWORD. | not measured |  |  | yes | yes |  | web | 8086 | README.md:141 | yes |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | env | surface | port | rests_on | needs | in_daodan | port_in | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | frontend | User interface | frontend | npm, run, dev | proposal | proposto | Starts the web build of the interface in a browser against a local web server. | The Vite configuration switches to the web adapters and proxies /api and /ws to localhost:8088 only when VITE_WEB is true, and no file starts the dev server that way. | `{"VITE_WEB": "true"}` | web |  | frontend/package.json:7, frontend/vite.config.js:9, frontend/vite.config.js:59, frontend/vite.config.js:63 | `{"env": [{"name": "VITE_WEB", "at": "frontend/vite.config.js:9"}], "services": [{"name": "web server on localhost:8088", "at": "frontend/vite.config.js:60"}]}` | not measured |  |  |
| starts | tinyrdm |  | . | go, run, -tags, web, . | proposal | proposto | Starts the web server alone on port 8088, for the Vite dev server of the web build. | main_web.go compiles only with the web tag, as the Dockerfile builds it, and listens on PORT or 8088; nothing starts it outside the image. |  |  | 8088 | main_web.go:1, main_web.go:53, main_web.go:55, Dockerfile:28 | `{"env": [{"name": "PORT", "at": "main_web.go:53"}, {"name": "ADMIN_USERNAME", "at": "backend/api/auth.go:101"}, {"name": "ADMIN_PASSWORD", "at": "backend/api/auth.go:102"}]}` | not measured | main_web.go:55 | Without ADMIN_USERNAME and ADMIN_PASSWORD the login is off (backend/api/auth.go:103). |
| debug | tinyrdm |  | . | dlv, debug, ., --build-flags=-tags=web | proposal | proposto | Starts the web server under the Delve debugger. | Delve is the documented way to debug a Go program; it builds the web server with the web tag, as the proposed start does. |  |  |  | main_web.go:1, main_web.go:19, main_web.go:55, go.mod:1 | `{"env": [{"name": "PORT", "at": "main_web.go:53"}], "tools": [{"name": "dlv", "at": "go.mod:1"}]}` | not measured |  | Delve is not among the project's tools: it must be installed. It rests on the proposed start go run -tags web . |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PORT | Port of the web server. | no | tinyrdm | starts | main_web.go:53 | no | main_web.go:55 | `[{"where": "dockerfile", "at": "Dockerfile:52", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:9", "how": "literal"}]` |  |
| ADMIN_USERNAME | User name of the single web account; with ADMIN_PASSWORD it turns the login on. | no | tinyrdm | starts | backend/api/auth.go:101 | no |  | `[{"where": "compose", "at": "docker-compose.yml:11", "how": "literal"}, {"where": "docs", "at": "README.md:123", "how": "literal"}]` | web login |
| ADMIN_PASSWORD | Password of the single web account. | yes | tinyrdm | starts | backend/api/auth.go:102 | no |  | `[{"where": "compose", "at": "docker-compose.yml:12", "how": "literal"}, {"where": "docs", "at": "README.md:124", "how": "literal"}]` | web login |
| SESSION_TTL | Lifetime of the login cookie as a Go duration; 24h by default, commented out in docker-compose.yml:13. | no | tinyrdm | starts | backend/api/auth.go:110 | no | backend/api/auth.go:27 |  |  |
| GIN_MODE | Gin's run mode; backend/api/router.go:19 sets release mode anyway. | no | tinyrdm | starts | Dockerfile:53, docker-compose.yml:10 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:53", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:10", "how": "literal"}]` |  |
| XDG_CONFIG_HOME | Base of the configuration folder that userdir.GetConfigHome returns on Linux; /app in the image, so the data lands in /app/tinyrdm. | no | tinyrdm | starts | backend/storage/local_storage.go:21 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:54", "how": "literal"}]` |  |
| ALL_PROXY | System proxy that golang.org/x/net/proxy.FromEnvironment reads for a connection set to use the system proxy. | no | tinyrdm | starts | backend/services/connection_service.go:65 | no |  |  | system proxy for Redis connections |
| NO_PROXY | Hosts that bypass the system proxy. | no | tinyrdm | starts | backend/services/connection_service.go:65 | no |  |  | system proxy for Redis connections |
| VITE_WEB | When true, Vite aliases the Wails imports to the HTTP and WebSocket adapters and proxies /api and /ws. | no | frontend | builds, starts | frontend/vite.config.js:9 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:11", "how": "literal"}]` | web build of the interface |
| NODE_OPTIONS | Raises Node's heap for the front-end build in the image. | no | frontend | builds | Dockerfile:10 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:10", "how": "literal"}]` |  |
| GOPROXY | Go module proxies used by go mod download in the image. | no | tinyrdm | prepares | Dockerfile:21 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:21", "how": "literal"}]` |  |
| APP_VERSION | Build argument written into main.version of the web server. | no | tinyrdm | builds, release | Dockerfile:28 | no | Dockerfile:27 | `[{"where": "ci", "at": ".github/workflows/docker-publish.yml:72", "how": "reference"}]` |  |
| GA_MEASUREMENT_ID | Google Analytics measurement id linked into main.gaMeasurementID. | no | tinyrdm | builds, release | .github/workflows/release-linux.yaml:90, .github/workflows/release-linux-webkit2-41.yaml:90, .github/workflows/release-macos.yaml:86, .github/workflows/release-windows.yaml:88, .github/workflows/release-windows.yaml:108 | no |  | `[{"where": "ci", "at": ".github/workflows/release-linux.yaml:90", "how": "secret"}]` | startup analytics of the desktop app |
| LINUX_GA_SECRET | Measurement Protocol API secret of the Linux builds, linked into main.gaSecretKey. | yes | tinyrdm | builds, release | .github/workflows/release-linux.yaml:90, .github/workflows/release-linux-webkit2-41.yaml:90 | no |  | `[{"where": "ci", "at": ".github/workflows/release-linux.yaml:90", "how": "secret"}]` | startup analytics of the desktop app |
| MAC_GA_SECRET | Measurement Protocol API secret of the macOS builds. | yes | tinyrdm | builds, release | .github/workflows/release-macos.yaml:86 | no |  | `[{"where": "ci", "at": ".github/workflows/release-macos.yaml:86", "how": "secret"}]` | startup analytics of the desktop app |
| WINDOWS_GA_SECRET | Measurement Protocol API secret of the Windows builds. | yes | tinyrdm | builds, release | .github/workflows/release-windows.yaml:88, .github/workflows/release-windows.yaml:108 | no |  | `[{"where": "ci", "at": ".github/workflows/release-windows.yaml:88", "how": "secret"}]` | startup analytics of the desktop app |
| WIN_SIGNING_CERT | Code-signing certificate of the Windows installer. | yes |  | release | .github/workflows/release-windows.yaml:113 | yes |  | `[{"where": "ci", "at": ".github/workflows/release-windows.yaml:113", "how": "secret"}]` |  |
| WIN_SIGNING_CERT_PASSWORD | Password of the code-signing certificate. | yes |  | release | .github/workflows/release-windows.yaml:114 | yes |  | `[{"where": "ci", "at": ".github/workflows/release-windows.yaml:114", "how": "secret"}]` |  |
| GITHUB_TOKEN | Token of the workflow run, for the ghcr.io login and the release uploads. | yes |  | release | .github/workflows/docker-publish.yml:34, .github/workflows/release-linux.yaml:178, .github/workflows/release-linux-webkit2-41.yaml:136, .github/workflows/release-macos.yaml:133, .github/workflows/release-windows.yaml:99, .github/workflows/release-windows.yaml:126 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker-publish.yml:34", "how": "secret"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tinyrdm | Login | form | r.POST("/api/auth/login", handleLogin) | In the web build a person signs in with the one account the server reads from ADMIN_USERNAME and ADMIN_PASSWORD; with either unset there is no login. | backend/api/auth.go:235 | backend/api/auth.go:263 | `{"from": "seed", "env": ["ADMIN_USERNAME", "ADMIN_PASSWORD"], "at": "backend/api/auth.go:101", "user": "admin", "documented_in": "README.md:152"}` | Web sign-in, API request relay in the web build, Event push over WebSocket, starts of the web image |  |
|  | Connection dialog | form | Password:        config.Password | Each saved connection carries the user name and password of the user's Redis server, which Redis checks; the app has no account of its own. | backend/services/connection_service.go:159 | backend/services/connection_service.go:370 | `{"from": "external", "env": []}` | Connection creation, Server opening, Key list loading, Key value change, Console command, Command monitoring, Channel subscription | Redis server |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| the Wails bindings between the UI state stores and the services (frontend/wailsjs) | generated by wails build or wails dev and git-ignored; the arrows cite the call in the store and the method of the service |
| the built front end embedded by main.go (frontend/dist) and copied into the image | produced by vite build, not in the repository |
| Redis keys as an entity | they live on the user's own Redis server; the map shows only the commands the services send |
| bound service methods without a caller in the front end: DeleteOneKey, GetLanguage, GetWindowSize, GetWindowPosition, GetScanSize, GetDecoder, UpdatePreferences and the Start, Stop, CloseAll, StopAll life-cycle methods | exported methods of bound structs that only Go code calls, or that nothing calls |
| routes without a caller in the front end: POST /api/connection/export, POST /api/connection/import, GET /api/preferences/font-list, POST /api/preferences/update, GET /api/system/download | frontend/src/utils/api.js uses export-download, import-upload and browser fonts instead, and calls no download route |
| Web sign-out, key rename, TTL, flush, hash/list/set/zset/stream field editing, client list, sentinel master listing and URL parsing | they follow the same screen, store, service and Redis path as the drawn flows and are not drawn one by one |
| docs/, screenshots/, README.md, README_*.md, build/README.md, LICENSE, .github/ISSUE_TEMPLATE and .github/CONTRIBUTING*.md | documentation and images; docs/index.html only redirects to the repository |
| macOS signing and notarisation | commented out in .github/workflows/release-macos.yaml |
| root files go.mod (manifest of the package .), go.sum, .gitignore, .prettierignore and frontend/.prettierrc | lockfile and tooling configuration |

### Of the graph

| what | class |
| --- | --- |
| the generated Wails bindings frontend/wailsjs/go/services/*.js and frontend/wailsjs/runtime are git-ignored; INVOKE routes join the store's call to the Go method without the generated file in between | generated_code_absent |
| INVOKE methods with no caller in the front end: the Start(ctx) life-cycle methods of the connection, browser, CLI, monitor, pub/sub and system services (main.go:78-83 calls them in OnStartup; Wails binds them all the same), preferencesService.GetWindowPosition, browserService.Stop, browserService.DeleteOneKey, cliService.CloseAll, monitorService.StopAll, pubsubService.StopAll, preferencesService.UpdatePreferences, GetLanguage, SetAppVersion, SaveWindowSize, GetWindowSize, SaveWindowPosition, GetScanSize, GetDecoder, UpdateEnv | no_caller_in_repository |
| HTTP routes with no caller in the front end: POST /api/connection/export, POST /api/connection/import, POST /api/preferences/update, GET /api/preferences/font-list, GET /api/system/download | no_caller_in_repository |
| the routes of the web build are joined through frontend/src/utils/api.js, which Vite substitutes for the generated bindings only when VITE_WEB=true; App.vue:44 calls /api/auth/status directly | build_variant |
| readers and writers of the Pinia stores are not enumerated: one write and one read each are cited | not_enumerated |
| only one Redis command per service function is cited; the hash, list, set, sorted set and stream editing functions issue further commands that are not listed | not_enumerated |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| tinyrdm | the Go module has no tests | no *_test.go file is tracked and no workflow runs go test | no_tests |
| frontend | the front end has no tests | frontend/package.json declares no test runner and no test file is tracked | no_tests |
| frontend | the User interface and its screens have no interface tests | no browser or web-view test exists | no_ui_tests |
| tinyrdm | the Desktop shell has no interface tests | no test exists | no_ui_tests |
| tinyrdm | no debug configuration of the desktop build | .vscode is git-ignored and no file uses dlv; the desktop build embeds frontend/dist and needs the generated frontend/wailsjs, so Delve cannot build it from a clean checkout, and wails dev opens only the web view's developer tools; the web build has a dlv proposal | no_debug |
| frontend | no debug configuration of the front end | none is declared | no_debug |
| tinyrdm | port of the dev server of wails dev | no file of the project names it; wails.json sets frontend:dev:serverUrl to auto | port_not_declared |
| frontend | port of npm run dev and npm run preview | frontend/vite.config.js sets no server port; Vite's default applies | port_not_declared |
|  | docker-compose.yml:12 sets ADMIN_PASSWORD to a literal value | the administrator password of the web build is written in the tracked compose file instead of coming from a variable | secret_in_source |
|  | README.md:124 and README.md:143 write an example administrator password | the documented compose file and docker run command carry a literal password | secret_in_source |
| tinyrdm | release steps: docker/build-push-action (.github/workflows/docker-publish.yml:62), dpkg-deb (.github/workflows/release-linux.yaml:123), linuxdeploy AppImage (.github/workflows/release-linux.yaml:158), create-dmg (.github/workflows/release-macos.yaml:107), Compress-Archive (.github/workflows/release-windows.yaml:92), code signing (.github/workflows/release-windows.yaml:111) and softprops/action-gh-release uploads | they package, sign or publish, none of the five kinds | other_kind |
| frontend | Prettier is configured (frontend/.prettierrc, .prettierignore) and declared as a dependency | no script runs it: format command not declared | other_kind |
| tinyrdm | create-dmg is checked out from create-dmg/create-dmg at master, and linuxdeploy, its GTK plugin and AppRun are downloaded at release time | .github/workflows/release-macos.yaml:98 and .github/workflows/release-linux.yaml:127 fetch them from other repositories | outside_repository |
| tinyrdm | a local build of the desktop app from a clean checkout | main.go embeds frontend/dist and the front end imports frontend/wailsjs, both produced by wails build or wails dev; only the README documents wails dev | not_established |
