# qbitwebui (`qbitwebui`)

Written by `python tests/references/case_pages.py` from the references in `examples/qbitwebui/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/mkbula/qbitwebui |
| commit | a45d1d4ba7e2e4098e3197dd2fb843c9913842ef |
| licence | MIT |
| why | Modern multi-instance qBittorrent web client combining a Bun + Hono + SQLite backend, a React 19 / Vite desktop and mobile SPA, a VitePress documentation site, and a companion Go network diagnostics agent (net-agent). |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 69 |
| flows | 30 |
| flow steps | 185 |
| modules | 2 |
| entry points | 100 |
| routes joined to callers | 67 |
| external calls | 35 |
| stores | 20 |
| declared commands | 25 |
| proposed commands | 3 |
| environment variables | 14 |
| of which secret | 2 |
| logins | 3 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qbitwebui | altro |  |  |  | Multi-instance qBittorrent web client combining a React/Vite SPA, a Bun/Hono API server with SQLite, a companion Go network diagnostics agent, and a VitePress documentation site. | . | `[{"at": "package.json:2", "has": "\"name\": \"qbitwebui\""}, {"at": "README.md:4", "has": "qBittorrent instances"}]` |  |  |  |  |  |  |
| Web app | applicazione |  | qbitwebui | Browser | Desktop and mobile single-page React application built with Vite and Tailwind CSS that manages qBittorrent instances, torrents, indexers, RSS, files, cross-seeding, and network diagnostics. | index.html, public, src/main.tsx, src/App.tsx, src/index.css, src/api, src/components, src/contexts, src/hooks, src/mobile, src/themes, src/types, src/utils | `[{"at": "index.html:7", "has": "<title>qbitwebui</title>"}, {"at": "src/main.tsx:6", "has": "createRoot("}]` |  |  |  |  |  |  |
| Server | servizio o API |  | qbitwebui |  | Bun and Hono backend providing authentication, instance management, qBittorrent and net-agent proxying, Prowlarr search, file browsing, cross-seeding, transfer statistics, and production SPA hosting. | src/server | `[{"at": "src/server/index.ts:23", "has": "const app = new Hono()"}, {"at": "src/server/index.ts:55", "has": "Number(process.env.PORT) \|\| 3000"}]` |  |  |  |  |  |  |
| Database | database |  | qbitwebui | SQLite | Embedded SQLite WAL database storing users, sessions, encrypted qBittorrent instances, Prowlarr integrations, cross-seed configuration and history, and transfer stats. | src/server/db/index.ts | `[{"at": "src/server/db/index.ts:11", "has": "export const db = new Database(dbPath)"}]` |  |  |  |  |  |  |
| Network agent | servizio o API |  | qbitwebui |  | Standalone Go companion HTTP daemon deployed alongside qBittorrent to run IP checks, Ookla speedtests, DNS inspection, network interface listing, and allowlisted network commands. | net-agent | `[{"at": "net-agent/go.mod:1", "has": "module github.com/mac-torreon/qbitwebui/net-agent"}, {"at": "net-agent/main.go:56", "has": "net-agent listening"}]` |  |  |  |  |  |  |
| Documentation site | applicazione |  | qbitwebui | Browser, Github Pages | VitePress documentation site with getting-started, configuration, feature, Docker, and network agent guides. | docs | `[{"at": "docs/.vitepress/config.ts:4", "has": "title: 'qbitwebui'"}]` |  |  |  |  |  |  |
| Test suite | altro |  | qbitwebui |  | Vitest unit tests covering frontend API wrappers, hooks, themes, utilities, and server helpers with a mocked bun:sqlite module. | __tests__, vitest.config.ts | `[{"at": "vitest.config.ts:19", "has": "include: ['__tests__/**/*.{test,spec}.{ts,tsx}']"}]` |  |  |  |  |  |  |
| Build and containers | altro |  | qbitwebui |  | Bun package configuration, TypeScript project references, Vite bundler and dev proxy settings, linting rules, and production multi-stage Dockerfile. | Dockerfile, .dockerignore, package.json, bun.lock, vite.config.ts, tsconfig.json, tsconfig.app.json, tsconfig.node.json, tsconfig.server.json, eslint.config.js, .npmrc, .prettierrc | `[{"at": "Dockerfile:1", "has": "FROM oven/bun:alpine AS builder"}, {"at": "vite.config.ts:6", "has": "export default defineConfig"}]` |  |  |  |  |  |  |
| Repository automation | altro |  | qbitwebui |  | GitHub Actions workflows for CI tests, multi-arch Docker image publishing, and documentation deployment, plus issue templates and funding metadata. | .github | `[{"at": ".github/workflows/tests.yml:1", "has": "name: CI"}]` |  |  |  |  |  |  |
| Sign In | schermata |  | Web app | Browser | Authentication screen offering username/password sign-in and optional self-registration depending on server configuration. | src/components/AuthForm.tsx | `[{"at": "src/components/AuthForm.tsx:9", "has": "export function AuthForm"}, {"at": "src/components/AuthForm.tsx:105", "has": "Sign In"}]` |  |  |  |  |  |  |
| Instances | schermata |  | Web app | Browser | Main desktop dashboard showing configured qBittorrent instances, live speeds, instance CRUD and connection tests, account password change, qBittorrent preferences modal, themes, release update badge, and the Tools tab. | src/components/InstanceManager.tsx, src/components/Header.tsx, src/components/ThemeSwitcher.tsx, src/components/ThemeManager.tsx, src/components/SettingsPanel.tsx, src/components/settings | `[{"at": "src/components/InstanceManager.tsx:93", "has": "export function InstanceManager"}, {"at": "src/components/InstanceManager.tsx:639", "has": "Instances"}]` |  |  |  |  |  |  |
| Torrent workspace | schermata |  | Web app | Browser | Active instance torrent table with filtering, saved views, column customization, context actions, add-torrent modal, category/tag manager, details inspector, and global speed status bar. | src/components/Layout.tsx, src/components/TorrentList.tsx, src/components/TorrentRow.tsx, src/components/TorrentDetailsPanel.tsx, src/components/FilterBar.tsx, src/components/ContextMenu.tsx, src/components/StatusBar.tsx, src/components/AddTorrentModal.tsx, src/components/CategoryTagManager.tsx, src/components/ViewSelector.tsx, src/components/DateSettingsPopup.tsx, src/components/RatioThresholdPopup.tsx, src/components/columns.ts | `[{"at": "src/components/TorrentList.tsx:322", "has": "useTorrents("}, {"at": "src/components/AddTorrentModal.tsx:107", "has": "Add Torrent"}]` |  |  |  |  |  |  |
| Indexer Search | schermata |  | Web app | Browser | Tool screen for managing Prowlarr integrations, searching indexers by query and category, and grabbing releases directly into a qBittorrent instance. | src/components/SearchPanel.tsx | `[{"at": "src/components/SearchPanel.tsx:126", "has": "search(selectedIntegration.id"}, {"at": "src/components/SearchPanel.tsx:228", "has": "await grabRelease("}]` |  |  |  |  |  |  |
| File Browser | schermata |  | Web app | Browser | Tool screen browsing the server's configured downloads directory to download files or folder archives and move, copy, rename, or delete items when writable. | src/components/FileBrowser.tsx | `[{"at": "src/components/FileBrowser.tsx:38", "has": "listFiles(pickerPath)"}, {"at": "src/components/FileBrowser.tsx:529", "has": "getDownloadUrl("}]` |  |  |  |  |  |  |
| Orphan Manager | schermata |  | Web app | Browser | Tool screen scanning all user instances for missing-file or unregistered-tracker torrents and deleting selected orphans. | src/components/OrphanManager.tsx | `[{"at": "src/components/OrphanManager.tsx:100", "has": "Orphan Manager"}, {"at": "src/components/OrphanManager.tsx:36", "has": "/api/tools/orphans/scan"}]` |  |  |  |  |  |  |
| RSS Manager | schermata |  | Web app | Browser | Tool screen managing qBittorrent RSS feeds, folders, articles, and automatic download rules. | src/components/RSSManager.tsx | `[{"at": "src/components/RSSManager.tsx:4", "has": "useRSSManager"}, {"at": "src/components/InstanceManager.tsx:487", "has": "RSS Manager"}]` |  |  |  |  |  |  |
| Log Viewer | schermata |  | Web app | Browser | Tool screen displaying and filtering qBittorrent application logs and peer logs for a selected instance. | src/components/LogViewer.tsx | `[{"at": "src/components/LogViewer.tsx:123", "has": "Log Viewer"}, {"at": "src/components/LogViewer.tsx:41", "has": "getLog("}]` |  |  |  |  |  |  |
| Cross-Seed | schermata |  | Web app | Browser | Tool screen configuring per-instance cross-seeding schedules, Prowlarr indexers, blocklists, manual scan runs, cache clearing, and live worker logs. | src/components/CrossSeedManager.tsx | `[{"at": "src/components/CrossSeedManager.tsx:84", "has": "Cross-Seed"}, {"at": "src/components/CrossSeedManager.tsx:405", "has": "handleScan(false)"}]` |  |  |  |  |  |  |
| Transfer Statistics | schermata |  | Web app | Browser | Tool screen presenting uploaded and downloaded totals across rolling time windows and all-time qBittorrent totals. | src/components/Statistics.tsx | `[{"at": "src/components/Statistics.tsx:17", "has": "Transfer Statistics"}, {"at": "src/components/Statistics.tsx:7", "has": "useStats()"}]` |  |  |  |  |  |  |
| Network Diagnostics | schermata |  | Web app | Browser | Tool screen querying the companion network agent for public IP, Ookla speedtests, DNS resolvers, network interfaces, and allowlisted command output. | src/components/NetworkTools.tsx | `[{"at": "src/components/NetworkTools.tsx:216", "has": "Network Diagnostics"}, {"at": "src/components/NetworkTools.tsx:136", "has": "runSpeedtest("}]` |  |  |  |  |  |  |
| Mobile web app | schermata |  | Web app | Browser | Lazy-loaded responsive mobile interface rendered on viewports narrower than 768px covering multi-instance torrents, details, themes, and all eight tools. | src/mobile | `[{"at": "src/App.tsx:24", "has": "window.innerWidth < 768"}, {"at": "src/mobile/MobileApp.tsx:112", "has": "export function MobileApp"}]` |  |  |  |  |  |  |
| Frontend API client | funzionalità |  | Web app |  | Browser-side fetch wrappers, TanStack Query hooks, React contexts, color themes, formatting utilities, and reusable UI controls shared by desktop and mobile views. | src/api, src/hooks, src/contexts, src/themes, src/types, src/utils, src/components/ui | `[{"at": "src/api/qbittorrent.ts:9", "has": "/api/instances/${instanceId}/qbt/v2"}, {"at": "src/hooks/useUpdateCheck.ts:21", "has": "export function useUpdateCheck"}]` |  |  |  |  |  |  |
| Browser preferences | entità |  | Web app | Browser | User interface state persisted in browser localStorage: active and custom themes, saved torrent views, column layout, pagination size, ratio threshold, date format, path history, and mobile compact mode. | src/contexts/ThemeProvider.tsx, src/contexts/PaginationProvider.tsx, src/hooks/usePathHistory.ts, src/utils/customViews.ts, src/utils/dateSettings.ts, src/utils/ratioThresholds.ts, store:localStorage/qbitwebui-theme, store:localStorage/qbitwebui-custom-themes, store:localStorage/autoSelectSingleInstance, store:localStorage/showQuickSettings, store:localStorage/detailsPanelHeight, store:localStorage/sortKey, store:localStorage/sortAsc, store:localStorage/visibleColumns, store:localStorage/columnOrder, store:localStorage/columnWidths, store:localStorage/torrentsPerPage, store:localStorage/qbit-path-history, store:localStorage/mobileCompactMode, store:localStorage/customViews, store:localStorage/hideAddedTime, store:localStorage/ratioThreshold | `[{"at": "src/contexts/ThemeProvider.tsx:5", "has": "qbitwebui-theme"}, {"at": "src/utils/customViews.ts:6", "has": "customViews"}]` |  |  |  |  |  |  |
| HTTP entrypoint and static host | servizio o API |  | Server |  | Hono root server mounting all API routers, configuring dev CORS, exposing feature flags on /api/config, serving ./dist in production, and launching background timers. | src/server/index.ts | `[{"at": "src/server/index.ts:33", "has": "app.get('/api/config'"}, {"at": "src/server/index.ts:51", "has": "serveStatic({ root: './dist' })"}]` | GET /api/config, GET /*, GET * |  |  |  |  |  |
| Auth middleware and crypto | autenticazione |  | Server |  | Session cookie authentication middleware, bcrypt hashing, AES-256-GCM encryption for stored credentials, login rate limiting, SSRF URL checks, TLS fetch helper, and in-memory log buffer. | src/server/middleware/auth.ts, src/server/utils/crypto.ts, src/server/utils/rateLimit.ts, src/server/utils/url.ts, src/server/utils/fetch.ts, src/server/utils/logger.ts | `[{"at": "src/server/middleware/auth.ts:16", "has": "export const authMiddleware"}, {"at": "src/server/utils/crypto.ts:45", "has": "createCipheriv('aes-256-gcm'"}]` |  |  |  |  |  |  |
| Auth routes | servizio o API |  | Server |  | Endpoints for user signup, rate-limited sign-in, sign-out, current session lookup, and password rotation. | src/server/routes/auth.ts | `[{"at": "src/server/routes/auth.ts:29", "has": "auth.post('/register'"}, {"at": "src/server/routes/auth.ts:71", "has": "auth.post('/login'"}]` | POST /api/auth/register, POST /api/auth/login, POST /api/auth/logout, GET /api/auth/me, POST /api/auth/password |  |  |  |  |  |
| Instance routes | servizio o API |  | Server |  | Endpoints for managing per-user qBittorrent instances, polling aggregated instance stats with backoff, verifying qBittorrent connections, and probing net-agent health. | src/server/routes/instances.ts, src/server/utils/qbt.ts | `[{"at": "src/server/routes/instances.ts:47", "has": "instances.get('/'"}, {"at": "src/server/routes/instances.ts:175", "has": "instances.get('/stats'"}]` | GET /api/instances, GET /api/instances/stats, POST /api/instances, PUT /api/instances/:id, POST /api/instances/:id/test, POST /api/instances/test, POST /api/instances/test-agent, DELETE /api/instances/:id |  |  |  |  |  |
| qBittorrent and agent proxy | gateway |  | Server |  | Authenticated reverse proxy maintaining cached qBittorrent SID cookies per instance, forwarding qBittorrent Web API v2 traffic, and forwarding net-agent requests with X-QBT-SID. | src/server/routes/proxy.ts | `[{"at": "src/server/routes/proxy.ts:60", "has": "proxy.all('/:id/qbt/*'"}, {"at": "src/server/routes/proxy.ts:163", "has": "proxy.all('/:id/agent/*'"}]` | * /api/instances/:id/qbt/*, * /api/instances/:id/agent/* |  |  |  |  |  |
| Integration routes | servizio o API |  | Server |  | Endpoints for configuring Prowlarr integrations, testing API keys, querying indexers and categories, searching releases, and sending grabbed torrents to qBittorrent. | src/server/routes/integrations.ts | `[{"at": "src/server/routes/integrations.ts:167", "has": "integrations.get('/:id/search'"}, {"at": "src/server/routes/integrations.ts:202", "has": "integrations.post('/:id/grab'"}]` | GET /api/integrations, POST /api/integrations, DELETE /api/integrations/:id, POST /api/integrations/test, GET /api/integrations/:id/indexers, GET /api/integrations/:id/categories, GET /api/integrations/:id/search, POST /api/integrations/:id/grab |  |  |  |  |  |
| File browser routes | servizio o API |  | Server |  | Endpoints exposing directory browsing, single-file or tar-stream downloads, write-access checks, and file mutations confined to DOWNLOADS_PATH. | src/server/routes/files.ts | `[{"at": "src/server/routes/files.ts:33", "has": "files.get('/'"}, {"at": "src/server/routes/files.ts:101", "has": "files.get('/download'"}]` | GET /api/files, GET /api/files/download, GET /api/files/writable, POST /api/files/delete, POST /api/files/move, POST /api/files/copy, POST /api/files/rename |  |  |  |  |  |
| Orphan scan route | servizio o API |  | Server |  | Endpoint iterating across all user qBittorrent instances to detect torrents with missing files or unregistered trackers. | src/server/routes/tools.ts | `[{"at": "src/server/routes/tools.ts:47", "has": "tools.post('/orphans/scan'"}]` | POST /api/tools/orphans/scan |  |  |  |  |  |
| Cross-seed routes | servizio o API |  | Server |  | Endpoints controlling cross-seed per-instance configuration, Prowlarr Torznab indexer discovery, manual scan start/stop, status, log streaming, cache management, and decision history. | src/server/routes/crossSeed.ts | `[{"at": "src/server/routes/crossSeed.ts:57", "has": "crossSeed.get('/config/:instanceId'"}, {"at": "src/server/routes/crossSeed.ts:309", "has": "crossSeed.post('/scan/:instanceId'"}]` | GET /api/cross-seed/config/:instanceId, PUT /api/cross-seed/config/:instanceId, GET /api/cross-seed/indexers/:instanceId, POST /api/cross-seed/scan/:instanceId, POST /api/cross-seed/stop/:instanceId, GET /api/cross-seed/logs, GET /api/cross-seed/status, GET /api/cross-seed/status/:instanceId, POST /api/cross-seed/cache/:instanceId/clear, GET /api/cross-seed/cache/:instanceId/stats, GET /api/cross-seed/history/:instanceId, GET /api/cross-seed/history/:instanceId/:searcheeId/decisions |  |  |  |  |  |
| Stats routes | servizio o API |  | Server |  | Endpoints serving historical rolling-period upload/download deltas from SQLite and live all-time totals from qBittorrent. | src/server/routes/stats.ts | `[{"at": "src/server/routes/stats.ts:29", "has": "stats.get('/'"}, {"at": "src/server/routes/stats.ts:70", "has": "stats.get('/periods'"}]` | GET /api/stats, GET /api/stats/periods |  |  |  |  |  |
| Cross-seed scheduler and worker | lavoro a orario |  | Server |  | Per-instance timer scheduler and scan worker querying Prowlarr Torznab indexers, snatching and bencode-matching candidate torrents, creating optional hardlinks, caching .torrent files, and injecting matches into qBittorrent. | src/server/utils/crossSeedScheduler.ts, src/server/utils/crossSeedWorker.ts, src/server/utils/crossSeedMatcher.ts, src/server/utils/crossSeedCache.ts, src/server/utils/torznab.ts | `[{"at": "src/server/utils/crossSeedScheduler.ts:165", "has": "export function startScheduler"}, {"at": "src/server/utils/crossSeedWorker.ts:558", "has": "export async function runCrossSeedScan"}]` |  |  |  |  |  |  |
| Transfer stats recorder | lavoro a orario |  | Server |  | Background timer polling qBittorrent sync/maindata every 5 minutes to append transfer snapshots and pruning rows older than 365 days. | src/server/utils/statsRecorder.ts | `[{"at": "src/server/utils/statsRecorder.ts:37", "has": "export function startStatsRecorder"}, {"at": "src/server/utils/statsRecorder.ts:41", "has": "setInterval("}]` |  |  |  |  |  |  |
| Session cleanup job | lavoro a orario |  | Server |  | Hourly background timer purging expired session rows from SQLite. | src/server/db/index.ts::cleanupExpiredSessions | `[{"at": "src/server/db/index.ts:328", "has": "setInterval(cleanupExpiredSessions"}]` |  |  |  |  |  |  |
| Session cookie | entità |  | Server | Browser | HttpOnly Lax browser cookie named session holding a 64-character hex token valid for 7 days. | src/server/routes/auth.ts, src/server/middleware/auth.ts, store:cookies/session | `[{"at": "src/server/routes/auth.ts:96", "has": "setCookie(c, 'session'"}, {"at": "src/server/middleware/auth.ts:22", "has": "getCookie(c, 'session')"}]` |  |  |  |  |  |  |
| Encryption salt file | filesystem |  | Server |  | 32-byte PBKDF2 salt file on disk at SALT_PATH (default ./data/.salt) generated on first use and read to derive the AES-256-GCM key from ENCRYPTION_KEY. | src/server/utils/crypto.ts::getOrCreateSalt, store:files/salt | `[{"at": "src/server/utils/crypto.ts:5", "has": "process.env.SALT_PATH \|\| './data/.salt'"}, {"at": "src/server/utils/crypto.ts:31", "has": "writeFileSync(SALT_PATH, salt)"}]` |  |  |  |  |  |  |
| Cross-seed torrent files | filesystem |  | Server |  | Disk directories under DATA_PATH (default ./data) holding cached candidate .torrent files (cross-seed-cache/), dry-run outputs (cross-seeds/), and optional flexible-mode hardlinks (link_dir). | src/server/utils/crossSeedCache.ts, store:files/cross-seed-cache, store:files/cross-seeds, store:files/link-dir | `[{"at": "src/server/utils/crossSeedCache.ts:10", "has": "cross-seed-cache"}, {"at": "src/server/utils/crossSeedWorker.ts:76", "has": "await link(sourceFile.path, destPath)"}]` |  |  |  |  |  |  |
| Downloads directory | filesystem |  | Server |  | Host filesystem tree configured by DOWNLOADS_PATH and exposed for browsing, download, move, copy, rename, and delete. | src/server/routes/files.ts, store:files/downloads | `[{"at": "src/server/routes/files.ts:9", "has": "process.env.DOWNLOADS_PATH"}, {"at": "src/server/routes/files.ts:45", "has": "readdir(safePath)"}]` |  |  |  |  |  |  |
| SQLite database file | filesystem |  | Database |  | SQLite WAL database file on disk at DATABASE_PATH (default ./data/qbitwebui.db). | src/server/db/index.ts, store:files/qbitwebui.db | `[{"at": "src/server/db/index.ts:4", "has": "process.env.DATABASE_PATH \|\| './data/qbitwebui.db'"}]` |  |  |  |  |  |  |
| User | entità |  | Database | Database | Registered account with unique username and bcrypt password hash (plus auto-seeded guest or default admin rows depending on flags). | src/server/db/index.ts::User, store:sqlite/users | `[{"at": "src/server/db/index.ts:16", "has": "CREATE TABLE IF NOT EXISTS users"}]` |  |  |  |  |  |  |
| Session | entità |  | Database | Database | Active login session binding a random session token id to a user_id and expiration timestamp. | src/server/db/index.ts, store:sqlite/sessions | `[{"at": "src/server/db/index.ts:77", "has": "CREATE TABLE IF NOT EXISTS sessions"}]` |  |  |  |  |  |  |
| Instance | entità |  | Database | Database | User-owned qBittorrent server record with URL, optional AES-256-GCM encrypted credentials, skip_auth flag, and optional net-agent URL. | src/server/db/index.ts::Instance, store:sqlite/instances | `[{"at": "src/server/db/index.ts:25", "has": "CREATE TABLE IF NOT EXISTS instances"}]` |  |  |  |  |  |  |
| Integration | entità |  | Database | Database | User-owned Prowlarr server record with URL and AES-256-GCM encrypted API key. | src/server/db/index.ts::Integration, store:sqlite/integrations | `[{"at": "src/server/db/index.ts:85", "has": "CREATE TABLE IF NOT EXISTS integrations"}]` |  |  |  |  |  |  |
| Cross-seed configuration | entità |  | Database | Database | Per-instance cross-seeding schedule, matching mode, integration/indexer selection, blocklist, hardlink directory, and run timestamps. | src/server/db/index.ts::CrossSeedConfig, store:sqlite/cross_seed_config | `[{"at": "src/server/db/index.ts:98", "has": "CREATE TABLE IF NOT EXISTS cross_seed_config"}]` |  |  |  |  |  |  |
| Cross-seed history | entità |  | Database | Database | Searched source torrents, candidate match decisions, and per-indexer snooze/rate-limit states. | src/server/db/index.ts::CrossSeedSearchee, src/server/db/index.ts::CrossSeedDecision, src/server/db/index.ts::CrossSeedIndexer, store:sqlite/cross_seed_searchee, store:sqlite/cross_seed_decision, store:sqlite/cross_seed_indexer | `[{"at": "src/server/db/index.ts:134", "has": "CREATE TABLE IF NOT EXISTS cross_seed_searchee"}, {"at": "src/server/db/index.ts:151", "has": "CREATE TABLE IF NOT EXISTS cross_seed_decision"}]` |  |  |  |  |  |  |
| Transfer stat | entità |  | Database | Database | Time-series snapshot of cumulative uploaded and downloaded bytes per qBittorrent instance. | src/server/db/index.ts::TransferStats, store:sqlite/transfer_stats | `[{"at": "src/server/db/index.ts:181", "has": "CREATE TABLE IF NOT EXISTS transfer_stats"}]` |  |  |  |  |  |  |
| Agent HTTP API | servizio o API |  | Network agent |  | Go net/http diagnostic server validating X-QBT-SID against qBittorrent and executing IP, Ookla speedtest, DNS, interface, and allowlisted command diagnostics. | net-agent/main.go | `[{"at": "net-agent/main.go:48", "has": "http.HandleFunc(\"/health\""}, {"at": "net-agent/main.go:54", "has": "http.HandleFunc(\"/exec\""}]` | GET /health, GET /ip, GET /speedtest, GET /speedtest/servers, GET /dns, GET /interfaces, GET /exec |  |  |  |  |  |
| DNS resolver config | filesystem |  | Network agent |  | Container/host /etc/resolv.conf file read by net-agent to report configured DNS nameservers. | net-agent/main.go::handleDNS, store:files/resolv.conf | `[{"at": "net-agent/main.go:192", "has": "exec.Command(\"cat\", \"/etc/resolv.conf\")"}]` |  |  |  |  |  |  |
| Agent container image | altro |  | Network agent |  | Multi-stage Go/Alpine Dockerfile packaging net-agent alongside curl, wget, bind-tools, iproute2, iputils, traceroute, and the Ookla Speedtest CLI. | net-agent/Dockerfile, net-agent/go.mod, net-agent/README.md | `[{"at": "net-agent/Dockerfile:1", "has": "FROM golang:1.22-alpine AS builder"}]` |  |  |  |  |  |  |
| CI workflow | altro |  | Repository automation | Github Actions | GitHub Actions workflow running Bun install, ESLint, TypeScript/Vite build, Vitest unit tests, and Go compilation of net-agent. | .github/workflows/tests.yml | `[{"at": ".github/workflows/tests.yml:18", "has": "bun install --frozen-lockfile"}, {"at": ".github/workflows/tests.yml:32", "has": "go build -o /dev/null ."}]` |  |  |  |  |  |  |
| Docker publish workflow | altro |  | Repository automation | Github Actions | GitHub Actions workflow building and pushing multi-arch qbitwebui and qbitwebui-agent container images to ghcr.io on release tags. | .github/workflows/docker.yml | `[{"at": ".github/workflows/docker.yml:9", "has": "REGISTRY: ghcr.io"}, {"at": ".github/workflows/docker.yml:42", "has": "docker/build-push-action@v6"}]` |  |  |  |  |  |  |
| Docs publish workflow | altro |  | Repository automation | Github Actions | GitHub Actions workflow building the VitePress documentation site and publishing it to GitHub Pages. | .github/workflows/docs.yml | `[{"at": ".github/workflows/docs.yml:30", "has": "bun run docs:build"}, {"at": ".github/workflows/docs.yml:45", "has": "actions/deploy-pages@v4"}]` |  |  |  |  |  |  |
| Person | attore | external |  |  | End user signing into qbitwebui to monitor and control qBittorrent instances and tools from a desktop or mobile browser. |  | `[{"at": "src/components/AuthForm.tsx:215", "has": "Sign In"}]` |  | src/components/AuthForm.tsx:62, src/components/InstanceManager.tsx:93 |  |  |  |  |
| Developer | attore | external |  |  | Project maintainer pushing commits, tagging releases, and running local dev or test commands. |  | `[{"at": "README.md:87", "has": "bun run dev"}]` |  | README.md:86, .github/workflows/tests.yml:4 |  |  |  |  |
| Browser | dispositivo | external |  |  | Desktop or mobile web browser executing the React SPA, storing the HttpOnly session cookie and localStorage preferences, and viewing documentation. |  | `[{"at": "index.html:6", "has": "width=device-width"}]` |  | index.html:6, src/App.tsx:24, src/contexts/ThemeProvider.tsx:26 |  |  |  |  |
| SQLite | database | external |  |  | SQLite engine embedded in Bun hosting the qbitwebui.db database file in WAL mode. |  | `[{"at": "src/server/db/index.ts:1", "has": "import { Database } from 'bun:sqlite'"}]` |  | src/server/db/index.ts:1 | sqlite | provider | embedded relational database engine | in-process file access through bun:sqlite |
| qBittorrent | servizio o API | external |  |  | One or more user-configured qBittorrent WebUI servers whose torrents, RSS feeds, preferences, logs, and transfer counters are managed. |  | `[{"at": "src/server/utils/qbt.ts:35", "has": "/api/v2/auth/login"}, {"at": "src/server/routes/proxy.ts:78", "has": "${instance.url}/api${path}"}]` |  | src/server/utils/qbt.ts:35, src/server/routes/proxy.ts:78, net-agent/main.go:63 |  | piattaforma di integrazione | BitTorrent client managed by the application | HTTP Web API v2 calls with SID session cookie authentication |
| Prowlarr | servizio o API | external |  |  | User-configured Prowlarr server providing indexer metadata, interactive search, release downloads, and Torznab cross-seed queries. |  | `[{"at": "src/server/routes/integrations.ts:116", "has": "/api/v1/system/status"}, {"at": "src/server/utils/torznab.ts:174", "has": "${prowlarrUrl}/${indexer.id}/api"}]` |  | src/server/routes/integrations.ts:116, src/server/utils/torznab.ts:44, src/server/utils/torznab.ts:174 |  | piattaforma di integrazione | torrent indexer manager for interactive search and cross-seeding | REST API v1 and Torznab XML HTTP calls authenticated by API key |
| IPinfo | servizio o API | external |  |  | IP geolocation API queried by net-agent to display the external IP, ASN, and location of qBittorrent's network namespace. |  | `[{"at": "net-agent/main.go:142", "has": "https://ipinfo.io/json"}]` |  | net-agent/main.go:142 | ipinfo | provider | external IP and geolocation lookup | HTTP GET call from net-agent to ipinfo.io/json |
| Ookla Speedtest | servizio o API | external |  |  | Ookla Speedtest CLI downloaded from install.speedtest.net and executed by net-agent to list servers and run bandwidth tests. |  | `[{"at": "net-agent/Dockerfile:27", "has": "install.speedtest.net"}, {"at": "net-agent/main.go:162", "has": "exec.Command(\"speedtest\""}]` |  | net-agent/Dockerfile:27, net-agent/main.go:162, net-agent/main.go:177 |  | provider | network bandwidth testing and CLI binary distribution | tarball download during image build and speedtest CLI execution at runtime |
| GitHub | servizio o API | external |  |  | GitHub REST API queried by the desktop header to check for newer qbitwebui releases and display release notes. |  | `[{"at": "src/hooks/useUpdateCheck.ts:25", "has": "https://api.github.com/repos/mkbula/qbitwebui/releases/latest"}]` |  | src/hooks/useUpdateCheck.ts:25 | github | provider | latest release metadata for update checks | browser HTTP GET to api.github.com releases endpoint |
| Google Fonts | servizio o API | external |  |  | Google Fonts stylesheet CDN loaded by src/index.css. |  | `[{"at": "src/index.css:1", "has": "https://fonts.googleapis.com/css2"}]` |  | src/index.css:1 |  | provider | web font stylesheets for JetBrains Mono and Outfit | CSS @import fetched by the browser |
| Github Actions | servizio o API | external |  |  | Managed CI/CD runner executing tests, multi-arch Docker builds, and VitePress deployment. |  | `[{"at": ".github/workflows/tests.yml:11", "has": "runs-on: ubuntu-latest"}]` |  | .github/workflows/tests.yml, .github/workflows/docker.yml, .github/workflows/docs.yml | github.actions | provider | CI, container build, and documentation deployment runner | workflow files triggered by git pushes, pull requests, and tags |
| GitHub Container Registry | servizio o API | external |  |  | ghcr.io registry receiving multi-platform qbitwebui and qbitwebui-agent Docker images on release tags. |  | `[{"at": ".github/workflows/docker.yml:9", "has": "REGISTRY: ghcr.io"}]` |  | .github/workflows/docker.yml:9, .github/workflows/docker.yml:45 |  | provider | container registry for published qbitwebui and net-agent images | Docker Buildx push to ghcr.io |
| Github Pages | servizio o API | external |  |  | Static site host serving the built VitePress documentation at /qbitwebui/. |  | `[{"at": ".github/workflows/docs.yml:40", "has": "name: github-pages"}]` |  | .github/workflows/docs.yml:40, .github/workflows/docs.yml:45 | github.pages | provider | static hosting for the VitePress documentation site | artifact upload and deployment from Github Actions |
| Docker Hub | altro | external |  |  | Default container registry providing oven/bun:alpine, golang:1.22-alpine, and alpine:3.19 base images. |  | `[{"at": "Dockerfile:1", "has": "FROM oven/bun:alpine"}, {"at": "net-agent/Dockerfile:9", "has": "FROM alpine:3.19"}]` |  | Dockerfile:1, net-agent/Dockerfile:1, net-agent/Dockerfile:9 | docker-hub | provider | source of base container images | image pull at container build time |
| npm | altro | external |  |  | Package registry resolved in bun.lock and downloaded during bun install. |  | `[{"at": "Dockerfile:4", "has": "bun install --frozen-lockfile"}]` |  | Dockerfile:4, .github/workflows/tests.yml:18, bun.lock | npm | provider | source of JavaScript and TypeScript packages | package installation via bun install |

## 4. Flows

### User registration

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Person, Sign In, Frontend API client, Auth routes, Auth middleware and crypto, User, Session, Session cookie |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign In | Create Account form submission |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | new user row inserted |
| state change | Session | new session row created |
| state change | Session cookie | session cookie stored in browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Person | Sign In | username and password submission in register mode | attiva | src/components/AuthForm.tsx:25 | async function handleSubmit |
| 2 | Sign In | Frontend API client | registration credentials | chiama | src/components/AuthForm.tsx:36 | await register(username, password) |
| 3 | Frontend API client | Auth routes | POST /api/auth/register JSON payload | chiama | src/api/auth.ts:7 | fetch('/api/auth/register' |
| 4 | User | Auth routes | existing username check | legge | src/server/routes/auth.ts:44 | SELECT id FROM users WHERE username = ? |
| 5 | Auth routes | Auth middleware and crypto | plaintext password for bcrypt hashing and session ID generation | chiama | src/server/routes/auth.ts:49 | hashPassword(password) |
| 6 | Auth routes | User | new username and password_hash row | scrive | src/server/routes/auth.ts:50 | INSERT INTO users (username, password_hash) |
| 7 | Auth routes | Session | new 7-day session record | scrive | src/server/routes/auth.ts:54 | INSERT INTO sessions (id, user_id, expires_at) |
| 8 | Auth routes | Session cookie | HttpOnly Lax session cookie | scrive | src/server/routes/auth.ts:60 | setCookie(c, 'session' |

### User sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Person, Sign In, Frontend API client, Auth routes, Auth middleware and crypto, User, Session, Session cookie |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign In | Sign In form submission |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Session | session inserted in SQLite |
| state change | Session cookie | session cookie issued to browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Person | Sign In | username and password submission | attiva | src/components/AuthForm.tsx:25 | async function handleSubmit |
| 2 | Sign In | Frontend API client | sign-in credentials | chiama | src/components/AuthForm.tsx:36 | await login(username, password) |
| 3 | Frontend API client | Auth routes | POST /api/auth/login JSON payload | chiama | src/api/auth.ts:21 | fetch('/api/auth/login' |
| 4 | Auth routes | Auth middleware and crypto | client IP rate-limit check | chiama | src/server/routes/auth.ts:73 | checkRateLimit( |
| 5 | User | Auth routes | stored user record and password_hash | legge | src/server/routes/auth.ts:82 | SELECT id, username, password_hash FROM users |
| 6 | Auth routes | Auth middleware and crypto | password verification against bcrypt hash | chiama | src/server/routes/auth.ts:85 | verifyPassword(password, user.password_hash) |
| 7 | Auth routes | Session | new session token and expiry | scrive | src/server/routes/auth.ts:94 | INSERT INTO sessions (id, user_id, expires_at) |
| 8 | Auth routes | Session cookie | HttpOnly Lax session cookie | scrive | src/server/routes/auth.ts:96 | setCookie(c, 'session' |

### User sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Person, Instances, Mobile web app, Frontend API client, Auth routes, Session cookie, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Instances | Logout button in desktop header menu |
| controllo dell'interfaccia | Mobile web app | Logout button in mobile interface |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Session | session deleted from SQLite |
| state change | Session cookie | session cookie deleted from browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Person | Instances | click on Logout in desktop user menu | attiva | src/components/Header.tsx:163 | Logout |
| 2 | Instances | Frontend API client | sign-out call | chiama | src/components/InstanceManager.tsx:352 | await logout() |
| 3 | Person | Mobile web app | tap on Logout in mobile menu | attiva | src/mobile/MobileApp.tsx:227 | Logout |
| 4 | Mobile web app | Frontend API client | sign-out call | chiama | src/mobile/MobileApp.tsx:179 | await logout() |
| 5 | Frontend API client | Auth routes | POST /api/auth/logout with session cookie | chiama | src/api/auth.ts:35 | fetch('/api/auth/logout' |
| 6 | Session cookie | Auth routes | current session id | legge | src/server/routes/auth.ts:108 | getCookie(c, 'session') |
| 7 | Auth routes | Session | deletion of session row | scrive | src/server/routes/auth.ts:110 | DELETE FROM sessions WHERE id = ? |
| 8 | Auth routes | Session cookie | cookie expiry clearing session | scrive | src/server/routes/auth.ts:112 | deleteCookie(c, 'session' |

### Password change

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Person, Instances, Frontend API client, Auth routes, Auth middleware and crypto, User, Session, Session cookie |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Instances | Change Password modal form submission |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | password_hash updated |
| state change | Session | other sessions invalidated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Person | Instances | current and new password in Change Password modal | attiva | src/components/InstanceManager.tsx:367 | handlePasswordChange |
| 2 | Instances | Frontend API client | current and new password | chiama | src/components/InstanceManager.tsx:380 | changePassword( |
| 3 | Frontend API client | Auth routes | POST /api/auth/password JSON payload | chiama | src/api/auth.ts:50 | fetch('/api/auth/password' |
| 4 | User | Auth routes | current user password_hash | legge | src/server/routes/auth.ts:130 | SELECT id, username, password_hash FROM users WHERE id = ? |
| 5 | Auth routes | Auth middleware and crypto | current password check and new password hashing | chiama | src/server/routes/auth.ts:132 | verifyPassword(body.currentPassword |
| 6 | Auth routes | User | updated bcrypt password_hash | scrive | src/server/routes/auth.ts:137 | UPDATE users SET password_hash = ? WHERE id = ? |
| 7 | Session cookie | Auth routes | current session id to preserve | legge | src/server/routes/auth.ts:139 | getCookie(c, 'session') |
| 8 | Auth routes | Session | revocation of all other sessions for this user | scrive | src/server/routes/auth.ts:141 | DELETE FROM sessions WHERE user_id = ? AND id != ? |

### Session authentication check

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | Web app, HTTP entrypoint and static host, Frontend API client, Auth routes, Auth middleware and crypto, Session cookie, Session, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Web app | SPA bootstrap effect in App.tsx |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Auth routes | authenticated user JSON or 401 |
| shown value | Web app | routes user to Sign In, Instances, Torrent workspace, or Mobile web app |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web app | HTTP entrypoint and static host | GET /api/config feature flags check on startup | chiama | src/App.tsx:95 | fetch('/api/config') |
| 2 | Web app | Frontend API client | current session lookup when auth is enabled | chiama | src/App.tsx:104 | getMe() |
| 3 | Frontend API client | Auth routes | GET /api/auth/me with session cookie | chiama | src/api/auth.ts:42 | fetch('/api/auth/me' |
| 4 | Auth routes | Auth middleware and crypto | request passed through authMiddleware | chiama | src/server/routes/auth.ts:116 | auth.get('/me', authMiddleware |
| 5 | Session cookie | Auth middleware and crypto | session token | legge | src/server/middleware/auth.ts:22 | getCookie(c, 'session') |
| 6 | Session | Auth middleware and crypto | session user_id and expires_at | legge | src/server/middleware/auth.ts:29 | SELECT user_id, expires_at FROM sessions WHERE id = ? |
| 7 | Auth middleware and crypto | Session | deletion of expired session row if past expiry | scrive | src/server/middleware/auth.ts:34 | DELETE FROM sessions WHERE id = ? |
| 8 | User | Auth middleware and crypto | id and username of session owner | legge | src/server/middleware/auth.ts:39 | SELECT id, username FROM users WHERE id = ? |

### Instance setup and connection check

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Person, Instances, Frontend API client, Instance routes, Auth middleware and crypto, Encryption salt file, Instance, qBittorrent, Agent HTTP API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Instances | Add/Edit/Delete Instance and Test Connection buttons |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Instance | qBittorrent instance persisted or removed |
| shown value | Instances | updated instance cards and connection test status |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Person | Instances | instance URL, credentials, agent settings, or test click | attiva | src/components/InstanceManager.tsx:186 | async function handleSubmit |
| 2 | Instances | Frontend API client | create, update, or delete instance call | chiama | src/components/InstanceManager.tsx:198 | await createInstance(submitData) |
| 3 | Frontend API client | Instance routes | POST/PUT/DELETE /api/instances request | chiama | src/api/instances.ts:41 | fetch('/api/instances' |
| 4 | Instances | Instance routes | POST /api/instances/test, /:id/test, or /test-agent | chiama | src/components/InstanceManager.tsx:242 | fetch('/api/instances/test' |
| 5 | Instance routes | Auth middleware and crypto | URL validation and AES-256-GCM encryption of qbt_password | chiama | src/server/routes/instances.ts:211 | encrypt(body.qbt_password) |
| 6 | Encryption salt file | Auth middleware and crypto | PBKDF2 salt for encryption key derivation | legge | src/server/utils/crypto.ts:27 | readFileSync(SALT_PATH) |
| 7 | Instance routes | Instance | inserted, updated, or deleted instance record | scrive | src/server/routes/instances.ts:215 | INSERT INTO instances |
| 8 | Instance routes | qBittorrent | POST /api/v2/auth/login and GET /api/v2/app/version test | chiama | src/server/utils/qbt.ts:80 | /api/v2/auth/login |
| 9 | Instance routes | Agent HTTP API | GET /health probe on port 9876 or custom agent URL | chiama | src/server/routes/instances.ts:397 | ${targetUrl}/health |

### Instance dashboard stats polling

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Instances, Instance routes, Instance, qBittorrent |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Instances | 2-second setInterval polling in InstanceManager.tsx |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Instances | live speed sparklines and torrent state counts per instance |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Instances | Instance routes | 2-second polling GET /api/instances/stats | chiama | src/components/InstanceManager.tsx:158 | fetch('/api/instances/stats' |
| 2 | Instance | Instance routes | all instances owned by signed-in user | legge | src/server/routes/instances.ts:178 | SELECT * FROM instances WHERE user_id = ? |
| 3 | Instance routes | qBittorrent | parallel requests to /torrents/info, /transfer/info, and /sync/maindata | chiama | src/server/routes/instances.ts:130 | /api/v2/torrents/info |
| 4 | Instance routes | Instances | aggregated counts, speeds, free disk space, and online status | trasferisce | src/server/routes/instances.ts:182 | return c.json(stats) |

### Torrent listing and control

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Person, Torrent workspace, Frontend API client, qBittorrent and agent proxy, Instance, qBittorrent |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Torrent workspace | context menu, toolbar, category/tag manager, and alt-speed toggle |
| orario | Torrent workspace | TanStack Query polling of torrents and transfer info |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | qBittorrent | torrents started, stopped, rechecked, tagged, categorized, limited, or deleted |
| shown value | Torrent workspace | updated torrent table and transfer speeds |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Person | Torrent workspace | filter, start, stop, recheck, reannounce, tag, categorize, speed limit, or delete selection | attiva | src/components/TorrentList.tsx:334 | useStopTorrents() |
| 2 | Torrent workspace | Frontend API client | torrent query and action mutations | chiama | src/components/TorrentList.tsx:322 | useTorrents( |
| 3 | Frontend API client | qBittorrent and agent proxy | GET/POST /api/instances/:id/qbt/v2/* requests | chiama | src/api/qbittorrent.ts:13 | fetch(`${getBase(instanceId)}${endpoint}` |
| 4 | Instance | qBittorrent and agent proxy | target qBittorrent URL and encrypted credentials | legge | src/server/routes/proxy.ts:69 | SELECT * FROM instances WHERE id = ? AND user_id = ? |
| 5 | qBittorrent and agent proxy | qBittorrent | authenticated proxied Web API v2 requests with SID cookie | chiama | src/server/routes/proxy.ts:104 | fetchWithTls(targetUrl |
| 6 | Torrent workspace | Person | live torrent list and transfer status bar | trasferisce | src/components/StatusBar.tsx:107 | useTransferInfo() |

### Torrent addition and details inspection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Person, Torrent workspace, Frontend API client, qBittorrent and agent proxy, qBittorrent |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Torrent workspace | Add Torrent modal and TorrentDetailsPanel tabs |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | qBittorrent | torrent added or file priority/trackers modified |
| shown value | Torrent workspace | general, trackers, peers, files, and webseeds details |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Person | Torrent workspace | magnet URL or .torrent files, or torrent row selection for details | attiva | src/components/AddTorrentModal.tsx:31 | function handleSubmit |
| 2 | Torrent workspace | Frontend API client | addTorrent upload and properties/trackers/peers/files/webseeds queries | chiama | src/components/AddTorrentModal.tsx:36 | addMutation.mutate( |
| 3 | Torrent workspace | Frontend API client | detail tab queries and file priority or tracker mutations | chiama | src/components/TorrentDetailsPanel.tsx:162 | useTorrentProperties(hash) |
| 4 | Frontend API client | qBittorrent and agent proxy | POST /torrents/add and detail endpoints under /api/instances/:id/qbt/v2/* | chiama | src/api/qbittorrent.ts:147 | /torrents/add |
| 5 | qBittorrent and agent proxy | qBittorrent | multipart torrent upload and detail queries/updates | chiama | src/server/routes/proxy.ts:91 | c.req.formData() |

### qBittorrent preferences update

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Person, Instances, Frontend API client, qBittorrent and agent proxy, qBittorrent |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Instances | instance Settings modal |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | qBittorrent | qBittorrent WebUI/BitTorrent/Speed/Download preferences saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Person | Instances | opening SettingsPanel and editing qBittorrent preferences | attiva | src/components/SettingsPanel.tsx:126 | getPreferences(instance.id) |
| 2 | Instances | Frontend API client | getPreferences and setPreferences calls | chiama | src/components/SettingsPanel.tsx:153 | setPreferences(instance.id, changed) |
| 3 | Frontend API client | qBittorrent and agent proxy | GET /app/preferences and POST /app/setPreferences | chiama | src/api/qbittorrent.ts:377 | /app/setPreferences |
| 4 | qBittorrent and agent proxy | qBittorrent | forwarded preferences read and JSON update | chiama | src/server/routes/proxy.ts:104 | fetchWithTls(targetUrl |

### RSS feeds and auto-download rules

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Person, RSS Manager, Frontend API client, qBittorrent and agent proxy, qBittorrent |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | RSS Manager | RSS feeds and rules controls |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | qBittorrent | RSS feeds, folders, download rules, or grabbed torrents updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Person | RSS Manager | adding feeds/folders, refreshing feeds, editing rules, or grabbing articles | attiva | src/components/RSSManager.tsx:188 | rss.handleAddFeed |
| 2 | RSS Manager | Frontend API client | RSS feed, rule, and article operations via useRSSManager | chiama | src/hooks/useRSSManager.ts:198 | addRSSFeed( |
| 3 | Frontend API client | qBittorrent and agent proxy | GET/POST /api/instances/:id/qbt/v2/rss/* and /torrents/add | chiama | src/api/qbittorrent.ts:393 | fetch(`${getBase(instanceId)}${endpoint}` |
| 4 | qBittorrent and agent proxy | qBittorrent | proxied RSS feed and auto-download rule API calls | chiama | src/server/routes/proxy.ts:104 | fetchWithTls(targetUrl |

### Orphan torrent scan and deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Person, Orphan Manager, Orphan scan route, Instance, Frontend API client, qBittorrent and agent proxy, qBittorrent |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Orphan Manager | Scan and Delete Orphans buttons |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Orphan Manager | list of missingFiles and unregistered-tracker torrents |
| state change | qBittorrent | selected orphan torrents deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Person | Orphan Manager | click on Scan for Orphans or Delete selected | attiva | src/components/OrphanManager.tsx:36 | /api/tools/orphans/scan |
| 2 | Orphan Manager | Orphan scan route | POST /api/tools/orphans/scan | chiama | src/components/OrphanManager.tsx:36 | fetch('/api/tools/orphans/scan' |
| 3 | Instance | Orphan scan route | all user qBittorrent instances | legge | src/server/routes/tools.ts:49 | SELECT * FROM instances WHERE user_id = ? |
| 4 | Orphan scan route | qBittorrent | GET /torrents/info and /torrents/trackers per torrent | chiama | src/server/routes/tools.ts:91 | /torrents/trackers?hash= |
| 5 | Orphan Manager | Frontend API client | selected orphan torrent hashes to delete | chiama | src/components/OrphanManager.tsx:77 | deleteTorrents( |
| 6 | Frontend API client | qBittorrent and agent proxy | POST /api/instances/:id/qbt/v2/torrents/delete | chiama | src/api/qbittorrent.ts:97 | /torrents/delete |
| 7 | qBittorrent and agent proxy | qBittorrent | torrent deletion request | chiama | src/server/routes/proxy.ts:104 | fetchWithTls(targetUrl |

### Downloads file browsing and operations

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Person, File Browser, Frontend API client, File browser routes, Downloads directory |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | File Browser | directory browser and file action controls |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | File Browser | directory listing or downloaded file/tar archive |
| state change | Downloads directory | files or directories moved, copied, renamed, or deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Person | File Browser | directory navigation, download link click, or move/copy/rename/delete action | attiva | src/components/FileBrowser.tsx:246 | deleteFiles( |
| 2 | File Browser | Frontend API client | list, writability check, download URL, move, copy, rename, or delete calls | chiama | src/components/FileBrowser.tsx:263 | moveFiles(paths, destination) |
| 3 | Frontend API client | File browser routes | GET/POST /api/files/* requests | chiama | src/api/files.ts:9 | fetch(`/api/files?path= |
| 4 | Downloads directory | File browser routes | directory entries, file bytes, or tar-streamed folder contents | legge | src/server/routes/files.ts:45 | readdir(safePath) |
| 5 | File browser routes | Downloads directory | write-test probe, rm, rename, or recursive cp mutations | scrive | src/server/routes/files.ts:251 | rm(safePath, { recursive: true }) |

