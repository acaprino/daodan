# Yaak (`yaak`)

Written by `python tests/references/case_pages.py` from the references in `examples/yaak/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/mountain-loop/yaak |
| commit | 6196bf2a21ecac4f8ba3e3c8d4a2d1e7496ab452 |
| licence | MIT |
| why | Large Cargo + npm monorepo: two Tauri v2 desktop shells (API client and HTTP debugging proxy) whose React webviews reach Rust through one `rpc` IPC envelope over a shared command schema, the same client also run in a browser tab against SQLite-in-wasm and a stateless Axum send executor, a Rust CLI, a Node plugin runtime with 40+ TypeScript plugins, and SQLite stores. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 89 |
| flows | 24 |
| flow steps | 155 |
| modules | 114 |
| entry points | 80 |
| routes joined to callers | 187 |
| external calls | 17 |
| stores | 31 |
| declared commands | 100 |
| proposed commands | 0 |
| environment variables | 72 |
| of which secret | 17 |
| logins | 5 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | routes | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Yaak | altro |  |  |  | The whole system: a desktop API client for HTTP, gRPC, WebSocket and GraphQL requests built as a Tauri v2 app with a React webview, also served in a browser tab, plus an HTTP debugging proxy app, a command-line tool with an MCP server, a Node plugin runtime with bundled plugins, a stateless send server for the browser tier and a demo API. | . | `[{"at": "package.json:2", "has": "yaak-monorepo"}, {"at": "crates-tauri/yaak-app-client/src/main.rs:16", "has": "tauri_app_client_lib::run()"}, {"at": "crates-tauri/yaak-app-proxy/src/main.rs:9", "has": "tauri_app_proxy_lib::run()"}]` |  |  |  |  |  |  |
| Client interface | applicazione |  | Yaak | Mac, Windows PC, Linux PC, Browser | The React and TanStack Router page of the API client: workspaces, sidebar, request editors and response viewers, settings, git and import dialogs. It runs in the Tauri webview and, built with YAAK_TARGET=web, in a browser tab. | apps/yaak-client | `[{"at": "apps/yaak-client/main.tsx:42", "has": "createRoot("}, {"at": "apps/yaak-client/vite.config.ts:32", "has": "web.yaak.app"}]` |  |  |  |  |  |  |
| Workspaces screen | schermata |  | Client interface | Mac, Windows PC, Linux PC, Browser | The entry routes that pick or create a workspace and redirect to the latest one. | apps/yaak-client/routes/index.tsx, apps/yaak-client/routes/workspaces/index.tsx, apps/yaak-client/components/CreateWorkspaceDialog.tsx, apps/yaak-client/components/SwitchWorkspaceDialog.tsx | `[{"at": "apps/yaak-client/routes/workspaces/index.tsx:4", "has": "createFileRoute(\"/workspaces/\")"}]` |  |  |  |  |  |  |
| Workspace view | schermata |  | Client interface | Mac, Windows PC, Linux PC, Browser | The main window of a workspace: sidebar of folders and requests, header with environment and cookie jar, and the workspace commands such as filesystem sync. | apps/yaak-client/routes/workspaces/$workspaceId/index.tsx, apps/yaak-client/components/Workspace.tsx, apps/yaak-client/components/WorkspaceHeader.tsx, apps/yaak-client/components/Sidebar.tsx, apps/yaak-client/commands/commands.tsx | `[{"at": "apps/yaak-client/routes/workspaces/$workspaceId/index.tsx:18", "has": "createFileRoute(\"/workspaces/$workspaceId/\")"}, {"at": "apps/yaak-client/components/Workspace.tsx:51", "has": "export function Workspace()"}]` |  |  |  |  |  |  |
| Request editor | schermata |  | Client interface | Mac, Windows PC, Linux PC, Browser | The editor and response panes of one HTTP, GraphQL, gRPC or WebSocket request. | apps/yaak-client/routes/workspaces/$workspaceId/requests/$requestId.tsx, apps/yaak-client/components/HttpRequestPane.tsx, apps/yaak-client/components/HttpResponsePane.tsx, apps/yaak-client/components/GrpcConnectionLayout.tsx, apps/yaak-client/components/GrpcRequestPane.tsx, apps/yaak-client/components/WebsocketRequestPane.tsx, apps/yaak-client/components/UrlBar.tsx, apps/yaak-client/components/graphql, apps/yaak-client/components/responseViewers | `[{"at": "apps/yaak-client/routes/workspaces/$workspaceId/requests/$requestId.tsx:8", "has": "createFileRoute(\"/workspaces/$workspaceId/requests/$requestId\")"}, {"at": "apps/yaak-client/components/HttpRequestPane.tsx:83", "has": "export function HttpRequestPane"}]` |  |  |  |  |  |  |
| Settings | schermata |  | Client interface | Mac, Windows PC, Linux PC, Browser | The settings window: general, interface, theme, proxy, certificates, plugins, agents and licence tabs. | apps/yaak-client/routes/workspaces/$workspaceId/settings.tsx, apps/yaak-client/components/Settings, apps/yaak-client/hooks/useSettingsView.ts | `[{"at": "apps/yaak-client/routes/workspaces/$workspaceId/settings.tsx:9", "has": "createFileRoute(\"/workspaces/$workspaceId/settings\")"}, {"at": "apps/yaak-client/components/Settings/Settings.tsx:56", "has": "export default function Settings"}]` |  |  |  |  |  |  |
| Git panel | schermata |  | Client interface | Mac, Windows PC, Linux PC | The git dropdown and dialogs of a workspace synced to a folder: commit, push, pull, branches, remotes and history. | apps/yaak-client/components/git | `[{"at": "apps/yaak-client/components/git/GitCommitDialog.tsx:46", "has": "export function GitCommitDialog"}]` |  |  |  |  |  |  |
| Import dialog | schermata |  | Client interface | Mac, Windows PC, Linux PC, Browser | The dialog that imports Postman, Insomnia, OpenAPI, Bruno, cURL or Yaak data from files or URLs. | apps/yaak-client/components/ImportDataDialog.tsx, apps/yaak-client/components/ImportSourceList.tsx, apps/yaak-client/components/ImportCurl.tsx, apps/yaak-client/lib/importData.tsx | `[{"at": "apps/yaak-client/components/ImportDataDialog.tsx:52", "has": "export function ImportDataDialog"}]` |  |  |  |  |  |  |
| Toasts | schermata |  | Client interface | Mac, Windows PC, Linux PC, Browser | The toasts that show announcements, update offers and the feedback form. | apps/yaak-client/components/Toasts.tsx, apps/yaak-client/components/FeedbackToast.tsx, apps/yaak-client/lib/initGlobalListeners.tsx | `[{"at": "apps/yaak-client/components/FeedbackToast.tsx:15", "has": "export function FeedbackToast"}, {"at": "apps/yaak-client/lib/initGlobalListeners.tsx:147", "has": "platform.listen<YaakNotification>(\"notification\""}]` |  |  |  |  |  |  |
| Tauri bridge | funzionalità |  | Client interface |  | The desktop transport of the page: every command goes to Rust as the one `rpc` Tauri command, `plugin:` commands go to their Tauri plugin. | packages/platform/src/tauri | `[{"at": "packages/platform/src/tauri/index.ts:104", "has": "invoke<T>(\"rpc\""}]` |  |  |  |  |  |  |
| Browser worker | funzionalità |  | Client interface | Browser | The browser transport: a SharedWorker runs the Rust model engine compiled to wasm, answers the same commands as the desktop, and sends requests through the send server. | packages/platform/src/web, crates/yaak-wasm | `[{"at": "packages/platform/src/web/worker.ts:99", "has": "import(\"@yaakapp-internal/wasm\")"}, {"at": "packages/platform/src/web/index.ts:340", "has": "runCommand(cmd, payload ?? {}, db)"}]` |  |  |  |  |  |  |
| Browser database | database |  | Browser worker | Browser | The workspace data of the browser tier: SQLite in wasm over an IndexedDB file system. | crates/yaak-wasm/src/lib.rs | `[{"at": "crates/yaak-wasm/src/lib.rs:101", "has": "relaxed_idb"}]` |  |  |  |  |  |  |
| Client shell | applicazione |  | Yaak | Mac, Windows PC, Linux PC | The Tauri v2 Rust host of the API client: windows, menus, the command router, the updater, the plugin runtime and the database setup. | crates-tauri/yaak-app-client, crates-tauri/yaak-fonts, crates-tauri/yaak-mac-window, crates-tauri/yaak-window, crates-tauri/yaak-system-appearance, crates-tauri/yaak-tauri-utils | `[{"at": "crates-tauri/yaak-app-client/src/main.rs:16", "has": "tauri_app_client_lib::run()"}, {"at": "crates-tauri/yaak-app-client/src/lib.rs:1369", "has": "generate_handler![rpc_ext::rpc]"}]` |  |  |  |  |  |  |
| Command router | servizio o API |  | Client shell |  | The `rpc` Tauri command and the router of the 114 commands of the shared schema, with their desktop adapters. | crates-tauri/yaak-app-client/src/rpc_ext.rs, crates-tauri/yaak-app-client/src/lib.rs, crates-tauri/yaak-app-client/src/ws_ext.rs, crates-tauri/yaak-app-client/src/git_ext.rs, crates-tauri/yaak-app-client/src/sync_ext.rs, crates-tauri/yaak-app-client/src/plugins_ext.rs, crates-tauri/yaak-app-client/src/import.rs, crates-tauri/yaak-app-client/src/http_request.rs | `[{"at": "crates-tauri/yaak-app-client/src/rpc_ext.rs:305", "has": "async fn rpc"}, {"at": "crates-tauri/yaak-app-client/src/rpc_ext.rs:381", "has": "router.register(stringify!($name)"}]` |  |  |  |  |  |  |
| Updater | funzionalità |  | Client shell |  | Checks the update server when a window gains focus or on request, and offers the update. | crates-tauri/yaak-app-client/src/updates.rs, crates-tauri/yaak-updater | `[{"at": "crates-tauri/yaak-app-client/src/updates.rs:81", "has": ".check()"}]` |  |  |  |  |  |  |
| Notifier | funzionalità |  | Client shell |  | Fetches announcements for this version and remembers which ones were seen. | crates-tauri/yaak-app-client/src/notifications.rs | `[{"at": "crates-tauri/yaak-app-client/src/notifications.rs:109", "has": "notify.yaak.app/notifications"}]` |  |  |  |  |  |  |
| Feedback sender | funzionalità |  | Client shell |  | Posts in-app feedback to the Yaak API. | crates-tauri/yaak-app-client/src/feedback.rs | `[{"at": "crates-tauri/yaak-app-client/src/feedback.rs:35", "has": "/app-feedback"}]` |  |  |  |  |  |  |
| License check | funzionalità |  | Client shell |  | The Tauri plugin that activates, checks and deactivates a commercial licence against the licence server. | crates-tauri/yaak-license | `[{"at": "crates-tauri/yaak-license/src/license.rs:140", "has": "/licenses/activate"}]` |  |  |  |  |  |  |
| Response body files | filesystem |  | Client shell | Mac, Windows PC, Linux PC | The `responses` folder of the app data directory where response bodies are streamed. | crates-tauri/yaak-app-client/src/http_request.rs | `[{"at": "crates-tauri/yaak-app-client/src/http_request.rs:157", "has": "join(\"responses\")"}]` |  |  |  |  |  |  |
| Workspace sync folder | filesystem |  | Client shell | Mac, Windows PC, Linux PC | The folder a workspace is mirrored to as one file per model, which is also the git working tree. | crates/yaak-sync/src/sync.rs, crates/yaak-sync/src/watch.rs | `[{"at": "crates/yaak-sync/src/sync.rs:560", "has": "write_sync_file(&abs_path"}]` |  |  |  |  |  |  |
| Core engine | altro |  | Yaak |  | The Rust libraries shared by the desktop shell, the CLI and the wasm engine: sending, rendering, plugins, models, git and sync, and the command schema. | crates/yaak, crates/yaak-http, crates/yaak-tls, crates/yaak-sse, crates/yaak-grpc, crates/yaak-ws, crates/yaak-templates, crates/yaak-plugins, crates/yaak-git, crates/yaak-sync, crates/yaak-crypto, crates/yaak-models, crates/yaak-commands, crates/yaak-api, crates/yaak-common, crates/yaak-core, crates/yaak-lifecycle, crates/yaak-query, crates/yaak-filter, crates/common | `[{"at": "crates/yaak-commands/src/data.rs:11", "has": "pub async fn cmd_export_data"}]` |  |  |  |  |  |  |
| HTTP sender | funzionalità |  | Core engine |  | Renders a stored request, applies plugin authentication, sends it, and stores the response, its events, body and cookies. | crates/yaak, crates/yaak-http, crates/yaak-tls, crates/yaak-sse | `[{"at": "crates/yaak/src/send.rs:740", "has": "executor.send(sendable_request"}]` |  |  |  |  |  |  |
| gRPC client | funzionalità |  | Core engine |  | Connects to gRPC servers, reflects their services and runs unary and streaming calls. | crates/yaak-grpc | `[{"at": "crates/yaak-grpc/src/manager.rs:475", "has": "pub async fn connect("}]` |  |  |  |  |  |  |
| WebSocket client | funzionalità |  | Core engine |  | Opens, sends on and closes WebSocket connections. | crates/yaak-ws | `[{"at": "crates/yaak-ws/src/connect.rs:18", "has": "pub async fn ws_connect("}]` |  |  |  |  |  |  |
| Template engine | funzionalità |  | Core engine |  | Parses and renders `${[ ]}` template tags with environment variables and template functions. | crates/yaak-templates | `[{"at": "crates/yaak-templates/src/renderer.rs:62", "has": "pub async fn parse_and_render"}]` |  |  |  |  |  |  |
| Plugin host | servizio o API |  | Core engine |  | Runs the plugin websocket server, starts the Node plugin runtime and exchanges events with it; installs plugins from the registry. | crates/yaak-plugins | `[{"at": "crates/yaak-plugins/src/manager.rs:171", "has": "start_nodejs_plugin_runtime("}]` |  |  |  |  |  |  |
| Git integration | funzionalità |  | Core engine |  | Runs git on the sync folder: status, commit, branches, pull, push and remotes. | crates/yaak-git | `[{"at": "crates/yaak-git/src/commit.rs:13", "has": "pub async fn git_commit"}]` |  |  |  |  |  |  |
| Filesystem sync | funzionalità |  | Core engine |  | Compares a workspace in the database with its sync folder, writes files, imports changed files and watches the folder. | crates/yaak-sync | `[{"at": "crates/yaak-sync/src/sync.rs:525", "has": "pub fn apply_fs_sync_ops("}]` |  |  |  |  |  |  |
| Workspace encryption | funzionalità |  | Core engine |  | Workspace keys and the encryption of secure template values. | crates/yaak-crypto | `[{"at": "crates/yaak-crypto/index.ts:4", "has": "cmd_enable_encryption"}]` |  |  |  |  |  |  |
| Model store | funzionalità |  | Core engine |  | The typed queries and the change feed over the SQLite databases. | crates/yaak-models/src, crates/common/yaak-database | `[{"at": "crates/yaak-models/src/lib.rs:152", "has": "pub fn init_standalone("}]` |  |  |  |  |  |  |
| Workspace database | database |  | Yaak | Client shell | `db.sqlite` and `blobs.sqlite` in the app data directory, shared by the desktop app, the CLI and the proxy's save. | crates/yaak-models/migrations, crates/yaak-models/blob_migrations, crates-tauri/yaak-app-client/src/models_ext.rs | `[{"at": "crates-tauri/yaak-app-client/src/models_ext.rs:138", "has": "join(\"db.sqlite\")"}, {"at": "crates/yaak-models/blob_migrations/00000000000000_init.sql:1", "has": "CREATE TABLE body_chunks"}]` | crates-tauri/yaak-app-client/src/models_ext.rs:138 |  |  |  |  |  |
| Workspace | entità |  | Workspace database | Workspace database | A workspace of requests, folders and environments. | crates/yaak-models/src/queries/workspaces.rs, store:db.sqlite/workspaces | `[{"at": "crates/yaak-models/migrations/20230225181302_init.sql:13", "has": "CREATE TABLE workspaces"}]` |  |  |  |  |  |  |
| Folder | entità |  | Workspace database | Workspace database | A folder of requests with inherited settings. | crates/yaak-models/src/queries/folders.rs, store:db.sqlite/folders | `[{"at": "crates/yaak-models/migrations/20231103142807_folders.sql:1", "has": "CREATE TABLE folders"}]` |  |  |  |  |  |  |
| Environment | entità |  | Workspace database | Workspace database | A set of variables used to render requests. | crates/yaak-models/src/queries/environments.rs, store:db.sqlite/environments | `[{"at": "crates/yaak-models/migrations/20231022205109_environments.sql:1", "has": "CREATE TABLE environments"}]` |  |  |  |  |  |  |
| HTTP request | entità |  | Workspace database | Workspace database | A saved HTTP or GraphQL request. | crates/yaak-models/src/queries/http_requests.rs, store:db.sqlite/http_requests | `[{"at": "crates/yaak-models/migrations/20230225181302_init.sql:25", "has": "CREATE TABLE http_requests"}]` |  |  |  |  |  |  |
| HTTP response | entità |  | Workspace database | Workspace database | A response of a sent request with its timeline events. | crates/yaak-models/src/queries/http_responses.rs, crates/yaak-models/src/queries/http_response_events.rs, store:db.sqlite/http_responses, store:db.sqlite/http_response_events | `[{"at": "crates/yaak-models/migrations/20230225181302_init.sql:44", "has": "CREATE TABLE http_responses"}]` |  |  |  |  |  |  |
| gRPC request | entità |  | Workspace database | Workspace database | A saved gRPC request. | crates/yaak-models/src/queries/grpc_requests.rs, store:db.sqlite/grpc_requests | `[{"at": "crates/yaak-models/migrations/20240203164833_grpc.sql:1", "has": "CREATE TABLE grpc_requests"}]` |  |  |  |  |  |  |
| gRPC connection | entità |  | Workspace database | Workspace database | One gRPC call with its messages and events. | crates/yaak-models/src/queries/grpc_connections.rs, crates/yaak-models/src/queries/grpc_events.rs, store:db.sqlite/grpc_connections, store:db.sqlite/grpc_events | `[{"at": "crates/yaak-models/migrations/20240203164833_grpc.sql:25", "has": "CREATE TABLE grpc_connections"}]` |  |  |  |  |  |  |
| WebSocket request | entità |  | Workspace database | Workspace database | A saved WebSocket request. | crates/yaak-models/src/queries/websocket_requests.rs, store:db.sqlite/websocket_requests | `[{"at": "crates/yaak-models/migrations/20250128155623_websockets.sql:1", "has": "CREATE TABLE websocket_requests"}]` |  |  |  |  |  |  |
| WebSocket connection | entità |  | Workspace database | Workspace database | One WebSocket connection with its messages. | crates/yaak-models/src/queries/websocket_connections.rs, crates/yaak-models/src/queries/websocket_events.rs, store:db.sqlite/websocket_connections, store:db.sqlite/websocket_events | `[{"at": "crates/yaak-models/migrations/20250128155623_websockets.sql:26", "has": "CREATE TABLE websocket_connections"}]` |  |  |  |  |  |  |
| Cookie jar | entità |  | Workspace database | Workspace database | The cookies kept between requests of a workspace. | crates/yaak-models/src/queries/cookie_jars.rs, store:db.sqlite/cookie_jars | `[{"at": "crates/yaak-models/migrations/20240127013915_cookies.sql:1", "has": "CREATE TABLE cookie_jars"}]` |  |  |  |  |  |  |
| Plugin | entità |  | Workspace database | Workspace database | An installed plugin and where it lives. | crates/yaak-models/src/queries/plugins.rs, store:db.sqlite/plugins | `[{"at": "crates/yaak-models/migrations/20240829131004_plugins.sql:1", "has": "CREATE TABLE plugins"}]` |  |  |  |  |  |  |
| Sync state | entità |  | Workspace database | Workspace database | The last synced checksum of each model file. | crates/yaak-models/src/queries/sync_states.rs, store:db.sqlite/sync_states | `[{"at": "crates/yaak-models/migrations/20250102141937_sync.sql:4", "has": "CREATE TABLE sync_states"}]` |  |  |  |  |  |  |
| GraphQL introspection | entità |  | Workspace database | Workspace database | The cached introspection schema of a GraphQL request. | crates/yaak-models/src/queries/graphql_introspections.rs, store:db.sqlite/graphql_introspections | `[{"at": "crates/yaak-models/migrations/20250530174021_graphql-introspection.sql:6", "has": "CREATE TABLE graphql_introspections"}]` |  |  |  |  |  |  |
| Key value | entità |  | Workspace database | Workspace database | Small app state by namespace and key, such as the licence activation and seen announcements. | crates/yaak-models/src/queries/key_values.rs, store:db.sqlite/key_values | `[{"at": "crates/yaak-models/migrations/20230225181302_init.sql:1", "has": "CREATE TABLE key_values"}]` |  |  |  |  |  |  |
| Proxy interface | applicazione |  | Yaak | Mac | The React page of the HTTP debugging proxy: traffic list, flow detail, search, settings and saving to Yaak. | apps/yaak-proxy | `[{"at": "apps/yaak-proxy/main.tsx:43", "has": "createRoot("}, {"at": "apps/yaak-proxy/lib/rpc.ts:10", "has": "command<Res<K>>(\"rpc\""}]` |  |  |  |  |  |  |
| Traffic list | schermata |  | Proxy interface | Mac | The live list of captured flows with search, saved queries and filter history. | apps/yaak-proxy/components/FlowList.tsx, apps/yaak-proxy/components/FlowCard.tsx, apps/yaak-proxy/components/SearchBar.tsx, apps/yaak-proxy/components/Sidebar.tsx, apps/yaak-proxy/lib/store.ts | `[{"at": "apps/yaak-proxy/components/FlowList.tsx:105", "has": "export function FlowList"}, {"at": "apps/yaak-proxy/lib/store.ts:517", "has": "listen(\"model_write\""}]` |  |  |  |  |  |  |
| Flow detail | schermata |  | Proxy interface | Mac | One captured flow: request, response, bodies, messages, and the HTTPS decryption card. | apps/yaak-proxy/components/FlowDetail.tsx, apps/yaak-proxy/components/FlowInfo.tsx, apps/yaak-proxy/components/FlowMessages.tsx, apps/yaak-proxy/components/FlowBodyViewer.tsx, apps/yaak-proxy/components/EncryptedCard.tsx, apps/yaak-proxy/hooks/useDecrypt.tsx | `[{"at": "apps/yaak-proxy/components/FlowDetail.tsx:14", "has": "export function FlowDetail"}, {"at": "apps/yaak-proxy/components/EncryptedCard.tsx:40", "has": "export function EncryptedCard"}]` |  |  |  |  |  |  |
| Proxy settings | schermata |  | Proxy interface | Mac | Port, HTTP version, traffic retention, decryption list and the privileged helper. | apps/yaak-proxy/components/Settings.tsx, apps/yaak-proxy/components/SettingsProxy.tsx, apps/yaak-proxy/components/DecryptListEditor.tsx, apps/yaak-proxy/components/HelperDialog.tsx | `[{"at": "apps/yaak-proxy/components/Settings.tsx:118", "has": "export function SettingsContent"}]` |  |  |  |  |  |  |
| Save to Yaak dialog | schermata |  | Proxy interface | Mac | Saves a captured flow as a request in a Yaak workspace. | apps/yaak-proxy/components/SaveDialog.tsx | `[{"at": "apps/yaak-proxy/components/SaveDialog.tsx:31", "has": "export function SaveDialog()"}]` |  |  |  |  |  |  |
| First run | schermata |  | Proxy interface | Mac | The first screen that takes over the system proxy. | apps/yaak-proxy/components/FirstRun.tsx, apps/yaak-proxy/components/TakeOverBanner.tsx | `[{"at": "apps/yaak-proxy/components/FirstRun.tsx:18", "has": "export function FirstRun()"}]` |  |  |  |  |  |  |
| Proxy shell | applicazione |  | Yaak | Mac | The Tauri v2 host of the proxy app: its `rpc` command over the proxy library's router, events to the page, menus and updates. | crates-tauri/yaak-app-proxy | `[{"at": "crates-tauri/yaak-app-proxy/src/main.rs:9", "has": "tauri_app_proxy_lib::run()"}, {"at": "crates-tauri/yaak-app-proxy/src/lib.rs:167", "has": "router.dispatch(&cmd, payload, &ctx)"}]` |  |  |  |  |  |  |
| Proxy engine | servizio o API |  | Yaak |  | The proxy library: starts the intercepting proxy, records flows, answers the 66 proxy commands and runs the local control API. | crates-proxy/yaak-proxy-lib, crates/yaak-proxy | `[{"at": "crates-proxy/yaak-proxy-lib/src/lib.rs:4199", "has": "define_rpc!"}, {"at": "crates-proxy/yaak-proxy-lib/src/lib.rs:518", "has": "yaak_proxy::start_proxy(config)"}]` |  |  |  |  |  |  |
| Intercepting proxy | gateway |  | Proxy engine |  | The HTTP and HTTPS proxy on 127.0.0.1 that relays traffic, decrypts allowed hosts with its own CA and emits proxy events. | crates/yaak-proxy | `[{"at": "crates/yaak-proxy/src/lib.rs:537", "has": "pub fn start_proxy("}, {"at": "crates/yaak-proxy/src/lib.rs:582", "has": "TcpListener::bind"}]` |  |  |  |  |  |  |
| Control API | servizio o API |  | Proxy engine |  | A local JSON API on a random port behind a bearer token written to control.json, so scripts and agents can drive the proxy. | crates-proxy/yaak-proxy-lib/src/control.rs | `[{"at": "crates-proxy/yaak-proxy-lib/src/control.rs:300", "has": "pub fn start"}, {"at": "crates-proxy/yaak-proxy-lib/src/control.rs:523", "has": "[\"status\"]"}]` |  | GET /status, POST /start, POST /stop, POST /recording, GET /decrypt, PUT /decrypt, GET /flows, POST /flows/clear, GET /flows/{id}, GET /har, GET /ca, POST /ca/trust, GET /system-proxy, POST /system-proxy, GET /workspaces |  |  |  |  |
| Proxy database | database |  | Yaak | Proxy engine | `proxy.db` and its blobs file in the proxy's data directory. | crates-proxy/yaak-proxy-lib/migrations, crates-proxy/yaak-proxy-lib/src/db.rs | `[{"at": "crates-proxy/yaak-proxy-lib/src/db.rs:22", "has": "\"proxy.db\""}]` | crates-proxy/yaak-proxy-lib/src/db.rs:22 |  |  |  |  |  |
| Flow | entità |  | Proxy database | Proxy database | One captured exchange: request, response and timing. | crates-proxy/yaak-proxy-lib/src/flows.rs, store:proxy.db/flows | `[{"at": "crates-proxy/yaak-proxy-lib/migrations/00000002_flows.sql:3", "has": "CREATE TABLE flows"}]` |  |  |  |  |  |  |
| Flow message | entità |  | Proxy database | Proxy database | A streamed message of a flow (WebSocket, SSE, gRPC). | crates-proxy/yaak-proxy-lib/src/messages.rs, store:proxy.db/flow_messages | `[{"at": "crates-proxy/yaak-proxy-lib/migrations/00000006_flow_messages.sql:12", "has": "CREATE TABLE flow_messages"}]` |  |  |  |  |  |  |
| gRPC schema | entità |  | Proxy database | Proxy database | A gRPC descriptor set used to decode captured gRPC messages. | crates-proxy/yaak-proxy-lib/src/grpc.rs, store:proxy.db/grpc_schemas | `[{"at": "crates-proxy/yaak-proxy-lib/migrations/00000006_flow_messages.sql:34", "has": "CREATE TABLE grpc_schemas"}]` |  |  |  |  |  |  |
| Saved query | entità |  | Proxy database | Proxy database | A named search of the traffic list. | crates-proxy/yaak-proxy-lib/src/saved_queries.rs, store:proxy.db/saved_queries | `[{"at": "crates-proxy/yaak-proxy-lib/migrations/00000012_search.sql:5", "has": "CREATE TABLE saved_queries"}]` |  |  |  |  |  |  |
| Filter history | entità |  | Proxy database | Proxy database | Past searches and the last filter of each window. | crates-proxy/yaak-proxy-lib/src/filter_history.rs, store:proxy.db/filter_history, store:proxy.db/last_filter | `[{"at": "crates-proxy/yaak-proxy-lib/migrations/00000014_filter_history.sql:2", "has": "CREATE TABLE filter_history"}]` |  |  |  |  |  |  |
| Proxy helper | servizio o API |  | Yaak | Mac | The macOS privileged helper daemon that changes the system proxy settings for the proxy app. | crates-tauri/yaak-proxy-helper | `[{"at": "crates-tauri/yaak-proxy-helper/src/main.rs:3", "has": "yaak_proxy_helper::daemon::run()"}]` |  |  |  |  |  |  |
| CLI | applicazione |  | Yaak | Mac, Windows PC, Linux PC | The `yaak` command: send requests, manage workspaces, import and export, sign in, build and publish plugins, and serve MCP; distributed on npm as per-platform binaries. | crates-cli/yaak-cli, npm/cli, npm/cli-darwin-arm64, npm/cli-darwin-x64, npm/cli-linux-arm64, npm/cli-linux-x64, npm/cli-win32-arm64, npm/cli-win32-x64 | `[{"at": "crates-cli/yaak-cli/src/main.rs:28", "has": "async fn main()"}, {"at": "crates-cli/yaak-cli/src/cli.rs:72", "has": "Send(SendArgs)"}]` |  |  |  |  |  |  |
| MCP server | servizio o API |  | CLI |  | The MCP tools over Yaak's workspaces and requests, served by `yaak mcp` on stdio or streamable HTTP. | crates/yaak-mcp | `[{"at": "crates/yaak-mcp/src/server.rs:152", "has": "name = \"send_http_request\""}, {"at": "crates/yaak-mcp/src/http.rs:21", "has": "\"/mcp\""}]` |  | POST /mcp |  |  |  |  |
| Send server | servizio o API |  | Yaak |  | The stateless Axum server of the browser tier: executes a rendered request for a browser tab and streams back events, response, body and cookies; can also serve the built page. | crates-server/yaak-web, Dockerfile.web | `[{"at": "crates-server/yaak-web/src/lib.rs:90", "has": "\"/v1/http/send\""}, {"at": "crates-server/yaak-web/src/main.rs:9", "has": "async fn main()"}]` |  | GET /v1/health, POST /v1/http/send |  |  |  |  |
| Playground API | servizio o API |  | Yaak |  | A demo REST API with fake users, todos and posts to try requests against. | crates-server/yaak-playground, Dockerfile.playground | `[{"at": "crates-server/yaak-playground/src/lib.rs:75", "has": ".route(\"/\", get(index))"}, {"at": "crates-server/yaak-playground/src/main.rs:7", "has": "async fn main()"}]` |  | GET /, GET /health, GET /openapi.json, GET /users, GET /users/:id, GET /users/:id/todos, GET /todos, GET /posts, POST /posts, GET /posts/:id, PUT /posts/:id, PATCH /posts/:id, DELETE /posts/:id, POST /auth/token, GET /auth/me, POST /auth/session, GET /auth/session, DELETE /auth/session |  |  |  |  |
| Plugin runtime | servizio o API |  | Yaak |  | The Node process that loads plugins and answers the plugin host's events over a websocket. | packages/plugin-runtime, packages/plugin-runtime-types | `[{"at": "packages/plugin-runtime/src/index.ts:19", "has": "new WebSocket("}, {"at": "packages/plugin-runtime/src/PluginInstance.ts:535", "has": "require(id).plugin"}]` |  |  |  |  |  |  |
| Bundled plugins | funzionalità |  | Yaak |  | The TypeScript plugins shipped with the app: importers, authentication, template functions, request actions, themes, and external ones (faker, httpsnippet, mcp-server). | plugins, plugins-external | `[{"at": "plugins/importer-postman/src/index.ts:56", "has": "export const plugin: PluginDefinition"}]` |  |  |  |  |  |  |
| Importers | funzionalità |  | Bundled plugins |  | Plugins that turn Postman, Insomnia, OpenAPI, Bruno, cURL and Yaak exports into workspace resources. | plugins/importer-bruno, plugins/importer-curl, plugins/importer-insomnia, plugins/importer-openapi, plugins/importer-postman, plugins/importer-postman-environment, plugins/importer-yaak | `[{"at": "plugins/importer-postman/src/index.ts:57", "has": "importer:"}]` |  |  |  |  |  |  |
| Authentication plugins | funzionalità |  | Bundled plugins |  | Plugins that sign or authorise outgoing requests. | plugins/auth-apikey, plugins/auth-aws, plugins/auth-basic, plugins/auth-bearer, plugins/auth-digest, plugins/auth-jwt, plugins/auth-ntlm, plugins/auth-oauth1, plugins/auth-oauth2 | `[{"at": "plugins/auth-oauth2/src/index.ts:94", "has": "authentication:"}]` |  |  |  |  |  |  |
| Template function plugins | funzionalità |  | Bundled plugins |  | Plugins that compute template tag values. | plugins/template-function-1password, plugins/template-function-cookie, plugins/template-function-ctx, plugins/template-function-encode, plugins/template-function-fs, plugins/template-function-hash, plugins/template-function-json, plugins/template-function-prompt, plugins/template-function-random, plugins/template-function-regex, plugins/template-function-request, plugins/template-function-response, plugins/template-function-timestamp, plugins/template-function-uuid, plugins/template-function-xml | `[{"at": "plugins/template-function-uuid/src/index.ts:5", "has": "templateFunctions:"}]` |  |  |  |  |  |  |
| Shared UI kit | funzionalità |  | Yaak |  | The React components, themes, Tailwind preset, model store and helpers shared by the two pages. | packages/ui, packages/theme, packages/tailwind-config, packages/common-lib, packages/model-store | `[{"at": "packages/ui/package.json:2", "has": "@yaakapp-internal/ui"}]` |  |  |  |  |  |  |
| Build and release automation | funzionalità |  | Yaak | GitHub Actions | CI checks, release workflows for the apps, CLI, npm API and web image, Flathub packaging and the dev scripts. | .github/workflows, scripts, flatpak, .vite-hooks | `[{"at": ".github/workflows/ci.yml:7", "has": "name: Lint and Test"}]` |  |  |  |  |  |  |
| Developer | attore | external |  |  | A person who builds and tests APIs with Yaak or inspects traffic with the proxy. |  | `[{"at": "apps/yaak-client/components/HttpRequestPane.tsx:302", "has": "sendRequest(activeRequest.id"}]` | README.md, apps/yaak-client/components/HttpRequestPane.tsx:302 |  |  |  |  |  |
| Plugin author | attore | external |  |  | A person who builds and publishes Yaak plugins with the CLI. |  | `[{"at": "crates-cli/yaak-cli/src/cli.rs:55", "has": "Plugin(PluginArgs)"}]` | crates-cli/yaak-cli/src/cli.rs:55 |  |  |  |  |  |
| Maintainer | attore | external |  |  | A person who pushes to the repository and opens pull requests. |  | `[{"at": ".github/workflows/ci.yml:2", "has": "pull_request"}]` | .github/workflows/ci.yml:2 |  |  |  |  |  |
| AI agent | applicazione | external |  |  | An MCP client such as a coding assistant that lists workspaces and sends requests through `yaak mcp`. |  | `[{"at": "crates/yaak-mcp/src/lib.rs:2", "has": "stdio by default"}]` | crates/yaak-mcp/src/lib.rs:2, crates-cli/yaak-cli/src/commands/mcp.rs:52 |  | piattaforma di integrazione | coding agent that drives Yaak's workspaces and requests | MCP over stdio or streamable HTTP |  |
| Proxied applications | applicazione | external |  |  | Browsers and other programs on the machine whose requests go through the proxy. |  | `[{"at": "crates/yaak-proxy/src/lib.rs:596", "has": "listener.accept()"}]` | crates/yaak-proxy/src/lib.rs:596 |  | piattaforma di integrazione | programs whose traffic is captured | HTTP and HTTPS through the local proxy port |  |
| Target APIs | servizio o API | external |  |  | Any server the developer sends requests to, or that a proxied application talks to. |  | `[{"at": "crates/yaak/src/send.rs:740", "has": "executor.send(sendable_request"}]` | crates/yaak/src/send.rs:740, crates/yaak-grpc/src/manager.rs:127, crates/yaak-ws/src/connect.rs:36 |  | piattaforma di integrazione | the APIs under test | HTTP, GraphQL, gRPC and WebSocket requests |  |
| Git remote | servizio o API | external |  |  | The remote repository of a workspace's sync folder. |  | `[{"at": "crates/yaak-git/src/push.rs:36", "has": "\"push\", &remote_name"}]` | crates/yaak-git/src/push.rs:36 |  | piattaforma di integrazione | shared repository of a synced workspace | git fetch, pull and push |  |
| Yaak API | servizio o API | external |  |  | api.yaak.app: plugin search, download and publish, in-app feedback and the CLI's account check. |  | `[{"at": "crates/yaak-plugins/src/api.rs:94", "has": "api.yaak.app/api/v1/plugins"}]` | crates/yaak-plugins/src/api.rs:94, crates-tauri/yaak-app-client/src/feedback.rs:65, crates-cli/yaak-cli/src/commands/auth.rs:42 |  | provider | plugin registry, feedback and account API | HTTPS API calls |  |
| Yaak license server | servizio o API | external |  |  | license.yaak.app: activates, checks and deactivates licences. |  | `[{"at": "crates-tauri/yaak-license/src/license.rs:255", "has": "license.yaak.app"}]` | crates-tauri/yaak-license/src/license.rs:255 |  | provider | commercial licence activation | HTTPS API calls |  |
| Yaak notification feed | servizio o API | external |  |  | notify.yaak.app: announcements for the running version. |  | `[{"at": "crates-tauri/yaak-app-client/src/notifications.rs:109", "has": "notify.yaak.app/notifications"}]` | crates-tauri/yaak-app-client/src/notifications.rs:109 |  | provider | in-app announcements | HTTPS GET on window focus |  |
| Yaak update server | servizio o API | external |  |  | update.yaak.app: update checks of the client, the proxy and the CLI. |  | `[{"at": "crates-tauri/yaak-app-proxy/src/updates.rs:23", "has": "update.yaak.app/proxy/check"}]` | crates-tauri/yaak-app-client/tauri.release.conf.json:19, crates-tauri/yaak-app-proxy/src/updates.rs:23, crates-cli/yaak-cli/src/version_check.rs:151 |  | provider | app and proxy updates | Tauri updater endpoint |  |
| GitHub Actions | servizio o API | external |  |  | Runs the lint and test workflow and the release workflows. |  | `[{"at": ".github/workflows/ci.yml:14", "has": "macos-latest"}]` | .github/workflows/ci.yml:7 |  | provider | continuous integration and releases | workflow files run on push and pull request | github.actions |
| Mac | dispositivo | external |  |  | A Mac running the client, the proxy and its helper. |  | `[{"at": "crates-tauri/yaak-app-client/tauri.release.conf.json:34", "has": "\"macOS\""}]` | crates-tauri/yaak-app-client/tauri.release.conf.json:34, crates-tauri/yaak-app-proxy/tauri.bundle.conf.json:11 |  |  |  |  |  |
| Windows PC | dispositivo | external |  |  | A Windows PC running the client. |  | `[{"at": "crates-tauri/yaak-app-client/tauri.release.conf.json:40", "has": "\"windows\""}]` | crates-tauri/yaak-app-client/tauri.release.conf.json:40 |  |  |  |  |  |
| Linux PC | dispositivo | external |  |  | A Linux PC running the client (deb, rpm, AppImage, Flatpak). |  | `[{"at": "crates-tauri/yaak-app-client/tauri.release.conf.json:33", "has": "\"appimage\""}]` | crates-tauri/yaak-app-client/tauri.release.conf.json:43, flatpak/app.yaak.Yaak.metainfo.xml |  |  |  |  |  |
| Browser | dispositivo | external |  |  | A web browser tab running the client's web build, and the browser the CLI opens to sign in. |  | `[{"at": "apps/yaak-client/vite.config.ts:32", "has": "web.yaak.app"}]` | apps/yaak-client/vite.config.ts:32, packages/platform/src/web/worker.ts:99 |  |  |  |  |  |

## 4. Flows

### HTTP request sending from the desktop app

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Developer, Request editor, Tauri bridge, Command router, HTTP request, Environment, Cookie jar, HTTP sender, Template engine, Plugin host, Plugin runtime, Authentication plugins, Target APIs, HTTP response, Response body files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Request editor | Send action of an HTTP request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | HTTP response | new response row with status, headers and body path |
| state change | Cookie jar | cookies stored from the response |
| shown value | Request editor | response pane with status, headers and body |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Request editor | send action on the active request | attiva | apps/yaak-client/components/HttpRequestPane.tsx:302 | sendRequest(activeRequest.id |
| 2 | Request editor | Tauri bridge | cmd_send_http_request with request and environment ids | chiama | apps/yaak-client/hooks/useSendAnyHttpRequest.ts:20 | rpc("cmd_send_http_request" |
| 3 | Tauri bridge | Command router | rpc envelope with command name and payload | chiama | packages/platform/src/tauri/index.ts:104 | invoke<T>("rpc" |
| 4 | HTTP request | Command router | stored request | legge | crates-tauri/yaak-app-client/src/lib.rs:1088 | get_http_request(&request_id) |
| 5 | Environment | Command router | selected environment | legge | crates-tauri/yaak-app-client/src/lib.rs:1111 | get_environment(id) |
| 6 | Cookie jar | Command router | selected cookie jar | legge | crates-tauri/yaak-app-client/src/lib.rs:1122 | get_cookie_jar(id) |
| 7 | Command router | HTTP sender | request, environment, cookie jar and response folder | chiama | crates-tauri/yaak-app-client/src/http_request.rs:158 | send_http_request_with_plugins(SendHttpRequestWithPluginsParams |
| 8 | HTTP sender | Template engine | request fields with template tags | chiama | crates/yaak/src/send.rs:594 | render_http_request( |
| 9 | HTTP sender | Plugin host | authentication type and request to sign | chiama | crates/yaak/src/send.rs:1171 | .call_http_authentication(plugin_context, authentication_type, req) |
| 10 | Plugin host | Plugin runtime | plugin event over the local websocket | trasferisce | crates/yaak-plugins/src/manager.rs:455 | plugin.send(&event).await |
| 11 | Plugin runtime | Authentication plugins | call_http_authentication_request | chiama | packages/plugin-runtime/src/PluginInstance.ts:366 | call_http_authentication_request |
| 12 | HTTP sender | Target APIs | rendered HTTP request | trasferisce | crates/yaak/src/send.rs:740 | executor.send(sendable_request |
| 13 | HTTP sender | HTTP response | response status, headers and timing | scrive | crates/yaak/src/send.rs:649 | tx.upsert_http_response( |
| 14 | HTTP sender | Response body files | response body chunks | scrive | crates/yaak/src/send.rs:870 | file.write_all(chunk) |
| 15 | HTTP sender | Cookie jar | cookies set by the response | scrive | crates/yaak/src/send.rs:535 | persist_cookies_after_send |
| 16 | Response body files | Command router | response body for the viewer | legge | crates-tauri/yaak-app-client/src/lib.rs:1001 | read_response_body(&body_path |
| 17 | Command router | Request editor | filtered response body | trasferisce | apps/yaak-client/lib/responseBody.ts:23 | rpc<FilterResponse>("cmd_http_response_body" |

### HTTP request sending from a browser tab

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Developer, Request editor, Browser worker, Browser database, Send server, Target APIs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Request editor | Send action of an HTTP request in the web build |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Browser database | response and cookies stored in SQLite over IndexedDB |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Request editor | send action on the active request | attiva | apps/yaak-client/components/HttpRequestPane.tsx:302 | sendRequest(activeRequest.id |
| 2 | Request editor | Browser worker | cmd_send_http_request run by the web command table | chiama | packages/platform/src/web/index.ts:340 | runCommand(cmd, payload ?? {}, db) |
| 3 | Browser worker | Send server | prepared request with cookies | chiama | packages/platform/src/web/send.ts:119 | fetch(serverSendUrl() |
| 4 | Send server | Target APIs | HTTP request | trasferisce | crates-server/yaak-web/src/send.rs:226 | .execute_with_cancellation(self.sendable |
| 5 | Send server | Browser worker | streamed events, response, body and cookies | trasferisce | crates-server/yaak-web/src/lib.rs:257 | prepared.run(tx).await |
| 6 | Browser worker | Browser database | response model | scrive | packages/platform/src/web/send.ts:255 | this.db.rpc<string>("models_upsert" |
| 7 | Browser worker | Browser database | cookies returned by the server | scrive | packages/platform/src/web/send.ts:189 | await persistCookies(db |

### gRPC call

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Request editor, Tauri bridge, Command router, gRPC request, gRPC client, gRPC connection, Target APIs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Request editor | Send action of a gRPC request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | gRPC connection | connection and its events stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Request editor | send action on a gRPC request | attiva | apps/yaak-client/components/GrpcConnectionLayout.tsx:95 | onGo={grpc.go.mutate} |
| 2 | Request editor | Tauri bridge | cmd_grpc_reflect with proto files | chiama | apps/yaak-client/hooks/useGrpc.ts:64 | rpc("cmd_grpc_reflect" |
| 3 | Request editor | Tauri bridge | cmd_grpc_go with request and environment ids | chiama | apps/yaak-client/hooks/useGrpc.ts:28 | rpc<void>("cmd_grpc_go" |
| 4 | Tauri bridge | Command router | rpc envelope | chiama | packages/platform/src/tauri/index.ts:104 | invoke<T>("rpc" |
| 5 | gRPC request | Command router | stored gRPC request | legge | crates-tauri/yaak-app-client/src/lib.rs:302 | get_grpc_request(request_id) |
| 6 | Command router | gRPC client | service list request | chiama | crates-tauri/yaak-app-client/src/lib.rs:281 | .services( |
| 7 | gRPC client | Target APIs | server reflection request | trasferisce | crates/yaak-grpc/src/client.rs:38 | ServerReflectionClient::with_origin( |
| 8 | Command router | gRPC connection | connection row | scrive | crates-tauri/yaak-app-client/src/lib.rs:335 | tx.upsert_grpc_connection( |
| 9 | Command router | gRPC client | connect to the endpoint | chiama | crates-tauri/yaak-app-client/src/lib.rs:378 | .connect( |
| 10 | Command router | gRPC client | unary call with message and metadata | chiama | crates-tauri/yaak-app-client/src/lib.rs:589 | .unary(&service, &method, &msg, &metadata |
| 11 | gRPC client | Target APIs | gRPC call | trasferisce | crates/yaak-grpc/src/manager.rs:127 | client.unary(req, path, codec) |
| 12 | Command router | gRPC connection | sent and received messages and status | scrive | crates-tauri/yaak-app-client/src/lib.rs:504 | tx.upsert_grpc_event( |

### WebSocket connection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Request editor, Tauri bridge, Command router, WebSocket request, WebSocket client, WebSocket connection, Target APIs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Request editor | Connect action of a WebSocket request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | WebSocket connection | connection and its messages stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Request editor | connect action | attiva | apps/yaak-client/components/WebsocketRequestPane.tsx:153 | await connectWebsocket({ |
| 2 | Request editor | Tauri bridge | cmd_ws_connect with request id | chiama | crates/yaak-ws/index.ts:19 | platform.rpc("cmd_ws_connect" |
| 3 | Tauri bridge | Command router | rpc envelope | chiama | packages/platform/src/tauri/index.ts:104 | invoke<T>("rpc" |
| 4 | WebSocket request | Command router | stored WebSocket request | legge | crates-tauri/yaak-app-client/src/ws_ext.rs:149 | get_websocket_request(request_id) |
| 5 | Command router | WebSocket connection | connection row | scrive | crates-tauri/yaak-app-client/src/ws_ext.rs:176 | tx.upsert_websocket_connection( |
| 6 | Command router | WebSocket client | rendered URL and headers | chiama | crates-tauri/yaak-app-client/src/ws_ext.rs:318 | .connect( |
| 7 | WebSocket client | Target APIs | WebSocket handshake and frames | trasferisce | crates/yaak-ws/src/connect.rs:36 | connect_async_tls_with_config( |
| 8 | Command router | WebSocket connection | sent and received messages | scrive | crates-tauri/yaak-app-client/src/ws_ext.rs:102 | tx.upsert_websocket_event( |

### GraphQL schema introspection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Request editor, Tauri bridge, Command router, HTTP sender, Target APIs, GraphQL introspection |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Request editor | GraphQL editor of a request asks for its schema |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GraphQL introspection | schema cached for autocomplete and docs |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Request editor | Tauri bridge | ephemeral introspection request | chiama | apps/yaak-client/lib/sendEphemeralRequest.ts:12 | rpc("cmd_send_ephemeral_request" |
| 2 | Tauri bridge | Command router | rpc envelope | chiama | packages/platform/src/tauri/index.ts:104 | invoke<T>("rpc" |
| 3 | Command router | HTTP sender | unsaved request with a throwaway response | chiama | crates-tauri/yaak-app-client/src/lib.rs:970 | send_http_request(&window, &request, &response |
| 4 | HTTP sender | Target APIs | introspection query | trasferisce | crates/yaak/src/send.rs:740 | executor.send(sendable_request |
| 5 | Request editor | Tauri bridge | introspected schema | chiama | apps/yaak-client/hooks/useIntrospectGraphQL.ts:42 | models_upsert_graphql_introspection |
| 6 | Command router | GraphQL introspection | schema of the request | scrive | crates/yaak-commands/src/models.rs:80 | tx.upsert_graphql_introspection( |

### Data import through importer plugins

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, dati |
| nodes | Import dialog, Tauri bridge, Command router, Plugin host, Plugin runtime, Importers, Workspace |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Import dialog | Import of a file or URL |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Workspace | imported resources stored in the workspace database |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Import dialog | Tauri bridge | cmd_import_data with files or URLs | chiama | apps/yaak-client/lib/importData.tsx:24 | rpc<ImportPlan>("cmd_import_data" |
| 2 | Tauri bridge | Command router | rpc envelope | chiama | packages/platform/src/tauri/index.ts:104 | invoke<T>("rpc" |
| 3 | Command router | Plugin host | file contents to convert | chiama | crates/yaak/src/import.rs:34 | params.plugin_manager.import_input( |
| 4 | Plugin host | Plugin runtime | import_request event | trasferisce | crates/yaak-plugins/src/manager.rs:1105 | InternalEventPayload::ImportRequest |
| 5 | Plugin runtime | Importers | file contents | chiama | packages/plugin-runtime/src/PluginInstance.ts:163 | payload.type === "import_request" |
| 6 | Import dialog | Tauri bridge | cmd_commit_import with the reviewed plan | chiama | apps/yaak-client/lib/importData.tsx:69 | rpc<BatchUpsertResult>("cmd_commit_import" |
| 7 | Command router | Workspace | imported workspaces, folders, environments and requests | scrive | crates/yaak/src/import.rs:874 | db.batch_upsert( |

### Template rendering with plugin functions

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Request editor, Tauri bridge, Command router, Template engine, Plugin host, Plugin runtime, Template function plugins |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Request editor | Preview of a template tag in an editor |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Request editor | rendered value of the template |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Request editor | Tauri bridge | template text to preview | chiama | apps/yaak-client/hooks/useRenderTemplate.ts:52 | rpc("cmd_render_template" |
| 2 | Tauri bridge | Command router | rpc envelope | chiama | packages/platform/src/tauri/index.ts:104 | invoke<T>("rpc" |
| 3 | Command router | Template engine | template and environment chain | chiama | crates/yaak-commands/src/templates.rs:34 | render_template(&req.template, environment_chain |
| 4 | Template engine | Plugin host | template function name and arguments | chiama | crates/yaak-plugins/src/template_callback.rs:65 | .call_template_function( |
| 5 | Plugin host | Plugin runtime | call_template_function_request event | trasferisce | crates/yaak-plugins/src/manager.rs:1061 | InternalEventPayload::CallTemplateFunctionRequest(req) |
| 6 | Plugin runtime | Template function plugins | function arguments | chiama | packages/plugin-runtime/src/PluginInstance.ts:453 | call_template_function_request |
| 7 | Plugin runtime | Plugin host | function result event | trasferisce | packages/plugin-runtime/src/index.ts:42 | ws.send(eventStr) |

### Plugin runtime start

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Client shell, Plugin host, Plugin runtime, Bundled plugins |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Client shell | desktop app start |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Plugin runtime | plugins loaded and connected to the plugin host |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Client shell | Plugin host | plugin manager with bundled plugin folder and Node binary | chiama | crates-tauri/yaak-app-client/src/plugins_ext.rs:348 | PluginManager::new( |
| 2 | Bundled plugins | Plugin host | bundled plugin folder | legge | crates-tauri/yaak-app-client/src/plugins_ext.rs:297 | resolve("vendored/plugins" |
| 3 | Plugin host | Plugin runtime | Node process started with the websocket port | attiva | crates/yaak-plugins/src/nodejs.rs:46 | cmd.spawn()? |
| 4 | Plugin runtime | Plugin host | websocket connection to the local plugin server | trasferisce | packages/plugin-runtime/src/index.ts:19 | new WebSocket( |
| 5 | Bundled plugins | Plugin runtime | plugin module | legge | packages/plugin-runtime/src/PluginInstance.ts:535 | require(id).plugin |

### Plugin installation from the registry

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Developer, Settings, Tauri bridge, Command router, Plugin host, Yaak API, Plugin |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | Install button in the plugins tab |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Plugin | plugin unpacked and registered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Settings | install action on a registry plugin | attiva | apps/yaak-client/components/Settings/SettingsPlugins.tsx:201 | installPlugin(name, null) |
| 2 | Settings | Tauri bridge | cmd_plugins_install with name and version | chiama | crates/yaak-plugins/index.ts:13 | platform.rpc<void>("cmd_plugins_install" |
| 3 | Tauri bridge | Command router | rpc envelope | chiama | packages/platform/src/tauri/index.ts:104 | invoke<T>("rpc" |
| 4 | Command router | Plugin host | plugin name and version | chiama | crates-tauri/yaak-app-client/src/plugins_ext.rs:186 | download_and_install( |
| 5 | Plugin host | Yaak API | plugin archive request | chiama | crates/yaak-plugins/src/install.rs:47 | download_plugin_archive(http_client |
| 6 | Plugin host | Plugin | installed plugin and its folder | scrive | crates/yaak-plugins/src/install.rs:73 | db.upsert_plugin( |

### Git commit and push of a synced workspace

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Developer, Git panel, Tauri bridge, Command router, Git integration, Workspace sync folder, Git remote |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Git panel | Commit or Commit and push in the commit dialog |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Git remote | branch updated on the remote |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Git panel | commit message | attiva | apps/yaak-client/components/git/GitCommitDialog.tsx:57 | commit.mutateAsync({ message }) |
| 2 | Git panel | Tauri bridge | cmd_git_commit with folder and message | chiama | crates/yaak-git/index.ts:254 | platform.rpc("cmd_git_commit" |
| 3 | Git panel | Tauri bridge | cmd_git_push with folder | chiama | crates/yaak-git/index.ts:171 | platform.rpc<PushResult>("cmd_git_push" |
| 4 | Tauri bridge | Command router | rpc envelope | chiama | packages/platform/src/tauri/index.ts:104 | invoke<T>("rpc" |
| 5 | Command router | Git integration | folder and commit message | chiama | crates-tauri/yaak-app-client/src/git_ext.rs:84 | git_commit(dir, message) |
| 6 | Git integration | Workspace sync folder | git commit of the staged files | scrive | crates/yaak-git/src/commit.rs:33 | "commit", "--message", message |
| 7 | Command router | Git integration | folder to push | chiama | crates-tauri/yaak-app-client/src/git_ext.rs:92 | git_push(dir) |
| 8 | Git integration | Git remote | current branch | trasferisce | crates/yaak-git/src/push.rs:36 | "push", &remote_name |

### Workspace filesystem sync

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Workspace view, Tauri bridge, Command router, Workspace, Workspace sync folder, Filesystem sync, Sync state |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Workspace sync folder | a file changes in the sync folder |
| controllo dell'interfaccia | Workspace view | sync workspace command |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Workspace sync folder | one file per model written |
| state change | Workspace | models updated from changed files |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Workspace sync folder | Filesystem sync | file change events | trasferisce | crates/yaak-sync/src/watch.rs:35 | notify::recommended_watcher(tx) |
| 2 | Filesystem sync | Workspace view | watch events that start a sync | trasferisce | apps/yaak-client/init/sync.ts:53 | watchWorkspaceFiles( |
| 3 | Workspace view | Tauri bridge | cmd_sync_calculate with workspace and folder | chiama | crates/yaak-sync/index.ts:9 | platform.rpc<SyncOp[]>("cmd_sync_calculate" |
| 4 | Tauri bridge | Command router | rpc envelope | chiama | packages/platform/src/tauri/index.ts:104 | invoke<T>("rpc" |
| 5 | Workspace | Command router | workspace models | legge | crates-tauri/yaak-app-client/src/sync_ext.rs:31 | get_db_candidates( |
| 6 | Workspace sync folder | Command router | model files on disk | legge | crates-tauri/yaak-app-client/src/sync_ext.rs:32 | get_fs_candidates(sync_dir |
| 7 | Workspace view | Tauri bridge | cmd_sync_apply with the computed operations | chiama | apps/yaak-client/commands/commands.tsx:85 | applySync(workspaceId, syncDir, ops) |
| 8 | Command router | Filesystem sync | sync operations | chiama | crates-tauri/yaak-app-client/src/sync_ext.rs:68 | apply_fs_sync_ops(workspace_id, sync_dir, sync_ops) |
| 9 | Filesystem sync | Workspace sync folder | model files | scrive | crates/yaak-sync/src/sync.rs:560 | write_sync_file(&abs_path |
| 10 | Filesystem sync | Workspace | models changed on disk | scrive | crates/yaak-sync/src/sync.rs:675 | db.batch_upsert( |
| 11 | Command router | Sync state | synced checksums | scrive | crates-tauri/yaak-app-client/src/sync_ext.rs:71 | apply_sync_state_ops(tx, workspace_id |

### Licence activation

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Developer, Settings, Tauri bridge, License check, Yaak license server, Key value |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | Activate in the licence tab |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Key value | activation stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Settings | licence key | attiva | apps/yaak-client/hooks/useSettingsView.ts:68 | activate.mutateAsync({ licenseKey }) |
| 2 | Settings | Tauri bridge | plugin:yaak-license\|activate | chiama | crates-tauri/yaak-license/index.ts:19 | platform.rpc("plugin:yaak-license\|activate" |
| 3 | Tauri bridge | License check | plugin command invoke | chiama | packages/platform/src/tauri/index.ts:102 | invoke<T>(cmd, payload) |
| 4 | License check | Yaak license server | licence key and app id | chiama | crates-tauri/yaak-license/src/license.rs:140 | build_url("/licenses/activate") |
| 5 | License check | Key value | activation id | scrive | crates-tauri/yaak-license/src/license.rs:153 | tx.set_key_value_str( |

### App update check

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Client shell, Client interface, Tauri bridge, Command router, Updater, Yaak update server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Client shell | a window gains focus |
| controllo dell'interfaccia | Client interface | Check for updates in the settings menu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Client interface | update offer or up-to-date message |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Client shell | Updater | window focus with auto-download and update mode settings | attiva | crates-tauri/yaak-app-client/src/lib.rs:1422 | .maybe_check(&w, settings.auto_download_updates, update_mode) |
| 2 | Client interface | Tauri bridge | cmd_check_for_updates | chiama | apps/yaak-client/hooks/useCheckForUpdates.tsx:12 | rpc("cmd_check_for_updates") |
| 3 | Tauri bridge | Command router | rpc envelope | chiama | packages/platform/src/tauri/index.ts:104 | invoke<T>("rpc" |
| 4 | Command router | Updater | user-triggered check | chiama | crates-tauri/yaak-app-client/src/lib.rs:1200 | .check_now(&window, update_mode |
| 5 | Updater | Yaak update server | current version and platform | chiama | crates-tauri/yaak-app-client/src/updates.rs:81 | .check() |

### Announcement notifications

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Client shell, Notifier, Yaak notification feed, Toasts, Tauri bridge, Command router, Key value |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Client shell | a window gains focus |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Toasts | announcement toast |
| state change | Key value | notification marked as seen |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Client shell | Notifier | window focus | attiva | crates-tauri/yaak-app-client/src/lib.rs:1438 | n.maybe_check(&w) |
| 2 | Notifier | Yaak notification feed | app version and platform | chiama | crates-tauri/yaak-app-client/src/notifications.rs:119 | req.send().await |
| 3 | Notifier | Toasts | notification event | trasferisce | crates-tauri/yaak-app-client/src/notifications.rs:136 | emit_to(window.label(), "notification" |
| 4 | Toasts | Tauri bridge | dismissed notification id | chiama | apps/yaak-client/lib/initGlobalListeners.tsx:263 | rpc("cmd_dismiss_notification" |
| 5 | Tauri bridge | Command router | rpc envelope | chiama | packages/platform/src/tauri/index.ts:104 | invoke<T>("rpc" |
| 6 | Command router | Notifier | seen notification id | chiama | crates-tauri/yaak-app-client/src/lib.rs:230 | .seen(&window, notification_id) |
| 7 | Notifier | Key value | seen notification ids | scrive | crates-tauri/yaak-app-client/src/notifications.rs:59 | set_key_value_raw( |

### In-app feedback

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Toasts, Tauri bridge, Command router, Feedback sender, Yaak API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Toasts | Send in the feedback toast |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Yaak API | feedback received |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Toasts | Tauri bridge | feature and feedback text | chiama | apps/yaak-client/components/FeedbackToast.tsx:34 | rpc("cmd_send_feedback" |
| 2 | Tauri bridge | Command router | rpc envelope | chiama | packages/platform/src/tauri/index.ts:104 | invoke<T>("rpc" |
| 3 | Command router | Feedback sender | feature and text | chiama | crates-tauri/yaak-app-client/src/lib.rs:221 | feedback::send_feedback(&app_handle, feature, text) |
| 4 | Feedback sender | Yaak API | feedback payload | chiama | crates-tauri/yaak-app-client/src/feedback.rs:44 | client.post(&url).json(&payload).send() |

### Proxy traffic capture

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Proxied applications, Intercepting proxy, Target APIs, Proxy engine, Flow, Proxy shell, Traffic list |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Intercepting proxy | a proxied application sends a request through the proxy port |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Flow | flow stored in proxy.db |
| shown value | Traffic list | new flow in the live list |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Proxied applications | Intercepting proxy | HTTP and HTTPS traffic on the proxy port | trasferisce | crates/yaak-proxy/src/lib.rs:596 | listener.accept() |
| 2 | Intercepting proxy | Target APIs | relayed request | trasferisce | crates/yaak-proxy/src/dial.rs:158 | TcpStream::connect(addr) |
| 3 | Intercepting proxy | Proxy engine | proxy events of each exchange | trasferisce | crates-proxy/yaak-proxy-lib/src/lib.rs:538 | run_event_loop(event_rx, sink) |
| 4 | Proxy engine | Flow | captured exchange | scrive | crates-proxy/yaak-proxy-lib/src/lib.rs:4142 | ctx.upsert(&flow, &UpdateSource::Background) |
| 5 | Proxy engine | Proxy shell | model_write event | trasferisce | crates-proxy/yaak-proxy-lib/src/lib.rs:4145 | self.events.emit("model_write" |
| 6 | Proxy shell | Traffic list | event forwarded to the page | trasferisce | crates-tauri/yaak-app-proxy/src/lib.rs:232 | app_handle.emit(event.event, event.payload) |

### Saving a captured flow to a Yaak workspace

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, dati |
| nodes | Save to Yaak dialog, Proxy shell, Proxy engine, Workspace, HTTP request |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Save to Yaak dialog | Save in the save dialog |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | HTTP request | new request in the chosen Yaak workspace |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Save to Yaak dialog | Proxy shell | save_flow with flow and workspace | chiama | apps/yaak-proxy/components/SaveDialog.tsx:75 | useRpcMutation("save_flow") |
| 2 | Proxy shell | Proxy engine | command dispatched to the proxy router | chiama | crates-tauri/yaak-app-proxy/src/lib.rs:167 | router.dispatch(&cmd, payload, &ctx) |
| 3 | Workspace | Proxy engine | workspaces of the Yaak client database | legge | crates-proxy/yaak-proxy-lib/src/save.rs:90 | db.list_workspaces() |
| 4 | Proxy engine | HTTP request | request built from the flow | scrive | crates-proxy/yaak-proxy-lib/src/save.rs:143 | tx.upsert_http_request(&request, &UpdateSource::Sync) |

### HTTPS decryption certificate trust

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Flow detail, Proxy shell, Proxy engine, Mac |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Flow detail | Trust action on the encrypted flow card |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Mac | proxy CA trusted by the system keychain |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Flow detail | Proxy shell | ca_trust | chiama | apps/yaak-proxy/hooks/useDecrypt.tsx:40 | useRpcMutation("ca_trust" |
| 2 | Proxy shell | Proxy engine | command dispatched to the proxy router | chiama | crates-tauri/yaak-app-proxy/src/lib.rs:167 | router.dispatch(&cmd, payload, &ctx) |
| 3 | Proxy engine | Mac | proxy CA certificate added as trusted | scrive | crates-proxy/yaak-proxy-lib/src/ca.rs:58 | "add-trusted-cert" |

### System proxy takeover

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | First run, Proxy shell, Proxy engine, Proxy helper, Mac |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | First run | take over the system proxy |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Mac | system traffic routed through the proxy |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | First run | Proxy shell | take_over | chiama | apps/yaak-proxy/components/FirstRun.tsx:24 | useRpcMutation("take_over") |
| 2 | Proxy shell | Proxy engine | command dispatched to the proxy router | chiama | crates-tauri/yaak-app-proxy/src/lib.rs:167 | router.dispatch(&cmd, payload, &ctx) |
| 3 | Proxy engine | Proxy helper | enable and port over the helper socket | chiama | crates-proxy/yaak-proxy-lib/src/macos.rs:336 | crate::helper::set(enabled, port) |
| 4 | Proxy helper | Mac | web and secure web proxy settings | scrive | crates-tauri/yaak-proxy-helper/src/networksetup.rs:360 | Command::new(NETWORKSETUP) |

### Request sending from an AI agent over MCP

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | AI agent, MCP server, CLI, Workspace, HTTP sender, Target APIs, HTTP response |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | MCP server | MCP tool call over stdio or streamable HTTP |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | AI agent | response returned as the tool result |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | AI agent | MCP server | send_http_request tool call | chiama | crates/yaak-mcp/src/server.rs:152 | name = "send_http_request" |
| 2 | Workspace | CLI | workspaces listed for the agent | legge | crates-cli/yaak-cli/src/commands/mcp.rs:118 | list_workspaces() |
| 3 | MCP server | CLI | workspace, request and environment | chiama | crates/yaak-mcp/src/server.rs:163 | self.host.send_http_request(&workspace.id, request, p.environment_id) |
| 4 | CLI | HTTP sender | request with plugins | chiama | crates-cli/yaak-cli/src/commands/mcp.rs:214 | send_http_request_with_plugins(SendHttpRequestWithPluginsParams |
| 5 | HTTP sender | Target APIs | rendered HTTP request | trasferisce | crates/yaak/src/send.rs:740 | executor.send(sendable_request |
| 6 | HTTP sender | HTTP response | response | scrive | crates/yaak/src/send.rs:649 | tx.upsert_http_response( |

### Request sending from the CLI

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, CLI, HTTP request, HTTP sender, Target APIs, HTTP response |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI | yaak send |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | HTTP response | response stored in the shared database |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | CLI | yaak send with a request id | attiva | crates-cli/yaak-cli/src/cli.rs:72 | Send(SendArgs) |
| 2 | HTTP request | CLI | stored request | legge | crates-cli/yaak-cli/src/commands/request.rs:605 | get_any_request(ctx, request_id) |
| 3 | CLI | HTTP sender | request id with plugins | chiama | crates-cli/yaak-cli/src/commands/request.rs:670 | send_http_request_by_id_with_plugins(SendHttpRequestByIdWithPluginsParams |
| 4 | HTTP sender | Target APIs | rendered HTTP request | trasferisce | crates/yaak/src/send.rs:740 | executor.send(sendable_request |
| 5 | HTTP sender | HTTP response | response | scrive | crates/yaak/src/send.rs:649 | tx.upsert_http_response( |

### CLI sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Developer, CLI, Browser, Yaak API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI | yaak auth login |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | CLI | signed in for plugin publishing |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | CLI | yaak auth login | attiva | crates-cli/yaak-cli/src/commands/auth.rs:82 | async fn login() |
| 2 | CLI | Browser | sign-in page address | attiva | crates-cli/yaak-cli/src/commands/auth.rs:101 | webbrowser::open( |
| 3 | Browser | CLI | redirect to the local callback | trasferisce | crates-cli/yaak-cli/src/commands/auth.rs:85 | TcpListener::bind("127.0.0.1:0") |
| 4 | CLI | Yaak API | OAuth authorization code exchanged for an access token | chiama | crates-cli/yaak-cli/src/commands/auth.rs:390 | .send() |

### Plugin publishing

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, devops |
| nodes | Plugin author, CLI, Yaak API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI | yaak plugin publish |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Yaak API | new plugin version in the registry |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Plugin author | CLI | yaak plugin publish | attiva | crates-cli/yaak-cli/src/cli.rs:55 | Plugin(PluginArgs) |
| 2 | CLI | Yaak API | plugin archive | chiama | crates-cli/yaak-cli/src/commands/plugin.rs:278 | .post(url) |

### Continuous integration checks

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, GitHub Actions, Build and release automation, Client interface, Core engine, CLI, Importers |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub Actions | push to main or pull request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub Actions | check result on the commit |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | GitHub Actions | push or pull request | attiva | .github/workflows/ci.yml:2 | pull_request |
| 2 | GitHub Actions | Build and release automation | test job | attiva | .github/workflows/ci.yml:12 | test: |
| 3 | Build and release automation | Client interface | lint and TypeScript tests | usa | .github/workflows/ci.yml:31 | vp test |
| 4 | Build and release automation | Core engine | Rust tests of the workspace | usa | .github/workflows/ci.yml:33 | cargo test --all |
| 5 | Build and release automation | CLI | CLI build | usa | .github/workflows/ci.yml:36 | cargo build -p yaak-cli |
| 6 | Build and release automation | Importers | OpenAPI round-trip test | usa | .github/workflows/ci.yml:37 | plugins/importer-openapi/tests/roundtrip.mjs |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | yes |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | yes |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| cargo-crate | crates/yaak | crates/yaak/Cargo.toml |
| cargo-crate | crates/yaak-api | crates/yaak-api/Cargo.toml |
| cargo-crate | crates/yaak-commands | crates/yaak-commands/Cargo.toml |
| cargo-crate | crates/yaak-common | crates/yaak-common/Cargo.toml |
| cargo-crate | crates/yaak-core | crates/yaak-core/Cargo.toml |
| cargo-crate | crates/yaak-crypto | crates/yaak-crypto/Cargo.toml |
| cargo-crate | crates/yaak-filter | crates/yaak-filter/Cargo.toml |
| cargo-crate | crates/yaak-git | crates/yaak-git/Cargo.toml |
| cargo-crate | crates/yaak-grpc | crates/yaak-grpc/Cargo.toml |
| cargo-crate | crates/yaak-http | crates/yaak-http/Cargo.toml |
| cargo-crate | crates/yaak-lifecycle | crates/yaak-lifecycle/Cargo.toml |
| cargo-crate | crates/yaak-mcp | crates/yaak-mcp/Cargo.toml |
| cargo-crate | crates/yaak-models | crates/yaak-models/Cargo.toml |
| cargo-crate | crates/yaak-plugins | crates/yaak-plugins/Cargo.toml |
| cargo-crate | crates/yaak-proxy | crates/yaak-proxy/Cargo.toml |
| cargo-crate | crates/yaak-query | crates/yaak-query/Cargo.toml |
| cargo-crate | crates/yaak-sse | crates/yaak-sse/Cargo.toml |
| cargo-crate | crates/yaak-sync | crates/yaak-sync/Cargo.toml |
| cargo-crate | crates/yaak-templates | crates/yaak-templates/Cargo.toml |
| cargo-crate | crates/yaak-tls | crates/yaak-tls/Cargo.toml |
| cargo-crate | crates/yaak-wasm | crates/yaak-wasm/Cargo.toml |
| cargo-crate | crates/yaak-ws | crates/yaak-ws/Cargo.toml |
| cargo-crate | crates/common/yaak-database | crates/common/yaak-database/Cargo.toml |
| cargo-crate | crates/common/yaak-rpc | crates/common/yaak-rpc/Cargo.toml |
| cargo-crate | crates/common/yaak-rpc-schema | crates/common/yaak-rpc-schema/Cargo.toml |
| cargo-crate | crates-proxy/yaak-proxy-lib | crates-proxy/yaak-proxy-lib/Cargo.toml |
| cargo-crate | crates-server/yaak-web | crates-server/yaak-web/Cargo.toml |
| cargo-crate | crates-server/yaak-playground | crates-server/yaak-playground/Cargo.toml |
| cargo-crate | crates-cli/yaak-cli | crates-cli/yaak-cli/Cargo.toml |
| cargo-crate | crates-tauri/yaak-app-client | crates-tauri/yaak-app-client/Cargo.toml |
| cargo-crate | crates-tauri/yaak-app-proxy | crates-tauri/yaak-app-proxy/Cargo.toml |
| cargo-crate | crates-tauri/yaak-fonts | crates-tauri/yaak-fonts/Cargo.toml |
| cargo-crate | crates-tauri/yaak-license | crates-tauri/yaak-license/Cargo.toml |
| cargo-crate | crates-tauri/yaak-mac-window | crates-tauri/yaak-mac-window/Cargo.toml |
| cargo-crate | crates-tauri/yaak-proxy-helper | crates-tauri/yaak-proxy-helper/Cargo.toml |
| cargo-crate | crates-tauri/yaak-system-appearance | crates-tauri/yaak-system-appearance/Cargo.toml |
| cargo-crate | crates-tauri/yaak-tauri-utils | crates-tauri/yaak-tauri-utils/Cargo.toml |
| cargo-crate | crates-tauri/yaak-updater | crates-tauri/yaak-updater/Cargo.toml |
| cargo-crate | crates-tauri/yaak-window | crates-tauri/yaak-window/Cargo.toml |
| npm-package | . | package.json |
| npm-package | apps/yaak-client | apps/yaak-client/package.json |
| npm-package | apps/yaak-proxy | apps/yaak-proxy/package.json |
| npm-package | packages/common-lib | packages/common-lib/package.json |
| npm-package | packages/model-store | packages/model-store/package.json |
| npm-package | packages/platform | packages/platform/package.json |
| npm-package | packages/plugin-runtime | packages/plugin-runtime/package.json |
| npm-package | packages/plugin-runtime-types | packages/plugin-runtime-types/package.json |
| npm-package | packages/tailwind-config | packages/tailwind-config/package.json |
| npm-package | packages/theme | packages/theme/package.json |
| npm-package | packages/ui | packages/ui/package.json |
| npm-package | plugins-external/faker | plugins-external/faker/package.json |
| npm-package | plugins-external/httpsnippet | plugins-external/httpsnippet/package.json |
| npm-package | plugins-external/mcp-server | plugins-external/mcp-server/package.json |
| npm-package | plugins/action-copy-curl | plugins/action-copy-curl/package.json |
| npm-package | plugins/action-copy-grpcurl | plugins/action-copy-grpcurl/package.json |
| npm-package | plugins/action-send-folder | plugins/action-send-folder/package.json |
| npm-package | plugins/auth-apikey | plugins/auth-apikey/package.json |
| npm-package | plugins/auth-aws | plugins/auth-aws/package.json |
| npm-package | plugins/auth-basic | plugins/auth-basic/package.json |
| npm-package | plugins/auth-bearer | plugins/auth-bearer/package.json |
| npm-package | plugins/auth-digest | plugins/auth-digest/package.json |
| npm-package | plugins/auth-jwt | plugins/auth-jwt/package.json |
| npm-package | plugins/auth-ntlm | plugins/auth-ntlm/package.json |
| npm-package | plugins/auth-oauth1 | plugins/auth-oauth1/package.json |
| npm-package | plugins/auth-oauth2 | plugins/auth-oauth2/package.json |
| npm-package | plugins/importer-bruno | plugins/importer-bruno/package.json |
| npm-package | plugins/importer-curl | plugins/importer-curl/package.json |
| npm-package | plugins/importer-insomnia | plugins/importer-insomnia/package.json |
| npm-package | plugins/importer-openapi | plugins/importer-openapi/package.json |
| npm-package | plugins/importer-postman-environment | plugins/importer-postman-environment/package.json |
| npm-package | plugins/importer-postman | plugins/importer-postman/package.json |
| npm-package | plugins/importer-yaak | plugins/importer-yaak/package.json |
| npm-package | plugins/template-function-1password | plugins/template-function-1password/package.json |
| npm-package | plugins/template-function-cookie | plugins/template-function-cookie/package.json |
| npm-package | plugins/template-function-ctx | plugins/template-function-ctx/package.json |
| npm-package | plugins/template-function-encode | plugins/template-function-encode/package.json |
| npm-package | plugins/template-function-fs | plugins/template-function-fs/package.json |
| npm-package | plugins/template-function-hash | plugins/template-function-hash/package.json |
| npm-package | plugins/template-function-json | plugins/template-function-json/package.json |
| npm-package | plugins/template-function-prompt | plugins/template-function-prompt/package.json |
| npm-package | plugins/template-function-random | plugins/template-function-random/package.json |
| npm-package | plugins/template-function-regex | plugins/template-function-regex/package.json |
| npm-package | plugins/template-function-request | plugins/template-function-request/package.json |
| npm-package | plugins/template-function-response | plugins/template-function-response/package.json |
| npm-package | plugins/template-function-timestamp | plugins/template-function-timestamp/package.json |
| npm-package | plugins/template-function-uuid | plugins/template-function-uuid/package.json |
| npm-package | plugins/template-function-xml | plugins/template-function-xml/package.json |
| npm-package | plugins/themes-yaak | plugins/themes-yaak/package.json |
| npm-package | crates-tauri/yaak-app-client | crates-tauri/yaak-app-client/package.json |
| npm-package | crates-tauri/yaak-app-proxy | crates-tauri/yaak-app-proxy/package.json |
| npm-package | crates-tauri/yaak-fonts | crates-tauri/yaak-fonts/package.json |
| npm-package | crates-tauri/yaak-license | crates-tauri/yaak-license/package.json |
| npm-package | crates-tauri/yaak-mac-window | crates-tauri/yaak-mac-window/package.json |
| npm-package | crates-tauri/yaak-updater | crates-tauri/yaak-updater/package.json |
| npm-package | crates/common/yaak-rpc-schema | crates/common/yaak-rpc-schema/package.json |
| npm-package | crates/yaak-crypto | crates/yaak-crypto/package.json |
| npm-package | crates/yaak-git | crates/yaak-git/package.json |
| npm-package | crates/yaak-models | crates/yaak-models/package.json |
| npm-package | crates/yaak-plugins | crates/yaak-plugins/package.json |
| npm-package | crates/yaak-query | crates/yaak-query/package.json |
| npm-package | crates/yaak-sse | crates/yaak-sse/package.json |
| npm-package | crates/yaak-sync | crates/yaak-sync/package.json |
| npm-package | crates/yaak-templates | crates/yaak-templates/package.json |
| npm-package | crates/yaak-wasm | crates/yaak-wasm/package.json |
| npm-package | crates/yaak-ws | crates/yaak-ws/package.json |
| npm-package | crates-proxy/yaak-proxy-lib | crates-proxy/yaak-proxy-lib/package.json |
| npm-package | crates-server/yaak-web | crates-server/yaak-web/package.json |
| npm-package | npm/cli | npm/cli/package.json |
| npm-package | npm/cli-darwin-arm64 | npm/cli-darwin-arm64/package.json |
| npm-package | npm/cli-darwin-x64 | npm/cli-darwin-x64/package.json |
| npm-package | npm/cli-linux-arm64 | npm/cli-linux-arm64/package.json |
| npm-package | npm/cli-linux-x64 | npm/cli-linux-x64/package.json |
| npm-package | npm/cli-win32-arm64 | npm/cli-win32-arm64/package.json |
| npm-package | npm/cli-win32-x64 | npm/cli-win32-x64/package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | description | start | test | build |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| yaak | module | library |  | no | crates/yaak | cargo | crates/yaak/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo, tokio, rusqlite | Orchestrates sending, importing and plugin events on top of the models, templates and HTTP engine. |  |  |  |
| yaak-api | module | library |  | no | crates/yaak-api | cargo | crates/yaak-api/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo, reqwest | HTTP client for Yaak's own web API. |  |  |  |
| yaak-commands | module | library |  | no | crates/yaak-commands | cargo | crates/yaak-commands/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo, tokio, rusqlite | Command handlers of the RPC surface, written against a host trait instead of a particular host. |  |  |  |
| yaak-common | module | library |  | no | crates/yaak-common | cargo | crates/yaak-common/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo, tokio | Shared helpers: subprocess commands, data directories, platform detection and serde utilities. |  |  |  |
| yaak-core | module | library |  | no | crates/yaak-core | cargo | crates/yaak-core/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo | Core abstractions and context types that let Yaak run without Tauri. |  |  |  |
| yaak-crypto | module | library |  | no | crates/yaak-crypto | cargo | crates/yaak-crypto/Cargo.toml | Cargo.lock | rust, typescript | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo, chacha20poly1305, keyring | Encryption of workspace secrets with master and per-workspace keys. |  |  |  |
| yaak-filter | module | library |  | no | crates/yaak-filter | cargo | crates/yaak-filter/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo | JSONPath and XPath filtering of response text. |  |  |  |
| yaak-git | module | library |  | no | crates/yaak-git | cargo | crates/yaak-git/Cargo.toml | Cargo.lock | rust, typescript | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo, git2, tokio, ts-rs | Git operations (clone, commit, branch, push, pull) for synced workspaces. |  |  |  |
| yaak-grpc | module | library |  | no | crates/yaak-grpc | cargo | crates/yaak-grpc/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo, tonic, prost, tokio, ts-rs | gRPC client with reflection and dynamic messages. |  |  |  |
| yaak-http | module | library |  | no | crates/yaak-http | cargo | crates/yaak-http/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo, reqwest, tokio | The HTTP send engine: client, cookies, DNS and decompression. |  |  |  |
| yaak-lifecycle | module | library |  | no | crates/yaak-lifecycle | cargo | crates/yaak-lifecycle/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo | Lifecycle hooks shared by the desktop, browser and CLI hosts. |  |  |  |
| yaak-mcp | module | library |  | no | crates/yaak-mcp | cargo | crates/yaak-mcp/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo, rmcp, hyper, tokio | Yaak's MCP server tools and their stdio and streamable HTTP transports, served by the CLI. |  |  |  |
| yaak-models | module | library |  | no | crates/yaak-models | cargo | crates/yaak-models/Cargo.toml | Cargo.lock | rust, sql, typescript | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo, rusqlite, r2d2, sqlite, ts-rs | The SQLite data model of Yaak: migrations, queries and blob storage. |  |  |  |
| yaak-plugins | module | library |  | no | crates/yaak-plugins | cargo | crates/yaak-plugins/Cargo.toml | Cargo.lock | rust, typescript | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo, tokio, tokio-tungstenite, reqwest, ts-rs | Plugin manager that starts the Node plugin runtime and exchanges events with plugins. |  |  |  |
| yaak-proxy | module | library |  | no | crates/yaak-proxy | cargo | crates/yaak-proxy/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo, hyper, rustls, tokio | The intercepting HTTP/HTTPS proxy engine with certificate generation and body decoding. |  |  |  |
| yaak-query | module | library |  | no | crates/yaak-query | cargo | crates/yaak-query/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo, wasm-bindgen, wasm-pack, ts-rs | The search query language of Yaak and Yaak Proxy, also compiled to wasm. |  |  |  |
| yaak-sse | module | library |  | no | crates/yaak-sse | cargo | crates/yaak-sse/Cargo.toml | Cargo.lock | rust, typescript | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo, ts-rs | Server-sent events parsing. |  |  |  |
| yaak-sync | module | library |  | no | crates/yaak-sync | cargo | crates/yaak-sync/Cargo.toml | Cargo.lock | rust, typescript | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo, notify, tokio, ts-rs | Synchronises workspaces with a directory on disk and watches it for changes. |  |  |  |
| yaak-templates | module | library |  | no | crates/yaak-templates | cargo | crates/yaak-templates/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo, wasm-bindgen, wasm-pack, tokio, ts-rs | Parser and renderer of Yaak's template language, also compiled to wasm. |  |  |  |
| yaak-tls | module | library |  | no | crates/yaak-tls | cargo | crates/yaak-tls/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo, rustls | TLS configuration: certificate verification and client certificates. |  |  |  |
| yaak-wasm | module | library |  | no | crates/yaak-wasm | cargo | crates/yaak-wasm/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo, wasm-bindgen, wasm-pack, sqlite | The desktop's model layer compiled to wasm for a browser tab, over SQLite in IndexedDB. |  |  |  |
| yaak-ws | module | library |  | no | crates/yaak-ws | cargo | crates/yaak-ws/Cargo.toml | Cargo.lock | rust, typescript | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo, tokio-tungstenite, tokio | WebSocket connections and their rendering. |  |  |  |
| yaak-database | module | library |  | no | crates/common/yaak-database | cargo | crates/common/yaak-database/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo, rusqlite, r2d2, sqlcipher | SQLite connection pool, migrations and database encryption shared by the stores. |  |  |  |
| yaak-rpc | module | library |  | no | crates/common/yaak-rpc | cargo | crates/common/yaak-rpc/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo, ts-rs | The RPC envelope and router the hosts use to dispatch app commands. |  |  |  |
| yaak-rpc-schema | module | library |  | no | crates/common/yaak-rpc-schema | cargo | crates/common/yaak-rpc-schema/Cargo.toml | Cargo.lock | rust, typescript | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo, ts-rs | The wire schema of the app's RPC surface: command names, requests and responses. |  |  |  |
| yaak-proxy-lib | module | library |  | no | crates-proxy/yaak-proxy-lib | cargo | crates-proxy/yaak-proxy-lib/Cargo.toml | Cargo.lock | rust, sql, typescript | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo, hyper, rusqlite, r2d2, rustls, tonic, tokio, ts-rs | The engine of Yaak Proxy: flow capture, storage, control and its RPC commands. |  |  |  |
| yaak-web | module | app | web | yes | crates-server/yaak-web | cargo | crates-server/yaak-web/Cargo.toml | Cargo.lock | rust, typescript | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo, axum, clap, tokio, tower-http, ts-rs | Axum server for Yaak in the browser: executes the page's sends and can serve the built client. | `{"command": "yaak-web --serve /srv", "declared_in": "Dockerfile.web:49", "port": 8080}` |  |  |
| yaak-playground | support | example |  | no | crates-server/yaak-playground | cargo | crates-server/yaak-playground/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo, axum, clap, tokio, tower-http | A small disposable demo API (yaak.run) for trying Yaak against. |  |  |  |
| yaak-cli | module | cli |  | yes | crates-cli/yaak-cli | cargo | crates-cli/yaak-cli/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo, clap, keyring, reqwest, rmcp, tokio | The yaak command line: sends requests, manages workspaces and plugins, and serves MCP. |  |  |  |
| yaak-app-client | module | app | webview | yes | crates-tauri/yaak-app-client | cargo | crates-tauri/yaak-app-client/Cargo.toml | Cargo.lock | rust, json | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}, {"tool": "tauri", "version": "2.11.1", "declared_in": "Cargo.toml:70"}]` | rust, cargo, tauri, tauri-plugin-updater, tauri-plugin-deep-link, tauri-plugin-fs, tauri-plugin-dialog, tauri-plugin-shell, tokio, tokio-tungstenite, notify, ts-rs | The Tauri desktop shell of the Yaak API client. | `{"command": "npm run client:dev", "declared_in": "package.json:83", "port": 1420}` |  |  |
| yaak-app-proxy | module | app | webview | yes | crates-tauri/yaak-app-proxy | cargo | crates-tauri/yaak-app-proxy/Cargo.toml | Cargo.lock | rust, json | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}, {"tool": "tauri", "version": "2.11.1", "declared_in": "Cargo.toml:70"}]` | rust, cargo, tauri, tauri-plugin-updater, tauri-plugin-dialog, tokio | The Tauri desktop shell of Yaak Proxy, the HTTP debugging proxy. | `{"command": "npm run proxy:dev", "declared_in": "package.json:87", "port": 2420}` |  |  |
| yaak-fonts | module | plugin |  | no | crates-tauri/yaak-fonts | cargo | crates-tauri/yaak-fonts/Cargo.toml | Cargo.lock | rust, typescript | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo, tauri, ts-rs | Tauri plugin that lists the system fonts. |  |  |  |
| yaak-license | module | plugin |  | no | crates-tauri/yaak-license | cargo | crates-tauri/yaak-license/Cargo.toml | Cargo.lock | rust, typescript | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo, tauri, reqwest, ts-rs | Tauri plugin that checks, activates and deactivates the Yaak licence. |  |  |  |
| yaak-mac-window | module | plugin |  | no | crates-tauri/yaak-mac-window | cargo | crates-tauri/yaak-mac-window/Cargo.toml | Cargo.lock | rust, typescript | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo, tauri, cocoa | Tauri plugin for macOS window title and theme. |  |  |  |
| yaak-proxy-helper | module | service |  | yes | crates-tauri/yaak-proxy-helper | cargo | crates-tauri/yaak-proxy-helper/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo, ts-rs | Yaak Proxy's privileged macOS launchd daemon that sets the system web proxy, plus its protocol library. |  |  |  |
| yaak-system-appearance | module | library |  | no | crates-tauri/yaak-system-appearance | cargo | crates-tauri/yaak-system-appearance/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo, tauri | Watches the operating system's light or dark appearance for the apps. |  |  |  |
| yaak-tauri-utils | module | library |  | no | crates-tauri/yaak-tauri-utils | cargo | crates-tauri/yaak-tauri-utils/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo, tauri | Window helpers shared by the Tauri crates. |  |  |  |
| yaak-updater | module | library |  | no | crates-tauri/yaak-updater | cargo | crates-tauri/yaak-updater/Cargo.toml | Cargo.lock | rust, typescript | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo, tauri, tauri-plugin-updater, tokio, ts-rs | The update flow shared by Yaak and Yaak Proxy. |  |  |  |
| yaak-window | module | library |  | no | crates-tauri/yaak-window | cargo | crates-tauri/yaak-window/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}]` | rust, cargo, tauri, tokio | Window creation and window state persistence for the Tauri apps. |  |  |  |
| yaak-monorepo | support | workspace |  | no | . | npm | package.json | package-lock.json | javascript, typescript, json | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}, {"tool": "npm", "version": "11.11.1", "declared_in": "package.json:154"}, {"tool": "node", "version": "24", "declared_in": ".github/workflows/ci.yml:19"}]` | npm, npm-workspaces, vite-plus, vitest, typescript, tailwind, tauri-cli, npm-run-all, wasm-pack | npm workspace root with the scripts that bootstrap, start, build and test the apps. | `{"command": "npm run start", "declared_in": "package.json:81", "port": 1420}` | `{"command": "vp test", "declared_in": ".github/workflows/ci.yml:31", "runner": "vitest", "source": "ci"}` |  |
| @yaakapp/yaak-client | module | app | webview | yes | apps/yaak-client | npm | apps/yaak-client/package.json | package-lock.json | typescript, css, html | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | react, vite-plus, tanstack-router, tanstack-query, jotai, codemirror, tailwind, tauri-api, motion | React frontend of the Yaak API client, shown in the Tauri webview or in a browser tab. | `{"command": "vp dev --force", "declared_in": "apps/yaak-client/package.json:7", "port": 1420}` |  | `{"command": "vp build", "declared_in": "apps/yaak-client/package.json:8"}` |
| @yaakapp/yaak-proxy | module | app | webview | yes | apps/yaak-proxy | npm | apps/yaak-proxy/package.json | package-lock.json | typescript, css, html | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | react, vite-plus, tanstack-query, jotai, tailwind, tauri-api, motion | React frontend of Yaak Proxy, shown in its Tauri webview. | `{"command": "vp dev --force", "declared_in": "apps/yaak-proxy/package.json:7", "port": 2420}` |  | `{"command": "vp build", "declared_in": "apps/yaak-proxy/package.json:8"}` |
| @yaakapp-internal/lib | module | library |  | no | packages/common-lib | npm | packages/common-lib/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript | Shared TypeScript utilities (debounce, ids, sizes, JSONPath, body decoding). |  |  |  |
| @yaakapp-internal/model-store | module | library |  | no | packages/model-store | npm | packages/model-store/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, jotai | Jotai store of the models the frontends display. |  |  |  |
| @yaakapp-internal/platform | module | library |  | no | packages/platform | npm | packages/platform/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, tauri-api, shared-worker, indexeddb | Platform host for the frontend: Tauri on desktop, an IndexedDB worker host in the browser. |  |  |  |
| @yaakapp-internal/plugin-runtime | module | worker |  | yes | packages/plugin-runtime | npm | packages/plugin-runtime/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.22.2", "declared_in": "packages/plugin-runtime/.node-version"}]` | typescript, nodejs, ws, esbuild | Node sidecar that loads plugins and talks to the app over a WebSocket. |  |  | `{"command": "esbuild src/index.ts --bundle --platform=node --outfile=../../crates-tauri/yaak-app-client/vendored/plugin-runtime/index.cjs", "declared_in": "packages/plugin-runtime/package.json:6"}` |
| @yaakapp/api | module | library |  | no | packages/plugin-runtime-types | npm | packages/plugin-runtime-types/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, ts-rs | The published TypeScript API and types for Yaak plugin authors. |  |  | `{"command": "run-s build:copy-types build:tsc", "declared_in": "packages/plugin-runtime-types/package.json:25"}` |
| @yaakapp-internal/tailwind-config | support | config |  | no | packages/tailwind-config | npm | packages/tailwind-config/package.json | package-lock.json | css | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | tailwind | Shared Tailwind CSS configuration. |  |  |  |
| @yaakapp-internal/theme | module | library |  | no | packages/theme | npm | packages/theme/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, tauri-api | Theme and appearance handling for the frontends. |  |  |  |
| @yaakapp-internal/ui | module | library |  | no | packages/ui | npm | packages/ui/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, react | Shared React UI components of the frontends. |  |  |  |
| @yaak/faker | module | plugin |  | no | plugins-external/faker | npm | plugins-external/faker/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli, faker-js | Template functions for generating fake data using FakerJS. |  | `{"command": "vp test --run tests", "declared_in": "plugins-external/faker/package.json:15", "runner": "vitest", "source": "project"}` |  |
| @yaak/httpsnippet | module | plugin |  | no | plugins-external/httpsnippet | npm | plugins-external/httpsnippet/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli, httpsnippet | Generates code snippets for HTTP requests in various languages and frameworks. |  |  |  |
| @yaak/mcp-server | module | plugin |  | no | plugins-external/mcp-server | npm | plugins-external/mcp-server/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli, modelcontextprotocol-sdk, zod | Exposes Yaak functionality via Model Context Protocol. |  |  |  |
| @yaak/action-copy-curl | module | plugin |  | no | plugins/action-copy-curl | npm | plugins/action-copy-curl/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli | Copies a request as a curl command. |  | `{"command": "vp test --run tests", "declared_in": "plugins/action-copy-curl/package.json:15", "runner": "vitest", "source": "project"}` |  |
| @yaak/action-copy-grpcurl | module | plugin |  | no | plugins/action-copy-grpcurl | npm | plugins/action-copy-grpcurl/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli | Copies a gRPC request as a grpcurl command. |  | `{"command": "vp test --run tests", "declared_in": "plugins/action-copy-grpcurl/package.json:15", "runner": "vitest", "source": "project"}` |  |
| @yaak/action-send-folder | module | plugin |  | no | plugins/action-send-folder | npm | plugins/action-send-folder/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli | Sends all HTTP requests in a folder sequentially in tree order. |  |  |  |
| @yaak/auth-apikey | module | plugin |  | no | plugins/auth-apikey | npm | plugins/auth-apikey/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli | Authenticates requests using an API key. |  |  |  |
| @yaak/auth-aws | module | plugin |  | no | plugins/auth-aws | npm | plugins/auth-aws/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli | Authenticates requests using AWS SigV4 signing. |  |  |  |
| @yaak/auth-basic | module | plugin |  | no | plugins/auth-basic | npm | plugins/auth-basic/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli | Authenticates requests using Basic Auth. |  | `{"command": "vp test --run tests", "declared_in": "plugins/auth-basic/package.json:15", "runner": "vitest", "source": "project"}` |  |
| @yaak/auth-bearer | module | plugin |  | no | plugins/auth-bearer | npm | plugins/auth-bearer/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli | Authenticates requests using bearer authentication. |  | `{"command": "vp test --run tests", "declared_in": "plugins/auth-bearer/package.json:15", "runner": "vitest", "source": "project"}` |  |
| @yaak/auth-digest | module | plugin |  | no | plugins/auth-digest | npm | plugins/auth-digest/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli | Authenticates requests using HTTP Digest authentication. |  | `{"command": "vp test --run tests", "declared_in": "plugins/auth-digest/package.json:15", "runner": "vitest", "source": "project"}` |  |
| @yaak/auth-jwt | module | plugin |  | no | plugins/auth-jwt | npm | plugins/auth-jwt/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli | Authenticates requests using JSON web tokens. |  |  |  |
| @yaak/auth-ntlm | module | plugin |  | no | plugins/auth-ntlm | npm | plugins/auth-ntlm/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli | Authenticates requests using NTLM authentication. |  | `{"command": "vp test --run tests", "declared_in": "plugins/auth-ntlm/package.json:15", "runner": "vitest", "source": "project"}` |  |
| @yaak/auth-oauth1 | module | plugin |  | no | plugins/auth-oauth1 | npm | plugins/auth-oauth1/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli | Authenticates requests using OAuth 1.0a. |  | `{"command": "vp test --run tests", "declared_in": "plugins/auth-oauth1/package.json:15", "runner": "vitest", "source": "project"}` |  |
| @yaak/auth-oauth2 | module | plugin |  | no | plugins/auth-oauth2 | npm | plugins/auth-oauth2/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli | Authenticates requests using OAuth 2.0. |  | `{"command": "vp test --run tests", "declared_in": "plugins/auth-oauth2/package.json:15", "runner": "vitest", "source": "project"}` |  |
| @yaak/importer-bruno | module | plugin |  | no | plugins/importer-bruno | npm | plugins/importer-bruno/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli | Imports Bruno collections. |  | `{"command": "vp test --run tests", "declared_in": "plugins/importer-bruno/package.json:10", "runner": "vitest", "source": "project"}` |  |
| @yaak/importer-curl | module | plugin |  | no | plugins/importer-curl | npm | plugins/importer-curl/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli | Imports requests from cURL commands. |  | `{"command": "vp test --run tests", "declared_in": "plugins/importer-curl/package.json:10", "runner": "vitest", "source": "project"}` |  |
| @yaak/importer-insomnia | module | plugin |  | no | plugins/importer-insomnia | npm | plugins/importer-insomnia/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli | Imports data from Insomnia. |  | `{"command": "vp test --run tests", "declared_in": "plugins/importer-insomnia/package.json:10", "runner": "vitest", "source": "project"}` |  |
| @yaak/importer-openapi | module | plugin |  | no | plugins/importer-openapi | npm | plugins/importer-openapi/package.json | package-lock.json | typescript, javascript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli | Imports API specifications from OpenAPI/Swagger. |  | `{"command": "vp test --run tests", "declared_in": "plugins/importer-openapi/package.json:10", "runner": "vitest", "source": "project"}` |  |
| @yaak/importer-postman-environment | module | plugin |  | no | plugins/importer-postman-environment | npm | plugins/importer-postman-environment/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli | Imports environments from Postman. |  | `{"command": "vp test --run tests", "declared_in": "plugins/importer-postman-environment/package.json:11", "runner": "vitest", "source": "project"}` |  |
| @yaak/importer-postman | module | plugin |  | no | plugins/importer-postman | npm | plugins/importer-postman/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli | Imports collections from Postman. |  | `{"command": "vp test --run tests", "declared_in": "plugins/importer-postman/package.json:11", "runner": "vitest", "source": "project"}` |  |
| @yaak/importer-yaak | module | plugin |  | no | plugins/importer-yaak | npm | plugins/importer-yaak/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli | Imports data from Yaak export files. |  | `{"command": "vp test --run tests", "declared_in": "plugins/importer-yaak/package.json:10", "runner": "vitest", "source": "project"}` |  |
| @yaak/template-function-1password | module | plugin |  | no | plugins/template-function-1password | npm | plugins/template-function-1password/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli | Template function for accessing 1Password secrets. |  |  |  |
| @yaak/template-function-cookie | module | plugin |  | no | plugins/template-function-cookie | npm | plugins/template-function-cookie/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli | Template functions for working with cookies. |  |  |  |
| @yaak/template-function-ctx | module | plugin |  | no | plugins/template-function-ctx | npm | plugins/template-function-ctx/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli | Template functions for accessing attributes of the current window. |  |  |  |
| @yaak/template-function-encode | module | plugin |  | no | plugins/template-function-encode | npm | plugins/template-function-encode/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli | Template functions for encoding and decoding data. |  |  |  |
| @yaak/template-function-fs | module | plugin |  | no | plugins/template-function-fs | npm | plugins/template-function-fs/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli | Template functions for working with the file system. |  |  |  |
| @yaak/template-function-hash | module | plugin |  | no | plugins/template-function-hash | npm | plugins/template-function-hash/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli | Template functions for generating hash values. |  |  |  |
| @yaak/template-function-json | module | plugin |  | no | plugins/template-function-json | npm | plugins/template-function-json/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli | Template functions for working with JSON data. |  | `{"command": "vp test --run tests", "declared_in": "plugins/template-function-json/package.json:12", "runner": "vitest", "source": "project"}` |  |
| @yaak/template-function-prompt | module | plugin |  | no | plugins/template-function-prompt | npm | plugins/template-function-prompt/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli | Template functions for prompting for user input. |  |  |  |
| @yaak/template-function-random | module | plugin |  | no | plugins/template-function-random | npm | plugins/template-function-random/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli | Template functions for generating random values. |  |  |  |
| @yaak/template-function-regex | module | plugin |  | no | plugins/template-function-regex | npm | plugins/template-function-regex/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli | Template functions for working with regular expressions. |  | `{"command": "vp test --run tests", "declared_in": "plugins/template-function-regex/package.json:10", "runner": "vitest", "source": "project"}` |  |
| @yaak/template-function-request | module | plugin |  | no | plugins/template-function-request | npm | plugins/template-function-request/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli | Template functions for extracting values from requests. |  |  |  |
| @yaak/template-function-response | module | plugin |  | no | plugins/template-function-response | npm | plugins/template-function-response/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli | Template functions for request chaining. |  |  |  |
| @yaak/template-function-timestamp | module | plugin |  | no | plugins/template-function-timestamp | npm | plugins/template-function-timestamp/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli | Template functions for dealing with timestamps. |  | `{"command": "vp test --run tests", "declared_in": "plugins/template-function-timestamp/package.json:10", "runner": "vitest", "source": "project"}` |  |
| @yaak/template-function-uuid | module | plugin |  | no | plugins/template-function-uuid | npm | plugins/template-function-uuid/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli | Template functions for generating UUIDs. |  |  |  |
| @yaak/template-function-xml | module | plugin |  | no | plugins/template-function-xml | npm | plugins/template-function-xml/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli | Template functions for working with XML data. |  | `{"command": "vp test --run tests", "declared_in": "plugins/template-function-xml/package.json:12", "runner": "vitest", "source": "project"}` |  |
| @yaak/themes-yaak | module | plugin |  | no | plugins/themes-yaak | npm | plugins/themes-yaak/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, yaakcli | Default themes for Yaak. |  |  |  |
| @yaakapp-internal/tauri-client | module | library |  | no | crates-tauri/yaak-app-client | npm | crates-tauri/yaak-app-client/package.json | package-lock.json | json | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | npm | TypeScript bindings of the client app's Tauri commands. |  |  |  |
| @yaakapp-internal/tauri-proxy | module | library |  | no | crates-tauri/yaak-app-proxy | npm | crates-tauri/yaak-app-proxy/package.json | package-lock.json | json | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | npm | TypeScript bindings of the proxy app's types. |  |  |  |
| @yaakapp-internal/fonts | module | library |  | no | crates-tauri/yaak-fonts | npm | crates-tauri/yaak-fonts/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript | TypeScript wrapper of the fonts Tauri plugin. |  |  |  |
| @yaakapp-internal/license | module | library |  | no | crates-tauri/yaak-license | npm | crates-tauri/yaak-license/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, tanstack-query | TypeScript wrapper and hooks of the licence Tauri plugin. |  |  |  |
| @yaakapp-internal/mac-window | module | library |  | no | crates-tauri/yaak-mac-window | npm | crates-tauri/yaak-mac-window/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript | TypeScript wrapper of the macOS window Tauri plugin. |  |  |  |
| @yaakapp-internal/tauri-updater | module | library |  | no | crates-tauri/yaak-updater | npm | crates-tauri/yaak-updater/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript | TypeScript bindings of the updater's types. |  |  |  |
| @yaakapp-internal/rpc-schema | module | library |  | no | crates/common/yaak-rpc-schema | npm | crates/common/yaak-rpc-schema/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, ts-rs | TypeScript bindings of the RPC schema. |  |  |  |
| @yaakapp-internal/crypto | module | library |  | no | crates/yaak-crypto | npm | crates/yaak-crypto/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript | TypeScript wrapper of the encryption commands. |  |  |  |
| @yaakapp-internal/git | module | library |  | no | crates/yaak-git | npm | crates/yaak-git/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, tanstack-query | TypeScript wrapper and hooks of the git commands. |  |  |  |
| @yaakapp-internal/models | module | library |  | no | crates/yaak-models | npm | crates/yaak-models/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, jotai, ts-rs | TypeScript bindings, atoms and store of the models. |  |  |  |
| @yaakapp-internal/plugins | module | library |  | no | crates/yaak-plugins | npm | crates/yaak-plugins/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, ts-rs | TypeScript bindings and wrappers of the plugin commands. |  |  |  |
| @yaakapp-internal/query | module | library |  | no | crates/yaak-query | npm | crates/yaak-query/package.json | package-lock.json | typescript, javascript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | wasm-pack, npm-run-all | The query language compiled to wasm for the frontends. |  |  | `{"command": "run-s build:*", "declared_in": "crates/yaak-query/package.json:8"}` |
| @yaakapp-internal/sse | module | library |  | no | crates/yaak-sse | npm | crates/yaak-sse/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, vitest | TypeScript bindings and summary helpers of server-sent events. |  | `{"command": "vitest run", "declared_in": "crates/yaak-sse/package.json:10", "runner": "vitest", "source": "project"}` |  |
| @yaakapp-internal/sync | module | library |  | no | crates/yaak-sync | npm | crates/yaak-sync/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript | TypeScript wrapper of the directory sync commands. |  |  |  |
| @yaakapp-internal/templates | module | library |  | no | crates/yaak-templates | npm | crates/yaak-templates/package.json | package-lock.json | typescript, javascript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | wasm-pack, npm-run-all | The template parser compiled to wasm for the frontends. |  |  | `{"command": "run-s build:*", "declared_in": "crates/yaak-templates/package.json:8"}` |
| @yaakapp-internal/wasm | module | library |  | no | crates/yaak-wasm | npm | crates/yaak-wasm/package.json | package-lock.json | typescript, javascript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | wasm-pack, npm-run-all | The wasm model layer packaged for the browser client. |  |  | `{"command": "run-s build:*", "declared_in": "crates/yaak-wasm/package.json:8"}` |
| @yaakapp-internal/ws | module | library |  | no | crates/yaak-ws | npm | crates/yaak-ws/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript | TypeScript wrapper of the WebSocket commands. |  |  |  |
| @yaakapp-internal/proxy-lib | module | library |  | no | crates-proxy/yaak-proxy-lib | npm | crates-proxy/yaak-proxy-lib/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, ts-rs | TypeScript bindings of the proxy engine's types. |  |  |  |
| @yaakapp-internal/web | module | library |  | no | crates-server/yaak-web | npm | crates-server/yaak-web/package.json | package-lock.json | typescript | `[{"tool": "node", "version": "24.14.0", "declared_in": ".node-version"}]` | typescript, ts-rs | TypeScript bindings of the browser send server's types. |  |  |  |
| @yaakapp/cli | module | cli |  | yes | npm/cli | npm | npm/cli/package.json |  | javascript |  | npm, optional-platform-binaries | npm distribution of the yaak CLI: a launcher that runs the platform binary. |  |  |  |
| @yaakapp/cli-darwin-arm64 | support | config |  | no | npm/cli-darwin-arm64 | npm | npm/cli-darwin-arm64/package.json |  | json |  | npm | npm package manifest that carries the darwin-arm64 yaak CLI binary at release. |  |  |  |
| @yaakapp/cli-darwin-x64 | support | config |  | no | npm/cli-darwin-x64 | npm | npm/cli-darwin-x64/package.json |  | json |  | npm | npm package manifest that carries the darwin-x64 yaak CLI binary at release. |  |  |  |
| @yaakapp/cli-linux-arm64 | support | config |  | no | npm/cli-linux-arm64 | npm | npm/cli-linux-arm64/package.json |  | json |  | npm | npm package manifest that carries the linux-arm64 yaak CLI binary at release. |  |  |  |
| @yaakapp/cli-linux-x64 | support | config |  | no | npm/cli-linux-x64 | npm | npm/cli-linux-x64/package.json |  | json |  | npm | npm package manifest that carries the linux-x64 yaak CLI binary at release. |  |  |  |
| @yaakapp/cli-win32-arm64 | support | config |  | no | npm/cli-win32-arm64 | npm | npm/cli-win32-arm64/package.json |  | json |  | npm | npm package manifest that carries the win32-arm64 yaak CLI binary at release. |  |  |  |
| @yaakapp/cli-win32-x64 | support | config |  | no | npm/cli-win32-x64 | npm | npm/cli-win32-x64/package.json |  | json |  | npm | npm package manifest that carries the win32-x64 yaak CLI binary at release. |  |  |  |

