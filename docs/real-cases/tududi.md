# tududi (`tududi`)

Written by `python tests/references/case_pages.py` from the references in `examples/tududi/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/chrisvel/tududi.git |
| commit | 71da9d7b34dfd1600657e9c5ddf40420206fd263 |
| licence | MIT |
| why | Full-stack self-hosted and hosted task, project, note, and habit manager packaged as a single npm root (React/TypeScript/Webpack SPA with PWA offline queue, Express + Sequelize/PostgreSQL API, server-rendered EJS marketing site, CalDAV server and remote sync, HTTP and stdio MCP server, 17+ scheduled jobs, Telegram polling, OIDC/MFA auth, and Stripe/Paddle/Lemon Squeezy hosted billing) with Jest and Playwright suites. |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 96 |
| flows | 40 |
| flow steps | 222 |
| modules | 1 |
| entry points | 650 |
| routes joined to callers | 316 |
| external calls | 38 |
| stores | 73 |
| declared commands | 49 |
| proposed commands | 2 |
| environment variables | 201 |
| of which secret | 31 |
| logins | 11 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode | where |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tududi | altro |  |  |  | Full-stack self-hosted and hosted task, project, note, habit, and daily planning system packaged as one npm root with an Express/PostgreSQL backend, React/Webpack PWA frontend, EJS marketing site, CalDAV server, MCP server, and CI/release automation. | . | `[{"at": "package.json:2", "has": "\"name\": \"tududi\""}, {"at": "package.json:3", "has": "\"version\": \"v2.0.0\""}]` |  |  |  |  |  |  |  |
| Web app | applicazione |  | tududi | Browser | React and TypeScript single-page application bundled by Webpack with a PWA service worker for offline caching, background mutation sync, and Web Push. | frontend, public, webpack.config.js, tsconfig.json, tailwind.config.js, postcss.config.js, babel.config.js, jest.config.js | `[{"at": "webpack.config.js:34", "has": "entry: './frontend/index.tsx'"}, {"at": "frontend/index.tsx:116", "has": "createRoot(container)"}]` |  |  |  |  |  |  |  |
| Marketing site | applicazione |  | tududi | Browser | Server-rendered EJS marketing, Cloud pricing, legal, and contact website served by Express host-switching on TUDUDI_LANDING_HOSTS. | backend/modules/landing | `[{"at": "backend/app.js:291", "has": "landingModule.hostSwitch(config.landing)"}, {"at": "backend/modules/landing/routes.js:46", "has": "views', 'landing.ejs'"}]` |  |  |  |  |  |  |  |
| Backend API | servizio o API |  | tududi |  | Express HTTP server providing versioned REST APIs (/api and /api/v1), CalDAV/WebDAV endpoints, HTTP MCP endpoint, host-switched blog SSR, scheduled cron jobs, and Telegram polling. | backend/app.js, backend/config/authConfig.js, backend/config/config.js, backend/config/hostedConfig.js, backend/config/plans.js, backend/config/quotes.yml, backend/config/swagger.js, backend/middleware, backend/modules/admin, backend/modules/admin-ai-usage, backend/modules/ai-assistant, backend/modules/apprise, backend/modules/areas, backend/modules/auth, backend/modules/backup, backend/modules/billing, backend/modules/blog, backend/modules/caldav, backend/modules/calendar-feeds, backend/modules/comments, backend/modules/daily-plan, backend/modules/demo, backend/modules/everyone, backend/modules/feature-flags, backend/modules/feedback, backend/modules/goals, backend/modules/groups, backend/modules/habits, backend/modules/inbox, backend/modules/mcp/routes.js, backend/modules/mcp/controller.js, backend/modules/mcp/httpTransport.js, backend/modules/mcp/middleware.js, backend/modules/mcp/index.js, backend/modules/members, backend/modules/mfa, backend/modules/notes, backend/modules/notifications, backend/modules/oauth, backend/modules/oidc, backend/modules/onboarding, backend/modules/people, backend/modules/projects, backend/modules/push, backend/modules/quotes, backend/modules/reports, backend/modules/search, backend/modules/shares, backend/modules/spreadsheets, backend/modules/tags, backend/modules/tasks, backend/modules/telegram, backend/modules/templates, backend/modules/url, backend/modules/users, backend/modules/views, backend/modules/webhooks, backend/services, backend/shared, backend/utils, backend/emails, backend/cmd, backend/docs, backend/scripts, backend/seeders, backend/tests, backend/jest.config.js, backend/eslint.config.js, backend/.env.example, backend/.prettierignore, backend/.prettierrc.json | `[{"at": "backend/app.js:24", "has": "const app = express();"}, {"at": "backend/app.js:673", "has": "app.listen(config.port, config.host"}]` |  |  |  |  |  |  |  |
| MCP stdio server | servizio o API |  | tududi |  | Standalone Model Context Protocol server over stdio exposing 65 task, project, note, habit, inbox, goal, tag, area, view, comment, and people tools authenticated by TUDUDI_API_TOKEN. | backend/modules/mcp/server.js, backend/modules/mcp/toolRegistry.js, backend/modules/mcp/tools | `[{"at": "backend/modules/mcp/server.js:108", "has": "new StdioServerTransport()"}, {"at": "package.json:60", "has": "\"mcp:start\": \"cd backend && node modules/mcp/server.js\""}]` |  |  |  |  |  |  |  |
| Database | database |  | tududi | Postgres | PostgreSQL relational schema managed via Sequelize (62 models, 3 tag join tables, and the Sessions table) plus Umzug/sequelize-cli migrations and legacy SQLite upgrade guard. | backend/models, backend/config/db.js, backend/config/database.js, backend/config/database-settings.js, backend/config/legacySqlite.js, backend/migrations, .sequelizerc, backend/.sequelizerc | `[{"at": "backend/config/db.js:31", "has": "dialect: 'postgres'"}, {"at": "backend/models/index.js:6", "has": "new Sequelize(dbConfig)"}]` |  |  |  |  |  |  |  |
| E2E tests | altro |  | tududi |  | Playwright end-to-end Chromium browser test suite with dedicated PostgreSQL test database reset and local backend/frontend orchestration scripts. | e2e | `[{"at": "e2e/playwright.config.ts:9", "has": "export default defineConfig("}, {"at": "e2e/bin/run-e2e.sh:127", "has": "npx playwright test --config=e2e/playwright.config.ts"}]` |  |  |  |  |  |  |  |
| Container and release scripts | altro |  | tududi |  | Multi-stage Docker image definition, production and development Compose stacks, runtime entrypoint, PostgreSQL backup script, dev launcher, release scripts, and i18n translation sync configuration. | Dockerfile, .dockerignore, docker-compose.yml, docker-compose.dev.yml, scripts, linguaisync.config.js, .env.example | `[{"at": "Dockerfile:7", "has": "FROM --platform=$BUILDPLATFORM node:22-alpine AS builder"}, {"at": "docker-compose.yml:27", "has": "image: chrisvel/tududi:latest"}]` |  |  |  |  |  |  |  |
| Repository automation | altro |  | tududi |  | GitHub Actions workflows for continuous integration, multi-architecture Docker publishing and releases, and repository contribution/CodeQL settings. | .github | `[{"at": ".github/workflows/ci.yml:1", "has": "name: CI"}, {"at": ".github/workflows/release.yml:1", "has": "name: Release"}]` |  |  |  |  |  |  |  |
| Sign-in and registration | schermata |  | Web app | Browser | Authentication screens for email/password login, TOTP/recovery-code MFA prompt, OIDC SSO buttons and callback, registration with Turnstile CAPTCHA, password reset, member sign-in link redemption, and one-click demo entry. | frontend/components/Login.tsx, frontend/components/Register.tsx, frontend/components/DemoEntry.tsx, frontend/components/Auth | `[{"at": "frontend/App.tsx:814", "has": "path=\"/login\" element={<Login />}"}, {"at": "frontend/App.tsx:816", "has": "path=\"/register\" element={<Register />}"}]` | GET /login, GET /register, GET /forgot-password, GET /reset-password, GET /sign-in-link, GET /auth/callback/:provider, GET /demo |  |  |  |  |  |  |
| Onboarding welcome | schermata |  | Web app | Browser | First-run starter template picker and embedded YouTube welcome video shown before entering Today. | frontend/components/Onboarding, frontend/utils/onboardingService.ts | `[{"at": "frontend/App.tsx:445", "has": "path=\"/welcome\""}, {"at": "frontend/components/Onboarding/Welcome.tsx:54", "has": "youtube-nocookie.com/embed"}]` | GET /welcome |  |  |  |  |  |  |
| Today and daily plan | schermata |  | Web app | Browser | Daily workspace and Plan My Day interactive prioritization, time-estimation, and wrap-up screens. | frontend/components/DailyPlan, frontend/store/dailyPlanStore.ts, frontend/utils/dailyPlanService.ts | `[{"at": "frontend/App.tsx:443", "has": "path=\"/today\" element={<TodayPage />}"}, {"at": "frontend/App.tsx:461", "has": "path=\"/today/plan\""}]` | GET /today, GET /today/plan |  |  |  |  |  |  |
| Inbox | schermata |  | Web app | Browser | Quick-capture and PWA share-target triage screen converting captured items and attachments into tasks, projects, or notes with NLP text analysis. | frontend/components/Inbox, frontend/components/Capture, frontend/utils/inboxService.ts, frontend/utils/shareTargetService.ts | `[{"at": "frontend/App.tsx:551", "has": "path=\"/inbox\" element={<InboxItems />}"}, {"at": "public/manifest.json:14", "has": "\"action\": \"/inbox\""}]` | GET /inbox |  |  |  |  |  |  |
| Tasks and boards | schermata |  | Web app | Browser | Task lists, upcoming queue, task detail view with subtasks, relations, comments, attachments, Eisenhower matrix, Kanban board, focus mode, and CSV/Excel import-export. | frontend/components/Tasks.tsx, frontend/components/Task, frontend/components/Eisenhower, frontend/components/Kanban, frontend/components/Focus, frontend/components/Spreadsheet, frontend/utils/tasksService.ts, frontend/utils/commentsService.ts, frontend/utils/spreadsheetService.ts | `[{"at": "frontend/App.tsx:503", "has": "path=\"/tasks\""}, {"at": "frontend/App.tsx:532", "has": "path=\"/boards/eisenhower\""}]` | GET /tasks, GET /upcoming, GET /task/:uid, GET /task/:uid/details, GET /boards/eisenhower, GET /boards/kanban |  |  |  |  |  |  |
| Projects and templates | schermata |  | Web app | Browser | Project directory, completed project history, project workspace with sharing and attachments, and reusable local or marketplace templates. | frontend/components/Projects.tsx, frontend/components/Project, frontend/components/Templates, frontend/utils/projectsService.ts, frontend/utils/templatesService.ts | `[{"at": "frontend/App.tsx:562", "has": "path=\"/projects\" element={<Projects />}"}, {"at": "frontend/App.tsx:561", "has": "path=\"/templates\" element={<Templates />}"}]` | GET /projects, GET /projects/completed, GET /project/:uidSlug, GET /templates |  |  |  |  |  |  |
| Areas, goals, and tags | schermata |  | Web app | Browser | Organization screens for Areas, Goals, Tags, saved smart Views, and universal search. | frontend/components/Areas.tsx, frontend/components/Area, frontend/components/Goals.tsx, frontend/components/Goal, frontend/components/Tags.tsx, frontend/components/Tag, frontend/components/Views.tsx, frontend/components/ViewDetail.tsx, frontend/components/View, frontend/components/UniversalSearch, frontend/utils/areasService.ts, frontend/utils/goalsService.ts, frontend/utils/tagsService.ts, frontend/utils/searchService.ts | `[{"at": "frontend/App.tsx:571", "has": "path=\"/areas\" element={<Areas />}"}, {"at": "frontend/App.tsx:581", "has": "path=\"/goals\" element={<Goals />}"}]` | GET /areas, GET /area/:uidSlug, GET /goals, GET /goal/:uidSlug, GET /tags, GET /tag/:uidSlug, GET /views, GET /views/:uid |  |  |  |  |  |  |
| Notes and public notes | schermata |  | Web app | Browser | Markdown notes workspace with CodeMirror editor, Mermaid diagrams, wiki backlinks, attachments, and unauthenticated public note reader. | frontend/components/Notes.tsx, frontend/components/Note, frontend/components/PublicNote, frontend/utils/notesService.ts, frontend/utils/publicNotesService.ts | `[{"at": "frontend/App.tsx:595", "has": "path=\"/notes\" element={<Notes />}"}, {"at": "frontend/App.tsx:375", "has": "path=\"/public/notes/:token\""}]` | GET /notes, GET /notes/:uid, GET /note/:uidSlug, GET /public/notes/:token |  |  |  |  |  |  |
| Habits | schermata |  | Web app | Browser | Recurring habit tracker and completion history screen. | frontend/components/Habits, frontend/utils/habitsService.ts | `[{"at": "frontend/App.tsx:552", "has": "path=\"/habits\" element={<Habits />}"}, {"at": "frontend/App.tsx:558", "has": "path=\"/habit/:uid\""}]` | GET /habits, GET /habit/:uid |  |  |  |  |  |  |
| Calendar | schermata |  | Web app | Browser | Calendar view displaying scheduled tasks alongside subscribed external iCal feeds and CalDAV sync settings. | frontend/components/Calendar.tsx, frontend/components/Calendar, frontend/components/CalendarFeeds, frontend/components/CalDAV, frontend/utils/calendarFeedsService.ts, frontend/utils/caldavService.ts | `[{"at": "frontend/App.tsx:601", "has": "path=\"/calendar\" element={<Calendar />}"}]` | GET /calendar |  |  |  |  |  |  |
| Insights and reports | schermata |  | Web app | Browser | AI daily brief, productivity analytics, and completion reports screens. | frontend/components/Insights, frontend/components/Productivity, frontend/components/AI, frontend/utils/aiAssistantService.ts, frontend/utils/taskEventService.ts | `[{"at": "frontend/App.tsx:540", "has": "path=\"/insights/daily-brief\""}, {"at": "frontend/App.tsx:548", "has": "path=\"/insights/reports\""}]` | GET /insights/daily-brief, GET /insights/productivity, GET /insights/reports |  |  |  |  |  |  |
| People, groups, and collaboration | schermata |  | Web app | Browser | People directory, Everyone shared collaborator board, group workspaces, in-app notifications dropdown, and feedback form. | frontend/components/People, frontend/components/Everyone, frontend/components/Groups, frontend/components/Notifications, frontend/components/Feedback, frontend/utils/peopleService.ts, frontend/utils/everyoneService.ts, frontend/utils/groupsService.ts, frontend/utils/membersService.ts, frontend/utils/sharesService.ts, frontend/utils/feedbackService.ts | `[{"at": "frontend/App.tsx:642", "has": "path=\"/people\" element={<PeopleList />}"}, {"at": "frontend/App.tsx:648", "has": "path=\"/everyone\""}]` | GET /people, GET /person/:uid, GET /everyone, GET /groups/:uid |  |  |  |  |  |  |
| Profile and settings | schermata |  | Web app | Browser | User profile, appearance, API keys, MFA, OIDC account linking, Telegram, Web Push, Apprise, webhooks, CalDAV, AI assistant settings, backup/restore, and hosted billing/subscription paywall. | frontend/components/Profile, frontend/components/Backup, frontend/components/Billing, frontend/components/About.tsx, frontend/utils/profileService.ts, frontend/utils/apiKeysService.ts, frontend/utils/mfaService.ts, frontend/utils/oidcService.ts, frontend/utils/backupService.ts, frontend/utils/billingService.ts, frontend/utils/paddleCheckout.ts, frontend/utils/pushService.ts, frontend/utils/appriseService.ts, frontend/utils/webhooksService.ts | `[{"at": "frontend/App.tsx:603", "has": "path=\"/profile\""}, {"at": "frontend/App.tsx:618", "has": "path=\"/backup\""}, {"at": "frontend/App.tsx:399", "has": "path=\"/subscription/new\""}]` | GET /profile, GET /backup, GET /subscription/new, GET /about |  |  |  |  |  |  |
| Admin console | schermata |  | Web app | Browser | Administrator dashboard for user/member/role management, MFA resets, OIDC configuration, billing overrides, AI usage metrics, feedback review, waitlist exports, and blog settings. | frontend/components/Admin, frontend/utils/adminBillingService.ts, frontend/utils/adminAiUsageService.ts, frontend/utils/adminEmailsService.ts, frontend/utils/adminOidcConfigService.ts, frontend/utils/adminWaitlistService.ts | `[{"at": "frontend/App.tsx:681", "has": "path=\"/admin\""}, {"at": "frontend/App.tsx:781", "has": "path=\"/admin/users\""}]` | GET /admin, GET /admin/users, GET /admin/billing, GET /admin/ai-usage, GET /admin/feedback, GET /admin/waitlist |  |  |  |  |  |  |
| Blog | schermata |  | Web app | Browser | Public blog reader built on publicly shared notes, rendered at /blog inside the SPA or at root on TUDUDI_BLOG_HOSTS. | frontend/components/Blog, frontend/utils/blogService.ts | `[{"at": "frontend/App.tsx:387", "has": "path=\"/blog/*\""}, {"at": "frontend/index.tsx:121", "has": "isBlogSite ? ("}]` | GET /blog/* |  |  |  |  |  |  |
| PWA service worker | funzionalità |  | Web app | Browser | Browser service worker caching static shell and GET API responses, queuing offline mutations, replaying them on Background Sync, and displaying incoming Web Push notifications. | public/sw.js, public/manifest.json, frontend/utils/swUtils.ts | `[{"at": "frontend/index.tsx:48", "has": "navigator.serviceWorker.register(swUrl)"}, {"at": "public/sw.js:353", "has": "self.addEventListener('push'"}]` |  |  |  |  |  |  |  |
| Offline sync queue | coda |  | Web app | Browser | Browser IndexedDB object store tududi-sync-queue holding offline API mutations tagged with sessionUserId until Background Sync replays them. | public/sw.js::openQueueDb, store:indexeddb/tududi-offline | `[{"at": "public/sw.js:6", "has": "const SYNC_QUEUE = 'tududi-sync-queue';"}, {"at": "public/sw.js:452", "has": "indexedDB.open('tududi-offline', 1)"}]` |  |  |  |  |  |  |  |
| Session cookie | entità |  | Web app | Browser | HTTP-only express-session cookie identifying the authenticated browser session backed by PostgreSQL Sessions. | backend/app.js::sessionMiddleware, store:cookies/connect.sid | `[{"at": "backend/app.js:245", "has": "const sessionMiddleware = session({"}]` |  |  |  |  |  |  |  |
| Landing and Cloud pages | schermata |  | Marketing site | Browser | Localized server-rendered EJS marketing homepage, Cloud pricing page, legal documents, and contact form with consent-gated Google Analytics and Dyneteq stats. | backend/modules/landing/views, backend/modules/landing/public, backend/modules/landing/locales, backend/modules/landing/i18n.js | `[{"at": "backend/modules/landing/routes.js:433", "has": "router.get(landingPaths,"}, {"at": "backend/modules/landing/views/partials/head-assets.ejs:10", "has": "https://dyneteq.com/admin/s.js"}]` | GET /, GET /cloud, GET /terms, GET /privacy, GET /refunds, GET /contact |  |  |  |  |  |  |
| Landing routes and stats | servizio o API |  | Marketing site |  | Host-switched marketing router handling waitlist captures, contact mail delivery, sitemap/robots generation, and background fetching of GitHub, Docker Hub, and Discord counts. | backend/modules/landing/routes.js, backend/modules/landing/stats.js, backend/modules/landing/index.js | `[{"at": "backend/modules/landing/routes.js:483", "has": "'/waitlist'"}, {"at": "backend/modules/landing/stats.js:34", "has": "https://api.github.com/repos/chrisvel/tududi"}]` | POST /waitlist, POST /contact, GET /robots.txt, GET /sitemap.xml |  |  |  |  |  |  |
| Auth and identity routes | autenticazione |  | Backend API |  | Session, API key (tt_*), OAuth2 JWT, OIDC SSO, TOTP MFA, Cloudflare Turnstile CAPTCHA, member sign-in link, CSRF, and demo sandbox authentication handlers. | backend/modules/auth, backend/modules/mfa, backend/modules/oidc, backend/modules/oauth, backend/modules/demo/routes.js, backend/middleware/auth.js, backend/middleware/captcha.js, backend/middleware/csrf.js, backend/config/authConfig.js | `[{"at": "backend/modules/auth/routes.js:43", "has": "router.post('/login'"}, {"at": "backend/middleware/auth.js:32", "has": "const requireAuth = async"}]` | POST /api/login, POST /api/login/mfa, POST /api/register, GET /api/verify-email, POST /api/forgot-password, POST /api/reset-password, POST /api/sign-in-link/redeem, POST /api/demo/login, GET /api/oidc/auth/:slug, GET /api/oidc/callback/:slug, GET /.well-known/oauth-protected-resource |  |  |  |  |  |  |
| Tasks, inbox, and daily plan routes | servizio o API |  | Backend API |  | Core task, subtask, recurrence, inbox capture/NLP analysis, daily plan, habit tracking, comment, onboarding starter, quote, and URL metadata preview API endpoints. | backend/modules/tasks/routes.js, backend/modules/tasks/events.js, backend/modules/tasks/order, backend/modules/tasks/relations, backend/modules/tasks/attachments.js, backend/modules/tasks/repository.js, backend/modules/tasks/operations, backend/modules/tasks/queries, backend/modules/tasks/core, backend/modules/inbox, backend/modules/daily-plan, backend/modules/comments, backend/modules/habits/routes.js, backend/modules/habits/controller.js, backend/modules/habits/service.js, backend/modules/habits/habitService.js, backend/modules/habits/habitEngine.js, backend/modules/onboarding, backend/modules/quotes, backend/modules/url | `[{"at": "backend/modules/tasks/routes.js:180", "has": "router.get('/tasks'"}, {"at": "backend/modules/inbox/routes.js:11", "has": "router.post('/inbox'"}]` | GET /api/tasks, POST /api/task, PATCH /api/task/:uid, DELETE /api/task/:uid, POST /api/inbox, GET /api/daily-plan, GET /api/habits, GET /api/url/title |  |  |  |  |  |  |
| Projects, organization, and notes routes | servizio o API |  | Backend API |  | API routes for projects, areas, goals, tags, private and public notes, saved views, local and marketplace templates, universal search, reports, and CSV/Excel spreadsheet import and export. | backend/modules/projects/routes.js, backend/modules/projects/controller.js, backend/modules/projects/service.js, backend/modules/projects/repository.js, backend/modules/projects/attachmentRoutes.js, backend/modules/areas, backend/modules/goals, backend/modules/tags, backend/modules/notes, backend/modules/views, backend/modules/templates, backend/modules/search, backend/modules/reports, backend/modules/spreadsheets | `[{"at": "backend/modules/projects/routes.js:58", "has": "router.get('/projects'"}, {"at": "backend/modules/spreadsheets/routes.js:97", "has": "'/imports'"}]` | GET /api/projects, POST /api/project, GET /api/areas, GET /api/goals, GET /api/notes, GET /api/public/notes/:token, GET /api/marketplace/templates, POST /api/imports, GET /api/export/tasks |  |  |  |  |  |  |
| Collaboration and people routes | servizio o API |  | Backend API |  | Workspace collaboration APIs for people contacts, member provisioning and sign-in links, user groups, resource sharing permissions, and the Everyone dashboard. | backend/modules/people, backend/modules/members, backend/modules/groups, backend/modules/shares, backend/modules/everyone | `[{"at": "backend/modules/members/routes.js:12", "has": "'/members'"}, {"at": "backend/modules/everyone/routes.js:8", "has": "router.get('/everyone'"}]` | GET /api/people, POST /api/members, POST /api/members/:id/sign-in-link, GET /api/groups, GET /api/shares, GET /api/everyone |  |  |  |  |  |  |
| Notifications and messaging routes | servizio o API |  | Backend API |  | API routes and outbound dispatchers for in-app notifications, Web Push VAPID subscriptions, Apprise server relay, Telegram bot setup and alerts, and HMAC-signed user webhooks. | backend/modules/notifications, backend/modules/push, backend/modules/apprise, backend/modules/telegram/routes.js, backend/modules/telegram/controller.js, backend/modules/telegram/service.js, backend/modules/telegram/telegramApi.js, backend/modules/telegram/telegramNotificationService.js, backend/modules/webhooks | `[{"at": "backend/modules/push/routes.js:10", "has": "router.post('/push/subscriptions'"}, {"at": "backend/modules/webhooks/routes.js:15", "has": "'/webhooks'"}]` | GET /api/notifications, POST /api/push/subscriptions, PUT /api/apprise/config, POST /api/telegram/start-polling, POST /api/webhooks |  |  |  |  |  |  |
| AI assistant routes | servizio o API |  | Backend API |  | AI assistant endpoints generating daily briefs, task insights, and project insights via OpenAI-compatible chat completions with usage tracking and SSRF protection. | backend/modules/ai-assistant, backend/modules/admin-ai-usage | `[{"at": "backend/modules/ai-assistant/routes.js:11", "has": "'/ai-assistant/daily-brief'"}, {"at": "backend/modules/ai-assistant/service.js:254", "has": "client.chat.completions.create"}]` | GET /api/ai-assistant/config, POST /api/ai-assistant/daily-brief, POST /api/ai-assistant/task-insights, POST /api/ai-assistant/project-insights, GET /api/admin/ai-usage |  |  |  |  |  |  |
| CalDAV and calendar feed routes | servizio o API |  | Backend API |  | CalDAV/WebDAV VTODO server for native calendar clients (Basic and Bearer auth), remote calendar management APIs, and read-only external iCal feed fetcher. | backend/modules/caldav/routes.js, backend/modules/caldav/api, backend/modules/caldav/webdav, backend/modules/caldav/protocol, backend/modules/caldav/icalendar, backend/modules/caldav/middleware, backend/modules/caldav/repositories, backend/modules/caldav/services/safe-request.js, backend/modules/calendar-feeds | `[{"at": "backend/modules/caldav/routes.js:33", "has": "router.all('/.well-known/caldav'"}, {"at": "backend/modules/calendar-feeds/routes.js:8", "has": "router.get('/calendar-feeds/events'"}]` | ALL /.well-known/caldav, PROPFIND /caldav/:username/tasks/, GET /caldav/:username/tasks/:uid, PUT /caldav/:username/tasks/:uid, POST /api/caldav/sync/calendars/:id, GET /api/calendar-feeds/events |  |  |  |  |  |  |
| Billing and subscriptions routes | servizio o API |  | Backend API |  | Hosted-mode subscription checkout, plan switching, customer portal, raw-body signed webhook receiver for Stripe, Paddle, and Lemon Squeezy, Paddle payment page, and entitlement gate. | backend/modules/billing, backend/middleware/entitlements.js, backend/services/entitlementsService.js, backend/config/plans.js | `[{"at": "backend/app.js:182", "has": "billing/webhook"}, {"at": "backend/modules/billing/routes.js:20", "has": "router.post('/billing/checkout'"}]` | GET /api/billing, POST /api/billing/checkout, POST /api/billing/portal, POST /api/billing/webhook, GET /billing/pay |  |  |  |  |  |  |
| User profile and backup routes | servizio o API |  | Backend API |  | Profile settings, avatar upload, password change, API key issuance/revocation, account erasure, and gzipped JSON user backup export/import endpoints. | backend/modules/users, backend/modules/backup, backend/services/backupService.js, backend/services/userDataTransfer.js, backend/services/accountErasureService.js | `[{"at": "backend/modules/users/routes.js:56", "has": "router.get('/profile'"}, {"at": "backend/modules/backup/routes.js:34", "has": "router.post('/backup/export'"}]` | GET /api/profile, PATCH /api/profile, DELETE /api/profile, POST /api/profile/api-keys, POST /api/backup/export, POST /api/backup/import |  |  |  |  |  |  |
| Admin, feedback, and blog routes | servizio o API |  | Backend API |  | Admin operations, manual user lifecycle emails, OIDC DB settings, waitlist management, feedback inbox, feature flags, visit tracking, and host-switched/API blog publishing. | backend/modules/admin, backend/modules/feedback, backend/modules/blog, backend/modules/feature-flags, backend/services/waitlistService.js, backend/services/visitService.js, backend/services/emailDeliveryService.js | `[{"at": "backend/modules/admin/routes.js:17", "has": "router.get('/admin/overview'"}, {"at": "backend/modules/blog/routes.js:13", "has": "router.get('/public/blog'"}]` | GET /api/admin/overview, GET /api/admin/users, PUT /api/admin/oidc-config, GET /api/admin/waitlist, POST /api/feedback, GET /api/public/blog, GET /api/feature-flags |  |  |  |  |  |  |
| MCP HTTP endpoint | servizio o API |  | Backend API |  | Streamable HTTP Model Context Protocol endpoint inside Express authenticated with API key or OAuth2 Bearer JWT. | backend/modules/mcp/routes.js, backend/modules/mcp/controller.js, backend/modules/mcp/httpTransport.js, backend/modules/mcp/middleware.js | `[{"at": "backend/modules/mcp/routes.js:22", "has": "'/mcp'"}, {"at": "backend/modules/mcp/httpTransport.js:81", "has": "new StreamableHTTPServerTransport"}]` | GET /api/mcp/status, GET /api/mcp/config, GET /api/mcp/tools, POST /api/mcp |  |  |  |  |  |  |
| Health and API docs | servizio o API |  | Backend API |  | Unauthenticated liveness and database/migration readiness probes plus auth-protected Swagger/OpenAPI documentation UI. | backend/services/healthService.js, backend/config/swagger.js, backend/docs/swagger | `[{"at": "backend/app.js:482", "has": "app.get(`${basePath}/health`"}, {"at": "backend/app.js:469", "has": "'/api-docs'"}]` | GET /api/health, GET /api/health/ready, GET /api-docs |  |  |  |  |  |  |
| Task scheduler | lavoro a orario |  | Backend API |  | Seventeen node-cron jobs guarded by PostgreSQL advisory locks: task and habit reminders, due/deferred task and project checks, Telegram summaries, token/rate-limit/visit cleanup, hosted trial lifecycle and erasure, and webhook delivery/summaries. | backend/modules/tasks/taskScheduler.js, backend/modules/tasks/taskReminderService.js, backend/modules/tasks/dueTaskService.js, backend/modules/tasks/deferredTaskService.js, backend/modules/tasks/taskSummaryService.js, backend/modules/projects/dueProjectService.js, backend/modules/habits/habitReminderService.js, backend/services/trialLifecycleService.js, backend/services/engagementEmailService.js, backend/services/jobLock.js | `[{"at": "backend/modules/tasks/taskScheduler.js:110", "has": "cron.schedule(cronExpression, jobHandler, jobConfig)"}, {"at": "backend/app.js:627", "has": "await taskScheduler.initialize();"}]` |  |  |  |  |  |  |  |
| CalDAV sync scheduler | lavoro a orario |  | Backend API |  | Scheduled node-cron job (default every 15 minutes) acquiring a PostgreSQL advisory lock to pull and push tasks against remote CalDAV servers. | backend/modules/caldav/services/sync-scheduler.js, backend/modules/caldav/sync | `[{"at": "backend/modules/caldav/services/sync-scheduler.js:29", "has": "cron.schedule(cronExpression"}, {"at": "backend/app.js:631", "has": "await caldavSyncScheduler.initialize();"}]` |  |  |  |  |  |  |  |
| Telegram poller | lavoro a orario |  | Backend API |  | Leader-elected background interval poller reading Telegram getUpdates for configured users and saving incoming messages into Inbox. | backend/modules/telegram/telegramInitializer.js, backend/modules/telegram/telegramPoller.js | `[{"at": "backend/modules/telegram/telegramInitializer.js:26", "has": "tryBecomeLeader('telegram-poller')"}, {"at": "backend/modules/telegram/telegramPoller.js:615", "has": "setInterval(async () =>"}]` |  |  |  |  |  |  |  |
| Demo reset timer | lavoro a orario |  | Backend API |  | Periodic setInterval job (default every 60 minutes) wiping and re-seeding the public demo account when TUDUDI_DEMO_ENABLED=true. | backend/app.js::startServer, backend/modules/demo/service.js, backend/modules/demo/seed.js | `[{"at": "backend/app.js:640", "has": "setInterval(() => {"}, {"at": "backend/modules/demo/service.js:111", "has": "async function resetDemo("}]` |  |  |  |  |  |  |  |
| Uploads storage | filesystem |  | Backend API |  | On-disk upload directory (TUDUDI_UPLOAD_PATH, default backend/uploads or /app/uploads) storing avatars, project images, and task/inbox/project/note attachments served behind authentication and access control. | backend/services/entityAttachments.js, backend/modules/tasks/attachments.js, backend/middleware/uploadsAccess.js, backend/utils/attachment-utils.js, backend/utils/image-upload.js, store:files/uploads | `[{"at": "backend/app.js:376", "has": "express.static(config.uploadPath"}, {"at": "backend/config/config.js:349", "has": "process.env.TUDUDI_UPLOAD_PATH"}]` | GET /api/uploads/* |  |  |  |  |  |  |
| Backups storage | filesystem |  | Backend API |  | On-disk directory (TUDUDI_BACKUP_PATH, default backend/backups or /app/backups) holding per-user gzipped JSON backup archives and pg_dump exports. | backend/services/backupService.js::getBackupsDirectory, store:files/backups | `[{"at": "backend/config/config.js:354", "has": "process.env.TUDUDI_BACKUP_PATH"}, {"at": "backend/services/backupService.js:184", "has": "fs.writeFile(filePath, compressed)"}]` |  |  |  |  |  |  |  |
| Email delivery service | funzionalità |  | Backend API |  | Localized HTML/text email renderer and Nodemailer SMTP transport sending verification, password reset, member invite, trial lifecycle, engagement, security, and contact messages. | backend/services/emailService.js, backend/emails | `[{"at": "backend/services/emailService.js:49", "has": "nodemailer.createTransport(transportOptions)"}, {"at": "backend/services/emailService.js:108", "has": "transporter.sendMail(mailOptions)"}]` |  |  |  |  |  |  |  |
| User | entità |  | Database | Database | User accounts, roles, workspace accounts, MFA secrets and recovery codes, hashed API tokens, OIDC identities and nonces, member sign-in links, auth audit logs, and Express sessions. | backend/models/user.js, backend/models/role.js, backend/models/account.js, backend/models/user_mfa.js, backend/models/user_recovery_code.js, backend/models/api_token.js, backend/models/oidc_identity.js, backend/models/oidc_state_nonce.js, backend/models/memberSignInLink.js, backend/models/auth_audit_log.js, store:database/users, store:database/roles, store:database/accounts, store:database/api_tokens, store:database/oidc_identities, store:database/Sessions | `[{"at": "backend/models/user.js:1", "has": "DataTypes"}, {"at": "backend/app.js:36", "has": "new SequelizeStore"}]` |  |  |  |  |  |  |  |
| Task | entità |  | Database | Database | Tasks, habits, subtasks, recurrence completions, relations, activity events, comments and reactions, manual ordering, and attachment metadata. | backend/models/task.js, backend/models/task_event.js, backend/models/task_relation.js, backend/models/task_attachment.js, backend/models/recurringCompletion.js, backend/models/comment.js, backend/models/comment_reaction.js, backend/models/user_task_order.js, store:database/tasks, store:database/task_events, store:database/task_attachments, store:database/comments | `[{"at": "backend/models/index.js:11", "has": "require('./task')(sequelize)"}, {"at": "backend/models/index.js:140", "has": "Task.hasMany(TaskEvent"}]` |  |  |  |  |  |  |  |
| Inbox item | entità |  | Database | Database | Unprocessed capture items from the web app, PWA share target, MCP, or Telegram polling and their attachment metadata. | backend/models/inbox_item.js, backend/models/inbox_item_attachment.js, store:database/inbox_items, store:database/inbox_item_attachments | `[{"at": "backend/models/index.js:14", "has": "require('./inbox_item')(sequelize)"}]` |  |  |  |  |  |  |  |
| Project | entità |  | Database | Database | Projects, reusable project templates, attachments, and per-user area placement and ordering. | backend/models/project.js, backend/models/project_attachment.js, backend/models/user_project_area.js, backend/models/user_project_order.js, store:database/projects, store:database/project_attachments | `[{"at": "backend/models/index.js:10", "has": "require('./project')(sequelize)"}]` |  |  |  |  |  |  |  |
| Area and goal | entità |  | Database | Database | Life/work areas, long-term goals, and per-user display ordering. | backend/models/area.js, backend/models/goal.js, backend/models/user_area_order.js, backend/models/user_goal_order.js, store:database/areas, store:database/goals | `[{"at": "backend/models/index.js:9", "has": "require('./area')(sequelize)"}, {"at": "backend/models/index.js:50", "has": "require('./goal')(sequelize)"}]` |  |  |  |  |  |  |  |
| Note | entità |  | Database | Database | Markdown notes, public share tokens used by public notes and the blog, and note attachment records. | backend/models/note.js, backend/models/note_attachment.js, store:database/notes, store:database/note_attachments | `[{"at": "backend/models/index.js:13", "has": "require('./note')(sequelize)"}]` |  |  |  |  |  |  |  |
| Tag and view | entità |  | Database | Database | User and system tags, many-to-many tag join tables for tasks, notes, and projects, and saved custom views. | backend/models/tag.js, backend/models/view.js, store:database/tags, store:database/tasks_tags, store:database/notes_tags, store:database/projects_tags, store:database/views | `[{"at": "backend/models/index.js:206", "has": "through: 'tasks_tags'"}, {"at": "backend/models/index.js:27", "has": "require('./view')(sequelize)"}]` |  |  |  |  |  |  |  |
| Daily plan | entità |  | Database | Database | Daily plan containers and prioritized task items for each user and date. | backend/models/daily_plan.js, backend/models/daily_plan_item.js, store:database/daily_plans, store:database/daily_plan_items | `[{"at": "backend/models/index.js:48", "has": "require('./daily_plan')(sequelize)"}]` |  |  |  |  |  |  |  |
| Person and group | entità |  | Database | Database | People contacts (including auto-synced self-person rows), user groups, memberships, sharing permissions, and permission audit actions. | backend/models/person.js, backend/models/userGroup.js, backend/models/userGroupMember.js, backend/models/permission.js, backend/models/groupShare.js, backend/models/groupPermission.js, backend/models/action.js, store:database/people, store:database/user_groups, store:database/permissions | `[{"at": "backend/models/index.js:53", "has": "require('./person')(sequelize)"}, {"at": "backend/models/index.js:21", "has": "require('./permission')(sequelize)"}]` |  |  |  |  |  |  |  |
| Notification and webhook | entità |  | Database | Database | In-app notifications, browser Web Push subscriptions, user webhook configurations, queued/retried webhook deliveries, and lifecycle email delivery records. | backend/models/notification.js, backend/models/push_subscription.js, backend/models/webhook.js, backend/models/webhook_delivery.js, backend/models/email_delivery.js, store:database/notifications, store:database/push_subscriptions, store:database/webhooks, store:database/webhook_deliveries, store:database/email_deliveries | `[{"at": "backend/models/index.js:30", "has": "require('./notification')(sequelize)"}, {"at": "backend/models/index.js:66", "has": "require('./webhook')(sequelize)"}]` |  |  |  |  |  |  |  |
| Calendar and sync state | entità |  | Database | Database | Local and remote CalDAV calendar records, per-task sync ETags/conflicts, recurrence overrides, calendar tokens, and external iCal feed URLs. | backend/models/caldav_calendar.js, backend/models/caldav_remote_calendar.js, backend/models/caldav_sync_state.js, backend/models/caldav_occurrence_override.js, backend/models/calendar_token.js, backend/models/calendar_feed.js, store:database/caldav_calendars, store:database/caldav_remote_calendars, store:database/caldav_sync_state, store:database/calendar_feeds | `[{"at": "backend/models/index.js:40", "has": "require('./caldav_calendar')(sequelize)"}, {"at": "backend/models/index.js:47", "has": "require('./calendar_feed')(sequelize)"}]` |  |  |  |  |  |  |  |
| Billing and usage | entità |  | Database | Database | Hosted subscription state, idempotent payment provider webhook events, and monthly AI/resource usage counters. | backend/models/billing_account.js, backend/models/billing_event.js, backend/models/usage_counter.js, store:database/billing_accounts, store:database/billing_events, store:database/usage_counters | `[{"at": "backend/models/index.js:58", "has": "require('./billing_account')(sequelize)"}, {"at": "backend/models/index.js:63", "has": "require('./usage_counter')(sequelize)"}]` |  |  |  |  |  |  |  |
| Backup and import job | entità |  | Database | Database | Metadata rows for saved user backup files and staged CSV/Excel spreadsheet import jobs. | backend/models/backup.js, backend/models/import_job.js, store:database/backups, store:database/import_jobs | `[{"at": "backend/models/index.js:36", "has": "require('./backup')(sequelize)"}, {"at": "backend/models/index.js:68", "has": "require('./import_job')(sequelize)"}]` |  |  |  |  |  |  |  |
| Site and admin record | entità |  | Database | Database | Instance-wide settings (VAPID keys, OIDC DB config, registration toggle, blog root note), persistent rate-limit buckets, waitlist signups, anonymous visit counters, and user feedback. | backend/models/setting.js, backend/models/rate_limit.js, backend/models/waitlist_subscriber.js, backend/models/site_visit.js, backend/models/feedback.js, store:database/settings, store:database/rate_limits, store:database/waitlist_subscribers, store:database/site_visits, store:database/feedback | `[{"at": "backend/models/index.js:29", "has": "require('./setting')(sequelize)"}, {"at": "backend/models/index.js:60", "has": "require('./waitlist_subscriber')(sequelize)"}]` |  |  |  |  |  |  |  |
| CI workflow | altro |  | Repository automation | Github Actions | GitHub Actions CI pipeline running ESLint, database prepare/migrate verification on PostgreSQL 16, Jest backend tests, and Webpack frontend production build. | .github/workflows/ci.yml | `[{"at": ".github/workflows/ci.yml:13", "has": "test:"}, {"at": ".github/workflows/ci.yml:60", "has": "npm run backend:test"}]` |  |  |  |  |  |  |  |
| Docker publish workflow | altro |  | Repository automation | Github Actions | Multi-platform (linux/amd64 and linux/arm64) Docker image builder and publisher to Docker Hub and GHCR, GitHub Release creator, and Discord announcer. | .github/workflows/docker-publish.yml | `[{"at": ".github/workflows/docker-publish.yml:137", "has": "chrisvel/tududi"}, {"at": ".github/workflows/docker-publish.yml:211", "has": "ghcr.io/chrisvel/tududi"}]` |  |  |  |  |  |  |  |
| Release workflow | altro |  | Repository automation | Github Actions | Manual workflow_dispatch release pipeline cutting a semantic version tag, invoking Docker publish, and dispatching hosted deployment to tududi/ci. | .github/workflows/release.yml | `[{"at": ".github/workflows/release.yml:87", "has": "./scripts/create-version.sh --no-push"}, {"at": ".github/workflows/release.yml:130", "has": "repos/tududi/ci/dispatches"}]` |  |  |  |  |  |  |  |
| Account user | attore | external |  |  | Authenticated person managing tasks, projects, notes, habits, daily plans, backups, and personal integrations. |  | `[{"at": "frontend/components/Login.tsx:363", "has": "<form onSubmit={handleSubmit}>"}]` |  | frontend/components/Login.tsx:363, frontend/components/Tasks.tsx:388 |  |  |  |  |  |
| Administrator | attore | external |  |  | Instance administrator managing users, roles, OIDC settings, billing overrides, waitlist, feedback, AI usage, and blog setup. |  | `[{"at": "frontend/App.tsx:683", "has": "currentUser?.is_admin === true"}]` |  | backend/modules/admin/routes.js:17, frontend/App.tsx:683 |  |  |  |  |  |
| Visitor | attore | external |  |  | Unauthenticated person browsing the marketing site, blog, public notes, or opening the public demo sandbox. |  | `[{"at": "backend/modules/landing/views/landing.ejs:885", "has": "action=\"/waitlist\""}]` |  | backend/modules/landing/routes.js:433, frontend/components/PublicNote/PublicNotePage.tsx:34 |  |  |  |  |  |
| Developer | attore | external |  |  | Developer or maintainer running local development, tests, database scripts, or cutting releases. |  | `[{"at": "package.json:9", "has": "scripts/start-all-dev.sh"}]` |  | package.json:9, .github/workflows/release.yml:15 |  |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser or installed PWA running the React application, service worker, cookies, localStorage, and IndexedDB. |  | `[{"at": "public/index.html:5", "has": "width=device-width"}, {"at": "e2e/playwright.config.ts:25", "has": "Desktop Chrome"}]` |  | public/index.html:5, public/sw.js:35, e2e/playwright.config.ts:25 |  |  |  |  |  |
| CalDAV client | dispositivo | external |  |  | External CalDAV/VTODO application (such as Tasks.org, DAVx5, or Apple Reminders/accountsd) syncing tasks over WebDAV/CalDAV. |  | `[{"at": "backend/modules/caldav/routes.js:41", "has": "iOS accountsd probes PROPFIND"}]` |  | backend/modules/caldav/routes.js:41, backend/modules/caldav/routes.js:184 |  |  |  |  |  |
| MCP client | dispositivo | external |  |  | AI assistant host (such as Claude Desktop or a remote OAuth2 MCP client) invoking tududi tools over stdio or Streamable HTTP. |  | `[{"at": "backend/modules/mcp/server.js:26", "has": "Claude Desktop config"}]` |  | backend/modules/mcp/server.js:26, backend/modules/mcp/routes.js:20 |  |  |  |  |  |
| Postgres | database | external |  |  | PostgreSQL 16 server hosting all application tables, sessions, rate-limit counters, and job advisory locks. |  | `[{"at": "docker-compose.yml:11", "has": "image: postgres:16-alpine"}, {"at": "backend/config/db.js:31", "has": "dialect: 'postgres'"}]` |  | backend/config/db.js:31, docker-compose.yml:11, .github/workflows/ci.yml:18 | postgresql | provider | primary relational database and advisory lock coordinator | TCP SQL queries through Sequelize and pg |  |
| SMTP mail server | servizio o API | external |  |  | Operator-configured SMTP relay delivering verification, password reset, invite, trial lifecycle, engagement, security, and contact form emails. |  | `[{"at": "backend/services/emailService.js:49", "has": "nodemailer.createTransport"}]` |  | backend/services/emailService.js:49, backend/config/config.js:82 |  | provider | outgoing transactional, lifecycle, and contact email | SMTP protocol through Nodemailer |  |
| Telegram | servizio o API | external |  |  | Telegram Bot API (api.telegram.org) polled for user messages and called to send notifications and scheduled task summaries. |  | `[{"at": "backend/modules/telegram/telegramApi.js:4", "has": "https://api.telegram.org/bot"}]` |  | backend/modules/telegram/telegramApi.js:4, backend/modules/telegram/telegramPoller.js:137, backend/modules/telegram/service.js:22 | telegram | piattaforma di integrazione | two-way task capture bot and notification/summary channel | HTTPS polling (getUpdates) and sendMessage API calls |  |
| Openai | servizio o API | external |  |  | OpenAI or operator/user-configured OpenAI-compatible LLM API powering AI assistant features and linguaisync translations. |  | `[{"at": "backend/modules/ai-assistant/service.js:125", "has": "new OpenAI(options)"}]` |  | backend/modules/ai-assistant/service.js:4, backend/modules/ai-assistant/service.js:254, linguaisync.config.js:8 | openai | provider | LLM completions for daily brief, day planning, task/project insights, and dev locale translation | HTTPS chat completions via OpenAI SDK (configurable base URL for OpenAI-compatible servers) |  |
| Stripe | gateway | external |  |  | Stripe payment gateway used in hosted mode for subscriptions, billing portal, and webhook status sync. |  | `[{"at": "backend/modules/billing/providers/stripe.js:60", "has": "stripe.checkout.sessions.create"}]` |  | backend/modules/billing/stripeClient.js:27, backend/modules/billing/providers/stripe.js:60, backend/modules/billing/providers/stripe.js:113 | stripe | provider | hosted subscription checkout, customer portal, and billing webhooks | Stripe Node SDK API calls and signed HTTPS webhooks |  |
| Paddle | gateway | external |  |  | Paddle Billing API and Paddle.js client checkout used in hosted mode for subscriptions, invoices, and webhooks. |  | `[{"at": "backend/modules/billing/providers/paddle.js:19", "has": "https://api.paddle.com"}, {"at": "frontend/utils/paddleCheckout.ts:11", "has": "https://cdn.paddle.com/paddle/v2/paddle.js"}]` |  | backend/modules/billing/providers/paddle.js:19, backend/modules/billing/payPage.js:32, frontend/utils/paddleCheckout.ts:11 | paddle | provider | merchant-of-record subscription checkout, overlay widget, and billing webhooks | HTTPS API calls, browser Paddle.js overlay, and HMAC-signed webhooks |  |
| Lemon Squeezy | gateway | external |  |  | Lemon Squeezy billing API used in hosted mode for checkout, subscription management, and webhook updates. |  | `[{"at": "backend/modules/billing/providers/lemonsqueezy.js:16", "has": "https://api.lemonsqueezy.com/v1"}]` |  | backend/modules/billing/providers/lemonsqueezy.js:16, backend/modules/billing/providers/lemonsqueezy.js:130 | lemonsqueezy | provider | merchant-of-record subscription checkout, customer portal, and billing webhooks | HTTPS JSON:API calls and HMAC-signed webhooks |  |
| OpenID Connect provider | autenticazione | external |  |  | Administrator-configured OpenID Connect identity provider(s) supporting PKCE login, account linking, and Bearer JWT validation. |  | `[{"at": "backend/modules/oidc/service.js:32", "has": "Issuer.discover(config.issuer)"}]` |  | backend/modules/oidc/service.js:32, backend/modules/oidc/service.js:121, backend/modules/oidc/service.js:210 |  | provider | single sign-on identity and OAuth2 access token signing keys | browser OIDC redirects, authorization code exchange, discovery, and JWKS fetch |  |
| Cloudflare Turnstile | servizio o API | external |  |  | Cloudflare Turnstile widget and server-side token verification protecting registration, password reset, and verification resend. |  | `[{"at": "backend/middleware/captcha.js:15", "has": "https://challenges.cloudflare.com/turnstile/v0/siteverify"}]` |  | backend/middleware/captcha.js:15, frontend/components/Auth/CaptchaWidget.tsx:17 | cloudflare.turnstile | provider | bot protection CAPTCHA on public authentication forms | browser widget script and server HTTPS POST to siteverify |  |
| Browser push services | servizio o API | external |  |  | Browser vendor push endpoints (fcm.googleapis.com, push.apple.com, push.services.mozilla.com, notify.windows.com) delivering notifications to the PWA service worker. |  | `[{"at": "backend/modules/push/service.js:189", "has": "webpush.sendNotification("}]` |  | backend/modules/push/service.js:22, backend/modules/push/service.js:189 |  | provider | delivery of Web Push notifications to browsers (FCM, Apple, Mozilla, Windows) | VAPID-authenticated Web Push HTTPS POST via web-push |  |
| Apprise server | servizio o API | external |  |  | User-supplied apprise-api instance receiving forwarded tududi notifications. |  | `[{"at": "backend/modules/apprise/service.js:144", "has": "/notify/${encodeURIComponent(key)}"}]` |  | backend/modules/apprise/service.js:144 |  | piattaforma di integrazione | user-configured multi-channel notification relay | HTTPS POST to /notify/<key> on user-configured apprise-api server |  |
| Remote CalDAV servers | servizio o API | external |  |  | User-configured remote CalDAV servers (e.g. Nextcloud, Radicale, Fastmail) synchronized periodically and on demand. |  | `[{"at": "backend/modules/caldav/sync/pull-phase.js:98", "has": "method: 'REPORT'"}]` |  | backend/modules/caldav/sync/pull-phase.js:97, backend/modules/caldav/sync/push-phase.js:193 |  | piattaforma di integrazione | two-way remote VTODO/calendar synchronization | HTTPS CalDAV REPORT, PUT, and DELETE requests via axios |  |
| External calendar feeds | servizio o API | external |  |  | User-subscribed public or private iCalendar (.ics/webcal) URLs rendered on the Calendar screen. |  | `[{"at": "backend/modules/calendar-feeds/fetcher.js:98", "has": "axios.get(currentUrl"}]` |  | backend/modules/calendar-feeds/fetcher.js:98 |  | piattaforma di integrazione | read-only external iCalendar event sources | SSRF-guarded HTTPS GET requests for .ics files |  |
| User webhook endpoints | servizio o API | external |  |  | User-configured HTTP webhook receivers (such as Slack, Discord, or custom automation servers) notified on task events and scheduled summaries. |  | `[{"at": "backend/modules/webhooks/dispatcher.js:153", "has": "return safeRequest({"}]` |  | backend/modules/webhooks/dispatcher.js:153 |  | piattaforma di integrazione | outbound task event and summary delivery targets | HMAC-SHA256 signed HTTPS POST with retry queue |  |
| Templates marketplace | servizio o API | external |  |  | Optional operator-configured remote template marketplace browsed and installed from the Templates screen. |  | `[{"at": "backend/modules/templates/service.js:496", "has": "/api/marketplace/templates"}]` |  | backend/modules/templates/service.js:496, backend/modules/templates/service.js:549 |  | piattaforma di integrazione | remote catalog of installable project templates | HTTP GET requests to MARKETPLACE_URL with optional Bearer key |  |
| Jina Reader | servizio o API | external |  |  | r.jina.ai fallback proxy used when direct HTML fetch of a user-pasted URL fails to return title/Open Graph metadata. |  | `[{"at": "backend/modules/url/service.js:339", "has": "https://r.jina.ai/${normalizedUrl}"}]` |  | backend/modules/url/service.js:339 | jina-reader | provider | fallback URL metadata extraction proxy | HTTPS GET requests to https://r.jina.ai/<url> |  |
| Youtube | servizio o API | external |  |  | YouTube privacy-enhanced embed player shown during onboarding and YouTube thumbnail host used for URL previews. |  | `[{"at": "frontend/components/Onboarding/Welcome.tsx:54", "has": "youtube-nocookie.com/embed"}]` |  | frontend/components/Onboarding/Welcome.tsx:54, backend/modules/url/service.js:151 | youtube | provider | embedded onboarding welcome video and video thumbnail images | browser iframe to youtube-nocookie.com and thumbnail URLs on img.youtube.com |  |
| Google Analytics | servizio o API | external |  |  | Google Analytics 4 measurement property loaded dynamically on the marketing site when localStorage consent is granted. |  | `[{"at": "backend/modules/landing/views/partials/head-assets.ejs:26", "has": "www.googletagmanager.com/gtag/js"}]` |  | backend/modules/landing/views/partials/head-assets.ejs:26 | google.analytics | provider | consent-gated marketing site analytics | browser gtag.js script loaded only after visitor grants consent |  |
| Dyneteq analytics | servizio o API | external |  |  | Cookieless web analytics script loaded on the marketing site and on dedicated blog hosts. |  | `[{"at": "backend/modules/blog/hostSwitch.js:20", "has": "https://dyneteq.com"}]` |  | backend/modules/landing/views/partials/head-assets.ejs:10, backend/modules/blog/hostSwitch.js:20 |  | provider | cookieless page view statistics for marketing and blog hosts | deferred browser script from dyneteq.com |  |
| Github Actions | servizio o API | external |  |  | GitHub Actions runners executing tests, multi-platform container builds, GitHub Releases, and deployment dispatch. |  | `[{"at": ".github/workflows/ci.yml:14", "has": "runs-on: ubuntu-latest"}]` |  | .github/workflows/ci.yml:14, .github/workflows/docker-publish.yml:103, .github/workflows/release.yml:46 | github.actions | provider | runner of CI, multi-arch Docker publish, and release workflows | workflow files triggered by push, pull request, version tags, and manual dispatch |  |
| GitHub | servizio o API | external |  |  | GitHub platform hosting the source repository, releases, ghcr.io/chrisvel/tududi images, and public repository metadata. |  | `[{"at": ".github/workflows/docker-publish.yml:199", "has": "registry: ghcr.io"}]` |  | .github/workflows/docker-publish.yml:199, .github/workflows/docker-publish.yml:267, backend/modules/landing/stats.js:34 | github | provider | Git hosting, GitHub Releases, GHCR container registry, and public repository star stats | gh CLI/API calls, Docker pushes to ghcr.io, and HTTPS GET stats fetch |  |
| Docker Hub | altro | external |  |  | Docker Hub hosting node:22-alpine and postgres:16-alpine base images, chrisvel/tududi release images, and pull-count API. |  | `[{"at": ".github/workflows/docker-publish.yml:211", "has": "chrisvel/tududi:$VERSION"}]` |  | Dockerfile:7, .github/workflows/docker-publish.yml:137, backend/modules/landing/stats.js:42 | docker-hub | provider | base container images, published release images, and public pull count API | Docker image pull/push and HTTPS GET stats fetch |  |
| Discord | servizio o API | external |  |  | Discord community server receiving automated release embeds and providing public member counts for the marketing page. |  | `[{"at": "backend/modules/landing/stats.js:52", "has": "discord.com/api/v10/invites"}]` |  | .github/workflows/docker-publish.yml:290, backend/modules/landing/stats.js:52 | discord | piattaforma di integrazione | release announcement webhook channel and public community member count | HTTPS POST to DISCORD_WEBHOOK_URL in publish workflow and HTTPS GET invite count |  |
| Hosted deployment repository (tududi/ci) | altro | unseen |  |  | External deployment repository receiving deploy dispatch events from the Release workflow and rolling out published GHCR images to app.tududi.com. |  | `[{"at": ".github/workflows/release.yml:130", "has": "gh api repos/tududi/ci/dispatches"}, {"at": "Dockerfile:46", "has": "Kamal (the hosted deploy)"}]` |  |  |  |  |  |  | Separate GitHub repository tududi/ci triggered via repository_dispatch from .github/workflows/release.yml:130 to deploy released images to app.tududi.com via Kamal |

## 4. Flows

### Password sign-in with optional MFA

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Account user, Sign-in and registration, Auth and identity routes, User, Session cookie, Today and daily plan |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign-in and registration | Login form submit and MFA code submit |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Session cookie | authenticated browser session cookie |
| state change | User | Sessions and auth_audit_log rows written |
| shown value | Today and daily plan | Today workspace (or /welcome for new users) |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Sign-in and registration | email, password, and optional TOTP or recovery code | attiva | frontend/components/Login.tsx:363 | onSubmit={handleSubmit} |
| 2 | Sign-in and registration | Auth and identity routes | POST /api/login credentials (and POST /api/login/mfa when MFA is enabled) | chiama | frontend/components/Login.tsx:211 | getApiPath('login') |
| 3 | User | Auth and identity routes | password digest, verification flag, and MFA secret | legge | backend/modules/auth/service.js:284 | User.findOne( |
| 4 | Auth and identity routes | User | session row and login audit entry | scrive | backend/modules/auth/controller.js:134 | auditService.logLoginSuccess |
| 5 | Auth and identity routes | Session cookie | HTTP-only session identifier cookie | scrive | backend/app.js:245 | sessionMiddleware = session |
| 6 | Sign-in and registration | Today and daily plan | navigation into authenticated workspace | chiama | frontend/App.tsx:441 | Navigate to="/today" |

### Account registration and email verification

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Sign-in and registration, Cloudflare Turnstile, Auth and identity routes, User, Email delivery service, SMTP mail server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign-in and registration | Register form submit |
| rotta | Auth and identity routes | GET /api/verify-email |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | verified user account created |
| emitted event | SMTP mail server | verification email sent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Sign-in and registration | email, password, and CAPTCHA completion | attiva | frontend/components/Register.tsx:374 | onSubmit={handleSubmit} |
| 2 | Sign-in and registration | Cloudflare Turnstile | widget challenge execution returning captcha token | usa | frontend/components/Auth/CaptchaWidget.tsx:17 | challenges.cloudflare.com/turnstile |
| 3 | Sign-in and registration | Auth and identity routes | POST /api/register with credentials and captcha_token | chiama | frontend/components/Register.tsx:109 | fetch('/api/register' |
| 4 | Auth and identity routes | Cloudflare Turnstile | server-side CAPTCHA token verification | chiama | backend/middleware/captcha.js:38 | verifyUrl \|\| VERIFY_URL |
| 5 | Auth and identity routes | User | unverified user record and verification token | scrive | backend/modules/auth/service.js:76 | createUnverifiedUser |
| 6 | Auth and identity routes | Email delivery service | verification email with token link | chiama | backend/modules/auth/service.js:83 | sendVerificationEmail |
| 7 | Email delivery service | SMTP mail server | SMTP verification message | chiama | backend/services/emailService.js:108 | transporter.sendMail |
| 8 | Visitor | Auth and identity routes | click on GET /api/verify-email?token=... | attiva | backend/modules/auth/routes.js:34 | '/verify-email' |

### OpenID Connect single sign-on

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Account user, Sign-in and registration, Auth and identity routes, OpenID Connect provider, User, Session cookie |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign-in and registration | OIDC provider button |
| rotta | Auth and identity routes | GET /api/oidc/callback/:slug |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | OIDCIdentity linked and user authenticated |
| state change | Session cookie | browser session established |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Sign-in and registration | click on configured SSO provider button | attiva | frontend/components/Auth/OIDCProviderButtons.tsx:49 | /api/oidc/auth/${slug} |
| 2 | Sign-in and registration | Auth and identity routes | GET /api/oidc/auth/:slug | chiama | backend/modules/oidc/routes.js:12 | '/auth/:slug' |
| 3 | Auth and identity routes | User | PKCE state and nonce record | scrive | backend/modules/oidc/service.js:70 | stateManager.createState |
| 4 | Auth and identity routes | OpenID Connect provider | OIDC discovery and browser authorization redirect | chiama | backend/modules/oidc/controller.js:83 | res.redirect(authUrl) |
| 5 | OpenID Connect provider | Auth and identity routes | authorization code and state at GET /api/oidc/callback/:slug | chiama | backend/modules/oidc/routes.js:14 | '/callback/:slug' |
| 6 | Auth and identity routes | OpenID Connect provider | PKCE authorization code exchanged for ID and access tokens | chiama | backend/modules/oidc/service.js:121 | client.callback( |
| 7 | Auth and identity routes | User | linked OIDC identity and auto-provisioned user | scrive | backend/modules/oidc/controller.js:103 | oidcService.handleCallback |
| 8 | Auth and identity routes | Session cookie | authenticated session cookie | scrive | backend/app.js:245 | sessionMiddleware = session |

### Member sign-in link redemption

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Administrator, Collaboration and people routes, User, Account user, Sign-in and registration, Auth and identity routes, Session cookie |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Collaboration and people routes | POST /api/members/:id/sign-in-link |
| controllo dell'interfaccia | Sign-in and registration | Sign-in link confirmation button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Session cookie | fresh browser session for the member |
| state change | User | sign-in link consumed and audit logged |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Collaboration and people routes | POST /api/members/:id/sign-in-link for member without email | attiva | backend/modules/members/routes.js:31 | '/members/:id/sign-in-link' |
| 2 | Collaboration and people routes | User | hashed one-time sign-in link token | scrive | backend/modules/members/routes.js:33 | membersController.createSignInLink |
| 3 | Account user | Sign-in and registration | opens /sign-in-link and confirms sign-in | attiva | frontend/components/Auth/SignInLink.tsx:51 | redeemSignInLink(token) |
| 4 | Sign-in and registration | Auth and identity routes | POST /api/sign-in-link/peek and /redeem with token | chiama | backend/modules/auth/routes.js:61 | '/sign-in-link/redeem' |
| 5 | User | Auth and identity routes | matching unconsumed sign-in link and member record | legge | backend/modules/auth/controller.js:104 | signInLinkService.consume |
| 6 | Auth and identity routes | Session cookie | regenerated member session cookie | scrive | backend/modules/auth/controller.js:113 | req.session.userId = member.id |

### Public demo sandbox entry

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Sign-in and registration, Auth and identity routes, User, Session cookie, Today and daily plan |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Sign-in and registration | GET /demo |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Session cookie | demo session established |
| shown value | Today and daily plan | seeded demo workspace |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Sign-in and registration | opens /demo | attiva | frontend/App.tsx:815 | path="/demo" element={<DemoEntry />} |
| 2 | Sign-in and registration | Auth and identity routes | POST /api/demo/login | chiama | frontend/components/DemoEntry.tsx:15 | getApiPath('demo/login') |
| 3 | Auth and identity routes | User | ensures seeded non-admin demo user exists | scrive | backend/modules/demo/routes.js:26 | demoService.ensureDemoUser() |
| 4 | Auth and identity routes | Session cookie | session signed into shared demo account | scrive | backend/modules/demo/routes.js:29 | req.session.userId = user.id |
| 5 | Sign-in and registration | Today and daily plan | redirect to /today | chiama | frontend/components/DemoEntry.tsx:23 | window.location.href = '/today' |

### API key and OAuth2 Bearer authentication

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | Account user, Profile and settings, User profile and backup routes, User, MCP client, Auth and identity routes, OpenID Connect provider |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | User profile and backup routes | POST /api/profile/api-keys |
| rotta | Auth and identity routes | any authenticated /api/* request with Bearer token |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | api_tokens row created and last_used_at refreshed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Profile and settings | requests a new API key | attiva | frontend/components/Profile/ProfileSettings.tsx:420 | createApiKey(payload) |
| 2 | Profile and settings | User profile and backup routes | POST /api/profile/api-keys | chiama | backend/modules/users/routes.js:102 | '/profile/api-keys' |
| 3 | User profile and backup routes | User | bcrypt-hashed tt_* API token record | scrive | backend/modules/users/service.js:544 | async createApiKey |
| 4 | MCP client | Auth and identity routes | Authorization: Bearer token on API or /api/mcp requests | chiama | backend/middleware/auth.js:50 | getBearerToken(req) |
| 5 | User | Auth and identity routes | valid API token or linked OIDC identity | legge | backend/middleware/auth.js:57 | findValidTokenByValue |
| 6 | Auth and identity routes | OpenID Connect provider | remote JWKS public keys to verify OAuth2 JWT | chiama | backend/modules/oidc/service.js:210 | createRemoteJWKSet |

### Task creation and webhook emission

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Account user, Tasks and boards, Tasks, inbox, and daily plan routes, Task, Notifications and messaging routes, Notification and webhook, User webhook endpoints |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Tasks and boards | Task creation form submit |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Task | task persisted in PostgreSQL |
| emitted event | User webhook endpoints | task event delivered to subscribed webhooks |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Tasks and boards | new task fields, due date, project, and tags | attiva | frontend/components/Tasks.tsx:388 | createTask(taskData |
| 2 | Tasks and boards | Tasks, inbox, and daily plan routes | POST /api/task | chiama | frontend/utils/tasksService.ts:81 | getApiPath('task') |
| 3 | Tasks, inbox, and daily plan routes | Task | new task row and task creation event | scrive | backend/modules/tasks/routes.js:516 | taskRepository.create(taskAttributes) |
| 4 | Task | Notifications and messaging routes | Task.afterCreate Sequelize webhook hook | attiva | backend/modules/webhooks/taskEvents.js:147 | Task.addHook('afterCreate', 'webhooks', onCreate) |
| 5 | Notifications and messaging routes | Notification and webhook | queued webhook delivery row for subscribed events | scrive | backend/modules/webhooks/dispatcher.js:114 | WebhookDelivery.create |
| 6 | Notifications and messaging routes | User webhook endpoints | HMAC-signed JSON webhook payload | chiama | backend/modules/webhooks/dispatcher.js:153 | return safeRequest({ |

### Inbox capture and NLP triage

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Account user, Inbox, Tasks, inbox, and daily plan routes, Inbox item, Task |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Inbox | Quick capture input or share_target navigation |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Inbox item | item stored and marked processed |
| state change | Task | converted task created |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Inbox | quick text capture or OS share-target payload | attiva | frontend/utils/inboxService.ts:162 | getApiPath('inbox') |
| 2 | Inbox | Tasks, inbox, and daily plan routes | POST /api/inbox and POST /api/inbox/analyze-text | chiama | frontend/utils/inboxService.ts:43 | getApiPath('inbox/analyze-text') |
| 3 | Tasks, inbox, and daily plan routes | Inbox item | saved inbox item and processed status | scrive | backend/modules/inbox/repository.js:63 | this.model.create( |
| 4 | Tasks, inbox, and daily plan routes | Task | converted task created from inbox triage | scrive | backend/modules/tasks/repository.js:53 | this.model.create(taskData |

### Daily planning with AI assistance

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Account user, Today and daily plan, Tasks, inbox, and daily plan routes, Daily plan, Task, Openai, Billing and usage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Today and daily plan | Plan My Day actions |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Daily plan | daily plan and ranked items saved |
| state change | Billing and usage | AI usage counter updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Today and daily plan | opens Plan My Day and triggers AI ranking or wrap-up | attiva | frontend/utils/dailyPlanService.ts:156 | daily-plan |
| 2 | Today and daily plan | Tasks, inbox, and daily plan routes | GET/PUT /api/daily-plan and AI ranking requests | chiama | backend/modules/daily-plan/routes.js:8 | router.get('/daily-plan' |
| 3 | Task | Tasks, inbox, and daily plan routes | candidate due, overdue, and active tasks | legge | backend/modules/daily-plan/routes.js:9 | '/daily-plan/candidates' |
| 4 | Tasks, inbox, and daily plan routes | Openai | task context prompt for day plan, duration estimates, or wrap-up | chiama | backend/modules/daily-plan/ai.js:80 | ai.getOpenAIClient(userId) |
| 5 | Tasks, inbox, and daily plan routes | Billing and usage | incremented monthly AI credit usage counter | scrive | backend/modules/daily-plan/ai.js:73 | entitlements.consumeUsage(userId, 'ai_requests') |
| 6 | Tasks, inbox, and daily plan routes | Daily plan | ranked daily plan items | scrive | backend/modules/daily-plan/routes.js:11 | '/daily-plan/ranking' |

### Project, note, and public blog publishing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Account user, Projects and templates, Notes and public notes, Projects, organization, and notes routes, Project, Note, Visitor, Blog, Admin, feedback, and blog routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Projects and templates | Create project |
| controllo dell'interfaccia | Notes and public notes | Create/share note or open public note link |
| rotta | Blog | GET /blog/* or blog host request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Project | project persisted |
| state change | Note | note persisted and optionally shared publicly |
| shown value | Blog | rendered blog index and posts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Projects and templates | creates project or clones template | attiva | frontend/components/Projects.tsx:404 | createProject(project) |
| 2 | Projects and templates | Projects, organization, and notes routes | POST /api/project | chiama | backend/modules/projects/routes.js:77 | '/project' |
| 3 | Projects, organization, and notes routes | Project | project record | scrive | backend/modules/projects/service.js:612 | projectsRepository.create |
| 4 | Account user | Notes and public notes | writes Markdown note and enables public share | attiva | frontend/components/Notes.tsx:137 | createNote(noteToSave) |
| 5 | Notes and public notes | Projects, organization, and notes routes | POST /api/note and POST /api/note/:uid/public-share | chiama | backend/modules/notes/routes.js:66 | '/note/:uid/public-share' |
| 6 | Projects, organization, and notes routes | Note | note content and public share token | scrive | backend/modules/notes/service.js:203 | notesRepository.createForUser |
| 7 | Visitor | Notes and public notes | opens /public/notes/:token | attiva | frontend/components/PublicNote/PublicNotePage.tsx:34 | fetchPublicNote(token) |
| 8 | Note | Projects, organization, and notes routes | publicly shared note fetched by token | legge | backend/modules/notes/publicSharing.js:46 | notesRepository.findByPublicToken(token) |
| 9 | Visitor | Blog | opens /blog or blog host root | attiva | backend/modules/blog/hostSwitch.js:79 | blogService.page |
| 10 | Blog | Admin, feedback, and blog routes | GET /api/public/blog and /api/public/blog/posts/:slug | chiama | backend/modules/blog/routes.js:13 | router.get('/public/blog' |
| 11 | Note | Admin, feedback, and blog routes | public root note and linked wiki post notes | legge | backend/modules/blog/routes.js:25 | blogService.getPost |

### Habit tracking and completion logging

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Account user, Habits, Tasks, inbox, and daily plan routes, Task |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Habits | Log habit completion button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Task | recurring_completions updated and streak recalculated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Habits | views habits and logs completion | attiva | frontend/components/Habits/Habits.tsx:50 | fetchHabits(true) |
| 2 | Habits | Tasks, inbox, and daily plan routes | GET /api/habits and completion log POST | chiama | backend/modules/habits/service.js:193 | async logCompletion |
| 3 | Tasks, inbox, and daily plan routes | Task | habit task streak and recurring completion row | scrive | backend/modules/habits/service.js:196 | habitService.logCompletion |

### Spreadsheet import and task export

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Account user, Tasks and boards, Projects, organization, and notes routes, Backup and import job, Task |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Tasks and boards | Spreadsheet import wizard or export button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Backup and import job | import job committed or undone |
| state change | Task | tasks created from spreadsheet |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Tasks and boards | uploads CSV/XLSX file or requests task export | attiva | backend/modules/spreadsheets/routes.js:97 | '/imports' |
| 2 | Tasks and boards | Projects, organization, and notes routes | POST /api/imports, /columns, /preview, /commit or GET /api/export/tasks | chiama | backend/modules/spreadsheets/routes.js:141 | '/imports/:uid/commit' |
| 3 | Projects, organization, and notes routes | Backup and import job | staged import job record and column mapping | scrive | backend/modules/spreadsheets/importService.js:174 | ImportJob.create |
| 4 | Projects, organization, and notes routes | Task | bulk-imported tasks (or exported rows read back) | scrive | backend/modules/spreadsheets/importService.js:391 | Task.create(attrs |

### MCP tool execution over HTTP and stdio

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | MCP client, MCP HTTP endpoint, MCP stdio server, User, Task, Project, Note |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | MCP HTTP endpoint | POST /api/mcp |
| comando | MCP stdio server | npm run mcp:start |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Task | tasks created, updated, or queried for the authenticated user |
| state change | Project | projects created, updated, or queried |
| state change | Note | notes created, updated, or queried |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | MCP client | MCP HTTP endpoint | JSON-RPC MCP call over POST /api/mcp with Bearer token | chiama | backend/modules/mcp/routes.js:22 | '/mcp' |
| 2 | MCP client | MCP stdio server | JSON-RPC MCP call over stdin/stdout with TUDUDI_API_TOKEN | chiama | backend/modules/mcp/server.js:108 | StdioServerTransport |
| 3 | User | MCP stdio server | validated API token and user context | legge | backend/modules/mcp/server.js:31 | findValidTokenByValue |
| 4 | MCP HTTP endpoint | MCP stdio server | shared 65-tool registry dispatch | chiama | backend/modules/mcp/httpTransport.js:78 | registerAllTools |
| 5 | MCP stdio server | Task | task, habit, and comment reads and writes | scrive | backend/modules/mcp/toolRegistry.js:17 | registerTaskTools |
| 6 | MCP stdio server | Project | project reads and writes | scrive | backend/modules/mcp/toolRegistry.js:19 | registerProjectTools |
| 7 | MCP stdio server | Note | note reads and writes | scrive | backend/modules/mcp/toolRegistry.js:25 | registerNoteTools |

### Onboarding welcome and starter seeding

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Account user, Onboarding welcome, Youtube, Tasks, inbox, and daily plan routes, User, Project |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Onboarding welcome | Starter selection confirm |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | user marked onboarded |
| state change | Project | starter data seeded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Onboarding welcome | watches welcome video and chooses a starter workspace | attiva | frontend/components/Onboarding/Welcome.tsx:3 | applyStarter |
| 2 | Onboarding welcome | Youtube | embedded welcome video iframe | usa | frontend/components/Onboarding/Welcome.tsx:54 | youtube-nocookie.com/embed |
| 3 | Onboarding welcome | Tasks, inbox, and daily plan routes | POST /api/onboarding/starter | chiama | frontend/utils/onboardingService.ts:23 | getApiPath('onboarding/starter') |
| 4 | Tasks, inbox, and daily plan routes | Project | starter sample projects and tasks | scrive | backend/modules/onboarding/service.js:296 | Project.create( |
| 5 | Tasks, inbox, and daily plan routes | User | onboarded_at timestamp and chosen starter | scrive | backend/modules/onboarding/service.js:364 | row.onboarded_at = new Date() |

### Hosted subscription checkout and portal

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Account user, Profile and settings, Billing and subscriptions routes, Billing and usage, Stripe, Paddle, Lemon Squeezy |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Profile and settings | Subscribe or Manage billing button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Billing and usage | billing_accounts updated with checkout/subscription state |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Profile and settings | selects Pro or Team plan and billing interval | attiva | frontend/components/Profile/tabs/BillingTab.tsx:13 | goToCheckout |
| 2 | Profile and settings | Billing and subscriptions routes | POST /api/billing/checkout or POST /api/billing/portal | chiama | frontend/utils/billingService.ts:47 | getApiPath('billing/checkout') |
| 3 | Billing and subscriptions routes | Stripe | Stripe Checkout or Billing Portal session creation | chiama | backend/modules/billing/providers/stripe.js:60 | stripe.checkout.sessions.create |
| 4 | Billing and subscriptions routes | Paddle | Paddle transaction creation for Paddle.js overlay | chiama | backend/modules/billing/providers/paddle.js:179 | api('POST', '/transactions' |
| 5 | Profile and settings | Paddle | Paddle.js checkout overlay in browser | usa | frontend/utils/paddleCheckout.ts:11 | cdn.paddle.com/paddle/v2/paddle.js |
| 6 | Billing and subscriptions routes | Lemon Squeezy | Lemon Squeezy checkout creation | chiama | backend/modules/billing/providers/lemonsqueezy.js:130 | api('POST', '/checkouts' |
| 7 | Billing and subscriptions routes | Billing and usage | provider customer ID and subscription status sync | scrive | backend/modules/billing/service.js:183 | await account.update({ |

### Payment provider webhook synchronization

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | operativo |
| nodes | Stripe, Paddle, Lemon Squeezy, Billing and subscriptions routes, Billing and usage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Billing and subscriptions routes | POST /api/billing/webhook |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Billing and usage | billing_events recorded and billing_accounts plan/entitlements updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Stripe | Billing and subscriptions routes | signed raw-body webhook at POST /api/billing/webhook | chiama | backend/modules/billing/providers/stripe.js:113 | stripe.webhooks.constructEvent |
| 2 | Paddle | Billing and subscriptions routes | HMAC-signed Paddle webhook at POST /api/billing/webhook | chiama | backend/modules/billing/providers/paddle.js:303 | async function parseWebhook |
| 3 | Lemon Squeezy | Billing and subscriptions routes | HMAC-signed Lemon Squeezy webhook at POST /api/billing/webhook | chiama | backend/modules/billing/providers/lemonsqueezy.js:216 | async function parseWebhook |
| 4 | Billing and subscriptions routes | Billing and usage | idempotent billing_events log and updated subscription plan/status | scrive | backend/modules/billing/controller.js:94 | billingService.handleWebhook |

### User data backup export and restore

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Account user, Profile and settings, User profile and backup routes, Task, Project, Note, Backups storage, Backup and import job |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Profile and settings | Create backup or Import backup button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Backups storage | compressed backup file saved on disk |
| state change | Backup and import job | backups table row created |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Profile and settings | triggers backup export or uploads archive for restore | attiva | frontend/components/Backup/BackupRestore.tsx:6 | createBackup |
| 2 | Profile and settings | User profile and backup routes | POST /api/backup/export or POST /api/backup/import | chiama | frontend/utils/backupService.ts:94 | getApiPath('backup/export') |
| 3 | Task | User profile and backup routes | user tasks, habits, and events | legge | backend/services/userDataTransfer.js:659 | async function exportUserData |
| 4 | Project | User profile and backup routes | user projects and areas | legge | backend/services/userDataTransfer.js:659 | exportUserData |
| 5 | Note | User profile and backup routes | user notes and embedded attachment data | legge | backend/services/userDataTransfer.js:659 | exportUserData |
| 6 | User profile and backup routes | Backups storage | gzipped JSON archive written to TUDUDI_BACKUP_PATH | scrive | backend/services/backupService.js:184 | fs.writeFile(filePath, compressed) |
| 7 | User profile and backup routes | Backup and import job | backup metadata row (retaining latest 5) | scrive | backend/services/backupService.js:234 | if (backups.length > 5) |
| 8 | Backups storage | User profile and backup routes | saved gzipped JSON backup read for restore | legge | backend/services/backupService.js:293 | fs.readFile(filePath) |
| 9 | User profile and backup routes | Task | restored tasks, projects, and notes imported from backup | scrive | backend/services/userDataTransfer.js:1914 | async function importUserData( |

### Account deletion and data erasure

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Account user, Profile and settings, User profile and backup routes, User, Uploads storage, Backups storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Profile and settings | Delete account confirmation |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | user account and owned records erased |
| state change | Uploads storage | uploaded files removed |
| state change | Backups storage | backup archives removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Profile and settings | confirms account deletion with password or email | attiva | frontend/components/Profile/tabs/SecurityTab.tsx:51 | await deleteAccount( |
| 2 | Profile and settings | User profile and backup routes | DELETE /api/profile | chiama | frontend/utils/profileService.ts:339 | getApiPath('profile') |
| 3 | User profile and backup routes | User | cascading erasure of user row and owned domain rows | scrive | backend/modules/users/service.js:490 | eraseUserAccount(userId) |
| 4 | User profile and backup routes | Uploads storage | deletion of user avatar and attachment files | scrive | backend/services/accountErasureService.js:274 | filesToDelete.push([config.uploadPath |
| 5 | User profile and backup routes | Backups storage | deletion of saved backup files on disk | scrive | backend/services/accountErasureService.js:286 | filesToDelete.push([backupsDir |

### File attachment upload and protected serving

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Account user, Tasks and boards, Tasks, inbox, and daily plan routes, Uploads storage, Task |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Tasks and boards | Attachment upload input |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Uploads storage | file stored on disk |
| state change | Task | attachment metadata saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Tasks and boards | selects file to attach to a task, project, note, or inbox item | attiva | frontend/components/Task/TaskDetails/TaskAttachmentsCard.tsx:16 | taskAttachmentsApi(taskUid) |
| 2 | Tasks and boards | Tasks, inbox, and daily plan routes | multipart POST upload to attachment endpoint | chiama | frontend/utils/attachmentsService.ts:28 | getApiPath('upload/task-attachment') |
| 3 | Tasks, inbox, and daily plan routes | Uploads storage | sanitized file written under TUDUDI_UPLOAD_PATH | scrive | backend/modules/tasks/attachments.js:41 | path.join(config.uploadPath, 'tasks') |
| 4 | Tasks, inbox, and daily plan routes | Task | attachment metadata row linking file URL to entity | scrive | backend/modules/tasks/attachments.js:142 | TaskAttachment.create |
| 5 | Uploads storage | Tasks and boards | authorized file download via /api/uploads/* | legge | backend/app.js:375 | uploadsAccessControl |

### User and self-person identity synchronization

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati, tecnico |
| nodes | User, Person and group |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | User | User.afterCreate / User.afterUpdate Sequelize hook |
| cambio di un dato | Person and group | Person.afterUpdate Sequelize hook |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Person and group | self-person record kept in sync with user |
| state change | User | user name updated from self-person edit |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Person and group | name, surname, and email mirrored to linked self-person via Sequelize hooks | stessa informazione | backend/models/index.js:552 | User.addHook('afterUpdate' |
| 2 | Person and group | User | self-person name changes mirrored back to linked user | stessa informazione | backend/models/index.js:583 | Person.addHook('afterUpdate' |

### Offline mutation queuing and background sync

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | tecnico, operativo |
| nodes | Web app, PWA service worker, Offline sync queue, Backend API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | PWA service worker | fetch event while offline and sync event tag tududi-sync |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Offline sync queue | queued mutations persisted offline and cleared after replay |
| state change | Backend API | deferred mutations applied once online |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web app | PWA service worker | API GET and mutation fetch requests intercepted by service worker | chiama | public/sw.js:117 | url.pathname.startsWith('/api/') |
| 2 | PWA service worker | Offline sync queue | failed offline mutation stored with sessionUserId in IndexedDB | scrive | public/sw.js:225 | queueRequest(request) |
| 3 | Offline sync queue | PWA service worker | queued mutations read on Background Sync event | legge | public/sw.js:280 | replayQueuedRequests() |
| 4 | PWA service worker | Backend API | fresh CSRF token fetch and replayed API mutations | chiama | public/sw.js:330 | fetch(entry.url |

### Telegram polling and inbox capture

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Telegram poller, User, Telegram, Inbox item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Telegram poller | leader-elected setInterval polling loop |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Inbox item | Telegram messages stored in inbox_items |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Telegram poller | configured bot tokens and allowed Telegram users | legge | backend/modules/telegram/telegramInitializer.js:32 | User.findAll( |
| 2 | Telegram poller | Telegram | HTTPS getUpdates polling requests | chiama | backend/modules/telegram/telegramPoller.js:215 | createTelegramUrl(token, 'getUpdates' |
| 3 | Telegram poller | Inbox item | captured Telegram message saved as inbox item | scrive | backend/modules/telegram/telegramPoller.js:294 | InboxItem.create |
| 4 | Telegram poller | Telegram | confirmation sendMessage reply | chiama | backend/modules/telegram/telegramPoller.js:249 | createTelegramUrl(token, 'sendMessage') |

### CalDAV client task synchronization

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | CalDAV client, CalDAV and calendar feed routes, User, Task |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | CalDAV and calendar feed routes | PROPFIND/REPORT/GET/PUT/DELETE /caldav/* |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Task | tasks synced with external CalDAV client |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CalDAV client | CalDAV and calendar feed routes | PROPFIND, REPORT, GET, PUT, and DELETE VTODO requests with Basic or Bearer auth | chiama | backend/modules/caldav/routes.js:100 | registerMethod('PROPFIND', '/caldav/' |
| 2 | User | CalDAV and calendar feed routes | user credentials or API token validated by caldavAuth | legge | backend/modules/caldav/middleware/caldav-auth.js:85 | findValidTokenByValue |
| 3 | Task | CalDAV and calendar feed routes | user tasks serialized to iCalendar VTODO | legge | backend/modules/caldav/routes.js:200 | taskRepository.findByUser(userId) |
| 4 | CalDAV and calendar feed routes | Task | tasks created, updated, or deleted from CalDAV PUT/DELETE | scrive | backend/modules/caldav/routes.js:228 | '/caldav/:username/tasks/:uid' |

### Scheduled remote CalDAV bidirectional sync

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | CalDAV sync scheduler, Calendar and sync state, Remote CalDAV servers, Task |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | CalDAV sync scheduler | node-cron schedule every CALDAV_DEFAULT_SYNC_INTERVAL minutes (default 15) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Task | local tasks updated from remote CalDAV |
| state change | Calendar and sync state | sync state and ETags updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calendar and sync state | CalDAV sync scheduler | due calendars, remote credentials, and sync ETags | legge | backend/modules/caldav/services/sync-scheduler.js:44 | CalendarRepository.findDueForSync() |
| 2 | CalDAV sync scheduler | Remote CalDAV servers | REPORT pull requests for remote VTODOs | chiama | backend/modules/caldav/sync/pull-phase.js:98 | method: 'REPORT' |
| 3 | CalDAV sync scheduler | Remote CalDAV servers | PUT and DELETE push requests for local task changes | chiama | backend/modules/caldav/sync/push-phase.js:194 | method: 'PUT' |
| 4 | CalDAV sync scheduler | Task | pulled remote task updates | scrive | backend/modules/caldav/services/sync-scheduler.js:82 | syncEngine.syncCalendar |
| 5 | CalDAV sync scheduler | Calendar and sync state | updated sync timestamps, ETags, and conflicts | scrive | backend/modules/caldav/services/sync-scheduler.js:107 | CalendarRepository.updateSyncStatus |

### External iCal calendar feed aggregation

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Account user, Calendar, CalDAV and calendar feed routes, Calendar and sync state, External calendar feeds |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Calendar | Calendar screen load or feed subscription |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Calendar | external iCal events displayed alongside tasks |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Calendar | opens Calendar view or adds an iCal feed URL | attiva | frontend/components/Calendar.tsx:139 | fetchCalendarEventsRange |
| 2 | Calendar | CalDAV and calendar feed routes | GET /api/calendar-feeds/events | chiama | backend/modules/calendar-feeds/routes.js:8 | '/calendar-feeds/events' |
| 3 | Calendar and sync state | CalDAV and calendar feed routes | saved feed URLs | legge | backend/modules/calendar-feeds/service.js:189 | CalendarFeed.findAll({ |
| 4 | CalDAV and calendar feed routes | External calendar feeds | SSRF-guarded HTTPS GET for .ics calendar stream | chiama | backend/modules/calendar-feeds/fetcher.js:98 | axios.get(currentUrl |

### AI daily brief and insights generation

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Account user, Insights and reports, AI assistant routes, Task, Openai, Billing and usage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Insights and reports | Generate brief or insights button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Insights and reports | structured AI brief or insights |
| state change | Billing and usage | usage_counters updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Insights and reports | requests Daily Brief, task insights, or project insights | attiva | frontend/utils/aiAssistantService.ts:84 | getApiPath('ai-assistant/daily-brief') |
| 2 | Insights and reports | AI assistant routes | POST /api/ai-assistant/daily-brief or insights endpoints | chiama | backend/modules/ai-assistant/routes.js:11 | '/ai-assistant/daily-brief' |
| 3 | Task | AI assistant routes | task metrics, goals, and project context | legge | backend/modules/ai-assistant/service.js:7 | computeTaskMetrics |
| 4 | AI assistant routes | Openai | chat completion prompt | chiama | backend/modules/ai-assistant/service.js:254 | client.chat.completions.create |
| 5 | AI assistant routes | Billing and usage | recorded AI request and token usage | scrive | backend/modules/ai-assistant/service.js:212 | entitlements.consumeUsage(userId, 'ai_tokens', total) |

### Templates marketplace browsing and installation

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Account user, Projects and templates, Projects, organization, and notes routes, Templates marketplace, Project |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Projects and templates | Marketplace tab and Install button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Project | marketplace template saved locally as a template project |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Projects and templates | switches to Marketplace tab and installs a template | attiva | frontend/components/Templates/Templates.tsx:228 | key: 'marketplace' |
| 2 | Projects and templates | Projects, organization, and notes routes | GET /api/marketplace/templates and POST /install | chiama | backend/modules/templates/routes.js:164 | '/marketplace/templates' |
| 3 | Projects, organization, and notes routes | Templates marketplace | HTTP GET template catalog and install-data | chiama | backend/modules/templates/service.js:549 | /install-data |
| 4 | Projects, organization, and notes routes | Project | installed template project and its tasks | scrive | backend/modules/templates/service.js:574 | templatesRepository.create |

### URL metadata preview with Jina Reader fallback

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Account user, Inbox, Tasks, inbox, and daily plan routes, Jina Reader, Youtube |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Tasks, inbox, and daily plan routes | GET /api/url/title |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Inbox | page title, description, and preview image |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Inbox | pastes a URL into quick capture or task | attiva | frontend/components/Inbox/QuickCaptureInput.tsx:80 | isUrl, extractUrlTitle |
| 2 | Inbox | Tasks, inbox, and daily plan routes | GET /api/url/title or POST /api/url/extract-from-text | chiama | frontend/utils/urlService.ts:16 | getApiPath(`url/title |
| 3 | Tasks, inbox, and daily plan routes | Jina Reader | fallback HTTPS GET to r.jina.ai when direct fetch yields no metadata | chiama | backend/modules/url/service.js:339 | https://r.jina.ai/ |
| 4 | Tasks, inbox, and daily plan routes | Youtube | YouTube thumbnail image URL returned for YouTube links | usa | backend/modules/url/service.js:151 | https://img.youtube.com/vi/ |

### Marketing page rendering, stats refresh, and analytics

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, operativo |
| nodes | Visitor, Landing and Cloud pages, Landing routes and stats, GitHub, Docker Hub, Discord, Google Analytics, Dyneteq analytics |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Landing and Cloud pages | GET / or /cloud on TUDUDI_LANDING_HOSTS |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Landing and Cloud pages | localized marketing HTML with community counters |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Landing and Cloud pages | opens tududi.com or /cloud | attiva | backend/modules/landing/routes.js:433 | router.get(landingPaths |
| 2 | Landing and Cloud pages | Landing routes and stats | reads cached social proof counters | chiama | backend/modules/landing/routes.js:364 | const stats = getStats(); |
| 3 | Landing routes and stats | GitHub | background GET stargazers_count from GitHub API | chiama | backend/modules/landing/stats.js:34 | https://api.github.com/repos/chrisvel/tududi |
| 4 | Landing routes and stats | Docker Hub | background GET pull_count from Docker Hub API | chiama | backend/modules/landing/stats.js:42 | https://hub.docker.com/v2/repositories/chrisvel/tududi/ |
| 5 | Landing routes and stats | Discord | background GET approximate_member_count from Discord invite API | chiama | backend/modules/landing/stats.js:52 | discord.com/api/v10/invites |
| 6 | Landing and Cloud pages | Dyneteq analytics | cookieless stats script loaded by browser | usa | backend/modules/landing/views/partials/head-assets.ejs:10 | https://dyneteq.com/admin/s.js |
| 7 | Landing and Cloud pages | Google Analytics | gtag.js loaded after visitor grants consent | usa | backend/modules/landing/views/partials/head-assets.ejs:26 | www.googletagmanager.com/gtag/js |

### Multi-channel notification fan-out

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Task scheduler, Notification and webhook, Notifications and messaging routes, Browser push services, PWA service worker, Apprise server, Telegram, People, groups, and collaboration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Task scheduler | task_reminders (* * * * *), habit_reminders (*/5), deferred_tasks (*/5), due_tasks (*/15), due_projects (*/15) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Notification and webhook | in-app notifications persisted |
| shown value | PWA service worker | system push notification displayed |
| emitted event | Apprise server | Apprise notification posted |
| emitted event | Telegram | Telegram alert delivered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Task scheduler | Notification and webhook | due task, deferred task, project, and habit reminder notifications | scrive | backend/modules/tasks/taskReminderService.js:54 | Notification.createNotification |
| 2 | Notification and webhook | Notifications and messaging routes | fan-out to user-enabled push, Apprise, and Telegram channels | chiama | backend/models/notification.js:271 | pushService.sendNotification |
| 3 | Notifications and messaging routes | Browser push services | VAPID-signed Web Push notification payload | chiama | backend/modules/push/service.js:189 | webpush.sendNotification( |
| 4 | Browser push services | PWA service worker | browser push event displayed via showNotification | trasferisce | public/sw.js:353 | self.addEventListener('push' |
| 5 | Notifications and messaging routes | Apprise server | POST /notify/<key> notification message | chiama | backend/modules/apprise/service.js:144 | /notify/${encodeURIComponent(key)} |
| 6 | Notifications and messaging routes | Telegram | sendMessage alert to user chat | chiama | backend/modules/telegram/telegramNotificationService.js:56 | sendTelegramMessage( |
| 7 | People, groups, and collaboration | Notifications and messaging routes | GET /api/notifications/unread-count and list polled every 30s | chiama | frontend/components/Notifications/NotificationsDropdown.tsx:69 | notifications/unread-count |
| 8 | Notification and webhook | Notifications and messaging routes | unread count and notification rows | legge | backend/modules/notifications/repository.js:16 | Notification.getUnreadCount(userId) |

### Marketing waitlist signup and contact inquiry

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Visitor, Landing and Cloud pages, Landing routes and stats, Site and admin record, Email delivery service, SMTP mail server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Landing and Cloud pages | Waitlist form or Contact form submit |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Site and admin record | waitlist_subscribers row stored |
| emitted event | SMTP mail server | contact inquiry mailed to operator |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Landing and Cloud pages | submits waitlist email or contact message form | attiva | backend/modules/landing/views/contact.ejs:46 | action="/contact" |
| 2 | Landing and Cloud pages | Landing routes and stats | POST /waitlist or POST /contact | chiama | backend/modules/landing/routes.js:607 | '/contact' |
| 3 | Landing routes and stats | Site and admin record | waitlist subscriber row | scrive | backend/modules/landing/routes.js:505 | waitlist.capture |
| 4 | Landing routes and stats | Email delivery service | rendered contact inquiry email to operator | chiama | backend/modules/landing/routes.js:630 | emailService.sendEmail |
| 5 | Email delivery service | SMTP mail server | SMTP contact message | chiama | backend/services/emailService.js:108 | transporter.sendMail |

### Scheduled Telegram task summary delivery

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Task scheduler, User, Task, Telegram |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Task scheduler | daily, weekdays, weekly, 1h, 2h, 4h, 8h, 12h cron schedules |

**Effects**

| kind | node | what |
| --- | --- | --- |
| emitted event | Telegram | task summary message sent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Task scheduler | users with task_summary_enabled for current schedule frequency | legge | backend/modules/tasks/taskScheduler.js:129 | User.findAll( |
| 2 | Task | Task scheduler | due, overdue, and today tasks formatted into summary | legge | backend/modules/tasks/taskScheduler.js:141 | TaskSummaryService.sendSummaryToUser |
| 3 | Task scheduler | Telegram | formatted summary sent via Telegram Bot API | chiama | backend/modules/tasks/taskSummaryService.js:226 | poller.sendTelegramMessage( |

### Admin dashboard, user, and instance configuration

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Admin console, Admin, feedback, and blog routes, Billing and subscriptions routes, AI assistant routes, User, Site and admin record, Billing and usage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin console | Admin console pages |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | user accounts, roles, or MFA updated |
| state change | Site and admin record | instance settings updated |
| state change | Billing and usage | admin billing overrides applied |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin console | opens admin overview, users, OIDC, billing, waitlist, or AI usage screens | attiva | frontend/components/Admin/AdminDashboardPage.tsx:77 | getApiPath('admin/overview') |
| 2 | Admin console | Admin, feedback, and blog routes | GET/POST/PUT/DELETE /api/admin/* | chiama | backend/modules/admin/routes.js:17 | router.get('/admin/overview' |
| 3 | Admin console | Billing and subscriptions routes | GET/PUT /api/admin/billing/* plan overrides | chiama | backend/modules/billing/routes.js:27 | '/admin/billing/:userId/override' |
| 4 | Admin console | AI assistant routes | GET /api/admin/ai-usage | chiama | backend/modules/admin-ai-usage/routes.js:17 | router.get('/admin/ai-usage' |
| 5 | Admin, feedback, and blog routes | User | user creation, edits, role assignments, and MFA resets | scrive | backend/modules/admin/routes.js:30 | router.post('/admin/users' |
| 6 | Admin, feedback, and blog routes | Site and admin record | registration toggle, encrypted OIDC config, blog root note, and waitlist management | scrive | backend/modules/admin/routes.js:36 | router.put('/admin/oidc-config' |
| 7 | Billing and subscriptions routes | Billing and usage | manual plan override and usage queries | scrive | backend/modules/billing/routes.js:27 | adminSetOverride |
| 8 | Billing and usage | AI assistant routes | aggregated AI credit and request metrics | legge | backend/modules/admin-ai-usage/repository.js:11 | UsageCounter.sum('count' |

### Server boot, database preparation, and scheduler startup

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Container and release scripts, Database, Postgres, Backend API, Task scheduler, CalDAV sync scheduler, Telegram poller, Demo reset timer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Container and release scripts | scripts/docker-entrypoint.sh or backend/cmd/start.sh |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Postgres | schema baselined and migrations applied |
| state change | Backend API | HTTP server listening on port 3002 with schedulers running |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Container and release scripts | Database | schema baseline (db-prepare.js) and sequelize-cli migrations under PostgreSQL advisory lock | attiva | backend/cmd/start.sh:12 | node scripts/with-db-lock.js node scripts/db-prepare.js |
| 2 | Database | Postgres | DDL schema sync, migrations, and optional initial admin user | scrive | backend/cmd/start.sh:21 | sequelize-cli db:migrate |
| 3 | Container and release scripts | Backend API | exec node app.js on port 3002 | attiva | backend/cmd/start.sh:37 | exec node app.js |
| 4 | Backend API | Task scheduler | starts 17 node-cron jobs | attiva | backend/app.js:627 | await taskScheduler.initialize(); |
| 5 | Backend API | CalDAV sync scheduler | starts remote CalDAV sync cron | attiva | backend/app.js:631 | await caldavSyncScheduler.initialize(); |
| 6 | Backend API | Telegram poller | starts leader-elected Telegram polling | attiva | backend/app.js:624 | await initializeTelegramPolling(); |
| 7 | Backend API | Demo reset timer | starts periodic demo sandbox reset timer when enabled | attiva | backend/app.js:640 | setInterval(() => { |

### Hosted trial lifecycle, cleanup, and webhook retry jobs

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Task scheduler, Billing and usage, User, Site and admin record, Notification and webhook, Email delivery service, SMTP mail server, User webhook endpoints |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Task scheduler | account_lifecycle (0 3 * * *), cleanup_tokens (0 2 * * *), webhook_deliveries (* * * * *), webhook_summaries (*/5) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | expired trials erased and tokens cleaned |
| emitted event | SMTP mail server | trial/engagement emails delivered |
| emitted event | User webhook endpoints | queued webhooks and summaries delivered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Billing and usage | Task scheduler | expiring and unpaid ended trials | legge | backend/services/trialLifecycleService.js:87 | BillingAccount.findAll |
| 2 | Task scheduler | Email delivery service | trial reminders, deletion warnings, and engagement emails | chiama | backend/services/trialLifecycleService.js:67 | deliver('deletionWarning' |
| 3 | Email delivery service | SMTP mail server | lifecycle SMTP messages | chiama | backend/services/emailService.js:108 | transporter.sendMail |
| 4 | Task scheduler | User | erasure of expired unpaid trial accounts and cleanup of expired tokens | scrive | backend/services/trialLifecycleService.js:144 | eraseUserAccount(user.id) |
| 5 | Task scheduler | Site and admin record | pruning of expired rate limits and old site visits | scrive | backend/modules/tasks/taskScheduler.js:171 | cleanupExpiredRateLimits() |
| 6 | Notification and webhook | Task scheduler | pending/retried webhook deliveries | legge | backend/modules/webhooks/dispatcher.js:268 | WebhookDelivery.findAll |
| 7 | Task scheduler | User webhook endpoints | retried webhook events and scheduled webhook summaries | chiama | backend/modules/tasks/taskScheduler.js:69 | await processDue(); |

### Periodic demo sandbox reset

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Demo reset timer, User, Task, Project |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Demo reset timer | setInterval every TUDUDI_DEMO_RESET_MINUTES (default 60) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Task | demo tasks reset to baseline |
| state change | Project | demo projects reset to baseline |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Demo reset timer | User | re-ensures demo account under PostgreSQL job lock | scrive | backend/modules/demo/service.js:111 | async function resetDemo( |
| 2 | Demo reset timer | Task | wipes visitor changes and re-seeds demo tasks | scrive | backend/modules/demo/service.js:145 | seedDemoData(user.id, models) |
| 3 | Demo reset timer | Project | re-seeds demo projects | scrive | backend/modules/demo/service.js:145 | seedDemoData(user.id, models) |

### Continuous integration test and build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, CI workflow, Docker Hub, Postgres, Backend API, Web app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI workflow | push or pull_request targeting main |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | CI workflow | pass/fail check on lint, migrations, backend tests, and frontend build |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | push or pull request to main | attiva | .github/workflows/ci.yml:4 | pull_request: |
| 2 | Github Actions | CI workflow | runs test job on ubuntu-latest with Node 22 | attiva | .github/workflows/ci.yml:13 | test: |
| 3 | CI workflow | Docker Hub | pulls postgres:16-alpine service container | usa | .github/workflows/ci.yml:18 | image: postgres:16-alpine |
| 4 | CI workflow | Postgres | runs db-prepare.js and sequelize-cli db:migrate verification | scrive | .github/workflows/ci.yml:53 | node scripts/db-prepare.js |
| 5 | CI workflow | Backend API | runs ESLint and Jest backend test suite | attiva | .github/workflows/ci.yml:60 | npm run backend:test |
| 6 | CI workflow | Web app | runs TypeScript check and Webpack production build | attiva | .github/workflows/ci.yml:63 | npm run build |

### Release, multi-arch image publish, and hosted deploy dispatch

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, Release workflow, Container and release scripts, Docker publish workflow, Docker Hub, GitHub, Discord, Hosted deployment repository (tududi/ci) |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Release workflow | workflow_dispatch on Release workflow |
| evento del repository | Docker publish workflow | push of tag v* |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Docker Hub | multi-arch release image published |
| state change | GitHub | GHCR image tagged and GitHub Release created |
| emitted event | Discord | release announcement posted |
| emitted event | Hosted deployment repository (tududi/ci) | Kamal production deploy triggered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | workflow_dispatch with release channel, bump, and deploy flag | attiva | .github/workflows/release.yml:15 | workflow_dispatch: |
| 2 | Github Actions | Release workflow | starts cut, publish, and deploy jobs | attiva | .github/workflows/release.yml:44 | cut: |
| 3 | Release workflow | Container and release scripts | runs version-plan.js and create-version.sh to bump package.json, CHANGELOG.md, and tag | attiva | .github/workflows/release.yml:87 | ./scripts/create-version.sh --no-push |
| 4 | Release workflow | Docker publish workflow | reusable workflow_call for tagged version | chiama | .github/workflows/release.yml:100 | uses: ./.github/workflows/docker-publish.yml |
| 5 | Docker publish workflow | Docker Hub | pulls node:22-alpine and pushes multi-arch chrisvel/tududi digests and tags | scrive | .github/workflows/docker-publish.yml:137 | chrisvel/tududi |
| 6 | Docker publish workflow | GitHub | pushes ghcr.io/chrisvel/tududi tags and creates GitHub Release | scrive | .github/workflows/docker-publish.yml:211 | ghcr.io/chrisvel/tududi |
| 7 | Docker publish workflow | Discord | posts release notes embed to Discord webhook | chiama | .github/workflows/docker-publish.yml:290 | DISCORD_WEBHOOK_URL |
| 8 | Release workflow | Hosted deployment repository (tududi/ci) | repository_dispatch event_type=deploy and polls deploy workflow run | chiama | .github/workflows/release.yml:130 | gh api repos/tududi/ci/dispatches |

### Local end-to-end Playwright browser testing

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, E2E tests, Postgres, Backend API, Web app, Sign-in and registration, Today and daily plan |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | E2E tests | npm run test:ui |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | E2E tests | Playwright test pass/fail and tududi_e2e database dropped on exit |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | E2E tests | runs npm run test:ui | attiva | package.json:14 | bash e2e/bin/run-e2e.sh |
| 2 | E2E tests | Postgres | drops and recreates tududi_e2e database | scrive | e2e/bin/run-e2e.sh:40 | node e2e/bin/reset-e2e-db.js |
| 3 | E2E tests | Backend API | starts Express test server on port 3310 with seeded test account | attiva | e2e/bin/run-e2e.sh:50 | ./cmd/start.sh |
| 4 | E2E tests | Web app | starts Webpack dev server on port 4180 proxying to backend | attiva | e2e/bin/run-e2e.sh:96 | npm run frontend:dev |
| 5 | E2E tests | Sign-in and registration | Chromium browser submits test credentials on /login | attiva | e2e/helpers/testHelpers.ts:15 | appUrl + '/login' |
| 6 | Today and daily plan | E2E tests | asserts /today redirect and UI flows | legge | e2e/helpers/testHelpers.ts:24 | toHaveURL(/\/today$/) |

### PostgreSQL database backup script

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, devops |
| nodes | Developer, Container and release scripts, Postgres, Backups storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Container and release scripts | ./scripts/pg-backup.sh [dest] |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Backups storage | compressed PostgreSQL dump written and older dumps pruned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Container and release scripts | runs scripts/pg-backup.sh (or cron/sidecar) | attiva | scripts/pg-backup.sh:13 | BACKUP_DIR:-./backups |
| 2 | Postgres | Container and release scripts | pg_dump SQL stream | legge | scripts/pg-backup.sh:31 | pg_dump --no-owner --no-acl |
| 3 | Container and release scripts | Backups storage | gzip-compressed .sql.gz dump and retention pruning | scrive | scripts/pg-backup.sh:32 | mv "$TMP" "$FILE" |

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

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | source_roots | languages | toolchains | technologies | start | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tududi | module | app | web | yes | . | npm | package.json | package-lock.json | frontend, backend, e2e | javascript, typescript, tsx, ejs, html, css, shell, dockerfile | `[{"tool": "node", "version": "22", "declared_in": "Dockerfile:7"}, {"tool": "node", "version": "22", "declared_in": ".github/workflows/ci.yml:41"}, {"tool": "npm", "version": "11.6.4", "declared_in": "Dockerfile:16"}]` | apprise, autoprefixer, axios, babel, babel-jest, bcrypt, caldav, chrono-node, cloudflare-turnstile, codemirror, compression, compromise, connect-session-sequelize, cors, cross-env, csv-parse, date-fns, disposable-email-domains-js, dnd-kit, docker, docker-compose, dotenv, ejs, eslint, exceljs, express, express-rate-limit, express-session, faker, fast-xml-parser, fontawesome, github.actions, google-analytics, helmet, heroicons, highlight.js, i18next, ical.js, javascript, jest, jina-reader, jose, js-yaml, lemonsqueezy, linguaisync, lint-staged, lodash, lusca, marked, mermaid, modelcontextprotocol-sdk, moment-timezone, multer, nanoid, node-cron, nodejs, nodemailer, nodemon, npm, openai, openid-client, paddle, pg, pino, pino-http, playwright, postcss, postgresql, prettier, pwa-service-worker, qrcode, react, react-i18next, react-markdown, react-router-dom, rehype-highlight, remark-gfm, sequelize, sequelize-cli, slugify, stripe, supertest, swagger-jsdoc, swagger-ui-express, swc, swr, tailwind, telegram, testing-library-react, ts-jest, tsx, typescript, umzug, use-debounce, web-push, webpack, webpack-dev-server, xml2js, zustand | `{"command": "npm start", "declared_in": "package.json:9", "port": 8080}` | `{"command": "npm test", "declared_in": "package.json:13", "runner": "jest", "source": "project"}` | Self-hosted task, project, note and habit manager: a React web app on an Express and Sequelize API, with a marketing site, a CalDAV server and an MCP server. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | database | package.json:174, backend/config/db.js:31, docker-compose.yml:11 | postgresql | backend/models/index.js::sequelize, backend/services/jobLock.js |
| SMTP mail server | servizio o API | package.json:171, backend/config/config.js:82 |  | backend/services/emailService.js::sendEmail |
|  | servizio o API | backend/modules/telegram/telegramApi.js:4, backend/modules/telegram/telegramPoller.js:137 | telegram | backend/modules/telegram/telegramPoller.js::startPolling, backend/modules/telegram/service.js, backend/modules/telegram/telegramNotificationService.js::sendTelegramNotification |
|  | servizio o API | package.json:172, backend/modules/ai-assistant/service.js:4, linguaisync.config.js:8 | openai | backend/modules/ai-assistant/service.js::getOpenAIClient, backend/modules/daily-plan/ai.js |
|  | gateway | package.json:183, backend/modules/billing/stripeClient.js:27 | stripe | backend/modules/billing/providers/stripe.js::createCheckout, backend/modules/billing/providers/stripe.js::createPortal |
|  | gateway | backend/modules/billing/providers/paddle.js:19, frontend/utils/paddleCheckout.ts:11 | paddle | backend/modules/billing/providers/paddle.js::api, backend/modules/billing/payPage.js::payPage, frontend/utils/paddleCheckout.ts |
|  | gateway | backend/modules/billing/providers/lemonsqueezy.js:16 | lemonsqueezy | backend/modules/billing/providers/lemonsqueezy.js::api |
| OpenID Connect provider | autenticazione | package.json:173, backend/modules/oidc/service.js:1 |  | backend/modules/oidc/service.js::discoverProvider, backend/modules/oidc/service.js::handleCallback, backend/modules/oidc/service.js::validateAccessToken |
|  | servizio o API | backend/middleware/captcha.js:15, frontend/components/Auth/CaptchaWidget.tsx:17 | cloudflare.turnstile | backend/middleware/captcha.js::verifyToken, frontend/components/Auth/CaptchaWidget.tsx |
| Browser push services | servizio o API | package.json:188, backend/modules/push/service.js:22 |  | backend/modules/push/service.js::PushService.sendToUser |
| Apprise server | servizio o API | backend/modules/apprise/service.js:144 |  | backend/modules/apprise/service.js::post |
| Remote CalDAV servers | servizio o API | backend/modules/caldav/services/safe-request.js:1 |  | backend/modules/caldav/sync/pull-phase.js, backend/modules/caldav/sync/push-phase.js |
| External calendar feeds | servizio o API | backend/modules/calendar-feeds/fetcher.js:98 |  | backend/modules/calendar-feeds/fetcher.js::fetchFeed |
| User webhook endpoints | servizio o API | backend/modules/webhooks/dispatcher.js:153 |  | backend/modules/webhooks/dispatcher.js::post |
| Templates marketplace | servizio o API | backend/config/config.js:398, backend/modules/templates/service.js:496 |  | backend/modules/templates/service.js::TemplatesService.fetchMarketplaceTemplates, backend/modules/templates/service.js::TemplatesService.installMarketplaceTemplate |
|  | servizio o API | backend/modules/url/service.js:339 | jina-reader | backend/modules/url/service.js::fetchMetadataViaProxy |
|  | servizio o API | frontend/components/Onboarding/Welcome.tsx:54, backend/modules/url/service.js:151 | youtube | frontend/components/Onboarding/Welcome.tsx, backend/modules/url/service.js |
|  | servizio o API | backend/modules/landing/views/partials/head-assets.ejs:26 | google.analytics | backend/modules/landing/views/partials/head-assets.ejs |
| Dyneteq analytics | servizio o API | backend/modules/landing/views/partials/head-assets.ejs:10, backend/modules/blog/hostSwitch.js:20 |  | backend/modules/landing/views/partials/head-assets.ejs, backend/modules/blog/hostSwitch.js |
|  | servizio o API | .github/workflows/ci.yml:14, .github/workflows/docker-publish.yml:103, .github/workflows/release.yml:46 | github.actions | .github/workflows/ci.yml, .github/workflows/docker-publish.yml, .github/workflows/release.yml |
|  | servizio o API | .github/workflows/docker-publish.yml:199, backend/modules/landing/stats.js:34 | github | .github/workflows/docker-publish.yml, .github/workflows/release.yml, backend/modules/landing/stats.js |
|  | altro | Dockerfile:7, docker-compose.yml:11, .github/workflows/docker-publish.yml:137, backend/modules/landing/stats.js:42 | docker-hub | Dockerfile, .github/workflows/docker-publish.yml, backend/modules/landing/stats.js |
|  | servizio o API | .github/workflows/docker-publish.yml:290, backend/modules/landing/stats.js:52 | discord | .github/workflows/docker-publish.yml, backend/modules/landing/stats.js |

## 9. Entry points

### route

| kind | module | method | path | literal | at | handler | auth | also | note | middleware | group | prefix_at |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | tududi | POST | /api/billing/webhook | billing/webhook | backend/app.js:182 | backend/modules/billing/webhookRoutes.js::webhookHandler | provider webhook signature | /api/v1/billing/webhook |  |  |  |  |
|  | tududi | GET | /billing/pay | /billing/pay | backend/app.js:185 | backend/modules/billing/payPage.js::payPage | public |  |  |  |  |  |
|  | tududi | GET | /api-docs/swagger.json | /api-docs/swagger.json | backend/app.js:460 |  | session/bearer |  | enabled when SWAGGER_ENABLED !== 'false' |  |  |  |
|  | tududi | GET | /api-docs | /api-docs | backend/app.js:469 |  | session/bearer |  | Swagger UI when SWAGGER_ENABLED !== 'false' |  |  |  |
|  | tududi | GET | /api/health | /health | backend/app.js:482 |  | public | /api/v1/health |  |  |  |  |
|  | tududi | GET | /api/health/ready | /health/ready | backend/app.js:496 | backend/services/healthService.js::readiness | public | /api/v1/health/ready |  |  |  |  |
|  | tududi | GET | /api/uploads/* | /uploads | backend/app.js:372 |  | session/bearer + resource read access | /api/v1/uploads/* |  | backend/middleware/uploadsAccess.js::uploadsAccessControl |  |  |
| static files | tududi | GET | /locales/* | /locales | backend/app.js:337 |  | public |  |  |  |  |  |
| SPA fallback (serves index.html for non-/api paths) | tududi | GET | /* | app.get('*' | backend/app.js:592 |  | public |  |  |  |  |  |
|  | tududi | GET | /api/admin/ai-usage | /admin/ai-usage | backend/modules/admin-ai-usage/routes.js:17 |  | session/bearer | /api/v1/admin/ai-usage |  |  | admin-ai-usage | backend/app.js:568 |
|  | tududi | POST | /api/admin/set-admin-role | /admin/set-admin-role | backend/modules/admin/routes.js:16 |  | session/bearer | /api/v1/admin/set-admin-role |  |  | admin | backend/app.js:547 |
|  | tududi | GET | /api/admin/overview | /admin/overview | backend/modules/admin/routes.js:17 |  | session/bearer | /api/v1/admin/overview |  |  | admin | backend/app.js:547 |
|  | tududi | GET | /api/admin/overview/users | /admin/overview/users | backend/modules/admin/routes.js:18 |  | session/bearer | /api/v1/admin/overview/users |  |  | admin | backend/app.js:547 |
|  | tududi | GET | /api/admin/users/:id/emails | /admin/users/:id/emails | backend/modules/admin/routes.js:19 |  | session/bearer | /api/v1/admin/users/:id/emails |  |  | admin | backend/app.js:547 |
|  | tududi | GET | /api/admin/users/:id/emails/:key/preview | /admin/users/:id/emails/:key/preview | backend/modules/admin/routes.js:21 |  | session/bearer | /api/v1/admin/users/:id/emails/:key/preview |  |  | admin | backend/app.js:547 |
|  | tududi | POST | /api/admin/users/:id/emails/:key/send | /admin/users/:id/emails/:key/send | backend/modules/admin/routes.js:24 |  | session/bearer | /api/v1/admin/users/:id/emails/:key/send |  |  | admin | backend/app.js:547 |
|  | tududi | GET | /api/admin/waitlist | /admin/waitlist | backend/modules/admin/routes.js:25 |  | session/bearer | /api/v1/admin/waitlist |  |  | admin | backend/app.js:547 |
|  | tududi | GET | /api/admin/waitlist/export | /admin/waitlist/export | backend/modules/admin/routes.js:26 |  | session/bearer | /api/v1/admin/waitlist/export |  |  | admin | backend/app.js:547 |
|  | tududi | DELETE | /api/admin/waitlist/:id | /admin/waitlist/:id | backend/modules/admin/routes.js:27 |  | session/bearer | /api/v1/admin/waitlist/:id |  |  | admin | backend/app.js:547 |
|  | tududi | GET | /api/admin/roles | /admin/roles | backend/modules/admin/routes.js:28 |  | session/bearer | /api/v1/admin/roles |  |  | admin | backend/app.js:547 |
|  | tududi | GET | /api/admin/users | /admin/users | backend/modules/admin/routes.js:29 |  | session/bearer | /api/v1/admin/users |  |  | admin | backend/app.js:547 |
|  | tududi | POST | /api/admin/users | /admin/users | backend/modules/admin/routes.js:30 |  | session/bearer | /api/v1/admin/users |  |  | admin | backend/app.js:547 |
|  | tududi | PUT | /api/admin/users/:id | /admin/users/:id | backend/modules/admin/routes.js:31 |  | session/bearer | /api/v1/admin/users/:id |  |  | admin | backend/app.js:547 |
|  | tududi | DELETE | /api/admin/users/:id | /admin/users/:id | backend/modules/admin/routes.js:32 |  | session/bearer | /api/v1/admin/users/:id |  |  | admin | backend/app.js:547 |
|  | tududi | POST | /api/admin/users/:id/mfa/reset | /admin/users/:id/mfa/reset | backend/modules/admin/routes.js:33 |  | session/bearer | /api/v1/admin/users/:id/mfa/reset |  |  | admin | backend/app.js:547 |
|  | tududi | POST | /api/admin/toggle-registration | /admin/toggle-registration | backend/modules/admin/routes.js:34 |  | session/bearer | /api/v1/admin/toggle-registration |  |  | admin | backend/app.js:547 |
|  | tududi | GET | /api/admin/oidc-config | /admin/oidc-config | backend/modules/admin/routes.js:35 |  | session/bearer | /api/v1/admin/oidc-config |  |  | admin | backend/app.js:547 |
|  | tududi | PUT | /api/admin/oidc-config | /admin/oidc-config | backend/modules/admin/routes.js:36 |  | session/bearer | /api/v1/admin/oidc-config |  |  | admin | backend/app.js:547 |
|  | tududi | GET | /api/admin/blog | /admin/blog | backend/modules/admin/routes.js:37 |  | session/bearer | /api/v1/admin/blog |  |  | admin | backend/app.js:547 |
|  | tududi | PUT | /api/admin/blog | /admin/blog | backend/modules/admin/routes.js:38 |  | session/bearer | /api/v1/admin/blog |  |  | admin | backend/app.js:547 |
|  | tududi | GET | /api/ai-assistant/config | /ai-assistant/config | backend/modules/ai-assistant/routes.js:8 |  | session/bearer | /api/v1/ai-assistant/config |  |  | ai-assistant | backend/app.js:567 |
|  | tududi | GET | /api/ai-assistant/daily-brief | /ai-assistant/daily-brief | backend/modules/ai-assistant/routes.js:9 |  | session/bearer | /api/v1/ai-assistant/daily-brief |  |  | ai-assistant | backend/app.js:567 |
|  | tududi | POST | /api/ai-assistant/daily-brief | /ai-assistant/daily-brief | backend/modules/ai-assistant/routes.js:11 |  | session/bearer | /api/v1/ai-assistant/daily-brief |  |  | ai-assistant | backend/app.js:567 |
|  | tududi | GET | /api/ai-assistant/task-insights/:taskUid | /ai-assistant/task-insights/:taskUid | backend/modules/ai-assistant/routes.js:16 |  | session/bearer | /api/v1/ai-assistant/task-insights/:taskUid |  |  | ai-assistant | backend/app.js:567 |
|  | tududi | PATCH | /api/ai-assistant/task-insights/:taskUid/dismissed | /ai-assistant/task-insights/:taskUid/dismissed | backend/modules/ai-assistant/routes.js:20 |  | session/bearer | /api/v1/ai-assistant/task-insights/:taskUid/dismissed |  |  | ai-assistant | backend/app.js:567 |
|  | tududi | POST | /api/ai-assistant/task-insights | /ai-assistant/task-insights | backend/modules/ai-assistant/routes.js:24 |  | session/bearer | /api/v1/ai-assistant/task-insights |  |  | ai-assistant | backend/app.js:567 |
|  | tududi | GET | /api/ai-assistant/project-insights/:projectUid | /ai-assistant/project-insights/:projectUid | backend/modules/ai-assistant/routes.js:29 |  | session/bearer | /api/v1/ai-assistant/project-insights/:projectUid |  |  | ai-assistant | backend/app.js:567 |
|  | tududi | PATCH | /api/ai-assistant/project-insights/:projectUid/dismissed | /ai-assistant/project-insights/:projectUid/dismissed | backend/modules/ai-assistant/routes.js:33 |  | session/bearer | /api/v1/ai-assistant/project-insights/:projectUid/dismissed |  |  | ai-assistant | backend/app.js:567 |
|  | tududi | POST | /api/ai-assistant/project-insights | /ai-assistant/project-insights | backend/modules/ai-assistant/routes.js:37 |  | session/bearer | /api/v1/ai-assistant/project-insights |  |  | ai-assistant | backend/app.js:567 |
|  | tududi | GET | /api/apprise/config | /apprise/config | backend/modules/apprise/routes.js:8 |  | session/bearer | /api/v1/apprise/config |  |  | apprise | backend/app.js:577 |
|  | tududi | PUT | /api/apprise/config | /apprise/config | backend/modules/apprise/routes.js:9 |  | session/bearer | /api/v1/apprise/config |  |  | apprise | backend/app.js:577 |
|  | tududi | DELETE | /api/apprise/config | /apprise/config | backend/modules/apprise/routes.js:10 |  | session/bearer | /api/v1/apprise/config |  |  | apprise | backend/app.js:577 |
|  | tududi | POST | /api/apprise/test | /apprise/test | backend/modules/apprise/routes.js:11 |  | session/bearer | /api/v1/apprise/test |  |  | apprise | backend/app.js:577 |
|  | tududi | PUT | /api/areas/order | /areas/order | backend/modules/areas/routes.js:15 |  | session/bearer | /api/v1/areas/order |  |  | areas | backend/app.js:549 |
|  | tududi | GET | /api/areas | /areas | backend/modules/areas/routes.js:16 |  | session/bearer | /api/v1/areas |  |  | areas | backend/app.js:549 |
|  | tududi | GET | /api/areas/:uid | /areas/:uid | backend/modules/areas/routes.js:17 |  | session/bearer | /api/v1/areas/:uid |  |  | areas | backend/app.js:549 |
|  | tududi | POST | /api/areas | /areas | backend/modules/areas/routes.js:19 |  | session/bearer | /api/v1/areas |  |  | areas | backend/app.js:549 |
|  | tududi | PATCH | /api/areas/:uid | /areas/:uid | backend/modules/areas/routes.js:23 |  | session/bearer | /api/v1/areas/:uid |  |  | areas | backend/app.js:549 |
|  | tududi | DELETE | /api/areas/:uid | /areas/:uid | backend/modules/areas/routes.js:24 |  | session/bearer | /api/v1/areas/:uid |  |  | areas | backend/app.js:549 |
|  | tududi | GET | /api/version | /version | backend/modules/auth/routes.js:18 |  | public | /api/v1/version |  |  | auth | backend/app.js:529 |
|  | tududi | GET | /api/config | /config | backend/modules/auth/routes.js:19 |  | public | /api/v1/config |  |  | auth | backend/app.js:529 |
|  | tududi | GET | /api/registration-status | /registration-status | backend/modules/auth/routes.js:20 |  | public | /api/v1/registration-status |  |  | auth | backend/app.js:529 |
|  | tududi | GET | /api/password-auth-status | /password-auth-status | backend/modules/auth/routes.js:22 |  | public | /api/v1/password-auth-status |  |  | auth | backend/app.js:529 |
|  | tududi | GET | /api/csrf-token | /csrf-token | backend/modules/auth/routes.js:26 |  | public | /api/v1/csrf-token |  |  | auth | backend/app.js:529 |
|  | tududi | POST | /api/register | /register | backend/modules/auth/routes.js:28 |  | public | /api/v1/register |  |  | auth | backend/app.js:529 |
|  | tududi | GET | /api/verify-email | /verify-email | backend/modules/auth/routes.js:34 |  | public | /api/v1/verify-email |  |  | auth | backend/app.js:529 |
|  | tududi | POST | /api/resend-verification | /resend-verification | backend/modules/auth/routes.js:36 |  | public | /api/v1/resend-verification |  |  | auth | backend/app.js:529 |
|  | tududi | GET | /api/current_user | /current_user | backend/modules/auth/routes.js:42 |  | public | /api/v1/current_user |  |  | auth | backend/app.js:529 |
|  | tududi | POST | /api/login | /login | backend/modules/auth/routes.js:43 |  | public | /api/v1/login |  |  | auth | backend/app.js:529 |
|  | tududi | POST | /api/forgot-password | /forgot-password | backend/modules/auth/routes.js:45 |  | public | /api/v1/forgot-password |  |  | auth | backend/app.js:529 |
|  | tududi | POST | /api/reset-password | /reset-password | backend/modules/auth/routes.js:51 |  | public | /api/v1/reset-password |  |  | auth | backend/app.js:529 |
|  | tududi | POST | /api/sign-in-link/peek | /sign-in-link/peek | backend/modules/auth/routes.js:56 |  | public | /api/v1/sign-in-link/peek |  |  | auth | backend/app.js:529 |
|  | tududi | POST | /api/sign-in-link/redeem | /sign-in-link/redeem | backend/modules/auth/routes.js:61 |  | public | /api/v1/sign-in-link/redeem |  |  | auth | backend/app.js:529 |
|  | tududi | GET | /api/logout | /logout | backend/modules/auth/routes.js:65 |  | public | /api/v1/logout |  |  | auth | backend/app.js:529 |
|  | tududi | POST | /api/backup/export | /backup/export | backend/modules/backup/routes.js:34 |  | session/bearer | /api/v1/backup/export |  |  | backup | backend/app.js:561 |
|  | tududi | POST | /api/backup/import | /backup/import | backend/modules/backup/routes.js:36 |  | session/bearer | /api/v1/backup/import |  |  | backup | backend/app.js:561 |
|  | tududi | POST | /api/backup/validate | /backup/validate | backend/modules/backup/routes.js:42 |  | session/bearer | /api/v1/backup/validate |  |  | backup | backend/app.js:561 |
|  | tududi | GET | /api/backup/list | /backup/list | backend/modules/backup/routes.js:47 |  | session/bearer | /api/v1/backup/list |  |  | backup | backend/app.js:561 |
|  | tududi | GET | /api/backup/:uid/download | /backup/:uid/download | backend/modules/backup/routes.js:48 |  | session/bearer | /api/v1/backup/:uid/download |  |  | backup | backend/app.js:561 |
|  | tududi | POST | /api/backup/:uid/restore | /backup/:uid/restore | backend/modules/backup/routes.js:50 |  | session/bearer | /api/v1/backup/:uid/restore |  |  | backup | backend/app.js:561 |
|  | tududi | DELETE | /api/backup/:uid | /backup/:uid | backend/modules/backup/routes.js:54 |  | session/bearer | /api/v1/backup/:uid |  |  | backup | backend/app.js:561 |
|  | tududi | GET | /api/billing | /billing | backend/modules/billing/routes.js:18 |  | session/bearer | /api/v1/billing |  |  | billing | backend/app.js:562 |
|  | tududi | GET | /api/billing/plans | /billing/plans | backend/modules/billing/routes.js:19 |  | session/bearer | /api/v1/billing/plans |  |  | billing | backend/app.js:562 |
|  | tududi | POST | /api/billing/checkout | /billing/checkout | backend/modules/billing/routes.js:20 |  | session/bearer | /api/v1/billing/checkout |  |  | billing | backend/app.js:562 |
|  | tududi | POST | /api/billing/plan | /billing/plan | backend/modules/billing/routes.js:21 |  | session/bearer | /api/v1/billing/plan |  |  | billing | backend/app.js:562 |
|  | tududi | POST | /api/billing/portal | /billing/portal | backend/modules/billing/routes.js:22 |  | session/bearer | /api/v1/billing/portal |  |  | billing | backend/app.js:562 |
|  | tududi | POST | /api/billing/sync | /billing/sync | backend/modules/billing/routes.js:23 |  | session/bearer | /api/v1/billing/sync |  |  | billing | backend/app.js:562 |
|  | tududi | GET | /api/admin/billing | /admin/billing | backend/modules/billing/routes.js:25 |  | session/bearer | /api/v1/admin/billing |  |  | billing | backend/app.js:562 |
|  | tududi | GET | /api/admin/billing/:userId | /admin/billing/:userId | backend/modules/billing/routes.js:26 |  | session/bearer | /api/v1/admin/billing/:userId |  |  | billing | backend/app.js:562 |
|  | tududi | PUT | /api/admin/billing/:userId/override | /admin/billing/:userId/override | backend/modules/billing/routes.js:27 |  | session/bearer | /api/v1/admin/billing/:userId/override |  |  | billing | backend/app.js:562 |
|  | tududi | DELETE | /api/admin/billing/:userId/override | /admin/billing/:userId/override | backend/modules/billing/routes.js:28 |  | session/bearer | /api/v1/admin/billing/:userId/override |  |  | billing | backend/app.js:562 |
|  | tududi | POST | /api/admin/billing/:userId/sync | /admin/billing/:userId/sync | backend/modules/billing/routes.js:29 |  | session/bearer | /api/v1/admin/billing/:userId/sync |  |  | billing | backend/app.js:562 |
|  | tududi | GET | /api/public/blog | /public/blog | backend/modules/blog/routes.js:13 |  | public | /api/v1/public/blog |  |  | blog | backend/app.js:536 |
|  | tududi | GET | /api/public/blog/posts/:slug | /public/blog/posts/:slug | backend/modules/blog/routes.js:23 |  | public | /api/v1/public/blog/posts/:slug |  |  | blog | backend/app.js:536 |
|  | tududi | GET | /api/caldav/calendars | /calendars | backend/modules/caldav/api/routes.js:7 |  | session/bearer |  |  |  | caldav | backend/modules/caldav/routes.js:273 |
|  | tududi | GET | /api/caldav/calendars/:id | /calendars/:id | backend/modules/caldav/api/routes.js:8 |  | session/bearer |  |  |  | caldav | backend/modules/caldav/routes.js:273 |
|  | tududi | POST | /api/caldav/calendars | /calendars | backend/modules/caldav/api/routes.js:9 |  | session/bearer |  |  |  | caldav | backend/modules/caldav/routes.js:273 |
|  | tududi | PUT | /api/caldav/calendars/:id | /calendars/:id | backend/modules/caldav/api/routes.js:10 |  | session/bearer |  |  |  | caldav | backend/modules/caldav/routes.js:273 |
|  | tududi | DELETE | /api/caldav/calendars/:id | /calendars/:id | backend/modules/caldav/api/routes.js:11 |  | session/bearer |  |  |  | caldav | backend/modules/caldav/routes.js:273 |
|  | tududi | GET | /api/caldav/remote-calendars | /remote-calendars | backend/modules/caldav/api/routes.js:13 |  | session/bearer |  |  |  | caldav | backend/modules/caldav/routes.js:273 |
|  | tududi | GET | /api/caldav/remote-calendars/:id | /remote-calendars/:id | backend/modules/caldav/api/routes.js:14 |  | session/bearer |  |  |  | caldav | backend/modules/caldav/routes.js:273 |
|  | tududi | POST | /api/caldav/remote-calendars | /remote-calendars | backend/modules/caldav/api/routes.js:15 |  | session/bearer |  |  |  | caldav | backend/modules/caldav/routes.js:273 |
|  | tududi | PUT | /api/caldav/remote-calendars/:id | /remote-calendars/:id | backend/modules/caldav/api/routes.js:17 |  | session/bearer |  |  |  | caldav | backend/modules/caldav/routes.js:273 |
|  | tududi | DELETE | /api/caldav/remote-calendars/:id | /remote-calendars/:id | backend/modules/caldav/api/routes.js:21 |  | session/bearer |  |  |  | caldav | backend/modules/caldav/routes.js:273 |
|  | tududi | POST | /api/caldav/remote-calendars/test-connection | /remote-calendars/test-connection | backend/modules/caldav/api/routes.js:25 |  | session/bearer |  |  |  | caldav | backend/modules/caldav/routes.js:273 |
|  | tududi | POST | /api/caldav/sync/calendars/:id | /sync/calendars/:id | backend/modules/caldav/api/routes.js:29 |  | session/bearer |  |  |  | caldav | backend/modules/caldav/routes.js:273 |
|  | tududi | POST | /api/caldav/sync/all | /sync/all | backend/modules/caldav/api/routes.js:30 |  | session/bearer |  |  |  | caldav | backend/modules/caldav/routes.js:273 |
|  | tududi | GET | /api/caldav/sync/status/:id | /sync/status/:id | backend/modules/caldav/api/routes.js:31 |  | session/bearer |  |  |  | caldav | backend/modules/caldav/routes.js:273 |
|  | tududi | GET | /api/caldav/sync/scheduler/status | /sync/scheduler/status | backend/modules/caldav/api/routes.js:32 |  | session/bearer |  |  |  | caldav | backend/modules/caldav/routes.js:273 |
|  | tududi | GET | /api/caldav/conflicts | /conflicts | backend/modules/caldav/api/routes.js:34 |  | session/bearer |  |  |  | caldav | backend/modules/caldav/routes.js:273 |
|  | tududi | GET | /api/caldav/conflicts/:taskId | /conflicts/:taskId | backend/modules/caldav/api/routes.js:35 |  | session/bearer |  |  |  | caldav | backend/modules/caldav/routes.js:273 |
|  | tududi | POST | /api/caldav/conflicts/:taskId/resolve | /conflicts/:taskId/resolve | backend/modules/caldav/api/routes.js:36 |  | session/bearer |  |  |  | caldav | backend/modules/caldav/routes.js:273 |
|  | tududi | ALL | /.well-known/caldav |  | backend/modules/caldav/routes.js:33 |  | caldav_auth |  |  |  | caldav |  |
|  | tududi | ALL | / |  | backend/modules/caldav/routes.js:44 |  | caldav_auth |  |  |  | caldav |  |
|  | tududi | ALL | /principals/ |  | backend/modules/caldav/routes.js:51 |  | caldav_auth |  |  |  | caldav |  |
|  | tududi | OPTIONS | /caldav/:username/ |  | backend/modules/caldav/routes.js:58 |  | caldav_auth |  |  |  | caldav |  |
|  | tududi | OPTIONS | /caldav/:username/tasks/ |  | backend/modules/caldav/routes.js:60 |  | caldav_auth |  |  |  | caldav |  |
|  | tududi | OPTIONS | /caldav/:username/tasks/:uid |  | backend/modules/caldav/routes.js:66 |  | caldav_auth |  |  |  | caldav |  |
|  | tududi | OPTIONS | /caldav/:username/projects/ |  | backend/modules/caldav/routes.js:73 |  | caldav_auth |  |  |  | caldav |  |
|  | tududi | OPTIONS | /caldav/:username/projects/:projectUid/ |  | backend/modules/caldav/routes.js:79 |  | caldav_auth |  |  |  | caldav |  |
|  | tududi | OPTIONS | /caldav/:username/projects/:projectUid/:uid |  | backend/modules/caldav/routes.js:85 |  | caldav_auth |  |  |  | caldav |  |
|  | tududi | ALL | /caldav/:username/projects/ |  | backend/modules/caldav/routes.js:133 |  | caldav_auth |  |  |  | caldav |  |
|  | tududi | ALL | /caldav/:username/projects/:projectUid/ |  | backend/modules/caldav/routes.js:143 |  | caldav_auth |  |  |  | caldav |  |
|  | tududi | ALL | /caldav/:username/tasks/ |  | backend/modules/caldav/routes.js:155 |  | caldav_auth |  |  |  | caldav |  |
|  | tududi | ALL | /caldav/:username/tasks/:uid |  | backend/modules/caldav/routes.js:168 |  | caldav_auth |  |  |  | caldav |  |
|  | tududi | GET | /caldav/:username/tasks/ |  | backend/modules/caldav/routes.js:187 |  | caldav_auth |  |  |  | caldav |  |
|  | tududi | GET | /caldav/:username/tasks/:uid |  | backend/modules/caldav/routes.js:222 |  | caldav_auth |  |  |  | caldav |  |
|  | tududi | PUT | /caldav/:username/tasks/:uid |  | backend/modules/caldav/routes.js:228 |  | caldav_auth |  |  |  | caldav |  |
|  | tududi | DELETE | /caldav/:username/tasks/:uid |  | backend/modules/caldav/routes.js:234 |  | caldav_auth |  |  |  | caldav |  |
|  | tududi | GET | /caldav/:username/projects/:projectUid/ |  | backend/modules/caldav/routes.js:245 |  | caldav_auth |  |  |  | caldav |  |
|  | tududi | GET | /caldav/:username/projects/:projectUid/:uid |  | backend/modules/caldav/routes.js:255 |  | caldav_auth |  |  |  | caldav |  |
|  | tududi | PUT | /caldav/:username/projects/:projectUid/:uid |  | backend/modules/caldav/routes.js:261 |  | caldav_auth |  |  |  | caldav |  |
|  | tududi | DELETE | /caldav/:username/projects/:projectUid/:uid |  | backend/modules/caldav/routes.js:267 |  | caldav_auth |  |  |  | caldav |  |
|  | tududi | PROPFIND | /caldav/ |  | backend/modules/caldav/routes.js:100 |  | caldav_auth |  |  |  | caldav |  |
|  | tududi | PROPFIND | /caldav/:username/ |  | backend/modules/caldav/routes.js:101 |  | caldav_auth |  |  |  | caldav |  |
|  | tududi | PROPFIND | /caldav/:username/tasks/ |  | backend/modules/caldav/routes.js:102 |  | caldav_auth |  |  |  | caldav |  |
|  | tududi | PROPFIND | /caldav/:username/tasks/:uid |  | backend/modules/caldav/routes.js:103 |  | caldav_auth |  |  |  | caldav |  |
|  | tududi | REPORT | /caldav/:username/tasks/ |  | backend/modules/caldav/routes.js:105 |  | caldav_auth |  |  |  | caldav |  |
|  | tududi | PROPFIND | /caldav/:username/projects/ |  | backend/modules/caldav/routes.js:112 |  | caldav_auth |  |  |  | caldav |  |
|  | tududi | PROPFIND | /caldav/:username/projects/:projectUid/ |  | backend/modules/caldav/routes.js:117 |  | caldav_auth |  |  |  | caldav |  |
|  | tududi | PROPFIND | /caldav/:username/projects/:projectUid/:uid |  | backend/modules/caldav/routes.js:122 |  | caldav_auth |  |  |  | caldav |  |
|  | tududi | REPORT | /caldav/:username/projects/:projectUid/ |  | backend/modules/caldav/routes.js:127 |  | caldav_auth |  |  |  | caldav |  |
|  | tududi | GET | /api/calendar-feeds | /calendar-feeds | backend/modules/calendar-feeds/routes.js:7 |  | session/bearer | /api/v1/calendar-feeds |  |  | calendar-feeds | backend/app.js:553 |
|  | tududi | GET | /api/calendar-feeds/events | /calendar-feeds/events | backend/modules/calendar-feeds/routes.js:8 |  | session/bearer | /api/v1/calendar-feeds/events |  |  | calendar-feeds | backend/app.js:553 |
|  | tududi | POST | /api/calendar-feeds | /calendar-feeds | backend/modules/calendar-feeds/routes.js:9 |  | session/bearer | /api/v1/calendar-feeds |  |  | calendar-feeds | backend/app.js:553 |
|  | tududi | PATCH | /api/calendar-feeds/:uid | /calendar-feeds/:uid | backend/modules/calendar-feeds/routes.js:10 |  | session/bearer | /api/v1/calendar-feeds/:uid |  |  | calendar-feeds | backend/app.js:553 |
|  | tududi | DELETE | /api/calendar-feeds/:uid | /calendar-feeds/:uid | backend/modules/calendar-feeds/routes.js:11 |  | session/bearer | /api/v1/calendar-feeds/:uid |  |  | calendar-feeds | backend/app.js:553 |
|  | tududi | GET | /api/task/:uid/comments | /task/:uid/comments | backend/modules/comments/routes.js:20 |  | session/bearer | /api/v1/task/:uid/comments |  |  | comments | backend/app.js:544 |
|  | tududi | POST | /api/task/:uid/comments | /task/:uid/comments | backend/modules/comments/routes.js:27 |  | session/bearer | /api/v1/task/:uid/comments |  |  | comments | backend/app.js:544 |
|  | tududi | POST | /api/task/:uid/comments/images | /task/:uid/comments/images | backend/modules/comments/routes.js:36 |  | session/bearer | /api/v1/task/:uid/comments/images |  |  | comments | backend/app.js:544 |
|  | tududi | DELETE | /api/comment/:uid | /comment/:uid | backend/modules/comments/routes.js:49 |  | session/bearer | /api/v1/comment/:uid |  |  | comments | backend/app.js:544 |
|  | tududi | POST | /api/comment/:uid/reaction | /comment/:uid/reaction | backend/modules/comments/routes.js:56 |  | session/bearer | /api/v1/comment/:uid/reaction |  |  | comments | backend/app.js:544 |
|  | tududi | GET | /api/daily-plan | /daily-plan | backend/modules/daily-plan/routes.js:8 |  | session/bearer | /api/v1/daily-plan |  |  | daily-plan | backend/app.js:551 |
|  | tududi | GET | /api/daily-plan/candidates | /daily-plan/candidates | backend/modules/daily-plan/routes.js:9 |  | session/bearer | /api/v1/daily-plan/candidates |  |  | daily-plan | backend/app.js:551 |
|  | tududi | GET | /api/daily-plan/ranking | /daily-plan/ranking | backend/modules/daily-plan/routes.js:10 |  | session/bearer | /api/v1/daily-plan/ranking |  |  | daily-plan | backend/app.js:551 |
|  | tududi | PUT | /api/daily-plan/ranking | /daily-plan/ranking | backend/modules/daily-plan/routes.js:11 |  | session/bearer | /api/v1/daily-plan/ranking |  |  | daily-plan | backend/app.js:551 |
|  | tududi | GET | /api/daily-plan/suggestions | /daily-plan/suggestions | backend/modules/daily-plan/routes.js:13 |  | session/bearer | /api/v1/daily-plan/suggestions |  |  | daily-plan | backend/app.js:551 |
|  | tududi | PUT | /api/daily-plan/suggestions | /daily-plan/suggestions | backend/modules/daily-plan/routes.js:17 |  | session/bearer | /api/v1/daily-plan/suggestions |  |  | daily-plan | backend/app.js:551 |
|  | tududi | GET | /api/daily-plan/hours | /daily-plan/hours | backend/modules/daily-plan/routes.js:20 |  | session/bearer | /api/v1/daily-plan/hours |  |  | daily-plan | backend/app.js:551 |
|  | tududi | PUT | /api/daily-plan/hours | /daily-plan/hours | backend/modules/daily-plan/routes.js:21 |  | session/bearer | /api/v1/daily-plan/hours |  |  | daily-plan | backend/app.js:551 |
|  | tududi | POST | /api/daily-plan/ai/draft | /daily-plan/ai/draft | backend/modules/daily-plan/routes.js:23 |  | session/bearer | /api/v1/daily-plan/ai/draft |  |  | daily-plan | backend/app.js:551 |
|  | tududi | POST | /api/daily-plan/ai/estimates | /daily-plan/ai/estimates | backend/modules/daily-plan/routes.js:28 |  | session/bearer | /api/v1/daily-plan/ai/estimates |  |  | daily-plan | backend/app.js:551 |
|  | tududi | PUT | /api/daily-plan/:date | /daily-plan/:date | backend/modules/daily-plan/routes.js:32 |  | session/bearer | /api/v1/daily-plan/:date |  |  | daily-plan | backend/app.js:551 |
|  | tududi | POST | /api/daily-plan/:date/carry-over | /daily-plan/:date/carry-over | backend/modules/daily-plan/routes.js:33 |  | session/bearer | /api/v1/daily-plan/:date/carry-over |  |  | daily-plan | backend/app.js:551 |
|  | tududi | POST | /api/daily-plan/:date/ai/wrap-up | /daily-plan/:date/ai/wrap-up | backend/modules/daily-plan/routes.js:35 |  | session/bearer | /api/v1/daily-plan/:date/ai/wrap-up |  |  | daily-plan | backend/app.js:551 |
|  | tududi | POST | /api/daily-plan/:date/start | /daily-plan/:date/start | backend/modules/daily-plan/routes.js:39 |  | session/bearer | /api/v1/daily-plan/:date/start |  |  | daily-plan | backend/app.js:551 |
|  | tududi | DELETE | /api/daily-plan/:date | /daily-plan/:date | backend/modules/daily-plan/routes.js:40 |  | session/bearer | /api/v1/daily-plan/:date |  |  | daily-plan | backend/app.js:551 |
|  | tududi | GET | /api/demo/status | /demo/status | backend/modules/demo/routes.js:15 |  | public | /api/v1/demo/status |  |  | demo | backend/app.js:532 |
|  | tududi | POST | /api/demo/login | /demo/login | backend/modules/demo/routes.js:21 |  | public | /api/v1/demo/login |  |  | demo | backend/app.js:532 |
|  | tududi | GET | /api/everyone | /everyone | backend/modules/everyone/routes.js:8 |  | session/bearer | /api/v1/everyone |  |  | everyone | backend/app.js:573 |
|  | tududi | GET | /api/everyone/timeline | /everyone/timeline | backend/modules/everyone/routes.js:11 |  | session/bearer | /api/v1/everyone/timeline |  |  | everyone | backend/app.js:573 |
|  | tududi | GET | /api/feature-flags | /feature-flags | backend/modules/feature-flags/routes.js:7 |  | public | /api/v1/feature-flags |  |  | feature-flags | backend/app.js:531 |
|  | tududi | POST | /api/feedback | /feedback | backend/modules/feedback/routes.js:10 |  | session/bearer | /api/v1/feedback |  |  | feedback | backend/app.js:575 |
|  | tududi | GET | /api/admin/feedback | /admin/feedback | backend/modules/feedback/routes.js:11 |  | session/bearer | /api/v1/admin/feedback |  |  | feedback | backend/app.js:575 |
|  | tududi | PATCH | /api/admin/feedback/:id | /admin/feedback/:id | backend/modules/feedback/routes.js:12 |  | session/bearer | /api/v1/admin/feedback/:id |  |  | feedback | backend/app.js:575 |
|  | tududi | DELETE | /api/admin/feedback/:id | /admin/feedback/:id | backend/modules/feedback/routes.js:13 |  | session/bearer | /api/v1/admin/feedback/:id |  |  | feedback | backend/app.js:575 |
|  | tududi | GET | /api/goals | /goals | backend/modules/goals/routes.js:8 |  | session/bearer | /api/v1/goals |  |  | goals | backend/app.js:550 |
|  | tududi | PUT | /api/goals/order | /goals/order | backend/modules/goals/routes.js:10 |  | session/bearer | /api/v1/goals/order |  |  | goals | backend/app.js:550 |
|  | tududi | GET | /api/goals/:uid | /goals/:uid | backend/modules/goals/routes.js:11 |  | session/bearer | /api/v1/goals/:uid |  |  | goals | backend/app.js:550 |
|  | tududi | POST | /api/goals | /goals | backend/modules/goals/routes.js:13 |  | session/bearer | /api/v1/goals |  |  | goals | backend/app.js:550 |
|  | tududi | PATCH | /api/goals/:uid | /goals/:uid | backend/modules/goals/routes.js:17 |  | session/bearer | /api/v1/goals/:uid |  |  | goals | backend/app.js:550 |
|  | tududi | DELETE | /api/goals/:uid | /goals/:uid | backend/modules/goals/routes.js:18 |  | session/bearer | /api/v1/goals/:uid |  |  | goals | backend/app.js:550 |
|  | tududi | GET | /api/groups | /groups | backend/modules/groups/routes.js:7 |  | session/bearer | /api/v1/groups |  |  | groups | backend/app.js:574 |
|  | tududi | GET | /api/groups/:uid | /groups/:uid | backend/modules/groups/routes.js:8 |  | session/bearer | /api/v1/groups/:uid |  |  | groups | backend/app.js:574 |
|  | tududi | GET | /api/admin/groups | /admin/groups | backend/modules/groups/routes.js:10 |  | session/bearer | /api/v1/admin/groups |  |  | groups | backend/app.js:574 |
|  | tududi | POST | /api/admin/groups | /admin/groups | backend/modules/groups/routes.js:11 |  | session/bearer | /api/v1/admin/groups |  |  | groups | backend/app.js:574 |
|  | tududi | GET | /api/admin/groups/:uid | /admin/groups/:uid | backend/modules/groups/routes.js:12 |  | session/bearer | /api/v1/admin/groups/:uid |  |  | groups | backend/app.js:574 |
|  | tududi | PATCH | /api/admin/groups/:uid | /admin/groups/:uid | backend/modules/groups/routes.js:13 |  | session/bearer | /api/v1/admin/groups/:uid |  |  | groups | backend/app.js:574 |
|  | tududi | DELETE | /api/admin/groups/:uid | /admin/groups/:uid | backend/modules/groups/routes.js:14 |  | session/bearer | /api/v1/admin/groups/:uid |  |  | groups | backend/app.js:574 |
|  | tududi | POST | /api/admin/groups/:uid/members | /admin/groups/:uid/members | backend/modules/groups/routes.js:15 |  | session/bearer | /api/v1/admin/groups/:uid/members |  |  | groups | backend/app.js:574 |
|  | tududi | DELETE | /api/admin/groups/:uid/members/:userId | /admin/groups/:uid/members/:userId | backend/modules/groups/routes.js:17 |  | session/bearer | /api/v1/admin/groups/:uid/members/:userId |  |  | groups | backend/app.js:574 |
|  | tududi | GET | /api/habits | /habits | backend/modules/habits/routes.js:9 |  | session/bearer | /api/v1/habits |  |  | habits | backend/app.js:545 |
|  | tududi | POST | /api/habits | /habits | backend/modules/habits/routes.js:11 |  | session/bearer | /api/v1/habits |  |  | habits | backend/app.js:545 |
|  | tududi | POST | /api/habits/:uid/complete | /habits/:uid/complete | backend/modules/habits/routes.js:17 |  | session/bearer | /api/v1/habits/:uid/complete |  |  | habits | backend/app.js:545 |
|  | tududi | POST | /api/habits/:uid/skip | /habits/:uid/skip | backend/modules/habits/routes.js:21 |  | session/bearer | /api/v1/habits/:uid/skip |  |  | habits | backend/app.js:545 |
|  | tududi | GET | /api/habits/:uid/completions | /habits/:uid/completions | backend/modules/habits/routes.js:23 |  | session/bearer | /api/v1/habits/:uid/completions |  |  | habits | backend/app.js:545 |
|  | tududi | PATCH | /api/habits/:uid/completions/:completionId | /habits/:uid/completions/:completionId | backend/modules/habits/routes.js:28 |  | session/bearer | /api/v1/habits/:uid/completions/:completionId |  |  | habits | backend/app.js:545 |
|  | tududi | DELETE | /api/habits/:uid/completions/:completionId | /habits/:uid/completions/:completionId | backend/modules/habits/routes.js:33 |  | session/bearer | /api/v1/habits/:uid/completions/:completionId |  |  | habits | backend/app.js:545 |
|  | tududi | GET | /api/habits/:uid/stats | /habits/:uid/stats | backend/modules/habits/routes.js:37 |  | session/bearer | /api/v1/habits/:uid/stats |  |  | habits | backend/app.js:545 |
|  | tududi | POST | /api/habits/:uid/archive | /habits/:uid/archive | backend/modules/habits/routes.js:38 |  | session/bearer | /api/v1/habits/:uid/archive |  |  | habits | backend/app.js:545 |
|  | tududi | POST | /api/habits/:uid/unarchive | /habits/:uid/unarchive | backend/modules/habits/routes.js:39 |  | session/bearer | /api/v1/habits/:uid/unarchive |  |  | habits | backend/app.js:545 |
|  | tududi | GET | /api/habits/:uid | /habits/:uid | backend/modules/habits/routes.js:40 |  | session/bearer | /api/v1/habits/:uid |  |  | habits | backend/app.js:545 |
|  | tududi | PUT | /api/habits/:uid | /habits/:uid | backend/modules/habits/routes.js:41 |  | session/bearer | /api/v1/habits/:uid |  |  | habits | backend/app.js:545 |
|  | tududi | DELETE | /api/habits/:uid | /habits/:uid | backend/modules/habits/routes.js:42 |  | session/bearer | /api/v1/habits/:uid |  |  | habits | backend/app.js:545 |
|  | tududi | GET | /api/inbox | /inbox | backend/modules/inbox/routes.js:10 |  | session/bearer | /api/v1/inbox |  |  | inbox | backend/app.js:557 |
|  | tududi | POST | /api/inbox | /inbox | backend/modules/inbox/routes.js:11 |  | session/bearer | /api/v1/inbox |  |  | inbox | backend/app.js:557 |
|  | tududi | POST | /api/inbox/analyze-text | /inbox/analyze-text | backend/modules/inbox/routes.js:12 |  | session/bearer | /api/v1/inbox/analyze-text |  |  | inbox | backend/app.js:557 |
|  | tududi | GET | /api/inbox/:uid | /inbox/:uid | backend/modules/inbox/routes.js:13 |  | session/bearer | /api/v1/inbox/:uid |  |  | inbox | backend/app.js:557 |
|  | tududi | PATCH | /api/inbox/:uid | /inbox/:uid | backend/modules/inbox/routes.js:14 |  | session/bearer | /api/v1/inbox/:uid |  |  | inbox | backend/app.js:557 |
|  | tududi | DELETE | /api/inbox/:uid | /inbox/:uid | backend/modules/inbox/routes.js:15 |  | session/bearer | /api/v1/inbox/:uid |  |  | inbox | backend/app.js:557 |
|  | tududi | PATCH | /api/inbox/:uid/process | /inbox/:uid/process | backend/modules/inbox/routes.js:16 |  | session/bearer | /api/v1/inbox/:uid/process |  |  | inbox | backend/app.js:557 |
|  | tududi | GET | /robots.txt |  | backend/modules/landing/routes.js:420 |  | public |  |  |  | landing |  |
|  | tududi | POST | /waitlist |  | backend/modules/landing/routes.js:483 |  | public |  |  |  | landing |  |
|  | tududi | GET | /en |  | backend/modules/landing/routes.js:518 |  | public |  |  |  | landing |  |
|  | tududi | GET | /en/cloud |  | backend/modules/landing/routes.js:535 |  | public |  |  |  | landing |  |
|  | tududi | GET | /${doc.slug} |  | backend/modules/landing/routes.js:543 |  | public |  |  |  | landing |  |
|  | tududi | GET | /contact |  | backend/modules/landing/routes.js:578 |  | public |  |  |  | landing |  |
|  | tududi | POST | /contact |  | backend/modules/landing/routes.js:607 |  | public |  |  |  | landing |  |
|  | tududi | GET | /sitemap.xml |  | backend/modules/landing/routes.js:662 |  | public |  |  |  | landing |  |
|  | tududi | GET | /pricing |  | backend/modules/landing/routes.js:706 |  | public |  |  |  | landing |  |
|  | tududi | GET | /features |  | backend/modules/landing/routes.js:707 |  | public |  |  |  | landing |  |
|  | tududi | GET | * | * | backend/modules/landing/routes.js:720 |  | public |  |  |  | landing |  |
|  | tududi | GET | /api/mcp/status | /mcp/status | backend/modules/mcp/routes.js:11 |  | session/bearer | /api/v1/mcp/status |  |  | mcp | backend/app.js:566 |
|  | tududi | GET | /api/mcp/config | /mcp/config | backend/modules/mcp/routes.js:14 |  | session/bearer | /api/v1/mcp/config |  |  | mcp | backend/app.js:566 |
|  | tududi | GET | /api/mcp/tools | /mcp/tools | backend/modules/mcp/routes.js:17 |  | session/bearer | /api/v1/mcp/tools |  |  | mcp | backend/app.js:566 |
|  | tududi | POST | /api/mcp | /mcp | backend/modules/mcp/routes.js:22 |  | session/bearer | /api/v1/mcp |  |  | mcp | backend/app.js:566 |
|  | tududi | POST | /api/members | /members | backend/modules/members/routes.js:12 |  | session/bearer | /api/v1/members |  |  | members | backend/app.js:570 |
|  | tududi | PATCH | /api/members/:id | /members/:id | backend/modules/members/routes.js:21 |  | session/bearer | /api/v1/members/:id |  |  | members | backend/app.js:570 |
|  | tududi | DELETE | /api/members/:id | /members/:id | backend/modules/members/routes.js:22 |  | session/bearer | /api/v1/members/:id |  |  | members | backend/app.js:570 |
|  | tududi | GET | /api/members/:id/handoff | /members/:id/handoff | backend/modules/members/routes.js:26 |  | session/bearer | /api/v1/members/:id/handoff |  |  | members | backend/app.js:570 |
|  | tududi | POST | /api/members/:id/sign-in-link | /members/:id/sign-in-link | backend/modules/members/routes.js:31 |  | session/bearer | /api/v1/members/:id/sign-in-link |  |  | members | backend/app.js:570 |
|  | tududi | DELETE | /api/members/:id/sign-in-link | /members/:id/sign-in-link | backend/modules/members/routes.js:36 |  | session/bearer | /api/v1/members/:id/sign-in-link |  |  | members | backend/app.js:570 |
|  | tududi | POST | /api/login/mfa | /login/mfa | backend/modules/mfa/routes.js:12 |  | mfa_pending_session | /api/v1/login/mfa |  |  | mfa | backend/app.js:530 |
|  | tududi | GET | /api/profile/mfa | /profile/mfa | backend/modules/mfa/routes.js:19 |  | session/bearer | /api/v1/profile/mfa |  |  | mfa | backend/app.js:580 |
|  | tududi | POST | /api/profile/mfa/setup | /profile/mfa/setup | backend/modules/mfa/routes.js:21 |  | session/bearer | /api/v1/profile/mfa/setup |  |  | mfa | backend/app.js:580 |
|  | tududi | POST | /api/profile/mfa/enable | /profile/mfa/enable | backend/modules/mfa/routes.js:27 |  | session/bearer | /api/v1/profile/mfa/enable |  |  | mfa | backend/app.js:580 |
|  | tududi | POST | /api/profile/mfa/disable | /profile/mfa/disable | backend/modules/mfa/routes.js:32 |  | session/bearer | /api/v1/profile/mfa/disable |  |  | mfa | backend/app.js:580 |
|  | tududi | POST | /api/profile/mfa/recovery-codes | /profile/mfa/recovery-codes | backend/modules/mfa/routes.js:34 |  | session/bearer | /api/v1/profile/mfa/recovery-codes |  |  | mfa | backend/app.js:580 |
|  | tududi | POST | /api/auth/reverify | /auth/reverify | backend/modules/mfa/routes.js:39 |  | session/bearer | /api/v1/auth/reverify |  |  | mfa | backend/app.js:580 |
|  | tududi | GET | /api/public/notes/:token | /public/notes/:token | backend/modules/notes/publicRoutes.js:9 |  | public | /api/v1/public/notes/:token |  |  | notes | backend/app.js:535 |
|  | tududi | GET | /api/public/notes/:token/files/:filename | /public/notes/:token/files/:filename | backend/modules/notes/publicRoutes.js:12 |  | public | /api/v1/public/notes/:token/files/:filename |  |  | notes | backend/app.js:535 |
|  | tududi | GET | /api/notes | /notes | backend/modules/notes/routes.js:13 |  | session/bearer | /api/v1/notes |  |  | notes | backend/app.js:554 |
|  | tududi | GET | /api/note/:uidSlug | /note/:uidSlug | backend/modules/notes/routes.js:17 |  | session/bearer | /api/v1/note/:uidSlug |  |  | notes | backend/app.js:554 |
|  | tududi | POST | /api/note | /note | backend/modules/notes/routes.js:25 |  | session/bearer | /api/v1/note |  |  | notes | backend/app.js:554 |
|  | tududi | PATCH | /api/note/:uid | /note/:uid | backend/modules/notes/routes.js:29 |  | session/bearer | /api/v1/note/:uid |  |  | notes | backend/app.js:554 |
|  | tududi | DELETE | /api/note/:uid | /note/:uid | backend/modules/notes/routes.js:38 |  | session/bearer | /api/v1/note/:uid |  |  | notes | backend/app.js:554 |
|  | tududi | GET | /api/note/:uid/backlinks | /note/:uid/backlinks | backend/modules/notes/routes.js:47 |  | session/bearer | /api/v1/note/:uid/backlinks |  |  | notes | backend/app.js:554 |
|  | tududi | GET | /api/note/:uid/public-share | /note/:uid/public-share | backend/modules/notes/routes.js:58 |  | session/bearer | /api/v1/note/:uid/public-share |  |  | notes | backend/app.js:554 |
|  | tududi | POST | /api/note/:uid/public-share | /note/:uid/public-share | backend/modules/notes/routes.js:66 |  | session/bearer | /api/v1/note/:uid/public-share |  |  | notes | backend/app.js:554 |
|  | tududi | PATCH | /api/note/:uid/public-share | /note/:uid/public-share | backend/modules/notes/routes.js:75 |  | session/bearer | /api/v1/note/:uid/public-share |  |  | notes | backend/app.js:554 |
|  | tududi | POST | /api/note/:uid/public-share/rotate | /note/:uid/public-share/rotate | backend/modules/notes/routes.js:84 |  | session/bearer | /api/v1/note/:uid/public-share/rotate |  |  | notes | backend/app.js:554 |
|  | tududi | DELETE | /api/note/:uid/public-share | /note/:uid/public-share | backend/modules/notes/routes.js:93 |  | session/bearer | /api/v1/note/:uid/public-share |  |  | notes | backend/app.js:554 |
|  | tududi | GET | /api/notifications | /notifications | backend/modules/notifications/routes.js:7 |  | session/bearer | /api/v1/notifications |  |  | notifications | backend/app.js:565 |
|  | tududi | GET | /api/notifications/unread-count | /notifications/unread-count | backend/modules/notifications/routes.js:9 |  | session/bearer | /api/v1/notifications/unread-count |  |  | notifications | backend/app.js:565 |
|  | tududi | POST | /api/notifications/:uid/read | /notifications/:uid/read | backend/modules/notifications/routes.js:12 |  | session/bearer | /api/v1/notifications/:uid/read |  |  | notifications | backend/app.js:565 |
|  | tududi | POST | /api/notifications/:uid/unread | /notifications/:uid/unread | backend/modules/notifications/routes.js:13 |  | session/bearer | /api/v1/notifications/:uid/unread |  |  | notifications | backend/app.js:565 |
|  | tududi | POST | /api/notifications/mark-all-read | /notifications/mark-all-read | backend/modules/notifications/routes.js:15 |  | session/bearer | /api/v1/notifications/mark-all-read |  |  | notifications | backend/app.js:565 |
|  | tududi | DELETE | /api/notifications/:uid | /notifications/:uid | backend/modules/notifications/routes.js:18 |  | session/bearer | /api/v1/notifications/:uid |  |  | notifications | backend/app.js:565 |
|  | tududi | POST | /api/test-notifications/trigger | /test-notifications/trigger | backend/modules/notifications/routes.js:20 |  | session/bearer | /api/v1/test-notifications/trigger |  |  | notifications | backend/app.js:565 |
|  | tududi | GET | /.well-known/oauth-protected-resource |  | backend/modules/oauth/routes.js:8 |  | public |  |  |  | oauth |  |
|  | tududi | GET | /api/oidc/providers | /providers | backend/modules/oidc/routes.js:10 |  | public |  |  |  | oidc | backend/app.js:533 |
|  | tududi | GET | /api/oidc/auth/:slug | /auth/:slug | backend/modules/oidc/routes.js:12 |  | public |  |  |  | oidc | backend/app.js:533 |
|  | tududi | GET | /api/oidc/callback/:slug | /callback/:slug | backend/modules/oidc/routes.js:14 |  | public |  |  |  | oidc | backend/app.js:533 |
|  | tududi | POST | /api/oidc/link/:slug | /link/:slug | backend/modules/oidc/routes.js:17 |  | session/bearer |  |  |  | oidc | backend/app.js:533 |
|  | tududi | DELETE | /api/oidc/unlink/:identityId | /unlink/:identityId | backend/modules/oidc/routes.js:23 |  | session/bearer |  |  |  | oidc | backend/app.js:533 |
|  | tududi | GET | /api/oidc/identities | /identities | backend/modules/oidc/routes.js:25 |  | session/bearer |  |  |  | oidc | backend/app.js:533 |
|  | tududi | POST | /api/onboarding/starter | /onboarding/starter | backend/modules/onboarding/routes.js:10 |  | session/bearer | /api/v1/onboarding/starter |  |  | onboarding | backend/app.js:552 |
|  | tududi | GET | /api/onboarding/examples | /onboarding/examples | backend/modules/onboarding/routes.js:11 |  | session/bearer | /api/v1/onboarding/examples |  |  | onboarding | backend/app.js:552 |
|  | tududi | DELETE | /api/onboarding/examples | /onboarding/examples | backend/modules/onboarding/routes.js:12 |  | session/bearer | /api/v1/onboarding/examples |  |  | onboarding | backend/app.js:552 |
|  | tududi | GET | /api/projects/:uidSlug/assignable-people | /projects/:uidSlug/assignable-people | backend/modules/people/routes.js:14 |  | session/bearer | /api/v1/projects/:uidSlug/assignable-people |  |  | people | backend/app.js:569 |
|  | tududi | GET | /api/people/assignable | /people/assignable | backend/modules/people/routes.js:26 |  | session/bearer | /api/v1/people/assignable |  |  | people | backend/app.js:569 |
|  | tududi | GET | /api/people | /people | backend/modules/people/routes.js:28 |  | session/bearer | /api/v1/people |  |  | people | backend/app.js:569 |
|  | tududi | GET | /api/people/:uid | /people/:uid | backend/modules/people/routes.js:29 |  | session/bearer | /api/v1/people/:uid |  |  | people | backend/app.js:569 |
|  | tududi | POST | /api/people | /people | backend/modules/people/routes.js:31 |  | session/bearer | /api/v1/people |  |  | people | backend/app.js:569 |
|  | tududi | PATCH | /api/people/:uid | /people/:uid | backend/modules/people/routes.js:35 |  | session/bearer | /api/v1/people/:uid |  |  | people | backend/app.js:569 |
|  | tududi | DELETE | /api/people/:uid | /people/:uid | backend/modules/people/routes.js:36 |  | session/bearer | /api/v1/people/:uid |  |  | people | backend/app.js:569 |
|  | tududi | POST | /api/upload/project-image | /upload/project-image | backend/modules/projects/routes.js:48 |  | session/bearer | /api/v1/upload/project-image |  |  | projects | backend/app.js:546 |
|  | tududi | GET | /api/projects | /projects | backend/modules/projects/routes.js:58 |  | session/bearer | /api/v1/projects |  |  | projects | backend/app.js:546 |
|  | tududi | PUT | /api/projects/order | /projects/order | backend/modules/projects/routes.js:61 |  | session/bearer | /api/v1/projects/order |  |  | projects | backend/app.js:546 |
|  | tududi | GET | /api/project/:uidSlug | /project/:uidSlug | backend/modules/projects/routes.js:65 |  | session/bearer | /api/v1/project/:uidSlug |  |  | projects | backend/app.js:546 |
|  | tududi | POST | /api/project | /project | backend/modules/projects/routes.js:77 |  | session/bearer | /api/v1/project |  |  | projects | backend/app.js:546 |
|  | tududi | PATCH | /api/project/:uid | /project/:uid | backend/modules/projects/routes.js:84 |  | session/bearer | /api/v1/project/:uid |  |  | projects | backend/app.js:546 |
|  | tududi | POST | /api/project/:uid/complete | /project/:uid/complete | backend/modules/projects/routes.js:96 |  | session/bearer | /api/v1/project/:uid/complete |  |  | projects | backend/app.js:546 |
|  | tududi | DELETE | /api/project/:uid | /project/:uid | backend/modules/projects/routes.js:108 |  | session/bearer | /api/v1/project/:uid |  |  | projects | backend/app.js:546 |
|  | tududi | GET | /api/push/config | /push/config | backend/modules/push/routes.js:8 |  | session/bearer | /api/v1/push/config |  |  | push | backend/app.js:576 |
|  | tududi | GET | /api/push/subscriptions | /push/subscriptions | backend/modules/push/routes.js:9 |  | session/bearer | /api/v1/push/subscriptions |  |  | push | backend/app.js:576 |
|  | tududi | POST | /api/push/subscriptions | /push/subscriptions | backend/modules/push/routes.js:10 |  | session/bearer | /api/v1/push/subscriptions |  |  | push | backend/app.js:576 |
|  | tududi | DELETE | /api/push/subscriptions | /push/subscriptions | backend/modules/push/routes.js:11 |  | session/bearer | /api/v1/push/subscriptions |  |  | push | backend/app.js:576 |
|  | tududi | GET | /api/quotes/random | /quotes/random | backend/modules/quotes/routes.js:7 |  | session/bearer | /api/v1/quotes/random |  |  | quotes | backend/app.js:560 |
|  | tududi | GET | /api/quotes | /quotes | backend/modules/quotes/routes.js:8 |  | session/bearer | /api/v1/quotes |  |  | quotes | backend/app.js:560 |
|  | tududi | GET | /api/reports/gtd | /reports/gtd | backend/modules/reports/routes.js:10 |  | session/bearer | /api/v1/reports/gtd |  |  | reports | backend/app.js:572 |
|  | tududi | GET | /api/search | /search | backend/modules/search/routes.js:7 |  | session/bearer | /api/v1/search |  |  | search | backend/app.js:563 |
|  | tududi | POST | /api/shares | /shares | backend/modules/shares/routes.js:7 |  | session/bearer | /api/v1/shares |  |  | shares | backend/app.js:548 |
|  | tududi | DELETE | /api/shares | /shares | backend/modules/shares/routes.js:8 |  | session/bearer | /api/v1/shares |  |  | shares | backend/app.js:548 |
|  | tududi | GET | /api/shares | /shares | backend/modules/shares/routes.js:9 |  | session/bearer | /api/v1/shares |  |  | shares | backend/app.js:548 |
|  | tududi | POST | /api/shares/leave | /shares/leave | backend/modules/shares/routes.js:10 |  | session/bearer | /api/v1/shares/leave |  |  | shares | backend/app.js:548 |
|  | tududi | GET | /api/shares/candidates | /shares/candidates | backend/modules/shares/routes.js:12 |  | session/bearer | /api/v1/shares/candidates |  |  | shares | backend/app.js:548 |
|  | tududi | GET | /api/shares/invitations | /shares/invitations | backend/modules/shares/routes.js:13 |  | session/bearer | /api/v1/shares/invitations |  |  | shares | backend/app.js:548 |
|  | tududi | POST | /api/shares/invitations/:id/accept | /shares/invitations/:id/accept | backend/modules/shares/routes.js:15 |  | session/bearer | /api/v1/shares/invitations/:id/accept |  |  | shares | backend/app.js:548 |
|  | tududi | POST | /api/shares/invitations/:id/decline | /shares/invitations/:id/decline | backend/modules/shares/routes.js:19 |  | session/bearer | /api/v1/shares/invitations/:id/decline |  |  | shares | backend/app.js:548 |
|  | tududi | GET | /api/export/tasks | /export/tasks | backend/modules/spreadsheets/routes.js:70 |  | session/bearer | /api/v1/export/tasks |  |  | spreadsheets | backend/app.js:579 |
|  | tududi | GET | /api/export/template | /export/template | backend/modules/spreadsheets/routes.js:80 |  | session/bearer | /api/v1/export/template |  |  | spreadsheets | backend/app.js:579 |
|  | tududi | GET | /api/imports | /imports | backend/modules/spreadsheets/routes.js:90 |  | session/bearer | /api/v1/imports |  |  | spreadsheets | backend/app.js:579 |
|  | tududi | POST | /api/imports | /imports | backend/modules/spreadsheets/routes.js:97 |  | session/bearer | /api/v1/imports |  |  | spreadsheets | backend/app.js:579 |
|  | tududi | GET | /api/imports/:uid | /imports/:uid | backend/modules/spreadsheets/routes.js:108 |  | session/bearer | /api/v1/imports/:uid |  |  | spreadsheets | backend/app.js:579 |
|  | tududi | POST | /api/imports/:uid/columns | /imports/:uid/columns | backend/modules/spreadsheets/routes.js:115 |  | session/bearer | /api/v1/imports/:uid/columns |  |  | spreadsheets | backend/app.js:579 |
|  | tududi | POST | /api/imports/:uid/preview | /imports/:uid/preview | backend/modules/spreadsheets/routes.js:128 |  | session/bearer | /api/v1/imports/:uid/preview |  |  | spreadsheets | backend/app.js:579 |
|  | tududi | POST | /api/imports/:uid/commit | /imports/:uid/commit | backend/modules/spreadsheets/routes.js:141 |  | session/bearer | /api/v1/imports/:uid/commit |  |  | spreadsheets | backend/app.js:579 |
|  | tududi | POST | /api/imports/:uid/undo | /imports/:uid/undo | backend/modules/spreadsheets/routes.js:154 |  | session/bearer | /api/v1/imports/:uid/undo |  |  | spreadsheets | backend/app.js:579 |
|  | tududi | DELETE | /api/imports/:uid | /imports/:uid | backend/modules/spreadsheets/routes.js:161 |  | session/bearer | /api/v1/imports/:uid |  |  | spreadsheets | backend/app.js:579 |
|  | tududi | GET | /api/tags | /tags | backend/modules/tags/routes.js:9 |  | session/bearer | /api/v1/tags |  |  | tags | backend/app.js:555 |
|  | tududi | GET | /api/tag | /tag | backend/modules/tags/routes.js:10 |  | session/bearer | /api/v1/tag |  |  | tags | backend/app.js:555 |
|  | tududi | POST | /api/tag | /tag | backend/modules/tags/routes.js:11 |  | session/bearer | /api/v1/tag |  |  | tags | backend/app.js:555 |
|  | tududi | PATCH | /api/tag/:identifier | /tag/:identifier | backend/modules/tags/routes.js:12 |  | session/bearer | /api/v1/tag/:identifier |  |  | tags | backend/app.js:555 |
|  | tududi | DELETE | /api/tag/:identifier | /tag/:identifier | backend/modules/tags/routes.js:13 |  | session/bearer | /api/v1/tag/:identifier |  |  | tags | backend/app.js:555 |
|  | tududi | POST | /api/upload/task-attachment | /upload/task-attachment | backend/modules/tasks/attachments.js:68 |  | session/bearer | /api/v1/upload/task-attachment |  |  | tasks | backend/app.js:543 |
|  | tududi | GET | /api/tasks/:taskUid/attachments | /tasks/:taskUid/attachments | backend/modules/tasks/attachments.js:176 |  | session/bearer | /api/v1/tasks/:taskUid/attachments |  |  | tasks | backend/app.js:543 |
|  | tududi | DELETE | /api/tasks/:taskUid/attachments/:attachmentUid | /tasks/:taskUid/attachments/:attachmentUid | backend/modules/tasks/attachments.js:224 |  | session/bearer | /api/v1/tasks/:taskUid/attachments/:attachmentUid |  |  | tasks | backend/app.js:543 |
|  | tududi | GET | /api/attachments/:attachmentUid/download | /attachments/:attachmentUid/download | backend/modules/tasks/attachments.js:278 |  | session/bearer | /api/v1/attachments/:attachmentUid/download |  |  | tasks | backend/app.js:543 |
|  | tududi | GET | /api/task/:uid/timeline | /task/:uid/timeline | backend/modules/tasks/events.js:18 |  | session/bearer | /api/v1/task/:uid/timeline |  |  | tasks | backend/app.js:543 |
|  | tududi | GET | /api/task/:uid/completion-time | /task/:uid/completion-time | backend/modules/tasks/events.js:54 |  | session/bearer | /api/v1/task/:uid/completion-time |  |  | tasks | backend/app.js:543 |
|  | tududi | GET | /api/user/productivity-metrics | /user/productivity-metrics | backend/modules/tasks/events.js:96 |  | session/bearer | /api/v1/user/productivity-metrics |  |  | tasks | backend/app.js:543 |
|  | tududi | GET | /api/user/activity-summary | /user/activity-summary | backend/modules/tasks/events.js:114 |  | session/bearer | /api/v1/user/activity-summary |  |  | tasks | backend/app.js:543 |
|  | tududi | GET | /api/tasks/completion-analytics | /tasks/completion-analytics | backend/modules/tasks/events.js:138 |  | session/bearer | /api/v1/tasks/completion-analytics |  |  | tasks | backend/app.js:543 |
|  | tududi | GET | /api/tasks/order | /tasks/order | backend/modules/tasks/order/routes.js:8 |  | session/bearer | /api/v1/tasks/order |  |  | tasks | backend/app.js:543 |
|  | tududi | PUT | /api/tasks/order | /tasks/order | backend/modules/tasks/order/routes.js:19 |  | session/bearer | /api/v1/tasks/order |  |  | tasks | backend/app.js:543 |
|  | tududi | GET | /api/task/:uid/relations | /task/:uid/relations | backend/modules/tasks/relations/routes.js:34 |  | session/bearer | /api/v1/task/:uid/relations |  |  | tasks | backend/app.js:543 |
|  | tududi | POST | /api/task/:uid/relations | /task/:uid/relations | backend/modules/tasks/relations/routes.js:50 |  | session/bearer | /api/v1/task/:uid/relations |  |  | tasks | backend/app.js:543 |
|  | tududi | DELETE | /api/task/:uid/relations/:relationUid | /task/:uid/relations/:relationUid | backend/modules/tasks/relations/routes.js:71 |  | session/bearer | /api/v1/task/:uid/relations/:relationUid |  |  | tasks | backend/app.js:543 |
|  | tududi | GET | /api/tasks | /tasks | backend/modules/tasks/routes.js:180 |  | session/bearer | /api/v1/tasks |  |  | tasks | backend/app.js:543 |
|  | tududi | GET | /api/tasks/metrics | /tasks/metrics | backend/modules/tasks/routes.js:395 |  | session/bearer | /api/v1/tasks/metrics |  |  | tasks | backend/app.js:543 |
|  | tududi | POST | /api/task | /task | backend/modules/tasks/routes.js:411 |  | session/bearer | /api/v1/task |  |  | tasks | backend/app.js:543 |
|  | tududi | GET | /api/task/:uid | /task/:uid | backend/modules/tasks/routes.js:593 |  | session/bearer | /api/v1/task/:uid |  |  | tasks | backend/app.js:543 |
|  | tududi | PATCH | /api/task/:uid | /task/:uid | backend/modules/tasks/routes.js:616 |  | session/bearer | /api/v1/task/:uid |  |  | tasks | backend/app.js:543 |
|  | tududi | DELETE | /api/task/:uid | /task/:uid | backend/modules/tasks/routes.js:939 |  | session/bearer | /api/v1/task/:uid |  |  | tasks | backend/app.js:543 |
|  | tududi | GET | /api/task/:uid/subtasks | /task/:uid/subtasks | backend/modules/tasks/routes.js:994 |  | session/bearer | /api/v1/task/:uid/subtasks |  |  | tasks | backend/app.js:543 |
|  | tududi | GET | /api/task/:uid/next-iterations | /task/:uid/next-iterations | backend/modules/tasks/routes.js:1026 |  | session/bearer | /api/v1/task/:uid/next-iterations |  |  | tasks | backend/app.js:543 |
|  | tududi | POST | /api/task/:uid/skip-occurrence | /task/:uid/skip-occurrence | backend/modules/tasks/routes.js:1061 |  | session/bearer | /api/v1/task/:uid/skip-occurrence |  |  | tasks | backend/app.js:543 |
|  | tududi | POST | /api/telegram/start-polling | /telegram/start-polling | backend/modules/telegram/routes.js:18 |  | session/bearer | /api/v1/telegram/start-polling |  |  | telegram | backend/app.js:559 |
|  | tududi | POST | /api/telegram/stop-polling | /telegram/stop-polling | backend/modules/telegram/routes.js:22 |  | session/bearer | /api/v1/telegram/stop-polling |  |  | telegram | backend/app.js:559 |
|  | tududi | GET | /api/telegram/polling-status | /telegram/polling-status | backend/modules/telegram/routes.js:23 |  | session/bearer | /api/v1/telegram/polling-status |  |  | telegram | backend/app.js:559 |
|  | tududi | POST | /api/telegram/setup | /telegram/setup | backend/modules/telegram/routes.js:25 |  | session/bearer | /api/v1/telegram/setup |  |  | telegram | backend/app.js:559 |
|  | tududi | POST | /api/telegram/send-welcome | /telegram/send-welcome | backend/modules/telegram/routes.js:29 |  | session/bearer | /api/v1/telegram/send-welcome |  |  | telegram | backend/app.js:559 |
|  | tududi | GET | /api/templates | /templates | backend/modules/templates/routes.js:34 |  | session/bearer | /api/v1/templates |  |  | templates | backend/app.js:571 |
|  | tududi | GET | /api/template/:uid | /template/:uid | backend/modules/templates/routes.js:50 |  | session/bearer | /api/v1/template/:uid |  |  | templates | backend/app.js:571 |
|  | tududi | POST | /api/template | /template | backend/modules/templates/routes.js:69 |  | session/bearer | /api/v1/template |  |  | templates | backend/app.js:571 |
|  | tududi | POST | /api/project/:uid/save-as-template | /project/:uid/save-as-template | backend/modules/templates/routes.js:85 |  | session/bearer | /api/v1/project/:uid/save-as-template |  |  | templates | backend/app.js:571 |
|  | tududi | POST | /api/template/:uid/clone | /template/:uid/clone | backend/modules/templates/routes.js:105 |  | session/bearer | /api/v1/template/:uid/clone |  |  | templates | backend/app.js:571 |
|  | tududi | PATCH | /api/template/:uid | /template/:uid | backend/modules/templates/routes.js:125 |  | session/bearer | /api/v1/template/:uid |  |  | templates | backend/app.js:571 |
|  | tududi | DELETE | /api/template/:uid | /template/:uid | backend/modules/templates/routes.js:145 |  | session/bearer | /api/v1/template/:uid |  |  | templates | backend/app.js:571 |
|  | tududi | GET | /api/marketplace/templates | /marketplace/templates | backend/modules/templates/routes.js:164 |  | session/bearer | /api/v1/marketplace/templates |  |  | templates | backend/app.js:571 |
|  | tududi | GET | /api/marketplace/templates/:uid | /marketplace/templates/:uid | backend/modules/templates/routes.js:181 |  | session/bearer | /api/v1/marketplace/templates/:uid |  |  | templates | backend/app.js:571 |
|  | tududi | POST | /api/marketplace/templates/:uid/install | /marketplace/templates/:uid/install | backend/modules/templates/routes.js:198 |  | session/bearer | /api/v1/marketplace/templates/:uid/install |  |  | templates | backend/app.js:571 |
|  | tududi | GET | /api/url/title | /url/title | backend/modules/url/routes.js:7 |  | session/bearer | /api/v1/url/title |  |  | url | backend/app.js:558 |
|  | tududi | POST | /api/url/extract-from-text | /url/extract-from-text | backend/modules/url/routes.js:8 |  | session/bearer | /api/v1/url/extract-from-text |  |  | url | backend/app.js:558 |
|  | tududi | GET | /api/users | /users | backend/modules/users/routes.js:53 |  | session/bearer | /api/v1/users |  |  | users | backend/app.js:556 |
|  | tududi | GET | /api/profile | /profile | backend/modules/users/routes.js:56 |  | session/bearer | /api/v1/profile |  |  | users | backend/app.js:556 |
|  | tududi | PATCH | /api/profile | /profile | backend/modules/users/routes.js:58 |  | session/bearer | /api/v1/profile |  |  | users | backend/app.js:556 |
|  | tududi | DELETE | /api/profile | /profile | backend/modules/users/routes.js:64 |  | session/bearer | /api/v1/profile |  |  | users | backend/app.js:556 |
|  | tududi | POST | /api/profile/avatar | /profile/avatar | backend/modules/users/routes.js:72 |  | session/bearer | /api/v1/profile/avatar |  |  | users | backend/app.js:556 |
|  | tududi | DELETE | /api/profile/avatar | /profile/avatar | backend/modules/users/routes.js:78 |  | session/bearer | /api/v1/profile/avatar |  |  | users | backend/app.js:556 |
|  | tududi | POST | /api/profile/change-password | /profile/change-password | backend/modules/users/routes.js:85 |  | session/bearer | /api/v1/profile/change-password |  |  | users | backend/app.js:556 |
|  | tududi | GET | /api/profile/api-keys | /profile/api-keys | backend/modules/users/routes.js:93 |  | session/bearer | /api/v1/profile/api-keys |  |  | users | backend/app.js:556 |
|  | tududi | POST | /api/profile/api-keys | /profile/api-keys | backend/modules/users/routes.js:102 |  | session/bearer | /api/v1/profile/api-keys |  |  | users | backend/app.js:556 |
|  | tududi | POST | /api/profile/api-keys/:id/revoke | /profile/api-keys/:id/revoke | backend/modules/users/routes.js:109 |  | session/bearer | /api/v1/profile/api-keys/:id/revoke |  |  | users | backend/app.js:556 |
|  | tududi | DELETE | /api/profile/api-keys/:id | /profile/api-keys/:id | backend/modules/users/routes.js:114 |  | session/bearer | /api/v1/profile/api-keys/:id |  |  | users | backend/app.js:556 |
|  | tududi | POST | /api/profile/task-summary/toggle | /profile/task-summary/toggle | backend/modules/users/routes.js:120 |  | session/bearer | /api/v1/profile/task-summary/toggle |  |  | users | backend/app.js:556 |
|  | tududi | POST | /api/profile/task-summary/frequency | /profile/task-summary/frequency | backend/modules/users/routes.js:122 |  | session/bearer | /api/v1/profile/task-summary/frequency |  |  | users | backend/app.js:556 |
|  | tududi | POST | /api/profile/task-summary/send-now | /profile/task-summary/send-now | backend/modules/users/routes.js:126 |  | session/bearer | /api/v1/profile/task-summary/send-now |  |  | users | backend/app.js:556 |
|  | tududi | GET | /api/profile/task-summary/status | /profile/task-summary/status | backend/modules/users/routes.js:130 |  | session/bearer | /api/v1/profile/task-summary/status |  |  | users | backend/app.js:556 |
|  | tududi | PUT | /api/profile/today-settings | /profile/today-settings | backend/modules/users/routes.js:135 |  | session/bearer | /api/v1/profile/today-settings |  |  | users | backend/app.js:556 |
|  | tududi | PUT | /api/profile/sidebar-settings | /profile/sidebar-settings | backend/modules/users/routes.js:136 |  | session/bearer | /api/v1/profile/sidebar-settings |  |  | users | backend/app.js:556 |
|  | tududi | PUT | /api/profile/ui-settings | /profile/ui-settings | backend/modules/users/routes.js:137 |  | session/bearer | /api/v1/profile/ui-settings |  |  | users | backend/app.js:556 |
|  | tududi | GET | /api/profile/ai-settings | /profile/ai-settings | backend/modules/users/routes.js:138 |  | session/bearer | /api/v1/profile/ai-settings |  |  | users | backend/app.js:556 |
|  | tududi | PUT | /api/profile/ai-settings | /profile/ai-settings | backend/modules/users/routes.js:139 |  | session/bearer | /api/v1/profile/ai-settings |  |  | users | backend/app.js:556 |
|  | tududi | GET | /api/views | /views | backend/modules/views/routes.js:7 |  | session/bearer | /api/v1/views |  |  | views | backend/app.js:564 |
|  | tududi | GET | /api/views/pinned | /views/pinned | backend/modules/views/routes.js:8 |  | session/bearer | /api/v1/views/pinned |  |  | views | backend/app.js:564 |
|  | tududi | GET | /api/views/:identifier | /views/:identifier | backend/modules/views/routes.js:9 |  | session/bearer | /api/v1/views/:identifier |  |  | views | backend/app.js:564 |
|  | tududi | POST | /api/views | /views | backend/modules/views/routes.js:10 |  | session/bearer | /api/v1/views |  |  | views | backend/app.js:564 |
|  | tududi | PATCH | /api/views/:identifier | /views/:identifier | backend/modules/views/routes.js:11 |  | session/bearer | /api/v1/views/:identifier |  |  | views | backend/app.js:564 |
|  | tududi | DELETE | /api/views/:identifier | /views/:identifier | backend/modules/views/routes.js:12 |  | session/bearer | /api/v1/views/:identifier |  |  | views | backend/app.js:564 |
|  | tududi | GET | /api/webhooks | /webhooks | backend/modules/webhooks/routes.js:13 |  | session/bearer | /api/v1/webhooks |  |  | webhooks | backend/app.js:578 |
|  | tududi | POST | /api/webhooks | /webhooks | backend/modules/webhooks/routes.js:15 |  | session/bearer | /api/v1/webhooks |  |  | webhooks | backend/app.js:578 |
|  | tududi | PATCH | /api/webhooks/:uid | /webhooks/:uid | backend/modules/webhooks/routes.js:20 |  | session/bearer | /api/v1/webhooks/:uid |  |  | webhooks | backend/app.js:578 |
|  | tududi | DELETE | /api/webhooks/:uid | /webhooks/:uid | backend/modules/webhooks/routes.js:21 |  | session/bearer | /api/v1/webhooks/:uid |  |  | webhooks | backend/app.js:578 |
|  | tududi | POST | /api/webhooks/:uid/secret | /webhooks/:uid/secret | backend/modules/webhooks/routes.js:23 |  | session/bearer | /api/v1/webhooks/:uid/secret |  |  | webhooks | backend/app.js:578 |
|  | tududi | GET | /api/webhooks/:uid/deliveries | /webhooks/:uid/deliveries | backend/modules/webhooks/routes.js:28 |  | session/bearer | /api/v1/webhooks/:uid/deliveries |  |  | webhooks | backend/app.js:578 |
|  | tududi | POST | /api/webhooks/:uid/test | /webhooks/:uid/test | backend/modules/webhooks/routes.js:30 |  | session/bearer | /api/v1/webhooks/:uid/test |  |  | webhooks | backend/app.js:578 |
|  | tududi | GET | / | landingPaths | backend/modules/landing/routes.js:433 |  | public |  | localized marketing homepage (/ and /:locale) |  | landing |  |
|  | tududi | GET | /cloud | cloudPaths | backend/modules/landing/routes.js:528 |  | public |  | localized Cloud pricing page (/cloud and /:locale/cloud) |  | landing |  |
|  | tududi | GET | /terms | doc.slug | backend/modules/landing/routes.js:543 |  | public |  | Terms of Service page |  | landing |  |
|  | tududi | GET | /privacy | doc.slug | backend/modules/landing/routes.js:543 |  | public |  | Privacy Policy page |  | landing |  |
|  | tududi | GET | /refunds | doc.slug | backend/modules/landing/routes.js:543 |  | public |  | Refund Policy page |  | landing |  |
|  | tududi | GET | /blog/* | '/blog' | backend/modules/landing/routes.js:708 |  | public |  | redirects marketing host /blog* to blog host |  | landing |  |
|  | tududi | GET | /landing-assets/* | '/landing-assets' | backend/modules/landing/routes.js:700 |  | public |  | static assets for marketing pages |  | landing |  |
|  | tududi | GET | /robots.txt | /robots.txt | backend/modules/blog/hostSwitch.js:239 |  | public |  | served on TUDUDI_BLOG_HOSTS |  | blog |  |
|  | tududi | GET | /sitemap.xml | /sitemap.xml | backend/modules/blog/hostSwitch.js:246 |  | public |  | served on TUDUDI_BLOG_HOSTS |  | blog |  |
|  | tududi | GET | /rss.xml | /rss.xml | backend/modules/blog/hostSwitch.js:252 |  | public |  | served on TUDUDI_BLOG_HOSTS |  | blog |  |
|  | tududi | GET | /api/inbox/:uid/attachments | router.get( | backend/services/entityAttachments.js:332 |  | session/bearer | /api/v1/inbox/:uid/attachments |  |  | inbox | backend/modules/inbox/attachmentRoutes.js:26 |
|  | tududi | POST | /api/inbox/:uid/attachments | router.post( | backend/services/entityAttachments.js:341 |  | session/bearer | /api/v1/inbox/:uid/attachments |  |  | inbox | backend/modules/inbox/attachmentRoutes.js:26 |
|  | tududi | GET | /api/inbox/:uid/attachments/:attachmentUid/download | /:attachmentUid/download | backend/services/entityAttachments.js:302 |  | session/bearer | /api/v1/inbox/:uid/attachments/:attachmentUid/download |  |  | inbox | backend/modules/inbox/attachmentRoutes.js:26 |
|  | tududi | PATCH | /api/inbox/:uid/attachments/:attachmentUid | router.patch( | backend/services/entityAttachments.js:372 |  | session/bearer | /api/v1/inbox/:uid/attachments/:attachmentUid |  |  | inbox | backend/modules/inbox/attachmentRoutes.js:26 |
|  | tududi | DELETE | /api/inbox/:uid/attachments/:attachmentUid | router.delete( | backend/services/entityAttachments.js:388 |  | session/bearer | /api/v1/inbox/:uid/attachments/:attachmentUid |  |  | inbox | backend/modules/inbox/attachmentRoutes.js:26 |
|  | tududi | GET | /api/project/:uid/attachments | router.get( | backend/services/entityAttachments.js:332 |  | session/bearer | /api/v1/project/:uid/attachments |  |  | projects | backend/modules/projects/attachmentRoutes.js:17 |
|  | tududi | POST | /api/project/:uid/attachments | router.post( | backend/services/entityAttachments.js:341 |  | session/bearer | /api/v1/project/:uid/attachments |  |  | projects | backend/modules/projects/attachmentRoutes.js:17 |
|  | tududi | GET | /api/project/:uid/attachments/:attachmentUid/download | /:attachmentUid/download | backend/services/entityAttachments.js:302 |  | session/bearer | /api/v1/project/:uid/attachments/:attachmentUid/download |  |  | projects | backend/modules/projects/attachmentRoutes.js:17 |
|  | tududi | PATCH | /api/project/:uid/attachments/:attachmentUid | router.patch( | backend/services/entityAttachments.js:372 |  | session/bearer | /api/v1/project/:uid/attachments/:attachmentUid |  |  | projects | backend/modules/projects/attachmentRoutes.js:17 |
|  | tududi | DELETE | /api/project/:uid/attachments/:attachmentUid | router.delete( | backend/services/entityAttachments.js:388 |  | session/bearer | /api/v1/project/:uid/attachments/:attachmentUid |  |  | projects | backend/modules/projects/attachmentRoutes.js:17 |
|  | tududi | GET | /api/note/:uid/attachments | router.get( | backend/services/entityAttachments.js:332 |  | session/bearer | /api/v1/note/:uid/attachments |  |  | notes | backend/modules/notes/attachmentRoutes.js:17 |
|  | tududi | POST | /api/note/:uid/attachments | router.post( | backend/services/entityAttachments.js:341 |  | session/bearer | /api/v1/note/:uid/attachments |  |  | notes | backend/modules/notes/attachmentRoutes.js:17 |
|  | tududi | GET | /api/note/:uid/attachments/:attachmentUid/download | /:attachmentUid/download | backend/services/entityAttachments.js:302 |  | session/bearer | /api/v1/note/:uid/attachments/:attachmentUid/download |  |  | notes | backend/modules/notes/attachmentRoutes.js:17 |
|  | tududi | PATCH | /api/note/:uid/attachments/:attachmentUid | router.patch( | backend/services/entityAttachments.js:372 |  | session/bearer | /api/v1/note/:uid/attachments/:attachmentUid |  |  | notes | backend/modules/notes/attachmentRoutes.js:17 |
|  | tududi | DELETE | /api/note/:uid/attachments/:attachmentUid | router.delete( | backend/services/entityAttachments.js:388 |  | session/bearer | /api/v1/note/:uid/attachments/:attachmentUid |  |  | notes | backend/modules/notes/attachmentRoutes.js:17 |

### page

| module | route | component | at | template | rendered_by |
| --- | --- | --- | --- | --- | --- |
| tududi | /sign-in-link | SignInLink | frontend/App.tsx:371 |  |  |
| tududi | /public/notes/:token | PublicNotePage | frontend/App.tsx:374 |  |  |
| tududi | /blog/* | BlogApp | frontend/App.tsx:386 |  |  |
| tududi | /subscription/new | SubscriptionRequired | frontend/App.tsx:398 |  |  |
| tududi | /demo | DemoEntry | frontend/App.tsx:402 |  |  |
| tududi | /reset-password | ResetPassword | frontend/App.tsx:415 |  |  |
| tududi | /today | TodayPage | frontend/App.tsx:443 |  |  |
| tududi | /welcome | Welcome | frontend/App.tsx:444 |  |  |
| tududi | /today/plan | PlanMyDay | frontend/App.tsx:460 |  |  |
| tududi | /task/:uid | TaskLinkRedirect | frontend/App.tsx:477 |  |  |
| tududi | /task/:uid/details | TaskDetails | frontend/App.tsx:481 |  |  |
| tududi | /upcoming | Tasks | frontend/App.tsx:485 |  |  |
| tududi | /tasks | Tasks | frontend/App.tsx:502 |  |  |
| tududi | /boards/eisenhower | EisenhowerMatrix | frontend/App.tsx:531 |  |  |
| tududi | /boards/kanban | KanbanBoard | frontend/App.tsx:535 |  |  |
| tududi | /insights/daily-brief | DailyBriefPage | frontend/App.tsx:539 |  |  |
| tududi | /insights/productivity | ProductivityPage | frontend/App.tsx:543 |  |  |
| tududi | /insights/reports | ReportsPage | frontend/App.tsx:547 |  |  |
| tududi | /inbox | InboxItems | frontend/App.tsx:551 |  |  |
| tududi | /habits | Habits | frontend/App.tsx:552 |  |  |
| tududi | /habit/:uid | HabitDetails | frontend/App.tsx:557 |  |  |
| tududi | /templates | Templates | frontend/App.tsx:561 |  |  |
| tududi | /projects | Projects | frontend/App.tsx:562 |  |  |
| tududi | /projects/completed | ProjectHistory | frontend/App.tsx:563 |  |  |
| tududi | /project/:uidSlug | ProjectDetails | frontend/App.tsx:567 |  |  |
| tududi | /areas | Areas | frontend/App.tsx:571 |  |  |
| tududi | /area/:uidSlug | AreaDetails | frontend/App.tsx:572 |  |  |
| tududi | /tags | Tags | frontend/App.tsx:576 |  |  |
| tududi | /tag/:uidSlug | TagDetails | frontend/App.tsx:577 |  |  |
| tududi | /goals | Goals | frontend/App.tsx:581 |  |  |
| tududi | /goal/:uidSlug | GoalDetails | frontend/App.tsx:586 |  |  |
| tududi | /views | Views | frontend/App.tsx:590 |  |  |
| tududi | /views/:uid | ViewDetail | frontend/App.tsx:591 |  |  |
| tududi | /notes | Notes | frontend/App.tsx:595 |  |  |
| tududi | /notes/:uid | Notes | frontend/App.tsx:596 |  |  |
| tududi | /note/:uidSlug | NoteRedirect | frontend/App.tsx:597 |  |  |
| tududi | /calendar | Calendar | frontend/App.tsx:601 |  |  |
| tududi | /profile | ProfileSettings | frontend/App.tsx:602 |  |  |
| tududi | /about | About | frontend/App.tsx:613 |  |  |
| tududi | /backup | BackupRestore | frontend/App.tsx:617 |  |  |
| tududi | /people | PeopleList | frontend/App.tsx:642 |  |  |
| tududi | /person/:uid | PersonDetails | frontend/App.tsx:643 |  |  |
| tududi | /everyone | EveryoneDashboard | frontend/App.tsx:647 |  |  |
| tududi | /groups/:uid | GroupPage | frontend/App.tsx:651 |  |  |
| tududi | /admin/billing | AdminBillingPage | frontend/App.tsx:655 |  |  |
| tududi | /admin | AdminDashboardPage | frontend/App.tsx:680 |  |  |
| tududi | /admin/ai-usage | AdminAiUsagePage | frontend/App.tsx:705 |  |  |
| tududi | /admin/feedback | AdminFeedbackPage | frontend/App.tsx:730 |  |  |
| tududi | /admin/waitlist | AdminWaitlistPage | frontend/App.tsx:755 |  |  |
| tududi | /admin/users | AdminUsersPage | frontend/App.tsx:780 |  |  |
| tududi | * | NotFound | frontend/App.tsx:809 |  |  |
| tududi | /login | Login | frontend/App.tsx:814 |  |  |
| tududi | /demo | DemoEntry | frontend/App.tsx:815 |  |  |
| tududi | /register | Register | frontend/App.tsx:816 |  |  |
| tududi | /forgot-password | ForgotPassword | frontend/App.tsx:817 |  |  |
| tududi | /reset-password | ResetPassword | frontend/App.tsx:821 |  |  |
| tududi | /auth/callback/:provider | OIDCCallback | frontend/App.tsx:825 |  |  |
| tududi | / (TUDUDI_BLOG_HOSTS) | BlogApp | frontend/index.tsx:122 |  |  |
| tududi | / (TUDUDI_LANDING_HOSTS) |  | backend/modules/landing/routes.js:433 | backend/modules/landing/views/landing.ejs |  |
| tududi | /cloud (TUDUDI_LANDING_HOSTS) |  | backend/modules/landing/routes.js:531 | backend/modules/landing/views/cloud.ejs |  |
| tududi | /terms, /privacy, /refunds (TUDUDI_LANDING_HOSTS) |  | backend/modules/landing/routes.js:552 | backend/modules/landing/views/legal.ejs |  |
| tududi | /contact (TUDUDI_LANDING_HOSTS) |  | backend/modules/landing/routes.js:585 | backend/modules/landing/views/contact.ejs |  |
| tududi | /* 404 (TUDUDI_LANDING_HOSTS) |  | backend/modules/landing/routes.js:728 | backend/modules/landing/views/not-found.ejs |  |
| tududi | /billing/pay |  | backend/modules/billing/payPage.js:13 |  | backend/modules/billing/payPage.js::payPage |

### email

| name | module | template | at | rendered_by |
| --- | --- | --- | --- | --- |
| comeBack | tududi | backend/emails/comeBack.js | backend/emails/comeBack.js:1 | backend/emails/index.js::renderEmail |
| contactMessage | tududi | backend/emails/contactMessage.js | backend/emails/contactMessage.js:1 | backend/emails/index.js::renderEmail |
| deletionWarning | tududi | backend/emails/deletionWarning.js | backend/emails/deletionWarning.js:1 | backend/emails/index.js::renderEmail |
| emptyAccount | tududi | backend/emails/emptyAccount.js | backend/emails/emptyAccount.js:1 | backend/emails/index.js::renderEmail |
| feedbackReceived | tududi | backend/emails/feedbackReceived.js | backend/emails/feedbackReceived.js:1 | backend/emails/index.js::renderEmail |
| memberInvite | tududi | backend/emails/memberInvite.js | backend/emails/memberInvite.js:1 | backend/emails/index.js::renderEmail |
| notification | tududi | backend/emails/notification.js | backend/emails/notification.js:1 | backend/emails/index.js::renderEmail |
| passwordReset | tududi | backend/emails/passwordReset.js | backend/emails/passwordReset.js:1 | backend/emails/index.js::renderEmail |
| securityNotice | tududi | backend/emails/securityNotice.js | backend/emails/securityNotice.js:1 | backend/emails/index.js::renderEmail |
| trialReminder | tududi | backend/emails/trialReminder.js | backend/emails/trialReminder.js:1 | backend/emails/index.js::renderEmail |
| verification | tududi | backend/emails/verification.js | backend/emails/verification.js:1 | backend/emails/index.js::renderEmail |

### mcp_tool

| name | module | at |
| --- | --- | --- |
| list_areas | tududi | backend/modules/mcp/tools/areaTools.js:7 |
| get_area | tududi | backend/modules/mcp/tools/areaTools.js:33 |
| create_area | tududi | backend/modules/mcp/tools/areaTools.js:68 |
| update_area | tududi | backend/modules/mcp/tools/areaTools.js:116 |
| delete_area | tududi | backend/modules/mcp/tools/areaTools.js:176 |
| list_task_comments | tududi | backend/modules/mcp/tools/commentTools.js:22 |
| add_task_comment | tududi | backend/modules/mcp/tools/commentTools.js:59 |
| list_goals | tududi | backend/modules/mcp/tools/goalTools.js:7 |
| get_goal | tududi | backend/modules/mcp/tools/goalTools.js:70 |
| create_goal | tududi | backend/modules/mcp/tools/goalTools.js:130 |
| update_goal | tududi | backend/modules/mcp/tools/goalTools.js:222 |
| delete_goal | tududi | backend/modules/mcp/tools/goalTools.js:321 |
| list_habits | tududi | backend/modules/mcp/tools/habitTools.js:86 |
| get_habit | tududi | backend/modules/mcp/tools/habitTools.js:107 |
| create_habit | tududi | backend/modules/mcp/tools/habitTools.js:124 |
| update_habit | tududi | backend/modules/mcp/tools/habitTools.js:145 |
| delete_habit | tududi | backend/modules/mcp/tools/habitTools.js:182 |
| log_habit_completion | tududi | backend/modules/mcp/tools/habitTools.js:198 |
| get_habit_completions | tududi | backend/modules/mcp/tools/habitTools.js:249 |
| delete_habit_completion | tududi | backend/modules/mcp/tools/habitTools.js:282 |
| get_habit_stats | tududi | backend/modules/mcp/tools/habitTools.js:306 |
| list_inbox | tududi | backend/modules/mcp/tools/inboxTools.js:14 |
| add_to_inbox | tududi | backend/modules/mcp/tools/inboxTools.js:85 |
| get_inbox_item | tududi | backend/modules/mcp/tools/inboxTools.js:137 |
| update_inbox_item | tududi | backend/modules/mcp/tools/inboxTools.js:168 |
| process_inbox_item | tududi | backend/modules/mcp/tools/inboxTools.js:214 |
| delete_inbox_item | tududi | backend/modules/mcp/tools/inboxTools.js:249 |
| search | tududi | backend/modules/mcp/tools/miscTools.js:12 |
| list_notes | tududi | backend/modules/mcp/tools/noteTools.js:8 |
| get_note | tududi | backend/modules/mcp/tools/noteTools.js:53 |
| create_note | tududi | backend/modules/mcp/tools/noteTools.js:90 |
| update_note | tududi | backend/modules/mcp/tools/noteTools.js:145 |
| delete_note | tududi | backend/modules/mcp/tools/noteTools.js:211 |
| list_people | tududi | backend/modules/mcp/tools/peopleTools.js:8 |
| get_person | tududi | backend/modules/mcp/tools/peopleTools.js:72 |
| create_person | tududi | backend/modules/mcp/tools/peopleTools.js:126 |
| update_person | tududi | backend/modules/mcp/tools/peopleTools.js:214 |
| delete_person | tududi | backend/modules/mcp/tools/peopleTools.js:319 |
| list_projects | tududi | backend/modules/mcp/tools/projectTools.js:124 |
| get_project | tududi | backend/modules/mcp/tools/projectTools.js:221 |
| create_project | tududi | backend/modules/mcp/tools/projectTools.js:285 |
| update_project | tududi | backend/modules/mcp/tools/projectTools.js:430 |
| delete_project | tududi | backend/modules/mcp/tools/projectTools.js:617 |
| list_tags | tududi | backend/modules/mcp/tools/tagTools.js:10 |
| get_tag | tududi | backend/modules/mcp/tools/tagTools.js:36 |
| create_tag | tududi | backend/modules/mcp/tools/tagTools.js:74 |
| update_tag | tududi | backend/modules/mcp/tools/tagTools.js:106 |
| delete_tag | tududi | backend/modules/mcp/tools/tagTools.js:144 |
| list_tasks | tududi | backend/modules/mcp/tools/taskTools.js:180 |
| get_task | tududi | backend/modules/mcp/tools/taskTools.js:325 |
| create_task | tududi | backend/modules/mcp/tools/taskTools.js:372 |
| update_task | tududi | backend/modules/mcp/tools/taskTools.js:714 |
| complete_task | tududi | backend/modules/mcp/tools/taskTools.js:996 |
| skip_task_occurrence | tududi | backend/modules/mcp/tools/taskTools.js:1101 |
| delete_task | tududi | backend/modules/mcp/tools/taskTools.js:1180 |
| add_subtask | tududi | backend/modules/mcp/tools/taskTools.js:1225 |
| create_task_relation | tududi | backend/modules/mcp/tools/taskTools.js:1350 |
| list_task_relations | tududi | backend/modules/mcp/tools/taskTools.js:1398 |
| remove_task_relation | tududi | backend/modules/mcp/tools/taskTools.js:1433 |
| get_task_metrics | tududi | backend/modules/mcp/tools/taskTools.js:1470 |
| list_views | tududi | backend/modules/mcp/tools/viewTools.js:11 |
| get_view | tududi | backend/modules/mcp/tools/viewTools.js:64 |
| create_view | tududi | backend/modules/mcp/tools/viewTools.js:117 |
| update_view | tududi | backend/modules/mcp/tools/viewTools.js:199 |
| delete_view | tududi | backend/modules/mcp/tools/viewTools.js:291 |

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| tududi | backend/app.js::startServer | backend/app.js:615 | Express HTTP server (backend/cmd/start.sh:37, package.json:29) |
| tududi | backend/modules/mcp/server.js::startMcpServer | backend/modules/mcp/server.js:19 | Standalone stdio MCP server (package.json:60) |
| tududi | frontend/index.tsx | frontend/index.tsx:116 | Webpack SPA entry point (webpack.config.js:34) |
| tududi | public/sw.js | public/sw.js:35 | PWA Service Worker registered by frontend/index.tsx:48 |
| tududi | scripts/docker-entrypoint.sh | scripts/docker-entrypoint.sh:69 | Docker container ENTRYPOINT (Dockerfile:143) |
| tududi | backend/cmd/start.sh | backend/cmd/start.sh:37 | Production & dev backend startup script |
| tududi | backend/cmd/start-dev.sh | backend/cmd/start-dev.sh:14 | Local backend development launcher (package.json:28) |
| tududi | scripts/start-all-dev.sh | scripts/start-all-dev.sh:40 | Full-stack local dev launcher (package.json:9) |
| tududi | scripts/pg-backup.sh | scripts/pg-backup.sh:31 | Host/cron PostgreSQL pg_dump backup script |
| tududi | scripts/create-version.sh | scripts/create-version.sh:1 | Interactive/CI semantic version release cutter |
| tududi | scripts/release-notes.sh | scripts/release-notes.sh:1 | GitHub Release notes generator |
| tududi | scripts/test-docker-build.sh | scripts/test-docker-build.sh:19 | Local Docker build smoke test (package.json:58) |
| tududi | scripts/version-plan.js | scripts/version-plan.js:1 | Computes next semantic version candidates |
| tududi | backend/scripts/db-prepare.js | backend/scripts/db-prepare.js:1 | Baselines empty PostgreSQL DB from Sequelize models (package.json:40) |
| tududi | backend/scripts/db-init.js | backend/scripts/db-init.js:13 | Destructive sequelize.sync({ force: true }) (package.json:39) |
| tududi | backend/scripts/db-migrate.js | backend/scripts/db-migrate.js:25 | Umzug migration runner (package.json:41) |
| tududi | backend/scripts/db-reset.js | backend/scripts/db-reset.js:11 | Drops and recreates all tables (package.json:42) |
| tududi | backend/scripts/db-status.js | backend/scripts/db-status.js:22 | Prints DB connectivity and table row counts (package.json:43) |
| tududi | backend/scripts/seed-dev-data.js | backend/scripts/seed-dev-data.js:12 | Seeds test@tududi.com dev data (package.json:44) |
| tududi | backend/scripts/reset-and-seed.js | backend/scripts/reset-and-seed.js:24 | Drops, syncs, seeds, and triggers notification checks (package.json:46) |
| tududi | backend/scripts/user-create.js | backend/scripts/user-create.js:19 | Creates or updates a user/admin from CLI or start.sh (package.json:47) |
| tududi | backend/scripts/with-db-lock.js | backend/scripts/with-db-lock.js:33 | Wraps schema commands in PostgreSQL advisory lock (backend/cmd/start.sh:12) |
| tududi | backend/scripts/migration-create.js | backend/scripts/migration-create.js:12 | Scaffolds a timestamped migration file (package.json:48) |
| tududi | backend/scripts/preview-emails.js | backend/scripts/preview-emails.js:1 | Renders sample email HTML previews to disk (package.json:45) |
| tududi | backend/scripts/landing-i18n-check.js | backend/scripts/landing-i18n-check.js:1 | Checks marketing locale key and placeholder parity |
| tududi | e2e/bin/run-e2e.sh | e2e/bin/run-e2e.sh:1 | Orchestrates E2E DB, backend, frontend, and Playwright (package.json:14) |
| tududi | e2e/bin/reset-e2e-db.js | e2e/bin/reset-e2e-db.js:14 | Drops/creates tududi_e2e PostgreSQL database |

### scheduled

| name | module | what | cron | at | symbol | every |
| --- | --- | --- | --- | --- | --- | --- |
| daily | tududi | Telegram daily task summaries | 0 7 * * * | backend/modules/tasks/taskScheduler.js:24 | backend/modules/tasks/taskScheduler.js::runJob |  |
| weekdays | tududi | Telegram weekday task summaries | 0 7 * * 1-5 | backend/modules/tasks/taskScheduler.js:25 | backend/modules/tasks/taskScheduler.js::runJob |  |
| weekly | tududi | Telegram weekly task summaries | 0 7 * * 1 | backend/modules/tasks/taskScheduler.js:26 | backend/modules/tasks/taskScheduler.js::runJob |  |
| 1h | tududi | Telegram hourly task summaries | 0 * * * * | backend/modules/tasks/taskScheduler.js:27 | backend/modules/tasks/taskScheduler.js::runJob |  |
| 2h | tududi | Telegram 2-hour task summaries | 0 */2 * * * | backend/modules/tasks/taskScheduler.js:28 | backend/modules/tasks/taskScheduler.js::runJob |  |
| 4h | tududi | Telegram 4-hour task summaries | 0 */4 * * * | backend/modules/tasks/taskScheduler.js:29 | backend/modules/tasks/taskScheduler.js::runJob |  |
| 8h | tududi | Telegram 8-hour task summaries | 0 */8 * * * | backend/modules/tasks/taskScheduler.js:30 | backend/modules/tasks/taskScheduler.js::runJob |  |
| 12h | tududi | Telegram 12-hour task summaries | 0 */12 * * * | backend/modules/tasks/taskScheduler.js:31 | backend/modules/tasks/taskScheduler.js::runJob |  |
| cleanup_tokens | tududi | Cleanup expired verification/reset tokens, rate limits, and site visits | 0 2 * * * | backend/modules/tasks/taskScheduler.js:32 | backend/modules/tasks/taskScheduler.js::runJob |  |
| deferred_tasks | tududi | Check and notify newly active deferred tasks | */5 * * * * | backend/modules/tasks/taskScheduler.js:33 | backend/modules/tasks/taskScheduler.js::runJob |  |
| due_tasks | tududi | Check and notify due tasks | */15 * * * * | backend/modules/tasks/taskScheduler.js:34 | backend/modules/tasks/taskScheduler.js::runJob |  |
| due_projects | tududi | Check and notify due projects | */15 * * * * | backend/modules/tasks/taskScheduler.js:35 | backend/modules/tasks/taskScheduler.js::runJob |  |
| task_reminders | tududi | Dispatch due task reminders | * * * * * | backend/modules/tasks/taskScheduler.js:36 | backend/modules/tasks/taskScheduler.js::runJob |  |
| habit_reminders | tududi | Dispatch due habit reminders | */5 * * * * | backend/modules/tasks/taskScheduler.js:37 | backend/modules/tasks/taskScheduler.js::runJob |  |
| account_lifecycle | tududi | Hosted trial reminders, deletion warnings, account erasure, and engagement emails | 0 3 * * * | backend/modules/tasks/taskScheduler.js:38 | backend/modules/tasks/taskScheduler.js::runJob |  |
| webhook_deliveries | tududi | Process pending and retried outbound webhooks | * * * * * | backend/modules/tasks/taskScheduler.js:39 | backend/modules/tasks/taskScheduler.js::runJob |  |
| webhook_summaries | tududi | Send scheduled outbound webhook summaries | */5 * * * * | backend/modules/tasks/taskScheduler.js:40 | backend/modules/tasks/taskScheduler.js::runJob |  |
| caldav_sync | tududi | Bidirectional CalDAV sync for all due remote calendars | */CALDAV_DEFAULT_SYNC_INTERVAL * * * * (default */15) | backend/modules/caldav/services/sync-scheduler.js:29 | backend/modules/caldav/services/sync-scheduler.js::SyncScheduler.syncAllDueCalendars |  |
| telegram_polling | tududi | Leader-elected Telegram getUpdates polling loop |  | backend/modules/telegram/telegramPoller.js:615 | backend/modules/telegram/telegramPoller.js::startPolling | pollerState.pollInterval |
| demo_reset | tududi | Periodic reset and re-seed of public demo sandbox account |  | backend/app.js:640 | backend/modules/demo/service.js::resetDemo | TUDUDI_DEMO_RESET_MINUTES (default 60 min) |
| browser_notifications_poll | tududi | Polls unread notifications count in browser navbar |  | frontend/components/Notifications/NotificationsDropdown.tsx:105 |  | 30000 ms |
| browser_telegram_status_poll | tududi | Polls Telegram polling status in React context |  | frontend/contexts/TelegramStatusContext.tsx:89 |  | 30000 ms |

### event

| module | what | at |
| --- | --- | --- |
| tududi | User.afterCreate: auto-create linked self-person | backend/models/index.js:514 |
| tududi | User.afterUpdate: sync user name/surname/email to self-person | backend/models/index.js:552 |
| tududi | Person.afterUpdate: sync self-person name back to linked user | backend/models/index.js:583 |
| tududi | User.afterCreate: seed system tags for new user | backend/models/index.js:611 |
| tududi | Task.afterCreate: emit task.created webhook event | backend/modules/webhooks/taskEvents.js:147 |
| tududi | Task.afterUpdate: emit task.updated or task.completed webhook event | backend/modules/webhooks/taskEvents.js:148 |
| tududi | Task.afterDestroy: emit task.deleted webhook event | backend/modules/webhooks/taskEvents.js:149 |
| tududi | Service Worker install | public/sw.js:35 |
| tududi | Service Worker activate | public/sw.js:48 |
| tududi | Service Worker message (SKIP_WAITING, SESSION_UPDATE, CLEAR_CACHE) | public/sw.js:63 |
| tududi | Service Worker fetch interception (cache-first static, network-first GET API, offline mutation queue) | public/sw.js:98 |
| tududi | Service Worker Background Sync (tududi-sync) | public/sw.js:278 |
| tududi | Service Worker Web Push event | public/sw.js:353 |
| tududi | Service Worker notificationclick | public/sw.js:375 |
| tududi | Service Worker pushsubscriptionchange | public/sw.js:409 |
| tududi | Process graceful shutdown on SIGTERM/SIGINT | backend/app.js:711 |
| tududi | Browser window custom event userLoggedIn | frontend/App.tsx:232 |
| tududi | Browser window custom event collaboratorsChanged | frontend/App.tsx:247 |

### hook

| module | what | at |
| --- | --- | --- |
| tududi | Backslash path rejection guard | backend/app.js:43 |
| tududi | Helmet CSP & HSTS security headers | backend/app.js:52 |
| tududi | Response compression (excluding CalDAV) | backend/app.js:106 |
| tududi | pino-http structured request logging | backend/app.js:124 |
| tududi | CORS policy | backend/app.js:148 |
| tududi | express-session PostgreSQL store middleware | backend/app.js:257 |
| tududi | lusca CSRF middleware for session-authenticated state-changing requests | backend/app.js:270 |
| tududi | Anonymous page visit tracking middleware | backend/app.js:284 |
| tududi | Marketing landing hostSwitch and appHostRobots | backend/app.js:291 |
| tududi | Blog hostSwitch SSR shell wrapper | backend/app.js:301 |
| tududi | API rate limiters (bearerFailure, api, signInPage, authenticatedApi) | backend/app.js:514 |
| tududi | requireAuth (session, tt_* API key, OIDC JWT) | backend/app.js:538 |
| tududi | requireSubscription hosted entitlement gate | backend/app.js:542 |
| tududi | Global Express errorHandler | backend/app.js:612 |

### workflow

| name | module | at | triggers |
| --- | --- | --- | --- |
| CI | tududi | .github/workflows/ci.yml:1 | pull_request:main, push:main |
| Publish Docker image | tududi | .github/workflows/docker-publish.yml:1 | push:tags/v*, workflow_call, workflow_dispatch |
| Release | tududi | .github/workflows/release.yml:1 | workflow_dispatch |

### test

| module | at | runner | scope |
| --- | --- | --- | --- |
| tududi | e2e/tests/caldav-client.spec.ts:1 | playwright | ui |
| tududi | e2e/tests/calendar-toolbar.spec.ts:1 | playwright | ui |
| tududi | e2e/tests/inbox-task-project.spec.ts:1 | playwright | ui |
| tududi | e2e/tests/inbox.spec.ts:1 | playwright | ui |
| tududi | e2e/tests/notes-editor.spec.ts:1 | playwright | ui |
| tududi | e2e/tests/plan-my-day.spec.ts:1 | playwright | ui |
| tududi | e2e/tests/registration.spec.ts:1 | playwright | ui |
| tududi | e2e/tests/share-target.spec.ts:1 | playwright | ui |
| tududi | backend/tests/unit/attachment-filename-decoding.test.js:1 | jest | unit |
| tududi | backend/tests/unit/config/config.test.js:1 | jest | unit |
| tududi | backend/tests/unit/config/database-settings.test.js:1 | jest | unit |
| tududi | backend/tests/unit/config/hostedConfig.test.js:1 | jest | unit |
| tududi | backend/tests/unit/emails/emails.test.js:1 | jest | unit |
| tududi | backend/tests/integration/account-erasure-created-by.test.js:1 | jest | integration |
| tududi | backend/tests/integration/account-erasure.test.js:1 | jest | integration |
| tududi | backend/tests/integration/admin-ai-usage.test.js:1 | jest | integration |
| tududi | backend/tests/integration/admin-dashboard.test.js:1 | jest | integration |
| tududi | backend/tests/integration/admin-oidc-config.test.js:1 | jest | integration |
| tududi | frontend/__tests__/Layout.test.tsx:1 | jest | unit |
| tududi | frontend/__tests__/Notes.alwaysEditable.test.tsx:1 | jest | unit |
| tududi | frontend/__tests__/Notes.directLink.test.tsx:1 | jest | unit |
| tududi | frontend/__tests__/Notes.newNote.test.tsx:1 | jest | unit |
| tududi | frontend/__tests__/Notes.staleCache.test.tsx:1 | jest | unit |

## 10. Routes and their callers

| module | method | path | caller | handler |
| --- | --- | --- | --- | --- |
| tududi | GET | /api/current_user | frontend/App.tsx:114 | backend/modules/auth/routes.js:42 |
| tududi | GET | /api/profile | frontend/Layout.tsx:87 | backend/modules/users/routes.js:56 |
| tududi | GET | /api/version | frontend/components/About.tsx:25 | backend/modules/auth/routes.js:18 |
| tududi | GET | /api/admin/overview | frontend/components/Admin/AdminDashboardPage.tsx:77 | backend/modules/admin/routes.js:17 |
| tududi | GET | /api/admin/overview/users | frontend/components/Admin/AdminUserStatusTable.tsx:89 | backend/modules/admin/routes.js:18 |
| tududi | GET | /api/admin/users | frontend/components/Admin/AdminUsersPage.tsx:78 | backend/modules/admin/routes.js:29 |
| tududi | POST | /api/admin/users | frontend/components/Admin/AdminUsersPage.tsx:111 | backend/modules/admin/routes.js:30 |
| tududi | PUT | /api/admin/users/:id | frontend/components/Admin/AdminUsersPage.tsx:158 | backend/modules/admin/routes.js:31 |
| tududi | POST | /api/admin/users/:id/mfa/reset | frontend/components/Admin/AdminUsersPage.tsx:191 | backend/modules/admin/routes.js:33 |
| tududi | DELETE | /api/admin/users/:id | frontend/components/Admin/AdminUsersPage.tsx:205 | backend/modules/admin/routes.js:32 |
| tududi | POST | /api/forgot-password | frontend/components/Auth/ForgotPassword.tsx:38 | backend/modules/auth/routes.js:45 |
| tududi | POST | /api/login/mfa | frontend/components/Auth/MfaCodeForm.tsx:24 | backend/modules/mfa/routes.js:12 |
| tududi | POST | /api/reset-password | frontend/components/Auth/ResetPassword.tsx:40 | backend/modules/auth/routes.js:51 |
| tududi | GET | /api/version | frontend/components/Backup/BackupRestore.tsx:73 | backend/modules/auth/routes.js:18 |
| tududi | GET | /api/logout | frontend/components/Billing/SubscriptionRequired.tsx:95 | backend/modules/auth/routes.js:65 |
| tududi | GET | /api/tasks | frontend/components/Calendar.tsx:199 | backend/modules/tasks/routes.js:180 |
| tududi | GET | /api/projects | frontend/components/Calendar.tsx:263 | backend/modules/projects/routes.js:58 |
| tududi | POST | /api/demo/login | frontend/components/DemoEntry.tsx:15 | backend/modules/demo/routes.js:21 |
| tududi | GET | /api/tasks | frontend/components/Eisenhower/EisenhowerMatrix.tsx:52 | backend/modules/tasks/routes.js:180 |
| tududi | PATCH | /api/task/:uid | frontend/components/Eisenhower/EisenhowerMatrix.tsx:92 | backend/modules/tasks/routes.js:616 |
| tududi | DELETE | /api/task/:uid | frontend/components/Eisenhower/EisenhowerMatrix.tsx:119 | backend/modules/tasks/routes.js:939 |
| tududi | GET | /api/tasks | frontend/components/Insights/BurndownChart.tsx:29 | backend/modules/tasks/routes.js:180 |
| tududi | GET | /api/tasks/metrics | frontend/components/Insights/ReportsOverview.tsx:147 | backend/modules/tasks/routes.js:395 |
| tududi | GET | /api/reports/gtd | frontend/components/Insights/ReportsPage.tsx:284 | backend/modules/reports/routes.js:10 |
| tududi | GET | /api/tasks | frontend/components/Kanban/KanbanBoard.tsx:152 | backend/modules/tasks/routes.js:180 |
| tududi | PATCH | /api/task/:uid | frontend/components/Kanban/KanbanBoard.tsx:205 | backend/modules/tasks/routes.js:616 |
| tududi | DELETE | /api/task/:uid | frontend/components/Kanban/KanbanBoard.tsx:238 | backend/modules/tasks/routes.js:939 |
| tududi | GET | /api/current_user | frontend/components/Login.tsx:90 | backend/modules/auth/routes.js:42 |
| tududi | GET | /api/registration-status | frontend/components/Login.tsx:103 | backend/modules/auth/routes.js:20 |
| tududi | GET | /api/oidc/providers | frontend/components/Login.tsx:123 | backend/modules/oidc/routes.js:10 |
| tududi | GET | /api/password-auth-status | frontend/components/Login.tsx:142 | backend/modules/auth/routes.js:22 |
| tududi | POST | /api/resend-verification | frontend/components/Login.tsx:166 | backend/modules/auth/routes.js:36 |
| tududi | POST | /api/login | frontend/components/Login.tsx:211 | backend/modules/auth/routes.js:43 |
| tududi | GET | /api/logout | frontend/components/Navbar.tsx:178 | backend/modules/auth/routes.js:65 |
| tududi | GET | /api/note/:uidSlug | frontend/components/Note/NoteSidePanel.tsx:68 | backend/modules/notes/routes.js:17 |
| tududi | GET | /api/notifications/unread-count | frontend/components/Notifications/NotificationsDropdown.tsx:69 | backend/modules/notifications/routes.js:9 |
| tududi | GET | /api/notifications | frontend/components/Notifications/NotificationsDropdown.tsx:87 | backend/modules/notifications/routes.js:7 |
| tududi | POST | /api/notifications/:uid/read | frontend/components/Notifications/NotificationsDropdown.tsx:122 | backend/modules/notifications/routes.js:12 |
| tududi | POST | /api/notifications/mark-all-read | frontend/components/Notifications/NotificationsDropdown.tsx:155 | backend/modules/notifications/routes.js:15 |
| tududi | DELETE | /api/notifications/:uid | frontend/components/Notifications/NotificationsDropdown.tsx:177 | backend/modules/notifications/routes.js:18 |
| tududi | GET | /api/profile | frontend/components/Profile/ProfileSettings.tsx:533 | backend/modules/users/routes.js:56 |
| tududi | GET | /api/telegram/polling-status | frontend/components/Profile/ProfileSettings.tsx:633 | backend/modules/telegram/routes.js:23 |
| tududi | POST | /api/telegram/setup | frontend/components/Profile/ProfileSettings.tsx:663 | backend/modules/telegram/routes.js:25 |
| tududi | GET | /api/telegram/polling-status | frontend/components/Profile/ProfileSettings.tsx:689 | backend/modules/telegram/routes.js:23 |
| tududi | POST | /api/telegram/setup | frontend/components/Profile/ProfileSettings.tsx:774 | backend/modules/telegram/routes.js:25 |
| tududi | POST | /api/telegram/send-welcome | frontend/components/Profile/ProfileSettings.tsx:823 | backend/modules/telegram/routes.js:29 |
| tududi | POST | /api/telegram/start-polling | frontend/components/Profile/ProfileSettings.tsx:854 | backend/modules/telegram/routes.js:18 |
| tududi | POST | /api/telegram/stop-polling | frontend/components/Profile/ProfileSettings.tsx:887 | backend/modules/telegram/routes.js:22 |
| tududi | POST | /api/profile/task-summary/send-now | frontend/components/Profile/ProfileSettings.tsx:923 | backend/modules/users/routes.js:126 |
| tududi | POST | /api/profile/avatar | frontend/components/Profile/ProfileSettings.tsx:1003 | backend/modules/users/routes.js:72 |
| tududi | DELETE | /api/profile/avatar | frontend/components/Profile/ProfileSettings.tsx:1022 | backend/modules/users/routes.js:78 |
| tududi | PATCH | /api/profile | frontend/components/Profile/ProfileSettings.tsx:1067 | backend/modules/users/routes.js:58 |
| tududi | PUT | /api/profile/ui-settings | frontend/components/Profile/ProfileSettings.tsx:1089 | backend/modules/users/routes.js:137 |
| tududi | PUT | /api/profile/sidebar-settings | frontend/components/Profile/ProfileSettings.tsx:1113 | backend/modules/users/routes.js:136 |
| tududi | PUT | /api/profile/ai-settings | frontend/components/Profile/ProfileSettings.tsx:1177 | backend/modules/users/routes.js:139 |
| tududi | GET | /api/mcp/config | frontend/components/Profile/tabs/McpTab.tsx:46 | backend/modules/mcp/routes.js:14 |
| tududi | GET | /api/mcp/tools | frontend/components/Profile/tabs/McpTab.tsx:64 | backend/modules/mcp/routes.js:17 |
| tududi | GET | /api/profile | frontend/components/Profile/tabs/NotificationsTab.tsx:213 | backend/modules/users/routes.js:56 |
| tududi | POST | /api/test-notifications/trigger | frontend/components/Profile/tabs/NotificationsTab.tsx:259 | backend/modules/notifications/routes.js:20 |
| tududi | POST | /api/upload/project-image | frontend/components/Project/BannerEditModal.tsx:109 | backend/modules/projects/routes.js:48 |
| tududi | PATCH | /api/task/:uid | frontend/components/Project/ProjectDetails.tsx:276 | backend/modules/tasks/routes.js:616 |
| tududi | GET | /api/registration-status | frontend/components/PublicNote/PublicNotePage.tsx:51 | backend/modules/auth/routes.js:20 |
| tududi | GET | /api/oidc/providers | frontend/components/Register.tsx:31 | backend/modules/oidc/routes.js:10 |
| tududi | GET | /api/password-auth-status | frontend/components/Register.tsx:54 | backend/modules/auth/routes.js:22 |
| tududi | GET | /api/registration-status | frontend/components/Register.tsx:57 | backend/modules/auth/routes.js:20 |
| tududi | POST | /api/register | frontend/components/Register.tsx:109 | backend/modules/auth/routes.js:28 |
| tududi | GET | /api/version | frontend/components/Sidebar/SidebarFooter.tsx:108 | backend/modules/auth/routes.js:18 |
| tududi | GET | /api/profile | frontend/components/Sidebar/SidebarViews.tsx:143 | backend/modules/users/routes.js:56 |
| tududi | GET | /api/views/pinned | frontend/components/Sidebar/SidebarViews.tsx:170 | backend/modules/views/routes.js:8 |
| tududi | PATCH | /api/views/:identifier | frontend/components/Sidebar/SidebarViews.tsx:185 | backend/modules/views/routes.js:11 |
| tududi | PUT | /api/profile/sidebar-settings | frontend/components/Sidebar/SidebarViews.tsx:220 | backend/modules/users/routes.js:136 |
| tududi | PATCH | /api/task/:uid | frontend/components/Tag/TagDetails.tsx:301 | backend/modules/tasks/routes.js:616 |
| tududi | DELETE | /api/task/:uid | frontend/components/Tag/TagDetails.tsx:327 | backend/modules/tasks/routes.js:939 |
| tududi | GET | /api/task/:uid | frontend/components/Task/TaskRow/index.tsx:427 | backend/modules/tasks/routes.js:593 |
| tududi | PATCH | /api/task/:uid | frontend/components/Tasks.tsx:418 | backend/modules/tasks/routes.js:616 |
| tududi | DELETE | /api/task/:uid | frontend/components/Tasks.tsx:490 | backend/modules/tasks/routes.js:939 |
| tududi | GET | /api/tags | frontend/components/UniversalSearch/SearchMenu.tsx:136 | backend/modules/tags/routes.js:9 |
| tududi | POST | /api/views | frontend/components/UniversalSearch/SearchMenu.tsx:198 | backend/modules/views/routes.js:10 |
| tududi | GET | /api/views/:identifier | frontend/components/ViewDetail.tsx:431 | backend/modules/views/routes.js:9 |
| tududi | PATCH | /api/task/:uid | frontend/components/ViewDetail.tsx:522 | backend/modules/tasks/routes.js:616 |
| tududi | DELETE | /api/task/:uid | frontend/components/ViewDetail.tsx:548 | backend/modules/tasks/routes.js:939 |
| tududi | PATCH | /api/views/:identifier | frontend/components/ViewDetail.tsx:620 | backend/modules/views/routes.js:11 |
| tududi | PATCH | /api/views/:identifier | frontend/components/ViewDetail.tsx:651 | backend/modules/views/routes.js:11 |
| tududi | DELETE | /api/views/:identifier | frontend/components/ViewDetail.tsx:676 | backend/modules/views/routes.js:12 |
| tududi | GET | /api/views | frontend/components/Views.tsx:27 | backend/modules/views/routes.js:7 |
| tududi | DELETE | /api/views/:identifier | frontend/components/Views.tsx:51 | backend/modules/views/routes.js:12 |
| tududi | PATCH | /api/views/:identifier | frontend/components/Views.tsx:72 | backend/modules/views/routes.js:11 |
| tududi | GET | /api/profile | frontend/contexts/TelegramStatusContext.tsx:36 | backend/modules/users/routes.js:56 |
| tududi | GET | /api/telegram/polling-status | frontend/contexts/TelegramStatusContext.tsx:52 | backend/modules/telegram/routes.js:23 |
| tududi | GET | /api/admin/ai-usage | frontend/utils/adminAiUsageService.ts:26 | backend/modules/admin-ai-usage/routes.js:17 |
| tududi | GET | /api/admin/billing | frontend/utils/adminBillingService.ts:57 | backend/modules/billing/routes.js:25 |
| tududi | PUT | /api/admin/billing/:userId/override | frontend/utils/adminBillingService.ts:70 | backend/modules/billing/routes.js:27 |
| tududi | DELETE | /api/admin/billing/:userId/override | frontend/utils/adminBillingService.ts:86 | backend/modules/billing/routes.js:28 |
| tududi | POST | /api/admin/billing/:userId/sync | frontend/utils/adminBillingService.ts:100 | backend/modules/billing/routes.js:29 |
| tududi | GET | /api/admin/users/:id/emails | frontend/utils/adminEmailsService.ts:53 | backend/modules/admin/routes.js:19 |
| tududi | GET | /api/admin/users/:id/emails/:key/preview | frontend/utils/adminEmailsService.ts:66 | backend/modules/admin/routes.js:21 |
| tududi | POST | /api/admin/users/:id/emails/:key/send | frontend/utils/adminEmailsService.ts:78 | backend/modules/admin/routes.js:24 |
| tududi | GET | /api/admin/oidc-config | frontend/utils/adminOidcConfigService.ts:37 | backend/modules/admin/routes.js:35 |
| tududi | PUT | /api/admin/oidc-config | frontend/utils/adminOidcConfigService.ts:49 | backend/modules/admin/routes.js:36 |
| tududi | GET | /api/admin/waitlist | frontend/utils/adminWaitlistService.ts:32 | backend/modules/admin/routes.js:25 |
| tududi | GET | /api/admin/waitlist/export | frontend/utils/adminWaitlistService.ts:43 | backend/modules/admin/routes.js:26 |
| tududi | DELETE | /api/admin/waitlist/:id | frontend/utils/adminWaitlistService.ts:59 | backend/modules/admin/routes.js:27 |
| tududi | GET | /api/ai-assistant/config | frontend/utils/aiAssistantService.ts:13 | backend/modules/ai-assistant/routes.js:8 |
| tududi | GET | /api/profile/ai-settings | frontend/utils/aiAssistantService.ts:37 | backend/modules/users/routes.js:138 |
| tududi | PUT | /api/profile/ai-settings | frontend/utils/aiAssistantService.ts:48 | backend/modules/users/routes.js:139 |
| tududi | GET | /api/ai-assistant/daily-brief | frontend/utils/aiAssistantService.ts:84 | backend/modules/ai-assistant/routes.js:9 |
| tududi | POST | /api/ai-assistant/daily-brief | frontend/utils/aiAssistantService.ts:94 | backend/modules/ai-assistant/routes.js:11 |
| tududi | POST | /api/ai-assistant/task-insights | frontend/utils/aiAssistantService.ts:137 | backend/modules/ai-assistant/routes.js:24 |
| tududi | GET | /api/ai-assistant/task-insights/:taskUid | frontend/utils/aiAssistantService.ts:151 | backend/modules/ai-assistant/routes.js:16 |
| tududi | PATCH | /api/ai-assistant/task-insights/:taskUid/dismissed | frontend/utils/aiAssistantService.ts:163 | backend/modules/ai-assistant/routes.js:20 |
| tududi | POST | /api/ai-assistant/project-insights | frontend/utils/aiAssistantService.ts:199 | backend/modules/ai-assistant/routes.js:37 |
| tududi | GET | /api/ai-assistant/project-insights/:projectUid | frontend/utils/aiAssistantService.ts:213 | backend/modules/ai-assistant/routes.js:29 |
| tududi | PATCH | /api/ai-assistant/project-insights/:projectUid/dismissed | frontend/utils/aiAssistantService.ts:226 | backend/modules/ai-assistant/routes.js:33 |
| tududi | GET | /api/profile/api-keys | frontend/utils/apiKeysService.ts:26 | backend/modules/users/routes.js:93 |
| tududi | POST | /api/profile/api-keys | frontend/utils/apiKeysService.ts:36 | backend/modules/users/routes.js:102 |
| tududi | POST | /api/profile/api-keys/:id/revoke | frontend/utils/apiKeysService.ts:49 | backend/modules/users/routes.js:109 |
| tududi | DELETE | /api/profile/api-keys/:id | frontend/utils/apiKeysService.ts:60 | backend/modules/users/routes.js:114 |
| tududi | GET | /api/apprise/config | frontend/utils/appriseService.ts:26 | backend/modules/apprise/routes.js:8 |
| tududi | PUT | /api/apprise/config | frontend/utils/appriseService.ts:40 | backend/modules/apprise/routes.js:9 |
| tududi | DELETE | /api/apprise/config | frontend/utils/appriseService.ts:58 | backend/modules/apprise/routes.js:10 |
| tududi | PUT | /api/areas/order | frontend/utils/areasService.ts:8 | backend/modules/areas/routes.js:15 |
| tududi | GET | /api/areas | frontend/utils/areasService.ts:22 | backend/modules/areas/routes.js:16 |
| tududi | POST | /api/areas | frontend/utils/areasService.ts:33 | backend/modules/areas/routes.js:19 |
| tududi | PATCH | /api/areas/:uid | frontend/utils/areasService.ts:48 | backend/modules/areas/routes.js:23 |
| tududi | DELETE | /api/areas/:uid | frontend/utils/areasService.ts:60 | backend/modules/areas/routes.js:24 |
| tududi | POST | /api/upload/task-attachment | frontend/utils/attachmentsService.ts:28 | backend/modules/tasks/attachments.js:68 |
| tududi | GET | /api/tasks/:taskUid/attachments | frontend/utils/attachmentsService.ts:49 | backend/modules/tasks/attachments.js:176 |
| tududi | DELETE | /api/tasks/:taskUid/attachments/:attachmentUid | frontend/utils/attachmentsService.ts:70 | backend/modules/tasks/attachments.js:224 |
| tududi | GET | /api/attachments/:attachmentUid/download | frontend/utils/attachmentsService.ts:90 | backend/modules/tasks/attachments.js:278 |
| tududi | POST | /api/backup/export | frontend/utils/backupService.ts:94 | backend/modules/backup/routes.js:34 |
| tududi | GET | /api/backup/list | frontend/utils/backupService.ts:112 | backend/modules/backup/routes.js:47 |
| tududi | GET | /api/backup/:uid/download | frontend/utils/backupService.ts:129 | backend/modules/backup/routes.js:48 |
| tududi | POST | /api/backup/:uid/restore | frontend/utils/backupService.ts:175 | backend/modules/backup/routes.js:50 |
| tududi | DELETE | /api/backup/:uid | frontend/utils/backupService.ts:190 | backend/modules/backup/routes.js:54 |
| tududi | POST | /api/backup/import | frontend/utils/backupService.ts:213 | backend/modules/backup/routes.js:36 |
| tududi | POST | /api/backup/validate | frontend/utils/backupService.ts:233 | backend/modules/backup/routes.js:42 |
| tududi | GET | /api/billing | frontend/utils/billingService.ts:7 | backend/modules/billing/routes.js:18 |
| tududi | GET | /api/billing/plans | frontend/utils/billingService.ts:33 | backend/modules/billing/routes.js:19 |
| tududi | POST | /api/billing/checkout | frontend/utils/billingService.ts:47 | backend/modules/billing/routes.js:20 |
| tududi | POST | /api/billing/plan | frontend/utils/billingService.ts:74 | backend/modules/billing/routes.js:21 |
| tududi | POST | /api/billing/portal | frontend/utils/billingService.ts:85 | backend/modules/billing/routes.js:22 |
| tududi | POST | /api/billing/sync | frontend/utils/billingService.ts:98 | backend/modules/billing/routes.js:23 |
| tududi | GET | /api/admin/blog | frontend/utils/blogService.ts:92 | backend/modules/admin/routes.js:37 |
| tududi | PUT | /api/admin/blog | frontend/utils/blogService.ts:101 | backend/modules/admin/routes.js:38 |
| tududi | GET | /api/caldav/calendars | frontend/utils/caldavService.ts:93 | backend/modules/caldav/api/routes.js:7 |
| tududi | GET | /api/caldav/calendars/:id | frontend/utils/caldavService.ts:103 | backend/modules/caldav/api/routes.js:8 |
| tududi | POST | /api/caldav/calendars | frontend/utils/caldavService.ts:122 | backend/modules/caldav/api/routes.js:9 |
| tududi | PUT | /api/caldav/calendars/:id | frontend/utils/caldavService.ts:143 | backend/modules/caldav/api/routes.js:10 |
| tududi | DELETE | /api/caldav/calendars/:id | frontend/utils/caldavService.ts:161 | backend/modules/caldav/api/routes.js:11 |
| tududi | GET | /api/caldav/remote-calendars | frontend/utils/caldavService.ts:174 | backend/modules/caldav/api/routes.js:13 |
| tududi | POST | /api/caldav/remote-calendars | frontend/utils/caldavService.ts:195 | backend/modules/caldav/api/routes.js:15 |
| tududi | PUT | /api/caldav/remote-calendars/:id | frontend/utils/caldavService.ts:216 | backend/modules/caldav/api/routes.js:17 |
| tududi | DELETE | /api/caldav/remote-calendars/:id | frontend/utils/caldavService.ts:234 | backend/modules/caldav/api/routes.js:21 |
| tududi | POST | /api/caldav/remote-calendars/test-connection | frontend/utils/caldavService.ts:260 | backend/modules/caldav/api/routes.js:25 |
| tududi | POST | /api/caldav/sync/calendars/:id | frontend/utils/caldavService.ts:281 | backend/modules/caldav/api/routes.js:29 |
| tududi | POST | /api/caldav/sync/all | frontend/utils/caldavService.ts:302 | backend/modules/caldav/api/routes.js:30 |
| tududi | GET | /api/caldav/sync/status/:id | frontend/utils/caldavService.ts:319 | backend/modules/caldav/api/routes.js:31 |
| tududi | GET | /api/caldav/conflicts | frontend/utils/caldavService.ts:330 | backend/modules/caldav/api/routes.js:34 |
| tududi | GET | /api/caldav/conflicts | frontend/utils/caldavService.ts:331 | backend/modules/caldav/api/routes.js:34 |
| tududi | POST | /api/caldav/conflicts/:taskId/resolve | frontend/utils/caldavService.ts:347 | backend/modules/caldav/api/routes.js:36 |
| tududi | GET | /api/calendar-feeds | frontend/utils/calendarFeedsService.ts:50 | backend/modules/calendar-feeds/routes.js:7 |
| tududi | POST | /api/calendar-feeds | frontend/utils/calendarFeedsService.ts:64 | backend/modules/calendar-feeds/routes.js:9 |
| tududi | PATCH | /api/calendar-feeds/:uid | frontend/utils/calendarFeedsService.ts:85 | backend/modules/calendar-feeds/routes.js:10 |
| tududi | DELETE | /api/calendar-feeds/:uid | frontend/utils/calendarFeedsService.ts:100 | backend/modules/calendar-feeds/routes.js:11 |
| tududi | GET | /api/calendar-feeds/events | frontend/utils/calendarFeedsService.ts:118 | backend/modules/calendar-feeds/routes.js:8 |
| tududi | GET | /api/calendar-feeds/events | frontend/utils/calendarFeedsService.ts:131 | backend/modules/calendar-feeds/routes.js:8 |
| tududi | GET | /api/config | frontend/utils/captcha.ts:14 | backend/modules/auth/routes.js:19 |
| tududi | GET | /api/task/:uid/comments | frontend/utils/commentsService.ts:8 | backend/modules/comments/routes.js:20 |
| tududi | POST | /api/task/:uid/comments | frontend/utils/commentsService.ts:25 | backend/modules/comments/routes.js:27 |
| tududi | POST | /api/task/:uid/comments/images | frontend/utils/commentsService.ts:47 | backend/modules/comments/routes.js:36 |
| tududi | DELETE | /api/comment/:uid | frontend/utils/commentsService.ts:63 | backend/modules/comments/routes.js:49 |
| tududi | POST | /api/comment/:uid/reaction | frontend/utils/commentsService.ts:80 | backend/modules/comments/routes.js:56 |
| tududi | GET | /api/config | frontend/utils/configService.ts:20 | backend/modules/auth/routes.js:19 |
| tududi | GET | /api/csrf-token | frontend/utils/csrfService.ts:41 | backend/modules/auth/routes.js:26 |
| tududi | GET | /api/daily-plan/ranking | frontend/utils/dailyPlanService.ts:193 | backend/modules/daily-plan/routes.js:10 |
| tududi | PUT | /api/daily-plan/ranking | frontend/utils/dailyPlanService.ts:204 | backend/modules/daily-plan/routes.js:11 |
| tududi | GET | /api/daily-plan/suggestions | frontend/utils/dailyPlanService.ts:216 | backend/modules/daily-plan/routes.js:13 |
| tududi | PUT | /api/daily-plan/suggestions | frontend/utils/dailyPlanService.ts:230 | backend/modules/daily-plan/routes.js:17 |
| tududi | GET | /api/daily-plan/hours | frontend/utils/dailyPlanService.ts:244 | backend/modules/daily-plan/routes.js:20 |
| tududi | PUT | /api/daily-plan/hours | frontend/utils/dailyPlanService.ts:253 | backend/modules/daily-plan/routes.js:21 |
| tududi | PUT | /api/daily-plan/:date | frontend/utils/dailyPlanService.ts:268 | backend/modules/daily-plan/routes.js:32 |
| tududi | POST | /api/daily-plan/:date/start | frontend/utils/dailyPlanService.ts:284 | backend/modules/daily-plan/routes.js:39 |
| tududi | DELETE | /api/daily-plan/:date | frontend/utils/dailyPlanService.ts:299 | backend/modules/daily-plan/routes.js:40 |
| tududi | POST | /api/daily-plan/ai/draft | frontend/utils/dailyPlanService.ts:321 | backend/modules/daily-plan/routes.js:23 |
| tududi | POST | /api/daily-plan/ai/estimates | frontend/utils/dailyPlanService.ts:334 | backend/modules/daily-plan/routes.js:28 |
| tududi | POST | /api/daily-plan/:date/ai/wrap-up | frontend/utils/dailyPlanService.ts:352 | backend/modules/daily-plan/routes.js:35 |
| tududi | POST | /api/daily-plan/:date/carry-over | frontend/utils/dailyPlanService.ts:368 | backend/modules/daily-plan/routes.js:33 |
| tududi | GET | /api/everyone | frontend/utils/everyoneService.ts:41 | backend/modules/everyone/routes.js:8 |
| tududi | GET | /api/everyone/timeline | frontend/utils/everyoneService.ts:82 | backend/modules/everyone/routes.js:11 |
| tududi | GET | /api/feature-flags | frontend/utils/featureFlags.ts:17 | backend/modules/feature-flags/routes.js:7 |
| tududi | POST | /api/feedback | frontend/utils/feedbackService.ts:29 | backend/modules/feedback/routes.js:10 |
| tududi | GET | /api/admin/feedback | frontend/utils/feedbackService.ts:53 | backend/modules/feedback/routes.js:11 |
| tududi | PATCH | /api/admin/feedback/:id | frontend/utils/feedbackService.ts:65 | backend/modules/feedback/routes.js:12 |
| tududi | DELETE | /api/admin/feedback/:id | frontend/utils/feedbackService.ts:79 | backend/modules/feedback/routes.js:13 |
| tududi | GET | /api/goals/:uid | frontend/utils/goalsService.ts:18 | backend/modules/goals/routes.js:11 |
| tududi | POST | /api/goals | frontend/utils/goalsService.ts:30 | backend/modules/goals/routes.js:13 |
| tududi | PATCH | /api/goals/:uid | frontend/utils/goalsService.ts:44 | backend/modules/goals/routes.js:17 |
| tududi | PUT | /api/goals/order | frontend/utils/goalsService.ts:56 | backend/modules/goals/routes.js:10 |
| tududi | DELETE | /api/goals/:uid | frontend/utils/goalsService.ts:70 | backend/modules/goals/routes.js:18 |
| tududi | GET | /api/groups | frontend/utils/groupsService.ts:66 | backend/modules/groups/routes.js:7 |
| tududi | GET | /api/groups/:uid | frontend/utils/groupsService.ts:86 | backend/modules/groups/routes.js:8 |
| tududi | GET | /api/admin/groups | frontend/utils/groupsService.ts:95 | backend/modules/groups/routes.js:10 |
| tududi | GET | /api/admin/groups/:uid | frontend/utils/groupsService.ts:105 | backend/modules/groups/routes.js:12 |
| tududi | POST | /api/admin/groups | frontend/utils/groupsService.ts:114 | backend/modules/groups/routes.js:11 |
| tududi | PATCH | /api/admin/groups/:uid | frontend/utils/groupsService.ts:129 | backend/modules/groups/routes.js:13 |
| tududi | DELETE | /api/admin/groups/:uid | frontend/utils/groupsService.ts:141 | backend/modules/groups/routes.js:14 |
| tududi | POST | /api/admin/groups/:uid/members | frontend/utils/groupsService.ts:155 | backend/modules/groups/routes.js:15 |
| tududi | DELETE | /api/admin/groups/:uid/members/:userId | frontend/utils/groupsService.ts:170 | backend/modules/groups/routes.js:17 |
| tududi | GET | /api/admin/users | frontend/utils/groupsService.ts:191 | backend/modules/admin/routes.js:29 |
| tududi | GET | /api/habits/:uid | frontend/utils/habitsService.ts:58 | backend/modules/habits/routes.js:40 |
| tududi | GET | /api/habits/:uid/stats | frontend/utils/habitsService.ts:124 | backend/modules/habits/routes.js:37 |
| tududi | DELETE | /api/habits/:uid | frontend/utils/habitsService.ts:142 | backend/modules/habits/routes.js:42 |
| tududi | GET | /api/habits/:uid/completions | frontend/utils/habitsService.ts:162 | backend/modules/habits/routes.js:23 |
| tududi | DELETE | /api/habits/:uid/completions/:completionId | frontend/utils/habitsService.ts:177 | backend/modules/habits/routes.js:33 |
| tududi | POST | /api/inbox/analyze-text | frontend/utils/inboxService.ts:43 | backend/modules/inbox/routes.js:12 |
| tududi | GET | /api/inbox | frontend/utils/inboxService.ts:127 | backend/modules/inbox/routes.js:10 |
| tududi | POST | /api/inbox | frontend/utils/inboxService.ts:162 | backend/modules/inbox/routes.js:11 |
| tududi | PATCH | /api/inbox/:uid | frontend/utils/inboxService.ts:177 | backend/modules/inbox/routes.js:14 |
| tududi | PATCH | /api/inbox/:uid/process | frontend/utils/inboxService.ts:196 | backend/modules/inbox/routes.js:16 |
| tududi | DELETE | /api/inbox/:uid | frontend/utils/inboxService.ts:213 | backend/modules/inbox/routes.js:15 |
| tududi | POST | /api/inbox/:uid/attachments | frontend/utils/inboxService.ts:396 | backend/services/entityAttachments.js:341 |
| tududi | GET | /api/inbox/:uid/attachments/:attachmentUid/download | frontend/utils/inboxService.ts:414 | backend/services/entityAttachments.js:302 |
| tududi | POST | /api/members | frontend/utils/membersService.ts:37 | backend/modules/members/routes.js:12 |
| tududi | PATCH | /api/members/:id | frontend/utils/membersService.ts:102 | backend/modules/members/routes.js:21 |
| tududi | GET | /api/members/:id/handoff | frontend/utils/membersService.ts:135 | backend/modules/members/routes.js:26 |
| tududi | DELETE | /api/members/:id | frontend/utils/membersService.ts:155 | backend/modules/members/routes.js:22 |
| tududi | POST | /api/members/:id/sign-in-link | frontend/utils/membersService.ts:177 | backend/modules/members/routes.js:31 |
| tududi | DELETE | /api/members/:id/sign-in-link | frontend/utils/membersService.ts:193 | backend/modules/members/routes.js:36 |
| tududi | POST | /api/sign-in-link/peek | frontend/utils/membersService.ts:210 | backend/modules/auth/routes.js:56 |
| tududi | POST | /api/sign-in-link/redeem | frontend/utils/membersService.ts:226 | backend/modules/auth/routes.js:61 |
| tududi | GET | /api/profile/mfa | frontend/utils/mfaService.ts:59 | backend/modules/mfa/routes.js:19 |
| tududi | GET | /api/notes | frontend/utils/notesService.ts:11 | backend/modules/notes/routes.js:13 |
| tududi | POST | /api/note | frontend/utils/notesService.ts:39 | backend/modules/notes/routes.js:25 |
| tududi | PATCH | /api/note/:uid | frontend/utils/notesService.ts:73 | backend/modules/notes/routes.js:29 |
| tududi | DELETE | /api/note/:uid | frontend/utils/notesService.ts:87 | backend/modules/notes/routes.js:38 |
| tududi | GET | /api/note/:uid/backlinks | frontend/utils/notesService.ts:103 | backend/modules/notes/routes.js:47 |
| tududi | GET | /api/note/:uidSlug | frontend/utils/notesService.ts:113 | backend/modules/notes/routes.js:17 |
| tududi | GET | /api/oidc/providers | frontend/utils/oidcService.ts:31 | backend/modules/oidc/routes.js:10 |
| tududi | GET | /api/oidc/identities | frontend/utils/oidcService.ts:39 | backend/modules/oidc/routes.js:25 |
| tududi | DELETE | /api/oidc/unlink/:identityId | frontend/utils/oidcService.ts:49 | backend/modules/oidc/routes.js:23 |
| tududi | POST | /api/oidc/link/:slug | frontend/utils/oidcService.ts:64 | backend/modules/oidc/routes.js:17 |
| tududi | POST | /api/onboarding/starter | frontend/utils/onboardingService.ts:23 | backend/modules/onboarding/routes.js:10 |
| tududi | GET | /api/people/assignable | frontend/utils/peopleService.ts:31 | backend/modules/people/routes.js:26 |
| tududi | GET | /api/people/:uid | frontend/utils/peopleService.ts:67 | backend/modules/people/routes.js:29 |
| tududi | POST | /api/people | frontend/utils/peopleService.ts:78 | backend/modules/people/routes.js:31 |
| tududi | PATCH | /api/people/:uid | frontend/utils/peopleService.ts:92 | backend/modules/people/routes.js:35 |
| tududi | DELETE | /api/people/:uid | frontend/utils/peopleService.ts:103 | backend/modules/people/routes.js:36 |
| tududi | GET | /api/profile | frontend/utils/profileService.ts:82 | backend/modules/users/routes.js:56 |
| tududi | PATCH | /api/profile | frontend/utils/profileService.ts:104 | backend/modules/users/routes.js:58 |
| tududi | PUT | /api/profile/ui-settings | frontend/utils/profileService.ts:122 | backend/modules/users/routes.js:137 |
| tududi | GET | /api/profile/task-summary/status | frontend/utils/profileService.ts:145 | backend/modules/users/routes.js:130 |
| tududi | POST | /api/profile/task-summary/send-now | frontend/utils/profileService.ts:156 | backend/modules/users/routes.js:126 |
| tududi | GET | /api/telegram/polling-status | frontend/utils/profileService.ts:166 | backend/modules/telegram/routes.js:23 |
| tududi | POST | /api/telegram/setup | frontend/utils/profileService.ts:180 | backend/modules/telegram/routes.js:25 |
| tududi | POST | /api/telegram/start-polling | frontend/utils/profileService.ts:194 | backend/modules/telegram/routes.js:18 |
| tududi | POST | /api/telegram/stop-polling | frontend/utils/profileService.ts:204 | backend/modules/telegram/routes.js:22 |
| tududi | POST | /api/profile/task-summary/toggle | frontend/utils/profileService.ts:228 | backend/modules/users/routes.js:120 |
| tududi | POST | /api/profile/task-summary/frequency | frontend/utils/profileService.ts:240 | backend/modules/users/routes.js:122 |
| tududi | DELETE | /api/profile | frontend/utils/profileService.ts:339 | backend/modules/users/routes.js:64 |
| tududi | GET | /api/project/:uidSlug | frontend/utils/projectsService.ts:53 | backend/modules/projects/routes.js:65 |
| tududi | POST | /api/project | frontend/utils/projectsService.ts:66 | backend/modules/projects/routes.js:77 |
| tududi | PATCH | /api/project/:uid | frontend/utils/projectsService.ts:88 | backend/modules/projects/routes.js:84 |
| tududi | POST | /api/project/:uid/complete | frontend/utils/projectsService.ts:112 | backend/modules/projects/routes.js:96 |
| tududi | PUT | /api/projects/order | frontend/utils/projectsService.ts:129 | backend/modules/projects/routes.js:61 |
| tududi | DELETE | /api/project/:uid | frontend/utils/projectsService.ts:151 | backend/modules/projects/routes.js:108 |
| tududi | GET | /api/project/:uidSlug | frontend/utils/projectsService.ts:175 | backend/modules/projects/routes.js:65 |
| tududi | GET | /api/note/:uid/public-share | frontend/utils/publicNotesService.ts:42 | backend/modules/notes/routes.js:58 |
| tududi | GET | /api/public/notes/:token | frontend/utils/publicNotesService.ts:131 | backend/modules/notes/publicRoutes.js:9 |
| tududi | GET | /api/push/config | frontend/utils/pushService.ts:80 | backend/modules/push/routes.js:8 |
| tududi | POST | /api/push/subscriptions | frontend/utils/pushService.ts:89 | backend/modules/push/routes.js:10 |
| tududi | DELETE | /api/push/subscriptions | frontend/utils/pushService.ts:105 | backend/modules/push/routes.js:11 |
| tududi | GET | /api/push/subscriptions | frontend/utils/pushService.ts:208 | backend/modules/push/routes.js:9 |
| tududi | GET | /api/admin/roles | frontend/utils/rolesService.ts:6 | backend/modules/admin/routes.js:28 |
| tududi | GET | /api/search | frontend/utils/searchService.ts:114 | backend/modules/search/routes.js:7 |
| tududi | POST | /api/shares | frontend/utils/sharesService.ts:16 | backend/modules/shares/routes.js:7 |
| tududi | GET | /api/shares/candidates | frontend/utils/sharesService.ts:46 | backend/modules/shares/routes.js:12 |
| tududi | GET | /api/shares | frontend/utils/sharesService.ts:88 | backend/modules/shares/routes.js:9 |
| tududi | DELETE | /api/shares | frontend/utils/sharesService.ts:121 | backend/modules/shares/routes.js:8 |
| tududi | POST | /api/shares/leave | frontend/utils/sharesService.ts:164 | backend/modules/shares/routes.js:10 |
| tududi | GET | /api/shares/invitations | frontend/utils/sharesService.ts:202 | backend/modules/shares/routes.js:13 |
| tududi | PUT | /api/profile/sidebar-settings | frontend/utils/sidebarSettingsService.ts:7 | backend/modules/users/routes.js:136 |
| tududi | POST | /api/imports | frontend/utils/spreadsheetService.ts:296 | backend/modules/spreadsheets/routes.js:97 |
| tududi | POST | /api/tag | frontend/utils/tagsService.ts:58 | backend/modules/tags/routes.js:11 |
| tududi | PATCH | /api/tag/:identifier | frontend/utils/tagsService.ts:87 | backend/modules/tags/routes.js:12 |
| tududi | DELETE | /api/tag/:identifier | frontend/utils/tagsService.ts:115 | backend/modules/tags/routes.js:13 |
| tududi | GET | /api/tag | frontend/utils/tagsService.ts:132 | backend/modules/tags/routes.js:10 |
| tududi | GET | /api/tasks/metrics | frontend/utils/tasksService.ts:48 | backend/modules/tasks/routes.js:395 |
| tududi | POST | /api/task | frontend/utils/tasksService.ts:81 | backend/modules/tasks/routes.js:411 |
| tududi | PATCH | /api/task/:uid | frontend/utils/tasksService.ts:106 | backend/modules/tasks/routes.js:616 |
| tududi | POST | /api/task/:uid/skip-occurrence | frontend/utils/tasksService.ts:167 | backend/modules/tasks/routes.js:1061 |
| tududi | GET | /api/tasks/order | frontend/utils/tasksService.ts:183 | backend/modules/tasks/order/routes.js:8 |
| tududi | PUT | /api/tasks/order | frontend/utils/tasksService.ts:200 | backend/modules/tasks/order/routes.js:19 |
| tududi | DELETE | /api/task/:uid | frontend/utils/tasksService.ts:215 | backend/modules/tasks/routes.js:939 |
| tududi | GET | /api/task/:uid | frontend/utils/tasksService.ts:236 | backend/modules/tasks/routes.js:593 |
| tududi | GET | /api/task/:uid | frontend/utils/tasksService.ts:247 | backend/modules/tasks/routes.js:593 |
| tududi | GET | /api/task/:uid/subtasks | frontend/utils/tasksService.ts:259 | backend/modules/tasks/routes.js:994 |
| tududi | GET | /api/task/:uid/next-iterations | frontend/utils/tasksService.ts:281 | backend/modules/tasks/routes.js:1026 |
| tududi | GET | /api/task/:uid/relations | frontend/utils/tasksService.ts:314 | backend/modules/tasks/relations/routes.js:34 |
| tududi | POST | /api/task/:uid/relations | frontend/utils/tasksService.ts:332 | backend/modules/tasks/relations/routes.js:50 |
| tududi | GET | /api/templates | frontend/utils/templatesService.ts:8 | backend/modules/templates/routes.js:34 |
| tududi | GET | /api/template/:uid | frontend/utils/templatesService.ts:18 | backend/modules/templates/routes.js:50 |
| tududi | POST | /api/template | frontend/utils/templatesService.ts:28 | backend/modules/templates/routes.js:69 |
| tududi | PATCH | /api/template/:uid | frontend/utils/templatesService.ts:40 | backend/modules/templates/routes.js:125 |
| tududi | DELETE | /api/template/:uid | frontend/utils/templatesService.ts:52 | backend/modules/templates/routes.js:145 |
| tududi | POST | /api/project/:uid/save-as-template | frontend/utils/templatesService.ts:65 | backend/modules/templates/routes.js:85 |
| tududi | POST | /api/template/:uid/clone | frontend/utils/templatesService.ts:80 | backend/modules/templates/routes.js:105 |
| tududi | GET | /api/marketplace/templates/:uid | frontend/utils/templatesService.ts:105 | backend/modules/templates/routes.js:181 |
| tududi | POST | /api/marketplace/templates/:uid/install | frontend/utils/templatesService.ts:115 | backend/modules/templates/routes.js:198 |
| tududi | GET | /api/url/title | frontend/utils/urlService.ts:16 | backend/modules/url/routes.js:7 |
| tududi | POST | /api/url/extract-from-text | frontend/utils/urlService.ts:37 | backend/modules/url/routes.js:8 |
| tududi | GET | /api/csrf-token | public/sw.js:299 | backend/modules/auth/routes.js:26 |
| tududi | GET | /api/push/config | public/sw.js:415 | backend/modules/push/routes.js:8 |
| tududi | POST | /api/push/subscriptions | public/sw.js:435 | backend/modules/push/routes.js:10 |
| tududi | POST | /waitlist | backend/modules/landing/views/landing.ejs:885 | backend/modules/landing/routes.js:483 |
| tududi | POST | /contact | backend/modules/landing/views/contact.ejs:46 | backend/modules/landing/routes.js:578 |
| tududi | GET | /api/oidc/auth/:slug | frontend/components/Auth/OIDCProviderButtons.tsx:49 | backend/modules/oidc/routes.js:12 |

## 11. Calls to external services

| method | path | to | what | caller | used_by |
| --- | --- | --- | --- | --- | --- |
|  |  | postgresql | Sequelize connection pool to PostgreSQL | backend/models/index.js:6 |  |
|  |  | SMTP mail server | Sends transactional, lifecycle, and contact emails via Nodemailer | backend/services/emailService.js:108 |  |
| GET | /bot<token>/getMe | telegram | Validates Telegram bot token | backend/modules/telegram/telegramApi.js:4 |  |
| GET | /bot<token>/getUpdates | telegram | Polls incoming Telegram messages for configured users | backend/modules/telegram/telegramPoller.js:215 |  |
| POST | /bot<token>/sendMessage | telegram | Sends Telegram welcome, alert, and summary messages | backend/modules/telegram/service.js:22 |  |
| POST | /chat/completions | openai | Generates AI daily brief, task insights, and project insights | backend/modules/ai-assistant/service.js:254 | backend/modules/ai-assistant/controller.js:176 |
| POST | /chat/completions | openai | Generates AI day plan rankings, duration estimates, and wrap-up | backend/modules/daily-plan/ai.js:80 |  |
|  |  | stripe | Creates Stripe customer, Checkout session, Billing Portal session, and syncs subscriptions | backend/modules/billing/providers/stripe.js:60 |  |
|  |  | paddle | Calls Paddle Billing API for customers, transactions, subscriptions, and portal sessions | backend/modules/billing/providers/paddle.js:70 |  |
|  |  | paddle | Loads Paddle.js overlay script in the browser | frontend/utils/paddleCheckout.ts:11 |  |
|  |  | paddle | Loads Paddle.js on /billing/pay standalone payment page | backend/modules/billing/payPage.js:32 |  |
|  |  | lemonsqueezy | Calls Lemon Squeezy JSON:API for checkouts, subscriptions, and customer portal | backend/modules/billing/providers/lemonsqueezy.js:60 |  |
|  |  | OpenID Connect provider | Discovers OIDC issuer metadata, exchanges PKCE authorization code, and fetches JWKS keys | backend/modules/oidc/service.js:32 |  |
| POST | /turnstile/v0/siteverify | cloudflare.turnstile | Verifies Turnstile CAPTCHA tokens server-side | backend/middleware/captcha.js:38 |  |
|  |  | cloudflare.turnstile | Loads Cloudflare Turnstile widget script in browser | frontend/components/Auth/CaptchaWidget.tsx:17 |  |
|  |  | Browser push services | Sends VAPID-authenticated Web Push notifications to FCM, Apple, Mozilla, and Windows endpoints | backend/modules/push/service.js:189 |  |
| POST | /notify/:key | Apprise server | Forwards notifications to user-configured apprise-api server | backend/modules/apprise/service.js:144 |  |
| REPORT |  | Remote CalDAV servers | Pulls remote VTODO tasks from user-configured CalDAV server | backend/modules/caldav/sync/pull-phase.js:97 |  |
| PUT |  | Remote CalDAV servers | Pushes local task changes to user-configured CalDAV server | backend/modules/caldav/sync/push-phase.js:193 |  |
| DELETE |  | Remote CalDAV servers | Deletes removed tasks from user-configured CalDAV server | backend/modules/caldav/sync/push-phase.js:289 |  |
| GET |  | External calendar feeds | Fetches user-configured .ics calendar feed URLs | backend/modules/calendar-feeds/fetcher.js:98 |  |
| POST |  | User webhook endpoints | Delivers HMAC-signed task event and summary webhooks | backend/modules/webhooks/dispatcher.js:153 |  |
| GET | /api/marketplace/templates | Templates marketplace | Browses and downloads project templates from MARKETPLACE_URL | backend/modules/templates/service.js:503 |  |
| GET |  | jina-reader | Fetches HTML metadata via https://r.jina.ai fallback proxy | backend/modules/url/service.js:339 |  |
|  |  | youtube | Embeds privacy-enhanced YouTube welcome video | frontend/components/Onboarding/Welcome.tsx:54 |  |
| GET | /repos/chrisvel/tududi | github | Fetches public GitHub star count for marketing proof bar | backend/modules/landing/stats.js:34 |  |
| GET | /v2/repositories/chrisvel/tududi/ | docker-hub | Fetches public Docker Hub pull count for marketing proof bar | backend/modules/landing/stats.js:42 |  |
| GET | /api/v10/invites/fkbeJ9CmcH | discord | Fetches Discord community member count for marketing proof bar | backend/modules/landing/stats.js:52 |  |
|  |  | google.analytics | Loads gtag.js after visitor grants cookie consent | backend/modules/landing/views/partials/head-assets.ejs:26 |  |
|  |  | Dyneteq analytics | Loads cookieless stats script on marketing site | backend/modules/landing/views/partials/head-assets.ejs:10 |  |
|  |  | Dyneteq analytics | Injects cookieless stats script on dedicated blog hosts | backend/modules/blog/hostSwitch.js:20 |  |
|  |  | docker-hub | Pulls node:22-alpine base images for builder and production stages | Dockerfile:7 |  |
|  |  | docker-hub | Pulls postgres:16-alpine service image in CI | .github/workflows/ci.yml:18 |  |
|  |  | docker-hub | Pushes multi-platform chrisvel/tududi digests and tags | .github/workflows/docker-publish.yml:137 |  |
|  |  | github | Tags and pushes multi-platform images to ghcr.io/chrisvel/tududi | .github/workflows/docker-publish.yml:211 |  |
|  |  | github | Creates or updates GitHub Release via gh CLI | .github/workflows/docker-publish.yml:274 |  |
| POST |  | discord | Posts release announcement embed to DISCORD_WEBHOOK_URL | .github/workflows/docker-publish.yml:302 |  |
| POST | /repos/tududi/ci/dispatches | github | Triggers hosted Kamal deploy workflow in tududi/ci | .github/workflows/release.yml:130 |  |

## 12. Stores

| store | kind | declared_in | node_type | model | writes | reads |
| --- | --- | --- | --- | --- | --- | --- |
| database/accounts | PostgreSQL table (Sequelize model) | backend/models/account.js:9 | entità | Account | backend/services/accountsService.js | backend/modules/admin/repository.js, backend/modules/admin/service.js, backend/services/accountsService.js, backend/services/rolesService.js |
| database/actions | PostgreSQL table (Sequelize model) | backend/models/action.js:4 | entità | Action | backend/services/accountErasureService.js, backend/services/execAction.js |  |
| database/api_tokens | PostgreSQL table (Sequelize model) | backend/models/api_token.js:4 | entità | ApiToken | backend/modules/demo/service.js, backend/modules/users/apiTokenService.js, backend/services/accountErasureService.js | backend/modules/users/apiTokenService.js, backend/modules/users/repository.js |
| database/areas | PostgreSQL table (Sequelize model) | backend/models/area.js:5 | entità | Area | backend/modules/areas/repository.js, backend/modules/demo/seed.js, backend/modules/demo/service.js, backend/modules/onboarding/service.js, backend/modules/spreadsheets/importService.js, backend/seeders/dev-seeder.js, backend/services/accountErasureService.js | backend/modules/areas/repository.js, backend/modules/goals/service.js, backend/modules/inbox/repository.js, backend/modules/onboarding/service.js, backend/modules/projects/repository.js, backend/modules/projects/service.js, backend/modules/reports/service.js, backend/modules/search/repository.js, backend/modules/spreadsheets/analyze.js, backend/modules/spreadsheets/exportService.js, backend/modules/spreadsheets/importService.js, backend/modules/tasks/utils/validation.js |
| database/auth_audit_log | PostgreSQL table (Sequelize model) | backend/models/auth_audit_log.js:4 | entità | AuthAuditLog | backend/modules/oidc/auditService.js, backend/services/accountErasureService.js | backend/modules/mfa/service.js, backend/modules/oidc/auditService.js |
| database/backups | PostgreSQL table (Sequelize model) | backend/models/backup.js:5 | entità | Backup | backend/services/accountErasureService.js, backend/services/backupService.js | backend/modules/backup/service.js, backend/services/accountErasureService.js, backend/services/backupService.js |
| database/billing_accounts | PostgreSQL table (Sequelize model) | backend/models/billing_account.js:20 | entità | BillingAccount | backend/services/accountErasureService.js, backend/services/entitlementsService.js | backend/modules/admin/service.js, backend/modules/admin/userEmails.js, backend/modules/billing/repository.js, backend/services/engagementEmailService.js, backend/services/entitlementsService.js, backend/services/trialLifecycleService.js |
| database/billing_events | PostgreSQL table (Sequelize model) | backend/models/billing_event.js:6 | entità | BillingEvent | backend/modules/billing/repository.js |  |
| database/caldav_calendars | PostgreSQL table (Sequelize model) | backend/models/caldav_calendar.js:5 | entità | CalDAVCalendar | backend/modules/caldav/repositories/calendar-repository.js, backend/services/accountErasureService.js | backend/modules/caldav/repositories/calendar-repository.js, backend/services/accountErasureService.js |
| database/caldav_occurrence_overrides | PostgreSQL table (Sequelize model) | backend/models/caldav_occurrence_override.js:4 | entità | CalDAVOccurrenceOverride | backend/services/accountErasureService.js |  |
| database/caldav_remote_calendars | PostgreSQL table (Sequelize model) | backend/models/caldav_remote_calendar.js:4 | entità | CalDAVRemoteCalendar | backend/modules/caldav/repositories/remote-calendar-repository.js, backend/services/accountErasureService.js | backend/modules/caldav/repositories/remote-calendar-repository.js |
| database/caldav_sync_state | PostgreSQL table (Sequelize model) | backend/models/caldav_sync_state.js:4 | entità | CalDAVSyncState | backend/modules/caldav/repositories/sync-state-repository.js, backend/services/accountErasureService.js | backend/modules/caldav/repositories/sync-state-repository.js |
| database/calendar_feeds | PostgreSQL table (Sequelize model) | backend/models/calendar_feed.js:5 | entità | CalendarFeed | backend/modules/calendar-feeds/service.js, backend/services/accountErasureService.js, backend/services/userDataTransfer.js | backend/modules/calendar-feeds/service.js, backend/services/userDataTransfer.js |
| database/calendar_tokens | PostgreSQL table (Sequelize model) | backend/models/calendar_token.js:5 | entità | CalendarToken | backend/services/accountErasureService.js |  |
| database/comments | PostgreSQL table (Sequelize model) | backend/models/comment.js:5 | entità | Comment | backend/modules/comments/repository.js, backend/services/userDataTransfer.js | backend/modules/comments/repository.js, backend/services/userDataTransfer.js |
| database/comment_reactions | PostgreSQL table (Sequelize model) | backend/models/comment_reaction.js:4 | entità | CommentReaction | backend/modules/comments/repository.js, backend/services/userDataTransfer.js | backend/modules/comments/repository.js, backend/services/userDataTransfer.js |
| database/daily_plans | PostgreSQL table (Sequelize model) | backend/models/daily_plan.js:5 | entità | DailyPlan | backend/modules/daily-plan/repository.js, backend/services/accountErasureService.js, backend/services/userDataTransfer.js | backend/modules/admin/repository.js, backend/modules/daily-plan/repository.js, backend/services/accountErasureService.js, backend/services/userDataTransfer.js |
| database/daily_plan_items | PostgreSQL table (Sequelize model) | backend/models/daily_plan_item.js:4 | entità | DailyPlanItem | backend/modules/daily-plan/repository.js, backend/services/accountErasureService.js, backend/services/userDataTransfer.js | backend/modules/admin/repository.js, backend/services/userDataTransfer.js |
| database/email_deliveries | PostgreSQL table (Sequelize model) | backend/models/email_delivery.js:9 | entità | EmailDelivery | backend/services/accountErasureService.js, backend/services/emailDeliveryService.js | backend/modules/admin/repository.js, backend/services/emailDeliveryService.js, backend/services/engagementEmailService.js |
| database/feedback | PostgreSQL table (Sequelize model) | backend/models/feedback.js:7 | entità | Feedback | backend/modules/feedback/repository.js, backend/services/accountErasureService.js | backend/modules/admin/service.js, backend/modules/feedback/repository.js |
| database/goals | PostgreSQL table (Sequelize model) | backend/models/goal.js:5 | entità | Goal | backend/modules/demo/service.js, backend/modules/goals/repository.js, backend/modules/onboarding/service.js, backend/services/accountErasureService.js | backend/modules/ai-assistant/service.js, backend/modules/areas/repository.js, backend/modules/goals/repository.js, backend/modules/mcp/tools/projectTools.js, backend/modules/tasks/utils/validation.js, backend/services/accountErasureService.js, backend/services/containerShareSync.js, backend/services/permissionsCalculators.js, backend/services/permissionsService.js, backend/services/userDataTransfer.js |
| database/group_permissions | PostgreSQL table (Sequelize model) | backend/models/groupPermission.js:8 | entità | GroupPermission | backend/modules/groups/repository.js, backend/modules/shares/repository.js, backend/services/accountErasureService.js, backend/services/containerShareSync.js, backend/services/groupSharing.js, backend/services/userDataTransfer.js | backend/modules/groups/repository.js, backend/modules/shares/repository.js, backend/services/containerShareSync.js, backend/services/groupSharing.js, backend/services/permissionSources.js, backend/services/userDataTransfer.js |
| database/group_shares | PostgreSQL table (Sequelize model) | backend/models/groupShare.js:4 | entità | GroupShare | backend/modules/groups/repository.js, backend/services/accountErasureService.js, backend/services/groupSharing.js, backend/services/userDataTransfer.js | backend/modules/groups/repository.js, backend/services/accountErasureService.js, backend/services/containerShareSync.js, backend/services/groupSharing.js, backend/services/userDataTransfer.js |
| database/import_jobs | PostgreSQL table (Sequelize model) | backend/models/import_job.js:31 | entità | ImportJob | backend/modules/spreadsheets/importService.js, backend/services/accountErasureService.js | backend/modules/spreadsheets/importService.js |
| database/inbox_items | PostgreSQL table (Sequelize model) | backend/models/inbox_item.js:5 | entità | InboxItem | backend/modules/demo/seed.js, backend/modules/demo/service.js, backend/modules/inbox/repository.js, backend/modules/telegram/telegramPoller.js, backend/seeders/dev-seeder.js, backend/services/accountErasureService.js | backend/modules/daily-plan/repository.js, backend/modules/inbox/repository.js, backend/modules/mcp/tools/inboxTools.js, backend/modules/reports/service.js, backend/modules/telegram/telegramPoller.js, backend/services/userDataTransfer.js |
| database/inbox_item_attachments | PostgreSQL table (Sequelize model) | backend/models/inbox_item_attachment.js:5 | entità | InboxItemAttachment | backend/services/accountErasureService.js | backend/middleware/uploadsAccess.js |
| database/member_sign_in_links | PostgreSQL table (Sequelize model) | backend/models/memberSignInLink.js:5 | entità | MemberSignInLink | backend/modules/members/signInLinkService.js, backend/services/accountErasureService.js | backend/modules/members/signInLinkService.js |
| database/notes | PostgreSQL table (Sequelize model) | backend/models/note.js:5 | entità | Note | backend/modules/demo/seed.js, backend/modules/demo/service.js, backend/modules/notes/repository.js, backend/modules/onboarding/service.js, backend/modules/projects/repository.js, backend/seeders/dev-seeder.js, backend/services/accountErasureService.js | backend/modules/admin/service.js, backend/modules/mcp/tools/miscTools.js, backend/modules/notes/attachmentRoutes.js, backend/modules/notes/repository.js, backend/modules/onboarding/service.js, backend/modules/search/repository.js, backend/services/containerShareSync.js, backend/services/entitlementsService.js, backend/services/permissionsCalculators.js, backend/services/permissionsService.js, backend/services/userDataTransfer.js |
| database/note_attachments | PostgreSQL table (Sequelize model) | backend/models/note_attachment.js:5 | entità | NoteAttachment | backend/services/accountErasureService.js | backend/middleware/uploadsAccess.js, backend/modules/notes/repository.js |
| database/notifications | PostgreSQL table (Sequelize model) | backend/models/notification.js:5 | entità | Notification | backend/modules/notifications/repository.js, backend/services/accountErasureService.js | backend/modules/notifications/repository.js, backend/modules/projects/dueProjectService.js, backend/modules/tasks/deferredTaskService.js, backend/modules/tasks/dueTaskService.js, backend/modules/tasks/operations/assignment.js |
| database/oidc_identities | PostgreSQL table (Sequelize model) | backend/models/oidc_identity.js:4 | entità | OIDCIdentity | backend/modules/oidc/provisioningService.js, backend/services/accountErasureService.js | backend/middleware/auth.js, backend/modules/admin/repository.js, backend/modules/oidc/oidcIdentityService.js, backend/modules/oidc/provisioningService.js, backend/modules/people/repository.js |
| database/oidc_state_nonces | PostgreSQL table (Sequelize model) | backend/models/oidc_state_nonce.js:4 | entità | OIDCStateNonce | backend/modules/oidc/stateManager.js | backend/modules/oidc/stateManager.js |
| database/permissions | PostgreSQL table (Sequelize model) | backend/models/permission.js:4 | entità | Permission | backend/modules/shares/repository.js, backend/services/accountErasureService.js, backend/services/applyPerms.js, backend/services/containerShareSync.js, backend/services/userDataTransfer.js | backend/modules/shares/repository.js, backend/services/applyPerms.js, backend/services/containerShareSync.js, backend/services/permissionSources.js, backend/services/userDataTransfer.js |
| database/people | PostgreSQL table (Sequelize model) | backend/models/person.js:5 | entità | Person | backend/modules/demo/service.js, backend/modules/members/service.js, backend/modules/people/repository.js, backend/services/accountErasureService.js, backend/services/userDataTransfer.js | backend/modules/comments/service.js, backend/modules/members/service.js, backend/modules/people/repository.js, backend/modules/spreadsheets/exportService.js, backend/modules/tasks/operations/assignment.js, backend/modules/tasks/utils/validation.js, backend/services/assignmentCleanup.js, backend/services/permissionsService.js, backend/services/userDataTransfer.js |
| database/projects | PostgreSQL table (Sequelize model) | backend/models/project.js:5 | entità | Project | backend/modules/ai-assistant/service.js, backend/modules/demo/seed.js, backend/modules/demo/service.js, backend/modules/mcp/tools/projectTools.js, backend/modules/onboarding/service.js, backend/modules/projects/repository.js, backend/modules/spreadsheets/importService.js, backend/modules/templates/repository.js, backend/seeders/dev-seeder.js, backend/services/accountErasureService.js | backend/middleware/uploadsAccess.js, backend/modules/admin/service.js, backend/modules/ai-assistant/service.js, backend/modules/areas/repository.js, backend/modules/caldav/access.js, backend/modules/caldav/webdav/projects.js, backend/modules/daily-plan/repository.js, backend/modules/everyone/service.js, backend/modules/goals/repository.js, backend/modules/inbox/repository.js, backend/modules/mcp/tools/miscTools.js, backend/modules/mcp/tools/projectTools.js |
| database/project_attachments | PostgreSQL table (Sequelize model) | backend/models/project_attachment.js:5 | entità | ProjectAttachment | backend/services/accountErasureService.js | backend/middleware/uploadsAccess.js |
| database/push_subscriptions | PostgreSQL table (Sequelize model) | backend/models/push_subscription.js:8 | entità | PushSubscription | backend/modules/push/repository.js, backend/services/accountErasureService.js | backend/modules/push/repository.js |
| database/rate_limits | PostgreSQL table (Sequelize model) | backend/models/rate_limit.js:7 | entità | RateLimit | backend/middleware/rateLimitStore.js | backend/middleware/rateLimitStore.js |
| database/recurring_completions | PostgreSQL table (Sequelize model) | backend/models/recurringCompletion.js:4 | entità | RecurringCompletion | backend/modules/habits/habitService.js, backend/modules/tasks/operations/recurring.js, backend/services/accountErasureService.js, backend/services/userDataTransfer.js | backend/modules/daily-plan/repository.js, backend/modules/habits/habitService.js, backend/modules/habits/repository.js, backend/modules/tasks/queries/metrics-computation.js, backend/modules/tasks/queries/metrics-queries.js |
| database/roles | PostgreSQL table (Sequelize model) | backend/models/role.js:4 | entità | Role | backend/modules/admin/repository.js, backend/modules/demo/service.js, backend/modules/oidc/provisioningService.js, backend/scripts/user-create.js, backend/seeders/dev-seeder.js, backend/services/accountErasureService.js, backend/services/accountsService.js, backend/services/rolesService.js, backend/services/userDataTransfer.js | backend/modules/admin/repository.js, backend/modules/admin/service.js, backend/modules/demo/service.js, backend/modules/feedback/service.js, backend/modules/members/service.js, backend/modules/members/signInLinkService.js, backend/modules/oidc/provisioningService.js, backend/modules/people/repository.js, backend/modules/users/repository.js, backend/modules/users/service.js, backend/scripts/user-create.js, backend/seeders/dev-seeder.js |
| database/settings | PostgreSQL table (Sequelize model) | backend/models/setting.js:4 | entità | Setting | backend/modules/auth/registrationService.js, backend/modules/blog/service.js, backend/modules/oidc/configService.js, backend/modules/push/vapid.js, backend/scripts/db-prepare.js | backend/modules/admin/service.js, backend/modules/auth/registrationService.js, backend/modules/blog/service.js, backend/modules/oidc/configService.js, backend/modules/push/vapid.js, backend/scripts/db-prepare.js |
| database/site_visits | PostgreSQL table (Sequelize model) | backend/models/site_visit.js:11 | entità | SiteVisit | backend/services/accountErasureService.js, backend/services/visitService.js | backend/services/visitService.js |
| database/tags | PostgreSQL table (Sequelize model) | backend/models/tag.js:5 | entità | Tag | backend/modules/demo/seed.js, backend/modules/demo/service.js, backend/modules/mcp/tools/tagResolver.js, backend/modules/notes/service.js, backend/modules/onboarding/service.js, backend/modules/projects/repository.js, backend/modules/spreadsheets/importService.js, backend/modules/tags/repository.js, backend/modules/tags/systemTags.js, backend/modules/tasks/operations/tags.js, backend/modules/templates/repository.js, backend/seeders/dev-seeder.js | backend/modules/mcp/tools/tagResolver.js, backend/modules/notes/service.js, backend/modules/onboarding/service.js, backend/modules/projects/repository.js, backend/modules/search/repository.js, backend/modules/spreadsheets/analyze.js, backend/modules/spreadsheets/importService.js, backend/modules/tags/repository.js, backend/modules/tags/systemTags.js, backend/modules/tasks/operations/tags.js, backend/modules/templates/repository.js, backend/services/accountErasureService.js |
| database/tasks | PostgreSQL table (Sequelize model) | backend/models/task.js:5 | entità | Task | backend/modules/ai-assistant/service.js, backend/modules/caldav/sync/merge-phase.js, backend/modules/demo/seed.js, backend/modules/demo/service.js, backend/modules/habits/repository.js, backend/modules/members/service.js, backend/modules/onboarding/service.js, backend/modules/projects/repository.js, backend/modules/spreadsheets/importService.js, backend/modules/templates/service.js, backend/modules/webhooks/taskEvents.js, backend/seeders/dev-seeder.js | backend/middleware/uploadsAccess.js, backend/modules/admin/repository.js, backend/modules/admin/service.js, backend/modules/ai-assistant/service.js, backend/modules/areas/repository.js, backend/modules/caldav/sync/merge-phase.js, backend/modules/caldav/sync/push-phase.js, backend/modules/comments/service.js, backend/modules/daily-plan/ai.js, backend/modules/daily-plan/repository.js, backend/modules/daily-plan/service.js, backend/modules/demo/service.js |
| database/task_attachments | PostgreSQL table (Sequelize model) | backend/models/task_attachment.js:5 | entità | TaskAttachment | backend/modules/comments/service.js, backend/modules/tasks/attachments.js, backend/modules/tasks/operations/deletion.js, backend/modules/tasks/repository.js, backend/services/accountErasureService.js, backend/services/userDataTransfer.js | backend/middleware/uploadsAccess.js, backend/modules/tasks/attachments.js, backend/services/accountErasureService.js |
| database/task_events | PostgreSQL table (Sequelize model) | backend/models/task_event.js:4 | entità | TaskEvent | backend/modules/tasks/operations/deletion.js, backend/modules/tasks/taskEventService.js, backend/services/accountErasureService.js, backend/services/userDataTransfer.js | backend/modules/tasks/taskEventService.js, backend/services/userDataTransfer.js |
| database/task_relations | PostgreSQL table (Sequelize model) | backend/models/task_relation.js:7 | entità | TaskRelation | backend/modules/tasks/relations/service.js, backend/services/userDataTransfer.js | backend/modules/tasks/relations/service.js, backend/services/userDataTransfer.js |
| database/usage_counters | PostgreSQL table (Sequelize model) | backend/models/usage_counter.js:7 | entità | UsageCounter | backend/services/accountErasureService.js, backend/services/entitlementsService.js | backend/modules/admin-ai-usage/repository.js, backend/services/entitlementsService.js |
| database/users | PostgreSQL table (Sequelize model) | backend/models/user.js:6 | entità | User | backend/modules/admin/repository.js, backend/modules/ai-assistant/service.js, backend/modules/apprise/service.js, backend/modules/auth/registrationService.js, backend/modules/daily-plan/repository.js, backend/modules/demo/service.js, backend/modules/members/service.js, backend/modules/oidc/provisioningService.js, backend/modules/telegram/telegramPoller.js, backend/modules/users/repository.js, backend/modules/users/userService.js, backend/seeders/dev-seeder.js | backend/middleware/auth.js, backend/middleware/uploadsAccess.js, backend/modules/admin-ai-usage/repository.js, backend/modules/admin/repository.js, backend/modules/admin/service.js, backend/modules/admin/userEmails.js, backend/modules/ai-assistant/service.js, backend/modules/apprise/service.js, backend/modules/auth/passwordResetService.js, backend/modules/auth/registrationService.js, backend/modules/auth/service.js, backend/modules/billing/repository.js |
| database/user_groups | PostgreSQL table (Sequelize model) | backend/models/userGroup.js:5 | entità | UserGroup | backend/modules/groups/repository.js, backend/services/accountErasureService.js, backend/services/accountsService.js, backend/services/userDataTransfer.js | backend/modules/groups/repository.js, backend/services/accountsService.js, backend/services/userDataTransfer.js |
| database/user_group_members | PostgreSQL table (Sequelize model) | backend/models/userGroupMember.js:4 | entità | UserGroupMember | backend/modules/groups/repository.js, backend/services/accountErasureService.js, backend/services/groupSharing.js, backend/services/userDataTransfer.js | backend/modules/groups/repository.js, backend/services/groupSharing.js, backend/services/userDataTransfer.js, backend/services/workspaceMembers.js |
| database/user_area_orders | PostgreSQL table (Sequelize model) | backend/models/user_area_order.js:6 | entità | UserAreaOrder | backend/modules/areas/repository.js, backend/services/accountErasureService.js | backend/modules/areas/repository.js, backend/services/userDataTransfer.js |
| database/user_goal_orders | PostgreSQL table (Sequelize model) | backend/models/user_goal_order.js:6 | entità | UserGoalOrder | backend/modules/goals/repository.js, backend/services/accountErasureService.js | backend/modules/goals/repository.js, backend/services/userDataTransfer.js |
| database/user_mfa | PostgreSQL table (Sequelize model) | backend/models/user_mfa.js:7 | entità | UserMfa | backend/modules/mfa/service.js, backend/services/accountErasureService.js | backend/modules/admin/repository.js, backend/modules/mfa/service.js |
| database/user_project_areas | PostgreSQL table (Sequelize model) | backend/models/user_project_area.js:4 | entità | UserProjectArea | backend/modules/projects/repository.js, backend/services/accountErasureService.js, backend/services/userDataTransfer.js | backend/modules/projects/repository.js, backend/services/scopeService.js, backend/services/userDataTransfer.js |
| database/user_project_orders | PostgreSQL table (Sequelize model) | backend/models/user_project_order.js:6 | entità | UserProjectOrder | backend/modules/projects/repository.js, backend/services/accountErasureService.js | backend/modules/projects/repository.js, backend/services/userDataTransfer.js |
| database/user_recovery_codes | PostgreSQL table (Sequelize model) | backend/models/user_recovery_code.js:6 | entità | UserRecoveryCode | backend/modules/mfa/service.js, backend/services/accountErasureService.js | backend/modules/mfa/service.js |
| database/user_task_orders | PostgreSQL table (Sequelize model) | backend/models/user_task_order.js:6 | entità | UserTaskOrder | backend/modules/tasks/order/service.js, backend/services/accountErasureService.js | backend/modules/tasks/order/service.js, backend/services/userDataTransfer.js |
| database/views | PostgreSQL table (Sequelize model) | backend/models/view.js:5 | entità | View | backend/modules/demo/service.js, backend/modules/views/repository.js, backend/services/accountErasureService.js | backend/modules/views/repository.js, backend/services/userDataTransfer.js |
| database/waitlist_subscribers | PostgreSQL table (Sequelize model) | backend/models/waitlist_subscriber.js:10 | entità | WaitlistSubscriber | backend/services/waitlistService.js | backend/modules/admin/service.js, backend/services/waitlistService.js |
| database/webhooks | PostgreSQL table (Sequelize model) | backend/models/webhook.js:10 | entità | Webhook | backend/modules/webhooks/service.js, backend/services/accountErasureService.js, backend/services/userDataTransfer.js | backend/modules/webhooks/dispatcher.js, backend/modules/webhooks/service.js, backend/modules/webhooks/summary.js, backend/services/accountErasureService.js, backend/services/userDataTransfer.js |
| database/webhook_deliveries | PostgreSQL table (Sequelize model) | backend/models/webhook_delivery.js:9 | entità | WebhookDelivery | backend/modules/webhooks/dispatcher.js, backend/modules/webhooks/service.js, backend/services/accountErasureService.js | backend/modules/webhooks/dispatcher.js, backend/modules/webhooks/service.js |
| database/tasks_tags | PostgreSQL join table (Task <-> Tag) | backend/models/index.js:206 | entità |  | backend/modules/tasks/operations/tags.js, backend/modules/tasks/routes.js | backend/modules/tasks/operations/list.js, backend/modules/tags/repository.js |
| database/notes_tags | PostgreSQL join table (Note <-> Tag) | backend/models/index.js:217 | entità |  | backend/modules/notes/service.js | backend/modules/notes/repository.js, backend/modules/tags/repository.js |
| database/projects_tags | PostgreSQL join table (Project <-> Tag) | backend/models/index.js:228 | entità |  | backend/modules/projects/service.js, backend/modules/templates/service.js | backend/modules/projects/repository.js, backend/modules/tags/repository.js |
| database/Sessions | PostgreSQL table (connect-session-sequelize) | backend/app.js:36 | entità |  | backend/app.js, backend/modules/auth/controller.js, backend/modules/auth/service.js, backend/modules/demo/routes.js, backend/modules/oidc/controller.js | backend/app.js, backend/middleware/auth.js, backend/modules/auth/service.js |
| files/uploads | Upload directory (TUDUDI_UPLOAD_PATH: avatars, projects, tasks, inbox, notes) | backend/config/config.js:349, Dockerfile:121 | filesystem |  | backend/modules/users/routes.js, backend/modules/projects/routes.js, backend/modules/tasks/attachments.js, backend/services/entityAttachments.js, backend/services/accountErasureService.js | backend/app.js, backend/services/entityAttachments.js, backend/modules/notes/controller.js, backend/services/userDataTransfer.js |
| files/backups | Backups directory (TUDUDI_BACKUP_PATH: per-user gzipped JSON archives and pg_dump files) | backend/config/config.js:354, Dockerfile:122 | filesystem |  | backend/services/backupService.js, backend/services/accountErasureService.js, scripts/pg-backup.sh | backend/services/backupService.js |
| cookies/connect.sid | HTTP-only session cookie managed by express-session | backend/app.js:245 | entità |  | backend/app.js, backend/modules/auth/controller.js, backend/modules/demo/routes.js | backend/app.js, backend/middleware/auth.js |
| cookies/tududi_lang | Language preference cookie on marketing site | backend/modules/landing/routes.js:299 | entità |  | backend/modules/landing/routes.js | backend/modules/landing/routes.js |
| indexeddb/tududi-offline | Browser IndexedDB tududi-sync-queue for offline API mutations | public/sw.js:452 | coda |  | public/sw.js::queueRequest, public/sw.js::purgeQueue, public/sw.js::replayQueuedRequests | public/sw.js::replayQueuedRequests |
| cache/tududi-sw | Browser Cache Storage (static shell and GET API cache) | public/sw.js:5 | entità |  | public/sw.js::handleApiGet, public/sw.js::clearUserData | public/sw.js::handleApiGet |
| localstorage/preferences | Browser localStorage keys (isDarkMode, tududi_analytics, view settings) | frontend/App.tsx:310, backend/modules/landing/views/partials/head-assets.ejs:30 | entità |  | frontend/App.tsx, frontend/utils/userUtils.ts, backend/modules/landing/views/partials/consent.ejs | frontend/App.tsx, frontend/index.tsx, backend/modules/landing/views/partials/head-assets.ejs |

## 13. Configuration

| declared_in | key | reads | note |
| --- | --- | --- | --- |
| backend/config/database-settings.js:51, docker-compose.yml:32, .env.example:85 | DATABASE_URL / DB_* | backend/config/config.js:535, backend/config/db.js:15 |  |
| backend/config/config.js:333, Dockerfile:129, .env.example:22 | TUDUDI_SESSION_SECRET | backend/app.js:246, backend/config/hostedConfig.js:13, backend/shared/crypto/secretCipher.js:26 |  |
| backend/config/config.js:159, backend/config/config.js:178, backend/.env.example:52 | TUDUDI_HOSTED_MODE / TUDUDI_REQUIRE_SUBSCRIPTION | backend/config/hostedConfig.js:9, backend/services/entitlementsService.js |  |
| backend/config/config.js:180, backend/config/config.js:191, backend/config/config.js:203, backend/config/config.js:220 | BILLING_PROVIDER / STRIPE_* / PADDLE_* / LEMONSQUEEZY_* | backend/modules/billing/service.js, backend/modules/billing/providers/stripe.js, backend/modules/billing/providers/paddle.js, backend/modules/billing/providers/lemonsqueezy.js |  |
| backend/config/config.js:80, .env.example:95 | ENABLE_EMAIL / EMAIL_SMTP_* / EMAIL_FROM_* | backend/services/emailService.js:9, backend/config/hostedConfig.js:38 |  |
| backend/modules/oidc/providerConfig.js:29, backend/shared/crypto/secretCipher.js:21, .env.example:137 | OIDC_ENABLED / OIDC_* / OIDC_PROVIDER_<N>_* / TUDUDI_OIDC_SECRET_ENCRYPTION_KEY | backend/middleware/auth.js:20, backend/modules/oidc/service.js:203, backend/modules/oauth/protectedResource.js:10 |  |
| backend/modules/ai-assistant/service.js:57, backend/modules/ai-assistant/service.js:133, .env.example:201 | LLM_API_KEY / OPENAI_API_KEY / LLM_BASE_URL / LLM_MODEL / LLM_MAX_TOKENS_* | backend/modules/ai-assistant/service.js:101, backend/modules/daily-plan/ai.js:319 |  |
| backend/config/config.js:147, backend/config/config.js:152, backend/modules/telegram/telegramPoller.js:530 | TELEGRAM_ENABLED / DISABLE_TELEGRAM / TELEGRAM_POLL_CONCURRENCY | backend/modules/telegram/telegramInitializer.js:9, backend/modules/telegram/telegramNotificationService.js:11 |  |
| backend/modules/push/vapid.js:21, backend/modules/push/vapid.js:47, .env.example:119 | VAPID_PUBLIC_KEY / VAPID_PRIVATE_KEY / VAPID_SUBJECT | backend/modules/push/service.js:88, backend/modules/push/service.js:174 |  |
| backend/config/config.js:254, backend/.env.example:108 | TURNSTILE_SITE_KEY / TURNSTILE_SECRET_KEY / TURNSTILE_VERIFY_URL | backend/middleware/captcha.js:23, backend/middleware/captcha.js:38 |  |
| backend/config/config.js:264, backend/config/config.js:283, package.json:9 | TUDUDI_LANDING_HOSTS / TUDUDI_BLOG_HOSTS | backend/modules/landing/routes.js:758, backend/modules/blog/hostSwitch.js:231 |  |
| backend/config/config.js:243, backend/.env.example:101 | TUDUDI_DEMO_ENABLED / TUDUDI_DEMO_EMAIL / TUDUDI_DEMO_PASSWORD / TUDUDI_DEMO_RESET_MINUTES | backend/modules/demo/service.js:21, backend/app.js:635 |  |
| backend/config/config.js:349, backend/config/config.js:354, backend/config/config.js:357, Dockerfile:135 | TUDUDI_UPLOAD_PATH / TUDUDI_BACKUP_PATH / FILE_UPLOAD_LIMIT_MB | backend/app.js:197, backend/app.js:376, backend/services/backupService.js:153 |  |
| webpack.config.js:24, webpack.config.js:99, frontend/config/paths.ts:13 | TUDUDI_BASE_PATH / FRONTEND_PORT / FRONTEND_HOST / FRONTEND_ORIGIN / BACKEND_URL | webpack.config.js:56, frontend/config/paths.ts:47 |  |
| backend/modules/mcp/server.js:22, backend/modules/mcp/server.js:54, backend/modules/mcp/httpTransport.js:28 | TUDUDI_API_TOKEN / MCP_SERVER_NAME / MCP_SERVER_VERSION | backend/modules/mcp/server.js:31 |  |
| backend/config/plans.js:8, backend/config/plans.js:153 | DEFAULT_PLANS / TUDUDI_PLANS_JSON | backend/services/entitlementsService.js, backend/modules/landing/routes.js:311 |  |
| linguaisync.config.js:3 | linguaisync.config.js |  | Developer CLI translation config targeting public/locales with gpt-4o-mini |
| .sequelizerc:1, backend/.sequelizerc:1 | .sequelizerc / backend/.sequelizerc |  | Points sequelize-cli at backend/config/database.js, models, migrations, and seeders |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | needs | in_daodan | also_in | env | before | runner | scope | configured_in | shell | interactive | whole_system | surface | port | port_in | ports | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | tududi |  |  | . | npm, install | ci | dichiarato | .github/workflows/ci.yml:45 | npm install | Installs all frontend, backend, and E2E dependencies in CI. | `{"files": [{"name": "package.json", "at": "package.json:1"}, {"name": "package-lock.json", "at": "package-lock.json:1"}], "tools": [{"name": "node 22", "at": ".github/workflows/ci.yml:41"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | tududi |  |  | backend | node, scripts/db-prepare.js | ci | dichiarato | .github/workflows/ci.yml:53 | node scripts/db-prepare.js | Bootstraps an empty PostgreSQL database from Sequelize models and verifies idempotency in CI. | `{"services": [{"name": "postgres:16-alpine", "at": ".github/workflows/ci.yml:18"}], "env": [{"name": "DATABASE_URL", "at": ".github/workflows/ci.yml:32"}, {"name": "NODE_ENV", "at": ".github/workflows/ci.yml:57"}]}` | not measured | .github/workflows/ci.yml:55 | `{"NODE_ENV": "production"}` | `[{"root": ".", "argv": ["npm", "install"], "declared_in": ".github/workflows/ci.yml:45"}]` |  |  |  |  |  |  |  |  |  |  |  |
| prepares | tududi |  |  | backend | npx, sequelize-cli, db:migrate, --config, config/database.js | ci | dichiarato | .github/workflows/ci.yml:54 | npx sequelize-cli db:migrate --config config/database.js | Runs pending Sequelize CLI migrations against the CI PostgreSQL service. | `{"services": [{"name": "postgres:16-alpine", "at": ".github/workflows/ci.yml:18"}], "env": [{"name": "DATABASE_URL", "at": ".github/workflows/ci.yml:32"}, {"name": "NODE_ENV", "at": ".github/workflows/ci.yml:57"}]}` | not measured |  | `{"NODE_ENV": "production"}` | `[{"root": ".", "argv": ["npm", "install"], "declared_in": ".github/workflows/ci.yml:45"}, {"root": "backend", "argv": ["node", "scripts/db-prepare.js"], "declared_in": ".github/workflows/ci.yml:53"}]` |  |  |  |  |  |  |  |  |  |  |  |
| tests | tududi |  |  | . | npm, run, backend:test | ci | dichiarato | .github/workflows/ci.yml:60 | npm run backend:test | Runs all backend Jest unit and integration tests in CI against per-worker PostgreSQL databases. | `{"services": [{"name": "postgres:16-alpine", "at": ".github/workflows/ci.yml:18"}], "env": [{"name": "DATABASE_URL", "at": ".github/workflows/ci.yml:32"}], "tools": [{"name": "node 22", "at": ".github/workflows/ci.yml:41"}]}` | not measured |  |  | `[{"root": ".", "argv": ["npm", "install"], "declared_in": ".github/workflows/ci.yml:45"}, {"root": "backend", "argv": ["node", "scripts/db-prepare.js"], "declared_in": ".github/workflows/ci.yml:53"}, {"root": "backend", "argv": ["npx", "sequelize-cli", "db:migrate", "--config", "config/database.js"], "declared_in": ".github/workflows/ci.yml:54"}]` | jest | integration | backend/jest.config.js:1 |  |  |  |  |  |  |  |  |
| builds | tududi |  |  | . | npm, run, build | ci | dichiarato | .github/workflows/ci.yml:63 | npm run build | Type-checks and builds the production Webpack frontend bundle in CI. | `{"tools": [{"name": "node 22", "at": ".github/workflows/ci.yml:41"}]}` | not measured |  |  | `[{"root": ".", "argv": ["npm", "install"], "declared_in": ".github/workflows/ci.yml:45"}]` |  |  | webpack.config.js:33 |  |  |  |  |  |  |  |  |
| prepares | tududi |  |  | . | npm, install, --no-audit, --no-fund | project | dichiarato | Dockerfile:25 | npm install --no-audit --no-fund | Installs all dependencies in the Docker builder stage. | `{"files": [{"name": "package.json", "at": "Dockerfile:20"}, {"name": "package-lock.json", "at": "Dockerfile:20"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | tududi |  |  | . | npm, install, --omit=dev, --no-audit, --no-fund | project | dichiarato | Dockerfile:83 | npm install --omit=dev --no-audit --no-fund | Installs production-only backend dependencies in the Docker runtime stage. | `{"files": [{"name": "package.json", "at": "Dockerfile:79"}, {"name": "package-lock.json", "at": "Dockerfile:79"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | tududi |  |  | . | docker, compose, -f, docker-compose.dev.yml, up, -d, db | project | dichiarato | docker-compose.dev.yml:3 | docker compose -f docker-compose.dev.yml up -d db | Starts only the local PostgreSQL 16 development database container. | `{"tools": [{"name": "docker", "at": "docker-compose.dev.yml:3"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | tududi |  |  | . | npm, run, db:prepare | project | dichiarato | package.json:40 | "db:prepare": "cd backend && node scripts/db-prepare.js" | Checks database connectivity and baselines an empty PostgreSQL database from Sequelize models. | `{"services": [{"name": "postgresql", "at": "backend/config/db.js:31"}], "env": [{"name": "DATABASE_URL", "at": "backend/config/database-settings.js:51"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | tududi |  | backend/cmd/start.sh | backend | node, scripts/with-db-lock.js, node, scripts/db-prepare.js | project | dichiarato | backend/cmd/start.sh:12 | node scripts/with-db-lock.js node scripts/db-prepare.js | Runs db-prepare.js under a PostgreSQL advisory lock during startup. | `{"services": [{"name": "postgresql", "at": "backend/config/db.js:31"}], "env": [{"name": "DATABASE_URL", "at": "backend/config/database-settings.js:51"}, {"name": "NODE_ENV", "at": "backend/cmd/start.sh:5"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | tududi |  | backend/cmd/start.sh | backend | node, scripts/with-db-lock.js, npx, sequelize-cli, db:migrate, --config, config/database.js | project | dichiarato | backend/cmd/start.sh:21 | node scripts/with-db-lock.js npx sequelize-cli db:migrate --config config/database.js | Runs pending Sequelize migrations under a PostgreSQL advisory lock during startup. | `{"services": [{"name": "postgresql", "at": "backend/config/db.js:31"}], "env": [{"name": "DATABASE_URL", "at": "backend/config/database-settings.js:51"}, {"name": "NODE_ENV", "at": "backend/cmd/start.sh:5"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | tududi |  |  | . | npm, run, db:migrate | project | dichiarato | package.json:41 | "db:migrate": | Runs pending Umzug migrations in development mode. | `{"services": [{"name": "postgresql", "at": "backend/config/db.js:31"}], "env": [{"name": "DATABASE_URL", "at": "backend/config/database-settings.js:51"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | tududi |  |  | . | npm, run, migration:run | project | dichiarato | package.json:49 | "migration:run": "cd backend && npx sequelize-cli db:migrate" | Runs Sequelize CLI migrations from backend/. | `{"services": [{"name": "postgresql", "at": "backend/config/db.js:31"}], "env": [{"name": "DATABASE_URL", "at": "backend/config/database-settings.js:51"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | tududi |  |  | . | npm, run, db:init | project | dichiarato | package.json:39 | "db:init": "cd backend && node scripts/db-init.js" | Drops and recreates all tables via sequelize.sync({ force: true }). | `{"services": [{"name": "postgresql", "at": "backend/config/db.js:31"}], "env": [{"name": "DATABASE_URL", "at": "backend/config/database-settings.js:51"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | tududi |  |  | . | npm, run, db:reset | project | dichiarato | package.json:42 | "db:reset": "cd backend && node scripts/db-reset.js" | Resets the database by dropping and recreating all tables. | `{"services": [{"name": "postgresql", "at": "backend/config/db.js:31"}], "env": [{"name": "DATABASE_URL", "at": "backend/config/database-settings.js:51"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | tududi |  |  | . | npm, run, db:seed | project | dichiarato | package.json:44 | "db:seed": "cd backend && node scripts/seed-dev-data.js" | Seeds the local development database with the admin account test@tududi.com and sample records. | `{"services": [{"name": "postgresql", "at": "backend/config/db.js:31"}], "env": [{"name": "DATABASE_URL", "at": "backend/config/database-settings.js:51"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | tududi |  |  | . | npm, run, db:reset-and-seed | project | dichiarato | package.json:46 | "db:reset-and-seed": | Drops, syncs, seeds development data, and generates sample notifications. | `{"services": [{"name": "postgresql", "at": "backend/config/db.js:31"}], "env": [{"name": "DATABASE_URL", "at": "backend/config/database-settings.js:51"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | tududi |  |  | . | npm, run, user:create | project | dichiarato | package.json:47 | "user:create": "cd backend && node scripts/user-create.js" | Creates or updates a user or administrator account from CLI arguments. | `{"services": [{"name": "postgresql", "at": "backend/config/db.js:31"}], "env": [{"name": "DATABASE_URL", "at": "backend/config/database-settings.js:51"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | tududi |  | backend/cmd/start.sh | backend | node, scripts/user-create.js, $TUDUDI_USER_EMAIL, $TUDUDI_USER_PASSWORD, true | project | dichiarato | backend/cmd/start.sh:31 | node scripts/user-create.js | Ensures the initial administrator account exists on container or server startup. | `{"services": [{"name": "postgresql", "at": "backend/config/db.js:31"}], "env": [{"name": "TUDUDI_USER_EMAIL", "at": "backend/cmd/start.sh:28"}, {"name": "TUDUDI_USER_PASSWORD", "at": "backend/cmd/start.sh:28"}, {"name": "DATABASE_URL", "at": "backend/config/database-settings.js:51"}]}` | not measured |  |  |  |  |  |  | yes |  |  |  |  |  |  |  |
| prepares | tududi |  | e2e/bin/run-e2e.sh | . | node, e2e/bin/reset-e2e-db.js | project | dichiarato | e2e/bin/run-e2e.sh:40 | node e2e/bin/reset-e2e-db.js | Drops and recreates the clean tududi_e2e PostgreSQL database before Playwright runs. | `{"services": [{"name": "postgresql", "at": "e2e/bin/run-e2e.sh:38"}], "env": [{"name": "DATABASE_URL", "at": "e2e/bin/reset-e2e-db.js:7"}]}` | not measured | e2e/bin/run-single-test.sh:56 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | tududi |  |  | . | npm, test | project | dichiarato | package.json:13 | "test": "npm run backend:test" | Alias running backend:test (all backend Jest unit and integration suites). | `{"services": [{"name": "postgresql", "at": "backend/tests/helpers/globalSetup.js:1"}], "env": [{"name": "DATABASE_URL", "at": "backend/tests/helpers/test-db.js:10"}]}` | not measured |  |  |  | jest | integration | backend/jest.config.js:1 |  |  |  |  |  |  |  |  |
| tests | tududi |  |  | . | npm, run, backend:test | project | dichiarato | package.json:30 | "backend:test": | Runs the backend Jest unit and integration tests with up to 4 parallel worker PostgreSQL databases. | `{"services": [{"name": "postgresql", "at": "backend/tests/helpers/globalSetup.js:1"}], "env": [{"name": "DATABASE_URL", "at": "backend/tests/helpers/test-db.js:10"}]}` | not measured |  | `{"NODE_ENV": "test"}` |  | jest | integration | backend/jest.config.js:1 |  |  |  |  |  |  |  |  |
| tests | tududi |  |  | . | npm, run, backend:test:unit | project | dichiarato | package.json:33 | "backend:test:unit": | Runs backend Jest tests under backend/tests/unit/. | `{"services": [{"name": "postgresql", "at": "backend/tests/helpers/globalSetup.js:1"}]}` | not measured |  | `{"NODE_ENV": "test"}` |  | jest | unit | backend/jest.config.js:1 |  |  |  |  |  |  |  |  |
| tests | tududi |  |  | . | npm, run, backend:test:integration | project | dichiarato | package.json:34 | "backend:test:integration": | Runs backend Jest integration tests under backend/tests/integration/. | `{"services": [{"name": "postgresql", "at": "backend/tests/helpers/globalSetup.js:1"}]}` | not measured |  | `{"NODE_ENV": "test"}` |  | jest | integration | backend/jest.config.js:1 |  |  |  |  |  |  |  |  |
| tests | tududi |  |  | . | npm, run, backend:test:watch | project | dichiarato | package.json:31 | "backend:test:watch": | Runs backend Jest tests in interactive watch mode. |  | not measured |  | `{"NODE_ENV": "test"}` |  | jest | integration | backend/jest.config.js:1 |  | yes |  |  |  |  |  |  |
| tests | tududi |  |  | . | npm, run, backend:test:coverage | project | dichiarato | package.json:32 | "backend:test:coverage": | Runs backend Jest tests with coverage reporting. |  | not measured |  | `{"NODE_ENV": "test"}` |  | jest | integration | backend/jest.config.js:1 |  |  |  |  |  |  |  |  |
| tests | tududi |  |  | . | npm, run, frontend:test | project | dichiarato | package.json:21 | "frontend:test": "jest" | Runs React/TypeScript frontend Jest unit tests in jsdom (not run in CI). |  | not measured |  |  |  | jest | unit | jest.config.js:1 |  |  |  |  |  |  |  |  |
| tests | tududi |  |  | . | npm, run, frontend:test:watch | project | dichiarato | package.json:22 | "frontend:test:watch": "jest --watch" | Runs frontend Jest tests in interactive watch mode. |  | not measured |  |  |  | jest | unit | jest.config.js:1 |  | yes |  |  |  |  |  |  |
| tests | tududi |  |  | . | npm, run, test:watch | project | dichiarato | package.json:17 | "test:watch": "npm run frontend:test:watch" | Runs frontend Jest tests in watch mode via the top-level test:watch wrapper. |  | not measured |  |  |  | jest | unit | jest.config.js:1 |  | yes |  |  |  |  |  |  |
| tests | tududi |  |  | . | npm, run, frontend:test:coverage | project | dichiarato | package.json:23 | "frontend:test:coverage": "jest --coverage" | Runs frontend Jest tests with coverage output. |  | not measured |  |  |  | jest | unit | jest.config.js:1 |  |  |  |  |  |  |  |  |
| tests | tududi |  |  | . | npm, run, test:coverage | project | dichiarato | package.json:18 | "test:coverage": | Runs both frontend and backend Jest suites with coverage. |  | not measured |  |  |  | jest | integration |  |  |  |  |  |  |  |  |  |
| tests |  | Web app |  | . | npm, run, test:ui | project | dichiarato | package.json:14 | "test:ui": | Resets tududi_e2e database, starts backend (3310) and frontend (4180), and runs all Playwright Chromium E2E tests. | `{"services": [{"name": "postgresql", "at": "e2e/bin/run-e2e.sh:38"}], "env": [{"name": "E2E_DATABASE_URL", "at": "e2e/bin/run-e2e.sh:38"}, {"name": "E2E_EMAIL", "at": "e2e/bin/run-e2e.sh:47"}, {"name": "E2E_PASSWORD", "at": "e2e/bin/run-e2e.sh:48"}], "tools": [{"name": "playwright", "at": "e2e/bin/run-e2e.sh:28"}]}` | not measured |  |  |  | playwright | ui | e2e/playwright.config.ts:9 |  |  | yes | web | 4180 | e2e/bin/run-e2e.sh:5 |  |  |
| tests |  | Web app | e2e/bin/run-e2e.sh | . | npx, playwright, test, --config=e2e/playwright.config.ts | project | dichiarato | e2e/bin/run-e2e.sh:127 | npx playwright test --config=e2e/playwright.config.ts | Runs the Playwright E2E test suite directly against APP_URL. | `{"env": [{"name": "APP_URL", "at": "e2e/playwright.config.ts:6"}, {"name": "E2E_EMAIL", "at": "e2e/helpers/testHelpers.ts:17"}, {"name": "E2E_PASSWORD", "at": "e2e/helpers/testHelpers.ts:18"}]}` | not measured |  |  |  | playwright | ui | e2e/playwright.config.ts:9 |  |  | yes | web | 4180 | e2e/bin/run-e2e.sh:5 |  |  |
| tests |  | Web app |  | . | npm, run, test:ui:mode | project | dichiarato | package.json:15 | "test:ui:mode": | Runs Playwright E2E tests in interactive Playwright UI mode. |  | not measured |  | `{"E2E_MODE": "ui"}` |  | playwright | ui | e2e/playwright.config.ts:9 |  | yes | yes | web | 4180 | e2e/bin/run-e2e.sh:5 |  |  |
| tests |  | Web app |  | . | npm, run, test:ui:headed | project | dichiarato | package.json:16 | "test:ui:headed": | Runs Playwright E2E tests sequentially in headed Chromium with 500ms slow motion. |  | not measured |  | `{"E2E_MODE": "headed", "E2E_SLOWMO": "500"}` |  | playwright | ui | e2e/playwright.config.ts:9 |  | yes | yes | web | 4180 | e2e/bin/run-e2e.sh:5 |  |  |
| builds | tududi |  |  | . | npm, run, build | project | dichiarato | package.json:10 | "build": "npm run frontend:build" | Builds the frontend bundle by calling frontend:build. |  | not measured |  |  |  |  |  | webpack.config.js:33 |  |  |  |  |  |  |  |  |
| builds | tududi |  |  | . | npm, run, frontend:build | project | dichiarato | package.json:20 | "frontend:build": | Cleans dist/, type-checks frontend TypeScript with tsc --noEmit, and runs Webpack. | `{"files": [{"name": "tsconfig.json", "at": "tsconfig.json:1"}, {"name": "webpack.config.js", "at": "webpack.config.js:1"}]}` | not measured | Dockerfile:31 |  |  |  |  | webpack.config.js:33 |  |  |  |  |  |  |  |  |
| builds | tududi |  |  | . | npm, run, docker:test-build | project | dichiarato | package.json:58 | "docker:test-build": "bash scripts/test-docker-build.sh" | Builds a local test Docker image and verifies /api/health on port 3003. | `{"tools": [{"name": "docker", "at": "scripts/test-docker-build.sh:19"}]}` | not measured |  |  |  |  |  |  |  | yes |  |  |  |  |  |  |
| builds | tududi |  | scripts/test-docker-build.sh | . | docker, build, -t, $IMAGE_NAME, . | project | dichiarato | scripts/test-docker-build.sh:19 | docker build -t "$IMAGE_NAME" . | Builds the multi-stage tududi production container image from Dockerfile. | `{"tools": [{"name": "docker", "at": "scripts/test-docker-build.sh:19"}], "files": [{"name": "Dockerfile", "at": "Dockerfile:1"}]}` | not measured |  |  |  |  |  |  | yes |  |  |  |  |  |  |  |
| starts |  | Web app |  | . | npm, start | project | dichiarato | package.json:9 | "start": | Starts both the Express backend (port 3002, with marketing site on localhost) and Webpack dev server (port 8080) via scripts/start-all-dev.sh. | `{"services": [{"name": "postgresql", "at": "docker-compose.dev.yml:11"}], "env": [{"name": "DATABASE_URL", "at": "backend/config/database-settings.js:51"}, {"name": "TUDUDI_LANDING_HOSTS", "at": "package.json:9"}]}` | not measured |  | `{"TUDUDI_LANDING_HOSTS": "localhost"}` |  |  |  |  |  |  | yes | web |  |  | `[{"service": "frontend", "port": 8080, "port_in": "webpack.config.js:24"}, {"service": "backend", "port": 3002, "port_in": "backend/cmd/start-dev.sh:14"}]` |  |
| starts | tududi | Web app |  | . | npm, run, frontend:dev | project | dichiarato | package.json:19 | "frontend:dev": | Starts the Webpack development server with HMR on port 8080 proxying /api and /locales to the backend. | `{"env": [{"name": "BACKEND_URL", "at": "webpack.config.js:26"}, {"name": "FRONTEND_PORT", "at": "webpack.config.js:24"}]}` | not measured | scripts/start-all-dev.sh:43, e2e/bin/run-e2e.sh:96 |  |  |  |  | webpack.config.js:50 |  |  |  | web | 8080 | webpack.config.js:24 |  |  |
| starts | tududi | Marketing site |  | . | npm, run, backend:start | project | dichiarato | package.json:28 | "backend:start": "cd backend && ./cmd/start-dev.sh" | Runs DB prepare, migrations, optional admin creation, and Express server on port 3002 (serves Marketing site when TUDUDI_LANDING_HOSTS matches). | `{"services": [{"name": "postgresql", "at": "backend/config/db.js:31"}], "env": [{"name": "DATABASE_URL", "at": "backend/config/database-settings.js:51"}]}` | not measured | scripts/start-all-dev.sh:40 |  |  |  |  |  |  |  |  | web | 3002 | backend/cmd/start-dev.sh:14 |  |  |
| starts | tududi | Web app |  | . | npm, run, backend:dev | project | dichiarato | package.json:29 | "backend:dev": "cd backend && nodemon app.js" | Runs the Express backend under nodemon with auto-reload on port 3002. | `{"services": [{"name": "postgresql", "at": "backend/config/db.js:31"}], "env": [{"name": "NODE_ENV", "at": "backend/config/config.js:4"}, {"name": "DATABASE_URL", "at": "backend/config/database-settings.js:51"}]}` | not measured |  |  |  |  |  |  |  |  |  | web | 3002 | backend/config/config.js:326 |  |  |
| starts | tududi | Web app | backend/cmd/start.sh | backend | exec, node, app.js | project | dichiarato | backend/cmd/start.sh:37 | exec node app.js | Starts the production Express server serving both the built React SPA (backend/dist) and REST/CalDAV/MCP APIs on port 3002. | `{"services": [{"name": "postgresql", "at": "backend/config/db.js:31"}], "env": [{"name": "NODE_ENV", "at": "backend/cmd/start.sh:5"}, {"name": "DATABASE_URL", "at": "backend/config/database-settings.js:51"}]}` | not measured |  |  |  |  |  |  | yes |  |  | web | 3002 | Dockerfile:124 |  |  |
| starts | tududi | Web app |  | . | /app/scripts/docker-entrypoint.sh | project | dichiarato | Dockerfile:143 | ENTRYPOINT ["/app/scripts/docker-entrypoint.sh"] | Container entrypoint configuring UID/GID ownership and dropping privileges to start backend/cmd/start.sh under dumb-init. | `{"services": [{"name": "postgresql", "at": "docker-compose.yml:11"}], "env": [{"name": "DATABASE_URL", "at": "docker-compose.yml:32"}, {"name": "PUID", "at": "scripts/docker-entrypoint.sh:8"}, {"name": "PGID", "at": "scripts/docker-entrypoint.sh:9"}]}` | not measured |  |  |  |  |  |  |  |  |  | web | 3002 | Dockerfile:124 |  |  |
| starts |  | Web app |  | . | docker, compose, up, -d | project | dichiarato | docker-compose.yml:4 | docker compose up -d | Starts PostgreSQL 16 and the published chrisvel/tududi:latest container on port 3002. | `{"files": [{"name": ".env", "at": "docker-compose.yml:30"}], "env": [{"name": "DB_PASSWORD", "at": "docker-compose.yml:16"}, {"name": "DB_USER", "at": "docker-compose.yml:15"}, {"name": "DB_NAME", "at": "docker-compose.yml:14"}], "tools": [{"name": "docker", "at": "docker-compose.yml:4"}]}` | not measured |  |  |  |  |  |  |  |  | yes | web | 3002 | docker-compose.yml:37 |  |  |
| starts |  | Web app |  | . | docker, compose, -f, docker-compose.dev.yml, up | project | dichiarato | docker-compose.dev.yml:7 | docker compose -f docker-compose.dev.yml up | Builds the local Dockerfile and runs both the app (3002) and PostgreSQL dev database (5432). | `{"tools": [{"name": "docker", "at": "docker-compose.dev.yml:7"}]}` | not measured |  |  |  |  |  |  |  |  | yes | web |  |  | `[{"service": "tududi", "port": 3002, "port_in": "docker-compose.dev.yml:42"}, {"service": "db", "port": 5432, "port_in": "docker-compose.dev.yml:21"}]` |  |
| starts | tududi |  |  | . | npm, run, mcp:start | project | dichiarato | package.json:60 | "mcp:start": "cd backend && node modules/mcp/server.js" | Starts the standalone Model Context Protocol server communicating over stdin/stdout. | `{"services": [{"name": "postgresql", "at": "backend/modules/mcp/server.js:133"}], "env": [{"name": "TUDUDI_API_TOKEN", "at": "backend/modules/mcp/server.js:22"}, {"name": "DATABASE_URL", "at": "backend/config/database-settings.js:51"}, {"name": "NODE_ENV", "at": "backend/config/config.js:4"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  | Communicates over stdio, not an HTTP port. |
| starts | tududi |  |  | . | npm, run, mcp:dev | project | dichiarato | package.json:61 | "mcp:dev": "cd backend && nodemon modules/mcp/server.js" | Starts the standalone stdio MCP server under nodemon for development. | `{"services": [{"name": "postgresql", "at": "backend/modules/mcp/server.js:133"}], "env": [{"name": "TUDUDI_API_TOKEN", "at": "backend/modules/mcp/server.js:22"}, {"name": "DATABASE_URL", "at": "backend/config/database-settings.js:51"}, {"name": "NODE_ENV", "at": "backend/config/config.js:4"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | env | before | needs | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | tududi | Web app | backend | node, --inspect, app.js | proposal | proposto | Starts the Express backend with the Node.js V8 inspector attached. | No debug configuration is declared in the repository; node --inspect is Node.js's standard inspector flag applied to backend/app.js. | web | `{"NODE_ENV": "development", "PORT": "3002"}` | `[{"root": ".", "argv": ["docker", "compose", "-f", "docker-compose.dev.yml", "up", "-d", "db"], "declared_in": "docker-compose.dev.yml:3"}, {"root": ".", "argv": ["npm", "run", "db:prepare"], "declared_in": "package.json:40"}]` | `{"services": [{"name": "postgresql", "at": "backend/config/db.js:31"}], "env": [{"name": "NODE_ENV", "at": "backend/config/config.js:4"}, {"name": "DATABASE_URL", "at": "backend/config/database-settings.js:51"}]}` | backend/app.js:720, backend/cmd/start.sh:37, package.json:29 | not measured |
| debug | tududi |  | backend | node, --inspect, modules/mcp/server.js | proposal | proposto | Starts the standalone stdio MCP server with the Node.js inspector enabled. | No debug configuration is declared for the stdio MCP server; node --inspect attaches the Node.js debugger to modules/mcp/server.js. |  | `{"NODE_ENV": "development"}` |  | `{"services": [{"name": "postgresql", "at": "backend/modules/mcp/server.js:133"}], "env": [{"name": "TUDUDI_API_TOKEN", "at": "backend/modules/mcp/server.js:22"}, {"name": "DATABASE_URL", "at": "backend/config/database-settings.js:51"}]}` | backend/modules/mcp/server.js:128, package.json:60 | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| API_VERSION | Version segment mounted alongside /api (default v1 -> /api/v1). | no | tududi | starts | backend/app.js:21, backend/config/swagger.js:4, backend/middleware/rateLimiter.js:57 | no | backend/app.js:21 |  |  |
| APP_URL | Base URL targeted by Playwright E2E tests (default http://localhost:8080). | no | tududi | tests | e2e/helpers/testHelpers.ts:13, e2e/playwright.config.ts:6 | no | e2e/helpers/testHelpers.ts:13 | `[{"where": "template", "at": "e2e/.env.example:2", "how": "literal"}, {"where": "script", "at": "e2e/bin/run-e2e.sh:117", "how": "reference"}]` |  |
| BACKEND_URL | Public/proxy URL of the Express backend (default http://localhost:3002). | no | tududi | builds, starts | backend/config/config.js:318, backend/config/hostedConfig.js:33, webpack.config.js:26 | no | backend/config/config.js:318 | `[{"where": "template", "at": "backend/.env.example:25", "how": "literal"}]` |  |
| BASE_URL | Public deployment URL used for OIDC callbacks, RFC 9728 metadata, and frontend/backend fallback. | no | tududi | starts | backend/config/config.js:311, backend/config/config.js:319, backend/config/hostedConfig.js:33, backend/middleware/auth.js:21, backend/modules/oauth/protectedResource.js:18, backend/modules/oidc/service.js:45 | no | backend/config/config.js:311 | `[{"where": "template", "at": ".env.example:55", "how": "literal"}, {"where": "template", "at": "backend/.env.example:171", "how": "literal"}]` |  |
| BILLING_PROVIDER | Configuration variable BILLING_PROVIDER read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:220 | no | backend/config/config.js:220 | `[{"where": "template", "at": "backend/.env.example:82", "how": "literal"}]` | hosted billing provider selection |
| CALDAV_ALLOW_PRIVATE_HOSTS | Configuration variable CALDAV_ALLOW_PRIVATE_HOSTS read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:417 | no | backend/config/config.js:417 | `[{"where": "template", "at": ".env.example:180", "how": "literal"}]` | CalDAV server and remote sync |
| CALDAV_DEFAULT_SYNC_INTERVAL | Configuration variable CALDAV_DEFAULT_SYNC_INTERVAL read by backend/modules/caldav/services/sync-scheduler.js. | no | tududi | starts | backend/modules/caldav/services/sync-scheduler.js:23 | no | backend/modules/caldav/services/sync-scheduler.js:23 | `[{"where": "template", "at": ".env.example:182", "how": "literal"}, {"where": "template", "at": "backend/.env.example:205", "how": "literal"}]` | CalDAV server and remote sync |
| CALDAV_PROJECTS_AS_CALENDARS | Configuration variable CALDAV_PROJECTS_AS_CALENDARS read by backend/modules/caldav/webdav/projects.js. | no | tududi | starts | backend/modules/caldav/webdav/projects.js:40 | no | backend/modules/caldav/webdav/projects.js:40 |  | CalDAV server and remote sync |
| CALDAV_REQUEST_TIMEOUT | Configuration variable CALDAV_REQUEST_TIMEOUT read by backend/modules/caldav/api/remote-calendar-controller.js. | no | tududi | starts | backend/modules/caldav/api/remote-calendar-controller.js:322, backend/modules/caldav/sync/pull-phase.js:110, backend/modules/caldav/sync/pull-phase.js:318, backend/modules/caldav/sync/push-phase.js:203, backend/modules/caldav/sync/push-phase.js:297 | no | backend/modules/caldav/api/remote-calendar-controller.js:322 | `[{"where": "template", "at": ".env.example:183", "how": "literal"}, {"where": "template", "at": "backend/.env.example:206", "how": "literal"}]` | CalDAV server and remote sync |
| CI | Indicates CI runner environment (forces Playwright workers=1). | no | tududi | tests | e2e/playwright.config.ts:14 | no | e2e/playwright.config.ts:14 |  |  |
| COOKIE_SECURE | Overrides session cookie Secure attribute ('true', 'false', or default 'auto'). | no | tududi | starts | backend/app.js:228, backend/app.js:238 | no | backend/app.js:228 | `[{"where": "template", "at": ".env.example:41", "how": "literal"}, {"where": "template", "at": "backend/.env.example:154", "how": "literal"}]` |  |
| DATABASE_URL | PostgreSQL connection URI (alternative to DB_HOST/DB_NAME/DB_USER/DB_PASSWORD); required to connect. | yes | tududi | prepares, starts, tests | backend/config/database-settings.js:51, backend/config/database-settings.js:58, backend/config/database-settings.js:59, backend/config/database-settings.js:74, e2e/bin/reset-e2e-db.js:7 | yes |  | `[{"where": "template", "at": ".env.example:85", "how": "literal"}, {"where": "template", "at": "backend/.env.example:10", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:32", "how": "reference"}, {"where": "compose", "at": "docker-compose.dev.yml:38", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:32", "how": "literal"}]` |  |
| DB_DIALECT | Guard variable rejecting non-PostgreSQL dialects left over from 1.x SQLite installs. | no | tududi | starts | backend/config/database-settings.js:39, backend/config/database-settings.js:46 | no |  |  |  |
| DB_FILE | Legacy 1.x SQLite path checked by the startup upgrade guard. | no | tududi | starts | backend/config/config.js:140 | no |  |  |  |
| DB_HOST | PostgreSQL host name when DATABASE_URL is not used. | no | tududi | prepares, starts, tests | backend/config/database-settings.js:51, backend/config/database-settings.js:80 | no |  | `[{"where": "template", "at": "backend/.env.example:12", "how": "literal"}]` |  |
| DB_NAME | PostgreSQL database name (default tududi). | no | tududi | prepares, starts, tests | backend/config/database-settings.js:84, docker-compose.yml:14 | no | backend/config/database-settings.js:84 | `[{"where": "template", "at": ".env.example:79", "how": "literal"}, {"where": "template", "at": "backend/.env.example:14", "how": "literal"}]` |  |
| DB_PASSWORD | PostgreSQL password when DATABASE_URL is not used. | yes | tududi | prepares, starts, tests | backend/config/database-settings.js:86, docker-compose.yml:16 | no |  | `[{"where": "template", "at": ".env.example:78", "how": "empty"}, {"where": "template", "at": "backend/.env.example:16", "how": "literal"}]` |  |
| DB_POOL_MAX | Maximum Sequelize PostgreSQL connection pool size (default 10). | no | tududi | prepares, starts, tests | backend/config/database-settings.js:76 | no | backend/config/database-settings.js:76 | `[{"where": "template", "at": ".env.example:87", "how": "literal"}, {"where": "template", "at": "backend/.env.example:20", "how": "literal"}]` |  |
| DB_PORT | PostgreSQL TCP port (default 5432). | no | tududi | prepares, starts, tests | backend/config/database-settings.js:81, backend/config/database-settings.js:82 | no | backend/config/database-settings.js:81 | `[{"where": "template", "at": "backend/.env.example:13", "how": "literal"}]` |  |
| DB_SSL | Enables TLS for PostgreSQL connections. | no | tududi | prepares, starts, tests | backend/config/database-settings.js:62 | no | backend/config/database-settings.js:62 | `[{"where": "template", "at": ".env.example:86", "how": "literal"}, {"where": "template", "at": "backend/.env.example:18", "how": "literal"}]` |  |
| DB_SSL_REJECT_UNAUTHORIZED | Controls PostgreSQL TLS certificate verification (default true). | no | tududi | prepares, starts, tests | backend/config/database-settings.js:71 | no | backend/config/database-settings.js:71 | `[{"where": "template", "at": "backend/.env.example:19", "how": "literal"}]` |  |
| DB_USER | PostgreSQL user name (default tududi). | no | tududi | prepares, starts, tests | backend/config/database-settings.js:85, docker-compose.yml:15 | no | backend/config/database-settings.js:85 | `[{"where": "template", "at": ".env.example:80", "how": "literal"}, {"where": "template", "at": "backend/.env.example:15", "how": "literal"}]` |  |
| DISABLE_HSTS | Disables HTTP Strict-Transport-Security headers in production when 'true'. | no | tududi | starts | backend/app.js:97 | no | backend/app.js:97 | `[{"where": "template", "at": ".env.example:44", "how": "literal"}, {"where": "template", "at": "backend/.env.example:159", "how": "literal"}]` |  |
| DISABLE_SCHEDULER | Disables node-cron taskScheduler and demo reset timer when 'true'. | no | tududi | starts, tests | backend/config/config.js:145 | no | backend/config/config.js:145 | `[{"where": "template", "at": ".env.example:111", "how": "literal"}, {"where": "template", "at": "backend/.env.example:55", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile:134", "how": "literal"}]` |  |
| DISABLE_TELEGRAM | Disables Telegram polling on this process when 'true'. | no | tududi | starts | backend/config/config.js:147 | no | backend/config/config.js:147 | `[{"where": "template", "at": ".env.example:112", "how": "literal"}, {"where": "template", "at": "backend/.env.example:56", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile:133", "how": "literal"}]` | Telegram bot polling |
| E2E_EMAIL | Email of the test account signed into during Playwright E2E tests (default test@tududi.com). | no | tududi | tests | e2e/helpers/testHelpers.ts:17 | no | e2e/helpers/testHelpers.ts:17 | `[{"where": "template", "at": "e2e/.env.example:6", "how": "literal"}, {"where": "script", "at": "e2e/bin/run-e2e.sh:118", "how": "literal"}]` |  |
| E2E_PASSWORD | Password of the test account signed into during Playwright E2E tests. | yes | tududi | tests | e2e/helpers/testHelpers.ts:18 | no | e2e/helpers/testHelpers.ts:18 | `[{"where": "template", "at": "e2e/.env.example:7", "how": "literal"}, {"where": "script", "at": "e2e/bin/run-e2e.sh:119", "how": "literal"}]` |  |
| E2E_SLOWMO | Optional Playwright slow-motion delay in milliseconds (default 0). | no | tududi | tests | e2e/playwright.config.ts:7 | no | e2e/playwright.config.ts:7 | `[{"where": "script", "at": "package.json:16", "how": "literal"}]` |  |
| EMAIL_FROM_ADDRESS | Configuration variable EMAIL_FROM_ADDRESS read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:93 | no |  | `[{"where": "template", "at": ".env.example:97", "how": "literal"}, {"where": "template", "at": "backend/.env.example:37", "how": "literal"}]` | outgoing SMTP email |
| EMAIL_FROM_NAME | Configuration variable EMAIL_FROM_NAME read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:94 | no | backend/config/config.js:94 | `[{"where": "template", "at": ".env.example:98", "how": "literal"}, {"where": "template", "at": "backend/.env.example:38", "how": "literal"}]` | outgoing SMTP email |
| EMAIL_SMTP_HOST | Configuration variable EMAIL_SMTP_HOST read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:82 | no |  | `[{"where": "template", "at": ".env.example:94", "how": "literal"}, {"where": "template", "at": "backend/.env.example:32", "how": "literal"}]` | outgoing SMTP email |
| EMAIL_SMTP_PASSWORD | Configuration variable EMAIL_SMTP_PASSWORD read by backend/config/config.js. | yes | tududi | starts | backend/config/config.js:89 | no |  | `[{"where": "template", "at": ".env.example:102", "how": "literal"}, {"where": "template", "at": "backend/.env.example:36", "how": "literal"}]` | outgoing SMTP email |
| EMAIL_SMTP_PORT | Configuration variable EMAIL_SMTP_PORT read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:83, backend/config/config.js:84 | no | backend/config/config.js:83 | `[{"where": "template", "at": ".env.example:95", "how": "literal"}, {"where": "template", "at": "backend/.env.example:33", "how": "literal"}]` | outgoing SMTP email |
| EMAIL_SMTP_SECURE | Configuration variable EMAIL_SMTP_SECURE read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:86 | no | backend/config/config.js:86 | `[{"where": "template", "at": ".env.example:96", "how": "literal"}, {"where": "template", "at": "backend/.env.example:34", "how": "literal"}]` | outgoing SMTP email |
| EMAIL_SMTP_USERNAME | Configuration variable EMAIL_SMTP_USERNAME read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:88 | no |  | `[{"where": "template", "at": ".env.example:101", "how": "literal"}, {"where": "template", "at": "backend/.env.example:35", "how": "literal"}]` | outgoing SMTP email |
| ENABLE_EMAIL | Configuration variable ENABLE_EMAIL read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:80 | no | backend/config/config.js:80 | `[{"where": "template", "at": ".env.example:93", "how": "literal"}, {"where": "template", "at": "backend/.env.example:31", "how": "literal"}]` | outgoing SMTP email |
| ENCRYPTION_KEY | Key encrypting stored CalDAV remote credentials (falls back to SECRET_KEY or session secret). | yes | tududi | starts | backend/config/config.js:406 | no |  | `[{"where": "template", "at": ".env.example:175", "how": "literal"}, {"where": "template", "at": "backend/.env.example:202", "how": "literal"}]` |  |
| FILE_UPLOAD_LIMIT_MB | Maximum upload and JSON body size in megabytes (default 10). | no | tududi | starts | backend/config/config.js:357, backend/config/config.js:358 | no | backend/config/config.js:357 | `[{"where": "template", "at": ".env.example:70", "how": "literal"}]` |  |
| FRONTEND_HOST | Host interface for webpack-dev-server (default 0.0.0.0). | no | tududi | builds, starts | webpack.config.js:25 | no | webpack.config.js:25 |  |  |
| FRONTEND_ORIGIN | Origin rewritten onto CORS and cookies by webpack-dev-server proxy. | no | tududi | builds, starts | webpack.config.js:28 | no | webpack.config.js:28 |  |  |
| FRONTEND_PORT | Port for webpack-dev-server (default 8080). | no | tududi | builds, starts | webpack.config.js:24 | no | webpack.config.js:24 |  |  |
| FRONTEND_URL | Public URL of the frontend used in email links and redirects (default http://localhost:8080). | no | tududi | starts | backend/config/config.js:273, backend/config/config.js:310, backend/config/hostedConfig.js:28 | no | backend/config/config.js:273 | `[{"where": "template", "at": "backend/.env.example:22", "how": "literal"}]` |  |
| GOOGLE_CLIENT_ID | Configuration variable GOOGLE_CLIENT_ID read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:20 | no |  | `[{"where": "template", "at": ".env.example:209", "how": "empty"}]` | unused Google OAuth config |
| GOOGLE_CLIENT_SECRET | Configuration variable GOOGLE_CLIENT_SECRET read by backend/config/config.js. | yes | tududi | starts | backend/config/config.js:21 | no |  | `[{"where": "template", "at": ".env.example:210", "how": "empty"}]` | unused Google OAuth config |
| GOOGLE_REDIRECT_URI | Configuration variable GOOGLE_REDIRECT_URI read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:23 | no | backend/config/config.js:23 | `[{"where": "template", "at": ".env.example:211", "how": "literal"}]` | unused Google OAuth config |
| HOST | Network interface the Express server binds to (default 0.0.0.0, or 127.0.0.1 in test). | no | tududi | starts | backend/config/config.js:324 | no | backend/config/config.js:324 | `[{"where": "template", "at": "backend/.env.example:3", "how": "literal"}]` |  |
| INVITE_TOKEN_EXPIRY_HOURS | Hours before member invitation links expire (default 168). | no | tududi | starts | backend/config/config.js:116, backend/config/config.js:117 | no | backend/config/config.js:116 | `[{"where": "template", "at": "backend/.env.example:46", "how": "literal"}]` |  |
| LEMONSQUEEZY_API_BASE | Configuration variable LEMONSQUEEZY_API_BASE read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:194 | no | backend/config/config.js:194 |  | Lemon Squeezy hosted billing |
| LEMONSQUEEZY_API_KEY | Configuration variable LEMONSQUEEZY_API_KEY read by backend/config/config.js. | yes | tududi | starts | backend/config/config.js:191, backend/config/config.js:223 | no |  | `[{"where": "template", "at": "backend/.env.example:88", "how": "literal"}]` | Lemon Squeezy hosted billing |
| LEMONSQUEEZY_STORE_ID | Configuration variable LEMONSQUEEZY_STORE_ID read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:192 | no |  | `[{"where": "template", "at": "backend/.env.example:89", "how": "literal"}]` | Lemon Squeezy hosted billing |
| LEMONSQUEEZY_TEAM_VARIANTS_JSON | Configuration variable LEMONSQUEEZY_TEAM_VARIANTS_JSON read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:199 | no |  | `[{"where": "template", "at": "backend/.env.example:93", "how": "literal"}]` | Lemon Squeezy hosted billing |
| LEMONSQUEEZY_VARIANT_PRO_ANNUAL | Configuration variable LEMONSQUEEZY_VARIANT_PRO_ANNUAL read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:197 | no |  | `[{"where": "template", "at": "backend/.env.example:92", "how": "literal"}]` | Lemon Squeezy hosted billing |
| LEMONSQUEEZY_VARIANT_PRO_MONTHLY | Configuration variable LEMONSQUEEZY_VARIANT_PRO_MONTHLY read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:196 | no |  | `[{"where": "template", "at": "backend/.env.example:91", "how": "literal"}]` | Lemon Squeezy hosted billing |
| LEMONSQUEEZY_WEBHOOK_SECRET | Configuration variable LEMONSQUEEZY_WEBHOOK_SECRET read by backend/config/config.js. | yes | tududi | starts | backend/config/config.js:193 | no |  | `[{"where": "template", "at": "backend/.env.example:90", "how": "literal"}]` | Lemon Squeezy hosted billing |
| LLM_API_KEY | Configuration variable LLM_API_KEY read by backend/modules/ai-assistant/service.js. | yes | tududi | starts | backend/modules/ai-assistant/service.js:57 | no |  | `[{"where": "template", "at": ".env.example:201", "how": "literal"}]` | AI assistant completions |
| LLM_BASE_URL | Configuration variable LLM_BASE_URL read by backend/modules/ai-assistant/service.js. | no | tududi | starts | backend/modules/ai-assistant/service.js:58 | no |  | `[{"where": "template", "at": ".env.example:202", "how": "literal"}]` | AI assistant completions |
| LLM_DISABLE_THINKING | Configuration variable LLM_DISABLE_THINKING read by backend/modules/ai-assistant/service.js. | no | tududi | starts | backend/modules/ai-assistant/service.js:146 | no | backend/modules/ai-assistant/service.js:146 |  | AI assistant completions |
| LLM_MAX_TOKENS_DAILY_BRIEF | Maximum completion tokens override for daily brief. | no | tududi | starts | backend/modules/ai-assistant/service.js:561 | no | backend/modules/ai-assistant/service.js:561 |  | AI assistant completions |
| LLM_MAX_TOKENS_DAY_PLAN | Maximum completion tokens override for day plan. | no | tududi | starts | backend/modules/daily-plan/ai.js:319 | no | backend/modules/daily-plan/ai.js:319 |  | AI assistant completions |
| LLM_MAX_TOKENS_ESTIMATES | Maximum completion tokens override for estimates. | no | tududi | starts | backend/modules/daily-plan/ai.js:431 | no | backend/modules/daily-plan/ai.js:431 |  | AI assistant completions |
| LLM_MAX_TOKENS_PROJECT_INSIGHTS | Maximum completion tokens override for project insights. | no | tududi | starts | backend/modules/ai-assistant/service.js:965 | no | backend/modules/ai-assistant/service.js:965 |  | AI assistant completions |
| LLM_MAX_TOKENS_TASK_INSIGHTS | Maximum completion tokens override for task insights. | no | tududi | starts | backend/modules/ai-assistant/service.js:798 | no | backend/modules/ai-assistant/service.js:798 |  | AI assistant completions |
| LLM_MAX_TOKENS_WRAP_UP | Maximum completion tokens override for wrap up. | no | tududi | starts | backend/modules/daily-plan/ai.js:554 | no | backend/modules/daily-plan/ai.js:554 |  | AI assistant completions |
| LLM_MODEL | Configuration variable LLM_MODEL read by backend/modules/ai-assistant/service.js. | no | tududi | starts | backend/modules/ai-assistant/service.js:59 | no | backend/modules/ai-assistant/service.js:59 | `[{"where": "template", "at": ".env.example:203", "how": "literal"}]` | AI assistant completions |
| LOG_FORMAT | Pino output format (json or pretty). | no | tududi | starts | backend/services/logService.js:12 | no | backend/services/logService.js:12 | `[{"where": "template", "at": "backend/.env.example:51", "how": "literal"}]` |  |
| LOG_LEVEL | Pino logger level (default info, silent in test). | no | tududi | starts | backend/services/logService.js:9 | no | backend/services/logService.js:9 | `[{"where": "template", "at": "backend/.env.example:52", "how": "literal"}]` |  |
| MARKETPLACE_API_KEY | Configuration variable MARKETPLACE_API_KEY read by backend/config/config.js. | yes | tududi | starts | backend/config/config.js:399 | no | backend/config/config.js:399 | `[{"where": "template", "at": ".env.example:220", "how": "literal"}, {"where": "template", "at": "backend/.env.example:214", "how": "literal"}]` | remote project templates marketplace |
| MARKETPLACE_URL | Configuration variable MARKETPLACE_URL read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:398 | no | backend/config/config.js:398 | `[{"where": "template", "at": ".env.example:219", "how": "literal"}, {"where": "template", "at": "backend/.env.example:213", "how": "literal"}]` | remote project templates marketplace |
| MAX_TEMPLATES_PER_USER | Maximum templates per user (default 50). | no | tududi | starts | backend/config/config.js:401, backend/config/config.js:402 | no | backend/config/config.js:401 | `[{"where": "template", "at": ".env.example:218", "how": "literal"}, {"where": "template", "at": "backend/.env.example:210", "how": "literal"}]` |  |
| MCP_SERVER_NAME | Configuration variable MCP_SERVER_NAME read by backend/modules/mcp/httpTransport.js. | no | tududi | starts | backend/modules/mcp/httpTransport.js:28, backend/modules/mcp/server.js:54 | no | backend/modules/mcp/httpTransport.js:28 |  | MCP server identity |
| MCP_SERVER_VERSION | Configuration variable MCP_SERVER_VERSION read by backend/modules/mcp/httpTransport.js. | no | tududi | starts | backend/modules/mcp/httpTransport.js:29, backend/modules/mcp/server.js:55 | no | backend/modules/mcp/httpTransport.js:29 |  | MCP server identity |
| MEMBER_SIGN_IN_LINK_EXPIRY_HOURS | Hours before member sign-in links expire (default 24). | no | tududi | starts | backend/config/config.js:121, backend/config/config.js:122 | no | backend/config/config.js:121 | `[{"where": "template", "at": "backend/.env.example:48", "how": "literal"}]` |  |
| NODE_ENV | Runtime environment ('production', 'development', or 'test'); backend exits if unset or invalid. | no | tududi | builds, prepares, starts, tests | babel.config.js:8, backend/app.js:273, backend/config/config.js:4, backend/config/config.js:5, backend/config/config.js:6, backend/config/config.js:14 | yes |  | `[{"where": "template", "at": "backend/.env.example:1", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile:126", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:57", "how": "literal"}, {"where": "script", "at": "backend/cmd/start-dev.sh:14", "how": "literal"}]` |  |
| OIDC_ACCESS_TOKEN_AUDIENCE | Configuration variable OIDC_ACCESS_TOKEN_AUDIENCE read by backend/modules/oidc/service.js. | no | tududi | starts | backend/modules/oidc/service.js:222 | no |  | `[{"where": "template", "at": ".env.example:157", "how": "empty"}]` | OpenID Connect SSO |
| OIDC_ADMIN_EMAIL_DOMAINS | Configuration variable OIDC_ADMIN_EMAIL_DOMAINS read by backend/modules/oidc/providerConfig.js. | no | tududi | starts | backend/modules/oidc/providerConfig.js:89 | no |  | `[{"where": "template", "at": ".env.example:152", "how": "literal"}, {"where": "template", "at": "backend/.env.example:186", "how": "literal"}]` | OpenID Connect SSO |
| OIDC_AUTO_PROVISION | Configuration variable OIDC_AUTO_PROVISION read by backend/modules/oidc/providerConfig.js. | no | tududi | starts | backend/modules/oidc/providerConfig.js:87 | no | backend/modules/oidc/providerConfig.js:87 | `[{"where": "template", "at": ".env.example:151", "how": "literal"}, {"where": "template", "at": "backend/.env.example:185", "how": "literal"}]` | OpenID Connect SSO |
| OIDC_CLIENT_ID | Configuration variable OIDC_CLIENT_ID read by backend/modules/oidc/providerConfig.js. | no | tududi | starts | backend/modules/oidc/providerConfig.js:84 | no |  | `[{"where": "template", "at": ".env.example:148", "how": "literal"}, {"where": "template", "at": "backend/.env.example:182", "how": "literal"}]` | OpenID Connect SSO |
| OIDC_CLIENT_SECRET | Configuration variable OIDC_CLIENT_SECRET read by backend/modules/oidc/providerConfig.js. | yes | tududi | starts | backend/modules/oidc/providerConfig.js:85 | no |  | `[{"where": "template", "at": ".env.example:149", "how": "literal"}, {"where": "template", "at": "backend/.env.example:183", "how": "literal"}]` | OpenID Connect SSO |
| OIDC_ENABLED | Configuration variable OIDC_ENABLED read by backend/middleware/auth.js. | no | tududi | starts | backend/middleware/auth.js:20, backend/middleware/auth.js:87, backend/modules/auth/service.js:293, backend/modules/oauth/protectedResource.js:13, backend/modules/oidc/configService.js:98, backend/modules/oidc/providerConfig.js:29 | no | backend/middleware/auth.js:20 | `[{"where": "template", "at": ".env.example:133", "how": "literal"}, {"where": "template", "at": "backend/.env.example:170", "how": "literal"}]` | OpenID Connect SSO |
| OIDC_ISSUER_URL | Configuration variable OIDC_ISSUER_URL read by backend/modules/oauth/protectedResource.js. | no | tududi | starts | backend/modules/oauth/protectedResource.js:10, backend/modules/oidc/providerConfig.js:83, backend/modules/oidc/service.js:203 | no |  | `[{"where": "template", "at": ".env.example:147", "how": "literal"}, {"where": "template", "at": "backend/.env.example:181", "how": "literal"}]` | OpenID Connect SSO |
| OIDC_PROVIDER_NAME | Configuration variable OIDC_PROVIDER_NAME read by backend/modules/oidc/providerConfig.js. | no | tududi | starts | backend/modules/oidc/providerConfig.js:79, backend/modules/oidc/providerConfig.js:82 | no |  | `[{"where": "template", "at": ".env.example:145", "how": "literal"}, {"where": "template", "at": "backend/.env.example:179", "how": "literal"}]` | OpenID Connect SSO |
| OIDC_PROVIDER_SLUG | Configuration variable OIDC_PROVIDER_SLUG read by backend/modules/oidc/providerConfig.js. | no | tududi | starts | backend/modules/oidc/providerConfig.js:81 | no | backend/modules/oidc/providerConfig.js:81 | `[{"where": "template", "at": ".env.example:146", "how": "literal"}, {"where": "template", "at": "backend/.env.example:180", "how": "literal"}]` | OpenID Connect SSO |
| OIDC_SCOPE | Configuration variable OIDC_SCOPE read by backend/modules/oidc/providerConfig.js. | no | tududi | starts | backend/modules/oidc/providerConfig.js:86 | no | backend/modules/oidc/providerConfig.js:86 | `[{"where": "template", "at": ".env.example:150", "how": "literal"}, {"where": "template", "at": "backend/.env.example:184", "how": "literal"}]` | OpenID Connect SSO |
| OIDC_TRUST_UNVERIFIED_EMAIL | Configuration variable OIDC_TRUST_UNVERIFIED_EMAIL read by backend/modules/oidc/providerConfig.js. | no | tududi | starts | backend/modules/oidc/providerConfig.js:92 | no |  | `[{"where": "template", "at": ".env.example:155", "how": "literal"}]` | OpenID Connect SSO |
| OPENAI_API_KEY | Configuration variable OPENAI_API_KEY read by backend/modules/ai-assistant/service.js. | yes | tududi | starts | backend/modules/ai-assistant/service.js:57 | no |  |  | AI assistant completions |
| OPENAI_BASE_URL | Configuration variable OPENAI_BASE_URL read by backend/modules/ai-assistant/service.js. | no | tududi | starts | backend/modules/ai-assistant/service.js:58 | no |  |  | AI assistant completions |
| PADDLE_API_BASE | Configuration variable PADDLE_API_BASE read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:209 | no | backend/config/config.js:209 |  | Paddle hosted billing |
| PADDLE_API_KEY | Configuration variable PADDLE_API_KEY read by backend/config/config.js. | yes | tududi | starts | backend/config/config.js:203, backend/config/config.js:221 | no |  | `[{"where": "template", "at": "backend/.env.example:83", "how": "literal"}]` | Paddle hosted billing |
| PADDLE_CLIENT_TOKEN | Configuration variable PADDLE_CLIENT_TOKEN read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:205 | no |  | `[{"where": "template", "at": "backend/.env.example:84", "how": "literal"}]` | Paddle hosted billing |
| PADDLE_ENVIRONMENT | Configuration variable PADDLE_ENVIRONMENT read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:208 | no | backend/config/config.js:208 | `[{"where": "template", "at": "backend/.env.example:87", "how": "literal"}]` | Paddle hosted billing |
| PADDLE_PRICES_JSON | Configuration variable PADDLE_PRICES_JSON read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:212 | no |  | `[{"where": "template", "at": "backend/.env.example:86", "how": "literal"}]` | Paddle hosted billing |
| PADDLE_WEBHOOK_SECRET | Configuration variable PADDLE_WEBHOOK_SECRET read by backend/config/config.js. | yes | tududi | starts | backend/config/config.js:206 | no |  | `[{"where": "template", "at": "backend/.env.example:85", "how": "literal"}]` | Paddle hosted billing |
| PASSWORD_AUTH_ENABLED | Enables or disables email/password login and registration (default true). | no | tududi | starts | backend/config/authConfig.js:4 | no | backend/config/authConfig.js:4 | `[{"where": "template", "at": ".env.example:142", "how": "literal"}, {"where": "template", "at": "backend/.env.example:176", "how": "literal"}]` |  |
| PASSWORD_RESET_TOKEN_EXPIRY_MINUTES | Minutes before password reset links expire (default 60). | no | tududi | starts | backend/config/config.js:111, backend/config/config.js:112 | no | backend/config/config.js:111 | `[{"where": "template", "at": "backend/.env.example:44", "how": "literal"}]` |  |
| PORT | TCP port the Express server listens on (default 3002). | no | tududi | starts | backend/config/config.js:326 | no | backend/config/config.js:326 | `[{"where": "template", "at": "backend/.env.example:4", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile:127", "how": "literal"}, {"where": "script", "at": "backend/cmd/start-dev.sh:14", "how": "literal"}]` |  |
| PROJECT_TEMPLATES_ENABLED | Enables or disables project templates feature (default true). | no | tududi | starts | backend/config/config.js:400 | no | backend/config/config.js:400 | `[{"where": "template", "at": ".env.example:217", "how": "literal"}, {"where": "template", "at": "backend/.env.example:209", "how": "literal"}]` |  |
| RATE_LIMITING_ENABLED | Configuration variable RATE_LIMITING_ENABLED read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:423 | no | backend/config/config.js:423 | `[{"where": "template", "at": ".env.example:233", "how": "literal"}]` | HTTP rate limiting |
| RATE_LIMIT_API_KEY_MAX | Override for rate-limiter setting RATE_LIMIT_API_KEY_MAX in backend/config/config.js. | no | tududi | starts | backend/config/config.js:519 | no | backend/config/config.js:519 | `[{"where": "template", "at": ".env.example:245", "how": "literal"}]` | HTTP rate limiting |
| RATE_LIMIT_API_KEY_WINDOW_MS | Override for rate-limiter setting RATE_LIMIT_API_KEY_WINDOW_MS in backend/config/config.js. | no | tududi | starts | backend/config/config.js:517 | no | backend/config/config.js:517 | `[{"where": "template", "at": ".env.example:244", "how": "literal"}]` | HTTP rate limiting |
| RATE_LIMIT_API_MAX | Override for rate-limiter setting RATE_LIMIT_API_MAX in backend/config/config.js. | no | tududi | starts | backend/config/config.js:474 | no | backend/config/config.js:474 | `[{"where": "template", "at": ".env.example:239", "how": "literal"}]` | HTTP rate limiting |
| RATE_LIMIT_API_WINDOW_MS | Override for rate-limiter setting RATE_LIMIT_API_WINDOW_MS in backend/config/config.js. | no | tududi | starts | backend/config/config.js:472 | no | backend/config/config.js:472 | `[{"where": "template", "at": ".env.example:238", "how": "literal"}]` | HTTP rate limiting |
| RATE_LIMIT_AUTH_API_MAX | Override for rate-limiter setting RATE_LIMIT_AUTH_API_MAX in backend/config/config.js. | no | tududi | starts | backend/config/config.js:482 | no | backend/config/config.js:482 | `[{"where": "template", "at": ".env.example:241", "how": "literal"}]` | HTTP rate limiting |
| RATE_LIMIT_AUTH_API_WINDOW_MS | Override for rate-limiter setting RATE_LIMIT_AUTH_API_WINDOW_MS in backend/config/config.js. | no | tududi | starts | backend/config/config.js:480 | no | backend/config/config.js:480 | `[{"where": "template", "at": ".env.example:240", "how": "literal"}]` | HTTP rate limiting |
| RATE_LIMIT_AUTH_EMAIL_MAX | Override for rate-limiter setting RATE_LIMIT_AUTH_EMAIL_MAX in backend/config/config.js. | no | tududi | starts | backend/config/config.js:452 | no | backend/config/config.js:452 |  | HTTP rate limiting |
| RATE_LIMIT_AUTH_EMAIL_WINDOW_MS | Override for rate-limiter setting RATE_LIMIT_AUTH_EMAIL_WINDOW_MS in backend/config/config.js. | no | tududi | starts | backend/config/config.js:450 | no | backend/config/config.js:450 |  | HTTP rate limiting |
| RATE_LIMIT_AUTH_MAX | Override for rate-limiter setting RATE_LIMIT_AUTH_MAX in backend/config/config.js. | no | tududi | starts | backend/config/config.js:431 | no | backend/config/config.js:431 | `[{"where": "template", "at": ".env.example:235", "how": "literal"}]` | HTTP rate limiting |
| RATE_LIMIT_AUTH_WINDOW_MS | Override for rate-limiter setting RATE_LIMIT_AUTH_WINDOW_MS in backend/config/config.js. | no | tududi | starts | backend/config/config.js:429 | no | backend/config/config.js:429 | `[{"where": "template", "at": ".env.example:234", "how": "literal"}]` | HTTP rate limiting |
| RATE_LIMIT_BEARER_FAILURE_MAX | Override for rate-limiter setting RATE_LIMIT_BEARER_FAILURE_MAX in backend/config/config.js. | no | tududi | starts | backend/config/config.js:487 | no | backend/config/config.js:487 | `[{"where": "template", "at": ".env.example:246", "how": "literal"}]` | HTTP rate limiting |
| RATE_LIMIT_CALDAV_AUTH_MAX | Override for rate-limiter setting RATE_LIMIT_CALDAV_AUTH_MAX in backend/config/config.js. | no | tududi | starts | backend/config/config.js:466 | no | backend/config/config.js:466 |  | HTTP rate limiting |
| RATE_LIMIT_CREATE_MAX | Override for rate-limiter setting RATE_LIMIT_CREATE_MAX in backend/config/config.js. | no | tududi | starts | backend/config/config.js:511 | no | backend/config/config.js:511 | `[{"where": "template", "at": ".env.example:243", "how": "literal"}]` | HTTP rate limiting |
| RATE_LIMIT_CREATE_WINDOW_MS | Override for rate-limiter setting RATE_LIMIT_CREATE_WINDOW_MS in backend/config/config.js. | no | tududi | starts | backend/config/config.js:509 | no | backend/config/config.js:509 | `[{"where": "template", "at": ".env.example:242", "how": "literal"}]` | HTTP rate limiting |
| RATE_LIMIT_PASSWORD_CONFIRM_MAX | Override for rate-limiter setting RATE_LIMIT_PASSWORD_CONFIRM_MAX in backend/config/config.js. | no | tududi | starts | backend/config/config.js:495 | no | backend/config/config.js:495 | `[{"where": "template", "at": ".env.example:248", "how": "literal"}]` | HTTP rate limiting |
| RATE_LIMIT_PASSWORD_CONFIRM_WINDOW_MS | Override for rate-limiter setting RATE_LIMIT_PASSWORD_CONFIRM_WINDOW_MS in backend/config/config.js. | no | tududi | starts | backend/config/config.js:493 | no | backend/config/config.js:493 | `[{"where": "template", "at": ".env.example:247", "how": "literal"}]` | HTTP rate limiting |
| RATE_LIMIT_SIGNUP_MAX | Override for rate-limiter setting RATE_LIMIT_SIGNUP_MAX in backend/config/config.js. | no | tududi | starts | backend/config/config.js:461 | no | backend/config/config.js:461 | `[{"where": "template", "at": "backend/.env.example:73", "how": "literal"}]` | HTTP rate limiting |
| RATE_LIMIT_SIGNUP_WINDOW_MS | Override for rate-limiter setting RATE_LIMIT_SIGNUP_WINDOW_MS in backend/config/config.js. | no | tududi | starts | backend/config/config.js:459 | no | backend/config/config.js:459 |  | HTTP rate limiting |
| RATE_LIMIT_SIGN_IN_LINK_MAX | Override for rate-limiter setting RATE_LIMIT_SIGN_IN_LINK_MAX in backend/config/config.js. | no | tududi | starts | backend/config/config.js:442 | no | backend/config/config.js:442 | `[{"where": "template", "at": ".env.example:237", "how": "literal"}]` | HTTP rate limiting |
| RATE_LIMIT_SIGN_IN_LINK_WINDOW_MS | Override for rate-limiter setting RATE_LIMIT_SIGN_IN_LINK_WINDOW_MS in backend/config/config.js. | no | tududi | starts | backend/config/config.js:440 | no | backend/config/config.js:440 | `[{"where": "template", "at": ".env.example:236", "how": "literal"}]` | HTTP rate limiting |
| RATE_LIMIT_UPLOADS_MAX | Override for rate-limiter setting RATE_LIMIT_UPLOADS_MAX in backend/config/config.js. | no | tududi | starts | backend/config/config.js:503 | no | backend/config/config.js:503 | `[{"where": "template", "at": ".env.example:250", "how": "literal"}]` | HTTP rate limiting |
| RATE_LIMIT_UPLOADS_WINDOW_MS | Override for rate-limiter setting RATE_LIMIT_UPLOADS_WINDOW_MS in backend/config/config.js. | no | tududi | starts | backend/config/config.js:501 | no | backend/config/config.js:501 | `[{"where": "template", "at": ".env.example:249", "how": "literal"}]` | HTTP rate limiting |
| RATE_LIMIT_WAITLIST_MAX | Override for rate-limiter setting RATE_LIMIT_WAITLIST_MAX in backend/config/config.js. | no | tududi | starts | backend/config/config.js:529 | no | backend/config/config.js:529 |  | HTTP rate limiting |
| RATE_LIMIT_WAITLIST_WINDOW_MS | Override for rate-limiter setting RATE_LIMIT_WAITLIST_WINDOW_MS in backend/config/config.js. | no | tududi | starts | backend/config/config.js:527 | no | backend/config/config.js:527 |  | HTTP rate limiting |
| REGISTRATION_MX_CHECK | Enables DNS MX lookup on registration emails (default true outside test). | no | tududi | starts | backend/config/config.js:105, backend/config/config.js:106 | no | backend/config/config.js:105 | `[{"where": "template", "at": ".env.example:105", "how": "literal"}, {"where": "template", "at": "backend/.env.example:42", "how": "literal"}]` |  |
| REGISTRATION_TOKEN_EXPIRY_HOURS | Hours before email verification links expire (default 24). | no | tududi | starts | backend/config/config.js:99, backend/config/config.js:100 | no | backend/config/config.js:99 | `[{"where": "template", "at": ".env.example:103", "how": "literal"}, {"where": "template", "at": "backend/.env.example:40", "how": "literal"}]` |  |
| SECRET_KEY | Legacy fallback encryption key for stored CalDAV credentials. | yes | tududi | starts | backend/config/config.js:409 | no |  |  |  |
| STRIPE_API_VERSION | Configuration variable STRIPE_API_VERSION read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:182 | no | backend/config/config.js:182 |  | Stripe hosted billing |
| STRIPE_PRICE_PRO_ANNUAL | Configuration variable STRIPE_PRICE_PRO_ANNUAL read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:185 | no |  | `[{"where": "template", "at": "backend/.env.example:97", "how": "literal"}]` | Stripe hosted billing |
| STRIPE_PRICE_PRO_MONTHLY | Configuration variable STRIPE_PRICE_PRO_MONTHLY read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:184 | no |  | `[{"where": "template", "at": "backend/.env.example:96", "how": "literal"}]` | Stripe hosted billing |
| STRIPE_SECRET_KEY | Configuration variable STRIPE_SECRET_KEY read by backend/config/config.js. | yes | tududi | starts | backend/config/config.js:180, backend/config/config.js:224 | no |  | `[{"where": "template", "at": "backend/.env.example:94", "how": "literal"}]` | Stripe hosted billing |
| STRIPE_TEAM_PRICES_JSON | Configuration variable STRIPE_TEAM_PRICES_JSON read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:187 | no |  | `[{"where": "template", "at": "backend/.env.example:98", "how": "literal"}]` | Stripe hosted billing |
| STRIPE_WEBHOOK_SECRET | Configuration variable STRIPE_WEBHOOK_SECRET read by backend/config/config.js. | yes | tududi | starts | backend/config/config.js:181 | no |  | `[{"where": "template", "at": "backend/.env.example:95", "how": "literal"}]` | Stripe hosted billing |
| SWAGGER_ENABLED | Enables or disables Swagger UI at /api-docs (default true in code, false in Dockerfile). | no | tududi | starts | backend/config/config.js:363 | no | backend/config/config.js:363 | `[{"where": "template", "at": ".env.example:227", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile:137", "how": "literal"}]` |  |
| TELEGRAM_ENABLED | Master switch enabling Telegram bot polling, notifications, and routes. | no | tududi | starts, tests | backend/config/config.js:152 | no | backend/config/config.js:152 | `[{"where": "template", "at": ".env.example:114", "how": "literal"}, {"where": "template", "at": "backend/.env.example:58", "how": "literal"}]` | Telegram bot integration |
| TELEGRAM_POLL_CONCURRENCY | Maximum concurrent Telegram user polls (default 10). | no | tududi | starts | backend/modules/telegram/telegramPoller.js:530 | no | backend/modules/telegram/telegramPoller.js:530 | `[{"where": "template", "at": "backend/.env.example:60", "how": "literal"}]` | Telegram bot integration |
| TUDUDI_AI_MODEL | Configuration variable TUDUDI_AI_MODEL read by backend/modules/ai-assistant/service.js. | no | tududi | starts | backend/modules/ai-assistant/service.js:59 | no | backend/modules/ai-assistant/service.js:59 |  | AI assistant completions |
| TUDUDI_ALLOWED_ORIGINS | Comma-separated CORS allowed origins. | no | tududi | starts | backend/config/config.js:126, backend/config/config.js:127, backend/config/hostedConfig.js:23 | no | backend/config/config.js:126 | `[{"where": "template", "at": ".env.example:29", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile:128", "how": "literal"}]` |  |
| TUDUDI_ALLOW_DIALECT_SWITCH | Bypasses the 1.x SQLite leftover database startup guard when 'true'. | no | tududi | starts | backend/config/legacySqlite.js:26 | no | backend/config/legacySqlite.js:26 |  |  |
| TUDUDI_API_TOKEN | Personal API token (tt_*) required by the standalone stdio MCP server. | yes | tududi | starts | backend/modules/mcp/server.js:22 | no |  |  | standalone stdio MCP server |
| TUDUDI_BACKUP_PATH | Directory path storing per-user gzipped JSON backups. | no | tududi | starts | backend/config/config.js:354 | no | backend/config/config.js:354 | `[{"where": "template", "at": "backend/.env.example:217", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile:136", "how": "literal"}]` |  |
| TUDUDI_BASE_PATH | Optional URL subpath prefix baked into Webpack HTML and frontend API paths (e.g. reverse proxy subpath). | no | tududi | builds, starts | frontend/config/paths.ts:13, webpack.config.js:99, webpack.config.js:111 | no | frontend/config/paths.ts:13 |  |  |
| TUDUDI_BLOG_HOSTS | Configuration variable TUDUDI_BLOG_HOSTS read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:59, backend/config/config.js:283 | no | backend/config/config.js:59 | `[{"where": "template", "at": "backend/.env.example:119", "how": "literal"}]` | dedicated blog host |
| TUDUDI_BLOG_URL | Configuration variable TUDUDI_BLOG_URL read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:56, backend/config/config.js:57 | no | backend/config/config.js:57 | `[{"where": "template", "at": "backend/.env.example:120", "how": "literal"}]` | dedicated blog host |
| TUDUDI_DELETE_EXPIRED_TRIALS | Configuration variable TUDUDI_DELETE_EXPIRED_TRIALS read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:169 | no | backend/config/config.js:169 | `[{"where": "template", "at": "backend/.env.example:71", "how": "literal"}]` | hosted trial expiration cleanup |
| TUDUDI_DEMO_EMAIL | Configuration variable TUDUDI_DEMO_EMAIL read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:244 | no | backend/config/config.js:244 | `[{"where": "template", "at": "backend/.env.example:102", "how": "literal"}]` | public demo sandbox |
| TUDUDI_DEMO_ENABLED | Configuration variable TUDUDI_DEMO_ENABLED read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:243 | no | backend/config/config.js:243 | `[{"where": "template", "at": "backend/.env.example:101", "how": "literal"}]` | public demo sandbox |
| TUDUDI_DEMO_PASSWORD | Configuration variable TUDUDI_DEMO_PASSWORD read by backend/config/config.js. | yes | tududi | starts | backend/config/config.js:245 | no | backend/config/config.js:245 | `[{"where": "template", "at": "backend/.env.example:103", "how": "empty"}]` | public demo sandbox |
| TUDUDI_DEMO_RESET_MINUTES | Configuration variable TUDUDI_DEMO_RESET_MINUTES read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:246, backend/config/config.js:247 | no | backend/config/config.js:246 | `[{"where": "template", "at": "backend/.env.example:104", "how": "literal"}]` | public demo sandbox |
| TUDUDI_HOSTED_EXEMPT_ADMINS | Configuration variable TUDUDI_HOSTED_EXEMPT_ADMINS read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:173 | no | backend/config/config.js:173 | `[{"where": "template", "at": "backend/.env.example:75", "how": "literal"}]` | hosted multi-tenant mode |
| TUDUDI_HOSTED_MODE | Configuration variable TUDUDI_HOSTED_MODE read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:159 | no | backend/config/config.js:159 | `[{"where": "template", "at": "backend/.env.example:66", "how": "literal"}]` | hosted multi-tenant mode |
| TUDUDI_LANDING_HOSTS | Configuration variable TUDUDI_LANDING_HOSTS read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:264, backend/config/config.js:270, backend/config/config.js:271 | no | backend/config/config.js:264 | `[{"where": "template", "at": "backend/.env.example:113", "how": "literal"}, {"where": "script", "at": "package.json:9", "how": "literal"}]` | marketing landing site |
| TUDUDI_LANDING_PRICING_JSON | Configuration variable TUDUDI_LANDING_PRICING_JSON read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:49 | no |  | `[{"where": "template", "at": "backend/.env.example:115", "how": "literal"}]` | marketing landing site |
| TUDUDI_LANDING_URL | Configuration variable TUDUDI_LANDING_URL read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:269 | no | backend/config/config.js:269 | `[{"where": "template", "at": "backend/.env.example:114", "how": "literal"}]` | marketing landing site |
| TUDUDI_OIDC_SECRET_ENCRYPTION_KEY | Primary encryption key for DB-stored OIDC client secrets, Apprise, AI keys, webhooks, and VAPID private keys. | yes | tududi | starts | backend/shared/crypto/secretCipher.js:21 | no |  | `[{"where": "template", "at": ".env.example:139", "how": "empty"}]` | OIDC and integration secret encryption |
| TUDUDI_PAST_DUE_GRACE_DAYS | Configuration variable TUDUDI_PAST_DUE_GRACE_DAYS read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:170, backend/config/config.js:171 | no | backend/config/config.js:170 | `[{"where": "template", "at": "backend/.env.example:74", "how": "literal"}]` | hosted past-due grace period |
| TUDUDI_PLANS_JSON | Configuration variable TUDUDI_PLANS_JSON read by backend/config/plans.js. | no | tududi | starts | backend/config/plans.js:153 | no | backend/config/plans.js:153 | `[{"where": "template", "at": "backend/.env.example:78", "how": "literal"}]` | custom hosted plan limits |
| TUDUDI_PRICING_JSON | Configuration variable TUDUDI_PRICING_JSON read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:48 | no | backend/config/config.js:48 |  | custom displayed pricing |
| TUDUDI_REQUIRE_SUBSCRIPTION | Configuration variable TUDUDI_REQUIRE_SUBSCRIPTION read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:178 | no | backend/config/config.js:178 | `[{"where": "template", "at": "backend/.env.example:77", "how": "literal"}]` | hosted subscription gate |
| TUDUDI_SESSION_SECRET | Secret signing Express session cookies and fallback key for encrypting stored secrets. | yes | tududi | starts | backend/config/config.js:333, backend/config/hostedConfig.js:13, backend/shared/crypto/secretCipher.js:26 | no | backend/config/config.js:333 | `[{"where": "template", "at": ".env.example:22", "how": "literal"}, {"where": "template", "at": "backend/.env.example:29", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile:129", "how": "empty"}]` |  |
| TUDUDI_TRIAL_DAYS | Configuration variable TUDUDI_TRIAL_DAYS read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:160, backend/config/config.js:161 | no | backend/config/config.js:160 | `[{"where": "template", "at": "backend/.env.example:68", "how": "literal"}]` | hosted trial lifecycle |
| TUDUDI_TRIAL_READ_ONLY_DAYS | Configuration variable TUDUDI_TRIAL_READ_ONLY_DAYS read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:165, backend/config/config.js:166 | no | backend/config/config.js:165 | `[{"where": "template", "at": "backend/.env.example:70", "how": "literal"}]` | hosted trial lifecycle |
| TUDUDI_TRUST_PROXY | Express trust proxy setting (false, true, hop count, or subnet). | no | tududi | starts | backend/config/config.js:367 | no | backend/config/config.js:367 | `[{"where": "template", "at": ".env.example:37", "how": "literal"}, {"where": "template", "at": "backend/.env.example:143", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile:132", "how": "literal"}]` |  |
| TUDUDI_UPLOAD_PATH | Directory path storing uploaded avatars, project images, and attachments. | no | tududi | starts | backend/config/config.js:349 | no | backend/config/config.js:349 | `[{"where": "template", "at": ".env.example:62", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile:135", "how": "literal"}]` |  |
| TUDUDI_USER_EMAIL | Initial administrator email created or ensured by backend/cmd/start.sh. | no | tududi | prepares, starts, tests | backend/config/config.js:301 | no |  | `[{"where": "template", "at": ".env.example:18", "how": "literal"}, {"where": "template", "at": "backend/.env.example:27", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile:130", "how": "empty"}]` |  |
| TUDUDI_USER_PASSWORD | Initial administrator password created by backend/cmd/start.sh. | yes | tududi | prepares, starts, tests | backend/config/config.js:328, backend/cmd/start.sh:28 | no |  | `[{"where": "template", "at": ".env.example:19", "how": "literal"}, {"where": "template", "at": "backend/.env.example:28", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile:131", "how": "empty"}]` |  |
| TUDUDI_VISIT_TRACKING | Enables or disables anonymous page-view tracking for the admin dashboard (default true). | no | tududi | starts | backend/config/config.js:294 | no | backend/config/config.js:294 | `[{"where": "template", "at": "backend/.env.example:124", "how": "literal"}]` |  |
| TURNSTILE_SECRET_KEY | Configuration variable TURNSTILE_SECRET_KEY read by backend/config/config.js. | yes | tududi | starts | backend/config/config.js:255 | no |  | `[{"where": "template", "at": "backend/.env.example:109", "how": "empty"}]` | Cloudflare Turnstile CAPTCHA |
| TURNSTILE_SITE_KEY | Configuration variable TURNSTILE_SITE_KEY read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:254 | no |  | `[{"where": "template", "at": "backend/.env.example:108", "how": "empty"}]` | Cloudflare Turnstile CAPTCHA |
| TURNSTILE_VERIFY_URL | Configuration variable TURNSTILE_VERIFY_URL read by backend/config/config.js. | no | tududi | starts | backend/config/config.js:256 | no | backend/config/config.js:256 |  | Cloudflare Turnstile CAPTCHA |
| UPGRADE_INSECURE_REQUESTS | Adds upgrade-insecure-requests directive to Helmet CSP when 'true'. | no | tududi | starts | backend/app.js:91 | no | backend/app.js:91 | `[{"where": "template", "at": ".env.example:48", "how": "literal"}, {"where": "template", "at": "backend/.env.example:166", "how": "literal"}]` |  |
| VAPID_PRIVATE_KEY | Configuration variable VAPID_PRIVATE_KEY read by backend/modules/push/vapid.js. | yes | tududi | starts | backend/modules/push/vapid.js:47 | no |  | `[{"where": "template", "at": ".env.example:120", "how": "empty"}]` | Web Push notifications |
| VAPID_PUBLIC_KEY | Configuration variable VAPID_PUBLIC_KEY read by backend/modules/push/vapid.js. | no | tududi | starts | backend/modules/push/vapid.js:47 | no |  | `[{"where": "template", "at": ".env.example:119", "how": "empty"}]` | Web Push notifications |
| VAPID_SUBJECT | Configuration variable VAPID_SUBJECT read by backend/modules/push/vapid.js. | no | tududi | starts | backend/modules/push/vapid.js:21 | no |  | `[{"where": "template", "at": ".env.example:122", "how": "literal"}]` | Web Push notifications |
| WAITLIST_MX_CHECK | Enables DNS MX lookup on waitlist signups (default true outside test). | no | tududi | starts | backend/config/config.js:234, backend/config/config.js:235 | no | backend/config/config.js:234 |  |  |
| APP_GID | Default build-time GID of the container app group. | no |  | builds, starts | scripts/docker-entrypoint.sh:9 | no | Dockerfile:52 | `[{"where": "dockerfile", "at": "Dockerfile:52", "how": "literal"}]` |  |
| APP_UID | Default build-time UID of the container app user. | no |  | builds, starts | scripts/docker-entrypoint.sh:8 | no | Dockerfile:51 | `[{"where": "dockerfile", "at": "Dockerfile:51", "how": "literal"}]` |  |
| BACKEND_HOST | Backend bind host used by the E2E test harness (default 127.0.0.1). | no | tududi | tests | e2e/bin/run-e2e.sh:8, e2e/bin/run-single-test.sh:20 | no | e2e/bin/run-e2e.sh:8 |  |  |
| BACKEND_PORT | Backend port used by the E2E test harness (default 3310). | no | tududi | tests | e2e/bin/run-e2e.sh:7, e2e/bin/run-single-test.sh:19 | no | e2e/bin/run-e2e.sh:7 |  |  |
| BACKUP_DIR | Destination directory for pg_dump archives in scripts/pg-backup.sh. | no |  | prepares | scripts/pg-backup.sh:13 | no | scripts/pg-backup.sh:13 |  | PostgreSQL backup script |
| BACKUP_KEEP_DAYS | Days of compressed pg_dump archives retained before pruning. | no |  | prepares | scripts/pg-backup.sh:14 | no | scripts/pg-backup.sh:14 | `[{"where": "template", "at": ".env.example:81", "how": "literal"}]` | PostgreSQL backup script |
| CI_DISPATCH_TOKEN | Fine-grained GitHub token dispatching and polling deploy runs on tududi/ci. | yes |  | release | .github/workflows/release.yml:126 | no |  | `[{"where": "ci", "at": ".github/workflows/release.yml:126", "how": "secret"}]` | hosted deployment dispatch |
| DEV_DB_PORT | Host port mapped to PostgreSQL in docker-compose.dev.yml (default 5432). | no |  | starts, tests | docker-compose.dev.yml:21 | no | docker-compose.dev.yml:21 |  |  |
| DISCORD_WEBHOOK_URL | Discord webhook URL receiving automated GitHub Release announcements. | yes |  | release | .github/workflows/docker-publish.yml:290 | no |  | `[{"where": "ci", "at": ".github/workflows/docker-publish.yml:290", "how": "secret"}]` | Discord release announcements |
| DOCKERHUB_TOKEN | Docker Hub access token used to push multi-arch images. | yes |  | release | .github/workflows/docker-publish.yml:129, .github/workflows/docker-publish.yml:194 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker-publish.yml:129", "how": "secret"}, {"where": "ci", "at": ".github/workflows/docker-publish.yml:194", "how": "secret"}]` |  |
| DOCKERHUB_USERNAME | Docker Hub account name used to publish chrisvel/tududi images. | no |  | release | .github/workflows/docker-publish.yml:128, .github/workflows/docker-publish.yml:193 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker-publish.yml:128", "how": "secret"}, {"where": "ci", "at": ".github/workflows/docker-publish.yml:193", "how": "secret"}]` |  |
| E2E_DATABASE_URL | PostgreSQL connection URL for the disposable E2E database. | yes | tududi | tests | e2e/bin/run-e2e.sh:38, e2e/bin/run-single-test.sh:54 | no | e2e/bin/run-e2e.sh:38 |  |  |
| E2E_MODE | Switches e2e/bin/run-e2e.sh between headless, ui, and headed Playwright modes. | no | tududi | tests | e2e/bin/run-e2e.sh:121 | no |  | `[{"where": "script", "at": "package.json:15", "how": "literal"}, {"where": "script", "at": "package.json:16", "how": "literal"}]` | Playwright UI or headed mode |
| GH_TOKEN | GitHub CLI token used by release workflows to generate release notes, publish GitHub Releases, and dispatch tududi/ci deployments. | yes |  | release | .github/workflows/docker-publish.yml:250, .github/workflows/docker-publish.yml:256, .github/workflows/docker-publish.yml:289, .github/workflows/release.yml:126 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker-publish.yml:250", "how": "reference"}, {"where": "ci", "at": ".github/workflows/docker-publish.yml:256", "how": "reference"}, {"where": "ci", "at": ".github/workflows/docker-publish.yml:289", "how": "reference"}, {"where": "ci", "at": ".github/workflows/release.yml:126", "how": "secret"}]` |  |
| GITHUB_REPOSITORY | Repository owner/name used by scripts/release-notes.sh when generating GitHub release notes. | no |  | release | scripts/release-notes.sh:48 | no | scripts/release-notes.sh:48 |  | release notes generation |
| OIDC_PROVIDER_1_ADMIN_EMAIL_DOMAINS | Comma-separated email domains granted admin role for numbered OIDC provider N. | no | tududi | starts | backend/modules/oidc/providerConfig.js:50 | no |  |  | multi-provider OIDC SSO |
| OIDC_PROVIDER_1_AUTO_PROVISION | Whether numbered OIDC provider N auto-creates new users. | no | tududi | starts | backend/modules/oidc/providerConfig.js:48 | no | backend/modules/oidc/providerConfig.js:48 | `[{"where": "template", "at": ".env.example:165", "how": "literal"}, {"where": "template", "at": "backend/.env.example:194", "how": "literal"}]` | multi-provider OIDC SSO |
| OIDC_PROVIDER_1_CLIENT_ID | OAuth2 client ID for numbered OIDC provider N. | no | tududi | starts | backend/modules/oidc/providerConfig.js:44 | no |  | `[{"where": "template", "at": ".env.example:163", "how": "literal"}, {"where": "template", "at": "backend/.env.example:192", "how": "literal"}]` | multi-provider OIDC SSO |
| OIDC_PROVIDER_1_CLIENT_SECRET | OAuth2 client secret for numbered OIDC provider N. | yes | tududi | starts | backend/modules/oidc/providerConfig.js:45 | no |  | `[{"where": "template", "at": ".env.example:164", "how": "literal"}, {"where": "template", "at": "backend/.env.example:193", "how": "literal"}]` | multi-provider OIDC SSO |
| OIDC_PROVIDER_1_ISSUER | Issuer URL for numbered OIDC provider N. | no | tududi | starts | backend/modules/oidc/providerConfig.js:43 | no |  | `[{"where": "template", "at": ".env.example:162", "how": "literal"}, {"where": "template", "at": "backend/.env.example:191", "how": "literal"}]` | multi-provider OIDC SSO |
| OIDC_PROVIDER_1_NAME | Display name for numbered OIDC provider N (N=1,2,...). | no | tududi | starts | backend/modules/oidc/providerConfig.js:42 | no |  | `[{"where": "template", "at": ".env.example:160", "how": "literal"}, {"where": "template", "at": "backend/.env.example:189", "how": "literal"}]` | multi-provider OIDC SSO |
| OIDC_PROVIDER_1_SCOPE | OIDC scopes for numbered provider N (default openid profile email). | no | tududi | starts | backend/modules/oidc/providerConfig.js:46 | no | backend/modules/oidc/providerConfig.js:14 |  | multi-provider OIDC SSO |
| OIDC_PROVIDER_1_SLUG | URL slug for numbered OIDC provider N. | no | tududi | starts | backend/modules/oidc/providerConfig.js:41 | no |  | `[{"where": "template", "at": ".env.example:161", "how": "literal"}, {"where": "template", "at": "backend/.env.example:190", "how": "literal"}]` | multi-provider OIDC SSO |
| OIDC_PROVIDER_1_TRUST_UNVERIFIED_EMAIL | Whether numbered OIDC provider N trusts unverified email claims. | no | tududi | starts | backend/modules/oidc/providerConfig.js:53 | no |  |  | multi-provider OIDC SSO |
| PGID | Runtime numeric GID for the app group inside the Docker container. | no |  | starts | scripts/docker-entrypoint.sh:9 | no | scripts/docker-entrypoint.sh:9 | `[{"where": "template", "at": ".env.example:67", "how": "literal"}]` |  |
| POSTGRES_DB | PostgreSQL database name created by the postgres:16-alpine container. | no |  | starts, tests | docker-compose.yml:14, docker-compose.dev.yml:15, .github/workflows/ci.yml:22 | no | docker-compose.yml:14 | `[{"where": "compose", "at": "docker-compose.yml:14", "how": "reference"}, {"where": "compose", "at": "docker-compose.dev.yml:15", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:22", "how": "literal"}]` |  |
| POSTGRES_PASSWORD | PostgreSQL superuser password for the database container. | yes |  | starts, tests | docker-compose.yml:16, docker-compose.dev.yml:17, .github/workflows/ci.yml:21 | yes |  | `[{"where": "compose", "at": "docker-compose.yml:16", "how": "reference"}, {"where": "compose", "at": "docker-compose.dev.yml:17", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:21", "how": "literal"}]` |  |
| POSTGRES_USER | PostgreSQL superuser created by the postgres:16-alpine container. | no |  | starts, tests | docker-compose.yml:15, docker-compose.dev.yml:16, .github/workflows/ci.yml:20 | no | docker-compose.yml:15 | `[{"where": "compose", "at": "docker-compose.yml:15", "how": "reference"}, {"where": "compose", "at": "docker-compose.dev.yml:16", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:20", "how": "literal"}]` |  |
| PUID | Runtime numeric UID for the app user inside the Docker container. | no |  | starts | scripts/docker-entrypoint.sh:8 | no | scripts/docker-entrypoint.sh:8 | `[{"where": "template", "at": ".env.example:66", "how": "literal"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tududi | Web app | form | onSubmit={handleSubmit} | Email and password login using the initial administrator account seeded by backend/cmd/start.sh via TUDUDI_USER_EMAIL and TUDUDI_USER_PASSWORD. | frontend/components/Login.tsx:363 | backend/modules/auth/service.js:304 | `{"from": "seed", "env": ["TUDUDI_USER_EMAIL", "TUDUDI_USER_PASSWORD"], "at": "backend/cmd/start.sh:31"}` | Password sign-in with optional MFA, Admin dashboard, user, and instance configuration |  |
| tududi | Web app | form | onSubmit={handleSubmit} | Email and password login using the seeded local development admin account test@tududi.com created by npm run db:seed. | frontend/components/Login.tsx:363 | backend/modules/auth/service.js:304 | `{"from": "seed", "env": [], "at": "backend/seeders/dev-seeder.js:27", "user": "test@tududi.com"}` | Password sign-in with optional MFA, Task creation and webhook emission |  |
| tududi | Web app | form | onSubmit={handleSubmit} | Email and password login using the disposable E2E fixture account seeded by e2e/bin/run-e2e.sh. | frontend/components/Login.tsx:363 | backend/modules/auth/service.js:304 | `{"from": "fixture", "env": ["E2E_EMAIL", "E2E_PASSWORD"], "at": "e2e/bin/run-e2e.sh:47", "user": "test@tududi.com"}` | tests of tududi, Local end-to-end Playwright browser testing |  |
| tududi | Web app | form | onSubmit={handleSubmit} | Self-service registration (when enabled in settings with SMTP email active and optional Cloudflare Turnstile verification). | frontend/components/Register.tsx:374 | backend/modules/auth/service.js:76 | `{"from": "registration", "env": [], "at": "backend/modules/auth/routes.js:28"}` | Account registration and email verification, Hosted subscription checkout and portal |  |
| tududi | Web app | token | getApiPath('login/mfa') | Second-factor TOTP authenticator or recovery code completing a pending login session when MFA is enabled on the account. | frontend/components/Auth/MfaCodeForm.tsx:24 | backend/modules/mfa/service.js:161 | `{"from": "registration", "env": [], "at": "backend/modules/mfa/routes.js:27"}` | Password sign-in with optional MFA |  |
| tududi | Web app | form | getApiPath('demo/login') | Shared non-admin demo sandbox account (demo@tududi.com) entered with one click at /demo or by form when TUDUDI_DEMO_ENABLED=true. | frontend/components/DemoEntry.tsx:15 | backend/modules/demo/routes.js:26 | `{"from": "seed", "env": ["TUDUDI_DEMO_EMAIL", "TUDUDI_DEMO_PASSWORD"], "at": "backend/modules/demo/service.js:52", "user": "demo@tududi.com"}` | Public demo sandbox entry |  |
| tududi | Web app | token | redeemSignInLink(token) | One-time sign-in link generated by an admin or owner for a workspace member without an email address. | frontend/components/Auth/SignInLink.tsx:51 | backend/modules/auth/controller.js:104 | `{"from": "seed", "env": [], "at": "backend/modules/members/routes.js:31"}` | Member sign-in link redemption |  |
| tududi | Web app | external provider | /api/oidc/auth/${slug} | Single sign-on via administrator-configured OpenID Connect provider(s) using PKCE authorization code flow. | frontend/components/Auth/OIDCProviderButtons.tsx:49 | backend/modules/oidc/service.js:121 | `{"from": "external", "env": ["OIDC_CLIENT_ID", "OIDC_CLIENT_SECRET"], "at": "backend/modules/oidc/routes.js:14"}` | OpenID Connect single sign-on | OpenID Connect provider |
| tududi |  | api key | bearerToken.startsWith('tt_') | Personal API key (tt_* prefix) sent as Authorization: Bearer on /api/* and /api/mcp, or supplied in TUDUDI_API_TOKEN for npm run mcp:start. | backend/middleware/auth.js:55 | backend/middleware/auth.js:57 | `{"from": "registration", "env": ["TUDUDI_API_TOKEN"], "at": "backend/modules/users/routes.js:102"}` | API key and OAuth2 Bearer authentication, MCP tool execution over HTTP and stdio |  |
| tududi |  | token | OIDC_ENABLED | OAuth2 Bearer JWT validated against the configured OIDC provider's remote JWKS endpoint and mapped via oidc_identities. | backend/middleware/auth.js:87 | backend/modules/oidc/service.js:202 | `{"from": "external", "env": ["OIDC_ISSUER_URL"], "at": "backend/modules/oidc/service.js:210"}` | API key and OAuth2 Bearer authentication, MCP tool execution over HTTP and stdio | OpenID Connect provider |
| tududi |  | basic | startsWith('Basic ') | HTTP Basic Auth on /caldav/* accepting user email plus account password (when MFA is off) or a tt_* API token as password (also accepts Bearer token or session). | backend/modules/caldav/middleware/caldav-auth.js:45 | backend/modules/caldav/middleware/caldav-auth.js:90 | `{"from": "seed", "env": ["TUDUDI_USER_EMAIL", "TUDUDI_USER_PASSWORD"], "at": "backend/cmd/start.sh:31"}` | CalDAV client task synchronization |  |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Top-level folders docs/ and screenshots/ and root documentation/lint/format files (README.md, CHANGELOG.md, CLAUDE.md, CODE_OF_CONDUCT.md, LICENSE, SECURITY.md, .gitignore, .nojekyll, .prettierrc.json, .prettierignore, eslint.config.mjs, package.json, package-lock.json) have no dedicated runtime node. | Documentation, binary screenshots, linter/formatter configuration, and package manifest files outside runtime execution (docs/examples/docker-compose.hosted.yml with Caddy is also a documentation example, not a project service). |
| Google Calendar OAuth credentials (GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, GOOGLE_REDIRECT_URI) are not modeled as an external service node. | backend/config/config.js:18-26 loads them into config.credentials.google, but no route or service in this commit reads or calls Google Calendar APIs. |
| The specific hostnames of user-configured OpenID Connect providers, Apprise servers, remote CalDAV servers, external iCal feeds, outbound webhooks, templates marketplace, and custom OpenAI-compatible LLM endpoints are unknown statically. | Their URLs are provided at runtime via environment variables or user/admin database settings. |
| The hosted Kamal production deployment configuration and infrastructure (Vultr host referenced in legal copy) live outside this repository. | .github/workflows/release.yml:130 dispatches deploys to the separate repository tududi/ci, which is modeled as an unseen node. |
| Outbound direct HTML fetches in backend/modules/url/service.js can target arbitrary user-supplied public websites. | Only the fixed fallback proxy Jina Reader (r.jina.ai) and YouTube thumbnail host (img.youtube.com) are modeled as external nodes; arbitrary user-pasted URLs are runtime targets. |
| The npm registry used by Dockerfile and CI during npm install is not modeled as a separate node. | npm uses its default registry without an explicit registry URL declared in project files. |
| Font Awesome Free assets under backend/modules/landing/public/vendor/fontawesome are vendored locally rather than loaded from an external CDN. | They are served from /landing-assets/vendor/fontawesome on the same Express server. |
| The 66 PostgreSQL tables are grouped into 14 domain entities inside Database in system.json rather than one node per table. | Keeps the system map at the conceptual level a human architect draws; all 66 tables and their writers/readers are enumerated in graph.json. |

### Of the graph

| what | class |
| --- | --- |
| All API modules in backend/app.js:528-589 are mounted twice under both /api and /api/v1 (via API_VERSION), and oidc/caldav APIs add /oidc and /caldav sub-prefixes. Routes in entry_points.route record the primary /api path with also pointing at /api/v1. | prefix_elsewhere |
| Inbox, project, and note attachment endpoints (15 routes total) are generated at runtime by createAttachmentRouter() in backend/services/entityAttachments.js:332-400 rather than written as separate static route handlers. | dynamic_dispatch |
| Frontend API requests build URLs dynamically through getApiPath() in frontend/config/paths.ts:82 (honoring TUDUDI_BASE_PATH and Home Assistant /api/hassio_ingress/<token> prefixes) and template literals; 6 dynamic or helper-constructed frontend fetch call sites did not statically match a single route template. | dynamic_url |
| The repository contains 8 Playwright E2E spec files and 470 Jest test files (131 backend unit tests under backend/tests/unit/, 183 backend integration tests under backend/tests/integration/, and 156 frontend tests under frontend/). entry_points.test enumerates all 8 E2E specs plus 5 representative files per Jest suite rather than all 470 Jest files. | not_enumerated |
| UI interactive controls (actions) across the 473 React component files under frontend/components/ are not individually enumerated; page routes and joined frontend-to-backend API callers are enumerated instead. | not_enumerated |
| Marketing landing routes (backend/modules/landing/routes.js) and blog root SSR routes (backend/modules/blog/hostSwitch.js) are active only when the request hostname matches TUDUDI_LANDING_HOSTS or TUDUDI_BLOG_HOSTS. | host_switch |
| CalDAV WebDAV routes (/caldav/*, /.well-known/caldav), payment webhooks (POST /api/billing/webhook), RFC 9728 metadata (GET /.well-known/oauth-protected-resource), health probes (/api/health, /api/health/ready), Swagger (/api-docs), and POST /api/mcp are called by external clients, probes, or payment gateways outside this repository. | no_caller_in_repository |
| GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, and GOOGLE_REDIRECT_URI are loaded in backend/config/config.js:18-26 but never read elsewhere; CALDAV_ENABLED is documented in .env.example and backend/.env.example without being read in code; SEQUELIZE_LOGGING is exported by e2e/bin/run-e2e.sh:49 without being read by backend/config/db.js. | dead_or_unused_config |
| backend/modules/landing/routes.js:52 sets MCP_TOOL_COUNT = 59 for marketing copy, whereas backend/modules/mcp/tools/*.js actually registers 65 MCP tools. | note |
| Hosted Kamal deployment to app.tududi.com runs in the separate GitHub repository tududi/ci dispatched by .github/workflows/release.yml:130. | outside_repository |
| Outbound HTTP requests in backend/modules/url/service.js (direct page fetch), webhooks, Apprise, remote CalDAV sync, external calendar feeds, templates marketplace, OIDC providers, and custom OpenAI-compatible LLM endpoints resolve their hostnames at runtime from user or operator configuration. | runtime_target |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| tududi | Marketing site has no Playwright UI tests | All 8 specs under e2e/tests/ drive the authenticated React Web app; backend/tests/integration/landing.test.js covers the EJS marketing site via HTTP supertest only. | no_ui_tests |
| tududi | No standalone debug command for Marketing site | The EJS marketing site runs inside the Express backend process behind host-switching and shares backend/app.js's proposed node --inspect command. | no_debug |
| tududi | Hardcoded local development PostgreSQL password and DATABASE_URL in docker-compose.dev.yml:17, docker-compose.dev.yml:38, .github/workflows/ci.yml:21, .github/workflows/ci.yml:32, and backend/tests/helpers/test-db.js:6 | Development and test database credentials are written directly as literals in repository files; their values were masked and not copied. | secret_in_source |
| tududi | Hardcoded default demo password at backend/config/config.js:245 and seeded dev/E2E/Docker-smoke-test passwords at backend/seeders/dev-seeder.js:30, e2e/bin/run-e2e.sh:38,48,119, e2e/bin/run-single-test.sh:54,64,135, e2e/helpers/testHelpers.ts:18, and scripts/test-docker-build.sh:27 | Fallback test/demo passwords are written in source and scripts; their literal values were not copied. | secret_in_source |
| tududi | Non-5-kind npm and repository scripts: lint, lint:fix, frontend:lint, frontend:lint:fix, backend:lint, backend:lint:fix, format, format:fix, frontend:format, frontend:format:fix, backend:format, backend:format:fix, pre-push, pre-release, clean, kill:all, db:status, migration:create, migration:undo, migration:undo:all, migration:status, emails:preview, scripts/create-version.sh, scripts/release-notes.sh, scripts/pg-backup.sh, scripts/version-plan.js, and backend/scripts/landing-i18n-check.js | Linting, formatting, cleanup, release automation, email preview, migration inspection, and backup scripts fall outside tests/starts/builds/prepares/debug. | other_kind |
| tududi | Live end-to-end verification of OIDC SSO, Stripe/Paddle/Lemon Squeezy hosted billing, OpenAI/LLM features, Telegram bot polling, SMTP email delivery, Cloudflare Turnstile CAPTCHA, Apprise, remote CalDAV sync, and release publishing | Each external provider requires operator-supplied API keys, bot tokens, SMTP credentials, or repository secrets outside this checkout. | external_account_required |
| tududi | Hosted Kamal deployment to app.tududi.com | .github/workflows/release.yml:130 triggers repository_dispatch on the separate GitHub repository tududi/ci. | outside_repository |
| tududi | e2e/bin/run-single-test.sh:38 checks for e2e/package.json and runs npm ci in e2e/ | e2e/package.json does not exist in this commit (all dependencies live in root package.json), so run-single-test.sh cannot run as written without modification. | not_established |
| tududi | Runtime .env files loaded by docker-compose.yml:30, backend/app.js:1, and e2e/playwright.config.ts:4 | .env files are gitignored and absent from the checkout; only the templates .env.example, backend/.env.example, and e2e/.env.example are tracked. | not_established |
| tududi | Unused template and script environment variables CALDAV_ENABLED (.env.example:171, backend/.env.example:198) and SEQUELIZE_LOGGING (e2e/bin/run-e2e.sh:49, e2e/bin/run-single-test.sh:65) | Both variables are declared in templates or exported by E2E scripts but never read by application code, so they are omitted from environment[]. | not_established |