### Cross-seed setup and manual scan

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Person, Cross-Seed, Frontend API client, Cross-seed routes, Cross-seed configuration, Cross-seed scheduler and worker, Cross-seed torrent files, Cross-seed history, Prowlarr, qBittorrent |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Cross-Seed | Save, Scan, Stop, and Clear Cache buttons |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Cross-seed configuration | schedule and matching configuration updated |
| state change | Cross-seed history | searchees and match decisions recorded |
| state change | qBittorrent | matched cross-seed torrents added (outside dry-run) |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Person | Cross-Seed | saving settings, starting or stopping a scan, or clearing cache | attiva | src/components/CrossSeedManager.tsx:385 | onClick={handleSave} |
| 2 | Cross-Seed | Frontend API client | config, indexers, scan, stop, cache, and log API calls via useCrossSeed | chiama | src/hooks/useCrossSeed.ts:161 | triggerScan(selectedInstance, force) |
| 3 | Frontend API client | Cross-seed routes | GET/PUT/POST /api/cross-seed/* requests | chiama | src/api/crossSeed.ts:119 | /api/cross-seed/scan/ |
| 4 | Cross-seed routes | Cross-seed configuration | persisted per-instance cross-seed settings | scrive | src/server/routes/crossSeed.ts:220 | UPDATE cross_seed_config SET |
| 5 | Cross-seed configuration | Cross-seed routes | current instance cross-seed settings | legge | src/server/routes/crossSeed.ts:65 | SELECT * FROM cross_seed_config WHERE instance_id = ? |
| 6 | Cross-seed routes | Cross-seed scheduler and worker | schedule update, manual scan trigger, abort signal, or cache clear | chiama | src/server/routes/crossSeed.ts:324 | triggerManualScan( |
| 7 | Cross-seed scheduler and worker | Prowlarr | Torznab indexer queries and .torrent snatches | chiama | src/server/utils/torznab.ts:186 | fetchWithTls(url |
| 8 | Cross-seed scheduler and worker | Cross-seed torrent files | cached .torrent files, dry-run outputs, hardlinks, or cache cleanup | scrive | src/server/utils/crossSeedCache.ts:51 | writeFileSync(path, data) |
| 9 | Cross-seed scheduler and worker | Cross-seed history | searchee records, candidate match decisions, and indexer snooze status | scrive | src/server/utils/crossSeedWorker.ts:829 | INSERT INTO cross_seed_decision |
| 10 | Cross-seed scheduler and worker | qBittorrent | fetching completed torrents/files and injecting matched cross-seed torrents | chiama | src/server/utils/crossSeedWorker.ts:311 | /api/v2/torrents/add |

### Transfer statistics lookup

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Person, Transfer Statistics, Frontend API client, Stats routes, Instance, Transfer stat, qBittorrent |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Transfer Statistics | Transfer Statistics tool view |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Transfer Statistics | uploaded and downloaded totals per period and all-time |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Person | Transfer Statistics | opening Transfer Statistics and selecting an instance filter | attiva | src/components/Statistics.tsx:22 | setSelectedInstance |
| 2 | Transfer Statistics | Frontend API client | parallel period statistics queries via useStats | chiama | src/hooks/useStats.ts:52 | await getStats(p.value) |
| 3 | Frontend API client | Stats routes | GET /api/stats?period=... | chiama | src/api/stats.ts:11 | fetch(`/api/stats?period= |
| 4 | Instance | Stats routes | user qBittorrent instances | legge | src/server/routes/stats.ts:34 | SELECT * FROM instances WHERE user_id = ? |
| 5 | Transfer stat | Stats routes | oldest and latest snapshots for rolling time windows | legge | src/server/utils/statsRecorder.ts:68 | SELECT * FROM transfer_stats WHERE instance_id = ? |
| 6 | Stats routes | qBittorrent | live sync/maindata query for all-time totals | chiama | src/server/routes/stats.ts:40 | fetchInstanceTransferStats(instance) |

### qBittorrent log inspection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Person, Log Viewer, Frontend API client, qBittorrent and agent proxy, qBittorrent |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Log Viewer | Log Viewer filters and auto-refresh |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Log Viewer | filtered application and peer log entries |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Person | Log Viewer | selecting instance, severity filters, or Peer Log tab | attiva | src/components/LogViewer.tsx:41 | getLog(selectedInstance |
| 2 | Log Viewer | Frontend API client | getLog and getPeerLog polling calls | chiama | src/components/LogViewer.tsx:50 | getPeerLog(selectedInstance |
| 3 | Frontend API client | qBittorrent and agent proxy | GET /api/instances/:id/qbt/v2/log/main and /log/peers | chiama | src/api/qbittorrent.ts:484 | /log/main |
| 4 | qBittorrent and agent proxy | qBittorrent | proxied log retrieval requests | chiama | src/server/routes/proxy.ts:104 | fetchWithTls(targetUrl |

### Network diagnostics via agent

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | Person, Network Diagnostics, Frontend API client, qBittorrent and agent proxy, Instance, Agent HTTP API, qBittorrent, IPinfo, Ookla Speedtest, DNS resolver config |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Network Diagnostics | IP, Speedtest, DNS, Interfaces, and Exec controls |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Network Diagnostics | public IP, speedtest metrics, DNS servers, network interfaces, and command output |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Person | Network Diagnostics | triggering IP check, speedtest, DNS, interfaces, or shell command | attiva | src/components/NetworkTools.tsx:136 | runSpeedtest( |
| 2 | Network Diagnostics | Frontend API client | agent diagnostic requests | chiama | src/components/NetworkTools.tsx:125 | getIpInfo(selectedInstance.id) |
| 3 | Frontend API client | qBittorrent and agent proxy | GET /api/instances/:id/agent/* requests | chiama | src/api/netAgent.ts:49 | /api/instances/${instanceId}/agent${endpoint} |
| 4 | Instance | qBittorrent and agent proxy | agent_enabled flag, agent_url, and qBittorrent credentials | legge | src/server/routes/proxy.ts:172 | SELECT * FROM instances WHERE id = ? AND user_id = ? |
| 5 | qBittorrent and agent proxy | Agent HTTP API | proxied diagnostic request carrying X-QBT-SID header | chiama | src/server/routes/proxy.ts:195 | fetchWithTls(targetUrl |
| 6 | Agent HTTP API | qBittorrent | GET /api/v2/app/version with SID cookie to validate session | chiama | net-agent/main.go:121 | qbtURL+"/api/v2/app/version" |
| 7 | Agent HTTP API | IPinfo | GET https://ipinfo.io/json for public IP geolocation | chiama | net-agent/main.go:142 | https://ipinfo.io/json |
| 8 | Agent HTTP API | Ookla Speedtest | speedtest CLI server list and bandwidth measurement | chiama | net-agent/main.go:162 | exec.Command("speedtest" |
| 9 | DNS resolver config | Agent HTTP API | nameserver entries from /etc/resolv.conf | legge | net-agent/main.go:192 | exec.Command("cat", "/etc/resolv.conf") |

### Mobile torrent monitoring and tools

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Person, Mobile web app, Frontend API client, Instance routes, qBittorrent and agent proxy, Orphan scan route, qBittorrent |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Mobile web app | mobile torrent list, detail drawer, and tools tab |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Mobile web app | multi-instance mobile torrent view and tool results |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Person | Mobile web app | browsing torrents, toggling start/stop/alt-speed, or opening mobile tools | attiva | src/mobile/MobileApp.tsx:129 | handleMainTabChange |
| 2 | Mobile web app | Frontend API client | instance listing, torrent controls, and mobile tool API calls | chiama | src/mobile/MobileTorrentList.tsx:180 | api.getTorrents(instance.id) |
| 3 | Frontend API client | Instance routes | GET /api/instances | chiama | src/api/instances.ts:33 | fetch('/api/instances' |
| 4 | Frontend API client | qBittorrent and agent proxy | qBittorrent and net-agent proxy requests | chiama | src/api/qbittorrent.ts:13 | fetch(`${getBase(instanceId)}${endpoint}` |
| 5 | Mobile web app | Orphan scan route | POST /api/tools/orphans/scan from MobileOrphanManager | chiama | src/mobile/MobileOrphanManager.tsx:39 | /api/tools/orphans/scan |
| 6 | qBittorrent and agent proxy | qBittorrent | proxied torrent and transfer API calls | chiama | src/server/routes/proxy.ts:104 | fetchWithTls(targetUrl |

### Browser preferences and theme persistence

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Person, Instances, Torrent workspace, Mobile web app, Frontend API client, Browser preferences |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Instances | theme switcher, theme manager, and dashboard toggles |
| controllo dell'interfaccia | Torrent workspace | column resize/reorder, sort headers, custom views, and popups |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Browser preferences | preferences persisted across browser sessions in localStorage |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Person | Instances | theme switch, custom theme edit, or quick-settings toggle | attiva | src/components/ThemeManager.tsx:16 | addTheme, updateTheme, deleteTheme |
| 2 | Instances | Frontend API client | theme state updates | chiama | src/components/ThemeSwitcher.tsx:7 | useTheme() |
| 3 | Frontend API client | Browser preferences | theme ID, custom themes, pagination, custom views, ratio threshold, date format, and path history | scrive | src/contexts/ThemeProvider.tsx:53 | localStorage.setItem(STORAGE_KEY, id) |
| 4 | Browser preferences | Frontend API client | restored theme, custom views, pagination, and path history | legge | src/contexts/ThemeProvider.tsx:31 | localStorage.getItem(STORAGE_KEY) |
| 5 | Torrent workspace | Browser preferences | column visibility, order, widths, sort order, and details panel height | scrive | src/components/TorrentList.tsx:156 | localStorage.setItem('visibleColumns' |
| 6 | Browser preferences | Torrent workspace | restored table layout and sort preferences | legge | src/components/TorrentList.tsx:123 | localStorage.getItem('visibleColumns') |
| 7 | Mobile web app | Browser preferences | mobileCompactMode preference | scrive | src/mobile/MobileApp.tsx:160 | localStorage.setItem('mobileCompactMode' |
| 8 | Browser preferences | Mobile web app | restored mobileCompactMode preference | legge | src/mobile/MobileApp.tsx:123 | localStorage.getItem('mobileCompactMode') |

### Torrent file export

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Person, Torrent workspace, Frontend API client, qBittorrent and agent proxy, qBittorrent |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Torrent workspace | Export action in ContextMenu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Person | .torrent or torrents.zip downloaded in browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Person | Torrent workspace | click on Export .torrent in torrent context menu | attiva | src/components/ContextMenu.tsx:58 | useExportTorrents() |
| 2 | Torrent workspace | Frontend API client | selected torrent hashes and names | chiama | src/hooks/useTorrents.ts:224 | api.exportTorrents( |
| 3 | Frontend API client | qBittorrent and agent proxy | GET /api/instances/:id/qbt/v2/torrents/export?hash=... | chiama | src/api/qbittorrent.ts:331 | /torrents/export?hash= |
| 4 | qBittorrent and agent proxy | qBittorrent | proxied .torrent binary download | chiama | src/server/routes/proxy.ts:104 | fetchWithTls(targetUrl |
| 5 | Frontend API client | Person | single .torrent download or JSZip torrents.zip archive | trasferisce | src/api/qbittorrent.ts:357 | downloadBlob(zipBlob, 'torrents.zip') |

### Prowlarr indexer search and release grab

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Person, Indexer Search, Frontend API client, Integration routes, Auth middleware and crypto, Integration, Instance, Prowlarr, qBittorrent |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Indexer Search | Add Integration, Search, and Grab Release actions |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Integration | Prowlarr integration saved or deleted |
| state change | qBittorrent | grabbed release added to chosen qBittorrent instance |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Person | Indexer Search | adding Prowlarr server, running search query, or grabbing a release | attiva | src/components/SearchPanel.tsx:126 | search(selectedIntegration.id |
| 2 | Indexer Search | Frontend API client | integration CRUD, test, search, and grabRelease calls | chiama | src/components/SearchPanel.tsx:228 | await grabRelease( |
| 3 | Frontend API client | Integration routes | GET/POST/DELETE /api/integrations/* requests | chiama | src/api/integrations.ts:111 | /api/integrations/${integrationId}/search |
| 4 | Integration routes | Auth middleware and crypto | encryption and decryption of Prowlarr API key | chiama | src/server/routes/integrations.ts:62 | encrypt(body.api_key) |
| 5 | Integration routes | Integration | created or deleted Prowlarr integration row | scrive | src/server/routes/integrations.ts:66 | INSERT INTO integrations |
| 6 | Integration | Integration routes | Prowlarr URL and encrypted API key | legge | src/server/routes/integrations.ts:90 | SELECT * FROM integrations WHERE id = ? AND user_id = ? |
| 7 | Integration routes | Prowlarr | REST API v1 status, indexer, category, search, and release download calls | chiama | src/server/routes/integrations.ts:186 | /api/v1/search? |
| 8 | Instance | Integration routes | destination qBittorrent instance credentials | legge | src/server/routes/integrations.ts:232 | FROM instances WHERE id = ? AND user_id = ? |
| 9 | Integration routes | qBittorrent | POST /api/v2/torrents/add with magnet URL or downloaded .torrent blob | chiama | src/server/routes/integrations.ts:285 | /api/v2/torrents/add |

### Release update check

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Instances, Frontend API client, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Instances | Header mount invoking useUpdateCheck |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Instances | up-to-date icon or update-available release notes popover |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Instances | Frontend API client | version badge query via useUpdateCheck | chiama | src/components/Header.tsx:29 | useUpdateCheck() |
| 2 | Frontend API client | GitHub | GET /repos/mkbula/qbitwebui/releases/latest | chiama | src/hooks/useUpdateCheck.ts:25 | https://api.github.com/repos/mkbula/qbitwebui/releases/latest |
| 3 | GitHub | Instances | latest release tag, markdown notes, and release URL | trasferisce | src/components/Header.tsx:87 | Release notes |

### Web font loading

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Web app, Google Fonts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Web app | browser loading bundled CSS |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Web app | typography rendered with JetBrains Mono and Outfit |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web app | Google Fonts | JetBrains Mono and Outfit font stylesheets | usa | src/index.css:1 | https://fonts.googleapis.com/css2 |

### Server startup and background bootstrap

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Developer, HTTP entrypoint and static host, Database, SQLite database file, User, Cross-seed scheduler and worker, Transfer stats recorder, Session cleanup job |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | HTTP entrypoint and static host | Bun server startup |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | SQLite database file | tables and indexes ensured on disk |
| state change | HTTP entrypoint and static host | HTTP listener ready on PORT and background timers active |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | HTTP entrypoint and static host | bun run src/server/index.ts process launch | attiva | package.json:16 | bun run src/server/index.ts |
| 2 | HTTP entrypoint and static host | Database | schema initialization, WAL mode, and automatic migrations | chiama | src/server/index.ts:4 | from './db' |
| 3 | Database | SQLite database file | creation and DDL migration of qbitwebui.db | scrive | src/server/db/index.ts:11 | new Database(dbPath) |
| 4 | Database | User | optional guest user (DISABLE_AUTH) or seeded default admin (DISABLE_REGISTRATION) | scrive | src/server/db/index.ts:368 | INSERT INTO users (username, password_hash) |
| 5 | Database | Session cleanup job | hourly interval registration | attiva | src/server/db/index.ts:328 | setInterval(cleanupExpiredSessions |
| 6 | HTTP entrypoint and static host | Cross-seed scheduler and worker | startScheduler() call | attiva | src/server/index.ts:71 | startScheduler() |
| 7 | HTTP entrypoint and static host | Transfer stats recorder | startStatsRecorder() call | attiva | src/server/index.ts:72 | startStatsRecorder() |

### Scheduled cross-seed scan

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Cross-seed scheduler and worker, Cross-seed configuration, Instance, Integration, Cross-seed history, Cross-seed torrent files, Prowlarr, qBittorrent |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Cross-seed scheduler and worker | per-instance setTimeout and 1-minute missed-scan check interval |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Cross-seed history | searchee and decision history updated |
| state change | Cross-seed configuration | last_run and next_run updated |
| state change | qBittorrent | matched torrents injected and optionally rechecked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cross-seed configuration | Cross-seed scheduler and worker | enabled schedules and scan parameters | legge | src/server/utils/crossSeedScheduler.ts:124 | FROM cross_seed_config c |
| 2 | Instance | Cross-seed scheduler and worker | qBittorrent URL and encrypted credentials | legge | src/server/utils/crossSeedWorker.ts:602 | SELECT * FROM instances WHERE id = ? AND user_id = ? |
| 3 | Integration | Cross-seed scheduler and worker | Prowlarr URL and encrypted API key | legge | src/server/utils/crossSeedWorker.ts:592 | SELECT * FROM integrations WHERE id = ? AND user_id = ? |
| 4 | Cross-seed history | Cross-seed scheduler and worker | previously searched torrents, decisions, and snoozed indexers | legge | src/server/utils/crossSeedWorker.ts:640 | SELECT * FROM cross_seed_searchee WHERE instance_id = ? |
| 5 | Cross-seed scheduler and worker | qBittorrent | fetch completed torrents/files and add matched torrents | chiama | src/server/utils/crossSeedWorker.ts:626 | '/torrents/info' |
| 6 | Cross-seed scheduler and worker | Prowlarr | Torznab XML search and candidate .torrent snatch | chiama | src/server/utils/torznab.ts:266 | fetchWithTls(link |
| 7 | Cross-seed scheduler and worker | Cross-seed torrent files | cached .torrent files, dry-run outputs, and optional hardlinks | scrive | src/server/utils/crossSeedWorker.ts:821 | cacheTorrent( |
| 8 | Cross-seed scheduler and worker | Cross-seed history | new searchee rows, decisions, and rate-limit snoozes | scrive | src/server/utils/crossSeedWorker.ts:545 | INSERT INTO cross_seed_searchee |
| 9 | Cross-seed scheduler and worker | Cross-seed configuration | updated last_run and next_run timestamps | scrive | src/server/utils/crossSeedWorker.ts:946 | UPDATE cross_seed_config SET last_run = ? |

### Periodic transfer statistics recording

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Transfer stats recorder, Instance, qBittorrent, Transfer stat |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Transfer stats recorder | 5-minute setInterval in statsRecorder.ts |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Transfer stat | transfer bytes appended and stale records pruned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Instance | Transfer stats recorder | all configured qBittorrent instances | legge | src/server/utils/statsRecorder.ts:11 | SELECT * FROM instances |
| 2 | Transfer stats recorder | qBittorrent | GET /api/v2/sync/maindata?rid=0 all-time upload/download bytes | chiama | src/server/utils/statsRecorder.ts:17 | fetchInstanceTransferStats(instance) |
| 3 | Transfer stats recorder | Transfer stat | inserted transfer snapshot and deletion of rows older than 365 days | scrive | src/server/utils/statsRecorder.ts:20 | INSERT INTO transfer_stats |

### Expired session cleanup

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Session cleanup job, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Session cleanup job | hourly setInterval in src/server/db/index.ts |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Session | expired sessions removed from SQLite |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Session cleanup job | Session | deletion of sessions where expires_at < now | scrive | src/server/db/index.ts:324 | DELETE FROM sessions WHERE expires_at < ? |

### CI build and test run

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, CI workflow, npm, Build and containers, Test suite, Network agent |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI workflow | push or pull_request on master |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | CI workflow | pass/fail status for lint, build, Vitest suite, and Go agent build |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | push or pull request on master | attiva | .github/workflows/tests.yml:4 | branches: [master] |
| 2 | Github Actions | CI workflow | ci and agent jobs execution | attiva | .github/workflows/tests.yml:10 | ci: |
| 3 | CI workflow | npm | bun install --frozen-lockfile package downloads | usa | .github/workflows/tests.yml:18 | bun install --frozen-lockfile |
| 4 | CI workflow | Build and containers | bun run lint and bun run build verification | chiama | .github/workflows/tests.yml:20 | bun run build |
| 5 | CI workflow | Test suite | bun run test with CI=true | chiama | .github/workflows/tests.yml:21 | bun run test |
| 6 | CI workflow | Network agent | go build -o /dev/null . compilation check | chiama | .github/workflows/tests.yml:32 | go build -o /dev/null . |

### Container image publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, Docker publish workflow, Build and containers, Agent container image, Docker Hub, npm, Ookla Speedtest, GitHub Container Registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Docker publish workflow | v* tag push or workflow_dispatch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub Container Registry | updated container images published to ghcr.io |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | v* tag push or manual workflow dispatch | attiva | .github/workflows/docker.yml:5 | tags: ['v*'] |
| 2 | Github Actions | Docker publish workflow | build and agent multi-arch Docker Buildx jobs | attiva | .github/workflows/docker.yml:13 | build: |
| 3 | Docker publish workflow | Build and containers | root Dockerfile build for linux/amd64 and linux/arm64 | chiama | .github/workflows/docker.yml:44 | context: . |
| 4 | Build and containers | Docker Hub | oven/bun:alpine base image pull | usa | Dockerfile:1 | FROM oven/bun:alpine |
| 5 | Build and containers | npm | frozen lockfile package install during image build | usa | Dockerfile:4 | bun install --frozen-lockfile |
| 6 | Docker publish workflow | Agent container image | net-agent Dockerfile build for linux/amd64 and linux/arm64 | chiama | .github/workflows/docker.yml:81 | context: ./net-agent |
| 7 | Agent container image | Docker Hub | golang:1.22-alpine and alpine:3.19 base image pulls | usa | net-agent/Dockerfile:1 | FROM golang:1.22-alpine |
| 8 | Agent container image | Ookla Speedtest | ookla-speedtest-1.2.0 Linux binary tarball download | usa | net-agent/Dockerfile:27 | install.speedtest.net |
| 9 | Docker publish workflow | GitHub Container Registry | pushed multi-arch qbitwebui and qbitwebui-agent images | scrive | .github/workflows/docker.yml:45 | push: true |

### Documentation site publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, Docs publish workflow, npm, Documentation site, Github Pages |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Docs publish workflow | push to docs/** on master or workflow_dispatch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Github Pages | documentation site deployed to GitHub Pages |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | push touching docs/** on master or manual dispatch | attiva | .github/workflows/docs.yml:7 | 'docs/**' |
| 2 | Github Actions | Docs publish workflow | build and deploy jobs | attiva | .github/workflows/docs.yml:21 | build: |
| 3 | Docs publish workflow | npm | bun install --frozen-lockfile | usa | .github/workflows/docs.yml:28 | bun install --frozen-lockfile |
| 4 | Docs publish workflow | Documentation site | bun run docs:build generating docs/.vitepress/dist | chiama | .github/workflows/docs.yml:30 | bun run docs:build |
| 5 | Docs publish workflow | Github Pages | upload and deploy of built static documentation artifact | scrive | .github/workflows/docs.yml:45 | actions/deploy-pages@v4 |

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
| npm-package | . | package.json |
| go-module | net-agent | net-agent/go.mod |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | start | dev | build | test | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qbitwebui | web | . | bun | package.json | bun.lock | typescript, tsx, javascript, html, css, dockerfile, yaml, markdown | `[{"tool": "bun", "version": "1.3.2", "declared_in": "package.json"}, {"tool": "bun", "version": ">=1.3.2", "declared_in": "package.json"}, {"tool": "node", "version": "24", "declared_in": ".github/workflows/tests.yml"}]` | bun, bun:sqlite, hono, react, react-dom, typescript, vite, tailwindcss, tanstack-react-query, colord, jszip, lucide-react, react-colorful, tar-stream, vaul, xml2js, vitest, testing-library, jsdom, vitepress, eslint, prettier, concurrently, sqlite, docker, github-actions, github-pages | `{"command": "bun run src/server/index.ts", "declared_in": "package.json", "port": 3000}` | `{"command": "concurrently \"bun run dev:server\" \"vite\"", "declared_in": "package.json", "ports": [3000, 5173]}` | `{"command": "tsc -b && vite build", "declared_in": "package.json"}` | `{"command": "vitest run", "declared_in": "package.json", "runner": "vitest", "source": "project"}` | yes | Web client for several qBittorrent instances: a Bun and Hono server with SQLite, a React single-page app and the VitePress documentation. |
| github.com/mac-torreon/qbitwebui/net-agent | service | net-agent | go | net-agent/go.mod |  | go, dockerfile, markdown | `[{"tool": "go", "version": "1.22", "declared_in": "net-agent/go.mod"}, {"tool": "go", "version": "1.22", "declared_in": ".github/workflows/tests.yml"}, {"tool": "go", "version": "1.22", "declared_in": "net-agent/Dockerfile"}]` | go, net/http, docker, alpine, ookla-speedtest-cli, iproute2, iputils, bind-tools, curl, wget, traceroute | `{"command": "/usr/local/bin/net-agent", "declared_in": "net-agent/Dockerfile", "port": 9876}` |  | `{"command": "CGO_ENABLED=0 go build -ldflags=\"-s -w\" -o net-agent .", "declared_in": "net-agent/Dockerfile"}` |  | yes | Go HTTP agent that runs network diagnostics (public IP, speed test, DNS, interfaces) beside a qBittorrent instance. |

## 7. Edges between modules

| kind | from | to | at |
| --- | --- | --- | --- |
| http | qbitwebui | github.com/mac-torreon/qbitwebui/net-agent | src/server/routes/instances.ts:397, src/server/routes/proxy.ts:195 |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
| SQLite | database | src/server/db/index.ts:1, Dockerfile:17 | sqlite | src/server/db/index.ts::db, src/server/middleware/auth.ts::authMiddleware, src/server/routes/auth.ts, src/server/routes/instances.ts, src/server/routes/proxy.ts, src/server/routes/integrations.ts, src/server/routes/tools.ts, src/server/routes/crossSeed.ts, src/server/routes/stats.ts, src/server/utils/crossSeedScheduler.ts, src/server/utils/crossSeedWorker.ts, src/server/utils/statsRecorder.ts, src/server/utils/torznab.ts |  |
| qBittorrent | servizio o API | src/server/utils/qbt.ts:35, src/server/routes/proxy.ts:78, net-agent/main.go:31 |  | src/server/utils/qbt.ts::loginToQbt, src/server/utils/qbt.ts::testQbtConnection, src/server/utils/qbt.ts::testStoredQbtInstance, src/server/utils/qbt.ts::fetchInstanceTransferStats, src/server/routes/instances.ts::fetchInstanceStats, src/server/routes/proxy.ts:104, src/server/routes/integrations.ts:285, src/server/routes/tools.ts::qbtRequest, src/server/utils/crossSeedWorker.ts::qbtFetch, src/server/utils/crossSeedWorker.ts::qbtPost, src/server/utils/crossSeedWorker.ts::addTorrentToQbt, net-agent/main.go::detectSkipAuth, net-agent/main.go::validateSID |  |
| Prowlarr | servizio o API | src/server/routes/integrations.ts:52, src/server/utils/torznab.ts:44 |  | src/server/routes/integrations.ts:116, src/server/routes/integrations.ts::fetchProwlarrApi, src/server/routes/integrations.ts:186, src/server/routes/integrations.ts:266, src/server/utils/torznab.ts::getTorznabIndexers, src/server/utils/torznab.ts::searchTorznab, src/server/utils/torznab.ts::snatchOnce |  |
| IPinfo | servizio o API | net-agent/main.go:142 | ipinfo | net-agent/main.go::handleIP | https://ipinfo.io/json |
| Ookla Speedtest | servizio o API | net-agent/Dockerfile:27, net-agent/main.go:162 |  | net-agent/Dockerfile, net-agent/main.go::handleSpeedtest, net-agent/main.go::handleSpeedtestServers | https://install.speedtest.net/app/cli/ookla-speedtest-1.2.0-linux-${ARCH}.tgz |
| GitHub | servizio o API | src/hooks/useUpdateCheck.ts:25 | github | src/hooks/useUpdateCheck.ts::useUpdateCheck | https://api.github.com/repos/mkbula/qbitwebui/releases/latest |
| Google Fonts | servizio o API | src/index.css:1 |  | src/index.css | https://fonts.googleapis.com/css2 |
| Github Actions | servizio o API | .github/workflows/tests.yml, .github/workflows/docker.yml, .github/workflows/docs.yml | github.actions |  |  |
| GitHub Container Registry | servizio o API | .github/workflows/docker.yml:9 |  | .github/workflows/docker.yml | https://ghcr.io |
| Github Pages | servizio o API | .github/workflows/docs.yml:40 | github.pages | .github/workflows/docs.yml |  |
| Docker Hub | altro | Dockerfile:1, net-agent/Dockerfile:1, net-agent/Dockerfile:9 | docker-hub | Dockerfile, net-agent/Dockerfile |  |
| npm | altro | Dockerfile:4, .github/workflows/tests.yml:18, bun.lock | npm | Dockerfile, .github/workflows/tests.yml, .github/workflows/docs.yml |  |

## 9. Entry points

### route

| kind | module | method | path | handler | at | literal | prefix_at | middleware |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | qbitwebui | GET | /api/config | src/server/index.ts:33 | src/server/index.ts:33 |  |  |  |
| static files from ./dist when NODE_ENV=production | qbitwebui | GET | /* | src/server/index.ts:51 | src/server/index.ts:51 | serveStatic |  |  |
| SPA fallback to ./dist/index.html when NODE_ENV=production | qbitwebui | GET | * | src/server/index.ts:52 | src/server/index.ts:52 | serveStatic |  |  |
|  | qbitwebui | POST | /api/auth/register | src/server/routes/auth.ts:29 | src/server/routes/auth.ts:29 | /register | src/server/index.ts:41 |  |
|  | qbitwebui | POST | /api/auth/login | src/server/routes/auth.ts:71 | src/server/routes/auth.ts:71 | /login | src/server/index.ts:41 |  |
|  | qbitwebui | POST | /api/auth/logout | src/server/routes/auth.ts:107 | src/server/routes/auth.ts:107 | /logout | src/server/index.ts:41 |  |
|  | qbitwebui | GET | /api/auth/me | src/server/routes/auth.ts:116 | src/server/routes/auth.ts:116 | /me | src/server/index.ts:41 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | POST | /api/auth/password | src/server/routes/auth.ts:121 | src/server/routes/auth.ts:121 | /password | src/server/index.ts:41 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | GET | /api/instances | src/server/routes/instances.ts:47 | src/server/routes/instances.ts:47 | '/' | src/server/index.ts:42 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | GET | /api/instances/stats | src/server/routes/instances.ts:175 | src/server/routes/instances.ts:175 | /stats | src/server/index.ts:42 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | POST | /api/instances | src/server/routes/instances.ts:185 | src/server/routes/instances.ts:185 | '/' | src/server/index.ts:42 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | PUT | /api/instances/:id | src/server/routes/instances.ts:246 | src/server/routes/instances.ts:246 | /:id | src/server/index.ts:42 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | POST | /api/instances/:id/test | src/server/routes/instances.ts:318 | src/server/routes/instances.ts:318 | /:id/test | src/server/index.ts:42 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | POST | /api/instances/test | src/server/routes/instances.ts:339 | src/server/routes/instances.ts:339 | /test | src/server/index.ts:42 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | POST | /api/instances/test-agent | src/server/routes/instances.ts:370 | src/server/routes/instances.ts:370 | /test-agent | src/server/index.ts:42 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | DELETE | /api/instances/:id | src/server/routes/instances.ts:405 | src/server/routes/instances.ts:405 | /:id | src/server/index.ts:42 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | ALL | /api/instances/:id/qbt/* | src/server/routes/proxy.ts:60 | src/server/routes/proxy.ts:60 | /:id/qbt/* | src/server/index.ts:43 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | ALL | /api/instances/:id/agent/* | src/server/routes/proxy.ts:163 | src/server/routes/proxy.ts:163 | /:id/agent/* | src/server/index.ts:43 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | GET | /api/integrations | src/server/routes/integrations.ts:31 | src/server/routes/integrations.ts:31 | '/' | src/server/index.ts:44 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | POST | /api/integrations | src/server/routes/integrations.ts:39 | src/server/routes/integrations.ts:39 | '/' | src/server/index.ts:44 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | DELETE | /api/integrations/:id | src/server/routes/integrations.ts:94 | src/server/routes/integrations.ts:94 | /:id | src/server/index.ts:44 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | POST | /api/integrations/test | src/server/routes/integrations.ts:102 | src/server/routes/integrations.ts:102 | /test | src/server/index.ts:44 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | GET | /api/integrations/:id/indexers | src/server/routes/integrations.ts:143 | src/server/routes/integrations.ts:143 | /:id/indexers | src/server/index.ts:44 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | GET | /api/integrations/:id/categories | src/server/routes/integrations.ts:155 | src/server/routes/integrations.ts:155 | /:id/categories | src/server/index.ts:44 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | GET | /api/integrations/:id/search | src/server/routes/integrations.ts:167 | src/server/routes/integrations.ts:167 | /:id/search | src/server/index.ts:44 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | POST | /api/integrations/:id/grab | src/server/routes/integrations.ts:202 | src/server/routes/integrations.ts:202 | /:id/grab | src/server/index.ts:44 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | GET | /api/files | src/server/routes/files.ts:33 | src/server/routes/files.ts:33 | '/' | src/server/index.ts:45 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | GET | /api/files/download | src/server/routes/files.ts:101 | src/server/routes/files.ts:101 | /download | src/server/index.ts:45 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | GET | /api/files/writable | src/server/routes/files.ts:213 | src/server/routes/files.ts:213 | /writable | src/server/index.ts:45 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | POST | /api/files/delete | src/server/routes/files.ts:231 | src/server/routes/files.ts:231 | /delete | src/server/index.ts:45 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | POST | /api/files/move | src/server/routes/files.ts:262 | src/server/routes/files.ts:262 | /move | src/server/index.ts:45 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | POST | /api/files/copy | src/server/routes/files.ts:306 | src/server/routes/files.ts:306 | /copy | src/server/index.ts:45 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | POST | /api/files/rename | src/server/routes/files.ts:350 | src/server/routes/files.ts:350 | /rename | src/server/index.ts:45 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | POST | /api/tools/orphans/scan | src/server/routes/tools.ts:47 | src/server/routes/tools.ts:47 | /orphans/scan | src/server/index.ts:46 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | GET | /api/cross-seed/config/:instanceId | src/server/routes/crossSeed.ts:57 | src/server/routes/crossSeed.ts:57 | /config/:instanceId | src/server/index.ts:47 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | PUT | /api/cross-seed/config/:instanceId | src/server/routes/crossSeed.ts:176 | src/server/routes/crossSeed.ts:176 | /config/:instanceId | src/server/index.ts:47 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | GET | /api/cross-seed/indexers/:instanceId | src/server/routes/crossSeed.ts:271 | src/server/routes/crossSeed.ts:271 | /indexers/:instanceId | src/server/index.ts:47 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | POST | /api/cross-seed/scan/:instanceId | src/server/routes/crossSeed.ts:309 | src/server/routes/crossSeed.ts:309 | /scan/:instanceId | src/server/index.ts:47 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | POST | /api/cross-seed/stop/:instanceId | src/server/routes/crossSeed.ts:331 | src/server/routes/crossSeed.ts:331 | /stop/:instanceId | src/server/index.ts:47 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | GET | /api/cross-seed/logs | src/server/routes/crossSeed.ts:346 | src/server/routes/crossSeed.ts:346 | /logs | src/server/index.ts:47 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | GET | /api/cross-seed/status | src/server/routes/crossSeed.ts:352 | src/server/routes/crossSeed.ts:352 | /status | src/server/index.ts:47 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | GET | /api/cross-seed/status/:instanceId | src/server/routes/crossSeed.ts:358 | src/server/routes/crossSeed.ts:358 | /status/:instanceId | src/server/index.ts:47 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | POST | /api/cross-seed/cache/:instanceId/clear | src/server/routes/crossSeed.ts:379 | src/server/routes/crossSeed.ts:379 | /cache/:instanceId/clear | src/server/index.ts:47 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | GET | /api/cross-seed/cache/:instanceId/stats | src/server/routes/crossSeed.ts:392 | src/server/routes/crossSeed.ts:392 | /cache/:instanceId/stats | src/server/index.ts:47 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | GET | /api/cross-seed/history/:instanceId | src/server/routes/crossSeed.ts:405 | src/server/routes/crossSeed.ts:405 | /history/:instanceId | src/server/index.ts:47 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | GET | /api/cross-seed/history/:instanceId/:searcheeId/decisions | src/server/routes/crossSeed.ts:436 | src/server/routes/crossSeed.ts:436 | /history/:instanceId/:searcheeId/decisions | src/server/index.ts:47 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | GET | /api/stats | src/server/routes/stats.ts:29 | src/server/routes/stats.ts:29 | '/' | src/server/index.ts:48 | src/server/middleware/auth.ts::authMiddleware |
|  | qbitwebui | GET | /api/stats/periods | src/server/routes/stats.ts:70 | src/server/routes/stats.ts:70 | /periods | src/server/index.ts:48 | src/server/middleware/auth.ts::authMiddleware |
|  | github.com/mac-torreon/qbitwebui/net-agent | GET | /health | net-agent/main.go::handleHealth | net-agent/main.go:48 |  |  |  |
|  | github.com/mac-torreon/qbitwebui/net-agent | GET | /ip | net-agent/main.go::handleIP | net-agent/main.go:49 |  |  | net-agent/main.go::withAuth |
|  | github.com/mac-torreon/qbitwebui/net-agent | GET | /speedtest | net-agent/main.go::handleSpeedtest | net-agent/main.go:50 |  |  | net-agent/main.go::withAuth |
|  | github.com/mac-torreon/qbitwebui/net-agent | GET | /speedtest/servers | net-agent/main.go::handleSpeedtestServers | net-agent/main.go:51 |  |  | net-agent/main.go::withAuth |
|  | github.com/mac-torreon/qbitwebui/net-agent | GET | /dns | net-agent/main.go::handleDNS | net-agent/main.go:52 |  |  | net-agent/main.go::withAuth |
|  | github.com/mac-torreon/qbitwebui/net-agent | GET | /interfaces | net-agent/main.go::handleInterfaces | net-agent/main.go:53 |  |  | net-agent/main.go::withAuth |
|  | github.com/mac-torreon/qbitwebui/net-agent | GET | /exec | net-agent/main.go::handleExec | net-agent/main.go:54 |  |  | net-agent/main.go::withAuth |

### page

| module | template | rendered_by | title | route |
| --- | --- | --- | --- | --- |
| qbitwebui | index.html | src/App.tsx::App | qbitwebui | / |
| qbitwebui | src/components/AuthForm.tsx | src/components/AuthForm.tsx::AuthForm | Sign In / Register | / (unauthenticated) |
| qbitwebui | src/components/InstanceManager.tsx | src/components/InstanceManager.tsx::InstanceManager | Instances / Tools | /, #tools |
| qbitwebui | src/components/TorrentList.tsx | src/components/TorrentList.tsx::TorrentList | Torrent workspace | #instance/:id |
| qbitwebui | src/components/SearchPanel.tsx | src/components/SearchPanel.tsx::SearchPanel | Indexers | #tools/indexers |
| qbitwebui | src/components/FileBrowser.tsx | src/components/FileBrowser.tsx::FileBrowser | File Browser | #tools/files |
| qbitwebui | src/components/OrphanManager.tsx | src/components/OrphanManager.tsx::OrphanManager | Orphan Manager | #tools/orphans |
| qbitwebui | src/components/RSSManager.tsx | src/components/RSSManager.tsx::RSSManager | RSS Manager | #tools/rss |
| qbitwebui | src/components/LogViewer.tsx | src/components/LogViewer.tsx::LogViewer | Log Viewer | #tools/logs |
| qbitwebui | src/components/CrossSeedManager.tsx | src/components/CrossSeedManager.tsx::CrossSeedManager | Cross-Seed | #tools/cross-seed |
| qbitwebui | src/components/Statistics.tsx | src/components/Statistics.tsx::Statistics | Transfer Statistics | #tools/statistics |
| qbitwebui | src/components/NetworkTools.tsx | src/components/NetworkTools.tsx::NetworkTools | Network Diagnostics | #tools/network |
| qbitwebui | src/mobile/MobileApp.tsx | src/mobile/MobileApp.tsx::MobileApp | Mobile web app | / (<768px viewport), #tools/:tool |
| qbitwebui | docs/index.md |  | qbitwebui Documentation | /qbitwebui/ |

### main

| module | what | at | symbol |
| --- | --- | --- | --- |
| qbitwebui | Bun HTTP server entrypoint exporting port, fetch, and idleTimeout | src/server/index.ts:74 |  |
| qbitwebui | React SPA DOM root mount | src/main.tsx:6 |  |
| github.com/mac-torreon/qbitwebui/net-agent | Go HTTP diagnostic agent entrypoint | net-agent/main.go:22 | net-agent/main.go::main |

### scheduled

| module | at | symbol | schedule |
| --- | --- | --- | --- |
| qbitwebui | src/server/db/index.ts:328 | src/server/db/index.ts::cleanupExpiredSessions | every 60 minutes (setInterval) |
| qbitwebui | src/server/utils/rateLimit.ts:32 |  | every 60 seconds (setInterval pruning expired login rate-limit entries) |
| qbitwebui | src/server/utils/crossSeedScheduler.ts:169 | src/server/utils/crossSeedScheduler.ts::checkMissedScans | per-instance setTimeout plus 1-minute missed-scan check interval |
| qbitwebui | src/server/utils/statsRecorder.ts:41 | src/server/utils/statsRecorder.ts::recordStats | every 5 minutes (setInterval recording stats and pruning rows older than 365 days) |

### test

| module | at | runner |
| --- | --- | --- |
| qbitwebui | __tests__/api/auth.test.ts:8 | vitest |
| qbitwebui | __tests__/api/crossSeed.test.ts:17 | vitest |
| qbitwebui | __tests__/api/files.test.ts:15 | vitest |
| qbitwebui | __tests__/api/instances.test.ts:13 | vitest |
| qbitwebui | __tests__/api/integrations.test.ts:15 | vitest |
| qbitwebui | __tests__/api/qbittorrent.test.ts:40 | vitest |
| qbitwebui | __tests__/hooks/useInstance.test.tsx:8 | vitest |
| qbitwebui | __tests__/hooks/usePagination.test.tsx:7 | vitest |
| qbitwebui | __tests__/server/crossSeedCache.test.ts:21 | vitest |
| qbitwebui | __tests__/server/crossSeedMatcher.test.ts:41 | vitest |
| qbitwebui | __tests__/server/crossSeedScheduler.test.ts:34 | vitest |
| qbitwebui | __tests__/server/crossSeedWorker.test.ts:382 | vitest |
| qbitwebui | __tests__/server/fetch.test.ts:8 | vitest |
| qbitwebui | __tests__/server/logger.test.ts:4 | vitest |
| qbitwebui | __tests__/server/proxy.test.ts:4 | vitest |
| qbitwebui | __tests__/server/rateLimit.test.ts:4 | vitest |
| qbitwebui | __tests__/server/url.test.ts:4 | vitest |
| qbitwebui | __tests__/themes/themes.test.ts:4 | vitest |
| qbitwebui | __tests__/utils/fileTree.test.ts:10 | vitest |
| qbitwebui | __tests__/utils/format.test.ts:15 | vitest |
| qbitwebui | __tests__/utils/pagination.test.ts:4 | vitest |
| qbitwebui | __tests__/utils/ratioThresholds.test.ts:4 | vitest |
| qbitwebui | __tests__/utils/search.test.ts:4 | vitest |
| qbitwebui | __tests__/utils/speedLimits.test.ts:4 | vitest |

## 10. Routes and their callers

| module | method | path | caller | handler | used_by | note |
| --- | --- | --- | --- | --- | --- | --- |
| qbitwebui | GET | /api/config | src/App.tsx:95 | src/server/index.ts:33 |  |  |
| qbitwebui | GET | /api/config | src/components/AuthForm.tsx:14 | src/server/index.ts:33 |  |  |
| qbitwebui | GET | /api/config | src/components/InstanceManager.tsx:140 | src/server/index.ts:33 |  |  |
| qbitwebui | GET | /api/config | src/mobile/MobileTools.tsx:53 | src/server/index.ts:33 |  |  |
| qbitwebui | POST | /api/auth/register | src/api/auth.ts:7 | src/server/routes/auth.ts:29 | src/components/AuthForm.tsx:36 |  |
| qbitwebui | POST | /api/auth/login | src/api/auth.ts:21 | src/server/routes/auth.ts:71 | src/components/AuthForm.tsx:36 |  |
| qbitwebui | POST | /api/auth/logout | src/api/auth.ts:35 | src/server/routes/auth.ts:107 | src/components/InstanceManager.tsx:352, src/mobile/MobileApp.tsx:179 |  |
| qbitwebui | GET | /api/auth/me | src/api/auth.ts:42 | src/server/routes/auth.ts:116 | src/App.tsx:104 |  |
| qbitwebui | POST | /api/auth/password | src/api/auth.ts:50 | src/server/routes/auth.ts:121 | src/components/InstanceManager.tsx:380 |  |
| qbitwebui | GET | /api/instances | src/api/instances.ts:33 | src/server/routes/instances.ts:47 | src/App.tsx:72, src/App.tsx:82, src/App.tsx:124, src/components/InstanceManager.tsx:148, src/components/SearchPanel.tsx:78, src/mobile/MobileApp.tsx:167 |  |
| qbitwebui | GET | /api/instances/stats | src/components/InstanceManager.tsx:158 | src/server/routes/instances.ts:175 |  |  |
| qbitwebui | POST | /api/instances | src/api/instances.ts:41 | src/server/routes/instances.ts:185 | src/components/InstanceManager.tsx:198 |  |
| qbitwebui | PUT | /api/instances/:id | src/api/instances.ts:55 | src/server/routes/instances.ts:246 | src/components/InstanceManager.tsx:196 |  |
| qbitwebui | POST | /api/instances/:id/test | src/components/InstanceManager.tsx:237 | src/server/routes/instances.ts:318 |  |  |
| qbitwebui | POST | /api/instances/test | src/components/InstanceManager.tsx:242 | src/server/routes/instances.ts:339 |  |  |
| qbitwebui | POST | /api/instances/test-agent | src/components/InstanceManager.tsx:278 | src/server/routes/instances.ts:370 |  |  |
| qbitwebui | POST | /api/instances/test-agent | src/components/InstanceManager.tsx:304 | src/server/routes/instances.ts:370 |  |  |
| qbitwebui | DELETE | /api/instances/:id | src/api/instances.ts:69 | src/server/routes/instances.ts:405 | src/components/InstanceManager.tsx:223 |  |
| qbitwebui | GET | /api/instances/:id/qbt/* | src/api/qbittorrent.ts:13 | src/server/routes/proxy.ts:60 |  | covers 16 GET qBittorrent v2 endpoints (torrents, transfer, sync, categories, tags, properties, trackers, peers, files, webseeds, preferences, RSS, logs) |
| qbitwebui | POST | /api/instances/:id/qbt/* | src/api/qbittorrent.ts:32 | src/server/routes/proxy.ts:60 |  | covers 21 POST qBittorrent v2 torrent/category/tag/tracker/location/limit action endpoints |
| qbitwebui | POST | /api/instances/:id/qbt/* | src/api/qbittorrent.ts:147 | src/server/routes/proxy.ts:60 |  | POST /torrents/add multipart upload |
| qbitwebui | GET | /api/instances/:id/qbt/* | src/api/qbittorrent.ts:331 | src/server/routes/proxy.ts:60 |  | GET /torrents/export binary download |
| qbitwebui | GET | /api/instances/:id/qbt/* | src/api/qbittorrent.ts:361 | src/server/routes/proxy.ts:60 |  | GET /transfer/speedLimitsMode |
| qbitwebui | POST | /api/instances/:id/qbt/* | src/api/qbittorrent.ts:366 | src/server/routes/proxy.ts:60 |  | POST /transfer/toggleSpeedLimitsMode |
| qbitwebui | POST | /api/instances/:id/qbt/* | src/api/qbittorrent.ts:377 | src/server/routes/proxy.ts:60 |  | POST /app/setPreferences |
| qbitwebui | POST | /api/instances/:id/qbt/* | src/api/qbittorrent.ts:393 | src/server/routes/proxy.ts:60 |  | covers 9 POST /rss/* feed and rule mutation endpoints |
| qbitwebui | GET | /api/instances/:id/agent/* | src/api/netAgent.ts:49 | src/server/routes/proxy.ts:163 | src/components/NetworkTools.tsx:111, src/components/NetworkTools.tsx:125, src/components/NetworkTools.tsx:136, src/components/NetworkTools.tsx:147, src/components/NetworkTools.tsx:158, src/components/NetworkTools.tsx:171, src/mobile/MobileNetworkTools.tsx:104, src/mobile/MobileNetworkTools.tsx:122, src/mobile/MobileNetworkTools.tsx:133, src/mobile/MobileNetworkTools.tsx:144, src/mobile/MobileNetworkTools.tsx:155, src/mobile/MobileNetworkTools.tsx:168 |  |
| qbitwebui | GET | /api/instances/:id/agent/* | src/api/netAgent.ts:86 | src/server/routes/proxy.ts:163 | src/components/NetworkTools.tsx:100, src/mobile/MobileNetworkTools.tsx:92 |  |
| qbitwebui | GET | /api/integrations | src/api/integrations.ts:45 | src/server/routes/integrations.ts:31 | src/components/SearchPanel.tsx:78, src/hooks/useCrossSeed.ts:40, src/mobile/MobileSearchPanel.tsx:80 |  |
| qbitwebui | POST | /api/integrations | src/api/integrations.ts:51 | src/server/routes/integrations.ts:39 | src/components/SearchPanel.tsx:144, src/mobile/MobileSearchPanel.tsx:149 |  |
| qbitwebui | DELETE | /api/integrations/:id | src/api/integrations.ts:65 | src/server/routes/integrations.ts:94 | src/components/SearchPanel.tsx:163, src/mobile/MobileSearchPanel.tsx:182 |  |
| qbitwebui | POST | /api/integrations/test | src/api/integrations.ts:76 | src/server/routes/integrations.ts:102 | src/components/SearchPanel.tsx:179, src/mobile/MobileSearchPanel.tsx:166 |  |
| qbitwebui | GET | /api/integrations/:id/indexers | src/api/integrations.ts:90 | src/server/routes/integrations.ts:143 | src/components/SearchPanel.tsx:91, src/mobile/MobileSearchPanel.tsx:90 |  |
| qbitwebui | GET | /api/integrations/:id/categories | src/api/integrations.ts:96 | src/server/routes/integrations.ts:155 | src/components/SearchPanel.tsx:94, src/mobile/MobileSearchPanel.tsx:93 |  |
| qbitwebui | GET | /api/integrations/:id/search | src/api/integrations.ts:111 | src/server/routes/integrations.ts:167 | src/components/SearchPanel.tsx:126, src/mobile/MobileSearchPanel.tsx:131 |  |
| qbitwebui | POST | /api/integrations/:id/grab | src/api/integrations.ts:125 | src/server/routes/integrations.ts:202 | src/components/SearchPanel.tsx:228, src/mobile/MobileSearchPanel.tsx:207 |  |
| qbitwebui | GET | /api/files | src/api/files.ts:9 | src/server/routes/files.ts:33 | src/components/FileBrowser.tsx:38, src/components/FileBrowser.tsx:167, src/mobile/MobileFileBrowser.tsx:61, src/mobile/MobileFileBrowser.tsx:84 |  |
| qbitwebui | GET | /api/files/download | src/api/files.ts:20 | src/server/routes/files.ts:101 | src/components/FileBrowser.tsx:529, src/mobile/MobileFileBrowser.tsx:355 |  |
| qbitwebui | GET | /api/files/writable | src/api/files.ts:24 | src/server/routes/files.ts:213 | src/components/FileBrowser.tsx:159, src/mobile/MobileFileBrowser.tsx:54 |  |
| qbitwebui | POST | /api/files/delete | src/api/files.ts:31 | src/server/routes/files.ts:231 | src/components/FileBrowser.tsx:246, src/mobile/MobileFileBrowser.tsx:132 |  |
| qbitwebui | POST | /api/files/move | src/api/files.ts:44 | src/server/routes/files.ts:262 | src/components/FileBrowser.tsx:263, src/mobile/MobileFileBrowser.tsx:151 |  |
| qbitwebui | POST | /api/files/copy | src/api/files.ts:57 | src/server/routes/files.ts:306 | src/components/FileBrowser.tsx:264, src/mobile/MobileFileBrowser.tsx:152 |  |
| qbitwebui | POST | /api/files/rename | src/api/files.ts:70 | src/server/routes/files.ts:350 | src/components/FileBrowser.tsx:280, src/mobile/MobileFileBrowser.tsx:172 |  |
| qbitwebui | POST | /api/tools/orphans/scan | src/components/OrphanManager.tsx:36 | src/server/routes/tools.ts:47 |  |  |
| qbitwebui | POST | /api/tools/orphans/scan | src/mobile/MobileOrphanManager.tsx:39 | src/server/routes/tools.ts:47 |  |  |
| qbitwebui | GET | /api/cross-seed/config/:instanceId | src/api/crossSeed.ts:86 | src/server/routes/crossSeed.ts:57 | src/hooks/useCrossSeed.ts:51 |  |
| qbitwebui | PUT | /api/cross-seed/config/:instanceId | src/api/crossSeed.ts:95 | src/server/routes/crossSeed.ts:176 | src/hooks/useCrossSeed.ts:127 |  |
| qbitwebui | GET | /api/cross-seed/indexers/:instanceId | src/api/crossSeed.ts:110 | src/server/routes/crossSeed.ts:271 | src/hooks/useCrossSeed.ts:70 |  |
| qbitwebui | POST | /api/cross-seed/scan/:instanceId | src/api/crossSeed.ts:119 | src/server/routes/crossSeed.ts:309 | src/hooks/useCrossSeed.ts:161 |  |
| qbitwebui | POST | /api/cross-seed/stop/:instanceId | src/api/crossSeed.ts:179 | src/server/routes/crossSeed.ts:331 | src/hooks/useCrossSeed.ts:180 |  |
| qbitwebui | GET | /api/cross-seed/logs | src/api/crossSeed.ts:197 | src/server/routes/crossSeed.ts:346 | src/hooks/useCrossSeed.ts:89 |  |
| qbitwebui | GET | /api/cross-seed/status | src/api/crossSeed.ts:133 | src/server/routes/crossSeed.ts:352 |  |  |
| qbitwebui | GET | /api/cross-seed/status/:instanceId | src/api/crossSeed.ts:139 | src/server/routes/crossSeed.ts:358 | src/hooks/useCrossSeed.ts:51, src/hooks/useCrossSeed.ts:100, src/hooks/useCrossSeed.ts:163 |  |
| qbitwebui | POST | /api/cross-seed/cache/:instanceId/clear | src/api/crossSeed.ts:145 | src/server/routes/crossSeed.ts:379 | src/hooks/useCrossSeed.ts:192 |  |
| qbitwebui | GET | /api/cross-seed/cache/:instanceId/stats | src/api/crossSeed.ts:154 | src/server/routes/crossSeed.ts:392 | src/hooks/useCrossSeed.ts:51, src/hooks/useCrossSeed.ts:166, src/hooks/useCrossSeed.ts:194 |  |
| qbitwebui | GET | /api/cross-seed/history/:instanceId | src/api/crossSeed.ts:165 | src/server/routes/crossSeed.ts:405 |  |  |
| qbitwebui | GET | /api/cross-seed/history/:instanceId/:searcheeId/decisions | src/api/crossSeed.ts:171 | src/server/routes/crossSeed.ts:436 |  |  |
| qbitwebui | GET | /api/stats | src/api/stats.ts:11 | src/server/routes/stats.ts:29 | src/hooks/useStats.ts:52 |  |
| qbitwebui | GET | /api/stats/periods | src/api/stats.ts:17 | src/server/routes/stats.ts:70 |  |  |
| github.com/mac-torreon/qbitwebui/net-agent | GET | /health | src/server/routes/instances.ts:397 | net-agent/main.go::handleHealth |  |  |
| github.com/mac-torreon/qbitwebui/net-agent | GET | /health | src/server/routes/proxy.ts:195 | net-agent/main.go::handleHealth | src/api/netAgent.ts:86 |  |
| github.com/mac-torreon/qbitwebui/net-agent | GET | /ip | src/server/routes/proxy.ts:195 | net-agent/main.go::handleIP | src/api/netAgent.ts:60 |  |
| github.com/mac-torreon/qbitwebui/net-agent | GET | /speedtest | src/server/routes/proxy.ts:195 | net-agent/main.go::handleSpeedtest | src/api/netAgent.ts:65 |  |
| github.com/mac-torreon/qbitwebui/net-agent | GET | /speedtest/servers | src/server/routes/proxy.ts:195 | net-agent/main.go::handleSpeedtestServers | src/api/netAgent.ts:69 |  |
| github.com/mac-torreon/qbitwebui/net-agent | GET | /dns | src/server/routes/proxy.ts:195 | net-agent/main.go::handleDNS | src/api/netAgent.ts:73 |  |
| github.com/mac-torreon/qbitwebui/net-agent | GET | /interfaces | src/server/routes/proxy.ts:195 | net-agent/main.go::handleInterfaces | src/api/netAgent.ts:77 |  |
| github.com/mac-torreon/qbitwebui/net-agent | GET | /exec | src/server/routes/proxy.ts:195 | net-agent/main.go::handleExec | src/api/netAgent.ts:81 |  |

## 11. Calls to external services

| method | path | to | what | caller |
| --- | --- | --- | --- | --- |
| POST | /api/v2/auth/login | qBittorrent | authenticates stored instance credentials to obtain SID cookie | src/server/utils/qbt.ts:35 |
| POST | /api/v2/auth/login | qBittorrent | tests unsaved instance credentials | src/server/utils/qbt.ts:80 |
| GET | /api/v2/app/version | qBittorrent | verifies qBittorrent connection and fetches version | src/server/utils/qbt.ts:101 |
| GET | /api/v2/app/version | qBittorrent | verifies stored qBittorrent instance connection | src/server/utils/qbt.ts:124 |
| GET | /api/v2/sync/maindata?rid=0 | qBittorrent | fetches all-time uploaded and downloaded bytes for stats recorder and /api/stats?period=all | src/server/utils/qbt.ts:160 |
| GET | /api/v2/torrents/info | qBittorrent | fetches torrents to compute instance state counts | src/server/routes/instances.ts:130 |
| GET | /api/v2/transfer/info | qBittorrent | fetches live download and upload speeds | src/server/routes/instances.ts:131 |
| GET | /api/v2/sync/maindata?rid=0 | qBittorrent | fetches all-time totals and free disk space | src/server/routes/instances.ts:132 |
| ALL | /api/v2/* | qBittorrent | forwards authenticated Web API v2 requests from the browser | src/server/routes/proxy.ts:104 |
| POST | /api/v2/torrents/add | qBittorrent | injects torrent or magnet link grabbed from Prowlarr | src/server/routes/integrations.ts:285 |
| GET | /api/v2/torrents/info, /api/v2/torrents/trackers | qBittorrent | scans torrents and tracker statuses for orphan detection | src/server/routes/tools.ts:37 |
| GET | /api/v2/app/version, /api/v2/torrents/info, /api/v2/torrents/files | qBittorrent | reads qBittorrent version, completed torrents, and file trees for cross-seeding | src/server/utils/crossSeedWorker.ts:164 |
| POST | /api/v2/torrents/stop\|pause\|recheck\|start\|resume | qBittorrent | pauses, rechecks, and resumes injected cross-seed torrents | src/server/utils/crossSeedWorker.ts:218 |
| POST | /api/v2/torrents/add | qBittorrent | injects matched cross-seed .torrent files | src/server/utils/crossSeedWorker.ts:311 |
| GET | /api/v2/app/version | qBittorrent | detects localhost IP auth bypass on net-agent startup | net-agent/main.go:63 |
| GET | /api/v2/app/version | qBittorrent | validates caller X-QBT-SID cookie against qBittorrent | net-agent/main.go:121 |
| GET | /api/v1/system/status | Prowlarr | tests Prowlarr URL and API key | src/server/routes/integrations.ts:116 |
| GET | /api/v1/indexer, /api/v1/indexer/categories | Prowlarr | lists configured Prowlarr indexers and categories | src/server/routes/integrations.ts:134 |
| GET | /api/v1/search | Prowlarr | searches Prowlarr indexers | src/server/routes/integrations.ts:186 |
| GET | /api/v1/indexer/:id/download | Prowlarr | downloads .torrent file or resolves magnet redirect for a grabbed release | src/server/routes/integrations.ts:266 |
| GET | /api/v1/indexer | Prowlarr | lists enabled torrent indexers supporting Torznab search | src/server/utils/torznab.ts:44 |
| GET | /:indexerId/api?t=search | Prowlarr | executes Torznab XML search during cross-seed scans | src/server/utils/torznab.ts:186 |
| GET | <candidate.link> | Prowlarr | downloads candidate .torrent payload with retries for cross-seed matching | src/server/utils/torznab.ts:266 |
| GET | /json | IPinfo | looks up external IP address, ISP, and location | net-agent/main.go:142 |
|  |  | Ookla Speedtest | runs speedtest CLI bandwidth measurement | net-agent/main.go:162 |
|  |  | Ookla Speedtest | lists nearby speedtest CLI servers | net-agent/main.go:177 |
| GET | /app/cli/ookla-speedtest-1.2.0-linux-${ARCH}.tgz | Ookla Speedtest | downloads Ookla Speedtest CLI binary at image build | net-agent/Dockerfile:27 |
| GET | /repos/mkbula/qbitwebui/releases/latest | GitHub | checks latest qbitwebui release tag and notes from the browser | src/hooks/useUpdateCheck.ts:25 |
| GET | /css2 | Google Fonts | loads JetBrains Mono and Outfit web font stylesheets | src/index.css:1 |
|  |  | Docker Hub | pulls oven/bun:alpine base image at build | Dockerfile:1 |
|  |  | npm | installs dependencies from bun.lock via bun install | Dockerfile:4 |
|  |  | Docker Hub | pulls golang:1.22-alpine base image at build | net-agent/Dockerfile:1 |
|  |  | Docker Hub | pulls alpine:3.19 base image at build | net-agent/Dockerfile:9 |
|  |  | GitHub Container Registry | pushes multi-arch qbitwebui and qbitwebui-agent images to ghcr.io | .github/workflows/docker.yml:45 |
|  |  | Github Pages | deploys built VitePress site artifact | .github/workflows/docs.yml:45 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| sqlite/users | SQLite table | src/server/db/index.ts:16 | entità | src/server/db/index.ts:336, src/server/db/index.ts:368, src/server/routes/auth.ts:50, src/server/routes/auth.ts:137 | src/server/db/index.ts:334, src/server/db/index.ts:363, src/server/middleware/auth.ts:39, src/server/routes/auth.ts:44, src/server/routes/auth.ts:82, src/server/routes/auth.ts:130 |
| sqlite/sessions | SQLite table | src/server/db/index.ts:77 | entità | src/server/db/index.ts:324, src/server/middleware/auth.ts:34, src/server/routes/auth.ts:54, src/server/routes/auth.ts:94, src/server/routes/auth.ts:110, src/server/routes/auth.ts:141 | src/server/middleware/auth.ts:29 |
| sqlite/instances | SQLite table | src/server/db/index.ts:25 | entità | src/server/routes/instances.ts:215, src/server/routes/instances.ts:306, src/server/routes/instances.ts:417 | src/server/routes/instances.ts:50, src/server/routes/instances.ts:178, src/server/routes/instances.ts:230, src/server/routes/instances.ts:260, src/server/routes/instances.ts:309, src/server/routes/instances.ts:323, src/server/routes/instances.ts:410, src/server/routes/proxy.ts:69, src/server/routes/proxy.ts:172, src/server/routes/integrations.ts:232, src/server/routes/tools.ts:49, src/server/routes/crossSeed.ts:34, src/server/routes/stats.ts:34, src/server/utils/crossSeedScheduler.ts:33, src/server/utils/crossSeedScheduler.ts:125, src/server/utils/crossSeedScheduler.ts:151, src/server/utils/crossSeedScheduler.ts:288, src/server/utils/crossSeedScheduler.ts:297, src/server/utils/crossSeedWorker.ts:602, src/server/utils/statsRecorder.ts:11 |
| sqlite/integrations | SQLite table | src/server/db/index.ts:85 | entità | src/server/routes/integrations.ts:66, src/server/routes/integrations.ts:98 | src/server/routes/integrations.ts:34, src/server/routes/integrations.ts:72, src/server/routes/integrations.ts:90, src/server/routes/crossSeed.ts:293, src/server/utils/crossSeedWorker.ts:592 |
| sqlite/cross_seed_config | SQLite table | src/server/db/index.ts:98 | entità | src/server/routes/crossSeed.ts:220, src/server/routes/crossSeed.ts:244, src/server/utils/crossSeedScheduler.ts:46, src/server/utils/crossSeedScheduler.ts:135, src/server/utils/crossSeedScheduler.ts:211, src/server/utils/crossSeedWorker.ts:946 | src/server/routes/crossSeed.ts:65, src/server/routes/crossSeed.ts:215, src/server/routes/crossSeed.ts:283, src/server/utils/crossSeedScheduler.ts:57, src/server/utils/crossSeedScheduler.ts:124, src/server/utils/crossSeedScheduler.ts:150, src/server/utils/crossSeedScheduler.ts:202, src/server/utils/crossSeedScheduler.ts:240, src/server/utils/crossSeedScheduler.ts:252, src/server/utils/crossSeedScheduler.ts:288, src/server/utils/crossSeedScheduler.ts:297, src/server/utils/crossSeedScheduler.ts:312, src/server/utils/crossSeedWorker.ts:574 |
| sqlite/cross_seed_searchee | SQLite table | src/server/db/index.ts:134 | entità | src/server/utils/crossSeedWorker.ts:545 | src/server/routes/crossSeed.ts:419, src/server/routes/crossSeed.ts:430, src/server/routes/crossSeed.ts:445, src/server/utils/crossSeedWorker.ts:552, src/server/utils/crossSeedWorker.ts:640 |
| sqlite/cross_seed_decision | SQLite table | src/server/db/index.ts:151 | entità | src/server/utils/crossSeedWorker.ts:765, src/server/utils/crossSeedWorker.ts:829 | src/server/routes/crossSeed.ts:420, src/server/routes/crossSeed.ts:453, src/server/utils/crossSeedWorker.ts:760 |
| sqlite/cross_seed_indexer | SQLite table | src/server/db/index.ts:168 | entità | src/server/utils/torznab.ts:85, src/server/utils/torznab.ts:106 | src/server/utils/torznab.ts:72 |
| sqlite/transfer_stats | SQLite table | src/server/db/index.ts:181 | entità | src/server/utils/statsRecorder.ts:20, src/server/utils/statsRecorder.ts:31 | src/server/utils/statsRecorder.ts:68, src/server/utils/statsRecorder.ts:77, src/server/utils/statsRecorder.ts:91, src/server/utils/statsRecorder.ts:97 |
| cookies/session | HttpOnly Lax session cookie in browser | src/server/routes/auth.ts:60 | entità | src/server/routes/auth.ts:60, src/server/routes/auth.ts:96, src/server/routes/auth.ts:112 | src/server/middleware/auth.ts:22, src/server/routes/auth.ts:108, src/server/routes/auth.ts:139 |
| files/qbitwebui.db | SQLite WAL file at DATABASE_PATH (default ./data/qbitwebui.db) | src/server/db/index.ts:4 | filesystem | src/server/db/index.ts::db | src/server/db/index.ts::db |
| files/salt | 32-byte PBKDF2 salt file at SALT_PATH (default ./data/.salt) | src/server/utils/crypto.ts:5 | filesystem | src/server/utils/crypto.ts:31 | src/server/utils/crypto.ts:27 |
| files/cross-seed-cache | cached candidate .torrent files under DATA_PATH/cross-seed-cache | src/server/utils/crossSeedCache.ts:10 | filesystem | src/server/utils/crossSeedCache.ts:51, src/server/utils/crossSeedCache.ts:75 | src/server/utils/crossSeedCache.ts:58, src/server/utils/crossSeedCache.ts:93 |
| files/cross-seeds | dry-run output .torrent files under DATA_PATH/cross-seeds | src/server/utils/crossSeedCache.ts:10 | filesystem | src/server/utils/crossSeedCache.ts:67, src/server/utils/crossSeedCache.ts:75 | src/server/utils/crossSeedCache.ts:93 |
| files/link-dir | optional per-instance flexible-mode hardlink directory configured by cross_seed_config.link_dir | src/server/db/index.ts:124, src/server/utils/crossSeedWorker.ts:46 | filesystem | src/server/utils/crossSeedWorker.ts:55, src/server/utils/crossSeedWorker.ts:72, src/server/utils/crossSeedWorker.ts:76 | src/server/routes/crossSeed.ts:104, src/server/utils/crossSeedWorker.ts:99 |
| files/downloads | host downloads directory at DOWNLOADS_PATH exposed by File Browser | src/server/routes/files.ts:9 | filesystem | src/server/routes/files.ts:222, src/server/routes/files.ts:223, src/server/routes/files.ts:251, src/server/routes/files.ts:295, src/server/routes/files.ts:339, src/server/routes/files.ts:374 | src/server/routes/files.ts:45, src/server/routes/files.ts:159, src/server/routes/files.ts:198 |
| files/resolv.conf | container /etc/resolv.conf read by net-agent /dns | net-agent/main.go:192 | filesystem |  | net-agent/main.go::handleDNS |
| memory/qbtSessions | in-memory Map caching qBittorrent SID cookies per instance for 30 minutes | src/server/routes/proxy.ts:17 | altro | src/server/routes/proxy.ts:32, src/server/routes/proxy.ts:56 | src/server/routes/proxy.ts:48 |
| memory/logBuffer | in-memory 500-entry ring buffer backing /api/cross-seed/logs | src/server/utils/logger.ts:8 | altro | src/server/utils/logger.ts:14, src/server/utils/logger.ts:44 | src/server/utils/logger.ts:36 |
| localStorage/preferences | browser localStorage keys for themes, customViews, columns, sort, pagination, path history, ratio threshold, date settings, and mobile compact mode | src/contexts/ThemeProvider.tsx:5, src/utils/customViews.ts:6 | entità | src/components/InstanceManager.tsx:358, src/components/InstanceManager.tsx:364, src/components/TorrentDetailsPanel.tsx:900, src/components/TorrentList.tsx:156, src/contexts/PaginationProvider.tsx:17, src/contexts/ThemeProvider.tsx:53, src/contexts/ThemeProvider.tsx:60, src/hooks/usePathHistory.ts:19, src/mobile/MobileApp.tsx:160, src/utils/customViews.ts:31, src/utils/dateSettings.ts:6, src/utils/ratioThresholds.ts:13 | src/App.tsx:80, src/components/InstanceManager.tsx:133, src/components/InstanceManager.tsx:136, src/components/TorrentList.tsx:99, src/contexts/PaginationProvider.tsx:7, src/contexts/ThemeProvider.tsx:26, src/contexts/ThemeProvider.tsx:31, src/hooks/usePathHistory.ts:9, src/mobile/MobileApp.tsx:123, src/utils/customViews.ts:14, src/utils/dateSettings.ts:2, src/utils/ratioThresholds.ts:4 |

## 13. Configuration

| declared_in | key | reads | value |
| --- | --- | --- | --- |
| src/server/utils/crypto.ts:12 | ENCRYPTION_KEY | src/server/utils/crypto.ts:12 |  |
| src/server/index.ts:55, Dockerfile:16, net-agent/main.go:25, net-agent/Dockerfile:34 | PORT | src/server/index.ts:55, net-agent/main.go:25 | 3000 |
| src/server/index.ts:50, Dockerfile:15 | NODE_ENV | src/server/index.ts:50, src/server/index.ts:56 |  |
| src/server/db/index.ts:4, Dockerfile:17 | DATABASE_PATH | src/server/db/index.ts:4 | ./data/qbitwebui.db |
| src/server/utils/crypto.ts:5, Dockerfile:18 | SALT_PATH | src/server/utils/crypto.ts:5 | ./data/.salt |
| src/server/utils/crossSeedCache.ts:9 | DATA_PATH | src/server/utils/crossSeedCache.ts:9 | ./data |
| src/server/db/index.ts:330 | DISABLE_AUTH | src/server/db/index.ts:330 |  |
| src/server/db/index.ts:331 | DISABLE_REGISTRATION | src/server/db/index.ts:331 |  |
| src/server/index.ts:37, src/server/routes/files.ts:9 | DOWNLOADS_PATH | src/server/index.ts:37, src/server/routes/files.ts:9 |  |
| src/server/utils/fetch.ts:1, net-agent/main.go:34 | ALLOW_SELF_SIGNED_CERTS | src/server/utils/fetch.ts:1, net-agent/main.go:34 |  |
| net-agent/main.go:29, net-agent/Dockerfile:35 | QBT_URL | net-agent/main.go:29 | http://localhost:8080 |
| vitest.config.ts:7, .github/workflows/tests.yml:23 | CI | vitest.config.ts:7 |  |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | also_in | needs | in_daodan | from_docs | note | env | runner | scope | configured_in | before | interactive | shell | ports | surface | port | port_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | qbitwebui |  | . | bun, install, --frozen-lockfile | ci | dichiarato | .github/workflows/tests.yml:18 | bun install --frozen-lockfile | Installs locked JavaScript and TypeScript dependencies with Bun in CI. | .github/workflows/docs.yml:28 | `{"files": [{"name": "package.json", "at": "Dockerfile:3"}, {"name": "bun.lock", "at": "Dockerfile:3"}], "tools": [{"name": "bun", "at": ".github/workflows/tests.yml:17"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | qbitwebui |  | . | bun, install, --frozen-lockfile | project | dichiarato | Dockerfile:4 | bun install --frozen-lockfile | Installs locked JavaScript and TypeScript dependencies in the container builder image. |  | `{"files": [{"name": "package.json", "at": "Dockerfile:3"}, {"name": "bun.lock", "at": "Dockerfile:3"}], "tools": [{"name": "bun", "at": "Dockerfile:1"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | qbitwebui |  | . | bun, install | project | dichiarato | README.md:86 | bun install | Installs dependencies for local development. |  | `{"files": [{"name": "package.json", "at": "package.json:1"}], "tools": [{"name": "bun", "at": "package.json:6"}]}` | not measured | yes | package.json:11 runs preinstall 'npx only-allow bun' to reject non-Bun package managers. |  |  |  |  |  |  |  |  |  |  |  |
| tests | qbitwebui |  | . | bun, run, test | ci | dichiarato | .github/workflows/tests.yml:21 | bun run test | Runs the Vitest unit test suite in CI with the default reporter. |  | `{"env": [{"name": "CI", "at": ".github/workflows/tests.yml:23"}], "tools": [{"name": "node", "at": ".github/workflows/tests.yml:14"}, {"name": "bun", "at": ".github/workflows/tests.yml:17"}]}` | not measured |  |  | `{"CI": "true"}` | vitest | unit | vitest.config.ts | `[{"root": ".", "argv": ["bun", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/tests.yml:18"}, {"root": ".", "argv": ["bun", "run", "lint"], "declared_in": ".github/workflows/tests.yml:19"}, {"root": ".", "argv": ["bun", "run", "build"], "declared_in": ".github/workflows/tests.yml:20"}]` |  |  |  |  |  |  |
| tests | qbitwebui |  | . | vitest, run | project | dichiarato | package.json:21 | "test": "vitest run" | Runs all 24 Vitest unit test suites once under jsdom with bun:sqlite mocked. |  | `{"commands": [{"name": "bun install", "at": "README.md:86"}]}` | not measured |  |  |  | vitest | unit | vitest.config.ts |  |  |  |  |  |  |  |
| tests | qbitwebui |  | . | vitest | project | dichiarato | package.json:22 | "test:watch": "vitest" | Starts Vitest in interactive watch mode. |  | `{"commands": [{"name": "bun install", "at": "README.md:86"}]}` | not measured |  |  |  | vitest | unit | vitest.config.ts |  | yes |  |  |  |  |  |
| tests | qbitwebui |  | . | vitest, run, --coverage | project | dichiarato | package.json:23 | "test:coverage": "vitest run --coverage" | Runs the Vitest test suite and generates V8 code coverage reports. |  | `{"commands": [{"name": "bun install", "at": "README.md:86"}]}` | not measured |  |  |  | vitest | unit | vitest.config.ts |  |  |  |  |  |  |  |
| builds | qbitwebui |  | . | bun, run, build | ci | dichiarato | .github/workflows/tests.yml:20 | bun run build | Type-checks and builds the React SPA in CI. |  | `{"tools": [{"name": "node", "at": ".github/workflows/tests.yml:14"}, {"name": "bun", "at": ".github/workflows/tests.yml:17"}]}` | not measured |  |  |  |  |  |  | `[{"root": ".", "argv": ["bun", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/tests.yml:18"}, {"root": ".", "argv": ["bun", "run", "lint"], "declared_in": ".github/workflows/tests.yml:19"}]` |  |  |  |  |  |  |
| builds | qbitwebui |  | . | bun, run, build | project | dichiarato | Dockerfile:6 | RUN bun run build | Builds the frontend assets into dist/ inside the container build stage. |  | `{"tools": [{"name": "bun", "at": "Dockerfile:1"}]}` | not measured |  |  |  |  |  |  | `[{"root": ".", "argv": ["bun", "install", "--frozen-lockfile"], "declared_in": "Dockerfile:4"}]` |  |  |  |  |  |  |
| builds | qbitwebui |  | . | tsc, -b, &&, vite, build | project | dichiarato | package.json:15 | "build": "tsc -b && vite build" | Type-checks all TypeScript project references and bundles the React SPA with Vite. |  | `{"commands": [{"name": "bun install", "at": "README.md:86"}]}` | not measured |  |  |  |  |  | vite.config.ts |  |  | yes |  |  |  |  |
| builds | qbitwebui |  | . | bun, run, docs:build | ci | dichiarato | .github/workflows/docs.yml:30 | bun run docs:build | Builds the VitePress documentation site for GitHub Pages deployment. |  | `{"tools": [{"name": "bun", "at": ".github/workflows/docs.yml:26"}]}` | not measured |  |  |  |  |  | docs/.vitepress/config.ts | `[{"root": ".", "argv": ["bun", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/docs.yml:28"}]` |  |  |  |  |  |  |
| builds | qbitwebui |  | . | vitepress, build, docs | project | dichiarato | package.json:25 | "docs:build": "vitepress build docs" | Builds static HTML output for the documentation site under docs/.vitepress/dist. |  | `{"commands": [{"name": "bun install", "at": "README.md:86"}]}` | not measured |  |  |  |  |  | docs/.vitepress/config.ts |  |  |  |  |  |  |  |
| builds | qbitwebui |  | . | docker, build, . | convention | dichiarato | Dockerfile:1 | FROM oven/bun:alpine AS builder | Builds the production qbitwebui container image from the root Dockerfile. |  | `{"tools": [{"name": "docker", "at": "Dockerfile:1"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | qbitwebui | Web app | . | concurrently, bun run dev:server, vite | project | dichiarato | package.json:12 | "dev": "concurrently \"bun run dev:server\" \"vite\"" | Starts the Bun Hono backend in watch mode alongside the Vite development server. |  | `{"env": [{"name": "ENCRYPTION_KEY", "at": "src/server/utils/crypto.ts:12"}], "commands": [{"name": "bun install", "at": "README.md:86"}], "tools": [{"name": "bun", "at": "package.json:6"}]}` | not measured |  |  |  |  |  |  |  |  |  | `[{"service": "Server", "port": 3000, "port_in": "src/server/index.ts:55"}, {"service": "Web app", "port": 5173, "port_in": "src/server/index.ts:28"}]` | web |  |  |
| starts | qbitwebui |  | . | bun, run, --watch, src/server/index.ts | project | dichiarato | package.json:13 | "dev:server": "bun run --watch src/server/index.ts" | Starts only the Bun Hono API server with live reload on port 3000. |  | `{"env": [{"name": "ENCRYPTION_KEY", "at": "src/server/utils/crypto.ts:12"}], "commands": [{"name": "bun install", "at": "README.md:86"}], "tools": [{"name": "bun", "at": "package.json:6"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  | 3000 | src/server/index.ts:55 |
| starts | qbitwebui | Web app | . | vite | project | dichiarato | package.json:14 | "dev:client": "vite" | Starts the Vite dev server for the React SPA and proxies /api to localhost:3000. |  | `{"commands": [{"name": "bun install", "at": "README.md:86"}]}` | not measured |  |  |  |  |  | vite.config.ts |  |  |  |  | web | 5173 | src/server/index.ts:28 |
| starts | qbitwebui | Web app | . | bun, run, src/server/index.ts | project | dichiarato | package.json:16 | "start": "bun run src/server/index.ts" | Starts the Bun Hono server on port 3000; serves built ./dist assets when NODE_ENV=production. | Dockerfile:23 | `{"env": [{"name": "ENCRYPTION_KEY", "at": "src/server/utils/crypto.ts:12"}], "commands": [{"name": "bun run build", "at": "Dockerfile:6"}], "tools": [{"name": "bun", "at": "package.json:6"}]}` | not measured |  |  |  |  |  |  |  |  |  |  | web | 3000 | src/server/index.ts:55 |
| starts | qbitwebui | Web app | . | vite, preview | project | dichiarato | package.json:20 | "preview": "vite preview" | Serves the production Vite bundle locally for preview. |  | `{"commands": [{"name": "bun run build", "at": "package.json:15"}]}` | not measured |  |  |  |  |  | vite.config.ts |  |  |  |  | web |  |  |
| starts | qbitwebui | Documentation site | . | vitepress, dev, docs | project | dichiarato | package.json:24 | "docs:dev": "vitepress dev docs" | Starts the VitePress development server for the documentation site. |  | `{"commands": [{"name": "bun install", "at": "README.md:86"}]}` | not measured |  |  |  |  |  | docs/.vitepress/config.ts |  |  |  |  | web |  |  |
| starts | qbitwebui | Documentation site | . | vitepress, preview, docs | project | dichiarato | package.json:26 | "docs:preview": "vitepress preview docs" | Previews the built VitePress documentation site locally. |  | `{"commands": [{"name": "vitepress build docs", "at": "package.json:25"}]}` | not measured |  |  |  |  |  | docs/.vitepress/config.ts |  |  |  |  | web |  |  |
| builds | github.com/mac-torreon/qbitwebui/net-agent |  | net-agent | go, build, -o, /dev/null, . | ci | dichiarato | .github/workflows/tests.yml:32 | go build -o /dev/null . | Verifies compilation of the Go net-agent binary in CI. |  | `{"tools": [{"name": "go", "at": ".github/workflows/tests.yml:29"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/mac-torreon/qbitwebui/net-agent |  | net-agent | go, build, -ldflags=-s -w, -o, net-agent, . | project | dichiarato | net-agent/Dockerfile:7 | RUN CGO_ENABLED=0 go build | Compiles a stripped static Linux binary for net-agent. |  | `{"env": [{"name": "CGO_ENABLED", "at": "net-agent/Dockerfile:7"}], "tools": [{"name": "go", "at": "net-agent/Dockerfile:1"}]}` | not measured |  |  | `{"CGO_ENABLED": "0"}` |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/mac-torreon/qbitwebui/net-agent |  | net-agent | docker, build, -t, qbitwebui-agent, . | project | dichiarato | net-agent/README.md:55 | docker build -t qbitwebui-agent . | Builds the Alpine container image bundling net-agent, networking tools, and Ookla Speedtest CLI. |  | `{"tools": [{"name": "docker", "at": "net-agent/Dockerfile:1"}]}` | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | github.com/mac-torreon/qbitwebui/net-agent |  | net-agent | /usr/local/bin/net-agent | project | dichiarato | net-agent/Dockerfile:39 | ENTRYPOINT ["/usr/local/bin/net-agent"] | Starts the compiled net-agent HTTP diagnostic server inside its container. |  | `{"env": [{"name": "PORT", "at": "net-agent/Dockerfile:34"}, {"name": "QBT_URL", "at": "net-agent/Dockerfile:35"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  | 9876 | net-agent/Dockerfile:34 |
| starts | github.com/mac-torreon/qbitwebui/net-agent |  | net-agent | go, run, main.go | project | dichiarato | net-agent/README.md:61 | go run main.go | Runs the net-agent HTTP server locally on port 9876. |  | `{"tools": [{"name": "go", "at": "net-agent/go.mod:3"}]}` | not measured | yes |  |  |  |  |  |  |  |  |  |  | 9876 | net-agent/main.go:27 |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | before | needs | rests_on | in_daodan | note | whole_system | ports |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | qbitwebui | Web app | . | bun, --inspect, src/server/index.ts | proposal | proposto | Starts the Bun Hono server with the WebKit inspector enabled. | Bun's documented inspector flag --inspect attaches a debugger to the declared server entrypoint src/server/index.ts. | web | `[{"root": ".", "argv": ["bun", "install"], "declared_in": "README.md:86"}]` | `{"env": [{"name": "ENCRYPTION_KEY", "at": "src/server/utils/crypto.ts:12"}], "tools": [{"name": "bun", "at": "package.json:6"}]}` | package.json:16, src/server/index.ts:55 | not measured |  |  |  |
| debug | github.com/mac-torreon/qbitwebui/net-agent |  | net-agent | dlv, debug, . | proposal | proposto | Compiles and launches net-agent under the Delve debugger. | Delve (dlv debug) is the standard Go debugger convention for attaching to net-agent's main package. |  |  | `{"tools": [{"name": "go", "at": "net-agent/go.mod:3"}, {"name": "dlv", "at": "net-agent/go.mod:3"}]}` | net-agent/go.mod:1, net-agent/main.go:22, net-agent/README.md:61 | not measured | Delve (dlv) is not declared by the repository and must be installed on the host. |  |  |
| starts |  | Web app | . | bun, run, dev | proposal | proposto | Starts net-agent in the background and launches the Bun server plus Vite dev server. | No compose file is committed in the repository; running net-agent alongside bun run dev starts all local processes (Go agent, Bun Hono server, and Vite SPA). | web | `[{"root": ".", "argv": ["bun", "install"], "declared_in": "README.md:86"}, {"root": "net-agent", "argv": ["go", "run", "main.go"], "declared_in": "net-agent/README.md:61"}]` | `{"env": [{"name": "ENCRYPTION_KEY", "at": "src/server/utils/crypto.ts:12"}], "services": [{"name": "qBittorrent", "at": "src/server/utils/qbt.ts:35"}], "tools": [{"name": "bun", "at": "package.json:6"}, {"name": "go", "at": "net-agent/go.mod:3"}]}` | package.json:12, README.md:86, net-agent/README.md:61, src/server/index.ts:55, net-agent/main.go:27 | not measured | An external qBittorrent instance is needed for torrent operations and net-agent SID verification. | yes | `[{"service": "Network agent", "port": 9876, "port_in": "net-agent/main.go:27"}, {"service": "Server", "port": 3000, "port_in": "src/server/index.ts:55"}, {"service": "Web app", "port": 5173, "port_in": "src/server/index.ts:28"}]` |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ENCRYPTION_KEY | Passphrase of at least 32 characters used with PBKDF2 to derive the AES-256-GCM key encrypting stored qBittorrent passwords and Prowlarr API keys. | yes | qbitwebui | starts, debug | src/server/utils/crypto.ts:12 | yes |  |  |  |
| PORT | HTTP listening port (defaults to 3000 for the Bun server and 9876 for net-agent). | no | qbitwebui, github.com/mac-torreon/qbitwebui/net-agent | starts, debug | src/server/index.ts:55, net-agent/main.go:25 | no | src/server/index.ts:55, net-agent/main.go:27 | `[{"where": "dockerfile", "at": "Dockerfile:16", "how": "literal"}, {"where": "dockerfile", "at": "net-agent/Dockerfile:34", "how": "literal"}, {"where": "docs", "at": "docs/guide/configuration.md:20", "how": "literal"}, {"where": "docs", "at": "net-agent/README.md:48", "how": "literal"}]` |  |
| NODE_ENV | Runtime environment name; when set to production, Hono serves the compiled SPA from ./dist. | no | qbitwebui | starts | src/server/index.ts:50, src/server/index.ts:56 | no | src/server/index.ts:56 | `[{"where": "dockerfile", "at": "Dockerfile:15", "how": "literal"}]` | serving built static ./dist SPA directly from Hono |
| DATABASE_PATH | Filesystem path to the SQLite database file (defaults to ./data/qbitwebui.db). | no | qbitwebui | starts, debug | src/server/db/index.ts:4 | no | src/server/db/index.ts:4 | `[{"where": "dockerfile", "at": "Dockerfile:17", "how": "literal"}, {"where": "docs", "at": "docs/guide/configuration.md:21", "how": "literal"}]` |  |
| SALT_PATH | Filesystem path to the 32-byte PBKDF2 salt file (defaults to ./data/.salt). | no | qbitwebui | starts, debug | src/server/utils/crypto.ts:5 | no | src/server/utils/crypto.ts:5 | `[{"where": "dockerfile", "at": "Dockerfile:18", "how": "literal"}, {"where": "docs", "at": "docs/guide/configuration.md:22", "how": "literal"}]` |  |
| DATA_PATH | Base directory for cross-seed-cache/ and cross-seeds/ torrent directories (defaults to ./data). | no | qbitwebui | starts, debug, tests | src/server/utils/crossSeedCache.ts:9 | no | src/server/utils/crossSeedCache.ts:9 | `[{"where": "script", "at": "__tests__/server/crossSeedCache.test.ts:7", "how": "reference"}]` |  |
| DISABLE_AUTH | When set to true, bypasses session authentication and signs every request in as the guest user. | no | qbitwebui | starts, debug | src/server/db/index.ts:330 | no |  | `[{"where": "docs", "at": "docs/guide/configuration.md:37", "how": "literal"}]` | single-user mode without login (auto-seeds guest user id 1) |
| DISABLE_REGISTRATION | When set to true, blocks POST /api/auth/register and generates a one-time random admin password on an empty database. | no | qbitwebui | starts, debug | src/server/db/index.ts:331 | no |  | `[{"where": "docs", "at": "docs/guide/configuration.md:50", "how": "literal"}]` | disabling self-registration and seeding a default admin account |
| DOWNLOADS_PATH | Host directory exposed through /api/files when configured. | no | qbitwebui | starts, debug | src/server/index.ts:37, src/server/routes/files.ts:9 | no |  | `[{"where": "docs", "at": "docs/guide/configuration.md:66", "how": "literal"}]` | File Browser tool over host downloads directory |
| ALLOW_SELF_SIGNED_CERTS | When set to true, disables TLS certificate verification on outbound HTTP clients. | no | qbitwebui, github.com/mac-torreon/qbitwebui/net-agent | starts, debug | src/server/utils/fetch.ts:1, net-agent/main.go:34 | no |  | `[{"where": "docs", "at": "docs/guide/configuration.md:79", "how": "literal"}]` | accepting self-signed TLS certificates for qBittorrent, Prowlarr, and net-agent |
| QBT_URL | Base URL of the local qBittorrent WebUI queried by net-agent to validate SID sessions (defaults to http://localhost:8080). | no | github.com/mac-torreon/qbitwebui/net-agent | starts, debug | net-agent/main.go:29 | no | net-agent/main.go:31 | `[{"where": "dockerfile", "at": "net-agent/Dockerfile:35", "how": "literal"}, {"where": "docs", "at": "net-agent/README.md:21", "how": "literal"}]` |  |
| CI | Switches Vitest from ./__tests__/reporter.ts to the default reporter when set to true. | no | qbitwebui | tests | vitest.config.ts:7 | no |  | `[{"where": "ci", "at": ".github/workflows/tests.yml:23", "how": "literal"}]` | standard Vitest reporter instead of custom local reporter |
| CGO_ENABLED | Disables CGO during net-agent container compilation. | no | github.com/mac-torreon/qbitwebui/net-agent | builds | net-agent/Dockerfile:7 | no |  | `[{"where": "dockerfile", "at": "net-agent/Dockerfile:7", "how": "literal"}]` | static Go binary build without CGO |
| GITHUB_TOKEN | GitHub Actions token authenticating docker/login-action to push images to ghcr.io. | yes |  | release | .github/workflows/docker.yml:25, .github/workflows/docker.yml:62 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker.yml:25", "how": "secret"}, {"where": "ci", "at": ".github/workflows/docker.yml:62", "how": "secret"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qbitwebui | Web app | form | onSubmit={handleSubmit} | Default username/password form authentication backed by an HttpOnly session cookie; anyone can self-register unless DISABLE_REGISTRATION=true (or bypass login entirely with DISABLE_AUTH=true). | src/components/AuthForm.tsx:62 | src/server/routes/auth.ts:85 | `{"from": "registration", "env": [], "at": "src/server/routes/auth.ts:50"}` | User sign-in, User sign-out, Password change, Instance setup and connection check, Instance dashboard stats polling, Torrent listing and control, Torrent addition and details inspection, qBittorrent preferences update, RSS feeds and auto-download rules, Orphan torrent scan and deletion, Downloads file browsing and operations, Cross-seed setup and manual scan, Transfer statistics lookup, qBittorrent log inspection, Network diagnostics via agent, Mobile torrent monitoring and tools, Torrent file export, Prowlarr indexer search and release grab |  |
| qbitwebui | Web app | form | onSubmit={handleSubmit} | When DISABLE_REGISTRATION=true on an empty database, server startup seeds user 'admin' with a randomly generated password printed once to stdout. | src/components/AuthForm.tsx:62 | src/server/routes/auth.ts:85 | `{"from": "seed", "user": "admin", "env": ["DISABLE_REGISTRATION"], "at": "src/server/db/index.ts:368", "documented_in": "docs/guide/configuration.md:46"}` | User sign-in |  |
| github.com/mac-torreon/qbitwebui/net-agent |  | token | X-QBT-SID | net-agent endpoints other than /health require a valid qBittorrent SID passed in header X-QBT-SID or cookie SID, verified against QBT_URL unless qBittorrent localhost auth bypass is detected. | net-agent/main.go:100 | net-agent/main.go:121 | `{"from": "external", "env": [], "at": "net-agent/main.go:121", "documented_in": "net-agent/README.md:26"}` | Network diagnostics via agent | qBittorrent |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| README.md, LICENSE, and .gitignore at the repository root | documentation and git ignore configuration owned only by the root system node |
| Runtime host commands executed by net-agent /interfaces and /exec (ip, curl, wget, dig, nslookup, ping, traceroute) | invoked via os/exec against arbitrary user-supplied hosts or local Linux interfaces; only Ookla speedtest and /etc/resolv.conf are fixed external/filesystem targets |
| Cross-seed search history and scheduler-wide status API endpoints (/api/cross-seed/status, /api/cross-seed/history/:instanceId, /api/cross-seed/history/:instanceId/:searcheeId/decisions, /api/stats/periods) | implemented on the server and wrapped in src/api/, with no UI component invoking them yet |

### Of the graph

| what | class |
| --- | --- |
| Hono sub-routers in src/server/routes/*.ts declare relative paths while their /api/* prefixes are mounted in src/server/index.ts:41-48; /api/instances mounts both instances.ts and proxy.ts | prefix_elsewhere |
| proxy.ts wildcard routes (ALL /api/instances/:id/qbt/* and ALL /api/instances/:id/agent/*) forward arbitrary subpaths dynamically to qBittorrent Web API v2 and net-agent; 51 distinct qBittorrent v2 endpoints in src/api/qbittorrent.ts and 7 net-agent endpoints in src/api/netAgent.ts flow through these two proxy handlers | dynamic_url |
| Vite dev server proxies /api and /api/instances to http://localhost:3000 (vite.config.ts:38-48), whereas production serves static ./dist directly from Hono when NODE_ENV=production (src/server/index.ts:50-53) | dev_vs_prod_routing |
| Client views use window.location.hash parsing in src/App.tsx:30-56 and src/mobile/MobileApp.tsx:47-64 and switch between desktop and lazy-loaded mobile trees based on window.innerWidth < 768 (src/App.tsx:24) | client_hash_routing |
| Four backend routes have frontend wrappers in src/api/ that are covered by unit tests but not yet called by any UI component: GET /api/cross-seed/status (getSchedulerStatus), GET /api/cross-seed/history/:instanceId (getSearchHistory), GET /api/cross-seed/history/:instanceId/:searcheeId/decisions (getDecisions), and GET /api/stats/periods (getPeriods); likewise moveRSSItem, markRSSAsRead, and renameRSSRule in src/api/qbittorrent.ts have no UI caller | no_caller_in_repository |
| Target URLs for qBittorrent, Prowlarr, and net-agent come from user-configured database rows (instances.url, instances.agent_url, integrations.url) or QBT_URL environment variable rather than fixed hosts | address_from_environment |
| net-agent invokes system binaries (speedtest, cat, ip, curl, wget, dig, nslookup, ping, traceroute) via os/exec (net-agent/main.go:162,177,192,213,245) | shell_exec |
| Vitest aliases bun:sqlite to __tests__/__mocks__/bun-sqlite.ts (vitest.config.ts:13) so unit tests run under Node/jsdom without Bun's SQLite driver | test_mock_alias |
| Full dynamic observation requires external qBittorrent and Prowlarr instances and an ENCRYPTION_KEY of at least 32 characters | needs_live_service |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| qbitwebui | Web app and Documentation site have no browser or E2E UI tests | __tests__/ contains only Vitest unit tests with mocked fetch and mocked bun:sqlite | no_ui_tests |
| github.com/mac-torreon/qbitwebui/net-agent | net-agent has no Go test files | net-agent/ contains only main.go, go.mod, Dockerfile, and README.md; CI only runs go build -o /dev/null . | no_tests |
| qbitwebui | preinstall (npx only-allow bun, package.json:11), check (tsc -b --noEmit, package.json:17), lint (eslint ., package.json:18 and bun run lint in .github/workflows/tests.yml:19), and format (prettier --write src/, package.json:19) | package manager guard, type checking, linting, and formatting are none of the five command kinds | other_kind |
| qbitwebui | ports of vite preview (package.json:20), vitepress dev docs (package.json:24), and vitepress preview docs (package.json:26) | neither package.json, vite.config.ts, nor docs/.vitepress/config.ts sets a port for those three commands | port_not_declared |
| qbitwebui | live qBittorrent instance credentials (or IP bypass) and optional Prowlarr API key | torrent management, stats recording, cross-seeding, Prowlarr search, and net-agent SID verification depend on external self-hosted qBittorrent and Prowlarr services | external_account_required |
| qbitwebui | synthetic fixture passwords, API keys, and mock SID values in __tests__/api/auth.test.ts, __tests__/api/instances.test.ts, __tests__/api/integrations.test.ts, __tests__/server/crossSeedWorker.test.ts, and __tests__/server/proxy.test.ts | unit tests pass hardcoded test strings to mocked fetch and cookie parsers; values were masked and not copied | secret_in_source |
