# Linkwarden (`linkwarden`)

Written by `python tests/references/case_pages.py` from the references in `examples/linkwarden/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/linkwarden/linkwarden |
| commit | 7edc0198daf4f3647f3070de251fff132346c172 |
| licence | AGPL-3.0 |
| why | Self-hosted collaborative bookmark manager monorepo (Yarn 4 workspaces): Next.js web app and REST API, Playwright/monolith archival and AI-tagging worker, Expo React Native mobile app, Vite browser extension with Safari Xcode wrapper, Prisma/PostgreSQL, and Meilisearch. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 82 |
| flows | 19 |
| flow steps | 130 |
| modules | 12 |
| entry points | 160 |
| routes joined to callers | 95 |
| external calls | 36 |
| stores | 22 |
| declared commands | 87 |
| proposed commands | 2 |
| environment variables | 150 |
| of which secret | 36 |
| logins | 14 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Linkwarden | altro |  |  |  | Self-hosted collaborative bookmark manager to collect, organize, read, annotate, and preserve webpages across web, worker, mobile, and browser extension apps. | . | `[{"at": "package.json:2", "has": "\"name\": \"linkwarden\""}, {"at": "README.md:30", "has": "collaborative bookmark manager"}]` |  |  |  |  |  |  |
| Web application | applicazione |  | Linkwarden | Browser | Next.js Pages Router web application serving both the browser interface and the REST API (/api/v1 and /api/v2). | apps/web | `[{"at": "apps/web/package.json:2", "has": "\"name\": \"@linkwarden/web\""}, {"at": "apps/web/next.config.js:6", "has": "const nextConfig ="}]` |  |  |  |  |  |  |
| Background worker | servizio o API |  | Linkwarden |  | Long-running Node/tsx worker process handling webpage archival, AI auto-tagging, Meilisearch indexing, RSS polling, and data migrations. | apps/worker | `[{"at": "apps/worker/package.json:2", "has": "\"name\": \"@linkwarden/worker\""}, {"at": "apps/worker/worker.ts:14", "has": "Initializing the worker"}]` |  |  |  |  |  |  |
| Mobile app | applicazione |  | Linkwarden | iOS device, Android device | Expo and React Native mobile client with share-sheet capture, offline SQLite and file caching, native social sign-in, and store subscriptions. | apps/mobile | `[{"at": "apps/mobile/package.json:2", "has": "\"name\": \"@linkwarden/mobile\""}, {"at": "apps/mobile/app.config.ts:4", "has": "name: \"Linkwarden\""}]` |  |  |  |  |  |  |
| Browser extension | applicazione |  | Linkwarden | Browser | Manifest V3 Vite and React browser extension for Chrome, Firefox, and Safari with popup capture, context menus, and omnibox search. | apps/extension | `[{"at": "apps/extension/package.json:2", "has": "\"name\": \"@linkwarden/extension\""}, {"at": "apps/extension/manifest.config.ts:83", "has": "manifest_version: 3"}]` |  |  |  |  |  |  |
| Primary database | database |  | Linkwarden | Postgres | Prisma schema, SQL migrations, database client singleton, and seed script defining Linkwarden's PostgreSQL data model. | packages/prisma | `[{"at": "packages/prisma/schema.prisma:6", "has": "provider = \"postgresql\""}, {"at": "packages/prisma/index.ts:5", "has": "export const prisma ="}]` |  |  |  |  |  |  |
| Archive file store | filesystem |  | Linkwarden | AWS S3 | Storage abstraction writing preserved webpage files (screenshots, PDFs, readability JSON, monolith HTML, previews) and avatars to local disk or S3-compatible object storage. | packages/filesystem | `[{"at": "packages/filesystem/createFile.ts:50", "has": "STORAGE_FOLDER"}, {"at": "packages/filesystem/s3Client.ts:9", "has": "new S3("}]` |  |  |  |  |  |  |
| Search index | database |  | Linkwarden | Meilisearch | Optional Meilisearch links index backing full-text search across saved links, descriptions, and preserved text content. | packages/lib/meilisearchClient.ts | `[{"at": "packages/lib/meilisearchClient.ts:6", "has": "new MeiliSearch("}, {"at": "apps/worker/workers/linkIndexing.ts:55", "has": "createIndex(\"links\""}]` |  |  |  |  |  |  |
| Shared packages | altro |  | Linkwarden |  | Shared workspace libraries providing Zod validation schemas, SSRF guards, SMTP/RSS/preview utilities, TanStack Query API hooks, and TypeScript types. | packages/lib, packages/router, packages/types | `[{"at": "packages/lib/package.json:2", "has": "@linkwarden/lib"}, {"at": "packages/router/package.json:2", "has": "@linkwarden/router"}]` |  |  |  |  |  |  |
| Container and workspace runtime | altro |  | Linkwarden |  | Multi-stage container build (compiling Rust monolith and bundling web and worker), Docker Compose stack, Yarn 4 workspace scripts, Vitest config, and Crowdin i18n configuration. | Dockerfile, docker-compose.yml, docker-compose.dev.yml, package.json, vitest.config.mts, crowdin.yml, .devcontainer, .vscode | `[{"at": "Dockerfile:99", "has": "prisma migrate deploy"}, {"at": "docker-compose.yml:1", "has": "services:"}]` |  |  |  |  |  |  |
| Repository automation | altro |  | Linkwarden | Github Actions | GitHub Actions workflows for builds, unit/integration/E2E tests, container releases, browser extension packaging, mobile EAS releases, and Crowdin i18n PR maintenance. | .github | `[{"at": ".github/workflows/ci.yml:1", "has": "name: CI"}, {"at": ".github/workflows/release-container.yml:55", "has": "docker/build-push-action"}]` |  |  |  |  |  |  |
| Authentication pages | schermata |  | Web application | Browser | Web pages for credential sign-in, SSO sign-in, registration, email verification, password reset, and invited member onboarding. | apps/web/pages/login.tsx, apps/web/pages/register.tsx, apps/web/pages/forgot.tsx, apps/web/pages/auth/reset-password.tsx, apps/web/pages/auth/verify-email.tsx, apps/web/pages/member-onboarding.tsx | `[{"at": "apps/web/pages/login.tsx:24", "has": "export default function Login"}, {"at": "apps/web/pages/register.tsx:29", "has": "export default function Register"}]` | GET /login, GET /register, GET /forgot, GET /auth/reset-password, GET /auth/verify-email, GET /member-onboarding |  |  |  |  |  |
| Dashboard | schermata |  | Web application | Browser | Main web workspace dashboard displaying configurable stats, pinned links, recent links, and collection sections. | apps/web/pages/index.tsx, apps/web/pages/dashboard.tsx | `[{"at": "apps/web/pages/dashboard.tsx:12", "has": "useDashboardData"}, {"at": "apps/web/pages/index.tsx:4", "has": "export default function Index"}]` | GET /, GET /dashboard |  |  |  |  |  |
| Links and Search | schermata |  | Web application | Browser | Web screens for browsing, creating, editing, pinning, and searching saved links. | apps/web/pages/links/index.tsx, apps/web/pages/links/[id].tsx, apps/web/pages/links/pinned.tsx, apps/web/pages/search.tsx, apps/web/components/LinkViews | `[{"at": "apps/web/pages/links/index.tsx:2", "has": "useLinks"}, {"at": "apps/web/pages/search.tsx:1", "has": "useLinks"}]` | GET /links, GET /links/[id], GET /links/pinned, GET /search |  |  |  |  |  |
| Collections and Tags | schermata |  | Web application | Browser | Web screens for organizing hierarchical collections, member sharing permissions, and tags. | apps/web/pages/collections/index.tsx, apps/web/pages/collections/[id].tsx, apps/web/pages/tags/index.tsx, apps/web/pages/tags/[id].tsx | `[{"at": "apps/web/pages/collections/index.tsx:13", "has": "useCollections"}, {"at": "apps/web/pages/tags/index.tsx:5", "has": "useTags"}]` | GET /collections, GET /collections/[id], GET /tags, GET /tags/[id] |  |  |  |  |  |
| Preserved archive viewer | schermata |  | Web application | Browser | Reader and archive screen rendering preserved screenshots, PDFs, monolith single-file HTML, readable articles, and text highlights. | apps/web/pages/preserved/[id].tsx, apps/web/pages/public/preserved/[id].tsx, apps/web/components/Preservation | `[{"at": "apps/web/pages/preserved/[id].tsx:2", "has": "PreservationPageContent"}, {"at": "apps/web/components/Preservation/ReadableView.tsx:72", "has": "/api/v1/archives/"}]` | GET /preserved/[id], GET /public/preserved/[id] |  |  |  |  |  |
| Public shared pages | schermata |  | Web application | Browser | Public read-only collection pages, public link detail pages, and generated RSS XML feeds for public collections. | apps/web/pages/public/collections/[id]/index.tsx, apps/web/pages/public/collections/[id]/rss.tsx, apps/web/pages/public/links/[id].tsx | `[{"at": "apps/web/pages/public/collections/[id]/index.tsx:35", "has": "export default function PublicCollections"}, {"at": "apps/web/pages/public/collections/[id]/rss.tsx:77", "has": "export default RSSFeed"}]` | GET /public/collections/[id], GET /public/collections/[id]/rss, GET /public/links/[id] |  |  |  |  |  |
| Account and Settings | schermata |  | Web application | Browser | User settings screens for profile, data import/export, preferences, API access tokens, RSS subscriptions, and cloud billing. | apps/web/pages/settings, apps/web/pages/subscribe.tsx | `[{"at": "apps/web/pages/settings/account.tsx:319", "has": "/api/v1/migration"}, {"at": "apps/web/pages/subscribe.tsx:21", "has": "export default function Subscribe"}]` | GET /settings, GET /settings/account, GET /settings/password, GET /settings/preference, GET /settings/access-tokens, GET /settings/billing, GET /settings/rss-subscriptions, GET /settings/background-jobs, GET /settings/worker, GET /subscribe |  |  |  |  |  |
| Admin console | schermata |  | Web application | Browser | Administrator console for creating or deleting users and inspecting or purging background archival jobs. | apps/web/pages/admin | `[{"at": "apps/web/pages/admin/user-administration.tsx:30", "has": "useUsers()"}, {"at": "apps/web/pages/admin/background-jobs.tsx:18", "has": "useDeletePreservations()"}]` | GET /admin, GET /admin/user-administration, GET /admin/background-jobs |  |  |  |  |  |
| Authentication and session API | autenticazione |  | Web application |  | NextAuth credentials/email/SSO authentication, mobile Apple/Google token exchange, bearer session tokens, API keys, and password reset/verification flows. | apps/web/pages/api/v1/auth, apps/web/pages/api/v1/session, apps/web/pages/api/v1/logins, apps/web/pages/api/v1/tokens, apps/web/lib/api/authProviders.ts, apps/web/lib/api/verifyUser.ts, apps/web/lib/api/verifyToken.ts, apps/web/lib/api/verifyByCredentials.ts, apps/web/lib/api/apple.ts, apps/web/lib/api/google.ts, apps/web/lib/api/emailVerificationCode.ts, apps/web/lib/api/sendPasswordResetRequest.ts, apps/web/lib/api/sendInvitationRequest.ts, apps/web/lib/api/controllers/session, apps/web/lib/api/controllers/tokens | `[{"at": "apps/web/pages/api/v1/auth/[...nextauth].ts:161", "has": "return await NextAuth"}, {"at": "apps/web/pages/api/v1/session/index.ts:8", "has": "export default async function session"}]` | * /api/v1/auth/[...nextauth], POST /api/v1/auth/forgot-password, POST /api/v1/auth/reset-password, POST /api/v1/auth/verify-email, POST /api/v1/auth/request-verification-email, POST /api/v1/auth/mobile/apple, POST /api/v1/auth/mobile/google, POST /api/v1/session, DELETE /api/v1/session, GET /api/v1/logins, GET /api/v1/tokens, POST /api/v1/tokens, DELETE /api/v1/tokens/[id] |  |  |  |  |  |
| Links, collections and tags API | servizio o API |  | Web application |  | Authenticated and public REST endpoints for bookmark CRUD, shared collections, tags, highlights, dashboard layouts, full-text search, and RSS subscriptions. | apps/web/pages/api/v1/links, apps/web/pages/api/v1/collections, apps/web/pages/api/v1/tags, apps/web/pages/api/v1/highlights, apps/web/pages/api/v1/dashboard, apps/web/pages/api/v2/dashboard, apps/web/pages/api/v1/search, apps/web/pages/api/v1/rss, apps/web/pages/api/v1/public, apps/web/lib/api/controllers/links, apps/web/lib/api/controllers/collections, apps/web/lib/api/controllers/tags, apps/web/lib/api/controllers/highlights, apps/web/lib/api/controllers/dashboard, apps/web/lib/api/controllers/search, apps/web/lib/api/controllers/public | `[{"at": "apps/web/pages/api/v1/links/index.ts:11", "has": "export default async function links"}, {"at": "apps/web/pages/api/v1/search/index.ts:6", "has": "export default async function search"}]` | GET /api/v1/links, POST /api/v1/links, PUT /api/v1/links, DELETE /api/v1/links, GET /api/v1/links/[id], PUT /api/v1/links/[id], DELETE /api/v1/links/[id], PUT /api/v1/links/[id]/archive, PUT /api/v1/links/[id]/order, GET /api/v1/links/[id]/highlights, DELETE /api/v1/links/archive, GET /api/v1/collections, POST /api/v1/collections, GET /api/v1/collections/[id], PUT /api/v1/collections/[id], DELETE /api/v1/collections/[id], GET /api/v1/tags, POST /api/v1/tags, DELETE /api/v1/tags, GET /api/v1/tags/[id], PUT /api/v1/tags/[id], DELETE /api/v1/tags/[id], PUT /api/v1/tags/merge, POST /api/v1/highlights, DELETE /api/v1/highlights/[id], GET /api/v1/search, GET /api/v1/dashboard, GET /api/v2/dashboard, PUT /api/v2/dashboard, GET /api/v1/rss, POST /api/v1/rss, DELETE /api/v1/rss/[id], GET /api/v1/public/collections/[id], GET /api/v1/public/collections/links, GET /api/v1/public/collections/tags, GET /api/v1/public/links/[id], GET /api/v1/public/users/[id] |  |  |  |  |  |
| Archives and media API | servizio o API |  | Web application |  | Endpoints for uploading and serving preserved link archives, signed sandboxed archive viewing tokens, user avatars, and proxied site favicons. | apps/web/pages/api/v1/archives, apps/web/pages/api/v1/preserved, apps/web/pages/api/v1/avatar, apps/web/pages/api/v1/getFavicon, apps/web/lib/api/archives, apps/web/lib/api/preserved | `[{"at": "apps/web/pages/api/v1/archives/[linkId].ts:312", "has": "export default async function Index"}, {"at": "apps/web/pages/api/v1/getFavicon/index.ts:33", "has": "export default async function handler"}]` | POST /api/v1/archives, GET /api/v1/archives/[linkId], POST /api/v1/archives/[linkId], GET /api/v1/preserved/token, GET /api/v1/preserved/view, GET /api/v1/avatar/[id], GET /api/v1/getFavicon |  |  |  |  |  |
| Users, migration and admin API | servizio o API |  | Web application |  | Endpoints for user registration/profile/preferences, bookmark import/export, instance configuration, usage analytics capture, and admin worker monitoring/purging. | apps/web/pages/api/v1/users, apps/web/pages/api/v1/migration, apps/web/pages/api/v1/config, apps/web/pages/api/v1/worker, apps/web/lib/api/controllers/users, apps/web/lib/api/controllers/migration, apps/web/lib/api/controllers/worker, apps/web/lib/api/captureEvent.ts | `[{"at": "apps/web/pages/api/v1/migration/index.ts:49", "has": "export default async function users"}, {"at": "apps/web/pages/api/v1/worker/index.ts:5", "has": "export default async function worker"}]` | GET /api/v1/users, POST /api/v1/users, GET /api/v1/users/me, GET /api/v1/users/[id], PUT /api/v1/users/[id], DELETE /api/v1/users/[id], PUT /api/v1/users/[id]/preference, GET /api/v1/migration, POST /api/v1/migration, GET /api/v1/config, GET /api/v1/worker, DELETE /api/v1/worker/preservation |  |  |  |  |  |
| Billing and store webhooks API | servizio o API |  | Web application |  | Cloud subscription checkout, mobile in-app purchase verification, and Stripe, Apple App Store, and Google Play webhook handlers. | apps/web/pages/api/v1/payment, apps/web/pages/api/v1/billing, apps/web/pages/api/v1/webhook, apps/web/pages/api/v1/webhooks, apps/web/lib/api/paymentCheckout.ts, apps/web/lib/api/billing | `[{"at": "apps/web/pages/api/v1/payment/index.ts:8", "has": "export default async function users"}, {"at": "apps/web/pages/api/v1/webhooks/stripe.ts:47", "has": "export default async function webhook"}]` | GET /api/v1/payment, POST /api/v1/billing/verify-store-purchase, POST /api/v1/webhook, POST /api/v1/webhooks/stripe, POST /api/v1/webhooks/app-store, POST /api/v1/webhooks/google-play |  |  |  |  |  |
| Web E2E test suite | altro |  | Web application |  | Playwright end-to-end tests for public, dashboard, email verification, and OIDC flows, including local SMTP sink and OIDC test provider. | apps/web/e2e, apps/web/playwright.config.ts | `[{"at": "apps/web/playwright.config.ts:10", "has": "testDir: \"./e2e\""}, {"at": "apps/web/e2e/support/mail-sink.mjs:29", "has": ".createServer("}]` |  |  |  |  |  |  |
| Worker supervisor | servizio o API |  | Background worker |  | Supervisor that spawns and restarts worker.ts, runs one-time app data migrations, and launches all background polling loops. | apps/worker/index.ts, apps/worker/worker.ts, apps/worker/workers/migrationWorker.ts | `[{"at": "apps/worker/index.ts:3", "has": "function launch()"}, {"at": "apps/worker/worker.ts:12", "has": "await migrationWorker();"}]` |  |  |  |  |  |  |
| Link preservation loop | lavoro a orario |  | Background worker |  | Periodic polling loop that claims unpreserved links, renders pages in headless Chromium via Playwright with SSRF protection, runs Rust monolith, generates readability/PDF/screenshots, and optionally submits URLs to the Wayback Machine. | apps/worker/workers/linkProcessing.ts, apps/worker/lib/archiveHandler.ts, apps/worker/lib/browser.ts, apps/worker/lib/preservationScheme, apps/worker/lib/getLinkBatchFairly.ts, apps/worker/lib/ssrfProxy.ts, apps/worker/lib/protectPageRequests.ts | `[{"at": "apps/worker/workers/linkProcessing.ts:25", "has": "export async function linkProcessing"}, {"at": "apps/worker/lib/preservationScheme/handleMonolith.ts:68", "has": "spawn(\"monolith\""}]` |  |  |  |  |  |  |
| AI auto-tagging loop | lavoro a orario |  | Background worker |  | Periodic polling loop that generates or selects tags for preserved links through Vercel AI SDK using the configured LLM provider. | apps/worker/workers/autoTagPreservedLinks.ts, apps/worker/lib/autoTagLink.ts, apps/worker/lib/prompts.ts | `[{"at": "apps/worker/workers/autoTagPreservedLinks.ts:19", "has": "export async function autoTagPreservedLinks"}, {"at": "apps/worker/lib/autoTagLink.ts:126", "has": "generateText("}]` |  |  |  |  |  |  |
| Search indexing loop | lavoro a orario |  | Background worker |  | Periodic polling loop that batches unindexed links from PostgreSQL into the Meilisearch links index and updates indexVersion. | apps/worker/workers/linkIndexing.ts, apps/worker/lib/getLinkBatch.ts | `[{"at": "apps/worker/workers/linkIndexing.ts:98", "has": "export async function startIndexing"}, {"at": "apps/worker/workers/linkIndexing.ts:198", "has": "addDocuments(chunk)"}]` |  |  |  |  |  |  |
| RSS polling loop | lavoro a orario |  | Background worker |  | Scheduled polling loop fetching subscribed RSS feeds via safeFetch and creating new Link records for unseen feed items. | apps/worker/workers/rssPolling.ts | `[{"at": "apps/worker/workers/rssPolling.ts:16", "has": "export async function startRSSPolling"}, {"at": "apps/worker/workers/rssPolling.ts:62", "has": "await rssHandler("}]` |  |  |  |  |  |  |
| Trial-end email worker | lavoro a orario |  | Background worker |  | Batch notifier sending trial-expiration emails via SMTP; defined in the worker package with its startup call commented out in worker.ts. | apps/worker/workers/trialEndEmailWorker.ts, apps/worker/templates/trialEnded.html | `[{"at": "apps/worker/workers/trialEndEmailWorker.ts:21", "has": "export async function trialEndEmailWorker"}, {"at": "apps/worker/worker.ts:19", "has": "// trialEndEmailWorker();"}]` |  |  |  |  |  |  |
| Mobile authentication and subscription screens | schermata |  | Mobile app | iOS device, Android device | Mobile sign-in, self-hosted server selection, Apple/Google native authentication, email verification, and App Store/Google Play subscription purchase screens. | apps/mobile/app/index.tsx, apps/mobile/app/verify-email.tsx, apps/mobile/app/subscribe.tsx, apps/mobile/store/auth.ts, apps/mobile/lib/iap.ts | `[{"at": "apps/mobile/app/index.tsx:32", "has": "export default function HomeScreen"}, {"at": "apps/mobile/app/subscribe.tsx:84", "has": "export default function SubscribeScreen"}]` |  |  |  |  |  |  |
| Mobile workspace and reader screens | schermata |  | Mobile app | iOS device, Android device | Tabbed mobile UI for dashboard, links, collections, tags, settings, incoming OS share intents, and native archive viewing. | apps/mobile/app/(tabs), apps/mobile/app/links/[id].tsx, apps/mobile/app/incoming.tsx, apps/mobile/app/_layout.tsx, apps/mobile/components, apps/mobile/lib/analytics.ts | `[{"at": "apps/mobile/app/_layout.tsx:36", "has": "export default function RootLayout"}, {"at": "apps/mobile/app/incoming.tsx:22", "has": "export default function IncomingScreen"}]` |  |  |  |  |  |  |
| Mobile offline cache | database |  | Mobile app | iOS device, Android device | On-device SQLite TanStack Query cache (react-query.db) and Expo FileSystem cache for offline access to preserved link files. | apps/mobile/lib/queryPersister.ts, apps/mobile/lib/cache.ts, apps/mobile/lib/offlineSync.ts, store:mobile-sqlite/react-query.db, store:mobile-fs/cache | `[{"at": "apps/mobile/lib/queryPersister.ts:9", "has": "react-query.db"}, {"at": "apps/mobile/lib/offlineSync.ts:459", "has": "fetchFormatToCache"}]` |  |  |  |  |  |  |
| Mobile secure credentials store | entità |  | Mobile app | iOS device, Android device | Encrypted device keychain/keystore entries storing the bearer session TOKEN and Linkwarden INSTANCE URL. | apps/mobile/store/auth.ts, store:expo-secure-store/TOKEN, store:expo-secure-store/INSTANCE | `[{"at": "apps/mobile/store/auth.ts:205", "has": "getItemAsync(\"TOKEN\")"}, {"at": "apps/mobile/store/auth.ts:206", "has": "getItemAsync(\"INSTANCE\")"}]` |  |  |  |  |  |  |
| Extension popup and options | schermata |  | Browser extension | Browser | Browser extension popup for saving the current tab or all tabs with tags/collection and options screen for configuring instance URL and API credentials. | apps/extension/index.html, apps/extension/src/pages/Popup, apps/extension/src/pages/Options, apps/extension/src/@/components | `[{"at": "apps/extension/src/pages/Popup/App.tsx:12", "has": "function App()"}, {"at": "apps/extension/src/pages/Options/Options.tsx:12", "has": "getElementById(\"options\")"}]` |  |  |  |  |  |  |
| Extension background worker | servizio o API |  | Browser extension |  | MV3 background script handling right-click context menus, address-bar omnibox search (lw keyword), and authenticated API calls to Linkwarden. | apps/extension/src/pages/Background, apps/extension/src/@/lib/actions, apps/extension/src/@/lib/auth | `[{"at": "apps/extension/src/pages/Background/index.ts:197", "has": "contextMenus.onClicked"}, {"at": "apps/extension/src/pages/Background/index.ts:326", "has": "omnibox.onInputChanged"}]` |  |  |  |  |  |  |
| Extension browser storage | entità |  | Browser extension | Browser | Browser extension storage persisting instance URL, API token, default collection, and cached bookmark metadata. | apps/extension/src/@/lib/config.ts, apps/extension/src/@/lib/cache.ts, store:browser-storage/linkwarden_config, store:browser-storage/lw_bookmarks_metadata_cache | `[{"at": "apps/extension/src/@/lib/config.ts:11", "has": "linkwarden_config"}, {"at": "apps/extension/src/@/lib/cache.ts:13", "has": "lw_bookmarks_metadata_cache"}]` |  |  |  |  |  |  |
| Safari macOS wrapper | applicazione |  | Browser extension | macOS | Native macOS Xcode app and Safari Web Extension wrapper packaging the dist-safari web extension bundle for App Store Connect. | apps/extension/safari | `[{"at": "apps/extension/safari/Linkwarden/Linkwarden/AppDelegate.swift:11", "has": "class AppDelegate"}, {"at": "apps/extension/safari/Linkwarden/Linkwarden Extension/SafariWebExtensionHandler.swift:11", "has": "SafariWebExtensionHandler"}]` |  |  |  |  |  |  |
| User | entità |  | Primary database | Primary database | User profile, credentials, preferences, linked OAuth accounts, bearer/API access tokens, and email/password verification records. | packages/prisma/schema.prisma, store:postgres/User, store:postgres/Account, store:postgres/AccessToken, store:postgres/VerificationToken, store:postgres/EmailVerificationCode, store:postgres/PasswordResetToken | `[{"at": "packages/prisma/schema.prisma:28", "has": "model User {"}, {"at": "packages/prisma/schema.prisma:254", "has": "model AccessToken {"}]` |  |  |  |  |  |  |
| Collection | entità |  | Primary database | Primary database | Hierarchical bookmark collection, member sharing permissions (UsersAndCollections), and customizable dashboard layout sections. | packages/prisma/schema.prisma, store:postgres/Collection, store:postgres/UsersAndCollections, store:postgres/DashboardSection | `[{"at": "packages/prisma/schema.prisma:130", "has": "model Collection {"}, {"at": "packages/prisma/schema.prisma:155", "has": "model UsersAndCollections {"}]` |  |  |  |  |  |  |
| Link | entità |  | Primary database | Primary database | Saved URL or uploaded document record, archival artifact paths, extracted text content, search index version, and reader highlights. | packages/prisma/schema.prisma, store:postgres/Link, store:postgres/Highlight | `[{"at": "packages/prisma/schema.prisma:170", "has": "model Link {"}, {"at": "packages/prisma/schema.prisma:280", "has": "model Highlight {"}]` |  |  |  |  |  |  |
| Tag | entità |  | Primary database | Primary database | User-owned or AI-generated tag linked to bookmarks, with optional per-tag archival format overrides. | packages/prisma/schema.prisma, store:postgres/Tag | `[{"at": "packages/prisma/schema.prisma:206", "has": "model Tag {"}]` |  |  |  |  |  |  |
| Subscription | entità |  | Primary database | Primary database | Cloud subscription state across Stripe, Apple App Store, and Google Play, including seat quantity and child member links. | packages/prisma/schema.prisma, store:postgres/Subscription | `[{"at": "packages/prisma/schema.prisma:226", "has": "model Subscription {"}]` |  |  |  |  |  |  |
| RssSubscription | entità |  | Primary database | Primary database | Subscribed RSS feed URL bound to a target collection and owner for periodic polling. | packages/prisma/schema.prisma, store:postgres/RssSubscription | `[{"at": "packages/prisma/schema.prisma:268", "has": "model RssSubscription {"}]` |  |  |  |  |  |  |
| Shared query hooks | funzionalità |  | Shared packages |  | TanStack Query hooks shared between web and mobile apps for fetching and mutating links, collections, tags, highlights, tokens, RSS, and user state. | packages/router | `[{"at": "packages/router/links.tsx:474", "has": "\"/api/v1/links\""}, {"at": "packages/router/collections.tsx:90", "has": "\"/api/v1/collections\""}]` |  |  |  |  |  |  |
| Shared utilities and mail/RSS helpers | funzionalità |  | Shared packages |  | Shared Zod schemas, SSRF/safeFetch network guards, Nodemailer SMTP transport, RSS feed parser/importer, and image preview generator. | packages/lib | `[{"at": "packages/lib/transporter.ts:4", "has": "createTransport("}, {"at": "packages/lib/rssHandler.ts:102", "has": "prisma.link.create("}]` |  |  |  |  |  |  |
| Member user | attore | external |  |  | Person who signs in via web, mobile, or browser extension to save, read, annotate, search, and share bookmarks. |  | `[{"at": "apps/web/pages/login.tsx:48", "has": "signIn(\"credentials\""}]` |  | apps/web/pages/login.tsx:24, apps/mobile/app/index.tsx:32, apps/extension/src/pages/Popup/App.tsx:12 |  |  |  |  |
| Public visitor | attore | external |  |  | Unauthenticated person browsing a publicly shared collection, link, preserved view, or collection RSS feed. |  | `[{"at": "apps/web/pages/public/collections/[id]/index.tsx:35", "has": "export default function PublicCollections"}]` |  | apps/web/pages/public/collections/[id]/index.tsx:35, apps/web/pages/public/collections/[id]/rss.tsx:77 |  |  |  |  |
| Administrator | attore | external |  |  | Instance administrator (configured by NEXT_PUBLIC_ADMIN, defaulting to user id 1) managing users and background preservation jobs. |  | `[{"at": "apps/web/pages/api/v1/worker/index.ts:12", "has": "NEXT_PUBLIC_ADMIN"}]` |  | apps/web/pages/admin/user-administration.tsx:37, apps/web/pages/api/v1/worker/index.ts:12 |  |  |  |  |
| Developer | attore | external |  |  | Engineer developing, testing, building, and releasing Linkwarden apps and containers. |  | `[{"at": "package.json:17", "has": "concurrently:dev"}]` |  | package.json:17, .github/workflows/ci.yml:3 |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser (Chromium, Firefox, Safari) rendering the Next.js web application and running the browser extension. |  | `[{"at": "apps/extension/manifest.config.ts:31", "has": "minimumChromeVersion"}]` |  | apps/web/next.config.js:6, apps/extension/manifest.config.ts:83 |  |  |  |  |
| iOS device | dispositivo | external |  |  | iPhone or iPad (supportsTablet) running the Expo React Native mobile app. |  | `[{"at": "apps/mobile/app.config.ts:13", "has": "bundleIdentifier: \"app.linkwarden\""}]` |  | apps/mobile/app.config.ts:11 |  |  |  |  |
| Android device | dispositivo | external |  |  | Android phone or tablet running the Expo React Native mobile app. |  | `[{"at": "apps/mobile/app.config.ts:29", "has": "package: \"app.linkwarden\""}]` |  | apps/mobile/app.config.ts:24 |  |  |  |  |
| macOS | dispositivo | external |  |  | macOS host running the Safari Web Extension container app. |  | `[{"at": "apps/extension/safari/Linkwarden/Linkwarden/AppDelegate.swift:11", "has": "NSApplicationDelegate"}]` |  | apps/extension/safari/Linkwarden/Linkwarden/AppDelegate.swift:11 |  |  |  |  |
| Postgres | database | external |  |  | PostgreSQL 16 database instance storing all structured Linkwarden application tables. |  | `[{"at": "docker-compose.yml:3", "has": "postgres:16-alpine"}]` |  | docker-compose.yml:3, packages/prisma/schema.prisma:6 | postgresql | provider | relational database server | PostgreSQL wire protocol via Prisma Client |
| Meilisearch | database | external |  |  | Optional Meilisearch server indexing link metadata and preserved text for instant full-text search. |  | `[{"at": "docker-compose.yml:22", "has": "getmeili/meilisearch"}]` |  | docker-compose.yml:22, packages/lib/meilisearchClient.ts:6 | meilisearch | provider | full-text search engine | HTTP REST API via meilisearch SDK |
| AWS S3 | database | external |  |  | Optional AWS S3 or DigitalOcean Spaces bucket storing preserved link artifacts and user avatars when SPACES_* variables are configured. |  | `[{"at": "packages/filesystem/s3Client.ts:9", "has": "new S3("}]` |  | packages/filesystem/s3Client.ts:1, packages/filesystem/createFile.ts:43 | aws.s3 | provider | optional S3-compatible object storage for preserved archives and avatars | S3 HTTP API via @aws-sdk/client-s3 |
| SMTP mail server | servizio o API | external |  |  | Optional SMTP server sending email verification codes, password reset links, subscription invitations, and trial notifications. |  | `[{"at": "packages/lib/transporter.ts:4", "has": "createTransport("}]` |  | packages/lib/transporter.ts:4, apps/web/lib/api/sendPasswordResetRequest.ts:32 |  | provider | outgoing transactional email delivery | SMTP connection via Nodemailer |
| Stripe | gateway | external |  |  | Optional Stripe billing backend powering Linkwarden Cloud checkout sessions, customer portal, seat updates, and subscription webhooks. |  | `[{"at": "apps/web/lib/api/paymentCheckout.ts:65", "has": "stripe.checkout.sessions.create"}]` |  | apps/web/lib/api/paymentCheckout.ts:65, apps/web/pages/api/v1/webhooks/stripe.ts:85 | stripe | provider | web subscription billing and payment processor | Stripe REST API and signed webhooks |
| App Store | servizio o API | external |  |  | Apple App Store Server API and notification service verifying and syncing iOS mobile subscriptions. |  | `[{"at": "apps/web/lib/api/billing/appStore.ts:31", "has": "new AppStoreServerAPIClient"}]` |  | apps/web/lib/api/billing/appStore.ts:31, apps/web/pages/api/v1/webhooks/app-store.ts:35 | app-store | provider | iOS in-app subscription verification and server notifications | App Store Server API and V2 JWS webhook notifications |
| Google Play Billing | gateway | external |  |  | Google Play Android Publisher API and Real-Time Developer Notifications syncing Android subscriptions. |  | `[{"at": "apps/web/lib/api/billing/googlePlay.ts:5", "has": "androidpublisher.googleapis.com"}]` |  | apps/web/lib/api/billing/googlePlay.ts:5, apps/web/pages/api/v1/webhooks/google-play.ts:38 |  | provider | Android in-app subscription verification and Pub/Sub notifications | Android Publisher v3 REST API and Cloud Pub/Sub push webhooks |
| PostHog | servizio o API | external |  |  | Optional analytics backend used on Linkwarden Cloud when POSTHOG_KEY and POSTHOG_HOST are set and user opt-in is enabled. |  | `[{"at": "apps/web/lib/api/captureEvent.ts:14", "has": "new PostHog("}]` |  | apps/web/lib/api/captureEvent.ts:14, apps/web/lib/client/analytics.ts:1, apps/mobile/lib/analytics.ts:8 | posthog | provider | optional privacy-sanitized product analytics | HTTPS event capture via posthog-node, posthog-js, and posthog-react-native |
| Sign in with Apple | autenticazione | external |  |  | Apple identity service used for web OAuth SSO and native iOS mobile sign-in. |  | `[{"at": "apps/web/lib/api/apple.ts:6", "has": "https://appleid.apple.com"}]` |  | apps/web/lib/api/apple.ts:6, apps/mobile/store/auth.ts:463 | apple.signin | provider | Apple OAuth and mobile identity token issuer | OAuth redirect and JWKS ID token verification |
| Google OAuth | autenticazione | external |  |  | Google identity service used for web OAuth SSO and native mobile Google Sign-In. |  | `[{"at": "apps/web/lib/api/google.ts:4", "has": "createRemoteJWKSet"}]` |  | apps/web/lib/api/google.ts:4, apps/mobile/store/auth.ts:535 | google.oauth | provider | Google OAuth and mobile identity token issuer | OAuth redirect and JWKS ID token verification |
| OAuth and OIDC identity providers | autenticazione | external |  |  | 58 optional NextAuth OAuth/OIDC providers (including Auth0, Authentik, Authelia, GitHub, Keycloak, Okta, Zitadel, and generic OIDC) selectable by environment flags. |  | `[{"at": "apps/web/lib/api/authProviders.ts:768", "has": "id: \"oidc\""}]` |  | apps/web/lib/api/authProviders.ts:140, apps/web/pages/api/v1/auth/[...nextauth].ts:149 |  | provider | configurable third-party SSO identity providers | OAuth 2.0 and OpenID Connect redirects via NextAuth |
| Openai | servizio o API | external |  |  | OpenAI or custom OpenAI-compatible LLM endpoint used by the worker to auto-tag preserved links. |  | `[{"at": "apps/worker/lib/autoTagLink.ts:30", "has": "https://api.openai.com/v1"}]` |  | apps/worker/lib/autoTagLink.ts:30 | openai | provider | LLM provider for AI auto-tagging (OpenAI and OpenAI-compatible APIs) | HTTPS chat completions via @ai-sdk/openai-compatible |
| Azure Openai | servizio o API | external |  |  | Optional Azure OpenAI service used by the worker for link auto-tagging. |  | `[{"at": "apps/worker/lib/autoTagLink.ts:44", "has": "azure(process.env.AZURE_MODEL)"}]` |  | apps/worker/lib/autoTagLink.ts:44 | azure.openai | provider | optional LLM provider for AI auto-tagging | HTTPS API via @ai-sdk/azure |
| Anthropic | servizio o API | external |  |  | Optional Anthropic Claude API used by the worker for link auto-tagging. |  | `[{"at": "apps/worker/lib/autoTagLink.ts:46", "has": "anthropic(process.env.ANTHROPIC_MODEL)"}]` |  | apps/worker/lib/autoTagLink.ts:46 | anthropic | provider | optional LLM provider for AI auto-tagging | HTTPS API via @ai-sdk/anthropic |
| Ollama | servizio o API | external |  |  | Optional local or self-hosted Ollama server generating link tags. |  | `[{"at": "apps/worker/lib/autoTagLink.ts:48", "has": "createOllama("}]` |  | apps/worker/lib/autoTagLink.ts:48 | ollama | provider | optional self-hosted local LLM provider for AI auto-tagging | HTTP API via ollama-ai-provider-v2 |
| OpenRouter | gateway | external |  |  | Optional OpenRouter gateway routing AI auto-tagging requests. |  | `[{"at": "apps/worker/lib/autoTagLink.ts:58", "has": "createOpenRouter("}]` |  | apps/worker/lib/autoTagLink.ts:58 | openrouter | provider | optional multi-model LLM gateway for AI auto-tagging | HTTPS API via @openrouter/ai-sdk-provider |
| Perplexity | servizio o API | external |  |  | Optional Perplexity API generating link tags. |  | `[{"at": "apps/worker/lib/autoTagLink.ts:65", "has": "perplexity("}]` |  | apps/worker/lib/autoTagLink.ts:65 | perplexity | provider | optional LLM provider for AI auto-tagging | HTTPS API via @ai-sdk/perplexity |
| Internet Archive | servizio o API | external |  |  | Wayback Machine service optionally notified when preserving a bookmark. |  | `[{"at": "apps/worker/lib/preservationScheme/sendToWayback.ts:14", "has": "https://web.archive.org/save/"}]` |  | apps/worker/lib/preservationScheme/sendToWayback.ts:14 | internet-archive | piattaforma di integrazione | public web archive snapshot destination | HTTP GET to web.archive.org/save/<url> |
| DuckDuckGo Icons | servizio o API | external |  |  | DuckDuckGo icon proxy queried as a fallback when fetching bookmark favicons. |  | `[{"at": "apps/web/pages/api/v1/getFavicon/index.ts:67", "has": "icons.duckduckgo.com"}]` |  | apps/web/pages/api/v1/getFavicon/index.ts:67 | duckduckgo-icons | provider | fallback website favicon lookup | HTTP GET proxied by /api/v1/getFavicon |
| Google Favicon service | servizio o API | external |  |  | Google gstatic faviconV2 endpoint queried first by /api/v1/getFavicon. |  | `[{"at": "apps/web/pages/api/v1/getFavicon/index.ts:64", "has": "t2.gstatic.com/faviconV2"}]` |  | apps/web/pages/api/v1/getFavicon/index.ts:64 |  | provider | primary website favicon lookup | HTTP GET proxied by /api/v1/getFavicon |
| Target websites and RSS feeds | servizio o API | external |  |  | Third-party URLs and RSS feeds submitted by users for webpage preservation and feed subscription polling. |  | `[{"at": "apps/worker/lib/archiveHandler.ts:38", "has": "assertUrlIsSafeForServerSideFetch"}]` |  | apps/worker/lib/archiveHandler.ts:38, apps/worker/workers/rssPolling.ts:6 |  | piattaforma di integrazione | external web pages and syndicated RSS feeds archived by Linkwarden | Playwright Chromium navigation, monolith fetch, and SSRF-guarded HTTP GET |
| Github Actions | servizio o API | external |  |  | Runs Linkwarden's build, unit, integration, E2E, container, extension, and mobile release workflows. |  | `[{"at": ".github/workflows/ci.yml:24", "has": "uses: ./.github/workflows/build.yml"}]` |  | .github/workflows/ci.yml:1, .github/workflows/e2e-tests.yml:1 | github.actions | provider | CI/CD workflow runner | YAML workflows triggered on push, pull request, tags, and manual dispatch |
| Docker Hub | altro | external |  |  | Supplies rust, node, postgres, and meilisearch container images. |  | `[{"at": "Dockerfile:11", "has": "node:22.23.4-bookworm-slim"}]` |  | Dockerfile:4, Dockerfile:11, docker-compose.yml:3 | docker-hub | provider | base container image registry | Docker image pulls during build and compose startup |
| GitHub Container Registry | servizio o API | external |  |  | Hosts published ghcr.io/linkwarden/linkwarden production and edge container images. |  | `[{"at": "docker-compose.yml:13", "has": "ghcr.io/linkwarden/linkwarden"}]` |  | docker-compose.yml:13, .github/workflows/release-container.yml:55 |  | provider | published Linkwarden container image registry | Docker Buildx push from release workflows and pull in docker-compose.yml |
| Expo.dev | servizio o API | external |  |  | Expo Application Services: the EAS CLI builds the iOS and Android releases locally in CI and submits them to the stores. |  | `[{"at": ".github/workflows/mobile-release.yml:69", "has": "eas build"}, {"at": ".github/workflows/mobile-release.yml:86", "has": "eas submit"}]` |  | apps/mobile/eas.json:1, .github/workflows/mobile-release.yml:69, .github/workflows/mobile-release.yml:86 | expodev | provider | mobile build tooling and store submission (EAS) | EAS CLI in mobile-release.yml: eas build --local on the runner, then eas submit |
| Crowdin | servizio o API | external |  |  | Translation service configured by crowdin.yml to translate apps/web/public/locales/en/common.json into the other locale folders. |  | `[{"at": "crowdin.yml:2", "has": "/apps/web/public/locales/en/common.json"}]` |  | crowdin.yml:1 | crowdin | provider | community localization sync | crowdin.yml source and translation file mapping |
| Dependabot | servizio o API | external |  |  | Proposes dependency updates according to .github/dependabot.yml. |  | `[{"at": ".github/dependabot.yml:1", "has": "version:"}]` |  | .github/dependabot.yml:1 | dependabot | provider | automated dependency update pull requests | GitHub bot reading .github/dependabot.yml |

## 4. Flows

### Credentials sign-in and email verification

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Member user, Authentication pages, Authentication and session API, User, SMTP mail server, Dashboard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Authentication pages | Sign-in form submit on /login |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | EmailVerificationCode created or emailVerified timestamp set |
| shown value | Dashboard | Authenticated user workspace |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member user | Authentication pages | username or email, password, and optional 6-digit verification code | attiva | apps/web/pages/login.tsx:48 | signIn("credentials" |
| 2 | Authentication pages | Authentication and session API | NextAuth credentials sign-in request | chiama | apps/web/pages/api/v1/auth/[...nextauth].ts:61 | CredentialsProvider( |
| 3 | User | Authentication and session API | user password hash and email verification state | legge | apps/web/lib/api/verifyByCredentials.ts:32 | prisma.user.findFirst( |
| 4 | Authentication and session API | User | hashed 6-digit EmailVerificationCode record or verified timestamp | scrive | apps/web/lib/api/emailVerificationCode.ts:54 | prisma.emailVerificationCode.upsert( |
| 5 | Authentication and session API | SMTP mail server | 6-digit email verification code message | chiama | apps/web/lib/api/emailVerificationCode.ts:63 | sendVerificationRequest( |
| 6 | Authentication and session API | Dashboard | JWT session cookie granting access to workspace | trasferisce | apps/web/pages/api/v1/auth/[...nextauth].ts:297 | async jwt( |

### OAuth and OIDC single sign-on

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Member user, Authentication pages, Authentication and session API, OAuth and OIDC identity providers, User, Dashboard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Authentication pages | SSO provider sign-in button |
| rotta | Authentication and session API | GET /api/v1/auth/callback/<provider> |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | User and Account records created or linked |
| shown value | Dashboard | Authenticated workspace |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member user | Authentication pages | SSO provider button selection | attiva | apps/web/pages/login.tsx:82 | signIn(method, {}) |
| 2 | Authentication pages | Authentication and session API | provider sign-in initiation | chiama | apps/web/pages/api/v1/auth/[...nextauth].ts:149 | for (const entry of authProviders) |
| 3 | Authentication and session API | OAuth and OIDC identity providers | OAuth/OIDC authorization redirect | chiama | apps/web/lib/api/authProviders.ts:90 | factory({ |
| 4 | OAuth and OIDC identity providers | Authentication and session API | authorization callback code and identity claims | chiama | apps/web/pages/api/v1/auth/[...nextauth].ts:184 | async signIn( |
| 5 | Authentication and session API | User | linked OAuth Account and created or updated User record | scrive | apps/web/pages/api/v1/auth/[...nextauth].ts:50 | adapter.linkAccount = |
| 6 | Authentication and session API | Dashboard | authenticated session cookie | trasferisce | apps/web/pages/api/v1/auth/[...nextauth].ts:408 | async session( |

### Mobile native Apple and Google sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Member user, Mobile authentication and subscription screens, Sign in with Apple, Google OAuth, Authentication and session API, User, Mobile secure credentials store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Mobile authentication and subscription screens | Apple or Google sign-in button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | Session AccessToken created in PostgreSQL |
| state change | Mobile secure credentials store | Bearer token persisted in device SecureStore |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member user | Mobile authentication and subscription screens | tap on Sign in with Apple or Sign in with Google | attiva | apps/mobile/store/auth.ts:463 | AppleAuthentication.signInAsync |
| 2 | Mobile authentication and subscription screens | Sign in with Apple | native Apple credential request | chiama | apps/mobile/store/auth.ts:463 | AppleAuthentication.signInAsync |
| 3 | Mobile authentication and subscription screens | Google OAuth | native Google Sign-In request | chiama | apps/mobile/store/auth.ts:535 | GoogleSignin.signIn() |
| 4 | Mobile authentication and subscription screens | Authentication and session API | Apple or Google identityToken POST to /api/v1/auth/mobile/* | chiama | apps/mobile/store/auth.ts:490 | /api/v1/auth/mobile/apple |
| 5 | Authentication and session API | Sign in with Apple | JWKS public key fetch to verify Apple ID token | chiama | apps/web/lib/api/apple.ts:7 | createRemoteJWKSet |
| 6 | Authentication and session API | Google OAuth | JWKS public key fetch to verify Google ID token | chiama | apps/web/lib/api/google.ts:4 | createRemoteJWKSet |
| 7 | Authentication and session API | User | linked OAuth account and bearer session AccessToken | scrive | apps/web/lib/api/controllers/session/createSession.ts:46 | prisma.accessToken.create( |
| 8 | Mobile authentication and subscription screens | Mobile secure credentials store | returned bearer session TOKEN and INSTANCE URL | scrive | apps/mobile/store/auth.ts:507 | setItemAsync("TOKEN" |

### Password reset by email

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Member user, Authentication pages, Authentication and session API, User, SMTP mail server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Authentication pages | Forgot-password and reset-password forms |

**Effects**

| kind | node | what |
| --- | --- | --- |
| side effect | SMTP mail server | Password reset email delivered |
| state change | User | User password updated and prior sessions invalidated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member user | Authentication pages | email address on /forgot and new password on /auth/reset-password | attiva | apps/web/pages/forgot.tsx:25 | /api/v1/auth/forgot-password |
| 2 | Authentication pages | Authentication and session API | POST /api/v1/auth/forgot-password and POST /api/v1/auth/reset-password | chiama | apps/web/pages/auth/reset-password.tsx:41 | /api/v1/auth/reset-password |
| 3 | User | Authentication and session API | matching user account and PasswordResetToken lookup | legge | apps/web/pages/api/v1/auth/reset-password.ts:35 | prisma.passwordResetToken.findFirst( |
| 4 | Authentication and session API | SMTP mail server | password reset link email | chiama | apps/web/lib/api/sendPasswordResetRequest.ts:32 | transporter.sendMail( |
| 5 | Authentication and session API | User | updated bcrypt password hash, incremented sessionVersion, and consumed token | scrive | apps/web/pages/api/v1/auth/reset-password.ts:67 | prisma.user.update( |

### Link creation and background preservation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | Member user, Links and Search, Shared query hooks, Links, collections and tags API, Link, Link preservation loop, Target websites and RSS feeds, Archive file store, AWS S3, Internet Archive |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Links and Search | Create link modal/form |
| orario | Link preservation loop | Polling loop every ARCHIVE_SCRIPT_INTERVAL seconds (default 10s) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Archive file store | Preserved archive files written to local disk or S3 |
| state change | Link | Link updated with archive paths and extracted text |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member user | Links and Search | new bookmark URL, title, collection, and tags | attiva | apps/web/components/ModalContent/NewLinkModal.tsx:98 | addLink.mutateAsync(link) |
| 2 | Links and Search | Shared query hooks | create link mutation | chiama | apps/web/components/ModalContent/NewLinkModal.tsx:37 | useAddLink( |
| 3 | Shared query hooks | Links, collections and tags API | POST /api/v1/links | chiama | apps/web/pages/api/v1/links/index.ts:11 | export default async function links |
| 4 | Links, collections and tags API | Link | new unpreserved Link record | scrive | apps/web/lib/api/controllers/links/postLink.ts:107 | prisma.link.create( |
| 5 | Link | Link preservation loop | batch of unpreserved links claimed fairly across users | legge | apps/worker/workers/linkProcessing.ts:94 | getLinkBatchFairly( |
| 6 | Link preservation loop | Target websites and RSS feeds | SSRF-checked Playwright Chromium navigation and monolith asset fetch | chiama | apps/worker/lib/archiveHandler.ts:133 | page.goto(link.url |
| 7 | Link preservation loop | Archive file store | preserved screenshot JPEG, PDF, readability JSON, preview, and monolith HTML | scrive | apps/worker/lib/preservationScheme/handleMonolith.ts:114 | await createFile( |
| 8 | Archive file store | AWS S3 | PutObject upload when S3-compatible storage is configured | scrive | packages/filesystem/createFile.ts:43 | PutObjectCommand |
| 9 | Link preservation loop | Internet Archive | optional Wayback Machine snapshot request | chiama | apps/worker/lib/preservationScheme/sendToWayback.ts:14 | https://web.archive.org/save/ |
| 10 | Link preservation loop | Link | artifact file paths, extracted textContent, and lastPreserved timestamp | scrive | apps/worker/lib/archiveHandler.ts:260 | prisma.link.update( |

### Preserved archive viewing and highlighting

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Member user, Preserved archive viewer, Archives and media API, Links, collections and tags API, Archive file store, AWS S3, Link |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Preserved archive viewer | Archive format switcher and highlight toolbar |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Preserved archive viewer | Preserved page rendered |
| state change | Link | Highlight saved in PostgreSQL |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member user | Preserved archive viewer | open preserved format and highlight text passage | attiva | apps/web/pages/preserved/[id].tsx:4 | export default function Index |
| 2 | Preserved archive viewer | Archives and media API | GET /api/v1/archives/[linkId] and GET /api/v1/preserved/token | chiama | apps/web/components/Preservation/PreservationContent.tsx:125 | /api/v1/preserved/token |
| 3 | AWS S3 | Archive file store | archived file stream from S3 bucket when configured | legge | packages/filesystem/readFile.ts:50 | (s3Client as S3).send( |
| 4 | Archive file store | Archives and media API | preserved HTML, PDF, screenshot, or readability JSON | legge | apps/web/pages/api/v1/archives/[linkId].ts:124 | await readFile(filePath) |
| 5 | Archives and media API | Preserved archive viewer | preserved file response or signed user-content URL | trasferisce | apps/web/pages/api/v1/preserved/view.ts:143 | await readFile(token.filePath) |
| 6 | Preserved archive viewer | Links, collections and tags API | POST /api/v1/highlights or DELETE /api/v1/highlights/[id] | chiama | packages/router/highlights.tsx:54 | "/api/v1/highlights" |
| 7 | Links, collections and tags API | Link | saved Highlight offset, color, text, and comment | scrive | apps/web/lib/api/controllers/highlights/postOrUpdateHighlight.ts:43 | prisma.highlight.update( |

### Full-text search indexing and querying

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo, funzionale |
| nodes | Member user, Links and Search, Links, collections and tags API, Link, Search indexing loop, Search index, Meilisearch |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Search indexing loop | Periodic indexing loop |
| controllo dell'interfaccia | Links and Search | Search bar query |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Meilisearch | Links indexed for full-text search |
| shown value | Links and Search | Search results displayed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Link | Search indexing loop | batch of links needing indexing or re-indexing | legge | apps/worker/workers/linkIndexing.ts:109 | getLinkBatch( |
| 2 | Search indexing loop | Search index | chunked link documents with textContent, tags, and collectionId | scrive | apps/worker/workers/linkIndexing.ts:198 | addDocuments(chunk) |
| 3 | Search index | Meilisearch | HTTP index update to links index | scrive | packages/lib/meilisearchClient.ts:6 | new MeiliSearch( |
| 4 | Search indexing loop | Link | updated indexVersion marker | scrive | apps/worker/workers/linkIndexing.ts:219 | prisma.link.updateMany( |
| 5 | Member user | Links and Search | search query and filters | attiva | apps/web/pages/search.tsx:34 | useLinks( |
| 6 | Links and Search | Links, collections and tags API | GET /api/v1/search | chiama | packages/router/links.tsx:85 | "/api/v1/search?cursor=" |
| 7 | Meilisearch | Links, collections and tags API | ranked full-text search hits filtered by accessible collections | legge | apps/web/lib/api/controllers/search/searchLinks.ts:84 | meiliClient.index("links").search( |
| 8 | Links, collections and tags API | Links and Search | paginated matching links | trasferisce | apps/web/pages/api/v1/search/index.ts:35 | res.status(statusCode).json(data) |

### Browser extension quick capture and omnibox search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Member user, Extension popup and options, Extension background worker, Extension browser storage, Links, collections and tags API, Archives and media API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Extension popup and options | Popup bookmark form |
| controllo dell'interfaccia | Extension background worker | Context menu or omnibox keyword lw |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Links, collections and tags API | Current webpage saved to Linkwarden |
| state change | Extension browser storage | Instance settings persisted in browser storage |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member user | Extension popup and options | bookmark form save or options configuration | attiva | apps/extension/src/@/components/BookmarkForm.tsx:93 | await postLink( |
| 2 | Extension popup and options | Extension browser storage | saved baseUrl, apiKey, and defaultCollection | scrive | apps/extension/src/@/components/OptionsForm.tsx:198 | await saveConfig( |
| 3 | Extension browser storage | Extension background worker | stored instance URL and bearer API token | legge | apps/extension/src/@/lib/config.ts:13 | export async function getConfig |
| 4 | Member user | Extension background worker | context-menu save click or lw omnibox query | attiva | apps/extension/src/pages/Background/index.ts:197 | contextMenus.onClicked |
| 5 | Extension popup and options | Links, collections and tags API | POST /api/v1/links with the bookmark form values | chiama | apps/extension/src/@/lib/actions/links.ts:13 | /api/v1/links |
| 6 | Extension popup and options | Links, collections and tags API | GET /api/v1/search duplicate-link check | chiama | apps/extension/src/@/lib/actions/links.ts:125 | /api/v1/search?sort=0 |
| 7 | Extension popup and options | Archives and media API | optional client-side tab screenshot upload to POST /api/v1/archives/[linkId] | chiama | apps/extension/src/@/lib/actions/links.ts:27 | /api/v1/archives/ |
| 8 | Extension background worker | Links, collections and tags API | POST /api/v1/links for context-menu saves | chiama | apps/extension/src/pages/Background/index.ts:226 | await postLinkFetch( |

### Mobile offline cache synchronization

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico, dati |
| nodes | Member user, Mobile workspace and reader screens, Mobile secure credentials store, Shared query hooks, Links, collections and tags API, Archives and media API, Mobile offline cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Mobile workspace and reader screens | App foreground/network online sync or user navigation |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Mobile offline cache | Queries and preserved archives cached locally for offline reading |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member user | Mobile workspace and reader screens | browse bookmarks, trigger offline sync, or share URL via OS share sheet | attiva | apps/mobile/app/_layout.tsx:38 | useShareIntent() |
| 2 | Mobile secure credentials store | Mobile workspace and reader screens | bearer session TOKEN and INSTANCE URL | legge | apps/mobile/store/auth.ts:205 | getItemAsync("TOKEN") |
| 3 | Mobile workspace and reader screens | Shared query hooks | links, collections, and tags queries | chiama | apps/mobile/app/(tabs)/links/index.tsx:12 | useLinks( |
| 4 | Shared query hooks | Links, collections and tags API | authenticated REST API requests | chiama | packages/router/links.tsx:474 | "/api/v1/links" |
| 5 | Archives and media API | Mobile offline cache | downloaded preserved PDF, image, readable JSON, and webpage files | legge | apps/mobile/lib/cache.ts:317 | /api/v1/archives/ |
| 6 | Mobile workspace and reader screens | Mobile offline cache | persisted TanStack Query JSON state in SQLite react-query.db | scrive | apps/mobile/lib/queryPersister.ts:22 | openDatabaseAsync(DATABASE_NAME) |

### Public collection and RSS sharing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Public visitor, Public shared pages, Links, collections and tags API, Archives and media API, Collection, Link, Google Favicon service, DuckDuckGo Icons |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Public shared pages | GET /public/collections/[id] or /public/collections/[id]/rss |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Public shared pages | Public collection links or RSS XML feed served |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Public visitor | Public shared pages | open public collection URL, public link URL, or collection RSS feed | attiva | apps/web/pages/public/collections/[id]/index.tsx:35 | export default function PublicCollections |
| 2 | Public shared pages | Links, collections and tags API | GET /api/v1/public/collections/[id], links, and tags | chiama | apps/web/lib/client/getPublicCollectionData.ts:2 | /api/v1/public/collections/ |
| 3 | Collection | Links, collections and tags API | public collection metadata (isPublic: true) | legge | apps/web/lib/api/controllers/public/collections/getPublicCollection.ts:4 | prisma.collection.findFirst( |
| 4 | Link | Links, collections and tags API | links belonging to the public collection | legge | apps/web/lib/api/controllers/search/searchLinks.ts:209 | prisma.link.findMany( |
| 5 | Public shared pages | Links, collections and tags API | GET /api/v1/public/links/[id] for the public link page | chiama | apps/web/pages/public/links/[id].tsx:16 | useGetLink( |
| 6 | Link | Links, collections and tags API | single public link record | legge | apps/web/lib/api/controllers/public/links/linkId/getLinkById.ts:10 | prisma.link.findFirst( |
| 7 | Collection | Public shared pages | public collection with its 20 newest links for the RSS feed | legge | apps/web/pages/public/collections/[id]/rss.tsx:22 | prisma.collection.findUnique( |
| 8 | Public shared pages | Archives and media API | GET /api/v1/getFavicon for bookmark origin icon | chiama | apps/web/components/LinkViews/LinkComponents/LinkIcon.tsx:32 | /api/v1/getFavicon |
| 9 | Archives and media API | Google Favicon service | primary favicon fetch | chiama | apps/web/pages/api/v1/getFavicon/index.ts:64 | t2.gstatic.com/faviconV2 |
| 10 | Archives and media API | DuckDuckGo Icons | fallback favicon fetch | chiama | apps/web/pages/api/v1/getFavicon/index.ts:67 | icons.duckduckgo.com |

### AI auto-tagging of preserved links

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | AI auto-tagging loop, Link, Tag, Openai, Azure Openai, Anthropic, Ollama, OpenRouter, Perplexity |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | AI auto-tagging loop | Polling loop when any AI provider env var is configured |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Tag | AI-generated tags attached to link |
| state change | Link | Link marked aiTagged |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Link | AI auto-tagging loop | preserved link textContent and metaDescription pending AI tagging | legge | apps/worker/workers/autoTagPreservedLinks.ts:25 | getLinkBatchFairly( |
| 2 | Tag | AI auto-tagging loop | user's existing top tags when AiTaggingMethod is EXISTING | legge | apps/worker/lib/autoTagLink.ts:88 | prisma.tag.findMany( |
| 3 | AI auto-tagging loop | Openai | prompt with link excerpt via OpenAI or OpenAI-compatible API | chiama | apps/worker/lib/autoTagLink.ts:35 | createOpenAICompatible( |
| 4 | AI auto-tagging loop | Azure Openai | prompt when Azure OpenAI is configured | chiama | apps/worker/lib/autoTagLink.ts:44 | azure(process.env.AZURE_MODEL) |
| 5 | AI auto-tagging loop | Anthropic | prompt when Anthropic is configured | chiama | apps/worker/lib/autoTagLink.ts:46 | anthropic(process.env.ANTHROPIC_MODEL) |
| 6 | AI auto-tagging loop | Ollama | prompt when local Ollama endpoint is configured | chiama | apps/worker/lib/autoTagLink.ts:48 | createOllama( |
| 7 | AI auto-tagging loop | OpenRouter | prompt when OpenRouter is configured | chiama | apps/worker/lib/autoTagLink.ts:58 | createOpenRouter( |
| 8 | AI auto-tagging loop | Perplexity | prompt when Perplexity is configured | chiama | apps/worker/lib/autoTagLink.ts:65 | perplexity( |
| 9 | AI auto-tagging loop | Tag | upserted AI-generated tags connected to the link | scrive | apps/worker/lib/autoTagLink.ts:159 | connectOrCreate: tags.map( |
| 10 | AI auto-tagging loop | Link | aiTagged: true flag on processed link | scrive | apps/worker/workers/autoTagPreservedLinks.ts:56 | prisma.link |

### Scheduled RSS feed polling

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | RSS polling loop, RssSubscription, Target websites and RSS feeds, Shared utilities and mail/RSS helpers, Link |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | RSS polling loop | Scheduled polling every NEXT_PUBLIC_RSS_POLLING_INTERVAL_MINUTES (default 60m) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Link | New links inserted for downstream preservation |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | RssSubscription | RSS polling loop | active RSS feed subscriptions across eligible users | legge | apps/worker/workers/rssPolling.ts:19 | prisma.rssSubscription.findMany( |
| 2 | RSS polling loop | Target websites and RSS feeds | SSRF-checked HTTP fetch of remote RSS XML feed | chiama | apps/worker/workers/rssPolling.ts:57 | await safeFetch(rssSubscription.url, |
| 3 | RSS polling loop | Shared utilities and mail/RSS helpers | parsed feed items passed to rssHandler | chiama | apps/worker/workers/rssPolling.ts:62 | await rssHandler( |
| 4 | Shared utilities and mail/RSS helpers | Link | new Link records created for unseen feed entries | scrive | packages/lib/rssHandler.ts:102 | prisma.link.create( |

### Stripe subscription checkout and webhook sync

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale, operativo |
| nodes | Member user, Account and Settings, Billing and store webhooks API, Stripe, Subscription |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account and Settings | Subscribe button on /subscribe |
| rotta | Billing and store webhooks API | POST /api/v1/webhooks/stripe (and legacy /api/v1/webhook) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Subscription | Active Stripe subscription synchronized in PostgreSQL |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member user | Account and Settings | monthly or yearly plan selection on /subscribe | attiva | apps/web/pages/subscribe.tsx:63 | /api/v1/payment?plan= |
| 2 | Account and Settings | Billing and store webhooks API | GET /api/v1/payment?plan=<plan> | chiama | apps/web/pages/api/v1/payment/index.ts:36 | paymentCheckout( |
| 3 | Billing and store webhooks API | Stripe | Stripe Checkout session creation | chiama | apps/web/lib/api/paymentCheckout.ts:65 | stripe.checkout.sessions.create( |
| 4 | Stripe | Billing and store webhooks API | signed subscription lifecycle webhook to /api/v1/webhooks/stripe | chiama | apps/web/pages/api/v1/webhooks/stripe.ts:85 | stripe.webhooks.constructEvent( |
| 5 | Billing and store webhooks API | Subscription | upserted Stripe subscription status, seats, and period dates | scrive | apps/web/lib/api/billing/handleStripeSubscription.ts:74 | prisma.subscription |

### Mobile App Store and Google Play subscription sync

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale, operativo |
| nodes | Member user, Mobile authentication and subscription screens, Billing and store webhooks API, App Store, Google Play Billing, Subscription |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Mobile authentication and subscription screens | Purchase or Restore button |
| rotta | Billing and store webhooks API | POST /api/v1/webhooks/app-store and POST /api/v1/webhooks/google-play |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Subscription | Store subscription synced in PostgreSQL |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member user | Mobile authentication and subscription screens | in-app subscription purchase or restore on iOS/Android | attiva | apps/mobile/app/subscribe.tsx:451 | await requestPurchase( |
| 2 | Mobile authentication and subscription screens | Billing and store webhooks API | POST /api/v1/billing/verify-store-purchase with transactionId or purchaseToken | chiama | apps/mobile/lib/iap.ts:184 | /api/v1/billing/verify-store-purchase |
| 3 | App Store | Billing and store webhooks API | App Store Server Notifications V2 webhook to /api/v1/webhooks/app-store | chiama | apps/web/pages/api/v1/webhooks/app-store.ts:35 | export default async function appStoreWebhook |
| 4 | Google Play Billing | Billing and store webhooks API | Cloud Pub/Sub push webhook to /api/v1/webhooks/google-play | chiama | apps/web/pages/api/v1/webhooks/google-play.ts:38 | export default async function googlePlayWebhook |
| 5 | Billing and store webhooks API | App Store | authoritative subscription status query via App Store Server API | chiama | apps/web/lib/api/billing/appStore.ts:65 | getAllSubscriptionStatuses( |
| 6 | Billing and store webhooks API | Google Play Billing | subscription verification and acknowledgement via Android Publisher v3 | chiama | apps/web/lib/api/billing/googlePlay.ts:165 | getClient().request( |
| 7 | Billing and store webhooks API | Subscription | upserted APPLE or GOOGLE subscription entitlement | scrive | apps/web/lib/api/billing/syncStoreSubscription.ts:90 | prisma.subscription.upsert( |

### Bookmark import and data export

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Member user, Account and Settings, Users, migration and admin API, Collection, Link, Tag |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account and Settings | Import and Export controls on /settings/account |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Link | Imported bookmarks persisted |
| returned value | Account and Settings | Exported JSON archive downloaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member user | Account and Settings | upload HTML/JSON/CSV bookmark archive or click export | attiva | apps/web/pages/settings/account.tsx:319 | /api/v1/migration |
| 2 | Account and Settings | Users, migration and admin API | POST /api/v1/migration (import) or GET /api/v1/migration (export) | chiama | apps/web/lib/client/importBookmarks.ts:58 | "/api/v1/migration" |
| 3 | Users, migration and admin API | Collection | imported bookmark folders as Collection records | scrive | apps/web/lib/api/controllers/migration/importFromHTMLFile.ts:194 | prisma.collection.create( |
| 4 | Users, migration and admin API | Link | imported bookmarks queued for preservation | scrive | apps/web/lib/api/controllers/migration/importFromHTMLFile.ts:244 | prisma.link.create( |
| 5 | Users, migration and admin API | Tag | imported bookmark tags | scrive | apps/web/lib/api/controllers/migration/importFromHTMLFile.ts:255 | connectOrCreate: tags.map( |
| 6 | Link | Users, migration and admin API | user's collections, links, and tags read for JSON backup export | legge | apps/web/lib/api/controllers/migration/exportData.ts:4 | prisma.user.findUnique( |
| 7 | Users, migration and admin API | Account and Settings | exported JSON backup download | trasferisce | apps/web/lib/api/controllers/migration/exportData.ts:3 | exportData |

### Usage analytics telemetry and opt-out

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | tecnico |
| nodes | Member user, Web application, Mobile workspace and reader screens, Users, migration and admin API, User, PostHog |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Web application | Page load or API action on a PostHog-enabled Cloud instance |

**Effects**

| kind | node | what |
| --- | --- | --- |
| side effect | PostHog | Usage event recorded only when configured and user opted in |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member user | Web application | page navigation or analytics consent toggle | attiva | apps/web/lib/client/analytics.ts:12 | sanitizePath |
| 2 | User | Users, migration and admin API | shareUsageAnalytics consent preference | legge | apps/web/lib/api/captureEvent.ts:39 | user.shareUsageAnalytics |
| 3 | Users, migration and admin API | PostHog | sanitized server-side usage events via posthog-node | chiama | apps/web/lib/api/captureEvent.ts:41 | posthog.capture( |
| 4 | Web application | PostHog | sanitized pageview events via posthog-js when configured | chiama | apps/web/lib/client/analytics.ts:125 | posthog.capture("$pageview") |
| 5 | Mobile workspace and reader screens | PostHog | in-memory anonymous screen and error events via posthog-react-native | chiama | apps/mobile/lib/analytics.ts:8 | new PostHog(key |

### Subscription team invitation email

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Member user, Account and Settings, Authentication and session API, User, SMTP mail server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account and Settings | Invite member action in billing settings |

**Effects**

| kind | node | what |
| --- | --- | --- |
| side effect | SMTP mail server | Invitation link emailed to team member |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member user | Account and Settings | invitee email address on /settings/billing | attiva | apps/web/pages/settings/billing.tsx:274 | signIn("invite" |
| 2 | Account and Settings | Authentication and session API | NextAuth invite EmailProvider trigger | chiama | apps/web/pages/api/v1/auth/[...nextauth].ts:96 | EmailProvider( |
| 3 | User | Authentication and session API | parent subscription owner email and rate-limit check | legge | apps/web/pages/api/v1/auth/[...nextauth].ts:103 | prisma.user.findFirst( |
| 4 | Authentication and session API | SMTP mail server | team invitation sign-in email | chiama | apps/web/lib/api/sendInvitationRequest.ts:31 | transporter.sendMail( |

### Admin user administration and preservation purge

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Admin console, Users, migration and admin API, User, Link, Archive file store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin console | Admin user management and background-jobs purge actions |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | Users provisioned or deleted |
| state change | Archive file store | Purged archives deleted from storage |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin console | create/delete user or purge preserved archives | attiva | apps/web/pages/admin/background-jobs.tsx:49 | deletePreservations.mutateAsync |
| 2 | Admin console | Users, migration and admin API | GET/POST/DELETE /api/v1/users, GET /api/v1/worker, DELETE /api/v1/worker/preservation | chiama | packages/router/worker.tsx:28 | "/api/v1/worker/preservation" |
| 3 | Users, migration and admin API | User | created or deleted user accounts | scrive | apps/web/lib/api/controllers/users/postUser.ts:91 | prisma.user.create( |
| 4 | Link | Users, migration and admin API | pending, completed, and failed preservation job counts | legge | apps/web/lib/api/controllers/worker/getWorkerStats.ts:6 | prisma.link.count( |
| 5 | Users, migration and admin API | Archive file store | removal of stored archive files during purge | scrive | apps/web/pages/api/v1/worker/preservation.tsx:49 | await removeFiles( |
| 6 | Users, migration and admin API | Link | cleared archive path columns on purged links | scrive | apps/web/pages/api/v1/worker/preservation.tsx:50 | prisma.link.update( |

### Container startup, migrations and CI test pipeline

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, tecnico |
| nodes | Developer, Repository automation, Github Actions, Container and workspace runtime, Docker Hub, GitHub Container Registry, Expo.dev, Primary database, Web application, Background worker |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Repository automation | Push, pull request, release tag, or workflow_dispatch |
| avvio di un processo | Container and workspace runtime | Container CMD startup |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Primary database | Pending Prisma migrations applied |
| state change | GitHub Container Registry | Release images published |
| state change | Web application | Web server listening on port 3000 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Repository automation | git push, pull request, tag, or manual release dispatch | attiva | .github/workflows/ci.yml:4 | push: |
| 2 | Repository automation | Github Actions | CI build, Vitest unit/integration, Playwright E2E, container, extension, and mobile release jobs | chiama | .github/workflows/ci.yml:24 | uses: ./.github/workflows/build.yml |
| 3 | Docker Hub | Container and workspace runtime | rust, node, postgres, and meilisearch base images | legge | Dockerfile:11 | FROM node:22.23.4-bookworm-slim |
| 4 | Repository automation | GitHub Container Registry | multi-arch container image push to ghcr.io/linkwarden/linkwarden | scrive | .github/workflows/release-container.yml:55 | docker/build-push-action |
| 5 | Repository automation | Expo.dev | EAS store submission of the iOS and Android builds made locally in CI | chiama | .github/workflows/mobile-release.yml:86 | eas submit |
| 6 | Container and workspace runtime | Primary database | prisma migrate deploy on container startup | scrive | Dockerfile:99 | prisma migrate deploy |
| 7 | Container and workspace runtime | Web application | concurrently launch of next start on port 3000 | attiva | Dockerfile:99 | exec next start |
| 8 | Container and workspace runtime | Background worker | concurrently launch of tsx worker.ts | attiva | Dockerfile:99 | exec tsx worker.ts |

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
| npm-package | apps/web | apps/web/package.json |
| npm-package | apps/worker | apps/worker/package.json |
| npm-package | apps/extension | apps/extension/package.json |
| npm-package | apps/mobile | apps/mobile/package.json |
| npm-package | packages/filesystem | packages/filesystem/package.json |
| npm-package | packages/lib | packages/lib/package.json |
| npm-package | packages/prisma | packages/prisma/package.json |
| npm-package | packages/router | packages/router/package.json |
| npm-package | packages/types | packages/types/package.json |
| xcode-target | apps/extension/safari/Linkwarden | apps/extension/safari/Linkwarden/Linkwarden.xcodeproj/project.pbxproj |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | start | build | test | runnable | description | lint |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| linkwarden | workspace | . | yarn | package.json | yarn.lock | typescript, javascript, yaml, dockerfile | `[{"tool": "yarn", "version": "4.12.0", "declared_in": "package.json:3"}, {"tool": "node", "version": "22.23.4", "declared_in": "Dockerfile:11"}, {"tool": "rust", "version": "1.96", "declared_in": "Dockerfile:4"}, {"tool": "node", "version": "20", "declared_in": ".github/actions/setup/action.yml:15"}]` | yarn, vitest, concurrently, dotenv-cli, patch-package, docker, docker-compose, github-actions, crowdin | `{"command": "concurrently \"dotenv -- yarn workspace @linkwarden/web dev\" \"dotenv -- yarn workspace @linkwarden/worker dev\"", "declared_in": "package.json:17", "port": 3000}` | `{"command": "dotenv -- yarn workspace @linkwarden/web build", "declared_in": "package.json:12"}` | `{"command": "vitest", "declared_in": "package.json:25"}` | no | Yarn workspace root of Linkwarden with the scripts that start, build and test the web app, the worker and the database package. |  |
| @linkwarden/web | web | apps/web | yarn | apps/web/package.json | yarn.lock | typescript, tsx, javascript, css, html | `[{"tool": "typescript", "version": "^5.8.3", "declared_in": "apps/web/package.json:116"}]` | nextjs, react, next-auth, tailwindcss, daisyui, radix-ui, headlessui, tanstack-query, zustand, zod, playwright, vitest, stripe, posthog, nodemailer, next-i18next, sharp, jimp, formidable, bcrypt, google-auth-library, apple-app-store-server-library, eslint, prettier | `{"command": "next dev", "declared_in": "apps/web/package.json:10", "port": 3000}` | `{"command": "next build", "declared_in": "apps/web/package.json:12"}` | `{"command": "playwright test e2e", "declared_in": "apps/web/package.json:14"}` | yes | Next.js web app and REST API of Linkwarden, the self-hosted collaborative bookmark manager. | `{"command": "next lint", "declared_in": "apps/web/package.json:13"}` |
| @linkwarden/worker | worker | apps/worker | yarn | apps/worker/package.json | yarn.lock | typescript, html | `[{"tool": "typescript", "version": "^5.8.3", "declared_in": "apps/worker/package.json:41"}]` | tsx, playwright, vitest, vercel-ai-sdk, openai, anthropic, azure-openai, ollama, openrouter, perplexity, meilisearch, mozilla-readability, jsdom, dompurify, handlebars, rss-parser, axios, zod, monolith | `{"command": "tsx watch index.ts", "declared_in": "apps/worker/package.json:8", "port": null}` |  |  | yes | Background worker that archives links with Playwright and monolith, indexes them in Meilisearch, polls RSS feeds and auto-tags links with AI. |  |
| @linkwarden/extension | web | apps/extension | yarn | apps/extension/package.json | yarn.lock | typescript, tsx, javascript, css, html | `[{"tool": "typescript", "version": "^5.8.3", "declared_in": "apps/extension/package.json:61"}]` | vite, react, tailwindcss, radix-ui, tanstack-query, react-hook-form, zod, axios, webextension-polyfill, web-ext, playwright, vitest, eslint | `{"command": "vite build --watch", "declared_in": "apps/extension/package.json:10", "port": null}` | `{"command": "tsc && vite build", "declared_in": "apps/extension/package.json:11"}` | `{"command": "yarn build && playwright test", "declared_in": "apps/extension/package.json:16"}` | yes | Vite and React browser extension that saves the current page to a Linkwarden server. | `{"command": "eslint . --ext ts,tsx --report-unused-disable-directives --max-warnings 0", "declared_in": "apps/extension/package.json:13"}` |
| @linkwarden/mobile | android | apps/mobile | yarn | apps/mobile/package.json | yarn.lock | typescript, tsx, javascript, css, yaml | `[{"tool": "typescript", "version": "~5.9.2", "declared_in": "apps/mobile/package.json:104"}, {"tool": "eas-cli", "version": ">= 16.20.1", "declared_in": "apps/mobile/eas.json:3"}, {"tool": "java", "version": "17", "declared_in": ".github/workflows/mobile-release.yml:113"}]` | expo, expo-router, react-native, react, nativewind, tailwindcss, tanstack-query, zustand, expo-sqlite, expo-secure-store, expo-iap, expo-share-intent, expo-apple-authentication, google-signin, posthog, jest, vitest, maestro | `{"command": "expo start", "declared_in": "apps/mobile/package.json:6", "port": 8081}` | `{"command": "eas build -p android", "declared_in": "apps/mobile/package.json:10"}` | `{"command": "jest --watchAll", "declared_in": "apps/mobile/package.json:13"}` | yes | Expo React Native mobile app of Linkwarden for Android and iOS. | `{"command": "expo lint", "declared_in": "apps/mobile/package.json:15"}` |
| @linkwarden/filesystem | library | packages/filesystem | yarn | packages/filesystem/package.json | yarn.lock | typescript |  | aws-sdk-s3, nodejs-fs, vitest |  |  |  | no | File storage on the local disk or S3 used by the web app, the worker and the shared library. |  |
| @linkwarden/lib | library | packages/lib | yarn | packages/lib/package.json | yarn.lock | typescript |  | meilisearch, nodemailer, rss-parser, jimp, zod, vitest |  |  |  | no | Shared utilities: search indexing, RSS, email, SSRF checks, image handling and text helpers. |  |
| @linkwarden/prisma | library | packages/prisma | yarn | packages/prisma/package.json | yarn.lock | typescript, javascript, prisma, sql | `[{"tool": "typescript", "version": "^5.8.3", "declared_in": "packages/prisma/package.json:19"}]` | prisma, postgresql | `{"command": "prisma studio", "declared_in": "packages/prisma/package.json:14", "port": null}` | `{"command": "prisma generate", "declared_in": "packages/prisma/package.json:11"}` |  | no | Prisma schema, migrations, seed and the generated PostgreSQL client shared by the apps. |  |
| @linkwarden/router | library | packages/router | yarn | packages/router/package.json | yarn.lock | typescript, tsx |  | tanstack-query, react, next-auth, next-i18next, react-hot-toast, vitest |  |  |  | no | Shared TanStack Query hooks for the Linkwarden API used by the web and mobile apps. |  |
| @linkwarden/types | library | packages/types | yarn | packages/types/package.json | yarn.lock | typescript |  | prisma, stripe |  |  |  | no | Shared TypeScript types of Linkwarden's data and API. |  |
| Linkwarden for Safari | desktop | apps/extension/safari/Linkwarden | xcodebuild | apps/extension/safari/Linkwarden/Linkwarden.xcodeproj/project.pbxproj |  | swift, html, css, javascript |  | xcode, safari-web-extension, appkit |  | `{"command": "xcodebuild archive -project apps/extension/safari/Linkwarden/Linkwarden.xcodeproj -scheme Linkwarden -configuration Release", "declared_in": ".github/workflows/extension-build.yml:260"}` |  | yes | macOS container app that installs and enables the Linkwarden Safari web extension. |  |
| Linkwarden Extension | plugin | apps/extension/safari/Linkwarden | xcodebuild | apps/extension/safari/Linkwarden/Linkwarden.xcodeproj/project.pbxproj |  | swift |  | xcode, safari-web-extension |  | `{"command": "xcodebuild archive -project apps/extension/safari/Linkwarden/Linkwarden.xcodeproj -scheme Linkwarden -configuration Release", "declared_in": ".github/workflows/extension-build.yml:260"}` |  | no | Safari web extension target that bundles the browser extension for Safari on macOS. |  |

## 7. Edges between modules

| kind | from | to | declared_in |
| --- | --- | --- | --- |
| workspace_dependency | @linkwarden/web | @linkwarden/filesystem | apps/web/package.json:27 |
| workspace_dependency | @linkwarden/web | @linkwarden/lib | apps/web/package.json:28 |
| workspace_dependency | @linkwarden/web | @linkwarden/prisma | apps/web/package.json:29 |
| workspace_dependency | @linkwarden/web | @linkwarden/router | apps/web/package.json:30 |
| workspace_dependency | @linkwarden/web | @linkwarden/types | apps/web/package.json:31 |
| workspace_dependency | @linkwarden/worker | @linkwarden/filesystem | apps/worker/package.json:16 |
| workspace_dependency | @linkwarden/worker | @linkwarden/lib | apps/worker/package.json:17 |
| workspace_dependency | @linkwarden/worker | @linkwarden/prisma | apps/worker/package.json:18 |
| workspace_dependency | @linkwarden/worker | @linkwarden/types | apps/worker/package.json:19 |
| workspace_dependency | @linkwarden/mobile | @linkwarden/lib | apps/mobile/package.json:29 |
| workspace_dependency | @linkwarden/mobile | @linkwarden/prisma | apps/mobile/package.json:30 |
| workspace_dependency | @linkwarden/mobile | @linkwarden/router | apps/mobile/package.json:32 |
| workspace_dependency | @linkwarden/mobile | @linkwarden/types | apps/mobile/package.json:33 |
| workspace_dependency | @linkwarden/lib | @linkwarden/filesystem | packages/lib/package.json:7 |
| workspace_dependency | @linkwarden/lib | @linkwarden/prisma | packages/lib/package.json:8 |
| workspace_dependency | @linkwarden/lib | @linkwarden/types | packages/lib/package.json:9 |
| workspace_dependency | @linkwarden/router | @linkwarden/lib | packages/router/package.json:7 |
| workspace_dependency | @linkwarden/router | @linkwarden/prisma | packages/router/package.json:8 |
| workspace_dependency | @linkwarden/router | @linkwarden/types | packages/router/package.json:9 |
| workspace_dependency | @linkwarden/types | @linkwarden/prisma | packages/types/package.json:7 |
| xcode_target_dependency | Linkwarden for Safari | Linkwarden Extension | apps/extension/safari/Linkwarden/Linkwarden.xcodeproj/project.pbxproj |
| http_api | @linkwarden/mobile | @linkwarden/web | apps/mobile/store/auth.ts:396 |
| http_api | @linkwarden/extension | @linkwarden/web | apps/extension/src/@/lib/actions/links.ts:13 |

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
| Postgres | database | docker-compose.yml:3, packages/prisma/schema.prisma:6 | postgresql | packages/prisma/index.ts::prisma |
| Meilisearch | database | docker-compose.yml:22, packages/lib/meilisearchClient.ts:6 | meilisearch | packages/lib/meilisearchClient.ts::meiliClient, apps/worker/workers/linkIndexing.ts::startIndexing, apps/web/lib/api/controllers/search/searchLinks.ts::searchLinks |
| AWS S3 | database | packages/filesystem/package.json:7, packages/filesystem/s3Client.ts:9 | aws.s3 | packages/filesystem/s3Client.ts::s3Client, packages/filesystem/createFile.ts::createFile, packages/filesystem/readFile.ts::readFile |
| SMTP mail server | servizio o API | packages/lib/package.json:13, packages/lib/transporter.ts:4 |  | packages/lib/transporter.ts, apps/web/lib/api/sendPasswordResetRequest.ts, apps/web/lib/api/sendInvitationRequest.ts, apps/web/lib/api/sendChangeEmailVerificationRequest.ts, apps/worker/workers/trialEndEmailWorker.ts::trialEndEmailWorker |
| Stripe | gateway | apps/web/package.json:89, apps/web/package.json:40, apps/web/lib/api/paymentCheckout.ts:65 | stripe | apps/web/lib/api/paymentCheckout.ts::paymentCheckout, apps/web/pages/api/v1/webhooks/stripe.ts::webhook, apps/web/lib/api/billing/handleStripeSubscription.ts::handleSubscription |
| App Store | servizio o API | apps/web/package.json:19, apps/web/lib/api/billing/appStore.ts:31 | app-store | apps/web/lib/api/billing/appStore.ts::getAppleSubscriptionState, apps/web/pages/api/v1/webhooks/app-store.ts::appStoreWebhook, apps/mobile/app/subscribe.tsx::SubscribeScreen |
| Google Play Billing | gateway | apps/web/package.json:55, apps/web/lib/api/billing/googlePlay.ts:5 |  | apps/web/lib/api/billing/googlePlay.ts::getGoogleSubscriptionState, apps/web/lib/api/billing/googlePlay.ts::acknowledgeGoogleSubscription, apps/web/pages/api/v1/webhooks/google-play.ts::googlePlayWebhook |
| PostHog | servizio o API | apps/web/package.json:72, apps/web/package.json:73, apps/mobile/package.json:71 | posthog | apps/web/lib/api/captureEvent.ts::captureEvent, apps/web/lib/client/analytics.ts, apps/mobile/lib/analytics.ts::startAnalytics |
| Sign in with Apple | autenticazione | apps/web/lib/api/apple.ts:6, apps/mobile/package.json:42 | apple.signin | apps/web/lib/api/apple.ts::verifyAppleIdentityToken, apps/web/pages/api/v1/auth/mobile/apple.ts::appleMobileAuth, apps/mobile/store/auth.ts |
| Google OAuth | autenticazione | apps/web/lib/api/google.ts:4, apps/mobile/package.json:36 | google.oauth | apps/web/lib/api/google.ts::verifyGoogleIdentityToken, apps/web/pages/api/v1/auth/mobile/google.ts::googleMobileAuth, apps/mobile/store/auth.ts |
| OAuth and OIDC identity providers | autenticazione | apps/web/lib/api/authProviders.ts:140, apps/web/pages/api/v1/auth/[...nextauth].ts:149 |  | apps/web/pages/api/v1/auth/[...nextauth].ts::auth, apps/web/lib/api/authProviders.ts::authProviders |
| Openai | servizio o API | apps/worker/package.json:14, apps/worker/lib/autoTagLink.ts:30 | openai | apps/worker/lib/autoTagLink.ts::autoTagLink |
| Azure Openai | servizio o API | apps/worker/package.json:13, apps/worker/lib/autoTagLink.ts:44 | azure.openai | apps/worker/lib/autoTagLink.ts::autoTagLink |
| Anthropic | servizio o API | apps/worker/package.json:12, apps/worker/lib/autoTagLink.ts:46 | anthropic | apps/worker/lib/autoTagLink.ts::autoTagLink |
| Ollama | servizio o API | apps/worker/package.json:30, apps/worker/lib/autoTagLink.ts:48 | ollama | apps/worker/lib/autoTagLink.ts::autoTagLink |
| OpenRouter | gateway | apps/worker/package.json:21, apps/worker/lib/autoTagLink.ts:58 | openrouter | apps/worker/lib/autoTagLink.ts::autoTagLink |
| Perplexity | servizio o API | apps/worker/package.json:15, apps/worker/lib/autoTagLink.ts:65 | perplexity | apps/worker/lib/autoTagLink.ts::autoTagLink |
| Internet Archive | servizio o API | apps/worker/lib/preservationScheme/sendToWayback.ts:14 | internet-archive | apps/worker/lib/preservationScheme/sendToWayback.ts::sendToWayback |
| Google Favicon service | servizio o API | apps/web/pages/api/v1/getFavicon/index.ts:64 |  | apps/web/pages/api/v1/getFavicon/index.ts::handler |
| DuckDuckGo Icons | servizio o API | apps/web/pages/api/v1/getFavicon/index.ts:67 | duckduckgo-icons | apps/web/pages/api/v1/getFavicon/index.ts::handler |
| Target websites and RSS feeds | servizio o API | apps/worker/lib/archiveHandler.ts:38, packages/lib/safeFetch.ts:108 |  | apps/worker/lib/archiveHandler.ts::archiveHandler, apps/worker/workers/rssPolling.ts::startRSSPolling, packages/lib/safeFetch.ts::safeFetch |
| Github Actions | servizio o API | .github/workflows/ci.yml:1 | github.actions |  |
| Expo.dev | servizio o API | apps/mobile/eas.json:1, .github/workflows/mobile-release.yml:69 | expodev |  |
| Crowdin | servizio o API | crowdin.yml:1 | crowdin |  |
| Docker Hub | altro | Dockerfile:4, Dockerfile:11, docker-compose.yml:3 | docker-hub |  |
| GitHub Container Registry | servizio o API | docker-compose.yml:13, .github/workflows/release-container.yml:55 |  |  |
| Dependabot | servizio o API | .github/dependabot.yml:1 | dependabot |  |

## 9. Entry points

### route

| kind | module | method | path | handler | at | literal | static |
| --- | --- | --- | --- | --- | --- | --- | --- |
| page | @linkwarden/web | GET | / | apps/web/pages/index.tsx::Index | apps/web/pages/index.tsx:4 | Index |  |
| page | @linkwarden/web | GET | /dashboard | apps/web/pages/dashboard.tsx::Page | apps/web/pages/dashboard.tsx:213 | Page |  |
| page | @linkwarden/web | GET | /login | apps/web/pages/login.tsx::Login | apps/web/pages/login.tsx:24 | Login |  |
| page | @linkwarden/web | GET | /register | apps/web/pages/register.tsx::Register | apps/web/pages/register.tsx:29 | Register |  |
| page | @linkwarden/web | GET | /forgot | apps/web/pages/forgot.tsx::Forgot | apps/web/pages/forgot.tsx:14 | Forgot |  |
| page | @linkwarden/web | GET | /auth/reset-password | apps/web/pages/auth/reset-password.tsx::ResetPassword | apps/web/pages/auth/reset-password.tsx:16 | ResetPassword |  |
| page | @linkwarden/web | GET | /auth/verify-email | apps/web/pages/auth/verify-email.tsx::VerifyEmail | apps/web/pages/auth/verify-email.tsx:40 | VerifyEmail |  |
| page | @linkwarden/web | GET | /member-onboarding | apps/web/pages/member-onboarding.tsx::MemberOnboarding | apps/web/pages/member-onboarding.tsx:18 | MemberOnboarding |  |
| page | @linkwarden/web | GET | /links | apps/web/pages/links/index.tsx::Page | apps/web/pages/links/index.tsx:73 | Page |  |
| page | @linkwarden/web | GET | /links/[id] | apps/web/pages/links/[id].tsx::Index | apps/web/pages/links/[id].tsx:51 | Index |  |
| page | @linkwarden/web | GET | /links/pinned | apps/web/pages/links/pinned.tsx::Page | apps/web/pages/links/pinned.tsx:80 | Page |  |
| page | @linkwarden/web | GET | /collections | apps/web/pages/collections/index.tsx::Page | apps/web/pages/collections/index.tsx:150 | Page |  |
| page | @linkwarden/web | GET | /collections/[id] | apps/web/pages/collections/[id].tsx::Page | apps/web/pages/collections/[id].tsx:514 | Page |  |
| page | @linkwarden/web | GET | /tags | apps/web/pages/tags/index.tsx::Page | apps/web/pages/tags/index.tsx:324 | Page |  |
| page | @linkwarden/web | GET | /tags/[id] | apps/web/pages/tags/[id].tsx::Page | apps/web/pages/tags/[id].tsx:242 | Page |  |
| page | @linkwarden/web | GET | /search | apps/web/pages/search.tsx::Page | apps/web/pages/search.tsx:73 | Page |  |
| page | @linkwarden/web | GET | /preserved/[id] | apps/web/pages/preserved/[id].tsx::Index | apps/web/pages/preserved/[id].tsx:4 | Index |  |
| page | @linkwarden/web | GET | /public/collections/[id] | apps/web/pages/public/collections/[id]/index.tsx::PublicCollections | apps/web/pages/public/collections/[id]/index.tsx:35 | PublicCollections |  |
| page | @linkwarden/web | GET | /public/collections/[id]/rss | apps/web/pages/public/collections/[id]/rss.tsx::RSSFeed | apps/web/pages/public/collections/[id]/rss.tsx:77 | RSSFeed |  |
| page | @linkwarden/web | GET | /public/links/[id] | apps/web/pages/public/links/[id].tsx::Index | apps/web/pages/public/links/[id].tsx:50 | Index |  |
| page | @linkwarden/web | GET | /public/preserved/[id] | apps/web/pages/public/preserved/[id].tsx::Index | apps/web/pages/public/preserved/[id].tsx:4 | Index |  |
| page | @linkwarden/web | GET | /subscribe | apps/web/pages/subscribe.tsx::Subscribe | apps/web/pages/subscribe.tsx:21 | Subscribe |  |
| page | @linkwarden/web | GET | /settings | apps/web/pages/settings/index.tsx::Settings | apps/web/pages/settings/index.tsx:4 | Settings |  |
| page | @linkwarden/web | GET | /settings/account | apps/web/pages/settings/account.tsx::Page | apps/web/pages/settings/account.tsx:374 | Page |  |
| page | @linkwarden/web | GET | /settings/password | apps/web/pages/settings/password.tsx::Page | apps/web/pages/settings/password.tsx:128 | Page |  |
| page | @linkwarden/web | GET | /settings/preference | apps/web/pages/settings/preference.tsx::Page | apps/web/pages/settings/preference.tsx:757 | Page |  |
| page | @linkwarden/web | GET | /settings/access-tokens | apps/web/pages/settings/access-tokens.tsx::Page | apps/web/pages/settings/access-tokens.tsx:139 | Page |  |
| page | @linkwarden/web | GET | /settings/billing | apps/web/pages/settings/billing.tsx::Page | apps/web/pages/settings/billing.tsx:338 | Page |  |
| page | @linkwarden/web | GET | /settings/rss-subscriptions | apps/web/pages/settings/rss-subscriptions.tsx::Page | apps/web/pages/settings/rss-subscriptions.tsx:111 | Page |  |
| page | @linkwarden/web | GET | /settings/background-jobs | apps/web/pages/settings/background-jobs.tsx::BackgroundJobsRedirect | apps/web/pages/settings/background-jobs.tsx:12 | BackgroundJobsRedirect |  |
| page | @linkwarden/web | GET | /settings/worker | apps/web/pages/settings/worker.tsx::WorkerRedirect | apps/web/pages/settings/worker.tsx:12 | WorkerRedirect |  |
| page | @linkwarden/web | GET | /admin | apps/web/pages/admin/index.tsx::AdminRedirect | apps/web/pages/admin/index.tsx:12 | AdminRedirect |  |
| page | @linkwarden/web | GET | /admin/user-administration | apps/web/pages/admin/user-administration.tsx::Page | apps/web/pages/admin/user-administration.tsx:136 | Page |  |
| page | @linkwarden/web | GET | /admin/background-jobs | apps/web/pages/admin/background-jobs.tsx::Page | apps/web/pages/admin/background-jobs.tsx:203 | Page |  |
| api | @linkwarden/web | POST | /api/v1/archives | apps/web/pages/api/v1/archives/index.ts::Index | apps/web/pages/api/v1/archives/index.ts:262 | Index |  |
| api | @linkwarden/web | GET | /api/v1/archives/[linkId] | apps/web/pages/api/v1/archives/[linkId].ts::Index | apps/web/pages/api/v1/archives/[linkId].ts:312 | Index |  |
| api | @linkwarden/web | POST | /api/v1/archives/[linkId] | apps/web/pages/api/v1/archives/[linkId].ts::Index | apps/web/pages/api/v1/archives/[linkId].ts:312 | Index |  |
| api | @linkwarden/web | ALL | /api/v1/auth/[...nextauth] | apps/web/pages/api/v1/auth/[...nextauth].ts::auth | apps/web/pages/api/v1/auth/[...nextauth].ts:155 | auth |  |
| api | @linkwarden/web | POST | /api/v1/auth/forgot-password | apps/web/pages/api/v1/auth/forgot-password.ts::forgotPassword | apps/web/pages/api/v1/auth/forgot-password.ts:6 | forgotPassword |  |
| api | @linkwarden/web | POST | /api/v1/auth/mobile/apple | apps/web/pages/api/v1/auth/mobile/apple.ts::appleMobileAuth | apps/web/pages/api/v1/auth/mobile/apple.ts:10 | appleMobileAuth |  |
| api | @linkwarden/web | POST | /api/v1/auth/mobile/google | apps/web/pages/api/v1/auth/mobile/google.ts::googleMobileAuth | apps/web/pages/api/v1/auth/mobile/google.ts:9 | googleMobileAuth |  |
| api | @linkwarden/web | POST | /api/v1/auth/request-verification-email | apps/web/pages/api/v1/auth/request-verification-email.ts::requestVerificationEmail | apps/web/pages/api/v1/auth/request-verification-email.ts:8 | requestVerificationEmail |  |
| api | @linkwarden/web | POST | /api/v1/auth/reset-password | apps/web/pages/api/v1/auth/reset-password.ts::resetPassword | apps/web/pages/api/v1/auth/reset-password.ts:7 | resetPassword |  |
| api | @linkwarden/web | POST | /api/v1/auth/verify-email | apps/web/pages/api/v1/auth/verify-email.ts::verifyEmail | apps/web/pages/api/v1/auth/verify-email.ts:6 | verifyEmail |  |
| api | @linkwarden/web | GET | /api/v1/avatar/[id] | apps/web/pages/api/v1/avatar/[id].ts::Index | apps/web/pages/api/v1/avatar/[id].ts:6 | Index |  |
| api | @linkwarden/web | POST | /api/v1/billing/verify-store-purchase | apps/web/pages/api/v1/billing/verify-store-purchase.ts::verifyStorePurchase | apps/web/pages/api/v1/billing/verify-store-purchase.ts:14 | verifyStorePurchase |  |
| api | @linkwarden/web | GET | /api/v1/collections | apps/web/pages/api/v1/collections/index.ts::collections | apps/web/pages/api/v1/collections/index.ts:8 | collections |  |
| api | @linkwarden/web | POST | /api/v1/collections | apps/web/pages/api/v1/collections/index.ts::collections | apps/web/pages/api/v1/collections/index.ts:8 | collections |  |
| api | @linkwarden/web | GET | /api/v1/collections/[id] | apps/web/pages/api/v1/collections/[id].ts::collections | apps/web/pages/api/v1/collections/[id].ts:7 | collections |  |
| api | @linkwarden/web | PUT | /api/v1/collections/[id] | apps/web/pages/api/v1/collections/[id].ts::collections | apps/web/pages/api/v1/collections/[id].ts:7 | collections |  |
| api | @linkwarden/web | DELETE | /api/v1/collections/[id] | apps/web/pages/api/v1/collections/[id].ts::collections | apps/web/pages/api/v1/collections/[id].ts:7 | collections |  |
| api | @linkwarden/web | GET | /api/v1/config | apps/web/pages/api/v1/config/index.ts::handler | apps/web/pages/api/v1/config/index.ts:4 | handler |  |
| api | @linkwarden/web | GET | /api/v1/dashboard | apps/web/pages/api/v1/dashboard/index.ts::dashboard | apps/web/pages/api/v1/dashboard/index.ts:6 | dashboard |  |
| api | @linkwarden/web | GET | /api/v2/dashboard | apps/web/pages/api/v2/dashboard/index.ts::dashboard | apps/web/pages/api/v2/dashboard/index.ts:7 | dashboard |  |
| api | @linkwarden/web | PUT | /api/v2/dashboard | apps/web/pages/api/v2/dashboard/index.ts::dashboard | apps/web/pages/api/v2/dashboard/index.ts:7 | dashboard |  |
| api | @linkwarden/web | GET | /api/v1/getFavicon | apps/web/pages/api/v1/getFavicon/index.ts::handler | apps/web/pages/api/v1/getFavicon/index.ts:33 | handler |  |
| api | @linkwarden/web | POST | /api/v1/highlights | apps/web/pages/api/v1/highlights/index.ts::highlights | apps/web/pages/api/v1/highlights/index.ts:6 | highlights |  |
| api | @linkwarden/web | DELETE | /api/v1/highlights/[id] | apps/web/pages/api/v1/highlights/[id].ts::highlights | apps/web/pages/api/v1/highlights/[id].ts:5 | highlights |  |
| api | @linkwarden/web | GET | /api/v1/links | apps/web/pages/api/v1/links/index.ts::links | apps/web/pages/api/v1/links/index.ts:11 | links |  |
| api | @linkwarden/web | POST | /api/v1/links | apps/web/pages/api/v1/links/index.ts::links | apps/web/pages/api/v1/links/index.ts:11 | links |  |
| api | @linkwarden/web | PUT | /api/v1/links | apps/web/pages/api/v1/links/index.ts::links | apps/web/pages/api/v1/links/index.ts:11 | links |  |
| api | @linkwarden/web | DELETE | /api/v1/links | apps/web/pages/api/v1/links/index.ts::links | apps/web/pages/api/v1/links/index.ts:11 | links |  |
| api | @linkwarden/web | GET | /api/v1/links/[id] | apps/web/pages/api/v1/links/[id]/index.ts::links | apps/web/pages/api/v1/links/[id]/index.ts:7 | links |  |
| api | @linkwarden/web | PUT | /api/v1/links/[id] | apps/web/pages/api/v1/links/[id]/index.ts::links | apps/web/pages/api/v1/links/[id]/index.ts:7 | links |  |
| api | @linkwarden/web | DELETE | /api/v1/links/[id] | apps/web/pages/api/v1/links/[id]/index.ts::links | apps/web/pages/api/v1/links/[id]/index.ts:7 | links |  |
| api | @linkwarden/web | PUT | /api/v1/links/[id]/archive | apps/web/pages/api/v1/links/[id]/archive/index.ts::links | apps/web/pages/api/v1/links/[id]/archive/index.ts:9 | links |  |
| api | @linkwarden/web | GET | /api/v1/links/[id]/highlights | apps/web/pages/api/v1/links/[id]/highlights/index.ts::highlights | apps/web/pages/api/v1/links/[id]/highlights/index.ts:5 | highlights |  |
| api | @linkwarden/web | PUT | /api/v1/links/[id]/order | apps/web/pages/api/v1/links/[id]/order/index.ts::order | apps/web/pages/api/v1/links/[id]/order/index.ts:5 | order |  |
| api | @linkwarden/web | DELETE | /api/v1/links/archive | apps/web/pages/api/v1/links/archive/index.ts::links | apps/web/pages/api/v1/links/archive/index.ts:7 | links |  |
| api | @linkwarden/web | GET | /api/v1/logins | apps/web/pages/api/v1/logins/index.ts::handler | apps/web/pages/api/v1/logins/index.ts:18 | handler |  |
| api | @linkwarden/web | GET | /api/v1/migration | apps/web/pages/api/v1/migration/index.ts::users | apps/web/pages/api/v1/migration/index.ts:49 | users |  |
| api | @linkwarden/web | POST | /api/v1/migration | apps/web/pages/api/v1/migration/index.ts::users | apps/web/pages/api/v1/migration/index.ts:49 | users |  |
| api | @linkwarden/web | GET | /api/v1/payment | apps/web/pages/api/v1/payment/index.ts::users | apps/web/pages/api/v1/payment/index.ts:8 | users |  |
| api | @linkwarden/web | GET | /api/v1/preserved/token | apps/web/pages/api/v1/preserved/token.ts::handler | apps/web/pages/api/v1/preserved/token.ts:13 | handler |  |
| api | @linkwarden/web | GET | /api/v1/preserved/view | apps/web/pages/api/v1/preserved/view.ts::handler | apps/web/pages/api/v1/preserved/view.ts:97 | handler |  |
| api | @linkwarden/web | GET | /api/v1/public/collections/[id] | apps/web/pages/api/v1/public/collections/[id].ts::collection | apps/web/pages/api/v1/public/collections/[id].ts:4 | collection |  |
| api | @linkwarden/web | GET | /api/v1/public/collections/links | apps/web/pages/api/v1/public/collections/links/index.ts::collections | apps/web/pages/api/v1/public/collections/links/index.ts:5 | collections |  |
| api | @linkwarden/web | GET | /api/v1/public/collections/tags | apps/web/pages/api/v1/public/collections/tags/index.ts::collections | apps/web/pages/api/v1/public/collections/tags/index.ts:6 | collections |  |
| api | @linkwarden/web | GET | /api/v1/public/links/[id] | apps/web/pages/api/v1/public/links/[id].ts::link | apps/web/pages/api/v1/public/links/[id].ts:4 | link |  |
| api | @linkwarden/web | GET | /api/v1/public/users/[id] | apps/web/pages/api/v1/public/users/[id].ts::users | apps/web/pages/api/v1/public/users/[id].ts:5 | users |  |
| api | @linkwarden/web | GET | /api/v1/rss | apps/web/pages/api/v1/rss/index.ts::handler | apps/web/pages/api/v1/rss/index.ts:11 | handler |  |
| api | @linkwarden/web | POST | /api/v1/rss | apps/web/pages/api/v1/rss/index.ts::handler | apps/web/pages/api/v1/rss/index.ts:11 | handler |  |
| api | @linkwarden/web | DELETE | /api/v1/rss/[id] | apps/web/pages/api/v1/rss/[id].ts::handler | apps/web/pages/api/v1/rss/[id].ts:5 | handler |  |
| api | @linkwarden/web | GET | /api/v1/search | apps/web/pages/api/v1/search/index.ts::search | apps/web/pages/api/v1/search/index.ts:6 | search |  |
| api | @linkwarden/web | POST | /api/v1/session | apps/web/pages/api/v1/session/index.ts::session | apps/web/pages/api/v1/session/index.ts:8 | session |  |
| api | @linkwarden/web | DELETE | /api/v1/session | apps/web/pages/api/v1/session/index.ts::session | apps/web/pages/api/v1/session/index.ts:8 | session |  |
| api | @linkwarden/web | GET | /api/v1/tags | apps/web/pages/api/v1/tags/index.ts::tags | apps/web/pages/api/v1/tags/index.ts:9 | tags |  |
| api | @linkwarden/web | POST | /api/v1/tags | apps/web/pages/api/v1/tags/index.ts::tags | apps/web/pages/api/v1/tags/index.ts:9 | tags |  |
| api | @linkwarden/web | DELETE | /api/v1/tags | apps/web/pages/api/v1/tags/index.ts::tags | apps/web/pages/api/v1/tags/index.ts:9 | tags |  |
| api | @linkwarden/web | GET | /api/v1/tags/[id] | apps/web/pages/api/v1/tags/[id].ts::tags | apps/web/pages/api/v1/tags/[id].ts:7 | tags |  |
| api | @linkwarden/web | PUT | /api/v1/tags/[id] | apps/web/pages/api/v1/tags/[id].ts::tags | apps/web/pages/api/v1/tags/[id].ts:7 | tags |  |
| api | @linkwarden/web | DELETE | /api/v1/tags/[id] | apps/web/pages/api/v1/tags/[id].ts::tags | apps/web/pages/api/v1/tags/[id].ts:7 | tags |  |
| api | @linkwarden/web | PUT | /api/v1/tags/merge | apps/web/pages/api/v1/tags/merge.ts::merge | apps/web/pages/api/v1/tags/merge.ts:5 | merge |  |
| api | @linkwarden/web | GET | /api/v1/tokens | apps/web/pages/api/v1/tokens/index.ts::tokens | apps/web/pages/api/v1/tokens/index.ts:6 | tokens |  |
| api | @linkwarden/web | POST | /api/v1/tokens | apps/web/pages/api/v1/tokens/index.ts::tokens | apps/web/pages/api/v1/tokens/index.ts:6 | tokens |  |
| api | @linkwarden/web | DELETE | /api/v1/tokens/[id] | apps/web/pages/api/v1/tokens/[id].ts::token | apps/web/pages/api/v1/tokens/[id].ts:5 | token |  |
| api | @linkwarden/web | GET | /api/v1/users | apps/web/pages/api/v1/users/index.ts::users | apps/web/pages/api/v1/users/index.ts:6 | users |  |
| api | @linkwarden/web | POST | /api/v1/users | apps/web/pages/api/v1/users/index.ts::users | apps/web/pages/api/v1/users/index.ts:6 | users |  |
| api | @linkwarden/web | GET | /api/v1/users/me | apps/web/pages/api/v1/users/me.ts::me | apps/web/pages/api/v1/users/me.ts:45 | me |  |
| api | @linkwarden/web | GET | /api/v1/users/[id] | apps/web/pages/api/v1/users/[id]/index.ts::users | apps/web/pages/api/v1/users/[id]/index.ts:14 | users |  |
| api | @linkwarden/web | PUT | /api/v1/users/[id] | apps/web/pages/api/v1/users/[id]/index.ts::users | apps/web/pages/api/v1/users/[id]/index.ts:14 | users |  |
| api | @linkwarden/web | DELETE | /api/v1/users/[id] | apps/web/pages/api/v1/users/[id]/index.ts::users | apps/web/pages/api/v1/users/[id]/index.ts:14 | users |  |
| api | @linkwarden/web | PUT | /api/v1/users/[id]/preference | apps/web/pages/api/v1/users/[id]/preference.tsx::users | apps/web/pages/api/v1/users/[id]/preference.tsx:5 | users |  |
| api | @linkwarden/web | POST | /api/v1/webhook | apps/web/pages/api/v1/webhook/index.ts::webhook | apps/web/pages/api/v1/webhook/index.ts:9 | export default |  |
| api | @linkwarden/web | POST | /api/v1/webhooks/stripe | apps/web/pages/api/v1/webhooks/stripe.ts::webhook | apps/web/pages/api/v1/webhooks/stripe.ts:47 | webhook |  |
| api | @linkwarden/web | POST | /api/v1/webhooks/app-store | apps/web/pages/api/v1/webhooks/app-store.ts::appStoreWebhook | apps/web/pages/api/v1/webhooks/app-store.ts:35 | appStoreWebhook |  |
| api | @linkwarden/web | POST | /api/v1/webhooks/google-play | apps/web/pages/api/v1/webhooks/google-play.ts::googlePlayWebhook | apps/web/pages/api/v1/webhooks/google-play.ts:38 | googlePlayWebhook |  |
| api | @linkwarden/web | GET | /api/v1/worker | apps/web/pages/api/v1/worker/index.ts::worker | apps/web/pages/api/v1/worker/index.ts:5 | worker |  |
| api | @linkwarden/web | DELETE | /api/v1/worker/preservation | apps/web/pages/api/v1/worker/preservation.tsx::links | apps/web/pages/api/v1/worker/preservation.tsx:9 | links |  |
| static files | @linkwarden/web | GET | /* |  | apps/web/public |  | apps/web/public |

### page

| module | template | route | rendered_by |
| --- | --- | --- | --- |
| @linkwarden/web | apps/web/pages/dashboard.tsx | /dashboard | apps/web/pages/dashboard.tsx::Page |
| @linkwarden/web | apps/web/pages/login.tsx | /login | apps/web/pages/login.tsx::Login |
| @linkwarden/web | apps/web/pages/register.tsx | /register | apps/web/pages/register.tsx::Register |
| @linkwarden/web | apps/web/pages/links/index.tsx | /links | apps/web/pages/links/index.tsx::Page |
| @linkwarden/web | apps/web/pages/collections/index.tsx | /collections | apps/web/pages/collections/index.tsx::Page |
| @linkwarden/web | apps/web/pages/tags/index.tsx | /tags | apps/web/pages/tags/index.tsx::Page |
| @linkwarden/web | apps/web/pages/search.tsx | /search | apps/web/pages/search.tsx::Page |
| @linkwarden/web | apps/web/pages/preserved/[id].tsx | /preserved/[id] | apps/web/pages/preserved/[id].tsx::Index |
| @linkwarden/web | apps/web/pages/admin/user-administration.tsx | /admin/user-administration | apps/web/pages/admin/user-administration.tsx::Page |
| @linkwarden/web | apps/web/pages/admin/background-jobs.tsx | /admin/background-jobs | apps/web/pages/admin/background-jobs.tsx::Page |
| @linkwarden/mobile | apps/mobile/app/index.tsx | / | apps/mobile/app/index.tsx::HomeScreen |
| @linkwarden/mobile | apps/mobile/app/incoming.tsx | /incoming | apps/mobile/app/incoming.tsx::IncomingScreen |
| @linkwarden/mobile | apps/mobile/app/subscribe.tsx | /subscribe | apps/mobile/app/subscribe.tsx::SubscribeScreen |
| @linkwarden/mobile | apps/mobile/app/verify-email.tsx | /verify-email | apps/mobile/app/verify-email.tsx::VerifyEmail |
| @linkwarden/mobile | apps/mobile/app/links/[id].tsx | /links/[id] | apps/mobile/app/links/[id].tsx::LinkScreen |
| @linkwarden/mobile | apps/mobile/app/(tabs)/dashboard/index.tsx | /(tabs)/dashboard | apps/mobile/app/(tabs)/dashboard/index.tsx::DashboardScreen |
| @linkwarden/mobile | apps/mobile/app/(tabs)/dashboard/[section].tsx | /(tabs)/dashboard/[section] | apps/mobile/app/(tabs)/dashboard/[section].tsx::LinksScreen |
| @linkwarden/mobile | apps/mobile/app/(tabs)/links/index.tsx | /(tabs)/links | apps/mobile/app/(tabs)/links/index.tsx::LinksScreen |
| @linkwarden/mobile | apps/mobile/app/(tabs)/collections/index.tsx | /(tabs)/collections | apps/mobile/app/(tabs)/collections/index.tsx::CollectionsScreen |
| @linkwarden/mobile | apps/mobile/app/(tabs)/collections/[id].tsx | /(tabs)/collections/[id] | apps/mobile/app/(tabs)/collections/[id].tsx::LinksScreen |
| @linkwarden/mobile | apps/mobile/app/(tabs)/tags/index.tsx | /(tabs)/tags | apps/mobile/app/(tabs)/tags/index.tsx::TagsScreen |
| @linkwarden/mobile | apps/mobile/app/(tabs)/tags/[id].tsx | /(tabs)/tags/[id] | apps/mobile/app/(tabs)/tags/[id].tsx::LinksScreen |
| @linkwarden/mobile | apps/mobile/app/(tabs)/settings/index.tsx | /(tabs)/settings | apps/mobile/app/(tabs)/settings/index.tsx::SettingsScreen |
| @linkwarden/mobile | apps/mobile/app/(tabs)/settings/preferredCollection.tsx | /(tabs)/settings/preferredCollection | apps/mobile/app/(tabs)/settings/preferredCollection.tsx::PreferredCollectionScreen |
| @linkwarden/extension | apps/extension/index.html | popup | apps/extension/src/pages/Popup/App.tsx::App |
| @linkwarden/extension | apps/extension/src/pages/Options/options.html | options | apps/extension/src/pages/Options/App.tsx::App |

### layout

| module | template | symbol | at |
| --- | --- | --- | --- |
| @linkwarden/web | apps/web/pages/_app.tsx | apps/web/pages/_app.tsx::appWithTranslation | apps/web/pages/_app.tsx:120 |
| @linkwarden/web | apps/web/pages/_document.tsx | apps/web/pages/_document.tsx::Document | apps/web/pages/_document.tsx:3 |
| @linkwarden/mobile | apps/mobile/app/_layout.tsx | apps/mobile/app/_layout.tsx::RootLayout | apps/mobile/app/_layout.tsx:36 |
| @linkwarden/mobile | apps/mobile/app/(tabs)/_layout.tsx | apps/mobile/app/(tabs)/_layout.tsx::TabLayout | apps/mobile/app/(tabs)/_layout.tsx:18 |

### main

| module | what | symbol | at |
| --- | --- | --- | --- |
| @linkwarden/worker | Supervisor spawning and restarting worker.ts | apps/worker/index.ts::launch | apps/worker/index.ts:3 |
| @linkwarden/worker | Worker bootstrap launching migrations and background loops | apps/worker/worker.ts::init | apps/worker/worker.ts:11 |
| @linkwarden/extension | MV3 extension background service worker | apps/extension/src/pages/Background/index.ts | apps/extension/src/pages/Background/index.ts:35 |
| Linkwarden for Safari | macOS Safari container app delegate | apps/extension/safari/Linkwarden/Linkwarden/AppDelegate.swift::AppDelegate | apps/extension/safari/Linkwarden/Linkwarden/AppDelegate.swift:11 |
| Linkwarden Extension | Safari Web Extension native request handler (SafariWebExtensionHandler.swift inside 'Linkwarden Extension/' folder containing a space) | apps/extension/safari/Linkwarden/Linkwarden.xcodeproj/project.pbxproj::SafariWebExtensionHandler | apps/extension/safari/Linkwarden/Linkwarden.xcodeproj/project.pbxproj:69 |
| @linkwarden/prisma | Database seed script creating sample users, collections, and links | packages/prisma/seed.js::main | packages/prisma/seed.js:9 |

### scheduled

| module | symbol | at | schedule |
| --- | --- | --- | --- |
| @linkwarden/worker | apps/worker/workers/migrationWorker.ts::migrationWorker | apps/worker/workers/migrationWorker.ts:4 | once on worker startup |
| @linkwarden/worker | apps/worker/workers/linkProcessing.ts::linkProcessing | apps/worker/workers/linkProcessing.ts:25 | every ARCHIVE_SCRIPT_INTERVAL seconds (default 10s) |
| @linkwarden/worker | apps/worker/workers/autoTagPreservedLinks.ts::autoTagPreservedLinks | apps/worker/workers/autoTagPreservedLinks.ts:19 | every ARCHIVE_SCRIPT_INTERVAL seconds (default 10s) when AI provider configured |
| @linkwarden/worker | apps/worker/workers/linkIndexing.ts::startIndexing | apps/worker/workers/linkIndexing.ts:98 | every ARCHIVE_SCRIPT_INTERVAL seconds (default 10s) when MEILI_MASTER_KEY configured |
| @linkwarden/worker | apps/worker/workers/rssPolling.ts::startRSSPolling | apps/worker/workers/rssPolling.ts:16 | every NEXT_PUBLIC_RSS_POLLING_INTERVAL_MINUTES minutes (default 60m) |
| @linkwarden/worker | apps/worker/workers/trialEndEmailWorker.ts::trialEndEmailWorker | apps/worker/workers/trialEndEmailWorker.ts:21 | disabled (commented out at apps/worker/worker.ts:19) |

### event

| module | event | at |
| --- | --- | --- |
| @linkwarden/extension | browser.contextMenus.onClicked | apps/extension/src/pages/Background/index.ts:197 |
| @linkwarden/extension | browser.omnibox.onInputChanged | apps/extension/src/pages/Background/index.ts:326 |
| @linkwarden/mobile | useShareIntent | apps/mobile/app/_layout.tsx:38 |

### test

| module | what | runner | at |
| --- | --- | --- | --- |
| linkwarden | Unit and *.integration.test.ts tests across all workspaces | vitest | vitest.config.mts:7 |
| @linkwarden/web | Web browser E2E suite (public, dashboard, email/OIDC) | playwright | apps/web/playwright.config.ts:9 |
| @linkwarden/extension | Chromium extension E2E suite (popup and options) | playwright | apps/extension/playwright.config.ts:10 |
| @linkwarden/mobile | Declared jest-expo script (CI runs mobile unit tests via root Vitest) | jest | apps/mobile/package.json:13 |
| @linkwarden/mobile | iOS and Android Maestro UI flows under apps/mobile/.maestro | maestro | apps/mobile/package.json:14 |

## 10. Routes and their callers

| module | method | path | from | caller | handler | how |
| --- | --- | --- | --- | --- | --- | --- |
| @linkwarden/web | ALL | /api/v1/auth/[...nextauth] |  | apps/web/pages/_app.tsx:54 | apps/web/pages/api/v1/auth/[...nextauth].ts::auth | NextAuth SessionProvider basePath and signIn/signOut |
| @linkwarden/web | ALL | /api/v1/auth/[...nextauth] |  | apps/web/pages/login.tsx:48 | apps/web/pages/api/v1/auth/[...nextauth].ts::auth | NextAuth credentials sign-in |
| @linkwarden/web | ALL | /api/v1/auth/[...nextauth] |  | apps/web/pages/login.tsx:82 | apps/web/pages/api/v1/auth/[...nextauth].ts::auth | NextAuth OAuth/OIDC SSO sign-in |
| @linkwarden/extension | ALL | /api/v1/auth/[...nextauth] |  | apps/extension/src/@/lib/auth/auth.ts:19 | apps/web/pages/api/v1/auth/[...nextauth].ts::auth | CSRF token fetch (/api/v1/auth/csrf) |
| @linkwarden/extension | ALL | /api/v1/auth/[...nextauth] |  | apps/extension/src/@/lib/auth/auth.ts:72 | apps/web/pages/api/v1/auth/[...nextauth].ts::auth | Session fetch (/api/v1/auth/session) |
| @linkwarden/web | POST | /api/v1/auth/forgot-password |  | apps/web/pages/forgot.tsx:25 | apps/web/pages/api/v1/auth/forgot-password.ts::forgotPassword | fetch |
| @linkwarden/web | POST | /api/v1/auth/reset-password |  | apps/web/pages/auth/reset-password.tsx:41 | apps/web/pages/api/v1/auth/reset-password.ts::resetPassword | fetch |
| @linkwarden/web | POST | /api/v1/auth/verify-email |  | apps/web/pages/auth/verify-email.tsx:21 | apps/web/pages/api/v1/auth/verify-email.ts::verifyEmail | fetch |
| @linkwarden/web | POST | /api/v1/auth/request-verification-email |  | apps/web/components/VerifyEmailCodeForm.tsx:43 | apps/web/pages/api/v1/auth/request-verification-email.ts::requestVerificationEmail | fetch |
| @linkwarden/mobile | POST | /api/v1/auth/request-verification-email |  | apps/mobile/store/auth.ts:166 | apps/web/pages/api/v1/auth/request-verification-email.ts::requestVerificationEmail | fetch |
| @linkwarden/mobile | POST | /api/v1/auth/mobile/apple |  | apps/mobile/store/auth.ts:490 | apps/web/pages/api/v1/auth/mobile/apple.ts::appleMobileAuth | fetch |
| @linkwarden/mobile | POST | /api/v1/auth/mobile/google |  | apps/mobile/store/auth.ts:562 | apps/web/pages/api/v1/auth/mobile/google.ts::googleMobileAuth | fetch |
| @linkwarden/mobile | POST | /api/v1/session |  | apps/mobile/store/auth.ts:396 | apps/web/pages/api/v1/session/index.ts::session | fetch |
| @linkwarden/mobile | DELETE | /api/v1/session |  | apps/mobile/store/auth.ts:606 | apps/web/pages/api/v1/session/index.ts::session | fetch |
| @linkwarden/extension | POST | /api/v1/session |  | apps/extension/src/@/lib/auth/auth.ts:48 | apps/web/pages/api/v1/session/index.ts::session | axios.post |
| @linkwarden/extension | DELETE | /api/v1/session |  | apps/extension/src/@/lib/auth/auth.ts:64 | apps/web/pages/api/v1/session/index.ts::session | axios.delete |
| @linkwarden/mobile | GET | /api/v1/logins |  | apps/mobile/store/auth.ts:124 | apps/web/pages/api/v1/logins/index.ts::handler | fetch |
| @linkwarden/router | GET | /api/v1/config |  | packages/router/config.tsx:70 | apps/web/pages/api/v1/config/index.ts::handler | fetch |
| @linkwarden/mobile | GET | /api/v1/config |  | apps/mobile/store/auth.ts:112 | apps/web/pages/api/v1/config/index.ts::handler | fetch |
| @linkwarden/extension | GET | /api/v1/config |  | apps/extension/src/@/lib/actions/tags.ts:120 | apps/web/pages/api/v1/config/index.ts::handler | axios.get |
| @linkwarden/router | GET | /api/v1/collections |  | packages/router/collections.tsx:90 | apps/web/pages/api/v1/collections/index.ts::collections | fetch |
| @linkwarden/router | POST | /api/v1/collections |  | packages/router/collections.tsx:114 | apps/web/pages/api/v1/collections/index.ts::collections | fetch |
| @linkwarden/extension | GET | /api/v1/collections |  | apps/extension/src/@/lib/actions/collections.ts:42 | apps/web/pages/api/v1/collections/index.ts::collections | axios.get |
| @linkwarden/router | PUT | /api/v1/collections/[id] |  | packages/router/collections.tsx:146 | apps/web/pages/api/v1/collections/[id].ts::collections | fetch |
| @linkwarden/router | DELETE | /api/v1/collections/[id] |  | packages/router/collections.tsx:196 | apps/web/pages/api/v1/collections/[id].ts::collections | fetch |
| @linkwarden/router | GET | /api/v2/dashboard |  | packages/router/dashboardData.tsx:25 | apps/web/pages/api/v2/dashboard/index.ts::dashboard | fetch |
| @linkwarden/router | PUT | /api/v2/dashboard |  | packages/router/dashboardData.tsx:67 | apps/web/pages/api/v2/dashboard/index.ts::dashboard | fetch |
| @linkwarden/router | POST | /api/v1/links |  | packages/router/links.tsx:474 | apps/web/pages/api/v1/links/index.ts::links | fetch |
| @linkwarden/router | PUT | /api/v1/links |  | packages/router/links.tsx:1035 | apps/web/pages/api/v1/links/index.ts::links | fetch (bulk update) |
| @linkwarden/router | DELETE | /api/v1/links |  | packages/router/links.tsx:1225 | apps/web/pages/api/v1/links/index.ts::links | fetch (bulk delete) |
| @linkwarden/extension | POST | /api/v1/links |  | apps/extension/src/@/lib/actions/links.ts:13 | apps/web/pages/api/v1/links/index.ts::links | axios.post |
| @linkwarden/extension | POST | /api/v1/links |  | apps/extension/src/@/lib/actions/links.ts:57 | apps/web/pages/api/v1/links/index.ts::links | fetch |
| @linkwarden/router | GET | /api/v1/links/[id] |  | packages/router/links.tsx:909 | apps/web/pages/api/v1/links/[id]/index.ts::links | fetch |
| @linkwarden/router | PUT | /api/v1/links/[id] |  | packages/router/links.tsx:634 | apps/web/pages/api/v1/links/[id]/index.ts::links | fetch |
| @linkwarden/router | DELETE | /api/v1/links/[id] |  | packages/router/links.tsx:791 | apps/web/pages/api/v1/links/[id]/index.ts::links | fetch |
| @linkwarden/extension | PUT | /api/v1/links/[id] |  | apps/extension/src/@/lib/actions/links.ts:75 | apps/web/pages/api/v1/links/[id]/index.ts::links | fetch |
| @linkwarden/extension | DELETE | /api/v1/links/[id] |  | apps/extension/src/@/lib/actions/links.ts:92 | apps/web/pages/api/v1/links/[id]/index.ts::links | fetch |
| @linkwarden/router | PUT | /api/v1/links/[id]/order |  | packages/router/links.tsx:981 | apps/web/pages/api/v1/links/[id]/order/index.ts::order | fetch |
| @linkwarden/router | PUT | /api/v1/links/[id]/archive |  | packages/router/links.tsx:1261 | apps/web/pages/api/v1/links/[id]/archive/index.ts::links | fetch |
| @linkwarden/router | DELETE | /api/v1/links/archive |  | packages/router/links.tsx:1292 | apps/web/pages/api/v1/links/archive/index.ts::links | fetch |
| @linkwarden/router | GET | /api/v1/links/[id]/highlights |  | packages/router/highlights.tsx:30 | apps/web/pages/api/v1/links/[id]/highlights/index.ts::highlights | fetch |
| @linkwarden/router | POST | /api/v1/highlights |  | packages/router/highlights.tsx:54 | apps/web/pages/api/v1/highlights/index.ts::highlights | fetch |
| @linkwarden/router | DELETE | /api/v1/highlights/[id] |  | packages/router/highlights.tsx:97 | apps/web/pages/api/v1/highlights/[id].ts::highlights | fetch |
| @linkwarden/router | GET | /api/v1/search |  | packages/router/links.tsx:85 | apps/web/pages/api/v1/search/index.ts::search | fetch |
| @linkwarden/extension | GET | /api/v1/search |  | apps/extension/src/@/lib/actions/links.ts:125 | apps/web/pages/api/v1/search/index.ts::search | axios.get |
| @linkwarden/router | GET | /api/v1/tags |  | packages/router/tags.tsx:192 | apps/web/pages/api/v1/tags/index.ts::tags | fetch |
| @linkwarden/router | POST | /api/v1/tags |  | packages/router/tags.tsx:328 | apps/web/pages/api/v1/tags/index.ts::tags | fetch |
| @linkwarden/router | DELETE | /api/v1/tags |  | packages/router/tags.tsx:392 | apps/web/pages/api/v1/tags/index.ts::tags | fetch |
| @linkwarden/extension | GET | /api/v1/tags |  | apps/extension/src/@/lib/actions/tags.ts:192 | apps/web/pages/api/v1/tags/index.ts::tags | axios.get |
| @linkwarden/router | GET | /api/v1/tags/[id] |  | packages/router/tags.tsx:260 | apps/web/pages/api/v1/tags/[id].ts::tags | fetch |
| @linkwarden/router | PUT | /api/v1/tags/[id] |  | packages/router/tags.tsx:297 | apps/web/pages/api/v1/tags/[id].ts::tags | fetch |
| @linkwarden/router | DELETE | /api/v1/tags/[id] |  | packages/router/tags.tsx:359 | apps/web/pages/api/v1/tags/[id].ts::tags | fetch |
| @linkwarden/router | PUT | /api/v1/tags/merge |  | packages/router/tags.tsx:419 | apps/web/pages/api/v1/tags/merge.ts::merge | fetch |
| @linkwarden/router | GET | /api/v1/rss |  | packages/router/rss.tsx:17 | apps/web/pages/api/v1/rss/index.ts::handler | fetch |
| @linkwarden/router | POST | /api/v1/rss |  | packages/router/rss.tsx:32 | apps/web/pages/api/v1/rss/index.ts::handler | fetch |
| @linkwarden/router | DELETE | /api/v1/rss/[id] |  | packages/router/rss.tsx:56 | apps/web/pages/api/v1/rss/[id].ts::handler | fetch |
| @linkwarden/router | GET | /api/v1/tokens |  | packages/router/tokens.tsx:11 | apps/web/pages/api/v1/tokens/index.ts::tokens | fetch |
| @linkwarden/router | POST | /api/v1/tokens |  | packages/router/tokens.tsx:27 | apps/web/pages/api/v1/tokens/index.ts::tokens | fetch |
| @linkwarden/router | DELETE | /api/v1/tokens/[id] |  | packages/router/tokens.tsx:54 | apps/web/pages/api/v1/tokens/[id].ts::token | fetch |
| @linkwarden/router | GET | /api/v1/users |  | packages/router/users.tsx:12 | apps/web/pages/api/v1/users/index.ts::users | fetch |
| @linkwarden/router | POST | /api/v1/users |  | packages/router/users.tsx:32 | apps/web/pages/api/v1/users/index.ts::users | fetch |
| @linkwarden/web | POST | /api/v1/users |  | apps/web/pages/register.tsx:71 | apps/web/pages/api/v1/users/index.ts::users | fetch |
| @linkwarden/mobile | POST | /api/v1/users |  | apps/mobile/store/auth.ts:308 | apps/web/pages/api/v1/users/index.ts::users | fetch |
| @linkwarden/router | GET | /api/v1/users/me |  | packages/router/user.tsx:21 | apps/web/pages/api/v1/users/me.ts::me | fetch |
| @linkwarden/mobile | GET | /api/v1/users/me |  | apps/mobile/store/auth.ts:143 | apps/web/pages/api/v1/users/me.ts::me | fetch |
| @linkwarden/router | GET | /api/v1/users/[id] |  | packages/router/user.tsx:22 | apps/web/pages/api/v1/users/[id]/index.ts::users | fetch |
| @linkwarden/router | PUT | /api/v1/users/[id] |  | packages/router/user.tsx:64 | apps/web/pages/api/v1/users/[id]/index.ts::users | fetch |
| @linkwarden/router | DELETE | /api/v1/users/[id] |  | packages/router/users.tsx:65 | apps/web/pages/api/v1/users/[id]/index.ts::users | fetch |
| @linkwarden/web | DELETE | /api/v1/users/[id] |  | apps/web/components/ModalContent/DeleteOwnAccountModal.tsx:36 | apps/web/pages/api/v1/users/[id]/index.ts::users | fetch |
| @linkwarden/mobile | DELETE | /api/v1/users/[id] |  | apps/mobile/components/ActionSheets/DeleteAccountSheet.tsx:66 | apps/web/pages/api/v1/users/[id]/index.ts::users | fetch |
| @linkwarden/router | PUT | /api/v1/users/[id]/preference |  | packages/router/user.tsx:104 | apps/web/pages/api/v1/users/[id]/preference.tsx::users | fetch |
| @linkwarden/router | GET | /api/v1/worker |  | packages/router/worker.tsx:12 | apps/web/pages/api/v1/worker/index.ts::worker | fetch |
| @linkwarden/router | DELETE | /api/v1/worker/preservation |  | packages/router/worker.tsx:28 | apps/web/pages/api/v1/worker/preservation.tsx::links | fetch |
| @linkwarden/web | GET | /api/v1/migration |  | apps/web/pages/settings/account.tsx:319 | apps/web/pages/api/v1/migration/index.ts::users | download link |
| @linkwarden/web | POST | /api/v1/migration |  | apps/web/lib/client/importBookmarks.ts:58 | apps/web/pages/api/v1/migration/index.ts::users | fetch |
| @linkwarden/web | GET | /api/v1/payment |  | apps/web/pages/subscribe.tsx:63 | apps/web/pages/api/v1/payment/index.ts::users | fetch |
| @linkwarden/mobile | POST | /api/v1/billing/verify-store-purchase |  | apps/mobile/lib/iap.ts:184 | apps/web/pages/api/v1/billing/verify-store-purchase.ts::verifyStorePurchase | fetch |
| @linkwarden/router | POST | /api/v1/archives/[linkId] |  | packages/router/links.tsx:1098 | apps/web/pages/api/v1/archives/[linkId].ts::Index | fetch (multipart upload) |
| @linkwarden/extension | POST | /api/v1/archives/[linkId] |  | apps/extension/src/@/lib/actions/links.ts:27 | apps/web/pages/api/v1/archives/[linkId].ts::Index | axios.post (screenshot upload) |
| @linkwarden/web | GET | /api/v1/archives/[linkId] |  | apps/web/components/Preservation/ReadableView.tsx:72 | apps/web/pages/api/v1/archives/[linkId].ts::Index | fetch |
| @linkwarden/mobile | GET | /api/v1/archives/[linkId] |  | apps/mobile/lib/cache.ts:317 | apps/web/pages/api/v1/archives/[linkId].ts::Index | FileSystem.downloadAsync |
| @linkwarden/web | GET | /api/v1/preserved/token |  | apps/web/components/Preservation/PreservationContent.tsx:125 | apps/web/pages/api/v1/preserved/token.ts::handler | fetch |
| @linkwarden/mobile | GET | /api/v1/preserved/token |  | apps/mobile/lib/cache.ts:307 | apps/web/pages/api/v1/preserved/token.ts::handler | fetch |
| @linkwarden/web | GET | /api/v1/preserved/view |  | apps/web/lib/api/preserved/createPreservedFormatUrl.ts:81 | apps/web/pages/api/v1/preserved/view.ts::handler | signed user-content URL |
| @linkwarden/web | GET | /api/v1/getFavicon |  | apps/web/components/LinkViews/LinkComponents/LinkIcon.tsx:32 | apps/web/pages/api/v1/getFavicon/index.ts::handler | img src |
| @linkwarden/web | GET | /api/v1/avatar/[id] |  | apps/web/components/ProfilePhoto.tsx:23 | apps/web/pages/api/v1/avatar/[id].ts::Index | img src |
| @linkwarden/web | GET | /api/v1/public/collections/[id] |  | apps/web/lib/client/getPublicCollectionData.ts:2 | apps/web/pages/api/v1/public/collections/[id].ts::collection | fetch |
| @linkwarden/router | GET | /api/v1/public/collections/links |  | packages/router/publicLinks.tsx:49 | apps/web/pages/api/v1/public/collections/links/index.ts::collections | fetch |
| @linkwarden/router | GET | /api/v1/public/collections/tags |  | packages/router/publicTags.tsx:15 | apps/web/pages/api/v1/public/collections/tags/index.ts::collections | fetch |
| @linkwarden/router | GET | /api/v1/public/links/[id] |  | packages/router/links.tsx:908 | apps/web/pages/api/v1/public/links/[id].ts::link | fetch |
| @linkwarden/router | GET | /api/v1/public/users/[id] |  | packages/router/user.tsx:178 | apps/web/pages/api/v1/public/users/[id].ts::users | fetch |
| @linkwarden/web | GET | /api/v1/public/users/[id] |  | apps/web/lib/client/getPublicUserData.ts:4 | apps/web/pages/api/v1/public/users/[id].ts::users | fetch |
| @linkwarden/web | POST | /api/v1/webhooks/stripe | Stripe | apps/web/pages/api/v1/webhooks/stripe.ts:85 | apps/web/pages/api/v1/webhooks/stripe.ts::webhook | incoming signed Stripe webhook |
| @linkwarden/web | POST | /api/v1/webhooks/app-store | App Store | apps/web/pages/api/v1/webhooks/app-store.ts:35 | apps/web/pages/api/v1/webhooks/app-store.ts::appStoreWebhook | incoming App Store Server Notifications V2 |
| @linkwarden/web | POST | /api/v1/webhooks/google-play | Google Play Billing | apps/web/pages/api/v1/webhooks/google-play.ts:38 | apps/web/pages/api/v1/webhooks/google-play.ts::googlePlayWebhook | incoming Cloud Pub/Sub push notification |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| aws.s3 | PutObjectCommand uploading preserved archive or avatar | packages/filesystem/createFile.ts:43 |
| aws.s3 | HeadObjectCommand checking archive existence | packages/filesystem/readFile.ts:38 |
| aws.s3 | GetObjectCommand reading preserved archive or avatar | packages/filesystem/readFile.ts:50 |
| meilisearch | index('links').addDocuments batching link full-text documents | apps/worker/workers/linkIndexing.ts:198 |
| meilisearch | index('links').search querying full-text index | apps/web/lib/api/controllers/search/searchLinks.ts:84 |
| meilisearch | index('links').deleteDocument removing deleted link | apps/web/lib/api/controllers/links/linkId/deleteLinkById.ts:30 |
| meilisearch | index('links').deleteDocuments removing deleted collection links | apps/web/lib/api/controllers/collections/collectionId/deleteCollectionById.ts:103 |
| meilisearch | index('links').deleteDocuments removing deleted user links | apps/web/lib/api/controllers/users/userId/deleteUserById.ts:139 |
| SMTP mail server | transporter.sendMail sending password reset email | apps/web/lib/api/sendPasswordResetRequest.ts:32 |
| SMTP mail server | transporter.sendMail sending 6-digit email verification code | apps/web/lib/api/sendVerificationRequest.ts:24 |
| SMTP mail server | transporter.sendMail sending subscription team invitation | apps/web/lib/api/sendInvitationRequest.ts:31 |
| SMTP mail server | transporter.sendMail sending email-change verification | apps/web/lib/api/sendChangeEmailVerificationRequest.ts:53 |
| SMTP mail server | transporter.sendMail sending account deletion notification | apps/web/lib/api/controllers/users/userId/deleteUserById.ts:167 |
| SMTP mail server | transporter.sendMail sending trial-ended email | apps/worker/workers/trialEndEmailWorker.ts:86 |
| stripe | stripe.customers.list looking up customer by email | apps/web/lib/api/paymentCheckout.ts:43 |
| stripe | stripe.checkout.sessions.create starting subscription checkout | apps/web/lib/api/paymentCheckout.ts:65 |
| stripe | stripe.subscriptions.retrieve fetching subscription details | apps/web/lib/api/billing/handleStripeSubscription.ts:50 |
| app-store | AppStoreServerAPIClient.getAllSubscriptionStatuses verifying iOS entitlement | apps/web/lib/api/billing/appStore.ts:65 |
| Google Play Billing | Android Publisher v3 cancel subscription request | apps/web/lib/api/billing/googlePlay.ts:142 |
| Google Play Billing | Android Publisher v3 acknowledge subscription request | apps/web/lib/api/billing/googlePlay.ts:165 |
| posthog | posthog.capture recording server-side usage event | apps/web/lib/api/captureEvent.ts:41 |
| posthog | new PostHog mobile analytics client | apps/mobile/lib/analytics.ts:8 |
| apple.signin | createRemoteJWKSet verifying Apple identity token | apps/web/lib/api/apple.ts:7 |
| apple.signin | AppleAuthentication.signInAsync native iOS login | apps/mobile/store/auth.ts:463 |
| google.oauth | createRemoteJWKSet verifying Google identity token | apps/web/lib/api/google.ts:4 |
| google.oauth | GoogleSignin.signIn native mobile Google login | apps/mobile/store/auth.ts:535 |
| openai | createOpenAICompatible + generateText auto-tagging | apps/worker/lib/autoTagLink.ts:35 |
| azure.openai | azure + generateText auto-tagging | apps/worker/lib/autoTagLink.ts:44 |
| anthropic | anthropic + generateText auto-tagging | apps/worker/lib/autoTagLink.ts:46 |
| ollama | createOllama + generateText auto-tagging | apps/worker/lib/autoTagLink.ts:48 |
| openrouter | createOpenRouter + generateText auto-tagging | apps/worker/lib/autoTagLink.ts:58 |
| perplexity | perplexity + generateText auto-tagging | apps/worker/lib/autoTagLink.ts:65 |
| internet-archive | GET https://web.archive.org/save/<url> snapshot request | apps/worker/lib/preservationScheme/sendToWayback.ts:14 |
| Google Favicon service | GET https://t2.gstatic.com/faviconV2 primary favicon lookup | apps/web/pages/api/v1/getFavicon/index.ts:64 |
| DuckDuckGo Icons | GET https://icons.duckduckgo.com/ip3/<host>.ico fallback favicon lookup | apps/web/pages/api/v1/getFavicon/index.ts:67 |
| Target websites and RSS feeds | SSRF-checked outbound HTTP fetch for feeds and headers | packages/lib/safeFetch.ts:108 |

## 12. Stores

| store | kind | declared_in | node_type | holds | writes | reads |
| --- | --- | --- | --- | --- | --- | --- |
| postgres/User | PostgreSQL table (Prisma model) | packages/prisma/schema.prisma:28 | entità | User profile, credentials, preferences, theme, AI/archive defaults, sessionVersion, and analytics consent | apps/web/lib/api/controllers/users/postUser.ts::postUser, apps/web/lib/api/controllers/users/userId/updateUserById.ts::updateUserById, apps/web/lib/api/controllers/users/userId/updateUserPreference.ts::updateUserPreference, apps/web/lib/api/controllers/users/userId/deleteUserById.ts::deleteUserById, apps/web/pages/api/v1/auth/reset-password.ts::resetPassword, apps/web/pages/api/v1/auth/verify-email.ts::verifyEmail, apps/web/lib/api/emailVerificationCode.ts::verifyEmailWithCode | apps/web/lib/api/verifyUser.ts::verifyUser, apps/web/lib/api/verifyByCredentials.ts::verifyByCredentials, apps/web/lib/api/controllers/users/getUsers.ts::getUsers, apps/web/lib/api/controllers/users/userId/getUserById.ts::getUserById, apps/web/lib/api/controllers/public/users/getPublicUser.ts::getPublicUser, apps/worker/workers/trialEndEmailWorker.ts::trialEndEmailWorker |
| postgres/Account | PostgreSQL table (Prisma model) | packages/prisma/schema.prisma:10 | entità | OAuth and OIDC linked external provider accounts per user | apps/web/pages/api/v1/auth/[...nextauth].ts::auth, apps/web/pages/api/v1/auth/mobile/apple.ts::appleMobileAuth, apps/web/pages/api/v1/auth/mobile/google.ts::googleMobileAuth, apps/web/pages/api/v1/auth/verify-email.ts::verifyEmail | apps/web/pages/api/v1/auth/mobile/apple.ts::appleMobileAuth, apps/web/pages/api/v1/auth/mobile/google.ts::googleMobileAuth, apps/web/lib/api/controllers/users/userId/getUserById.ts::getUserById |
| postgres/AccessToken | PostgreSQL table (Prisma model) | packages/prisma/schema.prisma:254 | entità | Personal API tokens and mobile/extension bearer sessions with revocation status | apps/web/lib/api/controllers/session/createSession.ts::createSession, apps/web/lib/api/controllers/session/deleteSession.ts::deleteSession, apps/web/lib/api/controllers/tokens/postToken.ts::postToken, apps/web/lib/api/controllers/tokens/tokenId/deleteTokenById.ts::deleteToken | apps/web/lib/api/controllers/tokens/getTokens.ts::getToken, apps/web/lib/api/isTokenRevoked.ts |
| postgres/EmailVerificationCode | PostgreSQL table (Prisma model) | packages/prisma/schema.prisma:113 | entità | Hashed 6-digit email verification codes, expiration, and attempt counts | apps/web/lib/api/emailVerificationCode.ts::sendEmailVerificationCode, apps/web/lib/api/emailVerificationCode.ts::verifyEmailWithCode, apps/web/pages/api/v1/auth/reset-password.ts::resetPassword | apps/web/lib/api/emailVerificationCode.ts::sendEmailVerificationCode, apps/web/lib/api/emailVerificationCode.ts::verifyEmailWithCode |
| postgres/VerificationToken | PostgreSQL table (Prisma model) | packages/prisma/schema.prisma:103 | entità | NextAuth invite and email-change verification tokens | apps/web/pages/api/v1/auth/verify-email.ts::verifyEmail | apps/web/pages/api/v1/auth/[...nextauth].ts::auth, apps/web/pages/api/v1/auth/verify-email.ts::verifyEmail |
| postgres/PasswordResetToken | PostgreSQL table (Prisma model) | packages/prisma/schema.prisma:122 | entità | Single-use password reset tokens and expiration timestamps | apps/web/lib/api/sendPasswordResetRequest.ts::sendPasswordResetRequest, apps/web/pages/api/v1/auth/reset-password.ts::resetPassword | apps/web/pages/api/v1/auth/forgot-password.ts::forgotPassword, apps/web/pages/api/v1/auth/reset-password.ts::resetPassword |
| postgres/Collection | PostgreSQL table (Prisma model) | packages/prisma/schema.prisma:130 | entità | Hierarchical bookmark collections, public sharing flags, colors, and icons | apps/web/lib/api/controllers/collections/postCollection.ts::postCollection, apps/web/lib/api/controllers/collections/collectionId/updateCollectionById.ts::updateCollection, apps/web/lib/api/controllers/collections/collectionId/deleteCollectionById.ts::deleteCollection, apps/web/lib/api/controllers/migration/importFromHTMLFile.ts::importFromHTMLFile | apps/web/lib/api/controllers/collections/getCollections.ts::getCollection, apps/web/lib/api/controllers/collections/collectionId/getCollectionById.ts::getCollectionById, apps/web/pages/api/v1/public/collections/[id].ts::collection |
| postgres/UsersAndCollections | PostgreSQL join table (Prisma model) | packages/prisma/schema.prisma:155 | entità | Shared collection membership and canCreate/canUpdate/canDelete permissions | apps/web/lib/api/controllers/collections/collectionId/updateCollectionById.ts::updateCollection, apps/web/lib/api/controllers/collections/collectionId/deleteCollectionById.ts::deleteCollection | apps/web/lib/api/controllers/tags/getTags.ts::getTags, apps/web/lib/api/getAccessibleCollectionIds.ts |
| postgres/Link | PostgreSQL table (Prisma model) | packages/prisma/schema.prisma:170 | entità | Saved URLs, uploaded files, archive paths, extracted textContent, AI tagging and indexing flags | apps/web/lib/api/controllers/links/postLink.ts::postLink, apps/web/lib/api/controllers/links/linkId/updateLinkById.ts::updateLinkById, apps/web/lib/api/controllers/links/linkId/deleteLinkById.ts::deleteLink, apps/web/lib/api/controllers/links/bulk/updateLinks.ts::updateLinks, apps/web/lib/api/controllers/links/bulk/deleteLinksById.ts::deleteLinksById, apps/web/lib/api/controllers/links/linkId/updateLinkOrder.ts::updateLinkOrder, apps/web/pages/api/v1/archives/index.ts::Index, apps/web/pages/api/v1/archives/[linkId].ts::Index, apps/web/pages/api/v1/worker/preservation.tsx::links, apps/worker/lib/archiveHandler.ts::archiveHandler, apps/worker/lib/preservationScheme/handleMonolith.ts::handleMonolith, apps/worker/lib/preservationScheme/handleScreenshotAndPdf.ts, apps/worker/lib/preservationScheme/handleReadability.ts::handleReadability, apps/worker/lib/preservationScheme/handleArchivePreview.ts, apps/worker/workers/autoTagPreservedLinks.ts::autoTagPreservedLinks, apps/worker/workers/linkIndexing.ts::startIndexing, packages/lib/rssHandler.ts::rssHandler | apps/web/lib/api/controllers/links/getLinks.ts::getLink, apps/web/lib/api/controllers/links/linkId/getLinkById.ts::getLinkById, apps/web/lib/api/controllers/search/searchLinks.ts::searchLinks, apps/web/lib/api/controllers/dashboard/getDashboardData.ts::getDashboardData, apps/web/lib/api/controllers/dashboard/getDashboardDataV2.ts::getDashboardData, apps/web/lib/api/controllers/public/links/linkId/getLinkById.ts::getLinkById, apps/web/lib/api/controllers/worker/getWorkerStats.ts::getWorkerStats, apps/worker/lib/getLinkBatchFairly.ts, apps/worker/lib/getLinkBatch.ts |
| postgres/Tag | PostgreSQL table (Prisma model) | packages/prisma/schema.prisma:206 | entità | User tags, AI-generated tags, and per-tag archival preferences | apps/web/lib/api/controllers/tags/createOrUpdateTags.ts::createOrUpdateTags, apps/web/lib/api/controllers/tags/tagId/updateTagById.ts::updateTagById, apps/web/lib/api/controllers/tags/tagId/deleteTagById.ts::deleteTagById, apps/web/lib/api/controllers/tags/bulkTagDelete.ts::bulkTagDelete, apps/web/lib/api/controllers/tags/mergeTags.ts::mergeTags, apps/worker/lib/autoTagLink.ts::autoTagLink | apps/web/lib/api/controllers/tags/getTags.ts::getTags, apps/web/lib/api/controllers/tags/tagId/getTagById.ts::getTagById, apps/worker/lib/autoTagLink.ts::autoTagLink |
| postgres/Highlight | PostgreSQL table (Prisma model) | packages/prisma/schema.prisma:280 | entità | Reader-view text highlights, offsets, colors, and annotations | apps/web/lib/api/controllers/highlights/postOrUpdateHighlight.ts::postOrUpdateHighlight, apps/web/lib/api/controllers/highlights/deleteHighlightById.ts::deleteHighlightById | apps/web/lib/api/controllers/links/linkId/highlight/getLinkHighlights.ts::getLinkHighlights |
| postgres/Subscription | PostgreSQL table (Prisma model) | packages/prisma/schema.prisma:226 | entità | Stripe, Apple App Store, and Google Play subscription entitlements and team seat counts | apps/web/lib/api/billing/handleStripeSubscription.ts::handleSubscription, apps/web/lib/api/billing/syncStoreSubscription.ts::writeAppleSubscription, apps/web/lib/api/billing/syncStoreSubscription.ts::writeGoogleSubscription | apps/web/lib/api/verifyUser.ts::verifyUser, apps/web/lib/api/controllers/users/getUsers.ts::getUsers, apps/worker/workers/rssPolling.ts::startRSSPolling |
| postgres/RssSubscription | PostgreSQL table (Prisma model) | packages/prisma/schema.prisma:268 | entità | Subscribed RSS feed URLs and lastBuildDate cursors | apps/web/pages/api/v1/rss/index.ts::handler, apps/web/pages/api/v1/rss/[id].ts::handler | apps/web/pages/api/v1/rss/index.ts::handler, apps/worker/workers/rssPolling.ts::startRSSPolling |
| postgres/DashboardSection | PostgreSQL table (Prisma model) | packages/prisma/schema.prisma:295 | entità | User-ordered dashboard sections (stats, recent, pinned, collections) | apps/web/lib/api/controllers/dashboard/updateDashboardLayout.ts::updateDashboardLayout | apps/web/lib/api/controllers/dashboard/getDashboardDataV2.ts::getDashboardData |
| postgres/AppMigration | PostgreSQL table (Prisma model) | packages/prisma/schema.prisma:316 | entità | Application-level worker data migration execution state | apps/worker/workers/migrationWorker.ts::migrationWorker | apps/worker/workers/migrationWorker.ts::migrationWorker |
| meilisearch/links | Meilisearch full-text index | apps/worker/workers/linkIndexing.ts:55, packages/lib/meilisearchClient.ts:6 | database | Searchable link names, URLs, descriptions, tags, and preserved textContent | apps/worker/workers/linkIndexing.ts::startIndexing, apps/web/lib/api/controllers/links/linkId/deleteLinkById.ts::deleteLink, apps/web/lib/api/controllers/collections/collectionId/deleteCollectionById.ts::deleteCollection, apps/web/lib/api/controllers/users/userId/deleteUserById.ts::deleteUserById | apps/web/lib/api/controllers/search/searchLinks.ts::searchLinks |
| filesystem/archives | Local filesystem (STORAGE_FOLDER/archives) or S3 bucket | packages/filesystem/createFile.ts:50, packages/filesystem/manageFiles.ts:4 | filesystem | Preserved PDFs, JPEG/PNG screenshots, previews, readability JSON, and monolith HTML | apps/worker/lib/preservationScheme/handleMonolith.ts::handleMonolith, apps/worker/lib/preservationScheme/handleScreenshotAndPdf.ts, apps/worker/lib/preservationScheme/handleReadability.ts::handleReadability, apps/worker/lib/preservationScheme/handleArchivePreview.ts, apps/web/pages/api/v1/archives/index.ts::Index, apps/web/pages/api/v1/archives/[linkId].ts::Index, apps/web/lib/api/controllers/links/linkId/deleteLinkById.ts::deleteLink, apps/web/lib/api/controllers/links/linkId/updateLinkById.ts::updateLinkById, apps/web/pages/api/v1/worker/preservation.tsx::links | apps/web/pages/api/v1/archives/[linkId].ts::Index, apps/web/pages/api/v1/preserved/view.ts::handler |
| filesystem/avatars | Local filesystem (STORAGE_FOLDER/uploads/avatar) or S3 bucket | apps/web/lib/api/controllers/users/userId/updateUserById.ts:82, apps/web/pages/api/v1/avatar/[id].ts:32 | filesystem | Uploaded user profile avatar images | apps/web/lib/api/controllers/users/userId/updateUserById.ts::updateUserById | apps/web/pages/api/v1/avatar/[id].ts::Index |
| mobile-sqlite/react-query.db | Expo SQLite local cache database | apps/mobile/lib/queryPersister.ts:9 | database | Persisted TanStack Query JSON cache for offline mobile browsing | apps/mobile/lib/queryPersister.ts | apps/mobile/lib/queryPersister.ts |
| mobile-fs/cache | Expo FileSystem local archive cache | apps/mobile/lib/cache.ts:21 | filesystem | Downloaded preserved PDF, screenshot, readability JSON, and webpage files on mobile device | apps/mobile/lib/cache.ts::loadCacheOrFetch, apps/mobile/lib/offlineSync.ts | apps/mobile/lib/cache.ts::loadCacheOrFetch |
| expo-secure-store/TOKEN | iOS Keychain / Android Keystore entry | apps/mobile/store/auth.ts:205 | entità | Mobile bearer session token and INSTANCE URL | apps/mobile/store/auth.ts | apps/mobile/store/auth.ts |
| browser-storage/linkwarden_config | Browser WebExtension storage | apps/extension/src/@/lib/config.ts:11, apps/extension/src/@/lib/cache.ts:13 | entità | Extension baseUrl, apiKey, defaultCollection, and bookmark metadata cache | apps/extension/src/@/lib/config.ts::saveConfig, apps/extension/src/@/lib/cache.ts::saveBookmarksMetadata | apps/extension/src/@/lib/config.ts::getConfig, apps/extension/src/@/lib/cache.ts::getBookmarksMetadata |

## 13. Configuration

| declared_in | key | reads | default |
| --- | --- | --- | --- |
| .env.sample:8, docker-compose.yml:11 | DATABASE_URL | packages/prisma/schema.prisma:7, apps/web/lib/api/controllers/links/getLinks.ts:14 |  |
| .env.sample:3 | NEXTAUTH_URL | apps/web/pages/api/v1/auth/[...nextauth].ts:55, apps/web/lib/api/setSessionCookie.ts:8 |  |
| .env.sample:4 | NEXTAUTH_SECRET | apps/web/lib/api/controllers/session/createSession.ts:38, apps/web/lib/api/controllers/tokens/postToken.ts:72 |  |
| .env.sample:15 | STORAGE_FOLDER | packages/filesystem/createFile.ts:50, packages/filesystem/readFile.ts:81 | data |
| .env.sample:92 | SPACES_ENDPOINT | packages/filesystem/s3Client.ts:5 |  |
| .env.sample:93 | SPACES_BUCKET_NAME | packages/filesystem/createFile.ts:36 |  |
| .env.sample:86 | MEILI_HOST | packages/lib/meilisearchClient.ts:7 | http://meilisearch:7700 |
| .env.sample:87 | MEILI_MASTER_KEY | packages/lib/meilisearchClient.ts:3 |  |
| .env.sample:100 | EMAIL_SERVER | packages/lib/transporter.ts:5, apps/web/pages/api/v1/auth/[...nextauth].ts:44 |  |
| .env.sample:99 | EMAIL_FROM | apps/web/pages/api/v1/auth/[...nextauth].ts:44, apps/web/lib/api/controllers/users/postUser.ts:10 |  |
|  | STRIPE_SECRET_KEY | apps/web/pages/api/v1/payment/index.ts:9, apps/web/lib/api/billing/stripeSDK.ts:4 |  |
|  | STRIPE_WEBHOOK_SECRET | apps/web/pages/api/v1/webhooks/stripe.ts:58 |  |
|  | APP_STORE_ISSUER_ID | apps/web/lib/api/billing/appStore.ts:17 |  |
|  | GOOGLE_PLAY_SERVICE_ACCOUNT_JSON | apps/web/lib/api/billing/googlePlay.ts:8 |  |
|  | POSTHOG_KEY | apps/web/lib/api/captureEvent.ts:11, apps/web/pages/api/v1/config/index.ts:56 |  |
|  | POSTHOG_HOST | apps/web/lib/api/captureEvent.ts:12, apps/web/pages/api/v1/config/index.ts:57 |  |
|  | ARCHIVE_SCRIPT_INTERVAL | apps/worker/worker.ts:9 | 10 |
| .env.sample:23 | BROWSER_LIFECYCLE | apps/worker/workers/linkProcessing.ts:13 | on-demand |
| .env.sample:38 | PLAYWRIGHT_WS_URL | apps/worker/lib/browser.ts:56 |  |
| .env.sample:47 | ALLOW_PRIVATE_NETWORK_ACCESS | packages/lib/ssrf.ts:354, apps/worker/lib/preservationScheme/handleMonolith.ts:47 |  |
| .env.sample:56 | OPENAI_API_KEY | apps/worker/lib/autoTagLink.ts:27, apps/web/pages/api/v1/config/index.ts:11 |  |
| .env.sample:52 | NEXT_PUBLIC_OLLAMA_ENDPOINT_URL | apps/worker/lib/autoTagLink.ts:47, apps/web/pages/api/v1/config/index.ts:10 |  |
| .env.sample:28 | NEXT_PUBLIC_ADMIN | apps/web/pages/api/v1/worker/index.ts:12, apps/web/pages/api/v1/config/index.ts:21 | 1 |
| .env.sample:25 | NEXT_PUBLIC_DEMO | apps/web/lib/api/isDemoMode.ts:2, apps/web/pages/api/v1/config/index.ts:38 |  |
| .env.sample:98 | NEXT_PUBLIC_EMAIL_PROVIDER | apps/web/lib/api/verifyUser.ts:51, apps/web/pages/api/v1/config/index.ts:24 |  |
| apps/extension/package.json:9 | EXT_TARGET | apps/extension/manifest.config.ts:130 | default |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | whole_system | port | port_in | surface | before | needs | note | in_daodan | ports | shell | targets | also_in | from_docs | interactive | runner | scope | configured_in | evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  | Web application |  | . | concurrently, dotenv -- yarn workspace @linkwarden/web dev, dotenv -- yarn workspace @linkwarden/worker dev | project | dichiarato | package.json:17 | "concurrently:dev": | Starts both the Next.js web application (port 3000) and the Playwright/archival background worker concurrently in development watch mode with root .env loaded. | yes | 3000 | docker-compose.yml:15 | web | `[{"root": ".", "argv": ["yarn", "install"], "declared_in": "AGENTS.md:63"}, {"root": ".", "argv": ["yarn", "workspace", "@linkwarden/prisma", "generate"], "declared_in": "package.json:21"}, {"root": ".", "argv": ["dotenv", "--", "yarn", "workspace", "@linkwarden/prisma", "deploy"], "declared_in": "package.json:19"}]` | `{"services": [{"name": "Postgres", "at": "packages/prisma/schema.prisma:6"}, {"name": "Meilisearch", "at": "packages/lib/meilisearchClient.ts:6"}], "env": [{"name": "DATABASE_URL", "at": "packages/prisma/schema.prisma:7"}, {"name": "NEXTAUTH_URL", "at": "apps/web/pages/api/v1/auth/[...nextauth].ts:55"}, {"name": "NEXTAUTH_SECRET", "at": "apps/web/lib/api/controllers/session/createSession.ts:38"}], "files": [{"name": ".env (copied from .env.sample)", "at": ".env.sample:1"}], "tools": [{"name": "node", "at": "Dockerfile:11"}, {"name": "yarn", "at": "package.json:3"}, {"name": "monolith", "at": "apps/worker/lib/preservationScheme/handleMonolith.ts:68"}]}` | Invoked via yarn concurrently:dev (AGENTS.md:70). Meilisearch is optional (enabled when MEILI_MASTER_KEY is set), and monolith is needed for single-file HTML preservation. | not measured |  |  |  |  |  |  |  |  |  |  |
| starts |  | Web application |  | . | concurrently, dotenv -- yarn workspace @linkwarden/web start, dotenv -- yarn workspace @linkwarden/worker start | project | dichiarato | package.json:18 | "concurrently:start": | Starts both the built Next.js production server (port 3000) and the background worker concurrently with root .env loaded. | yes | 3000 | docker-compose.yml:15 | web | `[{"root": ".", "argv": ["yarn", "workspace", "@linkwarden/prisma", "generate"], "declared_in": "package.json:21"}, {"root": ".", "argv": ["dotenv", "--", "yarn", "workspace", "@linkwarden/prisma", "deploy"], "declared_in": "package.json:19"}, {"root": ".", "argv": ["dotenv", "--", "yarn", "workspace", "@linkwarden/web", "build"], "declared_in": "package.json:12"}]` | `{"services": [{"name": "Postgres", "at": "packages/prisma/schema.prisma:6"}, {"name": "Meilisearch", "at": "packages/lib/meilisearchClient.ts:6"}], "env": [{"name": "DATABASE_URL", "at": "packages/prisma/schema.prisma:7"}, {"name": "NEXTAUTH_URL", "at": "apps/web/pages/api/v1/auth/[...nextauth].ts:55"}, {"name": "NEXTAUTH_SECRET", "at": "apps/web/lib/api/controllers/session/createSession.ts:38"}], "files": [{"name": ".env (copied from .env.sample)", "at": ".env.sample:1"}], "tools": [{"name": "node", "at": "Dockerfile:11"}, {"name": "yarn", "at": "package.json:3"}, {"name": "monolith", "at": "apps/worker/lib/preservationScheme/handleMonolith.ts:68"}]}` | Invoked via yarn concurrently:start (AGENTS.md:80). Requires apps/web/.next built first. | not measured |  |  |  |  |  |  |  |  |  |  |
| starts |  | Web application |  | . | docker, compose, -f, docker-compose.yml, -f, docker-compose.dev.yml, up, --build | project | dichiarato | package.json:23 | docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build | Builds the local Linkwarden container image and starts PostgreSQL, Meilisearch, and Linkwarden (migrations, web, and worker) together via Docker Compose. | yes | 3000 | docker-compose.yml:15 | web |  | `{"env": [{"name": "POSTGRES_PASSWORD", "at": "docker-compose.yml:11"}, {"name": "NEXTAUTH_SECRET", "at": ".env.sample:4"}, {"name": "NEXTAUTH_URL", "at": ".env.sample:3"}, {"name": "MEILI_MASTER_KEY", "at": ".env.sample:87"}], "files": [{"name": ".env", "at": "docker-compose.yml:4"}, {"name": "docker-compose.yml", "at": "package.json:23"}, {"name": "docker-compose.dev.yml", "at": "package.json:23"}, {"name": "Dockerfile", "at": "docker-compose.dev.yml:3"}], "tools": [{"name": "docker", "at": "package.json:23"}]}` | Invoked via yarn docker:build (AGENTS.md:81). docker-compose.yml maps port 3000:3000 for linkwarden; postgres and meilisearch are only exposed on the compose network. | not measured | `[{"service": "linkwarden", "port": 3000, "port_in": "docker-compose.yml:15"}]` |  |  |  |  |  |  |  |  |  |
| starts |  | Web application |  | . | docker, compose, up | convention | dichiarato | docker-compose.yml:1 | services: | Starts the full production Docker Compose stack (postgres:16-alpine, meilisearch, and prebuilt ghcr.io/linkwarden/linkwarden:latest). | yes | 3000 | docker-compose.yml:15 | web |  | `{"env": [{"name": "POSTGRES_PASSWORD", "at": "docker-compose.yml:11"}, {"name": "NEXTAUTH_SECRET", "at": ".env.sample:4"}, {"name": "NEXTAUTH_URL", "at": ".env.sample:3"}, {"name": "MEILI_MASTER_KEY", "at": ".env.sample:87"}], "files": [{"name": ".env", "at": "docker-compose.yml:4"}, {"name": "docker-compose.yml", "at": "docker-compose.yml:1"}], "tools": [{"name": "docker", "at": "docker-compose.yml:3"}]}` |  | not measured | `[{"service": "linkwarden", "port": 3000, "port_in": "docker-compose.yml:15"}]` |  |  |  |  |  |  |  |  |  |
| starts |  | Web application |  | . | sh, -c, export PATH=/data/node_modules/.bin:$PATH && prisma migrate deploy --schema=/data/packages/prisma/schema.prisma && exec concurrently -k -n web,worker "cd /data/apps/web && exec next start" "cd /data/apps/worker && exec tsx worker.ts" | project | dichiarato | Dockerfile:99 | prisma migrate deploy --schema=/data/packages/prisma/schema.prisma | Container CMD entrypoint that applies pending Prisma migrations and then starts Next.js (port 3000) and the tsx worker concurrently. | yes | 3000 | Dockerfile:97 | web |  | `{"services": [{"name": "Postgres", "at": "docker-compose.yml:19"}, {"name": "Meilisearch", "at": "docker-compose.yml:20"}], "env": [{"name": "DATABASE_URL", "at": "docker-compose.yml:11"}, {"name": "NEXTAUTH_URL", "at": ".env.sample:3"}, {"name": "NEXTAUTH_SECRET", "at": ".env.sample:4"}]}` |  | not measured |  | yes |  |  |  |  |  |  |  |  |
| builds |  |  |  | . | docker, build, . | convention | dichiarato | Dockerfile:4 | FROM docker.io/rust:1.96-bookworm AS monolith-builder | Builds the three-stage Linkwarden container image (Rust monolith binary, Next.js web bundle, production worker, and Chromium headless shell). | yes |  |  |  |  | `{"tools": [{"name": "docker", "at": "Dockerfile:4"}]}` | CI publishes multi-arch images (linux/amd64, linux/arm64) via docker/build-push-action in .github/workflows/release-container.yml:55. | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | linkwarden |  |  | . | corepack, enable | ci | dichiarato | .github/actions/setup/action.yml:19 | run: corepack enable | Enables Corepack so the pinned Yarn 4.12.0 package manager from package.json#packageManager is available. |  |  |  |  |  | `{"tools": [{"name": "node", "at": ".github/actions/setup/action.yml:15"}]}` |  | not measured |  |  | linkwarden, @linkwarden/web, @linkwarden/worker, @linkwarden/extension, @linkwarden/mobile, @linkwarden/filesystem, @linkwarden/lib, @linkwarden/prisma, @linkwarden/router, @linkwarden/types | .github/workflows/extension-build.yml:59, .github/workflows/extension-build.yml:111, .github/workflows/extension-build.yml:206, .github/workflows/mobile-release.yml:53, .github/workflows/mobile-release.yml:116, .github/workflows/mobile-release.yml:179 |  |  |  |  |  |  |
| prepares | linkwarden |  |  | . | corepack, enable | project | dichiarato | Dockerfile:21 | RUN corepack enable | Enables Corepack for Yarn 4 inside the Docker builder stage. |  |  |  |  |  | `{"tools": [{"name": "node", "at": "Dockerfile:11"}]}` | Dockerfile:76 runs `corepack enable && corepack install` in the final runtime stage. | not measured |  |  | linkwarden, @linkwarden/web, @linkwarden/worker, @linkwarden/prisma | Dockerfile:76 |  |  |  |  |  |  |
| prepares | linkwarden |  |  | . | yarn, install, --immutable | ci | dichiarato | .github/actions/setup/action.yml:25 | run: yarn install --immutable | Installs all Yarn 4 workspace dependencies cleanly against yarn.lock and runs root postinstall (Playwright Chromium install unless skipped, plus patch-package). |  |  |  |  | `[{"root": ".", "argv": ["corepack", "enable"], "declared_in": ".github/actions/setup/action.yml:19"}]` | `{"env": [{"name": "PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD", "at": ".github/actions/setup/action.yml:24"}], "files": [{"name": "package.json", "at": "package.json:1"}, {"name": "yarn.lock", "at": "Dockerfile:24"}], "tools": [{"name": "node", "at": ".github/actions/setup/action.yml:15"}, {"name": "yarn", "at": "package.json:3"}]}` |  | not measured |  |  | linkwarden, @linkwarden/web, @linkwarden/worker, @linkwarden/extension, @linkwarden/mobile, @linkwarden/filesystem, @linkwarden/lib, @linkwarden/prisma, @linkwarden/router, @linkwarden/types | .github/workflows/mobile-release.yml:64, .github/workflows/mobile-release.yml:127, .github/workflows/mobile-release.yml:190 |  |  |  |  |  |  |
| prepares | linkwarden |  |  | . | yarn, install, --immutable, --mode=skip-build | ci | dichiarato | .github/workflows/extension-build.yml:62 | run: yarn install --immutable --mode=skip-build | Installs workspace dependencies without running build/postinstall scripts for browser extension packaging jobs. |  |  |  |  | `[{"root": ".", "argv": ["corepack", "enable"], "declared_in": ".github/workflows/extension-build.yml:59"}]` | `{"tools": [{"name": "node", "at": ".github/workflows/extension-build.yml:56"}, {"name": "yarn", "at": "package.json:3"}]}` |  | not measured |  |  | linkwarden, @linkwarden/extension | .github/workflows/extension-build.yml:114, .github/workflows/extension-build.yml:155, .github/workflows/extension-build.yml:209 |  |  |  |  |  |  |
| prepares | linkwarden |  |  | . | yarn, install | project | dichiarato | AGENTS.md:63 | yarn install | Installs all workspace dependencies and runs the root postinstall hook. |  |  |  |  |  | `{"tools": [{"name": "node", "at": ".devcontainer/devcontainer.json:6"}, {"name": "yarn", "at": "package.json:3"}]}` |  | not measured |  |  | linkwarden, @linkwarden/web, @linkwarden/worker, @linkwarden/extension, @linkwarden/mobile, @linkwarden/filesystem, @linkwarden/lib, @linkwarden/prisma, @linkwarden/router, @linkwarden/types |  | yes |  |  |  |  |  |
| prepares | linkwarden |  |  | . | yarn, workspaces, focus, linkwarden, @linkwarden/web, @linkwarden/worker | project | dichiarato | Dockerfile:35 | yarn workspaces focus linkwarden @linkwarden/web @linkwarden/worker | Installs dependencies focused on the root, web, and worker workspaces during Docker image build. |  |  |  |  |  | `{"env": [{"name": "PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD", "at": "Dockerfile:18"}], "tools": [{"name": "yarn", "at": "package.json:3"}]}` | Dockerfile:43 repeats this with --production after building to prune devDependencies. | not measured |  |  | linkwarden, @linkwarden/web, @linkwarden/worker |  |  |  |  |  |  |  |
| prepares | linkwarden |  |  | . | yarn, prisma:generate | project | dichiarato | Dockerfile:39 | RUN yarn prisma:generate | Generates the Prisma Client in the Docker builder stage. |  |  |  |  | `[{"root": ".", "argv": ["yarn", "workspaces", "focus", "linkwarden", "@linkwarden/web", "@linkwarden/worker"], "declared_in": "Dockerfile:35"}]` | `{"tools": [{"name": "yarn", "at": "package.json:3"}]}` |  | not measured |  |  | @linkwarden/prisma, @linkwarden/web, @linkwarden/worker |  |  |  |  |  |  |  |
| builds | linkwarden |  |  | . | yarn, web:build | project | dichiarato | Dockerfile:40 | yarn web:build | Builds the Next.js production bundle in the Docker builder stage. |  |  |  |  | `[{"root": ".", "argv": ["yarn", "workspaces", "focus", "linkwarden", "@linkwarden/web", "@linkwarden/worker"], "declared_in": "Dockerfile:35"}, {"root": ".", "argv": ["yarn", "prisma:generate"], "declared_in": "Dockerfile:39"}]` | `{"tools": [{"name": "yarn", "at": "package.json:3"}]}` |  | not measured |  |  | @linkwarden/web |  |  |  |  |  |  |  |
| prepares | linkwarden |  |  | . | yarn, workspaces, focus, --production, linkwarden, @linkwarden/web, @linkwarden/worker | project | dichiarato | Dockerfile:43 | yarn workspaces focus --production | Reinstalls only the production dependencies of the root, web and worker workspaces after the build, pruning devDependencies from the image. |  |  |  |  | `[{"root": ".", "argv": ["yarn", "web:build"], "declared_in": "Dockerfile:40"}]` | `{"tools": [{"name": "yarn", "at": "package.json:3"}]}` |  | not measured |  |  | linkwarden, @linkwarden/web, @linkwarden/worker |  |  |  |  |  |  |  |
| prepares | linkwarden |  |  | . | corepack, install | project | dichiarato | Dockerfile:76 | corepack install | Downloads the Yarn version pinned in package.json into the final runtime image. |  |  |  |  | `[{"root": ".", "argv": ["corepack", "enable"], "declared_in": "Dockerfile:76"}]` | `{"tools": [{"name": "node", "at": "Dockerfile:50"}, {"name": "yarn", "at": "package.json:3"}]}` |  | not measured |  |  | linkwarden, @linkwarden/web, @linkwarden/worker |  |  |  |  |  |  |  |
| prepares | linkwarden |  |  | . | yarn, workspace, @linkwarden/web, run, postinstall, &&, patch-package | project | dichiarato | package.json:27 | "postinstall": | Root postinstall hook that installs Playwright Chromium for @linkwarden/web and applies patches/ via patch-package. |  |  |  |  |  | `{"tools": [{"name": "yarn", "at": "package.json:3"}]}` |  | not measured |  | yes | @linkwarden/web, @linkwarden/mobile, linkwarden |  |  |  |  |  |  |  |
| prepares | linkwarden |  |  | . | yarn, workspace, @linkwarden/prisma, generate | project | dichiarato | package.json:21 | "prisma:generate": | Root wrapper generating the Prisma Client from packages/prisma/schema.prisma. |  |  |  |  |  | `{"files": [{"name": "packages/prisma/schema.prisma", "at": "packages/prisma/schema.prisma:1"}], "tools": [{"name": "yarn", "at": "package.json:3"}]}` | Invoked via yarn prisma:generate (Dockerfile:39, AGENTS.md:88). | not measured |  |  | @linkwarden/prisma, @linkwarden/web, @linkwarden/worker, @linkwarden/lib, @linkwarden/router, @linkwarden/types |  |  |  |  |  |  |  |
| prepares | linkwarden |  |  | . | yarn, prisma:generate | ci | dichiarato | .github/workflows/build.yml:25 | yarn prisma:generate | CI step generating the Prisma Client before builds, unit tests, integration tests, and E2E runs. |  |  |  |  | `[{"root": ".", "argv": ["yarn", "install", "--immutable"], "declared_in": ".github/actions/setup/action.yml:25"}]` | `{"files": [{"name": "packages/prisma/schema.prisma", "at": "packages/prisma/schema.prisma:1"}], "tools": [{"name": "yarn", "at": "package.json:3"}]}` |  | not measured |  |  | @linkwarden/prisma, @linkwarden/web, @linkwarden/worker, @linkwarden/lib, @linkwarden/router, @linkwarden/types | .github/workflows/unit-tests.yml:30, .github/workflows/integration-tests.yml:48, .github/workflows/e2e-tests.yml:63 |  |  |  |  |  |  |
| prepares | linkwarden |  |  | . | dotenv, --, yarn, workspace, @linkwarden/prisma, deploy | project | dichiarato | package.json:19 | "prisma:deploy": | Root wrapper loading .env and applying pending Prisma SQL migrations to PostgreSQL. |  |  |  |  |  | `{"services": [{"name": "Postgres", "at": "packages/prisma/schema.prisma:6"}], "env": [{"name": "DATABASE_URL", "at": "packages/prisma/schema.prisma:7"}], "tools": [{"name": "yarn", "at": "package.json:3"}]}` | Invoked via yarn prisma:deploy (AGENTS.md:64). | not measured |  |  | @linkwarden/prisma, @linkwarden/web, @linkwarden/worker |  |  |  |  |  |  |  |
| prepares | linkwarden |  |  | . | yarn, prisma:deploy | ci | dichiarato | .github/workflows/integration-tests.yml:49 | yarn prisma:deploy | CI step applying Prisma migrations against the CI PostgreSQL service container. |  |  |  |  | `[{"root": ".", "argv": ["yarn", "install", "--immutable"], "declared_in": ".github/actions/setup/action.yml:25"}, {"root": ".", "argv": ["yarn", "prisma:generate"], "declared_in": ".github/workflows/integration-tests.yml:48"}]` | `{"services": [{"name": "Postgres", "at": ".github/workflows/integration-tests.yml:22"}], "env": [{"name": "DATABASE_URL", "at": ".github/workflows/integration-tests.yml:35"}], "tools": [{"name": "yarn", "at": "package.json:3"}]}` |  | not measured |  |  | @linkwarden/prisma, @linkwarden/web, @linkwarden/worker | .github/workflows/e2e-tests.yml:64 |  |  |  |  |  |  |
| prepares | linkwarden |  |  | . | dotenv, --, yarn, workspace, @linkwarden/prisma, dev | project | dichiarato | package.json:20 | "prisma:dev": | Root wrapper loading .env and running interactive Prisma development migrations (prisma migrate dev). |  |  |  |  |  | `{"services": [{"name": "Postgres", "at": "packages/prisma/schema.prisma:6"}], "env": [{"name": "DATABASE_URL", "at": "packages/prisma/schema.prisma:7"}], "tools": [{"name": "yarn", "at": "package.json:3"}]}` |  | not measured |  |  | @linkwarden/prisma |  |  | yes |  |  |  |  |
| starts | linkwarden | Web application |  | . | dotenv, --, yarn, workspace, @linkwarden/web, dev | project | dichiarato | package.json:11 | "web:dev": | Root wrapper loading .env and starting the Next.js web application in development mode on port 3000. |  | 3000 | docker-compose.yml:15 | web | `[{"root": ".", "argv": ["yarn", "workspace", "@linkwarden/prisma", "generate"], "declared_in": "package.json:21"}, {"root": ".", "argv": ["dotenv", "--", "yarn", "workspace", "@linkwarden/prisma", "deploy"], "declared_in": "package.json:19"}]` | `{"services": [{"name": "Postgres", "at": "packages/prisma/schema.prisma:6"}], "env": [{"name": "DATABASE_URL", "at": "packages/prisma/schema.prisma:7"}, {"name": "NEXTAUTH_URL", "at": "apps/web/pages/api/v1/auth/[...nextauth].ts:55"}, {"name": "NEXTAUTH_SECRET", "at": "apps/web/lib/api/controllers/session/createSession.ts:38"}]}` | Invoked via yarn web:dev (AGENTS.md:71). | not measured |  |  | @linkwarden/web |  |  |  |  |  |  |  |
| starts | linkwarden | Web application |  | . | dotenv, --, yarn, workspace, @linkwarden/web, start | project | dichiarato | package.json:13 | "web:start": | Root wrapper loading .env and starting the built Next.js production web server on port 3000. |  | 3000 | docker-compose.yml:15 | web | `[{"root": ".", "argv": ["dotenv", "--", "yarn", "workspace", "@linkwarden/web", "build"], "declared_in": "package.json:12"}]` | `{"services": [{"name": "Postgres", "at": "packages/prisma/schema.prisma:6"}], "env": [{"name": "DATABASE_URL", "at": "packages/prisma/schema.prisma:7"}, {"name": "NEXTAUTH_URL", "at": "apps/web/pages/api/v1/auth/[...nextauth].ts:55"}, {"name": "NEXTAUTH_SECRET", "at": "apps/web/lib/api/controllers/session/createSession.ts:38"}]}` |  | not measured |  |  | @linkwarden/web |  |  |  |  |  |  |  |
| starts | linkwarden | Web application |  | . | yarn, web:start | ci | dichiarato | .github/workflows/e2e-tests.yml:88 | yarn web:start | Starts the built Next.js web server in CI before running Playwright web, email, and extension E2E suites. |  | 3000 | .github/workflows/e2e-tests.yml:42 | web | `[{"root": ".", "argv": ["yarn", "install", "--immutable"], "declared_in": ".github/actions/setup/action.yml:25"}, {"root": ".", "argv": ["yarn", "prisma:generate"], "declared_in": ".github/workflows/e2e-tests.yml:63"}, {"root": ".", "argv": ["yarn", "prisma:deploy"], "declared_in": ".github/workflows/e2e-tests.yml:64"}]` | `{"services": [{"name": "Postgres", "at": ".github/workflows/e2e-tests.yml:26"}], "env": [{"name": "DATABASE_URL", "at": ".github/workflows/e2e-tests.yml:39"}, {"name": "NEXTAUTH_SECRET", "at": ".github/workflows/e2e-tests.yml:40"}, {"name": "NEXTAUTH_URL", "at": ".github/workflows/e2e-tests.yml:41"}, {"name": "E2E_BASE_URL", "at": ".github/workflows/e2e-tests.yml:42"}], "files": [{"name": "apps/web/.next (downloaded from build job artifact)", "at": ".github/workflows/e2e-tests.yml:59"}]}` |  | not measured |  |  | @linkwarden/web |  |  |  |  |  |  |  |
| starts | linkwarden |  |  | . | dotenv, --, yarn, workspace, @linkwarden/worker, dev | project | dichiarato | package.json:15 | "worker:dev": | Root wrapper loading .env and starting the headless background archival worker in watch mode. |  |  |  |  | `[{"root": ".", "argv": ["yarn", "workspace", "@linkwarden/prisma", "generate"], "declared_in": "package.json:21"}, {"root": ".", "argv": ["dotenv", "--", "yarn", "workspace", "@linkwarden/prisma", "deploy"], "declared_in": "package.json:19"}]` | `{"services": [{"name": "Postgres", "at": "packages/prisma/schema.prisma:6"}], "env": [{"name": "DATABASE_URL", "at": "packages/prisma/schema.prisma:7"}], "tools": [{"name": "monolith", "at": "apps/worker/lib/preservationScheme/handleMonolith.ts:68"}]}` | Invoked via yarn worker:dev (AGENTS.md:72). Listens on no HTTP port. | not measured |  |  | @linkwarden/worker |  |  |  |  |  |  |  |
| starts | linkwarden |  |  | . | dotenv, --, yarn, workspace, @linkwarden/worker, start | project | dichiarato | package.json:16 | "worker:start": | Root wrapper loading .env and starting the headless background archival worker via its supervisor. |  |  |  |  | `[{"root": ".", "argv": ["yarn", "workspace", "@linkwarden/prisma", "generate"], "declared_in": "package.json:21"}, {"root": ".", "argv": ["dotenv", "--", "yarn", "workspace", "@linkwarden/prisma", "deploy"], "declared_in": "package.json:19"}]` | `{"services": [{"name": "Postgres", "at": "packages/prisma/schema.prisma:6"}], "env": [{"name": "DATABASE_URL", "at": "packages/prisma/schema.prisma:7"}], "tools": [{"name": "monolith", "at": "apps/worker/lib/preservationScheme/handleMonolith.ts:68"}]}` |  | not measured |  |  | @linkwarden/worker |  |  |  |  |  |  |  |
| starts | linkwarden |  |  | . | yarn, workspace, @linkwarden/prisma, studio | project | dichiarato | package.json:22 | "prisma:studio": | Root wrapper launching Prisma Studio web UI to inspect PostgreSQL tables. |  |  |  | web |  | `{"services": [{"name": "Postgres", "at": "packages/prisma/schema.prisma:6"}], "env": [{"name": "DATABASE_URL", "at": "packages/prisma/schema.prisma:7"}]}` |  | not measured |  |  | @linkwarden/prisma |  |  |  |  |  |  |  |
| builds | linkwarden |  |  | . | dotenv, --, yarn, workspace, @linkwarden/web, build | project | dichiarato | package.json:12 | "web:build": | Root wrapper loading .env and building the Next.js production bundle into apps/web/.next. |  |  |  |  | `[{"root": ".", "argv": ["yarn", "workspace", "@linkwarden/prisma", "generate"], "declared_in": "package.json:21"}]` | `{"tools": [{"name": "yarn", "at": "package.json:3"}]}` | Invoked via yarn web:build (Dockerfile:40, AGENTS.md:79). | not measured |  |  | @linkwarden/web |  |  |  |  |  |  |  |
| builds | linkwarden |  |  | . | yarn, web:build | ci | dichiarato | .github/workflows/build.yml:26 | yarn web:build | CI build step compiling the Next.js web application artifact shared by downstream E2E jobs. |  |  |  |  | `[{"root": ".", "argv": ["yarn", "install", "--immutable"], "declared_in": ".github/actions/setup/action.yml:25"}, {"root": ".", "argv": ["yarn", "prisma:generate"], "declared_in": ".github/workflows/build.yml:25"}]` | `{"env": [{"name": "NEXTAUTH_SECRET", "at": ".github/workflows/build.yml:13"}, {"name": "NEXTAUTH_URL", "at": ".github/workflows/build.yml:14"}], "tools": [{"name": "node", "at": ".github/actions/setup/action.yml:15"}, {"name": "yarn", "at": "package.json:3"}]}` |  | not measured |  |  | @linkwarden/web |  |  |  |  |  |  |  |
| tests | linkwarden |  |  | . | vitest | project | dichiarato | package.json:25 | "test": "vitest" | Starts Vitest in interactive watch mode for colocated *.test.ts tests across all workspaces (excluding e2e/). |  |  |  |  | `[{"root": ".", "argv": ["yarn", "workspace", "@linkwarden/prisma", "generate"], "declared_in": "package.json:21"}]` |  | Invoked via yarn test (AGENTS.md:93). Includes *.integration.test.ts when run unfiltered, which require DATABASE_URL. | not measured |  |  | @linkwarden/web, @linkwarden/worker, @linkwarden/extension, @linkwarden/mobile, @linkwarden/filesystem, @linkwarden/lib, @linkwarden/router |  |  | yes | vitest | unit | vitest.config.mts:7 |  |
| tests | linkwarden |  |  | . | vitest, run, --coverage | project | dichiarato | package.json:26 | "coverage": "vitest run --coverage" | Runs the Vitest suite once across all workspaces and collects code coverage. |  |  |  |  | `[{"root": ".", "argv": ["yarn", "workspace", "@linkwarden/prisma", "generate"], "declared_in": "package.json:21"}]` |  | Invoked via yarn coverage (AGENTS.md:94). | not measured |  |  | @linkwarden/web, @linkwarden/worker, @linkwarden/extension, @linkwarden/mobile, @linkwarden/filesystem, @linkwarden/lib, @linkwarden/router |  |  |  | vitest | unit | vitest.config.mts:7 |  |
| tests | linkwarden |  |  | . | node, .github/scripts/test-areas.mjs, unit, $AREA, --, yarn, vitest, run | ci | dichiarato | .github/workflows/unit-tests.yml:37 | node .github/scripts/test-areas.mjs unit | Runs Vitest unit tests per CI matrix area (Web, Extension, Mobile, Worker and packages) without a database. |  |  |  |  | `[{"root": ".", "argv": ["yarn", "install", "--immutable"], "declared_in": ".github/actions/setup/action.yml:25"}, {"root": ".", "argv": ["yarn", "prisma:generate"], "declared_in": ".github/workflows/unit-tests.yml:30"}]` | `{"env": [{"name": "AREA", "at": ".github/workflows/unit-tests.yml:35"}, {"name": "AREAS", "at": ".github/workflows/unit-tests.yml:36"}], "tools": [{"name": "node", "at": ".github/actions/setup/action.yml:15"}, {"name": "yarn", "at": "package.json:3"}]}` |  | not measured |  | yes |  |  |  |  | vitest | unit | vitest.config.mts:7 |  |
| tests | linkwarden |  |  | . | node, .github/scripts/test-areas.mjs, integration, $AREA, --, yarn, vitest, run | ci | dichiarato | .github/workflows/integration-tests.yml:55 | node .github/scripts/test-areas.mjs integration | Runs Vitest database integration tests (*.integration.test.ts across web, worker, and packages/lib) against PostgreSQL 16 in CI. |  |  |  |  | `[{"root": ".", "argv": ["yarn", "install", "--immutable"], "declared_in": ".github/actions/setup/action.yml:25"}, {"root": ".", "argv": ["yarn", "prisma:generate"], "declared_in": ".github/workflows/integration-tests.yml:48"}, {"root": ".", "argv": ["yarn", "prisma:deploy"], "declared_in": ".github/workflows/integration-tests.yml:49"}]` | `{"services": [{"name": "Postgres", "at": ".github/workflows/integration-tests.yml:22"}], "env": [{"name": "DATABASE_URL", "at": ".github/workflows/integration-tests.yml:35"}, {"name": "NEXTAUTH_SECRET", "at": ".github/workflows/integration-tests.yml:36"}, {"name": "NEXTAUTH_URL", "at": ".github/workflows/integration-tests.yml:37"}, {"name": "AREA", "at": ".github/workflows/integration-tests.yml:53"}, {"name": "AREAS", "at": ".github/workflows/integration-tests.yml:54"}], "tools": [{"name": "node", "at": ".github/actions/setup/action.yml:15"}, {"name": "yarn", "at": "package.json:3"}]}` |  | not measured |  | yes |  |  |  |  | vitest | integration | vitest.config.mts:7 |  |
| prepares | @linkwarden/web |  |  | apps/web | playwright, install, --with-deps, chromium | project | dichiarato | apps/web/package.json:16 | "postinstall": "playwright install --with-deps chromium" | Installs Playwright's Chromium browser binary and OS library dependencies for E2E testing and worker preservation. |  |  |  |  |  | `{"tools": [{"name": "playwright", "at": "apps/web/package.json:71"}]}` | Skipped when PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 (Dockerfile:18, .github/actions/setup/action.yml:24). | not measured |  |  | @linkwarden/web, @linkwarden/worker |  |  |  |  |  |  |  |
| prepares | @linkwarden/web |  |  | . | node, apps/web/e2e/support/mail-sink.mjs, 2525, $RUNNER_TEMP/mail | ci | dichiarato | .github/workflows/e2e-tests.yml:70 | node apps/web/e2e/support/mail-sink.mjs 2525 | Starts the local SMTP mail sink on 127.0.0.1:2525 capturing verification and reset emails to disk for email E2E tests. |  |  |  |  |  | `{"tools": [{"name": "node", "at": ".github/actions/setup/action.yml:15"}]}` | Also documented with optional HTTP reader port 2526 for mobile Maestro email flows at apps/mobile/.maestro/README.md:68. | not measured |  | yes |  |  |  |  |  |  |  |  |
| prepares | @linkwarden/web |  |  | . | node, apps/web/e2e/support/oidc-provider.mjs, 3999 | ci | dichiarato | .github/workflows/e2e-tests.yml:71 | node apps/web/e2e/support/oidc-provider.mjs 3999 | Starts the local mock OpenID Connect provider on 127.0.0.1:3999 for OIDC pre-hijacking and session E2E tests. |  |  |  |  |  | `{"tools": [{"name": "node", "at": ".github/actions/setup/action.yml:15"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| starts | @linkwarden/web | Web application |  | apps/web | next, dev | project | dichiarato | apps/web/package.json:10 | "dev": "next dev" | Starts the Next.js Pages Router development server serving the web UI and /api/v1 + /api/v2 routes on port 3000. |  | 3000 | docker-compose.yml:15 | web | `[{"root": "packages/prisma", "argv": ["prisma", "generate"], "declared_in": "packages/prisma/package.json:11"}, {"root": "packages/prisma", "argv": ["prisma", "migrate", "deploy"], "declared_in": "packages/prisma/package.json:12"}]` | `{"services": [{"name": "Postgres", "at": "packages/prisma/schema.prisma:6"}], "env": [{"name": "DATABASE_URL", "at": "packages/prisma/schema.prisma:7"}, {"name": "NEXTAUTH_URL", "at": "apps/web/pages/api/v1/auth/[...nextauth].ts:55"}, {"name": "NEXTAUTH_SECRET", "at": "apps/web/lib/api/controllers/session/createSession.ts:38"}]}` | Normally invoked through root yarn web:dev so dotenv loads the root .env file (AGENTS.md:58). | not measured |  |  |  |  |  |  |  |  |  |  |
| starts | @linkwarden/web | Web application |  | apps/web | next, start | project | dichiarato | apps/web/package.json:11 | "start": "next start" | Serves the built Next.js production web application and REST API on port 3000. |  | 3000 | Dockerfile:97 | web | `[{"root": "apps/web", "argv": ["next", "build"], "declared_in": "apps/web/package.json:12"}]` | `{"services": [{"name": "Postgres", "at": "packages/prisma/schema.prisma:6"}], "env": [{"name": "DATABASE_URL", "at": "packages/prisma/schema.prisma:7"}, {"name": "NEXTAUTH_URL", "at": "apps/web/pages/api/v1/auth/[...nextauth].ts:55"}, {"name": "NEXTAUTH_SECRET", "at": "apps/web/lib/api/controllers/session/createSession.ts:38"}]}` |  | not measured |  |  |  | Dockerfile:99 |  |  |  |  |  |  |
| builds | @linkwarden/web |  |  | apps/web | next, build | project | dichiarato | apps/web/package.json:12 | "build": "next build" | Compiles the Next.js web application and API routes into apps/web/.next. |  |  |  |  | `[{"root": "packages/prisma", "argv": ["prisma", "generate"], "declared_in": "packages/prisma/package.json:11"}]` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | @linkwarden/web | Web application |  | apps/web | playwright, test, e2e | project | dichiarato | apps/web/package.json:14 | "e2e": "playwright test e2e" | Runs the Playwright browser E2E test suite under apps/web/e2e against a running Linkwarden web server. |  | 3000 | apps/web/playwright.config.ts:24 | web | `[{"root": "apps/web", "argv": ["playwright", "install", "--with-deps", "chromium"], "declared_in": "apps/web/package.json:16"}, {"root": ".", "argv": ["dotenv", "--", "yarn", "workspace", "@linkwarden/web", "start"], "declared_in": "package.json:13"}]` | `{"services": [{"name": "Postgres", "at": "packages/prisma/schema.prisma:6"}], "env": [{"name": "E2E_BASE_URL", "at": "apps/web/playwright.config.ts:24"}, {"name": "TEST_USERNAME", "at": "apps/web/e2e/tests/global/setup.dashboard.ts:6"}, {"name": "TEST_PASSWORD", "at": "apps/web/e2e/tests/global/setup.dashboard.ts:7"}]}` |  | not measured |  |  |  |  |  |  | playwright | ui | apps/web/playwright.config.ts:9 |  |
| tests | @linkwarden/web | Web application |  | . | yarn, workspace, @linkwarden/web, playwright, test | ci | dichiarato | .github/workflows/e2e-tests.yml:106 | yarn workspace @linkwarden/web playwright test | Runs the CI web Playwright E2E areas (Login, Permissions, Search and no-email, Imports) via test-areas.mjs. |  | 3000 | .github/workflows/e2e-tests.yml:42 | web | `[{"root": ".", "argv": ["yarn", "install", "--immutable"], "declared_in": ".github/actions/setup/action.yml:25"}, {"root": ".", "argv": ["yarn", "prisma:generate"], "declared_in": ".github/workflows/e2e-tests.yml:63"}, {"root": ".", "argv": ["yarn", "prisma:deploy"], "declared_in": ".github/workflows/e2e-tests.yml:64"}, {"root": ".", "argv": ["yarn", "web:start"], "declared_in": ".github/workflows/e2e-tests.yml:88"}]` | `{"services": [{"name": "Postgres", "at": ".github/workflows/e2e-tests.yml:26"}], "env": [{"name": "DATABASE_URL", "at": ".github/workflows/e2e-tests.yml:39"}, {"name": "NEXTAUTH_SECRET", "at": ".github/workflows/e2e-tests.yml:40"}, {"name": "NEXTAUTH_URL", "at": ".github/workflows/e2e-tests.yml:41"}, {"name": "E2E_BASE_URL", "at": ".github/workflows/e2e-tests.yml:42"}, {"name": "TEST_USERNAME", "at": ".github/workflows/e2e-tests.yml:43"}, {"name": "TEST_PASSWORD", "at": ".github/workflows/e2e-tests.yml:44"}]}` |  | not measured |  |  |  |  |  |  | playwright | ui | apps/web/playwright.config.ts:9 |  |
| tests | @linkwarden/web | Web application |  | . | yarn, workspace, @linkwarden/web, playwright, test, --project=chromium email | ci | dichiarato | .github/workflows/e2e-tests.yml:107 | --project="chromium email" | Runs the CI Playwright email verification, password reset, and OIDC pre-hijacking E2E suite against the local mail sink and mock OIDC provider. |  | 3000 | .github/workflows/e2e-tests.yml:42 | web | `[{"root": ".", "argv": ["yarn", "install", "--immutable"], "declared_in": ".github/actions/setup/action.yml:25"}, {"root": ".", "argv": ["yarn", "prisma:generate"], "declared_in": ".github/workflows/e2e-tests.yml:63"}, {"root": ".", "argv": ["yarn", "prisma:deploy"], "declared_in": ".github/workflows/e2e-tests.yml:64"}, {"root": ".", "argv": ["node", "apps/web/e2e/support/mail-sink.mjs", "2525", "$RUNNER_TEMP/mail"], "declared_in": ".github/workflows/e2e-tests.yml:70"}, {"root": ".", "argv": ["node", "apps/web/e2e/support/oidc-provider.mjs", "3999"], "declared_in": ".github/workflows/e2e-tests.yml:71"}, {"root": ".", "argv": ["yarn", "web:start"], "declared_in": ".github/workflows/e2e-tests.yml:88"}]` | `{"services": [{"name": "Postgres", "at": ".github/workflows/e2e-tests.yml:26"}], "env": [{"name": "DATABASE_URL", "at": ".github/workflows/e2e-tests.yml:39"}, {"name": "NEXTAUTH_SECRET", "at": ".github/workflows/e2e-tests.yml:40"}, {"name": "NEXTAUTH_URL", "at": ".github/workflows/e2e-tests.yml:41"}, {"name": "E2E_BASE_URL", "at": ".github/workflows/e2e-tests.yml:42"}, {"name": "E2E_MAIL_DIR", "at": ".github/workflows/e2e-tests.yml:74"}, {"name": "E2E_OIDC_URL", "at": ".github/workflows/e2e-tests.yml:75"}, {"name": "EMAIL_FROM", "at": ".github/workflows/e2e-tests.yml:76"}, {"name": "EMAIL_SERVER", "at": ".github/workflows/e2e-tests.yml:77"}, {"name": "NEXT_PUBLIC_EMAIL_PROVIDER", "at": ".github/workflows/e2e-tests.yml:78"}, {"name": "NEXT_PUBLIC_OIDC_ENABLED", "at": ".github/workflows/e2e-tests.yml:79"}, {"name": "OIDC_CLIENT_ID", "at": ".github/workflows/e2e-tests.yml:80"}, {"name": "OIDC_CLIENT_SECRET", "at": ".github/workflows/e2e-tests.yml:81"}, {"name": "OIDC_WELLKNOWN_URL", "at": ".github/workflows/e2e-tests.yml:82"}]}` |  | not measured |  |  |  |  |  |  | playwright | ui | apps/web/playwright.config.ts:57 |  |
| tests | @linkwarden/web |  |  | . | yarn, vitest, run, apps/web | convention | dichiarato | vitest.config.mts:7 | export default defineConfig({ | Runs colocated Vitest unit and API integration tests under apps/web. |  |  |  |  | `[{"root": ".", "argv": ["yarn", "workspace", "@linkwarden/prisma", "generate"], "declared_in": "package.json:21"}]` |  | CI splits non-integration files into the Web unit area and *.integration.test.ts files into the Database integration area via .github/scripts/test-areas.mjs:29. | not measured |  |  |  |  |  |  | vitest | unit |  | apps/web/lib/api/verifyByCredentials.test.ts:1, apps/web/pages/api/v1/config/index.test.ts:1 |
| prepares | @linkwarden/worker |  |  | . | cargo, install, --locked, monolith@${MONOLITH_VERSION} | project | dichiarato | Dockerfile:6 | cargo install --locked monolith@ | Compiles and installs the Rust monolith CLI (2.11.7) used by the worker to create single-file HTML webpage archives. |  |  |  |  |  | `{"tools": [{"name": "rust", "at": "Dockerfile:4"}]}` |  | not measured |  | yes |  |  |  |  |  |  |  |  |
| prepares | @linkwarden/worker |  |  | . | playwright, install, --with-deps, chromium-headless-shell | project | dichiarato | Dockerfile:83 | playwright install --with-deps chromium-headless-shell | Installs Playwright's minimal Chromium headless shell and OS libraries for background webpage archival inside the container. |  |  |  |  |  | `{"env": [{"name": "PLAYWRIGHT_BROWSERS_PATH", "at": "Dockerfile:54"}], "tools": [{"name": "playwright", "at": "apps/worker/package.json:31"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| starts | @linkwarden/worker |  |  | apps/worker | tsx, watch, index.ts | project | dichiarato | apps/worker/package.json:8 | "dev": "tsx watch index.ts" | Starts the headless background archival, AI-tagging, indexing, and RSS polling worker supervisor in watch mode. |  |  |  |  | `[{"root": "packages/prisma", "argv": ["prisma", "generate"], "declared_in": "packages/prisma/package.json:11"}, {"root": "packages/prisma", "argv": ["prisma", "migrate", "deploy"], "declared_in": "packages/prisma/package.json:12"}]` | `{"services": [{"name": "Postgres", "at": "packages/prisma/schema.prisma:6"}, {"name": "Meilisearch", "at": "packages/lib/meilisearchClient.ts:6"}], "env": [{"name": "DATABASE_URL", "at": "packages/prisma/schema.prisma:7"}], "tools": [{"name": "monolith", "at": "apps/worker/lib/preservationScheme/handleMonolith.ts:68"}]}` | Runs headless with no listening port; normally launched via root yarn worker:dev so .env is loaded. | not measured |  |  |  |  |  |  |  |  |  |  |
| starts | @linkwarden/worker |  |  | apps/worker | tsx, index.ts | project | dichiarato | apps/worker/package.json:9 | "start": "tsx index.ts" | Starts the headless worker supervisor (apps/worker/index.ts), which spawns and auto-restarts worker.ts. |  |  |  |  | `[{"root": "packages/prisma", "argv": ["prisma", "generate"], "declared_in": "packages/prisma/package.json:11"}, {"root": "packages/prisma", "argv": ["prisma", "migrate", "deploy"], "declared_in": "packages/prisma/package.json:12"}]` | `{"services": [{"name": "Postgres", "at": "packages/prisma/schema.prisma:6"}], "env": [{"name": "DATABASE_URL", "at": "packages/prisma/schema.prisma:7"}], "tools": [{"name": "monolith", "at": "apps/worker/lib/preservationScheme/handleMonolith.ts:68"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| starts | @linkwarden/worker |  | Dockerfile | apps/worker | exec, tsx, worker.ts | project | dichiarato | Dockerfile:99 | exec tsx worker.ts | Runs the headless background worker directly (bypassing the index.ts supervisor) under concurrently in the production container. |  |  |  |  |  | `{"services": [{"name": "Postgres", "at": "docker-compose.yml:19"}], "env": [{"name": "DATABASE_URL", "at": "docker-compose.yml:11"}], "tools": [{"name": "monolith", "at": "Dockerfile:59"}]}` |  | not measured |  | yes |  |  |  |  |  |  |  |  |
| tests | @linkwarden/worker |  |  | . | yarn, vitest, run, apps/worker/workers/linkIndexing.test.ts | convention | dichiarato | vitest.config.mts:7 | export default defineConfig({ | Runs the worker's Vitest unit tests (covered by the Worker and packages CI area). |  |  |  |  | `[{"root": ".", "argv": ["yarn", "workspace", "@linkwarden/prisma", "generate"], "declared_in": "package.json:21"}]` |  |  | not measured |  |  |  |  |  |  | vitest | unit |  | apps/worker/workers/linkIndexing.test.ts:1 |
| tests | @linkwarden/worker |  |  | . | yarn, vitest, run, apps/worker/lib | convention | dichiarato | vitest.config.mts:7 | export default defineConfig({ | Runs the worker's PostgreSQL and SSRF/archival Vitest integration tests (covered by the Database CI area). |  |  |  |  | `[{"root": ".", "argv": ["yarn", "workspace", "@linkwarden/prisma", "generate"], "declared_in": "package.json:21"}, {"root": ".", "argv": ["dotenv", "--", "yarn", "workspace", "@linkwarden/prisma", "deploy"], "declared_in": "package.json:19"}]` | `{"services": [{"name": "Postgres", "at": "packages/prisma/schema.prisma:6"}], "env": [{"name": "DATABASE_URL", "at": "packages/prisma/schema.prisma:7"}]}` |  | not measured |  |  |  |  |  |  | vitest | integration |  | apps/worker/lib/archiveHandler.integration.test.ts:1, apps/worker/lib/autoTagLink.integration.test.ts:1, apps/worker/lib/protectPageRequests.integration.test.ts:1 |
| prepares | @linkwarden/extension |  |  | apps/extension | yarn, playwright, install, chromium | project | dichiarato | apps/extension/README.md:79 | yarn playwright install chromium | Installs Playwright's Chromium binary required for loading the unpacked MV3 extension in E2E tests. |  |  |  |  |  |  |  | not measured |  |  |  |  | yes |  |  |  |  |  |
| starts | @linkwarden/extension | Browser extension |  | apps/extension | vite, build, --watch | project | dichiarato | apps/extension/package.json:10 | "dev": "vite build --watch" | Rebuilds the unpacked Chrome/Firefox browser extension bundle into apps/extension/dist on source changes. |  |  |  | web |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| starts | @linkwarden/extension | Browser extension |  | apps/extension | yarn, build, &&, concurrently, -k, -n, build,chrome, -c, blue,green, vite build --watch, web-ext run --target chromium --source-dir dist | project | dichiarato | apps/extension/package.json:7 | "dev:chrome": | Builds the extension, watches for edits, and launches Chromium with dist/ loaded for live development. |  |  |  | web |  |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |
| starts | @linkwarden/extension | Browser extension |  | apps/extension | yarn, build, &&, concurrently, -k, -n, build,firefox, -c, blue,magenta, vite build --watch, web-ext run --target firefox-desktop --source-dir dist | project | dichiarato | apps/extension/package.json:8 | "dev:firefox": | Builds the extension, watches for edits, and launches Firefox desktop with dist/ loaded for live development. |  |  |  | web |  |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |
| starts | @linkwarden/extension | Browser extension |  | apps/extension | vite, preview | project | dichiarato | apps/extension/package.json:15 | "preview": "vite preview" | Serves the built Vite extension pages locally for preview. |  |  |  | web |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | @linkwarden/extension |  |  | apps/extension | tsc, &&, vite, build | project | dichiarato | apps/extension/package.json:11 | "build": "tsc && vite build" | Type-checks and bundles the Chrome and Firefox MV3 browser extension into apps/extension/dist. |  |  |  |  |  |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |
| builds | @linkwarden/extension |  |  | apps/extension | yarn, build | ci | dichiarato | .github/workflows/extension-build.yml:65 | run: yarn build | CI build step packaging the Chrome and Firefox extension artifacts. |  |  |  |  | `[{"root": ".", "argv": ["corepack", "enable"], "declared_in": ".github/workflows/extension-build.yml:59"}, {"root": ".", "argv": ["yarn", "install", "--immutable", "--mode=skip-build"], "declared_in": ".github/workflows/extension-build.yml:62"}]` |  |  | not measured |  |  |  | .github/workflows/extension-build.yml:117 |  |  |  |  |  |  |
| builds | @linkwarden/extension |  |  | apps/extension | tsc, &&, EXT_TARGET=safari, vite, build, --outDir, dist-safari, &&, cp, public/*.png, dist-safari/, &&, node, scripts/safari-next-steps.mjs | project | dichiarato | apps/extension/package.json:9 | "build:safari": | Type-checks and builds the Safari web extension bundle into apps/extension/dist-safari and syncs version.xcconfig. |  |  |  |  |  | `{"env": [{"name": "EXT_TARGET", "at": "apps/extension/manifest.config.ts:130"}]}` |  | not measured |  | yes |  |  |  |  |  |  |  |  |
| builds | @linkwarden/extension |  |  | apps/extension | yarn, build:safari | ci | dichiarato | .github/workflows/extension-build.yml:212 | run: yarn build:safari | CI build step generating the Safari web extension resources before Xcode archives the macOS container app. |  |  |  |  | `[{"root": ".", "argv": ["corepack", "enable"], "declared_in": ".github/workflows/extension-build.yml:206"}, {"root": ".", "argv": ["yarn", "install", "--immutable", "--mode=skip-build"], "declared_in": ".github/workflows/extension-build.yml:209"}]` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | @linkwarden/extension |  |  | . | yarn, vitest, run, apps/extension | project | dichiarato | apps/extension/README.md:73 | yarn vitest run apps/extension | Runs the browser extension's Vitest unit tests using @webext-core/fake-browser. |  |  |  |  |  |  |  | not measured |  |  |  |  | yes |  | vitest | unit | vitest.config.mts:7 |  |
| tests | @linkwarden/extension | Browser extension |  | apps/extension | yarn, build, &&, playwright, test | project | dichiarato | apps/extension/package.json:16 | "e2e": "yarn build && playwright test" | Builds the extension and runs Playwright Chromium E2E tests for the popup and options screens against a live Linkwarden server. |  | 3000 | apps/extension/playwright.config.ts:19 | web | `[{"root": ".", "argv": ["dotenv", "--", "yarn", "workspace", "@linkwarden/web", "start"], "declared_in": "package.json:13"}]` | `{"env": [{"name": "E2E_BASE_URL", "at": "apps/extension/playwright.config.ts:19"}]}` |  | not measured |  | yes |  |  |  |  | playwright | ui | apps/extension/playwright.config.ts:10 |  |
| tests | @linkwarden/extension | Browser extension |  | . | yarn, workspace, @linkwarden/extension, e2e | ci | dichiarato | .github/workflows/e2e-tests.yml:108 | yarn workspace @linkwarden/extension e2e | Runs the CI extension Playwright E2E areas (Popup and Options) via test-areas.mjs. |  | 3000 | .github/workflows/e2e-tests.yml:42 | web | `[{"root": ".", "argv": ["yarn", "install", "--immutable"], "declared_in": ".github/actions/setup/action.yml:25"}, {"root": ".", "argv": ["yarn", "prisma:generate"], "declared_in": ".github/workflows/e2e-tests.yml:63"}, {"root": ".", "argv": ["yarn", "prisma:deploy"], "declared_in": ".github/workflows/e2e-tests.yml:64"}, {"root": ".", "argv": ["yarn", "web:start"], "declared_in": ".github/workflows/e2e-tests.yml:88"}]` | `{"services": [{"name": "Postgres", "at": ".github/workflows/e2e-tests.yml:26"}], "env": [{"name": "E2E_BASE_URL", "at": ".github/workflows/e2e-tests.yml:42"}]}` |  | not measured |  |  |  |  |  |  | playwright | ui | apps/extension/playwright.config.ts:10 |  |
| starts | @linkwarden/mobile | Mobile app |  | apps/mobile | expo, start | project | dichiarato | apps/mobile/package.json:6 | "start": "expo start" | Starts the Expo Metro bundler development server for the React Native mobile app on port 8081. |  | 8081 | apps/mobile/.maestro/README.md:42 |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| starts | @linkwarden/mobile | Mobile app |  | apps/mobile | expo, run:android | project | dichiarato | apps/mobile/package.json:7 | "android": "expo run:android" | Builds and launches the Expo React Native mobile app on an Android emulator or connected Android device. |  | 8081 | apps/mobile/.maestro/README.md:42 | android |  | `{"tools": [{"name": "java", "at": "apps/mobile/.maestro/README.md:30"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| starts | @linkwarden/mobile | Mobile app |  | apps/mobile | expo, run:ios | project | dichiarato | apps/mobile/package.json:8 | "ios": "expo run:ios" | Builds and launches the Expo React Native mobile app on an iOS simulator or connected iOS device. |  | 8081 | apps/mobile/.maestro/README.md:42 | ios |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| starts | @linkwarden/mobile | Mobile app |  | apps/mobile | expo, start, --web | project | dichiarato | apps/mobile/package.json:12 | "web": "expo start --web" | Starts the Expo Metro bundler serving the mobile app in a web browser. |  | 8081 | apps/mobile/.maestro/README.md:42 | web |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | @linkwarden/mobile |  |  | apps/mobile | eas, build, -p, ios | project | dichiarato | apps/mobile/package.json:9 | "build:ios": "eas build -p ios" | Triggers an EAS build of the iOS mobile app. |  |  |  |  |  | `{"tools": [{"name": "eas-cli", "at": "apps/mobile/eas.json:3"}]}` |  | not measured |  |  |  |  |  |  |  |  | apps/mobile/eas.json:1 |  |
| builds | @linkwarden/mobile |  |  | apps/mobile | eas, build, -p, android | project | dichiarato | apps/mobile/package.json:10 | "build:android": "eas build -p android" | Triggers an EAS build of the Android mobile app bundle (AAB). |  |  |  |  |  | `{"tools": [{"name": "eas-cli", "at": "apps/mobile/eas.json:3"}]}` |  | not measured |  |  |  |  |  |  |  |  | apps/mobile/eas.json:1 |  |
| builds | @linkwarden/mobile |  |  | apps/mobile | eas, build, -p, android, -e, apk | project | dichiarato | apps/mobile/package.json:11 | "build:apk": "eas build -p android -e apk" | Triggers an EAS build of a sideloadable Android APK using the apk profile. |  |  |  |  |  | `{"tools": [{"name": "eas-cli", "at": "apps/mobile/eas.json:3"}]}` |  | not measured |  |  |  |  |  |  |  |  | apps/mobile/eas.json:7 |  |
| builds | @linkwarden/mobile |  |  | apps/mobile | eas, build, --platform, ios, --profile, production, --local, --non-interactive, --output, build.ipa | ci | dichiarato | .github/workflows/mobile-release.yml:69 | eas build | Builds the signed production iOS IPA locally on a macOS CI runner via EAS CLI. |  |  |  |  | `[{"root": ".", "argv": ["corepack", "enable"], "declared_in": ".github/workflows/mobile-release.yml:53"}, {"root": ".", "argv": ["yarn", "install", "--immutable"], "declared_in": ".github/workflows/mobile-release.yml:64"}]` | `{"env": [{"name": "EXPO_TOKEN", "at": ".github/workflows/mobile-release.yml:61"}], "tools": [{"name": "eas-cli", "at": ".github/workflows/mobile-release.yml:60"}]}` |  | not measured |  |  |  |  |  |  |  |  | apps/mobile/eas.json:23 |  |
| builds | @linkwarden/mobile |  |  | apps/mobile | eas, build, --platform, android, --profile, production, --local, --non-interactive, --output, build.aab | ci | dichiarato | .github/workflows/mobile-release.yml:132 | eas build | Builds the signed production Android AAB locally on an Ubuntu CI runner via EAS CLI. |  |  |  |  | `[{"root": ".", "argv": ["corepack", "enable"], "declared_in": ".github/workflows/mobile-release.yml:116"}, {"root": ".", "argv": ["yarn", "install", "--immutable"], "declared_in": ".github/workflows/mobile-release.yml:127"}]` | `{"env": [{"name": "EXPO_TOKEN", "at": ".github/workflows/mobile-release.yml:124"}], "tools": [{"name": "java", "at": ".github/workflows/mobile-release.yml:113"}, {"name": "eas-cli", "at": ".github/workflows/mobile-release.yml:123"}]}` |  | not measured |  |  |  |  |  |  |  |  | apps/mobile/eas.json:23 |  |
| builds | @linkwarden/mobile |  |  | apps/mobile | eas, build, --platform, android, --profile, apk, --local, --non-interactive, --output, build.apk | ci | dichiarato | .github/workflows/mobile-release.yml:195 | eas build | Builds the standalone production Android APK locally on an Ubuntu CI runner via EAS CLI. |  |  |  |  | `[{"root": ".", "argv": ["corepack", "enable"], "declared_in": ".github/workflows/mobile-release.yml:179"}, {"root": ".", "argv": ["yarn", "install", "--immutable"], "declared_in": ".github/workflows/mobile-release.yml:190"}]` | `{"env": [{"name": "EXPO_TOKEN", "at": ".github/workflows/mobile-release.yml:187"}], "tools": [{"name": "java", "at": ".github/workflows/mobile-release.yml:176"}, {"name": "eas-cli", "at": ".github/workflows/mobile-release.yml:186"}]}` |  | not measured |  |  |  |  |  |  |  |  | apps/mobile/eas.json:7 |  |
| tests | @linkwarden/mobile |  |  | apps/mobile | jest, --watchAll | project | dichiarato | apps/mobile/package.json:13 | "test": "jest --watchAll" | Declared Jest watch-mode test script using jest-expo. |  |  |  |  |  |  | CI runs apps/mobile/*.test.ts unit tests via root Vitest in the Mobile area (.github/workflows/ci.yml:30) rather than Jest. | not measured |  |  |  |  |  | yes | jest | unit |  |  |
| tests | @linkwarden/mobile |  |  | . | yarn, vitest, run, apps/mobile | convention | dichiarato | vitest.config.mts:7 | export default defineConfig({ | Runs mobile unit tests with root Vitest (the runner CI uses for the Mobile area). |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  | vitest | unit |  | apps/mobile/lib/analytics.test.ts:1, apps/mobile/components/Analytics.test.ts:1 |
| tests | @linkwarden/mobile | Mobile app |  | apps/mobile | maestro, test, .maestro | project | dichiarato | apps/mobile/package.json:14 | "e2e": "maestro test .maestro" | Runs Maestro mobile UI E2E flows on an iOS simulator or Android emulator against a local seeded Linkwarden server. |  | 3000 | apps/mobile/.maestro/README.md:14 |  | `[{"root": "packages/prisma", "argv": ["node", "./seed.js"], "declared_in": "packages/prisma/package.json:22"}, {"root": ".", "argv": ["dotenv", "--", "yarn", "workspace", "@linkwarden/web", "dev"], "declared_in": "package.json:11"}]` | `{"env": [{"name": "E2E_BASE_URL", "at": "apps/mobile/.maestro/subflows/self-hosted-server.yaml:10"}, {"name": "TEST_USERNAME", "at": "apps/mobile/.maestro/subflows/login.yaml:13"}, {"name": "TEST_PASSWORD", "at": "apps/mobile/.maestro/subflows/login.yaml:18"}], "tools": [{"name": "maestro", "at": "apps/mobile/.maestro/README.md:11"}, {"name": "java", "at": "apps/mobile/.maestro/README.md:7"}]}` | Email verification Maestro flows in .maestro/email are documented separately at apps/mobile/.maestro/README.md:74 using mail-sink.mjs with an HTTP port. | not measured |  |  |  |  |  |  | maestro | ui | apps/mobile/.maestro/subflows/login.yaml:1 |  |
| prepares | @linkwarden/prisma |  |  | packages/prisma | prisma, generate | project | dichiarato | packages/prisma/package.json:11 | "generate": "prisma generate" | Generates the Prisma Client TypeScript definitions and query runtime from schema.prisma. |  |  |  |  |  | `{"files": [{"name": "packages/prisma/schema.prisma", "at": "packages/prisma/schema.prisma:1"}]}` |  | not measured |  |  | @linkwarden/prisma, @linkwarden/web, @linkwarden/worker, @linkwarden/lib, @linkwarden/router, @linkwarden/types |  |  |  |  |  |  |  |
| prepares | @linkwarden/prisma |  |  | packages/prisma | prisma, migrate, deploy | project | dichiarato | packages/prisma/package.json:12 | "deploy": "prisma migrate deploy" | Applies all pending SQL migrations in packages/prisma/migrations/ to PostgreSQL. |  |  |  |  |  | `{"services": [{"name": "Postgres", "at": "packages/prisma/schema.prisma:6"}], "env": [{"name": "DATABASE_URL", "at": "packages/prisma/schema.prisma:7"}]}` |  | not measured |  |  | @linkwarden/prisma, @linkwarden/web, @linkwarden/worker |  |  |  |  |  |  |  |
| prepares | @linkwarden/prisma |  | Dockerfile | . | prisma, migrate, deploy, --schema=/data/packages/prisma/schema.prisma | project | dichiarato | Dockerfile:99 | prisma migrate deploy --schema=/data/packages/prisma/schema.prisma | Applies pending Prisma migrations at container startup before starting web and worker. |  |  |  |  |  | `{"services": [{"name": "Postgres", "at": "docker-compose.yml:19"}], "env": [{"name": "DATABASE_URL", "at": "docker-compose.yml:11"}]}` |  | not measured |  |  | @linkwarden/prisma, @linkwarden/web, @linkwarden/worker |  |  |  |  |  |  |  |
| prepares | @linkwarden/prisma |  |  | packages/prisma | prisma, migrate, dev | project | dichiarato | packages/prisma/package.json:13 | "dev": "prisma migrate dev" | Creates and applies a new Prisma schema migration interactively during local development. |  |  |  |  |  | `{"services": [{"name": "Postgres", "at": "packages/prisma/schema.prisma:6"}], "env": [{"name": "DATABASE_URL", "at": "packages/prisma/schema.prisma:7"}]}` |  | not measured |  |  |  |  |  | yes |  |  |  |  |
| prepares | @linkwarden/prisma |  |  | packages/prisma | node, ./seed.js | project | dichiarato | packages/prisma/package.json:22 | "seed": "node ./seed.js" | Seeds PostgreSQL with sample users (user1, user2, user3), collections, tags, and links (invoked via prisma db seed). |  |  |  |  | `[{"root": "packages/prisma", "argv": ["prisma", "migrate", "deploy"], "declared_in": "packages/prisma/package.json:12"}]` | `{"services": [{"name": "Postgres", "at": "packages/prisma/schema.prisma:6"}], "env": [{"name": "DATABASE_URL", "at": "packages/prisma/schema.prisma:7"}]}` |  | not measured |  |  | @linkwarden/prisma, @linkwarden/web, @linkwarden/mobile |  |  |  |  |  |  |  |
| starts | @linkwarden/prisma |  |  | packages/prisma | prisma, studio | project | dichiarato | packages/prisma/package.json:14 | "studio": "prisma studio" | Opens Prisma Studio browser UI to inspect and edit PostgreSQL rows. |  |  |  | web |  | `{"services": [{"name": "Postgres", "at": "packages/prisma/schema.prisma:6"}], "env": [{"name": "DATABASE_URL", "at": "packages/prisma/schema.prisma:7"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | @linkwarden/filesystem |  |  | . | yarn, vitest, run, packages/filesystem | convention | dichiarato | vitest.config.mts:7 | export default defineConfig({ | Runs Vitest unit tests for the local filesystem and S3 storage abstraction. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  | vitest | unit |  | packages/filesystem/removeFile.test.ts:1, packages/filesystem/s3Client.test.ts:1 |
| tests | @linkwarden/lib |  |  | . | yarn, vitest, run, packages/lib | convention | dichiarato | vitest.config.mts:7 | export default defineConfig({ | Runs Vitest unit tests (and rssHandler.integration.test.ts when DATABASE_URL is set) for shared utilities. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  | vitest | unit |  | packages/lib/ssrf.test.ts:1, packages/lib/transporter.test.ts:1, packages/lib/rssHandler.integration.test.ts:1 |
| tests | @linkwarden/router |  |  | . | yarn, vitest, run, packages/router | convention | dichiarato | vitest.config.mts:7 | export default defineConfig({ | Runs Vitest unit tests for shared TanStack Query router hooks. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  | vitest | unit |  | packages/router/user.test.ts:1 |
| builds | Linkwarden for Safari |  |  | . | xcodebuild, archive, -project, apps/extension/safari/Linkwarden/Linkwarden.xcodeproj, -scheme, Linkwarden, -configuration, Release, -destination, generic/platform=macOS, -archivePath, $RUNNER_TEMP/Linkwarden.xcarchive, -authenticationKeyPath, $RUNNER_TEMP/asc.p8, -authenticationKeyID, $ASC_KEY_ID, -authenticationKeyIssuerID, $ASC_ISSUER_ID, -allowProvisioningUpdates, CURRENT_PROJECT_VERSION=$((GITHUB_RUN_NUMBER * 100 + GITHUB_RUN_ATTEMPT)) | ci | dichiarato | .github/workflows/extension-build.yml:260 | xcodebuild archive | Archives and signs the macOS Safari container app and embedded Linkwarden Extension target for App Store Connect. |  |  |  |  | `[{"root": ".", "argv": ["corepack", "enable"], "declared_in": ".github/workflows/extension-build.yml:206"}, {"root": ".", "argv": ["yarn", "install", "--immutable", "--mode=skip-build"], "declared_in": ".github/workflows/extension-build.yml:209"}, {"root": "apps/extension", "argv": ["yarn", "build:safari"], "declared_in": ".github/workflows/extension-build.yml:212"}]` | `{"env": [{"name": "APPLE_DIST_CERT_P12", "at": ".github/workflows/extension-build.yml:220"}, {"name": "APPLE_INSTALLER_CERT_P12", "at": ".github/workflows/extension-build.yml:221"}, {"name": "APPLE_CERT_PASSWORD", "at": ".github/workflows/extension-build.yml:222"}, {"name": "ASC_KEY_P8", "at": ".github/workflows/extension-build.yml:223"}, {"name": "ASC_KEY_ID", "at": ".github/workflows/extension-build.yml:257"}, {"name": "ASC_ISSUER_ID", "at": ".github/workflows/extension-build.yml:258"}], "tools": [{"name": "xcodebuild", "at": ".github/workflows/extension-build.yml:260"}]}` |  | not measured |  | yes | Linkwarden Extension |  |  |  |  |  |  |  |
| starts | Linkwarden for Safari | Safari macOS wrapper |  | apps/extension | open, safari/Linkwarden/Linkwarden.xcodeproj | project | dichiarato | apps/extension/scripts/safari-next-steps.mjs:5 | open safari/Linkwarden/Linkwarden.xcodeproj | Opens the Safari Xcode project so the developer can build and run Linkwarden for Safari.app (Cmd+R) on macOS. |  |  |  | desktop | `[{"root": "apps/extension", "argv": ["tsc", "&&", "EXT_TARGET=safari", "vite", "build", "--outDir", "dist-safari", "&&", "cp", "public/*.png", "dist-safari/", "&&", "node", "scripts/safari-next-steps.mjs"], "declared_in": "apps/extension/package.json:9"}]` |  |  | not measured |  |  |  |  | yes | yes |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | env | port | port_in | surface | before | needs | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | @linkwarden/web | Web application | apps/web | next, dev | proposal | proposto | Starts the Next.js development server with the Node.js inspector enabled on port 9229. | No debug configuration is declared in the repository; NODE_OPTIONS=--inspect next dev is the documented Next.js/Node.js convention for attaching a debugger. | `{"NODE_OPTIONS": "--inspect"}` | 3000 | docker-compose.yml:15 | web | `[{"root": "packages/prisma", "argv": ["prisma", "generate"], "declared_in": "packages/prisma/package.json:11"}, {"root": "packages/prisma", "argv": ["prisma", "migrate", "deploy"], "declared_in": "packages/prisma/package.json:12"}]` | `{"services": [{"name": "Postgres", "at": "packages/prisma/schema.prisma:6"}], "env": [{"name": "DATABASE_URL", "at": "packages/prisma/schema.prisma:7"}, {"name": "NEXTAUTH_URL", "at": "apps/web/pages/api/v1/auth/[...nextauth].ts:55"}, {"name": "NEXTAUTH_SECRET", "at": "apps/web/lib/api/controllers/session/createSession.ts:38"}]}` | apps/web/package.json:10, apps/web/package.json:65 | not measured |
| debug | @linkwarden/worker |  | apps/worker | tsx, --inspect, worker.ts | proposal | proposto | Starts the headless background worker directly under Node's V8 inspector. | No debug command is declared; tsx forwards Node's --inspect flag, and targeting worker.ts directly avoids attaching to the index.ts respawn supervisor. |  |  |  |  | `[{"root": "packages/prisma", "argv": ["prisma", "generate"], "declared_in": "packages/prisma/package.json:11"}]` | `{"services": [{"name": "Postgres", "at": "packages/prisma/schema.prisma:6"}], "env": [{"name": "DATABASE_URL", "at": "packages/prisma/schema.prisma:7"}]}` | apps/worker/package.json:9, apps/worker/worker.ts:11, Dockerfile:99 | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DATABASE_URL | PostgreSQL connection URI (carrying credentials) used by Prisma migrations, web API, worker, and integration tests. | yes | @linkwarden/prisma, @linkwarden/web, @linkwarden/worker | starts, prepares, tests | packages/prisma/schema.prisma:7, apps/web/lib/api/controllers/migration/importConnections.integration.test.ts:27 | yes |  | `[{"where": "template", "at": ".env.sample:8", "how": "empty"}, {"where": "compose", "at": "docker-compose.yml:11", "how": "reference"}, {"where": "ci", "at": ".github/workflows/integration-tests.yml:35", "how": "literal"}, {"where": "ci", "at": ".github/workflows/e2e-tests.yml:39", "how": "literal"}]` |  |
| POSTGRES_PASSWORD | PostgreSQL password read by the postgres:16-alpine container and interpolated into DATABASE_URL in docker-compose.yml. | yes |  | starts, tests | docker-compose.yml:4, docker-compose.yml:11 | yes |  | `[{"where": "template", "at": ".env.sample:11", "how": "empty"}, {"where": "ci", "at": ".github/workflows/integration-tests.yml:25", "how": "literal"}, {"where": "ci", "at": ".github/workflows/e2e-tests.yml:29", "how": "literal"}]` |  |
| NEXTAUTH_SECRET | Secret key used by NextAuth and API token handlers to sign and encrypt JWT sessions and bearer tokens. | yes | @linkwarden/web | starts, builds, tests | apps/web/lib/api/controllers/session/createSession.ts:38, apps/web/lib/api/controllers/tokens/postToken.ts:72 | yes |  | `[{"where": "template", "at": ".env.sample:4", "how": "empty"}, {"where": "ci", "at": ".github/workflows/build.yml:13", "how": "literal"}, {"where": "ci", "at": ".github/workflows/integration-tests.yml:36", "how": "literal"}, {"where": "ci", "at": ".github/workflows/e2e-tests.yml:40", "how": "literal"}]` |  |
| NEXTAUTH_URL | Canonical base URL of the NextAuth API (e.g., http://localhost:3000/api/v1/auth) determining cookie security and callback URLs. | no | @linkwarden/web | starts, builds, tests | apps/web/pages/api/v1/auth/[...nextauth].ts:55, apps/web/lib/api/setSessionCookie.ts:8, apps/web/lib/api/sendInvitationRequest.ts:43 | yes |  | `[{"where": "template", "at": ".env.sample:3", "how": "literal"}, {"where": "ci", "at": ".github/workflows/build.yml:14", "how": "literal"}, {"where": "ci", "at": ".github/workflows/integration-tests.yml:37", "how": "literal"}, {"where": "ci", "at": ".github/workflows/e2e-tests.yml:41", "how": "literal"}]` |  |
| STORAGE_FOLDER | Local directory relative to the repo root where preserved archive files and avatars are stored when S3 is not configured (defaults to data). | no | @linkwarden/filesystem, @linkwarden/web, @linkwarden/worker | starts, tests | packages/filesystem/createFile.ts:50, packages/filesystem/readFile.ts:81 | no | packages/filesystem/createFile.ts:50 | `[{"where": "template", "at": ".env.sample:15", "how": "empty"}]` |  |
| SPACES_ENDPOINT | Endpoint URL for AWS S3 or S3-compatible object storage. | no | @linkwarden/filesystem, @linkwarden/web, @linkwarden/worker | starts | packages/filesystem/s3Client.ts:5 | no |  | `[{"where": "template", "at": ".env.sample:92", "how": "empty"}]` | S3-compatible object storage |
| SPACES_REGION | Region identifier for the S3-compatible bucket. | no | @linkwarden/filesystem, @linkwarden/web, @linkwarden/worker | starts | packages/filesystem/s3Client.ts:6 | no |  | `[{"where": "template", "at": ".env.sample:94", "how": "empty"}]` | S3-compatible object storage |
| SPACES_BUCKET_NAME | Target bucket name for storing preserved archives and avatars in S3. | no | @linkwarden/filesystem, @linkwarden/web, @linkwarden/worker | starts | packages/filesystem/createFile.ts:36 | no |  | `[{"where": "template", "at": ".env.sample:93", "how": "empty"}]` | S3-compatible object storage |
| SPACES_KEY | Access key ID for S3-compatible object storage. | yes | @linkwarden/filesystem, @linkwarden/web, @linkwarden/worker | starts | packages/filesystem/s3Client.ts:7 | no |  | `[{"where": "template", "at": ".env.sample:90", "how": "empty"}]` | S3-compatible object storage |
| SPACES_SECRET | Secret access key for S3-compatible object storage. | yes | @linkwarden/filesystem, @linkwarden/web, @linkwarden/worker | starts | packages/filesystem/s3Client.ts:8 | no |  | `[{"where": "template", "at": ".env.sample:91", "how": "empty"}]` | S3-compatible object storage |
| SPACES_FORCE_PATH_STYLE | When set to true, forces path-style S3 URLs for self-hosted object stores like MinIO. | no | @linkwarden/filesystem | starts | packages/filesystem/s3Client.ts:10 | no |  | `[{"where": "template", "at": ".env.sample:95", "how": "empty"}]` | path-style S3 URLs |
| MEILI_HOST | Base URL of the Meilisearch server (defaults to http://meilisearch:7700). | no | @linkwarden/lib, @linkwarden/web, @linkwarden/worker | starts | packages/lib/meilisearchClient.ts:7 | no | packages/lib/meilisearchClient.ts:7 | `[{"where": "template", "at": ".env.sample:86", "how": "empty"}]` | full-text search via Meilisearch |
| MEILI_MASTER_KEY | Master API key enabling and authenticating the Meilisearch client and compose service. | yes | @linkwarden/lib, @linkwarden/web, @linkwarden/worker | starts | packages/lib/meilisearchClient.ts:3 | no |  | `[{"where": "template", "at": ".env.sample:87", "how": "empty"}]` | full-text search via Meilisearch |
| MEILI_TIMEOUT | Meilisearch task wait timeout in milliseconds (defaults to 1000000). | no | @linkwarden/worker | starts | apps/worker/workers/linkIndexing.ts:76, apps/worker/workers/linkIndexing.ts:202 | no | apps/worker/workers/linkIndexing.ts:76 | `[{"where": "template", "at": ".env.sample:46", "how": "empty"}]` |  |
| INDEX_TAKE_COUNT | Number of links fetched per Meilisearch indexing batch (defaults to 50). | no | @linkwarden/worker | starts | apps/worker/workers/linkIndexing.ts:7 | no | apps/worker/workers/linkIndexing.ts:7 | `[{"where": "template", "at": ".env.sample:45", "how": "empty"}]` |  |
| NEXT_PUBLIC_EMAIL_PROVIDER | Enables email-verification enforcement and email-based UI flows when set to true. | no | @linkwarden/web, @linkwarden/worker | starts, tests | apps/web/lib/api/verifyUser.ts:51, apps/web/pages/api/v1/config/index.ts:24, apps/worker/lib/getLinkBatchFairly.ts:72 | no |  | `[{"where": "template", "at": ".env.sample:98", "how": "empty"}, {"where": "ci", "at": ".github/workflows/e2e-tests.yml:78", "how": "literal"}]` | email verification and transactional mail |
| EMAIL_FROM | Sender email address for verification codes, password resets, and team invitations. | no | @linkwarden/web, @linkwarden/worker | starts, tests | apps/web/pages/api/v1/auth/[...nextauth].ts:44, apps/web/lib/api/controllers/users/postUser.ts:10, apps/web/lib/api/sendPasswordResetRequest.ts:35 | no |  | `[{"where": "template", "at": ".env.sample:99", "how": "empty"}, {"where": "ci", "at": ".github/workflows/e2e-tests.yml:76", "how": "literal"}]` | outgoing transactional email |
| EMAIL_SERVER | SMTP connection URI (may contain username and password) passed to Nodemailer. | yes | @linkwarden/lib, @linkwarden/web, @linkwarden/worker | starts, tests | packages/lib/transporter.ts:5, apps/web/pages/api/v1/auth/[...nextauth].ts:44, apps/web/lib/api/verifyByCredentials.ts:25 | no |  | `[{"where": "template", "at": ".env.sample:100", "how": "empty"}, {"where": "ci", "at": ".github/workflows/e2e-tests.yml:77", "how": "literal"}]` | outgoing transactional email |
| BASE_URL | Public origin URL used to construct password-reset, email-change, and Stripe redirect links. | no | @linkwarden/web | starts | apps/web/lib/api/paymentCheckout.ts:75, apps/web/lib/api/sendPasswordResetRequest.ts:41, apps/web/lib/api/sendChangeEmailVerificationRequest.ts:62 | no |  | `[{"where": "template", "at": ".env.sample:101", "how": "empty"}]` | absolute links in emails and Stripe checkout redirects |
| NEXT_PUBLIC_ADMIN | Numeric user ID granted instance administrator privileges (defaults to 1). | no | @linkwarden/web | starts | apps/web/pages/api/v1/worker/index.ts:12, apps/web/lib/api/controllers/users/postUser.ts:24, apps/web/pages/api/v1/config/index.ts:21 | no | apps/web/lib/api/controllers/users/postUser.ts:24 | `[{"where": "template", "at": ".env.sample:28", "how": "empty"}]` |  |
| NEXT_PUBLIC_DISABLE_REGISTRATION | Disables public user registration when set to true (administrators can still create users). | no | @linkwarden/web | starts | apps/web/lib/api/controllers/users/postUser.ts:26, apps/web/pages/api/v1/config/index.ts:20 | no |  | `[{"where": "template", "at": ".env.sample:17", "how": "empty"}]` | self-service registration toggle |
| NEXT_PUBLIC_CREDENTIALS_ENABLED | Controls whether username/password login is enabled (enabled unless explicitly set to false). | no | @linkwarden/web | starts | apps/web/pages/api/v1/auth/[...nextauth].ts:58, apps/web/pages/api/v1/session/index.ts:23 | no | apps/web/pages/api/v1/auth/[...nextauth].ts:58 | `[{"where": "template", "at": ".env.sample:18", "how": "empty"}]` |  |
| DISABLE_NEW_SSO_USERS | Prevents automatic account provisioning for first-time SSO logins when set to true. | no | @linkwarden/web | starts | apps/web/pages/api/v1/auth/[...nextauth].ts:46, apps/web/pages/api/v1/auth/mobile/apple.ts:7, apps/web/pages/api/v1/auth/mobile/google.ts:7 | no |  | `[{"where": "template", "at": ".env.sample:19", "how": "empty"}]` |  |
| NEXT_PUBLIC_DEMO | Puts Linkwarden into read-only demo mode when set to true. | no | @linkwarden/web | starts | apps/web/lib/api/isDemoMode.ts:2, apps/web/pages/api/v1/config/index.ts:38 | no |  | `[{"where": "template", "at": ".env.sample:25", "how": "empty"}]` | read-only demo instance mode |
| NEXT_PUBLIC_DEMO_USERNAME | Demo account username shown on the login page when NEXT_PUBLIC_DEMO=true. | no | @linkwarden/web | starts | apps/web/pages/api/v1/config/index.ts:41, apps/web/lib/api/verifyByCredentials.ts:59 | no |  | `[{"where": "template", "at": ".env.sample:26", "how": "empty"}]` | demo login credentials display |
| NEXT_PUBLIC_DEMO_PASSWORD | Demo account password shown on the login page when NEXT_PUBLIC_DEMO=true. | yes | @linkwarden/web | starts | apps/web/pages/api/v1/config/index.ts:45 | no |  | `[{"where": "template", "at": ".env.sample:27", "how": "empty"}]` | demo login credentials display |
| NEXT_PUBLIC_OIDC_ENABLED | Enables the generic OIDC NextAuth provider when set to true. | no | @linkwarden/web | starts, tests | apps/web/lib/api/authProviders.ts:770 | no |  | `[{"where": "template", "at": ".env.sample:489", "how": "empty"}, {"where": "ci", "at": ".github/workflows/e2e-tests.yml:79", "how": "literal"}]` | generic OpenID Connect SSO |
| OIDC_CLIENT_ID | Client ID for the generic OIDC provider. | no | @linkwarden/web | starts, tests | apps/web/lib/api/authProviders.ts:118, apps/web/lib/api/authProviders.ts:776 | no |  | `[{"where": "template", "at": ".env.sample:492", "how": "empty"}, {"where": "ci", "at": ".github/workflows/e2e-tests.yml:80", "how": "literal"}]` | generic OpenID Connect SSO |
| OIDC_CLIENT_SECRET | Client secret for the generic OIDC provider. | yes | @linkwarden/web | starts, tests | apps/web/lib/api/authProviders.ts:119, apps/web/lib/api/authProviders.ts:776 | no |  | `[{"where": "template", "at": ".env.sample:493", "how": "empty"}, {"where": "ci", "at": ".github/workflows/e2e-tests.yml:81", "how": "literal"}]` | generic OpenID Connect SSO |
| OIDC_WELLKNOWN_URL | OpenID Connect discovery metadata URL for the generic OIDC provider. | no | @linkwarden/web | starts, tests | apps/web/lib/api/authProviders.ts:120, apps/web/lib/api/authProviders.ts:776 | no |  | `[{"where": "template", "at": ".env.sample:491", "how": "empty"}, {"where": "ci", "at": ".github/workflows/e2e-tests.yml:82", "how": "literal"}]` | generic OpenID Connect SSO |
| OIDC_CUSTOM_NAME | Custom button label for the generic OIDC provider (defaults to OIDC). | no | @linkwarden/web | starts | apps/web/lib/api/authProviders.ts:775 | no | apps/web/lib/api/authProviders.ts:775 | `[{"where": "template", "at": ".env.sample:490", "how": "empty"}]` | generic OpenID Connect SSO |
| OIDC_SCOPES | Space-separated OIDC scopes requested during authorization (defaults to openid email profile). | no | @linkwarden/web | starts | apps/web/lib/api/authProviders.ts:777 | no | apps/web/lib/api/authProviders.ts:777 | `[{"where": "template", "at": ".env.sample:494", "how": "empty"}]` | generic OpenID Connect SSO |
| NEXT_PUBLIC_APPLE_ENABLED | Enables Sign in with Apple on web and mobile auth endpoints. | no | @linkwarden/web | starts | apps/web/pages/api/v1/auth/mobile/apple.ts:17 | no |  | `[{"where": "template", "at": ".env.sample:124", "how": "empty"}]` | Sign in with Apple |
| APPLE_BUNDLE_ID | iOS app bundle identifier used as audience when verifying Apple mobile ID tokens (defaults to app.linkwarden). | no | @linkwarden/web | starts | apps/web/pages/api/v1/auth/mobile/apple.ts:8 | no | apps/web/pages/api/v1/auth/mobile/apple.ts:8 |  | mobile Sign in with Apple |
| APPLE_CLIENT_ID | Apple Services ID client identifier for web Sign in with Apple. | no | @linkwarden/web | starts | apps/web/lib/api/apple.ts:20 | no |  | `[{"where": "template", "at": ".env.sample:126", "how": "empty"}]` | Sign in with Apple |
| APPLE_ID | Fallback alias for APPLE_CLIENT_ID when signing Apple OAuth client secrets. | no | @linkwarden/web | starts | apps/web/lib/api/apple.ts:20 | no |  |  | Sign in with Apple |
| APPLE_TEAM_ID | Apple Developer Team ID used when signing Apple OAuth client secrets. | no | @linkwarden/web | starts | apps/web/lib/api/apple.ts:48 | no |  | `[{"where": "template", "at": ".env.sample:127", "how": "empty"}]` | Sign in with Apple |
| APPLE_KEY_ID | Apple Sign-In private key ID. | yes | @linkwarden/web | starts | apps/web/lib/api/apple.ts:51 | no |  | `[{"where": "template", "at": ".env.sample:128", "how": "empty"}]` | Sign in with Apple |
| APPLE_PRIVATE_KEY | Apple Sign-In P8 private key material or path. | yes | @linkwarden/web | starts | apps/web/lib/api/apple.ts:30 | no |  | `[{"where": "template", "at": ".env.sample:129", "how": "empty"}]` | Sign in with Apple |
| NEXT_PUBLIC_GOOGLE_ENABLED | Enables Google OAuth and native mobile Google Sign-In. | no | @linkwarden/web | starts | apps/web/pages/api/v1/auth/mobile/google.ts:16, apps/web/pages/api/v1/config/index.ts:47 | no |  | `[{"where": "template", "at": ".env.sample:277", "how": "empty"}]` | Google OAuth and mobile Google Sign-In |
| GOOGLE_CLIENT_ID | Google OAuth client ID used for web Google SSO and verifying mobile Google identity tokens. | no | @linkwarden/web | starts | apps/web/pages/api/v1/auth/mobile/google.ts:21, apps/web/lib/api/authProviders.ts:443 | no |  | `[{"where": "template", "at": ".env.sample:279", "how": "empty"}]` | Google OAuth and mobile Google Sign-In |
| GOOGLE_CLIENT_SECRET | Google OAuth client secret used by NextAuth GoogleProvider. | yes | @linkwarden/web | starts | apps/web/lib/api/authProviders.ts:443 | no |  | `[{"where": "template", "at": ".env.sample:280", "how": "empty"}]` | Google OAuth web sign-in |
| ARCHIVE_SCRIPT_INTERVAL | Polling interval in seconds for preservation, AI tagging, and indexing worker loops (defaults to 10). | no | @linkwarden/worker | starts | apps/worker/worker.ts:9 | no | apps/worker/worker.ts:9 |  |  |
| ARCHIVE_TAKE_COUNT | Maximum number of links archived or AI-tagged per batch (defaults to 5). | no | @linkwarden/worker | starts | apps/worker/workers/linkProcessing.ts:9, apps/worker/workers/autoTagPreservedLinks.ts:7 | no | apps/worker/workers/linkProcessing.ts:9 | `[{"where": "template", "at": ".env.sample:21", "how": "empty"}]` |  |
| BROWSER_LIFECYCLE | Controls whether Playwright Chromium launches on-demand or persistently (defaults to on-demand). | no | @linkwarden/worker | starts | apps/worker/workers/linkProcessing.ts:13 | no | apps/worker/workers/linkProcessing.ts:13 | `[{"where": "template", "at": ".env.sample:23", "how": "empty"}]` |  |
| BROWSER_TIMEOUT | Playwright page archival timeout in seconds (defaults to 5). | no | @linkwarden/worker | starts | apps/worker/lib/archiveHandler.ts:24 | no | apps/worker/lib/archiveHandler.ts:24 | `[{"where": "template", "at": ".env.sample:22", "how": "empty"}]` |  |
| AUTOSCROLL_TIMEOUT | Timeout for auto-scrolling pages before capturing full-page screenshots and PDFs. | no | @linkwarden/worker | starts | apps/worker/lib/preservationScheme/handleScreenshotAndPdf.ts:12 | no |  | `[{"where": "template", "at": ".env.sample:16", "how": "empty"}]` |  |
| PLAYWRIGHT_WS_URL | Optional remote Chromium CDP WebSocket URL (may contain an auth token) replacing local Playwright browser launch. | yes | @linkwarden/worker | starts | apps/worker/lib/browser.ts:56 | no |  | `[{"where": "template", "at": ".env.sample:38", "how": "empty"}]` | remote Chromium CDP browser |
| PLAYWRIGHT_LAUNCH_OPTIONS_EXECUTABLE_PATH | Custom path to a local Chromium executable for Playwright. | no | @linkwarden/worker | starts | apps/worker/lib/browser.ts:24 | no |  | `[{"where": "template", "at": ".env.sample:37", "how": "empty"}]` | custom Chromium binary path |
| PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD | Skips downloading Playwright Chromium during yarn install/postinstall when set to 1. | no | linkwarden, @linkwarden/web | prepares, builds | Dockerfile:18, .github/actions/setup/action.yml:24 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:18", "how": "literal"}, {"where": "ci", "at": ".github/actions/setup/action.yml:24", "how": "reference"}]` |  |
| PLAYWRIGHT_BROWSERS_PATH | Directory where Playwright installs and locates Chromium binaries inside the container. | no | @linkwarden/worker, @linkwarden/web | prepares, starts | Dockerfile:54 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:54", "how": "literal"}]` |  |
| DISABLE_BROWSER | Skips browser-based webpage preservation when set to true. | no | @linkwarden/worker | starts | apps/worker/lib/archiveHandler.ts:33 | no |  | `[{"where": "template", "at": ".env.sample:40", "how": "empty"}]` | webpage archival |
| DISABLE_PRESERVATION | Alias for DISABLE_BROWSER disabling webpage preservation when set to true. | no | @linkwarden/worker | starts | apps/worker/lib/archiveHandler.ts:33 | no |  |  | webpage archival |
| ALLOW_PRIVATE_NETWORK_ACCESS | Relaxes SSRF private-IP blocking so the worker can archive internal/LAN URLs when set to true. | no | @linkwarden/lib, @linkwarden/worker | starts | packages/lib/ssrf.ts:354, packages/lib/safeFetch.ts:76, apps/worker/lib/preservationScheme/handleMonolith.ts:47 | no |  | `[{"where": "template", "at": ".env.sample:47", "how": "empty"}]` | archiving private/LAN URLs |
| ALLOW_INSECURE_TLS | Allows Playwright and safeFetch to accept self-signed or invalid TLS certificates when set to true. | no | @linkwarden/lib, @linkwarden/worker | starts | apps/worker/lib/browser.ts:38, packages/lib/safeFetch.ts:87 | no |  | `[{"where": "template", "at": ".env.sample:48", "how": "empty"}]` | ignoring TLS certificate errors |
| IGNORE_HTTPS_ERRORS | Legacy alias for ALLOW_INSECURE_TLS in Playwright browser context options. | no | @linkwarden/worker | starts | apps/worker/lib/browser.ts:39 | no |  |  | ignoring TLS certificate errors |
| IGNORE_UNAUTHORIZED_CA | Legacy alias for ALLOW_INSECURE_TLS in Node https.Agent safeFetch requests. | no | @linkwarden/lib | starts | packages/lib/safeFetch.ts:88 | no |  |  | ignoring TLS certificate errors |
| IGNORE_URL_SIZE_LIMIT | Bypasses HEAD content-length pre-checks before archiving a URL when set to true. | no | @linkwarden/worker | starts | apps/worker/lib/fetchHeaders.ts:4 | no |  | `[{"where": "template", "at": ".env.sample:24", "how": "empty"}]` |  |
| PROXY | Optional HTTP or SOCKS proxy URL used by Playwright and safeFetch. | yes | @linkwarden/worker, @linkwarden/lib | starts | apps/worker/lib/browser.ts:14, packages/lib/safeFetch.ts:60 | no |  | `[{"where": "template", "at": ".env.sample:104", "how": "empty"}]` | outbound HTTP/SOCKS proxy |
| PROXY_USERNAME | Username for authenticating to the configured outbound proxy. | no | @linkwarden/worker, @linkwarden/lib | starts | apps/worker/lib/browser.ts:18, packages/lib/safeFetch.ts:63 | no |  | `[{"where": "template", "at": ".env.sample:105", "how": "empty"}]` | authenticated outbound proxy |
| PROXY_PASSWORD | Password for authenticating to the configured outbound proxy. | yes | @linkwarden/worker, @linkwarden/lib | starts | apps/worker/lib/browser.ts:19, packages/lib/safeFetch.ts:65 | no |  | `[{"where": "template", "at": ".env.sample:106", "how": "empty"}]` | authenticated outbound proxy |
| PROXY_BYPASS | Comma-separated host bypass list passed to Playwright's proxy configuration. | no | @linkwarden/worker | starts | apps/worker/lib/browser.ts:17 | no |  | `[{"where": "template", "at": ".env.sample:107", "how": "empty"}]` | outbound proxy bypass rules |
| MONOLITH_CUSTOM_OPTIONS | Space-separated CLI flags passed to monolith (defaults to -j -F -q). | no | @linkwarden/worker | starts | apps/worker/lib/preservationScheme/handleMonolith.ts:61 | no | apps/worker/lib/preservationScheme/handleMonolith.ts:63 | `[{"where": "template", "at": ".env.sample:35", "how": "empty"}]` |  |
| MONOLITH_MAX_BUFFER | Maximum single-file HTML archive size in MiB (defaults to 100). | no | @linkwarden/worker | starts | apps/worker/lib/preservationScheme/handleMonolith.ts:108 | no | apps/worker/lib/preservationScheme/handleMonolith.ts:108 | `[{"where": "template", "at": ".env.sample:34", "how": "empty"}]` |  |
| PDF_MAX_BUFFER | Maximum archived PDF size in MiB (defaults to 100). | no | @linkwarden/worker | starts | apps/worker/lib/preservationScheme/handleScreenshotAndPdf.ts:70 | no | apps/worker/lib/preservationScheme/handleScreenshotAndPdf.ts:70 | `[{"where": "template", "at": ".env.sample:30", "how": "empty"}]` |  |
| PDF_MARGIN_TOP | Top margin for generated PDF archives (defaults to 15px). | no | @linkwarden/worker | starts | apps/worker/lib/preservationScheme/handleScreenshotAndPdf.ts:54 | no | apps/worker/lib/preservationScheme/handleScreenshotAndPdf.ts:54 | `[{"where": "template", "at": ".env.sample:110", "how": "empty"}]` |  |
| PDF_MARGIN_BOTTOM | Bottom margin for generated PDF archives (defaults to 15px). | no | @linkwarden/worker | starts | apps/worker/lib/preservationScheme/handleScreenshotAndPdf.ts:55 | no | apps/worker/lib/preservationScheme/handleScreenshotAndPdf.ts:55 | `[{"where": "template", "at": ".env.sample:111", "how": "empty"}]` |  |
| SCREENSHOT_MAX_BUFFER | Maximum archived screenshot size in MiB (defaults to 100). | no | @linkwarden/worker | starts | apps/worker/lib/preservationScheme/handleScreenshotAndPdf.ts:31 | no | apps/worker/lib/preservationScheme/handleScreenshotAndPdf.ts:31 | `[{"where": "template", "at": ".env.sample:31", "how": "empty"}]` |  |
| READABILITY_MAX_BUFFER | Maximum archived Readability JSON size in MiB (defaults to 100). | no | @linkwarden/worker | starts | apps/worker/lib/preservationScheme/handleReadability.ts:45 | no | apps/worker/lib/preservationScheme/handleReadability.ts:45 | `[{"where": "template", "at": ".env.sample:32", "how": "empty"}]` |  |
| PREVIEW_MAX_BUFFER | Maximum preview thumbnail size in MiB (defaults to 10). | no | @linkwarden/worker, @linkwarden/lib | starts | apps/worker/lib/preservationScheme/handleArchivePreview.ts:60, packages/lib/generatePreview.ts:24 | no | apps/worker/lib/preservationScheme/handleArchivePreview.ts:60 | `[{"where": "template", "at": ".env.sample:33", "how": "empty"}]` |  |
| TEXT_CONTENT_LIMIT | Optional character cap on extracted readable text stored in Link.textContent (unlimited by default). | no | @linkwarden/worker | starts | apps/worker/lib/preservationScheme/handleReadability.ts:14 | no | apps/worker/lib/preservationScheme/handleReadability.ts:26 | `[{"where": "template", "at": ".env.sample:43", "how": "empty"}]` |  |
| NEXT_PUBLIC_OLLAMA_ENDPOINT_URL | Base URL of a self-hosted Ollama server for AI link auto-tagging. | no | @linkwarden/web, @linkwarden/worker | starts | apps/worker/lib/autoTagLink.ts:47, apps/worker/workers/autoTagPreservedLinks.ts:11, apps/web/pages/api/v1/config/index.ts:10 | no |  | `[{"where": "template", "at": ".env.sample:52", "how": "empty"}]` | AI auto-tagging via Ollama |
| OLLAMA_MODEL | Ollama model name used for AI link auto-tagging. | no | @linkwarden/worker | starts | apps/worker/lib/autoTagLink.ts:47 | no |  | `[{"where": "template", "at": ".env.sample:53", "how": "empty"}]` | AI auto-tagging via Ollama |
| OPENAI_API_KEY | API key for OpenAI or an OpenAI-compatible auto-tagging endpoint. | yes | @linkwarden/web, @linkwarden/worker | starts | apps/worker/lib/autoTagLink.ts:27, apps/worker/workers/autoTagPreservedLinks.ts:12, apps/web/pages/api/v1/config/index.ts:11 | no |  | `[{"where": "template", "at": ".env.sample:56", "how": "empty"}]` | AI auto-tagging via OpenAI or OpenAI-compatible API |
| OPENAI_MODEL | Model name for OpenAI or OpenAI-compatible link auto-tagging. | no | @linkwarden/worker | starts | apps/worker/lib/autoTagLink.ts:27 | no |  | `[{"where": "template", "at": ".env.sample:57", "how": "empty"}]` | AI auto-tagging via OpenAI or OpenAI-compatible API |
| CUSTOM_OPENAI_BASE_URL | Custom base URL for OpenAI-compatible LLM providers (defaults to https://api.openai.com/v1). | no | @linkwarden/worker | starts | apps/worker/lib/autoTagLink.ts:30 | no | apps/worker/lib/autoTagLink.ts:30 | `[{"where": "template", "at": ".env.sample:59", "how": "empty"}]` | custom OpenAI-compatible LLM endpoint |
| CUSTOM_OPENAI_NAME | Provider display name for the OpenAI-compatible AI SDK client (defaults to openai). | no | @linkwarden/worker | starts | apps/worker/lib/autoTagLink.ts:31 | no | apps/worker/lib/autoTagLink.ts:31 | `[{"where": "template", "at": ".env.sample:60", "how": "empty"}]` | custom OpenAI-compatible LLM endpoint |
| AZURE_API_KEY | API key for Azure OpenAI auto-tagging. | yes | @linkwarden/web, @linkwarden/worker | starts | apps/worker/lib/autoTagLink.ts:40, apps/web/pages/api/v1/config/index.ts:12 | no |  | `[{"where": "template", "at": ".env.sample:63", "how": "empty"}]` | AI auto-tagging via Azure OpenAI |
| AZURE_RESOURCE_NAME | Azure OpenAI resource name. | no | @linkwarden/worker | starts | apps/worker/lib/autoTagLink.ts:41 | no |  | `[{"where": "template", "at": ".env.sample:64", "how": "empty"}]` | AI auto-tagging via Azure OpenAI |
| AZURE_MODEL | Azure OpenAI deployment/model name. | no | @linkwarden/worker | starts | apps/worker/lib/autoTagLink.ts:42 | no |  | `[{"where": "template", "at": ".env.sample:65", "how": "empty"}]` | AI auto-tagging via Azure OpenAI |
| ANTHROPIC_API_KEY | API key for Anthropic Claude link auto-tagging. | yes | @linkwarden/web, @linkwarden/worker | starts | apps/worker/lib/autoTagLink.ts:45, apps/web/pages/api/v1/config/index.ts:13 | no |  | `[{"where": "template", "at": ".env.sample:68", "how": "empty"}]` | AI auto-tagging via Anthropic |
| ANTHROPIC_MODEL | Anthropic model name used for link auto-tagging. | no | @linkwarden/worker | starts | apps/worker/lib/autoTagLink.ts:45 | no |  | `[{"where": "template", "at": ".env.sample:69", "how": "empty"}]` | AI auto-tagging via Anthropic |
| OPENROUTER_API_KEY | API key for OpenRouter link auto-tagging. | yes | @linkwarden/web, @linkwarden/worker | starts | apps/worker/lib/autoTagLink.ts:57, apps/web/pages/api/v1/config/index.ts:14 | no |  | `[{"where": "template", "at": ".env.sample:72", "how": "empty"}]` | AI auto-tagging via OpenRouter |
| OPENROUTER_MODEL | OpenRouter model slug used for link auto-tagging. | no | @linkwarden/worker | starts | apps/worker/lib/autoTagLink.ts:57 | no |  | `[{"where": "template", "at": ".env.sample:73", "how": "empty"}]` | AI auto-tagging via OpenRouter |
| PERPLEXITY_API_KEY | API key for Perplexity link auto-tagging. | yes | @linkwarden/web, @linkwarden/worker | starts | apps/worker/lib/autoTagLink.ts:64, apps/web/pages/api/v1/config/index.ts:15 | no |  | `[{"where": "template", "at": ".env.sample:76", "how": "empty"}]` | AI auto-tagging via Perplexity |
| PERPLEXITY_MODEL | Perplexity model name (defaults to sonar-pro). | no | @linkwarden/worker | starts | apps/worker/lib/autoTagLink.ts:65 | no | apps/worker/lib/autoTagLink.ts:65 | `[{"where": "template", "at": ".env.sample:77", "how": "empty"}]` | AI auto-tagging via Perplexity |
| AI_GENERATE_TAGS_PROMPT | Optional custom prompt template for generating new AI tags. | no | @linkwarden/worker | starts | apps/worker/lib/prompts.ts:19 | no | apps/worker/lib/prompts.ts:20 | `[{"where": "template", "at": ".env.sample:81", "how": "empty"}]` |  |
| AI_PREDEFINED_TAGS_PROMPT | Optional custom prompt template for selecting from predefined AI tags. | no | @linkwarden/worker | starts | apps/worker/lib/prompts.ts:42 | no | apps/worker/lib/prompts.ts:43 | `[{"where": "template", "at": ".env.sample:82", "how": "empty"}]` |  |
| AI_EXISTING_TAGS_PROMPT | Optional custom prompt template for selecting from existing user tags. | no | @linkwarden/worker | starts | apps/worker/lib/prompts.ts:61 | no | apps/worker/lib/prompts.ts:62 | `[{"where": "template", "at": ".env.sample:83", "how": "empty"}]` |  |
| STRIPE_SECRET_KEY | Stripe secret API key enabling Linkwarden Cloud subscription enforcement and checkout. | yes | @linkwarden/web, @linkwarden/worker, @linkwarden/lib | starts | apps/web/lib/api/billing/stripeSDK.ts:4, apps/web/pages/api/v1/payment/index.ts:9, apps/web/lib/api/verifyUser.ts:12 | no |  |  | Stripe subscription billing and paywall enforcement |
| STRIPE_WEBHOOK_SECRET | Signing secret used to verify incoming Stripe webhook payloads. | yes | @linkwarden/web | starts | apps/web/pages/api/v1/webhooks/stripe.ts:58 | no |  |  | Stripe webhook verification |
| STRIPE_API_VERSION | Optional Stripe API version override (defaults to 2025-07-30.basil). | no | @linkwarden/web | starts | apps/web/lib/api/billing/stripeSDK.ts:12 | no | apps/web/lib/api/billing/stripeSDK.ts:12 |  |  |
| MONTHLY_PRICE_ID | Stripe Price ID for the monthly Cloud subscription plan. | no | @linkwarden/web | starts | apps/web/pages/api/v1/payment/index.ts:10 | no |  |  | Stripe monthly plan checkout |
| YEARLY_PRICE_ID | Stripe Price ID for the yearly Cloud subscription plan. | no | @linkwarden/web | starts | apps/web/pages/api/v1/payment/index.ts:11 | no |  |  | Stripe yearly plan checkout |
| NEXT_PUBLIC_STRIPE | Exposes Stripe subscription billing UI when set to true. | no | @linkwarden/web | starts | apps/web/pages/api/v1/config/index.ts:30 | no |  |  | Stripe billing UI |
| NEXT_PUBLIC_STRIPE_BILLING_PORTAL_URL | External Stripe billing portal URL shown in user billing settings. | no | @linkwarden/web | starts | apps/web/pages/api/v1/config/index.ts:34 | no |  |  | Stripe customer billing portal link |
| NEXT_PUBLIC_REQUIRE_CC | Requires an active subscription rather than an uncarded free trial when Stripe is enabled. | no | @linkwarden/web, @linkwarden/worker, @linkwarden/lib | starts | apps/web/lib/api/billing/verifySubscription.ts:13, apps/web/lib/api/paymentCheckout.ts:5, apps/worker/workers/rssPolling.ts:12 | no |  |  | credit-card-upfront trial requirement |
| NEXT_PUBLIC_TRIAL_PERIOD_DAYS | Length of the Cloud trial window in days (defaults to 14). | no | @linkwarden/web, @linkwarden/worker, @linkwarden/lib | starts | apps/web/lib/api/billing/verifySubscription.ts:12, apps/worker/workers/rssPolling.ts:11, packages/lib/verifyCapacity.ts:5 | no | apps/web/lib/api/billing/verifySubscription.ts:12 |  |  |
| MANAGED_PAYMENTS_ENABLED | Enables Stripe managed payments mode during checkout session creation. | no | @linkwarden/web | starts | apps/web/lib/api/paymentCheckout.ts:7 | no |  |  | Stripe managed payments |
| APP_STORE_BUNDLE_ID | iOS bundle identifier queried via the App Store Server API (defaults to app.linkwarden). | no | @linkwarden/web | starts | apps/web/lib/api/billing/appStore.ts:13 | no | apps/web/lib/api/billing/appStore.ts:13 |  | Apple App Store subscription verification |
| APP_STORE_ISSUER_ID | App Store Connect API issuer UUID for verifying iOS subscriptions. | no | @linkwarden/web | starts | apps/web/lib/api/billing/appStore.ts:17 | no |  |  | Apple App Store subscription verification |
| APP_STORE_KEY_ID | App Store Connect API key ID for verifying iOS subscriptions. | yes | @linkwarden/web | starts | apps/web/lib/api/billing/appStore.ts:18 | no |  |  | Apple App Store subscription verification |
| APP_STORE_PRIVATE_KEY | App Store Server API private key (PEM or path) for verifying iOS subscriptions. | yes | @linkwarden/web | starts | apps/web/lib/api/billing/appStore.ts:19 | no |  |  | Apple App Store subscription verification |
| APP_STORE_WEBHOOK_TOKEN | Shared secret authorizing incoming POST /api/v1/webhooks/app-store calls. | yes | @linkwarden/web | starts | apps/web/pages/api/v1/webhooks/app-store.ts:14 | no |  |  | App Store server notification webhook |
| GOOGLE_PLAY_PACKAGE_NAME | Android package name queried against Android Publisher v3 (defaults to app.linkwarden). | no | @linkwarden/web | starts | apps/web/lib/api/billing/googlePlay.ts:4, apps/web/pages/api/v1/webhooks/google-play.ts:12 | no | apps/web/lib/api/billing/googlePlay.ts:4 |  | Google Play subscription verification |
| GOOGLE_PLAY_SERVICE_ACCOUNT_JSON | Google Cloud service account JSON credentials (inline or path) for Android Publisher v3 API. | yes | @linkwarden/web | starts | apps/web/lib/api/billing/googlePlay.ts:8 | no |  |  | Google Play subscription verification |
| GOOGLE_PLAY_PUBSUB_TOKEN | Shared secret authorizing incoming POST /api/v1/webhooks/google-play notifications. | yes | @linkwarden/web | starts | apps/web/pages/api/v1/webhooks/google-play.ts:15 | no |  |  | Google Play Pub/Sub webhook |
| STORE_ACCEPT_SANDBOX | Accepts Apple/Google sandbox store receipts in production when set to true. | no | @linkwarden/web | starts | apps/web/lib/api/billing/syncStoreSubscription.ts:32 | no |  |  | sandbox in-app purchase verification |
| POSTHOG_KEY | PostHog project API key enabling server, web, and mobile analytics on Cloud instances. | yes | @linkwarden/web | starts | apps/web/lib/api/captureEvent.ts:11, apps/web/pages/api/v1/config/index.ts:56 | no |  |  | PostHog usage analytics |
| POSTHOG_HOST | PostHog ingestion host URL paired with POSTHOG_KEY. | no | @linkwarden/web | starts | apps/web/lib/api/captureEvent.ts:12, apps/web/pages/api/v1/config/index.ts:57 | no |  |  | PostHog usage analytics |
| NEXT_PUBLIC_RSS_POLLING_INTERVAL_MINUTES | Interval in minutes between RSS feed polling passes (defaults to 60). | no | @linkwarden/web, @linkwarden/worker | starts | apps/worker/workers/rssPolling.ts:9, apps/web/pages/api/v1/config/index.ts:23 | no | apps/worker/workers/rssPolling.ts:9 | `[{"where": "template", "at": ".env.sample:41", "how": "empty"}]` |  |
| RSS_SUBSCRIPTION_LIMIT_PER_USER | Maximum number of RSS feed subscriptions per user (defaults to 20). | no | @linkwarden/web | starts | apps/web/pages/api/v1/rss/index.ts:60 | no | apps/web/pages/api/v1/rss/index.ts:60 | `[{"where": "template", "at": ".env.sample:42", "how": "empty"}]` |  |
| PAGINATION_TAKE_COUNT | Default page size for links, tags, and search API queries (defaults to 50). | no | @linkwarden/web | starts | apps/web/lib/api/controllers/links/getLinks.ts:99, apps/web/lib/api/controllers/search/searchLinks.ts:25 | no | apps/web/lib/api/controllers/links/getLinks.ts:99 | `[{"where": "template", "at": ".env.sample:14", "how": "empty"}]` |  |
| SEARCH_FILTER_LIMIT | Optional cap on the number of filter tokens accepted in a search query. | no | @linkwarden/web | starts | apps/web/lib/api/searchQueryBuilder.ts:74 | no |  | `[{"where": "template", "at": ".env.sample:44", "how": "empty"}]` |  |
| IMPORT_LIMIT | Maximum bookmark import payload size in MiB (defaults to 10). | no | @linkwarden/web | starts | apps/web/pages/api/v1/migration/index.ts:72 | no | apps/web/pages/api/v1/migration/index.ts:74 | `[{"where": "template", "at": ".env.sample:36", "how": "empty"}]` |  |
| MAX_LINKS_PER_USER | Maximum number of saved links permitted per user account (defaults to 30000). | no | @linkwarden/web, @linkwarden/lib | starts | packages/lib/verifyCapacity.ts:3, apps/web/pages/api/v1/archives/index.ts:30 | no | packages/lib/verifyCapacity.ts:3 | `[{"where": "template", "at": ".env.sample:20", "how": "empty"}]` |  |
| NEXT_PUBLIC_MAX_FILE_BUFFER | Maximum uploaded file/archive size in MiB (defaults to 10). | no | @linkwarden/web, @linkwarden/lib | starts | apps/web/pages/api/v1/archives/index.ts:106, packages/lib/schemaValidation.ts:200 | no | apps/web/pages/api/v1/archives/index.ts:106 | `[{"where": "template", "at": ".env.sample:29", "how": "empty"}]` |  |
| NEXT_PUBLIC_USER_CONTENT_DOMAIN | Optional dedicated origin serving signed /api/v1/preserved/view pages isolated from app cookies. | no | @linkwarden/web | starts | apps/web/lib/api/preserved/createPreservedFormatUrl.ts:55, apps/web/pages/api/v1/preserved/token.ts:21 | no |  | `[{"where": "template", "at": ".env.sample:49", "how": "empty"}]` | separate sandboxed origin for preserved HTML viewing |
| DISABLE_DEPRECATED_ROUTES | Disables deprecated v1 link query behavior when set to true. | no | @linkwarden/web | starts | apps/web/lib/api/controllers/links/getLinks.ts:6 | no |  |  |  |
| DEBUG | Enables Prisma query and info logs when set to true. | no | @linkwarden/prisma | starts, debug | packages/prisma/index.ts:9 | no |  |  | verbose Prisma SQL query logging |
| EXT_TARGET | Selects the browser extension manifest target (default for Chrome/Firefox, or safari). | no | @linkwarden/extension | builds | apps/extension/manifest.config.ts:130 | no | apps/extension/manifest.config.ts:131 | `[{"where": "script", "at": "apps/extension/package.json:9", "how": "literal"}]` |  |
| EXPO_PUBLIC_GOOGLE_WEB_CLIENT_ID | Google OAuth web client ID baked into the Expo mobile client. | no | @linkwarden/mobile | starts, builds | apps/mobile/store/auth.ts:40 | no | apps/mobile/store/auth.ts:41 | `[{"where": "template", "at": "apps/mobile/.env.sample:1", "how": "empty"}]` | mobile Google Sign-In |
| EXPO_PUBLIC_GOOGLE_IOS_CLIENT_ID | Google OAuth iOS client ID baked into the Expo mobile client. | no | @linkwarden/mobile | starts, builds | apps/mobile/store/auth.ts:43 | no | apps/mobile/store/auth.ts:44 | `[{"where": "template", "at": "apps/mobile/.env.sample:3", "how": "empty"}]` | mobile Google Sign-In on iOS |
| EXPO_PUBLIC_GOOGLE_IOS_URL_SCHEME | Reversed Google iOS client ID URL scheme registered in Expo app.config.ts. | no | @linkwarden/mobile | builds | apps/mobile/app.config.ts:57 | no | apps/mobile/app.config.ts:58 | `[{"where": "template", "at": "apps/mobile/.env.sample:2", "how": "empty"}]` | mobile Google Sign-In redirect on iOS |
| EXPO_PUBLIC_IAP_MONTHLY_SKU_IOS | iOS App Store monthly subscription SKU (defaults to cloud_monthly). | no | @linkwarden/mobile | starts, builds | apps/mobile/lib/iap.ts:12 | no | apps/mobile/lib/iap.ts:12 | `[{"where": "template", "at": "apps/mobile/.env.sample:5", "how": "empty"}]` |  |
| EXPO_PUBLIC_IAP_YEARLY_SKU_IOS | iOS App Store yearly subscription SKU (defaults to cloud_yearly). | no | @linkwarden/mobile | starts, builds | apps/mobile/lib/iap.ts:17 | no | apps/mobile/lib/iap.ts:17 | `[{"where": "template", "at": "apps/mobile/.env.sample:6", "how": "empty"}]` |  |
| EXPO_PUBLIC_IAP_MONTHLY_SKU_ANDROID | Google Play monthly subscription SKU (defaults to monthly). | no | @linkwarden/mobile | starts, builds | apps/mobile/lib/iap.ts:13 | no | apps/mobile/lib/iap.ts:13 | `[{"where": "template", "at": "apps/mobile/.env.sample:7", "how": "empty"}]` |  |
| EXPO_PUBLIC_IAP_YEARLY_SKU_ANDROID | Google Play yearly subscription SKU (defaults to yearly). | no | @linkwarden/mobile | starts, builds | apps/mobile/lib/iap.ts:18 | no | apps/mobile/lib/iap.ts:18 | `[{"where": "template", "at": "apps/mobile/.env.sample:8", "how": "empty"}]` |  |
| EXPO_PUBLIC_SHOW_LOGS | Enables verbose console logging in the mobile authentication store when set to true. | no | @linkwarden/mobile | starts, debug | apps/mobile/store/auth.ts:340 | no |  | `[{"where": "template", "at": "apps/mobile/.env.sample:10", "how": "empty"}]` | verbose mobile auth logs |
| E2E_BASE_URL | Target Linkwarden base URL for Playwright web, Playwright extension, and Maestro mobile E2E suites (defaults to http://127.0.0.1:3000). | no | @linkwarden/web, @linkwarden/extension, @linkwarden/mobile | tests | apps/web/playwright.config.ts:24, apps/extension/playwright.config.ts:19, apps/mobile/.maestro/subflows/self-hosted-server.yaml:10 | no | apps/web/playwright.config.ts:24 | `[{"where": "ci", "at": ".github/workflows/e2e-tests.yml:42", "how": "literal"}]` |  |
| E2E_MAIL_DIR | Directory where mail-sink.mjs writes captured .eml files; when set, enables the chromium email Playwright project. | no | @linkwarden/web | tests | apps/web/playwright.config.ts:54, apps/web/e2e/support/accounts.ts:10 | no |  | `[{"where": "ci", "at": ".github/workflows/e2e-tests.yml:74", "how": "reference"}]` | Playwright chromium email test project |
| E2E_OIDC_URL | Base URL of the local oidc-provider.mjs server used to inject test OIDC identities. | no | @linkwarden/web | tests | apps/web/e2e/support/accounts.ts:166 | no |  | `[{"where": "ci", "at": ".github/workflows/e2e-tests.yml:75", "how": "literal"}]` | Playwright OIDC pre-hijacking E2E tests |
| METRO_URL | Optional Expo Metro bundler URL (e.g. http://localhost:8081) passed to Maestro flows when testing a development build. | no | @linkwarden/mobile | tests | apps/mobile/.maestro/subflows/launch.yaml:10, apps/mobile/.maestro/subflows/launch.yaml:21 | no |  | `[{"where": "docs", "at": "apps/mobile/.maestro/README.md:42", "how": "literal"}]` | Maestro E2E tests against an Expo development build |
| MAIL_SINK_URL | HTTP reader URL of the local mail-sink.mjs instance used by Maestro mobile email verification tests. | no | @linkwarden/mobile | tests | apps/mobile/.maestro/email/login-with-code.yaml:46, apps/mobile/.maestro/email/older-server-link.yaml:37, apps/mobile/.maestro/email/sign-up-with-code.yaml:33 | no |  | `[{"where": "docs", "at": "apps/mobile/.maestro/README.md:74", "how": "literal"}]` | Maestro mobile email verification flows |
| TEST_USERNAME | Username created or used by Playwright dashboard/public setup and Maestro mobile E2E flows. | no | @linkwarden/web, @linkwarden/mobile | tests | apps/web/e2e/tests/global/setup.dashboard.ts:6, apps/mobile/.maestro/subflows/login.yaml:13 | no | apps/web/e2e/tests/global/setup.dashboard.ts:6 | `[{"where": "template", "at": "apps/web/e2e/.env.example:1", "how": "literal"}, {"where": "ci", "at": ".github/workflows/e2e-tests.yml:43", "how": "literal"}]` |  |
| TEST_PASSWORD | Password for the TEST_USERNAME account in Playwright and Maestro E2E suites. | yes | @linkwarden/web, @linkwarden/mobile | tests | apps/web/e2e/tests/global/setup.dashboard.ts:7, apps/mobile/.maestro/subflows/login.yaml:18 | no | apps/web/e2e/tests/global/setup.dashboard.ts:7 | `[{"where": "template", "at": "apps/web/e2e/.env.example:2", "how": "literal"}, {"where": "ci", "at": ".github/workflows/e2e-tests.yml:44", "how": "literal"}]` |  |
| MAX_WORKERS | Optional local Playwright worker parallelism override when CI is unset. | no | @linkwarden/web, @linkwarden/extension | tests | apps/web/playwright.config.ts:18, apps/extension/playwright.config.ts:15 | no |  | `[{"where": "template", "at": ".env.sample:39", "how": "empty"}]` |  |
| CI | Set by the CI runner; makes Playwright forbid test.only, retry failed tests twice and run one worker. | no | @linkwarden/web, @linkwarden/extension | tests | apps/web/playwright.config.ts:14, apps/extension/playwright.config.ts:13 | no |  |  |  |
| NODE_ENV | Node.js runtime mode, production in the container image; outside production the Prisma client is kept on the global object across reloads. | no | @linkwarden/prisma | starts | packages/prisma/index.ts:14 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:51", "how": "literal"}]` |  |
| AREA | CI matrix test area whose files .github/scripts/test-areas.mjs hands to the test runner. | no | linkwarden | tests | .github/workflows/unit-tests.yml:37, .github/workflows/integration-tests.yml:55, .github/workflows/e2e-tests.yml:110 | yes |  | `[{"where": "ci", "at": ".github/workflows/unit-tests.yml:35", "how": "reference"}, {"where": "ci", "at": ".github/workflows/integration-tests.yml:53", "how": "reference"}, {"where": "ci", "at": ".github/workflows/e2e-tests.yml:100", "how": "reference"}]` |  |
| SUITE | E2E suite name that picks the Playwright command array (e2e-tests.yml:105-108) and the suite passed to .github/scripts/test-areas.mjs. | no | linkwarden | tests | .github/workflows/e2e-tests.yml:105, .github/workflows/e2e-tests.yml:110 | yes |  | `[{"where": "ci", "at": ".github/workflows/e2e-tests.yml:99", "how": "reference"}]` |  |
| AREAS | JSON list of CI test area names verified against .github/scripts/test-areas.mjs. | no | linkwarden | tests | .github/scripts/test-areas.mjs:107 | no |  | `[{"where": "ci", "at": ".github/workflows/unit-tests.yml:36", "how": "reference"}, {"where": "ci", "at": ".github/workflows/integration-tests.yml:54", "how": "reference"}, {"where": "ci", "at": ".github/workflows/e2e-tests.yml:101", "how": "reference"}]` | CI matrix test-area partitioning |
| EXPO_TOKEN | Expo EAS authentication token required to run mobile-release.yml EAS builds and store submissions. | yes | @linkwarden/mobile | builds, release | .github/workflows/mobile-release.yml:61, .github/workflows/mobile-release.yml:124, .github/workflows/mobile-release.yml:187 | yes |  | `[{"where": "ci", "at": ".github/workflows/mobile-release.yml:61", "how": "secret"}]` |  |
| GH_TOKEN | GitHub token used by mobile-release.yml to upload Android APK drafts to linkwarden/builds. | yes | @linkwarden/mobile | release | .github/workflows/mobile-release.yml:212 | no |  | `[{"where": "ci", "at": ".github/workflows/mobile-release.yml:212", "how": "secret"}]` | draft APK release publishing to linkwarden/builds |
| APPLE_DIST_CERT_P12 | Base64-encoded Apple Mac App Distribution certificate (.p12) used when signing Safari releases in CI. | yes | Linkwarden for Safari | builds, release | .github/workflows/extension-build.yml:220 | yes |  | `[{"where": "ci", "at": ".github/workflows/extension-build.yml:220", "how": "secret"}]` |  |
| APPLE_INSTALLER_CERT_P12 | Base64-encoded Apple Mac Installer Distribution certificate (.p12) used when exporting Safari .pkg installers in CI. | yes | Linkwarden for Safari | builds, release | .github/workflows/extension-build.yml:221 | yes |  | `[{"where": "ci", "at": ".github/workflows/extension-build.yml:221", "how": "secret"}]` |  |
| APPLE_CERT_PASSWORD | Passphrase decrypting the Apple signing .p12 certificates in extension-build.yml. | yes | Linkwarden for Safari | builds, release | .github/workflows/extension-build.yml:222 | yes |  | `[{"where": "ci", "at": ".github/workflows/extension-build.yml:222", "how": "secret"}]` |  |
| ASC_KEY_P8 | Base64-encoded App Store Connect API .p8 private key used by xcodebuild for provisioning. | yes | Linkwarden for Safari | builds, release | .github/workflows/extension-build.yml:223 | yes |  | `[{"where": "ci", "at": ".github/workflows/extension-build.yml:223", "how": "secret"}]` |  |
| ASC_KEY_ID | App Store Connect API key ID passed to xcodebuild archive and exportArchive. | yes | Linkwarden for Safari | builds, release | .github/workflows/extension-build.yml:257 | yes |  | `[{"where": "ci", "at": ".github/workflows/extension-build.yml:257", "how": "secret"}]` |  |
| ASC_ISSUER_ID | App Store Connect API issuer UUID passed to xcodebuild archive and exportArchive. | no | Linkwarden for Safari | builds, release | .github/workflows/extension-build.yml:258 | yes |  | `[{"where": "ci", "at": ".github/workflows/extension-build.yml:258", "how": "secret"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| @linkwarden/web | Authentication pages | form | signIn("credentials" | Web credentials sign-in form; any person can register on /register when NEXT_PUBLIC_DISABLE_REGISTRATION is not true (the first user gets id 1 and defaults to instance administrator). | apps/web/pages/login.tsx:48 | apps/web/lib/api/verifyByCredentials.ts:27 | `{"from": "registration", "env": [], "at": "apps/web/pages/register.tsx:71"}` | Credentials sign-in and email verification, Link creation and background preservation, Preserved archive viewing and highlighting, Full-text search indexing and querying, Bookmark import and data export, Stripe subscription checkout and webhook sync, Subscription team invitation email, Admin user administration and preservation purge |  |
| @linkwarden/web | Authentication pages | form | signIn("credentials" | Web credentials sign-in using the seeded database account user1 (and user2, user3) created by packages/prisma/seed.js with emailVerified set. | apps/web/pages/login.tsx:48 | apps/web/lib/api/verifyByCredentials.ts:27 | `{"from": "seed", "env": [], "at": "packages/prisma/seed.js:22", "user": "user1", "documented_in": "apps/mobile/.maestro/README.md:14"}` | Credentials sign-in and email verification, Admin user administration and preservation purge |  |
| @linkwarden/web | Authentication pages | form | signIn("credentials" | Web Playwright E2E setup registers TEST_USERNAME/TEST_PASSWORD via POST /api/v1/users, logs in on /login, and saves browser storageState. | apps/web/pages/login.tsx:48 | apps/web/lib/api/verifyByCredentials.ts:27 | `{"from": "fixture", "env": ["TEST_USERNAME", "TEST_PASSWORD"], "at": "apps/web/e2e/tests/global/setup.dashboard.ts:8"}` | tests of @linkwarden/web |  |
| @linkwarden/web | Authentication pages | form | config?.DEMO | Optional read-only demo account whose credentials are displayed on /login when NEXT_PUBLIC_DEMO=true. | apps/web/pages/login.tsx:93 | apps/web/lib/api/verifyByCredentials.ts:59 | `{"from": "none", "env": ["NEXT_PUBLIC_DEMO_USERNAME", "NEXT_PUBLIC_DEMO_PASSWORD"], "at": "apps/web/pages/api/v1/config/index.ts:40"}` | Credentials sign-in and email verification |  |
| @linkwarden/web | Authentication pages | external provider | signIn(method, {}) | Web OAuth/OIDC SSO sign-in across up to 58 configurable NextAuth providers. | apps/web/pages/login.tsx:82 | apps/web/pages/api/v1/auth/[...nextauth].ts:149 | `{"from": "external", "env": ["NEXT_PUBLIC_OIDC_ENABLED", "OIDC_CLIENT_ID", "OIDC_CLIENT_SECRET", "OIDC_WELLKNOWN_URL"], "at": "apps/web/lib/api/authProviders.ts:768"}` | OAuth and OIDC single sign-on | OAuth and OIDC identity providers |
| @linkwarden/web | Authentication pages | external provider | signIn(method, {}) | Local mock OIDC provider used in CI e2e-email tests to sign in scripted identities without an external IdP. | apps/web/pages/login.tsx:82 | apps/web/pages/api/v1/auth/[...nextauth].ts:149 | `{"from": "fixture", "env": ["E2E_OIDC_URL", "OIDC_CLIENT_ID", "OIDC_CLIENT_SECRET", "OIDC_WELLKNOWN_URL"], "at": "apps/web/e2e/support/oidc-provider.mjs:73"}` | tests of @linkwarden/web, OAuth and OIDC single sign-on | OAuth and OIDC identity providers |
| @linkwarden/web |  | token | export default async function session | Clients exchange username and password at POST /api/v1/session for a long-lived JWT bearer token validated by verifyToken. | apps/web/pages/api/v1/session/index.ts:8 | apps/web/lib/api/verifyToken.ts:10 | `{"from": "registration", "env": [], "at": "apps/web/lib/api/controllers/users/postUser.ts:91"}` | Browser extension quick capture and omnibox search, Mobile offline cache synchronization |  |
| @linkwarden/web |  | api key | export default async function tokens | Personal API access tokens created in /settings/access-tokens (POST /api/v1/tokens) and sent in Authorization: Bearer headers. | apps/web/pages/api/v1/tokens/index.ts:6 | apps/web/lib/api/verifyToken.ts:10 | `{"from": "registration", "env": [], "at": "apps/web/lib/api/controllers/tokens/postToken.ts:80"}` | Browser extension quick capture and omnibox search, Mobile offline cache synchronization |  |
| @linkwarden/web | Extension popup and options | form | await getSession( | Extension options form signs in with username/password via POST /api/v1/session; extension E2E tests dynamically register and authenticate fresh users. | apps/extension/src/@/components/OptionsForm.tsx:147 | apps/web/pages/api/v1/session/index.ts:8 | `{"from": "fixture", "env": [], "at": "apps/extension/e2e/data/api.ts:21"}` | tests of @linkwarden/extension, Browser extension quick capture and omnibox search |  |
| @linkwarden/web | Extension popup and options | api key | await saveConfig( | Extension options form accepts a pre-generated Linkwarden API key stored in browser.storage.local. | apps/extension/src/@/components/OptionsForm.tsx:198 | apps/web/lib/api/verifyToken.ts:10 | `{"from": "registration", "env": [], "at": "apps/web/pages/api/v1/tokens/index.ts:6"}` | Browser extension quick capture and omnibox search |  |
| @linkwarden/web | Mobile authentication and subscription screens | form | export default function LoginSheet() | Mobile LoginSheet authenticates with username/email and password via POST /api/v1/session; Maestro E2E flows default to seeded user1. | apps/mobile/components/ActionSheets/LoginSheet.tsx:23 | apps/web/pages/api/v1/session/index.ts:8 | `{"from": "seed", "env": ["TEST_USERNAME", "TEST_PASSWORD"], "at": "packages/prisma/seed.js:22", "user": "user1", "documented_in": "apps/mobile/.maestro/README.md:14"}` | tests of @linkwarden/mobile, Mobile offline cache synchronization |  |
| @linkwarden/web | Mobile authentication and subscription screens | api key | fetch(instance + "/api/v1/users/me" | Mobile LoginSheet supports pasting an API access token validated against GET /api/v1/users/me and saved in Expo SecureStore. | apps/mobile/store/auth.ts:349 | apps/web/lib/api/verifyToken.ts:10 | `{"from": "registration", "env": [], "at": "apps/web/pages/api/v1/tokens/index.ts:6"}` | Mobile offline cache synchronization |  |
| @linkwarden/web | Mobile authentication and subscription screens | external provider | AppleAuthentication.signInAsync | Native iOS Sign in with Apple exchanging an Apple identityToken at POST /api/v1/auth/mobile/apple. | apps/mobile/store/auth.ts:463 | apps/web/pages/api/v1/auth/mobile/apple.ts:10 | `{"from": "external", "env": ["NEXT_PUBLIC_APPLE_ENABLED", "APPLE_BUNDLE_ID"], "at": "apps/web/pages/api/v1/auth/mobile/apple.ts:10"}` | Mobile native Apple and Google sign-in | Sign in with Apple |
| @linkwarden/web | Mobile authentication and subscription screens | external provider | GoogleSignin.signIn() | Native mobile Google Sign-In exchanging a Google identityToken at POST /api/v1/auth/mobile/google. | apps/mobile/store/auth.ts:535 | apps/web/pages/api/v1/auth/mobile/google.ts:9 | `{"from": "external", "env": ["NEXT_PUBLIC_GOOGLE_ENABLED", "GOOGLE_CLIENT_ID", "EXPO_PUBLIC_GOOGLE_WEB_CLIENT_ID", "EXPO_PUBLIC_GOOGLE_IOS_CLIENT_ID"], "at": "apps/web/pages/api/v1/auth/mobile/google.ts:9"}` | Mobile native Apple and Google sign-in | Google OAuth |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Sibling repositories docs.linkwarden.app (linkwarden/docs) and linkwarden.app (linkwarden/website) | Referenced in AGENTS.md and README.md but hosted outside this checkout. |
| 58 individual optional OAuth/OIDC SSO providers in apps/web/lib/api/authProviders.ts | Grouped under the single external node 'OAuth and OIDC identity providers' (except Apple and Google which have dedicated mobile auth endpoints) rather than 58 separate nodes. |
| Trial-end email worker execution | apps/worker/workers/trialEndEmailWorker.ts is implemented but its invocation is commented out at apps/worker/worker.ts:19. |
| Non-source repository folders assets/ and patches/ | Static README media assets and patch-package diffs applied at install time; not runtime architectural components. |
| Crowdin opening the i18n pull requests that .github/workflows/locale-action.yml rewrites | crowdin.yml:2 maps the locale files and locale-action.yml:13 handles pull requests from the i18n branch, but no file of the checkout ties that branch to Crowdin; the integration is configured outside the repository. |

### Of the graph

| what | class |
| --- | --- |
| Next.js Pages Router (apps/web/pages/) and Expo Router (apps/mobile/app/) derive URL paths from filesystem paths rather than explicit router registrations | file_based_routing |
| Colocated unit test files under apps/web/pages/api/**/*.test.ts are excluded from production routes by a webpack NormalModuleReplacementPlugin in apps/web/next.config.js:33 | build_time_filter |
| apps/web/lib/api/authProviders.ts dynamically constructs up to 58 optional OAuth/OIDC NextAuth providers from environment flags; individual provider external calls are not enumerated one by one | dynamic_registration |
| Web (109 components) and mobile (41 components) UI callers invoke REST endpoints indirectly through shared TanStack Query hooks in packages/router; graph.routes joins the hooks and direct fetch/axios call sites rather than every React component calling a hook | large_fanout |
| apps/mobile/app/verify-email.tsx:45 posts to /api/v1/auth/verify-email-token, which has no matching API route file in apps/web/pages/api/v1/auth/ (only verify-email.ts exists) | unmatched_caller |
| apps/worker/workers/trialEndEmailWorker.ts is implemented and imported in apps/worker/worker.ts:6, but its startup call is commented out on apps/worker/worker.ts:19 | unused |
| Webhook destination URLs for Stripe, Apple App Store Server Notifications, and Google Play Cloud Pub/Sub are configured in external provider dashboards outside this repository | outside_repository |
| Sibling repositories linkwarden/docs and linkwarden/website are referenced in AGENTS.md and README.md but live outside this checkout | outside_repository |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| @linkwarden/prisma | No automated test files under packages/prisma | Prisma schema and migrations are exercised indirectly by *.integration.test.ts in apps/web, apps/worker, and packages/lib. | no_tests |
| @linkwarden/types | No automated test files under packages/types | Contains only TypeScript type declarations. | no_tests |
| Linkwarden for Safari | No automated tests for the macOS Safari container app | apps/extension/README.md:92 explicitly states that Safari has no automated tests. | no_tests |
| Linkwarden for Safari | No automated UI tests for Safari macOS wrapper | Playwright cannot load extensions into Safari; manual verification in Xcode/Safari is documented at apps/extension/README.md:92. | no_ui_tests |
| Linkwarden Extension | No automated tests for the Safari Web Extension native target | No XCTest target exists in apps/extension/safari/Linkwarden/Linkwarden.xcodeproj/project.pbxproj. | no_tests |
| linkwarden | No root-level debug command for the monorepo orchestrator | Root package.json only delegates to workspace scripts; debugging attaches to @linkwarden/web (NODE_OPTIONS=--inspect next dev) or @linkwarden/worker (tsx --inspect worker.ts). | no_debug |
| @linkwarden/extension | No declared CLI debug command for the browser extension | MV3 extensions are inspected interactively via Chrome/Firefox browser DevTools. | no_debug |
| @linkwarden/mobile | No declared CLI debug command for the Expo mobile app | React Native/Expo debugging is attached interactively via the Expo dev menu and React Native DevTools. | no_debug |
| @linkwarden/prisma | No debug command for Prisma Studio or schema package | Prisma CLI tools are not attached via a Node debugger; SQL query logging is enabled via DEBUG=true. | no_debug |
| @linkwarden/filesystem | No debug command for @linkwarden/filesystem | Library package that is not started directly. | no_debug |
| @linkwarden/lib | No debug command for @linkwarden/lib | Library package that is not started directly. | no_debug |
| @linkwarden/router | No debug command for @linkwarden/router | Library package that is not started directly. | no_debug |
| @linkwarden/types | No debug command for @linkwarden/types | Type-only package that is not started directly. | no_debug |
| Linkwarden for Safari | No CLI debug command for Linkwarden for Safari | Debugging is launched interactively in Xcode on macOS. | no_debug |
| Linkwarden Extension | No CLI debug command for Linkwarden Extension | Safari Web Extensions are debugged interactively via Safari Web Inspector and Xcode. | no_debug |
| @linkwarden/prisma | Listening port of prisma studio (packages/prisma/package.json:14 and package.json:22) | No file in the repository specifies a --port flag; Prisma Studio uses its own default port. | port_not_declared |
| @linkwarden/extension | Listening port of vite preview (apps/extension/package.json:15) | Neither apps/extension/package.json nor apps/extension/vite.config.ts declares a preview port. | port_not_declared |
| linkwarden | format (package.json:24), update:browserslist-db (package.json:14), and CI release/maintenance workflows (release-container.yml, release-edge-container.yml, locale-action.yml, check-branch.yml, close-inactive-issues.yml, reopen-issues-on-comment.yml) | Formatting, dependency-db upkeep, container publishing, and GitHub issue/PR automation are outside the five command kinds. | other_kind |
| @linkwarden/web | lint (apps/web/package.json:13), format (apps/web/package.json:15), and one-off migration scripts under apps/web/scripts/migration/ | Linting, formatting, and legacy data-upgrade scripts are outside the five command kinds. | other_kind |
| @linkwarden/worker | typecheck (tsc --noEmit at apps/worker/package.json:7) | Static type-checking without emitting output is outside the five command kinds. | other_kind |
| @linkwarden/extension | lint (apps/extension/package.json:13), lint:firefox (apps/extension/package.json:14, .github/workflows/extension-build.yml:131), and bump:build (apps/extension/package.json:12) | Linting and Xcode build-number bumping are outside the five command kinds. | other_kind |
| @linkwarden/mobile | lint (apps/mobile/package.json:15), eas submit (.github/workflows/mobile-release.yml:86,149), and gh release create (.github/workflows/mobile-release.yml:216) | Linting and app-store / GitHub release publishing are outside the five command kinds. | other_kind |
| Linkwarden for Safari | xcodebuild -exportArchive (.github/workflows/extension-build.yml:296) | Exporting a signed .pkg installer for App Store Connect is a release step outside the five command kinds. | other_kind |
| @linkwarden/prisma | Hardcoded default password for seeded users at packages/prisma/seed.js:11 (also documented at apps/mobile/.maestro/README.md:14,58 and defaulted in Maestro flows such as apps/mobile/.maestro/subflows/login.yaml:18 and apps/mobile/.maestro/email/login-with-code.yaml:12,24) | Literal password written in seed script and Maestro test docs/flows; value was not copied. | secret_in_source |
| @linkwarden/web | Hardcoded E2E test passwords and CI test secrets at apps/web/e2e/.env.example:2, apps/web/e2e/data/user.ts:13, apps/extension/e2e/data/api.ts:25, .github/workflows/build.yml:13, .github/workflows/integration-tests.yml:25,35,36, and .github/workflows/e2e-tests.yml:29,39,40,44,81 | Literal non-production test credentials written directly in E2E helpers and workflow files; values were not copied. | secret_in_source |
| @linkwarden/web | Optional third-party integrations (Stripe, Apple App Store Server API, Google Play Publisher API, PostHog, S3, SMTP, AI LLM APIs, and 58 OAuth/OIDC IdPs) | End-to-end verification of billing, analytics, AI tagging, or real SSO requires credentials from external accounts; local runs and CI tests work without them (using local mail-sink.mjs and oidc-provider.mjs for email/OIDC tests). | external_account_required |
| @linkwarden/mobile | EAS builds/submissions and native Apple/Google sign-in or IAP purchases | Building/submitting via EAS requires EXPO_TOKEN and Apple/Google developer accounts; local self-hosted credentials flows work with a local server. | external_account_required |
| @linkwarden/web | Individual environment variables for 55 additional optional NextAuth OAuth/OIDC providers in .env.sample:117-487 and apps/web/lib/api/authProviders.ts | Most follow the optional pattern (NEXT_PUBLIC_<PROVIDER>_ENABLED, <PROVIDER>_CLIENT_ID, <PROVIDER>_CLIENT_SECRET, etc.) already represented by generic OIDC, Apple, and Google; the exceptions were not entered one by one: GITHUB_ID and GITHUB_SECRET (authProviders.ts:412), AZURE_AD_B2C_TENANT_NAME and AZURE_AD_B2C_PRIMARY_USER_FLOW (authProviders.ts:247-248), FOURSQUARE_APIVERSION (authProviders.ts:374), GITLAB_AUTH_URL (authProviders.ts:426), while .env.sample also names BUNGIE_API_KEY and ATLASSIAN_SCOPE, which authProviders.ts does not read. | not_established |
| linkwarden | Full environment variable reference documentation and self-hosting guides | Hosted in sibling repository linkwarden/docs (docs.linkwarden.app) referenced by .env.sample:1 and AGENTS.md:123. | outside_repository |