## 7. Edges between modules

| kind | from | to | declared_in | via | note |
| --- | --- | --- | --- | --- | --- |
| dependency | yaak-cli | yaak | crates-cli/yaak-cli/Cargo.toml:46 | cargo-workspace-dependency |  |
| dependency | yaak-cli | yaak-api | crates-cli/yaak-cli/Cargo.toml:47 | cargo-workspace-dependency |  |
| dependency | yaak-cli | yaak-common | crates-cli/yaak-cli/Cargo.toml:48 | cargo-workspace-dependency |  |
| dependency | yaak-cli | yaak-core | crates-cli/yaak-cli/Cargo.toml:49 | cargo-workspace-dependency |  |
| dependency | yaak-cli | yaak-crypto | crates-cli/yaak-cli/Cargo.toml:50 | cargo-workspace-dependency |  |
| dependency | yaak-cli | yaak-http | crates-cli/yaak-cli/Cargo.toml:51 | cargo-workspace-dependency |  |
| dependency | yaak-cli | yaak-lifecycle | crates-cli/yaak-cli/Cargo.toml:52 | cargo-workspace-dependency |  |
| dependency | yaak-cli | yaak-mcp | crates-cli/yaak-cli/Cargo.toml:53 | cargo-workspace-dependency |  |
| dependency | yaak-cli | yaak-models | crates-cli/yaak-cli/Cargo.toml:54 | cargo-workspace-dependency |  |
| dependency | yaak-cli | yaak-plugins | crates-cli/yaak-cli/Cargo.toml:55 | cargo-workspace-dependency |  |
| dependency | yaak-cli | yaak-templates | crates-cli/yaak-cli/Cargo.toml:56 | cargo-workspace-dependency |  |
| dependency | yaak-proxy-lib | yaak-common | crates-proxy/yaak-proxy-lib/Cargo.toml:28 | cargo-workspace-dependency |  |
| dependency | yaak-proxy-lib | yaak-crypto | crates-proxy/yaak-proxy-lib/Cargo.toml:29 | cargo-workspace-dependency |  |
| dependency | yaak-proxy-lib | yaak-database | crates-proxy/yaak-proxy-lib/Cargo.toml:31 | cargo-workspace-dependency |  |
| dependency | yaak-proxy-lib | yaak-filter | crates-proxy/yaak-proxy-lib/Cargo.toml:32 | cargo-workspace-dependency |  |
| dependency | yaak-proxy-lib | yaak-grpc | crates-proxy/yaak-proxy-lib/Cargo.toml:33 | cargo-workspace-dependency |  |
| dependency | yaak-proxy-lib | yaak-http | crates-proxy/yaak-proxy-lib/Cargo.toml:34 | cargo-workspace-dependency |  |
| dependency | yaak-proxy-lib | yaak-lifecycle | crates-proxy/yaak-proxy-lib/Cargo.toml:35 | cargo-workspace-dependency |  |
| dependency | yaak-proxy-lib | yaak-models | crates-proxy/yaak-proxy-lib/Cargo.toml:36 | cargo-workspace-dependency |  |
| dependency | yaak-proxy-lib | yaak-proxy | crates-proxy/yaak-proxy-lib/Cargo.toml:37 | cargo-workspace-dependency |  |
| dependency | yaak-proxy-lib | yaak-proxy-helper | crates-proxy/yaak-proxy-lib/Cargo.toml:38 | cargo-workspace-dependency |  |
| dependency | yaak-proxy-lib | yaak-query | crates-proxy/yaak-proxy-lib/Cargo.toml:40 | cargo-workspace-dependency |  |
| dependency | yaak-proxy-lib | yaak-rpc | crates-proxy/yaak-proxy-lib/Cargo.toml:41 | cargo-workspace-dependency |  |
| dependency | yaak-proxy-lib | yaak-templates | crates-proxy/yaak-proxy-lib/Cargo.toml:42 | cargo-workspace-dependency |  |
| dependency | yaak-web | yaak-http | crates-server/yaak-web/Cargo.toml:35 | cargo-workspace-dependency |  |
| dependency | yaak-web | yaak-models | crates-server/yaak-web/Cargo.toml:36 | cargo-workspace-dependency |  |
| dependency | yaak-app-client | yaak-rpc | crates-tauri/yaak-app-client/Cargo.toml:76 | cargo-workspace-dependency |  |
| dependency | yaak-app-client | yaak-rpc-schema | crates-tauri/yaak-app-client/Cargo.toml:77 | cargo-workspace-dependency |  |
| dependency | yaak-app-client | yaak-api | crates-tauri/yaak-app-client/Cargo.toml:79 | cargo-workspace-dependency |  |
| dependency | yaak-app-client | yaak-common | crates-tauri/yaak-app-client/Cargo.toml:80 | cargo-workspace-dependency |  |
| dependency | yaak-app-client | yaak-tauri-utils | crates-tauri/yaak-app-client/Cargo.toml:81 | cargo-workspace-dependency |  |
| dependency | yaak-app-client | yaak-core | crates-tauri/yaak-app-client/Cargo.toml:82 | cargo-workspace-dependency |  |
| dependency | yaak-app-client | yaak | crates-tauri/yaak-app-client/Cargo.toml:83 | cargo-workspace-dependency |  |
| dependency | yaak-app-client | yaak-commands | crates-tauri/yaak-app-client/Cargo.toml:84 | cargo-workspace-dependency |  |
| dependency | yaak-app-client | yaak-crypto | crates-tauri/yaak-app-client/Cargo.toml:85 | cargo-workspace-dependency |  |
| dependency | yaak-app-client | yaak-filter | crates-tauri/yaak-app-client/Cargo.toml:86 | cargo-workspace-dependency |  |
| dependency | yaak-app-client | yaak-fonts | crates-tauri/yaak-app-client/Cargo.toml:87 | cargo-workspace-dependency |  |
| dependency | yaak-app-client | yaak-git | crates-tauri/yaak-app-client/Cargo.toml:88 | cargo-workspace-dependency |  |
| dependency | yaak-app-client | yaak-grpc | crates-tauri/yaak-app-client/Cargo.toml:89 | cargo-workspace-dependency |  |
| dependency | yaak-app-client | yaak-http | crates-tauri/yaak-app-client/Cargo.toml:90 | cargo-workspace-dependency |  |
| dependency | yaak-app-client | yaak-license | crates-tauri/yaak-app-client/Cargo.toml:91 | cargo-workspace-dependency |  |
| dependency | yaak-app-client | yaak-mac-window | crates-tauri/yaak-app-client/Cargo.toml:92 | cargo-workspace-dependency |  |
| dependency | yaak-app-client | yaak-lifecycle | crates-tauri/yaak-app-client/Cargo.toml:93 | cargo-workspace-dependency |  |
| dependency | yaak-app-client | yaak-mcp | crates-tauri/yaak-app-client/Cargo.toml:94 | cargo-workspace-dependency |  |
| dependency | yaak-app-client | yaak-models | crates-tauri/yaak-app-client/Cargo.toml:95 | cargo-workspace-dependency |  |
| dependency | yaak-app-client | yaak-plugins | crates-tauri/yaak-app-client/Cargo.toml:96 | cargo-workspace-dependency |  |
| dependency | yaak-app-client | yaak-sse | crates-tauri/yaak-app-client/Cargo.toml:97 | cargo-workspace-dependency |  |
| dependency | yaak-app-client | yaak-system-appearance | crates-tauri/yaak-app-client/Cargo.toml:98 | cargo-workspace-dependency |  |
| dependency | yaak-app-client | yaak-sync | crates-tauri/yaak-app-client/Cargo.toml:99 | cargo-workspace-dependency |  |
| dependency | yaak-app-client | yaak-templates | crates-tauri/yaak-app-client/Cargo.toml:100 | cargo-workspace-dependency |  |
| dependency | yaak-app-client | yaak-tls | crates-tauri/yaak-app-client/Cargo.toml:101 | cargo-workspace-dependency |  |
| dependency | yaak-app-client | yaak-updater | crates-tauri/yaak-app-client/Cargo.toml:102 | cargo-workspace-dependency |  |
| dependency | yaak-app-client | yaak-window | crates-tauri/yaak-app-client/Cargo.toml:103 | cargo-workspace-dependency |  |
| dependency | yaak-app-client | yaak-ws | crates-tauri/yaak-app-client/Cargo.toml:104 | cargo-workspace-dependency |  |
| dependency | yaak-app-proxy | yaak-mac-window | crates-tauri/yaak-app-proxy/Cargo.toml:30 | cargo-workspace-dependency |  |
| dependency | yaak-app-proxy | yaak-proxy-lib | crates-tauri/yaak-app-proxy/Cargo.toml:31 | cargo-workspace-dependency |  |
| dependency | yaak-app-proxy | yaak-rpc | crates-tauri/yaak-app-proxy/Cargo.toml:32 | cargo-workspace-dependency |  |
| dependency | yaak-app-proxy | yaak-updater | crates-tauri/yaak-app-proxy/Cargo.toml:33 | cargo-workspace-dependency |  |
| dependency | yaak-app-proxy | yaak-window | crates-tauri/yaak-app-proxy/Cargo.toml:34 | cargo-workspace-dependency |  |
| dependency | yaak-license | yaak-common | crates-tauri/yaak-license/Cargo.toml:17 | cargo-workspace-dependency |  |
| dependency | yaak-license | yaak-models | crates-tauri/yaak-license/Cargo.toml:18 | cargo-workspace-dependency |  |
| dependency | yaak-license | yaak-api | crates-tauri/yaak-license/Cargo.toml:19 | cargo-workspace-dependency |  |
| dependency | yaak-tauri-utils | yaak-core | crates-tauri/yaak-tauri-utils/Cargo.toml:10 | cargo-workspace-dependency |  |
| dependency | yaak-rpc-schema | yaak-git | crates/common/yaak-rpc-schema/Cargo.toml:11 | cargo-workspace-dependency |  |
| dependency | yaak-rpc-schema | yaak-grpc | crates/common/yaak-rpc-schema/Cargo.toml:12 | cargo-workspace-dependency |  |
| dependency | yaak-rpc-schema | yaak-models | crates/common/yaak-rpc-schema/Cargo.toml:13 | cargo-workspace-dependency |  |
| dependency | yaak-rpc-schema | yaak-plugins | crates/common/yaak-rpc-schema/Cargo.toml:14 | cargo-workspace-dependency |  |
| dependency | yaak-rpc-schema | yaak-sse | crates/common/yaak-rpc-schema/Cargo.toml:15 | cargo-workspace-dependency |  |
| dependency | yaak-rpc-schema | yaak-sync | crates/common/yaak-rpc-schema/Cargo.toml:16 | cargo-workspace-dependency |  |
| dependency | yaak-rpc-schema | yaak-templates | crates/common/yaak-rpc-schema/Cargo.toml:17 | cargo-workspace-dependency |  |
| dependency | yaak-rpc-schema | yaak-ws | crates/common/yaak-rpc-schema/Cargo.toml:18 | cargo-workspace-dependency |  |
| dependency | yaak-api | yaak-common | crates/yaak-api/Cargo.toml:12 | cargo-workspace-dependency |  |
| dependency | yaak-commands | yaak | crates/yaak-commands/Cargo.toml:11 | cargo-workspace-dependency |  |
| dependency | yaak-commands | yaak-core | crates/yaak-commands/Cargo.toml:12 | cargo-workspace-dependency |  |
| dependency | yaak-commands | yaak-crypto | crates/yaak-commands/Cargo.toml:13 | cargo-workspace-dependency |  |
| dependency | yaak-commands | yaak-models | crates/yaak-commands/Cargo.toml:14 | cargo-workspace-dependency |  |
| dependency | yaak-commands | yaak-plugins | crates/yaak-commands/Cargo.toml:15 | cargo-workspace-dependency |  |
| dependency | yaak-commands | yaak-rpc-schema | crates/yaak-commands/Cargo.toml:16 | cargo-workspace-dependency |  |
| dependency | yaak-commands | yaak-templates | crates/yaak-commands/Cargo.toml:17 | cargo-workspace-dependency |  |
| dependency | yaak-crypto | yaak-models | crates/yaak-crypto/Cargo.toml:15 | cargo-workspace-dependency |  |
| dependency | yaak-git | yaak-common | crates/yaak-git/Cargo.toml:18 | cargo-workspace-dependency |  |
| dependency | yaak-git | yaak-models | crates/yaak-git/Cargo.toml:19 | cargo-workspace-dependency |  |
| dependency | yaak-git | yaak-sync | crates/yaak-git/Cargo.toml:20 | cargo-workspace-dependency |  |
| dependency | yaak-grpc | yaak-common | crates/yaak-grpc/Cargo.toml:26 | cargo-workspace-dependency |  |
| dependency | yaak-grpc | yaak-tls | crates/yaak-grpc/Cargo.toml:27 | cargo-workspace-dependency |  |
| dependency | yaak-http | yaak-common | crates/yaak-http/Cargo.toml:36 | cargo-workspace-dependency |  |
| dependency | yaak-http | yaak-models | crates/yaak-http/Cargo.toml:37 | cargo-workspace-dependency |  |
| dependency | yaak-http | yaak-templates | crates/yaak-http/Cargo.toml:38 | cargo-workspace-dependency |  |
| dependency | yaak-http | yaak-tls | crates/yaak-http/Cargo.toml:39 | cargo-workspace-dependency |  |
| dependency | yaak-lifecycle | yaak-models | crates/yaak-lifecycle/Cargo.toml:10 | cargo-workspace-dependency |  |
| dependency | yaak-mcp | yaak-models | crates/yaak-mcp/Cargo.toml:23 | cargo-workspace-dependency |  |
| dependency | yaak-mcp | yaak-plugins | crates/yaak-mcp/Cargo.toml:24 | cargo-workspace-dependency |  |
| dependency | yaak-models | yaak-database | crates/yaak-models/Cargo.toml:9 | cargo-workspace-dependency |  |
| dependency | yaak-models | yaak-core | crates/yaak-models/Cargo.toml:24 | cargo-workspace-dependency |  |
| dependency | yaak-models | yaak-templates | crates/yaak-models/Cargo.toml:25 | cargo-workspace-dependency |  |
| dependency | yaak-plugins | yaak-common | crates/yaak-plugins/Cargo.toml:26 | cargo-workspace-dependency |  |
| dependency | yaak-plugins | yaak-crypto | crates/yaak-plugins/Cargo.toml:27 | cargo-workspace-dependency |  |
| dependency | yaak-plugins | yaak-models | crates/yaak-plugins/Cargo.toml:28 | cargo-workspace-dependency |  |
| dependency | yaak-plugins | yaak-templates | crates/yaak-plugins/Cargo.toml:29 | cargo-workspace-dependency |  |
| dependency | yaak-sync | yaak-models | crates/yaak-sync/Cargo.toml:19 | cargo-workspace-dependency |  |
| dependency | yaak-tls | yaak-models | crates/yaak-tls/Cargo.toml:17 | cargo-workspace-dependency |  |
| dependency | yaak-wasm | yaak-lifecycle | crates/yaak-wasm/Cargo.toml:28 | cargo-workspace-dependency |  |
| dependency | yaak-wasm | yaak-models | crates/yaak-wasm/Cargo.toml:29 | cargo-workspace-dependency |  |
| dependency | yaak-wasm | yaak-templates | crates/yaak-wasm/Cargo.toml:31 | cargo-workspace-dependency |  |
| dependency | yaak-ws | yaak-http | crates/yaak-ws/Cargo.toml:21 | cargo-workspace-dependency |  |
| dependency | yaak-ws | yaak-tls | crates/yaak-ws/Cargo.toml:22 | cargo-workspace-dependency |  |
| dependency | yaak-ws | yaak-models | crates/yaak-ws/Cargo.toml:23 | cargo-workspace-dependency |  |
| dependency | yaak-ws | yaak-templates | crates/yaak-ws/Cargo.toml:24 | cargo-workspace-dependency |  |
| dependency | yaak | yaak-http | crates/yaak/Cargo.toml:18 | cargo-workspace-dependency |  |
| dependency | yaak | yaak-core | crates/yaak/Cargo.toml:19 | cargo-workspace-dependency |  |
| dependency | yaak | yaak-crypto | crates/yaak/Cargo.toml:20 | cargo-workspace-dependency |  |
| dependency | yaak | yaak-filter | crates/yaak/Cargo.toml:21 | cargo-workspace-dependency |  |
| dependency | yaak | yaak-models | crates/yaak/Cargo.toml:22 | cargo-workspace-dependency |  |
| dependency | yaak | yaak-plugins | crates/yaak/Cargo.toml:23 | cargo-workspace-dependency |  |
| dependency | yaak | yaak-templates | crates/yaak/Cargo.toml:24 | cargo-workspace-dependency |  |
| dependency | yaak | yaak-tls | crates/yaak/Cargo.toml:25 | cargo-workspace-dependency |  |
| dependency | @yaakapp/yaak-client | @yaakapp-internal/theme | apps/yaak-client/package.json:92 | npm-workspace-dependency |  |
| dependency | @yaakapp/yaak-client | @yaakapp-internal/ui | apps/yaak-client/package.json:93 | npm-workspace-dependency |  |
| dependency | @yaakapp/yaak-proxy | @yaakapp-internal/proxy-lib | apps/yaak-proxy/package.json:19 | npm-workspace-dependency |  |
| dependency | @yaakapp/yaak-proxy | @yaakapp-internal/theme | apps/yaak-proxy/package.json:20 | npm-workspace-dependency |  |
| dependency | @yaakapp/yaak-proxy | @yaakapp-internal/ui | apps/yaak-proxy/package.json:21 | npm-workspace-dependency |  |
| dependency | @yaakapp-internal/platform | @yaakapp-internal/models | packages/platform/package.json:12 | npm-workspace-dependency |  |
| dependency | @yaakapp-internal/platform | @yaakapp-internal/rpc-schema | packages/platform/package.json:13 | npm-workspace-dependency |  |
| dependency | @yaakapp-internal/platform | @yaakapp-internal/web | packages/platform/package.json:14 | npm-workspace-dependency |  |
| dependency | @yaakapp-internal/platform | @yaakapp-internal/wasm | packages/platform/package.json:15 | npm-workspace-dependency |  |
| dependency | @yaakapp-internal/theme | @yaakapp-internal/plugins | packages/theme/package.json:10 | npm-workspace-dependency |  |
| dependency | @yaak/template-function-response | @yaak/template-function-xml | plugins/template-function-response/package.json:12 | npm-workspace-dependency |  |
| dependency | @yaakapp/cli | @yaakapp/cli-darwin-arm64 | npm/cli/package.json:19 | npm-optional-dependency |  |
| dependency | @yaakapp/cli | @yaakapp/cli-darwin-x64 | npm/cli/package.json:20 | npm-optional-dependency |  |
| dependency | @yaakapp/cli | @yaakapp/cli-linux-arm64 | npm/cli/package.json:21 | npm-optional-dependency |  |
| dependency | @yaakapp/cli | @yaakapp/cli-linux-x64 | npm/cli/package.json:22 | npm-optional-dependency |  |
| dependency | @yaakapp/cli | @yaakapp/cli-win32-arm64 | npm/cli/package.json:23 | npm-optional-dependency |  |
| dependency | @yaakapp/cli | @yaakapp/cli-win32-x64 | npm/cli/package.json:24 | npm-optional-dependency |  |
| ipc | @yaakapp/yaak-client | yaak-app-client | crates-tauri/yaak-app-client/tauri.conf.json:9, packages/platform/src/tauri/index.ts:104, crates-tauri/yaak-app-client/src/lib.rs:1369 | tauri frontend bundle and IPC | Vite builds dist/apps/yaak-client, embedded by Tauri; the webview calls the one `rpc` command that dispatches about 114 commands of yaak-rpc-schema, plus 6 host plugin commands |
| ipc | @yaakapp/yaak-proxy | yaak-app-proxy | crates-tauri/yaak-app-proxy/tauri.conf.json:9, apps/yaak-proxy/lib/rpc.ts:10, crates-tauri/yaak-app-proxy/src/lib.rs:240 | tauri frontend bundle and IPC | Vite builds dist/apps/yaak-proxy, embedded by Tauri; the webview calls `rpc` (dispatching the define_rpc! commands of yaak-proxy-lib) and five other commands |
| http | @yaakapp-internal/platform | yaak-web | packages/platform/src/web/send.ts:119, packages/platform/src/web/server.ts:32, crates-server/yaak-web/src/lib.rs:90 |  | browser tier POSTs rendered requests to /v1/http/send and reads NDJSON |
| dependency | @yaakapp-internal/platform | yaak-wasm | packages/platform/src/web/worker.ts:99, packages/platform/src/web/connection.ts:86 | wasm-bindgen package in a SharedWorker |  |
| ipc | yaak-app-client | @yaakapp-internal/plugin-runtime | crates/yaak-plugins/src/nodejs.rs:39, packages/plugin-runtime/src/index.ts:19 | child process over websocket | Rust spawns the bundled Node runtime with HOST and PORT; it connects back to the plugin websocket server |

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | database | crates/yaak-models/Cargo.toml:14, crates/common/yaak-database/Cargo.toml:12, crates-tauri/yaak-app-client/src/models_ext.rs:138, crates-proxy/yaak-proxy-lib/src/db.rs:22 | sqlite | crates/yaak-models/src/lib.rs::init_standalone, crates-tauri/yaak-app-client/src/models_ext.rs, crates-proxy/yaak-proxy-lib/src/db.rs, crates/yaak-wasm/src/lib.rs |
|  | servizio o API | .github/workflows/ci.yml:14 | github.actions | .github/workflows/ci.yml |
|  | altro | crates-tauri/yaak-app-client/src/plugins_ext.rs:309, crates/yaak-plugins/src/nodejs.rs:39 | nodejs | crates/yaak-plugins/src/nodejs.rs, packages/plugin-runtime/src/index.ts |
|  | servizio o API | plugins/template-function-1password/package.json:17 | 1password | plugins/template-function-1password |
| External MCP server | servizio o API | plugins-external/mcp-server/package.json:20 |  | plugins-external/mcp-server |

