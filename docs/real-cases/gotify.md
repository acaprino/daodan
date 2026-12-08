# Gotify (`gotify`)

Written by `python tests/references/case_pages.py` from the references in `examples/gotify/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/gotify/server |
| commit | 03dfc3d7cbb4c1f5a99f28ad560bf05a42445f3d |
| licence | MIT AND CC-BY-4.0 |
| why | Self-hosted push notification server (gotify/server v3) pairing a Go/Gin REST, WebSocket, OIDC, MCP, and Go-plugin backend (GORM over SQLite, PostgreSQL, or MySQL, with Let's Encrypt ACME TLS) with a React 19/TypeScript/Vite/MUI/MobX Web UI embedded via go:embed, Makefile cross-compilation, multi-stage Dockerfile, and Vitest/Puppeteer end-to-end tests. Licence: MIT covers the code (LICENSE:1); CC-BY-4.0 covers the Gotify logo (LICENSE:25). |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 66 |
| flows | 23 |
| flow steps | 142 |
| modules | 2 |
| entry points | 81 |
| routes joined to callers | 42 |
| external calls | 19 |
| stores | 10 |
| declared commands | 38 |
| proposed commands | 2 |
| environment variables | 71 |
| of which secret | 7 |
| logins | 8 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Gotify | altro |  |  |  | Self-hosted push notification server pairing a Go/Gin REST, WebSocket, OIDC, MCP, and plugin backend with an embedded React Web UI. | . | `[{"at": "README.md:7", "has": "gotify/server"}, {"at": "app.go:87", "has": "Msg(\"Gotify\")"}]` |  |  |  |  |  |  |
| Gotify server | servizio o API |  | Gotify |  | Go HTTP/HTTPS/WebSocket server implementing the Gotify REST API, real-time message streaming, OIDC and local authentication, MCP tool endpoint, Go plugin runtime, and embedded Web UI hosting. | app.go, api, auth, config, decaymap, docs, error, fracdex, mode, plugin, router, runner, ui/serve.go | `[{"at": "go.mod:1", "has": "module github.com/gotify/server/v3"}, {"at": "router/router.go:28", "has": "func Create("}]` |  |  |  |  |  |  |
| Web UI | applicazione |  | Gotify | Browser | React 19, TypeScript, Material UI, and MobX single-page web application for reading messages, sending notifications, and managing applications, clients, plugins, settings, and users. | ui/index.html, ui/public, ui/src, ui/vite.config.ts, ui/package.json | `[{"at": "ui/package.json:2", "has": "\"name\": \"gotify-ui\""}, {"at": "ui/src/layout/Layout.tsx:96", "has": "<HashRouter>"}]` |  |  |  |  |  |  |
| Database | database |  | Gotify | SQLite, Postgres, Mysql | GORM relational persistence layer supporting SQLite (default), PostgreSQL, and MySQL with startup auto-migration and initial admin user seeding. | database, model | `[{"at": "database/database.go:52", "has": "switch dialect {"}, {"at": "database/database.go:90", "has": "db.AutoMigrate("}]` |  |  |  |  |  |  |
| Build and automation | altro |  | Gotify |  | Makefile cross-compilation targets, multi-stage Dockerfile, GitHub Actions build/test/release workflow, linter configuration, and Renovate dependency automation. | .github, docker, Makefile, GO_VERSION, renovate.json, .golangci.yml | `[{"at": ".github/workflows/build.yml:1", "has": "name: build"}, {"at": "docker/Dockerfile:77", "has": "ENTRYPOINT [\"./gotify-app\"]"}]` |  |  |  |  |  |  |
| Test harness | altro |  | Gotify |  | Go test helpers, broken test plugins, Vitest + Puppeteer end-to-end UI suite, and local Docker Compose stacks for Dex and Authelia OIDC testing. | test, plugin/testing, ui/src/tests, ui/vitest.config.js, app_test.go | `[{"at": "ui/src/tests/setup.ts:41", "has": "export const newTest"}, {"at": "test/oidc/README.md:1", "has": "# OIDC Testing"}]` |  |  |  |  |  |  |
| Server core and CLI | servizio o API |  | Gotify server |  | CLI entrypoint (serve, version, migrate-config), environment/file configuration loader, HTTP/HTTPS/ACME runner, Gin middleware pipeline, server info routes, and go:embed static UI serving. | app.go, config, error, mode, router/router.go, runner, ui/serve.go | `[{"at": "app.go:52", "has": "switch command {"}, {"at": "ui/serve.go:15", "has": "//go:embed build/*"}]` | GET /, GET /index.html, GET /manifest.json, GET /static/*any, GET /version, GET /gotifyinfo, OPTIONS /*any |  |  |  |  |  |
| Authentication middleware | autenticazione |  | Gotify server |  | Gin authentication and CSRF/CORS middleware verifying Basic credentials, client/application tokens (query, X-Gotify-Key, Bearer, or session cookie), admin role, and session elevation. | auth | `[{"at": "auth/authentication.go:51", "has": "func (a *Auth) RequireAdmin"}, {"at": "auth/authentication.go:292", "has": "func (a *Auth) readTokenFromRequest"}]` |  |  |  |  |  |  |
| Session routes | servizio o API |  | Gotify server |  | Local username/password session sign-in and logout endpoints creating or revoking client rows and managing the HttpOnly session cookie. | api/session.go | `[{"at": "router/router.go:170", "has": "/auth/local/login"}, {"at": "router/router.go:252", "has": "/auth/logout"}]` | POST /auth/local/login, POST /auth/logout |  |  |  |  |  |
| OIDC routes | autenticazione |  | Gotify server |  | OpenID Connect relying-party routes handling browser login redirects, authorization-code callbacks, native-app PKCE exchanges, group-to-role mapping, auto-registration, and account linking. | api/oidc.go, decaymap | `[{"at": "router/router.go:133", "has": "g.Group(\"/auth/oidc\")"}, {"at": "api/oidc.go:63", "has": "rp.NewRelyingPartyOIDC("}]` | GET /auth/oidc/login, GET /auth/oidc/callback, POST /auth/oidc/external/authorize, POST /auth/oidc/external/token |  |  |  |  |  |
| OIDC elevation confirmation | schermata |  | Gotify server | Browser | Server-rendered HTML confirmation page shown before redirecting to the OIDC provider when elevating a client session without a matching browser session cookie. | api/oidc_elevate.html, api/oidc.go::ElevateHandler, api/oidc.go::ElevateConfirmHandler | `[{"at": "api/oidc_elevate.html:13", "has": "Gotify Session Elevation"}, {"at": "router/router.go:138", "has": "oidcHandler.ElevateHandler"}]` | GET /auth/oidc/elevate, POST /auth/oidc/elevate |  |  |  |  |  |
| Message routes | servizio o API |  | Gotify server |  | REST endpoints for publishing push messages, paginated retrieval of all or per-application messages, and deleting single, per-application, or all messages. | api/message.go | `[{"at": "router/router.go:211", "has": "messageHandler.CreateMessage"}, {"at": "router/router.go:243", "has": "clientAuth.Group(\"/message\")"}]` | POST /message, GET /message, DELETE /message, DELETE /message/:id, GET /application/:id/message, DELETE /application/:id/message |  |  |  |  |  |
| WebSocket stream | servizio o API |  | Gotify server |  | Gorilla WebSocket endpoint maintaining authenticated per-user connections, broadcasting newly created messages in real time, sending periodic pings, and disconnecting revoked users or clients. | api/stream | `[{"at": "router/router.go:250", "has": "streamHandler.Handle"}, {"at": "api/stream/stream.go:83", "has": "func (a *API) Notify("}]` | GET /stream |  |  |  |  |  |
| MCP endpoint | servizio o API |  | Gotify server |  | Stateless Streamable HTTP Model Context Protocol server exposing the send_message tool to AI agents authenticated with an application token. | api/mcp.go | `[{"at": "router/router.go:215", "has": "mcpHandler.Handle"}, {"at": "api/mcp.go:67", "has": "Name:        \"send_message\""}]` | GET /mcp, POST /mcp, DELETE /mcp |  |  |  |  |  |
| Application routes | servizio o API |  | Gotify server |  | REST endpoints for creating, listing, updating, reordering (fractional indexing), deleting applications, regenerating application tokens, and uploading, deleting, or serving application icons. | api/application.go, fracdex | `[{"at": "router/router.go:221", "has": "clientAuth.Group(\"/application\")"}, {"at": "router/router.go:144", "has": "g.StaticFS(\"/image\""}]` | GET /application, POST /application, PUT /application/:id, DELETE /application/:id, PUT /application/:id/security, POST /application/:id/image, DELETE /application/:id/image, GET /image/*filepath |  |  |  |  |  |
| Client routes | servizio o API |  | Gotify server |  | REST endpoints for listing, creating, updating, deleting, and elevating client tokens. | api/client.go | `[{"at": "router/router.go:236", "has": "clientAuth.Group(\"/client\")"}, {"at": "router/router.go:258", "has": "clientHandler.ElevateClient"}]` | GET /client, POST /client, PUT /client/:id, DELETE /client/:id, POST /client/:id/elevate |  |  |  |  |  |
| User routes | servizio o API |  | Gotify server |  | REST endpoints for current-user profile retrieval, password change, public self-registration (when enabled), and admin user management with user-change lifecycle callbacks. | api/user.go | `[{"at": "router/router.go:168", "has": "userHandler.CreateUser"}, {"at": "router/router.go:265", "has": "authAdmin := g.Group(\"/user\")"}]` | POST /user, GET /user, GET /user/:id, POST /user/:id, DELETE /user/:id, GET /current/user, POST /current/user/password |  |  |  |  |  |
| Plugin runtime and routes | servizio o API |  | Gotify server |  | Go plugin loader and per-user lifecycle manager providing YAML config, plugin storage, message dispatch channel, custom webhook router groups, and REST control endpoints. | api/plugin.go, plugin/manager.go, plugin/compat, plugin/messagehandler.go, plugin/pluginenabled.go, plugin/storagehandler.go, plugin/example | `[{"at": "router/router.go:115", "has": "plugin.NewManager("}, {"at": "router/router.go:158", "has": "pluginRoute := g.Group(\"/plugin/\""}]` | GET /plugin, GET /plugin/:id/config, POST /plugin/:id/config, GET /plugin/:id/display, POST /plugin/:id/enable, POST /plugin/:id/disable, * /plugin/:id/custom/* |  |  |  |  |  |
| Health and API spec | servizio o API |  | Gotify server |  | Database health probe endpoint and embedded Swagger 2.0 JSON specification endpoint. | api/health.go, docs/swagger.go, docs/spec.json, docs/package.go | `[{"at": "router/router.go:142", "has": "healthHandler.Health"}, {"at": "router/router.go:143", "has": "docs.Serve"}]` | GET /health, HEAD /health, GET /swagger |  |  |  |  |  |
| Swagger UI | schermata |  | Gotify server | Browser | Interactive Swagger UI HTML page served at /docs that loads Swagger UI 5.29.1 from cdnjs.cloudflare.com and reads the server's /swagger JSON spec. | docs/ui.go | `[{"at": "router/router.go:146", "has": "g.GET(\"/docs\", docs.UI)"}, {"at": "docs/ui.go:11", "has": "<title>Swagger UI</title>"}]` | GET /docs |  |  |  |  |  |
| Expired client cleanup | lavoro a orario |  | Gotify server |  | Background ticker running every 5 minutes to refresh last_used and expires_at for active WebSocket client tokens, delete expired clients, and close their WebSocket streams. | router/router.go::Create | `[{"at": "router/router.go:78", "has": "time.NewTicker(5 * time.Minute)"}, {"at": "router/router.go:85", "has": "db.CleanupExpiredClients(now)"}]` |  |  |  |  |  |  |
| Uploaded images folder | filesystem |  | Gotify server |  | Local directory (default data/images, configured by GOTIFY_UPLOADEDIMAGESDIR) storing uploaded application icon images served at /image/*filepath. | config/config.go, api/application.go, router/router.go | `[{"at": "config/config.go:126", "has": "UploadedImagesDir: \"data/images\""}, {"at": "app.go:104", "has": "os.MkdirAll(conf.UploadedImagesDir"}]` |  |  |  |  |  |  |
| Plugins folder | filesystem |  | Gotify server |  | Local directory (default data/plugins, configured by GOTIFY_PLUGINSDIR) scanned on startup for Go shared-library plugins opened via plugin.Open. | config/config.go, plugin/manager.go | `[{"at": "config/config.go:127", "has": "PluginsDir:        \"data/plugins\""}, {"at": "plugin/manager.go:233", "has": "plugin.Open(pluginPath)"}]` |  |  |  |  |  |  |
| TLS certificates cache | filesystem |  | Gotify server |  | Local directory (default data/certs, configured by GOTIFY_SERVER_SSL_LETSENCRYPT_CACHE) caching ACME TLS certificates obtained from Let's Encrypt. | config/config.go, runner/runner.go | `[{"at": "config/config.go:109", "has": "Cache: \"data/certs\""}, {"at": "runner/runner.go:155", "has": "autocert.DirCache("}]` |  |  |  |  |  |  |
| Server env file | filesystem |  | Gotify server |  | Optional environment configuration file (GOTIFY_CONFIG_FILE, gotify-server.env, $XDG_CONFIG_HOME/gotify/gotify-server.env, or /etc/gotify/server.env) loaded at server startup and Vite dev startup; only the template is tracked. | gotify-server.env.example, config/file.go | `[{"at": "config/file.go:38", "has": "godotenv.Load(file)"}, {"at": "ui/vite.config.ts:6", "has": "process.loadEnvFile('../gotify-server.env')"}]` |  |  |  |  |  |  |
| Session cookie | entità |  | Gotify server | Browser | HttpOnly SameSite=Strict browser cookie named gotify-client-token carrying the client token for 7 days and refreshed on activity. | auth/cookie.go, store:browser/gotify-client-token | `[{"at": "auth/cookie.go:10", "has": "CookieName = \"gotify-client-token\""}, {"at": "auth/cookie.go:12", "has": "func SetCookie("}]` |  |  |  |  |  |  |
| UI layout and state | funzionalità |  | Web UI | Browser | SPA bootstrap, injected window.config reader, Axios response interceptor, MobX store container, responsive header/sidebar navigation, auth and elevation route guards, and service worker cleanup. | ui/src/index.tsx, ui/src/layout, ui/src/stores.tsx, ui/src/apiAuth.ts, ui/src/config.ts, ui/src/common, ui/src/registerServiceWorker.ts, ui/src/types.ts | `[{"at": "ui/src/index.tsx:56", "has": "initAxios("}, {"at": "ui/src/layout/Layout.tsx:125", "has": "<Routes>"}]` |  |  |  |  |  |  |
| Login | schermata |  | Web UI | Browser | Sign-in screen offering local username/password authentication, OIDC provider redirect (including optional auto-redirect), and the self-registration dialog when enabled. | ui/src/user/Login.tsx, ui/src/user/Register.tsx, ui/src/CurrentUser.ts | `[{"at": "ui/src/user/Login.tsx:62", "has": "<DefaultPage title=\"Login\""}, {"at": "ui/src/layout/Layout.tsx:126", "has": "path=\"/login\""}]` | #/login |  |  |  |  |  |
| Messages | schermata |  | Web UI | Browser | Virtualized message feed for all or per-application messages, live WebSocket reception, browser notifications and audio alerts, Markdown rendering, action buttons, push-message dialog, and undoable deletions. | ui/src/message, ui/src/reactions.ts, ui/src/snack | `[{"at": "ui/src/layout/Layout.tsx:127", "has": "element={authed(<Messages />)}"}, {"at": "ui/src/message/WebSocketStore.ts:23", "has": "new WebSocket(wsUrl + 'stream')"}]` | #/, #/messages/:id |  |  |  |  |  |
| Applications | schermata |  | Web UI | Browser | Application management screen supporting creation, editing, drag-and-drop fractional-index reordering, icon upload/deletion, token regeneration, and application deletion. | ui/src/application | `[{"at": "ui/src/application/Applications.tsx:107", "has": "title=\"Applications\""}, {"at": "ui/src/layout/Layout.tsx:133", "has": "path=\"/applications\""}]` | #/applications |  |  |  |  |  |
| Clients | schermata |  | Web UI | Browser | Client token management screen supporting client creation, editing inactivity expiry, deletion, and session elevation via password or OIDC popup. | ui/src/client, ui/src/ElevateStore.ts, ui/src/common/ElevationForm.tsx | `[{"at": "ui/src/client/Clients.tsx:41", "has": "title=\"Clients\""}, {"at": "ui/src/layout/Layout.tsx:136", "has": "path=\"/clients\""}]` | #/clients |  |  |  |  |  |
| Users | schermata |  | Web UI | Browser | Elevation-guarded administrator screen for listing, creating, updating, and deleting Gotify user accounts. | ui/src/user/Users.tsx, ui/src/user/AddEditUserDialog.tsx, ui/src/user/UserStore.ts | `[{"at": "ui/src/user/Users.tsx:54", "has": "title=\"Users\""}, {"at": "ui/src/layout/Layout.tsx:138", "has": "path=\"/users\""}]` | #/users |  |  |  |  |  |
| Settings | schermata |  | Web UI | Browser | User settings screen for selecting light/dark/system theme preference and changing the current user's password (behind elevation). | ui/src/user/Settings.tsx | `[{"at": "ui/src/user/Settings.tsx:26", "has": "<DefaultPage title=\"Settings\""}, {"at": "ui/src/layout/Layout.tsx:142", "has": "path=\"/settings\""}]` | #/settings |  |  |  |  |  |
| Plugins | schermata |  | Web UI | Browser | Plugin list and lazy-loaded detail screens for toggling plugins, viewing plugin display Markdown and custom webhook paths, and editing YAML configuration in CodeMirror. | ui/src/plugin | `[{"at": "ui/src/plugin/Plugins.tsx:24", "has": "<DefaultPage title=\"Plugins\""}, {"at": "ui/src/layout/Layout.tsx:152", "has": "path=\"/plugins/:id\""}]` | #/plugins, #/plugins/:id |  |  |  |  |  |
| Theme preference | entità |  | Web UI | Browser | Selected UI color theme (system, light, or dark) persisted in browser localStorage under key gotify-theme. | ui/src/layout/Layout.tsx, store:browser/localStorage/gotify-theme | `[{"at": "ui/src/layout/Layout.tsx:47", "has": "const localStorageThemeKey = 'gotify-theme'"}]` |  |  |  |  |  |  |
| User | entità |  | Database | Database | User account record storing username, bcrypt password hash, admin flag, optional OIDC subject identifier, and creation timestamp. | model/user.go, database/user.go, store:database/users | `[{"at": "model/user.go:6", "has": "type User struct"}, {"at": "database/database.go:90", "has": "new(model.User)"}]` |  |  |  |  |  |  |
| Application | entità |  | Database | Database | Message-sending application record with application token, owner user, name, description, icon image path, default priority, fractional sort key, and internal plugin flag. | model/application.go, database/application.go, store:database/applications | `[{"at": "model/application.go:10", "has": "type Application struct"}, {"at": "database/database.go:90", "has": "new(model.Application)"}]` |  |  |  |  |  |  |
| Message | entità |  | Database | Database | Push notification record storing owning application ID, title, body text, priority, timestamp, and JSON extras (display mode, notification links, action buttons). | model/message.go, database/message.go, store:database/messages | `[{"at": "model/message.go:8", "has": "type Message struct"}, {"at": "database/database.go:90", "has": "new(model.Message)"}]` |  |  |  |  |  |  |
| Client | entità |  | Database | Database | Client token and browser session record storing client token, owner user, name, last-used timestamp, inactivity expiry, and elevation expiry. | model/client.go, database/client.go, store:database/clients | `[{"at": "model/client.go:10", "has": "type Client struct"}, {"at": "database/database.go:90", "has": "new(model.Client)"}]` |  |  |  |  |  |  |
| Plugin config | entità |  | Database | Database | Per-user plugin state storing module path, plugin token, enabled flag, YAML configuration bytes, opaque plugin storage bytes, and optional internal application ID. | model/pluginconf.go, database/plugin.go, store:database/plugin_confs | `[{"at": "model/pluginconf.go:6", "has": "type PluginConf struct"}, {"at": "database/database.go:90", "has": "new(model.PluginConf)"}]` |  |  |  |  |  |  |
| SQLite database file | filesystem |  | Database |  | Local SQLite database file (default data/gotify.db) created and accessed when GOTIFY_DATABASE_DIALECT is sqlite3. | database/database.go, config/config.go | `[{"at": "config/config.go:119", "has": "Connection: \"data/gotify.db\""}, {"at": "database/database.go:58", "has": "sqlite.Open(connection)"}]` |  |  |  |  |  |  |
| CI and release workflow | altro |  | Build and automation | Github Actions | GitHub Actions pipeline installing UI dependencies, building ui/build, running golangci-lint, Go coverage tests, Puppeteer UI tests, Swagger check, Codecov upload, release binaries, and multi-arch Docker builds. | .github/workflows/build.yml, Makefile, docker/Dockerfile, GO_VERSION | `[{"at": ".github/workflows/build.yml:8", "has": "gotify:"}, {"at": "Makefile:12", "has": "test: test-coverage test-js"}]` |  |  |  |  |  |  |
| Dependency update config | altro |  | Build and automation |  | Renovate configuration automating dependency updates across npm, Go modules, GitHub Actions, Dockerfiles, and GO_VERSION. | renovate.json | `[{"at": "renovate.json:14", "has": "\"enabledManagers\""}]` |  |  |  |  |  |  |
| End-to-end UI tests | altro |  | Test harness | Browser | Vitest and Puppeteer integration tests launching compiled Gotify binaries (and a Dex Docker container for OIDC tests) against Chromium. | ui/src/tests, ui/vitest.config.js | `[{"at": "ui/src/tests/setup.ts:72", "has": "puppeteer.launch("}, {"at": "ui/src/tests/dex.ts:74", "has": "spawn('docker'"}]` |  |  |  |  |  |  |
| Local OIDC test stacks | altro |  | Test harness |  | Docker Compose stacks and configs for testing Gotify OIDC flows manually against Dex and Authelia. | test/oidc | `[{"at": "test/oidc/dex/docker-compose.yml:3", "has": "ghcr.io/dexidp/dex:latest"}, {"at": "test/oidc/authelia/docker-compose.yml:4", "has": "docker.io/authelia/authelia:latest"}]` |  |  |  |  |  |  |
| Account user | attore | external |  |  | Person using the Gotify Web UI or a client app to sign in, read messages, and manage their applications, clients, plugins, and settings. |  | `[{"at": "ui/src/user/Login.tsx:62", "has": "title=\"Login\""}]` |  | ui/src/user/Login.tsx:62, ui/src/message/Messages.tsx:116 |  |  |  |  |
| Administrator | attore | external |  |  | Privileged Gotify user who manages user accounts via the Users screen or admin API routes. |  | `[{"at": "router/router.go:267", "has": "authentication.RequireAdmin"}]` |  | ui/src/user/Users.tsx:54, router/router.go:267 |  |  |  |  |
| Message sender | servizio o API | external |  |  | External script, service, or AI agent publishing notifications to Gotify with an application token via POST /message or the /mcp endpoint. |  | `[{"at": "api/mcp.go:18", "has": "Model Context Protocol endpoint"}]` |  | router/router.go:211, api/mcp.go:18 | piattaforma di integrazione | source of the notifications pushed into Gotify | REST POST /message and MCP tool calls with an application token |  |
| Docker engine | servizio o API | external |  |  | Container runtime that runs the gotify/server image and probes GET /health every 30 seconds. |  | `[{"at": "docker/Dockerfile:72", "has": "HEALTHCHECK --interval=30s"}]` |  | docker/Dockerfile:72 | provider | container runtime that runs the image and its health check | HEALTHCHECK command declared in the image | docker |
| Developer | attore | external |  |  | Developer or server operator running CLI commands, local servers, tests, and releases. |  | `[{"at": "app.go:127", "has": "Usage: gotify"}]` |  | Makefile:12, app.go:127 |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser hosting the Gotify Web UI, Swagger UI, and OIDC elevation pages, persisting cookies and localStorage, and showing native desktop notifications. |  | `[{"at": "ui/index.html:5", "has": "width=device-width"}, {"at": "ui/src/snack/browserNotification.ts:19", "has": "new Notify("}]` |  | ui/index.html:5, ui/src/snack/browserNotification.ts:18, ui/src/tests/setup.ts:72 |  |  |  |  |
| Native client | dispositivo | external |  |  | External Gotify client application (such as gotify/android or gotify/cli) authenticating via native OIDC PKCE or tokens and receiving WebSocket streams. |  | `[{"at": "api/oidc.go:362", "has": "Initiate the OIDC authorization flow for a native app."}]` |  | README.md:39, README.md:40, api/oidc.go:362 |  |  |  |  |
| SQLite | database | external |  |  | Default embedded SQLite database engine selected when GOTIFY_DATABASE_DIALECT is sqlite3. |  | `[{"at": "database/database.go:58", "has": "sqlite.Open(connection)"}]` |  | database/database.go:58, go.mod:24 | provider | default embedded SQL database engine | GORM sqlite driver (go-sqlite3) accessing a local file or in-memory DB | sqlite |
| Postgres | database | external |  |  | Optional PostgreSQL server selected when GOTIFY_DATABASE_DIALECT is postgres. |  | `[{"at": "database/database.go:56", "has": "postgres.Open(connection)"}]` |  | database/database.go:56, go.mod:23 | provider | optional relational database server | GORM postgres driver (pgx) over TCP | postgresql |
| Mysql | database | external |  |  | Optional MySQL or MariaDB server selected when GOTIFY_DATABASE_DIALECT is mysql. |  | `[{"at": "database/database.go:54", "has": "mysql.Open(connection)"}]` |  | database/database.go:54, go.mod:22 | provider | optional relational database server | GORM mysql driver (go-sql-driver/mysql) over TCP | mysql |
| OpenID Connect provider | autenticazione | external |  |  | Configured OpenID Connect identity provider reached at GOTIFY_OIDC_ISSUER via zitadel/oidc. |  | `[{"at": "api/oidc.go:63", "has": "rp.NewRelyingPartyOIDC("}]` |  | api/oidc.go:63, api/oidc.go:324, api/oidc.go:455 | provider | external identity provider for browser login, session elevation, and native PKCE auth | OIDC discovery, browser redirects, authorization code exchange, and userinfo requests |  |
| Let's Encrypt | servizio o API | external |  |  | ACME certificate authority used when GOTIFY_SERVER_SSL_LETSENCRYPT_ENABLED is true. |  | `[{"at": "runner/runner.go:138", "has": "Name: \"Let's Encrypt\""}]` |  | runner/runner.go:138, runner/runner.go:146 | provider | automatic ACME TLS certificate authority | ACME directory and challenge verification via golang.org/x/crypto/acme/autocert | lets-encrypt |
| Cloudflare cdnjs | servizio o API | external |  |  | Cloudflare cdnjs serving Swagger UI 5.29.1 assets to browsers opening /docs. |  | `[{"at": "docs/ui.go:12", "has": "cdnjs.cloudflare.com/ajax/libs/swagger-ui/5.29.1"}]` |  | docs/ui.go:12, docs/ui.go:39, docs/ui.go:40 | provider | CDN hosting Swagger UI CSS and JS bundles | static stylesheet and script tags loaded by the browser from cdnjs.cloudflare.com | cloudflare |
| Action webhook endpoint | servizio o API | external |  |  | Arbitrary HTTP/HTTPS endpoint invoked by the browser when a user clicks an action button on a message. |  | `[{"at": "ui/src/message/MessageActions.tsx:31", "has": "fetch(http.url, {"}]` |  | ui/src/message/MessageActions.tsx:31, ui/src/message/extras.ts:28 | piattaforma di integrazione | user-defined HTTP target triggered from message action buttons | direct browser fetch calls configured in message extras under client::action |  |
| Dex | autenticazione | external |  |  | Dex OIDC provider container used to exercise Gotify OIDC login and account-linking flows. |  | `[{"at": "ui/src/tests/dex.ts:14", "has": "ghcr.io/dexidp/dex:v2.45.1-alpine"}]` |  | ui/src/tests/dex.ts:14, test/oidc/dex/docker-compose.yml:3 | provider | OIDC identity provider used in automated Vitest OIDC tests and local OIDC compose stack | Docker container (ghcr.io/dexidp/dex) started by ui/src/tests/dex.ts or test/oidc/dex/docker-compose.yml | dex |
| Authelia | autenticazione | external |  |  | Authelia OIDC provider stack configured for local TLS OIDC testing. |  | `[{"at": "test/oidc/authelia/docker-compose.yml:4", "has": "docker.io/authelia/authelia:latest"}]` |  | test/oidc/authelia/docker-compose.yml:4, test/oidc/README.md:20 | provider | OIDC identity provider for manual local testing | Docker Compose container under test/oidc/authelia | authelia |
| Github Actions | servizio o API | external |  |  | GitHub Actions runner executing the build.yml workflow. |  | `[{"at": ".github/workflows/build.yml:9", "has": "runs-on: ubuntu-latest"}]` |  | .github/workflows/build.yml:2, .github/workflows/build.yml:9 | provider | CI build, test, lint, and release runner | workflow triggered on push and pull_request events | github.actions |
| Codecov | servizio o API | external |  |  | Codecov service receiving Go coverage reports from CI. |  | `[{"at": ".github/workflows/build.yml:31", "has": "codecov/codecov-action@v7"}]` |  | .github/workflows/build.yml:31 | provider | Go test coverage reporting service | codecov-action upload step in GitHub Actions | codecov |
| Docker Hub | servizio o API | external |  |  | Docker Hub hosting node:24, debian, gotify/build base images and published gotify/server tags. |  | `[{"at": "Makefile:72", "has": "-t gotify/server:latest"}]` |  | docker/Dockerfile:13, Makefile:6, Makefile:72, .github/workflows/build.yml:52 | provider | container registry for base images and published gotify/server images | Docker build pulls and buildx multi-arch pushes in CI | docker-hub |
| GitHub | servizio o API | external |  |  | GitHub Releases, GitHub Container Registry (ghcr.io), and repository commit/tag pages. |  | `[{"at": ".github/workflows/build.yml:59", "has": "registry: ghcr.io"}, {"at": ".github/workflows/build.yml:69", "has": "svenstaro/upload-release-action@v2"}]` |  | .github/workflows/build.yml:59, .github/workflows/build.yml:69, ui/src/layout/Header.tsx:96 | provider | release asset host, GHCR container registry, and commit/release link target | release zip upload action, ghcr.io container push, and header hyperlinks | github |
| Renovate | servizio o API | external |  |  | Renovate bot managing dependency updates according to renovate.json. |  | `[{"at": "renovate.json:2", "has": "renovate-schema.json"}]` |  | renovate.json:2 | provider | automated dependency update bot | reads renovate.json to propose grouped PRs across Go, npm, Docker, and GitHub Actions | renovate |

## 4. Flows

### Local sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Account user, Login, Session routes, User, Client, Session cookie, Messages |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login | Login button on #/login |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Client | browser session client row created in database |
| state change | Session cookie | gotify-client-token cookie set in browser |
| shown value | Messages | authenticated user enters All Messages view |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Login | username and password | attiva | ui/src/user/Login.tsx:59 | currentUser.login(username, password) |
| 2 | Login | Session routes | POST /auth/local/login with Basic credentials and browser client name | chiama | ui/src/CurrentUser.ts:60 | 'auth/local/login' |
| 3 | User | Session routes | stored user record and bcrypt password hash | legge | api/session.go:73 | a.DB.GetUserByName(name) |
| 4 | Session routes | Client | new elevated client token with 7-day inactivity expiry | scrive | api/session.go:97 | a.DB.CreateClient(&client) |
| 5 | Session routes | Session cookie | HttpOnly gotify-client-token cookie | scrive | api/session.go:101 | auth.SetCookie(ctx.Writer |
| 6 | Session routes | Login | current user profile and elevation expiry | trasferisce | api/session.go:103 | model.CurrentUserExternal |
| 7 | Login | Messages | redirect to home feed once authenticated | attiva | ui/src/layout/Layout.tsx:127 | element={authed(<Messages />)} |

### Session sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Account user, UI layout and state, Authentication middleware, Session routes, Session cookie, Client, WebSocket stream, Login |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | UI layout and state | Logout item in user menu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Session cookie | session cookie cleared |
| state change | Client | session client deleted from database |
| state change | WebSocket stream | WebSocket connections for that client token closed |
| shown value | Login | user redirected to Login screen |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | UI layout and state | click on Logout menu item | attiva | ui/src/layout/Header.tsx:177 | logout(); |
| 2 | UI layout and state | Authentication middleware | POST /auth/logout with session cookie | chiama | ui/src/CurrentUser.ts:127 | 'auth/logout' |
| 3 | Session cookie | Authentication middleware | client token from cookie | legge | auth/authentication.go:306 | ctx.Cookie(cookieName) |
| 4 | Client | Authentication middleware | client record for token | legge | auth/authentication.go:254 | a.DB.GetClientByToken(token) |
| 5 | Authentication middleware | Session routes | authenticated client context | chiama | router/router.go:252 | sessionHandler.Logout |
| 6 | Session routes | Session cookie | expired empty cookie | scrive | api/session.go:137 | auth.SetCookie(ctx.Writer, "", -1 |
| 7 | Session routes | WebSocket stream | disconnect notice for revoked client token | chiama | api/session.go:145 | a.NotifyDeleted(client.UserID, client.Token) |
| 8 | Session routes | Client | deletion of session client row | scrive | api/session.go:146 | a.DB.DeleteClientByID(client.ID) |
| 9 | UI layout and state | Login | navigation to #/login when loggedIn becomes false | attiva | ui/src/layout/Layout.tsx:192 | to="/login" |

### User self-registration

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Account user, Login, User routes, User, Plugin runtime and routes, Plugin config |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login | Register dialog submit button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | new user created when GOTIFY_REGISTRATION is enabled |
| state change | Plugin config | plugin instances initialized for the new user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Login | new username and password in Register dialog | attiva | ui/src/user/Login.tsx:128 | fOnSubmit={currentUser.register} |
| 2 | Login | User routes | POST /user with username and password | chiama | ui/src/CurrentUser.ts:27 | .post(config.get('url') + 'user' |
| 3 | User | User routes | duplicate username check | legge | api/user.go:219 | a.DB.GetUserByName(internal.Name) |
| 4 | User routes | User | new non-admin user record with hashed password | scrive | api/user.go:225 | a.DB.CreateUser(internal) |
| 5 | User routes | Plugin runtime and routes | user-added callback to initialize plugins | chiama | api/user.go:228 | fireUserAdded(internal.ID) |
| 6 | Plugin runtime and routes | Plugin config | default per-user plugin configurations | scrive | plugin/manager.go:424 | m.db.CreatePluginConf(pluginConf) |

### OIDC browser sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Account user, Login, OIDC routes, OpenID Connect provider, User, Client, Session cookie, Plugin runtime and routes, Plugin config |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login | OIDC sign-in link on #/login |
| rotta | OIDC routes | GET /auth/oidc/callback returned from the OIDC provider |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | user resolved, linked, created, or admin role synchronized |
| state change | Client | elevated browser client token stored |
| state change | Session cookie | session cookie set and browser redirected to UI root |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Login | click on OIDC login button | attiva | ui/src/user/Login.tsx:114 | href={oidcLoginUrl} |
| 2 | Login | OIDC routes | GET /auth/oidc/login with browser client name | chiama | ui/src/user/Login.tsx:32 | 'auth/oidc/login?name=' |
| 3 | OIDC routes | OpenID Connect provider | browser redirect with PKCE challenge and state | chiama | api/oidc.go:160 | rp.AuthURLHandler( |
| 4 | OpenID Connect provider | OIDC routes | GET /auth/oidc/callback with authorization code and state | chiama | router/router.go:135 | oidcHandler.CallbackHandler() |
| 5 | OIDC routes | OpenID Connect provider | code exchange for tokens and userinfo fetch | chiama | api/oidc.go:324 | rp.CodeExchangeHandler( |
| 6 | User | OIDC routes | lookup by OIDC subject ID or username claim | legge | api/oidc.go:513 | a.DB.GetUserByOIDC(oidcID) |
| 7 | OIDC routes | User | auto-registered, linked, or role-synced user | scrive | api/oidc.go:588 | a.DB.CreateUser(user) |
| 8 | OIDC routes | Plugin runtime and routes | user-added callback for auto-registered user | chiama | api/oidc.go:592 | fireUserAdded(user.ID) |
| 9 | Plugin runtime and routes | Plugin config | default plugin configurations for new OIDC user | scrive | plugin/manager.go:424 | m.db.CreatePluginConf(pluginConf) |
| 10 | OIDC routes | Client | new elevated browser session client | scrive | api/oidc.go:608 | a.DB.CreateClient(client) |
| 11 | OIDC routes | Session cookie | HttpOnly gotify-client-token cookie | scrive | api/oidc.go:317 | auth.SetCookie(w, client.Token |

### OIDC native client sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Native client, OIDC routes, OpenID Connect provider, User, Client |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | OIDC routes | POST /auth/oidc/external/authorize |
| rotta | OIDC routes | POST /auth/oidc/external/token |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Client | native client token persisted |
| returned value | Native client | client token and user metadata returned as JSON |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Native client | OIDC routes | POST /auth/oidc/external/authorize with PKCE challenge, redirect URI, and client name | chiama | router/router.go:136 | oidcHandler.ExternalAuthorizeHandler |
| 2 | OIDC routes | Native client | provider authorize URL and server state | trasferisce | api/oidc.go:407 | model.OIDCExternalAuthorizeResponse |
| 3 | Native client | OIDC routes | POST /auth/oidc/external/token with authorization code, state, and PKCE verifier | chiama | router/router.go:137 | oidcHandler.ExternalTokenHandler |
| 4 | OIDC routes | OpenID Connect provider | authorization code exchange and userinfo lookup | chiama | api/oidc.go:455 | rp.CodeExchange[ |
| 5 | User | OIDC routes | user lookup by OIDC subject or username | legge | api/oidc.go:513 | a.DB.GetUserByOIDC(oidcID) |
| 6 | OIDC routes | Client | new client token for native app | scrive | api/oidc.go:608 | a.DB.CreateClient(client) |
| 7 | OIDC routes | Native client | Gotify client token and user profile | trasferisce | api/oidc.go:475 | model.OIDCExternalTokenResponse |

### Session elevation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Account user, Clients, Authentication middleware, Client routes, OIDC elevation confirmation, OIDC routes, OpenID Connect provider, User, Client |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Clients | Elevate with Password or Elevate via OIDC controls |
| controllo dell'interfaccia | OIDC elevation confirmation | Continue to IDP button on confirmation page |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Client | client elevated_until extended in database |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Clients | password or OIDC elevation request | attiva | ui/src/common/ElevationForm.tsx:25 | elevateStore.localElevate( |
| 2 | Clients | Authentication middleware | POST /client/:id/elevate with Basic password credentials | chiama | ui/src/ElevateStore.ts:36 | /elevate |
| 3 | User | Authentication middleware | user password verification | legge | auth/authentication.go:193 | a.DB.GetUserByName(name) |
| 4 | Authentication middleware | Client routes | verified elevated user context | chiama | router/router.go:258 | clientHandler.ElevateClient |
| 5 | Client routes | Client | updated elevated_until timestamp | scrive | api/client.go:324 | UpdateClientElevatedUntil( |
| 6 | Clients | OIDC elevation confirmation | popup opening GET /auth/oidc/elevate with client ID and duration | chiama | ui/src/ElevateStore.ts:58 | window.open(url, 'gotify-oidc-elevate' |
| 7 | OIDC elevation confirmation | OIDC routes | confirmed elevation start via GET or POST /auth/oidc/elevate | chiama | api/oidc.go:246 | a.startElevation(ctx, &elevate) |
| 8 | OIDC routes | OpenID Connect provider | OIDC re-authentication redirect | chiama | api/oidc.go:256 | rp.AuthURLHandler( |
| 9 | OpenID Connect provider | OIDC routes | OIDC callback with code and elevation state | chiama | api/oidc.go:308 | a.handleElevationCallback( |
| 10 | OIDC routes | Client | updated elevated_until timestamp after OIDC verification | scrive | api/oidc.go:338 | UpdateClientElevatedUntil( |

### Password change

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Account user, Settings, Authentication middleware, User routes, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | Change password submit button on #/settings |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | user password hash updated in database |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Settings | new password in Settings form | attiva | ui/src/user/Settings.tsx:65 | currentUser.changePassword(pass) |
| 2 | Settings | Authentication middleware | POST /current/user/password with elevated session | chiama | ui/src/CurrentUser.ts:133 | 'current/user/password' |
| 3 | Authentication middleware | User routes | elevated client context | chiama | router/router.go:262 | userHandler.ChangePassword |
| 4 | User | User routes | current user record | legge | api/user.go:394 | a.DB.GetUserByID(auth.GetUserID(ctx)) |
| 5 | User routes | User | re-hashed bcrypt password | scrive | api/user.go:404 | a.DB.UpdateUser(user) |

### Notification push and real-time delivery

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Message sender, Authentication middleware, Application, Message routes, Message, WebSocket stream, Messages, Browser, Account user |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Message routes | POST /message |
| rotta | WebSocket stream | GET /stream WebSocket subscription |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Message | message saved in database |
| shown value | Messages | message prepended to live feed |
| shown value | Browser | browser notification and sound emitted for priority >= 4 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Message sender | Authentication middleware | POST /message with application or client token and message payload | chiama | router/router.go:211 | POST("/message" |
| 2 | Application | Authentication middleware | application lookup and last_used check | legge | auth/authentication.go:270 | a.DB.GetApplicationByToken(token) |
| 3 | Authentication middleware | Message routes | authenticated application or user context | chiama | router/router.go:211 | messageHandler.CreateMessage |
| 4 | Message routes | Message | new notification record with title, body, priority, and extras | scrive | api/message.go:405 | a.DB.CreateMessage(msgInternal) |
| 5 | Message routes | WebSocket stream | published message event for owning user ID | chiama | api/message.go:408 | a.Notifier.Notify(app.UserID |
| 6 | WebSocket stream | Messages | JSON message frame over GET /stream WebSocket | trasferisce | api/stream/stream.go:89 | case c.write <- msg: |
| 7 | Messages | Browser | desktop notification and notification.ogg audio alert | chiama | ui/src/reactions.ts:24 | Notifications.notifyNewMessage(message) |
| 8 | Browser | Account user | displayed message card, desktop notification, and chime | trasferisce | ui/src/snack/browserNotification.ts:26 | notify.show() |

### MCP tool notification push

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Message sender, Authentication middleware, Application, MCP endpoint, Message routes, Message, WebSocket stream |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | MCP endpoint | POST /mcp send_message tool call |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Message | message stored for the token's application |
| state change | WebSocket stream | connected clients notified |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Message sender | Authentication middleware | POST /mcp JSON-RPC send_message tool call with application token | chiama | router/router.go:215 | mcpHandler.Handle |
| 2 | Application | Authentication middleware | application token verification | legge | auth/authentication.go:270 | a.DB.GetApplicationByToken(token) |
| 3 | Authentication middleware | MCP endpoint | authenticated application context | chiama | api/mcp.go:51 | auth.GetApplication(ctx) |
| 4 | MCP endpoint | Message routes | normalized CreateMessage with Markdown, click URL, and image extras | chiama | api/mcp.go:86 | a.messages.createMessage(app, msg) |
| 5 | Message routes | Message | stored push message | scrive | api/message.go:405 | a.DB.CreateMessage(msgInternal) |
| 6 | Message routes | WebSocket stream | real-time message broadcast | chiama | api/message.go:408 | a.Notifier.Notify(app.UserID |

### Message browsing, sending, and deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Account user, Messages, Message routes, Message, WebSocket stream |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Messages | Messages feed load, Push Message dialog, and Delete controls |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Message | messages created or deleted in database |
| shown value | Messages | updated virtualized message feed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Messages | open feed, push message, or delete single/all messages | attiva | ui/src/message/Messages.tsx:56 | messagesStore.loadMore(appId) |
| 2 | Messages | Message routes | GET /message or /application/:id/message, POST /message, DELETE /message/* | chiama | ui/src/message/MessagesStore.ts:188 | 'message?since=' |
| 3 | Message | Message routes | paginated messages since cursor | legge | api/message.go:92 | GetMessagesByUserSince( |
| 4 | Message routes | Message | created or deleted messages | scrive | api/message.go:318 | a.DB.DeleteMessageByID(id) |
| 5 | Message routes | WebSocket stream | broadcast of messages pushed from UI | chiama | api/message.go:408 | a.Notifier.Notify(app.UserID |
| 6 | Message routes | Messages | paged message list | trasferisce | api/message.go:100 | func buildWithPaging( |

### Message action webhook invocation

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Account user, Messages, Action webhook endpoint |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Messages | Action button parsed from message extras client::action |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Action webhook endpoint | external HTTP action executed |
| shown value | Messages | success or failure snackbar shown to user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Messages | click on message action button | attiva | ui/src/message/MessageActions.tsx:76 | onClick={onClick} |
| 2 | Messages | Action webhook endpoint | browser fetch request with configured HTTP method, headers, and body | chiama | ui/src/message/MessageActions.tsx:31 | fetch(http.url, { |
| 3 | Action webhook endpoint | Messages | HTTP status displayed as snackbar feedback | trasferisce | ui/src/message/MessageActions.tsx:52 | if (response.ok) |

### Application lifecycle and icon uploads

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Account user, Applications, Application routes, Application, Uploaded images folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Applications | Applications screen CRUD, drag-reorder, token rotation, and image controls |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Application | application records updated in database |
| state change | Uploaded images folder | application icon files written or removed on disk |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Applications | create, edit, reorder, regenerate token, upload/delete image, or delete app | attiva | ui/src/application/Applications.tsx:175 | fOnSubmit={appStore.create} |
| 2 | Applications | Application routes | REST requests to /application, /application/:id, /security, and /image | chiama | ui/src/application/AppStore.ts:102 | `${config.get('url')}application` |
| 3 | Application | Application routes | user's application list and ownership check | legge | api/application.go:148 | a.DB.GetApplicationsByUser(userID) |
| 4 | Application routes | Application | created, updated, reordered, token-rotated, or deleted application row | scrive | api/application.go:112 | a.DB.CreateApplication(&app) |
| 5 | Application routes | Uploaded images folder | validated image file written or old icon deleted on disk | scrive | api/application.go:571 | out, err := os.Create(dst) |
| 6 | Uploaded images folder | Application routes | icon file served on GET /image/*filepath | legge | router/router.go:144 | g.StaticFS("/image" |
| 7 | Application routes | Applications | icon image fetched by the screen's img tag from GET /image | trasferisce | ui/src/application/Applications.tsx:274 | src={config.get('url') + app.image} |

### Client token lifecycle

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Account user, Clients, Client routes, Client, WebSocket stream |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Clients | Clients screen create, edit, elevate, and delete controls |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Client | client rows updated in database |
| state change | WebSocket stream | deleted client's WebSocket streams closed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Clients | create, rename, configure inactivity expiry, elevate, or delete client | attiva | ui/src/client/Clients.tsx:95 | fOnSubmit={clientStore.create} |
| 2 | Clients | Client routes | REST requests to /client and /client/:id | chiama | ui/src/client/ClientStore.ts:41 | `${config.get('url')}client` |
| 3 | Client | Client routes | user's client list | legge | api/client.go:198 | a.DB.GetClientsByUser(userID) |
| 4 | Client routes | Client | created, updated, elevated, or deleted client token | scrive | api/client.go:164 | a.DB.CreateClient(&client) |
| 5 | Client routes | WebSocket stream | disconnect notice when a client token is deleted | chiama | api/client.go:260 | a.NotifyDeleted(client.UserID, client.Token) |
| 6 | Client routes | Clients | updated client list and newly created token | trasferisce | ui/src/client/ClientStore.ts:14 | `${config.get('url')}client` |

### Plugin configuration and webhook dispatch

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | Account user, Plugins, Plugin runtime and routes, Plugin config, Message, WebSocket stream |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Plugins | Plugin toggle switch and YAML config Save button |
| rotta | Plugin runtime and routes | Custom plugin webhook under /plugin/:id/custom/:token/* |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Plugin config | plugin enabled status, config, or storage updated |
| state change | Message | plugin messages persisted |
| state change | WebSocket stream | plugin messages delivered to connected clients |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Plugins | toggle plugin enabled state or save YAML configuration | attiva | ui/src/plugin/PluginDetailView.tsx:52 | pluginStore.changeConfig(pluginID, newConfig) |
| 2 | Plugins | Plugin runtime and routes | GET/POST /plugin/:id/config, /display, /enable, /disable | chiama | ui/src/plugin/PluginStore.ts:36 | `${config.get('url')}plugin/${id}/config` |
| 3 | Plugin config | Plugin runtime and routes | plugin state, YAML config, and opaque storage | legge | api/plugin.go:65 | c.DB.GetPluginConfByUser(userID) |
| 4 | Plugin runtime and routes | Plugin config | updated enabled state, YAML config, and plugin storage bytes | scrive | api/plugin.go:403 | c.DB.UpdatePluginConf(conf) |
| 5 | Plugin runtime and routes | Message | message emitted by a Messenger plugin on manager.messages channel | scrive | plugin/manager.go:80 | db.CreateMessage(internalMsg) |
| 6 | Plugin runtime and routes | WebSocket stream | real-time broadcast of plugin-generated message | chiama | plugin/manager.go:82 | notifier.Notify(message.UserID |

### Theme preference persistence

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Account user, Settings, UI layout and state, Theme preference |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | Theme selector on #/settings |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Theme preference | gotify-theme updated in browser localStorage |
| shown value | UI layout and state | MUI palette switches immediately |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Settings | selection of system, light, or dark theme | attiva | ui/src/user/Settings.tsx:39 | setTheme(e.target.value) |
| 2 | Settings | UI layout and state | new theme key passed to setTheme callback | chiama | ui/src/layout/Layout.tsx:146 | setTheme={setTheme} |
| 3 | UI layout and state | Theme preference | theme key written to localStorage | scrive | ui/src/layout/Layout.tsx:82 | localStorage.setItem(localStorageThemeKey, next) |
| 4 | Theme preference | UI layout and state | stored theme key restored on page load | legge | ui/src/layout/Layout.tsx:63 | window.localStorage.getItem(localStorageThemeKey) |

### Admin user administration

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Users, Authentication middleware, User routes, User, WebSocket stream, Plugin runtime and routes, Plugin config |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Users | Users screen create, edit, and delete dialogs |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | user records added, modified, or deleted |
| state change | WebSocket stream | deleted user's WebSockets disconnected |
| state change | Plugin config | per-user plugin configs initialized or disabled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Users | create, edit, or delete user request | attiva | ui/src/user/Users.tsx:91 | fOnSubmit={userStore.create} |
| 2 | Users | Authentication middleware | GET/POST/DELETE /user and /user/:id with elevated admin session | chiama | ui/src/user/UserStore.ts:24 | `${config.get('url')}user` |
| 3 | Authentication middleware | User routes | verified elevated admin context | chiama | router/router.go:267 | authentication.RequireAdmin |
| 4 | User | User routes | user list and last-admin safeguard count | legge | api/user.go:335 | a.DB.CountUser(&model.User{Admin: true}) |
| 5 | User routes | User | created, updated, or deleted user record | scrive | api/user.go:347 | a.DB.DeleteUserByID(id) |
| 6 | User routes | WebSocket stream | close all active streams of deleted user | chiama | router/router.go:125 | OnUserDeleted(streamHandler.NotifyDeletedUser) |
| 7 | User routes | Plugin runtime and routes | initialize plugins on user creation or disable/remove on deletion | chiama | router/router.go:126 | OnUserDeleted(pluginManager.RemoveUser) |
| 8 | Plugin runtime and routes | Plugin config | plugin instances initialized or torn down | scrive | plugin/manager.go:424 | m.db.CreatePluginConf(pluginConf) |

### Swagger API documentation loading

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Developer, Swagger UI, Cloudflare cdnjs, Health and API spec |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Swagger UI | GET /docs |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Swagger UI | interactive REST API documentation rendered in browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Swagger UI | GET /docs in browser | attiva | router/router.go:146 | g.GET("/docs", docs.UI) |
| 2 | Swagger UI | Cloudflare cdnjs | Swagger UI 5.29.1 CSS and JS bundles | usa | docs/ui.go:39 | cdnjs.cloudflare.com/ajax/libs/swagger-ui/5.29.1/swagger-ui-bundle.js |
| 3 | Swagger UI | Health and API spec | GET /swagger?base= for embedded Swagger 2.0 JSON | chiama | docs/ui.go:50 | url: "swagger?base=" |

### Let's Encrypt TLS certificate provisioning

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo, tecnico |
| nodes | Server core and CLI, Let's Encrypt, TLS certificates cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Server core and CLI | gotify serve with GOTIFY_SERVER_SSL_ENABLED=true and GOTIFY_SERVER_SSL_LETSENCRYPT_ENABLED=true |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | TLS certificates cache | TLS certificates stored in data/certs |
| state change | Server core and CLI | HTTPS listener serves ACME-managed TLS |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Server core and CLI | Let's Encrypt | ACME directory lookup and certificate challenges | chiama | runner/runner.go:142 | acmeClient := &acme.Client{ |
| 2 | Server core and CLI | TLS certificates cache | issued TLS certificates cached on disk | scrive | runner/runner.go:155 | autocert.DirCache( |
| 3 | TLS certificates cache | Server core and CLI | cached certificates loaded for TLS listener | legge | runner/runner.go:158 | certManager.TLSConfig() |

### Server startup and initialization

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Developer, Server core and CLI, Server env file, Database, SQLite database file, User, Plugins folder, Plugin runtime and routes, OIDC routes, OpenID Connect provider, Uploaded images folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Server core and CLI | gotify serve |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Database | schema auto-migrated and initial admin seeded |
| state change | Plugin runtime and routes | plugins loaded and initialized for every user |
| state change | Server core and CLI | HTTP (and optional HTTPS) server listening |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Server core and CLI | gotify serve command | attiva | app.go:53 | case "serve", "": |
| 2 | Server env file | Server core and CLI | GOTIFY_* environment settings | legge | config/file.go:38 | godotenv.Load(file) |
| 3 | Server core and CLI | Uploaded images folder | ensure image directory exists | scrive | app.go:104 | os.MkdirAll(conf.UploadedImagesDir |
| 4 | Server core and CLI | Plugins folder | ensure plugins directory exists | scrive | app.go:99 | os.MkdirAll(conf.PluginsDir |
| 5 | Server core and CLI | Database | open database connection and auto-migrate schema | chiama | app.go:109 | database.New( |
| 6 | Database | SQLite database file | SQLite file creation and schema migration (default dialect) | scrive | database/database.go:58 | sqlite.Open(connection) |
| 7 | Database | User | seed initial admin user when table is empty and local auth is enabled | scrive | database/database.go:101 | db.Create(&model.User{Name: defaultUser |
| 8 | Server core and CLI | Plugin runtime and routes | initialize plugin manager | chiama | router/router.go:115 | plugin.NewManager( |
| 9 | Plugins folder | Plugin runtime and routes | shared-library plugin files loaded via plugin.Open | legge | plugin/manager.go:233 | plugin.Open(pluginPath) |
| 10 | Server core and CLI | OIDC routes | initialize OIDC relying party when GOTIFY_OIDC_ENABLED is true | chiama | router/router.go:132 | api.NewOIDC(conf, db, userChangeNotifier) |
| 11 | OIDC routes | OpenID Connect provider | OIDC discovery document fetch | chiama | api/oidc.go:63 | rp.NewRelyingPartyOIDC( |

### Periodic expired client cleanup

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Expired client cleanup, WebSocket stream, Client |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Expired client cleanup | 5-minute time.NewTicker goroutine started in router.Create |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Client | active tokens renewed and expired tokens deleted |
| state change | WebSocket stream | expired clients disconnected |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | WebSocket stream | Expired client cleanup | tokens of currently connected WebSocket clients | legge | router/router.go:80 | CollectConnectedClientTokens() |
| 2 | Expired client cleanup | Client | refreshed last_used and expires_at for active tokens and deletion of expired clients | scrive | router/router.go:85 | db.CleanupExpiredClients(now) |
| 3 | Expired client cleanup | WebSocket stream | disconnect signal for each expired client | chiama | router/router.go:87 | streamHandler.NotifyDeletedClient(c.UserID, c.Token) |

### Health check probe

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Docker engine, Health and API spec, Database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Health and API spec | GET /health and HEAD /health |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Health and API spec | 200 or 500 JSON health payload |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Docker engine | Health and API spec | HEALTHCHECK curl GET /health every 30 seconds | chiama | docker/Dockerfile:72 | http://localhost:$GOTIFY_SERVER_PORT/health |
| 2 | Database | Health and API spec | SQL connection ping result | legge | api/health.go:35 | a.DB.Ping() |
| 3 | Health and API spec | Docker engine | JSON health and database status (200 green or 500 orange/red) | trasferisce | api/health.go:42 | model.Health{ |

### Legacy YAML config migration

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Developer, Server core and CLI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Server core and CLI | gotify migrate-config <file.yml> |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Server core and CLI | migrated env file written to stdout |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Server core and CLI | gotify migrate-config <file.yml> | attiva | app.go:65 | case "migrate-config": |
| 2 | Server core and CLI | Developer | converted GOTIFY_* dotenv text printed to stdout | trasferisce | app.go:71 | fmt.Fprintln(stdout, content) |

### CI test, build, and release pipeline

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, CI and release workflow, Web UI, Gotify server, End-to-end UI tests, Dex, Codecov, Docker Hub, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI and release workflow | push or pull_request in .github/workflows/build.yml |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Codecov | coverage report uploaded |
| state change | Docker Hub | multi-arch Docker images published on tags and master |
| state change | GitHub | GHCR images and release zip artifacts published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | CI and release workflow | push or pull_request trigger | attiva | .github/workflows/build.yml:2 | on: [push, pull_request] |
| 2 | CI and release workflow | Web UI | yarn install and make build-js producing ui/build for go:embed | chiama | .github/workflows/build.yml:21 | make build-js |
| 3 | CI and release workflow | Gotify server | golangci-lint, Go race/coverage tests, Swagger check, and cross-arch binaries | chiama | .github/workflows/build.yml:29 | make test |
| 4 | CI and release workflow | End-to-end UI tests | Vitest + Puppeteer run against compiled gotify binary | chiama | Makefile:28 | GOTIFY_EXE=../removeme/gotify yarn test |
| 5 | End-to-end UI tests | Dex | Docker container spawned for OIDC browser tests | chiama | ui/src/tests/dex.ts:74 | spawn('docker' |
| 6 | CI and release workflow | Codecov | Go coverage.txt upload | scrive | .github/workflows/build.yml:31 | codecov/codecov-action@v7 |
| 7 | CI and release workflow | Docker Hub | multi-arch gotify/server container image push | scrive | .github/workflows/build.yml:64 | make DOCKER_BUILD_PUSH=true build-docker |
| 8 | CI and release workflow | GitHub | multi-arch ghcr.io image push and release zip archives | scrive | .github/workflows/build.yml:69 | svenstaro/upload-release-action@v2 |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | yes |
| amministrazione | yes |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| go-module | . | go.mod |
| npm-package | ui | ui/package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/gotify/server/v3 | module | app | web | yes | . | go | go.mod | go.sum | go, html, json, makefile, dockerfile, yaml, shell | `[{"tool": "go", "version": "1.26.10", "declared_in": "go.mod:88"}, {"tool": "go", "version": "1.27.4", "declared_in": "GO_VERSION:1"}]` | go, gin, gin-contrib-cors, gin-contrib-gzip, gorm, sqlite, postgresql, mysql, gorilla-websocket, zitadel-oidc, modelcontextprotocol-go-sdk, go-plugin, gotify-plugin-api, zerolog, godotenv, acme-autocert, go-swagger, go-embed, testify, golangci-lint, make, docker, docker-buildx | Gotify server: a Go and Gin push notification server with a REST API, a WebSocket stream, plugins and the embedded Web UI. |
| gotify-ui | module | app | web | yes | ui | yarn | ui/package.json | ui/yarn.lock | typescript, javascript, html, json | `[{"tool": "node", "version": "24", "declared_in": ".github/workflows/build.yml:19"}, {"tool": "node", "version": "24", "declared_in": "docker/Dockerfile:13"}]` | typescript, react, react-dom, vite, vitejs-plugin-react, babel-decorators, vitest, puppeteer, material-ui, emotion, tss-react, mobx, mobx-react-lite, react-router, axios, codemirror, react-markdown, remark-gfm, notistack, notifyjs, dnd-kit, fractional-indexing, react-virtuoso, zod, eslint, typescript-eslint, prettier, docker | React and Vite Web UI of Gotify that manages applications, clients, users, plugins and shows the messages. |

## 7. Edges between modules

| kind | from | to | declared_in | what | via |
| --- | --- | --- | --- | --- | --- |
| embeds | github.com/gotify/server/v3 | gotify-ui | ui/serve.go:15 | go:embed of ui/build/* produced by the Vite build | embeds-build-output |
| http | gotify-ui | github.com/gotify/server/v3 | ui/vite.config.ts:48 | Vite dev server proxies API, image and auth paths to the Go server | dev-proxy |
| tests | gotify-ui | github.com/gotify/server/v3 | ui/src/tests/setup.ts:150 | end-to-end tests build app.go (or copy GOTIFY_EXE) and start it with serve | test-builds-binary |

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | database | database/database.go:58, go.mod:24, config/config.go:118 | sqlite | database/database.go::New |
|  | database | database/database.go:56, go.mod:23 | postgresql | database/database.go::New |
|  | database | database/database.go:54, go.mod:22 | mysql | database/database.go::New |
| OpenID Connect provider | autenticazione | api/oidc.go:63, config/config.go:195 |  | api/oidc.go::NewOIDC, api/oidc.go::OIDCAPI.LoginHandler, api/oidc.go::OIDCAPI.CallbackHandler, api/oidc.go::OIDCAPI.ExternalTokenHandler, api/oidc.go::OIDCAPI.startElevation |
|  | servizio o API | runner/runner.go:142, runner/runner.go:146 | lets-encrypt | runner/runner.go::Run |
|  | servizio o API | docs/ui.go:12, docs/ui.go:39 | cloudflare | docs/ui.go::UI |
|  | autenticazione | ui/src/tests/dex.ts:14, test/oidc/dex/docker-compose.yml:3 | dex | ui/src/tests/dex.ts::startDex, ui/src/tests/setup.ts::newTest |
|  | autenticazione | test/oidc/authelia/docker-compose.yml:4 | authelia | test/oidc/authelia/docker-compose.yml |
|  | servizio o API | .github/workflows/build.yml:2 | github.actions | .github/workflows/build.yml |
|  | servizio o API | .github/workflows/build.yml:31 | codecov | .github/workflows/build.yml |
|  | servizio o API | docker/Dockerfile:29, Makefile:6, Makefile:72, .github/workflows/build.yml:52 | docker-hub | Makefile, docker/Dockerfile, .github/workflows/build.yml |
|  | servizio o API | Makefile:76, .github/workflows/build.yml:59, .github/workflows/build.yml:69 | github | Makefile, .github/workflows/build.yml |
|  | servizio o API | renovate.json:2 | renovate | renovate.json |
| Message action endpoint | servizio o API | ui/src/message/MessageActions.tsx:31 |  | ui/src/message/MessageActions.tsx |
|  | servizio o API | docker/Dockerfile:72 | docker |  |

## 9. Entry points

### main

| module | what | symbol | at |
| --- | --- | --- | --- |
| github.com/gotify/server/v3 | gotify binary: serve (default), version, migrate-config | app.go::main | app.go:35 |

### route

| module | method | path | handler | at | auth | literal |
| --- | --- | --- | --- | --- | --- | --- |
| github.com/gotify/server/v3 | GET | / | ui/serve.go::Register | ui/serve.go:54 | none |  |
| github.com/gotify/server/v3 | GET | /index.html | ui/serve.go::Register | ui/serve.go:55 | none |  |
| github.com/gotify/server/v3 | GET | /manifest.json | ui/serve.go::Register | ui/serve.go:56 | none |  |
| github.com/gotify/server/v3 | GET | /static/*any | ui/serve.go::Register | ui/serve.go:62 | none |  |
| github.com/gotify/server/v3 | GET | /auth/oidc/login | api/oidc.go::OIDCAPI.LoginHandler | router/router.go:134 | none (only when GOTIFY_OIDC_ENABLED) | /login |
| github.com/gotify/server/v3 | GET | /auth/oidc/callback | api/oidc.go::OIDCAPI.CallbackHandler | router/router.go:135 | OIDC state and PKCE | /callback |
| github.com/gotify/server/v3 | POST | /auth/oidc/external/authorize | api/oidc.go::OIDCAPI.ExternalAuthorizeHandler | router/router.go:136 | none | /external/authorize |
| github.com/gotify/server/v3 | POST | /auth/oidc/external/token | api/oidc.go::OIDCAPI.ExternalTokenHandler | router/router.go:137 | OIDC state and PKCE verifier | /external/token |
| github.com/gotify/server/v3 | GET | /auth/oidc/elevate | api/oidc.go::OIDCAPI.ElevateHandler | router/router.go:138 | OptionalClientCookie | /elevate |
| github.com/gotify/server/v3 | POST | /auth/oidc/elevate | api/oidc.go::OIDCAPI.ElevateConfirmHandler | router/router.go:139 | OptionalClientCookie | /elevate |
| github.com/gotify/server/v3 | GET | /health | api/health.go::HealthAPI.Health | router/router.go:142 | none |  |
| github.com/gotify/server/v3 | HEAD | /health | api/health.go::HealthAPI.Health | router/router.go:142 | none |  |
| github.com/gotify/server/v3 | GET | /swagger | docs/swagger.go::Serve | router/router.go:143 | none |  |
| github.com/gotify/server/v3 | GET | /image/*filepath | router/router.go::onlyImageFS | router/router.go:144 | none |  |
| github.com/gotify/server/v3 | GET | /docs | docs/ui.go::UI | router/router.go:146 | none |  |
| github.com/gotify/server/v3 | GET | /plugin | api/plugin.go::PluginAPI.GetPlugins | router/router.go:157 | RequireClient |  |
| github.com/gotify/server/v3 | GET | /plugin/:id/config | api/plugin.go::PluginAPI.GetConfig | router/router.go:160 | RequireClient | /:id/config |
| github.com/gotify/server/v3 | POST | /plugin/:id/config | api/plugin.go::PluginAPI.UpdateConfig | router/router.go:161 | RequireClient | /:id/config |
| github.com/gotify/server/v3 | GET | /plugin/:id/display | api/plugin.go::PluginAPI.GetDisplay | router/router.go:162 | RequireClient | /:id/display |
| github.com/gotify/server/v3 | POST | /plugin/:id/enable | api/plugin.go::PluginAPI.EnablePlugin | router/router.go:163 | RequireClient | /:id/enable |
| github.com/gotify/server/v3 | POST | /plugin/:id/disable | api/plugin.go::PluginAPI.DisablePlugin | router/router.go:164 | RequireClient | /:id/disable |
| github.com/gotify/server/v3 | * | /plugin/:id/custom/:token/* | plugin/manager.go::Manager.initializeSingleUserPlugin | router/router.go:115 | plugin token in path, plugin enabled | /plugin/:id/custom/ |
| github.com/gotify/server/v3 | POST | /user | api/user.go::UserAPI.CreateUser | router/router.go:168 | OptionalAdmin (public only with GOTIFY_REGISTRATION) |  |
| github.com/gotify/server/v3 | POST | /auth/local/login | api/session.go::SessionAPI.Login | router/router.go:170 | Basic credentials |  |
| github.com/gotify/server/v3 | OPTIONS | /*any |  | router/router.go:172 | none (CORS preflight) |  |
| github.com/gotify/server/v3 | GET | /version | router/router.go::Create | router/router.go:185 | none | "version" |
| github.com/gotify/server/v3 | GET | /gotifyinfo | router/router.go::Create | router/router.go:200 | none | "gotifyinfo" |
| github.com/gotify/server/v3 | POST | /message | api/message.go::MessageAPI.CreateMessage | router/router.go:211 | RequireApplicationOrClient |  |
| github.com/gotify/server/v3 | GET | /mcp | api/mcp.go::MCPAPI.Handle | router/router.go:215 | RequireApplicationToken (only when GOTIFY_MCP_ENABLED) |  |
| github.com/gotify/server/v3 | POST | /mcp | api/mcp.go::MCPAPI.Handle | router/router.go:215 | RequireApplicationToken (only when GOTIFY_MCP_ENABLED) |  |
| github.com/gotify/server/v3 | DELETE | /mcp | api/mcp.go::MCPAPI.Handle | router/router.go:215 | RequireApplicationToken (only when GOTIFY_MCP_ENABLED) |  |
| github.com/gotify/server/v3 | GET | /application | api/application.go::ApplicationAPI.GetApplications | router/router.go:223 | RequireClient | GetApplications |
| github.com/gotify/server/v3 | POST | /application | api/application.go::ApplicationAPI.CreateApplication | router/router.go:224 | RequireClient | CreateApplication |
| github.com/gotify/server/v3 | POST | /application/:id/image | api/application.go::ApplicationAPI.UploadApplicationImage | router/router.go:225 | RequireClient | /:id/image |
| github.com/gotify/server/v3 | DELETE | /application/:id/image | api/application.go::ApplicationAPI.RemoveApplicationImage | router/router.go:226 | RequireClient | /:id/image |
| github.com/gotify/server/v3 | PUT | /application/:id | api/application.go::ApplicationAPI.UpdateApplication | router/router.go:227 | RequireClient | /:id |
| github.com/gotify/server/v3 | GET | /application/:id/message | api/message.go::MessageAPI.GetMessagesWithApplication | router/router.go:231 | RequireClient | GetMessagesWithApplication |
| github.com/gotify/server/v3 | DELETE | /application/:id/message | api/message.go::MessageAPI.DeleteMessageWithApplication | router/router.go:232 | RequireClient | DeleteMessageWithApplication |
| github.com/gotify/server/v3 | GET | /client | api/client.go::ClientAPI.GetClients | router/router.go:238 | RequireClient | GetClients |
| github.com/gotify/server/v3 | POST | /client | api/client.go::ClientAPI.CreateClient | router/router.go:239 | RequireClient | CreateClient |
| github.com/gotify/server/v3 | PUT | /client/:id | api/client.go::ClientAPI.UpdateClient | router/router.go:240 | RequireClient | /:id |
| github.com/gotify/server/v3 | GET | /message | api/message.go::MessageAPI.GetMessages | router/router.go:245 | RequireClient | GetMessages |
| github.com/gotify/server/v3 | DELETE | /message | api/message.go::MessageAPI.DeleteMessages | router/router.go:246 | RequireClient | DeleteMessages |
| github.com/gotify/server/v3 | DELETE | /message/:id | api/message.go::MessageAPI.DeleteMessage | router/router.go:247 | RequireClient | /:id |
| github.com/gotify/server/v3 | WS | /stream | api/stream/stream.go::API.Handle | router/router.go:250 | RequireClient |  |
| github.com/gotify/server/v3 | GET | /current/user | api/user.go::UserAPI.GetCurrentUser | router/router.go:251 | RequireClient | current/user |
| github.com/gotify/server/v3 | POST | /auth/logout | api/session.go::SessionAPI.Logout | router/router.go:252 | RequireClient |  |
| github.com/gotify/server/v3 | POST | /client/:id/elevate | api/client.go::ClientAPI.ElevateClient | router/router.go:258 | RequireElevatedClient |  |
| github.com/gotify/server/v3 | DELETE | /application/:id | api/application.go::ApplicationAPI.DeleteApplication | router/router.go:259 | RequireElevatedClient |  |
| github.com/gotify/server/v3 | PUT | /application/:id/security | api/application.go::ApplicationAPI.UpdateApplicationSecurity | router/router.go:260 | RequireElevatedClient |  |
| github.com/gotify/server/v3 | DELETE | /client/:id | api/client.go::ClientAPI.DeleteClient | router/router.go:261 | RequireElevatedClient |  |
| github.com/gotify/server/v3 | POST | /current/user/password | api/user.go::UserAPI.ChangePassword | router/router.go:262 | RequireElevatedClient |  |
| github.com/gotify/server/v3 | GET | /user | api/user.go::UserAPI.GetUsers | router/router.go:268 | RequireAdmin | GetUsers |
| github.com/gotify/server/v3 | DELETE | /user/:id | api/user.go::UserAPI.DeleteUserByID | router/router.go:269 | RequireAdmin | /:id |
| github.com/gotify/server/v3 | GET | /user/:id | api/user.go::UserAPI.GetUserByID | router/router.go:270 | RequireAdmin | /:id |
| github.com/gotify/server/v3 | POST | /user/:id | api/user.go::UserAPI.UpdateUserByID | router/router.go:271 | RequireAdmin | /:id |

### page

| module | template | route | at | rendered_by |
| --- | --- | --- | --- | --- |
| gotify-ui | ui/src/user/Login.tsx | #/login | ui/src/layout/Layout.tsx:126 |  |
| gotify-ui | ui/src/message/Messages.tsx | #/ | ui/src/layout/Layout.tsx:127 |  |
| gotify-ui | ui/src/message/Messages.tsx | #/messages/:id | ui/src/layout/Layout.tsx:129 |  |
| gotify-ui | ui/src/application/Applications.tsx | #/applications | ui/src/layout/Layout.tsx:133 |  |
| gotify-ui | ui/src/client/Clients.tsx | #/clients | ui/src/layout/Layout.tsx:136 |  |
| gotify-ui | ui/src/user/Users.tsx | #/users | ui/src/layout/Layout.tsx:138 |  |
| gotify-ui | ui/src/user/Settings.tsx | #/settings | ui/src/layout/Layout.tsx:142 |  |
| gotify-ui | ui/src/plugin/Plugins.tsx | #/plugins | ui/src/layout/Layout.tsx:150 |  |
| gotify-ui | ui/src/plugin/PluginDetailView.tsx | #/plugins/:id | ui/src/layout/Layout.tsx:152 |  |
| github.com/gotify/server/v3 | api/oidc_elevate.html | /auth/oidc/elevate | api/oidc.go:195 | api/oidc.go::OIDCAPI.ElevateHandler |
| github.com/gotify/server/v3 | docs/ui.go | /docs | docs/ui.go:71 | docs/ui.go::UI |

### scheduled

| module | what | symbol | at | schedule |
| --- | --- | --- | --- | --- |
| github.com/gotify/server/v3 | refresh last-used of streaming client tokens and delete expired clients | router/router.go::Create | router/router.go:78 | every 5 minutes (time.NewTicker) |

### plugin

| module | what | symbol | at |
| --- | --- | --- | --- |
| github.com/gotify/server/v3 | example Go plugin (-buildmode=plugin) sending a message on a cron schedule | plugin/example/clock/main.go::NewGotifyPluginInstance | plugin/example/clock/main.go:55 |
| github.com/gotify/server/v3 | example Go plugin with webhook, storage, configurer and displayer | plugin/example/echo/echo.go::NewGotifyPluginInstance | plugin/example/echo/echo.go:113 |
| github.com/gotify/server/v3 | minimal example Go plugin | plugin/example/minimal/main.go::NewGotifyPluginInstance | plugin/example/minimal/main.go:29 |

### test

| module | at | runner | scope |
| --- | --- | --- | --- |
| gotify-ui | ui/src/message/extras.test.ts | vitest | unit |
| gotify-ui | ui/src/tests/application.test.ts | vitest | ui |
| gotify-ui | ui/src/tests/client.test.ts | vitest | ui |
| gotify-ui | ui/src/tests/elevation.test.ts | vitest | ui |
| gotify-ui | ui/src/tests/message-actions.test.ts | vitest | ui |
| gotify-ui | ui/src/tests/message.test.ts | vitest | ui |
| gotify-ui | ui/src/tests/oidc.test.ts | vitest | ui |
| gotify-ui | ui/src/tests/plugin.test.ts | vitest | ui |
| gotify-ui | ui/src/tests/user.test.ts | vitest | ui |

## 10. Routes and their callers

| module | method | path | caller | handler |
| --- | --- | --- | --- | --- |
| github.com/gotify/server/v3 | POST | /auth/local/login | ui/src/CurrentUser.ts:60 | api/session.go::SessionAPI.Login |
| github.com/gotify/server/v3 | POST | /user | ui/src/CurrentUser.ts:27 | api/user.go::UserAPI.CreateUser |
| github.com/gotify/server/v3 | GET | /current/user | ui/src/CurrentUser.ts:86 | api/user.go::UserAPI.GetCurrentUser |
| github.com/gotify/server/v3 | POST | /auth/logout | ui/src/CurrentUser.ts:127 | api/session.go::SessionAPI.Logout |
| github.com/gotify/server/v3 | POST | /current/user/password | ui/src/CurrentUser.ts:133 | api/user.go::UserAPI.ChangePassword |
| github.com/gotify/server/v3 | GET | /auth/oidc/login | ui/src/user/Login.tsx:32 | api/oidc.go::OIDCAPI.LoginHandler |
| github.com/gotify/server/v3 | POST | /client/:id/elevate | ui/src/ElevateStore.ts:36 | api/client.go::ClientAPI.ElevateClient |
| github.com/gotify/server/v3 | GET | /auth/oidc/elevate | ui/src/ElevateStore.ts:53 | api/oidc.go::OIDCAPI.ElevateHandler |
| github.com/gotify/server/v3 | GET | /application | ui/src/application/AppStore.ts:19 | api/application.go::ApplicationAPI.GetApplications |
| github.com/gotify/server/v3 | POST | /application | ui/src/application/AppStore.ts:102 | api/application.go::ApplicationAPI.CreateApplication |
| github.com/gotify/server/v3 | PUT | /application/:id | ui/src/application/AppStore.ts:91 | api/application.go::ApplicationAPI.UpdateApplication |
| github.com/gotify/server/v3 | DELETE | /application/:id | ui/src/application/AppStore.ts:23 | api/application.go::ApplicationAPI.DeleteApplication |
| github.com/gotify/server/v3 | PUT | /application/:id/security | ui/src/application/AppStore.ts:40 | api/application.go::ApplicationAPI.UpdateApplicationSecurity |
| github.com/gotify/server/v3 | POST | /application/:id/image | ui/src/application/AppStore.ts:32 | api/application.go::ApplicationAPI.UploadApplicationImage |
| github.com/gotify/server/v3 | DELETE | /application/:id/image | ui/src/application/AppStore.ts:51 | api/application.go::ApplicationAPI.RemoveApplicationImage |
| github.com/gotify/server/v3 | GET | /image/*filepath | ui/src/application/Applications.tsx:274 | router/router.go::onlyImageFS |
| github.com/gotify/server/v3 | GET | /image/*filepath | ui/src/message/Message.tsx:236 | router/router.go::onlyImageFS |
| github.com/gotify/server/v3 | GET | /client | ui/src/client/ClientStore.ts:14 | api/client.go::ClientAPI.GetClients |
| github.com/gotify/server/v3 | POST | /client | ui/src/client/ClientStore.ts:41 | api/client.go::ClientAPI.CreateClient |
| github.com/gotify/server/v3 | PUT | /client/:id | ui/src/client/ClientStore.ts:28 | api/client.go::ClientAPI.UpdateClient |
| github.com/gotify/server/v3 | DELETE | /client/:id | ui/src/client/ClientStore.ts:18 | api/client.go::ClientAPI.DeleteClient |
| github.com/gotify/server/v3 | POST | /client/:id/elevate | ui/src/client/ClientStore.ts:58 | api/client.go::ClientAPI.ElevateClient |
| github.com/gotify/server/v3 | GET | /message | ui/src/message/MessagesStore.ts:188 | api/message.go::MessageAPI.GetMessages |
| github.com/gotify/server/v3 | GET | /application/:id/message | ui/src/message/MessagesStore.ts:191 | api/message.go::MessageAPI.GetMessagesWithApplication |
| github.com/gotify/server/v3 | POST | /message | ui/src/message/MessagesStore.ts:152 | api/message.go::MessageAPI.CreateMessage |
| github.com/gotify/server/v3 | DELETE | /message | ui/src/message/MessagesStore.ts:91 | api/message.go::MessageAPI.DeleteMessages |
| github.com/gotify/server/v3 | DELETE | /application/:id/message | ui/src/message/MessagesStore.ts:95 | api/message.go::MessageAPI.DeleteMessageWithApplication |
| github.com/gotify/server/v3 | DELETE | /message/:id | ui/src/message/MessagesStore.ts:129 | api/message.go::MessageAPI.DeleteMessage |
| github.com/gotify/server/v3 | WS | /stream | ui/src/message/WebSocketStore.ts:23 | api/stream/stream.go::API.Handle |
| github.com/gotify/server/v3 | GET | /plugin | ui/src/plugin/PluginStore.ts:22 | api/plugin.go::PluginAPI.GetPlugins |
| github.com/gotify/server/v3 | GET | /plugin/:id/config | ui/src/plugin/PluginStore.ts:16 | api/plugin.go::PluginAPI.GetConfig |
| github.com/gotify/server/v3 | POST | /plugin/:id/config | ui/src/plugin/PluginStore.ts:36 | api/plugin.go::PluginAPI.UpdateConfig |
| github.com/gotify/server/v3 | GET | /plugin/:id/display | ui/src/plugin/PluginStore.ts:19 | api/plugin.go::PluginAPI.GetDisplay |
| github.com/gotify/server/v3 | POST | /plugin/:id/enable | ui/src/plugin/PluginStore.ts:45 | api/plugin.go::PluginAPI.EnablePlugin |
| github.com/gotify/server/v3 | POST | /plugin/:id/disable | ui/src/plugin/PluginStore.ts:45 | api/plugin.go::PluginAPI.DisablePlugin |
| github.com/gotify/server/v3 | GET | /plugin/:id/custom/:token/* | ui/src/plugin/PluginDetailView.tsx:239 | plugin/manager.go::Manager.initializeSingleUserPlugin |
| github.com/gotify/server/v3 | GET | /user | ui/src/user/UserStore.ts:14 | api/user.go::UserAPI.GetUsers |
| github.com/gotify/server/v3 | POST | /user | ui/src/user/UserStore.ts:24 | api/user.go::UserAPI.CreateUser |
| github.com/gotify/server/v3 | POST | /user/:id | ui/src/user/UserStore.ts:31 | api/user.go::UserAPI.UpdateUserByID |
| github.com/gotify/server/v3 | DELETE | /user/:id | ui/src/user/UserStore.ts:18 | api/user.go::UserAPI.DeleteUserByID |
| github.com/gotify/server/v3 | GET | /swagger | docs/ui.go:50 | docs/swagger.go::Serve |
| github.com/gotify/server/v3 | GET | /health | docker/Dockerfile:72 | api/health.go::HealthAPI.Health |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| sqlite | GORM opens the SQLite file (default dialect sqlite3, data/gotify.db) | database/database.go:58 |
| postgresql | GORM opens PostgreSQL when GOTIFY_DATABASE_DIALECT=postgres | database/database.go:56 |
| mysql | GORM opens MySQL when GOTIFY_DATABASE_DIALECT=mysql | database/database.go:54 |
| OpenID Connect provider | relying party created from the issuer's discovery document | api/oidc.go:63 |
| OpenID Connect provider | browser redirect to the authorization endpoint with PKCE | api/oidc.go:160 |
| OpenID Connect provider | re-authentication redirect for session elevation | api/oidc.go:256 |
| OpenID Connect provider | authorization code exchange and userinfo on the browser callback | api/oidc.go:324 |
| OpenID Connect provider | authorization code exchange for native clients | api/oidc.go:455 |
| OpenID Connect provider | userinfo request for native clients | api/oidc.go:460 |
| lets-encrypt | ACME client for automatic TLS certificates | runner/runner.go:142 |
| cloudflare | Swagger UI stylesheet loaded by the browser from cdnjs | docs/ui.go:12 |
| cloudflare | Swagger UI bundle script loaded by the browser from cdnjs | docs/ui.go:39 |
| Message action endpoint | browser fetch to the URL a message's client::action extras name | ui/src/message/MessageActions.tsx:31 |
| dex | end-to-end tests start a Dex container as OIDC provider | ui/src/tests/dex.ts:74 |
| codecov | coverage upload | .github/workflows/build.yml:31 |
| docker-hub | registry login before pushing images | .github/workflows/build.yml:52 |
| github | ghcr.io registry login before pushing images | .github/workflows/build.yml:57 |
| docker-hub | docker buildx build --push of gotify/server and ghcr.io/gotify/server images | Makefile:67 |
| github | upload of release zip archives to the GitHub release | .github/workflows/build.yml:69 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| database/users | SQL table (GORM AutoMigrate) | model/user.go:6, database/database.go:90 | entità | database/database.go::New, api/user.go::UserAPI.CreateUser, api/user.go::UserAPI.UpdateUserByID, api/user.go::UserAPI.DeleteUserByID, api/user.go::UserAPI.ChangePassword, api/oidc.go::OIDCAPI.registerUser, api/oidc.go::OIDCAPI.linkExistingUser, api/oidc.go::OIDCAPI.resolveUser | auth/authentication.go::Auth.handleUser, auth/authentication.go::Auth.checkClientAdmin, api/session.go::SessionAPI.Login, api/user.go::UserAPI.GetUsers, api/user.go::UserAPI.GetCurrentUser, api/user.go::UserAPI.GetUserByID, api/oidc.go::OIDCAPI.resolveUser, plugin/manager.go::NewManager |
| database/applications | SQL table (GORM AutoMigrate) | model/application.go:10, database/database.go:90 | entità | api/application.go::ApplicationAPI.CreateApplication, api/application.go::ApplicationAPI.UpdateApplication, api/application.go::ApplicationAPI.UpdateApplicationSecurity, api/application.go::ApplicationAPI.UploadApplicationImage, api/application.go::ApplicationAPI.RemoveApplicationImage, api/application.go::ApplicationAPI.DeleteApplication, auth/authentication.go::Auth.handleApplication, plugin/manager.go::Manager.createInternalApplication, database/database.go::fillMissingSortKeys | auth/authentication.go::Auth.handleApplication, api/application.go::ApplicationAPI.GetApplications, api/message.go::MessageAPI.CreateMessage, api/message.go::MessageAPI.GetMessagesWithApplication, plugin/manager.go::Manager.initializeForUser |
| database/messages | SQL table (GORM AutoMigrate) | model/message.go:8, database/database.go:90 | entità | api/message.go::MessageAPI.CreateMessage, api/message.go::MessageAPI.DeleteMessages, api/message.go::MessageAPI.DeleteMessageWithApplication, api/message.go::MessageAPI.DeleteMessage, plugin/manager.go::NewManager | api/message.go::MessageAPI.GetMessages, api/message.go::MessageAPI.GetMessagesWithApplication, api/message.go::MessageAPI.DeleteMessage |
| database/clients | SQL table (GORM AutoMigrate) | model/client.go:10, database/database.go:90 | entità | api/session.go::SessionAPI.Login, api/session.go::SessionAPI.Logout, api/client.go::ClientAPI.CreateClient, api/client.go::ClientAPI.UpdateClient, api/client.go::ClientAPI.DeleteClient, api/client.go::ClientAPI.ElevateClient, api/oidc.go::OIDCAPI.createClient, api/oidc.go::OIDCAPI.handleElevationCallback, auth/authentication.go::Auth.handleClient, router/router.go::Create | auth/authentication.go::Auth.clientByToken, api/client.go::ClientAPI.GetClients, api/client.go::ClientAPI.UpdateClient, api/oidc.go::OIDCAPI.handleElevationCallback |
| database/plugin_confs | SQL table (GORM AutoMigrate) | model/pluginconf.go:6, database/database.go:90 | entità | plugin/manager.go::Manager.createPluginConf, plugin/manager.go::Manager.SetPluginEnabled, plugin/manager.go::Manager.initializeSingleUserPlugin, plugin/storagehandler.go::dbStorageHandler.Save, api/plugin.go::PluginAPI.UpdateConfig | api/plugin.go::PluginAPI.GetPlugins, api/plugin.go::PluginAPI.GetConfig, api/plugin.go::PluginAPI.GetDisplay, plugin/manager.go::Manager.initializeSingleUserPlugin, plugin/storagehandler.go::dbStorageHandler.Load |
| filesystem/uploaded-images | directory of application icons (GOTIFY_UPLOADEDIMAGESDIR, default data/images) | config/config.go:126, app.go:104 | filesystem | api/application.go::ApplicationAPI.UploadApplicationImage, api/application.go::ApplicationAPI.RemoveApplicationImage, api/application.go::ApplicationAPI.DeleteApplication | router/router.go::onlyImageFS |
| filesystem/plugins | directory of Go plugin shared libraries (GOTIFY_PLUGINSDIR, default data/plugins) | config/config.go:127, app.go:99 | filesystem | app.go::serve | plugin/manager.go::Manager.loadPlugins |
| filesystem/certs | autocert cache of Let's Encrypt certificates (GOTIFY_SERVER_SSL_LETSENCRYPT_CACHE, default data/certs) | config/config.go:109, runner/runner.go:155 | filesystem | runner/runner.go::Run | runner/runner.go::Run |
| browser/gotify-client-token | HttpOnly session cookie | auth/authentication.go:27, auth/cookie.go:12 | entità | api/session.go::SessionAPI.Login, api/session.go::SessionAPI.Logout, api/oidc.go::OIDCAPI.CallbackHandler | auth/authentication.go::Auth.tokenFromCookie |
| browser/localStorage/gotify-theme | browser localStorage key | ui/src/layout/Layout.tsx:47 | entità | ui/src/layout/Layout.tsx:82 | ui/src/layout/Layout.tsx:63 |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| config/file.go:15, gotify-server.env.example:4 | GOTIFY_CONFIG_FILE | config/file.go:15 |
| config/file.go:53 | XDG_CONFIG_HOME | config/file.go:53 |
| config/parse.go:16, gotify-server.env.example:27 | <NAME>_FILE | config/parse.go:16 |
| config/keys.go:4, gotify-server.env.example:33 | GOTIFY_LOGLEVEL | config/config.go:149 |
| config/keys.go:5, gotify-server.env.example:40 | GOTIFY_SERVER_KEEPALIVEPERIODSECONDS | config/config.go:151 |
| config/keys.go:6, gotify-server.env.example:49 | GOTIFY_SERVER_LISTENADDR | config/config.go:152 |
| config/keys.go:7, gotify-server.env.example:53, docker/Dockerfile:62 | GOTIFY_SERVER_PORT | config/config.go:153, ui/vite.config.ts:11 |
| config/keys.go:8, gotify-server.env.example:57 | GOTIFY_SERVER_SSL_ENABLED | config/config.go:155 |
| config/keys.go:9, gotify-server.env.example:61 | GOTIFY_SERVER_SSL_REDIRECTTOHTTPS | config/config.go:156 |
| config/keys.go:10, gotify-server.env.example:70 | GOTIFY_SERVER_SSL_LISTENADDR | config/config.go:157 |
| config/keys.go:11, gotify-server.env.example:74 | GOTIFY_SERVER_SSL_PORT | config/config.go:158 |
| config/keys.go:12, gotify-server.env.example:79 | GOTIFY_SERVER_SSL_CERTFILE | config/config.go:159 |
| config/keys.go:13, gotify-server.env.example:84 | GOTIFY_SERVER_SSL_CERTKEY | config/config.go:160 |
| config/keys.go:14, gotify-server.env.example:89 | GOTIFY_SERVER_SSL_LETSENCRYPT_ENABLED | config/config.go:162 |
| config/keys.go:15, gotify-server.env.example:93 | GOTIFY_SERVER_SSL_LETSENCRYPT_ACCEPTTOS | config/config.go:163 |
| config/keys.go:16, gotify-server.env.example:100 | GOTIFY_SERVER_SSL_LETSENCRYPT_CACHE | config/config.go:164 |
| config/keys.go:17, gotify-server.env.example:108 | GOTIFY_SERVER_SSL_LETSENCRYPT_DIRECTORYURL | config/config.go:165 |
| config/keys.go:18, gotify-server.env.example:115 | GOTIFY_SERVER_SSL_LETSENCRYPT_HOSTS | config/config.go:166 |
| config/keys.go:19, gotify-server.env.example:120 | GOTIFY_SERVER_RESPONSEHEADERS | config/config.go:168 |
| config/keys.go:20, gotify-server.env.example:163 | GOTIFY_SERVER_STREAM_PINGPERIODSECONDS | config/config.go:170 |
| config/keys.go:21, gotify-server.env.example:170 | GOTIFY_SERVER_STREAM_ALLOWEDORIGINS | config/config.go:171 |
| config/keys.go:22, gotify-server.env.example:147 | GOTIFY_SERVER_CORS_ALLOWORIGINS | config/config.go:173 |
| config/keys.go:23, gotify-server.env.example:152 | GOTIFY_SERVER_CORS_ALLOWMETHODS | config/config.go:174 |
| config/keys.go:24, gotify-server.env.example:157 | GOTIFY_SERVER_CORS_ALLOWHEADERS | config/config.go:175 |
| config/keys.go:25, gotify-server.env.example:128 | GOTIFY_SERVER_TRUSTEDPROXIES | config/config.go:177 |
| config/keys.go:26, gotify-server.env.example:134 | GOTIFY_SERVER_SECURECOOKIE | config/config.go:178 |
| config/keys.go:27, gotify-server.env.example:140 | GOTIFY_SERVER_MAX_BODY_BYTES | config/config.go:179 |
| config/keys.go:28, gotify-server.env.example:287 | GOTIFY_DATABASE_DIALECT | config/config.go:181 |
| config/keys.go:29, gotify-server.env.example:296 | GOTIFY_DATABASE_CONNECTION | config/config.go:182 |
| config/keys.go:30, gotify-server.env.example:303 | GOTIFY_DEFAULTUSER_NAME | config/config.go:184 |
| config/keys.go:31, gotify-server.env.example:310 | GOTIFY_DEFAULTUSER_PASS | config/config.go:185 |
| config/keys.go:32, gotify-server.env.example:314 | GOTIFY_PASSSTRENGTH | config/config.go:187 |
| config/keys.go:33, gotify-server.env.example:321 | GOTIFY_UPLOADEDIMAGESDIR | config/config.go:188 |
| config/keys.go:34, gotify-server.env.example:328 | GOTIFY_PLUGINSDIR | config/config.go:189 |
| config/keys.go:35, gotify-server.env.example:334 | GOTIFY_REGISTRATION | config/config.go:190 |
| config/keys.go:36, gotify-server.env.example:340 | GOTIFY_MCP_ENABLED | config/config.go:191 |
| config/keys.go:37, gotify-server.env.example:174 | GOTIFY_LOCALAUTH_ENABLED | config/config.go:192 |
| config/keys.go:38, gotify-server.env.example:182 | GOTIFY_OIDC_ENABLED | config/config.go:194 |
| config/keys.go:39, gotify-server.env.example:189 | GOTIFY_OIDC_ISSUER | config/config.go:195 |
| config/keys.go:40, gotify-server.env.example:194 | GOTIFY_OIDC_CLIENTID | config/config.go:196 |
| config/keys.go:41, gotify-server.env.example:199 | GOTIFY_OIDC_CLIENTSECRET | config/config.go:197 |
| config/keys.go:42, gotify-server.env.example:231 | GOTIFY_OIDC_USERNAMECLAIM | config/config.go:198 |
| config/keys.go:43, gotify-server.env.example:240 | GOTIFY_OIDC_GROUPS_CLAIM | config/config.go:199 |
| config/keys.go:44, gotify-server.env.example:248 | GOTIFY_OIDC_GROUPS_USER | config/config.go:200 |
| config/keys.go:45, gotify-server.env.example:255 | GOTIFY_OIDC_GROUPS_ADMIN | config/config.go:201 |
| config/keys.go:46, gotify-server.env.example:210 | GOTIFY_OIDC_REDIRECTURL | config/config.go:202 |
| config/keys.go:47, gotify-server.env.example:216 | GOTIFY_OIDC_AUTOREGISTER | config/config.go:203 |
| config/keys.go:48, gotify-server.env.example:224 | GOTIFY_OIDC_LINK_BY_USERNAME | config/config.go:204 |
| config/keys.go:49, gotify-server.env.example:259 | GOTIFY_OIDC_SCOPES | config/config.go:205 |
| config/keys.go:50, gotify-server.env.example:281 | GOTIFY_OIDC_IDP_NAME | config/config.go:206 |
| config/keys.go:51, gotify-server.env.example:266 | GOTIFY_OIDC_AUTO_REDIRECT | config/config.go:207 |
| config/keys.go:52, gotify-server.env.example:276 | GOTIFY_OIDC_PROMPT | config/config.go:208 |
| config/keys.go:53, gotify-server.env.example:347 | NOCOLOR | config/config.go:210, app.go:139 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | needs | in_daodan | targets | before | note | whole_system | runner | scope | shell | surface | port | env | configured_in | port_in | also_in | from_docs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | gotify-ui |  |  | ui | yarn | ci | dichiarato | .github/workflows/build.yml:20 | (cd ui && yarn) | Installs the Web UI dependencies with Yarn. | `{"files": [{"name": "ui/yarn.lock", "at": "ui/yarn.lock"}], "tools": [{"name": "node", "at": ".github/workflows/build.yml:17"}, {"name": "yarn", "at": ".github/workflows/build.yml:20"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/gotify/server/v3 |  |  | . | make, build-js | ci | dichiarato | .github/workflows/build.yml:21 | make build-js | Builds the Web UI into ui/build, which the Go binary embeds. | `{"tools": [{"name": "make", "at": ".github/workflows/build.yml:21"}, {"name": "node", "at": ".github/workflows/build.yml:17"}]}` | not measured | gotify-ui | `[{"root": "ui", "argv": ["yarn"], "declared_in": ".github/workflows/build.yml:20"}]` | Root Makefile target build-js runs (cd ui && yarn build) (Makefile:131); ui/serve.go:15 embeds ui/build/*, so every Go build and test needs it first. |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/gotify/server/v3 |  |  | . | go, mod, download | ci | dichiarato | .github/workflows/build.yml:27 | go mod download | Downloads the Go module dependencies. | `{"files": [{"name": "go.sum", "at": "go.sum"}], "tools": [{"name": "go", "at": ".github/workflows/build.yml:14"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/gotify/server/v3 |  |  | . | make, download-tools | ci | dichiarato | .github/workflows/build.yml:28 | make download-tools | Installs the pinned go-swagger tool used by the Swagger spec check. | `{"tools": [{"name": "go", "at": ".github/workflows/build.yml:14"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests |  |  |  | . | make, test | ci | dichiarato | .github/workflows/build.yml:29 | make test | Runs the Go race and coverage tests, then the Vitest and Puppeteer end-to-end tests of the Web UI against a freshly built gotify binary. | `{"tools": [{"name": "go", "at": ".github/workflows/build.yml:14"}, {"name": "node", "at": ".github/workflows/build.yml:17"}, {"name": "docker", "at": "ui/src/tests/dex.ts:74"}]}` | not measured | github.com/gotify/server/v3, gotify-ui | `[{"root": "ui", "argv": ["yarn"], "declared_in": ".github/workflows/build.yml:20"}, {"root": ".", "argv": ["make", "build-js"], "declared_in": ".github/workflows/build.yml:21"}, {"root": ".", "argv": ["go", "mod", "download"], "declared_in": ".github/workflows/build.yml:27"}, {"root": ".", "argv": ["make", "download-tools"], "declared_in": ".github/workflows/build.yml:28"}]` | make test = test-coverage (go test) + test-js (vitest); the OIDC end-to-end tests start a Dex container with docker. | yes | go test | integration |  |  |  |  |  |  |  |  |
| builds | github.com/gotify/server/v3 |  |  | . | make, build | ci | dichiarato | .github/workflows/build.yml:41 | make build | On a v* tag, cross-compiles release binaries for five Linux and two Windows targets inside gotify/build images. | `{"env": [{"name": "VERSION", "at": ".github/workflows/build.yml:35"}, {"name": "LD_FLAGS", "at": ".github/workflows/build.yml:38"}], "tools": [{"name": "docker", "at": "Makefile:8"}]}` | not measured |  | `[{"root": ".", "argv": ["export", "LD_FLAGS=\"-w -s -X main.Version=$VERSION -X main.BuildDate=$(date \"+%F-%T\") -X main.Commit=$(git rev-parse --verify HEAD) -X main.Mode=prod\""], "declared_in": ".github/workflows/build.yml:38"}]` |  |  |  |  | yes |  |  |  |  |  |  |  |
| tests |  |  |  | . | make, test | project | dichiarato | Makefile:12 | test: test-coverage test-js | Runs the Go coverage tests and the Web UI end-to-end tests. | `{"commands": [{"name": "make build-js", "at": "ui/serve.go:15"}]}` | not measured | github.com/gotify/server/v3, gotify-ui |  |  | yes | go test | integration |  |  |  |  |  |  |  |  |
| tests | github.com/gotify/server/v3 |  | Makefile:20 | . | go, test, --race, -coverprofile=coverage.txt, -covermode=atomic, -coverpkg=./..., ./... | project | dichiarato | Makefile:21 | go test --race -coverprofile=coverage.txt | Runs every Go test with the race detector and writes coverage.txt. | `{"commands": [{"name": "make build-js", "at": "ui/serve.go:15"}], "tools": [{"name": "go", "at": "GO_VERSION:1"}]}` | not measured |  |  | plugin tests (plugin/manager_test.go:54, plugin/compat/wrap_test.go:31) build example plugins with go build -buildmode=plugin, Linux and macOS only. |  | go test | unit |  |  |  |  |  |  |  |  |
| tests | github.com/gotify/server/v3 | Web UI |  | . | make, test-js | project | dichiarato | Makefile:26 | test-js: | Builds a production gotify binary, runs the Web UI end-to-end tests against it, then removes the binary. |  | not measured | gotify-ui |  |  |  | vitest | ui |  | web |  |  |  |  |  |  |
| builds | github.com/gotify/server/v3 |  | Makefile:26 | . | go, build, -ldflags="-s -w -X main.Mode=prod", -o, removeme/gotify, app.go | project | dichiarato | Makefile:27 | go build -ldflags="-s -w -X main.Mode=prod" -o removeme/gotify app.go | Builds the production-mode gotify binary used by the end-to-end tests. | `{"commands": [{"name": "make build-js", "at": "ui/serve.go:15"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | gotify-ui | Web UI | Makefile:26 | ui | yarn, test | project | dichiarato | Makefile:28 | CI=true GOTIFY_EXE=../removeme/gotify yarn test | Runs the Vitest suite headless: Puppeteer drives the Web UI of a gotify server started on a free port with an in-memory SQLite database. | `{"env": [{"name": "CI", "at": "Makefile:28"}, {"name": "GOTIFY_EXE", "at": "Makefile:28"}], "tools": [{"name": "docker", "at": "ui/src/tests/dex.ts:74"}, {"name": "go", "at": "ui/src/tests/setup.ts:134"}]}` | not measured |  | `[{"root": ".", "argv": ["go", "build", "-ldflags=\"-s -w -X main.Mode=prod\"", "-o", "removeme/gotify", "app.go"], "declared_in": "Makefile:27"}]` | The port is chosen at run time with get-port (ui/src/tests/setup.ts:45); the plugin tests build example plugins with go build -buildmode=plugin (ui/src/tests/setup.ts:134). |  | vitest | ui | yes | web |  | `{"CI": "true", "GOTIFY_EXE": "../removeme/gotify"}` |  |  |  |  |
| tests | gotify-ui | Web UI |  | ui | vitest, --disable-console-intercept, --no-file-parallelism | project | dichiarato | ui/package.json:43 | vitest --disable-console-intercept --no-file-parallelism | The test script: without GOTIFY_EXE the setup builds app.go itself, then Puppeteer drives a visible browser unless CI=true. | `{"commands": [{"name": "yarn", "at": ".github/workflows/build.yml:20"}], "tools": [{"name": "go", "at": "ui/src/tests/setup.ts:150"}, {"name": "docker", "at": "ui/src/tests/dex.ts:74"}]}` | not measured |  |  | ui/src/message/extras.test.ts is a plain unit test in the same run. |  | vitest | ui |  | web |  |  | ui/vitest.config.js:5 |  |  |  |
| starts | gotify-ui | Web UI |  | ui | vite | project | dichiarato | ui/package.json:40 | "start": "vite" | Starts the Vite dev server of the Web UI, proxying API, image, auth and WebSocket paths to a running gotify server. | `{"commands": [{"name": "yarn", "at": ".github/workflows/build.yml:20"}], "services": [{"name": "gotify server on GOTIFY_SERVER_PORT (default 80)", "at": "ui/vite.config.ts:11"}], "env": [{"name": "GOTIFY_SERVER_PORT", "at": "ui/vite.config.ts:11"}]}` | not measured |  |  | Vite reads ../gotify-server.env when present (ui/vite.config.ts:6); its own port is Vite's default, which no file names. |  |  |  |  | web |  |  | ui/vite.config.ts:44 |  |  |  |
| builds | gotify-ui |  |  | ui | tsc | project | dichiarato | ui/package.json:41 | "prebuild": "tsc" | Type-checks the Web UI; Yarn runs it automatically before the build script. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | gotify-ui |  |  | ui | vite, build | project | dichiarato | ui/package.json:42 | "build": "vite build" | Bundles the Web UI into ui/build with static assets under ui/build/static. | `{"commands": [{"name": "yarn", "at": ".github/workflows/build.yml:20"}]}` | not measured |  |  |  |  |  |  |  |  |  |  | ui/vite.config.ts:26 |  |  |  |
| builds | github.com/gotify/server/v3 |  |  | . | make, build-js | project | dichiarato | Makefile:130 | build-js: | Root Makefile wrapper that builds the Web UI. |  | not measured | gotify-ui |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | gotify-ui |  | Makefile:130 | ui | yarn, build | project | dichiarato | Makefile:131 | (cd ui && yarn build) | Runs the Web UI build script (tsc, then vite build). |  | not measured |  |  |  |  |  |  | yes |  |  |  |  |  |  |  |
| prepares | github.com/gotify/server/v3 |  | Makefile:38 | . | go, install, github.com/go-swagger/go-swagger/cmd/swagger@717e3cb29becaaf00e56953556c6d80f8a01b286 | project | dichiarato | Makefile:39 | go install github.com/go-swagger/go-swagger/cmd/swagger@ | Installs go-swagger at a pinned commit. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/gotify/server/v3 |  | Makefile:41 | . | swagger, generate, spec, --scan-models, -o, docs/spec.json | project | dichiarato | Makefile:42 | swagger generate spec --scan-models -o docs/spec.json | Regenerates the Swagger 2.0 spec docs/spec.json from the swagger annotations of the Go code. | `{"commands": [{"name": "make download-tools", "at": "Makefile:38"}]}` | not measured |  |  | Followed by sed -i rewriting uint64 to int64 (Makefile:43). |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/gotify/server/v3 |  | Makefile:127 | . | ${DOCKER_GO_BUILD}, -o, ${OUTPUT} | project | dichiarato | Makefile:128 | ${DOCKER_GO_BUILD} -o ${OUTPUT} | Builds the gotify binary with go build -mod=readonly -a -installsuffix cgo -ldflags "$LD_FLAGS" (Makefile:9); OUTPUT defaults to gotify-app. | `{"env": [{"name": "LD_FLAGS", "at": "Makefile:9"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/gotify/server/v3 |  |  | . | make, build | project | dichiarato | Makefile:154 | build: build-linux-arm-7 | Runs all seven cross-compilation targets. | `{"tools": [{"name": "docker", "at": "Makefile:8"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/gotify/server/v3 |  | Makefile:133 | . | ${DOCKER_RUN}, ${DOCKER_BUILD_IMAGE}:$(GO_VERSION)-linux-amd64, make, _build_within_docker, OUTPUT=${BUILD_DIR}/gotify-linux-amd64 | project | dichiarato | Makefile:134 | -linux-amd64 make _build_within_docker | Builds build/gotify-linux-amd64 inside the gotify/build image for linux-amd64. | `{"tools": [{"name": "docker", "at": "Makefile:8"}], "env": [{"name": "LD_FLAGS", "at": "Makefile:8"}]}` | not measured |  |  |  |  |  |  | yes |  |  |  |  |  |  |  |
| builds | github.com/gotify/server/v3 |  | Makefile:136 | . | ${DOCKER_RUN}, ${DOCKER_BUILD_IMAGE}:$(GO_VERSION)-linux-386, make, _build_within_docker, OUTPUT=${BUILD_DIR}/gotify-linux-386 | project | dichiarato | Makefile:137 | -linux-386 make _build_within_docker | Builds build/gotify-linux-386 inside the gotify/build image. | `{"tools": [{"name": "docker", "at": "Makefile:8"}]}` | not measured |  |  |  |  |  |  | yes |  |  |  |  |  |  |  |
| builds | github.com/gotify/server/v3 |  | Makefile:139 | . | ${DOCKER_RUN}, ${DOCKER_BUILD_IMAGE}:$(GO_VERSION)-linux-arm-7, make, _build_within_docker, OUTPUT=${BUILD_DIR}/gotify-linux-arm-7 | project | dichiarato | Makefile:140 | -linux-arm-7 make _build_within_docker | Builds build/gotify-linux-arm-7 inside the gotify/build image. | `{"tools": [{"name": "docker", "at": "Makefile:8"}]}` | not measured |  |  |  |  |  |  | yes |  |  |  |  |  |  |  |
| builds | github.com/gotify/server/v3 |  | Makefile:142 | . | ${DOCKER_RUN}, ${DOCKER_BUILD_IMAGE}:$(GO_VERSION)-linux-arm64, make, _build_within_docker, OUTPUT=${BUILD_DIR}/gotify-linux-arm64 | project | dichiarato | Makefile:143 | -linux-arm64 make _build_within_docker | Builds build/gotify-linux-arm64 inside the gotify/build image. | `{"tools": [{"name": "docker", "at": "Makefile:8"}]}` | not measured |  |  |  |  |  |  | yes |  |  |  |  |  |  |  |
| builds | github.com/gotify/server/v3 |  | Makefile:145 | . | ${DOCKER_RUN}, ${DOCKER_BUILD_IMAGE}:$(GO_VERSION)-linux-riscv64, make, _build_within_docker, OUTPUT=${BUILD_DIR}/gotify-linux-riscv64 | project | dichiarato | Makefile:146 | -linux-riscv64 make _build_within_docker | Builds build/gotify-linux-riscv64 inside the gotify/build image. | `{"tools": [{"name": "docker", "at": "Makefile:8"}]}` | not measured |  |  |  |  |  |  | yes |  |  |  |  |  |  |  |
| builds | github.com/gotify/server/v3 |  | Makefile:148 | . | ${DOCKER_RUN}, ${DOCKER_BUILD_IMAGE}:$(GO_VERSION)-windows-amd64, make, _build_within_docker, OUTPUT=${BUILD_DIR}/gotify-windows-amd64.exe | project | dichiarato | Makefile:149 | -windows-amd64 make _build_within_docker | Builds build/gotify-windows-amd64.exe inside the gotify/build image. | `{"tools": [{"name": "docker", "at": "Makefile:8"}]}` | not measured |  |  |  |  |  |  | yes |  |  |  |  |  |  |  |
| builds | github.com/gotify/server/v3 |  | Makefile:151 | . | ${DOCKER_RUN}, ${DOCKER_BUILD_IMAGE}:$(GO_VERSION)-windows-386, make, _build_within_docker, OUTPUT=${BUILD_DIR}/gotify-windows-386.exe | project | dichiarato | Makefile:152 | -windows-386 make _build_within_docker | Builds build/gotify-windows-386.exe inside the gotify/build image. | `{"tools": [{"name": "docker", "at": "Makefile:8"}]}` | not measured |  |  |  |  |  |  | yes |  |  |  |  |  |  |  |
| builds | github.com/gotify/server/v3 |  |  | . | make, build-docker | project | dichiarato | Makefile:124 | build-docker: build-docker-multiarch | Builds the multi-platform gotify/server container images from docker/Dockerfile with docker buildx (pushes only with DOCKER_BUILD_PUSH). | `{"env": [{"name": "VERSION", "at": "Makefile:18"}, {"name": "DOCKER_TEST_LEVEL", "at": "Makefile:10"}, {"name": "LD_FLAGS", "at": "Makefile:106"}], "tools": [{"name": "docker buildx", "at": "Makefile:67"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/gotify/server/v3 |  |  | . | make, build-docker-multiarch-master | project | dichiarato | Makefile:110 | build-docker-multiarch-master: | Builds the multi-platform images tagged master with version master-<short commit>. | `{"tools": [{"name": "docker buildx", "at": "Makefile:111"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | gotify-ui |  |  | ui | yarn, install | project | dichiarato | docker/Dockerfile:21 | (cd /src/gotify/ui && yarn install) | Installs the Web UI dependencies in the js-builder stage when BUILD_JS=1. | `{"env": [{"name": "BUILD_JS", "at": "docker/Dockerfile:20"}], "tools": [{"name": "node", "at": "docker/Dockerfile:13"}]}` | not measured |  |  |  |  |  |  | yes |  |  |  |  |  |  |  |
| builds | github.com/gotify/server/v3 |  |  | . | make, build-js | project | dichiarato | docker/Dockerfile:22 | (cd /src/gotify && make build-js) | Builds the Web UI in the js-builder stage when BUILD_JS=1; otherwise an empty ui/build is created. | `{"env": [{"name": "BUILD_JS", "at": "docker/Dockerfile:20"}]}` | not measured | gotify-ui | `[{"root": "ui", "argv": ["yarn", "install"], "declared_in": "docker/Dockerfile:21"}]` |  |  |  |  | yes |  |  |  |  |  |  |  |
| tests | github.com/gotify/server/v3 |  |  | . | go, test, -v, ./... | project | dichiarato | docker/Dockerfile:51 | go test -v ./... | Runs the Go tests inside the image build when RUN_TESTS=1 and the build platform is the target platform. | `{"env": [{"name": "RUN_TESTS", "at": "docker/Dockerfile:50"}]}` | not measured |  |  |  |  | go test | unit | yes |  |  |  |  |  |  |  |
| builds | github.com/gotify/server/v3 |  |  | . | make, OUTPUT=/target/app/gotify-app, _build_within_docker | project | dichiarato | docker/Dockerfile:53 | LD_FLAGS=${LD_FLAGS} make OUTPUT=/target/app/gotify-app _build_within_docker | Builds the gotify-app binary in the Go builder stage of the image. | `{"env": [{"name": "LD_FLAGS", "at": "docker/Dockerfile:35"}]}` | not measured |  |  |  |  |  |  | yes |  |  | `{"LD_FLAGS": "${LD_FLAGS}"}` |  |  |  |  |
| starts | github.com/gotify/server/v3 | Web UI |  | docker | ./gotify-app, serve | project | dichiarato | docker/Dockerfile:77 | ENTRYPOINT ["./gotify-app"] | Starts the gotify server in the container image: REST API, WebSocket stream and the embedded Web UI on port 80. | `{"env": [{"name": "GOTIFY_SERVER_PORT", "at": "docker/Dockerfile:62"}]}` | not measured |  |  | The data/ folder (SQLite database, images, plugins) is relative to /app; a HEALTHCHECK curls /health (docker/Dockerfile:72). |  |  |  |  | web | 80 |  |  | docker/Dockerfile:61 | docker/Dockerfile:78 |  |
| prepares | github.com/gotify/server/v3 |  |  | test/oidc/dex | docker-compose, up, -d | project | dichiarato | test/oidc/README.md:5 | docker-compose up -d | Starts a local Dex OpenID Connect provider for manual OIDC testing (docker-compose up -d, test/oidc/README.md:5). |  | not measured |  |  |  |  |  |  |  |  | 5556 |  | test/oidc/dex/docker-compose.yml:4 | test/oidc/dex/docker-compose.yml:7 |  | yes |
| prepares | github.com/gotify/server/v3 |  |  | test/oidc/authelia | docker-compose, up, -d | project | dichiarato | test/oidc/README.md:28 | do a `docker-compose up -d` | Starts a local Authelia OpenID Connect provider for manual OIDC testing; it needs a self-signed certificate first. | `{"files": [{"name": "test/oidc/authelia/config/cert", "at": "test/oidc/README.md:25"}]}` | not measured |  |  |  |  |  |  |  |  | 9091 |  | test/oidc/authelia/docker-compose.yml:2 | test/oidc/authelia/docker-compose.yml:10 |  | yes |
| starts | github.com/gotify/server/v3 | Web UI |  | . | go, run, . | convention | dichiarato | go.mod:1 | module github.com/gotify/server/v3 | Runs the gotify server from source; serve is the default command and the built Web UI under ui/build is embedded. |  | not measured |  | `[{"root": "ui", "argv": ["yarn"], "declared_in": ".github/workflows/build.yml:20"}, {"root": ".", "argv": ["make", "build-js"], "declared_in": "Makefile:130"}]` | Port 80 usually needs privileges; set GOTIFY_SERVER_PORT. |  |  |  |  | web | 80 |  |  | config/config.go:104 |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | whole_system | surface | port | before | needs | rests_on | in_daodan | port_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  | Web UI | ui | yarn, start | proposal | proposto | Development setup: the gotify server, then the Vite dev server of the Web UI with hot reload. | No file starts the parts together; the Vite dev server proxies the API to a gotify server on GOTIFY_SERVER_PORT, so the server starts first. | yes | web |  | `[{"root": "ui", "argv": ["yarn"], "declared_in": ".github/workflows/build.yml:20"}, {"root": ".", "argv": ["make", "build-js"], "declared_in": "Makefile:130"}, {"root": ".", "argv": ["go", "run", ".", "serve"], "declared_in": null, "rests_on": ["app.go:35", "app.go:53"]}]` | `{"services": [{"name": "gotify server started from source (go run . serve) on GOTIFY_SERVER_PORT", "at": "ui/vite.config.ts:11"}], "env": [{"name": "GOTIFY_SERVER_PORT", "at": "ui/vite.config.ts:11"}]}` | ui/package.json:40, ui/vite.config.ts:11, ui/vite.config.ts:46, app.go:53 | not measured |  |
| debug | github.com/gotify/server/v3 | Web UI | . | dlv, debug, ., --, serve | proposal | proposto | Starts the gotify server under the Delve debugger. | No debug configuration exists; Delve is the debugger convention for Go and debugs the same main package the proposed start runs. |  | web | 80 | `[{"root": "ui", "argv": ["yarn"], "declared_in": ".github/workflows/build.yml:20"}, {"root": ".", "argv": ["make", "build-js"], "declared_in": "Makefile:130"}]` |  | app.go:35, app.go:53, ui/serve.go:15 | not measured | config/config.go:104 |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GOTIFY_CONFIG_FILE | Path of the one env file to load; otherwise gotify-server.env, $XDG_CONFIG_HOME/gotify/gotify-server.env and /etc/gotify/server.env are tried. | no | github.com/gotify/server/v3 | starts | config/file.go:15 | no |  | `[{"where": "docs", "at": "gotify-server.env.example:4", "how": "empty"}]` |  |
| XDG_CONFIG_HOME | Base folder of the per-user config file; falls back to $HOME/.config. | no | github.com/gotify/server/v3 | starts | config/file.go:53 | no | config/file.go:57 |  |  |
| GOTIFY_LOGLEVEL | Minimum log level (trace to panic; default info). | no | github.com/gotify/server/v3 | starts | config/config.go:149 | no | config/config.go:102 | `[{"where": "template", "at": "gotify-server.env.example:33", "how": "literal"}]` |  |
| GOTIFY_SERVER_KEEPALIVEPERIODSECONDS | TCP keepalive interval of accepted connections (0 Go default, -1 off). | no | github.com/gotify/server/v3 | starts | config/config.go:151 | no |  | `[{"where": "template", "at": "gotify-server.env.example:40", "how": "literal"}]` |  |
| GOTIFY_SERVER_LISTENADDR | Address the HTTP server binds to, or unix:<path> for a Unix socket; empty listens on all interfaces. | no | github.com/gotify/server/v3 | starts | config/config.go:152 | no |  | `[{"where": "template", "at": "gotify-server.env.example:49", "how": "empty"}]` |  |
| GOTIFY_SERVER_PORT | HTTP port of the server (default 80); the Vite dev proxy targets the same port. | no | github.com/gotify/server/v3, gotify-ui | starts, tests | config/config.go:153, ui/vite.config.ts:11 | no | config/config.go:104 | `[{"where": "template", "at": "gotify-server.env.example:53", "how": "literal"}, {"where": "dockerfile", "at": "docker/Dockerfile:62", "how": "reference"}, {"where": "script", "at": "ui/src/tests/setup.ts:165", "how": "reference"}]` |  |
| GOTIFY_SERVER_SSL_ENABLED | Enables the HTTPS listener. | no | github.com/gotify/server/v3 | starts | config/config.go:155 | no |  | `[{"where": "template", "at": "gotify-server.env.example:57", "how": "literal"}]` | HTTPS listener |
| GOTIFY_SERVER_SSL_REDIRECTTOHTTPS | Redirects plain HTTP to HTTPS when SSL is enabled. | no | github.com/gotify/server/v3 | starts | config/config.go:156 | no | config/config.go:106 | `[{"where": "template", "at": "gotify-server.env.example:61", "how": "literal"}]` |  |
| GOTIFY_SERVER_SSL_LISTENADDR | Address the HTTPS server binds to. | no | github.com/gotify/server/v3 | starts | config/config.go:157 | no |  | `[{"where": "template", "at": "gotify-server.env.example:70", "how": "empty"}]` |  |
| GOTIFY_SERVER_SSL_PORT | HTTPS port (default 443). | no | github.com/gotify/server/v3 | starts | config/config.go:158 | no | config/config.go:107 | `[{"where": "template", "at": "gotify-server.env.example:74", "how": "literal"}]` |  |
| GOTIFY_SERVER_SSL_CERTFILE | Path of the TLS certificate. | no | github.com/gotify/server/v3 | starts | config/config.go:159 | no |  | `[{"where": "template", "at": "gotify-server.env.example:79", "how": "empty"}]` |  |
| GOTIFY_SERVER_SSL_CERTKEY | Path of the TLS private key file (a path, not the key). | no | github.com/gotify/server/v3 | starts | config/config.go:160 | no |  | `[{"where": "template", "at": "gotify-server.env.example:84", "how": "empty"}]` |  |
| GOTIFY_SERVER_SSL_LETSENCRYPT_ENABLED | Obtains the TLS certificate from Let's Encrypt. | no | github.com/gotify/server/v3 | starts | config/config.go:162 | no |  | `[{"where": "template", "at": "gotify-server.env.example:89", "how": "literal"}]` | automatic Let's Encrypt certificates |
| GOTIFY_SERVER_SSL_LETSENCRYPT_ACCEPTTOS | Accepts the Let's Encrypt terms of service. | no | github.com/gotify/server/v3 | starts | config/config.go:163 | no |  | `[{"where": "template", "at": "gotify-server.env.example:93", "how": "literal"}]` |  |
| GOTIFY_SERVER_SSL_LETSENCRYPT_CACHE | Folder for issued certificates and ACME account data (default data/certs). | no | github.com/gotify/server/v3 | starts | config/config.go:164 | no | config/config.go:109 | `[{"where": "template", "at": "gotify-server.env.example:100", "how": "literal"}]` |  |
| GOTIFY_SERVER_SSL_LETSENCRYPT_DIRECTORYURL | ACME directory URL override (empty is the Let's Encrypt production server). | no | github.com/gotify/server/v3 | starts | config/config.go:165 | no |  | `[{"where": "template", "at": "gotify-server.env.example:108", "how": "empty"}]` |  |
| GOTIFY_SERVER_SSL_LETSENCRYPT_HOSTS | Host names Let's Encrypt issues certificates for. | no | github.com/gotify/server/v3 | starts | config/config.go:166 | no |  | `[{"where": "template", "at": "gotify-server.env.example:115", "how": "empty"}]` |  |
| GOTIFY_SERVER_RESPONSEHEADERS | JSON map of extra headers added to every API response. | no | github.com/gotify/server/v3 | starts | config/config.go:168 | no |  | `[{"where": "template", "at": "gotify-server.env.example:120", "how": "empty"}]` |  |
| GOTIFY_SERVER_STREAM_PINGPERIODSECONDS | Interval of WebSocket ping frames (default 45 s). | no | github.com/gotify/server/v3 | starts | config/config.go:170 | no | config/config.go:113 | `[{"where": "template", "at": "gotify-server.env.example:163", "how": "literal"}]` |  |
| GOTIFY_SERVER_STREAM_ALLOWEDORIGINS | Regex origins allowed for cross-origin WebSocket upgrades. | no | github.com/gotify/server/v3 | starts | config/config.go:171 | no |  | `[{"where": "template", "at": "gotify-server.env.example:170", "how": "empty"}]` |  |
| GOTIFY_SERVER_CORS_ALLOWORIGINS | Regex origins allowed for CORS requests; any CORS_* value enables CORS handling. | no | github.com/gotify/server/v3 | starts | config/config.go:173 | no |  | `[{"where": "template", "at": "gotify-server.env.example:147", "how": "empty"}]` |  |
| GOTIFY_SERVER_CORS_ALLOWMETHODS | HTTP methods allowed in CORS requests. | no | github.com/gotify/server/v3 | starts | config/config.go:174 | no |  | `[{"where": "template", "at": "gotify-server.env.example:152", "how": "empty"}]` |  |
| GOTIFY_SERVER_CORS_ALLOWHEADERS | Request headers allowed in CORS requests. | no | github.com/gotify/server/v3 | starts | config/config.go:175 | no |  | `[{"where": "template", "at": "gotify-server.env.example:157", "how": "empty"}]` |  |
| GOTIFY_SERVER_TRUSTEDPROXIES | Proxy IPs or CIDRs whose X-Forwarded-For header is trusted. | no | github.com/gotify/server/v3 | starts | config/config.go:177 | no |  | `[{"where": "template", "at": "gotify-server.env.example:128", "how": "empty"}]` |  |
| GOTIFY_SERVER_SECURECOOKIE | Sets the Secure flag on the session cookie. | no | github.com/gotify/server/v3 | starts | config/config.go:178 | no |  | `[{"where": "template", "at": "gotify-server.env.example:134", "how": "literal"}]` |  |
| GOTIFY_SERVER_MAX_BODY_BYTES | Maximum request body size (default 10 MiB, 0 disables the limit). | no | github.com/gotify/server/v3 | starts | config/config.go:179 | no | config/config.go:115 | `[{"where": "template", "at": "gotify-server.env.example:140", "how": "literal"}]` |  |
| GOTIFY_DATABASE_DIALECT | Database driver: sqlite3 (default), mysql or postgres. | no | github.com/gotify/server/v3 | starts | config/config.go:181 | no | config/config.go:118 | `[{"where": "template", "at": "gotify-server.env.example:287", "how": "literal"}]` |  |
| GOTIFY_DATABASE_CONNECTION | Database connection string (default data/gotify.db); for MySQL and PostgreSQL it carries the password. | yes | github.com/gotify/server/v3 | starts, tests | config/config.go:182 | no | config/config.go:119 | `[{"where": "template", "at": "gotify-server.env.example:296", "how": "literal"}, {"where": "script", "at": "ui/src/tests/setup.ts:166", "how": "literal"}]` |  |
| GOTIFY_DEFAULTUSER_NAME | Name of the admin account created when the database has no user. | no | github.com/gotify/server/v3 | starts, tests | config/config.go:184 | no | config/config.go:122 | `[{"where": "template", "at": "gotify-server.env.example:303", "how": "literal"}]` |  |
| GOTIFY_DEFAULTUSER_PASS | Password of the initial admin account; the code writes a default. | yes | github.com/gotify/server/v3 | starts, tests | config/config.go:185 | no | config/config.go:123 | `[{"where": "template", "at": "gotify-server.env.example:310", "how": "literal"}]` |  |
| GOTIFY_PASSSTRENGTH | Bcrypt cost of password hashes (default 10). | no | github.com/gotify/server/v3 | starts | config/config.go:187 | no | config/config.go:125 | `[{"where": "template", "at": "gotify-server.env.example:314", "how": "literal"}]` |  |
| GOTIFY_UPLOADEDIMAGESDIR | Folder of uploaded application icons (default data/images). | no | github.com/gotify/server/v3 | starts | config/config.go:188 | no | config/config.go:126 | `[{"where": "template", "at": "gotify-server.env.example:321", "how": "literal"}]` |  |
| GOTIFY_PLUGINSDIR | Folder scanned for plugin shared libraries (default data/plugins; empty disables plugins). | no | github.com/gotify/server/v3 | starts, tests | config/config.go:189 | no | config/config.go:127 | `[{"where": "template", "at": "gotify-server.env.example:328", "how": "literal"}, {"where": "script", "at": "ui/src/tests/setup.ts:167", "how": "reference"}]` | plugins |
| GOTIFY_REGISTRATION | Lets unauthenticated users register accounts. | no | github.com/gotify/server/v3 | starts | config/config.go:190 | no |  | `[{"where": "template", "at": "gotify-server.env.example:334", "how": "literal"}]` | public self-registration |
| GOTIFY_MCP_ENABLED | Enables the Model Context Protocol endpoint /mcp (default true). | no | github.com/gotify/server/v3 | starts | config/config.go:191 | no | config/config.go:137 | `[{"where": "template", "at": "gotify-server.env.example:340", "how": "literal"}]` | MCP endpoint |
| GOTIFY_LOCALAUTH_ENABLED | Enables username and password login (default true); with it off OIDC must be on. | no | github.com/gotify/server/v3 | starts | config/config.go:192 | no | config/config.go:128 | `[{"where": "template", "at": "gotify-server.env.example:174", "how": "literal"}]` |  |
| GOTIFY_OIDC_ENABLED | Enables OpenID Connect single sign-on. | no | github.com/gotify/server/v3 | starts, tests | config/config.go:194 | no |  | `[{"where": "template", "at": "gotify-server.env.example:182", "how": "literal"}, {"where": "script", "at": "ui/src/tests/setup.ts:54", "how": "literal"}]` | OpenID Connect sign-in |
| GOTIFY_OIDC_ISSUER | Issuer URL of the identity provider, used for discovery. | no | github.com/gotify/server/v3 | starts, tests | config/config.go:195 | no |  | `[{"where": "template", "at": "gotify-server.env.example:189", "how": "empty"}, {"where": "script", "at": "ui/src/tests/setup.ts:55", "how": "reference"}]` | OpenID Connect sign-in |
| GOTIFY_OIDC_CLIENTID | Client ID registered at the identity provider. | no | github.com/gotify/server/v3 | starts, tests | config/config.go:196 | no |  | `[{"where": "template", "at": "gotify-server.env.example:194", "how": "empty"}, {"where": "script", "at": "ui/src/tests/setup.ts:56", "how": "literal"}]` | OpenID Connect sign-in |
| GOTIFY_OIDC_CLIENTSECRET | Client secret paired with the client ID. | yes | github.com/gotify/server/v3 | starts, tests | config/config.go:197 | no |  | `[{"where": "template", "at": "gotify-server.env.example:199", "how": "empty"}, {"where": "script", "at": "ui/src/tests/setup.ts:57", "how": "literal"}, {"where": "docs", "at": "test/oidc/README.md:12", "how": "literal"}]` | OpenID Connect sign-in |
| GOTIFY_OIDC_USERNAMECLAIM | Claim used as the local username (default preferred_username). | no | github.com/gotify/server/v3 | starts | config/config.go:198 | no | config/config.go:130 | `[{"where": "template", "at": "gotify-server.env.example:231", "how": "literal"}]` |  |
| GOTIFY_OIDC_GROUPS_CLAIM | Claim holding group memberships; when set, admin rights follow the provider. | no | github.com/gotify/server/v3 | starts | config/config.go:199 | no |  | `[{"where": "template", "at": "gotify-server.env.example:240", "how": "empty"}]` | group-based roles |
| GOTIFY_OIDC_GROUPS_USER | Groups allowed to sign in as users. | no | github.com/gotify/server/v3 | starts | config/config.go:200 | no |  | `[{"where": "template", "at": "gotify-server.env.example:248", "how": "empty"}]` |  |
| GOTIFY_OIDC_GROUPS_ADMIN | Groups whose members become admins. | no | github.com/gotify/server/v3 | starts | config/config.go:201 | no |  | `[{"where": "template", "at": "gotify-server.env.example:255", "how": "empty"}]` |  |
| GOTIFY_OIDC_REDIRECTURL | Callback URL ending in /auth/oidc/callback registered at the provider. | no | github.com/gotify/server/v3 | starts, tests | config/config.go:202 | no |  | `[{"where": "template", "at": "gotify-server.env.example:210", "how": "empty"}, {"where": "script", "at": "ui/src/tests/setup.ts:58", "how": "reference"}]` | OpenID Connect sign-in |
| GOTIFY_OIDC_AUTOREGISTER | Creates a local user on first OIDC sign-in (default true). | no | github.com/gotify/server/v3 | starts, tests | config/config.go:203 | no | config/config.go:131 | `[{"where": "template", "at": "gotify-server.env.example:216", "how": "literal"}, {"where": "script", "at": "ui/src/tests/setup.ts:59", "how": "reference"}]` |  |
| GOTIFY_OIDC_LINK_BY_USERNAME | Binds an OIDC identity to an existing local user of the same name. | no | github.com/gotify/server/v3 | starts, tests | config/config.go:204 | no |  | `[{"where": "template", "at": "gotify-server.env.example:224", "how": "literal"}, {"where": "script", "at": "ui/src/tests/setup.ts:60", "how": "reference"}]` |  |
| GOTIFY_OIDC_SCOPES | Scopes requested from the provider (default openid, profile, email). | no | github.com/gotify/server/v3 | starts | config/config.go:205 | no | config/config.go:132 | `[{"where": "template", "at": "gotify-server.env.example:259", "how": "literal"}]` |  |
| GOTIFY_OIDC_IDP_NAME | Provider name shown on the login button (default OIDC). | no | github.com/gotify/server/v3 | starts | config/config.go:206 | no | config/config.go:133 | `[{"where": "template", "at": "gotify-server.env.example:281", "how": "literal"}]` |  |
| GOTIFY_OIDC_AUTO_REDIRECT | Redirects to the provider instead of showing the login page. | no | github.com/gotify/server/v3 | starts | config/config.go:207 | no |  | `[{"where": "template", "at": "gotify-server.env.example:266", "how": "literal"}]` |  |
| GOTIFY_OIDC_PROMPT | Value of the prompt parameter sent to the provider (default login). | no | github.com/gotify/server/v3 | starts | config/config.go:208 | no | config/config.go:134 | `[{"where": "template", "at": "gotify-server.env.example:276", "how": "literal"}]` |  |
| NOCOLOR | Set to 1 to disable colored log output. | no | github.com/gotify/server/v3 | starts | config/config.go:210, app.go:139 | no |  | `[{"where": "template", "at": "gotify-server.env.example:347", "how": "empty"}]` |  |
| GOTIFY_EXE | Prebuilt gotify binary the end-to-end tests copy instead of building app.go. | no | gotify-ui | tests | ui/src/tests/setup.ts:139 | no |  | `[{"where": "script", "at": "Makefile:28", "how": "literal"}]` |  |
| CI | When true, Puppeteer runs headless and test timeouts are 60 s instead of 30 s. | no | gotify-ui | tests | ui/src/tests/setup.ts:73, ui/vitest.config.js:3 | no |  | `[{"where": "script", "at": "Makefile:28", "how": "literal"}]` |  |
| NODE_ENV | Passed through by the test setup to the gotify process it starts. | no | gotify-ui | tests | ui/src/tests/setup.ts:168 | no |  |  |  |
| PUBLIC_URL | Passed through by the test setup to the gotify process it starts. | no | gotify-ui | tests | ui/src/tests/setup.ts:169 | no |  |  |  |
| LD_FLAGS | Go linker flags stamping version, build date, commit and prod mode into the binary. | no | github.com/gotify/server/v3 | builds, release | Makefile:9, docker/Dockerfile:53 | no | docker/Dockerfile:35 | `[{"where": "ci", "at": ".github/workflows/build.yml:38", "how": "reference"}, {"where": "script", "at": "Makefile:120", "how": "literal"}]` |  |
| VERSION | Release version without a leading v, required by the image build targets. | no | github.com/gotify/server/v3 | release | Makefile:18, Makefile:73 | yes |  | `[{"where": "ci", "at": ".github/workflows/build.yml:35", "how": "reference"}]` |  |
| DOCKER_BUILD_PUSH | When set, docker buildx pushes the built images. | no | github.com/gotify/server/v3 | release | Makefile:68 | no |  | `[{"where": "ci", "at": ".github/workflows/build.yml:64", "how": "literal"}]` |  |
| DOCKER_TEST_LEVEL | Passed as RUN_TESTS to the image build (0 never, 1 run go test on native platforms). | no | github.com/gotify/server/v3 | builds | Makefile:104 | no | Makefile:10 |  |  |
| RUN_TESTS | Docker build argument that runs the Go tests inside the image build. | no | github.com/gotify/server/v3 | builds | docker/Dockerfile:50 | no | docker/Dockerfile:34 | `[{"where": "script", "at": "Makefile:104", "how": "reference"}]` |  |
| BUILD_JS | Docker build argument that builds the Web UI inside the image instead of using the existing ui/build. | no | gotify-ui | builds | docker/Dockerfile:20, docker/Dockerfile:45 | no | docker/Dockerfile:15 |  |  |
| GO_VERSION | Go version selecting the gotify/build image tag, read from the GO_VERSION file by the Makefile. | no | github.com/gotify/server/v3 | builds | docker/Dockerfile:29, Makefile:134 | yes | docker/Dockerfile:3 | `[{"where": "script", "at": "Makefile:5", "how": "reference"}]` |  |
| GOTIFY_SERVER_EXPOSE | Docker build argument: the port exposed and given to GOTIFY_SERVER_PORT (default 80). | no | github.com/gotify/server/v3 | builds | docker/Dockerfile:62, docker/Dockerfile:73 | no | docker/Dockerfile:61 |  |  |
| DEBIAN | Docker build argument choosing the Debian base image tag (default sid-slim). | no | github.com/gotify/server/v3 | builds | docker/Dockerfile:55 | no | docker/Dockerfile:4 |  |  |
| CODECOV_TOKEN | Codecov upload token. | yes |  | release | .github/workflows/build.yml:33 | no |  | `[{"where": "ci", "at": ".github/workflows/build.yml:33", "how": "secret"}]` |  |
| DOCKER_USER | Docker Hub user for pushing images. | no |  | release | .github/workflows/build.yml:54 | yes |  | `[{"where": "ci", "at": ".github/workflows/build.yml:54", "how": "secret"}]` |  |
| DOCKER_PASS | Docker Hub password or token for pushing images. | yes |  | release | .github/workflows/build.yml:55 | yes |  | `[{"where": "ci", "at": ".github/workflows/build.yml:55", "how": "secret"}]` |  |
| DOCKER_GHCR_USER | GitHub Container Registry user for pushing images. | no |  | release | .github/workflows/build.yml:60 | yes |  | `[{"where": "ci", "at": ".github/workflows/build.yml:60", "how": "secret"}]` |  |
| DOCKER_GHCR_PASS | GitHub Container Registry token for pushing images. | yes |  | release | .github/workflows/build.yml:61 | yes |  | `[{"where": "ci", "at": ".github/workflows/build.yml:61", "how": "secret"}]` |  |
| GITHUB_TOKEN | Token for uploading the release archives. | yes |  | release | .github/workflows/build.yml:71 | yes |  | `[{"where": "ci", "at": ".github/workflows/build.yml:71", "how": "secret"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/gotify/server/v3 | Login | form | currentUser.login(username, password) | Username and password form; the UI sends them as HTTP basic auth to POST /auth/local/login, which creates a client and sets the session cookie. When the database has no user the server creates an admin from GOTIFY_DEFAULTUSER_NAME and GOTIFY_DEFAULTUSER_PASS; the end-to-end tests sign in as this admin through the login helper (ui/src/tests/authentication.ts:8). | ui/src/user/Login.tsx:59 | api/session.go:78 | `{"from": "seed", "env": ["GOTIFY_DEFAULTUSER_NAME", "GOTIFY_DEFAULTUSER_PASS"], "at": "database/database.go:101", "user": "admin", "documented_in": "gotify-server.env.example:303"}` | Local sign-in, Message browsing, sending, and deletion, Application lifecycle and icon uploads, Client token lifecycle, Plugin configuration and webhook dispatch, Admin user administration, Password change, tests of gotify-ui |  |
| github.com/gotify/server/v3 | Login | form | currentUser.login(username, password) | The user tests create non-admin and admin users through the Users screen and then sign in as them through the login form. | ui/src/user/Login.tsx:59 | api/session.go:78 | `{"from": "fixture", "env": [], "at": "ui/src/tests/user.test.ts:40", "user": "nicories"}` | tests of gotify-ui |  |
| github.com/gotify/server/v3 | Login | form | .post(config.get('url') + 'user', {name, pass}) | Self-registration from the login page, available only when GOTIFY_REGISTRATION is true and local auth is on. | ui/src/CurrentUser.ts:27 | config/config.go:190 | `{"from": "registration", "env": ["GOTIFY_REGISTRATION"], "at": "ui/src/CurrentUser.ts:27"}` | User self-registration |  |
| github.com/gotify/server/v3 | Login | external provider | 'auth/oidc/login?name=' + | OpenID Connect sign-in when GOTIFY_OIDC_ENABLED is true; the end-to-end tests use Dex test users, and test/oidc holds Dex and Authelia stacks for manual tests. | ui/src/user/Login.tsx:32 | router/router.go:134 | `{"from": "external", "env": ["GOTIFY_OIDC_ENABLED", "GOTIFY_OIDC_ISSUER", "GOTIFY_OIDC_CLIENTID", "GOTIFY_OIDC_CLIENTSECRET"], "at": "ui/src/tests/dex.ts:62"}` | OIDC browser sign-in, Session elevation | OpenID Connect provider |
| github.com/gotify/server/v3 |  | external provider | oidcGroup.POST("/external/authorize", oidcHandler.ExternalAuthorizeHandler) | Native clients start an OIDC authorization with PKCE and exchange the code at /auth/oidc/external/token for a client token. | router/router.go:136 | api/oidc.go:386 | `{"from": "external", "env": ["GOTIFY_OIDC_ENABLED", "GOTIFY_OIDC_ISSUER", "GOTIFY_OIDC_CLIENTID"], "at": "api/oidc.go:386"}` | OIDC native client sign-in | OpenID Connect provider |
| github.com/gotify/server/v3 |  | basic | ctx.Request.BasicAuth() | Every client-authenticated API route also accepts HTTP basic auth with a user's name and password. | auth/authentication.go:189 | auth/authentication.go:187 | `{"from": "seed", "env": ["GOTIFY_DEFAULTUSER_NAME", "GOTIFY_DEFAULTUSER_PASS"], "at": "database/database.go:101", "user": "admin"}` | Admin user administration, Client token lifecycle |  |
| github.com/gotify/server/v3 |  | token | headerName = "X-Gotify-Key" | Applications push messages (POST /message) and call /mcp with an application token in the X-Gotify-Key header, an Authorization Bearer header or the token query parameter; a signed-in user creates the application and its token. | auth/authentication.go:26 | auth/authentication.go:82 | `{"from": "none", "env": [], "at": "api/application.go:95"}` | Notification push and real-time delivery, MCP tool notification push |  |
| github.com/gotify/server/v3 |  | token | func (a *Auth) tokenFromAuthorizationHeader(ctx *gin.Context) string { | Clients (the Web UI, native apps) read messages and the WebSocket stream with a client token in a header, the session cookie or the token query parameter; it is issued at login or created on the Clients page. | auth/authentication.go:321 | auth/authentication.go:72 | `{"from": "none", "env": [], "at": "api/client.go:151"}` | Notification push and real-time delivery, Client token lifecycle |  |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Non-code root files (README.md, CONTRIBUTING.md, CODE_OF_CONDUCT.md, SECURITY.md, CODEOWNERS, LICENSE, ui.png, .editorconfig, .gitignore, .dockerignore) | documentation, governance, screenshots, and editor/VCS metadata rather than runtime modules |
| Custom plugin routes under /plugin/:id/custom/:token/* | exact sub-paths and behavior depend on third-party Go .so plugins loaded dynamically from GOTIFY_PLUGINSDIR at runtime (only example plugins under plugin/example/ exist in this repository) |
| External native clients (gotify/android, gotify/cli) | maintained in separate repositories (README.md:39-40) outside this checkout; only the server-side REST, WebSocket, and /auth/oidc/external/* endpoints are present here |
| Exact destination of Message action webhook requests | HTTP method, URL, headers, and body are supplied dynamically at runtime inside message extras under client::action (ui/src/message/MessageActions.tsx:31) |

### Of the graph

| what | class |
| --- | --- |
| routes a third-party Go plugin registers below /plugin/:id/custom/:token/ are only known at run time (plugin/manager.go:356 gives each plugin instance its own gin group); only the three example plugins of plugin/example are in the repository | dynamic_routes |
| clients outside the Web UI, such as gotify/cli (README.md:39), call the API from other repositories; their calls to POST /message, GET /stream and /auth/oidc/external/* are not in this repository | outside_repository |
| 53 Go *_test.go files (go test ./... with testify) were not enumerated one by one under entry_points.test | large_surface_not_enumerated |
| the URL, method and headers of a message action fetch come from message extras at run time (ui/src/message/MessageActions.tsx:31) | dynamic_destination |
| ui/build/* embedded by ui/serve.go:15 is generated by vite build and is not tracked (ui/.gitignore:10), so the static asset routes cannot be listed | generated |

### Of the commands

| unit | interface | what | why | class | at |
| --- | --- | --- | --- | --- | --- |
| github.com/gotify/server/v3 | Swagger UI | the Swagger UI page served at /docs has no browser test | no file under ui/src/tests mentions swagger or docs, and the UI tests are the only browser-driven tests. | no_ui_tests |  |
| gotify-ui |  | the Vite dev server port is not declared | ui/vite.config.ts:44 sets host 0.0.0.0 and the proxy but no port, so Vite's default applies; ui/package.json:6 names only the old proxy target http://localhost:80. | port_not_declared |  |
| gotify-ui |  | the user tests create users with literal passwords (lines 53 to 55) | test-only accounts; values not copied here. | secret_in_source | ui/src/tests/user.test.ts:53 |
| gotify-ui |  | no debug command for the Web UI | no debug configuration exists, and the Vite dev server (ui/package.json:40) has no attach convention of its own; the page is debugged with the browser's tools. | no_debug |  |
| github.com/gotify/server/v3 |  | the default admin password is a literal in the code | used when GOTIFY_DEFAULTUSER_PASS is unset; the value is not copied here. | secret_in_source | config/config.go:123 |
| github.com/gotify/server/v3 |  | the env template shows the default admin password as a commented literal | documentation of the default; the value is not copied here. | secret_in_source | gotify-server.env.example:310 |
| gotify-ui |  | the end-to-end setup passes a literal OIDC client secret for the Dex test provider | test-only value shared with the Dex configuration; not copied here. | secret_in_source | ui/src/tests/setup.ts:57 |
| gotify-ui |  | Dex test users' password and bcrypt hash are literals in the test helper (lines 11, 12, 37) | test-only accounts; values not copied here. | secret_in_source | ui/src/tests/dex.ts:11 |
| gotify-ui |  | the login helper has the default admin password as a default argument | test-only; value not copied here. | secret_in_source | ui/src/tests/authentication.ts:8 |
| github.com/gotify/server/v3 |  | the manual OIDC test instructions show a literal client secret (lines 12 and 35) | test-only value for the Dex and Authelia stacks; not copied here. | secret_in_source | test/oidc/README.md:12 |
| github.com/gotify/server/v3 |  | the provider configurations of the manual OIDC stacks were not read | test/oidc/dex/config/dex.conf and test/oidc/authelia/config/*.yml hold secret lines; their users and clients are not listed. | not_established |  |
|  |  | releasing needs Docker Hub, GitHub Container Registry and Codecov accounts | CI reads DOCKER_USER, DOCKER_PASS, DOCKER_GHCR_USER, DOCKER_GHCR_PASS and CODECOV_TOKEN from repository secrets (.github/workflows/build.yml:33-61). | external_account_required |  |
| github.com/gotify/server/v3 |  | format, lint and packaging targets are not listed as commands | Makefile format (goimports, :24), check-go (golangci-lint, :32), check-swagger (:45), check-js (:35-36), extract-licenses (:53), package-zip (:60) and CI make check-ci (.github/workflows/build.yml:30) and make package-zip (:43) are checks and packaging, not the five kinds. | other_kind |  |
| gotify-ui |  | lint and format scripts are not listed as commands | ui/package.json:44-46 lint (eslint), format and testformat (prettier) are checks. | other_kind |  |
