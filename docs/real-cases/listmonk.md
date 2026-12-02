# listmonk (`listmonk`)

Written by `python tests/references/case_pages.py` from the references in `examples/listmonk/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/knadh/listmonk |
| commit | 14035ecb4d7381cfe8c02338d284e1c8f86fcde2 |
| licence | AGPL-3.0 |
| why | Self-hosted newsletter, mailing list, and transactional mail manager in Go (Echo) and PostgreSQL with a Bun-bundled Alpine.js SSR admin frontend, a React/Vite visual email builder, Playwright E2E tests, SMTP/POP3/S3/OIDC/bounce-webhook integrations, and Makefile/Docker/GoReleaser builds. |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 79 |
| flows | 28 |
| flow steps | 169 |
| modules | 6 |
| entry points | 339 |
| routes joined to callers | 114 |
| external calls | 21 |
| stores | 22 |
| declared commands | 31 |
| proposed commands | 1 |
| environment variables | 38 |
| of which secret | 8 |
| logins | 6 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | family | role | mode | registry | routes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| listmonk | altro |  |  |  | Self-hosted newsletter, mailing list, and transactional email manager with a Go/Echo backend, PostgreSQL database, SSR Alpine.js admin panel, public subscriber site, visual email builder, E2E test suite, and build/release automation. | . | `[{"at": "cmd/main.go:206", "has": "func main()"}, {"at": "go.mod:1", "has": "module github.com/knadh/listmonk"}]` |  |  |  |  |  |  |
| Administrator | attore | external |  |  | Authenticated operator who manages lists, subscribers, campaigns, templates, media, users, roles, and settings through the admin web UI. |  | `[{"at": "cmd/handlers.go:75", "has": "ViewDashboard"}, {"at": "static/admin/partials/sidebar.html:7", "has": "globals.terms.dashboard"}]` | cmd/handlers.go:75, static/admin/views/base.html:43 |  |  |  |  |  |
| Newsletter subscriber | attore | external |  |  | Newsletter reader who subscribes, confirms double opt-in, opens and clicks campaign messages, browses public archives, and manages preferences, data export, or erasure. |  | `[{"at": "cmd/handlers.go:320", "has": "SubscriptionFormPage"}, {"at": "cmd/handlers.go:322", "has": "SubscriptionPage"}]` | cmd/handlers.go:320, static/public/templates/subscription-form.html:6 |  |  |  |  |  |
| Developer | attore | external |  |  | Engineer or operator who installs, upgrades, builds, tests, translates, or releases listmonk. |  | `[{"at": "Makefile:54", "has": "build: $(BIN)"}, {"at": "cmd/init.go:196", "has": "setup database (first time)"}]` | Makefile:54, tests/README.md:14 |  |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser rendering the SSR admin pages, the visual email editor iframe, and the public subscriber pages. |  | `[{"at": "static/admin/views/base.html:40", "has": "width=device-width"}, {"at": "tests/playwright.config.js:47", "has": "Desktop Chrome"}]` | static/admin/views/base.html:40, static/public/templates/index.html:10, tests/playwright.config.js:47 |  |  |  |  |  |
| Linux host | dispositivo | external |  |  | Linux server or container host running the compiled listmonk binary, systemd units, and local media upload storage. |  | `[{"at": "Dockerfile:26", "has": "./listmonk"}, {"at": "listmonk@.service:15", "has": "/usr/bin/listmonk"}]` | Dockerfile:1, listmonk@.service:15, listmonk-simple.service:17 |  |  |  |  |  |
| API client | applicazione | external |  |  | Any external application or integration calling listmonk's authenticated REST API, transactional mail API, native bounce webhook, or public subscription API. |  | `[{"at": "internal/auth/auth.go:543", "has": "parseAuthHeader"}, {"at": "cmd/handlers.go:245", "has": "SendTxMessage"}]` | internal/auth/auth.go:543, cmd/handlers.go:245, cmd/handlers.go:312 | piattaforma di integrazione | external program calling the REST, transactional, and public JSON APIs | HTTP requests with API token, HTTP Basic auth, or public endpoints |  |  |
| Postgres | database | external |  |  | PostgreSQL database server storing subscribers, lists, campaigns, templates, media metadata, tracking analytics, bounces, users, roles, sessions, and settings. |  | `[{"at": "cmd/init.go:385", "has": "sqlx.Connect(\"postgres\""}, {"at": "docker-compose.yml:47", "has": "postgres:17-alpine"}]` | cmd/init.go:385, docker-compose.yml:47, dev/docker-compose.yml:14 | provider | relational database server | SQL connections via lib/pq and sqlx | postgresql |  |
| SMTP mail server | servizio o API | external |  |  | One or more configured SMTP relay servers that deliver campaign messages, transactional emails, double opt-in confirmations, password resets, and system notifications. |  | `[{"at": "internal/messenger/email/email.go:106", "has": "smtppool.New"}, {"at": "internal/messenger/email/email.go:226", "has": "srv.pool.Send(em)"}]` | internal/messenger/email/email.go:106, internal/messenger/email/email.go:226, schema.sql:280 | provider | outgoing email delivery | pooled SMTP connections via smtppool with STARTTLS, TLS, or plain auth |  |  |
| POP3 bounce mailbox | servizio o API | external |  |  | Configured POP3 mailbox polled periodically to fetch, parse, classify, and delete DSN and ARF bounce emails. |  | `[{"at": "internal/bounce/mailbox/pop.go:71", "has": "pop3.New"}, {"at": "internal/bounce/mailbox/pop.go:116", "has": "c.RetrRaw(id)"}]` | internal/bounce/mailbox/pop.go:71, internal/bounce/mailbox/pop.go:85, schema.sql:293 | provider | incoming bounce message retrieval | periodic POP3 polling via go-pop3 |  |  |
| HTTP postback messenger | servizio o API | external |  |  | User-configured HTTP endpoint receiving JSON payloads for SMS, chat, or custom campaign and transactional delivery. |  | `[{"at": "internal/messenger/postback/postback.go:141", "has": "p.exec(http.MethodPost, p.o.RootURL"}, {"at": "internal/messenger/postback/postback.go:197", "has": "p.c.Do(req)"}]` | internal/messenger/postback/postback.go:141, internal/messenger/postback/postback.go:197, cmd/init.go:824 | piattaforma di integrazione | custom non-email message delivery channel | HTTP JSON POST requests with optional HTTP Basic auth |  |  |
| AWS S3 | servizio o API | external |  |  | Amazon S3 or S3-compatible bucket storing uploaded media files and thumbnails when upload.provider is set to s3. |  | `[{"at": "internal/media/providers/s3/s3.go:84", "has": "c.s3.FilePut(p)"}, {"at": "internal/media/providers/s3/s3.go:120", "has": "c.s3.FileDownload"}]` | internal/media/providers/s3/s3.go:40, internal/media/providers/s3/s3.go:84, cmd/init.go:861 | provider | object storage for uploaded campaign media | S3 HTTP API calls via simples3 | aws.s3 |  |
| OIDC identity provider | autenticazione | external |  |  | Configured OpenID Connect provider (such as Google, Microsoft, Auth0, GitHub, or self-hosted IdP) authenticating admin users and optionally syncing roles. |  | `[{"at": "internal/auth/auth.go:170", "has": "oidc.NewProvider"}, {"at": "internal/auth/auth.go:279", "has": "cfg.Exchange"}]` | internal/auth/auth.go:170, internal/auth/auth.go:279, cmd/auth.go:235 | provider | single sign-on identity provider for admin users | OpenID Connect discovery, browser redirects, token exchange, and UserInfo calls |  |  |
| hCaptcha | servizio o API | external |  |  | Optional hCaptcha challenge widget and verification API protecting the public HTML subscription form. |  | `[{"at": "internal/captcha/captcha.go:20", "has": "https://hcaptcha.com/siteverify"}, {"at": "static/public/templates/subscription-form.html:41", "has": "js.hcaptcha.com/1/api.js"}]` | internal/captcha/captcha.go:20, internal/captcha/captcha.go:175, static/public/templates/subscription-form.html:41 | provider | anti-bot verification on public subscription forms | browser widget script and server-side siteverify HTTP POST | hcaptcha |  |
| AWS Simple Email Service | servizio o API | external |  |  | Amazon SES bounce and complaint events delivered via SNS to POST /webhooks/service/ses. |  | `[{"at": "cmd/bounce.go:268", "has": "service == \"ses\""}, {"at": "internal/bounce/webhooks/ses.go:120", "has": "ProcessBounce"}]` | cmd/bounce.go:268, internal/bounce/webhooks/ses.go:120 | piattaforma di integrazione | inbound SES bounce and complaint notifications | signed Amazon SNS HTTP webhook POSTs | aws.ses |  |
| AWS Notification Service | servizio o API | external |  |  | Amazon SNS endpoints fetched by the SES webhook handler to verify X.509 signing certificates and confirm topic subscriptions. |  | `[{"at": "internal/bounce/webhooks/ses.go:107", "has": "http.Get(u)"}, {"at": "internal/bounce/webhooks/ses.go:251", "has": "http.Get(certURL)"}]` | internal/bounce/webhooks/ses.go:26, internal/bounce/webhooks/ses.go:107, internal/bounce/webhooks/ses.go:251 | provider | SNS webhook signature certificate delivery and topic subscription confirmation | outbound HTTP GET to SNS signing cert URL and SubscribeURL | aws.sns |  |
| Azure Communication Services | servizio o API | external |  |  | Azure Communication Services bounce notifications delivered via Event Grid to POST /webhooks/service/azure. |  | `[{"at": "cmd/bounce.go:292", "has": "service == \"azure\""}, {"at": "internal/bounce/webhooks/azure.go:91", "has": "ProcessBounce"}]` | cmd/bounce.go:292, internal/bounce/webhooks/azure.go:91 | piattaforma di integrazione | inbound email bounce notifications | Azure Event Grid webhook POSTs | azure |  |
| Sendgrid | servizio o API | external |  |  | SendGrid bounce and spam-report events delivered to POST /webhooks/service/sendgrid. |  | `[{"at": "cmd/bounce.go:317", "has": "service == \"sendgrid\""}, {"at": "internal/bounce/webhooks/sendgrid.go:52", "has": "ProcessBounce"}]` | cmd/bounce.go:317, internal/bounce/webhooks/sendgrid.go:52 | piattaforma di integrazione | inbound email bounce notifications | signed Event Webhook HTTP POSTs | sendgrid |  |
| Postmark | servizio o API | external |  |  | Postmark bounce and spam-complaint events delivered to POST /webhooks/service/postmark. |  | `[{"at": "cmd/bounce.go:332", "has": "service == \"postmark\""}, {"at": "internal/bounce/webhooks/postmark.go:52", "has": "ProcessBounce"}]` | cmd/bounce.go:332, internal/bounce/webhooks/postmark.go:52 | piattaforma di integrazione | inbound email bounce notifications | Basic-authenticated webhook HTTP POSTs | postmark |  |
| ForwardEmail | servizio o API | external |  |  | ForwardEmail bounce webhooks delivered to POST /webhooks/service/forwardemail. |  | `[{"at": "cmd/bounce.go:345", "has": "service == \"forwardemail\""}, {"at": "internal/bounce/webhooks/forwardemail.go:49", "has": "ProcessBounce"}]` | cmd/bounce.go:345, internal/bounce/webhooks/forwardemail.go:49 | piattaforma di integrazione | inbound email bounce notifications | HMAC-signed webhook HTTP POSTs |  |  |
| Lettermint | servizio o API | external |  |  | Lettermint bounce webhooks delivered to POST /webhooks/service/lettermint. |  | `[{"at": "cmd/bounce.go:362", "has": "service == \"lettermint\""}, {"at": "internal/bounce/webhooks/lettermint.go:48", "has": "ProcessBounce"}]` | cmd/bounce.go:362, internal/bounce/webhooks/lettermint.go:48 | piattaforma di integrazione | inbound email bounce notifications | HMAC-signed webhook HTTP POSTs |  |  |
| listmonk update server | servizio o API | external |  |  | Upstream update metadata endpoint polled every 24 hours when app.check_updates is enabled. |  | `[{"at": "cmd/updates.go:13", "has": "https://update.listmonk.app/update.json"}, {"at": "cmd/updates.go:44", "has": "http.Get(updateCheckURL)"}]` | cmd/updates.go:13, cmd/updates.go:44 | provider | release version check and admin notice feed | periodic HTTP GET to update.listmonk.app/update.json |  |  |
| Openai | servizio o API | external |  |  | OpenAI API called by scripts/translate-i18n.py to translate missing keys in i18n/*.json. |  | `[{"at": "scripts/translate-i18n.py:6", "has": "client = OpenAI("}, {"at": "scripts/translate-i18n.py:21", "has": "chat.completions.create"}]` | scripts/translate-i18n.py:6, scripts/translate-i18n.py:21 | provider | automated translation of i18n language packs | Chat Completions API via the openai Python client | openai |  |
| Mailhog | servizio o API | external |  |  | Local MailHog service capturing outgoing emails and exposing /api/v2/messages for Playwright assertions. |  | `[{"at": "dev/docker-compose.yml:9", "has": "mailhog/mailhog:v1.0.1"}, {"at": "tests/helpers.js:59", "has": "/api/v2/messages"}]` | dev/docker-compose.yml:9, tests/playwright.config.js:6, tests/helpers.js:54 | provider | local SMTP capture server and inspection API for development and E2E tests | SMTP on port 1025 and HTTP API on port 8025 | mailhog |  |
| Github Actions | servizio o API | external |  |  | GitHub Actions runners executing build sanity checks, GoReleaser releases, nightly builds, stale issue cleanup, and docs deploys. |  | `[{"at": ".github/workflows/build-sanity.yml:12", "has": "runs-on: ubuntu-latest"}, {"at": ".github/workflows/release.yml:59", "has": "goreleaser/goreleaser-action"}]` | .github/workflows/build-sanity.yml:12, .github/workflows/release.yml:12, .github/workflows/nightly.yml:4 | provider | CI, nightly build, release, PR review, and documentation runner | workflow files triggered by pushes, tags, pull requests, and cron schedules | github.actions |  |
| GitHub | servizio o API | external |  |  | GitHub platform hosting source, releases, GHCR images (ghcr.io/knadh/listmonk), Feather icons archive, and raw i18n JSON. |  | `[{"at": ".github/workflows/release.yml:46", "has": "registry: ghcr.io"}, {"at": "scripts/build-icons.py:10", "has": "feathericons/feather"}]` | .github/workflows/release.yml:46, .github/workflows/nightly.yml:145, scripts/build-icons.py:10, docs/i18n/main.js:1 | provider | release hosting, GHCR container registry, Feather icon download, and raw i18n files | GitHub API, gh CLI, Docker push to ghcr.io, and HTTPS downloads | github |  |
| Github Pages | servizio o API | external |  |  | GitHub Pages hosting the published gh-pages site at listmonk.app. |  | `[{"at": ".github/workflows/github-pages.yml:67", "has": "peaceiris/actions-gh-pages"}, {"at": ".github/workflows/github-pages.yml:72", "has": "cname: listmonk.app"}]` | .github/workflows/github-pages.yml:67, .github/workflows/github-pages.yml:72 | provider | static hosting for listmonk.app marketing site, docs, Swagger UI, and i18n helper | git branch deployment via actions-gh-pages | github.pages |  |
| Docker Hub | servizio o API | external |  |  | Container registry supplying alpine, golang, oven/bun, postgres, mailhog, and adminer images and hosting listmonk/listmonk releases. |  | `[{"at": "Dockerfile:1", "has": "FROM alpine:latest"}, {"at": ".goreleaser.yml:53", "has": "DOCKER_ORG"}]` | Dockerfile:1, dev/app.Dockerfile:1, .github/workflows/release.yml:38, .goreleaser.yml:53 | provider | base container images and published listmonk/listmonk registry | Docker image pull at build time and push at release time | docker-hub |  |
| Admin web app | applicazione |  | listmonk | Browser | Server-rendered admin dashboard built with Go html/template, Alpine.js, Oat CSS, CodeMirror, Chart.js, Squire RTE, and the embedded React/Vite visual email editor. | static/admin, static/public/templates/admin-base.html, static/public/templates/admin-message.html, static/public/templates/login.html, static/public/templates/login-setup.html, static/public/templates/twofa.html, static/public/templates/forgot-password.html, static/public/templates/reset-password.html, static/public/templates/verify-email.html | `[{"at": "static/admin/package.json:6", "has": "listmonk SSR admin frontend"}, {"at": "static/admin/build.mjs:45", "has": "Bun.build"}]` |  |  |  |  |  |  |
| Public subscriber site | applicazione |  | listmonk | Browser | Public-facing pages for newsletter sign-up, double opt-in confirmation, unsubscribe/preferences, self-service data export and wipe, hosted campaign views, and public archives. | static/public/index.html, static/public/static, static/public/templates/home.html, static/public/templates/index.html, static/public/templates/message.html, static/public/templates/subscription-form.html, static/public/templates/optin.html, static/public/templates/subscription.html, static/public/templates/archive.html | `[{"at": "cmd/init.go:1058", "has": "/public/templates/*.html"}, {"at": "static/public/templates/subscription-form.html:1", "has": "subscription-form"}]` |  |  |  |  |  |  |
| Backend server | servizio o API |  | listmonk | Linux host | Single Go binary serving the Echo HTTP server, SSR views, REST API, public endpoints, campaign dispatch workers, bounce manager, bulk importer, and cron maintenance jobs. | cmd, internal/auth, internal/bounce, internal/buflog, internal/captcha, internal/core, internal/events, internal/i18n, internal/manager, internal/media, internal/messenger, internal/notifs, internal/subimporter, internal/throttle, internal/tmptokens, internal/urlsign, internal/utils, i18n, permissions.json, static/email-templates, config.toml.sample, go.mod, go.sum | `[{"at": "cmd/main.go:329", "has": "initHTTPServer"}, {"at": "cmd/init.go:1044", "has": "echo.New()"}]` |  |  |  |  |  |  |
| Database | database |  | listmonk | Postgres | PostgreSQL schema, embedded SQL query catalogue, sequential schema migrations, and Go domain models. | schema.sql, queries, internal/migrations, models | `[{"at": "schema.sql:20", "has": "CREATE TABLE subscribers"}, {"at": "cmd/init.go:397", "has": "func readQueries"}]` |  |  |  |  |  |  |
| End-to-end test suite | altro |  | listmonk |  | Playwright browser test suite covering all admin workflows against a fresh listmonk server, PostgreSQL database, and MailHog instance. | tests | `[{"at": "tests/package.json:2", "has": "listmonk-tests"}, {"at": "tests/playwright.config.js:9", "has": "testDir: './specs'"}]` |  |  |  |  |  |  |
| Maintenance scripts | altro |  | listmonk |  | Developer utility scripts for building Feather SVG icon sprites, checking and translating i18n packs, and populating dummy database data. | scripts, project.inlang.json | `[{"at": "scripts/build-icons.py:10", "has": "FEATHER_ZIP_URL"}, {"at": "scripts/populate-dummy.py:2", "has": "Populates a listmonk database"}]` |  |  |  |  |  |  |
| Documentation and marketing sites | altro |  | listmonk |  | Hugo landing site (docs/site), MkDocs documentation (docs/docs), OpenAPI specification (docs/swagger), and standalone Vue i18n helper (docs/i18n). | docs | `[{"at": "docs/docs/mkdocs.yml:1", "has": "site_name: listmonk / Documentation"}, {"at": "docs/site/config.toml:1", "has": "https://listmonk.app/"}]` |  |  |  |  |  |  |
| Deployment and build files | altro |  | listmonk |  | Build targets, production and development Docker configurations, systemd unit templates, and GoReleaser manifests. | Makefile, Dockerfile, docker-compose.yml, docker-entrypoint.sh, dev, listmonk@.service, listmonk-simple.service, .goreleaser.yml, .goreleaser-nightly.yml, .devcontainer, .go-version, .dockerignore | `[{"at": "Makefile:123", "has": "dist: $(STUFFBIN) build build-frontend"}, {"at": "docker-compose.yml:12", "has": "image: listmonk/listmonk:latest"}]` |  |  |  |  |  |  |
| Repository automation | altro |  | listmonk |  | GitHub Actions workflows and issue templates for CI sanity checks, releases, nightly builds, AI PR review, contribution gating, stale cleanup, and GitHub Pages deploys. | .github | `[{"at": ".github/workflows/build-sanity.yml:1", "has": "name: Build Sanity Check"}, {"at": ".github/workflows/release.yml:1", "has": "name: goreleaser"}]` |  |  |  |  |  |  |
| Admin shell | schermata |  | Admin web app | Browser | Shared admin layout providing sidebar navigation, user dropdown with logout and theme switcher, restart prompt, SSE error toast listener, and JSON API helper. | static/admin/views/base.html, static/admin/views/message.html, static/admin/partials/sidebar.html, static/admin/partials/global-notices.html, static/admin/partials/avatar.html, static/admin/partials/breadcrumbs.html, static/admin/partials/empty-state.html, static/admin/partials/filter-badge.html, static/admin/partials/pagination.html, static/admin/assets/js/main.js, static/admin/assets/js/i18n.js, static/admin/assets/js/table.js, static/admin/assets/js/tag-selector.js, static/admin/assets/js/utils.js, static/admin/assets/css | `[{"at": "static/admin/views/base.html:43", "has": "x-data=\"adminApp\""}, {"at": "static/admin/assets/js/main.js:175", "has": "export async function api("}]` |  |  |  |  |  |  |
| Admin sign-in and recovery screens | schermata |  | Admin web app | Browser | Unauthenticated admin views for password/OIDC login, first-time superadmin creation, TOTP 2FA verification, password recovery, and email change verification. | static/public/templates/login.html, static/public/templates/login-setup.html, static/public/templates/twofa.html, static/public/templates/forgot-password.html, static/public/templates/reset-password.html, static/public/templates/verify-email.html, static/public/templates/admin-base.html, static/public/templates/admin-message.html | `[{"at": "static/public/templates/login.html:7", "has": "action=\"/admin/login\""}, {"at": "static/public/templates/login-setup.html:1", "has": "admin-login-setup"}]` |  |  |  |  |  | GET /admin/login, POST /admin/login, GET /admin/login/twofa, POST /admin/login/twofa, GET /admin/forgot, POST /admin/forgot, GET /admin/reset, POST /admin/reset, GET /admin/verify-email, POST /admin/verify-email |
| Dashboard | schermata |  | Admin web app | Browser | Admin landing screen showing subscriber, list, campaign, and message totals, charts, and active campaigns. | static/admin/views/dashboard.html, static/admin/assets/js/views/dashboard.js, static/admin/assets/js/charts.js | `[{"at": "static/admin/views/dashboard.html:1", "has": "admin-dashboard"}, {"at": "cmd/handlers.go:75", "has": "ViewDashboard"}]` |  |  |  |  |  | GET /admin |
| Lists and forms screens | schermata |  | Admin web app | Browser | Screens for creating, editing, archiving, and deleting mailing lists and generating embeddable HTML subscription forms. | static/admin/views/lists.html, static/admin/views/list.html, static/admin/views/forms.html, static/admin/partials/list-form.html, static/admin/partials/list-info.html, static/admin/partials/list-selector.html, static/admin/assets/js/views/lists.js, static/admin/assets/js/views/forms.js | `[{"at": "static/admin/views/lists.html:1", "has": "admin-lists"}, {"at": "static/admin/views/forms.html:1", "has": "admin-forms"}]` |  |  |  |  |  | GET /admin/lists, GET /admin/lists/new, GET /admin/lists/:id, GET /admin/lists/:id/edit, GET /admin/lists/forms |
| Subscribers, import, and bounces screens | schermata |  | Admin web app | Browser | Screens for querying, segmenting, editing, exporting, blocklisting, bulk-importing subscribers via CSV/ZIP, and reviewing bounce records. | static/admin/views/subscribers.html, static/admin/views/subscriber.html, static/admin/views/import.html, static/admin/views/bounces.html, static/admin/partials/subscriber-form.html, static/admin/partials/subscriber-info.html, static/admin/partials/subscriber-lists.html, static/admin/partials/manage-lists-form.html, static/admin/partials/bounces-table.html, static/admin/assets/js/views/subscribers.js, static/admin/assets/js/views/import.js, static/admin/assets/js/views/bounces.js | `[{"at": "static/admin/views/subscribers.html:1", "has": "admin-subscribers"}, {"at": "static/admin/views/import.html:1", "has": "admin-import"}]` |  |  |  |  |  | GET /admin/subscribers, POST /admin/subscribers, GET /admin/subscribers/lists/:id, POST /admin/subscribers/lists/:id, GET /admin/subscribers/new, GET /admin/subscribers/:id, GET /admin/subscribers/:id/edit, GET /admin/subscribers/:id/lists, GET /admin/subscribers/:id/bounces, GET /admin/subscribers/import, GET /admin/subscribers/bounces |
| Campaigns, templates, media, and analytics screens | schermata |  | Admin web app | Browser | Screens for composing, previewing, testing, launching, and monitoring campaigns, managing HTML/visual/transactional templates, uploading media, and viewing view/click analytics. | static/admin/views/campaigns.html, static/admin/views/campaign.html, static/admin/views/templates.html, static/admin/views/template.html, static/admin/views/media.html, static/admin/views/media-fragment.html, static/admin/views/analytics.html, static/admin/partials/campaign-archive.html, static/admin/partials/campaign-attachments.html, static/admin/partials/campaign-attribs.html, static/admin/partials/campaign-content.html, static/admin/partials/campaign-form.html, static/admin/partials/campaign-info.html, static/admin/partials/campaign-preview.html, static/admin/partials/campaigns-table.html, static/admin/partials/template-preview.html, static/admin/partials/media-gallery.html, static/admin/partials/media-gallery-item.html, static/admin/partials/media-picker.html, static/admin/partials/media-preview.html, static/admin/partials/richtext-editor.html, static/admin/partials/analytics-activity.html, static/admin/partials/analytics-date-range.html, static/admin/assets/js/views/campaigns.js, static/admin/assets/js/views/campaign.js, static/admin/assets/js/views/templates.js, static/admin/assets/js/views/media.js, static/admin/assets/js/views/analytics.js, static/admin/assets/js/content.js, static/admin/assets/js/code-editor.js, static/admin/assets/js/editor-theme.js, static/admin/assets/js/richtext-editor.js, static/admin/assets/js/richtext | `[{"at": "static/admin/views/campaign.html:1", "has": "admin-campaign"}, {"at": "static/admin/views/media.html:1", "has": "admin-media"}]` |  |  |  |  |  | GET /admin/campaigns, GET /admin/campaigns/new, GET /admin/campaigns/:id, GET /admin/campaigns/:id/:tab, GET /admin/campaigns/media, GET /admin/campaigns/media/fragment, GET /admin/campaigns/analytics, GET /admin/lists/analytics, GET /admin/templates, GET /admin/templates/new, GET /admin/templates/:id |
| Visual email editor | schermata |  | Admin web app | Browser | React/MUI/Vite drag-and-drop email builder loaded as a UMD bundle inside a sandboxed iframe via the <visual-editor> WebComponent and synced through window.postMessage. | static/admin/assets/js/visual-editor.js, static/admin/assets/js/email-builder | `[{"at": "static/admin/assets/js/visual-editor.js:3", "has": "class VisualEditor"}, {"at": "static/admin/assets/js/email-builder/vite.config.ts:13", "has": "name: 'EmailBuilder'"}]` |  |  |  |  |  |  |
| Users, roles, and profile screens | schermata |  | Admin web app | Browser | Screens for managing human and API users, user/list RBAC roles, profile details, email verification, and TOTP 2FA setup. | static/admin/views/users.html, static/admin/views/user.html, static/admin/views/roles.html, static/admin/views/user-role.html, static/admin/views/list-role.html, static/admin/views/profile.html, static/admin/assets/js/views/users.js, static/admin/assets/js/views/roles.js, static/admin/assets/js/views/profile.js | `[{"at": "static/admin/views/users.html:1", "has": "admin-users"}, {"at": "static/admin/views/profile.html:1", "has": "admin-profile"}]` |  |  |  |  |  | GET /admin/users, GET /admin/users/new, GET /admin/users/:id, GET /admin/users/roles, GET /admin/users/roles/new, GET /admin/users/roles/:id, GET /admin/users/roles/lists, GET /admin/users/roles/lists/new, GET /admin/users/roles/lists/:id, GET /admin/user/profile |
| Settings, logs, and maintenance screens | schermata |  | Admin web app | Browser | Screens for editing runtime settings (general, performance, privacy, security/OIDC/CAPTCHA, SMTP, messengers, bounces, media, appearance), viewing buffered logs, and running garbage collection. | static/admin/views/settings.html, static/admin/views/logs.html, static/admin/views/maintenance.html, static/admin/partials/settings, static/admin/assets/js/views/settings.js, static/admin/assets/js/views/logs.js, static/admin/assets/js/views/maintenance.js | `[{"at": "static/admin/views/settings.html:1", "has": "admin-settings"}, {"at": "static/admin/views/maintenance.html:1", "has": "admin-maintenance"}]` |  |  |  |  |  | GET /admin/settings, GET /admin/settings/logs, GET /admin/settings/maintenance |
| Public home page | schermata |  | Public subscriber site | Browser | Public landing page linking to the subscription form, public campaign archive, and admin login, plus the shared public layout and status message page. | static/public/templates/home.html, static/public/templates/index.html, static/public/templates/message.html | `[{"at": "static/public/templates/home.html:9", "has": "/subscription/form"}, {"at": "cmd/handlers.go:289", "has": "g.GET(\"/\""}]` |  |  |  |  |  | GET / |
| Public subscription form | schermata |  | Public subscriber site | Browser | Public HTML form allowing visitors to subscribe to public mailing lists with optional ALTCHA or hCaptcha verification. | static/public/templates/subscription-form.html | `[{"at": "static/public/templates/subscription-form.html:6", "has": "<form method=\"post\""}, {"at": "cmd/handlers.go:320", "has": "SubscriptionFormPage"}]` |  |  |  |  |  | GET /subscription/form, POST /subscription/form |
| Opt-in confirmation page | schermata |  | Public subscriber site | Browser | Double opt-in confirmation page reached via a signed email link to confirm pending list subscriptions. | static/public/templates/optin.html | `[{"at": "static/public/templates/optin.html:9", "has": "class=\"optin-form\""}, {"at": "cmd/handlers.go:324", "has": "OptinPage"}]` |  |  |  |  |  | GET /subscription/optin/:subUUID, POST /subscription/optin/:subUUID |
| Subscription and privacy page | schermata |  | Public subscriber site | Browser | Subscriber self-service page for one-click unsubscription, requesting an authenticated preference link, updating subscribed lists, exporting personal data as JSON, or wiping all personal data. | static/public/templates/subscription.html | `[{"at": "static/public/templates/subscription.html:15", "has": "class=\"unsub-form\""}, {"at": "static/public/templates/subscription.html:97", "has": "ExportURL"}]` |  |  |  |  |  | GET /subscription/:campUUID/:subUUID, POST /subscription/:campUUID/:subUUID, POST /subscription/export/:subUUID, POST /subscription/wipe/:subUUID |
| Public archive pages | schermata |  | Public subscriber site | Browser | Public index of published campaigns, per-list archives, single archived campaign views, and RSS/Atom feed. | static/public/templates/archive.html | `[{"at": "static/public/templates/archive.html:1", "has": "define \"archive\""}, {"at": "cmd/handlers.go:333", "has": "CampaignArchivesPage"}]` |  |  |  |  |  | GET /archive, GET /archive.xml, GET /archive/list/:listUUID, GET /archive/:id, GET /archive/latest |
| HTTP router and authentication | autenticazione |  | Backend server |  | Echo route registration, CORS, session cookie and API token/Basic middleware, RBAC permission checks, password/TOTP/OIDC login handlers, login throttling, temporary tokens, and HMAC URL signing. | cmd/handlers.go, cmd/auth.go, internal/auth, internal/tmptokens, internal/throttle, internal/urlsign, permissions.json | `[{"at": "cmd/handlers.go:33", "has": "func initHTTPHandlers"}, {"at": "internal/auth/auth.go:354", "has": "func (o *Auth) Middleware"}]` |  |  |  |  |  | GET /admin/login, POST /admin/login, GET /admin/login/twofa, POST /admin/login/twofa, GET /admin/forgot, POST /admin/forgot, GET /admin/reset, POST /admin/reset, POST /auth/oidc, GET /auth/oidc, POST /api/logout, GET /api/users/:id/twofa/totp, PUT /api/users/:id/twofa, DELETE /api/users/:id/twofa |
| Public and tracking routes | servizio o API |  | Backend server |  | Unauthenticated handlers for subscriber sign-up, ALTCHA/hCaptcha verification, opt-in, unsubscribe/preferences, self-export and wipe, link click redirects, view tracking pixels, hosted messages, and archives. | cmd/public.go, cmd/archive.go, internal/captcha | `[{"at": "cmd/public.go:608", "has": "func (a *App) SubscriptionForm"}, {"at": "cmd/public.go:699", "has": "func (a *App) LinkRedirect"}]` |  |  |  |  |  | GET /api/public/lists, POST /api/public/subscription, GET /api/public/captcha/altcha, GET /api/public/archive, GET /subscription/form, POST /subscription/form, GET /subscription/:campUUID/:subUUID, POST /subscription/:campUUID/:subUUID, GET /subscription/optin/:subUUID, POST /subscription/optin/:subUUID, POST /subscription/export/:subUUID, POST /subscription/wipe/:subUUID, GET /link/:linkUUID/:campUUID/:subUUID, GET /campaign/:campUUID/:subUUID, GET /campaign/:campUUID/:subUUID/px.png, GET /archive, GET /archive.xml, GET /archive/list/:listUUID, GET /archive/:id, GET /archive/latest, GET /health, GET /robots.txt |
| Subscriber and list routes | servizio o API |  | Backend server |  | Authenticated CRUD, SQL segmentation, streaming CSV export, list membership management, and asynchronous CSV/ZIP bulk subscriber importer. | cmd/subscribers.go, cmd/lists.go, cmd/import.go, internal/subimporter, internal/core/subscribers.go, internal/core/subscriptions.go, internal/core/lists.go | `[{"at": "cmd/subscribers.go:466", "has": "func (a *App) ExportSubscribers"}, {"at": "cmd/import.go:61", "has": "func (a *App) ImportSubscribers"}]` |  |  |  |  |  | GET /api/subscribers, GET /api/subscribers/:id, GET /api/subscribers/:id/activity, DELETE /api/subscribers/:id/activity/:type, GET /api/subscribers/:id/export, POST /api/subscribers, PUT /api/subscribers/:id, PATCH /api/subscribers/:id, POST /api/subscribers/:id/optin, PUT /api/subscribers/blocklist, PUT /api/subscribers/:id/blocklist, PUT /api/subscribers/lists, PUT /api/subscribers/lists/:id, DELETE /api/subscribers/:id, DELETE /api/subscribers, POST /api/subscribers/query/delete, PUT /api/subscribers/query/blocklist, PUT /api/subscribers/query/lists, GET /api/subscribers/export, GET /api/import/subscribers, GET /api/import/subscribers/logs, POST /api/import/subscribers, DELETE /api/import/subscribers, GET /api/lists, GET /api/lists/analytics/:type, GET /api/lists/:id, POST /api/lists, PUT /api/lists/:id, DELETE /api/lists, DELETE /api/lists/:id |
| Campaign, template, and transactional routes | servizio o API |  | Backend server |  | Authenticated endpoints for campaign lifecycle, previews, test sends, analytics queries, template management, and transactional message dispatch. | cmd/campaigns.go, cmd/campaign_analytics.go, cmd/templates.go, cmd/tx.go, internal/core/campaigns.go, internal/core/analytics.go, internal/core/templates.go | `[{"at": "cmd/campaigns.go:591", "has": "func (a *App) UpdateCampaignStatus"}, {"at": "cmd/tx.go:19", "has": "func (a *App) SendTxMessage"}]` |  |  |  |  |  | GET /api/campaigns, GET /api/campaigns/running/stats, GET /api/campaigns/:id, GET /api/campaigns/analytics/:type, GET /api/campaigns/:id/preview, POST /api/campaigns/:id/preview, POST /api/campaigns/:id/preview/archive, POST /api/campaigns/:id/content, POST /api/campaigns/:id/text, POST /api/campaigns/:id/test, POST /api/campaigns, PUT /api/campaigns/:id, PUT /api/campaigns/:id/status, PUT /api/campaigns/:id/archive, DELETE /api/campaigns, DELETE /api/campaigns/:id, GET /api/templates, GET /api/templates/:id, GET /api/templates/:id/preview, POST /api/templates/preview, POST /api/templates, PUT /api/templates/:id, PUT /api/templates/:id/default, DELETE /api/templates/:id, POST /api/tx |
| Media routes and storage adapter | servizio o API |  | Backend server |  | Media upload, thumbnail generation, tagging, deletion, and proxying to either local disk or AWS S3. | cmd/media.go, internal/media/media.go, internal/media/providers/s3, internal/core/media.go | `[{"at": "cmd/media.go:111", "has": "func (a *App) UploadMedia"}, {"at": "cmd/media.go:321", "has": "func (a *App) ServeS3Media"}]` |  |  |  |  |  | GET /api/media, GET /api/media/tags, GET /api/media/:id, POST /api/media, PUT /api/media/:id, DELETE /api/media/:id |
| Admin, users, roles, and settings routes | servizio o API |  | Backend server |  | Dashboard metrics, settings validation and persistence, SIGHUP reload, buffered log inspection, SSE error event stream, user/role RBAC CRUD, and maintenance GC routes. | cmd/admin.go, cmd/dashboard.go, cmd/users.go, cmd/roles.go, cmd/settings.go, cmd/settings_validation.go, cmd/maintenance.go, cmd/events.go, cmd/i18n.go, cmd/views.go, cmd/avatar.go, cmd/utils.go, internal/events, internal/buflog, internal/i18n, internal/utils, internal/core/core.go, internal/core/dashboard.go, internal/core/users.go, internal/core/roles.go, internal/core/settings.go, i18n | `[{"at": "cmd/settings.go:149", "has": "func (a *App) UpdateSettings"}, {"at": "cmd/events.go:15", "has": "func (a *App) EventStream"}]` |  |  |  |  |  | GET /api/health, GET /api/config, GET /api/lang/:lang, GET /api/dashboard/charts, GET /api/dashboard/counts, GET /api/dashboard/campaigns, GET /api/settings, PUT /api/settings, PUT /api/settings/:key, POST /api/settings/smtp/test, POST /api/admin/reload, GET /api/logs, GET /api/events, GET /api/about, GET /api/profile, PUT /api/profile, POST /api/profile/email, GET /api/users, GET /api/users/:id, POST /api/users, PUT /api/users/:id, DELETE /api/users, DELETE /api/users/:id, GET /api/roles/users, GET /api/roles/lists, POST /api/roles/users, POST /api/roles/lists, PUT /api/roles/users/:id, PUT /api/roles/lists/:id, DELETE /api/roles/:id, DELETE /api/maintenance/subscribers/:type, DELETE /api/maintenance/analytics/:type, GET /api/maintenance/analytics/:type/export, DELETE /api/maintenance/subscriptions/unconfirmed, GET /admin/verify-email, POST /admin/verify-email |
| Bounce webhooks and manager | coda |  | Backend server |  | In-memory bounce channel and worker consuming webhooks (native, SES, Azure, SendGrid, Postmark, ForwardEmail, Lettermint) and periodic POP3 mailbox scans, recording bounces and applying blocklist/delete actions. | cmd/bounce.go, internal/bounce, internal/core/bounces.go | `[{"at": "internal/bounce/bounce.go:130", "has": "func (m *Manager) Run()"}, {"at": "cmd/bounce.go:219", "has": "func (a *App) BounceWebhook"}]` |  |  |  |  |  | GET /api/bounces, GET /api/bounces/:id, PUT /api/bounces/blocklist, DELETE /api/bounces, DELETE /api/bounces/:id, GET /api/subscribers/:id/bounces, DELETE /api/subscribers/:id/bounces, POST /webhooks/bounce, POST /webhooks/service/:service |
| Campaign dispatch engine | coda |  | Backend server |  | In-process campaign scheduler, subscriber batch pipe queue, rate-limited message worker pool, template compiler, link tracker, and SMTP/HTTP-postback messenger backends. | internal/manager, cmd/manager_store.go, internal/messenger | `[{"at": "internal/manager/manager.go:308", "has": "func (m *Manager) Run()"}, {"at": "internal/manager/manager.go:535", "has": "func (m *Manager) worker()"}]` |  |  |  |  |  |  |
| Notification mailer | funzionalità |  | Backend server |  | System and subscriber email notifier rendering templates from static/email-templates and pushing them through the SMTP email messenger. | internal/notifs, static/email-templates | `[{"at": "internal/notifs/notifs.go:76", "has": "func Notify("}, {"at": "cmd/init.go:895", "has": "/static/email-templates/*.html"}]` |  |  |  |  |  |  |
| Scheduled maintenance jobs | lavoro a orario |  | Backend server |  | Cron scheduler refreshing PostgreSQL materialized views when slow-query caching is enabled and running periodic VACUUM ANALYZE when configured. | cmd/init.go::initCron, cmd/maintenance.go::RunDBVacuum | `[{"at": "cmd/init.go:1242", "has": "func initCron"}, {"at": "cmd/maintenance.go:191", "has": "func RunDBVacuum"}]` |  |  |  |  |  |  |
| Update checker | lavoro a orario |  | Backend server |  | Background ticker polling update.listmonk.app/update.json every 24 hours after a 15-minute startup delay to notify admins of new releases. | cmd/updates.go | `[{"at": "cmd/main.go:325", "has": "go app.checkUpdates"}, {"at": "cmd/updates.go:39", "has": "func (a *App) checkUpdates"}]` |  |  |  |  |  |  |
| Database installer and migrator | funzionalità |  | Backend server |  | CLI bootstrapper handling --new-config, --install (schema + seed data + optional admin/API user), --upgrade (sequential DB migrations), and normal server startup. | cmd/main.go, cmd/init.go, cmd/install.go, cmd/upgrade.go | `[{"at": "cmd/install.go:21", "has": "func install("}, {"at": "cmd/upgrade.go:54", "has": "func upgrade("}]` |  |  |  |  |  |  |
| Media upload directory | filesystem |  | Backend server | Linux host | Local directory (default uploads/, served at /uploads) storing uploaded media files and thumbnails when upload.provider is filesystem. | internal/media/providers/filesystem | `[{"at": "internal/media/providers/filesystem/filesystem.go:37", "has": "os.OpenFile"}, {"at": "cmd/init.go:1147", "has": "srv.Static(uploadFsURI"}]` |  |  |  |  |  |  |
| Config file | filesystem |  | Backend server | Linux host | TOML configuration file (default config.toml, generated from config.toml.sample) holding server address and PostgreSQL connection settings, overridden by LISTMONK_* env vars. | config.toml.sample, cmd/init.go::initConfigFiles | `[{"at": "cmd/init.go:215", "has": "func initConfigFiles"}, {"at": "config.toml.sample:6", "has": "address = \"localhost:9000\""}]` |  |  |  |  |  |  |
| Subscriber | entità |  | Database | Database | Subscriber records with UUID, email, name, JSONB attributes, and enabled/disabled/blocklisted status. | models/subscribers.go, queries/subscribers.sql, store:postgres/subscribers | `[{"at": "schema.sql:20", "has": "CREATE TABLE subscribers"}, {"at": "models/subscribers.go:1", "has": "package models"}]` |  |  |  |  |  |  |
| Mailing list | entità |  | Database | Database | Mailing lists (public, private, temporary; single or double opt-in) and subscriber_lists membership rows. | models/lists.go, queries/lists.sql, store:postgres/lists, store:postgres/subscriber_lists | `[{"at": "schema.sql:39", "has": "CREATE TABLE lists"}, {"at": "schema.sql:61", "has": "CREATE TABLE subscriber_lists"}]` |  |  |  |  |  |  |
| Campaign | entità |  | Database | Database | Email/messenger campaigns, status, send checkpoints, archive metadata, target lists, and attached media links. | models/campaigns.go, queries/campaigns.sql, store:postgres/campaigns, store:postgres/campaign_lists, store:postgres/campaign_media | `[{"at": "schema.sql:97", "has": "CREATE TABLE campaigns"}, {"at": "schema.sql:144", "has": "CREATE TABLE campaign_lists"}]` |  |  |  |  |  |  |
| Email template | entità |  | Database | Database | Reusable HTML, visual JSON, and transactional email templates. | models/templates.go, queries/templates.sql, store:postgres/templates | `[{"at": "schema.sql:80", "has": "CREATE TABLE templates"}]` |  |  |  |  |  |  |
| Media item | entità |  | Database | Database | Metadata rows for uploaded media files, thumbnails, provider, MIME type, and tags. | queries/media.sql, store:postgres/media | `[{"at": "schema.sql:172", "has": "CREATE TABLE media"}]` |  |  |  |  |  |  |
| Tracking analytics | entità |  | Database | Database | Tracked links, click events, campaign view events, and materialized views caching dashboard and list statistics. | queries/links.sql, store:postgres/links, store:postgres/link_clicks, store:postgres/campaign_views, store:postgres/mat_dashboard_counts, store:postgres/mat_dashboard_charts, store:postgres/mat_list_subscriber_stats, store:postgres/mat_list_charts | `[{"at": "schema.sql:211", "has": "CREATE TABLE link_clicks"}, {"at": "schema.sql:365", "has": "CREATE MATERIALIZED VIEW mat_dashboard_counts"}]` |  |  |  |  |  |  |
| Bounce record | entità |  | Database | Database | Recorded soft, hard, and complaint bounce events linked to subscribers and campaigns. | models/bounces.go, queries/bounces.sql, store:postgres/bounces | `[{"at": "schema.sql:302", "has": "CREATE TABLE bounces"}]` |  |  |  |  |  |  |
| User and role | entità |  | Database | Database | Admin user accounts, API users, TOTP keys, and RBAC user/list permission roles. | internal/auth/models.go, queries/users.sql, queries/roles.sql, store:postgres/users, store:postgres/roles | `[{"at": "schema.sql:333", "has": "CREATE TABLE users"}, {"at": "schema.sql:318", "has": "CREATE TABLE roles"}]` |  |  |  |  |  |  |
| Login session | entità |  | Database | Database | PostgreSQL-backed simplesessions rows storing active admin session user IDs and OIDC ID tokens. | internal/auth/auth.go::Auth, store:postgres/sessions | `[{"at": "schema.sql:354", "has": "CREATE TABLE sessions"}, {"at": "internal/auth/auth.go:112", "has": "postgres.New("}]` |  |  |  |  |  |  |
| Application settings | entità |  | Database | Database | Key-value JSONB configuration rows loaded into Koanf at boot (SMTP, S3, OIDC, CAPTCHA, bounces, privacy, appearance, maintenance). | models/settings.go, queries/misc.sql, store:postgres/settings | `[{"at": "schema.sql:227", "has": "CREATE TABLE settings"}, {"at": "cmd/init.go:483", "has": "func initSettings"}]` |  |  |  |  |  |  |
| CI and release workflows | altro |  | Repository automation | Github Actions | PR build sanity check (make dist), tag-triggered GoReleaser binary and multi-arch Docker release, PR path gating, and AI code review. | .github/workflows/build-sanity.yml, .github/workflows/release.yml, .github/workflows/pr-contributions.yml, .github/workflows/hodor-review.yml | `[{"at": ".github/workflows/build-sanity.yml:34", "has": "run: make dist"}, {"at": ".github/workflows/release.yml:62", "has": "args: release"}]` |  |  |  |  |  |  |
| Nightly release workflow | lavoro a orario |  | Repository automation | Github Actions | Daily 02:00 UTC workflow building nightly tarballs and multi-arch Docker Hub/GHCR images when commits exist since the last nightly. | .github/workflows/nightly.yml | `[{"at": ".github/workflows/nightly.yml:4", "has": "cron: \"0 2 * * *\""}, {"at": ".github/workflows/nightly.yml:95", "has": "run: make dist"}]` |  |  |  |  |  |  |
| Docs publish workflow | altro |  | Repository automation | Github Actions | Workflow building Hugo site, MkDocs docs, static i18n helper, and Swagger UI on docs/** pushes and deploying them to GitHub Pages. | .github/workflows/github-pages.yml | `[{"at": ".github/workflows/github-pages.yml:48", "has": "hugo -s docs/site"}, {"at": ".github/workflows/github-pages.yml:53", "has": "mkdocs build"}]` |  |  |  |  |  |  |
| Stale issues workflow | lavoro a orario |  | Repository automation | Github Actions | Daily 01:30 UTC schedule marking and closing inactive GitHub issues and pull requests. | .github/workflows/issues.yml | `[{"at": ".github/workflows/issues.yml:4", "has": "cron: \"30 1 * * *\""}, {"at": ".github/workflows/issues.yml:11", "has": "actions/stale@v9"}]` |  |  |  |  |  |  |

## 4. Flows

### Admin password sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Administrator, Admin sign-in and recovery screens, HTTP router and authentication, User and role, Login session, Dashboard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin sign-in and recovery screens | Login form on /admin/login (and TOTP form on /admin/login/twofa when 2FA is active) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Login session | PostgreSQL session created and HTTP-only session cookie set |
| shown value | Dashboard | authenticated admin UI rendered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin sign-in and recovery screens | username and password submission | attiva | static/public/templates/login.html:7 | action="/admin/login" |
| 2 | Admin sign-in and recovery screens | HTTP router and authentication | login credentials form POST | chiama | cmd/handlers.go:295 | a.LoginPage |
| 3 | User and role | HTTP router and authentication | user record and bcrypt password hash | legge | cmd/auth.go:559 | a.core.LoginUser(username, password) |
| 4 | HTTP router and authentication | Login session | new authenticated session row and cookie | scrive | cmd/auth.go:590 | a.auth.SaveSession |
| 5 | HTTP router and authentication | Dashboard | redirect to /admin or next URI (or to /admin/login/twofa when TOTP is enabled) | chiama | cmd/auth.go:594 | c.Redirect(http.StatusFound, next) |
| 6 | Dashboard | Administrator | rendered admin dashboard page | trasferisce | cmd/dashboard.go:109 | admin-dashboard |

### Admin first-time account setup

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Administrator, Admin sign-in and recovery screens, HTTP router and authentication, User and role, Login session, Dashboard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin sign-in and recovery screens | First-time setup form shown when the database has no users |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User and role | Super Admin role and initial user persisted |
| state change | Login session | session created immediately after setup |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin sign-in and recovery screens | initial superadmin email, username, and password | attiva | static/public/templates/login-setup.html:8 | <form method="post" |
| 2 | Admin sign-in and recovery screens | HTTP router and authentication | setup form POST on /admin/login when no users exist | chiama | cmd/auth.go:97 | return a.LoginSetupPage(c) |
| 3 | HTTP router and authentication | User and role | Super Admin role and first user record | scrive | cmd/auth.go:646 | a.core.CreateUser(u) |
| 4 | HTTP router and authentication | Login session | authenticated session for the new superadmin | scrive | cmd/auth.go:657 | a.auth.SaveSession |
| 5 | HTTP router and authentication | Dashboard | redirect to admin dashboard | chiama | cmd/auth.go:127 | c.Redirect(http.StatusFound |
| 6 | Dashboard | Administrator | rendered admin dashboard | trasferisce | cmd/dashboard.go:109 | admin-dashboard |

### Admin OIDC single sign-on

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale, operativo |
| nodes | Administrator, Admin sign-in and recovery screens, HTTP router and authentication, OIDC identity provider, User and role, Login session, Dashboard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin sign-in and recovery screens | OIDC login button |
| rotta | HTTP router and authentication | GET /auth/oidc callback |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Login session | session stored with OIDC ID token |
| state change | User and role | user login metadata and optional provisioned user or roles saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin sign-in and recovery screens | click on OIDC provider button | attiva | static/public/templates/login.html:26 | action="/auth/oidc" |
| 2 | Admin sign-in and recovery screens | HTTP router and authentication | POST /auth/oidc with CSRF nonce | chiama | cmd/handlers.go:306 | a.OIDCLogin |
| 3 | HTTP router and authentication | OIDC identity provider | OIDC discovery and browser redirect with state, nonce, and PKCE challenge | chiama | cmd/auth.go:235 | c.Redirect(http.StatusFound, authURL) |
| 4 | OIDC identity provider | HTTP router and authentication | GET /auth/oidc callback with authorization code and state | chiama | cmd/handlers.go:307 | a.OIDCFinish |
| 5 | HTTP router and authentication | OIDC identity provider | code exchange, ID token verification, and optional UserInfo request | chiama | internal/auth/auth.go:279 | cfg.Exchange( |
| 6 | User and role | HTTP router and authentication | existing user lookup by email | legge | cmd/auth.go:305 | a.core.GetUser(0, "", email) |
| 7 | HTTP router and authentication | User and role | auto-created user, synced roles, or login timestamp and avatar update | scrive | cmd/auth.go:342 | a.core.UpdateUserLogin |
| 8 | HTTP router and authentication | Login session | session with user ID and OIDC ID token | scrive | cmd/auth.go:347 | a.auth.SaveSession |
| 9 | HTTP router and authentication | Dashboard | redirect to target admin page | chiama | cmd/auth.go:352 | c.Redirect(http.StatusFound |
| 10 | Dashboard | Administrator | authenticated admin view | trasferisce | cmd/dashboard.go:109 | admin-dashboard |

### Admin sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Administrator, Admin shell, HTTP router and authentication, Login session, OIDC identity provider, Admin sign-in and recovery screens |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin shell | Logout button in user dropdown |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Login session | session removed from sessions table |
| shown value | Admin sign-in and recovery screens | login page or OIDC logout endpoint |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin shell | click on Logout menu item | attiva | static/admin/views/base.html:72 | onLogout( |
| 2 | Admin shell | HTTP router and authentication | POST /api/logout | chiama | static/admin/assets/js/main.js:73 | fetch(logoutURL, { method: 'POST' }) |
| 3 | HTTP router and authentication | Login session | session deletion from PostgreSQL and cookie expiry | scrive | cmd/auth.go:185 | sess.Destroy() |
| 4 | HTTP router and authentication | OIDC identity provider | optional end_session_endpoint redirect URL | chiama | cmd/auth.go:190 | GetOIDCLogoutURL |
| 5 | Admin shell | Admin sign-in and recovery screens | browser navigation to /admin/login or OIDC logout URL | chiama | static/admin/assets/js/main.js:75 | window.location.href = out.redirect_url \|\| loginURL |

### Admin password reset

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Administrator, Admin sign-in and recovery screens, HTTP router and authentication, User and role, Notification mailer, SMTP mail server, Login session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin sign-in and recovery screens | Forgot password form (/admin/forgot) and reset form (/admin/reset) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| sent message | SMTP mail server | password reset link emailed to user |
| state change | User and role | user password updated and old sessions revoked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin sign-in and recovery screens | account email on forgot-password form | attiva | static/public/templates/forgot-password.html:7 | action="/admin/forgot" |
| 2 | Admin sign-in and recovery screens | HTTP router and authentication | POST /admin/forgot and POST /admin/reset | chiama | cmd/handlers.go:299 | a.ForgotPage |
| 3 | User and role | HTTP router and authentication | user lookup by email | legge | cmd/auth.go:687 | a.core.GetUser(0, "", email) |
| 4 | HTTP router and authentication | Notification mailer | forgot-password email template rendered from notifs.Tpls with signed temporary token | chiama | cmd/auth.go:725 | notifs.TplForgotPassword |
| 5 | HTTP router and authentication | SMTP mail server | password reset link email pushed directly via emailMsgr | chiama | cmd/auth.go:733 | a.emailMsgr.Push( |
| 6 | HTTP router and authentication | User and role | updated password hash | scrive | cmd/auth.go:778 | a.core.UpdateUserProfile |
| 7 | HTTP router and authentication | Login session | invalidation of prior sessions and creation of new session | scrive | cmd/auth.go:784 | a.core.DeleteUserSessions |

### API token authentication

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | API client, HTTP router and authentication, User and role |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | HTTP router and authentication | any authenticated /api/* or /webhooks/bounce request with Authorization header |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | HTTP router and authentication | authenticated User injected into Echo context or 403 returned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User and role | HTTP router and authentication | API users and SHA-256 hashed tokens cached at startup and user mutations | legge | cmd/init.go:1525 | cacheUsers(co, a) |
| 2 | API client | HTTP router and authentication | HTTP request with Authorization: token user:secret or Basic credentials | chiama | internal/auth/auth.go:371 | parseAuthHeader(hdr) |
| 3 | HTTP router and authentication | API client | 403 JSON error on invalid credentials or missing RBAC permission | trasferisce | internal/auth/auth.go:380 | invalid API credentials |

### Public newsletter subscription

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Newsletter subscriber, Public subscription form, Public and tracking routes, hCaptcha, Mailing list, Subscriber, Notification mailer, SMTP mail server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Public subscription form | Subscribe button on /subscription/form |
| rotta | Public and tracking routes | POST /api/public/subscription |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Subscriber | subscriber record persisted |
| state change | Mailing list | list memberships saved |
| sent message | SMTP mail server | opt-in confirmation email dispatched for double opt-in lists |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Newsletter subscriber | Public subscription form | email, name, selected public lists, and optional CAPTCHA token | attiva | static/public/templates/subscription-form.html:6 | <form method="post" |
| 2 | Public subscription form | hCaptcha | optional hCaptcha widget load | usa | static/public/templates/subscription-form.html:41 | js.hcaptcha.com/1/api.js |
| 3 | Public subscription form | Public and tracking routes | POST /subscription/form (or POST /api/public/subscription) | chiama | cmd/handlers.go:321 | a.SubscriptionForm |
| 4 | Public and tracking routes | hCaptcha | siteverify token validation when hCaptcha is active | chiama | internal/captcha/captcha.go:175 | c.client.PostForm(hCaptchaURL |
| 5 | Mailing list | Public and tracking routes | public list metadata and opt-in type | legge | cmd/public.go:908 | a.core.GetListsByOptin |
| 6 | Public and tracking routes | Subscriber | new or updated subscriber record | scrive | cmd/public.go:925 | a.core.InsertSubscriber |
| 7 | Public and tracking routes | Mailing list | unconfirmed or confirmed list memberships | scrive | cmd/public.go:946 | a.core.UpdateSubscriberWithLists |
| 8 | Public and tracking routes | Notification mailer | double opt-in confirmation trigger with signed opt-in URL | chiama | internal/core/subscribers.go:797 | c.h.SendOptinConfirmation |
| 9 | Notification mailer | SMTP mail server | double opt-in confirmation email | chiama | internal/notifs/notifs.go:112 | no.em.Push(m) |

### Double opt-in confirmation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Newsletter subscriber, Opt-in confirmation page, Public and tracking routes, Mailing list |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Opt-in confirmation page | GET and POST /subscription/optin/:subUUID with signed query |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Mailing list | subscriber_lists rows updated from unconfirmed to confirmed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Newsletter subscriber | Opt-in confirmation page | signed opt-in link visit and confirmation submit | attiva | static/public/templates/optin.html:9 | class="optin-form" |
| 2 | Opt-in confirmation page | Public and tracking routes | GET/POST /subscription/optin/:subUUID | chiama | cmd/handlers.go:325 | a.OptinPage |
| 3 | Mailing list | Public and tracking routes | pending unconfirmed subscriptions | legge | cmd/public.go:516 | GetSubscriberLists |
| 4 | Public and tracking routes | Mailing list | confirmed subscription status and optional opt-in IP metadata | scrive | cmd/public.go:557 | ConfirmOptionSubscription |
| 5 | Public and tracking routes | Newsletter subscriber | subscription confirmed message page | trasferisce | cmd/public.go:564 | public.subConfirmed |

### Campaign creation and visual editing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Administrator, Campaigns, templates, media, and analytics screens, Visual email editor, Campaign, template, and transactional routes, Campaign, Email template |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Campaigns, templates, media, and analytics screens | Campaign editor save, schedule, and start controls |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Campaign | campaign saved and transitioned to draft, scheduled, or running |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Campaigns, templates, media, and analytics screens | campaign metadata, target lists, content, and schedule | attiva | static/admin/views/campaign.html:1 | admin-campaign |
| 2 | Campaigns, templates, media, and analytics screens | Visual email editor | visual template JSON over iframe postMessage | chiama | static/admin/assets/js/visual-editor.js:55 | visualeditor.render |
| 3 | Visual email editor | Campaigns, templates, media, and analytics screens | updated JSON source and compiled HTML body | trasferisce | static/admin/assets/js/visual-editor.js:94 | visualeditor.change |
| 4 | Campaigns, templates, media, and analytics screens | Campaign, template, and transactional routes | POST /api/campaigns, PUT /api/campaigns/:id, and PUT /api/campaigns/:id/status | chiama | static/admin/assets/js/views/campaign.js:293 | '/campaigns' |
| 5 | Email template | Campaign, template, and transactional routes | template HTML/visual source for compilation and preview | legge | cmd/campaigns.go:934 | CompileTemplate |
| 6 | Campaign, template, and transactional routes | Campaign | campaign record, list associations, attachments, and running or scheduled status | scrive | cmd/campaigns.go:530 | a.core.CreateCampaign |

### Campaign batch dispatch

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Campaign dispatch engine, Campaign, Subscriber, Media item, Tracking analytics, SMTP mail server, HTTP postback messenger, Notification mailer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Campaign dispatch engine | scanCampaigns ticker every 5 seconds polling PostgreSQL for active campaigns |

**Effects**

| kind | node | what |
| --- | --- | --- |
| sent message | SMTP mail server | campaign emails delivered |
| sent message | HTTP postback messenger | JSON postback messages posted |
| state change | Campaign | sent count, checkpoint, and final status updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Campaign | Campaign dispatch engine | running or due scheduled campaigns polled every 5 seconds | legge | internal/manager/manager.go:496 | scanCampaigns |
| 2 | Subscriber | Campaign dispatch engine | batches of eligible subscribers after last_subscriber_id | legge | internal/manager/manager.go:323 | p.NextSubscribers() |
| 3 | Media item | Campaign dispatch engine | campaign file attachments and inline cid images | legge | internal/manager/manager.go:757 | GetAttachment |
| 4 | Campaign dispatch engine | Tracking analytics | registered tracked link UUIDs | scrive | internal/manager/manager.go:679 | m.store.CreateLink(url) |
| 5 | Campaign dispatch engine | SMTP mail server | rate-limited rendered emails with List-Unsubscribe and tracking headers | chiama | internal/manager/manager.go:594 | m.messengers[msg.Campaign.Messenger].Push(out) |
| 6 | Campaign dispatch engine | HTTP postback messenger | JSON message payloads for postback-configured campaigns | chiama | internal/messenger/postback/postback.go:141 | p.exec(http.MethodPost |
| 7 | Campaign dispatch engine | Campaign | sent counts, subscriber checkpoint, and finished or paused status | scrive | internal/manager/manager.go:659 | m.store.NextCampaigns |
| 8 | Campaign dispatch engine | Notification mailer | campaign status summary for admin notification emails | chiama | internal/manager/manager.go:208 | notifs.TplCampaignStatus |

### Transactional message dispatch

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | API client, Campaign, template, and transactional routes, Subscriber, Email template, Campaign dispatch engine, SMTP mail server, HTTP postback messenger |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Campaign, template, and transactional routes | POST /api/tx |

**Effects**

| kind | node | what |
| --- | --- | --- |
| sent message | SMTP mail server | transactional email delivered |
| sent message | HTTP postback messenger | transactional postback delivered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | Campaign, template, and transactional routes | POST /api/tx with recipient, template ID, variables, and optional attachments | chiama | cmd/handlers.go:245 | a.SendTxMessage |
| 2 | Subscriber | Campaign, template, and transactional routes | subscriber profile and attributes | legge | cmd/tx.go:122 | a.core.GetSubscriber |
| 3 | Email template | Campaign, template, and transactional routes | cached compiled transactional template | legge | cmd/tx.go:83 | a.manager.GetTpl |
| 4 | Campaign, template, and transactional routes | Campaign dispatch engine | rendered transactional message queued on msgQ | chiama | cmd/tx.go:184 | a.manager.PushMessage(msg) |
| 5 | Campaign dispatch engine | SMTP mail server | transactional email delivery | chiama | internal/manager/manager.go:626 | m.messengers[msg.Messenger].Push(msg) |
| 6 | Campaign dispatch engine | HTTP postback messenger | transactional postback delivery when messenger is a postback backend | chiama | internal/messenger/postback/postback.go:97 | func (p *Postback) Push |

### Campaign open and link click tracking

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo, dati |
| nodes | Newsletter subscriber, Public and tracking routes, Tracking analytics |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Public and tracking routes | GET /campaign/:campUUID/:subUUID/px.png and GET /link/:linkUUID/:campUUID/:subUUID |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Tracking analytics | campaign_views and link_clicks recorded when tracking is enabled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Newsletter subscriber | Public and tracking routes | tracking pixel request GET /campaign/:campUUID/:subUUID/px.png or link click GET /link/:linkUUID/:campUUID/:subUUID | attiva | cmd/handlers.go:328 | a.LinkRedirect |
| 2 | Public and tracking routes | Tracking analytics | campaign view row or link click row | scrive | cmd/public.go:750 | a.core.RegisterCampaignView |
| 3 | Tracking analytics | Public and tracking routes | resolved destination URL for link UUID | legge | cmd/public.go:721 | a.core.RegisterCampaignLinkClick |
| 4 | Public and tracking routes | Newsletter subscriber | 1x1 transparent PNG or 307 redirect to destination URL | trasferisce | cmd/public.go:727 | c.Redirect(http.StatusTemporaryRedirect, url) |

### Public campaign archive browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Newsletter subscriber, Public archive pages, Public and tracking routes, Campaign |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Public archive pages | GET /archive, /archive.xml, /archive/:id, /archive/latest, /archive/list/:listUUID, /api/public/archive |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Public archive pages | archived newsletter issues and RSS feed served |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Newsletter subscriber | Public archive pages | request for /archive, /archive/:id, /archive/list/:listUUID, or /archive.xml | attiva | static/public/templates/home.html:12 | /archive |
| 2 | Public archive pages | Public and tracking routes | archive HTML, JSON, or RSS feed route | chiama | cmd/handlers.go:333 | a.CampaignArchivesPage |
| 3 | Campaign | Public and tracking routes | archived campaigns and rendered HTML bodies | legge | cmd/archive.go:105 | getCampaignArchives |
| 4 | Public and tracking routes | Newsletter subscriber | archive HTML page, RSS XML feed, or JSON listing | trasferisce | cmd/archive.go:93 | feed.WriteRss(c.Response()) |

### Subscriber unsubscription and preference update

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Newsletter subscriber, Subscription and privacy page, Public and tracking routes, Mailing list, Notification mailer, SMTP mail server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Subscription and privacy page | Unsubscribe, manage-link request, and preference forms on /subscription/:campUUID/:subUUID |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Mailing list | subscriber unsubscribed, blocklisted, or preferences updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Newsletter subscriber | Subscription and privacy page | unsubscribe click, manage-link request, or updated name and list selections | attiva | static/public/templates/subscription.html:15 | class="unsub-form" |
| 2 | Subscription and privacy page | Public and tracking routes | POST /subscription/:campUUID/:subUUID | chiama | cmd/handlers.go:323 | a.SubscriptionPrefs |
| 3 | Public and tracking routes | Notification mailer | short-lived signed preference management link email when requested | chiama | cmd/public.go:981 | notifs.TplSubscriberManage |
| 4 | Notification mailer | SMTP mail server | management verification link email | chiama | internal/notifs/notifs.go:112 | no.em.Push(m) |
| 5 | Public and tracking routes | Mailing list | unsubscribed status, blocklist status, or updated subscriber name and list preferences | scrive | cmd/public.go:416 | UnsubscribeByCampaign |

### Subscriber self-service data export and erasure

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Newsletter subscriber, Subscription and privacy page, Public and tracking routes, Subscriber, Tracking analytics, SMTP mail server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Subscription and privacy page | Export and Wipe actions authenticated by emailed manage link |

**Effects**

| kind | node | what |
| --- | --- | --- |
| sent message | SMTP mail server | data.json export emailed to subscriber |
| state change | Subscriber | subscriber record erased from database |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Newsletter subscriber | Subscription and privacy page | click on Export data or Wipe data using emailed auth link | attiva | static/public/templates/subscription.html:67 | id="data-form" |
| 2 | Subscription and privacy page | Public and tracking routes | POST /subscription/export/:subUUID or POST /subscription/wipe/:subUUID | chiama | cmd/handlers.go:326 | SelfExportSubscriberData |
| 3 | Tracking analytics | Public and tracking routes | subscriber profile, subscriptions, campaign views, and link clicks | legge | cmd/public.go:774 | a.exportSubscriberData |
| 4 | Public and tracking routes | SMTP mail server | personal data JSON archive emailed as data.json attachment | chiama | cmd/public.go:794 | a.emailMsgr.Push( |
| 5 | Public and tracking routes | Subscriber | permanent deletion of subscriber profile and list memberships | scrive | cmd/public.go:827 | a.core.DeleteSubscribers |

### Bulk subscriber CSV and ZIP import

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, operativo |
| nodes | Administrator, Subscribers, import, and bounces screens, Subscriber and list routes, Subscriber, Mailing list, Tracking analytics, Notification mailer, SMTP mail server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Subscribers, import, and bounces screens | Import upload form on /admin/subscribers/import |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Subscriber | bulk subscribers inserted, updated, or blocklisted |
| sent message | SMTP mail server | import summary emailed to admin notify_emails |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Subscribers, import, and bounces screens | CSV or ZIP file, mode, delimiter, and target lists | attiva | static/admin/views/import.html:21 | onUpload |
| 2 | Subscribers, import, and bounces screens | Subscriber and list routes | multipart POST /api/import/subscribers and status/log polling | chiama | static/admin/assets/js/views/import.js:110 | /import/subscribers |
| 3 | Subscriber and list routes | Subscriber | batched transactional subscriber upserts or blocklists (10,000 rows per batch) | scrive | cmd/import.go:157 | a.importer.NewSession(opt) |
| 4 | Subscriber and list routes | Mailing list | list membership inserts and updated list timestamps | scrive | cmd/init.go:752 | UpdateListsDate |
| 5 | Subscriber and list routes | Tracking analytics | materialized view refresh on import completion | scrive | cmd/init.go:758 | core.RefreshMatViews(true) |
| 6 | Subscriber and list routes | Notification mailer | import completion summary notification | chiama | cmd/init.go:761 | notifs.TplImport |
| 7 | Notification mailer | SMTP mail server | admin import status email | chiama | internal/notifs/notifs.go:112 | no.em.Push(m) |

### Subscriber CSV export

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Administrator, Subscribers, import, and bounces screens, Subscriber and list routes, Subscriber |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Subscribers, import, and bounces screens | Export subscribers button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Subscriber and list routes | gzip CSV stream downloaded by browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Subscribers, import, and bounces screens | export action on filtered subscriber list or SQL query | attiva | static/admin/assets/js/views/subscribers.js:208 | subscribers/export |
| 2 | Subscribers, import, and bounces screens | Subscriber and list routes | GET /api/subscribers/export with query and column parameters | chiama | cmd/handlers.go:191 | a.ExportSubscribers |
| 3 | Subscriber | Subscriber and list routes | batched readonly-transaction subscriber rows | legge | cmd/subscribers.go:466 | func (a *App) ExportSubscribers |
| 4 | Subscriber and list routes | Administrator | gzip-compressed streaming CSV download | trasferisce | cmd/handlers.go:191 | GzipWithConfig |

### Media upload and storage

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Administrator, Campaigns, templates, media, and analytics screens, Media routes and storage adapter, Media upload directory, AWS S3, Media item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Campaigns, templates, media, and analytics screens | Media gallery or rich-text editor file upload |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Media upload directory | file and thumbnail saved on local disk |
| state change | AWS S3 | file and thumbnail uploaded to S3 bucket |
| state change | Media item | media row inserted in PostgreSQL |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Campaigns, templates, media, and analytics screens | selected image or attachment file | attiva | static/admin/partials/media-gallery.html:34 | onUpload |
| 2 | Campaigns, templates, media, and analytics screens | Media routes and storage adapter | multipart POST /api/media | chiama | static/admin/assets/js/views/media.js:81 | ${urls.api}/media |
| 3 | Media routes and storage adapter | Media upload directory | uploaded file and resized thumbnail written to disk when upload.provider is filesystem | scrive | internal/media/providers/filesystem/filesystem.go:37 | os.OpenFile |
| 4 | Media routes and storage adapter | AWS S3 | uploaded object and thumbnail pushed via simples3 when upload.provider is s3 | scrive | internal/media/providers/s3/s3.go:84 | c.s3.FilePut(p) |
| 5 | AWS S3 | Media routes and storage adapter | proxied object bytes on S3 public_url path or campaign attachment download | legge | internal/media/providers/s3/s3.go:120 | c.s3.FileDownload |
| 6 | Media routes and storage adapter | Media item | media metadata row with filename, thumbnail, MIME type, and provider | scrive | cmd/media.go:229 | a.core.InsertMedia |

### Bounce webhook ingestion

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | AWS Simple Email Service, AWS Notification Service, Azure Communication Services, Sendgrid, Postmark, ForwardEmail, Lettermint, API client, Bounce webhooks and manager, Bounce record, Subscriber |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Bounce webhooks and manager | POST /webhooks/service/:service and POST /webhooks/bounce |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Bounce record | bounce rows recorded |
| state change | Subscriber | subscriber blocklisted or deleted per bounce.actions rules |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | AWS Simple Email Service | Bounce webhooks and manager | SNS bounce or subscription confirmation POST /webhooks/service/ses | chiama | cmd/bounce.go:268 | service == "ses" |
| 2 | AWS Notification Service | Bounce webhooks and manager | X.509 signing certificate fetched to verify SNS signatures | legge | internal/bounce/webhooks/ses.go:251 | http.Get(certURL) |
| 3 | Bounce webhooks and manager | AWS Notification Service | SNS topic subscription confirmation GET | chiama | internal/bounce/webhooks/ses.go:107 | http.Get(u) |
| 4 | Azure Communication Services | Bounce webhooks and manager | Event Grid validation or bounce POST /webhooks/service/azure | chiama | cmd/bounce.go:292 | service == "azure" |
| 5 | Sendgrid | Bounce webhooks and manager | signed Event Webhook POST /webhooks/service/sendgrid | chiama | cmd/bounce.go:317 | service == "sendgrid" |
| 6 | Postmark | Bounce webhooks and manager | bounce webhook POST /webhooks/service/postmark | chiama | cmd/bounce.go:332 | service == "postmark" |
| 7 | ForwardEmail | Bounce webhooks and manager | signed bounce webhook POST /webhooks/service/forwardemail | chiama | cmd/bounce.go:345 | service == "forwardemail" |
| 8 | Lettermint | Bounce webhooks and manager | signed bounce webhook POST /webhooks/service/lettermint | chiama | cmd/bounce.go:362 | service == "lettermint" |
| 9 | API client | Bounce webhooks and manager | authenticated custom bounce POST /webhooks/bounce | chiama | cmd/handlers.go:273 | POST("/webhooks/bounce" |
| 10 | Bounce webhooks and manager | Bounce record | queued bounce persisted to bounces table | scrive | internal/bounce/bounce.go:140 | m.opt.RecordBounceCB(b) |
| 11 | Bounce webhooks and manager | Subscriber | automatic blocklist or deletion when bounce threshold is reached | scrive | internal/core/bounces.go:64 | func (c *Core) RecordBounce |

### Bounce mailbox POP3 scan

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | POP3 bounce mailbox, Bounce webhooks and manager, Bounce record, Subscriber |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Bounce webhooks and manager | runMailboxScanner loop sleeping scan_interval (default 15m) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | POP3 bounce mailbox | processed bounce emails deleted from mailbox |
| state change | Bounce record | bounces recorded in PostgreSQL |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | POP3 bounce mailbox | Bounce webhooks and manager | DSN and ARF bounce messages retrieved on scan_interval | legge | internal/bounce/mailbox/pop.go:116 | c.RetrRaw(id) |
| 2 | Bounce webhooks and manager | POP3 bounce mailbox | DELE commands removing scanned bounce messages | scrive | internal/bounce/mailbox/pop.go:135 | c.Dele(id) |
| 3 | Bounce webhooks and manager | Bounce record | classified hard, soft, or complaint bounce records | scrive | internal/bounce/bounce.go:140 | m.opt.RecordBounceCB(b) |
| 4 | Bounce webhooks and manager | Subscriber | subscriber blocklist or delete when threshold exceeded | scrive | internal/core/bounces.go:64 | func (c *Core) RecordBounce |

### Settings update and server reload

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale, tecnico |
| nodes | Administrator, Settings, logs, and maintenance screens, Admin, users, roles, and settings routes, Application settings, SMTP mail server, Database installer and migrator |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings, logs, and maintenance screens | Settings save, SMTP test, and restart buttons |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Application settings | settings persisted in PostgreSQL |
| state change | Database installer and migrator | process respawns cleanly with refreshed settings when no campaign is running |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Settings, logs, and maintenance screens | edited settings or SMTP test click | attiva | static/admin/views/settings.html:11 | onSubmit |
| 2 | Settings, logs, and maintenance screens | Admin, users, roles, and settings routes | PUT /api/settings, POST /api/settings/smtp/test, or POST /api/admin/reload | chiama | static/admin/assets/js/views/settings.js:455 | '/settings' |
| 3 | Admin, users, roles, and settings routes | SMTP mail server | optional test email verification | chiama | cmd/settings.go:500 | func (a *App) TestSMTPSettings |
| 4 | Admin, users, roles, and settings routes | Application settings | validated settings rows written to PostgreSQL | scrive | cmd/settings.go:170 | a.core.UpdateSettings |
| 5 | Admin, users, roles, and settings routes | Database installer and migrator | SIGHUP signal triggering graceful shutdown and syscall.Exec respawn | attiva | cmd/settings.go:471 | a.chReload <- syscall.SIGHUP |

### Server error event streaming and log inspection

| field | value |
| --- | --- |
| area | amministrazione |
| types | tecnico |
| nodes | Administrator, Admin shell, Settings, logs, and maintenance screens, Admin, users, roles, and settings routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Admin shell | listenErrorEvents() on page load for users with settings:get |
| rotta | Settings, logs, and maintenance screens | GET /admin/settings/logs |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Admin shell | real-time error toasts displayed |
| shown value | Settings, logs, and maintenance screens | buffered 5000-line server log rendered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin shell | Admin, users, roles, and settings routes | Server-Sent Events subscription GET /api/events?type=error | chiama | static/admin/assets/js/main.js:90 | new EventSource( |
| 2 | Admin, users, roles, and settings routes | Admin shell | streamed server error log events | trasferisce | cmd/events.go:15 | func (a *App) EventStream |
| 3 | Admin shell | Administrator | error toast notifications in browser | trasferisce | static/admin/assets/js/main.js:113 | u.toast( |
| 4 | Administrator | Settings, logs, and maintenance screens | opening /admin/settings/logs | attiva | static/admin/views/logs.html:1 | admin-logs |
| 5 | Settings, logs, and maintenance screens | Admin, users, roles, and settings routes | GET /api/logs | chiama | static/admin/assets/js/views/logs.js:38 | ${urls.api}/logs |

### Users, roles, and maintenance garbage collection

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Users, roles, and profile screens, Settings, logs, and maintenance screens, Admin, users, roles, and settings routes, User and role, Subscriber, Tracking analytics, Notification mailer, SMTP mail server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Users, roles, and profile screens | User, role, and profile management controls |
| controllo dell'interfaccia | Settings, logs, and maintenance screens | Maintenance cleanup actions |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User and role | users and roles persisted and API user cache refreshed |
| state change | Subscriber | stale subscribers pruned |
| state change | Tracking analytics | old analytics rows removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Users, roles, and profile screens | user/role edits, email change request, or TOTP setup | attiva | static/admin/views/user.html:26 | onSubmit |
| 2 | Users, roles, and profile screens | Admin, users, roles, and settings routes | CRUD requests to /api/users, /api/roles/*, /api/profile, and /api/profile/email | chiama | static/admin/assets/js/views/users.js:98 | '/users' |
| 3 | Admin, users, roles, and settings routes | User and role | created or updated user accounts, API tokens, and RBAC roles | scrive | cmd/users.go:228 | func (a *App) CreateUser |
| 4 | Admin, users, roles, and settings routes | Notification mailer | email change verification email | chiama | cmd/users.go:461 | func (a *App) RequestEmailChange |
| 5 | Notification mailer | SMTP mail server | verification link email | chiama | internal/notifs/notifs.go:112 | no.em.Push(m) |
| 6 | Administrator | Settings, logs, and maintenance screens | garbage-collection triggers for orphan/blocklisted subscribers, unconfirmed subscriptions, or old analytics | attiva | static/admin/views/maintenance.html:1 | admin-maintenance |
| 7 | Settings, logs, and maintenance screens | Admin, users, roles, and settings routes | DELETE /api/maintenance/* requests | chiama | static/admin/assets/js/views/maintenance.js:56 | /maintenance/subscribers/ |
| 8 | Admin, users, roles, and settings routes | Subscriber | deletion of orphan, blocklisted, or unconfirmed subscriber records | scrive | cmd/maintenance.go:42 | func (a *App) GCSubscribers |
| 9 | Admin, users, roles, and settings routes | Tracking analytics | pruning of aged campaign_views and link_clicks rows | scrive | cmd/maintenance.go:88 | func (a *App) GCCampaignAnalytics |

### Database initialization and server startup

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Developer, Database installer and migrator, Config file, Database, Application settings, Postgres |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Database installer and migrator | ./listmonk [--install] [--upgrade] [--config config.toml] |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Database | PostgreSQL schema installed or migrated to latest version |
| state change | Database installer and migrator | Echo HTTP server listening on app.address and background loops started |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Database installer and migrator | listmonk --install, --upgrade, or server start command | attiva | cmd/main.go:103 | func initApp() |
| 2 | Config file | Database installer and migrator | TOML database and server address settings (merged with LISTMONK_* env vars) | legge | cmd/main.go:127 | initConfigFiles( |
| 3 | Database installer and migrator | Postgres | PostgreSQL connection pool opened via sqlx | chiama | cmd/init.go:385 | sqlx.Connect("postgres" |
| 4 | Database installer and migrator | Database | schema.sql execution, seed data, optional superadmin creation, or sequential migrations | scrive | cmd/install.go:129 | db.Exec(string(q)) |
| 5 | Application settings | Database installer and migrator | runtime settings loaded from PostgreSQL into Koanf before starting HTTP server and workers | legge | cmd/main.go:199 | initSettings( |

### Scheduled materialized view refresh and database vacuum

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Scheduled maintenance jobs, Tracking analytics, Postgres |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Scheduled maintenance jobs | cron schedules app.cache_slow_queries_interval (default 0 3 * * *) and maintenance.db.vacuum_cron_interval (default 0 2 * * *) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Tracking analytics | cached aggregate views refreshed |
| state change | Postgres | dead tuples reclaimed and planner stats updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Scheduled maintenance jobs | Tracking analytics | concurrent refresh of dashboard and list materialized views on app.cache_slow_queries_interval | scrive | cmd/init.go:1255 | co.RefreshMatViews(true) |
| 2 | Scheduled maintenance jobs | Postgres | VACUUM ANALYZE executed on maintenance.db.vacuum_cron_interval | chiama | cmd/maintenance.go:193 | db.Exec("VACUUM ANALYZE") |

### Daily remote version check

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Update checker, listmonk update server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Update checker | 24-hour ticker started from cmd/main.go after 15-minute startup delay |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Update checker | global a.update status exposed via /api/config to admin UI notices |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Update checker | listmonk update server | HTTP GET /update.json every 24 hours when app.check_updates is true | chiama | cmd/updates.go:44 | http.Get(updateCheckURL) |
| 2 | listmonk update server | Update checker | latest release semver and upgrade notice messages | trasferisce | cmd/updates.go:63 | json.Unmarshal(b, &out) |

### Asset build, container release, and docs deployment

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Deployment and build files, Maintenance scripts, Visual email editor, Admin web app, Backend server, CI and release workflows, Nightly release workflow, Docs publish workflow, Documentation and marketing sites, Github Actions, GitHub, Docker Hub, Github Pages, Openai |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Deployment and build files | make dist / goreleaser release |
| evento del repository | CI and release workflows | pull request or v* tag push |
| orario | Nightly release workflow | cron 0 2 * * * |
| evento del repository | Docs publish workflow | push to master on docs/** |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Backend server | self-contained listmonk binary with embedded assets built |
| state change | Docker Hub | release and nightly container images published |
| state change | Github Pages | listmonk.app site and docs deployed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Deployment and build files | make dist or git tag / push | attiva | Makefile:123 | dist: $(STUFFBIN) build build-frontend |
| 2 | Maintenance scripts | GitHub | Feather icons archive download in scripts/build-icons.py | chiama | scripts/build-icons.py:28 | urlretrieve(FEATHER_ZIP_URL |
| 3 | Maintenance scripts | Openai | optional i18n JSON translation via scripts/translate-i18n.py | chiama | scripts/translate-i18n.py:21 | chat.completions.create |
| 4 | Deployment and build files | Visual email editor | Vite UMD build (bun --bun run build) | attiva | Makefile:104 | bun --bun run build |
| 5 | Visual email editor | Admin web app | email-builder.umd.js copied into static/admin/dist/email-builder | trasferisce | static/admin/build.mjs:28 | email-builder/dist |
| 6 | Admin web app | Backend server | compressed static/admin/dist bundle stuffed into ./listmonk binary via stuffbin | trasferisce | Makefile:130 | $(STUFFBIN) -a stuff |
| 7 | Github Actions | CI and release workflows | PR build sanity check and v* tag release execution | attiva | .github/workflows/release.yml:59 | goreleaser/goreleaser-action |
| 8 | Github Actions | Nightly release workflow | daily 02:00 UTC nightly snapshot build | attiva | .github/workflows/nightly.yml:95 | run: make dist |
| 9 | CI and release workflows | Docker Hub | multi-arch listmonk/listmonk image push | scrive | .github/workflows/release.yml:38 | docker/login-action |
| 10 | Nightly release workflow | Docker Hub | multi-arch nightly image and manifest push | scrive | .github/workflows/nightly.yml:111 | docker push listmonk/listmonk:nightly-amd64 |
| 11 | CI and release workflows | GitHub | release tarballs and GHCR images | scrive | .github/workflows/release.yml:46 | registry: ghcr.io |
| 12 | Nightly release workflow | GitHub | nightly GitHub release and GHCR images | scrive | .github/workflows/nightly.yml:145 | gh release create nightly |
| 13 | Github Actions | Docs publish workflow | push to master touching docs/** | attiva | .github/workflows/github-pages.yml:8 | 'docs/**' |
| 14 | Docs publish workflow | Documentation and marketing sites | Hugo site, MkDocs docs, i18n app, and Swagger UI generation | attiva | .github/workflows/github-pages.yml:48 | hugo -s docs/site |
| 15 | Docs publish workflow | Github Pages | published docs/publish directory deployed to gh-pages | scrive | .github/workflows/github-pages.yml:67 | peaceiris/actions-gh-pages |

### Playwright end-to-end test execution

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, End-to-end test suite, Backend server, Postgres, Mailhog, Admin web app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | End-to-end test suite | bun run test (playwright test) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | End-to-end test suite | Playwright test report confirming admin UI and email flows |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | End-to-end test suite | bun run test inside tests/ | attiva | tests/package.json:7 | "test": "playwright test" |
| 2 | End-to-end test suite | Backend server | fresh DB reinstall and ./listmonk server launch on port 9000 | attiva | tests/playwright.config.js:28 | --install --yes |
| 3 | End-to-end test suite | Postgres | SMTP and bounce settings SQL updates via psql | scrive | tests/helpers.js:85 | UPDATE settings SET value |
| 4 | End-to-end test suite | Admin web app | headless Chromium navigation and UI assertions across 10 spec files | chiama | tests/helpers.js:43 | /admin/login?next=/admin/lists |
| 5 | Mailhog | End-to-end test suite | captured outgoing emails fetched from /api/v2/messages for assertions | legge | tests/helpers.js:59 | /api/v2/messages |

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
| npm-package | static/admin | static/admin/package.json |
| npm-package | static/admin/assets/js/email-builder | static/admin/assets/js/email-builder/package.json |
| npm-package | tests | tests/package.json |
| python-project | scripts | scripts/requirements.txt |
| python-project | docs/docs | docs/docs/requirements.txt |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | build |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/knadh/listmonk | . | go | go.mod | go.sum | go, sql, html, shell, dockerfile, makefile | `[{"tool": "go", "version": "1.27.3", "declared_in": "go.mod"}, {"tool": "go", "version": "1.26.1", "declared_in": ".go-version"}, {"tool": "go", "version": "1.27.3", "declared_in": "dev/app.Dockerfile"}, {"tool": "go", "version": "1.27.3", "declared_in": ".github/workflows/build-sanity.yml"}]` | go, echo, postgresql, sqlx, lib-pq, goyesql, koanf, pflag, stuffbin, smtppool, go-pop3, simples3, go-oidc, oauth2, simplesessions, altcha, hcaptcha, otp, goldmark, sprig, cron, easyjson, docker, docker-compose, goreleaser, systemd, make | `{"command": "./listmonk", "declared_in": "Dockerfile:26", "port": 9000}` | `{"command": "go test ./...", "declared_in": "Makefile:118", "runner": "go test", "source": "project"}` |  |
| listmonk-admin | static/admin | bun | static/admin/package.json | static/admin/bun.lock | javascript, css, html | `[{"tool": "bun", "version": "1.3.14", "declared_in": ".github/workflows/build-sanity.yml"}, {"tool": "bun", "version": "1.4.3", "declared_in": "dev/app.Dockerfile"}]` | bun, alpinejs, oat, codemirror, chartjs, squire-rte, altcha |  |  | `{"command": "bun run build", "declared_in": "static/admin/package.json:8"}` |
| @listmonk/email-builder | static/admin/assets/js/email-builder | bun | static/admin/assets/js/email-builder/package.json | static/admin/assets/js/email-builder/bun.lock | typescript, html | `[{"tool": "bun", "version": "1.3.14", "declared_in": "static/admin/assets/js/email-builder/package.json"}]` | bun, react, typescript, vite, mui, emotion, zustand, zod, highlightjs, prettier, eslint, terser |  |  | `{"command": "vite build", "declared_in": "static/admin/assets/js/email-builder/package.json:7"}` |
| listmonk-tests | tests | bun | tests/package.json | tests/bun.lock | javascript | `[{"tool": "bun", "version": "1.4.3", "declared_in": "dev/app.Dockerfile"}]` | bun, playwright, mailhog, postgresql |  | `{"command": "playwright test", "declared_in": "tests/package.json:7", "runner": "playwright", "source": "project"}` |  |
|  | scripts | pip | scripts/requirements.txt |  | python, shell | `[{"tool": "python", "version": "3.x", "declared_in": ".github/workflows/build-sanity.yml"}]` | python, openai, pg8000, bash, jq |  |  |  |
|  | docs/docs | pip | docs/docs/requirements.txt |  | markdown, css, yaml | `[{"tool": "python", "version": "3.x", "declared_in": ".github/workflows/github-pages.yml"}, {"tool": "hugo", "version": "0.68.3", "declared_in": ".github/workflows/github-pages.yml"}]` | python, mkdocs, mkdocs-material, hugo, vuejs |  |  |  |

## 7. Edges between modules

| kind | from | to | at | note |
| --- | --- | --- | --- | --- |
| bundles_output | listmonk-admin | @listmonk/email-builder | static/admin/build.mjs:28 | copies email-builder/dist into static/admin/dist/email-builder and loads email-builder.umd.js in visual-editor.js:23 |
| embeds_assets | github.com/knadh/listmonk | listmonk-admin | Makefile:45 | stuffs static/admin/dist into the Go binary via stuffbin and serves it at /admin/static/* (cmd/init.go:1110) |
| calls_http_api | listmonk-admin | github.com/knadh/listmonk | static/admin/assets/js/main.js:178 | admin JS views call /api/* JSON endpoints and /api/events SSE stream |
| tests_e2e | listmonk-tests | github.com/knadh/listmonk | tests/playwright.config.js:28 | spawns ./listmonk --install --yes and drives admin UI against http://localhost:9000 |
| build_asset_generator | github.com/knadh/listmonk | scripts | Makefile:85 | build-icons target runs scripts/build-icons.py to generate static/admin/assets/static/icons.svg |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | database | go.mod:30, cmd/init.go:385, docker-compose.yml:47 | postgresql | cmd/init.go::initDB, cmd/install.go::install, cmd/upgrade.go::upgrade, internal/auth/auth.go::New, scripts/populate-dummy.py, tests/helpers.js |  |
| SMTP mail server | servizio o API | go.mod:27, schema.sql:280 |  | internal/messenger/email/email.go::New, internal/messenger/email/email.go::Push, internal/notifs/notifs.go::Notify |  |
| POP3 bounce mailbox | servizio o API | go.mod:15, schema.sql:293 |  | internal/bounce/mailbox/pop.go::NewPOP, internal/bounce/mailbox/pop.go::Scan |  |
| HTTP postback messenger | servizio o API | schema.sql:282, cmd/init.go:824 |  | internal/messenger/postback/postback.go::Push, internal/messenger/postback/postback.go::exec |  |
|  | servizio o API | go.mod:33, schema.sql:278 | aws.s3 | internal/media/providers/s3/s3.go::Put, internal/media/providers/s3/s3.go::GetBlob, internal/media/providers/s3/s3.go::Delete |  |
| OIDC identity provider | autenticazione | go.mod:8, schema.sql:270 |  | internal/auth/auth.go::initOIDC, internal/auth/auth.go::ExchangeOIDCToken, internal/auth/auth.go::GetOIDCLogoutURL, cmd/auth.go::OIDCLogin |  |
|  | servizio o API | internal/captcha/captcha.go:20, static/public/templates/subscription-form.html:41 | hcaptcha | internal/captcha/captcha.go::verifyHCaptcha, static/public/templates/subscription-form.html | https://hcaptcha.com/siteverify |
|  | servizio o API | schema.sql:286, cmd/bounce.go:268 | aws.ses | internal/bounce/webhooks/ses.go::ProcessBounce |  |
|  | servizio o API | internal/bounce/webhooks/ses.go:26 | aws.sns | internal/bounce/webhooks/ses.go::ProcessSubscription, internal/bounce/webhooks/ses.go::getCert |  |
|  | servizio o API | schema.sql:287, cmd/bounce.go:292 | azure | internal/bounce/webhooks/azure.go::ProcessBounce, internal/bounce/webhooks/azure.go::ProcessSubscription |  |
|  | servizio o API | schema.sql:288, cmd/bounce.go:317 | sendgrid | internal/bounce/webhooks/sendgrid.go::ProcessBounce |  |
|  | servizio o API | schema.sql:289, cmd/bounce.go:332 | postmark | internal/bounce/webhooks/postmark.go::ProcessBounce |  |
| ForwardEmail | servizio o API | schema.sql:290, cmd/bounce.go:345 |  | internal/bounce/webhooks/forwardemail.go::ProcessBounce |  |
| Lettermint | servizio o API | schema.sql:291, cmd/bounce.go:362 |  | internal/bounce/webhooks/lettermint.go::ProcessBounce |  |
| listmonk update server | servizio o API | cmd/updates.go:13 |  | cmd/updates.go::checkUpdates | https://update.listmonk.app/update.json |
|  | servizio o API | scripts/requirements.txt:1, scripts/translate-i18n.py:6 | openai | scripts/translate-i18n.py |  |
|  | servizio o API | dev/docker-compose.yml:9, tests/playwright.config.js:6 | mailhog | tests/helpers.js, tests/global-setup.js |  |
|  | servizio o API | dev/docker-compose.yml:3 | adminer |  |  |
|  | servizio o API | .github/workflows/build-sanity.yml:1, .github/workflows/release.yml:1, .github/workflows/nightly.yml:1 | github.actions | .github/workflows/build-sanity.yml, .github/workflows/release.yml, .github/workflows/nightly.yml, .github/workflows/github-pages.yml, .github/workflows/issues.yml |  |
|  | servizio o API | scripts/build-icons.py:10, .github/workflows/release.yml:46, docs/i18n/main.js:1 | github | scripts/build-icons.py, .github/workflows/release.yml, .github/workflows/nightly.yml, docs/i18n/main.js |  |
|  | servizio o API | .github/workflows/github-pages.yml:67 | github.pages | .github/workflows/github-pages.yml |  |
|  | servizio o API | Dockerfile:1, dev/app.Dockerfile:1, .goreleaser.yml:53 | docker-hub | Dockerfile, dev/app.Dockerfile, .github/workflows/release.yml, .github/workflows/nightly.yml |  |

## 9. Entry points

### route

| module | method | path | handler | at | auth | literal |
| --- | --- | --- | --- | --- | --- | --- |
| github.com/knadh/listmonk | GET | /admin/custom.css | cmd/handlers.go::serveCustomAppearance | cmd/handlers.go:73 | session_or_token | /custom.css |
| github.com/knadh/listmonk | GET | /admin/custom.js | cmd/handlers.go::serveCustomAppearance | cmd/handlers.go:74 | session_or_token | /custom.js |
| github.com/knadh/listmonk | GET | /admin | cmd/dashboard.go::ViewDashboard | cmd/handlers.go:75 | session_or_token | uriAdmin |
| github.com/knadh/listmonk | GET | /admin/lists | cmd/lists.go::ViewLists | cmd/handlers.go:76 | session_or_token | /lists |
| github.com/knadh/listmonk | GET | /admin/lists/analytics | cmd/campaign_analytics.go::ViewListAnalytics | cmd/handlers.go:77 | session_or_token | /lists/analytics |
| github.com/knadh/listmonk | GET | /admin/lists/new | cmd/lists.go::ViewNewList | cmd/handlers.go:78 | session_or_token | /lists/new |
| github.com/knadh/listmonk | GET | /admin/lists/:id | cmd/lists.go::ViewList | cmd/handlers.go:79 | session_or_token | /lists/:id |
| github.com/knadh/listmonk | GET | /admin/lists/:id/edit | cmd/lists.go::ViewList | cmd/handlers.go:80 | session_or_token | /lists/:id/edit |
| github.com/knadh/listmonk | GET | /admin/lists/forms | cmd/lists.go::ViewForms | cmd/handlers.go:81 | session_or_token | /lists/forms |
| github.com/knadh/listmonk | GET | /admin/campaigns | cmd/campaigns.go::ViewCampaigns | cmd/handlers.go:82 | session_or_token | /campaigns |
| github.com/knadh/listmonk | GET | /admin/campaigns/media | cmd/media.go::ViewMedia | cmd/handlers.go:83 | session_or_token | /campaigns/media |
| github.com/knadh/listmonk | GET | /admin/campaigns/media/fragment | cmd/media.go::ViewMediaFragment | cmd/handlers.go:84 | session_or_token | /campaigns/media/fragment |
| github.com/knadh/listmonk | GET | /admin/campaigns/analytics | cmd/campaign_analytics.go::ViewCampaignAnalytics | cmd/handlers.go:85 | session_or_token | /campaigns/analytics |
| github.com/knadh/listmonk | GET | /admin/campaigns/new | cmd/campaigns.go::ViewNewCampaign | cmd/handlers.go:86 | session_or_token | /campaigns/new |
| github.com/knadh/listmonk | GET | /admin/campaigns/:id | cmd/campaigns.go::ViewCampaign | cmd/handlers.go:87 | session_or_token | /campaigns/:id |
| github.com/knadh/listmonk | GET | /admin/campaigns/:id/:tab | cmd/campaigns.go::ViewCampaign | cmd/handlers.go:88 | session_or_token | /campaigns/:id/:tab |
| github.com/knadh/listmonk | GET | /admin/templates | cmd/templates.go::ViewTemplates | cmd/handlers.go:89 | session_or_token | /templates |
| github.com/knadh/listmonk | GET | /admin/templates/new | cmd/templates.go::ViewNewTemplate | cmd/handlers.go:90 | session_or_token | /templates/new |
| github.com/knadh/listmonk | GET | /admin/templates/:id | cmd/templates.go::ViewTemplate | cmd/handlers.go:91 | session_or_token | /templates/:id |
| github.com/knadh/listmonk | GET | /admin/subscribers/import | cmd/import.go::ViewImport | cmd/handlers.go:92 | session_or_token | /subscribers/import |
| github.com/knadh/listmonk | GET | /admin/subscribers/bounces | cmd/bounce.go::ViewBounces | cmd/handlers.go:93 | session_or_token | /subscribers/bounces |
| github.com/knadh/listmonk | GET | /admin/subscribers | cmd/subscribers.go::ViewSubscribers | cmd/handlers.go:94 | session_or_token | /subscribers |
| github.com/knadh/listmonk | POST | /admin/subscribers | cmd/subscribers.go::ViewSubscribers | cmd/handlers.go:95 | session_or_token | /subscribers |
| github.com/knadh/listmonk | GET | /admin/subscribers/lists/:id | cmd/subscribers.go::ViewSubscribers | cmd/handlers.go:96 | session_or_token | /subscribers/lists/:id |
| github.com/knadh/listmonk | POST | /admin/subscribers/lists/:id | cmd/subscribers.go::ViewSubscribers | cmd/handlers.go:97 | session_or_token | /subscribers/lists/:id |
| github.com/knadh/listmonk | GET | /admin/subscribers/new | cmd/subscribers.go::ViewNewSubscriber | cmd/handlers.go:98 | session_or_token | /subscribers/new |
| github.com/knadh/listmonk | GET | /admin/subscribers/:id/edit | cmd/subscribers.go::ViewSubscriber | cmd/handlers.go:99 | session_or_token | /subscribers/:id/edit |
| github.com/knadh/listmonk | GET | /admin/subscribers/:id | cmd/subscribers.go::ViewSubscriberInfo | cmd/handlers.go:100 | session_or_token | /subscribers/:id |
| github.com/knadh/listmonk | GET | /admin/subscribers/:id/lists | cmd/subscribers.go::ViewSubscriber | cmd/handlers.go:101 | session_or_token | /subscribers/:id/lists |
| github.com/knadh/listmonk | GET | /admin/subscribers/:id/bounces | cmd/subscribers.go::ViewSubscriberBounces | cmd/handlers.go:102 | session_or_token | /subscribers/:id/bounces |
| github.com/knadh/listmonk | GET | /admin/users | cmd/users.go::ViewUsers | cmd/handlers.go:105 | session_or_token | /users |
| github.com/knadh/listmonk | GET | /admin/users/new | cmd/users.go::ViewUser | cmd/handlers.go:106 | session_or_token | /users/new |
| github.com/knadh/listmonk | GET | /admin/users/roles | cmd/roles.go::ViewUserRoles | cmd/handlers.go:107 | session_or_token | /users/roles |
| github.com/knadh/listmonk | GET | /admin/users/roles/new | cmd/roles.go::ViewUserRole | cmd/handlers.go:108 | session_or_token | /users/roles/new |
| github.com/knadh/listmonk | GET | /admin/users/roles/lists | cmd/roles.go::ViewListRoles | cmd/handlers.go:109 | session_or_token | /users/roles/lists |
| github.com/knadh/listmonk | GET | /admin/users/roles/lists/new | cmd/roles.go::ViewListRole | cmd/handlers.go:110 | session_or_token | /users/roles/lists/new |
| github.com/knadh/listmonk | GET | /admin/users/roles/lists/:id | cmd/roles.go::ViewListRole | cmd/handlers.go:111 | session_or_token | /users/roles/lists/:id |
| github.com/knadh/listmonk | GET | /admin/users/roles/:id | cmd/roles.go::ViewUserRole | cmd/handlers.go:112 | session_or_token | /users/roles/:id |
| github.com/knadh/listmonk | GET | /admin/users/:id | cmd/users.go::ViewUser | cmd/handlers.go:113 | session_or_token | /users/:id |
| github.com/knadh/listmonk | GET | /admin/user/profile | cmd/users.go::ViewProfile | cmd/handlers.go:114 | session_or_token | /user/profile |
| github.com/knadh/listmonk | GET | /admin/settings | cmd/settings.go::ViewSettings | cmd/handlers.go:117 | session_or_token | /settings |
| github.com/knadh/listmonk | GET | /admin/settings/logs | cmd/settings.go::ViewLogs | cmd/handlers.go:118 | session_or_token | /settings/logs |
| github.com/knadh/listmonk | GET | /admin/settings/maintenance | cmd/maintenance.go::ViewMaintenance | cmd/handlers.go:119 | session_or_token | /settings/maintenance |
| github.com/knadh/listmonk | GET | /api/health | cmd/handlers.go::HealthCheck | cmd/handlers.go:145 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/config | cmd/admin.go::GetServerConfig | cmd/handlers.go:146 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/lang/:lang | cmd/i18n.go::GetI18nLang | cmd/handlers.go:147 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/dashboard/charts | cmd/admin.go::GetDashboardCharts | cmd/handlers.go:148 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/dashboard/counts | cmd/admin.go::GetDashboardCounts | cmd/handlers.go:149 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/dashboard/campaigns | cmd/dashboard.go::GetDashboardCampaigns | cmd/handlers.go:150 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/settings | cmd/settings.go::GetSettings | cmd/handlers.go:152 | session_or_token |  |
| github.com/knadh/listmonk | PUT | /api/settings | cmd/settings.go::UpdateSettings | cmd/handlers.go:153 | session_or_token |  |
| github.com/knadh/listmonk | PUT | /api/settings/:key | cmd/settings.go::UpdateSettingsByKey | cmd/handlers.go:154 | session_or_token |  |
| github.com/knadh/listmonk | POST | /api/settings/smtp/test | cmd/settings.go::TestSMTPSettings | cmd/handlers.go:155 | session_or_token |  |
| github.com/knadh/listmonk | POST | /api/admin/reload | cmd/admin.go::ReloadApp | cmd/handlers.go:156 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/logs | cmd/settings.go::GetLogs | cmd/handlers.go:157 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/events | cmd/events.go::EventStream | cmd/handlers.go:158 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/about | cmd/settings.go::GetAboutInfo | cmd/handlers.go:159 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/subscribers | cmd/subscribers.go::QuerySubscribers | cmd/handlers.go:161 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/subscribers/:id | cmd/subscribers.go::GetSubscriber | cmd/handlers.go:162 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/subscribers/:id/activity | cmd/subscribers.go::GetSubscriberActivity | cmd/handlers.go:163 | session_or_token |  |
| github.com/knadh/listmonk | DELETE | /api/subscribers/:id/activity/:type | cmd/subscribers.go::DeleteSubscriberActivity | cmd/handlers.go:164 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/subscribers/:id/export | cmd/subscribers.go::ExportSubscriberData | cmd/handlers.go:165 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/subscribers/:id/bounces | cmd/bounce.go::GetSubscriberBounces | cmd/handlers.go:166 | session_or_token |  |
| github.com/knadh/listmonk | DELETE | /api/subscribers/:id/bounces | cmd/subscribers.go::DeleteSubscriberBounces | cmd/handlers.go:167 | session_or_token |  |
| github.com/knadh/listmonk | POST | /api/subscribers | cmd/subscribers.go::CreateSubscriber | cmd/handlers.go:168 | session_or_token |  |
| github.com/knadh/listmonk | PUT | /api/subscribers/:id | cmd/subscribers.go::UpdateSubscriber | cmd/handlers.go:169 | session_or_token |  |
| github.com/knadh/listmonk | PATCH | /api/subscribers/:id | cmd/subscribers.go::PatchSubscriber | cmd/handlers.go:170 | session_or_token |  |
| github.com/knadh/listmonk | POST | /api/subscribers/:id/optin | cmd/subscribers.go::SubscriberSendOptin | cmd/handlers.go:171 | session_or_token |  |
| github.com/knadh/listmonk | PUT | /api/subscribers/blocklist | cmd/subscribers.go::BlocklistSubscribers | cmd/handlers.go:172 | session_or_token |  |
| github.com/knadh/listmonk | PUT | /api/subscribers/:id/blocklist | cmd/subscribers.go::BlocklistSubscriber | cmd/handlers.go:173 | session_or_token |  |
| github.com/knadh/listmonk | PUT | /api/subscribers/lists/:id | cmd/subscribers.go::ManageSubscriberLists | cmd/handlers.go:174 | session_or_token |  |
| github.com/knadh/listmonk | PUT | /api/subscribers/lists | cmd/subscribers.go::ManageSubscriberLists | cmd/handlers.go:175 | session_or_token |  |
| github.com/knadh/listmonk | DELETE | /api/subscribers/:id | cmd/subscribers.go::DeleteSubscriber | cmd/handlers.go:176 | session_or_token |  |
| github.com/knadh/listmonk | DELETE | /api/subscribers | cmd/subscribers.go::DeleteSubscribers | cmd/handlers.go:177 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/bounces | cmd/bounce.go::GetBounces | cmd/handlers.go:179 | session_or_token |  |
| github.com/knadh/listmonk | PUT | /api/bounces/blocklist | cmd/bounce.go::BlocklistBouncedSubscribers | cmd/handlers.go:180 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/bounces/:id | cmd/bounce.go::GetBounce | cmd/handlers.go:181 | session_or_token |  |
| github.com/knadh/listmonk | DELETE | /api/bounces | cmd/bounce.go::DeleteBounces | cmd/handlers.go:182 | session_or_token |  |
| github.com/knadh/listmonk | DELETE | /api/bounces/:id | cmd/bounce.go::DeleteBounce | cmd/handlers.go:183 | session_or_token |  |
| github.com/knadh/listmonk | POST | /api/subscribers/query/delete | cmd/subscribers.go::DeleteSubscribersByQuery | cmd/handlers.go:187 | session_or_token |  |
| github.com/knadh/listmonk | PUT | /api/subscribers/query/blocklist | cmd/subscribers.go::BlocklistSubscribersByQuery | cmd/handlers.go:188 | session_or_token |  |
| github.com/knadh/listmonk | PUT | /api/subscribers/query/lists | cmd/subscribers.go::ManageSubscriberListsByQuery | cmd/handlers.go:189 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/subscribers/export | cmd/subscribers.go::ExportSubscribers | cmd/handlers.go:190 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/import/subscribers | cmd/import.go::GetImportSubscribers | cmd/handlers.go:193 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/import/subscribers/logs | cmd/import.go::GetImportSubscriberStats | cmd/handlers.go:194 | session_or_token |  |
| github.com/knadh/listmonk | POST | /api/import/subscribers | cmd/import.go::ImportSubscribers | cmd/handlers.go:195 | session_or_token |  |
| github.com/knadh/listmonk | DELETE | /api/import/subscribers | cmd/import.go::StopImportSubscribers | cmd/handlers.go:196 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/lists | cmd/lists.go::GetLists | cmd/handlers.go:199 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/lists/analytics/:type | cmd/campaign_analytics.go::GetListAnalytics | cmd/handlers.go:200 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/lists/:id | cmd/lists.go::GetList | cmd/handlers.go:201 | session_or_token |  |
| github.com/knadh/listmonk | POST | /api/lists | cmd/lists.go::CreateList | cmd/handlers.go:202 | session_or_token |  |
| github.com/knadh/listmonk | PUT | /api/lists/:id | cmd/lists.go::UpdateList | cmd/handlers.go:203 | session_or_token |  |
| github.com/knadh/listmonk | DELETE | /api/lists | cmd/lists.go::DeleteLists | cmd/handlers.go:204 | session_or_token |  |
| github.com/knadh/listmonk | DELETE | /api/lists/:id | cmd/lists.go::DeleteList | cmd/handlers.go:205 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/campaigns | cmd/campaigns.go::GetCampaigns | cmd/handlers.go:207 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/campaigns/running/stats | cmd/campaigns.go::GetRunningCampaignStats | cmd/handlers.go:208 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/campaigns/:id | cmd/campaigns.go::GetCampaign | cmd/handlers.go:209 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/campaigns/analytics/:type | cmd/campaign_analytics.go::GetCampaignViewAnalytics | cmd/handlers.go:210 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/campaigns/:id/preview | cmd/campaigns.go::PreviewCampaign | cmd/handlers.go:211 | session_or_token |  |
| github.com/knadh/listmonk | POST | /api/campaigns/:id/preview/archive | cmd/campaigns.go::PreviewCampaignArchive | cmd/handlers.go:212 | session_or_token |  |
| github.com/knadh/listmonk | POST | /api/campaigns/:id/preview | cmd/campaigns.go::PreviewCampaign | cmd/handlers.go:213 | session_or_token |  |
| github.com/knadh/listmonk | POST | /api/campaigns/:id/content | cmd/campaigns.go::CampaignContent | cmd/handlers.go:214 | session_or_token |  |
| github.com/knadh/listmonk | POST | /api/campaigns/:id/text | cmd/campaigns.go::PreviewCampaign | cmd/handlers.go:215 | session_or_token |  |
| github.com/knadh/listmonk | POST | /api/campaigns/:id/test | cmd/campaigns.go::TestCampaign | cmd/handlers.go:216 | session_or_token |  |
| github.com/knadh/listmonk | POST | /api/campaigns | cmd/campaigns.go::CreateCampaign | cmd/handlers.go:217 | session_or_token |  |
| github.com/knadh/listmonk | PUT | /api/campaigns/:id | cmd/campaigns.go::UpdateCampaign | cmd/handlers.go:218 | session_or_token |  |
| github.com/knadh/listmonk | PUT | /api/campaigns/:id/status | cmd/campaigns.go::UpdateCampaignStatus | cmd/handlers.go:219 | session_or_token |  |
| github.com/knadh/listmonk | PUT | /api/campaigns/:id/archive | cmd/campaigns.go::UpdateCampaignArchive | cmd/handlers.go:220 | session_or_token |  |
| github.com/knadh/listmonk | DELETE | /api/campaigns | cmd/campaigns.go::DeleteCampaigns | cmd/handlers.go:221 | session_or_token |  |
| github.com/knadh/listmonk | DELETE | /api/campaigns/:id | cmd/campaigns.go::DeleteCampaign | cmd/handlers.go:222 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/media | cmd/media.go::GetAllMedia | cmd/handlers.go:224 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/media/tags | cmd/media.go::GetMediaTags | cmd/handlers.go:225 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/media/:id | cmd/media.go::GetMedia | cmd/handlers.go:226 | session_or_token |  |
| github.com/knadh/listmonk | POST | /api/media | cmd/media.go::UploadMedia | cmd/handlers.go:227 | session_or_token |  |
| github.com/knadh/listmonk | PUT | /api/media/:id | cmd/media.go::UpdateMedia | cmd/handlers.go:228 | session_or_token |  |
| github.com/knadh/listmonk | DELETE | /api/media/:id | cmd/media.go::DeleteMedia | cmd/handlers.go:229 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/templates | cmd/templates.go::GetTemplates | cmd/handlers.go:231 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/templates/:id | cmd/templates.go::GetTemplate | cmd/handlers.go:232 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/templates/:id/preview | cmd/templates.go::PreviewTemplate | cmd/handlers.go:233 | session_or_token |  |
| github.com/knadh/listmonk | POST | /api/templates/preview | cmd/templates.go::PreviewTemplateBody | cmd/handlers.go:234 | session_or_token |  |
| github.com/knadh/listmonk | POST | /api/templates | cmd/templates.go::CreateTemplate | cmd/handlers.go:235 | session_or_token |  |
| github.com/knadh/listmonk | PUT | /api/templates/:id | cmd/templates.go::UpdateTemplate | cmd/handlers.go:236 | session_or_token |  |
| github.com/knadh/listmonk | PUT | /api/templates/:id/default | cmd/templates.go::TemplateSetDefault | cmd/handlers.go:237 | session_or_token |  |
| github.com/knadh/listmonk | DELETE | /api/templates/:id | cmd/templates.go::DeleteTemplate | cmd/handlers.go:238 | session_or_token |  |
| github.com/knadh/listmonk | DELETE | /api/maintenance/subscribers/:type | cmd/maintenance.go::GCSubscribers | cmd/handlers.go:240 | session_or_token |  |
| github.com/knadh/listmonk | DELETE | /api/maintenance/analytics/:type | cmd/maintenance.go::GCCampaignAnalytics | cmd/handlers.go:241 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/maintenance/analytics/:type/export | cmd/maintenance.go::ExportCampaignAnalytics | cmd/handlers.go:242 | session_or_token |  |
| github.com/knadh/listmonk | DELETE | /api/maintenance/subscriptions/unconfirmed | cmd/maintenance.go::GCSubscriptions | cmd/handlers.go:243 | session_or_token |  |
| github.com/knadh/listmonk | POST | /api/tx | cmd/tx.go::SendTxMessage | cmd/handlers.go:245 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/profile | cmd/users.go::GetUserProfile | cmd/handlers.go:247 | session_or_token |  |
| github.com/knadh/listmonk | PUT | /api/profile | cmd/users.go::UpdateUserProfile | cmd/handlers.go:248 | session_or_token |  |
| github.com/knadh/listmonk | POST | /api/profile/email | cmd/users.go::RequestEmailChange | cmd/handlers.go:249 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/users | cmd/users.go::GetUsers | cmd/handlers.go:250 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/users/:id | cmd/users.go::GetUser | cmd/handlers.go:251 | session_or_token |  |
| github.com/knadh/listmonk | POST | /api/users | cmd/users.go::CreateUser | cmd/handlers.go:252 | session_or_token |  |
| github.com/knadh/listmonk | PUT | /api/users/:id | cmd/users.go::UpdateUser | cmd/handlers.go:253 | session_or_token |  |
| github.com/knadh/listmonk | DELETE | /api/users | cmd/users.go::DeleteUsers | cmd/handlers.go:254 | session_or_token |  |
| github.com/knadh/listmonk | DELETE | /api/users/:id | cmd/users.go::DeleteUser | cmd/handlers.go:255 | session_or_token |  |
| github.com/knadh/listmonk | POST | /api/logout | cmd/auth.go::Logout | cmd/handlers.go:256 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/users/:id/twofa/totp | cmd/auth.go::GenerateTOTPQR | cmd/handlers.go:259 | session_or_token |  |
| github.com/knadh/listmonk | PUT | /api/users/:id/twofa | cmd/users.go::EnableTOTP | cmd/handlers.go:260 | session_or_token |  |
| github.com/knadh/listmonk | DELETE | /api/users/:id/twofa | cmd/users.go::DisableTOTP | cmd/handlers.go:261 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/roles/users | cmd/roles.go::GetUserRoles | cmd/handlers.go:263 | session_or_token |  |
| github.com/knadh/listmonk | GET | /api/roles/lists | cmd/roles.go::GeListRoles | cmd/handlers.go:264 | session_or_token |  |
| github.com/knadh/listmonk | POST | /api/roles/users | cmd/roles.go::CreateUserRole | cmd/handlers.go:265 | session_or_token |  |
| github.com/knadh/listmonk | POST | /api/roles/lists | cmd/roles.go::CreateListRole | cmd/handlers.go:266 | session_or_token |  |
| github.com/knadh/listmonk | PUT | /api/roles/users/:id | cmd/roles.go::UpdateUserRole | cmd/handlers.go:267 | session_or_token |  |
| github.com/knadh/listmonk | PUT | /api/roles/lists/:id | cmd/roles.go::UpdateListRole | cmd/handlers.go:268 | session_or_token |  |
| github.com/knadh/listmonk | DELETE | /api/roles/:id | cmd/roles.go::DeleteRole | cmd/handlers.go:269 | session_or_token |  |
| github.com/knadh/listmonk | POST | /webhooks/bounce | cmd/bounce.go::BounceWebhook | cmd/handlers.go:273 | session_or_token |  |
| github.com/knadh/listmonk | POST | /webhooks/service/:service | cmd/bounce.go::BounceWebhook | cmd/handlers.go:285 | public |  |
| github.com/knadh/listmonk | GET | / | cmd/handlers.go::initHTTPHandlers | cmd/handlers.go:289 | public |  |
| github.com/knadh/listmonk | GET | /admin/login | cmd/auth.go::LoginPage | cmd/handlers.go:294 | public | /login |
| github.com/knadh/listmonk | POST | /admin/login | cmd/auth.go::LoginPage | cmd/handlers.go:295 | public | /login |
| github.com/knadh/listmonk | GET | /admin/login/twofa | cmd/auth.go::TwofaPage | cmd/handlers.go:296 | public | /login/twofa |
| github.com/knadh/listmonk | POST | /admin/login/twofa | cmd/auth.go::TwofaPage | cmd/handlers.go:297 | public | /login/twofa |
| github.com/knadh/listmonk | GET | /admin/forgot | cmd/auth.go::ForgotPage | cmd/handlers.go:298 | public | /forgot |
| github.com/knadh/listmonk | POST | /admin/forgot | cmd/auth.go::ForgotPage | cmd/handlers.go:299 | public | /forgot |
| github.com/knadh/listmonk | GET | /admin/verify-email | cmd/users.go::VerifyEmail | cmd/handlers.go:300 | public | /verify-email |
| github.com/knadh/listmonk | POST | /admin/verify-email | cmd/users.go::VerifyEmail | cmd/handlers.go:301 | public | /verify-email |
| github.com/knadh/listmonk | GET | /admin/reset | cmd/auth.go::ResetPage | cmd/handlers.go:302 | public | /reset |
| github.com/knadh/listmonk | POST | /admin/reset | cmd/auth.go::ResetPage | cmd/handlers.go:303 | public | /reset |
| github.com/knadh/listmonk | POST | /auth/oidc | cmd/auth.go::OIDCLogin | cmd/handlers.go:306 | public |  |
| github.com/knadh/listmonk | GET | /auth/oidc | cmd/auth.go::OIDCFinish | cmd/handlers.go:307 | public |  |
| github.com/knadh/listmonk | GET | /api/public/lists | cmd/public.go::GetPublicLists | cmd/handlers.go:311 | public |  |
| github.com/knadh/listmonk | POST | /api/public/subscription | cmd/public.go::PublicSubscription | cmd/handlers.go:312 | public |  |
| github.com/knadh/listmonk | GET | /api/public/captcha/altcha | cmd/public.go::AltchaChallenge | cmd/handlers.go:313 | public |  |
| github.com/knadh/listmonk | GET | /api/public/archive | cmd/archive.go::GetCampaignArchives | cmd/handlers.go:315 | public |  |
| github.com/knadh/listmonk | GET | /subscription/form | cmd/public.go::SubscriptionFormPage | cmd/handlers.go:320 | public |  |
| github.com/knadh/listmonk | POST | /subscription/form | cmd/public.go::SubscriptionForm | cmd/handlers.go:321 | public |  |
| github.com/knadh/listmonk | GET | /subscription/:campUUID/:subUUID | cmd/public.go::SubscriptionPage | cmd/handlers.go:322 | public |  |
| github.com/knadh/listmonk | POST | /subscription/:campUUID/:subUUID | cmd/public.go::SubscriptionPrefs | cmd/handlers.go:323 | public |  |
| github.com/knadh/listmonk | GET | /subscription/optin/:subUUID | cmd/public.go::OptinPage | cmd/handlers.go:324 | public |  |
| github.com/knadh/listmonk | POST | /subscription/optin/:subUUID | cmd/public.go::OptinPage | cmd/handlers.go:325 | public |  |
| github.com/knadh/listmonk | POST | /subscription/export/:subUUID | cmd/public.go::SelfExportSubscriberData | cmd/handlers.go:326 | public |  |
| github.com/knadh/listmonk | POST | /subscription/wipe/:subUUID | cmd/public.go::WipeSubscriberData | cmd/handlers.go:327 | public |  |
| github.com/knadh/listmonk | GET | /link/:linkUUID/:campUUID/:subUUID | cmd/public.go::LinkRedirect | cmd/handlers.go:328 | public |  |
| github.com/knadh/listmonk | GET | /campaign/:campUUID/:subUUID | cmd/public.go::ViewCampaignMessage | cmd/handlers.go:329 | public |  |
| github.com/knadh/listmonk | GET | /campaign/:campUUID/:subUUID/px.png | cmd/public.go::RegisterCampaignView | cmd/handlers.go:330 | public |  |
| github.com/knadh/listmonk | GET | /archive | cmd/archive.go::CampaignArchivesPage | cmd/handlers.go:333 | public |  |
| github.com/knadh/listmonk | GET | /archive.xml | cmd/archive.go::GetCampaignArchivesFeed | cmd/handlers.go:334 | public |  |
| github.com/knadh/listmonk | GET | /archive/list/:listUUID | cmd/archive.go::ListArchivePage | cmd/handlers.go:335 | public |  |
| github.com/knadh/listmonk | GET | /archive/:id | cmd/archive.go::CampaignArchivePage | cmd/handlers.go:336 | public |  |
| github.com/knadh/listmonk | GET | /archive/latest | cmd/archive.go::CampaignArchivePageLatest | cmd/handlers.go:337 | public |  |
| github.com/knadh/listmonk | GET | /public/custom.css | cmd/handlers.go::serveCustomAppearance | cmd/handlers.go:340 | public |  |
| github.com/knadh/listmonk | GET | /public/custom.js | cmd/handlers.go::serveCustomAppearance | cmd/handlers.go:341 | public |  |
| github.com/knadh/listmonk | GET | /health | cmd/handlers.go::HealthCheck | cmd/handlers.go:344 | public |  |
| github.com/knadh/listmonk | GET | /robots.txt | cmd/handlers.go::RobotsTxt | cmd/handlers.go:345 | public |  |
| github.com/knadh/listmonk | GET | /public/static/* | cmd/init.go::staticServer | cmd/init.go:1107 | public |  |
| github.com/knadh/listmonk | GET | /admin/static/* | cmd/init.go::staticServer | cmd/init.go:1110 | public |  |
| github.com/knadh/listmonk | GET | /uploads/* | cmd/init.go::initHTTPServer | cmd/init.go:1147 | public | uploadFsURI |
| github.com/knadh/listmonk | GET | /s3/:filepath | cmd/media.go::ServeS3Media | cmd/init.go:1149 | public | /:filepath |

### page

| name | module | template | rendered_by | at |
| --- | --- | --- | --- | --- |
| archive | github.com/knadh/listmonk | static/public/templates/archive.html | cmd/archive.go::CampaignArchivesPage | cmd/archive.go:112 |
| admin-forgot-password | github.com/knadh/listmonk | static/public/templates/forgot-password.html | cmd/auth.go::ForgotPage | cmd/auth.go:364 |
| admin-login | github.com/knadh/listmonk | static/public/templates/login.html | cmd/auth.go::renderLoginPage | cmd/auth.go:466 |
| admin-login-setup | github.com/knadh/listmonk | static/public/templates/login-setup.html | cmd/auth.go::renderLoginSetupPage | cmd/auth.go:491 |
| admin-reset-password | github.com/knadh/listmonk | static/public/templates/reset-password.html | cmd/auth.go::renderResetPasswordPage | cmd/auth.go:672 |
| admin-twofa | github.com/knadh/listmonk | static/public/templates/twofa.html | cmd/auth.go::renderTwofaPage | cmd/auth.go:800 |
| admin-bounces | github.com/knadh/listmonk | static/admin/views/bounces.html | cmd/bounce.go::ViewBounces | cmd/bounce.go:58 |
| admin-analytics | github.com/knadh/listmonk | static/admin/views/analytics.html | cmd/campaign_analytics.go::viewAnalytics | cmd/campaign_analytics.go:148 |
| admin-analytics | github.com/knadh/listmonk | static/admin/views/analytics.html | cmd/campaign_analytics.go::viewAnalytics | cmd/campaign_analytics.go:222 |
| admin-campaign | github.com/knadh/listmonk | static/admin/views/campaign.html | cmd/campaigns.go::ViewNewCampaign | cmd/campaigns.go:121 |
| admin-campaign | github.com/knadh/listmonk | static/admin/views/campaign.html | cmd/campaigns.go::ViewCampaign | cmd/campaigns.go:232 |
| admin-campaigns | github.com/knadh/listmonk | static/admin/views/campaigns.html | cmd/campaigns.go::ViewCampaigns | cmd/campaigns.go:248 |
| admin-dashboard | github.com/knadh/listmonk | static/admin/views/dashboard.html | cmd/dashboard.go::ViewDashboard | cmd/dashboard.go:109 |
| home | github.com/knadh/listmonk | static/public/templates/home.html | cmd/handlers.go::initHTTPHandlers | cmd/handlers.go:290 |
| admin-import | github.com/knadh/listmonk | static/admin/views/import.html | cmd/import.go::ViewImport | cmd/import.go:56 |
| admin-lists | github.com/knadh/listmonk | static/admin/views/lists.html | cmd/lists.go::ViewLists | cmd/lists.go:93 |
| admin-list | github.com/knadh/listmonk | static/admin/views/list.html | cmd/lists.go::ViewNewList | cmd/lists.go:103 |
| admin-list | github.com/knadh/listmonk | static/admin/views/list.html | cmd/lists.go::ViewList | cmd/lists.go:148 |
| admin-forms | github.com/knadh/listmonk | static/admin/views/forms.html | cmd/lists.go::ViewForms | cmd/lists.go:177 |
| admin-maintenance | github.com/knadh/listmonk | static/admin/views/maintenance.html | cmd/maintenance.go::ViewMaintenance | cmd/maintenance.go:38 |
| admin-media | github.com/knadh/listmonk | static/admin/views/media.html | cmd/media.go::ViewMedia | cmd/media.go:71 |
| admin-media-fragment | github.com/knadh/listmonk | static/admin/views/media-fragment.html | cmd/media.go::ViewMediaFragment | cmd/media.go:94 |
| subscription | github.com/knadh/listmonk | static/public/templates/subscription.html | cmd/public.go::SubscriptionPage | cmd/public.go:378 |
| optin | github.com/knadh/listmonk | static/public/templates/optin.html | cmd/public.go::OptinPage | cmd/public.go:537 |
| subscription-form | github.com/knadh/listmonk | static/public/templates/subscription-form.html | cmd/public.go::SubscriptionFormPage | cmd/public.go:603 |
| admin-roles | github.com/knadh/listmonk | static/admin/views/roles.html | cmd/roles.go::ViewUserRoles | cmd/roles.go:75 |
| admin-roles | github.com/knadh/listmonk | static/admin/views/roles.html | cmd/roles.go::ViewListRoles | cmd/roles.go:98 |
| admin-user-role | github.com/knadh/listmonk | static/admin/views/user-role.html | cmd/roles.go::ViewUserRole | cmd/roles.go:134 |
| admin-list-role | github.com/knadh/listmonk | static/admin/views/list-role.html | cmd/roles.go::ViewListRole | cmd/roles.go:183 |
| admin-settings | github.com/knadh/listmonk | static/admin/views/settings.html | cmd/settings.go::ViewSettings | cmd/settings.go:145 |
| admin-logs | github.com/knadh/listmonk | static/admin/views/logs.html | cmd/settings.go::ViewLogs | cmd/settings.go:491 |
| admin-subscribers | github.com/knadh/listmonk | static/admin/views/subscribers.html | cmd/subscribers.go::ViewSubscribers | cmd/subscribers.go:157 |
| admin-subscriber | github.com/knadh/listmonk | static/admin/views/subscriber.html | cmd/subscribers.go::ViewNewSubscriber | cmd/subscribers.go:173 |
| admin-subscriber | github.com/knadh/listmonk | static/admin/views/subscriber.html | cmd/subscribers.go::ViewSubscriber | cmd/subscribers.go:200 |
| admin-subscriber | github.com/knadh/listmonk | static/admin/views/subscriber.html | cmd/subscribers.go::ViewSubscriberBounces | cmd/subscribers.go:233 |
| admin-subscriber | github.com/knadh/listmonk | static/admin/views/subscriber.html | cmd/subscribers.go::ViewSubscriberInfo | cmd/subscribers.go:271 |
| admin-templates | github.com/knadh/listmonk | static/admin/views/templates.html | cmd/templates.go::ViewTemplates | cmd/templates.go:75 |
| admin-template | github.com/knadh/listmonk | static/admin/views/template.html | cmd/templates.go::ViewNewTemplate | cmd/templates.go:86 |
| admin-template | github.com/knadh/listmonk | static/admin/views/template.html | cmd/templates.go::ViewTemplate | cmd/templates.go:102 |
| admin-users | github.com/knadh/listmonk | static/admin/views/users.html | cmd/users.go::ViewUsers | cmd/users.go:110 |
| admin-user | github.com/knadh/listmonk | static/admin/views/user.html | cmd/users.go::ViewUser | cmd/users.go:158 |
| admin-profile | github.com/knadh/listmonk | static/admin/views/profile.html | cmd/users.go::ViewProfile | cmd/users.go:180 |
| verify-email | github.com/knadh/listmonk | static/public/templates/verify-email.html | cmd/users.go::VerifyEmail | cmd/users.go:531 |
| admin-message | github.com/knadh/listmonk | static/admin/views/message.html | cmd/views.go::renderAdminMessage | cmd/views.go:63 |

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| github.com/knadh/listmonk | cmd/main.go::main | cmd/main.go:206 | Go binary entry point (HTTP server, campaign engine, bounce manager, cron, CLI flags) |
| github.com/knadh/listmonk | docker-entrypoint.sh | docker-entrypoint.sh:1 | container entrypoint loading LISTMONK_*_FILE env files and running listmonk as PUID:PGID |
| listmonk-admin | static/admin/build.mjs | static/admin/build.mjs:1 | Bun asset bundler building static/admin/dist and gzip-compressing assets |
| listmonk-admin | static/admin/assets/js/main.js | static/admin/assets/js/main.js:203 | admin browser entry module starting Alpine.js and SSE error listener |
| @listmonk/email-builder | static/admin/assets/js/email-builder/src/main.tsx | static/admin/assets/js/email-builder/src/main.tsx:1 | UMD React visual email builder entry |
| scripts | scripts/build-icons.py | scripts/build-icons.py:1 | Feather SVG icon sprite builder invoked by make build-icons |
| scripts | scripts/check-i18n.py | scripts/check-i18n.py:1 | i18n translation validator |
| scripts | scripts/populate-dummy.py | scripts/populate-dummy.py:1 | dummy PostgreSQL data seeder |
| scripts | scripts/translate-i18n.py | scripts/translate-i18n.py:1 | OpenAI i18n pack translator |

### command

| module | what | symbol | at |
| --- | --- | --- | --- |
| github.com/knadh/listmonk | listmonk --install [--idempotent] [--yes] | cmd/install.go::install | cmd/main.go:155 |
| github.com/knadh/listmonk | listmonk --upgrade [--yes] | cmd/upgrade.go::upgrade | cmd/main.go:175 |
| github.com/knadh/listmonk | listmonk --new-config | cmd/install.go::newConfigFile | cmd/main.go:116 |
| github.com/knadh/listmonk | listmonk --version | cmd/main.go::initApp | cmd/main.go:108 |

### job

| module | what | symbol | at |
| --- | --- | --- | --- |
| github.com/knadh/listmonk | campaign manager pipe and N message worker goroutines | internal/manager/manager.go::Run | cmd/main.go:277 |
| github.com/knadh/listmonk | bounce manager channel consumer goroutine | internal/bounce/bounce.go::Run | cmd/main.go:269 |
| github.com/knadh/listmonk | async bulk CSV/ZIP subscriber import session | internal/subimporter/importer.go::Start | cmd/import.go:157 |

### scheduled

| module | what | symbol | at | every |
| --- | --- | --- | --- | --- |
| github.com/knadh/listmonk | active campaign DB scan every 5s | internal/manager/manager.go::scanCampaigns | internal/manager/manager.go:312 | 5s |
| github.com/knadh/listmonk | POP3 bounce mailbox scan every scan_interval (default 15m) | internal/bounce/bounce.go::runMailboxScanner | internal/bounce/bounce.go:132 | 15m |
| github.com/knadh/listmonk | slow-query materialized view refresh cron (default 0 3 * * *) | cmd/init.go::initCron | cmd/init.go:1253 | 0 3 * * * |
| github.com/knadh/listmonk | database VACUUM ANALYZE cron (default 0 2 * * *) | cmd/maintenance.go::RunDBVacuum | cmd/init.go:1275 | 0 2 * * * |
| github.com/knadh/listmonk | remote release update check every 24h | cmd/updates.go::checkUpdates | cmd/main.go:325 | 24h |
| github.com/knadh/listmonk | expired login session pruning goroutine (defines 12h sessPruneInterval; executes st.Prune() once on startup without a loop) | internal/auth/auth.go::New | internal/auth/auth.go:121 | 12h |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| github.com/knadh/listmonk | cmd/init.go::initHTTPServer | cmd/init.go:1047 | injects *App and start_time into every Echo request |
| github.com/knadh/listmonk | internal/auth/auth.go::Middleware | cmd/handlers.go:54 | authenticates session cookie or API token/Basic header on /admin/* and /api/* |
| github.com/knadh/listmonk | internal/auth/auth.go::Perm | internal/auth/auth.go:404 | enforces RBAC permissions on protected routes |
| github.com/knadh/listmonk | cmd/handlers.go::hasSignedURL | cmd/handlers.go:422 | verifies HMAC URL signature on subscriber unsubscribe, opt-in, and campaign view links |
| github.com/knadh/listmonk | cmd/handlers.go::hasManageLink | cmd/handlers.go:440 | verifies emailed manage-link token on self-export and wipe routes |
| github.com/knadh/listmonk | cmd/handlers.go::handleHTTPErr | cmd/handlers.go:34 | Echo global HTTP error handler |
| github.com/knadh/listmonk | cmd/init.go::awaitReload | cmd/main.go:338 | SIGHUP graceful shutdown and syscall.Exec process respawn |

### event

| module | what | symbol | at |
| --- | --- | --- | --- |
| listmonk-admin | EventSource /api/events?type=error server error stream | static/admin/assets/js/main.js::listenErrorEvents | static/admin/assets/js/main.js:90 |
| listmonk-admin | postMessage bridge with sandboxed email-builder iframe | static/admin/assets/js/visual-editor.js::VisualEditor | static/admin/assets/js/visual-editor.js:34 |

### test

| module | at | symbol | runner |
| --- | --- | --- | --- |
| github.com/knadh/listmonk | cmd/settings_validation_test.go:52 | cmd/settings_validation_test.go::TestSettingsDefaults | go test |
| github.com/knadh/listmonk | cmd/settings_validation_test.go:65 | cmd/settings_validation_test.go::TestSettingsValidation | go test |
| github.com/knadh/listmonk | cmd/settings_validation_test.go:162 | cmd/settings_validation_test.go::TestSettingsURLs | go test |
| github.com/knadh/listmonk | cmd/settings_validation_test.go:183 | cmd/settings_validation_test.go::TestSettingsDurations | go test |
| github.com/knadh/listmonk | cmd/settings_validation_test.go:202 | cmd/settings_validation_test.go::TestSettingsPreparation | go test |
| github.com/knadh/listmonk | cmd/settings_validation_test.go:242 | cmd/settings_validation_test.go::TestSettingsSingleKey | go test |
| github.com/knadh/listmonk | cmd/settings_validation_test.go:287 | cmd/settings_validation_test.go::TestSettingsIntegrations | go test |
| github.com/knadh/listmonk | cmd/settings_validation_test.go:320 | cmd/settings_validation_test.go::TestSettingsCompatibility | go test |
| github.com/knadh/listmonk | internal/bounce/mailbox/pop_test.go:12 | internal/bounce/mailbox/pop_test.go::TestClassifyBounce | go test |
| github.com/knadh/listmonk | internal/bounce/mailbox/pop_test.go:37 | internal/bounce/mailbox/pop_test.go::TestParseBounceDSN | go test |
| github.com/knadh/listmonk | internal/bounce/mailbox/pop_test.go:74 | internal/bounce/mailbox/pop_test.go::TestBounceStatus | go test |
| github.com/knadh/listmonk | internal/i18n/i18n_test.go:9 | internal/i18n/i18n_test.go::TestFormatDate | go test |
| github.com/knadh/listmonk | internal/i18n/i18n_test.go:37 | internal/i18n/i18n_test.go::TestFormatDateFallback | go test |
| github.com/knadh/listmonk | internal/manager/message_test.go:16 | internal/manager/message_test.go::TestSignedMessageLinks | go test |
| github.com/knadh/listmonk | internal/manager/message_test.go:125 | internal/manager/message_test.go::TestHostedMessageExpiry | go test |
| github.com/knadh/listmonk | internal/manager/message_test.go:177 | internal/manager/message_test.go::TestLegacyOptinScope | go test |
| github.com/knadh/listmonk | internal/subimporter/importer_test.go:46 | internal/subimporter/importer_test.go::TestImportScopeJSON | go test |
| github.com/knadh/listmonk | internal/subimporter/importer_test.go:75 | internal/subimporter/importer_test.go::TestImportSessionLifecycle | go test |
| github.com/knadh/listmonk | internal/subimporter/importer_test.go:127 | internal/subimporter/importer_test.go::TestImportValidateFields | go test |
| github.com/knadh/listmonk | internal/subimporter/importer_test.go:152 | internal/subimporter/importer_test.go::TestImportDomainRules | go test |
| github.com/knadh/listmonk | internal/subimporter/importer_test.go:179 | internal/subimporter/importer_test.go::TestImportCSV | go test |
| github.com/knadh/listmonk | internal/subimporter/importer_test.go:255 | internal/subimporter/importer_test.go::TestImportZIP | go test |
| github.com/knadh/listmonk | internal/subimporter/importer_test.go:335 | internal/subimporter/importer_test.go::TestImportSubscriberScope | go test |
| github.com/knadh/listmonk | internal/subimporter/importer_test.go:408 | internal/subimporter/importer_test.go::TestImportOverwriteAndDestinations | go test |
| github.com/knadh/listmonk | internal/subimporter/importer_test.go:436 | internal/subimporter/importer_test.go::TestImportBlocklistWithoutMemberships | go test |
| github.com/knadh/listmonk | internal/subimporter/importer_test.go:475 | internal/subimporter/importer_test.go::TestImportBatches | go test |
| github.com/knadh/listmonk | internal/subimporter/importer_test.go:544 | internal/subimporter/importer_test.go::TestImportCSVTransactions | go test |
| github.com/knadh/listmonk | internal/subimporter/importer_test.go:601 | internal/subimporter/importer_test.go::TestImportListDates | go test |
| github.com/knadh/listmonk | internal/subimporter/importer_test.go:617 | internal/subimporter/importer_test.go::TestImportSubscriptionStatus | go test |
| github.com/knadh/listmonk | internal/subimporter/importer_test.go:648 | internal/subimporter/importer_test.go::TestImportZIPTransactions | go test |
| github.com/knadh/listmonk | internal/subimporter/importer_test.go:726 | internal/subimporter/importer_test.go::TestImportStopAndRestart | go test |
| github.com/knadh/listmonk | internal/subimporter/importer_test.go:953 | internal/subimporter/importer_test.go::TestRecordLimit | go test |
| github.com/knadh/listmonk | internal/subimporter/importer_test.go:983 | internal/subimporter/importer_test.go::TestRecordLimitReadAhead | go test |
| github.com/knadh/listmonk | internal/subimporter/importer_test.go:996 | internal/subimporter/importer_test.go::TestImportZIPExpansionLimit | go test |
| github.com/knadh/listmonk | internal/throttle/throttle_test.go:12 | internal/throttle/throttle_test.go::TestInsertWithTTL | go test |
| github.com/knadh/listmonk | internal/throttle/throttle_test.go:38 | internal/throttle/throttle_test.go::TestSetWithTTLLimit | go test |
| github.com/knadh/listmonk | internal/throttle/throttle_test.go:75 | internal/throttle/throttle_test.go::TestInsert | go test |
| github.com/knadh/listmonk | internal/throttle/throttle_test.go:102 | internal/throttle/throttle_test.go::TestExpiry | go test |
| github.com/knadh/listmonk | internal/throttle/throttle_test.go:135 | internal/throttle/throttle_test.go::TestConcurrentInsert | go test |
| github.com/knadh/listmonk | internal/tmptokens/tmptokens_test.go:18 | internal/tmptokens/tmptokens_test.go::TestSet | go test |
| github.com/knadh/listmonk | internal/tmptokens/tmptokens_test.go:41 | internal/tmptokens/tmptokens_test.go::TestSetNX | go test |
| github.com/knadh/listmonk | internal/tmptokens/tmptokens_test.go:79 | internal/tmptokens/tmptokens_test.go::TestReserve | go test |
| github.com/knadh/listmonk | internal/tmptokens/tmptokens_test.go:116 | internal/tmptokens/tmptokens_test.go::TestReserveExisting | go test |
| github.com/knadh/listmonk | internal/tmptokens/tmptokens_test.go:139 | internal/tmptokens/tmptokens_test.go::TestCheck | go test |
| github.com/knadh/listmonk | internal/tmptokens/tmptokens_test.go:170 | internal/tmptokens/tmptokens_test.go::TestGet | go test |
| github.com/knadh/listmonk | internal/tmptokens/tmptokens_test.go:198 | internal/tmptokens/tmptokens_test.go::TestMissingAndExpired | go test |
| github.com/knadh/listmonk | internal/tmptokens/tmptokens_test.go:222 | internal/tmptokens/tmptokens_test.go::TestMatch | go test |
| github.com/knadh/listmonk | internal/tmptokens/tmptokens_test.go:264 | internal/tmptokens/tmptokens_test.go::TestMatchAfterChecks | go test |
| github.com/knadh/listmonk | internal/tmptokens/tmptokens_test.go:288 | internal/tmptokens/tmptokens_test.go::TestDeleteAndClean | go test |
| github.com/knadh/listmonk | internal/tmptokens/tmptokens_test.go:320 | internal/tmptokens/tmptokens_test.go::TestConcurrent | go test |
| github.com/knadh/listmonk | internal/urlsign/urlsign_test.go:12 | internal/urlsign/urlsign_test.go::TestSignVerify | go test |
| github.com/knadh/listmonk | internal/urlsign/urlsign_test.go:64 | internal/urlsign/urlsign_test.go::TestUnrelatedQueryParams | go test |
| github.com/knadh/listmonk | internal/urlsign/urlsign_test.go:92 | internal/urlsign/urlsign_test.go::TestDisabled | go test |
| github.com/knadh/listmonk | internal/urlsign/urlsign_test.go:117 | internal/urlsign/urlsign_test.go::TestExpiry | go test |
| github.com/knadh/listmonk | internal/urlsign/urlsign_test.go:169 | internal/urlsign/urlsign_test.go::TestInvalidExpiry | go test |
| github.com/knadh/listmonk | internal/urlsign/urlsign_test.go:203 | internal/urlsign/urlsign_test.go::TestTamperedExpiry | go test |
| github.com/knadh/listmonk | internal/urlsign/urlsign_test.go:226 | internal/urlsign/urlsign_test.go::TestSignTimeExpiry | go test |
| github.com/knadh/listmonk | internal/urlsign/urlsign_test.go:248 | internal/urlsign/urlsign_test.go::TestSignBasePath | go test |
| github.com/knadh/listmonk | internal/urlsign/urlsign_test.go:276 | internal/urlsign/urlsign_test.go::TestAuth | go test |
| github.com/knadh/listmonk | models/common_test.go:11 | models/common_test.go::TestTrackLinkUnicode | go test |
| github.com/knadh/listmonk | models/common_test.go:54 | models/common_test.go::TestTrackLinkBoundaries | go test |
| github.com/knadh/listmonk | models/common_test.go:91 | models/common_test.go::TestTrackLinkReplacement | go test |
| listmonk-tests | tests/specs/bounces.spec.js:1 |  | playwright |
| listmonk-tests | tests/specs/campaigns.spec.js:1 |  | playwright |
| listmonk-tests | tests/specs/forms.spec.js:1 |  | playwright |
| listmonk-tests | tests/specs/import.spec.js:1 |  | playwright |
| listmonk-tests | tests/specs/lists.spec.js:1 |  | playwright |
| listmonk-tests | tests/specs/media.spec.js:1 |  | playwright |
| listmonk-tests | tests/specs/settings.spec.js:1 |  | playwright |
| listmonk-tests | tests/specs/subscribers.spec.js:1 |  | playwright |
| listmonk-tests | tests/specs/templates.spec.js:1 |  | playwright |
| listmonk-tests | tests/specs/users.spec.js:1 |  | playwright |

## 10. Routes and their callers

| module | method | path | caller | handler |
| --- | --- | --- | --- | --- |
| listmonk-admin | POST | /api/admin/reload | static/admin/assets/js/main.js:56 | cmd/admin.go::ReloadApp |
| listmonk-admin | GET | /api/health | static/admin/assets/js/main.js:63 | cmd/handlers.go::HealthCheck |
| listmonk-admin | POST | /api/logout | static/admin/assets/js/main.js:73 | cmd/auth.go::Logout |
| listmonk-admin | GET | /api/events | static/admin/assets/js/main.js:90 | cmd/events.go::EventStream |
| listmonk-admin | POST | /api/media | static/admin/assets/js/richtext-editor.js:538 | cmd/media.go::UploadMedia |
| listmonk-admin | DELETE | /api/bounces/:id | static/admin/assets/js/views/bounces.js:25 | cmd/bounce.go::DeleteBounce |
| listmonk-admin | DELETE | /api/bounces | static/admin/assets/js/views/bounces.js:39 | cmd/bounce.go::DeleteBounces |
| listmonk-admin | PUT | /api/bounces/blocklist | static/admin/assets/js/views/bounces.js:62 | cmd/bounce.go::BlocklistBouncedSubscribers |
| listmonk-admin | POST | /api/campaigns | static/admin/assets/js/views/campaign.js:293 | cmd/campaigns.go::CreateCampaign |
| listmonk-admin | PUT | /api/campaigns/:id | static/admin/assets/js/views/campaign.js:304 | cmd/campaigns.go::UpdateCampaign |
| listmonk-admin | PUT | /api/campaigns/:id/status | static/admin/assets/js/views/campaign.js:331 | cmd/campaigns.go::UpdateCampaignStatus |
| listmonk-admin | POST | /api/campaigns/:id/test | static/admin/assets/js/views/campaign.js:354 | cmd/campaigns.go::TestCampaign |
| listmonk-admin | PUT | /api/campaigns/:id/archive | static/admin/assets/js/views/campaign.js:366 | cmd/campaigns.go::UpdateCampaignArchive |
| listmonk-admin | GET | /api/templates/:id | static/admin/assets/js/views/campaign.js:403 | cmd/templates.go::GetTemplate |
| listmonk-admin | POST | /api/campaigns/:id/preview | static/admin/assets/js/views/campaign.js:418 | cmd/campaigns.go::PreviewCampaign |
| listmonk-admin | POST | /api/campaigns/:id/preview/archive | static/admin/assets/js/views/campaign.js:430 | cmd/campaigns.go::PreviewCampaignArchive |
| listmonk-admin | GET | /api/campaigns/:id/preview | static/admin/assets/js/views/campaigns.js:38 | cmd/campaigns.go::PreviewCampaign |
| listmonk-admin | PUT | /api/campaigns/:id/status | static/admin/assets/js/views/campaigns.js:52 | cmd/campaigns.go::UpdateCampaignStatus |
| listmonk-admin | GET | /api/campaigns/:id | static/admin/assets/js/views/campaigns.js:63 | cmd/campaigns.go::GetCampaign |
| listmonk-admin | POST | /api/campaigns | static/admin/assets/js/views/campaigns.js:88 | cmd/campaigns.go::CreateCampaign |
| listmonk-admin | DELETE | /api/campaigns/:id | static/admin/assets/js/views/campaigns.js:96 | cmd/campaigns.go::DeleteCampaign |
| listmonk-admin | DELETE | /api/campaigns | static/admin/assets/js/views/campaigns.js:110 | cmd/campaigns.go::DeleteCampaigns |
| listmonk-admin | GET | /api/campaigns/running/stats | static/admin/assets/js/views/campaigns.js:123 | cmd/campaigns.go::GetRunningCampaignStats |
| listmonk-admin | POST | /api/import/subscribers | static/admin/assets/js/views/import.js:110 | cmd/import.go::ImportSubscribers |
| listmonk-admin | DELETE | /api/import/subscribers | static/admin/assets/js/views/import.js:137 | cmd/import.go::StopImportSubscribers |
| listmonk-admin | GET | /api/import/subscribers | static/admin/assets/js/views/import.js:158 | cmd/import.go::GetImportSubscribers |
| listmonk-admin | GET | /api/import/subscribers/logs | static/admin/assets/js/views/import.js:179 | cmd/import.go::GetImportSubscriberStats |
| listmonk-admin | POST | /api/lists | static/admin/assets/js/views/lists.js:35 | cmd/lists.go::CreateList |
| listmonk-admin | PUT | /api/lists/:id | static/admin/assets/js/views/lists.js:40 | cmd/lists.go::UpdateList |
| listmonk-admin | DELETE | /api/lists/:id | static/admin/assets/js/views/lists.js:49 | cmd/lists.go::DeleteList |
| listmonk-admin | DELETE | /api/lists | static/admin/assets/js/views/lists.js:61 | cmd/lists.go::DeleteLists |
| listmonk-admin | POST | /api/campaigns | static/admin/assets/js/views/lists.js:75 | cmd/campaigns.go::CreateCampaign |
| listmonk-admin | GET | /api/logs | static/admin/assets/js/views/logs.js:38 | cmd/settings.go::GetLogs |
| listmonk-admin | GET | /api/maintenance/analytics/:type/export | static/admin/assets/js/views/maintenance.js:46 | cmd/maintenance.go::ExportCampaignAnalytics |
| listmonk-admin | DELETE | /api/maintenance/subscribers/:type | static/admin/assets/js/views/maintenance.js:56 | cmd/maintenance.go::GCSubscribers |
| listmonk-admin | DELETE | /api/maintenance/subscriptions/unconfirmed | static/admin/assets/js/views/maintenance.js:69 | cmd/maintenance.go::GCSubscriptions |
| listmonk-admin | DELETE | /api/maintenance/analytics/:type | static/admin/assets/js/views/maintenance.js:82 | cmd/maintenance.go::GCCampaignAnalytics |
| listmonk-admin | PUT | /api/settings/:key | static/admin/assets/js/views/maintenance.js:89 | cmd/settings.go::UpdateSettingsByKey |
| listmonk-admin | GET | /api/health | static/admin/assets/js/views/maintenance.js:102 | cmd/handlers.go::HealthCheck |
| listmonk-admin | POST | /api/media | static/admin/assets/js/views/media.js:81 | cmd/media.go::UploadMedia |
| listmonk-admin | PUT | /api/media/:id | static/admin/assets/js/views/media.js:106 | cmd/media.go::UpdateMedia |
| listmonk-admin | DELETE | /api/media/:id | static/admin/assets/js/views/media.js:117 | cmd/media.go::DeleteMedia |
| listmonk-admin | POST | /api/profile/email | static/admin/assets/js/views/profile.js:23 | cmd/users.go::RequestEmailChange |
| listmonk-admin | PUT | /api/profile | static/admin/assets/js/views/profile.js:49 | cmd/users.go::UpdateUserProfile |
| listmonk-admin | GET | /api/users/:id/twofa/totp | static/admin/assets/js/views/profile.js:60 | cmd/auth.go::GenerateTOTPQR |
| listmonk-admin | PUT | /api/users/:id/twofa | static/admin/assets/js/views/profile.js:75 | cmd/users.go::EnableTOTP |
| listmonk-admin | DELETE | /api/users/:id/twofa | static/admin/assets/js/views/profile.js:95 | cmd/users.go::DisableTOTP |
| listmonk-admin | DELETE | /api/roles/:id | static/admin/assets/js/views/roles.js:42 | cmd/roles.go::DeleteRole |
| listmonk-admin | POST | /api/settings/smtp/test | static/admin/assets/js/views/settings.js:328 | cmd/settings.go::TestSMTPSettings |
| listmonk-admin | PUT | /api/settings | static/admin/assets/js/views/settings.js:455 | cmd/settings.go::UpdateSettings |
| listmonk-admin | GET | /api/health | static/admin/assets/js/views/settings.js:468 | cmd/handlers.go::HealthCheck |
| listmonk-admin | GET | /api/settings | static/admin/assets/js/views/settings.js:472 | cmd/settings.go::GetSettings |
| listmonk-admin | POST | /api/subscribers | static/admin/assets/js/views/subscribers.js:63 | cmd/subscribers.go::CreateSubscriber |
| listmonk-admin | PATCH | /api/subscribers/:id | static/admin/assets/js/views/subscribers.js:73 | cmd/subscribers.go::PatchSubscriber |
| listmonk-admin | PUT | /api/subscribers/lists | static/admin/assets/js/views/subscribers.js:105 | cmd/subscribers.go::ManageSubscriberLists |
| listmonk-admin | DELETE | /api/subscribers/:id | static/admin/assets/js/views/subscribers.js:114 | cmd/subscribers.go::DeleteSubscriber |
| listmonk-admin | POST | /api/subscribers/:id/optin | static/admin/assets/js/views/subscribers.js:126 | cmd/subscribers.go::SubscriberSendOptin |
| listmonk-admin | DELETE | /api/subscribers | static/admin/assets/js/views/subscribers.js:221 | cmd/subscribers.go::DeleteSubscribers |
| listmonk-admin | POST | /api/subscribers/query/delete | static/admin/assets/js/views/subscribers.js:223 | cmd/subscribers.go::DeleteSubscribersByQuery |
| listmonk-admin | PUT | /api/subscribers/blocklist | static/admin/assets/js/views/subscribers.js:236 | cmd/subscribers.go::BlocklistSubscribers |
| listmonk-admin | PUT | /api/subscribers/query/blocklist | static/admin/assets/js/views/subscribers.js:238 | cmd/subscribers.go::BlocklistSubscribersByQuery |
| listmonk-admin | PUT | /api/subscribers/query/lists | static/admin/assets/js/views/subscribers.js:271 | cmd/subscribers.go::ManageSubscriberListsByQuery |
| listmonk-admin | DELETE | /api/subscribers/:id/activity/:type | static/admin/assets/js/views/subscribers.js:285 | cmd/subscribers.go::DeleteSubscriberActivity |
| listmonk-admin | DELETE | /api/subscribers/:id/bounces | static/admin/assets/js/views/subscribers.js:295 | cmd/subscribers.go::DeleteSubscriberBounces |
| listmonk-admin | GET | /api/subscribers/export | static/admin/assets/js/views/subscribers.js:208 | cmd/subscribers.go::ExportSubscribers |
| listmonk-admin | GET | /api/templates/:id/preview | static/admin/assets/js/views/templates.js:19 | cmd/templates.go::PreviewTemplate |
| listmonk-admin | GET | /api/templates/:id | static/admin/assets/js/views/templates.js:44 | cmd/templates.go::GetTemplate |
| listmonk-admin | POST | /api/templates | static/admin/assets/js/views/templates.js:45 | cmd/templates.go::CreateTemplate |
| listmonk-admin | PUT | /api/templates/:id/default | static/admin/assets/js/views/templates.js:59 | cmd/templates.go::TemplateSetDefault |
| listmonk-admin | DELETE | /api/templates/:id | static/admin/assets/js/views/templates.js:67 | cmd/templates.go::DeleteTemplate |
| listmonk-admin | POST | /api/templates/preview | static/admin/assets/js/views/templates.js:93 | cmd/templates.go::PreviewTemplateBody |
| listmonk-admin | POST | /api/templates | static/admin/assets/js/views/templates.js:122 | cmd/templates.go::CreateTemplate |
| listmonk-admin | PUT | /api/templates/:id | static/admin/assets/js/views/templates.js:127 | cmd/templates.go::UpdateTemplate |
| listmonk-admin | DELETE | /api/users/:id | static/admin/assets/js/views/users.js:19 | cmd/users.go::DeleteUser |
| listmonk-admin | DELETE | /api/users | static/admin/assets/js/views/users.js:31 | cmd/users.go::DeleteUsers |
| listmonk-admin | POST | /api/users | static/admin/assets/js/views/users.js:98 | cmd/users.go::CreateUser |
| listmonk-admin | PUT | /api/users/:id | static/admin/assets/js/views/users.js:112 | cmd/users.go::UpdateUser |
| github.com/knadh/listmonk | POST | /api/logout | static/admin/views/base.html:72 | cmd/auth.go::Logout |
| github.com/knadh/listmonk | GET | /admin/user/profile | static/admin/views/base.html:71 | cmd/users.go::ViewProfile |
| github.com/knadh/listmonk | GET | /admin | static/admin/partials/sidebar.html:7 | cmd/dashboard.go::ViewDashboard |
| github.com/knadh/listmonk | GET | /admin/lists | static/admin/partials/sidebar.html:14 | cmd/lists.go::ViewLists |
| github.com/knadh/listmonk | GET | /admin/lists/analytics | static/admin/partials/sidebar.html:16 | cmd/campaign_analytics.go::ViewListAnalytics |
| github.com/knadh/listmonk | GET | /admin/lists/forms | static/admin/partials/sidebar.html:17 | cmd/lists.go::ViewForms |
| github.com/knadh/listmonk | GET | /admin/subscribers | static/admin/partials/sidebar.html:28 | cmd/subscribers.go::ViewSubscribers |
| github.com/knadh/listmonk | GET | /admin/subscribers/import | static/admin/partials/sidebar.html:31 | cmd/import.go::ViewImport |
| github.com/knadh/listmonk | GET | /admin/subscribers/bounces | static/admin/partials/sidebar.html:34 | cmd/bounce.go::ViewBounces |
| github.com/knadh/listmonk | GET | /admin/campaigns | static/admin/partials/sidebar.html:47 | cmd/campaigns.go::ViewCampaigns |
| github.com/knadh/listmonk | GET | /admin/campaigns/new | static/admin/partials/sidebar.html:50 | cmd/campaigns.go::ViewNewCampaign |
| github.com/knadh/listmonk | GET | /admin/campaigns/media | static/admin/partials/sidebar.html:53 | cmd/media.go::ViewMedia |
| github.com/knadh/listmonk | GET | /admin/templates | static/admin/partials/sidebar.html:56 | cmd/templates.go::ViewTemplates |
| github.com/knadh/listmonk | GET | /admin/campaigns/analytics | static/admin/partials/sidebar.html:59 | cmd/campaign_analytics.go::ViewCampaignAnalytics |
| github.com/knadh/listmonk | GET | /admin/users | static/admin/partials/sidebar.html:72 | cmd/users.go::ViewUsers |
| github.com/knadh/listmonk | GET | /admin/users/roles | static/admin/partials/sidebar.html:75 | cmd/roles.go::ViewUserRoles |
| github.com/knadh/listmonk | GET | /admin/users/roles/lists | static/admin/partials/sidebar.html:76 | cmd/roles.go::ViewListRoles |
| github.com/knadh/listmonk | GET | /admin/settings | static/admin/partials/sidebar.html:89 | cmd/settings.go::ViewSettings |
| github.com/knadh/listmonk | GET | /admin/settings/logs | static/admin/partials/sidebar.html:90 | cmd/settings.go::ViewLogs |
| github.com/knadh/listmonk | GET | /admin/settings/maintenance | static/admin/partials/sidebar.html:93 | cmd/maintenance.go::ViewMaintenance |
| github.com/knadh/listmonk | GET | /api/subscribers/:id/export | static/admin/views/subscribers.html:153 | cmd/subscribers.go::ExportSubscriberData |
| github.com/knadh/listmonk | POST | /admin/login | static/public/templates/login.html:7 | cmd/auth.go::LoginPage |
| github.com/knadh/listmonk | POST | /auth/oidc | static/public/templates/login.html:26 | cmd/auth.go::OIDCLogin |
| github.com/knadh/listmonk | GET | /admin/forgot | static/public/templates/login.html:36 | cmd/auth.go::ForgotPage |
| github.com/knadh/listmonk | POST | /admin/login/twofa | static/public/templates/twofa.html:7 | cmd/auth.go::TwofaPage |
| github.com/knadh/listmonk | POST | /admin/forgot | static/public/templates/forgot-password.html:7 | cmd/auth.go::ForgotPage |
| github.com/knadh/listmonk | POST | /admin/reset | static/public/templates/reset-password.html:7 | cmd/auth.go::ResetPage |
| github.com/knadh/listmonk | POST | /admin/verify-email | static/public/templates/verify-email.html:6 | cmd/users.go::VerifyEmail |
| github.com/knadh/listmonk | GET | /subscription/form | static/public/templates/home.html:9 | cmd/public.go::SubscriptionFormPage |
| github.com/knadh/listmonk | GET | /archive | static/public/templates/home.html:12 | cmd/archive.go::CampaignArchivesPage |
| github.com/knadh/listmonk | POST | /subscription/form | static/public/templates/subscription-form.html:6 | cmd/public.go::SubscriptionForm |
| github.com/knadh/listmonk | GET | /api/public/captcha/altcha | static/public/templates/subscription-form.html:43 | cmd/public.go::AltchaChallenge |
| github.com/knadh/listmonk | POST | /subscription/optin/:subUUID | static/public/templates/optin.html:9 | cmd/public.go::OptinPage |
| github.com/knadh/listmonk | POST | /subscription/:campUUID/:subUUID | static/public/templates/subscription.html:15 | cmd/public.go::SubscriptionPrefs |
| github.com/knadh/listmonk | POST | /subscription/export/:subUUID | static/public/templates/subscription.html:97 | cmd/public.go::SelfExportSubscriberData |
| github.com/knadh/listmonk | POST | /subscription/wipe/:subUUID | static/public/templates/subscription.html:100 | cmd/public.go::WipeSubscriberData |
| github.com/knadh/listmonk | GET | /archive.xml | static/public/templates/archive.html:27 | cmd/archive.go::GetCampaignArchivesFeed |

## 11. Calls to external services

| method | path | to | what | caller | used_by |
| --- | --- | --- | --- | --- | --- |
|  |  | postgresql | opens sqlx PostgreSQL connection pool | cmd/init.go:385 |  |
|  |  | SMTP mail server | sends rendered campaign, transactional, and notification emails via smtppool | internal/messenger/email/email.go:226 | internal/manager/manager.go:594, internal/notifs/notifs.go:112, cmd/auth.go:733, cmd/public.go:794 |
| POST |  | HTTP postback messenger | posts JSON campaign or transactional message payload to configured postback RootURL | internal/messenger/postback/postback.go:197 | internal/manager/manager.go:594, internal/manager/manager.go:626 |
|  |  | POP3 bounce mailbox | retrieves raw DSN/ARF bounce messages via POP3 RETR and deletes them via DELE (line 135) | internal/bounce/mailbox/pop.go:116 | internal/bounce/bounce.go:150 |
| PUT |  | aws.s3 | uploads media file and thumbnail objects via simples3 | internal/media/providers/s3/s3.go:84 | cmd/media.go:164, cmd/media.go:205 |
| GET |  | aws.s3 | downloads media blob for S3 proxy or campaign attachments | internal/media/providers/s3/s3.go:120 | cmd/media.go:327, cmd/manager_store.go:97 |
| DELETE |  | aws.s3 | deletes media object and thumbnail from S3 bucket | internal/media/providers/s3/s3.go:140 | cmd/media.go:314 |
| GET |  | OIDC identity provider | OpenID Connect provider discovery | internal/auth/auth.go:170 |  |
| POST |  | OIDC identity provider | exchanges authorization code for ID/access tokens and fetches optional UserInfo (line 321) | internal/auth/auth.go:279 | cmd/auth.go:272 |
| POST | /siteverify | hcaptcha | verifies public subscription form hCaptcha response token | internal/captcha/captcha.go:175 | cmd/public.go:639 |
| GET |  | hcaptcha | loads hCaptcha widget script in browser when hCaptcha is enabled | static/public/templates/subscription-form.html:41 |  |
| GET |  | aws.sns | confirms Amazon SNS topic subscription or unsubscription URL | internal/bounce/webhooks/ses.go:107 | cmd/bounce.go:273 |
| GET |  | aws.sns | downloads and caches Amazon SNS X.509 signing certificate | internal/bounce/webhooks/ses.go:251 | internal/bounce/webhooks/ses.go:217 |
| GET | /update.json | listmonk update server | polls latest listmonk version and announcement feed every 24 hours | cmd/updates.go:44 |  |
| POST |  | openai | calls OpenAI Chat Completions API (gpt-4.1-mini) to translate missing i18n keys | scripts/translate-i18n.py:21 |  |
| GET |  | github | downloads Feather icons master.zip archive from GitHub to build icons.svg | scripts/build-icons.py:28 |  |
| DELETE | /api/v2/messages | mailhog | clears captured emails in MailHog between Playwright E2E tests | tests/helpers.js:54 |  |
| GET | /api/v2/messages | mailhog | fetches captured emails from MailHog for Playwright assertions | tests/helpers.js:59 |  |
| GET |  | github | fetches raw i18n JSON files from raw.githubusercontent.com/knadh/listmonk/master/i18n/ | docs/i18n/main.js:25 |  |
|  |  | docker-hub | pulls alpine:latest base image at container build time | Dockerfile:1 |  |
|  |  | docker-hub | pulls oven/bun:1.4.3 and golang:1.27.3-trixie base images | dev/app.Dockerfile:1 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| postgres/subscribers | PostgreSQL table | schema.sql:20, models/subscribers.go:1, queries/subscribers.sql:1 | entità | internal/core/subscribers.go::InsertSubscriber, internal/core/subscribers.go::UpdateSubscriber, internal/core/subscribers.go::DeleteSubscribers, internal/core/subscribers.go::BlocklistSubscribers, internal/subimporter/importer.go::Start, cmd/install.go::installSubs | internal/core/subscribers.go::GetSubscriber, internal/core/subscribers.go::QuerySubscribers, cmd/subscribers.go::ExportSubscribers, cmd/manager_store.go::NextSubscribers |
| postgres/lists | PostgreSQL table | schema.sql:39, models/lists.go:1, queries/lists.sql:1 | entità | internal/core/lists.go::CreateList, internal/core/lists.go::UpdateList, internal/core/lists.go::DeleteList, cmd/install.go::installLists | internal/core/lists.go::GetLists, internal/core/lists.go::QueryLists, internal/core/lists.go::GetList |
| postgres/subscriber_lists | PostgreSQL association table | schema.sql:61, queries/subscribers.sql:1 | entità | internal/core/subscriptions.go::AddSubscriptions, internal/core/subscriptions.go::DeleteSubscriptions, internal/core/subscriptions.go::UnsubscribeLists, internal/core/subscribers.go::ConfirmOptionSubscription, internal/core/subscriptions.go::DeleteUnconfirmedSubscriptions | internal/core/subscriptions.go::GetSubscriptions, cmd/public.go::OptinPage |
| postgres/templates | PostgreSQL table | schema.sql:80, models/templates.go:1, queries/templates.sql:1 | entità | internal/core/templates.go::CreateTemplate, internal/core/templates.go::UpdateTemplate, internal/core/templates.go::DeleteTemplate, cmd/install.go::installTemplates | internal/core/templates.go::GetTemplate, internal/core/templates.go::GetTemplates, cmd/init.go::initTxTemplates |
| postgres/campaigns | PostgreSQL table | schema.sql:97, models/campaigns.go:1, queries/campaigns.sql:1 | entità | internal/core/campaigns.go::CreateCampaign, internal/core/campaigns.go::UpdateCampaign, internal/core/campaigns.go::UpdateCampaignStatus, internal/core/campaigns.go::UpdateCampaignArchive, internal/core/campaigns.go::DeleteCampaign, cmd/manager_store.go::UpdateCampaignCounts | internal/core/campaigns.go::GetCampaign, internal/core/campaigns.go::QueryCampaigns, internal/core/campaigns.go::GetArchivedCampaigns, cmd/manager_store.go::NextCampaigns |
| postgres/campaign_lists | PostgreSQL association table | schema.sql:144, queries/campaigns.sql:1 | entità | internal/core/campaigns.go::CreateCampaign, internal/core/campaigns.go::UpdateCampaign | internal/core/campaigns.go::GetCampaign, cmd/manager_store.go::NextSubscribers |
| postgres/campaign_media | PostgreSQL association table | schema.sql:188, queries/campaigns.sql:1 | entità | internal/core/campaigns.go::CreateCampaign, internal/core/campaigns.go::UpdateCampaign | internal/core/campaigns.go::GetCampaign, cmd/manager_store.go::GetAttachment |
| postgres/media | PostgreSQL table | schema.sql:172, internal/media/media.go:1, queries/media.sql:1 | entità | internal/core/media.go::InsertMedia, internal/core/media.go::UpdateMedia, internal/core/media.go::DeleteMedia | internal/core/media.go::QueryMedia, internal/core/media.go::GetMedia, internal/core/media.go::GetMediaTags |
| postgres/links | PostgreSQL table | schema.sql:203, queries/links.sql:1 | entità | cmd/manager_store.go::CreateLink | internal/core/campaigns.go::GetLinkURL, internal/core/campaigns.go::RegisterCampaignLinkClick |
| postgres/link_clicks | PostgreSQL table | schema.sql:211, queries/links.sql:1 | entità | internal/core/campaigns.go::RegisterCampaignLinkClick, internal/core/campaigns.go::DeleteCampaignLinkClicks | internal/core/campaigns.go::GetCampaignAnalyticsCounts, internal/core/campaigns.go::ExportCampaignLinkClicks |
| postgres/campaign_views | PostgreSQL table | schema.sql:158, queries/campaigns.sql:1 | entità | internal/core/campaigns.go::RegisterCampaignView, internal/core/campaigns.go::DeleteCampaignViews | internal/core/campaigns.go::GetCampaignAnalyticsCounts, internal/core/campaigns.go::ExportCampaignViews |
| postgres/settings | PostgreSQL table | schema.sql:227, models/settings.go:1, queries/misc.sql:1 | entità | internal/core/settings.go::UpdateSettings, internal/core/settings.go::UpdateSettingsByKey, cmd/install.go::installSchema, tests/helpers.js:85 | cmd/init.go::initSettings, internal/core/settings.go::GetSettings |
| postgres/bounces | PostgreSQL table | schema.sql:302, models/bounces.go:1, queries/bounces.sql:1 | entità | internal/core/bounces.go::RecordBounce, internal/core/bounces.go::DeleteBounces | internal/core/bounces.go::QueryBounces, internal/core/bounces.go::GetBounce |
| postgres/roles | PostgreSQL table | schema.sql:318, internal/auth/models.go:1, queries/roles.sql:1 | entità | internal/core/roles.go::CreateRole, internal/core/roles.go::CreateListRole, internal/core/roles.go::UpdateUserRole, internal/core/roles.go::UpdateListRole, internal/core/roles.go::DeleteRole, cmd/install.go::installUser | internal/core/roles.go::GetRole, internal/core/roles.go::GetRoles, internal/core/roles.go::GetListRoles |
| postgres/users | PostgreSQL table | schema.sql:333, internal/auth/models.go:1, queries/users.sql:1 | entità | internal/core/users.go::CreateUser, internal/core/users.go::UpdateUser, internal/core/users.go::UpdateUserProfile, internal/core/users.go::UpdateUserLogin, internal/core/users.go::DeleteUsers, cmd/install.go::installUser | internal/core/users.go::GetUser, internal/core/users.go::GetUsers, internal/core/users.go::LoginUser |
| postgres/sessions | PostgreSQL table (simplesessions) | schema.sql:354, internal/auth/auth.go:112 | entità | internal/auth/auth.go::SaveSession, cmd/auth.go::Logout, internal/core/users.go::DeleteUserSessions | internal/auth/auth.go::validateSession |
| postgres/mat_views | PostgreSQL materialized views (mat_dashboard_counts, mat_dashboard_charts, mat_list_subscriber_stats, mat_list_charts) | schema.sql:365, schema.sql:400, schema.sql:436, schema.sql:446 | entità | internal/core/core.go::RefreshMatViews | internal/core/dashboard.go::GetDashboardCounts, internal/core/dashboard.go::GetDashboardCharts, internal/core/lists.go::GetListCharts |
| files/uploads | Local media upload directory (default uploads/) | internal/media/providers/filesystem/filesystem.go:34, schema.sql:277 | filesystem | internal/media/providers/filesystem/filesystem.go::Put, internal/media/providers/filesystem/filesystem.go::Delete | internal/media/providers/filesystem/filesystem.go::GetBlob, cmd/init.go:1147 |
| files/config.toml | TOML server and DB configuration file | config.toml.sample:1, cmd/init.go:194 | filesystem | cmd/main.go:118 | cmd/init.go::initConfigFiles |
| cookies/session | HTTP-only session cookie plus OIDC nonce and PKCE code verifier cookies | internal/auth/auth.go:107, cmd/auth.go:240, cmd/auth.go:456 | entità | internal/auth/auth.go::SaveSession, cmd/auth.go::setOIDCVerifierCookie, cmd/auth.go::renderLoginPage | internal/auth/auth.go::validateSession, cmd/auth.go::OIDCLogin, cmd/auth.go::OIDCFinish |
| browser/storage | Browser localStorage (theme) and sessionStorage (reload-toast) | static/admin/assets/js/main.js:34, static/admin/assets/js/main.js:205 | entità | static/admin/assets/js/main.js:43, static/admin/assets/js/main.js:210 | static/admin/views/base.html:7, static/admin/assets/js/main.js:34, static/admin/assets/js/main.js:205 |
| memory/queues | In-memory Go channels (nextPipes, campMsgQ, msgQ, bounce.queue), buffered log ring (5000 lines), and SSE event bus | internal/manager/manager.go:215, internal/bounce/bounce.go:80, cmd/main.go:84 | coda | internal/manager/manager.go::PushMessage, internal/manager/manager.go::PushCampaignMessage, internal/bounce/bounce.go::Record | internal/manager/manager.go::Run, internal/manager/manager.go::worker, internal/bounce/bounce.go::Run, cmd/events.go::EventStream |

## 13. Configuration

| declared_in | key | reads | note |
| --- | --- | --- | --- |
| config.toml.sample:1, dev/config.toml:1 | config.toml (app.address, db.*) | cmd/init.go:218, cmd/init.go:353, cmd/init.go:1156 |  |
| cmd/main.go:132, docker-compose.yml:28 | LISTMONK_* | cmd/main.go:132 | Koanf env provider maps LISTMONK_foo__bar -> foo.bar and LISTMONK_flag_name -> flag-name |
| docker-entrypoint.sh:44, docker-compose.yml:2 | LISTMONK_*_FILE | docker-entrypoint.sh:44 | Docker entrypoint reads file contents and exports the matching LISTMONK_* variable |
| cmd/install.go:82, docker-compose.yml:39 | LISTMONK_ADMIN_USER | cmd/install.go:82, internal/migrations/v4.0.0.go:102 |  |
| cmd/install.go:83, docker-compose.yml:40 | LISTMONK_ADMIN_PASSWORD | cmd/install.go:83, internal/migrations/v4.0.0.go:103 |  |
| cmd/install.go:84 | LISTMONK_ADMIN_API_USER | cmd/install.go:84 |  |
| internal/subimporter/importer_test.go:812 | LISTMONK_TEST_DB | internal/subimporter/importer_test.go:812 |  |
| scripts/translate-i18n.py:8 | OPENAI_API_KEY | scripts/translate-i18n.py:8 |  |
| schema.sql:233 | PostgreSQL settings table (app.*, privacy.*, security.*, upload.*, smtp, messengers, bounce.*, appearance.*, maintenance.db) | cmd/init.go:483 |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | runner | scope | needs | note | in_daodan | configured_in | port | port_in | surface | before | interactive | shell | also_in | targets | from_docs | env | whole_system | ports |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | github.com/knadh/listmonk |  |  | . | go, test, ./... | project | dichiarato | Makefile:118 | go test ./... | Runs all Go unit tests across cmd, internal, and models (and PostgreSQL integration tests in internal/subimporter when LISTMONK_TEST_DB is set). | go test | unit | `{"tools": [{"name": "go", "at": "go.mod:3"}]}` | Without LISTMONK_TEST_DB, the PostgreSQL integration tests in internal/subimporter/importer_test.go skip automatically. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | listmonk-tests | Admin web app |  | tests | playwright, test | project | dichiarato | tests/package.json:7 | "test": "playwright test" | Runs the Playwright E2E browser suite against a freshly installed PostgreSQL database, listmonk binary on port 9000, and MailHog. | playwright | ui | `{"services": [{"name": "postgresql", "at": "tests/helpers.js:68"}, {"name": "mailhog", "at": "tests/playwright.config.js:6"}], "tools": [{"name": "bun", "at": "tests/README.md:26"}, {"name": "psql", "at": "tests/helpers.js:79"}]}` | Wipes and reinstalls the configured database schema via ./listmonk --install --yes (tests/playwright.config.js:28, tests/helpers.js:106). | not measured | tests/playwright.config.js:1 | 9000 | tests/playwright.config.js:5 | web | `[{"root": ".", "argv": ["make", "build-frontend"], "declared_in": "tests/README.md:21"}, {"root": ".", "argv": ["make", "build"], "declared_in": "tests/README.md:22"}, {"root": "tests", "argv": ["bun", "install"], "declared_in": "tests/README.md:24"}, {"root": "tests", "argv": ["bun", "playwright", "install", "--with-deps", "chromium"], "declared_in": "tests/README.md:25"}]` |  |  |  |  |  |  |  |  |
| tests | listmonk-tests | Admin web app |  | tests | playwright, test, --ui | project | dichiarato | tests/package.json:8 | "test:ui": "playwright test --ui" | Opens the interactive Playwright UI runner for the admin E2E test suite. | playwright | ui | `{"services": [{"name": "postgresql", "at": "tests/helpers.js:68"}, {"name": "mailhog", "at": "tests/playwright.config.js:6"}], "tools": [{"name": "bun", "at": "tests/README.md:34"}, {"name": "psql", "at": "tests/helpers.js:79"}]}` |  | not measured | tests/playwright.config.js:1 | 9000 | tests/playwright.config.js:5 | web |  | yes |  |  |  |  |  |  |  |
| prepares | github.com/knadh/listmonk |  |  | . | go, install, github.com/knadh/stuffbin/... | project | dichiarato | Makefile:57 | go install github.com/knadh/stuffbin/... | Installs the stuffbin CLI tool used to embed static assets into the compiled listmonk binary. |  |  | `{"tools": [{"name": "go", "at": "go.mod:3"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/knadh/listmonk |  | docker-compose.yml | . | ./listmonk, --install, --idempotent, --yes, --config, '' | project | dichiarato | docker-compose.yml:22 | --install --idempotent --yes | Idempotently installs the PostgreSQL schema, seed data, and optional Super Admin user on first start. |  |  | `{"services": [{"name": "postgresql", "at": "docker-compose.yml:21"}], "env": [{"name": "LISTMONK_db__host", "at": "docker-compose.yml:32"}, {"name": "LISTMONK_db__port", "at": "docker-compose.yml:33"}, {"name": "LISTMONK_db__user", "at": "docker-compose.yml:29"}, {"name": "LISTMONK_db__password", "at": "docker-compose.yml:30"}, {"name": "LISTMONK_db__database", "at": "docker-compose.yml:31"}]}` |  | not measured |  |  |  |  |  |  | yes |  |  |  |  |  |  |
| prepares | github.com/knadh/listmonk |  | docker-compose.yml | . | ./listmonk, --upgrade, --yes, --config, '' | project | dichiarato | docker-compose.yml:22 | --upgrade --yes | Runs pending sequential database schema migrations non-interactively. |  |  | `{"services": [{"name": "postgresql", "at": "docker-compose.yml:21"}]}` |  | not measured |  |  |  |  |  |  | yes | listmonk@.service:14, listmonk-simple.service:16 |  |  |  |  |  |
| prepares | listmonk-admin |  |  | static/admin | bun, install, --frozen-lockfile | project | dichiarato | Makefile:80 | bun install --frozen-lockfile | Installs SSR admin frontend dependencies from static/admin/bun.lock. |  |  | `{"files": [{"name": "static/admin/package.json", "at": "Makefile:79"}, {"name": "static/admin/bun.lock", "at": "Makefile:79"}], "tools": [{"name": "bun", "at": "Makefile:80"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @listmonk/email-builder |  |  | static/admin/assets/js/email-builder | bun, install, --frozen-lockfile | project | dichiarato | Makefile:100 | bun install --frozen-lockfile | Installs visual email builder dependencies from bun.lock. |  |  | `{"files": [{"name": "static/admin/assets/js/email-builder/package.json", "at": "Makefile:99"}, {"name": "static/admin/assets/js/email-builder/bun.lock", "at": "Makefile:99"}], "tools": [{"name": "bun", "at": "Makefile:100"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | scripts |  |  | . | python3, scripts/build-icons.py, --icons, static/admin/icons.txt, --out, static/admin/assets/static/icons.svg | project | dichiarato | Makefile:85 | scripts/build-icons.py | Downloads Feather icons from GitHub and generates the static/admin/assets/static/icons.svg sprite. |  |  | `{"files": [{"name": "static/admin/icons.txt", "at": "Makefile:84"}], "tools": [{"name": "python3", "at": "Makefile:85"}]}` |  | not measured |  |  |  |  |  |  |  |  | listmonk-admin |  |  |  |  |
| prepares | listmonk-tests |  |  | tests | bun, install | project | dichiarato | tests/README.md:24 | bun install | Installs Playwright E2E test dependencies. |  |  | `{"files": [{"name": "tests/package.json", "at": "tests/package.json:1"}], "tools": [{"name": "bun", "at": "tests/README.md:24"}]}` |  | not measured |  |  |  |  |  |  |  |  |  | yes |  |  |  |
| prepares | listmonk-tests |  |  | tests | bun, playwright, install, --with-deps, chromium | project | dichiarato | tests/README.md:25 | bun playwright install --with-deps chromium | Installs Playwright's Chromium browser binary and Linux system libraries. |  |  | `{"commands": [{"name": "bun install", "at": "tests/README.md:24"}]}` |  | not measured |  |  |  |  |  |  |  |  |  | yes |  |  |  |
| prepares | docs/docs |  |  | . | pip, install, mkdocs-material | ci | dichiarato | .github/workflows/github-pages.yml:26 | pip install mkdocs-material | Installs MkDocs Material in CI before building the documentation site. |  |  | `{"tools": [{"name": "python", "at": ".github/workflows/github-pages.yml:23"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/knadh/listmonk |  |  | . | go, build, -o, ${BIN}, -ldflags=-s -w -X 'main.buildString=${BUILDSTR}' -X 'main.versionString=${VERSION}', ./cmd | project | dichiarato | Makefile:65 | CGO_ENABLED=0 go build | Compiles the static Go backend binary ./listmonk from ./cmd. |  |  | `{"tools": [{"name": "go", "at": "go.mod:3"}]}` |  | not measured |  |  |  |  |  |  | yes |  |  |  | `{"CGO_ENABLED": "0"}` |  |  |
| builds | github.com/knadh/listmonk |  |  | . | make, dist | project | dichiarato | Makefile:123 | dist: $(STUFFBIN) build build-frontend | Builds the visual editor, SSR admin bundle, Go binary, and embeds all static assets into ./listmonk via stuffbin. |  |  | `{"tools": [{"name": "go", "at": "go.mod:3"}, {"name": "bun", "at": "Makefile:80"}, {"name": "python3", "at": "Makefile:85"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/knadh/listmonk |  |  | . | make, dist | ci | dichiarato | .github/workflows/build-sanity.yml:34 | run: make dist | Builds and stuffs the full listmonk distribution binary in GitHub Actions. |  |  | `{"tools": [{"name": "go", "at": ".github/workflows/build-sanity.yml:19"}, {"name": "bun", "at": ".github/workflows/build-sanity.yml:24"}, {"name": "python", "at": ".github/workflows/build-sanity.yml:29"}]}` |  | not measured |  |  |  |  |  |  |  | .github/workflows/nightly.yml:95, .github/workflows/release.yml:52 |  |  |  |  |  |
| builds | github.com/knadh/listmonk |  |  | . | $(STUFFBIN), -a, stuff, -in, ${BIN}, -out, ${BIN}, ${STATIC} | project | dichiarato | Makefile:130 | $(STUFFBIN) -a stuff | Packs config.toml.sample, schema.sql, queries, permissions.json, templates, static/admin/dist, and i18n into the compiled binary. |  |  | `{"commands": [{"name": "go install github.com/knadh/stuffbin/...", "at": "Makefile:57"}, {"name": "make build-frontend", "at": "Makefile:96"}]}` |  | not measured |  |  |  |  |  |  | yes |  |  |  |  |  |  |
| builds | github.com/knadh/listmonk |  |  | . | docker, build, . | convention | dichiarato | Dockerfile:1 | FROM alpine:latest | Builds the production Alpine container image packaging the compiled listmonk binary. |  |  | `{"files": [{"name": "listmonk", "at": "Dockerfile:10"}], "tools": [{"name": "docker", "at": "Dockerfile:1"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/knadh/listmonk |  |  | . | docker, compose, -f, dev/docker-compose.yml, build | project | dichiarato | Makefile:145 | docker compose -f dev/docker-compose.yml build | Builds the Docker development environment image (Go + Bun + Python + psql). |  |  | `{"tools": [{"name": "docker", "at": "Makefile:145"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | listmonk-admin |  |  | static/admin | bun, ./build.mjs | project | dichiarato | static/admin/package.json:8 | "build": "bun ./build.mjs" | Bundles the Alpine.js admin frontend assets, copies email-builder and Oat/ALTCHA assets, and gzip-compresses dist/. |  |  | `{"tools": [{"name": "bun", "at": "static/admin/package.json:8"}]}` |  | not measured |  |  |  |  | `[{"root": "static/admin/assets/js/email-builder", "argv": ["bun", "--bun", "run", "build"], "declared_in": "Makefile:104"}, {"root": ".", "argv": ["python3", "scripts/build-icons.py", "--icons", "static/admin/icons.txt", "--out", "static/admin/assets/static/icons.svg"], "declared_in": "Makefile:85"}, {"root": "static/admin", "argv": ["bun", "install", "--frozen-lockfile"], "declared_in": "Makefile:80"}]` |  |  | Makefile:92 |  |  |  |  |  |
| builds | listmonk-admin |  |  | static/admin | bun, ./build.mjs, --watch | project | dichiarato | static/admin/package.json:9 | "watch": "bun ./build.mjs --watch" | Watches static/admin/assets for changes and rebuilds static/admin/dist incrementally. |  |  | `{"tools": [{"name": "bun", "at": "static/admin/package.json:9"}]}` |  | not measured |  |  |  |  |  | yes |  |  |  |  |  |  |  |
| builds | @listmonk/email-builder |  |  | static/admin/assets/js/email-builder | vite, build | project | dichiarato | static/admin/assets/js/email-builder/package.json:7 | "build": "vite build" | Compiles the React/TypeScript visual email editor into dist/email-builder.umd.js. |  |  | `{"tools": [{"name": "bun", "at": "static/admin/assets/js/email-builder/package.json:50"}]}` |  | not measured |  |  |  |  | `[{"root": "static/admin/assets/js/email-builder", "argv": ["bun", "install", "--frozen-lockfile"], "declared_in": "Makefile:100"}]` |  |  | Makefile:104 |  |  |  |  |  |
| builds | docs/docs |  |  | . | mkdocs, build, -f, docs/docs/mkdocs.yml, -d, ../publish/docs | ci | dichiarato | .github/workflows/github-pages.yml:53 | mkdocs build -f docs/docs/mkdocs.yml | Builds the MkDocs Material documentation site into docs/publish/docs. |  |  | `{"files": [{"name": "docs/docs/mkdocs.yml", "at": ".github/workflows/github-pages.yml:53"}]}` |  | not measured |  |  |  |  | `[{"root": ".", "argv": ["pip", "install", "mkdocs-material"], "declared_in": ".github/workflows/github-pages.yml:26"}]` |  |  |  |  |  |  |  |  |
| builds | docs/docs |  |  | . | hugo, -s, docs/site, -d, ../publish, --gc, --minify | ci | dichiarato | .github/workflows/github-pages.yml:48 | hugo -s docs/site -d ../publish | Builds the Hugo marketing landing site into docs/publish. |  |  | `{"tools": [{"name": "hugo", "at": ".github/workflows/github-pages.yml:29"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | github.com/knadh/listmonk | Admin web app |  | . | make, run | project | dichiarato | Makefile:72 | run: $(FRONTEND_DIST) | Builds frontend assets, optionally runs idempotent DB install when DEV_CONFIG is set, and starts the listmonk server via go run ./cmd. |  |  | `{"services": [{"name": "postgresql", "at": "config.toml.sample:9"}], "tools": [{"name": "go", "at": "go.mod:3"}]}` |  | not measured |  | 9000 | config.toml.sample:6 | web | `[{"root": "static/admin", "argv": ["bun", "run", "build"], "declared_in": "Makefile:92"}]` |  |  |  |  |  |  |  |  |
| starts | github.com/knadh/listmonk | Admin web app |  | . | ./listmonk | project | dichiarato | Dockerfile:26 | CMD ["./listmonk"] | Starts the compiled listmonk server (serving the SSR admin UI, public subscriber site, REST API, and background campaign/bounce workers) on port 9000. |  |  | `{"services": [{"name": "postgresql", "at": "cmd/init.go:385"}]}` |  | not measured |  | 9000 | Dockerfile:20 | web |  |  |  |  |  |  |  |  |  |
| starts | github.com/knadh/listmonk | Public subscriber site |  | . | ./listmonk | project | dichiarato | Dockerfile:26 | CMD ["./listmonk"] | Starts the compiled listmonk server serving the public subscriber forms, opt-in, unsubscribe/privacy, and archive pages on port 9000. |  |  | `{"services": [{"name": "postgresql", "at": "cmd/init.go:385"}]}` |  | not measured |  | 9000 | Dockerfile:20 | web |  |  |  |  |  |  |  |  |  |
| starts | github.com/knadh/listmonk | Admin web app |  | . | /usr/bin/listmonk, --config, /etc/listmonk/%i.toml, $SYSTEMD_LISTMONK_ARGS | project | dichiarato | listmonk@.service:15 | ExecStart=/usr/bin/listmonk --config /etc/listmonk/%i.toml | Starts a systemd-managed listmonk instance after running --upgrade --yes. |  |  | `{"services": [{"name": "postgresql", "at": "listmonk@.service:7"}], "env": [{"name": "SYSTEMD_LISTMONK_ARGS", "at": "listmonk@.service:15"}]}` |  | not measured |  | 9000 | config.toml.sample:6 | web |  |  | yes | listmonk-simple.service:17 |  |  |  |  |  |
| starts | @listmonk/email-builder | Visual email editor |  | static/admin/assets/js/email-builder | vite | project | dichiarato | static/admin/assets/js/email-builder/package.json:6 | "dev": "vite" | Starts the Vite development server for standalone development of the visual email editor. |  |  | `{"tools": [{"name": "bun", "at": "static/admin/assets/js/email-builder/package.json:50"}]}` |  | not measured |  |  |  | web |  |  |  |  |  |  |  |  |  |
| starts | @listmonk/email-builder | Visual email editor |  | static/admin/assets/js/email-builder | vite, preview | project | dichiarato | static/admin/assets/js/email-builder/package.json:8 | "preview": "vite preview" | Previews the built visual email editor bundle locally via Vite. |  |  | `{"commands": [{"name": "vite build", "at": "static/admin/assets/js/email-builder/package.json:7"}]}` |  | not measured |  |  |  | web |  |  |  |  |  |  |  |  |  |
| starts |  | Admin web app |  | . | docker, compose, up | convention | dichiarato | docker-compose.yml:12 | image: listmonk/listmonk:latest | Starts the production listmonk container and PostgreSQL 17 database together, installing and upgrading the schema automatically. |  |  | `{"tools": [{"name": "docker", "at": "docker-compose.yml:12"}]}` |  | not measured |  |  |  | web |  |  |  |  |  |  |  | yes | `[{"service": "app", "port": 9000, "port_in": "docker-compose.yml:16"}, {"service": "db", "port": 5432, "port_in": "docker-compose.yml:51"}]` |
| starts |  | Admin web app |  | . | docker, compose, -f, dev/docker-compose.yml, up, -d, --wait | project | dichiarato | Makefile:150 | docker compose -f dev/docker-compose.yml up -d --wait | Starts the development stack (PostgreSQL 18, MailHog, Adminer, and the dev container where make run or Playwright tests execute). |  |  | `{"tools": [{"name": "docker", "at": "Makefile:150"}]}` |  | not measured |  |  |  | web |  |  |  |  |  |  |  | yes | `[{"service": "dev", "port": 9000, "port_in": "dev/docker-compose.yml:45"}, {"service": "mailhog-smtp", "port": 1025, "port_in": "dev/docker-compose.yml:46"}, {"service": "mailhog-ui", "port": 8025, "port_in": "dev/docker-compose.yml:47"}, {"service": "adminer", "port": 8070, "port_in": "dev/docker-compose.yml:6"}]` |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | port | port_in | surface | before | needs | rests_on | note | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | github.com/knadh/listmonk | Admin web app | . | dlv, debug, ./cmd, --, --config, config.toml | proposal | proposto | Starts the listmonk Go backend under the Delve debugger. | No debug configuration is declared in the repository; Delve (dlv debug ./cmd) is the standard Go debugger matching Makefile's go run ./cmd start. | 9000 | config.toml.sample:6 | web | `[{"root": "static/admin", "argv": ["bun", "run", "build"], "declared_in": "Makefile:92"}]` | `{"services": [{"name": "postgresql", "at": "cmd/init.go:385"}], "tools": [{"name": "dlv", "at": "go.mod:3"}]}` | cmd/main.go:206, config.toml.sample:6, go.mod:1, Makefile:69 | Delve (dlv) must be installed separately. | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LISTMONK_app__address | Interface and port where the Echo HTTP server listens (default localhost:9000). | no | github.com/knadh/listmonk | starts | cmd/main.go:132, cmd/init.go:1156 | no | config.toml.sample:6 | `[{"where": "compose", "at": "docker-compose.yml:28", "how": "literal"}]` |  |
| LISTMONK_db__host | PostgreSQL server hostname. | no | github.com/knadh/listmonk, listmonk-tests | starts, prepares, tests | cmd/main.go:132, cmd/init.go:353, tests/helpers.js:68 | yes | config.toml.sample:10 | `[{"where": "compose", "at": "docker-compose.yml:32", "how": "literal"}, {"where": "compose", "at": "dev/docker-compose.yml:37", "how": "literal"}]` |  |
| LISTMONK_db__port | PostgreSQL server port (default 5432). | no | github.com/knadh/listmonk, listmonk-tests | starts, prepares, tests | cmd/main.go:132, cmd/init.go:353, tests/helpers.js:69 | no | config.toml.sample:11 | `[{"where": "compose", "at": "docker-compose.yml:33", "how": "literal"}]` |  |
| LISTMONK_db__user | PostgreSQL username. | no | github.com/knadh/listmonk, listmonk-tests | starts, prepares, tests | cmd/main.go:132, cmd/init.go:353, tests/helpers.js:70 | yes | config.toml.sample:12 | `[{"where": "compose", "at": "docker-compose.yml:29", "how": "reference"}, {"where": "compose", "at": "dev/docker-compose.yml:38", "how": "literal"}]` |  |
| LISTMONK_db__password | PostgreSQL password. | yes | github.com/knadh/listmonk, listmonk-tests | starts, prepares, tests | cmd/main.go:132, cmd/init.go:353, tests/helpers.js:74 | yes | config.toml.sample:13 | `[{"where": "compose", "at": "docker-compose.yml:30", "how": "reference"}, {"where": "compose", "at": "dev/docker-compose.yml:39", "how": "literal"}]` |  |
| LISTMONK_db__database | PostgreSQL database name. | no | github.com/knadh/listmonk, listmonk-tests | starts, prepares, tests | cmd/main.go:132, cmd/init.go:353, tests/helpers.js:71 | yes | config.toml.sample:16 | `[{"where": "compose", "at": "docker-compose.yml:31", "how": "reference"}, {"where": "compose", "at": "dev/docker-compose.yml:40", "how": "literal"}]` |  |
| LISTMONK_db__ssl_mode | PostgreSQL SSL connection mode. | no | github.com/knadh/listmonk | starts, prepares | cmd/main.go:132, cmd/init.go:353 | no | config.toml.sample:18 | `[{"where": "compose", "at": "docker-compose.yml:34", "how": "literal"}]` |  |
| LISTMONK_db__max_open | Maximum open PostgreSQL connections in the pool (default 25). | no | github.com/knadh/listmonk | starts, prepares | cmd/main.go:132, cmd/init.go:353 | no | config.toml.sample:19 | `[{"where": "compose", "at": "docker-compose.yml:35", "how": "literal"}]` |  |
| LISTMONK_db__max_idle | Maximum idle PostgreSQL connections in the pool (default 25). | no | github.com/knadh/listmonk | starts, prepares | cmd/main.go:132, cmd/init.go:353 | no | config.toml.sample:20 | `[{"where": "compose", "at": "docker-compose.yml:36", "how": "literal"}]` |  |
| LISTMONK_db__max_lifetime | Maximum lifetime of a PostgreSQL connection in the pool (default 300s). | no | github.com/knadh/listmonk | starts, prepares | cmd/main.go:132, cmd/init.go:353 | no | config.toml.sample:21 | `[{"where": "compose", "at": "docker-compose.yml:37", "how": "literal"}]` |  |
| LISTMONK_ADMIN_USER | Initial Super Admin username created during --install. | no | github.com/knadh/listmonk, listmonk-tests | prepares, tests | cmd/install.go:82, internal/migrations/v4.0.0.go:102 | no |  | `[{"where": "compose", "at": "docker-compose.yml:39", "how": "reference"}, {"where": "script", "at": "tests/playwright.config.js:34", "how": "literal"}]` | non-interactive creation of initial Super Admin user during --install |
| LISTMONK_ADMIN_PASSWORD | Initial Super Admin password (min 8 chars) created during --install. | yes | github.com/knadh/listmonk, listmonk-tests | prepares, tests | cmd/install.go:83, internal/migrations/v4.0.0.go:103 | no |  | `[{"where": "compose", "at": "docker-compose.yml:40", "how": "reference"}, {"where": "script", "at": "tests/playwright.config.js:34", "how": "literal"}]` | non-interactive creation of initial Super Admin user during --install |
| LISTMONK_ADMIN_API_USER | Optional Super Admin API username created during --install; writes LISTMONK_ADMIN_API_TOKEN to stderr. | no | github.com/knadh/listmonk | prepares | cmd/install.go:84 | no |  |  | non-interactive creation of initial Super Admin API user during --install |
| LISTMONK_TEST_DB | PostgreSQL DSN enabling live database integration tests during go test. | yes | github.com/knadh/listmonk | tests | internal/subimporter/importer_test.go:812 | no |  |  | PostgreSQL integration tests in internal/subimporter |
| LISTMONK_VERSION | Overrides the semver/nightly build string embedded via Go ldflags. | no | github.com/knadh/listmonk | builds, release | Makefile:5, .goreleaser-nightly.yml:4 | no | Makefile:5 | `[{"where": "ci", "at": ".github/workflows/nightly.yml:97", "how": "variable"}]` |  |
| SOURCE_DATE_EPOCH | Optional UNIX timestamp for reproducible Makefile BUILDDATE. | no | github.com/knadh/listmonk | builds | Makefile:7 | no |  |  | reproducible build timestamp |
| DEV_CONFIG | Path to development TOML config file used by make run and Playwright tests. | no | github.com/knadh/listmonk, listmonk-tests | starts, tests | Makefile:73, tests/helpers.js:8, tests/playwright.config.js:28 | no |  | `[{"where": "compose", "at": "dev/docker-compose.yml:36", "how": "literal"}]` |  |
| PUID | Numeric user ID under which docker-entrypoint.sh runs listmonk via su-exec. | no | github.com/knadh/listmonk | starts | docker-entrypoint.sh:5 | no | docker-entrypoint.sh:5 |  |  |
| PGID | Numeric group ID under which docker-entrypoint.sh runs listmonk. | no | github.com/knadh/listmonk | starts | docker-entrypoint.sh:6 | no | docker-entrypoint.sh:6 |  |  |
| SYSTEMD_LISTMONK_ARGS | Additional CLI arguments appended to ExecStart in listmonk@.service. | no | github.com/knadh/listmonk | starts | listmonk@.service:15 | no |  |  | extra CLI flags for templated systemd unit |
| POSTGRES_USER | Superuser name for the PostgreSQL container in Docker Compose. | no |  | starts | docker-compose.yml:5, dev/docker-compose.yml:17 | yes | docker-compose.yml:5 | `[{"where": "compose", "at": "docker-compose.yml:5", "how": "literal"}, {"where": "compose", "at": "dev/docker-compose.yml:17", "how": "literal"}]` |  |
| POSTGRES_PASSWORD | Superuser password for the PostgreSQL container in Docker Compose. | yes |  | starts | docker-compose.yml:6, dev/docker-compose.yml:16 | yes | docker-compose.yml:6 | `[{"where": "compose", "at": "docker-compose.yml:6", "how": "literal"}, {"where": "compose", "at": "dev/docker-compose.yml:16", "how": "literal"}]` |  |
| POSTGRES_DB | Initial database created by the PostgreSQL container in Docker Compose. | no |  | starts | docker-compose.yml:7, dev/docker-compose.yml:18 | yes | docker-compose.yml:7 | `[{"where": "compose", "at": "docker-compose.yml:7", "how": "literal"}, {"where": "compose", "at": "dev/docker-compose.yml:18", "how": "literal"}]` |  |
| TZ | Container timezone set in docker-compose.yml. | no |  | starts | docker-compose.yml:38 | no | docker-compose.yml:38 | `[{"where": "compose", "at": "docker-compose.yml:38", "how": "literal"}]` |  |
| LISTMONK_URL | Base HTTP URL of the listmonk server under Playwright test (default http://localhost:9000). | no | listmonk-tests | tests | tests/playwright.config.js:5, tests/helpers.js:5 | no | tests/playwright.config.js:5 |  |  |
| LISTMONK_CONFIG | Config file path passed by Playwright tests to ./listmonk (overrides DEV_CONFIG and config.toml). | no | listmonk-tests | tests | tests/playwright.config.js:28, tests/helpers.js:8 | no | tests/helpers.js:8 |  |  |
| MAILHOG_URL | MailHog HTTP API URL used by Playwright tests to read and clear captured emails. | no | listmonk-tests | tests | tests/playwright.config.js:6, tests/helpers.js:6, tests/global-setup.js:12 | no | tests/playwright.config.js:6 | `[{"where": "compose", "at": "dev/docker-compose.yml:42", "how": "literal"}]` |  |
| MAILHOG_EXTERNAL | When set to 1, tells Playwright not to spawn a local MailHog process. | no | listmonk-tests | tests | tests/playwright.config.js:21 | no |  | `[{"where": "compose", "at": "dev/docker-compose.yml:41", "how": "literal"}]` |  |
| MAILHOG | Path or command name of the MailHog executable spawned by Playwright when MAILHOG_EXTERNAL is not 1 (default mailhog). | no | listmonk-tests | tests | tests/playwright.config.js:22 | no | tests/playwright.config.js:22 |  |  |
| MAILHOG_SMTP_HOST | SMTP host written into the PostgreSQL settings table for MailHog during Playwright tests. | no | listmonk-tests | tests | tests/helpers.js:14 | no | tests/helpers.js:14 | `[{"where": "compose", "at": "dev/docker-compose.yml:43", "how": "literal"}]` |  |
| MAILHOG_SMTP_PORT | SMTP port written into the PostgreSQL settings table for MailHog during Playwright tests (default 1025). | no | listmonk-tests | tests | tests/helpers.js:15 | no | tests/helpers.js:15 |  |  |
| CHROMIUM_PATH | Optional path to a preinstalled Chromium binary for Playwright. | no | listmonk-tests | tests | tests/browser.js:3 | no |  |  | custom Chromium executable for Playwright |
| PSQL_CONTAINER | Optional container name in which Playwright helpers execute psql. | no | listmonk-tests | tests | tests/helpers.js:76 | no |  |  | running psql inside a Docker container during tests |
| OPENAI_API_KEY | OpenAI API key read by scripts/translate-i18n.py. | yes | scripts | prepares | scripts/translate-i18n.py:8 | yes |  |  | OpenAI translation script scripts/translate-i18n.py |
| DOCKERHUB_USERNAME | Docker Hub username secret for release and nightly image pushes. | yes |  | release | .github/workflows/release.yml:40, .github/workflows/nightly.yml:73 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:40", "how": "secret"}, {"where": "ci", "at": ".github/workflows/nightly.yml:73", "how": "secret"}]` |  |
| DOCKERHUB_TOKEN | Docker Hub access token secret for release and nightly image pushes. | yes |  | release | .github/workflows/release.yml:41, .github/workflows/nightly.yml:74 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:41", "how": "secret"}, {"where": "ci", "at": ".github/workflows/nightly.yml:74", "how": "secret"}]` |  |
| LLM_API_KEY | LLM API key passed to the Hodor code review container in GitHub Actions. | yes |  | release | .github/workflows/hodor-review.yml:27 | no |  | `[{"where": "ci", "at": ".github/workflows/hodor-review.yml:27", "how": "secret"}]` | Hodor AI pull request code review workflow |
| HODOR_MODEL | Model name used by the Hodor AI PR review workflow (default gpt-5.2). | no |  | release | .github/workflows/hodor-review.yml:30 | no | .github/workflows/hodor-review.yml:30 | `[{"where": "ci", "at": ".github/workflows/hodor-review.yml:30", "how": "variable"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/knadh/listmonk | Admin web app | form | a.LoginPage | Admin username and password form on /admin/login (with optional TOTP step on /admin/login/twofa) seeded non-interactively during --install. | cmd/handlers.go:295 | cmd/auth.go:559 | `{"from": "seed", "env": ["LISTMONK_ADMIN_USER", "LISTMONK_ADMIN_PASSWORD"], "at": "cmd/install.go:82", "user": "admin"}` | tests of listmonk-tests, Admin password sign-in, Admin sign-out, Campaign creation and visual editing, Bulk subscriber CSV and ZIP import, Subscriber CSV export, Media upload and storage, Settings update and server reload, Server error event streaming and log inspection, Users, roles, and maintenance garbage collection |  |
| github.com/knadh/listmonk | Admin web app | form | LoginSetupPage | When no users exist in PostgreSQL, /admin/login displays a first-time registration form that creates the initial Super Admin account. | cmd/auth.go:97 | cmd/auth.go:598 | `{"from": "registration", "env": [], "at": "cmd/auth.go:646"}` | Admin first-time account setup |  |
| github.com/knadh/listmonk | Admin web app | external provider | a.OIDCLogin | Optional OpenID Connect SSO redirecting to the configured external IdP and creating a PostgreSQL session on callback. | cmd/handlers.go:306 | internal/auth/auth.go:279 | `{"from": "external", "env": []}` | Admin OIDC single sign-on | OIDC identity provider |
| github.com/knadh/listmonk |  | token | strings.HasPrefix(h, authToken) | API user token sent in the header Authorization: token <api_user>:<token>, seeded via LISTMONK_ADMIN_API_USER or created in Admin -> Users. | internal/auth/auth.go:552 | internal/auth/auth.go:152 | `{"from": "seed", "env": ["LISTMONK_ADMIN_API_USER", "LISTMONK_ADMIN_USER", "LISTMONK_ADMIN_PASSWORD"], "at": "cmd/install.go:344"}` | API token authentication, Transactional message dispatch, Bounce webhook ingestion |  |
| github.com/knadh/listmonk |  | basic | strings.HasPrefix(h, authBasic) | Backwards-compatible HTTP Basic Authorization header carrying <api_user>:<token> (or legacy TOML app.admin_username/app.admin_password). | internal/auth/auth.go:555 | internal/auth/auth.go:152 | `{"from": "seed", "env": ["LISTMONK_ADMIN_API_USER", "LISTMONK_ADMIN_USER", "LISTMONK_ADMIN_PASSWORD"], "at": "cmd/install.go:344"}` | API token authentication, Transactional message dispatch |  |
| github.com/knadh/listmonk | Public subscriber site | token | func (a *App) hasSignedURL | HMAC-signed URLs (and short-lived emailed auth links checked by hasManageLink) authenticating subscriber self-service links without user accounts. | cmd/handlers.go:422 | cmd/handlers.go:428 | `{"from": "none", "env": []}` | Double opt-in confirmation, Subscriber unsubscription and preference update, Subscriber self-service data export and erasure |  |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| pagamenti e abbonamenti area is absent | listmonk manages free newsletter mailing-list subscriptions rather than monetary payments, billing, or paid plans |
| root documentation and repository metadata files (README.md, CONTRIBUTING.md, SECURITY.md, LICENSE, .gitignore, .gitattributes) | documentation and git metadata outside runtime code; covered under the root system node |
| dev/docker-compose.yml optional Adminer service | development-only PostgreSQL web UI (adminer:4.8.1-standalone on localhost:8070) not called by listmonk code |
| docs/i18n/ static Vue translation helper fetches raw i18n JSON from GitHub and Google Fonts | standalone browser-side contributor tool published under /i18n on GitHub Pages rather than part of the self-hosted listmonk runtime |
| static/admin/assets/js/email-builder default template and placeholder image URLs (Wikimedia, placehold.co, cdnjs highlight.js in index.html) | default sample/placeholder URLs in the embedded Waypoint email-builder UI rather than runtime backend integrations |

### Of the graph

| what | class |
| --- | --- |
| admin UI routes are built with path.Join(uriAdmin, ...) where uriAdmin = "/admin" (cmd/handlers.go:21), so full route paths are split across two lines | prefix_elsewhere |
| admin JS views call API endpoints through the helper api(name, uri, method, data) in static/admin/assets/js/main.js:175 which prepends urls.api ("/api") | dynamic_url |
| static/admin/assets/js/views/analytics.js:185 constructs GET /api/${window._analyticsResource} dynamically for campaigns/analytics/* and lists/analytics/* | dynamic_url |
| static/admin/assets/js/views/roles.js:151 and :156 construct /roles/users and /roles/lists from the role type variable | dynamic_url |
| static/admin/partials/campaign-preview.html:8 and template-preview.html:8 post preview forms to a dynamically bound :action="preview.url" targeting sandboxed iframes | dynamic_url |
| REST endpoints intended for external API clients (/api/tx, /api/public/lists, /api/public/subscription, /api/public/archive, /webhooks/bounce, /webhooks/service/:service, /api/config, /api/about, /api/lang/:lang, /api/dashboard/*) have no caller in the admin JS bundle | no_caller_in_repository |
| SQL queries are loaded from queries/*.sql at runtime via goyesql and several analytics queries are dynamically formatted with fmt.Sprintf in cmd/init.go:440-471 | dynamic_dispatch |
| runtime external service endpoints and credentials (SMTP, POP3, AWS S3, OIDC provider, hCaptcha, bounce webhooks, HTTP postback messengers) are stored in PostgreSQL settings rows rather than static config files | address_from_environment |
| in production builds (make dist) static/admin/dist, queries/, schema.sql, permissions.json, i18n/, and templates are embedded into the Go binary via stuffbin; in local dev mode initFS falls back to disk | note |
| visual email editor communicates with parent admin pages across a sandboxed iframe boundary via window.postMessage (static/admin/assets/js/visual-editor.js:34-98) | indirect_call |
| routes joined callers enumerate all static JS API calls and primary HTML navigation/form callers; pagination/table-row links across 26 admin views and 40 partials and 143 Playwright E2E test actions in tests/specs/*.spec.js are not enumerated individually | not_enumerated |
| observing all runtime flows requires PostgreSQL plus optional external services (SMTP/MailHog, POP3, S3, OIDC provider, hCaptcha, bounce webhook providers, postback endpoints) | needs_live_service |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| listmonk-admin | static/admin declares no unit tests | admin UI behavior is exercised end-to-end by listmonk-tests (Playwright); tests/README.md mentions a richtext.spec.js/playwright.richtext.config.js command, neither of which exists in the checkout | no_tests |
| @listmonk/email-builder | visual email builder declares no tests | static/admin/assets/js/email-builder/package.json has only dev, build, and preview scripts and no test files | no_tests |
| scripts | maintenance scripts have no automated tests | scripts/ holds standalone Python/Bash utilities without a test suite | no_tests |
| docs/docs | documentation project has no tests | docs/docs only contains MkDocs markdown and theme configuration | no_tests |
| listmonk-tests | tests/ contains only browser UI E2E tests | all 10 specs under tests/specs/ drive Chromium via Playwright against a live listmonk server | no_unit_tests |
| listmonk-admin | listmonk-admin is not started as a standalone server | static/admin/build.mjs compiles static/admin/dist for embedding into and serving by the Go backend | not_started |
| listmonk-tests | listmonk-tests is a Playwright test harness, not a service | running tests executes playwright test rather than starting a persistent service | not_started |
| scripts | scripts/ utilities are one-off CLI scripts, not a service | they generate icons, validate/translate i18n JSON, or seed dummy database records | not_started |
| docs/docs | docs/docs is built to static HTML rather than started as a runtime service | .github/workflows/github-pages.yml builds static output via mkdocs build and hugo | not_started |
| listmonk-admin | no debug command for listmonk-admin | it is a Bun build script (build.mjs) with no declared debug launcher | no_debug |
| @listmonk/email-builder | no debug command declared for email-builder | static/admin/assets/js/email-builder runs in browser via Vite with no IDE launch configuration | no_debug |
| listmonk-tests | no debugger launcher declared for Playwright tests | tests/package.json declares only test and test:ui | no_debug |
| scripts | no debug command for scripts/ | one-off Python and Bash scripts without a server process | no_debug |
| docs/docs | no debug command for docs/docs | static documentation site | no_debug |
| @listmonk/email-builder | ports of vite and vite preview | neither package.json nor vite.config.ts specifies a server port; Vite defaults apply | port_not_declared |
| github.com/knadh/listmonk | Makefile targets clean (Makefile:110), release-dry (Makefile:134), release (Makefile:139), stop-dev-docker (Makefile:155), rm-dev-docker (Makefile:160), plus GoReleaser, Docker push, and GitHub release steps in .github/workflows/release.yml and nightly.yml | cleanup, container teardown, and release publishing commands outside the five kinds | other_kind |
| scripts | scripts/check-i18n.py, scripts/populate-dummy.py, scripts/refresh-i18n.sh, and scripts/translate-i18n.py | translation validation, AI translation, and dummy database population helper scripts | other_kind |
| github.com/knadh/listmonk | default/dev database and placeholder SMTP/POP3 passwords in config.toml.sample:13, dev/config.toml:13, docker-compose.yml:6, dev/docker-compose.yml:16, dev/docker-compose.yml:39, schema.sql:280, schema.sql:281, and schema.sql:293 | sample, development, and initial seed credentials written literally in configuration and schema files; values were not copied | secret_in_source |
| listmonk-tests | hardcoded test admin and database passwords at tests/playwright.config.js:34, tests/helpers.js:10, tests/helpers.js:45, and tests/helpers.js:74 | Playwright test harness uses fixed local credentials for disposable test databases; values were not copied | secret_in_source |
| scripts | hardcoded dummy admin password at scripts/populate-dummy.py:36 | dummy data seeder embeds a fixed local password; value was not copied | secret_in_source |
| github.com/knadh/listmonk | live credentials for OIDC IdP, AWS S3, hCaptcha, SMTP/POP3 providers, and bounce webhook providers (SES/Azure/SendGrid/Postmark/ForwardEmail/Lettermint) | optional runtime integrations stored in the PostgreSQL settings table require external provider accounts and keys | external_account_required |
| scripts | OpenAI API account for scripts/translate-i18n.py | requires OPENAI_API_KEY from an external OpenAI account | external_account_required |
| github.com/knadh/listmonk | exhaustive list of arbitrary LISTMONK_<key> and LISTMONK_*_FILE environment variable overrides | cmd/main.go:132 dynamically maps any LISTMONK_foo__bar environment variable into Koanf config keys and docker-entrypoint.sh:44 maps any LISTMONK_*_FILE path into the matching variable | not_established |
