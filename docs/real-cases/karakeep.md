# Karakeep (`karakeep`)

Written by `python tests/references/case_pages.py` from the references in `examples/karakeep/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/karakeep-app/karakeep |
| commit | c95ec8a7264289e7fd021a286f4ffb109bf689fd |
| licence | AGPL-3.0 (LICENSE, whole repository); MIT for tooling/tailwind (tooling/tailwind/package.json:11) |
| why | Self-hosted bookmark-everything monorepo (Turborepo + pnpm workspaces) combining a Next.js web app and Hono/tRPC REST API, background workers (Meilisearch, headless Chrome, OpenAI/Ollama, yt-dlp, monolith), Expo mobile app, Chrome/Firefox browser extension, CLI, MCP server, Astro landing site, and Docusaurus docs. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 82 |
| flows | 19 |
| flow steps | 129 |
| modules | 26 |
| entry points | 183 |
| routes joined to callers | 58 |
| external calls | 33 |
| stores | 38 |
| declared commands | 102 |
| proposed commands | 5 |
| environment variables | 258 |
| of which secret | 28 |
| logins | 16 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Karakeep | altro |  |  |  | Self-hosted bookmark-everything monorepo with a Next.js web app, Hono/tRPC API, background workers, Expo mobile app, browser extension, CLI, MCP server, marketing site, and documentation. | apps, packages, docs, tools, tooling, docker, kubernetes, scripts, .github, start-dev.sh, karakeep-linux.sh, package.json, pnpm-workspace.yaml, turbo.json | `[{"at": "package.json:3", "has": "\"name\": \"@karakeep/root\""}, {"at": "pnpm-workspace.yaml:1", "has": "packages:"}]` |  |  |  |  |  |  |
| Web app | applicazione |  | Karakeep | Browser | Next.js App Router web application serving the dashboard, reader, settings, admin panel, and authentication screens alongside the mounted API host. | apps/web, packages/shared-react | `[{"at": "apps/web/package.json:2", "has": "\"name\": \"@karakeep/web\""}, {"at": "apps/web/next.config.mjs:9", "has": "output: \"standalone\""}]` |  |  |  |  |  |  |
| HTTP API | servizio o API |  | Karakeep |  | Backend HTTP surface combining Hono REST v1 endpoints, tRPC procedures, Better Auth routes, payment webhooks, export endpoints, OpenAPI spec generation, and typed REST SDK. | apps/web/app/api, packages/api, packages/trpc, packages/open-api, packages/sdk | `[{"at": "apps/web/app/api/[[...route]]/route.ts:21", "has": "new Hono().basePath(\"/api\")"}, {"at": "packages/api/index.ts:88", "has": ".route(\"/trpc\", trpc)"}]` |  |  |  |  |  |  |
| Background workers | servizio o API |  | Karakeep |  | Long-running Node.js worker process executing 12 job queues, cron schedules for RSS feeds and backups, an import poller, health/metrics HTTP routes, and an optional stateless remote sandbox server. | apps/workers | `[{"at": "apps/workers/package.json:2", "has": "\"name\": \"@karakeep/workers\""}, {"at": "apps/workers/index.ts:163", "has": "async function main()"}]` |  |  |  |  |  |  |
| Mobile app | applicazione |  | Karakeep | Android device, iOS device | Expo and React Native mobile client with share-sheet capture, offline reading sync, MMKV query cache, Sentry telemetry, and RevenueCat subscriptions. | apps/mobile | `[{"at": "apps/mobile/package.json:2", "has": "\"name\": \"@karakeep/mobile\""}, {"at": "apps/mobile/app.config.js:11", "has": "name: \"Karakeep\""}]` |  |  |  |  |  |  |
| Browser extension | applicazione |  | Karakeep | Browser | Chrome and Firefox Manifest V3 browser extension for saving pages, SingleFile HTML capture, badge status caching, and tag/list assignment over tRPC. | apps/browser-extension | `[{"at": "apps/browser-extension/manifest.json:2", "has": "\"manifest_version\": 3"}, {"at": "apps/browser-extension/package.json:2", "has": "\"name\": \"@karakeep/browser-extension\""}]` |  |  |  |  |  |  |
| CLI | applicazione |  | Karakeep | Developer terminal | Commander command-line tool interacting with Karakeep over tRPC for bookmarks, lists, tags, highlights, assets, data dumps, and admin tasks. | apps/cli | `[{"at": "apps/cli/package.json:2", "has": "\"name\": \"@karakeep/cli\""}, {"at": "apps/cli/src/index.ts:60", "has": ".name(\"karakeep\")"}]` |  |  |  |  |  |  |
| MCP server | servizio o API |  | Karakeep | AI client | Model Context Protocol stdio server exposing Karakeep bookmark, list, tag, highlight, and asset tools backed by @karakeep/sdk. | apps/mcp | `[{"at": "apps/mcp/package.json:2", "has": "\"name\": \"@karakeep/mcp\""}, {"at": "apps/mcp/src/index.ts:11", "has": "serveStdio(createMcpServer)"}]` |  |  |  |  |  |  |
| Database | database |  | Karakeep | SQLite | Primary SQLite database (db.db) and Drizzle ORM schema/migrations storing users, sessions, bookmarks, assets, lists, tags, highlights, feeds, rules, webhooks, backups, imports, and subscriptions. | packages/db | `[{"at": "packages/db/drizzle.config.ts:12", "has": "dialect: \"sqlite\""}, {"at": "packages/db/drizzle.ts:22", "has": "export const db = drizzle(sqlite, { schema })"}]` |  |  |  |  |  |  |
| Shared platform and plugins | funzionalità |  | Karakeep |  | Shared Zod environment config, AI inference/embedding clients, plugin registry (Liteque/Restate queues, filesystem/S3 asset stores, memory/Redis rate limiters, Meilisearch search/vector stores), tracing, and event logging. | packages/shared, packages/shared-server, packages/plugins | `[{"at": "packages/shared/config.ts:725", "has": "const serverConfig:"}, {"at": "packages/shared-server/src/plugins.ts:16", "has": "export async function loadAllPlugins()"}]` |  |  |  |  |  |  |
| Marketing site | applicazione |  | Karakeep | Browser | Public Astro marketing website serving the homepage, apps directory, pricing page, release blog, RSS feed, and legal policies. | apps/landing | `[{"at": "apps/landing/package.json:2", "has": "\"name\": \"@karakeep/landing\""}, {"at": "apps/landing/astro.config.ts:34", "has": "export default defineConfig"}]` |  |  |  |  |  |  |
| Documentation site | applicazione |  | Karakeep | Browser | Docusaurus documentation portal hosting versioned self-hosting docs, end-user help guides, and generated OpenAPI reference pages. | docs | `[{"at": "docs/package.json:2", "has": "\"name\": \"@karakeep/docs\""}, {"at": "docs/docusaurus.config.ts:18", "has": "title: \"Karakeep\""}]` |  |  |  |  |  |  |
| Tests and developer tools | altro |  | Karakeep |  | Docker-backed E2E Vitest/Playwright suite, crawl/search benchmarks, seed-snapshot generator/applier, LLM model comparison CLI, workspace tooling presets, and local dev scripts. | packages/e2e_tests, packages/benchmarks, tools, tooling, scripts, start-dev.sh | `[{"at": "packages/e2e_tests/vitest.config.ts:13", "has": "globalSetup: [\"./setup/startContainers.ts\", \"./setup/seed.ts\"]"}, {"at": "start-dev.sh:67", "has": "pnpm run db:migrate"}]` |  |  |  |  |  |  |
| Deployment and CI | altro |  | Karakeep |  | Multi-stage Dockerfiles, Docker Compose stacks, Docker Bake, s6-overlay supervision, headless Chrome container image, Kustomize Kubernetes manifests, Linux bare-metal installer, and GitHub Actions workflows. | docker, kubernetes, .github, karakeep-linux.sh | `[{"at": "docker/Dockerfile:241", "has": "FROM aio_builder AS aio"}, {"at": "docker/docker-compose.yml:3", "has": "ghcr.io/karakeep-app/karakeep"}]` |  |  |  |  |  |  |
| Sign-in and registration screens | schermata |  | Web app | Browser | Authentication screens for email/password sign-in, Cloudflare Turnstile-protected sign-up, OIDC social login, invites, email verification, and password resets. | apps/web/app/signin, apps/web/app/signup, apps/web/app/forgot-password, apps/web/app/reset-password, apps/web/app/verify-email, apps/web/app/check-email, apps/web/app/invite, apps/web/app/logout, apps/web/components/signin, apps/web/components/signup, apps/web/lib/auth | `[{"at": "apps/web/app/signin/page.tsx:8", "has": "export default async function SignInPage"}, {"at": "apps/web/components/signup/SignUpForm.tsx:48", "has": "export default function SignUpForm"}]` | GET /signin, GET /signup, GET /forgot-password, GET /reset-password, GET /verify-email, GET /check-email, GET /invite/[token], GET /logout |  |  |  |  |  |
| Bookmarks dashboard | schermata |  | Web app | Browser | Main web workspace for creating, browsing, previewing, uploading, filtering, and searching bookmarks. | apps/web/app/page.tsx, apps/web/app/dashboard/bookmarks, apps/web/app/dashboard/favourites, apps/web/app/dashboard/archive, apps/web/app/dashboard/search, apps/web/app/dashboard/preview, apps/web/app/dashboard/@modal, apps/web/app/dashboard/cleanups, apps/web/components/dashboard | `[{"at": "apps/web/app/dashboard/bookmarks/page.tsx:14", "has": "export default async function BookmarksPage"}, {"at": "apps/web/app/dashboard/search/page.tsx:50", "has": "export default function SearchPage"}]` | GET /, GET /dashboard/bookmarks, GET /dashboard/favourites, GET /dashboard/archive, GET /dashboard/search, GET /dashboard/preview/[bookmarkId], GET /dashboard/cleanups |  |  |  |  |  |
| Lists, tags, highlights and feeds screens | schermata |  | Web app | Browser | Organization screens for manual/smart/shared lists, public list views, tags, highlights, and RSS feed views. | apps/web/app/dashboard/lists, apps/web/app/dashboard/tags, apps/web/app/dashboard/highlights, apps/web/app/dashboard/feeds, apps/web/app/public | `[{"at": "apps/web/app/dashboard/lists/page.tsx:17", "has": "export default async function ListsPage"}, {"at": "apps/web/app/public/lists/[listId]/page.tsx:1", "has": "import"}]` | GET /dashboard/lists, GET /dashboard/lists/[listId], GET /dashboard/tags, GET /dashboard/tags/[tagId], GET /dashboard/highlights, GET /dashboard/feeds/[feedId], GET /public/lists/[listId] |  |  |  |  |  |
| Reader screen | schermata |  | Web app | Browser | Distraction-free article reader supporting highlighting and reading progress tracking. | apps/web/app/reader | `[{"at": "apps/web/app/reader/[bookmarkId]/page.tsx:59", "has": "export default function ReaderViewPage"}]` | GET /reader/[bookmarkId] |  |  |  |  |  |
| Settings screens | schermata |  | Web app | Browser | User settings pages for API keys, AI prompts, RSS feeds, webhooks, rule engine, backups, import/export, broken links, assets, and Stripe billing. | apps/web/app/settings, apps/web/components/settings | `[{"at": "apps/web/app/settings/page.tsx:8", "has": "export default async function SettingsHomepage"}, {"at": "apps/web/components/settings/SubscriptionSettings.tsx:18", "has": "export default function SubscriptionSettings"}]` | GET /settings, GET /settings/preferences, GET /settings/ai, GET /settings/api-keys, GET /settings/assets, GET /settings/backups, GET /settings/broken-links, GET /settings/cleanups, GET /settings/feeds, GET /settings/import, GET /settings/import/[sessionId], GET /settings/info, GET /settings/reading, GET /settings/rules, GET /settings/stats, GET /settings/subscription, GET /settings/webhooks |  |  |  |  |  |
| Admin panel | schermata |  | Web app | Browser | Administrator console showing system statistics, user/quota controls, queue diagnostics, maintenance triggers, and GitHub latest-release check. | apps/web/app/admin, apps/web/components/admin | `[{"at": "apps/web/app/admin/page.tsx:5", "has": "export default async function AdminHomepage"}, {"at": "apps/web/app/admin/users/page.tsx:19", "has": "export default async function AdminUsersPage"}]` | GET /admin, GET /admin/overview, GET /admin/users, GET /admin/background_jobs, GET /admin/admin_tools |  |  |  |  |  |
| Web authentication service | autenticazione |  | Web app |  | Better Auth handler and API key authenticator enforcing rate limits, Cloudflare Turnstile checks, generic OIDC login, password hashing, and email notifications. | apps/web/server/auth.ts, apps/web/app/api/auth/[...all]/route.tsx, apps/web/server/api/client.ts, packages/trpc/auth.ts | `[{"at": "apps/web/app/api/auth/[...all]/route.tsx:4", "has": "return auth.handler(request)"}, {"at": "apps/web/server/auth.ts:421", "has": "export const auth = betterAuth("}]` | GET /api/auth/*, POST /api/auth/* |  |  |  |  |  |
| Web UI local settings cookie | entità |  | Web app | Browser | Browser cookie read and updated through Next.js Server Actions to store layout, grid columns, language, and display toggles. | apps/web/lib/userLocalSettings/userLocalSettings.ts, store:cookies/hoarder-user-local-settings | `[{"at": "apps/web/lib/userLocalSettings/userLocalSettings.ts:12", "has": "export async function getUserLocalSettings"}]` |  |  |  |  |  |  |
| tRPC API | servizio o API |  | HTTP API |  | Primary typed RPC layer exposing 19 routers (bookmarks, lists, tags, highlights, feeds, webhooks, rules, backups, importSessions, subscriptions, admin, apiKeys, assets, users, invites, prompts, publicBookmarks, config, problemReports). | packages/api/routes/trpc.ts, packages/trpc/routers, packages/trpc/models, packages/trpc/lib, packages/trpc/email.ts | `[{"at": "packages/api/routes/trpc.ts:15", "has": "endpoint: \"/api/trpc\""}, {"at": "packages/trpc/routers/_app.ts:22", "has": "export const appRouter = router("}]` | * /api/trpc/* |  |  |  |  |  |
| REST API v1 | servizio o API |  | HTTP API |  | OpenAPI-documented Hono REST API v1 translating HTTP endpoints onto tRPC callers with bearer API key scope enforcement. | packages/api/index.ts, packages/api/middlewares, packages/api/routes/bookmarks.ts, packages/api/routes/lists.ts, packages/api/routes/tags.ts, packages/api/routes/highlights.ts, packages/api/routes/assets.ts, packages/api/routes/feeds.ts, packages/api/routes/backups.ts, packages/api/routes/users.ts, packages/api/routes/admin.ts, packages/api/routes/rss.ts, packages/api/utils | `[{"at": "packages/api/index.ts:89", "has": ".route(\"/v1\", v1)"}, {"at": "packages/api/routes/bookmarks.ts:56", "has": ".post(\"/\", zValidator(\"json\", zNewBookmarkRequestSchema)"}]` | GET /api/v1/bookmarks, POST /api/v1/bookmarks, GET /api/v1/bookmarks/search, POST /api/v1/bookmarks/singlefile, GET /api/v1/lists, GET /api/v1/tags, GET /api/v1/highlights, POST /api/v1/assets, GET /api/v1/assets/:assetId, GET /api/v1/feeds, GET /api/v1/backups, GET /api/v1/users/me, PUT /api/v1/admin/users/:userId, GET /api/v1/rss/lists/:listId |  |  |  |  |  |
| Payment webhooks routes | servizio o API |  | HTTP API |  | Incoming webhook receivers verifying Stripe signatures and RevenueCat bearer tokens to sync subscription entitlements and user quotas. | packages/api/routes/webhooks.ts, packages/trpc/routers/subscriptions.ts, packages/trpc/lib/revenueCat.ts | `[{"at": "packages/api/routes/webhooks.ts:14", "has": ".post(\"/stripe\""}, {"at": "packages/api/routes/webhooks.ts:45", "has": ".post(\"/revenuecat\""}]` | POST /api/webhooks/stripe, POST /api/webhooks/revenuecat |  |  |  |  |  |
| Bookmark export route | servizio o API |  | HTTP API |  | Authenticated Next.js route handler exporting all user bookmarks and lists as JSON or Netscape HTML. | apps/web/app/api/bookmarks/export/route.tsx | `[{"at": "apps/web/app/api/bookmarks/export/route.tsx:23", "has": "export async function GET(request: NextRequest)"}]` | GET /api/bookmarks/export |  |  |  |  |  |
| Health, version, metrics and public routes | servizio o API |  | HTTP API |  | Operational health/version probes, bearer-protected Prometheus metrics, public asset serving, and well-known discovery endpoints. | packages/api/routes/health.ts, packages/api/routes/version.ts, packages/api/routes/metrics.ts, packages/api/routes/public.ts, packages/api/routes/public/assets.ts, apps/web/app/.well-known | `[{"at": "packages/api/routes/health.ts:9", "has": ".get(\"/\""}, {"at": "packages/api/routes/metrics.ts:26", "has": "const app = new Hono().get("}]` | GET /api/health, GET /api/version, GET /api/metrics, GET /api/public/assets/:assetId, GET /api/assets/:assetId, GET /.well-known/api-catalog, GET /.well-known/change-password, GET /.well-known/security.txt |  |  |  |  |  |
| Link crawler worker | coda |  | Background workers |  | Consumes link_crawler_queue and low_priority_crawler_queue to fetch pages via headless Chrome CDP or HTTP, run readability parsing, archive with monolith, capture screenshots/PDFs, and trigger downstream inference, video, and embedding jobs. | apps/workers/workers/crawlerWorker.ts, apps/workers/workers/crawler, apps/workers/workers/utils/browser.ts, apps/workers/workers/utils/html | `[{"at": "apps/workers/workers/crawlerWorker.ts:118", "has": "export class CrawlerWorker"}, {"at": "apps/workers/workers/utils/browser.ts:238", "has": "chromium.connectOverCDP"}]` |  |  |  |  |  |  |
| AI inference worker | coda |  | Background workers |  | Consumes openai_queue to run automatic tagging and summarization through OpenAI-compatible or Ollama models. | apps/workers/workers/inference | `[{"at": "apps/workers/workers/inference/inferenceWorker.ts:82", "has": "export class OpenAiWorker"}, {"at": "apps/workers/workers/inference/tagging.ts:273", "has": "inferenceClient.inferFromText"}]` |  |  |  |  |  |  |
| Search indexing worker | coda |  | Background workers |  | Consumes search_indexing_queue to upsert and delete bookmark documents in Meilisearch. | apps/workers/workers/searchWorker.ts | `[{"at": "apps/workers/workers/searchWorker.ts:24", "has": "export class SearchIndexingWorker"}]` |  |  |  |  |  |  |
| Embeddings worker | coda |  | Background workers |  | Consumes embeddings_queue to compute text embeddings via OpenAI or Ollama and index vectors in Meilisearch. | apps/workers/workers/embeddingsWorker.ts | `[{"at": "apps/workers/workers/embeddingsWorker.ts:32", "has": "export class EmbeddingsWorker"}, {"at": "apps/workers/workers/embeddingsWorker.ts:484", "has": "embeddingClient.generateEmbeddingFromText"}]` |  |  |  |  |  |  |
| Video download worker | coda |  | Background workers |  | Consumes video_worker_queue to download media from supported sites using yt-dlp locally or via remote sandbox. | apps/workers/workers/videoWorker.ts, apps/workers/workers/video | `[{"at": "apps/workers/workers/videoWorker.ts:34", "has": "export class VideoWorker"}, {"at": "apps/workers/workers/video/localVideoDownloader.ts:72", "has": "execa(\"yt-dlp\""}]` |  |  |  |  |  |  |
| Asset preprocessing worker | coda |  | Background workers |  | Consumes asset_preprocessing_queue to extract PDF text/thumbnails and run Tesseract or LLM OCR on images. | apps/workers/workers/assetPreprocessingWorker.ts, apps/workers/workers/assetPreprocessing, apps/workers/workers/utils/pdfSubprocess.ts | `[{"at": "apps/workers/workers/assetPreprocessingWorker.ts:52", "has": "export class AssetPreprocessingWorker"}]` |  |  |  |  |  |  |
| RSS feed refresh schedule | lavoro a orario |  | Background workers |  | Cron-scheduled job enqueueing enabled RSS/Atom feeds onto feed_queue and worker fetching feeds to create bookmarks for new entries. | apps/workers/workers/feedWorker.ts, apps/workers/workers/utils/feedParser.ts | `[{"at": "apps/workers/workers/feedWorker.ts:60", "has": "export const FeedRefreshingWorker = cron.schedule"}, {"at": "apps/workers/workers/feedWorker.ts:115", "has": "export class FeedWorker"}]` |  |  |  |  |  |  |
| Backup schedule and worker | lavoro a orario |  | Background workers |  | Cron-scheduled backup trigger and backup_queue consumer assembling downloadable ZIP archives of user bookmarks and assets. | apps/workers/workers/backupWorker.ts | `[{"at": "apps/workers/workers/backupWorker.ts:41", "has": "export const BackupSchedulingWorker = cron.schedule"}, {"at": "apps/workers/workers/backupWorker.ts:118", "has": "export class BackupWorker"}]` |  |  |  |  |  |  |
| Webhook delivery worker | coda |  | Background workers |  | Consumes webhook_queue to POST bookmark lifecycle events with bearer tokens and retries to user-registered webhook URLs. | apps/workers/workers/webhookWorker.ts | `[{"at": "apps/workers/workers/webhookWorker.ts:19", "has": "export class WebhookWorker"}, {"at": "apps/workers/workers/webhookWorker.ts:136", "has": "fetchWithProxy(url"}]` |  |  |  |  |  |  |
| Rule engine worker | coda |  | Background workers |  | Consumes rule_engine_queue to evaluate user automation rules and execute actions (tagging, listing, archiving, favouriting). | apps/workers/workers/ruleEngineWorker.ts | `[{"at": "apps/workers/workers/ruleEngineWorker.ts:20", "has": "export class RuleEngineWorker"}]` |  |  |  |  |  |  |
| Admin maintenance worker | coda |  | Background workers |  | Consumes admin_maintenance_queue for orphan asset tidying, HTML content migration, and over-quota bookmark purging. | apps/workers/workers/adminMaintenanceWorker.ts, apps/workers/workers/adminMaintenance | `[{"at": "apps/workers/workers/adminMaintenanceWorker.ts:17", "has": "export class AdminMaintenanceWorker"}]` |  |  |  |  |  |  |
| Import polling worker | coda |  | Background workers |  | Polling loop claiming pending rows from importStagingBookmarks to create bookmarks and enqueue low-priority crawls. | apps/workers/workers/importWorker.ts, apps/workers/workers/importBatchSelection.ts | `[{"at": "apps/workers/workers/importWorker.ts:104", "has": "export class ImportWorker"}]` |  |  |  |  |  |  |
| Remote sandbox HTTP server | servizio o API |  | Background workers |  | Workers Hono HTTP server serving health/metrics and, under SANDBOX_REMOTE_SERVER_ENABLED=true, isolated bearer-authenticated crawling, video download, PDF parsing, and OCR endpoints. | apps/workers/server.ts, apps/workers/metrics.ts, apps/workers/workers/sandbox | `[{"at": "apps/workers/server.ts:12", "has": ".get(\"/health\""}, {"at": "apps/workers/workers/sandbox/server.ts:244", "has": "export function buildSandboxRoutes"}]` | GET /health, GET /metrics, POST /sandbox/v1/probe-url, POST /sandbox/v1/fetch-page, POST /sandbox/v1/fetch-asset, POST /sandbox/v1/archive-page, POST /sandbox/v1/download-video, POST /sandbox/v1/process-pdf, POST /sandbox/v1/read-image-text |  |  |  |  |  |
| User and auth tables | entità |  | Database | Database | SQLite tables holding user profiles, OAuth/password accounts, Better Auth sessions, verification tokens, scoped API keys, and invite tokens. | packages/db/schema.ts, store:sqlite/user, store:sqlite/account, store:sqlite/session, store:sqlite/verificationToken, store:sqlite/apiKey, store:sqlite/invites | `[{"at": "packages/db/schema.ts:44", "has": "export const users = sqliteTable(\"user\""}, {"at": "packages/db/schema.ts:213", "has": "export const apiKeys = sqliteTable("}]` |  |  |  |  |  |  |
| Bookmark | entità |  | Database | Database | SQLite tables storing bookmarks, crawled link metadata/HTML, note texts, asset references, highlights, and reading progress. | packages/db/schema.ts, store:sqlite/bookmarks, store:sqlite/bookmarkLinks, store:sqlite/bookmarkTexts, store:sqlite/bookmarkAssets, store:sqlite/assets, store:sqlite/highlights, store:sqlite/userReadingProgress | `[{"at": "packages/db/schema.ts:236", "has": "export const bookmarks = sqliteTable("}, {"at": "packages/db/schema.ts:369", "has": "export const assets = sqliteTable("}]` |  |  |  |  |  |  |
| List and Tag | entità |  | Database | Database | SQLite tables storing manual/smart lists, bookmark-list memberships, collaborators, list invitations, tags, and bookmark-tag assignments. | packages/db/schema.ts, store:sqlite/bookmarkLists, store:sqlite/bookmarksInLists, store:sqlite/listCollaborators, store:sqlite/listInvitations, store:sqlite/bookmarkTags, store:sqlite/tagsOnBookmarks | `[{"at": "packages/db/schema.ts:561", "has": "export const bookmarkLists = sqliteTable("}, {"at": "packages/db/schema.ts:510", "has": "export const bookmarkTags = sqliteTable("}]` |  |  |  |  |  |  |
| Automation and sync records | entità |  | Database | Database | SQLite tables storing RSS feeds, imported entries, user webhooks, automation rules/actions, backup jobs, and bulk import staging sessions. | packages/db/schema.ts, store:sqlite/rssFeeds, store:sqlite/rssFeedImports, store:sqlite/webhooks, store:sqlite/ruleEngineRules, store:sqlite/ruleEngineActions, store:sqlite/backups, store:sqlite/importSessions, store:sqlite/importSessionBookmarks, store:sqlite/importStagingBookmarks | `[{"at": "packages/db/schema.ts:743", "has": "export const rssFeedsTable = sqliteTable("}, {"at": "packages/db/schema.ts:820", "has": "export const backupsTable = sqliteTable("}]` |  |  |  |  |  |  |
| Subscription | entità |  | Database | Database | SQLite tables persisting Stripe subscription state and RevenueCat in-app purchase entitlements. | packages/db/schema.ts, store:sqlite/subscriptions, store:sqlite/inAppSubscriptions | `[{"at": "packages/db/schema.ts:935", "has": "export const subscriptions = sqliteTable("}, {"at": "packages/db/schema.ts:983", "has": "export const inAppSubscriptions = sqliteTable("}]` |  |  |  |  |  |  |
| Job queues store | coda |  | Shared platform and plugins |  | Queue abstraction backed by Liteque SQLite (DATA_DIR/queue.db) by default or Restate durable services when configured. | packages/shared-server/src/queues.ts, packages/plugins/queue-liteque, packages/plugins/queue-restate | `[{"at": "packages/shared-server/src/queues.ts:93", "has": "export const LinkCrawlerQueue"}, {"at": "packages/plugins/queue-liteque/src/index.ts:66", "has": "queue.db"}]` |  |  |  |  |  |  |
| Asset file store | filesystem |  | Shared platform and plugins |  | Binary storage for screenshots, PDFs, uploaded files, monolith archives, videos, and backups on local disk (DATA_DIR/assets) or S3-compatible object storage. | packages/shared-server/src/assetdb.ts, packages/plugins/assetstore-filesystem, packages/plugins/assetstore-s3 | `[{"at": "packages/shared-server/src/assetdb.ts:35", "has": "export async function saveAsset"}, {"at": "packages/plugins/assetstore-filesystem/src/index.ts:32", "has": "async saveAsset"}]` |  |  |  |  |  |  |
| Mobile sign-in and setup screens | schermata |  | Mobile app | Android device, iOS device | Mobile screens for configuring the Karakeep server URL, testing connectivity, and signing in via email/password, OAuth web browser flow, or API key. | apps/mobile/app/signin.tsx, apps/mobile/app/server-address.tsx, apps/mobile/app/test-connection.tsx | `[{"at": "apps/mobile/app/signin.tsx:1", "has": "TextInputInstance"}, {"at": "apps/mobile/app/server-address.tsx:1", "has": "import"}]` |  |  |  |  |  |  |
| Mobile dashboard and reader screens | schermata |  | Mobile app | Android device, iOS device | Mobile tab screens for bookmarks, search, lists, tags, highlights, share-sheet ingestion, reader view, offline settings, and RevenueCat subscription purchase. | apps/mobile/app/dashboard, apps/mobile/app/sharing.tsx, apps/mobile/lib/purchases.ts | `[{"at": "apps/mobile/app/sharing.tsx:119", "has": "api.bookmarks.createBookmark.mutationOptions"}, {"at": "apps/mobile/app/dashboard/settings/subscription.tsx:145", "has": "Purchases.restorePurchases"}]` |  |  |  |  |  |  |
| Mobile offline cache | filesystem |  | Mobile app | Android device, iOS device | On-device MMKV storage and offline article sync cache holding settings, API credentials, query cache shards, and downloaded offline copies. | apps/mobile/lib/offlineCache.ts, apps/mobile/lib/offlineLibrary.ts, apps/mobile/lib/offlineSync.ts, apps/mobile/lib/offlineSyncEngine.ts, apps/mobile/lib/settings.ts | `[{"at": "apps/mobile/lib/offlineCache.ts:56", "has": "createMMKV("}, {"at": "apps/mobile/lib/offlineSync.ts:388", "has": "synchronizeOfflineCopies"}]` |  |  |  |  |  |  |
| Extension popup screens | schermata |  | Browser extension | Browser | Extension popup views for configuring server URL, exchanging credentials for an API key, saving the active tab, and editing tags, lists, and notes. | apps/browser-extension/index.html, apps/browser-extension/src/SavePage.tsx, apps/browser-extension/src/SignInPage.tsx, apps/browser-extension/src/OptionsPage.tsx, apps/browser-extension/src/ServerAddressPage.tsx, apps/browser-extension/src/BookmarkSavedPage.tsx | `[{"at": "apps/browser-extension/src/SavePage.tsx:28", "has": "export default function SavePage"}, {"at": "apps/browser-extension/src/SignInPage.tsx:39", "has": "export default function SignInPage"}]` |  |  |  |  |  |  |
| Extension background worker | funzionalità |  | Browser extension | Browser | MV3 background service worker handling context menus, keyboard shortcuts, tab badge state, SingleFile DOM capture, chrome.storage.sync settings, and tRPC client requests. | apps/browser-extension/src/background, apps/browser-extension/src/content-scripts, apps/browser-extension/src/utils | `[{"at": "apps/browser-extension/src/background/background.ts:84", "has": "chrome.contextMenus.create"}, {"at": "apps/browser-extension/src/utils/trpc.ts:101", "has": "${address}/api/trpc"}]` |  |  |  |  |  |  |
| CLI local config file | filesystem |  | CLI | Developer terminal | JSON config file at $XDG_CONFIG_HOME/karakeep/config.json storing the CLI server URL and API key. | apps/cli/src/lib/config.ts | `[{"at": "apps/cli/src/lib/config.ts:32", "has": "path.join(configHome, \"karakeep\", \"config.json\")"}]` |  |  |  |  |  |  |
| CI and release workflows | altro |  | Deployment and CI | Github Actions | GitHub Actions workflows running lint, format, typecheck, unit tests, Docker-backed E2E tests, OpenAPI drift check, Docker Bake image publishes, npm releases, Chrome image builds, browser extension zips, and Expo mobile releases. | .github/workflows | `[{"at": ".github/workflows/ci.yml:1", "has": "name: CI"}, {"at": ".github/workflows/docker.yml:44", "has": "docker/bake-action"}]` |  |  |  |  |  |  |
| User | attore | external |  |  | Signed-in person saving, searching, reading, organizing, and exporting bookmarks across web, mobile, and browser extension. |  | `[{"at": "apps/web/components/signin/CredentialsForm.tsx:37", "has": "CredentialsForm"}]` |  | apps/web/app/signin/page.tsx:8, apps/browser-extension/src/SavePage.tsx:28, apps/mobile/app/sharing.tsx:144 |  |  |  |  |
| Administrator | attore | external |  |  | Instance administrator managing users, storage quotas, background maintenance jobs, and instance updates. |  | `[{"at": "packages/api/middlewares/auth.ts:51", "has": "user.role !== \"admin\""}]` |  | apps/web/app/admin/users/page.tsx:19, packages/api/routes/admin.ts:13 |  |  |  |  |
| Developer | attore | external |  |  | Developer or power user operating the CLI, AI MCP client, local development stack, or pushing commits to trigger CI. |  | `[{"at": "apps/cli/src/index.ts:60", "has": ".name(\"karakeep\")"}]` |  | apps/cli/src/index.ts:59, start-dev.sh:67, .github/workflows/ci.yml:4 |  |  |  |  |
| Browser | dispositivo | external |  |  | Desktop or mobile web browser running the Next.js web app, marketing/docs sites, and the MV3 browser extension. |  | `[{"at": "apps/browser-extension/manifest.json:2", "has": "\"manifest_version\": 3"}]` |  | apps/web/app/layout.tsx:1, apps/browser-extension/manifest.json:2 |  |  |  |  |
| Android device | dispositivo | external |  |  | Android phone or tablet running the Karakeep Expo React Native app and share intent. |  | `[{"at": "apps/mobile/app.config.js:52", "has": "android: {"}]` |  | apps/mobile/app.config.js:52, .github/workflows/android.yml:40 |  |  |  |  |
| iOS device | dispositivo | external |  |  | iPhone or iPad running the Karakeep Expo React Native app and iOS share extension. |  | `[{"at": "apps/mobile/app.config.js:23", "has": "ios: {"}]` |  | apps/mobile/app.config.js:23, .github/workflows/ios.yml:29 |  |  |  |  |
| Developer terminal | dispositivo | external |  |  | Local terminal shell invoking the Karakeep CLI binary. |  | `[{"at": "apps/cli/src/index.ts:60", "has": ".name(\"karakeep\")"}]` |  | apps/cli/package.json:10, apps/cli/src/index.ts:59 |  |  |  |  |
| AI client | dispositivo | external |  |  | Host AI assistant process communicating with Karakeep MCP server over stdio. |  | `[{"at": "apps/mcp/src/index.ts:11", "has": "serveStdio(createMcpServer)"}]` |  | apps/mcp/src/index.ts:11, apps/mcp/README.md:1 |  |  |  |  |
| SQLite | database | external |  |  | Embedded SQLite engine storing both the main application database (db.db) and default Liteque job queue (queue.db). |  | `[{"at": "packages/db/sqlite.ts:16", "has": "new Database("}]` |  | packages/db/drizzle.config.ts:12, packages/db/sqlite.ts:16, packages/plugins/queue-liteque/src/index.ts:66 | sqlite | provider | embedded relational database engine | local file access via better-sqlite3 |
| Meilisearch | database | external |  |  | Search engine indexing bookmark text and embedding vectors for keyword and semantic search. |  | `[{"at": "docker/docker-compose.yml:33", "has": "getmeili/meilisearch"}]` |  | docker/docker-compose.yml:32, packages/plugins/search-meilisearch/src/index.ts:2, packages/plugins/vectorstore-meilisearch/src/index.ts:2 | meilisearch | provider | full-text and vector search engine | HTTP API calls via meilisearch client |
| Headless Chrome | servizio o API | external |  |  | Dedicated headless Google Chrome / Chromium container exposing CDP on port 9222 for page rendering, screenshots, and PDF capture. |  | `[{"at": "apps/workers/workers/utils/browser.ts:238", "has": "chromium.connectOverCDP"}]` |  | docker/docker-compose.yml:22, docker/chrome/Dockerfile:1, apps/workers/workers/utils/browser.ts:238 |  | provider | headless browser for crawling, screenshots and PDFs | Chrome DevTools Protocol over HTTP/WebSocket via patchright |
| Openai | servizio o API | external |  |  | OpenAI or OpenAI-compatible API used for automatic bookmark tagging, summarization, LLM OCR, and text embeddings. |  | `[{"at": "packages/shared/inference.ts:202", "has": "new OpenAI("}]` |  | packages/shared/inference.ts:2, packages/shared/config.ts:71 | openai | provider | LLM inference and embedding provider | HTTPS API calls via openai SDK |
| Ollama | servizio o API | external |  |  | Local or self-hosted Ollama server providing alternative text/vision inference and embeddings. |  | `[{"at": "packages/shared/inference.ts:470", "has": "new Ollama("}]` |  | packages/shared/inference.ts:1, packages/shared/config.ts:82 | ollama | provider | self-hosted LLM inference and embedding provider | HTTP API calls via ollama SDK |
| Stripe | gateway | external |  |  | Payment processor handling web Checkout sessions, customer billing portal redirects, subscription sync, and webhook events. |  | `[{"at": "packages/trpc/routers/subscriptions.ts:546", "has": "stripe.checkout.sessions.create"}]` |  | packages/trpc/routers/subscriptions.ts:39, packages/api/routes/webhooks.ts:14 | stripe | provider | web subscription billing processor | API calls, browser redirects, and signed webhooks |
| RevenueCat | gateway | external |  |  | Subscription platform syncing iOS App Store and Google Play in-app entitlements with Karakeep. |  | `[{"at": "packages/trpc/lib/revenueCat.ts:12", "has": "https://api.revenuecat.com"}]` |  | apps/mobile/lib/purchases.ts:3, packages/trpc/lib/revenueCat.ts:12, packages/api/routes/webhooks.ts:45 | revenuecat | provider | mobile in-app subscription provider | mobile SDK purchases, REST API queries, and webhooks |
| Cloudflare Turnstile | autenticazione | external |  |  | Optional CAPTCHA challenge verified server-side during account registration. |  | `[{"at": "packages/trpc/lib/turnstile.ts:34", "has": "challenges.cloudflare.com/turnstile/v0/siteverify"}]` |  | apps/web/components/signup/SignUpForm.tsx:3, packages/trpc/lib/turnstile.ts:34 | cloudflare.turnstile | provider | bot protection on sign-up | client widget and server-side siteverify POST |
| Custom OIDC provider | autenticazione | external |  |  | Self-configured external OIDC provider connected via Better Auth genericOAuth plugin. |  | `[{"at": "packages/shared/config.ts:61", "has": "OAUTH_WELLKNOWN_URL"}]` |  | apps/web/server/auth.ts:12, packages/shared/config.ts:61 |  | provider | optional external OAuth/OIDC identity provider | OIDC discovery, browser redirects, and token exchange |
| SMTP mail server | servizio o API | external |  |  | External SMTP relay delivering email verification links, password reset links, and user problem reports. |  | `[{"at": "packages/trpc/email.ts:1", "has": "import { createTransport } from \"nodemailer\""}]` |  | packages/trpc/email.ts:1, packages/shared/config.ts:222 |  | provider | outgoing transactional e-mail | SMTP protocol via nodemailer |
| AWS S3 | servizio o API | external |  |  | Optional AWS S3 or S3-compatible object store (e.g., Garage in tests) storing bookmark binary assets and backups. |  | `[{"at": "packages/plugins/assetstore-s3/src/index.ts:67", "has": "new PutObjectCommand"}]` |  | packages/plugins/assetstore-s3/src/index.ts:10, packages/shared/config.ts:234 | aws.s3 | provider | optional S3-compatible asset object storage | S3 HTTP API via @aws-sdk/client-s3 |
| Redis | database | external |  |  | Optional Redis server backing atomic Lua sliding-window rate limits across web instances. |  | `[{"at": "packages/plugins/ratelimit-redis/src/index.ts:157", "has": "createClient("}]` |  | packages/plugins/ratelimit-redis/src/index.ts:2, packages/shared/config.ts:276 | redis | provider | optional distributed rate-limiting store | TCP protocol via node-redis client |
| Restate | coda | external |  |  | Optional Restate runtime replacing SQLite Liteque for durable distributed worker queues. |  | `[{"at": "packages/plugins/queue-restate/src/env.ts:13", "has": "RESTATE_INGRESS_ADDR"}]` |  | packages/plugins/queue-restate/src/index.ts:3, packages/plugins/queue-restate/src/env.ts:13 |  | provider | optional durable job queue runtime | HTTP ingress/admin API and service invocation via @restatedev/restate-sdk |
| OpenTelemetry Collector | servizio o API | external |  |  | External OTLP receiver ingesting OpenTelemetry traces and structured event logs from web and workers. |  | `[{"at": "packages/shared-server/src/tracing.ts:73", "has": "new OTLPTraceExporter"}]` |  | packages/shared-server/src/tracing.ts:73, packages/shared-server/src/eventLogger.ts:95 | otel-collector | provider | optional distributed tracing and log export sink | OTLP HTTP export |
| Sentry | servizio o API | external |  |  | Error tracking service initialized in the Expo mobile app and uploaded with source maps on release builds. |  | `[{"at": "apps/mobile/app/_layout.tsx:25", "has": "Sentry.init("}]` |  | apps/mobile/app/_layout.tsx:25, apps/mobile/app.config.js:118 | sentry | provider | mobile crash and error monitoring | HTTPS event submission via @sentry/react-native |
| Prometheus | servizio o API | external |  |  | Monitoring system scraping Prometheus-formatted metrics from the web API and workers server. |  | `[{"at": "packages/api/routes/metrics.ts:29", "has": "printMetrics"}]` |  | packages/api/routes/metrics.ts:26, apps/workers/server.ts:16 | prometheus | provider | metrics scraper | HTTP scrape of /api/metrics and worker /metrics with bearer token |
| GitHub | servizio o API | external |  |  | GitHub Releases API queried by the web app for update checks and GitHub Container Registry hosting published images. |  | `[{"at": "apps/web/components/admin/BasicStats.tsx:11", "has": "api.github.com/repos/karakeep-app/karakeep/releases/latest"}]` |  | apps/web/components/admin/BasicStats.tsx:11, apps/web/components/shared/sidebar/SidebarVersion.tsx:30, .github/workflows/docker.yml:35 | github | provider | release metadata API and container registry | HTTPS REST reads and GHCR container pushes |
| Github Actions | servizio o API | external |  |  | CI/CD platform executing lint, typecheck, unit/E2E tests, Docker Bake builds, and npm/mobile/extension publishes. |  | `[{"at": ".github/workflows/ci.yml:20", "has": "runs-on: ubuntu-latest"}]` |  | .github/workflows/ci.yml:20, .github/workflows/docker.yml:17 | github.actions | provider | CI/CD automation runner | workflow execution triggered by git pushes, pull requests, tags, and releases |
| External web pages and RSS feeds | servizio o API | external |  |  | Third-party websites, video platforms, and RSS/Atom feeds fetched by Karakeep workers when saving links or refreshing subscriptions. |  | `[{"at": "apps/workers/workers/feedWorker.ts:203", "has": "fetchWithProxy(feed.url"}]` |  | apps/workers/workers/crawler/localCrawler.ts:225, apps/workers/workers/feedWorker.ts:203, apps/workers/workers/video/localVideoDownloader.ts:72 |  | piattaforma di integrazione | content sources crawled and polled for bookmarks | outbound HTTP/HTTPS fetches, headless browser visits, yt-dlp, and monolith |
| User webhook endpoints | servizio o API | external |  |  | External user-configured HTTP endpoints notified when bookmarks are created, edited, crawled, or deleted. |  | `[{"at": "apps/workers/workers/webhookWorker.ts:136", "has": "fetchWithProxy(url"}]` |  | apps/workers/workers/webhookWorker.ts:136 |  | piattaforma di integrazione | downstream automation receivers | outbound HTTP POST JSON payloads with retries |

## 4. Flows

### Account registration and email verification

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Sign-in and registration screens, Web authentication service, Cloudflare Turnstile, User and auth tables, SMTP mail server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign-in and registration screens | Sign-up form submission on /signup |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User and auth tables | User account and session persisted in SQLite |
| external message | SMTP mail server | Verification email sent if required |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Sign-in and registration screens | name, email, password, and optional Turnstile token | attiva | apps/web/components/signup/SignUpForm.tsx:123 | signUp( |
| 2 | Sign-in and registration screens | Web authentication service | POST /api/auth/sign-up/email | chiama | apps/web/lib/auth/client.ts:125 | authClient.signUp.email |
| 3 | Web authentication service | Cloudflare Turnstile | CAPTCHA token for verification when configured | chiama | apps/web/server/auth.ts:305 | verifyTurnstileToken( |
| 4 | Web authentication service | User and auth tables | new user, hashed password account, and session row | scrive | apps/web/server/auth.ts:421 | betterAuth( |
| 5 | Web authentication service | SMTP mail server | verification email when EMAIL_VERIFICATION_REQUIRED is enabled | chiama | packages/trpc/email.ts:95 | transporter.sendMail |

### Sign-in via credentials or OIDC

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Sign-in and registration screens, Web authentication service, Custom OIDC provider, User and auth tables, Bookmarks dashboard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign-in and registration screens | Credentials form or SSO button on /signin |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User and auth tables | Session recorded |
| shown value | Bookmarks dashboard | Authenticated dashboard rendered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Sign-in and registration screens | email/password or OIDC provider click | attiva | apps/web/components/signin/SignInProviderButton.tsx:19 | signIn(provider.id |
| 2 | Sign-in and registration screens | Web authentication service | sign-in request (/api/auth/sign-in/email or /api/auth/sign-in/social) | chiama | apps/web/lib/auth/client.ts:97 | authClient.signIn.email |
| 3 | Web authentication service | Custom OIDC provider | OIDC authorization redirect and token exchange when using SSO | chiama | apps/web/server/auth.ts:613 | genericOAuth |
| 4 | User and auth tables | Web authentication service | user record and password hash | legge | apps/web/server/auth.ts:463 | verifyPasswordHash |
| 5 | Web authentication service | User and auth tables | new session token row | scrive | apps/web/server/auth.ts:421 | betterAuth( |
| 6 | Web authentication service | Bookmarks dashboard | authenticated session cookie and redirect | trasferisce | apps/web/app/signin/page.tsx:21 | redirect(redirectUrl) |

### API key exchange and bearer authentication

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale, tecnico |
| nodes | User, Extension popup screens, Mobile sign-in and setup screens, tRPC API, Web authentication service, User and auth tables |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Extension popup screens | Sign-in form in browser extension |
| controllo dell'interfaccia | Mobile sign-in and setup screens | Sign-in screen in mobile app |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User and auth tables | API key created and verified on subsequent requests |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Extension popup screens | email and password or existing API key | attiva | apps/browser-extension/src/SignInPage.tsx:84 | login({ |
| 2 | User | Mobile sign-in and setup screens | server address and login credentials | attiva | apps/mobile/app/signin.tsx:94 | mutate: login |
| 3 | Extension popup screens | tRPC API | apiKeys.exchange or apiKeys.validate call | chiama | apps/browser-extension/src/SignInPage.tsx:51 | api.apiKeys.exchange |
| 4 | Mobile sign-in and setup screens | tRPC API | apiKeys.exchange call for mobile API key | chiama | apps/mobile/app/signin.tsx:96 | api.apiKeys.exchange |
| 5 | tRPC API | User and auth tables | hashed scoped API key row | scrive | packages/trpc/auth.ts:73 | .insert(apiKeys) |
| 6 | User and auth tables | Web authentication service | API key hash and scopes for bearer validation | legge | packages/trpc/auth.ts:118 | apiKeys.findFirst |

### Bookmark creation from web, extension, mobile, and CLI

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Developer, Bookmarks dashboard, Extension popup screens, Mobile dashboard and reader screens, CLI, tRPC API, Bookmark, Job queues store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bookmarks dashboard | New bookmark input or dropzone |
| controllo dell'interfaccia | Extension popup screens | Extension popup save action |
| evento del sistema operativo | Mobile dashboard and reader screens | Android/iOS share intent |
| comando | CLI | karakeep bookmarks add |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Bookmark | Bookmark stored in SQLite |
| queued job | Job queues store | Crawl and indexing jobs enqueued |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Bookmarks dashboard | URL, note, or uploaded file | attiva | apps/web/components/dashboard/UploadDropzone.tsx:19 | createBookmark |
| 2 | User | Extension popup screens | active browser tab URL and optional SingleFile capture | attiva | apps/browser-extension/src/SavePage.tsx:156 | createBookmark( |
| 3 | User | Mobile dashboard and reader screens | shared URL or file via OS share sheet | attiva | apps/mobile/app/sharing.tsx:119 | api.bookmarks.createBookmark |
| 4 | Developer | CLI | karakeep bookmarks add command | attiva | apps/cli/src/commands/bookmarks.ts:155 | .command("add") |
| 5 | Bookmarks dashboard | tRPC API | bookmarks.createBookmark mutation | chiama | apps/web/components/dashboard/UploadDropzone.tsx:19 | useCreateBookmarkWithPostHook |
| 6 | Extension popup screens | tRPC API | bookmarks.createBookmark over /api/trpc | chiama | apps/browser-extension/src/utils/trpc.ts:101 | /api/trpc |
| 7 | Mobile dashboard and reader screens | tRPC API | bookmarks.createBookmark over /api/trpc | chiama | apps/mobile/app/sharing.tsx:119 | createBookmark.mutationOptions |
| 8 | CLI | tRPC API | bookmarks.createBookmark with bearer API key | chiama | apps/cli/src/commands/bookmarks.ts:197 | api.bookmarks.createBookmark |
| 9 | tRPC API | Bookmark | bookmark and link/text/asset rows | scrive | packages/trpc/routers/bookmarks.ts:365 | .insert(bookmarks) |
| 10 | tRPC API | Job queues store | link crawl, search indexing, rule engine, and webhook jobs | scrive | packages/trpc/routers/bookmarks.ts:509 | LinkCrawlerQueue |

### Link crawling, archiving, and media extraction

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Job queues store, Link crawler worker, Video download worker, Asset preprocessing worker, Headless Chrome, External web pages and RSS feeds, Asset file store, AWS S3, Bookmark |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Link crawler worker | Job dequeued from link_crawler_queue or low_priority_crawler_queue |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Bookmark | Crawled title, description, content, and status updated |
| stored file | Asset file store | Captured media and archive assets persisted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Job queues store | Link crawler worker | link crawl job | attiva | apps/workers/index.ts:41 | CrawlerWorker.build(LinkCrawlerQueue) |
| 2 | Link crawler worker | Headless Chrome | CDP navigation, screenshot, and PDF capture | chiama | apps/workers/workers/utils/browser.ts:238 | connectOverCDP |
| 3 | Link crawler worker | External web pages and RSS feeds | HTTP fetch, page load, and monolith full-page archive | chiama | apps/workers/workers/crawler/localCrawler.ts:171 | "monolith" |
| 4 | Link crawler worker | Asset file store | screenshots, banners, PDFs, and archived HTML | scrive | apps/workers/workers/crawlerWorker.ts:1239 | await saveAsset({ |
| 5 | Asset file store | AWS S3 | S3 PutObject upload when S3 asset store is enabled | scrive | packages/plugins/assetstore-s3/src/index.ts:67 | PutObjectCommand |
| 6 | Link crawler worker | Bookmark | extracted metadata, readable HTML, and asset links | scrive | apps/workers/workers/crawlerWorker.ts:636 | .run() |
| 7 | Link crawler worker | Job queues store | AI inference, embeddings, video download, and asset preprocessing jobs | scrive | apps/workers/workers/crawlerWorker.ts:1194 | VideoWorkerQueue.enqueue |
| 8 | Job queues store | Video download worker | video download job | attiva | apps/workers/index.ts:73 | VideoWorker.build() |
| 9 | Video download worker | External web pages and RSS feeds | yt-dlp media fetch | chiama | apps/workers/workers/video/localVideoDownloader.ts:72 | execa("yt-dlp" |
| 10 | Job queues store | Asset preprocessing worker | PDF extraction and image OCR job | attiva | apps/workers/index.ts:86 | AssetPreprocessingWorker.build() |
| 11 | Asset preprocessing worker | Job queues store | follow-up inference and embedding jobs | scrive | apps/workers/workers/assetPreprocessingWorker.ts:486 | EmbeddingsQueue.enqueue |

### AI auto-tagging, summarization, and semantic embeddings

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Job queues store, AI inference worker, Embeddings worker, Openai, Ollama, Bookmark, List and Tag, Meilisearch |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | AI inference worker | Job dequeued from openai_queue |
| messaggio | Embeddings worker | Job dequeued from embeddings_queue |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | List and Tag | AI tags stored |
| state change | Bookmark | Summary stored |
| state change | Meilisearch | Vector index updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Job queues store | AI inference worker | tagging or summarization job | attiva | apps/workers/workers/inference/inferenceWorker.ts:89 | OpenAIQueue |
| 2 | Bookmark | AI inference worker | bookmark text or image content | legge | apps/workers/workers/inference/tagging.ts:642 | fetchBookmark(bookmarkId) |
| 3 | AI inference worker | Openai | chat completion prompt for tags or summary | chiama | packages/shared/inference.ts:202 | new OpenAI( |
| 4 | AI inference worker | Ollama | local chat inference request when OLLAMA_BASE_URL is set | chiama | packages/shared/inference.ts:470 | new Ollama( |
| 5 | AI inference worker | List and Tag | AI-generated tags attached to bookmark | scrive | apps/workers/workers/inference/tagging.ts:496 | .insert(tagsOnBookmarks) |
| 6 | AI inference worker | Bookmark | generated summary | scrive | apps/workers/workers/inference/summarize.ts:184 | .update(bookmarks) |
| 7 | Job queues store | Embeddings worker | embedding generation job | attiva | apps/workers/index.ts:51 | EmbeddingsWorker.build() |
| 8 | Embeddings worker | Openai | text chunks for vector embedding | chiama | apps/workers/workers/embeddingsWorker.ts:484 | generateEmbeddingFromText |
| 9 | Embeddings worker | Meilisearch | bookmark vector embeddings upsert | scrive | apps/workers/workers/embeddingsWorker.ts:392 | vectorStoreClient.addVectors |

### Full-text and semantic bookmark search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | User, Bookmarks dashboard, tRPC API, Job queues store, Search indexing worker, Bookmark, Meilisearch |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bookmarks dashboard | Search bar query on /dashboard/search |
| messaggio | Search indexing worker | Job dequeued from search_indexing_queue |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Meilisearch | Search index kept in sync |
| shown value | Bookmarks dashboard | Matching bookmarks rendered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Job queues store | Search indexing worker | index or delete bookmark job | attiva | apps/workers/index.ts:62 | SearchIndexingWorker.build() |
| 2 | Bookmark | Search indexing worker | bookmark fields and text for indexing | legge | apps/workers/workers/searchWorker.ts:69 | bookmarks.findFirst |
| 3 | Search indexing worker | Meilisearch | indexed bookmark documents or deletions | scrive | apps/workers/workers/searchWorker.ts:139 | searchClient.deleteDocuments |
| 4 | User | Bookmarks dashboard | search query and filters | attiva | apps/web/components/dashboard/search/SearchInput.tsx:165 | doSearch(term) |
| 5 | Bookmarks dashboard | tRPC API | bookmarks.searchBookmarks query | chiama | apps/web/lib/hooks/bookmark-search.ts:152 | api.bookmarks.searchBookmarks |
| 6 | Meilisearch | tRPC API | ranked matching bookmark IDs | legge | packages/trpc/routers/bookmarks.ts:1101 | getSearchClient() |
| 7 | Bookmark | tRPC API | hydrated bookmark records | legge | packages/trpc/models/bookmarks.ts:431 | static async loadMulti |
| 8 | tRPC API | Bookmarks dashboard | paginated search results | trasferisce | packages/trpc/routers/bookmarks.ts:1275 | nextCursor: hasMore |

### Web subscription checkout and Stripe webhooks

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale, operativo |
| nodes | User, Settings screens, tRPC API, Payment webhooks routes, Stripe, Subscription, User and auth tables |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings screens | Upgrade or Manage Billing button on /settings/subscription |
| rotta | Payment webhooks routes | POST /api/webhooks/stripe |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Subscription | Subscription record synchronized |
| state change | User and auth tables | Paid or free tier quotas applied |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Settings screens | click to upgrade plan or open billing portal | attiva | apps/web/components/settings/SubscriptionSettings.tsx:282 | createCheckoutSession.mutate |
| 2 | Settings screens | tRPC API | subscriptions.createCheckoutSession or createPortalSession | chiama | apps/web/components/settings/SubscriptionSettings.tsx:47 | api.subscriptions.createCheckoutSession |
| 3 | tRPC API | Stripe | customer creation and Checkout/Portal session request | chiama | packages/trpc/routers/subscriptions.ts:546 | stripe.checkout.sessions.create |
| 4 | Stripe | Payment webhooks routes | signed subscription lifecycle webhook POST /api/webhooks/stripe | chiama | packages/api/routes/webhooks.ts:14 | .post("/stripe" |
| 5 | Payment webhooks routes | tRPC API | subscriptions.handleWebhook verification and sync | chiama | packages/api/routes/webhooks.ts:24 | handleWebhook |
| 6 | Stripe | tRPC API | latest subscription status via stripe.subscriptions.list | legge | packages/trpc/routers/subscriptions.ts:164 | stripe.subscriptions.list |
| 7 | tRPC API | Subscription | upserted Stripe subscription tier and billing period | scrive | packages/trpc/routers/subscriptions.ts:118 | syncStripeDataToDatabase |
| 8 | tRPC API | User and auth tables | updated user bookmark/storage quotas | scrive | packages/trpc/lib/subscriptionEntitlements.ts:56 | .update(users) |

### Mobile in-app purchase and RevenueCat webhook sync

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale, operativo |
| nodes | User, Mobile dashboard and reader screens, RevenueCat, Payment webhooks routes, tRPC API, Subscription |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Mobile dashboard and reader screens | Subscription purchase screen in mobile app |
| rotta | Payment webhooks routes | POST /api/webhooks/revenuecat |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Subscription | In-app entitlement persisted and user quotas updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Mobile dashboard and reader screens | in-app subscription purchase or restore | attiva | apps/mobile/app/dashboard/settings/subscription.tsx:145 | Purchases.restorePurchases |
| 2 | Mobile dashboard and reader screens | RevenueCat | identified purchase via react-native-purchases SDK | chiama | apps/mobile/lib/purchases.ts:21 | Purchases.configure |
| 3 | RevenueCat | Payment webhooks routes | bearer-authenticated entitlement event POST /api/webhooks/revenuecat | chiama | packages/api/routes/webhooks.ts:45 | .post("/revenuecat" |
| 4 | Payment webhooks routes | tRPC API | subscriptions.handleRevenueCatWebhook | chiama | packages/api/routes/webhooks.ts:50 | handleRevenueCatWebhook |
| 5 | RevenueCat | tRPC API | authoritative customer entitlement state from api.revenuecat.com | legge | packages/trpc/lib/revenueCat.ts:184 | REVENUECAT_API_ORIGIN |
| 6 | tRPC API | Subscription | upserted inAppSubscriptions entitlement row | scrive | packages/trpc/lib/revenueCat.ts:323 | .insert(inAppSubscriptions) |

### Bookmark export and scheduled ZIP backups

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, operativo |
| nodes | User, Settings screens, Bookmark export route, tRPC API, Job queues store, Backup schedule and worker, Bookmark, Automation and sync records, Asset file store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings screens | Export button or Create Backup button |
| orario | Backup schedule and worker | node-cron schedule in BackupSchedulingWorker |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Bookmark export route | Downloadable JSON or Netscape HTML file |
| stored file | Asset file store | ZIP backup archive stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Settings screens | export click or manual backup trigger | attiva | apps/web/components/settings/BackupSettings.tsx:463 | triggerBackup() |
| 2 | Settings screens | Bookmark export route | GET /api/bookmarks/export?format=json\|netscape | chiama | apps/web/components/settings/ImportExport.tsx:67 | /api/bookmarks/export |
| 3 | Bookmark | Bookmark export route | all user bookmarks and owned list memberships | legge | apps/web/app/api/bookmarks/export/route.tsx:38 | caller.bookmarks.getBookmarks |
| 4 | Settings screens | tRPC API | backups.triggerBackup mutation | chiama | apps/web/components/settings/BackupSettings.tsx:445 | api.backups.triggerBackup |
| 5 | tRPC API | Job queues store | backup job enqueued on backup_queue | scrive | packages/trpc/models/backups.ts:68 | BackupQueue.enqueue |
| 6 | Backup schedule and worker | Job queues store | scheduled periodic backup jobs | scrive | apps/workers/workers/backupWorker.ts:91 | BackupQueue.enqueue |
| 7 | Job queues store | Backup schedule and worker | backup job execution | attiva | apps/workers/index.ts:103 | BackupWorker.build() |
| 8 | Backup schedule and worker | Asset file store | ZIP backup archive file | scrive | apps/workers/workers/backupWorker.ts:266 | saveAssetFromFile |
| 9 | Backup schedule and worker | Automation and sync records | backup status and asset ID updated | scrive | apps/workers/workers/backupWorker.ts:150 | backup.update |

### Bulk bookmark import session

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, operativo |
| nodes | User, Settings screens, tRPC API, Automation and sync records, Import polling worker, Bookmark, Job queues store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings screens | Import upload on /settings/import |
| avvio di un processo | Import polling worker | 5-second polling loop in ImportWorker |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Bookmark | Imported bookmarks created and queued for crawling |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Settings screens | Pocket, Omnivore, Linkwarden, HTML, or JSON export file | attiva | apps/web/components/settings/ImportExport.tsx:205 | onFileSelect(file) |
| 2 | Settings screens | tRPC API | importSessions creation and staged bookmark items | chiama | apps/web/lib/hooks/useImportSessions.ts:18 | api.importSessions.createImportSession |
| 3 | tRPC API | Automation and sync records | importSessions and pending importStagingBookmarks rows | scrive | packages/trpc/models/importSessions.service.ts:28 | this.repo.create |
| 4 | Automation and sync records | Import polling worker | claimed pending staged bookmark batch | legge | apps/workers/workers/importWorker.ts:211 | importStagingBookmarks |
| 5 | Import polling worker | Bookmark | imported bookmarks and list attachments | scrive | apps/workers/workers/importWorker.ts:428 | caller.bookmarks.createBookmark |
| 6 | Import polling worker | Job queues store | low-priority crawl jobs | scrive | apps/workers/workers/importWorker.ts:388 | crawlPriority: "low" |

### Mobile offline reading synchronization

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, tecnico |
| nodes | User, Mobile dashboard and reader screens, tRPC API, Bookmark, Mobile offline cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Mobile dashboard and reader screens | Offline sync refresh in mobile app |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Mobile offline cache | Bookmarks cached on device for offline reading |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Mobile dashboard and reader screens | offline list/article selection or sync refresh | attiva | apps/mobile/app/dashboard/settings/offline.tsx:316 | refreshOfflineDownloads({ force: true }) |
| 2 | Mobile dashboard and reader screens | tRPC API | bookmarks.getBookmarks and bookmarks.getBookmark queries | chiama | apps/mobile/lib/offlineSync.ts:194 | client.bookmarks.getBookmarks.query |
| 3 | Bookmark | tRPC API | bookmark metadata and HTML content | legge | apps/mobile/lib/offlineSync.ts:396 | client.bookmarks.getBookmark.query |
| 4 | Mobile dashboard and reader screens | Mobile offline cache | synchronized offline article copies and MMKV query shards | scrive | apps/mobile/lib/offlineSync.ts:388 | synchronizeOfflineCopies |

### Scheduled RSS feed ingestion

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | RSS feed refresh schedule, Automation and sync records, Job queues store, External web pages and RSS feeds, tRPC API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | RSS feed refresh schedule | node-cron schedule in FeedRefreshingWorker |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Automation and sync records | Feed sync state recorded and new items imported as bookmarks |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Automation and sync records | RSS feed refresh schedule | enabled RSS feed subscriptions | legge | apps/workers/workers/feedWorker.ts:65 | rssFeedsTable.findMany |
| 2 | RSS feed refresh schedule | Job queues store | hourly feed fetch jobs on feed_queue | scrive | apps/workers/workers/feedWorker.ts:94 | FeedQueue.enqueue |
| 3 | Job queues store | RSS feed refresh schedule | feed fetch job execution | attiva | apps/workers/index.ts:80 | FeedWorker.build() |
| 4 | RSS feed refresh schedule | External web pages and RSS feeds | HTTP GET of RSS/Atom XML feed | chiama | apps/workers/workers/feedWorker.ts:203 | fetchWithProxy(feed.url |
| 5 | RSS feed refresh schedule | tRPC API | bookmarks.createBookmark for each new feed item | chiama | apps/workers/workers/feedWorker.ts:304 | trpcClient.bookmarks.createBookmark |
| 6 | RSS feed refresh schedule | Automation and sync records | imported feed entry IDs and last-fetch status | scrive | apps/workers/workers/feedWorker.ts:363 | .insert(rssFeedImportsTable) |

### Rule engine evaluation and outgoing webhooks

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Job queues store, Rule engine worker, Webhook delivery worker, Automation and sync records, Bookmark, User webhook endpoints |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Rule engine worker | Job dequeued from rule_engine_queue |
| messaggio | Webhook delivery worker | Job dequeued from webhook_queue |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Bookmark | Automated rule actions applied |
| external message | User webhook endpoints | Webhook HTTP POST delivered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Job queues store | Rule engine worker | bookmark event on rule_engine_queue | attiva | apps/workers/index.ts:96 | RuleEngineWorker.build() |
| 2 | Automation and sync records | Rule engine worker | enabled user automation rules | legge | packages/trpc/lib/ruleEngine.ts:114 | ruleEngineRulesTable.findMany |
| 3 | Rule engine worker | Bookmark | rule action mutations (tags, lists, archive, favourite) | scrive | packages/trpc/lib/ruleEngine.ts:319 | .update(bookmarks) |
| 4 | Job queues store | Webhook delivery worker | webhook event on webhook_queue | attiva | apps/workers/index.ts:91 | WebhookWorker.build() |
| 5 | Automation and sync records | Webhook delivery worker | matching user webhook URLs and tokens | legge | apps/workers/workers/webhookWorker.ts:76 | webhooksTable.findMany |
| 6 | Bookmark | Webhook delivery worker | bookmark payload metadata | legge | apps/workers/workers/webhookWorker.ts:96 | fetchBookmark(bookmarkId) |
| 7 | Webhook delivery worker | User webhook endpoints | HTTP POST JSON event payload | chiama | apps/workers/workers/webhookWorker.ts:136 | fetchWithProxy(url |

### AI assistant bookmark operations over MCP

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Developer, AI client, MCP server, REST API v1, tRPC API, Bookmark |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | MCP server | MCP tool invocation over stdio |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | AI client | Bookmark data or mutation confirmation returned to AI host |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | AI client | natural-language prompt to search or manage bookmarks | attiva | apps/mcp/src/index.ts:11 | serveStdio(createMcpServer) |
| 2 | AI client | MCP server | MCP tool call over stdio | chiama | apps/mcp/src/bookmarks.ts:92 | registerTool( |
| 3 | MCP server | REST API v1 | bearer-authenticated REST v1 request via @karakeep/sdk | chiama | apps/mcp/src/bookmarks.ts:63 | karakeepClient.GET("/bookmarks/search" |
| 4 | REST API v1 | tRPC API | scoped tRPC procedure invocation | chiama | packages/api/routes/bookmarks.ts:85 | c.var.api.bookmarks.searchBookmarks |
| 5 | Bookmark | tRPC API | requested bookmarks, lists, tags, or highlights | legge | packages/trpc/models/bookmarks.ts:431 | loadMulti |
| 6 | MCP server | AI client | Markdown/JSON tool result | trasferisce | apps/mcp/src/bookmarks.ts:325 | turndownService.turndown(htmlContent |

### Transactional email delivery for password reset and problem reports

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | User, Sign-in and registration screens, Bookmarks dashboard, Web authentication service, tRPC API, SMTP mail server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign-in and registration screens | Forgot password form on /forgot-password |
| controllo dell'interfaccia | Bookmarks dashboard | Problem report dialog |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | SMTP mail server | Transactional email handed to SMTP relay |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Sign-in and registration screens | password reset request email | attiva | apps/web/components/signin/ForgotPasswordForm.tsx:49 | requestPasswordReset(values.email) |
| 2 | Sign-in and registration screens | Web authentication service | POST /api/auth/request-password-reset | chiama | apps/web/lib/auth/client.ts:162 | authClient.requestPasswordReset |
| 3 | Web authentication service | SMTP mail server | password reset email via Nodemailer | chiama | packages/trpc/email.ts:187 | transporter.sendMail |
| 4 | User | Bookmarks dashboard | problem report message from the profile menu dialog | attiva | apps/web/components/dashboard/header/ProfileOptions.tsx:117 | ReportProblemDialog |
| 5 | Bookmarks dashboard | tRPC API | problemReports.submit mutation | chiama | apps/web/components/dashboard/ReportProblemDialog.tsx:130 | api.problemReports.submit |
| 6 | tRPC API | SMTP mail server | problem report email to PROBLEM_REPORTS_EMAIL | chiama | packages/trpc/email.ts:385 | transporter.sendMail |

### Admin user management, maintenance tasks, and update check

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale, operativo |
| nodes | Administrator, Admin panel, tRPC API, User and auth tables, Job queues store, Admin maintenance worker, Asset file store, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin panel | Admin console actions on /admin/* |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User and auth tables | User quota/role updated |
| state change | Asset file store | Orphan assets cleaned up |
| shown value | Admin panel | Latest release status displayed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin panel | user role/quota edit or maintenance task trigger | attiva | apps/web/components/admin/UpdateUserDialog.tsx:110 | mutate(val) |
| 2 | Admin panel | tRPC API | admin.updateUser or maintenance enqueue call | chiama | apps/web/components/admin/UpdateUserDialog.tsx:73 | api.admin.updateUser |
| 3 | tRPC API | User and auth tables | updated role and storage/bookmark quotas | scrive | packages/trpc/routers/admin.ts:596 | .update(users) |
| 4 | tRPC API | Job queues store | admin maintenance job (tidyAssets, purgeBookmarksOverQuota, migrateLinkHtmlContent) | scrive | packages/trpc/routers/admin.ts:472 | AdminMaintenanceQueue.enqueue |
| 5 | Job queues store | Admin maintenance worker | maintenance task execution | attiva | apps/workers/workers/adminMaintenanceWorker.ts:22 | AdminMaintenanceQueue |
| 6 | Admin maintenance worker | Asset file store | removal of orphaned assets | scrive | apps/workers/workers/adminMaintenance/tasks/tidyAssets.ts:31 | deleteAsset( |
| 7 | GitHub | Admin panel | latest Karakeep release version from GitHub Releases API | legge | apps/web/components/admin/BasicStats.tsx:18 | fetch(REPO_LATEST_RELEASE_API) |

### CI verification and multi-arch container release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, CI and release workflows, Github Actions, Tests and developer tools, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI and release workflows | Push, pull request, or release tag |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Tests and developer tools | CI test and OpenAPI drift check results |
| published artifact | GitHub | Published multi-arch Docker images in GHCR |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | CI and release workflows | git push, pull request, or release tag | attiva | .github/workflows/ci.yml:4 | pull_request: |
| 2 | CI and release workflows | Github Actions | workflow jobs for lint, typecheck, unit tests, E2E tests, and Docker Bake builds | chiama | .github/workflows/ci.yml:199 | run: pnpm test |
| 3 | Github Actions | Tests and developer tools | unit and Docker Compose Playwright E2E test execution | chiama | .github/workflows/ci.yml:192 | playwright install |
| 4 | Github Actions | GitHub | multi-arch web, workers, aio, cli, mcp, and chrome images pushed to ghcr.io | scrive | .github/workflows/docker.yml:52 | push: true |

### Runtime metrics, tracing, error reporting, and sandbox offloading

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico, operativo |
| nodes | Prometheus, Health, version, metrics and public routes, Remote sandbox HTTP server, Link crawler worker, Web app, OpenTelemetry Collector, Mobile app, Sentry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Health, version, metrics and public routes | GET /api/metrics |
| rotta | Remote sandbox HTTP server | GET /metrics and POST /sandbox/v1/* |
| avvio di un processo | Web app | OpenTelemetry SDK initialization in instrumentation.node.ts |
| avvio di un processo | Mobile app | Sentry SDK initialization in app/_layout.tsx |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Health, version, metrics and public routes | Prometheus text exposition returned |
| returned value | Remote sandbox HTTP server | Metrics or sandbox crawl/parse result returned |
| telemetry | OpenTelemetry Collector | Traces and event logs exported |
| telemetry | Sentry | Mobile error events recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Prometheus | Health, version, metrics and public routes | GET /api/metrics scrape with bearer token | chiama | packages/api/routes/metrics.ts:29 | printMetrics |
| 2 | Prometheus | Remote sandbox HTTP server | GET /metrics scrape from workers HTTP server | chiama | apps/workers/server.ts:16 | "/metrics" |
| 3 | Link crawler worker | Remote sandbox HTTP server | bearer-authenticated multipart offload of untrusted page crawls, video downloads, PDFs, and OCR | chiama | apps/workers/workers/sandbox/client.ts:42 | await fetch( |
| 4 | Web app | OpenTelemetry Collector | OTLP distributed traces and structured event logs | scrive | apps/web/instrumentation.node.ts:8 | initTracing("web") |
| 5 | Mobile app | Sentry | mobile crash reports and exceptions | scrive | apps/mobile/app/_layout.tsx:25 | Sentry.init( |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | yes |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | yes |
| amministrazione | yes |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| npm-package | . | package.json |
| npm-package | apps/browser-extension | apps/browser-extension/package.json |
| npm-package | apps/cli | apps/cli/package.json |
| npm-package | apps/landing | apps/landing/package.json |
| npm-package | apps/mcp | apps/mcp/package.json |
| npm-package | apps/mobile | apps/mobile/package.json |
| npm-package | apps/web | apps/web/package.json |
| npm-package | apps/workers | apps/workers/package.json |
| npm-package | docs | docs/package.json |
| npm-package | packages/api | packages/api/package.json |
| npm-package | packages/benchmarks | packages/benchmarks/package.json |
| npm-package | packages/db | packages/db/package.json |
| npm-package | packages/e2e_tests | packages/e2e_tests/package.json |
| npm-package | packages/open-api | packages/open-api/package.json |
| npm-package | packages/plugins | packages/plugins/package.json |
| npm-package | packages/sdk | packages/sdk/package.json |
| npm-package | packages/shared | packages/shared/package.json |
| npm-package | packages/shared-react | packages/shared-react/package.json |
| npm-package | packages/shared-server | packages/shared-server/package.json |
| npm-package | packages/trpc | packages/trpc/package.json |
| npm-package | tooling/github | tooling/github/package.json |
| npm-package | tooling/oxlint | tooling/oxlint/package.json |
| npm-package | tooling/tailwind | tooling/tailwind/package.json |
| npm-package | tooling/typescript | tooling/typescript/package.json |
| npm-package | tools/compare-models | tools/compare-models/package.json |
| npm-package | tools/seed-snapshot | tools/seed-snapshot/package.json |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| @karakeep/root |  | . | pnpm | package.json | pnpm-lock.yaml | javascript, shell, json, yaml | `[{"tool": "node", "version": "24", "declared_in": ".nvmrc"}, {"tool": "pnpm", "version": "11.28.9", "declared_in": "package.json"}, {"tool": "rust", "version": "1", "declared_in": "docker/Dockerfile:6"}]` | pnpm, turborepo, husky, oxlint, oxfmt, sherif, docker, s6-overlay | no | Workspace root: Turborepo and pnpm scripts, Docker and Kubernetes files, development scripts. |
| @karakeep/web | web | apps/web | pnpm | apps/web/package.json | pnpm-lock.yaml | typescript, css | `[{"tool": "node", "version": "24", "declared_in": ".nvmrc"}]` | nextjs, react, better-auth, hono, trpc, tanstack-query, drizzle-orm, better-sqlite3, radix-ui, tailwindcss, lexical, i18next, zustand, vitest | yes | Next.js web app of Karakeep, which also serves the tRPC and REST API. |
| @karakeep/workers | worker | apps/workers | pnpm | apps/workers/package.json | pnpm-lock.yaml | typescript | `[{"tool": "node", "version": "24", "declared_in": ".nvmrc"}]` | tsx, tsdown, patchright, liteque, node-cron, hono, metascraper, tesseract.js, pdfjs-dist, rss-parser, drizzle-orm, winston, vitest | yes | Background workers that crawl, index, tag and process bookmarks from the job queues. |
| @karakeep/browser-extension | web | apps/browser-extension | pnpm | apps/browser-extension/package.json | pnpm-lock.yaml | typescript, css | `[{"tool": "node", "version": "24", "declared_in": ".nvmrc"}]` | vite, crxjs, react, react-router, trpc, tailwindcss, single-file-core | yes | Chrome and Firefox extension that saves pages and links to Karakeep, built with Vite and CRXJS. |
| @karakeep/cli | cli | apps/cli | pnpm | apps/cli/package.json | pnpm-lock.yaml | typescript | `[{"tool": "node", "version": "24", "declared_in": ".nvmrc"}]` | commander, trpc, vite, tsx | yes | Command line interface for Karakeep (the karakeep binary). |
| @karakeep/landing | web | apps/landing | pnpm | apps/landing/package.json | pnpm-lock.yaml | typescript, astro | `[{"tool": "node", "version": "24", "declared_in": ".nvmrc"}]` | astro, react, tailwindcss | yes | Astro marketing site of Karakeep. |
| @karakeep/mcp | service | apps/mcp | pnpm | apps/mcp/package.json | pnpm-lock.yaml | typescript | `[{"tool": "node", "version": "24", "declared_in": ".nvmrc"}]` | model-context-protocol, openapi-fetch, turndown, vite, vitest | yes | MCP server that exposes Karakeep bookmarks, lists, tags and highlights to MCP clients. |
| @karakeep/mobile | android | apps/mobile | pnpm | apps/mobile/package.json | pnpm-lock.yaml | typescript, javascript | `[{"tool": "node", "version": "24", "declared_in": ".nvmrc"}, {"tool": "java", "version": "17", "declared_in": ".github/workflows/android.yml:23"}]` | expo, expo-router, react-native, nativewind, sentry, react-native-purchases, react-native-mmkv, trpc, vitest | yes | Expo and React Native mobile app of Karakeep for Android and iOS. |
| @karakeep/docs | docs | docs | pnpm | docs/package.json | pnpm-lock.yaml | typescript, markdown | `[{"tool": "node", "version": ">=18.0", "declared_in": "docs/package.json"}]` | docusaurus, docusaurus-plugin-openapi-docs, react | no | Docusaurus documentation site, with the API reference generated from the OpenAPI spec. |
| @karakeep/api | library | packages/api | pnpm | packages/api/package.json | pnpm-lock.yaml | typescript | `[{"tool": "node", "version": "24", "declared_in": ".nvmrc"}]` | hono, trpc, zod, prom-client, opentelemetry, drizzle-orm, vitest | no | Hono REST API routes, mounted by the web app. |
| @karakeep/benchmarks | cli | packages/benchmarks | pnpm | packages/benchmarks/package.json | pnpm-lock.yaml | typescript | `[{"tool": "node", "version": "24", "declared_in": ".nvmrc"}]` | tinybench, tsx, docker-compose | yes | Benchmark runner that starts a Karakeep stack in Docker, seeds it and measures its APIs. |
| @karakeep/db | library | packages/db | pnpm | packages/db/package.json | pnpm-lock.yaml | typescript, sql | `[{"tool": "node", "version": "24", "declared_in": ".nvmrc"}]` | drizzle-orm, drizzle-kit, better-sqlite3, rolldown, dotenv | no | Drizzle schema, migrations and database access over SQLite. |
| @karakeep/e2e_tests |  | packages/e2e_tests | pnpm | packages/e2e_tests/package.json | pnpm-lock.yaml | typescript | `[{"tool": "node", "version": "24", "declared_in": ".nvmrc"}]` | vitest, playwright, docker-compose, aws-sdk | no | End-to-end API and Playwright web tests run against a Docker Compose stack. |
| @karakeep/open-api | cli | packages/open-api | pnpm | packages/open-api/package.json | pnpm-lock.yaml | typescript, json | `[{"tool": "node", "version": "24", "declared_in": ".nvmrc"}]` | zod-to-openapi, tsx | yes | Script that generates the OpenAPI spec of the REST API from Zod schemas. |
| @karakeep/plugins | library | packages/plugins | pnpm | packages/plugins/package.json | pnpm-lock.yaml | typescript | `[{"tool": "node", "version": "24", "declared_in": ".nvmrc"}]` | meilisearch, liteque, restate-sdk, redis, aws-sdk, vitest | no | Pluggable backends for asset storage, queues, rate limiting, search and vector storage. |
| @karakeep/sdk | library | packages/sdk | pnpm | packages/sdk/package.json | pnpm-lock.yaml | typescript | `[{"tool": "node", "version": "24", "declared_in": ".nvmrc"}]` | openapi-fetch, openapi-typescript, vite | no | TypeScript SDK for the Karakeep API, generated from the OpenAPI spec. |
| @karakeep/shared | library | packages/shared | pnpm | packages/shared/package.json | pnpm-lock.yaml | typescript | `[{"tool": "node", "version": "24", "declared_in": ".nvmrc"}]` | zod, openai, ollama, winston, cheerio, tiktoken, vitest | no | Shared configuration, types, queues, inference clients and utilities. |
| @karakeep/shared-react | library | packages/shared-react | pnpm | packages/shared-react/package.json | pnpm-lock.yaml | typescript | `[{"tool": "node", "version": "24", "declared_in": ".nvmrc"}]` | react, trpc, tanstack-query | no | React hooks, providers and components shared by the web, mobile and extension apps. |
| @karakeep/shared-server | library | packages/shared-server | pnpm | packages/shared-server/package.json | pnpm-lock.yaml | typescript | `[{"tool": "node", "version": "24", "declared_in": ".nvmrc"}]` | opentelemetry, winston, sharp, vitest | no | Server-side shared code: tracing, logging and services used by web and workers. |
| @karakeep/trpc | library | packages/trpc | pnpm | packages/trpc/package.json | pnpm-lock.yaml | typescript | `[{"tool": "node", "version": "24", "declared_in": ".nvmrc"}]` | trpc, drizzle-orm, stripe, nodemailer, bcryptjs, prom-client, vitest | no | tRPC routers and models of Karakeep's application logic. |
| @karakeep/github |  | tooling/github | pnpm | tooling/github/package.json | pnpm-lock.yaml | yaml | `[{"tool": "node", "version": "24", "declared_in": "tooling/github/setup/action.yml:10"}]` | github-actions, pnpm | no | Composite GitHub Actions setup action used by the workflows. |
| oxlint |  | tooling/oxlint | pnpm | tooling/oxlint/package.json | pnpm-lock.yaml | json |  | oxlint | no | Shared oxlint configurations. |
| @karakeep/tailwind-config |  | tooling/tailwind | pnpm | tooling/tailwind/package.json | pnpm-lock.yaml | typescript, css |  | tailwindcss | no | Shared Tailwind configuration for the web and native apps. |
| @karakeep/tsconfig |  | tooling/typescript | pnpm | tooling/typescript/package.json | pnpm-lock.yaml | json |  | typescript | no | Shared TypeScript configurations. |
| @karakeep/compare-models | cli | tools/compare-models | pnpm | tools/compare-models/package.json | pnpm-lock.yaml | typescript | `[{"tool": "node", "version": "24", "declared_in": ".nvmrc"}]` | tsx, zod, chalk | yes | Standalone tool to compare tagging performance between AI models. |
| @karakeep/seed-snapshot | cli | tools/seed-snapshot | pnpm | tools/seed-snapshot/package.json | pnpm-lock.yaml | typescript | `[{"tool": "node", "version": "24", "declared_in": ".nvmrc"}]` | tsx, trpc, docker-compose | yes | Tool that records a seed snapshot of a Karakeep stack and applies it to a development database. |

## 7. Edges between modules

| kind | from | to | declared_in |
| --- | --- | --- | --- |
| workspace-dependency | @karakeep/browser-extension | @karakeep/shared | apps/browser-extension/package.json:17 |
| workspace-dependency | @karakeep/browser-extension | @karakeep/shared-react | apps/browser-extension/package.json:18 |
| workspace-dependency | @karakeep/browser-extension | @karakeep/trpc | apps/browser-extension/package.json:19 |
| workspace-dev-dependency | @karakeep/browser-extension | @karakeep/tailwind-config | apps/browser-extension/package.json:46 |
| workspace-dev-dependency | @karakeep/browser-extension | @karakeep/tsconfig | apps/browser-extension/package.json:47 |
| workspace-dev-dependency | @karakeep/cli | @karakeep/shared | apps/cli/package.json:19 |
| workspace-dev-dependency | @karakeep/cli | @karakeep/trpc | apps/cli/package.json:20 |
| workspace-dev-dependency | @karakeep/cli | @karakeep/tsconfig | apps/cli/package.json:21 |
| workspace-dev-dependency | @karakeep/landing | @karakeep/tailwind-config | apps/landing/package.json:35 |
| workspace-dev-dependency | @karakeep/landing | @karakeep/tsconfig | apps/landing/package.json:36 |
| workspace-dev-dependency | @karakeep/mcp | @karakeep/shared | apps/mcp/package.json:17 |
| workspace-dev-dependency | @karakeep/mcp | @karakeep/tsconfig | apps/mcp/package.json:18 |
| workspace-dependency | @karakeep/mcp | @karakeep/sdk | apps/mcp/package.json:43 |
| workspace-dependency | @karakeep/mobile | @karakeep/shared | apps/mobile/package.json:28 |
| workspace-dependency | @karakeep/mobile | @karakeep/shared-react | apps/mobile/package.json:29 |
| workspace-dependency | @karakeep/mobile | @karakeep/trpc | apps/mobile/package.json:30 |
| workspace-dev-dependency | @karakeep/mobile | @karakeep/tailwind-config | apps/mobile/package.json:102 |
| workspace-dev-dependency | @karakeep/mobile | @karakeep/tsconfig | apps/mobile/package.json:103 |
| workspace-dependency | @karakeep/web | @karakeep/api | apps/web/package.json:24 |
| workspace-dependency | @karakeep/web | @karakeep/db | apps/web/package.json:25 |
| workspace-dependency | @karakeep/web | @karakeep/shared | apps/web/package.json:26 |
| workspace-dependency | @karakeep/web | @karakeep/shared-react | apps/web/package.json:27 |
| workspace-dependency | @karakeep/web | @karakeep/shared-server | apps/web/package.json:28 |
| workspace-dependency | @karakeep/web | @karakeep/trpc | apps/web/package.json:29 |
| workspace-dev-dependency | @karakeep/web | @karakeep/tailwind-config | apps/web/package.json:104 |
| workspace-dev-dependency | @karakeep/web | @karakeep/tsconfig | apps/web/package.json:105 |
| workspace-dependency | @karakeep/workers | @karakeep/db | apps/workers/package.json:12 |
| workspace-dependency | @karakeep/workers | @karakeep/shared | apps/workers/package.json:13 |
| workspace-dependency | @karakeep/workers | @karakeep/shared-server | apps/workers/package.json:14 |
| workspace-dependency | @karakeep/workers | @karakeep/trpc | apps/workers/package.json:15 |
| workspace-dependency | @karakeep/workers | @karakeep/tsconfig | apps/workers/package.json:16 |
| workspace-dependency | @karakeep/api | @karakeep/db | packages/api/package.json:20 |
| workspace-dependency | @karakeep/api | @karakeep/shared | packages/api/package.json:21 |
| workspace-dependency | @karakeep/api | @karakeep/shared-server | packages/api/package.json:22 |
| workspace-dependency | @karakeep/api | @karakeep/trpc | packages/api/package.json:23 |
| workspace-dev-dependency | @karakeep/api | @karakeep/tsconfig | packages/api/package.json:33 |
| workspace-dependency | @karakeep/benchmarks | @karakeep/shared | packages/benchmarks/package.json:16 |
| workspace-dependency | @karakeep/benchmarks | @karakeep/trpc | packages/benchmarks/package.json:17 |
| workspace-dev-dependency | @karakeep/benchmarks | @karakeep/tsconfig | packages/benchmarks/package.json:25 |
| workspace-dependency | @karakeep/db | @karakeep/shared | packages/db/package.json:19 |
| workspace-dev-dependency | @karakeep/db | @karakeep/tsconfig | packages/db/package.json:27 |
| workspace-dependency | @karakeep/e2e_tests | @karakeep/plugins | packages/e2e_tests/package.json:20 |
| workspace-dependency | @karakeep/e2e_tests | @karakeep/sdk | packages/e2e_tests/package.json:21 |
| workspace-dependency | @karakeep/e2e_tests | @karakeep/shared | packages/e2e_tests/package.json:22 |
| workspace-dependency | @karakeep/e2e_tests | @karakeep/trpc | packages/e2e_tests/package.json:23 |
| workspace-dev-dependency | @karakeep/e2e_tests | @karakeep/tsconfig | packages/e2e_tests/package.json:29 |
| workspace-dependency | @karakeep/open-api | @karakeep/shared | packages/open-api/package.json:9 |
| workspace-dev-dependency | @karakeep/open-api | @karakeep/tsconfig | packages/open-api/package.json:13 |
| workspace-dependency | @karakeep/plugins | @karakeep/shared | packages/plugins/package.json:29 |
| workspace-dev-dependency | @karakeep/plugins | @karakeep/tsconfig | packages/plugins/package.json:39 |
| workspace-dev-dependency | @karakeep/sdk | @karakeep/tsconfig | packages/sdk/package.json:25 |
| workspace-dependency | @karakeep/shared-react | @karakeep/shared | packages/shared-react/package.json:8 |
| workspace-dependency | @karakeep/shared-react | @karakeep/trpc | packages/shared-react/package.json:9 |
| workspace-dev-dependency | @karakeep/shared-react | @karakeep/tsconfig | packages/shared-react/package.json:23 |
| workspace-dependency | @karakeep/shared-server | @karakeep/db | packages/shared-server/package.json:8 |
| workspace-dependency | @karakeep/shared-server | @karakeep/plugins | packages/shared-server/package.json:9 |
| workspace-dependency | @karakeep/shared-server | @karakeep/shared | packages/shared-server/package.json:10 |
| workspace-dev-dependency | @karakeep/shared-server | @karakeep/tsconfig | packages/shared-server/package.json:28 |
| workspace-dev-dependency | @karakeep/shared | @karakeep/tsconfig | packages/shared/package.json:21 |
| workspace-dependency | @karakeep/trpc | @karakeep/db | packages/trpc/package.json:16 |
| workspace-dependency | @karakeep/trpc | @karakeep/shared | packages/trpc/package.json:17 |
| workspace-dependency | @karakeep/trpc | @karakeep/shared-server | packages/trpc/package.json:18 |
| workspace-dev-dependency | @karakeep/trpc | @karakeep/tsconfig | packages/trpc/package.json:32 |
| workspace-dev-dependency | @karakeep/tailwind-config | @karakeep/tsconfig | tooling/tailwind/package.json:28 |
| workspace-dependency | @karakeep/compare-models | @karakeep/sdk | tools/compare-models/package.json:14 |
| workspace-dependency | @karakeep/compare-models | @karakeep/shared | tools/compare-models/package.json:15 |
| workspace-dependency | @karakeep/seed-snapshot | @karakeep/shared | tools/seed-snapshot/package.json:17 |
| workspace-dependency | @karakeep/seed-snapshot | @karakeep/trpc | tools/seed-snapshot/package.json:18 |
| workspace-dev-dependency | @karakeep/seed-snapshot | @karakeep/tsconfig | tools/seed-snapshot/package.json:23 |

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | database | packages/db/sqlite.ts:16, packages/db/drizzle.config.ts:8 | sqlite | packages/db/drizzle.ts::db, packages/plugins/queue-liteque/src/index.ts:66 |
|  | database | docker/docker-compose.yml:33, packages/plugins/search-meilisearch/src/env.ts:5 | meilisearch | packages/plugins/search-meilisearch/src/index.ts:139, packages/plugins/vectorstore-meilisearch/src/index.ts:166 |
| Headless Chrome | servizio o API | docker/docker-compose.yml:23, packages/shared/config.ts:121 |  | apps/workers/workers/utils/browser.ts:222, apps/workers/workers/utils/browser.ts:238 |
|  | servizio o API | packages/shared/config.ts:71 | openai | packages/shared/inference.ts:202 |
|  | servizio o API | packages/shared/config.ts:82 | ollama | packages/shared/inference.ts:470 |
|  | servizio o API | packages/shared/config.ts:279 | stripe | packages/trpc/routers/subscriptions.ts:39, packages/api/routes/webhooks.ts:14 |
|  | servizio o API | packages/trpc/lib/revenueCat.ts:12, apps/mobile/lib/purchases.ts:13 | revenuecat | packages/trpc/lib/revenueCat.ts:184, apps/mobile/lib/purchases.ts:21, packages/api/routes/webhooks.ts:45 |
|  | servizio o API | packages/shared/config.ts:69 | cloudflare.turnstile | packages/trpc/lib/turnstile.ts:34 |
| Custom OIDC provider | servizio o API | packages/shared/config.ts:61 |  | apps/web/server/auth.ts:379 |
| SMTP mail server | servizio o API | packages/shared/config.ts:222 |  | packages/trpc/email.ts:17 |
|  | storage | packages/shared/config.ts:234 | aws.s3 | packages/plugins/assetstore-s3/index.ts:27 |
|  | database | packages/shared/config.ts:276 | redis | packages/plugins/ratelimit-redis/src/index.ts:157 |
| Restate | servizio o API | packages/plugins/queue-restate/src/env.ts:13 |  | packages/plugins/queue-restate/src/index.ts:136 |
|  | servizio o API | packages/shared/config.ts:357, packages/shared/config.ts:364 | otel-collector | packages/shared-server/src/tracing.ts:73, packages/shared-server/src/eventLogger.ts:95 |
|  | servizio o API | apps/mobile/app/_layout.tsx:25 | sentry | apps/mobile/app/_layout.tsx:25 |
|  | servizio o API | packages/api/routes/metrics.ts:27, apps/workers/server.ts:16 | prometheus | packages/api/routes/metrics.ts, apps/workers/server.ts |
|  | servizio o API | apps/web/components/admin/BasicStats.tsx:11, apps/web/components/shared/sidebar/SidebarVersion.tsx:30 | github | apps/web/components/shared/sidebar/SidebarVersion.tsx:94 |
|  | servizio o API | .github/workflows/ci.yml:1 | github.actions | .github/workflows/ci.yml, .github/workflows/docker.yml, .github/workflows/android.yml, .github/workflows/ios.yml, .github/workflows/cli.yml, .github/workflows/mcp.yml, .github/workflows/sdk.yml, .github/workflows/extension.yml, .github/workflows/chrome.yml |
|  | servizio o API | apps/mobile/eas.json | expodev | .github/workflows/android.yml:40, .github/workflows/ios.yml:29 |
|  | servizio o API | apps/mobile/eas.json:22 | app-store | .github/workflows/ios.yml:43 |
| Google Play | servizio o API | apps/mobile/eas.json:25 |  | .github/workflows/android.yml:54 |
|  | servizio o API | apps/cli/package.json | npm | .github/workflows/cli.yml:35, .github/workflows/mcp.yml:27 |
| GitHub Container Registry | servizio o API | docker/docker-bake.hcl |  | .github/workflows/docker.yml:102, .github/workflows/chrome.yml:21 |
| yt-dlp | altro | docker/Dockerfile:193 |  | apps/workers/workers/video/localVideoDownloader.ts:72 |
| monolith | altro | docker/Dockerfile:17 |  | apps/workers/workers/crawler/localCrawler.ts:171 |
| External web pages and RSS feeds | servizio o API | apps/workers/workers/feedWorker.ts:60 |  | apps/workers/workers/crawlerWorker.ts, apps/workers/workers/feedWorker.ts |
| User webhook endpoints | servizio o API | packages/trpc/models/webhooks.repo.ts:28 |  | apps/workers/workers/webhookWorker.ts:136 |
| Garage S3 (tests) | storage | packages/e2e_tests/docker-compose.yml:119 |  | packages/e2e_tests/docker-compose.yml |
| aimock (tests) | servizio o API | packages/e2e_tests/docker-compose.yml:138 |  | packages/e2e_tests/docker-compose.yml |
|  | servizio o API | packages/e2e_tests/docker-compose.yml:110 | nginx | packages/e2e_tests/docker-compose.yml |

## 9. Entry points

### route

| module | method | path | literal | handler | at | middleware |
| --- | --- | --- | --- | --- | --- | --- |
| @karakeep/web | * | /api/* | basePath("/api") | packages/api/index.ts | apps/web/app/api/[[...route]]/route.ts:21 |  |
| @karakeep/api | GET | /api/health | /health | packages/api/routes/health.ts | packages/api/index.ts:86 |  |
| @karakeep/api | GET | /api/version | /version | packages/api/routes/version.ts | packages/api/index.ts:87 |  |
| @karakeep/api | * | /api/trpc/* |  | packages/api/routes/trpc.ts | packages/api/routes/trpc.ts:15 |  |
| @karakeep/api | GET | /api/metrics | /metrics | packages/api/routes/metrics.ts | packages/api/index.ts:92 | packages/api/routes/metrics.ts |
| @karakeep/api | POST | /api/webhooks/stripe | "/stripe" | packages/api/routes/webhooks.ts | packages/api/routes/webhooks.ts:14 |  |
| @karakeep/api | POST | /api/webhooks/revenuecat | "/revenuecat" | packages/api/routes/webhooks.ts | packages/api/routes/webhooks.ts:45 |  |
| @karakeep/api | GET | /api/public/assets/:assetId | "/:assetId" | packages/api/routes/public/assets.ts | packages/api/routes/public/assets.ts:17 |  |
| @karakeep/api | POST | /api/assets | "/" | packages/api/routes/assets.ts | packages/api/routes/assets.ts:18 |  |
| @karakeep/api | GET | /api/assets/:assetId/signed-url | "/:assetId/signed-url" | packages/api/routes/assets.ts | packages/api/routes/assets.ts:48 |  |
| @karakeep/api | GET | /api/assets/:assetId | "/:assetId" | packages/api/routes/assets.ts | packages/api/routes/assets.ts:66 |  |
| @karakeep/api | POST | /api/v1/assets | "/" | packages/api/routes/assets.ts | packages/api/routes/assets.ts:18 |  |
| @karakeep/api | GET | /api/v1/assets/:assetId/signed-url | "/:assetId/signed-url" | packages/api/routes/assets.ts | packages/api/routes/assets.ts:48 |  |
| @karakeep/api | GET | /api/v1/assets/:assetId | "/:assetId" | packages/api/routes/assets.ts | packages/api/routes/assets.ts:66 |  |
| @karakeep/api | PUT | /api/v1/admin/users/:userId | "/users/:userId" | packages/api/routes/admin.ts | packages/api/routes/admin.ts:16 |  |
| @karakeep/api | POST | /api/v1/admin/jobs/trigger/recrawl | "/jobs/trigger/recrawl" | packages/api/routes/admin.ts | packages/api/routes/admin.ts:30 |  |
| @karakeep/api | POST | /api/v1/admin/jobs/trigger/reindex | "/jobs/trigger/reindex" | packages/api/routes/admin.ts | packages/api/routes/admin.ts:50 |  |
| @karakeep/api | POST | /api/v1/admin/jobs/trigger/inference | "/jobs/trigger/inference" | packages/api/routes/admin.ts | packages/api/routes/admin.ts:66 |  |
| @karakeep/api | GET | /api/v1/backups | "/" | packages/api/routes/backups.ts | packages/api/routes/backups.ts:9 |  |
| @karakeep/api | POST | /api/v1/backups | "/" | packages/api/routes/backups.ts | packages/api/routes/backups.ts:15 |  |
| @karakeep/api | GET | /api/v1/backups/:backupId | "/:backupId" | packages/api/routes/backups.ts | packages/api/routes/backups.ts:21 |  |
| @karakeep/api | GET | /api/v1/backups/:backupId/download | "/:backupId/download" | packages/api/routes/backups.ts | packages/api/routes/backups.ts:28 |  |
| @karakeep/api | DELETE | /api/v1/backups/:backupId | "/:backupId" | packages/api/routes/backups.ts | packages/api/routes/backups.ts:38 |  |
| @karakeep/api | GET | /api/v1/bookmarks | "/" | packages/api/routes/bookmarks.ts | packages/api/routes/bookmarks.ts:37 |  |
| @karakeep/api | POST | /api/v1/bookmarks | "/" | packages/api/routes/bookmarks.ts | packages/api/routes/bookmarks.ts:56 |  |
| @karakeep/api | GET | /api/v1/bookmarks/search | "/search" | packages/api/routes/bookmarks.ts | packages/api/routes/bookmarks.ts:67 |  |
| @karakeep/api | GET | /api/v1/bookmarks/check-url | "/check-url" | packages/api/routes/bookmarks.ts | packages/api/routes/bookmarks.ts:107 |  |
| @karakeep/api | POST | /api/v1/bookmarks/singlefile | "/singlefile" | packages/api/routes/bookmarks.ts | packages/api/routes/bookmarks.ts:122 |  |
| @karakeep/api | GET | /api/v1/bookmarks/:bookmarkId/content | "/:bookmarkId/content" | packages/api/routes/bookmarks.ts | packages/api/routes/bookmarks.ts:219 |  |
| @karakeep/api | GET | /api/v1/bookmarks/:bookmarkId | "/:bookmarkId" | packages/api/routes/bookmarks.ts | packages/api/routes/bookmarks.ts:307 |  |
| @karakeep/api | PATCH | /api/v1/bookmarks/:bookmarkId | "/:bookmarkId" | packages/api/routes/bookmarks.ts | packages/api/routes/bookmarks.ts:322 |  |
| @karakeep/api | DELETE | /api/v1/bookmarks/:bookmarkId | "/:bookmarkId" | packages/api/routes/bookmarks.ts | packages/api/routes/bookmarks.ts:339 |  |
| @karakeep/api | GET | /api/v1/bookmarks/:bookmarkId/lists | "/:bookmarkId/lists" | packages/api/routes/bookmarks.ts | packages/api/routes/bookmarks.ts:346 |  |
| @karakeep/api | GET | /api/v1/bookmarks/:bookmarkId/assets | "/:bookmarkId/assets" | packages/api/routes/bookmarks.ts | packages/api/routes/bookmarks.ts:353 |  |
| @karakeep/api | POST | /api/v1/bookmarks/:bookmarkId/assets | "/:bookmarkId/assets" | packages/api/routes/bookmarks.ts | packages/api/routes/bookmarks.ts:360 |  |
| @karakeep/api | PUT | /api/v1/bookmarks/:bookmarkId/assets/:assetId | "/:bookmarkId/assets/:assetId" | packages/api/routes/bookmarks.ts | packages/api/routes/bookmarks.ts:372 |  |
| @karakeep/api | DELETE | /api/v1/bookmarks/:bookmarkId/assets/:assetId | "/:bookmarkId/assets/:assetId" | packages/api/routes/bookmarks.ts | packages/api/routes/bookmarks.ts:388 |  |
| @karakeep/api | POST | /api/v1/bookmarks/:bookmarkId/tags | "/:bookmarkId/tags" | packages/api/routes/bookmarks.ts | packages/api/routes/bookmarks.ts:397 |  |
| @karakeep/api | DELETE | /api/v1/bookmarks/:bookmarkId/tags | "/:bookmarkId/tags" | packages/api/routes/bookmarks.ts | packages/api/routes/bookmarks.ts:413 |  |
| @karakeep/api | POST | /api/v1/bookmarks/:bookmarkId/summarize | "/:bookmarkId/summarize" | packages/api/routes/bookmarks.ts | packages/api/routes/bookmarks.ts:428 |  |
| @karakeep/api | GET | /api/v1/bookmarks/:bookmarkId/highlights | "/:bookmarkId/highlights" | packages/api/routes/bookmarks.ts | packages/api/routes/bookmarks.ts:437 |  |
| @karakeep/api | GET | /api/v1/feeds | "/" | packages/api/routes/feeds.ts | packages/api/routes/feeds.ts:15 |  |
| @karakeep/api | POST | /api/v1/feeds | "/" | packages/api/routes/feeds.ts | packages/api/routes/feeds.ts:21 |  |
| @karakeep/api | GET | /api/v1/feeds/:feedId | "/:feedId" | packages/api/routes/feeds.ts | packages/api/routes/feeds.ts:28 |  |
| @karakeep/api | PATCH | /api/v1/feeds/:feedId | "/:feedId" | packages/api/routes/feeds.ts | packages/api/routes/feeds.ts:36 |  |
| @karakeep/api | DELETE | /api/v1/feeds/:feedId | "/:feedId" | packages/api/routes/feeds.ts | packages/api/routes/feeds.ts:47 |  |
| @karakeep/api | POST | /api/v1/feeds/:feedId/fetch | "/:feedId/fetch" | packages/api/routes/feeds.ts | packages/api/routes/feeds.ts:54 |  |
| @karakeep/api | GET | /api/v1/highlights | "/" | packages/api/routes/highlights.ts | packages/api/routes/highlights.ts:14 |  |
| @karakeep/api | POST | /api/v1/highlights | "/" | packages/api/routes/highlights.ts | packages/api/routes/highlights.ts:21 |  |
| @karakeep/api | GET | /api/v1/highlights/:highlightId | "/:highlightId" | packages/api/routes/highlights.ts | packages/api/routes/highlights.ts:26 |  |
| @karakeep/api | PATCH | /api/v1/highlights/:highlightId | "/:highlightId" | packages/api/routes/highlights.ts | packages/api/routes/highlights.ts:34 |  |
| @karakeep/api | DELETE | /api/v1/highlights/:highlightId | "/:highlightId" | packages/api/routes/highlights.ts | packages/api/routes/highlights.ts:46 |  |
| @karakeep/api | GET | /api/v1/lists | "/" | packages/api/routes/lists.ts | packages/api/routes/lists.ts:15 |  |
| @karakeep/api | POST | /api/v1/lists | "/" | packages/api/routes/lists.ts | packages/api/routes/lists.ts:19 |  |
| @karakeep/api | GET | /api/v1/lists/:listId | "/:listId" | packages/api/routes/lists.ts | packages/api/routes/lists.ts:24 |  |
| @karakeep/api | PATCH | /api/v1/lists/:listId | "/:listId" | packages/api/routes/lists.ts | packages/api/routes/lists.ts:30 |  |
| @karakeep/api | DELETE | /api/v1/lists/:listId | "/:listId" | packages/api/routes/lists.ts | packages/api/routes/lists.ts:39 |  |
| @karakeep/api | GET | /api/v1/lists/:listId/bookmarks | "/:listId/bookmarks" | packages/api/routes/lists.ts | packages/api/routes/lists.ts:45 |  |
| @karakeep/api | PUT | /api/v1/lists/:listId/bookmarks/:bookmarkId | "/:listId/bookmarks/:bookmarkId" | packages/api/routes/lists.ts | packages/api/routes/lists.ts:60 |  |
| @karakeep/api | DELETE | /api/v1/lists/:listId/bookmarks/:bookmarkId | "/:listId/bookmarks/:bookmarkId" | packages/api/routes/lists.ts | packages/api/routes/lists.ts:66 |  |
| @karakeep/api | GET | /api/v1/rss/lists/:listId | "/lists/:listId" | packages/api/routes/rss.ts | packages/api/routes/rss.ts:13 |  |
| @karakeep/api | GET | /api/v1/tags | "/" | packages/api/routes/tags.ts | packages/api/routes/tags.ts:20 |  |
| @karakeep/api | POST | /api/v1/tags | "/" | packages/api/routes/tags.ts | packages/api/routes/tags.ts:40 |  |
| @karakeep/api | GET | /api/v1/tags/:tagId | "/:tagId" | packages/api/routes/tags.ts | packages/api/routes/tags.ts:47 |  |
| @karakeep/api | PATCH | /api/v1/tags/:tagId | "/:tagId" | packages/api/routes/tags.ts | packages/api/routes/tags.ts:55 |  |
| @karakeep/api | DELETE | /api/v1/tags/:tagId | "/:tagId" | packages/api/routes/tags.ts | packages/api/routes/tags.ts:66 |  |
| @karakeep/api | GET | /api/v1/tags/:tagId/bookmarks | "/:tagId/bookmarks" | packages/api/routes/tags.ts | packages/api/routes/tags.ts:74 |  |
| @karakeep/api | GET | /api/v1/users/me | "/me" | packages/api/routes/users.ts | packages/api/routes/users.ts:9 |  |
| @karakeep/api | GET | /api/v1/users/me/stats | "/me/stats" | packages/api/routes/users.ts | packages/api/routes/users.ts:15 |  |
| @karakeep/web | GET | /api/auth/[...all] | handler as GET | apps/web/server/auth.ts::auth | apps/web/app/api/auth/[...all]/route.tsx:7 |  |
| @karakeep/web | POST | /api/auth/[...all] | handler as POST | apps/web/server/auth.ts::auth | apps/web/app/api/auth/[...all]/route.tsx:7 |  |
| @karakeep/web | GET | /api/bookmarks/export | export async function GET | apps/web/app/api/bookmarks/export/route.tsx::GET | apps/web/app/api/bookmarks/export/route.tsx:23 |  |
| @karakeep/web | GET | /.well-known/api-catalog | export function GET | apps/web/app/.well-known/api-catalog/route.ts::GET | apps/web/app/.well-known/api-catalog/route.ts:20 |  |
| @karakeep/web | GET | /.well-known/change-password | export function GET | apps/web/app/.well-known/change-password/route.ts::GET | apps/web/app/.well-known/change-password/route.ts:3 |  |
| @karakeep/web | GET | /.well-known/security.txt | export function GET | apps/web/app/.well-known/security.txt/route.ts::GET | apps/web/app/.well-known/security.txt/route.ts:5 |  |
| @karakeep/workers | GET | /health | "/health" | apps/workers/server.ts | apps/workers/server.ts:12 |  |
| @karakeep/workers | GET | /metrics | "/metrics" | apps/workers/metrics.ts::printMetrics | apps/workers/server.ts:16 | apps/workers/server.ts:17 |
| @karakeep/workers | POST | /sandbox/v1/probe-url | "/probe-url" | apps/workers/workers/sandbox/server.ts | apps/workers/workers/sandbox/server.ts:251 |  |
| @karakeep/workers | POST | /sandbox/v1/fetch-page | "/fetch-page" | apps/workers/workers/sandbox/server.ts | apps/workers/workers/sandbox/server.ts:259 |  |
| @karakeep/workers | POST | /sandbox/v1/fetch-asset | "/fetch-asset" | apps/workers/workers/sandbox/server.ts | apps/workers/workers/sandbox/server.ts:299 |  |
| @karakeep/workers | POST | /sandbox/v1/archive-page | "/archive-page" | apps/workers/workers/sandbox/server.ts | apps/workers/workers/sandbox/server.ts:304 |  |
| @karakeep/workers | POST | /sandbox/v1/download-video | "/download-video" | apps/workers/workers/sandbox/server.ts | apps/workers/workers/sandbox/server.ts:320 |  |
| @karakeep/workers | POST | /sandbox/v1/process-pdf | "/process-pdf" | apps/workers/workers/sandbox/server.ts | apps/workers/workers/sandbox/server.ts:369 |  |
| @karakeep/workers | POST | /sandbox/v1/read-image-text | "/read-image-text" | apps/workers/workers/sandbox/server.ts | apps/workers/workers/sandbox/server.ts:408 |  |

### page

| module | template | route | at |
| --- | --- | --- | --- |
| @karakeep/web | apps/web/app/page.tsx | / | apps/web/app/page.tsx:1 |
| @karakeep/web | apps/web/app/signin/page.tsx | /signin | apps/web/app/signin/page.tsx:1 |
| @karakeep/web | apps/web/app/signup/page.tsx | /signup | apps/web/app/signup/page.tsx:1 |
| @karakeep/web | apps/web/app/logout/page.tsx | /logout | apps/web/app/logout/page.tsx:1 |
| @karakeep/web | apps/web/app/check-email/page.tsx | /check-email | apps/web/app/check-email/page.tsx:1 |
| @karakeep/web | apps/web/app/verify-email/page.tsx | /verify-email | apps/web/app/verify-email/page.tsx:1 |
| @karakeep/web | apps/web/app/forgot-password/page.tsx | /forgot-password | apps/web/app/forgot-password/page.tsx:1 |
| @karakeep/web | apps/web/app/reset-password/page.tsx | /reset-password | apps/web/app/reset-password/page.tsx:1 |
| @karakeep/web | apps/web/app/invite/[token]/page.tsx | /invite/[token] | apps/web/app/invite/[token]/page.tsx:1 |
| @karakeep/web | apps/web/app/public/lists/[listId]/page.tsx | /public/lists/[listId] | apps/web/app/public/lists/[listId]/page.tsx:1 |
| @karakeep/web | apps/web/app/reader/[bookmarkId]/page.tsx | /reader/[bookmarkId] | apps/web/app/reader/[bookmarkId]/page.tsx:1 |
| @karakeep/web | apps/web/app/dashboard/bookmarks/page.tsx | /dashboard/bookmarks | apps/web/app/dashboard/bookmarks/page.tsx:1 |
| @karakeep/web | apps/web/app/dashboard/archive/page.tsx | /dashboard/archive | apps/web/app/dashboard/archive/page.tsx:1 |
| @karakeep/web | apps/web/app/dashboard/favourites/page.tsx | /dashboard/favourites | apps/web/app/dashboard/favourites/page.tsx:1 |
| @karakeep/web | apps/web/app/dashboard/cleanups/page.tsx | /dashboard/cleanups | apps/web/app/dashboard/cleanups/page.tsx:1 |
| @karakeep/web | apps/web/app/dashboard/highlights/page.tsx | /dashboard/highlights | apps/web/app/dashboard/highlights/page.tsx:1 |
| @karakeep/web | apps/web/app/dashboard/search/page.tsx | /dashboard/search | apps/web/app/dashboard/search/page.tsx:1 |
| @karakeep/web | apps/web/app/dashboard/lists/page.tsx | /dashboard/lists | apps/web/app/dashboard/lists/page.tsx:1 |
| @karakeep/web | apps/web/app/dashboard/lists/[listId]/page.tsx | /dashboard/lists/[listId] | apps/web/app/dashboard/lists/[listId]/page.tsx:1 |
| @karakeep/web | apps/web/app/dashboard/tags/page.tsx | /dashboard/tags | apps/web/app/dashboard/tags/page.tsx:1 |
| @karakeep/web | apps/web/app/dashboard/tags/[tagId]/page.tsx | /dashboard/tags/[tagId] | apps/web/app/dashboard/tags/[tagId]/page.tsx:1 |
| @karakeep/web | apps/web/app/dashboard/feeds/[feedId]/page.tsx | /dashboard/feeds/[feedId] | apps/web/app/dashboard/feeds/[feedId]/page.tsx:1 |
| @karakeep/web | apps/web/app/dashboard/preview/[bookmarkId]/page.tsx | /dashboard/preview/[bookmarkId] | apps/web/app/dashboard/preview/[bookmarkId]/page.tsx:1 |
| @karakeep/web | apps/web/app/dashboard/@modal/(.)preview/[bookmarkId]/page.tsx | /dashboard/(.)preview/[bookmarkId] (modal slot) | apps/web/app/dashboard/@modal/(.)preview/[bookmarkId]/page.tsx:1 |
| @karakeep/web | apps/web/app/dashboard/@modal/[...catchAll]/page.tsx | /dashboard/[...catchAll] (modal slot) | apps/web/app/dashboard/@modal/[...catchAll]/page.tsx:1 |
| @karakeep/web | apps/web/app/settings/page.tsx | /settings | apps/web/app/settings/page.tsx:1 |
| @karakeep/web | apps/web/app/settings/info/page.tsx | /settings/info | apps/web/app/settings/info/page.tsx:1 |
| @karakeep/web | apps/web/app/settings/preferences/page.tsx | /settings/preferences | apps/web/app/settings/preferences/page.tsx:1 |
| @karakeep/web | apps/web/app/settings/reading/page.tsx | /settings/reading | apps/web/app/settings/reading/page.tsx:1 |
| @karakeep/web | apps/web/app/settings/ai/page.tsx | /settings/ai | apps/web/app/settings/ai/page.tsx:1 |
| @karakeep/web | apps/web/app/settings/api-keys/page.tsx | /settings/api-keys | apps/web/app/settings/api-keys/page.tsx:1 |
| @karakeep/web | apps/web/app/settings/assets/page.tsx | /settings/assets | apps/web/app/settings/assets/page.tsx:1 |
| @karakeep/web | apps/web/app/settings/backups/page.tsx | /settings/backups | apps/web/app/settings/backups/page.tsx:1 |
| @karakeep/web | apps/web/app/settings/broken-links/page.tsx | /settings/broken-links | apps/web/app/settings/broken-links/page.tsx:1 |
| @karakeep/web | apps/web/app/settings/cleanups/page.tsx | /settings/cleanups | apps/web/app/settings/cleanups/page.tsx:1 |
| @karakeep/web | apps/web/app/settings/feeds/page.tsx | /settings/feeds | apps/web/app/settings/feeds/page.tsx:1 |
| @karakeep/web | apps/web/app/settings/import/page.tsx | /settings/import | apps/web/app/settings/import/page.tsx:1 |
| @karakeep/web | apps/web/app/settings/import/[sessionId]/page.tsx | /settings/import/[sessionId] | apps/web/app/settings/import/[sessionId]/page.tsx:1 |
| @karakeep/web | apps/web/app/settings/rules/page.tsx | /settings/rules | apps/web/app/settings/rules/page.tsx:1 |
| @karakeep/web | apps/web/app/settings/stats/page.tsx | /settings/stats | apps/web/app/settings/stats/page.tsx:1 |
| @karakeep/web | apps/web/app/settings/subscription/page.tsx | /settings/subscription | apps/web/app/settings/subscription/page.tsx:1 |
| @karakeep/web | apps/web/app/settings/webhooks/page.tsx | /settings/webhooks | apps/web/app/settings/webhooks/page.tsx:1 |
| @karakeep/web | apps/web/app/admin/page.tsx | /admin | apps/web/app/admin/page.tsx:1 |
| @karakeep/web | apps/web/app/admin/overview/page.tsx | /admin/overview | apps/web/app/admin/overview/page.tsx:1 |
| @karakeep/web | apps/web/app/admin/users/page.tsx | /admin/users | apps/web/app/admin/users/page.tsx:1 |
| @karakeep/web | apps/web/app/admin/background_jobs/page.tsx | /admin/background_jobs | apps/web/app/admin/background_jobs/page.tsx:1 |
| @karakeep/web | apps/web/app/admin/admin_tools/page.tsx | /admin/admin_tools | apps/web/app/admin/admin_tools/page.tsx:1 |

### trpc_router

| module | namespace | symbol | at |
| --- | --- | --- | --- |
| @karakeep/trpc | bookmarks | packages/trpc/routers/bookmarks.ts::bookmarksAppRouter | packages/trpc/routers/_app.ts:23 |
| @karakeep/trpc | apiKeys | packages/trpc/routers/apiKeys.ts::apiKeysAppRouter | packages/trpc/routers/_app.ts:24 |
| @karakeep/trpc | users | packages/trpc/routers/users.ts::usersAppRouter | packages/trpc/routers/_app.ts:25 |
| @karakeep/trpc | lists | packages/trpc/routers/lists.ts::listsAppRouter | packages/trpc/routers/_app.ts:26 |
| @karakeep/trpc | tags | packages/trpc/routers/tags.ts::tagsAppRouter | packages/trpc/routers/_app.ts:27 |
| @karakeep/trpc | prompts | packages/trpc/routers/prompts.ts::promptsAppRouter | packages/trpc/routers/_app.ts:28 |
| @karakeep/trpc | admin | packages/trpc/routers/admin.ts::adminAppRouter | packages/trpc/routers/_app.ts:29 |
| @karakeep/trpc | feeds | packages/trpc/routers/feeds.ts::feedsAppRouter | packages/trpc/routers/_app.ts:30 |
| @karakeep/trpc | backups | packages/trpc/routers/backups.ts::backupsAppRouter | packages/trpc/routers/_app.ts:31 |
| @karakeep/trpc | highlights | packages/trpc/routers/highlights.ts::highlightsAppRouter | packages/trpc/routers/_app.ts:32 |
| @karakeep/trpc | importSessions | packages/trpc/routers/importSessions.ts::importSessionsRouter | packages/trpc/routers/_app.ts:33 |
| @karakeep/trpc | webhooks | packages/trpc/routers/webhooks.ts::webhooksAppRouter | packages/trpc/routers/_app.ts:34 |
| @karakeep/trpc | assets | packages/trpc/routers/assets.ts::assetsAppRouter | packages/trpc/routers/_app.ts:35 |
| @karakeep/trpc | rules | packages/trpc/routers/rules.ts::rulesAppRouter | packages/trpc/routers/_app.ts:36 |
| @karakeep/trpc | invites | packages/trpc/routers/invites.ts::invitesAppRouter | packages/trpc/routers/_app.ts:37 |
| @karakeep/trpc | publicBookmarks | packages/trpc/routers/publicBookmarks.ts::publicBookmarks | packages/trpc/routers/_app.ts:38 |
| @karakeep/trpc | subscriptions | packages/trpc/routers/subscriptions.ts::subscriptionsRouter | packages/trpc/routers/_app.ts:39 |
| @karakeep/trpc | config | packages/trpc/routers/config.ts::configAppRouter | packages/trpc/routers/_app.ts:40 |
| @karakeep/trpc | problemReports | packages/trpc/routers/problemReports.ts::problemReportsAppRouter | packages/trpc/routers/_app.ts:41 |

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| @karakeep/web | docker/root/etc/s6-overlay/s6-rc.d/svc-web/run | docker/root/etc/s6-overlay/s6-rc.d/svc-web/run:5 | Next.js standalone server (node server.js) on PORT, default 3000 |
| @karakeep/workers | apps/workers/index.ts::main | apps/workers/index.ts:239 | Starts the queue workers, cron schedulers and the workers HTTP server on WORKERS_PORT; with the sandbox server enabled it serves only the sandbox routes |
| @karakeep/db | packages/db/migrate.ts | packages/db/migrate.ts:13 | Applies the Drizzle SQLite migrations (run by init-db-migration in the image) |
| @karakeep/cli | apps/cli/src/index.ts | apps/cli/src/index.ts:106 | karakeep CLI (commander) talking to the server over tRPC and REST |
| @karakeep/mcp | apps/mcp/src/index.ts | apps/mcp/src/index.ts:11 | MCP server over stdio backed by the REST API through @karakeep/sdk |
| @karakeep/browser-extension | apps/browser-extension/src/background/background.ts | apps/browser-extension/manifest.json:32 | Manifest V3 service worker; popup and options page served from index.html |
| @karakeep/browser-extension | apps/browser-extension/src/main.tsx | apps/browser-extension/src/main.tsx:43 | React popup and options UI |
| @karakeep/mobile | apps/mobile/index.ts | apps/mobile/index.ts:1 | Expo Router entry of the mobile app |

### job

| module | what | symbol | at |
| --- | --- | --- | --- |
| @karakeep/workers | Link crawler (link_crawler_queue) | packages/shared-server/src/queues.ts::LinkCrawlerQueue | apps/workers/index.ts:41 |
| @karakeep/workers | Low-priority link crawler (low_priority_crawler_queue) | packages/shared-server/src/queues.ts::LowPriorityCrawlerQueue | apps/workers/index.ts:46 |
| @karakeep/workers | Embeddings (embeddings_queue) | packages/shared-server/src/queues.ts::EmbeddingsQueue | apps/workers/index.ts:51 |
| @karakeep/workers | AI tagging and summarization (openai_queue) | packages/shared-server/src/queues.ts::OpenAIQueue | apps/workers/index.ts:57 |
| @karakeep/workers | Search indexing (searching_indexing) | packages/shared-server/src/queues.ts::SearchIndexingQueue | apps/workers/index.ts:62 |
| @karakeep/workers | Admin maintenance tasks (admin_maintenance_queue) | packages/shared-server/src/queues.ts::AdminMaintenanceQueue | apps/workers/index.ts:68 |
| @karakeep/workers | Video download (video_queue) | packages/shared-server/src/queues.ts::VideoWorkerQueue | apps/workers/index.ts:73 |
| @karakeep/workers | RSS feed fetch (feed_queue) | packages/shared-server/src/queues.ts::FeedQueue | apps/workers/index.ts:80 |
| @karakeep/workers | Asset preprocessing: OCR, PDF text, thumbnails (asset_preprocessing_queue) | packages/shared-server/src/queues.ts::AssetPreprocessingQueue | apps/workers/index.ts:86 |
| @karakeep/workers | Outgoing webhooks (webhook_queue) | packages/shared-server/src/queues.ts::WebhookQueue | apps/workers/index.ts:91 |
| @karakeep/workers | Rule engine (rule_engine_queue) | packages/shared-server/src/queues.ts::RuleEngineQueue | apps/workers/index.ts:96 |
| @karakeep/workers | Backups (backup_queue) | packages/shared-server/src/queues.ts::BackupQueue | apps/workers/index.ts:103 |
| @karakeep/workers | Import sessions (polls import staging rows, no queue) | apps/workers/workers/importWorker.ts::ImportWorker | apps/workers/index.ts:109 |

### scheduled

| module | what | symbol | at |
| --- | --- | --- | --- |
| @karakeep/workers | Daily backup scheduling (0 0 * * *) | apps/workers/workers/backupWorker.ts::BackupSchedulingWorker | apps/workers/workers/backupWorker.ts:41 |
| @karakeep/workers | Hourly RSS feed refresh (0 * * * *) | apps/workers/workers/feedWorker.ts::FeedRefreshingWorker | apps/workers/workers/feedWorker.ts:60 |

### test

| module | what | at | runner | scope |
| --- | --- | --- | --- | --- |
| @karakeep/e2e_tests | End-to-end suite: API, worker and asset tests plus Playwright web tests against the docker compose stack (32 test files) | packages/e2e_tests/vitest.config.ts:13 | vitest | integration |
| @karakeep/plugins | Plugin tests; the Restate and Redis ones start their own containers (6 test files) | packages/plugins/vitest.config.ts:14 | vitest | integration |
| @karakeep/mcp | MCP tool tests (6 files) | apps/mcp/vitest.config.ts:9 | vitest | unit |
| @karakeep/mobile | Mobile lib tests (6 files) | apps/mobile/vitest.config.mts:9 | vitest | unit |
| @karakeep/web | Web app unit tests (10 files) | apps/web/vitest.config.ts | vitest | unit |
| @karakeep/workers | Worker unit tests (18 files) | apps/workers/package.json:86 | vitest | unit |
| @karakeep/api | REST API tests (3 files) | packages/api/package.json:13 | vitest | unit |
| @karakeep/shared | Shared library tests (14 files) | packages/shared/vitest.config.ts | vitest | unit |
| @karakeep/shared-server | Shared server tests (2 files) | packages/shared-server/vitest.config.ts | vitest | unit |
| @karakeep/trpc | tRPC router and model tests on an in-memory SQLite database (26 files) | packages/trpc/vitest.config.ts | vitest | unit |

## 10. Routes and their callers

| module | method | path | caller | handler |
| --- | --- | --- | --- | --- |
| @karakeep/api | * | /api/trpc/* | apps/web/lib/providers.tsx:82 | packages/api/routes/trpc.ts |
| @karakeep/api | * | /api/trpc/* | packages/shared-react/providers/trpc-provider.tsx:46 | packages/api/routes/trpc.ts |
| @karakeep/api | * | /api/trpc/* | apps/browser-extension/src/utils/trpc.ts:101 | packages/api/routes/trpc.ts |
| @karakeep/api | * | /api/trpc/* | apps/cli/src/lib/trpc.ts:13 | packages/api/routes/trpc.ts |
| @karakeep/api | POST | /api/trpc/users.create | tools/seed-snapshot/src/index.ts:439 | packages/trpc/routers/users.ts |
| @karakeep/web | POST | /api/auth/sign-in/email | apps/web/lib/auth/client.ts:97 | apps/web/server/auth.ts::auth |
| @karakeep/web | POST | /api/auth/sign-up/email | apps/web/lib/auth/client.ts:125 | apps/web/server/auth.ts::auth |
| @karakeep/web | POST | /api/auth/sign-up/email | packages/e2e_tests/utils/api.ts:49 | apps/web/server/auth.ts::auth |
| @karakeep/web | POST | /api/auth/sign-up/email | tools/seed-snapshot/src/index.ts:464 | apps/web/server/auth.ts::auth |
| @karakeep/web | POST | /api/auth/sign-up/email | packages/benchmarks/src/trpc.ts:35 | apps/web/server/auth.ts::auth |
| @karakeep/web | GET | /api/bookmarks/export | apps/web/components/settings/ImportExport.tsx:67 | apps/web/app/api/bookmarks/export/route.tsx::GET |
| @karakeep/api | POST | /api/assets | apps/web/lib/hooks/upload-file.ts:21 | packages/api/routes/assets.ts |
| @karakeep/api | POST | /api/assets | apps/mobile/lib/upload.ts:60 | packages/api/routes/assets.ts |
| @karakeep/api | POST | /api/assets | apps/browser-extension/src/utils/singlefile.ts:101 | packages/api/routes/assets.ts |
| @karakeep/api | POST | /api/assets | tools/seed-snapshot/src/index.ts:515 | packages/api/routes/assets.ts |
| @karakeep/api | GET | /api/assets/:assetId | apps/web/components/dashboard/preview/LinkContentSection.tsx:74 | packages/api/routes/assets.ts |
| @karakeep/api | GET | /api/assets/:assetId | apps/mobile/lib/hooks.ts:16 | packages/api/routes/assets.ts |
| @karakeep/api | GET | /api/assets/:assetId | apps/cli/src/commands/dump.ts:419 | packages/api/routes/assets.ts |
| @karakeep/api | GET | /api/health | apps/mobile/app/test-connection.tsx:84 | packages/api/routes/health.ts |
| @karakeep/api | GET | /api/health | apps/mobile/lib/useConnectionStatus.tsx:54 | packages/api/routes/health.ts |
| @karakeep/api | GET | /api/health | packages/benchmarks/src/startContainers.ts:24 | packages/api/routes/health.ts |
| @karakeep/api | GET | /api/health | tools/seed-snapshot/src/index.ts:327 | packages/api/routes/health.ts |
| @karakeep/api | GET | /api/version | apps/mobile/lib/hooks.ts:27 | packages/api/routes/version.ts |
| @karakeep/api | GET | /api/v1/rss/lists/:listId | apps/web/components/public/lists/PublicListHeader.tsx:24 | packages/api/routes/rss.ts |
| @karakeep/api | GET | /api/v1/assets/:assetId | apps/cli/src/commands/assets.ts:56 | packages/api/routes/assets.ts |
| @karakeep/api | POST | /api/v1/assets | apps/cli/src/commands/bookmarks.ts:259 | packages/api/routes/assets.ts |
| @karakeep/api | POST | /api/v1/bookmarks/singlefile | apps/cli/src/commands/bookmarks.ts:350 | packages/api/routes/bookmarks.ts |
| @karakeep/api | GET | /api/v1/bookmarks/:bookmarkId/content | apps/cli/src/commands/bookmarks.ts:450 | packages/api/routes/bookmarks.ts |
| @karakeep/api | GET | /api/v1/assets/:assetId/signed-url | apps/mcp/src/assets.ts:16 | packages/api/routes/assets.ts |
| @karakeep/api | GET | /api/v1/bookmarks/search | apps/mcp/src/bookmarks.ts:63 | packages/api/routes/bookmarks.ts |
| @karakeep/api | GET | /api/v1/bookmarks/:bookmarkId | apps/mcp/src/bookmarks.ts:110 | packages/api/routes/bookmarks.ts |
| @karakeep/api | GET | /api/v1/bookmarks/:bookmarkId/lists | apps/mcp/src/bookmarks.ts:146 | packages/api/routes/bookmarks.ts |
| @karakeep/api | POST | /api/v1/bookmarks | apps/mcp/src/bookmarks.ts:192 | packages/api/routes/bookmarks.ts |
| @karakeep/api | PATCH | /api/v1/bookmarks/:bookmarkId | apps/mcp/src/bookmarks.ts:269 | packages/api/routes/bookmarks.ts |
| @karakeep/api | DELETE | /api/v1/bookmarks/:bookmarkId | apps/mcp/src/bookmarks.ts:370 | packages/api/routes/bookmarks.ts |
| @karakeep/api | GET | /api/v1/highlights | apps/mcp/src/highlights.ts:30 | packages/api/routes/highlights.ts |
| @karakeep/api | GET | /api/v1/bookmarks/:bookmarkId/highlights | apps/mcp/src/highlights.ts:70 | packages/api/routes/bookmarks.ts |
| @karakeep/api | GET | /api/v1/highlights/:highlightId | apps/mcp/src/highlights.ts:111 | packages/api/routes/highlights.ts |
| @karakeep/api | POST | /api/v1/highlights | apps/mcp/src/highlights.ts:170 | packages/api/routes/highlights.ts |
| @karakeep/api | PATCH | /api/v1/highlights/:highlightId | apps/mcp/src/highlights.ts:215 | packages/api/routes/highlights.ts |
| @karakeep/api | DELETE | /api/v1/highlights/:highlightId | apps/mcp/src/highlights.ts:246 | packages/api/routes/highlights.ts |
| @karakeep/api | GET | /api/v1/lists | apps/mcp/src/lists.ts:21 | packages/api/routes/lists.ts |
| @karakeep/api | GET | /api/v1/lists/:listId | apps/mcp/src/lists.ts:47 | packages/api/routes/lists.ts |
| @karakeep/api | PATCH | /api/v1/lists/:listId | apps/mcp/src/lists.ts:121 | packages/api/routes/lists.ts |
| @karakeep/api | DELETE | /api/v1/lists/:listId | apps/mcp/src/lists.ts:166 | packages/api/routes/lists.ts |
| @karakeep/api | PUT | /api/v1/lists/:listId/bookmarks/:bookmarkId | apps/mcp/src/lists.ts:201 | packages/api/routes/lists.ts |
| @karakeep/api | DELETE | /api/v1/lists/:listId/bookmarks/:bookmarkId | apps/mcp/src/lists.ts:236 | packages/api/routes/lists.ts |
| @karakeep/api | GET | /api/v1/lists/:listId/bookmarks | apps/mcp/src/lists.ts:295 | packages/api/routes/lists.ts |
| @karakeep/api | POST | /api/v1/lists | apps/mcp/src/lists.ts:342 | packages/api/routes/lists.ts |
| @karakeep/api | POST | /api/v1/bookmarks/:bookmarkId/tags | apps/mcp/src/tags.ts:22 | packages/api/routes/bookmarks.ts |
| @karakeep/api | DELETE | /api/v1/bookmarks/:bookmarkId/tags | apps/mcp/src/tags.ts:56 | packages/api/routes/bookmarks.ts |
| @karakeep/api | GET | /api/v1/tags | apps/mcp/src/tags.ts:114 | packages/api/routes/tags.ts |
| @karakeep/api | GET | /api/v1/tags/:tagId | apps/mcp/src/tags.ts:151 | packages/api/routes/tags.ts |
| @karakeep/api | PATCH | /api/v1/tags/:tagId | apps/mcp/src/tags.ts:185 | packages/api/routes/tags.ts |
| @karakeep/api | DELETE | /api/v1/tags/:tagId | apps/mcp/src/tags.ts:228 | packages/api/routes/tags.ts |
| @karakeep/api | GET | /api/v1/tags/:tagId/bookmarks | apps/mcp/src/tags.ts:289 | packages/api/routes/tags.ts |
| @karakeep/api | GET | /api/v1/bookmarks | tools/compare-models/src/apiClient.ts:40 | packages/api/routes/bookmarks.ts |
| @karakeep/workers | POST | /sandbox/v1/* | apps/workers/workers/sandbox/client.ts:42 | apps/workers/workers/sandbox/server.ts |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| sqlite | better-sqlite3 opens the main database file (DATA_DIR/db.db) | packages/db/sqlite.ts:16 |
| sqlite | liteque opens the job queue database DATA_DIR/queue.db | packages/plugins/queue-liteque/src/index.ts:66 |
| meilisearch | Meilisearch client for the bookmarks full-text index | packages/plugins/search-meilisearch/src/index.ts:139 |
| meilisearch | Meilisearch client used as the embeddings vector store | packages/plugins/vectorstore-meilisearch/src/index.ts:166 |
| Headless Chrome | Playwright connects to a browser over BROWSER_WEBSOCKET_URL | apps/workers/workers/utils/browser.ts:222 |
| Headless Chrome | Playwright connects over CDP to BROWSER_WEB_URL | apps/workers/workers/utils/browser.ts:238 |
| openai | OpenAI-compatible client for tagging, summaries and image inference | packages/shared/inference.ts:202 |
| openai | OpenAI embeddings request | packages/shared/inference.ts:271 |
| ollama | Ollama client for local inference | packages/shared/inference.ts:470 |
| ollama | Ollama embeddings request | packages/shared/inference.ts:603 |
| stripe | Stripe client for checkout and billing portal sessions | packages/trpc/routers/subscriptions.ts:39 |
| revenuecat | RevenueCat REST API reads a customer's entitlements | packages/trpc/lib/revenueCat.ts:184 |
| revenuecat | RevenueCat SDK configured in the mobile app for in-app purchases | apps/mobile/lib/purchases.ts:21 |
| cloudflare.turnstile | Server-side verification of a Turnstile sign-up token | packages/trpc/lib/turnstile.ts:33 |
| Custom OIDC provider | Better Auth generic OAuth provider configured from OAUTH_* settings | apps/web/server/auth.ts:379 |
| SMTP mail server | Nodemailer sends verification, reset and invitation e-mails | packages/trpc/email.ts:95 |
| aws.s3 | S3 client of the S3 asset store | packages/plugins/assetstore-s3/index.ts:27 |
| redis | Redis client of the Redis rate limiter | packages/plugins/ratelimit-redis/src/index.ts:157 |
| Restate | Restate ingress client of the Restate queue provider | packages/plugins/queue-restate/src/index.ts:136 |
| otel-collector | OTLP trace exporter | packages/shared-server/src/tracing.ts:73 |
| otel-collector | OTLP log exporter for event logs | packages/shared-server/src/eventLogger.ts:95 |
| sentry | Sentry error reporting in the mobile app | apps/mobile/app/_layout.tsx:25 |
| github | Fetches a release from the GitHub API for the changelog link | apps/web/components/shared/sidebar/SidebarVersion.tsx:94 |
| github | Latest release lookup for the admin new-release check | apps/web/components/admin/BasicStats.tsx:18 |
| yt-dlp | Runs yt-dlp to download a bookmark's video | apps/workers/workers/video/localVideoDownloader.ts:72 |
| monolith | Runs monolith to archive a full page | apps/workers/workers/crawler/localCrawler.ts:171 |
| User webhook endpoints | POSTs bookmark events to the user's webhook URLs | apps/workers/workers/webhookWorker.ts:136 |
| expodev | EAS local build of the Android app bundle | .github/workflows/android.yml:40 |
| Google Play | EAS submit of the Android bundle to the internal track | .github/workflows/android.yml:54 |
| app-store | EAS submit of the iOS build | .github/workflows/ios.yml:43 |
| npm | Publishes @karakeep/cli to npm | .github/workflows/cli.yml:35 |
| npm | Publishes @karakeep/mcp to npm | .github/workflows/mcp.yml:27 |
| GitHub Container Registry | Creates the multi-arch image manifests on ghcr.io | .github/workflows/docker.yml:102 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| sqlite/user | SQLite table (Drizzle ORM) | packages/db/schema.ts:44 | entità | apps/web/server/auth.ts:438, packages/trpc/models/users.ts:99, packages/trpc/lib/subscriptionEntitlements.ts:56 | apps/web/server/auth.ts:175, apps/workers/workers/backupWorker.ts:46 |
| sqlite/account | SQLite table (Drizzle ORM) | packages/db/schema.ts:127 | entità | apps/web/server/auth.ts:438, packages/trpc/auth.ts:242, packages/trpc/models/users.ts:118 | packages/trpc/auth.ts:206 |
| sqlite/session | SQLite table (Drizzle ORM) | packages/db/schema.ts:165 | entità | apps/web/server/auth.ts:438, packages/trpc/routers/admin.ts:629 | apps/web/server/auth.ts:438 |
| sqlite/verificationToken | SQLite table (Drizzle ORM) | packages/db/schema.ts:188 | entità | apps/web/server/auth.ts:438 | apps/web/server/auth.ts:438 |
| sqlite/apiKey | SQLite table (Drizzle ORM) | packages/db/schema.ts:213 | entità | packages/trpc/auth.ts:48, packages/trpc/auth.ts:73, packages/trpc/auth.ts:160 | packages/trpc/auth.ts:118, packages/trpc/routers/apiKeys.ts:80 |
| sqlite/bookmarks | SQLite table (Drizzle ORM) | packages/db/schema.ts:236 | entità | apps/workers/workers/assetPreprocessingWorker.ts:86, apps/workers/workers/assetPreprocessingWorker.ts:97 | apps/workers/workerUtils.ts:20, apps/workers/workers/adminMaintenance/tasks/purgeBookmarksOverQuota.ts:52 |
| sqlite/bookmarkLinks | SQLite table (Drizzle ORM) | packages/db/schema.ts:312 | entità | apps/workers/workers/crawlerWorker.ts:175, apps/workers/workers/crawlerWorker.ts:198 | apps/workers/workers/crawlerWorker.ts:547, packages/trpc/lib/search.ts:162 |
| sqlite/assets | SQLite table (Drizzle ORM) | packages/db/schema.ts:369 | entità | apps/workers/workerUtils.ts:13, apps/workers/workers/adminMaintenance/tasks/tidyAssets.ts:45 | packages/api/routes/public/assets.ts:40, packages/shared-server/src/services/quotaService.ts:128 |
| sqlite/highlights | SQLite table (Drizzle ORM) | packages/db/schema.ts:419 | entità | packages/trpc/models/highlights.repo.ts:45, packages/trpc/models/highlights.repo.ts:171 | packages/trpc/models/highlights.repo.ts:34, packages/trpc/lib/search.ts:222 |
| sqlite/userReadingProgress | SQLite table (Drizzle ORM) | packages/db/schema.ts:459 | entità | packages/trpc/routers/bookmarks.ts:977 | packages/trpc/routers/bookmarks.ts:1003 |
| sqlite/bookmarkTexts | SQLite table (Drizzle ORM) | packages/db/schema.ts:486 | entità | packages/trpc/routers/bookmarks.ts:420, packages/trpc/routers/bookmarks.ts:635 |  |
| sqlite/bookmarkAssets | SQLite table (Drizzle ORM) | packages/db/schema.ts:496 | entità | apps/workers/workers/assetPreprocessingWorker.ts:236, apps/workers/workers/crawlerWorker.ts:621 | packages/trpc/lib/search.ts:173, packages/trpc/routers/admin.ts:417 |
| sqlite/bookmarkTags | SQLite table (Drizzle ORM) | packages/db/schema.ts:510 | entità | apps/workers/workers/inference/tagging.ts:465, packages/trpc/models/tags.ts:65 | apps/workers/workers/inference/tagging.ts:599, packages/trpc/models/tags.ts:37 |
| sqlite/tagsOnBookmarks | SQLite table (Drizzle ORM) | packages/db/schema.ts:539 | entità | apps/workers/workers/inference/tagging.ts:480, packages/trpc/lib/ruleEngine.ts:272 | packages/trpc/lib/search.ts:74, packages/trpc/models/bookmarks.ts:575 |
| sqlite/bookmarkLists | SQLite table (Drizzle ORM) | packages/db/schema.ts:561 | entità | packages/trpc/models/lists.ts:318, packages/trpc/models/lists.ts:645 | packages/trpc/models/lists.ts:97, packages/trpc/lib/search.ts:97 |
| sqlite/bookmarksInLists | SQLite table (Drizzle ORM) | packages/db/schema.ts:592 | entità | packages/trpc/models/lists.ts:1244, packages/trpc/models/lists.ts:1286 | apps/web/app/api/bookmarks/export/route.tsx:64, apps/workers/workers/backupWorker.ts:364 |
| sqlite/listCollaborators | SQLite table (Drizzle ORM) | packages/db/schema.ts:623 | entità | packages/trpc/models/listInvitations.ts:127, packages/trpc/models/lists.ts:833 | packages/trpc/models/lists.ts:126, packages/trpc/models/listInvitations.ts:223 |
| sqlite/listInvitations | SQLite table (Drizzle ORM) | packages/db/schema.ts:649 | entità | packages/trpc/models/listInvitations.ts:123, packages/trpc/models/listInvitations.ts:153 | packages/trpc/models/listInvitations.ts:43 |
| sqlite/customPrompts | SQLite table (Drizzle ORM) | packages/db/schema.ts:682 | entità | packages/trpc/routers/prompts.ts:54, packages/trpc/routers/prompts.ts:70 | apps/workers/workers/inference/tagging.ts:193, apps/workers/workers/inference/summarize.ts:138 |
| sqlite/rssFeeds | SQLite table (Drizzle ORM) | packages/db/schema.ts:743 | entità | apps/workers/workers/feedWorker.ts:135, apps/workers/workers/feedWorker.ts:150 | apps/workers/workers/feedWorker.ts:65, packages/trpc/models/feeds.repo.ts:17 |
| sqlite/webhooks | SQLite table (Drizzle ORM) | packages/db/schema.ts:771 | entità | packages/trpc/models/webhooks.repo.ts:28, packages/trpc/models/webhooks.repo.ts:56 | apps/workers/workers/webhookWorker.ts:76, packages/trpc/models/webhooks.repo.ts:17 |
| sqlite/rssFeedImports | SQLite table (Drizzle ORM) | packages/db/schema.ts:791 | entità | apps/workers/workers/feedWorker.ts:363 | apps/workers/workers/feedWorker.ts:271, packages/trpc/lib/search.ts:138 |
| sqlite/backups | SQLite table (Drizzle ORM) | packages/db/schema.ts:820 | entità | packages/trpc/models/backups.ts:53, packages/trpc/models/backups.ts:93 | packages/trpc/models/backups.ts:18, packages/trpc/models/backups.ts:43 |
| sqlite/ruleEngineRules | SQLite table (Drizzle ORM) | packages/db/schema.ts:854 | entità | packages/trpc/models/rules.ts:92, packages/trpc/models/lists.ts:626 | packages/trpc/lib/ruleEngine.ts:114, packages/trpc/models/rules.ts:22 |
| sqlite/ruleEngineActions | SQLite table (Drizzle ORM) | packages/db/schema.ts:885 | entità | packages/trpc/models/rules.ts:109, packages/trpc/models/rules.ts:168 |  |
| sqlite/invites | SQLite table (Drizzle ORM) | packages/db/schema.ts:921 | entità | packages/trpc/routers/invites.ts:53, packages/trpc/routers/invites.ts:199 | packages/trpc/routers/invites.ts:39, packages/trpc/routers/invites.ts:97 |
| sqlite/subscriptions | SQLite table (Drizzle ORM) | packages/db/schema.ts:935 | entità | packages/trpc/routers/subscriptions.ts:181, packages/trpc/routers/subscriptions.ts:264 | packages/trpc/lib/subscriptionEntitlements.ts:21, packages/trpc/routers/admin.ts:1075 |
| sqlite/inAppSubscriptions | SQLite table (Drizzle ORM) | packages/db/schema.ts:983 | entità | packages/trpc/lib/revenueCat.ts:323 | packages/trpc/lib/revenueCat.ts:285, packages/trpc/lib/subscriptionEntitlements.ts:30 |
| sqlite/importSessions | SQLite table (Drizzle ORM) | packages/db/schema.ts:1011 | entità | apps/workers/workers/importWorker.ts:232, apps/workers/workers/importWorker.ts:494 | apps/workers/workers/importBatchSelection.ts:67, apps/workers/workers/importWorker.ts:272 |
| sqlite/importSessionBookmarks | SQLite table (Drizzle ORM) | packages/db/schema.ts:1059 | entità | packages/trpc/models/importSessions.repo.ts:173 |  |
| sqlite/importStagingBookmarks | SQLite table (Drizzle ORM) | packages/db/schema.ts:1080 | entità | apps/workers/workers/importWorker.ts:211, apps/workers/workers/importWorker.ts:364 | apps/workers/workers/importWorker.ts:311, apps/workers/workers/importWorker.ts:503 |
| sqlite/chatSessions | SQLite table (Drizzle ORM) | packages/db/schema.ts:702 | entità |  |  |
| sqlite/chatMessages | SQLite table (Drizzle ORM) | packages/db/schema.ts:722 | entità |  |  |
| sqlite/config | SQLite table (Drizzle ORM) | packages/db/schema.ts:849 | entità |  |  |
| sqlite/queue.db | liteque job queue SQLite database (DATA_DIR/queue.db) | packages/plugins/queue-liteque/src/index.ts:66 | archivio | packages/plugins/queue-liteque/src/index.ts | packages/plugins/queue-liteque/src/index.ts |
| meilisearch/bookmarks | Meilisearch index | packages/plugins/search-meilisearch/src/index.ts:135 | archivio | apps/workers/workers/searchWorker.ts:126 | packages/trpc/routers/bookmarks.ts:1108 |
| filesystem/assets | Asset files under ASSETS_DIR (DATA_DIR/assets by default) | packages/plugins/assetstore-filesystem/index.ts:13, packages/shared/config.ts:557 | archivio | apps/workers/workers/crawlerWorker.ts, apps/workers/workers/assetPreprocessingWorker.ts, apps/workers/workers/videoWorker.ts | packages/api/utils/assets.ts |
| cookies/hoarder-user-local-settings | Browser cookie of the web app | apps/web/lib/userLocalSettings/types.ts:3 | entità | apps/web/lib/userLocalSettings/userLocalSettings.ts:27 | apps/web/lib/userLocalSettings/userLocalSettings.ts:13 |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| packages/shared/config.ts:20, docker/Dockerfile:127 | PORT | packages/shared/config.ts:369 |
| packages/shared/config.ts:21 | WORKERS_HOST | packages/shared/config.ts:371 |
| packages/shared/config.ts:22 | WORKERS_PORT | packages/shared/config.ts:372 |
| packages/shared/config.ts:42, docker/.env.sample:5 | NEXTAUTH_URL | packages/shared/config.ts:377 |
| packages/shared/config.ts:47, .env.sample:3, docker/.env.sample:6 | NEXTAUTH_SECRET | packages/shared/config.ts:380, apps/web/server/auth.ts:424 |
| packages/shared/config.ts:196, .env.sample:2, docker/.env.sample:2 | DATA_DIR | packages/shared/config.ts:556, packages/db/drizzle.config.ts:7 |
| packages/shared/config.ts:197 | ASSETS_DIR | packages/shared/config.ts:557 |
| packages/plugins/search-meilisearch/src/env.ts:5, docker/.env.sample:3 | MEILI_ADDR | packages/plugins/search-meilisearch/src/index.ts:140 |
| packages/plugins/search-meilisearch/src/env.ts:6, docker/.env.sample:4 | MEILI_MASTER_KEY | packages/plugins/search-meilisearch/src/index.ts:141 |
| packages/shared/config.ts:121 | BROWSER_WEB_URL | packages/shared/config.ts:490 |
| packages/shared/config.ts:122 | BROWSER_WEBSOCKET_URL | packages/shared/config.ts:491 |
| packages/shared/config.ts:71 | OPENAI_API_KEY | packages/shared/config.ts:428 |
| packages/shared/config.ts:82 | OLLAMA_BASE_URL | packages/shared/config.ts:435 |
| packages/shared/config.ts:61 | OAUTH_WELLKNOWN_URL | packages/shared/config.ts:394 |
| packages/shared/config.ts:69 | TURNSTILE_SITE_KEY | packages/shared/config.ts:403 |
| packages/shared/config.ts:222 | SMTP_HOST | packages/shared/config.ts:410 |
| packages/shared/config.ts:180 | SANDBOX_REMOTE_URL | packages/shared/config.ts:534 |
| packages/shared/config.ts:234 | ASSET_STORE_S3_ENDPOINT | packages/shared/config.ts:596 |
| packages/shared/config.ts:219 | PROMETHEUS_AUTH_TOKEN | packages/shared/config.ts:607 |
| packages/shared/config.ts:276 | REDIS_URL | packages/shared/config.ts:614 |
| packages/shared/config.ts:279 | STRIPE_SECRET_KEY | packages/shared/config.ts:617 |
| packages/shared/config.ts:287 | REVENUECAT_SECRET_API_KEY | packages/shared/config.ts:626 |
| packages/shared/config.ts:353 | DB_WAL_MODE | packages/shared/config.ts:649 |
| packages/shared/config.ts:357 | OTEL_EXPORTER_OTLP_TRACES_ENDPOINT | packages/shared/config.ts:653 |
| packages/plugins/queue-restate/src/env.ts:13 | RESTATE_INGRESS_ADDR | packages/plugins/queue-restate/src/index.ts:136 |
| apps/mcp/src/shared.ts:14 | KARAKEEP_API_ADDR | apps/mcp/src/shared.ts:29 |
| apps/mcp/src/shared.ts:15, apps/cli/src/index.ts:64 | KARAKEEP_API_KEY | apps/mcp/src/shared.ts:33, apps/cli/src/index.ts:28 |
| apps/cli/src/index.ts:71, tools/compare-models/.env.example:3 | KARAKEEP_SERVER_ADDR | apps/cli/src/index.ts:30 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | targets | needs | in_daodan | also_in | before | whole_system | runner | scope | configured_in | evidence | surface | port | port_in | from_docs | env | note | shell |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | @karakeep/root |  |  | . | pnpm, install | ci | dichiarato | tooling/github/setup/action.yml:15 | pnpm install | Install every workspace package of the pnpm monorepo from pnpm-lock.yaml (the shared CI setup action, also run by start-dev.sh). | @karakeep/web, @karakeep/workers, @karakeep/browser-extension, @karakeep/cli, @karakeep/landing, @karakeep/mcp, @karakeep/mobile, @karakeep/docs, @karakeep/api, @karakeep/db, @karakeep/e2e_tests, @karakeep/plugins, @karakeep/shared, @karakeep/shared-server, @karakeep/trpc | `{"tools": [{"name": "pnpm", "at": "tooling/github/setup/action.yml:7"}, {"name": "node", "at": ".nvmrc"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @karakeep/db |  |  | . | pnpm, run, db:migrate | project | dichiarato | package.json:12 | db:migrate | Apply the Drizzle SQLite migrations of packages/db (node --import tsx migrate.ts) to the database under DATA_DIR. |  | `{"env": [{"name": "DATA_DIR", "at": "packages/shared/config.ts:196"}]}` | not measured | start-dev.sh:67, docs/docs/08-development/01-setup.md:93 | `[{"root": ".", "argv": ["pnpm", "install"], "declared_in": "tooling/github/setup/action.yml:15"}]` |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @karakeep/workers |  |  | . | pnpm, run, db:migrate:queue | project | dichiarato | package.json:13 | db:migrate:queue | Migrate the job queue database used by the workers (apps/workers scripts/migrateQueue.ts). |  | `{"env": [{"name": "DATA_DIR", "at": "packages/shared/config.ts:196"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @karakeep/seed-snapshot |  |  | . | pnpm, run, seed:apply | project | dichiarato | package.json:15 | seed:apply | Copy the committed seed snapshot (users test1, test2 and test3 with bookmarks) into the local data directory. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares |  |  |  | . | pnpm, dev:worktree, setup | project | dichiarato | scripts/dev-worktree.sh:8 | pnpm dev:worktree setup | Install dependencies if missing, add DATA_DIR and a generated NEXTAUTH_SECRET to .env, apply the seed snapshot on a fresh data directory, then migrate the database and the queue. |  |  | not measured |  |  | yes |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @karakeep/e2e_tests |  |  | packages/e2e_tests | pnpm, exec, playwright, install, --with-deps, chromium | ci | dichiarato | .github/workflows/ci.yml:192 | playwright install --with-deps chromium | Install the Playwright Chromium browser used by the web end-to-end tests. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | @karakeep/shared |  |  | packages/shared | pnpm, test | ci | dichiarato | .github/workflows/ci.yml:156 | pnpm test | Vitest unit tests of the shared package (14 test files). |  | `{"tools": [{"name": "pnpm", "at": "tooling/github/setup/action.yml:7"}]}` | not measured |  | `[{"root": ".", "argv": ["pnpm", "install"], "declared_in": "tooling/github/setup/action.yml:15"}]` |  | vitest | unit | packages/shared/vitest.config.ts |  |  |  |  |  |  |  |  |
| tests | @karakeep/trpc |  |  | packages/trpc | pnpm, test | ci | dichiarato | .github/workflows/ci.yml:160 | pnpm test | Vitest tests of the tRPC routers (26 test files) against a migrated in-memory SQLite database. |  | `{"tools": [{"name": "pnpm", "at": "tooling/github/setup/action.yml:7"}]}` | not measured |  | `[{"root": ".", "argv": ["pnpm", "install"], "declared_in": "tooling/github/setup/action.yml:15"}]` |  | vitest | integration | packages/trpc/vitest.config.ts | packages/trpc/testUtils.ts:29 |  |  |  |  |  |  |  |
| tests | @karakeep/workers |  |  | apps/workers | pnpm, test | ci | dichiarato | .github/workflows/ci.yml:164 | pnpm test | Vitest unit tests of the workers (vitest run; 18 test files: HTML parsing, feed parser, crawler and sandbox helpers). |  | `{"tools": [{"name": "pnpm", "at": "tooling/github/setup/action.yml:7"}]}` | not measured |  | `[{"root": ".", "argv": ["pnpm", "install"], "declared_in": "tooling/github/setup/action.yml:15"}]` |  | vitest | unit |  |  |  |  |  |  |  |  |  |
| tests | @karakeep/web |  |  | apps/web | pnpm, test | ci | dichiarato | .github/workflows/ci.yml:168 | pnpm test | Vitest tests of the Next.js web app (10 test files). |  | `{"tools": [{"name": "pnpm", "at": "tooling/github/setup/action.yml:7"}]}` | not measured |  | `[{"root": ".", "argv": ["pnpm", "install"], "declared_in": "tooling/github/setup/action.yml:15"}]` |  | vitest | unit | apps/web/vitest.config.ts |  |  |  |  |  |  |  |  |
| tests | @karakeep/api |  |  | packages/api | pnpm, test | ci | dichiarato | .github/workflows/ci.yml:172 | pnpm test | Vitest tests of the Hono REST API package (3 test files: rate limit, read-only mode, readable content). |  | `{"tools": [{"name": "pnpm", "at": "tooling/github/setup/action.yml:7"}]}` | not measured |  | `[{"root": ".", "argv": ["pnpm", "install"], "declared_in": "tooling/github/setup/action.yml:15"}]` |  | vitest | unit |  |  |  |  |  |  |  |  |  |
| tests | @karakeep/shared-server |  |  | packages/shared-server | pnpm, test | ci | dichiarato | .github/workflows/ci.yml:176 | pnpm test | Vitest tests of the shared server package (2 test files). |  | `{"tools": [{"name": "pnpm", "at": "tooling/github/setup/action.yml:7"}]}` | not measured |  | `[{"root": ".", "argv": ["pnpm", "install"], "declared_in": "tooling/github/setup/action.yml:15"}]` |  | vitest | unit | packages/shared-server/vitest.config.ts |  |  |  |  |  |  |  |  |
| tests | @karakeep/mcp |  |  | apps/mcp | pnpm, test | ci | dichiarato | .github/workflows/ci.yml:180 | pnpm test | Vitest tests of the MCP server (6 test files). |  | `{"tools": [{"name": "pnpm", "at": "tooling/github/setup/action.yml:7"}]}` | not measured |  | `[{"root": ".", "argv": ["pnpm", "install"], "declared_in": "tooling/github/setup/action.yml:15"}]` |  | vitest | unit | apps/mcp/vitest.config.ts |  |  |  |  |  |  |  |  |
| tests | @karakeep/mobile |  |  | apps/mobile | pnpm, test | ci | dichiarato | .github/workflows/ci.yml:184 | pnpm test | Vitest tests of the Expo mobile app (vitest run; 6 test files). |  | `{"tools": [{"name": "pnpm", "at": "tooling/github/setup/action.yml:7"}]}` | not measured |  | `[{"root": ".", "argv": ["pnpm", "install"], "declared_in": "tooling/github/setup/action.yml:15"}]` |  | vitest | unit | apps/mobile/vitest.config.mts |  |  |  |  |  |  |  |  |
| tests | @karakeep/e2e_tests |  |  | packages/e2e_tests | pnpm, test | ci | dichiarato | .github/workflows/ci.yml:199 | pnpm test | End-to-end suite (32 test files: api, assetdb, docker, web with Playwright, workers): its global setup runs docker compose up of the built web image, a remote sandbox, Meilisearch, Chrome, nginx, Garage S3 and aimock, then tears it down. |  | `{"tools": [{"name": "docker", "at": "packages/e2e_tests/setup/startContainers.ts:58"}, {"name": "pnpm", "at": "tooling/github/setup/action.yml:7"}], "services": [{"name": "Meilisearch", "at": "packages/e2e_tests/docker-compose.yml:92"}, {"name": "Headless Chrome", "at": "packages/e2e_tests/docker-compose.yml:97"}], "env": [{"name": "E2E_TEST_NO_BUILD", "at": ".github/workflows/ci.yml:202"}]}` | not measured |  | `[{"root": "packages/e2e_tests", "argv": ["docker", "compose", "build", "web", "web-remote", "sandbox"], "declared_in": ".github/workflows/ci.yml:121"}, {"root": "packages/e2e_tests", "argv": ["pnpm", "exec", "playwright", "install", "--with-deps", "chromium"], "declared_in": ".github/workflows/ci.yml:192"}]` |  | vitest | integration | packages/e2e_tests/vitest.config.ts |  |  |  |  |  |  |  |  |
| tests | @karakeep/e2e_tests | Web app |  | packages/e2e_tests | pnpm, run, test:web | project | dichiarato | packages/e2e_tests/package.json:14 | vitest run tests/web | Only the Playwright browser tests of the web app (tests/web, 11 files), on the same docker compose stack. |  | `{"tools": [{"name": "docker", "at": "packages/e2e_tests/setup/startContainers.ts:58"}]}` | not measured |  | `[{"root": "packages/e2e_tests", "argv": ["pnpm", "exec", "playwright", "install", "--with-deps", "chromium"], "declared_in": ".github/workflows/ci.yml:192"}]` |  | vitest | ui | packages/e2e_tests/vitest.config.ts | packages/e2e_tests/tests/web/admin.test.ts:3 | web |  |  |  |  |  |  |
| tests | @karakeep/plugins |  |  | packages/plugins | pnpm, test | project | dichiarato | packages/plugins/package.json:25 | vitest | Vitest tests of the Restate queue and Redis rate-limit plugins, each starting its docker compose services in global setup; the CI step is commented out (ci.yml:186-188). |  | `{"tools": [{"name": "docker", "at": "packages/plugins/queue-restate/src/tests/setup/startContainers.ts"}], "services": [{"name": "Restate", "at": "packages/plugins/queue-restate/src/tests/docker-compose.yml"}, {"name": "Redis", "at": "packages/plugins/ratelimit-redis/src/tests/docker-compose.yml"}]}` | not measured |  |  |  | vitest | integration | packages/plugins/vitest.config.ts |  |  |  |  |  |  |  |  |
| tests | @karakeep/root |  |  | . | pnpm, test | project | dichiarato | package.json:28 | turbo test | Turborepo runs the test script of every workspace package that declares one. | @karakeep/web, @karakeep/workers, @karakeep/mcp, @karakeep/mobile, @karakeep/api, @karakeep/e2e_tests, @karakeep/plugins, @karakeep/shared, @karakeep/shared-server, @karakeep/trpc |  | not measured |  |  |  | vitest | unit | turbo.json |  |  |  |  |  |  |  |  |
| starts | @karakeep/web | Web app |  | . | pnpm, web | project | dichiarato | package.json:18 | "web" | Next.js dev server of the web app and its tRPC/REST API (next dev). |  | `{"services": [{"name": "Meilisearch", "at": "docker/docker-compose.dev.yml:57"}], "env": [{"name": "DATA_DIR", "at": "packages/shared/config.ts:196"}, {"name": "NEXTAUTH_SECRET", "at": "packages/shared/config.ts:47"}, {"name": "NEXTAUTH_URL", "at": "packages/shared/config.ts:42"}, {"name": "MEILI_ADDR", "at": "packages/plugins/search-meilisearch/src/env.ts:5"}]}` | not measured | start-dev.sh:70, docs/docs/08-development/01-setup.md:109 | `[{"root": ".", "argv": ["pnpm", "run", "db:migrate"], "declared_in": "package.json:12"}]` |  |  |  |  |  | web | 3000 | start-dev.sh:100 |  |  |  |  |
| starts | @karakeep/workers | Background workers |  | . | pnpm, workers | project | dichiarato | package.json:17 | "workers" | Background workers (crawler, inference, search, video, feeds, webhooks and others) with node --watch --import tsx index.ts; the metrics port defaults to a random one (WORKERS_PORT 0). |  | `{"services": [{"name": "Headless Chrome", "at": "docker/docker-compose.dev.yml:45"}, {"name": "Meilisearch", "at": "docker/docker-compose.dev.yml:57"}], "env": [{"name": "DATA_DIR", "at": "packages/shared/config.ts:196"}, {"name": "BROWSER_WEB_URL", "at": "packages/shared/config.ts:121"}, {"name": "MEILI_ADDR", "at": "packages/plugins/search-meilisearch/src/env.ts:5"}]}` | not measured | start-dev.sh:71, docs/docs/08-development/01-setup.md:116 | `[{"root": ".", "argv": ["pnpm", "run", "db:migrate"], "declared_in": "package.json:12"}]` |  |  |  |  |  |  |  |  |  |  |  |  |
| starts |  | Web app |  | . | pnpm, dev:worktree | project | dichiarato | package.json:20 | dev:worktree | Run setup, then the workers and next dev for this git worktree on the first free port in 3100-3199, and print the seed accounts; no Meilisearch or Chrome is started. |  |  | not measured |  | `[{"root": ".", "argv": ["pnpm", "dev:worktree", "setup"], "declared_in": "scripts/dev-worktree.sh:8"}]` | yes |  |  |  |  | web |  | scripts/dev-worktree.sh:11 |  |  |  |  |
| starts |  | Web app |  | . | ./start-dev.sh | project | dichiarato | docs/docs/08-development/01-setup.md:8 | ./start-dev.sh | Start Meilisearch (7700) and Chrome (9222) containers, install dependencies, migrate, then run pnpm web and pnpm workers in the background. |  | `{"tools": [{"name": "docker", "at": "start-dev.sh:28"}, {"name": "pnpm", "at": "start-dev.sh:20"}], "services": [{"name": "Meilisearch", "at": "start-dev.sh:28"}, {"name": "Headless Chrome", "at": "start-dev.sh:36"}]}` | not measured |  |  | yes |  |  |  |  | web | 3000 | start-dev.sh:100 | yes |  |  |  |
| starts |  | Web app |  | docker | docker, compose, up, -d | project | dichiarato | docs/docs/02-installation/01-docker.md:73 | docker compose up -d | Self-hosted stack: the published all-in-one image (web and workers under s6), the karakeep-chrome image and Meilisearch, configured from a .env file. |  | `{"tools": [{"name": "docker", "at": "docker/docker-compose.yml"}], "env": [{"name": "NEXTAUTH_SECRET", "at": "docker/.env.sample:6"}, {"name": "NEXTAUTH_URL", "at": "docker/.env.sample:5"}, {"name": "MEILI_MASTER_KEY", "at": "docker/.env.sample:4"}, {"name": "KARAKEEP_VERSION", "at": "docker/docker-compose.yml:3"}]}` | not measured |  |  | yes |  |  | docker/docker-compose.yml |  | web | 3000 | docker/docker-compose.yml:11 | yes |  |  |  |
| starts |  | Web app |  | . | docker, compose, -f, docker/docker-compose.dev.yml, up | project | dichiarato | docs/docs/08-development/01-setup.md:204 | docker-compose.dev.yml up | Development stack in containers: a prep service installs and migrates, then web (pnpm web) and workers (pnpm workers) run from the mounted source beside Chrome and Meilisearch. |  | `{"tools": [{"name": "docker", "at": "docker/docker-compose.dev.yml"}]}` | not measured |  |  | yes |  |  | docker/docker-compose.dev.yml |  | web | 3000 | docker/docker-compose.dev.yml:15 | yes |  |  |  |
| starts | @karakeep/root |  |  | . | pnpm, dev | project | dichiarato | package.json:8 | turbo dev --parallel | Turborepo runs the dev script of every workspace package in parallel (web, extension, landing and others). | @karakeep/web, @karakeep/browser-extension, @karakeep/landing |  | not measured |  |  |  |  |  | turbo.json |  |  |  |  |  |  |  |  |
| starts | @karakeep/web | Web app |  | apps/web | pnpm, start | project | dichiarato | apps/web/package.json:12 | next start | Serve the built Next.js web app (next start). |  |  | not measured |  | `[{"root": "apps/web", "argv": ["pnpm", "build"], "declared_in": "apps/web/package.json:11"}]` |  |  |  |  |  | web | 3000 | packages/shared/config.ts:20 |  |  |  |  |
| starts | @karakeep/workers | Background workers |  | apps/workers | pnpm, run, start:prod | project | dichiarato | apps/workers/package.json:78 | node dist/index.js | Run the built workers bundle (node dist/index.js), as the s6 service of the image does. |  |  | not measured |  | `[{"root": "apps/workers", "argv": ["pnpm", "build"], "declared_in": "apps/workers/package.json:80"}]` |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | @karakeep/browser-extension | Browser extension |  | apps/browser-extension | pnpm, dev | project | dichiarato | apps/browser-extension/package.json:7 | vite | Vite dev server of the Chrome/Firefox extension (popup and background worker), to load unpacked in the browser. |  |  | not measured |  |  |  |  |  | apps/browser-extension/vite.config.ts |  | web | 5174 | apps/browser-extension/vite.config.ts:23 |  |  |  |  |
| starts | @karakeep/landing | Marketing site |  | apps/landing | pnpm, dev | project | dichiarato | apps/landing/package.json:8 | astro dev | Astro dev server of the marketing site; its port is not declared in the repository. |  |  | not measured |  |  |  |  |  |  |  | web |  |  |  |  |  |  |
| starts | @karakeep/docs | Documentation site |  | docs | pnpm, start | project | dichiarato | docs/package.json:7 | docusaurus start | Docusaurus dev server of the documentation site; its port is not declared in the repository. |  |  | not measured |  |  |  |  |  |  |  | web |  |  |  |  |  |  |
| starts | @karakeep/mobile | Mobile app |  | apps/mobile | pnpm, start | project | dichiarato | apps/mobile/package.json:8 | expo start | Expo dev server (Metro bundler) for the mobile app. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | @karakeep/mobile | Mobile app |  | apps/mobile | pnpm, android | project | dichiarato | apps/mobile/package.json:9 | expo run:android | Build and run the development variant of the app on an Android device or emulator. |  | `{"env": [{"name": "APP_VARIANT", "at": "apps/mobile/package.json:9"}]}` | not measured | package.json:21 |  |  |  |  |  |  | android |  |  |  |  |  |  |
| starts | @karakeep/mobile | Mobile app |  | apps/mobile | pnpm, ios | project | dichiarato | apps/mobile/package.json:12 | expo run:ios | Build and run the development variant of the app on an iOS simulator or device. |  | `{"env": [{"name": "APP_VARIANT", "at": "apps/mobile/package.json:12"}]}` | not measured | package.json:22 |  |  |  |  |  |  | ios |  |  |  |  |  |  |
| starts | @karakeep/mobile | Mobile app |  | apps/mobile | pnpm, web | project | dichiarato | apps/mobile/package.json:15 | expo start --web | Expo dev server serving the mobile app in a browser. |  |  | not measured |  |  |  |  |  |  |  | web |  |  |  |  |  |  |
| starts | @karakeep/cli | CLI |  | apps/cli | pnpm, run, run | project | dichiarato | apps/cli/package.json:37 | node --import tsx src/index.ts | Run the karakeep CLI from source against a server (API key and server address from flags, environment or the config file). |  | `{"env": [{"name": "KARAKEEP_API_KEY", "at": "apps/cli/src/index.ts:64"}, {"name": "KARAKEEP_SERVER_ADDR", "at": "apps/cli/src/index.ts:71"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | @karakeep/mcp | MCP server |  | apps/mcp | pnpm, run, run | project | dichiarato | apps/mcp/package.json:29 | node --import tsx src/index.ts | Run the MCP server from source over stdio, calling a Karakeep server with an API key. |  | `{"env": [{"name": "KARAKEEP_API_ADDR", "at": "apps/mcp/src/shared.ts:14"}, {"name": "KARAKEEP_API_KEY", "at": "apps/mcp/src/shared.ts:15"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | @karakeep/compare-models |  |  | tools/compare-models | pnpm, run, run | project | dichiarato | tools/compare-models/package.json:10 | node --env-file=./.env | Developer tool that compares the tags two inference models produce for a server's bookmarks, configured from tools/compare-models/.env. |  | `{"env": [{"name": "KARAKEEP_API_KEY", "at": "tools/compare-models/src/config.ts:5"}, {"name": "KARAKEEP_SERVER_ADDR", "at": "tools/compare-models/src/config.ts:6"}, {"name": "MODEL1_NAME", "at": "tools/compare-models/src/config.ts:7"}, {"name": "OPENAI_API_KEY", "at": "tools/compare-models/src/config.ts:9"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @karakeep/root |  |  | . | pnpm, build | project | dichiarato | package.json:7 | turbo build | Turborepo runs the build script of every workspace package. | @karakeep/web, @karakeep/workers, @karakeep/browser-extension, @karakeep/cli, @karakeep/landing, @karakeep/mcp, @karakeep/docs, @karakeep/sdk, @karakeep/compare-models |  | not measured |  |  |  |  |  | turbo.json |  |  |  |  |  |  |  |  |
| builds | @karakeep/web |  |  | apps/web | pnpm, build | project | dichiarato | apps/web/package.json:11 | next build | Next.js production build of the web app (next build --experimental-build-mode compile). |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @karakeep/workers |  |  | apps/workers | pnpm, build | project | dichiarato | apps/workers/package.json:80 | tsdown | Bundle the workers into dist with tsdown. |  |  | not measured | docker/Dockerfile:100 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @karakeep/workers |  |  | apps/workers | pnpm, run, build:watch | project | dichiarato | apps/workers/package.json:81 | tsdown --watch | Bundle the workers with tsdown, rebuilding on file changes. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | @karakeep/workers |  |  | apps/workers | pnpm, run, test:watch | project | dichiarato | apps/workers/package.json:87 | "test:watch": "vitest" | The workers' vitest unit tests in watch mode. |  |  | not measured |  |  |  | vitest | unit |  |  |  |  |  |  |  |  |  |
| tests | @karakeep/e2e_tests |  |  | packages/e2e_tests | pnpm, run, test:watch | project | dichiarato | packages/e2e_tests/package.json:15 | "test:watch": "vitest" | The end-to-end vitest suite in watch mode, against the docker compose stack its global setup starts. |  | `{"tools": [{"name": "docker", "at": "packages/e2e_tests/setup/startContainers.ts:58"}], "services": [{"name": "Meilisearch", "at": "packages/e2e_tests/docker-compose.yml:92"}, {"name": "Headless Chrome", "at": "packages/e2e_tests/docker-compose.yml:97"}]}` | not measured |  |  |  | vitest | integration | packages/e2e_tests/vitest.config.ts |  |  |  |  |  |  |  |  |
| builds | @karakeep/root |  |  | kubernetes | make, build | project | dichiarato | kubernetes/Makefile:14 | build: clean $(OUTPUT_FILE) | Render the Kubernetes manifests with kustomize build . into _manifest.yaml (Makefile:2, :11); make deploy then applies them. |  | `{"tools": [{"name": "kustomize", "at": "kubernetes/Makefile:5"}, {"name": "make", "at": "kubernetes/Makefile:14"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @karakeep/browser-extension |  |  | apps/browser-extension | pnpm, run, build, --outDir, dist-chrome | ci | dichiarato | .github/workflows/extension.yml:22 | pnpm run build --outDir dist-chrome | Type-check and build the Chrome extension (tsc && vite build). |  |  | not measured | apps/browser-extension/package.json:8 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @karakeep/browser-extension |  |  | apps/browser-extension | pnpm, run, build, --outDir, dist-firefox | ci | dichiarato | .github/workflows/extension.yml:28 | pnpm run build --outDir dist-firefox | Build the Firefox variant of the extension (VITE_BUILD_FIREFOX switches the manifest target). |  | `{"env": [{"name": "VITE_BUILD_FIREFOX", "at": ".github/workflows/extension.yml:26"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @karakeep/cli |  |  | apps/cli | pnpm, build | ci | dichiarato | .github/workflows/cli.yml:30 | pnpm build | Build the CLI bundle (vite build) before publishing it to npm. |  |  | not measured | apps/cli/package.json:36 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @karakeep/mcp |  |  | apps/mcp | pnpm, build | ci | dichiarato | .github/workflows/mcp.yml:24 | pnpm build | Build the MCP server bundle (vite build) before publishing it to npm. |  |  | not measured | apps/mcp/package.json:28 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @karakeep/sdk |  |  | packages/sdk | pnpm, build | ci | dichiarato | .github/workflows/sdk.yml:24 | pnpm build | Build the TypeScript SDK (vite build and tsc declarations) before publishing it to npm. |  |  | not measured | packages/sdk/package.json:34 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @karakeep/landing |  |  | apps/landing | pnpm, build | project | dichiarato | apps/landing/package.json:10 | astro build | Static build of the Astro marketing site. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @karakeep/docs |  |  | docs | pnpm, build | project | dichiarato | docs/package.json:8 | docusaurus build | Static build of the Docusaurus documentation site. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @karakeep/compare-models |  |  | tools/compare-models | pnpm, build | project | dichiarato | tools/compare-models/package.json:9 | tsc | Compile the compare-models tool with tsc. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds |  |  |  | . | docker, buildx, bake, -f, docker/docker-bake.hcl, --push | project | dichiarato | docker/docker-bake.hcl:5 | docker buildx bake -f docker/docker-bake.hcl --push | Build and push the aio, web, workers, cli and mcp images of the multi-stage Dockerfile for one architecture. |  | `{"env": [{"name": "ARCH", "at": "docker/docker-bake.hcl:9"}]}` | not measured |  |  | yes |  |  | docker/Dockerfile |  |  |  |  |  | `{"ARCH": "amd64"}` | Written as a usage comment of the bake file; CI runs the same bake file through docker/bake-action (.github/workflows/docker.yml:44-51), not these words. |  |
| builds | @karakeep/e2e_tests |  |  | packages/e2e_tests | docker, compose, build, web, web-remote, sandbox | ci | dichiarato | .github/workflows/ci.yml:121 | docker compose build web web-remote sandbox | Build the images the end-to-end compose stack runs (the web server, a second web with a remote sandbox, and the sandbox). |  |  | not measured |  |  |  |  |  | packages/e2e_tests/docker-compose.yml |  |  |  |  |  |  |  |  |
| builds | @karakeep/mobile |  |  | apps/mobile | eas, build, --platform, android, --local, --output, ${{ github.workspace }}/app-release.aab | ci | dichiarato | .github/workflows/android.yml:40 | eas build --platform android --local --output | Local EAS build of the Android app bundle for the Play Store release. |  |  | not measured |  |  |  |  |  | apps/mobile/eas.json |  |  |  |  |  |  |  | yes |
| builds | @karakeep/mobile |  |  | apps/mobile | eas, build, --platform, ios, --local, --non-interactive, --output, ${{ github.workspace }}/app-release.ipa | ci | dichiarato | .github/workflows/ios.yml:29 | eas build --platform ios --local --non-interactive --output | Local EAS build of the iOS app for the App Store release. |  |  | not measured |  |  |  |  |  | apps/mobile/eas.json |  |  |  |  |  |  |  | yes |
| starts | @karakeep/web | Web app |  | apps/web | pnpm, dev | project | dichiarato | apps/web/package.json:8 | "dev": "next dev" | Run the Next.js dev server of the web app and its API; the root script pnpm web forwards to it. |  |  | not measured |  |  |  |  |  |  |  | web | 3000 | start-dev.sh:100 |  |  |  |  |
| starts | @karakeep/web | Web app |  | apps/web | pnpm, run, dev:portless | project | dichiarato | apps/web/package.json:9 | portless run --name karakeep-web --lan next dev | Run next dev behind portless under the name karakeep-web, reachable on the LAN. |  |  | not measured |  |  |  |  |  |  |  | web |  |  |  |  |  |  |
| starts | @karakeep/web | Web app |  | . | pnpm, web:portless | project | dichiarato | package.json:19 | "web:portless" | Root wrapper that runs the web app's dev:portless script. |  |  | not measured |  |  |  |  |  |  |  | web |  |  |  |  |  |  |
| starts | @karakeep/workers | Background workers |  | apps/workers | pnpm, start | project | dichiarato | apps/workers/package.json:77 | node --watch --import tsx index.ts | Run the workers from source with tsx, restarting on file changes; the root script pnpm workers forwards to it. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | @karakeep/workers | Background workers | scripts/dev-worktree.sh | apps/workers | node, --import, tsx, index.ts | project | dichiarato | scripts/dev-worktree.sh:136 | exec node --import tsx index.ts | Start the workers in the background, logging to the worktree's log folder. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | @karakeep/web | Web app | scripts/dev-worktree.sh | apps/web | pnpm, exec, next, dev | project | dichiarato | scripts/dev-worktree.sh:140 | exec pnpm exec next dev | Start next dev on the PORT the script picked, with NEXTAUTH_URL set to it (dev-worktree.sh:122). |  |  | not measured |  |  |  |  |  |  |  | web |  | scripts/dev-worktree.sh:11 |  |  |  |  |
| prepares | @karakeep/db |  |  | packages/db | pnpm, run, migrate | project | dichiarato | packages/db/package.json:10 | node --import tsx migrate.ts | Apply the Drizzle migrations to the SQLite database; the root script db:migrate forwards to it. |  | `{"env": [{"name": "DATA_DIR", "at": "packages/shared/config.ts:196"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @karakeep/db |  | scripts/dev-worktree.sh | packages/db | node, --import, tsx, migrate.ts | project | dichiarato | scripts/dev-worktree.sh:61 | node --import tsx migrate.ts | Migrate the database during the worktree setup. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @karakeep/workers |  |  | apps/workers | pnpm, run, migrate:queue | project | dichiarato | apps/workers/package.json:79 | node --import tsx scripts/migrateQueue.ts | Migrate the job queue database; the root script db:migrate:queue forwards to it. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @karakeep/workers |  | scripts/dev-worktree.sh | apps/workers | node, --import, tsx, scripts/migrateQueue.ts | project | dichiarato | scripts/dev-worktree.sh:63 | node --import tsx scripts/migrateQueue.ts | Migrate the job queue during the worktree setup. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @karakeep/seed-snapshot |  |  | tools/seed-snapshot | pnpm, run, apply | project | dichiarato | tools/seed-snapshot/package.json:8 | node --import tsx src/apply.ts | Apply the recorded seed snapshot to the data folder; the root script seed:apply forwards to it. | @karakeep/db |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @karakeep/seed-snapshot |  | scripts/dev-worktree.sh | tools/seed-snapshot | node, --import, tsx, src/apply.ts | project | dichiarato | scripts/dev-worktree.sh:57 | node --import tsx src/apply.ts | Apply the seed snapshot when the worktree has no data folder yet. | @karakeep/db |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @karakeep/root |  | start-dev.sh | . | pnpm, install | project | dichiarato | start-dev.sh:52 | pnpm install | Install the workspace dependencies when node_modules is missing. | @karakeep/web, @karakeep/workers, @karakeep/browser-extension, @karakeep/cli, @karakeep/landing, @karakeep/mcp, @karakeep/mobile, @karakeep/docs, @karakeep/api, @karakeep/db, @karakeep/e2e_tests, @karakeep/plugins, @karakeep/shared, @karakeep/shared-server, @karakeep/trpc |  | not measured | scripts/dev-worktree.sh:35 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @karakeep/sdk |  |  | packages/sdk | pnpm, run, generate | project | dichiarato | packages/sdk/package.json:35 | openapi-typescript ../open-api/karakeep-openapi-spec.json | Generate the SDK's TypeScript API types from the OpenAPI spec of packages/open-api, then format them. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  | no |
| prepares | @karakeep/mobile |  |  | apps/mobile | pnpm, run, clean:prebuild | project | dichiarato | apps/mobile/package.json:7 | expo prebuild --no-install --clean | Regenerate the native Android and iOS projects of the development variant from scratch. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | @karakeep/mobile | Mobile app |  | apps/mobile | pnpm, run, android:preview | project | dichiarato | apps/mobile/package.json:10 | pnpm run android --variant release | Build and run the release variant of the development app on Android, without Sentry upload. |  |  | not measured |  |  |  |  |  |  |  | android |  |  |  |  |  |  |
| starts | @karakeep/mobile | Mobile app |  | apps/mobile | pnpm, run, android:release | project | dichiarato | apps/mobile/package.json:11 | pnpm run android --variant release | Build and run the release variant on Android, without Sentry upload. |  |  | not measured |  |  |  |  |  |  |  | android |  |  |  |  |  |  |
| starts | @karakeep/mobile | Mobile app |  | apps/mobile | pnpm, run, ios:preview | project | dichiarato | apps/mobile/package.json:13 | pnpm run ios --configuration Release | Build and run the Release configuration of the development app on iOS, without Sentry upload. |  |  | not measured |  |  |  |  |  |  |  | ios |  |  |  |  |  |  |
| starts | @karakeep/mobile | Mobile app |  | apps/mobile | pnpm, run, ios:release | project | dichiarato | apps/mobile/package.json:14 | pnpm run ios --configuration Release | Build and run the Release configuration on iOS, without Sentry upload. |  |  | not measured |  |  |  |  |  |  |  | ios |  |  |  |  |  |  |
| starts | @karakeep/browser-extension | Browser extension |  | apps/browser-extension | pnpm, preview | project | dichiarato | apps/browser-extension/package.json:13 | "preview": "vite preview" | Serve the built extension pages with Vite's preview server. |  |  | not measured |  | `[{"root": "apps/browser-extension", "argv": ["pnpm", "build"], "declared_in": "apps/browser-extension/package.json:8"}]` |  |  |  |  |  | web |  |  |  |  |  |  |
| starts | @karakeep/landing | Marketing site |  | apps/landing | pnpm, run, dev:portless | project | dichiarato | apps/landing/package.json:9 | portless run --name karakeep-landing --lan astro dev | Run the Astro dev server behind portless under the name karakeep-landing, reachable on the LAN. |  |  | not measured |  |  |  |  |  |  |  | web |  |  |  |  |  |  |
| starts | @karakeep/landing | Marketing site |  | apps/landing | pnpm, preview | project | dichiarato | apps/landing/package.json:11 | "preview": "astro preview" | Serve the built marketing site with Astro's preview server. |  |  | not measured |  | `[{"root": "apps/landing", "argv": ["pnpm", "build"], "declared_in": "apps/landing/package.json:10"}]` |  |  |  |  |  | web |  |  |  |  |  |  |
| starts | @karakeep/docs | Documentation site |  | docs | pnpm, serve | project | dichiarato | docs/package.json:12 | "serve": "docusaurus serve" | Serve the built documentation site. |  |  | not measured |  | `[{"root": "docs", "argv": ["pnpm", "build"], "declared_in": "docs/package.json:8"}]` |  |  |  |  |  | web |  |  |  |  |  |  |
| tests | @karakeep/e2e_tests |  |  | packages/e2e_tests | pnpm, run, test:no-build | project | dichiarato | packages/e2e_tests/package.json:16 | E2E_TEST_NO_BUILD=1 vitest run | Run the end-to-end tests against the compose stack without rebuilding its images. |  | `{"tools": [{"name": "docker", "at": "packages/e2e_tests/setup/startContainers.ts:58"}]}` | not measured |  | `[{"root": "packages/e2e_tests", "argv": ["docker", "compose", "build", "web", "web-remote", "sandbox"], "declared_in": ".github/workflows/ci.yml:121"}]` |  | vitest | integration | packages/e2e_tests/vitest.config.ts |  |  |  |  |  |  |  |  |
| prepares | @karakeep/e2e_tests |  |  | packages/e2e_tests | docker, compose, pull, --ignore-buildable, --quiet | ci | dichiarato | .github/workflows/ci.yml:135 | docker compose pull --ignore-buildable --quiet | Pull the published images of the e2e compose stack before the e2e tests. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @karakeep/e2e_tests |  |  | packages/e2e_tests | docker, compose, build, chrome | ci | dichiarato | .github/workflows/ci.yml:148 | docker compose build chrome | Build the headless Chrome image of the e2e stack. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  | Only when docker/chrome, .dockerignore or the compose file changed, or the published chrome image cannot be pulled (ci.yml:142-148). |  |
| prepares | @karakeep/root |  |  | docker | pnpm, install, --frozen-lockfile | project | dichiarato | docker/Dockerfile:61 | RUN pnpm install --frozen-lockfile | Install the workspace dependencies in the base stage of the image. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  | WORKDIR /app in the image (docker/Dockerfile:22). |  |
| builds | @karakeep/db |  |  | docker | pnpm, exec, rolldown, migrate.ts, --platform, node, --format, cjs, --external, better-sqlite3, --file, /db_migrations/index.js | project | dichiarato | docker/Dockerfile:84 | pnpm exec rolldown migrate.ts --platform node --format cjs | Bundle the migration runner into /db_migrations for the image. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  | Runs in /app/packages/db of the image (Dockerfile:83). |  |
| builds | @karakeep/web |  |  | docker | pnpm, exec, next, build, --experimental-build-mode, compile | project | dichiarato | docker/Dockerfile:95 | pnpm exec next build --experimental-build-mode compile | Build the Next.js standalone web app in the web_builder stage. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  | Runs in /app/apps/web of the image. |  |
| builds | @karakeep/workers |  |  | docker | pnpm, deploy, --node-linker=isolated, --legacy, --filter, @karakeep/workers, --prod, /prod/workers | project | dichiarato | docker/Dockerfile:101 | pnpm deploy --node-linker=isolated --legacy --filter @karakeep/workers --prod /prod/workers | Copy the built workers with their production dependencies to /prod/workers. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  | `{"CI": "true"}` | WORKDIR /app in the image (docker/Dockerfile:22). |  |
| starts |  | Web app |  | docker | /init | project | dichiarato | docker/Dockerfile:237 | ENTRYPOINT ["/init"] | Start the s6-overlay supervisor of the image, which runs the database migration, the web server and the workers. |  |  | not measured |  |  | yes |  |  |  |  | web | 3000 | docker/Dockerfile:129 |  |  | The aio, web and workers targets choose which s6 services run (Dockerfile:243, :253, :265). |  |
| starts | @karakeep/web | Web app |  | docker/root/etc/s6-overlay/s6-rc.d/svc-web | /etc/s6-overlay/scripts/drop-privileges, node, server.js | project | dichiarato | docker/root/etc/s6-overlay/s6-rc.d/svc-web/run:5 | drop-privileges node server.js | Start the production web server under s6, as the unprivileged user. |  |  | not measured |  |  |  |  |  |  |  | web | 3000 | docker/Dockerfile:129 |  |  | Runs in /app/apps/web of the image (run:4): the Next.js standalone server. |  |
| starts | @karakeep/workers | Background workers |  | docker/root/etc/s6-overlay/s6-rc.d/svc-workers | /etc/s6-overlay/scripts/drop-privileges, node, dist/index.js | project | dichiarato | docker/root/etc/s6-overlay/s6-rc.d/svc-workers/run:5 | drop-privileges node dist/index.js | Start the built workers under s6, as the unprivileged user. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  | Runs in /app/apps/workers of the image (run:4). |  |
| prepares | @karakeep/db |  |  | docker/root/etc/s6-overlay/s6-rc.d/init-db-migration | /etc/s6-overlay/scripts/drop-privileges, node, index.js | project | dichiarato | docker/root/etc/s6-overlay/s6-rc.d/init-db-migration/run:6 | drop-privileges node index.js | Migrate the database when the container starts. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  | Runs the bundled migrations in /db_migrations of the image (run:5) before the web and workers services. |  |
| starts | @karakeep/cli | CLI |  | docker | node, index.mjs | project | dichiarato | docker/Dockerfile:285 | ENTRYPOINT ["node", "index.mjs"] | Run the bundled CLI as the entry point of the cli image. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  | WORKDIR /app/apps/cli in the image (Dockerfile:280). |  |
| starts | @karakeep/mcp | MCP server |  | docker | node, index.js | project | dichiarato | docker/Dockerfile:300 | ENTRYPOINT ["node", "index.js"] | Run the bundled MCP server as the entry point of the mcp image. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  | WORKDIR /app/apps/mcp in the image (Dockerfile:298). |  |
| starts | @karakeep/web | Web app |  | docker | pnpm, web | project | dichiarato | docker/docker-compose.dev.yml:35 | - web | Run the web dev server in the dev compose stack. |  | `{"services": [{"name": "Meilisearch", "at": "docker/docker-compose.dev.yml:40"}, {"name": "Headless Chrome", "at": "docker/docker-compose.dev.yml:42"}]}` | not measured |  |  |  |  |  |  |  | web | 3000 | docker/docker-compose.dev.yml:15 |  |  | Service web of the dev compose file, working_dir /app (line 36), after the prep service (line 38). |  |
| starts | @karakeep/workers | Background workers |  | docker | pnpm, workers | project | dichiarato | docker/docker-compose.dev.yml:83 | - workers | Run the workers in the dev compose stack. |  | `{"services": [{"name": "Meilisearch", "at": "docker/docker-compose.dev.yml:87"}, {"name": "Headless Chrome", "at": "docker/docker-compose.dev.yml:89"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  | Service workers of the dev compose file, working_dir /app (line 73), after the prep service (line 85). |  |
| prepares | @karakeep/db |  |  | docker | /bin/sh, -c, mkdir -p "${DATA_DIR:-/data}" && pnpm install --frozen-lockfile && pnpm run db:migrate | project | dichiarato | docker/docker-compose.dev.yml:109 | pnpm install --frozen-lockfile && pnpm run db:migrate | Create the data folder, install the dependencies and migrate the database before the dev stack starts. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  | Service prep of the dev compose file, working_dir /app (line 95); web and workers wait for it to complete. | yes |
| prepares | @karakeep/open-api |  |  | packages/open-api | pnpm, run, generate | ci | dichiarato | .github/workflows/ci.yml:223 | pnpm run generate | Regenerate the OpenAPI spec of the REST API from its zod schemas. | @karakeep/sdk |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  | CI then fails when the generated spec differs from the committed one (ci.yml:227). |  |
| prepares | @karakeep/open-api |  |  | packages/open-api | pnpm, run, generate | project | dichiarato | packages/open-api/package.json:20 | "generate": "node --import tsx index.ts" | Regenerate the OpenAPI spec of the REST API from its zod schemas. | @karakeep/sdk |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @karakeep/db |  |  | . | pnpm, db:generate | project | dichiarato | package.json:11 | "db:generate" | Root wrapper that runs drizzle-kit generate in packages/db. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @karakeep/db |  |  | packages/db | pnpm, run, generate | project | dichiarato | packages/db/package.json:11 | "generate": "drizzle-kit generate" | Generate a new SQL migration from changes to the Drizzle schema. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | @karakeep/benchmarks |  |  | packages/benchmarks | pnpm, bench | project | dichiarato | packages/benchmarks/package.json:8 | "bench" | Runs the benchmark runner (src/index.ts), which starts its own Docker Compose stack, seeds it and measures the APIs. |  |  | not measured | packages/benchmarks/README.md:8 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | @karakeep/seed-snapshot |  |  | tools/seed-snapshot | pnpm, run, snapshot | project | dichiarato | tools/seed-snapshot/package.json:9 | "snapshot" | Runs the snapshot tool (src/index.ts), which records a new seed snapshot from its own Docker Compose stack. |  |  | not measured | package.json:16 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | @karakeep/open-api |  |  | packages/open-api | pnpm, run, generate | project | dichiarato | packages/open-api/package.json:20 | "generate" | Runs the generator's entry (index.ts), which writes karakeep-openapi-spec.json. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | rests_on | in_daodan | surface | port | port_in | env |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | @karakeep/workers | Background workers | apps/workers | node, --inspect, --import, tsx, index.ts | proposal | proposto | Workers under the Node inspector. | The workers start with node --import tsx index.ts; Node's --inspect flag opens the debugger on the same process. | apps/workers/package.json:77 | not measured |  |  |  |  |
| debug | @karakeep/web | Web app | apps/web | pnpm, exec, next, dev | proposal | proposto | Next.js dev server under the Node inspector. | The web dev script is next dev (Next.js 16.4.6); NODE_OPTIONS=--inspect puts the Node server process under the inspector without relying on a Next.js CLI flag. | apps/web/package.json:8, apps/web/package.json:77 | not measured | web | 3000 | start-dev.sh:100 | `{"NODE_OPTIONS": "--inspect"}` |
| debug | @karakeep/cli | CLI | apps/cli | node, --inspect, --import, tsx, src/index.ts | proposal | proposto | CLI from source under the Node inspector. | The CLI runs with node --import tsx src/index.ts; --inspect on the same command attaches the debugger. | apps/cli/package.json:37 | not measured |  |  |  |  |
| debug | @karakeep/mcp | MCP server | apps/mcp | node, --inspect, --import, tsx, src/index.ts | proposal | proposto | MCP server from source under the Node inspector. | The MCP server runs with node --import tsx src/index.ts; --inspect on the same command attaches the debugger. | apps/mcp/package.json:29 | not measured |  |  |  |  |
| debug | @karakeep/compare-models |  | tools/compare-models | node, --inspect, --env-file=./.env, --import, tsx, src/index.ts | proposal | proposto | compare-models under the Node inspector. | The tool runs with node --env-file=./.env --import tsx src/index.ts; --inspect on the same command attaches the debugger. | tools/compare-models/package.json:10 | not measured |  |  |  |  |

## 16. Environment variables and credentials

| name | what | secret | required | read_in | default_in | units | used_for | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PORT | Port the web server listens on (3000 by default and in the image). | no | no | packages/shared/config.ts:20, docker/root/etc/s6-overlay/scripts/drop-privileges:42, scripts/dev-worktree.sh:107 | packages/shared/config.ts:20 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/api, @karakeep/db, @karakeep/plugins, @karakeep/shared-server, @karakeep/trpc, @karakeep/root | starts | `[{"where": "dockerfile", "how": "literal", "at": "docker/Dockerfile:127"}]` |  |
| WORKERS_HOST | Host the workers' metrics server listens on (127.0.0.1 by default). | no | no | packages/shared/config.ts:21 | packages/shared/config.ts:21 | @karakeep/shared, @karakeep/workers | starts |  |  |
| WORKERS_PORT | Port of the workers' Prometheus /metrics server; 0 by default, meaning a random free port. | no | no | packages/shared/config.ts:22, docker/root/etc/s6-overlay/scripts/drop-privileges:42 | packages/shared/config.ts:22 | @karakeep/shared, @karakeep/workers, @karakeep/root | starts |  |  |
| WORKERS_ENABLED_WORKERS | Comma-separated worker names to run; empty runs all of them. | no | no | packages/shared/config.ts:23 | packages/shared/config.ts:25 | @karakeep/shared, @karakeep/workers | starts |  |  |
| WORKERS_DISABLED_WORKERS | Comma-separated worker names not to run; wins over WORKERS_ENABLED_WORKERS. | no | no | packages/shared/config.ts:32 | packages/shared/config.ts:34 | @karakeep/shared, @karakeep/workers | starts |  |  |
| API_URL | Base URL of the API, mapped to apiUrl (config.ts:376); http://localhost:3000 by default. | no | no | packages/shared/config.ts:41 | packages/shared/config.ts:41 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/api, @karakeep/db, @karakeep/plugins, @karakeep/shared-server, @karakeep/trpc | starts |  |  |
| NEXTAUTH_URL | Public address of the server, used for email links, the OAuth callback and secure cookies (http://localhost:3000 by default). | no | no | packages/shared/config.ts:42 | packages/shared/config.ts:45 | @karakeep/shared, @karakeep/web, @karakeep/api, @karakeep/trpc | starts, tests | `[{"where": "template", "how": "literal", "at": "docker/.env.sample:5"}, {"where": "template", "how": "literal", "at": "kubernetes/.env_sample:2"}, {"where": "compose", "how": "reference", "at": "docker/docker-compose.dev.yml:21"}, {"where": "compose", "how": "literal", "at": "packages/e2e_tests/docker-compose.yml:27"}, {"where": "compose", "how": "literal", "at": "packages/e2e_tests/docker-compose.yml:52"}, {"where": "compose", "how": "literal", "at": "packages/benchmarks/docker-compose.yml:13"}, {"where": "compose", "how": "literal", "at": "tools/seed-snapshot/docker-compose.yml:15"}]` |  |
| NEXTAUTH_SECRET | Random string that signs authentication cookies and tokens; the signing secret throws when it is unset (config.ts:380-383), so sign-in and asset URLs need it. dev-worktree.sh generates one into .env. | yes | yes | packages/shared/config.ts:47, packages/shared/config.ts:380 |  | @karakeep/shared, @karakeep/web, @karakeep/api, @karakeep/trpc | starts, tests | `[{"where": "template", "how": "literal", "at": ".env.sample:3"}, {"where": "template", "how": "literal", "at": "docker/.env.sample:6"}, {"where": "template", "how": "literal", "at": "kubernetes/.secrets_sample:2"}, {"where": "compose", "how": "reference", "at": "docker/docker-compose.dev.yml:22"}, {"where": "compose", "how": "literal", "at": "packages/e2e_tests/docker-compose.yml:26"}, {"where": "script", "how": "variable", "at": "scripts/dev-worktree.sh:43"}, {"where": "compose", "how": "literal", "at": "packages/e2e_tests/docker-compose.yml:51"}, {"where": "script", "how": "literal", "at": "packages/e2e_tests/vitest.config.ts:18"}, {"where": "compose", "how": "literal", "at": "packages/benchmarks/docker-compose.yml:12"}, {"where": "compose", "how": "literal", "at": "tools/seed-snapshot/docker-compose.yml:14"}, {"where": "compose", "how": "reference", "at": "docker/docker-compose.dev.yml:79"}, {"where": "compose", "how": "reference", "at": "docker/docker-compose.dev.yml:100"}]` |  |
| AUTH_TRUSTED_ORIGINS | Comma-separated origins allowed to sign in and be redirected to after authentication, besides NEXTAUTH_URL (* by default). | no | no | packages/shared/config.ts:48 | packages/shared/config.ts:50 | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  |  |
| DISABLE_SIGNUPS | When true, new sign-ups are refused and the sign-up button is disabled. | no | no | packages/shared/config.ts:57 | packages/shared/config.ts:57 | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  |  |
| DISABLE_PASSWORD_AUTH | When true, only OAuth sign-in and sign-up are allowed. | no | no | packages/shared/config.ts:58 | packages/shared/config.ts:58 | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  |  |
| OAUTH_AUTO_REDIRECT | With password auth disabled, redirect straight to the OAuth provider instead of showing the sign-in page. | no | no | packages/shared/config.ts:59 | packages/shared/config.ts:59 | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  |  |
| OAUTH_ALLOW_DANGEROUS_EMAIL_ACCOUNT_LINKING | Link existing accounts to an OAuth identity with the same email. | no | no | packages/shared/config.ts:60 | packages/shared/config.ts:60 | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  |  |
| OAUTH_WELLKNOWN_URL | OpenID configuration (well-known) URL of the OAuth provider. | no | no | packages/shared/config.ts:61 |  | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  | Custom OIDC sign-in |
| OAUTH_CLIENT_SECRET | Client secret given by the OAuth provider; unset for a public client using PKCE only. | yes | no | packages/shared/config.ts:62 |  | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  | Custom OIDC sign-in |
| OAUTH_CLIENT_ID | Client ID given by the OAuth provider. | no | no | packages/shared/config.ts:63 |  | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  | Custom OIDC sign-in |
| OAUTH_SCOPE | Space-delimited scopes requested from the OAuth provider. | no | no | packages/shared/config.ts:64 | packages/shared/config.ts:64 | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  | Custom OIDC sign-in |
| OAUTH_TOKEN_ENDPOINT_AUTH_METHOD | How the server authenticates to the provider's token endpoint: client_secret_basic or client_secret_post. | no | no | packages/shared/config.ts:65 | packages/shared/config.ts:67 | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  | Custom OIDC sign-in |
| OAUTH_PROVIDER_NAME | Provider name shown on the "Sign in with" button. | no | no | packages/shared/config.ts:68 | packages/shared/config.ts:68 | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  | Custom OIDC sign-in |
| TURNSTILE_SITE_KEY | Public Cloudflare Turnstile site key rendered on the sign-up form. | no | no | packages/shared/config.ts:69 |  | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  | Cloudflare Turnstile on sign-up |
| TURNSTILE_SECRET_KEY | Cloudflare Turnstile secret used by the server to verify the sign-up challenge. | yes | no | packages/shared/config.ts:70 |  | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  | Cloudflare Turnstile on sign-up |
| OPENAI_API_KEY | OpenAI (or compatible) API key for automatic tagging and summaries; required by the compare-models tool. | yes | no | packages/shared/config.ts:71, tools/compare-models/src/config.ts:9 |  | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/plugins, @karakeep/trpc, @karakeep/compare-models | starts, tests | `[{"where": "compose", "how": "literal", "at": "packages/e2e_tests/docker-compose.yml:36"}, {"where": "template", "how": "literal", "at": "tools/compare-models/.env.example:18"}]` | AI tagging, summaries and embeddings |
| OPENAI_BASE_URL | Base URL of an OpenAI-compatible API other than OpenAI's. | no | no | packages/shared/config.ts:72, tools/compare-models/src/config.ts:10 |  | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/plugins, @karakeep/trpc, @karakeep/compare-models | starts | `[{"where": "template", "how": "literal", "at": "tools/compare-models/.env.example:19"}]` | AI tagging, summaries and embeddings |
| OPENAI_PROXY_URL | HTTP proxy for OpenAI API requests. | no | no | packages/shared/config.ts:73 |  | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| OPENAI_TIMEOUT_SEC | Timeout of OpenAI API requests; unset keeps the SDK default. | no | no | packages/shared/config.ts:74 |  | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| OPENAI_SERVICE_TIER | OpenAI service tier: auto, default or flex. | no | no | packages/shared/config.ts:75, tools/compare-models/src/config.ts:11 |  | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc, @karakeep/compare-models | starts |  |  |
| OPENAI_REASONING_EFFORT | Reasoning effort of reasoning models for text inference. | no | no | packages/shared/config.ts:76 |  | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| OPENAI_IMAGE_REASONING_EFFORT | Reasoning effort for image inference (image tagging and LLM OCR). | no | no | packages/shared/config.ts:79 |  | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| OLLAMA_BASE_URL | Address of an Ollama API for local inference. | no | no | packages/shared/config.ts:82 |  | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/plugins, @karakeep/trpc | starts |  | Local inference with Ollama |
| OLLAMA_KEEP_ALIVE | How long Ollama keeps the model loaded after a request. | no | no | packages/shared/config.ts:83 |  | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  | Local inference with Ollama |
| CHAT_ENABLED | Turns the AI chat feature on (false by default). | no | no | packages/shared/config.ts:84 | packages/shared/config.ts:84 | @karakeep/shared, @karakeep/web | starts |  |  |
| CHAT_MODEL | Model used by the AI chat. | no | no | packages/shared/config.ts:85 |  | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| SEMANTIC_SEARCH_ENABLED | Enables the hybrid and semantic search modes (needs embedding indexing). | no | no | packages/shared/config.ts:86 | packages/shared/config.ts:86 | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  |  |
| INFERENCE_JOB_TIMEOUT_SEC | Timeout of an inference job (30 s by default). | no | no | packages/shared/config.ts:87 | packages/shared/config.ts:87 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| INFERENCE_FETCH_TIMEOUT_SEC | Ollama only: how long to wait for the server to start responding and between streamed chunks. | no | no | packages/shared/config.ts:88 | packages/shared/config.ts:88 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| INFERENCE_TEXT_MODEL | Model for text inference. | no | no | packages/shared/config.ts:89 | packages/shared/config.ts:89 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| INFERENCE_IMAGE_MODEL | Model for image inference. | no | no | packages/shared/config.ts:90 | packages/shared/config.ts:90 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| EMBEDDING_ENABLE_AUTO_INDEXING | Whether embeddings and vector indexing run; on by default only with plain OpenAI settings. | no | no | packages/shared/config.ts:91 |  | @karakeep/shared, @karakeep/workers, @karakeep/plugins, @karakeep/trpc | starts |  |  |
| EMBEDDING_OPENAI_API_KEY | API key for embedding requests; falls back to OPENAI_API_KEY. | yes | no | packages/shared/config.ts:92 |  | @karakeep/shared, @karakeep/workers, @karakeep/plugins, @karakeep/trpc | starts |  |  |
| EMBEDDING_OPENAI_BASE_URL | OpenAI-compatible base URL for embedding requests; falls back to OPENAI_BASE_URL. | no | no | packages/shared/config.ts:93 |  | @karakeep/shared, @karakeep/workers, @karakeep/plugins, @karakeep/trpc | starts |  |  |
| EMBEDDING_TEXT_MODEL | Model that generates text embeddings. | no | no | packages/shared/config.ts:94 | packages/shared/config.ts:94 | @karakeep/shared, @karakeep/workers, @karakeep/plugins, @karakeep/trpc | starts |  |  |
| EMBEDDING_TEXT_MODEL_DIMENSION_OVERRIDE | Output dimension requested from configurable embedding models; must equal EMBEDDING_DIMENSIONS or the config fails (config.ts:709-721). | no | no | packages/shared/config.ts:95 |  | @karakeep/shared, @karakeep/workers, @karakeep/plugins, @karakeep/trpc | starts |  |  |
| EMBEDDING_DIMENSIONS | Embedding vector size expected by the vector store (1536 by default). | no | no | packages/shared/config.ts:100 | packages/shared/config.ts:100 | @karakeep/shared, @karakeep/workers, @karakeep/plugins, @karakeep/trpc | starts |  |  |
| EMBEDDING_CONTEXT_LENGTH | Maximum characters passed to the embedding model. | no | no | packages/shared/config.ts:101 | packages/shared/config.ts:101 | @karakeep/shared, @karakeep/workers, @karakeep/plugins, @karakeep/trpc | starts |  |  |
| EMBEDDING_NUM_WORKERS | Concurrent embedding workers. | no | no | packages/shared/config.ts:102 | packages/shared/config.ts:102 | @karakeep/shared, @karakeep/workers, @karakeep/plugins, @karakeep/trpc | starts |  |  |
| EMBEDDING_JOB_TIMEOUT_SEC | Timeout of an embedding job. | no | no | packages/shared/config.ts:103 | packages/shared/config.ts:103 | @karakeep/shared, @karakeep/workers, @karakeep/plugins, @karakeep/trpc | starts |  |  |
| INFERENCE_CONTEXT_LENGTH | Maximum tokens of content passed to the inference model. | no | no | packages/shared/config.ts:104, tools/compare-models/src/config.ts:19 | packages/shared/config.ts:104 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc, @karakeep/compare-models | starts | `[{"where": "template", "how": "literal", "at": "tools/compare-models/.env.example:25"}]` |  |
| INFERENCE_MAX_OUTPUT_TOKENS | Maximum tokens the inference model may generate. | no | no | packages/shared/config.ts:105, tools/compare-models/src/config.ts:23 | packages/shared/config.ts:105 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc, @karakeep/compare-models | starts | `[{"where": "template", "how": "literal", "at": "tools/compare-models/.env.example:28"}]` |  |
| INFERENCE_USE_MAX_COMPLETION_TOKENS | OpenAI only: send max_completion_tokens instead of max_tokens. | no | no | packages/shared/config.ts:106, tools/compare-models/src/config.ts:27 |  | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc, @karakeep/compare-models | starts | `[{"where": "template", "how": "literal", "at": "tools/compare-models/.env.example:31"}]` |  |
| INFERENCE_SUPPORTS_STRUCTURED_OUTPUT | Deprecated switch mapped to INFERENCE_OUTPUT_SCHEMA. | no | no | packages/shared/config.ts:107 |  | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| INFERENCE_OUTPUT_SCHEMA | Output format asked of the model: structured, json or plain. | no | no | packages/shared/config.ts:108 | packages/shared/config.ts:110 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| INFERENCE_ENABLE_AUTO_TAGGING | Whether automatic AI tagging runs. | no | no | packages/shared/config.ts:111 | packages/shared/config.ts:111 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| INFERENCE_ENABLE_AUTO_SUMMARIZATION | Whether automatic AI summaries run. | no | no | packages/shared/config.ts:112 | packages/shared/config.ts:112 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| OCR_CACHE_DIR | Directory where tesseract keeps its language models. | no | no | packages/shared/config.ts:113 |  | @karakeep/shared, @karakeep/workers | starts |  |  |
| OCR_LANGS | Comma-separated tesseract language codes (eng by default). | no | no | packages/shared/config.ts:114 | packages/shared/config.ts:116 | @karakeep/shared, @karakeep/workers | starts |  |  |
| OCR_CONFIDENCE_THRESHOLD | Minimum tesseract confidence for extracted text to be kept. | no | no | packages/shared/config.ts:118 | packages/shared/config.ts:118 | @karakeep/shared, @karakeep/workers | starts |  |  |
| OCR_USE_LLM | Use the configured inference model for OCR instead of tesseract. | no | no | packages/shared/config.ts:119 | packages/shared/config.ts:119 | @karakeep/shared, @karakeep/workers | starts |  |  |
| CRAWLER_HEADLESS_BROWSER | Mapped to crawler.headlessBrowser (config.ts:489); true by default. | no | no | packages/shared/config.ts:120 | packages/shared/config.ts:120 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| BROWSER_WEB_URL | HTTP debugging address of the Chrome instance the crawler resolves its websocket from. | no | no | packages/shared/config.ts:121 |  | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts | `[{"where": "compose", "how": "literal", "at": "docker/docker-compose.yml:16"}, {"where": "deployment", "how": "literal", "at": "kubernetes/web-deployment.yaml:24"}]` |  |
| BROWSER_WEBSOCKET_URL | Websocket address of a browser's debugging console (for example browserless). | no | no | packages/shared/config.ts:122 |  | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| BROWSER_CONNECT_ONDEMAND | Connect to the browser only while a crawl runs instead of keeping a connection. | no | no | packages/shared/config.ts:123 | packages/shared/config.ts:123 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| BROWSER_COOKIE_PATH | Path to a JSON file of cookies loaded into the crawler's browser context. | no | no | packages/shared/config.ts:124 |  | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| CRAWLER_JOB_TIMEOUT_SEC | Timeout of a crawl job (60 s by default). | no | no | packages/shared/config.ts:125 | packages/shared/config.ts:125 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| CRAWLER_NAVIGATE_TIMEOUT_SEC | Time allowed to navigate to a page and its redirects. | no | no | packages/shared/config.ts:126 | packages/shared/config.ts:126 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| CRAWLER_CHALLENGE_WAIT_SEC | How long to wait for a self-clearing bot-protection challenge page before capturing. | no | no | packages/shared/config.ts:127 | packages/shared/config.ts:127 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| CRAWLER_BROWSER_TIMEZONE | IANA timezone the crawler's browser reports, validated at config.ts:130-140. | no | no | packages/shared/config.ts:128 |  | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| CRAWLER_NUM_WORKERS | Concurrent crawl jobs. | no | no | packages/shared/config.ts:142 | packages/shared/config.ts:142 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| INFERENCE_NUM_WORKERS | Concurrent inference jobs (tagging and summaries). | no | no | packages/shared/config.ts:143 | packages/shared/config.ts:143 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| SEARCH_NUM_WORKERS | Concurrent search indexing jobs. | no | no | packages/shared/config.ts:144 | packages/shared/config.ts:144 | @karakeep/shared, @karakeep/workers, @karakeep/plugins | starts |  |  |
| SEARCH_JOB_TIMEOUT_SEC | Timeout of a search indexing job. | no | no | packages/shared/config.ts:145 | packages/shared/config.ts:145 | @karakeep/shared, @karakeep/workers, @karakeep/plugins | starts |  |  |
| WEBHOOK_NUM_WORKERS | Concurrent webhook deliveries. | no | no | packages/shared/config.ts:146 | packages/shared/config.ts:146 | @karakeep/shared, @karakeep/workers, @karakeep/trpc | starts |  |  |
| ASSET_PREPROCESSING_NUM_WORKERS | Concurrent asset preprocessing jobs (image processing, OCR, PDF text). | no | no | packages/shared/config.ts:147 | packages/shared/config.ts:147 | @karakeep/shared, @karakeep/workers | starts |  |  |
| ASSET_PREPROCESSING_JOB_TIMEOUT_SEC | Timeout of an asset preprocessing job. | no | no | packages/shared/config.ts:148 | packages/shared/config.ts:148 | @karakeep/shared, @karakeep/workers | starts |  |  |
| ASSET_PREPROCESSING_PDF_PARSER_MEM_LIMIT_MB | Heap limit of the subprocess that extracts PDF text. | no | no | packages/shared/config.ts:149 | packages/shared/config.ts:149 | @karakeep/shared, @karakeep/workers | starts |  |  |
| RULE_ENGINE_NUM_WORKERS | Concurrent rule engine jobs. | no | no | packages/shared/config.ts:150 | packages/shared/config.ts:150 | @karakeep/shared, @karakeep/workers | starts |  |  |
| CRAWLER_DOWNLOAD_BANNER_IMAGE | Store the banner image locally instead of fetching it each time. | no | no | packages/shared/config.ts:151 | packages/shared/config.ts:151 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| CRAWLER_STORE_SCREENSHOT | Store a screenshot of crawled pages. | no | no | packages/shared/config.ts:152 | packages/shared/config.ts:152 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| CRAWLER_FULL_PAGE_SCREENSHOT | Capture the whole page in the screenshot, not only the visible part. | no | no | packages/shared/config.ts:153 | packages/shared/config.ts:153 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| CRAWLER_STORE_PDF | Store a PDF snapshot of crawled pages as an asset. | no | no | packages/shared/config.ts:154 | packages/shared/config.ts:154 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| CRAWLER_FULL_PAGE_ARCHIVE | Store a full local copy of the page (monolith) besides its readable text. | no | no | packages/shared/config.ts:155 | packages/shared/config.ts:155 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| CRAWLER_FULL_PAGE_ARCHIVE_MAX_SIZE_MB | Largest full-page archive kept; 0 disables the limit. | no | no | packages/shared/config.ts:156 | packages/shared/config.ts:156 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| CRAWLER_VIDEO_DOWNLOAD | Download videos of crawled pages with yt-dlp. | no | no | packages/shared/config.ts:157 | packages/shared/config.ts:157 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| CRAWLER_VIDEO_DOWNLOAD_MAX_SIZE | Largest downloaded video; -1 disables the limit. | no | no | packages/shared/config.ts:158 | packages/shared/config.ts:158 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| CRAWLER_VIDEO_DOWNLOAD_TIMEOUT_SEC | Timeout of a video download. | no | no | packages/shared/config.ts:159 | packages/shared/config.ts:159 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| CRAWLER_VIDEO_DOWNLOAD_ON_DEMAND | Whether users can ask for a single bookmark's video (Preserve Video action). | no | no | packages/shared/config.ts:160 |  | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| CRAWLER_ENABLE_ADBLOCKER | Run an adblocker in the crawler (downloads lists at worker start). | no | no | packages/shared/config.ts:161 | packages/shared/config.ts:161 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| CRAWLER_ENABLE_AUTOCONSENT | Opt out of supported consent dialogs during browser crawls. | no | no | packages/shared/config.ts:162 | packages/shared/config.ts:162 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| CRAWLER_YTDLP_ARGS | Extra yt-dlp arguments separated by %%. | no | no | packages/shared/config.ts:163 | packages/shared/config.ts:165 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| CRAWLER_MONOLITH_TIMEOUT_SEC | Time monolith may take to archive a full page. | no | no | packages/shared/config.ts:167 | packages/shared/config.ts:167 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| CRAWLER_MONOLITH_ARGS | Extra monolith arguments separated by %%. | no | no | packages/shared/config.ts:168 | packages/shared/config.ts:170 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| CRAWLER_PARSER_MEM_LIMIT_MB | Heap limit of the HTML parsing subprocess. | no | no | packages/shared/config.ts:172 | packages/shared/config.ts:172 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| CRAWLER_PARSE_TIMEOUT_SEC | Timeout of the HTML parsing subprocess. | no | no | packages/shared/config.ts:173 | packages/shared/config.ts:173 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| CRAWLER_SCREENSHOT_TIMEOUT_SEC | Timeout of the screenshot capture. | no | no | packages/shared/config.ts:174 | packages/shared/config.ts:174 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| CRAWLER_IP_VALIDATION_DNS_RESOLVER_TIMEOUT_SEC | DNS resolver timeout of the crawler's IP validation (config.ts:518-520), the check that blocks private and loopback hosts. | no | no | packages/shared/config.ts:175 | packages/shared/config.ts:175 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| CRAWLER_DOMAIN_RATE_LIMIT_WINDOW_MS | Window of the per-domain crawl rate limit. | no | no | packages/shared/config.ts:176 |  | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| CRAWLER_DOMAIN_RATE_LIMIT_MAX_REQUESTS | Crawl requests allowed per domain inside the window. | no | no | packages/shared/config.ts:177 |  | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| CRAWLER_PREFLIGHT_USER_AGENT | User-Agent of the crawler's plain HTTP preflight request. | no | no | packages/shared/config.ts:178 |  | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| SANDBOX_REMOTE_SERVER_ENABLED | Run the workers' remote sandbox HTTP server (parsing done for another instance). | no | no | packages/shared/config.ts:179 | packages/shared/config.ts:179 | @karakeep/shared, @karakeep/workers | starts, tests |  |  |
| SANDBOX_REMOTE_URL | URL of a remote sandbox server that parses pages for these workers. | no | no | packages/shared/config.ts:180 |  | @karakeep/shared, @karakeep/workers | starts, tests |  |  |
| SANDBOX_REMOTE_TOKEN | Shared token between the workers and the remote sandbox server, restricted to URL-safe characters (config.ts:184-186). | yes | no | packages/shared/config.ts:181 |  | @karakeep/shared, @karakeep/workers | starts, tests | `[{"where": "compose", "how": "literal", "at": "packages/e2e_tests/docker-compose.yml:56"}, {"where": "compose", "how": "literal", "at": "packages/e2e_tests/docker-compose.yml:68"}]` |  |
| LOG_LEVEL | Log level: debug (default), info, warn or error. | no | no | packages/shared/config.ts:189 | packages/shared/config.ts:189 | @karakeep/shared | starts |  |  |
| NO_COLOR | Any non-empty value disables coloured logs. | no | no | packages/shared/config.ts:191 |  | @karakeep/shared | starts |  |  |
| DEMO_MODE | Runs the instance as a read-only demo. | no | no | packages/shared/config.ts:192 | packages/shared/config.ts:192 | @karakeep/shared, @karakeep/web | starts |  |  |
| DEMO_MODE_EMAIL | Email of the demo account shown in demo mode. | no | no | packages/shared/config.ts:193 |  | @karakeep/shared, @karakeep/web | starts |  |  |
| DEMO_MODE_PASSWORD | Password of the demo account shown in demo mode. | yes | no | packages/shared/config.ts:194 |  | @karakeep/shared, @karakeep/web | starts |  |  |
| DEGRADED_MODE | Flag for running the instance in a degraded mode. | no | no | packages/shared/config.ts:195 | packages/shared/config.ts:195 | @karakeep/shared, @karakeep/web, @karakeep/db | starts |  |  |
| DATA_DIR | Persistent data directory holding the SQLite database and, unless ASSETS_DIR is set, the assets; workers/scripts/crawlAdhoc.ts points it at a scratch directory (lines 42-45). | no | no | packages/shared/config.ts:196 | packages/shared/config.ts:196 | @karakeep/shared, @karakeep/db, @karakeep/plugins, @karakeep/trpc | starts, prepares | `[{"where": "template", "how": "literal", "at": ".env.sample:2"}, {"where": "template", "how": "literal", "at": "docker/.env.sample:2"}, {"where": "compose", "how": "literal", "at": "docker/docker-compose.yml:21"}, {"where": "compose", "how": "reference", "at": "docker/docker-compose.dev.yml:25"}, {"where": "deployment", "how": "literal", "at": "kubernetes/web-deployment.yaml:26"}, {"where": "script", "how": "variable", "at": "scripts/dev-worktree.sh:47"}]` |  |
| ASSETS_DIR | Directory for crawled assets; DATA_DIR/assets when unset. | no | no | packages/shared/config.ts:197 |  | @karakeep/shared, @karakeep/plugins, @karakeep/trpc | starts |  |  |
| MAX_ASSET_SIZE_MB | Largest asset a user may upload. | no | no | packages/shared/config.ts:198 | packages/shared/config.ts:198 | @karakeep/shared, @karakeep/workers, @karakeep/api | starts |  |  |
| HTML_CONTENT_SIZE_INLINE_THRESHOLD_BYTES | Size above which page HTML goes to the asset store instead of the database row. | no | no | packages/shared/config.ts:199 | packages/shared/config.ts:199 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| INFERENCE_LANG | Language of generated tags (english by default). | no | no | packages/shared/config.ts:200 | packages/shared/config.ts:200 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/trpc | starts |  |  |
| WEBHOOK_TIMEOUT_SEC | Timeout of a webhook request. | no | no | packages/shared/config.ts:201 | packages/shared/config.ts:201 | @karakeep/shared, @karakeep/workers, @karakeep/trpc | starts |  |  |
| WEBHOOK_RETRY_TIMES | Retries of a failed webhook request. | no | no | packages/shared/config.ts:202 | packages/shared/config.ts:202 | @karakeep/shared, @karakeep/workers, @karakeep/trpc | starts |  |  |
| MAX_RSS_FEEDS_PER_USER | Most RSS feeds one user may create. | no | no | packages/shared/config.ts:203 | packages/shared/config.ts:203 | @karakeep/shared, @karakeep/trpc | starts |  |  |
| MAX_WEBHOOKS_PER_USER | Most webhooks one user may create. | no | no | packages/shared/config.ts:204 | packages/shared/config.ts:204 | @karakeep/shared, @karakeep/workers, @karakeep/trpc | starts |  |  |
| TERMS_OF_SERVICE_URL | Link to the instance's terms of service. | no | no | packages/shared/config.ts:206 |  | @karakeep/shared, @karakeep/web | starts |  |  |
| PRIVACY_POLICY_URL | Link to the instance's privacy policy. | no | no | packages/shared/config.ts:207 |  | @karakeep/shared, @karakeep/web | starts |  |  |
| ALLOW_SIGNIN_PAGE_INDEXING | Let robots.txt allow the home, sign-in and sign-up pages, not only public lists. | no | no | packages/shared/config.ts:208 | packages/shared/config.ts:208 | @karakeep/shared, @karakeep/web | starts |  |  |
| SERVER_VERSION | Version baked into the image at build time (a build-only flag). | no | no | packages/shared/config.ts:211, docker/docker-bake.hcl:19 | docker/docker-bake.hcl:20 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/api, @karakeep/shared-server, @karakeep/trpc, @karakeep/root | builds, release | `[{"where": "ci", "how": "reference", "at": ".github/workflows/docker.yml:48"}]` |  |
| CHANGELOG_VERSION | Build-only flag naming the changelog version. | no | no | packages/shared/config.ts:212 |  | @karakeep/shared, @karakeep/web | builds |  |  |
| DISABLE_NEW_RELEASE_CHECK | Turns off the latest-release check of the admin panel. | no | no | packages/shared/config.ts:213 | packages/shared/config.ts:213 | @karakeep/shared, @karakeep/web | starts |  |  |
| USING_LEGACY_SEPARATE_CONTAINERS | Marks the old setup with separate web and workers containers; the web and workers image stages set it. | no | no | packages/shared/config.ts:216 | packages/shared/config.ts:216 | @karakeep/shared, @karakeep/web, @karakeep/workers, @karakeep/api, @karakeep/db, @karakeep/plugins, @karakeep/shared-server, @karakeep/trpc | starts | `[{"where": "dockerfile", "how": "literal", "at": "docker/Dockerfile:255"}, {"where": "dockerfile", "how": "literal", "at": "docker/Dockerfile:267"}]` |  |
| PROMETHEUS_AUTH_TOKEN | Bearer token required by the /api/metrics endpoint and the workers' /metrics. | yes | no | packages/shared/config.ts:219 |  | @karakeep/shared, @karakeep/workers, @karakeep/api | starts |  |  |
| SMTP_HOST | SMTP server host; needed for any email. | no | no | packages/shared/config.ts:222 |  | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  | Email (verification, password reset, problem reports) |
| SMTP_PORT | SMTP server port (587 by default). | no | no | packages/shared/config.ts:223 | packages/shared/config.ts:223 | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  | Email (verification, password reset, problem reports) |
| SMTP_SECURE | Use SSL/TLS for SMTP. | no | no | packages/shared/config.ts:224 | packages/shared/config.ts:224 | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  | Email (verification, password reset, problem reports) |
| SMTP_USER | SMTP user name. | no | no | packages/shared/config.ts:225 |  | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  | Email (verification, password reset, problem reports) |
| SMTP_PASSWORD | SMTP password. | yes | no | packages/shared/config.ts:226 |  | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  | Email (verification, password reset, problem reports) |
| SMTP_FROM | Sender address of outgoing emails. | no | no | packages/shared/config.ts:227 |  | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  | Email (verification, password reset, problem reports) |
| PROBLEM_REPORTS_EMAIL | Address that receives user problem reports; the config fails without SMTP settings (config.ts:673-681). | no | no | packages/shared/config.ts:230 |  | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  |  |
| EMAIL_VERIFICATION_REQUIRED | Require email verification at sign-up; the config fails without SMTP settings (config.ts:665-672). | no | no | packages/shared/config.ts:231 | packages/shared/config.ts:231 | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  |  |
| ASSET_STORE_S3_ENDPOINT | S3 endpoint URL; setting it switches asset storage to S3. | no | no | packages/shared/config.ts:234 |  | @karakeep/shared, @karakeep/plugins | starts, tests |  | S3 asset storage |
| ASSET_STORE_S3_REGION | S3 region. | no | no | packages/shared/config.ts:235 |  | @karakeep/shared, @karakeep/plugins | starts, tests |  | S3 asset storage |
| ASSET_STORE_S3_BUCKET | S3 bucket holding the assets. | no | no | packages/shared/config.ts:236 |  | @karakeep/shared, @karakeep/plugins | starts, tests |  | S3 asset storage |
| ASSET_STORE_S3_ACCESS_KEY_ID | S3 access key ID. | yes | no | packages/shared/config.ts:237 |  | @karakeep/shared, @karakeep/plugins | starts, tests |  | S3 asset storage |
| ASSET_STORE_S3_SECRET_ACCESS_KEY | S3 secret access key. | yes | no | packages/shared/config.ts:238 |  | @karakeep/shared, @karakeep/plugins | starts, tests |  | S3 asset storage |
| ASSET_STORE_S3_FORCE_PATH_STYLE | Force path-style S3 URLs (MinIO and other compatible stores). | no | no | packages/shared/config.ts:239 | packages/shared/config.ts:239 | @karakeep/shared, @karakeep/plugins | starts, tests |  | S3 asset storage |
| RATE_LIMITING_ENABLED | Turns on API rate limiting per user and, for anonymous requests, per client IP. | no | no | packages/shared/config.ts:242 | packages/shared/config.ts:242 | @karakeep/shared, @karakeep/web, @karakeep/api, @karakeep/trpc | starts |  |  |
| TRUSTED_PROXIES | Reverse proxies whose X-Forwarded-For entries are skipped when finding the client IP: IPs, CIDRs, private or none (default). | no | no | packages/shared/config.ts:249 | packages/shared/config.ts:251 | @karakeep/shared, @karakeep/web | starts |  |  |
| REDIS_URL | Redis URL for the Redis rate-limit plugin. | yes | no | packages/shared/config.ts:276 |  | @karakeep/shared, @karakeep/plugins | starts, tests |  | Redis rate limiting |
| STRIPE_SECRET_KEY | Stripe secret API key for subscriptions. | yes | no | packages/shared/config.ts:279 |  | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  | Stripe subscriptions |
| STRIPE_PUBLISHABLE_KEY | Stripe publishable key used by the browser. | no | no | packages/shared/config.ts:280 |  | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  | Stripe subscriptions |
| STRIPE_WEBHOOK_SECRET | Secret that verifies Stripe webhook signatures. | yes | no | packages/shared/config.ts:281 |  | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  | Stripe subscriptions |
| STRIPE_PRICE_ID | Stripe price ID, mapped to stripe.priceId (config.ts:620). | no | no | packages/shared/config.ts:282 |  | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  | Stripe subscriptions |
| STRIPE_YEARLY_PRICE_ID | Stripe price ID mapped to stripe.yearlyPriceId (config.ts:621). | no | no | packages/shared/config.ts:283 |  | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  | Stripe subscriptions |
| REVENUECAT_PROJECT_ID | RevenueCat project ID; RevenueCat counts as configured only when it is set (config.ts:631-632). | no | no | packages/shared/config.ts:286 |  | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  | Mobile in-app purchases |
| REVENUECAT_SECRET_API_KEY | RevenueCat secret API key. | yes | no | packages/shared/config.ts:287 |  | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  | Mobile in-app purchases |
| REVENUECAT_WEBHOOK_AUTH_TOKEN | Token RevenueCat sends in the Authorization header of its webhooks. | yes | no | packages/shared/config.ts:288 |  | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  | Mobile in-app purchases |
| REVENUECAT_ENTITLEMENT_ID | RevenueCat entitlement granting the paid tier (pro by default). | no | no | packages/shared/config.ts:289 | packages/shared/config.ts:289 | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  | Mobile in-app purchases |
| REVENUECAT_ALLOW_SANDBOX_PURCHASES | Whether sandbox purchases (App Store review, TestFlight) grant the paid tier (true by default). | no | no | packages/shared/config.ts:293 | packages/shared/config.ts:293 | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  | Mobile in-app purchases |
| REVENUECAT_PURCHASE_PLATFORMS | Platforms (ios, android) whose apps offer purchases; none by default. | no | no | packages/shared/config.ts:296 | packages/shared/config.ts:298 | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  | Mobile in-app purchases |
| FREE_QUOTA_BOOKMARK_LIMIT | Mapped to quotas.free.bookmarkLimit (config.ts:638); no limit when unset. | no | no | packages/shared/config.ts:307 |  | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  |  |
| FREE_QUOTA_ASSET_SIZE_BYTES | Mapped to quotas.free.assetSizeBytes (config.ts:639); no limit when unset. | no | no | packages/shared/config.ts:308 |  | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  |  |
| FREE_BROWSER_CRAWLING_ENABLED | Mapped to quotas.free.browserCrawlingEnabled (config.ts:640). | no | no | packages/shared/config.ts:309 |  | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  |  |
| PAID_QUOTA_BOOKMARK_LIMIT | Mapped to quotas.paid.bookmarkLimit (config.ts:643); no limit when unset. | no | no | packages/shared/config.ts:310 |  | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  |  |
| PAID_QUOTA_ASSET_SIZE_BYTES | Mapped to quotas.paid.assetSizeBytes (config.ts:644); no limit when unset. | no | no | packages/shared/config.ts:311 |  | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  |  |
| PAID_BROWSER_CRAWLING_ENABLED | Mapped to quotas.paid.browserCrawlingEnabled (config.ts:645). | no | no | packages/shared/config.ts:312 |  | @karakeep/shared, @karakeep/web, @karakeep/trpc | starts |  |  |
| CRAWLER_HTTP_PROXY | HTTP proxies (comma-separated, one picked at random) for the crawler's outgoing HTTP requests. | yes | no | packages/shared/config.ts:315 |  | @karakeep/shared, @karakeep/workers | starts |  |  |
| CRAWLER_HTTPS_PROXY | Proxies for the crawler's outgoing HTTPS requests. | yes | no | packages/shared/config.ts:324 |  | @karakeep/shared, @karakeep/workers | starts |  |  |
| CRAWLER_NO_PROXY | Hosts that bypass the crawler proxy. | no | no | packages/shared/config.ts:333 |  | @karakeep/shared, @karakeep/workers | starts |  |  |
| CRAWLER_ALLOWED_INTERNAL_HOSTNAMES | Hostnames allowed even though they resolve to private, loopback or link-local addresses. | no | no | packages/shared/config.ts:342 |  | @karakeep/shared, @karakeep/workers | starts, tests |  |  |
| DB_WAL_MODE | Enable SQLite WAL mode. | no | no | packages/shared/config.ts:353 | packages/shared/config.ts:353 | @karakeep/shared, @karakeep/db, @karakeep/plugins | starts |  |  |
| OTEL_TRACING_ENABLED | Turns on OpenTelemetry tracing. | no | no | packages/shared/config.ts:356 | packages/shared/config.ts:356 | @karakeep/shared, @karakeep/api, @karakeep/shared-server, @karakeep/trpc | starts |  | OpenTelemetry tracing |
| OTEL_EXPORTER_OTLP_TRACES_ENDPOINT | OTLP HTTP endpoint for traces; traces go to the console when unset. | no | no | packages/shared/config.ts:357 |  | @karakeep/shared, @karakeep/api, @karakeep/shared-server, @karakeep/trpc | starts |  | OpenTelemetry tracing |
| OTEL_SERVICE_NAME | Service name prefix in the tracing backend. | no | no | packages/shared/config.ts:358 | packages/shared/config.ts:358 | @karakeep/shared, @karakeep/api, @karakeep/shared-server, @karakeep/trpc | starts |  | OpenTelemetry tracing |
| OTEL_SAMPLE_RATE | Share of traces sampled, from 0 to 1. | no | no | packages/shared/config.ts:359 | packages/shared/config.ts:359 | @karakeep/shared, @karakeep/api, @karakeep/shared-server, @karakeep/trpc | starts |  | OpenTelemetry tracing |
| EVENT_LOGS_ENABLED | Turns on structured event logs (sign-ins, bookmark creation and so on). | no | no | packages/shared/config.ts:362 | packages/shared/config.ts:362 | @karakeep/shared, @karakeep/shared-server | starts |  |  |
| OTEL_EVENT_LOGS_EXPORT_ENABLED | Export event logs over OTLP; the config fails without OTEL_EXPORTER_OTLP_LOGS_ENDPOINT (config.ts:691-699). | no | no | packages/shared/config.ts:363 | packages/shared/config.ts:363 | @karakeep/shared, @karakeep/shared-server | starts |  |  |
| OTEL_EXPORTER_OTLP_LOGS_ENDPOINT | OTLP HTTP endpoint for event logs. | no | no | packages/shared/config.ts:364 |  | @karakeep/shared, @karakeep/shared-server | starts |  |  |
| MEILI_ADDR | Meilisearch address; search is disabled when unset. | no | no | packages/plugins/search-meilisearch/src/env.ts:5, packages/plugins/vectorstore-meilisearch/src/env.ts:5 |  | @karakeep/plugins | starts, tests | `[{"where": "template", "how": "literal", "at": "docker/.env.sample:3"}, {"where": "compose", "how": "literal", "at": "docker/docker-compose.yml:15"}, {"where": "compose", "how": "reference", "at": "docker/docker-compose.dev.yml:19"}, {"where": "deployment", "how": "literal", "at": "kubernetes/web-deployment.yaml:22"}]` | Full-text and vector search |
| MEILI_MASTER_KEY | Master key of Meilisearch, shared by the server and the Meilisearch container (which reads the same .env in docker/docker-compose.yml:35-36). | yes | no | packages/plugins/search-meilisearch/src/env.ts:6, packages/plugins/vectorstore-meilisearch/src/env.ts:6 | packages/plugins/search-meilisearch/src/env.ts:6 | @karakeep/plugins | starts, tests | `[{"where": "template", "how": "literal", "at": "docker/.env.sample:4"}, {"where": "template", "how": "literal", "at": "kubernetes/.secrets_sample:3"}, {"where": "compose", "how": "reference", "at": "docker/docker-compose.dev.yml:61"}, {"where": "compose", "how": "literal", "at": "packages/e2e_tests/docker-compose.yml:28"}, {"where": "compose", "how": "literal", "at": "packages/e2e_tests/docker-compose.yml:95"}, {"where": "compose", "how": "literal", "at": "packages/benchmarks/docker-compose.yml:14"}, {"where": "compose", "how": "literal", "at": "packages/benchmarks/docker-compose.yml:24"}, {"where": "compose", "how": "literal", "at": "tools/seed-snapshot/docker-compose.yml:16"}, {"where": "compose", "how": "literal", "at": "tools/seed-snapshot/docker-compose.yml:27"}]` | Full-text and vector search |
| MEILI_BATCH_SIZE | Batch size of the Meilisearch index client (search-meilisearch/src/index.ts:194). | no | no | packages/plugins/search-meilisearch/src/env.ts:7, packages/plugins/vectorstore-meilisearch/src/env.ts:11 | packages/plugins/search-meilisearch/src/env.ts:7 | @karakeep/plugins | starts |  |  |
| MEILI_BATCH_TIMEOUT_MS | Batch timeout of the Meilisearch index client (search-meilisearch/src/index.ts:195). | no | no | packages/plugins/search-meilisearch/src/env.ts:8, packages/plugins/vectorstore-meilisearch/src/env.ts:12 | packages/plugins/search-meilisearch/src/env.ts:8 | @karakeep/plugins | starts |  |  |
| MEILI_VECTOR_ADDR | Meilisearch address of the vector store; MEILI_ADDR when unset (env.ts:17). | no | no | packages/plugins/vectorstore-meilisearch/src/env.ts:9 |  | @karakeep/plugins | starts |  |  |
| MEILI_VECTOR_MASTER_KEY | Master key of the vector-store Meilisearch; MEILI_MASTER_KEY when unset (env.ts:18). | yes | no | packages/plugins/vectorstore-meilisearch/src/env.ts:10 |  | @karakeep/plugins | starts |  |  |
| RESTATE_LISTEN_PORT | Port the Restate services listen on; setting it selects the Restate queue instead of the SQLite one (queue-restate/index.ts:12). | no | no | packages/plugins/queue-restate/src/env.ts:12 |  | @karakeep/plugins | starts, tests |  | Restate queue |
| RESTATE_INGRESS_ADDR | Restate ingress URL the queue client calls (src/index.ts:136); http://localhost:8080 by default. | no | no | packages/plugins/queue-restate/src/env.ts:13 | packages/plugins/queue-restate/src/env.ts:16 | @karakeep/plugins | starts, tests |  | Restate queue |
| RESTATE_ADMIN_ADDR | Restate admin URL (http://localhost:9070 by default); outside env.ts only the plugin tests use it. | no | no | packages/plugins/queue-restate/src/env.ts:17 | packages/plugins/queue-restate/src/env.ts:17 | @karakeep/plugins | tests |  | Restate queue |
| RESTATE_PUB_KEY | Public identity key the Restate services accept requests from (identityKeys, queue-restate/src/index.ts:163). | no | no | packages/plugins/queue-restate/src/env.ts:18, packages/plugins/queue-restate/src/index.ts:163 |  | @karakeep/plugins | starts |  | Restate queue |
| RESTATE_EXPOSE_CORE_SERVICES | Serve the semaphore and id-provider services (src/index.ts:156-157). | no | no | packages/plugins/queue-restate/src/env.ts:19 | packages/plugins/queue-restate/src/env.ts:19 | @karakeep/plugins | starts |  | Restate queue |
| RESTATE_ENABLE_DISPATCHERS | Serve each queue's dispatcher service (src/index.ts:148), so dispatchers and runners can run apart. | no | no | packages/plugins/queue-restate/src/env.ts:21 | packages/plugins/queue-restate/src/env.ts:21 | @karakeep/plugins | starts |  | Restate queue |
| RESTATE_ENABLE_RUNNERS | Serve each queue's runner service (src/index.ts:151). | no | no | packages/plugins/queue-restate/src/env.ts:22 | packages/plugins/queue-restate/src/env.ts:22 | @karakeep/plugins | starts |  | Restate queue |
| RESTATE_DISPATCHER_INACTIVITY_TIMEOUT_SECS | Inactivity timeout of a dispatcher (src/dispatcher.ts:44). | no | no | packages/plugins/queue-restate/src/env.ts:23 | packages/plugins/queue-restate/src/env.ts:23 | @karakeep/plugins | starts |  | Restate queue |
| KARAKEEP_VERSION | Tag of the karakeep image the compose file pulls (release by default). | no | no | docker/docker-compose.yml:3 | docker/docker-compose.yml:3 | @karakeep/root | starts | `[{"where": "template", "how": "literal", "at": "kubernetes/.env_sample:3"}]` |  |
| KARAKEEP_DISABLE_PRIVILEGE_DROP | Image only: true skips dropping Linux capabilities from the web and workers processes. | no | no | docker/root/etc/s6-overlay/scripts/drop-privileges:22 | docker/root/etc/s6-overlay/scripts/drop-privileges:22 | @karakeep/root | starts |  |  |
| NODE_ENV | Node environment, set in the image. | no | no | packages/trpc/index.ts:85 |  | @karakeep/trpc | starts | `[{"where": "dockerfile", "how": "literal", "at": "docker/Dockerfile:211"}]` |  |
| ARCH | Architecture suffix of the image tags and build cache (docker-bake.hcl:31-46). | no | no | docker/docker-bake.hcl:9 | docker/docker-bake.hcl:10 | @karakeep/root | builds, release | `[{"where": "ci", "how": "reference", "at": ".github/workflows/docker.yml:46"}]` |  |
| RELEASE | Release tag of the images; empty gives latest-ARCH tags (docker-bake.hcl:30-32). | no | no | docker/docker-bake.hcl:15 | docker/docker-bake.hcl:16 | @karakeep/root | release | `[{"where": "ci", "how": "reference", "at": ".github/workflows/docker.yml:47"}]` |  |
| VITE_BUILD_FIREFOX | Builds the extension for Firefox instead of Chrome. | no | no | apps/browser-extension/vite.config.ts:13 |  | @karakeep/browser-extension | builds | `[{"where": "ci", "how": "literal", "at": ".github/workflows/extension.yml:26"}]` |  |
| APP_VARIANT | development marks the development build of the mobile app in app.config.js. | no | no | apps/mobile/app.config.js:1 |  | @karakeep/mobile | starts, builds | `[{"where": "script", "how": "literal", "at": "apps/mobile/package.json:9"}, {"where": "script", "how": "literal", "at": "apps/mobile/package.json:12"}]` |  |
| EXPO_PUBLIC_REVENUECAT_IOS_API_KEY | RevenueCat public SDK key for iOS, inlined into the app bundle at build time (EXPO_PUBLIC_). | yes | no | apps/mobile/lib/purchases.ts:13, .github/workflows/ios.yml:33 |  | @karakeep/mobile | builds, release | `[{"where": "ci", "how": "secret", "at": ".github/workflows/ios.yml:33"}]` | Mobile in-app purchases |
| EXPO_PUBLIC_REVENUECAT_ANDROID_API_KEY | RevenueCat public SDK key for Android, inlined into the app bundle at build time (EXPO_PUBLIC_). | yes | no | apps/mobile/lib/purchases.ts:14, .github/workflows/android.yml:44 |  | @karakeep/mobile | builds, release | `[{"where": "ci", "how": "secret", "at": ".github/workflows/android.yml:44"}]` | Mobile in-app purchases |
| ANALYZE | true turns on the Next.js bundle analyzer. | no | no | apps/web/next.config.mjs:4 |  | @karakeep/web | builds |  |  |
| ALLOWED_DEV_ORIGINS | Comma-separated extra origins next dev serves dev resources to; dev-worktree.sh adds DEV_HOST. | no | no | apps/web/next.config.mjs:63 |  | @karakeep/web | starts | `[{"where": "script", "how": "variable", "at": "scripts/dev-worktree.sh:126"}]` |  |
| E2E_TEST_NO_BUILD | Any value makes the e2e setup run docker compose up without --build, reusing prebuilt images. | no | no | packages/e2e_tests/setup/startContainers.ts:53 |  | @karakeep/e2e_tests | tests | `[{"where": "ci", "how": "literal", "at": ".github/workflows/ci.yml:202"}, {"where": "script", "how": "literal", "at": "packages/e2e_tests/package.json:16"}]` |  |
| BENCH_BOOKMARKS | Bookmarks the benchmark seeds (400 by default). | no | no | packages/benchmarks/src/index.ts:26 | packages/benchmarks/src/index.ts:26 | @karakeep/benchmarks | tests |  |  |
| BENCH_TAGS | Tags the benchmark seeds (25 by default). | no | no | packages/benchmarks/src/index.ts:27 | packages/benchmarks/src/index.ts:27 | @karakeep/benchmarks | tests |  |  |
| BENCH_LISTS | Lists the benchmark seeds (6 by default). | no | no | packages/benchmarks/src/index.ts:28 | packages/benchmarks/src/index.ts:28 | @karakeep/benchmarks | tests |  |  |
| BENCH_SEED_CONCURRENCY | Concurrency of the benchmark seeding (12 by default). | no | no | packages/benchmarks/src/index.ts:29 | packages/benchmarks/src/index.ts:29 | @karakeep/benchmarks | tests |  |  |
| BENCH_USERS | Users the benchmark creates (3 by default). | no | no | packages/benchmarks/src/index.ts:30 | packages/benchmarks/src/index.ts:30 | @karakeep/benchmarks | tests |  |  |
| BENCH_KEEP_CONTAINERS | 1 keeps the benchmark containers running afterwards. | no | no | packages/benchmarks/src/index.ts:31 |  | @karakeep/benchmarks | tests |  |  |
| BENCH_TIME_MS | timeMs of the benchmark config (index.ts:32, 1000 by default). | no | no | packages/benchmarks/src/index.ts:32 | packages/benchmarks/src/index.ts:32 | @karakeep/benchmarks | tests |  |  |
| BENCH_WARMUP_MS | warmupMs of the benchmark config (index.ts:33, 300 by default). | no | no | packages/benchmarks/src/index.ts:33 | packages/benchmarks/src/index.ts:33 | @karakeep/benchmarks | tests |  |  |
| BENCH_NO_BUILD | 1 starts the benchmark stack without --build. | no | no | packages/benchmarks/src/startContainers.ts:68 |  | @karakeep/benchmarks | tests |  |  |
| BENCH_SKIP_BUILD | Same as BENCH_NO_BUILD. | no | no | packages/benchmarks/src/startContainers.ts:68 |  | @karakeep/benchmarks | tests |  |  |
| SEED_SNAPSHOT_RELEASE | Default release option of the seed-snapshot tool. | no | no | tools/seed-snapshot/src/index.ts:235 |  | @karakeep/seed-snapshot | prepares |  |  |
| SEED_SNAPSHOT_HEALTH_TIMEOUT_MS | Millisecond timeout read at index.ts:331 (120000 by default); its use was not traced. | no | no | tools/seed-snapshot/src/index.ts:331 | tools/seed-snapshot/src/index.ts:331 | @karakeep/seed-snapshot | prepares |  |  |
| SEED_SNAPSHOT_NO_BUILD | 1 starts the snapshot stack without building the image. | no | no | tools/seed-snapshot/src/index.ts:368 |  | @karakeep/seed-snapshot | prepares |  |  |
| SEED_SNAPSHOT_SKIP_BUILD | Same as SEED_SNAPSHOT_NO_BUILD. | no | no | tools/seed-snapshot/src/index.ts:369 |  | @karakeep/seed-snapshot | prepares |  |  |
| SEED_SNAPSHOT_CRAWL_TIMEOUT_MS | Millisecond timeout read at index.ts:782 (180000 by default); its use was not traced. | no | no | tools/seed-snapshot/src/index.ts:782 | tools/seed-snapshot/src/index.ts:782 | @karakeep/seed-snapshot | prepares |  |  |
| SEED_SNAPSHOT_IMPORT_TIMEOUT_MS | Millisecond timeout read at index.ts:1050 (120000 by default); its use was not traced. | no | no | tools/seed-snapshot/src/index.ts:1050 | tools/seed-snapshot/src/index.ts:1050 | @karakeep/seed-snapshot | prepares |  |  |
| SEED_SNAPSHOT_SETTLE_MS | Millisecond delay read at index.ts:1152 (15000 by default); its use was not traced. | no | no | tools/seed-snapshot/src/index.ts:1152 | tools/seed-snapshot/src/index.ts:1152 | @karakeep/seed-snapshot | prepares |  |  |
| KARAKEEP_ADHOC_USE_REAL_DB | 1 makes the ad-hoc crawl script use the real database instead of a scratch DATA_DIR. | no | no | apps/workers/scripts/crawlAdhoc.ts:42 |  | @karakeep/workers | debug |  |  |
| KARAKEEP_API_KEY | API key of a Karakeep user, sent as a Bearer token by the CLI, the MCP server and compare-models (required by the latter). | yes | no | apps/cli/src/index.ts:64, apps/mcp/src/shared.ts:15, tools/compare-models/src/config.ts:5 |  | @karakeep/cli, @karakeep/mcp, @karakeep/compare-models | starts | `[{"where": "template", "how": "literal", "at": "tools/compare-models/.env.example:2"}]` |  |
| KARAKEEP_SERVER_ADDR | Address of the Karakeep server the CLI and compare-models call. | no | no | apps/cli/src/index.ts:71, tools/compare-models/src/config.ts:6 |  | @karakeep/cli, @karakeep/compare-models | starts | `[{"where": "template", "how": "literal", "at": "tools/compare-models/.env.example:3"}]` |  |
| KARAKEEP_API_ADDR | Address of the Karakeep server the MCP server calls. | no | no | apps/mcp/src/shared.ts:14 |  | @karakeep/mcp | starts |  |  |
| KARAKEEP_CUSTOM_HEADERS | JSON object of extra HTTP headers the MCP server sends. | no | no | apps/mcp/src/shared.ts:19 |  | @karakeep/mcp | starts |  |  |
| KARAKEEP_CLOUD | 1 adds the cloud-only admin subscriptions commands to the CLI. | no | no | apps/cli/src/commands/admin.ts:725 |  | @karakeep/cli | starts |  |  |
| XDG_CONFIG_HOME | Base of the CLI config file karakeep/config.json (~/.config when unset). | no | no | apps/cli/src/lib/config.ts:31 | apps/cli/src/lib/config.ts:31 | @karakeep/cli | starts |  |  |
| MODEL1_NAME | First model name of compare-models, required by its schema (config.ts:7). | no | yes | tools/compare-models/src/config.ts:7 |  | @karakeep/compare-models | starts | `[{"where": "template", "how": "literal", "at": "tools/compare-models/.env.example:14"}]` |  |
| MODEL2_NAME | Second model name of compare-models, optional (config.ts:8). | no | no | tools/compare-models/src/config.ts:8 |  | @karakeep/compare-models | starts | `[{"where": "template", "how": "literal", "at": "tools/compare-models/.env.example:15"}]` |  |
| COMPARISON_MODE | model-vs-model (default) or model-vs-existing. | no | no | tools/compare-models/src/config.ts:12 | tools/compare-models/src/config.ts:14 | @karakeep/compare-models | starts | `[{"where": "template", "how": "literal", "at": "tools/compare-models/.env.example:9"}]` |  |
| COMPARE_LIMIT | Bookmarks compared (10 by default). | no | no | tools/compare-models/src/config.ts:15 | tools/compare-models/src/config.ts:18 | @karakeep/compare-models | starts | `[{"where": "template", "how": "literal", "at": "tools/compare-models/.env.example:22"}]` |  |
| INFERENCE_REASONING_EFFORT | Reasoning effort option of compare-models: low, medium, high, none or xhigh (config.ts:32). | no | no | tools/compare-models/src/config.ts:32 |  | @karakeep/compare-models | starts |  |  |
| WATCHPACK_POLLING | Poll for file changes instead of native watching in next dev; dev-worktree.sh defaults it to true (documented at lines 14-15). | no | no | scripts/dev-worktree.sh:123 | scripts/dev-worktree.sh:123 | @karakeep/root | starts | `[{"where": "compose", "how": "literal", "at": "docker/docker-compose.dev.yml:31"}]` |  |
| DEV_HOST | Hostname the browser uses to reach the worktree dev server (localhost by default, lines 12-13); another value is added to ALLOWED_DEV_ORIGINS. | no | no | scripts/dev-worktree.sh:120 | scripts/dev-worktree.sh:120 | @karakeep/root | starts |  |  |
| CACHE_REPO | Registry repository of the image build cache (docker-bake.hcl:41, 46). | no | no | docker/docker-bake.hcl:23 | docker/docker-bake.hcl:24 | @karakeep/root | builds, release |  |  |
| REBROWSER_PATCHES_RUNTIME_FIX_MODE | 0 disables the rebrowser patch in the ad-hoc crawl script (documented at crawlAdhoc.ts:31). | no | no | apps/workers/scripts/crawlAdhoc.ts:126 |  | @karakeep/workers | debug |  |  |
| KARAKEEP_PORT | Host port of the Karakeep container in the e2e, benchmark and seed-snapshot stacks (3000 by default in compose); the benchmark tRPC client stops when it is unset (trpc.ts:9). | no | yes | packages/benchmarks/src/trpc.ts:9, packages/e2e_tests/docker-compose.yml:22, packages/benchmarks/docker-compose.yml:9, tools/seed-snapshot/docker-compose.yml:11 | packages/e2e_tests/docker-compose.yml:22 | @karakeep/benchmarks | tests | `[{"where": "script", "how": "variable", "at": "packages/e2e_tests/setup/startContainers.ts:85"}, {"where": "script", "how": "variable", "at": "packages/benchmarks/src/startContainers.ts:83"}]` |  |
| KARAKEEP_REMOTE_PORT | Host port of the second Karakeep container of the e2e stack (3001 by default). | no | no | packages/e2e_tests/docker-compose.yml:47 | packages/e2e_tests/docker-compose.yml:47 |  | tests |  |  |
| MEILI_PORT | Host port of Meilisearch in the e2e stack (7700 by default). | no | no | packages/e2e_tests/docker-compose.yml:92 | packages/e2e_tests/docker-compose.yml:92 |  | tests | `[{"where": "script", "how": "variable", "at": "packages/e2e_tests/setup/startContainers.ts:87"}]` |  |
| AIMOCK_PORT | Host port of the mock AI server in the e2e stack (4010 by default). | no | no | packages/e2e_tests/docker-compose.yml:141 | packages/e2e_tests/docker-compose.yml:141 |  | tests | `[{"where": "script", "how": "variable", "at": "packages/e2e_tests/setup/startContainers.ts:86"}]` |  |
| KARAKEEP_CHROME_IMAGE | Image of the headless Chrome container in the e2e stack (a locally built karakeep-chrome image by default). | no | no | packages/e2e_tests/docker-compose.yml:97, .github/workflows/ci.yml:144 | packages/e2e_tests/docker-compose.yml:97 |  | tests, prepares, builds | `[{"where": "ci", "how": "variable", "at": ".github/workflows/ci.yml:113"}]` |  |
| SEED_SNAPSHOT_IMAGE | Image of the Karakeep container in the seed-snapshot stack (a locally built image by default). | no | no | tools/seed-snapshot/docker-compose.yml:4 | tools/seed-snapshot/docker-compose.yml:4 |  | prepares |  |  |
| KARAKEEP_CHROME_SANDBOX | true runs Chrome in the karakeep-chrome image with its sandbox; otherwise --no-sandbox is added (entrypoint.sh:13-16). | no | no | docker/chrome/entrypoint.sh:15 | docker/chrome/entrypoint.sh:15 |  | starts |  |  |
| RESTATE_INGRESS_PORT | Host port of the Restate ingress in the queue-restate test stack (8080 by default). | no | no | packages/plugins/queue-restate/src/tests/docker-compose.yml:5 | packages/plugins/queue-restate/src/tests/docker-compose.yml:5 |  | tests |  |  |
| RESTATE_ADMIN_PORT | Host port of the Restate admin API in the queue-restate test stack (9070 by default). | no | no | packages/plugins/queue-restate/src/tests/docker-compose.yml:6 | packages/plugins/queue-restate/src/tests/docker-compose.yml:6 |  | tests |  |  |
| REDIS_PORT | Host port of Redis in the ratelimit-redis test stack (6379 by default). | no | no | packages/plugins/ratelimit-redis/src/tests/docker-compose.yml:5 | packages/plugins/ratelimit-redis/src/tests/docker-compose.yml:5 |  | tests |  |  |
| EXPO_TOKEN | Expo access token handed to expo/expo-github-action (`token:`), which logs eas in before `eas build`. | yes | yes | .github/workflows/android.yml:36, .github/workflows/ios.yml:25 |  | @karakeep/mobile | builds, release | `[{"where": "ci", "how": "secret", "at": ".github/workflows/android.yml:36"}, {"where": "ci", "how": "secret", "at": ".github/workflows/ios.yml:25"}]` |  |
| EAS_SKIP_AUTO_FINGERPRINT | Step env of `eas build`: skips EAS's automatic project fingerprint. | no | no | .github/workflows/android.yml:42, .github/workflows/ios.yml:31 |  | @karakeep/mobile | builds | `[{"where": "ci", "how": "literal", "at": ".github/workflows/android.yml:42"}, {"where": "ci", "how": "literal", "at": ".github/workflows/ios.yml:31"}]` |  |
| SENTRY_AUTH_TOKEN | Step env of `eas build`; Sentry's token for the build (whether the build fails without it is not established). | yes | no | .github/workflows/android.yml:43, .github/workflows/ios.yml:32 |  | @karakeep/mobile | builds, release | `[{"where": "ci", "how": "secret", "at": ".github/workflows/android.yml:43"}, {"where": "ci", "how": "secret", "at": ".github/workflows/ios.yml:32"}]` |  |
| IMAGE | Name of the karakeep-chrome image the workflow publishes; ci.yml:106 reads the same line from the file. | no | yes | .github/workflows/chrome.yml:135 |  |  | release | `[{"where": "ci", "how": "literal", "at": ".github/workflows/chrome.yml:21"}]` |  |
| GOOGLE_CHROME_VERSION | Chrome version baked into the karakeep-chrome image and used in its tags. | no | yes | .github/workflows/chrome.yml:135 |  |  | release | `[{"where": "ci", "how": "literal", "at": ".github/workflows/chrome.yml:23"}]` |  |
| IMAGE_REVISION | Revision of the karakeep-chrome image, part of its immutable tag. | no | yes | .github/workflows/chrome.yml:135 |  |  | release | `[{"where": "ci", "how": "literal", "at": ".github/workflows/chrome.yml:24"}]` |  |
| GITHUB_TOKEN | The job's token, the password of docker/login-action for ghcr.io before publishing the chrome image. | yes | yes | .github/workflows/chrome.yml:112, .github/workflows/chrome.yml:159 |  |  | release | `[{"where": "ci", "how": "secret", "at": ".github/workflows/chrome.yml:112"}, {"where": "ci", "how": "secret", "at": ".github/workflows/chrome.yml:159"}]` |  |
| VERSION_TAG | Immutable tag of the chrome image, built from IMAGE, GOOGLE_CHROME_VERSION and IMAGE_REVISION. | no | yes | .github/workflows/chrome.yml:118, .github/workflows/chrome.yml:168, .github/workflows/chrome.yml:180 |  |  | release | `[{"where": "ci", "how": "reference", "at": ".github/workflows/chrome.yml:116"}, {"where": "ci", "how": "reference", "at": ".github/workflows/chrome.yml:165"}, {"where": "ci", "how": "reference", "at": ".github/workflows/chrome.yml:178"}]` |  |
| LATEST_TAG | The chrome image's latest tag. | no | yes | .github/workflows/chrome.yml:169, .github/workflows/chrome.yml:181 |  |  | release | `[{"where": "ci", "how": "reference", "at": ".github/workflows/chrome.yml:163"}, {"where": "ci", "how": "reference", "at": ".github/workflows/chrome.yml:176"}]` |  |
| RELEASE_TAG | The chrome image's release tag. | no | yes | .github/workflows/chrome.yml:170, .github/workflows/chrome.yml:182 |  |  | release | `[{"where": "ci", "how": "reference", "at": ".github/workflows/chrome.yml:164"}, {"where": "ci", "how": "reference", "at": ".github/workflows/chrome.yml:177"}]` |  |
| FORCE_COLOR | Workflow-level env of ci.yml: forces coloured output in every job's tools. | no | no | .github/workflows/ci.yml:16 |  |  | tests, builds, prepares | `[{"where": "ci", "how": "literal", "at": ".github/workflows/ci.yml:16"}]` |  |
| GH_TOKEN | The job's token (github.token) for `gh extension install` and `gh actions-lock --verify`, which checks actions.lock. | yes | yes | .github/workflows/ci.yml:29, .github/workflows/ci.yml:32 |  |  | prepares | `[{"where": "ci", "how": "reference", "at": ".github/workflows/ci.yml:22"}]` |  |
| BASE_SHA | Base commit of the push or merge group; the e2e image step fetches it to decide whether to pull or build the chrome image. | no | no | .github/workflows/ci.yml:137, .github/workflows/ci.yml:140 |  | @karakeep/e2e_tests | prepares, builds | `[{"where": "ci", "how": "reference", "at": ".github/workflows/ci.yml:133"}]` |  |
| GHCR_GITHUB_PAT | Password of docker/login-action for ghcr.io before the bake builds and pushes the images and before the manifests. | yes | yes | .github/workflows/docker.yml:37, .github/workflows/docker.yml:89 |  |  | builds, release | `[{"where": "ci", "how": "secret", "at": ".github/workflows/docker.yml:37"}, {"where": "ci", "how": "secret", "at": ".github/workflows/docker.yml:89"}]` |  |
| TAGS_LATEST | Comma-separated latest tags of the image of this matrix entry. | no | no | .github/workflows/docker.yml:110 |  |  | release | `[{"where": "ci", "how": "reference", "at": ".github/workflows/docker.yml:93"}]` |  |
| TAGS_RELEASE | Comma-separated release tags of the image of this matrix entry. | no | no | .github/workflows/docker.yml:118 |  |  | release | `[{"where": "ci", "how": "reference", "at": ".github/workflows/docker.yml:94"}]` |  |
| IS_RELEASE | true when the run is a release; the manifest step then writes the release tags. | no | no | .github/workflows/docker.yml:117 |  |  | release | `[{"where": "ci", "how": "reference", "at": ".github/workflows/docker.yml:95"}]` |  |
| IS_PUSH | true when the run is a push; the manifest step then writes the latest tags. | no | no | .github/workflows/docker.yml:109 |  |  | release | `[{"where": "ci", "how": "reference", "at": ".github/workflows/docker.yml:96"}]` |  |
| PUPPETEER_SKIP_DOWNLOAD | Step env of pnpm install in the CI setup action: Puppeteer skips its browser download. | no | no | tooling/github/setup/action.yml:17 |  |  | prepares | `[{"where": "ci", "how": "literal", "at": "tooling/github/setup/action.yml:17"}]` |  |
| PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD | Step env of pnpm install in the CI setup action: Playwright skips its browser download (the e2e job installs chromium at ci.yml:192). | no | no | tooling/github/setup/action.yml:18 |  |  | prepares | `[{"where": "ci", "how": "literal", "at": "tooling/github/setup/action.yml:18"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| @karakeep/web | Sign-in and registration screens | form | authClient.signIn.email | Email and password sign-in through better-auth (betterAuth at apps/web/server/auth.ts:421); sign-up can be disabled (auth.ts:454) and the first registered user becomes admin (auth.ts:550). | apps/web/lib/auth/client.ts:97 | apps/web/server/auth.ts:463 | `{"from": "registration", "env": [], "at": "apps/web/lib/auth/client.ts:125"}` | Account registration and email verification, Sign-in via credentials or OIDC, Bookmark creation from web, extension, mobile, and CLI, Admin user management, maintenance tasks, and update check |  |
| @karakeep/web | Sign-in and registration screens | form | authClient.signIn.email | The same form with the seed-snapshot users (test1@example.com admin, test2, test3) that pnpm dev:worktree applies; their password is a literal in the seed tool (see the secret_in_source gap). | apps/web/lib/auth/client.ts:97 | apps/web/server/auth.ts:463 | `{"from": "seed", "env": [], "at": "tools/seed-snapshot/src/index.ts:129", "user": "test1@example.com"}` | Sign-in via credentials or OIDC, starts of the whole system |  |
| @karakeep/web | Sign-in and registration screens | external provider | genericOAuth | Sign-in with a custom OpenID Connect provider configured by the OAUTH_* variables. | apps/web/server/auth.ts:613 |  | `{"from": "external", "env": ["OAUTH_WELLKNOWN_URL", "OAUTH_CLIENT_ID", "OAUTH_CLIENT_SECRET"], "at": "packages/shared/config.ts:61"}` | Sign-in via credentials or OIDC | Custom OIDC provider |
| @karakeep/web |  | api key | Bearer | An API key of a registered user sent as Authorization: Bearer and checked by authenticateApiKey. | apps/web/server/api/client.ts:15 | apps/web/server/api/client.ts:18 | `{"from": "registration", "env": [], "at": "apps/web/lib/auth/client.ts:125"}` | API key exchange and bearer authentication, Bookmark creation from web, extension, mobile, and CLI |  |
| @karakeep/browser-extension | Extension popup screens | form | api.apiKeys.exchange | The extension trades email and password for an API key (apiKeys.exchange). | apps/browser-extension/src/SignInPage.tsx:51 | packages/trpc/routers/apiKeys.ts:188 | `{"from": "registration", "env": [], "at": "apps/web/lib/auth/client.ts:125"}` | API key exchange and bearer authentication, Bookmark creation from web, extension, mobile, and CLI |  |
| @karakeep/mobile | Mobile sign-in and setup screens | form | api.apiKeys.exchange | The mobile app trades email and password for an API key it keeps for later calls. | apps/mobile/app/signin.tsx:96 | packages/trpc/routers/apiKeys.ts:188 | `{"from": "registration", "env": [], "at": "apps/web/lib/auth/client.ts:125"}` | API key exchange and bearer authentication, Bookmark creation from web, extension, mobile, and CLI, Mobile offline reading synchronization, Mobile in-app purchase and RevenueCat webhook sync |  |
| @karakeep/cli | CLI | api key | Bearer | The CLI sends the user's API key as a Bearer token to the server's tRPC API. | apps/cli/src/lib/trpc.ts:18 | apps/web/server/api/client.ts:18 | `{"from": "registration", "env": ["KARAKEEP_API_KEY", "KARAKEEP_SERVER_ADDR"], "at": "apps/cli/src/index.ts:64"}` | API key exchange and bearer authentication, Bookmark creation from web, extension, mobile, and CLI |  |
| @karakeep/mcp | MCP server | api key | Bearer | The MCP server calls the Karakeep API with the user's API key as a Bearer token. | apps/mcp/src/shared.ts:33 | apps/web/server/api/client.ts:18 | `{"from": "registration", "env": ["KARAKEEP_API_KEY", "KARAKEEP_API_ADDR"], "at": "apps/mcp/src/shared.ts:15"}` | API key exchange and bearer authentication, AI assistant bookmark operations over MCP |  |
| @karakeep/e2e_tests |  | api key | apiKeys.exchange | The e2e setup signs up admin@example.com and exchanges its password for an API key the tests use; the password is a literal (see the secret_in_source gap). | packages/e2e_tests/setup/seed.ts:14 | packages/trpc/routers/apiKeys.ts:188 | `{"from": "fixture", "env": [], "at": "packages/e2e_tests/setup/seed.ts:8"}` | tests of @karakeep/e2e_tests |  |
| @karakeep/api |  | token | bearerAuth | GET /api/metrics requires the PROMETHEUS_AUTH_TOKEN bearer token. | packages/api/routes/metrics.ts:28 |  | `{"from": "none", "env": ["PROMETHEUS_AUTH_TOKEN"], "at": "packages/shared/config.ts:219"}` | Runtime metrics, tracing, error reporting, and sandbox offloading |  |
| @karakeep/workers |  | token | bearerAuth | The workers' /metrics endpoint requires the same Prometheus bearer token. | apps/workers/server.ts:17 |  | `{"from": "none", "env": ["PROMETHEUS_AUTH_TOKEN"], "at": "packages/shared/config.ts:219"}` | Runtime metrics, tracing, error reporting, and sandbox offloading |  |
| @karakeep/workers |  | token | bearerAuth | The remote sandbox server accepts only requests carrying the shared SANDBOX_REMOTE_TOKEN as a bearer token (the client sends it at workers/sandbox/client.ts:48). | apps/workers/workers/sandbox/server.ts:250 |  | `{"from": "none", "env": ["SANDBOX_REMOTE_TOKEN"], "at": "packages/shared/config.ts:181"}` | Runtime metrics, tracing, error reporting, and sandbox offloading |  |
| @karakeep/api |  | token | stripe-signature | POST /api/webhooks/stripe verifies the stripe-signature header with the webhook secret. | packages/api/routes/webhooks.ts:16 |  | `{"from": "external", "env": ["STRIPE_WEBHOOK_SECRET"], "at": "packages/shared/config.ts:281"}` | Web subscription checkout and Stripe webhooks | Stripe |
| @karakeep/api |  | token | authorization | POST /api/webhooks/revenuecat compares the Authorization header with the configured token. | packages/api/routes/webhooks.ts:52 |  | `{"from": "external", "env": ["REVENUECAT_WEBHOOK_AUTH_TOKEN"], "at": "packages/shared/config.ts:288"}` | Mobile in-app purchase and RevenueCat webhook sync | RevenueCat |
| @karakeep/browser-extension | Extension popup screens | api key | api.apiKeys.validate | Sign the extension in by pasting an API key made in the web app's settings; the server validates it. | apps/browser-extension/src/SignInPage.tsx:64 | packages/trpc/routers/apiKeys.ts:232 | `{"from": "registration", "env": [], "at": "apps/web/lib/auth/client.ts:125"}` | API key exchange and bearer authentication, Bookmark creation from web, extension, mobile, and CLI |  |
| @karakeep/mobile | Mobile sign-in and setup screens | api key | api.apiKeys.validate | Sign the mobile app in by pasting an API key made in the web app's settings; the server validates it. | apps/mobile/app/signin.tsx:109 | packages/trpc/routers/apiKeys.ts:232 | `{"from": "registration", "env": [], "at": "apps/web/lib/auth/client.ts:125"}` | API key exchange and bearer authentication, Mobile offline reading synchronization |  |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| release-notes, charts, screenshots, snapshots, patches, skills, .agents, .claude, and .husky directories | Non-runtime documentation, release notes, static assets, pnpm dependency patches, seed tarballs, git hooks, and AI coding assistant skills; not architectural runtime components. |
| chatSessions and chatMessages tables in packages/db/schema.ts (lines 702-742) and CHAT_ENABLED/CHAT_MODEL config flags | Database schema and config flags exist for bookmark chat, but no active chat HTTP route or tRPC router is mounted in the checked-out commit. |
| Optional Redis rate limiter and Restate queue plugins | Registered dynamically by packages/shared-server/src/plugins.ts only when REDIS_URL or RESTATE_INGRESS_ADDR is configured; default runtime uses in-memory rate limiting and SQLite Liteque. |
| Helm chart repository referenced by charts/README.md | Actual Helm chart templates live outside this repository; charts/ only contains a README pointer. |

### Of the graph

| what | class |
| --- | --- |
| 19 tRPC routers under packages/trpc/routers/ expose about 150 query and mutation procedures (counted by .query( and .mutation( calls), reached through /api/trpc/*; only the routers are listed | large_surface_not_enumerated |
| 58 Expo Router screen files under apps/mobile/app/ are not listed as pages | large_surface_not_enumerated |
| Astro pages of apps/landing and Docusaurus pages of docs (583 Markdown files) are not listed as pages | large_surface_not_enumerated |
| CLI subcommands (12 command groups added in apps/cli/src/index.ts:80-91) and the MCP tools registered in apps/mcp/src/*.ts are not listed one by one | large_surface_not_enumerated |
| The Restate queue provider (packages/plugins/queue-restate) also starts its own Restate service endpoint on RESTATE_LISTEN_PORT; its routes are built by the Restate SDK and were not enumerated | not_established |
| chatSessions, chatMessages and config tables are declared in the schema but no reader or writer was found outside the migrations | not_established |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| @karakeep/e2e_tests | packages/e2e_tests/docker-compose.yml lines 26, 28, 36, 51, 56, 68, 95, 125 and 126 hold literal secrets (auth secret, Meilisearch key, OpenAI key, sandbox token, Garage S3 keys) for the test stack. | Test-only values written in the compose file; their values are not reproduced here. | secret_in_source |
| @karakeep/e2e_tests | packages/e2e_tests/vitest.config.ts:18 (NEXTAUTH_SECRET) and the fixture account password at packages/e2e_tests/setup/seed.ts:11 and :16. | Literal test credentials in tracked source. | secret_in_source |
| @karakeep/seed-snapshot | tools/seed-snapshot/src/index.ts:29 holds the seed users' password, and scripts/dev-worktree.sh:162 prints it after start; tools/seed-snapshot/docker-compose.yml lines 14, 16 and 27 hold literal secrets. | Development seed credentials in tracked source. | secret_in_source |
| @karakeep/benchmarks | packages/benchmarks/docker-compose.yml lines 12, 14, 24, 47 and 48 hold literal secrets (auth secret, Meilisearch key, Garage S3 keys). | Benchmark-only values written in the compose file. | secret_in_source |
| @karakeep/root | Templates hold placeholder values on secret lines: .env.sample:3, docker/.env.sample:4 and :6, kubernetes/.secrets_sample:2-4, tools/compare-models/.env.example:2 and :18. | A literal is written on the line; whether each is only a placeholder was not established. | secret_in_source |
|  | docker/docker-compose.yml loads .env into web (lines 12-13) and meilisearch (35-36); kubernetes/kustomization.yaml generates the config and secret from .env and .secrets (lines 6-7, 12). | Those files are made by the operator from docker/.env.sample, kubernetes/.env_sample and kubernetes/.secrets_sample and are not in the repository. | environment_file |
| @karakeep/root | Lint, format and typecheck: pnpm lint && pnpm exec sherif (.github/workflows/ci.yml:45), pnpm format (:58), pnpm typecheck (:71), and pnpm preflight (package.json:30). | Static checks, not tests, starts, builds or preparation. | other_kind |
| @karakeep/open-api | pnpm run check (packages/open-api/package.json:19) checks the OpenAPI spec without writing it. | A check, not one of the five kinds; its generate step is a prepares entry. | other_kind |
|  | Release steps: npm publish of the CLI, MCP server and SDK (.github/workflows/cli.yml:35, mcp.yml:27, sdk.yml:27), eas submit (android.yml:54, ios.yml:43), the karakeep-chrome image (chrome.yml:62) and kubectl apply of kubernetes/ (kubernetes/Makefile:18). | Publishing and deployment, outside the five kinds. | other_kind |
| @karakeep/browser-extension | No test files and no test script. | git ls-files shows no *.test.* or *.spec.* file under apps/browser-extension. | no_tests |
| @karakeep/cli | No test files and no test script. | git ls-files shows no *.test.* or *.spec.* file under apps/cli. | no_tests |
| @karakeep/db | No test files; the schema is exercised by the trpc tests on an in-memory database. | git ls-files shows no *.test.* or *.spec.* file under packages/db. | no_tests |
| @karakeep/sdk | No test files. | git ls-files shows no *.test.* or *.spec.* file under packages/sdk. | no_tests |
| @karakeep/open-api | No test files; CI only checks the generated spec for drift. | git ls-files shows no *.test.* or *.spec.* file under packages/open-api. | no_tests |
| @karakeep/shared-react | No test files. | git ls-files shows no *.test.* or *.spec.* file under packages/shared-react. | no_tests |
| @karakeep/landing | No test files. | git ls-files shows no *.test.* or *.spec.* file under apps/landing. | no_tests |
| @karakeep/docs | No test files. | git ls-files shows no *.test.* or *.spec.* file under docs. | no_tests |
| @karakeep/benchmarks | No test files; it measures performance. | git ls-files shows no *.test.* or *.spec.* file under packages/benchmarks. | no_tests |
| @karakeep/compare-models | No test files. | git ls-files shows no *.test.* or *.spec.* file under tools/compare-models. | no_tests |
| @karakeep/seed-snapshot | No test files. | git ls-files shows no *.test.* or *.spec.* file under tools/seed-snapshot. | no_tests |
| @karakeep/github | No test files; a GitHub Actions setup action. | git ls-files shows no *.test.* or *.spec.* file under tooling/github. | no_tests |
| oxlint | No test files; lint configuration. | git ls-files shows no *.test.* or *.spec.* file under tooling/oxlint. | no_tests |
| @karakeep/tailwind-config | No test files; Tailwind configuration. | git ls-files shows no *.test.* or *.spec.* file under tooling/tailwind. | no_tests |
| @karakeep/tsconfig | No test files; TypeScript configurations. | git ls-files shows no *.test.* or *.spec.* file under tooling/typescript. | no_tests |
| @karakeep/e2e_tests | Only interface tests: the module holds end-to-end API and Playwright web tests against a running stack. | Its test files are under packages/e2e_tests/tests, and its setup starts the compose stack (setup/startContainers.ts). | no_unit_tests |
| @karakeep/api | Hono REST API library, served by the web app. | No start or dev script; apps/web mounts it. | not_started |
| @karakeep/db | Drizzle schema and migrations library; it is prepared by db:migrate, not started. | No start or dev script; web and workers import it. | not_started |
| @karakeep/shared | Shared library (configuration, types, queues). | No start or dev script; other modules import it. | not_started |
| @karakeep/shared-react | Shared React library. | No start or dev script; the web, mobile and extension apps import it. | not_started |
| @karakeep/shared-server | Shared server library. | No start or dev script; other modules import it. | not_started |
| @karakeep/trpc | tRPC routers library, served by the web app. | No start or dev script; apps/web and packages/api import it. | not_started |
| @karakeep/plugins | Plugin libraries (queue, search, rate limiting) loaded by web and workers. | No start or dev script; other modules import it. | not_started |
| @karakeep/sdk | TypeScript SDK library. | No start script; it is built and published. | not_started |
| @karakeep/e2e_tests | End-to-end test suite. | It only has test scripts; its compose stack is started by the tests. | not_started |
| @karakeep/github | GitHub Actions setup action. | Used by the workflows, not started. | not_started |
| oxlint | Lint configuration. | Configuration only. | not_started |
| @karakeep/tailwind-config | Tailwind configuration. | Configuration only. | not_started |
| @karakeep/tsconfig | TypeScript configurations. | Configuration only. | not_started |
| @karakeep/landing | astro dev (apps/landing/package.json:8) listens on Astro's default port. | No port in the script or in the configuration files that were read. | port_not_declared |
| @karakeep/docs | docusaurus start (docs/package.json:7) listens on Docusaurus's default port. | No port in the script or in the configuration files that were read. | port_not_declared |
| @karakeep/mobile | expo start (apps/mobile/package.json:8) runs Metro on Expo's default port. | No port in the script or in the configuration files that were read. | port_not_declared |
| @karakeep/browser-extension | No debug command; the extension runs inside the browser, not in the Vite dev server's Node process. | No debug script or launch configuration, and node --inspect does not reach that code. | no_debug |
| @karakeep/landing | No debug command for the static Astro site. | No debug script or launch configuration in the repository. | no_debug |
| @karakeep/docs | No debug command for the static Docusaurus site. | No debug script or launch configuration in the repository. | no_debug |
| @karakeep/mobile | No debug command; the app runs on a device through Expo. | No debug script or launch configuration, and node --inspect does not reach that code. | no_debug |
| @karakeep/mobile | The Mobile app interface has no tests that drive it. | The six mobile test files are unit tests; the only interface tests are the Playwright web tests in packages/e2e_tests/tests/web. | no_ui_tests |
| @karakeep/browser-extension | The Browser extension interface has no tests that drive it. | No test files under apps/browser-extension. | no_ui_tests |
| @karakeep/landing | The Marketing site interface has no tests that drive it. | No test files under apps/landing. | no_ui_tests |
| @karakeep/docs | The Documentation site interface has no tests that drive it. | No test files under docs. | no_ui_tests |
| @karakeep/cli | The CLI interface has no tests that run it. | No test files under apps/cli. | no_ui_tests |
| @karakeep/mcp | The MCP server interface has no tests that drive it over the protocol. | The six apps/mcp test files (src/assets, bookmarks, highlights, lists, tags, utils .test.ts) sit beside the modules they test; no test of the interface itself was found. | no_ui_tests |
|  | AI tagging, summaries and embeddings need an OpenAI-compatible API key or an Ollama server; email needs an SMTP account; sign-up protection needs Cloudflare Turnstile keys. | OPENAI_API_KEY, OLLAMA_BASE_URL, SMTP_* and TURNSTILE_* point at external services. | external_account_required |
|  | Subscriptions need Stripe and RevenueCat accounts; OIDC sign-in needs a provider; mobile releases need Expo EAS, App Store and Google Play accounts; npm publishing needs an npm account. | STRIPE_*, REVENUECAT_*, OAUTH_* and the release workflows use those services. | external_account_required |
|  | Variables set in the repository but read only by outside tools: PUPPETEER_SKIP_DOWNLOAD and PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD (tooling/github/setup/action.yml:17-18), MEILI_NO_ANALYTICS (docker/docker-compose.yml:38), SENTRY_AUTH_TOKEN and EAS_SKIP_AUTO_FINGERPRINT (.github/workflows/android.yml:42-43), GH_TOKEN (.github/workflows/ci.yml:22), SENTRY_DISABLE_AUTO_UPLOAD (apps/mobile/package.json:10). | Their readers are npm packages, Next.js, Meilisearch, Sentry, EAS or gh, not code of this repository; they are left out of environment. | outside_repository |
|  | NEXTAUTH_URL_INTERNAL (docker/Dockerfile:213) and NEXT_PUBLIC_SECRET (kubernetes/.secrets_sample:4) have no reader in the repository. CLI_VERSION (apps/cli/src/index.ts:76) is defined by the bundler (apps/cli/vite.config.mts:34), and DEV, EXPO_OS and NEXT_RUNTIME are set by Astro, Expo and Next.js; Dockerfile build arguments (NODE_VERSION, MONOLITH_VERSION, YTDLP_*, S6_OVERLAY_*, GOOGLE_CHROME_VERSION, DEBIAN_DIGEST, BUILD_REVISION) are build-time values, and the shell scripts' own locals are not variables an operator sets. None of these is listed in environment. | git grep finds only the setting lines, or a reader whose value a tool sets. | not_established |
| @karakeep/db | pnpm db:studio (package.json:14, drizzle-kit studio at packages/db/package.json:12) opens Drizzle Studio. | A tool for browsing the database, not needed to test, start or build. | other_kind |
| @karakeep/docs | docusaurus deploy, swizzle, clear, write-translations, write-heading-ids and gen-api (docs/package.json:9-16). | Publishing and authoring helpers of the documentation site. | other_kind |
| @karakeep/web | portless run --name karakeep-web --lan next dev (apps/web/package.json:9) serves on an address portless assigns. | No port in the script or in the files that were read. | port_not_declared |
| @karakeep/landing | astro preview (apps/landing/package.json:11) and portless run --name karakeep-landing (:9) listen on a tool's default or assigned port. | No port in the scripts or in the files that were read. | port_not_declared |
| @karakeep/browser-extension | vite preview (apps/browser-extension/package.json:13) listens on Vite's default preview port; vite.config.ts:23 sets only the dev server port. | No preview port in the configuration. | port_not_declared |
| @karakeep/docs | docusaurus serve (docs/package.json:12) listens on Docusaurus's default port. | No port in the script or in the files that were read. | port_not_declared |
|  | docker/docker-compose.dev.yml lines 22, 79 and 100 give NEXTAUTH_SECRET a literal fallback after ${NEXTAUTH_SECRET:-. | A development default written in the compose file; its value is not reproduced here. | secret_in_source |
|  | pullfrog.yml:28-47 runs the Pullfrog AI agent action on workflow_dispatch with 13 provider keys from secrets (ANTHROPIC_API_KEY, CLAUDE_CODE_OAUTH_TOKEN, OPENAI_API_KEY, GOOGLE_GENERATIVE_AI_API_KEY, GEMINI_API_KEY, XAI_API_KEY, DEEPSEEK_API_KEY, MOONSHOT_API_KEY, KIMI_API_KEY, META_MODEL_API_KEY, OPENROUTER_API_KEY, AI_GATEWAY_API_KEY, OPENCODE_API_KEY, lines 34-47); the Bedrock, Vertex, Azure and OpenAI-compatible keys (50-80) are commented out. | An AI agent run, not a test, start, build, preparation, debug or release; its keys have no command to be used for. | other_kind |