## 9. Entry points

### route

| module | method | path | handler | at | note | literal | auth |
| --- | --- | --- | --- | --- | --- | --- | --- |
| yaak-web | GET | /v1/health | crates-server/yaak-web/src/lib.rs::health | crates-server/yaak-web/src/lib.rs:87 |  |  |  |
| yaak-web | POST | /v1/http/send | crates-server/yaak-web/src/lib.rs::send_http | crates-server/yaak-web/src/lib.rs:90 | stateless send executor: takes a rendered request, answers NDJSON events, response, body and cookies |  |  |
| yaak-playground | GET | / | crates-server/yaak-playground/src/lib.rs::index | crates-server/yaak-playground/src/lib.rs:75 |  |  |  |
| yaak-playground | GET | /health | crates-server/yaak-playground/src/lib.rs::health | crates-server/yaak-playground/src/lib.rs:76 |  |  |  |
| yaak-playground | GET | /openapi.json | crates-server/yaak-playground/src/lib.rs::openapi | crates-server/yaak-playground/src/lib.rs:77 |  |  |  |
| yaak-playground | GET | /users | crates-server/yaak-playground/src/resources.rs::list_users | crates-server/yaak-playground/src/lib.rs:78 |  |  |  |
| yaak-playground | GET | /users/:id | crates-server/yaak-playground/src/resources.rs::get_user | crates-server/yaak-playground/src/lib.rs:79 |  |  |  |
| yaak-playground | GET | /users/:id/todos | crates-server/yaak-playground/src/resources.rs::list_user_todos | crates-server/yaak-playground/src/lib.rs:80 |  |  |  |
| yaak-playground | GET | /todos | crates-server/yaak-playground/src/resources.rs::list_todos | crates-server/yaak-playground/src/lib.rs:81 |  |  |  |
| yaak-playground | GET | /posts | crates-server/yaak-playground/src/resources.rs::list_posts | crates-server/yaak-playground/src/lib.rs:82 |  |  |  |
| yaak-playground | POST | /posts | crates-server/yaak-playground/src/resources.rs::create_post | crates-server/yaak-playground/src/lib.rs:82 |  |  |  |
| yaak-playground | GET | /posts/:id | crates-server/yaak-playground/src/resources.rs::get_post | crates-server/yaak-playground/src/lib.rs:84 |  |  |  |
| yaak-playground | PUT | /posts/:id | crates-server/yaak-playground/src/resources.rs::replace_post | crates-server/yaak-playground/src/lib.rs:84 |  |  |  |
| yaak-playground | PATCH | /posts/:id | crates-server/yaak-playground/src/resources.rs::update_post | crates-server/yaak-playground/src/lib.rs:84 |  |  |  |
| yaak-playground | DELETE | /posts/:id | crates-server/yaak-playground/src/resources.rs::delete_post | crates-server/yaak-playground/src/lib.rs:84 |  |  |  |
| yaak-playground | POST | /auth/token | crates-server/yaak-playground/src/auth.rs::create_token | crates-server/yaak-playground/src/lib.rs:90 |  |  |  |
| yaak-playground | GET | /auth/me | crates-server/yaak-playground/src/auth.rs::me | crates-server/yaak-playground/src/lib.rs:91 |  |  |  |
| yaak-playground | POST | /auth/session | crates-server/yaak-playground/src/auth.rs::create_session | crates-server/yaak-playground/src/lib.rs:93 |  |  |  |
| yaak-playground | GET | /auth/session | crates-server/yaak-playground/src/auth.rs::session | crates-server/yaak-playground/src/lib.rs:93 |  |  |  |
| yaak-playground | DELETE | /auth/session | crates-server/yaak-playground/src/auth.rs::delete_session | crates-server/yaak-playground/src/lib.rs:93 |  |  |  |
| yaak-mcp | * | /mcp | crates/yaak-mcp/src/http.rs::route | crates/yaak-mcp/src/http.rs:21 | streamable HTTP transport of `yaak mcp --http`, default port 64343 (http.rs:20) |  |  |
| yaak-plugins | WS | ws://127.0.0.1:<port> | crates/yaak-plugins/src/server_ws.rs | crates/yaak-plugins/src/manager.rs:141 | plugin event socket the Node plugin runtime connects to; port random unless YAAK_PLUGIN_SERVER_PORT was set at compile time | TcpListener::bind |  |
| yaak-proxy-lib | GET | /status | crates-proxy/yaak-proxy-lib/src/control.rs::route | crates-proxy/yaak-proxy-lib/src/control.rs:523 |  | ["status"] | bearer token written to control.json |
| yaak-proxy-lib | POST | /start | crates-proxy/yaak-proxy-lib/src/control.rs::route | crates-proxy/yaak-proxy-lib/src/control.rs:524 |  | ["start"] | bearer token written to control.json |
| yaak-proxy-lib | POST | /stop | crates-proxy/yaak-proxy-lib/src/control.rs::route | crates-proxy/yaak-proxy-lib/src/control.rs:529 |  | ["stop"] | bearer token written to control.json |
| yaak-proxy-lib | POST | /recording | crates-proxy/yaak-proxy-lib/src/control.rs::route | crates-proxy/yaak-proxy-lib/src/control.rs:534 |  | ["recording"] | bearer token written to control.json |
| yaak-proxy-lib | GET | /decrypt | crates-proxy/yaak-proxy-lib/src/control.rs::route | crates-proxy/yaak-proxy-lib/src/control.rs:539 |  | ["decrypt"] | bearer token written to control.json |
| yaak-proxy-lib | PUT | /decrypt | crates-proxy/yaak-proxy-lib/src/control.rs::route | crates-proxy/yaak-proxy-lib/src/control.rs:544 |  | ["decrypt"] | bearer token written to control.json |
| yaak-proxy-lib | GET | /flows | crates-proxy/yaak-proxy-lib/src/control.rs::route | crates-proxy/yaak-proxy-lib/src/control.rs:548 |  | ["flows"] | bearer token written to control.json |
| yaak-proxy-lib | POST | /flows/clear | crates-proxy/yaak-proxy-lib/src/control.rs::route | crates-proxy/yaak-proxy-lib/src/control.rs:552 |  | ["flows", "clear"] | bearer token written to control.json |
| yaak-proxy-lib | GET | /flows/{id} | crates-proxy/yaak-proxy-lib/src/control.rs::route | crates-proxy/yaak-proxy-lib/src/control.rs:556 |  | ["flows", id] | bearer token written to control.json |
| yaak-proxy-lib | GET | /flows/{id}/request-body | crates-proxy/yaak-proxy-lib/src/control.rs::route | crates-proxy/yaak-proxy-lib/src/control.rs:563 |  | ["flows", id, "request-body"] | bearer token written to control.json |
| yaak-proxy-lib | GET | /flows/{id}/response-body | crates-proxy/yaak-proxy-lib/src/control.rs::route | crates-proxy/yaak-proxy-lib/src/control.rs:564 |  | ["flows", id, "response-body"] | bearer token written to control.json |
| yaak-proxy-lib | GET | /flows/{id}/messages | crates-proxy/yaak-proxy-lib/src/control.rs::route | crates-proxy/yaak-proxy-lib/src/control.rs:567 |  | ["flows", id, "messages"] | bearer token written to control.json |
| yaak-proxy-lib | GET | /flows/{id}/messages/{seq} | crates-proxy/yaak-proxy-lib/src/control.rs::route | crates-proxy/yaak-proxy-lib/src/control.rs:575 |  | ["flows", id, "messages", seq] | bearer token written to control.json |
| yaak-proxy-lib | GET | /grpc-schemas | crates-proxy/yaak-proxy-lib/src/control.rs::route | crates-proxy/yaak-proxy-lib/src/control.rs:595 |  | ["grpc-schemas"] | bearer token written to control.json |
| yaak-proxy-lib | POST | /grpc-schemas | crates-proxy/yaak-proxy-lib/src/control.rs::route | crates-proxy/yaak-proxy-lib/src/control.rs:596 |  | ["grpc-schemas"] | bearer token written to control.json |
| yaak-proxy-lib | POST | /grpc-schemas/reflect | crates-proxy/yaak-proxy-lib/src/control.rs::route | crates-proxy/yaak-proxy-lib/src/control.rs:602 |  | ["grpc-schemas", "reflect"] | bearer token written to control.json |
| yaak-proxy-lib | DELETE | /grpc-schemas/{id} | crates-proxy/yaak-proxy-lib/src/control.rs::route | crates-proxy/yaak-proxy-lib/src/control.rs:609 |  | ["grpc-schemas", id] | bearer token written to control.json |
| yaak-proxy-lib | POST | /flows/{id}/save | crates-proxy/yaak-proxy-lib/src/control.rs::route | crates-proxy/yaak-proxy-lib/src/control.rs:612 |  | ["flows", id, "save"] | bearer token written to control.json |
| yaak-proxy-lib | GET | /har | crates-proxy/yaak-proxy-lib/src/control.rs::route | crates-proxy/yaak-proxy-lib/src/control.rs:618 |  | ["har"] | bearer token written to control.json |
| yaak-proxy-lib | GET | /ca | crates-proxy/yaak-proxy-lib/src/control.rs::route | crates-proxy/yaak-proxy-lib/src/control.rs:623 |  | ["ca"] | bearer token written to control.json |
| yaak-proxy-lib | POST | /ca/trust | crates-proxy/yaak-proxy-lib/src/control.rs::route | crates-proxy/yaak-proxy-lib/src/control.rs:631 |  | ["ca", "trust"] | bearer token written to control.json |
| yaak-proxy-lib | GET | /passthrough | crates-proxy/yaak-proxy-lib/src/control.rs::route | crates-proxy/yaak-proxy-lib/src/control.rs:632 |  | ["passthrough"] | bearer token written to control.json |
| yaak-proxy-lib | POST | /passthrough/forget | crates-proxy/yaak-proxy-lib/src/control.rs::route | crates-proxy/yaak-proxy-lib/src/control.rs:635 |  | ["passthrough", "forget"] | bearer token written to control.json |
| yaak-proxy-lib | GET | /tunnels/reconnectable | crates-proxy/yaak-proxy-lib/src/control.rs::route | crates-proxy/yaak-proxy-lib/src/control.rs:639 |  | ["tunnels", "reconnectable"] | bearer token written to control.json |
| yaak-proxy-lib | POST | /tunnels/reconnect | crates-proxy/yaak-proxy-lib/src/control.rs::route | crates-proxy/yaak-proxy-lib/src/control.rs:644 |  | ["tunnels", "reconnect"] | bearer token written to control.json |
| yaak-proxy-lib | GET | /system-proxy | crates-proxy/yaak-proxy-lib/src/control.rs::route | crates-proxy/yaak-proxy-lib/src/control.rs:650 |  | ["system-proxy"] | bearer token written to control.json |
| yaak-proxy-lib | POST | /system-proxy | crates-proxy/yaak-proxy-lib/src/control.rs::route | crates-proxy/yaak-proxy-lib/src/control.rs:654 |  | ["system-proxy"] | bearer token written to control.json |
| yaak-proxy-lib | GET | /workspaces | crates-proxy/yaak-proxy-lib/src/control.rs::route | crates-proxy/yaak-proxy-lib/src/control.rs:659 |  | ["workspaces"] | bearer token written to control.json |

