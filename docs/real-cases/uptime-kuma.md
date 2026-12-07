# Uptime Kuma (`uptime-kuma`)

Written by `python tests/references/case_pages.py` from the references in `examples/uptime-kuma/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/louislam/uptime-kuma |
| commit | e24ab8732dc395234c8824c47a57465f86f9ecd1 |
| licence | MIT (vendored server/modules/prometheus-api-metrics is Apache-2.0) |
| why | Single-package Node.js (Express + Socket.io + Better Auth + OpenAPI + MCP) and Vue 3/Vite monitoring platform backed by SQLite or MariaDB/MySQL via Knex and RedBeanNode, with 28 monitor types, 114 notification providers, public status pages, Prometheus metrics, embedded MariaDB, Cloudflared tunnel, and nested utility npm packages and Go binaries under extra/. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 76 |
| flows | 22 |
| flow steps | 113 |
| modules | 6 |
| entry points | 106 |
| routes joined to callers | 17 |
| external calls | 25 |
| stores | 37 |
| declared commands | 44 |
| proposed commands | 1 |
| environment variables | 78 |
| of which secret | 16 |
| logins | 5 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Uptime Kuma | altro |  |  |  | Self-hosted uptime monitoring platform combining a Vue 3/Vite SPA, an Express/Socket.io/Better Auth/OpenAPI/MCP monitoring server, SQLite/MariaDB/MySQL persistence, public status pages, Prometheus metrics, and Go/Node operational utilities. | server, src, db, public, index.html, package.json, vite.config.mjs, extra, docker, compose.yaml, ecosystem.config.js | `[{"at": "package.json:2", "has": "\"name\": \"uptime-kuma\""}, {"at": "server/server.js:24", "has": "Welcome to Uptime Kuma"}]` |  |  |  |  |  |  |
| Web application | applicazione |  | Uptime Kuma | Browser | Vue 3 single-page application bundled with Vite serving first-time setup, operator authentication, real-time monitor dashboard, maintenance and settings management, and public status pages. | index.html, src, public | `[{"at": "src/router.js:194", "has": "export const router = createRouter({"}, {"at": "vite.config.mjs:20", "has": "vue(),"}]` |  |  |  |  |  |  |
| Monitoring server | servizio o API |  | Uptime Kuma | Node.js runtime | Node.js Express and Socket.io server that runs monitor probes, stores heartbeats and uptime aggregates, dispatches alerts, exposes Better Auth, OpenAPI, MCP, push, badge, status-page, and Prometheus endpoints, and runs background maintenance jobs. | server | `[{"at": "server/server.js:119", "has": "const server = UptimeKumaServer.getInstance();"}, {"at": "server/server.js:1460", "has": "server.httpServer.listen(port, hostname"}]` |  |  |  |  |  |  |
| Primary database | database |  | Uptime Kuma | SQLite, MariaDB, Mysql | Relational database storing monitors, heartbeats, uptime aggregates, users, sessions, API keys, notifications, status pages, incidents, maintenance windows, and settings across SQLite (default), external MariaDB/MySQL, or embedded MariaDB. | db, server/database.js, server/setup-database.js, server/embedded-mariadb.js | `[{"at": "db/knex_init_db.js:66", "has": "createTable(\"monitor\""}, {"at": "server/database.js:154", "has": "Database.sqlitePath = path.join(Database.dataDir, \"kuma.db\");"}]` |  |  |  |  |  |  |
| Data directory | filesystem |  | Uptime Kuma |  | Runtime data directory (./data/ or DATA_DIR) holding kuma.db, db-config.json, uploaded status-page icons, real-browser screenshots, Docker TLS client certificates, embedded MariaDB data, and error.log. | server/database.js::initDataDir, server/database.js::readDBConfig, server/uptime-kuma-server.ts::errorLog | `[{"at": "server/database.js:152", "has": "Database.dataDir = process.env.DATA_DIR"}, {"at": "server/database.js:223", "has": "db-config.json"}]` |  |  |  |  |  |  |
| Push agent and CLI utilities | altro |  | Uptime Kuma | Node.js runtime | Container healthcheck binary, standalone Go push client, password and 2FA recovery CLIs, Docker build definitions, PM2 ecosystem config, and release/validation scripts. | extra, docker, compose.yaml, ecosystem.config.js | `[{"at": "extra/healthcheck.go:74", "has": "resp, err := client.Get(url)"}, {"at": "ecosystem.config.js:4", "has": "name: \"uptime-kuma\""}]` |  |  |  |  |  |  |
| Entry router and setup screens | schermata |  | Web application | Browser | Initial entry page router and first-run database selection and administrator account creation wizards. | src/pages/Entry.vue, src/pages/SetupDatabase.vue, src/pages/Setup.vue | `[{"at": "src/pages/SetupDatabase.vue:228", "has": "await axios.post(\"/setup-database\""}, {"at": "src/pages/Setup.vue:122", "has": "fetch(baseURL + \"/api/setup\""}]` |  |  |  |  |  |  |
| Sign-in screen | schermata |  | Web application | Browser | Username/password and TOTP two-factor authentication form backed by Better Auth client sessions. | src/components/Login.vue, src/auth-client.ts, src/layouts/Layout.vue | `[{"at": "src/components/Login.vue:4", "has": "aria-label=\"Login Form\""}, {"at": "src/auth-client.ts:29", "has": "authClient.signIn.username"}]` |  |  |  |  |  |  |
| Monitor dashboard and details | schermata |  | Web application | Browser | Real-time dashboard showing monitor list, uptime counters, heartbeat history, response-time charts, TLS/domain status, and pause/resume/clear controls over Socket.io. | src/pages/Dashboard.vue, src/pages/DashboardHome.vue, src/pages/List.vue, src/pages/Details.vue, src/mixins/socket.js, src/beat-state.ts, src/beat-version-throttle.ts, src/dashboard-progress.ts, src/heartbeat-history.ts, src/monitor-list-window.ts | `[{"at": "src/router.js:53", "has": "path: \"/dashboard\""}, {"at": "src/mixins/socket.js:153", "has": "socket = io(url, {"}]` |  |  |  |  |  |  |
| Monitor editor | schermata |  | Web application | Browser | Form for creating, editing, and cloning monitors across all 28+ monitor types, assigning tags, proxies, Docker hosts, remote browsers, and notification channels. | src/pages/EditMonitor.vue | `[{"at": "src/pages/EditMonitor.vue:4421", "has": "this.$root.add(this.monitor"}, {"at": "src/pages/EditMonitor.vue:4440", "has": "emit(\"editMonitor\", this.monitor"}]` |  |  |  |  |  |  |
| Status page management screens | schermata |  | Web application | Browser | Operator screens to list, create, and open status pages for editing. | src/pages/ManageStatusPage.vue, src/pages/AddStatusPage.vue | `[{"at": "src/router.js:141", "has": "path: \"/manage-status-page\""}, {"at": "src/pages/AddStatusPage.vue:90", "has": "emit(\"addStatusPage\", this.title, this.slug"}]` |  |  |  |  |  |  |
| Public status page | schermata |  | Web application | Browser | Public status page view (with inline edit and incident posting mode for logged-in operators) polling monitor status, uptime, maintenance notices, and incident history. | src/pages/StatusPage.vue, src/mixins/public.js | `[{"at": "src/pages/StatusPage.vue:1054", "has": "axios.get(\"/api/status-page/\" + this.slug)"}, {"at": "src/pages/StatusPage.vue:1303", "has": "emit(\"postIncident\", this.slug, this.incident"}]` |  |  |  |  |  |  |
| Maintenance management screens | schermata |  | Web application | Browser | Operator screens to create, edit, clone, pause, resume, and delete scheduled or manual maintenance windows linked to monitors and status pages. | src/pages/ManageMaintenance.vue, src/pages/EditMaintenance.vue | `[{"at": "src/router.js:149", "has": "path: \"/maintenance\""}, {"at": "src/pages/EditMaintenance.vue:847", "has": "emit(\"editMaintenance\", this.maintenance"}]` |  |  |  |  |  |  |
| Settings screens | schermata |  | Web application | Browser | Tabbed settings interface managing general options, appearance, notifications, Cloudflared reverse proxy, tags, monitor history/database shrink, Docker hosts, remote browsers, security/2FA, API keys, proxies, and about info. | src/pages/Settings.vue, src/components/settings, src/components/NotificationDialog.vue, src/components/APIKeyDialog.vue, src/components/DockerHostDialog.vue, src/components/RemoteBrowserDialog.vue, src/components/TwoFADialog.vue | `[{"at": "src/pages/Settings.vue:215", "has": "emit(\"setSettings\", this.settings"}, {"at": "src/components/NotificationDialog.vue:468", "has": "emit(\"addNotification\""}]` |  |  |  |  |  |  |
| Authentication and setup API | autenticazione |  | Monitoring server |  | Better Auth HTTP handler, first-admin setup and env-based seeding, TOTP 2FA, API key verification, HTTP Basic auth for /metrics, rate limiting, and optional Have I Been Pwned password checks. | server/better-auth.ts, server/auth.ts, server/routers/better-auth-router.ts, server/initial-admin.ts, server/socket-handlers/better-auth-socket-handler.ts, server/rate-limiter.js, server/password-hash.js | `[{"at": "server/routers/better-auth-router.ts:24", "has": "betterAuthRouter.all(\"/api/auth/*\""}, {"at": "server/routers/better-auth-router.ts:41", "has": "betterAuthRouter.post(\"/api/setup\""}, {"at": "server/auth.ts:231", "has": "export async function requireApiKey"}]` | ALL /api/auth/*, POST /api/setup |  |  |  |  |  |
| Database setup bootstrap server | servizio o API |  | Monitoring server |  | Temporary pre-boot Express server started when db-config.json is absent so the operator can choose SQLite, external MariaDB/MySQL, or embedded MariaDB before the main server initializes. | server/setup-database.js, server/embedded-mariadb.js | `[{"at": "server/setup-database.js:170", "has": "app.post(\"/setup-database\""}, {"at": "server/embedded-mariadb.js:61", "has": "async start()"}]` | GET /setup-database-info, POST /setup-database |  |  |  |  |  |
| Socket.io real-time gateway | gateway |  | Monitoring server |  | Authenticated Socket.io command and event gateway serving monitor CRUD, deferred dashboard hydration, live heartbeat broadcasts, notification/API-key/proxy/Docker/remote-browser/status-page/database management. | server/server.js, server/uptime-kuma-server.ts, server/client.js, server/login-lists.ts, server/heartbeat-emit.ts, server/socket-handlers/api-key-socket-handler.js, server/socket-handlers/chart-socket-handler.js, server/socket-handlers/database-socket-handler.js, server/socket-handlers/docker-socket-handler.js, server/socket-handlers/general-socket-handler.js, server/socket-handlers/proxy-socket-handler.js, server/socket-handlers/remote-browser-socket-handler.js, server/socket-handlers/status-page-socket-handler.js | `[{"at": "server/server.js:386", "has": "io.on(\"connection\", async (socket) => {"}, {"at": "server/server.js:422", "has": "socket.on(\"add\", async (monitor, callback) => {"}]` |  |  |  |  |  |  |
| Monitor execution engine | funzionalità |  | Monitoring server |  | Per-monitor polling scheduler executing HTTP/keyword/JSON-query, TCP, Ping, DNS, Docker, Playwright real-browser, Globalping, gRPC, database, queue, SNMP, RADIUS, SFTP, SMTP, Steam, and WebSocket checks with retry and TLS expiry tracking. | server/model/monitor.js, server/monitor-types, server/monitor-conditions, server/monitor-tls.ts, server/jsonata-sandbox.js, server/radius-client.js, server/modules/ping, server/modules/axios-ntlm, server/docker.js, server/proxy.js, server/remote-browser.js | `[{"at": "server/model/monitor.js:480", "has": "async start(io) {"}, {"at": "server/model/monitor.js:930", "has": "const monitorType = UptimeKumaServer.monitorTypeList[this.type];"}]` |  |  |  |  |  |  |
| Uptime and statistics aggregator | funzionalità |  | Monitoring server |  | Rolling minutely, hourly, and daily uptime/ping aggregator and in-memory dashboard/Prometheus stats cache refreshed on each beat and periodically. | server/uptime-calculator.js, server/monitor-stats.ts, server/stats-refresh.ts, server/compact-monitor.ts | `[{"at": "server/uptime-calculator.js:313", "has": "await this.upsertStat(\"stat_daily\""}, {"at": "server/server.js:1469", "has": "startStatsRefresh({"}]` |  |  |  |  |  |  |
| Notification dispatcher | funzionalità |  | Monitoring server |  | Registry and dispatcher delivering monitor UP/DOWN, TLS certificate expiry, domain expiry, and test alerts across 114 notification providers. | server/notification.js, server/notification-providers | `[{"at": "server/notification.js:268", "has": "static async send(notification, msg"}, {"at": "server/notification.js:270", "has": "this.providerList[notification.type].send("}]` |  |  |  |  |  |  |
| Public status page and badge API | servizio o API |  | Monitoring server |  | Cached public HTTP endpoints rendering status page HTML with analytics scripts, RSS 2.0 feeds, PWA manifests, incident history, heartbeat JSON, and SVG status badges. | server/routers/status-page-router.js, server/model/status_page.js, server/analytics, server/image-data-uri.js, server/utils/response-cache.js | `[{"at": "server/routers/status-page-router.js:16", "has": "router.get(\"/status/:slug\""}, {"at": "server/routers/status-page-router.js:64", "has": "router.get(\"/api/status-page/heartbeat/:slug\""}]` | GET /status, GET /status-page, GET /status/:slug, GET /status/:slug/rss, GET /api/status-page/:slug, GET /api/status-page/heartbeat/:slug, GET /api/status-page/:slug/manifest.json, GET /api/status-page/:slug/incident-history, GET /api/status-page/:slug/badge |  |  |  |  |  |
| Push heartbeat and OpenAPI REST API | servizio o API |  | Monitoring server |  | HTTP API handling inbound push monitor heartbeats, monitor SVG badges, entry-page discovery, authenticated OpenAPI 3.1 JSON endpoints, and Scalar interactive docs. | server/routers/api-router.js | `[{"at": "server/routers/api-router.js:204", "has": "openAPIRouter.get(\"/api/info\", requireApiKey"}, {"at": "server/routers/api-router.js:372", "has": "router.all(\"/api/push/:pushToken\""}]` | GET /api/entry-page, ALL /api/push/:pushToken, GET /api/info, GET /api/monitors, GET /api/openapi.json, GET /api/docs, GET /api/badge/:id/status, GET /api/badge/:id/uptime/:duration?, GET /api/badge/:id/ping/:duration?, GET /api/badge/:id/avg-response/:duration?, GET /api/badge/:id/cert-exp, GET /api/badge/:id/response |  |  |  |  |  |
| MCP server endpoint | servizio o API |  | Monitoring server |  | API-key-protected Model Context Protocol endpoint dynamically bridging parameterless GET OpenAPI operations (get_info, get_monitors) to MCP tools. | server/routers/mcp-router.ts | `[{"at": "server/routers/mcp-router.ts:55", "has": "mcpServer.registerTool("}, {"at": "server/routers/mcp-router.ts:74", "has": "router.all(\"/mcp\", requireApiKey"}]` | ALL /mcp |  |  |  |  |  |
| Prometheus metrics exporter | servizio o API |  | Monitoring server |  | Opt-in Prometheus /metrics endpoint protected by HTTP Basic Auth or API key exposing monitor status, response time, uptime ratios, and certificate validity gauges. | server/prometheus.js, server/prometheus-monitor.ts, server/modules/prometheus-api-metrics | `[{"at": "server/server.js:330", "has": "\"/metrics\","}, {"at": "server/prometheus.js:123", "has": "monitorStatus = new PrometheusClient.Gauge({"}]` | GET /metrics |  |  |  |  |  |
| Domain expiry checker | funzionalità |  | Monitoring server |  | RDAP domain expiration resolver fetching IANA bootstrap registries (with offline JSON fallback), caching expiry dates in the database, and triggering expiry notifications. | server/model/domain_expiry.js, extra/rdap-dns.json | `[{"at": "server/model/domain_expiry.js:54", "has": "fetch(\"https://data.iana.org/rdap/dns.json\")"}, {"at": "server/model/domain_expiry.js:117", "has": "const url = `${rdapServer}domain/${domain}`;"}]` |  |  |  |  |  |  |
| Maintenance scheduler | lavoro a orario |  | Monitoring server |  | Croner-based maintenance window scheduler activating single, recurring, cron, or manual maintenance periods for assigned monitors and status pages. | server/model/maintenance.js, server/socket-handlers/maintenance-socket-handler.js | `[{"at": "server/model/maintenance.js:234", "has": "this.beanMeta.job = new Cron("}, {"at": "server/socket-handlers/maintenance-socket-handler.js:16", "has": "socket.on(\"addMaintenance\""}]` |  |  |  |  |  |  |
| Cloudflared tunnel manager | funzionalità |  | Monitoring server |  | Manages the local cloudflared child process and persisted tunnel token to expose Uptime Kuma through Cloudflare Tunnel. | server/socket-handlers/cloudflared-socket-handler.js | `[{"at": "server/socket-handlers/cloudflared-socket-handler.js:9", "has": "const cloudflared = new CloudflaredTunnel();"}, {"at": "server/socket-handlers/cloudflared-socket-handler.js:116", "has": "cloudflared.start();"}]` |  |  |  |  |  |  |
| Old data cleanup job | lavoro a orario |  | Monitoring server |  | Daily Croner job (03:14) deleting heartbeat and stat_daily rows older than keepDataPeriodDays and running PRAGMA optimize on SQLite. | server/jobs.js, server/jobs/clear-old-data.js | `[{"at": "server/jobs.js:8", "has": "name: \"clear-old-data\","}, {"at": "server/jobs/clear-old-data.js:44", "has": "DELETE FROM heartbeat WHERE time < "}]` |  |  |  |  |  |  |
| SQLite incremental vacuum job | lavoro a orario |  | Monitoring server |  | Five-minute Croner job running SQLite PRAGMA incremental_vacuum(200) and passive WAL checkpoints. | server/jobs.js, server/jobs/incremental-vacuum.js | `[{"at": "server/jobs.js:14", "has": "name: \"incremental-vacuum\","}, {"at": "server/jobs/incremental-vacuum.js:18", "has": "PRAGMA incremental_vacuum(200)"}]` |  |  |  |  |  |  |
| Update version checker | lavoro a orario |  | Monitoring server |  | Periodic 48-hour check polling https://uptime.kuma.pet/version to advertise newer stable or beta Uptime Kuma releases in the UI. | server/check-version.js | `[{"at": "server/check-version.js:11", "has": "https://uptime.kuma.pet/version"}, {"at": "server/check-version.js:49", "has": "interval = setInterval(check, UPDATE_CHECKER_INTERVAL_MS);"}]` |  |  |  |  |  |  |
| Settings store service | funzionalità |  | Monitoring server |  | In-memory cached key-value settings layer backed by the setting table plus shared server configuration and utilities. | server/settings.js, server/util.ts, server/config.js, server/translatable-error.js, server/types.ts, server/util, server/utils | `[{"at": "server/settings.js:71", "has": "static async set(key, value"}, {"at": "server/config.js:12", "has": "const port = [args.port, process.env.UPTIME_KUMA_PORT"}]` |  |  |  |  |  |  |
| User and session | entità |  | Primary database | Primary database | Operator account, password credentials, active sessions, and TOTP 2FA secrets stored in Better Auth tables (plus legacy user table for migration). | store:primary_db/better_auth_user, store:primary_db/better_auth_session, store:primary_db/better_auth_account, store:primary_db/better_auth_twoFactor, store:primary_db/better_auth_verification, store:primary_db/user, server/model/user.js | `[{"at": "db/knex_migrations/2025-10-29-0000-better-auth.js:6", "has": "createTable(\"better_auth_user\""}, {"at": "db/knex_migrations/2026-06-08-0000-better-auth-2fa.js:6", "has": "createTable(\"better_auth_twoFactor\""}]` |  |  |  |  |  |  |
| API key | entità |  | Primary database | Primary database | Bearer and Basic Auth API keys managed through Better Auth (plus legacy api_key records). | store:primary_db/better_auth_apikey, store:primary_db/api_key, server/model/api_key.js | `[{"at": "db/knex_migrations/2026-06-29-0000-better-auth-api-key.js:6", "has": "createTable(\"better_auth_apikey\""}, {"at": "db/knex_init_db.js:442", "has": "createTable(\"api_key\""}]` |  |  |  |  |  |  |
| Monitor | entità |  | Primary database | Primary database | Monitor configuration, TLS certificate snapshot, notification assignments, and tag bindings. | store:primary_db/monitor, store:primary_db/monitor_tls_info, store:primary_db/monitor_notification, store:primary_db/monitor_tag, server/model/monitor.js | `[{"at": "db/knex_init_db.js:66", "has": "createTable(\"monitor\""}, {"at": "db/knex_init_db.js:359", "has": "createTable(\"monitor_tls_info\""}]` |  |  |  |  |  |  |
| Heartbeat | entità |  | Primary database | Primary database | Individual check outcome record holding status, latency ping, message, importance flag, and duration. | store:primary_db/heartbeat, server/model/heartbeat.js | `[{"at": "db/knex_init_db.js:125", "has": "createTable(\"heartbeat\""}, {"at": "server/model/monitor.js:1135", "has": "await R.store(bean);"}]` |  |  |  |  |  |  |
| Uptime statistic | entità |  | Primary database | Primary database | Pre-aggregated minutely, hourly, and daily UP/DOWN counts and ping averages per monitor. | store:primary_db/stat_minutely, store:primary_db/stat_hourly, store:primary_db/stat_daily, server/uptime-calculator.js | `[{"at": "db/knex_migrations/2023-08-16-0000-create-uptime.js:3", "has": "createTable(\"stat_minutely\""}, {"at": "db/knex_migrations/2023-12-22-0000-hourly-uptime.js:2", "has": "createTable(\"stat_hourly\""}]` |  |  |  |  |  |  |
| Notification channel | entità |  | Primary database | Primary database | Configured alert destination credentials/settings and deduplication log of sent expiry notifications. | store:primary_db/notification, store:primary_db/notification_sent_history, server/notification.js | `[{"at": "db/knex_init_db.js:296", "has": "createTable(\"notification\""}, {"at": "db/knex_init_db.js:373", "has": "createTable(\"notification_sent_history\""}]` |  |  |  |  |  |  |
| Status page | entità |  | Primary database | Primary database | Public status page configuration, custom CNAME domain mappings, monitor groups, and group memberships. | store:primary_db/status_page, store:primary_db/status_page_cname, store:primary_db/group, store:primary_db/monitor_group, server/model/status_page.js, server/model/group.js | `[{"at": "db/knex_init_db.js:185", "has": "createTable(\"status_page\""}, {"at": "db/knex_init_db.js:391", "has": "createTable(\"status_page_cname\""}]` |  |  |  |  |  |  |
| Incident | entità |  | Primary database | Primary database | Pinned or historical incident announcement published on a public status page. | store:primary_db/incident, server/model/incident.js | `[{"at": "db/knex_init_db.js:151", "has": "createTable(\"incident\""}, {"at": "server/socket-handlers/status-page-socket-handler.js:70", "has": "await R.store(incidentBean);"}]` |  |  |  |  |  |  |
| Maintenance window | entità |  | Primary database | Primary database | Scheduled or manual maintenance window definitions, timeslots, and links to monitors and status pages. | store:primary_db/maintenance, store:primary_db/maintenance_timeslot, store:primary_db/monitor_maintenance, store:primary_db/maintenance_status_page, server/model/maintenance.js | `[{"at": "db/knex_init_db.js:164", "has": "createTable(\"maintenance\""}, {"at": "db/knex_init_db.js:272", "has": "createTable(\"monitor_maintenance\""}]` |  |  |  |  |  |  |
| Tag | entità |  | Primary database | Primary database | Named color label attachable to monitors and exported as Prometheus metric labels. | store:primary_db/tag, server/model/tag.js | `[{"at": "db/knex_init_db.js:329", "has": "createTable(\"tag\""}, {"at": "server/prometheus.js:73", "has": "R.findAll(\"tag\")"}]` |  |  |  |  |  |  |
| Setting | entità |  | Primary database | Primary database | Application-wide configuration key-value pairs (entry page, auth toggles, retention, API/MCP, Prometheus, Cloudflared token, RDAP cache). | store:primary_db/setting, server/settings.js | `[{"at": "db/knex_init_db.js:383", "has": "createTable(\"setting\""}, {"at": "server/settings.js:71", "has": "static async set(key, value"}]` |  |  |  |  |  |  |
| Domain expiry record | entità |  | Primary database | Primary database | Cached RDAP domain expiration date and last check timestamp per domain. | store:primary_db/domain_expiry, server/model/domain_expiry.js | `[{"at": "db/knex_migrations/2025-09-02-0000-add-domain-expiry.js:6", "has": "createTable(\"domain_expiry\""}]` |  |  |  |  |  |  |
| Proxy | entità |  | Primary database | Primary database | HTTP/HTTPS/SOCKS outbound proxy configuration used by monitors and notifications. | store:primary_db/proxy, server/model/proxy.js | `[{"at": "db/knex_init_db.js:37", "has": "createTable(\"proxy\""}]` |  |  |  |  |  |  |
| Docker host | entità |  | Primary database | Primary database | Configured Docker Engine socket or TCP daemon endpoint used by Docker container monitors. | store:primary_db/docker_host, server/model/docker_host.js | `[{"at": "db/knex_init_db.js:17", "has": "createTable(\"docker_host\""}, {"at": "server/docker.js:39", "has": "await R.store(bean);"}]` |  |  |  |  |  |  |
| Remote browser | entità |  | Primary database | Primary database | Configured remote Playwright WebSocket endpoint used by Real Browser monitors. | store:primary_db/remote_browser, server/model/remote_browser.js | `[{"at": "db/knex_migrations/2023-10-16-0000-create-remote-browsers.js:3", "has": "createTable(\"remote_browser\""}, {"at": "server/remote-browser.js:43", "has": "await R.store(bean);"}]` |  |  |  |  |  |  |
| Container healthcheck binary | funzionalità |  | Push agent and CLI utilities |  | Compiled Go binary invoked by Docker HEALTHCHECK to probe the local HTTP/HTTPS server URL. | extra/healthcheck.go, extra/build-healthcheck.js | `[{"at": "extra/healthcheck.go:74", "has": "resp, err := client.Get(url)"}, {"at": "docker/builder-go.dockerfile:14", "has": "node ./extra/build-healthcheck.js $TARGETPLATFORM"}]` |  |  |  |  |  |  |
| Go push agent | funzionalità |  | Push agent and CLI utilities |  | Standalone Go heartbeat pusher and multi-language example scripts calling /api/push/:pushToken on an interval. | extra/uptime-kuma-push, extra/push-examples | `[{"at": "extra/uptime-kuma-push/uptime-kuma-push.go:34", "has": "_, err := http.Get(pushURL)"}]` |  |  |  |  |  |  |
| Admin recovery CLI | funzionalità |  | Push agent and CLI utilities |  | Command-line utilities run directly against the database to reset an operator password or disable TOTP 2FA. | extra/reset-password.mts, extra/remove-2fa.mts | `[{"at": "package.json:49", "has": "\"reset-password\": \"node --import=tsx extra/reset-password.mts\""}, {"at": "extra/remove-2fa.mts:40", "has": "R.knex(\"better_auth_user\").update"}]` |  |  |  |  |  |  |
| Operator | attore | external |  |  | Authenticated administrator who sets up the instance, configures monitors, notifications, maintenance windows, status pages, API keys, and settings. |  | `[{"at": "src/components/Login.vue:4", "has": "aria-label=\"Login Form\""}, {"at": "src/pages/Setup.vue:11", "has": "Create your admin account"}]` |  | src/components/Login.vue:4, src/pages/Setup.vue:11 |  |  |  |  |
| Status page visitor | attore | external |  |  | Public unauthenticated user viewing status pages, incident histories, RSS feeds, and SVG status badges. |  | `[{"at": "server/routers/status-page-router.js:16", "has": "router.get(\"/status/:slug\""}, {"at": "src/pages/StatusPage.vue:1054", "has": "axios.get(\"/api/status-page/\" + this.slug)"}]` |  | server/routers/status-page-router.js:16, src/pages/StatusPage.vue:1054 |  |  |  |  |
| API and MCP client | attore | external |  |  | External script, push agent, or AI assistant invoking push heartbeat URLs, OpenAPI REST endpoints, or the MCP server. |  | `[{"at": "server/routers/api-router.js:204", "has": "openAPIRouter.get(\"/api/info\", requireApiKey"}, {"at": "server/routers/mcp-router.ts:74", "has": "router.all(\"/mcp\", requireApiKey"}]` |  | server/routers/api-router.js:204, server/routers/mcp-router.ts:74 |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser executing the Vue 3 SPA and communicating with the server via HTTP and Socket.io. |  | `[{"at": "vite.config.mjs:20", "has": "vue(),"}]` |  | index.html, vite.config.mjs:20 |  |  |  |  |
| Node.js runtime | dispositivo | external |  |  | Node.js 26+ server runtime hosting the Express/Socket.io process and operational CLI scripts. |  | `[{"at": "package.json:10", "has": "\"node\": \">= 26.2.0\""}, {"at": "server/server.js:34", "has": "const nodeVersion = process.versions.node;"}]` |  | package.json:10, server/server.js:34 |  |  |  |  |
| SQLite | database | external |  |  | Default file-backed SQLite database engine storing Uptime Kuma state in data/kuma.db. |  | `[{"at": "package.json:88", "has": "\"better-sqlite3\""}, {"at": "server/database.js:154", "has": "kuma.db"}]` |  | package.json:88, server/database.js:154 | sqlite | provider | default embedded relational database | local file via better-sqlite3 and Knex |
| MariaDB | database | external |  |  | Optional MariaDB database backend supported externally or spawned inside the container image. |  | `[{"at": "package.json:127", "has": "\"mysql2\""}, {"at": "server/embedded-mariadb.js:13", "has": "exec = \"mariadbd\";"}]` |  | package.json:127, server/embedded-mariadb.js:13 | mariadb | provider | optional external or container-embedded relational database | MySQL protocol over TCP or Unix socket via mysql2 and Knex |
| Mysql | database | external |  |  | External MySQL server supported both as an alternative primary database backend and as a monitored target. |  | `[{"at": "package.json:127", "has": "\"mysql2\""}]` |  | package.json:127, server/monitor-types/mysql.js | mysql | provider | optional external relational database and monitored target | MySQL protocol via mysql2 |
| Monitored endpoints and services | servizio o API | external |  |  | User-configured external websites, APIs, databases, brokers, hosts, and network services periodically probed by the monitor execution engine. |  | `[{"at": "server/model/monitor.js:930", "has": "UptimeKumaServer.monitorTypeList[this.type]"}]` |  | server/model/monitor.js:930, server/monitor-types/tcp.js |  | piattaforma di integrazione | target services probed for uptime, latency, content, and TLS validity | HTTP/S, TCP, ICMP, DNS, gRPC, WebSocket, database, queue, SNMP, RADIUS, SFTP, SMTP, SIP, and Steam protocols |
| Docker | altro | external |  |  | External or local Docker Engine daemon queried for container running and health status. |  | `[{"at": "server/docker.js:69", "has": "\"/containers/json?all=true\""}]` |  | server/docker.js:69, server/model/monitor.js:856 | docker | piattaforma di integrazione | container runtime inspected for container health monitors | Docker Engine HTTP API over Unix socket or TCP/TLS |
| Cloudflare | servizio o API | external |  |  | Cloudflare Tunnel network edge reached through the local cloudflared child process. |  | `[{"at": "package.json:130", "has": "\"node-cloudflared-tunnel\""}, {"at": "server/socket-handlers/cloudflared-socket-handler.js:9", "has": "new CloudflaredTunnel()"}]` |  | package.json:130, server/socket-handlers/cloudflared-socket-handler.js:9 | cloudflare | provider | reverse-proxy tunnel exposing Uptime Kuma externally | managed cloudflared tunnel daemon via node-cloudflared-tunnel |
| Prometheus | servizio o API | external |  |  | External Prometheus server scraping monitor availability, latency, and certificate metrics. |  | `[{"at": "server/server.js:330", "has": "\"/metrics\","}, {"at": "server/prometheus.js:123", "has": "monitorStatus = new PrometheusClient.Gauge({"}]` |  | server/server.js:330, server/prometheus.js:123 | prometheus | piattaforma di integrazione | metrics scraper pulling monitor gauges from /metrics | HTTP scrape pull with Basic Auth or API key |
| Globalping API | servizio o API | external |  |  | Globalping cloud API running remote ping, HTTP, and DNS measurements from community probes. |  | `[{"at": "package.json:104", "has": "\"globalping\""}, {"at": "server/monitor-types/globalping.js:92", "has": "client.createMeasurement(opts)"}]` |  | package.json:104, server/monitor-types/globalping.js:92 |  | provider | distributed global measurement probe network | REST API via globalping SDK |
| Remote Playwright browser | servizio o API | external |  |  | External Browserless or Playwright server executing real-browser page checks and screenshots. |  | `[{"at": "server/monitor-types/real-browser-monitor-type.js:102", "has": "chromium.connect(remoteBrowser.url)"}]` |  | server/monitor-types/real-browser-monitor-type.js:102, server/remote-browser.js:9 |  | provider | remote headless Chromium browser for real-browser monitors | Playwright WebSocket connection via chromium.connect |
| IANA RDAP and TLD servers | servizio o API | external |  |  | IANA RDAP bootstrap directory and registry RDAP APIs queried to track domain expiration dates. |  | `[{"at": "server/model/domain_expiry.js:54", "has": "https://data.iana.org/rdap/dns.json"}]` |  | server/model/domain_expiry.js:54, server/model/domain_expiry.js:117 |  | provider | authoritative domain registration expiry lookup | HTTPS JSON requests to IANA bootstrap and TLD RDAP endpoints |
| Have I Been Pwned API | servizio o API | external |  |  | External Have I Been Pwned password breach API called fail-open by Better Auth unless disabled. |  | `[{"at": "server/better-auth.ts:11", "has": "haveIBeenPwned"}]` |  | server/better-auth.ts:11, server/better-auth.ts:85 |  | provider | leaked-password screening during admin setup and password changes | HTTPS k-anonymity API via Better Auth haveIBeenPwned plugin |
| Uptime Kuma version feed | servizio o API | external |  |  | Upstream release version JSON endpoint polled every 48 hours to notify operators of new versions. |  | `[{"at": "server/check-version.js:11", "has": "https://uptime.kuma.pet/version"}]` |  | server/check-version.js:11, server/check-version.js:24 |  | provider | software release metadata endpoint | periodic HTTPS GET to https://uptime.kuma.pet/version |
| SMTP mail server | servizio o API | external |  |  | User-configured SMTP relay receiving alert e-mails from the SMTP notification provider. |  | `[{"at": "server/notification-providers/smtp.js:92", "has": "nodemailer.createTransport(config)"}]` |  | package.json:132, server/notification-providers/smtp.js:92 |  | provider | outgoing e-mail alert delivery | SMTP protocol via nodemailer |
| Discord | servizio o API | external |  |  | Discord webhook endpoint receiving monitor up/down, certificate, and test alerts. |  | `[{"at": "server/notification-providers/discord.js:91", "has": "axios.post(webhookUrl.toString(), payload, config)"}]` |  | server/notification.js:16, server/notification-providers/discord.js:91 | discord | piattaforma di integrazione | chat alert notification channel | HTTPS webhook POST via axios |
| Slack | servizio o API | external |  |  | Slack incoming webhook receiving monitor state-change alerts. |  | `[{"at": "server/notification-providers/slack.js:156", "has": "axios.post(notification.slackwebhookURL, data, config)"}]` |  | server/notification.js:67, server/notification-providers/slack.js:156 | slack | piattaforma di integrazione | chat alert notification channel | HTTPS incoming webhook POST via axios |
| Telegram | servizio o API | external |  |  | Telegram Bot API receiving monitor alert messages and chat lookup queries. |  | `[{"at": "server/notification-providers/telegram.js:104", "has": "/sendMessage"}]` |  | server/notification.js:77, server/notification-providers/telegram.js:104 | telegram | piattaforma di integrazione | messaging alert notification channel | HTTPS Bot API sendMessage calls via axios |
| Pagerduty | servizio o API | external |  |  | PagerDuty Events API triggered or resolved on monitor outages and recoveries. |  | `[{"at": "server/notification-providers/pagerduty.js:104", "has": "axios.request(options)"}]` |  | server/notification.js:49, server/notification-providers/pagerduty.js:104 | pagerduty | piattaforma di integrazione | on-call incident paging notification channel | HTTPS Events API requests via axios |
| Pushover | servizio o API | external |  |  | Pushover API delivering mobile push alerts for monitor events. |  | `[{"at": "server/notification-providers/pushover.js:46", "has": "axios.post(url, data, config)"}]` |  | server/notification.js:59, server/notification-providers/pushover.js:46 | pushover | piattaforma di integrazione | mobile push notification channel | HTTPS API POST via axios |
| Webhook and notification endpoints | servizio o API | external |  |  | Custom webhooks, browser Web Push relays, Apprise targets, and the remaining 108 pluggable notification services supported by server/notification-providers/. |  | `[{"at": "server/notification-providers/webhook.js:63", "has": "axios.post(notification.webhookURL, data, config)"}, {"at": "server/notification-providers/Webpush.js:25", "has": "webpush.sendNotification(notification.subscription, data)"}]` |  | server/notification-providers/webhook.js:63, server/notification-providers/Webpush.js:25 |  | piattaforma di integrazione | generic webhook, Web Push, Apprise, and pluggable notification targets | HTTPS webhooks, Web Push VAPID, Apprise CLI, SMS, and chat APIs |
| Status page analytics providers | servizio o API | external |  |  | Optional Google Analytics, Umami, Plausible, Matomo, or Rybbit tracking services configured per status page. |  | `[{"at": "server/analytics/analytics.js:13", "has": "function getAnalyticsScript(statusPage)"}]` |  | server/analytics/analytics.js:13, server/model/status_page.js:6 |  | piattaforma di integrazione | optional visitor analytics scripts embedded on public status pages | client-side script injection rendered into status page HTML |
| GitHub | servizio o API | external |  |  | GitHub platform running automated tests, E2E suites, Docker builds, and releases. |  | `[{"at": ".github/workflows/auto-test.yml:14", "has": "auto-test:"}]` |  | .github/workflows/auto-test.yml:14, .github/workflows/release-3.yml:171 | github | provider | CI workflows, release artifact hosting, GHCR container registry, and wiki sync | GitHub Actions workflows and release scripts |
| Docker Hub | altro | external |  |  | Docker Hub registry hosting louislam/uptime-kuma base, nightly, release, and push images. |  | `[{"at": "package.json:39", "has": "louislam/uptime-kuma:base3"}]` |  | .github/workflows/build-docker-base.yml:29, package.json:39 | docker-hub | provider | public container image registry for Uptime Kuma releases | docker buildx push in CI release workflows |

## 4. Flows

### First-run database initialization

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Operator, Entry router and setup screens, Database setup bootstrap server, Data directory, Primary database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Entry router and setup screens | Database setup form submit on /setup-database |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Data directory | db-config.json persisted on disk |
| state change | Primary database | SQLite or MariaDB/MySQL initialized and migrated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Entry router and setup screens | database engine selection and connection parameters | attiva | src/pages/SetupDatabase.vue:224 | async submit() { |
| 2 | Entry router and setup screens | Database setup bootstrap server | POST /setup-database payload | chiama | src/pages/SetupDatabase.vue:228 | await axios.post("/setup-database" |
| 3 | Database setup bootstrap server | Data directory | db-config.json database configuration file | scrive | server/setup-database.js:110 | Database.writeDBConfig(dbConfig); |
| 4 | Database setup bootstrap server | Primary database | initial database connection and schema migration | chiama | server/server.js:227 | await initDatabase(testMode); |

### Initial admin account setup

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Operator, Entry router and setup screens, Authentication and setup API, Have I Been Pwned API, User and session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Entry router and setup screens | POST /api/setup from /setup page |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User and session | First administrator created in better_auth_user and better_auth_account |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Entry router and setup screens | initial administrator username and password | attiva | src/pages/Setup.vue:112 | async submit() { |
| 2 | Entry router and setup screens | Authentication and setup API | POST /api/setup admin creation request | chiama | src/pages/Setup.vue:122 | fetch(baseURL + "/api/setup" |
| 3 | Authentication and setup API | Have I Been Pwned API | password hash prefix breach check | chiama | server/better-auth.ts:11 | import { haveIBeenPwned } from "better-auth/plugins"; |
| 4 | Authentication and setup API | User and session | new admin user and hashed credential record | scrive | server/routers/better-auth-router.ts:156 | user = await auth().api.createUser({ body }); |

### Operator web sign-in and dashboard hydration

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Operator, Sign-in screen, Authentication and setup API, User and session, Socket.io real-time gateway, Monitor dashboard and details |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign-in screen | Login form submission and TOTP step |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User and session | Authenticated session cookie issued |
| shown value | Monitor dashboard and details | Live monitor list, heartbeats, and uptime stats rendered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Sign-in screen | username, password, and optional TOTP code | attiva | src/components/Login.vue:113 | async submit() { |
| 2 | Sign-in screen | Authentication and setup API | Better Auth sign-in and TOTP verification requests to /api/auth/* | chiama | src/auth-client.ts:29 | authClient.signIn.username |
| 3 | User and session | Authentication and setup API | stored user password hash and TOTP secret | legge | server/routers/better-auth-router.ts:37 | return toNodeHandler(auth())(req, res); |
| 4 | Authentication and setup API | User and session | active Better Auth session record | scrive | server/better-auth.ts:135 | return betterAuth({ |
| 5 | Sign-in screen | Socket.io real-time gateway | authenticated Socket.io reconnect with session cookie | chiama | src/auth-client.ts:43 | reconnectSocket(); |
| 6 | Socket.io real-time gateway | Monitor dashboard and details | session event, monitorList, deferred heartbeatLists, and stats | trasferisce | server/server.js:1519 | let monitorList = await server.sendMonitorList(socket); |

### API key creation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Operator, Settings screens, Socket.io real-time gateway, Authentication and setup API, API key, Setting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings screens | Add API Key dialog in /settings/api-keys |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | API key | New Better Auth API key stored |
| state change | Setting | apiKeysEnabled enabled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Settings screens | API key label and optional expiration date | attiva | src/components/APIKeyDialog.vue:145 | this.$root.addAPIKey(this.key |
| 2 | Settings screens | Socket.io real-time gateway | addAPIKey Socket.io event | chiama | src/mixins/socket.js:613 | socket.emit("addAPIKey", key, callback); |
| 3 | Socket.io real-time gateway | Authentication and setup API | createApiKey call via Better Auth API | chiama | server/socket-handlers/api-key-socket-handler.js:31 | const result = await auth().api.createApiKey({ |
| 4 | Authentication and setup API | API key | hashed Better Auth API key row | scrive | db/knex_migrations/2026-06-29-0000-better-auth-api-key.js:6 | createTable("better_auth_apikey" |
| 5 | Socket.io real-time gateway | Setting | apiKeysEnabled flag set to true | scrive | server/socket-handlers/api-key-socket-handler.js:45 | await Settings.set("apiKeysEnabled", true); |

### CLI admin password and 2FA recovery

| field | value |
| --- | --- |
| area | accesso e identità |
| types | operativo |
| nodes | Operator, Admin recovery CLI, User and session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Admin recovery CLI | npm run reset-password / npm run remove-2fa |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User and session | Admin password hash replaced or 2FA disabled in database |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Admin recovery CLI | npm run reset-password or remove-2fa invocation | attiva | package.json:49 | "reset-password": "node --import=tsx extra/reset-password.mts" |
| 2 | Admin recovery CLI | User and session | updated password hash or cleared twoFactorEnabled flag | scrive | extra/remove-2fa.mts:40 | R.knex("better_auth_user").update |

### Monitor creation and startup

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Operator, Monitor editor, Socket.io real-time gateway, Monitor, Monitor execution engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Monitor editor | Save button on /add or /edit/:id |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Monitor | Monitor persisted in monitor table |
| state change | Monitor execution engine | Active monitor polling loop running |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Monitor editor | monitor type, target URL/host, interval, retries, and alert links | attiva | src/pages/EditMonitor.vue:4421 | this.$root.add(this.monitor |
| 2 | Monitor editor | Socket.io real-time gateway | add Socket.io event with monitor configuration | chiama | src/mixins/socket.js:530 | socket.emit("add", monitor, callback); |
| 3 | Socket.io real-time gateway | Monitor | validated monitor record and monitor_notification bindings | scrive | server/server.js:473 | await R.store(bean); |
| 4 | Socket.io real-time gateway | Monitor execution engine | startMonitor invocation scheduling probe loop | chiama | server/server.js:1605 | await monitor.start(io); |

### Scheduled monitor probe and heartbeat recording

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Monitor, Monitor execution engine, Monitored endpoints and services, Uptime and statistics aggregator, Heartbeat, Uptime statistic, Socket.io real-time gateway, Monitor dashboard and details, Prometheus metrics exporter |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Monitor execution engine | Per-monitor recurring interval timer in Monitor.start() |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Heartbeat | New heartbeat row saved |
| state change | Uptime statistic | stat_minutely, stat_hourly, and stat_daily updated |
| shown value | Monitor dashboard and details | Real-time status bar and latency updated |
| state change | Prometheus metrics exporter | Prometheus gauge values refreshed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Monitor | Monitor execution engine | active monitor definitions loaded on startup | legge | server/server.js:1640 | let list = await R.find("monitor", " active = 1 "); |
| 2 | Monitor execution engine | Monitored endpoints and services | periodic protocol check request (HTTP, TCP, DNS, Ping, gRPC, DB, queue) | chiama | server/model/monitor.js:930 | const monitorType = UptimeKumaServer.monitorTypeList[this.type]; |
| 3 | Monitor execution engine | Uptime and statistics aggregator | beat status and response latency | chiama | server/model/monitor.js:1113 | let endTimeDayjs = await uptimeCalculator.update(bean.status, parseFloat(bean.ping)); |
| 4 | Uptime and statistics aggregator | Uptime statistic | minutely, hourly, and daily uptime rollups | scrive | server/uptime-calculator.js:313 | await this.upsertStat("stat_daily" |
| 5 | Monitor execution engine | Heartbeat | persisted heartbeat row with status, ping, and message | scrive | server/model/monitor.js:1135 | await R.store(bean); |
| 6 | Monitor execution engine | Socket.io real-time gateway | live heartbeat and liveStats broadcast | chiama | server/model/monitor.js:1130 | emitHeartbeat(io, beatJSON); |
| 7 | Socket.io real-time gateway | Monitor dashboard and details | heartbeat and stats Socket.io events | trasferisce | server/model/monitor.js:1131 | Monitor.sendStats(io, this.id); |
| 8 | Monitor execution engine | Prometheus metrics exporter | updated monitor status, latency, uptime, and cert gauges | chiama | server/model/monitor.js:1140 | updatePrometheusStats(this.prometheus, this.id, bean, tlsInfo); |

### Inbound push monitor heartbeat ingestion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | API and MCP client, Go push agent, Push heartbeat and OpenAPI REST API, Monitor, Uptime and statistics aggregator, Heartbeat, Uptime statistic |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Push heartbeat and OpenAPI REST API | ALL /api/push/:pushToken |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Heartbeat | Push heartbeat stored |
| state change | Uptime statistic | Monitor uptime buckets updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API and MCP client | Go push agent | periodic push agent execution on monitored host | attiva | extra/uptime-kuma-push/uptime-kuma-push.go:34 | _, err := http.Get(pushURL) |
| 2 | Go push agent | Push heartbeat and OpenAPI REST API | HTTP request to /api/push/:pushToken with status, msg, and ping | chiama | server/routers/api-router.js:372 | router.all("/api/push/:pushToken" |
| 3 | Monitor | Push heartbeat and OpenAPI REST API | active push monitor matched by push_token | legge | server/routers/api-router.js:391 | let monitor = await R.findOne("monitor", " push_token = ? AND active = 1 " |
| 4 | Push heartbeat and OpenAPI REST API | Uptime and statistics aggregator | push heartbeat status and ping | chiama | server/routers/api-router.js:448 | let endTimeDayjs = await uptimeCalculator.update(bean.status, parseFloat(bean.ping)); |
| 5 | Uptime and statistics aggregator | Uptime statistic | updated minutely, hourly, and daily uptime rollups | scrive | server/uptime-calculator.js:320 | await this.upsertStat("stat_minutely" |
| 6 | Push heartbeat and OpenAPI REST API | Heartbeat | new push heartbeat bean | scrive | server/routers/api-router.js:401 | let bean = R.dispense("heartbeat"); |

### Public status page viewing and heartbeat polling

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Status page visitor, Public status page, Public status page and badge API, Status page, Incident, Heartbeat, Status page analytics providers |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Public status page | GET /status/:slug and /api/status-page/:slug |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Public status page | Public monitor uptime bars, incidents, and maintenance notices displayed |
| external message | Status page analytics providers | Optional visitor telemetry sent when configured |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Status page visitor | Public status page | navigation to /status/:slug or custom CNAME domain | attiva | server/routers/status-page-router.js:16 | router.get("/status/:slug" |
| 2 | Public status page | Public status page and badge API | GET /api/status-page/:slug and /api/status-page/heartbeat/:slug requests | chiama | src/pages/StatusPage.vue:1054 | return axios.get("/api/status-page/" + this.slug); |
| 3 | Status page | Public status page and badge API | status page configuration, groups, and public monitors | legge | server/routers/status-page-router.js:46 | let statusPage = await R.findOne("status_page", " slug = ? " |
| 4 | Incident | Public status page and badge API | pinned and historical incident announcements | legge | server/routers/status-page-router.js:160 | const result = await StatusPage.getIncidentHistory(statusPageID, cursor, true); |
| 5 | Heartbeat | Public status page and badge API | latest 100 heartbeats per public monitor | legge | server/routers/status-page-router.js:88 | SELECT * FROM heartbeat |
| 6 | Public status page | Status page analytics providers | optional page view beacon via injected analytics script | chiama | server/analytics/analytics.js:13 | function getAnalyticsScript(statusPage) { |

### Status page creation and incident publishing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Operator, Status page management screens, Public status page, Socket.io real-time gateway, Status page, Incident |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Status page management screens | Create status page form on /add-status-page |
| controllo dell'interfaccia | Public status page | Edit status page and Post Incident controls |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Status page | Status page layout and groups saved |
| state change | Incident | Pinned incident created or updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Status page management screens | new status page title and slug | attiva | src/pages/AddStatusPage.vue:90 | emit("addStatusPage", this.title, this.slug |
| 2 | Status page management screens | Socket.io real-time gateway | addStatusPage Socket.io event | chiama | server/socket-handlers/status-page-socket-handler.js:436 | socket.on("addStatusPage" |
| 3 | Operator | Public status page | inline layout edits and incident announcement text | attiva | src/pages/StatusPage.vue:1303 | emit("postIncident", this.slug, this.incident |
| 4 | Public status page | Socket.io real-time gateway | saveStatusPage and postIncident Socket.io events | chiama | src/pages/StatusPage.vue:1153 | .emit("saveStatusPage", this.slug, this.config |
| 5 | Socket.io real-time gateway | Status page | updated status_page, group, monitor_group, and CNAME rows | scrive | server/socket-handlers/status-page-socket-handler.js:292 | socket.on("saveStatusPage" |
| 6 | Socket.io real-time gateway | Incident | new or updated pinned incident record | scrive | server/socket-handlers/status-page-socket-handler.js:70 | await R.store(incidentBean); |

### Alert notification dispatch on monitor state change

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Monitor execution engine, Notification channel, Notification dispatcher, SMTP mail server, Discord, Slack, Telegram, Pagerduty, Pushover, Webhook and notification endpoints |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Monitor execution engine | Important UP/DOWN state transition or resend interval in Monitor.sendNotification() |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | SMTP mail server | Alert email dispatched |
| external message | Discord | Alert posted to Discord webhook |
| external message | Slack | Alert posted to Slack channel |
| external message | Telegram | Alert sent via Telegram bot |
| external message | Pagerduty | PagerDuty incident triggered or resolved |
| external message | Pushover | Mobile alert delivered via Pushover |
| external message | Webhook and notification endpoints | Alert delivered to configured webhook or provider |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Notification channel | Monitor execution engine | monitor-bound notification provider configs | legge | server/model/monitor.js:1612 | SELECT notification.* FROM notification, monitor_notification |
| 2 | Monitor execution engine | Notification dispatcher | Notification.send call with alert message, monitor, and heartbeat JSON | chiama | server/model/monitor.js:1592 | await Notification.send( |
| 3 | Notification dispatcher | SMTP mail server | alert email via nodemailer transport | chiama | server/notification-providers/smtp.js:93 | await transporter.sendMail({ |
| 4 | Notification dispatcher | Discord | Discord webhook embed payload | chiama | server/notification-providers/discord.js:91 | await axios.post(webhookUrl.toString(), payload, config); |
| 5 | Notification dispatcher | Slack | Slack incoming webhook message | chiama | server/notification-providers/slack.js:156 | await axios.post(notification.slackwebhookURL, data, config); |
| 6 | Notification dispatcher | Telegram | Telegram Bot API sendMessage request | chiama | server/notification-providers/telegram.js:104 | await axios.post(`${url}/bot${notification.telegramBotToken}/sendMessage` |
| 7 | Notification dispatcher | Pagerduty | PagerDuty Events API trigger or resolve event | chiama | server/notification-providers/pagerduty.js:104 | let result = await axios.request(options); |
| 8 | Notification dispatcher | Pushover | Pushover push notification request | chiama | server/notification-providers/pushover.js:46 | await axios.post(url, data, config); |
| 9 | Notification dispatcher | Webhook and notification endpoints | generic webhook POST, Web Push, Apprise, or pluggable provider request | chiama | server/notification-providers/webhook.js:63 | await axios.post(notification.webhookURL, data, config); |

### Notification channel configuration and test delivery

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Operator, Settings screens, Socket.io real-time gateway, Notification dispatcher, Notification channel, Webhook and notification endpoints |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings screens | Save or Test button in NotificationDialog |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Notification channel | Notification provider configuration saved |
| external message | Webhook and notification endpoints | Test alert sent to configured provider |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Settings screens | notification provider settings and Test/Save action | attiva | src/components/NotificationDialog.vue:468 | emit("addNotification", this.notification |
| 2 | Settings screens | Socket.io real-time gateway | addNotification or testNotification Socket.io event | chiama | src/components/NotificationDialog.vue:489 | emit("testNotification", this.notification |
| 3 | Socket.io real-time gateway | Notification dispatcher | Notification.save and Notification.send test invocation | chiama | server/server.js:1256 | let notificationBean = await Notification.save(notification, notificationID, socket.userID); |
| 4 | Notification dispatcher | Notification channel | serialized notification configuration row | scrive | server/notification.js:304 | await R.store(bean); |
| 5 | Notification dispatcher | Webhook and notification endpoints | test notification message | chiama | server/server.js:1297 | let msg = await Notification.send(notification, notification.name + " Testing"); |

### Authenticated OpenAPI REST and MCP tool queries

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | API and MCP client, Push heartbeat and OpenAPI REST API, MCP server endpoint, Authentication and setup API, API key, Monitor |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Push heartbeat and OpenAPI REST API | GET /api/info, GET /api/monitors, GET /api/openapi.json |
| rotta | MCP server endpoint | ALL /mcp |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | API and MCP client | JSON server info and monitor list returned via REST or MCP tool result |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API and MCP client | Push heartbeat and OpenAPI REST API | GET /api/info or GET /api/monitors with Bearer API key | chiama | server/routers/api-router.js:222 | openAPIRouter.get("/api/monitors", requireApiKey |
| 2 | API and MCP client | MCP server endpoint | MCP tool call to /mcp with Bearer API key | chiama | server/routers/mcp-router.ts:74 | router.all("/mcp", requireApiKey |
| 3 | Push heartbeat and OpenAPI REST API | Authentication and setup API | Bearer API key verification via requireApiKey middleware | chiama | server/auth.ts:260 | const session = await getSessionFromHeaders(undefined, apiKey); |
| 4 | MCP server endpoint | Authentication and setup API | Bearer API key verification via requireApiKey middleware | chiama | server/routers/mcp-router.ts:5 | import { requireApiKey } from "../auth"; |
| 5 | API key | Authentication and setup API | API key verification lookup | legge | server/auth.ts:59 | if (await verifyBetterAuthAPIKey(key)) |
| 6 | MCP server endpoint | Push heartbeat and OpenAPI REST API | bridged GET OpenAPI operation resolve invocation | chiama | server/routers/mcp-router.ts:60 | async () => jsonResult(await operation.resolve({ params: {}, query: {} })) |
| 7 | Monitor | Push heartbeat and OpenAPI REST API | sanitized compact monitor list | legge | server/routers/api-router.js:228 | monitors: Object.values(await server.getMonitorJSONList(null, true)) |

### Prometheus metrics scraping

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Prometheus, Prometheus metrics exporter, Authentication and setup API, API key, Tag |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Prometheus metrics exporter | GET /metrics |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | Prometheus | Prometheus scrape payload returned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Prometheus | Prometheus metrics exporter | HTTP GET /metrics scrape request | chiama | server/server.js:330 | "/metrics", |
| 2 | Prometheus metrics exporter | Authentication and setup API | Basic Auth credential or API key validation via apiAuth | chiama | server/server.js:342 | apiAuth, |
| 3 | API key | Authentication and setup API | API key record checked by apiAuthorizer | legge | server/auth.ts:106 | verifyAPIKey(password).then((valid: boolean) => { |
| 4 | Tag | Prometheus metrics exporter | tag names loaded as Prometheus gauge label names | legge | server/prometheus.js:73 | (await R.findAll("tag")) |
| 5 | Prometheus metrics exporter | Prometheus | OpenMetrics text payload with monitor_status, latency, uptime, and cert gauges | trasferisce | server/server.js:343 | (req, res, next) => getPrometheusAPIMiddleware()(req, res, next) |

### Docker container, Globalping, and remote browser probing

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Docker host, Remote browser, Monitor execution engine, Docker, Globalping API, Remote Playwright browser, Data directory, Heartbeat |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Monitor execution engine | Monitor probe interval for docker, globalping, and real-browser monitor types |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Heartbeat | Probe status and latency persisted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Docker host | Monitor execution engine | Docker daemon socket or TCP endpoint config | legge | server/model/monitor.js:856 | const dockerHost = await R.load("docker_host", this.docker_host); |
| 2 | Remote browser | Monitor execution engine | remote Playwright WebSocket URL | legge | server/monitor-types/real-browser-monitor-type.js:100 | let remoteBrowser = await RemoteBrowser.get(remoteBrowserID); |
| 3 | Data directory | Monitor execution engine | Docker TLS ca.pem, cert.pem, and key.pem files | legge | server/docker.js:160 | let ca = await fsAsync.readFile(caPath); |
| 4 | Monitor execution engine | Docker | container inspection API request over socket or HTTPS | chiama | server/docker.js:87 | let res = await axios.request(options); |
| 5 | Monitor execution engine | Globalping API | distributed ping, HTTP, or DNS measurement request | chiama | server/monitor-types/globalping.js:92 | let res = await client.createMeasurement(opts); |
| 6 | Monitor execution engine | Remote Playwright browser | Playwright remote browser connection and page load | chiama | server/monitor-types/real-browser-monitor-type.js:102 | browser = await chromium.connect(remoteBrowser.url); |
| 7 | Monitor execution engine | Heartbeat | container, Globalping, or browser probe heartbeat result | scrive | server/model/monitor.js:1135 | await R.store(bean); |

### RDAP domain expiration check and alert

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Monitor execution engine, Domain expiry checker, IANA RDAP and TLD servers, Domain expiry record, Setting, Notification dispatcher, Webhook and notification endpoints |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Monitor execution engine | Monitor beat with domainExpiryNotification enabled |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Domain expiry record | Domain expiry date cached |
| external message | Webhook and notification endpoints | Expiry alert sent when target days threshold is reached |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Monitor execution engine | Domain expiry checker | monitor domain expiry check and alert trigger | chiama | server/model/monitor.js:1067 | const domainExpiryDate = await DomainExpiry.checkExpiry(supportInfo.domain); |
| 2 | Domain expiry checker | IANA RDAP and TLD servers | IANA RDAP bootstrap JSON and TLD RDAP domain lookup | chiama | server/model/domain_expiry.js:54 | const response = await fetch("https://data.iana.org/rdap/dns.json"); |
| 3 | Domain expiry checker | Setting | cached IANA RDAP bootstrap table (rdapDnsData) | scrive | server/model/domain_expiry.js:70 | await Settings.set("rdapDnsData", data); |
| 4 | Domain expiry checker | Domain expiry record | resolved domain expiration date | scrive | db/knex_migrations/2025-09-02-0000-add-domain-expiry.js:6 | createTable("domain_expiry" |
| 5 | Domain expiry checker | Notification dispatcher | domain expiry warning notification | chiama | server/model/monitor.js:1069 | DomainExpiry.sendNotifications( |
| 6 | Notification dispatcher | Webhook and notification endpoints | dispatched domain expiration alert | chiama | server/notification.js:270 | return this.providerList[notification.type].send( |

### Maintenance window scheduling and execution

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale, operativo |
| nodes | Operator, Maintenance management screens, Socket.io real-time gateway, Maintenance scheduler, Maintenance window, Monitor dashboard and details |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Maintenance management screens | Create or edit maintenance form on /add-maintenance |
| orario | Maintenance scheduler | Croner schedule trigger on Maintenance.run() |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Maintenance window | Maintenance schedule saved and linked |
| shown value | Monitor dashboard and details | Active maintenance status broadcast to operators |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Maintenance management screens | maintenance schedule strategy, timeslots, monitors, and status pages | attiva | src/pages/EditMaintenance.vue:847 | emit("editMaintenance", this.maintenance |
| 2 | Maintenance management screens | Socket.io real-time gateway | addMaintenance / editMaintenance / addMonitorMaintenance Socket.io events | chiama | src/mixins/socket.js:540 | socket.emit("addMaintenance", maintenance, callback); |
| 3 | Socket.io real-time gateway | Maintenance scheduler | maintenance record save and Croner job scheduling | chiama | server/socket-handlers/maintenance-socket-handler.js:22 | let bean = await Maintenance.jsonToBean(R.dispense("maintenance"), maintenance); |
| 4 | Maintenance scheduler | Maintenance window | persisted maintenance window and monitor/status-page mappings | scrive | server/socket-handlers/maintenance-socket-handler.js:24 | let maintenanceID = await R.store(bean); |
| 5 | Maintenance scheduler | Monitor dashboard and details | maintenanceList status updates broadcast when scheduled window starts or ends | trasferisce | server/model/maintenance.js:236 | UptimeKumaServer.getInstance().sendMaintenanceListToDashboard(); |

### Cloudflare Tunnel configuration and startup

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale, operativo |
| nodes | Operator, Settings screens, Socket.io real-time gateway, Cloudflared tunnel manager, Setting, Cloudflare |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings screens | Cloudflare Tunnel start button in /settings/reverse-proxy |
| avvio di un processo | Cloudflared tunnel manager | cloudflaredAutoStart on server startup |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Setting | cloudflaredTunnelToken persisted |
| external message | Cloudflare | Tunnel registered with Cloudflare edge |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Settings screens | Cloudflare Tunnel token and Start/Stop command | attiva | src/components/settings/ReverseProxy.vue:196 | emit(prefix + "start", this.cloudflareTunnelToken); |
| 2 | Settings screens | Socket.io real-time gateway | cloudflared_start Socket.io event | chiama | server/socket-handlers/cloudflared-socket-handler.js:58 | socket.on(prefix + "start", async (token) => { |
| 3 | Socket.io real-time gateway | Cloudflared tunnel manager | token update and cloudflared.start() call | chiama | server/socket-handlers/cloudflared-socket-handler.js:67 | cloudflared.start(); |
| 4 | Cloudflared tunnel manager | Setting | persisted cloudflaredTunnelToken setting | scrive | server/socket-handlers/cloudflared-socket-handler.js:62 | await setSetting("cloudflaredTunnelToken", token); |
| 5 | Cloudflared tunnel manager | Cloudflare | outbound cloudflared tunnel daemon connection | chiama | server/socket-handlers/cloudflared-socket-handler.js:116 | cloudflared.start(); |

### Application settings update and database shrink

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Operator, Settings screens, Socket.io real-time gateway, Settings store service, Setting, Primary database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings screens | Save button in Settings tabs or Shrink Database button in /settings/monitor-history |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Setting | Application settings updated in setting table and cache |
| state change | Primary database | SQLite file compacted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Settings screens | general/security/retention settings update or shrink database action | attiva | src/pages/Settings.vue:215 | emit("setSettings", this.settings, currentPassword |
| 2 | Settings screens | Socket.io real-time gateway | setSettings or shrinkDatabase Socket.io event | chiama | src/components/settings/MonitorHistory.vue:112 | emit("shrinkDatabase" |
| 3 | Socket.io real-time gateway | Settings store service | persisted settings batch via setSettings | chiama | server/server.js:1179 | socket.on("setSettings" |
| 4 | Settings store service | Setting | updated setting key-value records | scrive | server/settings.js:71 | static async set(key, value |
| 5 | Socket.io real-time gateway | Primary database | Database.shrink() VACUUM execution | chiama | server/socket-handlers/database-socket-handler.js:29 | await Database.shrink(); |

### Scheduled old heartbeat cleanup and SQLite incremental vacuum

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Setting, Old data cleanup job, SQLite incremental vacuum job, Heartbeat, Uptime statistic, Primary database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Old data cleanup job | Croner schedule 14 03 * * * (clear-old-data) |
| orario | SQLite incremental vacuum job | Croner schedule */5 * * * * (incremental-vacuum) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Heartbeat | Expired heartbeats pruned |
| state change | Uptime statistic | Expired daily stat rows pruned |
| state change | Primary database | SQLite freelist pages reclaimed and WAL checkpointed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Setting | Old data cleanup job | keepDataPeriodDays retention setting | legge | server/jobs/clear-old-data.js:15 | let period = await Settings.get("keepDataPeriodDays"); |
| 2 | Old data cleanup job | Heartbeat | DELETE of heartbeats older than retention window | scrive | server/jobs/clear-old-data.js:44 | await R.exec("DELETE FROM heartbeat WHERE time < " |
| 3 | Old data cleanup job | Uptime statistic | DELETE of expired stat_daily rows | scrive | server/jobs/clear-old-data.js:49 | await R.exec("DELETE FROM stat_daily WHERE timestamp < ? " |
| 4 | SQLite incremental vacuum job | Primary database | PRAGMA incremental_vacuum(200) and passive WAL checkpoint | scrive | server/jobs/incremental-vacuum.js:18 | await R.exec("PRAGMA incremental_vacuum(200)"); |

### Periodic release version check and container healthcheck

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Update version checker, Uptime Kuma version feed, Container healthcheck binary, Monitoring server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Update version checker | 48-hour setInterval in check-version.js |
| orario | Container healthcheck binary | Docker HEALTHCHECK interval in docker/dockerfile |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | Uptime Kuma version feed | Latest stable and beta version strings fetched |
| shown value | Monitoring server | HTTP healthcheck response verified |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Update version checker | Uptime Kuma version feed | HTTPS GET https://uptime.kuma.pet/version every 48h | chiama | server/check-version.js:24 | const res = await axios.get(UPDATE_CHECKER_LATEST_VERSION_URL); |
| 2 | Container healthcheck binary | Monitoring server | local HTTP/HTTPS liveness probe | chiama | extra/healthcheck.go:74 | resp, err := client.Get(url) |

### CI automated test, E2E, and Docker image release pipeline

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, Uptime Kuma, Docker Hub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | GitHub Actions push, pull_request, and workflow_dispatch triggers |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | Docker Hub | Published multi-arch louislam/uptime-kuma images |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Uptime Kuma | push/PR checkout, Vite build, backend/frontend unit tests, and Playwright E2E run | attiva | .github/workflows/auto-test.yml:125 | - run: npm run test-backend |
| 2 | Uptime Kuma | Docker Hub | multi-arch Docker image buildx push for base, nightly, release, and push images | trasferisce | .github/workflows/build-docker-base.yml:48 | run: npm run build-docker-base |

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
| npm-package | extra/docker-latest-warning | extra/docker-latest-warning/package.json |
| npm-package | extra/kuma-pr | extra/kuma-pr/package.json |
| npm-package | extra/push-examples/javascript-fetch | extra/push-examples/javascript-fetch/package.json |
| npm-package | extra/push-examples/typescript-fetch | extra/push-examples/typescript-fetch/package.json |
| npm-package | extra/uptime-kuma-push | extra/uptime-kuma-push/package.json |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| uptime-kuma | . | npm | package.json | package-lock.json | javascript, typescript, vue, scss, sql, html, go, json, yaml, shell, powershell | `[{"tool": "node", "version": ">= 26.2.0", "declared_in": "package.json"}, {"tool": "node", "version": "26", "declared_in": ".github/workflows/auto-test.yml"}, {"tool": "node", "version": "24", "declared_in": ".github/workflows/auto-test.yml"}, {"tool": "node", "version": "25", "declared_in": ".github/workflows/validate.yml"}, {"tool": "node", "version": "20", "declared_in": ".github/workflows/build-docker-base.yml"}, {"tool": "node", "version": "26-trixie-slim", "declared_in": "docker/debian-base.dockerfile"}, {"tool": "go", "version": "1-trixie", "declared_in": "docker/builder-go.dockerfile"}]` | nodejs, npm, express, socket.io, better-auth, vue, vue-router, vue-i18n, vite, bootstrap, chart.js, knex, redbean-node, better-sqlite3, mysql2, pg, mongodb, redis, mssql, oracledb, kafkajs, mqtt, grpc, playwright, prom-client, zod, openapi, mcp, croner, nodemailer, web-push, globalping, cloudflared, tsx, typescript, eslint, stylelint, prettier, testcontainers, docker, pm2 | `{"command": "node --run start-server", "declared_in": "package.json:23", "port": 3001}` | `{"command": "npm run test-backend", "declared_in": ".github/workflows/auto-test.yml:125", "runner": "node --test", "source": "ci"}` |
| docker-latest-warning | extra/docker-latest-warning | npm | extra/docker-latest-warning/package.json |  | javascript, dockerfile |  | nodejs, docker |  |  |
| kuma-pr | extra/kuma-pr | npm | extra/kuma-pr/package.json |  | javascript |  | nodejs, docker |  |  |
|  | extra/push-examples/javascript-fetch | npm | extra/push-examples/javascript-fetch/package.json |  | javascript |  | nodejs |  |  |
|  | extra/push-examples/typescript-fetch | npm | extra/push-examples/typescript-fetch/package.json |  | typescript |  | nodejs, typescript, ts-node, deno, bun |  |  |
|  | extra/uptime-kuma-push | npm | extra/uptime-kuma-push/package.json |  | go, javascript, dockerfile | `[{"tool": "node", "version": "22-bookworm-slim", "declared_in": "extra/uptime-kuma-push/Dockerfile"}]` | go, nodejs, docker |  |  |

## 7. Edges between modules

| kind | from | to | declared_in |
| --- | --- | --- | --- |
| http-call | extra/uptime-kuma-push | uptime-kuma | extra/uptime-kuma-push/uptime-kuma-push.go:34 |
| http-call | extra/push-examples/javascript-fetch | uptime-kuma | extra/push-examples/javascript-fetch/index.js:6 |
| http-call | extra/push-examples/typescript-fetch | uptime-kuma | extra/push-examples/typescript-fetch/index.ts:6 |

## 8. External services and projects

| type | declared_in | registry | used_by |
| --- | --- | --- | --- |
| database | package.json:88, server/database.js:154 | sqlite | server/database.js::initDataDir, server/jobs/incremental-vacuum.js::incrementalVacuum |
| database | package.json:127, server/embedded-mariadb.js:13, docker/debian-base.dockerfile:69 | mariadb | server/embedded-mariadb.js::EmbeddedMariaDB, server/setup-database.js::SetupDatabase |
| database | package.json:127, server/monitor-types/mysql.js:4 | mysql | server/monitor-types/mysql.js::MysqlMonitorType, server/database.js |
| database | package.json:137, server/monitor-types/postgres.js:5 | postgresql | server/monitor-types/postgres.js::PostgresMonitorType |
| database | package.json:123, server/monitor-types/mongodb.js:4 | mongodb | server/monitor-types/mongodb.js::MongodbMonitorType |
| database | package.json:145, server/monitor-types/redis.js:3 | redis | server/monitor-types/redis.js::RedisMonitorType |
| coda | server/monitor-types/rabbitmq.js:6 | rabbitmq | server/monitor-types/rabbitmq.js::RabbitMqMonitorType |
| coda | package.json:117 | apache_kafka | server/model/monitor.js::Monitor |
| database | package.json:126, server/monitor-types/mssql.js:4 | mssql | server/monitor-types/mssql.js::MssqlMonitorType |
| database | package.json:135, server/monitor-types/oracledb.js:4 | oracledatabase | server/monitor-types/oracledb.js::OracleDbMonitorType |
| altro | server/docker.js:69, server/model/monitor.js:856 | docker | server/docker.js::DockerHost, server/model/monitor.js::Monitor |
| servizio o API | package.json:130, server/socket-handlers/cloudflared-socket-handler.js:9 | cloudflare | server/socket-handlers/cloudflared-socket-handler.js::cloudflaredSocketHandler |
| servizio o API | package.json:140, server/prometheus.js:1, server/server.js:330 | prometheus | server/prometheus.js::Prometheus |
| servizio o API | server/notification.js:16, server/notification-providers/discord.js:91 | discord | server/notification-providers/discord.js::Discord |
| servizio o API | server/notification.js:67, server/notification-providers/slack.js:156 | slack | server/notification-providers/slack.js::Slack |
| servizio o API | server/notification.js:77, server/notification-providers/telegram.js:104 | telegram | server/notification-providers/telegram.js::Telegram |
| servizio o API | server/notification.js:49, server/notification-providers/pagerduty.js:104 | pagerduty | server/notification-providers/pagerduty.js::PagerDuty |
| servizio o API | server/notification.js:59, server/notification-providers/pushover.js:46 | pushover | server/notification-providers/pushover.js::Pushover |
| servizio o API | server/notification.js:46, server/notification-providers/opsgenie.js:9 | opsgenie | server/notification-providers/opsgenie.js::Opsgenie |
| servizio o API | server/notification.js:100, server/notification-providers/send-grid.js:4 | sendgrid | server/notification-providers/send-grid.js::SendGrid |
| servizio o API | server/notification.js:103, server/notification-providers/resend.js:4 | resend | server/notification-providers/resend.js::Resend |
| servizio o API | server/analytics/analytics.js:4, server/analytics/matomo-analytics.js:11 | matomo | server/analytics/matomo-analytics.js::getMatomoAnalyticsScript |
| servizio o API | server/analytics/analytics.js:3, server/analytics/plausible-analytics.js:11 | plausible | server/analytics/plausible-analytics.js::getPlausibleAnalyticsScript |
| servizio o API | .github/workflows/auto-test.yml:14, .github/workflows/release-3.yml:171 | github | extra/release/upload-artifacts.mjs, extra/release/create-release.mjs |
| altro | .github/workflows/build-docker-base.yml:29, package.json:39 | docker-hub | extra/release/build-images.mjs |

## 9. Entry points

### route

| module | method | path | handler | at | note | auth | literal |
| --- | --- | --- | --- | --- | --- | --- | --- |
| uptime-kuma | GET | / | server/server.js | server/server.js:259 |  |  |  |
| uptime-kuma | GET | /setup-database-info | server/server.js | server/server.js:283 |  |  |  |
| uptime-kuma | POST | /test-webhook | server/server.js | server/server.js:298 | development only |  |  |
| uptime-kuma | POST | /test-x-www-form-urlencoded | server/server.js | server/server.js:304 | development only |  |  |
| uptime-kuma | GET | /robots.txt | server/server.js | server/server.js:317 |  |  |  |
| uptime-kuma | GET | /metrics | server/prometheus.js::getPrometheusAPIMiddleware | server/server.js:330 |  | Basic Auth or API Key |  |
| uptime-kuma | GET | /.well-known/change-password | server/server.js | server/server.js:356 |  |  |  |
| uptime-kuma | GET | /* | server/server.js | server/server.js:377 |  |  | app.get("*" |
| uptime-kuma | GET | /api/entry-page | server/setup-database.js | server/setup-database.js:152 | pre-boot setup server |  |  |
| uptime-kuma | GET | /setup-database-info | server/setup-database.js | server/setup-database.js:159 | pre-boot setup server |  |  |
| uptime-kuma | POST | /setup-database | server/setup-database.js | server/setup-database.js:170 | pre-boot setup server |  |  |
| uptime-kuma | GET | /api/info | server/routers/api-router.js | server/routers/api-router.js:204 |  | Bearer API key |  |
| uptime-kuma | GET | /api/monitors | server/routers/api-router.js | server/routers/api-router.js:222 |  | Bearer API key |  |
| uptime-kuma | GET | /api/openapi.json | server/routers/api-router.js::getOpenApiDocument | server/routers/api-router.js:347 |  | Session or API key |  |
| uptime-kuma | GET | /api/docs | server/routers/api-router.js | server/routers/api-router.js:351 |  | Session or API key |  |
| uptime-kuma | GET | /api/entry-page | server/routers/api-router.js | server/routers/api-router.js:353 |  |  |  |
| uptime-kuma | ALL | /api/push/:pushToken | server/routers/api-router.js | server/routers/api-router.js:372 |  |  |  |
| uptime-kuma | GET | /api/badge/:id/status | server/routers/api-router.js | server/routers/api-router.js:514 |  |  |  |
| uptime-kuma | GET | /api/badge/:id/uptime/:duration? | server/routers/api-router.js | server/routers/api-router.js:587 |  |  |  |
| uptime-kuma | GET | /api/badge/:id/ping/:duration? | server/routers/api-router.js | server/routers/api-router.js:652 |  |  |  |
| uptime-kuma | GET | /api/badge/:id/avg-response/:duration? | server/routers/api-router.js | server/routers/api-router.js:716 |  |  |  |
| uptime-kuma | GET | /api/badge/:id/cert-exp | server/routers/api-router.js | server/routers/api-router.js:781 |  |  |  |
| uptime-kuma | GET | /api/badge/:id/response | server/routers/api-router.js | server/routers/api-router.js:864 |  |  |  |
| uptime-kuma | ALL | /api/auth/* | server/routers/better-auth-router.ts::createBetterAuthRouter | server/routers/better-auth-router.ts:24 |  |  |  |
| uptime-kuma | POST | /api/setup | server/routers/better-auth-router.ts::createFirstAdmin | server/routers/better-auth-router.ts:41 |  |  |  |
| uptime-kuma | ALL | /mcp | server/routers/mcp-router.ts::createServer | server/routers/mcp-router.ts:74 |  | Bearer API key |  |
| uptime-kuma | GET | /status/:slug | server/model/status_page.js::StatusPage.handleStatusPageResponse | server/routers/status-page-router.js:16 |  |  |  |
| uptime-kuma | GET | /status/:slug/rss | server/model/status_page.js::StatusPage.handleStatusPageRSSResponse | server/routers/status-page-router.js:22 |  |  |  |
| uptime-kuma | GET | /status | server/model/status_page.js::StatusPage.handleStatusPageResponse | server/routers/status-page-router.js:28 |  |  |  |
| uptime-kuma | GET | /status-page | server/model/status_page.js::StatusPage.handleStatusPageResponse | server/routers/status-page-router.js:33 |  |  |  |
| uptime-kuma | GET | /api/status-page/:slug | server/routers/status-page-router.js | server/routers/status-page-router.js:39 |  |  |  |
| uptime-kuma | GET | /api/status-page/heartbeat/:slug | server/routers/status-page-router.js | server/routers/status-page-router.js:64 |  |  |  |
| uptime-kuma | GET | /api/status-page/:slug/manifest.json | server/routers/status-page-router.js | server/routers/status-page-router.js:114 |  |  |  |
| uptime-kuma | GET | /api/status-page/:slug/incident-history | server/routers/status-page-router.js | server/routers/status-page-router.js:146 |  |  |  |
| uptime-kuma | GET | /api/status-page/:slug/badge | server/routers/status-page-router.js | server/routers/status-page-router.js:171 |  |  |  |
| uptime-kuma | POST | /_e2e/add-legacy-api-key | test/e2e/e2e-router.ts | test/e2e/e2e-router.ts:47 | only mounted when E2E_TEST=1 |  |  |

### page

| module | template | route | at |
| --- | --- | --- | --- |
| uptime-kuma | src/pages/Entry.vue | / | src/router.js:37 |
| uptime-kuma | src/pages/Dashboard.vue | /dashboard | src/router.js:49 |
| uptime-kuma | src/pages/DashboardHome.vue | /dashboard | src/router.js:53 |
| uptime-kuma | src/pages/Details.vue | /dashboard/:id | src/router.js:57 |
| uptime-kuma | src/pages/EditMonitor.vue | /edit/:id | src/router.js:65 |
| uptime-kuma | src/pages/EditMonitor.vue | /add | src/router.js:73 |
| uptime-kuma | src/pages/EditMonitor.vue | /clone/:id | src/router.js:77 |
| uptime-kuma | src/pages/List.vue | /list | src/router.js:83 |
| uptime-kuma | src/pages/Settings.vue | /settings | src/router.js:87 |
| uptime-kuma | src/components/settings/General.vue | /settings/general | src/router.js:91 |
| uptime-kuma | src/components/settings/Appearance.vue | /settings/appearance | src/router.js:95 |
| uptime-kuma | src/components/settings/Notifications.vue | /settings/notifications | src/router.js:99 |
| uptime-kuma | src/components/settings/ReverseProxy.vue | /settings/reverse-proxy | src/router.js:103 |
| uptime-kuma | src/components/settings/Tags.vue | /settings/tags | src/router.js:107 |
| uptime-kuma | src/components/settings/MonitorHistory.vue | /settings/monitor-history | src/router.js:111 |
| uptime-kuma | src/components/settings/Docker.vue | /settings/docker-hosts | src/router.js:115 |
| uptime-kuma | src/components/settings/RemoteBrowsers.vue | /settings/remote-browsers | src/router.js:119 |
| uptime-kuma | src/components/settings/Security.vue | /settings/security | src/router.js:123 |
| uptime-kuma | src/components/settings/APIKeys.vue | /settings/api-keys | src/router.js:127 |
| uptime-kuma | src/components/settings/Proxies.vue | /settings/proxies | src/router.js:131 |
| uptime-kuma | src/components/settings/About.vue | /settings/about | src/router.js:135 |
| uptime-kuma | src/pages/ManageStatusPage.vue | /manage-status-page | src/router.js:141 |
| uptime-kuma | src/pages/AddStatusPage.vue | /add-status-page | src/router.js:145 |
| uptime-kuma | src/pages/ManageMaintenance.vue | /maintenance | src/router.js:149 |
| uptime-kuma | src/pages/EditMaintenance.vue | /add-maintenance | src/router.js:153 |
| uptime-kuma | src/pages/EditMaintenance.vue | /maintenance/edit/:id | src/router.js:157 |
| uptime-kuma | src/pages/EditMaintenance.vue | /maintenance/clone/:id | src/router.js:161 |
| uptime-kuma | src/pages/Setup.vue | /setup | src/router.js:169 |
| uptime-kuma | src/pages/SetupDatabase.vue | /setup-database | src/router.js:173 |
| uptime-kuma | src/pages/StatusPage.vue | /status-page | src/router.js:177 |
| uptime-kuma | src/pages/StatusPage.vue | /status | src/router.js:181 |
| uptime-kuma | src/pages/StatusPage.vue | /status/:slug | src/router.js:185 |
| uptime-kuma | src/pages/NotFound.vue | /:pathMatch(.*)* | src/router.js:189 |

### socket_event

| module | event | handler | at |
| --- | --- | --- | --- |
| uptime-kuma | add | server/server.js | server/server.js:422 |
| uptime-kuma | editMonitor | server/server.js | server/server.js:507 |
| uptime-kuma | deleteMonitor | server/server.js | server/server.js:839 |
| uptime-kuma | setSettings | server/server.js | server/server.js:1179 |
| uptime-kuma | addNotification | server/server.js | server/server.js:1252 |
| uptime-kuma | testNotification | server/server.js | server/server.js:1293 |
| uptime-kuma | addAPIKey | server/socket-handlers/api-key-socket-handler.js::apiKeySocketHandler | server/socket-handlers/api-key-socket-handler.js:18 |
| uptime-kuma | needSetup | server/socket-handlers/better-auth-socket-handler.ts::betterAuthSocketHandler | server/socket-handlers/better-auth-socket-handler.ts:9 |
| uptime-kuma | getMonitorChartData | server/socket-handlers/chart-socket-handler.js::chartSocketHandler | server/socket-handlers/chart-socket-handler.js:6 |
| uptime-kuma | cloudflared_start | server/socket-handlers/cloudflared-socket-handler.js::cloudflaredSocketHandler | server/socket-handlers/cloudflared-socket-handler.js:58 |
| uptime-kuma | shrinkDatabase | server/socket-handlers/database-socket-handler.js::databaseSocketHandler | server/socket-handlers/database-socket-handler.js:26 |
| uptime-kuma | addDockerHost | server/socket-handlers/docker-socket-handler.js::dockerSocketHandler | server/socket-handlers/docker-socket-handler.js:12 |
| uptime-kuma | addMaintenance | server/socket-handlers/maintenance-socket-handler.js::maintenanceSocketHandler | server/socket-handlers/maintenance-socket-handler.js:16 |
| uptime-kuma | addProxy | server/socket-handlers/proxy-socket-handler.js::proxySocketHandler | server/socket-handlers/proxy-socket-handler.js:13 |
| uptime-kuma | addRemoteBrowser | server/socket-handlers/remote-browser-socket-handler.js::remoteBrowserSocketHandler | server/socket-handlers/remote-browser-socket-handler.js:14 |
| uptime-kuma | postIncident | server/socket-handlers/status-page-socket-handler.js::statusPageSocketHandler | server/socket-handlers/status-page-socket-handler.js:34 |
| uptime-kuma | saveStatusPage | server/socket-handlers/status-page-socket-handler.js::statusPageSocketHandler | server/socket-handlers/status-page-socket-handler.js:292 |
| uptime-kuma | addStatusPage | server/socket-handlers/status-page-socket-handler.js::statusPageSocketHandler | server/socket-handlers/status-page-socket-handler.js:436 |

### main

| module | what | at |
| --- | --- | --- |
| uptime-kuma | Express + Socket.io monitoring server entrypoint | server/server.js:214 |
| uptime-kuma | Vue 3 SPA client entrypoint | src/main.js:23 |
| uptime-kuma | Go Docker HEALTHCHECK probe binary | extra/healthcheck.go:74 |
| uptime-kuma | Admin password reset CLI | extra/reset-password.mts:1 |
| uptime-kuma | Admin 2FA removal CLI | extra/remove-2fa.mts:10 |
| kuma-pr | PR Docker container launcher CLI | extra/kuma-pr/index.mjs:1 |
| docker-latest-warning | Browser warning script injected into legacy v1 Docker image | extra/docker-latest-warning/docker-latest-warning.js:1 |
| extra/push-examples/javascript-fetch | JavaScript push monitor example script | extra/push-examples/javascript-fetch/index.js:6 |
| extra/push-examples/typescript-fetch | TypeScript push monitor example script | extra/push-examples/typescript-fetch/index.ts:6 |
| extra/uptime-kuma-push | Standalone Go push monitor agent | extra/uptime-kuma-push/uptime-kuma-push.go:34 |

### scheduled

| name | module | schedule | handler | at |
| --- | --- | --- | --- | --- |
| clear-old-data | uptime-kuma | 14 03 * * * | server/jobs/clear-old-data.js::clearOldData | server/jobs.js:8 |
| incremental-vacuum | uptime-kuma | */5 * * * * | server/jobs/incremental-vacuum.js::incrementalVacuum | server/jobs.js:14 |
| update-checker | uptime-kuma | every 48h | server/check-version.js::startInterval | server/check-version.js:49 |
| monitor-loop | uptime-kuma | per-monitor interval | server/model/monitor.js::Monitor.start | server/model/monitor.js:480 |
| maintenance-cron | uptime-kuma | per-maintenance cron/date | server/model/maintenance.js::Maintenance | server/model/maintenance.js:234 |
| stats-refresh | uptime-kuma | periodic stats cache refresh | server/stats-refresh.ts::startStatsRefresh | server/server.js:1469 |

### test

| module | what | runner | at |
| --- | --- | --- | --- |
| uptime-kuma | 105 backend tests under test/backend-test/ and 6 frontend unit tests under test/frontend-test/ | node --test | extra/run-backend-tests.mjs:5 |
| uptime-kuma | 22 Playwright browser E2E spec files under test/e2e/specs/ | playwright | playwright.config.js:18 |
| uptime-kuma | Dashboard performance benchmark script | node | test/test-dashboard-performance.mts:1 |

## 10. Routes and their callers

| module | method | path | caller | handler |
| --- | --- | --- | --- | --- |
| uptime-kuma | GET | /api/entry-page | src/pages/Entry.vue:27 | server/routers/api-router.js |
| uptime-kuma | GET | /setup-database-info | src/pages/Setup.vue:101 | server/server.js |
| uptime-kuma | GET | /setup-database-info | src/pages/SetupDatabase.vue:214 | server/setup-database.js |
| uptime-kuma | POST | /setup-database | src/pages/SetupDatabase.vue:228 | server/setup-database.js |
| uptime-kuma | POST | /api/setup | src/pages/Setup.vue:122 | server/routers/better-auth-router.ts::createFirstAdmin |
| uptime-kuma | POST | /api/auth/* | src/auth-client.ts:29 | server/routers/better-auth-router.ts::createBetterAuthRouter |
| uptime-kuma | POST | /api/auth/* | src/auth-client.ts:50 | server/routers/better-auth-router.ts::createBetterAuthRouter |
| uptime-kuma | POST | /api/auth/* | src/auth-client.ts:65 | server/routers/better-auth-router.ts::createBetterAuthRouter |
| uptime-kuma | POST | /api/auth/* | src/components/settings/Security.vue:195 | server/routers/better-auth-router.ts::createBetterAuthRouter |
| uptime-kuma | POST | /api/auth/* | src/components/TwoFADialog.vue:177 | server/routers/better-auth-router.ts::createBetterAuthRouter |
| uptime-kuma | GET | /api/status-page/:slug | src/pages/StatusPage.vue:1054 | server/routers/status-page-router.js |
| uptime-kuma | GET | /api/status-page/heartbeat/:slug | src/pages/StatusPage.vue:1074 | server/routers/status-page-router.js |
| uptime-kuma | GET | /api/push/:pushToken | extra/uptime-kuma-push/uptime-kuma-push.go:34 | server/routers/api-router.js |
| uptime-kuma | GET | /api/push/:pushToken | extra/push-examples/javascript-fetch/index.js:6 | server/routers/api-router.js |
| uptime-kuma | GET | /api/push/:pushToken | extra/push-examples/typescript-fetch/index.ts:6 | server/routers/api-router.js |
| uptime-kuma | GET | / | extra/healthcheck.go:74 | server/server.js |
| uptime-kuma | WS | /socket.io/ | src/mixins/socket.js:153 | server/server.js |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| sqlite | Knex and RedBeanNode SQLite database connection | server/database.js:154 |
| mariadb | Container-embedded mariadbd child process and mysql2 connection | server/embedded-mariadb.js:13 |
| mysql | MySQL/MariaDB monitor query probe via mysql2 | server/monitor-types/mysql.js:19 |
| postgresql | PostgreSQL monitor query probe via pg | server/monitor-types/postgres.js:13 |
| mongodb | MongoDB monitor probe via mongodb client | server/monitor-types/mongodb.js:12 |
| redis | Redis PING monitor probe via redis client | server/monitor-types/redis.js:11 |
| rabbitmq | RabbitMQ Management HTTP healthcheck probe via axios | server/monitor-types/rabbitmq.js:12 |
| mssql | MS SQL Server monitor query probe via mssql | server/monitor-types/mssql.js:19 |
| oracledatabase | Oracle Database monitor query probe via oracledb | server/monitor-types/oracledb.js:19 |
| docker | Docker Engine HTTP API container list and status inspection | server/docker.js:87 |
| cloudflare | Cloudflare Tunnel daemon connection via node-cloudflared-tunnel | server/socket-handlers/cloudflared-socket-handler.js:67 |
| globalping | Globalping distributed measurement API request | server/monitor-types/globalping.js:92 |
| remote-playwright | Remote Playwright browser WebSocket connection | server/monitor-types/real-browser-monitor-type.js:102 |
| iana-rdap | IANA RDAP bootstrap JSON and TLD RDAP domain expiry lookup | server/model/domain_expiry.js:54 |
| haveibeenpwned | Leaked-password screening via Better Auth haveIBeenPwned plugin | server/better-auth.ts:11 |
| uptime-kuma-version-feed | 48-hour check against https://uptime.kuma.pet/version | server/check-version.js:24 |
| smtp | Outgoing alert e-mail via nodemailer | server/notification-providers/smtp.js:93 |
| discord | Discord webhook notification POST | server/notification-providers/discord.js:91 |
| slack | Slack incoming webhook notification POST | server/notification-providers/slack.js:156 |
| telegram | Telegram Bot API sendMessage POST | server/notification-providers/telegram.js:104 |
| pagerduty | PagerDuty Events API request | server/notification-providers/pagerduty.js:104 |
| pushover | Pushover push alert POST | server/notification-providers/pushover.js:46 |
| webhook | Generic HTTP webhook notification POST | server/notification-providers/webhook.js:63 |
| webpush | Browser Web Push VAPID notification | server/notification-providers/Webpush.js:25 |
| apache_kafka | Apache Kafka producer monitor check via kafkajs | server/util.ts:124 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| primary_db/better_auth_user | SQL table | db/knex_migrations/2025-10-29-0000-better-auth.js:6 | entità | server/routers/better-auth-router.ts::createFirstAdmin, extra/remove-2fa.mts | server/routers/better-auth-router.ts::hasUser, server/better-auth.ts::auth |
| primary_db/better_auth_session | SQL table | db/knex_migrations/2025-10-29-0000-better-auth.js:15 | entità | server/better-auth.ts::auth | server/better-auth.ts::auth |
| primary_db/better_auth_account | SQL table | db/knex_migrations/2025-10-29-0000-better-auth.js:25 | entità | server/routers/better-auth-router.ts::createFirstAdmin, extra/reset-password.mts | server/better-auth.ts::auth |
| primary_db/better_auth_verification | SQL table | db/knex_migrations/2025-10-29-0000-better-auth.js:40 | entità | server/better-auth.ts::auth | server/better-auth.ts::auth |
| primary_db/better_auth_twoFactor | SQL table | db/knex_migrations/2026-06-08-0000-better-auth-2fa.js:6 | entità | server/better-auth.ts::auth, extra/remove-2fa.mts | server/better-auth.ts::auth |
| primary_db/better_auth_apikey | SQL table | db/knex_migrations/2026-06-29-0000-better-auth-api-key.js:6 | entità | server/socket-handlers/api-key-socket-handler.js::apiKeySocketHandler | server/auth.ts::verifyAPIKey, server/socket-handlers/api-key-socket-handler.js::apiKeySocketHandler |
| primary_db/user | SQL table (legacy) | db/knex_init_db.js:54, server/model/user.js:3 | entità | server/auth.ts::login | server/routers/better-auth-router.ts::hasUser, server/auth.ts::login |
| primary_db/api_key | SQL table (legacy) | db/knex_init_db.js:442, server/model/api_key.js:5 | entità | server/socket-handlers/api-key-socket-handler.js::apiKeySocketHandler | server/auth.ts::verifyLegacyAPIKey, server/socket-handlers/api-key-socket-handler.js::apiKeySocketHandler |
| primary_db/monitor | SQL table | db/knex_init_db.js:66, server/model/monitor.js:480 | entità | server/server.js, server/docker.js::DockerHost.delete, server/remote-browser.js::RemoteBrowser.delete | server/server.js::startMonitors, server/routers/api-router.js |
| primary_db/monitor_tls_info | SQL table | db/knex_init_db.js:359 | entità | server/model/monitor.js::Monitor.updateTlsInfo | server/model/monitor.js::Monitor.getCertExpiry |
| primary_db/monitor_notification | SQL table | db/knex_init_db.js:306 | entità | server/server.js::updateMonitorNotification, server/notification.js::applyNotificationEveryMonitor | server/model/monitor.js::Monitor.getNotificationList |
| primary_db/monitor_tag | SQL table | db/knex_init_db.js:337 | entità | server/server.js | server/model/monitor.js::Monitor.getTags |
| primary_db/heartbeat | SQL table | db/knex_init_db.js:125, server/model/heartbeat.js:13 | entità | server/model/monitor.js::Monitor.start, server/routers/api-router.js, server/jobs/clear-old-data.js::clearOldData | server/routers/status-page-router.js, server/client.js |
| primary_db/stat_minutely | SQL table | db/knex_migrations/2023-08-16-0000-create-uptime.js:3 | entità | server/uptime-calculator.js::UptimeCalculator | server/uptime-calculator.js::UptimeCalculator |
| primary_db/stat_hourly | SQL table | db/knex_migrations/2023-12-22-0000-hourly-uptime.js:2 | entità | server/uptime-calculator.js::UptimeCalculator | server/uptime-calculator.js::UptimeCalculator |
| primary_db/stat_daily | SQL table | db/knex_migrations/2023-08-16-0000-create-uptime.js:21 | entità | server/uptime-calculator.js::UptimeCalculator, server/jobs/clear-old-data.js::clearOldData | server/uptime-calculator.js::UptimeCalculator |
| primary_db/notification | SQL table | db/knex_init_db.js:296, server/notification.js:118 | entità | server/notification.js::Notification.save, server/notification.js::Notification.delete | server/model/monitor.js::Monitor.getNotificationList |
| primary_db/notification_sent_history | SQL table | db/knex_init_db.js:373 | entità | server/model/monitor.js::Monitor.sendCertNotificationByTargetDays | server/model/monitor.js::Monitor.sendCertNotificationByTargetDays |
| primary_db/status_page | SQL table | db/knex_init_db.js:185, server/model/status_page.js:24 | entità | server/socket-handlers/status-page-socket-handler.js::statusPageSocketHandler | server/routers/status-page-router.js, server/model/status_page.js::StatusPage.handleStatusPageResponse |
| primary_db/status_page_cname | SQL table | db/knex_init_db.js:391 | entità | server/socket-handlers/status-page-socket-handler.js::statusPageSocketHandler | server/model/status_page.js::StatusPage |
| primary_db/group | SQL table | db/knex_init_db.js:26, server/model/group.js:4 | entità | server/socket-handlers/status-page-socket-handler.js::statusPageSocketHandler | server/routers/status-page-router.js |
| primary_db/monitor_group | SQL table | db/knex_init_db.js:248 | entità | server/socket-handlers/status-page-socket-handler.js::statusPageSocketHandler | server/routers/status-page-router.js |
| primary_db/incident | SQL table | db/knex_init_db.js:151, server/model/incident.js:5 | entità | server/socket-handlers/status-page-socket-handler.js::statusPageSocketHandler | server/routers/status-page-router.js |
| primary_db/maintenance | SQL table | db/knex_init_db.js:164, server/model/maintenance.js:9 | entità | server/socket-handlers/maintenance-socket-handler.js::maintenanceSocketHandler, server/model/maintenance.js::Maintenance | server/model/monitor.js::Monitor, server/socket-handlers/maintenance-socket-handler.js::maintenanceSocketHandler |
| primary_db/maintenance_timeslot | SQL table | db/knex_init_db.js:228 | entità | server/model/maintenance.js::Maintenance | server/model/maintenance.js::Maintenance |
| primary_db/monitor_maintenance | SQL table | db/knex_init_db.js:272 | entità | server/socket-handlers/maintenance-socket-handler.js::maintenanceSocketHandler | server/socket-handlers/maintenance-socket-handler.js::maintenanceSocketHandler |
| primary_db/maintenance_status_page | SQL table | db/knex_init_db.js:205 | entità | server/socket-handlers/maintenance-socket-handler.js::maintenanceSocketHandler | server/socket-handlers/maintenance-socket-handler.js::maintenanceSocketHandler |
| primary_db/tag | SQL table | db/knex_init_db.js:329, server/model/tag.js:3 | entità | server/server.js | server/prometheus.js::Prometheus.init, server/server.js |
| primary_db/setting | SQL table | db/knex_init_db.js:383, server/settings.js:71 | entità | server/settings.js::Settings.set, server/socket-handlers/cloudflared-socket-handler.js::cloudflaredSocketHandler, server/model/domain_expiry.js::getRdapDnsData | server/settings.js::Settings, server/jobs/clear-old-data.js::clearOldData |
| primary_db/domain_expiry | SQL table | db/knex_migrations/2025-09-02-0000-add-domain-expiry.js:6, server/model/domain_expiry.js:1 | entità | server/model/domain_expiry.js::DomainExpiry | server/model/domain_expiry.js::DomainExpiry, server/model/monitor.js::Monitor |
| primary_db/proxy | SQL table | db/knex_init_db.js:37, server/proxy.js:10 | entità | server/proxy.js::Proxy | server/model/monitor.js::Monitor |
| primary_db/docker_host | SQL table | db/knex_init_db.js:17, server/docker.js:9 | entità | server/docker.js::DockerHost.save, server/docker.js::DockerHost.delete | server/model/monitor.js::Monitor |
| primary_db/remote_browser | SQL table | db/knex_migrations/2023-10-16-0000-create-remote-browsers.js:3, server/remote-browser.js:3 | entità | server/remote-browser.js::RemoteBrowser.save, server/remote-browser.js::RemoteBrowser.delete | server/remote-browser.js::RemoteBrowser.get, server/monitor-types/real-browser-monitor-type.js::getRemoteBrowser |
| data_dir/db-config.json | JSON config file | server/database.js:223 | filesystem | server/setup-database.js::SetupDatabase | server/database.js::readDBConfig |
| data_dir/upload | upload directory | server/database.js:159 | filesystem | server/socket-handlers/status-page-socket-handler.js::statusPageSocketHandler | server/server.js |
| data_dir/screenshots | screenshots directory | server/database.js:166 | filesystem | server/monitor-types/real-browser-monitor-type.js | server/server.js |
| data_dir/error.log | append log file | server/uptime-kuma-server.ts:387 | filesystem | server/uptime-kuma-server.ts::errorLog |  |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| server/config.js:12, extra/healthcheck.go:23 | UPTIME_KUMA_PORT | server/config.js:12 |
| server/config.js:10, extra/healthcheck.go:44 | UPTIME_KUMA_HOST | server/config.js:10 |
| server/database.js:152 | DATA_DIR | server/database.js:152 |
| server/setup-database.js:98 | UPTIME_KUMA_DB_TYPE | server/setup-database.js:101 |
| server/setup-database.js:102 | UPTIME_KUMA_DB_HOSTNAME | server/setup-database.js:102 |
| server/setup-database.js:103 | UPTIME_KUMA_DB_PORT | server/setup-database.js:103 |
| server/setup-database.js:104 | UPTIME_KUMA_DB_NAME | server/setup-database.js:104 |
| server/setup-database.js:105 | UPTIME_KUMA_DB_USERNAME | server/setup-database.js:105 |
| server/setup-database.js:106 | UPTIME_KUMA_DB_PASSWORD | server/setup-database.js:106 |
| docker/debian-base.dockerfile:69, server/setup-database.js:127 | UPTIME_KUMA_ENABLE_EMBEDDED_MARIADB | server/setup-database.js:127 |
| docker/dockerfile:41, server/server.js:81 | UPTIME_KUMA_IS_CONTAINER | server/server.js:81 |
| server/better-auth.ts:261 | UPTIME_KUMA_AUTH_SECRET | server/better-auth.ts:261 |
| server/initial-admin.ts:11 | UK_INITIAL_ADMIN_USERNAME | server/initial-admin.ts:11 |
| server/initial-admin.ts:12 | UK_INITIAL_ADMIN_PASSWORD | server/initial-admin.ts:12 |
| server/better-auth.ts:38 | UPTIME_KUMA_DISABLE_LEAK_PWD_CHECK | server/better-auth.ts:38 |
| server/server.js:162 | UPTIME_KUMA_CLOUDFLARED_TOKEN | server/server.js:162 |
| server/server.js:76 | UPTIME_KUMA_WS_ORIGIN_CHECK | server/server.js:76, server/uptime-kuma-server.ts:180 |
| server/server.js:87 | UPTIME_KUMA_DEBUG_INSPECTOR | server/server.js:87 |
| server/database.js:171 | DOCKER_TLS_DIR_PATH | server/database.js:171 |
| docker/dockerfile:42, server/server.js:72 | NODE_ENV | server/server.js:72, src/auth-client.ts:7 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | also_in | needs | in_daodan | shell | before | env | runner | scope | surface | port | port_in | configured_in | whole_system | ports | note | interactive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | uptime-kuma |  | . | npm, clean-install, --no-fund | ci | dichiarato | .github/workflows/auto-test.yml:104 | run: npm clean-install --no-fund | Installs pinned npm dependencies from package-lock.json in CI. | .github/workflows/auto-test.yml:152, .github/workflows/auto-test.yml:181, .github/workflows/release-nightly.yml:58 | `{"files": [{"name": "package-lock.json", "at": "package-lock.json"}], "tools": [{"name": "node", "at": ".github/workflows/auto-test.yml:45"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | uptime-kuma |  | . | npx, playwright@${{ env.PLAYWRIGHT_VERSION }}, install, --with-deps, chromium | ci | dichiarato | .github/workflows/auto-test.yml:205 | npx playwright@${{ env.PLAYWRIGHT_VERSION }} install --with-deps chromium | Installs the Playwright Chromium browser binary and OS dependencies for E2E tests in CI. |  | `{"env": [{"name": "PLAYWRIGHT_VERSION", "at": ".github/workflows/auto-test.yml:160"}], "tools": [{"name": "node", "at": ".github/workflows/auto-test.yml:179"}]}` | not measured | yes | `[{"root": ".", "argv": ["npm", "clean-install", "--no-fund"], "declared_in": ".github/workflows/auto-test.yml:181"}]` |  |  |  |  |  |  |  |  |  |  |  |
| builds | uptime-kuma |  | . | npm, run, build | ci | dichiarato | .github/workflows/auto-test.yml:105 | - run: npm run build | Builds the Vue 3 Vite production bundle into dist/ in CI. | .github/workflows/auto-test.yml:212 | `{"tools": [{"name": "node", "at": ".github/workflows/auto-test.yml:45"}]}` | not measured |  | `[{"root": ".", "argv": ["npm", "clean-install", "--no-fund"], "declared_in": ".github/workflows/auto-test.yml:104"}]` |  |  |  |  |  |  |  |  |  |  |  |
| tests | uptime-kuma |  | . | npm, run, test-backend | ci | dichiarato | .github/workflows/auto-test.yml:125 | - run: npm run test-backend | Runs the backend and frontend unit/integration Node test suites (including testcontainers tests) in CI. |  | `{"env": [{"name": "HEADLESS_TEST", "at": ".github/workflows/auto-test.yml:127"}, {"name": "JUST_FOR_TEST", "at": ".github/workflows/auto-test.yml:128"}], "tools": [{"name": "node", "at": ".github/workflows/auto-test.yml:45"}, {"name": "apprise", "at": ".github/workflows/auto-test.yml:57"}, {"name": "sipsak", "at": ".github/workflows/auto-test.yml:93"}, {"name": "docker", "at": "extra/run-backend-tests.mjs:10"}]}` | not measured |  | `[{"root": ".", "argv": ["npm", "clean-install", "--no-fund"], "declared_in": ".github/workflows/auto-test.yml:104"}, {"root": ".", "argv": ["npm", "run", "build"], "declared_in": ".github/workflows/auto-test.yml:105"}]` | `{"HEADLESS_TEST": "1"}` | node --test | integration |  |  |  |  |  |  |  |  |
| tests | uptime-kuma | Web application | . | npm, run, test-e2e | ci | dichiarato | .github/workflows/auto-test.yml:213 | - run: npm run test-e2e | Runs the Playwright browser E2E test suite against the built Uptime Kuma server on port 3001 in CI. |  | `{"env": [{"name": "PLAYWRIGHT_VERSION", "at": ".github/workflows/auto-test.yml:160"}], "tools": [{"name": "node", "at": ".github/workflows/auto-test.yml:179"}, {"name": "playwright", "at": ".github/workflows/auto-test.yml:205"}]}` | not measured |  | `[{"root": ".", "argv": ["npm", "clean-install", "--no-fund"], "declared_in": ".github/workflows/auto-test.yml:181"}, {"root": ".", "argv": ["npx", "playwright@${{ env.PLAYWRIGHT_VERSION }}", "install", "--with-deps", "chromium"], "declared_in": ".github/workflows/auto-test.yml:205"}, {"root": ".", "argv": ["npm", "run", "build"], "declared_in": ".github/workflows/auto-test.yml:212"}]` |  | playwright | ui | web | 3001 | playwright.config.js:10 | playwright.config.js:16 |  |  |  |  |
| builds | uptime-kuma |  | . | npm, run, build-docker-base-slim | ci | dichiarato | .github/workflows/build-docker-base.yml:45 | run: npm run build-docker-base-slim | Builds and pushes the multi-arch slim base Docker image in CI. |  | `{"env": [{"name": "DOCKERHUB_USERNAME", "at": ".github/workflows/build-docker-base.yml:29"}, {"name": "DOCKERHUB_TOKEN", "at": ".github/workflows/build-docker-base.yml:30"}, {"name": "GHCR_USERNAME", "at": ".github/workflows/build-docker-base.yml:36"}, {"name": "GHCR_TOKEN", "at": ".github/workflows/build-docker-base.yml:37"}], "tools": [{"name": "docker", "at": "package.json:40"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | uptime-kuma |  | . | npm, run, build-docker-base | ci | dichiarato | .github/workflows/build-docker-base.yml:48 | run: npm run build-docker-base | Builds and pushes the multi-arch full base Docker image (with MariaDB and Chromium) in CI. |  | `{"env": [{"name": "DOCKERHUB_USERNAME", "at": ".github/workflows/build-docker-base.yml:29"}, {"name": "DOCKERHUB_TOKEN", "at": ".github/workflows/build-docker-base.yml:30"}, {"name": "GHCR_USERNAME", "at": ".github/workflows/build-docker-base.yml:36"}, {"name": "GHCR_TOKEN", "at": ".github/workflows/build-docker-base.yml:37"}], "tools": [{"name": "docker", "at": "package.json:39"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts |  | Web application | . | concurrently, -k, -r, wait-on tcp:3000 && node --run start-server-dev , node --run start-frontend-dev | project | dichiarato | package.json:21 | "dev": "concurrently | Starts both the Vite frontend dev server (port 3000) and the Express/Socket.io dev server (port 3001) concurrently. |  |  | not measured | yes |  |  |  |  | web |  |  |  | yes | `[{"service": "frontend", "port": 3000, "port_in": "vite.config.mjs:13"}, {"service": "server", "port": 3001, "port_in": "server/config.js:12"}]` |  |  |
| starts | uptime-kuma | Web application | . | cross-env, NODE_ENV=development, vite, --host | project | dichiarato | package.json:22 | "start-frontend-dev": "cross-env NODE_ENV=development vite --host" | Starts the Vite development server hosting the Vue 3 SPA on port 3000. |  |  | not measured |  |  | `{"NODE_ENV": "development"}` |  |  | web | 3000 | vite.config.mjs:13 | vite.config.mjs:11 |  |  |  |  |
| starts | uptime-kuma | Web application | . | node, --run, start-server | project | dichiarato | package.json:23 | "start": "node --run start-server" | Starts the Uptime Kuma server serving both the API/Socket.io backend and the prebuilt dist/ Vue SPA on port 3001. | ecosystem.config.js:6 |  | not measured |  | `[{"root": ".", "argv": ["vite", "build"], "declared_in": "package.json:27"}]` |  |  |  | web | 3001 | server/config.js:12 |  |  |  |  |  |
| starts | uptime-kuma | Web application | . | node, --import=tsx, server/server.js | project | dichiarato | package.json:24 | "start-server": "node --import=tsx server/server.js" | Starts the Uptime Kuma server directly with the tsx TypeScript loader on port 3001. |  |  | not measured |  |  |  |  |  | web | 3001 | server/config.js:12 |  |  |  |  |  |
| starts | uptime-kuma | Web application | . | cross-env, NODE_ENV=development, tsx, server/server.js | project | dichiarato | package.json:25 | "start-server-dev": "cross-env NODE_ENV=development tsx server/server.js" | Starts the monitoring server in development mode (enabling dev CORS, test webhook routes, and Node inspector on port 9229). |  |  | not measured |  |  | `{"NODE_ENV": "development"}` |  |  | web | 3001 | server/config.js:12 |  |  |  |  |  |
| starts | uptime-kuma | Web application | . | cross-env, NODE_ENV=development, tsx, --watch, server/server.js | project | dichiarato | package.json:26 | "start-server-dev:watch": "cross-env NODE_ENV=development tsx --watch server/server.js" | Starts the monitoring server in development watch mode with automatic reload on source edits. |  |  | not measured |  |  | `{"NODE_ENV": "development"}` |  |  | web | 3001 | server/config.js:12 |  |  |  |  |  |
| starts | uptime-kuma | Web application | . | vite, preview, --host | project | dichiarato | package.json:38 | "vite-preview-dist": "vite preview --host" | Previews the built static frontend dist/ directory with Vite preview. |  |  | not measured |  | `[{"root": ".", "argv": ["vite", "build"], "declared_in": "package.json:27"}]` |  |  |  | web |  |  |  |  |  |  |  |
| starts | uptime-kuma | Web application | . | node, --run, build, &&, node, --run, start-server-dev | project | dichiarato | package.json:61 | "build-dist-and-restart": "node --run build && node --run start-server-dev" | Rebuilds the frontend dist/ bundle and launches the development server on port 3001. |  |  | not measured | yes |  |  |  |  | web | 3001 | server/config.js:12 |  |  |  |  |  |
| starts | uptime-kuma | Web application | . | node, extra/start-clear-server.mjs | project | dichiarato | package.json:51 | "start-clear-server": "node extra/start-clear-server.mjs" | Wipes the local test data directory and starts a fresh Uptime Kuma server instance. |  |  | not measured |  |  |  |  |  | web | 3001 | server/config.js:12 |  |  |  |  |  |
| starts |  | Web application | . | docker, compose, up | project | dichiarato | compose.yaml:2 | uptime-kuma: | Starts Uptime Kuma via the root Docker Compose stack on port 3001 with ./data volume. |  | `{"files": [{"name": "compose.yaml", "at": "compose.yaml"}], "tools": [{"name": "docker", "at": "compose.yaml:3"}]}` | not measured |  |  |  |  |  | web | 3001 | compose.yaml:9 |  | yes |  |  |  |
| starts |  | Web application | docker | docker-compose, -f, docker-compose-dev.yml, up, --force-recreate | project | dichiarato | package.json:65 | docker-compose -f docker-compose-dev.yml up --force-recreate | Starts the nightly development container mounting local server/ and db/ folders. |  | `{"files": [{"name": "docker/docker-compose-dev.yml", "at": "docker/docker-compose-dev.yml"}], "tools": [{"name": "docker", "at": "docker/docker-compose-dev.yml:6"}]}` | not measured |  |  |  |  |  | web |  |  |  | yes | `[{"service": "uptime-kuma", "port": 3001, "port_in": "docker/docker-compose-dev.yml:12"}, {"service": "mariadb", "port": 3307, "port_in": "docker/docker-compose-dev.yml:13"}]` |  |  |
| starts | uptime-kuma | Web application | . | docker, run, --rm, --env, NODE_ENV=development, -p, 3001:3001, louislam/uptime-kuma:nightly3 | project | dichiarato | package.json:64 | "quick-run-nightly": "docker run | Runs the nightly Uptime Kuma Docker image ephemerally on port 3001. |  | `{"tools": [{"name": "docker", "at": "package.json:64"}]}` | not measured |  |  | `{"NODE_ENV": "development"}` |  |  | web | 3001 | package.json:64 |  |  |  |  |  |
| starts | uptime-kuma | Web application | docker | /usr/bin/dumb-init, --, node, server/server.js | project | dichiarato | docker/dockerfile:50 | CMD ["node", "server/server.js"] | Starts the precompiled Uptime Kuma production server inside the release Docker image on port 3001. |  |  | not measured |  |  |  |  |  | web | 3001 | docker/dockerfile:47 |  |  |  | Image WORKDIR is /app (docker/dockerfile:37); ENTRYPOINT is /usr/bin/dumb-init -- (docker/dockerfile:49) and server .ts files are precompiled. |  |
| builds | uptime-kuma |  | . | vite, build | project | dichiarato | package.json:27 | "build": "vite build" | Bundles and compresses (gzip + brotli) the Vue 3 frontend assets into dist/. |  |  | not measured |  |  |  |  |  |  |  |  | vite.config.mjs:11 |  |  |  |  |
| builds | uptime-kuma |  | . | node, extra/precompile-server.js | project | dichiarato | package.json:28 | "precompile-server": "node extra/precompile-server.js" | Transpiles server/ and src/ TypeScript files to plain JavaScript for running without tsx in Docker images. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | uptime-kuma |  | docker | npm, run, precompile-server | project | dichiarato | docker/dockerfile:26 | RUN npm run precompile-server | Precompiles TypeScript server sources inside the Docker build stage. |  |  | not measured |  | `[{"root": "docker", "argv": ["npm", "ci", "--omit=dev"], "declared_in": "docker/dockerfile:21"}]` |  |  |  |  |  |  |  |  |  | Image WORKDIR is /app (docker/dockerfile:15); followed by deleting .ts sources and tsx/esbuild. |  |
| builds | uptime-kuma |  | docker | node, ./extra/build-healthcheck.js, $TARGETPLATFORM | project | dichiarato | docker/builder-go.dockerfile:14 | node ./extra/build-healthcheck.js $TARGETPLATFORM | Compiles extra/healthcheck.go for the target container platform architecture. |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  | Image WORKDIR is /app (docker/builder-go.dockerfile:5). |  |
| builds | uptime-kuma |  | . | node, --run, build, &&, docker, build, -f, docker/dockerfile, -t, louislam/uptime-kuma:nightly3, --target, nightly, . | project | dichiarato | package.json:42 | "build-docker-nightly-local": | Builds the frontend bundle and constructs a local nightly Docker image. |  | `{"tools": [{"name": "docker", "at": "package.json:42"}]}` | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | uptime-kuma |  | docker | npm, ci, --omit=dev | project | dichiarato | docker/dockerfile:21 | RUN npm ci --omit=dev | Installs production-only npm dependencies inside the Docker build stage. |  |  | not measured |  |  | `{"PUPPETEER_SKIP_CHROMIUM_DOWNLOAD": "1"}` |  |  |  |  |  |  |  |  | Image WORKDIR is /app (docker/dockerfile:15). |  |
| prepares | uptime-kuma |  | . | node, extra/download-dist.js | project | dichiarato | package.json:47 | "download-dist": "node extra/download-dist.js" | Downloads the prebuilt frontend dist/ archive for the release version from GitHub Releases. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | uptime-kuma |  | . | git, checkout, 2.5.12, &&, npm, ci, --omit, dev, --no-audit, &&, npm, run, download-dist | project | dichiarato | package.json:46 | "setup": "git checkout | Installs production dependencies and downloads the prebuilt frontend dist/ archive for manual host installation. |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | uptime-kuma |  | . | cross-env, TEST_BACKEND=1, node, extra/run-backend-tests.mjs, --experimental-test-coverage, --test-coverage-exclude=test/**, --test-reporter=spec | project | dichiarato | package.json:31 | "test-backend": "cross-env TEST_BACKEND=1 | Runs backend and frontend unit/integration tests via Node built-in test runner with coverage reporting. |  | `{"env": [{"name": "TEST_BACKEND", "at": "package.json:31"}], "tools": [{"name": "docker", "at": "extra/run-backend-tests.mjs:10"}]}` | not measured |  |  | `{"TEST_BACKEND": "1"}` | node --test | integration |  |  |  |  |  |  |  |  |
| tests | uptime-kuma | Web application | . | playwright, test | project | dichiarato | package.json:32 | "test-e2e": "playwright test" | Runs the Playwright browser E2E test suite against the built Uptime Kuma server on port 3001. |  |  | not measured |  | `[{"root": ".", "argv": ["vite", "build"], "declared_in": "package.json:27"}]` |  | playwright | ui | web | 3001 | playwright.config.js:10 | playwright.config.js:16 |  |  |  |  |
| tests | uptime-kuma | Web application | . | cross-env, SKIP_TESTCONTAINER=1, npm, run, build, &&, npm, run, test-e2e | project | dichiarato | package.json:34 | "test-e2e-local": | Builds dist/ and runs Playwright E2E tests locally without testcontainers. |  |  | not measured | yes |  | `{"SKIP_TESTCONTAINER": "1"}` | playwright | ui | web | 3001 | playwright.config.js:10 |  |  |  |  |  |
| tests | uptime-kuma | Web application | . | playwright, test, --ui, --ui-port=51063 | project | dichiarato | package.json:35 | "test-e2e-ui": "playwright test --ui --ui-port=51063" | Opens the interactive Playwright UI test runner on port 51063 for E2E specs targeting port 3001. |  |  | not measured |  |  |  | playwright | ui | web | 3001 | playwright.config.js:10 |  |  |  |  | yes |
| tests |  | Web application | . | node, --run, test-backend, &&, node, --run, test-e2e | project | dichiarato | package.json:29 | "test": "node --run test-backend && node --run test-e2e" | Runs both the Node backend/frontend test suite and the Playwright E2E browser suite. |  |  | not measured | yes |  |  | node --test | ui | web | 3001 | playwright.config.js:10 |  | yes |  |  |  |
| tests |  | Web application | . | node, --run, build, &&, npm, test | project | dichiarato | package.json:30 | "test-with-build": "node --run build && npm test" | Builds the Vite frontend bundle then runs backend/frontend tests and Playwright E2E tests. |  |  | not measured | yes |  |  | node --test | ui | web | 3001 | playwright.config.js:10 |  | yes |  |  |  |
| tests | uptime-kuma |  | . | node, test/test-dashboard-performance.mts | project | dichiarato | package.json:33 | "test-perf": "node test/test-dashboard-performance.mts" | Runs the dashboard performance benchmark script against a high-monitor-count dataset. |  |  | not measured |  |  |  | node | integration |  |  |  |  |  |  |  |  |
| tests | uptime-kuma |  | . | cross-env, TEST_BACKEND=1, NODE_V8_COVERAGE=private/coverage/raw/backend, node, extra/run-backend-tests.mjs, --test-reporter=spec | project | dichiarato | package.json:70 | "coverage:backend": | Runs backend and frontend unit/integration tests while collecting raw V8 coverage data. |  |  | not measured |  |  | `{"TEST_BACKEND": "1", "NODE_V8_COVERAGE": "private/coverage/raw/backend"}` | node --test | integration |  |  |  |  |  |  |  |  |
| builds | docker-latest-warning |  | extra/docker-latest-warning | docker, build, -f, Dockerfile.latest-warning, -t, louislam/uptime-kuma:latest-warning-test, . | project | dichiarato | extra/docker-latest-warning/package.json:5 | "build": "docker build -f Dockerfile.latest-warning | Builds the legacy v1 Docker warning image injecting docker-latest-warning.js into index.html. |  | `{"tools": [{"name": "docker", "at": "extra/docker-latest-warning/package.json:5"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | extra/push-examples/javascript-fetch |  | extra/push-examples/javascript-fetch | node, index.js | project | dichiarato | extra/push-examples/javascript-fetch/package.json:3 | "start": "node index.js" | Runs the JavaScript fetch push monitor client example. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | extra/push-examples/typescript-fetch |  | extra/push-examples/typescript-fetch | ts-node, index.ts | project | dichiarato | extra/push-examples/typescript-fetch/package.json:3 | "ts-node": "ts-node index.ts" | Runs the TypeScript fetch push monitor client example with ts-node. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | extra/push-examples/typescript-fetch |  | extra/push-examples/typescript-fetch | deno, run, --allow-net, index.ts | project | dichiarato | extra/push-examples/typescript-fetch/package.json:4 | "deno": "deno run --allow-net index.ts" | Runs the TypeScript fetch push monitor client example with Deno. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | extra/push-examples/typescript-fetch |  | extra/push-examples/typescript-fetch | bun, index.ts | project | dichiarato | extra/push-examples/typescript-fetch/package.json:5 | "bun": "bun index.ts" | Runs the TypeScript fetch push monitor client example with Bun. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | extra/uptime-kuma-push |  | extra/uptime-kuma-push | npm, run, build-win, &&, npm, run, build-linux-amd64, &&, npm, run, build-linux-arm64, &&, npm, run, build-linux-armv7, &&, npm, run, build-linux-armv6, &&, npm, run, build-linux-armv5, &&, npm, run, build-linux-riscv64 | project | dichiarato | extra/uptime-kuma-push/package.json:4 | "build-all": "npm run build-win | Cross-compiles the standalone Go uptime-kuma-push agent binary for Windows and Linux architectures. |  | `{"tools": [{"name": "go", "at": "extra/uptime-kuma-push/package.json:5"}]}` | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | extra/uptime-kuma-push |  | extra/uptime-kuma-push | node, build.js, $TARGETPLATFORM | project | dichiarato | extra/uptime-kuma-push/Dockerfile:8 | RUN node build.js $TARGETPLATFORM | Selects the matching precompiled Go push binary for the target Docker architecture. |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  | Image WORKDIR is /home/kuma (extra/uptime-kuma-push/Dockerfile:4). |  |
| starts | extra/uptime-kuma-push |  | extra/uptime-kuma-push | /home/kuma/uptime-kuma-push | project | dichiarato | extra/uptime-kuma-push/Dockerfile:16 | ENTRYPOINT ["/home/kuma/uptime-kuma-push"] | Starts the standalone Go push heartbeat client inside the push container image. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  | Image WORKDIR is /home/kuma (extra/uptime-kuma-push/Dockerfile:13). |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | env | port | port_in | rests_on | needs | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | uptime-kuma | Web application | . | node, --import=tsx, server/server.js | proposal | proposto | Starts Uptime Kuma with the built-in Node.js V8 inspector listening on port 9229 for DevTools/VSCode attachment. | server/server.js opens the built-in Node.js inspector on port 9229 whenever NODE_ENV=development or UPTIME_KUMA_DEBUG_INSPECTOR=1 is set. | web | `{"UPTIME_KUMA_DEBUG_INSPECTOR": "1"}` | 3001 | server/config.js:12 | package.json:24, server/server.js:87, server/server.js:102 | `{"env": [{"name": "UPTIME_KUMA_DEBUG_INSPECTOR", "at": "server/server.js:87"}]}` | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NODE_ENV | Runtime environment mode (defaults to production; development enables dev CORS, branch data dir, and Node inspector). | no | uptime-kuma | starts, builds, debug | server/server.js:72, src/auth-client.ts:7, src/mixins/socket.js:145 | no | server/server.js:73 | `[{"where": "dockerfile", "at": "docker/dockerfile:42", "how": "literal"}, {"where": "script", "at": "package.json:22", "how": "literal"}, {"where": "script", "at": "package.json:25", "how": "literal"}]` |  |
| UPTIME_KUMA_PORT | HTTP/HTTPS listening port for Uptime Kuma server (defaults to 3001). | no | uptime-kuma | starts | server/config.js:12, extra/healthcheck.go:23 | no | server/config.js:12 |  |  |
| PORT | Fallback HTTP listening port when UPTIME_KUMA_PORT and --port are unset. | no | uptime-kuma | starts | server/config.js:12, extra/healthcheck.go:58 | no | server/config.js:12 |  |  |
| UPTIME_KUMA_HOST | Bind hostname or IP address for the HTTP/HTTPS server. | no | uptime-kuma | starts | server/config.js:10, extra/healthcheck.go:44 | no |  |  |  |
| HOST | Fallback bind hostname (ignored on FreeBSD). | no | uptime-kuma | starts | server/config.js:9, extra/healthcheck.go:46 | no |  |  |  |
| UPTIME_KUMA_SSL_KEY | Filesystem path to TLS private key PEM file for HTTPS. | no | uptime-kuma | starts | server/config.js:16, extra/healthcheck.go:34 | no |  |  | native HTTPS TLS termination |
| SSL_KEY | Fallback path to TLS private key PEM file. | no | uptime-kuma | starts | server/config.js:16, extra/healthcheck.go:36 | no |  |  | native HTTPS TLS termination |
| UPTIME_KUMA_SSL_CERT | Filesystem path to TLS certificate PEM file for HTTPS. | no | uptime-kuma | starts | server/config.js:17, extra/healthcheck.go:39 | no |  |  | native HTTPS TLS termination |
| SSL_CERT | Fallback path to TLS certificate PEM file. | no | uptime-kuma | starts | server/config.js:17, extra/healthcheck.go:41 | no |  |  | native HTTPS TLS termination |
| UPTIME_KUMA_SSL_KEY_PASSPHRASE | Passphrase decrypting the TLS private key file. | yes | uptime-kuma | starts | server/config.js:20 | no |  |  | encrypted TLS private key |
| SSL_KEY_PASSPHRASE | Fallback passphrase for the TLS private key file. | yes | uptime-kuma | starts | server/config.js:21 | no |  |  | encrypted TLS private key |
| DATA_DIR | Directory storing kuma.db, db-config.json, uploads, screenshots, and error.log (defaults to ./data/). | no | uptime-kuma | starts, tests | server/database.js:152, test/backend-test/test-reset-password-embedded.js:24 | no | server/database.js:152 |  |  |
| DOCKER_TLS_DIR_PATH | Directory holding per-host ca.pem, cert.pem, and key.pem for TLS Docker daemon monitoring. | no | uptime-kuma | starts | server/database.js:171 | no | server/database.js:171 |  | Docker TCP TLS client certificates |
| UPTIME_KUMA_DB_TYPE | Pre-selects database engine (sqlite, mariadb, embedded-mariadb) to skip /setup-database. | no | uptime-kuma | starts | server/setup-database.js:98 | no |  |  | non-interactive database selection |
| UPTIME_KUMA_DB_HOSTNAME | Hostname of external MariaDB/MySQL server when UPTIME_KUMA_DB_TYPE=mariadb. | no | uptime-kuma | starts | server/setup-database.js:102 | no |  |  | external MariaDB/MySQL database |
| UPTIME_KUMA_DB_PORT | TCP port of external MariaDB/MySQL server. | no | uptime-kuma | starts | server/setup-database.js:103 | no |  |  | external MariaDB/MySQL database |
| UPTIME_KUMA_DB_NAME | Database schema name for external MariaDB/MySQL. | no | uptime-kuma | starts | server/setup-database.js:104 | no |  |  | external MariaDB/MySQL database |
| UPTIME_KUMA_DB_USERNAME | Database username (also supports UPTIME_KUMA_DB_USERNAME_FILE via getEnvOrFile). | no | uptime-kuma | starts | server/setup-database.js:105 | no |  |  | external MariaDB/MySQL database |
| UPTIME_KUMA_DB_PASSWORD | Database password (also supports UPTIME_KUMA_DB_PASSWORD_FILE via getEnvOrFile). | yes | uptime-kuma | starts | server/setup-database.js:106 | no |  |  | external MariaDB/MySQL database |
| UPTIME_KUMA_DB_SOCKET | Unix domain socket path for MariaDB/MySQL connections. | no | uptime-kuma | starts | server/setup-database.js:107, server/setup-database.js:166 | no |  |  | MariaDB Unix socket connection |
| UPTIME_KUMA_DB_SSL | Enables TLS for external MariaDB/MySQL connections when set to true. | no | uptime-kuma | starts | server/setup-database.js:108 | no |  |  | TLS MariaDB/MySQL connection |
| UPTIME_KUMA_DB_CA | PEM CA certificate content or file (via _FILE) for verifying MariaDB/MySQL TLS. | no | uptime-kuma | starts | server/setup-database.js:109 | no |  |  | custom CA for MariaDB/MySQL TLS |
| UPTIME_KUMA_DB_POOL_MAX_CONNECTIONS | Maximum connection pool size for MariaDB/MySQL. | no | uptime-kuma | starts | server/database.js:275 | no |  |  |  |
| UPTIME_KUMA_SQLITE_SINGLE_CONNECTION | Restricts SQLite Knex pool to a single connection when enabled. | no | uptime-kuma | starts | server/database.js:326 | no |  |  |  |
| UPTIME_KUMA_ENABLE_EMBEDDED_MARIADB | Exposes the Embedded MariaDB option in the setup wizard when set to 1. | no | uptime-kuma | starts | server/setup-database.js:127 | no |  | `[{"where": "dockerfile", "at": "docker/debian-base.dockerfile:69", "how": "literal"}]` | container-embedded MariaDB option |
| UPTIME_KUMA_IS_CONTAINER | Marks container execution, adjusting inspector bind address, Chromium path, and container UI hints. | no | uptime-kuma | starts, debug | server/server.js:81, server/monitor-types/real-browser-monitor-type.js:117 | no |  | `[{"where": "dockerfile", "at": "docker/dockerfile:41", "how": "literal"}]` |  |
| UPTIME_KUMA_AUTH_SECRET | Better Auth signing/encryption secret (auto-generated into db-config.json if omitted). | yes | uptime-kuma | starts | server/better-auth.ts:261 | no | server/better-auth.ts:267 |  |  |
| UK_INITIAL_ADMIN_USERNAME | Username for seeding the initial administrator on first startup when no user exists. | no | uptime-kuma | starts, tests | server/initial-admin.ts:11, test/backend-test/test-initial-admin.ts:22 | no |  |  | headless initial admin seeding |
| UK_INITIAL_ADMIN_PASSWORD | Password paired with UK_INITIAL_ADMIN_USERNAME for non-interactive admin creation. | yes | uptime-kuma | starts, tests | server/initial-admin.ts:12, test/backend-test/test-initial-admin.ts:28 | no |  |  | headless initial admin seeding |
| UPTIME_KUMA_DISABLE_LEAK_PWD_CHECK | Disables Better Auth Have I Been Pwned leaked-password checks when set truthy. | no | uptime-kuma | starts, tests | server/better-auth.ts:38, test/backend-test/test-initial-admin.ts:64 | no | server/better-auth.ts:39 |  |  |
| UPTIME_KUMA_WS_ORIGIN_CHECK | Controls Socket.io origin verification policy (cors-like by default, or bypass). | no | uptime-kuma | starts | server/server.js:76, server/uptime-kuma-server.ts:180 | no | server/server.js:77 |  |  |
| UPTIME_KUMA_DISABLE_FRAME_SAMEORIGIN | Omits the X-Frame-Options: SAMEORIGIN response header to allow iframe embedding. | no | uptime-kuma | starts | server/server.js:161 | no | server/server.js:161 |  |  |
| UPTIME_KUMA_CLOUDFLARED_TOKEN | Cloudflare Tunnel token that overrides the persisted token and starts cloudflared on boot. | yes | uptime-kuma | starts | server/server.js:162 | no |  |  | automatic Cloudflare Tunnel startup |
| UPTIME_KUMA_DEBUG_INSPECTOR | Opens the built-in Node.js inspector on port 9229 in production mode when set to 1. | no | uptime-kuma | debug, starts | server/server.js:87 | no |  |  | Node.js V8 debugger inspector on port 9229 |
| UPTIME_KUMA_ALLOW_ALL_CHROME_EXEC | Bypasses the allowlist of Chromium executable paths for Real Browser monitors when set to 1. | no | uptime-kuma | starts | server/monitor-types/real-browser-monitor-type.js:64 | no |  |  | custom Chromium binary paths |
| UPTIME_KUMA_HIDE_LOG | Comma-separated log level/module filter hiding matching log messages. | no | uptime-kuma | starts, tests | src/util.ts:221, test/backend-test/test-domain.js:1 | no |  |  |  |
| UPTIME_KUMA_LOG_FORMAT | Selects server log output formatting (e.g. JSON vs text). | no | uptime-kuma | starts | src/util.ts:263 | no |  |  |  |
| UPTIME_KUMA_LOG_RESPONSE_BODY_MONITOR_ID | Logs full HTTP response body for the specified monitor ID during troubleshooting. | no | uptime-kuma | starts, debug | server/model/monitor.js:738 | no |  |  |  |
| NOTIFICATION_PROXY | Proxy URL used by outbound notification provider requests. | no | uptime-kuma | starts | server/notification-providers/notification-provider.js:176 | no |  |  | outbound HTTP proxy for notifications |
| SQL_LOG | Enables verbose SQL query logging when set. | no | uptime-kuma | starts, debug | server/database.js:421 | no |  |  |  |
| SET_MIGRATE_AGGREGATE_TABLE_TO_TRUE | Marks legacy uptime aggregate table migration state as completed. | no | uptime-kuma | starts | server/database.js:926 | no |  |  |  |
| TIMELOGGER | Enables internal timing diagnostic logging. | no | uptime-kuma | starts, debug | server/util.ts:403, src/util.ts:414 | no |  |  |  |
| TZ | Process timezone read to determine server timezone defaults. | no | uptime-kuma | starts | server/uptime-kuma-server.ts:239 | no |  |  |  |
| TEST_CHECK_VERSION | Forces the version checker to simulate available version 1000.0.0 when set to 1. | no | uptime-kuma | debug, tests | server/check-version.js:27 | no |  |  |  |
| TEST_BACKEND | Signals backend unit/integration test execution to uptime calculator and utility helpers. | no | uptime-kuma | tests | server/uptime-calculator.js:125, server/util.ts:782 | no |  | `[{"where": "script", "at": "package.json:31", "how": "literal"}, {"where": "script", "at": "package.json:70", "how": "literal"}]` |  |
| E2E_TEST | Mounts test/e2e/e2e-router.ts helper endpoints on the Express server when set to 1. | no | uptime-kuma | tests | server/server.js:311 | no |  |  | E2E test helper routes (/_e2e/*) |
| HEADLESS_E2E_TESTS | Forces headless browser mode for local Playwright E2E runs when set to 1. | no | uptime-kuma | tests | playwright.config.js:13 | no | playwright.config.js:13 |  |  |
| HEADLESS_TEST | CI test flag passed to npm run test-backend for headless browser monitor tests. | no | uptime-kuma | tests | .github/workflows/auto-test.yml:127 | no |  | `[{"where": "ci", "at": ".github/workflows/auto-test.yml:127", "how": "literal"}]` |  |
| SKIP_TESTCONTAINER | Skips Docker-backed testcontainers integration tests when set. | no | uptime-kuma | tests | test/backend-test/monitors/test-postgres.js:12, test/backend-test/monitors/test-mysql.js:27 | no |  | `[{"where": "script", "at": "package.json:34", "how": "literal"}]` |  |
| TEST_EMBEDDED_MARIADB | Opt-in flag enabling embedded MariaDB password-reset integration tests. | no | uptime-kuma | tests | test/backend-test/test-reset-password-embedded.js:17 | no |  |  |  |
| PUPPETEER_SKIP_CHROMIUM_DOWNLOAD | Prevents npm install from downloading a redundant Chromium binary inside Docker builds. | no | uptime-kuma | prepares, builds | docker/dockerfile:17, docker/dockerfile:72 | no |  | `[{"where": "dockerfile", "at": "docker/dockerfile:17", "how": "literal"}, {"where": "dockerfile", "at": "docker/dockerfile:72", "how": "literal"}]` |  |
| NODE_V8_COVERAGE | Directory where Node writes raw V8 test coverage files during coverage:backend. | no | uptime-kuma | tests | package.json:70 | no |  | `[{"where": "script", "at": "package.json:70", "how": "literal"}]` |  |
| PLAYWRIGHT_VERSION | Pinned Playwright version installed in the CI e2e-test job. | no | uptime-kuma | prepares, tests | .github/workflows/auto-test.yml:200, .github/workflows/auto-test.yml:205 | yes |  | `[{"where": "ci", "at": ".github/workflows/auto-test.yml:160", "how": "literal"}]` |  |
| JUST_FOR_TEST | CI repository secret passed to npm run test-backend. | yes | uptime-kuma | tests | .github/workflows/auto-test.yml:128 | no |  | `[{"where": "ci", "at": ".github/workflows/auto-test.yml:128", "how": "secret"}]` |  |
| DOCKERHUB_USERNAME | Docker Hub registry username used by CI image pulls and pushes. | yes | uptime-kuma | builds, tests, release | .github/workflows/auto-test.yml:112, .github/workflows/build-docker-base.yml:29, .github/workflows/release-3.yml:251 | no |  | `[{"where": "ci", "at": ".github/workflows/auto-test.yml:112", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-docker-base.yml:29", "how": "secret"}]` |  |
| DOCKERHUB_TOKEN | Docker Hub access token used by CI docker/login-action. | yes | uptime-kuma | builds, tests, release | .github/workflows/auto-test.yml:113, .github/workflows/build-docker-base.yml:30, .github/workflows/release-3.yml:252 | no |  | `[{"where": "ci", "at": ".github/workflows/auto-test.yml:113", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-docker-base.yml:30", "how": "secret"}]` |  |
| GHCR_USERNAME | GitHub Container Registry username for CI Docker image publishing. | yes | uptime-kuma | builds, release | .github/workflows/build-docker-base.yml:36, .github/workflows/release-3.yml:258, .github/workflows/release-nightly.yml:41 | no |  | `[{"where": "ci", "at": ".github/workflows/build-docker-base.yml:36", "how": "secret"}]` |  |
| GHCR_TOKEN | GitHub Container Registry token for CI Docker image publishing. | yes | uptime-kuma | builds, release | .github/workflows/build-docker-base.yml:37, .github/workflows/release-3.yml:259, .github/workflows/release-nightly.yml:42 | no |  | `[{"where": "ci", "at": ".github/workflows/build-docker-base.yml:37", "how": "secret"}]` |  |
| GITHUB_TOKEN | GitHub Actions token used by repository automation, PR checks, and wiki sync. | yes | uptime-kuma | release | .github/workflows/ai-review.yml:49, .github/workflows/close-incorrect-issue.yml:31, extra/close-incorrect-issue.mjs:5 | no |  | `[{"where": "ci", "at": ".github/workflows/ai-review.yml:49", "how": "secret"}, {"where": "ci", "at": ".github/workflows/close-incorrect-issue.yml:31", "how": "secret"}]` |  |
| RELEASE_PAT | Personal access token used by release workflows to push tags, merge PRs, create releases, and update the wiki. | yes | uptime-kuma | release | .github/workflows/release-3.yml:60, .github/workflows/release.yml:56 | yes |  | `[{"where": "ci", "at": ".github/workflows/release-3.yml:60", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release.yml:56", "how": "secret"}]` |  |
| ATLASCLOUD_API_KEY | AtlasCloud LLM API key used by AI PR review, duplicate issue triage, and release changelog generation workflows. | yes | uptime-kuma | release | .github/workflows/ai-review.yml:132, .github/workflows/duplicate-issues.yml:34, .github/workflows/release-3.yml:149 | no |  | `[{"where": "ci", "at": ".github/workflows/ai-review.yml:132", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release-3.yml:149", "how": "secret"}]` |  |
| DRY_RUN | Runs release automation scripts in dry-run mode without publishing when set to true. | no | uptime-kuma | release | extra/release/lib.mjs:12 | no |  |  |  |
| RELEASE_DRY_RUN | Legacy dry-run flag for release scripts when set to 1. | no | uptime-kuma | release | extra/release/lib.mjs:12 | no |  |  |  |
| RELEASE_VERSION | Target stable release version string for release scripts. | no | uptime-kuma | release | extra/release/lib.mjs:19, extra/release/upload-artifacts.mjs:3 | no |  |  |  |
| RELEASE_BETA_VERSION | Target beta release version string for beta release scripts. | no | uptime-kuma | release | extra/release/lib.mjs:19, extra/release/upload-artifacts-beta.mjs:3 | no |  |  |  |
| RELEASE_IS_BETA | Marks a release workflow execution as a beta release when set to true. | no | uptime-kuma | release | extra/release/lib.mjs:27 | no |  |  |  |
| RELEASE_PREVIOUS_VERSION | Previous release tag used as the diff baseline for changelog generation. | no | uptime-kuma | release | extra/release/create-release.mjs:5, extra/release/prepare-release.mjs:30 | no |  |  |  |
| RELEASE_GITHUB_TOKEN | GitHub API token for uploading release dist artifacts. | yes | uptime-kuma | release | extra/release/upload-artifacts.mjs:4, extra/release/upload-artifacts-beta.mjs:4 | no |  |  |  |
| WIKI_TOKEN | Git token used to update the Uptime Kuma GitHub wiki after a release. | yes | uptime-kuma | release | extra/release/update-wiki.mjs:96, .github/workflows/release-3.yml:296 | no |  | `[{"where": "ci", "at": ".github/workflows/release-3.yml:296", "how": "secret"}]` |  |
| WIKI_REMOTE | Custom git remote URL for wiki updates during release. | no | uptime-kuma | release | extra/release/update-wiki.mjs:92 | no |  |  |  |
| MERGE_SHA | Merge commit SHA passed between release workflow jobs. | no | uptime-kuma | release | extra/release/lib.mjs:61, .github/workflows/release-3.yml:162 | no |  | `[{"where": "ci", "at": ".github/workflows/release-3.yml:162", "how": "reference"}]` |  |
| PR_NUMBER | Release pull request number merged by extra/release/merge-pr.mjs. | no | uptime-kuma | release | extra/release/merge-pr.mjs:34 | no |  |  |  |
| UPTIME_KUMA_GH_REPO | GitHub repository slug override used by extra/checkout-pr.mjs. | no | uptime-kuma | prepares | extra/checkout-pr.mjs:4 | no |  |  |  |
| UPTIME_KUMA_DEMO_HOST | SSH hostname for deploying the Uptime Kuma demo server. | no | uptime-kuma | release | extra/deploy-demo-server.js:16 | no |  |  |  |
| UPTIME_KUMA_DEMO_PORT | SSH port for deploying the Uptime Kuma demo server. | no | uptime-kuma | release | extra/deploy-demo-server.js:17 | no |  |  |  |
| UPTIME_KUMA_DEMO_USERNAME | SSH username for deploying the Uptime Kuma demo server. | no | uptime-kuma | release | extra/deploy-demo-server.js:18 | no |  |  |  |
| UPTIME_KUMA_DEMO_PRIVATE_KEY_PATH | Filesystem path to SSH private key used by extra/deploy-demo-server.js. | no | uptime-kuma | release | extra/deploy-demo-server.js:19 | no |  |  |  |
| UPTIME_KUMA_DEMO_CWD | Remote working directory on the demo server. | no | uptime-kuma | release | extra/deploy-demo-server.js:22 | no |  |  |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| uptime-kuma | Web application | form | aria-label="Login Form" | Interactive operator login with username, password, and optional TOTP 2FA using the first admin created on /setup. | src/components/Login.vue:4 | server/routers/better-auth-router.ts:37 | `{"from": "registration", "env": [], "at": "src/pages/Setup.vue:122"}` | Operator web sign-in and dashboard hydration, Monitor creation and startup, API key creation, Status page creation and incident publishing, Notification channel configuration and test delivery, Maintenance window scheduling and execution, Cloudflare Tunnel configuration and startup, Application settings update and database shrink |
| uptime-kuma | Web application | form | aria-label="Login Form" | Operator form login using an administrator account seeded automatically at startup from UK_INITIAL_ADMIN_* environment variables. | src/components/Login.vue:4 | server/routers/better-auth-router.ts:37 | `{"from": "seed", "env": ["UK_INITIAL_ADMIN_USERNAME", "UK_INITIAL_ADMIN_PASSWORD"], "at": "server/initial-admin.ts:11"}` | Operator web sign-in and dashboard hydration, Monitor creation and startup |
| uptime-kuma | Web application | form | aria-label="Login Form" | E2E Playwright test administrator account ('admin') created during setup-process.once.js and reused by test/e2e/util-test.js. | src/components/Login.vue:4 | server/routers/better-auth-router.ts:37 | `{"from": "fixture", "env": [], "at": "test/e2e/specs/setup-process.once.js:26", "user": "admin"}` | tests of uptime-kuma, Operator web sign-in and dashboard hydration |
| uptime-kuma |  | api key | openAPIRouter.get("/api/info", requireApiKey | Bearer API key authentication required for /api/info, /api/monitors, and /mcp once API and MCP is enabled in settings. | server/routers/api-router.js:204 | server/auth.ts:231 | `{"from": "none", "env": [], "at": "server/socket-handlers/api-key-socket-handler.js:31"}` | Authenticated OpenAPI REST and MCP tool queries |
| uptime-kuma |  | basic | "/metrics", | HTTP Basic Auth (username/password, or API key as password once apiKeysEnabled is true) protecting GET /metrics when prometheusApiEnabled is on. | server/server.js:330 | server/auth.ts:182 | `{"from": "seed", "env": ["UK_INITIAL_ADMIN_USERNAME", "UK_INITIAL_ADMIN_PASSWORD"], "at": "server/initial-admin.ts:11"}` | Prometheus metrics scraping |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Top-level .github/ and test/ folders are not owned by runtime map nodes | .github/ holds CI/CD workflows, PR/issue templates, and AI review prompts; test/ holds Node backend/frontend unit tests, Playwright E2E specs, manual test configs, and compressed SQLite migration fixtures. |
| 108 secondary notification providers under server/notification-providers/ are grouped under Webhook and notification endpoints rather than individual external nodes | Uptime Kuma ships 114 pluggable notification adapters; SMTP, Discord, Slack, Telegram, Pagerduty, and Pushover are modelled explicitly while the remaining adapters (SMS gateways, chat platforms, Pushbullet, Gotify, Ntfy, Apprise, Web Push, Opsgenie, Teams, Brevo, Resend, SendGrid, etc.) are represented by the grouped node. |
| Individual monitor target protocols (PostgreSQL, MongoDB, Redis, MSSQL, Oracle, RabbitMQ, Kafka, MQTT, SNMP, RADIUS, SFTP, gRPC, SIP, Steam, DNS, ICMP, TCP, HTTP) are grouped under Monitored endpoints and services | They are arbitrary user-defined monitoring targets rather than operational dependencies required to run Uptime Kuma itself, except Docker, Globalping API, and Remote Playwright browser which have dedicated integrations or configuration entities. |

### Of the graph

| what | class |
| --- | --- |
| 68 Socket.io event listeners across server/server.js and server/socket-handlers/ are summarized by 18 representative socket_event entries rather than listing every CRUD/query event individually | large_surface_not_enumerated |
| 105 backend tests under test/backend-test/, 6 frontend unit tests under test/frontend-test/, and 22 Playwright E2E specs under test/e2e/specs/ are grouped by runner in entry_points.test rather than individually enumerated | large_surface_not_enumerated |
| 114 notification providers under server/notification-providers/ are represented in externals and external_calls by the primary registry-matched services (SMTP, Discord, Slack, Telegram, Pagerduty, Pushover, Opsgenie, SendGrid, Resend, generic Webhook, Web Push) | large_surface_not_enumerated |
| Better Auth dynamically registers sub-routes under /api/auth/* (sign-in/username, sign-out, get-session, change-password, two-factor/*, api-key/*) at runtime via toNodeHandler(auth()) | framework_routing |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| uptime-kuma | Non-lifecycle root npm scripts are omitted from commands | package.json declares lint, lint:js, lint:js-prod, lint-fix:js, lint:style, lint-fix:style, lint:prod, fmt, audit, coverage:report, coverage, playwright-codegen, playwright-show-report, build-docker-builder-go, build-docker-pr-test, upload-artifacts, upload-artifacts-beta, mark-as-nightly, reset-password, remove-2fa, simple-dns-server, simple-mqtt-server, simple-mongo, simple-postgres, simple-mariadb, release-final, release-beta, release-nightly, git-remove-tag, start-pr-test, deploy-demo-server, reset-migrate-aggregate-table-state, generate-changelog, and create-release. | other_kind |
| uptime-kuma | Inline dummy passwords appear in local helper scripts and test fixtures | package.json:55-56 pass inline default database passwords in simple-postgres and simple-mariadb Docker helper scripts; test/e2e/specs/setup-process.once.js:27-28 and test/e2e/util-test.js:29 contain an E2E fixture test password; test/test-radius.dockerfile:10,13 sets a test RADIUS shared secret and password. No secret values are copied here. | secret_in_source |
| uptime-kuma | Tracked private key test/manual-test-radius-tls/certs/redis.key was not opened | Per hard security rules, .key files are never opened or read. | not_established |
| uptime-kuma | Port for vite-preview-dist is not declared in project files | package.json:38 runs vite preview --host without --port and vite.config.mjs only configures server.port (3000), not preview.port. | port_not_declared |
| docker-latest-warning | extra/docker-latest-warning has no test suite | Contains only a Docker warning script and Dockerfile. | no_tests |
| docker-latest-warning | extra/docker-latest-warning is not started directly | Only builds a Docker overlay image injecting a static warning script. | not_started |
| docker-latest-warning | No debug configuration for extra/docker-latest-warning | Static Docker overlay script with no server runtime. | no_debug |
| docker-latest-warning | Release push script multi-build-and-push omitted | extra/docker-latest-warning/package.json:6 is a multi-arch image push command. | other_kind |
| kuma-pr | extra/kuma-pr has no test suite | Small CLI helper package without test scripts or test files. | no_tests |
| kuma-pr | extra/kuma-pr is a one-shot CLI tool, not a started service | Declares only bin.kuma-pr (extra/kuma-pr/index.mjs) to spawn a PR test container. | not_started |
| kuma-pr | No debug configuration for extra/kuma-pr | No launch config or inspect script declared. | no_debug |
| extra/push-examples/javascript-fetch | JavaScript push example has no tests | Minimal standalone push example script. | no_tests |
| extra/push-examples/javascript-fetch | No debug configuration for extra/push-examples/javascript-fetch | Minimal example script without debug configuration. | no_debug |
| extra/push-examples/typescript-fetch | TypeScript push example has no tests | Minimal standalone push example script. | no_tests |
| extra/push-examples/typescript-fetch | No debug configuration for extra/push-examples/typescript-fetch | Minimal example script without debug configuration. | no_debug |
| extra/uptime-kuma-push | Go push agent has no test files | Contains only uptime-kuma-push.go, build.js, package.json, and Dockerfile. | no_tests |
| extra/uptime-kuma-push | No debug configuration for extra/uptime-kuma-push | No delve or IDE debug configuration declared. | no_debug |
| extra/uptime-kuma-push | Release push script build-docker omitted | extra/uptime-kuma-push/package.json:3 pushes multi-arch Docker images to Docker Hub. | other_kind |
