# Hoppscotch (`hoppscotch`)

Written by `python tests/references/case_pages.py` from the references in `examples/hoppscotch/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/hoppscotch/hoppscotch |
| commit | 55908a76a1d0555c9bbb5d74244c14173df95b06 |
| licence | MIT |
| why | pnpm monorepo with a NestJS GraphQL back end, Vue web apps, Tauri desktop and agent apps with Rust cores, eight independent Cargo crates and a nested Go module |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 131 |
| flows | 52 |
| flow steps | 290 |
| modules | 24 |
| entry points | 345 |
| routes joined to callers | 242 |
| external calls | 32 |
| stores | 34 |
| declared commands | 171 |
| proposed commands | 2 |
| environment variables | 82 |
| of which secret | 35 |
| logins | 12 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode | where |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Hoppscotch | altro |  |  |  | The whole system: the API client (web, desktop, command line), the back end that syncs and shares its data, the admin dashboard of a self-hosted instance and the programs around them. | . | `[{"at": "package.json:4", "has": "Open source API development ecosystem"}, {"at": "pnpm-workspace.yaml:2", "has": "packages/**"}]` |  |  |  |  |  |  |  |
| Web app | applicazione |  | Hoppscotch | Browser, Windows PC, Mac, Linux PC | The API client a person opens in the browser and, the same code, inside the desktop app's window: REST, GraphQL and realtime requests, collections, environments, workspaces. | packages/hoppscotch-selfhost-web/src, packages/hoppscotch-selfhost-web/index.html, packages/hoppscotch-selfhost-web/vite.config.ts, packages/hoppscotch-common | `[{"at": "packages/hoppscotch-selfhost-web/src/main.ts:146", "has": "createHoppApp(\"#app\""}, {"at": "packages/hoppscotch-common/src/index.ts:24", "has": "export async function createHoppApp"}, {"at": "packages/hoppscotch-selfhost-web/src/main.ts:134", "has": "getKernelMode()"}]` |  |  |  |  |  |  |  |
| Admin dashboard | applicazione |  | Hoppscotch | Browser | The site where the administrator of an instance manages users, workspaces and configuration. | packages/hoppscotch-sh-admin | `[{"at": "packages/hoppscotch-sh-admin/index.html:10", "has": "Hoppscotch Admin"}, {"at": "packages/hoppscotch-sh-admin/src/main.ts:39", "has": "VITE_BACKEND_GQL_URL"}]` |  |  |  |  |  |  |  |
| Backend | servizio o API |  | Hoppscotch |  | The NestJS server: a GraphQL API (queries, mutations, subscriptions) and REST routes for sign-in, tokens, infrastructure, mock servers and published documentation. | packages/hoppscotch-backend/src, packages/hoppscotch-backend/package.json, packages/hoppscotch-backend/test | `[{"at": "packages/hoppscotch-backend/src/main.ts:65", "has": "NestFactory.create"}, {"at": "packages/hoppscotch-backend/src/app.module.ts:61", "has": "path: '/graphql'"}, {"at": "packages/hoppscotch-backend/src/main.ts:117", "has": "app.listen("}]` | POST /graphql, GET /api-docs |  |  |  |  |  |  |
| Database | database |  | Hoppscotch | Postgres | The relational database of the back end, defined by the Prisma schema and its migrations. | packages/hoppscotch-backend/prisma, packages/hoppscotch-backend/prisma.config.ts, packages/hoppscotch-backend/src/prisma | `[{"at": "packages/hoppscotch-backend/prisma/schema.prisma:7", "has": "provider = \"postgresql\""}, {"at": "packages/hoppscotch-backend/prisma.config.ts:10", "has": "env('DATABASE_URL')"}]` |  |  |  |  |  |  |  |
| Desktop app | applicazione |  | Hoppscotch | Windows PC, Mac, Linux PC | The Tauri shell for computers: it picks an instance, downloads or loads the web app bundle and shows it in a window, sending requests natively. | packages/hoppscotch-desktop/src, packages/hoppscotch-desktop/src-tauri, packages/hoppscotch-desktop/index.html, packages/hoppscotch-desktop/package.json | `[{"at": "packages/hoppscotch-desktop/src-tauri/tauri.conf.json:5", "has": "io.hoppscotch.desktop"}, {"at": "packages/hoppscotch-desktop/src-tauri/src/lib.rs:247", "has": "tauri_plugin_appload::init"}]` |  |  |  |  |  |  |  |
| Agent | applicazione |  | Hoppscotch | Windows PC, Mac, Linux PC | The tray program that sends from the computer the requests the web app hands it, without the browser's limits. | packages/hoppscotch-agent | `[{"at": "packages/hoppscotch-agent/src-tauri/tauri.conf.json:3", "has": "Hoppscotch Agent"}, {"at": "packages/hoppscotch-agent/src-tauri/src/server.rs:22", "has": "9119"}]` |  |  |  |  |  |  |  |
| CLI | applicazione |  | Hoppscotch | Windows PC, Mac, Linux PC | The hopp command: runs a collection with its tests from a terminal or a CI pipeline. | packages/hoppscotch-cli | `[{"at": "packages/hoppscotch-cli/src/index.ts:50", "has": ".command(\"test\")"}]` |  |  |  |  |  |  |  |
| Web bundle server | servizio o API |  | Hoppscotch |  | The Go server that packs and signs the built web app and hands it to the desktop app. | packages/hoppscotch-selfhost-web/webapp-server | `[{"at": "packages/hoppscotch-selfhost-web/webapp-server/internal/server/server.go:138", "has": "/api/v1/manifest"}, {"at": "packages/hoppscotch-selfhost-web/webapp-server/internal/config/config.go:11", "has": "DefaultPort"}]` | GET /health, GET /api/v1/manifest, GET /api/v1/bundle, GET /api/v1/key, GET /desktop-app-server/api/v1/manifest, GET /desktop-app-server/api/v1/bundle, GET /desktop-app-server/api/v1/key |  |  |  |  |  |  |
| Caddy | gateway |  | Hoppscotch |  | The proxy of the containers: serves the files of the web app and of the dashboard and forwards to the back end, rewriting requests for mock-server subdomains to /mock. | aio-multiport-setup.Caddyfile, aio-subpath-access.Caddyfile, packages/hoppscotch-backend/backend.Caddyfile, packages/hoppscotch-selfhost-web/selfhost-web.Caddyfile, packages/hoppscotch-selfhost-web/Caddyfile, packages/hoppscotch-sh-admin/Caddyfile, packages/hoppscotch-sh-admin/sh-admin-multiport-setup.Caddyfile, packages/hoppscotch-sh-admin/sh-admin-subpath-access.Caddyfile | `[{"at": "aio-multiport-setup.Caddyfile:25", "has": "reverse_proxy localhost:8080"}, {"at": "aio-subpath-access.Caddyfile:11", "has": "handle_path /admin*"}]` |  |  |  |  |  |  |  |
| Container start-up | funzionalità |  | Hoppscotch |  | The scripts and Docker files that build the images and, at start, write the VITE_ variables into the static files and launch Caddy, the back end and the bundle server. | aio_run.mjs, packages/hoppscotch-backend/prod_run.mjs, packages/hoppscotch-selfhost-web/prod_run.mjs, packages/hoppscotch-sh-admin/prod_run.mjs, healthcheck.sh, prod.Dockerfile, docker-compose.yml, docker-compose.deploy.yml | `[{"at": "aio_run.mjs:121", "has": "/dist/backend/dist/src/main.js"}, {"at": "prod.Dockerfile:359", "has": "aio_run.mjs"}]` |  |  |  |  |  |  |  |
| Shared libraries | altro |  | Hoppscotch |  | The workspace packages several apps use: data schemas, script sandbox, kernel, GraphQL grammar. | packages/hoppscotch-data, packages/hoppscotch-js-sandbox, packages/hoppscotch-kernel, packages/codemirror-lang-graphql | `[{"at": "packages/hoppscotch-common/package.json:39", "has": "\"@hoppscotch/data\": \"workspace:^\""}]` |  |  |  |  |  |  |  |
| CI workflows | funzionalità |  | Hoppscotch | GitHub Actions | The workflows that test the code, build the desktop app and the Agent and publish the Docker images, with the tool that packs the web app for the desktop. | .github/workflows, packages/hoppscotch-desktop/crates/webapp-bundler | `[{"at": ".github/workflows/tests.yml:45", "has": "pnpm test"}, {"at": ".github/workflows/release-push-docker.yml:44", "has": "prod.Dockerfile"}]` |  |  |  |  |  |  |  |
| REST | schermata |  | Web app | Browser | The main page: tabs of HTTP requests, of GraphQL requests and of collection runs, with collections, environments, history and mock servers at the side. | packages/hoppscotch-common/src/pages/index.vue, packages/hoppscotch-common/src/components/http, packages/hoppscotch-common/src/components/collections, packages/hoppscotch-common/src/components/environments, packages/hoppscotch-common/src/components/history, packages/hoppscotch-common/src/components/mockServer, packages/hoppscotch-common/src/components/gql | `[{"at": "packages/hoppscotch-common/src/pages/index.vue:3", "has": "layout-id=\"http\""}, {"at": "packages/hoppscotch-common/src/components/http/Request.vue:365", "has": "runRESTRequest$(tab)"}, {"at": "packages/hoppscotch-common/src/pages/index.vue:107", "has": "<GqlRequestTab"}]` |  |  |  |  |  |  |  |
| GraphQL | schermata |  | Web app | Browser | The page of its own, beside the GraphQL tabs of the main page, that connects to a GraphQL endpoint, reads its schema and runs queries, mutations and subscriptions. | packages/hoppscotch-common/src/pages/graphql.vue, packages/hoppscotch-common/src/components/graphql | `[{"at": "packages/hoppscotch-common/src/pages/graphql.vue:117", "has": "navigation.graphql"}, {"at": "packages/hoppscotch-common/src/components/graphql/RequestOptions.vue:151", "has": "runGQLOperation"}]` |  |  |  |  |  |  |  |
| Realtime | schermata |  | Web app | Browser | The page with the four tabs of realtime connections. | packages/hoppscotch-common/src/pages/realtime.vue, packages/hoppscotch-common/src/pages/realtime, packages/hoppscotch-common/src/components/realtime, packages/hoppscotch-common/src/helpers/realtime | `[{"at": "packages/hoppscotch-common/src/pages/realtime.vue:36", "has": "tab.websocket"}]` |  |  |  |  |  |  |  |
| WebSocket | schermata |  | Realtime | Browser | The tab that opens a WebSocket to an address, sends messages and shows the log. | packages/hoppscotch-common/src/pages/realtime/websocket.vue, packages/hoppscotch-common/src/helpers/realtime/WSConnection.ts | `[{"at": "packages/hoppscotch-common/src/pages/realtime/websocket.vue:372", "has": "socket.value.connect"}, {"at": "packages/hoppscotch-common/src/helpers/realtime/WSConnection.ts:33", "has": "new WebSocket(url, protocols)"}]` |  |  |  |  |  |  |  |
| SSE | schermata |  | Realtime | Browser | The tab that listens to the events a server sends (Server-Sent Events). | packages/hoppscotch-common/src/pages/realtime/sse.vue, packages/hoppscotch-common/src/helpers/realtime/SSEConnection.ts | `[{"at": "packages/hoppscotch-common/src/pages/realtime/sse.vue:192", "has": "sse.value.start"}, {"at": "packages/hoppscotch-common/src/helpers/realtime/SSEConnection.ts:34", "has": "new EventSource(url)"}]` |  |  |  |  |  |  |  |
| Socket.IO | schermata |  | Realtime | Browser | The tab that connects to a Socket.IO server (versions 2, 3 and 4) and emits events. | packages/hoppscotch-common/src/pages/realtime/socketio.vue, packages/hoppscotch-common/src/helpers/realtime/SIOConnection.ts, packages/hoppscotch-common/src/helpers/realtime/SIOClients.ts | `[{"at": "packages/hoppscotch-common/src/pages/realtime/socketio.vue:433", "has": "socket.connect({"}, {"at": "packages/hoppscotch-common/src/helpers/realtime/SIOClients.ts:26", "has": "ClientV4(url, opts)"}]` |  |  |  |  |  |  |  |
| MQTT | schermata |  | Realtime | Browser | The tab that connects to an MQTT broker over WebSocket, publishes and subscribes to topics. | packages/hoppscotch-common/src/pages/realtime/mqtt.vue, packages/hoppscotch-common/src/helpers/realtime/MQTTConnection.ts | `[{"at": "packages/hoppscotch-common/src/pages/realtime/mqtt.vue:398", "has": "socket.value.connect"}, {"at": "packages/hoppscotch-common/src/helpers/realtime/MQTTConnection.ts:70", "has": "new Paho.Client("}]` |  |  |  |  |  |  |  |
| Settings | schermata |  | Web app | Browser | The preferences page: theme, language, interceptor, proxy, experimental features. | packages/hoppscotch-common/src/pages/settings.vue, packages/hoppscotch-common/src/components/settings | `[{"at": "packages/hoppscotch-common/src/pages/settings.vue:309", "has": "navigation.settings"}]` |  |  |  |  |  |  |  |
| Profile | schermata |  | Web app | Browser | The user's page: name, e-mail, sync switches, shared requests, deletion of the account. | packages/hoppscotch-common/src/pages/profile.vue, packages/hoppscotch-common/src/pages/profile/index.vue, packages/hoppscotch-common/src/components/profile | `[{"at": "packages/hoppscotch-common/src/pages/profile.vue:110", "has": "navigation.profile"}, {"at": "packages/hoppscotch-common/src/pages/profile/index.vue:2", "has": "<Profile />"}]` |  |  |  |  |  |  |  |
| Workspaces | schermata |  | Web app | Browser | The profile tab with the user's workspaces: creation, members, invitations. | packages/hoppscotch-common/src/pages/profile/teams.vue, packages/hoppscotch-common/src/components/teams | `[{"at": "packages/hoppscotch-common/src/pages/profile/teams.vue:2", "has": "<TeamsView"}]` |  |  |  |  |  |  |  |
| Access tokens | schermata |  | Web app | Browser | The profile tab where personal access tokens for the CLI are created and revoked. | packages/hoppscotch-common/src/pages/profile/tokens.vue, packages/hoppscotch-common/src/components/accessTokens | `[{"at": "packages/hoppscotch-common/src/pages/profile/tokens.vue:2", "has": "<AccessTokens />"}, {"at": "packages/hoppscotch-common/src/components/accessTokens/index.vue:69", "has": "/access-tokens"}]` |  |  |  |  |  |  |  |
| Login | schermata |  | Web app | Browser | The sign-in form (external providers or a link by e-mail) and the page that completes the sign-in from the link received. | packages/hoppscotch-common/src/pages/enter.vue, packages/hoppscotch-common/src/components/firebase, packages/hoppscotch-selfhost-web/src/components/Login.vue, packages/hoppscotch-selfhost-web/src/platform/auth | `[{"at": "packages/hoppscotch-common/src/pages/enter.vue:66", "has": "processMagicLink"}, {"at": "packages/hoppscotch-selfhost-web/src/platform/auth/web/index.ts:177", "has": "/auth/signin"}]` |  |  |  |  |  |  |  |
| Device login | schermata |  | Web app | Browser | The page the desktop app opens in the browser: it asks the back end for session tokens and hands them to the app on the computer. | packages/hoppscotch-selfhost-web/src/pages/device-login.vue | `[{"at": "packages/hoppscotch-selfhost-web/src/pages/device-login.vue:130", "has": "/auth/desktop?redirect_uri="}]` |  |  |  |  |  |  |  |
| Join workspace | schermata |  | Web app | Browser | The page of an invitation link: shows the workspace and lets the person accept the invitation. | packages/hoppscotch-common/src/pages/join-team.vue | `[{"at": "packages/hoppscotch-common/src/pages/join-team.vue:232", "has": "acceptTeamInvitation(inviteID.value)"}]` |  |  |  |  |  |  |  |
| Shared request | schermata |  | Web app | Browser | The page of the short link /r/:id, which opens the shared request in the app, and the panels a request is shared from. | packages/hoppscotch-common/src/pages/r/_id.vue, packages/hoppscotch-common/src/components/share | `[{"at": "packages/hoppscotch-common/src/pages/r/_id.vue:246", "has": "ResolveShortcodeDocument"}]` |  |  |  |  |  |  |  |
| Embedded request | schermata |  | Web app | Browser | The page /e/:id made for an iframe: shows a shared request and lets the visitor run it. | packages/hoppscotch-common/src/pages/e/_id.vue, packages/hoppscotch-common/src/components/embeds | `[{"at": "packages/hoppscotch-common/src/pages/e/_id.vue:107", "has": "ResolveShortcodeDocument"}, {"at": "packages/hoppscotch-common/src/components/embeds/Request.vue:103", "has": "runRESTRequest$(tab, { isolatedEnvs: true })"}]` |  |  |  |  |  |  |  |
| Documentation page | schermata |  | Web app | Browser | The public page /view/:id/:version with the published documentation of a collection. | packages/hoppscotch-common/src/pages/view/_id/_version.vue, packages/hoppscotch-common/src/components/documentation | `[{"at": "packages/hoppscotch-common/src/pages/view/_id/_version.vue:223", "has": "getPublishedDocBySlugREST(docId, version)"}]` |  |  |  |  |  |  |  |
| Import from URL | schermata |  | Web app | Browser | The page /import that downloads a collection from an address and imports it, with the importers from Postman, Insomnia, OpenAPI and other formats. | packages/hoppscotch-common/src/pages/import.vue, packages/hoppscotch-common/src/helpers/import-export, packages/hoppscotch-common/src/components/importExport | `[{"at": "packages/hoppscotch-common/src/pages/import.vue:136", "has": "axios.get(url"}]` |  |  |  |  |  |  |  |
| OAuth redirect | schermata |  | Web app | Browser | The page the OAuth 2 provider of the API under test returns to, where the code is exchanged for the request's token. | packages/hoppscotch-common/src/pages/oauth.vue, packages/hoppscotch-common/src/services/oauth | `[{"at": "packages/hoppscotch-common/src/pages/oauth.vue:21", "has": "~/services/oauth/oauth.service"}]` |  |  |  |  |  |  |  |
| Error page | schermata |  | Web app | Browser | The page shown for a path that does not exist or for an error. | packages/hoppscotch-common/src/pages/_.vue | `[{"at": "packages/hoppscotch-common/src/pages/_.vue:15", "has": "statusCode"}]` |  |  |  |  |  |  |  |
| Request execution | funzionalità |  | Web app |  | Prepares the request (environment, scripts before and after), hands it to the chosen interceptor and writes response, test results and history; the same for the GraphQL tabs and, request after request, for the run of a collection. | packages/hoppscotch-common/src/helpers/RequestRunner.ts, packages/hoppscotch-common/src/helpers/network.ts, packages/hoppscotch-common/src/helpers/graphql/connection.ts, packages/hoppscotch-common/src/services/gql-tab-connection.service.ts, packages/hoppscotch-common/src/services/test-runner | `[{"at": "packages/hoppscotch-common/src/helpers/RequestRunner.ts:481", "has": "export function runRESTRequest$"}, {"at": "packages/hoppscotch-common/src/helpers/network.ts:48", "has": "service.execute(kernelRequest)"}]` |  |  |  |  |  |  |  |
| Interceptors | funzionalità |  | Web app |  | The five ways a request leaves: from the browser, through the proxy, through the Agent, through the browser extension, natively in the desktop app. | packages/hoppscotch-common/src/platform/std/kernel-interceptors, packages/hoppscotch-common/src/services/kernel-interceptor.service.ts | `[{"at": "packages/hoppscotch-common/src/services/kernel-interceptor.service.ts:158", "has": "interceptor.execute(req)"}, {"at": "packages/hoppscotch-selfhost-web/src/main.ts:41", "has": "BrowserKernelInterceptorService"}]` |  |  |  |  |  |  |  |
| Backend client | funzionalità |  | Web app |  | The urql client and the GraphQL documents (queries, mutations, subscriptions) the app talks to the back end with; their types are generated from the schema. | packages/hoppscotch-common/src/helpers/backend, packages/hoppscotch-common/src/platform/std/backend.ts, packages/hoppscotch-selfhost-web/src/api, packages/hoppscotch-common/gql-codegen.yml, packages/hoppscotch-selfhost-web/gql-codegen.yml | `[{"at": "packages/hoppscotch-common/src/helpers/backend/GQLClient.ts:141", "has": "createClient({"}, {"at": "packages/hoppscotch-common/src/helpers/backend/GQLClient.ts:55", "has": "new SubscriptionClient(BACKEND_WS_URL"}]` |  |  |  |  |  |  |  |
| Sync | funzionalità |  | Web app |  | Keeps the signed-in user's collections, environments, history and settings aligned with the back end, and listens to the changes of workspace collections. | packages/hoppscotch-common/src/lib/sync, packages/hoppscotch-selfhost-web/src/platform/history, packages/hoppscotch-common/src/services/team-collection.service.ts | `[{"at": "packages/hoppscotch-common/src/lib/sync/collections/sync.ts:889", "has": "collectionsSyncer = getSyncInitFunction("}, {"at": "packages/hoppscotch-common/src/services/team-collection.service.ts:704", "has": "runGQLSubscription"}]` |  |  |  |  |  |  |  |
| Local store | database |  | Web app | Browser, Desktop app data folder | The state the app keeps on the device (localStorage in the browser, the store file in the desktop app): collections, environments, history, settings, open tabs. | packages/hoppscotch-common/src/services/persistence, packages/hoppscotch-common/src/newstore, store:persistence.v1/* | `[{"at": "packages/hoppscotch-common/src/services/persistence/index.ts:108", "has": "persistence.v1"}, {"at": "packages/hoppscotch-kernel/src/store/impl/web/v/1.ts:41", "has": "localStorage.setItem"}]` |  |  |  |  |  |  |  |
| Auth API | autenticazione |  | Backend |  | The sign-in routes: link by e-mail, Google, GitHub, Microsoft, token refresh, sign-out, tokens for the desktop app. | packages/hoppscotch-backend/src/auth, packages/hoppscotch-backend/src/guards | `[{"at": "packages/hoppscotch-backend/src/auth/auth.controller.ts:35", "has": "path: 'auth'"}, {"at": "packages/hoppscotch-backend/src/auth/auth.controller.ts:51", "has": "@Post('signin')"}]` | GET /v1/auth/providers, POST /v1/auth/signin, POST /v1/auth/verify, GET /v1/auth/refresh, GET /v1/auth/google, GET /v1/auth/google/callback, GET /v1/auth/github, GET /v1/auth/github/callback, GET /v1/auth/microsoft, GET /v1/auth/microsoft/callback, GET /v1/auth/logout, GET /v1/auth/verify/admin, GET /v1/auth/desktop, GET /v1/auth/verify-token |  |  |  |  |  |  |
| Personal access token API | servizio o API |  | Backend |  | The routes that create, list and revoke personal access tokens and those that, given a token, hand a collection or an environment to the CLI. | packages/hoppscotch-backend/src/access-token | `[{"at": "packages/hoppscotch-backend/src/access-token/access-token.controller.ts:30", "has": "path: 'access-tokens'"}]` | POST /v1/access-tokens/create, DELETE /v1/access-tokens/revoke, GET /v1/access-tokens/list, GET /v1/access-tokens/collection/:id, GET /v1/access-tokens/environment/:id |  |  |  |  |  |  |
| Admin API | servizio o API |  | Backend |  | The GraphQL operations reserved to administrators: users, invitations, workspaces, metrics of the instance. | packages/hoppscotch-backend/src/admin | `[{"at": "packages/hoppscotch-backend/src/admin/admin.resolver.ts:32", "has": "export class AdminResolver"}, {"at": "packages/hoppscotch-backend/src/admin/infra.resolver.ts:45", "has": "export class InfraResolver"}]` |  |  |  |  |  |  |  |
| Instance configuration API | servizio o API |  | Backend |  | The routes of the first-time setup and the operations that read and change the configuration kept in the database (sign-in providers, SMTP, limits). | packages/hoppscotch-backend/src/infra-config | `[{"at": "packages/hoppscotch-backend/src/infra-config/onboarding.controller.ts:25", "has": "path: 'onboarding'"}, {"at": "packages/hoppscotch-backend/src/infra-config/infra-config.controller.ts:12", "has": "path: 'site'"}]` | GET /v1/site/setup, PUT /v1/site/setup, GET /v1/onboarding/status, POST /v1/onboarding/config, GET /v1/onboarding/config |  |  |  |  |  |  |
| Infrastructure API | servizio o API |  | Backend |  | The REST routes that automate an instance with an infrastructure token (invitations and users), and the operations that create and revoke those tokens. | packages/hoppscotch-backend/src/infra-token | `[{"at": "packages/hoppscotch-backend/src/infra-token/infra-token.controller.ts:59", "has": "path: 'infra'"}]` | POST /v1/infra/user-invitations, GET /v1/infra/user-invitations, DELETE /v1/infra/user-invitations, GET /v1/infra/users, GET /v1/infra/users/:uid, PATCH /v1/infra/users/:uid, DELETE /v1/infra/users/:uid, PATCH /v1/infra/users/:uid/admin-status, GET /v1/infra/users/:uid/workspaces |  |  |  |  |  |  |
| Mock server API | servizio o API |  | Backend |  | The operations that create and switch on a mock server from a collection and the route that answers the requests sent to the mock with the saved examples. | packages/hoppscotch-backend/src/mock-server | `[{"at": "packages/hoppscotch-backend/src/mock-server/mock-server.controller.ts:52", "has": "@All('*path')"}, {"at": "packages/hoppscotch-backend/src/mock-server/mock-server.resolver.ts:34", "has": "export class MockServerResolver"}]` | ALL /mock/*path |  |  |  |  |  |  |
| Published documentation API | servizio o API |  | Backend |  | The operations that publish the documentation of a collection and the public routes that serve it by slug and version. | packages/hoppscotch-backend/src/published-docs | `[{"at": "packages/hoppscotch-backend/src/published-docs/published-docs.controller.ts:17", "has": "path: 'published-docs'"}]` | GET /v1/published-docs/:slug, GET /v1/published-docs/:slug/:version |  |  |  |  |  |  |
| Shortcode API | servizio o API |  | Backend |  | The GraphQL operations of the short links a request is shared or embedded with. | packages/hoppscotch-backend/src/shortcode | `[{"at": "packages/hoppscotch-backend/src/shortcode/shortcode.resolver.ts:25", "has": "export class ShortcodeResolver"}]` |  |  |  |  |  |  |  |
| Workspace API | servizio o API |  | Backend |  | The GraphQL operations on workspaces and members: creation, roles, leaving, deletion. | packages/hoppscotch-backend/src/team | `[{"at": "packages/hoppscotch-backend/src/team/team.resolver.ts:32", "has": "export class TeamResolver"}]` |  |  |  |  |  |  |  |
| Workspace collection API | servizio o API |  | Backend |  | The GraphQL operations on the shared collections of a workspace, with the subscriptions to their changes and the REST search by title. | packages/hoppscotch-backend/src/team-collection | `[{"at": "packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts:37", "has": "export class TeamCollectionResolver"}, {"at": "packages/hoppscotch-backend/src/team-collection/team-collection.controller.ts:25", "has": "search/:teamID"}]` | GET /v1/team-collection/search/:teamID |  |  |  |  |  |  |
| Workspace request API | servizio o API |  | Backend |  | The GraphQL operations on the requests saved in the collections of a workspace. | packages/hoppscotch-backend/src/team-request | `[{"at": "packages/hoppscotch-backend/src/team-request/team-request.resolver.ts:38", "has": "export class TeamRequestResolver"}]` |  |  |  |  |  |  |  |
| Workspace environment API | servizio o API |  | Backend |  | The GraphQL operations on the shared environments (variables) of a workspace. | packages/hoppscotch-backend/src/team-environments | `[{"at": "packages/hoppscotch-backend/src/team-environments/team-environments.resolver.ts:22", "has": "export class TeamEnvironmentsResolver"}]` |  |  |  |  |  |  |  |
| Workspace invitation API | servizio o API |  | Backend |  | The GraphQL operations that invite a person to a workspace by e-mail, revoke or accept the invitation. | packages/hoppscotch-backend/src/team-invitation | `[{"at": "packages/hoppscotch-backend/src/team-invitation/team-invitation.resolver.ts:39", "has": "export class TeamInvitationResolver"}]` |  |  |  |  |  |  |  |
| User API | servizio o API |  | Backend |  | The GraphQL operations on the signed-in user: their data, the display name, the deletion of the account. | packages/hoppscotch-backend/src/user | `[{"at": "packages/hoppscotch-backend/src/user/user.resolver.ts:18", "has": "export class UserResolver"}]` |  |  |  |  |  |  |  |
| Personal collection API | servizio o API |  | Backend |  | The GraphQL operations on the user's REST and GraphQL collections, with import and export as JSON. | packages/hoppscotch-backend/src/user-collection | `[{"at": "packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts:43", "has": "export class UserCollectionResolver"}]` |  |  |  |  |  |  |  |
| Personal request API | servizio o API |  | Backend |  | The GraphQL operations on the requests saved in the user's collections. | packages/hoppscotch-backend/src/user-request | `[{"at": "packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts:32", "has": "export class UserRequestResolver"}]` |  |  |  |  |  |  |  |
| Personal environment API | servizio o API |  | Backend |  | The GraphQL operations on the user's environments and global environment. | packages/hoppscotch-backend/src/user-environment | `[{"at": "packages/hoppscotch-backend/src/user-environment/user-environments.resolver.ts:16", "has": "export class UserEnvironmentsResolver"}]` |  |  |  |  |  |  |  |
| History API | servizio o API |  | Backend |  | The GraphQL operations on the history of the requests the user sent. | packages/hoppscotch-backend/src/user-history | `[{"at": "packages/hoppscotch-backend/src/user-history/user-history.resolver.ts:18", "has": "export class UserHistoryResolver"}]` |  |  |  |  |  |  |  |
| User settings API | servizio o API |  | Backend |  | The GraphQL operations that save and read the user's preferences. | packages/hoppscotch-backend/src/user-settings | `[{"at": "packages/hoppscotch-backend/src/user-settings/user-settings.resolver.ts:17", "has": "export class UserSettingsResolver"}]` |  |  |  |  |  |  |  |
| Sort API | servizio o API |  | Backend |  | The mutations that reorder personal collections and those of a workspace. | packages/hoppscotch-backend/src/orchestration | `[{"at": "packages/hoppscotch-backend/src/orchestration/sort/sort-user-collection.resolver.ts:17", "has": "export class SortUserCollectionResolver"}]` |  |  |  |  |  |  |  |
| Health checks | servizio o API |  | Backend |  | The two routes that say whether the back end answers and reaches the database. | packages/hoppscotch-backend/src/health, packages/hoppscotch-backend/src/app.controller.ts | `[{"at": "packages/hoppscotch-backend/src/app.controller.ts:4", "has": "@Controller('ping')"}, {"at": "packages/hoppscotch-backend/src/health/health.controller.ts:10", "has": "@Controller('health')"}]` | GET /ping, GET /health |  |  |  |  |  |  |
| Outgoing e-mail | funzionalità |  | Backend |  | Builds the sign-in and invitation e-mails from Handlebars templates and hands them to the configured SMTP server. | packages/hoppscotch-backend/src/mailer | `[{"at": "packages/hoppscotch-backend/src/mailer/mailer.service.ts:52", "has": "nestMailerService.sendMail"}, {"at": "packages/hoppscotch-backend/src/mailer/mailer.module.ts:21", "has": "MAILER_SMTP_ENABLE"}]` |  |  |  |  |  |  |  |
| Weekly telemetry | lavoro a orario |  | Backend |  | Once a week, when the instance allows it, sends PostHog the number of users and of workspaces. | packages/hoppscotch-backend/src/posthog | `[{"at": "packages/hoppscotch-backend/src/posthog/posthog.service.ts:28", "has": "@Cron(CronExpression.EVERY_WEEK)"}]` |  |  |  |  |  |  |  |
| PubSub | coda |  | Backend |  | The in-memory channel services publish changes on, which GraphQL subscriptions deliver to connected clients. | packages/hoppscotch-backend/src/pubsub | `[{"at": "packages/hoppscotch-backend/src/pubsub/pubsub.service.ts:17", "has": "new LocalPubSub()"}]` |  |  |  |  |  |  |  |
| Workspace | entità |  | Database | Database | A shared workspace (in the code: team). | packages/hoppscotch-backend/prisma/schema.prisma::Team, store:postgres/Team | `[{"at": "packages/hoppscotch-backend/prisma/schema.prisma:41", "has": "model Team {"}]` |  |  |  |  |  |  |  |
| Workspace member | entità |  | Database | Database | The membership of a user in a workspace, with the role. | packages/hoppscotch-backend/prisma/schema.prisma::TeamMember, store:postgres/TeamMember | `[{"at": "packages/hoppscotch-backend/prisma/schema.prisma:52", "has": "model TeamMember {"}]` |  |  |  |  |  |  |  |
| Workspace invitation | entità |  | Database | Database | The invitation of an e-mail address to a workspace. | packages/hoppscotch-backend/prisma/schema.prisma::TeamInvitation, store:postgres/TeamInvitation | `[{"at": "packages/hoppscotch-backend/prisma/schema.prisma:63", "has": "model TeamInvitation {"}]` |  |  |  |  |  |  |  |
| Workspace collection | entità |  | Database | Database | A collection (folder of requests) of a workspace. | packages/hoppscotch-backend/prisma/schema.prisma::TeamCollection, store:postgres/TeamCollection | `[{"at": "packages/hoppscotch-backend/prisma/schema.prisma:76", "has": "model TeamCollection {"}]` |  |  |  |  |  |  |  |
| Workspace request | entità |  | Database | Database | A request saved in a collection of a workspace. | packages/hoppscotch-backend/prisma/schema.prisma::TeamRequest, store:postgres/TeamRequest | `[{"at": "packages/hoppscotch-backend/prisma/schema.prisma:94", "has": "model TeamRequest {"}]` |  |  |  |  |  |  |  |
| Workspace environment | entità |  | Database | Database | A set of variables shared in a workspace. | packages/hoppscotch-backend/prisma/schema.prisma::TeamEnvironment, store:postgres/TeamEnvironment | `[{"at": "packages/hoppscotch-backend/prisma/schema.prisma:111", "has": "model TeamEnvironment {"}]` |  |  |  |  |  |  |  |
| Registered user | entità |  | Database | Database | A user of the instance: e-mail, name, whether an administrator, hash of the refresh token, last sign-in. | packages/hoppscotch-backend/prisma/schema.prisma::User, store:postgres/User | `[{"at": "packages/hoppscotch-backend/prisma/schema.prisma:124", "has": "model User {"}]` |  |  |  |  |  |  |  |
| Provider account | entità |  | Database | Database | The link between a user and the account they sign in with (e-mail, Google, GitHub, Microsoft). | packages/hoppscotch-backend/prisma/schema.prisma::Account, store:postgres/Account | `[{"at": "packages/hoppscotch-backend/prisma/schema.prisma:150", "has": "model Account {"}]` |  |  |  |  |  |  |  |
| Verification token | entità |  | Database | Database | The expiring token of the sign-in link sent by e-mail. | packages/hoppscotch-backend/prisma/schema.prisma::VerificationToken, store:postgres/VerificationToken | `[{"at": "packages/hoppscotch-backend/prisma/schema.prisma:165", "has": "model VerificationToken {"}]` |  |  |  |  |  |  |  |
| User settings | entità |  | Database | Database | The app preferences saved per user. | packages/hoppscotch-backend/prisma/schema.prisma::UserSettings, store:postgres/UserSettings | `[{"at": "packages/hoppscotch-backend/prisma/schema.prisma:176", "has": "model UserSettings {"}]` |  |  |  |  |  |  |  |
| History entry | entità |  | Database | Database | A request the user sent, with a summary of its response. | packages/hoppscotch-backend/prisma/schema.prisma::UserHistory, store:postgres/UserHistory | `[{"at": "packages/hoppscotch-backend/prisma/schema.prisma:185", "has": "model UserHistory {"}]` |  |  |  |  |  |  |  |
| Personal environment | entità |  | Database | Database | A set of variables of the user, the global one included. | packages/hoppscotch-backend/prisma/schema.prisma::UserEnvironment, store:postgres/UserEnvironment | `[{"at": "packages/hoppscotch-backend/prisma/schema.prisma:197", "has": "model UserEnvironment {"}]` |  |  |  |  |  |  |  |
| Invited user | entità |  | Database | Database | An e-mail address an administrator invited to the instance. | packages/hoppscotch-backend/prisma/schema.prisma::InvitedUsers, store:postgres/InvitedUsers | `[{"at": "packages/hoppscotch-backend/prisma/schema.prisma:207", "has": "model InvitedUsers {"}]` |  |  |  |  |  |  |  |
| Personal request | entità |  | Database | Database | A request saved in a collection of the user. | packages/hoppscotch-backend/prisma/schema.prisma::UserRequest, store:postgres/UserRequest | `[{"at": "packages/hoppscotch-backend/prisma/schema.prisma:216", "has": "model UserRequest {"}]` |  |  |  |  |  |  |  |
| Personal collection | entità |  | Database | Database | A REST or GraphQL collection of the user. | packages/hoppscotch-backend/prisma/schema.prisma::UserCollection, store:postgres/UserCollection | `[{"at": "packages/hoppscotch-backend/prisma/schema.prisma:234", "has": "model UserCollection {"}]` |  |  |  |  |  |  |  |
| Mock server | entità |  | Database | Database | A mock server tied to a collection, with its subdomain and whether it is on. | packages/hoppscotch-backend/prisma/schema.prisma::MockServer, store:postgres/MockServer | `[{"at": "packages/hoppscotch-backend/prisma/schema.prisma:257", "has": "model MockServer {"}]` |  |  |  |  |  |  |  |
| Mock server log | entità |  | Database | Database | A request a mock server received, with the response it gave. | packages/hoppscotch-backend/prisma/schema.prisma::MockServerLog, store:postgres/MockServerLog | `[{"at": "packages/hoppscotch-backend/prisma/schema.prisma:279", "has": "model MockServerLog {"}]` |  |  |  |  |  |  |  |
| Mock server activity | entità |  | Database | Database | An action taken on a mock server (created, started, stopped, deleted). | packages/hoppscotch-backend/prisma/schema.prisma::MockServerActivity, store:postgres/MockServerActivity | `[{"at": "packages/hoppscotch-backend/prisma/schema.prisma:301", "has": "model MockServerActivity {"}]` |  |  |  |  |  |  |  |
| Shortcode | entità |  | Database | Database | The short link of a shared or embedded request. | packages/hoppscotch-backend/prisma/schema.prisma::Shortcode, store:postgres/Shortcode | `[{"at": "packages/hoppscotch-backend/prisma/schema.prisma:317", "has": "model Shortcode {"}]` |  |  |  |  |  |  |  |
| Instance configuration | entità |  | Database | Database | One entry of the instance's configuration (provider keys, SMTP, token secrets), encrypted where needed. | packages/hoppscotch-backend/prisma/schema.prisma::InfraConfig, store:postgres/InfraConfig | `[{"at": "packages/hoppscotch-backend/prisma/schema.prisma:330", "has": "model InfraConfig {"}, {"at": "packages/hoppscotch-backend/src/infra-config/helper.ts:97", "has": "prisma.infraConfig.findMany()"}]` |  |  |  |  |  |  |  |
| Personal access token | entità |  | Database | Database | A token the user created for the CLI. | packages/hoppscotch-backend/prisma/schema.prisma::PersonalAccessToken, store:postgres/PersonalAccessToken | `[{"at": "packages/hoppscotch-backend/prisma/schema.prisma:340", "has": "model PersonalAccessToken {"}]` |  |  |  |  |  |  |  |
| Infrastructure token | entità |  | Database | Database | A token an administrator created for the routes that automate the instance. | packages/hoppscotch-backend/prisma/schema.prisma::InfraToken, store:postgres/InfraToken | `[{"at": "packages/hoppscotch-backend/prisma/schema.prisma:352", "has": "model InfraToken {"}]` |  |  |  |  |  |  |  |
| Published documentation | entità |  | Database | Database | The published documentation of a collection, with slug and version. | packages/hoppscotch-backend/prisma/schema.prisma::PublishedDocs, store:postgres/PublishedDocs | `[{"at": "packages/hoppscotch-backend/prisma/schema.prisma:362", "has": "model PublishedDocs {"}]` |  |  |  |  |  |  |  |
| Admin login | schermata |  | Admin dashboard | Browser | The administrator's sign-in, with the same ways as the app (external providers or a link by e-mail). | packages/hoppscotch-sh-admin/src/pages/index.vue, packages/hoppscotch-sh-admin/src/pages/enter.vue, packages/hoppscotch-sh-admin/src/helpers/auth.ts, packages/hoppscotch-sh-admin/src/helpers/backend/rest/authQuery.ts | `[{"at": "packages/hoppscotch-sh-admin/src/pages/index.vue:13", "has": "<AppLogin />"}, {"at": "packages/hoppscotch-sh-admin/src/helpers/backend/rest/authQuery.ts:18", "has": "/auth/verify/admin"}]` |  |  |  |  |  |  |  |
| Dashboard | schermata |  | Admin dashboard | Browser | The page with the numbers of the instance: users, workspaces, requests, collections. | packages/hoppscotch-sh-admin/src/pages/dashboard.vue, packages/hoppscotch-sh-admin/src/components/dashboard | `[{"at": "packages/hoppscotch-sh-admin/src/pages/dashboard.vue:60", "has": "MetricsDocument"}]` |  |  |  |  |  |  |  |
| Users | schermata |  | Admin dashboard | Browser | The list of users and the page of one: invite, make administrator, remove. | packages/hoppscotch-sh-admin/src/pages/users/index.vue, packages/hoppscotch-sh-admin/src/pages/users/_id.vue, packages/hoppscotch-sh-admin/src/components/users | `[{"at": "packages/hoppscotch-sh-admin/src/pages/users/index.vue:321", "has": "UsersListV2Document"}, {"at": "packages/hoppscotch-sh-admin/src/pages/users/_id.vue:119", "has": "UserInfoDocument"}]` |  |  |  |  |  |  |  |
| Invited users | schermata |  | Admin dashboard | Browser | The list of pending invitations, with their revocation. | packages/hoppscotch-sh-admin/src/pages/users/invited.vue | `[{"at": "packages/hoppscotch-sh-admin/src/pages/users/invited.vue:181", "has": "InvitedUsersDocument"}]` |  |  |  |  |  |  |  |
| Instance workspaces | schermata |  | Admin dashboard | Browser | The list of every workspace and the page of one: members, invitations, deletion. | packages/hoppscotch-sh-admin/src/pages/teams/index.vue, packages/hoppscotch-sh-admin/src/pages/teams/_id.vue, packages/hoppscotch-sh-admin/src/components/teams | `[{"at": "packages/hoppscotch-sh-admin/src/pages/teams/index.vue:165", "has": "CreateTeamDocument"}]` |  |  |  |  |  |  |  |
| Instance settings | schermata |  | Admin dashboard | Browser | The configuration page: sign-in providers, SMTP, data sharing, limits, infrastructure tokens. | packages/hoppscotch-sh-admin/src/pages/settings.vue, packages/hoppscotch-sh-admin/src/components/settings, packages/hoppscotch-sh-admin/src/components/tokens, packages/hoppscotch-sh-admin/src/composables/useConfigHandler.ts | `[{"at": "packages/hoppscotch-sh-admin/src/pages/settings.vue:4", "has": "settings.settings"}]` |  |  |  |  |  |  |  |
| First-time setup | schermata |  | Admin dashboard | Browser | The path of the first start: choice of the sign-in ways and of SMTP, then the consent to share data. | packages/hoppscotch-sh-admin/src/pages/onboarding.vue, packages/hoppscotch-sh-admin/src/pages/setup.vue, packages/hoppscotch-sh-admin/src/components/onboarding, packages/hoppscotch-sh-admin/src/components/setup, packages/hoppscotch-sh-admin/src/composables/useOnboardingConfigHandler.ts | `[{"at": "packages/hoppscotch-sh-admin/src/pages/onboarding.vue:41", "has": "AuthSetup"}, {"at": "packages/hoppscotch-sh-admin/src/helpers/backend/rest/authQuery.ts:35", "has": "/onboarding/config"}]` |  |  |  |  |  |  |  |
| Launcher screen | schermata |  | Desktop app | Windows PC, Mac, Linux PC | The first window of the desktop app: loading state, choice of the instance, update. | packages/hoppscotch-desktop/src/views, packages/hoppscotch-desktop/src/router.ts, packages/hoppscotch-desktop/src/App.vue, packages/hoppscotch-desktop/src/components | `[{"at": "packages/hoppscotch-desktop/src/router.ts:12", "has": "is_portable_mode"}, {"at": "packages/hoppscotch-desktop/src/views/Home.vue:346", "has": "await load({"}]` |  |  |  |  |  |  |  |
| Instance loading | funzionalità |  | Desktop app |  | At start it downloads the web app bundle from the instance's server, or uses the one shipped with the app, and opens it in a window. | packages/hoppscotch-desktop/src/composables/useAppInitialization.ts, packages/hoppscotch-desktop/src/services/instance-store-migration.service.ts, packages/hoppscotch-desktop/src/services/persistence.service.ts | `[{"at": "packages/hoppscotch-desktop/src/composables/useAppInitialization.ts:233", "has": "download({ serverUrl: instance.serverUrl })"}]` |  |  |  |  |  |  |  |
| Native shell | funzionalità |  | Desktop app |  | The Rust process of the desktop app: windows, the commands the page calls, the backup of the data when the version changes, the plugins that load the bundle and send requests. | packages/hoppscotch-desktop/src-tauri/src/lib.rs, packages/hoppscotch-desktop/src-tauri/src/config.rs, packages/hoppscotch-desktop/src-tauri/src/logger.rs, packages/hoppscotch-desktop/src-tauri/src/backup.rs, packages/hoppscotch-desktop/src-tauri/src/webview, packages/hoppscotch-desktop/src-tauri/tauri.conf.json | `[{"at": "packages/hoppscotch-desktop/src-tauri/src/lib.rs:249", "has": "generate_handler!["}, {"at": "packages/hoppscotch-desktop/src-tauri/src/lib.rs:248", "has": "tauri_plugin_relay::init()"}]` |  |  |  |  |  |  |  |
| Desktop app update | funzionalità |  | Desktop app |  | Looks for a new version, downloads it, installs it and restarts the app. | packages/hoppscotch-desktop/src-tauri/src/updater.rs, packages/hoppscotch-desktop/src/services/updater.client.ts, packages/hoppscotch-desktop/src/utils/updater.ts, packages/hoppscotch-desktop/src/views/shared/UpdateFlow.vue | `[{"at": "packages/hoppscotch-desktop/src-tauri/src/updater.rs:94", "has": "updater.check()"}, {"at": "packages/hoppscotch-desktop/src/services/updater.client.ts:35", "has": "check_for_updates"}]` |  |  |  |  |  |  |  |
| Token receiver | servizio o API |  | Desktop app |  | The small server on a local port of the computer that receives the sign-in tokens from the browser and passes them to the app's window. | packages/hoppscotch-desktop/src-tauri/src/server.rs | `[{"at": "packages/hoppscotch-desktop/src-tauri/src/server.rs:104", "has": "/device-token"}]` | GET /device-token |  |  |  |  |  |  |
| Desktop app data folder | filesystem |  | Desktop app |  | The configuration folder on the computer: instances, the web app's store, backups by version, the registry of downloaded bundles, logs. | packages/hoppscotch-desktop/src-tauri/src/path.rs | `[{"at": "packages/hoppscotch-desktop/src-tauri/src/path.rs:27", "has": "join(\"store\")"}, {"at": "packages/hoppscotch-desktop/src-tauri/src/path.rs:40", "has": "join(\"backup\")"}]` |  |  |  |  |  |  |  |
| Registration code | schermata |  | Agent | Windows PC, Mac, Linux PC | The Agent's window that shows the six-digit code to copy into the web app. | packages/hoppscotch-agent/src/pages/otp.vue, packages/hoppscotch-agent/src/App.vue | `[{"at": "packages/hoppscotch-agent/src/pages/otp.vue:87", "has": "listen(\"authenticated\""}]` |  |  |  |  |  |  |  |
| Registrations | schermata |  | Agent | Windows PC, Mac, Linux PC | The Agent's window that lists the registered web apps. | packages/hoppscotch-agent/src/pages/registrations.vue | `[{"at": "packages/hoppscotch-agent/src/pages/registrations.vue:64", "has": "listen(\"show-registrations\""}]` |  |  |  |  |  |  |  |
| Agent local API | servizio o API |  | Agent |  | The HTTP server on 127.0.0.1:9119 the web app asks to register with and to send requests. | packages/hoppscotch-agent/src-tauri/src/route.rs, packages/hoppscotch-agent/src-tauri/src/controller.rs, packages/hoppscotch-agent/src-tauri/src/server.rs | `[{"at": "packages/hoppscotch-agent/src-tauri/src/route.rs:30", "has": ".route(\"/execute\", post(controller::execute))"}, {"at": "packages/hoppscotch-agent/src-tauri/src/server.rs:22", "has": "9119"}]` | GET /handshake, POST /receive-registration, POST /verify-registration, GET /registered-handshake, GET /registration, DELETE /registrations/:auth_key, POST /execute, POST /cancel/:req_id, POST /log-sink |  |  |  |  |  |  |
| Registration store | filesystem |  | Agent |  | The Agent's store file with the registered apps and their keys. | packages/hoppscotch-agent/src-tauri/src/state.rs | `[{"at": "packages/hoppscotch-agent/src-tauri/src/state.rs:51", "has": "store.set(REGISTRATIONS"}]` |  |  |  |  |  |  |  |
| Agent update | funzionalità |  | Agent |  | Looks for a new version of the Agent and installs it. | packages/hoppscotch-agent/src-tauri/src/updater.rs | `[{"at": "packages/hoppscotch-agent/src-tauri/src/updater.rs:13", "has": "updater.check()"}, {"at": "packages/hoppscotch-agent/src-tauri/tauri.conf.json:46", "has": "hoppscotch-agent.json"}]` |  |  |  |  |  |  |  |
| Test command | funzionalità |  | CLI |  | hopp test: reads a collection from a file or from the back end, sends its requests, runs the scripts and prints the outcome. | packages/hoppscotch-cli/src/commands/test.ts, packages/hoppscotch-cli/src/index.ts, packages/hoppscotch-cli/src/utils, packages/hoppscotch-cli/bin/hopp.js | `[{"at": "packages/hoppscotch-cli/src/commands/test.ts:97", "has": "collectionsRunner({"}]` |  |  |  |  |  |  |  |
| JUnit report | filesystem |  | CLI |  | The XML file with the outcome of the tests, written where the command's option says. | packages/hoppscotch-cli/src/utils/reporters/junit.ts | `[{"at": "packages/hoppscotch-cli/src/utils/reporters/junit.ts:163", "has": "fs.writeFileSync(resolvedExportPath"}]` |  |  |  |  |  |  |  |
| Bundle signing key | filesystem |  | Web bundle server |  | The file with the Ed25519 key that signs the bundle, created at first start in /data/webapp-server unless environment variables give the key. | packages/hoppscotch-selfhost-web/webapp-server/internal/crypto/keys.go | `[{"at": "packages/hoppscotch-selfhost-web/webapp-server/internal/crypto/keys.go:28", "has": "/data/webapp-server"}, {"at": "packages/hoppscotch-selfhost-web/webapp-server/internal/crypto/keys.go:112", "has": "os.WriteFile(path"}]` |  |  |  |  |  |  |  |
| Data schemas | altro |  | Shared libraries |  | The versioned types and schemas of requests, collections and environments, used by the web app, the CLI and the sandbox. | packages/hoppscotch-data | `[{"at": "packages/hoppscotch-data/package.json:2", "has": "@hoppscotch/data"}]` |  |  |  |  |  |  |  |
| Script sandbox | funzionalità |  | Shared libraries |  | The isolated environment that runs the scripts the user writes before a request and the tests after its response, in the browser and in Node. | packages/hoppscotch-js-sandbox | `[{"at": "packages/hoppscotch-common/src/helpers/RequestRunner.ts:27", "has": "@hoppscotch/js-sandbox/web"}, {"at": "packages/hoppscotch-cli/src/utils/pre-request.ts:13", "has": "@hoppscotch/js-sandbox/node"}]` |  |  |  |  |  |  |  |
| Kernel | funzionalità |  | Shared libraries |  | The layer that gives the app one interface in the browser and in the desktop app to send requests, keep state and open files. | packages/hoppscotch-kernel | `[{"at": "packages/hoppscotch-kernel/src/index.ts:43", "has": "window.__KERNEL_MODE__"}, {"at": "packages/hoppscotch-kernel/src/relay/impl/web/v/1.ts:209", "has": "axios(config)"}]` |  |  |  |  |  |  |  |
| GraphQL editor grammar | altro |  | Shared libraries |  | The Lezer grammar that highlights GraphQL in the app's editor. | packages/codemirror-lang-graphql | `[{"at": "packages/hoppscotch-common/package.json:38", "has": "@hoppscotch/codemirror-lang-graphql"}]` |  |  |  |  |  |  |  |
| User | attore | external |  |  | Who uses the app to try APIs, alone or in a workspace. |  | `[{"at": "packages/hoppscotch-common/src/components/http/Request.vue:365", "has": "runRESTRequest$(tab)"}]` |  | packages/hoppscotch-common/src/pages/index.vue, packages/hoppscotch-common/src/pages/enter.vue |  |  |  |  |  |
| Administrator | attore | external |  |  | Who runs an instance from the admin dashboard. |  | `[{"at": "packages/hoppscotch-backend/src/auth/auth.controller.ts:193", "has": "verify/admin"}]` |  | packages/hoppscotch-sh-admin/src/pages/dashboard.vue |  |  |  |  |  |
| Maintainer | attore | external |  |  | Who develops the project: starts the build workflows by hand and publishes versions with a tag. |  | `[{"at": ".github/workflows/release-push-docker.yml:7", "has": "workflow_dispatch"}]` |  | .github/workflows/build-hoppscotch-desktop.yml, .github/workflows/release-push-docker.yml |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The browser the web app and the admin dashboard run in. |  | `[{"at": "packages/hoppscotch-selfhost-web/index.html:27", "has": "src=\"/src/main.ts\""}]` |  | packages/hoppscotch-selfhost-web/index.html, packages/hoppscotch-sh-admin/index.html |  |  |  |  |  |
| Windows PC | dispositivo | external |  |  | A computer with Windows, where the desktop app, the Agent and the CLI run. |  | `[{"at": ".github/workflows/build-hoppscotch-desktop.yml:158", "has": "windows-latest"}]` |  | .github/workflows/build-hoppscotch-desktop.yml:158 |  |  |  |  |  |
| Mac | dispositivo | external |  |  | A computer with macOS, where the desktop app, the Agent and the CLI run. |  | `[{"at": ".github/workflows/build-hoppscotch-desktop.yml:266", "has": "macos-latest"}]` |  | .github/workflows/build-hoppscotch-desktop.yml:266 |  |  |  |  |  |
| Linux PC | dispositivo | external |  |  | A computer with Linux, where the desktop app, the Agent and the CLI run. |  | `[{"at": ".github/workflows/build-hoppscotch-desktop.yml:57", "has": "ubuntu-24.04"}]` |  | .github/workflows/build-hoppscotch-desktop.yml:57 |  |  |  |  |  |
| Postgres | database | external |  |  | The PostgreSQL server that hosts the database: a container of the compose file or a server the installer provides. |  | `[{"at": "docker-compose.yml:148", "has": "image: postgres:15"}]` |  | docker-compose.yml:148, packages/hoppscotch-backend/prisma/schema.prisma:7 | postgresql | provider | database engine | Prisma connection to the address in DATABASE_URL |  |
| SMTP server | servizio o API | external |  |  | The installation's mail server, configured from the dashboard, that delivers sign-in and invitation e-mails. |  | `[{"at": "packages/hoppscotch-backend/src/mailer/mailer.module.ts:39", "has": "transport: transportOption"}]` |  | packages/hoppscotch-backend/src/mailer/mailer.module.ts:38, packages/hoppscotch-backend/src/mailer/helper.ts |  | provider | outgoing e-mail | mail protocol |  |
| Google OAuth | autenticazione | external |  |  | Google's sign-in service. |  | `[{"at": "packages/hoppscotch-backend/src/auth/strategies/google.strategy.ts:1", "has": "passport-google-oauth20"}]` |  | packages/hoppscotch-backend/src/auth/strategies/google.strategy.ts:1 | google.oauth | provider | sign-in with a Google account | OAuth 2 redirect and callback |  |
| GitHub OAuth | autenticazione | external |  |  | GitHub's sign-in service. |  | `[{"at": "packages/hoppscotch-backend/src/auth/strategies/github.strategy.ts:1", "has": "passport-github2"}]` |  | packages/hoppscotch-backend/src/auth/strategies/github.strategy.ts:1 | github.oauth | provider | sign-in with a GitHub account | OAuth 2 redirect and callback |  |
| Microsoft OAuth | autenticazione | external |  |  | Microsoft's sign-in service. |  | `[{"at": "packages/hoppscotch-backend/src/auth/strategies/microsoft.strategy.ts:1", "has": "passport-microsoft"}]` |  | packages/hoppscotch-backend/src/auth/strategies/microsoft.strategy.ts:1 | microsoft.oauth | provider | sign-in with a Microsoft account | OAuth 2 redirect and callback |  |
| PostHog | servizio o API | external |  |  | The analytics service an instance sends its numbers to every week, when it allows it. |  | `[{"at": "packages/hoppscotch-backend/src/posthog/posthog.service.ts:23", "has": "https://eu.posthog.com"}]` |  | packages/hoppscotch-backend/src/posthog/posthog.service.ts:23 | posthog | provider | telemetry of the instance | event sent with the posthog-node library |  |
| Proxyscotch | servizio o API | external |  |  | The proxy (proxy.hoppscotch.io by default, or one's own) that forwards the user's requests to their API. |  | `[{"at": ".env.example:21", "has": "https://proxy.hoppscotch.io"}]` |  | .env.example:21, packages/hoppscotch-common/src/platform/std/kernel-interceptors/proxy/index.ts:313 |  | provider | request proxy that gets round the browser's limits | HTTP request that carries the request to forward |  |
| User's API | servizio o API | external |  |  | Any API the user tries with the app or with the CLI. |  | `[{"at": "packages/hoppscotch-kernel/src/relay/impl/web/v/1.ts:209", "has": "axios(config)"}]` |  | packages/hoppscotch-kernel/src/relay/impl/web/v/1.ts:209, packages/hoppscotch-common/src/helpers/realtime/WSConnection.ts:33 |  | piattaforma di integrazione | target of the requests the user composes | HTTP, GraphQL, WebSocket, SSE, Socket.IO and MQTT to the address the user writes |  |
| Browser extension | funzionalità | unseen |  |  | Hoppscotch's browser extension, which sends requests in place of the page. |  | `[{"at": "packages/hoppscotch-common/src/platform/std/kernel-interceptors/extension/index.ts:372", "has": "__POSTWOMAN_EXTENSION_HOOK__.sendRequest"}]` |  | packages/hoppscotch-common/src/platform/std/kernel-interceptors/extension/index.ts:372 |  |  |  |  | another repository (hoppscotch/hoppscotch-extension): only the code that calls it is here |
| Update server | servizio o API | external |  |  | The site releases.hoppscotch.com the two apps read to learn whether a new version exists. |  | `[{"at": "packages/hoppscotch-desktop/src-tauri/tauri.conf.json:56", "has": "releases.hoppscotch.com"}]` |  | packages/hoppscotch-desktop/src-tauri/tauri.conf.json:56, packages/hoppscotch-agent/src-tauri/tauri.conf.json:46 |  | provider | distribution of new versions of the desktop app and the Agent | JSON manifest read by Tauri's updater |  |
| GitHub Actions | servizio o API | external |  |  | The service that runs the project's workflows. |  | `[{"at": ".github/workflows/tests.yml:12", "has": "runs-on: ubuntu-latest"}]` |  | .github/workflows/tests.yml | github.actions | provider | runs tests, builds and releases | workflows in the repository |  |
| GitHub Gist API | servizio o API | external |  |  | GitHub's gists, which collections and environments are imported from. |  | `[{"at": "packages/hoppscotch-common/src/helpers/import-export/import/import-sources/GistSource.ts:57", "has": "https://api.github.com/gists/"}]` |  | packages/hoppscotch-common/src/helpers/import-export/import/import-sources/GistSource.ts:57, packages/hoppscotch-common/src/helpers/gist.ts:12 | github | piattaforma di integrazione | source of collections and environments to import | one-off read of a gist by its id |  |
| Newsletter service | servizio o API | external |  |  | The Listmonk server of Hoppscotch's makers, which an administrator can subscribe to at the first start. |  | `[{"at": "packages/hoppscotch-sh-admin/src/helpers/axiosConfig.ts:23", "has": "https://listmonk.hoppscotch.com/api/public"}]` |  | packages/hoppscotch-sh-admin/src/helpers/axiosConfig.ts:23 |  | provider | mailing list of the makers of Hoppscotch | one HTTP request from the administrator's browser |  |
| Docker Hub | servizio o API | external |  |  | The registry the release publishes the four images to (back end, app, dashboard, all-in-one). |  | `[{"at": ".github/workflows/release-push-docker.yml:1", "has": "Push containers to Docker Hub on release"}]` |  | .github/workflows/release-push-docker.yml | docker-hub | provider | registry of the container images | images pushed by the release workflow |  |

## 4. Flows

### Sign-in with an e-mail link

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Login, Auth API, Registered user, Verification token, Outgoing e-mail, SMTP server, Local store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login | the e-mail form is submitted |
| evento del sistema operativo | Login | the link of the e-mail is opened |

**Effects**

| kind | node | what |
| --- | --- | --- |
| emitted event | SMTP server | the e-mail with the link is sent |
| state change | Local store | the user is signed in on this device |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Login | e-mail address | attiva | packages/hoppscotch-common/src/components/firebase/Login.vue:47 | @submit.prevent="signInWithEmail" |
| 2 | Login | Auth API | e-mail address and origin | chiama | packages/hoppscotch-selfhost-web/src/platform/auth/web/index.ts:177 | /auth/signin |
| 3 | Login | Local store | device identifier of the answer | scrive | packages/hoppscotch-selfhost-web/src/platform/auth/web/index.ts:188 | "deviceIdentifier" |
| 4 | Registered user | Auth API | user with the address | legge | packages/hoppscotch-backend/src/auth/auth.service.ts:214 | findUserByEmail |
| 5 | Auth API | Registered user | new user for an unknown address | scrive | packages/hoppscotch-backend/src/auth/auth.service.ts:217 | createUserViaMagicLink |
| 6 | Auth API | Verification token | new token with its device identifier and expiry | scrive | packages/hoppscotch-backend/src/auth/auth.service.ts:64 | verificationToken.create |
| 7 | Auth API | Outgoing e-mail | sign-in link | chiama | packages/hoppscotch-backend/src/auth/auth.service.ts:238 | mailerService.sendEmail |
| 8 | Outgoing e-mail | SMTP server | e-mail with the sign-in link | trasferisce | packages/hoppscotch-backend/src/mailer/mailer.service.ts:52 | nestMailerService.sendMail |
| 9 | User | Login | link opened from the e-mail | attiva | packages/hoppscotch-common/src/pages/enter.vue:66 | processMagicLink |
| 10 | Login | Auth API | token of the link and device identifier | chiama | packages/hoppscotch-selfhost-web/src/platform/auth/web/index.ts:309 | /auth/verify |
| 11 | Verification token | Auth API | token to check | legge | packages/hoppscotch-backend/src/auth/auth.service.ts:83 | verificationToken.findUniqueOrThrow |
| 12 | Auth API | Verification token | token already used | scrive | packages/hoppscotch-backend/src/auth/auth.service.ts:164 | verificationToken.delete |
| 13 | Auth API | Login | access and refresh token cookies | trasferisce | packages/hoppscotch-backend/src/auth/helper.ts:57 | res.cookie(AuthTokenType.ACCESS_TOKEN |
| 14 | Login | Local store | signed-in user | scrive | packages/hoppscotch-selfhost-web/src/platform/auth/web/index.ts:89 | setLocalConfig("login_state" |

### Sign-in with an external provider

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Login, Auth API, Google OAuth, GitHub OAuth, Microsoft OAuth, Registered user, Provider account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login | a provider's button is pressed |
| rotta | Auth API | the provider calls GET /v1/auth/{provider}/callback |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Login | the user is signed in |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Login | chosen provider | attiva | packages/hoppscotch-common/src/components/firebase/Login.vue:27 | @click="provider.action" |
| 2 | Login | Auth API | navigation to the provider's route | chiama | packages/hoppscotch-selfhost-web/src/platform/auth/web/index.ts:33 | /auth/google |
| 3 | Auth API | Google OAuth | authorisation request | trasferisce | packages/hoppscotch-backend/src/auth/auth.controller.ts:105 | @Get('google') |
| 4 | Google OAuth | Auth API | profile of the account | chiama | packages/hoppscotch-backend/src/auth/auth.controller.ts:113 | google/callback |
| 5 | Auth API | GitHub OAuth | authorisation request | trasferisce | packages/hoppscotch-backend/src/auth/auth.controller.ts:132 | @Get('github') |
| 6 | GitHub OAuth | Auth API | profile of the account | chiama | packages/hoppscotch-backend/src/auth/auth.controller.ts:140 | github/callback |
| 7 | Auth API | Microsoft OAuth | authorisation request | trasferisce | packages/hoppscotch-backend/src/auth/auth.controller.ts:159 | @Get('microsoft') |
| 8 | Microsoft OAuth | Auth API | profile of the account | chiama | packages/hoppscotch-backend/src/auth/auth.controller.ts:167 | microsoft/callback |
| 9 | Auth API | Registered user | new user for an unknown e-mail address | scrive | packages/hoppscotch-backend/src/auth/strategies/google.strategy.ts:52 | createUserSSO |
| 10 | Auth API | Provider account | account of the provider for the user | scrive | packages/hoppscotch-backend/src/auth/strategies/google.strategy.ts:81 | createProviderAccount |
| 11 | Auth API | Login | token cookies and redirect to the app | trasferisce | packages/hoppscotch-backend/src/auth/helper.ts:81 | redirect(redirectUrl) |

### Refresh of the session tokens

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | Login, Auth API, Registered user |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Auth API | GET /v1/auth/refresh, called when the access token has expired |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Login | the session goes on with new tokens |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Login | Auth API | refresh token cookie | chiama | packages/hoppscotch-selfhost-web/src/platform/auth/web/index.ts:155 | /auth/refresh |
| 2 | Registered user | Auth API | stored hash of the refresh token | legge | packages/hoppscotch-backend/src/auth/auth.service.ts:344 | argon2.verify |
| 3 | Auth API | Registered user | hash of the new refresh token | scrive | packages/hoppscotch-backend/src/auth/auth.service.ts:116 | updateUserRefreshToken |
| 4 | Auth API | Login | new pair of token cookies | trasferisce | packages/hoppscotch-backend/src/auth/helper.ts:63 | AuthTokenType.REFRESH_TOKEN |

### Sign-in from the desktop app

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Login, Native shell, Device login, Auth API, Token receiver, Local store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login | sign-in is asked in the desktop app |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Login | the desktop app holds the session tokens |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Login | sign-in started in the desktop window | attiva | packages/hoppscotch-selfhost-web/src/components/Login.vue:80 | await openLink(openURL) |
| 2 | Login | Native shell | port of the token receiver | chiama | packages/hoppscotch-selfhost-web/src/components/Login.vue:75 | invoke<number>("hopp_auth_port") |
| 3 | Login | Device login | page opened in the browser with the return address | attiva | packages/hoppscotch-selfhost-web/src/components/Login.vue:78 | /device-login?redirect_uri= |
| 4 | Device login | Auth API | return address, with the browser's session cookies | chiama | packages/hoppscotch-selfhost-web/src/pages/device-login.vue:130 | /auth/desktop?redirect_uri= |
| 5 | Device login | Token receiver | access and refresh tokens | chiama | packages/hoppscotch-selfhost-web/src/pages/device-login.vue:145 | ?access_token= |
| 6 | Token receiver | Login | tokens, as a window event | attiva | packages/hoppscotch-desktop/src-tauri/src/server.rs:36 | hopp_auth://token |
| 7 | Login | Local store | access and refresh tokens | scrive | packages/hoppscotch-selfhost-web/src/components/Login.vue:96 | persistenceService.setLocalConfig( |

### Sign-in of the administrator

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Administrator, Admin login, Auth API, Registered user |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin login | the sign-in form of the dashboard is used |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Admin login | the dashboard opens for an administrator |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin login | e-mail address or provider | attiva | packages/hoppscotch-sh-admin/src/pages/index.vue:13 | <AppLogin /> |
| 2 | Admin login | Auth API | e-mail address with origin admin | chiama | packages/hoppscotch-sh-admin/src/helpers/backend/rest/authQuery.ts:21 | /auth/signin?origin=admin |
| 3 | Admin login | Auth API | check of the administrator role | chiama | packages/hoppscotch-sh-admin/src/helpers/backend/rest/authQuery.ts:18 | /auth/verify/admin |
| 4 | Auth API | Registered user | administrator flag of the first user | scrive | packages/hoppscotch-backend/src/auth/auth.service.ts:376 | makeAdmin |

### Creation of a personal access token

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Access tokens, Personal access token API, Personal access token |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Access tokens | a new token is asked |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Personal access token | the token exists and can be used by the CLI |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Access tokens | label and expiry | attiva | packages/hoppscotch-common/src/components/accessTokens/index.vue:127 | axios.post(endpoint |
| 2 | Access tokens | Personal access token API | label and expiry | chiama | packages/hoppscotch-common/src/components/accessTokens/index.vue:69 | /access-tokens |
| 3 | Personal access token API | Personal access token | new token | scrive | packages/hoppscotch-backend/src/access-token/access-token.service.ts:86 | personalAccessToken.create |

### Registration of the web app with the Agent

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Interceptors, Agent local API, Registration code, Registration store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Interceptors | the Agent is chosen as interceptor and the code is typed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Registration store | the web app is registered and may send requests through the Agent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Interceptors | request to register with the Agent | attiva | packages/hoppscotch-common/src/platform/std/kernel-interceptors/agent/store.ts:218 | axios.post( |
| 2 | Interceptors | Agent local API | registration request | chiama | packages/hoppscotch-common/src/platform/std/kernel-interceptors/agent/store.ts:219 | /receive-registration |
| 3 | Agent local API | Registration code | six-digit code | attiva | packages/hoppscotch-agent/src-tauri/src/controller.rs:71 | registration-received |
| 4 | User | Interceptors | code read in the Agent's window | attiva | packages/hoppscotch-common/src/platform/std/kernel-interceptors/agent/store.ts:235 | axios.post( |
| 5 | Interceptors | Agent local API | code and public key | chiama | packages/hoppscotch-common/src/platform/std/kernel-interceptors/agent/store.ts:236 | /verify-registration |
| 6 | Agent local API | Registration store | registered app and its key | scrive | packages/hoppscotch-agent/src-tauri/src/controller.rs:151 | state.update_registrations |

### Sending of a REST request

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, REST, Request execution, Script sandbox, Interceptors, Kernel, User's API, Agent local API, Browser extension, Native shell, Local store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | REST | Send is pressed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | REST | response and test results are shown |
| state change | Local store | the request is in the history |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | REST | composed request | attiva | packages/hoppscotch-common/src/components/http/Request.vue:365 | runRESTRequest$(tab) |
| 2 | REST | Request execution | request of the open tab | chiama | packages/hoppscotch-common/src/components/http/Request.vue:365 | runRESTRequest$(tab) |
| 3 | Request execution | Script sandbox | pre-request script and environment | chiama | packages/hoppscotch-common/src/helpers/RequestRunner.ts:403 | runPreRequestScript |
| 4 | Request execution | Interceptors | request to send | chiama | packages/hoppscotch-common/src/helpers/network.ts:48 | service.execute(kernelRequest) |
| 5 | Interceptors | Kernel | request, with the browser interceptor | chiama | packages/hoppscotch-common/src/platform/std/kernel-interceptors/browser/index.ts:58 | Relay.execute(processedRequest) |
| 6 | Kernel | User's API | HTTP request from the page | chiama | packages/hoppscotch-kernel/src/relay/impl/web/v/1.ts:209 | axios(config) |
| 7 | Interceptors | Agent local API | encrypted request, with the Agent interceptor | chiama | packages/hoppscotch-common/src/platform/std/kernel-interceptors/agent/index.ts:171 | http://localhost:9119/execute |
| 8 | Agent local API | User's API | HTTP request sent from the computer | chiama | packages/hoppscotch-agent/src-tauri/src/controller.rs:249 | relay::execute(request) |
| 9 | Interceptors | Browser extension | request, with the extension interceptor | chiama | packages/hoppscotch-common/src/platform/std/kernel-interceptors/extension/index.ts:372 | __POSTWOMAN_EXTENSION_HOOK__.sendRequest |
| 10 | Interceptors | Kernel | request, with the native interceptor of the desktop app | chiama | packages/hoppscotch-common/src/platform/std/kernel-interceptors/native/index.ts:222 | Relay.execute(postProcessedRequest) |
| 11 | Kernel | Native shell | request for the relay plugin | chiama | packages/hoppscotch-kernel/src/relay/impl/desktop/v/1.ts:156 | execute(pluginRequest) |
| 12 | Native shell | User's API | HTTP request sent natively | chiama | packages/hoppscotch-desktop/src-tauri/src/lib.rs:248 | tauri_plugin_relay::init() |
| 13 | Request execution | Script sandbox | test script and response | chiama | packages/hoppscotch-common/src/helpers/RequestRunner.ts:450 | runTestScript |
| 14 | Request execution | Local store | completed request for the history | scrive | packages/hoppscotch-common/src/helpers/RequestRunner.ts:635 | executedResponses$.next(res) |

### Forwarding of a request through the proxy

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | User, REST, Request execution, Interceptors, Proxyscotch |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | REST | Send is pressed with the proxy interceptor selected |

**Effects**

| kind | node | what |
| --- | --- | --- |
| emitted event | Proxyscotch | the proxy forwards the request to the user's API and returns its response |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | REST | composed request, with the proxy chosen as interceptor | attiva | packages/hoppscotch-common/src/components/http/Request.vue:365 | runRESTRequest$(tab) |
| 2 | REST | Request execution | request of the open tab | chiama | packages/hoppscotch-common/src/components/http/Request.vue:365 | runRESTRequest$(tab) |
| 3 | Request execution | Interceptors | request to send | chiama | packages/hoppscotch-common/src/helpers/network.ts:48 | service.execute(kernelRequest) |
| 4 | Interceptors | Proxyscotch | request wrapped for the proxy, sent to the proxy's URL through the kernel's relay | chiama | packages/hoppscotch-common/src/platform/std/kernel-interceptors/proxy/index.ts:313 | Relay.execute(proxyRelayRequest) |

### Running of a GraphQL operation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, GraphQL, Request execution, Interceptors, Kernel, User's API, Local store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | GraphQL | Connect or Run is pressed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | GraphQL | schema and response are shown |
| state change | Local store | the operation is in the GraphQL history |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | GraphQL | address of the endpoint | attiva | packages/hoppscotch-common/src/components/graphql/Request.vue:110 | connect({ |
| 2 | GraphQL | Request execution | query, variables and headers | chiama | packages/hoppscotch-common/src/components/graphql/RequestOptions.vue:151 | runGQLOperation |
| 3 | Request execution | Interceptors | introspection query | chiama | packages/hoppscotch-common/src/helpers/graphql/connection.ts:300 | kernelInterceptorService.execute(kernelRequest) |
| 4 | Request execution | Interceptors | operation to run | chiama | packages/hoppscotch-common/src/helpers/graphql/connection.ts:461 | kernelInterceptorService.execute(kernelRequest) |
| 5 | Interceptors | Kernel | request | chiama | packages/hoppscotch-common/src/platform/std/kernel-interceptors/browser/index.ts:58 | Relay.execute(processedRequest) |
| 6 | Kernel | User's API | GraphQL request over HTTP | chiama | packages/hoppscotch-kernel/src/relay/impl/web/v/1.ts:209 | axios(config) |
| 7 | Request execution | User's API | GraphQL subscription over a WebSocket | chiama | packages/hoppscotch-common/src/helpers/graphql/connection.ts:605 | new WebSocket(wsUrl, "graphql-ws") |
| 8 | Request execution | Local store | GraphQL history entry | scrive | packages/hoppscotch-common/src/helpers/graphql/connection.ts:675 | addGraphqlHistoryEntry( |

### Realtime connection to a server

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, WebSocket, SSE, Socket.IO, MQTT, User's API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | WebSocket | Connect is pressed in the WebSocket tab |
| controllo dell'interfaccia | SSE | Start is pressed in the SSE tab |
| controllo dell'interfaccia | Socket.IO | Connect is pressed in the Socket.IO tab |
| controllo dell'interfaccia | MQTT | Connect is pressed in the MQTT tab |

**Effects**

| kind | node | what |
| --- | --- | --- |
| emitted event | User's API | a live connection is open and its messages fill the tab's log |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | WebSocket | address and protocols | attiva | packages/hoppscotch-common/src/pages/realtime/websocket.vue:372 | socket.value.connect |
| 2 | WebSocket | User's API | WebSocket connection and messages | chiama | packages/hoppscotch-common/src/helpers/realtime/WSConnection.ts:33 | new WebSocket(url, protocols) |
| 3 | User | SSE | address and event type | attiva | packages/hoppscotch-common/src/pages/realtime/sse.vue:192 | sse.value.start |
| 4 | SSE | User's API | request for the event stream | chiama | packages/hoppscotch-common/src/helpers/realtime/SSEConnection.ts:34 | new EventSource(url) |
| 5 | User | Socket.IO | address, path and client version | attiva | packages/hoppscotch-common/src/pages/realtime/socketio.vue:433 | socket.connect({ |
| 6 | Socket.IO | User's API | Socket.IO connection and events | chiama | packages/hoppscotch-common/src/helpers/realtime/SIOClients.ts:26 | ClientV4(url, opts) |
| 7 | User | MQTT | broker address and client id | attiva | packages/hoppscotch-common/src/pages/realtime/mqtt.vue:398 | socket.value.connect |
| 8 | MQTT | User's API | MQTT connection, publications and subscriptions | chiama | packages/hoppscotch-common/src/helpers/realtime/MQTTConnection.ts:70 | new Paho.Client( |

### Running of a GraphQL operation in a tab of the main page

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, REST, Request execution, Interceptors, User's API, Local store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | REST | Connect or Run is pressed in a GraphQL tab |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | REST | schema and response are shown in the tab |
| state change | Local store | the operation is in the GraphQL history |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | REST | query of a GraphQL tab | attiva | packages/hoppscotch-common/src/pages/index.vue:107 | <GqlRequestTab |
| 2 | REST | Request execution | query, variables and headers | chiama | packages/hoppscotch-common/src/components/gql/RequestOptions.vue:282 | gqlTabConn.runTabGQLOperation( |
| 3 | REST | Request execution | address of the endpoint, for its schema | chiama | packages/hoppscotch-common/src/components/gql/Request.vue:266 | gqlTabConn.connectTab( |
| 4 | Request execution | Interceptors | introspection query | chiama | packages/hoppscotch-common/src/services/gql-tab-connection.service.ts:808 | this.interceptorService.execute(kernelRequest) |
| 5 | Request execution | Interceptors | operation to run | chiama | packages/hoppscotch-common/src/services/gql-tab-connection.service.ts:1233 | this.interceptorService.execute(kernelRequest) |
| 6 | Request execution | User's API | GraphQL subscription over a WebSocket | chiama | packages/hoppscotch-common/src/services/gql-tab-connection.service.ts:1420 | new WebSocket(wsUrl |
| 7 | Request execution | Local store | GraphQL history entry | scrive | packages/hoppscotch-common/src/services/gql-tab-connection.service.ts:1739 | addGraphqlHistoryEntry( |

### Run of a collection in the app

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, REST, Request execution, Script sandbox, Interceptors |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | REST | Run is confirmed on a collection |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | REST | a tab shows the outcome of every request and test |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | REST | collection, environment and number of iterations | attiva | packages/hoppscotch-common/src/components/http/test/RunnerModal.vue:353 | @click="runTests" |
| 2 | REST | Request execution | collection to run | chiama | packages/hoppscotch-common/src/components/http/test/Runner.vue:504 | testRunnerService.runTests( |
| 3 | Request execution | Script sandbox | scripts of each request | chiama | packages/hoppscotch-common/src/helpers/RequestRunner.ts:403 | runPreRequestScript |
| 4 | Request execution | Interceptors | each request of the collection | chiama | packages/hoppscotch-common/src/helpers/network.ts:48 | service.execute(kernelRequest) |

### Running of an embedded request

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Embedded request, Shortcode API, Shortcode, Request execution |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Embedded request | a page that embeds /e/:id is opened |
| controllo dell'interfaccia | Embedded request | Send is pressed in the embed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Embedded request | the shared request and its response are shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Embedded request | Shortcode API | short code | chiama | packages/hoppscotch-common/src/pages/e/_id.vue:107 | query: ResolveShortcodeDocument |
| 2 | Shortcode | Shortcode API | request of the code | legge | packages/hoppscotch-backend/src/shortcode/shortcode.service.ts:102 | prisma.shortcode.findFirstOrThrow |
| 3 | User | Embedded request | request sent from the embed | attiva | packages/hoppscotch-common/src/components/embeds/Request.vue:103 | runRESTRequest$(tab, { isolatedEnvs: true }) |
| 4 | Embedded request | Request execution | shared request, without the visitor's environments | chiama | packages/hoppscotch-common/src/components/embeds/Request.vue:103 | runRESTRequest$(tab, { isolatedEnvs: true }) |

### OAuth 2 token for a request

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, REST, OAuth redirect, Local store, User's API, Interceptors |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | REST | Generate token is pressed, with the authorisation code grant |
| rotta | OAuth redirect | the authorisation server returns to /oauth |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | REST | the request carries the token |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | REST | OAuth 2 settings of the request | attiva | packages/hoppscotch-common/src/components/http/authorization/OAuth2.vue:530 | @click="generateOAuthToken()" |
| 2 | REST | Local store | settings to find again after the redirect | scrive | packages/hoppscotch-common/src/components/http/authorization/OAuth2.vue:800 | "oauth_temp_config" |
| 3 | OAuth redirect | User's API | navigation to the authorisation server | trasferisce | packages/hoppscotch-common/src/services/oauth/flows/authCode.ts:218 | window.location.assign(url.toString()) |
| 4 | User's API | OAuth redirect | authorisation code | trasferisce | packages/hoppscotch-common/src/pages/oauth.vue:85 | routeOAuthRedirect() |
| 5 | Local store | OAuth redirect | settings saved before the redirect | legge | packages/hoppscotch-common/src/pages/oauth.vue:72 | getLocalConfig("oauth_temp_config") |
| 6 | OAuth redirect | Interceptors | code to exchange for the token | chiama | packages/hoppscotch-common/src/services/oauth/flows/authCode.ts:264 | interceptorService.execute({ |
| 7 | OAuth redirect | REST | access token, in the request of the open tab | attiva | packages/hoppscotch-common/src/pages/oauth.vue:137 | router.push(routeToRedirect) |

### Import of a collection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, REST, Import from URL, Interceptors, GitHub Gist API, User's API, Local store, Sync, Personal collection API, Personal collection |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | REST | Import is chosen in the collections |
| evento del sistema operativo | Import from URL | a link /import?type=…&url=… is opened |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Local store | the imported collections are in the app |
| state change | Personal collection | the imported collections of a signed-in user are in the database |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | REST | file of a collection | attiva | packages/hoppscotch-common/src/components/collections/ImportExport.vue:302 | component: FileSource({ |
| 2 | User | REST | address of a gist | attiva | packages/hoppscotch-common/src/components/collections/ImportExport.vue:563 | component: GistSource({ |
| 3 | Import from URL | Interceptors | request for the gist | chiama | packages/hoppscotch-common/src/helpers/import-export/import/import-sources/GistSource.ts:55 | interceptorService.execute({ |
| 4 | Interceptors | GitHub Gist API | request for the gist | chiama | packages/hoppscotch-common/src/helpers/import-export/import/import-sources/GistSource.ts:57 | https://api.github.com/gists/ |
| 5 | REST | Sync | collections to import, of a signed-in user | chiama | packages/hoppscotch-common/src/components/collections/ImportExport.vue:148 | sync.collections.importToPersonalWorkspace( |
| 6 | REST | Local store | collections to import, of a guest | scrive | packages/hoppscotch-common/src/components/collections/ImportExport.vue:154 | appendRESTCollections( |
| 7 | Sync | Personal collection API | collections as JSON | chiama | packages/hoppscotch-common/src/lib/sync/collections/import.ts:46 | importUserCollectionsFromJSON( |
| 8 | Personal collection API | Personal collection | imported collections | scrive | packages/hoppscotch-backend/src/user-collection/user-collection.service.ts:1183 | tx.userCollection.create({ |
| 9 | User | Import from URL | link /import with the address and the format | attiva | packages/hoppscotch-common/src/pages/import.vue:103 | importCollections(url, type) |
| 10 | Import from URL | User's API | request for the collection | chiama | packages/hoppscotch-common/src/pages/import.vue:136 | axios.get(url |
| 11 | Import from URL | Local store | imported collections | scrive | packages/hoppscotch-common/src/pages/import.vue:129 | appendRESTCollections( |

### Creation of a workspace

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Workspaces, Backend client, Workspace API, Workspace, Workspace member |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Workspaces | a new workspace is saved |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Workspace | the workspace exists, with its creator as owner |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Workspaces | name of the workspace | attiva | packages/hoppscotch-common/src/components/teams/Add.vue:75 | TE.chainW(createTeam) |
| 2 | Workspaces | Backend client | name of the workspace | chiama | packages/hoppscotch-common/src/components/teams/Add.vue:75 | TE.chainW(createTeam) |
| 3 | Backend client | Workspace API | createTeam mutation | chiama | packages/hoppscotch-common/src/helpers/backend/gql/mutations/CreateTeam.graphql:2 | createTeam(name: $name) |
| 4 | Workspace API | Workspace | new workspace | scrive | packages/hoppscotch-backend/src/team/team.service.ts:249 | prisma.team.create |
| 5 | Workspace API | Workspace member | its creator, as owner | scrive | packages/hoppscotch-backend/src/team/team.service.ts:253 | create: { |

### Creation of a workspace environment

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, REST, Backend client, Workspace environment API, Workspace environment, PubSub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | REST | a new environment is saved in a workspace |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Workspace environment | the members of the workspace share the environment |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | REST | name and variables | attiva | packages/hoppscotch-common/src/components/environments/teams/Details.vue:575 | createTeamEnvironment( |
| 2 | REST | Backend client | name, variables and workspace | chiama | packages/hoppscotch-common/src/components/environments/teams/Details.vue:575 | createTeamEnvironment( |
| 3 | Backend client | Workspace environment API | createTeamEnvironment mutation | chiama | packages/hoppscotch-common/src/helpers/backend/gql/mutations/CreateTeamEnvironment.graphql:6 | createTeamEnvironment(variables: $variables |
| 4 | Workspace environment API | Workspace environment | environment | scrive | packages/hoppscotch-backend/src/team-environments/team-environments.service.ts:78 | prisma.teamEnvironment.create |
| 5 | Workspace environment API | PubSub | environment created, for the other members | trasferisce | packages/hoppscotch-backend/src/team-environments/team-environments.service.ts:88 | this.pubsub.publish( |

### Search in a workspace's collections

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, REST, Workspace collection API, Workspace collection |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | REST | a text is typed in the filter of a workspace's collections |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | REST | collections and requests that match |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | REST | text to search for | attiva | packages/hoppscotch-common/src/components/collections/index.vue:580 | debouncedSearch(newFilterText, selectedTeamID) |
| 2 | REST | Workspace collection API | text and workspace | chiama | packages/hoppscotch-common/src/helpers/teams/TeamsSearch.service.ts:253 | /team-collection/search/ |
| 3 | Workspace collection | Workspace collection API | collections with that title | legge | packages/hoppscotch-backend/src/team-collection/team-collection.service.ts:1218 | prisma.$queryRaw<SearchQueryReturnType[]> |

### Sync of the request history

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | tecnico |
| nodes | Local store, Sync, Backend client, History API, History entry, PubSub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Sync | an entry is added to the history while the user is signed in and the instance keeps histories |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | History entry | the entry is in the database |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Local store | Sync | new history entry | attiva | packages/hoppscotch-common/src/lib/sync/history/sync.ts:26 | async addEntry({ entry }) |
| 2 | Sync | Backend client | request and summary of the response | chiama | packages/hoppscotch-common/src/lib/sync/history/api.ts:46 | runMutation< |
| 3 | Backend client | History API | createUserHistory mutation | chiama | packages/hoppscotch-common/src/helpers/backend/gql/mutations/CreateUserHistory.graphql:6 | createUserHistory( |
| 4 | History API | History entry | history row | scrive | packages/hoppscotch-backend/src/user-history/user-history.service.ts:69 | prisma.userHistory.create |
| 5 | History API | PubSub | entry created | trasferisce | packages/hoppscotch-backend/src/user-history/user-history.service.ts:87 | this.pubsub.publish( |
| 6 | PubSub | Sync | entry, for the user's other open apps | trasferisce | packages/hoppscotch-common/src/lib/sync/history/api.ts:83 | runUserHistoryCreatedSubscription |

### Sync of the personal environments

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | tecnico |
| nodes | Local store, Sync, Backend client, Personal environment API, Personal environment, PubSub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Sync | an environment is created while the user is signed in |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Personal environment | the environment is in the database |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Local store | Sync | new environment | attiva | packages/hoppscotch-common/src/lib/sync/environments/sync.ts:41 | async createEnvironment({ name, variables }) |
| 2 | Sync | Backend client | name and variables, without the values kept on the device | chiama | packages/hoppscotch-common/src/lib/sync/environments/api.ts:33 | runMutation< |
| 3 | Backend client | Personal environment API | createUserEnvironment mutation | chiama | packages/hoppscotch-common/src/helpers/backend/gql/mutations/CreateUserEnvironment.graphql:2 | createUserEnvironment(name: $name |
| 4 | Personal environment API | Personal environment | environment row | scrive | packages/hoppscotch-backend/src/user-environment/user-environments.service.ts:103 | prisma.userEnvironment.create |
| 5 | Personal environment API | PubSub | environment created | trasferisce | packages/hoppscotch-backend/src/user-environment/user-environments.service.ts:120 | this.pubsub.publish( |
| 6 | PubSub | Sync | environment, for the user's other open apps | trasferisce | packages/hoppscotch-common/src/lib/sync/environments/api.ts:105 | runUserEnvironmentCreatedSubscription |

### Sync of the preferences

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | tecnico |
| nodes | User, Settings, Local store, Sync, Backend client, User settings API, User settings, PubSub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | a setting is switched |
| cambio di un dato | Sync | a setting changes while the user is signed in |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User settings | the settings are in the database |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Settings | switch of a setting | attiva | packages/hoppscotch-common/src/pages/settings.vue:61 | @change="toggleSetting('EXPAND_NAVIGATION')" |
| 2 | Settings | Local store | changed setting | scrive | packages/hoppscotch-common/src/pages/settings.vue:61 | toggleSetting('EXPAND_NAVIGATION') |
| 3 | Local store | Sync | changed setting | attiva | packages/hoppscotch-common/src/lib/sync/settings/sync.ts:14 | applySetting() |
| 4 | Sync | Backend client | all the settings | chiama | packages/hoppscotch-common/src/lib/sync/settings/api.ts:39 | runMutation< |
| 5 | Backend client | User settings API | updateUserSettings mutation | chiama | packages/hoppscotch-common/src/helpers/backend/gql/mutations/UpdateUserSettings.graphql:2 | updateUserSettings(properties: $properties) |
| 6 | User settings API | User settings | settings row | scrive | packages/hoppscotch-backend/src/user-settings/user-settings.service.ts:93 | prisma.userSettings.update |
| 7 | User settings API | PubSub | settings changed | trasferisce | packages/hoppscotch-backend/src/user-settings/user-settings.service.ts:103 | pubsub.publish( |
| 8 | PubSub | Sync | settings, for the user's other open apps | trasferisce | packages/hoppscotch-common/src/lib/sync/settings/api.ts:47 | runUserSettingsUpdatedSubscription |

### Sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Login, Auth API, Local store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login | Logout is confirmed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Local store | no user is signed in on this device |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Login | confirmation of the sign-out | attiva | packages/hoppscotch-common/src/components/firebase/Logout.vue:53 | platform.auth.signOutUser() |
| 2 | Login | Auth API | token cookies | chiama | packages/hoppscotch-selfhost-web/src/platform/auth/web/index.ts:23 | /auth/logout |
| 3 | Auth API | Login | removal of the token cookies | trasferisce | packages/hoppscotch-backend/src/auth/auth.controller.ts:188 | res.clearCookie('access_token') |
| 4 | Login | Local store | removal of the signed-in user | scrive | packages/hoppscotch-selfhost-web/src/platform/auth/web/index.ts:347 | removeLocalConfig("login_state") |

### Notice of what is new

| field | value |
| --- | --- |
| area | comunicazioni |
| types | tecnico |
| nodes | Web app, Local store, Update server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Web app | the app opens on a new version |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Web app | a notice links the release notes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Local store | Web app | version seen last | legge | packages/hoppscotch-common/src/composables/whats-new.ts:12 | getLocalConfig("hopp_v") |
| 2 | Web app | Update server | request for the release notes of the version | chiama | packages/hoppscotch-common/src/composables/whats-new.ts:66 | https://releases.hoppscotch.com/releases/ |

### Saving of a request to a personal collection, with sync

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, tecnico |
| nodes | User, REST, Local store, Sync, Backend client, Personal request API, Personal request, PubSub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | REST | Save is pressed |
| messaggio | Sync | a subscription event of the user's requests arrives |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Personal request | the request is in the database |
| state change | Local store | the other open apps of the user show the request |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | REST | request to save and its collection | attiva | packages/hoppscotch-common/src/components/collections/SaveRequest.vue:366 | saveRESTRequestAs( |
| 2 | REST | Local store | request in a collection | scrive | packages/hoppscotch-common/src/components/collections/SaveRequest.vue:366 | saveRESTRequestAs( |
| 3 | Local store | Sync | saved request, from the collections store | attiva | packages/hoppscotch-common/src/lib/sync/index.ts:58 | store.dispatches$.subscribe |
| 4 | Sync | Backend client | name, request and collection | chiama | packages/hoppscotch-common/src/lib/sync/collections/sync.ts:738 | createRESTUserRequest( |
| 5 | Backend client | Personal request API | createRESTUserRequest mutation | chiama | packages/hoppscotch-common/src/helpers/backend/gql/mutations/CreateRESTUserRequest.graphql:6 | createRESTUserRequest( |
| 6 | Personal request API | Personal request | request row | scrive | packages/hoppscotch-backend/src/user-request/user-request.service.ts:153 | tx.userRequest.create |
| 7 | Personal request API | PubSub | request created | trasferisce | packages/hoppscotch-backend/src/user-request/user-request.service.ts:173 | pubsub.publish |
| 8 | PubSub | Sync | request, for the user's other open apps | trasferisce | packages/hoppscotch-common/src/lib/sync/collections/api.ts:362 | runUserRequestCreatedSubscription |
| 9 | Sync | Local store | request received from the back end | scrive | packages/hoppscotch-common/src/lib/sync/collections/index.ts:1034 | saveRESTRequestAs(collectionPath, request) |

### Saving of a request to a workspace collection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, REST, Backend client, Workspace request API, Workspace request, PubSub, Sync |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | REST | Save is pressed on a workspace collection |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Workspace request | the request is in the workspace |
| shown value | Sync | the other members' apps show it |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | REST | request to save and the workspace collection | attiva | packages/hoppscotch-common/src/components/collections/SaveRequest.vue:705 | createRequestInCollection(collectionID, data) |
| 2 | REST | Backend client | request and collection id | chiama | packages/hoppscotch-common/src/components/collections/SaveRequest.vue:705 | createRequestInCollection(collectionID, data) |
| 3 | Backend client | Workspace request API | createRequestInCollection mutation | chiama | packages/hoppscotch-common/src/helpers/backend/gql/mutations/CreateRequestInCollection.graphql:2 | createRequestInCollection(data: $data, collectionID: $collectionID) |
| 4 | Workspace request API | Workspace request | request row | scrive | packages/hoppscotch-backend/src/team-request/team-request.service.ts:186 | dbTeamRequest = await this.prisma.$transaction |
| 5 | Workspace request API | PubSub | request added to the workspace | trasferisce | packages/hoppscotch-backend/src/team-request/team-request.service.ts:219 | this.pubsub.publish( |
| 6 | PubSub | Sync | change, for the other members | trasferisce | packages/hoppscotch-common/src/services/team-collection.service.ts:773 | runGQLSubscription |

### Sharing of a request with a short link

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Shared request, Backend client, Shortcode API, Shortcode, REST |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Shared request | Share is pressed on a request |
| evento del sistema operativo | Shared request | a /r/:id link is opened |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Shortcode | the short link exists |
| shown value | REST | the shared request is open in the app |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Shared request | request to share | attiva | packages/hoppscotch-common/src/components/share/index.vue:538 | createShortcode( |
| 2 | Shared request | Backend client | request and embed properties | chiama | packages/hoppscotch-common/src/helpers/backend/mutations/Shortcode.ts:21 | runMutation< |
| 3 | Backend client | Shortcode API | createShortcode mutation | chiama | packages/hoppscotch-backend/src/shortcode/shortcode.resolver.ts:63 | async createShortcode( |
| 4 | Shortcode API | Shortcode | short code and request | scrive | packages/hoppscotch-backend/src/shortcode/shortcode.service.ts:135 | prisma.shortcode.create |
| 5 | User | Shared request | short link opened | attiva | packages/hoppscotch-common/src/pages/r/_id.vue:241 | useGQLQuery< |
| 6 | Shared request | Shortcode API | short code | chiama | packages/hoppscotch-common/src/pages/r/_id.vue:246 | query: ResolveShortcodeDocument |
| 7 | Shortcode | Shortcode API | request of the code | legge | packages/hoppscotch-backend/src/shortcode/shortcode.service.ts:102 | prisma.shortcode.findFirstOrThrow |
| 8 | Shared request | REST | request opened in a new tab | attiva | packages/hoppscotch-common/src/pages/r/_id.vue:319 | router.push({ path: "/" }) |

### Creation of a mock server

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, REST, Backend client, Mock server API, Mock server, Mock server activity |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | REST | a mock server is configured for a collection |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Mock server | the mock server exists and answers at its address |
| state change | Mock server activity | the creation is recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | REST | collection and name of the mock server | attiva | packages/hoppscotch-common/src/components/mockServer/ConfigureMockServerModal.vue:277 | createMockServer({ |
| 2 | REST | Backend client | collection, name and options | chiama | packages/hoppscotch-common/src/helpers/backend/mutations/MockServer.ts:40 | CreateMockServerDocument |
| 3 | Backend client | Mock server API | createMockServer mutation | chiama | packages/hoppscotch-backend/src/mock-server/mock-server.resolver.ts:152 | async createMockServer( |
| 4 | Mock server API | Mock server | mock server and its subdomain | scrive | packages/hoppscotch-backend/src/mock-server/mock-server.service.ts:442 | prisma.mockServer.create |
| 5 | Mock server API | Mock server activity | created activity entry | scrive | packages/hoppscotch-backend/src/mock-server/mock-server-analytics.service.ts:34 | prisma.mockServerActivity.create |

### Answer of a mock server

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Caddy, Mock server API, Mock server, Mock server log |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Caddy | any request whose host is <subdomain>.mock.<domain> |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Mock server API | the saved example that matches the request |
| state change | Mock server log | the request is logged |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Caddy | Mock server API | request to a mock subdomain, rewritten to /mock | chiama | aio-multiport-setup.Caddyfile:24 | rewrite * /mock{uri} |
| 2 | Mock server | Mock server API | mock server of the subdomain | legge | packages/hoppscotch-backend/src/mock-server/mock-server.service.ts:222 | prisma.mockServer.findFirst |
| 3 | Mock server API | Mock server log | request received and response given | scrive | packages/hoppscotch-backend/src/mock-server/mock-server.service.ts:580 | prisma.mockServerLog.create |

### Publication of a collection's documentation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, REST, Backend client, Published documentation API, Published documentation, Documentation page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | REST | Publish is pressed in a collection's documentation |
| evento del sistema operativo | Documentation page | a /view/:id/:version link is opened |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Published documentation | the documentation is public |
| shown value | Documentation page | the documentation is shown to anyone with the link |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | REST | collection, title and version to publish | attiva | packages/hoppscotch-common/src/components/collections/documentation/index.vue:1076 | createPublishedDoc(doc) |
| 2 | REST | Backend client | documentation to publish | chiama | packages/hoppscotch-common/src/platform/backend.ts:128 | createPublishedDoc: ( |
| 3 | Backend client | Published documentation API | createPublishedDoc mutation | chiama | packages/hoppscotch-common/src/helpers/backend/gql/mutations/CreatePublishedDoc.graphql:2 | createPublishedDoc(args: $args) |
| 4 | Published documentation API | Published documentation | published documentation | scrive | packages/hoppscotch-backend/src/published-docs/published-docs.service.ts:607 | prisma.publishedDocs.create |
| 5 | User | Documentation page | public link opened | attiva | packages/hoppscotch-common/src/pages/view/_id/_version.vue:223 | getPublishedDocBySlugREST(docId, version) |
| 6 | Documentation page | Published documentation API | slug and version | chiama | packages/hoppscotch-common/src/helpers/backend/queries/PublishedDocs.ts:299 | VITE_BACKEND_API_URL |
| 7 | Published documentation | Published documentation API | documentation of the slug | legge | packages/hoppscotch-backend/src/published-docs/published-docs.controller.ts:39 | getPublishedDocBySlugPublic |

### Run of a collection from the CLI

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Test command, Personal access token API, Personal access token, Workspace collection, Script sandbox, User's API, JUnit report |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Test command | hopp test <file path or id> |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Test command | results printed and the exit code |
| state change | JUnit report | the report file is written |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Test command | path or id of the collection and options | attiva | packages/hoppscotch-cli/src/index.ts:91 | .action(async (pathOrId, options) |
| 2 | Test command | Personal access token API | collection id and access token | chiama | packages/hoppscotch-cli/src/utils/getters.ts:201 | v1/access-tokens/ |
| 3 | Personal access token | Personal access token API | token to check | legge | packages/hoppscotch-backend/src/guards/rest-pat-auth.guard.ts:25 | getUserPAT(token) |
| 4 | Workspace collection | Personal access token API | collection with its requests | legge | packages/hoppscotch-backend/src/access-token/access-token.controller.ts:85 | getCollectionForCLI |
| 5 | Test command | Script sandbox | pre-request script | chiama | packages/hoppscotch-cli/src/utils/pre-request.ts:78 | runPreRequestScript |
| 6 | Test command | User's API | each request of the collection | chiama | packages/hoppscotch-cli/src/utils/request.ts:114 | axios(requestConfig) |
| 7 | Test command | Script sandbox | test script and response | chiama | packages/hoppscotch-cli/src/utils/test.ts:73 | runTestScript |
| 8 | Test command | JUnit report | outcome of the tests as XML | scrive | packages/hoppscotch-cli/src/utils/reporters/junit.ts:163 | fs.writeFileSync(resolvedExportPath |

### Invitation to a workspace

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | User, Workspaces, Backend client, Workspace invitation API, Workspace invitation, Outgoing e-mail, SMTP server, Join workspace, Workspace member |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Workspaces | a person is invited to a workspace |
| evento del sistema operativo | Join workspace | the invitation link is opened |

**Effects**

| kind | node | what |
| --- | --- | --- |
| emitted event | SMTP server | the invitation e-mail is sent |
| state change | Workspace member | the invited person is a member |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Workspaces | e-mail address and role | attiva | packages/hoppscotch-common/src/components/teams/Invite.vue:634 | createTeamInvitation( |
| 2 | Workspaces | Backend client | invitee, role and workspace | chiama | packages/hoppscotch-common/src/components/teams/Invite.vue:634 | createTeamInvitation( |
| 3 | Backend client | Workspace invitation API | createTeamInvitation mutation | chiama | packages/hoppscotch-common/src/helpers/backend/gql/mutations/CreateTeamInvitation.graphql:2 | createTeamInvitation(inviteeRole: $inviteeRole |
| 4 | Workspace invitation API | Workspace invitation | invitation | scrive | packages/hoppscotch-backend/src/team-invitation/team-invitation.service.ts:142 | prisma.teamInvitation.create |
| 5 | Workspace invitation API | Outgoing e-mail | invitation link | chiama | packages/hoppscotch-backend/src/team-invitation/team-invitation.service.ts:151 | mailerService.sendEmail |
| 6 | Outgoing e-mail | SMTP server | invitation e-mail | trasferisce | packages/hoppscotch-backend/src/mailer/mailer.service.ts:52 | nestMailerService.sendMail |
| 7 | User | Join workspace | invitation link opened | attiva | packages/hoppscotch-common/src/pages/join-team.vue:232 | acceptTeamInvitation(inviteID.value) |
| 8 | Join workspace | Workspace invitation API | invitation id | chiama | packages/hoppscotch-common/src/pages/join-team.vue:232 | acceptTeamInvitation(inviteID.value) |
| 9 | Workspace invitation API | Workspace member | new member with the invited role | scrive | packages/hoppscotch-backend/src/team-invitation/team-invitation.service.ts:221 | teamService.addMemberToTeam( |

### Deletion of the user's account

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, Profile, Backend client, User API, Registered user |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Profile | Delete account is confirmed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Registered user | the account is gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Profile | confirmation of the deletion | attiva | packages/hoppscotch-common/src/components/profile/UserDelete.vue:174 | deleteUser() |
| 2 | Profile | Backend client | deleteUser mutation | chiama | packages/hoppscotch-common/src/components/profile/UserDelete.vue:174 | deleteUser() |
| 3 | Backend client | User API | deleteUser mutation | chiama | packages/hoppscotch-backend/src/user/user.resolver.ts:88 | deleteUser(@GqlUser() user: AuthUser) |
| 4 | User API | Registered user | the user's row and what depends on it | scrive | packages/hoppscotch-backend/src/user/user.service.ts:488 | prisma.user.delete |

### The user's data on the device and in the database

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Local store, Personal collection, History entry, User settings, Personal environment |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Local store | a store of the app changes while the user is signed in |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Personal collection | the copy in the database follows the device's |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Local store | Personal collection | REST and GraphQL collections | stessa informazione | packages/hoppscotch-common/src/services/persistence/index.ts:116 | REST_COLLECTIONS: "restCollections" |
| 2 | Local store | History entry | history of the requests sent | stessa informazione | packages/hoppscotch-common/src/services/persistence/index.ts:114 | REST_HISTORY: "restHistory" |
| 3 | Local store | User settings | preferences of the app | stessa informazione | packages/hoppscotch-common/src/services/persistence/index.ts:112 | SETTINGS: "settings" |
| 4 | Local store | Personal environment | environments and their variables | stessa informazione | packages/hoppscotch-common/src/services/persistence/index.ts:118 | ENVIRONMENTS: "environments" |

### First-time setup of an instance

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, First-time setup, Instance configuration API, Instance configuration, Backend, Newsletter service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | First-time setup | the setup form is submitted on a new instance |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Instance configuration | the instance has its sign-in ways and is marked as set up |
| state change | Backend | the back end stops so the container restarts it with the new configuration |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | First-time setup | sign-in ways and SMTP settings | attiva | packages/hoppscotch-sh-admin/src/pages/onboarding.vue:41 | AuthSetup |
| 2 | First-time setup | Instance configuration API | chosen configuration | chiama | packages/hoppscotch-sh-admin/src/helpers/backend/rest/authQuery.ts:35 | restApi.post('/onboarding/config', config) |
| 3 | Instance configuration API | Instance configuration | entries of the configuration | scrive | packages/hoppscotch-backend/src/infra-config/onboarding.controller.ts:83 | infraConfigService.updateOnboardingConfig(dto) |
| 4 | Instance configuration API | Backend | stop of the process via updateMany, which the container starts again | attiva | packages/hoppscotch-backend/src/infra-config/infra-config.service.ts:290 | stopApp(); |
| 5 | First-time setup | Newsletter service | the administrator's name and e-mail address, if they agree | trasferisce | packages/hoppscotch-sh-admin/src/components/setup/DataSharingAndNewsletter.vue:115 | listmonkApi.post('/subscription' |
| 6 | First-time setup | Instance configuration API | mark of the setup as complete | chiama | packages/hoppscotch-sh-admin/src/helpers/backend/rest/authQuery.ts:33 | /site/setup |

### Change of the instance's configuration

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Instance settings, Admin API, Instance configuration, Backend |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Instance settings | the settings are saved |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Instance configuration | the configuration is changed |
| state change | Backend | the back end restarts with the new configuration |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Instance settings | changed settings, confirmed with a restart | attiva | packages/hoppscotch-sh-admin/src/components/settings/ServerRestart.vue:50 | useMutation(UpdateInfraConfigsDocument) |
| 2 | Instance settings | Admin API | updateInfraConfigs mutation | chiama | packages/hoppscotch-sh-admin/src/composables/useConfigHandler.ts:375 | const updateInfraConfigs = ( |
| 3 | Admin API | Instance configuration | changed entries | scrive | packages/hoppscotch-backend/src/admin/infra.resolver.ts:301 | async updateInfraConfigs( |
| 4 | Admin API | Backend | stop of the process, which the container starts again | attiva | packages/hoppscotch-backend/src/infra-config/infra-config.service.ts:290 | stopApp(); |

### Invitation of a user to the instance

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Users, Admin API, Invited user, Outgoing e-mail, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Users | Invite a user is confirmed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| emitted event | SMTP server | the invitation e-mail is sent |
| state change | Invited user | the address is among the invited users |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Users | e-mail address to invite | attiva | packages/hoppscotch-sh-admin/src/pages/users/index.vue:483 | useMutation(InviteNewUserDocument) |
| 2 | Users | Admin API | inviteNewUser mutation | chiama | packages/hoppscotch-backend/src/admin/admin.resolver.ts:54 | async inviteNewUser( |
| 3 | Admin API | Outgoing e-mail | invitation link | chiama | packages/hoppscotch-backend/src/admin/admin.service.ts:109 | mailerService.sendUserInvitationEmail |
| 4 | Outgoing e-mail | SMTP server | invitation e-mail | trasferisce | packages/hoppscotch-backend/src/mailer/mailer.service.ts:77 | nestMailerService.sendMail |
| 5 | Admin API | Invited user | invited address | scrive | packages/hoppscotch-backend/src/admin/admin.service.ts:121 | prisma.invitedUsers.create |

### Removal of users from the instance

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Users, Admin API, Registered user |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Users | Delete is confirmed on one or more users |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Registered user | the users are gone from the instance |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Users | users to remove | attiva | packages/hoppscotch-sh-admin/src/pages/users/index.vue:616 | useMutation(RemoveUsersByAdminDocument) |
| 2 | Users | Admin API | removeUsersByAdmin mutation | chiama | packages/hoppscotch-backend/src/admin/admin.resolver.ts:110 | async removeUsersByAdmin( |
| 3 | Admin API | Registered user | rows of the removed users | scrive | packages/hoppscotch-backend/src/admin/admin.service.ts:489 | deleteUserByUID(user) |

### Reading of the instance's metrics

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Dashboard, Admin API, Registered user |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Dashboard | the dashboard page is opened |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Dashboard | counts of users, workspaces, requests and collections |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Dashboard | opening of the dashboard | attiva | packages/hoppscotch-sh-admin/src/pages/dashboard.vue:59 | useQuery({ |
| 2 | Dashboard | Admin API | Metrics query | chiama | packages/hoppscotch-sh-admin/src/pages/dashboard.vue:60 | query: MetricsDocument |
| 3 | Registered user | Admin API | count of the users | legge | packages/hoppscotch-backend/src/admin/infra.resolver.ts:235 | adminService.getUsersCount() |

### Automation of an instance with an infrastructure token

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale, operativo |
| nodes | Administrator, Instance settings, Infrastructure API, Infrastructure token, Registered user, Invited user |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Instance settings | an infrastructure token is created |
| rotta | Infrastructure API | a tool outside the system calls /v1/infra/* with the token |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Infrastructure token | the token exists |
| returned value | Infrastructure API | users and invitations, read or changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Instance settings | label and expiry of a token | attiva | packages/hoppscotch-sh-admin/src/components/tokens/index.vue:89 | useMutation(CreateInfraTokenDocument) |
| 2 | Instance settings | Infrastructure API | createInfraToken mutation | chiama | packages/hoppscotch-backend/src/infra-token/infra-token.resolver.ts:35 | async createInfraToken( |
| 3 | Infrastructure API | Infrastructure token | new token | scrive | packages/hoppscotch-backend/src/infra-token/infra-token.service.ts:86 | prisma.infraToken.create |
| 4 | Infrastructure token | Infrastructure API | token of an incoming request | legge | packages/hoppscotch-backend/src/guards/infra-token.guard.ts:32 | prisma.infraToken.findUnique |
| 5 | Registered user | Infrastructure API | users of the instance | legge | packages/hoppscotch-backend/src/infra-token/infra-token.controller.ts:151 | userService.fetchAllUsersV2 |
| 6 | Invited user | Infrastructure API | pending invitations | legge | packages/hoppscotch-backend/src/infra-token/infra-token.controller.ts:109 | adminService.fetchInvitedUsers |

### Weekly sending of telemetry

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Weekly telemetry, Registered user, Workspace, PostHog |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Weekly telemetry | every week, when analytics collection is allowed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| emitted event | PostHog | the sh_instance event is sent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Registered user | Weekly telemetry | count of the users | legge | packages/hoppscotch-backend/src/posthog/posthog.service.ts:45 | prisma.user.count() |
| 2 | Workspace | Weekly telemetry | count of the workspaces | legge | packages/hoppscotch-backend/src/posthog/posthog.service.ts:46 | prisma.team.count() |
| 3 | Weekly telemetry | PostHog | event with the counts and the version | chiama | packages/hoppscotch-backend/src/posthog/posthog.service.ts:40 | postHogClient.capture( |

### Start of the all-in-one container

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Container start-up, Web app, Admin dashboard, Caddy, Backend, Web bundle server, Instance configuration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Container start-up | the container runs node aio_run.mjs |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Caddy | ports 3000, 3100 and 3170 answer (or one port with sub-paths) |
| state change | Backend | the back end listens on port 8080 inside the container |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Container start-up | Web app | VITE_ variables written into the built files | scrive | aio_run.mjs:114 | import-meta-env |
| 2 | Container start-up | Admin dashboard | VITE_ variables written into the built files | scrive | aio_run.mjs:114 | import-meta-env |
| 3 | Container start-up | Caddy | start with the Caddyfile of the chosen mode | attiva | aio_run.mjs:120 | runChildProcessWithPrefix("caddy" |
| 4 | Container start-up | Backend | start of the server | attiva | aio_run.mjs:121 | /dist/backend/dist/src/main.js |
| 5 | Container start-up | Web bundle server | start of the server | attiva | aio_run.mjs:122 | runChildProcessWithPrefix("webapp-server" |
| 6 | Instance configuration | Backend | configuration of the instance | legge | packages/hoppscotch-backend/src/infra-config/helper.ts:97 | prisma.infraConfig.findMany() |
| 7 | Web app | Caddy | static files on port 3000 | legge | aio-multiport-setup.Caddyfile:8 | root * /site/selfhost-web |
| 8 | Admin dashboard | Caddy | static files on port 3100 | legge | aio-multiport-setup.Caddyfile:14 | root * /site/sh-admin-multiport-setup |
| 9 | Caddy | Backend | requests of port 3170 | chiama | aio-multiport-setup.Caddyfile:29 | reverse_proxy localhost:8080 |
| 10 | Caddy | Web bundle server | requests under /desktop-app-server | chiama | aio-subpath-access.Caddyfile:37 | reverse_proxy localhost:3200 |
| 11 | Web app | Web bundle server | built files to pack into the bundle | legge | packages/hoppscotch-selfhost-web/webapp-server/internal/bundle/builder.go:87 | os.ReadFile(path) |

### Migration of the database schema

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Container start-up, Database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Container start-up | the compose service hoppscotch-migrate starts after the database is healthy |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Database | the schema is at the last migration |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Container start-up | Database | pending migrations | scrive | docker-compose.yml:180 | prisma migrate deploy |

### Health check of the all-in-one container

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Container start-up, Caddy, Health checks |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Container start-up | Docker runs healthcheck.sh every two seconds |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Health checks | the container is healthy or not |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Container start-up | Caddy | requests to ports 3000, 3100 and 3170 | chiama | healthcheck.sh:24 | http://localhost:3170/ping |
| 2 | Caddy | Health checks | GET /ping | chiama | aio-multiport-setup.Caddyfile:29 | reverse_proxy localhost:8080 |

### Loading of the web app in the desktop app

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Launcher screen, Instance loading, Native shell, Desktop app data folder, Web bundle server, Bundle signing key, Web app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Launcher screen | the desktop app starts |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Web app | the web app of the instance runs in the desktop window |
| state change | Desktop app data folder | a backup of the data exists for the version |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Launcher screen | Instance loading | startup initialisation and recent instance load | chiama | packages/hoppscotch-desktop/src/views/StandardHome.vue:186 | initialize(initializeStandardMode) |
| 2 | Instance loading | Native shell | check of the version, for a backup | chiama | packages/hoppscotch-desktop/src/composables/useAppInitialization.ts:470 | invoke("check_and_backup_on_version_change") |
| 3 | Native shell | Desktop app data folder | copy of the data, by version | scrive | packages/hoppscotch-desktop/src-tauri/src/backup.rs:97 | fs::create_dir_all(&version_backup_dir) |
| 4 | Instance loading | Web bundle server | request for the manifest and the bundle of the instance | chiama | packages/hoppscotch-desktop/src/composables/useAppInitialization.ts:233 | download({ serverUrl: instance.serverUrl }) |
| 5 | Bundle signing key | Web bundle server | key that signs the bundle | legge | packages/hoppscotch-selfhost-web/webapp-server/internal/crypto/keys.go:79 | os.ReadFile(path) |
| 6 | Instance loading | Web app | window opened on the downloaded bundle | attiva | packages/hoppscotch-desktop/src/composables/useAppInitialization.ts:261 | await load({ |

### Update of the desktop app

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Launcher screen, Desktop app update, Update server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Launcher screen | the desktop app starts and looks for an update |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Desktop app update | the new version is installed and the app restarts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Launcher screen | Desktop app update | check for updates | chiama | packages/hoppscotch-desktop/src/services/updater.client.ts:35 | invoke("check_for_updates" |
| 2 | Desktop app update | Update server | request for the release manifest | chiama | packages/hoppscotch-desktop/src-tauri/src/updater.rs:94 | updater.check() |
| 3 | Update server | Desktop app update | download of the new version | legge | packages/hoppscotch-desktop/src-tauri/src/updater.rs:188 | update.download_and_install( |

### Update of the Agent

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Agent update, Update server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Agent update | the Agent starts |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Agent update | the new version of the Agent is installed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Agent update | Update server | request for the release manifest | chiama | packages/hoppscotch-agent/src-tauri/src/updater.rs:13 | updater.check() |
| 2 | Update server | Agent update | download of the new version | legge | packages/hoppscotch-agent/src-tauri/src/updater.rs:38 | update.download_and_install( |

### Test run in CI

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub Actions, CI workflows, Backend, Web app, CLI, Script sandbox, Desktop app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI workflows | a push or a pull request on main, next or patch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | CI workflows | the run passes or fails |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub Actions | CI workflows | push or pull request on main, next or patch | attiva | .github/workflows/tests.yml:4 | push: |
| 2 | CI workflows | Backend | jest tests | usa | packages/hoppscotch-backend/package.json:25 | "test": "jest" |
| 3 | CI workflows | Web app | vitest tests of the shared front end | usa | packages/hoppscotch-common/package.json:7 | "test": "vitest --run" |
| 4 | CI workflows | CLI | build and vitest tests | usa | packages/hoppscotch-cli/package.json:23 | vitest run |
| 5 | CI workflows | Script sandbox | vitest tests | usa | packages/hoppscotch-js-sandbox/package.json:37 | "test": "vitest run" |
| 6 | CI workflows | Desktop app | vitest tests of the launcher page | usa | packages/hoppscotch-desktop/package.json:10 | "test": "vitest --run" |

### Publication of the Docker images

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, GitHub Actions, CI workflows, Container start-up, Docker Hub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI workflows | a tag x.y.z is pushed, or the workflow is started by hand |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Docker Hub | the four images are published with the version and latest tags |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | GitHub Actions | version tag | attiva | .github/workflows/release-push-docker.yml:5 | tags: |
| 2 | GitHub Actions | CI workflows | run of the release workflow | attiva | .github/workflows/release-push-docker.yml:7 | workflow_dispatch |
| 3 | CI workflows | Container start-up | the four targets of prod.Dockerfile | usa | .github/workflows/release-push-docker.yml:44 | file: ./prod.Dockerfile |
| 4 | CI workflows | Docker Hub | images for amd64 and arm64, then the version and latest tags | trasferisce | .github/workflows/release-push-docker.yml:52 | push=true |

### Build of the desktop app

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, CI workflows, Web app, Desktop app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI workflows | the workflow is started by hand |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | CI workflows | installers for Linux, Windows and macOS uploaded as artifacts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | CI workflows | version and branch to build | attiva | .github/workflows/build-hoppscotch-desktop.yml:3 | workflow_dispatch |
| 2 | CI workflows | Web app | build of the web app, packed by webapp-bundler | usa | .github/workflows/build-hoppscotch-desktop.yml:123 | generate |
| 3 | CI workflows | Desktop app | tauri build of the installers | usa | .github/workflows/build-hoppscotch-desktop.yml:137 | tauri build |

### Build of the Agent

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, CI workflows, Agent |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI workflows | the workflow is started by hand |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | CI workflows | installers of the Agent and the update manifest uploaded as artifacts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | CI workflows | version and branch to build | attiva | .github/workflows/build-hoppscotch-agent.yml:3 | workflow_dispatch |
| 2 | CI workflows | Agent | tauri build of the installers | usa | .github/workflows/build-hoppscotch-agent.yml:121 | pnpm tauri build |

### Generation of the GraphQL schema and of the typed clients

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Backend, Backend client, Admin dashboard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Backend | pnpm install runs the back end's postinstall (generate-gql-sdl), then the front ends' gql-codegen |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Backend client | the typed documents graphql.ts exist, outside git |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Backend | Backend client | schema file gql-gen/backend-schema.gql, read by the code generator | trasferisce | packages/hoppscotch-common/gql-codegen.yml:2 | schema: "../../gql-gen/*.gql" |
| 2 | Backend | Admin dashboard | schema file, read by the dashboard's code generator | trasferisce | packages/hoppscotch-sh-admin/gql-codegen.yml:2 | schema: "../../gql-gen/*.gql" |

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
| npm-package | . | package.json |
| npm-package | packages/codemirror-lang-graphql | packages/codemirror-lang-graphql/package.json |
| npm-package | packages/hoppscotch-agent | packages/hoppscotch-agent/package.json |
| npm-package | packages/hoppscotch-backend | packages/hoppscotch-backend/package.json |
| npm-package | packages/hoppscotch-cli | packages/hoppscotch-cli/package.json |
| npm-package | packages/hoppscotch-common | packages/hoppscotch-common/package.json |
| npm-package | packages/hoppscotch-data | packages/hoppscotch-data/package.json |
| npm-package | packages/hoppscotch-desktop | packages/hoppscotch-desktop/package.json |
| npm-package | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/package.json |
| npm-package | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app/package.json |
| npm-package | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-relay | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-relay/package.json |
| npm-package | packages/hoppscotch-js-sandbox | packages/hoppscotch-js-sandbox/package.json |
| npm-package | packages/hoppscotch-kernel | packages/hoppscotch-kernel/package.json |
| npm-package | packages/hoppscotch-selfhost-web | packages/hoppscotch-selfhost-web/package.json |
| npm-package | packages/hoppscotch-sh-admin | packages/hoppscotch-sh-admin/package.json |
| cargo-crate | packages/hoppscotch-relay | packages/hoppscotch-relay/Cargo.toml |
| cargo-crate | packages/hoppscotch-desktop/src-tauri | packages/hoppscotch-desktop/src-tauri/Cargo.toml |
| cargo-crate | packages/hoppscotch-agent/src-tauri | packages/hoppscotch-agent/src-tauri/Cargo.toml |
| cargo-crate | packages/hoppscotch-desktop/crates/webapp-bundler | packages/hoppscotch-desktop/crates/webapp-bundler/Cargo.toml |
| cargo-crate | packages/hoppscotch-desktop/plugin-workspace/relay | packages/hoppscotch-desktop/plugin-workspace/relay/Cargo.toml |
| cargo-crate | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/Cargo.toml |
| cargo-crate | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-relay | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-relay/Cargo.toml |
| cargo-crate | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app/src-tauri | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app/src-tauri/Cargo.toml |
| go-module | packages/hoppscotch-selfhost-web/webapp-server | packages/hoppscotch-selfhost-web/webapp-server/go.mod |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | note | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| hoppscotch-app | module | service |  | yes | . | pnpm | package.json | pnpm-lock.yaml | javascript, typescript, shell, dockerfile, nix | `[{"tool": "pnpm", "version": "10.34.5", "declared_in": "package.json:8"}, {"tool": "node", "version": "nodejs_22", "declared_in": "devenv.nix:33"}, {"tool": "node", "version": "18", "declared_in": ".devcontainer/devcontainer.json:3"}]` | pnpm workspace, husky, commitlint, docker, caddy, http-server | the virtual root of the pnpm workspace: it holds only the scripts that forward to the members (pnpm -r do-*), the container files and aio_run.mjs | Root of the pnpm workspace, with aio_run.mjs, the all-in-one container process that starts Caddy, the back end and the webapp server. |
| @hoppscotch/codemirror-lang-graphql | module | library |  | no | packages/codemirror-lang-graphql | pnpm | packages/codemirror-lang-graphql/package.json | pnpm-lock.yaml | javascript, lezer grammar |  | lezer, codemirror, rollup, typescript |  | GraphQL language support for CodeMirror, from a Lezer grammar. |
| hoppscotch-agent | module | app | webview | yes | packages/hoppscotch-agent | pnpm | packages/hoppscotch-agent/package.json | pnpm-lock.yaml | typescript, vue, css, markup | `[{"tool": "node", "version": "20", "declared_in": ".github/workflows/build-hoppscotch-agent.yml"}, {"tool": "pnpm", "version": "10.15.0", "declared_in": ".github/workflows/build-hoppscotch-agent.yml"}]` | vue, vite, tailwind, tauri, axios | the page of the Agent's window; the crate of the same name is the module with root packages/hoppscotch-agent/src-tauri | Vue page of the Hoppscotch Agent's Tauri window. |
| hoppscotch-backend | module | service |  | yes | packages/hoppscotch-backend | pnpm | packages/hoppscotch-backend/package.json | pnpm-lock.yaml | typescript, prisma, sql, handlebars | `[{"tool": "node", "version": "22", "declared_in": "packages/hoppscotch-backend/Dockerfile"}, {"tool": "node", "version": ">=24.22.1-r0", "declared_in": "prod.Dockerfile:83"}, {"tool": "node", "version": "22", "declared_in": ".github/workflows/tests.yml:18"}]` | nestjs, graphql, apollo server, prisma, express, passport, jest, swagger, nodemailer, handlebars, posthog-node, nestjs schedule, @nestjs/terminus, @nestjs/throttler, graphql-subscriptions, caddy |  | NestJS back end of a self-hosted Hoppscotch: the GraphQL and REST API on PostgreSQL through Prisma. |
| @hoppscotch/cli | module | cli |  | yes | packages/hoppscotch-cli | pnpm | packages/hoppscotch-cli/package.json | pnpm-lock.yaml | typescript, javascript | `[{"tool": "node", "version": ">=22", "declared_in": "packages/hoppscotch-cli/package.json:15"}]` | commander, axios, tsup, vitest, isolated-vm, zod |  | Command line (hopp) that runs Hoppscotch collections and test scripts in CI environments. |
| @hoppscotch/common | module | library |  | no | packages/hoppscotch-common | pnpm | packages/hoppscotch-common/package.json | pnpm-lock.yaml | typescript, vue, graphql, scss, javascript |  | vue, vue-router, vite, urql, graphql-codegen, tailwind, vitest, codemirror, monaco-editor, vue-i18n, socket.io-client, paho-mqtt, subscriptions-transport-ws, dioc, tauri, rxjs, fp-ts, axios, vite-plugin-pages, vite-plugin-pwa |  | Shared Vue code of the Hoppscotch app: components, pages, services and helpers that the web and desktop apps mount. |
| @hoppscotch/data | module | library |  | no | packages/hoppscotch-data | pnpm | packages/hoppscotch-data/package.json | pnpm-lock.yaml | typescript |  | zod, verzod, vite |  | Data types, validations and migrations of Hoppscotch's public data structures. |
| hoppscotch-desktop | module | app | webview | yes | packages/hoppscotch-desktop | pnpm | packages/hoppscotch-desktop/package.json | pnpm-lock.yaml | typescript, vue, scss, markup | `[{"tool": "node", "version": "20", "declared_in": ".github/workflows/build-hoppscotch-desktop.yml"}, {"tool": "pnpm", "version": "10.18.3", "declared_in": ".github/workflows/build-hoppscotch-desktop.yml"}]` | vue, vue-router, vite, tailwind, vitest, tauri | the launcher page of the desktop app; the crate of the same name is the module with root packages/hoppscotch-desktop/src-tauri | Vue launcher page of the Hoppscotch desktop app's Tauri window. |
| @CuriousCorrelation/plugin-appload | module | plugin |  | no | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload | pnpm | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/package.json | pnpm-lock.yaml | typescript, javascript | `[{"tool": "node", "version": "nodejs_22", "declared_in": "packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/devenv.nix"}]` | tauri, rollup, typescript | the JavaScript side of the in-repository copy of the plugin; its own pnpm-lock.yaml is ignored inside the workspace | JavaScript side of the Tauri plugin that downloads and loads web app bundles into the WebView. |
| tauri-app | support | example |  | no | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app | pnpm | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app/package.json | pnpm-lock.yaml | javascript, svelte, markup |  | svelte, vite, tauri | the example app of the plugin copy; the crate of the same name is the module with root .../examples/tauri-app/src-tauri | Svelte page of the example Tauri app of the appload plugin. |
| @CuriousCorrelation/plugin-relay | module | plugin |  | no | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-relay | pnpm | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-relay/package.json | pnpm-lock.yaml | typescript, javascript | `[{"tool": "node", "version": "nodejs_22", "declared_in": "packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-relay/devenv.nix"}]` | tauri, rollup, typescript | the JavaScript side of the in-repository copy of the plugin | JavaScript side of the HTTP request-response relay plugin for Tauri apps. |
| @hoppscotch/js-sandbox | module | library |  | no | packages/hoppscotch-js-sandbox | pnpm | packages/hoppscotch-js-sandbox/package.json | pnpm-lock.yaml | typescript | `[{"tool": "node", "version": ">=22", "declared_in": "packages/hoppscotch-js-sandbox/package.json:32"}]` | faraday-cage, isolated-vm, chai, acorn, vite, vitest |  | JavaScript sandboxes that run the external scripts of Hoppscotch clients. |
| @hoppscotch/kernel | module | library |  | no | packages/hoppscotch-kernel | pnpm | packages/hoppscotch-kernel/package.json | pnpm-lock.yaml | typescript |  | axios, tauri, vite, zod |  | Cross-platform runtime kernel for Hoppscotch's platform operations. |
| @hoppscotch/selfhost-web | module | app | web | yes | packages/hoppscotch-selfhost-web | pnpm | packages/hoppscotch-selfhost-web/package.json | pnpm-lock.yaml | typescript, vue, graphql, markup | `[{"tool": "node", "version": "lts", "declared_in": "packages/hoppscotch-selfhost-web/Dockerfile"}]` | vue, vite, graphql-codegen, tailwind, tauri, dioc, import-meta-env, axios, vite-plugin-pages, vite-plugin-pwa, caddy |  | Self-hosted Hoppscotch web app, a Vue single-page app built with Vite. |
| hoppscotch-sh-admin | module | app | web | yes | packages/hoppscotch-sh-admin | pnpm | packages/hoppscotch-sh-admin/package.json | pnpm-lock.yaml | typescript, vue, graphql, scss, markup | `[{"tool": "node", "version": "lts", "declared_in": "packages/hoppscotch-sh-admin/Dockerfile"}]` | vue, vue-router, vue-i18n, vite, urql, graphql-codegen, tailwind, import-meta-env, axios, vite-plugin-pages, caddy |  | Admin dashboard of a self-hosted Hoppscotch instance, a Vue single-page app. |
| hoppscotch-relay | module | library |  | no | packages/hoppscotch-relay | cargo | packages/hoppscotch-relay/Cargo.toml | packages/hoppscotch-relay/Cargo.lock | rust |  | curl, openssl, serde | a crate in the pnpm packages folder with no package.json; no other module depends on it | HTTP request-response relay on curl for advanced request handling (custom headers, certificates, proxies). |
| hoppscotch-desktop | module | app | webview | yes | packages/hoppscotch-desktop/src-tauri | cargo | packages/hoppscotch-desktop/src-tauri/Cargo.toml | packages/hoppscotch-desktop/src-tauri/Cargo.lock | rust | `[{"tool": "rust", "version": "nightly", "declared_in": ".github/workflows/build-hoppscotch-desktop.yml"}, {"tool": "rust", "version": "nightly", "declared_in": "devenv.nix:176"}]` | tauri, axum, tokio, tauri-plugin-appload, tauri-plugin-relay, tauri-plugin-updater, tauri-plugin-store, tauri-plugin-deep-link | the Rust shell of the desktop app; same name as the npm module with root packages/hoppscotch-desktop | Rust shell of the Hoppscotch desktop app on Tauri. |
| hoppscotch-agent | module | app | webview | yes | packages/hoppscotch-agent/src-tauri | cargo | packages/hoppscotch-agent/src-tauri/Cargo.toml | packages/hoppscotch-agent/src-tauri/Cargo.lock | rust | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/build-hoppscotch-agent.yml"}]` | tauri, axum, tokio, relay, tauri-plugin-store, tauri-plugin-updater, tauri-plugin-autostart, tauri-plugin-single-instance | the Rust core of the Agent; same name as the npm module with root packages/hoppscotch-agent | Rust core of the Hoppscotch Agent on Tauri: a cross-platform HTTP request agent with a local server and a tray window. |
| webapp-bundler | support | tooling |  | no | packages/hoppscotch-desktop/crates/webapp-bundler | cargo | packages/hoppscotch-desktop/crates/webapp-bundler/Cargo.toml | packages/hoppscotch-desktop/crates/webapp-bundler/Cargo.lock | rust |  | clap, zip, zstd, blake3, serde |  | Internal build helper: a command line that packs the built web app into a zip bundle with its manifest for the desktop app. |
| relay | module | library |  | no | packages/hoppscotch-desktop/plugin-workspace/relay | cargo | packages/hoppscotch-desktop/plugin-workspace/relay/Cargo.toml | packages/hoppscotch-desktop/plugin-workspace/relay/Cargo.lock | rust | `[{"tool": "rust", "version": "nightly", "declared_in": "packages/hoppscotch-desktop/plugin-workspace/relay/devenv.nix"}]` | curl, openssl, serde | an in-repository copy: the Agent and the relay plugin take relay from GitHub by revision | In-repository copy of the HTTP request-response relay crate used by the desktop app and the Agent. |
| tauri-plugin-appload | module | plugin |  | no | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload | cargo | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/Cargo.toml | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/Cargo.lock | rust | `[{"tool": "rust", "version": "1.77.2", "declared_in": "packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/Cargo.toml:7"}]` | tauri, tokio, reqwest, zip, blake3, ed25519-dalek | an in-repository copy: the desktop crate takes the plugin from GitHub by revision; shares its root with the npm module @CuriousCorrelation/plugin-appload | Tauri plugin that downloads and loads a web app into the WebView. |
| tauri-plugin-relay | module | plugin |  | no | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-relay | cargo | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-relay/Cargo.toml | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-relay/Cargo.lock | rust | `[{"tool": "rust", "version": "1.85", "declared_in": "packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-relay/Cargo.toml:7"}]` | tauri, relay | an in-repository copy; shares its root with the npm module @CuriousCorrelation/plugin-relay | Tauri plugin that exposes the relay crate's HTTP requests to the WebView. |
| tauri-app | support | example |  | no | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app/src-tauri | cargo | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app/src-tauri/Cargo.toml |  | rust | `[{"tool": "rust", "version": "1.77.2", "declared_in": "packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app/src-tauri/Cargo.toml:9"}]` | tauri, tauri-plugin-appload | the Rust side of the plugin's example app, with no Cargo.lock; same name as the npm module with root .../examples/tauri-app | Rust side of the example Tauri app of the appload plugin. |
| hoppscotch-selfhost-web/webapp-server | module | service |  | yes | packages/hoppscotch-selfhost-web/webapp-server | go | packages/hoppscotch-selfhost-web/webapp-server/go.mod | packages/hoppscotch-selfhost-web/webapp-server/go.sum | go | `[{"tool": "go", "version": "1.24.0", "declared_in": "packages/hoppscotch-selfhost-web/webapp-server/go.mod:3"}, {"tool": "go", "version": "go1.24.1", "declared_in": "packages/hoppscotch-selfhost-web/webapp-server/go.mod:5"}, {"tool": "go", "version": "1.26.7", "declared_in": "prod.Dockerfile:8"}]` | net/http, klauspost/compress, zeebo/blake3, ed25519 | a Go module nested inside the npm package @hoppscotch/selfhost-web; its name is the module path of go.mod | Go static web server for the Hoppscotch web app, with content bundling and verification. |

## 7. Edges between modules

| kind | from | to | declared_in | via | at | from_root | to_root |
| --- | --- | --- | --- | --- | --- | --- | --- |
| dependency | @hoppscotch/cli | @hoppscotch/data | packages/hoppscotch-cli/package.json:63 | workspace dependency |  |  |  |
| dependency | @hoppscotch/cli | @hoppscotch/js-sandbox | packages/hoppscotch-cli/package.json:64 | workspace dependency | packages/hoppscotch-cli/src/utils/pre-request.ts:13 |  |  |
| dependency | @hoppscotch/common | @hoppscotch/codemirror-lang-graphql | packages/hoppscotch-common/package.json:38 | workspace dependency |  |  |  |
| dependency | @hoppscotch/common | @hoppscotch/data | packages/hoppscotch-common/package.json:39 | workspace dependency |  |  |  |
| dependency | @hoppscotch/common | @hoppscotch/js-sandbox | packages/hoppscotch-common/package.json:41 | workspace dependency | packages/hoppscotch-common/src/helpers/RequestRunner.ts:27 |  |  |
| dependency | @hoppscotch/common | @hoppscotch/kernel | packages/hoppscotch-common/package.json:42 | workspace dependency | packages/hoppscotch-common/src/platform/std/kernel-interceptors/browser/index.ts:58 |  |  |
| dependency | @hoppscotch/js-sandbox | @hoppscotch/data | packages/hoppscotch-js-sandbox/package.json:58 | workspace dependency |  |  |  |
| dependency | @hoppscotch/selfhost-web | @hoppscotch/common | packages/hoppscotch-selfhost-web/package.json:29 | createHoppApp: the web app is @hoppscotch/common started with the self-host platform definitions | packages/hoppscotch-selfhost-web/src/main.ts:3 |  |  |
| dependency | @hoppscotch/selfhost-web | @hoppscotch/data | packages/hoppscotch-selfhost-web/package.json:30 | workspace dependency |  |  |  |
| dependency | @hoppscotch/selfhost-web | @hoppscotch/kernel | packages/hoppscotch-selfhost-web/package.json:31 | workspace dependency | packages/hoppscotch-selfhost-web/src/main.ts:8 |  |  |
| dependency | hoppscotch-desktop@packages/hoppscotch-desktop | @hoppscotch/common | packages/hoppscotch-desktop/package.json:31 | workspace dependency |  | packages/hoppscotch-desktop |  |
| dependency | hoppscotch-desktop@packages/hoppscotch-desktop | @hoppscotch/kernel | packages/hoppscotch-desktop/package.json:32 | workspace dependency |  | packages/hoppscotch-desktop |  |
| dev-dependency | hoppscotch-sh-admin | hoppscotch-backend | packages/hoppscotch-sh-admin/package.json:64 | workspace dependency (dev) |  |  |  |
| database | hoppscotch-backend | @hoppscotch/common | packages/hoppscotch-backend/package.json:18, packages/hoppscotch-common/gql-codegen.yml:2 | gql-gen/backend-schema.gql, written by the back end's postinstall and read by graphql-codegen |  |  |  |
| database | hoppscotch-backend | @hoppscotch/selfhost-web | packages/hoppscotch-backend/package.json:18, packages/hoppscotch-selfhost-web/gql-codegen.yml | gql-gen/backend-schema.gql |  |  |  |
| database | hoppscotch-backend | hoppscotch-sh-admin | packages/hoppscotch-backend/package.json:18, packages/hoppscotch-sh-admin/gql-codegen.yml:2 | gql-gen/backend-schema.gql |  |  |  |
| rpc | @hoppscotch/common | hoppscotch-backend | .env.example:34, .env.example:35 | VITE_BACKEND_GQL_URL and VITE_BACKEND_WS_URL | packages/hoppscotch-common/src/helpers/backend/GQLClient.ts:141 |  |  |
| http | @hoppscotch/common | hoppscotch-backend | .env.example:36 | VITE_BACKEND_API_URL | packages/hoppscotch-common/src/components/accessTokens/index.vue:69 |  |  |
| http | @hoppscotch/selfhost-web | hoppscotch-backend | .env.example:36 | VITE_BACKEND_API_URL | packages/hoppscotch-selfhost-web/src/platform/auth/web/index.ts:177 |  |  |
| rpc | @hoppscotch/selfhost-web | hoppscotch-backend | .env.example:34 | VITE_BACKEND_GQL_URL | packages/hoppscotch-selfhost-web/src/platform/auth/web/index.ts:59 |  |  |
| rpc | hoppscotch-sh-admin | hoppscotch-backend | .env.example:34 | VITE_BACKEND_GQL_URL | packages/hoppscotch-sh-admin/src/main.ts:39 |  |  |
| http | hoppscotch-sh-admin | hoppscotch-backend | .env.example:36 | VITE_BACKEND_API_URL | packages/hoppscotch-sh-admin/src/helpers/axiosConfig.ts:17 |  |  |
| http | @hoppscotch/cli | hoppscotch-backend | packages/hoppscotch-cli/src/index.ts:67 | the --server option, https://api.hoppscotch.io when it is not given | packages/hoppscotch-cli/src/utils/getters.ts:203 |  |  |
| http | @hoppscotch/common | hoppscotch-agent@packages/hoppscotch-agent/src-tauri | packages/hoppscotch-agent/src-tauri/src/server.rs:22 | http://localhost:9119, written in the code | packages/hoppscotch-common/src/platform/std/kernel-interceptors/agent/index.ts:171 |  | packages/hoppscotch-agent/src-tauri |
| ipc | hoppscotch-agent@packages/hoppscotch-agent | hoppscotch-agent@packages/hoppscotch-agent/src-tauri | packages/hoppscotch-agent/src-tauri/src/lib.rs:236 | tauri ipc | packages/hoppscotch-agent/src/pages/otp.vue:73 | packages/hoppscotch-agent | packages/hoppscotch-agent/src-tauri |
| ipc | hoppscotch-desktop@packages/hoppscotch-desktop | hoppscotch-desktop@packages/hoppscotch-desktop/src-tauri | packages/hoppscotch-desktop/src-tauri/src/lib.rs:249 | tauri ipc | packages/hoppscotch-desktop/src/services/updater.client.ts:35 | packages/hoppscotch-desktop | packages/hoppscotch-desktop/src-tauri |
| ipc | @hoppscotch/common | hoppscotch-desktop@packages/hoppscotch-desktop/src-tauri | packages/hoppscotch-desktop/src-tauri/src/lib.rs:249 | only when the web app runs inside the desktop window | packages/hoppscotch-common/src/kernel/store.ts:78 |  | packages/hoppscotch-desktop/src-tauri |
| ipc | @hoppscotch/selfhost-web | hoppscotch-desktop@packages/hoppscotch-desktop/src-tauri | packages/hoppscotch-desktop/src-tauri/src/lib.rs:249 | only when the web app runs inside the desktop window | packages/hoppscotch-selfhost-web/src/components/Login.vue:75 |  | packages/hoppscotch-desktop/src-tauri |
| ipc | @hoppscotch/kernel | hoppscotch-desktop@packages/hoppscotch-desktop/src-tauri | packages/hoppscotch-desktop/src-tauri/src/lib.rs:249 | tauri ipc | packages/hoppscotch-kernel/src/log/impl/desktop/v/1.ts:106 |  | packages/hoppscotch-desktop/src-tauri |
| http | @hoppscotch/selfhost-web | hoppscotch-desktop@packages/hoppscotch-desktop/src-tauri | packages/hoppscotch-desktop/src-tauri/src/server.rs:104 | http://127.0.0.1:{port}/device-token, the port asked with the command hopp_auth_port | packages/hoppscotch-selfhost-web/src/pages/device-login.vue:145 |  | packages/hoppscotch-desktop/src-tauri |
| http | hoppscotch-desktop@packages/hoppscotch-desktop | hoppscotch-selfhost-web/webapp-server | packages/hoppscotch-selfhost-web/webapp-server/internal/server/server.go:143 | the server URL of the instance, through the appload plugin's download | packages/hoppscotch-desktop/src/composables/useAppInitialization.ts:233 | packages/hoppscotch-desktop |  |
| build-dependency | hoppscotch-selfhost-web/webapp-server | @hoppscotch/selfhost-web | packages/hoppscotch-selfhost-web/webapp-server/internal/config/config.go:64, prod.Dockerfile:249 | FRONTEND_PATH, /site/selfhost-web in the images | packages/hoppscotch-selfhost-web/webapp-server/internal/bundle/builder.go:87 |  |  |
| build-dependency | webapp-bundler | @hoppscotch/selfhost-web | packages/hoppscotch-desktop/package.json:20 | prepare-web packs packages/hoppscotch-selfhost-web/dist into packages/hoppscotch-desktop/bundle.zip and manifest.json |  |  |  |
| assets | hoppscotch-desktop@packages/hoppscotch-desktop/src-tauri | hoppscotch-desktop@packages/hoppscotch-desktop | packages/hoppscotch-desktop/src-tauri/tauri.conf.json:10 | frontendDist ../dist |  | packages/hoppscotch-desktop/src-tauri | packages/hoppscotch-desktop |
| assets | hoppscotch-agent@packages/hoppscotch-agent/src-tauri | hoppscotch-agent@packages/hoppscotch-agent | packages/hoppscotch-agent/src-tauri/tauri.conf.json:10 | frontendDist ../dist |  | packages/hoppscotch-agent/src-tauri | packages/hoppscotch-agent |
| dependency | tauri-app@packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app/src-tauri | tauri-plugin-appload | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app/src-tauri/Cargo.toml:22 | path dependency |  | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app/src-tauri |  |
| dependency | tauri-app@packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app | @CuriousCorrelation/plugin-appload | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app/package.json:14 | file dependency |  | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app |  |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url | note |
| --- | --- | --- | --- | --- | --- | --- |
|  | database | docker-compose.yml:148, packages/hoppscotch-backend/prisma/schema.prisma:7, packages/hoppscotch-backend/prisma.config.ts:10 | postgresql | packages/hoppscotch-backend/src/prisma/prisma.service.ts::PrismaService |  |  |
| SMTP server | servizio o API | packages/hoppscotch-backend/src/mailer/mailer.module.ts:38, packages/hoppscotch-backend/src/mailer/helper.ts |  | packages/hoppscotch-backend/src/mailer/mailer.service.ts::MailerService |  |  |
|  | autenticazione | packages/hoppscotch-backend/package.json, packages/hoppscotch-backend/src/auth/strategies/google.strategy.ts:1 | google.oauth | packages/hoppscotch-backend/src/auth/strategies/google.strategy.ts::GoogleStrategy, packages/hoppscotch-backend/src/auth/auth.controller.ts:105 |  |  |
|  | autenticazione | packages/hoppscotch-backend/package.json, packages/hoppscotch-backend/src/auth/strategies/github.strategy.ts:1 | github.oauth | packages/hoppscotch-backend/src/auth/strategies/github.strategy.ts::GithubStrategy, packages/hoppscotch-backend/src/auth/auth.controller.ts:132 |  |  |
|  | autenticazione | packages/hoppscotch-backend/package.json, packages/hoppscotch-backend/src/auth/strategies/microsoft.strategy.ts:1 | microsoft.oauth | packages/hoppscotch-backend/src/auth/strategies/microsoft.strategy.ts::MicrosoftStrategy, packages/hoppscotch-backend/src/auth/auth.controller.ts:159 |  |  |
|  | servizio o API | packages/hoppscotch-backend/package.json, packages/hoppscotch-backend/src/posthog/posthog.service.ts:23 | posthog | packages/hoppscotch-backend/src/posthog/posthog.service.ts::PostHogService | https://eu.posthog.com |  |
|  | gateway | prod.Dockerfile:33, aio-multiport-setup.Caddyfile, aio-subpath-access.Caddyfile, packages/hoppscotch-backend/backend.Caddyfile, packages/hoppscotch-selfhost-web/selfhost-web.Caddyfile, packages/hoppscotch-sh-admin/sh-admin-multiport-setup.Caddyfile, packages/hoppscotch-sh-admin/sh-admin-subpath-access.Caddyfile | caddy | aio_run.mjs:120, prod.Dockerfile:267 |  |  |
| Proxyscotch | servizio o API | .env.example:21, packages/hoppscotch-common/src/helpers/proxyUrl.ts |  | packages/hoppscotch-common/src/platform/std/kernel-interceptors/proxy/index.ts:313 | https://proxy.hoppscotch.io |  |
| User's API | servizio o API | packages/hoppscotch-kernel/src/relay/impl/web/v/1.ts |  | packages/hoppscotch-kernel/src/relay/impl/web/v/1.ts:209, packages/hoppscotch-common/src/helpers/realtime/WSConnection.ts:33, packages/hoppscotch-common/src/helpers/realtime/SSEConnection.ts:34, packages/hoppscotch-common/src/helpers/realtime/SIOClients.ts:26, packages/hoppscotch-common/src/helpers/realtime/MQTTConnection.ts:70, packages/hoppscotch-cli/src/utils/request.ts:114, packages/hoppscotch-agent/src-tauri/src/controller.rs:249 |  | any address the user writes: the target of the product, not a fixed service |
| Browser extension | applicazione | packages/hoppscotch-common/src/platform/std/kernel-interceptors/extension/index.ts |  | packages/hoppscotch-common/src/platform/std/kernel-interceptors/extension/index.ts:372 |  | part of the product, in another repository: reached through the hook the extension puts on the page |
| Update server | servizio o API | packages/hoppscotch-desktop/src-tauri/tauri.conf.json:56, packages/hoppscotch-agent/src-tauri/tauri.conf.json:46 |  | packages/hoppscotch-desktop/src-tauri/src/updater.rs:94, packages/hoppscotch-agent/src-tauri/src/updater.rs:13, packages/hoppscotch-common/src/composables/whats-new.ts:65 | https://releases.hoppscotch.com |  |
| Hoppscotch Cloud | servizio o API | packages/hoppscotch-common/src/helpers/backend/GQLClient.ts:31, packages/hoppscotch-cli/src/utils/getters.ts:194 |  | packages/hoppscotch-common/src/helpers/backend/GQLClient.ts:141, packages/hoppscotch-cli/src/utils/getters.ts:203 | https://api.hoppscotch.io | the default address of the back end when no variable or option gives one: the same back end, hosted by its makers |
| GitHub Gist API | servizio o API | packages/hoppscotch-common/src/helpers/import-export/import/import-sources/GistSource.ts:57, packages/hoppscotch-common/src/helpers/gist.ts:12 | github | packages/hoppscotch-common/src/helpers/import-export/import/import-sources/GistSource.ts:55, packages/hoppscotch-common/src/helpers/gist.ts:11 | https://api.github.com/gists | import of collections and environments from a gist, always offered; export as a gist, which the self-host build turns off (exportAsGIST false, packages/hoppscotch-selfhost-web/src/main.ts:182) |
| Newsletter service | servizio o API | packages/hoppscotch-sh-admin/src/helpers/axiosConfig.ts:23 |  | packages/hoppscotch-sh-admin/src/components/setup/DataSharingAndNewsletter.vue:115 | https://listmonk.hoppscotch.com/api/public | a Listmonk server of Hoppscotch's makers |
| esm.sh | servizio o API | packages/hoppscotch-common/src/components/MonacoScriptEditor.vue:181 |  | packages/hoppscotch-common/src/components/MonacoScriptEditor.vue:186 |  | type definitions of the modules a user's script imports from there; the module itself is loaded by faraday-cage, a dependency |
|  | servizio o API | .github/workflows/tests.yml, .github/workflows/release-push-docker.yml, .github/workflows/build-hoppscotch-desktop.yml, .github/workflows/build-hoppscotch-agent.yml | github.actions |  |  |  |
|  | servizio o API | .github/workflows/release-push-docker.yml:34 | docker-hub | .github/workflows/release-push-docker.yml:52 |  |  |
| tauri-plugin-appload (GitHub) | altro | packages/hoppscotch-desktop/src-tauri/Cargo.toml:32, packages/hoppscotch-common/package.json:43, packages/hoppscotch-desktop/package.json:33, packages/hoppscotch-selfhost-web/package.json:32 |  | packages/hoppscotch-desktop/src-tauri/src/lib.rs:247, packages/hoppscotch-desktop/src/composables/useAppInitialization.ts:233 | https://github.com/CuriousCorrelation/tauri-plugin-appload | a git dependency, not the copy under plugin-workspace |
| tauri-plugin-relay (GitHub) | altro | packages/hoppscotch-desktop/src-tauri/Cargo.toml:33, packages/hoppscotch-kernel/package.json:61 |  | packages/hoppscotch-desktop/src-tauri/src/lib.rs:248, packages/hoppscotch-kernel/src/relay/impl/desktop/v/1.ts:19 | https://github.com/CuriousCorrelation/tauri-plugin-relay | a git dependency, not the copy under plugin-workspace |
| relay (GitHub) | altro | packages/hoppscotch-agent/src-tauri/Cargo.toml:35 |  | packages/hoppscotch-agent/src-tauri/src/controller.rs:249 | https://github.com/CuriousCorrelation/relay | a git dependency, not packages/hoppscotch-relay nor plugin-workspace/relay |

## 9. Entry points

### route

| kind | module | method | path | handler | at | note | literal | controller_at | guard | module_root |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| graphql endpoint | hoppscotch-backend | POST | /graphql | packages/hoppscotch-backend/src/app.module.ts::AppModule | packages/hoppscotch-backend/src/app.module.ts:61 | queries and mutations over HTTP and, on the same path, the WebSocket of the subscriptions (subscriptions-transport-ws); the 185 operations are under entry_points.graphql |  |  |  |  |
| swagger ui | hoppscotch-backend | GET | /api-docs | packages/hoppscotch-backend/src/main.ts::setupSwagger | packages/hoppscotch-backend/src/main.ts:17 |  |  |  |  |  |
|  | hoppscotch-backend | GET | /ping | packages/hoppscotch-backend/src/app.controller.ts::AppController.ping | packages/hoppscotch-backend/src/app.controller.ts:7 |  | @Get() | packages/hoppscotch-backend/src/app.controller.ts:4 |  |  |
|  | hoppscotch-backend | GET | /health | packages/hoppscotch-backend/src/health/health.controller.ts::HealthController.check | packages/hoppscotch-backend/src/health/health.controller.ts:19 |  | @Get() | packages/hoppscotch-backend/src/health/health.controller.ts:10 |  |  |
|  | hoppscotch-backend | POST | /v1/access-tokens/create | packages/hoppscotch-backend/src/access-token/access-token.controller.ts::AccessTokenController.createPAT | packages/hoppscotch-backend/src/access-token/access-token.controller.ts:38 |  | create | packages/hoppscotch-backend/src/access-token/access-token.controller.ts:30 | JwtAuthGuard |  |
|  | hoppscotch-backend | DELETE | /v1/access-tokens/revoke | packages/hoppscotch-backend/src/access-token/access-token.controller.ts::AccessTokenController.deletePAT | packages/hoppscotch-backend/src/access-token/access-token.controller.ts:52 |  | revoke | packages/hoppscotch-backend/src/access-token/access-token.controller.ts:30 | JwtAuthGuard |  |
|  | hoppscotch-backend | GET | /v1/access-tokens/list | packages/hoppscotch-backend/src/access-token/access-token.controller.ts::AccessTokenController.listAllUserPAT | packages/hoppscotch-backend/src/access-token/access-token.controller.ts:67 |  | list | packages/hoppscotch-backend/src/access-token/access-token.controller.ts:30 | JwtAuthGuard |  |
|  | hoppscotch-backend | GET | /v1/access-tokens/collection/:id | packages/hoppscotch-backend/src/access-token/access-token.controller.ts::AccessTokenController.fetchCollection | packages/hoppscotch-backend/src/access-token/access-token.controller.ts:81 |  | collection/:id | packages/hoppscotch-backend/src/access-token/access-token.controller.ts:30 | PATAuthGuard |  |
|  | hoppscotch-backend | GET | /v1/access-tokens/environment/:id | packages/hoppscotch-backend/src/access-token/access-token.controller.ts::AccessTokenController.fetchEnvironment | packages/hoppscotch-backend/src/access-token/access-token.controller.ts:97 |  | environment/:id | packages/hoppscotch-backend/src/access-token/access-token.controller.ts:30 | PATAuthGuard |  |
|  | hoppscotch-backend | GET | /v1/auth/providers | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.getAuthProviders | packages/hoppscotch-backend/src/auth/auth.controller.ts:42 |  | providers | packages/hoppscotch-backend/src/auth/auth.controller.ts:35 |  |  |
|  | hoppscotch-backend | POST | /v1/auth/signin | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.signInMagicLink | packages/hoppscotch-backend/src/auth/auth.controller.ts:51 |  | signin | packages/hoppscotch-backend/src/auth/auth.controller.ts:35 |  |  |
|  | hoppscotch-backend | POST | /v1/auth/verify | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.verify | packages/hoppscotch-backend/src/auth/auth.controller.ts:76 |  | verify | packages/hoppscotch-backend/src/auth/auth.controller.ts:35 |  |  |
|  | hoppscotch-backend | GET | /v1/auth/refresh | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.refresh | packages/hoppscotch-backend/src/auth/auth.controller.ts:87 |  | refresh | packages/hoppscotch-backend/src/auth/auth.controller.ts:35 | RTJwtAuthGuard |  |
|  | hoppscotch-backend | GET | /v1/auth/google | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.googleAuth | packages/hoppscotch-backend/src/auth/auth.controller.ts:105 |  | google | packages/hoppscotch-backend/src/auth/auth.controller.ts:35 | GoogleSSOGuard |  |
|  | hoppscotch-backend | GET | /v1/auth/google/callback | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.googleAuthRedirect | packages/hoppscotch-backend/src/auth/auth.controller.ts:113 |  | google/callback | packages/hoppscotch-backend/src/auth/auth.controller.ts:35 | GoogleSSOGuard |  |
|  | hoppscotch-backend | GET | /v1/auth/github | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.githubAuth | packages/hoppscotch-backend/src/auth/auth.controller.ts:132 |  | github | packages/hoppscotch-backend/src/auth/auth.controller.ts:35 | GithubSSOGuard |  |
|  | hoppscotch-backend | GET | /v1/auth/github/callback | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.githubAuthRedirect | packages/hoppscotch-backend/src/auth/auth.controller.ts:140 |  | github/callback | packages/hoppscotch-backend/src/auth/auth.controller.ts:35 | GithubSSOGuard |  |
|  | hoppscotch-backend | GET | /v1/auth/microsoft | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.microsoftAuth | packages/hoppscotch-backend/src/auth/auth.controller.ts:159 |  | microsoft | packages/hoppscotch-backend/src/auth/auth.controller.ts:35 | MicrosoftSSOGuard |  |
|  | hoppscotch-backend | GET | /v1/auth/microsoft/callback | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.microsoftAuthRedirect | packages/hoppscotch-backend/src/auth/auth.controller.ts:167 |  | microsoft/callback | packages/hoppscotch-backend/src/auth/auth.controller.ts:35 | MicrosoftSSOGuard |  |
|  | hoppscotch-backend | GET | /v1/auth/logout | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.logout | packages/hoppscotch-backend/src/auth/auth.controller.ts:186 |  | logout | packages/hoppscotch-backend/src/auth/auth.controller.ts:35 |  |  |
|  | hoppscotch-backend | GET | /v1/auth/verify/admin | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.verifyAdmin | packages/hoppscotch-backend/src/auth/auth.controller.ts:193 |  | verify/admin | packages/hoppscotch-backend/src/auth/auth.controller.ts:35 | JwtAuthGuard |  |
|  | hoppscotch-backend | GET | /v1/auth/desktop | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.desktopAuthCallback | packages/hoppscotch-backend/src/auth/auth.controller.ts:201 |  | desktop | packages/hoppscotch-backend/src/auth/auth.controller.ts:35 | JwtAuthGuard |  |
|  | hoppscotch-backend | GET | /v1/auth/verify-token | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.verifyToken | packages/hoppscotch-backend/src/auth/auth.controller.ts:221 |  | verify-token | packages/hoppscotch-backend/src/auth/auth.controller.ts:35 | JwtAuthGuard |  |
|  | hoppscotch-backend | GET | /v1/site/setup | packages/hoppscotch-backend/src/infra-config/infra-config.controller.ts::SiteController.fetchSetupInfo | packages/hoppscotch-backend/src/infra-config/infra-config.controller.ts:16 |  | setup | packages/hoppscotch-backend/src/infra-config/infra-config.controller.ts:12 | JwtAuthGuard, RESTAdminGuard |  |
|  | hoppscotch-backend | PUT | /v1/site/setup | packages/hoppscotch-backend/src/infra-config/infra-config.controller.ts::SiteController.setSetupAsComplete | packages/hoppscotch-backend/src/infra-config/infra-config.controller.ts:31 |  | setup | packages/hoppscotch-backend/src/infra-config/infra-config.controller.ts:12 | JwtAuthGuard, RESTAdminGuard |  |
|  | hoppscotch-backend | GET | /v1/onboarding/status | packages/hoppscotch-backend/src/infra-config/onboarding.controller.ts::OnboardingController.getOnboardingStatus | packages/hoppscotch-backend/src/infra-config/onboarding.controller.ts:30 |  | status | packages/hoppscotch-backend/src/infra-config/onboarding.controller.ts:25 |  |  |
|  | hoppscotch-backend | POST | /v1/onboarding/config | packages/hoppscotch-backend/src/infra-config/onboarding.controller.ts::OnboardingController.updateOnboardingConfig | packages/hoppscotch-backend/src/infra-config/onboarding.controller.ts:58 |  | config | packages/hoppscotch-backend/src/infra-config/onboarding.controller.ts:25 |  |  |
|  | hoppscotch-backend | GET | /v1/onboarding/config | packages/hoppscotch-backend/src/infra-config/onboarding.controller.ts::OnboardingController.getOnboardingConfig | packages/hoppscotch-backend/src/infra-config/onboarding.controller.ts:101 |  | config | packages/hoppscotch-backend/src/infra-config/onboarding.controller.ts:25 |  |  |
|  | hoppscotch-backend | POST | /v1/infra/user-invitations | packages/hoppscotch-backend/src/infra-token/infra-token.controller.ts::InfraTokensController.createUserInvitation | packages/hoppscotch-backend/src/infra-token/infra-token.controller.ts:67 |  | user-invitations | packages/hoppscotch-backend/src/infra-token/infra-token.controller.ts:59 | InfraTokenGuard |  |
|  | hoppscotch-backend | GET | /v1/infra/user-invitations | packages/hoppscotch-backend/src/infra-token/infra-token.controller.ts::InfraTokensController.getPendingUserInvitation | packages/hoppscotch-backend/src/infra-token/infra-token.controller.ts:100 |  | user-invitations | packages/hoppscotch-backend/src/infra-token/infra-token.controller.ts:59 | InfraTokenGuard |  |
|  | hoppscotch-backend | DELETE | /v1/infra/user-invitations | packages/hoppscotch-backend/src/infra-token/infra-token.controller.ts::InfraTokensController.deleteUserInvitation | packages/hoppscotch-backend/src/infra-token/infra-token.controller.ts:117 |  | user-invitations | packages/hoppscotch-backend/src/infra-token/infra-token.controller.ts:59 | InfraTokenGuard |  |
|  | hoppscotch-backend | GET | /v1/infra/users | packages/hoppscotch-backend/src/infra-token/infra-token.controller.ts::InfraTokensController.getUsers | packages/hoppscotch-backend/src/infra-token/infra-token.controller.ts:145 |  | users | packages/hoppscotch-backend/src/infra-token/infra-token.controller.ts:59 | InfraTokenGuard |  |
|  | hoppscotch-backend | GET | /v1/infra/users/:uid | packages/hoppscotch-backend/src/infra-token/infra-token.controller.ts::InfraTokensController.getUser | packages/hoppscotch-backend/src/infra-token/infra-token.controller.ts:162 |  | users/:uid | packages/hoppscotch-backend/src/infra-token/infra-token.controller.ts:59 | InfraTokenGuard |  |
|  | hoppscotch-backend | PATCH | /v1/infra/users/:uid | packages/hoppscotch-backend/src/infra-token/infra-token.controller.ts::InfraTokensController.updateUser | packages/hoppscotch-backend/src/infra-token/infra-token.controller.ts:184 |  | users/:uid | packages/hoppscotch-backend/src/infra-token/infra-token.controller.ts:59 | InfraTokenGuard |  |
|  | hoppscotch-backend | DELETE | /v1/infra/users/:uid | packages/hoppscotch-backend/src/infra-token/infra-token.controller.ts::InfraTokensController.deleteUser | packages/hoppscotch-backend/src/infra-token/infra-token.controller.ts:212 |  | users/:uid | packages/hoppscotch-backend/src/infra-token/infra-token.controller.ts:59 | InfraTokenGuard |  |
|  | hoppscotch-backend | PATCH | /v1/infra/users/:uid/admin-status | packages/hoppscotch-backend/src/infra-token/infra-token.controller.ts::InfraTokensController.updateUserAdminStatus | packages/hoppscotch-backend/src/infra-token/infra-token.controller.ts:241 |  | users/:uid/admin-status | packages/hoppscotch-backend/src/infra-token/infra-token.controller.ts:59 | InfraTokenGuard |  |
|  | hoppscotch-backend | GET | /v1/infra/users/:uid/workspaces | packages/hoppscotch-backend/src/infra-token/infra-token.controller.ts::InfraTokensController.getUserWorkspaces | packages/hoppscotch-backend/src/infra-token/infra-token.controller.ts:279 |  | users/:uid/workspaces | packages/hoppscotch-backend/src/infra-token/infra-token.controller.ts:59 | InfraTokenGuard |  |
|  | hoppscotch-backend | ALL | /mock/*path | packages/hoppscotch-backend/src/mock-server/mock-server.controller.ts::MockServerController.handleMockRequest | packages/hoppscotch-backend/src/mock-server/mock-server.controller.ts:52 | not versioned; reached through Caddy, which rewrites the requests of a <subdomain>.mock.<domain> host to /mock{uri} | *path | packages/hoppscotch-backend/src/mock-server/mock-server.controller.ts:48 | MockRequestGuard |  |
|  | hoppscotch-backend | GET | /v1/published-docs/:slug | packages/hoppscotch-backend/src/published-docs/published-docs.controller.ts::PublishedDocsController.getPublishedDocsBySlugLatest | packages/hoppscotch-backend/src/published-docs/published-docs.controller.ts:22 |  | :slug | packages/hoppscotch-backend/src/published-docs/published-docs.controller.ts:17 |  |  |
|  | hoppscotch-backend | GET | /v1/published-docs/:slug/:version | packages/hoppscotch-backend/src/published-docs/published-docs.controller.ts::PublishedDocsController.getPublishedDocsBySlug | packages/hoppscotch-backend/src/published-docs/published-docs.controller.ts:51 |  | :slug/:version | packages/hoppscotch-backend/src/published-docs/published-docs.controller.ts:17 |  |  |
|  | hoppscotch-backend | GET | /v1/team-collection/search/:teamID | packages/hoppscotch-backend/src/team-collection/team-collection.controller.ts::TeamCollectionController.searchByTitle | packages/hoppscotch-backend/src/team-collection/team-collection.controller.ts:25 |  | search/:teamID | packages/hoppscotch-backend/src/team-collection/team-collection.controller.ts:21 | JwtAuthGuard, RESTTeamMemberGuard |  |
|  | hoppscotch-agent@packages/hoppscotch-agent | GET | /handshake | packages/hoppscotch-agent/src-tauri/src/controller.rs::handshake | packages/hoppscotch-agent/src-tauri/src/route.rs:12 |  |  |  |  | packages/hoppscotch-agent/src-tauri |
|  | hoppscotch-agent@packages/hoppscotch-agent | POST | /receive-registration | packages/hoppscotch-agent/src-tauri/src/controller.rs::receive_registration | packages/hoppscotch-agent/src-tauri/src/route.rs:14 |  |  |  |  | packages/hoppscotch-agent/src-tauri |
|  | hoppscotch-agent@packages/hoppscotch-agent | POST | /verify-registration | packages/hoppscotch-agent/src-tauri/src/controller.rs::verify_registration | packages/hoppscotch-agent/src-tauri/src/route.rs:18 |  |  |  |  | packages/hoppscotch-agent/src-tauri |
|  | hoppscotch-agent@packages/hoppscotch-agent | GET | /registered-handshake | packages/hoppscotch-agent/src-tauri/src/controller.rs::registered_handshake | packages/hoppscotch-agent/src-tauri/src/route.rs:22 |  |  |  |  | packages/hoppscotch-agent/src-tauri |
|  | hoppscotch-agent@packages/hoppscotch-agent | GET | /registration | packages/hoppscotch-agent/src-tauri/src/controller.rs::registration | packages/hoppscotch-agent/src-tauri/src/route.rs:25 |  |  |  |  | packages/hoppscotch-agent/src-tauri |
|  | hoppscotch-agent@packages/hoppscotch-agent | DELETE | /registrations/:auth_key | packages/hoppscotch-agent/src-tauri/src/controller.rs::delete_registration | packages/hoppscotch-agent/src-tauri/src/route.rs:27 |  |  |  |  | packages/hoppscotch-agent/src-tauri |
|  | hoppscotch-agent@packages/hoppscotch-agent | POST | /execute | packages/hoppscotch-agent/src-tauri/src/controller.rs::execute | packages/hoppscotch-agent/src-tauri/src/route.rs:30 |  |  |  |  | packages/hoppscotch-agent/src-tauri |
|  | hoppscotch-agent@packages/hoppscotch-agent | POST | /cancel/:req_id | packages/hoppscotch-agent/src-tauri/src/controller.rs::cancel | packages/hoppscotch-agent/src-tauri/src/route.rs:31 |  |  |  |  | packages/hoppscotch-agent/src-tauri |
|  | hoppscotch-agent@packages/hoppscotch-agent | POST | /log-sink | packages/hoppscotch-agent/src-tauri/src/controller.rs::log_sink | packages/hoppscotch-agent/src-tauri/src/route.rs:32 |  |  |  |  | packages/hoppscotch-agent/src-tauri |
|  | hoppscotch-desktop@packages/hoppscotch-desktop | GET | /device-token | packages/hoppscotch-desktop/src-tauri/src/server.rs::device_token | packages/hoppscotch-desktop/src-tauri/src/server.rs:104 | on a free loopback port chosen at start, told to the page by the command hopp_auth_port |  |  |  | packages/hoppscotch-desktop/src-tauri |
|  | hoppscotch-selfhost-web/webapp-server | GET | /health | packages/hoppscotch-selfhost-web/webapp-server/internal/server/server.go::Server.HandleHealth | packages/hoppscotch-selfhost-web/webapp-server/internal/server/server.go:137 |  |  |  |  |  |
|  | hoppscotch-selfhost-web/webapp-server | GET | /api/v1/manifest | packages/hoppscotch-selfhost-web/webapp-server/internal/server/server.go::Server.HandleManifest | packages/hoppscotch-selfhost-web/webapp-server/internal/server/server.go:138 |  |  |  |  |  |
|  | hoppscotch-selfhost-web/webapp-server | GET | /api/v1/bundle | packages/hoppscotch-selfhost-web/webapp-server/internal/server/server.go::Server.HandleDownloadBundle | packages/hoppscotch-selfhost-web/webapp-server/internal/server/server.go:139 |  |  |  |  |  |
|  | hoppscotch-selfhost-web/webapp-server | GET | /api/v1/key | packages/hoppscotch-selfhost-web/webapp-server/internal/server/server.go::Server.HandleKey | packages/hoppscotch-selfhost-web/webapp-server/internal/server/server.go:140 |  |  |  |  |  |
|  | hoppscotch-selfhost-web/webapp-server | GET | /desktop-app-server/api/v1/manifest | packages/hoppscotch-selfhost-web/webapp-server/internal/server/server.go::Server.HandleManifest | packages/hoppscotch-selfhost-web/webapp-server/internal/server/server.go:143 |  |  |  |  |  |
|  | hoppscotch-selfhost-web/webapp-server | GET | /desktop-app-server/api/v1/bundle | packages/hoppscotch-selfhost-web/webapp-server/internal/server/server.go::Server.HandleDownloadBundle | packages/hoppscotch-selfhost-web/webapp-server/internal/server/server.go:144 |  |  |  |  |  |
|  | hoppscotch-selfhost-web/webapp-server | GET | /desktop-app-server/api/v1/key | packages/hoppscotch-selfhost-web/webapp-server/internal/server/server.go::Server.HandleKey | packages/hoppscotch-selfhost-web/webapp-server/internal/server/server.go:145 |  |  |  |  |  |

### graphql

| name | module | operation | handler | at |
| --- | --- | --- | --- | --- |
| admin | hoppscotch-backend | query | packages/hoppscotch-backend/src/admin/admin.resolver.ts::AdminResolver.admin | packages/hoppscotch-backend/src/admin/admin.resolver.ts:44 |
| inviteNewUser | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/admin/admin.resolver.ts::AdminResolver.inviteNewUser | packages/hoppscotch-backend/src/admin/admin.resolver.ts:54 |
| revokeUserInvitationsByAdmin | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/admin/admin.resolver.ts::AdminResolver.revokeUserInvitationsByAdmin | packages/hoppscotch-backend/src/admin/admin.resolver.ts:75 |
| removeUserByAdmin | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/admin/admin.resolver.ts::AdminResolver.removeUserByAdmin | packages/hoppscotch-backend/src/admin/admin.resolver.ts:93 |
| removeUsersByAdmin | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/admin/admin.resolver.ts::AdminResolver.removeUsersByAdmin | packages/hoppscotch-backend/src/admin/admin.resolver.ts:110 |
| makeUserAdmin | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/admin/admin.resolver.ts::AdminResolver.makeUserAdmin | packages/hoppscotch-backend/src/admin/admin.resolver.ts:129 |
| makeUsersAdmin | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/admin/admin.resolver.ts::AdminResolver.makeUsersAdmin | packages/hoppscotch-backend/src/admin/admin.resolver.ts:146 |
| updateUserDisplayNameByAdmin | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/admin/admin.resolver.ts::AdminResolver.updateUserDisplayNameByAdmin | packages/hoppscotch-backend/src/admin/admin.resolver.ts:163 |
| removeUserAsAdmin | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/admin/admin.resolver.ts::AdminResolver.removeUserAsAdmin | packages/hoppscotch-backend/src/admin/admin.resolver.ts:189 |
| demoteUsersByAdmin | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/admin/admin.resolver.ts::AdminResolver.demoteUsersByAdmin | packages/hoppscotch-backend/src/admin/admin.resolver.ts:206 |
| createTeamByAdmin | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/admin/admin.resolver.ts::AdminResolver.createTeamByAdmin | packages/hoppscotch-backend/src/admin/admin.resolver.ts:224 |
| changeUserRoleInTeamByAdmin | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/admin/admin.resolver.ts::AdminResolver.changeUserRoleInTeamByAdmin | packages/hoppscotch-backend/src/admin/admin.resolver.ts:243 |
| removeUserFromTeamByAdmin | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/admin/admin.resolver.ts::AdminResolver.removeUserFromTeamByAdmin | packages/hoppscotch-backend/src/admin/admin.resolver.ts:259 |
| addUserToTeamByAdmin | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/admin/admin.resolver.ts::AdminResolver.addUserToTeamByAdmin | packages/hoppscotch-backend/src/admin/admin.resolver.ts:285 |
| renameTeamByAdmin | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/admin/admin.resolver.ts::AdminResolver.renameTeamByAdmin | packages/hoppscotch-backend/src/admin/admin.resolver.ts:302 |
| deleteTeamByAdmin | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/admin/admin.resolver.ts::AdminResolver.deleteTeamByAdmin | packages/hoppscotch-backend/src/admin/admin.resolver.ts:317 |
| revokeTeamInviteByAdmin | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/admin/admin.resolver.ts::AdminResolver.revokeTeamInviteByAdmin | packages/hoppscotch-backend/src/admin/admin.resolver.ts:330 |
| revokeShortcodeByAdmin | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/admin/admin.resolver.ts::AdminResolver.revokeShortcodeByAdmin | packages/hoppscotch-backend/src/admin/admin.resolver.ts:347 |
| revokeAllUserHistoryByAdmin | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/admin/admin.resolver.ts::AdminResolver.revokeAllUserHistoryByAdmin | packages/hoppscotch-backend/src/admin/admin.resolver.ts:364 |
| userInvited | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/admin/admin.resolver.ts::AdminResolver.userInvited | packages/hoppscotch-backend/src/admin/admin.resolver.ts:378 |
| infra | hoppscotch-backend | query | packages/hoppscotch-backend/src/admin/infra.resolver.ts::InfraResolver.infra | packages/hoppscotch-backend/src/admin/infra.resolver.ts:55 |
| infraConfigs | hoppscotch-backend | query | packages/hoppscotch-backend/src/admin/infra.resolver.ts::InfraResolver.infraConfigs | packages/hoppscotch-backend/src/admin/infra.resolver.ts:274 |
| allowedAuthProviders | hoppscotch-backend | query | packages/hoppscotch-backend/src/admin/infra.resolver.ts::InfraResolver.allowedAuthProviders | packages/hoppscotch-backend/src/admin/infra.resolver.ts:291 |
| updateInfraConfigs | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/admin/infra.resolver.ts::InfraResolver.updateInfraConfigs | packages/hoppscotch-backend/src/admin/infra.resolver.ts:301 |
| toggleAnalyticsCollection | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/admin/infra.resolver.ts::InfraResolver.toggleAnalyticsCollection | packages/hoppscotch-backend/src/admin/infra.resolver.ts:318 |
| resetInfraConfigs | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/admin/infra.resolver.ts::InfraResolver.resetInfraConfigs | packages/hoppscotch-backend/src/admin/infra.resolver.ts:337 |
| enableAndDisableSSO | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/admin/infra.resolver.ts::InfraResolver.enableAndDisableSSO | packages/hoppscotch-backend/src/admin/infra.resolver.ts:347 |
| toggleSMTP | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/admin/infra.resolver.ts::InfraResolver.toggleSMTP | packages/hoppscotch-backend/src/admin/infra.resolver.ts:366 |
| toggleUserHistoryStore | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/admin/infra.resolver.ts::InfraResolver.toggleUserHistoryStore | packages/hoppscotch-backend/src/admin/infra.resolver.ts:384 |
| isSMTPEnabled | hoppscotch-backend | query | packages/hoppscotch-backend/src/infra-config/infra-config.resolver.ts::InfraConfigResolver.isSMTPEnabled | packages/hoppscotch-backend/src/infra-config/infra-config.resolver.ts:27 |
| isUserHistoryEnabled | hoppscotch-backend | query | packages/hoppscotch-backend/src/infra-config/infra-config.resolver.ts::InfraConfigResolver.isUserHistoryEnabled | packages/hoppscotch-backend/src/infra-config/infra-config.resolver.ts:35 |
| proxyAppUrl | hoppscotch-backend | query | packages/hoppscotch-backend/src/infra-config/infra-config.resolver.ts::InfraConfigResolver.proxyAppUrl | packages/hoppscotch-backend/src/infra-config/infra-config.resolver.ts:45 |
| infraConfigUpdate | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/infra-config/infra-config.resolver.ts::InfraConfigResolver.infraConfigUpdate | packages/hoppscotch-backend/src/infra-config/infra-config.resolver.ts:61 |
| infraTokens | hoppscotch-backend | query | packages/hoppscotch-backend/src/infra-token/infra-token.resolver.ts::InfraTokenResolver.infraTokens | packages/hoppscotch-backend/src/infra-token/infra-token.resolver.ts:25 |
| createInfraToken | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/infra-token/infra-token.resolver.ts::InfraTokenResolver.createInfraToken | packages/hoppscotch-backend/src/infra-token/infra-token.resolver.ts:35 |
| revokeInfraToken | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/infra-token/infra-token.resolver.ts::InfraTokenResolver.revokeInfraToken | packages/hoppscotch-backend/src/infra-token/infra-token.resolver.ts:59 |
| myMockServers | hoppscotch-backend | query | packages/hoppscotch-backend/src/mock-server/mock-server.resolver.ts::MockServerResolver.myMockServers | packages/hoppscotch-backend/src/mock-server/mock-server.resolver.ts:77 |
| teamMockServers | hoppscotch-backend | query | packages/hoppscotch-backend/src/mock-server/mock-server.resolver.ts::MockServerResolver.teamMockServers | packages/hoppscotch-backend/src/mock-server/mock-server.resolver.ts:93 |
| mockServer | hoppscotch-backend | query | packages/hoppscotch-backend/src/mock-server/mock-server.resolver.ts::MockServerResolver.mockServer | packages/hoppscotch-backend/src/mock-server/mock-server.resolver.ts:106 |
| mockServerLogs | hoppscotch-backend | query | packages/hoppscotch-backend/src/mock-server/mock-server.resolver.ts::MockServerResolver.mockServerLogs | packages/hoppscotch-backend/src/mock-server/mock-server.resolver.ts:126 |
| createMockServer | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/mock-server/mock-server.resolver.ts::MockServerResolver.createMockServer | packages/hoppscotch-backend/src/mock-server/mock-server.resolver.ts:152 |
| updateMockServer | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/mock-server/mock-server.resolver.ts::MockServerResolver.updateMockServer | packages/hoppscotch-backend/src/mock-server/mock-server.resolver.ts:173 |
| deleteMockServer | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/mock-server/mock-server.resolver.ts::MockServerResolver.deleteMockServer | packages/hoppscotch-backend/src/mock-server/mock-server.resolver.ts:192 |
| deleteMockServerLog | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/mock-server/mock-server.resolver.ts::MockServerResolver.deleteMockServerLog | packages/hoppscotch-backend/src/mock-server/mock-server.resolver.ts:209 |
| sortTeamCollections | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/orchestration/sort/sort-team-collection.resolver.ts::SortTeamCollectionResolver.sortTeamCollections | packages/hoppscotch-backend/src/orchestration/sort/sort-team-collection.resolver.ts:29 |
| teamRootCollectionsSorted | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/orchestration/sort/sort-team-collection.resolver.ts::SortTeamCollectionResolver.teamRootCollectionsSorted | packages/hoppscotch-backend/src/orchestration/sort/sort-team-collection.resolver.ts:72 |
| teamChildCollectionsSorted | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/orchestration/sort/sort-team-collection.resolver.ts::SortTeamCollectionResolver.teamChildCollectionsSorted | packages/hoppscotch-backend/src/orchestration/sort/sort-team-collection.resolver.ts:94 |
| sortUserCollections | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/orchestration/sort/sort-user-collection.resolver.ts::SortUserCollectionResolver.sortUserCollections | packages/hoppscotch-backend/src/orchestration/sort/sort-user-collection.resolver.ts:28 |
| userRootCollectionsSorted | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/orchestration/sort/sort-user-collection.resolver.ts::SortUserCollectionResolver.userRootCollectionsSorted | packages/hoppscotch-backend/src/orchestration/sort/sort-user-collection.resolver.ts:61 |
| userChildCollectionsSorted | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/orchestration/sort/sort-user-collection.resolver.ts::SortUserCollectionResolver.userChildCollectionsSorted | packages/hoppscotch-backend/src/orchestration/sort/sort-user-collection.resolver.ts:71 |
| publishedDoc | hoppscotch-backend | query | packages/hoppscotch-backend/src/published-docs/published-docs.resolver.ts::PublishedDocsResolver.publishedDoc | packages/hoppscotch-backend/src/published-docs/published-docs.resolver.ts:88 |
| userPublishedDocsList | hoppscotch-backend | query | packages/hoppscotch-backend/src/published-docs/published-docs.resolver.ts::PublishedDocsResolver.userPublishedDocsList | packages/hoppscotch-backend/src/published-docs/published-docs.resolver.ts:107 |
| teamPublishedDocsList | hoppscotch-backend | query | packages/hoppscotch-backend/src/published-docs/published-docs.resolver.ts::PublishedDocsResolver.teamPublishedDocsList | packages/hoppscotch-backend/src/published-docs/published-docs.resolver.ts:127 |
| createPublishedDoc | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/published-docs/published-docs.resolver.ts::PublishedDocsResolver.createPublishedDoc | packages/hoppscotch-backend/src/published-docs/published-docs.resolver.ts:145 |
| updatePublishedDoc | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/published-docs/published-docs.resolver.ts::PublishedDocsResolver.updatePublishedDoc | packages/hoppscotch-backend/src/published-docs/published-docs.resolver.ts:167 |
| deletePublishedDoc | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/published-docs/published-docs.resolver.ts::PublishedDocsResolver.deletePublishedDoc | packages/hoppscotch-backend/src/published-docs/published-docs.resolver.ts:196 |
| shortcode | hoppscotch-backend | query | packages/hoppscotch-backend/src/shortcode/shortcode.resolver.ts::ShortcodeResolver.shortcode | packages/hoppscotch-backend/src/shortcode/shortcode.resolver.ts:36 |
| myShortcodes | hoppscotch-backend | query | packages/hoppscotch-backend/src/shortcode/shortcode.resolver.ts::ShortcodeResolver.myShortcodes | packages/hoppscotch-backend/src/shortcode/shortcode.resolver.ts:54 |
| createShortcode | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/shortcode/shortcode.resolver.ts::ShortcodeResolver.createShortcode | packages/hoppscotch-backend/src/shortcode/shortcode.resolver.ts:63 |
| updateEmbedProperties | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/shortcode/shortcode.resolver.ts::ShortcodeResolver.updateEmbedProperties | packages/hoppscotch-backend/src/shortcode/shortcode.resolver.ts:91 |
| revokeShortcode | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/shortcode/shortcode.resolver.ts::ShortcodeResolver.revokeShortcode | packages/hoppscotch-backend/src/shortcode/shortcode.resolver.ts:119 |
| myShortcodesCreated | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/shortcode/shortcode.resolver.ts::ShortcodeResolver.myShortcodesCreated | packages/hoppscotch-backend/src/shortcode/shortcode.resolver.ts:141 |
| myShortcodesUpdated | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/shortcode/shortcode.resolver.ts::ShortcodeResolver.myShortcodesUpdated | packages/hoppscotch-backend/src/shortcode/shortcode.resolver.ts:151 |
| myShortcodesRevoked | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/shortcode/shortcode.resolver.ts::ShortcodeResolver.myShortcodesRevoked | packages/hoppscotch-backend/src/shortcode/shortcode.resolver.ts:161 |
| exportCollectionsToJSON | hoppscotch-backend | query | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts::TeamCollectionResolver.exportCollectionsToJSON | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts:92 |
| exportCollectionToJSON | hoppscotch-backend | query | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts::TeamCollectionResolver.exportCollectionToJSON | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts:113 |
| rootCollectionsOfTeam | hoppscotch-backend | query | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts::TeamCollectionResolver.rootCollectionsOfTeam | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts:142 |
| collection | hoppscotch-backend | query | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts::TeamCollectionResolver.collection | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts:160 |
| createRootCollection | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts::TeamCollectionResolver.createRootCollection | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts:189 |
| importCollectionsFromJSON | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts::TeamCollectionResolver.importCollectionsFromJSON | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts:206 |
| createChildCollection | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts::TeamCollectionResolver.createChildCollection | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts:242 |
| renameCollection | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts::TeamCollectionResolver.renameCollection | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts:265 |
| deleteCollection | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts::TeamCollectionResolver.deleteCollection | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts:281 |
| moveCollection | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts::TeamCollectionResolver.moveCollection | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts:302 |
| updateCollectionOrder | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts::TeamCollectionResolver.updateCollectionOrder | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts:316 |
| updateTeamCollection | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts::TeamCollectionResolver.updateTeamCollection | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts:330 |
| duplicateTeamCollection | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts::TeamCollectionResolver.duplicateTeamCollection | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts:347 |
| teamCollectionAdded | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts::TeamCollectionResolver.teamCollectionAdded | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts:376 |
| teamCollectionUpdated | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts::TeamCollectionResolver.teamCollectionUpdated | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts:398 |
| teamCollectionRemoved | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts::TeamCollectionResolver.teamCollectionRemoved | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts:420 |
| teamCollectionMoved | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts::TeamCollectionResolver.teamCollectionMoved | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts:442 |
| collectionOrderUpdated | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts::TeamCollectionResolver.collectionOrderUpdated | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts:464 |
| createTeamEnvironment | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/team-environments/team-environments.resolver.ts::TeamEnvironmentsResolver.createTeamEnvironment | packages/hoppscotch-backend/src/team-environments/team-environments.resolver.ts:35 |
| deleteTeamEnvironment | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/team-environments/team-environments.resolver.ts::TeamEnvironmentsResolver.deleteTeamEnvironment | packages/hoppscotch-backend/src/team-environments/team-environments.resolver.ts:54 |
| updateTeamEnvironment | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/team-environments/team-environments.resolver.ts::TeamEnvironmentsResolver.updateTeamEnvironment | packages/hoppscotch-backend/src/team-environments/team-environments.resolver.ts:75 |
| deleteAllVariablesFromTeamEnvironment | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/team-environments/team-environments.resolver.ts::TeamEnvironmentsResolver.deleteAllVariablesFromTeamEnvironment | packages/hoppscotch-backend/src/team-environments/team-environments.resolver.ts:95 |
| createDuplicateEnvironment | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/team-environments/team-environments.resolver.ts::TeamEnvironmentsResolver.createDuplicateEnvironment | packages/hoppscotch-backend/src/team-environments/team-environments.resolver.ts:117 |
| teamEnvironmentUpdated | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/team-environments/team-environments.resolver.ts::TeamEnvironmentsResolver.teamEnvironmentUpdated | packages/hoppscotch-backend/src/team-environments/team-environments.resolver.ts:145 |
| teamEnvironmentCreated | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/team-environments/team-environments.resolver.ts::TeamEnvironmentsResolver.teamEnvironmentCreated | packages/hoppscotch-backend/src/team-environments/team-environments.resolver.ts:167 |
| teamEnvironmentDeleted | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/team-environments/team-environments.resolver.ts::TeamEnvironmentsResolver.teamEnvironmentDeleted | packages/hoppscotch-backend/src/team-environments/team-environments.resolver.ts:189 |
| teamInvitation | hoppscotch-backend | query | packages/hoppscotch-backend/src/team-invitation/team-invitation.resolver.ts::TeamInvitationResolver.teamInvitation | packages/hoppscotch-backend/src/team-invitation/team-invitation.resolver.ts:78 |
| createTeamInvitation | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/team-invitation/team-invitation.resolver.ts::TeamInvitationResolver.createTeamInvitation | packages/hoppscotch-backend/src/team-invitation/team-invitation.resolver.ts:98 |
| revokeTeamInvitation | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/team-invitation/team-invitation.resolver.ts::TeamInvitationResolver.revokeTeamInvitation | packages/hoppscotch-backend/src/team-invitation/team-invitation.resolver.ts:118 |
| acceptTeamInvitation | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/team-invitation/team-invitation.resolver.ts::TeamInvitationResolver.acceptTeamInvitation | packages/hoppscotch-backend/src/team-invitation/team-invitation.resolver.ts:136 |
| teamInvitationAdded | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/team-invitation/team-invitation.resolver.ts::TeamInvitationResolver.teamInvitationAdded | packages/hoppscotch-backend/src/team-invitation/team-invitation.resolver.ts:165 |
| teamInvitationRemoved | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/team-invitation/team-invitation.resolver.ts::TeamInvitationResolver.teamInvitationRemoved | packages/hoppscotch-backend/src/team-invitation/team-invitation.resolver.ts:187 |
| searchForRequest | hoppscotch-backend | query | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts::TeamRequestResolver.searchForRequest | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts:76 |
| request | hoppscotch-backend | query | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts::TeamRequestResolver.request | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts:95 |
| requestsInCollection | hoppscotch-backend | query | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts::TeamRequestResolver.requestsInCollection | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts:117 |
| createRequestInCollection | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts::TeamRequestResolver.createRequestInCollection | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts:131 |
| updateRequest | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts::TeamRequestResolver.updateRequest | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts:161 |
| deleteRequest | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts::TeamRequestResolver.deleteRequest | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts:190 |
| updateLookUpRequestOrder | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts::TeamRequestResolver.updateLookUpRequestOrder | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts:209 |
| moveRequest | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts::TeamRequestResolver.moveRequest | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts:229 |
| teamRequestAdded | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts::TeamRequestResolver.teamRequestAdded | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts:253 |
| teamRequestUpdated | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts::TeamRequestResolver.teamRequestUpdated | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts:275 |
| teamRequestDeleted | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts::TeamRequestResolver.teamRequestDeleted | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts:298 |
| requestOrderUpdated | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts::TeamRequestResolver.requestOrderUpdated | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts:321 |
| requestMoved | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts::TeamRequestResolver.requestMoved | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts:344 |
| myTeams | hoppscotch-backend | query | packages/hoppscotch-backend/src/team/team.resolver.ts::TeamResolver.myTeams | packages/hoppscotch-backend/src/team/team.resolver.ts:114 |
| team | hoppscotch-backend | query | packages/hoppscotch-backend/src/team/team.resolver.ts::TeamResolver.team | packages/hoppscotch-backend/src/team/team.resolver.ts:138 |
| teamsOfUserByAdmin | hoppscotch-backend | query | packages/hoppscotch-backend/src/team/team.resolver.ts::TeamResolver.teamsOfUserByAdmin | packages/hoppscotch-backend/src/team/team.resolver.ts:153 |
| createTeam | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/team/team.resolver.ts::TeamResolver.createTeam | packages/hoppscotch-backend/src/team/team.resolver.ts:187 |
| leaveTeam | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/team/team.resolver.ts::TeamResolver.leaveTeam | packages/hoppscotch-backend/src/team/team.resolver.ts:201 |
| removeTeamMember | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/team/team.resolver.ts::TeamResolver.removeTeamMember | packages/hoppscotch-backend/src/team/team.resolver.ts:220 |
| renameTeam | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/team/team.resolver.ts::TeamResolver.renameTeam | packages/hoppscotch-backend/src/team/team.resolver.ts:245 |
| deleteTeam | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/team/team.resolver.ts::TeamResolver.deleteTeam | packages/hoppscotch-backend/src/team/team.resolver.ts:261 |
| updateTeamAccessRole | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/team/team.resolver.ts::TeamResolver.updateTeamAccessRole | packages/hoppscotch-backend/src/team/team.resolver.ts:275 |
| teamMemberAdded | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/team/team.resolver.ts::TeamResolver.teamMemberAdded | packages/hoppscotch-backend/src/team/team.resolver.ts:317 |
| teamMemberUpdated | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/team/team.resolver.ts::TeamResolver.teamMemberUpdated | packages/hoppscotch-backend/src/team/team.resolver.ts:340 |
| teamMemberRemoved | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/team/team.resolver.ts::TeamResolver.teamMemberRemoved | packages/hoppscotch-backend/src/team/team.resolver.ts:363 |
| rootRESTUserCollections | hoppscotch-backend | query | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.rootRESTUserCollections | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts:102 |
| rootGQLUserCollections | hoppscotch-backend | query | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.rootGQLUserCollections | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts:118 |
| userCollection | hoppscotch-backend | query | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.userCollection | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts:134 |
| exportUserCollectionsToJSON | hoppscotch-backend | query | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.exportUserCollectionsToJSON | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts:163 |
| exportUserCollectionToJSON | hoppscotch-backend | query | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.exportUserCollectionToJSON | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts:196 |
| createRESTRootUserCollection | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.createRESTRootUserCollection | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts:220 |
| createGQLRootUserCollection | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.createGQLRootUserCollection | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts:242 |
| createGQLChildUserCollection | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.createGQLChildUserCollection | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts:263 |
| createRESTChildUserCollection | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.createRESTChildUserCollection | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts:284 |
| renameUserCollection | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.renameUserCollection | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts:305 |
| deleteUserCollection | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.deleteUserCollection | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts:324 |
| moveUserCollection | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.moveUserCollection | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts:346 |
| updateUserCollectionOrder | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.updateUserCollectionOrder | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts:366 |
| importUserCollectionsFromJSON | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.importUserCollectionsFromJSON | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts:385 |
| updateUserCollection | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.updateUserCollection | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts:404 |
| duplicateUserCollection | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.duplicateUserCollection | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts:424 |
| userCollectionCreated | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.userCollectionCreated | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts:457 |
| userCollectionUpdated | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.userCollectionUpdated | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts:467 |
| userCollectionRemoved | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.userCollectionRemoved | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts:477 |
| userCollectionMoved | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.userCollectionMoved | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts:487 |
| userCollectionOrderUpdated | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.userCollectionOrderUpdated | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts:497 |
| userCollectionDuplicated | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.userCollectionDuplicated | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts:507 |
| createUserEnvironment | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/user-environment/user-environments.resolver.ts::UserEnvironmentsResolver.createUserEnvironment | packages/hoppscotch-backend/src/user-environment/user-environments.resolver.ts:28 |
| createUserGlobalEnvironment | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/user-environment/user-environments.resolver.ts::UserEnvironmentsResolver.createUserGlobalEnvironment | packages/hoppscotch-backend/src/user-environment/user-environments.resolver.ts:58 |
| updateUserEnvironment | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/user-environment/user-environments.resolver.ts::UserEnvironmentsResolver.updateUserEnvironment | packages/hoppscotch-backend/src/user-environment/user-environments.resolver.ts:82 |
| deleteUserEnvironment | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/user-environment/user-environments.resolver.ts::UserEnvironmentsResolver.deleteUserEnvironment | packages/hoppscotch-backend/src/user-environment/user-environments.resolver.ts:117 |
| deleteUserEnvironments | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/user-environment/user-environments.resolver.ts::UserEnvironmentsResolver.deleteUserEnvironments | packages/hoppscotch-backend/src/user-environment/user-environments.resolver.ts:136 |
| clearGlobalEnvironments | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/user-environment/user-environments.resolver.ts::UserEnvironmentsResolver.clearGlobalEnvironments | packages/hoppscotch-backend/src/user-environment/user-environments.resolver.ts:144 |
| userEnvironmentCreated | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/user-environment/user-environments.resolver.ts::UserEnvironmentsResolver.userEnvironmentCreated | packages/hoppscotch-backend/src/user-environment/user-environments.resolver.ts:167 |
| userEnvironmentUpdated | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/user-environment/user-environments.resolver.ts::UserEnvironmentsResolver.userEnvironmentUpdated | packages/hoppscotch-backend/src/user-environment/user-environments.resolver.ts:177 |
| userEnvironmentDeleted | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/user-environment/user-environments.resolver.ts::UserEnvironmentsResolver.userEnvironmentDeleted | packages/hoppscotch-backend/src/user-environment/user-environments.resolver.ts:187 |
| userEnvironmentDeleteMany | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/user-environment/user-environments.resolver.ts::UserEnvironmentsResolver.userEnvironmentDeleteMany | packages/hoppscotch-backend/src/user-environment/user-environments.resolver.ts:197 |
| createUserHistory | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/user-history/user-history.resolver.ts::UserHistoryResolver.createUserHistory | packages/hoppscotch-backend/src/user-history/user-history.resolver.ts:30 |
| toggleHistoryStarStatus | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/user-history/user-history.resolver.ts::UserHistoryResolver.toggleHistoryStarStatus | packages/hoppscotch-backend/src/user-history/user-history.resolver.ts:63 |
| removeRequestFromHistory | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/user-history/user-history.resolver.ts::UserHistoryResolver.removeRequestFromHistory | packages/hoppscotch-backend/src/user-history/user-history.resolver.ts:82 |
| deleteAllUserHistory | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/user-history/user-history.resolver.ts::UserHistoryResolver.deleteAllUserHistory | packages/hoppscotch-backend/src/user-history/user-history.resolver.ts:102 |
| userHistoryCreated | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/user-history/user-history.resolver.ts::UserHistoryResolver.userHistoryCreated | packages/hoppscotch-backend/src/user-history/user-history.resolver.ts:127 |
| userHistoryUpdated | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/user-history/user-history.resolver.ts::UserHistoryResolver.userHistoryUpdated | packages/hoppscotch-backend/src/user-history/user-history.resolver.ts:137 |
| userHistoryDeleted | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/user-history/user-history.resolver.ts::UserHistoryResolver.userHistoryDeleted | packages/hoppscotch-backend/src/user-history/user-history.resolver.ts:147 |
| userHistoryDeletedMany | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/user-history/user-history.resolver.ts::UserHistoryResolver.userHistoryDeletedMany | packages/hoppscotch-backend/src/user-history/user-history.resolver.ts:157 |
| userHistoryAllDeleted | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/user-history/user-history.resolver.ts::UserHistoryResolver.userHistoryAllDeleted | packages/hoppscotch-backend/src/user-history/user-history.resolver.ts:167 |
| userRESTRequests | hoppscotch-backend | query | packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts::UserRequestResolver.userRESTRequests | packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts:51 |
| userGQLRequests | hoppscotch-backend | query | packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts::UserRequestResolver.userGQLRequests | packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts:70 |
| userRequest | hoppscotch-backend | query | packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts::UserRequestResolver.userRequest | packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts:89 |
| createRESTUserRequest | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts::UserRequestResolver.createRESTUserRequest | packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts:109 |
| createGQLUserRequest | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts::UserRequestResolver.createGQLUserRequest | packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts:128 |
| updateRESTUserRequest | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts::UserRequestResolver.updateRESTUserRequest | packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts:147 |
| updateGQLUserRequest | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts::UserRequestResolver.updateGQLUserRequest | packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts:166 |
| deleteUserRequest | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts::UserRequestResolver.deleteUserRequest | packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts:185 |
| moveUserRequest | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts::UserRequestResolver.moveUserRequest | packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts:204 |
| userRequestCreated | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts::UserRequestResolver.userRequestCreated | packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts:227 |
| userRequestUpdated | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts::UserRequestResolver.userRequestUpdated | packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts:237 |
| userRequestDeleted | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts::UserRequestResolver.userRequestDeleted | packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts:247 |
| userRequestMoved | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts::UserRequestResolver.userRequestMoved | packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts:257 |
| createUserSettings | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/user-settings/user-settings.resolver.ts::UserSettingsResolver.createUserSettings | packages/hoppscotch-backend/src/user-settings/user-settings.resolver.ts:29 |
| updateUserSettings | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/user-settings/user-settings.resolver.ts::UserSettingsResolver.updateUserSettings | packages/hoppscotch-backend/src/user-settings/user-settings.resolver.ts:48 |
| userSettingsCreated | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/user-settings/user-settings.resolver.ts::UserSettingsResolver.userSettingsCreated | packages/hoppscotch-backend/src/user-settings/user-settings.resolver.ts:71 |
| userSettingsUpdated | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/user-settings/user-settings.resolver.ts::UserSettingsResolver.userSettingsUpdated | packages/hoppscotch-backend/src/user-settings/user-settings.resolver.ts:81 |
| me | hoppscotch-backend | query | packages/hoppscotch-backend/src/user/user.resolver.ts::UserResolver.me | packages/hoppscotch-backend/src/user/user.resolver.ts:29 |
| updateUserSessions | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/user/user.resolver.ts::UserResolver.updateUserSessions | packages/hoppscotch-backend/src/user/user.resolver.ts:39 |
| updateDisplayName | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/user/user.resolver.ts::UserResolver.updateDisplayName | packages/hoppscotch-backend/src/user/user.resolver.ts:66 |
| deleteUser | hoppscotch-backend | mutation | packages/hoppscotch-backend/src/user/user.resolver.ts::UserResolver.deleteUser | packages/hoppscotch-backend/src/user/user.resolver.ts:88 |
| userUpdated | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/user/user.resolver.ts::UserResolver.userUpdated | packages/hoppscotch-backend/src/user/user.resolver.ts:105 |
| userDeleted | hoppscotch-backend | subscription | packages/hoppscotch-backend/src/user/user.resolver.ts::UserResolver.userDeleted | packages/hoppscotch-backend/src/user/user.resolver.ts:114 |

### page

| module | template | route | title | layout | module_root | rendered_by | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| @hoppscotch/common | packages/hoppscotch-common/src/pages/index.vue | / | REST | packages/hoppscotch-common/src/layouts/default.vue |  |  |  |
| @hoppscotch/common | packages/hoppscotch-common/src/pages/graphql.vue | /graphql | GraphQL |  |  |  |  |
| @hoppscotch/common | packages/hoppscotch-common/src/pages/realtime.vue | /realtime | Realtime |  |  |  |  |
| @hoppscotch/common | packages/hoppscotch-common/src/pages/realtime/websocket.vue | /realtime/websocket | WebSocket |  |  |  |  |
| @hoppscotch/common | packages/hoppscotch-common/src/pages/realtime/sse.vue | /realtime/sse | SSE |  |  |  |  |
| @hoppscotch/common | packages/hoppscotch-common/src/pages/realtime/socketio.vue | /realtime/socketio | Socket.IO |  |  |  |  |
| @hoppscotch/common | packages/hoppscotch-common/src/pages/realtime/mqtt.vue | /realtime/mqtt | MQTT |  |  |  |  |
| @hoppscotch/common | packages/hoppscotch-common/src/pages/settings.vue | /settings | Settings |  |  |  |  |
| @hoppscotch/common | packages/hoppscotch-common/src/pages/profile.vue | /profile | Profile |  |  |  |  |
| @hoppscotch/common | packages/hoppscotch-common/src/pages/profile/index.vue | /profile |  |  |  |  |  |
| @hoppscotch/common | packages/hoppscotch-common/src/pages/profile/teams.vue | /profile/teams |  |  |  |  |  |
| @hoppscotch/common | packages/hoppscotch-common/src/pages/profile/tokens.vue | /profile/tokens |  |  |  |  |  |
| @hoppscotch/common | packages/hoppscotch-common/src/pages/enter.vue | /enter |  | packages/hoppscotch-common/src/layouts/empty.vue |  |  |  |
| @hoppscotch/common | packages/hoppscotch-common/src/pages/import.vue | /import |  |  |  |  |  |
| @hoppscotch/common | packages/hoppscotch-common/src/pages/join-team.vue | /join-team |  |  |  |  |  |
| @hoppscotch/common | packages/hoppscotch-common/src/pages/oauth.vue | /oauth |  |  |  |  |  |
| @hoppscotch/common | packages/hoppscotch-common/src/pages/r/_id.vue | /r/:id |  |  |  |  |  |
| @hoppscotch/common | packages/hoppscotch-common/src/pages/e/_id.vue | /e/:id |  |  |  |  |  |
| @hoppscotch/common | packages/hoppscotch-common/src/pages/view/_id/_version.vue | /view/:id/:version |  |  |  |  |  |
| @hoppscotch/common | packages/hoppscotch-common/src/pages/_.vue | every other path (error page) |  |  |  |  |  |
| @hoppscotch/selfhost-web | packages/hoppscotch-selfhost-web/src/pages/device-login.vue | /device-login |  |  |  |  |  |
| hoppscotch-sh-admin | packages/hoppscotch-sh-admin/src/pages/index.vue | / |  |  |  |  |  |
| hoppscotch-sh-admin | packages/hoppscotch-sh-admin/src/pages/enter.vue | /enter |  |  |  |  |  |
| hoppscotch-sh-admin | packages/hoppscotch-sh-admin/src/pages/dashboard.vue | /dashboard |  |  |  |  |  |
| hoppscotch-sh-admin | packages/hoppscotch-sh-admin/src/pages/onboarding.vue | /onboarding |  |  |  |  |  |
| hoppscotch-sh-admin | packages/hoppscotch-sh-admin/src/pages/setup.vue | /setup |  |  |  |  |  |
| hoppscotch-sh-admin | packages/hoppscotch-sh-admin/src/pages/settings.vue | /settings |  |  |  |  |  |
| hoppscotch-sh-admin | packages/hoppscotch-sh-admin/src/pages/users/index.vue | /users |  |  |  |  |  |
| hoppscotch-sh-admin | packages/hoppscotch-sh-admin/src/pages/users/_id.vue | /users/:id |  |  |  |  |  |
| hoppscotch-sh-admin | packages/hoppscotch-sh-admin/src/pages/users/invited.vue | /users/invited |  |  |  |  |  |
| hoppscotch-sh-admin | packages/hoppscotch-sh-admin/src/pages/teams/index.vue | /teams |  |  |  |  |  |
| hoppscotch-sh-admin | packages/hoppscotch-sh-admin/src/pages/teams/_id.vue | /teams/:id |  |  |  |  |  |
| hoppscotch-sh-admin | packages/hoppscotch-sh-admin/src/pages/_.vue | every other path (error page) |  |  |  |  |  |
| hoppscotch-desktop@packages/hoppscotch-desktop | packages/hoppscotch-desktop/src/views/StandardHome.vue | / |  |  | packages/hoppscotch-desktop | packages/hoppscotch-desktop/src/router.ts:8 | the router loads PortableHome.vue instead when the command is_portable_mode answers true |
| hoppscotch-desktop@packages/hoppscotch-desktop | packages/hoppscotch-desktop/src/views/PortableHome.vue | / |  |  | packages/hoppscotch-desktop | packages/hoppscotch-desktop/src/router.ts:8 |  |
| hoppscotch-agent@packages/hoppscotch-agent | packages/hoppscotch-agent/src/pages/otp.vue |  |  |  | packages/hoppscotch-agent |  | no router: the window shows the view the Rust core asks for with an event |
| hoppscotch-agent@packages/hoppscotch-agent | packages/hoppscotch-agent/src/pages/registrations.vue |  |  |  | packages/hoppscotch-agent |  |  |

### action

None.

### main

| module | symbol | how | module_root |
| --- | --- | --- | --- |
| hoppscotch-backend | packages/hoppscotch-backend/src/main.ts::bootstrap | nest start, or node dist/main in the images; with GENERATE_GQL_SCHEMA set the same file only writes the schema (emitGQLSchemaFile) |  |
| @hoppscotch/selfhost-web | packages/hoppscotch-selfhost-web/src/main.ts::initApp | the script of index.html; it calls createHoppApp of @hoppscotch/common with the self-host platform |  |
| @hoppscotch/common | packages/hoppscotch-common/src/index.ts::createHoppApp | library entry: started by the self-host web app, never on its own |  |
| hoppscotch-sh-admin | packages/hoppscotch-sh-admin/src/main.ts:68 | the script of index.html |  |
| hoppscotch-desktop@packages/hoppscotch-desktop | packages/hoppscotch-desktop/src/main.ts:15 | the script of the launcher page | packages/hoppscotch-desktop |
| hoppscotch-desktop@packages/hoppscotch-desktop | packages/hoppscotch-desktop/src-tauri/src/lib.rs::run | called by src/main.rs::main | packages/hoppscotch-desktop/src-tauri |
| hoppscotch-agent@packages/hoppscotch-agent | packages/hoppscotch-agent/src/main.ts:11 | the script of the Agent's window | packages/hoppscotch-agent |
| hoppscotch-agent@packages/hoppscotch-agent | packages/hoppscotch-agent/src-tauri/src/lib.rs::run | called by src/main.rs::main; it also starts the HTTP server on 127.0.0.1:9119 | packages/hoppscotch-agent/src-tauri |
| @hoppscotch/cli | packages/hoppscotch-cli/src/index.ts::cli | bin/hopp.js, the hopp command |  |
| hoppscotch-selfhost-web/webapp-server | packages/hoppscotch-selfhost-web/webapp-server/main.go::main | the webapp-server binary |  |
| webapp-bundler | packages/hoppscotch-desktop/crates/webapp-bundler/src/main.rs::main | build tool: run by the prepare-web script and by the desktop workflow |  |
| hoppscotch-app | aio_run.mjs:120 | the command of the all-in-one image: starts Caddy, the back end and webapp-server |  |
| hoppscotch-backend | packages/hoppscotch-backend/prod_run.mjs | the command of the backend image |  |
| @hoppscotch/selfhost-web | packages/hoppscotch-selfhost-web/prod_run.mjs | run by the command of the app image before webapp-server and Caddy |  |
| hoppscotch-sh-admin | packages/hoppscotch-sh-admin/prod_run.mjs | the command of the sh_admin image |  |
| tauri-app@packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app/src-tauri/src/main.rs | the example app of the in-repository plugin copy | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app/src-tauri |

### scheduled

| module | what | symbol | at | every | started_at |
| --- | --- | --- | --- | --- | --- |
| hoppscotch-backend | weekly telemetry: counts of users and workspaces sent to PostHog when INFRA.ALLOW_ANALYTICS_COLLECTION is true | packages/hoppscotch-backend/src/posthog/posthog.service.ts::PostHogService.handleCron | packages/hoppscotch-backend/src/posthog/posthog.service.ts:28 | CronExpression.EVERY_WEEK | packages/hoppscotch-backend/src/app.module.ts:124 |
| hoppscotch-app | health check of the all-in-one container: healthcheck.sh asks the three ports, or /backend/ping in sub-path mode | healthcheck.sh | prod.Dockerfile:356 | 2 seconds, after a start period of 15 seconds |  |

### event

| module | what | at | runs_in | module_root | listened_at |
| --- | --- | --- | --- | --- | --- |
|  | Node.js CI: on a push or a pull request to main, next or patch | .github/workflows/tests.yml:4 | GitHub Actions |  |  |
|  | Push containers to Docker Hub on release: on a tag x.y.z or by hand | .github/workflows/release-push-docker.yml:5 | GitHub Actions |  |  |
|  | build of the desktop app, started by hand with a version and a branch | .github/workflows/build-hoppscotch-desktop.yml:3 | GitHub Actions |  |  |
|  | build of the Agent, started by hand with a version and a branch | .github/workflows/build-hoppscotch-agent.yml:3 | GitHub Actions |  |  |
| hoppscotch-desktop@packages/hoppscotch-desktop | Tauri event hopp_auth://token: the tokens the token receiver got from the browser | packages/hoppscotch-desktop/src-tauri/src/server.rs:36 |  | packages/hoppscotch-desktop/src-tauri | packages/hoppscotch-selfhost-web/src/components/Login.vue:83 |
| hoppscotch-desktop@packages/hoppscotch-desktop | Tauri event scheme-request-received: a deep link of the app's URL scheme was opened | packages/hoppscotch-desktop/src-tauri/src/lib.rs:47 |  | packages/hoppscotch-desktop/src-tauri | packages/hoppscotch-selfhost-web/src/platform/auth/desktop/index.ts:453 |
| hoppscotch-desktop@packages/hoppscotch-desktop | Tauri event updater-event: progress of an update | packages/hoppscotch-desktop/src-tauri/src/updater.rs:80 |  | packages/hoppscotch-desktop/src-tauri | packages/hoppscotch-desktop/src/services/updater.client.ts:61, packages/hoppscotch-common/src/composables/update-check.ts:283 |
| hoppscotch-agent@packages/hoppscotch-agent | Tauri event registration-received: the one-time code to show | packages/hoppscotch-agent/src-tauri/src/controller.rs:71 |  | packages/hoppscotch-agent/src-tauri | packages/hoppscotch-agent/src/pages/otp.vue:78 |
| hoppscotch-agent@packages/hoppscotch-agent | Tauri event authenticated: a web app completed its registration | packages/hoppscotch-agent/src-tauri/src/controller.rs:169 |  | packages/hoppscotch-agent/src-tauri | packages/hoppscotch-agent/src/pages/otp.vue:87 |
| hoppscotch-agent@packages/hoppscotch-agent | Tauri event show-registrations: the tray menu asks for the list of registrations | packages/hoppscotch-agent/src-tauri/src/tray.rs:91 |  | packages/hoppscotch-agent/src-tauri | packages/hoppscotch-agent/src/App.vue:213, packages/hoppscotch-agent/src/pages/registrations.vue:64 |
| hoppscotch-agent@packages/hoppscotch-agent | Tauri event show-otp-view: the window must show the code | packages/hoppscotch-agent/src-tauri/src/lib.rs:188 |  | packages/hoppscotch-agent/src-tauri | packages/hoppscotch-agent/src/App.vue:214 |
| hoppscotch-agent@packages/hoppscotch-agent | Tauri event window-hidden: the window was closed to the tray | packages/hoppscotch-agent/src-tauri/src/lib.rs:227 |  | packages/hoppscotch-agent/src-tauri | packages/hoppscotch-agent/src/pages/otp.vue:83 |
| hoppscotch-agent@packages/hoppscotch-agent | Tauri event single-instance: the program was started a second time (no listener in the repository) | packages/hoppscotch-agent/src-tauri/src/lib.rs:94 |  | packages/hoppscotch-agent/src-tauri |  |
| hoppscotch-backend | the 50 GraphQL subscriptions are events too: each is an entry of entry_points.graphql with operation subscription | packages/hoppscotch-backend/src/pubsub/pubsub.service.ts:20 |  |  |  |

### test

| module | runner | at | files | pattern | configured_in | module_root | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| hoppscotch-backend | jest | packages/hoppscotch-backend/src/access-token/access-token.service.spec.ts | 19 | src/**/*.spec.ts | packages/hoppscotch-backend/package.json |  |  |
| hoppscotch-backend | jest | packages/hoppscotch-backend/test/app.e2e-spec.ts | 1 | test/**/*.e2e-spec.ts | packages/hoppscotch-backend/test/jest-e2e.json |  |  |
| @hoppscotch/common | vitest | packages/hoppscotch-common/src/components/aichat/__tests__/message-links.spec.ts | 106 |  | packages/hoppscotch-common/vitest.config.mts |  |  |
| @hoppscotch/cli | vitest | packages/hoppscotch-cli/src/__tests__/e2e/commands/test.spec.ts | 28 |  | packages/hoppscotch-cli/vitest.config.ts |  |  |
| @hoppscotch/js-sandbox | vitest | packages/hoppscotch-js-sandbox/src/__tests__/cage-modules/crypto/encrypt-decrypt.spec.ts | 80 |  | packages/hoppscotch-js-sandbox/vite.config.ts |  |  |
| hoppscotch-desktop@packages/hoppscotch-desktop | vitest | packages/hoppscotch-desktop/src/__tests__/native-dep-pins.spec.ts | 2 |  | packages/hoppscotch-desktop/vitest.config.mts | packages/hoppscotch-desktop |  |
| hoppscotch-agent@packages/hoppscotch-agent | cargo test | packages/hoppscotch-agent/src-tauri/tests/trust_store.rs | 1 |  |  | packages/hoppscotch-agent/src-tauri | an integration test target; no source file of the crate has inline tests |
| hoppscotch-desktop@packages/hoppscotch-desktop | cargo test | packages/hoppscotch-desktop/src-tauri/src/server.rs:139 | 7 |  |  | packages/hoppscotch-desktop/src-tauri | inline #[test] modules in seven source files |
| hoppscotch-relay | cargo test | packages/hoppscotch-relay/src/lib.rs | 1 |  |  |  | inline tests |
| relay | cargo test | packages/hoppscotch-desktop/plugin-workspace/relay/src/trust.rs | 2 |  |  |  | inline tests in two source files |
| tauri-plugin-appload | cargo test | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/src/mapping.rs | 2 |  |  |  | inline tests in two source files |

### ipc

| name | kind | module | module_root | handler | at |
| --- | --- | --- | --- | --- | --- |
| is_portable | ipc_command | hoppscotch-desktop@packages/hoppscotch-desktop | packages/hoppscotch-desktop/src-tauri | packages/hoppscotch-desktop/src-tauri/src/lib.rs::is_portable | packages/hoppscotch-desktop/src-tauri/src/lib.rs:24 |
| hopp_auth_port | ipc_command | hoppscotch-desktop@packages/hoppscotch-desktop | packages/hoppscotch-desktop/src-tauri | packages/hoppscotch-desktop/src-tauri/src/lib.rs::hopp_auth_port | packages/hoppscotch-desktop/src-tauri/src/lib.rs:29 |
| quit_app | ipc_command | hoppscotch-desktop@packages/hoppscotch-desktop | packages/hoppscotch-desktop/src-tauri | packages/hoppscotch-desktop/src-tauri/src/lib.rs::quit_app | packages/hoppscotch-desktop/src-tauri/src/lib.rs:125 |
| check_and_backup_on_version_change | ipc_command | hoppscotch-desktop@packages/hoppscotch-desktop | packages/hoppscotch-desktop/src-tauri | packages/hoppscotch-desktop/src-tauri/src/backup.rs::check_and_backup_on_version_change | packages/hoppscotch-desktop/src-tauri/src/backup.rs:12 |
| set_desktop_config | ipc_command | hoppscotch-desktop@packages/hoppscotch-desktop | packages/hoppscotch-desktop/src-tauri | packages/hoppscotch-desktop/src-tauri/src/config.rs::set_desktop_config | packages/hoppscotch-desktop/src-tauri/src/config.rs:189 |
| check_for_updates | ipc_command | hoppscotch-desktop@packages/hoppscotch-desktop | packages/hoppscotch-desktop/src-tauri | packages/hoppscotch-desktop/src-tauri/src/updater.rs::check_for_updates | packages/hoppscotch-desktop/src-tauri/src/updater.rs:74 |
| download_and_install_update | ipc_command | hoppscotch-desktop@packages/hoppscotch-desktop | packages/hoppscotch-desktop/src-tauri | packages/hoppscotch-desktop/src-tauri/src/updater.rs::download_and_install_update | packages/hoppscotch-desktop/src-tauri/src/updater.rs:162 |
| restart_application | ipc_command | hoppscotch-desktop@packages/hoppscotch-desktop | packages/hoppscotch-desktop/src-tauri | packages/hoppscotch-desktop/src-tauri/src/updater.rs::restart_application | packages/hoppscotch-desktop/src-tauri/src/updater.rs:297 |
| cancel_update | ipc_command | hoppscotch-desktop@packages/hoppscotch-desktop | packages/hoppscotch-desktop/src-tauri | packages/hoppscotch-desktop/src-tauri/src/updater.rs::cancel_update | packages/hoppscotch-desktop/src-tauri/src/updater.rs:308 |
| get_download_progress | ipc_command | hoppscotch-desktop@packages/hoppscotch-desktop | packages/hoppscotch-desktop/src-tauri | packages/hoppscotch-desktop/src-tauri/src/updater.rs::get_download_progress | packages/hoppscotch-desktop/src-tauri/src/updater.rs:331 |
| is_portable_mode | ipc_command | hoppscotch-desktop@packages/hoppscotch-desktop | packages/hoppscotch-desktop/src-tauri | packages/hoppscotch-desktop/src-tauri/src/updater.rs::is_portable_mode | packages/hoppscotch-desktop/src-tauri/src/updater.rs:340 |
| get_config_dir | ipc_command | hoppscotch-desktop@packages/hoppscotch-desktop | packages/hoppscotch-desktop/src-tauri | packages/hoppscotch-desktop/src-tauri/src/path.rs::get_config_dir | packages/hoppscotch-desktop/src-tauri/src/path.rs:52 |
| get_latest_dir | ipc_command | hoppscotch-desktop@packages/hoppscotch-desktop | packages/hoppscotch-desktop/src-tauri | packages/hoppscotch-desktop/src-tauri/src/path.rs::get_latest_dir | packages/hoppscotch-desktop/src-tauri/src/path.rs:59 |
| get_instance_dir | ipc_command | hoppscotch-desktop@packages/hoppscotch-desktop | packages/hoppscotch-desktop/src-tauri | packages/hoppscotch-desktop/src-tauri/src/path.rs::get_instance_dir | packages/hoppscotch-desktop/src-tauri/src/path.rs:66 |
| get_store_dir | ipc_command | hoppscotch-desktop@packages/hoppscotch-desktop | packages/hoppscotch-desktop/src-tauri | packages/hoppscotch-desktop/src-tauri/src/path.rs::get_store_dir | packages/hoppscotch-desktop/src-tauri/src/path.rs:73 |
| get_backup_dir | ipc_command | hoppscotch-desktop@packages/hoppscotch-desktop | packages/hoppscotch-desktop/src-tauri | packages/hoppscotch-desktop/src-tauri/src/path.rs::get_backup_dir | packages/hoppscotch-desktop/src-tauri/src/path.rs:80 |
| get_logs_dir | ipc_command | hoppscotch-desktop@packages/hoppscotch-desktop | packages/hoppscotch-desktop/src-tauri | packages/hoppscotch-desktop/src-tauri/src/path.rs::get_logs_dir | packages/hoppscotch-desktop/src-tauri/src/path.rs:87 |
| get_appload_registry | ipc_command | hoppscotch-desktop@packages/hoppscotch-desktop | packages/hoppscotch-desktop/src-tauri | packages/hoppscotch-desktop/src-tauri/src/path.rs::get_appload_registry | packages/hoppscotch-desktop/src-tauri/src/path.rs:103 |
| read_log | ipc_command | hoppscotch-desktop@packages/hoppscotch-desktop | packages/hoppscotch-desktop/src-tauri | packages/hoppscotch-desktop/src-tauri/src/path.rs::read_log | packages/hoppscotch-desktop/src-tauri/src/path.rs:118 |
| append_log | ipc_command | hoppscotch-desktop@packages/hoppscotch-desktop | packages/hoppscotch-desktop/src-tauri | packages/hoppscotch-desktop/src-tauri/src/logger.rs::append_log | packages/hoppscotch-desktop/src-tauri/src/logger.rs:60 |
| get_otp | ipc_command | hoppscotch-agent@packages/hoppscotch-agent | packages/hoppscotch-agent/src-tauri | packages/hoppscotch-agent/src-tauri/src/command.rs::get_otp | packages/hoppscotch-agent/src-tauri/src/command.rs:11 |
| list_registrations | ipc_command | hoppscotch-agent@packages/hoppscotch-agent | packages/hoppscotch-agent/src-tauri | packages/hoppscotch-agent/src-tauri/src/command.rs::list_registrations | packages/hoppscotch-agent/src-tauri/src/command.rs:24 |

## 10. Routes and their callers

| module | method | path | from | caller | handler | address | note | through | how | built_at | module_root |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| hoppscotch-backend | POST | /graphql | @hoppscotch/common | packages/hoppscotch-common/src/helpers/backend/GQLClient.ts:141 | packages/hoppscotch-backend/src/app.module.ts::AppModule | VITE_BACKEND_GQL_URL | the urql client every typed document goes through; subscriptions use VITE_BACKEND_WS_URL at packages/hoppscotch-common/src/helpers/backend/GQLClient.ts:55 |  |  |  |  |
| hoppscotch-backend | POST | /graphql | @hoppscotch/selfhost-web | packages/hoppscotch-selfhost-web/src/platform/auth/web/index.ts:59 | packages/hoppscotch-backend/src/app.module.ts::AppModule | VITE_BACKEND_GQL_URL | a query written inline (the signed-in user), sent with axios |  |  |  |  |
| hoppscotch-backend | POST | /graphql | @hoppscotch/selfhost-web | packages/hoppscotch-selfhost-web/src/platform/auth/desktop/index.ts:119 | packages/hoppscotch-backend/src/app.module.ts::AppModule | VITE_BACKEND_GQL_URL | the same inline query of the signed-in user, sent through the native interceptor when the web app runs in the desktop window |  |  |  |  |
| hoppscotch-backend | POST | /graphql | hoppscotch-sh-admin | packages/hoppscotch-sh-admin/src/main.ts:39 | packages/hoppscotch-backend/src/app.module.ts::AppModule | VITE_BACKEND_GQL_URL |  |  |  |  |  |
| hoppscotch-backend | POST | /graphql | hoppscotch-sh-admin | packages/hoppscotch-sh-admin/src/helpers/backend/rest/authQuery.ts:5 | packages/hoppscotch-backend/src/app.module.ts::AppModule | VITE_BACKEND_GQL_URL | inline query Me posted with axios (gqlApi, packages/hoppscotch-sh-admin/src/helpers/axiosConfig.ts:12) |  |  |  |  |
| hoppscotch-backend | GET | /ping | hoppscotch-app | healthcheck.sh:24 | packages/hoppscotch-backend/src/app.controller.ts::AppController.ping | http://localhost:3170/ping |  | aio-multiport-setup.Caddyfile:29 |  |  |  |
| hoppscotch-backend | GET | /ping | hoppscotch-app | healthcheck.sh:20 | packages/hoppscotch-backend/src/app.controller.ts::AppController.ping | http://localhost:${HOPP_ALTERNATE_PORT}/backend/ping |  | aio-subpath-access.Caddyfile:20 |  |  |  |
| hoppscotch-backend | GET | /v1/auth/providers | @hoppscotch/selfhost-web | packages/hoppscotch-selfhost-web/src/platform/auth/web/api.ts:20 | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.getAuthProviders | ${VITE_BACKEND_API_URL}/auth/providers |  |  |  |  |  |
| hoppscotch-backend | GET | /v1/auth/providers | @hoppscotch/selfhost-web | packages/hoppscotch-selfhost-web/src/platform/auth/desktop/api.ts:20 | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.getAuthProviders | ${VITE_BACKEND_API_URL}/auth/providers |  |  |  |  |  |
| hoppscotch-backend | GET | /v1/auth/providers | hoppscotch-sh-admin | packages/hoppscotch-sh-admin/src/helpers/backend/rest/authQuery.ts:19 | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.getAuthProviders | baseURL VITE_BACKEND_API_URL |  |  |  |  |  |
| hoppscotch-backend | POST | /v1/auth/signin | @hoppscotch/selfhost-web | packages/hoppscotch-selfhost-web/src/platform/auth/web/index.ts:177 | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.signInMagicLink | ${VITE_BACKEND_API_URL}/auth/signin |  |  |  |  |  |
| hoppscotch-backend | POST | /v1/auth/signin | @hoppscotch/selfhost-web | packages/hoppscotch-selfhost-web/src/platform/auth/desktop/index.ts:329 | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.signInMagicLink | ${VITE_BACKEND_API_URL}/auth/signin?origin=desktop |  |  |  |  |  |
| hoppscotch-backend | POST | /v1/auth/signin | hoppscotch-sh-admin | packages/hoppscotch-sh-admin/src/helpers/backend/rest/authQuery.ts:21 | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.signInMagicLink | /auth/signin?origin=admin |  |  |  |  |  |
| hoppscotch-backend | POST | /v1/auth/verify | @hoppscotch/selfhost-web | packages/hoppscotch-selfhost-web/src/platform/auth/web/index.ts:309 | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.verify | ${VITE_BACKEND_API_URL}/auth/verify |  |  |  |  |  |
| hoppscotch-backend | POST | /v1/auth/verify | @hoppscotch/selfhost-web | packages/hoppscotch-selfhost-web/src/platform/auth/desktop/index.ts:533 | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.verify | ${VITE_BACKEND_API_URL}/auth/verify |  |  |  |  |  |
| hoppscotch-backend | POST | /v1/auth/verify | hoppscotch-sh-admin | packages/hoppscotch-sh-admin/src/helpers/backend/rest/authQuery.ts:28 | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.verify | /auth/verify |  |  |  |  |  |
| hoppscotch-backend | GET | /v1/auth/refresh | @hoppscotch/selfhost-web | packages/hoppscotch-selfhost-web/src/platform/auth/web/index.ts:155 | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.refresh | ${VITE_BACKEND_API_URL}/auth/refresh |  |  |  |  |  |
| hoppscotch-backend | GET | /v1/auth/refresh | @hoppscotch/selfhost-web | packages/hoppscotch-selfhost-web/src/platform/auth/desktop/index.ts:292 | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.refresh | ${VITE_BACKEND_API_URL}/auth/refresh |  |  |  |  |  |
| hoppscotch-backend | GET | /v1/auth/refresh | hoppscotch-sh-admin | packages/hoppscotch-sh-admin/src/helpers/backend/rest/authQuery.ts:17 | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.refresh | /auth/refresh |  |  |  |  |  |
| hoppscotch-backend | GET | /v1/auth/google | @hoppscotch/selfhost-web | packages/hoppscotch-selfhost-web/src/platform/auth/web/index.ts:33 | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.googleAuth | ${VITE_BACKEND_API_URL}/auth/google |  |  | navigation (window.location.href) |  |  |
| hoppscotch-backend | GET | /v1/auth/google | @hoppscotch/selfhost-web | packages/hoppscotch-selfhost-web/src/platform/auth/desktop/index.ts:93 | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.googleAuth | ${VITE_BACKEND_API_URL}/auth/google?redirect_uri=desktop |  |  | link opened in the system browser |  |  |
| hoppscotch-backend | GET | /v1/auth/google | hoppscotch-sh-admin | packages/hoppscotch-sh-admin/src/helpers/auth.ts:191 | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.googleAuth | ${VITE_BACKEND_API_URL}/auth/google?redirect_uri=${VITE_ADMIN_URL} |  |  | navigation |  |  |
| hoppscotch-backend | GET | /v1/auth/github | @hoppscotch/selfhost-web | packages/hoppscotch-selfhost-web/src/platform/auth/web/index.ts:29 | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.githubAuth | ${VITE_BACKEND_API_URL}/auth/github |  |  | navigation |  |  |
| hoppscotch-backend | GET | /v1/auth/github | @hoppscotch/selfhost-web | packages/hoppscotch-selfhost-web/src/platform/auth/desktop/index.ts:85 | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.githubAuth | ${VITE_BACKEND_API_URL}/auth/github?redirect_uri=desktop |  |  | link opened in the system browser |  |  |
| hoppscotch-backend | GET | /v1/auth/github | hoppscotch-sh-admin | packages/hoppscotch-sh-admin/src/helpers/auth.ts:197 | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.githubAuth | ${VITE_BACKEND_API_URL}/auth/github?redirect_uri=${VITE_ADMIN_URL} |  |  | navigation |  |  |
| hoppscotch-backend | GET | /v1/auth/microsoft | @hoppscotch/selfhost-web | packages/hoppscotch-selfhost-web/src/platform/auth/web/index.ts:37 | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.microsoftAuth | ${VITE_BACKEND_API_URL}/auth/microsoft |  |  | navigation |  |  |
| hoppscotch-backend | GET | /v1/auth/microsoft | @hoppscotch/selfhost-web | packages/hoppscotch-selfhost-web/src/platform/auth/desktop/index.ts:101 | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.microsoftAuth | ${VITE_BACKEND_API_URL}/auth/microsoft?redirect_uri=desktop |  |  | link opened in the system browser |  |  |
| hoppscotch-backend | GET | /v1/auth/microsoft | hoppscotch-sh-admin | packages/hoppscotch-sh-admin/src/helpers/auth.ts:203 | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.microsoftAuth | ${VITE_BACKEND_API_URL}/auth/microsoft?redirect_uri=${VITE_ADMIN_URL} |  |  | navigation |  |  |
| hoppscotch-backend | GET | /v1/auth/logout | @hoppscotch/selfhost-web | packages/hoppscotch-selfhost-web/src/platform/auth/web/index.ts:23 | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.logout | ${VITE_BACKEND_API_URL}/auth/logout |  |  |  |  |  |
| hoppscotch-backend | GET | /v1/auth/logout | @hoppscotch/selfhost-web | packages/hoppscotch-selfhost-web/src/platform/auth/desktop/index.ts:70 | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.logout | ${VITE_BACKEND_API_URL}/auth/logout |  |  |  |  |  |
| hoppscotch-backend | GET | /v1/auth/logout | hoppscotch-sh-admin | packages/hoppscotch-sh-admin/src/helpers/backend/rest/authQuery.ts:39 | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.logout | /auth/logout |  |  |  |  |  |
| hoppscotch-backend | GET | /v1/auth/verify/admin | hoppscotch-sh-admin | packages/hoppscotch-sh-admin/src/helpers/backend/rest/authQuery.ts:18 | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.verifyAdmin | /auth/verify/admin |  |  |  |  |  |
| hoppscotch-backend | GET | /v1/auth/desktop | @hoppscotch/selfhost-web | packages/hoppscotch-selfhost-web/src/pages/device-login.vue:130 | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.desktopAuthCallback | ${VITE_BACKEND_API_URL}/auth/desktop?redirect_uri=... |  |  |  |  |  |
| hoppscotch-backend | GET | /v1/auth/verify-token | @hoppscotch/selfhost-web | packages/hoppscotch-selfhost-web/src/platform/auth/web/index.ts:385 | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.verifyToken | ${VITE_BACKEND_API_URL}/auth/verify-token |  |  |  |  |  |
| hoppscotch-backend | GET | /v1/auth/verify-token | @hoppscotch/selfhost-web | packages/hoppscotch-selfhost-web/src/platform/auth/desktop/index.ts:605 | packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.verifyToken | ${VITE_BACKEND_API_URL}/auth/verify-token |  |  |  |  |  |
| hoppscotch-backend | POST | /v1/access-tokens/create | @hoppscotch/common | packages/hoppscotch-common/src/components/accessTokens/index.vue:127 | packages/hoppscotch-backend/src/access-token/access-token.controller.ts::AccessTokenController.createPAT | ${VITE_BACKEND_API_URL}/access-tokens/create |  |  |  | packages/hoppscotch-common/src/components/accessTokens/index.vue:69 |  |
| hoppscotch-backend | DELETE | /v1/access-tokens/revoke | @hoppscotch/common | packages/hoppscotch-common/src/components/accessTokens/index.vue:161 | packages/hoppscotch-backend/src/access-token/access-token.controller.ts::AccessTokenController.deletePAT | ${VITE_BACKEND_API_URL}/access-tokens/revoke |  |  |  | packages/hoppscotch-common/src/components/accessTokens/index.vue:69 |  |
| hoppscotch-backend | GET | /v1/access-tokens/list | @hoppscotch/common | packages/hoppscotch-common/src/components/accessTokens/index.vue:87 | packages/hoppscotch-backend/src/access-token/access-token.controller.ts::AccessTokenController.listAllUserPAT | ${VITE_BACKEND_API_URL}/access-tokens/list |  |  |  | packages/hoppscotch-common/src/components/accessTokens/index.vue:69 |  |
| hoppscotch-backend | GET | /v1/access-tokens/collection/:id | @hoppscotch/cli | packages/hoppscotch-cli/src/utils/getters.ts:203 | packages/hoppscotch-backend/src/access-token/access-token.controller.ts::AccessTokenController.fetchCollection | ${server}/v1/access-tokens/collection/${pathOrId} |  |  |  | packages/hoppscotch-cli/src/utils/getters.ts:201 |  |
| hoppscotch-backend | GET | /v1/access-tokens/environment/:id | @hoppscotch/cli | packages/hoppscotch-cli/src/utils/getters.ts:203 | packages/hoppscotch-backend/src/access-token/access-token.controller.ts::AccessTokenController.fetchEnvironment | ${server}/v1/access-tokens/environment/${pathOrId} |  |  |  | packages/hoppscotch-cli/src/utils/getters.ts:201 |  |
| hoppscotch-backend | GET | /v1/site/setup | hoppscotch-sh-admin | packages/hoppscotch-sh-admin/src/helpers/backend/rest/authQuery.ts:32 | packages/hoppscotch-backend/src/infra-config/infra-config.controller.ts::SiteController.fetchSetupInfo | /site/setup |  |  |  |  |  |
| hoppscotch-backend | PUT | /v1/site/setup | hoppscotch-sh-admin | packages/hoppscotch-sh-admin/src/helpers/backend/rest/authQuery.ts:33 | packages/hoppscotch-backend/src/infra-config/infra-config.controller.ts::SiteController.setSetupAsComplete | /site/setup |  |  |  |  |  |
| hoppscotch-backend | GET | /v1/onboarding/status | hoppscotch-sh-admin | packages/hoppscotch-sh-admin/src/helpers/backend/rest/authQuery.ts:36 | packages/hoppscotch-backend/src/infra-config/onboarding.controller.ts::OnboardingController.getOnboardingStatus | /onboarding/status |  |  |  |  |  |
| hoppscotch-backend | POST | /v1/onboarding/config | hoppscotch-sh-admin | packages/hoppscotch-sh-admin/src/helpers/backend/rest/authQuery.ts:35 | packages/hoppscotch-backend/src/infra-config/onboarding.controller.ts::OnboardingController.updateOnboardingConfig | /onboarding/config |  |  |  |  |  |
| hoppscotch-backend | GET | /v1/onboarding/config | hoppscotch-sh-admin | packages/hoppscotch-sh-admin/src/helpers/backend/rest/authQuery.ts:38 | packages/hoppscotch-backend/src/infra-config/onboarding.controller.ts::OnboardingController.getOnboardingConfig | /onboarding/config?token=... |  |  |  |  |  |
| hoppscotch-backend | GET | /v1/team-collection/search/:teamID | @hoppscotch/common | packages/hoppscotch-common/src/helpers/teams/TeamsSearch.service.ts:250 | packages/hoppscotch-backend/src/team-collection/team-collection.controller.ts::TeamCollectionController.searchByTitle | ${VITE_BACKEND_API_URL}/team-collection/search/${teamID} |  |  |  |  |  |
| hoppscotch-backend | GET | /v1/published-docs/:slug | @hoppscotch/common | packages/hoppscotch-common/src/helpers/backend/queries/PublishedDocs.ts:303 | packages/hoppscotch-backend/src/published-docs/published-docs.controller.ts::PublishedDocsController.getPublishedDocsBySlugLatest | ${VITE_BACKEND_API_URL}/published-docs/${slug} |  |  |  | packages/hoppscotch-common/src/helpers/backend/queries/PublishedDocs.ts:302 |  |
| hoppscotch-backend | GET | /v1/published-docs/:slug/:version | @hoppscotch/common | packages/hoppscotch-common/src/helpers/backend/queries/PublishedDocs.ts:303 | packages/hoppscotch-backend/src/published-docs/published-docs.controller.ts::PublishedDocsController.getPublishedDocsBySlug | ${VITE_BACKEND_API_URL}/published-docs/${slug}/${version} |  |  |  | packages/hoppscotch-common/src/helpers/backend/queries/PublishedDocs.ts:301 |  |
| hoppscotch-backend | ALL | /mock/*path | hoppscotch-app | aio-multiport-setup.Caddyfile:24 | packages/hoppscotch-backend/src/mock-server/mock-server.controller.ts::MockServerController.handleMockRequest | rewrite * /mock{uri}, then reverse_proxy localhost:8080 | the proxy rewrites the requests of a mock subdomain; who sends them is outside the system |  |  |  |  |
| hoppscotch-agent | GET | /handshake | @hoppscotch/common | packages/hoppscotch-common/src/platform/std/kernel-interceptors/agent/store.ts:201 | packages/hoppscotch-agent/src-tauri/src/controller.rs::handshake | http://localhost:9119/handshake |  |  |  |  | packages/hoppscotch-agent/src-tauri |
| hoppscotch-agent | POST | /receive-registration | @hoppscotch/common | packages/hoppscotch-common/src/platform/std/kernel-interceptors/agent/store.ts:219 | packages/hoppscotch-agent/src-tauri/src/controller.rs::receive_registration | http://localhost:9119/receive-registration |  |  |  |  | packages/hoppscotch-agent/src-tauri |
| hoppscotch-agent | POST | /verify-registration | @hoppscotch/common | packages/hoppscotch-common/src/platform/std/kernel-interceptors/agent/store.ts:236 | packages/hoppscotch-agent/src-tauri/src/controller.rs::verify_registration | http://localhost:9119/verify-registration |  |  |  |  | packages/hoppscotch-agent/src-tauri |
| hoppscotch-agent | GET | /registration | @hoppscotch/common | packages/hoppscotch-common/src/platform/std/kernel-interceptors/agent/store.ts:265 | packages/hoppscotch-agent/src-tauri/src/controller.rs::registration | http://localhost:9119/registration |  |  |  |  | packages/hoppscotch-agent/src-tauri |
| hoppscotch-agent | POST | /execute | @hoppscotch/common | packages/hoppscotch-common/src/platform/std/kernel-interceptors/agent/index.ts:171 | packages/hoppscotch-agent/src-tauri/src/controller.rs::execute | http://localhost:9119/execute |  |  |  |  | packages/hoppscotch-agent/src-tauri |
| hoppscotch-agent | POST | /cancel/:req_id | @hoppscotch/common | packages/hoppscotch-common/src/platform/std/kernel-interceptors/agent/store.ts:347 | packages/hoppscotch-agent/src-tauri/src/controller.rs::cancel | http://localhost:9119/cancel/${reqId} |  |  |  |  | packages/hoppscotch-agent/src-tauri |
| hoppscotch-desktop | GET | /device-token | @hoppscotch/selfhost-web | packages/hoppscotch-selfhost-web/src/pages/device-login.vue:145 | packages/hoppscotch-desktop/src-tauri/src/server.rs::device_token | ${redirect_uri}?access_token=...&refresh_token=... |  |  |  | packages/hoppscotch-selfhost-web/src/components/Login.vue:77 | packages/hoppscotch-desktop/src-tauri |
| hoppscotch-desktop | INVOKE | check_for_updates |  | packages/hoppscotch-desktop/src/services/updater.client.ts:35, packages/hoppscotch-common/src/composables/update-check.ts:311 | packages/hoppscotch-desktop/src-tauri/src/updater.rs::check_for_updates |  |  |  |  |  | packages/hoppscotch-desktop/src-tauri |
| hoppscotch-desktop | INVOKE | download_and_install_update |  | packages/hoppscotch-desktop/src/services/updater.client.ts:39, packages/hoppscotch-common/src/composables/update-check.ts:323 | packages/hoppscotch-desktop/src-tauri/src/updater.rs::download_and_install_update |  |  |  |  |  | packages/hoppscotch-desktop/src-tauri |
| hoppscotch-desktop | INVOKE | restart_application |  | packages/hoppscotch-desktop/src/services/updater.client.ts:43, packages/hoppscotch-common/src/composables/update-check.ts:335 | packages/hoppscotch-desktop/src-tauri/src/updater.rs::restart_application |  |  |  |  |  | packages/hoppscotch-desktop/src-tauri |
| hoppscotch-desktop | INVOKE | cancel_update |  | packages/hoppscotch-desktop/src/services/updater.client.ts:47, packages/hoppscotch-common/src/composables/update-check.ts:347 | packages/hoppscotch-desktop/src-tauri/src/updater.rs::cancel_update |  |  |  |  |  | packages/hoppscotch-desktop/src-tauri |
| hoppscotch-desktop | INVOKE | get_download_progress |  | packages/hoppscotch-desktop/src/services/updater.client.ts:51 | packages/hoppscotch-desktop/src-tauri/src/updater.rs::get_download_progress |  |  |  |  |  | packages/hoppscotch-desktop/src-tauri |
| hoppscotch-desktop | INVOKE | is_portable_mode |  | packages/hoppscotch-desktop/src/router.ts:12, packages/hoppscotch-desktop/src/services/updater.client.ts:55 | packages/hoppscotch-desktop/src-tauri/src/updater.rs::is_portable_mode |  |  |  |  |  | packages/hoppscotch-desktop/src-tauri |
| hoppscotch-desktop | INVOKE | set_desktop_config |  | packages/hoppscotch-desktop/src/services/persistence.service.ts:305, packages/hoppscotch-desktop/src/services/persistence.service.ts:312, packages/hoppscotch-common/src/composables/desktop-settings.ts:134 | packages/hoppscotch-desktop/src-tauri/src/config.rs::set_desktop_config |  |  |  |  |  | packages/hoppscotch-desktop/src-tauri |
| hoppscotch-desktop | INVOKE | check_and_backup_on_version_change |  | packages/hoppscotch-desktop/src/composables/useAppInitialization.ts:470 | packages/hoppscotch-desktop/src-tauri/src/backup.rs::check_and_backup_on_version_change |  |  |  |  |  | packages/hoppscotch-desktop/src-tauri |
| hoppscotch-desktop | INVOKE | append_log |  | packages/hoppscotch-desktop/src/composables/useAppInitialization.ts:21, packages/hoppscotch-kernel/src/log/impl/desktop/v/1.ts:106 | packages/hoppscotch-desktop/src-tauri/src/logger.rs::append_log |  |  |  |  |  | packages/hoppscotch-desktop/src-tauri |
| hoppscotch-desktop | INVOKE | get_config_dir |  | packages/hoppscotch-desktop/src/kernel/store.ts:15, packages/hoppscotch-common/src/kernel/store.ts:78, packages/hoppscotch-selfhost-web/src/kernel/store.ts:45 | packages/hoppscotch-desktop/src-tauri/src/path.rs::get_config_dir |  |  |  |  |  | packages/hoppscotch-desktop/src-tauri |
| hoppscotch-desktop | INVOKE | get_backup_dir |  | packages/hoppscotch-desktop/src/kernel/store.ts:19, packages/hoppscotch-common/src/kernel/store.ts:84, packages/hoppscotch-selfhost-web/src/kernel/store.ts:51 | packages/hoppscotch-desktop/src-tauri/src/path.rs::get_backup_dir |  |  |  |  |  | packages/hoppscotch-desktop/src-tauri |
| hoppscotch-desktop | INVOKE | get_latest_dir |  | packages/hoppscotch-desktop/src/kernel/store.ts:23, packages/hoppscotch-desktop/src/views/PortableHome.vue:245, packages/hoppscotch-common/src/kernel/store.ts:90, packages/hoppscotch-selfhost-web/src/kernel/store.ts:57 | packages/hoppscotch-desktop/src-tauri/src/path.rs::get_latest_dir |  |  |  |  |  | packages/hoppscotch-desktop/src-tauri |
| hoppscotch-desktop | INVOKE | get_store_dir |  | packages/hoppscotch-desktop/src/kernel/store.ts:27, packages/hoppscotch-common/src/kernel/store.ts:96, packages/hoppscotch-selfhost-web/src/kernel/store.ts:63 | packages/hoppscotch-desktop/src-tauri/src/path.rs::get_store_dir |  |  |  |  |  | packages/hoppscotch-desktop/src-tauri |
| hoppscotch-desktop | INVOKE | get_instance_dir |  | packages/hoppscotch-desktop/src/kernel/store.ts:31, packages/hoppscotch-common/src/kernel/store.ts:103, packages/hoppscotch-selfhost-web/src/kernel/store.ts:70 | packages/hoppscotch-desktop/src-tauri/src/path.rs::get_instance_dir |  |  |  |  |  | packages/hoppscotch-desktop/src-tauri |
| hoppscotch-desktop | INVOKE | get_logs_dir |  | packages/hoppscotch-common/src/kernel/store.ts:109 | packages/hoppscotch-desktop/src-tauri/src/path.rs::get_logs_dir |  |  |  |  |  | packages/hoppscotch-desktop/src-tauri |
| hoppscotch-desktop | INVOKE | quit_app |  | packages/hoppscotch-common/src/helpers/actions.ts:400 | packages/hoppscotch-desktop/src-tauri/src/lib.rs::quit_app |  |  |  |  |  | packages/hoppscotch-desktop/src-tauri |
| hoppscotch-desktop | INVOKE | hopp_auth_port |  | packages/hoppscotch-selfhost-web/src/components/Login.vue:75 | packages/hoppscotch-desktop/src-tauri/src/lib.rs::hopp_auth_port |  |  |  |  |  | packages/hoppscotch-desktop/src-tauri |
| hoppscotch-agent | INVOKE | get_otp |  | packages/hoppscotch-agent/src/App.vue:130, packages/hoppscotch-agent/src/pages/otp.vue:73 | packages/hoppscotch-agent/src-tauri/src/command.rs::get_otp |  |  |  |  |  | packages/hoppscotch-agent/src-tauri |
| hoppscotch-agent | INVOKE | list_registrations |  | packages/hoppscotch-agent/src/App.vue:136, packages/hoppscotch-agent/src/pages/registrations.vue:52 | packages/hoppscotch-agent/src-tauri/src/command.rs::list_registrations |  |  |  |  |  | packages/hoppscotch-agent/src-tauri |
| hoppscotch-backend | MUTATION | inviteNewUser |  | packages/hoppscotch-sh-admin/src/helpers/backend/gql/mutations/InviteNewUser.graphql | packages/hoppscotch-backend/src/admin/admin.resolver.ts::AdminResolver.inviteNewUser |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | revokeUserInvitationsByAdmin |  | packages/hoppscotch-sh-admin/src/helpers/backend/gql/mutations/RevokeUserInvitationsByAdmin.graphql | packages/hoppscotch-backend/src/admin/admin.resolver.ts::AdminResolver.revokeUserInvitationsByAdmin |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | removeUsersByAdmin |  | packages/hoppscotch-sh-admin/src/helpers/backend/gql/mutations/RemoveUsersByAdmin.graphql | packages/hoppscotch-backend/src/admin/admin.resolver.ts::AdminResolver.removeUsersByAdmin |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | makeUsersAdmin |  | packages/hoppscotch-sh-admin/src/helpers/backend/gql/mutations/MakeUsersAdmin.graphql | packages/hoppscotch-backend/src/admin/admin.resolver.ts::AdminResolver.makeUsersAdmin |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | updateUserDisplayNameByAdmin |  | packages/hoppscotch-sh-admin/src/helpers/backend/gql/mutations/UpdateUserDisplayNameByAdmin.graphql | packages/hoppscotch-backend/src/admin/admin.resolver.ts::AdminResolver.updateUserDisplayNameByAdmin |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | demoteUsersByAdmin |  | packages/hoppscotch-sh-admin/src/helpers/backend/gql/mutations/DemoteUsersByAdmin.graphql | packages/hoppscotch-backend/src/admin/admin.resolver.ts::AdminResolver.demoteUsersByAdmin |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | createTeamByAdmin |  | packages/hoppscotch-sh-admin/src/helpers/backend/gql/mutations/CreateTeam.graphql | packages/hoppscotch-backend/src/admin/admin.resolver.ts::AdminResolver.createTeamByAdmin |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | changeUserRoleInTeamByAdmin |  | packages/hoppscotch-sh-admin/src/helpers/backend/gql/mutations/ChangeUserRoleInTeamByAdmin.graphql | packages/hoppscotch-backend/src/admin/admin.resolver.ts::AdminResolver.changeUserRoleInTeamByAdmin |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | removeUserFromTeamByAdmin |  | packages/hoppscotch-sh-admin/src/helpers/backend/gql/mutations/RemoveUserFromTeamByAdmin.graphql | packages/hoppscotch-backend/src/admin/admin.resolver.ts::AdminResolver.removeUserFromTeamByAdmin |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | addUserToTeamByAdmin |  | packages/hoppscotch-sh-admin/src/helpers/backend/gql/mutations/AddUserToTeamByAdmin.graphql | packages/hoppscotch-backend/src/admin/admin.resolver.ts::AdminResolver.addUserToTeamByAdmin |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | renameTeamByAdmin |  | packages/hoppscotch-sh-admin/src/helpers/backend/gql/mutations/RenameTeam.graphql | packages/hoppscotch-backend/src/admin/admin.resolver.ts::AdminResolver.renameTeamByAdmin |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | deleteTeamByAdmin |  | packages/hoppscotch-sh-admin/src/helpers/backend/gql/mutations/RemoveTeam.graphql | packages/hoppscotch-backend/src/admin/admin.resolver.ts::AdminResolver.deleteTeamByAdmin |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | revokeTeamInviteByAdmin |  | packages/hoppscotch-sh-admin/src/helpers/backend/gql/mutations/RevokeTeamInvitation.graphql | packages/hoppscotch-backend/src/admin/admin.resolver.ts::AdminResolver.revokeTeamInviteByAdmin |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | revokeShortcodeByAdmin |  | packages/hoppscotch-sh-admin/src/helpers/backend/gql/mutations/RevokeShortcodeByAdmin.graphql | packages/hoppscotch-backend/src/admin/admin.resolver.ts::AdminResolver.revokeShortcodeByAdmin |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | revokeAllUserHistoryByAdmin |  | packages/hoppscotch-sh-admin/src/helpers/backend/gql/mutations/RevokeAllUserHistoryByAdmin.graphql | packages/hoppscotch-backend/src/admin/admin.resolver.ts::AdminResolver.revokeAllUserHistoryByAdmin |  |  |  |  |  |  |
| hoppscotch-backend | QUERY | infra |  | packages/hoppscotch-sh-admin/src/helpers/backend/gql/queries/InvitedUsers.graphql, packages/hoppscotch-sh-admin/src/helpers/backend/gql/queries/Metrics.graphql, packages/hoppscotch-sh-admin/src/helpers/backend/gql/queries/SharedRequests.graphql, packages/hoppscotch-sh-admin/src/helpers/backend/gql/queries/TeamInfo.graphql, packages/hoppscotch-sh-admin/src/helpers/backend/gql/queries/TeamListV2.graphql, packages/hoppscotch-sh-admin/src/helpers/backend/gql/queries/UserInfo.graphql, packages/hoppscotch-sh-admin/src/helpers/backend/gql/queries/UsersList.graphql, packages/hoppscotch-sh-admin/src/helpers/backend/gql/queries/UsersListV2.graphql | packages/hoppscotch-backend/src/admin/infra.resolver.ts::InfraResolver.infra |  | each document selects other fields of Infra, resolved by the @ResolveField methods of InfraResolver |  |  |  |  |
| hoppscotch-backend | QUERY | infraConfigs |  | packages/hoppscotch-sh-admin/src/helpers/backend/gql/queries/InfraConfigs.graphql | packages/hoppscotch-backend/src/admin/infra.resolver.ts::InfraResolver.infraConfigs |  |  |  |  |  |  |
| hoppscotch-backend | QUERY | allowedAuthProviders |  | packages/hoppscotch-sh-admin/src/helpers/backend/gql/queries/AllowedAuthProviders.graphql | packages/hoppscotch-backend/src/admin/infra.resolver.ts::InfraResolver.allowedAuthProviders |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | updateInfraConfigs |  | packages/hoppscotch-sh-admin/src/helpers/backend/gql/mutations/UpdateInfraConfigs.graphql | packages/hoppscotch-backend/src/admin/infra.resolver.ts::InfraResolver.updateInfraConfigs |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | toggleAnalyticsCollection |  | packages/hoppscotch-sh-admin/src/helpers/backend/gql/mutations/ToggleAnalyticsCollection.graphql | packages/hoppscotch-backend/src/admin/infra.resolver.ts::InfraResolver.toggleAnalyticsCollection |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | resetInfraConfigs |  | packages/hoppscotch-sh-admin/src/helpers/backend/gql/mutations/ResetInfraConfigs.graphql | packages/hoppscotch-backend/src/admin/infra.resolver.ts::InfraResolver.resetInfraConfigs |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | enableAndDisableSSO |  | packages/hoppscotch-sh-admin/src/helpers/backend/gql/mutations/EnableAndDisableSso.graphql | packages/hoppscotch-backend/src/admin/infra.resolver.ts::InfraResolver.enableAndDisableSSO |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | toggleSMTP |  | packages/hoppscotch-sh-admin/src/helpers/backend/gql/mutations/ToggleSMTP.graphql | packages/hoppscotch-backend/src/admin/infra.resolver.ts::InfraResolver.toggleSMTP |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | toggleUserHistoryStore |  | packages/hoppscotch-sh-admin/src/helpers/backend/gql/mutations/ToggleUserHistoryStore.graphql | packages/hoppscotch-backend/src/admin/infra.resolver.ts::InfraResolver.toggleUserHistoryStore |  |  |  |  |  |  |
| hoppscotch-backend | QUERY | isSMTPEnabled |  | packages/hoppscotch-common/src/helpers/backend/gql/queries/GetSMTPStatus.graphql, packages/hoppscotch-selfhost-web/src/api/queries/GetSMTPStatus.graphql, packages/hoppscotch-sh-admin/src/helpers/backend/gql/queries/IsSMTPEnabled.graphql | packages/hoppscotch-backend/src/infra-config/infra-config.resolver.ts::InfraConfigResolver.isSMTPEnabled |  |  |  |  |  |  |
| hoppscotch-backend | QUERY | isUserHistoryEnabled |  | packages/hoppscotch-selfhost-web/src/api/queries/IsUserHistoryEnabled.graphql | packages/hoppscotch-backend/src/infra-config/infra-config.resolver.ts::InfraConfigResolver.isUserHistoryEnabled |  |  |  |  |  |  |
| hoppscotch-backend | QUERY | proxyAppUrl |  | packages/hoppscotch-selfhost-web/src/api/queries/GetProxyAppUrl.graphql | packages/hoppscotch-backend/src/infra-config/infra-config.resolver.ts::InfraConfigResolver.proxyAppUrl |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | infraConfigUpdate |  | packages/hoppscotch-selfhost-web/src/api/subscriptions/UserHistoryStoreStatusChanged.graphql | packages/hoppscotch-backend/src/infra-config/infra-config.resolver.ts::InfraConfigResolver.infraConfigUpdate |  |  |  |  |  |  |
| hoppscotch-backend | QUERY | infraTokens |  | packages/hoppscotch-sh-admin/src/helpers/backend/gql/queries/InfraTokens.graphql | packages/hoppscotch-backend/src/infra-token/infra-token.resolver.ts::InfraTokenResolver.infraTokens |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | createInfraToken |  | packages/hoppscotch-sh-admin/src/helpers/backend/gql/mutations/CreateInfraToken.graphql | packages/hoppscotch-backend/src/infra-token/infra-token.resolver.ts::InfraTokenResolver.createInfraToken |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | revokeInfraToken |  | packages/hoppscotch-sh-admin/src/helpers/backend/gql/mutations/RevokeInfraToken.graphql | packages/hoppscotch-backend/src/infra-token/infra-token.resolver.ts::InfraTokenResolver.revokeInfraToken |  |  |  |  |  |  |
| hoppscotch-backend | QUERY | myMockServers |  | packages/hoppscotch-common/src/helpers/backend/gql/queries/GetMyMockServers.graphql | packages/hoppscotch-backend/src/mock-server/mock-server.resolver.ts::MockServerResolver.myMockServers |  |  |  |  |  |  |
| hoppscotch-backend | QUERY | teamMockServers |  | packages/hoppscotch-common/src/helpers/backend/gql/queries/GetTeamMockServers.graphql | packages/hoppscotch-backend/src/mock-server/mock-server.resolver.ts::MockServerResolver.teamMockServers |  |  |  |  |  |  |
| hoppscotch-backend | QUERY | mockServer |  | packages/hoppscotch-common/src/helpers/backend/gql/queries/GetMockServer.graphql | packages/hoppscotch-backend/src/mock-server/mock-server.resolver.ts::MockServerResolver.mockServer |  |  |  |  |  |  |
| hoppscotch-backend | QUERY | mockServerLogs |  | packages/hoppscotch-common/src/helpers/backend/gql/queries/GetMockServerLogs.graphql | packages/hoppscotch-backend/src/mock-server/mock-server.resolver.ts::MockServerResolver.mockServerLogs |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | createMockServer |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/CreateMockServer.graphql | packages/hoppscotch-backend/src/mock-server/mock-server.resolver.ts::MockServerResolver.createMockServer |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | updateMockServer |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/UpdateMockServer.graphql | packages/hoppscotch-backend/src/mock-server/mock-server.resolver.ts::MockServerResolver.updateMockServer |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | deleteMockServer |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/DeleteMockServer.graphql | packages/hoppscotch-backend/src/mock-server/mock-server.resolver.ts::MockServerResolver.deleteMockServer |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | deleteMockServerLog |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/DeleteMockServerLog.graphql | packages/hoppscotch-backend/src/mock-server/mock-server.resolver.ts::MockServerResolver.deleteMockServerLog |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | sortTeamCollections |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/SortTeamCollections.graphql | packages/hoppscotch-backend/src/orchestration/sort/sort-team-collection.resolver.ts::SortTeamCollectionResolver.sortTeamCollections |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | teamRootCollectionsSorted |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/TeamRootCollectionsSorted.graphql | packages/hoppscotch-backend/src/orchestration/sort/sort-team-collection.resolver.ts::SortTeamCollectionResolver.teamRootCollectionsSorted |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | teamChildCollectionsSorted |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/TeamChildCollectionSorted.graphql | packages/hoppscotch-backend/src/orchestration/sort/sort-team-collection.resolver.ts::SortTeamCollectionResolver.teamChildCollectionsSorted |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | sortUserCollections |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/SortUserCollections.graphql, packages/hoppscotch-selfhost-web/src/api/mutations/SortUserCollections.graphql | packages/hoppscotch-backend/src/orchestration/sort/sort-user-collection.resolver.ts::SortUserCollectionResolver.sortUserCollections |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | userRootCollectionsSorted |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/UserRootCollectionsSorted.graphql | packages/hoppscotch-backend/src/orchestration/sort/sort-user-collection.resolver.ts::SortUserCollectionResolver.userRootCollectionsSorted |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | userChildCollectionsSorted |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/UserChildCollectionSorted.graphql | packages/hoppscotch-backend/src/orchestration/sort/sort-user-collection.resolver.ts::SortUserCollectionResolver.userChildCollectionsSorted |  |  |  |  |  |  |
| hoppscotch-backend | QUERY | publishedDoc |  | packages/hoppscotch-common/src/helpers/backend/gql/queries/PublishedDoc.graphql | packages/hoppscotch-backend/src/published-docs/published-docs.resolver.ts::PublishedDocsResolver.publishedDoc |  |  |  |  |  |  |
| hoppscotch-backend | QUERY | userPublishedDocsList |  | packages/hoppscotch-common/src/helpers/backend/gql/queries/UserPublishedDocsList.graphql | packages/hoppscotch-backend/src/published-docs/published-docs.resolver.ts::PublishedDocsResolver.userPublishedDocsList |  |  |  |  |  |  |
| hoppscotch-backend | QUERY | teamPublishedDocsList |  | packages/hoppscotch-common/src/helpers/backend/gql/queries/TeamPublishedDocsList.graphql | packages/hoppscotch-backend/src/published-docs/published-docs.resolver.ts::PublishedDocsResolver.teamPublishedDocsList |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | createPublishedDoc |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/CreatePublishedDoc.graphql | packages/hoppscotch-backend/src/published-docs/published-docs.resolver.ts::PublishedDocsResolver.createPublishedDoc |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | updatePublishedDoc |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/UpdatePublishedDoc.graphql | packages/hoppscotch-backend/src/published-docs/published-docs.resolver.ts::PublishedDocsResolver.updatePublishedDoc |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | deletePublishedDoc |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/DeletePublishedDoc.graphql | packages/hoppscotch-backend/src/published-docs/published-docs.resolver.ts::PublishedDocsResolver.deletePublishedDoc |  |  |  |  |  |  |
| hoppscotch-backend | QUERY | shortcode |  | packages/hoppscotch-common/src/helpers/backend/gql/queries/ResolveShortcode.graphql | packages/hoppscotch-backend/src/shortcode/shortcode.resolver.ts::ShortcodeResolver.shortcode |  |  |  |  |  |  |
| hoppscotch-backend | QUERY | myShortcodes |  | packages/hoppscotch-common/src/helpers/backend/gql/queries/GetMyShortcodes.graphql | packages/hoppscotch-backend/src/shortcode/shortcode.resolver.ts::ShortcodeResolver.myShortcodes |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | createShortcode |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/CreateShortcode.graphql | packages/hoppscotch-backend/src/shortcode/shortcode.resolver.ts::ShortcodeResolver.createShortcode |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | updateEmbedProperties |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/UpdateEmbedProperties.graphql | packages/hoppscotch-backend/src/shortcode/shortcode.resolver.ts::ShortcodeResolver.updateEmbedProperties |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | revokeShortcode |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/DeleteShortcode.graphql | packages/hoppscotch-backend/src/shortcode/shortcode.resolver.ts::ShortcodeResolver.revokeShortcode |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | myShortcodesCreated |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/ShortcodeCreated.graphql | packages/hoppscotch-backend/src/shortcode/shortcode.resolver.ts::ShortcodeResolver.myShortcodesCreated |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | myShortcodesUpdated |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/ShortcodeUpdated.graphql | packages/hoppscotch-backend/src/shortcode/shortcode.resolver.ts::ShortcodeResolver.myShortcodesUpdated |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | myShortcodesRevoked |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/ShortcodeDeleted.graphql | packages/hoppscotch-backend/src/shortcode/shortcode.resolver.ts::ShortcodeResolver.myShortcodesRevoked |  |  |  |  |  |  |
| hoppscotch-backend | QUERY | exportCollectionsToJSON |  | packages/hoppscotch-common/src/helpers/backend/gql/queries/ExportAsJSON.graphql | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts::TeamCollectionResolver.exportCollectionsToJSON |  |  |  |  |  |  |
| hoppscotch-backend | QUERY | exportCollectionToJSON |  | packages/hoppscotch-common/src/helpers/backend/gql/queries/ExportCollectionToJSON.graphql | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts::TeamCollectionResolver.exportCollectionToJSON |  |  |  |  |  |  |
| hoppscotch-backend | QUERY | rootCollectionsOfTeam |  | packages/hoppscotch-common/src/helpers/backend/gql/queries/RootCollectionsOfTeam.graphql | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts::TeamCollectionResolver.rootCollectionsOfTeam |  |  |  |  |  |  |
| hoppscotch-backend | QUERY | collection |  | packages/hoppscotch-common/src/helpers/backend/gql/queries/GetCollectionChildren.graphql, packages/hoppscotch-common/src/helpers/backend/gql/queries/GetCollectionChildrenIDs.graphql, packages/hoppscotch-common/src/helpers/backend/gql/queries/GetCollectionTitleAndData.graphql, packages/hoppscotch-common/src/helpers/backend/gql/queries/GetSingleCollection.graphql | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts::TeamCollectionResolver.collection |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | createRootCollection |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/CreateNewRootCollection.graphql | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts::TeamCollectionResolver.createRootCollection |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | importCollectionsFromJSON |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/ImportFromJSON.graphql | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts::TeamCollectionResolver.importCollectionsFromJSON |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | createChildCollection |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/CreateChildCollection.graphql | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts::TeamCollectionResolver.createChildCollection |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | renameCollection |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/RenameCollection.graphql | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts::TeamCollectionResolver.renameCollection |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | deleteCollection |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/DeleteCollection.graphql | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts::TeamCollectionResolver.deleteCollection |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | moveCollection |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/MoveRESTTeamCollection.graphql | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts::TeamCollectionResolver.moveCollection |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | updateCollectionOrder |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/UpdateCollectionOrder.graphql | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts::TeamCollectionResolver.updateCollectionOrder |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | updateTeamCollection |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/UpdateTeamCollection.graphql | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts::TeamCollectionResolver.updateTeamCollection |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | duplicateTeamCollection |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/DuplicateTeamCollection.graphql | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts::TeamCollectionResolver.duplicateTeamCollection |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | teamCollectionAdded |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/TeamCollectionAdded.graphql | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts::TeamCollectionResolver.teamCollectionAdded |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | teamCollectionUpdated |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/TeamCollectionUpdated.graphql | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts::TeamCollectionResolver.teamCollectionUpdated |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | teamCollectionRemoved |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/TeamCollectionRemoved.graphql | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts::TeamCollectionResolver.teamCollectionRemoved |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | teamCollectionMoved |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/TeamCollectionMoved.graphql | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts::TeamCollectionResolver.teamCollectionMoved |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | collectionOrderUpdated |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/TeamCollectionOrderUpdated.graphql | packages/hoppscotch-backend/src/team-collection/team-collection.resolver.ts::TeamCollectionResolver.collectionOrderUpdated |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | createTeamEnvironment |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/CreateTeamEnvironment.graphql | packages/hoppscotch-backend/src/team-environments/team-environments.resolver.ts::TeamEnvironmentsResolver.createTeamEnvironment |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | deleteTeamEnvironment |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/DeleteTeamEnvironment.graphql | packages/hoppscotch-backend/src/team-environments/team-environments.resolver.ts::TeamEnvironmentsResolver.deleteTeamEnvironment |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | updateTeamEnvironment |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/UpdateTeamEnvironment.graphql | packages/hoppscotch-backend/src/team-environments/team-environments.resolver.ts::TeamEnvironmentsResolver.updateTeamEnvironment |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | createDuplicateEnvironment |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/CreateDuplicateEnvironment.graphql | packages/hoppscotch-backend/src/team-environments/team-environments.resolver.ts::TeamEnvironmentsResolver.createDuplicateEnvironment |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | teamEnvironmentUpdated |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/TeamEnvironmentUpdated.graphql | packages/hoppscotch-backend/src/team-environments/team-environments.resolver.ts::TeamEnvironmentsResolver.teamEnvironmentUpdated |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | teamEnvironmentCreated |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/TeamEnvironmentCreated.graphql | packages/hoppscotch-backend/src/team-environments/team-environments.resolver.ts::TeamEnvironmentsResolver.teamEnvironmentCreated |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | teamEnvironmentDeleted |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/TeamEnvironmentDeleted.graphql | packages/hoppscotch-backend/src/team-environments/team-environments.resolver.ts::TeamEnvironmentsResolver.teamEnvironmentDeleted |  |  |  |  |  |  |
| hoppscotch-backend | QUERY | teamInvitation |  | packages/hoppscotch-common/src/helpers/backend/gql/queries/GetInviteDetails.graphql | packages/hoppscotch-backend/src/team-invitation/team-invitation.resolver.ts::TeamInvitationResolver.teamInvitation |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | createTeamInvitation |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/CreateTeamInvitation.graphql, packages/hoppscotch-sh-admin/src/helpers/backend/gql/mutations/CreateTeamInvitation.graphql | packages/hoppscotch-backend/src/team-invitation/team-invitation.resolver.ts::TeamInvitationResolver.createTeamInvitation |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | revokeTeamInvitation |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/RevokeTeamInvitation.graphql | packages/hoppscotch-backend/src/team-invitation/team-invitation.resolver.ts::TeamInvitationResolver.revokeTeamInvitation |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | acceptTeamInvitation |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/AcceptTeamInvitation.graphql, packages/hoppscotch-sh-admin/src/helpers/backend/gql/mutations/AcceptTeamInvitation.graphql | packages/hoppscotch-backend/src/team-invitation/team-invitation.resolver.ts::TeamInvitationResolver.acceptTeamInvitation |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | teamInvitationAdded |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/TeamInvitationAdded.graphql, packages/hoppscotch-sh-admin/src/helpers/backend/gql/mutations/TeamInvitationAdded.graphql | packages/hoppscotch-backend/src/team-invitation/team-invitation.resolver.ts::TeamInvitationResolver.teamInvitationAdded |  | the dashboard keeps this subscription document in its mutations folder |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | teamInvitationRemoved |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/TeamInvitationRemoved.graphql, packages/hoppscotch-sh-admin/src/helpers/backend/gql/mutations/TeamInvitationRemoved.graphql | packages/hoppscotch-backend/src/team-invitation/team-invitation.resolver.ts::TeamInvitationResolver.teamInvitationRemoved |  | the dashboard keeps this subscription document in its mutations folder |  |  |  |  |
| hoppscotch-backend | QUERY | request |  | packages/hoppscotch-common/src/helpers/backend/gql/queries/GetSingleRequest.graphql | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts::TeamRequestResolver.request |  |  |  |  |  |  |
| hoppscotch-backend | QUERY | requestsInCollection |  | packages/hoppscotch-common/src/helpers/backend/gql/queries/GetCollectionRequests.graphql | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts::TeamRequestResolver.requestsInCollection |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | createRequestInCollection |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/CreateRequestInCollection.graphql | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts::TeamRequestResolver.createRequestInCollection |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | updateRequest |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/UpdateRequest.graphql | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts::TeamRequestResolver.updateRequest |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | deleteRequest |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/DeleteRequest.graphql | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts::TeamRequestResolver.deleteRequest |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | updateLookUpRequestOrder |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/UpdateLookUpRequestOrder.graphql | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts::TeamRequestResolver.updateLookUpRequestOrder |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | moveRequest |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/MoveRESTTeamRequest.graphql | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts::TeamRequestResolver.moveRequest |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | teamRequestAdded |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/TeamRequestAdded.graphql | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts::TeamRequestResolver.teamRequestAdded |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | teamRequestUpdated |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/TeamRequestUpdated.graphql | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts::TeamRequestResolver.teamRequestUpdated |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | teamRequestDeleted |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/TeamRequestDeleted.graphql | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts::TeamRequestResolver.teamRequestDeleted |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | requestOrderUpdated |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/TeamRequestOrderUpdated.graphql | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts::TeamRequestResolver.requestOrderUpdated |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | requestMoved |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/TeamRequestMoved.graphql | packages/hoppscotch-backend/src/team-request/team-request.resolver.ts::TeamRequestResolver.requestMoved |  |  |  |  |  |  |
| hoppscotch-backend | QUERY | myTeams |  | packages/hoppscotch-common/src/helpers/backend/gql/queries/GetMyTeams.graphql | packages/hoppscotch-backend/src/team/team.resolver.ts::TeamResolver.myTeams |  |  |  |  |  |  |
| hoppscotch-backend | QUERY | team |  | packages/hoppscotch-common/src/helpers/backend/gql/queries/GetTeam.graphql, packages/hoppscotch-common/src/helpers/backend/gql/queries/GetTeamEnvironments.graphql, packages/hoppscotch-common/src/helpers/backend/gql/queries/GetTeamMembers.graphql, packages/hoppscotch-common/src/helpers/backend/gql/queries/pendingInvites.graphql, packages/hoppscotch-sh-admin/src/helpers/backend/gql/queries/pendingInvites.graphql | packages/hoppscotch-backend/src/team/team.resolver.ts::TeamResolver.team |  | the documents select other fields of Team (members, environments, invitations), resolved by @ResolveField methods of other resolvers |  |  |  |  |
| hoppscotch-backend | QUERY | teamsOfUserByAdmin |  | packages/hoppscotch-sh-admin/src/helpers/backend/gql/queries/TeamsOfUserByAdmin.graphql | packages/hoppscotch-backend/src/team/team.resolver.ts::TeamResolver.teamsOfUserByAdmin |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | createTeam |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/CreateTeam.graphql | packages/hoppscotch-backend/src/team/team.resolver.ts::TeamResolver.createTeam |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | leaveTeam |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/LeaveTeam.graphql | packages/hoppscotch-backend/src/team/team.resolver.ts::TeamResolver.leaveTeam |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | removeTeamMember |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/RemoveTeamMember.graphql | packages/hoppscotch-backend/src/team/team.resolver.ts::TeamResolver.removeTeamMember |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | renameTeam |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/RenameTeam.graphql | packages/hoppscotch-backend/src/team/team.resolver.ts::TeamResolver.renameTeam |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | deleteTeam |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/DeleteTeam.graphql | packages/hoppscotch-backend/src/team/team.resolver.ts::TeamResolver.deleteTeam |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | updateTeamAccessRole |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/UpdateTeamMemberRole.graphql | packages/hoppscotch-backend/src/team/team.resolver.ts::TeamResolver.updateTeamAccessRole |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | teamMemberAdded |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/TeamMemberAdded.graphql | packages/hoppscotch-backend/src/team/team.resolver.ts::TeamResolver.teamMemberAdded |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | teamMemberUpdated |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/TeamMemberUpdated.graphql | packages/hoppscotch-backend/src/team/team.resolver.ts::TeamResolver.teamMemberUpdated |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | teamMemberRemoved |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/TeamMemberRemoved.graphql | packages/hoppscotch-backend/src/team/team.resolver.ts::TeamResolver.teamMemberRemoved |  |  |  |  |  |  |
| hoppscotch-backend | QUERY | rootRESTUserCollections |  | packages/hoppscotch-common/src/helpers/backend/gql/queries/GetUserRootCollections.graphql, packages/hoppscotch-selfhost-web/src/api/queries/GetUserRootCollections.graphql | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.rootRESTUserCollections |  |  |  |  |  |  |
| hoppscotch-backend | QUERY | rootGQLUserCollections |  | packages/hoppscotch-common/src/helpers/backend/gql/queries/GetGQLRootUserCollections.graphql, packages/hoppscotch-selfhost-web/src/api/queries/GetRootGQLUserCollections.graphql | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.rootGQLUserCollections |  |  |  |  |  |  |
| hoppscotch-backend | QUERY | exportUserCollectionsToJSON |  | packages/hoppscotch-common/src/helpers/backend/gql/queries/ExportUserCollectionsToJSON.graphql, packages/hoppscotch-selfhost-web/src/api/queries/ExportUserCollectionsToJSON.graphql | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.exportUserCollectionsToJSON |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | createRESTRootUserCollection |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/CreateRESTRootUserCollection.graphql, packages/hoppscotch-selfhost-web/src/api/mutations/CreateRESTRootUserCollection.graphql | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.createRESTRootUserCollection |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | createGQLRootUserCollection |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/CreateGQLRootUserCollection.graphql, packages/hoppscotch-selfhost-web/src/api/mutations/CreateGQLRootUserCollection.graphql | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.createGQLRootUserCollection |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | createGQLChildUserCollection |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/CreateGQLChildUserCollection.graphql, packages/hoppscotch-selfhost-web/src/api/mutations/CreateGQLChildUserCollection.graphql | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.createGQLChildUserCollection |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | createRESTChildUserCollection |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/CreateRESTChildUserCollection.graphql, packages/hoppscotch-selfhost-web/src/api/mutations/CreateRESTChildUserCollection.graphql | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.createRESTChildUserCollection |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | renameUserCollection |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/RenameUserCollection.graphql, packages/hoppscotch-selfhost-web/src/api/mutations/RenameUserCollection.graphql | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.renameUserCollection |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | deleteUserCollection |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/DeleteUserCollection.graphql, packages/hoppscotch-selfhost-web/src/api/mutations/DeleteUserCollection.graphql | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.deleteUserCollection |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | moveUserCollection |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/MoveUserCollection.graphql, packages/hoppscotch-selfhost-web/src/api/mutations/MoveUserCollection.graphql | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.moveUserCollection |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | updateUserCollectionOrder |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/UpdateUserCollectionOrder.graphql, packages/hoppscotch-selfhost-web/src/api/mutations/UpdateUserCollectionOrder.graphql | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.updateUserCollectionOrder |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | importUserCollectionsFromJSON |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/ImportUserCollectionsFromJSON.graphql, packages/hoppscotch-selfhost-web/src/api/mutations/ImportUserCollectionsFromJSON.graphql | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.importUserCollectionsFromJSON |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | updateUserCollection |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/UpdateUserCollection.graphql, packages/hoppscotch-selfhost-web/src/api/mutations/UpdateUserCollection.graphql | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.updateUserCollection |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | duplicateUserCollection |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/DuplicateUserCollection.graphql | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.duplicateUserCollection |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | userCollectionCreated |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/UserCollectionCreated.graphql | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.userCollectionCreated |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | userCollectionUpdated |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/UserCollectionUpdated.graphql | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.userCollectionUpdated |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | userCollectionRemoved |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/UserCollectionRemoved.graphql | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.userCollectionRemoved |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | userCollectionMoved |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/UserCollectionMoved.graphql | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.userCollectionMoved |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | userCollectionOrderUpdated |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/UserCollectionOrderUpdated.graphql | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.userCollectionOrderUpdated |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | userCollectionDuplicated |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/userCollectionDuplicated.graphql | packages/hoppscotch-backend/src/user-collection/user-collection.resolver.ts::UserCollectionResolver.userCollectionDuplicated |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | createUserEnvironment |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/CreateUserEnvironment.graphql, packages/hoppscotch-selfhost-web/src/api/mutations/CreateUserEnvironment.graphql, packages/hoppscotch-selfhost-web/src/api/queries/CreateUserEnvironment.graphql | packages/hoppscotch-backend/src/user-environment/user-environments.resolver.ts::UserEnvironmentsResolver.createUserEnvironment |  | the self-host app has the same mutation document twice, one of them in its queries folder |  |  |  |  |
| hoppscotch-backend | MUTATION | createUserGlobalEnvironment |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/CreateUserGlobalEnvironment.graphql, packages/hoppscotch-selfhost-web/src/api/mutations/CreateUserGlobalEnvironment.graphql | packages/hoppscotch-backend/src/user-environment/user-environments.resolver.ts::UserEnvironmentsResolver.createUserGlobalEnvironment |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | updateUserEnvironment |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/UpdateUserEnvironment.graphql, packages/hoppscotch-selfhost-web/src/api/mutations/UpdateUserEnvironment.graphql | packages/hoppscotch-backend/src/user-environment/user-environments.resolver.ts::UserEnvironmentsResolver.updateUserEnvironment |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | deleteUserEnvironment |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/DeleteUserEnvironments.graphql, packages/hoppscotch-selfhost-web/src/api/mutations/DeleteUserEnvironments.graphql | packages/hoppscotch-backend/src/user-environment/user-environments.resolver.ts::UserEnvironmentsResolver.deleteUserEnvironment |  | the document is named DeleteUserEnvironments but its field is deleteUserEnvironment; the mutation deleteUserEnvironments has no document |  |  |  |  |
| hoppscotch-backend | MUTATION | clearGlobalEnvironments |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/ClearGlobalEnvironments.graphql, packages/hoppscotch-selfhost-web/src/api/mutations/ClearGlobalEnvironments.graphql | packages/hoppscotch-backend/src/user-environment/user-environments.resolver.ts::UserEnvironmentsResolver.clearGlobalEnvironments |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | userEnvironmentCreated |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/UserEnvironmentCreated.graphql | packages/hoppscotch-backend/src/user-environment/user-environments.resolver.ts::UserEnvironmentsResolver.userEnvironmentCreated |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | userEnvironmentUpdated |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/UserEnvironmentUpdated.graphql | packages/hoppscotch-backend/src/user-environment/user-environments.resolver.ts::UserEnvironmentsResolver.userEnvironmentUpdated |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | userEnvironmentDeleted |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/UserEnvironmentDeleted.graphql | packages/hoppscotch-backend/src/user-environment/user-environments.resolver.ts::UserEnvironmentsResolver.userEnvironmentDeleted |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | createUserHistory |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/CreateUserHistory.graphql, packages/hoppscotch-selfhost-web/src/api/mutations/CreateUserHistory.graphql | packages/hoppscotch-backend/src/user-history/user-history.resolver.ts::UserHistoryResolver.createUserHistory |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | toggleHistoryStarStatus |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/ToggleHistoryStarStatus.graphql, packages/hoppscotch-selfhost-web/src/api/mutations/ToggleHistoryStarStatus.graphql | packages/hoppscotch-backend/src/user-history/user-history.resolver.ts::UserHistoryResolver.toggleHistoryStarStatus |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | removeRequestFromHistory |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/RemoveRequestFromHistory.graphql, packages/hoppscotch-selfhost-web/src/api/mutations/RemoveRequestFromHistory.graphql | packages/hoppscotch-backend/src/user-history/user-history.resolver.ts::UserHistoryResolver.removeRequestFromHistory |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | deleteAllUserHistory |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/DeleteAllUserHistory.graphql, packages/hoppscotch-selfhost-web/src/api/mutations/DeleteAllUserHistory.graphql | packages/hoppscotch-backend/src/user-history/user-history.resolver.ts::UserHistoryResolver.deleteAllUserHistory |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | userHistoryCreated |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/UserHistoryCreated.graphql | packages/hoppscotch-backend/src/user-history/user-history.resolver.ts::UserHistoryResolver.userHistoryCreated |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | userHistoryUpdated |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/UserHistoryUpdated.graphql | packages/hoppscotch-backend/src/user-history/user-history.resolver.ts::UserHistoryResolver.userHistoryUpdated |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | userHistoryDeleted |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/UserHistoryDeleted.graphql | packages/hoppscotch-backend/src/user-history/user-history.resolver.ts::UserHistoryResolver.userHistoryDeleted |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | userHistoryDeletedMany |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/UserHistoryDeletedMany.graphql | packages/hoppscotch-backend/src/user-history/user-history.resolver.ts::UserHistoryResolver.userHistoryDeletedMany |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | userHistoryAllDeleted |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/UserHistoryAllDeleted.graphql | packages/hoppscotch-backend/src/user-history/user-history.resolver.ts::UserHistoryResolver.userHistoryAllDeleted |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | createRESTUserRequest |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/CreateRESTUserRequest.graphql, packages/hoppscotch-selfhost-web/src/api/mutations/CreateRESTUserRequest.graphql | packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts::UserRequestResolver.createRESTUserRequest |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | createGQLUserRequest |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/CreateGQLUserRequest.graphql, packages/hoppscotch-selfhost-web/src/api/mutations/CreateGQLUserRequest.graphql | packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts::UserRequestResolver.createGQLUserRequest |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | updateRESTUserRequest |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/UpdateRESTUserRequest.graphql, packages/hoppscotch-selfhost-web/src/api/mutations/UpdateRESTUserRequest.graphql | packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts::UserRequestResolver.updateRESTUserRequest |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | updateGQLUserRequest |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/UpdateGQLUserRequest.graphql, packages/hoppscotch-selfhost-web/src/api/mutations/UpdateGQLUserRequest.graphql | packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts::UserRequestResolver.updateGQLUserRequest |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | deleteUserRequest |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/DeleteUserRequest.graphql, packages/hoppscotch-selfhost-web/src/api/mutations/DeleteUserRequest.graphql | packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts::UserRequestResolver.deleteUserRequest |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | moveUserRequest |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/MoveUserRequest.graphql, packages/hoppscotch-selfhost-web/src/api/mutations/MoveUserRequest.graphql | packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts::UserRequestResolver.moveUserRequest |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | userRequestCreated |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/UserRequestCreated.graphql | packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts::UserRequestResolver.userRequestCreated |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | userRequestUpdated |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/UserRequestUpdated.graphql | packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts::UserRequestResolver.userRequestUpdated |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | userRequestDeleted |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/UserRequestDeleted.graphql | packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts::UserRequestResolver.userRequestDeleted |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | userRequestMoved |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/UserRequestMoved.graphql | packages/hoppscotch-backend/src/user-request/resolvers/user-request.resolver.ts::UserRequestResolver.userRequestMoved |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | createUserSettings |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/CreateUserSettings.graphql, packages/hoppscotch-selfhost-web/src/api/mutations/CreateUserSettings.graphql | packages/hoppscotch-backend/src/user-settings/user-settings.resolver.ts::UserSettingsResolver.createUserSettings |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | updateUserSettings |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/UpdateUserSettings.graphql, packages/hoppscotch-selfhost-web/src/api/mutations/UpdateUserSettings.graphql | packages/hoppscotch-backend/src/user-settings/user-settings.resolver.ts::UserSettingsResolver.updateUserSettings |  |  |  |  |  |  |
| hoppscotch-backend | SUBSCRIPTION | userSettingsUpdated |  | packages/hoppscotch-common/src/helpers/backend/gql/subscriptions/UserSettingsUpdated.graphql | packages/hoppscotch-backend/src/user-settings/user-settings.resolver.ts::UserSettingsResolver.userSettingsUpdated |  |  |  |  |  |  |
| hoppscotch-backend | QUERY | me |  | packages/hoppscotch-common/src/helpers/backend/gql/queries/GetGlobalEnvironments.graphql, packages/hoppscotch-common/src/helpers/backend/gql/queries/GetRestUserHistory.graphql, packages/hoppscotch-common/src/helpers/backend/gql/queries/GetUserEnvironments.graphql, packages/hoppscotch-common/src/helpers/backend/gql/queries/GetUserInfo.graphql, packages/hoppscotch-common/src/helpers/backend/gql/queries/GetUserSettings.graphql, packages/hoppscotch-common/src/helpers/backend/gql/queries/Me.graphql, packages/hoppscotch-selfhost-web/src/api/queries/GetGlobalEnvironments.graphql, packages/hoppscotch-selfhost-web/src/api/queries/GetRestUserHistory.graphql, packages/hoppscotch-selfhost-web/src/api/queries/GetUserEnvironments.graphql, packages/hoppscotch-selfhost-web/src/api/queries/GetUserSettings.graphql | packages/hoppscotch-backend/src/user/user.resolver.ts::UserResolver.me |  | the documents select other fields of User (settings, environments, history), resolved by the @ResolveField methods of the user.resolver.ts files of other folders |  |  |  |  |
| hoppscotch-backend | MUTATION | updateDisplayName |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/UpdateUserDisplayName.graphql, packages/hoppscotch-selfhost-web/src/api/mutations/UpdateUserDisplayName.graphql | packages/hoppscotch-backend/src/user/user.resolver.ts::UserResolver.updateDisplayName |  |  |  |  |  |  |
| hoppscotch-backend | MUTATION | deleteUser |  | packages/hoppscotch-common/src/helpers/backend/gql/mutations/DeleteUser.graphql | packages/hoppscotch-backend/src/user/user.resolver.ts::UserResolver.deleteUser |  |  |  |  |  |  |

## 11. Calls to external services

| method | path | to | what | caller | through |
| --- | --- | --- | --- | --- | --- |
|  |  | postgresql | the Prisma client connects to the database at DATABASE_URL; every service reads and writes through it | packages/hoppscotch-backend/src/prisma/prisma.service.ts:15 |  |
|  |  | SMTP server | an e-mail from a Handlebars template (sign-in link, workspace invitation) | packages/hoppscotch-backend/src/mailer/mailer.service.ts:52 | packages/hoppscotch-backend/src/mailer/mailer.module.ts:38 |
|  |  | SMTP server | the e-mail that invites a user to the instance | packages/hoppscotch-backend/src/mailer/mailer.service.ts:77 |  |
|  |  | google.oauth | OAuth 2 authorisation and profile, through passport-google-oauth20; the client id and secret come from the InfraConfig table | packages/hoppscotch-backend/src/auth/strategies/google.strategy.ts:21 |  |
|  |  | github.oauth | OAuth 2 authorisation and profile, through passport-github2 | packages/hoppscotch-backend/src/auth/strategies/github.strategy.ts:20 |  |
|  |  | microsoft.oauth | OAuth 2 authorisation and profile, through passport-microsoft | packages/hoppscotch-backend/src/auth/strategies/microsoft.strategy.ts:20 |  |
|  |  | posthog | the event sh_instance with the counts of users and workspaces and the version, once a week | packages/hoppscotch-backend/src/posthog/posthog.service.ts:40 |  |
| POST |  | Proxyscotch | the user's request wrapped for the proxy, with the proxy's access token | packages/hoppscotch-common/src/platform/std/kernel-interceptors/proxy/index.ts:313 | packages/hoppscotch-kernel/src/relay/impl/web/v/1.ts:209 |
|  |  | User's API | the HTTP request the user composed, sent from the page (browser interceptor) | packages/hoppscotch-kernel/src/relay/impl/web/v/1.ts:209 |  |
|  |  | User's API | the same request sent natively by the relay plugin of the desktop app | packages/hoppscotch-kernel/src/relay/impl/desktop/v/1.ts:156 |  |
|  |  | User's API | the request the web app handed to the Agent, sent with the relay crate | packages/hoppscotch-agent/src-tauri/src/controller.rs:249 |  |
|  |  | User's API | a WebSocket to the address the user wrote | packages/hoppscotch-common/src/helpers/realtime/WSConnection.ts:33 |  |
|  |  | User's API | an EventSource on the address the user wrote | packages/hoppscotch-common/src/helpers/realtime/SSEConnection.ts:34 |  |
|  |  | User's API | a Socket.IO client (v4; v3 and v2 at lines 49 and 72) | packages/hoppscotch-common/src/helpers/realtime/SIOClients.ts:26 |  |
|  |  | User's API | an MQTT client over WebSocket (Paho) | packages/hoppscotch-common/src/helpers/realtime/MQTTConnection.ts:70 |  |
|  |  | User's API | each request of the collection the CLI runs | packages/hoppscotch-cli/src/utils/request.ts:114 |  |
|  |  | Browser extension | the request handed to the hook the extension puts on the page | packages/hoppscotch-common/src/platform/std/kernel-interceptors/extension/index.ts:372 |  |
|  |  | User's API | GET of the address given to /import, whose body is a collection to import | packages/hoppscotch-common/src/pages/import.vue:136 |  |
| POST |  | github | a gist with the exported collections; the feature is off in the self-host build | packages/hoppscotch-common/src/helpers/gist.ts:11 |  |
|  |  | Update server | check for a new version of the desktop app (Tauri updater) | packages/hoppscotch-desktop/src-tauri/src/updater.rs:94 |  |
|  |  | Update server | download and install of the new version | packages/hoppscotch-desktop/src-tauri/src/updater.rs:188 |  |
|  |  | Update server | check for a new version of the Agent | packages/hoppscotch-agent/src-tauri/src/updater.rs:13 |  |
|  |  | Update server | download and install of the new version | packages/hoppscotch-agent/src-tauri/src/updater.rs:38 |  |
| GET | /v1/access-tokens/{collection\|environment}/{id} | Hoppscotch Cloud | the same call as to a self-hosted back end, when --server is not given | packages/hoppscotch-cli/src/utils/getters.ts:203 |  |
|  |  | User's API | a WebSocket for a GraphQL subscription, from the GraphQL page | packages/hoppscotch-common/src/helpers/graphql/connection.ts:605 |  |
|  |  | User's API | a WebSocket for a GraphQL subscription, from a GraphQL tab of the main page or from an embed | packages/hoppscotch-common/src/services/gql-tab-connection.service.ts:1420 |  |
| POST |  | User's API | request of an OAuth 2 token to the authorisation server of the API under test, through the chosen interceptor | packages/hoppscotch-common/src/services/oauth/flows/authCode.ts:264, packages/hoppscotch-common/src/services/oauth/flows/clientCredentials.ts:72, packages/hoppscotch-common/src/services/oauth/flows/password.ts:112 |  |
| GET | /gists/{id} | github | the gist to import collections or environments from, through the chosen interceptor | packages/hoppscotch-common/src/helpers/import-export/import/import-sources/GistSource.ts:55 |  |
| GET | /releases/{version}.json | Update server | the release notes of a new version, when the web app opens on it | packages/hoppscotch-common/src/composables/whats-new.ts:65 |  |
| POST | /subscription | Newsletter service | the administrator's name and e-mail address, when they agree during the first-time setup | packages/hoppscotch-sh-admin/src/components/setup/DataSharingAndNewsletter.vue:115 |  |
| HEAD |  | esm.sh | where the type definitions of a module imported in a script are (then GET at line 190) | packages/hoppscotch-common/src/components/MonacoScriptEditor.vue:186 |  |
|  |  | docker-hub | push of the four images by digest, then the manifests with the version and latest tags | .github/workflows/release-push-docker.yml:52 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | note | holds |
| --- | --- | --- | --- | --- | --- | --- | --- |
| postgres/Team | postgres table (Prisma model) | packages/hoppscotch-backend/prisma/schema.prisma:41 | entità | packages/hoppscotch-backend/src/team/team.service.ts::TeamService | packages/hoppscotch-backend/src/team/team.service.ts::TeamService, packages/hoppscotch-backend/src/user/user.service.ts::UserService, packages/hoppscotch-backend/src/mock-server/mock-server.service.ts::MockServerService, packages/hoppscotch-backend/src/published-docs/published-docs.service.ts::PublishedDocsService, packages/hoppscotch-backend/src/posthog/posthog.service.ts:46 |  |  |
| postgres/TeamMember | postgres table (Prisma model) | packages/hoppscotch-backend/prisma/schema.prisma:52 | entità | packages/hoppscotch-backend/src/team/team.service.ts::TeamService | packages/hoppscotch-backend/src/team/team.service.ts::TeamService |  |  |
| postgres/TeamInvitation | postgres table (Prisma model) | packages/hoppscotch-backend/prisma/schema.prisma:63 | entità | packages/hoppscotch-backend/src/team-invitation/team-invitation.service.ts::TeamInvitationService | packages/hoppscotch-backend/src/team-invitation/team-invitation.service.ts::TeamInvitationService |  |  |
| postgres/TeamCollection | postgres table (Prisma model) | packages/hoppscotch-backend/prisma/schema.prisma:76 | entità | packages/hoppscotch-backend/src/team-collection/team-collection.service.ts::TeamCollectionService | packages/hoppscotch-backend/src/team-collection/team-collection.service.ts::TeamCollectionService, packages/hoppscotch-backend/src/team-request/team-request.service.ts::TeamRequestService, packages/hoppscotch-backend/src/mock-server/mock-server.service.ts::MockServerService, packages/hoppscotch-backend/src/published-docs/published-docs.service.ts::PublishedDocsService |  |  |
| postgres/TeamRequest | postgres table (Prisma model) | packages/hoppscotch-backend/prisma/schema.prisma:94 | entità | packages/hoppscotch-backend/src/team-request/team-request.service.ts::TeamRequestService | packages/hoppscotch-backend/src/team-request/team-request.service.ts::TeamRequestService, packages/hoppscotch-backend/src/team-collection/team-collection.service.ts::TeamCollectionService, packages/hoppscotch-backend/src/mock-server/mock-server.service.ts::MockServerService |  |  |
| postgres/TeamEnvironment | postgres table (Prisma model) | packages/hoppscotch-backend/prisma/schema.prisma:111 | entità | packages/hoppscotch-backend/src/team-environments/team-environments.service.ts::TeamEnvironmentsService | packages/hoppscotch-backend/src/team-environments/team-environments.service.ts::TeamEnvironmentsService, packages/hoppscotch-backend/src/published-docs/published-docs.service.ts::PublishedDocsService |  |  |
| postgres/User | postgres table (Prisma model) | packages/hoppscotch-backend/prisma/schema.prisma:124 | entità | packages/hoppscotch-backend/src/user/user.service.ts::UserService | packages/hoppscotch-backend/src/user/user.service.ts::UserService, packages/hoppscotch-backend/src/admin/admin.service.ts::AdminService, packages/hoppscotch-backend/src/infra-token/infra-token.service.ts::InfraTokenService, packages/hoppscotch-backend/src/published-docs/published-docs.service.ts::PublishedDocsService, packages/hoppscotch-backend/src/posthog/posthog.service.ts:45 |  |  |
| postgres/Account | postgres table (Prisma model) | packages/hoppscotch-backend/prisma/schema.prisma:150 | entità | packages/hoppscotch-backend/src/user/user.service.ts:209 | packages/hoppscotch-backend/src/auth/auth.service.ts:186 |  |  |
| postgres/VerificationToken | postgres table (Prisma model) | packages/hoppscotch-backend/prisma/schema.prisma:165 | entità | packages/hoppscotch-backend/src/auth/auth.service.ts:64, packages/hoppscotch-backend/src/auth/auth.service.ts:164 | packages/hoppscotch-backend/src/auth/auth.service.ts:83 |  |  |
| postgres/UserSettings | postgres table (Prisma model) | packages/hoppscotch-backend/prisma/schema.prisma:176 | entità | packages/hoppscotch-backend/src/user-settings/user-settings.service.ts::UserSettingsService | packages/hoppscotch-backend/src/user-settings/user-settings.service.ts::UserSettingsService |  |  |
| postgres/UserHistory | postgres table (Prisma model) | packages/hoppscotch-backend/prisma/schema.prisma:185 | entità | packages/hoppscotch-backend/src/user-history/user-history.service.ts::UserHistoryService | packages/hoppscotch-backend/src/user-history/user-history.service.ts::UserHistoryService |  |  |
| postgres/UserEnvironment | postgres table (Prisma model) | packages/hoppscotch-backend/prisma/schema.prisma:197 | entità | packages/hoppscotch-backend/src/user-environment/user-environments.service.ts::UserEnvironmentsService | packages/hoppscotch-backend/src/user-environment/user-environments.service.ts::UserEnvironmentsService, packages/hoppscotch-backend/src/published-docs/published-docs.service.ts::PublishedDocsService |  |  |
| postgres/InvitedUsers | postgres table (Prisma model) | packages/hoppscotch-backend/prisma/schema.prisma:207 | entità | packages/hoppscotch-backend/src/admin/admin.service.ts:121, packages/hoppscotch-backend/src/admin/admin.service.ts:173 | packages/hoppscotch-backend/src/admin/admin.service.ts::AdminService |  |  |
| postgres/UserRequest | postgres table (Prisma model) | packages/hoppscotch-backend/prisma/schema.prisma:216 | entità | packages/hoppscotch-backend/src/user-request/user-request.service.ts::UserRequestService | packages/hoppscotch-backend/src/user-request/user-request.service.ts::UserRequestService, packages/hoppscotch-backend/src/user-collection/user-collection.service.ts::UserCollectionService, packages/hoppscotch-backend/src/mock-server/mock-server.service.ts::MockServerService |  |  |
| postgres/UserCollection | postgres table (Prisma model) | packages/hoppscotch-backend/prisma/schema.prisma:234 | entità | packages/hoppscotch-backend/src/user-collection/user-collection.service.ts::UserCollectionService | packages/hoppscotch-backend/src/user-collection/user-collection.service.ts::UserCollectionService, packages/hoppscotch-backend/src/mock-server/mock-server.service.ts::MockServerService, packages/hoppscotch-backend/src/published-docs/published-docs.service.ts::PublishedDocsService |  |  |
| postgres/MockServer | postgres table (Prisma model) | packages/hoppscotch-backend/prisma/schema.prisma:257 | entità | packages/hoppscotch-backend/src/mock-server/mock-server.service.ts::MockServerService | packages/hoppscotch-backend/src/mock-server/mock-server.service.ts::MockServerService |  |  |
| postgres/MockServerLog | postgres table (Prisma model) | packages/hoppscotch-backend/prisma/schema.prisma:279 | entità | packages/hoppscotch-backend/src/mock-server/mock-server.service.ts:580 | packages/hoppscotch-backend/src/mock-server/mock-server.service.ts:675 |  |  |
| postgres/MockServerActivity | postgres table (Prisma model) | packages/hoppscotch-backend/prisma/schema.prisma:301 | entità | packages/hoppscotch-backend/src/mock-server/mock-server-analytics.service.ts::MockServerAnalyticsService |  |  |  |
| postgres/Shortcode | postgres table (Prisma model) | packages/hoppscotch-backend/prisma/schema.prisma:317 | entità | packages/hoppscotch-backend/src/shortcode/shortcode.service.ts::ShortcodeService | packages/hoppscotch-backend/src/shortcode/shortcode.service.ts::ShortcodeService |  |  |
| postgres/InfraConfig | postgres table (Prisma model); the values of secrets are encrypted with DATA_ENCRYPTION_KEY | packages/hoppscotch-backend/prisma/schema.prisma:330 | entità | packages/hoppscotch-backend/src/infra-config/infra-config.service.ts::InfraConfigService, packages/hoppscotch-backend/src/infra-config/helper.ts | packages/hoppscotch-backend/src/infra-config/helper.ts::loadInfraConfiguration, packages/hoppscotch-backend/src/infra-config/infra-config.service.ts::InfraConfigService |  |  |
| postgres/PersonalAccessToken | postgres table (Prisma model) | packages/hoppscotch-backend/prisma/schema.prisma:340 | entità | packages/hoppscotch-backend/src/access-token/access-token.service.ts::AccessTokenService | packages/hoppscotch-backend/src/access-token/access-token.service.ts::AccessTokenService |  |  |
| postgres/InfraToken | postgres table (Prisma model) | packages/hoppscotch-backend/prisma/schema.prisma:352 | entità | packages/hoppscotch-backend/src/infra-token/infra-token.service.ts::InfraTokenService | packages/hoppscotch-backend/src/infra-token/infra-token.service.ts::InfraTokenService, packages/hoppscotch-backend/src/guards/infra-token.guard.ts:32 |  |  |
| postgres/PublishedDocs | postgres table (Prisma model) | packages/hoppscotch-backend/prisma/schema.prisma:362 | entità | packages/hoppscotch-backend/src/published-docs/published-docs.service.ts::PublishedDocsService | packages/hoppscotch-backend/src/published-docs/published-docs.service.ts::PublishedDocsService |  |  |
| cookies/access_token | browser cookie holding the access JWT | packages/hoppscotch-backend/src/auth/helper.ts:57 | entità | packages/hoppscotch-backend/src/auth/helper.ts::authCookieHandler, packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.logout | packages/hoppscotch-backend/src/auth/strategies/jwt.strategy.ts:40 |  |  |
| cookies/refresh_token | browser cookie holding the refresh JWT; its argon2 hash is in User | packages/hoppscotch-backend/src/auth/helper.ts:63 | entità | packages/hoppscotch-backend/src/auth/helper.ts::authCookieHandler, packages/hoppscotch-backend/src/auth/auth.controller.ts::AuthController.logout | packages/hoppscotch-backend/src/auth/strategies/rt-jwt.strategy.ts |  |  |
| pubsub/topics | in-memory publish and subscribe (graphql-subscriptions PubSub), one process only | packages/hoppscotch-backend/src/pubsub/pubsub.service.ts:17, packages/hoppscotch-backend/src/pubsub/topicsDefs.ts | coda | packages/hoppscotch-backend/src/pubsub/pubsub.service.ts::PubSubService.publish | packages/hoppscotch-backend/src/pubsub/pubsub.service.ts::PubSubService.asyncIterator | every service publishes its changes here and every subscription resolver reads from it; the callers are not enumerated |  |
| persistence.v1/* | the app's local state: localStorage in the browser, a tauri-plugin-store file in the desktop app, through the kernel's store | packages/hoppscotch-common/src/services/persistence/index.ts:108, packages/hoppscotch-common/src/services/persistence/index.ts:110 | database | packages/hoppscotch-common/src/services/persistence/index.ts, packages/hoppscotch-kernel/src/store/impl/web/v/1.ts:41, packages/hoppscotch-kernel/src/store/impl/desktop/v/1.ts:94 | packages/hoppscotch-common/src/services/persistence/index.ts, packages/hoppscotch-kernel/src/store/impl/web/v/1.ts:52, packages/hoppscotch-kernel/src/store/impl/desktop/v/1.ts:60 |  | settings, localState, restHistory, gqlHistory, restCollections, gqlCollections, environments, selectedEnv, websocket, socketio, sse, mqtt, globalEnv, restTabs, gqlTabs, secretEnvironments, login_state and other keys of STORE_KEYS |
| desktop config dir/backup | folder backup/backup-by-v{version} under the desktop app's configuration folder | packages/hoppscotch-desktop/src-tauri/src/path.rs:40 | filesystem | packages/hoppscotch-desktop/src-tauri/src/backup.rs:97, packages/hoppscotch-desktop/src-tauri/src/backup.rs:155 | packages/hoppscotch-desktop/src-tauri/src/backup.rs:200 |  |  |
| desktop config dir/logs | log files of the desktop app | packages/hoppscotch-desktop/src-tauri/src/path.rs:45 | filesystem | packages/hoppscotch-desktop/src-tauri/src/logger.rs::append_log | packages/hoppscotch-desktop/src-tauri/src/path.rs::read_log |  |  |
| desktop config dir/registry.json | the appload plugin's registry of downloaded bundles | packages/hoppscotch-desktop/src-tauri/src/path.rs:106 | filesystem |  | packages/hoppscotch-desktop/src-tauri/src/path.rs::get_appload_registry | written by the tauri-plugin-appload git dependency, outside the checkout |  |
| agent store/registrations | tauri-plugin-store file of the Agent with the registered web apps | packages/hoppscotch-agent/src-tauri/src/state.rs:32 | filesystem | packages/hoppscotch-agent/src-tauri/src/state.rs:51, packages/hoppscotch-agent/src-tauri/src/state.rs:114 | packages/hoppscotch-agent/src-tauri/src/state.rs::get_registrations |  |  |
| webapp-server/signing.key | file /data/webapp-server/signing.key with the Ed25519 key, unless a WEBAPP_SERVER_SIGNING_* variable gives it | packages/hoppscotch-selfhost-web/webapp-server/internal/crypto/keys.go:27, packages/hoppscotch-selfhost-web/webapp-server/internal/crypto/keys.go:28 | filesystem | packages/hoppscotch-selfhost-web/webapp-server/internal/crypto/keys.go:112 | packages/hoppscotch-selfhost-web/webapp-server/internal/crypto/keys.go:79 |  |  |
| gql-gen/backend-schema.gql | generated GraphQL schema, outside git; written when the back end runs with GENERATE_GQL_SCHEMA | packages/hoppscotch-backend/package.json:18 | filesystem | packages/hoppscotch-backend/src/gql-schema.ts::emitGQLSchemaFile | packages/hoppscotch-common/gql-codegen.yml:2, packages/hoppscotch-selfhost-web/gql-codegen.yml, packages/hoppscotch-sh-admin/gql-codegen.yml:2 |  |  |
| cli/junit report | XML file at the path of the --reporter-junit option | packages/hoppscotch-cli/src/utils/reporters/junit.ts:163 | filesystem | packages/hoppscotch-cli/src/utils/reporters/junit.ts:163 |  |  |  |

## 13. Configuration

| kind | declared_in | key | reads | note | value |
| --- | --- | --- | --- | --- | --- |
|  | .env.example:3, docker-compose.yml:44, devenv.nix:43, prod.Dockerfile:187 | DATABASE_URL | packages/hoppscotch-backend/prisma.config.ts:10, packages/hoppscotch-backend/src/prisma/prisma.service.ts:15, packages/hoppscotch-backend/src/main.ts:53 |  |  |
|  | .env.example:6 | DATA_ENCRYPTION_KEY | packages/hoppscotch-backend/src/utils.ts:344, packages/hoppscotch-backend/src/utils.ts:368, packages/hoppscotch-backend/src/main.ts:44 |  |  |
|  | .env.example:15 | WHITELISTED_ORIGINS | packages/hoppscotch-backend/src/main.ts:85 |  |  |
|  | .env.example:21 | PROXY_APP_URL | packages/hoppscotch-backend/src/infra-config/helper.ts:352, packages/hoppscotch-backend/src/infra-config/helper.ts:437 | the only row of the InfraConfig table that a variable gives its first value and later overrides (SYNC_ONLY_VARIABLES, packages/hoppscotch-backend/src/infra-config/helper.ts:15) |  |
|  | .env.example:24 | TRUST_PROXY | packages/hoppscotch-backend/src/main.ts:108 |  |  |
|  | prod.Dockerfile:215, prod.Dockerfile:317 | PRODUCTION | packages/hoppscotch-backend/src/main.ts:68, packages/hoppscotch-backend/src/app.module.ts:56 |  |  |
|  | prod.Dockerfile:216, prod.Dockerfile:318, docker-compose.yml:45 | PORT | packages/hoppscotch-backend/src/main.ts:117 | 3170 when unset; 8080 in the images, behind Caddy on 3170 |  |
|  | packages/hoppscotch-backend/package.json:18 | GENERATE_GQL_SCHEMA | packages/hoppscotch-backend/src/main.ts:128, packages/hoppscotch-backend/src/mailer/mailer.module.ts:16 |  |  |
|  | packages/hoppscotch-backend/package.json:18, package.json:13 | GQL_SCHEMA_EMIT_LOCATION | packages/hoppscotch-backend/src/gql-schema.ts:90 |  |  |
|  | .env.example:29 | VITE_BASE_URL | packages/hoppscotch-backend/src/auth/auth.service.ts:105, packages/hoppscotch-backend/src/admin/admin.service.ts:113, packages/hoppscotch-backend/src/infra-config/helper.ts:131, packages/hoppscotch-selfhost-web/src/components/Login.vue:78 |  |  |
|  | .env.example:30 | VITE_SHORTCODE_BASE_URL | packages/hoppscotch-common/src/components/embeds/index.vue:55, packages/hoppscotch-common/src/components/embeds/GQLIndex.vue:110, packages/hoppscotch-common/src/components/share/CustomizeGQLModal.vue:402 |  |  |
|  | .env.example:31 | VITE_ADMIN_URL | packages/hoppscotch-backend/src/auth/auth.service.ts:228, packages/hoppscotch-sh-admin/src/helpers/auth.ts:191, packages/hoppscotch-sh-admin/src/components/teams/Invite.vue:244 |  |  |
|  | .env.example:34 | VITE_BACKEND_GQL_URL | packages/hoppscotch-common/src/helpers/backend/GQLClient.ts:31, packages/hoppscotch-selfhost-web/src/platform/auth/web/index.ts:59, packages/hoppscotch-sh-admin/src/main.ts:39, packages/hoppscotch-sh-admin/src/helpers/axiosConfig.ts:12 |  |  |
|  | .env.example:35 | VITE_BACKEND_WS_URL | packages/hoppscotch-common/src/helpers/backend/GQLClient.ts:33 |  |  |
|  | .env.example:36 | VITE_BACKEND_API_URL | packages/hoppscotch-common/src/components/accessTokens/index.vue:69, packages/hoppscotch-selfhost-web/src/platform/auth/web/index.ts:177, packages/hoppscotch-sh-admin/src/helpers/axiosConfig.ts:17, packages/hoppscotch-backend/src/infra-config/helper.ts:593, packages/hoppscotch-backend/src/mock-server/mock-server.service.ts:73 |  |  |
|  | .env.example:39 | VITE_APP_TOS_LINK | packages/hoppscotch-common/src/components/firebase/Login.vue:191, packages/hoppscotch-sh-admin/src/components/app/Login.vue:182 |  |  |
|  | .env.example:40 | VITE_APP_PRIVACY_POLICY_LINK | packages/hoppscotch-common/src/components/firebase/Login.vue:192, packages/hoppscotch-sh-admin/src/components/app/Login.vue:183 |  |  |
|  | .env.example:43 | VITE_PROXYSCOTCH_ACCESS_TOKEN | packages/hoppscotch-common/src/platform/std/kernel-interceptors/proxy/store.ts:36 |  |  |
|  | .env.example:46, docker-compose.deploy.yml:32 | ENABLE_SUBPATH_BASED_ACCESS | aio_run.mjs:42, healthcheck.sh:19, packages/hoppscotch-sh-admin/prod_run.mjs:101, packages/hoppscotch-backend/src/mock-server/mock-server.service.ts:89 |  |  |
|  | .env.example:56, docker-compose.yml:54 | HOPP_ALTERNATE_PORT | aio_run.mjs:33, aio-subpath-access.Caddyfile:6, packages/hoppscotch-backend/prod_run.mjs:34, packages/hoppscotch-selfhost-web/prod_run.mjs:35, packages/hoppscotch-sh-admin/prod_run.mjs:35, healthcheck.sh:20 |  |  |
|  | aio_run.mjs:34 | HOPP_AIO_ALTERNATE_PORT | aio_run.mjs:37, healthcheck.sh:20 | the legacy name, honoured when HOPP_ALTERNATE_PORT is unset |  |
|  | prod.Dockerfile:186 | HOPP_ALLOW_RUNTIME_ENV | packages/hoppscotch-selfhost-web/vite.config.ts:24, packages/hoppscotch-sh-admin/vite.config.ts:16 | set when the images are built: the VITE_ values are then injected at container start by import-meta-env (aio_run.mjs:114) |  |
|  | packages/hoppscotch-selfhost-web/webapp-server/internal/config/config.go:11 | WEBAPP_SERVER_PORT | packages/hoppscotch-selfhost-web/webapp-server/internal/config/config.go:52 | 3200 when unset |  |
|  | packages/hoppscotch-selfhost-web/webapp-server/internal/config/config.go:15 | WEBAPP_SERVER_READ_TIMEOUT, WEBAPP_SERVER_WRITE_TIMEOUT, WEBAPP_SERVER_IDLE_TIMEOUT | packages/hoppscotch-selfhost-web/webapp-server/internal/config/config.go:75, packages/hoppscotch-selfhost-web/webapp-server/internal/config/config.go:76, packages/hoppscotch-selfhost-web/webapp-server/internal/config/config.go:77 | 15, 15 and 60 seconds when unset |  |
|  | packages/hoppscotch-desktop/crates/webapp-bundler/src/main.rs:195 | WEBAPP_BUNDLE_VERSION | packages/hoppscotch-desktop/crates/webapp-bundler/src/main.rs:195 | the crate's version when unset |  |
|  | packages/hoppscotch-desktop/vite.config.ts:9 | TAURI_DEV_HOST | packages/hoppscotch-desktop/vite.config.ts:9, packages/hoppscotch-agent/vite.config.ts:10, packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app/vite.config.js:4 | set by the Tauri CLI |  |
|  | packages/hoppscotch-backend/src/auth/stateless-state-store.ts:58 | NODE_ENV | packages/hoppscotch-backend/src/auth/stateless-state-store.ts:58 |  |  |
|  | packages/hoppscotch-selfhost-web/webapp-server/internal/config/config.go:64 | FRONTEND_PATH | packages/hoppscotch-selfhost-web/webapp-server/internal/config/config.go:64 |  |  |
|  | packages/hoppscotch-selfhost-web/webapp-server/internal/config/config.go:67 | GO_ENV | packages/hoppscotch-selfhost-web/webapp-server/internal/config/config.go:67, packages/hoppscotch-selfhost-web/webapp-server/internal/crypto/keys.go:226 |  |  |
|  | packages/hoppscotch-selfhost-web/webapp-server/internal/crypto/keys.go:41 | WEBAPP_SERVER_SIGNING_KEY, WEBAPP_SERVER_SIGNING_SEED, WEBAPP_SERVER_SIGNING_SECRET, WEBAPP_SERVER_SIGNING_KEY_FILE | packages/hoppscotch-selfhost-web/webapp-server/internal/crypto/keys.go:41, packages/hoppscotch-selfhost-web/webapp-server/internal/crypto/keys.go:45, packages/hoppscotch-selfhost-web/webapp-server/internal/crypto/keys.go:49, packages/hoppscotch-selfhost-web/webapp-server/internal/crypto/keys.go:64 |  |  |
| rows of the InfraConfig table, not environment variables (PROXY_APP_URL alone is also a variable): loaded at start and exposed through the ConfigService under the INFRA prefix (JWT_SECRET, SESSION_SECRET, the client ids and secrets of Google, GitHub and Microsoft, MAILER_SMTP_*, VITE_ALLOWED_AUTH_PROVIDERS, ALLOW_ANALYTICS_COLLECTION, RATE_LIMIT_*, token validities) | packages/hoppscotch-backend/src/types/InfraConfig.ts, packages/hoppscotch-backend/src/infra-config/helper.ts:124 | INFRA.* | packages/hoppscotch-backend/src/infra-config/helper.ts:97, packages/hoppscotch-backend/src/app.module.ts:100, packages/hoppscotch-backend/src/auth/strategies/google.strategy.ts:22, packages/hoppscotch-backend/src/mailer/mailer.module.ts:21, packages/hoppscotch-backend/src/posthog/posthog.service.ts:20 |  |  |
| literal constant: the Agent's port, written in the Rust server and in the web app | packages/hoppscotch-agent/src-tauri/src/server.rs:22 | 9119 | packages/hoppscotch-common/src/platform/std/kernel-interceptors/agent/index.ts:171, packages/hoppscotch-common/src/platform/std/kernel-interceptors/agent/store.ts:201 |  | 9119 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | whole_system | runner | scope | before | needs | note | in_daodan | targets | shell | port | port_in | surface | ports | also_in | from_docs | configured_in | interactive | unit_root | evidence | target_roots | env |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests |  |  |  | . | pnpm, test | ci | dichiarato | .github/workflows/tests.yml:45 | run: pnpm test | Runs the tests of the five packages that have a do-test script, through the root script. | yes | jest, vitest | unit | `[{"root": ".", "argv": ["mv", ".env.example", ".env"], "declared_in": ".github/workflows/tests.yml:25"}, {"root": ".", "argv": ["pnpm", "install"], "declared_in": ".github/workflows/tests.yml:39"}]` | `{"files": [{"name": ".env", "at": ".github/workflows/tests.yml:25"}], "tools": [{"name": "node 22", "at": ".github/workflows/tests.yml:30"}, {"name": "pnpm 10", "at": ".github/workflows/tests.yml:35"}]}` | The Rust tests and the back end's end-to-end spec are in no CI workflow. | not measured | hoppscotch-backend, @hoppscotch/cli, @hoppscotch/common, @hoppscotch/js-sandbox, hoppscotch-desktop@packages/hoppscotch-desktop |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests |  |  |  | . | pnpm, -r, do-test | project | dichiarato | package.json:20 | pnpm -r do-test | Runs do-test in every workspace package that declares it: hoppscotch-backend, @hoppscotch/cli, @hoppscotch/common, @hoppscotch/js-sandbox and the npm module hoppscotch-desktop. | yes | jest, vitest | unit |  | `{"commands": [{"name": "pnpm install", "at": ".github/workflows/tests.yml:39"}]}` |  | not measured | hoppscotch-backend, @hoppscotch/cli, @hoppscotch/common, @hoppscotch/js-sandbox, hoppscotch-desktop@packages/hoppscotch-desktop |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | hoppscotch-app |  |  | . | mv, .env.example, .env | ci | dichiarato | .github/workflows/tests.yml:25 | mv .env.example .env | Makes the .env file from the template. |  |  |  |  |  |  | not measured | hoppscotch-app, hoppscotch-backend, @hoppscotch/common, @hoppscotch/selfhost-web, hoppscotch-sh-admin |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | hoppscotch-app |  |  | . | cp, .env.example, .env | ci | dichiarato | .github/workflows/release-push-docker.yml:25 | cp .env.example .env | Makes the .env file from the template before the images are built. |  |  |  |  |  |  | not measured | hoppscotch-app, hoppscotch-backend, @hoppscotch/common, @hoppscotch/selfhost-web, hoppscotch-sh-admin |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | hoppscotch-app |  |  | . | pnpm, install | ci | dichiarato | .github/workflows/tests.yml:39 | run: pnpm install | Installs the workspace; its lifecycle scripts generate the Prisma client, the GraphQL schema and the typed documents and build the shared libraries. |  |  |  | `[{"root": ".", "argv": ["mv", ".env.example", ".env"], "declared_in": ".github/workflows/tests.yml:25"}]` | `{"env": [{"name": "DATABASE_URL", "at": ".github/workflows/tests.yml:41"}, {"name": "DATA_ENCRYPTION_KEY", "at": ".github/workflows/tests.yml:42"}], "files": [{"name": ".env", "at": ".github/workflows/tests.yml:25"}], "tools": [{"name": "node 22", "at": ".github/workflows/tests.yml:30"}, {"name": "pnpm 10", "at": ".github/workflows/tests.yml:35"}]}` | It runs code of the project: the back end's postinstall starts Nest to write the schema. | not measured | hoppscotch-app, @hoppscotch/codemirror-lang-graphql, hoppscotch-agent@packages/hoppscotch-agent, hoppscotch-backend, @hoppscotch/cli, @hoppscotch/common, @hoppscotch/data, hoppscotch-desktop@packages/hoppscotch-desktop, @CuriousCorrelation/plugin-appload, tauri-app@packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app, @CuriousCorrelation/plugin-relay, @hoppscotch/js-sandbox, @hoppscotch/kernel, @hoppscotch/selfhost-web, hoppscotch-sh-admin |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | hoppscotch-app |  |  | . | cp, .env.example, .env, &&, pnpm, i | project | dichiarato | .devcontainer/devcontainer.json:8 | cp .env.example .env && pnpm i | Prepares the development container: the .env file, then the dependencies. |  |  |  |  |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | hoppscotch-app |  |  | . | pnpm, fetch | project | dichiarato | prod.Dockerfile:190 | RUN pnpm fetch | Fills pnpm's store from the lockfile while the images are built. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | hoppscotch-app |  |  | . | pnpm, install, -f, --prefer-offline | project | dichiarato | prod.Dockerfile:193 | pnpm install -f --prefer-offline | Installs the workspace while the images are built. |  |  |  | `[{"root": ".", "argv": ["pnpm", "fetch"], "declared_in": "prod.Dockerfile:190"}]` | `{"env": [{"name": "HOPP_ALLOW_RUNTIME_ENV", "at": "prod.Dockerfile:186"}, {"name": "DATABASE_URL", "at": "prod.Dockerfile:187"}], "tools": [{"name": "python3 make g++", "at": "prod.Dockerfile:183"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | hoppscotch-app |  |  | . | cross-env, GQL_SCHEMA_EMIT_LOCATION='../../../gql-gen/backend-schema.gql', pnpm, -r, generate-gql-sdl | project | dichiarato | package.json:13 | pnpm -r generate-gql-sdl | Asks the back end to write the GraphQL schema the front ends generate their documents from. |  |  |  |  |  | The back end's own script sets GQL_SCHEMA_EMIT_LOCATION again, so its value is the one that counts. | not measured | hoppscotch-backend, @hoppscotch/common, @hoppscotch/selfhost-web, hoppscotch-sh-admin | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | hoppscotch-app | Web app |  | . | pnpm, -r, do-dev | project | dichiarato | package.json:12 | pnpm -r do-dev | Starts the development server of the web app. |  |  |  |  | `{"commands": [{"name": "pnpm install", "at": ".github/workflows/tests.yml:39"}], "files": [{"name": ".env", "at": "packages/hoppscotch-selfhost-web/vite.config.ts:25"}]}` | Only @hoppscotch/selfhost-web declares do-dev: the back end and the dashboard are not started. | not measured | @hoppscotch/selfhost-web |  | 3000 | packages/hoppscotch-selfhost-web/vite.config.ts:33 | web |  |  |  |  |  |  |  |  |  |
| starts | hoppscotch-app | Web app |  | . | http-server, packages/hoppscotch-selfhost-web/dist, -p, 3000 | project | dichiarato | package.json:15 | http-server packages/hoppscotch-selfhost-web/dist | Serves the built web app. |  |  |  |  | `{"commands": [{"name": "pnpm -r do-build-prod", "at": "package.json:14"}]}` |  | not measured | @hoppscotch/selfhost-web |  | 3000 | package.json:15 | web |  |  |  |  |  |  |  |  |  |
| builds | hoppscotch-app |  |  | . | pnpm, -r, do-build-prod | project | dichiarato | package.json:14 | pnpm -r do-build-prod | Builds the packages that declare do-build-prod: @hoppscotch/js-sandbox and @hoppscotch/selfhost-web. |  |  |  |  |  |  | not measured | @hoppscotch/selfhost-web, @hoppscotch/js-sandbox |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts |  |  |  | . | docker, compose, --profile, default, up | project | dichiarato | docker-compose.yml:21 | docker compose --profile default up | Builds and starts the all-in-one container, the database and the migration. | yes |  |  |  | `{"services": [{"name": "hoppscotch-db", "at": "docker-compose.yml:137"}], "files": [{"name": ".env", "at": "docker-compose.yml:105"}], "tools": [{"name": "docker compose", "at": "docker-compose.yml:21"}]}` | The command is written in the comments of the compose file; the profile it names is declared there. | not measured |  |  |  |  | web | `[{"service": "hoppscotch-aio (web app)", "port": 3000, "port_in": "docker-compose.yml:110"}, {"service": "hoppscotch-aio (admin dashboard)", "port": 3100, "port_in": "docker-compose.yml:111"}, {"service": "hoppscotch-aio (back end)", "port": 3170, "port_in": "docker-compose.yml:112"}, {"service": "hoppscotch-aio (bundle server)", "port": 3200, "port_in": "docker-compose.yml:113"}, {"service": "hoppscotch-db", "port": 5432, "port_in": "docker-compose.yml:150"}]` | docker-compose.yml:236 | yes | docker-compose.yml:97 |  |  |  |  |  |
| starts |  |  |  | . | docker, compose, --profile, default-no-db, up | project | dichiarato | docker-compose.yml:22 | docker compose --profile default-no-db up | Builds and starts the all-in-one container alone, on a database of one's own. | yes |  |  |  | `{"services": [{"name": "an external PostgreSQL, already migrated", "at": "docker-compose.yml:241"}], "env": [{"name": "DATABASE_URL", "at": ".env.example:3"}], "files": [{"name": ".env", "at": "docker-compose.yml:126"}]}` |  | not measured |  |  |  |  | web | `[{"service": "hoppscotch-aio (web app)", "port": 3000, "port_in": "docker-compose.yml:128"}, {"service": "hoppscotch-aio (admin dashboard)", "port": 3100, "port_in": "docker-compose.yml:129"}, {"service": "hoppscotch-aio (back end)", "port": 3170, "port_in": "docker-compose.yml:130"}, {"service": "hoppscotch-aio (bundle server)", "port": 3200, "port_in": "docker-compose.yml:131"}]` | docker-compose.yml:240 | yes | docker-compose.yml:118 |  |  |  |  |  |
| starts |  |  |  | . | docker, compose, --profile, deprecated, up | project | dichiarato | docker-compose.yml:25 | docker compose --profile deprecated up | Builds and starts the old images, one per part; the file calls them deprecated. | yes |  |  |  | `{"services": [{"name": "hoppscotch-db", "at": "docker-compose.yml:137"}], "files": [{"name": ".env", "at": "docker-compose.yml:192"}]}` | The migration service is not in this profile. | not measured |  |  |  |  | web | `[{"service": "hoppscotch-old-backend", "port": 3170, "port_in": "docker-compose.yml:206"}, {"service": "hoppscotch-old-app", "port": 3000, "port_in": "docker-compose.yml:219"}, {"service": "hoppscotch-old-sh-admin", "port": 3100, "port_in": "docker-compose.yml:232"}, {"service": "hoppscotch-db", "port": 5432, "port_in": "docker-compose.yml:150"}]` | docker-compose.yml:253 | yes | docker-compose.yml:185 |  |  |  |  |  |
| starts | hoppscotch-backend |  |  | . | docker, compose, --profile, just-backend, up | project | dichiarato | docker-compose.yml:24 | docker compose --profile just-backend up | Starts the back end's container, the database and the migration. |  |  |  |  | `{"services": [{"name": "hoppscotch-db", "at": "docker-compose.yml:137"}], "files": [{"name": ".env", "at": "docker-compose.yml:40"}]}` | The comment says all services except the web app; the profile holds only the back end, the database and the migration. | not measured |  |  | 3170 | docker-compose.yml:55 |  |  | docker-compose.yml:250 | yes | docker-compose.yml:33 |  |  |  |  |  |
| starts | hoppscotch-backend |  |  | . | docker, compose, --profile, backend, up | project | dichiarato | docker-compose.yml:23 | docker compose --profile backend up | Starts the back end's container, the database and the migration. |  |  |  |  | `{"services": [{"name": "hoppscotch-db", "at": "docker-compose.yml:137"}], "files": [{"name": ".env", "at": "docker-compose.yml:40"}]}` |  | not measured |  |  | 3170 | docker-compose.yml:55 |  |  | docker-compose.yml:244 | yes | docker-compose.yml:33 |  |  |  |  |  |
| starts | @hoppscotch/selfhost-web | Web app |  | . | docker, compose, --profile, app, up | project | dichiarato | docker-compose.yml:245 | docker compose --profile app up | Starts the container of the web app with its bundle server, the back end, the database and the migration. |  |  |  |  | `{"services": [{"name": "hoppscotch-db", "at": "docker-compose.yml:137"}], "files": [{"name": ".env", "at": "docker-compose.yml:69"}]}` |  | not measured |  |  |  |  | web | `[{"service": "hoppscotch-app (web app)", "port": 3000, "port_in": "docker-compose.yml:74"}, {"service": "hoppscotch-app (bundle server)", "port": 3200, "port_in": "docker-compose.yml:75"}, {"service": "hoppscotch-backend", "port": 3170, "port_in": "docker-compose.yml:55"}]` |  | yes | docker-compose.yml:62 |  |  |  |  |  |
| starts | hoppscotch-sh-admin | Admin dashboard |  | . | docker, compose, --profile, admin, up | project | dichiarato | docker-compose.yml:246 | docker compose --profile admin up | Starts the container of the dashboard, the back end, the database and the migration. |  |  |  |  | `{"services": [{"name": "hoppscotch-db", "at": "docker-compose.yml:137"}], "files": [{"name": ".env", "at": "docker-compose.yml:88"}]}` |  | not measured |  |  |  |  | web | `[{"service": "hoppscotch-sh-admin", "port": 3100, "port_in": "docker-compose.yml:93"}, {"service": "hoppscotch-backend", "port": 3170, "port_in": "docker-compose.yml:55"}]` |  | yes | docker-compose.yml:81 |  |  |  |  |  |
| prepares | hoppscotch-app |  |  | . | docker, compose, --profile, database, up | project | dichiarato | docker-compose.yml:247 | docker compose --profile database up | Starts the PostgreSQL container alone, on port 5432 of the computer. |  |  |  |  |  |  | not measured | hoppscotch-backend |  |  |  |  |  |  | yes | docker-compose.yml:141 |  |  |  |  |  |
| starts |  |  |  | . | sh, -c, pnpm exec prisma migrate deploy && node /usr/src/app/aio_run.mjs | project | dichiarato | docker-compose.deploy.yml:42 | pnpm exec prisma migrate deploy && node /usr/src/app/aio_run.mjs | Migrates the database and starts the all-in-one container on one port with sub-paths, for internal test deployments. | yes |  |  |  | `{"services": [{"name": "hoppscotch-db", "at": "docker-compose.deploy.yml:5"}], "env": [{"name": "DATABASE_URL", "at": "docker-compose.deploy.yml:29"}, {"name": "DATA_ENCRYPTION_KEY", "at": "packages/hoppscotch-backend/src/utils.ts:344"}, {"name": "WHITELISTED_ORIGINS", "at": "packages/hoppscotch-backend/src/main.ts:85"}, {"name": "ENABLE_SUBPATH_BASED_ACCESS", "at": "docker-compose.deploy.yml:32"}], "files": [{"name": ".env", "at": "docker-compose.deploy.yml:34"}]}` |  | not measured |  | yes | 80 | docker-compose.deploy.yml:55 | web |  |  |  |  |  |  |  |  |  |
| starts |  |  |  | . | node, /usr/src/app/aio_run.mjs | project | dichiarato | prod.Dockerfile:359 | /usr/src/app/aio_run.mjs | The command of the all-in-one image: writes the VITE_ values into the static files and starts Caddy, the back end and the bundle server. | yes |  |  |  | `{"services": [{"name": "PostgreSQL", "at": "docker-compose.yml:107"}], "env": [{"name": "DATABASE_URL", "at": "packages/hoppscotch-backend/src/prisma/prisma.service.ts:15"}, {"name": "DATA_ENCRYPTION_KEY", "at": "packages/hoppscotch-backend/src/utils.ts:344"}, {"name": "WHITELISTED_ORIGINS", "at": "packages/hoppscotch-backend/src/main.ts:85"}], "commands": [{"name": "prisma migrate deploy", "at": "docker-compose.yml:180"}]}` |  | not measured |  |  |  |  | web | `[{"service": "web app", "port": 3000, "port_in": "prod.Dockerfile:366"}, {"service": "admin dashboard", "port": 3100, "port_in": "prod.Dockerfile:367"}, {"service": "back end", "port": 3170, "port_in": "prod.Dockerfile:365"}, {"service": "bundle server", "port": 3200, "port_in": "prod.Dockerfile:368"}, {"service": "sub-path access", "port": 80, "port_in": "prod.Dockerfile:369"}]` |  |  |  |  |  |  |  |  |
| prepares | hoppscotch-app |  | aio_run.mjs | . | import-meta-env, -x, buildEnvPath, -e, buildEnvPath, -p, /site/**/* | project | dichiarato | aio_run.mjs:114 | execFileSync("import-meta-env" | Writes the VITE_ variables of the container into the built files. |  |  |  |  |  | buildEnvPath is a variable of the script, not a word. | not measured | @hoppscotch/selfhost-web, hoppscotch-sh-admin |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | hoppscotch-app |  | aio_run.mjs | . | caddy, run, --config, `/etc/caddy/${caddyFileName}`, --adapter, caddyfile | project | dichiarato | aio_run.mjs:120 | runChildProcessWithPrefix("caddy" | Starts the proxy of the all-in-one container, with the Caddyfile of the chosen mode. |  |  |  |  |  |  | not measured |  |  |  |  | web | `[{"service": "web app", "port": 3000, "port_in": "aio-multiport-setup.Caddyfile:6"}, {"service": "admin dashboard", "port": 3100, "port_in": "aio-multiport-setup.Caddyfile:12"}, {"service": "back end", "port": 3170, "port_in": "aio-multiport-setup.Caddyfile:18"}]` |  |  |  |  |  |  |  |  |
| starts | hoppscotch-backend |  | aio_run.mjs | . | node, /dist/backend/dist/src/main.js | project | dichiarato | aio_run.mjs:121 | /dist/backend/dist/src/main.js | Starts the built back end in the all-in-one container, behind Caddy. |  |  |  |  | `{"env": [{"name": "DATABASE_URL", "at": "packages/hoppscotch-backend/src/prisma/prisma.service.ts:15"}, {"name": "DATA_ENCRYPTION_KEY", "at": "packages/hoppscotch-backend/src/utils.ts:344"}, {"name": "WHITELISTED_ORIGINS", "at": "packages/hoppscotch-backend/src/main.ts:85"}]}` |  | not measured |  |  | 8080 | prod.Dockerfile:318 |  |  |  |  |  |  |  |  |  |  |
| starts | hoppscotch-selfhost-web/webapp-server |  | aio_run.mjs | . | webapp-server | project | dichiarato | aio_run.mjs:122 | runChildProcessWithPrefix("webapp-server" | Starts the bundle server in the all-in-one container. |  |  |  |  |  |  | not measured |  |  | 3200 | packages/hoppscotch-selfhost-web/webapp-server/internal/config/config.go:11 |  |  |  |  |  |  |  |  |  |  |
| tests | hoppscotch-backend |  |  | packages/hoppscotch-backend | jest | project | dichiarato | packages/hoppscotch-backend/package.json:25 | "test": "jest" | Runs the 19 service specs of the back end, with coverage, on mocked Prisma. |  | jest | unit |  | `{"commands": [{"name": "prisma generate", "at": "packages/hoppscotch-backend/package.json:26"}]}` |  | not measured |  |  |  |  |  |  |  |  | packages/hoppscotch-backend/package.json:117 |  |  |  |  |  |
| tests | hoppscotch-backend |  |  | packages/hoppscotch-backend | pnpm, run, test | project | dichiarato | packages/hoppscotch-backend/package.json:31 | "do-test": "pnpm run test" | The do-test script the root test command calls. |  | jest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | hoppscotch-backend |  |  | packages/hoppscotch-backend | jest, --watch | project | dichiarato | packages/hoppscotch-backend/package.json:27 | jest --watch | Runs the specs of the changed files again at every change. |  | jest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  | yes |  |  |  |  |
| tests | hoppscotch-backend |  |  | packages/hoppscotch-backend | jest, --coverage | project | dichiarato | packages/hoppscotch-backend/package.json:28 | jest --coverage | Runs the specs with the coverage report. |  | jest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | hoppscotch-backend |  |  | packages/hoppscotch-backend | jest, --config, ./test/jest-e2e.json | project | dichiarato | packages/hoppscotch-backend/package.json:30 | jest --config ./test/jest-e2e.json | Starts the whole Nest application in the test and asks GET /. |  | jest | integration |  | `{"services": [{"name": "PostgreSQL", "at": "packages/hoppscotch-backend/src/prisma/prisma.service.ts:15"}], "env": [{"name": "DATABASE_URL", "at": "packages/hoppscotch-backend/src/prisma/prisma.service.ts:15"}, {"name": "DATA_ENCRYPTION_KEY", "at": "packages/hoppscotch-backend/src/utils.ts:344"}]}` | The one spec is the Nest template's: it expects Hello World! from GET /, a route this back end does not have (packages/hoppscotch-backend/test/app.e2e-spec.ts:18). | not measured |  |  |  |  |  |  |  |  | packages/hoppscotch-backend/test/jest-e2e.json:5 |  |  |  |  |  |
| debug | hoppscotch-backend |  |  | packages/hoppscotch-backend | node, --inspect-brk, -r, tsconfig-paths/register, -r, ts-node/register, node_modules/.bin/jest, --runInBand | project | dichiarato | packages/hoppscotch-backend/package.json:29 | node --inspect-brk -r tsconfig-paths/register | Runs the specs stopped at the first line, for a debugger to attach. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  | yes |  |  |  |  |
| debug | hoppscotch-backend |  |  | packages/hoppscotch-backend | nest, start, --debug, --watch | project | dichiarato | packages/hoppscotch-backend/package.json:22 | nest start --debug --watch | Starts the back end with the Node inspector and restarts it at every change. |  |  |  |  | `{"services": [{"name": "PostgreSQL", "at": "packages/hoppscotch-backend/src/prisma/prisma.service.ts:15"}], "env": [{"name": "DATABASE_URL", "at": "packages/hoppscotch-backend/src/prisma/prisma.service.ts:15"}, {"name": "DATA_ENCRYPTION_KEY", "at": "packages/hoppscotch-backend/src/utils.ts:344"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | hoppscotch-backend |  |  | packages/hoppscotch-backend | nest, start | project | dichiarato | packages/hoppscotch-backend/package.json:20 | "start": "nest start" | Builds and starts the back end. |  |  |  |  | `{"services": [{"name": "PostgreSQL", "at": "packages/hoppscotch-backend/src/prisma/prisma.service.ts:15"}], "env": [{"name": "DATABASE_URL", "at": "packages/hoppscotch-backend/src/prisma/prisma.service.ts:15"}, {"name": "DATA_ENCRYPTION_KEY", "at": "packages/hoppscotch-backend/src/utils.ts:344"}, {"name": "VITE_BASE_URL", "at": "packages/hoppscotch-backend/src/infra-config/helper.ts:131"}], "commands": [{"name": "prisma migrate deploy", "at": "docker-compose.yml:180"}]}` | Nest reads a .env of its own folder, not the one at the root (packages/hoppscotch-backend/src/app.module.ts:44): the variables must be in the environment or in a .env there. | not measured |  |  | 3170 | packages/hoppscotch-backend/src/main.ts:117 |  |  |  |  |  |  |  |  |  |  |
| starts | hoppscotch-backend |  |  | packages/hoppscotch-backend | nest, start, --watch | project | dichiarato | packages/hoppscotch-backend/package.json:21 | nest start --watch | Starts the back end for development and restarts it at every change. |  |  |  |  | `{"services": [{"name": "PostgreSQL", "at": "packages/hoppscotch-backend/src/prisma/prisma.service.ts:15"}], "env": [{"name": "DATABASE_URL", "at": "packages/hoppscotch-backend/src/prisma/prisma.service.ts:15"}, {"name": "DATA_ENCRYPTION_KEY", "at": "packages/hoppscotch-backend/src/utils.ts:344"}, {"name": "VITE_BASE_URL", "at": "packages/hoppscotch-backend/src/infra-config/helper.ts:131"}], "commands": [{"name": "prisma migrate deploy", "at": "docker-compose.yml:180"}]}` |  | not measured |  |  | 3170 | packages/hoppscotch-backend/src/main.ts:117 |  |  |  |  |  |  |  |  |  |  |
| starts | hoppscotch-backend |  |  | packages/hoppscotch-backend | node, dist/main | project | dichiarato | packages/hoppscotch-backend/package.json:23 | node dist/main | Starts the built back end. |  |  |  |  | `{"services": [{"name": "PostgreSQL", "at": "packages/hoppscotch-backend/src/prisma/prisma.service.ts:15"}], "env": [{"name": "DATABASE_URL", "at": "packages/hoppscotch-backend/src/prisma/prisma.service.ts:15"}, {"name": "DATA_ENCRYPTION_KEY", "at": "packages/hoppscotch-backend/src/utils.ts:344"}, {"name": "VITE_BASE_URL", "at": "packages/hoppscotch-backend/src/auth/auth.service.ts:105"}], "commands": [{"name": "nest build", "at": "packages/hoppscotch-backend/package.json:16"}]}` | The images start dist/src/main.js (packages/hoppscotch-backend/prod_run.mjs:85): whether a build puts the file in dist/ or in dist/src/ was not established. | not measured |  |  | 3170 | packages/hoppscotch-backend/src/main.ts:117 |  |  |  |  |  |  |  |  |  |  |
| starts | hoppscotch-backend |  |  | packages/hoppscotch-backend | pnpm, run, start:dev | project | dichiarato | packages/hoppscotch-backend/Dockerfile:26 | "start:dev" | The command of the dev target of the old image. |  |  |  |  | `{"env": [{"name": "DATABASE_URL", "at": "packages/hoppscotch-backend/src/prisma/prisma.service.ts:15"}, {"name": "DATA_ENCRYPTION_KEY", "at": "packages/hoppscotch-backend/src/utils.ts:344"}]}` |  | not measured |  |  | 3170 | packages/hoppscotch-backend/Dockerfile:28 |  |  |  |  |  |  |  |  |  |  |
| starts | hoppscotch-backend |  |  | packages/hoppscotch-backend | pnpm, run, start:prod | project | dichiarato | packages/hoppscotch-backend/Dockerfile:35 | "start:prod" | The command of the prod target of the old image, which the deprecated compose profile uses. |  |  |  |  | `{"env": [{"name": "DATABASE_URL", "at": "packages/hoppscotch-backend/src/prisma/prisma.service.ts:15"}, {"name": "DATA_ENCRYPTION_KEY", "at": "packages/hoppscotch-backend/src/utils.ts:344"}, {"name": "WHITELISTED_ORIGINS", "at": "packages/hoppscotch-backend/src/main.ts:85"}]}` | No line of this Dockerfile builds the back end before. | not measured |  |  | 3000 | docker-compose.yml:197 |  |  |  |  |  |  |  |  |  |  |
| starts | hoppscotch-backend |  |  | packages/hoppscotch-backend | node, prod_run.mjs | project | dichiarato | prod.Dockerfile:224 | "prod_run.mjs" | The command of the back end's image: starts Caddy and the built back end. |  |  |  |  | `{"services": [{"name": "PostgreSQL", "at": "docker-compose.yml:50"}], "env": [{"name": "DATABASE_URL", "at": "packages/hoppscotch-backend/src/prisma/prisma.service.ts:15"}, {"name": "DATA_ENCRYPTION_KEY", "at": "packages/hoppscotch-backend/src/utils.ts:344"}, {"name": "WHITELISTED_ORIGINS", "at": "packages/hoppscotch-backend/src/main.ts:85"}]}` |  | not measured |  |  | 3170 | prod.Dockerfile:226 |  |  |  |  |  |  |  |  |  |  |
| starts | hoppscotch-backend |  | packages/hoppscotch-backend/prod_run.mjs | packages/hoppscotch-backend | caddy, run, --config, /etc/caddy/backend.Caddyfile, --adapter, caddyfile | project | dichiarato | packages/hoppscotch-backend/prod_run.mjs:80 | /etc/caddy/backend.Caddyfile | Starts the proxy in front of the back end. |  |  |  |  |  |  | not measured |  |  | 3170 | packages/hoppscotch-backend/backend.Caddyfile:6 |  |  |  |  |  |  |  |  |  |  |
| starts | hoppscotch-backend |  | packages/hoppscotch-backend/prod_run.mjs | packages/hoppscotch-backend | node, /dist/backend/dist/src/main.js | project | dichiarato | packages/hoppscotch-backend/prod_run.mjs:85 | /dist/backend/dist/src/main.js | Starts the built back end in its image. |  |  |  |  | `{"env": [{"name": "DATABASE_URL", "at": "packages/hoppscotch-backend/src/prisma/prisma.service.ts:15"}, {"name": "DATA_ENCRYPTION_KEY", "at": "packages/hoppscotch-backend/src/utils.ts:344"}, {"name": "WHITELISTED_ORIGINS", "at": "packages/hoppscotch-backend/src/main.ts:85"}]}` |  | not measured |  |  | 8080 | prod.Dockerfile:216 |  |  |  |  |  |  |  |  |  |  |
| builds | hoppscotch-backend |  |  | packages/hoppscotch-backend | rimraf, dist | project | dichiarato | packages/hoppscotch-backend/package.json:15 | "prebuild": "rimraf dist" | Empties the output folder before the build. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | hoppscotch-backend |  |  | packages/hoppscotch-backend | nest, build | project | dichiarato | packages/hoppscotch-backend/package.json:16 | "build": "nest build" | Compiles the back end. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | hoppscotch-backend |  |  | packages/hoppscotch-backend | mkdir, -p, dist/mailer, &&, cp, -r, src/mailer/templates, dist/mailer/templates | project | dichiarato | packages/hoppscotch-backend/package.json:17 | cp -r src/mailer/templates dist/mailer/templates | Copies the e-mail templates beside the compiled code. |  |  |  |  |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | hoppscotch-backend |  |  | packages/hoppscotch-backend | pnpm, run, build | project | dichiarato | prod.Dockerfile:202 | RUN pnpm run build | Builds the back end in its image. |  |  |  | `[{"root": "packages/hoppscotch-backend", "argv": ["pnpm", "exec", "prisma", "generate"], "declared_in": "prod.Dockerfile:201"}]` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | hoppscotch-backend |  |  | packages/hoppscotch-backend | pnpm, --filter=hoppscotch-backend, deploy, /dist/backend, --prod, --legacy | project | dichiarato | prod.Dockerfile:203 | pnpm --filter=hoppscotch-backend deploy | Copies the built back end with its production dependencies to the folder the image starts from. |  |  |  | `[{"root": "packages/hoppscotch-backend", "argv": ["pnpm", "run", "build"], "declared_in": "prod.Dockerfile:202"}]` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | hoppscotch-backend |  |  | packages/hoppscotch-backend | cross-env, GQL_SCHEMA_EMIT_LOCATION='../../../../gql-gen/backend-schema.gql', GENERATE_GQL_SCHEMA=true, WHITELISTED_ORIGINS='', nest, start | project | dichiarato | packages/hoppscotch-backend/package.json:18 | GENERATE_GQL_SCHEMA=true | Starts the back end only to write the GraphQL schema file the front ends generate their documents from. |  |  |  |  |  |  | not measured | @hoppscotch/common, @hoppscotch/selfhost-web, hoppscotch-sh-admin | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | hoppscotch-backend |  |  | packages/hoppscotch-backend | cross-env, DATABASE_URL=$DATABASE_URL, prisma, generate, &&, pnpm, run, generate-gql-sdl | project | dichiarato | packages/hoppscotch-backend/package.json:26 | prisma generate && pnpm run generate-gql-sdl | The postinstall hook: generates the Prisma client, then writes the GraphQL schema. |  |  |  |  |  | The script writes a placeholder PostgreSQL URL with a password in front of prisma generate; replaced with $DATABASE_URL here. | not measured | hoppscotch-backend, @hoppscotch/common, @hoppscotch/selfhost-web, hoppscotch-sh-admin | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | hoppscotch-backend |  |  | packages/hoppscotch-backend | pnpm, exec, prisma, generate | project | dichiarato | prod.Dockerfile:201 | pnpm exec prisma generate | Generates the Prisma client. |  |  |  |  | `{"env": [{"name": "DATABASE_URL", "at": "packages/hoppscotch-backend/prisma.config.ts:10"}]}` |  | not measured |  |  |  |  |  |  | prod.Dockerfile:205, packages/hoppscotch-backend/Dockerfile:20 |  |  |  |  |  |  |  |
| prepares | hoppscotch-backend |  |  | . | pnpm, --filter, hoppscotch-backend, exec, prisma, generate | ci | dichiarato | .github/workflows/build-hoppscotch-desktop.yml:217 | pnpm --filter hoppscotch-backend exec prisma generate | Generates the Prisma client on Windows, where the install skips the lifecycle scripts. |  |  |  | `[{"root": ".", "argv": ["pnpm", "install", "-f", "--shamefully-hoist", "--ignore-scripts"], "declared_in": ".github/workflows/build-hoppscotch-desktop.yml:216"}]` | `{"env": [{"name": "DATABASE_URL", "at": "packages/hoppscotch-backend/prisma.config.ts:10"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | hoppscotch-backend |  |  | packages/hoppscotch-backend | sh, -c, pnpm exec prisma migrate deploy | project | dichiarato | docker-compose.yml:180 | pnpm exec prisma migrate deploy | Applies the pending migrations to the database, in a container of the back end's image. |  |  |  |  | `{"services": [{"name": "hoppscotch-db", "at": "docker-compose.yml:178"}], "env": [{"name": "DATABASE_URL", "at": "packages/hoppscotch-backend/prisma.config.ts:10"}], "files": [{"name": ".env", "at": "docker-compose.yml:176"}]}` |  | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | hoppscotch-backend |  |  | packages/hoppscotch-backend | pnpm, i, --filter, hoppscotch-backend | project | dichiarato | packages/hoppscotch-backend/Dockerfile:17 | pnpm i --filter hoppscotch-backend | Installs the back end in the old image. |  |  |  | `[{"root": ".", "argv": ["pnpm", "fetch"], "declared_in": "packages/hoppscotch-backend/Dockerfile:10"}]` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | @hoppscotch/cli |  |  | packages/hoppscotch-cli | pnpm, run, build, &&, vitest, run | project | dichiarato | packages/hoppscotch-cli/package.json:23 | pnpm run build && vitest run | Builds the CLI, then runs its unit tests and the tests that start the built hopp command. |  | vitest | integration |  | `{"tools": [{"name": "node >=22", "at": "packages/hoppscotch-cli/package.json:15"}], "services": [{"name": "public hosts (echo.hoppscotch.io, httpbin.org)", "at": "packages/hoppscotch-cli/src/__tests__/e2e/commands/test.spec.ts:786"}]}` | The tests with a real back end are skipped (describe.skip) and need four variables. | not measured |  | yes |  |  |  |  |  |  | packages/hoppscotch-cli/vitest.config.ts:4 |  |  |  |  |  |
| tests | @hoppscotch/cli |  |  | packages/hoppscotch-cli | pnpm, run, test | project | dichiarato | packages/hoppscotch-cli/package.json:25 | "do-test": "pnpm run test" | The do-test script the root test command calls. |  | vitest | integration |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @hoppscotch/cli |  |  | packages/hoppscotch-cli | pnpm, exec, tsup | project | dichiarato | packages/hoppscotch-cli/package.json:18 | "build": "pnpm exec tsup" | Bundles the CLI into dist. |  |  |  |  | `{"commands": [{"name": "pnpm install", "at": "packages/hoppscotch-cli/README.md:164"}]}` |  | not measured |  |  |  |  |  |  | packages/hoppscotch-cli/package.json:21 |  |  |  |  |  |  |  |
| builds | @hoppscotch/cli |  |  | packages/hoppscotch-cli | pnpm, exec, tsup, --watch | project | dichiarato | packages/hoppscotch-cli/package.json:19 | pnpm exec tsup --watch | Bundles the CLI again at every change. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | @hoppscotch/cli |  |  | packages/hoppscotch-cli | pnpm, exec, hopp | project | dichiarato | packages/hoppscotch-cli/README.md:218 | pnpm exec hopp | Runs the built CLI; the command that does the work is hopp test with a file or an id. |  |  |  | `[{"root": "packages/hoppscotch-cli", "argv": ["pnpm", "run", "build"], "declared_in": "packages/hoppscotch-cli/README.md:207"}]` |  | The README first links the package (packages/hoppscotch-cli/README.md:215). | not measured |  |  |  |  |  |  |  | yes | packages/hoppscotch-cli/package.json:9 |  |  |  |  |  |
| tests | @hoppscotch/common |  |  | packages/hoppscotch-common | vitest, --run | project | dichiarato | packages/hoppscotch-common/package.json:7 | "test": "vitest --run" | Runs the 94 spec files of the shared front end, on jsdom. |  | vitest | unit |  | `{"commands": [{"name": "gql-codegen", "at": "packages/hoppscotch-common/package.json:16"}]}` |  | not measured |  |  |  |  |  |  |  |  | packages/hoppscotch-common/vitest.config.mts:8 |  |  |  |  |  |
| tests | @hoppscotch/common |  |  | packages/hoppscotch-common | pnpm, run, test | project | dichiarato | packages/hoppscotch-common/package.json:18 | "do-test": "pnpm run test" | The do-test script the root test command calls. |  | vitest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | @hoppscotch/common |  |  | packages/hoppscotch-common | vitest | project | dichiarato | packages/hoppscotch-common/package.json:8 | "test:watch": "vitest" | Runs the tests again at every change. |  | vitest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  | yes |  |  |  |  |
| prepares | @hoppscotch/common |  |  | packages/hoppscotch-common | graphql-codegen, --require, dotenv/config, --config, gql-codegen.yml, dotenv_config_path="../../.env" | project | dichiarato | packages/hoppscotch-common/package.json:16 | "gql-codegen": "graphql-codegen | Generates the typed GraphQL documents from the back end's schema. |  |  |  |  | `{"commands": [{"name": "generate-gql-sdl of hoppscotch-backend", "at": "packages/hoppscotch-common/gql-codegen.yml:2"}], "files": [{"name": "gql-gen/*.gql", "at": "packages/hoppscotch-common/gql-codegen.yml:2"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @hoppscotch/common |  |  | packages/hoppscotch-common | pnpm, run, gql-codegen | project | dichiarato | packages/hoppscotch-common/package.json:17 | "postinstall": "pnpm run gql-codegen" | The postinstall hook: generates the typed documents. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @hoppscotch/common |  |  | packages/hoppscotch-common | graphql-codegen, --require, dotenv/config, --config, gql-codegen.yml, --watch, dotenv_config_path="../../.env" | project | dichiarato | packages/hoppscotch-common/package.json:10 | "dev:gql-codegen" | Generates the typed documents again at every change. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | @hoppscotch/common |  |  | packages/hoppscotch-common | pnpm, exec, npm-run-all, -p, -l, dev:* | project | dichiarato | packages/hoppscotch-common/package.json:6 | npm-run-all -p -l dev:* | Starts Vite and the code generator of the package together. |  |  |  |  |  | The package has no Vite configuration and no index.html: the web app is started from @hoppscotch/selfhost-web. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | @hoppscotch/common |  |  | packages/hoppscotch-common | vite | project | dichiarato | packages/hoppscotch-common/package.json:9 | "dev:vite": "vite" | Starts Vite in the package. |  |  |  |  |  | No Vite configuration and no index.html in the package. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | @hoppscotch/common |  |  | packages/hoppscotch-common | vite, preview | project | dichiarato | packages/hoppscotch-common/package.json:15 | vite preview | Serves a build of the package. |  |  |  |  |  | The package has no build script and no Vite configuration. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @hoppscotch/data |  |  | packages/hoppscotch-data | pnpm, run, build:code, &&, pnpm, run, build:decl | project | dichiarato | packages/hoppscotch-data/package.json:16 | "build": "pnpm run build:code | Builds the library and its type declarations; the prepare hook runs the same. |  |  |  |  |  |  | not measured |  | yes |  |  |  |  | packages/hoppscotch-data/package.json:17 |  |  |  |  |  |  |  |
| builds | @hoppscotch/data |  |  | packages/hoppscotch-data | vite, build | project | dichiarato | packages/hoppscotch-data/package.json:14 | "build:code": "vite build" | Bundles the library. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @hoppscotch/data |  |  | packages/hoppscotch-data | tsc, --project, tsconfig.decl.json | project | dichiarato | packages/hoppscotch-data/package.json:15 | tsc --project tsconfig.decl.json | Writes the type declarations. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @hoppscotch/data |  |  | packages/hoppscotch-data | vite, build, --watch | project | dichiarato | packages/hoppscotch-data/package.json:13 | vite build --watch | Bundles the library again at every change. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | @hoppscotch/js-sandbox |  |  | packages/hoppscotch-js-sandbox | vitest, run | project | dichiarato | packages/hoppscotch-js-sandbox/package.json:37 | "test": "vitest run" | Runs the 80 spec files of the script sandbox. |  | vitest | unit |  | `{"tools": [{"name": "node >=22", "at": "packages/hoppscotch-js-sandbox/package.json:32"}]}` |  | not measured |  |  |  |  |  |  |  |  | packages/hoppscotch-js-sandbox/vite.config.ts:21 |  |  |  |  |  |
| tests | @hoppscotch/js-sandbox |  |  | packages/hoppscotch-js-sandbox | pnpm, run, test | project | dichiarato | packages/hoppscotch-js-sandbox/package.json:46 | "do-test": "pnpm run test" | The do-test script the root test command calls. |  | vitest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @hoppscotch/js-sandbox |  |  | packages/hoppscotch-js-sandbox | vite, build, &&, tsc, --emitDeclarationOnly | project | dichiarato | packages/hoppscotch-js-sandbox/package.json:38 | vite build && tsc --emitDeclarationOnly | Bundles the sandbox and writes its type declarations. |  |  |  |  |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @hoppscotch/js-sandbox |  |  | packages/hoppscotch-js-sandbox | pnpm, run, build | project | dichiarato | packages/hoppscotch-js-sandbox/package.json:40 | "postinstall": "pnpm run build" | The postinstall hook: builds the sandbox; prepublish and do-build-prod run the same. |  |  |  |  |  |  | not measured |  |  |  |  |  |  | packages/hoppscotch-js-sandbox/package.json:41, packages/hoppscotch-js-sandbox/package.json:45 |  |  |  |  |  |  |  |
| builds | @hoppscotch/kernel |  |  | packages/hoppscotch-kernel | pnpm, run, build:code, &&, pnpm, run, build:decl | project | dichiarato | packages/hoppscotch-kernel/package.json:16 | "build": "pnpm run build:code | Builds the kernel and its type declarations; the prepare hook runs the same. |  |  |  |  |  |  | not measured |  | yes |  |  |  |  | packages/hoppscotch-kernel/package.json:17 |  |  |  |  |  |  |  |
| builds | @hoppscotch/kernel |  |  | packages/hoppscotch-kernel | vite, build | project | dichiarato | packages/hoppscotch-kernel/package.json:14 | "build:code": "vite build" | Bundles the kernel. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @hoppscotch/kernel |  |  | packages/hoppscotch-kernel | tsc, --project, tsconfig.decl.json | project | dichiarato | packages/hoppscotch-kernel/package.json:15 | tsc --project tsconfig.decl.json | Writes the type declarations. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @hoppscotch/kernel |  |  | packages/hoppscotch-kernel | vite, build, --watch | project | dichiarato | packages/hoppscotch-kernel/package.json:13 | vite build --watch | Bundles the kernel again at every change. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @hoppscotch/codemirror-lang-graphql |  |  | packages/codemirror-lang-graphql | rollup, -c, &&, tsc, --emitDeclarationOnly, --declaration | project | dichiarato | packages/codemirror-lang-graphql/package.json:8 | rollup -c && tsc --emitDeclarationOnly --declaration | The prepare hook: builds the grammar and its type declarations. |  |  |  |  |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | @hoppscotch/selfhost-web | Web app |  | packages/hoppscotch-selfhost-web | pnpm, exec, npm-run-all, -p, -l, dev:* | project | dichiarato | packages/hoppscotch-selfhost-web/package.json:9 | npm-run-all -p -l dev:* | Starts the development server of the web app and the code generator together. |  |  |  |  | `{"commands": [{"name": "pnpm install", "at": ".github/workflows/tests.yml:39"}], "files": [{"name": ".env", "at": "packages/hoppscotch-selfhost-web/vite.config.ts:25"}], "env": [{"name": "VITE_BACKEND_GQL_URL", "at": "packages/hoppscotch-common/src/helpers/backend/GQLClient.ts:31"}, {"name": "VITE_BACKEND_WS_URL", "at": "packages/hoppscotch-common/src/helpers/backend/GQLClient.ts:33"}, {"name": "VITE_BACKEND_API_URL", "at": "packages/hoppscotch-selfhost-web/src/platform/auth/web/index.ts:177"}]}` |  | not measured |  |  | 3000 | packages/hoppscotch-selfhost-web/vite.config.ts:33 | web |  |  |  |  |  |  |  |  |  |
| starts | @hoppscotch/selfhost-web | Web app |  | packages/hoppscotch-selfhost-web | vite | project | dichiarato | packages/hoppscotch-selfhost-web/package.json:7 | "dev:vite": "vite" | Starts the development server of the web app. |  |  |  |  | `{"env": [{"name": "VITE_BACKEND_GQL_URL", "at": ".env.example:34"}, {"name": "VITE_BACKEND_WS_URL", "at": ".env.example:35"}, {"name": "VITE_BACKEND_API_URL", "at": ".env.example:36"}], "files": [{"name": ".env", "at": "packages/hoppscotch-selfhost-web/vite.config.ts:25"}]}` |  | not measured |  |  | 3000 | packages/hoppscotch-selfhost-web/vite.config.ts:33 | web |  |  |  |  |  |  |  |  |  |
| starts | @hoppscotch/selfhost-web | Web app |  | packages/hoppscotch-selfhost-web | pnpm, run, dev | project | dichiarato | packages/hoppscotch-selfhost-web/package.json:17 | "do-dev": "pnpm run dev" | The do-dev script the root dev command calls. |  |  |  |  |  |  | not measured |  |  | 3000 | packages/hoppscotch-selfhost-web/vite.config.ts:33 | web |  |  |  |  |  |  |  |  |  |
| starts | @hoppscotch/selfhost-web | Web app |  | packages/hoppscotch-selfhost-web | vite, preview | project | dichiarato | packages/hoppscotch-selfhost-web/package.json:11 | vite preview | Serves the built web app. |  |  |  |  | `{"commands": [{"name": "build", "at": "packages/hoppscotch-selfhost-web/package.json:10"}]}` |  | not measured |  |  | 3000 | packages/hoppscotch-selfhost-web/vite.config.ts:36 | web |  |  |  |  |  |  |  |  |  |
| starts | @hoppscotch/selfhost-web | Web app |  | packages/hoppscotch-selfhost-web | /bin/sh, -c, [ -n "$HOPP_ALTERNATE_PORT" ] \|\| unset HOPP_ALTERNATE_PORT; node /site/prod_run.mjs && (webapp-server & caddy run --config /etc/caddy/selfhost-web.Caddyfile --adapter caddyfile) | project | dichiarato | prod.Dockerfile:267 | node /site/prod_run.mjs && (webapp-server & caddy run | The command of the web app's image: writes the VITE_ values into the static files, then starts the bundle server and Caddy. |  |  |  |  |  |  | not measured |  | yes |  |  | web | `[{"service": "web app", "port": 3000, "port_in": "prod.Dockerfile:270"}, {"service": "bundle server", "port": 3200, "port_in": "prod.Dockerfile:271"}]` |  |  |  |  |  |  |  |  |
| builds | @hoppscotch/selfhost-web |  |  | packages/hoppscotch-selfhost-web | node, --max_old_space_size=8192, ./node_modules/vite/bin/vite.js, build | project | dichiarato | packages/hoppscotch-selfhost-web/package.json:10 | --max_old_space_size=8192 | Builds the web app. |  |  |  |  | `{"commands": [{"name": "pnpm install", "at": ".github/workflows/build-hoppscotch-desktop.yml:122"}], "env": [{"name": "VITE_BASE_URL", "at": "packages/hoppscotch-selfhost-web/vite.config.ts:117"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @hoppscotch/selfhost-web |  |  | packages/hoppscotch-selfhost-web | pnpm, run, build | project | dichiarato | packages/hoppscotch-selfhost-web/package.json:16 | "generate": "pnpm run build" | Builds the web app, under the names generate and do-build-prod. |  |  |  |  |  |  | not measured |  |  |  |  |  |  | packages/hoppscotch-selfhost-web/package.json:18, packages/hoppscotch-selfhost-web/Dockerfile:12 |  |  |  |  |  |  |  |
| builds | @hoppscotch/selfhost-web |  |  | packages/hoppscotch-selfhost-web | pnpm, run, generate | project | dichiarato | prod.Dockerfile:232 | RUN pnpm run generate | Builds the web app for the images, with the VITE_ values left to the container's start. |  |  |  |  | `{"env": [{"name": "HOPP_ALLOW_RUNTIME_ENV", "at": "prod.Dockerfile:186"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @hoppscotch/selfhost-web |  |  | . | pnpm, --dir, ${{ env.WEB_PATH }}, generate | ci | dichiarato | .github/workflows/build-hoppscotch-desktop.yml:123 | generate | Builds the web app that is packed into the desktop app. |  |  |  | `[{"root": ".", "argv": ["pnpm", "install", "--dir", "${{ env.WEB_PATH }}"], "declared_in": ".github/workflows/build-hoppscotch-desktop.yml:122"}]` | `{"env": [{"name": "WEB_PATH", "at": ".github/workflows/build-hoppscotch-desktop.yml:52"}], "files": [{"name": ".env", "at": ".github/workflows/build-hoppscotch-desktop.yml:116"}], "tools": [{"name": "node 20", "at": ".github/workflows/build-hoppscotch-desktop.yml:67"}, {"name": "pnpm 10.18.3", "at": ".github/workflows/build-hoppscotch-desktop.yml:70"}]}` |  | not measured |  | yes |  |  |  |  | .github/workflows/build-hoppscotch-desktop.yml:223, .github/workflows/build-hoppscotch-desktop.yml:322, .github/workflows/build-hoppscotch-desktop.yml:419 |  |  |  |  |  |  |  |
| prepares | @hoppscotch/selfhost-web |  |  | . | pnpm, install, --dir, ${{ env.WEB_PATH }} | ci | dichiarato | .github/workflows/build-hoppscotch-desktop.yml:122 | pnpm install --dir ${{ env.WEB_PATH }} | Installs the dependencies from the web app's folder. |  |  |  |  | `{"env": [{"name": "WEB_PATH", "at": ".github/workflows/build-hoppscotch-desktop.yml:52"}]}` |  | not measured |  | yes |  |  |  |  | .github/workflows/build-hoppscotch-desktop.yml:222, .github/workflows/build-hoppscotch-desktop.yml:321, .github/workflows/build-hoppscotch-desktop.yml:418 |  |  |  |  |  |  |  |
| prepares | @hoppscotch/selfhost-web |  |  | . | pnpm, install, --force, --frozen-lockfile | project | dichiarato | packages/hoppscotch-selfhost-web/Dockerfile:9 | pnpm install --force --frozen-lockfile | Installs the workspace in the old image. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @hoppscotch/selfhost-web |  |  | packages/hoppscotch-selfhost-web | graphql-codegen, --require, dotenv/config, --config, gql-codegen.yml, dotenv_config_path="../../.env" | project | dichiarato | packages/hoppscotch-selfhost-web/package.json:22 | "gql-codegen": "graphql-codegen | Generates the typed GraphQL documents of the self-host app. |  |  |  |  | `{"commands": [{"name": "generate-gql-sdl of hoppscotch-backend", "at": "packages/hoppscotch-backend/package.json:18"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @hoppscotch/selfhost-web |  |  | packages/hoppscotch-selfhost-web | pnpm, run, gql-codegen | project | dichiarato | packages/hoppscotch-selfhost-web/package.json:23 | "postinstall": "pnpm run gql-codegen" | The postinstall hook: generates the typed documents. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @hoppscotch/selfhost-web |  |  | packages/hoppscotch-selfhost-web | graphql-codegen, --require, dotenv/config, --config, gql-codegen.yml, dotenv_config_path="../../.env", --watch | project | dichiarato | packages/hoppscotch-selfhost-web/package.json:8 | "dev:gql-codegen" | Generates the typed documents again at every change. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @hoppscotch/selfhost-web |  | prod.Dockerfile | . | node, /site/prod_run.mjs | project | dichiarato | prod.Dockerfile:267 | node /site/prod_run.mjs | Writes the VITE_ variables of the container into the built web app. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | @hoppscotch/selfhost-web | Web app | prod.Dockerfile | . | caddy, run, --config, /etc/caddy/selfhost-web.Caddyfile, --adapter, caddyfile | project | dichiarato | prod.Dockerfile:267 | caddy run --config /etc/caddy/selfhost-web.Caddyfile | Serves the built web app in its image. |  |  |  |  |  |  | not measured |  |  | 3000 | packages/hoppscotch-selfhost-web/selfhost-web.Caddyfile:6 | web |  |  |  |  |  |  |  |  |  |
| starts | hoppscotch-sh-admin | Admin dashboard |  | packages/hoppscotch-sh-admin | pnpm, exec, npm-run-all, -p, -l, dev:* | project | dichiarato | packages/hoppscotch-sh-admin/package.json:7 | npm-run-all -p -l dev:* | Starts the development server of the dashboard and the code generator together. |  |  |  |  | `{"commands": [{"name": "pnpm install", "at": ".github/workflows/tests.yml:39"}, {"name": "the back end", "at": "packages/hoppscotch-sh-admin/README.md:43"}], "files": [{"name": ".env", "at": "packages/hoppscotch-sh-admin/vite.config.ts:17"}], "env": [{"name": "VITE_BACKEND_GQL_URL", "at": "packages/hoppscotch-sh-admin/src/main.ts:39"}, {"name": "VITE_BACKEND_API_URL", "at": "packages/hoppscotch-sh-admin/src/helpers/axiosConfig.ts:17"}, {"name": "VITE_ADMIN_URL", "at": "packages/hoppscotch-sh-admin/src/helpers/auth.ts:191"}]}` |  | not measured |  |  | 3100 | packages/hoppscotch-sh-admin/vite.config.ts:19 | web |  |  |  |  |  |  |  |  |  |
| starts | hoppscotch-sh-admin | Admin dashboard |  | packages/hoppscotch-sh-admin | vite | project | dichiarato | packages/hoppscotch-sh-admin/package.json:8 | "dev:vite": "vite" | Starts the development server of the dashboard. |  |  |  |  | `{"env": [{"name": "VITE_BACKEND_GQL_URL", "at": ".env.example:34"}, {"name": "VITE_BACKEND_API_URL", "at": ".env.example:36"}, {"name": "VITE_ADMIN_URL", "at": ".env.example:31"}]}` |  | not measured |  |  | 3100 | packages/hoppscotch-sh-admin/vite.config.ts:19 | web |  |  |  |  |  |  |  |  |  |
| starts | hoppscotch-sh-admin | Admin dashboard |  | packages/hoppscotch-sh-admin | vite, preview | project | dichiarato | packages/hoppscotch-sh-admin/package.json:13 | vite preview | Serves the built dashboard. |  |  |  |  | `{"commands": [{"name": "vite build", "at": "packages/hoppscotch-sh-admin/package.json:12"}]}` |  | not measured |  |  |  |  | web |  |  |  |  |  |  |  |  |  |
| starts | hoppscotch-sh-admin | Admin dashboard |  | packages/hoppscotch-sh-admin | node, /site/prod_run.mjs | project | dichiarato | prod.Dockerfile:305 | "/site/prod_run.mjs" | The command of the dashboard's image: writes the VITE_ values into the static files and starts Caddy. |  |  |  |  |  |  | not measured |  |  | 3100 | prod.Dockerfile:308 | web |  |  |  |  |  |  |  |  |  |
| prepares | hoppscotch-sh-admin |  | packages/hoppscotch-sh-admin/prod_run.mjs | packages/hoppscotch-sh-admin | import-meta-env, -x, buildEnvPath, -e, buildEnvPath, -p, /site/**/* | project | dichiarato | packages/hoppscotch-sh-admin/prod_run.mjs:95 | execFileSync('import-meta-env' | Writes the VITE_ variables of the container into the built dashboard. |  |  |  |  |  | buildEnvPath is a variable of the script, not a word; packages/hoppscotch-selfhost-web/prod_run.mjs:66 does the same for the web app. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @hoppscotch/selfhost-web |  | packages/hoppscotch-selfhost-web/prod_run.mjs | packages/hoppscotch-selfhost-web | import-meta-env, -x, buildEnvPath, -e, buildEnvPath, -p, /site/**/* | project | dichiarato | packages/hoppscotch-selfhost-web/prod_run.mjs:66 | execFileSync("import-meta-env" | Writes the VITE_ variables of the container into the built web app. |  |  |  |  |  | buildEnvPath is a variable of the script, not a word. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | hoppscotch-sh-admin | Admin dashboard | packages/hoppscotch-sh-admin/prod_run.mjs | packages/hoppscotch-sh-admin | caddy, run, --config, `/etc/caddy/${caddyFileName}`, --adapter, caddyfile | project | dichiarato | packages/hoppscotch-sh-admin/prod_run.mjs:106 | `/etc/caddy/${caddyFileName}` | Serves the built dashboard in its image. |  |  |  |  |  |  | not measured |  |  | 3100 | packages/hoppscotch-sh-admin/sh-admin-multiport-setup.Caddyfile:6 | web |  |  |  |  |  |  |  |  |  |
| builds | hoppscotch-sh-admin |  |  | packages/hoppscotch-sh-admin | vite, build | project | dichiarato | packages/hoppscotch-sh-admin/package.json:12 | "build": "vite build" | Builds the dashboard. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | hoppscotch-sh-admin |  |  | packages/hoppscotch-sh-admin | pnpm, run, build, --outDir, dist-multiport-setup | project | dichiarato | prod.Dockerfile:278 | --outDir dist-multiport-setup | Builds the dashboard for the images that give it a port of its own. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | hoppscotch-sh-admin |  |  | packages/hoppscotch-sh-admin | pnpm, run, build, --outDir, dist-subpath-access, --base, /admin/ | project | dichiarato | prod.Dockerfile:279 | --outDir dist-subpath-access | Builds the dashboard for the images that serve it under /admin. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | hoppscotch-sh-admin |  |  | packages/hoppscotch-sh-admin | pnpm, run, build | project | dichiarato | packages/hoppscotch-sh-admin/Dockerfile:12 | RUN pnpm run build | Builds the dashboard in the old image. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | hoppscotch-sh-admin |  |  | . | pnpm, install, --force, --frozen-lockfile | project | dichiarato | packages/hoppscotch-sh-admin/Dockerfile:9 | pnpm install --force --frozen-lockfile | Installs the workspace in the old image. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | hoppscotch-sh-admin |  |  | packages/hoppscotch-sh-admin | graphql-codegen, --require, dotenv/config, --config, gql-codegen.yml, dotenv_config_path="../../.env" | project | dichiarato | packages/hoppscotch-sh-admin/package.json:10 | "gql-codegen": "graphql-codegen | Generates the typed GraphQL documents of the dashboard. |  |  |  |  | `{"commands": [{"name": "generate-gql-sdl of hoppscotch-backend", "at": "packages/hoppscotch-sh-admin/gql-codegen.yml:2"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | hoppscotch-sh-admin |  |  | packages/hoppscotch-sh-admin | pnpm, run, gql-codegen | project | dichiarato | packages/hoppscotch-sh-admin/package.json:11 | "postinstall": "pnpm run gql-codegen" | The postinstall hook: generates the typed documents. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | hoppscotch-sh-admin |  |  | packages/hoppscotch-sh-admin | graphql-codegen, --require, dotenv/config, --config, gql-codegen.yml, --watch, dotenv_config_path="../../.env" | project | dichiarato | packages/hoppscotch-sh-admin/package.json:9 | "dev:gql-codegen" | Generates the typed documents again at every change. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | hoppscotch-desktop@packages/hoppscotch-desktop |  |  | packages/hoppscotch-desktop | vitest, --run | project | dichiarato | packages/hoppscotch-desktop/package.json:10 | "test": "vitest --run" | Runs the two spec files of the launcher page, on jsdom. |  | vitest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  | packages/hoppscotch-desktop/vitest.config.mts:5 |  | packages/hoppscotch-desktop |  |  |  |
| tests | hoppscotch-desktop@packages/hoppscotch-desktop |  |  | packages/hoppscotch-desktop | pnpm, run, test | project | dichiarato | packages/hoppscotch-desktop/package.json:25 | "do-test": "pnpm run test" | The do-test script the root test command calls. |  | vitest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  | packages/hoppscotch-desktop |  |  |  |
| tests | hoppscotch-desktop@packages/hoppscotch-desktop |  |  | packages/hoppscotch-desktop | vitest | project | dichiarato | packages/hoppscotch-desktop/package.json:11 | "test:watch": "vitest" | Runs the tests again at every change. |  | vitest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  | yes | packages/hoppscotch-desktop |  |  |  |
| starts | hoppscotch-desktop@packages/hoppscotch-desktop | Desktop app |  | packages/hoppscotch-desktop | pnpm, tauri, dev | project | dichiarato | packages/hoppscotch-desktop/package.json:21 | "dev:full": "pnpm tauri dev" | Compiles and starts the desktop app on the development server of its page. |  |  |  | `[{"root": "packages/hoppscotch-desktop", "argv": ["pnpm", "run", "prepare-web"], "declared_in": "packages/hoppscotch-desktop/package.json:20"}]` | `{"files": [{"name": "bundle.zip and manifest.json", "at": "packages/hoppscotch-desktop/package.json:20"}], "tools": [{"name": "rust", "at": ".github/workflows/build-hoppscotch-desktop.yml:71"}, {"name": "WebKitGTK and the system libraries (Linux)", "at": ".github/workflows/build-hoppscotch-desktop.yml:95"}]}` |  | not measured |  |  | 1420 | packages/hoppscotch-desktop/src-tauri/tauri.conf.json:8 | webview |  |  |  |  |  | packages/hoppscotch-desktop |  |  |  |
| starts | hoppscotch-desktop@packages/hoppscotch-desktop | Desktop app |  | packages/hoppscotch-desktop | pnpm, tauri, dev, --, --no-default-features, --features, portable | project | dichiarato | packages/hoppscotch-desktop/package.json:23 | pnpm tauri dev -- --no-default-features --features portable | The same for the portable edition. |  |  |  |  |  |  | not measured |  |  | 1420 | packages/hoppscotch-desktop/src-tauri/tauri.conf.json:8 | webview |  |  |  |  |  | packages/hoppscotch-desktop |  |  |  |
| starts | hoppscotch-desktop@packages/hoppscotch-desktop | Launcher screen |  | packages/hoppscotch-desktop | vite | project | dichiarato | packages/hoppscotch-desktop/package.json:7 | "dev": "vite" | Starts the development server of the launcher page alone. |  |  |  |  |  | The page calls Tauri commands, which a browser does not have. | not measured |  |  | 1420 | packages/hoppscotch-desktop/vite.config.ts:67 | web |  |  |  |  |  | packages/hoppscotch-desktop |  |  |  |
| starts | hoppscotch-desktop@packages/hoppscotch-desktop | Launcher screen | packages/hoppscotch-desktop/src-tauri/tauri.conf.json | packages/hoppscotch-desktop | pnpm, dev | project | dichiarato | packages/hoppscotch-desktop/src-tauri/tauri.conf.json:7 | "beforeDevCommand": "pnpm dev" | The page's server, which tauri dev starts first. |  |  |  |  |  |  | not measured |  |  | 1420 | packages/hoppscotch-desktop/src-tauri/tauri.conf.json:8 | web |  |  |  |  |  | packages/hoppscotch-desktop |  |  |  |
| starts | hoppscotch-desktop@packages/hoppscotch-desktop | Launcher screen |  | packages/hoppscotch-desktop | vite, preview | project | dichiarato | packages/hoppscotch-desktop/package.json:9 | vite preview | Serves the built launcher page. |  |  |  |  |  |  | not measured |  |  |  |  | web |  |  |  |  |  | packages/hoppscotch-desktop |  |  |  |
| builds | hoppscotch-desktop@packages/hoppscotch-desktop |  |  | packages/hoppscotch-desktop | vue-tsc, --noEmit, &&, vite, build | project | dichiarato | packages/hoppscotch-desktop/package.json:8 | vue-tsc --noEmit && vite build | Checks the types and builds the launcher page. |  |  |  |  |  |  | not measured |  | yes |  |  |  |  |  |  |  |  | packages/hoppscotch-desktop |  |  |  |
| builds | hoppscotch-desktop@packages/hoppscotch-desktop |  | packages/hoppscotch-desktop/src-tauri/tauri.conf.json | packages/hoppscotch-desktop | pnpm, build | project | dichiarato | packages/hoppscotch-desktop/src-tauri/tauri.conf.json:9 | "beforeBuildCommand": "pnpm build" | The page's build, which tauri build runs first. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  | packages/hoppscotch-desktop |  |  |  |
| builds | hoppscotch-desktop@packages/hoppscotch-desktop |  |  | packages/hoppscotch-desktop | pnpm, tauri, build | project | dichiarato | packages/hoppscotch-desktop/package.json:22 | "build:full": "pnpm tauri build" | Builds the installers of the desktop app. |  |  |  | `[{"root": "packages/hoppscotch-desktop", "argv": ["pnpm", "run", "prepare-web"], "declared_in": "packages/hoppscotch-desktop/package.json:20"}]` |  |  | not measured |  |  |  |  |  |  |  |  |  |  | packages/hoppscotch-desktop |  |  |  |
| builds | hoppscotch-desktop@packages/hoppscotch-desktop |  |  | packages/hoppscotch-desktop | pnpm, tauri, build, --, --no-default-features, --features, portable | project | dichiarato | packages/hoppscotch-desktop/package.json:24 | pnpm tauri build -- --no-default-features --features portable | Builds the portable edition. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  | packages/hoppscotch-desktop |  |  |  |
| prepares | hoppscotch-desktop@packages/hoppscotch-desktop |  |  | packages/hoppscotch-desktop | (cd, ../hoppscotch-selfhost-web, &&, pnpm, install, &&, pnpm, generate), &&, (cd, crates/webapp-bundler, &&, cargo, build, --release, &&, cd, target/release, &&, ./webapp-bundler, --input, ../../../../../hoppscotch-selfhost-web/dist, --output, ../../../../bundle.zip, --manifest, ../../../../manifest.json) | project | dichiarato | packages/hoppscotch-desktop/package.json:20 | "prepare-web" | Builds the web app and packs it into the bundle and manifest the desktop app embeds. |  |  |  |  | `{"tools": [{"name": "cargo", "at": "packages/hoppscotch-desktop/package.json:20"}]}` |  | not measured | hoppscotch-desktop@packages/hoppscotch-desktop, @hoppscotch/selfhost-web, webapp-bundler | yes |  |  |  |  |  |  |  |  | packages/hoppscotch-desktop |  |  |  |
| prepares | hoppscotch-desktop@packages/hoppscotch-desktop |  |  | . | pnpm, install, --dir, ${{ env.DESKTOP_PATH }} | ci | dichiarato | .github/workflows/build-hoppscotch-desktop.yml:119 | pnpm install --dir ${{ env.DESKTOP_PATH }} | Installs the dependencies from the desktop app's folder. |  |  |  |  | `{"env": [{"name": "DESKTOP_PATH", "at": ".github/workflows/build-hoppscotch-desktop.yml:53"}], "files": [{"name": ".env", "at": ".github/workflows/build-hoppscotch-desktop.yml:116"}]}` |  | not measured |  | yes |  |  |  |  | .github/workflows/build-hoppscotch-desktop.yml:318, .github/workflows/build-hoppscotch-desktop.yml:415 |  |  |  | packages/hoppscotch-desktop |  |  |  |
| prepares | hoppscotch-app |  |  | . | pnpm, install, -f, --shamefully-hoist, --ignore-scripts | ci | dichiarato | .github/workflows/build-hoppscotch-desktop.yml:216 | pnpm install -f --shamefully-hoist --ignore-scripts | Installs the workspace on Windows without the lifecycle scripts. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | hoppscotch-desktop@packages/hoppscotch-desktop |  |  | . | pnpm, install, -f, --shamefully-hoist, --dir, ${{ env.DESKTOP_PATH }} | ci | dichiarato | .github/workflows/build-hoppscotch-desktop.yml:218 | pnpm install -f --shamefully-hoist --dir | Installs the dependencies from the desktop app's folder, on Windows. |  |  |  | `[{"root": ".", "argv": ["pnpm", "install", "-f", "--shamefully-hoist", "--ignore-scripts"], "declared_in": ".github/workflows/build-hoppscotch-desktop.yml:216"}, {"root": ".", "argv": ["pnpm", "--filter", "hoppscotch-backend", "exec", "prisma", "generate"], "declared_in": ".github/workflows/build-hoppscotch-desktop.yml:217"}]` | `{"env": [{"name": "DESKTOP_PATH", "at": ".github/workflows/build-hoppscotch-desktop.yml:53"}]}` |  | not measured |  | yes |  |  |  |  |  |  |  |  | packages/hoppscotch-desktop |  |  |  |
| builds | hoppscotch-desktop@packages/hoppscotch-desktop |  |  | . | pnpm, --dir, ${{ env.DESKTOP_PATH }}, tauri, build, --verbose, -b, appimage, -b, updater | ci | dichiarato | .github/workflows/build-hoppscotch-desktop.yml:137 | tauri build --verbose -b appimage -b updater | Builds the Linux AppImage and its update archive. |  |  |  | `[{"root": ".", "argv": ["pnpm", "--dir", "${{ env.WEB_PATH }}", "generate"], "declared_in": ".github/workflows/build-hoppscotch-desktop.yml:123"}, {"root": ".", "argv": ["cargo", "build", "--release", "--manifest-path", "${{ env.BUNDLER_PATH }}/Cargo.toml"], "declared_in": ".github/workflows/build-hoppscotch-desktop.yml:126"}, {"root": ".", "argv": ["${{ env.BUNDLER_PATH }}/target/release/webapp-bundler", "--input", "${{ env.WEB_PATH }}/dist", "--output", "${{ env.DESKTOP_PATH }}/bundle.zip", "--manifest", "${{ env.DESKTOP_PATH }}/manifest.json"], "declared_in": ".github/workflows/build-hoppscotch-desktop.yml:127"}]` | `{"env": [{"name": "TAURI_SIGNING_PRIVATE_KEY", "at": ".github/workflows/build-hoppscotch-desktop.yml:134"}, {"name": "TAURI_SIGNING_PRIVATE_KEY_PASSWORD", "at": ".github/workflows/build-hoppscotch-desktop.yml:135"}, {"name": "GITHUB_TOKEN", "at": ".github/workflows/build-hoppscotch-desktop.yml:133"}, {"name": "RUST_LOG", "at": ".github/workflows/build-hoppscotch-desktop.yml:136"}, {"name": "DESKTOP_PATH", "at": ".github/workflows/build-hoppscotch-desktop.yml:53"}], "tools": [{"name": "rust nightly", "at": ".github/workflows/build-hoppscotch-desktop.yml:73"}, {"name": "tauri-cli 2.2.0", "at": ".github/workflows/build-hoppscotch-desktop.yml:77"}, {"name": "WebKitGTK and the system libraries", "at": ".github/workflows/build-hoppscotch-desktop.yml:95"}]}` |  | not measured |  | yes |  |  |  |  |  |  |  |  | packages/hoppscotch-desktop |  |  |  |
| builds | hoppscotch-desktop@packages/hoppscotch-desktop |  |  | . | pnpm, --dir, ${{ env.DESKTOP_PATH }}, tauri, build, --verbose, -b, deb, -b, updater | ci | dichiarato | .github/workflows/build-hoppscotch-desktop.yml:144 | tauri build --verbose -b deb -b updater | Builds the Linux deb package. |  |  |  |  | `{"env": [{"name": "TAURI_SIGNING_PRIVATE_KEY", "at": ".github/workflows/build-hoppscotch-desktop.yml:141"}, {"name": "TAURI_SIGNING_PRIVATE_KEY_PASSWORD", "at": ".github/workflows/build-hoppscotch-desktop.yml:142"}, {"name": "GITHUB_TOKEN", "at": ".github/workflows/build-hoppscotch-desktop.yml:140"}]}` |  | not measured |  | yes |  |  |  |  |  |  |  |  | packages/hoppscotch-desktop |  |  |  |
| builds | hoppscotch-desktop@packages/hoppscotch-desktop |  |  | . | pnpm, --dir, ${{ env.DESKTOP_PATH }}, tauri, build, --verbose, -b, msi, -b, updater | ci | dichiarato | .github/workflows/build-hoppscotch-desktop.yml:243 | tauri build --verbose -b msi -b updater | Builds the Windows installer, signed on Azure unless signing is turned off. |  |  |  |  | `{"env": [{"name": "TAURI_SIGNING_PRIVATE_KEY", "at": ".github/workflows/build-hoppscotch-desktop.yml:237"}, {"name": "TAURI_SIGNING_PRIVATE_KEY_PASSWORD", "at": ".github/workflows/build-hoppscotch-desktop.yml:238"}, {"name": "AZURE_TENANT_ID", "at": ".github/workflows/build-hoppscotch-desktop.yml:239"}, {"name": "AZURE_CLIENT_ID", "at": ".github/workflows/build-hoppscotch-desktop.yml:240"}, {"name": "AZURE_CLIENT_SECRET", "at": ".github/workflows/build-hoppscotch-desktop.yml:241"}, {"name": "PERL", "at": ".github/workflows/build-hoppscotch-desktop.yml:169"}, {"name": "OPENSSL_SRC_PERL", "at": ".github/workflows/build-hoppscotch-desktop.yml:170"}], "tools": [{"name": "trusted-signing-cli 0.8.0", "at": ".github/workflows/build-hoppscotch-desktop.yml:186"}]}` |  | not measured |  | yes |  |  |  |  | .github/workflows/build-hoppscotch-desktop.yml:252 |  |  |  | packages/hoppscotch-desktop |  |  |  |
| builds | hoppscotch-desktop@packages/hoppscotch-desktop |  |  | . | pnpm, --dir, ${{ env.DESKTOP_PATH }}, tauri, build, --verbose, --target, x86_64-apple-darwin | ci | dichiarato | .github/workflows/build-hoppscotch-desktop.yml:341 | tauri build --verbose --target x86_64-apple-darwin | Builds the app for Intel Macs, signed by Apple unless signing is turned off. |  |  |  | `[{"root": ".", "argv": ["rustup", "target", "add", "x86_64-apple-darwin"], "declared_in": ".github/workflows/build-hoppscotch-desktop.yml:285"}]` | `{"env": [{"name": "TAURI_SIGNING_PRIVATE_KEY", "at": ".github/workflows/build-hoppscotch-desktop.yml:334"}, {"name": "TAURI_SIGNING_PRIVATE_KEY_PASSWORD", "at": ".github/workflows/build-hoppscotch-desktop.yml:335"}, {"name": "APPLE_ID", "at": ".github/workflows/build-hoppscotch-desktop.yml:336"}, {"name": "APPLE_PASSWORD", "at": ".github/workflows/build-hoppscotch-desktop.yml:337"}, {"name": "APPLE_TEAM_ID", "at": ".github/workflows/build-hoppscotch-desktop.yml:338"}, {"name": "APPLE_SIGNING_IDENTITY", "at": ".github/workflows/build-hoppscotch-desktop.yml:339"}]}` |  | not measured |  | yes |  |  |  |  | .github/workflows/build-hoppscotch-desktop.yml:349 |  |  |  | packages/hoppscotch-desktop |  |  |  |
| builds | hoppscotch-desktop@packages/hoppscotch-desktop |  |  | . | pnpm, --dir, ${{ env.DESKTOP_PATH }}, tauri, build, --verbose, --target, aarch64-apple-darwin | ci | dichiarato | .github/workflows/build-hoppscotch-desktop.yml:438 | tauri build --verbose --target aarch64-apple-darwin | Builds the app for Apple Silicon Macs, signed by Apple unless signing is turned off. |  |  |  | `[{"root": ".", "argv": ["rustup", "target", "add", "aarch64-apple-darwin"], "declared_in": ".github/workflows/build-hoppscotch-desktop.yml:382"}]` | `{"env": [{"name": "TAURI_SIGNING_PRIVATE_KEY", "at": ".github/workflows/build-hoppscotch-desktop.yml:431"}, {"name": "TAURI_SIGNING_PRIVATE_KEY_PASSWORD", "at": ".github/workflows/build-hoppscotch-desktop.yml:432"}, {"name": "APPLE_ID", "at": ".github/workflows/build-hoppscotch-desktop.yml:433"}, {"name": "APPLE_PASSWORD", "at": ".github/workflows/build-hoppscotch-desktop.yml:434"}, {"name": "APPLE_TEAM_ID", "at": ".github/workflows/build-hoppscotch-desktop.yml:435"}, {"name": "APPLE_SIGNING_IDENTITY", "at": ".github/workflows/build-hoppscotch-desktop.yml:436"}]}` |  | not measured |  | yes |  |  |  |  | .github/workflows/build-hoppscotch-desktop.yml:446 |  |  |  | packages/hoppscotch-desktop |  |  |  |
| tests | hoppscotch-desktop@packages/hoppscotch-desktop/src-tauri |  |  | packages/hoppscotch-desktop/src-tauri | cargo, test | convention | dichiarato | packages/hoppscotch-desktop/src-tauri/Cargo.toml:2 | name = "hoppscotch-desktop" | Runs the inline tests of seven source files. |  | cargo test | unit |  |  | No workflow or script runs them. | not measured |  |  |  |  |  |  |  |  |  |  | packages/hoppscotch-desktop/src-tauri | packages/hoppscotch-desktop/src-tauri/src/server.rs:139 |  |  |
| starts | hoppscotch-desktop@packages/hoppscotch-desktop/src-tauri | Desktop app |  | packages/hoppscotch-desktop/src-tauri | cargo, tauri, dev | convention | dichiarato | packages/hoppscotch-desktop/src-tauri/tauri.conf.json:7 | beforeDevCommand | The Tauri CLI's own command for the crate; the project declares the same through pnpm (dev:full of the npm module). |  |  |  |  | `{"tools": [{"name": "cargo-tauri", "at": "devenv.nix:37"}]}` |  | not measured |  |  | 1420 | packages/hoppscotch-desktop/src-tauri/tauri.conf.json:8 | webview |  |  |  |  |  | packages/hoppscotch-desktop/src-tauri |  |  |  |
| starts | hoppscotch-agent@packages/hoppscotch-agent | Agent |  | packages/hoppscotch-agent | pnpm, tauri, dev | project | dichiarato | packages/hoppscotch-agent/README.md:174 | pnpm tauri dev | Compiles and starts the Agent on the development server of its page. |  |  |  | `[{"root": "packages/hoppscotch-agent", "argv": ["pnpm", "install"], "declared_in": "packages/hoppscotch-agent/README.md:171"}]` | `{"tools": [{"name": "rust", "at": "packages/hoppscotch-agent/README.md:160"}]}` |  | not measured |  |  |  |  | webview | `[{"service": "page", "port": 1420, "port_in": "packages/hoppscotch-agent/src-tauri/tauri.conf.json:8"}, {"service": "local API", "port": 9119, "port_in": "packages/hoppscotch-agent/src-tauri/src/server.rs:22"}]` |  | yes | packages/hoppscotch-agent/src-tauri/tauri.conf.json:7 |  | packages/hoppscotch-agent |  |  |  |
| starts | hoppscotch-agent@packages/hoppscotch-agent | Agent |  | packages/hoppscotch-agent | vite | project | dichiarato | packages/hoppscotch-agent/package.json:7 | "dev": "vite" | Starts the development server of the Agent's page alone. |  |  |  |  |  | The page calls Tauri commands, which a browser does not have. | not measured |  |  | 1420 | packages/hoppscotch-agent/vite.config.ts:44 | web |  |  |  |  |  | packages/hoppscotch-agent |  |  |  |
| starts | hoppscotch-agent@packages/hoppscotch-agent | Agent | packages/hoppscotch-agent/src-tauri/tauri.conf.json | packages/hoppscotch-agent | pnpm, dev | project | dichiarato | packages/hoppscotch-agent/src-tauri/tauri.conf.json:7 | "beforeDevCommand": "pnpm dev" | The page's server, which tauri dev starts first. |  |  |  |  |  |  | not measured |  |  | 1420 | packages/hoppscotch-agent/src-tauri/tauri.conf.json:8 | web |  |  |  |  |  | packages/hoppscotch-agent |  |  |  |
| starts | hoppscotch-agent@packages/hoppscotch-agent | Agent |  | packages/hoppscotch-agent | vite, preview | project | dichiarato | packages/hoppscotch-agent/package.json:9 | vite preview | Serves the built page of the Agent. |  |  |  |  |  |  | not measured |  |  |  |  | web |  |  |  |  |  | packages/hoppscotch-agent |  |  |  |
| builds | hoppscotch-agent@packages/hoppscotch-agent |  |  | packages/hoppscotch-agent | vue-tsc, --noEmit, &&, vite, build | project | dichiarato | packages/hoppscotch-agent/package.json:8 | vue-tsc --noEmit && vite build | Checks the types and builds the Agent's page. |  |  |  |  |  |  | not measured |  | yes |  |  |  |  |  |  |  |  | packages/hoppscotch-agent |  |  |  |
| builds | hoppscotch-agent@packages/hoppscotch-agent |  | packages/hoppscotch-agent/src-tauri/tauri.conf.json | packages/hoppscotch-agent | pnpm, build | project | dichiarato | packages/hoppscotch-agent/src-tauri/tauri.conf.json:9 | "beforeBuildCommand": "pnpm build" | The page's build, which tauri build runs first. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  | packages/hoppscotch-agent |  |  |  |
| builds | hoppscotch-agent@packages/hoppscotch-agent |  |  | packages/hoppscotch-agent | pnpm, tauri, build | project | dichiarato | packages/hoppscotch-agent/README.md:181 | pnpm tauri build | Builds the installers of the Agent. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  | yes | packages/hoppscotch-agent/src-tauri/tauri.conf.json:9 |  | packages/hoppscotch-agent |  |  |  |
| builds | hoppscotch-agent@packages/hoppscotch-agent |  |  | packages/hoppscotch-agent | pnpm, tauri, build, --config, src-tauri/tauri.portable.conf.json | project | dichiarato | packages/hoppscotch-agent/README.md:184 | pnpm tauri build --config src-tauri/tauri.portable.conf.json | Builds the portable edition of the Agent, as the documentation writes it. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  | yes | packages/hoppscotch-agent/src-tauri/tauri.portable.conf.json:1 |  | packages/hoppscotch-agent |  |  |  |
| prepares | hoppscotch-agent@packages/hoppscotch-agent |  |  | packages/hoppscotch-agent | pnpm, install, --filter, hoppscotch-agent | ci | dichiarato | .github/workflows/build-hoppscotch-agent.yml:107 | pnpm install --filter hoppscotch-agent | Installs the Agent's dependencies. |  |  |  |  | `{"tools": [{"name": "node 20", "at": ".github/workflows/build-hoppscotch-agent.yml:67"}, {"name": "pnpm 10.15.0", "at": ".github/workflows/build-hoppscotch-agent.yml:71"}]}` |  | not measured |  |  |  |  |  |  | .github/workflows/build-hoppscotch-agent.yml:207, .github/workflows/build-hoppscotch-agent.yml:314, .github/workflows/build-hoppscotch-agent.yml:406, .github/workflows/build-hoppscotch-agent.yml:490, .github/workflows/build-hoppscotch-agent.yml:579 |  |  |  | packages/hoppscotch-agent |  |  |  |
| builds | hoppscotch-agent@packages/hoppscotch-agent |  |  | packages/hoppscotch-agent | pnpm, tauri, build, --verbose, --target, x86_64-apple-darwin | ci | dichiarato | .github/workflows/build-hoppscotch-agent.yml:121 | pnpm tauri build --verbose --target x86_64-apple-darwin | Builds the Agent for Intel Macs. |  |  |  | `[{"root": ".", "argv": ["rustup", "target", "add", "x86_64-apple-darwin"], "declared_in": ".github/workflows/build-hoppscotch-agent.yml:79"}, {"root": "packages/hoppscotch-agent", "argv": ["pnpm", "install", "--filter", "hoppscotch-agent"], "declared_in": ".github/workflows/build-hoppscotch-agent.yml:107"}]` | `{"env": [{"name": "TAURI_SIGNING_PRIVATE_KEY", "at": ".github/workflows/build-hoppscotch-agent.yml:112"}, {"name": "TAURI_SIGNING_PRIVATE_KEY_PASSWORD", "at": ".github/workflows/build-hoppscotch-agent.yml:113"}, {"name": "APPLE_ID", "at": ".github/workflows/build-hoppscotch-agent.yml:114"}, {"name": "APPLE_PASSWORD", "at": ".github/workflows/build-hoppscotch-agent.yml:115"}, {"name": "APPLE_TEAM_ID", "at": ".github/workflows/build-hoppscotch-agent.yml:116"}, {"name": "APPLE_SIGNING_IDENTITY", "at": ".github/workflows/build-hoppscotch-agent.yml:117"}], "tools": [{"name": "rust stable", "at": ".github/workflows/build-hoppscotch-agent.yml:75"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  | packages/hoppscotch-agent |  |  |  |
| builds | hoppscotch-agent@packages/hoppscotch-agent |  |  | packages/hoppscotch-agent | pnpm, tauri, build, --verbose, --target, aarch64-apple-darwin | ci | dichiarato | .github/workflows/build-hoppscotch-agent.yml:221 | pnpm tauri build --verbose --target aarch64-apple-darwin | Builds the Agent for Apple Silicon Macs. |  |  |  | `[{"root": ".", "argv": ["rustup", "target", "add", "aarch64-apple-darwin"], "declared_in": ".github/workflows/build-hoppscotch-agent.yml:179"}, {"root": "packages/hoppscotch-agent", "argv": ["pnpm", "install", "--filter", "hoppscotch-agent"], "declared_in": ".github/workflows/build-hoppscotch-agent.yml:207"}]` | `{"env": [{"name": "TAURI_SIGNING_PRIVATE_KEY", "at": ".github/workflows/build-hoppscotch-agent.yml:212"}, {"name": "TAURI_SIGNING_PRIVATE_KEY_PASSWORD", "at": ".github/workflows/build-hoppscotch-agent.yml:213"}, {"name": "APPLE_ID", "at": ".github/workflows/build-hoppscotch-agent.yml:214"}, {"name": "APPLE_PASSWORD", "at": ".github/workflows/build-hoppscotch-agent.yml:215"}, {"name": "APPLE_TEAM_ID", "at": ".github/workflows/build-hoppscotch-agent.yml:216"}, {"name": "APPLE_SIGNING_IDENTITY", "at": ".github/workflows/build-hoppscotch-agent.yml:217"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  | packages/hoppscotch-agent |  |  |  |
| builds | hoppscotch-agent@packages/hoppscotch-agent |  |  | packages/hoppscotch-agent | pnpm, tauri, build, --verbose, -b, deb, -b, updater | ci | dichiarato | .github/workflows/build-hoppscotch-agent.yml:323 | pnpm tauri build --verbose -b deb -b updater | Builds the Linux deb package of the Agent. |  |  |  | `[{"root": "packages/hoppscotch-agent", "argv": ["pnpm", "install", "--filter", "hoppscotch-agent"], "declared_in": ".github/workflows/build-hoppscotch-agent.yml:314"}]` | `{"env": [{"name": "TAURI_PRIVATE_KEY", "at": ".github/workflows/build-hoppscotch-agent.yml:319"}, {"name": "TAURI_KEY_PASSWORD", "at": ".github/workflows/build-hoppscotch-agent.yml:320"}]}` | The step sets the variable names of Tauri 1; the other builds set TAURI_SIGNING_PRIVATE_KEY. | not measured |  |  |  |  |  |  |  |  |  |  | packages/hoppscotch-agent |  |  |  |
| builds | hoppscotch-agent@packages/hoppscotch-agent |  |  | packages/hoppscotch-agent | pnpm, tauri, build, --verbose, -b, appimage, -b, updater | ci | dichiarato | .github/workflows/build-hoppscotch-agent.yml:415 | pnpm tauri build --verbose -b appimage -b updater | Builds the Linux AppImage of the Agent. |  |  |  | `[{"root": "packages/hoppscotch-agent", "argv": ["pnpm", "install", "--filter", "hoppscotch-agent"], "declared_in": ".github/workflows/build-hoppscotch-agent.yml:406"}]` | `{"env": [{"name": "TAURI_SIGNING_PRIVATE_KEY", "at": ".github/workflows/build-hoppscotch-agent.yml:411"}, {"name": "TAURI_SIGNING_PRIVATE_KEY_PASSWORD", "at": ".github/workflows/build-hoppscotch-agent.yml:412"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  | packages/hoppscotch-agent |  |  |  |
| builds | hoppscotch-agent@packages/hoppscotch-agent |  |  | packages/hoppscotch-agent | pnpm, tauri, build, --verbose, -b, msi, -b, updater | ci | dichiarato | .github/workflows/build-hoppscotch-agent.yml:503 | pnpm tauri build --verbose -b msi -b updater | Builds the Windows installer of the Agent. |  |  |  | `[{"root": "packages/hoppscotch-agent", "argv": ["pnpm", "install", "--filter", "hoppscotch-agent"], "declared_in": ".github/workflows/build-hoppscotch-agent.yml:490"}]` | `{"env": [{"name": "TAURI_SIGNING_PRIVATE_KEY", "at": ".github/workflows/build-hoppscotch-agent.yml:496"}, {"name": "TAURI_SIGNING_PRIVATE_KEY_PASSWORD", "at": ".github/workflows/build-hoppscotch-agent.yml:497"}, {"name": "AZURE_TENANT_ID", "at": ".github/workflows/build-hoppscotch-agent.yml:498"}, {"name": "AZURE_CLIENT_ID", "at": ".github/workflows/build-hoppscotch-agent.yml:499"}, {"name": "AZURE_CLIENT_SECRET", "at": ".github/workflows/build-hoppscotch-agent.yml:500"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  | packages/hoppscotch-agent |  |  |  |
| builds | hoppscotch-agent@packages/hoppscotch-agent |  |  | packages/hoppscotch-agent | pnpm, tauri, build, --verbose, --config, src-tauri/tauri.portable.conf.json, --, --no-default-features, --features, portable | ci | dichiarato | .github/workflows/build-hoppscotch-agent.yml:592 | --config src-tauri/tauri.portable.conf.json | Builds the Windows portable edition of the Agent. |  |  |  | `[{"root": "packages/hoppscotch-agent", "argv": ["pnpm", "install", "--filter", "hoppscotch-agent"], "declared_in": ".github/workflows/build-hoppscotch-agent.yml:579"}]` | `{"env": [{"name": "TAURI_SIGNING_PRIVATE_KEY", "at": ".github/workflows/build-hoppscotch-agent.yml:585"}, {"name": "TAURI_SIGNING_PRIVATE_KEY_PASSWORD", "at": ".github/workflows/build-hoppscotch-agent.yml:586"}, {"name": "AZURE_TENANT_ID", "at": ".github/workflows/build-hoppscotch-agent.yml:587"}, {"name": "AZURE_CLIENT_ID", "at": ".github/workflows/build-hoppscotch-agent.yml:588"}, {"name": "AZURE_CLIENT_SECRET", "at": ".github/workflows/build-hoppscotch-agent.yml:589"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  | packages/hoppscotch-agent |  |  |  |
| tests | hoppscotch-agent@packages/hoppscotch-agent/src-tauri |  |  | packages/hoppscotch-agent/src-tauri | cargo, test | convention | dichiarato | packages/hoppscotch-agent/src-tauri/Cargo.toml:2 | name = "hoppscotch-agent" | Runs the integration test of the trust store. |  | cargo test | integration |  |  | No workflow or script runs it. | not measured |  |  |  |  |  |  |  |  |  |  | packages/hoppscotch-agent/src-tauri | packages/hoppscotch-agent/src-tauri/tests/trust_store.rs |  |  |
| starts | hoppscotch-agent@packages/hoppscotch-agent/src-tauri | Agent |  | packages/hoppscotch-agent/src-tauri | cargo, tauri, dev | convention | dichiarato | packages/hoppscotch-agent/src-tauri/tauri.conf.json:7 | beforeDevCommand | The Tauri CLI's own command for the crate; the documentation writes the same through pnpm. |  |  |  |  | `{"tools": [{"name": "cargo-tauri", "at": "devenv.nix:37"}]}` |  | not measured |  |  |  |  | webview | `[{"service": "page", "port": 1420, "port_in": "packages/hoppscotch-agent/src-tauri/tauri.conf.json:8"}, {"service": "local API", "port": 9119, "port_in": "packages/hoppscotch-agent/src-tauri/src/server.rs:22"}]` |  |  |  |  | packages/hoppscotch-agent/src-tauri |  |  |  |
| builds | webapp-bundler |  |  | . | cargo, build, --release, --manifest-path, ${{ env.BUNDLER_PATH }}/Cargo.toml | ci | dichiarato | .github/workflows/build-hoppscotch-desktop.yml:126 | cargo build --release --manifest-path | Builds the tool that packs the web app. |  |  |  |  | `{"env": [{"name": "BUNDLER_PATH", "at": ".github/workflows/build-hoppscotch-desktop.yml:54"}], "tools": [{"name": "rust nightly", "at": ".github/workflows/build-hoppscotch-desktop.yml:73"}]}` | The Windows job writes the same with a backslash (.github/workflows/build-hoppscotch-desktop.yml:227). | not measured |  | yes |  |  |  |  | .github/workflows/build-hoppscotch-desktop.yml:325, .github/workflows/build-hoppscotch-desktop.yml:422 |  |  |  |  |  |  |  |
| builds | webapp-bundler |  | packages/hoppscotch-desktop/package.json | packages/hoppscotch-desktop/crates/webapp-bundler | cargo, build, --release | project | dichiarato | packages/hoppscotch-desktop/package.json:20 | cargo build --release | Builds the tool that packs the web app, inside prepare-web. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | webapp-bundler |  |  | . | ${{ env.BUNDLER_PATH }}/target/release/webapp-bundler, --input, ${{ env.WEB_PATH }}/dist, --output, ${{ env.DESKTOP_PATH }}/bundle.zip, --manifest, ${{ env.DESKTOP_PATH }}/manifest.json | ci | dichiarato | .github/workflows/build-hoppscotch-desktop.yml:127 | target/release/webapp-bundler | Packs the built web app into the bundle and manifest of the desktop app; a program that ends. |  |  |  | `[{"root": ".", "argv": ["cargo", "build", "--release", "--manifest-path", "${{ env.BUNDLER_PATH }}/Cargo.toml"], "declared_in": ".github/workflows/build-hoppscotch-desktop.yml:126"}]` | `{"env": [{"name": "BUNDLER_PATH", "at": ".github/workflows/build-hoppscotch-desktop.yml:54"}, {"name": "WEB_PATH", "at": ".github/workflows/build-hoppscotch-desktop.yml:52"}, {"name": "DESKTOP_PATH", "at": ".github/workflows/build-hoppscotch-desktop.yml:53"}]}` |  | not measured | hoppscotch-desktop@packages/hoppscotch-desktop | yes |  |  |  |  | .github/workflows/build-hoppscotch-desktop.yml:326, .github/workflows/build-hoppscotch-desktop.yml:423 |  |  |  |  |  | packages/hoppscotch-desktop |  |
| tests | hoppscotch-relay |  |  | packages/hoppscotch-relay | cargo, test | convention | dichiarato | packages/hoppscotch-relay/Cargo.toml:2 | name = "hoppscotch-relay" | Runs the inline tests of the crate. |  | cargo test | unit |  |  | No workflow or script runs them. | not measured |  |  |  |  |  |  |  |  |  |  |  | packages/hoppscotch-relay/src/lib.rs |  |  |
| builds | hoppscotch-relay |  |  | packages/hoppscotch-relay | cargo, build, --release | project | dichiarato | packages/hoppscotch-relay/README.md:200 | cargo build --release | Builds the crate. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  | yes | packages/hoppscotch-relay/Cargo.toml:2 |  |  |  |  |  |
| tests | relay |  |  | packages/hoppscotch-desktop/plugin-workspace/relay | cargo, test | convention | dichiarato | packages/hoppscotch-desktop/plugin-workspace/relay/Cargo.toml:2 | name = "relay" | Runs the inline tests of two source files. |  | cargo test | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  | packages/hoppscotch-desktop/plugin-workspace/relay/src/trust.rs, packages/hoppscotch-desktop/plugin-workspace/relay/src/security.rs |  |  |
| tests | tauri-plugin-appload |  |  | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload | cargo, test | convention | dichiarato | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/Cargo.toml:2 | name = "tauri-plugin-appload" | Runs the inline tests of two source files. |  | cargo test | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/src/mapping.rs, packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/src/verification/file.rs |  |  |
| builds | @CuriousCorrelation/plugin-appload |  |  | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload | tsc, &&, rollup, -c | project | dichiarato | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/package.json:20 | tsc && rollup -c | Builds the JavaScript side of the plugin. |  |  |  |  |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @CuriousCorrelation/plugin-appload |  |  | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload | pnpm, build | project | dichiarato | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/package.json:22 | "pretest": "pnpm build" | Builds the plugin before its tests and its publication; it has no test script. |  |  |  |  |  |  | not measured |  |  |  |  |  |  | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/package.json:21 |  |  |  |  |  |  |  |
| builds | @CuriousCorrelation/plugin-relay |  |  | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-relay | tsc, &&, rollup, -c | project | dichiarato | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-relay/package.json:20 | tsc && rollup -c | Builds the JavaScript side of the plugin. |  |  |  |  |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @CuriousCorrelation/plugin-relay |  |  | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-relay | pnpm, build | project | dichiarato | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-relay/package.json:22 | "pretest": "pnpm build" | Builds the plugin before its tests and its publication; it has no test script. |  |  |  |  |  |  | not measured |  |  |  |  |  |  | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-relay/package.json:21 |  |  |  |  |  |  |  |
| starts | tauri-app@packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app |  |  | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app | vite | project | dichiarato | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app/package.json:7 | "dev": "vite" | Starts the development server of the example's page. |  |  |  |  |  |  | not measured |  |  | 1420 | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app/src-tauri/tauri.conf.json:8 | web |  |  |  |  |  | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app |  |  |  |
| starts | tauri-app@packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app |  |  | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app | vite, preview | project | dichiarato | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app/package.json:9 | vite preview | Serves the built page of the example. |  |  |  |  |  |  | not measured |  |  |  |  | web |  |  |  |  |  | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app |  |  |  |
| builds | tauri-app@packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app |  |  | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app | vite, build | project | dichiarato | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app/package.json:8 | "build": "vite build" | Builds the example's page. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app |  |  |  |
| starts | tauri-app@packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app/src-tauri |  |  | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app/src-tauri | cargo, tauri, dev | convention | dichiarato | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app/src-tauri/tauri.conf.json:6 | beforeDevCommand | The Tauri CLI's own command for the example of the plugin. |  |  |  |  |  |  | not measured |  |  | 1420 | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app/src-tauri/tauri.conf.json:8 | webview |  |  |  |  |  | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app/src-tauri |  |  |  |
| prepares | hoppscotch-selfhost-web/webapp-server |  |  | packages/hoppscotch-selfhost-web/webapp-server | go, mod, download | project | dichiarato | prod.Dockerfile:68 | RUN go mod download | Downloads the modules of the bundle server. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | hoppscotch-selfhost-web/webapp-server |  |  | packages/hoppscotch-selfhost-web/webapp-server | go, build, -o, webapp-server, . | project | dichiarato | prod.Dockerfile:69 | go build -o webapp-server . | Builds the bundle server for the images. |  |  |  | `[{"root": "packages/hoppscotch-selfhost-web/webapp-server", "argv": ["go", "mod", "download"], "declared_in": "prod.Dockerfile:68"}]` | `{"tools": [{"name": "go 1.26.7", "at": "prod.Dockerfile:8"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  | `{"CGO_ENABLED": "0", "GOOS": "linux"}` |
| starts | hoppscotch-selfhost-web/webapp-server |  |  | packages/hoppscotch-selfhost-web/webapp-server | go, run, . | project | dichiarato | packages/hoppscotch-selfhost-web/webapp-server/README.md:101 | GO_ENV=development go run . | Starts the bundle server for development, on the web app built beside it. |  |  |  |  | `{"files": [{"name": "../dist (the built web app)", "at": "packages/hoppscotch-selfhost-web/webapp-server/internal/config/config.go:13"}]}` |  | not measured |  |  | 3200 | packages/hoppscotch-selfhost-web/webapp-server/internal/config/config.go:11 |  |  |  | yes | packages/hoppscotch-selfhost-web/webapp-server/internal/config/config.go:67 |  |  |  |  | `{"GO_ENV": "development"}` |
| starts | hoppscotch-selfhost-web/webapp-server |  |  | packages/hoppscotch-selfhost-web/webapp-server | ./webapp-server | project | dichiarato | packages/hoppscotch-selfhost-web/webapp-server/README.md:9 | GO_ENV=development ./webapp-server | Starts the built bundle server for development. |  |  |  | `[{"root": "packages/hoppscotch-selfhost-web/webapp-server", "argv": ["go", "build", "-o", "webapp-server", "."], "declared_in": "packages/hoppscotch-selfhost-web/webapp-server/README.md:8"}]` |  |  | not measured |  |  | 3200 | packages/hoppscotch-selfhost-web/webapp-server/internal/config/config.go:11 |  |  |  | yes | packages/hoppscotch-selfhost-web/webapp-server/internal/config/config.go:67 |  |  |  |  | `{"GO_ENV": "development"}` |
| starts | hoppscotch-selfhost-web/webapp-server |  | prod.Dockerfile | . | webapp-server | project | dichiarato | prod.Dockerfile:267 | (webapp-server & caddy run | Starts the bundle server in the web app's image. |  |  |  |  |  |  | not measured |  |  | 3200 | prod.Dockerfile:271 |  |  |  |  |  |  |  |  |  |  |
| builds | tauri-plugin-relay |  |  | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-relay | cargo, build | convention | dichiarato | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-relay/Cargo.toml:2 | name = "tauri-plugin-relay" | Compiles the plugin crate; it has no tests of its own. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | root | argv | source | grade | what | why | rests_on | before | in_daodan | env |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | @hoppscotch/cli | packages/hoppscotch-cli | node, --inspect, bin/hopp.js | proposal | proposto | Starts the built CLI with the Node inspector. | The bin is a Node script and --inspect is Node's documented way to attach; the declared debugger script starts a file that is not in the repository. | packages/hoppscotch-cli/package.json:9, packages/hoppscotch-cli/package.json:18 | `[{"root": "packages/hoppscotch-cli", "argv": ["pnpm", "run", "build"], "declared_in": "packages/hoppscotch-cli/package.json:18"}]` | not measured |  |
| debug | hoppscotch-selfhost-web/webapp-server | packages/hoppscotch-selfhost-web/webapp-server | dlv, debug, . | proposal | proposto | Builds and starts the bundle server under Delve. | The module is a Go program with its main package at the root, and dlv debug is the documented way to start one under the debugger. | packages/hoppscotch-selfhost-web/webapp-server/go.mod:1, packages/hoppscotch-selfhost-web/webapp-server/README.md:101, packages/hoppscotch-selfhost-web/webapp-server/internal/config/config.go:67 |  | not measured | `{"GO_ENV": "development"}` |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DATABASE_URL | Address of the PostgreSQL database, with its user and password. | yes | hoppscotch-backend | starts, prepares, tests, debug | packages/hoppscotch-backend/src/prisma/prisma.service.ts:15, packages/hoppscotch-backend/prisma.config.ts:10, packages/hoppscotch-backend/src/main.ts:53 | yes |  | `[{"where": "template", "at": ".env.example:3", "how": "literal"}, {"where": "ci", "at": ".github/workflows/tests.yml:41", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:44", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:196", "how": "literal"}, {"where": "dockerfile", "at": "prod.Dockerfile:187", "how": "literal"}, {"where": "dockerfile", "at": "prod.Dockerfile:200", "how": "literal"}, {"where": "script", "at": "packages/hoppscotch-backend/package.json:26", "how": "literal"}, {"where": "script", "at": "devenv.nix:43", "how": "literal"}]` |  |
| DATA_ENCRYPTION_KEY | Key of 32 characters that encrypts the secret rows of the instance's configuration. | yes | hoppscotch-backend | starts, debug, prepares, tests | packages/hoppscotch-backend/src/utils.ts:344, packages/hoppscotch-backend/src/utils.ts:368, packages/hoppscotch-backend/src/main.ts:44 | yes |  | `[{"where": "template", "at": ".env.example:6", "how": "literal"}, {"where": "ci", "at": ".github/workflows/tests.yml:42", "how": "literal"}]` |  |
| WHITELISTED_ORIGINS | Origins allowed to call the back end; without it the back end fails to start in production mode. | no | hoppscotch-backend | starts, prepares | packages/hoppscotch-backend/src/main.ts:85, packages/hoppscotch-backend/src/auth/helper.ts:76 | no |  | `[{"where": "template", "at": ".env.example:15", "how": "literal"}, {"where": "script", "at": "packages/hoppscotch-backend/package.json:18", "how": "literal"}]` | start with PRODUCTION=true, and redirects to other origins after the sign-in |
| PROXY_APP_URL | Address of the proxy offered to the clients, copied into the instance's configuration. | no | hoppscotch-backend | starts | packages/hoppscotch-backend/src/infra-config/helper.ts:352 | no | packages/hoppscotch-backend/src/infra-config/helper.ts:352 | `[{"where": "template", "at": ".env.example:21", "how": "literal"}]` | default proxy of the users' requests |
| TRUST_PROXY | Whether the back end trusts the proxy's headers. | no | hoppscotch-backend | starts | packages/hoppscotch-backend/src/main.ts:108 | no |  | `[{"where": "template", "at": ".env.example:24", "how": "literal"}]` | client address taken from X-Forwarded-For |
| PRODUCTION | Whether the back end runs in production mode. | no | hoppscotch-backend | starts | packages/hoppscotch-backend/src/main.ts:68, packages/hoppscotch-backend/src/app.module.ts:56 | no |  | `[{"where": "dockerfile", "at": "prod.Dockerfile:215", "how": "literal"}, {"where": "dockerfile", "at": "prod.Dockerfile:317", "how": "literal"}, {"where": "dockerfile", "at": "packages/hoppscotch-backend/Dockerfile:24", "how": "literal"}, {"where": "dockerfile", "at": "packages/hoppscotch-backend/Dockerfile:33", "how": "literal"}]` | production mode (restricted origins, no GraphQL playground) |
| PORT | Port the back end listens on. | no | hoppscotch-backend | starts | packages/hoppscotch-backend/src/main.ts:117 | no | packages/hoppscotch-backend/src/main.ts:117 | `[{"where": "dockerfile", "at": "prod.Dockerfile:216", "how": "literal"}, {"where": "dockerfile", "at": "prod.Dockerfile:318", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:45", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:197", "how": "literal"}]` |  |
| GENERATE_GQL_SCHEMA | Makes the back end write the GraphQL schema and end, instead of serving. | no | hoppscotch-backend | prepares | packages/hoppscotch-backend/src/main.ts:128 | yes |  | `[{"where": "script", "at": "packages/hoppscotch-backend/package.json:18", "how": "literal"}]` |  |
| GQL_SCHEMA_EMIT_LOCATION | Where the GraphQL schema is written. | no | hoppscotch-backend | prepares | packages/hoppscotch-backend/src/gql-schema.ts:90 | no | packages/hoppscotch-backend/src/gql-schema.ts:90 | `[{"where": "script", "at": "packages/hoppscotch-backend/package.json:18", "how": "literal"}, {"where": "script", "at": "package.json:13", "how": "literal"}]` |  |
| NODE_ENV | Whether the OAuth state store behaves as in production. | no | hoppscotch-backend | starts | packages/hoppscotch-backend/src/auth/stateless-state-store.ts:58 | no |  |  | stricter check of the OAuth state |
| VITE_BASE_URL | Address of the web app, in the links of the e-mails, in the tokens and in the pages. | no | hoppscotch-backend, @hoppscotch/selfhost-web, @hoppscotch/common, hoppscotch-sh-admin | starts, builds | packages/hoppscotch-backend/src/auth/auth.service.ts:105, packages/hoppscotch-backend/src/admin/admin.service.ts:113, packages/hoppscotch-backend/src/infra-config/helper.ts:131, packages/hoppscotch-backend/src/published-docs/published-docs.service.ts:93, packages/hoppscotch-backend/src/team-invitation/team-invitation.service.ts:155, packages/hoppscotch-selfhost-web/src/components/Login.vue:78 | yes |  | `[{"where": "template", "at": ".env.example:29", "how": "literal"}]` |  |
| VITE_SHORTCODE_BASE_URL | Address the short links of shared requests start with. | no | @hoppscotch/common, hoppscotch-sh-admin | starts, builds | packages/hoppscotch-common/src/components/embeds/index.vue:55 | no | packages/hoppscotch-common/src/components/embeds/index.vue:55 | `[{"where": "template", "at": ".env.example:30", "how": "literal"}]` |  |
| VITE_ADMIN_URL | Address of the admin dashboard, where its sign-in returns. | no | hoppscotch-backend, hoppscotch-sh-admin | starts, builds | packages/hoppscotch-sh-admin/src/helpers/auth.ts:191, packages/hoppscotch-backend/src/auth/auth.service.ts:228 | yes |  | `[{"where": "template", "at": ".env.example:31", "how": "literal"}]` |  |
| VITE_BACKEND_GQL_URL | Address of the GraphQL API; the shared client alone falls back on the hosted one. | no | @hoppscotch/common, @hoppscotch/selfhost-web, hoppscotch-sh-admin | starts, builds | packages/hoppscotch-sh-admin/src/main.ts:39, packages/hoppscotch-sh-admin/src/helpers/axiosConfig.ts:12, packages/hoppscotch-common/src/helpers/backend/GQLClient.ts:31, packages/hoppscotch-selfhost-web/src/platform/auth/web/index.ts:59 | yes |  | `[{"where": "template", "at": ".env.example:34", "how": "literal"}]` |  |
| VITE_BACKEND_WS_URL | WebSocket address of the GraphQL subscriptions. | no | @hoppscotch/common | starts, builds | packages/hoppscotch-common/src/helpers/backend/GQLClient.ts:33 | no | packages/hoppscotch-common/src/helpers/backend/GQLClient.ts:33 | `[{"where": "template", "at": ".env.example:35", "how": "literal"}]` |  |
| VITE_BACKEND_API_URL | Address of the REST API, with the /v1 suffix. | no | @hoppscotch/common, @hoppscotch/selfhost-web, hoppscotch-sh-admin, hoppscotch-backend | starts, builds | packages/hoppscotch-selfhost-web/src/platform/auth/web/index.ts:177, packages/hoppscotch-common/src/components/accessTokens/index.vue:69, packages/hoppscotch-sh-admin/src/helpers/axiosConfig.ts:17, packages/hoppscotch-backend/src/infra-config/helper.ts:593, packages/hoppscotch-backend/src/mock-server/mock-server.service.ts:73 | yes |  | `[{"where": "template", "at": ".env.example:36", "how": "literal"}]` |  |
| VITE_APP_TOS_LINK | Address of the terms of service shown at the sign-in. | no | @hoppscotch/common, hoppscotch-sh-admin | starts, builds | packages/hoppscotch-common/src/components/firebase/Login.vue:191 | no |  | `[{"where": "template", "at": ".env.example:39", "how": "literal"}]` | link to the terms of service |
| VITE_APP_PRIVACY_POLICY_LINK | Address of the privacy policy shown at the sign-in. | no | @hoppscotch/common, hoppscotch-sh-admin | starts, builds | packages/hoppscotch-common/src/components/firebase/Login.vue:192 | no |  | `[{"where": "template", "at": ".env.example:40", "how": "literal"}]` | link to the privacy policy |
| VITE_PROXYSCOTCH_ACCESS_TOKEN | Access token of the proxy. | yes | @hoppscotch/common | starts, builds | packages/hoppscotch-common/src/platform/std/kernel-interceptors/proxy/store.ts:36 | no | packages/hoppscotch-common/src/platform/std/kernel-interceptors/proxy/store.ts:36 | `[{"where": "template", "at": ".env.example:43", "how": "empty"}]` | requests through a proxy that asks for a token |
| ENABLE_SUBPATH_BASED_ACCESS | Whether the parts are served under sub-paths of one port. | no | hoppscotch-app, hoppscotch-backend, hoppscotch-sh-admin | starts | aio_run.mjs:42, healthcheck.sh:19, packages/hoppscotch-sh-admin/prod_run.mjs:101, packages/hoppscotch-backend/src/mock-server/mock-server.service.ts:89 | no |  | `[{"where": "template", "at": ".env.example:46", "how": "literal"}, {"where": "compose", "at": "docker-compose.deploy.yml:32", "how": "literal"}]` | one port with sub-paths instead of a port per part |
| HOPP_ALTERNATE_PORT | Port Caddy listens on in the containers instead of 80; the template names it in a comment (.env.example:56). | no | hoppscotch-app, hoppscotch-backend, @hoppscotch/selfhost-web, hoppscotch-sh-admin | starts | aio_run.mjs:46, aio-subpath-access.Caddyfile:6, packages/hoppscotch-backend/prod_run.mjs:34, packages/hoppscotch-selfhost-web/prod_run.mjs:35, packages/hoppscotch-sh-admin/prod_run.mjs:35, healthcheck.sh:20, docker-compose.yml:54 | no | aio-subpath-access.Caddyfile:6 |  |  |
| HOPP_AIO_ALTERNATE_PORT | The old name of HOPP_ALTERNATE_PORT, honoured when that one is not set. | no | hoppscotch-app | starts | aio_run.mjs:39, healthcheck.sh:20 | no |  |  |  |
| HOPP_ALLOW_RUNTIME_ENV | Leaves the VITE_ values of the build open, to be written when the container starts. | no | @hoppscotch/selfhost-web, hoppscotch-sh-admin | builds | packages/hoppscotch-selfhost-web/vite.config.ts:24 | no |  | `[{"where": "dockerfile", "at": "prod.Dockerfile:186", "how": "literal"}]` | VITE_ values given at the container's start instead of at the build |
| WEBAPP_SERVER_PORT | Port of the bundle server. | no | hoppscotch-selfhost-web/webapp-server | starts | packages/hoppscotch-selfhost-web/webapp-server/internal/config/config.go:52 | no | packages/hoppscotch-selfhost-web/webapp-server/internal/config/config.go:11 |  |  |
| WEBAPP_SERVER_READ_TIMEOUT | Read timeout of the bundle server. | no | hoppscotch-selfhost-web/webapp-server | starts | packages/hoppscotch-selfhost-web/webapp-server/internal/config/config.go:75 | no | packages/hoppscotch-selfhost-web/webapp-server/internal/config/config.go:15 |  |  |
| WEBAPP_SERVER_WRITE_TIMEOUT | Write timeout of the bundle server. | no | hoppscotch-selfhost-web/webapp-server | starts | packages/hoppscotch-selfhost-web/webapp-server/internal/config/config.go:76 | no | packages/hoppscotch-selfhost-web/webapp-server/internal/config/config.go:16 |  |  |
| WEBAPP_SERVER_IDLE_TIMEOUT | Idle timeout of the bundle server. | no | hoppscotch-selfhost-web/webapp-server | starts | packages/hoppscotch-selfhost-web/webapp-server/internal/config/config.go:77 | no | packages/hoppscotch-selfhost-web/webapp-server/internal/config/config.go:17 |  |  |
| FRONTEND_PATH | Folder of the built web app to pack. | no | hoppscotch-selfhost-web/webapp-server | starts | packages/hoppscotch-selfhost-web/webapp-server/internal/config/config.go:64 | no | packages/hoppscotch-selfhost-web/webapp-server/internal/config/config.go:12 |  |  |
| GO_ENV | Development mode of the bundle server. | no | hoppscotch-selfhost-web/webapp-server | starts, debug | packages/hoppscotch-selfhost-web/webapp-server/internal/config/config.go:67, packages/hoppscotch-selfhost-web/webapp-server/internal/crypto/keys.go:226 | no |  | `[{"where": "docs", "at": "packages/hoppscotch-selfhost-web/webapp-server/README.md:101", "how": "literal"}]` | development mode (web app in ../dist, key in a local folder) |
| WEBAPP_SERVER_SIGNING_KEY | Private key that signs the bundle. | yes | hoppscotch-selfhost-web/webapp-server | starts | packages/hoppscotch-selfhost-web/webapp-server/internal/crypto/keys.go:41 | no |  |  | a signing key given from outside instead of the generated one |
| WEBAPP_SERVER_SIGNING_SEED | Seed the signing key is made from. | yes | hoppscotch-selfhost-web/webapp-server | starts | packages/hoppscotch-selfhost-web/webapp-server/internal/crypto/keys.go:45 | no |  |  | a signing key given from outside instead of the generated one |
| WEBAPP_SERVER_SIGNING_SECRET | Secret the signing key is derived from. | yes | hoppscotch-selfhost-web/webapp-server | starts | packages/hoppscotch-selfhost-web/webapp-server/internal/crypto/keys.go:49 | no |  |  | a signing key given from outside instead of the generated one |
| WEBAPP_SERVER_SIGNING_KEY_FILE | File that keeps the signing key. | no | hoppscotch-selfhost-web/webapp-server | starts | packages/hoppscotch-selfhost-web/webapp-server/internal/crypto/keys.go:64 | no | packages/hoppscotch-selfhost-web/webapp-server/internal/crypto/keys.go:28 |  |  |
| XDG_DATA_HOME | Folder where Caddy keeps its data; read by Caddy. | no | hoppscotch-app | starts | prod.Dockerfile:219 | no | prod.Dockerfile:219 | `[{"where": "dockerfile", "at": "prod.Dockerfile:219", "how": "literal"}, {"where": "dockerfile", "at": "prod.Dockerfile:252", "how": "literal"}, {"where": "dockerfile", "at": "prod.Dockerfile:297", "how": "literal"}, {"where": "dockerfile", "at": "prod.Dockerfile:343", "how": "literal"}]` |  |
| XDG_CONFIG_HOME | Folder where Caddy keeps its configuration; read by Caddy. | no | hoppscotch-app | starts | prod.Dockerfile:220 | no | prod.Dockerfile:220 | `[{"where": "dockerfile", "at": "prod.Dockerfile:220", "how": "literal"}, {"where": "dockerfile", "at": "prod.Dockerfile:253", "how": "literal"}, {"where": "dockerfile", "at": "prod.Dockerfile:298", "how": "literal"}, {"where": "dockerfile", "at": "prod.Dockerfile:344", "how": "literal"}]` |  |
| POSTGRES_USER | User of the database container. | no |  | starts | docker-compose.yml:154 | yes |  | `[{"where": "compose", "at": "docker-compose.yml:154", "how": "literal"}, {"where": "compose", "at": "docker-compose.deploy.yml:9", "how": "literal"}]` |  |
| POSTGRES_PASSWORD | Password of the database container. | yes |  | starts | docker-compose.yml:156 | yes |  | `[{"where": "compose", "at": "docker-compose.yml:156", "how": "literal"}, {"where": "compose", "at": "docker-compose.deploy.yml:10", "how": "literal"}]` |  |
| POSTGRES_DB | Name of the database in the container. | no |  | starts | docker-compose.yml:157 | yes |  | `[{"where": "compose", "at": "docker-compose.yml:157", "how": "literal"}, {"where": "compose", "at": "docker-compose.deploy.yml:11", "how": "literal"}]` |  |
| TAURI_DEV_HOST | Host of the page's development server; the Tauri CLI gives it. | no | hoppscotch-desktop@packages/hoppscotch-desktop, hoppscotch-agent@packages/hoppscotch-agent, tauri-app@packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app | starts | packages/hoppscotch-desktop/vite.config.ts:9 | no |  |  | page served to another device |
| WEBAPP_BUNDLE_VERSION | Version written in the bundle's manifest. | no | webapp-bundler | builds | packages/hoppscotch-desktop/crates/webapp-bundler/src/main.rs:195 | no | packages/hoppscotch-desktop/crates/webapp-bundler/src/main.rs:196 |  |  |
| VITEST | Tells the sandbox it runs under Vitest; Vitest sets it. | no | @hoppscotch/js-sandbox | tests | packages/hoppscotch-js-sandbox/src/utils/cage.ts:6 | no |  |  |  |
| HOPP_NETWORK_TESTS | Enables the network-dependent script-import tests in @hoppscotch/js-sandbox when set to 1. | no | @hoppscotch/js-sandbox | tests | packages/hoppscotch-js-sandbox/src/__tests__/combined/script-imports.spec.ts:301 | no |  |  | live network script import tests |
| REQ_BODY_ENV_VARS_COLL_ID | Id of a collection of the test back end. | no | @hoppscotch/cli | tests | packages/hoppscotch-cli/src/__tests__/e2e/commands/test.spec.ts:911 | no |  |  | tests of the CLI against a real back end, skipped in the code |
| COLLECTION_LEVEL_HEADERS_AUTH_COLL_ID | Id of a collection of the test back end. | no | @hoppscotch/cli | tests | packages/hoppscotch-cli/src/__tests__/e2e/commands/test.spec.ts:912 | no |  |  | tests of the CLI against a real back end, skipped in the code |
| REQ_BODY_ENV_VARS_ENVS_ID | Id of an environment of the test back end. | no | @hoppscotch/cli | tests | packages/hoppscotch-cli/src/__tests__/e2e/commands/test.spec.ts:913 | no |  |  | tests of the CLI against a real back end, skipped in the code |
| PERSONAL_ACCESS_TOKEN | Personal access token of the test back end. | yes | @hoppscotch/cli | tests | packages/hoppscotch-cli/src/__tests__/e2e/commands/test.spec.ts:914 | no |  |  | tests of the CLI against a real back end, skipped in the code |
| WORKSPACE_PATH | Folder of the checkout in the desktop workflow. | no |  | release | .github/workflows/build-hoppscotch-desktop.yml:111 | yes |  | `[{"where": "ci", "at": ".github/workflows/build-hoppscotch-desktop.yml:51", "how": "reference"}]` |  |
| WEB_PATH | Folder of the web app in the desktop workflow. | no | @hoppscotch/selfhost-web | builds, prepares, release | .github/workflows/build-hoppscotch-desktop.yml:122 | yes |  | `[{"where": "ci", "at": ".github/workflows/build-hoppscotch-desktop.yml:52", "how": "reference"}]` |  |
| DESKTOP_PATH | Folder of the desktop app in the desktop workflow. | no | hoppscotch-desktop@packages/hoppscotch-desktop | builds, prepares, release | .github/workflows/build-hoppscotch-desktop.yml:119 | yes |  | `[{"where": "ci", "at": ".github/workflows/build-hoppscotch-desktop.yml:53", "how": "reference"}]` |  |
| BUNDLER_PATH | Folder of the bundler in the desktop workflow. | no | webapp-bundler | builds, release | .github/workflows/build-hoppscotch-desktop.yml:126 | yes |  | `[{"where": "ci", "at": ".github/workflows/build-hoppscotch-desktop.yml:54", "how": "reference"}]` |  |
| CARGO_TERM_COLOR | Colours of Cargo's output; read by Cargo. | no |  | release | .github/workflows/build-hoppscotch-desktop.yml:50 | no |  | `[{"where": "ci", "at": ".github/workflows/build-hoppscotch-desktop.yml:50", "how": "literal"}, {"where": "ci", "at": ".github/workflows/build-hoppscotch-agent.yml:47", "how": "literal"}]` |  |
| RUST_LOG | Log level of the Tauri build. | no | hoppscotch-desktop@packages/hoppscotch-desktop | release | .github/workflows/build-hoppscotch-desktop.yml:136 | no |  | `[{"where": "ci", "at": ".github/workflows/build-hoppscotch-desktop.yml:136", "how": "literal"}]` |  |
| PERL | Perl that builds OpenSSL on Windows; read by the OpenSSL build. | no | hoppscotch-desktop@packages/hoppscotch-desktop | release | .github/workflows/build-hoppscotch-desktop.yml:169 | no |  | `[{"where": "ci", "at": ".github/workflows/build-hoppscotch-desktop.yml:169", "how": "reference"}]` |  |
| OPENSSL_SRC_PERL | Perl that builds OpenSSL on Windows; read by the OpenSSL build. | no | hoppscotch-desktop@packages/hoppscotch-desktop | release | .github/workflows/build-hoppscotch-desktop.yml:170 | no |  | `[{"where": "ci", "at": ".github/workflows/build-hoppscotch-desktop.yml:170", "how": "reference"}]` |  |
| GITHUB_TOKEN | Token of the workflow run. | yes | hoppscotch-desktop@packages/hoppscotch-desktop, hoppscotch-agent@packages/hoppscotch-agent | release | .github/workflows/build-hoppscotch-desktop.yml:133 | no |  | `[{"where": "ci", "at": ".github/workflows/build-hoppscotch-desktop.yml:133", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-hoppscotch-agent.yml:111", "how": "secret"}]` |  |
| TAURI_SIGNING_PRIVATE_KEY | Key that signs the update archives; read by the Tauri CLI. | yes | hoppscotch-desktop@packages/hoppscotch-desktop, hoppscotch-agent@packages/hoppscotch-agent | release | .github/workflows/build-hoppscotch-desktop.yml:134 | yes |  | `[{"where": "ci", "at": ".github/workflows/build-hoppscotch-desktop.yml:134", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-hoppscotch-agent.yml:112", "how": "secret"}]` |  |
| TAURI_SIGNING_PRIVATE_KEY_PASSWORD | Password of the key that signs the update archives. | yes | hoppscotch-desktop@packages/hoppscotch-desktop, hoppscotch-agent@packages/hoppscotch-agent | release | .github/workflows/build-hoppscotch-desktop.yml:135 | yes |  | `[{"where": "ci", "at": ".github/workflows/build-hoppscotch-desktop.yml:135", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-hoppscotch-agent.yml:113", "how": "secret"}]` |  |
| TAURI_PRIVATE_KEY | The signing key under the name of Tauri 1, set by one job; the same name is a secret of both release workflows. | yes | hoppscotch-desktop@packages/hoppscotch-desktop, hoppscotch-agent@packages/hoppscotch-agent | release | .github/workflows/build-hoppscotch-desktop.yml:346, .github/workflows/build-hoppscotch-agent.yml:319 | no |  | `[{"where": "ci", "at": ".github/workflows/build-hoppscotch-desktop.yml:346", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-hoppscotch-agent.yml:319", "how": "secret"}]` |  |
| TAURI_KEY_PASSWORD | Password of the signing key under the name of Tauri 1. | yes | hoppscotch-desktop@packages/hoppscotch-desktop, hoppscotch-agent@packages/hoppscotch-agent | release | .github/workflows/build-hoppscotch-desktop.yml:347, .github/workflows/build-hoppscotch-agent.yml:320 | no |  | `[{"where": "ci", "at": ".github/workflows/build-hoppscotch-desktop.yml:347", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-hoppscotch-agent.yml:320", "how": "secret"}]` |  |
| APPLE_ID | Apple account that notarises the apps. | yes | hoppscotch-desktop@packages/hoppscotch-desktop, hoppscotch-agent@packages/hoppscotch-agent | release | .github/workflows/build-hoppscotch-desktop.yml:336 | no |  | `[{"where": "ci", "at": ".github/workflows/build-hoppscotch-desktop.yml:336", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-hoppscotch-agent.yml:114", "how": "secret"}]` | notarisation of the Mac apps |
| APPLE_PASSWORD | Password of the Apple account. | yes | hoppscotch-desktop@packages/hoppscotch-desktop, hoppscotch-agent@packages/hoppscotch-agent | release | .github/workflows/build-hoppscotch-desktop.yml:337 | no |  | `[{"where": "ci", "at": ".github/workflows/build-hoppscotch-desktop.yml:337", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-hoppscotch-agent.yml:115", "how": "secret"}]` | notarisation of the Mac apps |
| APPLE_TEAM_ID | Apple team of the account. | yes | hoppscotch-desktop@packages/hoppscotch-desktop, hoppscotch-agent@packages/hoppscotch-agent | release | .github/workflows/build-hoppscotch-desktop.yml:338 | no |  | `[{"where": "ci", "at": ".github/workflows/build-hoppscotch-desktop.yml:338", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-hoppscotch-agent.yml:116", "how": "secret"}]` | notarisation of the Mac apps |
| APPLE_SIGNING_IDENTITY | Identity that signs the Mac apps. | yes | hoppscotch-desktop@packages/hoppscotch-desktop, hoppscotch-agent@packages/hoppscotch-agent | release | .github/workflows/build-hoppscotch-desktop.yml:339 | no |  | `[{"where": "ci", "at": ".github/workflows/build-hoppscotch-desktop.yml:339", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-hoppscotch-agent.yml:117", "how": "secret"}]` | signature of the Mac apps |
| AZURE_TENANT_ID | Azure tenant of the signing service. | yes | hoppscotch-desktop@packages/hoppscotch-desktop, hoppscotch-agent@packages/hoppscotch-agent | release | .github/workflows/build-hoppscotch-desktop.yml:239 | no |  | `[{"where": "ci", "at": ".github/workflows/build-hoppscotch-desktop.yml:239", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-hoppscotch-agent.yml:498", "how": "secret"}]` | signature of the Windows installers |
| AZURE_CLIENT_ID | Azure client of the signing service. | yes | hoppscotch-desktop@packages/hoppscotch-desktop, hoppscotch-agent@packages/hoppscotch-agent | release | .github/workflows/build-hoppscotch-desktop.yml:240 | no |  | `[{"where": "ci", "at": ".github/workflows/build-hoppscotch-desktop.yml:240", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-hoppscotch-agent.yml:499", "how": "secret"}]` | signature of the Windows installers |
| AZURE_CLIENT_SECRET | Secret of the Azure client. | yes | hoppscotch-desktop@packages/hoppscotch-desktop, hoppscotch-agent@packages/hoppscotch-agent | release | .github/workflows/build-hoppscotch-desktop.yml:241 | no |  | `[{"where": "ci", "at": ".github/workflows/build-hoppscotch-desktop.yml:241", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-hoppscotch-agent.yml:500", "how": "secret"}]` | signature of the Windows installers |
| AZURE_ENDPOINT | Secret of the workflows: address of the signing service. | yes |  | release | .github/workflows/build-hoppscotch-desktop.yml:194, .github/workflows/build-hoppscotch-agent.yml:473 | no |  | `[{"where": "ci", "at": ".github/workflows/build-hoppscotch-desktop.yml:194", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-hoppscotch-agent.yml:473", "how": "secret"}]` | signature of the Windows installers |
| AZURE_CODE_SIGNING_NAME | Secret of the workflows: account of the signing service. | yes |  | release | .github/workflows/build-hoppscotch-desktop.yml:194, .github/workflows/build-hoppscotch-agent.yml:473 | no |  | `[{"where": "ci", "at": ".github/workflows/build-hoppscotch-desktop.yml:194", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-hoppscotch-agent.yml:473", "how": "secret"}]` | signature of the Windows installers |
| AZURE_CERT_PROFILE_NAME | Secret of the workflows: certificate profile of the signing service. | yes |  | release | .github/workflows/build-hoppscotch-desktop.yml:194, .github/workflows/build-hoppscotch-agent.yml:473 | no |  | `[{"where": "ci", "at": ".github/workflows/build-hoppscotch-desktop.yml:194", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-hoppscotch-agent.yml:473", "how": "secret"}]` | signature of the Windows installers |
| WINDOWS_SIGN_COMMAND | Signing command written into the Tauri configuration before the build. | no | hoppscotch-desktop@packages/hoppscotch-desktop, hoppscotch-agent@packages/hoppscotch-agent | release | .github/workflows/build-hoppscotch-desktop.yml:196 | no |  | `[{"where": "ci", "at": ".github/workflows/build-hoppscotch-desktop.yml:194", "how": "reference"}, {"where": "ci", "at": ".github/workflows/build-hoppscotch-agent.yml:473", "how": "reference"}]` | signature of the Windows installers |
| ENV_FILE_CONTENT | Secret of the workflow: whole content of the .env file of a desktop build. | yes |  | release | .github/workflows/build-hoppscotch-desktop.yml:110 | no |  | `[{"where": "ci", "at": ".github/workflows/build-hoppscotch-desktop.yml:111", "how": "secret"}]` | a .env of one's own instead of the template |
| HOPPSCOTCH_GITHUB_CHECKOUT_TOKEN | Secret of the workflows: token that checks the repository out. | yes |  | release | .github/workflows/build-hoppscotch-desktop.yml:64 | yes |  | `[{"where": "ci", "at": ".github/workflows/build-hoppscotch-desktop.yml:64", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-hoppscotch-agent.yml:63", "how": "secret"}]` |  |
| HOPPSCOTCH_APPLE_CERTIFICATE | Secret of the workflows: signing certificate. | yes |  | release | .github/workflows/build-hoppscotch-desktop.yml:297 | no |  | `[{"where": "ci", "at": ".github/workflows/build-hoppscotch-desktop.yml:297", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-hoppscotch-agent.yml:92", "how": "secret"}]` | signature of the Mac apps |
| HOPPSCOTCH_APPLE_CERTIFICATE_PASSWORD | Secret of the workflows: password of the certificate. | yes |  | release | .github/workflows/build-hoppscotch-desktop.yml:298 | no |  | `[{"where": "ci", "at": ".github/workflows/build-hoppscotch-desktop.yml:298", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-hoppscotch-agent.yml:93", "how": "secret"}]` | signature of the Mac apps |
| KEYCHAIN_PASSWORD | Secret of the workflows: password of the keychain the certificate is put in. | yes |  | release | .github/workflows/build-hoppscotch-desktop.yml:299 | no |  | `[{"where": "ci", "at": ".github/workflows/build-hoppscotch-desktop.yml:299", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-hoppscotch-agent.yml:94", "how": "secret"}]` | signature of the Mac apps |
| DOCKER_USERNAME | Secret of the workflow: Docker Hub account. | yes |  | release | .github/workflows/release-push-docker.yml:36 | yes |  | `[{"where": "ci", "at": ".github/workflows/release-push-docker.yml:36", "how": "secret"}]` |  |
| DOCKER_PASSWORD | Secret of the workflow: password of the Docker Hub account. | yes |  | release | .github/workflows/release-push-docker.yml:37 | yes |  | `[{"where": "ci", "at": ".github/workflows/release-push-docker.yml:37", "how": "secret"}]` |  |
| DOCKER_ORG_NAME | Secret of the workflow: Docker Hub organisation. | yes |  | release | .github/workflows/release-push-docker.yml:51 | yes |  | `[{"where": "ci", "at": ".github/workflows/release-push-docker.yml:51", "how": "secret"}]` |  |
| DOCKER_BACKEND_CONTAINER_NAME | Secret of the workflow: name of the back end's image. | yes |  | release | .github/workflows/release-push-docker.yml:51 | yes |  | `[{"where": "ci", "at": ".github/workflows/release-push-docker.yml:51", "how": "secret"}]` |  |
| DOCKER_FRONTEND_CONTAINER_NAME | Secret of the workflow: name of the web app's image. | yes |  | release | .github/workflows/release-push-docker.yml:66 | yes |  | `[{"where": "ci", "at": ".github/workflows/release-push-docker.yml:66", "how": "secret"}]` |  |
| DOCKER_SH_ADMIN_CONTAINER_NAME | Secret of the workflow: name of the dashboard's image. | yes |  | release | .github/workflows/release-push-docker.yml:81 | yes |  | `[{"where": "ci", "at": ".github/workflows/release-push-docker.yml:81", "how": "secret"}]` |  |
| DOCKER_AIO_CONTAINER_NAME | Secret of the workflow: name of the all-in-one image. | yes |  | release | .github/workflows/release-push-docker.yml:96 | yes |  | `[{"where": "ci", "at": ".github/workflows/release-push-docker.yml:96", "how": "secret"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | external | needed_for | unit_root |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| hoppscotch-backend | Login | form | @submit.prevent="signInWithEmail" | The web app sends a sign-in link to an e-mail address; an unknown address becomes a new user. | packages/hoppscotch-common/src/components/firebase/Login.vue:47 | packages/hoppscotch-backend/src/auth/auth.service.ts:257 | `{"from": "registration", "env": [], "at": "packages/hoppscotch-backend/src/auth/auth.service.ts:217"}` | SMTP server | Sign-in with an e-mail link, Saving of a request to a personal collection, with sync, Creation of a workspace, Invitation to a workspace, Creation of a personal access token, Creation of a mock server |  |
| hoppscotch-backend | Login | external provider | @click="provider.action" | The web app signs in with a Google account. | packages/hoppscotch-common/src/components/firebase/Login.vue:27 | packages/hoppscotch-backend/src/auth/auth.controller.ts:113 | `{"from": "external", "env": [], "at": "packages/hoppscotch-backend/src/auth/auth.controller.ts:105"}` | Google OAuth | Sign-in with an external provider |  |
| hoppscotch-backend | Login | external provider | @click="provider.action" | The web app signs in with a GitHub account. | packages/hoppscotch-common/src/components/firebase/Login.vue:27 | packages/hoppscotch-backend/src/auth/auth.controller.ts:140 | `{"from": "external", "env": [], "at": "packages/hoppscotch-backend/src/auth/auth.controller.ts:132"}` | GitHub OAuth | Sign-in with an external provider |  |
| hoppscotch-backend | Login | external provider | @click="provider.action" | The web app signs in with a Microsoft account. | packages/hoppscotch-common/src/components/firebase/Login.vue:27 | packages/hoppscotch-backend/src/auth/auth.controller.ts:167 | `{"from": "external", "env": [], "at": "packages/hoppscotch-backend/src/auth/auth.controller.ts:159"}` | Microsoft OAuth | Sign-in with an external provider |  |
| hoppscotch-backend | Admin login | form | @submit.prevent="signInWithEmail" | The dashboard sends a sign-in link; the only user of a new instance becomes its administrator. | packages/hoppscotch-sh-admin/src/components/app/Login.vue:58 | packages/hoppscotch-backend/src/auth/auth.service.ts:371 | `{"from": "registration", "env": [], "at": "packages/hoppscotch-backend/src/auth/auth.service.ts:376"}` | SMTP server | Sign-in of the administrator, Change of the instance's configuration, Invitation of a user to the instance, Removal of users from the instance, Reading of the instance's metrics, Automation of an instance with an infrastructure token |  |
| hoppscotch-backend | Admin login | external provider | @click="signInWithGoogle" | The dashboard signs in with a Google account. | packages/hoppscotch-sh-admin/src/components/app/Login.vue:39 | packages/hoppscotch-backend/src/auth/auth.controller.ts:113 | `{"from": "external", "env": [], "at": "packages/hoppscotch-backend/src/auth/auth.controller.ts:105"}` | Google OAuth | Sign-in of the administrator |  |
| hoppscotch-backend | Admin login | external provider | @click="signInWithGithub" | The dashboard signs in with a GitHub account. | packages/hoppscotch-sh-admin/src/components/app/Login.vue:32 | packages/hoppscotch-backend/src/auth/auth.controller.ts:140 | `{"from": "external", "env": [], "at": "packages/hoppscotch-backend/src/auth/auth.controller.ts:132"}` | GitHub OAuth | Sign-in of the administrator |  |
| hoppscotch-backend | Admin login | external provider | @click="signInWithMicrosoft" | The dashboard signs in with a Microsoft account. | packages/hoppscotch-sh-admin/src/components/app/Login.vue:46 | packages/hoppscotch-backend/src/auth/auth.controller.ts:167 | `{"from": "external", "env": [], "at": "packages/hoppscotch-backend/src/auth/auth.controller.ts:159"}` | Microsoft OAuth | Sign-in of the administrator |  |
| hoppscotch-backend | Device login | token | /auth/desktop?redirect_uri= | The desktop app takes session tokens from a browser that is already signed in. | packages/hoppscotch-selfhost-web/src/pages/device-login.vue:130 | packages/hoppscotch-backend/src/auth/auth.controller.ts:202 | `{"from": "registration", "env": [], "at": "packages/hoppscotch-backend/src/auth/auth.service.ts:217"}` |  | Sign-in from the desktop app |  |
| hoppscotch-backend |  | token | collection/:id | The CLI reads a collection or an environment with a personal access token a signed-in user created. | packages/hoppscotch-backend/src/access-token/access-token.controller.ts:81 | packages/hoppscotch-backend/src/guards/rest-pat-auth.guard.ts:25 | `{"from": "registration", "env": [], "at": "packages/hoppscotch-backend/src/access-token/access-token.service.ts:86"}` |  | Run of a collection from the CLI |  |
| hoppscotch-backend |  | token | path: 'infra' | An outside tool calls the infrastructure routes with a token an administrator created. | packages/hoppscotch-backend/src/infra-token/infra-token.controller.ts:59 | packages/hoppscotch-backend/src/guards/infra-token.guard.ts:32 | `{"from": "registration", "env": [], "at": "packages/hoppscotch-backend/src/infra-token/infra-token.service.ts:86"}` |  | Automation of an instance with an infrastructure token |  |
| hoppscotch-agent@packages/hoppscotch-agent | Registration code | token | /verify-registration | The web app registers with the six-digit code the Agent shows and then calls it with the key it got. | packages/hoppscotch-agent/src-tauri/src/route.rs:18 | packages/hoppscotch-agent/src-tauri/src/controller.rs:225 | `{"from": "registration", "env": [], "at": "packages/hoppscotch-agent/src-tauri/src/controller.rs:151"}` |  | Registration of the web app with the Agent | packages/hoppscotch-agent/src-tauri |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| packages/hoppscotch-desktop/plugin-workspace (the crates relay, tauri-plugin-appload, tauri-plugin-relay, their two npm packages and the example tauri-app) and packages/hoppscotch-relay belong to no node | vendored: the desktop app, the Agent, the kernel and the web app take these plugins from GitHub by revision (packages/hoppscotch-desktop/src-tauri/Cargo.toml:32, packages/hoppscotch-agent/src-tauri/Cargo.toml:35, packages/hoppscotch-kernel/package.json:61), so no code of the running product reaches the copies in the repository |
| how the desktop app verifies, stores and serves the downloaded bundle, and how a request is sent natively, are not drawn below the plugin calls | the code is in the git dependencies tauri-plugin-appload and tauri-plugin-relay, outside the checkout; the arrows stop at the lines that call or register them |
| firebase.json, .firebaserc, firestore.rules, firestore.indexes.json and netlify.toml belong to no node, and no Firebase Hosting, Firestore or Netlify node is drawn | stale deployment files: both publish packages/hoppscotch-web/dist (firebase.json:10, netlify.toml:7), a package that is no longer in the repository, and no code uses a Firebase SDK |
| .husky, commitlint.config.js, devenv.nix, devenv.yaml, devenv.lock, .envrc, .devcontainer, jsconfig.json, tailwind.config.ts and the .github issue and pull request templates belong to no node | tooling of the development environment and repository housekeeping |
| the hosted Hoppscotch cloud (api.hoppscotch.io, the default back end of the GraphQL client and of the CLI when no server is given) is not a node | it is another installation of this same back end, run by others: packages/hoppscotch-common/src/helpers/backend/GQLClient.ts:31 and packages/hoppscotch-cli/src/utils/getters.ts:194 only name its address |
| the arrows from the back-end client to a group of GraphQL operations cite the GraphQL document or the resolver, not a call | the client calls typed documents generated into src/helpers/backend/graphql.ts, which is not in the repository: operation names join the two sides, not a line of code |
| the modules a script imports from a URL, and the type definitions the script editor fetches for those of esm.sh (packages/hoppscotch-common/src/components/MonacoScriptEditor.vue:186), are not drawn | the address is the one the user writes in the script and the loader is faraday-cage's, a dependency (packages/hoppscotch-js-sandbox/src/cage-modules/default.ts:67) |
| export of collections to a GitHub Gist (packages/hoppscotch-common/src/helpers/gist.ts; the import from a gist is drawn) and the AI features (packages/hoppscotch-common/src/helpers/aichat, components/aiexperiments) are not flows | the self-hosted build switches them off or gives them no platform implementation (packages/hoppscotch-selfhost-web/src/main.ts:182 sets exportAsGIST false, and no experiments platform is passed): whether a person can reach them was not established |
| what Proxyscotch and the browser extension do with a request, and their call to the user's API, are not drawn | both are outside the repository: the proxy is a service of others, the extension is in another repository |
| the code-signing and notarisation services the build workflows use (Apple certificates, Azure Trusted Signing) and the upload of the installers to the update server are not nodes or arrows | they appear only as secrets and steps of the two build workflows, and the release to releases.hoppscotch.com is not in any workflow of the repository |
| the desktop app's own sign-in with an e-mail link or a provider (packages/hoppscotch-selfhost-web/src/platform/auth/desktop/index.ts) is drawn only as the hand-off of tokens from the browser | the login modal shows only the hand-off there (customLoginSelectorUI, packages/hoppscotch-common/src/components/firebase/Login.vue:9 and packages/hoppscotch-selfhost-web/src/platform/auth/desktop/index.ts:370); the file also calls /auth/signin?origin=desktop and /auth/verify and listens to the deep links of the app (line 453): what still reaches them was not established |
| subscriptions are drawn as PubSub to Sync, without the WebSocket of /graphql | the transport is the framework's (subscriptions-transport-ws in packages/hoppscotch-backend/src/app.module.ts:60 and the SubscriptionClient of the front end): no line of the project joins a publish to the client that receives it |

### Of the graph

| what | class |
| --- | --- |
| three pairs of modules share a name: hoppscotch-desktop, hoppscotch-agent and tauri-app are each an npm package and a Cargo crate. The modules keep the name their manifest declares; every entry that names one of them also carries module_root (or from_root and to_root on an edge), which is the only way to tell them apart | shared_name |
| packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload and tauri-plugin-relay each hold an npm package and a Cargo crate in the same root, with different names | shared_root |
| the front ends call the back end through typed documents generated by graphql-codegen into src/helpers/backend/graphql.ts (common, sh-admin) and src/api/generated/graphql.ts (selfhost-web); those files are outside git and need the back end's schema, which exists only after the back end has run. The join is therefore from the .graphql document (the caller) to the resolver method whose name is the document's root field: 229 documents join 167 of the 185 operations | generated_client |
| the TypeScript and Vue lines that use each generated document (the *Document constants passed to runMutation, runGQLQuery, runGQLSubscription, useQuery, useMutation, usePagedQuery) are not listed: several hundred call sites; a row of routes stops at the document file | caller_not_enumerated |
| 18 GraphQL operations have no document in the repository: admin, removeUserByAdmin, makeUserAdmin, removeUserAsAdmin, userInvited, deleteAllVariablesFromTeamEnvironment, searchForRequest, userCollection, exportUserCollectionToJSON, deleteUserEnvironments, userEnvironmentDeleteMany, userRESTRequests, userGQLRequests, userRequest, userSettingsCreated, updateUserSessions, userUpdated, userDeleted (some are marked deprecated in the resolver) | one_sided |
| REST routes with no caller in the repository: the nine /v1/infra/* routes (meant for outside tools with an infrastructure token), the three OAuth callbacks (called by the providers), GET /health, GET /api-docs, and on the Agent GET /registered-handshake, DELETE /registrations/:auth_key and POST /log-sink | one_sided |
| the seven routes of webapp-server have no caller written in the repository: the desktop app reaches them through the download function of the tauri-plugin-appload git dependency, given only the server URL (packages/hoppscotch-desktop/src/composables/useAppInitialization.ts:233) | one_sided |
| POST /upload/organization/{id}/logo, written at packages/hoppscotch-common/src/composables/useFileUpload.ts:147, is not a route of this back end, and no component uses that composable: it belongs to another edition of the back end | one_sided |
| three desktop commands have no invoke in the repository: is_portable, read_log, get_appload_registry | one_sided |
| the 50 @ResolveField methods are not entry points: the documents that ask infra, team, me or collection select fields that other resolvers compute (InfraResolver, TeamMemberResolver, TeamEnvsTeamResolver, UserSettingsUserResolver, UserHistoryUserResolver and others), so one document may run several resolver methods beyond its root field | resolve_field |
| a NestJS route's path is in three places: URI versioning enabled in main.ts:96, the controller's path and version (controller_at), and the method decorator (at, with its literal); /mock and /ping and /health are not versioned | composed_path |
| every call from a front end to the back end builds its address from VITE_BACKEND_API_URL, VITE_BACKEND_GQL_URL or VITE_BACKEND_WS_URL, which already hold the /v1 or /graphql suffix (.env.example:34 to 36): the join holds by method and the rest of the path | address_from_environment |
| packages/hoppscotch-selfhost-web/src/platform/auth/web/index.ts:59, the desktop auth platform and packages/hoppscotch-sh-admin/src/helpers/backend/rest/authQuery.ts:5 post a GraphQL query written as a string (the signed-in user) with axios, outside the generated documents | inline_graphql |
| the pages of the web app and of the dashboard are files: vite-plugin-pages with routeStyle nuxt builds the routes (packages/hoppscotch-selfhost-web/vite.config.ts:107, packages/hoppscotch-sh-admin/vite.config.ts:29), and the web app takes its pages from two folders, packages/hoppscotch-common/src/pages and its own src/pages; no line writes a path | file_based_routing |
| entry_points.action is empty: the controls of 407 .vue files (335 in hoppscotch-common, 56 in sh-admin, the rest in the other front ends) were not listed one by one; the flows of system.json cite the controls they start from | not_enumerated |
| test files are grouped by module and runner with a count (236 spec files in the Node packages, plus the Rust tests), not listed one by one | not_enumerated |
| stores gives, for each table, the service files that write and read it, not every call; the readers and writers of the keys of the local store persistence.v1 are given as the persistence service and the kernel's two implementations | not_enumerated |
| the code that sends requests natively (relay), loads bundles (tauri-plugin-appload) and bridges both to the page (tauri-plugin-relay) is taken from GitHub by revision; the copies under packages/hoppscotch-desktop/plugin-workspace and packages/hoppscotch-relay are not what the apps build, so they have modules but no edges from the apps | git_dependency |
| the web app runs in a browser and inside the desktop window; getKernelMode (packages/hoppscotch-kernel/src/index.ts:42) chooses at run time the web or desktop implementation of relay, store and io, and packages/hoppscotch-selfhost-web/src/main.ts:36 the platform (auth, interceptors) | same_code_two_hosts |
| firebase.json and netlify.toml publish packages/hoppscotch-web/dist, a package that is not in the repository; no code uses Firebase or Firestore | stale_configuration |
| a PostHog project key is written in packages/hoppscotch-backend/src/posthog/posthog.service.ts:12; the compose files and .env.example write a database password and an example encryption key (docker-compose.yml:156, .env.example:6), which the back end warns about at start (packages/hoppscotch-backend/src/main.ts:42) | secret_in_source |
| run_and_observe needs a PostgreSQL database with the migrations applied and the InfraConfig rows; sign-in needs either an SMTP server (the link by e-mail) or the client id and secret of a provider, all configured in the database from the dashboard's first-time setup | needs_credentials |

### Of the commands

| unit | what | why | class | unit_root |
| --- | --- | --- | --- | --- |
| @hoppscotch/selfhost-web | no test file | the tests of the web app are those of @hoppscotch/common | no_tests |  |
| hoppscotch-sh-admin | no test file | no spec file and no runner in the package | no_tests |  |
| @hoppscotch/data | no test file | no spec file and no runner in the package | no_tests |  |
| @hoppscotch/kernel | no test file | no spec file and no runner in the package | no_tests |  |
| @hoppscotch/codemirror-lang-graphql | no test file | mocha is a dependency (packages/codemirror-lang-graphql/package.json:27) but no script or test file uses it | no_tests |  |
| hoppscotch-agent@packages/hoppscotch-agent | no test file in the npm module | only the crate of the same name has a test | no_tests | packages/hoppscotch-agent |
| hoppscotch-selfhost-web/webapp-server | no test file | the README writes go test ./... (packages/hoppscotch-selfhost-web/webapp-server/README.md:102) and no _test.go file exists | no_tests |  |
| tauri-plugin-relay | no test | no #[test] in the crate | no_tests |  |
| @CuriousCorrelation/plugin-appload | no test file | a pretest script with no test script | no_tests |  |
| @CuriousCorrelation/plugin-relay | no test file | a pretest script with no test script | no_tests |  |
| @hoppscotch/selfhost-web | no test drives the Web app and its screens | no browser runner (Playwright, Cypress or other) in the repository | no_ui_tests |  |
| hoppscotch-sh-admin | no test drives the Admin dashboard and its screens | no browser runner in the repository | no_ui_tests |  |
| hoppscotch-desktop@packages/hoppscotch-desktop | no test drives the Desktop app | no WebDriver or other runner for its window in the repository | no_ui_tests | packages/hoppscotch-desktop |
| hoppscotch-agent@packages/hoppscotch-agent | no test drives the Agent's window | no WebDriver or other runner for its window in the repository | no_ui_tests | packages/hoppscotch-agent |
| @hoppscotch/selfhost-web | no debug command | a page: it is debugged in the browser, no configuration declares it | no_debug |  |
| hoppscotch-sh-admin | no debug command | a page: it is debugged in the browser, no configuration declares it | no_debug |  |
| @hoppscotch/common | no debug command | a front-end library: it is debugged in the browser, with the web app | no_debug |  |
| hoppscotch-desktop@packages/hoppscotch-desktop | no debug command | a page: it is debugged in the window's developer tools, no configuration declares it | no_debug | packages/hoppscotch-desktop |
| hoppscotch-desktop@packages/hoppscotch-desktop | no debug command | no configuration of a native debugger, and Rust has no single documented way to attach | no_debug | packages/hoppscotch-desktop/src-tauri |
| hoppscotch-agent@packages/hoppscotch-agent | no debug command | a page: it is debugged in the window's developer tools, no configuration declares it | no_debug | packages/hoppscotch-agent |
| hoppscotch-agent@packages/hoppscotch-agent | no debug command | no configuration of a native debugger, and Rust has no single documented way to attach | no_debug | packages/hoppscotch-agent/src-tauri |
| hoppscotch-app | no debug command | a virtual root | no_debug |  |
| hoppscotch-sh-admin | the port of vite preview | the configuration gives the port of the development server only | port_not_declared |  |
| hoppscotch-desktop@packages/hoppscotch-desktop | the port of vite preview | the configuration gives the port of the development server only | port_not_declared | packages/hoppscotch-desktop |
| hoppscotch-agent@packages/hoppscotch-agent | the port of vite preview | the configuration gives the port of the development server only | port_not_declared | packages/hoppscotch-agent |
| tauri-app@packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app | the port of vite preview | the configuration gives the port of the development server only | port_not_declared | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app |
| @hoppscotch/common | the port of vite and of vite preview | the package has no Vite configuration | port_not_declared |  |
| hoppscotch-app | lint, typecheck, lintfix, pre-commit (pnpm -r do-lint and do-typecheck), preinstall (npx only-allow pnpm), prepare (husky); the two git hooks of .husky; the scripts of devenv.nix (lima, colima, docker logs, status and clean-up, db-reset) | checks, guards and housekeeping; db-reset and docker-clean-all destroy data | other_kind |  |
| hoppscotch-backend | format, lint | style | other_kind |  |
| @hoppscotch/cli | prettier-format, do-typecheck | style and types | other_kind |  |
| @hoppscotch/common | lint, lint:ts, prod-lint, lintfix, do-lint, do-typecheck, do-lintfix | style and types | other_kind |  |
| @hoppscotch/data | do-typecheck | types | other_kind |  |
| @hoppscotch/js-sandbox | lint, lintfix, clean, do-lint, do-lintfix, do-typecheck | style, types and clean-up | other_kind |  |
| @hoppscotch/kernel | lint, lintfix, do-lint, do-lintfix, do-typecheck | style and types | other_kind |  |
| @hoppscotch/selfhost-web | lint, lint:ts, prod-lint, lintfix, do-lint, do-typecheck, do-lintfix | style and types | other_kind |  |
| hoppscotch-desktop@packages/hoppscotch-desktop | lint, lint:ts, lintfix, prod-lint, do-lint, do-typecheck, do-lintfix, and tauri, a pass-through to the Tauri CLI | style and types | other_kind | packages/hoppscotch-desktop |
| hoppscotch-agent@packages/hoppscotch-agent | lint, lint:ts, lintfix, prod-lint, do-lint, do-typecheck, do-lintfix, and tauri, a pass-through to the Tauri CLI; the signing step of the portable build | style, types and release | other_kind | packages/hoppscotch-agent |
| tauri-app@packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app | tauri, a pass-through to the Tauri CLI | it has no words of its own | other_kind | packages/hoppscotch-desktop/plugin-workspace/tauri-plugin-appload/examples/tauri-app |
|  | the release workflow builds and pushes the four targets of prod.Dockerfile with docker/build-push-action and assembles the tags with docker buildx imagetools (.github/workflows/release-push-docker.yml:41, :148) | release; the builds are steps of an action, with no command words | other_kind |  |
| hoppscotch-app | generate-ui (pnpm -r do-build-ui, package.json:21) builds nothing | no package declares do-build-ui | not_established |  |
| @hoppscotch/cli | the script debugger (node debugger.js 9999, packages/hoppscotch-cli/package.json:20) is not an entry | debugger.js is not in the repository | not_established |  |
| hoppscotch-selfhost-web/webapp-server | docker build -t hoppscotch-webapp-server . (packages/hoppscotch-selfhost-web/webapp-server/README.md:14) is not an entry | the folder has no Dockerfile | not_established |  |
| hoppscotch-backend | where a build of the back end puts main.js, dist/main (package.json) or dist/src/main.js (the images) | it depends on the files the compiler includes; nothing was built | not_established |  |
| @hoppscotch/cli | the variables the CLI reads by the names a user's environment gives (packages/hoppscotch-cli/src/utils/request.ts:48) are not listed | the names are data; the tests set theirs themselves | not_established |  |
| hoppscotch-backend | the variables that only devenv.nix sets for third-party tools (PRISMA_*_ENGINE_*, LD_LIBRARY_PATH, DOCKER_BUILDKIT, COMPOSE_DOCKER_CLI_BUILD, devenv.nix:44 to :54), HOPP_LINT_FOR_PROD of the lint scripts and the names vite-envs.d.ts declares and no code reads are not in environment | no code of the project reads them when it is tested, started, built, prepared or released | not_established |  |
| hoppscotch-backend | sign-in providers, SMTP, token secrets and limits are rows of the InfraConfig table, not variables | they are written by the dashboard's first-time setup and loaded at start (packages/hoppscotch-backend/src/infra-config/helper.ts:97); only PROXY_APP_URL is also a variable | not_established |  |
| hoppscotch-backend | no account can be had for a local run of the Web app or of the Admin dashboard without an SMTP server or an external provider | no seed and no password form: a new instance first needs its setup, SMTP is off by default (packages/hoppscotch-backend/src/infra-config/helper.ts:197), and the sign-in link is only in the e-mail; its token is a row of VerificationToken | no_test_account |  |
| hoppscotch-backend | the sign-in with Google, GitHub or Microsoft needs a client id and secret of that provider and an account there | the values are set in the instance's configuration from the dashboard | external_account_required |  |
| @hoppscotch/cli | the tests of hopp test with an access token need an account on a staging server | packages/hoppscotch-cli/src/__tests__/e2e/commands/test.spec.ts:926 writes its address; the block is skipped | external_account_required |  |
| hoppscotch-backend | a PostHog project key at packages/hoppscotch-backend/src/posthog/posthog.service.ts:12 | a literal of the code | secret_in_source |  |
|  | a database password at docker-compose.yml:44, :156 and :196, docker-compose.deploy.yml:10, .env.example:3, devenv.nix:43, .github/workflows/tests.yml:41 and packages/hoppscotch-backend/package.json:26, and an encryption key at .env.example:6 and .github/workflows/tests.yml:42 | example values written in the configuration; the back end warns about them at start (packages/hoppscotch-backend/src/main.ts:42) | secret_in_source |  |
|  | the publication of the installers and of the update manifest to releases.hoppscotch.com and to the hoppscotch/releases repository | the workflows only upload artifacts (.github/workflows/build-hoppscotch-desktop.yml:498) | outside_repository |  |
| hoppscotch-app | aio_run.mjs has no test | No test file covers aio_run.mjs, and the root test script only forwards to the members (package.json:20). | no_tests |  |