### ipc

| name | kind | module | module_root | handler | at | registered_at | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rpc | ipc_command | yaak-app-client | crates-tauri/yaak-app-client | crates-tauri/yaak-app-client/src/rpc_ext.rs::rpc | crates-tauri/yaak-app-client/src/rpc_ext.rs:304 | crates-tauri/yaak-app-client/src/lib.rs:1369 | the one client command: dispatches the yaak-rpc-schema commands listed under rpc |
| plugin:yaak-fonts\|list | ipc_command | yaak-fonts | crates-tauri/yaak-fonts | crates-tauri/yaak-fonts/src/commands.rs::list | crates-tauri/yaak-fonts/src/commands.rs:16 | crates-tauri/yaak-fonts/src/lib.rs:14 |  |
| plugin:yaak-license\|check | ipc_command | yaak-license | crates-tauri/yaak-license | crates-tauri/yaak-license/src/commands.rs::check | crates-tauri/yaak-license/src/commands.rs:5 | crates-tauri/yaak-license/src/lib.rs:15 |  |
| plugin:yaak-license\|activate | ipc_command | yaak-license | crates-tauri/yaak-license | crates-tauri/yaak-license/src/commands.rs::activate | crates-tauri/yaak-license/src/commands.rs:10 | crates-tauri/yaak-license/src/lib.rs:15 |  |
| plugin:yaak-license\|deactivate | ipc_command | yaak-license | crates-tauri/yaak-license | crates-tauri/yaak-license/src/commands.rs::deactivate | crates-tauri/yaak-license/src/commands.rs:15 | crates-tauri/yaak-license/src/lib.rs:15 |  |
| plugin:yaak-mac-window\|set_title | ipc_command | yaak-mac-window | crates-tauri/yaak-mac-window | crates-tauri/yaak-mac-window/src/commands.rs::set_title | crates-tauri/yaak-mac-window/src/commands.rs:3 | crates-tauri/yaak-mac-window/src/lib.rs:34 |  |
| plugin:yaak-mac-window\|set_theme | ipc_command | yaak-mac-window | crates-tauri/yaak-mac-window | crates-tauri/yaak-mac-window/src/commands.rs::set_theme | crates-tauri/yaak-mac-window/src/commands.rs:16 | crates-tauri/yaak-mac-window/src/lib.rs:34 |  |
| rpc | ipc_command | yaak-app-proxy | crates-tauri/yaak-app-proxy | crates-tauri/yaak-app-proxy/src/lib.rs::rpc | crates-tauri/yaak-app-proxy/src/lib.rs:160 | crates-tauri/yaak-app-proxy/src/lib.rs:241 | dispatches the define_rpc! commands of yaak-proxy-lib listed under rpc |
| set_go_menu | ipc_command | yaak-app-proxy | crates-tauri/yaak-app-proxy | crates-tauri/yaak-app-proxy/src/lib.rs::set_go_menu | crates-tauri/yaak-app-proxy/src/lib.rs:171 | crates-tauri/yaak-app-proxy/src/lib.rs:242 |  |
| cmd_open_settings | ipc_command | yaak-app-proxy | crates-tauri/yaak-app-proxy | crates-tauri/yaak-app-proxy/src/lib.rs::cmd_open_settings | crates-tauri/yaak-app-proxy/src/lib.rs:124 | crates-tauri/yaak-app-proxy/src/lib.rs:243 |  |
| cmd_updater_enabled | ipc_command | yaak-app-proxy | crates-tauri/yaak-app-proxy | crates-tauri/yaak-app-proxy/src/updates.rs::cmd_updater_enabled | crates-tauri/yaak-app-proxy/src/updates.rs:42 | crates-tauri/yaak-app-proxy/src/lib.rs:244 |  |
| cmd_check_for_updates | ipc_command | yaak-app-proxy | crates-tauri/yaak-app-proxy | crates-tauri/yaak-app-proxy/src/updates.rs::cmd_check_for_updates | crates-tauri/yaak-app-proxy/src/updates.rs:50 | crates-tauri/yaak-app-proxy/src/lib.rs:245 |  |
| cmd_restart | ipc_command | yaak-app-proxy | crates-tauri/yaak-app-proxy | crates-tauri/yaak-app-proxy/src/updates.rs::cmd_restart | crates-tauri/yaak-app-proxy/src/updates.rs:73 | crates-tauri/yaak-app-proxy/src/lib.rs:246 |  |

### page

| module | module_root | template | route | at | title | rendered_by |
| --- | --- | --- | --- | --- | --- | --- |
| @yaakapp/yaak-client | apps/yaak-client | apps/yaak-client/routes/__root.tsx | (root) | apps/yaak-client/routes/__root.tsx:22 |  |  |
| @yaakapp/yaak-client | apps/yaak-client | apps/yaak-client/routes/index.tsx | / | apps/yaak-client/routes/index.tsx:10 |  |  |
| @yaakapp/yaak-client | apps/yaak-client | apps/yaak-client/routes/workspaces/index.tsx | /workspaces/ | apps/yaak-client/routes/workspaces/index.tsx:4 |  |  |
| @yaakapp/yaak-client | apps/yaak-client | apps/yaak-client/routes/workspaces/$workspaceId/index.tsx | /workspaces/$workspaceId/ | apps/yaak-client/routes/workspaces/$workspaceId/index.tsx:18 |  |  |
| @yaakapp/yaak-client | apps/yaak-client | apps/yaak-client/routes/workspaces/$workspaceId/settings.tsx | /workspaces/$workspaceId/settings | apps/yaak-client/routes/workspaces/$workspaceId/settings.tsx:9 |  |  |
| @yaakapp/yaak-client | apps/yaak-client | apps/yaak-client/routes/workspaces/$workspaceId/requests/$requestId.tsx | /workspaces/$workspaceId/requests/$requestId | apps/yaak-client/routes/workspaces/$workspaceId/requests/$requestId.tsx:8 |  |  |
| @yaakapp/yaak-proxy | apps/yaak-proxy | apps/yaak-proxy/index.html |  | apps/yaak-proxy/main.tsx:43 | Proxy main window | apps/yaak-proxy/components/ProxyLayout.tsx::ProxyLayout |

### main

| module | module_root | symbol | at | how |
| --- | --- | --- | --- | --- |
| yaak-app-client | crates-tauri/yaak-app-client | crates-tauri/yaak-app-client/src/main.rs::main | crates-tauri/yaak-app-client/src/main.rs:3 | desktop executable of the API client, calls tauri_app_client_lib::run() |
| yaak-app-proxy | crates-tauri/yaak-app-proxy | crates-tauri/yaak-app-proxy/src/main.rs::main | crates-tauri/yaak-app-proxy/src/main.rs:3 | desktop executable of the HTTP debugging proxy; --helper-status prints the helper diagnosis |
| yaak-proxy-helper | crates-tauri/yaak-proxy-helper | crates-tauri/yaak-proxy-helper/src/main.rs::main | crates-tauri/yaak-proxy-helper/src/main.rs:2 | macOS privileged helper daemon; exits with an error on other systems |
| yaak-cli | crates-cli/yaak-cli | crates-cli/yaak-cli/src/main.rs::main | crates-cli/yaak-cli/src/main.rs:28 | the `yaak` command-line tool |
| yaak-web | crates-server/yaak-web | crates-server/yaak-web/src/main.rs::main | crates-server/yaak-web/src/main.rs:9 | Axum send server for Yaak in a browser, binds HOST:PORT |
| yaak-playground | crates-server/yaak-playground | crates-server/yaak-playground/src/main.rs::main | crates-server/yaak-playground/src/main.rs:7 | Axum demo API behind yaak.run |
| @yaakapp-internal/plugin-runtime | packages/plugin-runtime | packages/plugin-runtime/src/index.ts | packages/plugin-runtime/src/index.ts:19 | Node process started by the app; connects to the plugin websocket at HOST:PORT |
| @yaakapp/yaak-client | apps/yaak-client | apps/yaak-client/main.tsx | apps/yaak-client/main.tsx:42 | React entry of the client webview and browser tab |
| @yaakapp/yaak-proxy | apps/yaak-proxy | apps/yaak-proxy/main.tsx | apps/yaak-proxy/main.tsx:43 | React entry of the proxy webview |
| @yaakapp-internal/platform | packages/platform | packages/platform/src/web/worker.ts | packages/platform/src/web/worker.ts:99 | SharedWorker of the browser tier that loads the wasm model engine |

## 10. Routes and their callers

| kind | module | method | path | from | caller | handler | at | registered_at |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tauri_ipc | yaak-app-client | INVOKE | rpc | @yaakapp-internal/platform | packages/platform/src/tauri/index.ts:104 | crates-tauri/yaak-app-client/src/rpc_ext.rs::rpc | crates-tauri/yaak-app-client/src/rpc_ext.rs:304 | crates-tauri/yaak-app-client/src/lib.rs:1369 |
| tauri_ipc | yaak-fonts | INVOKE | plugin:yaak-fonts\|list | @yaakapp-internal/fonts | crates-tauri/yaak-fonts/index.ts:6 | crates-tauri/yaak-fonts/src/commands.rs::list | crates-tauri/yaak-fonts/src/commands.rs:16 | crates-tauri/yaak-fonts/src/lib.rs:14 |
| tauri_ipc | yaak-license | INVOKE | plugin:yaak-license\|check | @yaakapp-internal/license | crates-tauri/yaak-license/index.ts:12 | crates-tauri/yaak-license/src/commands.rs::check | crates-tauri/yaak-license/src/commands.rs:5 | crates-tauri/yaak-license/src/lib.rs:15 |
| tauri_ipc | yaak-license | INVOKE | plugin:yaak-license\|activate | @yaakapp-internal/license | crates-tauri/yaak-license/index.ts:19 | crates-tauri/yaak-license/src/commands.rs::activate | crates-tauri/yaak-license/src/commands.rs:10 | crates-tauri/yaak-license/src/lib.rs:15 |
| tauri_ipc | yaak-license | INVOKE | plugin:yaak-license\|deactivate | @yaakapp-internal/license | crates-tauri/yaak-license/index.ts:25 | crates-tauri/yaak-license/src/commands.rs::deactivate | crates-tauri/yaak-license/src/commands.rs:15 | crates-tauri/yaak-license/src/lib.rs:15 |
| tauri_ipc | yaak-mac-window | INVOKE | plugin:yaak-mac-window\|set_title | @yaakapp-internal/mac-window | crates-tauri/yaak-mac-window/index.ts:4 | crates-tauri/yaak-mac-window/src/commands.rs::set_title | crates-tauri/yaak-mac-window/src/commands.rs:3 | crates-tauri/yaak-mac-window/src/lib.rs:34 |
| tauri_ipc | yaak-mac-window | INVOKE | plugin:yaak-mac-window\|set_theme | @yaakapp-internal/mac-window | crates-tauri/yaak-mac-window/index.ts:8 | crates-tauri/yaak-mac-window/src/commands.rs::set_theme | crates-tauri/yaak-mac-window/src/commands.rs:16 | crates-tauri/yaak-mac-window/src/lib.rs:34 |
| tauri_ipc | yaak-app-proxy | INVOKE | rpc | @yaakapp/yaak-proxy | apps/yaak-proxy/lib/rpc.ts:10 | crates-tauri/yaak-app-proxy/src/lib.rs::rpc | crates-tauri/yaak-app-proxy/src/lib.rs:160 | crates-tauri/yaak-app-proxy/src/lib.rs:241 |
| tauri_ipc | yaak-app-proxy | INVOKE | set_go_menu | @yaakapp/yaak-proxy | apps/yaak-proxy/lib/navigation.ts:243 | crates-tauri/yaak-app-proxy/src/lib.rs::set_go_menu | crates-tauri/yaak-app-proxy/src/lib.rs:171 | crates-tauri/yaak-app-proxy/src/lib.rs:242 |
| tauri_ipc | yaak-app-proxy | INVOKE | cmd_open_settings | @yaakapp/yaak-proxy | apps/yaak-proxy/components/Settings.tsx:267 | crates-tauri/yaak-app-proxy/src/lib.rs::cmd_open_settings | crates-tauri/yaak-app-proxy/src/lib.rs:124 | crates-tauri/yaak-app-proxy/src/lib.rs:243 |
| tauri_ipc | yaak-app-proxy | INVOKE | cmd_updater_enabled | @yaakapp/yaak-proxy | apps/yaak-proxy/lib/updates.ts:37 | crates-tauri/yaak-app-proxy/src/updates.rs::cmd_updater_enabled | crates-tauri/yaak-app-proxy/src/updates.rs:42 | crates-tauri/yaak-app-proxy/src/lib.rs:244 |
| tauri_ipc | yaak-app-proxy | INVOKE | cmd_check_for_updates | @yaakapp/yaak-proxy | apps/yaak-proxy/lib/updates.ts:58 | crates-tauri/yaak-app-proxy/src/updates.rs::cmd_check_for_updates | crates-tauri/yaak-app-proxy/src/updates.rs:50 | crates-tauri/yaak-app-proxy/src/lib.rs:245 |
| tauri_ipc | yaak-app-proxy | INVOKE | cmd_restart | @yaakapp/yaak-proxy | apps/yaak-proxy/lib/updates.ts:122 | crates-tauri/yaak-app-proxy/src/updates.rs::cmd_restart | crates-tauri/yaak-app-proxy/src/updates.rs:73 | crates-tauri/yaak-app-proxy/src/lib.rs:246 |
| tauri_rpc | yaak-app-client | RPC | cmd_metadata | @yaakapp/yaak-client | apps/yaak-client/lib/appInfo.ts:19 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_metadata | crates/common/yaak-rpc-schema/src/lib.rs:959 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_agent_setup_status | @yaakapp/yaak-client | apps/yaak-client/components/Settings/SettingsAgents.tsx:38 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_agent_setup_status | crates/common/yaak-rpc-schema/src/lib.rs:960 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_template_tokens_to_string | @yaakapp/yaak-client | apps/yaak-client/hooks/useTemplateTokensToString.ts:14 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_template_tokens_to_string | crates/common/yaak-rpc-schema/src/lib.rs:961 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_render_template | @yaakapp/yaak-client | apps/yaak-client/hooks/useRenderTemplate.ts:52 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_render_template | crates/common/yaak-rpc-schema/src/lib.rs:962 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_send_feedback | @yaakapp/yaak-client | apps/yaak-client/components/FeedbackToast.tsx:34 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_send_feedback | crates/common/yaak-rpc-schema/src/lib.rs:963 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_dismiss_notification | @yaakapp/yaak-client | apps/yaak-client/lib/initGlobalListeners.tsx:263 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_dismiss_notification | crates/common/yaak-rpc-schema/src/lib.rs:964 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_grpc_reflect | @yaakapp/yaak-client | apps/yaak-client/hooks/useGrpc.ts:64 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_grpc_reflect | crates/common/yaak-rpc-schema/src/lib.rs:965 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_grpc_go | @yaakapp/yaak-client | apps/yaak-client/hooks/useGrpc.ts:28 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_grpc_go | crates/common/yaak-rpc-schema/src/lib.rs:966 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_restart | @yaakapp/yaak-client | apps/yaak-client/hooks/useSettingsView.ts:65 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_restart | crates/common/yaak-rpc-schema/src/lib.rs:967 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_send_ephemeral_request | @yaakapp/yaak-client | apps/yaak-client/lib/sendEphemeralRequest.ts:12 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_send_ephemeral_request | crates/common/yaak-rpc-schema/src/lib.rs:968 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_format_json | @yaakapp/yaak-client | apps/yaak-client/lib/formatters.ts:8 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_format_json | crates/common/yaak-rpc-schema/src/lib.rs:969 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_format_graphql | @yaakapp/yaak-client | apps/yaak-client/lib/formatters.ts:27 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_format_graphql | crates/common/yaak-rpc-schema/src/lib.rs:970 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_http_response_body | @yaakapp/yaak-client | apps/yaak-client/lib/responseBody.ts:23 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_http_response_body | crates/common/yaak-rpc-schema/src/lib.rs:971 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_http_response_body_path | @yaakapp-internal/platform | packages/platform/src/tauri/index.ts:120 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_http_response_body_path | crates/common/yaak-rpc-schema/src/lib.rs:972 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_http_request_body | @yaakapp/yaak-client | apps/yaak-client/hooks/useHttpRequestBody.ts:23 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_http_request_body | crates/common/yaak-rpc-schema/src/lib.rs:973 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_get_sse_events | @yaakapp/yaak-client | apps/yaak-client/lib/responseBody.ts:39 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_get_sse_events | crates/common/yaak-rpc-schema/src/lib.rs:974 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_get_http_response_events | @yaakapp/yaak-client | apps/yaak-client/hooks/useHttpResponseEvents.ts:23 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_get_http_response_events | crates/common/yaak-rpc-schema/src/lib.rs:975 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_import_data | @yaakapp/yaak-client | apps/yaak-client/lib/importData.tsx:24 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_import_data | crates/common/yaak-rpc-schema/src/lib.rs:976 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_commit_import | @yaakapp/yaak-client | apps/yaak-client/lib/importData.tsx:69 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_commit_import | crates/common/yaak-rpc-schema/src/lib.rs:977 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_list_import_sources | @yaakapp/yaak-client | apps/yaak-client/lib/importData.tsx:35 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_list_import_sources | crates/common/yaak-rpc-schema/src/lib.rs:978 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_import_sources_for_origin | @yaakapp/yaak-client | apps/yaak-client/lib/importData.tsx:37 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_import_sources_for_origin | crates/common/yaak-rpc-schema/src/lib.rs:979 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_detect_import_source | @yaakapp/yaak-client | apps/yaak-client/lib/importData.tsx:31 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_detect_import_source | crates/common/yaak-rpc-schema/src/lib.rs:980 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_http_request_actions | @yaakapp/yaak-client | apps/yaak-client/hooks/useHttpRequestActions.ts:33 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_http_request_actions | crates/common/yaak-rpc-schema/src/lib.rs:981 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_websocket_request_actions | @yaakapp/yaak-client | apps/yaak-client/hooks/useWebsocketRequestActions.ts:34 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_websocket_request_actions | crates/common/yaak-rpc-schema/src/lib.rs:982 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_call_websocket_request_action | @yaakapp/yaak-client | apps/yaak-client/hooks/useWebsocketRequestActions.ts:46 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_call_websocket_request_action | crates/common/yaak-rpc-schema/src/lib.rs:983 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_workspace_actions | @yaakapp/yaak-client | apps/yaak-client/hooks/useWorkspaceActions.ts:33 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_workspace_actions | crates/common/yaak-rpc-schema/src/lib.rs:984 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_call_workspace_action | @yaakapp/yaak-client | apps/yaak-client/hooks/useWorkspaceActions.ts:44 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_call_workspace_action | crates/common/yaak-rpc-schema/src/lib.rs:985 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_folder_actions | @yaakapp/yaak-client | apps/yaak-client/hooks/useFolderActions.ts:33 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_folder_actions | crates/common/yaak-rpc-schema/src/lib.rs:986 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_call_folder_action | @yaakapp/yaak-client | apps/yaak-client/hooks/useFolderActions.ts:44 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_call_folder_action | crates/common/yaak-rpc-schema/src/lib.rs:987 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_grpc_request_actions | @yaakapp/yaak-client | apps/yaak-client/hooks/useGrpcRequestActions.ts:36 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_grpc_request_actions | crates/common/yaak-rpc-schema/src/lib.rs:988 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_template_function_summaries | @yaakapp/yaak-client | apps/yaak-client/hooks/useTemplateFunctions.tsx:53 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_template_function_summaries | crates/common/yaak-rpc-schema/src/lib.rs:989 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_template_function_config | @yaakapp/yaak-client | apps/yaak-client/hooks/useTemplateFunctionConfig.ts:67 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_template_function_config | crates/common/yaak-rpc-schema/src/lib.rs:990 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_get_http_authentication_summaries | @yaakapp/yaak-client | apps/yaak-client/hooks/useHttpAuthentication.ts:35 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_get_http_authentication_summaries | crates/common/yaak-rpc-schema/src/lib.rs:991 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_get_http_authentication_config | @yaakapp/yaak-client | apps/yaak-client/hooks/useHttpAuthenticationConfig.ts:52 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_get_http_authentication_config | crates/common/yaak-rpc-schema/src/lib.rs:992 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_call_http_request_action | @yaakapp/yaak-client | apps/yaak-client/hooks/useHttpRequestActions.ts:44 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_call_http_request_action | crates/common/yaak-rpc-schema/src/lib.rs:993 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_call_grpc_request_action | @yaakapp/yaak-client | apps/yaak-client/hooks/useGrpcRequestActions.ts:49 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_call_grpc_request_action | crates/common/yaak-rpc-schema/src/lib.rs:994 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_call_http_authentication_action | @yaakapp/yaak-client | apps/yaak-client/hooks/useHttpAuthenticationConfig.ts:68 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_call_http_authentication_action | crates/common/yaak-rpc-schema/src/lib.rs:995 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_curl_to_request | @yaakapp/yaak-client | apps/yaak-client/commands/importCurl.ts:23 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_curl_to_request | crates/common/yaak-rpc-schema/src/lib.rs:996 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_export_data | @yaakapp/yaak-client | apps/yaak-client/components/ExportDataDialog.tsx:68 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_export_data | crates/common/yaak-rpc-schema/src/lib.rs:997 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_create_example_workspace | @yaakapp/yaak-client | apps/yaak-client/lib/onboarding.ts:35 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_create_example_workspace | crates/common/yaak-rpc-schema/src/lib.rs:998 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_save_base64_to_binary | @yaakapp-internal/platform | packages/platform/src/tauri/index.ts:171 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_save_base64_to_binary | crates/common/yaak-rpc-schema/src/lib.rs:999 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_save_response | @yaakapp/yaak-client | apps/yaak-client/hooks/useSaveResponse.tsx:32 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_save_response | crates/common/yaak-rpc-schema/src/lib.rs:1000 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_send_http_request | @yaakapp/yaak-client | apps/yaak-client/hooks/useSendAnyHttpRequest.ts:20 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_send_http_request | crates/common/yaak-rpc-schema/src/lib.rs:1001 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_reload_plugins | @yaakapp/yaak-client | apps/yaak-client/hooks/usePlugins.ts:29 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_reload_plugins | crates/common/yaak-rpc-schema/src/lib.rs:1002 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_plugin_info | @yaakapp/yaak-client | apps/yaak-client/hooks/usePluginInfo.ts:22 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_plugin_info | crates/common/yaak-rpc-schema/src/lib.rs:1003 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_delete_all_grpc_connections | @yaakapp/yaak-client | apps/yaak-client/hooks/useDeleteGrpcConnections.ts:9 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_delete_all_grpc_connections | crates/common/yaak-rpc-schema/src/lib.rs:1004 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_delete_send_history | @yaakapp/yaak-client | apps/yaak-client/hooks/useDeleteSendHistory.tsx:48 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_delete_send_history | crates/common/yaak-rpc-schema/src/lib.rs:1005 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_delete_all_http_responses | @yaakapp/yaak-client | apps/yaak-client/hooks/useDeleteHttpResponses.ts:9 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_delete_all_http_responses | crates/common/yaak-rpc-schema/src/lib.rs:1006 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_get_workspace_meta | @yaakapp/yaak-client | apps/yaak-client/components/CreateWorkspaceDialog.tsx:42 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_get_workspace_meta | crates/common/yaak-rpc-schema/src/lib.rs:1007 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_new_child_window | @yaakapp/yaak-client | apps/yaak-client/commands/openSettings.tsx:41 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_new_child_window | crates/common/yaak-rpc-schema/src/lib.rs:1008 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_new_main_window | @yaakapp/yaak-client | apps/yaak-client/commands/switchWorkspace.tsx:36 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_new_main_window | crates/common/yaak-rpc-schema/src/lib.rs:1009 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_check_for_updates | @yaakapp/yaak-client | apps/yaak-client/hooks/useCheckForUpdates.tsx:12 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_check_for_updates | crates/common/yaak-rpc-schema/src/lib.rs:1010 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_decrypt_template | @yaakapp/yaak-client | apps/yaak-client/lib/encryption.ts:42 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_decrypt_template | crates/common/yaak-rpc-schema/src/lib.rs:1011 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_secure_template | @yaakapp/yaak-client | apps/yaak-client/lib/encryption.ts:56 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_secure_template | crates/common/yaak-rpc-schema/src/lib.rs:1012 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_get_themes | @yaakapp/yaak-client | apps/yaak-client/lib/themes.ts:11 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_get_themes | crates/common/yaak-rpc-schema/src/lib.rs:1013 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_enable_encryption | @yaakapp-internal/crypto | crates/yaak-crypto/index.ts:4 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_enable_encryption | crates/common/yaak-rpc-schema/src/lib.rs:1014 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_reveal_workspace_key | @yaakapp-internal/crypto | crates/yaak-crypto/index.ts:8 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_reveal_workspace_key | crates/common/yaak-rpc-schema/src/lib.rs:1015 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_set_workspace_key | @yaakapp-internal/crypto | crates/yaak-crypto/index.ts:12 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_set_workspace_key | crates/common/yaak-rpc-schema/src/lib.rs:1016 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_disable_encryption | @yaakapp-internal/crypto | crates/yaak-crypto/index.ts:16 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_disable_encryption | crates/common/yaak-rpc-schema/src/lib.rs:1017 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_default_headers | @yaakapp/yaak-client | apps/yaak-client/lib/defaultHeaders.ts:8 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_default_headers | crates/common/yaak-rpc-schema/src/lib.rs:1018 |  |
| tauri_rpc | yaak-app-client | RPC | models_upsert | @yaakapp-internal/models | crates/yaak-models/guest-js/store.ts:288 | crates-tauri/yaak-app-client/src/rpc_ext.rs::models_upsert | crates/common/yaak-rpc-schema/src/lib.rs:1019 |  |
| tauri_rpc | yaak-app-client | RPC | models_delete | @yaakapp-internal/models | crates/yaak-models/guest-js/store.ts:305 | crates-tauri/yaak-app-client/src/rpc_ext.rs::models_delete | crates/common/yaak-rpc-schema/src/lib.rs:1020 |  |
| tauri_rpc | yaak-app-client | RPC | models_duplicate | @yaakapp-internal/models | crates/yaak-models/guest-js/store.ts:331 | crates-tauri/yaak-app-client/src/rpc_ext.rs::models_duplicate | crates/common/yaak-rpc-schema/src/lib.rs:1021 |  |
| tauri_rpc | yaak-app-client | RPC | models_websocket_events | @yaakapp/yaak-client | apps/yaak-client/hooks/usePinnedWebsocketConnection.ts:61 | crates-tauri/yaak-app-client/src/rpc_ext.rs::models_websocket_events | crates/common/yaak-rpc-schema/src/lib.rs:1022 |  |
| tauri_rpc | yaak-app-client | RPC | models_grpc_events | @yaakapp/yaak-client | apps/yaak-client/hooks/usePinnedGrpcConnection.ts:74 | crates-tauri/yaak-app-client/src/rpc_ext.rs::models_grpc_events | crates/common/yaak-rpc-schema/src/lib.rs:1023 |  |
| tauri_rpc | yaak-app-client | RPC | models_get_settings | @yaakapp/yaak-client | apps/yaak-client/lib/settings.ts:5 | crates-tauri/yaak-app-client/src/rpc_ext.rs::models_get_settings | crates/common/yaak-rpc-schema/src/lib.rs:1024 |  |
| tauri_rpc | yaak-app-client | RPC | models_get_graphql_introspection | @yaakapp/yaak-client | apps/yaak-client/hooks/useIntrospectGraphQL.ts:235 | crates-tauri/yaak-app-client/src/rpc_ext.rs::models_get_graphql_introspection | crates/common/yaak-rpc-schema/src/lib.rs:1025 |  |
| tauri_rpc | yaak-app-client | RPC | models_upsert_graphql_introspection | @yaakapp/yaak-client | apps/yaak-client/hooks/useIntrospectGraphQL.ts:42 | crates-tauri/yaak-app-client/src/rpc_ext.rs::models_upsert_graphql_introspection | crates/common/yaak-rpc-schema/src/lib.rs:1026 |  |
| tauri_rpc | yaak-app-client | RPC | models_workspace_models | @yaakapp-internal/models | crates/yaak-models/guest-js/store.ts:211 | crates-tauri/yaak-app-client/src/rpc_ext.rs::models_workspace_models | crates/common/yaak-rpc-schema/src/lib.rs:1027 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_git_checkout | @yaakapp-internal/git | crates/yaak-git/index.ts:249 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_git_checkout | crates/common/yaak-rpc-schema/src/lib.rs:1028 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_git_branch | @yaakapp-internal/git | crates/yaak-git/index.ts:220 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_git_branch | crates/common/yaak-rpc-schema/src/lib.rs:1029 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_git_delete_branch | @yaakapp-internal/git | crates/yaak-git/index.ts:234 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_git_delete_branch | crates/common/yaak-rpc-schema/src/lib.rs:1030 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_git_delete_remote_branch | @yaakapp-internal/git | crates/yaak-git/index.ts:239 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_git_delete_remote_branch | crates/common/yaak-rpc-schema/src/lib.rs:1031 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_git_merge_branch | @yaakapp-internal/git | crates/yaak-git/index.ts:225 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_git_merge_branch | crates/common/yaak-rpc-schema/src/lib.rs:1032 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_git_rename_branch | @yaakapp-internal/git | crates/yaak-git/index.ts:244 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_git_rename_branch | crates/common/yaak-rpc-schema/src/lib.rs:1033 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_git_status | @yaakapp-internal/git | crates/yaak-git/index.ts:151 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_git_status | crates/common/yaak-rpc-schema/src/lib.rs:1034 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_git_branch_info | @yaakapp-internal/git | crates/yaak-git/index.ts:100 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_git_branch_info | crates/common/yaak-rpc-schema/src/lib.rs:1035 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_git_worktree_status | @yaakapp-internal/git | crates/yaak-git/index.ts:61 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_git_worktree_status | crates/common/yaak-rpc-schema/src/lib.rs:1036 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_git_log | @yaakapp-internal/git | crates/yaak-git/index.ts:115 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_git_log | crates/common/yaak-rpc-schema/src/lib.rs:1037 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_git_log_for_file | @yaakapp-internal/git | crates/yaak-git/index.ts:116 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_git_log_for_file | crates/common/yaak-rpc-schema/src/lib.rs:1038 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_git_file_diff_for_commit | @yaakapp-internal/git | crates/yaak-git/index.ts:131 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_git_file_diff_for_commit | crates/common/yaak-rpc-schema/src/lib.rs:1039 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_git_initialize | @yaakapp-internal/git | crates/yaak-git/index.ts:200 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_git_initialize | crates/common/yaak-rpc-schema/src/lib.rs:1040 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_git_clone | @yaakapp-internal/git | crates/yaak-git/index.ts:406 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_git_clone | crates/common/yaak-rpc-schema/src/lib.rs:1041 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_git_commit | @yaakapp-internal/git | crates/yaak-git/index.ts:254 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_git_commit | crates/common/yaak-rpc-schema/src/lib.rs:1042 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_git_fetch_all | @yaakapp-internal/git | crates/yaak-git/index.ts:91 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_git_fetch_all | crates/common/yaak-rpc-schema/src/lib.rs:1043 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_git_push | @yaakapp-internal/git | crates/yaak-git/index.ts:171 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_git_push | crates/common/yaak-rpc-schema/src/lib.rs:1044 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_git_pull | @yaakapp-internal/git | crates/yaak-git/index.ts:274 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_git_pull | crates/common/yaak-rpc-schema/src/lib.rs:1045 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_git_pull_force_reset | @yaakapp-internal/git | crates/yaak-git/index.ts:312 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_git_pull_force_reset | crates/common/yaak-rpc-schema/src/lib.rs:1046 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_git_pull_merge | @yaakapp-internal/git | crates/yaak-git/index.ts:319 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_git_pull_merge | crates/common/yaak-rpc-schema/src/lib.rs:1047 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_git_add | @yaakapp-internal/git | crates/yaak-git/index.ts:205 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_git_add | crates/common/yaak-rpc-schema/src/lib.rs:1048 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_git_unstage | @yaakapp-internal/git | crates/yaak-git/index.ts:337 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_git_unstage | crates/common/yaak-rpc-schema/src/lib.rs:1049 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_git_reset_changes | @yaakapp-internal/git | crates/yaak-git/index.ts:342 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_git_reset_changes | crates/common/yaak-rpc-schema/src/lib.rs:1050 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_git_restore_files | @yaakapp-internal/git | crates/yaak-git/index.ts:347 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_git_restore_files | crates/common/yaak-rpc-schema/src/lib.rs:1051 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_git_restore_file_from_commit | @yaakapp-internal/git | crates/yaak-git/index.ts:356 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_git_restore_file_from_commit | crates/common/yaak-rpc-schema/src/lib.rs:1052 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_git_add_credential | @yaakapp-internal/git | crates/yaak-git/index.ts:178 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_git_add_credential | crates/common/yaak-rpc-schema/src/lib.rs:1053 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_git_remotes | @yaakapp-internal/git | crates/yaak-git/index.ts:363 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_git_remotes | crates/common/yaak-rpc-schema/src/lib.rs:1054 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_git_add_remote | @yaakapp-internal/git | crates/yaak-git/index.ts:210 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_git_add_remote | crates/common/yaak-rpc-schema/src/lib.rs:1055 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_git_rm_remote | @yaakapp-internal/git | crates/yaak-git/index.ts:215 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_git_rm_remote | crates/common/yaak-rpc-schema/src/lib.rs:1056 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_sync_calculate | @yaakapp-internal/sync | crates/yaak-sync/index.ts:9 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_sync_calculate | crates/common/yaak-rpc-schema/src/lib.rs:1057 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_sync_calculate_fs | @yaakapp-internal/sync | crates/yaak-sync/index.ts:16 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_sync_calculate_fs | crates/common/yaak-rpc-schema/src/lib.rs:1058 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_sync_apply | @yaakapp-internal/sync | crates/yaak-sync/index.ts:25 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_sync_apply | crates/common/yaak-rpc-schema/src/lib.rs:1059 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_ws_delete_connections | @yaakapp-internal/ws | crates/yaak-ws/index.ts:5 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_ws_delete_connections | crates/common/yaak-rpc-schema/src/lib.rs:1060 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_ws_send | @yaakapp-internal/ws | crates/yaak-ws/index.ts:39 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_ws_send | crates/common/yaak-rpc-schema/src/lib.rs:1061 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_ws_close | @yaakapp-internal/ws | crates/yaak-ws/index.ts:27 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_ws_close | crates/common/yaak-rpc-schema/src/lib.rs:1062 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_ws_connect | @yaakapp-internal/ws | crates/yaak-ws/index.ts:19 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_ws_connect | crates/common/yaak-rpc-schema/src/lib.rs:1063 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_plugins_search | @yaakapp-internal/plugins | crates/yaak-plugins/index.ts:9 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_plugins_search | crates/common/yaak-rpc-schema/src/lib.rs:1064 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_plugins_install | @yaakapp-internal/plugins | crates/yaak-plugins/index.ts:13 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_plugins_install | crates/common/yaak-rpc-schema/src/lib.rs:1065 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_plugins_install_from_directory | @yaakapp-internal/plugins | crates/yaak-plugins/index.ts:29 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_plugins_install_from_directory | crates/common/yaak-rpc-schema/src/lib.rs:1066 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_plugins_uninstall | @yaakapp-internal/plugins | crates/yaak-plugins/index.ts:17 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_plugins_uninstall | crates/common/yaak-rpc-schema/src/lib.rs:1067 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_plugin_init_errors | @yaakapp/yaak-client | apps/yaak-client/lib/initGlobalListeners.tsx:40 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_plugin_init_errors | crates/common/yaak-rpc-schema/src/lib.rs:1068 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_plugins_updates | @yaakapp-internal/plugins | crates/yaak-plugins/index.ts:21 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_plugins_updates | crates/common/yaak-rpc-schema/src/lib.rs:1069 |  |
| tauri_rpc | yaak-app-client | RPC | cmd_plugins_update_all | @yaakapp-internal/plugins | crates/yaak-plugins/index.ts:25 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_plugins_update_all | crates/common/yaak-rpc-schema/src/lib.rs:1070 |  |
| tauri_rpc_stream | yaak-app-client | RPC | cmd_git_watch_worktree_status | @yaakapp-internal/git | crates/yaak-git/index.ts:68 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_git_watch_worktree_status | crates/common/yaak-rpc-schema/src/lib.rs:1071 |  |
| tauri_rpc_stream | yaak-app-client | RPC | cmd_sync_watch | @yaakapp-internal/sync | crates/yaak-sync/index.ts:40 | crates-tauri/yaak-app-client/src/rpc_ext.rs::cmd_sync_watch | crates/common/yaak-rpc-schema/src/lib.rs:1072 |  |
| tauri_rpc | yaak-proxy-lib | RPC | app_icon | @yaakapp/yaak-proxy | apps/yaak-proxy/components/AppIcon.tsx:15 | crates-proxy/yaak-proxy-lib/src/lib.rs::app_icon | crates-proxy/yaak-proxy-lib/src/lib.rs:4235 |  |
| tauri_rpc | yaak-proxy-lib | RPC | list_actions | @yaakapp/yaak-proxy | apps/yaak-proxy/hooks/useActionMetadata.ts:28 | crates-proxy/yaak-proxy-lib/src/lib.rs::list_actions | crates-proxy/yaak-proxy-lib/src/lib.rs:4206 |  |
| tauri_rpc | yaak-proxy-lib | RPC | execute_action | @yaakapp/yaak-proxy | apps/yaak-proxy/lib/hotkeys.ts:99 | crates-proxy/yaak-proxy-lib/src/lib.rs::execute_action | crates-proxy/yaak-proxy-lib/src/lib.rs:4202 |  |
| tauri_rpc | yaak-proxy-lib | RPC | format_body | @yaakapp/yaak-proxy | apps/yaak-proxy/lib/body.ts:165 | crates-proxy/yaak-proxy-lib/src/lib.rs::format_body | crates-proxy/yaak-proxy-lib/src/lib.rs:4203 |  |
| tauri_rpc | yaak-proxy-lib | RPC | get_decrypt_list | @yaakapp/yaak-proxy | apps/yaak-proxy/hooks/useDecryptList.ts:26 | crates-proxy/yaak-proxy-lib/src/lib.rs::get_decrypt_list | crates-proxy/yaak-proxy-lib/src/lib.rs:4204 |  |
| tauri_rpc | yaak-proxy-lib | RPC | get_message_payload | @yaakapp/yaak-proxy | apps/yaak-proxy/hooks/useFlowMessages.ts:27 | crates-proxy/yaak-proxy-lib/src/lib.rs::get_message_payload | crates-proxy/yaak-proxy-lib/src/lib.rs:4205 |  |
| tauri_rpc | yaak-proxy-lib | RPC | list_flows | @yaakapp/yaak-proxy | apps/yaak-proxy/lib/store.ts:273 | crates-proxy/yaak-proxy-lib/src/lib.rs::list_flows | crates-proxy/yaak-proxy-lib/src/lib.rs:4207 |  |
| tauri_rpc | yaak-proxy-lib | RPC | query_schema | @yaakapp/yaak-proxy | apps/yaak-proxy/components/AddColumnDialog.tsx:66 | crates-proxy/yaak-proxy-lib/src/lib.rs::query_schema | crates-proxy/yaak-proxy-lib/src/lib.rs:4208 |  |
| tauri_rpc | yaak-proxy-lib | RPC | validate_query | @yaakapp/yaak-proxy | apps/yaak-proxy/lib/searchBox.ts:59 | crates-proxy/yaak-proxy-lib/src/lib.rs::validate_query | crates-proxy/yaak-proxy-lib/src/lib.rs:4209 |  |
| tauri_rpc | yaak-proxy-lib | RPC | watch_query | @yaakapp/yaak-proxy | apps/yaak-proxy/lib/store.ts:650 | crates-proxy/yaak-proxy-lib/src/lib.rs::watch_query | crates-proxy/yaak-proxy-lib/src/lib.rs:4210 |  |
| tauri_rpc | yaak-proxy-lib | RPC | list_saved_queries | @yaakapp/yaak-proxy | apps/yaak-proxy/lib/store.ts:481 | crates-proxy/yaak-proxy-lib/src/lib.rs::list_saved_queries | crates-proxy/yaak-proxy-lib/src/lib.rs:4211 |  |
| tauri_rpc | yaak-proxy-lib | RPC | create_saved_query | @yaakapp/yaak-proxy | apps/yaak-proxy/components/SavedSearchDialog.tsx:35 | crates-proxy/yaak-proxy-lib/src/lib.rs::create_saved_query | crates-proxy/yaak-proxy-lib/src/lib.rs:4212 |  |
| tauri_rpc | yaak-proxy-lib | RPC | rename_saved_query | @yaakapp/yaak-proxy | apps/yaak-proxy/components/SavedSearchDialog.tsx:36 | crates-proxy/yaak-proxy-lib/src/lib.rs::rename_saved_query | crates-proxy/yaak-proxy-lib/src/lib.rs:4213 |  |
| tauri_rpc | yaak-proxy-lib | RPC | delete_saved_query | @yaakapp/yaak-proxy | apps/yaak-proxy/components/Sidebar.tsx:158 | crates-proxy/yaak-proxy-lib/src/lib.rs::delete_saved_query | crates-proxy/yaak-proxy-lib/src/lib.rs:4214 |  |
| tauri_rpc | yaak-proxy-lib | RPC | list_filter_history | @yaakapp/yaak-proxy | apps/yaak-proxy/components/SearchBar.tsx:70 | crates-proxy/yaak-proxy-lib/src/lib.rs::list_filter_history | crates-proxy/yaak-proxy-lib/src/lib.rs:4215 |  |
| tauri_rpc | yaak-proxy-lib | RPC | record_filter | @yaakapp/yaak-proxy | apps/yaak-proxy/lib/navigation.ts:110 | crates-proxy/yaak-proxy-lib/src/lib.rs::record_filter | crates-proxy/yaak-proxy-lib/src/lib.rs:4216 |  |
| tauri_rpc | yaak-proxy-lib | RPC | delete_filter_history | @yaakapp/yaak-proxy | apps/yaak-proxy/components/SearchBar.tsx:297 | crates-proxy/yaak-proxy-lib/src/lib.rs::delete_filter_history | crates-proxy/yaak-proxy-lib/src/lib.rs:4217 |  |
| tauri_rpc | yaak-proxy-lib | RPC | clear_filter_history | @yaakapp/yaak-proxy | apps/yaak-proxy/components/SearchBar.tsx:305 | crates-proxy/yaak-proxy-lib/src/lib.rs::clear_filter_history | crates-proxy/yaak-proxy-lib/src/lib.rs:4218 |  |
| tauri_rpc | yaak-proxy-lib | RPC | get_last_filter | @yaakapp/yaak-proxy | apps/yaak-proxy/lib/navigation.ts:187 | crates-proxy/yaak-proxy-lib/src/lib.rs::get_last_filter | crates-proxy/yaak-proxy-lib/src/lib.rs:4219 |  |
| tauri_rpc | yaak-proxy-lib | RPC | set_last_filter | @yaakapp/yaak-proxy | apps/yaak-proxy/lib/navigation.ts:221 | crates-proxy/yaak-proxy-lib/src/lib.rs::set_last_filter | crates-proxy/yaak-proxy-lib/src/lib.rs:4220 |  |
| tauri_rpc | yaak-proxy-lib | RPC | get_window_places | @yaakapp/yaak-proxy | apps/yaak-proxy/lib/navigation.ts:181 | crates-proxy/yaak-proxy-lib/src/lib.rs::get_window_places | crates-proxy/yaak-proxy-lib/src/lib.rs:4221 |  |
| tauri_rpc | yaak-proxy-lib | RPC | set_window_places | @yaakapp/yaak-proxy | apps/yaak-proxy/lib/navigation.ts:205 | crates-proxy/yaak-proxy-lib/src/lib.rs::set_window_places | crates-proxy/yaak-proxy-lib/src/lib.rs:4222 |  |
| tauri_rpc | yaak-proxy-lib | RPC | list_messages | @yaakapp/yaak-proxy | apps/yaak-proxy/hooks/useFlowMessages.ts:25 | crates-proxy/yaak-proxy-lib/src/lib.rs::list_messages | crates-proxy/yaak-proxy-lib/src/lib.rs:4224 |  |
| tauri_rpc | yaak-proxy-lib | RPC | set_system_proxy_at_launch | @yaakapp/yaak-proxy | apps/yaak-proxy/components/SettingsProxy.tsx:56 | crates-proxy/yaak-proxy-lib/src/lib.rs::set_system_proxy_at_launch | crates-proxy/yaak-proxy-lib/src/lib.rs:4227 |  |
| tauri_rpc | yaak-proxy-lib | RPC | set_http_version | @yaakapp/yaak-proxy | apps/yaak-proxy/components/SettingsProxy.tsx:55 | crates-proxy/yaak-proxy-lib/src/lib.rs::set_http_version | crates-proxy/yaak-proxy-lib/src/lib.rs:4228 |  |
| tauri_rpc | yaak-proxy-lib | RPC | set_traffic | @yaakapp/yaak-proxy | apps/yaak-proxy/components/SettingsProxy.tsx:221 | crates-proxy/yaak-proxy-lib/src/lib.rs::set_traffic | crates-proxy/yaak-proxy-lib/src/lib.rs:4230 |  |
| tauri_rpc | yaak-proxy-lib | RPC | set_keep_traffic | @yaakapp/yaak-proxy | apps/yaak-proxy/components/SettingsProxy.tsx:245 | crates-proxy/yaak-proxy-lib/src/lib.rs::set_keep_traffic | crates-proxy/yaak-proxy-lib/src/lib.rs:4231 |  |
| tauri_rpc | yaak-proxy-lib | RPC | ca_status | @yaakapp/yaak-proxy | apps/yaak-proxy/hooks/useDecrypt.tsx:73 | crates-proxy/yaak-proxy-lib/src/lib.rs::ca_status | crates-proxy/yaak-proxy-lib/src/lib.rs:4236 |  |
| tauri_rpc | yaak-proxy-lib | RPC | ca_trust | @yaakapp/yaak-proxy | apps/yaak-proxy/hooks/useDecrypt.tsx:40 | crates-proxy/yaak-proxy-lib/src/lib.rs::ca_trust | crates-proxy/yaak-proxy-lib/src/lib.rs:4237 |  |
| tauri_rpc | yaak-proxy-lib | RPC | forget_passthrough | @yaakapp/yaak-proxy | apps/yaak-proxy/components/EncryptedCard.tsx:68 | crates-proxy/yaak-proxy-lib/src/lib.rs::forget_passthrough | crates-proxy/yaak-proxy-lib/src/lib.rs:4238 |  |
| tauri_rpc | yaak-proxy-lib | RPC | list_passthrough | @yaakapp/yaak-proxy | apps/yaak-proxy/hooks/useDecrypt.tsx:201 | crates-proxy/yaak-proxy-lib/src/lib.rs::list_passthrough | crates-proxy/yaak-proxy-lib/src/lib.rs:4239 |  |
| tauri_rpc | yaak-proxy-lib | RPC | list_reconnectable_tunnels | @yaakapp/yaak-proxy | apps/yaak-proxy/hooks/useDecrypt.tsx:181 | crates-proxy/yaak-proxy-lib/src/lib.rs::list_reconnectable_tunnels | crates-proxy/yaak-proxy-lib/src/lib.rs:4240 |  |
| tauri_rpc | yaak-proxy-lib | RPC | reconnect_tunnels | @yaakapp/yaak-proxy | apps/yaak-proxy/hooks/useDecrypt.tsx:106 | crates-proxy/yaak-proxy-lib/src/lib.rs::reconnect_tunnels | crates-proxy/yaak-proxy-lib/src/lib.rs:4241 |  |
| tauri_rpc | yaak-proxy-lib | RPC | clear_flows | @yaakapp/yaak-proxy | apps/yaak-proxy/lib/store.ts:810 | crates-proxy/yaak-proxy-lib/src/lib.rs::clear_flows | crates-proxy/yaak-proxy-lib/src/lib.rs:4242 |  |
| tauri_rpc | yaak-proxy-lib | RPC | decode_grpc_message | @yaakapp/yaak-proxy | apps/yaak-proxy/hooks/useFlowMessages.ts:28 | crates-proxy/yaak-proxy-lib/src/lib.rs::decode_grpc_message | crates-proxy/yaak-proxy-lib/src/lib.rs:4243 |  |
| tauri_rpc | yaak-proxy-lib | RPC | export_har | @yaakapp/yaak-proxy | apps/yaak-proxy/lib/flowActions.ts:63 | crates-proxy/yaak-proxy-lib/src/lib.rs::export_har | crates-proxy/yaak-proxy-lib/src/lib.rs:4244 |  |
| tauri_rpc | yaak-proxy-lib | RPC | filter_body | @yaakapp/yaak-proxy | apps/yaak-proxy/lib/body.ts:186 | crates-proxy/yaak-proxy-lib/src/lib.rs::filter_body | crates-proxy/yaak-proxy-lib/src/lib.rs:4245 |  |
| tauri_rpc | yaak-proxy-lib | RPC | get_flow_body | @yaakapp/yaak-proxy | apps/yaak-proxy/lib/body.ts:21 | crates-proxy/yaak-proxy-lib/src/lib.rs::get_flow_body | crates-proxy/yaak-proxy-lib/src/lib.rs:4246 |  |
| tauri_rpc | yaak-proxy-lib | RPC | get_proxy_state | @yaakapp/yaak-proxy | apps/yaak-proxy/lib/store.ts:833 | crates-proxy/yaak-proxy-lib/src/lib.rs::get_proxy_state | crates-proxy/yaak-proxy-lib/src/lib.rs:4247 |  |
| tauri_rpc | yaak-proxy-lib | RPC | helper_register | @yaakapp/yaak-proxy | apps/yaak-proxy/components/HelperDialog.tsx:24 | crates-proxy/yaak-proxy-lib/src/lib.rs::helper_register | crates-proxy/yaak-proxy-lib/src/lib.rs:4248 |  |
| tauri_rpc | yaak-proxy-lib | RPC | helper_unregister | @yaakapp/yaak-proxy | apps/yaak-proxy/components/SettingsProxy.tsx:179 | crates-proxy/yaak-proxy-lib/src/lib.rs::helper_unregister | crates-proxy/yaak-proxy-lib/src/lib.rs:4249 |  |
| tauri_rpc | yaak-proxy-lib | RPC | edit_decrypt_list | @yaakapp/yaak-proxy | apps/yaak-proxy/hooks/useDecrypt.tsx:80 | crates-proxy/yaak-proxy-lib/src/lib.rs::edit_decrypt_list | crates-proxy/yaak-proxy-lib/src/lib.rs:4250 |  |
| tauri_rpc | yaak-proxy-lib | RPC | list_seen | @yaakapp/yaak-proxy | apps/yaak-proxy/components/DecryptListEditor.tsx:45 | crates-proxy/yaak-proxy-lib/src/lib.rs::list_seen | crates-proxy/yaak-proxy-lib/src/lib.rs:4251 |  |
| tauri_rpc | yaak-proxy-lib | RPC | list_workspaces | @yaakapp/yaak-proxy | apps/yaak-proxy/components/SaveDialog.tsx:33 | crates-proxy/yaak-proxy-lib/src/lib.rs::list_workspaces | crates-proxy/yaak-proxy-lib/src/lib.rs:4253 |  |
| tauri_rpc | yaak-proxy-lib | RPC | preview_save | @yaakapp/yaak-proxy | apps/yaak-proxy/components/SaveDialog.tsx:68 | crates-proxy/yaak-proxy-lib/src/lib.rs::preview_save | crates-proxy/yaak-proxy-lib/src/lib.rs:4254 |  |
| tauri_rpc | yaak-proxy-lib | RPC | save_flow | @yaakapp/yaak-proxy | apps/yaak-proxy/components/SaveDialog.tsx:75 | crates-proxy/yaak-proxy-lib/src/lib.rs::save_flow | crates-proxy/yaak-proxy-lib/src/lib.rs:4256 |  |
| tauri_rpc | yaak-proxy-lib | RPC | save_flow_body | @yaakapp/yaak-proxy | apps/yaak-proxy/lib/flowActions.ts:34 | crates-proxy/yaak-proxy-lib/src/lib.rs::save_flow_body | crates-proxy/yaak-proxy-lib/src/lib.rs:4257 |  |
| tauri_rpc | yaak-proxy-lib | RPC | system_proxy_set | @yaakapp/yaak-proxy | apps/yaak-proxy/components/ProxyStatus.tsx:303 | crates-proxy/yaak-proxy-lib/src/lib.rs::system_proxy_set | crates-proxy/yaak-proxy-lib/src/lib.rs:4258 |  |
| tauri_rpc | yaak-proxy-lib | RPC | system_proxy_status | @yaakapp/yaak-proxy | apps/yaak-proxy/components/HelperDialog.tsx:23 | crates-proxy/yaak-proxy-lib/src/lib.rs::system_proxy_status | crates-proxy/yaak-proxy-lib/src/lib.rs:4259 |  |
| tauri_rpc | yaak-proxy-lib | RPC | take_over | @yaakapp/yaak-proxy | apps/yaak-proxy/components/FirstRun.tsx:24 | crates-proxy/yaak-proxy-lib/src/lib.rs::take_over | crates-proxy/yaak-proxy-lib/src/lib.rs:4260 |  |
| tauri_rpc | yaak-proxy-lib | RPC | set_port | @yaakapp/yaak-proxy | apps/yaak-proxy/components/SettingsProxy.tsx:137 | crates-proxy/yaak-proxy-lib/src/lib.rs::set_port | crates-proxy/yaak-proxy-lib/src/lib.rs:4261 |  |
| tauri_rpc | yaak-proxy-lib | RPC | get_storage_size | @yaakapp/yaak-proxy | apps/yaak-proxy/components/SettingsProxy.tsx:244 | crates-proxy/yaak-proxy-lib/src/lib.rs::get_storage_size | crates-proxy/yaak-proxy-lib/src/lib.rs:4262 |  |
| tauri_rpc | yaak-proxy-lib | RPC | reset_captured_data | @yaakapp/yaak-proxy | apps/yaak-proxy/components/SettingsProxy.tsx:286 | crates-proxy/yaak-proxy-lib/src/lib.rs::reset_captured_data | crates-proxy/yaak-proxy-lib/src/lib.rs:4263 |  |
| tauri_rpc | yaak-proxy-lib | RPC | open_terminal | @yaakapp/yaak-proxy | apps/yaak-proxy/components/SettingsProxy.tsx:332 | crates-proxy/yaak-proxy-lib/src/lib.rs::open_terminal | crates-proxy/yaak-proxy-lib/src/lib.rs:4264 |  |
| tauri_rpc | yaak-proxy-lib | RPC | query_values | @yaakapp/yaak-proxy | apps/yaak-proxy/lib/searchBox.ts:26 | crates-proxy/yaak-proxy-lib/src/lib.rs::query_values | crates-proxy/yaak-proxy-lib/src/lib.rs:4265 |  |
| tauri_rpc | yaak-proxy-lib | RPC | match_flows | @yaakapp/yaak-proxy | apps/yaak-proxy/lib/store.ts:367 | crates-proxy/yaak-proxy-lib/src/lib.rs::match_flows | crates-proxy/yaak-proxy-lib/src/lib.rs:4266 |  |
| tauri_rpc | yaak-proxy-lib | RPC | get_flows | @yaakapp/yaak-proxy | apps/yaak-proxy/lib/navigation.ts:161 | crates-proxy/yaak-proxy-lib/src/lib.rs::get_flows | crates-proxy/yaak-proxy-lib/src/lib.rs:4267 |  |
| tauri_rpc | yaak-proxy-lib | RPC | count_saved_queries | @yaakapp/yaak-proxy | apps/yaak-proxy/lib/store.ts:498 | crates-proxy/yaak-proxy-lib/src/lib.rs::count_saved_queries | crates-proxy/yaak-proxy-lib/src/lib.rs:4268 |  |
| http | yaak-web | POST | /v1/http/send | @yaakapp-internal/platform | packages/platform/src/web/send.ts:119 | crates-server/yaak-web/src/lib.rs::send_http | crates-server/yaak-web/src/lib.rs:90 |  |
| http | yaak-web | GET | /v1/health | @yaakapp-internal/platform | packages/platform/src/web/server.ts:48 | crates-server/yaak-web/src/lib.rs::health | crates-server/yaak-web/src/lib.rs:87 |  |

## 11. Calls to external services

| method | path | to | what | caller | used_by |
| --- | --- | --- | --- | --- | --- |
|  |  | Target APIs | user-defined HTTP and GraphQL requests sent by the desktop app, the CLI and the MCP server | crates/yaak/src/send.rs:740 |  |
|  |  | Target APIs | user-defined gRPC calls | crates/yaak-grpc/src/manager.rs:127 |  |
|  |  | Target APIs | gRPC server reflection | crates/yaak-grpc/src/client.rs:38 |  |
|  |  | Target APIs | user-defined WebSocket connections | crates/yaak-ws/src/connect.rs:36 |  |
|  |  | Target APIs | requests executed by the send server for browser tabs | crates-server/yaak-web/src/send.rs:226 |  |
|  |  | Target APIs | upstream connections of proxied traffic | crates/yaak-proxy/src/dial.rs:158 |  |
|  |  | Git remote | git push of a synced workspace | crates/yaak-git/src/push.rs:36 |  |
| GET |  | Yaak API | plugin registry lookups and archive downloads | crates/yaak-plugins/src/api.rs:44 | crates/yaak-plugins/src/install.rs:47 |
| POST | /api/v1/app-feedback | Yaak API | in-app feedback | crates-tauri/yaak-app-client/src/feedback.rs:44 |  |
| GET | /api/v1/whoami | Yaak API | CLI account check | crates-cli/yaak-cli/src/commands/auth.rs:142 |  |
| POST | /api/v1/plugins/publish | Yaak API | plugin publishing | crates-cli/yaak-cli/src/commands/plugin.rs:278 |  |
| POST | /licenses/activate | Yaak license server | licence activation | crates-tauri/yaak-license/src/license.rs:140 |  |
|  | /notifications | Yaak notification feed | announcements for the running version | crates-tauri/yaak-app-client/src/notifications.rs:119 |  |
|  |  | Yaak update server | Tauri updater check of the client (endpoint in tauri.release.conf.json:19) | crates-tauri/yaak-app-client/src/updates.rs:81 |  |
|  |  | Yaak update server | update check of the proxy app | crates-tauri/yaak-app-proxy/src/updates.rs:23 |  |
|  |  | Yaak update server | CLI version check | crates-cli/yaak-cli/src/version_check.rs:151 |  |
|  |  | npm registry | download of the platform binary package of the CLI | npm/cli/install.js:64 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| db.sqlite/workspaces | SQLite table | crates/yaak-models/migrations/20230225181302_init.sql:13 | entità | crates/yaak-models/src/queries/workspaces.rs::upsert_workspace, crates/yaak-models/src/queries/workspaces.rs::delete_workspace | crates/yaak-models/src/queries/workspaces.rs::get_workspace, crates/yaak-models/src/queries/workspaces.rs::list_workspaces |
| db.sqlite/folders | SQLite table | crates/yaak-models/migrations/20231103142807_folders.sql:1 | entità | crates/yaak-models/src/queries/folders.rs::upsert_folder, crates/yaak-models/src/queries/folders.rs::delete_folder | crates/yaak-models/src/queries/folders.rs::get_folder, crates/yaak-models/src/queries/folders.rs::list_folders |
| db.sqlite/environments | SQLite table | crates/yaak-models/migrations/20231022205109_environments.sql:1 | entità | crates/yaak-models/src/queries/environments.rs::upsert_environment, crates/yaak-models/src/queries/environments.rs::delete_environment | crates/yaak-models/src/queries/environments.rs::get_environment, crates/yaak-models/src/queries/environments.rs::list_environments |
| db.sqlite/http_requests | SQLite table | crates/yaak-models/migrations/20230225181302_init.sql:25 | entità | crates/yaak-models/src/queries/http_requests.rs::upsert_http_request, crates/yaak-models/src/queries/http_requests.rs::delete_http_request, crates-proxy/yaak-proxy-lib/src/save.rs:143 | crates/yaak-models/src/queries/http_requests.rs::get_http_request, crates/yaak-models/src/queries/http_requests.rs::list_http_requests |
| db.sqlite/http_responses | SQLite table | crates/yaak-models/migrations/20230225181302_init.sql:44 | entità | crates/yaak-models/src/queries/http_responses.rs::upsert_http_response, crates/yaak-models/src/queries/http_responses.rs::delete_http_response, crates/yaak/src/send.rs:649 | crates/yaak-models/src/queries/http_responses.rs::get_http_response, crates/yaak-models/src/queries/http_responses.rs::list_http_responses |
| db.sqlite/http_response_events | SQLite table | crates/yaak-models/migrations/20251221000000_http-response-events.sql:1 | entità | crates/yaak-models/src/queries/http_response_events.rs::upsert_http_response_event | crates/yaak-models/src/queries/http_response_events.rs::list_http_response_events |
| db.sqlite/grpc_requests | SQLite table | crates/yaak-models/migrations/20240203164833_grpc.sql:1 | entità | crates/yaak-models/src/queries/grpc_requests.rs::upsert_grpc_request, crates/yaak-models/src/queries/grpc_requests.rs::delete_grpc_request | crates/yaak-models/src/queries/grpc_requests.rs::get_grpc_request, crates/yaak-models/src/queries/grpc_requests.rs::list_grpc_requests |
| db.sqlite/grpc_connections | SQLite table | crates/yaak-models/migrations/20240203164833_grpc.sql:25 | entità | crates/yaak-models/src/queries/grpc_connections.rs::upsert_grpc_connection, crates/yaak-models/src/queries/grpc_connections.rs::delete_grpc_connection | crates/yaak-models/src/queries/grpc_connections.rs::get_grpc_connection, crates/yaak-models/src/queries/grpc_connections.rs::list_grpc_connections |
| db.sqlite/grpc_events | SQLite table | crates/yaak-models/migrations/20240203164833_grpc.sql:47 | entità | crates/yaak-models/src/queries/grpc_events.rs::upsert_grpc_event | crates/yaak-models/src/queries/grpc_events.rs::list_grpc_events |
| db.sqlite/websocket_requests | SQLite table | crates/yaak-models/migrations/20250128155623_websockets.sql:1 | entità | crates/yaak-models/src/queries/websocket_requests.rs::upsert_websocket_request, crates/yaak-models/src/queries/websocket_requests.rs::delete_websocket_request | crates/yaak-models/src/queries/websocket_requests.rs::get_websocket_request, crates/yaak-models/src/queries/websocket_requests.rs::list_websocket_requests |
| db.sqlite/websocket_connections | SQLite table | crates/yaak-models/migrations/20250128155623_websockets.sql:26 | entità | crates/yaak-models/src/queries/websocket_connections.rs::upsert_websocket_connection, crates/yaak-models/src/queries/websocket_connections.rs::delete_websocket_connection | crates/yaak-models/src/queries/websocket_connections.rs::get_websocket_connection, crates/yaak-models/src/queries/websocket_connections.rs::list_websocket_connections |
| db.sqlite/websocket_events | SQLite table | crates/yaak-models/migrations/20250128155623_websockets.sql:47 | entità | crates/yaak-models/src/queries/websocket_events.rs::upsert_websocket_event | crates/yaak-models/src/queries/websocket_events.rs::list_websocket_events |
| db.sqlite/cookie_jars | SQLite table | crates/yaak-models/migrations/20240127013915_cookies.sql:1 | entità | crates/yaak-models/src/queries/cookie_jars.rs::upsert_cookie_jar, crates/yaak-models/src/queries/cookie_jars.rs::delete_cookie_jar | crates/yaak-models/src/queries/cookie_jars.rs::get_cookie_jar, crates/yaak-models/src/queries/cookie_jars.rs::list_cookie_jars |
| db.sqlite/plugins | SQLite table | crates/yaak-models/migrations/20240829131004_plugins.sql:1 | entità | crates/yaak-models/src/queries/plugins.rs::upsert_plugin, crates/yaak-models/src/queries/plugins.rs::delete_plugin | crates/yaak-models/src/queries/plugins.rs::get_plugin, crates/yaak-models/src/queries/plugins.rs::list_plugins |
| db.sqlite/sync_states | SQLite table | crates/yaak-models/migrations/20250102141937_sync.sql:4, crates/yaak-models/migrations/20250531193722_sync-state-index.sql:9 | entità | crates/yaak-models/src/queries/sync_states.rs::upsert_sync_state, crates/yaak-models/src/queries/sync_states.rs::delete_sync_state | crates/yaak-models/src/queries/sync_states.rs::get_sync_state, crates/yaak-models/src/queries/sync_states.rs::list_sync_states_for_workspace |
| db.sqlite/graphql_introspections | SQLite table | crates/yaak-models/migrations/20250530174021_graphql-introspection.sql:6 | entità | crates/yaak-models/src/queries/graphql_introspections.rs::upsert_graphql_introspection, crates/yaak-models/src/queries/graphql_introspections.rs::delete_expired_graphql_introspections | crates/yaak-models/src/queries/graphql_introspections.rs::get_graphql_introspection |
| db.sqlite/key_values | SQLite table | crates/yaak-models/migrations/20230225181302_init.sql:1, crates/yaak-models/migrations/20250326193143_key-value-id.sql:2 | entità | crates/yaak-models/src/queries/key_values.rs::set_key_value_str, crates/yaak-models/src/queries/key_values.rs::set_key_value_raw, crates/yaak-models/src/queries/key_values.rs::delete_key_value | crates/yaak-models/src/queries/key_values.rs::get_key_value_str, crates/yaak-models/src/queries/key_values.rs::list_key_values |
| db.sqlite/settings | SQLite table | crates/yaak-models/migrations/20240111221224_settings.sql:1 | entità | crates/yaak-models/src/queries/settings.rs::upsert_settings | crates/yaak-models/src/queries/settings.rs::get_settings |
| db.sqlite/plugin_key_values | SQLite table | crates/yaak-models/migrations/20250123192023_plugin-kv.sql:1 | entità | crates/yaak-models/src/queries/plugin_key_values.rs::set_plugin_key_value, crates/yaak-models/src/queries/plugin_key_values.rs::delete_plugin_key_value | crates/yaak-models/src/queries/plugin_key_values.rs::get_plugin_key_value |
| db.sqlite/workspace_metas | SQLite table | crates/yaak-models/migrations/20250108205117_workspace-meta.sql:1 | entità | crates/yaak-models/src/queries/workspace_metas.rs::upsert_workspace_meta | crates/yaak-models/src/queries/workspace_metas.rs::get_workspace_meta, crates/yaak-models/src/queries/workspace_metas.rs::list_workspace_metas |
| db.sqlite/model_changes | SQLite table | crates/yaak-models/migrations/20260216000000_model-changes.sql:1 | entità | crates/yaak-models/src/queries/model_changes.rs::prune_model_changes_older_than_days | crates/yaak-models/src/queries/model_changes.rs::list_model_changes_after, crates/yaak-models/src/queries/model_changes.rs::list_model_changes_since |
| db.sqlite/import_sources | SQLite table | crates/yaak-models/migrations/20260901000000_import-sources.sql:1 | entità | crates/yaak-models/src/queries/import_sources.rs::upsert_import_source, crates/yaak-models/src/queries/import_sources.rs::delete_import_source | crates/yaak-models/src/queries/import_sources.rs::get_import_source, crates/yaak-models/src/queries/import_sources.rs::list_import_sources |
| db.sqlite/import_source_resources | SQLite table | crates/yaak-models/migrations/20260901000000_import-sources.sql:14, crates/yaak-models/migrations/20260902000000_import-source-content-hash.sql:3 | entità | crates/yaak-models/src/queries/import_source_resources.rs::upsert_import_source_resource, crates/yaak-models/src/queries/import_source_resources.rs::delete_import_source_resource | crates/yaak-models/src/queries/import_source_resources.rs::list_import_source_resources |
| blobs.sqlite/body_chunks | SQLite table | crates/yaak-models/blob_migrations/00000000000000_init.sql:1 | entità | crates/yaak-models/src/blob_manager.rs::insert_chunk, crates/yaak-models/src/blob_manager.rs::delete_chunks | crates/yaak-models/src/blob_manager.rs::get_chunks |
| proxy.db/flows | SQLite table | crates-proxy/yaak-proxy-lib/migrations/00000002_flows.sql:3 | entità | crates-proxy/yaak-proxy-lib/src/lib.rs:4142, crates-proxy/yaak-proxy-lib/src/flows.rs::delete_all | crates-proxy/yaak-proxy-lib/src/flows.rs::list, crates-proxy/yaak-proxy-lib/src/flows.rs::get |
| proxy.db/flow_messages | SQLite table | crates-proxy/yaak-proxy-lib/migrations/00000006_flow_messages.sql:12 | entità | crates-proxy/yaak-proxy-lib/src/messages.rs::insert | crates-proxy/yaak-proxy-lib/src/messages.rs::list, crates-proxy/yaak-proxy-lib/src/messages.rs::get |
| proxy.db/grpc_schemas | SQLite table | crates-proxy/yaak-proxy-lib/migrations/00000006_flow_messages.sql:34 | entità | crates-proxy/yaak-proxy-lib/src/grpc.rs::add, crates-proxy/yaak-proxy-lib/src/grpc.rs::remove | crates-proxy/yaak-proxy-lib/src/grpc.rs::list |
| proxy.db/flow_clear_mark | SQLite table | crates-proxy/yaak-proxy-lib/migrations/00000007_flow_cwd_and_clear_mark.sql:6 | entità | crates-proxy/yaak-proxy-lib/src/flows.rs:694 | crates-proxy/yaak-proxy-lib/src/flows.rs::clear_mark |
| proxy.db/saved_queries | SQLite table | crates-proxy/yaak-proxy-lib/migrations/00000012_search.sql:5 | entità | crates-proxy/yaak-proxy-lib/src/saved_queries.rs::create, crates-proxy/yaak-proxy-lib/src/saved_queries.rs::rename, crates-proxy/yaak-proxy-lib/src/saved_queries.rs::delete | crates-proxy/yaak-proxy-lib/src/saved_queries.rs::list |
| proxy.db/filter_history | SQLite table | crates-proxy/yaak-proxy-lib/migrations/00000014_filter_history.sql:2 | entità | crates-proxy/yaak-proxy-lib/src/filter_history.rs::record, crates-proxy/yaak-proxy-lib/src/filter_history.rs::clear | crates-proxy/yaak-proxy-lib/src/filter_history.rs::list |
| proxy.db/last_filter | SQLite table | crates-proxy/yaak-proxy-lib/migrations/00000014_filter_history.sql:9 | entità | crates-proxy/yaak-proxy-lib/src/filter_history.rs::set_last | crates-proxy/yaak-proxy-lib/src/filter_history.rs::last |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| crates/yaak-plugins/src/manager.rs:137 | YAAK_PLUGIN_SERVER_PORT | crates/yaak-plugins/src/manager.rs:137 |
| packages/plugin-runtime/src/index.ts:6 | PORT | packages/plugin-runtime/src/index.ts:6, apps/yaak-client/vite.config.ts:70 |
| packages/plugin-runtime/src/index.ts:11 | HOST | packages/plugin-runtime/src/index.ts:11, apps/yaak-client/vite.config.ts:69, apps/yaak-client/vite.config.ts:204 |
| crates-cli/yaak-cli/src/context.rs:80 | YAAK_PLUGIN_RUNTIME | crates-cli/yaak-cli/src/context.rs:80 |
| apps/yaak-client/vite.config.ts:30 | YAAK_TARGET | apps/yaak-client/vite.config.ts:30 |
| apps/yaak-client/vite.config.ts:213 | YAAK_DEV_PORT | apps/yaak-client/vite.config.ts:213 |
| apps/yaak-client/vite.config.ts:213 | YAAK_CLIENT_DEV_PORT | apps/yaak-client/vite.config.ts:213 |
| apps/yaak-client/vite.config.ts:210 | ALLOWED_HOSTS | apps/yaak-client/vite.config.ts:210 |
| apps/yaak-proxy/vite.config.ts:16 | YAAK_PROXY_DEV_PORT | apps/yaak-proxy/vite.config.ts:16 |
| crates-cli/yaak-cli/src/version_check.rs:101 | YAAK_CLI_NO_UPDATE_CHECK | crates-cli/yaak-cli/src/version_check.rs:101 |
| crates-cli/yaak-cli/src/version_check.rs:107 | CI | crates-cli/yaak-cli/src/version_check.rs:107 |
| npm/cli/bin/cli.js:20, npm/cli/index.js:19 | YAAK_CLI_INSTALL_SOURCE | crates-cli/yaak-cli/src/version_check.rs:142 |
| npm/prepare-publish.js:4 | YAAK_CLI_VERSION | crates-cli/yaak-cli/src/version.rs:2 |
| crates-cli/yaak-cli/src/version_check.rs:149 | ENVIRONMENT | crates-cli/yaak-cli/src/commands/auth.rs:167, crates-cli/yaak-cli/src/commands/plugin.rs:697, crates-cli/yaak-cli/src/version_check.rs:191 |
| crates-tauri/yaak-app-proxy/src/updates.rs:146 | YAAK_PROXY_UPDATE_ENDPOINT | crates-tauri/yaak-app-proxy/src/updates.rs:146 |
| crates-tauri/yaak-proxy-helper/src/lib.rs:32 | YAAK_PROXY_TEAM_ID | crates-tauri/yaak-proxy-helper/src/lib.rs:32 |
| crates-tauri/yaak-app-client/src/updates.rs:187 | YAAK_SIMULATE_INSTALL | crates-tauri/yaak-app-client/src/updates.rs:187 |
| crates-tauri/yaak-app-client/src/updates.rs:141 | FLATPAK_ID | crates-tauri/yaak-app-client/src/updates.rs:141 |
| crates-tauri/yaak-app-client/src/updates.rs:157 | APPIMAGE | crates-tauri/yaak-app-client/src/updates.rs:157, crates-tauri/yaak-app-client/src/notifications.rs:165 |
| crates-proxy/yaak-proxy-lib/src/exit_gate.rs:95 | YAAK_EXIT_GATE_CHILD | crates-proxy/yaak-proxy-lib/src/exit_gate.rs:95 |
| plugins-external/mcp-server/src/index.ts:4 | YAAK_PLUGIN_MCP_SERVER_PORT | plugins-external/mcp-server/src/index.ts:4 |
| crates-server/yaak-web/src/config.rs:81 | YAAK_WEB_TRUST_FORWARDED_FOR | crates-server/yaak-web/src/config.rs:81 |
| crates-server/yaak-playground/src/config.rs:18 | YAAK_PLAYGROUND_RATE_LIMIT_PER_MINUTE | crates-server/yaak-playground/src/config.rs:18 |
| crates-server/yaak-playground/src/config.rs:27 | YAAK_PLAYGROUND_TRUST_FORWARDED_FOR | crates-server/yaak-playground/src/config.rs:27 |
| crates-server/yaak-playground/src/config.rs:33 | YAAK_PLAYGROUND_RESET_AFTER_SECS | crates-server/yaak-playground/src/config.rs:33 |
| crates-server/yaak-playground/src/config.rs:37 | YAAK_PLAYGROUND_MAX_CLIENTS | crates-server/yaak-playground/src/config.rs:37 |
| crates-server/yaak-playground/src/config.rs:42 | YAAK_PLAYGROUND_MAX_POSTS_PER_CLIENT | crates-server/yaak-playground/src/config.rs:42 |
| crates-server/yaak-playground/src/config.rs:47 | YAAK_PLAYGROUND_MAX_REQUEST_BYTES | crates-server/yaak-playground/src/config.rs:47 |
| plugins/importer-openapi/tests/roundtrip.mjs:22 | YAAK_BIN | plugins/importer-openapi/tests/roundtrip.mjs:22 |
| scripts/run-web.mjs:83 | CARGO_TARGET_DIR | scripts/run-web.mjs:83 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | whole_system | port | port_in | surface | before | needs | in_daodan | targets | also_in | note | from_docs | configured_in | env | runner | scope | shell | launcher |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  | Client shell |  | . | npm, start | project | dichiarato | package.json:81 | "start": "npm run client:dev" | Starts the desktop API client in Tauri dev mode; its beforeDevCommand starts the webview's Vite server and the app starts the Node plugin runtime itself. | yes | 1420 | crates-tauri/yaak-app-client/tauri.conf.json:8 | webview | `[{"root": ".", "argv": ["npm", "install"], "declared_in": "package.json:80"}, {"root": ".", "argv": ["npm", "run", "bootstrap"], "declared_in": "package.json:80"}]` | `{"tools": [{"name": "node", "at": ".github/workflows/ci.yml:19"}, {"name": "rust", "at": ".github/workflows/ci.yml:21"}]}` | not measured | yaak-app-client, @yaakapp/yaak-client |  |  |  |  |  |  |  |  |  |
| starts | yaak-app-client | Client shell |  | . | npm, run, client:dev | project | dichiarato | package.json:83 | "client:dev": "node scripts/run-dev.mjs client" | Runs the client Tauri app in dev mode through scripts/run-dev.mjs, which picks the dev port and config. |  | 1420 | crates-tauri/yaak-app-client/tauri.conf.json:8 | webview | `[{"root": ".", "argv": ["npm", "run", "bootstrap"], "declared_in": "package.json:99"}]` | `{"tools": [{"name": "node", "at": ".github/workflows/ci.yml:19"}, {"name": "rust", "at": ".github/workflows/ci.yml:21"}]}` | not measured | @yaakapp/yaak-client |  |  |  |  |  |  |  |  |  |
| starts | @yaakapp/yaak-client | Client interface |  | apps/yaak-client | npm, run, dev | project | dichiarato | apps/yaak-client/package.json:7 | "dev": "vp dev --force" | Starts the Vite dev server of the client page that the Tauri webview loads. |  | 1420 | apps/yaak-client/vite.config.ts:213 | webview |  | `{"env": [{"name": "YAAK_CLIENT_DEV_PORT", "at": "apps/yaak-client/vite.config.ts:213"}, {"name": "YAAK_DEV_PORT", "at": "apps/yaak-client/vite.config.ts:213"}]}` | not measured |  | crates-tauri/yaak-app-client/tauri.conf.json:7, package.json:114 |  |  |  |  |  |  |  |  |
| starts | yaak-app-proxy | Proxy shell |  | . | npm, run, proxy:dev | project | dichiarato | package.json:87 | "proxy:dev": "node scripts/run-dev.mjs proxy" | Runs the proxy Tauri app in dev mode. |  | 2420 | crates-tauri/yaak-app-proxy/tauri.conf.json:8 | webview | `[{"root": ".", "argv": ["npm", "run", "bootstrap"], "declared_in": "package.json:99"}]` | `{"tools": [{"name": "node", "at": ".github/workflows/ci.yml:19"}, {"name": "rust", "at": ".github/workflows/ci.yml:21"}]}` | not measured | @yaakapp/yaak-proxy |  |  |  |  |  |  |  |  |  |
| starts | @yaakapp/yaak-proxy | Proxy interface |  | apps/yaak-proxy | npm, run, dev | project | dichiarato | apps/yaak-proxy/package.json:7 | "dev": "vp dev --force" | Starts the Vite dev server of the proxy page that the proxy's webview loads. |  | 2420 | apps/yaak-proxy/vite.config.ts:16 | webview |  | `{"env": [{"name": "YAAK_PROXY_DEV_PORT", "at": "apps/yaak-proxy/vite.config.ts:16"}]}` | not measured |  | crates-tauri/yaak-app-proxy/tauri.conf.json:7, package.json:119 |  |  |  |  |  |  |  |  |
| starts | @yaakapp/yaak-client | Client interface |  | . | npm, run, web:dev | project | dichiarato | package.json:88 | "web:dev": "run-p web:dev:*" | Starts the client built for the browser and, beside it, the yaak-web send server (scripts/run-web.mjs dev and proxy). |  | 1420 | apps/yaak-client/vite.config.ts:213 | web |  | `{"tools": [{"name": "node", "at": ".github/workflows/ci.yml:19"}, {"name": "rust", "at": ".github/workflows/ci.yml:21"}], "env": [{"name": "YAAK_TARGET", "at": "apps/yaak-client/vite.config.ts:30"}]}` | not measured | yaak-web |  |  |  |  |  |  |  |  |  |
| starts | yaak-web | Client interface |  | . | npm, run, web:serve | project | dichiarato | package.json:92 | "web:serve": "node scripts/run-web.mjs serve" | Builds yaak-web and runs it serving the built web client and the send API on one origin. |  | 9227 | crates-server/yaak-web/src/config.rs:21 | web |  | `{"tools": [{"name": "rust", "at": ".github/workflows/ci.yml:21"}], "env": [{"name": "HOST", "at": "crates-server/yaak-web/src/config.rs:15"}, {"name": "PORT", "at": "crates-server/yaak-web/src/config.rs:21"}]}` | not measured | @yaakapp/yaak-client |  |  |  |  |  |  |  |  |  |
| starts | yaak-web | Client interface |  | . | yaak-web, --serve, /srv | project | dichiarato | Dockerfile.web:49 | CMD ["yaak-web", "--serve", "/srv"] | Starts the web image: the browser client and its send server on port 8080. |  | 8080 | Dockerfile.web:44 | web | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": "Dockerfile.web:26"}, {"root": ".", "argv": ["node_modules/.bin/vp", "-C", "apps/yaak-client", "build"], "declared_in": "Dockerfile.web:27"}, {"root": ".", "argv": ["cargo", "build", "--release", "-p", "yaak-web"], "declared_in": "Dockerfile.web:34"}]` | `{"env": [{"name": "HOST", "at": "Dockerfile.web:43"}, {"name": "PORT", "at": "Dockerfile.web:44"}]}` | not measured |  |  | final stage of Dockerfile.web: the binary is in /usr/local/bin and the built client in /srv; the build stages use WORKDIR /app |  |  |  |  |  |  |  |
| starts | yaak-playground |  |  | . | yaak-playground | project | dichiarato | Dockerfile.playground:15 | CMD ["yaak-playground"] | Starts the demo REST API on port 8080. |  | 8080 | Dockerfile.playground:12 |  | `[{"root": ".", "argv": ["cargo", "build", "--release", "-p", "yaak-playground"], "declared_in": "Dockerfile.playground:7"}]` | `{"env": [{"name": "HOST", "at": "Dockerfile.playground:11"}, {"name": "PORT", "at": "Dockerfile.playground:12"}]}` | not measured |  |  | final stage of Dockerfile.playground; the build stage uses WORKDIR /app |  |  |  |  |  |  |  |
| starts | yaak-cli |  |  | . | yaak, mcp, --http | project | dichiarato | crates/yaak-mcp/src/lib.rs:3 | yaak mcp --http | Serves Yaak's MCP tools over streamable HTTP; without --http it serves them on stdio. |  | 64343 | crates/yaak-mcp/src/http.rs:20 |  |  |  | not measured |  |  |  | yes | crates-cli/yaak-cli/src/cli.rs:96 |  |  |  |  |  |
| starts | @yaakapp/yaak-client | Client interface |  | . | npm, run, dev, --workspace, @yaakapp/yaak-client | project | dichiarato | DEVELOPMENT.md:53 | YAAK_TARGET=web npm run dev --workspace @yaakapp/yaak-client | Runs the client as a plain browser page with its in-page database, without Tauri and without the send server. |  | 1420 | apps/yaak-client/vite.config.ts:213 | web |  | `{"env": [{"name": "YAAK_TARGET", "at": "DEVELOPMENT.md:53"}]}` | not measured |  |  |  | yes |  | `{"YAAK_TARGET": "web"}` |  |  |  |  |
| starts | yaak-playground |  |  | . | cargo, run, -p, yaak-playground | project | dichiarato | crates-server/yaak-playground/README.md:15 | cargo run -p yaak-playground | Runs the demo REST API locally on 127.0.0.1:9228. |  | 9228 | crates-server/yaak-playground/src/config.rs:12 |  |  | `{"tools": [{"name": "rust", "at": ".github/workflows/ci.yml:21"}]}` | not measured |  |  |  | yes |  |  |  |  |  |  |
| prepares | yaak-monorepo |  |  | . | npm, run, init | project | dichiarato | package.json:80 | "init": "npm install && npm run bootstrap" | Installs the npm workspaces and runs the bootstrap. |  |  |  |  |  | `{"tools": [{"name": "node", "at": ".github/workflows/ci.yml:19"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | yaak-monorepo |  |  | . | vp, install | ci | dichiarato | .github/workflows/ci.yml:27 | vp install | Installs the dependencies with Vite+ in CI. |  |  |  |  |  | `{"tools": [{"name": "vp", "at": ".github/workflows/ci.yml:17"}]}` | not measured |  | .github/workflows/ci.yml:58, .github/workflows/release-app.yml:151, .github/workflows/release-app.yml:371 |  |  |  |  |  |  |  |  |
| prepares | yaak-monorepo |  |  | . | npm, run, bootstrap | ci | dichiarato | .github/workflows/ci.yml:28 | npm run bootstrap | Installs wasm-pack, builds every workspace and vendors plugins, protoc and Node into the Tauri app. |  |  |  |  |  | `{"env": [{"name": "YAAK_TARGET_ARCH", "at": ".github/workflows/ci.yml:61"}]}` | not measured |  | package.json:99, package.json:113, package.json:115, .github/workflows/ci.yml:59, .github/workflows/release-app.yml:152 |  |  |  |  |  |  |  |  |
| prepares | yaak-monorepo |  | package.json:99 | . | npm, run, bootstrap:install-wasm-pack | project | dichiarato | package.json:100 | node scripts/install-wasm-pack.cjs | Installs wasm-pack for the wasm crates. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | yaak-monorepo |  | package.json:102 | . | npm, run, vendor | project | dichiarato | package.json:103 | "vendor": "run-p vendor:*" | Copies the built plugins, protoc and a Node binary into the client app's vendored folder. |  |  |  |  |  |  | not measured | yaak-app-client |  |  |  |  |  |  |  |  |  |
| prepares | yaak-monorepo |  | package.json:103 | . | npm, run, vendor:vendor-plugins | project | dichiarato | package.json:104 | node scripts/vendor-plugins.cjs | Copies the built bundled plugins into vendored/plugins. |  |  |  |  |  |  | not measured | yaak-app-client |  |  |  |  |  |  |  |  |  |
| prepares | yaak-monorepo |  | package.json:103 | . | npm, run, vendor:vendor-protoc | project | dichiarato | package.json:105 | node scripts/vendor-protoc.cjs | Downloads protoc into the client app's vendored folder. |  |  |  |  |  | `{"env": [{"name": "YAAK_TARGET_ARCH", "at": "scripts/vendor-protoc.cjs:56"}]}` | not measured | yaak-app-client |  |  |  |  |  |  |  |  |  |
| prepares | yaak-monorepo |  | package.json:103 | . | npm, run, vendor:vendor-node | project | dichiarato | package.json:106 | node scripts/vendor-node.cjs | Downloads the Node binary that runs the plugin runtime into the client app's vendored folder. |  |  |  |  |  | `{"env": [{"name": "YAAK_TARGET_ARCH", "at": "scripts/vendor-node.cjs:56"}]}` | not measured | yaak-app-client |  |  |  |  |  |  |  |  |  |
| prepares | yaak-app-proxy |  | package.json:116 | . | npm, run, proxy:vendor-helper | project | dichiarato | package.json:118 | node scripts/vendor-proxy-helper.cjs | Builds and copies the macOS proxy helper into the proxy app's vendored folder. |  |  |  |  |  | `{"env": [{"name": "TAURI_ENV_TARGET_TRIPLE", "at": "scripts/vendor-proxy-helper.cjs:17"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | yaak-app-proxy |  | package.json:116 | . | npm, run, proxy:sign-vendored | project | dichiarato | package.json:117 | node scripts/sign-proxy-vendored.cjs | Code-signs the vendored helper and protoc on macOS when a signing identity is set. |  |  |  |  |  | `{"env": [{"name": "APPLE_SIGNING_IDENTITY", "at": "scripts/sign-proxy-vendored.cjs:17"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | yaak-monorepo |  |  | . | npm, ci | project | dichiarato | Dockerfile.web:26 | RUN npm ci | Installs the npm workspaces in the web image, skipping the wasm rebuild. |  |  |  |  |  | `{"env": [{"name": "SKIP_WASM_BUILD", "at": "Dockerfile.web:25"}]}` | not measured |  |  | WORKDIR /app in the web build stage |  |  |  |  |  |  |  |
| builds | yaak-monorepo |  |  | . | npm, run, build | project | dichiarato | package.json:94 | "build": "npm run --workspaces --if-present build" | Builds every npm workspace that has a build script (wasm packages, plugins, pages). |  |  |  |  |  |  | not measured |  | package.json:101 |  |  |  |  |  |  |  |  |
| builds | yaak-app-client |  |  | . | npm, run, client:build | project | dichiarato | package.json:82 | node scripts/run-build.mjs client | Builds the client Tauri app. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | yaak-app-client |  |  | . | npm, run, client:bundle | project | dichiarato | package.json:84 | tauri.release.conf.json --no-sign | Builds unsigned installers of the client with the release configuration. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | yaak-app-proxy |  |  | . | npm, run, proxy:build | project | dichiarato | package.json:85 | node scripts/run-build.mjs proxy | Builds the proxy Tauri app. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | yaak-app-proxy |  |  | . | npm, run, proxy:bundle | project | dichiarato | package.json:86 | node scripts/bundle-proxy.mjs | Bundles the proxy app. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | @yaakapp/yaak-client |  |  | . | npm, run, web:build | project | dichiarato | package.json:91 | node scripts/run-web.mjs build | Builds the client for the browser target. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | @yaakapp/yaak-client |  |  | apps/yaak-client | npm, run, build | project | dichiarato | apps/yaak-client/package.json:8 | "build": "vp build" | Builds the client page with Vite+. |  |  |  |  |  | `{"env": [{"name": "YAAK_TARGET", "at": "apps/yaak-client/vite.config.ts:30"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | @yaakapp/yaak-proxy |  |  | apps/yaak-proxy | npm, run, build | project | dichiarato | apps/yaak-proxy/package.json:8 | "build": "vp build" | Builds the proxy page with Vite+. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | @yaakapp/yaak-client |  |  | . | node_modules/.bin/vp, -C, apps/yaak-client, build | project | dichiarato | Dockerfile.web:27 | RUN node_modules/.bin/vp -C apps/yaak-client build | Builds the browser client inside the web image. |  |  |  |  |  | `{"env": [{"name": "YAAK_TARGET", "at": "Dockerfile.web:22"}, {"name": "VITE_YAAK_WEB_URL", "at": "Dockerfile.web:21"}]}` | not measured |  |  | WORKDIR /app in the web build stage |  |  |  |  |  |  |  |
| builds | yaak-web |  |  | . | cargo, build, --release, -p, yaak-web | project | dichiarato | Dockerfile.web:34 | RUN cargo build --release -p yaak-web | Builds the send server binary inside the web image. |  |  |  |  |  | `{"tools": [{"name": "protoc", "at": "Dockerfile.web:32"}]}` | not measured |  |  | WORKDIR /app in the server build stage |  |  |  |  |  |  |  |
| builds | yaak-playground |  |  | . | cargo, build, --release, -p, yaak-playground | project | dichiarato | Dockerfile.playground:7 | RUN cargo build --release -p yaak-playground | Builds the playground API binary. |  |  |  |  |  |  | not measured |  |  | WORKDIR /app in the build stage |  |  |  |  |  |  |  |
| builds | yaak-cli |  |  | . | cargo, build, -p, yaak-cli | ci | dichiarato | .github/workflows/ci.yml:36 | cargo build -p yaak-cli | Builds the CLI used by the OpenAPI round-trip test. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | @yaak/importer-openapi |  |  | plugins/importer-openapi | npm, run, build | project | dichiarato | plugins/importer-openapi/package.json:8 | "build": "yaakcli build" | Builds the OpenAPI importer plugin with the Yaak CLI; the other plugin packages declare the same script. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | yaak-monorepo |  |  | . | vp, test | ci | dichiarato | .github/workflows/ci.yml:31 | vp test | Runs the TypeScript tests of the workspaces. |  |  |  |  | `[{"root": ".", "argv": ["vp", "install"], "declared_in": ".github/workflows/ci.yml:27"}, {"root": ".", "argv": ["npm", "run", "bootstrap"], "declared_in": ".github/workflows/ci.yml:28"}]` |  | not measured | @yaakapp/yaak-client, @yaakapp/yaak-proxy, @yaakapp-internal/lib, @yaakapp-internal/plugin-runtime, @yaakapp-internal/ui, @yaakapp-internal/models, @yaak/mcp-server, @yaak/template-function-request, @yaak/template-function-uuid | .github/workflows/release-app.yml:157 |  |  |  |  | vitest | unit |  |  |
| tests | yaak-monorepo |  |  | . | cargo, test, --all, --features, yaak-app-client/wry | ci | dichiarato | .github/workflows/ci.yml:33 | cargo test --all --features yaak-app-client/wry | Runs the Rust tests of every crate on macOS. |  |  |  |  | `[{"root": ".", "argv": ["npm", "run", "bootstrap"], "declared_in": ".github/workflows/ci.yml:28"}]` | `{"tools": [{"name": "rust", "at": ".github/workflows/ci.yml:21"}]}` | not measured | yaak-cli, yaak-proxy-lib, yaak-web, yaak-app-client, yaak-app-proxy, yaak-proxy-helper, yaak-updater, yaak-database, yaak-commands, yaak-crypto, yaak-filter, yaak-git, yaak-grpc, yaak-http, yaak-lifecycle, yaak-mcp, yaak-models, yaak-plugins, yaak-proxy, yaak-query, yaak-sync, yaak-templates, yaak-tls, yaak |  |  |  |  |  | cargo test | unit |  |  |
| tests | yaak-monorepo |  |  | . | cargo, test, --all, --exclude, yaak-cli, --features, yaak-app-client/wry | ci | dichiarato | .github/workflows/ci.yml:63 | cargo test --all --exclude yaak-cli | Runs the Rust tests on Windows, without the CLI. |  |  |  |  | `[{"root": ".", "argv": ["npm", "run", "bootstrap"], "declared_in": ".github/workflows/ci.yml:59"}]` | `{"tools": [{"name": "protoc", "at": ".github/workflows/ci.yml:54"}], "env": [{"name": "YAAK_TARGET_ARCH", "at": ".github/workflows/ci.yml:61"}]}` | not measured |  | .github/workflows/release-app.yml:159 |  |  |  |  | cargo test | unit |  |  |
| tests | @yaak/importer-openapi |  |  | . | node, plugins/importer-openapi/tests/roundtrip.mjs | ci | dichiarato | .github/workflows/ci.yml:37 | node plugins/importer-openapi/tests/roundtrip.mjs | Imports OpenAPI documents through the built CLI and checks the round trip. |  |  |  |  | `[{"root": ".", "argv": ["cargo", "build", "-p", "yaak-cli"], "declared_in": ".github/workflows/ci.yml:36"}]` |  | not measured |  |  |  |  |  |  | node | integration |  |  |
| tests | yaak-monorepo |  |  | . | npm, test | project | dichiarato | package.json:95 | "test": "npm run --workspaces --if-present test" | Runs the test script of every workspace that has one. |  |  |  |  |  |  | not measured |  |  |  |  |  |  | vitest | unit |  |  |
| tests | @yaak/importer-openapi |  |  | plugins/importer-openapi | npm, test | project | dichiarato | plugins/importer-openapi/package.json:10 | "test": "vp test --run tests" | Runs the OpenAPI importer's tests. |  |  |  |  |  |  | not measured |  |  |  |  |  |  | vitest | unit |  |  |
| prepares | yaak-monorepo |  |  | . | npm, ci | ci | dichiarato | .github/workflows/release-cli-npm.yml:35 | run: npm ci | Installs the npm workspaces from the lockfile in the CLI and plugin-API release workflows. |  |  |  |  |  |  | not measured |  | .github/workflows/release-api-npm.yml:36 |  |  |  |  |  |  |  |  |
| builds | yaak-monorepo |  |  | . | npm, run, build | ci | dichiarato | .github/workflows/release-cli-npm.yml:41 | npm run build | Builds every workspace with the committed wasm packages before the CLI binaries are built. |  |  |  |  | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/release-cli-npm.yml:35"}]` |  | not measured |  |  | step `Build plugin assets` of the CLI release; the next line of the same run block (:42) matches the secret-masking pattern and was not read |  |  | `{"SKIP_WASM_BUILD": "1"}` |  |  |  |  |
| builds | yaak-cli |  |  | . | cargo, build, --locked, --release, -p, yaak-cli, --bin, yaak, --target, ${{ matrix.target }} | ci | dichiarato | .github/workflows/release-cli-npm.yml:129 | cargo build --locked --release -p yaak-cli --bin yaak | Builds the release `yaak` binary of the CLI for one target, stamped with the release version. |  |  |  |  |  | `{"env": [{"name": "YAAK_CLI_VERSION", "at": ".github/workflows/release-cli-npm.yml:126"}]}` | not measured |  |  | runs per target of the matrix after the vendored assets of the `Build plugin assets` job are downloaded |  |  |  |  |  | yes |  |
| builds | @yaakapp/api |  |  | packages/plugin-runtime-types | npm, run, build | ci | dichiarato | .github/workflows/release-api-npm.yml:56 | run: npm run build | Builds the plugin API package (@yaakapp/api) before it is published to npm. |  |  |  |  | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/release-api-npm.yml:36"}, {"root": "packages/plugin-runtime-types", "argv": ["npm", "version", "\"$VERSION\"", "--no-git-tag-version", "--allow-same-version"], "declared_in": ".github/workflows/release-api-npm.yml:52"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | yaak-app-client |  |  | crates-tauri/yaak-app-client | npx, tauri, bundle, ${{ matrix.args }}, --bundles, nsis, --config, {"bundle":{"createUpdaterArtifacts":true,"windows":{"nsis":{"installMode":"perMachine"}}}} | ci | dichiarato | .github/workflows/release-app.yml:271 | npx tauri bundle ${{ matrix.args }} --bundles nsis | Bundles the machine-wide Windows NSIS installer of the client with updater artifacts. |  |  |  |  | `[{"root": ".", "argv": ["vp", "install"], "declared_in": ".github/workflows/release-app.yml:151"}, {"root": ".", "argv": ["npm", "run", "bootstrap"], "declared_in": ".github/workflows/release-app.yml:152"}, {"root": ".", "argv": ["npm", "run", "replace-version"], "declared_in": ".github/workflows/release-app.yml:162"}]` | `{"env": [{"name": "YAAK_TARGET_ARCH", "at": ".github/workflows/release-app.yml:261"}, {"name": "TAURI_SIGNING_PRIVATE_KEY", "at": ".github/workflows/release-app.yml:266"}, {"name": "TAURI_SIGNING_PRIVATE_KEY_PASSWORD", "at": ".github/workflows/release-app.yml:267"}, {"name": "AZURE_CLIENT_ID", "at": ".github/workflows/release-app.yml:263"}, {"name": "AZURE_CLIENT_SECRET", "at": ".github/workflows/release-app.yml:264"}, {"name": "AZURE_TENANT_ID", "at": ".github/workflows/release-app.yml:265"}]}` | not measured |  |  | PowerShell step on the Windows runners; Push-Location crates-tauri/yaak-app-client at release-app.yml:270; the per-user bundles come before it from the tauri-apps/tauri-action step (:190), which has no command words |  |  |  |  |  | yes |  |
| debug | yaak-app-client | Client shell |  | . | npm, run, start | project | dichiarato | .vscode/launch.json:7 | "name": "Dev App" | VS Code launch configuration that starts the desktop client under the Node debugger via `npm run start`. |  | 1420 | crates-tauri/yaak-app-client/tauri.conf.json:8 | webview |  |  | not measured | @yaakapp/yaak-client | .vscode/launch.json:14 |  |  |  |  |  |  |  | `{"tool": "vscode", "type": "node", "request": "launch", "name": "Dev App"}` |
| tests | @yaak/faker |  |  | plugins-external/faker | npm, test | project | dichiarato | plugins-external/faker/package.json:15 | "test": "vp test --run tests" | Runs the tests of the faker plugin. |  |  |  |  |  |  | not measured |  |  |  |  |  |  | vitest | unit |  |  |
| tests | @yaak/action-copy-curl |  |  | plugins/action-copy-curl | npm, test | project | dichiarato | plugins/action-copy-curl/package.json:15 | "test": "vp test --run tests" | Runs the tests of the action-copy-curl plugin. |  |  |  |  |  |  | not measured |  |  |  |  |  |  | vitest | unit |  |  |
| tests | @yaak/action-copy-grpcurl |  |  | plugins/action-copy-grpcurl | npm, test | project | dichiarato | plugins/action-copy-grpcurl/package.json:15 | "test": "vp test --run tests" | Runs the tests of the action-copy-grpcurl plugin. |  |  |  |  |  |  | not measured |  |  |  |  |  |  | vitest | unit |  |  |
| tests | @yaak/auth-basic |  |  | plugins/auth-basic | npm, test | project | dichiarato | plugins/auth-basic/package.json:15 | "test": "vp test --run tests" | Runs the tests of the auth-basic plugin. |  |  |  |  |  |  | not measured |  |  |  |  |  |  | vitest | unit |  |  |
| tests | @yaak/auth-bearer |  |  | plugins/auth-bearer | npm, test | project | dichiarato | plugins/auth-bearer/package.json:15 | "test": "vp test --run tests" | Runs the tests of the auth-bearer plugin. |  |  |  |  |  |  | not measured |  |  |  |  |  |  | vitest | unit |  |  |
| tests | @yaak/auth-digest |  |  | plugins/auth-digest | npm, test | project | dichiarato | plugins/auth-digest/package.json:15 | "test": "vp test --run tests" | Runs the tests of the auth-digest plugin. |  |  |  |  |  |  | not measured |  |  |  |  |  |  | vitest | unit |  |  |
| tests | @yaak/auth-ntlm |  |  | plugins/auth-ntlm | npm, test | project | dichiarato | plugins/auth-ntlm/package.json:15 | "test": "vp test --run tests" | Runs the tests of the auth-ntlm plugin. |  |  |  |  |  |  | not measured |  |  |  |  |  |  | vitest | unit |  |  |
| tests | @yaak/auth-oauth1 |  |  | plugins/auth-oauth1 | npm, test | project | dichiarato | plugins/auth-oauth1/package.json:15 | "test": "vp test --run tests" | Runs the tests of the auth-oauth1 plugin. |  |  |  |  |  |  | not measured |  |  |  |  |  |  | vitest | unit |  |  |
| tests | @yaak/auth-oauth2 |  |  | plugins/auth-oauth2 | npm, test | project | dichiarato | plugins/auth-oauth2/package.json:15 | "test": "vp test --run tests" | Runs the tests of the auth-oauth2 plugin. |  |  |  |  |  |  | not measured |  |  |  |  |  |  | vitest | unit |  |  |
| tests | @yaak/importer-bruno |  |  | plugins/importer-bruno | npm, test | project | dichiarato | plugins/importer-bruno/package.json:10 | "test": "vp test --run tests" | Runs the tests of the importer-bruno plugin. |  |  |  |  |  |  | not measured |  |  |  |  |  |  | vitest | unit |  |  |
| tests | @yaak/importer-curl |  |  | plugins/importer-curl | npm, test | project | dichiarato | plugins/importer-curl/package.json:10 | "test": "vp test --run tests" | Runs the tests of the importer-curl plugin. |  |  |  |  |  |  | not measured |  |  |  |  |  |  | vitest | unit |  |  |
| tests | @yaak/importer-insomnia |  |  | plugins/importer-insomnia | npm, test | project | dichiarato | plugins/importer-insomnia/package.json:10 | "test": "vp test --run tests" | Runs the tests of the importer-insomnia plugin. |  |  |  |  |  |  | not measured |  |  |  |  |  |  | vitest | unit |  |  |
| tests | @yaak/importer-postman-environment |  |  | plugins/importer-postman-environment | npm, test | project | dichiarato | plugins/importer-postman-environment/package.json:11 | "test": "vp test --run tests" | Runs the tests of the importer-postman-environment plugin. |  |  |  |  |  |  | not measured |  |  |  |  |  |  | vitest | unit |  |  |
| tests | @yaak/importer-postman |  |  | plugins/importer-postman | npm, test | project | dichiarato | plugins/importer-postman/package.json:11 | "test": "vp test --run tests" | Runs the tests of the importer-postman plugin. |  |  |  |  |  |  | not measured |  |  |  |  |  |  | vitest | unit |  |  |
| tests | @yaak/importer-yaak |  |  | plugins/importer-yaak | npm, test | project | dichiarato | plugins/importer-yaak/package.json:10 | "test": "vp test --run tests" | Runs the tests of the importer-yaak plugin. |  |  |  |  |  |  | not measured |  |  |  |  |  |  | vitest | unit |  |  |
| tests | @yaak/template-function-json |  |  | plugins/template-function-json | npm, test | project | dichiarato | plugins/template-function-json/package.json:12 | "test": "vp test --run tests" | Runs the tests of the template-function-json plugin. |  |  |  |  |  |  | not measured |  |  |  |  |  |  | vitest | unit |  |  |
| tests | @yaak/template-function-regex |  |  | plugins/template-function-regex | npm, test | project | dichiarato | plugins/template-function-regex/package.json:10 | "test": "vp test --run tests" | Runs the tests of the template-function-regex plugin. |  |  |  |  |  |  | not measured |  |  |  |  |  |  | vitest | unit |  |  |
| tests | @yaak/template-function-timestamp |  |  | plugins/template-function-timestamp | npm, test | project | dichiarato | plugins/template-function-timestamp/package.json:10 | "test": "vp test --run tests" | Runs the tests of the template-function-timestamp plugin. |  |  |  |  |  |  | not measured |  |  |  |  |  |  | vitest | unit |  |  |
| tests | @yaak/template-function-xml |  |  | plugins/template-function-xml | npm, test | project | dichiarato | plugins/template-function-xml/package.json:12 | "test": "vp test --run tests" | Runs the tests of the template-function-xml plugin. |  |  |  |  |  |  | not measured |  |  |  |  |  |  | vitest | unit |  |  |
| builds | @yaak/httpsnippet |  |  | plugins-external/httpsnippet | npm, run, build | project | dichiarato | plugins-external/httpsnippet/package.json:13 | "build": "yaakcli build" | Builds the httpsnippet plugin with yaakcli. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | @yaak/action-send-folder |  |  | plugins/action-send-folder | npm, run, build | project | dichiarato | plugins/action-send-folder/package.json:13 | "build": "yaakcli build" | Builds the action-send-folder plugin with yaakcli. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | @yaak/auth-apikey |  |  | plugins/auth-apikey | npm, run, build | project | dichiarato | plugins/auth-apikey/package.json:13 | "build": "yaakcli build" | Builds the auth-apikey plugin with yaakcli. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | @yaak/auth-aws |  |  | plugins/auth-aws | npm, run, build | project | dichiarato | plugins/auth-aws/package.json:13 | "build": "yaakcli build" | Builds the auth-aws plugin with yaakcli. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | @yaak/auth-jwt |  |  | plugins/auth-jwt | npm, run, build | project | dichiarato | plugins/auth-jwt/package.json:13 | "build": "yaakcli build" | Builds the auth-jwt plugin with yaakcli. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | @yaak/template-function-1password |  |  | plugins/template-function-1password | npm, run, build | project | dichiarato | plugins/template-function-1password/package.json:8 | "build": "yaakcli build" | Builds the template-function-1password plugin with yaakcli. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | @yaak/template-function-cookie |  |  | plugins/template-function-cookie | npm, run, build | project | dichiarato | plugins/template-function-cookie/package.json:8 | "build": "yaakcli build" | Builds the template-function-cookie plugin with yaakcli. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | @yaak/template-function-ctx |  |  | plugins/template-function-ctx | npm, run, build | project | dichiarato | plugins/template-function-ctx/package.json:8 | "build": "yaakcli build" | Builds the template-function-ctx plugin with yaakcli. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | @yaak/template-function-encode |  |  | plugins/template-function-encode | npm, run, build | project | dichiarato | plugins/template-function-encode/package.json:8 | "build": "yaakcli build" | Builds the template-function-encode plugin with yaakcli. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | @yaak/template-function-fs |  |  | plugins/template-function-fs | npm, run, build | project | dichiarato | plugins/template-function-fs/package.json:8 | "build": "yaakcli build" | Builds the template-function-fs plugin with yaakcli. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | @yaak/template-function-hash |  |  | plugins/template-function-hash | npm, run, build | project | dichiarato | plugins/template-function-hash/package.json:8 | "build": "yaakcli build" | Builds the template-function-hash plugin with yaakcli. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | @yaak/template-function-prompt |  |  | plugins/template-function-prompt | npm, run, build | project | dichiarato | plugins/template-function-prompt/package.json:8 | "build": "yaakcli build" | Builds the template-function-prompt plugin with yaakcli. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | @yaak/template-function-random |  |  | plugins/template-function-random | npm, run, build | project | dichiarato | plugins/template-function-random/package.json:8 | "build": "yaakcli build" | Builds the template-function-random plugin with yaakcli. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | @yaak/template-function-response |  |  | plugins/template-function-response | npm, run, build | project | dichiarato | plugins/template-function-response/package.json:8 | "build": "yaakcli build" | Builds the template-function-response plugin with yaakcli. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | @yaak/themes-yaak |  |  | plugins/themes-yaak | npm, run, build | project | dichiarato | plugins/themes-yaak/package.json:8 | "build": "yaakcli build" | Builds the themes-yaak plugin with yaakcli. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | yaak-fonts |  |  | crates-tauri/yaak-fonts | cargo, build | convention | dichiarato | crates-tauri/yaak-fonts/Cargo.toml:2 | name = "yaak-fonts" | Compiles the yaak-fonts crate, which has no tests. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | yaak-license |  |  | crates-tauri/yaak-license | cargo, build | convention | dichiarato | crates-tauri/yaak-license/Cargo.toml:2 | name = "yaak-license" | Compiles the yaak-license crate, which has no tests. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | yaak-mac-window |  |  | crates-tauri/yaak-mac-window | cargo, build | convention | dichiarato | crates-tauri/yaak-mac-window/Cargo.toml:2 | name = "yaak-mac-window" | Compiles the yaak-mac-window crate, which has no tests. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | yaak-system-appearance |  |  | crates-tauri/yaak-system-appearance | cargo, build | convention | dichiarato | crates-tauri/yaak-system-appearance/Cargo.toml:2 | name = "yaak-system-appearance" | Compiles the yaak-system-appearance crate, which has no tests. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | yaak-tauri-utils |  |  | crates-tauri/yaak-tauri-utils | cargo, build | convention | dichiarato | crates-tauri/yaak-tauri-utils/Cargo.toml:2 | name = "yaak-tauri-utils" | Compiles the yaak-tauri-utils crate, which has no tests. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | yaak-window |  |  | crates-tauri/yaak-window | cargo, build | convention | dichiarato | crates-tauri/yaak-window/Cargo.toml:2 | name = "yaak-window" | Compiles the yaak-window crate, which has no tests. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | yaak-rpc-schema |  |  | crates/common/yaak-rpc-schema | cargo, build | convention | dichiarato | crates/common/yaak-rpc-schema/Cargo.toml:2 | name = "yaak-rpc-schema" | Compiles the yaak-rpc-schema crate, which has no tests. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | yaak-rpc |  |  | crates/common/yaak-rpc | cargo, build | convention | dichiarato | crates/common/yaak-rpc/Cargo.toml:2 | name = "yaak-rpc" | Compiles the yaak-rpc crate, which has no tests. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | yaak-api |  |  | crates/yaak-api | cargo, build | convention | dichiarato | crates/yaak-api/Cargo.toml:2 | name = "yaak-api" | Compiles the yaak-api crate, which has no tests. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | yaak-common |  |  | crates/yaak-common | cargo, build | convention | dichiarato | crates/yaak-common/Cargo.toml:2 | name = "yaak-common" | Compiles the yaak-common crate, which has no tests. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | yaak-core |  |  | crates/yaak-core | cargo, build | convention | dichiarato | crates/yaak-core/Cargo.toml:2 | name = "yaak-core" | Compiles the yaak-core crate, which has no tests. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | yaak-sse |  |  | crates/yaak-sse | cargo, build | convention | dichiarato | crates/yaak-sse/Cargo.toml:2 | name = "yaak-sse" | Compiles the yaak-sse crate, which has no tests. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | yaak-ws |  |  | crates/yaak-ws | cargo, build | convention | dichiarato | crates/yaak-ws/Cargo.toml:2 | name = "yaak-ws" | Compiles the yaak-ws crate, which has no tests. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | @yaakapp-internal/query |  |  | crates/yaak-query | npm, run, build | project | dichiarato | crates/yaak-query/package.json:8 | "build": "run-s build:*" | Compiles the yaak-query crate to wasm with wasm-pack into its pkg folder. |  |  |  |  |  |  | not measured | yaak-query |  |  |  |  |  |  |  |  |  |
| builds | @yaakapp-internal/templates |  |  | crates/yaak-templates | npm, run, build | project | dichiarato | crates/yaak-templates/package.json:8 | "build": "run-s build:*" | Compiles the yaak-templates crate to wasm with wasm-pack into its pkg folder. |  |  |  |  |  |  | not measured | yaak-templates |  |  |  |  |  |  |  |  |  |
| builds | @yaakapp-internal/wasm |  |  | crates/yaak-wasm | npm, run, build | project | dichiarato | crates/yaak-wasm/package.json:8 | "build": "run-s build:*" | Compiles the yaak-wasm crate to wasm with wasm-pack into its pkg folder. |  |  |  |  |  |  | not measured | yaak-wasm |  |  |  |  |  |  |  |  |  |
| tests | @yaakapp-internal/sse |  |  | crates/yaak-sse | npm, test | project | dichiarato | crates/yaak-sse/package.json:10 | "test": "vitest run" | Runs the tests of the SSE summary helpers. |  |  |  |  |  |  | not measured |  |  |  |  |  |  | vitest | unit |  |  |
| starts | yaak-cli |  |  | crates-cli/yaak-cli | cargo, run, --bin, yaak | convention | dichiarato | crates-cli/yaak-cli/Cargo.toml:8 | name = "yaak" | Runs the yaak CLI from source. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GITHUB_TOKEN | Token given to the setup-protoc action, to the Tauri release action, to `gh release upload` and to the registry login of the web image. | yes |  | prepares, release | .github/workflows/ci.yml:56, .github/workflows/release-app.yml:136, .github/workflows/release-app.yml:195, .github/workflows/release-app.yml:237, .github/workflows/release-app.yml:262, .github/workflows/release-app.yml:369, .github/workflows/release-app.yml:463, .github/workflows/release-web-image.yml:52, .github/workflows/release-web-image.yml:98 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:56", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release-app.yml:195", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release-web-image.yml:52", "how": "secret"}]` |  |
| YAAK_TARGET_ARCH | Architecture of the Node and protoc binaries the bootstrap vendors; the host's process.arch when unset. | no | yaak-monorepo | prepares, tests, release | scripts/vendor-node.cjs:56, scripts/vendor-protoc.cjs:56 | no | scripts/vendor-node.cjs:56 | `[{"where": "ci", "at": ".github/workflows/ci.yml:61", "how": "literal"}, {"where": "ci", "at": ".github/workflows/release-app.yml:154", "how": "reference"}, {"where": "ci", "at": ".github/workflows/release-app.yml:192", "how": "reference"}, {"where": "ci", "at": ".github/workflows/release-app.yml:261", "how": "reference"}, {"where": "ci", "at": ".github/workflows/release-app.yml:409", "how": "reference"}]` |  |
| YAAK_TARGET | Builds the client for the browser (web) instead of the desktop webview. | no | @yaakapp/yaak-client | builds, starts | apps/yaak-client/vite.config.ts:30 | no | apps/yaak-client/vite.config.ts:30 | `[{"where": "dockerfile", "at": "Dockerfile.web:22", "how": "literal"}, {"where": "script", "at": "scripts/run-web.mjs:48", "how": "literal"}, {"where": "docs", "at": "DEVELOPMENT.md:53", "how": "literal"}]` |  |
| VITE_YAAK_WEB_URL | Address of the send server when it is not the page's own origin. | no | @yaakapp-internal/platform | builds | packages/platform/src/web/server.ts:27 | no |  | `[{"where": "dockerfile", "at": "Dockerfile.web:20", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile.web:21", "how": "reference"}]` | send server on another origin |
| SKIP_WASM_BUILD | Skips the wasm-pack rebuild and uses the committed wasm packages. | no | @yaakapp-internal/templates, @yaakapp-internal/query, @yaakapp-internal/wasm | prepares, builds | crates/yaak-templates/build-wasm.cjs:6, crates/yaak-query/build-wasm.cjs:6, crates/yaak-wasm/build-wasm.cjs:13 | no |  | `[{"where": "dockerfile", "at": "Dockerfile.web:25", "how": "literal"}, {"where": "ci", "at": ".github/workflows/release-cli-npm.yml:39", "how": "literal"}]` |  |
| HOST | Interface the servers listen on; in the plugin runtime, the host of the plugin websocket. | no | yaak-web, yaak-playground, @yaakapp-internal/plugin-runtime, @yaakapp/yaak-client | starts | crates-server/yaak-web/src/config.rs:15, crates-server/yaak-playground/src/config.rs:9, packages/plugin-runtime/src/index.ts:11, apps/yaak-client/vite.config.ts:69 | no | crates-server/yaak-web/src/config.rs:15 | `[{"where": "dockerfile", "at": "Dockerfile.web:43", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile.playground:11", "how": "literal"}]` |  |
| PORT | Port the servers listen on; in the plugin runtime, the port of the plugin websocket. | no | yaak-web, yaak-playground, @yaakapp-internal/plugin-runtime, @yaakapp/yaak-client | starts | crates-server/yaak-web/src/config.rs:21, crates-server/yaak-playground/src/config.rs:12, packages/plugin-runtime/src/index.ts:6, apps/yaak-client/vite.config.ts:70 | no | crates-server/yaak-web/src/config.rs:21 | `[{"where": "dockerfile", "at": "Dockerfile.web:44", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile.playground:12", "how": "literal"}]` |  |
| YAAK_WEB_APP_PORT | Port of the app's dev server that a browser opening the send server is redirected to. | no | yaak-web | starts | crates-server/yaak-web/src/config.rs:30 | no |  | `[{"where": "script", "at": "scripts/run-web.mjs:100", "how": "reference"}]` |  |
| YAAK_WEB_SERVE | Folder of a built web client to serve on the same origin as the API. | no | yaak-web | starts | crates-server/yaak-web/src/config.rs:36 | no |  |  | serving the built web client |
| YAAK_WEB_ALLOW_PRIVATE_NETWORKS | Allows sends to loopback, private and link-local addresses. | no | yaak-web | starts | crates-server/yaak-web/src/config.rs:43 | no | crates-server/yaak-web/src/config.rs:43 |  |  |
| YAAK_WEB_ALLOWED_ORIGINS | Browser origins allowed to call the send server (CORS). | no | yaak-web | starts | crates-server/yaak-web/src/config.rs:50 | no | crates-server/yaak-web/src/config.rs:51 |  |  |
| YAAK_WEB_MAX_REQUEST_BYTES | Largest rendered request the server accepts from a tab. | no | yaak-web | starts | crates-server/yaak-web/src/config.rs:57 | no | crates-server/yaak-web/src/config.rs:57 |  |  |
| YAAK_WEB_MAX_RESPONSE_BYTES | Largest upstream response body relayed before the send is cut off. | no | yaak-web | starts | crates-server/yaak-web/src/config.rs:61 | no | crates-server/yaak-web/src/config.rs:61 |  |  |
| YAAK_WEB_MAX_TIMEOUT_SECS | Ceiling on a send's timeout in seconds. | no | yaak-web | starts | crates-server/yaak-web/src/config.rs:66 | no | crates-server/yaak-web/src/config.rs:66 |  |  |
| YAAK_WEB_RATE_LIMIT_PER_MINUTE | Sends allowed per client IP per minute. | no | yaak-web | starts | crates-server/yaak-web/src/config.rs:71 | no | crates-server/yaak-web/src/config.rs:71 |  |  |
| YAAK_WEB_MAX_CONCURRENT | Sends in flight at once across all clients. | no | yaak-web | starts | crates-server/yaak-web/src/config.rs:75 | no | crates-server/yaak-web/src/config.rs:75 |  |  |
| YAAK_CLIENT_DEV_PORT | Port of the client page's dev server. | no | @yaakapp/yaak-client | starts | apps/yaak-client/vite.config.ts:213, scripts/run-web.mjs:100 | no | apps/yaak-client/vite.config.ts:213 |  |  |
| YAAK_DEV_PORT | Fallback name for the client page's dev server port. | no | @yaakapp/yaak-client | starts | apps/yaak-client/vite.config.ts:213, scripts/run-web.mjs:100 | no | apps/yaak-client/vite.config.ts:213 |  |  |
| YAAK_PROXY_DEV_PORT | Port of the proxy page's dev server. | no | @yaakapp/yaak-proxy | starts | apps/yaak-proxy/vite.config.ts:16 | no | apps/yaak-proxy/vite.config.ts:16 |  |  |
| ALLOWED_HOSTS | Extra host names the client dev server accepts. | no | @yaakapp/yaak-client | starts | apps/yaak-client/vite.config.ts:210 | no |  |  |  |
| YAAK_PLUGIN_SERVER_PORT | Fixed port of the plugin websocket server, read at compile time; a random port otherwise. | no | yaak-plugins | builds | crates/yaak-plugins/src/manager.rs:137 | no | crates/yaak-plugins/src/manager.rs:139 |  |  |
| YAAK_PLUGIN_RUNTIME | Path of the plugin runtime the CLI starts. | no | yaak-cli | starts | crates-cli/yaak-cli/src/context.rs:80 | no | crates-cli/yaak-cli/src/context.rs:80 |  |  |
| YAAK_CLI_NO_UPDATE_CHECK | Turns off the CLI's update check. | no | yaak-cli | starts | crates-cli/yaak-cli/src/version_check.rs:101 | no |  |  |  |
| ENVIRONMENT | Points the CLI at local development services instead of the production ones. | no | yaak-cli | starts | crates-cli/yaak-cli/src/version_check.rs:149, crates-cli/yaak-cli/src/version_check.rs:191, crates-cli/yaak-cli/src/commands/auth.rs:167, crates-cli/yaak-cli/src/commands/plugin.rs:697 | no | crates-cli/yaak-cli/src/version_check.rs:151 |  |  |
| YAAK_VERSION | Release version written into the manifests by the replace-version script. | no | yaak-monorepo | builds, release | scripts/replace-version.cjs:4 | yes |  | `[{"where": "ci", "at": ".github/workflows/release-app.yml:164", "how": "reference"}, {"where": "ci", "at": ".github/workflows/release-app.yml:376", "how": "reference"}]` |  |
| TAURI_ENV_TARGET_TRIPLE | Target triple of the proxy helper to vendor, set by the Tauri CLI. | no | yaak-app-proxy | prepares | scripts/vendor-proxy-helper.cjs:17 | no | scripts/vendor-proxy-helper.cjs:17 |  |  |
| APPLE_SIGNING_IDENTITY | Name of the macOS signing identity used for the vendored binaries and the release bundles. | yes | yaak-app-proxy | prepares, release | scripts/sign-proxy-vendored.cjs:17, .github/workflows/release-app.yml:171, .github/workflows/release-app.yml:204, .github/workflows/release-app.yml:410 | no |  | `[{"where": "ci", "at": ".github/workflows/release-app.yml:171", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release-app.yml:204", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release-app.yml:410", "how": "secret"}]` | code signing of the vendored helper |
| APPLE_CERTIFICATE | macOS signing certificate imported into a keychain for the release builds. | yes |  | release | .github/workflows/release-app.yml:169, .github/workflows/release-app.yml:200, .github/workflows/release-app.yml:380 | no |  | `[{"where": "ci", "at": ".github/workflows/release-app.yml:169", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release-app.yml:200", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release-app.yml:380", "how": "secret"}]` | macOS code signing |
| APPLE_CERTIFICATE_PASSWORD | Password of the macOS signing certificate. | yes |  | release | .github/workflows/release-app.yml:170, .github/workflows/release-app.yml:201, .github/workflows/release-app.yml:381 | no |  | `[{"where": "ci", "at": ".github/workflows/release-app.yml:170", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release-app.yml:201", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release-app.yml:381", "how": "secret"}]` | macOS code signing |
| KEYCHAIN_PASSWORD | Password of the temporary keychain the release jobs create for signing. | yes |  | release | .github/workflows/release-app.yml:172, .github/workflows/release-app.yml:382 | no |  | `[{"where": "ci", "at": ".github/workflows/release-app.yml:172", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release-app.yml:382", "how": "secret"}]` | macOS code signing |
| ENABLE_CODE_SIGNING | Variable of the Tauri release action step, filled from the Apple certificate secret. | yes |  | release | .github/workflows/release-app.yml:194 | no |  | `[{"where": "ci", "at": ".github/workflows/release-app.yml:194", "how": "secret"}]` | code signing of the Tauri bundles |
| TAURI_SIGNING_PRIVATE_KEY | Key that signs the updater artifacts of the client and proxy bundles. | yes |  | release | .github/workflows/release-app.yml:196, .github/workflows/release-app.yml:266, .github/workflows/release-app.yml:416 | no |  | `[{"where": "ci", "at": ".github/workflows/release-app.yml:196", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release-app.yml:266", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release-app.yml:416", "how": "secret"}]` | signed updater artifacts |
| TAURI_SIGNING_PRIVATE_KEY_PASSWORD | Password of the updater signing key. | yes |  | release | .github/workflows/release-app.yml:197, .github/workflows/release-app.yml:267, .github/workflows/release-app.yml:417 | no |  | `[{"where": "ci", "at": ".github/workflows/release-app.yml:197", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release-app.yml:267", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release-app.yml:417", "how": "secret"}]` | signed updater artifacts |
| APPLE_ID | Apple account used to notarize the macOS bundles. | yes |  | release | .github/workflows/release-app.yml:202, .github/workflows/release-app.yml:411 | no |  | `[{"where": "ci", "at": ".github/workflows/release-app.yml:202", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release-app.yml:411", "how": "secret"}]` | macOS notarization |
| APPLE_PASSWORD | Password of the Apple account used for notarization. | yes |  | release | .github/workflows/release-app.yml:203, .github/workflows/release-app.yml:412 | no |  | `[{"where": "ci", "at": ".github/workflows/release-app.yml:203", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release-app.yml:412", "how": "secret"}]` | macOS notarization |
| APPLE_TEAM_ID | Apple team the macOS bundles are notarized under. | yes |  | release | .github/workflows/release-app.yml:205, .github/workflows/release-app.yml:413 | no |  | `[{"where": "ci", "at": ".github/workflows/release-app.yml:205", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release-app.yml:413", "how": "secret"}]` | macOS notarization |
| AZURE_CLIENT_ID | Azure application used by the trusted-signing step of the Windows bundles. | yes |  | release | .github/workflows/release-app.yml:208, .github/workflows/release-app.yml:263 | no |  | `[{"where": "ci", "at": ".github/workflows/release-app.yml:208", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release-app.yml:263", "how": "secret"}]` | Windows code signing |
| AZURE_CLIENT_SECRET | Secret of the Azure application used for Windows signing. | yes |  | release | .github/workflows/release-app.yml:209, .github/workflows/release-app.yml:264 | no |  | `[{"where": "ci", "at": ".github/workflows/release-app.yml:209", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release-app.yml:264", "how": "secret"}]` | Windows code signing |
| AZURE_TENANT_ID | Azure tenant of the Windows signing application. | yes |  | release | .github/workflows/release-app.yml:210, .github/workflows/release-app.yml:265 | no |  | `[{"where": "ci", "at": ".github/workflows/release-app.yml:210", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release-app.yml:265", "how": "secret"}]` | Windows code signing |
| YAAK_PROXY_TEAM_ID | Apple team identifier read by the proxy helper; CI fills it from the Apple team secret for the proxy bundle and its check. | yes | yaak-proxy-helper | builds, release | crates-tauri/yaak-proxy-helper/src/lib.rs:32, .github/workflows/release-app.yml:428 | no | crates-tauri/yaak-proxy-helper/src/lib.rs:34 | `[{"where": "ci", "at": ".github/workflows/release-app.yml:415", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release-app.yml:428", "how": "secret"}]` |  |
| FLATHUB_TOKEN | Token that checks out and pushes the Flathub manifest repository. | yes |  | release | .github/workflows/flathub.yml:27 | yes |  | `[{"where": "ci", "at": ".github/workflows/flathub.yml:27", "how": "secret"}]` |  |
| YAAK_CLI_VERSION | Version compiled into the CLI binary and written into the npm packages; the crate version when unset. | no | yaak-cli, @yaakapp/cli | builds, release | crates-cli/yaak-cli/src/version.rs:2, npm/prepare-publish.js:4 | no | crates-cli/yaak-cli/src/version.rs:2 | `[{"where": "ci", "at": ".github/workflows/release-cli-npm.yml:126", "how": "reference"}]` |  |
| WORKFLOW_VERSION | Version given to a manual run of the npm release workflows; the tag name otherwise. | no |  | release | .github/workflows/release-cli-npm.yml:120, .github/workflows/release-cli-npm.yml:177, .github/workflows/release-api-npm.yml:45 | no |  | `[{"where": "ci", "at": ".github/workflows/release-cli-npm.yml:116", "how": "reference"}, {"where": "ci", "at": ".github/workflows/release-cli-npm.yml:173", "how": "reference"}, {"where": "ci", "at": ".github/workflows/release-api-npm.yml:41", "how": "reference"}]` |  |
| NPM_TAG | npm dist-tag of the CLI packages: latest, or the prerelease label of the version. | no |  | release | .github/workflows/release-cli-npm.yml:194, .github/workflows/release-cli-npm.yml:218 | yes |  | `[{"where": "ci", "at": ".github/workflows/release-cli-npm.yml:190", "how": "reference"}]` |  |
| RELEASE_PROXY | Repository variable that lets the proxy build job run on a v* tag. | no |  | release | .github/workflows/release-app.yml:319 | no |  | `[{"where": "ci", "at": ".github/workflows/release-app.yml:319", "how": "variable"}]` | Yaak Proxy builds on a tag push |
| PROXY_VERSION | Version of the proxy build, passed to replace-version as YAAK_VERSION. | no |  | release | .github/workflows/release-app.yml:376 | yes |  | `[{"where": "ci", "at": ".github/workflows/release-app.yml:343", "how": "reference"}]` |  |
| DRY_RUN | Whether the proxy job is a dry run that keeps only workflow artifacts. | no |  | release | .github/workflows/release-app.yml:455 | no |  | `[{"where": "ci", "at": ".github/workflows/release-app.yml:341", "how": "reference"}]` |  |
| RELEASE_TARGET | Rust target whose bundle folder the artifact-preserving script collects. | no |  | release | .github/scripts/preserve-release-artifacts.mjs:14 | no | .github/scripts/preserve-release-artifacts.mjs:14 | `[{"where": "ci", "at": ".github/workflows/release-app.yml:228", "how": "reference"}, {"where": "ci", "at": ".github/workflows/release-app.yml:293", "how": "reference"}]` |  |
| RELEASE_PLATFORM | Runner platform recorded with the preserved release artifacts. | no |  | release | .github/scripts/preserve-release-artifacts.mjs:67 | no |  | `[{"where": "ci", "at": ".github/workflows/release-app.yml:229", "how": "reference"}, {"where": "ci", "at": ".github/workflows/release-app.yml:294", "how": "reference"}]` |  |
| RELEASE_RUNTIME | Webview runtime (wry or cef) recorded with the preserved release artifacts. | no |  | release | .github/scripts/preserve-release-artifacts.mjs:68 | no |  | `[{"where": "ci", "at": ".github/workflows/release-app.yml:230", "how": "reference"}, {"where": "ci", "at": ".github/workflows/release-app.yml:295", "how": "reference"}]` |  |
| RELEASE_ARCH | Architecture recorded with the preserved release artifacts. | no |  | release | .github/scripts/preserve-release-artifacts.mjs:33, .github/scripts/preserve-release-artifacts.mjs:69 | no |  | `[{"where": "ci", "at": ".github/workflows/release-app.yml:231", "how": "reference"}, {"where": "ci", "at": ".github/workflows/release-app.yml:296", "how": "reference"}]` |  |
| RELEASE_ARGS | Tauri build arguments recorded with the preserved release artifacts. | no |  | release | .github/scripts/preserve-release-artifacts.mjs:71 | no |  | `[{"where": "ci", "at": ".github/workflows/release-app.yml:232", "how": "reference"}, {"where": "ci", "at": ".github/workflows/release-app.yml:297", "how": "reference"}]` |  |
| CC_wasm32_unknown_unknown | C compiler for the wasm32 target of the wasm build; else a Homebrew LLVM clang is looked for. | no | @yaakapp-internal/wasm | prepares, release | crates/yaak-wasm/build-wasm.cjs:21 | no | crates/yaak-wasm/build-wasm.cjs:22 | `[{"where": "ci", "at": ".github/workflows/release-app.yml:130", "how": "literal"}]` |  |
| AR_wasm32_unknown_unknown | Archiver for the wasm32 target of the wasm build. | no | @yaakapp-internal/wasm | prepares, release | crates/yaak-wasm/build-wasm.cjs:62 | no |  | `[{"where": "ci", "at": ".github/workflows/release-app.yml:131", "how": "literal"}]` |  |
| IMAGE | Name of the container image of the web client that the workflow publishes. | no |  | release | .github/workflows/release-web-image.yml:106 | yes |  | `[{"where": "ci", "at": ".github/workflows/release-web-image.yml:22", "how": "literal"}]` |  |
| CI | Marks a CI run: the CLI skips its update check, and the proxy bundle step sets it. | no | yaak-cli | starts, release | crates-cli/yaak-cli/src/version_check.rs:107, .github/workflows/release-app.yml:408 | no |  | `[{"where": "ci", "at": ".github/workflows/release-app.yml:408", "how": "literal"}]` |  |
| YAAK_CLI_INSTALL_SOURCE | How the CLI was installed, read by its update check; the npm wrapper sets npm, the default is source. | no | yaak-cli, @yaakapp/cli | starts | crates-cli/yaak-cli/src/version_check.rs:142, npm/cli/bin/cli.js:20 | no | crates-cli/yaak-cli/src/version_check.rs:145 | `[{"where": "script", "at": "npm/cli/bin/cli.js:20", "how": "literal"}]` |  |
| YAAK_SIMULATE_INSTALL | Dev-only override that previews the Flatpak or manual update flow on any OS. | no | yaak-app-client | starts | crates-tauri/yaak-app-client/src/updates.rs:187 | no |  |  |  |
| YAAK_PROXY_UPDATE_ENDPOINT | Update endpoint that debug builds of the proxy check instead of the production one. | no | yaak-app-proxy | starts | crates-tauri/yaak-app-proxy/src/updates.rs:146 | no |  |  |  |
| YAAK_EXIT_GATE_CHILD | Marks the child process in which the exit-gate test re-runs itself. | no | yaak-proxy-lib | tests | crates-proxy/yaak-proxy-lib/src/exit_gate.rs:95 | no |  |  |  |
| UPDATE_GOLDEN | Makes the HAR export test rewrite its golden file instead of only comparing. | no | yaak-proxy-lib | tests | crates-proxy/yaak-proxy-lib/src/har.rs:493 | no |  |  |  |
| YAAK_WEB_TRUST_FORWARDED_FOR | Takes the client IP from X-Forwarded-For instead of the socket for rate limiting. | no | yaak-web | starts | crates-server/yaak-web/src/config.rs:81 | no | crates-server/yaak-web/src/config.rs:81 |  |  |
| YAAK_PLAYGROUND_RATE_LIMIT_PER_MINUTE | Requests allowed per client IP per minute on the playground API. | no | yaak-playground | starts | crates-server/yaak-playground/src/config.rs:18 | no | crates-server/yaak-playground/src/config.rs:19 |  |  |
| YAAK_PLAYGROUND_TRUST_FORWARDED_FOR | Takes the playground client IP from X-Forwarded-For instead of the socket. | no | yaak-playground | starts | crates-server/yaak-playground/src/config.rs:27 | no | crates-server/yaak-playground/src/config.rs:28 |  |  |
| YAAK_PLAYGROUND_RESET_AFTER_SECS | Seconds after a client's first write before its playground posts reset to sample data. | no | yaak-playground | starts | crates-server/yaak-playground/src/config.rs:33 | no | crates-server/yaak-playground/src/config.rs:33 |  |  |
| YAAK_PLAYGROUND_MAX_CLIENTS | Maximum number of clients whose playground writes are kept at once. | no | yaak-playground | starts | crates-server/yaak-playground/src/config.rs:37 | no | crates-server/yaak-playground/src/config.rs:37 |  |  |
| YAAK_PLAYGROUND_MAX_POSTS_PER_CLIENT | Maximum number of posts one playground client may keep. | no | yaak-playground | starts | crates-server/yaak-playground/src/config.rs:42 | no | crates-server/yaak-playground/src/config.rs:43 |  |  |
| YAAK_PLAYGROUND_MAX_REQUEST_BYTES | Maximum request body size accepted by the playground API. | no | yaak-playground | starts | crates-server/yaak-playground/src/config.rs:47 | no | crates-server/yaak-playground/src/config.rs:47 |  |  |
| YAAK_BIN | Path to the yaak CLI binary used by the OpenAPI round-trip test; defaults to target/debug/yaak. | no | @yaak/importer-openapi | tests | plugins/importer-openapi/tests/roundtrip.mjs:22 | no | plugins/importer-openapi/tests/roundtrip.mjs:22 |  |  |
| YAAK_PLUGIN_MCP_SERVER_PORT | Port listened on by the deprecated MCP server plugin; defaults to 64343. | no | @yaak/mcp-server | starts | plugins-external/mcp-server/src/index.ts:4 | no | plugins-external/mcp-server/src/index.ts:4 |  |  |
| CARGO_TARGET_DIR | Cargo target directory where run-web.mjs locates the built yaak-web binary; defaults to target/. | no | yaak-web | builds, starts | scripts/run-web.mjs:83 | no | scripts/run-web.mjs:83 |  |  |
| SPONSORS_PAT | Personal access token used by the scheduled sponsors workflow to fetch GitHub Sponsors and update README.md. | yes |  | release | .github/workflows/sponsors.yml:19, .github/workflows/sponsors.yml:30 | yes |  | `[{"where": "ci", "at": ".github/workflows/sponsors.yml:19", "how": "secret"}, {"where": "ci", "at": ".github/workflows/sponsors.yml:30", "how": "secret"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | external | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| yaak-license | Settings | api key | activate.mutateAsync({ licenseKey }) | A purchased licence key is activated against the licence server. | apps/yaak-client/hooks/useSettingsView.ts:68 | crates-tauri/yaak-license/src/license.rs:140 | Yaak license server | `{"from": "external", "env": [], "at": "crates-tauri/yaak-license/src/license.rs:255"}` | Licence activation |
|  | CLI | external provider | webbrowser::open( | `yaak auth login` signs in through the browser with a Yaak account and a local callback, storing the token in the OS keyring. | crates-cli/yaak-cli/src/commands/auth.rs:101 | crates-cli/yaak-cli/src/commands/auth.rs:142 | Yaak API | `{"from": "external", "env": [], "at": "crates-cli/yaak-cli/src/commands/auth.rs:34"}` | CLI sign-in, Plugin publishing |
| yaak-proxy-lib |  | token | fn route | The control API takes a bearer token that the proxy writes to control.json when it starts the API. | crates-proxy/yaak-proxy-lib/src/control.rs:515 | crates-proxy/yaak-proxy-lib/src/control.rs:501 |  | `{"from": "seed", "env": [], "at": "crates-proxy/yaak-proxy-lib/src/control.rs:300"}` | driving the proxy from scripts and agents |
| yaak-mcp |  | token | async fn route | `yaak mcp --http` generates a random 32-byte hex bearer token at startup, prints it to stderr, and checks it on every /mcp request. | crates/yaak-mcp/src/http.rs:94 | crates/yaak-mcp/src/http.rs:106 |  | `{"from": "seed", "env": [], "at": "crates-cli/yaak-cli/src/commands/mcp.rs:79"}` | Request sending from an AI agent over MCP |
| yaak-playground |  | token | /auth/token | The disposable playground API authenticates seeded users from seed.json against a hardcoded demo password at POST /auth/token (bearer) and POST /auth/session (cookie). | crates-server/yaak-playground/src/lib.rs:90 | crates-server/yaak-playground/src/auth.rs:100 |  | `{"from": "seed", "env": [], "at": "crates-server/yaak-playground/src/seed.json:1", "user": "ada"}` | calling /auth/me and /auth/session on the playground API |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Workspace encryption flow (key setup, secure template values) | almost every line of crates/yaak-crypto matches the secret-masking pattern, so the files were not read beyond the OS keyring call (master_key.rs:170) and no arrow was cited |
| per-command mapping of the browser tier (packages/platform/src/web/commands.ts and the wasm `rpc`) | only the send path was traced; the other web commands mirror the desktop schema and were not read one by one |
| release workflows (release-app.yml, release-cli-npm.yml, release-api-npm.yml, release-web-image.yml, flathub.yml) | release flows were not drawn in system.json; their build commands and variables are recorded in commands.json |
| Control API, Playground API, Shared UI kit and the proxy entities Flow message, gRPC schema, Saved query and Filter history belong to no flow | their routes and tables were read, but no flow was traced through them within the effort spent |
| data export and workspace duplication flows | not traced |

### Of the graph

| what | why | class |
| --- | --- | --- |
| a subset of the 114 client RPC commands is also answered in the browser tier by packages/platform/src/web/commands.ts (runCommand at :358 dispatches to HANDLERS and declines the rest, git and sync among them); they are not repeated as separate routes |  | same_route_two_hosts |
| 7 proxy RPC commands of crates-proxy/yaak-proxy-lib/src/lib.rs:4199 have no caller in apps/yaak-proxy: list_grpc_schemas, remove_grpc_schema, add_grpc_schema, reflect_grpc_host and set_recording are called only by the crate's tests (tests/streams.rs:581, tests/at_rest.rs:518, tests/control.rs:786); set_decrypt_list and set_recording have control API equivalents that call the context directly (control.rs:546, control.rs:536); set_capture_body_limit has no caller at all | searched by command name over the whole checkout |  |
| 19 crate folders hold both a Cargo.toml and a package.json (wasm or TypeScript bindings); each is two modules with the same root |  | shared_root |
| the yaak-crypto key handling (crates/yaak-crypto/src/master_key.rs:170 uses the OS keyring) | its lines match the secret-masking pattern and were not read beyond the keyring call |  |
| proxy tables http_exchanges (legacy) and flow_sweep_pending | declared in migrations but their readers and writers were not traced |  |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| yaak-monorepo | npm run lint (package.json:107, .github/workflows/ci.yml:29), lint:vp, format (package.json:111), replace-version (package.json:110), migration (package.json:93), icons (package.json:96) | lint, format, release and code-generation scripts are none of the five kinds | other_kind |
| @yaakapp/yaak-client | lint: tsc --noEmit (apps/yaak-client/package.json:9) | type check is a lint | other_kind |
| @yaakapp/yaak-proxy | lint: tsc --noEmit (apps/yaak-proxy/package.json:9) | type check is a lint | other_kind |
| yaak-app-proxy | no debug command is declared for the proxy app or standalone servers | .vscode/launch.json only configures the desktop client (`npm run start`) and bootstrap; no attach or launch configuration exists for yaak-app-proxy, yaak-web or yaak-playground | no_debug |
| yaak-playground | hardcoded demo password constant in crates-server/yaak-playground/src/auth.rs:15 | disposable demo API accepts a fixed password literal compiled into the binary for all seeded users (line cited, value not copied) | secret_in_source |
| yaak-license | licence activation needs a purchased licence key | keys come only from the vendor | no_test_account |
| yaak-cli | yaak auth login and plugin publishing need a Yaak account | the sign-in runs on the Yaak API through the browser; no seed or fixture account exists | external_account_required |
| @yaakapp/yaak-client | no browser or end-to-end tests of the client page | no manifest declares Playwright, Cypress, WebDriver or Testing Library | no_ui_tests |
| @yaakapp/yaak-proxy | no browser or end-to-end tests of the proxy page | no manifest declares Playwright, Cypress, WebDriver or Testing Library | no_ui_tests |
| @yaakapp-internal/tauri-client | no tests and no build of the TypeScript package | No TypeScript test file under crates-tauri/yaak-app-client and no script in crates-tauri/yaak-app-client/package.json; its TypeScript is compiled by the frontends that import it. | no_tests |
| @yaakapp-internal/tauri-proxy | no tests and no build of the TypeScript package | No TypeScript test file under crates-tauri/yaak-app-proxy and no script in crates-tauri/yaak-app-proxy/package.json; its TypeScript is compiled by the frontends that import it. | no_tests |
| @yaakapp-internal/fonts | no tests and no build of the TypeScript package | No TypeScript test file under crates-tauri/yaak-fonts and no script in crates-tauri/yaak-fonts/package.json; its TypeScript is compiled by the frontends that import it. | no_tests |
| @yaakapp-internal/license | no tests and no build of the TypeScript package | No TypeScript test file under crates-tauri/yaak-license and no script in crates-tauri/yaak-license/package.json; its TypeScript is compiled by the frontends that import it. | no_tests |
| @yaakapp-internal/mac-window | no tests and no build of the TypeScript package | No TypeScript test file under crates-tauri/yaak-mac-window and no script in crates-tauri/yaak-mac-window/package.json; its TypeScript is compiled by the frontends that import it. | no_tests |
| @yaakapp-internal/tauri-updater | no tests and no build of the TypeScript package | No TypeScript test file under crates-tauri/yaak-updater and no script in crates-tauri/yaak-updater/package.json; its TypeScript is compiled by the frontends that import it. | no_tests |
| @yaakapp-internal/rpc-schema | no tests and no build of the TypeScript package | No TypeScript test file under crates/common/yaak-rpc-schema and no script in crates/common/yaak-rpc-schema/package.json; its TypeScript is compiled by the frontends that import it. | no_tests |
| @yaakapp-internal/crypto | no tests and no build of the TypeScript package | No TypeScript test file under crates/yaak-crypto and no script in crates/yaak-crypto/package.json; its TypeScript is compiled by the frontends that import it. | no_tests |
| @yaakapp-internal/git | no tests and no build of the TypeScript package | No TypeScript test file under crates/yaak-git and no script in crates/yaak-git/package.json; its TypeScript is compiled by the frontends that import it. | no_tests |
| @yaakapp-internal/plugins | no tests and no build of the TypeScript package | No TypeScript test file under crates/yaak-plugins and no script in crates/yaak-plugins/package.json; its TypeScript is compiled by the frontends that import it. | no_tests |
| @yaakapp-internal/sync | no tests and no build of the TypeScript package | No TypeScript test file under crates/yaak-sync and no script in crates/yaak-sync/package.json; its TypeScript is compiled by the frontends that import it. | no_tests |
| @yaakapp-internal/ws | no tests and no build of the TypeScript package | No TypeScript test file under crates/yaak-ws and no script in crates/yaak-ws/package.json; its TypeScript is compiled by the frontends that import it. | no_tests |
| @yaakapp-internal/proxy-lib | no tests and no build of the TypeScript package | No TypeScript test file under crates-proxy/yaak-proxy-lib and no script in crates-proxy/yaak-proxy-lib/package.json; its TypeScript is compiled by the frontends that import it. | no_tests |
| @yaakapp-internal/web | no tests and no build of the TypeScript package | No TypeScript test file under crates-server/yaak-web and no script in crates-server/yaak-web/package.json; its TypeScript is compiled by the frontends that import it. | no_tests |
| @yaakapp-internal/model-store | no tests and no build of the package | No test file under packages/model-store and no test or build script in packages/model-store/package.json; its TypeScript is compiled by the frontends that import it. | no_tests |
| @yaakapp-internal/platform | no tests and no build of the package | No test file under packages/platform and no test or build script in packages/platform/package.json; its TypeScript is compiled by the frontends that import it. | no_tests |
| @yaakapp-internal/theme | no tests and no build of the package | No test file under packages/theme and no test or build script in packages/theme/package.json; its TypeScript is compiled by the frontends that import it. | no_tests |
| @yaakapp-internal/plugin-runtime | the plugin runtime is not started on its own | The app's plugin manager spawns it (crates/yaak-plugins/src/nodejs.rs:21) with the HOST and PORT of its WebSocket; without them it throws at start (packages/plugin-runtime/src/index.ts:6). | not_started |
| yaak-proxy-helper | the privileged helper is not started from source | It is a root launchd daemon registered by the signed proxy app through SMAppService; run any other way it exits (crates-tauri/yaak-proxy-helper/src/daemon.rs:309). | not_started |
| @yaakapp/cli | the npm launcher is not started from the repository | bin/cli.js runs the binary of the platform package (npm/cli/bin/cli.js:12), which the release puts in npm/cli-<platform>/bin; in the repository those folders hold only .gitkeep. | not_started |
| @yaakapp/cli | no tests of the npm launcher | No test file under npm/cli and no test script in npm/cli/package.json. | no_tests |
